import QtQuick 2.15
import QtQuick.Controls
import NabangGUI 1.0

Rectangle {
    id: app
    width: Constants.width
    height: Constants.height
    color: "#ffffff"

    BouncyBubbleBackground {
        id: bouncyBubbleBackground
        visible: true
        z: 0
        onVisibleChanged: console.log("BouncyBubbleBackground visible:", visible)
    }

    Loader {
        id: screenLoader
        anchors.fill: parent
        source: "InitialScreen.qml"
        z: 1
        onSourceChanged: {
            console.log("screenLoader source changed to:", source)
            var sourceStr = screenLoader.source.toString()
            if (sourceStr.endsWith("InitialScreen.qml")) {
                screenLoader.item.clicksEnabled = false
            }
            touchEnableTimer.restart()
        }
        onLoaded: {
            console.log("screenLoader loaded:", source)
            if (item) {
                if (item.loginButtonClicked) {
                    console.log("Connecting loginButtonClicked signal")
                    item.loginButtonClicked.connect(function() {
                        console.log("Navigating to LoginScreen.qml")
                        screenLoader.source = "LoginScreen.qml"
                    })
                }
                if (item.registerButtonClicked) {
                    console.log("Connecting registerButtonClicked signal")
                    item.registerButtonClicked.connect(function() {
                        console.log("Navigating to QrCode_Register.qml")
                        screenLoader.source = "QrCode_Register.qml"
                    })
                }
                if (item.guestButtonClicked) {
                    console.log("Connecting guestButtonClicked signal")
                    item.guestButtonClicked.connect(function() {
                        console.log("Navigating to AppMainScreen.qml")
                        screenLoader.source = "AppMainScreen.qml"
                    })
                }
            }
        }
    }

    Timer {
        id: touchEnableTimer
        interval: 2500
        running: false
        repeat: false
        onTriggered: {
            console.log("Timer triggered, item:", screenLoader.item, "source:", screenLoader.source)
            if (screenLoader.item) {
                var sourceStr = screenLoader.source.toString()
                if (sourceStr.endsWith("InitialScreen.qml")) {
                    screenLoader.item.clicksEnabled = true
                    console.log(sourceStr.endsWith("InitialScreen.qml") ? "InitialScreen clicks enabled after 2500 ms" : "LoginRegisterMenu clicks enabled after 2500 ms")
                }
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
