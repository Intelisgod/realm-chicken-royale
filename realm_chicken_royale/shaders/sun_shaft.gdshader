shader_type spatial;
render_mode blend_add, depth_draw_never, cull_disabled, unshaded;

uniform vec3 ray_color : source_color = vec3(1.0, 0.90, 0.56);
uniform float ray_intensity : hint_range(0.0, 0.35) = 0.095;

void fragment() {
	float v_fade = smoothstep(0.0, 0.28, UV.y) * smoothstep(1.0, 0.16, UV.y);
	float ndv = clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.001, 1.0);
	float edge_fade = pow(ndv, 2.2);
	float shimmer = 0.78 + 0.22 * sin(UV.x * 18.84955 + TIME * 0.45);
	float alpha = clamp(v_fade * edge_fade * shimmer * ray_intensity, 0.0, 0.25);
	ALBEDO = ray_color;
	ALPHA = alpha;
}
