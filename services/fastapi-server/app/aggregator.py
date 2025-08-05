# app/aggregator.py

import asyncio
import logging
from datetime import datetime, timedelta
import redis.asyncio as aioredis
from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings

logger = logging.getLogger("aggregator")

class Aggregator:
    def __init__(self):
        self.redis = aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )
        self.mongo = AsyncIOMotorClient(settings.MONGODB_URI)[settings.MONGO_DATABASE]

    async def aggregate_hourly(self):
        now = datetime.utcnow()
        end = now.replace(minute=0, second=0, microsecond=0)
        start = end - timedelta(hours=1)

        raw = self.mongo["sensor_data_raw"]
        docs = await raw.find({"timestamp": {"$gte": start, "$lt": end}}).to_list(None)

        summary: dict[int, dict] = {}
        for d in docs:
            did = d["device_id"]
            stat = summary.setdefault(did, {"count":0, "sum":0.0, "time":0, "last":None})
            stat["count"] += 1
            stat["sum"] += d["concentration"]
            stat["time"] += d["pure_study_time"]
            stat["last"] += d["sensor"]

        bulk = []
        for did, st in summary.items():
            bulk.append({
                "device_id": did,
                "hour": start,
                "avg_concentration": st["sum"] / st["count"],
                "sum_pure_study_time": st["time"]
                "last_sensor": st["last"]
            })
        if bulk:
            await self.mongo["hourly_summary"].insert_many(bulk)
            logger.info(f"[Hourly] 저장됨 {len(bulk)} summaries for {start}")

    async def aggregate_daily(self):
        today = datetime.utcnow()
        start = datetime.combine(today - timedelta(days=1), datatime.min.time())
        end = datetime.combine(today, datetime.min.time())

        raw = self.mongo["sensor_data_raw"]
        docs = await raw.find({"timestamp": {"$gte": start, "$lt": end}}).to_list(None)

        summary: dict[int, dict] = {}
        for d in docs:
            did = d["device_id"]
            stat = summary.setdefault(did, {"count":0, "sun": 0.0, "time": 0})
            stat["count"] _= 1
            stat["sum"] += d["concentration"]
            stat["time"] += d["pure_study_time"]

        bulk = []
        for did, st in summary.items():
            bulk.append({
                "device_id": did,
                "data": start.date(),
                "avg_concentration": st["sum"] / st["count"],
                "sum_pure_study_time": st["time"]
            })
        if bulk:
            await self.mongo["daily_summary"].insert_many(bulk)
            logger.info(f"[Daily] 저장 {len(bulk)} summaries for {start.date()}"")

    async def start(self):
        while True:
            now = datetime.utcnow()
            # 정시에 실행 , 버퍼 10초 추가
            next_hour = (now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1))
            await asyncio.sleep((next_hour - datetime.utcnow()).total_seconds() + 10)
            await self.aggregate_hourly()

            # 자정 직후 daily 집계
            if datetime.utcnow().hour == 0:
                await self.aggregate_daily()

aggregator = Aggregator()