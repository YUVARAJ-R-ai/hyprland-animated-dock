pragma ComponentBehavior: Bound
import QtQuick
import qs.core
import "suit.js" as S

// Iron Man's suit and Loki's horned leaves: pieces of metal, each drawn once into its own layer, then only moved
// (3D transforms from one clock). Closed and open it is still: nothing draws.
Item {
    id: suit

    required property string kit          // key of suit.js KITS
    required property real panelH
    property real wide: 0                 // how much further out each side is
    property real m: 0                    // 0 closed .. 1 open
    property real pu: 0                   // pulse
    property real level: -1               // 0..1 draws a ring around the heart
    readonly property bool horned: kit === "plates"
    readonly property var spec: S.KITS[kit]
    readonly property real floor: spec.top + panelH    // the panel's bottom edge
    readonly property real clock: m * spec.total
    readonly property var pieces: spec.build(panelH, wide).map(q => S.ready(q, (floor + 16) / 2, wide))
    readonly property real heart: floor - (horned ? 22 : 26)

    width: 720 + 2 * wide
    height: floor + 16

    component Core: ShaderEffect {
        property int part: 0
        property real value: 0
        property size size: Qt.size(width, height)
        property color tint: Theme.accent
        property vector4d l0
        property vector4d l1
        property vector4d l2
        property vector4d l3
        x: suit.width / 2 - width / 2
        y: suit.heart - height / 2
        width: 94
        height: 94
        fragmentShader: "shaders/core.frag.qsb"
    }
    component Plate: ShaderEffect {
        id: pl
        required property int index
        required property bool keep
        readonly property var q: suit.pieces[index]
        property real ro: q.ro
        property real hr: q.hr
        property int count: q.count
        property int metal: q.metal
        property int bolts: q.bolts
        property size size: Qt.size(q.w, q.h)
        property point org: Qt.point(q.x, q.y)
        property point hole: Qt.point(q.hole[0], q.hole[1])
        property vector4d p0: q.pts[0]
        property vector4d p1: q.pts[1]
        property vector4d p2: q.pts[2]
        property vector4d p3: q.pts[3]
        property vector4d p4: q.pts[4]
        property vector4d p5: q.pts[5]
        property vector4d p6: q.pts[6]
        property vector4d p7: q.pts[7]
        property vector4d p8: q.pts[8]
        property vector4d p9: q.pts[9]
        property vector4d p10: q.pts[10]
        property vector4d p11: q.pts[11]
        property vector4d b0: q.bolt
        z: keep ? 60 : index
        x: q.x
        y: q.y
        width: q.w
        height: q.h
        visible: q.keep === keep
        opacity: S.alpha(q, suit.clock)
        transform: Matrix4x4 { matrix: S.pose(pl.q, suit.clock) }
        fragmentShader: "shaders/plate.frag.qsb"
        layer.enabled: true
        layer.smooth: true
        layer.textureSize: Qt.size(Math.ceil(q.w * 1.25 * Screen.devicePixelRatio), Math.ceil(q.h * 1.25 * Screen.devicePixelRatio))
    }

    Repeater { model: suit.pieces.length; Plate { keep: false } }
    Core {   // light runs along the finished edge
        x: 0; y: 0
        width: suit.width; height: suit.height
        part: 5; z: 50
        visible: !suit.horned && opacity > 0 && value > 0
        readonly property real t: Math.max(0, Math.min(1, (suit.clock - 640) / 620))
        value: 1 - Math.pow(1 - Math.min(1, t / .6), 2)
        opacity: t < .6 ? 1 : 1 - (t - .6) / .4
        l0: Qt.vector4d(326 + suit.wide, suit.floor - 26, 226 + suit.wide, suit.floor - 26)
        l1: Qt.vector4d(150, suit.floor - 9, 95, suit.floor - 48)
        l2: Qt.vector4d(95, suit.spec.top + 40, 117, suit.spec.top + 15)
        l3: Qt.vector4d(268 + suit.wide, suit.spec.top + 15, 300 + suit.wide, suit.spec.top + 14)
    }
    Core {   // glow
        width: 300; height: 300
        part: 2; z: 51
        visible: opacity > 0
        opacity: Math.min(1, S.track([[0, .35], [173, 1], [648, .55], [907, 1], [1080, .5]], suit.clock) * (suit.horned ? .55 : 1) + suit.pu * .6)
        scale: S.track([[0, suit.m > 0 ? .8 : 1], [173, 1.25], [648, 1], [907, 1.4], [1080, 1]], suit.clock) + suit.pu * .3
    }
    Repeater { model: suit.pieces.length; Plate { keep: true } }
    Core {
        part: suit.horned ? 4 : 0; z: 100
        width: suit.horned ? 52 : 94; height: width
        scale: 1 + suit.pu * .06
        layer.enabled: true
        layer.textureSize: Qt.size(width * 2, height * 2)
    }
    Core {
        part: 1; z: 101
        visible: !suit.horned
        rotation: 252 * S.bez(.3, 0, .1, 1, suit.clock / 960)
        layer.enabled: true
        layer.smooth: true
        layer.textureSize: Qt.size(188, 188)
    }
    Core { width: suit.horned ? 78 : 112; height: width; part: 3; z: 102; value: suit.level; visible: suit.level >= 0 }
}
