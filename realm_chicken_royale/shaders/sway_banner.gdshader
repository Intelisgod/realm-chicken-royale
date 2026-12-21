shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;

uniform vec3 banner_color : source_color = vec3(0.12, 0.36, 0.88);
uniform vec3 trim_color : source_color = vec3(0.96, 0.76, 0.22);
uniform float wind_speed : hint_range(0.5, 6.0) = 2.6;
uniform float wind_amp : hint_range(0.0, 0.35) = 0.14;

varying vec2 v_uv;

void vertex() {
	v_uv = UV;
	// Pin top edge (UV.y = 0) to wooden crossbar; wave increases smoothly toward bottom hem (UV.y = 1)
	float flex = clamp(UV.y, 0.0, 1.0);
	float flex2 = flex * flex;
	vec3 wp = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float phase = wp.x * 0.17 + wp.z * 0.23 + TIME * wind_speed;
	float wave_z = sin(phase - UV.y * 4.5 + UV.x * 1.8) * wind_amp * flex2;
	float wave_x = cos(phase * 0.75 - UV.y * 3.1) * (wind_amp * 0.35) * flex2;
	VERTEX.z += wave_z;
	VERTEX.x += wave_x;
}

void fragment() {
	// Royal silk fabric with golden border stripes and center diamond emblem
	float edge_x = min(v_uv.x, 1.0 - v_uv.x);
	float edge_y = min(v_uv.y, 1.0 - v_uv.y);
	float border = step(edge_x, 0.11) + step(edge_y, 0.07);

	vec2 d = abs(v_uv - vec2(0.5, 0.44));
	float diamond = 1.0 - smoothstep(0.16, 0.19, d.x * 1.35 + d.y * 0.95);
	float inner_gem = 1.0 - smoothstep(0.07, 0.095, d.x * 1.35 + d.y * 0.95);

	float fabric_weave = 0.92 + 0.08 * sin(v_uv.x * 48.0) * sin(v_uv.y * 64.0);
	vec3 col = banner_color * fabric_weave;
	col = mix(col, trim_color, clamp(border + diamond * 0.9, 0.0, 1.0));
	col = mix(col, vec3(0.28, 0.88, 1.0), inner_gem * 0.9);

	ALBEDO = col;
	ROUGHNESS = mix(0.68, 0.28, clamp(border + diamond, 0.0, 1.0));
	METALLIC = mix(0.05, 0.72, clamp(border + diamond, 0.0, 1.0));
}
