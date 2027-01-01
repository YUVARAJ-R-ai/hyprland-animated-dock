pragma ComponentBehavior: Bound
import QtQuick
import Quickshell.Io
import qs.core
import qs.services.hypr

// The world's picture with depth parallax (spec 5.5, 5.8.4), and the scene that plays when the world or
// picture changes. The new picture loads first; Worlds.commit() is called inside the scene, at the moment
// the new picture takes over, so menus change with it. At rest one still quad is drawn and nothing runs.
Item {
    id: root

    readonly property string moduleId: "wallpaper"
    readonly property var opts: (Settings.module(moduleId) || { options: {} }).options
    readonly property bool painted: !opts.image && !video   // the world's own picture
    readonly property string video: opts.video || ""
    readonly property string image: opts.image || Worlds.url("image")
    // Picture and depth map in one value, so a change never pairs a new picture with the old map.
    readonly property string wanted: video ? "" : opts.image ? url(opts.image) + "\n" + url(opts.depthMap)
        : Worlds.pictureUrl(Worlds.target, Worlds.targetPicture, "image") + "\n" + (url(opts.depthMap) || Worlds.pictureUrl(Worlds.target, Worlds.targetPicture, "depth"))
    readonly property real strength: opts.parallax === false ? 0 : (opts.strength === undefined ? 12 : opts.strength) / 1000
    readonly property bool shaderOk: fx.status === ShaderEffect.Compiled
    property real offX: offsetFor(Hypr.focusedWorkspaceId)
    Behavior on offX { NumberAnimation { duration: Theme.motion.roll; easing.type: Easing.BezierSpline; easing.bezierCurve: Theme.ease.weight } }

    // Scene lengths, and the moment inside each when the menus change (ms, from the approved mockup).
    readonly property var length: ({ assemble: 1500, cuts: 2700, burn: 1800, drawn: 2300, web: 1700, wave: 1700, wash: 2000 })
    readonly property var late: ({ assemble: 60, cuts: 900, burn: 40, drawn: 120, web: 300, wave: 520, wash: 700 })
    property bool second: false                                // which slot is on screen
    readonly property PictureSlot now: second ? s1 : s0
    readonly property PictureSlot next: second ? s0 : s1
    property string kind: ""                                   // the scene that is playing; "" = at rest
    property bool nowPainted: false
    property real p: 0

    function offsetFor(id) { return id > 0 ? (((id - 1) % 5) - 2) * strength : 0 }
    function url(f) { return !f ? "" : (f.indexOf("://") !== -1 ? f : "file://" + f) }

    onWantedChanged: sync()
    Component.onCompleted: sync()
    // With the owner's own image or video on, a world changes without a scene.
    Connections { target: Worlds; function onSwitchingChanged() { if (Worlds.switching && !root.painted) Qt.callLater(Worlds.commit) } }

    // Bring the screen to `wanted`. The last choice always wins: a scene in progress just ends quickly.
    function sync() {
        if (kind) { if (next.wanted !== wanted) { hurry.from = p; run.stop(); hurry.restart() } return }
        if (!wanted) { s0.load(""); s1.load(""); Worlds.commit(); return }
        if (now.wanted === wanted) { next.load(""); Worlds.commit(); return }
        next.load(wanted)
        begin()
    }
    function begin() {
        if (kind || !next.ready) return
        const k = (Worlds.worlds[Worlds.target] || {}).transition
        if (next.failed) { Log.warn("wallpaper", "could not load " + next.image); Worlds.commit(); return }
        if (!now.ready || !nowPainted || !painted || !shaderOk) { settle(); return }
        p = 0
        kind = length[k] ? k : "wash"
        arm.start()
    }
    function settle() {   // the new picture is the wallpaper; the old one leaves memory
        run.stop(); hurry.stop(); arm.stop()
        second = !second
        nowPainted = painted
        kind = ""
        next.load("")
        sync()
    }
    onPChanged: if (kind && next.wanted === wanted && p * length[kind] >= late[kind]) Worlds.commit()

    // No picture yet: draw nothing, so whatever is below shows.
    Rectangle { anchors.fill: parent; color: Theme.ink; visible: root.now.ready || root.video !== "" }
    PictureSlot { id: s0; anchors.fill: parent; shown: !root.second && !fx.visible && !root.kind; onReadyChanged: if (root.second) root.begin() }
    PictureSlot { id: s1; anchors.fill: parent; shown: root.second && !fx.visible && !root.kind; onReadyChanged: if (!root.second) root.begin() }
    ShaderEffect {
        id: fx
        anchors.fill: parent
        visible: root.now.ready && !root.kind && root.shaderOk
        property var source: root.now.pic
        property var depthMap: useDepth ? root.now.dep : root.now.pic
        property real useDepth: root.now.dep.status === Image.Ready ? 1 : 0
        property size size: Qt.size(width, height)
        property point offset: Qt.point(root.offX, 0)
        property real asp: root.now.asp
        fragmentShader: "shaders/parallax.frag.qsb"
    }
    Loader {
        anchors.fill: parent
        active: root.kind !== ""
        sourceComponent: ShaderEffect {
            property real p: root.p
            property size size: Qt.size(width * Screen.devicePixelRatio, height * Screen.devicePixelRatio)
            property point offset: Qt.point(root.offX, 0)
            property var picA: root.now.pic
            property var depA: root.now.dep
            property var picB: root.next.pic
            property var depB: root.next.dep
            property real aspA: root.now.asp
            property real aspB: root.next.asp
            fragmentShader: "shaders/" + root.kind + ".frag.qsb"
            onStatusChanged: if (status === ShaderEffect.Error) Qt.callLater(root.settle)
        }
    }
    // The scene is drawn still for two frames first, so uploading pictures never eats its beginning.
    // rule-exception: R4 three frames, then it stops
    FrameAnimation { id: arm; onTriggered: if (currentFrame > 2) { stop(); run.restart() } }
    // rule-exception: R7 the approved scenes last 1.5-2.7 s; one-shot
    NumberAnimation { id: run; target: root; property: "p"; from: 0; to: 1; duration: root.length[root.kind] || 1500; onFinished: root.settle() }
    NumberAnimation { id: hurry; target: root; property: "p"; to: 1; duration: Theme.motion.snap; onFinished: root.settle() }

    Process {   // video wallpaper: mpvpaper pauses itself when hidden (-p)
        running: root.video !== ""
        command: ["mpvpaper", "-p", "-o", "no-audio loop", "*", root.video]
    }
}
