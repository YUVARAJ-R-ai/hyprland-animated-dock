#version 440
#extension GL_GOOGLE_include_directive : enable
#include "wall.glsl"
#include "ink.glsl"
// Sekiro: three strikes, a held breath, the picture falls apart and the new one is painted in ink.
vec3 scene(vec2 u, vec2 q, float as) {
    float sk = smoothstep(.10, .13, p) * (1. - smoothstep(.13, .34, p));
    vec2 qq = q + vec2(sin(p * 310.), cos(p * 270.)) * .0045 * sk;
    vec3 L0 = vec3(normalize(vec2(-.42, 1.)), .13), L1 = vec3(normalize(vec2(.62, 1.)), -.20), L2 = vec3(normalize(vec2(-1., .24)), -.17);
    float fall = clamp((p - .34) / .42, 0., 1.), fl = fall * fall, eg = 1.;
    vec3 c = vec3(0.); bool hit = false;
    if (fall < 1.) for (int b = 0; b < 8; b++) {   // the eight pieces between the cuts
        float f = float(b);
        vec3 sg = vec3(mod(f, 2.) > .5 ? 1. : -1., mod(floor(f / 2.), 2.) > .5 ? 1. : -1., f > 3.5 ? 1. : -1.);
        vec2 dir = normalize(L0.xy * sg.x * 1.2 + L1.xy * sg.y + L2.xy * sg.z * 1.1 + .001), cc = dir * .26;
        float hr = h1(vec2(f, 4.));
        vec2 mv = dir * (fl * (.75 + .5 * hr)) + vec2(0., -fl * fl * .75);
        mv += L0.xy * sg.x * .0045 * step(.13, p) + L1.xy * sg.y * .0045 * step(.185, p) + L2.xy * sg.z * .0045 * step(.24, p);
        vec2 z = rot((hr - .5) * 2.6 * fl) * (qq - mv - cc) / (1. - .18 * fl) + cc;
        vec3 aa = vec3(dot(z, vec2(L0.y, -L0.x)), dot(z, vec2(L1.y, -L1.x)), dot(z, vec2(L2.y, -L2.x)));
        vec3 dd = (vec3(dot(z, L0.xy) - L0.z, dot(z, L1.xy) - L1.z, dot(z, L2.xy) - L2.z) + vec3(.16, -.13, .12) * aa * aa) * sg;
        float mn = min(dd.x, min(dd.y, dd.z));
        vec2 bz = abs(z) - vec2(as, 1.) * .5;
        if (mn > 0. && max(bz.x, bz.y) <= 0.) {
            vec3 o = pa(z / vec2(as, 1.) + .5);
            o = mix(o, vec3(dot(o, vec3(.3, .55, .15))) * .80, smoothstep(0., .11, p) * .88);
            o = mix(o, vec3(.62, .03, .03), smoothstep(.0065, .0015, mn) * step(.13, p) * smoothstep(.26, .36, p));
            c = o * (1. - .35 * fall); hit = true;
        } else if (mn <= 0. && !hit) eg = min(eg, abs(mn));
    }
    if (!hit) {
        c = painted(u, q, clamp((p - .36) / .46, 0., 1.), clamp((p - .60) / .36, 0., 1.), smoothstep(.93, 1., p));
        c *= 1. - .30 * exp(-eg * 26.) * (1. - smoothstep(.6, .8, p));
    }
    float gone = 1. - smoothstep(.40, .58, p);
    if (gone > 0.) for (int k = 0; k < 3; k++) {   // the strikes, and ink thrown off the blade
        float f = float(k), sgn = k == 1 ? -1. : 1.;
        vec3 Lk = k == 0 ? L0 : k == 1 ? L1 : L2;
        float t0 = .105 + .055 * f, t = (p - t0) / .028;
        if (t < 0.) continue;
        float a = dot(q, vec2(Lk.y, -Lk.x)) * sgn, d = dot(q, Lk.xy) - Lk.z + (k == 0 ? .16 : k == 1 ? -.13 : .12) * a * a;
        float hd = -1.15 + 2.5 * clamp(t, 0., 1.), fd = 1. - smoothstep(t0 + .028, t0 + .13, p);
        float wd = .0085 * fd * (1. - pow(abs(a) / 1.15, 2.)), on = step(a, hd);
        c = mix(c, vec3(1., .99, .96), on * smoothstep(wd + .0012, wd * .45, abs(d)) * step(.0004, wd));
        c += vec3(1., .93, .86) * .45 * on * fd * exp(-abs(d) * 46.);
        float st = clamp((p - t0 - .015) / .10, 0., 1.), d3 = d * sgn - .004;
        float bw = (.006 + .020 * pow(vn(vec2(a * 5. + f * 7., 2.)), 2.)) * st;
        float br = smoothstep(1.15, .55, abs(d3) / max(bw, .0005) + (vn(vec2(a * 9., d * 420. + f * 50.)) - .5) * 1.3);
        float fly = max(d3, 0.), dr = 0.;
        for (int m = 0; m < 2; m++) {
            float sc = m == 0 ? 26. : 58.;
            vec2 sp = vec2(a * sc + fly * sc * .35, fly * sc / (.35 + .65 * st)) + f * 9., si = floor(sp);
            if (h1(si + float(m) * 7.) > .86) {
                vec2 jt = (vec2(h1(si + 3.), h1(si + 8.)) - .5) * .5;
                float rad = .06 + .26 * pow(h1(si + 1.), 4.);
                dr = max(dr, smoothstep(rad, rad - .07, length((fract(sp) - .5 - jt) * vec2(1., .75))));
            }
        }
        dr *= smoothstep(.34 * st, .02, fly) * step(.004, d3);
        c = mix(c, mix(vec3(.60, .02, .025), vec3(.33, .008, .012), br * .55), clamp(max(br, dr), 0., 1.) * on * gone);
    }
    float lv = smoothstep(.40, .55, p) * (1. - smoothstep(.86, 1., p));
    if (lv > 0.) for (int k = 0; k < 3; k++) {   // maple leaves on the wind
        float f = float(k), sc = 11. - 2.6 * f;
        vec2 z = q * sc + vec2(-p * (9. + 4. * f), p * (3.4 + f) + .5 * sin(q.x * 3. + p * 9. + f)), id = floor(z);
        float rr = h1(id + f * 31.);
        if (rr < .55) continue;
        vec2 l = fract(z) - .5 - (vec2(h1(id + 5.), h1(id + 9.)) - .5) * .4;
        l = rot(rr * 40. + p * (7. + 9. * rr)) * l; l.y /= max(.25, abs(cos(p * 13. + rr * 30.)));
        float lw = (.050 + .02 * f) * (1. - pow(min(abs(l.x) / (.20 + .05 * f), 1.), 2.)) * (1. + .5 * l.x * 3.);
        float lf = abs(l.x) > .20 + .05 * f ? 1. : abs(l.y + .05 * sin(l.x * 9.)) - lw;
        c = mix(c, mix(vec3(.80, .07, .05), vec3(.45, .02, .03), rr * rr), smoothstep(.014, -.006, lf) * lv);
    }
    return c;
}
