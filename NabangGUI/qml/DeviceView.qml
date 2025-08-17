import QtQuick 2.15
import QtQuickUltralite.Extras 2.0
import QtQuick.Controls 2.15

MenuView {
    id: root
    property var device: null
    property real scaleFactor: 1.0
    property int selectedView: 0
    property int index: 5
    property Item appWindow
    property var fanModes: device ? SmartThingsClient.data(SmartThingsClient.index(device.index, 0), Qt.UserRole + 9) : ["auto", "low", "medium", "high", "sleep"]

    width: parent.width
    height: parent.height

    visible: opacity > 0.01
    opacity: selectedView === index || (appWindow && appWindow.locals && !appWindow.locals.showMain) ? 1.0 : 0.0
    Behavior on opacity { NumberAnimation { duration: 300 } }

    DeviceControls {
        id: controls
        device: root.device
        scaleFactor: root.scaleFactor
    }

    Connections {
        target: SmartThingsClient
        function onDeviceStatusChanged(deviceId, status, attributes) {
            if (device && device.deviceId === deviceId) {
                console.log("Updating DeviceView for", device.label, "status:", status, "attributes:", JSON.stringify(attributes))
                device.status = status
                device.attributes = attributes
                controls.attributes = attributes
                controls.deviceStatus = status
            }
        }
    }

    // Timer for periodic status updates
    Timer {
        id: statusUpdateTimer
        interval: 30000 // 5 seconds
        running: device && selectedView === index
        repeat: true
        onTriggered: {
            if (device) {
                console.log("Periodic status update for", device.label)
                SmartThingsClient.fetchDeviceStatus(device.deviceId)
            }
        }
    }

    // Background gradient for Air Purifier
    Rectangle {
        anchors.fill: parent
        visible: controls.deviceType === "AirPurifier"
        gradient: Gradient {
            GradientStop {
                position: 0.0
                color: controls.attributes && controls.attributes.airQuality && controls.deviceOn ? (
                    controls.attributes.airQuality === "good" ? "#3C94EB" :
                    controls.attributes.airQuality === "moderate" ? "#22AA22" :
                    controls.attributes.airQuality === "slightlyUnhealthy" ? "#FFFF00" :
                    controls.attributes.airQuality === "unhealthy" ? "#CC7700" :
                    controls.attributes.airQuality === "veryUnhealthy" ? "#AA0000" :
                    controls.attributes.airQuality === "hazardous" ? "#800080" : "#808080"
                ) : "#808080"
            }
            GradientStop { position: 1.0; color: "#FFFFFF" }
        }
    }

    // Central display
    Item {
        anchors.horizontalCenter: parent.horizontalCenter
        y: 18
        width: 340
        height: 340

        Image {
            id: wheelImg
            source: controls.deviceOn ? "qrc:/images/jog.png" : "qrc:/images/jog-off.png"
            width: 200 * scaleFactor
            height: 200 * scaleFactor
            visible: controls.deviceType !== "AirPurifier"
        }

        ColorizedImage {
            id: airQualityIcon
            source: "qrc:/images/air-quality.png"
            width: 100 * scaleFactor
            height: 100 * scaleFactor
            anchors.centerIn: parent
            visible: controls.deviceType === "AirPurifier"
            color: (controls.attributes && controls.attributes.airQuality && controls.deviceOn ? (
                controls.attributes.airQuality === "good" ? "#3C94EB" :
                controls.attributes.airQuality === "moderate" ? "#FFFF00" :
                controls.attributes.airQuality === "slightlyUnhealthy" ? "#FFA500" :
                controls.attributes.airQuality === "unhealthy" ? "#FF0000" :
                controls.attributes.airQuality === "veryUnhealthy" ? "#800080" :
                controls.attributes.airQuality === "hazardous" ? "#8B0000" : "#808080"
            ) : "#808080")
        }

        Row {
            id: wheelText
            anchors.centerIn: parent
            clip: true
            height: 57
            width: 57
            visible: controls.deviceType === "Refrigerator" || controls.deviceType === "Thermostat"

            Text {
                id: tempText
                text: controls.temperatureC !== undefined ? controls.temperatureC : "N/A"
                font.pixelSize: 40 * scaleFactor
                font.family: "Roboto"
                font.weight: Font.Bold
                color: "#3d464d"
                visible: controls.deviceOn
            }
        }

        Text {
            id: centerText
            anchors.centerIn: parent
            font.pixelSize: 40 * scaleFactor
            font.family: "Roboto"
            font.weight: Font.Bold
            color: "#3d464d"
            text: {
                if (!controls.device) return ""
                if (controls.deviceType === "Switch" && !controls.hasSwitchLevel) return controls.deviceOn ? "ON" : "OFF"
                if (controls.deviceType === "Switch" && controls.hasSwitchLevel) return controls.attributes && controls.attributes.level !== undefined ? controls.attributes.level + "%" : "N/A"
                if (controls.deviceType === "AirPurifier") return controls.attributes && controls.attributes.fanMode ? controls.attributes.fanMode : "auto"
                return ""
            }
            visible: controls.deviceType === "Switch" || controls.deviceType === "AirPurifier"
        }

        Image {
            id: digitMaskTop
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: wheelText.top
            source: "qrc:/images/digitMaskTop.png"
            scale: scaleFactor
            visible: wheelText.visible
        }

        Image {
            id: digitMaskBottom
            anchors.bottom: wheelText.bottom
            anchors.horizontalCenter: parent.horizontalCenter
            source: "qrc:/images/digitMaskBottom.png"
            scale: scaleFactor
            visible: wheelText.visible
        }

        Text {
            anchors.left: wheelText.right
            anchors.top: wheelText.top
            anchors.topMargin: 13
            color: "#3d464d"
            font.pixelSize: 16
            text: "°C"
            visible: wheelText.visible && controls.deviceOn
        }
    }

    // Slider for Light
    Slider {
        id: lightSlider
        visible: controls.deviceType === "Switch" && controls.hasSwitchLevel && controls.deviceOn
        from: 0
        to: 100
        value: controls.attributes && controls.attributes.level !== undefined ? controls.attributes.level : 0
        width: 200 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor
        onPressedChanged: {
            if (!pressed && device) {
                SmartThingsClient.sendCommand(device.deviceId, "main", "switchLevel", "setLevel", [Math.round(value)])
                console.log("Set light level to", Math.round(value), "for", device.label)
            }
        }
    }

    // Slider for Refrigerator and Air-conditioner
    Slider {
        id: tempSlider
        visible: (controls.deviceType === "Refrigerator" || controls.deviceType === "Thermostat") && controls.deviceOn
        from: controls.deviceType === "Refrigerator" ? -20 : 18
        to: controls.deviceType === "Refrigerator" ? 10 : 30
        value: controls.coolingSetpointC !== undefined ? controls.coolingSetpointC : (controls.deviceType === "Refrigerator" ? -20 : 18)
        stepSize: 1
        width: 200 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor
        onPressedChanged: {
            if (!pressed && device) {
                var setpointF = Math.round(value * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "main", "thermostatCoolingSetpoint", "setCoolingSetpoint", [setpointF])
                console.log("Set cooling setpoint to", value, "C (", setpointF, "F) for", device.label)
            }
        }
    }

    // Air Purifier fan mode controls
    Item {
        visible: controls.deviceType === "AirPurifier"
        width: 600 * scaleFactor
        height: 90 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor

        MouseArea {
            width: 240 * scaleFactor
            height: 240 * scaleFactor
            anchors.left: parent.left

            Image {
                visible: parent.pressed
                source: "qrc:/images/pressed-bg-up.png"
                anchors.centerIn: parent
            }

            ColorizedImage {
                source: "qrc:/images/temp-up-pressed.png"
                width: 96 * scaleFactor
                height: 64 * scaleFactor
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#f0f0f0"
            }

            onClicked: {
                if (!device) return
                var currentIndex = root.fanModes.indexOf(controls.attributes ? controls.attributes.fanMode : "auto")
                if (currentIndex < 0) currentIndex = 0
                var nextIndex = (currentIndex + 1) % root.fanModes.length
                var nextMode = root.fanModes[nextIndex]
                console.log("Fan mode up: currentIndex=", currentIndex, "nextIndex=", nextIndex, "nextMode=", nextMode)
                SmartThingsClient.sendCommand(device.deviceId, "main", "airConditionerFanMode", "setFanMode", [nextMode])
            }
        }

        MouseArea {
            width: 240 * scaleFactor
            height: 240 * scaleFactor
            anchors.right: parent.right

            Image {
                visible: parent.pressed
                source: "qrc:/images/pressed-bg-down.png"
                anchors.centerIn: parent
            }

            ColorizedImage {
                source: "qrc:/images/temp-down-pressed.png"
                width: 96 * scaleFactor
                height: 64 * scaleFactor
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#f0f0f0"
            }

            onClicked: {
                if (!device) return
                var currentIndex = root.fanModes.indexOf(controls.attributes ? controls.attributes.fanMode : "auto")
                if (currentIndex < 0) currentIndex = 0
                var nextIndex = (currentIndex - 1 + root.fanModes.length) % root.fanModes.length
                var nextMode = root.fanModes[nextIndex]
                console.log("Fan mode down: currentIndex=", currentIndex, "nextIndex=", nextIndex, "nextMode=", nextMode)
                SmartThingsClient.sendCommand(device.deviceId, "main", "airConditionerFanMode", "setFanMode", [nextMode])
            }
        }
    }

    // Air-conditioner setpoint display
    Text {
        visible: controls.deviceType === "Thermostat" && controls.deviceOn
        text: controls.coolingSetpointC !== undefined ? controls.coolingSetpointC + "°C" : "N/A"
        color: "#3d464d"
        font.pixelSize: 20 * scaleFactor
        font.family: "Roboto"
        anchors.right: wheelImg.right
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor
    }

    // Refrigerator temperature controls
    Item {
        visible: controls.deviceType === "Refrigerator" && controls.deviceOn
        width: 240 * scaleFactor
        height: 120 * scaleFactor
        anchors.right: parent.right
        anchors.rightMargin: 20 * scaleFactor
        anchors.verticalCenter: wheelImg.verticalCenter

        MouseArea {
            width: 120 * scaleFactor
            height: 120 * scaleFactor
            anchors.left: parent.left

            Image {
                visible: parent.pressed
                source: "qrc:/images/pressed-bg-up.png"
                anchors.centerIn: parent
            }

            ColorizedImage {
                source: "qrc:/images/temp-up-pressed.png"
                width: 96 * scaleFactor
                height: 64 * scaleFactor
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#A9A9A9"
            }

            onClicked: {
                if (!device) return
                var newSetpointC = Math.min(controls.coolingSetpointC !== undefined ? controls.coolingSetpointC + 1 : -20, 10)
                var setpointF = Math.round(newSetpointC * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "main", "thermostatCoolingSetpoint", "setCoolingSetpoint", [setpointF])
                console.log("Set cooling setpoint to", newSetpointC, "C (", setpointF, "F) for", device.label)
            }
        }

        MouseArea {
            width: 120 * scaleFactor
            height: 120 * scaleFactor
            anchors.right: parent.right

            Image {
                visible: parent.pressed
                source: "qrc:/images/pressed-bg-down.png"
                anchors.centerIn: parent
            }

            ColorizedImage {
                source: "qrc:/images/temp-down-pressed.png"
                width: 96 * scaleFactor
                height: 64 * scaleFactor
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#A9A9A9"
            }

            onClicked: {
                if (!device) return
                var newSetpointC = Math.max(controls.coolingSetpointC !== undefined ? controls.coolingSetpointC - 1 : -20, -20)
                var setpointF = Math.round(newSetpointC * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "main", "thermostatCoolingSetpoint", "setCoolingSetpoint", [setpointF])
                console.log("Set cooling setpoint to", newSetpointC, "C (", setpointF, "F) for", device.label)
            }
        }
    }

    // Left button column (auto)
    Column {
        anchors.left: parent.left
        anchors.leftMargin: 81
        spacing: 30
        y: 48
        width: 120 * scaleFactor
        height: 300 * scaleFactor

        DeviceControlButton {
            width: 120 * scaleFactor
            height: 120 * scaleFactor
            checkable: true
            checked: device && device.auto_
            enabled: true
            icon.source: "qrc:/images/auto-on.png"
            onClicked: {
                if (!device) return
                device.auto_ = checked
                if (controls.deviceType === "Thermostat") {
                    SmartThingsClient.sendCommand(device.deviceId, "main", "thermostatMode", checked ? "auto" : "cool", [])
                    console.log("Set thermostat mode to", checked ? "auto" : "cool", "for", device.label)
                } else if (controls.deviceType === "AirPurifier") {
                    SmartThingsClient.sendCommand(device.deviceId, "main", "airConditionerFanMode", "setFanMode", ["auto"])
                    console.log("Set fan mode to auto for", device.label)
                } else {
                    console.log("Fake auto mode toggled:", checked, "for", device.label)
                }
            }
        }
    }

    // Right button column (switch, rapidFreezing, fan mode)
    Column {
        anchors.right: parent.right
        anchors.rightMargin: 81
        spacing: 30
        y: 48
        width: 120 * scaleFactor
        height: 300 * scaleFactor

        DeviceControlButton {
            width: 120 * scaleFactor
            height: 120 * scaleFactor
            checkable: true
            checked: controls.deviceType === "Refrigerator" ? (controls.attributes && controls.attributes.rapidFreezing === "on") : (controls.attributes && controls.attributes.switch === "on")
            enabled: true
            visible: controls.deviceType !== "Thermostat"
            icon.source: controls.deviceType === "Refrigerator" ? "qrc:/images/rapid-freezing.png" : "qrc:/images/power-on.png"
            onClicked: {
                if (!device) return
                if (controls.deviceType === "Refrigerator") {
                    SmartThingsClient.sendCommand(device.deviceId, "main", "refrigeration", "setRapidFreezing", [checked ? "on" : "off"])
                    console.log("Set rapid freezing to", checked ? "on" : "off", "for", device.label)
                } else {
                    SmartThingsClient.sendCommand(device.deviceId, "main", "switch", checked ? "on" : "off", [])
                    console.log("Set switch to", checked ? "on" : "off", "for", device.label)
                }
            }
        }
    }

    Component.onCompleted: {
        console.log("DeviceView loaded for device:", device ? device.label : "null", "type:", controls.deviceType ? controls.deviceType : "undefined", "fanModes:", JSON.stringify(fanModes))
    }
}
