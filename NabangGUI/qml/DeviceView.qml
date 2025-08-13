import QtQuick 2.15
import QtQuickUltralite.Extras 2.0
import QtQuick.Controls 2.15

MenuView {
    id: root
    property var device
    property real scaleFactor: 1.0
    property int selectedView: 0
    property int index: 5
    property Item appWindow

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

    // Background gradient for Air Purifier
    Rectangle {
        anchors.fill: parent
        visible: controls.deviceType === "AirPurifier"
        gradient: Gradient {
            GradientStop {
                position: 0.0
                color: controls.airQuality === "good" ? "#3C94EB" :
                       controls.airQuality === "moderate" ? "#FFFF00" :
                       controls.airQuality === "slightlyUnhealthy" ? "#FFA500" :
                       controls.airQuality === "unhealthy" ? "#FF0000" :
                       controls.airQuality === "veryUnhealthy" ? "#800080" :
                       controls.airQuality === "hazardous" ? "#8B0000" : "#808080"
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
            color: controls.airQuality === "good" ? "#3C94EB" :
                   controls.airQuality === "moderate" ? "#FFFF00" :
                   controls.airQuality === "slightlyUnhealthy" ? "#FFA500" :
                   controls.airQuality === "unhealthy" ? "#FF0000" :
                   controls.airQuality === "veryUnhealthy" ? "#800080" :
                   controls.airQuality === "hazardous" ? "#8B0000" : "#808080"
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
                text: controls.temperatureC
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
                if (controls.deviceType === "Switch" && controls.hasSwitchLevel) return controls.lightLevel + "%"
                return ""
            }
            visible: controls.deviceType === "Switch"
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
        value: controls.lightLevel
        width: 200 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor
        onPressedChanged: {
            if (!pressed && device) {
                SmartThingsClient.sendCommand(device.deviceId, "switchLevel", Math.round(value))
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
        value: controls.coolingSetpointC
        stepSize: 1
        width: 200 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor
        onPressedChanged: {
            if (!pressed && device) {
                var setpointF = Math.round(value * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "thermostatCoolingSetpoint", setpointF, "main")
                console.log("Set cooling setpoint to", value, "C (", setpointF, "F) for", device.label)
            }
        }
    }

    // Air Purifier fan mode controls
    Item {
        visible: controls.deviceType === "AirPurifier" && controls.deviceOn
        width: 300 * scaleFactor
        height: 90 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: wheelImg.bottom
        anchors.topMargin: 20 * scaleFactor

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
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#A9A9A9"
            }

            onClicked: {
                var modes = ["auto","low","medium","high","quiet"]
                var currentIndex = modes.indexOf(controls.fanMode)
                if (currentIndex < 0) currentIndex = 0;         // guard if controls.fanMode unknown
                var nextIndex = (currentIndex + 1) % modes.length
                var nextMode = modes[nextIndex];
                console.log("fanMode currentIndex=", currentIndex, "nextIndex=", nextIndex, "nextMode=", nextMode)
                SmartThingsClient.sendCommand(device.deviceId,
                                             "main",
                                             "airConditionerFanMode",
                                             "setFanMode",
                                             [ nextMode ])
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
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#A9A9A9"
            }

            onClicked: {
                var modes = ["auto","low","medium","high","quiet"]
                var currentIndex = modes.indexOf(controls.fanMode)
                if (currentIndex < 0) currentIndex = 0;
                var nextIndex = (currentIndex - 1 + modes.length) % modes.length // safe mod
                var nextMode = modes[nextIndex]
                console.log("fanMode currentIndex=", currentIndex, "nextIndex=", nextIndex, "nextMode=", nextMode)
                SmartThingsClient.sendCommand(device.deviceId,
                                             "main",
                                             "airConditionerFanMode",
                                             "setFanMode",
                                             [ nextMode ])
            }
        }
    }

    // Air-conditioner setpoint display
    Text {
        visible: controls.deviceType === "Thermostat" && controls.deviceOn
        text: controls.coolingSetpointC + "°C"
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
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#A9A9A9"
            }

            onClicked: {
                var newSetpointC = Math.min(controls.coolingSetpointC + 1, 10)
                var setpointF = Math.round(newSetpointC * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "thermostatCoolingSetpoint", setpointF, "main")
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
                anchors.centerIn: parent
                color: parent.pressed ? Constants.themeColor : "#A9A9A9"
            }

            onClicked: {
                var newSetpointC = Math.max(controls.coolingSetpointC - 1, -20)
                var setpointF = Math.round(newSetpointC * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "thermostatCoolingSetpoint", setpointF, "main")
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
        width: 80
        height: 300

        DeviceControlButton {
            width: 60 * scaleFactor
            height: 60 * scaleFactor
            checkable: true
            checked: device && device.auto_
            enabled: controls.deviceOn
            icon.source: "qrc:/images/auto-on.png"
            onClicked: {
                device.auto_ = checked
                if (controls.deviceType === "Thermostat") {
                    SmartThingsClient.sendCommand(device.deviceId, "thermostatMode", checked ? "auto" : "cool")
                    console.log("Set thermostat mode to", checked ? "auto" : "cool", "for", device.label)
                } else if (controls.deviceType === "AirPurifier") {
                    SmartThingsClient.sendCommand(device.deviceId,
                                                 "main",
                                                 "airConditionerFanMode",
                                                 "setFanMode",
                                                 [ "auto" ])
                    console.log("Set fan mode to", checked ? "auto" : "medium", "for", device.label)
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
        width: 80
        height: 300

        DeviceControlButton {
            width: 60 * scaleFactor
            height: 60 * scaleFactor
            checkable: true
            checked: controls.deviceType === "Refrigerator" ? controls.rapidFreezing === "on" : controls.deviceOn
            enabled: controls.deviceStatus === "online"
            visible: controls.deviceType !== "Thermostat"
            icon.source: controls.deviceType === "Refrigerator" ? "qrc:/images/rapid-freezing.png" : "qrc:/images/switch.png"
            onClicked: {
                if (controls.deviceType === "Refrigerator") {
                    SmartThingsClient.sendCommand(device.deviceId, "refrigeration", checked ? "on" : "off", "rapidFreezing")
                    console.log("Set rapid freezing to", checked ? "on" : "off", "for", device.label)
                } else {

                    SmartThingsClient.sendCommand(device.deviceId,
                                                 "main",
                                                 "switch",
                                                 checked ? "on" : "off",
                                                 [])
                    console.log("Set switch to", checked ? "on" : "off", "for", device.label)
                }
            }
        }
    }

    Component.onCompleted: {
        console.log("DeviceView loaded for device:", device ? device.label : "null", "type:", controls.deviceType)
    }
}
