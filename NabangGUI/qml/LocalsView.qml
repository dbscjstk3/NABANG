import QtQuick 2.15
import QtQuick.Controls 2.15

MenuView {
    id: root
    property bool showMain: true
    property Item appWindow
    property bool showPatError: false
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)
    property int cardSizeWithSpacing: 334 * scaleFactor
    property int pageCount: 6

    Connections {
        target: SmartThingsClient
        function onInvalidPat() {
            console.log("Invalid PAT detected, showing overlay")
            root.showPatError = true
        }
        function onLocationsFetched() {
            console.log("Locations fetched successfully, hiding overlay")
            root.showPatError = false
        }
    }

    Rectangle {
        id: patErrorOverlay
        anchors.fill: parent
        color: "gray"
        opacity: 0.75
        visible: root.showPatError
        z: 100

        MouseArea {
            anchors.fill: parent
            onClicked: {} // Prevent clicks from passing through
        }

        Button {
            anchors.centerIn: parent
            text: qsTr("SmartThings 인증")
            width: 200 * scaleFactor
            height: 50 * scaleFactor
            contentItem: Text {
                text: parent.text
                font.pixelSize: 18 * scaleFactor
                color: "#ffffff"
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            background: Rectangle {
                color: Constants.themeColor
                radius: 5
            }
            onClicked: {
                console.log("Opening SettingsScreen to SmartThingsSettings tab")
                appWindow.showSettings(1)
            }
        }
    }

    SmartThingsController {
        id: smartThingsController
        anchors.fill: parent
        visible: showMain
        onDeviceSelected: function(device) {
            if (device.status === "online") {
                console.log("Loading DeviceView for device:", device.label)
                root.appWindow.selectedView = 5 // Switch to DeviceView
                deviceViewLoader.setSource("qrc:/qml/DeviceView.qml", { device: device })
                root.showMain = false
            } else {
                console.log("Device offline, cannot open DeviceView:", device.label)
            }
        }
    }

    Loader {
        id: deviceViewLoader
        anchors.fill: parent
        visible: !root.showMain
        onLoaded: {
            console.log("DeviceView loaded for device:", item.device.label)
        }
    }

    Component.onCompleted: {
        console.log("LocalsView loaded, showMain:", showMain, "SmartThingsClient:", SmartThingsClient ? "defined" : "undefined")
    }

    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 12
        spacing: 5

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) <= 0
        }

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) == 1
        }

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) == 2
        }

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) >= 3
        }
    }
}
