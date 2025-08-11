import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    property int hours: 0
    property int minutes: 0

    width: 400
    height: 300

    Row {
        anchors.centerIn: parent
        spacing: 20

        // Hours wheel
        ListView {
            id: hoursView
            width: 120
            height: 150
            snapMode: ListView.SnapToItem
            interactive: true
            model: 24
            delegate: Text {
                width: parent.width
                height: 40
                text: index < 10 ? "0" + index : index
                font.pixelSize: 20
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            onCurrentIndexChanged: root.hours = currentIndex
            currentIndex: root.hours
        }

        // Minutes wheel
        ListView {
            id: minutesView
            width: 120
            height: 150
            snapMode: ListView.SnapToItem
            interactive: true
            model: 60
            delegate: Text {
                width: parent.width
                height: 40
                text: index < 10 ? "0" + index : index
                font.pixelSize: 20
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            onCurrentIndexChanged: root.minutes = currentIndex
            currentIndex: root.minutes
        }
    }

    // Start and stop buttons
    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        spacing: 10
        Button {
            text: "Start"
            onClicked: controller.start(root.hours, root.minutes)
        }
        Button {
            text: "Stop"
            onClicked: controller.stop()
        }
    }
}
