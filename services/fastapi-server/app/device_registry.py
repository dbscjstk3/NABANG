# app/device_registry.py
import logging
import json
from typing import Optional
import redis.asyncio as aioredis
import httpx
from app_config import settings

log = logging.getLogger("device-registry")

OWNER_KEY = "dev:owner:{device_id}"            # value: owner identifier (권장: email 또는 userId)
NEG_KEY   = "dev:owner:neg:{device_id}"        # negative cache flag

class DeviceRegistry:
    def __init__(self):
        self.redis = aioredis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
        self._inited = False

    async def init(self):
        if self._inited: return
        try:
            await self.redis.execute_command("SELECT", int(settings.REDIS_DATABASE))
        except Exception:
            pass
        self._inited = True

    async def get_owner_cached(self, device_id: str) -> Optional[str]:
        await self.init()
        val = await self.redis.get(OWNER_KEY.format(device_id=device_id))
        return val

    async def set_owner_cached(self, device_id: str, owner: str, ttl: int = 3600):
        await self.init()
        await self.redis.set(OWNER_KEY.format(device_id=device_id), owner, ex=ttl)

    async def set_negative_cache(self, device_id: str, ttl: int = 300):
        await self.init()
        await self.redis.set(NEG_KEY.format(device_id=device_id), "1", ex=ttl)

    async def is_negative_cached(self, device_id: str) -> bool:
        await self.init()
        return bool(await self.redis.exists(NEG_KEY.format(device_id=device_id)))

    async def fetch_owner_from_spring(self, device_id: str) -> Optional[str]:
        url = f"{settings.SPRING_BASE_INTERNAL}{settings.SPRING_CHECK_OWNER_PATH}/{device_id}"
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                r = await client.get(url)
            if r.status_code == 200:
                data = r.json()
                owner = data.get("email") or (str(data.get("userId")) if data.get("userId") is not None else None)
                if owner:
                    await self.set_owner_cached(device_id, owner, ttl=600)
                    return owner
            elif r.status_code in (404, 403):
                # 미등록 또는 소유자 없음
                await self.set_negative_cache(device_id, ttl=300)
                return None
            else:
                log.warning("[device-registry] unexpected status %s for %s", r.status_code, device_id)
        except Exception as e:
            log.warning("[device-registry] spring call failed for %s: %s", device_id, e)
        return None

    async def is_known_device(self, device_id: str) -> bool:
        owner = await self.get_owner_cached(device_id)
        if owner: return True
        if await self.is_negative_cached(device_id): return False
        owner = await self.fetch_owner_from_spring(device_id)
        return bool(owner)

    async def is_owned_by(self, device_id: str, principal: str) -> bool:
        """principal은 email(권장) 또는 userId 문자열"""
        owner = await self.get_owner_cached(device_id)
        if owner is None and not await self.is_negative_cached(device_id):
            owner = await self.fetch_owner_from_spring(device_id)
        return owner is not None and owner == str(principal)

device_registry = DeviceRegistry()
