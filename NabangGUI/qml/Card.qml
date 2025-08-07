import QtQuick
import QtQuickUltralite.Extras

Item {
    id: root

    property Device device

    width: 325
    height: 250

    signal selected

    Item {
        id: item1
        width: 325
        height: 250

        Image {
            source: "qrc:/images/card-back-topleft.png"
        }

        Rectangle {
            x: 12
            width: 301
            height: 12
            color: ColorStyle.greyLight1
        }

        Image {
            x: 313
            source: "qrc:/images/card-back-topright.png"
        }

        Rectangle {
            x: 0
            y: 12
            width: 325
            height: 226
            color: ColorStyle.greyLight1
        }

        Image {
            y: 238
            source: "qrc:/images/card-back-bottomleft.png"
        }

        Rectangle {
            x: 12
            y: 238
            width: 301
            height: 12
            color: ColorStyle.greyLight1
        }

        Image {
            x: 313
            y: 238
            source: "qrc:/images/card-back-bottomright.png"
        }

        Image {
            x: 25
            y: 178
            width: 275
            source: "qrc:/images/separator-line.png"
        }

        Image {
            id: autoIndicator
            visible: root.device.status !== Device.Off && root.device.auto_
            anchors.bottom: parent.bottom
            anchors.bottomMargin: 25
            anchors.left: parent.left
            anchors.leftMargin: 22
            source: "qrc:/images/auto-card.png"
        }

        Row {
            id: deviceText
            anchors.top: parent.top
            anchors.leftMargin: 23
            anchors.left: parent.left
            anchors.topMargin: 22
            anchors.right: parent.right

            height: 48
            width: device.text.length !== 0 ? 92 : 0
            visible: device.text.length !== 0

            Text {
                id: device
                text: root.device.power ? root.device.name : ""
                font.pixelSize: 60
                font.weight: Font.Medium
                color: ColorStyle.greyDark4
                visible: text.length !== 0
                height: parent.height
                anchors.topMargin: -8
                anchors.top: parent.top
            }
        }

        Row {
            anchors.bottom: parent.bottom
            anchors.leftMargin: -470
            anchors.bottomMargin: 23
            anchors.left: parent.right

            spacing: 3

            Text {
                text: ((root.device.status === Device.nowifi) ? qsTr("연결 안 됨") : qsTr("연결됨"))
                color: ColorStyle.greyDark1
            }

            ColorizedImage {
                y: 3
                source: "qrc:/images/status-small.png"
                color: ((root.device.status === Device.nowifi) ? ColorStyle.greyMedium3 : ColorStyle.blue)
            }
        }

        MouseArea {
            id: ta
            enabled: root.enabled
            anchors.fill: parent
            z: 1

            Connections {
                target: ta
                onClicked: root.selected()
            }

        }
    }

    PowerSwitch {
        id: enabledSwitch
        y: 100
        enabled: root.enabled

        width: 128
        height: 70

        anchors.right: parent.right
        anchors.rightMargin: 30
        checked: root.device.status !== device.Off

        Connections {
            target: enabledSwitch

            onEnabledChanged: {
                enabledSwitch.checked = (root.device.status !== device.Off)
            }

            onCheckedChanged: {
                root.device.power = enabledSwitch.checked
            }
        }
    }
}
