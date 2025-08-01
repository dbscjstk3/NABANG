import QtQuick
import QtQuick.Controls
import NabangGUI

Rectangle {
    id: root
    width: 72
    height: 72
    color: "#ffffff"
    radius: 180
    property alias text: buttonText.text
    property color textColor: "#fe7709"
    property color backgroundColor: "#ffffff"
    property string imageSource: ""
    signal clicked

    Row {
        id: contentRow
        anchors.centerIn: parent
        spacing: 10
        visible: buttonText.text !== "" || imageSource !== ""

        Image {
            id: buttonImage
            source: root.imageSource
            width: root.imageSource ? 40 : 0
            height: 40
            visible: true
            fillMode: Image.PreserveAspectFit
            onStatusChanged: {
                if (status === Image.Error) {
                    console.log("Error loading button image:", source)
                } else if (status === Image.Ready) {
                    console.log("Loaded button image:", source)
                }
            }
        }

        Text {
            id: buttonText
            visible: true
            color: root.textColor
            font.pixelSize: 40
            horizontalAlignment: Text.AlignHCenter
            font.styleName: "Bold"
        }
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
