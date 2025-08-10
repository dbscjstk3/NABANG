# app/redis_cache.py

import time
from datetime import datetime, timedelta, time as dtime
import redis.asyncio as aioredis
from app_config import settings

class RedisCacheManager:
    def __init__(self):
        # Redis URL 은 app_config.py 에 설정된 대로
        self.redis = aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )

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

    # 내부 헬퍼: 자정(UTC)까지 남은 초 계산
    def _seconds_until_midnight_utc(self) -> int:
        now = datetime.utcnow()
        tomorrow = (now + timedelta(days=1)).date()
        midnight = datetime.combine(tomorrow, dtime.min)
        return int((midnight - now).total_seconds())

    # 4) 순 공부시간 누적합 랭킹: Sorted Set + 자정까지 TTL
    async def incr_study_time(self, device_id: int, user_id: str, minutes: float):
        today = datetime.utcnow().strftime("%Y%m%d")
        key = f"ranking:study_time:{today}"
        await self.redis.zincrby(key, minutes, user_id)
        # 자정에 키 만료되도록 TTL 설정
        ttl = self._seconds_until_midnight_utc()
        await self.redis.expire(key, ttl)

    async def incr_study_time_device(self, device_id: str, minutes: float):
        today = datetime.utcnow().strftime("%Y%m%d")
        key = f"ranking:study_time_device:{today}"
        await self.redis.zincrby(key, minutes, device_id)
        await self.redis.expire(key, self._seconds_until_midnight_utc())

    async def get_study_time_ranking_device(self, top_n: int):
        today = datetime.utcnow().strftime("%Y%m%d")
        key = f"ranking:study_time_device:{today}"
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
