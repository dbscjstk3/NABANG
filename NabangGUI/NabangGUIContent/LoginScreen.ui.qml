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

            Rectangle {
                id: rectangle
                x: 32
                y: 434
                width: 115
                height: 115
                color: "#ffffff"
                radius: 180
            }

            Rectangle {
                id: rectangle4
                x: 193
                y: 51
                width: 638
                height: 498
                color: "#ffffff"

                Text {
                    id: text1
                    x: 49
                    y: 48
                    text: qsTr("이메일")
                    font.pixelSize: 32
                }

                TextField {
                    id: textField
                    x: 60
                    y: 105
                    width: 519
                    height: 68
                    font.pixelSize: 32
                    placeholderText: qsTr("이메일을 입력하세요.")
                }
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

    Item {
        id: root2
        width: 1024
        height: 600
        Image {
            id: image1
            x: 0
            y: 0
            width: parent.width
            height: parent.height
            source: "images/배경.png"
            fillMode: Image.PreserveAspectFit
            Rectangle {
                id: rectangle5
                x: 58
                y: 429
                width: 89
                height: 89
                color: "#ffffff"
                radius: 180
            }

            Rectangle {
                id: rectangle6
                x: 193
                y: 24
                width: 638
                height: 553
                color: "#ffffff"
                Text {
                    id: text2
                    x: 49
                    y: 89
                    text: qsTr("이메일")
                    font.pixelSize: 32
                }

                TextField {
                    id: textField1
                    x: 60
                    y: 146
                    width: 519
                    height: 68
                    font.pixelSize: 32
                    placeholderText: qsTr("이메일을 입력하세요.")
                }

                Text {
                    id: text3
                    x: 49
                    y: 255
                    text: qsTr("비밀번호")
                    font.pixelSize: 32
                }

                TextField {
                    id: textField2
                    x: 60
                    y: 312
                    width: 519
                    height: 68
                    font.pixelSize: 32
                    placeholderText: qsTr("비밀번호를 입력하세요.")
                }
            }

            Rectangle {
                id: rectangle8
                x: 884
                y: 51
                width: 89
                height: 89
                color: "#ffffff"
                radius: 180
            }
        }
    }

    Rectangle {
        id: rectangle7
        x: 253
        y: 458
        width: 519
        height: 68
        color: "#bd7132"
        radius: 10
        border.color: "#000000"
        border.width: 0
    }

    Text {
        id: text4
        x: 452
        y: 465
        color: "#ffffff"
        text: qsTr("로그인")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
    }

    Image {
        id: back
        x: 75
        y: 447
        width: 53
        height: 53
        source: "images/back.png"
        fillMode: Image.PreserveAspectFit
    }

    Image {
        id: password
        x: 907
        y: 73
        width: 45
        height: 45
        source: "images/password.png"
        fillMode: Image.PreserveAspectFit
    }

    Text {
        id: text5
        x: 55
        y: 523
        color: "#ffffff"
        text: qsTr("뒤로가기")
        font.pixelSize: 24
        horizontalAlignment: Text.AlignHCenter
        font.bold: false
    }

    Text {
        id: text6
        x: 853
        y: 149
        color: "#ffffff"
        text: qsTr("비밀번호 찾기")
        font.pixelSize: 24
        horizontalAlignment: Text.AlignHCenter
        font.bold: false
    }
}
