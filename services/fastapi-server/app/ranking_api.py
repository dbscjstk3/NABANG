# app/ranking_api.py
from fastapi import APIRouter, Query
from redis_cache import redis_cache
import logging
from datetime import datetime

logger = logging.getLogger("ranking")
router = APIRouter(prefix="/ranking", tags=["ranking"])

async def _fetch_and_shape(top_n: int):
    today = datetime.utcnow().strftime("%Y%m%d")
    try:
        await redis_cache.init()
        raw = await redis_cache.get_study_time_ranking_device(top_n)
        logger.info("[ranking] key=ranking:study_time_device:%s items=%d", today, len(raw))
        return [{"device_id": dev, "pure_study_time": float(score)} for dev, score in raw]
    except Exception as e:
        logger.exception("[ranking] Redis error: %s", e)
        # FastAPI will turn this into 500; returning empty list would hide issues
        raise

@router.get("/study_time", summary="오늘 순공 랭킹")
async def study_time_ranking(top_n: int = Query(1000, ge=1, le=1000)):
    items = await redis_cache.get_study_time_ranking_device(top_n)  # ✅ KST 키 내부 사용
    logger.info("[ranking] items=%d", len(items))
    return [{"device_id": dev, "pure_study_time": int(score)} for dev, score in items]

@router.get("/study-time", summary="오늘 순공 랭킹 (hyphen alias)")
async def study_time_ranking_hyphen(top_n: int = Query(1000, ge=1, le=1000)):
    return await _fetch_and_shape(top_n)
