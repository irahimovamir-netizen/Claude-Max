shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform bool soft = true;
uniform vec3 sun_dir = vec3(-.8, .4, .3);
uniform vec3 sun_col = vec3(1.0, .60, .34);
uniform vec3 amb = vec3(.42, .42, .46);
varying flat vec4 cu;
varying vec3 vc;
void vertex() {
	cu = INSTANCE_CUSTOM;
	vec3 c = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float s = sin(cu.y), k = cos(cu.y);
	vec2 q = mat2(vec2(k, s), vec2(-s, k)) * VERTEX.xy * cu.x;
	vec3 r = INV_VIEW_MATRIX[0].xyz, u = INV_VIEW_MATRIX[1].xyz;
	MODELVIEW_MATRIX = VIEW_MATRIX;
	VERTEX = c + r * q.x + u * q.y;
	vc = vec3(q / max(cu.x, .01), 0.0);
}
void fragment() {
	float f = floor(cu.z * 9.0 + cu.w * 6.0);
	vec2 fr = vec2(mod(f, 4.0), mod(floor(f / 4.0), 4.0));
	vec4 t = texture(tex, (UV * .98 + .01 + fr) * .25);
	vec3 sv = normalize((VIEW_MATRIX * vec4(sun_dir, 0.0)).xyz);
	vec2 q = vc.xy * 2.0;
	vec3 n = normalize(vec3(q, sqrt(max(0.0, 1.0 - dot(q, q))) + .25));
	float l = clamp(dot(n, sv) * .75 + .30, 0.0, 1.0);
	float back = pow(clamp(-sv.z, 1e-4, 1.0), 3.0) * (1.0 - t.a) * .8;
	ALBEDO = COLOR.rgb * (amb * (.45 + .75 * t.r) + sun_col * (l * (.35 + t.r) + back) * 1.5);
	float a = t.a * COLOR.a;
	if (soft) {
		float d = texture(depth_tex, SCREEN_UV).r;
		vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0);
		a *= clamp((VERTEX.z - v.z / v.w) / (cu.x * .35 + .05), 0.0, 1.0);
	}
	a *= smoothstep(1.0, 5.0, -VERTEX.z);
	ALPHA = a;
}
