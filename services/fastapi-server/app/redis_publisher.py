# app/redis_publisher.py

import json
import asyncio
import redis.asyncio as redis
from app_config import settings
import logging

logger = logging.getLogger("redis-publisher")

_redis_client = None
_lock = asyncio.Lock()

async def init_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
        logger.info("Redis client initialized")

async def publish_to_redis(data: dict):
    await init_redis()
    if _redis_client is None:
        logger.error("Redis client not available")
        return
    values = {
        k: json.dumps(v) if isinstance(v, (dict, list)) else str(v)
        for k, v in data.items()
    }
    try:
        await _redis_client.xadd(settings.REDIS_STREAM_KEY, values, maxlen=10000, approximate=True)
        logger.debug(f"Published to stream: {values}")
    except Exception as e:
        logger.error(f"Failed to publish to Redis: {e}")
