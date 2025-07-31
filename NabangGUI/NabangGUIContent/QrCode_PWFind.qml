import QtQuick
import QtQuick.Controls
import NabangGUI

Item {
    id: root
    width: Constants.width
    height: Constants.height

    Text {
        id: text1
        anchors.horizontalCenter: parent.horizontalCenter
        y: 32
        color: "#ffffff"
        text: qsTr("사이트에서 비밀번호를 찾으세요.")
        font.pixelSize: 48
        horizontalAlignment: Text.AlignHCenter
        font.bold: true
    }

    Text {
        id: text2
        anchors.horizontalCenter: parent.horizontalCenter
        y: 102
        color: "#ffffff"
        text: qsTr("https://nabang.vercel.app/")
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
        source: "images/qr-code.png"
        fillMode: Image.PreserveAspectFit
    }

    Rectangle {
        id: rect_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 495
        width: 456
        height: 72
        color: "#ffffff"
        radius: 90
    }

    Text {
        id: text_login
        anchors.horizontalCenter: parent.horizontalCenter
        y: 504
        color: "#fe7709"
        text: qsTr("로그인하러 가기")
        font.pixelSize: 40
    }
}
