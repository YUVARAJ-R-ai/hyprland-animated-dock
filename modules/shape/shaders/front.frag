#version 440
#extension GL_GOOGLE_include_directive : enable
// The living shape in one piece: r0 = the small shape at rest, r1 = the open panel (centre, half size), m = 0..1 between them.
// kind 1 ink wash (Sekiro), 2 parchment (Thrones), 3 web (Spider-Man), 4 wanted poster (One Piece), 5 soaking ink (Ink).
// Ported from the approved mockup; pixels count from the bottom centre, y up, so the grain stays put when the area grows.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float m;
    float pu;
    float sc;
    vec4 r0;
    vec4 r1;
    vec2 size;
    int kind;
    vec4 cInk;
    vec4 cPanel;
    vec4 cMark;
    vec4 cEdge;
};
#include "common.glsl"
float rb(vec2 p, vec2 h, float r) { vec2 q = abs(p) - h + r; return length(max(q, 0.)) + min(max(q.x, q.y), 0.) - r; }

bool night() { return dot(cPanel.rgb, vec3(.3, .6, .1)) < .4; }   // dark paper

vec4 wash(vec2 p, vec2 h0) {
    vec4 o; float e = eo(m); vec2 c = mix(r0.xy, r1.xy, e), h = mix(h0, r1.zw, e); float wb = sin(clamp(m, 0., 1.) * 3.1416);
    float n = fbm(p / (46. * sc)) - .47, n2 = fbm(p / (9. * sc) + 9.) - .47;
    float d = rb(p - c, h, min(h.y, mix(21., 30., e) * sc)) + n * (6. + wb * 120.) * sc + n2 * (4. + wb * 16.) * sc;
    float a = smoothstep(1.2 * sc, -1.2 * sc, d); float hal = .30 * exp(-max(d, 0.) / (5. * sc)) * (.5 + n2);
    vec3 k = vec3(.082, .074, .074) + .030 * (fbm(p / (120. * sc) + 2.) - .4); k *= 1. - .5 * exp(min(d, 0.) / (9. * sc));
    o = pm(k, max(a * .985, clamp(hal, 0., 1.)));
    if (m > 0. && m < 1.) for (int i = 0; i < 9; i++) {   // drops thrown off the brush
        float f = float(i); float an = .25 + 2.65 * h1(vec2(f, 2.));
        vec2 z = r0.xy + vec2(cos(an) * 1.5, sin(an)) * (60. + 200. * h1(vec2(f, 5.))) * sc * eo(m * 1.6);
        float s = (2. + 7. * h1(vec2(f, 8.))) * sc * sin(clamp(m * 1.15, 0., 1.) * 3.14);
        o = over(o, pm(vec3(.08), smoothstep(1., -1., length(p - z) - s) * step(.01, m)));
    }
    float s = length(p - vec2(r0.x - r0.z + 14. * sc, r0.y)) - (4.6 + 3. * pu) * sc + n2 * 2.;
    return over(o, pm(vec3(.80, .17, .09), smoothstep(.8, -.8, s)));
}

vec4 parchment(vec2 p, vec2 h0) {
    vec4 o; float a = eo(m / .42), b = eo((m - .20) / .80);
    float hw = mix(h0.x, r1.z, a), bot = r0.y - r0.w, top = mix(r0.y + h0.y, r1.y + r1.w, b); float cy = (bot + top) * .5, hh = (top - bot) * .5; vec2 l = p - vec2(r0.x, cy);
    float dk = (fbm(vec2(p.y / (7. * sc), sign(l.x) * 4.)) - .47) * 6. * sc; float d = rb(l + vec2(sign(l.x) * dk, 0.), vec2(hw, hh), mix(12., 5., a) * sc);
    o = pm(vec3(0), .50 * exp(-max(rb(l + vec2(0, 5. * sc), vec2(hw, hh), 10. * sc), 0.) / (13. * sc)));
    float t = fbm(p / (90. * sc)), t2 = fbm(p * vec2(1., 3.) / (7. * sc));
    vec3 c = mix(cInk.rgb * .93, cPanel.rgb, t) * (.93 + .14 * t2); c *= 1. - .40 * exp(min(d, 0.) / (15. * sc));
    o = over(o, pm(c, smoothstep(.8, -.8, d)));
    float rl = 13. * sc * smoothstep(.0, .25, m);
    if (rl > .5) {   // the rolled top
        float v = (p.y - (top - rl * .2)) / rl; float rd = rb(p - vec2(r0.x, top - rl * .2), vec2(hw + 7. * sc, rl), 4. * sc);
        if (p.y < top) o.rgb *= 1. - .45 * exp(-abs(p.y - (top - rl * 1.2)) / (9. * sc)) * step(v, -1.) * step(abs(l.x), hw);
        float lt = sqrt(max(0., 1. - v * v)); o = over(o, pm(cPanel.rgb * vec3(.955, .895, .79) * (.42 + .62 * lt + .12 * v) * (.95 + .1 * t2), smoothstep(.8, -.8, rd)));
    }
    vec2 w = p - vec2(r0.x - r0.z + 25. * sc, r0.y); float an = atan(w.y, w.x + 1e-4); float r = length(w);   // wax seal
    float rr = (15.5 + 1.3 * sin(an * 3. + 1.) + .9 * sin(an * 7.) + 2. * pu) * sc; float sd = r - rr; vec3 wx = vec3(.50, .055, .045);
    float ri = smoothstep(3. * sc, 0., abs(r - 11. * sc)); float lit = dot(normalize(w + .001), vec2(-.6, .8)); wx *= .80 + .40 * lit * smoothstep(8. * sc, 15. * sc, r) - .32 * ri * lit + .10;
    float tr = max(max(abs(w.x) - 5. * sc, abs(w.y) - 5.6 * sc), -max(abs(mod(w.x + 1.7 * sc, 3.4 * sc) - 1.7 * sc) - 1.1 * sc, -(w.y - 2.6 * sc)));
    wx *= 1. - .45 * smoothstep(.7, -.7, tr); o.rgb *= 1. - .35 * exp(-max(sd, 0.) / (3. * sc)) * step(.5, o.a);
    return over(o, pm(wx, smoothstep(.8, -.8, sd)));
}

