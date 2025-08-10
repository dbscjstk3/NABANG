# api/redis_stream_reader.py

import json
import asyncio
import redis.asyncio as redis
from app_config import settings
from websocket_manager import manager

class RedisStreamReader:
    def __init__(self):
        self.redis = None
        self.last_id = '0-0'  # 처음부터 읽기
        self.running = False

    async def init_redis(self):
        if self.redis is None:
            self.redis = redis.from_url(
                settings.REDIS_URL, encoding="utf-8", decode_responses=True
            )

    async def start_stream_reader(self):
        await self.init_redis()
        self.running = True
        print("[Redis Stream Reader] 시작")

        while self.running:
            try:
                # XREAD (1초 블록, 최대 10개)
                streams = await self.redis.xread(
                    {settings.REDIS_STREAM_KEY: self.last_id},
                    count=10,
                    block=1000
                )

                if streams:
                    # streams: [(stream_name, [(msg_id, fields), ...])]
                    for stream_name, messages in streams:
                        for message_id, fields in messages:
                            data = self.parse_stream_message(message_id, fields)
                            await manager.broadcast_json(data)
                            self.last_id = message_id
            except Exception as e:
                print(f"[Redis Stream Reader] 에러 발생: {e}")
                await asyncio.sleep(1)

    def parse_stream_message(self, message_id: str, fields: dict) -> dict:
        """Redis Stream 메시지를 파싱하여 JSON 형태로 반환"""
        data = {"_stream_id": message_id}
        for key, value in fields.items():
            # Redis는 보통 문자열로 들어오므로 JSON 문자열인 경우만 파싱
            if isinstance(value, str) and value and (value[0] == '{' or value[0] == '['):
                try:
                    data[key] = json.loads(value)
                    continue
                except json.JSONDecodeError:
                    pass
            data[key] = value
        return data

    async def get_recent_messages(self, count: int = 10) -> list:
        """초기 연결 시 최근 메시지 조회"""
        await self.init_redis()
        try:
            entries = await self.redis.xrevrange(settings.REDIS_STREAM_KEY, count=count)
            messages = []
            for entry_id, fields in entries:
                data = self.parse_stream_message(entry_id, fields)
                messages.append(data)
            return messages
        except Exception as e:
            print(f"[Redis Stream Reader] 최근 메시지 조회 에러: {e}")
            return []

    def stop(self):
        self.running = False


stream_reader = RedisStreamReader()