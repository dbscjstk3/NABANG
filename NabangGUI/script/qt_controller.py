# script/qt_controller.py
from PySide6.QtCore import QObject, Signal, Slot, Property, QThread, Qt
from script.iot_controller import IoTController
import traceback

class Worker(QObject):
    progress = Signal(float, float)   # elapsed, valid
    alert = Signal(dict)              # sensor payload
    finished = Signal(bool)           # legit True/False

    def __init__(self):
        super().__init__()
        self._iot = None
        self._running = False

    @Slot(int)
    def run_main_loop(self, target_seconds):
        try:
            self._iot = IoTController(callback_from_ui=self._on_alert,
                                      progress_callback=self._on_progress)
            self._running = True

            # Optionally configure MQTT inside the worker if needed:
            # self._iot.set_mqtt("password")

            # This call blocks until main_loop returns
            self._iot.main_loop(target_seconds)

            # treat a normal return as success
            self.finished.emit(True)
        except Exception:
            traceback.print_exc()
            self.finished.emit(False)
        finally:
            self._running = False

    @Slot()
    def stop(self):
        if self._iot:
            try:
                self._iot.stop()
            except Exception:
                traceback.print_exc()

    def _on_progress(self, elapsed, valid):
        # emit signal to main thread
        self.progress.emit(float(elapsed), float(valid))

    def _on_alert(self, sensor_value):
        self.alert.emit(sensor_value)


class QtController(QObject):
    elapsedChanged = Signal(float)
    validChanged = Signal(float)
    runningChanged = Signal(bool)
    alertReceived = Signal(dict)
    finished = Signal()

    # signal to request worker start (queued across threads)
    runRequested = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._elapsed = 0.0
        self._valid = 0.0
        self._running = False

        # Create worker + thread
        self._thread = QThread()
        self._worker = Worker()
        self._worker.moveToThread(self._thread)

        # Connect worker signals -> controller handlers
        self._worker.progress.connect(self._on_progress)
        self._worker.alert.connect(self._on_alert)
        self._worker.finished.connect(self._on_finished)

        # Connect controller runRequested -> worker.run_main_loop (queued)
        self.runRequested.connect(self._worker.run_main_loop, Qt.QueuedConnection)

        # Start worker thread
        self._thread.start()

    @Property(float, notify=elapsedChanged)
    def elapsed(self):
        return self._elapsed

    @Property(float, notify=validChanged)
    def valid(self):
        return self._valid

    @Property(bool, notify=runningChanged)
    def running(self):
        return self._running

    # --- Worker -> Controller handlers (must exist) ---
    def _on_progress(self, elapsed, valid):
        self._elapsed = elapsed
        self._valid = valid
        self.elapsedChanged.emit(elapsed)
        self.validChanged.emit(valid)

    def _on_alert(self, sensor_value):
        # forward to QML by emitting a signal
        self.alertReceived.emit(sensor_value)

    def _on_finished(self, ok):
        # worker finished: update running state and notify QML
        self._running = False
        self.runningChanged.emit(False)
        self.finished.emit()

    # --- Slots called from QML ---
    @Slot(int, int)
    def start(self, hours, minutes):
        if self._running:
            return
        target_seconds = hours * 3600 + minutes * 60
        # emit to run worker.start in worker thread
        self.runRequested.emit(target_seconds)
        self._running = True
        self.runningChanged.emit(True)

    @Slot()
    def stop(self):
        # call worker.stop (it's a slot so this is safe cross-thread)
        try:
            self._worker.stop()
        except Exception:
            traceback.print_exc()
        self._running = False
        self.runningChanged.emit(False)

    def cleanup(self):
        # stop worker, quit thread and wait
        try:
            self._worker.stop()
        except Exception:
            pass
        self._thread.quit()
        self._thread.wait()
