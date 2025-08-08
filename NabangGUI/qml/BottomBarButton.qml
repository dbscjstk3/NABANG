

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

Item {
    id: buttonRoot
    property bool isSelected
    property string title

    signal clicked
    width: Constants.width
    height: Constants.height

    MouseArea {
        id: delegateMA
        anchors.fill: parent
        anchors.topMargin: -15

        Connections {
            target: delegateMA
            function onClicked(){
                buttonRoot.clicked()
            }
        }
    }

    Text {
        id: titleText
        anchors.centerIn: parent
        width: parent.width
        height: 29
        color: "#fe7709"
        text: parent.title
        font.pixelSize: 40
        font.family: "Roboto"
        font.bold: true
        horizontalAlignment: Text.AlignHCenter
        verticalAlignment: Text.AlignVCenter
    }

    Image {
        width: 64
        height: 8
        anchors.bottom: parent.bottom
        anchors.horizontalCenter: parent.horizontalCenter
        source: "qrc:/images/selected.png"
        visible: buttonRoot.isSelected
    }
}
