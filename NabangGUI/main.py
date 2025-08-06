# This Python file uses the following encoding: utf-8
import sys
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

if __name__ == "__main__":
    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()
    engine.addImportPath("qml")
    engine.addImportPath("C:/Qt/6.9.1/msvc2022_64/qml")

    engine.load("qml/App.qml")
    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())
