import QtQuick
import QtQuick.Controls
import NabangGUI
import QtQuick.Timeline 1.0
import QtQuick.Studio.DesignEffects
import QtQuick.Studio.Components

Rectangle {
    id: rectangle
    width: Constants.width
    height: Constants.height
    color: "#ffffff"

    Image {
        id: image
        x: 0
        y: 0
        width: parent.width
        height: parent.height
        source: "images/배경.png"
        fillMode: Image.PreserveAspectFit
    }

    Rectangle {
        id: rectangle1
        x: 118
        y: 318
        width: 129
        height: 129
        color: "#3affe495"
        radius: 180
        z: 1
    }

    Rectangle {
        id: rectangle2
        x: 794
        y: 168
        width: 84
        height: 84
        color: "#46ffe495"
        radius: 180
        z: 1
    }

    Rectangle {
        id: rectangle3
        x: 895
        y: 260
        width: 36
        height: 36
        color: "#3fffe495"
        radius: 180
        z: 1
    }

    Label {
        id: label
        x: 432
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
        x: 358
        y: 482
        color: "#ffffff"
        text: qsTr("나만의 공부 방법")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
        font.styleName: "Bold"
        z: 2
    }

    ParallelAnimation {
        id: rectangleAnimation
        running: true
        SequentialAnimation {
            id: rectangle1Animation
            loops: Animation.Infinite
            NumberAnimation {
                target: rectangle1
                property: "y"
                from: 318
                to: 298
                duration: 750
                easing.type: Easing.InOutQuad
            }
            NumberAnimation {
                target: rectangle1
                property: "y"
                from: 298
                to: 318
                duration: 750
                easing.type: Easing.OutQuad
            }
        }
        SequentialAnimation {
            id: rectangle2Animation
            loops: Animation.Infinite
            NumberAnimation {
                target: rectangle2
                property: "y"
                from: 168
                to: 175
                duration: 500
                easing.type: Easing.InOutQuad
            }
            NumberAnimation {
                target: rectangle2
                property: "y"
                from: 175
                to: 168
                duration: 500
                easing.type: Easing.OutQuad
            }
        }
        SequentialAnimation {
            id: rectangle3Animation
            loops: Animation.Infinite
            NumberAnimation {
                target: rectangle3
                property: "y"
                from: 260
                to: 270
                duration: 500
                easing.type: Easing.InOutQuad
            }
            NumberAnimation {
                target: rectangle3
                property: "y"
                from: 270
                to: 260
                duration: 500
                easing.type: Easing.OutQuad
            }
        }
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
            Keyframe {
                frame: 0
                value: 0.5
            }
            Keyframe {
                frame: 120
                value: 1.2
            }
            Keyframe {
                frame: 200
                value: 0.8
            }
            Keyframe {
                frame: 260
                value: 1.1
            }
            Keyframe {
                frame: 320
                value: 1
            }
        }

        KeyframeGroup {
            target: nabangLogo
            property: "rotation"
            Keyframe {
                frame: 0
                value: 0
            }
            Keyframe {
                frame: 121
                value: -10
            }
            Keyframe {
                frame: 260
                value: 5
            }
            Keyframe {
                frame: 320
                value: 0
            }
        }

        KeyframeGroup {
            target: label
            property: "opacity"
            Keyframe {
                frame: 0
                value: 0
            }
            Keyframe {
                frame: 500
                value: 0
                easing.bezierCurve: [0.25, 0.46, 0.45, 0.94, 1, 1]
            }
            Keyframe {
                frame: 1000
                value: 1
            }
        }

        KeyframeGroup {
            target: label
            property: "y"
            Keyframe {
                frame: 0
                value: 320
            }
            Keyframe {
                frame: 500
                value: 320
                easing.bezierCurve: [0.215, 0.61, 0.355, 1, 1, 1]
            }
            Keyframe {
                frame: 1000
                value: 369
            }
        }

        KeyframeGroup {
            target: label1
            property: "opacity"
            Keyframe {
                frame: 0
                value: 0
            }
            Keyframe {
                frame: 1500
                value: 0
            }
            Keyframe {
                frame: 2000
                value: 1
            }
        }

        KeyframeGroup {
            target: label1
            property: "y"
            Keyframe {
                frame: 0
                value: 446
            }
            Keyframe {
                frame: 1500
                value: 446
            }
            Keyframe {
                frame: 2000
                value: 478
            }
        }
    }

    states: [
        State {
            name: "clicked"
            PropertyChanges {
                target: initial_logo_pop
                running: false
            }
            PropertyChanges {
                target: initial_screen
                enabled: false
            }
        }
    ]
}
