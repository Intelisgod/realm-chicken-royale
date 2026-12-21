class_name StormZone
extends Node3D

signal phase_shrinking_started(phase_number: int, target_radius: float, dps_val: float)
signal phase_warning_10s(phase_number: int, secs_left: float)

# Round 79: Tightened 7-Phase 8:15 (495s) Battle Royale Storm Progression (Phase 1/2 20/36 DPS + Phase 7 Moving Closing-to-0 Final Zone!)
const PHASES_STANDARD := [
	{"target_r": 340.0, "wait": 54.0, "shrink": 48.0, "dps": 20.0},
	{"target_r": 225.0, "wait": 48.0, "shrink": 42.0, "dps": 36.0},
	{"target_r": 140.0, "wait": 42.0, "shrink": 37.0, "dps": 42.0},
	{"target_r": 76.0, "wait": 40.0, "shrink": 34.0, "dps": 70.0},
	{"target_r": 32.0, "wait": 34.0, "shrink": 30.0, "dps": 110.0},
	{"target_r": 6.0, "wait": 26.0, "shrink": 24.0, "dps": 165.0},
	{"target_r": 0.0, "wait": 16.0, "shrink": 20.0, "dps": 210.0}
]

# Fast 3.5-Minute Blitz Progression (with Phase 6 Moving Closing-to-0 Final Zone!)
const PHASES_BLITZ := [
	{"target_r": 310.0, "wait": 20.0, "shrink": 34.0, "dps": 24.0},
	{"target_r": 185.0, "wait": 16.0, "shrink": 22.0, "dps": 45.0},
	{"target_r": 95.0, "wait": 14.0, "shrink": 18.0, "dps": 75.0},
	{"target_r": 36.0, "wait": 12.0, "shrink": 16.0, "dps": 115.0},
	{"target_r": 6.0, "wait": 10.0, "shrink": 14.0, "dps": 165.0},
	{"target_r": 0.0, "wait": 10.0, "shrink": 20.0, "dps": 210.0}
]

const PHASES := PHASES_STANDARD

var active_phases: Array = PHASES_STANDARD
var center: Vector2 = Vector2.ZERO
var start_center: Vector2 = Vector2.ZERO
var next_center: Vector2 = Vector2.ZERO
var end_anchor: Vector2 = Vector2.ZERO
var current_radius: float = 510.0
var start_radius: float = 510.0
var next_radius: float = 340.0
var phase_idx: int = 0
var is_shrinking: bool = false
var timer_left: float = 75.0
var dps: float = 20.0

var _cylinder_mesh: MeshInstance3D
var _storm_mat: ShaderMaterial
var _rng := RandomNumberGenerator.new()
var _sync_accum: float = 0.0
var _warned_phase_idx: int = -1
var _preroll_centers: Array[Vector2] = []


func _ready() -> void:
	_build_visual()
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_apply_storm_wall_colorblind_tint")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)


