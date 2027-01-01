#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
// Spider-Man: a web shoots across, then the old picture tears out cell by cell.
vec3 scene(vec2 u, vec2 q, float as) {
    vec2 z = q - vec2(.12, .02);
    float n = 15., an = atan(z.y, z.x) / 6.2832 * n + .3 * sin(floor(length(z) * 3.)), ci = floor(an), cf = fract(an), r = length(z);
    float sag = r * (1. + .13 * sin(cf * 3.1416)), rg = log2(sag * 9. + 1.) * 2.1, ri = floor(rg), rf = fract(rg);
    float ex = eo(p / .42) * 1.25, px = 1. / size.y;
    float ds = min(cf, 1. - cf) * 6.2832 / n * r, dr = min(rf, 1. - rf) * (sag * 9. + 1.) / (9. * 1.45 * 2.1);
    float st = max(smoothstep(2.2 * px, .6 * px, ds), smoothstep(1.8 * px, .5 * px, dr) * smoothstep(.10, .30, p)) * step(r, ex);
    float t2 = clamp((p - (.34 + h1(vec2(mod(ci, n), ri)) * .30 + r * .14)) / .16, 0., 1.);
    bool gone = min(cf, 1. - cf) * 2. < t2 * 1.02 || min(rf, 1. - rf) * 2. < t2 * 1.02;
    vec3 c = gone ? pb(u) : pa(u) * (1. - .5 * t2);
    float fd = 1. - smoothstep(.80, 1., p);
    c = mix(c, vec3(1.), st * fd * .95);
    return c * (1. - .35 * smoothstep(8. * px, 2. * px, min(ds, dr)) * step(r, ex) * (1. - st) * fd);
}
