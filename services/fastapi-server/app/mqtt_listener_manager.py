# app/mqtt_listener_manager.py

import asyncio
import logging
import json
from datetime import datetime
from paho.mqtt import client as mqtt_client

from app_config import settings
from redis_publisher import publish_to_redis

logger = logging.getLogger("mqtt-listener")


class MQTTListenerManager:
    def __init__(self):
        self.client = None
        self.started = False
        self._lock = asyncio.Lock()

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info(f"[MQTT] 연결 성공 - {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}")
            client.subscribe(settings.MQTT_TOPIC)
            logger.info(f"[MQTT] 구독 - {settings.MQTT_TOPIC}")
        else:
            logger.warning(f"[MQTT] 연결 실패 (rc={rc})")

    def _make_on_message(self, loop):
        def on_message(client, userdata, msg):
            try:
                payload = msg.payload.decode()
                data = json.loads(payload)
                data["_received_at"] = datetime.utcnow().isoformat()
                # 스레드에서 실행되므로 안전하게 메인 루프에 던짐
                asyncio.run_coroutine_threadsafe(publish_to_redis(data), loop)
            except Exception as e:
                logger.error(f"[MQTT] 메시지 처리 실패: {e}")
        return on_message

    async def start(self):
        async with self._lock:
            if self.started:
                return
            loop = asyncio.get_running_loop()
            self.client = mqtt_client.Client()
            self.client.on_connect = self._on_connect
            self.client.on_message = self._make_on_message(loop)
            try:
                self.client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
            except Exception as e:
                logger.error(f"[MQTT] 브로커 연결 실패: {e}")
                raise
            self.client.loop_start()  # 논블로킹
            self.started = True
            logger.info("[MQTT] Listener 시작 via API")

    async def stop(self):
        async with self._lock:
            if not self.started or not self.client:
                return
            self.client.loop_stop()
            try:
                self.client.disconnect()
            except Exception as e:
                logger.warning(f"[MQTT] disconnect 중 에러: {e}")
            self.started = False
            logger.info("[MQTT] Listener 정지 via API")

    @property
    def is_running(self):
        return self.started


mqtt_manager = MQTTListenerManager()
