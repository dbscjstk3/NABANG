from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings

# Centralized Mongo client & DB (singleton)
MONGODB_URI = settings.MONGODB_URI
DB_NAME = settings.MONGO_DATABASE or "nabang"

_client = AsyncIOMotorClient(MONGODB_URI)  # singleton client
mongo_db = _client[DB_NAME]

# Optional: health check
async def ping():
    return await mongo_db.command("ping")