import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15

Page {
    id: envPage
    title: "Environment Info"

    property real co2Value: 0
    property real lightValue: 0
    property real tempValue: 0
    property real humidValue: 0

    function setSensorValues(sensorData) {
        if (sensorData.CO2 !== undefined) co2Value = sensorData.CO2
        if (sensorData.LIGHT !== undefined) lightValue = sensorData.LIGHT
        if (sensorData.TEMP !== undefined) tempValue = sensorData.TEMP
        if (sensorData.HUMID !== undefined) humidValue = sensorData.HUMID
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 20

        Label {
            text: "Environment Sensor Values"
            font.pixelSize: 26
            Layout.alignment: Qt.AlignHCenter
        }

        GridLayout {
            columns: 2
            rowSpacing: 10
            columnSpacing: 40

            Label { text: "CO₂ (ppm)"; font.pixelSize: 18 }
            Label { text: co2Value.toFixed(2); font.pixelSize: 18 }

            Label { text: "Light (lux)"; font.pixelSize: 18 }
            Label { text: lightValue.toFixed(2); font.pixelSize: 18 }

            Label { text: "Temperature (°C)"; font.pixelSize: 18 }
            Label { text: tempValue.toFixed(2); font.pixelSize: 18 }

            Label { text: "Humidity (%)"; font.pixelSize: 18 }
            Label { text: humidValue.toFixed(2); font.pixelSize: 18 }
        }
    }
}
