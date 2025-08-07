# app/ranking_api.py

from typing import List, Dict
from fastapi import APIRouter, Query
from redis_cache import redis_cache

router = APIRouter(
    prefix="/ranking",
    tags=["ranking"]
)

@router.get(
    "/study_time",
    summary="오늘 하루 순 공부시간 기준 실시간 랭킹",
    response_model=List[Dict[str, float]]
)
async def study_time_ranking(
    top_n: int = Query(10, ge=1, le=100, description="가져올 랭킹 수 (1~100)")
):
    """
    Redis에 저장된 오늘 날짜 순 공부시간 랭킹을
    user_id 와 study_time(분) 형식의 리스트로 반환합니다.
    """
    raw = await redis_cache.get_study_time_ranking(top_n)
    # raw: List of (user_id, score)
    return [
        {"user_id": user_id, "study_time": score}
        for user_id, score in raw
    ]
