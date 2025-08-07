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

import QtQuick
import QtQuickUltralite.Extras

MenuView {
    id: root

    property bool showMain
    property Item appWindow
    property Device currentDevice: Devices.livingRoom
    property int cardSizeWithSpacing: 334
    property int pageCount: 6

    SmartThingsController{
        id: smartThingsController
        anchors.fill: parent
        visible: showMain
    }

    Flickable {
        id: swipeView
        interactive: root.showMain
        anchors.fill: parent
        contentWidth: root.pageCount * root.cardSizeWithSpacing + 2 * 20
        contentHeight: swipeView.height

        CardRow {
            id: cardRow
            enabled: root.enabled
            x: 20
            y: 30
            spacing: 10

            Connections {
                target: cardRow
                onSelected: {
                    root.currentDevice = cardRow.selectedDevice
                    root.showMain = false
                }
            }
        }
    }

    property real delta: swipeView.contentX / (swipeView.contentWidth - swipeView.width + 0.001) // ensure range is [0..1)

    Row {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 12
        spacing: 5

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) <= 0
        }

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) == 1
        }

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) == 2
        }

        LocalsDotIndicator {
            isCurrent: Math.floor(4 * root.delta) >= 3
        }
    }
}
