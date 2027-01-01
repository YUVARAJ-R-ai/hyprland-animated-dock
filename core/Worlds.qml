pragma Singleton
import QtQuick
import Quickshell

// Which world (theme) is on. A switch has two steps, so nothing changes before the new picture shows:
//   target / targetPicture  what the owner chose (settings)
//   shown  / picture        what Theme uses; follows on commit(), which the wallpaper calls mid-transition.
// Every world has a dark and a light version (world.json: "dark" and "light" say what differs from the rest).
// Built-in worlds ship in shell/worlds; the owner's personal ones live in `dir` and never in the repo.
Singleton {
    id: root

    readonly property string dir: Quickshell.env("OS_RISE_WORLDS")
        || ((Quickshell.env("XDG_DATA_HOME") || (Quickshell.env("HOME") + "/.local/share")) + "/os-rise/worlds")
    property var worlds: ({})          // id -> world.json content + { base: folder }
    property var ids: []
    readonly property var opts: (Settings.module("world") || { options: {} }).options
    readonly property string target: !Settings.safeMode && worlds[opts.current] ? opts.current : "ink"
    readonly property int targetPicture: Settings.safeMode ? 0 : Math.max(0, opts.picture || 0) % count(target)

    readonly property string targetMode: opts.mode === "light" && !Settings.safeMode ? "light" : "dark"

    property string shown: "ink"
    property string mode: "dark"       // of the world on screen
    property int picture: 0
    property bool started: false
    readonly property var world: at(shown, mode) || { colors: {}, fonts: {}, corners: [12, 12, 12, 12], pictures: [], base: "" }
    readonly property bool switching: started && (shown !== target || picture !== targetPicture || mode !== targetMode)

    signal committed(string id)        // the new world is now in Theme

    // A world by day or by night; the rules are the same as in services/themes/worldcheck.py.
    function at(id, mode) {
        const w = worlds[id], m = w && w[mode]
        return m ? Object.assign({}, w, { colors: Object.assign({}, w.colors, m.colors), pictures: m.pictures && m.pictures.length ? m.pictures : w.pictures }) : w
    }
    function count(id) { return worlds[id] ? worlds[id].pictures.length : 1 }
    // file:// URL of a picture part ("image", "depth", "glass") in any world, in the chosen mode unless told otherwise.
    function pictureUrl(id, index, part, mode) {
        const w = at(id, mode || targetMode), p = w && w.pictures[index % w.pictures.length]
        return p ? "file://" + w.base + "/" + p[part] : ""
    }
    function url(part) { return pictureUrl(shown, picture, part, mode) }

    function commit() {
        fallback.stop()
        if (!switching) return
        shown = target
        picture = targetPicture
        mode = targetMode
        committed(shown)
    }

    function choose(id, index) { return !!worlds[id] && save({ current: id, picture: index || 0 }) }
    function setMode(m) { return (m === "dark" || m === "light") && save({ mode: m }) }
    function flip() { return setMode(targetMode === "dark" ? "light" : "dark") }
    function save(change) {
        const u = JSON.parse(JSON.stringify(Settings.user || {}))
        u.modules = u.modules || {}
        u.modules.world = u.modules.world || {}
        u.modules.world.options = Object.assign({}, u.modules.world.options, change)
        return Settings.save(u)
    }
    function next() { return choose(ids[(ids.indexOf(target) + 1) % ids.length], 0) }
    function nextPicture() { return choose(target, (targetPicture + 1) % count(target)) }

    function start() {   // the first world appears at once, without a transition
        if (started || !Settings.ready) return
        shown = target
        picture = targetPicture
        mode = targetMode
        started = true
    }
    Connections { target: Settings; function onReadyChanged() { root.start() } }
    onSwitchingChanged: if (switching) fallback.restart()
    // If no wallpaper commits the switch (module off or failed), it still happens.
    Timer { id: fallback; interval: 4000; onTriggered: root.commit() }

    function load() {
        const all = {}, order = []
        ;[Registry.root + "/worlds", dir].forEach(base => {
            const list = Registry.readJson(base + "/index.json")
            if (!list.ok || !Array.isArray(list.value)) return
            list.value.forEach(id => {
                const r = Registry.readJson(base + "/" + id + "/world.json"), w = r.value
                if (!r.ok || !w || w.id !== id || w.format !== 1 || !w.colors || !w.fonts || !Array.isArray(w.pictures) || !w.pictures.length) {
                    Log.warn("worlds", "skipped " + id + ": " + (r.error || "not a valid world"))
                    return
                }
                all[id] = Object.assign({}, w, { base: base + "/" + id })
                if (order.indexOf(id) < 0) order.push(id)
            })
        })
        worlds = all
        ids = order
    }
    Component.onCompleted: { load(); start() }

    Instantiator {   // a world's own fonts, loaded from its folder: nothing to install
        model: root.world.fonts.files || []
        FontLoader { required property string modelData; source: "file://" + root.world.base + "/" + modelData }
    }
}
