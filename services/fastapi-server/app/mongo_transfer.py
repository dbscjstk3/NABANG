# app/mongo_transfer.py

import asyncio
import logging
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis

from app_config import settings

logger = logging.getLogger("mongo_transfer")

class MongoTransfer:
    def __init__(self):
        self.redis = None
        self.mongo = None
        self.last_id = "0-0"

    async def init_redis(self):
        if not self.redis:
            self.redis = aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
            )
            logger.info("[MongoTransfer] Redis 연결 완료")

    async def init_mongo(self):
        if not self.mongo:
            client = AsyncIOMotorClient(settings.MONGODB_URI)
            self.mongo = client[settings.MONGO_DATABASE]
            logger.info("[MongoTransfer] MongoDB 연결 완료")

    async def transfer_loop(self):
        await self.init_redis()
        await self.init_mongo()
        collection = self.mongo["sensor_data_raw"]

        while True:
            try:
                # 1분치 배치 이관: block 1초, 안 오면 1분 후 재시도
                streams = await self.redis.xread(
                    {settings.REDIS_STREAM_KEY: self.last_id},
                    count=1000,
                    block=1000
                )
                docs = []
                if streams:
                    for _, entries in streams:
                        for msg_id, fields in entries:
                            self.last_id = msg_id
                            doc = {
                                "device_id": int(fields["device_id"]),
                                "concentration": float(fields["concentration"]),
                                "pure_study_time": int(fields["pure_study_time"]),
                                "sensor": {
                                    "tmp": float(fields["sensor"]["tmp"]) if isinstance(fields["sensor"], dict) else None,
                                    "humidity": float(fields["sensor"]["humidity"]) if isinstance(fields["sensor"], dict) else None,
                                    "illuminance": float(fields["sensor"]["illuminance"]) if isinstance(fields["sensor"], dict) else None,
                                },
                                "timestamp": datetime.fromisoformat(fields["timestamp"])
                            }
                            docs.append(doc)

                    if docs:
                        # bulk insert
                        result = await collection.insert_many(docs)
                        logger.info(f"[MongoTransfer] {len(result.inserted_ids)}건 MongoDB 저장")
                # 1분 주기
                await asyncio.sleep(60)

            except Exception as e:
                logger.error(f"[MongoTransfer] 에러 발생: {e}. 5초 후 재시도")
                await asyncio.sleep(5)

mongo_transfer = MongoTransfer()