import QtQuick
import QtQuick.Controls
import QtQuick.Timeline

Item {
    id: root
    width: Constants.width
    height: Constants.height - 100

    state: "closed"

    Rectangle {
        id: sidebar
        width: Constants.width / 3
        height: parent.height
        color: "#f8f098"
        anchors.left: parent.left

        ListView {
            id: settingsTabs
            anchors.fill: parent
            model: ListModel {
                ListElement { name: qsTr("계정 설정"); index: 0 }
                ListElement { name: qsTr("스마트싱스 연동"); index: 1 }
                ListElement { name: qsTr("기기 정보"); index: 2 }
                ListElement { name: qsTr("닫기"); index: 3 }
            }
            delegate: MouseArea {
                id: delegate
                width: settingsTabs.width
                height: 60
                required property int index
                required property string name
                property bool selected: root.selectedTab === index && index !== 3

                Rectangle {
                    anchors.fill: parent
                    color: selected ? "#fe7709" : "#ffffff"

                    Text {
                        id: tabText
                        anchors.left: parent.left
                        anchors.leftMargin: 16
                        anchors.verticalCenter: parent.verticalCenter
                        font.pixelSize: 20
                        font.weight: Font.Bold
                        color: selected ? "#ffffff" : "#fe7709"
                        text: name
                    }

                    Image {
                        visible: index === 3
                        anchors.right: parent.right
                        anchors.rightMargin: 16
                        anchors.verticalCenter: parent.verticalCenter
                        width: 24
                        height: 24
                        source: "qrc:/images/back.png"
                        fillMode: Image.PreserveAspectFit
                        onStatusChanged: {
                            if (status === Image.Error) {
                                console.log("Error loading close icon:", source)
                            } else if (status === Image.Ready) {
                                console.log("Loaded close icon:", source)
                            }
                        }
                    }

                    Rectangle {
                        anchors.left: parent.left
                        anchors.right: parent.right
                        anchors.bottom: parent.bottom
                        height: 1
                        color: "#d5dbe0"
                    }
                }

                onClicked: {
                    console.log("Settings tab clicked:", name)
                    if (index === 3) {
                        root.state = "closing"
                    } else {
                        root.selectedTab = index
                    }
                }

                Component.onCompleted: {
                    console.log("Sidebar delegate loaded, text:", name, "index:", index)
                }
            }
            spacing: 0
            anchors.topMargin: 10
            anchors.bottomMargin: 10
            clip: true
        }
    }

    Rectangle {
        id: contentArea
        anchors.left: sidebar.right
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.bottom: parent.bottom
        color: "#ffffff"
        opacity: 1
        visible: true

        Loader {
            id: contentLoader
            anchors.fill: parent
            sourceComponent: contentComponent
        }

        Component {
            id: contentComponent
            Item {
                id: contentItem
                property int selectedTab: root.selectedTab

                Text {
                    visible: selectedTab === 0
                    anchors.centerIn: parent
                    font.pixelSize: 40 * scaleFactor
                    color: "#000000"
                    text: qsTr("계정 설정 내용")
                }

                SmartThingsSettings {
                    visible: selectedTab === 1
                    anchors.fill: parent
                }

                Text {
                    visible: selectedTab === 2
                    anchors.centerIn: parent
                    font.pixelSize: 40 * scaleFactor
                    color: "#000000"
                    text: qsTr("기기 정보 내용")
                }
            }
        }
    }

    property int selectedTab: 0

    Timeline {
        id: timeline
        enabled: true
        startFrame: 0
        endFrame: 1000

        animations: [
            TimelineAnimation {
                id: openAnimation
                running: false
                duration: 300
                from: 0
                to: 1000
                loops: 1
                //alwaysRunToEnd: true
                onFinished: root.state = "open"
            },
            TimelineAnimation {
                id: closeAnimation
                running: false
                duration: 300
                from: 1000
                to: 0
                loops: 1
                //alwaysRunToEnd: true
                onFinished: root.state = "closed"
            }
        ]

        KeyframeGroup {
            target: root
            property: "x"
            Keyframe {
                frame: 0
                value: Constants.width
            }

            Keyframe {
                frame: 1000
                value: 0
            }
        }
    }

    states: [
            State {
                name: "opening"
                PropertyChanges { target: openAnimation; running: true }
                PropertyChanges { target: root; visible: true }
            },
            State {
                name: "open"
                PropertyChanges { target: root; visible: true }
            },
            State {
                name: "closing"
                PropertyChanges { target: closeAnimation; running: true }
                PropertyChanges { target: root; visible: true }
            },
            State {
                name: "closed"
                PropertyChanges { target: root; visible: false }
                PropertyChanges { target: root; x: Constants.width }
            }
        ]

    function showSettings() {
        console.log("showSettings called, current state:", state)
        state = "opening"
    }

    function hideSettings() {
        console.log("hideSettings called, current state:", state)
        state = "closing"
    }

    Component.onCompleted: {
        console.log("SettingsScreen loaded, initial x:", x, "state:", state, "visible:", visible)
    }

    // function showSettings() {
    //     console.log("showSettings called, initial x:", x)
    //     root.x = Constants.width
    //     slideInAnimation.start()
    // }

    // function hideSettings() {
    //     console.log("hideSettings called, initial x:", x)
    //     slideOutAnimation.start()
    // }

    // Component.onCompleted: {
    //     console.log("SettingsScreen loaded, initial x:", x, "visible:", visible)
    //     root.x = Constants.width
    //     root.visible = false
    // }
}
