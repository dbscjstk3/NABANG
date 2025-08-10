# app/aggregator.py
# MongoDB에서만 작동
# 시간/일별 집계

import asyncio
import logging
from datetime import datetime, timedelta, time
from typing import Dict, Any
from pymongo import UpdateOne
from mongo import mongo_db

logger = logging.getLogger("aggregator")

class Aggregator:
    def __init__(self):
        self.mongo = mongo_db

    async def aggregate_hourly(self):
        try:
            now = datetime.utcnow()
            end = now.replace(minute=0, second=0, microsecond=0)
            start = end - timedelta(hours=1)

            # Store hour as ISO string to avoid BSON Date -> JSON mismatch with Spring
            hour_str = start.strftime("%Y-%m-%dT%H:00:00Z")

            raw = self.mongo["sensor_data_raw"]
            docs = await raw.find({"timestamp": {"$gte": start, "$lt": end}}).to_list(None)

            summary: Dict[str, Dict[str, Any]] = {}
            for d in docs:
                did = str(d.get("device_id", ""))
                if not did:
                    continue
                stat = summary.setdefault(did, {"count": 0, "sum": 0.0, "time": 0, "last": None})
                stat["count"] += 1
                stat["sum"] += float(d.get("concentration", 0) or 0)
                stat["time"] += int(d.get("pure_study_time", 0) or 0)
                stat["last"] = d.get("sensor")

            ops = []
            for did, st in summary.items():
                avg_conc = (st["sum"] / st["count"]) if st["count"] else 0.0
                ops.append(
                    UpdateOne(
                        {"device_id": did, "hour": hour_str},
                        {
                            "$set": {
                                "avg_concentration": avg_conc,
                                "sum_pure_study_time": st["time"],
                                "last_sensor": st["last"],
                            }
                        },
                        upsert=True,
                    )
                )
            if ops:
                result = await self.mongo["hourly_summary"].bulk_write(ops)
                upserts = (result.upserted_count or 0) + (result.modified_count or 0)
                logger.info(f"[Hourly] upsert {upserts} 항목, 기준시: {start}")
        except Exception as e:
            logger.error(f"[Hourly] 집계 중 오류: {e}")

    async def aggregate_daily(self):
        try:
            today_date = datetime.utcnow().date()
            start = datetime.combine(today_date - timedelta(days=1), time.min)
            end   = datetime.combine(today_date, time.min)

            # Store date as 'YYYY-MM-DD' string so Spring can deserialize to LocalDate cleanly
            date_str = start.date().isoformat()

            raw = self.mongo["sensor_data_raw"]
            docs = await raw.find({"timestamp": {"$gte": start, "$lt": end}}).to_list(None)

            summary: Dict[str, Dict[str, Any]] = {}
            for d in docs:
                did = str(d.get("device_id", ""))
                if not did:
                    continue
                stat = summary.setdefault(did, {"count": 0, "sum": 0.0, "time": 0})
                stat["count"] += 1
                stat["sum"] += float(d.get("concentration", 0) or 0)
                stat["time"] += int(d.get("pure_study_time", 0) or 0)

            ops = []
            for did, st in summary.items():
                avg_conc = (st["sum"] / st["count"]) if st["count"] else 0.0
                ops.append(
                    UpdateOne(
                        {"device_id": did, "date": date_str},
                        {
                            "$set": {
                                "avg_concentration": avg_conc,
                                "sum_pure_study_time": st["time"],
                            }
                        },
                        upsert=True,
                    )
                )
            if ops:
                result = await self.mongo["daily_summary"].bulk_write(ops)
                upserts = (result.upserted_count or 0) + (result.modified_count or 0)
                logger.info(f"[Daily] upsert {upserts} 항목, 기준날짜: {start.date()}")
        except Exception as e:
            logger.error(f"[Daily] 집계 중 오류: {e}")

    async def start(self):
        while True:
            # 다음 정시까지 대기 (+10초 버퍼)
            now = datetime.utcnow()
            next_hour = (now.replace(minute=0, second=0, microsecond=0)
                         + timedelta(hours=1))
            sleep_sec = (next_hour - datetime.utcnow()).total_seconds() + 10
            await asyncio.sleep(max(0, sleep_sec))

            await self.aggregate_hourly()

            # 자정(UTC) 직후 daily 집계
            if datetime.utcnow().hour == 0:
                await self.aggregate_daily()

aggregator = Aggregator()
