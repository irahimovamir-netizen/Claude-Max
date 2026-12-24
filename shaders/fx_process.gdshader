shader_type particles;
// One simulation for every effect. emit_particle() gives: position, velocity, colour,
// custom = start size, end size, life, gravity factor.
uniform float drag = 1.5;
uniform bool streak = false;
uniform vec3 wind = vec3(.7, 0.0, -.25);
uniform float turb = 0.0;

float h(float x) { return fract(sin(x * 91.3458) * 47453.5453); }

void start() {
	if (RESTART_POSITION) {
		ACTIVE = false;
	}
	USERDATA1 = CUSTOM;
	float r = h(float(NUMBER) * .37 + float(INDEX) * 1.7);
	USERDATA2 = vec4(0.0, r, h(r * 13.1 + 2.0), COLOR.a);
	CUSTOM = vec4(USERDATA1.x, r * 6.283, 0.0, r);
	COLOR.a = 0.0;
}

void process() {
	float life = max(USERDATA1.z, .01);
	USERDATA2.x += DELTA / life;
	float a = min(USERDATA2.x, 1.0);
	if (a >= 1.0) {
		ACTIVE = false;
	}
	VELOCITY.y -= 9.8 * USERDATA1.w * DELTA;
	VELOCITY = mix(VELOCITY, streak ? VELOCITY : wind * (.4 + a), clamp(drag * DELTA, 0.0, 1.0));
	if (turb > 0.0) {
		VELOCITY += vec3(sin(TIME * 2.3 + USERDATA2.y * 40.0), 0.0, cos(TIME * 1.9 + USERDATA2.z * 40.0)) * turb * DELTA;
	}
	float size = mix(USERDATA1.x, USERDATA1.y, 1.0 - pow(max(1.0 - a, 1e-4), 2.2));
	CUSTOM = vec4(size, USERDATA2.y * 6.283 + (USERDATA2.z - .5) * a * 1.6, a, USERDATA2.y);
	COLOR.a = USERDATA2.w * smoothstep(0.0, .06, a) * (1.0 - smoothstep(.45, 1.0, a));
	if (streak) {
		COLOR.a = USERDATA2.w * (1.0 - a * a);
		TRANSFORM[1].xyz = VELOCITY;
	}
}
