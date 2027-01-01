// A picture painted in ink on paper, reds last (the Sekiro and Ink worlds).
// pt = how far the ink has run, rt = how far the colour has soaked in, last = blend to the plain picture.
vec3 painted(vec2 u, vec2 q, float pt, float rt, float last) {
    vec3 nb = pb(u);
    float lm = dot(nb, vec3(.3, .55, .15)), red = smoothstep(.10, .38, nb.r - max(nb.g, nb.b));
    float wet = fbm(q * 5.) * .62 + fbm(q * 21.) * .22;
    vec3 pap = vec3(.905, .872, .80) * (.97 + .05 * vn(q * 240.));
    float got = pt * 1.75 - (lm * .62 + wet * .80);
    vec3 g = mix(vec3(lm) * vec3(1., .985, .96), vec3(.03), smoothstep(.13, .0, abs(got - .03)) * .55 * (1. - lm * .6));
    vec3 nw = mix(pap, g, smoothstep(0., .20, got));
    float bl = smoothstep(0., .13, rt * 1.35 - (fbm(q * 7. + 4.) * .95 + .10 * length(q)));
    nw = mix(nw, mix(nw, nb, bl), max(red, smoothstep(.45, 1., rt)));
    return mix(nw, nb, last);
}
