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
            console.log("Card clicked, device:", model.label)
            cardRow.selected(model)  // Emit selected with device model
        }
    }
    spacing: 10 * scaleFactor
    property real scaleFactor: 1.0

    signal selected(var device)
}