func init_storm(seed_val: int, is_duel: bool = false) -> void:
	_rng.seed = seed_val + 4242
	center = Vector2.ZERO
	active_phases = PHASES_BLITZ if GameConfig.match_pace == "blitz" else PHASES_STANDARD
	_preroll_centers.clear()
	if GameConfig.match_pace == "explore" and not is_duel:
		current_radius = 620.0
		start_radius = 620.0
		next_radius = 620.0
		phase_idx = 0
		timer_left = 9999.0
		dps = 0.0
		end_anchor = Vector2.ZERO
		next_center = Vector2.ZERO
	elif is_duel:
		current_radius = 140.0
		start_radius = 140.0
		phase_idx = 3 if active_phases.size() >= 7 else maxi(0, active_phases.size() - 3)
		next_radius = active_phases[phase_idx]["target_r"]
		timer_left = 14.0
		dps = active_phases[phase_idx]["dps"]
		end_anchor = Vector2.ZERO
		for _di in range(active_phases.size()):
			_preroll_centers.append(Vector2.ZERO)
		next_center = Vector2.ZERO
	else:
		# Round 53: 6-Biome Final Circle Anchor Pool (Crown, Frostpeak Alpine, Sunstone Autumn, Highland, Oasis Bazaar Forge, Deep Ancient Spirit Forest & Northern Calcifer Caldera!)
		var anchors := [
			Vector2(0.0, 0.0),       # Crown Forge (Emerald Meadows)
			Vector2(-175.0, -190.0), # Timber Forge (Frostpeak Alpine)
			Vector2(200.0, -105.0),  # Sunstone Forge (Autumn Sunstone)
			Vector2(-95.0, 205.0),   # Highland Forge (Southern Meadows)
			Vector2(140.0, 125.0),   # Central Lagoon & Boss Clearing
			Vector2(232.0, 198.0),   # Oasis Bazaar Forge #5 (Golden Dunes Oasis)
			Vector2(-248.0, 178.0),  # Biome #5 Deep Ancient Spirit Forest
			Vector2(18.0, -328.0)    # Biome #6 Northern Calcifer Volcanic Caldera
		]
		var base_anchor: Vector2 = anchors[_rng.randi() % anchors.size()]
		var jitter := Vector2(_rng.randf_range(-32.0, 32.0), _rng.randf_range(-32.0, 32.0))
		end_anchor = base_anchor + jitter
		if end_anchor.length() > 342.0:
			end_anchor = end_anchor.normalized() * 342.0
		current_radius = 510.0
		start_radius = 510.0
		phase_idx = 0
		next_radius = active_phases[0]["target_r"]
		timer_left = active_phases[0]["wait"]
		dps = active_phases[0]["dps"]
		# Round 74: Pre-roll all phase centers deterministically so get_storm_forecast() has 0.0m drift!
		var sim_c: Vector2 = center
		var sim_r: float = current_radius
		for pi in range(active_phases.size()):
			var tgt_r: float = float(active_phases[pi]["target_r"])
			var nxt_c: Vector2 = _pick_next_center(sim_c, sim_r, tgt_r)
			_preroll_centers.append(nxt_c)
			sim_c = nxt_c
			sim_r = tgt_r
		next_center = _preroll_centers[0] if not _preroll_centers.is_empty() else _pick_next_center(center, current_radius, next_radius)
	start_center = center
	is_shrinking = false
	_warned_phase_idx = -1
	_update_visual()


func get_total_storm_duration() -> float:
	var tot := 0.0
	for ph in active_phases:
		tot += float(ph["wait"]) + float(ph["shrink"])
	return tot


const FORECAST_BIOME_THAI := {
	"volcanic_caldera": "🌋 ปากปล่องภูเขาไฟ",
	"alpine_snow": "❄️ ยอดเขาหิมะ",
	"desert_oasis": "🏜️ โอเอซิสทะเลทราย",
	"ancient_forest": "🌲 ป่าวิญญาณโบราณ",
	"autumn_sunstone": "🍂 ทุ่งใบไม้ร่วง",
	"coastal_beach": "🏖️ ชายหาดอ่าวฟ้า",
	"emerald_meadow": "🌿 ทุ่งหญ้ามรกต"
}

const FORECAST_BIOME_EN := {
	"volcanic_caldera": "🌋 Calcifer Caldera",
	"alpine_snow": "❄️ Frostpeak Alpine",
	"desert_oasis": "🏜️ Oasis Bazaar",
	"ancient_forest": "🌲 Spirit Forest",
	"autumn_sunstone": "🍂 Sunstone Valley",
	"coastal_beach": "🏖️ Azure Coast",
	"emerald_meadow": "🌿 Emerald Meadows"
}


