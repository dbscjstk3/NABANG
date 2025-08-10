# app/mongo_transfer.py
import asyncio
import logging
from datetime import datetime, timezone, timedelta, time
from typing import Any, Dict, Optional

import redis.asyncio as aioredis

from app_config import settings
from redis_cache import redis_cache
from mongo import mongo_db

logger = logging.getLogger("mongo_transfer")

LAST_ID_KEY = "mongo_transfer:last_id"  # 재시작 복구용 (Redis에 저장)

# ---------- 유틸 ----------

def floor_minute_utc(dt: datetime) -> datetime:
    """UTC 기준으로 분 단위 내림."""
    dt = dt.astimezone(timezone.utc)
    return dt.replace(second=0, microsecond=0, tzinfo=timezone.utc)

def minute_iso(dt_minute_utc: datetime) -> str:
    """UTC 분 키(멱등키): 예) 2025-08-09T02:31:00Z"""
    return dt_minute_utc.isoformat(timespec="minutes").replace("+00:00", "Z")

def parse_minute_iso(s: str) -> datetime:
    """minute_iso 문자열을 다시 UTC datetime으로."""
    if s.endswith("Z"):
        s = s.replace("Z", "+00:00")
    return datetime.fromisoformat(s).astimezone(timezone.utc)

def clamp(x: float, lo: float, hi: float) -> float:
    return lo if x < lo else hi if x > hi else x

def parse_timestamp(ts: Any, assume_tz: timezone = timezone.utc) -> datetime:
    """
    서버에서 넘긴 timestamp를 UTC aware datetime으로 파싱해서 반환.
    - epoch(초/밀리초) 또는 ISO 문자열(Z 포함/미포함) 모두 지원.
    - 공백 구분('YYYY-MM-DD HH:MM:SS') 및 슬래시('YYYY/MM/DD HH:MM:SS')도 허용.
    - timezone 정보가 빠진 문자열은 `assume_tz`(기본 UTC)로 가정.
    - 실패 시 현재 UTC 시각.
    """
    try:
        # 숫자형(epoch)
        if isinstance(ts, (int, float)):
            val = float(ts)
            if val > 1e12:  # 밀리초
                return datetime.fromtimestamp(val / 1000.0, tz=timezone.utc)
            return datetime.fromtimestamp(val, tz=timezone.utc)

        # 문자열
        if isinstance(ts, str):
            s = ts.strip()
            # 숫자형 문자열(epoch)
            if s.isdigit():
                val = float(s)
                if len(s) >= 13:
                    return datetime.fromtimestamp(val / 1000.0, tz=timezone.utc)
                return datetime.fromtimestamp(val, tz=timezone.utc)

            # ISO 8601 with Z → +00:00
            if s.endswith("Z"):
                s = s[:-1] + "+00:00"

            # T 또는 공백 구분 허용(예: "2025-08-10 12:34:56")
            s_try = s.replace(" ", "T")

            # timezone 포함된 ISO → 그대로 파싱
            try:
                dt = datetime.fromisoformat(s_try)
                if dt.tzinfo is None:
                    # timezone 없는 경우 assume_tz 적용
                    dt = dt.replace(tzinfo=assume_tz)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass

            # 슬래시 포맷 시도: "YYYY/MM/DD HH:MM:SS"
            try:
                from datetime import datetime as _dt
                dt = _dt.strptime(s, "%Y/%m/%d %H:%M:%S")
                dt = dt.replace(tzinfo=assume_tz)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass

            # 하이픈 포맷 시도: "YYYY-MM-DD HH:MM:SS"
            try:
                from datetime import datetime as _dt
                dt = _dt.strptime(s, "%Y-%m-%d %H:%M:%S")
                dt = dt.replace(tzinfo=assume_tz)
                return dt.astimezone(timezone.utc)
            except Exception:
                pass

    except Exception:
        pass

    return datetime.now(timezone.utc)

# ---------- 메인 클래스 ----------

