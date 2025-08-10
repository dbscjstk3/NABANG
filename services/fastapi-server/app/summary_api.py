# app/summary_api.py
from fastapi import APIRouter, Query
from motor.motor_asyncio import AsyncIOMotorClient
from app_config import settings

router = APIRouter(prefix="/summary", tags=["summary"])

@router.get("/daily/{device_id}")
async def get_daily(device_id: str, limit: int = Query(7, ge=1, le=31)):
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.MONGO_DATABASE]
    cur = db["daily_summary"].find({"device_id": device_id}).sort("date", -1).limit(limit)
    docs = await cur.to_list(length=limit)
    # ObjectId 직렬화
    for d in docs:
        d["_id"] = str(d["_id"])
    return docs