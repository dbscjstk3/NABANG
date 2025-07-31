import QtQuick
import QtQuick.Controls
import NabangGUI

Rectangle {
    id: root
    width: 456
    height: 72
    color: "#ffffff"
    radius: 90
    property alias text: buttonText.text
    property color textColor: "#fe7709"
    property color backgroundColor: "#ffffff"
    signal clicked

    Text {
        id: buttonText
        anchors.centerIn: parent
        color: root.textColor
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
        font.styleName: "Bold"
    }

    MouseArea {
        id: mouseArea
        anchors.fill: parent
        enabled: root.enabled
        onClicked: {
            console.log("NabangButton clicked:", root.text)
            root.clicked()
        }
    }

    onBackgroundColorChanged: {
        root.color = backgroundColor
    }
}
