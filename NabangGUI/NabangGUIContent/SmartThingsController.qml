import QtQuick
import QtQuick.Controls
import NabangGUI
import SmartThings

Item {
    id: root
    anchors.fill: parent

    property string currentHouse: "Home"
    property string currentRoom: "All"

    property var houseData: [
        { name: "Home", locationId: "loc-home", rooms: ["Living Room", "Bedroom", "Kitchen", "All"] },
        { name: "Vacation House", locationId: "loc-vacation", rooms: ["Main Room", "Guest Room", "All"] }
    ]

    ListModel {
        id: houseModel
        Component.onCompleted: {
            for (var i = 0; i < houseData.length; i++) {
                append({ name: houseData[i].name, locationId: houseData[i].locationId })
            }
            console.log("houseModel populated with", count, "houses")
        }
    }

    ListModel {
        id: roomModel
    }

    function updateRoomModel(houseIndex) {
        if (houseIndex < 0 || houseIndex >= houseModel.count) {
            console.log("Invalid houseIndex:", houseIndex, "houseModel.count:", houseModel.count)
            return
        }
        roomModel.clear()
        var rooms = houseData[houseIndex].rooms
        for (var i = 0; i < rooms.length; i++) {
            roomModel.append({ name: rooms[i] })
        }
        console.log("Updated roomModel for house:", houseModel.get(houseIndex).name)
    }

    Timer {
        id: initTimer
        interval: 100
        running: true
        repeat: false
        onTriggered: {
            updateRoomModel(0)
            currentHouse = houseModel.get(0).name
            currentRoom = "All"
            SmartThingsClient.setHouseId(houseModel.get(0).locationId)
            SmartThingsClient.fetchDevices()
            console.log("Initial fetchDevices called for house:", currentHouse, "room:", currentRoom)
        }
    }

    Timer {
        id: refreshTimer
        interval: 30000 // Refresh every 30 seconds
        running: true
        repeat: true
        onTriggered: {
            console.log("Periodic refresh triggered for house:", currentHouse, "room:", currentRoom)
            SmartThingsClient.fetchDevices()
        }
    }

    ComboBox {
        id: houseComboBox
        width: parent.width * 0.5
        height: 60
        anchors.top: parent.top
        anchors.topMargin: 20
        anchors.horizontalCenter: parent.horizontalCenter
        model: houseModel
        textRole: "name"
        currentIndex: 0
        onCurrentIndexChanged: {
            console.log("Selected house:", currentText)
            updateRoomModel(currentIndex)
            currentHouse = currentText
            currentRoom = roomModel.get(0) ? roomModel.get(0).name : "All"
            SmartThingsClient.setHouseId(houseModel.get(currentIndex).locationId)
            SmartThingsClient.setRoomId("All")
            console.log("fetchDevices called for house change:", currentHouse, "room:", currentRoom)
        }

        contentItem: Text {
            text: houseComboBox.displayText
            font.family: "Roboto"
            font.pixelSize: 20
            font.weight: Font.Bold
            color: "#fe7709"
            verticalAlignment: Text.AlignVCenter
            leftPadding: 16
        }

        background: Rectangle {
            color: "#ffffff"
            border.color: "#d5dbe0"
            border.width: 1
            radius: 5
        }

        delegate: ItemDelegate {
            width: houseComboBox.width
            contentItem: Text {
                text: model.name
                font.family: "Roboto"
                font.pixelSize: 18
                color: houseComboBox.highlightedIndex === index ? "#ffffff" : "#fe7709"
                verticalAlignment: Text.AlignVCenter
                leftPadding: 16
            }
            background: Rectangle {
                color: houseComboBox.highlightedIndex === index ? "#fe7709" : "#ffffff"
            }
        }

        popup: Popup {
            y: houseComboBox.height
            width: houseComboBox.width
            implicitHeight: contentItem.implicitHeight
            contentItem: ListView {
                clip: true
                implicitHeight: contentHeight
                model: houseComboBox.delegateModel
                currentIndex: houseComboBox.highlightedIndex
                ScrollIndicator.vertical: ScrollIndicator {}
            }
            background: Rectangle {
                border.color: "#d5dbe0"
                border.width: 1
                color: "#ffffff"
            }
        }
    }

    ListView {
        id: roomListView
        width: parent.width
        height: 80
        anchors.top: houseComboBox.bottom
        anchors.topMargin: 20
        orientation: ListView.Horizontal
        model: roomModel
        highlightFollowsCurrentItem: true
        highlight: Rectangle {
            color: "#fe7709"
            radius: 15
        }
        delegate: Item {
            width: 120
            height: 60
            Rectangle {
                anchors.fill: parent
                color: roomListView.currentIndex === index ? "#fe7709" : "#ffffff"
                border.color: "#d5dbe0"
                border.width: 1
                radius: 15
                Text {
                    anchors.centerIn: parent
                    text: model.name
                    font.family: "Roboto"
                    font.pixelSize: 18
                    color: roomListView.currentIndex === index ? "#ffffff" : "#fe7709"
                }
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    roomListView.currentIndex = index
                    console.log("Selected room:", model.name)
                    currentRoom = model.name
                    SmartThingsClient.setRoomId(model.name)
                    console.log("fetchDevices called for room change:", currentHouse, "room:", currentRoom)
                }
            }
        }
        spacing: 10
        anchors.horizontalCenter: parent.horizontalCenter
        clip: true
        boundsBehavior: Flickable.OvershootBounds
        Component.onCompleted: {
            console.log("roomListView loaded, initial room:", currentRoom)
        }
    }

    Button {
        id: refreshButton
        text: "Refresh Devices"
        width: 150
        height: 40
        anchors.top: roomListView.bottom
        anchors.topMargin: 10
        anchors.right: parent.right
        anchors.rightMargin: 16
        font.family: "Roboto"
        font.pixelSize: 16
        font.weight: Font.Bold
        background: Rectangle {
            color: "#fe7709"
            radius: 5
            border.color: "#d5dbe0"
            border.width: 1
        }
        contentItem: Text {
            text: refreshButton.text
            font: refreshButton.font
            color: "#ffffff"
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }
        onClicked: {
            console.log("Manual refresh triggered for house:", currentHouse, "room:", currentRoom)
            SmartThingsClient.fetchDevices()
        }
    }

    ListView {
        id: deviceListView
        anchors.top: refreshButton.bottom
        anchors.topMargin: 10
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        model: SmartThingsClient
        delegate: Rectangle {
            width: deviceListView.width
            height: 120
            color: "#ffffff"
            border.color: "#d5dbe0"
            border.width: 1
            radius: 5
            Text {
                anchors.left: parent.left
                anchors.leftMargin: 16
                anchors.top: parent.top
                anchors.topMargin: 10
                text: name
                font.family: "Roboto"
                font.pixelSize: 20
                font.weight: Font.Bold
                color: "#fe7709"
            }
            Text {
                anchors.left: parent.left
                anchors.leftMargin: 16
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 10
                text: capabilities.join(", ")
                font.family: "Roboto"
                font.pixelSize: 16
                color: "#000000"
            }
            Switch {
                visible: capabilities.includes("switch")
                anchors.right: parent.right
                anchors.rightMargin: 16
                anchors.verticalCenter: parent.verticalCenter
                onClicked: console.log("Toggled switch for device:", name, deviceId)
            }
            Slider {
                visible: capabilities.includes("fanSpeed")
                anchors.right: parent.right
                anchors.rightMargin: 16
                anchors.top: parent.top
                anchors.topMargin: 10
                width: 100
                from: 0
                to: 100
                value: 50
                onValueChanged: console.log("Adjusted fan speed for device:", name, deviceId, "to:", value)
            }
        }
        clip: true
        ScrollIndicator.vertical: ScrollIndicator {}
        Component.onCompleted: console.log("deviceListView loaded")
    }

    Connections {
        target: SmartThingsClient
        function onDevicesFetched() {
            console.log("Devices fetched, count:", SmartThingsClient.rowCount())
        }
        function onErrorOccurred(error) {
            console.log("SmartThings error:", error)
        }
    }

    Component.onCompleted: {
        console.log("SmartThingsController loaded, SmartThingsClient:", SmartThingsClient ? "defined" : "undefined")
    }
}
