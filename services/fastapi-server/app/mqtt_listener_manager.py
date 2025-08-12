# app/mqtt_listener_manager.py

import asyncio
import logging
import json
from datetime import datetime, timezone
from paho.mqtt import client as mqtt_client

from app_config import settings
from redis_publisher import publish_to_redis
from websocket_manager import manager
from zoneinfo import ZoneInfo
from device_registry import device_registry

KST = ZoneInfo("Asia/Seoul")

logger = logging.getLogger("mqtt-listener")


class MQTTListenerManager:
    def __init__(self):
        self.client: mqtt_client.Client | None = None
        self.started = False
        self._lock = asyncio.Lock()

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info(f"[MQTT] 연결 성공 - {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}")
            client.subscribe(settings.MQTT_TOPIC)  # 기존 /data
            client.subscribe(settings.MQTT_DECISION_TOPIC)  # ✅ /decision
            logger.info(f"[MQTT] 구독 - {settings.MQTT_TOPIC}, {settings.MQTT_DECISION_TOPIC}")
        else:
            logger.warning(f"[MQTT] 연결 실패 (rc={rc})")

            def _make_on_message(self, loop):
        def on_message(client, userdata, msg):
            try:
                payload = msg.payload.decode()
                data = json.loads(payload)
                topic = msg.topic or ""

                device_id = str(data.get("device_id", "unknown"))
                data["device_id"] = device_id

                # ✅ decision 토픽: WS 브로드캐스트 (등록 디바이스만)
                if topic.endswith("/decision"):
                    async def _handle_decision():
                        if not await device_registry.is_known_device(device_id):
                            # 미등록 디바이스면 무시
                            return
                        evt = {
                            "_type": "decision",
                            "device_id": device_id,
                            "decision": str(data.get("decision", "")).lower(),
                            "timestamp_kst": datetime.now(KST).isoformat(timespec="seconds"),
                        }
                        await manager.broadcast_json(evt)
                    asyncio.run_coroutine_threadsafe(_handle_decision(), loop)
                    return

                # ✅ 센서 데이터: 등록 디바이스만 Redis로 퍼블리시
                async def _handle_sensor():
                    if not await device_registry.is_known_device(device_id):
                        return
                    data["timestamp"] = datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
                    await publish_to_redis(data)
                asyncio.run_coroutine_threadsafe(_handle_sensor(), loop)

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