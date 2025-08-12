# app/real_time.py

from fastapi import FastAPI, APIRouter, HTTPException
import redis.asyncio as aioredis
from app_config import settings
from typing import List, Dict

router = APIRouter(prefix="/realtime", tags=["realtime"])

# Redis 클라이언트
_redis = aioredis.from_url(
    settings.REDIS_URL, encoding="utf-8", decode_responses=True
)

@router.get("/latest/{device_id}")
async def get_latest(device_id: int) -> Dict:
    """
    해당 device_id의 가장 최근 메시지 1건 조회
    """
    # 스트림을 역순으로 읽되, 충분히 큰 count로 검색
    entries = await _redis.xrevrange(settings.REDIS_STREAM_KEY, count=1000)
    for _, fields in entries:
        if int(fields.get("device_id", -1)) == device_id:
            return {
                "device_id": device_id,
                "concentration": float(fields["concentration"]),
                "pure_study_time": int(fields["pure_study_time"]),
                "sensor": fields.get("sensor"),
                "timestamp": fields["timestamp"]
            }
    raise HTTPException(status_code=404, detail="No data for this device")

@router.get("/series/{device_id}")
async def get_series(device_id: int, limit: int = 288) -> List[Dict]:
    """
    해당 device_id의 최근 limit개 시계열 데이터(역순) 조회
    기본 limit=288 → 24시간(5초 간격) 분량
    """
    entries = await _redis.xrevrange(settings.REDIS_STREAM_KEY, count=limit*2)
    series = []
    for _, fields in entries:
        if int(fields.get("device_id", -1)) == device_id:
            series.append({
                "timestamp": fields["timestamp"],
                "concentration": float(fields["concentration"]),
                "pure_study_time": int(fields["pure_study_time"]),
                "sensor": fields.get("sensor")
            })
            if len(series) >= limit:
                break
    return list(reversed(series))

@router.get("/latest/{device_id}")
async def get_latest_realtime(device_id: str):
    """
    최신 센서/집중도 + 순공시간(분) 합쳐서 반환
    """
    # 최근 스트림에서 최신
    latest = await redis_cache.find_latest_by_device_from_stream(device_id, scan_count=100)
    # 순공시간(분)
    minutes = await redis_cache.get_today_device_score_minutes(device_id)

    # 없더라도 최소 형태는 유지
    return {
        "device_id": device_id,
        "timestamp_kst": latest.get("timestamp_kst") if latest else None,
        "concentration": latest.get("concentration") if latest else None,
        "sensor": latest.get("sensor") if latest else None,
        "pure_study_time": minutes,
        "_raw": latest or {}
    }