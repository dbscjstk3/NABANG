# app/realtime_api.py
import json
from typing import List, Dict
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

# app/realtime_api.py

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
        # ✅ 404 대신 빈 값으로 200 반환 (초기 진입 404 로그 제거)
        return {
            "device_id": device_id,
            "timestamp_kst": None,
            "concentration": None,
            "sensor": {},
            "pure_study_time": minutes or 0,
            "_raw": None,
        }

    # 이하 기존 로직 유지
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
        "timestamp_kst": latest.get("timestamp_kst"),
        "concentration": conc,
        "sensor": latest.get("sensor") or {},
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
    - 농도는 0~1로 저장돼도 자동으로 %로 보정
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

        # KST 타임스탬프가 들어오도록 퍼블리셔가 구성돼 있음
        ts_str = data.get("timestamp_kst")
        if not ts_str:
            # 혹시 누락 시 UTC timestamp(naive/aware)를 KST로 보정
            # publish_to_redis에서 넣기 때문에 일반적으로는 안탐
            ts_str = data.get("timestamp")
        try:
            # ex) "2025-08-12T14:03:05+09:00" 또는 "2025-08-12T14:03:05"
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            if ts.tzinfo is None:
                # naive는 UTC로 보고 KST 변환
                ts = ts.replace(tzinfo=timezone.utc).astimezone(KST)
            else:
                ts = ts.astimezone(KST)
        except Exception:
            continue

        if ts < start_kst:
            # entries가 최신→과거 순이라 여기서 끊어도 됨
            # (하지만 다른 device 섞일 수 있어 완전한 조기중단은 보수적으로 생략)
            pass

        conc = data.get("concentration")
        pst  = None
        try:
            val = data.get("pure_study_time")
            pst = int(val) if val is not None else None
        except Exception:
            pst = None

        if start_kst <= ts <= end_kst:
            rows.append({"ts": ts, "concentration": conc, "pure_study_time": pst})

    # 시간 오름차순 정렬
    rows.sort(key=lambda x: x["ts"])

    # 분 단위로 뭉쳐 평균 농도 계산 + 공부 플래그 만들기
    # 공부 판단: (1) pure_study_time 증가 or (2) concentration >= 50
    CONC_THRESHOLD = 5.0
    per_minute = {}  # minute_kst -> {"concs":[...], "studied":bool}
    last_pst = None
    for r in rows:
        m = r["ts"].replace(second=0, microsecond=0)
        inc = False
        if r["pure_study_time"] is not None and last_pst is not None:
            if r["pure_study_time"] > last_pst:
                inc = True
        if r["pure_study_time"] is not None:
            last_pst = r["pure_study_time"]
        conc_ok = (r["concentration"] or 0) >= CONC_THRESHOLD
        studied = inc or conc_ok

        slot = per_minute.get(m)
        if not slot:
            slot = {"concs": [], "studied": False}
            per_minute[m] = slot
        if r["concentration"] is not None:
            slot["concs"].append(r["concentration"])
        slot["studied"] = slot["studied"] or studied

    minutes_sorted = sorted(per_minute.keys())
    sessions = []
    if minutes_sorted:
        # minute 평균 conc (공부한 분만 세션으로 묶기)
        min_avg = {}
        for m in minutes_sorted:
            cs = per_minute[m]["concs"]
            min_avg[m] = (sum(cs)/len(cs)) if cs else None

        GAP = timedelta(seconds=gap_seconds)
        cur_start = None
        cur_end = None
        conc_sum = 0.0
        conc_cnt = 0

        def _push():
            if cur_start and cur_end:
                minutes = int((cur_end - cur_start).total_seconds() // 60)
                sessions.append({
                    "start": cur_start.isoformat(),
                    "end": cur_end.isoformat(),
                    "minutes": minutes,
                    "avg_concentration": round(conc_sum/conc_cnt, 4) if conc_cnt else None
                })

        prev_min = None
        for m in minutes_sorted:
            if not per_minute[m]["studied"]:
                # 공부아닌 분에서 세션 끊기
                if cur_start:
                    _push()
                    cur_start = cur_end = None
                    conc_sum = 0.0
                    conc_cnt = 0
                prev_min = m
                continue

            # 공부 분
            if cur_start is None:
                # 새 세션 시작
                cur_start = m
                cur_end   = m + timedelta(minutes=1)
                if min_avg[m] is not None:
                    conc_sum += min_avg[m]
                    conc_cnt += 1
            else:
                # 이어질 수 있나? (간격 확인)
                gap = (m - (prev_min + timedelta(minutes=1))) if prev_min else None
                if gap is not None and gap > GAP:
                    # 끊기고 새 세션
                    _push()
                    cur_start = m
                    cur_end   = m + timedelta(minutes=1)
                    conc_sum = 0.0
                    conc_cnt = 0
                    if min_avg[m] is not None:
                        conc_sum += min_avg[m]
                        conc_cnt += 1
                else:
                    # 연장
                    cur_end = m + timedelta(minutes=1)
                    if min_avg[m] is not None:
                        conc_sum += min_avg[m]
                        conc_cnt += 1
            prev_min = m
        # 마지막 세션 push
        if cur_start:
            _push()

    total_minutes = sum(s["minutes"] for s in sessions)
    # 가중 평균(분 가중)
    conc_vals = []
    for s in sessions:
        if s["avg_concentration"] is not None:
            conc_vals += [s["avg_concentration"]] * max(1, s["minutes"])
    avg_concentration = round(sum(conc_vals)/len(conc_vals), 2) if conc_vals else None

    return {
        "device_id": device_id,
        "window_start_kst": start_kst.isoformat(timespec="seconds"),
        "window_end_kst": end_kst.isoformat(timespec="seconds"),
        "hours": hours,
        "total_minutes": total_minutes,
        "avg_concentration": avg_concentration,
        "sessions": sessions,  # 비어있는 구간은 애초에 안 나감
    }

@router.get("/timeseries/{device_id}")
async def get_timeseries(
    device_id: str,
    hours: int = Query(12, ge=1, le=48),
    bucket_sec: int = Query(60, ge=5, le=3600),
    fill: str = Query("prev", regex="^(prev|null)$"),
    paginate_count: int = Query(5000, ge=500, le=20000),
):
    """
    최근 N시간을 Redis Stream에서 읽어 서버에서 분 버킷으로 집계하여 반환.
    - 입력: device_id, hours(기본 12), bucket_sec(기본 60), fill(prev|null)
    - Mongo 사용 없이 Redis만 사용
    - XRANGE를 여러 번 호출(paginate_count 단위)하여 안전하게 수집
    반환:
    {
      "device_id": "...",
      "interval": "60s",
      "from_kst": "...",
      "to_kst": "...",
      "points": [{"t": ISO8601(KST), "tmp": float|None, "humidity": float|None, "illuminance": float|None}, ...]
    }
    """
    r = await get_redis()

    # 시간 범위(KST 기준 요청이 많으므로 응답 타임스탬프는 KST로 표기)
    end_kst = datetime.now(KST)
    start_kst = end_kst - timedelta(hours=hours)

    # Redis Stream의 ID 범위(ms-*)로 변환 (Stream ID는 UTC 기준이지만 payload에 timestamp_kst 있음)
    def to_ms(dt):
        return int(dt.timestamp() * 1000)

    start_id = f"{to_ms(start_kst.astimezone(timezone.utc))}-0"
    end_id   = f"{to_ms(end_kst.astimezone(timezone.utc))}-9999"

    stream_key = settings.REDIS_STREAM_KEY

    # 페이지네이션으로 XRANGE 수집
    entries = []
    last_id = start_id
    while True:
        batch = await r.xrange(stream_key, min=last_id, max=end_id, count=paginate_count)
        if not batch:
            break
        entries.extend(batch)
        if len(batch) < paginate_count:
            break
        # 다음 페이지 시작 ID (마지막 ID의 시퀀스를 +1)
        last_ts, last_seq = batch[-1][0].split("-")
        next_seq = str(int(last_seq) + 1)
        last_id = f"{last_ts}-{next_seq}"

    # 버킷 집계 (기본 60초)
    bucket_ms = bucket_sec * 1000

    def floor_bucket_ms(ts_ms: int) -> int:
        return ts_ms - (ts_ms % bucket_ms)

    acc = {}  # bucket_ms -> {"sum_tmp":..,"sum_h":..,"sum_l":..,"cnt_t":..,"cnt_h":..,"cnt_l":..}
    for _id, fields in entries:
        data = parse_fields(fields)
        if str(data.get("device_id")) != str(device_id):
            continue

        # timestamp_kst 우선 사용; 없으면 skip
        ts_str = data.get("timestamp_kst")
        if not ts_str:
            continue
        try:
            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
            ts_utc = ts.astimezone(timezone.utc)
            ts_ms = int(ts_utc.timestamp() * 1000)
        except Exception:
            continue

        if ts < start_kst or ts > end_kst:
            continue

        s = data.get("sensor") or {}
        def fnum(v):
            try:
                return float(v)
            except Exception:
                return None

        tmp = fnum(s.get("tmp"))
        hum = fnum(s.get("humidity"))
        ill = fnum(s.get("illuminance"))

        b = floor_bucket_ms(ts_ms)
        slot = acc.setdefault(b, {"sum_tmp":0.0, "sum_h":0.0, "sum_l":0.0, "cnt_t":0, "cnt_h":0, "cnt_l":0})

        if tmp is not None:
            slot["sum_tmp"] += tmp
            slot["cnt_t"] += 1
        if hum is not None:
            slot["sum_h"] += hum
            slot["cnt_h"] += 1
        if ill is not None:
            slot["sum_l"] += ill
            slot["cnt_l"] += 1

    # 타임라인 생성 (KST ISO로 표기)
    points = []
    cur = start_kst.astimezone(timezone.utc)
    end = end_kst.astimezone(timezone.utc)

    prev_val = {"tmp": None, "humidity": None, "illuminance": None}

    while cur <= end:
        cur_ms = int(cur.timestamp() * 1000)
        slot = acc.get(cur_ms)

        if slot:
            cur_val = {
                "tmp": (slot["sum_tmp"] / slot["cnt_t"]) if slot["cnt_t"] else None,
                "humidity": (slot["sum_h"] / slot["cnt_h"]) if slot["cnt_h"] else None,
                "illuminance": (slot["sum_l"] / slot["cnt_l"]) if slot["cnt_l"] else None,
            }
            # prev 갱신: None은 이전값 유지
            prev_val = {k: (cur_val[k] if cur_val[k] is not None else prev_val[k]) for k in prev_val}
        else:
            if fill == "prev" and any(v is not None for v in prev_val.values()):
                cur_val = prev_val.copy()
            else:
                cur_val = {"tmp": None, "humidity": None, "illuminance": None}

        points.append({
            "t": cur.astimezone(KST).isoformat(timespec="seconds"),
            **cur_val
        })
        cur = cur + timedelta(milliseconds=bucket_ms)

    return {
        "device_id": device_id,
        "interval": f"{bucket_sec}s",
        "from_kst": start_kst.isoformat(timespec="seconds"),
        "to_kst": end_kst.isoformat(timespec="seconds"),
        "points": points
    }