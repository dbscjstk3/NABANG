import QtQuick 2.15
import QtQuickUltralite.Extras 1.9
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

    // Control visibility
    visible: opacity > 0.01
    opacity: selectedView === index || !parent.showMain ? 1.0 : 0.0
    Behavior on opacity {
        NumberAnimation {
            duration: 300
        }
    }

    DeviceControls {
        id: controls
        device: root.device
        scaleFactor: root.scaleFactor
    }

    // Background gradient for air purifiers
    Rectangle {
        anchors.fill: parent
        visible: controls.hasAirQuality
        gradient: Gradient {
            GradientStop { position: 0.0;
                color: controls.airQuality === "good" ? "#00FF00" :
                       controls.airQuality === "moderate" ? "#FFFF00" :
                       controls.airQuality === "slightlyUnhealthy" ? "#FFA500" :
                       controls.airQuality === "unhealthy" ? "#FF0000" :
                       controls.airQuality === "veryUnhealthy" ? "#800080" :
                       controls.airQuality === "hazardous" ? "#8B0000" : "#808080"
            }
            GradientStop {
                position: 1.0
                color: "#FFFFFF"
            }
        }
    }

    // Central display
        Item {
            width: 200 * scaleFactor
            height: 200 * scaleFactor
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.verticalCenter: parent.verticalCenter
            anchors.verticalCenterOffset: -50 * scaleFactor

            Image {
                id: wheelImg
                source: controls.deviceOn ? "qrc:/images/jog.png" : "qrc:/images/jog-off.png"
                width: 200 * scaleFactor
                height: 200 * scaleFactor
                visible: !controls.hasAirQuality && !controls.device.components.icemaker
            }

            ColorizedImage {
                id: deviceIcon
                source: controls.device.components.icemaker ? "qrc:/images/fridge.png" : "qrc:/images/air-quality.png"
                width: 100 * scaleFactor
                height: 100 * scaleFactor
                anchors.centerIn: parent
                visible: controls.hasAirQuality || controls.device.components.icemaker
                color: controls.hasAirQuality ? (controls.airQuality === "good" ? "#90EE90" : controls.airQuality === "moderate" ? "#FFFF99" : "#FF9999") : "#A9A9A9"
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
                    if (controls.hasSwitchLevel) return controls.lightLevel + "%"
                    if (controls.hasSwitch) return controls.deviceOn ? "ON" : "OFF"
                    return ""
                }
            }
        }

        // Light level slider for lights
        Slider {
            id: lightSlider
            visible: controls.hasSwitchLevel && controls.deviceOn
            from: 0
            to: 100
            value: controls.lightLevel
            width: 200 * scaleFactor
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: wheelImg.bottom
            anchors.topMargin: 20 * scaleFactor
            onValueChanged: {
                if (controls.device && value !== controls.lightLevel) {
                    SmartThingsClient.sendCommand(controls.device.deviceId, "switchLevel", Math.round(value))
                }
            }
        }

        // Fan mode up/down controls for air purifiers
        Item {
            visible: controls.hasFanMode && controls.deviceOn
            width: 200 * scaleFactor
            height: 60 * scaleFactor
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: wheelImg.bottom
            anchors.topMargin: 20 * scaleFactor

            MouseArea {
                width: 60 * scaleFactor
                height: 60 * scaleFactor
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
                    var modes = ["auto", "low", "medium", "high", "quiet"]
                    var currentIndex = modes.indexOf(controls.fanMode)
                    var nextIndex = Math.min(currentIndex + 1, modes.length - 1)
                    if (nextIndex !== currentIndex) {
                        SmartThingsClient.sendCommand(controls.device.deviceId, "airConditionerFanMode", modes[nextIndex])
                    }
                }
            }

            MouseArea {
                width: 60 * scaleFactor
                height: 60 * scaleFactor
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
                    var modes = ["auto", "low", "medium", "high", "quiet"]
                    var currentIndex = modes.indexOf(controls.fanMode)
                    var nextIndex = Math.max(currentIndex - 1, 0)
                    if (nextIndex !== currentIndex) {
                        SmartThingsClient.sendCommand(controls.device.deviceId, "airConditionerFanMode", modes[nextIndex])
                    }
                }
            }
        }

        // Status text for air purifiers
        Text {
            visible: controls.hasAirQuality
            text: controls.airQuality.charAt(0).toUpperCase() + controls.airQuality.slice(1)
            color: controls.airQuality === "good" ? "#90EE90" : controls.airQuality === "moderate" ? "#FFFF99" : "#FF9999"
            font.pixelSize: 20 * scaleFactor
            font.family: "Roboto"
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 20 * scaleFactor
        }

        // Left button column (auto + up to 2 capabilities)
        Column {
            anchors.left: parent.left
            anchors.leftMargin: 20 * scaleFactor
            anchors.verticalCenter: parent.verticalCenter
            spacing: 10 * scaleFactor

            // Auto button (always present, fake for non-auto devices)
            Button {
                width: 60 * scaleFactor
                height: 60 * scaleFactor
                checkable: true
                checked: controls.device && controls.device.auto_
                enabled: controls.deviceOn
                visible: true  // Always show auto button

                background: Rectangle {
                    color: parent.checked ? Constants.themeColor : "#FFFFFF"
                    border.color: Constants.themeColor
                    border.width: 2
                    radius: 5
                }

                contentItem: ColorizedImage {
                    source: "qrc:/images/auto-on.png"
                    color: parent.checked ? "#FFFFFF" : Constants.themeColor
                    width: 40 * scaleFactor
                    height: 40 * scaleFactor
                    anchors.centerIn: parent
                }

                onClicked: {
                    if (controls.device) {
                        controls.device.auto_ = checked
                        console.log("Auto mode toggled:", checked, "for device:", controls.device.label)
                    }
                }
            }

            // Dynamic capability buttons
            Repeater {
                model: {
                    if (!controls.device || !controls.device.capabilities) return []
                    var caps = []
                    for (var i = 0; i < controls.device.capabilities.length; i++) {
                        var cap = controls.device.capabilities[i]
                        if (cap !== "switch" && cap !== "auto" && cap !== "refresh" && cap !== "firmwareUpdate") {
                            caps.push(cap)
                        }
                    }
                    return caps.slice(0, 2)
                }

                Button {
                    width: 60 * scaleFactor
                    height: 60 * scaleFactor
                    checkable: modelData === "airConditionerFanMode"
                    checked: modelData === "airConditionerFanMode" && controls.fanMode !== "auto"
                    enabled: controls.deviceOn

                    background: Rectangle {
                        color: parent.checked ? Constants.themeColor : "#FFFFFF"
                        border.color: Constants.themeColor
                        border.width: 2
                        radius: 5
                    }

                    contentItem: ColorizedImage {
                        source: modelData === "airConditionerFanMode" ? "qrc:/images/fan-mode-icon.png" :
                                modelData === "samsungce.airQualityHealthConcern" ? "qrc:/images/air-quality-icon.png" :
                                "qrc:/images/default-capability-icon.png"
                        color: parent.checked ? "#FFFFFF" : Constants.themeColor
                        width: 40 * scaleFactor
                        height: 40 * scaleFactor
                        anchors.centerIn: parent
                    }

                    onClicked: {
                        if (modelData === "airConditionerFanMode") {
                            SmartThingsClient.sendCommand(controls.device.deviceId, modelData, checked ? "auto" : controls.fanMode)
                        }
                    }
                }
            }
        }

        // Right button column (switch + up to 2 capabilities)
        Column {
            anchors.right: parent.right
            anchors.rightMargin: 20 * scaleFactor
            anchors.verticalCenter: parent.verticalCenter
            spacing: 10 * scaleFactor

            // Switch button (always present)
            Button {
                width: 60 * scaleFactor
                height: 60 * scaleFactor
                checkable: true
                checked: controls.deviceOn
                enabled: controls.deviceStatus === "online"
                visible: true

                background: Rectangle {
                    color: parent.checked ? Constants.themeColor : "#FFFFFF"
                    border.color: Constants.themeColor
                    border.width: 2
                    radius: 5
                }

                contentItem: ColorizedImage {
                    source: "qrc:/images/switch-icon.png"
                    color: parent.checked ? "#FFFFFF" : Constants.themeColor
                    width: 40 * scaleFactor
                    height: 40 * scaleFactor
                    anchors.centerIn: parent
                }

                onClicked: {
                    SmartThingsClient.sendCommand(controls.device.deviceId, "switch", checked ? "on" : "off")
                }
            }

            // Dynamic capability buttons
            Repeater {
                model: {
                    if (!controls.device || !controls.device.capabilities) return []
                    var caps = []
                    for (var i = 0; i < controls.device.capabilities.length; i++) {
                        var cap = controls.device.capabilities[i]
                        if (cap !== "switch" && cap !== "auto" && cap !== "refresh" && cap !== "firmwareUpdate") {
                            caps.push(cap)
                        }
                    }
                    return caps.slice(2, 4)
                }

                Button {
                    width: 60 * scaleFactor
                    height: 60 * scaleFactor
                    checkable: modelData === "airConditionerFanMode"
                    checked: modelData === "airConditionerFanMode" && controls.fanMode !== "auto"
                    enabled: controls.deviceOn

                    background: Rectangle {
                        color: parent.checked ? Constants.themeColor : "#FFFFFF"
                        border.color: Constants.themeColor
                        border.width: 2
                        radius: 5
                    }

                    contentItem: ColorizedImage {
                        source: modelData === "airConditionerFanMode" ? "qrc:/images/fan-mode-icon.png" :
                                modelData === "samsungce.airQualityHealthConcern" ? "qrc:/images/air-quality-icon.png" :
                                "qrc:/images/default-capability-icon.png"
                        color: parent.checked ? "#FFFFFF" : Constants.themeColor
                        width: 40 * scaleFactor
                        height: 40 * scaleFactor
                        anchors.centerIn: parent
                    }

                    onClicked: {
                        if (modelData === "airConditionerFanMode") {
                            SmartThingsClient.sendCommand(controls.device.deviceId, modelData, checked ? "auto" : controls.fanMode)
                        }
                    }
                }
            }
        }

        Component.onCompleted: {
            console.log("DeviceView loaded for device:", device ? device.label : "null")
        }
    }
