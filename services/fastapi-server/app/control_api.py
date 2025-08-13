# app/control_api.py
import json
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app_config import settings
from mqtt_listener_manager import mqtt_manager

logger = logging.getLogger("control")
router = APIRouter(prefix="/control", tags=["control"])

# ✅ 먼저 모델 선언
class DecisionIn(BaseModel):
    device_id: str = Field(..., min_length=1)
    # on | off (대소문자 허용)
    decision: str = Field(..., regex=r"^(?i)(on|off)$")
    # 분 단위. on일 때만 사용, 그 외는 -1로 보냄
    target_time: Optional[int] = None

@router.post("/decision")
async def post_decision(body: DecisionIn):
    dec = body.decision.lower().strip()
    # 규칙: on이면 입력 받은 분 단위 정수, 그 외는 -1
    target = body.target_time if (dec == "on" and isinstance(body.target_time, int) and body.target_time >= 0) else -1

    # MQTT 준비 상태 확인
    if not mqtt_manager.is_running or getattr(mqtt_manager, "client", None) is None:
        raise HTTPException(status_code=503, detail="MQTT is not running")

    # mqtt/{deviceId}/decision 로 퍼블리시
    topic = f"{settings.MQTT_PUB_PREFIX}/{body.device_id}/decision"
    payload = {"device_id": body.device_id, "decision": dec, "target_time": target}

    try:
        info = mqtt_manager.client.publish(topic, json.dumps(payload))
        logger.info("[control] publish %s -> %s (rc=%s)", topic, payload, getattr(info, "rc", None))
    except Exception as e:
        logger.exception("[control] publish failed")
        raise HTTPException(status_code=500, detail=str(e))

    return {"ok": True, "topic": topic, "payload": payload}
