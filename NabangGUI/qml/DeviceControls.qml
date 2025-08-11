import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    property var device
    property real scaleFactor: 1.0

    // Capabilities
    property bool hasSwitch: device && device.capabilities && (device.capabilities.includes("switch") || device.components.icemaker)
    property bool hasSwitchLevel: device && device.capabilities && device.capabilities.includes("switchLevel")
    property bool hasFanMode: device && device.capabilities && device.capabilities.includes("airConditionerFanMode")
    property bool hasAirQuality: device && device.capabilities && device.capabilities.includes("samsungce.airQualityHealthConcern")
    property bool hasAuto: device && device.capabilities && (device.capabilities.includes("airConditionerFanMode") || device.capabilities.includes("auto"))

    // Device status and attributes
    property string deviceStatus: device && device.status ? device.status : "offline"
    property bool deviceOn: hasSwitch && device.attributes && device.attributes.switch === "on"
    property int lightLevel: hasSwitchLevel && device.attributes && device.attributes.level ? device.attributes.level : 0
    property string fanMode: hasFanMode && device.attributes && device.attributes.fanMode ? device.attributes.fanMode : "auto"
    property string airQuality: hasAirQuality && device.attributes && device.attributes["samsungce.airQualityHealthConcern"] ? device.attributes["samsungce.airQualityHealthConcern"] : "unknown"
    property bool autoMode: hasAuto && device.attributes && (hasFanMode ? device.attributes.fanMode === "auto" : device.attributes.auto === true)

    // Enable controls only if device is online
    property bool isEnabled: deviceStatus === "online"

    // Update status on changes
    Connections {
        target: SmartThingsClient
        function onDeviceStatusChanged(deviceId, status, attributes) {
            if (device && deviceId === device.deviceId) {
                deviceStatus = status
                if (attributes.switch) device.attributes.switch = attributes.switch
                if (attributes.level) device.attributes.level = attributes.level
                if (attributes.fanMode) device.attributes.fanMode = attributes.fanMode
                if (attributes.auto) device.attributes.auto = attributes.auto
                if (attributes["samsungce.airQualityHealthConcern"]) device.attributes["samsungce.airQualityHealthConcern"] = attributes["samsungce.airQualityHealthConcern"]
            }
        }
    }

    Component.onCompleted: {
        console.log("DeviceControls loaded for device:", device ? device.label : "null", "has icemaker:", device && device.components && device.components.icemaker ? "yes" : "no")
    }
}
