class_name WorldVfxPool
extends Node3D

const WorldLabelScaler := preload("res://scripts/world/world_label_scaler.gd")

## Round 80 GPU/CPU Frame-Time & VFX Pooling Module
## Recycles footstep dust puffs and compact hit impact flashes with ZERO per-step
## Mesh/Material/Node allocations during combat and movement!

const DUST_POOL_SIZE: int = 44
const HIT_POOL_SIZE: int = 44
const RING_POOL_SIZE: int = 20
const PETAL_POOL_SIZE: int = 96
const LABEL_POOL_SIZE: int = 32

var _dust_nodes: Array[MeshInstance3D] = []
var _dust_mats: Array[StandardMaterial3D] = []
var _dust_active: Array[Dictionary] = []
var _dust_cursor: int = 0

var _hit_nodes: Array[MeshInstance3D] = []
var _hit_mats: Array[StandardMaterial3D] = []
var _hit_active: Array[Dictionary] = []
var _hit_cursor: int = 0

var _ring_nodes: Array[MeshInstance3D] = []
var _ring_mats: Array[StandardMaterial3D] = []
var _ring_active: Array[Dictionary] = []
var _ring_cursor: int = 0

var _petal_mmi: MultiMeshInstance3D = null
var _petal_mm: MultiMesh = null
var _petal_active: Array[Dictionary] = []
var _petal_cursor: int = 0

# Largest size on screen (share of screen height) per font pixel: a 48 px number stops growing at 4%, a crit at 5.5%
const LABEL_MAX_H_PER_FONT_PX: float = 0.04 / 48.0
var _label_nodes: Array[Label3D] = []
var _label_active: Array[Dictionary] = []
var _label_cursor: int = 0

var _shared_sphere: SphereMesh = null
var _shared_torus: TorusMesh = null
var _shared_petal_mesh: SphereMesh = null
var _active_total: int = 0

var pool_initialized: bool = false
var dust_reuses: int = 0
var hit_reuses: int = 0
var ring_reuses: int = 0
var burst_reuses: int = 0
var petal_reuses: int = 0
var label_reuses: int = 0
var runtime_mesh_allocs: int = 0


