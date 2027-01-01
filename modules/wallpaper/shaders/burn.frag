#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
// Game of Thrones: fire eats the old picture from the bottom.
vec3 scene(vec2 u, vec2 q, float as) {
    float f = fbm(q * 4.5) * .62 + fbm(q * 19.) * .16 + length(q - vec2(0, -.42)) * .50 - p * 1.62 + .02;
    vec3 c = f > 0. ? pa(u) : pb(u);
    if (f > 0.) c = c * (smoothstep(.0, .085, f) * .9 + .1) + vec3(1., .30, .05) * 2. * exp(-f * 85.) + vec3(1., .75, .35) * 1.4 * exp(-f * 260.);
    else c += vec3(1., .34, .08) * .40 * exp(f * 34.);
    vec2 sp = q * 34. + vec2(sin(q.y * 9.) * .6, -p * 26.);
    return c + vec3(1., .5, .15) * 1.6 * step(.965, h1(floor(sp))) * smoothstep(.16, .0, length(fract(sp) - .5)) * exp(-abs(f + .10) * 9.);
}
