import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    Rectangle {
        id: rectangle
        x: 44
        y: 403
        width: 115
        height: 115
        color: "#ffffff"
        radius: 180
    }

    Rectangle {
        id: rectangle4
        anchors.horizontalCenter: parent.horizontalCenter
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
    }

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
        anchors.horizontalCenter: parent.horizontalCenter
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
            anchors.horizontalCenter: parent.horizontalCenter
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
            anchors.horizontalCenter: parent.horizontalCenter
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

    Rectangle {
        id: rectangle7
        anchors.horizontalCenter: parent.horizontalCenter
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
        anchors.horizontalCenter: parent.horizontalCenter
        y: 465
        color: "#ffffff"
        text: qsTr("로그인")
        font.pixelSize: 40
        horizontalAlignment: Text.AlignHCenter
    }

    Image {
        id: back
        x: 75
        y: 434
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