func init_pool() -> void:
	if pool_initialized:
		return
	pool_initialized = true
	name = "WorldVfxPool"

	_shared_sphere = SphereMesh.new()
	_shared_sphere.radius = 0.24
	_shared_sphere.height = 0.48
	_shared_sphere.radial_segments = 10
	_shared_sphere.rings = 6

	_shared_torus = TorusMesh.new()
	_shared_torus.inner_radius = 0.65
	_shared_torus.outer_radius = 0.92
	_shared_torus.rings = 20
	_shared_torus.ring_segments = 6

	for i in range(DUST_POOL_SIZE):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.86, 0.84, 0.76, 0.72)
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.roughness = 0.92
		var mi := MeshInstance3D.new()
		mi.name = "PooledDust_%d" % i
		mi.mesh = _shared_sphere
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		add_child(mi)
		_dust_nodes.append(mi)
		_dust_mats.append(mat)
		_dust_active.append({"life": 0.0, "max_life": 0.42, "vel": Vector3.ZERO, "base_scale": 0.45, "end_scale": 1.45, "base_alpha": 0.68})

	for i in range(HIT_POOL_SIZE):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(1.0, 0.88, 0.42, 0.90)
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.82, 0.34)
		mat.emission_energy_multiplier = 2.6
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var mi := MeshInstance3D.new()
		mi.name = "PooledHit_%d" % i
		mi.mesh = _shared_sphere
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		add_child(mi)
		_hit_nodes.append(mi)
		_hit_mats.append(mat)
		_hit_active.append({"life": 0.0, "max_life": 0.28, "vel": Vector3.ZERO, "base_scale": 0.55, "end_scale": 1.85, "base_alpha": 0.92})

	for i in range(RING_POOL_SIZE):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(0.42, 0.92, 1.0, 0.85)
		mat.emission_enabled = true
		mat.emission = Color(0.36, 0.88, 1.0)
		mat.emission_energy_multiplier = 2.4
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var mi := MeshInstance3D.new()
		mi.name = "PooledRing_%d" % i
		mi.mesh = _shared_torus
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		add_child(mi)
		_ring_nodes.append(mi)
		_ring_mats.append(mat)
		_ring_active.append({"life": 0.0, "max_life": 0.38, "base_scale": 0.50, "end_scale": 3.0, "base_alpha": 0.85})

	# Round 92: Single-Draw-Call MultiMesh Petal/Mote Pool (96 slots, 1 draw call, 0 runtime allocs!)
	_shared_petal_mesh = SphereMesh.new()
	_shared_petal_mesh.radius = 0.085
	_shared_petal_mesh.height = 0.17
	_shared_petal_mesh.radial_segments = 6
	_shared_petal_mesh.rings = 4
	var pmat := StandardMaterial3D.new()
	pmat.vertex_color_use_as_albedo = true
	pmat.albedo_color = Color(1.0, 1.0, 1.0, 1.0)
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_shared_petal_mesh.material = pmat
	_petal_mm = MultiMesh.new()
	_petal_mm.transform_format = MultiMesh.TRANSFORM_3D
	_petal_mm.use_colors = true
	_petal_mm.mesh = _shared_petal_mesh
	_petal_mm.instance_count = PETAL_POOL_SIZE
	var zero_xf := Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3.ZERO), Vector3.ZERO)
	for pi in range(PETAL_POOL_SIZE):
		_petal_mm.set_instance_transform(pi, zero_xf)
		_petal_mm.set_instance_color(pi, Color(1.0, 1.0, 1.0, 0.0))
		_petal_active.append({
			"life": 0.0, "max_life": 0.5, "start_pos": Vector3.ZERO, "end_pos": Vector3.ZERO,
			"yaw": 0.0, "yaw_spin": 0.0, "pitch": 0.0, "roll": 0.0, "base_sc": 1.0, "col": Color.WHITE
		})
	_petal_mmi = MultiMeshInstance3D.new()
	_petal_mmi.name = "PooledPetalsMM"
	_petal_mmi.multimesh = _petal_mm
	_petal_mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_petal_mmi.extra_cull_margin = 512.0
	_petal_mmi.visible = false
	add_child(_petal_mmi)

	# Round 92: Pooled 3D Floating Damage & Heal Labels (32 pre-allocated Label3Ds, 0 runtime Tween/queue_free churn!)
	for li in range(LABEL_POOL_SIZE):
		var lbl := Label3D.new()
		lbl.name = "PooledLabel3D_%d" % li
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.no_depth_test = true
		lbl.visible = false
		add_child(lbl)
		_label_nodes.append(lbl)
		_label_active.append({
			"life": 0.0, "max_life": 0.72, "start_y": 0.0, "rise_h": 1.35,
			"base_col": Color.WHITE, "fade_delay": 0.0, "is_crit": false
		})

	_active_total = 0
	set_process(false)


func _mark_active(was_inactive: bool) -> void:
	if was_inactive:
		_active_total += 1
	if not is_processing():
		set_process(true)


func spawn_dust(pos: Vector3, col: Color, puff_scale: float = 0.55, duration: float = 0.42) -> bool:
	if not pool_initialized:
		init_pool()
	if _dust_nodes.is_empty():
		return false
	var idx: int = _dust_cursor
	_dust_cursor = (_dust_cursor + 1) % _dust_nodes.size()
	var mi: MeshInstance3D = _dust_nodes[idx]
	var mat: StandardMaterial3D = _dust_mats[idx]
	var st: Dictionary = _dust_active[idx]
	var was_inactive: bool = float(st["life"]) <= 0.0
	mat.albedo_color = Color(col.r, col.g, col.b, clampf(col.a, 0.35, 0.85))
	mi.global_position = pos
	mi.scale = Vector3.ONE * puff_scale
	mi.visible = true
	st["life"] = maxf(0.08, duration)
	st["max_life"] = maxf(0.08, duration)
	st["vel"] = Vector3(randf_range(-0.55, 0.55), randf_range(0.65, 1.35), randf_range(-0.55, 0.55))
	st["base_scale"] = puff_scale
	st["end_scale"] = puff_scale * 2.35
	st["base_alpha"] = clampf(col.a, 0.35, 0.85)
	dust_reuses += 1
	_mark_active(was_inactive)
	return true


func spawn_hit_flash(pos: Vector3, col: Color, flash_scale: float = 1.0, duration: float = 0.26) -> bool:
	if not pool_initialized:
		init_pool()
	if _hit_nodes.is_empty():
		return false
	var idx: int = _hit_cursor
	_hit_cursor = (_hit_cursor + 1) % _hit_nodes.size()
	var mi: MeshInstance3D = _hit_nodes[idx]
	var mat: StandardMaterial3D = _hit_mats[idx]
	var st: Dictionary = _hit_active[idx]
	var was_inactive: bool = float(st["life"]) <= 0.0
	mat.albedo_color = Color(col.r, col.g, col.b, 0.92)
	mat.emission = Color(col.r, col.g, col.b)
	mi.global_position = pos
	mi.scale = Vector3.ONE * (0.55 * flash_scale)
	mi.visible = true
	st["life"] = maxf(0.08, duration)
	st["max_life"] = maxf(0.08, duration)
	st["vel"] = Vector3(0.0, 0.55, 0.0)
	st["base_scale"] = 0.55 * flash_scale
	st["end_scale"] = 1.95 * flash_scale
	st["base_alpha"] = 0.92
	hit_reuses += 1
	_mark_active(was_inactive)
	return true


