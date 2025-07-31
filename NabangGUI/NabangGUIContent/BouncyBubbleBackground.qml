import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    Image {
        id: background
        anchors.fill: parent
        source: "images/배경.png"
        fillMode: Image.PreserveAspectFit
        z: 0
        onStatusChanged: {
            if (status === Image.Error) {
                console.log("Error loading background image:", source)
            } else if (status === Image.Ready) {
                console.log("Loaded background image:", source)
            }
        }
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
}
