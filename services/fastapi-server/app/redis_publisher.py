# app/redis_publisher.py

import json
import asyncio
import redis.asyncio as redis
from app_config import settings
from datetime import datetime
from zoneinfo import ZoneInfo
import logging

logger = logging.getLogger("redis-publisher")

_redis_client = None
_lock = asyncio.Lock()
KST = ZoneInfo("Asia/Seoul")

async def init_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
        try:
            await _redis_client.execute_command("SELECT", int(settings.REDIS_DATABASE))
        except Exception:
            pass
        logger.info("Redis client initialized")

async def publish_to_redis(data: dict):
    """
    예상 shape:
    {
      "device_id": "gochi1000",
      "concentration": 0.87,     # float(문자열이어도 ok)
      "sensor": {
        "tmp": "25.20",
        "humidity": "51.00",
        "illuminance": "420.00",
        "co2": "650.00"
      },
      "pure_study_time": 123     # int(분)
    }
    """
    await init_redis()
    if _redis_client is None:
        logger.error("Redis client not available")
        return

    # ✅ 서버 기준 KST timestamp 추가
    ts_kst = datetime.now(KST).isoformat(timespec="seconds")
    payload = {
        "device_id": data.get("device_id"),
        "concentration": data.get("concentration"),
        "sensor": data.get("sensor", {}),
        "pure_study_time": data.get("pure_study_time"),
        "timestamp_kst": ts_kst,
    }

    # XADD은 문자열만 넣는 게 안전
    values = {
        k: json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v)
        for k, v in payload.items()
    }

    try:
        await _redis_client.xadd(settings.REDIS_STREAM_KEY, values, maxlen=settings.STREAM_MAXLEN, approximate=True)
        logger.debug(f"Published to stream: {values}")
    except Exception as e:
        logger.error(f"Failed to publish to Redis: {e}")
