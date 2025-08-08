import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuickUltralite.Extras

Item {
    id: root
    property var device
    property real scaleFactor: 1.0
    width: 325 * scaleFactor
    height: 250 * scaleFactor

    signal clicked

    Rectangle {
        anchors.fill: parent
        color: "#ffffff"
        border.color: "#d5dbe0"
        border.width: 1
        radius: 10

        Text {
            anchors.top: parent.top
            anchors.left: parent.left
            anchors.margins: 10 * scaleFactor
            text: device ? device.label : "No Device"
            font.family: "Roboto"
            font.pixelSize: 20 * scaleFactor
            color: Constants.textColor
        }

        Row {
            anchors.top: parent.top
            anchors.right: parent.right
            anchors.margins: 10 * scaleFactor
            spacing: 5 * scaleFactor

            ColorizedImage {
                source: device && device.status === "online" ? "qrc:/images/wifi.png" : "qrc:/images/no-wifi.png"
                width: 20 * scaleFactor
                height: 20 * scaleFactor
                fillMode: Image.PreserveAspectFit
                color: device && device.status === "online" ? "#ffffff" : "#808080"
            }

            Rectangle {
                width: 10 * scaleFactor
                height: 10 * scaleFactor
                radius: 5 * scaleFactor
                color: device && device.attributes && device.attributes.switch === "on" ? "green" : "red"
            }
        }

        Text {
            anchors.bottom: parent.bottom
            anchors.left: parent.left
            anchors.margins: 10 * scaleFactor
            text: {
                if (!device || !device.capabilities) return ""
                if (device.capabilities.includes("switchLevel")) {
                    return "Brightness: " + (device.attributes.level || 0) + "%"
                } else if (device.capabilities.includes("airConditionerFanMode")) {
                    return "Fan Mode: " + (device.attributes.fanMode || "unknown")
                } else if (device.capabilities.includes("samsungce.airQualityHealthConcern")) {
                    return "Air Quality: " + (device.attributes.value || "unknown")
                }
                return ""
            }
            font.family: "Roboto"
            font.pixelSize: 16 * scaleFactor
            color: Constants.textColor
        }

        MouseArea {
            anchors.fill: parent
            onClicked: {
                root.clicked()
            }
        }
    }
}