vec4 web(vec2 p, vec2 h0) {   // lines shoot to the corners, the panel fills between them
    float d = rb(p - r0.xy, h0, h0.y); vec4 o = pm(vec3(0), .45 * exp(-max(d, 0.) / (11. * sc)));
    float f = eo((m - .22) / .78); vec2 c = mix(r0.xy, r1.xy, f), h = mix(h0, r1.zw, f); vec2 l = p - c; float bow = (1. - f) * 28. * sc;
    float e = rb(l, h, mix(h0.y, 30. * sc, f)) + bow * max(1. - pow(abs(l.x) / h.x, 2.), 0.) * step(0., l.y) * step(.02, m);
    vec3 k = mix(vec3(.035, .050, .135), vec3(.065, .085, .215), clamp((l.y / h.y) * .5 + .5, 0., 1.)); k = mix(k, vec3(.62, .05, .12), smoothstep(3.4 * sc, 2.2 * sc, abs(e + 1.6 * sc)));
    if (m > .01) for (int cx = 0; cx < 2; cx++) {
        vec2 cn = r1.xy + vec2(cx == 0 ? -1. : 1., 1.) * r1.zw; vec2 z = p - cn; float rr = length(z) / sc; float a = atan(-z.y, cx == 0 ? z.x : -z.x) / 1.5708 * 5.;
        float cf = fract(a); float sag = rr * (1. + .10 * sin(cf * 3.1416));
        float w = max(smoothstep(1.3, .5, min(cf, 1. - cf) * .314 * rr), smoothstep(1.2, .4, abs(mod(sag, 17.) - 8.5))) * smoothstep(92., 25., rr); k = mix(k, vec3(.80, .86, 1.), w * .55 * f);
    }
    o = over(o, pm(k, smoothstep(.7, -.7, m > .01 ? e : min(e, d))));
    if (m <= .01) o = over(o, pm(k, smoothstep(.7, -.7, d)));
    float g = eo(m / .30) * (1. - smoothstep(.75, 1., m));
    if (g > 0.) for (int i = 0; i < 5; i++) {
        vec2 b = r1.xy + vec2(-1. + .5 * float(i), 1.) * r1.zw; vec2 v = (b - r0.xy) * eo(m / .30); float hh = clamp(dot(p - r0.xy, v) / max(dot(v, v), 1.), 0., 1.);
        o = over(o, pm(vec3(.95, .97, 1.), smoothstep(1.7 * sc, .7 * sc, length(p - r0.xy - v * hh)) * (1. - smoothstep(.7, 1., m))));
    }
    vec2 q = (p - vec2(r0.x - r0.z + 23. * sc, r0.y)) / sc; q.x = abs(q.x); float ey = max(length(q - vec2(-2.6, 2.2)) - 10.4, length(q - vec2(9.4, -3.6)) - 10.6);
    return over(o, pm(vec3(1.), smoothstep(.6, -.6, ey - pu) * step(1., q.x)));
}

