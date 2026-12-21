shader_type canvas_item;

uniform float cd_ratio : hint_range(0.0, 1.0) = 1.0;
uniform bool is_ready = true;
uniform bool is_active = false;
uniform float ready_flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 accent_color : source_color = vec4(0.85, 0.62, 0.20, 1.0);

void fragment() {
	vec4 tex = texture(TEXTURE, UV);
	vec2 p = UV - vec2(0.5);

	// Soft carved enamel medallion mask
	vec2 q = abs(p) - vec2(0.415);
	float rdist = length(max(q, vec2(0.0))) + min(max(q.x, q.y), 0.0) - 0.075;
	float corner_alpha = 1.0 - smoothstep(-0.014, 0.014, rdist);

	// Warm carved wood-and-enamel inner recess AO (gentle so bright Ghibli watercolor icons shine cleanly)
	float edge_inset = min(min(UV.x, 1.0 - UV.x), min(UV.y, 1.0 - UV.y));
	float inner_ao = mix(0.82, 1.0, smoothstep(0.0, 0.13, edge_inset));
	vec3 rgb = tex.rgb * inner_ao;

	// Warm glazed ceramic / enamel specular highlight (upper-left)
	float diag_gloss = exp(-pow((UV.x * 0.7 + UV.y * 0.7) - 0.30, 2.0) * 26.0) * 0.11;
	rgb += vec3(1.0, 0.96, 0.86) * diag_gloss;

	if (!is_ready) {
		// Smooth radial parchment-slate cooldown shroud
		float ang = fract(atan(p.x, -p.y) / 6.2831853 + 1.0);
		float revealed = smoothstep(cd_ratio + 0.015, cd_ratio - 0.015, ang);
		float luma = dot(rgb, vec3(0.299, 0.587, 0.114));
		vec3 shroud_col = mix(vec3(luma), rgb, 0.24) * 0.34 + vec3(0.08, 0.07, 0.05) * 0.45;
		rgb = mix(shroud_col, rgb, revealed);

		// Warm parchment-gold lantern sweep edge
		if (cd_ratio > 0.015 && cd_ratio < 0.985 && length(p) > 0.04) {
			float d_edge = abs(ang - cd_ratio);
			d_edge = min(d_edge, 1.0 - d_edge);
			float line_mask = smoothstep(0.025, 0.0, d_edge) * smoothstep(0.03, 0.10, length(p));
			vec3 lantern_col = mix(accent_color.rgb, vec3(1.0, 0.93, 0.72), 0.65);
			rgb += lantern_col * line_mask * 1.05;
		}
	} else {
		// Warm lantern breathing rim glow when ready or active
		float pulse = 0.5 + 0.5 * sin(TIME * (is_active ? 4.4 : 2.2));
		float rim_band = (1.0 - smoothstep(0.02, 0.17, edge_inset));
		vec3 warm_rim = mix(accent_color.rgb, vec3(0.95, 0.78, 0.36), 0.45);
		float glow_amt = is_active ? (0.36 + 0.20 * pulse) : (0.12 + 0.07 * pulse);
		rgb += warm_rim * rim_band * glow_amt;
	}

	if (ready_flash > 0.01) {
		float ring = exp(-pow(length(p) - (1.0 - ready_flash) * 0.58, 2.0) * 52.0);
		rgb += vec3(1.0, 0.93, 0.70) * (ready_flash * 0.48 + ring * ready_flash * 0.58);
	}

	COLOR = vec4(clamp(rgb, 0.0, 1.0), tex.a * corner_alpha * COLOR.a);
}
