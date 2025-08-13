# script/qt_controller.py
from PySide6.QtCore import QObject, Signal, Slot, Property, QThread, Qt, QMetaObject
import os, time
import traceback
from script.iot_controller import IoTController

# NOTE: this import must match where your MQTTHandler is implemented
from script.mqtt.mqtt_client import MQTTHandler


class Worker(QObject):
    progress = Signal(float, float)   # elapsed, valid
    alert = Signal(dict)              # sensor payload
    finished = Signal(bool)           # legit True/False

    def __init__(self):
        super().__init__()
        self._iot = None
        self._running = False

    @Slot(int, str)
    def run_main_loop(self, target_seconds, password):
        """
        Runs in worker thread. Create IoTController here, call set_mqtt(password)
        and then main_loop(target_seconds). When finished or exception occurs,
        emit finished(bool).
        """
        try:
            # Create IoTController inside the worker thread to ensure
            # capture and sensor objects live in the worker's context.
            self._iot = IoTController(callback_from_ui=self._on_alert,
                                      progress_callback=self._on_progress)

            # Try to set up MQTT with provided password
            result = None
            try:
                result = self._iot.set_mqtt(password)
            except Exception:
                traceback.print_exc()
                # keep result as non-None to indicate failure
                result = "Exception in set_mqtt"

            if result is not None or not getattr(self._iot, "ready", False):
                # Failed to login/configure MQTT
                try:
                    # ensure any partial resources are cleaned
                    self._iot.stop()
                except Exception:
                    traceback.print_exc()
                self._iot = None
                self.finished.emit(False)
                return

            # run main_loop (blocks until stop or completion)
            self._running = True
            try:
                self._iot.main_loop(target_seconds)
                # If it returns normally -> success
                self.finished.emit(True)
            except Exception:
                traceback.print_exc()
                self.finished.emit(False)
            finally:
                # ensure resources released
                try:
                    self._iot.stop()
                except Exception:
                    traceback.print_exc()
                self._iot = None
                self._running = False

        except Exception:
            traceback.print_exc()
            self.finished.emit(False)
            try:
                if self._iot:
                    self._iot.stop()
            except Exception:
                traceback.print_exc()
            self._iot = None
            self._running = False

    @Slot()
    def stop(self):
        # Called from main thread using invokeMethod or queued signal.
        # We must call IoTController.stop() inside the worker thread.
        try:
            if self._iot:
                self._iot.stop()
        except Exception:
            traceback.print_exc()
        finally:
            self._running = False
            self._iot = None

    # callbacks from IoTController -> forward to main thread
    def _on_progress(self, elapsed, valid):
        self.progress.emit(float(elapsed), float(valid))

    def _on_alert(self, sensor_value):
        self.alert.emit(sensor_value)


class QtController(QObject):
    elapsedChanged = Signal(float)
    validChanged = Signal(float)
    runningChanged = Signal(bool)
    alertReceived = Signal(dict)
    finished = Signal()

    # runRequested includes password
    runRequested = Signal(int, str)

    # login signals/properties
    loginResult = Signal(bool, str)
    loggedInChanged = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._elapsed = 0.0
        self._valid = 0.0
        self._running = False

        # store auth password after successful login
        self._auth_password = None
        self._loggedIn = False

        # thread + worker
        self._thread = QThread()
        self._worker = Worker()
        self._worker.moveToThread(self._thread)

        # connect worker signals -> controller handlers
        self._worker.progress.connect(self._on_progress)
        self._worker.alert.connect(self._on_alert)
        self._worker.finished.connect(self._on_finished)

        # connect controller -> worker
        self.runRequested.connect(self._worker.run_main_loop, Qt.QueuedConnection)

        # start worker thread
        self._thread.start()

    # --- properties ---
    @Property(bool, notify=loggedInChanged)
    def loggedIn(self):
        return self._loggedIn

    # --- login/auth ---
    @Slot(str)
    def tryLogin(self, password):
        """
        Attempt a lightweight login/auth check using MQTTHandler so we don't
        instantiate IoTController (camera/sensor) unnecessarily.
        This blocks up to ~5 seconds (same as your set_mqtt wait).
        """
        try:
            username = os.getenv("DEVICE_ID", "default_device")
            mqtt = None
            try:
                mqtt = MQTTHandler(username, password, tls=False)
            except Exception:
                traceback.print_exc()
                self.loginResult.emit(False, "Failed to create MQTT client")
                return

            # Wait a reasonable amount of time for mqtt.status to be set
            for _ in range(50):  # 50 * 0.1s = 5s
                if getattr(mqtt, "status", None) is not None:
                    break
                time.sleep(0.1)

            rc = getattr(mqtt, "status", None)
            # Interpret rc according to your MQTTHandler: None=timeout, 0=OK, 4=bad credentials etc.
            if rc is None:
                # cleanup
                try:
                    if getattr(mqtt, "client", None):
                        mqtt.client.loop_stop()
                        mqtt.client.disconnect()
                except Exception:
                    traceback.print_exc()
                self.loginResult.emit(False, "MQTT connection timeout")
                return
            elif rc == 4:
                # bad username/password
                try:
                    if getattr(mqtt, "client", None):
                        mqtt.client.loop_stop()
                        mqtt.client.disconnect()
                except Exception:
                    traceback.print_exc()
                self.loginResult.emit(False, "Bad username or password")
                return
            elif rc != 0:
                try:
                    if getattr(mqtt, "client", None):
                        mqtt.client.loop_stop()
                        mqtt.client.disconnect()
                except Exception:
                    traceback.print_exc()
                self.loginResult.emit(False, f"Connection failed (code {rc})")
                return

            # success
            # stop/cleanup the temporary mqtt client (we'll create a fresh one in the worker)
            try:
                if getattr(mqtt, "client", None):
                    mqtt.client.loop_stop()
                    mqtt.client.disconnect()
            except Exception:
                traceback.print_exc()

            self._auth_password = password
            self._loggedIn = True
            self.loggedInChanged.emit()
            self.loginResult.emit(True, "Login successful")
        except Exception:
            traceback.print_exc()
            self.loginResult.emit(False, "Unexpected error during login")

    # --- control methods called from QML ---
    @Slot(int, int)
    def start(self, hours, minutes):
        if self._running:
            return
        if not self._auth_password:
            self.loginResult.emit(False, "Not logged in")
            return
        target_seconds = hours * 3600 + minutes * 60
        # emit to worker in its thread (queued) sending seconds and password
        self.runRequested.emit(target_seconds, self._auth_password)
        self._running = True
        self.runningChanged.emit(True)

    @Slot()
    def stop(self):
        # request worker thread to stop
        try:
            QMetaObject.invokeMethod(self._worker, "stop", Qt.QueuedConnection)
        except Exception:
            traceback.print_exc()
        self._running = False
        self.runningChanged.emit(False)

    # worker -> controller handlers
    def _on_progress(self, elapsed, valid):
        self._elapsed = elapsed
        self._valid = valid
        self.elapsedChanged.emit(elapsed)
        self.validChanged.emit(valid)

    def _on_alert(self, sensor_value):
        self.alertReceived.emit(sensor_value)

    def _on_finished(self, ok):
        self._running = False
        self.runningChanged.emit(False)
        self.finished.emit()

    def cleanup(self):
        # stop worker and quit thread cleanly
        try:
            QMetaObject.invokeMethod(self._worker, "stop", Qt.QueuedConnection)
        except Exception:
            traceback.print_exc()
        self._thread.quit()
        self._thread.wait()
