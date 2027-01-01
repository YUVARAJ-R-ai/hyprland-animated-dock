#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
// Iron Man: plates fold in from the bottom, gold seams cooling as they lock.
vec3 scene(vec2 u, vec2 q, float as) {
    vec2 g = rot(.42) * q, s = vec2(.62, .27);
    float row = floor(g.y / s.y); g.x += row * .23;
    vec2 id = vec2(floor(g.x / s.x), row), l = vec2(fract(g.x / s.x), fract(g.y / s.y)) - .5;
    vec2 cc = (id + .5) * s; cc.x -= row * .23; cc = rot(-.42) * cc;
    float dl = length(cc - vec2(0, -.46)) * .42 + h1(id) * .10, t = clamp((p - dl * .72) / .34, 0., 1.), e = eo(t);
    float turn = cos((1. - e) * 1.5708), hx = max(abs(l.x) / max(turn, .001), abs(l.y));
    if (t <= 0. || hx >= .5) return pa(u) * (1. - .55 * smoothstep(0., .35, t));
    vec2 off = rot(-.42) * (vec2(l.x * (1. / max(turn, .05) - 1.), 0.) * s);
    vec3 c = pb(u + off / vec2(as, 1.));
    c = mix(c, vec3(1., .72, .34), smoothstep(.493, .5, hx) * (1. - smoothstep(.75, 1., t)));
    return c + vec3(1., .86, .66) * .5 * (1. - e) * smoothstep(.3, .0, abs(l.x + l.y));
}
