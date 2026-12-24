shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled, depth_prepass_alpha;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
varying vec3 tint;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float s = sin(TIME * 1.7 + w.x * .35 + w.z * .22) * .5 + sin(TIME * 3.1 + w.x * 1.1) * .2;
	VERTEX.x += s * .12 * (1.0 - UV.y);
	VERTEX.z += s * .07 * (1.0 - UV.y);
	NORMAL = vec3(0.0, 1.0, 0.0);
	tint = COLOR.rgb;
}
void fragment() {
	vec4 c = texture(tex, UV);
	ALBEDO = mix(vec3(dot(c.rgb, vec3(.33))) * vec3(1.0, .95, .78), c.rgb, .45) * tint;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = .4;
	ROUGHNESS = .95;
	BACKLIGHT = vec3(.18, .14, .07);
}
