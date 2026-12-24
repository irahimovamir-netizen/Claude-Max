shader_type spatial;
// Track and foot prints: one MultiMesh, every print fades by its own age.
render_mode blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_disabled, shadows_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float life = 80.0;
uniform float now = 0.0;
varying float k;
void vertex() {
	k = clamp(1.0 - (now - INSTANCE_CUSTOM.x) / life, 0.0, 1.0);
	k = min(1.0, k * 2.5) * INSTANCE_CUSTOM.y;
	if (k <= 0.0) VERTEX = vec3(0.0);
}
void fragment() {
	vec4 c = texture(tex, UV);
	ALBEDO = vec3(dot(c.rgb, vec3(.33))) * vec3(.62, .58, .54);
	ALPHA = c.a * k * .72;
	ROUGHNESS = .95;
}
