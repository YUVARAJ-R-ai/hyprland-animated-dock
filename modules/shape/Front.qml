import QtQuick
import qs.core

// The shapes made of one surface (ink wash, parchment, web, poster, soaking ink). The area is only as big as it must be:
// a strip at rest, the panel plus its margin while open, and a still picture (layer) once it stops moving.
ShaderEffect {
    id: fx

    required property string shape
    required property real panelH
    property real wide: 0
    required property real half           // half width of the small shape
    property real m: 0
    property real pu: 0
    readonly property bool big: m > 0
    property real sc: Screen.devicePixelRatio
    property size size: Qt.size(width, height)
    property int kind: ["wash", "parchment", "web", "poster", "ink"].indexOf(shape) + 1 || 5
    property vector4d r0: Qt.vector4d(1000 * sc, 34 * sc, half * sc, 21 * sc)
    property vector4d r1: Qt.vector4d(1000 * sc, (13 + panelH / 2) * sc, (290 + wide) * sc, panelH / 2 * sc)
    property color cInk: Theme.ink
    property color cPanel: Theme.panel
    property color cMark: Theme.hot
    property color cEdge: Theme.paper

    width: big ? 840 + 2 * wide : 2 * (half + 40)
    height: big ? panelH + 133 : 96
    layer.enabled: m === 0 || m === 1
    layer.textureSize: Qt.size(Math.ceil(width * sc), Math.ceil(height * sc))
    fragmentShader: Qt.resolvedUrl("shaders/front.frag.qsb")   // also right when another folder uses this
}
