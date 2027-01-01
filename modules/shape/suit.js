.pragma library
// The plated shapes: which pieces of metal there are and how each one moves (suit: ported from the approved mockup).
// A piece: p outline (y down, 720 wide), c metal (plate.frag), b bolts, o pivot, f how it starts (CSS-like transform list),
// d delay and t duration in ms, keep = always there. T is the panel's top edge, X its bottom edge, CX the middle.
var CX = 360;
var KITS = {
    suit:   { top: 44, half: 168, total: 1260, build: suit },
    plates: { top: 84, half: 150, total: 1000, build: horns }
};
var TILT = "translateZ(320px) ";

function mirror(q) {
    var m = Object.assign({}, q);
    m.p = q.p.map(function (a) { return [720 - a[0], a[1]]; }).reverse();
    m.b = q.b && q.b.map(function (a) { return [720 - a[0], a[1]]; });
    m.o = [720 - q.o[0], q.o[1]];
    m.f = q.f.replace(/(translateX|rotateY|rotateZ)\((-?)([\d.]+)/g, function (all, fn, sign, n) { return fn + "(" + (sign ? "" : "-") + n; });
    return m;
}

// wide: how far each side moves out. The middle, with the heart and its two plates, keeps its size.
function out(x, wide) { var d = x - CX, k = Math.max(0, Math.min(1, (Math.abs(d) - 168) / 22)); return x + (d < 0 ? -1 : 1) * wide * k; }
function placed(q, wide, stretch) {
    if (!wide) return q;
    function at(a) { return [(stretch ? out(a[0], wide) : a[0]) + wide, a[1]]; }
    var m = Object.assign({}, q);
    m.p = q.p.map(at); m.b = q.b && q.b.map(at); m.o = at(q.o); m.hole = q.hole && at(q.hole);
    return m;
}

function suit(h, wide) {
    var T = 44, X = T + h, top = T - 26, Q = [];
    function both(q) { Q.push(q, mirror(q)); }
    // a skeleton unfolds from the reactor: spine, two arms, two rails
    Q.push({ p: [[346, T + 2], [374, T + 2], [380, T + 30], [374, X - 40], [346, X - 40], [340, T + 30]], c: 2, o: [CX, X - 26], f: "scale(1,.06)", d: 0, t: 230 });
    var ex = 96, ey = T + 26, sx = 346, sy = X - 36, L = Math.hypot(ex - sx, ey - sy), nx = -(ey - sy) / L * 9, ny = (ex - sx) / L * 9;
    both({ p: [[sx + nx, sy + ny], [ex + nx, ey + ny], [ex - 26, ey - 6], [ex - 18, ey + 22], [ex - nx, ey - ny], [sx - nx, sy - ny]], c: 2, b: [[ex, ey], [sx - 14, sy - 12]], o: [sx, sy], f: "rotateZ(58deg) scale(.35)", d: 60, t: 300 });
    both({ p: [[62, T + 60], [84, T + 46], [96, T + 60], [96, X - 60], [140, X - 16], [330, X - 16], [330, X - 2], [126, X - 2], [66, X - 46]], c: 2, o: [330, X - 10], f: "translateX(150px) rotateZ(38deg) scale(.4)", d: 90, t: 320 });
    // dark under-plates behind the text: belly chevrons from the waist up, then the two chest plates
    var v = T + h * .60, ch = (X - 3 - v) / 2;
    for (var i = 1; i >= 0; i--) {
        var y = v + i * ch;
        both({ p: [[83, y - 26], [210, y - 12], [359, y + 22], [359, Math.min(X - 3, y + ch + 28)], [210, Math.min(X - 3, y + ch - 4)]].concat(i ? [[142, X - 3], [86, X - 46]] : [[83, y + ch - 18]]),
               c: 3, o: [359, y + ch], f: "translateY(46px) rotateX(-104deg)", d: 200 + (1 - i) * 70, t: 280 });
    }
    both({ p: [[83, T + 36], [108, T + 9], [359, T + 9], [359, v + 32], [214, v - 2], [83, v - 16]], c: 3, o: [359, v], f: TILT + "translateX(-190px) rotateY(78deg)", d: 330, t: 330 });
    Q.push({ p: [[340, T + 4], [380, T + 4], [372, T + 46], [360, T + 64], [348, T + 46]], c: 1, ro: 1, o: [CX, T], f: TILT + "translateY(-60px)", d: 600, t: 240 });
    // hips swing out of the reactor on a hinge
    both({ p: [[46, X - 74], [84, X - 92], [88, X - 46], [142, X - 6], [216, X - 6], [230, X + 12], [118, X + 12], [60, X - 28]], c: 0, b: [[74, X - 62], [196, X + 2]], o: [230, X + 4], f: "translateX(110px) rotateZ(64deg) scale(.55)", d: 110, t: 360 });
    both({ p: [[90, X - 78], [99, X - 72], [100, X - 50], [150, X - 13], [206, X - 13], [210, X - 5], [144, X - 5], [90, X - 44]], c: 1, ro: 1, o: [150, X - 10], f: "translateX(-46px) translateY(34px) rotateZ(-30deg)", d: 430, t: 260 });
    // ribs: overlapping slats that close like louvres, from the waist up
    var y0 = T + 92, y1 = X - 78, n = Math.max(1, Math.round((y1 - y0) / 46)), st = (y1 - y0) / n;
    for (i = n - 1; i >= 0; i--) {
        var r = y0 + i * st, ins = 10 * Math.sin((i + .6) / n * 2.4);
        both({ p: [[38 + ins, r + 6], [84, r - 12], [87, r + st - 8], [54 + ins, r + st + 10], [40 + ins, r + st - 3]], c: 0, o: [86, r + st / 2], f: "translateX(-64px) rotateY(-112deg) rotateZ(-14deg)", d: 200 + (n - 1 - i) * 70 * Math.min(1, 5 / n), t: 300 });
    }
    // shoulders come in from outside and turn into place
    both({ p: [[30, T + 84], [36, T + 16], [72, top - 8], [128, top - 14], [232, top - 4], [256, T - 8], [240, T + 12], [116, T + 12], [90, T + 36], [86, T + 88], [54, T + 106]], c: 0, b: [[56, T + 82], [104, T - 12]], o: [90, T + 20], f: TILT + "translateX(-150px) translateY(-90px) rotateZ(-52deg) rotateY(-60deg)", d: 400, t: 380 });
    both({ p: [[92, T + 42], [118, T + 17], [236, T + 17], [230, T + 24], [124, T + 24], [100, T + 47], [99, T + 84], [92, T + 88]], c: 1, ro: 1, o: [110, T + 20], f: "translateX(-40px) translateY(-34px)", d: 560, t: 230 });
    // collar drops in last and locks the halves together
    Q.push({ p: [[250, T - 30], [322, T - 42], [398, T - 42], [470, T - 30], [486, T - 6], [462, T + 14], [404, T + 8], [384, T + 26], [336, T + 26], [316, T + 8], [258, T + 14], [234, T - 6]], c: 1, b: [[262, T - 8], [458, T - 8]], o: [CX, T - 34], f: TILT + "translateY(-110px) rotateX(80deg)", d: 640, t: 300 });
    // always there: two plates that hold the reactor, with the time and the status on them
    both({ p: [[206, X - 45], [345, X - 45], [345, X - 5], [220, X - 5], [192, X - 23]], c: 0, hole: [CX, X - 26], hr: 43, keep: true, o: [CX, X - 21], f: "none", d: 0, t: 0 });
    return Q.map(function (q) { return placed(q, wide || 0, true); });
}

// A tapering horn along a cubic curve: `w` wide at the root, a point at the tip.
function horn(a, b, c, d, w, bulge) {
    var N = 11, l = [], r = [];
    for (var i = 0; i < N; i++) {
        var t = i / (N - 1), u = 1 - t;
        var x = u * u * u * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t * t * t * d[0], y = u * u * u * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t * t * t * d[1];
        var dx = u * u * (b[0] - a[0]) + 2 * u * t * (c[0] - b[0]) + t * t * (d[0] - c[0]), dy = u * u * (b[1] - a[1]) + 2 * u * t * (c[1] - b[1]) + t * t * (d[1] - c[1]);
        var k = Math.hypot(dx, dy) || 1, s = w / 2 * Math.pow(u, .62) * (1 + (bulge || 0) * Math.sin(t * Math.PI)) + .35;
        l.push([x - dy / k * s, y + dx / k * s]); r.unshift([x + dy / k * s, y - dx / k * s]);
    }
    return l.concat(r);
}

// Where a ray from c at `deg` (0 = up, 90 = right) leaves the panel's right half.
function edge(c, deg, R, T, B) {
    var a = deg * Math.PI / 180, dx = Math.sin(a), dy = -Math.cos(a), t = 1e9;
    if (dx > 1e-6) t = Math.min(t, (R - c[0]) / dx);
    if (dy < -1e-6) t = Math.min(t, (T - c[1]) / dy);
    if (dy > 1e-6) t = Math.min(t, (B - c[1]) / dy);
    return [c[0] + dx * t, c[1] + dy * t];
}

// Loki: green leaves fan out of the horned crest, gold horns close around them.
function horns(h, wide) {
    var W = wide || 0, T = 84, X = T + h, B = X - 2, R = 646 + W, top = T + 4, C = [CX, X - 22], Q = [];
    function both(q) { Q.push(q, mirror(q)); }
    var corner = Math.atan2(R - CX, C[1] - top) * 180 / Math.PI, N = 5, cuts = [0, corner * .36, corner * .74, corner + (90 - corner) * .34, corner + (90 - corner) * .72, 180];
    for (var i = N - 1; i >= 0; i--) {   // the widest leaf travels furthest, so it starts first and lies lowest
        var a0 = cuts[i] - (i ? .8 : 0), a1 = cuts[i + 1], p = [[C[0], C[1]], edge(C, a0, R, top, B)];
        if (a0 < corner && a1 > corner) p.push([R - 34, top], [R - 16, top + 5], [R - 5, top + 16], [R, top + 34]);
        if (a1 > 100) p.push([R, B - 78], [R - 9, B - 42], [R - 34, B - 15], [R - 76, B]);
        p.push(edge(C, a1, R, top, B));
        var mid = (a0 + Math.min(a1, 104)) / 2;
        both({ p: p, c: 5, ro: 1, o: C, f: "rotateZ(" + -(mid + 4 + i * 2) + "deg) rotateY(38deg) scale(.34)", d: 40 + (N - 1 - i) * 45, t: 420 });
    }
    // long horns sweep under the panel and up its sides
    both({ p: horn([404, X - 1], [560 + W * 1.35, X + 14], [664 + W * 1.06, X + 4], [655 + W, T + h * .30], 13, .25), c: 1, ro: .6, o: [404, X - 4], f: "rotateZ(-46deg) scale(.4)", d: 170, t: 430 });
    // shoulders of green lacquer over the top corners
    both({ p: [[470 + W * .5, T - 7], [604 + W, T - 9], [640 + W, T + 6], [660 + W, T + 40], [664 + W, T + 96], [650 + W, T + 128], [644 + W, T + 64], [630 + W, T + 28], [604 + W, T + 11], [500 + W * .5, T + 9]], c: 4, o: [650 + W, T + 30], f: TILT + "translateX(120px) translateY(-60px) rotateZ(44deg) rotateY(50deg)", d: 330, t: 380 });
    // the great horns rise behind the brow, and the brow locks them
    both({ p: horn([378, T + 1], [470 + W * .3, T + 22], [596 + W, T + 8], [588 + W, T - 74], 27, .12), c: 1, ro: .8, o: [378, T], f: "translateY(40px) rotateZ(62deg) scale(.3)", d: 430, t: 400 });
    both({ p: horn([376, T - 8], [404, T - 12], [430, T - 26], [432, T - 52], 13, .1), c: 1, ro: .6, o: [376, T - 6], f: "translateY(30px) rotateZ(50deg) scale(.3)", d: 520, t: 320 });
    Q.push({ p: [[CX, T - 34], [374, T - 20], [410, T - 14], [424, T], [402, T + 13], [378, T + 16], [CX, T + 42], [342, T + 16], [318, T + 13], [296, T], [310, T - 14], [346, T - 20]], c: 1, ro: 1.5, o: [CX, T - 20], f: TILT + "translateY(-90px) rotateX(80deg)", d: 600, t: 300 });
    Q.push({ p: [[CX, T - 18], [370, T - 4], [CX, T + 22], [350, T - 4]], c: 4, ro: 1, o: [CX, T], f: TILT + "translateY(-60px)", d: 660, t: 260 });
    // always there: two lacquer leaves with the time and the status, and the small crest that starts it all
    both({ p: [[366, X - 42], [480, X - 42], [500, X - 34], [510, X - 21], [500, X - 9], [480, X - 2], [366, X - 2]], c: 4, keep: true, o: C, f: "none", d: 0, t: 0 });
    both({ p: horn([370, X - 18], [402, X - 20], [420, X - 38], [408, X - 66], 13, .15), c: 1, ro: .6, keep: true, o: C, f: "none", d: 0, t: 0 });
    return Q.map(function (q) { return placed(q, W, false); });
}

// ---- motion ----
function bez(x1, y1, x2, y2, x) {
    if (x <= 0) return 0;
    if (x >= 1) return 1;
    var lo = 0, hi = 1, t = x;
    for (var i = 0; i < 14; i++) {
        var u = 1 - t, v = 3 * u * u * t * x1 + 3 * u * t * t * x2 + t * t * t;
        if (Math.abs(v - x) < 5e-4) break;
        if (v < x) lo = t; else hi = t;
        t = (lo + hi) / 2;
    }
    return 3 * (1 - t) * (1 - t) * t * y1 + 3 * (1 - t) * t * t * y2 + t * t * t;
}

// "translateX(-64px) scale(.35)" -> [[name, [numbers], hasUnit]]
function parse(f) {
    var out = [], re = /(\w+)\(([^)]*)\)/g, m;
    while ((m = re.exec(f)) !== null) out.push([m[1], m[2].split(",").map(parseFloat), /deg|px/.test(m[2])]);
    return out;
}

