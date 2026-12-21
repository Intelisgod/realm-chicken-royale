shader_type spatial;
render_mode unshaded, cull_back, fog_disabled;

// Studio Ghibli Towering Cumulus Sky Cloud Shader
// Opaque sunlit billowing puff core with warm-ivory crown, soft cerulean/lavender underside & gentle painterly rim!

uniform vec3 color_crown : source_color = vec3(1.0, 0.985, 0.93);
uniform vec3 color_mid : source_color = vec3(0.90, 0.94, 0.99);
uniform vec3 color_belly : source_color = vec3(0.52, 0.65, 0.88);
uniform vec3 color_rim : source_color = vec3(1.0, 0.96, 0.84);
uniform vec3 horizon_haze_color : source_color = vec3(0.50, 0.73, 0.94);
uniform float haze_strength : hint_range(0.0, 1.0) = 0.24;
uniform vec3 sun_dir = vec3(-0.42, 0.72, -0.55);
uniform float billow_amp : hint_range(0.0, 0.35) = 0.085;
uniform float billow_speed : hint_range(0.0, 2.0) = 0.22;
uniform float rim_strength : hint_range(0.0, 1.0) = 0.42;

varying vec3 v_world_nrm;
varying vec3 v_world_pos;
varying vec3 v_local_pos;

float hash3(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float vnoise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float n000 = hash3(i + vec3(0.0, 0.0, 0.0));
	float n100 = hash3(i + vec3(1.0, 0.0, 0.0));
	float n010 = hash3(i + vec3(0.0, 1.0, 0.0));
	float n110 = hash3(i + vec3(1.0, 1.0, 0.0));
	float n001 = hash3(i + vec3(0.0, 0.0, 1.0));
	float n101 = hash3(i + vec3(1.0, 0.0, 1.0));
	float n011 = hash3(i + vec3(0.0, 1.0, 1.0));
	float n111 = hash3(i + vec3(1.0, 1.0, 1.0));
	float nx00 = mix(n000, n100, f.x);
	float nx10 = mix(n010, n110, f.x);
	float nx01 = mix(n001, n101, f.x);
	float nx11 = mix(n011, n111, f.x);
	return mix(mix(nx00, nx10, f.y), mix(nx01, nx11, f.y), f.z);
}

void vertex() {
	vec3 wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Gentle painterly billow scaled softly so large horizon clouds stay round and fluffy
	float n = vnoise(wp * 0.022 + vec3(TIME * billow_speed * 0.40, TIME * billow_speed * 0.14, 0.0));
	float n2 = vnoise(wp * 0.052 - vec3(0.0, TIME * billow_speed * 0.20, TIME * billow_speed * 0.24));
	float disp = ((n * 0.68 + n2 * 0.32) - 0.5) * 2.0 * billow_amp;
	VERTEX += NORMAL * disp;
	v_world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Exact inverse-transpose normal transform for non-uniformly scaled cumulus ellipsoids
	v_world_nrm = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	v_local_pos = VERTEX;
}

void fragment() {
	vec3 wn = normalize(v_world_nrm);
	vec3 ldir = normalize(sun_dir);
	vec3 w_view = normalize((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz);

	// Soft 2-octave painterly cumulus breakup
	float puff_broad = vnoise(v_world_pos * 0.026 + vec3(TIME * billow_speed * 0.12, 0.0, 0.0));
	float puff_fine = vnoise(v_world_pos * 0.075 - vec3(0.0, TIME * billow_speed * 0.10, 0.0));
	float puff_tex = puff_broad * 0.65 + puff_fine * 0.35;

	// Cohesive Ghibli cumulus lighting: blend sphere normal gently upward so overlapping puffs merge cleanly without hard dark-blue crescent cuts!
	vec3 soft_nrm = normalize(mix(wn, vec3(wn.x * 0.45, max(wn.y, 0.15) + 0.55, wn.z * 0.45), 0.48));
	float ndl = dot(soft_nrm, ldir) * 0.5 + 0.5;
	float up_grad = clamp(soft_nrm.y * 0.52 + 0.52, 0.0, 1.0);
	float alt_grad = smoothstep(52.0, 138.0, v_world_pos.y);
	float lit = clamp(mix(mix(ndl, up_grad, 0.52), alt_grad, 0.28) + (puff_tex - 0.5) * 0.16, 0.0, 1.0);

	// Soft painterly 3-tone cumulus ramp (eliminates sharp cel-band intersection seams!)
	vec3 soft_belly = mix(color_belly, color_mid, 0.34);
	float band1 = smoothstep(0.14, 0.62, lit);
	float band2 = smoothstep(0.46, 0.86, lit);
	vec3 col = mix(soft_belly, color_mid, band1);
	col = mix(col, color_crown, band2);

	// Gentle lavender-sky atmospheric bounce ONLY on true downward-facing undersides
	float belly_mask = smoothstep(0.05, -0.78, wn.y) * (1.0 - alt_grad * 0.45);
	vec3 pastel_bounce = mix(soft_belly * vec3(1.02, 0.98, 1.06), horizon_haze_color * 0.96, 0.32 + 0.10 * puff_tex);
	col = mix(col, pastel_bounce, belly_mask * 0.34);

	// Warm sunlit silver-lining rim around upper cloud silhouettes
	float fres = pow(1.0 - clamp(abs(dot(normalize(NORMAL), normalize(VIEW))), 0.0, 1.0), 2.1);
	float sun_wrap = smoothstep(-0.30, 0.85, dot(soft_nrm, ldir)) * 0.65 + 0.35;
	float back_lit = pow(clamp(dot(-w_view, ldir), 0.0, 1.0), 3.0);
	float top_rim = fres * (smoothstep(-0.10, 0.58, soft_nrm.y) * 0.72 + back_lit * 0.48) * sun_wrap * rim_strength * (0.88 + 0.20 * puff_tex);
	col = mix(col, color_rim, clamp(top_rim, 0.0, 0.68));

	// Subtle horizon aerial perspective on distant cloud bases
	float cam_d = length(CAMERA_POSITION_WORLD - v_world_pos);
	float far_t = smoothstep(460.0, 1280.0, cam_d);
	float low_t = 1.0 - smoothstep(48.0, 128.0, v_world_pos.y);
	col = mix(col, horizon_haze_color, far_t * low_t * haze_strength);

	ALBEDO = col;
	ALPHA = 1.0;
}
