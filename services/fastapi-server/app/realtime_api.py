# app/real_time.py

from fastapi import FastAPI, APIRouter, HTTPException
import redis.asyncio as aioredis
from app_config import settings
from typing import List, Dict

router = APIRouter(prefix="/api/fastapi")

# Redis 클라이언트
_redis = aioredis.from_url(
    settings.REDIS_URL, encoding="utf-8", decode_responses=True
)

@router.get("/realtime/latest/{device_id}")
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

@router.get("/realtime/series/{device_id}")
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

app = FastAPI()
app.include_router(router)
