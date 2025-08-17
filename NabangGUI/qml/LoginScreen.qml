import QtQuick
import QtQuick.Controls

Item {
    id: root
    width: Constants.width
    height: Constants.height

    signal loginRegisterButtonClicked
    signal loginTrialButtonClicked
    signal pwFindButtonClicked

    property bool showError: false

    Rectangle {
        id: rectangle4
        anchors.horizontalCenter: parent.horizontalCenter
        y: 51
        width: 638
        height: 498
        color: "#ffffff"
        z: 1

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
        z: 1

        Text {
            id: text3
            x: 50
            y: 70
            text: qsTr("비밀번호")
            font.pixelSize: 32
            font.bold: true
        }

        TextField {
            id: textField2
            anchors.horizontalCenter: parent.horizontalCenter
            y: 140
            width: 519
            height: 68
            font.pixelSize: 32
            anchors.horizontalCenterOffset: 1
            placeholderText: qsTr("비밀번호를 입력하세요.")
            echoMode: TextInput.Password
            focus: true

            Keys.onReturnPressed: {
                button_login.clicked()
            }

            onActiveFocusChanged: {
                if (activeFocus) {
                    Qt.inputMethod.show();
                }
            }
        }
    }

    NabangRoundButton {
        id: button_back
        x: 55
        y: 423
        iconSource: "qrc:/images/back.png"
        enabled: true
        onClicked: loginRegisterButtonClicked()
        z: 2
    }

    Text {
        id: text_back
        x: 55
        y: 523
        color: "#ffffff"
        text: qsTr("뒤로가기")
        font.pixelSize: 24
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
        z: 2
    }

    Text {
        id: errorMessage
        text: "비밀번호를 다시 입력하세요?."
        color: "red"
        font.pixelSize: 40
        visible: root.showError
        opacity: root.showError ? 1 : 0
        anchors.horizontalCenter: parent.horizontalCenter
        y: 400
        z: 3

        // Shake animation
        SequentialAnimation {
            id: shakeAnimation
            running: root.showError
            loops: 1
            PropertyAnimation { target: errorMessage; property: "y"; to: errorMessage.y + 20; duration: 50 }
            PropertyAnimation { target: errorMessage; property: "y"; to: errorMessage.y - 40; duration: 50 }
            PropertyAnimation { target: errorMessage; property: "y"; to: errorMessage.y + 40; duration: 50 }
            PropertyAnimation { target: errorMessage; property: "y"; to: errorMessage.y - 20; duration: 50 }
            PropertyAnimation { target: errorMessage; property: "y"; to: errorMessage.y; duration: 50 }
        }

        Behavior on opacity {
            NumberAnimation { duration: 200 }
        }
    }

    Connections {
        target: iotManager
        function onLoginResult(success, message){
            if (success) {
                console.log("Login OK:", message)
        screenLoader.source = "qrc:/qml/AppMainScreen.qml"
            } else {
                root.showError = true
                errorMessage.text = message
                hideErrorTimer.start()
            }
        }
    }

    Timer {
        id: hideErrorTimer
        interval: 1500
        repeat: false
        onTriggered: root.showError = false
    }

    NabangButton {
        id: button_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 270
        width: 519
        height: 72
        color: "#bd7132"
        text: qsTr("로그인")
        anchors.horizontalCenterOffset: 1
        textColor: "#ffffff"
        enabled: true
        onClicked: iotManager.tryLogin(textField2.text)
        z: 2
    }

    NabangRoundButton {
        id: button_pw
        anchors.horizontalCenter: parent.horizontalCenter
        y: 46
        iconSource: "qrc:/images/password.png"
        anchors.horizontalCenterOffset: 417
        enabled: true
        onClicked: pwFindButtonClicked()
        z: 2
    }

    Text {
        id: text_pw
        x: 853
        y: 146
        color: "#ffffff"
        text: qsTr("비밀번호 찾기")
        font.pixelSize: 24
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
        z: 2
    }

}
