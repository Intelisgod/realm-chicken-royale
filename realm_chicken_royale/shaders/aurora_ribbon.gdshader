shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, depth_draw_never;

uniform vec3 color_primary : source_color = vec3(0.18, 0.96, 0.72);
uniform vec3 color_secondary : source_color = vec3(0.46, 0.34, 1.0);
uniform float intensity : hint_range(0.0, 2.0) = 0.68;
uniform float wave_speed : hint_range(0.05, 2.0) = 0.32;

varying float v_u;
varying float v_v;

void vertex() {
	v_u = UV.x;
	v_v = UV.y;
	float w1 = sin(UV.x * 11.0 + TIME * wave_speed * 2.1) * 4.5;
	float w2 = cos(UV.x * 6.5 - TIME * wave_speed * 1.4) * 3.2;
	VERTEX.z += (w1 + w2) * (0.35 + 0.65 * UV.y);
	VERTEX.y += sin(UV.x * 8.0 + TIME * wave_speed) * 1.8;
}

void fragment() {
	// Softly taper both ends along X and bottom/top along Y so no harsh quad edge ever appears
	float edge_x = smoothstep(0.0, 0.18, v_u) * smoothstep(1.0, 0.82, v_u);
	float edge_y = smoothstep(0.0, 0.28, v_v) * smoothstep(1.0, 0.12, v_v);
	// Shimmering vertical northern-lights curtain folds
	float fold_a = 0.5 + 0.5 * sin(v_u * 26.0 + TIME * wave_speed * 2.6 + sin(v_u * 9.0 - TIME * 0.4) * 2.0);
	float fold_b = 0.5 + 0.5 * sin(v_u * 44.0 - TIME * wave_speed * 1.9 + v_v * 3.2);
	float curtain = pow(clamp(fold_a * 0.68 + fold_b * 0.32, 0.0, 1.0), 1.6);
	vec3 col = mix(color_primary, color_secondary, clamp(v_v * 0.85 + fold_b * 0.25, 0.0, 1.0));
	float alpha = edge_x * edge_y * (0.28 + 0.72 * curtain) * intensity;
	ALBEDO = col * (0.95 + 0.45 * curtain);
	ALPHA = clamp(alpha, 0.0, 0.85);
}
