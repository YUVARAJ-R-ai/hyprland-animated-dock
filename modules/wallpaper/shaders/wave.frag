#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
// One Piece: a woodblock wave rolls through and leaves the new picture behind.
vec3 scene(vec2 u, vec2 q, float as) {
    float x = q.x + .10 * sin(q.y * 4.4 + p * 5.) + .12 * q.y * q.y;
    float n = fbm(vec2(q.y * 9., p * 3. + x * 5.)) - .47, d = (p * 1.62 - .16) * as * 1.12 - as * .5 - x + n * .10;
    vec3 c;
    if (d < 0.) c = pa(u);
    else {
        float t = d / .34, bd = sin(d * 62. + q.y * 7. + n * 9.), ed = t - 1. + n * .55;
        vec3 dp = mix(vec3(.93, .95, .93), vec3(.05, .20, .36), smoothstep(.10, .17, t + n * .18));
        dp = mix(dp, vec3(.22, .50, .66), smoothstep(.45, .75, bd) * step(.2, t));
        dp = mix(dp, vec3(.95), smoothstep(.88, .97, bd) * step(.3, t) * step(.45, vn(q * 30.)));
        c = mix(ed > 0. ? pb(u) : dp, vec3(.96), smoothstep(.05, .0, abs(ed)));
    }
    return mix(c, vec3(.96), step(.86, h1(floor(q * 60.))) * smoothstep(.42, .2, length(fract(q * 60.) - .5)) * smoothstep(-.10, 0., d) * step(d, 0.));
}
