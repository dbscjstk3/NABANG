# app/control_api.py
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from mqtt_publisher import publish_decision
from websocket_manager import manager
from device_registry import device_registry
from auth_dep import get_current_user
from datetime import datetime
from zoneinfo import ZoneInfo

router = APIRouter(prefix="/control", tags=["control"])
KST = ZoneInfo("Asia/Seoul")

class DecisionRequest(BaseModel):
    device_id: str
    decision: str  # 'on' | 'off' | 'control'

@router.post("/decision")
async def post_decision(req: DecisionRequest, current_user: dict = Depends(get_current_user)):
    decision = (req.decision or "").lower()
    if decision not in {"on", "off", "control"}:
        raise HTTPException(400, detail="decision must be one of: on, off, control")

    # ✅ 소유권 검증: JWT의 email 기준
    ok = await device_registry.is_owned_by(req.device_id, current_user["email"])
    if not ok:
        raise HTTPException(403, detail="Device not owned by current user")

    # MQTT publish
    await publish_decision(req.device_id, decision)

    # WS 즉시 반영
    await manager.broadcast_json({
        "_type": "decision",
        "device_id": req.device_id,
        "decision": decision,
        "timestamp_kst": datetime.now(KST).isoformat(timespec="seconds")
    })
    return {"ok": True}
