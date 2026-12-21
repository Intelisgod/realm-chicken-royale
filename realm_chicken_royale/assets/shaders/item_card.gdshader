shader_type canvas_item;

uniform vec4 rarity_color : source_color = vec4(0.85, 0.62, 0.20, 1.0);
uniform vec4 bg_dark : source_color = vec4(0.965, 0.933, 0.870, 0.96);
uniform float shimmer_strength : hint_range(0.0, 1.0) = 0.5;
uniform float shimmer_speed : hint_range(0.1, 3.0) = 1.0;
uniform float hover_boost : hint_range(0.0, 1.0) = 0.0;

float _hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 p = UV - vec2(0.5, 0.45);
	float d = length(p);

	// Subtle organic paper grain for hand-painted storybook vellum
	float grain = (_hash21(floor(UV * 180.0)) - 0.5) * 0.022;

	// Base surface respects bg_dark (warm parchment by default, or rich forest-slate if caller passes dark tint)
	float base_luma = dot(bg_dark.rgb, vec3(0.299, 0.587, 0.114));
	bool is_light_parchment = base_luma > 0.45;

	float spot = exp(-d * d * 3.6);
	vec3 rgb;
	if (is_light_parchment) {
		vec3 warm_cream = bg_dark.rgb + vec3(0.02, 0.015, 0.005);
		vec3 edge_vellum = bg_dark.rgb * vec3(0.92, 0.88, 0.80);
		rgb = mix(edge_vellum, warm_cream, spot);
		rgb = mix(rgb, rarity_color.rgb * 0.35 + warm_cream * 0.65, spot * 0.24);
	} else {
		// Rich warm timber-slate illuminated card mode
		vec3 slate_base = mix(bg_dark.rgb, vec3(0.14, 0.18, 0.16), 0.35);
		rgb = mix(slate_base, slate_base + rarity_color.rgb * 0.30, spot);
	}

	// Warm top-left sunlit paper wash & gentle sepia edge vignette
	float top_wash = smoothstep(0.45, 0.0, UV.x * 0.45 + UV.y * 0.55) * (is_light_parchment ? 0.05 : 0.09);
	float edge_d = max(abs(UV.x - 0.5), abs(UV.y - 0.5));
	float edge_vig = smoothstep(0.36, 0.52, edge_d) * (is_light_parchment ? 0.08 : 0.20);
	rgb += rarity_color.rgb * top_wash + vec3(grain);
	rgb *= (1.0 - edge_vig);

	// Delicate double gold-leaf filigree hairline near card perimeter
	float border_outer = smoothstep(0.018, 0.008, abs(edge_d - 0.468));
	float border_inner = smoothstep(0.010, 0.004, abs(edge_d - 0.442));
	vec3 gold_leaf = mix(vec3(0.79, 0.59, 0.27), rarity_color.rgb, 0.42);
	rgb = mix(rgb, gold_leaf, clamp(border_outer * 0.55 + border_inner * 0.30, 0.0, 0.72));

	// Gentle illuminated gold-leaf shimmer sweep
	if (shimmer_strength > 0.01 || hover_boost > 0.01) {
		float t = TIME * shimmer_speed;
		float wave_coord = (UV.x * 1.1 + UV.y * 0.7) * 3.4 - t * 1.5;
		float foil = pow(max(0.0, sin(wave_coord)), 6.0);
		float band = exp(-pow(fract(UV.x * 0.62 + UV.y * 0.42 - t * 0.20) - 0.5, 2.0) * 70.0);
		vec3 leaf_tint = mix(rarity_color.rgb, vec3(1.0, 0.94, 0.76), 0.68);
		float s_amt = clamp(shimmer_strength * 0.22 + hover_boost * 0.24, 0.0, 0.46);
		rgb += leaf_tint * (foil * 0.35 + band * 0.75) * s_amt;
	}

	COLOR = vec4(clamp(rgb, 0.0, 1.0), bg_dark.a * COLOR.a);
}
