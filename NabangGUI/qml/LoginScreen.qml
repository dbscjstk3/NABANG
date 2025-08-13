import QtQuick
import QtQuick.Controls

Item {
    id: root
    width: Constants.width
    height: Constants.height

    signal loginRegisterButtonClicked
    signal loginTrialButtonClicked
    signal pwFindButtonClicked
    signal lowEngagement(var sensorValue)

    property bool showError: false

    Rectangle {
            id: lowEngagementOverlay
            anchors.fill: parent
            visible: false
            gradient: Gradient {
                GradientStop { position: 0.0; color: "transparent" }
                GradientStop { position: 1.0; color: "#ff0000" }
            }
            opacity: 0.3
            z: 1000

            Timer {
                id: overlayTimer
                interval: 3000 // Show for 3 seconds
                repeat: false
                onTriggered: lowEngagementOverlay.visible = false
            }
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
            id: text3
            x: 50
            y: 186
            text: qsTr("비밀번호")
            font.pixelSize: 32
            font.bold: true
        }

        TextField {
            id: textField2
            anchors.horizontalCenter: parent.horizontalCenter
            y: 243
            width: 519
            height: 68
            font.pixelSize: 32
            anchors.horizontalCenterOffset: 1
            placeholderText: qsTr("비밀번호를 입력하세요.")
        }
    }

    NabangRoundButton {
        id: button_back
        x: 55
        y: 423
        iconSource: "qrc:/images/back.png"
        enabled: true
        onClicked: loginRegisterButtonClicked()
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
    }

    Text {
        id: errorMessage
        text: "비밀번호를 다시 입력하세요."
        color: "red"
        font.pixelSize: 40
        visible: root.showError
        opacity: root.showError ? 1 : 0
        horizontalAlignment: Text.AlignHCenter
        anchors.horizontalCenter: parent.horizontalCenter

        // Shake animation
        SequentialAnimation on x {
            loops: 1
            running: root.showError
            NumberAnimation { to: x + 10; duration: 50 }
            NumberAnimation { to: x - 10; duration: 50 }
            NumberAnimation { to: x + 10; duration: 50 }
            NumberAnimation { to: x - 10; duration: 50 }
            NumberAnimation { to: 0; duration: 50 }
        }
        y: 120
    }

    Connections {
        target: iotManager
        function onLoginResult(success, message){
            if (success) {
                console.log("Login OK:", message)
                StackView.push("qrc:/AppMainScreen.qml")
            } else {
                root.showError = true
                errorMessage.text = message
                hideErrorTimer.start()
            }
        }
        function onLowEngagement(sensorValue){
            lowEngagementOverlay.visible = true
            overlayTimer.start()
            root.lowEngagement()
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
        y: 391
        width: 519
        height: 72
        color: "#bd7132"
        text: qsTr("로그인")
        anchors.horizontalCenterOffset: 1
        textColor: "#ffffff"
        enabled: true
        onClicked: iotManager.tryLogin(textField2.text)
    }

    NabangRoundButton {
        id: button_pw
        anchors.horizontalCenter: parent.horizontalCenter
        y: 46
        iconSource: "qrc:/images/password.png"
        anchors.horizontalCenterOffset: 417
        enabled: true
        onClicked: pwFindButtonClicked()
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
    }

}
