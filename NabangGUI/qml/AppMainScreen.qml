import QtQuick
import QtQuick.Controls
import QtQuick.Timeline

Item {
    id: appWindow
    width: Constants.width
    height: Constants.height

    property int selectedView: 0
    property Item topBarItem: topBar
    property Item settingScreenItem: settingScreen

    Image {
        id: mainBg
        width: Constants.width
        height: Constants.height
        source: "qrc:/images/main-bg.png"
        fillMode: Image.Stretch
        z: 0
    }

    BottomBar {
        id: bottomBar
        x: 0
        y: 400
        z: 10
        width: parent.width
        height: 100
        visible: true
        selected: appWindow.selectedView
        anchors.bottom: parent.bottom
        anchors.bottomMargin: shift
        showMainOption: true
        shift: 0

        Connections {
            target: bottomBar
            function onViewSwitched(index: int) {
                appWindow.selectedView = index
            }
        }
    }

    TopBar {
        id: topBar
        width: parent.width
        height: 100
        z: 20
        settingsEnabled: settingScreenItem.state !== "open" && settingScreenItem.state !== "opening"

        // TODO
        showBackButton: false
        title: "wow"
    }

    Item {
        id: mainItem
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: topBar.bottom
        anchors.bottom: bottomBar.top
        z: 0
        property int currentViewIndex: 0

        // Loader {
        //     id: viewLoader
        //     anchors.fill: parent
        //     source: appWindow.selectedView === 0 ? "SmartThingsController.qml" : "PlaceholderScreen.qml"
        //     onSourceChanged: console.log("viewLoader source changed to:", source)
        //     onLoaded: {
        //         if (item) {
        //             item.smartThingsClient = smartThingsClient // Pass smartThingsClient
        //             console.log("Passed smartThingsClient to viewLoader item")
        //         }
        //     }
        // }

        LocalsView {
            id: locals
            appWindow: appWindow
            enabled: appWindow.selectedView === 0 && showMain
            visible: opacity > 0.01
            anchors.fill: parent
            showMain: true
            Connections {
                target: locals
                onShowMainChanged: {
                    appWindow.selectedView = !places.showMain ? 5 : 0
                }
            }

            selectedView: appWindow.selectedView
            index: 0
        }

        // RoomView {
        //     id: roomView
        //     anchors.fill: parent
        //     anchors.bottomMargin: -Theme.bottomBarHeight // No BottomBar in the RoomView
        //     visible: opacity > 0.01
        //     currentRoom: places.currentRoom

        //     selectedView: appWindow.selectedView
        //     index: 5
        // }

        // ScheduleView {
        //     anchors.fill: parent
        //     enabled: appWindow.selectedView === 1
        //     visible: opacity > 0.01

        //     selectedView: appWindow.selectedView
        //     index: 1
        // }

        // StatsView {
        //     anchors.fill: parent
        //     anchors.topMargin: Theme.statsTopGradientSpacer // The view is opaque, reserve space for the background gradient
        //     enabled: appWindow.selectedView === 2
        //     visible: opacity > 0.01

        //     selectedView: appWindow.selectedView
        //     index: 2
        // }
    }

    SettingsScreen {
        id: settingScreen
        width: Constants.width
        anchors.top: topBar.bottom
        anchors.bottom: parent.bottom
        x: Constants.width
        visible: false
        z: 30
        state: "closed"
    }
}
