shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back, diffuse_burley, specular_schlick_ggx;

uniform bool use_base_tex = true;
uniform sampler2D base_tex : source_color;
uniform bool use_ao_tex = true;
uniform sampler2D ao_tex : hint_default_white;
uniform float ao_strength : hint_range(0.0, 1.0) = 0.52;

uniform vec3 skin_primary : source_color = vec3(0.10, 0.52, 0.91);
uniform vec3 skin_light : source_color = vec3(0.26, 0.76, 0.98);
uniform vec3 skin_mid : source_color = vec3(0.04, 0.17, 0.56);

uniform int bruise_count = 0;
uniform float bruise_seed = 0.0;
// .xyz = unit rest-sphere direction in Godot space (front = +Z), .w = angular radius in radians
uniform vec4 bruise_spots[6];

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise3d(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n000 = hash31(i + vec3(0.0, 0.0, 0.0));
	float n100 = hash31(i + vec3(1.0, 0.0, 0.0));
	float n010 = hash31(i + vec3(0.0, 1.0, 0.0));
	float n110 = hash31(i + vec3(1.0, 1.0, 0.0));
	float n001 = hash31(i + vec3(0.0, 0.0, 1.0));
	float n101 = hash31(i + vec3(1.0, 0.0, 1.0));
	float n011 = hash31(i + vec3(0.0, 1.0, 1.0));
	float n111 = hash31(i + vec3(1.0, 1.0, 1.0));
	return mix(
		mix(mix(n000, n100, f.x), mix(n010, n110, f.x), f.y),
		mix(mix(n001, n101, f.x), mix(n011, n111, f.x), f.y),
		f.z
	);
}

float fbm3(vec3 p) {
	return noise3d(p) * 0.65 + noise3d(p * 2.13 + vec3(7.1, 13.7, 3.3)) * 0.35;
}

vec3 synth_chicken_feather(float u, float t_v) {
	vec3 col = (t_v < 0.45)
		? mix(skin_mid, skin_primary, clamp(t_v / 0.45, 0.0, 1.0))
		: mix(skin_primary, skin_light, clamp((t_v - 0.45) / 0.55, 0.0, 1.0));

	float row_off = (mod(floor(t_v * 20.0), 2.0) > 0.5) ? 3.14159 : 0.0;
	float scallop = 0.5 + 0.5 * sin(u * 6.283185 * 18.0 + row_off) * sin(t_v * 3.14159 * 16.0);
	col *= mix(0.985, 1.015, scallop);

	// Soft plush belly glow on front u=0.75
	float du_f = min(abs(u - 0.75), 1.0 - abs(u - 0.75));
	float belly_d = (du_f / 0.145) * (du_f / 0.145) + ((t_v - 0.42) / 0.24) * ((t_v - 0.42) / 0.24);
	if (belly_d < 1.8) {
		float bw = exp(-belly_d * 1.45) * 0.46;
		col = mix(col, mix(skin_light, vec3(0.96, 0.99, 1.0), 0.35), bw);
	}

	// Soft coral-pink blushing cheeks under both eyes (front left u=0.675, right u=0.825)
	for (int c = 0; c < 2; c++) {
		float cu = (c == 0) ? 0.675 : 0.825;
		float duc = min(abs(u - cu), 1.0 - abs(u - cu));
		float cd = (duc / 0.042) * (duc / 0.042) + ((t_v - 0.65) / 0.055) * ((t_v - 0.65) / 0.055);
		if (cd < 2.2) {
			float cw = exp(-cd * 1.35) * 0.44;
			col = mix(col, vec3(0.99, 0.46, 0.58), cw);
		}
	}
	return col;
}

void fragment() {
	float u = UV.x;
	float t_v = 1.0 - UV.y;

	vec3 feather_col = use_base_tex ? texture(base_tex, UV).rgb : synth_chicken_feather(u, t_v);

	// Reconstruct seamless 3D unit-sphere rest direction from (u, t_v) -> zero UV seam!
	float ang = u * 6.2831853;
	float sp = clamp(t_v * 2.0 - 1.0, -1.0, 1.0);
	float cp = sqrt(max(0.0, 1.0 - sp * sp));
	vec3 rest_dir = normalize(vec3(cos(ang) * cp, sp, -sin(ang) * cp));

	float max_bruise = 0.0;
	vec3 bruise_accum = feather_col;

	for (int i = 0; i < 6; i++) {
		if (i >= bruise_count) {
			break;
		}
		vec3 s_dir = normalize(bruise_spots[i].xyz);
		float s_rad = max(0.05, bruise_spots[i].w);
		float d = acos(clamp(dot(rest_dir, s_dir), -1.0, 1.0));
		if (d < s_rad * 1.65) {
			float n = fbm3(rest_dir * 7.2 + vec3(float(i) * 4.31, bruise_seed * 0.13, float(i) * 2.17));
			float n2 = fbm3(rest_dir * 13.8 - vec3(bruise_seed * 0.09, float(i) * 3.7, 1.9));
			float d_warped = d + ((n - 0.48) * 0.42 + (n2 - 0.5) * 0.16) * s_rad;
			float k = d_warped / s_rad;
			if (k < 1.15) {
				// 3-tone hand-painted cartoon bruise: deep berry-plum center -> warm rose-violet ring -> soft ochre-mauve outer halo
				vec3 c_core = vec3(0.18, 0.06, 0.30);
				vec3 c_mid = vec3(0.52, 0.17, 0.48);
				vec3 c_outer = vec3(0.68, 0.50, 0.56);
				vec3 spot_col = (k < 0.44)
					? mix(c_core, c_mid, smoothstep(0.10, 0.44, k))
					: mix(c_mid, c_outer, smoothstep(0.44, 0.96, k));
				float w = (1.0 - smoothstep(0.28, 1.15, k)) * (0.76 + 0.20 * (1.0 - k));
				// Preserve subtle feather brightness variation inside bruise so it blends naturally
				vec3 tinted = mix(spot_col, spot_col * (0.68 + 0.50 * dot(feather_col, vec3(0.3, 0.5, 0.2))), 0.42);
				bruise_accum = mix(bruise_accum, tinted, clamp(w * 0.82, 0.0, 0.86));
				max_bruise = max(max_bruise, w);
			}
		}
	}

	ALBEDO = bruise_accum;
	if (use_ao_tex) {
		float ao = texture(ao_tex, UV2).r;
		AO = clamp(ao, 0.25, 1.0);
		AO_LIGHT_AFFECT = ao_strength;
	}
	ROUGHNESS = mix(0.52, 0.72, clamp(max_bruise, 0.0, 1.0));
	METALLIC = 0.0;
	SPECULAR = mix(0.35, 0.20, clamp(max_bruise, 0.0, 1.0));
}
