import QtQuick
import QtQuick.Templates
import QtQuickUltralite.Extras

Button {
    id: root
    width: 90
    height: 90

    contentItem: Item {
        Rectangle {
            width: 90
            height: 90
            color: "#ffffff"
            radius: 180
        }

        ColorizedImage {
            source: root.icon.source
            anchors.centerIn: parent
            width: 45
            height: 45
        }
    }
}
