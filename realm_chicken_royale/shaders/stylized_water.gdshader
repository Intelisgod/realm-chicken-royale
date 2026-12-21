shader_type spatial;
render_mode specular_schlick_ggx;

uniform sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec4 shallow_color : source_color = vec4(0.08, 0.52, 0.56, 0.72);
uniform vec4 mid_color : source_color = vec4(0.03, 0.30, 0.48, 0.86);
uniform vec4 deep_color : source_color = vec4(0.015, 0.13, 0.32, 0.94);
uniform vec3 foam_color : source_color = vec3(0.92, 0.98, 1.0);
uniform vec3 sun_dir = vec3(-0.42, 0.55, -0.72);
uniform vec3 glint_color : source_color = vec3(1.0, 0.94, 0.78);
uniform vec3 sky_reflect_color : source_color = vec3(0.46, 0.72, 0.94);
uniform float foam_boost : hint_range(0.4, 2.0) = 1.0;
uniform float shore_foam_depth : hint_range(0.2, 3.0) = 0.72;

varying vec3 v_world_pos;

float wave(vec2 p, float t) {
	return sin(p.x * 0.34 + t * 1.55) * cos(p.y * 0.40 - t * 1.18) * 0.5
		+ sin((p.x + p.y) * 0.21 - t * 0.92) * 0.5;
}

float fine_ripple(vec2 p, float t) {
	float a = sin(p.x * 1.45 + p.y * 0.82 - t * 1.95) * 0.5;
	float b = cos(p.x * 0.96 - p.y * 1.68 + t * 1.52) * 0.5;
	float c = sin((p.x - p.y * 0.7) * 2.35 + t * 2.25) * 0.35;
	return (a + b + c) * 0.74;
}

float caustic_layer(vec2 uv, float t) {
	float a = sin(uv.x * 0.85 + sin(uv.y * 0.62 + t * 1.1)) * cos(uv.y * 0.92 - t * 0.85);
	float b = sin((uv.x - uv.y) * 0.68 + t * 1.35);
	return pow(clamp((a * b) * 0.5 + 0.5, 0.0, 1.0), 2.8);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float dist = length(v_world_pos.xz);
	float inland_calm = mix(0.32, 1.0, smoothstep(260.0, 410.0, dist));
	float h = wave(v_world_pos.xz, TIME) * 0.14 * inland_calm;
	float h2 = sin(v_world_pos.x * 0.11 - v_world_pos.z * 0.13 + TIME * 0.85) * 0.06 * inland_calm;
	VERTEX.y += h + h2;
}

