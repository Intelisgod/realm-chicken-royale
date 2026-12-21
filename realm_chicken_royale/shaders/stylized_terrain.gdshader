shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

// Wave 3 + Round 53: Triple 256x256 RGBA8 Biome Splatmaps generated directly from TerrainMath (100% CPU/GPU parity across 6 Biomes!)
// biome_splatmap_a: R=road, G=autumn, B=snow, A=desert
// biome_splatmap_b: R=oasis_green, G=ancient_forest, B=river_bank, A=mountain_rock
// biome_splatmap_c: R=volcanic_caldera, G=lava_vein, B=volcanic_ash, A=obsidian_basin
uniform sampler2D biome_splatmap_a : filter_linear, repeat_disable;
uniform sampler2D biome_splatmap_b : filter_linear, repeat_disable;
uniform sampler2D biome_splatmap_c : filter_linear, repeat_disable;
uniform float has_splatmaps = 0.0;
uniform float terrain_half_size = 576.0;
uniform vec3 sun_dir = vec3(-0.42, 0.72, -0.55);

varying vec3 v_world_pos;
varying vec3 v_world_norm;
varying vec4 v_weights;

vec2 hash22(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453123);
}

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

// Grid-free 2D Simplex Noise (eliminates square axis-aligned tiling artifacts at any altitude)
float noise2(vec2 p) {
	const float K1 = 0.366025404; // (sqrt(3) - 1) / 2
	const float K2 = 0.211324865; // (3 - sqrt(3)) / 6
	vec2 i = floor(p + (p.x + p.y) * K1);
	vec2 a = p - i + (i.x + i.y) * K2;
	vec2 o = (a.x > a.y) ? vec2(1.0, 0.0) : vec2(0.0, 1.0);
	vec2 b = a - o + K2;
	vec2 c = a - 1.0 + 2.0 * K2;
	vec3 h = max(0.5 - vec3(dot(a, a), dot(b, b), dot(c, c)), 0.0);
	vec2 ga = hash22(i) * 2.0 - 1.0;
	vec2 gb = hash22(i + o) * 2.0 - 1.0;
	vec2 gc = hash22(i + 1.0) * 2.0 - 1.0;
	vec3 n = h * h * h * h * vec3(dot(a, ga), dot(b, gb), dot(c, gc));
	return clamp(dot(n, vec3(70.0)) * 0.5 + 0.5, 0.0, 1.0);
}

float fbm(vec2 p) {
	const mat2 rot = mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80));
	float v = 0.0;
	v += 0.55 * noise2(rot * p);
	p = rot * p * 2.13;
	v += 0.30 * noise2(p);
	p = rot * p * 2.07;
	v += 0.15 * noise2(p);
	return v;
}

// Organic irregular Voronoi cobblestones with exact uniform mortar edge distance.
// Returns vec3(edge_dist, cell_hash, center_dist).
vec3 voronoi_cobble(vec2 x) {
	vec2 n = floor(x);
	vec2 f = fract(x);
	vec2 mg = vec2(0.0);
	vec2 mr = vec2(8.0);
	float md = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = vec2(float(i), float(j));
			vec2 o = hash22(n + g) * 0.72 + vec2(0.14);
			vec2 r = g + o - f;
			float d = dot(r, r);
			if (d < md) {
				md = d;
				mr = r;
				mg = g;
			}
		}
	}
	float edge_d = 8.0;
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 g = mg + vec2(float(i), float(j));
			vec2 o = hash22(n + g) * 0.72 + vec2(0.14);
			vec2 r = g + o - f;
			vec2 diff = r - mr;
			if (dot(diff, diff) > 0.0001) {
				edge_d = min(edge_d, dot(0.5 * (mr + r), normalize(diff)));
			}
		}
	}
	return vec3(edge_d, hash21(n + mg), sqrt(md));
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	v_world_norm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	v_weights = COLOR;
}

