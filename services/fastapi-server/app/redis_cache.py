# app/redis_cache.py
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo
import json
import redis.asyncio as aioredis
from app_config import settings

KST = ZoneInfo("Asia/Seoul")

class RedisCacheManager:
    def __init__(self):
        # Redis URL 은 app_config.py 에 설정된 대로
        self.redis = aioredis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
        self._inited = False

    async def init(self):
        if self._inited:
            return
        try:
            await self.redis.execute_command("SELECT", int(settings.REDIS_DATABASE))
        except Exception:
            pass
        self._inited = True

    # 1) 센서 원시 스트림에 저장 + maxlen + 키 TTL 재설정
    async def add_to_stream(self, data: dict):
        await self.init()
        values = {k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else str(v))
                  for k, v in data.items()}
        await self.redis.xadd(settings.REDIS_STREAM_KEY, values, maxlen=settings.STREAM_MAXLEN, approximate=True)
        # 원한다면 TTL 설정 가능(스트림 자체 TTL은 운영정책에 따라)
        # await self.redis.expire(settings.REDIS_STREAM_KEY, 5 * 60)

    async def recent_from_stream(self, limit: int = 50) -> list[dict]:
        await self.init()
        entries = await self.redis.xrevrange(settings.REDIS_STREAM_KEY, count=limit)
        out = []
        for _id, fields in entries:
            obj = {"_stream_id": _id}
            for k, v in fields.items():
                if isinstance(v, str) and v and v[0] in "{[":
                    try:
                        obj[k] = json.loads(v)
                        continue
                    except Exception:
                        pass
                obj[k] = v
            out.append(obj)
        out.reverse()
        return out

    # 2) 최신 센서값: Hash 구조 + 60초 TTL
    async def set_latest_sensor(self, device_id: int, sensor_data: dict):
        key = f"sensor:latest:{device_id}"
        # 모든 센서 필드를 해시에 저장
        await self.redis.hset(key, mapping=sensor_data)
        await self.redis.expire(key, 60)

    # 3) 실시간 통계용 Hash (예: 평균, 합계 등) + 5분 TTL
    async def set_realtime_stats(self, device_id: int, stats: dict):
        key = f"stats:realtime:{device_id}"
        await self.redis.hset(key, mapping=stats)
        await self.redis.expire(key, 5 * 60)

    # TTL 유틸
    def _seconds_until_midnight_utc(self) -> int:
        now = datetime.utcnow()
        tomorrow = (now + timedelta(days=1)).date()
        midnight_utc = datetime.combine(tomorrow, dtime.min)
        return int((midnight_utc - now).total_seconds())

    def _seconds_until_midnight_kst(self) -> int:
        now = datetime.now(KST)
        tomorrow = (now + timedelta(days=1)).date()
        midnight_kst = datetime.combine(tomorrow, dtime.min, tzinfo=KST)
        return int((midnight_kst - now).total_seconds())

    def _today_key_kst(self, prefix: str) -> str:
        today_kst = datetime.now(KST).strftime("%Y%m%d")
        return f"{prefix}:{today_kst}"

    # 사용자 기준(참고)
    async def incr_study_time(self, device_id: str, user_id: str, minutes: float):
        await self.init()
        key = self._today_key_kst("ranking:study_time")
        await self.redis.zincrby(key, minutes, user_id)
        await self.redis.expire(key, self._seconds_until_midnight_kst())

    # 디바이스 기준 누적
    async def incr_study_time_device(self, device_id: str, minutes: float):
        await self.init()
        key = self._today_key_kst("ranking:study_time_device")
        await self.redis.zincrby(key, minutes, device_id)
        # KST 자정 만료가 직관적
        await self.redis.expire(key, self._seconds_until_midnight_kst())

    async def set_study_time_device_max(self, device_id: str, minutes: int):
        """오늘(KST) 디바이스 순공시간(분)을 점수로 설정. 단조 증가 가정 → 최댓값 유지"""
        await self.init()
        key = self._today_key_kst("ranking:study_time_device")
        try:
            # Redis >=5: GT 사용 가능(더 큰 값만 갱신)
            await self.redis.zadd(key, {device_id: float(minutes)}, gt=True)
        except TypeError:
            # 일부 드라이버에서 gt 옵션 미지원 시, 그냥 세팅
            await self.redis.zadd(key, {device_id: float(minutes)})
        await self.redis.expire(key, self._seconds_until_midnight_kst())

    async def get_study_time_ranking_device(self, top_n: int):
        await self.init()
        key = self._today_key_kst("ranking:study_time_device")
        return await self.redis.zrevrange(key, 0, top_n - 1, withscores=True)

    # 집중도(예시 그대로 유지)
    async def set_concentration_score(self, device_id: int, user_id: str, score: float):
        await self.init()
        today = datetime.utcnow().strftime("%Y%m%d")
        key = f"ranking:concentration:{today}"
        await self.redis.zadd(key, {user_id: score})
        await self.redis.expire(key, self._seconds_until_midnight_utc())

    async def set_challenge_status(self, user_id: str, challenge_id: str, completed: bool):
        await self.init()
        key = f"challenge:status:{user_id}"
        field = str(challenge_id)
        value = "1" if completed else "0"
        await self.redis.hset(key, field, value)

        now = datetime.utcnow()
        reset_date = now.date()
        if now.hour >= 3:
            reset_date = reset_date + timedelta(days=1)
        reset_time = datetime.combine(reset_date, dtime(hour=3))
        seconds = int((reset_time - now).total_seconds())
        await self.redis.expire(key, seconds)

    async def get_today_device_score_minutes(self, device_id: str) -> int:
        """KST 키의 ZSCORE(분)"""
        await self.init()
        key = self._today_key_kst("ranking:study_time_device")
        score = await self.redis.zscore(key, device_id)
        return int(score or 0)

    async def find_latest_by_device_from_stream(self, device_id: str, scan_count: int = 50) -> dict | None:
        """최근 stream에서 device_id 일치하는 첫 레코드(최신)"""
        await self.init()
        entries = await self.redis.xrevrange(settings.REDIS_STREAM_KEY, count=scan_count)
        for _id, fields in entries:
            # 역직렬화
            obj = {"_stream_id": _id}
            for k, v in fields.items():
                if isinstance(v, str) and v and v[0] in "{[":
                    try:
                        obj[k] = json.loads(v)
                        continue
                    except Exception:
                        pass
                obj[k] = v
            if obj.get("device_id") == device_id:
                return obj
        return None

redis_cache = RedisCacheManager()
