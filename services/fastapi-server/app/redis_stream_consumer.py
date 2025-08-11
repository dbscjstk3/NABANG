# app/stream_reader.py

import asyncio
import redis.asyncio as redis
import logging
import json
from typing import List, Optional
from app_config import settings
from websocket_manager import manager

logger = logging.getLogger(__name__)

class RedisStreamReader:
    def __init__(
        self,
        redis_host: str = "redis",
        redis_port: int = 6379,
        stream_key: str = settings.REDIS_STREAM_KEY,
        last_id: str = "0-0",
        read_count: int = 10,
        block_ms: int = 1000,
    ):

        self.redis_host = redis_host
        self.redis_port = redis_port
        self.stream_key = stream_key
        self.last_id = last_id  # 다음 읽을 ID (처음에는 0-0: 처음부터 / 혹은 "$"로 새로 오는 것만)
        self.read_count = read_count
        self.block_ms = block_ms
        self.redis: redis.Redis | None = None
        self.running: bool = False
        self.task: asyncio.Task | None = None
        
    async def connect(self):
        if self.redis is None:
            # 비번/DB가 포함된 URL을 사용 (settings.REDIS_URL)
            self.redis = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True,
            )
            # URL에 DB 번호가 없을 때도 대비해서 명시적으로 SELECT
            try:
                db = int(getattr(settings, "REDIS_DATABASE", 1))
                await self.redis.execute_command("SELECT", db)
                logger.info(f"[RedisStreamReader] Selected Redis DB {db}")
            except Exception as e:
                logger.debug(f"[RedisStreamReader] DB select skipped/failed: {e}")

        # 연결 확인 및 스트림 키 로그
        await self.redis.ping()
        logger.info("[RedisStreamReader] Redis connected via settings.REDIS_URL; stream=%s", self.stream_key)

    def parse_stream_message(self, message_id: str, fields: dict) -> dict:
        """Redis Stream 메시지를 파싱하여 JSON 형태로 반환"""
        data = {"_stream_id": message_id}
        for key, value in fields.items():
            try:
                if isinstance(value, str) and (value.startswith("{") or value.startswith("[")):
                    data[key] = json.loads(value)
                else:
                    data[key] = value
            except json.JSONDecodeError:
                data[key] = value
        return data

    async def _read_loop(self):
        logger.info("[RedisStreamReader] 읽기 루프 시작")
        while self.running:
            try:
                if not self.redis:
                    await self.connect()

                # XREAD: 새 메시지 가져오기 (block, count)
                streams = await self.redis.xread(
                    {self.stream_key: self.last_id},
                    count=self.read_count,
                    block=self.block_ms,
                )
                if streams:
                    for stream_name, entries in streams:
                        for message_id, fields in entries:
                            parsed = self.parse_stream_message(message_id, fields)

                            # WebSocket으로 브로드캐스트 (실패해도 계속)
                            try:
                                await manager.broadcast_json(parsed)
                            except Exception as e:
                                logger.warning(f"[RedisStreamReader] WebSocket broadcast 실패: {e}")

                            # 마지막 읽은 ID 갱신 (다음번에는 이 이후부터)
                            self.last_id = message_id
                # else: 타임아웃 후 다시 루프
            except asyncio.CancelledError:
                logger.info("[RedisStreamReader] _read_loop 취소됨")
                break
            except Exception as e:
                logger.error(f"[RedisStreamReader] 에러 발생: {e}. 1초 후 재시도.")
                await asyncio.sleep(1)

        logger.info("[RedisStreamReader] 읽기 루프 종료")

    async def start(self):
        if self.running:
            logger.info("[RedisStreamReader] 이미 실행 중입니다.")
            return
        self.running = True
        await self.connect()
        # 시작 시 last_id를 "$"로 설정하면 새로 들어오는 것만, "0-0"이면 전체 처음부터
        if self.last_id is None:
            self.last_id = "0-0"
        self.task = asyncio.create_task(self._read_loop())
        logger.info("[RedisStreamReader] start() 호출됨, 백그라운드 읽기 시작")

    async def stop(self):
        if not self.running:
            logger.info("[RedisStreamReader] 이미 정지 상태입니다.")
        self.running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                logger.info("[RedisStreamReader] task 취소됨")
        if self.redis:
            try:
                await self.redis.close()
                # redis.asyncio.Redis는 wait_closed가 내부에서 호출됨
            except Exception as e:
                logger.warning(f"[RedisStreamReader] Redis close 중 오류: {e}")
        logger.info("[RedisStreamReader] stop() 완료")

    async def get_recent_messages(self, count: int = 10) -> List[dict]:
        """최근 N개 메시지를 역순(최신 먼저)으로 가져옴"""
        try:
            if not self.redis:
                await self.connect()
            entries = await self.redis.xrevrange(self.stream_key, count=count)
            messages = []
            for entry_id, fields in entries:
                parsed = self.parse_stream_message(entry_id, fields)
                messages.append(parsed)
            return messages
        except Exception as e:
            logger.error(f"[RedisStreamReader] 최근 메시지 조회 실패: {e}")
            return []

    @property
    def is_running(self) -> bool:
        return self.running
