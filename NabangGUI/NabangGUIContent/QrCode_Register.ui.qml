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

            Text {
                id: text1
                x: 154
                y: 32
                color: "#ffffff"
                text: qsTr("사이트에서 회원가입을 해주세요.")
                font.pixelSize: 48
                horizontalAlignment: Text.AlignHCenter
                font.bold: true
            }

            Text {
                id: text2
                x: 228
                y: 102
                color: "#ffffff"
                text: qsTr("https://nabang.vercel.app/")
                font.pixelSize: 48
                horizontalAlignment: Text.AlignHCenter
                font.bold: false
            }

            Rectangle {
                id: login_button
                x: 284
                y: 495
                width: 456
                height: 72
                color: "#ffffff"
                radius: 90
                z: 1
            }
        }
    }

    Label {
        id: login_label
        x: 365
        y: 504
        color: "#fe7709"
        text: qsTr("로그인하러 가기")
        font.pixelSize: 40
        verticalAlignment: Text.AlignVCenter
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

    Image {
        id: qrCode
        x: 372
        y: 185
        width: 280
        height: 280
        source: "images/qr-code.png"
        fillMode: Image.PreserveAspectFit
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