func spawn_ring(pos: Vector3, col: Color, target_radius: float = 3.0, duration: float = 0.36) -> bool:
	if not pool_initialized:
		init_pool()
	if _ring_nodes.is_empty():
		return false
	var idx: int = _ring_cursor
	_ring_cursor = (_ring_cursor + 1) % _ring_nodes.size()
	var mi: MeshInstance3D = _ring_nodes[idx]
	var mat: StandardMaterial3D = _ring_mats[idx]
	var st: Dictionary = _ring_active[idx]
	var was_inactive: bool = float(st["life"]) <= 0.0
	mat.albedo_color = Color(col.r, col.g, col.b, 0.86)
	mat.emission = Color(col.r, col.g, col.b)
	mi.global_position = pos
	mi.scale = Vector3(0.4, 0.5, 0.4)
	mi.visible = true
	st["life"] = maxf(0.08, duration)
	st["max_life"] = maxf(0.08, duration)
	st["base_scale"] = 0.40
	st["end_scale"] = maxf(1.2, target_radius * 1.05)
	st["base_alpha"] = 0.86
	ring_reuses += 1
	_mark_active(was_inactive)
	return true


func spawn_petal_motes(pos: Vector3, col: Color, count: int, spread_r: float, rise_h: float, dur: float) -> bool:
	if not pool_initialized:
		init_pool()
	if _petal_mm == null or _petal_mmi == null or count <= 0:
		return false
	var safe_dur: float = maxf(0.10, dur)
	var n_spawn: int = clampi(count, 1, 18)
	for i in range(n_spawn):
		var idx: int = _petal_cursor
		_petal_cursor = (_petal_cursor + 1) % PETAL_POOL_SIZE
		var st: Dictionary = _petal_active[idx]
		var was_inactive: bool = float(st["life"]) <= 0.0
		var ang: float = (TAU * float(i)) / float(maxi(1, n_spawn)) + randf_range(-0.35, 0.35)
		var r_out: float = spread_r * randf_range(0.55, 1.15)
		var start_p: Vector3 = pos + Vector3(randf_range(-0.18, 0.18), randf_range(-0.08, 0.18), randf_range(-0.18, 0.18))
		var end_p: Vector3 = pos + Vector3(cos(ang) * r_out, rise_h * randf_range(0.45, 1.15), sin(ang) * r_out)
		var pcol: Color = col.lerp(Color(1.0, 0.96, 0.80), randf_range(0.20, 0.60))
		var sc_base: float = randf_range(0.72, 1.25)
		var yaw0: float = randf_range(0.0, TAU)
		var pitch0: float = deg_to_rad(randf_range(-35.0, 35.0))
		var roll0: float = deg_to_rad(randf_range(-45.0, 45.0))
		st["life"] = safe_dur
		st["max_life"] = safe_dur
		st["start_pos"] = start_p
		st["end_pos"] = end_p
		st["yaw"] = yaw0
		st["yaw_spin"] = deg_to_rad(randf_range(-210.0, 210.0))
		st["pitch"] = pitch0
		st["roll"] = roll0
		st["base_sc"] = sc_base
		st["col"] = pcol
		var b := Basis.from_euler(Vector3(pitch0, yaw0, roll0)).scaled(Vector3(1.35 * sc_base, 0.65 * sc_base, 0.35 * sc_base))
		_petal_mm.set_instance_transform(idx, Transform3D(b, start_p))
		_petal_mm.set_instance_color(idx, Color(pcol.r, pcol.g, pcol.b, 0.90))
		petal_reuses += 1
		_mark_active(was_inactive)
	_petal_mmi.visible = true
	return true