void fragment() {
	float dist = length(v_world_pos.xz);
	float inland_mask = 1.0 - smoothstep(260.0, 360.0, dist);
	float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
	float detail_fade = 1.0 - smoothstep(95.0, 320.0, cam_d);
	float close_fade = 1.0 - smoothstep(28.0, 115.0, cam_d);

	// Directional scrolling flow for inland river + lagoon
	vec2 flow_off = vec2(sin(v_world_pos.z * 0.04) * 0.5, TIME * 1.05) * inland_mask;
	vec2 wp_flow = v_world_pos.xz - flow_off;

	float w1 = wave(wp_flow * 0.85, TIME);
	float w2 = wave(wp_flow * 1.65 + vec2(5.2, -3.1), TIME * 1.15);
	float wf = fine_ripple(wp_flow * 1.15, TIME) * close_fade;
	float ripple = clamp((w1 * 0.45 + w2 * 0.35 + wf * 0.25) + 0.5, 0.0, 1.0);

	// Analytical multi-octave wave normal (assigned to view-space NORMAL to kill flat plastic glare!)
	float eps = 0.24;
	float wx = (wave((wp_flow + vec2(eps, 0.0)) * 0.85, TIME) - w1) * 0.72
		+ (fine_ripple((wp_flow + vec2(eps, 0.0)) * 1.15, TIME) * close_fade - wf) * 0.42;
	float wz = (wave((wp_flow + vec2(0.0, eps)) * 0.85, TIME) - w1) * 0.72
		+ (fine_ripple((wp_flow + vec2(0.0, eps)) * 1.15, TIME) * close_fade - wf) * 0.42;
	float nrm_amp = 0.68 * detail_fade;
	vec3 w_nrm = normalize(vec3(-wx * nrm_amp, 1.0, -wz * nrm_amp));
	NORMAL = normalize((VIEW_MATRIX * vec4(w_nrm, 0.0)).xyz);

	// Round 83: True Reverse-Z DEPTH_TEXTURE water_depth for rich Ghibli translucent turquoise-to-sapphire gradients
	float raw_depth = texture(depth_tex, SCREEN_UV).x;
	vec3 ndc_p = vec3(SCREEN_UV * 2.0 - 1.0, raw_depth);
	vec4 view_scene = INV_PROJECTION_MATRIX * vec4(ndc_p, 1.0);
	view_scene.xyz /= view_scene.w;
	float water_depth = max(0.0, (-view_scene.z) - (-VERTEX.z));
	float valid_depth_mask = 1.0 - step(55.0, water_depth);
	float depth_shore = (1.0 - smoothstep(0.04, shore_foam_depth, water_depth)) * valid_depth_mask;
	float depth_shallow_tint = (1.0 - smoothstep(0.0, 1.15, water_depth)) * valid_depth_mask;
	float depth_edge_alpha = mix(1.0, smoothstep(0.0, 0.36, water_depth), valid_depth_mask);

	float depth_mid_mix = smoothstep(0.22, 1.10, water_depth) * valid_depth_mask;
	float depth_deep_mix = smoothstep(0.95, 2.75, water_depth) * valid_depth_mask;
	float mid_mix = clamp(max(smoothstep(370.0, 465.0, dist), depth_mid_mix * 0.96), 0.0, 1.0);
	float deep_mix = clamp(max(smoothstep(465.0, 620.0, dist), depth_deep_mix * 0.85), 0.0, 1.0);

	// Painterly dual-band Miyazaki turquoise-to-emerald-cerulean cel-shimmer driven by true water_depth
	float cel_band_1 = smoothstep(0.36, 0.50, ripple);
	float cel_band_2 = smoothstep(0.66, 0.80, ripple);
	vec3 emerald_river = mix(mid_color.rgb, vec3(0.025, 0.34, 0.40), 0.58);
	vec3 effective_mid = mix(mid_color.rgb, emerald_river, inland_mask * 0.85);
	vec3 turq_band = mix(shallow_color.rgb, shallow_color.rgb * vec3(1.05, 1.12, 1.08) + vec3(0.01, 0.03, 0.03), cel_band_1 * 0.30 * detail_fade);
	vec3 ceru_band = mix(effective_mid, effective_mid * vec3(1.05, 1.12, 1.14) + vec3(0.01, 0.03, 0.04), cel_band_2 * 0.26 * detail_fade);
	vec3 water_col = mix(turq_band, ceru_band, mid_mix);
	water_col = mix(water_col, deep_color.rgb, deep_mix);
	water_col = mix(water_col, mix(shallow_color.rgb, sky_reflect_color, 0.18), cel_band_2 * (1.0 - deep_mix) * 0.11 * detail_fade);

	// Crisp stylized river-flow directional caustics inland + dual shimmering coastal caustics
	vec2 river_uv = wp_flow * 0.68 + vec2(sin(v_world_pos.z * 0.045) * 0.7, -TIME * 0.55);
	float c1 = caustic_layer(mix(v_world_pos.xz * 0.58, river_uv, inland_mask * 0.82), TIME);
	float c2 = caustic_layer(wp_flow * 0.92 + vec2(3.7, -2.4), -TIME * 0.88);
	float caustic = (c1 * 0.58 + c2 * 0.42) * (1.0 - deep_mix * 0.70) * detail_fade;
	water_col += mix(vec3(0.09, 0.25, 0.28), vec3(0.10, 0.28, 0.26), inland_mask) * caustic * 0.92;

	// Subtle crisp stylized ribbon-ripple lines flowing along inland river
	float streak = smoothstep(0.78, 0.94, sin(wp_flow.x * 2.2 + w1 * 2.8) * cos(wp_flow.y * 0.65 - TIME * 1.4) * 0.5 + 0.5);
	water_col = mix(water_col, foam_color * 0.92, streak * inland_mask * 0.14 * close_fade);

	// Luminous shallow margin tint
	water_col = mix(water_col, shallow_color.rgb * vec3(1.04, 1.12, 1.06), depth_shallow_tint * 0.22);

	// Animated organic depth-shore foam lace + subtle outer beach surf
	float coast_warp = wave(v_world_pos.xz * 0.11, TIME * 0.32) * 5.8;
	float surf_dist = dist + coast_warp;
	float shore_band = (1.0 - smoothstep(392.0, 488.0, dist)) * smoothstep(330.0, 395.0, dist);
	float foam_wave = sin(surf_dist * 0.44 - TIME * 1.85 + w1 * 2.2) * 0.5 + 0.5;
	float foam_wave2 = sin(surf_dist * 0.76 - TIME * 1.40 - w2 * 1.6) * 0.5 + 0.5;
	float lace_noise = smoothstep(0.36, 0.76, wave(wp_flow * 1.25 + vec2(TIME * 0.28, -TIME * 0.22), TIME * 0.78) * 0.5 + 0.5);
	float depth_ripple = sin(water_depth * 14.0 - TIME * 2.35 + w1 * 2.2) * 0.5 + 0.5;
	float depth_shore_foam = depth_shore * (0.34 + 0.66 * lace_noise) * mix(0.42, 1.0, smoothstep(0.32, 0.84, depth_ripple)) * foam_boost * mix(0.32, 1.0, detail_fade);
	float outer_surf_foam = shore_band * (smoothstep(0.58, 0.90, foam_wave) * (0.45 + 0.25 * lace_noise) + smoothstep(0.74, 0.96, foam_wave2) * 0.22) * foam_boost * mix(0.16, 1.0, detail_fade);
	float shore_foam = clamp(max(depth_shore_foam, outer_surf_foam) + smoothstep(0.68, 0.98, depth_shore) * 0.36, 0.0, 0.88);

	// Tamed, crisp stylized sparkle flecks & gentle Fresnel sheen (zero blown-out white glare!)
	vec3 view_dir = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);
	vec3 sun_n = normalize(sun_dir);
	vec3 half_vec = normalize(sun_n + view_dir);
	float raw_spec = pow(max(0.0, dot(w_nrm, half_vec)), 128.0);
	float sparkle_mask = smoothstep(0.52, 0.82, ripple);
	float sun_gleam = clamp(raw_spec * (0.35 + 0.65 * sparkle_mask) * 0.38, 0.0, 0.34) * detail_fade;
	float crest_sparkle = smoothstep(0.84, 0.97, ripple) * 0.14 * close_fade;
	float fresnel = pow(max(0.001, 1.0 - clamp(dot(w_nrm, view_dir), 0.0, 1.0)), 4.2);
	float horizon_grazing = pow(clamp(1.0 - abs(view_dir.y), 0.0, 1.0), 3.0);
	float sun_align = smoothstep(-0.10, 0.95, dot(normalize(vec3(-view_dir.x, 0.0, -view_dir.z) + vec3(0.0001)), normalize(vec3(sun_n.x, 0.0, sun_n.z) + vec3(0.0001))));
	float low_sun_weight = clamp(1.0 - clamp(sun_n.y, 0.0, 1.0) * 0.85, 0.15, 0.78);
	vec3 horizon_sheen = mix(sky_reflect_color, glint_color, clamp(0.24 * sun_align * low_sun_weight + 0.06 * (1.0 - sun_n.y), 0.0, 0.38));
	water_col = mix(water_col, horizon_sheen, clamp(fresnel * 0.14 + horizon_grazing * 0.05 * fresnel, 0.0, 0.18));
	water_col += glint_color * sun_gleam;
	water_col = mix(water_col, foam_color, clamp(shore_foam + crest_sparkle, 0.0, 0.82));

	ALBEDO = water_col;
	// Higher roughness + low PBR specular prevents giant flat white analytical-light glare discs
	ROUGHNESS = mix(0.46, 0.68, clamp(shore_foam, 0.0, 1.0));
	METALLIC = 0.0;
	SPECULAR = 0.10;
	// Translucent shallow water revealing riverbed pebbles, deepening smoothly into rich jewel teal/sapphire
	float base_alpha = mix(0.42, 0.91, clamp(mid_mix * 0.52 + deep_mix * 0.48, 0.0, 1.0));
	ALPHA = clamp(max(base_alpha * depth_edge_alpha, shore_foam * 0.90), 0.14, 0.96);
}
