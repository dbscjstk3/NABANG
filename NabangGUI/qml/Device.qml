import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    property var device: null // SmartThings device object from SmartThingsClient
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)

    // Capabilities
    property bool hasSwitch: device && device.capabilities && device.capabilities.includes("switch")
    property bool hasSwitchLevel: device && device.capabilities && device.capabilities.includes("switchLevel")
    property bool hasFanMode: device && device.capabilities && device.capabilities.includes("airConditionerFanMode")
    property bool hasUpperFan: device && device.components && device.components["upperFan"] && device.components["upperFan"].capabilities && device.components["upperFan"].capabilities.includes("fanControl")
    property bool hasLowerFan: device && device.components && device.components["lowerFan"] && device.components["lowerFan"].capabilities && device.components["lowerFan"].capabilities.includes("fanControl")
    property bool hasAirQuality: device && device.capabilities && device.capabilities.includes("samsungce.airQualityHealthConcern")

    // Device status and attributes
    property string deviceStatus: device && device.status ? device.status : "offline"
    property string switchState: hasSwitch ? device.switch : "off"
    property int switchLevel: hasSwitchLevel ? device.switchLevel : 0
    property string fanMode: hasFanMode ? device.airConditionerFanMode : ""
    property string upperFanState: hasUpperFan ? device.components["upperFan"].fanControl : ""
    property string lowerFanState: hasLowerFan ? device.components["lowerFan"].fanControl : ""
    property string airQualityLevel: hasAirQuality ? device.airQualityHealthConcern : "unknown"

    // Enable controls only if device is online and powered on
    property bool isEnabled: deviceStatus === "online" && (hasSwitch ? switchState === "on" : true)

    // Enums for status
    enum Status {
        Off,
        Online,
        Offline
    }

    // Enums for fan levels (for fanControl)
    enum FanLevel {
        Off,
        Low,
        Medium,
        High
    }

    // UI layout
    Column {
        anchors.fill: parent
        spacing: 10 * scaleFactor
        visible: device !== null

        // Device Name
        Text {
            text: device ? device.label : "No Device"
            font.family: "Roboto"
            font.pixelSize: 20 * scaleFactor
            color: Constants.textColor
        }

        // Switch Control
        Switch {
            visible: hasSwitch
            checked: switchState === "on"
            enabled: deviceStatus === "online"
            onCheckedChanged: {
                if (checked) {
                    SmartThingsClient.sendCommand(device.deviceId, "switch", "on")
                } else {
                    SmartThingsClient.sendCommand(device.deviceId, "switch", "off")
                }
            }
        }

        // Switch Level Control
        Slider {
            visible: hasSwitchLevel
            value: switchLevel
            from: 0
            to: 100
            enabled: isEnabled
            onValueChanged: {
                if (hasSwitchLevel) {
                    SmartThingsClient.sendCommand(device.deviceId, "switchLevel", value)
                }
            }
        }

        // Fan Mode Control
        ComboBox {
            visible: hasFanMode
            model: ["auto", "low", "medium", "high"]
            currentIndex: fanMode === "auto" ? 0 : fanMode === "low" ? 1 : fanMode === "medium" ? 2 : fanMode === "high" ? 3 : -1
            enabled: isEnabled
            onCurrentIndexChanged: {
                if (hasFanMode && currentIndex >= 0) {
                    var modes = ["auto", "low", "medium", "high"]
                    SmartThingsClient.sendCommand(device.deviceId, "airConditionerFanMode", modes[currentIndex])
                }
            }
        }

        // Upper Fan Control
        Column {
            visible: hasUpperFan
            spacing: 5 * scaleFactor
            Text {
                text: "Upper Fan"
                font.family: "Roboto"
                font.pixelSize: 16 * scaleFactor
                color: Constants.textColor
            }
            ComboBox {
                model: ["off", "low", "medium", "high"]
                currentIndex: upperFanState === "off" ? 0 : upperFanState === "low" ? 1 : upperFanState === "medium" ? 2 : upperFanState === "high" ? 3 : -1
                enabled: isEnabled
                onCurrentIndexChanged: {
                    if (hasUpperFan && currentIndex >= 0) {
                        var states = ["off", "low", "medium", "high"]
                        SmartThingsClient.sendComponentCommand(device.deviceId, "upperFan", "fanControl", states[currentIndex])
                    }
                }
            }
        }

        // Lower Fan Control
        Column {
            visible: hasLowerFan
            spacing: 5 * scaleFactor
            Text {
                text: "Lower Fan"
                font.family: "Roboto"
                font.pixelSize: 16 * scaleFactor
                color: Constants.textColor
            }
            ComboBox {
                model: ["off", "low", "medium", "high"]
                currentIndex: lowerFanState === "off" ? 0 : lowerFanState === "low" ? 1 : lowerFanState === "medium" ? 2 : lowerFanState === "high" ? 3 : -1
                enabled: isEnabled
                onCurrentIndexChanged: {
                    if (hasLowerFan && currentIndex >= 0) {
                        var states = ["off", "low", "medium", "high"]
                        SmartThingsClient.sendComponentCommand(device.deviceId, "lowerFan", "fanControl", states[currentIndex])
                    }
                }
            }
        }

        // Air Quality Indicator
        Rectangle {
            visible: hasAirQuality
            width: 100 * scaleFactor
            height: 50 * scaleFactor
            color: airQualityLevel === "good" ? "#00FF00" :
                   airQualityLevel === "moderate" ? "#FFFF00" :
                   airQualityLevel === "slightlyUnhealthy" ? "#FFA500" :
                   airQualityLevel === "unhealthy" ? "#FF0000" :
                   airQualityLevel === "veryUnhealthy" ? "#800080" :
                   airQualityLevel === "hazardous" ? "#8B0000" : "#808080"
            Text {
                anchors.centerIn: parent
                text: airQualityLevel
                font.family: "Roboto"
                font.pixelSize: 16 * scaleFactor
                color: "white"
            }
        }
    }

    // Update status on changes
    Connections {
        target: SmartThingsClient
        function onDeviceStatusChanged(deviceId, status, attributes) {
            if (deviceId === device.deviceId) {
                deviceStatus = status
                if (attributes.switch) switchState = attributes.switch
                if (attributes.switchLevel) switchLevel = attributes.switchLevel
                if (attributes.airConditionerFanMode) fanMode = attributes.airConditionerFanMode
                if (attributes["upperFan.fanControl"]) upperFanState = attributes["upperFan.fanControl"]
                if (attributes["lowerFan.fanControl"]) lowerFanState = attributes["lowerFan.fanControl"]
                if (attributes["samsungce.airQualityHealthConcern"]) airQualityLevel = attributes["samsungce.airQualityHealthConcern"]
            }
        }
    }

    Component.onCompleted: {
        console.log("Device loaded:", device ? device.label : "No device")
    }
}
