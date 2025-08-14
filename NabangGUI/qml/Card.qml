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

        Rectangle {
            x: 0
            y: 0
            width: 324 * scaleFactor
            height: 274 * scaleFactor
            radius: 10
            color: ColorStyle.greyLight1
        }

        // Device name instead of temp
        Text {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.margins: 10 * scaleFactor
            text: device ? device.label : ""
            font.pixelSize: 30 * scaleFactor
            font.weight: Font.Medium
            color: ColorStyle.greyDark4
        }

        // Device type icon on the left middle
        Image {
            anchors.centerIn: parent
            width: 140 * scaleFactor
            height: 140 * scaleFactor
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

        // Status text and icon instead of color dot
        Row {
            anchors.bottom: parent.bottom
            anchors.right: parent.right
            anchors.margins: 10 * scaleFactor
            spacing: 5 * scaleFactor

            Text {
                text: device ? (device.status === "online" ? (device.attributes.switch === "on" ? "ON" : "OFF") : (device.status === "offline" ? "OFFLINE" : "OFF")) : "OFF"
                font.pixelSize: 24 * scaleFactor
                color: device.status === "online" ? (device.attributes.switch === "on" ? "#3c94eb" : ColorStyle.pinkyRed) : ColorStyle.greyDark1
            }

            Image {
                source: device.status === "online" ? (device.attributes.switch === "on" ? "qrc:/images/wifi-on.png" : "qrc:/images/wifi-on-switch-off.png") : "qrc:/images/wifi-off.png"
                width: 30 * scaleFactor
                height: 30 * scaleFactor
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
