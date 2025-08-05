# app/mongo_indexes.py
# app/mongo_indexes.py

from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings
import logging

logger = logging.getLogger("mongo-indexes")

async def ensure_ttl_indexes():
    """
    MongoDB 컬렉션별 TTL 인덱스 생성/보장
    """
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.MONGO_DATABASE]

    # 1) 실시간 원시 데이터: 7일 보관
    await db.sensor_data_raw.create_index(
        [("timestamp", 1)],
        expireAfterSeconds=7 * 24 * 3600  # 7일
    )

    # 2) 시간별 요약: 30일 보관
    await db.hourly_summary.create_index(
        [("hour", 1)],
        expireAfterSeconds=30 * 24 * 3600  # 30일
    )

    # 3) 일별 요약: 1년 보관
    await db.daily_summary.create_index(
        [("date", 1)],
        expireAfterSeconds=365 * 24 * 3600  # 1년
    )

    logger.info("✅ TTL indexes ensured")
