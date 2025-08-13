import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    property int hours: 0
    property int minutes: 0

    width: 400
    height: 300

    readonly property int delegateHeight: 40

    Row {
        anchors.centerIn: parent
        spacing: 20

        // Hours column (label + wheel)
        Column {
            spacing: 30  // Increased spacing so the label doesn't overlap
            width: 120
            anchors.verticalCenter: parent.verticalCenter

            Label {
                text: "Hours"
                font.pixelSize: 14
                font.bold: true
                horizontalAlignment: Text.AlignHCenter
                width: parent.width
                bottomPadding: 4 // extra breathing room below text
            }

            ListView {
                id: hoursView
                width: parent.width
                height: 150
                model: 24
                snapMode: ListView.SnapToItem
                interactive: true
                highlightFollowsCurrentItem: true
                highlightMoveDuration: 150
                preferredHighlightBegin: (height - delegateHeight) / 2
                currentIndex: root.hours
                onCurrentIndexChanged: root.hours = currentIndex

                highlight: Rectangle {
                    width: parent.width
                    height: root.delegateHeight
                    color: "transparent"
                }

                delegate: Item {
                    width: parent.width
                    height: root.delegateHeight
                    readonly property bool isSelected: hoursView.currentIndex === index

                    Text {
                        anchors.centerIn: parent
                        text: index < 10 ? "0" + index : index
                        font.pixelSize: isSelected ? 28 : 18
                        font.bold: isSelected
                        color: isSelected ? "#FE7709" : "#666666"
                        opacity: isSelected ? 1.0 : 0.6
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }

                    MouseArea {
                        anchors.fill: parent
                        onClicked: hoursView.currentIndex = index
                    }
                }
            }
        }

        // Minutes column (label + wheel)
        Column {
            spacing: 30
            width: 120
            anchors.verticalCenter: parent.verticalCenter

            Label {
                text: "Minutes"
                font.pixelSize: 14
                font.bold: true
                horizontalAlignment: Text.AlignHCenter
                width: parent.width
                bottomPadding: 4
            }

            ListView {
                id: minutesView
                width: parent.width
                height: 150
                model: 60
                snapMode: ListView.SnapToItem
                interactive: true
                highlightFollowsCurrentItem: true
                highlightMoveDuration: 150
                preferredHighlightBegin: (height - delegateHeight) / 2
                currentIndex: root.minutes
                onCurrentIndexChanged: root.minutes = currentIndex

                highlight: Rectangle {
                    width: parent.width
                    height: root.delegateHeight
                    color: "transparent"
                }

                delegate: Item {
                    width: parent.width
                    height: root.delegateHeight
                    readonly property bool isSelected: minutesView.currentIndex === index

                    Text {
                        anchors.centerIn: parent
                        text: index < 10 ? "0" + index : index
                        font.pixelSize: isSelected ? 28 : 18
                        font.bold: isSelected
                        color: isSelected ? "#FE7709" : "#666666"
                        opacity: isSelected ? 1.0 : 0.6
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }

                    MouseArea {
                        anchors.fill: parent
                        onClicked: minutesView.currentIndex = index
                    }
                }
            }
        }
    }

    // Start and stop buttons
    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 12
        spacing: 10

        Button {
            text: "Start"
            onClicked: {
                console.log("QML Start pressed. hours=", root.hours, "minutes=", root.minutes)
                controller.start(root.hours, root.minutes)
            }
        }
        Button {
            text: "Stop"
            onClicked: controller.stop()
        }
    }
}
