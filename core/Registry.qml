pragma Singleton
import Quickshell
import Quickshell.Io
import QtQuick

Singleton {
    id: reg
    readonly property string root: Quickshell.shellDir
    Component { id: reader; FileView { blockLoading: true; printErrors: false } }
    function readJson(path) {   // -> { ok, value, error }
        const f = reader.createObject(reg, { path: path })
        try { return { ok: true, value: JSON.parse(f.text()), error: "" } } catch (e) { return { ok: false, value: undefined, error: path + ": " + e.message } } finally { f.destroy() }
    }
}
