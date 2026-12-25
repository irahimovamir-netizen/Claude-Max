shader_type sky;
// Sky of every map. The defaults are the burning evening of Stalingrad: low sun behind smoke, dark brown clouds, glowing horizon.
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 zen = vec3(.13, .15, .19);
uniform vec3 hor = vec3(.30, .24, .20);
uniform vec3 glow = vec3(.95, .47, .18);
uniform vec3 sunc = vec3(1.0, .55, .22);
uniform vec3 cloud = vec3(.085, .078, .078);
uniform vec3 lit = vec3(.62, .30, .14);
uniform vec3 gnd = vec3(.10, .085, .07);
uniform float cover = .5;
uniform float stars = 0.0;
void sky() {
	vec3 d = EYEDIR;
	float h = max(d.y, 0.0);
	vec3 sun = LIGHT0_ENABLED ? LIGHT0_DIRECTION : normalize(vec3(-1.0, .3, .2));
	float s = max(dot(d, sun), 0.0);
	vec3 ho = mix(hor, glow, pow(max(dot(normalize(vec3(d.x, 0.0, d.z) + 1e-4), normalize(vec3(sun.x, 0.0, sun.z))), 0.0), 2.5));
	vec3 c = mix(ho, zen, pow(h, .45));
	float clear = 1.0 - smoothstep(.55, .8, cover) * .8;
	c += sunc * pow(s, 18.0) * .55 * clear + mix(sunc, vec3(1.0, .75, .45), .5) * pow(s, 900.0) * 8.0 * clear;
	if (stars > 0.0 && d.y > .12) {
		vec2 g = d.xz / (d.y + .35) * 70.0;
		vec2 id = floor(g), f = fract(g) - .5;
		float r = fract(sin(dot(id, vec2(127.1, 311.7))) * 43758.5);
		c += vec3(.8, .85, 1.0) * step(.965, r) * smoothstep(.16, .0, length(f)) * smoothstep(.12, .5, d.y) * (1.0 - pow(s, 2.0)) * .8;
	}
	if (d.y > .01) {
		vec2 uv = d.xz / (d.y + .18) * .09;
		vec4 a = texture(noise, uv + TIME * .0009), b = texture(noise, uv * 2.7 - TIME * .0013);
		float k = (.5 - cover) * .55;
		float cl = smoothstep(.42 + k, .78 + k, a.r * .65 + b.g * .35);
		vec3 l = mix(cloud, lit, pow(s, 3.0) * .8 + .12 * b.r);
		c = mix(c, l, cl * .85 * smoothstep(.01, .16, d.y));
	}
	if (d.y < 0.0) c = mix(ho * .8, gnd, smoothstep(0.0, -.25, d.y));
	COLOR = c;
}
