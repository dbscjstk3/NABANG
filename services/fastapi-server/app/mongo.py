# app/mongo.py
from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings
from urllib.parse import quote_plus

def _build_fallback_uri():
    host = settings.MONGO_HOST
    port = settings.MONGO_PORT
    if settings.MONGO_USERNAME and settings.MONGO_PASSWORD:
        return f"mongodb://{settings.MONGO_USERNAME}:{settings.MONGO_PASSWORD}@{host}:{port}/?authSource=admin"
    return f"mongodb://{host}:{port}"

_MONGO_URI = settings.MONGO_URI or _build_fallback_uri()

_client = AsyncIOMotorClient(_MONGO_URI, serverSelectionTimeoutMS=5000)  # singleton client
mongo_db = _client[settings.MONGO_DATABASE]

async def ping():
    return await mongo_db.command("ping")
