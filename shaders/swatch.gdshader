shader_type canvas_item;
// Small sample in the shop: a camouflage pattern (kind 0..3) or a colour style on a picture of the battle (kind 9).
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2D pic : filter_linear_mipmap, repeat_disable;
uniform vec2 size = vec2(78.0, 46.0);
uniform vec3 a = vec3(.1);
uniform vec3 b = vec3(.2);
uniform float scale = 1.4;
uniform int kind = 0;
uniform float con = 1.0;
uniform float sat = 1.0;
uniform vec3 l0 = vec3(1.0);
uniform vec3 l1 = vec3(1.0);
uniform vec3 l2 = vec3(1.0);

void fragment() {
	vec3 c;
	if (kind == 9) {
		c = texture(pic, vec2(.25, .2) + UV * vec2(.5, .6)).rgb;
		c = (c - .5) * con * 1.05 + .5;
		float g = dot(c, vec3(.3, .59, .11));
		c = mix(vec3(g), c, sat);
		c *= g < .5 ? mix(l0, l1, g * 2.0) : mix(l1, l2, g * 2.0 - 1.0);
	} else {
		vec3 base = vec3(.13, .14, .08);
		vec2 p = UV * size / 26.0 / scale;
		if (kind == 2) {
			p = floor(p * 3.0 + .35 * floor(p.yx * 1.7)) / 3.0;
		} else if (kind == 1) {
			p = vec2(p.x * 1.5 + p.y * .9, p.y * .45 - p.x * .2);
		}
		vec4 s = texture(noise, p * .11 + .37);
		float e = kind == 2 ? .004 : .018;
		if (kind == 3) {
			c = mix(base, mix(b, a, s.g), smoothstep(.40, .56, s.r) * .92);
		} else {
			c = mix(base, a, smoothstep(.5 - e, .5 + e, s.r));
			c = mix(c, b, smoothstep(.54 - e, .54 + e, s.g));
		}
		c = sqrt(c) * 1.02;
	}
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
