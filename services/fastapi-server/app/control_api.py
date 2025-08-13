# app/control_api.py
import json
import logging
from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints, model_validator
from fastapi import APIRouter, HTTPException

from app_config import settings
from mqtt_listener_manager import mqtt_manager

logger = logging.getLogger("control")
router = APIRouter(prefix="/control", tags=["control"])

# 문자열 제약 정의 (on/off만 허용, 대소문자 무시)
DecisionStr = Annotated[str, StringConstraints(pattern=r'^(?i)(on|off)$')]

class DecisionIn(BaseModel):
    device_id: str = Field(..., min_length=1)
    decision: DecisionStr
    # on일 때만 유의미, 그 외에는 -1 규칙
    target_time: int = Field(..., ge=-1)

    @model_validator(mode='after')
    def _enforce_target_time_rule(self):
        # on이 아니면 무조건 -1로 강제
        if self.decision.lower() != "on":
            self.target_time = -1
        return self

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
