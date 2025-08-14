# app/realtime_api.py
import json
from typing import List, Dict, Optional
from fastapi import APIRouter, HTTPException, Query
import redis.asyncio as aioredis
from app_config import settings
from redis_cache import redis_cache  # KST 일일 누적 minutes 사용
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

router = APIRouter(prefix="/realtime", tags=["realtime"])

_redis = None
KST = ZoneInfo("Asia/Seoul")


async def get_redis():
    """DB 인덱스 강제 선택 (URL에 /{db} 미포함 대비)"""
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(
            settings.REDIS_URL, encoding="utf-8", decode_responses=True
        )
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


def _to_float(x: Optional[object]) -> Optional[float]:
    if x is None:
        return None
    try:
        return float(x)
    except Exception:
        try:
            return float(str(x))
        except Exception:
            return None


# -------------------- latest --------------------
@router.get("/latest/{device_id}")
async def get_latest_realtime(device_id: str) -> Dict:
    r = await get_redis()
    entries = await r.xrevrange(settings.REDIS_STREAM_KEY, count=500)

    latest = None
    for _, fields in entries:
        data = parse_fields(fields)
        if str(data.get("device_id")) == str(device_id):
            latest = data
            break

    minutes = await redis_cache.get_today_device_score_minutes(device_id)

    if not latest:
        # 404 대신 빈 값으로 200 반환
        return {
            "device_id": device_id,
            "timestamp_kst": None,
            "concentration": None,
            "sensor": {},
            "pure_study_time": minutes or 0,
            "_raw": None,
        }

    conc = _to_float(latest.get("concentration"))
    # 단위는 0~10.00 기준 (자동 스케일링/퍼센트 변환 없음)

    pst = latest.get("pure_study_time")
    try:
        pst = int(pst) if pst is not None else None
    except Exception:
        pst = None

    return {
        "device_id": device_id,
        "timestamp_kst": latest.get("timestamp_kst"),
        "concentration": conc,
        "sensor": latest.get("sensor") or {},
        "pure_study_time": minutes if minutes is not None else (pst or 0),
        "_raw": latest,
    }


# -------------------- raw series (최근 N개) --------------------
@router.get("/series/{device_id}")
async def get_series(
    device_id: str,
    limit: int = Query(288, ge=1, le=2000)
) -> List[Dict]:
    """
    최근 limit개 시계열
    - timestamp_kst 우선 사용
    - concentration은 0~10 스케일로 그대로 반환
    """
    r = await get_redis()
    entries = await r.xrevrange(settings.REDIS_STREAM_KEY, count=limit * 3)

    series: List[Dict] = []
    for _, fields in entries:
        data = parse_fields(fields)
        if str(data.get("device_id")) != str(device_id):
            continue

        conc = _to_float(data.get("concentration"))
        pst = data.get("pure_study_time")
        try:
            pst = int(pst) if pst is not None else None
        except Exception:
            pst = None

        series.append({
            "timestamp_kst": data.get("timestamp_kst"),
            "concentration": conc,          # 0~10 그대로
            "pure_study_time": pst,
            "sensor": data.get("sensor") or {},
        })
        if len(series) >= limit:
            break

    return list(reversed(series))  # 시간 오름차순


