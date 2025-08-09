# app/mongo_transfer.py
import asyncio
import logging
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional

from motor.motor_asyncio import AsyncIOMotorClient
import redis.asyncio as aioredis

from app_config import settings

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

def parse_timestamp(ts: Any) -> datetime:
    """
    서버에서 넘긴 timestamp를 UTC로 파싱.
    - epoch(초/밀리초) 또는 ISO 문자열(Z 포함) 모두 지원.
    - 실패 시 현재 UTC 시각.
    """
    try:
        if isinstance(ts, (int, float)):
            val = float(ts)
            if val > 1e12:     # 밀리초
                return datetime.fromtimestamp(val / 1000.0, tz=timezone.utc)
            return datetime.fromtimestamp(val, tz=timezone.utc)

        if isinstance(ts, str):
            s = ts.strip()
            if s.isdigit():
                val = float(s)
                if len(s) >= 13:
                    return datetime.fromtimestamp(val / 1000.0, tz=timezone.utc)
                return datetime.fromtimestamp(val, tz=timezone.utc)
            if s.endswith("Z"):
                s = s.replace("Z", "+00:00")
            return datetime.fromisoformat(s).astimezone(timezone.utc)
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
            client = AsyncIOMotorClient(settings.MONGODB_URI)
            self.mongo = client[settings.MONGO_DATABASE]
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

    async def transfer_loop(self):
        await self.init_redis()
        await self.init_mongo()
        raw_coll = self.mongo["sensor_data_raw"]

        while True:
            try:
                # 원천 스트림 읽기 (최대 1000개, 1초 블록)
                streams = await self.redis.xread(
                    {self.stream_key_raw: self.last_id},
                    count=1000,
                    block=1000
                )

                docs = []
                if streams:
                    for _, entries in streams:
                        for msg_id, fields in entries:
                            self.last_id = msg_id  # 오프셋 갱신

                            # ---- 필드 파싱 & 정규화 ----
                            # device_id: 문자열 고정
                            device_raw = fields.get("device_id")
                            device_id = str(device_raw) if device_raw is not None else "unknown"

                            # concentration: 0~10, 소수 둘째자리
                            conc = clamp(float(fields.get("concentration", 0.0)), 0.0, 10.0)
                            conc = round(conc, 2)

                            # sensor: 소수 둘째자리 (없으면 None)
                            sensor = fields.get("sensor")
                            s_tmp = s_hum = s_illu = None
                            if isinstance(sensor, dict):
                                try:
                                    if sensor.get("tmp") is not None:
                                        s_tmp = round(float(sensor["tmp"]), 2)
                                    if sensor.get("humidity") is not None:
                                        s_hum = round(float(sensor["humidity"]), 2)
                                    if sensor.get("illuminance") is not None:
                                        s_illu = round(float(sensor["illuminance"]), 2)
                                except Exception:
                                    pass

                            # 순공시간: 분 단위(정수로 저장)
                            pst = fields.get("pure_study_time", 0)
                            pure_min = max(0, int(round(float(pst))))

                            # timestamp: UTC로 정규화
                            ts = parse_timestamp(fields.get("timestamp"))

                            # 1) Mongo raw 저장
                            docs.append({
                                "device_id": device_id,
                                "concentration": conc,
                                "sensor": {
                                    "tmp": s_tmp,
                                    "humidity": s_hum,
                                    "illuminance": s_illu
                                },
                                "pure_study_time": pure_min,
                                "timestamp": ts  # UTC aware datetime
                            })

                            # 2) 분 버킷 누적
                            self._accumulate_minute(device_id, ts, pure_min)

                    if docs:
                        result = await raw_coll.insert_many(docs)
                        logger.info(f"[MongoTransfer] {len(result.inserted_ids)}건 MongoDB 저장")

                    # last_id 영속화
                    await self.redis.set(LAST_ID_KEY, self.last_id)

                # 현재 시각 기준으로 flush가 필요한 분 버킷 처리(지연 이벤트 포함)
                await self._flush_due_buckets(datetime.now(timezone.utc))

                # 루프 템포: 데이터가 있으면 빠르게, 없으면 천천히
                await asyncio.sleep(0.2 if streams else 1.0)

            except Exception as e:
                logger.error(f"[MongoTransfer] 에러 발생: {e}. 5초 후 재시도")
                await asyncio.sleep(5)

mongo_transfer = MongoTransfer()