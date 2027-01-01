pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// The same file tools/os-rise-theme writes, so `os-rise-theme use <world>` changes the dock and the wallpaper at once.
Singleton {
    id: root
    readonly property string path: Quickshell.env("OS_RISE_SETTINGS") || (Quickshell.env("XDG_CONFIG_HOME") || Quickshell.env("HOME") + "/.config") + "/os-rise/settings.json"
    readonly property bool safeMode: false
    property bool ready: false
    property var user: ({})
    readonly property var defaults: ({
        world: { current: "ink", picture: 0, mode: "dark", corners: "" }, wallpaper: { image: "", parallax: true, depthMap: "", strength: 12, video: "" },
        dock: { apps: ["kitty", "firefox", "thunar", "code", "spotify"] }
    })
    function module(id) { return { enabled: true, variant: "", options: Object.assign({}, defaults[id], (((user || {}).modules || {})[id] || {}).options) } }
    function save(next) { user = next; file.setText(JSON.stringify(next, null, 2) + "\n"); return true }
    FileView {
        id: file
        path: root.path
        watchChanges: true
        atomicWrites: true
        printErrors: false
        onFileChanged: reload()
        onLoaded: { try { root.user = JSON.parse(text()) } catch (e) { Log.warn("settings", e.message) } root.ready = true }
        onLoadFailed: root.ready = true
    }
}
