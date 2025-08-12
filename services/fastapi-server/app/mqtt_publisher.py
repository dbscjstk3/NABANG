# app/mqtt_publisher.py
import json
import asyncio
import logging
from paho.mqtt import client as mqtt_client
from datetime import datetime
from zoneinfo import ZoneInfo
from app_config import settings

logger = logging.getLogger("mqtt-publisher")
_client: mqtt_client.Client | None = None
_lock = asyncio.Lock()

def _ensure_client_blocking():
    global _client
    if _client is not None:
        return _client
    c = mqtt_client.Client()
    if getattr(settings, "MQTT_USER", None):
        c.username_pw_set(settings.MQTT_USER, settings.MQTT_PASS)
    c.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
    c.loop_start()
    _client = c
    logger.info("[MQTT-PUB] client connected")
    return _client

async def publish_json(topic: str, payload: dict):
    async with _lock:
        c = _ensure_client_blocking()
        data = json.dumps(payload, ensure_ascii=False)
        res = c.publish(topic, data, qos=0, retain=False)
        res.wait_for_publish()
        logger.info("[MQTT-PUB] %s %s", topic, data)

async def publish_decision(device_id: str, decision: str):
    topic = f"{settings.MQTT_PUB_PREFIX}/{device_id}/decision"
    await publish_json(topic, {"device_id": device_id, "decision": decision})
