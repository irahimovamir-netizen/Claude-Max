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
varying vec3 lp;
varying vec3 wn;

void fr(float s, out vec2 c, out vec2 t) {
	float f = fract(s) * 64.0;
	int i = int(f) % 64;
	float k = fract(f);
	vec2 a = path[(i + 63) % 64], b = path[i], d = path[(i + 1) % 64], e = path[(i + 2) % 64];
	c = mix(b, d, k);
	t = normalize(mix(d - a, e - b, k));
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
