#version 440
#extension GL_GOOGLE_include_directive : enable
// One plate of metal: a polygon with a bevel, studio light, scored line, worn edge, bolts and a soft shadow (from the mockup).
// Drawn once into a layer; afterwards only the plate's transform moves. metal: 0 red paint, 1 gold, 2 dark frame, 3 dark red inside,
// 4 green lacquer, 5 dark green inside.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float ro;
    float hr;
    int count;
    int metal;
    int bolts;
    vec2 size;
    vec2 org;
    vec2 hole;
    vec4 p0; vec4 p1; vec4 p2; vec4 p3; vec4 p4; vec4 p5; vec4 p6; vec4 p7; vec4 p8; vec4 p9; vec4 p10; vec4 p11;
    vec4 b0;
};
#include "common.glsl"
vec2 P[24];
float pl(vec2 p) {
    float d = dot(p - P[0], p - P[0]), s = 1.;
    for (int i = 0, j = count - 1; i < count; j = i, i++) {
        vec2 e = P[j] - P[i], w = p - P[i]; vec2 b = w - e * clamp(dot(w, e) / dot(e, e), 0., 1.); d = min(d, dot(b, b));
        bvec3 q = bvec3(p.y >= P[i].y, p.y < P[j].y, e.x * w.y > e.y * w.x); if (all(q) || all(not(q))) s = -s;
    }
    return s * sqrt(d);
}
float D(vec2 p) { float d = pl(p) - ro; if (hr > 0.) d = max(d, hr - length(p - hole)); return d; }
void main() {
    vec4 A[12] = vec4[12](p0, p1, p2, p3, p4, p5, p6, p7, p8, p9, p10, p11);
    for (int i = 0; i < 12; i++) { P[2 * i] = A[i].xy; P[2 * i + 1] = A[i].zw; }
    vec2 p = qt_TexCoord0 * size + org, g0 = org + size * .5; int c = metal; bool green = c > 3;
    float d = D(p), e = .6; vec2 gd = vec2(D(p + vec2(e, 0)) - D(p - vec2(e, 0)), D(p + vec2(0, e)) - D(p - vec2(0, e))) / (2. * e); float a = smoothstep(.5, -.5, d);
    float bw = c == 2 ? 3.5 : c == 5 ? 2.5 : 6.; float b = clamp(-d / bw, 0., 1.); vec2 cv = (p - g0) / vec2(150., 120.); vec3 nn = normalize(vec3(gd * (1. - b) * 1.25 + cv * .42, 1.)); vec3 r = reflect(vec3(0, 0, -1), nn); r.y = -r.y;
    vec2 q = rot(-.36) * vec2(r.x + (p.x - 360.) * .0016, r.y - (p.y - g0.y) * .0030); float hy = q.y - .20; float sb = smoothstep(-.015, .02, hy) * exp(-max(hy, 0.) * 5.2); float lo = smoothstep(-.12, 0., q.y + .32) * exp(-max(q.y + .32, 0.) * 10.);
    float key = max(dot(nn, normalize(vec3(-.45, -.75, .62))), 0.);
    vec3 pig = c == 0 ? vec3(.40, .010, .014) : c == 1 ? vec3(.80, .47, .14) : c == 2 ? vec3(.060, .064, .074) : c == 3 ? vec3(.060, .006, .010) : c == 4 ? vec3(.010, .150, .070) : vec3(.004, .030, .017);
    float br = .93 + .07 * vn(vec2(p.x * .6, p.y * 9.)); vec3 C;
    if (c == 1) C = pig * (.12 + .42 * key + sb * 1.35 + lo * .6) * br + vec3(1., .9, .7) * sb * .10;
    else if (c == 2) C = pig * (.55 + 1.1 * key) * br + vec3(.55, .62, .72) * sb * .16;
    else if (c == 3) C = pig * (.55 + .75 * key) + vec3(1., .55, .42) * sb * .022 + vec3(.5, .10, .08) * lo * .05;
    else if (c == 4) C = pig * (.16 + .95 * key) + vec3(.10, .62, .34) * sb * .32 + vec3(.95, 1., .85) * sb * .22 + vec3(.45, .9, .5) * lo * .08;
    else if (c == 5) C = pig * (.60 + .75 * key) + vec3(.45, 1., .66) * sb * .018 + vec3(.10, .5, .3) * lo * .04;
    else C = pig * (.16 + .95 * key) + vec3(.85, .12, .08) * sb * .42 + vec3(1., .88, .78) * sb * .30 + vec3(1., .45, .30) * lo * .10;
    // bevel glint, a scored line inside the edge, worn paint
    bool inside = c == 3 || c == 5;
    C += (c == 1 || green ? vec3(1., .85, .5) : vec3(1., .78, .66)) * (inside ? .035 : .42) * smoothstep(-2.4, -.6, d) * max(dot(-gd, vec2(.45, .85)), 0.); C *= 1. - (inside ? .2 : .45) * smoothstep(-2.2, 0., d) * max(dot(gd, vec2(.35, .9)), 0.);
    if (c < 2) {
        float gr = abs(d + 10.); C *= 1. - .62 * smoothstep(1.2, .3, gr); C += vec3(1., .7, .5) * .10 * smoothstep(1., .2, abs(d + 11.4));
        float wr = smoothstep(.74, .92, vn(p * .22) * .7 + vn(p * .7) * .3) * smoothstep(-3.2, -.8, d); C = mix(C, vec3(.50, .44, .42), wr * .4);
    }
    if (c == 4) C = mix(C, vec3(.80, .52, .16) * (.35 + .8 * key + sb), smoothstep(1.5, .5, abs(d + 4.6)));   // inlaid gold
    if (c == 5) C = mix(C, vec3(.42, .27, .08), smoothstep(.9, .2, abs(d + 1.4)) * .38);
    if (c == 2) { vec2 k = mod(p, vec2(22., 13.)) - vec2(11., 6.5); C *= 1. - .45 * smoothstep(.9, .2, abs(max(abs(k.x) - 8., abs(k.y) - 3.4))); }
    for (int i = 0; i < bolts; i++) {
        vec2 z = p - (i == 0 ? b0.xy : b0.zw); float l = length(z); C = mix(C, vec3(.012), smoothstep(5., 4.2, l)); vec2 hz = abs(rot(.5) * z); float hx = max(hz.x * .866 + hz.y * .5, hz.y) - 3.;
        C = mix(C, vec3(.46, .44, .44) * (.55 + .55 * clamp(-z.y * .25 + .5, 0., 1.)), smoothstep(.4, -.4, hx)); C *= 1. - .75 * smoothstep(1.3, .7, l);
    }
    C = C * (2.51 * C + .03) / (C * (2.43 * C + .59) + .14); C = pow(C, vec3(1. / 2.2));
    float sh = .55 * exp(-max(D(p - vec2(0., 4.)), 0.) / 5.5); if (hr > 0. && length(p - hole) < hr) sh *= .4;
    fragColor = vec4(C * a, a + sh * (1. - a)) * qt_Opacity;
}
