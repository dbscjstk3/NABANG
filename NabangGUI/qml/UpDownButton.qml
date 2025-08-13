import QtQuick 2.15
import QtQuickUltralite.Extras 2.0

Item {
    id: root
    property bool enabled: true
    signal upClicked
    signal downClicked

    Column {
        anchors.fill: parent
        spacing: 0

        MouseArea {
            width: parent.width
            height: parent.height / 2
            enabled: root.enabled

            onClicked: root.upClicked()

            Image {
                width: 200
                height: 200
                anchors.centerIn: parent
                source: parent.pressed ? "qrc:/images/pressed-bg-up.png" : ""
            }
            ColorizedImage {
                width: 200
                height: 200
                anchors.centerIn: parent
                anchors.verticalCenterOffset: Theme.tempControlOffset ? Theme.tempControlOffset : 10
                color: parent.pressed ? Constants.themeColor : ColorStyle.greyMedium3
                source: "qrc:/images/temp-up-pressed.png"
            }
        }

        MouseArea {
            width: parent.width
            height: parent.height / 2
            enabled: root.enabled

            onClicked: root.downClicked()

            Image {
                width: 200
                height: 200
                anchors.centerIn: parent
                source: parent.pressed ? "qrc:/images/pressed-bg-down.png" : ""
            }
            ColorizedImage {
                width: 200
                height: 200
                anchors.centerIn: parent
                anchors.verticalCenterOffset: Theme.tempControlOffset ? -Theme.tempControlOffset : -10
                color: parent.pressed ? Constants.themeColor : ColorStyle.greyMedium3
                source: "qrc:/images/temp-down-pressed.png"
            }
        }
    }
}
