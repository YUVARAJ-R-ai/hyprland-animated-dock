#version 440
// The resting wallpaper: depth parallax on one still picture (spec 5.8.4). Same framing as wall.glsl,
// so a transition starts and ends without a jump. Without a depth map, lower and brighter reads nearer.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float useDepth;
    vec2 size;
    vec2 offset;
    float asp;
};
layout(binding = 1) uniform sampler2D source;
layout(binding = 2) uniform sampler2D depthMap;

void main() {
    vec2 u = qt_TexCoord0;
    float a = size.x / size.y;
    u = a > asp ? vec2(u.x, (u.y - .5) * asp / a + .5) : vec2((u.x - .5) * a / asp + .5, u.y);
    u = (u - .5) / 1.03 + .5;
    float z = useDepth > .5 ? texture(depthMap, u).r : mix(u.y, dot(texture(source, u).rgb, vec3(.299, .587, .114)), .35);
    fragColor = texture(source, u + offset * (z - .35)) * qt_Opacity;
}
