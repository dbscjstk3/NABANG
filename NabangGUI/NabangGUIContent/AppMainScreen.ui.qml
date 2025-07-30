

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
    id: appWindow
    width: Constants.width
    height: Constants.height

    property int selectedView: 0

    Image {
        id: mainBg
        width: 1024
        height: 600
        source: "images/main-bg.png"
        fillMode: Image.Stretch
    }

    TopBar {
        id: topBar
        x: 0
        y: 0
        width: 1024
        height: 100
        visible: true
    }

    BottomBar {
        id: bottomBar
        x: 0
        y: 528
        z: 10
        width: parent.width
        height: 100
        visible: true
        selected: appWindow.selectedView
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 0

        showMainOption: devices.showMain

        Connections {
            target: bottomBar
            function onViewSwitched(index: int) {
                appWindow.selectedView = index
            }
        }
    }
}
