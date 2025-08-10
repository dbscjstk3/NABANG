import QtQuick 2.15

Item {
    id: root
    width: parent.width
    height: 300 * scaleFactor
    property real scaleFactor: 1.0
    signal selected(var device)

    ListView {
        id: cardList
        anchors.fill: parent
        model: SmartThingsClient
        orientation: ListView.Horizontal
        spacing: 10 * scaleFactor
        delegate: Card {
            device: model
            scaleFactor: root.scaleFactor
            onClicked: {
                root.selected(model)
            }
        }
        clip: true
    }
}
