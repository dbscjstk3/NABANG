import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: 100

    Image {
        id: sun
        anchors.verticalCenter: parent.verticalCenter
        anchors.right: parent.right
        anchors.rightMargin: 168
        width: 72
        source: "images/sun.png"
        fillMode: Image.PreserveAspectFit
    }

    Image {
        id: nabangLogo
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.verticalCenter: parent.verticalCenter
        width: 96
        source: "images/nabang-logo.png"
        fillMode: Image.PreserveAspectFit
    }

    Image {
        id: guest
        anchors.verticalCenter: parent.verticalCenter
        anchors.left: parent.left
        anchors.leftMargin: 32
        width: 72
        source: "images/guest.png"
        fillMode: Image.PreserveAspectFit
    }

    Image {
        id: setting
        anchors.verticalCenter: parent.verticalCenter
        anchors.right: parent.right
        anchors.rightMargin: 32
        width: 84
        source: "images/setting.png"
        fillMode: Image.PreserveAspectFit
    }
}
