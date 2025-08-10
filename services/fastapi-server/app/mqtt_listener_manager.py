# app/mqtt_listener_manager.py

import asyncio
import logging
import json
from datetime import datetime, timezone
from paho.mqtt import client as mqtt_client

from app_config import settings
from redis_publisher import publish_to_redis

logger = logging.getLogger("mqtt-listener")


class MQTTListenerManager:
    def __init__(self):
        self.client: mqtt_client.Client | None = None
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

                # 1) device_id는 문자열 고정
                data["device_id"] = str(data.get("device_id", "unknown"))

                # 2) 서버 수신 시각(UTC, Z 표기) 추가
                data["timestamp"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")

                # 비동기 안전 전송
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
            # 사용자 인증(필요 시)
            if getattr(settings, "MQTT_USER", None):
                self.client.username_pw_set(settings.MQTT_USER, settings.MQTT_PASS)

            self.client.on_connect = self._on_connect
            self.client.on_message = self._make_on_message(loop)
            self.client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
            self.client.loop_start()  # 논블로킹
            self.started = True
            logger.info("[MQTT] Listener 시작 via API")

    async def stop(self):
        async with self._lock:
            if not self.started:
                return
            self.client.loop_stop()
            self.client.disconnect()
            self.started = False
            logger.info("[MQTT] Listener 정지 via API")

    @property
    def is_running(self):
        return self.started


mqtt_manager = MQTTListenerManager()