import QtQuick 2.15
import QtQuick.Templates 2.15
import QtQuickUltralite.Extras 1.9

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
