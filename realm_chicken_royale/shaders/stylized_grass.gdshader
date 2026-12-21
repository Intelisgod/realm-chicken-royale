shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec3 base_color : source_color = vec3(0.055, 0.165, 0.045);
uniform vec3 tip_color : source_color = vec3(0.20, 0.40, 0.085);
uniform vec3 rim_tint : source_color = vec3(1.0, 0.95, 0.78);
uniform float rim_strength : hint_range(0.0, 1.0) = 0.24;
uniform float wind_speed : hint_range(0.2, 5.0) = 1.95;
uniform float wind_strength : hint_range(0.0, 0.5) = 0.15;
uniform float sway_scale : hint_range(0.02, 0.5) = 0.12;
uniform vec3 player_world_pos = vec3(9999.0, 0.0, 9999.0);
uniform float player_part_radius : hint_range(0.5, 4.5) = 1.75;
uniform float player_part_strength : hint_range(0.0, 1.5) = 0.52;
uniform bool is_wildflower = false;

// Biome splatmaps for seamless ground-matched grass tinting (zero neon-green mismatch!)
uniform sampler2D biome_splatmap_a : filter_linear, repeat_disable;
uniform sampler2D biome_splatmap_b : filter_linear, repeat_disable;
uniform float has_splatmaps = 0.0;
uniform float terrain_half_size = 576.0;
uniform float fade_start : hint_range(40.0, 220.0) = 112.0;
uniform float fade_end : hint_range(60.0, 260.0) = 172.0;

varying float v_height;
varying vec3 v_tint;
varying vec3 v_biome_base;
varying vec3 v_biome_tip;
varying float v_gust_wave;

