shader_type spatial;
render_mode unshaded, cull_back, blend_mix, depth_draw_never;

uniform vec4 color_highlight : source_color = vec4(1.0, 0.95, 0.82, 1.0);
uniform vec4 color_mid : source_color = vec4(0.96, 0.64, 0.30, 0.94);
uniform vec4 color_shadow : source_color = vec4(0.46, 0.28, 0.34, 0.94);
uniform vec4 rim_color : source_color = vec4(1.0, 0.90, 0.58, 1.0);
uniform vec3 sun_dir = vec3(-0.35, 0.82, -0.45);
uniform float dissolve : hint_range(0.0, 1.0) = 0.0;
uniform float alpha_fade : hint_range(0.0, 1.0) = 1.0;
uniform float puff_displacement : hint_range(0.0, 0.5) = 0.12;
uniform float noise_scale : hint_range(0.5, 10.0) = 2.6;
uniform float scroll_speed : hint_range(0.0, 5.0) = 1.25;
uniform float rim_power : hint_range(0.5, 6.0) = 2.2;
uniform float emission_boost : hint_range(0.2, 5.0) = 1.18;
uniform float edge_softness : hint_range(0.0, 0.6) = 0.18;
uniform float seed_offset = 0.0;

varying vec3 v_obj_pos;
varying vec3 v_world_normal;

float hash31(vec3 p) {
	p = fract(p * 0.1031);
	p += dot(p, p.yzx + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise3d(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n000 = hash31(i);
	float n100 = hash31(i + vec3(1.0, 0.0, 0.0));
	float n010 = hash31(i + vec3(0.0, 1.0, 0.0));
	float n110 = hash31(i + vec3(1.0, 1.0, 0.0));
	float n001 = hash31(i + vec3(0.0, 0.0, 1.0));
	float n101 = hash31(i + vec3(1.0, 0.0, 1.0));
	float n011 = hash31(i + vec3(0.0, 1.0, 1.0));
	float n111 = hash31(i + vec3(1.0, 1.0, 1.0));
	float nx00 = mix(n000, n100, f.x);
	float nx10 = mix(n010, n110, f.x);
	float nx01 = mix(n001, n101, f.x);
	float nx11 = mix(n011, n111, f.x);
	return mix(mix(nx00, nx10, f.y), mix(nx01, nx11, f.y), f.z);
}

float fbm3d(vec3 p) {
	float v = 0.0;
	float a = 0.54;
	for (int i = 0; i < 3; i++) {
		v += a * noise3d(p);
		p = p * 2.04 + vec3(1.7, 3.1, 2.3);
		a *= 0.48;
	}
	return v;
}

void vertex() {
	vec3 sample_p = VERTEX * 2.4 + vec3(0.0, -TIME * scroll_speed * 0.55, seed_offset);
	float n = fbm3d(sample_p);
	vec3 displaced = VERTEX + NORMAL * ((n - 0.45) * puff_displacement);
	v_obj_pos = displaced;
	v_world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	VERTEX = displaced;
}

void fragment() {
	vec3 np = v_obj_pos * noise_scale + vec3(seed_offset, -TIME * scroll_speed * 0.72, seed_offset * 0.5);
	float fbm = fbm3d(np);

	// 3-tone quantized Studio Ghibli gouache cel shading with painterly brush breakup
	vec3 wn = normalize(v_world_normal);
	vec3 ld = normalize(sun_dir);
	float ndotl = dot(wn, ld) * 0.5 + 0.5;
	float shade = clamp(ndotl + (fbm - 0.5) * 0.28, 0.0, 1.0);
	float band_mid = smoothstep(0.28, 0.37, shade);
	float band_hi = smoothstep(0.60, 0.69, shade);
	vec3 gouache = mix(color_shadow.rgb, color_mid.rgb, band_mid);
	gouache = mix(gouache, color_highlight.rgb, band_hi);

	// Soft Fresnel rim glow
	float ndv = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
	float fresnel = pow(max(0.001, 1.0 - ndv), rim_power);
	vec3 final_col = gouache + rim_color.rgb * (fresnel * 0.62);

	// Procedural FBM edge dissolution + cloudy silhouette softness
	float dissolve_mask = smoothstep(dissolve - 0.10, dissolve + 0.22, fbm + 0.24 * ndv);
	float soft_silhouette = smoothstep(0.0, max(0.01, edge_softness), ndv);

	ALBEDO = final_col * emission_boost;
	ALPHA = clamp(dissolve_mask * soft_silhouette * alpha_fade * color_mid.a, 0.0, 1.0);
}
