import QtQuick
import QtQuickUltralite.Extras
import NabangGUI

ColorizedImage {
    id: dotRoot

    property bool isCurrent
    width: 8
    height: 8

    source: "images/page-indicator.png"
    color: ColorStyle.greyDark1

    states: [
        State {
            name: "current"
            when: isCurrent
            PropertyChanges {
                target: dotRoot
                color: ColorStyle.greyMedium2
            }
        }
    ]
}
