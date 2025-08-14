import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root

    width: parent.width
    height: parent.height
    
    property int hours: 0
    property int minutes: 0
    property bool controllerReady: false

    readonly property int delegateHeight: 40
    readonly property real targetTime: hours * 3600 + minutes * 60
    readonly property real timeDiff: targetTime - iotManager.elapsedTime
    readonly property int displayHours: Math.floor(Math.abs(timeDiff) / 3600)
    readonly property int displayMinutes: Math.floor((Math.abs(timeDiff) % 3600) / 60)
    readonly property int displaySeconds: Math.floor(Math.abs(timeDiff) % 60)
    readonly property real validPercentage: targetTime > 0 ? (iotManager.validTime / targetTime) * 100 : 0
    
    // Connections for controller state
    Connections {
        target: iotManager
        function onStopped() {
            console.log("QML: IoTController stopped and recreated")
            controllerReady = true
        }
        function onLoginResult(success, message) {
            console.log("QML: Login result:", success, message)
            controllerReady = success
        }
    }

    Row {
        anchors.left: parent.left
	anchors.leftMargin: 20
	anchors.verticalCenter: parent.verticalCenter
        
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
    
    // Digital timer
    Rectangle {
        id: timerDisplayContainer
        anchors.right: parent.right
        anchors.rightMargin: 20
        anchors.verticalCenter: parent.verticalCenter
        width: 150
        height: 50
        color: "#f0f0f0"
        border.color: "#FE7709"
        border.width: 2
        radius: 5

        Text {
            id: timerDisplay
            anchors.centerIn: parent
            font.pixelSize: 40
            font.bold: true
            color: "#FE7709"
            text: {
                var h = displayHours < 10 ? "0" + displayHours : displayHours
                var m = displayMinutes < 10 ? "0" + displayMinutes : displayMinutes
                var s = displaySeconds < 10 ? "0" + displaySeconds : displaySeconds
                return (timeDiff >= 0 ? "" : "+") + h + ":" + m + ":" + s
            }
        }
    }
    
    // Progress bar and percentage
    Column {
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 50
        anchors.horizontalCenter: parent.horizontalCenter
        spacing: 10
        Rectangle {
            width: 300
            height: 20
            color: "#e0e0e0"
            Rectangle {
                width: parent.width * (validPercentage / 100)
                height: parent.height
                color: "#FE7709"
            }
        }
        Text {
            id: percentageText
            anchors.horizontalCenter: parent.horizontalCenter
            text: validPercentage.toFixed(0) + "%"
            font.pixelSize: 20
            font.bold: true
            color: "#FE7709"
        }
        Connections {
            target: iotManager
            function onValidTimeChanged() {
                percentageText.text = validPercentage.toFixed(0) + "%"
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
            text: "공부 시작"
            enabled: controllerReady && targetTime > 0
            onClicked: {
                console.log("QML Start pressed. hours=", root.hours, "minutes=", root.minutes, "targetTime=", root.targetTime)
                iotManager.targetTime = root.targetTime
                iotManager.startMainLoop()
                controllerReady = false
            }
        }
        Button {
            text: "공부 중단"
            onClicked: iotManager.stop()
            root.hours = 0
            root.minutes = 0
        }
    }
    
    // Controller status
    Text {
        id: statusText
        anchors.top: parent.top
        anchors.topMargin: 20
        anchors.horizontalCenter: parent.horizontalCenter
        font.pixelSize: 16
        color: controllerReady ? "green" : "red"
        text: controllerReady ? "Controller Ready" : "Controller Initializing or Stopped"
    }
}
}
