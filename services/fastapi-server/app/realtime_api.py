# app/realtime_api.py  (파일명도 일관되게)
import json
from typing import List, Dict
from fastapi import APIRouter, HTTPException, Query
import redis.asyncio as aioredis
from app_config import settings
from redis_cache import redis_cache  # KST 일일 누적 minutes 사용

router = APIRouter(prefix="/realtime", tags=["realtime"])

_redis = None

async def get_redis():
    """DB1 강제 선택 (URL에 /1가 없을 경우 대비)"""
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )
        # settings.REDIS_DATABASE 가 있으면 그 값, 없으면 1
        db_idx = int(getattr(settings, "REDIS_DATABASE", 1))
        try:
            await _redis.execute_command("SELECT", db_idx)
        except Exception:
            pass
    return _redis

def parse_fields(fields: dict) -> dict:
    """XADD된 문자열/JSON 문자열을 dict로 역직렬화"""
    out = {}
    for k, v in fields.items():
        if isinstance(v, str) and v and v[0] in "{[":
            try:
                out[k] = json.loads(v)
                continue
            except Exception:
                pass
        out[k] = v
    return out

@router.get("/latest/{device_id}")
async def get_latest_realtime(device_id: str) -> Dict:
    """
    최신 센서/집중도 + (KST 기준) 일일 누적 순공시간(분) 반환
    - timestamp_kst 가 있으면 그대로 사용
    - 필드 문자열/JSON 문자열 안전 파싱
    """
    r = await get_redis()
    entries = await r.xrevrange(settings.REDIS_STREAM_KEY, count=500)

    latest = None
    for _, fields in entries:
        data = parse_fields(fields)
        if data.get("device_id") == device_id:
            latest = data
            break

    # (일일 누적) KST ZSET에서 조회
    minutes = await redis_cache.get_today_device_score_minutes(device_id)

    if not latest:
        # 최소 형태라도 반환
        raise HTTPException(status_code=404, detail="No data for this device")

    # 숫자 변환 안전 처리
    conc = latest.get("concentration")
    try:
        conc = float(conc) if conc is not None else None
    except Exception:
        conc = None

    pst = latest.get("pure_study_time")
    try:
        pst = int(pst) if pst is not None else None
    except Exception:
        pst = None

    return {
        "device_id": device_id,
        "timestamp_kst": latest.get("timestamp_kst"),  # 퍼블리셔가 넣어준 KST 그대로
        "concentration": conc,
        "sensor": latest.get("sensor") or {},
        # 화면 표시는 일일 누적 분(minutes)이 직관적이면 minutes 사용, 아니면 pst 사용
        "pure_study_time": minutes if minutes is not None else (pst or 0),
        "_raw": latest,
    }

@router.get("/series/{device_id}")
async def get_series(device_id: str, limit: int = Query(288, ge=1, le=2000)) -> List[Dict]:
    """
    최근 limit개 시계열 (최대 24h@5s = 17,280 까지 여유)
    - timestamp_kst 우선 사용
    """
    r = await get_redis()
    # 여유 있게 더 읽고 필터
    entries = await r.xrevrange(settings.REDIS_STREAM_KEY, count=limit * 3)

    series: List[Dict] = []
    for _, fields in entries:
        data = parse_fields(fields)
        if data.get("device_id") != device_id:
            continue

        conc = data.get("concentration")
        try:
            conc = float(conc) if conc is not None else None
        except Exception:
            conc = None

        pst = data.get("pure_study_time")
        try:
            pst = int(pst) if pst is not None else None
        except Exception:
            pst = None

        series.append({
            "timestamp_kst": data.get("timestamp_kst"),
            "concentration": conc,
            "pure_study_time": pst,
            "sensor": data.get("sensor") or {},
        })
        if len(series) >= limit:
            break

    return list(reversed(series))  # 시간 오름차순
