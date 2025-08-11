# app/redis_cache.py
from datetime import datetime, timedelta, time as dtime
from zoneinfo import ZoneInfo
import redis.asyncio as aioredis
from app_config import settings

KST = ZoneInfo("Asia/Seoul")

class RedisCacheManager:
    def __init__(self):
        # Redis URL 은 app_config.py 에 설정된 대로
        self.redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )

    async def init(self):
        # DB를 확실히 1로 고정
        try:
            await self.redis.execute_command("SELECT", int(getattr(settings, "REDIS_DATABASE", 1)))
        except Exception:
            # settings.REDIS_DATABASE 없으면 URL에서 /db 쓰는 케이스 -> 그냥 패스
            pass

    # 1) 센서 원시 스트림에 저장 + maxlen + 키 TTL 재설정
    async def add_to_stream(self, data: dict):
        # XADD 에 maxlen 옵션
        await self.redis.xadd(
            settings.REDIS_STREAM_KEY,
            {k: v for k, v in data.items()},
            maxlen=10000,
            approximate=True
        )
        # 키 자체는 마지막 쓰기 시점부터 5분 후 만료
        await self.redis.expire(settings.REDIS_STREAM_KEY, 5 * 60)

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

    # 자정(UTC)까지 남은 초 (기존 유지: 다른 TTL들에 사용)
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

    # ✅ KST 기준 오늘 YYYYMMDD 키 생성 (핵심)
    def _today_key_kst(self, prefix: str) -> str:
        today_kst = datetime.now(KST).strftime("%Y%m%d")
        return f"{prefix}:{today_kst}"

    # (참고) 사용자 기준 랭킹도 동일하게 KST로
    async def incr_study_time(self, device_id: str, user_id: str, minutes: float):
        await self.init()
        key = self._today_key_kst("ranking:study_time")
        await self.redis.zincrby(key, minutes, user_id)
        await self.redis.expire(key, self._seconds_until_midnight_kst())

    # 순공 누적(디바이스 기준)
    async def incr_study_time_device(self, device_id: str, minutes: float):
        await self.init()
        key = self._today_key_kst("ranking:study_time_device")  # ✅ KST 기준
        await self.redis.zincrby(key, minutes, device_id)
        # TTL은 자정(UTC)로 두셔도 되고, KST 24:00로 바꾸고 싶으면 별도 로직 추가
        await self.redis.expire(key, self._seconds_until_midnight_utc())

    # 랭킹 조회(디바이스 기준)
    async def get_study_time_ranking_device(self, top_n: int):
        await redis_cache.init()
        key = self._today_key_kst("ranking:study_time_device")  # ✅ KST 기준
        return await self.redis.zrevrange(key, 0, top_n - 1, withscores=True)

    # 5) 실시간 집중도 랭킹: Sorted Set + 자정까지 TTL
    async def set_concentration_score(self, device_id: int, user_id: str, score: float):
        today = datetime.utcnow().strftime("%Y%m%d")
        key = f"ranking:concentration:{today}"
        # score 로 ZADD (overwrite or add)
        await self.redis.zadd(key, {user_id: score})
        ttl = self._seconds_until_midnight_utc()
        await self.redis.expire(key, ttl)

    # 6) 챌린지 성공 여부: Hash + 3시 기준 초기화
    async def set_challenge_status(self, user_id: str, challenge_id: str, completed: bool):
        key = f"challenge:status:{user_id}"
        field = str(challenge_id)
        value = "1" if completed else "0"
        await self.redis.hset(key, field, value)

        # 다음 03:00(UTC)에 키가 사라지도록 TTL 설정
        now = datetime.utcnow()
        # 오늘 3시 지나갔으면 내일 3시까지
        reset_date = now.date()
        if now.hour >= 3:
            reset_date = reset_date + timedelta(days=1)
        reset_time = datetime.combine(reset_date, dtime(hour=3))
        seconds = int((reset_time - now).total_seconds())
        await self.redis.expire(key, seconds)

redis_cache = RedisCacheManager()
