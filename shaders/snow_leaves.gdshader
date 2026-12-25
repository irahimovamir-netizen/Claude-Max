shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled;
// Map props under snow: white on faces that look up.
uniform sampler2D tex_a : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float snow = .9;
varying vec3 wn;
varying vec3 wp;
void vertex() {
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec4 a = texture(tex_a, UV, -1.3);      // sharper: needles must not melt into blots
	float n = texture(noise, wp.xz * .35 + wp.y * .21).r;
	float s = smoothstep(.38, .62, n * .7 + clamp(normalize(wn).y, 0.0, 1.0) * .32) * snow;
	ALBEDO = mix(a.rgb, vec3(.58, .62, .68), s * .85);
	ALPHA = a.a;
	ALPHA_SCISSOR_THRESHOLD = .42;
	ROUGHNESS = .85;
}
