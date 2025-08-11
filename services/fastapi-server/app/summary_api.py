# app/summary_api.py
from fastapi import APIRouter, Query, HTTPException
from mongo import mongo_db

router = APIRouter(prefix="/summary", tags=["summary"])

@router.get("/daily/{device_id}")
async def get_daily(device_id: str, limit: int = Query(7, ge=1, le=31)):
    cur = mongo_db["daily_summary"].find({"device_id": device_id}).sort("date", -1).limit(limit)
    docs = await cur.to_list(length=limit)
    # ObjectId 직렬화
    for d in docs:
        d["_id"] = str(d["_id"])
    return docs

@router.get("/daily/latest/{device_id}")
async def get_daily_latest(device_id: str):
    doc = await mongo_db["daily_summary"].find_one(
        {"device_id": device_id},
        sort=[("date", -1)]
    )
    if not doc:
        raise HTTPException(status_code=404, detail="No daily summary")
    doc["_id"] = str(doc["_id"])
    return doc