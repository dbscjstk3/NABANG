import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    anchors.fill: parent
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)

    signal deviceSelected(var device)

    ListModel {
        id: houseModel
    }

    ListModel {
        id: roomModel
    }

    Timer {
        id: initTimer
        interval: 100
        running: true
        repeat: false
        onTriggered: {
            SmartThingsClient.fetchLocations()
        }
    }

    Timer {
        id: refreshTimer
        interval: 30000
        running: true
        repeat: true
        onTriggered: {
            if (houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count) {
                var locationId = houseModel.get(houseComboBox.currentIndex).locationId
                var roomId = roomListView.currentIndex >= 0 && roomListView.currentIndex < roomModel.count ? roomModel.get(roomListView.currentIndex).roomId : "All"
                console.log("Periodic refresh for location:", locationId, "room:", roomId)
                SmartThingsClient.fetchDevices(locationId, roomId)
            } else {
                console.log("No valid location selected for refresh")
            }
        }
    }

    ComboBox {
        id: houseComboBox
        width: parent.width * 0.5
        height: 50 * scaleFactor
        anchors.top: parent.top
        anchors.topMargin: 10 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        model: houseModel
        textRole: "name"
        valueRole: "locationId"
        currentIndex: -1
        onCurrentValueChanged: {
            if (currentIndex >= 0 && currentIndex < houseModel.count) {
                var locationId = houseModel.get(currentIndex).locationId
                console.log("Selected location:", currentText, "ID:", locationId)
                SmartThingsClient.fetchRooms(locationId)
            } else {
                console.log("Invalid houseComboBox.currentIndex:", currentIndex, "houseModel.count:", houseModel.count)
            }
        }
        contentItem: Text {
            text: houseComboBox.displayText || qsTr("Select Location")
            font.family: "Roboto"
            font.pixelSize: 20 * scaleFactor
            font.weight: Font.Bold
            color: Constants.themeColor
            verticalAlignment: Text.AlignVCenter
            leftPadding: 16 * scaleFactor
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
                font.pixelSize: 18 * scaleFactor
                color: houseComboBox.highlightedIndex === index ? "#ffffff" : Constants.themeColor
                verticalAlignment: Text.AlignVCenter
                leftPadding: 16 * scaleFactor
            }
            background: Rectangle {
                color: houseComboBox.highlightedIndex === index ? Constants.themeColor : "#ffffff"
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
        height: 50 * scaleFactor
        anchors.top: houseComboBox.bottom
        anchors.topMargin: 10 * scaleFactor
        orientation: ListView.Horizontal
        model: roomModel
        highlightFollowsCurrentItem: true
        highlight: Rectangle {
            color: Constants.themeColor
            radius: 15
        }
        delegate: Item {
            width: 120 * scaleFactor
            height: 40 * scaleFactor
            property string roomId: model.roomId
            Rectangle {
                anchors.fill: parent
                color: roomListView.currentIndex === index ? Constants.themeColor : "#ffffff"
                border.color: "#d5dbe0"
                border.width: 1
                radius: 15
                Text {
                    anchors.centerIn: parent
                    text: model.name
                    font.family: "Roboto"
                    font.pixelSize: 18 * scaleFactor
                    color: roomListView.currentIndex === index ? "#ffffff" : Constants.themeColor
                }
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    if (index >= 0 && index < roomModel.count) {
                        roomListView.currentIndex = index
                        var locationId = houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count ? houseModel.get(houseComboBox.currentIndex).locationId : ""
                        console.log("Selected room:", model.name, "ID:", model.roomId)
                        if (locationId) {
                            SmartThingsClient.fetchDevices(locationId, model.roomId)
                        }
                    } else {
                        console.log("Invalid roomListView.currentIndex:", index, "roomModel.count:", roomModel.count)
                    }
                }
            }
        }
        spacing: 10 * scaleFactor
        anchors.horizontalCenter: parent.horizontalCenter
        clip: true
        boundsBehavior: Flickable.OvershootBounds
        Component.onCompleted: console.log("roomListView loaded")
    }

    NabangRoundButton {
        id: refreshButton
        width: 50 * scaleFactor
        height: 50 * scaleFactor
        anchors.top: root.top
        anchors.topMargin: 10 * scaleFactor
        anchors.right: parent.right
        anchors.rightMargin: 82 * scaleFactor
        buttonColor: "#fe7709"
        iconColor: "#ffffff"
        iconSource: "qrc:/images/refresh.png"
        enabled: true
        onClicked: {
            if (houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count) {
                var locationId = houseModel.get(houseComboBox.currentIndex).locationId
                var roomId = roomListView.currentIndex >= 0 && roomListView.currentIndex < roomModel.count ? roomModel.get(roomListView.currentIndex).roomId : "All"
                console.log("Manual refresh for location:", locationId, "room:", roomId)
                SmartThingsClient.fetchDevices(locationId, roomId)
            } else {
                console.log("No valid location selected for refresh")
            }
        }
    }

    ListView {
        id: deviceListView
        anchors.top: roomListView.bottom
        anchors.topMargin: 10 * scaleFactor
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        model: SmartThingsClient
        delegate: Rectangle {
            width: deviceListView.width
            height: 120 * scaleFactor
            color: "#ffffff"
            border.color: "#d5dbe0"
            border.width: 1
            radius: 5
            Text {
                anchors.left: parent.left
                anchors.leftMargin: 16 * scaleFactor
                anchors.top: parent.top
                anchors.topMargin: 10 * scaleFactor
                text: model.label
                font.family: "Roboto"
                font.pixelSize: 20 * scaleFactor
                font.weight: Font.Bold
                color: Constants.themeColor
            }
            Text {
                anchors.left: parent.left
                anchors.leftMargin: 16 * scaleFactor
                anchors.bottom: parent.bottom
                anchors.bottomMargin: 10 * scaleFactor
                text: model.capabilities.join(", ")
                font.family: "Roboto"
                font.pixelSize: 16 * scaleFactor
                color: "#000000"
            }
            Switch {
                visible: model.capabilities.includes("switch")
                anchors.right: parent.right
                anchors.rightMargin: 16 * scaleFactor
                anchors.verticalCenter: parent.verticalCenter
                checked: model.attributes.switch === "on"
                enabled: model.status === "online"
                onCheckedChanged: {
                    console.log("Toggled switch for device:", model.label, model.deviceId, "to:", checked ? "on" : "off")
                    SmartThingsClient.sendCommand(model.deviceId, "switch", checked ? "on" : "off")
                }
            }
            Slider {
                visible: model.capabilities.includes("switchLevel")
                anchors.right: parent.right
                anchors.rightMargin: 16 * scaleFactor
                anchors.top: parent.top
                anchors.topMargin: 10 * scaleFactor
                width: 100 * scaleFactor
                from: 0
                to: 100
                value: model.attributes.level || 0
                enabled: model.status === "online" && model.attributes.switch === "on"
                onValueChanged: {
                    console.log("Adjusted switch level for device:", model.label, model.deviceId, "to:", value)
                    SmartThingsClient.sendCommand(model.deviceId, "switchLevel", Math.round(value))
                }
            }
            MouseArea {
                anchors.fill: parent
                onClicked: {
                    console.log("Device selected:", model.label, "ID:", model.deviceId)
                    root.deviceSelected({
                        deviceId: model.deviceId,
                        label: model.label,
                        capabilities: model.capabilities,
                        status: model.status,
                        attributes: model.attributes
                    })
                }
            }
        }
        clip: true
        ScrollIndicator.vertical: ScrollIndicator {}
        Component.onCompleted: console.log("deviceListView loaded")
    }

    Connections {
        target: SmartThingsClient
        function onLocationsFetched() {
            console.log("Locations fetched in QML:", JSON.stringify(SmartThingsClient.locations))
            houseModel.clear()
            for (var i = 0; i < SmartThingsClient.locations.length; i++) {
                houseModel.append({ name: SmartThingsClient.locations[i].name, locationId: SmartThingsClient.locations[i].locationId })
            }
            console.log("houseModel populated with", houseModel.count, "houses")
            if (houseModel.count > 0) {
                houseComboBox.currentIndex = 0
                SmartThingsClient.fetchRooms(houseModel.get(0).locationId)
            }
        }
        function onRoomsFetched() {
            console.log("Rooms fetched in QML:", JSON.stringify(SmartThingsClient.rooms))
            roomModel.clear()
            roomModel.append({ name: "All", roomId: "All" })
            for (var i = 0; i < SmartThingsClient.rooms.length; i++) {
                roomModel.append({ name: SmartThingsClient.rooms[i].name, roomId: SmartThingsClient.rooms[i].roomId })
            }
            console.log("roomModel populated with", roomModel.count, "rooms")
            if (roomModel.count > 0) {
                roomListView.currentIndex = 0
                var locationId = houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count ? houseModel.get(houseComboBox.currentIndex).locationId : ""
                if (locationId) {
                    SmartThingsClient.fetchDevices(locationId, "All")
                }
            }
        }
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
