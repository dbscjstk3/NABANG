import QtQuick 2.15
import QtQuick.Controls 2.15

MenuView {
    id: root
    property bool showMain: true
    property Item appWindow
    property bool showPatError: false
    property bool loading: false
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)
    property int cardSizeWithSpacing: 334 * scaleFactor
    property int pageCount: 6
    property var currentDevice: null

    Connections {
        target: SmartThingsClient
        function onInvalidPat() {
            console.log("Invalid PAT detected, showing overlay")
            root.showPatError = true
            root.loading = false
        }
        function onLocationsFetched() {
            console.log("Locations fetched successfully, hiding overlay")
            root.showPatError = false
            root.loading = false
        }
        function onRoomsFetched() {
            console.log("Rooms fetched successfully")
            root.loading = false
        }
        function onDevicesFetched() {
            console.log("Devices fetched successfully")
            root.loading = false
        }
        function onDeviceStatusChanged(deviceId, status, attributes) {
            console.log("Device status changed:", deviceId, "status:", status, "attributes:", JSON.stringify(attributes))
            if (root.currentDevice && deviceId === root.currentDevice.deviceId) {
                console.log("Skipping status update for current device:", root.currentDevice.label)
            }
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
            onClicked: {}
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
                appWindow.showSettings(0)
            }
        }
    }

    BusyIndicator {
        id: loadingIndicator
        anchors.centerIn: parent
        width: 60 * scaleFactor
        height: 60 * scaleFactor
        running: root.loading
        visible: root.loading
        z: 101
    }

    SmartThingsController {
        id: smartThingsController
        anchors.fill: parent
        visible: showMain
        isLocalsViewActive: showMain && appWindow.selectedView === 0
    }

    Connections {
        target: smartThingsController
        function onDeviceSelected(device) {
            if (device.status === "online") {
                if (root.currentDevice && root.currentDevice.deviceId === device.deviceId) {
                    console.log("DeviceView already loaded for device:", device.label)
                    return
                }
                console.log("Loading DeviceView for device:", device.label)
                root.currentDevice = device
                SmartThingsClient.setCurrentDeviceId(device.deviceId)
                SmartThingsClient.refreshEnabled = false
                root.appWindow.selectedView = 5
                deviceViewLoader.setSource("qrc:/qml/DeviceView.qml", { device: device, scaleFactor: root.scaleFactor, appWindow: root.appWindow })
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
            console.log("DeviceView loaded for device:", item.device ? item.device.label : "null")
        }
        onSourceChanged: {
            console.log("DeviceView source changed to:", source)
        }
        onStatusChanged: {
            console.log("DeviceView loader status:", status === Loader.Ready ? "Ready" : status === Loader.Loading ? "Loading" : status === Loader.Error ? "Error" : "Null")
        }
    }

    Component.onCompleted: {
        console.log("LocalsView loaded, showMain:", showMain, "SmartThingsClient:", SmartThingsClient ? "defined" : "undefined")
        SmartThingsClient.refreshEnabled = true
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