func spawn_floating_label(pos: Vector3, txt: String, col: Color, outline_col: Color, font_sz: int, outline_sz: int, rise_h: float, dur: float, is_crit: bool = false) -> bool:
	if not pool_initialized:
		init_pool()
	if _label_nodes.is_empty():
		return false
	var idx: int = _label_cursor
	_label_cursor = (_label_cursor + 1) % _label_nodes.size()
	var lbl: Label3D = _label_nodes[idx]
	var st: Dictionary = _label_active[idx]
	var was_inactive: bool = float(st["life"]) <= 0.0
	var safe_dur: float = maxf(0.15, dur)
	lbl.text = txt
	lbl.font_size = font_sz
	lbl.outline_size = outline_sz
	lbl.modulate = Color(col.r, col.g, col.b, 1.0)
	lbl.outline_modulate = outline_col
	lbl.global_position = pos
	lbl.scale = Vector3.ONE * (0.55 if is_crit else 1.0)
	lbl.visible = true
	st["life"] = safe_dur
	st["max_life"] = safe_dur
	st["start_y"] = pos.y
	st["rise_h"] = rise_h
	st["base_col"] = col
	st["fade_delay"] = 0.22 if is_crit else 0.0
	st["is_crit"] = is_crit
	label_reuses += 1
	_mark_active(was_inactive)
	return true


func spawn_burst(pos: Vector3, col: Color, scale_size: float = 1.0) -> bool:
	if not pool_initialized:
		init_pool()
	var sc: float = clampf(scale_size, 0.35, 3.2)
	var ok_hit: bool = spawn_hit_flash(pos + Vector3(0.0, 0.14 * sc, 0.0), col.lerp(Color(1.0, 0.96, 0.84), 0.35), 0.78 * sc, 0.28)
	var lobe_cnt: int = 3 if sc >= 1.15 else 2
	for i in range(lobe_cnt):
		var ang: float = (TAU * float(i)) / float(lobe_cnt) + randf_range(-0.35, 0.35)
		var off := Vector3(cos(ang) * 0.34 * sc, randf_range(0.06, 0.28) * sc, sin(ang) * 0.34 * sc)
		spawn_dust(pos + off, col.lerp(Color(1.0, 0.95, 0.86), 0.22), 0.42 * sc, 0.34)
	if ok_hit:
		burst_reuses += 1
	return ok_hit