class MongoTransfer:
    """
    Redis Streams(원본)를 읽어:
      1) MongoDB(sensor_data_raw)에 원본 저장 (UTC)
      2) 이벤트의 '이벤트 시각' 기준 분 버킷에 순공(min) 누적
      3) 분이 지난 버킷을 study_minutes 스트림에 delta로 발행 (멱등 minute_ts 포함)
    """
    def __init__(self):
        self.redis: Optional[aioredis.Redis] = None
        self.mongo = None
        self.last_id: str = "0-0"

        self.stream_key_raw = getattr(settings, "REDIS_STREAM_KEY", "mystream")
        self.stream_key_min = getattr(settings, "REDIS_STREAM_MINUTES_KEY", "study_minutes")

        # 분 버킷: {"2025-08-09T02:31:00Z": {"dev-1": 3, "dev-2": 1}}
        self.minute_bucket: Dict[str, Dict[str, int]] = {}
        self.current_minute: datetime = floor_minute_utc(datetime.now(timezone.utc))

    async def init_redis(self):
        if not self.redis:
            self.redis = aioredis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
            logger.info("[MongoTransfer] Redis 연결 완료")
            # last_id 복구
            try:
                v = await self.redis.get(LAST_ID_KEY)
                if v:
                    self.last_id = v
                    logger.info(f"[MongoTransfer] last_id 복구: {self.last_id}")
            except Exception as e:
                logger.warning(f"[MongoTransfer] last_id 복구 실패: {e}")

    async def init_mongo(self):
        if not self.mongo:
            self.mongo = mongo_db
            logger.info("[MongoTransfer] MongoDB 연결 완료")

    def _accumulate_minute(self, device_id: str, ts: datetime, pure_min: int):
        """
        이벤트 시각(UTC) 기준으로 해당 분에 누적.
        - device_id: 문자열 고정
        - pure_min: 분 단위(음수 방지)
        """
        key = minute_iso(floor_minute_utc(ts))
        bucket = self.minute_bucket.setdefault(key, {})
        bucket[device_id] = bucket.get(device_id, 0) + max(0, int(pure_min))

    async def _flush_due_buckets(self, now_utc: datetime):
        """
        현재 분(now_min)보다 과거인 모든 minute_bucket을 flush.
        late event(지연 도착)도 다음 루프에서 자연스럽게 flush됨.
        """
        now_min = floor_minute_utc(now_utc)
        due_keys = [k for k in list(self.minute_bucket.keys()) if parse_minute_iso(k) < now_min]

        for mkey in sorted(due_keys):
            bucket = self.minute_bucket.pop(mkey, {})
            if not bucket:
                continue
            # 각 device의 delta 발행
            for device_id, delta in bucket.items():
                if delta <= 0:
                    continue
                await self.redis.xadd(self.stream_key_min, {
                    "device_id": device_id,         # 문자열
                    "delta_minutes": str(delta),    # 문자열로 넣어도 무방
                    "minute_ts": mkey,              # 멱등키 (UTC 분 ISO)
                    "source": "mongo_transfer"
                })
            logger.info(f"[MongoTransfer] 분 delta 발행 {len(bucket)}건 - {mkey}")

        # 화면용 로그를 위해 현재 분 업데이트(선택)
        self.current_minute = now_min

    async def _seconds_until_midnight_utc(self) -> int:
        now = datetime.utcnow()
        midnight = datetime.combine((now + timedelta(days=1)).date(), time.min)
        return int((midnight - now).total_seconds())

    async def _seconds_until_midnight_kst(self) -> int:
        """
        한국시간(KST, UTC+9) 기준 자정까지 남은 초.
        """
        now_kst = datetime.utcnow() + timedelta(hours=9)
        midnight_kst = datetime.combine((now_kst + timedelta(days=1)).date(), time.min)
        return int((midnight_kst - now_kst).total_seconds())

    async def transfer_loop(self):
        await self.init_redis()
        await self.init_mongo()
        collection = self.mongo["sensor_data_raw"]

        while True:
            try:
                streams = await self.redis.xread(
                    {self.stream_key_raw: self.last_id},
                    count=1000,
                    block=1000
                )
                docs = []
                if streams:
                    for _, entries in streams:
                        for msg_id, fields in entries:
                            self.last_id = msg_id

                            # ---- 파싱/정규화 (기존대로) ----
                            device_id = str(fields["device_id"])
                            minutes = int(fields.get("pure_study_time", 0))  # 그 분에 해당하는 분수라고 가정
                            ts_aware = parse_timestamp(fields.get("timestamp"))  # aware(UTC)
                            ts_utc_naive = ts_aware.astimezone(timezone.utc).replace(tzinfo=None)  # BSON에는 naive(UTC)로 저장

                            doc = {
                                "device_id": device_id,
                                "concentration": round(float(fields["concentration"]), 2) if "concentration" in fields else None,
                                "pure_study_time": minutes,
                                "sensor": fields.get("sensor"),
                                "timestamp": ts_utc_naive
                            }
                            docs.append(doc)

                            # ---- 랭킹 멱등 증가 ----
                            # 분 단위 키 (UTC, 초/나노 0으로)
                            minute_key = minute_iso(ts_aware)
                            dedupe_key = f"ranked:minute:{device_id}"
                            # 처음 보는 분 키면 1 반환
                            added = await self.redis.sadd(dedupe_key, minute_key)
                            if added == 1 and minutes > 0:
                                await redis_cache.incr_study_time_device(device_id, 1)
                                await self.redis.expire(dedupe_key, await self._seconds_until_midnight_kst())

                    if docs:
                        await collection.insert_many(docs)
                        logger.info(f"[MongoTransfer] {len(docs)}건 MongoDB 저장")
                        await self.redis.set(LAST_ID_KEY, self.last_id)

                await asyncio.sleep(60)

            except Exception as e:
                logger.error(f"[MongoTransfer] 에러 발생: {e}. 5초 후 재시도")
                await asyncio.sleep(5)

mongo_transfer = MongoTransfer()