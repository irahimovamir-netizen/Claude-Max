shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

uniform sampler2DArray ga : source_color, filter_linear_mipmap_anisotropic, repeat_enable;   // dirt, mud, grass, rubble, cobble
uniform sampler2DArray gn : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray go : filter_linear_mipmap, repeat_enable;
uniform sampler2D s1 : filter_linear, repeat_disable;       // cobble, rubble, grass
uniform sampler2D s2 : filter_linear, repeat_disable;       // mud, soot, wet
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 rect;                                           // x0, z0, w, d
uniform bool fine = true;
uniform vec4 tint[5];                                        // colour of each layer on this map, a = how strong
uniform float gray = .68;
uniform float snow = 0.0;
uniform float ice = 0.0;
uniform float rain = 0.0;
varying vec3 wp;

const float LU[5] = {.113, .077, .092, .195, .126};          // mean brightness of the layers
const float SC[5] = {5.2, 7.0, 4.2, 5.0, 3.6};

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 suv = (wp.xz - rect.xy) / rect.zw;
	vec3 a1 = texture(s1, suv).rgb;
	vec3 a2 = texture(s2, suv).rgb;
	float w[5];
	w[4] = a1.r;
	w[3] = a1.g;
	w[2] = a1.b;
	w[1] = a2.r;
	w[0] = clamp(1.0 - a1.r - a1.g - a1.b - a2.r, .06, 1.0);
	vec4 mac = texture(noise, wp.xz * .011);
	vec4 mid = texture(noise, wp.xz * .067);
	vec3 col = vec3(0.0), nrm = vec3(0.0), orm = vec3(0.0);
	float best = 0.0;
	float hh[5];
	vec2 dx = dFdx(wp.xz), dy = dFdy(wp.xz);
	for (int i = 0; i < 5; i++) {
		hh[i] = 0.0;
		if (w[i] > .02) {
			hh[i] = textureGrad(go, vec3(wp.xz / SC[i], float(i)), dx / SC[i], dy / SC[i]).b * .75 + w[i] * 1.35;
			best = max(best, hh[i]);
		}
	}
	float sum = 0.0;
	for (int i = 0; i < 5; i++) {
		float k = hh[i] > 0.0 ? max(0.0, hh[i] - best + .22) : 0.0;
		if (k > 0.0) {
			vec2 uv = wp.xz / SC[i];
			vec3 c = textureGrad(ga, vec3(uv, float(i)), dx / SC[i], dy / SC[i]).rgb;
			if (fine && i < 4) {
				// second, rotated and larger copy hides the repeat
				vec2 u2 = mat2(vec2(.8, .6), vec2(-.6, .8)) * uv * .37;
				c = mix(c, textureGrad(ga, vec3(u2, float(i)), dx / SC[i] * .37, dy / SC[i] * .37).rgb, smoothstep(.35, .65, mid.g) * .65);
			}
			c = mix(c, tint[i].rgb * (dot(c, vec3(.3, .55, .15)) / LU[i]), tint[i].a);
			col += c * k;
			nrm += textureGrad(gn, vec3(uv, float(i)), dx / SC[i], dy / SC[i]).rgb * k;
			orm += textureGrad(go, vec3(uv, float(i)), dx / SC[i], dy / SC[i]).rgb * k;
			sum += k;
		}
	}
	col /= sum;
	nrm /= sum;
	orm /= sum;
	// large light and dark patches, soot, water in low spots
	col *= mix(.72, 1.22, mac.r) * mix(.9, 1.1, mid.r);
	col = mix(col, vec3(dot(col, vec3(.3, .55, .15))) * vec3(1.0, .985, .96), gray);
	col *= 1.0 - .72 * a2.g;
	float wet = smoothstep(.45, .9, a2.b * (1.0 - ice) + rain + (1.0 - orm.b) * .45 - .25);
	col *= 1.0 - .5 * wet;
	float rough = mix(orm.g, .12, wet * .85);
	float flat_ = wet * .85;
	if (snow > 0.0) {
		float worn = a2.r * .85 + a2.g * .75 + a1.r * .35 + a1.g * .55;
		float s = smoothstep(.12, .5, snow - worn + (mid.r - .5) * .7 + (orm.b - .5) * .35);
		vec3 white = vec3(.60, .64, .70) * mix(.90, 1.08, mid.g) * mix(.92, 1.06, mac.g);
		col = mix(col * .8, white, s);
		rough = mix(rough, .78, s);
		flat_ = mix(flat_, .72, s);
	}
	if (ice > 0.0) {
		float i = smoothstep(.35, .7, a2.b) * ice;
		float drift = smoothstep(.42, .66, mid.r * .6 + mac.g * .4);
		vec3 crack = vec3(.75, .82, .88) * smoothstep(.485, .5, mid.b) * smoothstep(.515, .5, mid.b);
		vec3 c = mix(vec3(.115, .185, .225), vec3(.52, .57, .63), drift) + crack * .25;
		col = mix(col, c, i);
		rough = mix(rough, mix(.16, .7, drift), i);
		flat_ = mix(flat_, .95, i);
	}
	ALBEDO = col;
	ROUGHNESS = rough;
	SPECULAR = mix(.35, .6, wet);
	AO = orm.r;
	AO_LIGHT_AFFECT = .3;
	TANGENT = normalize((VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz);
	BINORMAL = normalize((VIEW_MATRIX * vec4(0.0, 0.0, -1.0, 0.0)).xyz);
	vec3 n = nrm * 2.0 - 1.0;
	n.xy *= 1.0 - flat_;
	NORMAL = normalize(mix(NORMAL, normalize(TANGENT * n.x + BINORMAL * n.y + NORMAL * n.z), .95));
}
