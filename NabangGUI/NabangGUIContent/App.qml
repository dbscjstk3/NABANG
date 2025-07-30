import QtQuick
import QtQuick.Controls
import NabangGUI
import QtQuick.Timeline 1.0
import QtQuick.Studio.DesignEffects

Rectangle {
    id: rectangle
    width: Constants.width
    height: Constants.height
    color: "#ffffff"

    // Loader for screen switching
    Loader {
        id: screenLoader
        anchors.fill: parent
        source: "InitialScreen.ui.qml"
        onLoaded: {
            if(item){
                item.switchToLoginRegisterMenu.connect(function(){
                    screenLoader.source = "LoginRegisterMenu.ui.qml"
                })
            }
        }
    }

    // MouseArea for touch/click detection
    MouseArea {
        id: touchArea
        anchors.fill: parent
        enabled: false
        onClicked: {
            screenLoader.source = "LoginRegisterMenu.ui.qml"
        }
    }

    // Timer to enable touch after 2500 ms
    Timer {
        id: touchEnableTimer
        interval: 2500
        running: true
        repeat: false
        onTriggered: {
            touchArea.enabled = true
            console.log("Touch area enabled after 2500 ms")
        }
    }
}
