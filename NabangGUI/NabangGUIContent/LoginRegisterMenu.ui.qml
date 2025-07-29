import QtQuick
import QtQuick.Controls

Item {
    id: root
    width: 1024
    height: 600

    Item {
        id: root1
        width: 1024
        height: 600
        Image {
            id: image
            x: 0
            y: 0
            width: parent.width
            height: parent.height
            source: "images/배경.png"
            fillMode: Image.PreserveAspectFit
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

    Rectangle {
        id: rectangle
        x: 284
        y: 203
        width: 456
        height: 72
        color: "#ffffff"
        radius: 90
    }

    Text {
        id: text3
        x: 452
        y: 212
        color: "#fe7709"
        text: qsTr("로그인")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
    }

    Rectangle {
        id: rectangle4
        x: 284
        y: 318
        width: 456
        height: 72
        color: "#ffffff"
        radius: 90
    }

    Text {
        id: text4
        x: 432
        y: 327
        color: "#fe7709"
        text: qsTr("회원가입")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
    }

    Rectangle {
        id: rectangle5
        x: 284
        y: 462
        width: 456
        height: 72
        color: "#f8f098"
        radius: 10
    }

    Text {
        id: text5
        x: 358
        y: 471
        color: "#fe7709"
        text: qsTr("게스트 모드 접속")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
    }

    Text {
        id: text6
        x: 359
        y: 38
        color: "#ffffff"
        text: qsTr("로그인을 통해")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }

    Text {
        id: text7
        x: 144
        y: 108
        color: "#ffffff"
        text: qsTr("나만의 공부 시간을 기록해보세요.")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }
}
