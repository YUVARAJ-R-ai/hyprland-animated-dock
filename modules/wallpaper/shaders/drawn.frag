#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
// Loki: the new picture is drawn in gold line first, then coloured in.
vec3 scene(vec2 u, vec2 q, float as) {
    vec2 z = q - vec2(-.05, .06);
    float od = fract(atan(z.x, z.y) / 6.2832 + .02) * .62 + (fbm(q * 9.) - .47) * .10, t = p * 1.9;
    float d1 = t - od, d2 = t - .74 - length(z) * .55, L = linB(u);
    vec3 dr = mix(vec3(.955, .950, .935), vec3(.05, .24, .15), L * smoothstep(0., .10, d1));
    dr = mix(dr, vec3(.88, .64, .16), L * exp(-max(d1, 0.) * 7.));
    vec3 c = mix(pa(u), dr, smoothstep(-.10, .0, d1));
    c += vec3(1., .75, .25) * .55 * exp(-abs(d1) * 55.) * step(.02, length(z));
    return mix(c, pb(u), smoothstep(0., .13, d2 + .12 * tex(depB, cov(u, aspB)).r));
}
