/******************************************************************************
**
** Copyright (C) 2020 The Qt Company Ltd.
** Contact: https://www.qt.io/licensing/
**
** This file is part of the Qt Quick Ultralite module.
**
** $QT_BEGIN_LICENSE:COMM$
**
** Commercial License Usage
** Licensees holding valid commercial Qt licenses may use this file in
** accordance with the commercial license agreement provided with the
** Software or, alternatively, in accordance with the terms contained in
** a written agreement between you and The Qt Company. For licensing terms
** and conditions see http://www.qt.io/terms-conditions. For further
** information use the contact form at http://www.qt.io/contact-us.
**
** $QT_END_LICENSE$
**
******************************************************************************/

import QtQuick 2.15

Rectangle {
    id: root
    color: "white"

    property int selected

    signal viewSwitched(int index)
    property bool showMainOption: false

    property int shift: !root.showMainOption ? -height : 0
    width: Constants.width
    height: Constants.height
    visible: shift > -height
    Behavior on shift {
        NumberAnimation {}
    }

    Connections {
        target: root
        function onSelectedChanged(){
            viewSwitched(selected)
        }
    }

    Row {
        id: row
        anchors.fill: parent

        BottomBarButton {
            id: devicesButton
            width: root.width/3
            height: root.height

            isSelected: root.selected === 0
            title: qsTr("나방 설정")

            Connections {
                target: devicesButton
                function onClicked(){
                    root.selected = 0
                }
            }
        }

        BottomBarButton {
            id: scheduleButton
            width: root.width/3
            height: root.height

            isSelected: root.selected === 1
            title: qsTr("집중 모드")

            Connections {
                target: scheduleButton
                function onClicked(){
                    root.selected = 1
                }
            }
        }

        BottomBarButton {
            id: infoButton
            width: root.width/3
            height: root.height

            isSelected: root.selected === 2
            title: qsTr("나방 정보")

            Connections {
                target: infoButton
                function onClicked(){
                    root.selected = 2
                }
            }
        }
    }
}
