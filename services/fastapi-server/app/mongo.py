from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings

_client = AsyncIOMotorClient(settings.MONGO_URI, serverSelectionTimeoutMS=5000)  # singleton client
mongo_db = _client[settings.MONGO_DATABASE]

# Optional: health check
async def ping():
    return await mongo_db.command("ping")