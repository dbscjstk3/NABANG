import QtQuick
import QtQuick.Controls
import QtQuick.Window

ApplicationWindow {
    id: app
    width: Constants.width
    height: Constants.height
    color: "transparent"
    visible: true

    BouncyBubbleBackground {
        id: bouncyBubbleBackground
        visible: screenLoader.source.toString().endsWith("InitialScreen.qml") ||
                 screenLoader.source.toString().endsWith("LoginRegisterMenu.qml") ||
                 screenLoader.source.toString().endsWith("LoginScreen.qml") ||
                 screenLoader.source.toString().endsWith("QrCode_Register.qml") ||
                 screenLoader.source.toString().endsWith("QrCode_PWFind.qml")
        z: 0
        anchors.fill: parent
    }

    Loader {
        id: screenLoader
        anchors.fill: parent
        source: "InitialScreen.qml"
        z: 1
        Component.onCompleted: {
            // screenLoader.setContextProperty("smartThingsClient", SmartThingsClient)
        }
        onSourceChanged: {
            console.log("screenLoader source changed to:", source)
            var sourceStr = screenLoader.source.toString()
            if (sourceStr.endsWith("InitialScreen.qml")) {
                screenLoader.item.clicksEnabled = false
                touchEnableTimer.restart()
            }
        }
        onLoaded: {
            console.log("screenLoader loaded:", source)
            if (item) {
                console.log("Loaded item properties:", Object.keys(item))
                if (item.settingScreenItem) {
                    console.log("settingScreenItem found on loaded item")
                } else {
                    console.log("settingScreenItem not found on loaded item")
                }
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
                if (item.loginRegisterButtonClicked) {
                    console.log("Connecting loginRegisterButtonClicked signal")
                    item.loginRegisterButtonClicked.connect(function() {
                        console.log("Navigating to LoginRegisterMenu.qml")
                        screenLoader.source = "LoginRegisterMenu.qml"
                    })
                }
                if (item.pwFindButtonClicked) {
                    console.log("Connecting pwFindButtonClicked signal")
                    item.pwFindButtonClicked.connect(function() {
                        console.log("Navigating to QrCode_PWFind.qml")
                        screenLoader.source = "QrCode_PWFind.qml"
                    })
                }
            }
        }
    }

    Connections {
        target: screenLoader.item && screenLoader.item.topBarItem ? screenLoader.item.topBarItem : null
        function onSettingsClicked() {
            console.log("Caught topBar settingsClicked, navigating to SettingsScreen.qml")
            if (screenLoader.item && screenLoader.item.settingScreenItem) {
                screenLoader.item.settingScreenItem.showSettings()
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
                    console.log(sourceStr.endsWith("InitialScreen.qml") ? "InitialScreen clicks enabled after 2500 ms" : "")
                }
            }
        }
        Component.onCompleted: {
            console.log("Starting touchEnableTimer")
            start()
        }
    }

    // TODO
    Connections {
        target: screenLoader.item && screenLoader.item.bottomBar ? screenLoader.item.bottomBar : null
        function onViewSwitched(index) {
            console.log("BottomBar viewSwitched:", index)
            if (index === 0) {
                screenLoader.source = "AppMainScreen.qml"
            } else if (index === 1) {
                screenLoader.source = "Screen02.qml"
            } else if (index === 2) {
                console.log("Showing SettingsScreen via bottomBar")
                if (screenLoader.item && screenLoader.item.settingScreen) {
                    screenLoader.item.settingScreen.showSettings()
                }
            }
        }
    }
}
