import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuickUltralite.Extras

Item {
    id: root

    NabangRoundButton {
        text: qsTr("토큰 등록하기")
        width: 200 * scaleFactor
        height: 200 * scaleFactor
        anchors.centerIn: parent
        onClicked: {
            onClicked: Qt.quit()
        }
        buttonColor: "#fe7709"
        iconSource: "qrc:/images/exit.png"
        iconColor: "#FFFFFF"
    }
}