void vertex() {
	// UV.y = 0 at tip, 1 at root (pinned to ground)
	v_height = clamp(1.0 - UV.y, 0.0, 1.0);
	v_tint = COLOR.rgb;

	vec3 world_pos = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;

	// Smooth distance shrink into ground before chunk visibility_range_end (zero abrupt pop-out!)
	vec3 cam_pos = INV_VIEW_MATRIX[3].xyz;
	float cam_d = length(cam_pos - world_pos);
	float dist_scale = 1.0 - smoothstep(fade_start, fade_end, cam_d);
	VERTEX *= dist_scale;

	// Biome-matched root/tip colors directly matching stylized_terrain.gdshader linear palette
	if (!is_wildflower) {
		vec3 b_base = base_color;
		vec3 b_tip = tip_color;
		if (has_splatmaps > 0.5) {
			vec2 suv = clamp((world_pos.xz + vec2(terrain_half_size)) / (terrain_half_size * 2.0), vec2(0.002), vec2(0.998));
			vec4 sp_a = textureLod(biome_splatmap_a, suv, 0.0);
			vec4 sp_b = textureLod(biome_splatmap_b, suv, 0.0);
			float autumn_w = sp_a.g;
			float snow_w = sp_a.b;
			float desert_w = sp_a.a;
			float oasis_w = sp_b.r;
			float forest_w = sp_b.g;
			float bank_w = sp_b.b;

			// Emerald Meadow
			vec3 m_base = vec3(0.052, 0.165, 0.044);
			vec3 m_tip = vec3(0.195, 0.395, 0.082);
			// Golden Autumn Sunstone (warm amber-ochre seamlessly blending with autumn ground!)
			vec3 a_base = vec3(0.24, 0.105, 0.032);
			vec3 a_tip = vec3(0.56, 0.30, 0.058);
			b_base = mix(m_base, a_base, autumn_w);
			b_tip = mix(m_tip, a_tip, autumn_w);
			// Ancient Spirit Forest (mossy jade-teal)
			b_base = mix(b_base, vec3(0.025, 0.118, 0.084), forest_w);
			b_tip = mix(b_tip, vec3(0.092, 0.285, 0.195), forest_w);
			// Frostpeak margin (frosted sage-blue)
			b_base = mix(b_base, vec3(0.24, 0.33, 0.42), snow_w * 0.85);
			b_tip = mix(b_tip, vec3(0.52, 0.64, 0.74), snow_w * 0.85);
			// Golden Dunes & Oasis
			vec3 d_base = mix(vec3(0.38, 0.24, 0.095), vec3(0.06, 0.22, 0.085), oasis_w);
			vec3 d_tip = mix(vec3(0.58, 0.42, 0.175), vec3(0.18, 0.42, 0.13), oasis_w);
			b_base = mix(b_base, d_base, desert_w);
			b_tip = mix(b_tip, d_tip, desert_w);
			// Damp mossy riverbank margin
			b_base = mix(b_base, vec3(0.055, 0.135, 0.058), bank_w * 0.48);
			b_tip = mix(b_tip, vec3(0.165, 0.31, 0.095), bank_w * 0.38);
		}
		v_biome_base = b_base;
		v_biome_tip = b_tip;
	} else {
		v_biome_base = v_tint;
		v_biome_tip = v_tint;
	}

	// 2-octave stylized meadow breeze: wide rolling macro wave + crisp blade flutter
	float macro_phase = world_pos.x * 0.042 + world_pos.z * 0.036 + TIME * (wind_speed * 0.62);
	float macro_wave = sin(macro_phase) * 0.5 + 0.5;
	float micro_phase = world_pos.x * sway_scale + world_pos.z * sway_scale * 0.85 + TIME * wind_speed;
	float gust = sin(micro_phase) * 0.58 + cos(micro_phase * 1.7 + world_pos.z * 0.08) * 0.42;
	float total_sway = gust * (0.65 + 0.65 * macro_wave);
	v_gust_wave = macro_wave;
	float bend = v_height * v_height * wind_strength * (is_wildflower ? 0.78 : 1.0) * dist_scale;
	VERTEX.x += total_sway * bend;
	VERTEX.z += total_sway * bend * 0.58;
	VERTEX.y -= abs(total_sway) * bend * 0.18;

	// Round 78: Radial player & pony grass/flower parting!
	vec2 to_blade = world_pos.xz - player_world_pos.xz;
	float dist_p = length(to_blade);
	float vert_ok = step(abs(world_pos.y - player_world_pos.y), 2.5);
	float part_amt = (1.0 - smoothstep(0.18, player_part_radius, dist_p)) * vert_ok * v_height * player_part_strength * dist_scale;
	if (part_amt > 0.001) {
		vec2 push_xz = (dist_p > 0.001) ? (to_blade / dist_p) : vec2(1.0, 0.0);
		vec3 world_push = vec3(push_xz.x, -0.35, push_xz.y) * part_amt;
		mat3 inv_basis = transpose(mat3(MODEL_MATRIX));
		VERTEX += inv_basis * world_push;
	}
}

void fragment() {
	float h = clamp(v_height, 0.001, 1.0);
	vec3 col;
	vec3 effective_rim = rim_tint;
	if (is_wildflower) {
		col = mix(v_tint * 0.72, v_tint * 1.16, pow(h, 0.75));
	} else {
		// Smooth root-to-tip gradient anchored to biome ground color
		col = mix(v_biome_base, v_biome_tip, pow(h, 0.90));
		// Apply subtle per-instance warm/cool lightness variation (v_tint stored near neutral 0.85..1.15)
		float var_w = has_splatmaps > 0.5 ? 0.55 : 0.72;
		vec3 tint_mul = has_splatmaps > 0.5 ? clamp(v_tint, vec3(0.72), vec3(1.28)) : (v_tint * 1.35);
		col *= mix(vec3(1.0), tint_mul, var_w);
		// Harmonize rim sheen with the blade's own biome tip color so autumn stays warm gold
		effective_rim = mix(v_biome_tip * 1.45, rim_tint, 0.52);
	}
	// Rolling sunlight sheen across wind crests & time-of-day tip warmth
	float fres = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.6);
	col += effective_rim * (v_gust_wave * 0.09 + fres * rim_strength * 0.72) * h;
	ALBEDO = col;
	ROUGHNESS = mix(0.88, 0.56, h);
	METALLIC = 0.0;
	SPECULAR = 0.16;
	BACKLIGHT = mix(col, effective_rim, 0.30) * 0.32 * h;
}
