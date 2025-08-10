# app/ranking_api.py

from typing import List, Dict
from fastapi import APIRouter, Query
from redis_cache import redis_cache

router = APIRouter(
    prefix="/ranking",
    tags=["ranking"]
)

# ranking_api.py
@router.get("/study_time")
async def study_time_ranking(top_n: int = Query(10, ge=1, le=100)):
    raw = await redis_cache.get_study_time_ranking_device(top_n)
    return [{"device_id": dev, "pure_study_time": score} for dev, score in raw]
