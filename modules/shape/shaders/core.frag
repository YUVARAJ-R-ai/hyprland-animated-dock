#version 440
#extension GL_GOOGLE_include_directive : enable
// The heart of the plated shapes, by part: 0 arc reactor, 1 its turning coils, 2 the glow behind it, 3 a level ring,
// 4 Loki's emerald, 5 the light that runs along the finished suit (l0..l3: a polyline, mirrored).
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float value;
    int part;
    vec2 size;
    vec4 tint;
    vec4 l0; vec4 l1; vec4 l2; vec4 l3;
};
#include "common.glsl"
void main() {
    vec2 u = qt_TexCoord0 - .5, p = vec2(u.x, -u.y) * 76.; float r = length(p), a = atan(p.y, p.x + 1e-5); vec4 o = vec4(0);
    if (part == 0) {
        float ed = smoothstep(33.5, 32.7, r); float lt = dot(p / max(r, .01), vec2(-.5, .85)); vec3 c = vec3(.10, .105, .12);
        c = mix(c, vec3(.34, .35, .38) * (.62 + .55 * lt) + .05, smoothstep(26.6, 27.3, r)); c = mix(c, vec3(.62, .64, .68) * (.6 + .5 * lt), smoothstep(.9, .3, abs(r - 32.2))); c = mix(c, vec3(.02), smoothstep(.9, .3, abs(r - 29.2)));
        for (int i = 0; i < 3; i++) { float t = 1.5708 + float(i) * 2.0944; float l = length(p - 30. * vec2(cos(t), sin(t))); c = mix(c, vec3(.65), smoothstep(1.7, 1.2, l)); }
        c += vec3(.30, .78, 1.) * 1.25 * exp(-abs(r - 21.) / 3.4) * step(r, 27.);
        float g = smoothstep(1.7, 1., abs(r - 12.6)); c = mix(c, vec3(.75, .96, 1.), g); c += vec3(.25, .72, 1.) * .8 * exp(-abs(r - 12.6) / 2.6);
        float tr = max(abs(p.x) * .866 + p.y * .5, -p.y) - 4.6; c = mix(c, vec3(.05, .10, .14), smoothstep(10.6, 10., r)); c = mix(c, vec3(.94, 1., 1.), smoothstep(.7, -.7, tr - .8));
        c += vec3(.35, .80, 1.) * .75 * exp(-max(tr, 0.) / 2.6) * step(r, 11.); o = vec4(min(c, 1.) * ed, ed); float sh = .6 * exp(-max(r - 33., 0.) / 3.); o.a += sh * (1. - o.a);
    } else if (part == 1) {
        float t = fract(a / 6.2832 * 10.); float b = abs(t - .5) * r * .628; float w = smoothstep(4.0, 3.4, b) * smoothstep(15.9, 16.6, r) * smoothstep(26.2, 25.5, r);
        vec3 c = vec3(.50, .27, .14) * (.55 + .55 * sin(r * 3.7)) + vec3(.10); c *= .65 + .5 * smoothstep(4., 0., b); c = mix(c, vec3(.80, .97, 1.), smoothstep(1., .5, abs(r - 21.)) * .8); o = vec4(c * w, w);
    } else if (part == 2) {
        float x = r / 38.; float g = x < .32 ? mix(1., .4, x / .32) : x < .60 ? mix(.4, .133, (x - .32) / .28) : mix(.133, 0., clamp((x - .60) / .40, 0., 1.));
        o = vec4(mix(tint.rgb, vec3(1.), .45 * (1. - smoothstep(0., .32, x))) * g, g * .35);   // mostly added light, like a screen blend
    } else if (part == 3) {
        float t = fract(.5 - (a - 1.5708) / 6.2832 + .5); float w = smoothstep(1.5, .8, abs(r - 35.)); float on = smoothstep(value + .004, value - .004, t);
        o = pm(vec3(0), .45 * smoothstep(3.4, 1.6, abs(r - 35.))); o = over(o, pm(tint.rgb, w * mix(.18, 1., on))); o.rgb += tint.rgb * .35 * on * exp(-abs(r - 35.) / 1.6);
    } else if (part == 4) {
        vec2 q = abs(p); float d = max(q.x * .82 + q.y * .57, q.x) - 21.; d = max(d, q.y * .96 + q.x * .28 - 27.); float al = smoothstep(.8, -.8, d);
        float in_ = max(max(q.x * .82 + q.y * .57, q.x) - 11., q.y * .96 + q.x * .28 - 15.);   // table facet
        float fa = floor((a + 3.1416) / 6.2832 * 8.); vec3 c = mix(vec3(.01, .20, .10), vec3(.05, .62, .32), h1(vec2(fa, 3.))); c = mix(c, vec3(.10, .80, .44) * (.8 + .5 * (p.y - p.x) / 30.), smoothstep(.8, -.8, in_));
        c += vec3(.75, 1., .85) * .7 * smoothstep(1.4, .2, abs(in_)) * step(0., p.y - p.x); c += vec3(.6, 1., .75) * exp(-length(p - vec2(-5., 7.)) / 3.);
        c = mix(c, vec3(.88, .64, .24) * (.7 + .5 * dot(p / max(r, .01), vec2(-.5, .85))), smoothstep(-4.4, -3.6, d)); o = pm(min(c, 1.), al); float sh = .6 * exp(-max(d, 0.) / 3.); o.a += sh * (1. - o.a);
    } else {
        vec2 z = qt_TexCoord0 * size; z.x = size.x * .5 - abs(z.x - size.x * .5); vec2 L[8] = vec2[8](l0.xy, l0.zw, l1.xy, l1.zw, l2.xy, l2.zw, l3.xy, l3.zw);
        float tot = 0.; for (int i = 0; i < 7; i++) tot += distance(L[i], L[i + 1]);
        float run = 0., best = 1e3;
        for (int i = 0; i < 7; i++) {
            vec2 e = L[i + 1] - L[i]; float ln = length(e), left = value * tot - run; run += ln; if (left <= 0.) break;
            best = min(best, length(z - L[i] - e * clamp(dot(z - L[i], e) / (ln * ln), 0., min(1., left / ln))));
        }
        float g = smoothstep(1.7, .7, best); o = vec4(vec3(.75, .94, 1.) * g + tint.rgb * .55 * exp(-best / 4.), g + .10 * exp(-best / 5.));
    }
    fragColor = o * qt_Opacity;
}