func _process(delta: float) -> void:
	if not pool_initialized or _active_total <= 0:
		set_process(false)
		return
	var active_now: int = 0
	var label_cam: Camera3D = get_viewport().get_camera_3d()

	for i in range(_dust_nodes.size()):
		var st: Dictionary = _dust_active[i]
		var rem: float = float(st["life"])
		if rem <= 0.0:
			continue
		rem -= delta
		st["life"] = rem
		var mi: MeshInstance3D = _dust_nodes[i]
		if rem <= 0.0:
			mi.visible = false
			continue
		active_now += 1
		var frac: float = 1.0 - (rem / maxf(0.01, float(st["max_life"])))
		mi.global_position += (st["vel"] as Vector3) * delta
		var sc: float = lerpf(float(st["base_scale"]), float(st["end_scale"]), frac)
		mi.scale = Vector3(sc, sc * 0.72, sc)
		var mat: StandardMaterial3D = _dust_mats[i]
		var c := mat.albedo_color
		c.a = float(st["base_alpha"]) * (1.0 - frac)
		mat.albedo_color = c

	for i in range(_hit_nodes.size()):
		var st: Dictionary = _hit_active[i]
		var rem: float = float(st["life"])
		if rem <= 0.0:
			continue
		rem -= delta
		st["life"] = rem
		var mi: MeshInstance3D = _hit_nodes[i]
		if rem <= 0.0:
			mi.visible = false
			continue
		active_now += 1
		var frac: float = 1.0 - (rem / maxf(0.01, float(st["max_life"])))
		mi.global_position += (st["vel"] as Vector3) * delta
		var sc: float = lerpf(float(st["base_scale"]), float(st["end_scale"]), frac)
		mi.scale = Vector3.ONE * sc
		var mat: StandardMaterial3D = _hit_mats[i]
		var c := mat.albedo_color
		c.a = float(st["base_alpha"]) * (1.0 - frac)
		mat.albedo_color = c

	for i in range(_ring_nodes.size()):
		var st: Dictionary = _ring_active[i]
		var rem: float = float(st["life"])
		if rem <= 0.0:
			continue
		rem -= delta
		st["life"] = rem
		var mi: MeshInstance3D = _ring_nodes[i]
		if rem <= 0.0:
			mi.visible = false
			continue
		active_now += 1
		var frac: float = 1.0 - (rem / maxf(0.01, float(st["max_life"])))
		var sc: float = lerpf(float(st["base_scale"]), float(st["end_scale"]), frac)
		mi.scale = Vector3(sc, 0.42, sc)
		var mat: StandardMaterial3D = _ring_mats[i]
		var c := mat.albedo_color
		c.a = float(st["base_alpha"]) * (1.0 - frac)
		mat.albedo_color = c

	var petals_alive: int = 0
	if _petal_mm != null and _petal_mmi != null and _petal_mmi.visible:
		var zero_xf := Transform3D(Basis(Vector3.ZERO, Vector3.ZERO, Vector3.ZERO), Vector3.ZERO)
		for pi in range(_petal_active.size()):
			var st: Dictionary = _petal_active[pi]
			var rem: float = float(st["life"])
			if rem <= 0.0:
				continue
			rem -= delta
			st["life"] = rem
			if rem <= 0.0:
				_petal_mm.set_instance_transform(pi, zero_xf)
				_petal_mm.set_instance_color(pi, Color(1.0, 1.0, 1.0, 0.0))
				continue
			petals_alive += 1
			var frac: float = 1.0 - (rem / maxf(0.01, float(st["max_life"])))
			var ease_out: float = 1.0 - (1.0 - frac) * (1.0 - frac)
			var cur_pos: Vector3 = (st["start_pos"] as Vector3).lerp(st["end_pos"] as Vector3, ease_out)
			var cur_yaw: float = float(st["yaw"]) + float(st["yaw_spin"]) * frac
			var sc_b: float = float(st["base_sc"])
			var sx: float = lerpf(1.35 * sc_b, 0.15, frac)
			var sy: float = lerpf(0.65 * sc_b, 0.15, frac)
			var sz: float = lerpf(0.35 * sc_b, 0.15, frac)
			var b := Basis.from_euler(Vector3(float(st["pitch"]), cur_yaw, float(st["roll"]))).scaled(Vector3(sx, sy, sz))
			_petal_mm.set_instance_transform(pi, Transform3D(b, cur_pos))
			var pc: Color = st["col"] as Color
			_petal_mm.set_instance_color(pi, Color(pc.r, pc.g, pc.b, 0.90 * (1.0 - frac)))
		if petals_alive == 0:
			_petal_mmi.visible = false
	active_now += petals_alive

	for li in range(_label_nodes.size()):
		var st: Dictionary = _label_active[li]
		var rem: float = float(st["life"])
		if rem <= 0.0:
			continue
		rem -= delta
		st["life"] = rem
		var lbl: Label3D = _label_nodes[li]
		if rem <= 0.0:
			lbl.visible = false
			continue
		active_now += 1
		var max_l: float = maxf(0.05, float(st["max_life"]))
		var elapsed: float = max_l - rem
		var frac: float = clampf(elapsed / max_l, 0.0, 1.0)
		var ease_out: float = 1.0 - (1.0 - frac) * (1.0 - frac)
		var p := lbl.global_position
		p.y = float(st["start_y"]) + float(st["rise_h"]) * ease_out
		lbl.global_position = p
		var pop: float = 1.0
		if bool(st["is_crit"]):
			if elapsed < 0.14:
				pop = lerpf(0.55, 1.30, elapsed / 0.14)
			elif elapsed < 0.32:
				pop = lerpf(1.30, 1.0, (elapsed - 0.14) / 0.18)
		if label_cam != null:
			pop *= WorldLabelScaler.near_factor(label_cam, p, float(lbl.font_size) * lbl.pixel_size, 0.0, float(lbl.font_size) * LABEL_MAX_H_PER_FONT_PX)
		lbl.scale = Vector3.ONE * pop
		var fdel: float = float(st["fade_delay"])
		var alpha: float = 1.0
		if elapsed > fdel:
			alpha = 1.0 - clampf((elapsed - fdel) / maxf(0.05, max_l - fdel), 0.0, 1.0)
		var bc: Color = st["base_col"] as Color
		lbl.modulate = Color(bc.r, bc.g, bc.b, alpha)

	_active_total = active_now
	if _active_total <= 0:
		set_process(false)


func get_pool_stats() -> Dictionary:
	return {
		"dust_pool": _dust_nodes.size(),
		"hit_pool": _hit_nodes.size(),
		"ring_pool": _ring_nodes.size(),
		"petal_pool": PETAL_POOL_SIZE,
		"label_pool": _label_nodes.size(),
		"dust_reuses": dust_reuses,
		"hit_reuses": hit_reuses,
		"ring_reuses": ring_reuses,
		"burst_reuses": burst_reuses,
		"petal_reuses": petal_reuses,
		"label_reuses": label_reuses,
		"active_total": _active_total,
		"idle_paused": not is_processing(),
		"runtime_mesh_allocs": runtime_mesh_allocs
	}
