import QtQuick 2.15
import QtQuick.Controls
import QtQuick.Timeline
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    property bool clicksEnabled: false

    Label {
        id: label
        anchors.horizontalCenter: parent.horizontalCenter
        y: 300
        color: "#f8f098"
        text: qsTr("나방")
        font.pixelSize: 80
        horizontalAlignment: Text.AlignHCenter
        font.styleName: "Bold"
        z: 2
    }

    Label {
        id: label1
        anchors.horizontalCenter: parent.horizontalCenter
        y: 482
        color: "#ffffff"
        text: qsTr("나만의 공부방")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
        font.styleName: "Bold"
        z: 2
    }

    Image {
        id: logo_white_circle
        x: 370
        y: 60
        source: "images/logo_white_circle.png"
        fillMode: Image.PreserveAspectFit
        z: 3
    }

    Image {
        id: nabangLogo
        x: 416
        y: 86
        width: 233
        height: 233
        source: "images/nabang-logo.png"
        scale: 0.9
        fillMode: Image.PreserveAspectFit
        z: 3
    }

    MouseArea {
        id: clickArea
        anchors.fill: parent
        enabled: true
        propagateComposedEvents: true
        onClicked: {
            screenLoader.source = "LoginRegisterMenu.qml"
        }
    }

    Timeline {
        id: initial_screen
        startFrame: 0
        endFrame: 4500
        enabled: true

        animations: [
            TimelineAnimation {
                id: initial_logo_pop
                running: true
                loops: 1
                duration: 2500
                from: 0
                to: 2500
            },
            TimelineAnimation {
                id: timelineAnimation
                running: false
                loops: 1
                duration: 4500
                from: 0
                to: 4500
            }
        ]

        KeyframeGroup {
            target: nabangLogo
            property: "scale"
            Keyframe { frame: 0; value: 0.5 }
            Keyframe { frame: 120; value: 1.2 }
            Keyframe { frame: 200; value: 0.8 }
            Keyframe { frame: 260; value: 1.1 }
            Keyframe { frame: 320; value: 1 }
        }

        KeyframeGroup {
            target: nabangLogo
            property: "rotation"
            Keyframe { frame: 0; value: 0 }
            Keyframe { frame: 121; value: -10 }
            Keyframe { frame: 260; value: 5 }
            Keyframe { frame: 320; value: 0 }
        }

        KeyframeGroup {
            target: label
            property: "opacity"
            Keyframe { frame: 0; value: 0 }
            Keyframe { frame: 500; value: 0; easing.bezierCurve: [0.25, 0.46, 0.45, 0.94, 1, 1] }
            Keyframe { frame: 1000; value: 1 }
        }

        KeyframeGroup {
            target: label
            property: "y"
            Keyframe { frame: 0; value: 320 }
            Keyframe { frame: 500; value: 320; easing.bezierCurve: [0.215, 0.61, 0.355, 1, 1, 1] }
            Keyframe { frame: 1000; value: 369 }
        }

        KeyframeGroup {
            target: label1
            property: "opacity"
            Keyframe { frame: 0; value: 0 }
            Keyframe { frame: 1500; value: 0 }
            Keyframe { frame: 2000; value: 1 }
        }

        KeyframeGroup {
            target: label1
            property: "y"
            Keyframe { frame: 0; value: 446 }
            Keyframe { frame: 1500; value: 446 }
            Keyframe { frame: 2000; value: 478 }
        }
    }
}
