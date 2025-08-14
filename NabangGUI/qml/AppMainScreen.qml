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

    signal lowEngagement(var sensorValue)

    Rectangle {
        id: lowEngagementOverlay
        anchors.fill: parent
        visible: false
        gradient: Gradient {
            GradientStop { position: 0.0; color: "transparent" }
            GradientStop { position: 1.0; color: "#ff0000" }
        }
        opacity: 0.3
        z: 1000
        Timer {
            id: overlayTimer
            interval: 3000
            repeat: false
            onTriggered: lowEngagementOverlay.visible = false
        }
    }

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
                if (index === 5 && !locals.currentDevice) {
                    appWindow.selectedView = 0
                }
            }
        }
    }

    Connections {
        target: iotManager
        function onLowEngagement(sensorValue) {
            console.log("AppMainScreen: Low engagement:", JSON.stringify(sensorValue))
            lowEngagementOverlay.visible = true
            overlayTimer.start()
            appWindow.lowEngagement(sensorValue) // Propagate to App.qml and sub-views
            // Propagate to sub-views if loaded
            if (subViewLoader.item && subViewLoader.item.lowEngagement) {
                subViewLoader.item.lowEngagement(sensorValue)
            }
        }
        function onElapsedTimeChanged() {
            console.log("Elapsed Time:", iotManager.elapsedTime)
            // Update UI, e.g., Text { text: iotManager.elapsedTime }
        }
        function onValidTimeChanged() {
            console.log("Valid Time:", iotManager.validTime)
            // Update UI
        }
        function onSensorValueChanged(value) {
            console.log("Sensor Value:", JSON.stringify(value))
            // Update UI, e.g., Text { text: value.TEMP }
        }
    }

    TopBar {
        id: topBar
        width: parent.width
        height: 100
        z: 20
        settingsEnabled: settingScreenItem.state !== "open" && settingScreenItem.state !== "opening"

        showBackButton: !locals.showMain
        title: selectedView === 0 ? (locals.currentDevice ? locals.currentDevice.label : "디바이스")
             : selectedView === 1 ? "집중 모드"
             : selectedView === 2 ? "나방 정보"
             : selectedView === 3 ? "환경설정"
             : selectedView === 5 ? (locals.currentDevice ? locals.currentDevice.label : "나방 설정") : "?"
    }

    Connections {
        target: topBar
        function onBackClicked(){
            locals.showMain = true
            appWindow.selectedView = 0
        }
    }

    Item {
        id: mainItem
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: topBar.bottom
        anchors.bottom: bottomBar.top
        z: 0

        LocalsView {
            id: locals
            appWindow: appWindow
            enabled: appWindow.selectedView === 0
            visible: opacity > 0.01
            anchors.fill: parent
            showMain: true
            selectedView: appWindow.selectedView
            index: 0
        }

        Loader {
            id: concentrationView
            anchors.fill: parent
            source: appWindow.selectedView === 1 ? "qrc:/qml/ConcentrationMainScreen.qml" : ""
            enabled: appWindow.selectedView === 1
            visible: opacity > 0.01
            opacity: appWindow.selectedView === 1 ? 1.0 : 0.0
        }

        Loader {
            id: environmentInfoView
            anchors.fill: parent
            source: appWindow.selectedView === 2 ? "qrc:/qml/EnvironmentInfoMainScreen.qml" : ""
            enabled: appWindow.selectedView === 2
            visible: opacity > 0.01
            opacity: appWindow.selectedView === 2 ? 1.0 : 0.0
        }

        Loader {
            id: deviceView
            anchors.fill: parent
            anchors.bottomMargin: -100
            source: appWindow.selectedView === 5 && locals.currentDevice ? "qrc:/qml/DeviceView.qml" : ""
            enabled: appWindow.selectedView === 5
            visible: opacity > 0.01
            opacity: appWindow.selectedView === 5 ? 1.0 : 0.0
            onLoaded: {
                if (item) {
                    item.currentDevice = locals.currentDevice
                    item.selectedView = appWindow.selectedView
                    item.index = 5
                }
            }
        }
    }

    SettingsScreen {
        id: settingScreen
        width: parent.width
        anchors.top: topBar.bottom
        anchors.bottom: parent.bottom
        x: parent.width
        visible: false
        z: 30
        state: "closed"
    }

    function showSettings(tabIndex) {
        console.log("showSettings called with tabIndex:", tabIndex)
        settingScreen.selectedTab = tabIndex
        settingScreen.state = "opening"
        selectedView = 0
    }
}
