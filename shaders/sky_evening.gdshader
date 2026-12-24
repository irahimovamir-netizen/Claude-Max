shader_type sky;
// Burning evening: low sun behind smoke, dark brown clouds, glowing horizon.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
void sky() {
	vec3 d = EYEDIR;
	float h = max(d.y, 0.0);
	vec3 sun = LIGHT0_ENABLED ? LIGHT0_DIRECTION : normalize(vec3(-1.0, .3, .2));
	float s = max(dot(d, sun), 0.0);
	vec3 zen = vec3(.13, .15, .19);
	vec3 hor = mix(vec3(.30, .24, .20), vec3(.95, .47, .18), pow(max(dot(normalize(vec3(d.x, 0.0, d.z) + 1e-4), normalize(vec3(sun.x, 0.0, sun.z))), 0.0), 2.5));
	vec3 c = mix(hor, zen, pow(h, .45));
	c += vec3(1.0, .55, .22) * pow(s, 18.0) * .55 + vec3(1.0, .75, .45) * pow(s, 900.0) * 8.0;
	if (d.y > .01) {
		vec2 uv = d.xz / (d.y + .18) * .09;
		vec4 a = texture(noise, uv + TIME * .0009), b = texture(noise, uv * 2.7 - TIME * .0013);
		float cl = smoothstep(.42, .78, a.r * .65 + b.g * .35);
		vec3 lit = mix(vec3(.085, .078, .078), vec3(.62, .30, .14), pow(s, 3.0) * .8 + .12 * b.r);
		c = mix(c, lit, cl * .85 * smoothstep(.01, .16, d.y));
	}
	if (d.y < 0.0) c = mix(hor * .8, vec3(.10, .085, .07), smoothstep(0.0, -.25, d.y));
	COLOR = c;
}
