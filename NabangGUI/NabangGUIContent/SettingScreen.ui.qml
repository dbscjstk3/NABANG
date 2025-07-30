

/*
This is a UI file (.ui.qml) that is intended to be edited in Qt Design Studio only.
It is supposed to be strictly declarative and only uses a subset of QML. If you edit
this file manually, you might introduce QML code that is not supported by Qt Design Studio.
Check out https://doc.qt.io/qtcreator/creator-quick-ui-forms.html for details on .ui.qml files.
*/
import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    TopBar {
        id: topBar
        x: 0
        y: 0
        width: parent.width
        height: 100
        visible: true
    }

    Rectangle {
        id: scrollBar
        y: Math.min(
               Math.max(
                   0,
                   -(roomList.height - scrollBar.height) * roomList.contentItem.y
                   / (roomList.contentItem.height - roomList.height)),
               roomList.height - scrollBar.height)
        width: 640
        height: 480
        anchors.horizontalCenter: separator.horizontalCenter
        implicitWidth: 4
        implicitHeight: 30
        color: "#90989D"
    }
}
