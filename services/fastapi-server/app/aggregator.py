# app/aggregator.py
# MongoDB에서만 작동
# 시간/일별 집계

import asyncio
import logging
from datetime import datetime, timedelta, time
from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings

logger = logging.getLogger("aggregator")

class Aggregator:
    def __init__(self):
        self.mongo = AsyncIOMotorClient(settings.MONGODB_URI)[settings.MONGO_DATABASE]

    async def aggregate_hourly(self):
        try:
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
                stat["last"] = d["sensor"]

            bulk = []
            for did, st in summary.items():
                bulk.append({
                    "device_id": did,
                    "hour": start,
                    "avg_concentration": st["sum"] / st["count"],
                    "sum_pure_study_time": st["time"],
                    "last_sensor": st["last"]
                })
            if bulk:
                await self.mongo["hourly_summary"].insert_many(bulk)
                logger.info(f"[Hourly] 저장 {len(bulk)} 항목, 기준시: {start}")
        except Exception as e:
            logger.error(f"[Hourly] 집계 중 오류: {e}")

    async def aggregate_daily(self):
        try:
            today_date = datetime.utcnow().date()
            start = datetime.combine(today_date - timedelta(days=1), time.min)
            end   = datetime.combine(today_date, time.min)

            raw = self.mongo["sensor_data_raw"]
            docs = await raw.find({"timestamp": {"$gte": start, "$lt": end}}).to_list(None)

            summary: dict[int, dict] = {}
            for d in docs:
                did = d["device_id"]
                stat = summary.setdefault(did, {"count":0, "sum":0.0, "time":0})
                stat["count"] += 1
                stat["sum"] += d["concentration"]
                stat["time"] += d["pure_study_time"]

            bulk = []
            for did, st in summary.items():
                bulk.append({
                    "device_id": did,
                    "date": start.date(),
                    "avg_concentration": st["sum"] / st["count"],
                    "sum_pure_study_time": st["time"]
                })
            if bulk:
                await self.mongo["daily_summary"].insert_many(bulk)
                logger.info(f"[Daily] 저장 {len(bulk)} 항목, 기준날짜: {start.date()}")
        except Exception as e:
            logger.error(f"[Daily] 집계 중 오류: {e}")

    async def start(self):
        while True:
            # 다음 정시까지 대기 (+10초 버퍼)
            now = datetime.utcnow()
            next_hour = (now.replace(minute=0, second=0, microsecond=0)
                         + timedelta(hours=1))
            await asyncio.sleep((next_hour - datetime.utcnow()).total_seconds() + 10)

            await self.aggregate_hourly()

            # 자정(UTC) 직후 daily 집계
            if datetime.utcnow().hour == 0:
                await self.aggregate_daily()

aggregator = Aggregator()