vec4 poster(vec2 p, vec2 h0) {   // slapped down and nailed
    vec4 o; float d = rb(p - r0.xy, h0, 5. * sc); float e = 1. - pow(1. - clamp(m / .62, 0., 1.), 3.); float ov = sin(clamp((m - .55) / .45, 0., 1.) * 3.1416) * .012;
    float sl = mix(1.38, 1., e); vec2 l = rot(mix(.16, 0., e) - ov) * (p - r1.xy) / sl; float n = (fbm(p / (8. * sc)) - .47) * 5. * sc; float pd = rb(l, r1.zw, 4. * sc) + max(n, -1.); float al = smoothstep(0., .18, m);
    vec4 bg = pm(vec3(0), .45 * exp(-max(d, 0.) / (10. * sc))); vec3 pp = mix(cInk.rgb * .93, cPanel.rgb, fbm(p / (80. * sc))) * (.92 + .16 * fbm(p * vec2(1., 2.) / (5. * sc)));
    o = over(bg, pm(pp * (1. - .35 * exp(min(d, 0.) / (9. * sc))), smoothstep(.7, -.7, d + max(n, 0.) * .4)));
    vec4 q = pm(vec3(0), .55 * exp(-max(pd, 0.) / ((10. + 40. * (1. - e)) * sc))); vec3 c = pp * (1. - .50 * exp(min(pd, 0.) / (17. * sc)));
    float fr = abs(rb(l, r1.zw - 11. * sc, 2. * sc)); c = mix(c, night() ? cEdge.rgb * .6 : vec3(.20, .11, .05), smoothstep(1.5 * sc, .6 * sc, fr) * .75); q = over(q, pm(c, smoothstep(.8, -.8, pd)));
    float nl = length(l - vec2(0., r1.w - 3. * sc));
    q = over(q, pm(mix(vec3(.10), vec3(.62), smoothstep(5., 0., length(l - vec2(-1.5 * sc, r1.w - 1.5 * sc)) / sc)), smoothstep(5.6 * sc, 4.6 * sc, nl))); o = o * (1. - al) + q * al;
    vec2 z = p - vec2(r0.x - r0.z + 15. * sc, r0.y); float x1 = max(min(abs(z.x - z.y), abs(z.x + z.y)) / 1.414 - 1.4 * sc, max(abs(z.x), abs(z.y)) - (6. + 1.5 * pu) * sc);
    return over(o, pm(vec3(.70, .12, .07), smoothstep(.6, -.6, x1)));
}

vec4 soak(vec2 p, vec2 h0) {   // a pale wash spreads first, the dark ink soaks after it: calm, no splashes
    vec4 o = vec4(0);
    float gr = fbm(p / (4. * sc)), n = fbm(p / (70. * sc) + 3.) - .47, br = fbm(p * vec2(1. / 70., 1. / 3.4) / sc) - .47;
    for (int i = 0; i < 2; i++) {
        float t = i == 0 ? clamp(m / .72, 0., 1.) : clamp((m - .16) / .84, 0., 1.); float e = 1. - pow(1. - t, 3.);
        vec2 c = mix(r0.xy, r1.xy, e), h = mix(h0, r1.zw, e) + (i == 0 ? vec2(5., 2.) * sc : vec2(0)); vec2 l = p - c;
        float wet = sin(t * 3.1416); float ends = smoothstep(h.x - 34. * sc, h.x + 4. * sc, abs(l.x));
        float d = rb(l, h, min(h.y, 18. * sc)) + n * (4. + 44. * wet) * sc + br * ends * 26. * sc + (gr - .47) * 2.5 * sc;
        if (i == 0) {
            float rim = exp(-abs(d + 1.5 * sc) / (2.2 * sc)) * .28; o = pm(cInk.rgb, smoothstep(1.5 * sc, -1.5 * sc, d) * (.34 + .16 * gr) + rim * step(d, 3. * sc));
        } else {
            vec3 k = mix(cInk.rgb, cPanel.rgb, .35 + .65 * fbm(p / (150. * sc))) * (.96 + .08 * gr); k *= 1. - .35 * exp(min(d, 0.) / (6. * sc));
            o = over(o, pm(k, smoothstep(3.4 * sc, -2.6 * sc, d) * .985));
            o = over(o, pm(cEdge.rgb, .30 * exp(-abs(d) / (1.3 * sc)) * (.35 + gr)));   // where the water dried
        }
    }
    vec2 z = rot(.09) * (p - vec2(r0.x - r0.z + 17. * sc, r0.y)); float s = rb(z, vec2(6.4 + 1.6 * pu) * sc, 1.6 * sc) + (gr - .47) * 1.6 * sc;
    float cut = min(abs(z.x) - .8 * sc, max(abs(z.y - 1.2 * sc) - .8 * sc, abs(z.x) - 3.6 * sc)); vec3 mk = mix(cMark.rgb, vec3(1., .95, .88), smoothstep(.5, -.5, max(cut, abs(z.y) - 4. * sc)) * .85);
    return over(o, pm(mk, smoothstep(.8, -.8, s)));
}

void main() {
    vec2 p = vec2((qt_TexCoord0.x - .5) * size.x, (1. - qt_TexCoord0.y) * size.y) * sc + vec2(1000. * sc, 0.);
    vec2 h0 = r0.zw * (1. + pu * .07);
    vec4 o = kind == 1 ? wash(p, h0) : kind == 2 ? parchment(p, h0) : kind == 3 ? web(p, h0) : kind == 4 ? poster(p, h0) : soak(p, h0);
    fragColor = o * qt_Opacity;
}
