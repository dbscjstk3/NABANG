# app/ranking_sync.py
import logging
from datetime import datetime, timedelta, time as dtime, timezone
from typing import Dict, Tuple, List, Any, Optional
from zoneinfo import ZoneInfo

from mongo import mongo_db
from redis_cache import redis_cache

log = logging.getLogger("ranking-sync")
KST = ZoneInfo("Asia/Seoul")


def _parse_target(date_str: Optional[str]) -> Tuple[str, datetime, datetime, str]:
    """
    date_str: 'YYYY-MM-DD' | 'YYYYMMDD' | None('today')
    return: (ymd, start_utc, end_utc, yyyy_mm_dd)
    """
    if not date_str or date_str.lower() == "today":
        day = datetime.now(KST).date()
    else:
        s = date_str.replace("-", "")
        day = datetime.strptime(s, "%Y%m%d").date()

    start_local = datetime.combine(day, dtime.min, tzinfo=KST)
    end_local = start_local + timedelta(days=1)
    start_utc = start_local.astimezone(timezone.utc)
    end_utc = end_local.astimezone(timezone.utc)

    ymd = day.strftime("%Y%m%d")
    yyyy_mm_dd = day.strftime("%Y-%m-%d")
    return ymd, start_utc, end_utc, yyyy_mm_dd


async def _fetch_daily_summary(yyyy_mm_dd: str, start_utc: datetime, end_utc: datetime) -> List[Dict[str, Any]]:
    """
    daily_summary에서 대상일 문서 조회 (문자열 날짜/ISODate 모두 커버)
    projection: device_id, sum_pure_study_time
    """
    col = mongo_db["daily_summary"]
    query = {
        "$or": [
            {"date": yyyy_mm_dd},                   # 문자열 날짜
            {"date": {"$gte": start_utc, "$lt": end_utc}},  # ISODate
        ]
    }
    proj = {"_id": 0, "device_id": 1, "sum_pure_study_time": 1}
    log.info("[sync] mongo query=%s", query)
    cur = col.find(query, proj)
    docs = await cur.to_list(None)
    return docs


def _shape_max_per_device(docs: List[Dict[str, Any]]) -> Dict[str, int]:
    """
    동일 device_id 여러 건이면 최댓값 유지
    """
    out: Dict[str, int] = {}
    for d in docs:
        dev = str(d.get("device_id") or "").strip()
        mins = d.get("sum_pure_study_time")
        try:
            mins = int(mins)
        except Exception:
            continue
        if not dev:
            continue
        prev = out.get(dev, 0)
        if mins > prev:
            out[dev] = mins
    return out


async def sync_mongo_daily_to_redis(date_str: Optional[str] = None, dry_run: bool = False) -> Dict[str, Any]:
    """
    Mongo(daily_summary) -> Redis ZSET(ranking:study_time_device:YYYYMMDD)
    - score: 분(min), member: device_id
    - set_study_time_device_max() 사용 → KST 자정까지 TTL 자동 설정
    """
    ymd, start_utc, end_utc, yyyy_mm_dd = _parse_target(date_str)
    docs = await _fetch_daily_summary(yyyy_mm_dd, start_utc, end_utc)
    shaped = _shape_max_per_device(docs)

    log.info("[sync] fetched=%d shaped(devices)=%d date=%s", len(docs), len(shaped), ymd)

    updated = 0
    if not dry_run:
        # 개별 set은 내부에서 ZADD GT + TTL 처리
        for dev, mins in shaped.items():
            try:
                await redis_cache.set_study_time_device_max(dev, mins)
                updated += 1
            except Exception as e:
                log.warning("[sync] redis update fail dev=%s mins=%s err=%s", dev, mins, e)
    else:
        log.info("[sync] DRY-RUN enabled. No write to Redis.")

    # 샘플 상위 몇 개 조회(확인용)
    top = []
    try:
        items = await redis_cache.get_study_time_ranking_device(5)
        top = [{"device_id": dev, "minutes": int(score)} for dev, score in items]
    except Exception:
        pass

    return {
        "date": ymd,
        "count_docs": len(docs),
        "count_devices": len(shaped),
        "updated": updated,
        "top_sample": top,
    }
