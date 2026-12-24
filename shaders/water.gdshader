shader_type spatial;
render_mode specular_schlick_ggx;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float hgt(vec2 p) { return texture(noise, p * .05 + vec2(TIME * .006, TIME * .010)).g + .6 * texture(noise, p * .17 - vec2(TIME * .013, TIME * .004)).b; }
void fragment() {
	float e = .35;
	float h0 = hgt(wp.xz);
	vec3 n = normalize(vec3(h0 - hgt(wp.xz + vec2(e, 0.0)), .9, h0 - hgt(wp.xz + vec2(0.0, e))));
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = vec3(.030, .036, .034);
	ROUGHNESS = .13;
	SPECULAR = .6;
	METALLIC = 0.0;
}
