# app/ranking_api.py  (기존 유지 + 아래처럼 보강)
from fastapi import APIRouter, Query, HTTPException
from redis_cache import redis_cache
import logging
from datetime import datetime
from ranking_sync import sync_mongo_daily_to_redis

logger = logging.getLogger("ranking")
router = APIRouter(prefix="/ranking", tags=["ranking"])

async def _fetch_and_shape(top_n: int):
    items = await redis_cache.get_study_time_ranking_device(top_n)
    return [{"device_id": dev, "pure_study_time": int(score)} for dev, score in items]

@router.get("/study_time", summary="오늘 순공 랭킹")
async def study_time_ranking(top_n: int = Query(1000, ge=1, le=1000)):
    # 1차: Redis
    items = await redis_cache.get_study_time_ranking_device(top_n)
    if items:
        logger.info("[ranking] redis-hit items=%d", len(items))
        return [{"device_id": dev, "pure_study_time": int(score)} for dev, score in items]

    # 미스: Mongo → Redis 동기화 후 재조회 (동기)
    logger.warning("[ranking] redis-miss → syncing from Mongo...")
    try:
        await sync_mongo_daily_to_redis(date_str="today", dry_run=False)
        items = await redis_cache.get_study_time_ranking_device(top_n)
        logger.info("[ranking] after-sync items=%d", len(items))
        return [{"device_id": dev, "pure_study_time": int(score)} for dev, score in items]
    except Exception as e:
        logger.exception("[ranking] sync failed: %s", e)
        # 빈 배열이라도 반환해서 프런트 표는 뜨게
        return []

@router.get("/study-time", summary="오늘 순공 랭킹 (hyphen alias)")
async def study_time_ranking_hyphen(top_n: int = Query(1000, ge=1, le=1000)):
    return await _fetch_and_shape(top_n)
