shader_type spatial;
// Flashes: additive billboard with a single picture.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D tex : filter_linear_mipmap, repeat_disable;
varying flat vec4 cu;
void vertex() {
	cu = INSTANCE_CUSTOM;
	vec3 c = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float s = sin(cu.y), k = cos(cu.y);
	vec2 q = mat2(vec2(k, s), vec2(-s, k)) * VERTEX.xy * cu.x;
	vec3 w = c + INV_VIEW_MATRIX[0].xyz * q.x + INV_VIEW_MATRIX[1].xyz * q.y;
	MODELVIEW_MATRIX = VIEW_MATRIX;
	VERTEX = w;
}
void fragment() {
	vec4 t = texture(tex, UV);
	ALBEDO = t.rgb * COLOR.rgb;
	ALPHA = t.a * COLOR.a;
}
