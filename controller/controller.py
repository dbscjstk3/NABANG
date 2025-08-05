from edge_ai.ai_engine import AIEngine
from mqtt.mqtt_client import MQTTHandler
from rtc.rtc_publisher import RTCPublisher
import time
import cv2

class IoTController:
    def __init__(self):
        self.capture = cv2.VideoCapture(0)
        self.ai = AIEngine()
        self.rtc = RTCPublisher()
        self.last_mqtt_send_time = time.time()
        self.running = False

    def main_loop(self):
        self.running = True
        while self.running:
            ret, frame = self.capture.read()
            if not ret:
                continue

            # cv2에서의 read는 스레드 세이프하지 않아 현재 루프의 프레임을 복사해 전달
            frame_copy = frame.copy()

            # AI 추론
            features = self.ai.process_frame(frame_copy)

            # RTC 전송
            self.rtc.send_frame(frame_copy)

            # MQTT 전송 조건 확인
            if time.time() - self.last_mqtt_send_time > 5.0 and features:
                self.mqtt.publish_data(features)
                self.last_mqtt_send_time = time.time()

            time.sleep(0.03)  # 약 30fps 제한

    def stop(self):
        self.running = False
        self.capture.release()
        self.rtc.stop()