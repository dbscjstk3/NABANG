from script.edge_ai.ai_engine import AIEngine
from script.mqtt.mqtt_client import MQTTHandler
from script.evaluate.evaluator import Evaluator
from script.sensor.sensor import SensorReader
from PySide6.QtCore import Slot
import time
import cv2
import os

class IoTController:
    def __init__(self, callback_from_ui=None, progress_callback=None):
        self.capture = cv2.VideoCapture(0)
        self.ai = AIEngine()
        self.eval = Evaluator()
        self.sensor = SensorReader(port='COM4')
        self.callback_ui = callback_from_ui
        self.progress_callback = progress_callback

        self.running = False
        self.ready = False

    def set_mqtt(self, passwd):
        self.username = os.getenv("DEVICE_ID", "default_device")
        self.passwd = passwd
        self.mqtt = MQTTHandler(self.username, self.passwd, tls = False)

        for _ in range(50):
            if self.mqtt.status is not None:
                break
            time.sleep(0.1)

        rc = self.mqtt.status
        # "MQTT connection timeout"
        if rc is None:
            return -1
        # "Bad username or password"
        elif rc == 4:
            return -1
        # "Connection failed"
        elif rc != 0:
            return -1

        self.ready = True
        return 0

    def main_loop(self, target_time):
        if self.ready != True:
            return "error"

        self.elapsed_time = 0
        self.valid_time = 0
        self.global_last_time = time.time()
        self.last_mqtt_time = time.time()
        self.last_smartthings_time = time.time()

        self.running = True
        cam_check = 0
        self.mqtt.publish_decision({"device_id": self.username, "decision": "study_start"})
        while self.running:
            ret, frame = self.capture.read()
            if not ret:
                cam_check += 1
                if cam_check > 100:
                    self.stop()
                    return "failed get image"
                continue
            else :
                cam_check = 0

            frame_copy = frame.copy()
            sensor_value = self.sensor.get_average()

            engagement_score = self.ai.predict_current_frame(frame_copy)
            features = self.ai.get_featrues(frame_copy)

            self.eval.update(engagement_score, features)

            if time.time() - self.last_mqtt_time > 5.0:
                self.last_mqtt_time = time.time()
                self.mqtt.publish_data({
                    "device_id": self.username,
                    "concentration": formatted_float(self.eval.get_status()["engagement_average"]),
                    "sensor": {"tmp": f"{sensor_value['TEMP']:.2f}",
                               "humidity": f"{sensor_value['HUMID']:.2f}",
                               "illuminance": f"{sensor_value['LIGHT']:.2f}",
                               "co2": f"{sensor_value['CO2']:.2f}"},
                    "pure_study_time": int(self.valid_time / 60)})

            if time.time() - self.last_smartthings_time > 300.0:
                self.last_smartthings_time = time.time()

                context = self.eval.get_status()
                if context["engagement_long_average"] < 6.0 or context["yawn"] > self.eval.yawn_per_3min or context["eye_closed"] > self.eval.blink_per_3min:
                    self.callback_ui(sensor_value)
                    print("Low engagement!")

            time_gap = time.time() - self.global_last_time
            self.global_last_time = time.time()
            self.elapsed_time += time_gap
            if engagement_score >= 6.0:
                self.valid_time += time_gap

            if self.progress_callback:
                try:
                    self.progress_callback(self.elapsed_time, self.valid_time)
                except Exception:
                    pass
            if self.elapsed_time >= target_time:
                if self.valid_time >= target_time * 0.9:
                    self.stop(legit=True)

    def stop(self, legit=False):
        if self.running:
            if legit:
                self.mqtt.publish_decision({"device_id": self.username, "decision": "study_done"})
            else:
                self.mqtt.publish_decision({"device_id": self.username, "decision": "study_interrupted"})

        self.running = False
        self.capture.release()
        self.mqtt.client.loop_stop()
        self.mqtt.client.disconnect()
        self.sensor.stop()

    def mqtt_callback(self, message):
        if message == "start_something":
            pass
        elif message == "stop_something":
            pass

# @staticmethod
def formatted_float(x):
    if x is None or x <= 0:
        return "0.00"
    return f"{x:.2f}"


if __name__ == "__main__":
    controller = IoTController()

    controller.set_mqtt("my123")

    controller.main_loop(30)




#Memo
#ai
#mqtt
#evaluate
#sensor
#smartthings
