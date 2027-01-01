// Noise and helpers shared by the shape's shaders (from the approved mockup).
float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) {
    vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= .5; } return s; }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float eo(float x) { x = clamp(x, 0., 1.); return 1. - pow(1. - x, 4.); }
vec4 over(vec4 a, vec4 b) { return b + a * (1. - b.a); }
vec4 pm(vec3 c, float a) { a = clamp(a, 0., 1.); return vec4(c * a, a); }
