import QtQuick
import QtQuick.Templates
import QtQuickUltralite.Extras

Button {
    id: root
    width: 90
    height: 90

    property color buttonColor: "#ffffff"
    property color iconColor: "#fe7709"
    property url iconSource: ""

    contentItem: Item {
        Rectangle {
            width: root.width
            height: root.height
            color: root.buttonColor
            radius: 180
        }

        ColorizedImage {
            source: root.iconSource
            color: root.iconColor
            anchors.centerIn: parent
            width: root.width / 2
            height: root.height / 2
        }
    }
}
