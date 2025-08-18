import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    width: parent.width
    height: parent.height

    property int hours: 0
    property int minutes: 0
    property bool controllerReady: true
    property bool running: false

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
            root.hours = 0
            root.minutes = 0
            root.controllerReady = true
            root.running = false
            timerDisplay.text = "00:00:00"
            percentageText.text = "0%"
        }
        function onLoginResult(success, message) {
            console.log("QML: Login result:", success, message)
            root.controllerReady = success
        }
        function onLowEngagement(isLow) {
            console.log("QML: Low engagement:", isLow)
        }
        function onElapsedTimeChanged() {
            root.running = iotManager.elapsedTime > 0 && iotManager.targetTime > 0
        }
    }

    // Wheels for hours and minutes
    Row {
        id: wheelRow
        anchors.left: parent.left
        anchors.leftMargin: 20
        anchors.verticalCenter: parent.verticalCenter
        spacing: 20

        Column {
            spacing: 10
            width: 120
            anchors.verticalCenter: parent.verticalCenter

            Label {
                text: "Hours"
                font.pixelSize: 14
                font.bold: true
                horizontalAlignment: Text.AlignHCenter
                width: parent.width
            }

            ListView {
                id: hoursView
                width: parent.width
                height: 150
                model: 24
                snapMode: ListView.SnapToItem
                interactive: !root.running // Disable when running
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
                    readonly property bool isSelected: hoursView.currentIndex == index

                    Text {
                        anchors.centerIn: parent
                        text: index < 10 ? "0" + index : index
                        font.pixelSize: isSelected ? 28 : 18
                        font.bold: isSelected
                        color: isSelected ? "#a855f7" : "#777777"
                        opacity: isSelected ? 1.0 : 0.6
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }

                    MouseArea {
                        anchors.fill: parent
                        enabled: !root.running
                        onClicked: hoursView.currentIndex = index
                    }
                }
            }
        }

        Column {
            spacing: 10
            width: 120
            anchors.verticalCenter: parent.verticalCenter

            Label {
                text: "Minutes"
                font.pixelSize: 14
                font.bold: true
                horizontalAlignment: Text.AlignHCenter
                width: parent.width
            }

            ListView {
                id: minutesView
                width: parent.width
                height: 150
                model: 60
                snapMode: ListView.SnapToItem
                interactive: !root.running // Disable when running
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
                    readonly property bool isSelected: minutesView.currentIndex == index

                    Text {
                        anchors.centerIn: parent
                        text: index < 10 ? "0" + index : index
                        font.pixelSize: isSelected ? 28 : 18
                        font.bold: isSelected
                        color: isSelected ? "#a855f7" : "#777777"
                        opacity: isSelected ? 1.0 : 0.6
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }

                    MouseArea {
                        anchors.fill: parent
                        enabled: !root.running
                        onClicked: minutesView.currentIndex = index
                    }
                }
            }
        }
    }

    // Deprecated: Digital timer
    // Rectangle {
    //     id: timerDisplayContainer
    //     anchors.right: parent.right
    //     anchors.rightMargin: 20
    //     anchors.verticalCenter: parent.verticalCenter
    //     width: 200
    //     height: 100
    //     color: "#00000000"
    //     border.color: "#a855f7"
    //     border.width: 2
    //     radius: 5
    //     z: 1

    //     Text {
    //         id: timerDisplay
    //         anchors.centerIn: parent
    //         font.pixelSize: 40
    //         font.bold: true
    //         color: "#a855f7"
    //         text: {
    //             var h = displayHours < 10 ? "0" + displayHours : displayHours
    //             var m = displayMinutes < 10 ? "0" + displayMinutes : displayMinutes
    //             var s = displaySeconds < 10 ? "0" + displaySeconds : displaySeconds
    //             return (timeDiff >= 0 ? "" : "+") + h + ":" + m + ":" + s
    //         }
    //     }
    // }

    // Progress bar and percentage
    // Column {
    //     anchors.bottom: parent.bottom
    //     anchors.bottomMargin: 100
    //     anchors.horizontalCenter: parent.horizontalCenter
    //     spacing: 10
    //     Rectangle {
    //         width: 300
    //         height: 20
    //         color: "#e0e0e0"
    //         Rectangle {
    //             width: parent.width * (validPercentage / 100)
    //             height: parent.height
    //             color: "#a855f7"
    //         }
    //     }
    //     Text {
    //         id: percentageText
    //         anchors.horizontalCenter: parent.horizontalCenter
    //         text: validPercentage.toFixed(0) + "%"
    //         font.pixelSize: 20
    //         font.bold: true
    //         color: "#a855f7"
    //     }
    //     Connections {
    //         target: iotManager
    //         function onValidTimeChanged() {
    //             percentageText.text = validPercentage.toFixed(0) + "%"
    //         }
    //     }
    // }

    // Start and stop buttons
    Row {
        id: buttonRow
        anchors.horizontalCenter: wheelRow.horizontalCenter
        anchors.top: wheelRow.bottom
        anchors.topMargin: 20
        spacing: 20
        z: 2

        NabangButton {
            text: "공부 시작"
            border.color: root.running || targetTime <= 0 ? ColorStyle.greyDark1 : ColorStyle.greenDark
            border.width: 2
            textColor: root.running || targetTime <= 0 ? ColorStyle.greyDark1 : ColorStyle.greenDark
            width: 100
            height: 50
            radius: 10
            fontSize: 20
            enabled: !root.running && targetTime > 0
            onClicked: {
                console.log("QML Start pressed. hours=", root.hours, "minutes=", root.minutes, "targetTime=", root.targetTime, "controllerReady=", controllerReady)
                iotManager.targetTime = root.targetTime
                iotManager.startMainLoop()
                root.running = true
                root.controllerReady = false
            }
        }
        NabangButton {
            text: "공부 중단"
            border.color: root.running ? ColorStyle.pinkyRed : ColorStyle.greyDark1
            border.width: 2
            color: root.running ? ColorStyle.pinkyRed : "#FFFFFF"
            textColor: root.running ? "#FFFFFF" : ColorStyle.greyDark1
            width: 100
            height: 50
            radius: 10
            fontSize: 20
            enabled: true
            onClicked: {
                console.log("QML Stop pressed")
                iotManager.stop()
                root.hours = 0
                root.minutes = 0
                root.running = false
                root.controllerReady = true
                timerDisplay.text = "00:00:00"
                percentageText.text = "0%"
            }
        }
    }

    // Controller status
    Text {
        id: statusText
        visible: false
        anchors.top: parent.top
        anchors.topMargin: 20
        anchors.horizontalCenter: parent.horizontalCenter
        font.pixelSize: 16
        color: controllerReady ? "green" : "red"
        text: controllerReady ? "Controller Ready" : "Controller Initializing or Stopped"
    }
    Component.onCompleted: {
        console.log("ConcentrationTimerSet initialized, controllerReady:", controllerReady)
    }
}
