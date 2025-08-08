import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    property var device
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop {
                position: 0.0
                color: device && device.capabilities.includes("samsungce.airQualityHealthConcern") ?
                    (device.attributes.value === "good" ? "#00FF00" :
                     device.attributes.value === "moderate" ? "#FFFF00" :
                     device.attributes.value === "slightlyUnhealthy" ? "#FFA500" :
                     device.attributes.value === "unhealthy" ? "#FF0000" :
                     device.attributes.value === "veryUnhealthy" ? "#800080" :
                     device.attributes.value === "hazardous" ? "#8B0000" : "#808080") : "#ffffff"
            }
            GradientStop { position: 1.0; color: "#ffffff" }
        }

        Column {
            anchors.centerIn: parent
            spacing: 10 * scaleFactor

            Text {
                text: device ? device.label : "No Device"
                font.family: "Roboto"
                font.pixelSize: 24 * scaleFactor
                color: Constants.textColor
                horizontalAlignment: Text.AlignHCenter
            }

            Switch {
                visible: device && device.capabilities.includes("switch")
                checked: device && device.attributes.switch === "on"
                enabled: device && device.status === "online"
                onCheckedChanged: {
                    if (device) {
                        console.log("Toggling switch for device:", device.label, "to:", checked ? "on" : "off")
                        SmartThingsClient.sendCommand(device.deviceId, "switch", checked ? "on" : "off")
                    }
                }
            }

            Button {
                text: qsTr("Auto")
                visible: device && device.capabilities.includes("airConditionerFanMode")
                enabled: device && device.status === "online" && device.attributes.switch === "on"
                width: 100 * scaleFactor
                height: 40 * scaleFactor
                contentItem: Text {
                    text: parent.text
                    font.family: "Roboto"
                    font.pixelSize: 16 * scaleFactor
                    color: "#ffffff"
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle {
                    color: Constants.themeColor
                    radius: 5
                }
                onClicked: {
                    if (device) {
                        console.log("Setting fan mode to auto for device:", device.label)
                        SmartThingsClient.sendCommand(device.deviceId, "airConditionerFanMode", "auto")
                    }
                }
            }

            Slider {
                visible: device && device.capabilities.includes("switchLevel")
                from: 0
                to: 100
                value: device && device.attributes.level ? device.attributes.level : 0
                enabled: device && device.status === "online" && device.attributes.switch === "on"
                width: 200 * scaleFactor
                onValueChanged: {
                    if (device) {
                        console.log("Setting switch level for device:", device.label, "to:", value)
                        SmartThingsClient.sendCommand(device.deviceId, "switchLevel", Math.round(value))
                    }
                }
            }

            ComboBox {
                visible: device && device.capabilities.includes("airConditionerFanMode")
                model: ["auto", "low", "medium", "high"]
                currentIndex: {
                    if (!device || !device.attributes.fanMode) return 0
                    var modes = ["auto", "low", "medium", "high"]
                    return modes.indexOf(device.attributes.fanMode)
                }
                enabled: device && device.status === "online" && device.attributes.switch === "on"
                width: 150 * scaleFactor
                onCurrentIndexChanged: {
                    if (device && currentIndex >= 0) {
                        var modes = ["auto", "low", "medium", "high"]
                        console.log("Setting fan mode for device:", device.label, "to:", modes[currentIndex])
                        SmartThingsClient.sendCommand(device.deviceId, "airCondition
