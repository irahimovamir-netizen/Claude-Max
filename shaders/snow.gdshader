shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Map props under snow: white on faces that look up.
uniform sampler2D tex_a : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_o : filter_linear_mipmap, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float snow = .9;
varying vec3 wn;
varying vec3 wp;
void vertex() {
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec3 a = texture(tex_a, UV).rgb;
	vec3 o = texture(tex_o, UV).rgb;
	float n = texture(noise, wp.xz * .13 + wp.y * .05).g;
	float s = smoothstep(.45, .72, normalize(wn).y + (n - .5) * .5) * snow;
	ALBEDO = mix(a, vec3(.60, .64, .70) * mix(.94, 1.06, n), s);
	ROUGHNESS = mix(o.g, .78, s);
	METALLIC = o.b * (1.0 - s);
	NORMAL_MAP = texture(tex_n, UV).rgb;
	NORMAL_MAP_DEPTH = 1.0 - .7 * s;
	AO = o.r;
	AO_LIGHT_AFFECT = .25;
}