# -------------------- 세션 윈도우 --------------------
@router.get("/sessions/{device_id}/window")
async def get_sessions_window(
    device_id: str,
    hours: int = Query(12, ge=1, le=24),
    gap_seconds: int = Query(90, ge=5, le=600),
    max_scan: int = Query(9000, ge=100, le=20000),
):
    """
    Redis Stream에서 해당 디바이스의 '최근 N시간' 구간만 읽어
    '공부한 구간'만 세션으로 묶어서 반환.
    - 비어있는 구간은 내보내지 않음 (세션 없음)
    - concentration 단위는 0~10.00 기준
    - pure_study_time이 단조 증가하는 시점은 '학습'으로 간주
    """
    r = await get_redis()

    # 넉넉히 읽어서 디바이스/시간 필터링 (최근 → 과거)
    entries = await r.xrevrange(settings.REDIS_STREAM_KEY, count=max_scan)

    # 윈도우 경계(KST 기준)
    end_kst = datetime.now(KST)
    start_kst = end_kst - timedelta(hours=hours)

    rows = []
    for _, fields in entries:
        data = parse_fields(fields)
        if str(data.get("device_id")) != str(device_id):
            continue

        ts_str = data.get("timestamp_kst") or data.get("timestamp")
        if not ts_str:
            continue
        try:
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            ts = (ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)).astimezone(KST)
        except Exception:
            continue

        if not (start_kst <= ts <= end_kst):
            continue

        conc = _to_float(data.get("concentration"))  # 0~10
        pst = None
        try:
            val = data.get("pure_study_time")
            pst = int(val) if val is not None else None
        except Exception:
            pst = None

        rows.append({"ts": ts, "concentration": conc, "pure_study_time": pst})

    rows.sort(key=lambda x: x["ts"])

    # 분 단위로 평균 농도 + 공부 플래그
    # 공부 판단: (1) pure_study_time 증가 or (2) concentration >= 5.0 (0~10 스케일)
    CONC_THRESHOLD = 5.0
    per_minute = {}  # minute_kst -> {"concs":[...], "studied":bool}
    last_pst = None
    for rrow in rows:
        m = rrow["ts"].replace(second=0, microsecond=0)
        inc = False
        if rrow["pure_study_time"] is not None and last_pst is not None:
            if rrow["pure_study_time"] > last_pst:
                inc = True
        if rrow["pure_study_time"] is not None:
            last_pst = rrow["pure_study_time"]

        conc_val = _to_float(rrow["concentration"]) or 0.0
        conc_ok = conc_val >= CONC_THRESHOLD
        studied = inc or conc_ok

        slot = per_minute.get(m)
        if not slot:
            slot = {"concs": [], "studied": False}
            per_minute[m] = slot
        if rrow["concentration"] is not None:
            slot["concs"].append(conc_val)
        slot["studied"] = slot["studied"] or studied

    minutes_sorted = sorted(per_minute.keys())
    sessions = []
    if minutes_sorted:
        # minute 평균 conc (공부한 분만 세션으로 묶기)
        min_avg = {}
        for m in minutes_sorted:
            cs = per_minute[m]["concs"]
            min_avg[m] = (sum(cs) / len(cs)) if cs else None

        GAP = timedelta(seconds=gap_seconds)
        cur_start = None
        cur_end = None
        conc_sum = 0.0
        conc_cnt = 0

        def _push():
            if cur_start and cur_end:
                minutes_len = int((cur_end - cur_start).total_seconds() // 60)
                sessions.append({
                    "start": cur_start.isoformat(),
                    "end": cur_end.isoformat(),
                    "minutes": minutes_len,
                    "avg_concentration": round(conc_sum / conc_cnt, 4) if conc_cnt else None
                })

        prev_min = None
        for m in minutes_sorted:
            if not per_minute[m]["studied"]:
                if cur_start:
                    _push()
                    cur_start = cur_end = None
                    conc_sum = 0.0
                    conc_cnt = 0
                prev_min = m
                continue

            if cur_start is None:
                cur_start = m
                cur_end = m + timedelta(minutes=1)
                if min_avg[m] is not None:
                    conc_sum += min_avg[m]
                    conc_cnt += 1
            else:
                gap = (m - (prev_min + timedelta(minutes=1))) if prev_min else None
                if gap is not None and gap > GAP:
                    _push()
                    cur_start = m
                    cur_end = m + timedelta(minutes=1)
                    conc_sum = 0.0
                    conc_cnt = 0
                    if min_avg[m] is not None:
                        conc_sum += min_avg[m]
                        conc_cnt += 1
                else:
                    cur_end = m + timedelta(minutes=1)
                    if min_avg[m] is not None:
                        conc_sum += min_avg[m]
                        conc_cnt += 1
            prev_min = m

        if cur_start:
            _push()

    total_minutes = sum(s["minutes"] for s in sessions)
    conc_vals = []
    for s in sessions:
        if s["avg_concentration"] is not None:
            conc_vals += [s["avg_concentration"]] * max(1, s["minutes"])
    avg_concentration = round(sum(conc_vals) / len(conc_vals), 2) if conc_vals else None

    return {
        "device_id": device_id,
        "window_start_kst": start_kst.isoformat(timespec="seconds"),
        "window_end_kst": end_kst.isoformat(timespec="seconds"),
        "hours": hours,
        "total_minutes": total_minutes,
        "avg_concentration": avg_concentration,
        "sessions": sessions,
    }

@router.get("/sessions/{device_id}")
async def get_sessions_compat(
        device_id: str,
        hours: int = Query(12, ge=1, le=24),
        gap_seconds: int = Query(90, ge=5, le=600),
        max_scan: int = Query(9000, ge=100, le=20000),
):
    # 기존 구현 재사용
    return await get_sessions_window(
        device_id=device_id,
        hours=hours,
        gap_seconds=gap_seconds,
        max_scan=max_scan,
    )

# -------------------- concentration timeseries (집중도 전용) --------------------
@router.get("/timeseries/{device_id}")
async def get_timeseries(
    device_id: str,
    hours: int = Query(12, ge=1, le=48),
    bucket_sec: int = Query(60, ge=5, le=3600),
    fill: str = Query("prev", regex="^(prev|null)$"),
    paginate_count: int = Query(5000, ge=500, le=20000),
):
    """
    최근 N시간을 Redis Stream에서 읽어 **집중도(concentration)** 를 서버에서 버킷 집계해 반환.
    - 단위: 0~10.00 (자동 퍼센트 변환/스케일링 없음)
    - 타임라인/버킷 기준: KST
    - Mongo 사용 없이 Redis만 사용
    - XRANGE 페이지네이션으로 안전 수집
    반환:
    {
      "device_id": "...",
      "interval": "60s",
      "from_kst": "...",   # KST 정렬된 시작
      "to_kst": "...",     # KST 정렬된 끝
      "points": [{"t": ISO8601(KST), "concentration": float|None}, ...]
    }
    """
    r = await get_redis()

    # 시간 범위(KST)
    now_kst = datetime.now(KST)
    end_kst = now_kst
    start_kst = end_kst - timedelta(hours=hours)

    # KST 버킷 경계 정렬
    def floor_to_bucket_kst(dt_kst: datetime) -> datetime:
        sec = int(dt_kst.timestamp())
        floored = sec - (sec % bucket_sec)
        return datetime.fromtimestamp(floored, tz=KST)

    start_kst_aligned = floor_to_bucket_kst(start_kst)
    end_kst_aligned = floor_to_bucket_kst(end_kst)

    # Redis Stream ID 범위(UTC ms)
    def to_ms_utc(dt):
        return int(dt.astimezone(timezone.utc).timestamp() * 1000)

    start_id = f"{to_ms_utc(start_kst_aligned)}-0"
    end_id = f"{to_ms_utc(end_kst_aligned)}-9999"

    stream_key = settings.REDIS_STREAM_KEY

    # XRANGE 페이지네이션 수집
    batch_start = start_id
    entries = []
    while True:
        batch = await r.xrange(stream_key, min=batch_start, max=end_id, count=paginate_count)
        if not batch:
            break
        entries.extend(batch)
        if len(batch) < paginate_count:
            break
        last_ts, last_seq = batch[-1][0].split("-")
        next_seq = str(int(last_seq) + 1)
        batch_start = f"{last_ts}-{next_seq}"

    # 버킷 집계 (key를 KST datetime으로 일관)
    def floor_bucket_kst(dt_kst: datetime) -> datetime:
        sec = int(dt_kst.timestamp())
        floored = sec - (sec % bucket_sec)
        return datetime.fromtimestamp(floored, tz=KST)

    acc: dict[datetime, dict] = {}  # {bucket_kst_dt: {"sum": float, "cnt": int}}

    for _id, fields in entries:
        data = parse_fields(fields)
        if str(data.get("device_id")) != str(device_id):
            continue

        ts_str = data.get("timestamp_kst")
        if not ts_str:
            # 퍼블리셔가 timestamp_kst를 넣도록 되어 있지만, 혹시 없으면 스킵
            continue

        try:
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            ts_kst = (ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)).astimezone(KST)
        except Exception:
            continue

        if ts_kst < start_kst_aligned or ts_kst > (end_kst_aligned + timedelta(seconds=bucket_sec)):
            continue

        conc = _to_float(data.get("concentration"))
        if conc is None:
            continue
        # 스케일 0~10 유지 (불량 값 방지용 클램프)
        if conc < 0:
            conc = 0.0
        elif conc > 10:
            conc = 10.0

        bkt = floor_bucket_kst(ts_kst)
        slot = acc.setdefault(bkt, {"sum": 0.0, "cnt": 0})
        slot["sum"] += conc
        slot["cnt"] += 1

    # 타임라인 생성 (KST ISO)
    points = []
    prev_val: Optional[float] = None
    cur_kst = start_kst_aligned
    end_inclusive = end_kst_aligned

    while cur_kst <= end_inclusive:
        slot = acc.get(cur_kst)
        if slot and slot["cnt"] > 0:
            val = slot["sum"] / slot["cnt"]
            prev_val = val
        else:
            if fill == "prev" and prev_val is not None:
                val = prev_val
            else:
                val = None

        points.append({
            "t": cur_kst.isoformat(timespec="seconds"),
            "concentration": round(val, 4) if isinstance(val, (int, float)) else None
        })
        cur_kst = cur_kst + timedelta(seconds=bucket_sec)

    return {
        "device_id": device_id,
        "interval": f"{bucket_sec}s",
        "from_kst": start_kst_aligned.isoformat(timespec="seconds"),
        "to_kst": end_kst_aligned.isoformat(timespec="seconds"),
        "points": points
    }