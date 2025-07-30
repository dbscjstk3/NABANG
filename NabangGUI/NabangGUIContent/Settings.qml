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
pragma Singleton
import QtQuick

QtObject {
    id: settings
    property var settingNames: ["계정", "화면", "타이머", "카메라", "기기 정보", "About 나방", "돌아가기"]
    property int selectedIndex: 0

    function getByIndex(index: int): string{
        if(index >= 0 && index < settingNames.length){
            return settingNames[index]
        }
        return settingNames[0]
    }

    signal settingSelected(int index)
}
