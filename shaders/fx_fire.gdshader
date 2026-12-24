shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform bool soft = true;
varying flat vec4 cu;
varying vec3 vc;
void vertex() {
	cu = INSTANCE_CUSTOM;
	vec3 c = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float an = (cu.w - .5) * .5; float s = sin(an), k = cos(an);
	vec2 q = mat2(vec2(k, s), vec2(-s, k)) * VERTEX.xy * cu.x;
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	MODELVIEW_MATRIX = VIEW_MATRIX;
	VERTEX = c + r * q.x + u * q.y;
	vc = vec3(q / max(cu.x, .01), 0.0);
}
void fragment() {
	float f = floor(TIME * 18.0 + cu.w * 16.0);
	vec2 fr = vec2(mod(f, 4.0), mod(floor(f / 4.0), 4.0));
	vec4 t = texture(tex, (UV * .98 + .01 + fr) * .25);
	ALBEDO = t.rgb * COLOR.rgb;
	float a = t.a * COLOR.a;
	if (soft) {
		float d = texture(depth_tex, SCREEN_UV).r;
		vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
		a *= clamp((VERTEX.z - v.z / v.w) / (cu.x * .2 + .05), 0.0, 1.0);
	}
	a *= smoothstep(1.0, 5.0, -VERTEX.z);
	ALPHA = a;
}

