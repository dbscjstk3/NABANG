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
    target_time: int | None = None  # 분, 'on'일 때만 의미, 아닐 때는 -1

def _mqtt_publish(topic: str, payload: dict):
    client = mqtt_client.Client()
    if getattr(settings, "MQTT_USER", None):
        client.username_pw_set(settings.MQTT_USER, settings.MQTT_PASS)
    client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=30)
    client.loop_start()
    try:
        client.publish(topic, json.dumps(payload, ensure_ascii=False))
    finally:
        client.loop_stop()
        client.disconnect()

router.post("/decision")
async def post_decision(body: DecisionIn):
    decision = (body.decision or "").lower()
    if decision not in ("on", "off"):
        # 'control'은 하드웨어 -> 서버 전용
        raise HTTPException(status_code=400, detail="decision must be 'on' or 'off'")

    # 규칙: on이면 target_time(분) 필수/정상값, 그 외에는 -1
    if decision == "on":
        try:
            target_time = int(body.target_time) if body.target_time is not None else -1
        except Exception:
            target_time = -1
        if target_time < 0:
            raise HTTPException(status_code=400, detail="target_time (minutes) required for 'on'")
    else:
        target_time = -1

    topic = f"mqtt/{body.device_id}/decision"
    payload = {
        "device_id": body.device_id,
        "decision": decision,
        "target_time": target_time,
    }
    _mqtt_publish(topic, payload)
    return {"ok": True, "topic": topic, "payload": payload}
