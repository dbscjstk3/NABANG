import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    signal loginButtonClicked
    signal registerButtonClicked
    signal guestButtonClicked
    property bool clicksEnabled: false

    Text {
        id: header_text1
        anchors.horizontalCenter: parent.horizontalCenter
        y: 38
        color: "#ffffff"
        text: qsTr("로그인을 통해")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }

    Text {
        id: header_text2
        anchors.horizontalCenter: parent.horizontalCenter
        y: 108
        color: "#ffffff"
        text: qsTr("나만의 공부방을 기록해보세요.")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }

    NabangButton {
        id: button_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 203
        width: 456
        height: 72
        text: qsTr("로그인")
        enabled: root.clicksEnabled
        onClicked: loginButtonClicked()
    }

    NabangButton {
        id: button_register
        anchors.horizontalCenter: parent.horizontalCenter
        y: 318
        width: 456
        height: 72
        text: qsTr("회원가입")
        enabled: root.clicksEnabled
        onClicked: registerButtonClicked()
    }

    NabangButton {
        id: button_guest
        anchors.horizontalCenter: parent.horizontalCenter
        y: 462
        width: 456
        height: 72
        text: qsTr("게스트 모드 접속")
        backgroundColor: "#f8f098"
        enabled: root.clicksEnabled
        onClicked: guestButtonClicked()
    }
}
