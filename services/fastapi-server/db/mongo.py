from motor.motor_asyncio import AsyncIOMotorClient
from app.settings import settings

mongo_client = AsyncIOMotorClient(settings.MONGODB_URI)
mongo_db = mongo_client[settings.MONGO_DATABASE]
