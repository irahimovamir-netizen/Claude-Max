shader_type spatial;
// Vehicles and buildings: baked textures + rolling tracks + burnt / damaged / under construction states.
render_mode cull_back, diffuse_burley, specular_schlick_ggx;

uniform sampler2D tex_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tex_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_o : filter_linear_mipmap, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform int mode = 0;               // 0 body, 1 track belt, 2 wheels, 3 building
uniform float scroll = 0.0;         // metres
uniform float track_len = 12.0;
uniform vec2 path[64];
uniform vec3 wheels[24];
uniform float burn : hint_range(0, 1) = 0.0;
uniform float grow = 1.0;           // building progress 0..1
uniform float top = 4.0;            // building height
uniform float dust : hint_range(0, 1) = 0.35;
uniform vec3 dust_col : source_color = vec3(.42, .36, .29);
// camouflage bought by the player: two colours over the factory paint
uniform float camo : hint_range(0, 1) = 0.0;
uniform vec3 camo_a = vec3(.1, .14, .06);
uniform vec3 camo_b = vec3(.16, .11, .06);
uniform float camo_scale = 1.4;
uniform int camo_kind = 0;          // 0 spots, 1 stripes, 2 angular, 3 worn whitewash
varying vec3 lp;
varying vec3 wn;
varying vec3 ln;

void fr(float s, out vec2 c, out vec2 t) {
	float f = fract(s) * 64.0;
	int i = int(f) % 64;
	float k = fract(f);
	vec2 a = path[(i + 63) % 64], b = path[i], d = path[(i + 1) % 64], e = path[(i + 2) % 64];
	c = mix(b, d, k);
	t = normalize(mix(d - a, e - b, k));
}

vec3 paint(vec3 a, vec3 n) {
	// the pattern is laid from the three sides, so it does not stretch on steep armour
	vec3 w = pow(abs(n), vec3(4.0));
	w /= w.x + w.y + w.z;
	vec3 p = lp / camo_scale;
	if (camo_kind == 2) {
		p = floor(p * 3.0 + .35 * floor(p.yzx * 1.7)) / 3.0;
	} else if (camo_kind == 1) {
		p = vec3(p.x * .55 + p.y * .8, p.y * .45 - p.x * .2, p.z * 1.5 + p.y * .7 + p.x * .35);
	}
	vec4 s = texture(noise, p.zy * .11 + .13) * w.x + texture(noise, p.xz * .11 + .37) * w.y + texture(noise, p.xy * .11 + .71) * w.z;
	float g = clamp(dot(a, vec3(.4, .4, .2)) * 6.5, .45, 1.5);       // seams, dirt and light edges of the paint stay
	float e = camo_kind == 2 ? .004 : .018;
	if (camo_kind == 3) {
		float worn = smoothstep(.40, .56, s.r + (g - .9) * .22);
		return mix(a, mix(camo_b, camo_a, s.g) * mix(1.0, g, .35), worn * .92);
	}
	vec3 c = mix(a, camo_a * g, smoothstep(.5 - e, .5 + e, s.r));
	return mix(c, camo_b * g, smoothstep(.54 - e, .54 + e, s.g));
}

void vertex() {
	if (mode == 1) {
		vec2 c, t, c2, t2;
		fr(UV2.x, c, t);
		fr(UV2.x - scroll / track_len, c2, t2);
		vec2 o = vec2(-t.y, t.x), o2 = vec2(-t2.y, t2.x);
		vec2 q = VERTEX.zy - c;
		VERTEX.zy = c2 + t2 * dot(q, t) + o2 * dot(q, o);
		vec2 n = NORMAL.zy;
		NORMAL.zy = t2 * dot(n, t) + o2 * dot(n, o);
		vec2 g = TANGENT.zy;
		TANGENT.zy = t2 * dot(g, t) + o2 * dot(g, o);
	} else if (mode == 2) {
		vec3 w = wheels[int(UV2.x + .5)];
		float a = scroll / max(w.z, .05);
		float cs = cos(a), sn = sin(a);
		mat2 m = mat2(vec2(cs, sn), vec2(-sn, cs));
		VERTEX.zy = w.xy + m * (VERTEX.zy - w.xy);
		NORMAL.zy = m * NORMAL.zy;
		TANGENT.zy = m * TANGENT.zy;
	}
	lp = VERTEX;
	ln = NORMAL;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec3 a = texture(tex_a, UV).rgb;
	vec3 o = texture(tex_o, UV).rgb;
	vec4 nz = texture(noise, lp.xz * .23 + lp.y * .17);
	if (mode == 3 && grow < .999) {
		float line = grow * (top + .5) - .25;
		if (lp.y > line + (nz.r - .5) * .7) {
			discard;
		}
	}
	float r = o.g, m = o.b;
	if (camo > 0.0 && mode == 0) {
		vec3 q = paint(a, normalize(ln));
		a = mix(a, q, camo * (1.0 - m * .8));
	}
	// dust settles on upward faces and near the ground
	float up = clamp(wn.y, 0.0, 1.0);
	float d = dust * (up * .55 + clamp(1.0 - lp.y * .8, 0.0, 1.0) * .5) * smoothstep(.25, .75, nz.g + .15);
	a = mix(a, dust_col, d * (mode == 3 ? .35 : .75));
	r = mix(r, .95, d);
	m *= 1.0 - d;
	if (burn > 0.0) {
		float b = smoothstep(1.0 - burn * 1.5, 1.35 - burn * 1.3, nz.r * .65 + nz.b * .35 + .12);
		vec3 rust = mix(vec3(.018, .016, .015), vec3(.10, .045, .022), smoothstep(.45, .8, nz.b));
		a = mix(a, rust, b * .93);
		r = mix(r, .95, b);
		m *= 1.0 - b;
	}
	ALBEDO = a;
	ROUGHNESS = r;
	METALLIC = m;
	NORMAL_MAP = texture(tex_n, UV).rgb;
	AO = o.r;
	AO_LIGHT_AFFECT = .25;
}
