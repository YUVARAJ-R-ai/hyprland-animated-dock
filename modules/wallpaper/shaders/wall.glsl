// Shared by every world transition (ported from the approved mockup). qt_TexCoord0 has y down; `u` and `q` here have y up.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float p;          // 0 = old picture, 1 = new picture
    vec2 size;        // pixels
    vec2 offset;      // parallax
    float aspA;       // width / height of each picture
    float aspB;
};
layout(binding = 1) uniform sampler2D picA;
layout(binding = 2) uniform sampler2D depA;
layout(binding = 3) uniform sampler2D picB;
layout(binding = 4) uniform sampler2D depB;

float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= .5; } return s; }
mat2 rot(float a) { float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
float eo(float x) { x = clamp(x, 0., 1.); return 1. - pow(1. - x, 4.); }

vec2 cov(vec2 u, float ia) { float a = size.x / size.y; return a > ia ? vec2(u.x, (u.y - .5) * ia / a + .5) : vec2((u.x - .5) * a / ia + .5, u.y); }
vec4 tex(sampler2D t, vec2 u) { return texture(t, vec2(u.x, 1. - u.y)); }
vec2 look(sampler2D d, vec2 u, float ia) { u = (cov(u, ia) - .5) / 1.03 + .5; return u + offset * (tex(d, u).r - .35); }
vec3 pa(vec2 u) { return tex(picA, look(depA, u, aspA)).rgb; }
vec3 pb(vec2 u) { return tex(picB, look(depB, u, aspB)).rgb; }
float linB(vec2 u) { vec2 d = tex(depB, look(depB, u, aspB)).rg; return d.g * (.45 + .55 * d.r); }

vec3 scene(vec2 u, vec2 q, float as);
void main() {
    vec2 u = vec2(qt_TexCoord0.x, 1. - qt_TexCoord0.y);
    float as = size.x / size.y;
    vec3 c = p <= 0. ? pa(u) : p >= 1. ? pb(u) : scene(u, (u - .5) * vec2(as, 1.), as);
    fragColor = vec4(c, 1.) * qt_Opacity;
}
