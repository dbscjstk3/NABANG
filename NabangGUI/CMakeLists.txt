cmake_minimum_required(VERSION 3.21.1)

option(LINK_INSIGHT "Link Qt Insight Tracker library" ON)
option(BUILD_QDS_COMPONENTS "Build design studio components" ON)

# Specify cross-compilation toolchain for Jetson Nano (ARM64)
set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR aarch64)
set(CMAKE_C_COMPILER aarch64-linux-gnu-gcc)
set(CMAKE_CXX_COMPILER aarch64-linux-gnu-g++)
set(CMAKE_FIND_ROOT_PATH /usr/aarch64-linux-gnu)

# Qt path for ARM64 (adjust based on your WSL2 or Jetson Nano setup)
set(Qt6_DIR /usr/local/qt6-arm64/lib/cmake/Qt6)

project(NabangGUIApp LANGUAGES CXX)

set(CMAKE_AUTOMOC ON)
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(QT_QML_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/qml)
set(QML_IMPORT_PATH ${QT_QML_OUTPUT_DIRECTORY}
    CACHE STRING "Import paths for Qt Creator's code model"
    FORCE
)

find_package(Qt6 6.9 REQUIRED COMPONENTS Core Gui Widgets Qml Quick QuickTimeline ShaderTools Network)
qt_standard_project_setup()

include_directories(C:/Qt/6.9.1/msvc2022_64/include
                    C:/Qt/6.9.1/msvc2022_64/include/QtQml
                    C:/Qt/6.9.1/msvc2022_64/include/QtCore
                    C:/Qt/6.9.1/msvc2022_64/include/QtNetwork)

# Use wildcards to include all C++ files in App/
file(GLOB SOURCES
    "App/*.cpp"
    "App/*.h"
)

# Use wildcards for QML and image files
file(GLOB QML_FILES "NabangGUIContent/*.qml")
file(GLOB IMAGE_FILES "NabangGUIContent/images/*.png")

qt_add_executable(NabangGUIApp
    ${SOURCES}
)

qt_add_qml_module(NabangGUIApp
    URI NabangGUI
    VERSION 1.0
    QML_FILES ${QML_FILES}
    RESOURCES
        ${IMAGE_FILES}
        qtquickcontrols2.conf
    SOURCES ${SOURCES}
)

qt_add_qml_module(SmartThings
    URI SmartThings
    VERSION 1.0
    SOURCES
        Appsmartthingsclient.cpp
        App/smartthingsclient.h
)

target_link_libraries(NabangGUIApp PRIVATE Qt6::Core Qt6::Gui Qt6::Widgets Qt6::Qml Qt6::Quick Qt6::Network Qt6::QuickTimeline Qt6::ShaderTools)

if (BUILD_QDS_COMPONENTS)
    include(qmlcomponents OPTIONAL)
endif()

if (LINK_INSIGHT)
    include(insight OPTIONAL)
endif()

include(GNUInstallDirs)
install(TARGETS NabangGUIApp
    BUNDLE DESTINATION .
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_BINDIR}
)
