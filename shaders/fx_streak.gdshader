shader_type spatial;
// Tracers and sparks: a thin quad stretched along the speed.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform float len = .022;
varying float along;
varying float across;
void vertex() {
	vec3 c = MODEL_MATRIX[3].xyz;
	vec3 v = MODEL_MATRIX[1].xyz * len;
	vec3 to = CAMERA_POSITION_WORLD - c;
	vec3 side = normalize(cross(v + vec3(1e-4, 2e-4, 0.0), to) + vec3(1e-6)) * max(INSTANCE_CUSTOM.x, length(to) * .0009);
	along = VERTEX.y + .5;
	across = VERTEX.x * 2.0;
	MODELVIEW_MATRIX = VIEW_MATRIX;
	VERTEX = c + v * VERTEX.y + side * VERTEX.x;
}
void fragment() {
	ALBEDO = COLOR.rgb * (1.0 + 2.0 * along);
	ALPHA = COLOR.a * pow(clamp(along, 1e-4, 1.0), 1.5) * (1.0 - across * across);
}
