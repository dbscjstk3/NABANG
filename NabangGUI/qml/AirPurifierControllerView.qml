// AirPurifierControllerView.qml
import QtQuick 2.15
import QtQuick.Controls 2.15

MenuView {
    id: root
    property var device: null
    property real scaleFactor: 1.0
    property int selectedView: 0
    property int index: 5
    property Item appWindow

    // get supported modes from Python client (fallback)
    property var fanModes: (device && device.deviceId) ? SmartThingsClient.getFanModes(device.deviceId) : ["auto","low","medium","high","sleep"]

    // consider this view \"active\" when it has a device (you can extend to check visible)
    property bool activeView: device && device.deviceId

    width: parent ? parent.width : 480
    height: parent ? parent.height : 800

    // === Timers ===
    // Long periodic refresh (only when view is active)
    Timer {
        id: refreshTimer
        interval: 30000           // 30 seconds - change as needed
        running: root.activeView   // run only when this view is active
        repeat: true
        onTriggered: {
            if (!root.activeView || !device || !device.deviceId) return
            console.log("Periodic refresh: fetching status for", device.deviceId)
            SmartThingsClient.fetchDeviceStatus(device.deviceId)
        }
    }

    // Single-shot timer used after sending commands: wait a short time then fetch once.
    Timer {
        id: postCommandFetchTimer
        interval: 30000            // 5 seconds after last command
        running: false
        repeat: false
        onTriggered: {
            if (device && device.deviceId) {
                console.log("post-command fetch: fetching status for", device.deviceId)
                SmartThingsClient.fetchDeviceStatus(device.deviceId)
            }
        }
    }

    Column {
        anchors.fill: parent
        spacing: 8
        padding: 12

        Text {
            id: centerText
            text: device && device.attributes && device.attributes.fanMode ? device.attributes.fanMode : "auto"
            font.pixelSize: 26 * scaleFactor
            horizontalAlignment: Text.AlignHCenter
            anchors.horizontalCenter: parent.horizontalCenter
        }

        Rectangle {
            id: airQualityBox
            width: 160 * scaleFactor
            height: 160 * scaleFactor
            anchors.horizontalCenter: parent.horizontalCenter
            radius: 8
            color: "transparent"

            Text {
                id: airQualityText
                anchors.centerIn: parent
                text: device && device.attributes && device.attributes.airQuality ? device.attributes.airQuality : "unknown"
            }
        }

        DeviceControls {
            id: controls
            anchors.horizontalCenter: parent.horizontalCenter
            deviceId: device ? device.deviceId : ""
            // Parent will set this when deviceStatusChanged arrives.
            attributes: device ? device.attributes : ({})
        }

        Row {
            spacing: 12
            anchors.horizontalCenter: parent.horizontalCenter

            Button {
                id: downBtn
                text: "Down"
                onClicked: {
                    if (!device) return
                    var modes = root.fanModes && root.fanModes.length ? root.fanModes : ["auto","low","medium","high","sleep"]
                    var current = controls.attributes && controls.attributes.fanMode ? controls.attributes.fanMode : "auto"
                    var idx = modes.indexOf(current)
                    if (idx < 0) idx = 0
                    var prev = modes[(idx - 1 + modes.length) % modes.length]

                    // --- optimistic UI update ---
                    var newAttrs = Object.assign({}, controls.attributes)
                    newAttrs.fanMode = prev
                    controls.attributes = newAttrs
                    centerText.text = prev

                    // send command but DO NOT immediately fetch; wait for postCommandFetchTimer
                    SmartThingsClient.sendCommand(device.deviceId, "main", "airConditionerFanMode", "setFanMode", [prev])

                    // restart short confirmation timer (debounce multiple quick changes)
                    postCommandFetchTimer.restart()
                }
            }

            Button {
                id: upBtn
                text: "Up"
                onClicked: {
                    if (!device) return
                    var modes = root.fanModes && root.fanModes.length ? root.fanModes : ["auto","low","medium","high","sleep"]
                    var current = controls.attributes && controls.attributes.fanMode ? controls.attributes.fanMode : "auto"
                    var idx = modes.indexOf(current)
                    if (idx < 0) idx = 0
                    var next = modes[(idx + 1) % modes.length]

                    // optimistic update
                    var newAttrs = Object.assign({}, controls.attributes)
                    newAttrs.fanMode = next
                    controls.attributes = newAttrs
                    centerText.text = next

                    SmartThingsClient.sendCommand(device.deviceId, "main", "airConditionerFanMode", "setFanMode", [next])

                    postCommandFetchTimer.restart()
                }
            }

            Button {
                id: toggleBtn
                text: controls.deviceOn ? "Turn Off" : "Turn On"
                onClicked: {
                    if (!device) return
                    // optimistic toggle
                    var newState = controls.attributes && controls.attributes.switch === "on" ? "off" : "on"
                    var newAttrs = Object.assign({}, controls.attributes)
                    newAttrs.switch = newState
                    controls.attributes = newAttrs
                    controls.deviceOn = (newState === "on")

                    SmartThingsClient.sendCommand(device.deviceId, "main", "switch", newState, [])

                    postCommandFetchTimer.restart()
                }
            }
        }
    }

    // Listen for status updates emitted from the Python client
    Connections {
        target: SmartThingsClient
        function onDeviceStatusChanged(deviceId, status, attributes) {
            if (device && device.deviceId === deviceId) {
                console.log("AirPurifierControllerView updating for device:", device.label, "status:", status, "attributes:", JSON.stringify(attributes))
                device.status = status
                device.attributes = attributes
                controls.attributes = attributes
                centerText.text = attributes && attributes.fanMode ? attributes.fanMode : "auto"
                controls.deviceOn = attributes && attributes.switch === "on"
                // refresh supported modes list if server gave them
                fanModes = SmartThingsClient.getFanModes(device.deviceId)
            }
        }
    }

    Component.onCompleted: {
        console.log("AirPurifierControllerView loaded for device", device ? device.label : "(none)", "fanModes:", JSON.stringify(fanModes))
        if (device && device.deviceId) {
            // fetch once on enter
            SmartThingsClient.fetchDeviceStatus(device.deviceId)
            // start the periodic refresh if view is considered active
            refreshTimer.start()
        }
    }

    // When the view becomes inactive (no device) stop the periodic timer to avoid background fetches.
    onActiveViewChanged: {
        if (!activeView) {
            refreshTimer.stop()
            postCommandFetchTimer.stop()
        } else {
            refreshTimer.start()
        }
    }

    // If parent view selects a different device, treat that as activation: fetch immediately
    onDeviceChanged: {
        if (device && device.deviceId) {
            SmartThingsClient.fetchDeviceStatus(device.deviceId)
            // restart timers for the new device
            refreshTimer.restart()
        } else {
            refreshTimer.stop()
        }
    }
}
