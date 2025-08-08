import QtQuick 2.15

ListView {
    id: cardRow
    orientation: ListView.Horizontal
    model: SmartThingsClient
    delegate: Card {
        device: model
        width: 325 * scaleFactor
        height: 250 * scaleFactor
        scaleFactor: root.scaleFactor
        onClicked: {
            if (model.status === "online") {
                console.log("Card selected, loading DeviceView for:", model.label)
                smartThingsController.deviceSelected(model)
            } else {
                console.log("Cannot select offline device:", model.label)
            }
        }
    }
    spacing: 10 * scaleFactor
    property real scaleFactor: 1.0

    signal cardSelected(var device)
}
