shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform int mode = 0; // 0 = Ground/Planar Floral Mandala, 1 = Spirit Barrier Dome, 2 = Vertical Lantern Wash
uniform vec4 rune_color : source_color = vec4(1.0, 0.84, 0.38, 1.0);
uniform vec4 wash_color : source_color = vec4(0.45, 0.84, 0.96, 0.42);
uniform vec4 accent_color : source_color = vec4(1.0, 0.96, 0.84, 1.0);
uniform float spin_speed : hint_range(-4.0, 4.0) = 0.85;
uniform float petal_count : hint_range(4.0, 16.0) = 8.0;
uniform float alpha_fade : hint_range(0.0, 1.0) = 1.0;
uniform float inner_wash : hint_range(0.0, 1.0) = 0.36;
uniform float emission_boost : hint_range(0.2, 5.0) = 1.55;
uniform float ring_thickness : hint_range(0.005, 0.08) = 0.024;

float hash21(vec2 p) {
	p = fract(p * vec2(127.1, 311.7));
	p += dot(p, p + 34.12);
	return fract(p.x * p.y);
}

float noise2d(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(hash21(i), hash21(i + vec2(1.0, 0.0)), f.x),
		mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), f.x),
		f.y
	);
}

float band_ring(float r, float target_r, float w) {
	return 1.0 - smoothstep(w * 0.45, w, abs(r - target_r));
}

void fragment() {
	vec3 col = wash_color.rgb;
	float out_alpha = 0.0;

	if (mode == 1) {
		// Pastel-sky hexagon / floral petal spirit barrier dome (Shield Ward)
		float ndv = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0);
		float fresnel = pow(max(0.001, 1.0 - ndv), 1.85);
		float u_ang = UV.x * TAU;
		float v_lat = UV.y * PI;
		float hex_a = abs(sin(u_ang * 6.0 + TIME * spin_speed));
		float hex_b = abs(sin(u_ang * 6.0 - v_lat * 5.0 - TIME * spin_speed * 0.6));
		float hex_c = abs(sin(v_lat * 6.0 + TIME * 0.7));
		float lattice = smoothstep(0.76, 0.97, max(hex_a * hex_c, hex_b * 0.88));
		float petal_band = smoothstep(0.65, 0.96, sin(v_lat * 4.0 - TIME * 1.4 + sin(u_ang * 6.0) * 0.45));
		float base_wash = mix(0.08, 0.46, fresnel);
		col = mix(wash_color.rgb, rune_color.rgb, clamp(lattice * 0.72 + fresnel * 0.48, 0.0, 1.0));
		col = mix(col, accent_color.rgb, petal_band * 0.42);
		out_alpha = clamp(base_wash + lattice * 0.34 + petal_band * 0.16, 0.0, 0.86) * alpha_fade;
	} else if (mode == 2) {
		// Soft vertical starlight / shrine / resurrect lantern beam
		float v_fade = smoothstep(0.0, 0.14, UV.y) * smoothstep(1.0, 0.08, UV.y);
		float spiral_a = 0.5 + 0.5 * sin(UV.x * TAU * 3.0 + UV.y * 9.0 - TIME * 2.4 * max(0.25, abs(spin_speed)));
		float spiral_b = 0.5 + 0.5 * cos(UV.x * TAU * 5.0 - UV.y * 6.0 - TIME * 1.7);
		float motes = smoothstep(0.78, 0.96, noise2d(vec2(UV.x * 16.0, UV.y * 12.0 - TIME * 1.6)));
		float sheen = pow(clamp(spiral_a * 0.65 + spiral_b * 0.35, 0.0, 1.0), 1.8);
		col = mix(wash_color.rgb, rune_color.rgb, sheen * 0.75);
		col = mix(col, accent_color.rgb, motes * 0.65);
		out_alpha = v_fade * (0.22 + 0.56 * sheen + 0.34 * motes) * wash_color.a * alpha_fade;
	} else {
		// Mode 0: Rotating Ghibli floral-geometric magic circle & soft radial watercolor wash
		vec2 p = UV * 2.0 - 1.0;
		float r = length(p);
		float ang = atan(p.y, p.x);
		float circle_clip = 1.0 - smoothstep(0.92, 1.0, r);
		float wobble = (noise2d(vec2(ang * 3.0 + TIME * 0.25, r * 5.0)) - 0.5) * 0.022;
		float rw = r + wobble;

		// Outer double ring + inner core ring
		float outer_r = band_ring(rw, 0.86, ring_thickness);
		float mid_r = band_ring(rw, 0.76, ring_thickness * 0.78);
		float inner_r = band_ring(rw, 0.32, ring_thickness * 0.82);

		// Floral Ghibli petals rotating gently
		float rot_ang = ang + TIME * spin_speed;
		float petal_curve = 0.44 + 0.26 * abs(cos(rot_ang * petal_count * 0.5));
		float petal_line = band_ring(rw, petal_curve, ring_thickness * 0.95) * smoothstep(0.26, 0.40, r);

		// Delicate outer star/leaf ticks
		float tick_wave = smoothstep(0.68, 0.94, cos((ang - TIME * spin_speed * 1.35) * petal_count * 2.0));
		float ticks = tick_wave * smoothstep(0.75, 0.80, rw) * (1.0 - smoothstep(0.84, 0.89, rw));

		// Soft watercolor radial wash
		float radial_wash = (1.0 - smoothstep(0.10, 0.90, r)) * inner_wash;
		float rune_mask = clamp(outer_r + mid_r * 0.75 + inner_r * 0.85 + petal_line * 0.88 + ticks * 0.72, 0.0, 1.0);

		col = mix(wash_color.rgb, rune_color.rgb, clamp(rune_mask, 0.0, 1.0));
		col = mix(col, accent_color.rgb, clamp(outer_r * 0.45 + ticks * 0.6, 0.0, 1.0));
		out_alpha = circle_clip * clamp(radial_wash * wash_color.a + rune_mask * rune_color.a, 0.0, 1.0) * alpha_fade;
	}

	ALBEDO = col * emission_boost;
	ALPHA = clamp(out_alpha, 0.0, 1.0);
}