func get_storm_forecast(steps_ahead: int = 1) -> Dictionary:
	# Round 72: Deterministic non-mutating prediction of the Next+1 (or +N) Future Safe Zone!
	if GameConfig.match_pace == "explore" or steps_ahead < 1:
		return {"valid": false}
	var target_idx: int = phase_idx + steps_ahead
	if target_idx < 0 or target_idx >= active_phases.size():
		return {"valid": false}
	var cur_c: Vector2 = next_center
	var cur_r: float = float(active_phases[target_idx]["target_r"])
	if target_idx < _preroll_centers.size():
		cur_c = _preroll_centers[target_idx]
	else:
		cur_r = next_radius
		for step_i in range(phase_idx + 1, target_idx + 1):
			var tgt_r: float = float(active_phases[step_i]["target_r"])
			if tgt_r <= 0.01:
				var sdir: Vector2 = end_anchor - cur_c
				if sdir.length_squared() < 0.01:
					sdir = Vector2(cos(float(step_i) * 1.1), sin(float(step_i) * 1.1))
				else:
					sdir = sdir.normalized()
				var moved_c: Vector2 = cur_c + sdir * 16.0
				if moved_c.length() > 348.0:
					moved_c = moved_c.normalized() * 348.0
				cur_c = moved_c
			else:
				var max_shift: float = maxf(0.0, (cur_r - tgt_r) * 0.90)
				var to_anchor: Vector2 = end_anchor - cur_c
				var step_len: float = minf(to_anchor.length(), maxf(0.0, (cur_r - tgt_r) * 0.78))
				var cand: Vector2 = cur_c + (to_anchor.normalized() * step_len if to_anchor.length() > 0.1 else Vector2.ZERO)
				var delta_c: Vector2 = cand - cur_c
				if delta_c.length() > max_shift:
					cand = cur_c + delta_c.normalized() * max_shift
				if cand.length() > 348.0:
					cand = cand.normalized() * 348.0
				cur_c = cand
			cur_r = tgt_r
	var b_id: String = TerrainMath.get_biome_id(cur_c.x, cur_c.y)
	var b_thai: String = String(FORECAST_BIOME_THAI.get(b_id, "🌿 ทุ่งหญ้ามรกต"))
	var b_en: String = String(FORECAST_BIOME_EN.get(b_id, "🌿 Emerald Meadows"))
	var b_loc: String = b_thai if GameConfig.ui_language == "th" else b_en
	return {
		"valid": true,
		"phase_idx": target_idx,
		"phase_number": target_idx + 1,
		"center": cur_c,
		"radius": cur_r,
		"biome_id": b_id,
		"biome_thai": b_loc,
		"biome_en": b_en
	}


func _pick_next_center(cur_c: Vector2, cur_r: float, target_r: float) -> Vector2:
	# Wave 2 Phase 7 Closing-to-0 Moving Final Zone: subtle shift away from Phase 6 center so endgames never stall!
	if target_r <= 0.01:
		var shift_ang := _rng.randf_range(0.0, TAU)
		var shift_dist := _rng.randf_range(12.0, 22.0)
		var moved_c := cur_c + Vector2(cos(shift_ang), sin(shift_ang)) * shift_dist
		if moved_c.length() > 348.0:
			moved_c = moved_c.normalized() * 348.0
		return moved_c
	var max_shift := maxf(0.0, (cur_r - target_r) * 0.90)
	var to_anchor := end_anchor - cur_c
	var step := minf(to_anchor.length(), maxf(0.0, (cur_r - target_r) * 0.78))
	var cand := cur_c + (to_anchor.normalized() * step if to_anchor.length() > 0.1 else Vector2.ZERO)
	cand += Vector2(_rng.randf_range(-12.0, 12.0), _rng.randf_range(-12.0, 12.0))
	var delta_c := cand - cur_c
	if delta_c.length() > max_shift:
		cand = cur_c + delta_c.normalized() * max_shift
	if cand.length() > 348.0:
		cand = cand.normalized() * 348.0
	return cand


func _build_visual() -> void:
	var cyl := CylinderMesh.new()
	cyl.top_radius = 1.0
	cyl.bottom_radius = 1.0
	cyl.height = 140.0
	cyl.radial_segments = 64
	cyl.rings = 4
	cyl.cap_top = false
	cyl.cap_bottom = false

	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/arcane_storm.gdshader")
	_storm_mat = mat
	cyl.material = mat

	_cylinder_mesh = MeshInstance3D.new()
	_cylinder_mesh.mesh = cyl
	_cylinder_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_cylinder_mesh)
	_apply_storm_wall_colorblind_tint()
	_update_visual()


