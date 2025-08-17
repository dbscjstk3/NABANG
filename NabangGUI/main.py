# This Python file uses the following encoding: utf-8
import os, sys

# prepend Qt bin so LoadLibrary finds dependent DLLs
if sys.platform.startswith("win"):
    qt_bin = r"C:\Qt\6.9.1\msvc2022_64\bin"
    qml_path = r"C:\Qt\6.9.1\msvc2022_64\qml"

    # Prepend to PATH so Windows finds Qt DLLs (cdb, Qt6*.dll, etc.)
    os.environ["PATH"] = qt_bin + os.pathsep + os.environ.get("PATH", "")

    # Set QML import path for the engine (also keep your engine.addImportPath)
    os.environ["QML2_IMPORT_PATH"] = qml_path

import resources_rc
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterSingletonType
from PySide6.QtCore import QUrl
from script.smart_things_client import SmartThingsClient
from script.iot_controller import IoTManager
# from script.qt_controller import QtController

if __name__ == "__main__":
    os.environ["QT_QUICK_CONTROLS_STYLE"] = "Fusion"
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    if sys.platform.startswith("win"):
        engine.addImportPath("C:/Qt/6.9.1/msvc2022_64/qml")
    else:  # Jetson (Linux)
        engine.addImportPath("/opt/Qt/6.9.1/gcc_64/qml")
        engine.addImportPath(os.path.expanduser("~/qtquickdesigner-components/qml"))

    qmlRegisterSingletonType(QUrl("qrc:/Constants.qml"), "Constants", 1, 0, "Constants")

    # controller = QtController()
    # app.aboutToQuit.connect(controller.cleanup)
    # engine.rootContext().setContextProperty("controller", controller)

    manager = IoTManager()
    engine.rootContext().setContextProperty("iotManager", manager)

    smart_things_client = SmartThingsClient()
    engine.rootContext().setContextProperty("SmartThingsClient", smart_things_client)

    # TODO: Maybe change this in the Linux environment
    # Recompile resources_rc.py by doing `pyside6-rcc resources.qrc -o resources_rc.py`
    engine.load("qml/App.qml")
    if not engine.rootObjects():
        print("Error: Failed to load QML file")
        sys.exit(-1)

    window = engine.rootObjects()[0]
    window.setWidth(1024)
    window.setHeight(600)
    # window.showFullScreen()
    sys.exit(app.exec())
