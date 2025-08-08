import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuickUltralite.Extras

Item {
    id: root
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)

    Column {
        anchors.centerIn: parent
        spacing: 20 * scaleFactor

        Text {
            text: qsTr("SmartThings Integration")
            font.family: "Roboto"
            font.pixelSize: 24 * scaleFactor
            color: Constants.textColor
            horizontalAlignment: Text.AlignHCenter
        }

        Button {
            text: qsTr("Register/Update PAT")
            width: 200 * scaleFactor
            height: 50 * scaleFactor
            onClicked: {
                console.log("Opening PAT input dialog")
                patDialog.open()
            }
            contentItem: Text {
                text: parent.text
                font.family: "Roboto"
                font.pixelSize: 18 * scaleFactor
                color: "#ffffff"
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
            }
            background: Rectangle {
                color: Constants.themeColor
                radius: 5
            }
        }

        Row {
            spacing: 10 * scaleFactor

            ColorizedImage {
                id: smartthingsIcon
                source: "qrc:/images/smart-things.png"
                width: 50 * scaleFactor
                height: 50 * scaleFactor
                fillMode: Image.PreserveAspectFit
                color: SmartThingsClient.patValid ? "#ffffff" : "#808080"
            }

            Text {
                color: SmartThingsClient.patValid ? "green" : "red"
                text: SmartThingsClient.pat ? qsTr("PAT is ") + (SmartThingsClient.patValid ? "valid" : "invalid") + ", expires approximately on: " + new Date(SmartThingsClient.patEntryTime * 1000 + 24 * 60 * 60 * 1000).toLocaleString() : qsTr("No PAT set")
                font.family: "Roboto"
                font.pixelSize: 14 * scaleFactor
                horizontalAlignment: Text.AlignLeft
            }
        }

        Dialog {
            id: patDialog
            title: qsTr("Enter SmartThings PAT")
            modal: true
            standardButtons: Dialog.Ok | Dialog.Cancel
            anchors.centerIn: parent
            width: 300 * scaleFactor
            implicitHeight: 200 * scaleFactor
            contentItem: TextField {
                id: patField
                placeholderText: qsTr("Enter PAT")
                echoMode: TextInput.Password
                width: parent.width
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
        title: qsTr("PAT Invalid or Expired")
        modal: true
        standardButtons: Dialog.Ok
        anchors.centerIn: parent
        width: 300 * scaleFactor
        implicitHeight: 200 * scaleFactor
        contentItem: Text {
            text: qsTr("Your SmartThings PAT is invalid or has expired. Please update it.")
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
