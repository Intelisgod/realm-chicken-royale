shader_type spatial;
render_mode unshaded, cull_disabled, blend_mix, depth_draw_never;

uniform vec4 color_core : source_color = vec4(1.0, 0.96, 0.80, 1.0);
uniform vec4 color_edge : source_color = vec4(0.96, 0.66, 0.22, 0.95);
uniform vec4 color_accent : source_color = vec4(0.98, 0.44, 0.26, 1.0);
uniform float scroll_speed : hint_range(-8.0, 8.0) = 2.4;
uniform float erosion : hint_range(0.0, 1.0) = 0.24;
uniform float alpha_fade : hint_range(0.0, 1.0) = 1.0;
uniform float brush_freq : hint_range(1.0, 24.0) = 7.0;
uniform float taper_head : hint_range(0.01, 0.5) = 0.16;
uniform float taper_tail : hint_range(0.01, 0.5) = 0.34;
uniform float emission_boost : hint_range(0.2, 5.0) = 1.65;
uniform float petal_cutout : hint_range(0.0, 1.0) = 0.25;
uniform float is_mythic : hint_range(0.0, 1.0) = 0.0;

float hash21(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float noise2d(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash21(i);
	float b = hash21(i + vec2(1.0, 0.0));
	float c = hash21(i + vec2(0.0, 1.0));
	float d = hash21(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm2d(vec2 p) {
	float v = 0.0;
	float a = 0.52;
	for (int i = 0; i < 3; i++) {
		v += a * noise2d(p);
		p = p * 2.08 + vec2(3.1, 1.7);
		a *= 0.48;
	}
	return v;
}

void fragment() {
	float u = UV.x;
	float v = UV.y;

	// Tapered brushstroke ends along ribbon length
	float len_mask = smoothstep(0.0, taper_tail, u) * smoothstep(1.0, 1.0 - taper_head, u);
	float w_dist = abs(v - 0.5) * 2.0;

	// Scrolling gouache brush bristle noise
	float n1 = fbm2d(vec2(u * brush_freq - TIME * scroll_speed, v * 3.2));
	float n2 = fbm2d(vec2(u * brush_freq * 2.1 - TIME * scroll_speed * 1.45, v * 6.8 + 2.1));
	float brush = n1 * 0.64 + n2 * 0.36;

	// Soft irregular bristle width falloff + wind-petal cutout accents
	float width_mask = smoothstep(1.0, 0.14, w_dist + (1.0 - n1) * 0.38);
	float petal_fleck = smoothstep(0.74, 0.92, n2) * petal_cutout * (1.0 - smoothstep(0.85, 1.0, w_dist));
	float stroke = smoothstep(erosion, erosion + 0.30, brush) * len_mask * width_mask;
	stroke = max(stroke, petal_fleck * len_mask);

	// 2-tone painterly gouache core -> edge gradient + mythic cherry-gold glint
	float core_mix = smoothstep(0.68, 0.12, w_dist) * smoothstep(0.32, 0.78, n1);
	vec3 col = mix(color_edge.rgb, color_core.rgb, core_mix);
	col = mix(col, color_accent.rgb, smoothstep(0.55, 0.90, n2) * (1.0 - core_mix) * 0.55);
	if (is_mythic > 0.5) {
		float shimmer = smoothstep(0.62, 0.92, sin(u * 18.0 - TIME * scroll_speed * 2.2) * 0.5 + 0.5);
		col += vec3(1.0, 0.92, 0.62) * shimmer * 0.42;
	}

	ALBEDO = col * emission_boost;
	ALPHA = clamp(stroke * alpha_fade * color_edge.a, 0.0, 1.0);
}
