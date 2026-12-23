shader_type spatial;
render_mode cull_disabled, unshaded, blend_mix, depth_draw_never;

uniform vec4 storm_color_primary : source_color = vec4(0.52, 0.14, 0.90, 0.48);
uniform vec4 storm_color_bright : source_color = vec4(0.95, 0.32, 0.88, 0.85);
uniform vec4 aurora_color_teal : source_color = vec4(0.24, 0.94, 0.88, 0.85);

varying vec3 v_world_pos;

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
		mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

void vertex() {
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float angle = atan(v_world_pos.z, v_world_pos.x);
	vec2 p1 = vec2(angle * 4.0 + TIME * 0.35, v_world_pos.y * 0.08 - TIME * 0.28);
	vec2 p2 = vec2(angle * 8.0 - TIME * 0.52, v_world_pos.y * 0.16 + TIME * 0.18);

	float n = noise(p1) * 0.65 + noise(p2) * 0.35;
	float bands = smoothstep(0.40, 0.82, n);

	// Dual counter-scrolling vortex ribbons & crisp swirling arcane veins (NaN-safe!)
	float vortex_wave = sin(angle * 10.0 + v_world_pos.y * 0.22 - TIME * 1.4) * 0.5 + 0.5;
	float lightning = pow(clamp(1.0 - abs(sin(angle * 6.0 + n * 3.0 - TIME * 0.85)), 0.001, 1.0), 16.0);
	// Next to the camera one bright vein would cover the whole screen: dim the veins and thin the wall there
	float cam_fade = smoothstep(3.0, 22.0, distance(v_world_pos, CAMERA_POSITION_WORLD));
	lightning *= mix(0.2, 1.0, cam_fade);
	float ground_ribbon = exp(-max(0.0, v_world_pos.y - 1.0) * 0.16);

	// Round 28: Shimmering vertical Starlight Aurora Curtains + Arcane Lattice near ground!
	float aurora_curtain = pow(clamp(sin(angle * 16.0 + sin(v_world_pos.y * 0.14 - TIME * 0.9) * 1.8 + TIME * 0.65) * 0.5 + 0.5, 0.001, 1.0), 3.0);
	float upper_mask = smoothstep(5.0, 22.0, max(0.0, v_world_pos.y));
	float hex_grid = abs(sin(angle * 32.0 + v_world_pos.y * 0.9)) * abs(sin(angle * 32.0 - v_world_pos.y * 0.9));
	float lattice = smoothstep(0.68, 0.96, hex_grid) * ground_ribbon * 0.55;

	float height_fade = 1.0 - smoothstep(12.0, 46.0, max(0.0, v_world_pos.y));
	float ndv = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
	float fresnel = pow(max(0.001, 1.0 - ndv), 1.6);

	vec3 arcane_cyan = vec3(0.45, 0.90, 1.0);
	vec3 col = mix(storm_color_primary.rgb, storm_color_bright.rgb, bands * 0.65 + fresnel * 0.42 + vortex_wave * 0.22);
	col += aurora_color_teal.rgb * (aurora_curtain * upper_mask * 0.62);
	col += arcane_cyan * (lightning * 0.95 + ground_ribbon * 0.42 + lattice);

	float alpha = clamp(storm_color_primary.a + bands * 0.22 + fresnel * 0.18 + lightning * 0.24 + ground_ribbon * 0.22 + aurora_curtain * upper_mask * 0.14, 0.16, 0.84) * height_fade;

	alpha *= mix(0.42, 1.0, cam_fade);

	ALBEDO = col * 1.18;
	ALPHA = alpha;
}