function mul(a, b) {
    var o = new Array(16);
    for (var r = 0; r < 4; r++) for (var c = 0; c < 4; c++) o[r * 4 + c] = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] + a[r * 4 + 2] * b[8 + c] + a[r * 4 + 3] * b[12 + c];
    return o;
}
function shift(x, y, z) { return [1, 0, 0, x, 0, 1, 0, y, 0, 0, 1, z || 0, 0, 0, 0, 1]; }
function step(fn, v, k) {   // one transform at strength k (0 = identity)
    if (fn === "scale") { var sx = 1 + (v[0] - 1) * k, sy = 1 + ((v.length > 1 ? v[1] : v[0]) - 1) * k; return [sx, 0, 0, 0, 0, sy, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; }
    var n = v[0] * k;
    if (fn === "translateX") return shift(n, 0);
    if (fn === "translateY") return shift(0, n);
    if (fn === "translateZ") return shift(0, 0, n);
    var a = n * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
    if (fn === "rotateX") return [1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0, 0, 0, 0, 1];
    if (fn === "rotateY") return [c, 0, s, 0, 0, 1, 0, 0, -s, 0, c, 0, 0, 0, 0, 1];
    return [c, -s, 0, 0, s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
}

// Everything one plate needs to be drawn and moved. `eyeY` is where the camera looks.
function ready(q, eyeY, wide) {
    var M = 16, xs = q.p.map(function (a) { return a[0]; }), ys = q.p.map(function (a) { return a[1]; });
    var x = Math.min.apply(null, xs) - M, y = Math.min.apply(null, ys) - M, pts = [];
    for (var i = 0; i < 12; i++) { var a = q.p[2 * i] || [0, 0], b = q.p[2 * i + 1] || [0, 0]; pts.push(Qt.vector4d(a[0], a[1], b[0], b[1])); }
    var bo = q.b || [];
    return { x: x, y: y, w: Math.max.apply(null, xs) + M - x, h: Math.max.apply(null, ys) + M - y, pts: pts, count: q.p.length, metal: q.c, ro: q.ro === undefined ? 2 : q.ro,
             bolts: bo.length, bolt: bo.length ? Qt.vector4d(bo[0][0], bo[0][1], bo[1][0], bo[1][1]) : Qt.vector4d(0, 0, 0, 0), hole: q.hole || [0, 0], hr: q.hr || 0,
             keep: !!q.keep, d: q.d, t: q.t, list: parse(q.f), o: q.o, eye: eyeY, cx: CX + (wide || 0) };
}

// 0..1 of the plate's own movement at `clock` ms.
function along(q, clock) { return q.keep ? 1 : q.t ? Math.max(0, Math.min(1, (clock - q.d) / q.t)) : 1; }
function alpha(q, clock) { return q.keep ? 1 : Math.min(1, bez(.45, 0, .15, 1, along(q, clock)) / .24); }

var STILL = null;
// The plate's transform at `clock` ms: from f, easing to its place by 80%, then a tiny settle as it locks.
function pose(q, clock) {
    if (!STILL) STILL = Qt.matrix4x4();
    var raw = along(q, clock);
    if (raw >= 1) return STILL;
    var e = bez(.45, 0, .15, 1, raw), m;
    if (e < .80) {
        m = shift(q.o[0], q.o[1]);
        q.list.forEach(function (s) {
            var k = s[2] ? (e < .24 ? 1 - .38 * e / .24 : .62 * (1 - (e - .24) / .56)) : e < .24 ? 1 : 1 - (e - .24) / .56;
            m = mul(m, step(s[0], s[1], k));
        });
    } else {
        var u = e < .88 ? (e - .80) / .08 : 1 - (e - .88) / .12, z = 1 - .008 * u;
        m = mul(shift(q.o[0], q.o[1] + 1.5 * u), [z, 0, 0, 0, 0, z, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
    }
    m = mul(m, shift(-q.o[0], -q.o[1]));
    // a camera 1000 px away, then flat again: the scene graph must not see depth
    m = mul(mul(shift(q.cx, q.eye), [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, -1 / 1000, 1]), mul(shift(-q.cx, -q.eye), m));
    m = mul(shift(-q.x, -q.y), mul(m, shift(q.x, q.y)));
    return Qt.matrix4x4(m[0], m[1], 0, m[3], m[4], m[5], 0, m[7], 0, 0, 1, 0, m[12], m[13], 0, m[15]);
}

function track(points, t) {   // [[t, v]...] straight between points
    for (var i = 1; i < points.length; i++) if (t <= points[i][0]) {
        var a = points[i - 1], b = points[i];
        return a[1] + (b[1] - a[1]) * Math.max(0, (t - a[0]) / (b[0] - a[0]));
    }
    return points[points.length - 1][1];
}
