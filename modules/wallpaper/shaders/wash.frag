#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
#include "ink.glsl"
// Ink: water carries the old picture off the paper, then the new one is painted on it.
vec3 scene(vec2 u, vec2 q, float as) {
    float f = p * 3.4 + .22 - (fbm(q * 3.) * 1.25 + fbm(q * 17.) * .18 + length(q - vec2(-.55, .30)) * .42);
    if (f > .30) return painted(u, q, clamp((p - .12) / .55, 0., 1.), clamp((p - .32) / .58, 0., 1.), smoothstep(.90, 1., p));
    vec3 o = pa(u), pap = vec3(.905, .872, .80) * (.97 + .05 * vn(q * 240.));
    o = mix(o, vec3(dot(o, vec3(.3, .55, .15))), smoothstep(-.7, -.05, f));
    o *= 1. - .85 * exp(-abs(f) * 16.);   // pigment gathers at the edge of the water
    vec3 n = painted(u, q, clamp((p - .12) / .55, 0., 1.), 0., 0.);
    return mix(o, mix(pap * .9, n, smoothstep(.1, .30, f)), smoothstep(0., .22, f));
}
