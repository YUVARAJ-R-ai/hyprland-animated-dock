pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Io
import Quickshell.Wayland
import qs.core
import "../modules/shape"

// A small dock: the time at rest; a click or the key (hyprland-animated-dock:toggle) opens it on your row of apps.
// The metal (Iron Man's suit, Loki's horns) or the one surface (ink, parchment, web, poster) comes from the theme.
PanelWindow {
    id: win
    readonly property string look: Theme.shape
    readonly property bool plated: look === "suit" || look === "plates"
    readonly property real half: look === "suit" ? 168 : 150
    readonly property real panelH: 250
    readonly property int ms: look === "suit" ? 1260 : look === "plates" ? 1000 : 660      // how long the pieces take (suit.js)
    readonly property var apps: DesktopEntries.applications.values.length ? Settings.module("dock").options.apps.map(id => DesktopEntries.heuristicLookup(id)).filter(a => a) : []   // the list arrives a moment after the start
    property bool open: false
    property real m: 0
    property bool words: false

    function toggle() { open = !open; words = false; move.to = open ? 1 : 0; move.duration = open ? ms : ms * .6; move.restart(); if (open) late.restart() }
    function start(app) { app.execute(); toggle() }

    anchors { top: true; bottom: true; left: true; right: true }
    exclusionMode: ExclusionMode.Ignore
    color: "transparent"
    mask: Region { item: win.open ? all : small }
    WlrLayershell.layer: WlrLayer.Top
    WlrLayershell.namespace: "hyprland-animated-dock"
    WlrLayershell.keyboardFocus: open ? WlrKeyboardFocus.Exclusive : WlrKeyboardFocus.None

    NumberAnimation { id: move; target: win; property: "m"; easing.type: win.plated ? Easing.Linear : Easing.InOutCubic }
    Timer { id: late; interval: win.ms / 2; onTriggered: win.words = win.open }
    SystemClock { id: clock; precision: SystemClock.Minutes }
    Shortcut { name: "toggle"; description: "Open or close the dock"; onPressed: win.toggle() }
    IpcHandler { target: "dock"; function toggle(): string { win.toggle(); return win.open ? "open" : "closed" } }

    component Words: Text { color: Theme.paper; font.family: Theme.fontTitle; font.pixelSize: 17; font.weight: Font.Medium }

    MouseArea {
        id: all
        anchors.fill: parent
        enabled: win.open
        focus: win.open
        onClicked: win.toggle()
        Keys.onEscapePressed: win.toggle()
    }
    Loader {
        active: win.plated
        x: win.width / 2 - width / 2; y: win.height - height + 3
        sourceComponent: Suit { kit: win.look; panelH: win.panelH; m: win.m }
    }
    Loader {
        active: !win.plated
        x: win.width / 2 - width / 2; y: win.height - height
        sourceComponent: Front { shape: win.look; panelH: win.panelH; half: win.half; m: win.m }
    }
    Item {   // at rest: words on both sides of the middle
        id: small
        x: win.width / 2 - win.half; y: win.height - 59
        width: 2 * win.half; height: 46
        Words { x: 32; anchors.verticalCenter: parent.verticalCenter; font.weight: Font.DemiBold; text: Qt.formatTime(clock.date, "h:mm") }
        Words { anchors { right: parent.right; rightMargin: 24; verticalCenter: parent.verticalCenter } font.pixelSize: 15; text: Qt.formatDate(clock.date, "ddd d MMM") }
        MouseArea { anchors.fill: parent; enabled: !win.open; cursorShape: Qt.PointingHandCursor; onClicked: win.toggle() }
    }
    Column {   // open
        x: win.width / 2 - width / 2; y: win.height - win.panelH + (win.look === "suit" ? 50 : 34)   // below the point of the gold plate
        spacing: 22
        opacity: win.words ? 1 : 0
        visible: opacity > 0
        Behavior on opacity { NumberAnimation { duration: Theme.motion.snap } }
        Words { anchors.horizontalCenter: parent.horizontalCenter; font.pixelSize: 26; text: Qt.formatDate(clock.date, "dddd d MMMM") }
        Row {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 20
            Repeater {
                model: win.apps
                Image {
                    id: app
                    required property var modelData
                    width: 52; height: 52
                    sourceSize: Qt.size(104, 104)
                    source: Quickshell.iconPath(modelData.icon, true)
                    scale: over.containsMouse ? 1.14 : 1
                    Behavior on scale { NumberAnimation { duration: Theme.motion.fade } }
                    Words { anchors.centerIn: parent; visible: app.status !== Image.Ready; text: app.modelData.name.slice(0, 2) }
                    MouseArea { id: over; anchors.fill: parent; hoverEnabled: true; onClicked: win.start(app.modelData) }
                }
            }
        }
    }
}
