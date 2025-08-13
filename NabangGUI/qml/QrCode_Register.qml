import QtQuick
import QtQuick.Controls

Item {
    id: root
    width: Constants.width
    height: Constants.height

    signal loginButtonClicked

    Text {
        id: text1
        anchors.horizontalCenter: parent.horizontalCenter
        y: 32
        color: "#ffffff"
        text: qsTr("사이트에서 회원가입을 진행하세요.")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }

    Text {
        id: text2
        anchors.horizontalCenter: parent.horizontalCenter
        y: 102
        color: "#ffffff"
        text: qsTr("https://i13a101.p.ssafy.io/")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: false
    }

    Image {
        id: qrCode
        anchors.horizontalCenter: parent.horizontalCenter
        y: 185
        width: 280
        height: 280
        source: "qrc:/images/qr-code.png"
        fillMode: Image.PreserveAspectFit
    }

    NabangButton {
        id: button_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 492
        width: 456
        height: 72
        text: qsTr("로그인하러 가기")
        anchors.horizontalCenterOffset: 6
        enabled: true
        onClicked: loginButtonClicked()
    }
}