void fragment() {
	float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
	float near_fade = 1.0 - smoothstep(28.0, 95.0, cam_d);
	float mid_fade = 1.0 - smoothstep(75.0, 240.0, cam_d);
	float brush_fade = 1.0 - smoothstep(135.0, 410.0, cam_d);

	// Multi-scale painterly noise breakup
	float n_macro = fbm(v_world_pos.xz * 0.018);
	float n_med = fbm(v_world_pos.xz * 0.11 + vec2(n_macro * 0.8, -n_macro * 0.6));
	float n_micro = fbm(v_world_pos.xz * 0.42);
	float n_fine = mix(0.5, noise2(v_world_pos.xz * 1.95 + vec2(n_micro * 0.65, -n_micro * 0.55)), near_fade);
	float n_stroke = fbm(vec2(v_world_pos.x * 0.18 + n_macro * 0.45, v_world_pos.z * 0.42));
	// Painterly Ghibli directional gouache brush-stroke variation
	vec2 brush_uv = vec2(v_world_pos.x * 0.14 + v_world_pos.z * 0.08 + n_macro * 0.55, v_world_pos.z * 0.34 - v_world_pos.x * 0.09);
	float n_brush = fbm(brush_uv);
	float sun_slope = clamp(dot(normalize(v_world_norm), normalize(sun_dir)) * 0.5 + 0.5, 0.0, 1.0);
	float brush_hi = smoothstep(0.44, 0.80, n_brush * 0.58 + n_stroke * 0.42) * sun_slope * brush_fade;
	float crevice_cool = smoothstep(0.56, 0.18, n_macro * 0.50 + sun_slope * 0.50) * smoothstep(0.30, 0.76, 1.0 - n_brush * 0.5 + n_micro * 0.5);
	float dapple = (n_fine - 0.5) * 0.18 + (n_micro - 0.5) * 0.16 * mid_fade;

	// Sample exact CPU-authored 256x256 splatmaps (with graceful vertex-weight fallback)
	vec2 splat_uv = clamp((v_world_pos.xz + vec2(terrain_half_size)) / (terrain_half_size * 2.0), vec2(0.002), vec2(0.998));
	vec4 sp_a = texture(biome_splatmap_a, splat_uv);
	vec4 sp_b = texture(biome_splatmap_b, splat_uv);
	vec4 sp_c = texture(biome_splatmap_c, splat_uv);

	float edge_jitter = (n_med - 0.5) * 0.22 + (n_micro - 0.5) * 0.12 * mid_fade;
	float road_raw = mix(clamp(v_weights.r, 0.0, 1.0), sp_a.r, has_splatmaps);
	float road_w = smoothstep(0.24, 0.72, road_raw + (n_micro - 0.5) * 0.26 * mid_fade);
	float autumn_w = clamp(mix(clamp(v_weights.g, 0.0, 1.0), sp_a.g, has_splatmaps) + edge_jitter * 0.35, 0.0, 1.0);
	float snow_w = clamp(mix(clamp(v_weights.a, 0.0, 1.0), sp_a.b, has_splatmaps) + edge_jitter * 0.30, 0.0, 1.0);

	float fb_desert_d = length(v_world_pos.xz - vec2(236.0, 214.0));
	float fb_desert_w = (1.0 - clamp((fb_desert_d - 128.0) / 102.0, 0.0, 1.0)) * (1.0 - snow_w);
	float desert_w = clamp(mix(fb_desert_w, sp_a.a, has_splatmaps) + edge_jitter * 0.30, 0.0, 1.0);

	float oasis_w = mix(0.0, sp_b.r, has_splatmaps);
	float ancient_forest_w = clamp(mix(0.0, sp_b.g, has_splatmaps) + edge_jitter * 0.28, 0.0, 1.0);
	float river_bank_w = clamp(mix(0.0, sp_b.b, has_splatmaps) + (n_micro - 0.5) * 0.22 * mid_fade, 0.0, 1.0);
	float m_rock_w = mix(0.0, sp_b.a, has_splatmaps);

	float fb_volc_d = length(v_world_pos.xz - vec2(18.0, -328.0));
	float fb_volc_w = 1.0 - clamp((fb_volc_d - 78.0) / 48.0, 0.0, 1.0);
	float volcanic_w = mix(fb_volc_w, sp_c.r, has_splatmaps);
	float lava_vein_w = mix(0.0, sp_c.g, has_splatmaps);
	float volc_ash_w = mix(0.0, sp_c.b, has_splatmaps);
	float volc_basin_w = mix(0.0, sp_c.a, has_splatmaps);

	// 1. Emerald Meadow (Biome #1 — painterly sunlit Ghibli pasture grass + sky-tinted crevices)
	vec3 grass_deep = vec3(0.030, 0.132, 0.040);
	vec3 grass_bright = vec3(0.088, 0.258, 0.054);
	vec3 grass_sun = vec3(0.188, 0.348, 0.068);
	vec3 grass_clover = vec3(0.052, 0.205, 0.072);
	vec3 grass_col = mix(grass_deep, grass_bright, smoothstep(0.22, 0.78, n_macro * 0.58 + n_med * 0.26 + n_micro * 0.16));
	grass_col = mix(grass_col, grass_clover, smoothstep(0.58, 0.86, n_med * 0.6 + n_fine * 0.4) * 0.32 * mid_fade);
	grass_col = mix(grass_col, grass_sun, clamp(smoothstep(0.58, 0.86, n_stroke) * 0.28 + brush_hi * 0.28, 0.0, 0.48));
	grass_col = mix(grass_col, vec3(0.022, 0.118, 0.068), crevice_cool * 0.30);
	grass_col *= (1.0 + dapple * 0.85);

	// 2. Golden Autumn Sunstone (Biome #2 — rich painterly ochre, amber & fallen-leaf russet dapple)
	vec3 autumn_shade = vec3(0.185, 0.076, 0.028);
	vec3 autumn_mid = vec3(0.39, 0.182, 0.036);
	vec3 autumn_sun = vec3(0.52, 0.268, 0.052);
	vec3 autumn_leaf = vec3(0.46, 0.145, 0.026);
	vec3 autumn_col = mix(autumn_shade, autumn_mid, smoothstep(0.22, 0.78, n_med * 0.42 + n_macro * 0.38 + n_micro * 0.20));
	float leaf_patch = smoothstep(0.56, 0.84, n_micro * 0.55 + n_fine * 0.45) * mid_fade;
	autumn_col = mix(autumn_col, autumn_leaf, leaf_patch * 0.42);
	autumn_col = mix(autumn_col, autumn_sun, brush_hi * 0.34);
	autumn_col = mix(autumn_col, vec3(0.16, 0.075, 0.058), crevice_cool * 0.28);
	autumn_col *= (1.0 + dapple * 0.95);
	vec3 meadow_col = mix(grass_col, autumn_col, autumn_w);

	// 3. Deep Ancient Spirit Forest (Biome #5 — SW / Far-West mossy jade & bioluminescent teal floor)
	vec3 forest_deep = vec3(0.018, 0.095, 0.072);
	vec3 forest_jade = vec3(0.042, 0.195, 0.132);
	vec3 forest_moss_glow = vec3(0.085, 0.34, 0.24);
	vec3 forest_col = mix(forest_deep, forest_jade, smoothstep(0.22, 0.78, n_macro * 0.55 + n_med * 0.25 + n_micro * 0.20));
	float spirit_moss_fleck = smoothstep(0.70, 0.90, n_stroke * 0.55 + n_fine * 0.45);
	forest_col = mix(forest_col, forest_moss_glow, spirit_moss_fleck * 0.45);
	forest_col *= (1.0 + dapple * 0.75);
	meadow_col = mix(meadow_col, forest_col, ancient_forest_w);

	// 4. Northern Frostpeak Alpine Snow (Biome #3 — NW Frostpeak sunlit ivory facets & cerulean sky crevices)
	vec3 snow_shadow = vec3(0.28, 0.42, 0.66);
	vec3 snow_bright = vec3(0.62, 0.75, 0.90);
	vec3 snow_sparkle = vec3(0.84, 0.90, 0.96);
	vec3 snow_col = mix(snow_shadow, snow_bright, smoothstep(0.22, 0.78, n_macro * 0.60 + n_med * 0.22 + n_micro * 0.18));
	snow_col = mix(snow_col, snow_sparkle, clamp(smoothstep(0.62, 0.88, n_stroke) * 0.34 + brush_hi * 0.24, 0.0, 0.48));
	snow_col = mix(snow_col, vec3(0.24, 0.37, 0.64), crevice_cool * 0.30);
	meadow_col = mix(meadow_col, snow_col, snow_w);

	// 5. Southeastern Golden Dunes & Emerald Mirage Oasis (Biome #4)
	float dune_ripple = 0.5 + 0.5 * sin(v_world_pos.x * 0.48 + v_world_pos.z * 0.32 + n_macro * 5.2 + n_micro * 1.4);
	vec3 dune_shade = vec3(0.40, 0.21, 0.082);
	vec3 dune_gold = vec3(0.66, 0.43, 0.142);
	vec3 dune_crest = vec3(0.82, 0.60, 0.240);
	vec3 desert_col = mix(dune_shade, dune_gold, smoothstep(0.20, 0.78, n_macro * 0.56 + dune_ripple * 0.44));
	desert_col = mix(desert_col, dune_crest, clamp(smoothstep(0.62, 0.92, dune_ripple * 0.65 + n_stroke * 0.35) * 0.36 + brush_hi * 0.22, 0.0, 0.48));
	desert_col = mix(desert_col, vec3(0.34, 0.17, 0.112), crevice_cool * 0.26);
	vec3 oasis_grass = mix(vec3(0.055, 0.24, 0.095), vec3(0.14, 0.38, 0.12), smoothstep(0.25, 0.80, n_micro));
	desert_col = mix(desert_col, oasis_grass, oasis_w * 0.88);
	meadow_col = mix(meadow_col, desert_col, desert_w);

	// 6. Northern Calcifer Volcanic Caldera (Biome #6)
	float basalt_grain = fbm(v_world_pos.xz * 0.56);
	vec3 obsidian_dark = vec3(0.042, 0.038, 0.048);
	vec3 basalt_warm = vec3(0.125, 0.098, 0.092);
	vec3 volcanic_ash = mix(vec3(0.24, 0.14, 0.075), vec3(0.42, 0.24, 0.105), smoothstep(0.22, 0.82, n_macro * 0.55 + n_micro * 0.45));
	vec3 volcanic_col = mix(obsidian_dark, basalt_warm, smoothstep(0.20, 0.80, basalt_grain * 0.65 + n_macro * 0.35));
	volcanic_col = mix(volcanic_col, volcanic_ash, clamp(volc_ash_w * 0.72 + n_stroke * 0.22 * (1.0 - volc_basin_w), 0.0, 0.85));
	volcanic_col = mix(volcanic_col, obsidian_dark * 0.92 + vec3(0.02, 0.015, 0.025), volc_basin_w * 0.55);
	meadow_col = mix(meadow_col, volcanic_col, volcanic_w);

	// Wet Riverbanks & Riverbed Pebbles (carved Ghibli river network + Central Lagoon shore)
	float pebble_pat = fbm(v_world_pos.xz * 1.65);
	float pebble_grain = mix(0.5, noise2(v_world_pos.xz * 4.2), near_fade);
	vec3 river_moss = mix(vec3(0.068, 0.105, 0.062), vec3(0.20, 0.185, 0.138), smoothstep(0.22, 0.78, pebble_pat * 0.7 + pebble_grain * 0.3));
	river_moss = mix(river_moss, vec3(0.26, 0.23, 0.17), smoothstep(0.68, 0.90, pebble_grain) * 0.35 * near_fade);
	float river_wet = 1.0 - smoothstep(-2.15, -0.35, v_world_pos.y);
	river_moss = mix(river_moss, river_moss * 0.52, river_wet * 0.85);
	meadow_col = mix(meadow_col, river_moss, river_bank_w * (0.58 + 0.38 * river_wet));

	// Organic, rounded Voronoi storybook cobblestones (with crisp mortar, warm/cool variation & bevel height!)
	vec3 cobble_stone = vec3(0.18, 0.17, 0.155);
	float cobble_bevel = 0.0;
	float mortar_mask = 0.0;
	if (road_raw > 0.02) {
		float stone_scale = mix(1.52, 1.08, clamp(desert_w * 1.15, 0.0, 1.0));
		vec2 warp = vec2(noise2(v_world_pos.xz * 2.1 + vec2(3.7, 1.2)), noise2(v_world_pos.xz * 2.1 + vec2(-2.4, 5.8))) - vec2(0.5);
		vec3 vc = voronoi_cobble(v_world_pos.xz * stone_scale + warp * 0.16);
		float edge_d = vc.x;
		float stone_id = vc.y;
		float stone_id2 = fract(stone_id * 17.31 + 0.37);

		// Crisp uniform mortar groove + soft rounded stone dome bevel
		mortar_mask = 1.0 - smoothstep(0.045, 0.115, edge_d);
		cobble_bevel = smoothstep(0.04, 0.26, edge_d) * (0.86 + 0.28 * stone_id2);
		float stone_edge_hi = smoothstep(0.10, 0.20, edge_d) * (1.0 - smoothstep(0.22, 0.38, edge_d));

		// Warm limestone, cool slate, and dusty ochre-tan storybook stone palette
		vec3 st_cool = vec3(0.145, 0.158, 0.175);
		vec3 st_warm = vec3(0.255, 0.228, 0.188);
		vec3 st_tan = vec3(0.225, 0.190, 0.150);
		vec3 base_st = mix(st_cool, st_warm, smoothstep(0.15, 0.85, stone_id));
		base_st = mix(base_st, st_tan, smoothstep(0.55, 0.95, stone_id2) * 0.45);
		// Subtle micro surface grain and crown highlight
		base_st *= 0.86 + 0.22 * n_micro + (n_fine - 0.5) * 0.14 * near_fade;
		base_st += vec3(0.032, 0.030, 0.025) * stone_edge_hi * near_fade;
		base_st *= 0.92 + 0.16 * cobble_bevel;

		// Mossy warm earth mortar (greener in meadow/forest, darker in center)
		vec3 mortar_dirt = vec3(0.055, 0.050, 0.044);
		vec3 mortar_moss = vec3(0.042, 0.115, 0.038);
		float moss_amt = smoothstep(0.42, 0.78, n_macro * 0.6 + n_med * 0.4 + ancient_forest_w * 0.4) * (1.0 - road_raw * 0.35);
		vec3 mortar_col = mix(mortar_dirt, mortar_moss, clamp(moss_amt, 0.0, 0.78));
		cobble_stone = mix(base_st, mortar_col, mortar_mask * 0.88);
		cobble_stone = mix(cobble_stone, snow_col * 0.92, snow_w * (0.28 + 0.36 * mortar_mask));

		// Warm hand-laid Sandstone Desert flagstones for Oasis Bazaar Forge & SE highway
		vec3 sand_a = vec3(0.48, 0.31, 0.14);
		vec3 sand_b = vec3(0.68, 0.49, 0.24);
		vec3 sand_paver = mix(sand_a, sand_b, stone_id * 0.72 + n_micro * 0.28);
		sand_paver *= 0.92 + 0.14 * cobble_bevel + (n_fine - 0.5) * 0.12 * near_fade;
		sand_paver = mix(sand_paver, vec3(0.30, 0.19, 0.09), mortar_mask * 0.76);
		cobble_stone = mix(cobble_stone, sand_paver, clamp(desert_w * 1.15, 0.0, 1.0));
	}

	// Warm coastal sand with subtle wind ripples & wet shoreline band
	float ripple = 0.5 + 0.5 * sin(v_world_pos.x * 1.4 + v_world_pos.z * 1.1 + n_micro * 3.0);
	vec3 sand_col = mix(vec3(0.40, 0.32, 0.15), vec3(0.26, 0.20, 0.09), n_micro * 0.65 + ripple * 0.35);
	float wet_shore = 1.0 - smoothstep(-1.8, -0.75, v_world_pos.y);
	sand_col = mix(sand_col, sand_col * 0.58, wet_shore * 0.75);

	// Round 93: True Normal-Weighted Triplanar Stratified Cliff & Alpine Rock Projection
	// Gated on rock_blend > 0.04 so flat meadows pay zero extra ALU while steep mountain/caldera/canyon faces have zero vertical UV stretching!
	vec3 w_nrm_base = normalize(v_world_norm);
	float slope = clamp(1.0 - smoothstep(0.66, 0.88, w_nrm_base.y), 0.0, 1.0);
	float rock_blend = clamp(max(slope, m_rock_w * 0.82), 0.0, 1.0);
	float strata = 0.5;
	float cliff_bump_h = 0.0;
	vec3 cliff_col = vec3(0.11, 0.115, 0.13);
	if (rock_blend > 0.04) {
		vec3 tri_w = pow(abs(w_nrm_base), vec3(4.0));
		tri_w /= max(tri_w.x + tri_w.y + tri_w.z, 0.0001);
		vec2 uv_x = v_world_pos.zy * vec2(0.16, 0.24);
		vec2 uv_z = v_world_pos.xy * vec2(0.16, 0.24);
		vec2 uv_y = v_world_pos.xz * 0.14;

		// Triplanar macro rock grain + organic 3D-warped strata (eliminates artificial horizontal zebra scanlines on distant snow peaks!)
		float tri_grain = fbm(uv_x) * tri_w.x + fbm(uv_z) * tri_w.z + n_med * tri_w.y;
		float tri_detail = mix(0.5, noise2(uv_x * 3.8) * tri_w.x + noise2(uv_z * 3.8) * tri_w.z + n_micro * tri_w.y, mid_fade);
		float strata_warp = tri_grain * 6.4 + n_macro * 4.6 + n_med * 1.8;
		float strata_band = 0.5 + 0.5 * sin(v_world_pos.y * 0.85 + strata_warp);
		float strata_step = smoothstep(0.22, 0.78, strata_band);
		float crack_x = abs(fbm(uv_x * 2.1 + vec2(0.0, strata_band * 0.35)) - 0.5);
		float crack_z = abs(fbm(uv_z * 2.1 + vec2(0.0, strata_band * 0.35)) - 0.5);
		float tri_crack = 1.0 - smoothstep(0.025, 0.11, crack_x * tri_w.x + crack_z * tri_w.z + 0.22 * tri_w.y);
		strata = clamp(strata_step * 0.62 + tri_detail * 0.38, 0.0, 1.0);
		cliff_bump_h = clamp(strata_step * 0.45 + tri_detail * 0.40 - tri_crack * 0.40, 0.0, 1.0);

		float cliff_tone = clamp(tri_grain * 0.66 + strata_step * 0.22 + (tri_detail - 0.5) * 0.18, 0.0, 1.0);
		cliff_col = mix(vec3(0.068, 0.074, 0.095), vec3(0.205, 0.195, 0.210), cliff_tone);
		vec3 alpine_rock = mix(vec3(0.26, 0.36, 0.52), vec3(0.68, 0.78, 0.90), clamp(tri_grain * 0.74 + strata_step * 0.16 + sun_slope * 0.18, 0.0, 1.0));
		cliff_col = mix(cliff_col, alpine_rock, snow_w * 0.90);
		vec3 sandstone_cliff = mix(vec3(0.34, 0.145, 0.068), vec3(0.62, 0.32, 0.135), clamp(strata_step * 0.62 + tri_grain * 0.38, 0.0, 1.0));
		cliff_col = mix(cliff_col, sandstone_cliff, desert_w * 0.88);
		vec3 mossy_cliff = mix(vec3(0.042, 0.088, 0.068), vec3(0.115, 0.215, 0.145), clamp(tri_grain * 0.62 + strata_step * 0.38, 0.0, 1.0));
		cliff_col = mix(cliff_col, mossy_cliff, ancient_forest_w * 0.82);
		vec3 volcanic_cliff = mix(vec3(0.046, 0.040, 0.052), vec3(0.21, 0.12, 0.092), clamp(strata_step * 0.50 + tri_grain * 0.50, 0.0, 1.0));
		cliff_col = mix(cliff_col, volcanic_cliff, volcanic_w * 0.92);

		// Deepen triplanar rock crevices & dust upper flatter ledges with biome snow/moss/sand
		cliff_col *= mix(1.0, 0.56, tri_crack * 0.82);
		cliff_col += vec3(0.055, 0.048, 0.040) * smoothstep(0.50, 0.86, sun_slope) * strata_step * mid_fade;
		float ledge_dust = smoothstep(0.60, 0.84, w_nrm_base.y + (tri_grain - 0.5) * 0.14);
		vec3 ledge_col = mix(grass_bright * 0.92, snow_sparkle * 0.92, snow_w);
		ledge_col = mix(ledge_col, dune_gold * 0.90, desert_w);
		ledge_col = mix(ledge_col, forest_jade * 0.95, ancient_forest_w);
		ledge_col = mix(ledge_col, volcanic_ash * 0.85, volcanic_w);
		cliff_col = mix(cliff_col, ledge_col, ledge_dust * 0.36);
	}

	// Blend layers cleanly
	float sand_w = clamp((1.0 - smoothstep(-1.5, 1.25, v_world_pos.y)) * (1.0 - river_bank_w * 0.65) * (1.0 - volcanic_w * 0.88), 0.0, 1.0);
	float effective_road = road_w * (1.0 - river_wet * 0.75) * (1.0 - rock_blend);

	vec3 final_col = mix(meadow_col, sand_col, sand_w * 0.85);
	final_col = mix(final_col, cobble_stone, road_w * (1.0 - river_wet * 0.75));
	final_col = mix(final_col, cliff_col, rock_blend);

	// Glowing Calcifer molten caldera rim veins (gated cleanly inside dark volcanic basalt so veins never bleed into snow/sand borders!)
	float vein_crack = abs(fbm(v_world_pos.xz * 0.14 + vec2(n_macro * 0.85, -n_macro * 0.65)) - 0.5);
	float vein_mask = 1.0 - smoothstep(0.008, 0.024, vein_crack);
	float magma_glow = clamp(lava_vein_w * vein_mask * smoothstep(0.32, 0.72, volcanic_w), 0.0, 1.0);
	float magma_pulse = 0.84 + 0.16 * sin(TIME * 2.1 + v_world_pos.x * 0.15 + v_world_pos.z * 0.12);
	vec3 magma_col = mix(vec3(0.78, 0.14, 0.03), vec3(1.0, 0.48, 0.08), clamp(vein_mask * 0.75 + n_micro * 0.25, 0.0, 1.0));
	final_col = mix(final_col, magma_col, magma_glow * 0.82);

	// Subtle tangent-free bump normal perturbation for cobblestone bevels, triplanar cliff strata & painterly ground relief
	if (near_fade > 0.01) {
		float terrain_h = n_micro * 0.55 + n_fine * 0.45 + dune_ripple * 0.25 * desert_w + cliff_bump_h * 0.85 * rock_blend + pebble_grain * 0.35 * river_bank_w;
		float bump_h = mix(terrain_h, cobble_bevel * 1.45 + n_fine * 0.15, effective_road);
		float bump_str = mix(mix(0.08, 0.22, rock_blend), 0.24, effective_road) * near_fade;
		vec3 w_nrm = w_nrm_base;
		vec3 dpdx = dFdx(v_world_pos);
		vec3 dpdy = dFdy(v_world_pos);
		float dhdx = dFdx(bump_h);
		float dhdy = dFdy(bump_h);
		vec3 r1 = cross(dpdy, w_nrm);
		vec3 r2 = cross(w_nrm, dpdx);
		float det = dot(dpdx, r1);
		if (abs(det) > 1e-6) {
			vec3 surf_grad = sign(det) * (dhdx * r1 + dhdy * r2) / max(abs(det), 1e-5);
			w_nrm = normalize(w_nrm - clamp(surf_grad * bump_str, vec3(-0.65), vec3(0.65)));
			NORMAL = normalize((VIEW_MATRIX * vec4(w_nrm, 0.0)).xyz);
		}
	}

	ALBEDO = final_col;
	float base_rough = mix(0.89, 0.62, rock_blend * 0.45);
	float cobble_rough = mix(0.58, 0.90, mortar_mask);
	base_rough = mix(base_rough, cobble_rough, effective_road * 0.85);
	base_rough = mix(base_rough, 0.54, snow_w * (1.0 - rock_blend));
	base_rough = mix(base_rough, 0.50, volc_basin_w * (1.0 - magma_glow));
	base_rough = mix(base_rough, 0.24, magma_glow);
	float wetness = max(wet_shore * sand_w * 0.85, river_wet * river_bank_w * 0.88);
	ROUGHNESS = mix(base_rough, 0.24, wetness);
	METALLIC = 0.0;
	vec3 forest_emit = vec3(0.03, 0.18, 0.14) * ancient_forest_w * spirit_moss_fleck * (1.0 - rock_blend) * (1.0 - road_w) * 0.35;
	vec3 magma_emit = magma_col * magma_glow * magma_pulse * 0.85;
	EMISSION = forest_emit + magma_emit;
}
