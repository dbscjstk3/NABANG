# app/redis_stream_consumer.py

import asyncio
import redis.asyncio as redis
import logging
import json
from typing import List, Optional, Any
from app_config import settings
from websocket_manager import manager
from redis_cache import redis_cache

logger = logging.getLogger(__name__)

def _to_int(val: Any) -> Optional[int]:
    if val is None:
        return None
    try:
        return int(val)
    except Exception:
        try:
            return int(float(val))
        except Exception:
            return None

class RedisStreamReader:
    def __init__(
            self,
            redis_host: str = "redis",
            redis_port: int = 6379,
            stream_key: str = settings.REDIS_STREAM_KEY,
            last_id: str = "$",        # 새로 들어오는 것만
            read_count: int = 10,
            block_ms: int = 1000,
    ):
        self.redis_host = redis_host
        self.redis_port = redis_port
        self.stream_key = stream_key
        self.last_id = last_id
        self.read_count = read_count
        self.block_ms = block_ms
        self.redis: Optional[redis.Redis] = None
        self.running: bool = False
        self.task: Optional[asyncio.Task] = None

    async def connect(self):
        if self.redis is None:
            self.redis = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
            try:
                await self.redis.execute_command("SELECT", int(settings.REDIS_DATABASE))
                logger.info(f"[RedisStreamReader] Selected Redis DB {settings.REDIS_DATABASE}")
            except Exception as e:
                logger.debug(f"[RedisStreamReader] DB select skipped/failed: {e}")
        await self.redis.ping()
        logger.info("[RedisStreamReader] Redis connected; stream=%s", self.stream_key)

    def parse_stream_message(self, message_id: str, fields: dict) -> dict:
        data = {"_stream_id": message_id}
        for key, value in fields.items():
            try:
                if isinstance(value, str) and value and value[0] in "{[":
                    data[key] = json.loads(value)
                else:
                    data[key] = value
            except Exception as e:
                logger.debug(f"[RedisStreamReader] JSON parse skip: {key} err={e}")
                data[key] = value
        return data

    async def _read_loop(self):
        logger.info("[RedisStreamReader] 읽기 루프 시작")
        while self.running:
            try:
                if not self.redis:
                    await self.connect()

                streams = await self.redis.xread(
                    {self.stream_key: self.last_id},
                    count=self.read_count,
                    block=self.block_ms,
                )

                if not streams:
                    continue

                for _, entries in streams:
                    for message_id, fields in entries:
                        parsed = self.parse_stream_message(message_id, fields)

                        # ✅ 랭킹 갱신(오늘 KST 기준) — 최댓값 유지
                        try:
                            dev = parsed.get("device_id")
                            mins_int = _to_int(parsed.get("pure_study_time"))
                            if dev and mins_int is not None:
                                await redis_cache.set_study_time_device_max(str(dev), mins_int)
                        except Exception as e:
                            logger.warning(f"[RedisStreamReader] ranking update failed: {e}")

                        # ✅ WS 방송
                        try:
                            await manager.broadcast_json(parsed)
                        except Exception as e:
                            logger.warning(f"[RedisStreamReader] WebSocket broadcast 실패: {e}")

                        # ✅ 오프셋 진전 (에러와 무관하게 최신까지 전진)
                        self.last_id = message_id

            except asyncio.CancelledError:
                logger.info("[RedisStreamReader] _read_loop 취소됨")
                break
            except Exception as e:
                logger.error(f"[RedisStreamReader] 루프 에러: {e}. 1초 후 재시도.")
                await asyncio.sleep(1)

        logger.info("[RedisStreamReader] 읽기 루프 종료")

    async def start(self):
        if self.running:
            logger.info("[RedisStreamReader] 이미 실행 중입니다.")
            return
        self.running = True
        await self.connect()
        if self.last_id is None:
            self.last_id = "$"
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
            except Exception as e:
                logger.warning(f"[RedisStreamReader] Redis close 중 오류: {e}")
        logger.info("[RedisStreamReader] stop() 완료")

    async def get_recent_messages(self, count: int = 10) -> List[dict]:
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