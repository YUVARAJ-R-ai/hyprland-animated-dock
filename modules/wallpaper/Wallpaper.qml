import QtQuick
import Quickshell
import Quickshell.Wayland

// Background layer on every screen; below all windows.
Variants {
    model: Quickshell.screens
    PanelWindow {
        required property var modelData
        readonly property string moduleId: "wallpaper"
        screen: modelData
        anchors { top: true; bottom: true; left: true; right: true }
        exclusionMode: ExclusionMode.Ignore
        color: "transparent"
        WlrLayershell.layer: WlrLayer.Background
        WlrLayershell.namespace: "os-rise-wallpaper"
        WallContent { anchors.fill: parent }
    }
}
