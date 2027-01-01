import QtQuick

// One picture and its map (red = nearness, green = line drawing). Two of these take turns, so the
// picture that just arrived is never loaded or uploaded a second time.
Item {
    id: slot

    property string wanted: ""          // "picture\ndepth map"; "" = empty
    readonly property string image: wanted.split("\n")[0]
    property bool shown: false          // drawn directly, only when shaders can't run
    readonly property alias pic: pic
    readonly property alias dep: dep
    readonly property bool failed: pic.status === Image.Error
    readonly property bool ready: image !== "" && (failed || pic.status === Image.Ready) && dep.status !== Image.Loading
    readonly property real asp: pic.implicitHeight > 0 ? pic.implicitWidth / pic.implicitHeight : 1.6

    function load(w) { const f = w.split("\n"); dep.source = f[1] || ""; pic.source = f[0]; wanted = w }

    Image { id: pic; anchors.fill: parent; scale: 1.03; fillMode: Image.PreserveAspectCrop; asynchronous: true; visible: slot.shown }
    Image { id: dep; asynchronous: true; visible: false }
}
