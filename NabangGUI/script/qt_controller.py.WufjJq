# script/qt_controller.py
from PySide6.QtCore import QObject, Signal, Slot, Property, QThread, Qt, QMetaObject
import traceback
from script.iot_controller import IoTController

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
            # create IoTController inside worker thread
            self._iot = IoTController(callback_from_ui=self._on_alert)
            # try to configure MQTT using password
            # set_mqtt returns None on success in your IoTController; adjust accordingly
            result = None
            try:
                result = self._iot.set_mqtt(password)
            except Exception as e:
                # set_mqtt might raise, catch and treat as fail
                traceback.print_exc()
                result = str(e)

            if result is not None or not getattr(self._iot, "ready", False):
                # failed to login/configure MQTT
                self.finished.emit(False)
                # cleanup _iot if needed
                try:
                    self._iot.stop()
                except Exception:
                    pass
                self._iot = None
                return

            # run main_loop (blocking) — it calls progress callback etc.
            self._running = True
            try:
                self._iot.main_loop(target_seconds)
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
            # last best-effort cleanup
            try:
                if self._iot:
                    self._iot.stop()
            except Exception:
                pass
            self._iot = None
            self._running = False

    @Slot()
    def stop(self):
        # called from main thread via invokeMethod or queued signal
        # must call IoTController.stop() inside worker thread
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

    # runRequested now includes password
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
        self._worker.progress.connect(self._on_progress)
        self._worker.alert.connect(self._on_alert)
        self._worker.finished.connect(self._on_finished)
        self.runRequested.connect(self._worker.run_main_loop, Qt.QueuedConnection)
        self._thread.start()

    @Property(bool, notify=loggedInChanged)
    def loggedIn(self):
        return self._loggedIn

    @Slot(str)
    def tryLogin(self, password):
        """
        Called from QML. Attempt to validate password quickly by trying set_mqtt on a transient IoTController
        or by another auth endpoint. We do this in the *main thread* synchronously (your set_mqtt blocks ~5s).
        On success store password and emit loginResult(True,...).
        """
        try:
            # create a temporary IoTController on the main thread for auth only
            tmp = IoTController()
            result = None
            try:
                result = tmp.set_mqtt(password)
            except Exception as e:
                traceback.print_exc()
                result = str(e)

            # cleanup tmp controller (it might have opened capture; ensure stop)
            try:
                tmp.stop()
            except Exception:
                pass

            if result is None and getattr(tmp, "ready", False):
                self._auth_password = password
                self._loggedIn = True
                self.loggedInChanged.emit()
                self.loginResult.emit(True, "Login successful")
            else:
                self.loginResult.emit(False, result or "Login failed")

        except Exception as e:
            traceback.print_exc()
            self.loginResult.emit(False, f"Unexpected error: {e}")

    # QtController.start will request the worker to run with stored password
    @Slot(int, int)
    def start(self, hours, minutes):
        if self._running:
            return
        if not self._auth_password:
            # not logged in
            self.loginResult.emit(False, "Not logged in")
            return
        target_seconds = hours * 3600 + minutes * 60
        # emit to worker in its thread (queued)
        self.runRequested.emit(target_seconds, self._auth_password)
        self._running = True
        self.runningChanged.emit(True)

    @Slot()
    def stop(self):
        # request worker thread to stop; this will call worker.stop in worker thread
        QMetaObject.invokeMethod(self._worker, "stop", Qt.QueuedConnection)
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
        try:
            QMetaObject.invokeMethod(self._worker, "stop", Qt.QueuedConnection)
        except Exception:
            pass
        self._thread.quit()
        self._thread.wait()
