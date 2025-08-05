import QtQuick 2.15
import NabangGUI 1.0

Row {
    id: root;
    signal selected
    spacing: 10
    property Device selectedDevice
    property int pageCount: 6

    // TODO
    Card {
        id: livingCard
        anchors.verticalCenter: parent.verticalCenter
        enabled: root.enabled

        device: Devices.livingRoom

        Connections {
            target: livingCard
            onSelected: {
                root.selectedRoom = livingCard.room
                root.selected()
            }
        }
    }
}
