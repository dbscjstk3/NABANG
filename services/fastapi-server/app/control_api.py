# app/control_api.py
from fastapi import APIRouter
from pydantic import BaseModel, field_validator
from datetime import datetime
from zoneinfo import ZoneInfo
from mqtt_publisher import publish_decision
from websocket_manager import manager

router = APIRouter(prefix="/control", tags=["control"])

KST = ZoneInfo("Asia/Seoul")

class DecisionRequest(BaseModel):
    device_id: str
    decision: str  # 'on' | 'off' | 'control'
    @field_validator("decision")
    @classmethod
    def _valid(cls, v: str):
        v = v.lower()
        if v not in {"on", "off", "control"}:
            raise ValueError("decision must be one of: on, off, control")
        return v

@router.post("/decision")
async def post_decision(req: DecisionRequest):
    # 1) MQTT publish
    await publish_decision(req.device_id, req.decision)

    # 2) 즉시 WS 브로드캐스트(프론트 빠른 반영)
    await manager.broadcast_json({
        "_type": "decision",
        "device_id": req.device_id,
        "decision": req.decision,
        "timestamp_kst": datetime.now(KST).isoformat(timespec="seconds")
    })

    return {"ok": True}
