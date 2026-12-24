shader_type canvas_item;
// Vignette, weak film grain (PC only), damage flash.
uniform sampler2D scr : hint_screen_texture, filter_linear;
uniform float grain = .035;
uniform float daze = 0.0;
void fragment() {
	vec3 c = texture(scr, SCREEN_UV).rgb;
	vec2 q = SCREEN_UV - .5;
	float v = smoothstep(.95, .25, length(q * vec2(1.05, 1.0)));
	c *= mix(.62, 1.0, v);
	float n = fract(sin(dot(floor(FRAGCOORD.xy) + fract(TIME) * 91.7, vec2(12.9898, 78.233))) * 43758.5453) - .5;
	c += n * grain;
	c = mix(c, vec3(dot(c, vec3(.33))) * .8, daze * .6);
	COLOR = vec4(c, 1.0);
}
