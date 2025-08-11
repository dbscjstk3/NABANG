# app/ranking_api.py
from fastapi import APIRouter, Query
from redis_cache import redis_cache
import logging

logger = logging.getLogger("ranking")

router = APIRouter(prefix="/ranking", tags=["ranking"])

@router.get("/study_time", summary="오늘 순공 랭킹")
async def study_time_ranking(top_n: int = Query(1000, ge=1, le=1000)):
    raw = await redis_cache.get_study_time_ranking_device(top_n)
    logger.info("[ranking] items=%d", len(raw))
    return [{"device_id": dev, "pure_study_time": float(score)} for dev, score in raw]
