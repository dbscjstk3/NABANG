import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    signal loginRegisterButtonClicked
    signal loginTrialButtonClicked
    signal qrCodePWButtonClicked

    Rectangle {
        id: rectangle
        x: 57
        y: 428
        width: 89
        height: 89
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
            font.bold: true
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
            font.bold: true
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

    Image {
        id: back
        x: 75
        y: 446
        width: 53
        height: 53
        source: "images/back.png"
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
        font.bold: true
    }

    NabangButton {
        id: button_qrcodepw
        x: 884
        y: 51
        width: 89
        height: 89
        color: "#ffffff"
        radius: 180
        enabled: true
        onClicked: qrCodePWButtonClicked()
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
        id: text6
        x: 853
        y: 146
        color: "#ffffff"
        text: qsTr("비밀번호 찾기")
        font.pixelSize: 24
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }

    NabangButton {
        id: button_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 458
        width: 519
        height: 72
        color: "#bd7132"
        text: qsTr("로그인")
        enabled: true
        onClicked: loginTrialButtonClicked()
    }

    NabangRoundButton {
        id: round_button_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 458
        width: 519
        height: 72
        color: "#bd7132"
        text: qsTr("로그인")
        enabled: true
        onClicked: loginTrialButtonClicked()
    }
}
