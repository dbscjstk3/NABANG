import QtQuick 2.15
import QtQuick.Controls
import NabangGUI

Rectangle {
    id: app
    width: Constants.width
    height: Constants.height
    color: "#ffffff"

    BouncyBubbleBackground {
        id: bouncyBubbleBackground
        visible: true
        z: 0
    }

    Loader {
        id: screenLoader
        anchors.fill: parent
        source: "InitialScreen.qml"
        z: 1
        onLoaded: {
            if (item) {
                if (item.loginButtonClicked) {
                    item.loginButtonClicked.connect(function() {
                        screenLoader.source = "LoginScreen.qml"
                    })
                }
                if (item.registerButtonClicked) {
                    item.registerButtonClicked.connect(function() {
                        screenLoader.source = "QrCode_Register.qml"
                    })
                }
                if (item.guestButtonClicked) {
                    item.guestButtonClicked.connect(function() {
                        screenLoader.source = "AppMainScreen.qml"
                    })
                }
            }
        }
    }

    Timer {
        id: touchEnableTimer
        interval: 2500
        running: true
        repeat: false
        onTriggered: {
            console.log("Timer triggered, item:", screenLoader.item, "source:", screenLoader.source)
            if (screenLoader.item && (screenLoader.source === "InitialScreen.qml" || screenLoader.source === "LoginRegisterMenu.qml")) {
                screenLoader.item.clicksEnabled = true
                console.log(screenLoader.source === "InitialScreen.qml" ? "InitialScreen clicks enabled after 2500 ms" : "LoginRegisterMenu clicks enabled after 2500 ms")
            }
        }
        Component.onCompleted: {
            console.log("Starting touchEnableTimer")
            start()
        }
    }

    Connections {
        target: screenLoader.item && screenLoader.item.bottomBar ? screenLoader.item.bottomBar : null
        function onViewSwitched(index) {
            console.log("BottomBar viewSwitched:", index)
            if (index === 0) {
                screenLoader.source = "AppMainScreen.qml"
            } else if (index === 1) {
                screenLoader.source = "Screen02.qml"
            } else if (index === 2) {
                screenLoader.source = "SettingsScreen.qml"
            }
        }
    }
}
