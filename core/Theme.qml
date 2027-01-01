pragma Singleton
import QtQuick
import Quickshell
import Quickshell.Io

// Design tokens, taken from the world that is showing (core/Worlds.qml). Modules never hold colour values (R5).
Singleton {
    // Used until a world is loaded, and for any colour a world leaves out.
    readonly property var base: ({
        you: "#c8321f", agent: "#4cc3ff", ink: "#0e0c0b", panel: "#14110f", agentPanel: "#04101a", paper: "#e9e1cf", muted: "#8f8678",
        line: "#2a2622", amber: "#e0a030", accent: "#e0a030", hot: "#c8321f", hotFg: "#fff6e8", over: "#e9e1cf", ground: "#0e0c0b",
        drawing: "#e9e1cf", win: "#0e0c0b", winFg: "#e9e1cf", winAccent: "#e0a030", glass: "", wallpaper: ""
    })
    // The Ink world can follow Stylix (colors.json from the Nix module); every other world brings its own colours.
    readonly property var palette: {
        const p = Object.assign({}, base, Worlds.world.colors)
        if (Worlds.shown === "ink" && Worlds.mode === "dark") try {
            const c = JSON.parse(colorsFile.text())
            for (const k in p) if (typeof c[k] === "string") p[k] = c[k]
        } catch (e) { /* missing or invalid colors.json: keep the world's own */ }
        return p
    }

    // Meanings, the same in every world: `you` is warm, `agent` is cool (tools/os_rise_check/worlds.py enforces it).
    readonly property color you: palette.you
    readonly property color agent: palette.agent
    readonly property color abyss: palette.agentPanel   // ground of agents' panels
    readonly property color ink: palette.ink            // deepest panel ground (light in the parchment worlds)
    readonly property color panel: palette.panel
    readonly property color paper: palette.paper        // text on ink / panel / abyss
    readonly property color muted: palette.muted
    readonly property color line: palette.line
    readonly property color amber: palette.amber
    readonly property color accent: palette.accent      // decoration only, never a meaning
    readonly property color hot: palette.hot            // main button, with hotFg on it
    readonly property color hotFg: palette.hotFg
    readonly property color over: palette.over          // text straight on the cockpit's line drawing
    readonly property color ground: palette.ground      // the drawing's background and its lines
    readonly property color drawing: palette.drawing
    readonly property color shade: "#000000"            // shadows
    readonly property color wood: "#8d6b48"             // raven scroll rods
    readonly property color frost: "#d6e7f0"
    readonly property color ember: "#ff7a2f"

    // Form: corner radii [top-left, top-right, bottom-right, bottom-left] and which drawing each surface uses.
    readonly property int own: ({ square: 2, soft: 10, round: 22 })[Worlds.opts.corners] ?? -1   // the owner's choice (Settings, Worlds)
    readonly property int radius: own >= 0 ? own : Worlds.world.radius ?? 12
    readonly property var corners: own >= 0 ? [own, own, own, own] : Worlds.world.corners || [12, 12, 12, 12]
    readonly property string shape: Worlds.world.shape || "ink"
    readonly property string cockpit: Worlds.world.cockpit || "strokes"

    readonly property string glass: (Worlds.mode === "dark" && palette.glass) || Worlds.url("glass")   // blurred picture for panel grounds
    readonly property string wallpaper: palette.wallpaper                   // the Stylix image path, from colors.json

    readonly property string fontData: "JetBrains Mono"
    readonly property string fontKanji: "Noto Serif CJK JP"   // already installed: no extra disk
    readonly property string fontTitle: Worlds.world.fonts.title || "Cinzel"
    readonly property string fontRead: Worlds.world.fonts.read || fontKanji   // sentences, labels, buttons

    // Motion tokens in ms; rule R7 keeps them within 150-600.
    readonly property var motion: ({ fade: 150, snap: 250, slash: 280, whisper: 300, spark: 350, deflect: 400, weight: 380, swing: 420, unfurl: 450, materialize: 500, brush: 500, roll: 560, stamp: 600, pulse: 600 })
    // Cubic-bezier control points for Easing.BezierSpline.
    readonly property var ease: ({ snap: [0.2, 1.25, 0.3, 1, 1, 1], weight: [0.4, 0, 0.2, 1, 1, 1], out: [0.16, 1, 0.3, 1, 1, 1] })

    FileView { id: colorsFile; path: Quickshell.shellDir + "/colors.json"; blockLoading: true; printErrors: false }
}
