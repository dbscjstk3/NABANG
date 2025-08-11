import QtQuick
import QtQuick.Controls
import QtQuickUltralite.Extras

Item {
    id: root
    width: Constants.width
    height: 100

    property bool showBackButton: false
    property bool settingsEnabled: true
    property alias title: titleText.text

    signal settingsClicked
    signal lightClicked
    signal blueClicked
    signal userClicked
    signal backClicked

    Item {
        width: backImage.width + backImage.x * 2
        height: parent.height
        opacity: root.showBackButton ? 1 : 0

        Behavior on opacity {
            NumberAnimation{}
        }

        ColorizedImage {
            x: 32
            id: backImage
            color: "#fe7709"
            anchors.verticalCenter: parent.verticalCenter
            source: "qrc:/images/back.png"
            width: 64
            height: 64
        }
    }

    MouseArea {
        enabled: root.showBackButton
        height: parent.height
        width: label.x + titleText.width
        onClicked: root.backClicked()
    }

    Item {
        id: label
        x: showBackButton ? 128 : 68
        height: parent.height

        Behavior on x {
            NumberAnimation{}
        }

        Text {
            id: titleText
            anchors.verticalCenter: parent.verticalCenter
            font.pixelSize: 32
            color: "#000000"
            opacity: root.showBackButton ? 1 : 0

            Behavior on opacity {
                NumberAnimation{}
            }
        }
    }

    Image {
        id: user
        visible: opacity > 0
        anchors.verticalCenter: parent.verticalCenter
        anchors.left: parent.left
        anchors.leftMargin: 32
        width: 72
        opacity: root.showBackButton ? 0 : 1
        source: "qrc:/images/guest.png"
        fillMode: Image.PreserveAspectFit

        Behavior on opacity {
            NumberAnimation{}
        }

        MouseArea {
            id: ma_user
            anchors.fill: parent
            anchors.margins: -15;

            Connections {
                target: ma_user
                function onClicked() {
                    userClicked()
                }
            }
        }
    }

    Image {
        id: setting
        anchors.verticalCenter: parent.verticalCenter
        anchors.right: parent.right
        anchors.rightMargin: 32
        width: 84
        source: "qrc:/images/setting.png"
        fillMode: Image.PreserveAspectFit

        MouseArea {
            anchors.fill: parent
            anchors.margins: -15;
            enabled: settingsEnabled

            onClicked: {
                settingsClicked()
            }
        }
    }

    Image {
        id: light
        anchors.verticalCenter: parent.verticalCenter
        anchors.right: parent.right
        anchors.rightMargin: 140
        width: 72
        source: "qrc:/images/sun.png"
        fillMode: Image.PreserveAspectFit

        MouseArea {
            id: ma_light
            anchors.fill: parent
            anchors.margins: -15;

            Connections {
                target: ma_light
                function onClicked(){
                    lightClicked()
                }
            }
        }
    }

    Image {
        id: bluelight
        anchors.verticalCenter: parent.verticalCenter
        anchors.right: parent.right
        anchors.rightMargin: 248
        width: 64
        source: "qrc:/images/bluelight.png"
        fillMode: Image.PreserveAspectFit

        MouseArea {
            id: ma_blue
            anchors.fill: parent
            anchors.margins: -15;

            Connections {
                target: ma_blue
                function onClicked(){
                    blueClicked()
                }
            }
        }
    }

    Image {
        id: nabangLogo
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.verticalCenter: parent.verticalCenter
        width: 96
        source: "qrc:/images/nabang-logo.png"
        fillMode: Image.PreserveAspectFit
    }
}
