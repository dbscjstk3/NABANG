import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Item {
    id: root
    width: Constants.width
    height: Constants.height

    ConcentrationTimerSet {
        id: picker
        anchors.left: parent.left
        x: 20
    }

    // Display label: countdown or overflow (+ss)
    Text {
        id: timerLabel
        anchors.right: parent.right
        anchors.rightMargin: 100
        anchors.verticalCenter: parent.verticalCenter
        z: 1
        font.pixelSize: 48
        color: "#a855f7"
        text: {
            var target = iotManager.targetTime
            var elapsed = iotManager.elapsedTime
            var remaining = Math.max(0, target - elapsed)
            var sign = elapsed > target ? "+" : ""
            var t = elapsed > target ? (elapsed - target) : remaining
            var hh = Math.floor(t / 3600)
            var mm = Math.floor((t % 3600) / 60)
            var ss = Math.floor(t % 60)
            var hhS = hh < 10 ? "0" + hh : "" + hh
            var mmS = mm < 10 ? "0" + mm : "" + mm
            var ssS = ss < 10 ? "0" + ss : "" + ss
            return sign + hhS + ":" + mmS + ":" + ssS
        }
    }

    // Progress bar at bottom showing valid_time / target_time
    Rectangle {
        id: barBg
        anchors.left: parent.left
        anchors.right: parent.right
        height: 40
        anchors.bottom: parent.bottom
        visible: iotManager.elapsedTime > 0 && iotManager.targetTime > 0
        color: "#e0e0e0"

        Rectangle {
            id: barFill
            height: parent.height
            width: {
                var target = iotManager.targetTime
                if (target <= 0) return 0
                var percent = Math.min(1.0, iotManager.validTime / target)
                return parent.width * percent
            }
            color: "#a855f7"
        }

        Text {
            id: percentageText
            anchors.centerIn: parent
            text: {
                var target = iotManager.targetTime
                if (target <= 0) return "0%"
                var percent = Math.min(100.0, (iotManager.validTime / target) * 100)
                return percent.toFixed(1) + "%"
            }
            font.pixelSize: 32
            font.bold: true
            color: "white"
        }
    }

    // Alert overlay: red gradient + text (shows briefly when lowEngagement)
    Rectangle {
        id: alertOverlay
        anchors.fill: parent
        visible: false
        z: 100
        opacity: 0.0
        gradient: Gradient {
            GradientStop { position: 0.0; color: "transparent" }
            GradientStop { position: 1.0; color: "#ff0000" }
        }
        Text {
            anchors.centerIn: parent
            text: "집중하세요!"
            font.pixelSize: 48
            color: "white"
            visible: alertOverlay.opacity > 0.1
        }
        Behavior on opacity {
            NumberAnimation {
                duration: 300
            }
        }

        Timer {
            id: alertTimer
            interval: 3000
            running: alertOverlay.visible
            onTriggered: {
                alertOverlay.opacity = 0.0
                alertOverlay.visible = false
            }
        }
    }

    // Congratulations overlay
    Rectangle {
        id: congrats
        anchors.fill: parent
        color: "transparent"
        visible: false
        z: 200

        Text {
            id: congratsText
            anchors.centerIn: parent
            text: "Congratulations!"
            font.pixelSize: 64
            color: "#FE7709"
            scale: 0
        }
        SequentialAnimation on visible {
            PropertyAction {
                target: congratsText
                property: "scale"
                value: 0
            }
            NumberAnimation {
                target: congratsText
                property: "scale"
                to: 1.3
                duration: 400
            }
            NumberAnimation {
                target: congratsText
                property: "scale"
                to: 1.0
                duration: 200
            }
            PauseAnimation {
                duration: 1500
            }
            ScriptAction {
                script: congrats.visible = false
            }
        }
    }

    // React to iotManager signals
    Connections {
        target: iotManager
        function onLowEngagement(isLow) {
            if (isLow) {
                alertOverlay.visible = true
                alertOverlay.opacity = 0.8
            }
        }
        function onStopped() {
            if (iotManager.validTime >= iotManager.targetTime * 0.9) {
                congrats.visible = true
            }
            picker.hours = 0
            picker.minutes = 0
            picker.controllerReady = true
        }
        function onElapsedTimeChanged() {
            console.log("Elapsed Time updated:", iotManager.elapsedTime)
        }
        function onValidTimeChanged() {
            console.log("Valid Time updated:", iotManager.validTime)
        }
    }
}
