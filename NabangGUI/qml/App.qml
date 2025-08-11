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
            // screenLoader.setContextProperty("SmartThingsClient", SmartThingsClient)
        }
        onSourceChanged: {
            var sourceStr = screenLoader.source.toString()
            if (sourceStr.endsWith("InitialScreen.qml")) {
                screenLoader.item.clicksEnabled = false
                touchEnableTimer.restart()
            }
        }
        onLoaded: {
            if (item) {
                if (item.settingScreenItem) {
                } else {
                }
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
                if (item.loginRegisterButtonClicked) {
                    item.loginRegisterButtonClicked.connect(function() {
                        screenLoader.source = "LoginRegisterMenu.qml"
                    })
                }
                if (item.pwFindButtonClicked) {
                    item.pwFindButtonClicked.connect(function() {
                        screenLoader.source = "QrCode_PWFind.qml"
                    })
                }
            }
        }
    }

    Connections {
        target: screenLoader.item && screenLoader.item.topBarItem ? screenLoader.item.topBarItem : null
        function onSettingsClicked() {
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
            if (screenLoader.item) {
                var sourceStr = screenLoader.source.toString()
                if (sourceStr.endsWith("InitialScreen.qml")) {
                    screenLoader.item.clicksEnabled = true
                }
            }
        }
        Component.onCompleted: {
            start()
        }
    }

    // TODO
    Connections {
        target: screenLoader.item && screenLoader.item.bottomBar ? screenLoader.item.bottomBar : null
        function onViewSwitched(index) {
            if (index === 0) {
                screenLoader.source = "AppMainScreen.qml"
            } else if (index === 1) {
                screenLoader.source = "ConcentrationMainScreen.qml"
            } else if (index === 2) {
                screenLoader.source = "EnvironmentInfoMainScreen.qml"
            } else if (index === 3) {
                if (screenLoader.item && screenLoader.item.settingScreen) {
                    screenLoader.item.settingScreen.showSettings(0)
                }
            }
        }
    }
}
