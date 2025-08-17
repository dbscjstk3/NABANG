import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    property var device
    property real scaleFactor: 1.0

    // Capabilities
    property bool hasSwitch: device && device.capabilities && device.capabilities.includes("switch")
    property bool hasSwitchLevel: device && device.capabilities && device.capabilities.includes("switchLevel")
    property bool hasFanMode: device && device.capabilities && device.capabilities.includes("airConditionerFanMode")
    property bool hasAirQuality: device && device.capabilities && device.capabilities.includes("samsungce.airQualityHealthConcern")
    property bool hasThermostatMode: device && device.capabilities && device.capabilities.includes("thermostatMode")
    property bool hasTemperatureMeasurement: device && device.capabilities && device.capabilities.includes("temperatureMeasurement")
    property bool hasCoolingSetpoint: device && device.capabilities && device.capabilities.includes("thermostatCoolingSetpoint")
    property bool hasRefrigeration: device && device.capabilities && device.capabilities.includes("refrigeration")

    property string deviceId: ""
    property var attributes: ({})
    property bool deviceOn: false
    property var fanModes: []

    // Device type
    property string deviceType: {
        if (!device || !device.categories || device.categories.length === 0 || !device.categories[0])
            return "Unknown"
        return device.categories[0]
    }

    // Device status and attributes
    property string deviceStatus: device && device.status ? device.status : "offline"
//    property bool deviceOn: hasSwitch && device.attributes && device.attributes.switch === "on"
    property int lightLevel: hasSwitchLevel && device.attributes && device.attributes.level ? device.attributes.level : 0
    property string fanMode: hasFanMode && device.attributes && device.attributes.fanMode && fanModes.includes(device.attributes.fanMode) ? device.attributes.fanMode : "auto"
//    property var fanModes: device ? SmartThingsClient.data(SmartThingsClient.index(device.index, 0), Qt.UserRole + 9) : ["auto", "low", "medium", "high", "sleep"]
    property string airQuality: hasAirQuality && device.attributes && device.attributes.airQuality ? device.attributes.airQuality : "unknown"
    property string thermostatMode: hasThermostatMode && device.attributes && device.attributes.thermostatMode ? device.attributes.thermostatMode : "off"
    property int temperatureC: hasTemperatureMeasurement && device.attributes && device.attributes.temperature && device.attributes.temperature.unit === "F" ? Math.round((device.attributes.temperature.value - 32) * 5 / 9) : 0
    property int coolingSetpointC: hasCoolingSetpoint && device.attributes && device.attributes.coolingSetpoint && device.attributes.coolingSetpoint.unit === "F" ? Math.round((device.attributes.coolingSetpoint.value - 32) * 5 / 9) : 0
    property string rapidFreezing: hasRefrigeration && device.attributes && device.attributes.rapidFreezing ? device.attributes.rapidFreezing : "off"

    // Update status on changes
    Connections {
        target: SmartThingsClient
        function onDeviceStatusChanged(deviceId, status, attributes) {
            if (device && deviceId === device.deviceId) {
                console.log("DeviceControls updating for", device.label, "status:", status, "attributes:", JSON.stringify(attributes))
                device.status = status
                device.attributes = attributes
                // Trigger property updates
                deviceStatus = status
                deviceOn = hasSwitch && attributes.switch === "on"
                lightLevel = hasSwitchLevel && attributes.level ? attributes.level : 0
                fanMode = hasFanMode && attributes.fanMode && fanModes.includes(attributes.fanMode) ? attributes.fanMode : "auto"
                airQuality = hasAirQuality && attributes.airQuality ? attributes.airQuality : "unknown"
                thermostatMode = hasThermostatMode && attributes.thermostatMode ? attributes.thermostatMode : "off"
                temperatureC = hasTemperatureMeasurement && attributes.temperature && attributes.temperature.unit === "F" ? Math.round((attributes.temperature.value - 32) * 5 / 9) : 0
                coolingSetpointC = hasCoolingSetpoint && attributes.coolingSetpoint && attributes.coolingSetpoint.unit === "F" ? Math.round((attributes.coolingSetpoint.value - 32) * 5 / 9) : 0
                rapidFreezing = hasRefrigeration && attributes.rapidFreezing ? attributes.rapidFreezing : "off"
            }
        }
    }

    // Keep deviceOn and attributes.switch in sync
    onAttributesChanged: {
        var sw = attributes && attributes.switch ? attributes.switch : "off"
        deviceOn = (sw === "on")
    }

    onDeviceOnChanged: {
        // ensure attributes reflects the boolean toggle
        if (!attributes) attributes = ({})
        attributes.switch = deviceOn ? "on" : "off"
    }

    // Timer for fake auto mode (Switch)
    Timer {
        id: autoTimerSwitch
        interval: 60000 // 1 minute
        running: device && device.auto_ && deviceType === "Switch"
        repeat: true
        onTriggered: {
            if (device) {
                var newState = device.attributes.switch === "on" ? "off" : "on"
                SmartThingsClient.sendCommand(device.deviceId, "main", "switch", newState, [])
                console.log("Fake auto: Set switch to", newState, "for", device.label)
            }
        }
    }

    // Timer for fake auto mode (Light)
    Timer {
        id: autoTimerLight
        interval: 60000 // 1 minute
        running: device && device.auto_ && deviceType === "Switch" && hasSwitchLevel
        repeat: true
        onTriggered: {
            if (device) {
                var newLevel = Math.random() * 100
                SmartThingsClient.sendCommand(device.deviceId, "main", "switchLevel", "setLevel", [Math.round(newLevel)])
                console.log("Fake auto: Set light level to", newLevel, "for", device.label)
            }
        }
    }

    // Timer for fake auto mode (Refrigerator)
    Timer {
        id: autoTimerRefrigerator
        interval: 60000 // 1 minute
        running: device && device.auto_ && deviceType === "Refrigerator"
        repeat: true
        onTriggered: {
            if (device) {
                var setpointC = -10
                var setpointF = Math.round(setpointC * 9 / 5 + 32)
                SmartThingsClient.sendCommand(device.deviceId, "main", "thermostatCoolingSetpoint", "setCoolingSetpoint", [setpointF])
                console.log("Fake auto: Set cooling setpoint to", setpointC, "C (", setpointF, "F) for", device.label)
            }
        }
    }

    Component.onCompleted: {
        console.log("DeviceControls loaded for device:", device ? device.label : "null", "type:", deviceType, "fanModes:", JSON.stringify(fanModes))
    }
}
