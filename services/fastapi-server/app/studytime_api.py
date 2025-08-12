# app/studytime_api.py
import math
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta, time, timezone, date
from zoneinfo import ZoneInfo

from fastapi import APIRouter, HTTPException, Query
from mongo import mongo_db

router = APIRouter(prefix="/studytime", tags=["studytime"])

KST = ZoneInfo("Asia/Seoul")

def _kst_day_bounds(target_date: Optional[str]) -> (datetime, datetime, str):
    """
    target_date: 'YYYY-MM-DD' or None -> today(KST)
    return: (start_utc_naive, end_utc_naive, yyyy_mm_dd)
    """
    if target_date:
        y, m, d = map(int, target_date.split("-"))
        kst_day = date(y, m, d)
    else:
        kst_day = datetime.now(KST).date()

    start_kst = datetime.combine(kst_day, time.min, tzinfo=KST)
    end_kst = start_kst + timedelta(days=1)

    start_utc = start_kst.astimezone(timezone.utc)
    end_utc = end_kst.astimezone(timezone.utc)

    # Mongo는 naive UTC로 저장되어 있음 → tzinfo 제거
    return (
        start_utc.replace(tzinfo=None),
        end_utc.replace(tzinfo=None),
        kst_day.isoformat()
    )

def _floor_minute(dt: datetime) -> datetime:
    return dt.replace(second=0, microsecond=0)

@router.get("/sessions/{device_id}")
async def get_sessions_for_day(
    device_id: str,
    date_str: Optional[str] = Query(None, alias="date")  # 'YYYY-MM-DD', 없으면 오늘(KST)
) -> Dict[str, Any]:
    """
    오늘(또는 지정일) KST 자정~자정 범위에서, pure_study_time>0 인 분만 모아
    '정보가 있는 시간대'로 세션을 묶어서 반환.
    """
    start_utc, end_utc, yyyy_mm_dd = _kst_day_bounds(date_str)

    # Mongo 쿼리 (sensor_data_raw): device_id + UTC 범위
    col = mongo_db["sensor_data_raw"]
    query = {
        "device_id": device_id,
        "timestamp": {"$gte": start_utc, "$lt": end_utc},
        "pure_study_time": {"$gt": 0}
    }
    proj = {"_id": 0, "timestamp": 1, "concentration": 1}
    cur = col.find(query, proj).sort("timestamp", 1)
    docs = await cur.to_list(None)

    if not docs:
        return {
            "date": yyyy_mm_dd,
            "device_id": device_id,
            "total_minutes": 0,
            "avg_concentration": None,
            "sessions": []
        }

    # 분 단위 dedup & per-minute concentration 평균
    per_minute: Dict[datetime, List[float]] = {}  # key: minute(KST), value: concentrations
    for d in docs:
        # DB의 timestamp는 naive UTC → aware UTC로
        ts_utc = d["timestamp"].replace(tzinfo=timezone.utc)
        ts_kst = ts_utc.astimezone(KST)
        minute_kst = _floor_minute(ts_kst)
        c = d.get("concentration")
        try:
            c = float(c) if c is not None else None
        except Exception:
            c = None

        if minute_kst not in per_minute:
            per_minute[minute_kst] = []
        if c is not None:
            per_minute[minute_kst].append(c)

    # 정렬된 분 목록
    minutes_sorted = sorted(per_minute.keys())
    if not minutes_sorted:
        return {
            "date": yyyy_mm_dd,
            "device_id": device_id,
            "total_minutes": 0,
            "avg_concentration": None,
            "sessions": []
        }

    # minute별 평균 concentration
    min_avg_c: Dict[datetime, float] = {}
    for m in minutes_sorted:
        vals = per_minute[m]
        if vals:
            min_avg_c[m] = sum(vals) / len(vals)

    # 세션화: 다음 minute가 이전 minute의 (끝=+60s)에서 90초 이내면 같은 세션
    GAP_SEC = 90
    sessions: List[Dict[str, Any]] = []
    cur_start = minutes_sorted[0]
    cur_end = cur_start + timedelta(minutes=1)
    conc_sum = min_avg_c.get(cur_start, 0.0)
    conc_cnt = 1 if cur_start in min_avg_c else 0

    for m in minutes_sorted[1:]:
        prev_end = cur_end
        gap = (m - prev_end).total_seconds()
        if gap <= GAP_SEC:
            # 이어짐 → 세션 연장
            cur_end = m + timedelta(minutes=1)
            if m in min_avg_c:
                conc_sum += min_avg_c[m]
                conc_cnt += 1
        else:
            # 세션 종료 & push
            minutes_len = int((cur_end - cur_start).total_seconds() // 60)
            sessions.append({
                "start": cur_start.isoformat(),
                "end": cur_end.isoformat(),
                "minutes": minutes_len,
                "avg_concentration": round(conc_sum / conc_cnt, 4) if conc_cnt > 0 else None
            })
            # 새 세션 시작
            cur_start = m
            cur_end = m + timedelta(minutes=1)
            if m in min_avg_c:
                conc_sum = min_avg_c[m]
                conc_cnt = 1
            else:
                conc_sum = 0.0
                conc_cnt = 0

    # 마지막 세션 push
    minutes_len = int((cur_end - cur_start).total_seconds() // 60)
    sessions.append({
        "start": cur_start.isoformat(),
        "end": cur_end.isoformat(),
        "minutes": minutes_len,
        "avg_concentration": round(conc_sum / conc_cnt, 4) if conc_cnt > 0 else None
    })

    total_minutes = sum(s["minutes"] for s in sessions)
    # 전체 평균은 minute 평균의 평균(분 수 가중치를 주려면 아래처럼 가중 평균도 가능)
    conc_vals = []
    for s in sessions:
        if s["avg_concentration"] is not None:
            # 분수 가중 평균
            conc_vals += [s["avg_concentration"]] * max(1, s["minutes"])
    avg_concentration = round(sum(conc_vals) / len(conc_vals), 4) if conc_vals else None

    return {
        "date": yyyy_mm_dd,
        "device_id": device_id,
        "total_minutes": total_minutes,
        "avg_concentration": avg_concentration,
        "sessions": sessions
    }