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
            source: device ? (device.capabilities.includes("switchLevel") ? "qrc:/images/light.png" :
                 device.capabilities.includes("airConditionerFanMode") ? "qrc:/images/air-purifier.png" :
                 device.capabilities.includes("icemaker") ? "qrc:/images/fridge.png" :
                 "qrc:/images/switch.png") : "qrc:/images/switch.png"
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

        // Icons for up to 4 available capabilities when not auto
        Row {
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.margins: 10 * scaleFactor
            spacing: 5 * scaleFactor
            visible: device && !device.auto_ && device.capabilities

            Repeater {
                model: device.capabilities.slice(0, 4)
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
                text: device ? (device.status === "online" ? (device.attributes.switch === "on" ? "ON" : "WiFi ON, Switch OFF") : (device.status === "offline" ? "No WiFi" : "OFF")) : "OFF"
                font.pixelSize: 16 * scaleFactor
                color: device.status === "online" ? (device.attributes.switch === "on" ? "green" : "orange") : "red"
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
