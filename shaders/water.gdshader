shader_type spatial;
render_mode specular_schlick_ggx, depth_draw_always;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D bed : filter_linear, repeat_disable, hint_default_black;     // height of the ground
uniform vec4 rect = vec4(0.0);
uniform float level = -6.3;
uniform vec3 col = vec3(.030, .036, .034);
uniform float foam = 0.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float hgt(vec2 p) { return texture(noise, p * .05 + vec2(TIME * .006, TIME * .010)).g + .6 * texture(noise, p * .17 - vec2(TIME * .013, TIME * .004)).b; }
void fragment() {
	float e = .35;
	float h0 = hgt(wp.xz);
	vec3 n = normalize(vec3(h0 - hgt(wp.xz + vec2(e, 0.0)), .9 - .25 * foam, h0 - hgt(wp.xz + vec2(0.0, e))));
	vec3 c = col;
	float r = .13;
	if (rect.z > 0.0) {
		float deep = level - texture(bed, clamp((wp.xz - rect.xy) / rect.zw, vec2(.002), vec2(.998))).r;
		vec4 z = texture(noise, wp.xz * .09 + TIME * .004);
		// lighter over the shallows, rolling lines of surf at the beach
		c = mix(c * 2.6 + vec3(.05, .045, .03), c, smoothstep(.1, 1.6, deep));
		float w = foam * smoothstep(3.2, .2, deep) * smoothstep(.62, .95, sin(deep * 4.2 + TIME * .7 + z.r * 5.0) * .5 + .5 + z.g * .25);
		w = max(w, foam * smoothstep(.40, .05, deep + z.b * .25 - .1));
		w = max(w, foam * .5 * smoothstep(1.13, 1.28, h0 + z.r * .25));
		w = clamp(w, 0.0, 1.0) * smoothstep(.25, .6, texture(noise, wp.xz * .4).g + .15);
		c = mix(c, vec3(.62, .66, .67), w);
		r = mix(r, .8, w);
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz);
	ALBEDO = c;
	ROUGHNESS = r;
	SPECULAR = .6;
	METALLIC = 0.0;
}
