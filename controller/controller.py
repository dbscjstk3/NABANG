from edge_ai.ai_engine import AIEngine
from mqtt.mqtt_client import MQTTHandler
import time
import cv2
import os

# 구현 편의상 stop 호출 이후에 다시 접속할 경우 IoTController를 새로 할당받도록 한다
# qt에서 해당 부분 반영 바람
# 시간 되면 고침
class IoTController:
    def __init__(self):
        self.capture = cv2.VideoCapture(0)
        self.ai = AIEngine()
        
        self.running = False
        self.ready = False
    
    # qt에서 호출 입력된 비밀번호와 함께 호출
    # qt에서는 만드시 init 이후에 set_mqtt를 호출하고 그 전까지는 main_loop가 실행되지 않도록 주의
    # 필요한 멤버 변수들 초기화 되지 않음
    def set_mqtt(self, passwd):
        # 환경변수로부터 디바이스 id 불러옴
        self.username = os.getenv("DEVICE_ID", "default_device")
        self.passwd = passwd
        self.mqtt = MQTTHandler(self.username, self.passwd, on_command_callback=self.mqtt_callback) # 서버에서 요청 시에 작동할 콜백 함수 등록 필수
        self.loop_count = 0
        
        # mqtt 서버에서 기다림 동기적
        # 연결 완료될 때까지 대기 (최대 5초)
        for _ in range(50):  # 0.1s * 50 = 5초
            if self.mqtt.status is not None:
                break
            time.sleep(0.1)

        rc = self.mqtt.status
        if rc is None:
            return "MQTT connection timeout"
        elif rc == 4:
            return "Bad username or password"
        elif rc != 0:
            return "Connection failed"
        
        self.ready = True

    # qt에서 목표 시간 입력받도록 설정
    # target_time이 지나고 valid_time이 target_time의 90% 이상일 경우 종료
    # target_time은 실수인 초 단위로 입력, ui에서 입력과 출력 떄 주의
    def main_loop(self, target_time):
        if self.ready != True:
            return "error"

        self.elapsed_time = 0
        self.valid_time = 0
        self.global_last_time = time.time()
        self.last_mqtt_send_time = time.time()

        self.running = True
        while self.running:
            ret, frame = self.capture.read()
            if not ret:
                continue

            # cv2에서의 read는 스레드 세이프하지 않아 현재 루프의 프레임을 복사해 전달
            frame_copy = frame.copy()

            # AI 추론
            engagement_score = self.ai.predict_current_frame(frame_copy)

            # MQTT 전송 조건 확인
            if self.loop_count % 500 == 0:
                self.mqtt.publish_data({"pure_study_time": self.valid_time})
            
            time_gap = time.time() - self.global_last_time
            self.global_last_time = time.time()
            self.elapsed_time += time_gap
            # 집중도 6 이상일 경우 valid_time에 가산
            if engagement_score >= 6.0:
                self.valid_time += time_gap
            
            # 정지조건
            if self.elapsed_time >= target_time:
                if self.valid_time >= target_time * 0.9:
                    self.stop()

            self.loop_count += 1
            time.sleep(0.01)

    def stop(self):
        self.running = False
        self.capture.release()
        self.mqtt.client.loop_stop()
        self.mqtt.client.disconnect()
        self.loop_count = 0

    def mqtt_callback(self, message):
        # 메시지 파스
        if message == "start_something":
            pass
        elif message == "stop_something":
            pass





#메모
#ai
#mqtt
#evaluate
#sensor
#smartthings