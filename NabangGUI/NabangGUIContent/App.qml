import QtQuick
import NabangGUI

Window {
    width: mainScreen.width
    height: mainScreen.height

    visible: true
    title: "NabangGUI"

    Loader_LoginRegisterMenu {
        id: mainScreen
    }

}

