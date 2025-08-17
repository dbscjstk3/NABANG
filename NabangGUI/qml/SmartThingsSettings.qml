import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuickUltralite.Extras

Item {
    id: root
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)

    Column {
        anchors.centerIn: parent
        spacing: 20 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter

        Text {
            text: qsTr("SmartThings 통합")
            font.pixelSize: 24 * scaleFactor
            color: Constants.textColor
            horizontalAlignment: Text.AlignHCenter
        }

        Image {
            id: smartthingsIcon
            source: SmartThingsClient.patValid ? "qrc:/images/smart-things.png" : "qrc:/images/smart-things-noauth.png"
            width: 50 * scaleFactor
            height: 50 * scaleFactor
            fillMode: Image.PreserveAspectFit
            anchors.horizontalCenter: parent.horizontalCenter
        }

        Button {
            text: qsTr("토큰 등록하기")
            width: 200 * scaleFactor
            height: 72 * scaleFactor
            anchors.horizontalCenter: parent.horizontalCenter
            onClicked: {
                console.log("Opening PAT input dialog")
                patDialog.open()
            }
            contentItem: Text {
                text: parent.text
                font.pixelSize: 24 * scaleFactor
                color: "#ffffff"
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            background: Rectangle {
                color: Constants.themeColor
                radius: 5
            }
        }

        Text {
            color: SmartThingsClient.patValid ? "green" : "red"
            text: SmartThingsClient.pat ? qsTr("토큰") + (SmartThingsClient.patValid ? "이 유효합니다." : "이 유효하지 않습니다.") : qsTr("을 등록해주세요.")
            font.pixelSize: 21 * scaleFactor
            horizontalAlignment: Text.AlignLeft
            anchors.horizontalCenter: parent.horizontalCenter
        }

        Dialog {
            id: patDialog
            title: qsTr("SmartThings 토큰 입력")
            modal: true
            standardButtons: Dialog.Ok | Dialog.Cancel
            anchors.centerIn: parent
            width: 300 * scaleFactor
            implicitHeight: 200 * scaleFactor
            contentItem: TextField {
                id: patField
                placeholderText: qsTr("토큰을 입력하세요.")
                echoMode: TextInput.Password
                width: parent.width
                focus: true

                Keys.onReturnPressed: {
                    if(patField.text.length > 0){
                        patDialog.accept()
                    }
                }
            }
            onAccepted: {
                console.log("PAT submitted")
                SmartThingsClient.pat = patField.text
                patField.text = ""
                SmartThingsClient.fetchLocations()
            }
            onRejected: {
                console.log("PAT input cancelled")
                patField.text = ""
            }
        }
    }

    Connections {
        target: SmartThingsClient
        function onInvalidPat() {
            console.log("PAT is invalid or expired")
            invalidPatDialog.open()
        }
    }

    Dialog {
        id: invalidPatDialog
        title: qsTr("유효하지 않은 토큰")
        modal: true
        standardButtons: Dialog.Ok
        anchors.centerIn: parent
        width: 300 * scaleFactor
        implicitHeight: 200 * scaleFactor
        contentItem: Text {
            text: qsTr("토큰이 유효하지 않습니다. 다시 등록해주세요.")
            font.family: "Roboto"
            font.pixelSize: 16 * scaleFactor
            color: Constants.textColor
            wrapMode: Text.Wrap
        }
        onAccepted: {
            patDialog.open()
        }
    }
}
