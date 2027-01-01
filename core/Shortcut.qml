import QtQuick
import Quickshell.Hyprland

// A key bound in Hyprland: bind = MODS, KEY, global, hyprland-animated-dock:<name>
Item {
    id: s
    property string name: ""
    property string description: ""
    signal pressed()
    GlobalShortcut { appid: "hyprland-animated-dock"; name: s.name; description: s.description; onPressed: s.pressed() }
}
