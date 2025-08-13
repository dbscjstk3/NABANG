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
        # 토픽 설정 (env가 없으면 기본값 사용)
        self.topic_data = getattr(settings, "MQTT_TOPIC", "mqtt/+/data") or "mqtt/+/data"
        self.topic_decision = getattr(settings, "MQTT_DECISION_TOPIC", "mqtt/+/decision") or "mqtt/+/decision"

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            logger.info(f"[MQTT] 연결 성공 - {settings.MQTT_BROKER_HOST}:{settings.MQTT_BROKER_PORT}")
            client.subscribe(self.topic_data)     # /data
            client.subscribe(self.topic_decision) # /decision
            logger.info(f"[MQTT] 구독 - {self.topic_data}, {self.topic_decision}")
        else:
            logger.warning(f"[MQTT] 연결 실패 (rc={rc})")

    def _make_on_message(self, loop):
        def on_message(client, userdata, msg):
            try:
                payload = msg.payload.decode()
                data = json.loads(payload)
                topic = msg.topic or ""

                # device_id 보정: 없으면 토픽에서 추출 (mqtt/{deviceId}/xxx)
                device_id = str(data.get("device_id", "")).strip()
                if not device_id:
                    try:
                        parts = topic.split("/")
                        if len(parts) >= 3 and parts[0] == "mqtt":
                            device_id = str(parts[1])
                            data["device_id"] = device_id
                    except Exception:
                        pass

                # ✅ decision 토픽: 등록 디바이스만 WS 브로드캐스트
                if topic.endswith("/decision"):
                    async def _handle_decision():
                        if not device_id:
                            return
                        if not await device_registry.is_known_device(device_id):
                            return

                        decision = str(data.get("decision", "")).lower()
                        # 새 규칙: on 일 때만 target_time(분) 사용, 그 외는 -1
                        try:
                            tt = int(data.get("target_time", -1))
                        except Exception:
                            tt = -1
                        if decision != "on":
                            tt = -1
                        elif tt is None or tt < 0:
                            tt = -1

                        evt = {
                            "_type": "decision",
                            "device_id": device_id,
                            "decision": decision,
                            "target_time": tt,
                            "timestamp_kst": datetime.now(KST).isoformat(timespec="seconds"),
                        }
                        await manager.broadcast_json(evt)

                    asyncio.run_coroutine_threadsafe(_handle_decision(), loop)
                    return

                # ✅ 센서 데이터: 등록 디바이스만 Redis로 퍼블리시
                async def _handle_sensor():
                    if not device_id:
                        return
                    if not await device_registry.is_known_device(device_id):
                        return
                    # mongo_transfer용 UTC Z 타임스탬프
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

            # 인증(필요 시)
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
            try:
                self.client.loop_stop()
                self.client.disconnect()
            finally:
                self.started = False
                logger.info("[MQTT] Listener 정지 via API")

    @property
    def is_running(self):
        return self.started


mqtt_manager = MQTTListenerManager()