func _apply_storm_wall_colorblind_tint() -> void:
	var smat: ShaderMaterial = _storm_mat
	if smat == null and is_instance_valid(_cylinder_mesh) and _cylinder_mesh.mesh is CylinderMesh:
		smat = (_cylinder_mesh.mesh as CylinderMesh).material as ShaderMaterial
	if smat == null:
		return
	var cb_danger: Color = GameConfig.get_cb_color("storm_danger", Color(0.74, 0.36, 0.96))
	if GameConfig.colorblind_mode == "normal":
		smat.set_shader_parameter("storm_color_primary", Color(0.52, 0.14, 0.90, 0.48))
		smat.set_shader_parameter("storm_color_bright", Color(0.95, 0.32, 0.88, 0.85))
		smat.set_shader_parameter("aurora_color_teal", Color(0.24, 0.94, 0.88, 0.85))
	else:
		var cb_bright: Color = cb_danger.lightened(0.24)
		var cb_safe: Color = GameConfig.get_cb_color("storm_safe", Color(0.96, 0.98, 1.0)).lerp(cb_danger, 0.35)
		smat.set_shader_parameter("storm_color_primary", Color(cb_danger.r, cb_danger.g, cb_danger.b, 0.52))
		smat.set_shader_parameter("storm_color_bright", Color(cb_bright.r, cb_bright.g, cb_bright.b, 0.88))
		smat.set_shader_parameter("aurora_color_teal", Color(cb_safe.r, cb_safe.g, cb_safe.b, 0.85))


func _process(delta: float) -> void:
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if is_host:
		_step_storm(delta)
		if NetworkManager.is_networked:
			_sync_accum += delta
			if _sync_accum >= 0.2:
				_sync_accum = 0.0
				_rpc_sync_storm.rpc(center, next_center, current_radius, next_radius, phase_idx, is_shrinking, timer_left, dps)
	_update_visual()


func _step_storm(delta: float) -> void:
	if GameConfig.match_pace == "explore" or phase_idx >= active_phases.size():
		return
	var ph: Dictionary = active_phases[phase_idx]
	timer_left -= delta
	if not is_shrinking:
		if timer_left <= 10.0 and timer_left > 0.0 and _warned_phase_idx != phase_idx:
			_warned_phase_idx = phase_idx
			emit_signal("phase_warning_10s", phase_idx + 1, timer_left)
		if timer_left <= 0.0:
			is_shrinking = true
			start_radius = current_radius
			start_center = center
			timer_left = ph["shrink"]
			emit_signal("phase_shrinking_started", phase_idx + 1, next_radius, dps)
	else:
		var total_shrink := float(ph["shrink"])
		var t := clampf(1.0 - (timer_left / maxf(0.1, total_shrink)), 0.0, 1.0)
		current_radius = lerpf(start_radius, next_radius, t)
		center = start_center.lerp(next_center, t)
		if timer_left <= 0.0:
			current_radius = next_radius
			center = next_center
			start_center = center
			is_shrinking = false
			phase_idx += 1
			if phase_idx < active_phases.size():
				var nph: Dictionary = active_phases[phase_idx]
				next_radius = nph["target_r"]
				timer_left = nph["wait"]
				dps = nph["dps"]
				next_center = _preroll_centers[phase_idx] if phase_idx < _preroll_centers.size() else _pick_next_center(center, current_radius, next_radius)
			else:
				timer_left = 0.0


func _update_visual() -> void:
	if _cylinder_mesh == null:
		return
	_cylinder_mesh.position = Vector3(center.x, 32.0, center.y)
	var vis_rad := maxf(0.15, current_radius)
	_cylinder_mesh.scale = Vector3(vis_rad, 1.0, vis_rad)


func is_inside_storm(world_pos: Vector3) -> bool:
	return Vector2(world_pos.x, world_pos.z).distance_to(center) > current_radius


@rpc("authority", "unreliable")
func _rpc_sync_storm(c: Vector2, nc: Vector2, cr: float, nr: float, pidx: int, shrinking: bool, tleft: float, cur_dps: float) -> void:
	var started_shrink := shrinking and not is_shrinking
	center = c
	next_center = nc
	current_radius = cr
	next_radius = nr
	phase_idx = pidx
	is_shrinking = shrinking
	timer_left = tleft
	dps = cur_dps
	if started_shrink:
		emit_signal("phase_shrinking_started", phase_idx + 1, next_radius, dps)
