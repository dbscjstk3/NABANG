import QtQuick 2.15
import QtQuickUltralite.Extras

Item {
    id: root
    property var device
    property real scaleFactor: 1.0
    width: 324 * scaleFactor
    height: 274 * scaleFactor

    signal clicked

    Item {
        width: 324 * scaleFactor
        height: 274 * scaleFactor

        // Background images and rectangles from original
        Image {
            source: "qrc:/images/card-back-topleft.png"
            scale: scaleFactor
        }

        Rectangle {
            x: 12 * scaleFactor
            width: 301 * scaleFactor
            height: 12 * scaleFactor
            color: "#f0f0f0"  // Assuming ColorStyle.greyLight1 is "#f0f0f0"
        }

        Image {
            x: 313 * scaleFactor
            source: "qrc:/images/card-back-topright.png"
            scale: scaleFactor
        }

        Rectangle {
            y: 12 * scaleFactor
            width: 324 * scaleFactor
            height: 250 * scaleFactor
            color: "#f0f0f0"
        }

        Image {
            y: 262 * scaleFactor
            source: "qrc:/images/card-back-bottomleft.png"
            scale: scaleFactor
        }

        Rectangle {
            x: 12 * scaleFactor
            y: 262 * scaleFactor
            width: 301 * scaleFactor
            height: 12 * scaleFactor
            color: "#f0f0f0"
        }

        Image {
            x: 313 * scaleFactor
            y: 262 * scaleFactor
            source: "qrc:/images/card-back-bottomright.png"
            scale: scaleFactor
        }

        // Device name instead of temp
        Text {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.margins: 10 * scaleFactor
            text: device ? device.label : ""
            font.pixelSize: 30 * scaleFactor
            font.weight: Font.Medium
            color: "#333333"  // Assuming ColorStyle.greyDark4 is "#333333"
        }

        // Device type icon on the left middle
        Image {
            anchors.centerIn: parent
            width: 100 * scaleFactor
            height: 100 * scaleFactor
            source: {
                if(!device || !device.categories || device.categories.length === 0){
                    return "qrc:/images/unknown.png"
                }
                var category = device.categories[0]
                if (category === "Switch") {
                    if (device.capabilities && device.capabilities.includes("switchLevel")) {
                        return "qrc:/images/light.png"
                    }
                    return "qrc:/images/switch.png"
                }
                if (category === "Refrigerator") {
                    return "qrc:/images/fridge.png"
                }
                if (category === "Thermostat") {
                    return "qrc:/images/air-conditioner.png"
                }
                if (category === "AirPurifier") {
                    return "qrc:/images/air-purifier.png"
                }
                return "qrc:/images/unknown.png"
            }
            fillMode: Image.PreserveAspectFit
        }

        // Auto indicator for all devices
        Image {
            id: autoIndicator
            visible: device && device.auto_  // Assuming device has an 'auto_' property
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 25 * scaleFactor
            anchors.left: parent.left
            anchors.leftMargin: 22 * scaleFactor
            source: "qrc:/images/auto-card.png"
        }

        // Capability icons
        Row {
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.margins: 10 * scaleFactor
            spacing: 5 * scaleFactor
            visible: device && !device.auto_ && device.capabilities

            Repeater {
                model: device && device.capabilities ? device.capabilities.slice(0, 4) : []
                ColorizedImage {
                    source: modelData === "switch" ? "qrc:/images/switch-icon.png" :
                            modelData === "switchLevel" ? "qrc:/images/light-icon.png" :
                            modelData === "airConditionerFanMode" ? "qrc:/images/fan-mode-icon.png" :
                            modelData === "fanControl" ? "qrc:/images/fan-control-icon.png" :
                            modelData === "samsungce.airQualityHealthConcern" ? "qrc:/images/air-quality-icon.png" : "qrc:/images/default-capability-icon.png"
                    color: Constants.themeColor
                    width: 20 * scaleFactor
                    height: 20 * scaleFactor
                }
            }
        }

        // Status text and icon instead of color dot
        Row {
            anchors.bottom: parent.bottom
            anchors.right: parent.right
            anchors.margins: 10 * scaleFactor
            spacing: 5 * scaleFactor

            Text {
                text: device ? (device.status === "online" ? (device.attributes.switch === "on" ? "ON" : "OFF") : (device.status === "offline" ? "OFFLINE" : "OFF")) : "OFF"
                font.pixelSize: 16 * scaleFactor
                color: device.status === "online" ? (device.attributes.switch === "on" ? "#3c94eb" : ColorStyle.pinkyRed) : ColorStyle.greyDark1
            }

            Image {
                source: device.status === "online" ? (device.attributes.switch === "on" ? "qrc:/images/wifi-on.png" : "qrc:/images/wifi-on-switch-off.png") : "qrc:/images/wifi-off.png"
                width: 20 * scaleFactor
                height: 20 * scaleFactor
            }
        }

        MouseArea {
            anchors.fill: parent
            onClicked: {
                console.log("Card clicked, device:", device.label, "status:", device.status, "switch:", device.attributes.switch)
                root.clicked()
            }
        }
    }
}
