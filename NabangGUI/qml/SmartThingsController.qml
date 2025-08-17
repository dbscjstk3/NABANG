import QtQuick 2.15
import QtQuick.Controls 2.15

Item {
    id: root
    anchors.fill: parent
    property real scaleFactor: Math.min(parent.width / Constants.width, parent.height / Constants.height)
    property bool isLocalsViewActive: false // Added property
    property string pendingRoomsLocationId: ""
    property string selectedRoomId: "All"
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
            console.log("Initializing locations fetch")
            root.parent.loading = true
            SmartThingsClient.fetchLocations()
        }
    }

    Timer {
        id: refreshTimer
        interval: 60000
        running: isLocalsViewActive && SmartThingsClient.refreshEnabled
        repeat: true
        onTriggered: {
            if (!isLocalsViewActive || !SmartThingsClient.refreshEnabled) {
                console.log("Refresh skipped: LocalsView inactive or refresh disabled")
                return
            }
            if (houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count) {
                var locationId = houseModel.get(houseComboBox.currentIndex).locationId
                var roomId = root.selectedRoomId || "All"
                console.log("Periodic refresh for location:", locationId, "room:", roomId)
                root.parent.loading = true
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
        onCurrentIndexChanged: {
            if (currentIndex >= 0 && currentIndex < houseModel.count) {
                var locationId = houseModel.get(currentIndex).locationId
                console.log("Selected location:", currentText, "ID:", locationId)
                // Prepare room model immediately so the UI shows 'All' while fetching
                roomModel.clear()
                roomModel.append({ name: "All", roomId: "All" })
                root.selectedRoomId = "All"

                // Remember which location's rooms we are waiting for
                root.pendingRoomsLocationId = locationId

                root.parent.loading = true
                SmartThingsClient.fetchRooms(locationId)
                // Fetch devices for the location using "All" for now
                SmartThingsClient.fetchDevices(locationId, "All")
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

    Rectangle {
        id: roomSelectorWrap
        width: parent.width
        height: 70 * scaleFactor
        anchors.top: houseComboBox.bottom
        anchors.topMargin: 10 * scaleFactor
        color: "transparent"

        BusyIndicator {
            id: roomsSpinner
            running: root.pendingRoomsLocationId !== ""
            anchors.left: parent.left
            anchors.leftMargin: 12 * scaleFactor
            anchors.verticalCenter: parent.verticalCenter
            visible: running
        }

        Flickable {
            id: roomFlick
            anchors.fill: parent
            contentWidth: rowContent.width + 24 * scaleFactor
            interactive: roomModel.count > 0
            clip: true
            flickableDirection: Flickable.HorizontalFlick

            Row {
                id: rowContent
                spacing: 12 * scaleFactor
                anchors.left: parent.left
                anchors.leftMargin: 44 * scaleFactor
                anchors.verticalCenter: parent.verticalCenter

                Item {
                    width: implicitWidth
                    height: 40 * scaleFactor
                    Rectangle {
                        id: allBubble
                        radius: 20 * scaleFactor
                        color: root.selectedRoomId === "All" ? Constants.themeColor : "#ffffff"
                        border.color: "#d5dbe0"
                        border.width: 1
                        anchors.verticalCenter: parent.verticalCenter
                        implicitWidth: Math.max(80 * scaleFactor, allText.paintedWidth + 24 * scaleFactor)
                        height: 40 * scaleFactor

                        Text {
                            id: allText
                            anchors.centerIn: parent
                            text: qsTr("All")
                            font.pixelSize: 16 * scaleFactor
                            color: root.selectedRoomId === "All" ? "#ffffff" : Constants.themeColor
                        }

                        MouseArea {
                            anchors.fill: parent
                            onClicked: {
                                root.selectedRoomId = "All"
                                var locationId = houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count ? houseModel.get(houseComboBox.currentIndex).locationId : ""
                                if (locationId) {
                                    root.parent.loading = true
                                    SmartThingsClient.fetchDevices(locationId, "All")
                                }
                            }
                        }
                    }
                }

                Repeater {
                    id: roomRepeater
                    model: roomModel
                    delegate: Item {
                        width: bubbleRect.implicitWidth
                        height: bubbleRect.height
                        Rectangle {
                            id: bubbleRect
                            radius: 20 * scaleFactor
                            anchors.verticalCenter: parent.verticalCenter
                            color: root.selectedRoomId === model.roomId ? Constants.themeColor : "#ffffff"
                            border.color: "#d5dbe0"
                            border.width: 1
                            implicitWidth: Math.max(100 * scaleFactor, labelText.paintedWidth + 28 * scaleFactor)
                            height: 40 * scaleFactor

                            Text {
                                id: labelText
                                anchors.centerIn: parent
                                text: model.name
                                font.pixelSize: 16 * scaleFactor
                                color: root.selectedRoomId === model.roomId ? "#ffffff" : Constants.themeColor
                            }

                            MouseArea {
                                anchors.fill: parent
                                onClicked: {
                                    root.selectedRoomId = model.roomId
                                    var locationId = houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count ? houseModel.get(houseComboBox.currentIndex).locationId : ""
                                    if (locationId) {
                                        root.parent.loading = true
                                        SmartThingsClient.fetchDevices(locationId, model.roomId)
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }

        Component.onCompleted: {
            console.log("room selector ready, model count:", roomModel.count)
        }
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
                var roomId = root.selectedRoomId || "All"
                console.log("Manual refresh for location:", locationId, "room:", roomId)
                root.parent.loading = true
                SmartThingsClient.fetchDevices(locationId, roomId)
            } else {
                console.log("No valid location selected for refresh")
            }
        }
    }

    CardRow {
        id: deviceListView
        anchors.top: roomSelectorWrap.bottom
        anchors.topMargin: 10 * scaleFactor
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        scaleFactor: root.scaleFactor
        model: SmartThingsClient
        onSelected: function(device) {
            root.deviceSelected(device)
            if (device && device.deviceId) {
                console.log("Fetching fanMode and airQuality for device:", device.label, "ID:", device.deviceId)
                SmartThingsClient.fetchCapabilityStatus(device.deviceId, "main", "airConditionerFanMode")
                SmartThingsClient.fetchCapabilityStatus(device.deviceId, "main", "samsungce.airQualityHealthConcern")
                SmartThingsClient.fetchCapabilityStatus(device.deviceId, "main", "switch")
            }
        }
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
            if (houseModel.count > 0 && houseComboBox.currentIndex === -1) {
                houseComboBox.currentIndex = 0
            }
        }
        function onRoomsFetched() {
            var locId = root.pendingRoomsLocationId
            if (!locId && houseComboBox.currentIndex >= 0 && houseComboBox.currentIndex < houseModel.count) {
                locId = houseModel.get(houseComboBox.currentIndex).locationId
            }

            var roomsForLoc = []
            try {
                roomsForLoc = SmartThingsClient.getRooms(locId) || []
                console.log("Rooms fetched for location:", locId, "rawCount:", roomsForLoc.length)
            } catch (e) {
                console.log("Error calling getRooms():", e)
                roomsForLoc = []
            }

            // Populate roomModel deterministically
            roomModel.clear()
            roomModel.append({ name: "All", roomId: "All" }) // Ensure "All" is always included
            for (var i = 0; i < roomsForLoc.length; i++) {
                roomModel.append({ name: roomsForLoc[i].name, roomId: roomsForLoc[i].roomId })
            }

            // Default to "All" room selected, and clear pending marker
            root.selectedRoomId = "All"
            root.pendingRoomsLocationId = ""
            root.parent.loading = false
            console.log("roomModel populated with", roomModel.count, "rooms for", locId)
        }
        function onDevicesFetched() {
            console.log("Devices fetched, count:", SmartThingsClient.rowCount())
            deviceListView.model = SmartThingsClient
        }
        function onDeviceListChanged() {
            console.log("Device list changed, refreshing CardRow")
            deviceListView.model = SmartThingsClient
        }
        function onDeviceStatusChanged(deviceId, status, attributes) {
            console.log("Device status changed:", deviceId, status, JSON.stringify(attributes))
            // Only update model if needed; reassigning often causes flicker — keep simple
            deviceListView.model = SmartThingsClient
        }
        function onErrorOccurred(error) {
            console.log("SmartThings error:", error)
        }
    }

    Component.onCompleted: {
        console.log("SmartThingsController loaded, SmartThingsClient:", SmartThingsClient ? "defined" : "undefined")
    }
}
