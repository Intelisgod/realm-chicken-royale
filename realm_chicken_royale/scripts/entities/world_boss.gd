class_name WorldBoss
extends CharacterBody3D

signal phase2_enraged(boss: WorldBoss)

const BOSS_ENTITY_ID: int = -999
const STAG_ENTITY_ID: int = -998
const MAGMA_ENTITY_ID: int = -997
const FROST_WYRM_ENTITY_ID: int = -996
const SUN_SPHINX_ENTITY_ID: int = -995
const DYNAMIC_PHASE3_ENTITY_ID: int = -994
const BOSS_TEAM_ID: int = 999
const TITAN_BASE_HP: float = 4500.0
const STAG_BASE_HP: float = 3800.0
const MAGMA_BASE_HP: float = 5000.0
const FROST_WYRM_BASE_HP: float = 4600.0
const SUN_SPHINX_BASE_HP: float = 4800.0
const FROST_NOVA_WINDUP: float = 1.15
const FROST_NOVA_RADIUS: float = 9.0
const FROST_NOVA_SLOW_MULT: float = 0.60
const FROST_NOVA_SLOW_DURATION: float = 3.0
const SOLAR_FLARE_WINDUP: float = 1.15
const SOLAR_FLARE_RADIUS: float = 9.2
const MAGMA_SLAM_RADIUS: float = 9.6
const CRYSTAL_QUAKE_WINDUP: float = 1.0
const CRYSTAL_QUAKE_RADIUS: float = 10.5
const BOSS_CORE_CRIT_MULT: float = 1.30
const BOSS_CORE_HIT_RADIUS: float = 0.62
const BOSS_HIGH_GROUND_Y_DELTA: float = 2.2
const BOSS_HIGH_GROUND_MULT: float = 1.10
const BOSS_REACTION_BONUS_DMG: float = 165.0
const BLITZ_HP_MULT: float = 0.55

@export var boss_variant: String = "titan"
var boss_type: String:
	get:
		return boss_variant
	set(v):
		boss_variant = v
var entity_id: int = BOSS_ENTITY_ID
var team_id: int = BOSS_TEAM_ID
var boss_name: String = "Arcane Crystal Titan"
var max_hp: float = 4500.0
var hp: float = 4500.0
var phase: int = 1
var _dmg_num_stagger_idx: int = 0
var _dmg_num_last_msec: int = 0

func _l(en: String, th: String) -> String:
	return th if GameConfig.ui_language == "th" else en

func _format_reaction_name(rx: String) -> String:
	match rx:
		"steam_burst":
			return _l("Steam Burst", "ระเบิดไอน้ำ")
		"blazing_cyclone":
			return _l("Blazing Cyclone", "พายุเพลิง")
		"stellar_shatter":
			return _l("Stellar Shatter", "ผลึกดาวแตก")
		"solar_nova":
			return _l("Solar Nova", "โซลาร์โนวา")
		_:
			return rx.replace("_", " ").capitalize()

func _next_dmg_num_offset(is_reaction: bool = false) -> Vector3:
	var now_ms := Time.get_ticks_msec()
	if now_ms - _dmg_num_last_msec > 520:
		_dmg_num_stagger_idx = 0
	_dmg_num_last_msec = now_ms
	var slot := _dmg_num_stagger_idx
	_dmg_num_stagger_idx = (_dmg_num_stagger_idx + 1) % 4
	var vp := get_viewport() if is_inside_tree() else null
	var cam := vp.get_camera_3d() if vp != null else null
	var right := cam.global_basis.x if cam != null else Vector3.RIGHT
	right.y = 0.0
	if right.length_squared() > 0.001:
		right = right.normalized()
	else:
		right = Vector3.RIGHT
	if is_reaction:
		return right * (1.95 + float(slot % 2) * 0.55) + Vector3(0.0, 2.45 + float(slot % 2) * 0.75, 0.0)
	var lat: float = float([-1.65, 1.45, -2.25, 0.45][slot])
	var vert: float = float([0.75, 1.65, 2.65, 3.45][slot])
	return right * lat + Vector3(0.0, vert, 0.0)
var is_alive: bool = true
var world_ref: Node = null
var home_pos: Vector3 = Vector3.ZERO

var _col_shape: CollisionShape3D = null
var _model_root: Node3D = null
var _core_node: Node3D = null
var _arm_l: Node3D = null
var _arm_r: Node3D = null
var _crown_ring: Node3D = null
var _crown_base_y: float = 4.48
var _hp_label: Label3D = null
var _last_hp_label_text: String = ""
var _last_hp_label_phase: int = -1
var _cast_cd: float = 1.6
var _quake_cd: float = 5.5
var _phase2_shock_cd: float = 0.0
var _slam_telegraph_timer: float = 0.0
var _slam_telegraph_max: float = 1.0
var stagger_timer: float = 0.0
var _slam_telegraph_pos: Vector3 = Vector3.ZERO
var _slam_telegraph_ring: MeshInstance3D = null
var _slam_telegraph_fill: MeshInstance3D = null
var _boss_hit_flash_timer: float = 0.0
var _boss_hit_flash_meshes: Array[MeshInstance3D] = []
var _t: float = 0.0
var _net_sync_accum: float = 0.0
var _net_target_pos: Vector3 = Vector3.ZERO
var _net_target_yaw: float = 0.0
var _has_net_pose: bool = false
var team_damage: Dictionary = {} # team_id: int -> float
var boss_mvp_team_id: int = -1
var _boss_light: OmniLight3D = null
var _base_light_energy: float = 2.8
var _phase2_enrage_aura: MeshInstance3D = null
var _core_weakpoint_halo: MeshInstance3D = null
var _explore_provoked: bool = false
var _provoked_attacker_id: int = -1
var _provoked_aggro_timer: float = 0.0
var _pending_hit_ray_dir: Vector3 = Vector3.ZERO
var _pending_hit_element: String = ""
var primed_element: String = ""
var primed_element_timer: float = 0.0
var last_hit_was_core_crit: bool = false
var last_hit_was_high_ground: bool = false
var last_elemental_reaction: String = ""


func set_pending_hit_ray_dir(dir: Vector3) -> void:
	_pending_hit_ray_dir = dir.normalized() if dir.length_squared() > 0.0001 else Vector3.ZERO


func set_pending_hit_element(elem: String) -> void:
	_pending_hit_element = elem


func get_boss_core_world_pos() -> Vector3:
	if is_instance_valid(_core_node):
		return _core_node.global_position
	var y_off: float = 3.05 if boss_variant == "magma_colossus" else (2.90 if boss_variant == "sun_sphinx" else (2.85 if boss_variant == "frost_wyrm" else 2.65))
	return global_position + Vector3(0.0, y_off, 0.0)


func is_boss_core_hit(hit_pos: Vector3, ray_dir: Vector3 = Vector3.ZERO) -> bool:
	var core_pos: Vector3 = get_boss_core_world_pos()
	if hit_pos.distance_to(core_pos) <= BOSS_CORE_HIT_RADIUS:
		return true
	var d: Vector3 = ray_dir if ray_dir.length_squared() > 0.0001 else _pending_hit_ray_dir
	if d.length_squared() > 0.0001:
		d = d.normalized()
		# Project core onto incoming projectile ray through the outer CylinderShape3D collider (r = 1.55..1.75m)!
		var t_along: float = (core_pos - hit_pos).dot(d)
		if t_along >= -0.65 and t_along <= 2.45:
			var closest_pt: Vector3 = hit_pos + d * clampf(t_along, 0.0, 2.45)
			if closest_pt.distance_to(core_pos) <= (BOSS_CORE_HIT_RADIUS + 0.14):
				return true
	return false


func get_team_id() -> int:
	return team_id


func get_active_telegraph_info() -> Dictionary:
	var rad: float = CRYSTAL_QUAKE_RADIUS
	if boss_variant == "magma_colossus":
		rad = MAGMA_SLAM_RADIUS
	elif boss_variant == "frost_wyrm":
		rad = FROST_NOVA_RADIUS
	elif boss_variant == "sun_sphinx":
		rad = SOLAR_FLARE_RADIUS
	var active_now: bool = is_alive and _slam_telegraph_timer > 0.0
	var tpos: Vector3 = _slam_telegraph_pos if (active_now and _slam_telegraph_pos != Vector3.ZERO) else global_position
	return {
		"active": active_now,
		"pos": tpos,
		"radius": rad,
		"time_left": maxf(0.0, _slam_telegraph_timer) if active_now else 0.0,
		"variant": boss_variant
	}


func _ready() -> void:
	home_pos = global_position
	_net_target_pos = global_position
	_net_target_yaw = rotation.y
	_setup_collision()
	# Round 151: a boss is taller than the open pavilion roof of its own altar, so its body sat inside that mesh and each
	# move cost up to 11 ms. Those roofs only exist for players to stand on.
	for roof in get_tree().get_nodes_in_group("roof_only_body"):
		add_collision_exception_with(roof)
	_setup_visuals()


func _setup_collision() -> void:
	_col_shape = CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	var is_magma := (boss_variant == "magma_colossus")
	var is_frost_wyrm := (boss_variant == "frost_wyrm")
	var is_sun_sphinx := (boss_variant == "sun_sphinx")
	cyl.radius = 1.75 if is_magma else (1.70 if is_sun_sphinx else (1.65 if is_frost_wyrm else 1.55))
	cyl.height = 5.2 if is_magma else (4.9 if is_sun_sphinx else (4.8 if is_frost_wyrm else 4.4))
	_col_shape.shape = cyl
	_col_shape.position = Vector3(0.0, 2.6 if is_magma else (2.45 if is_sun_sphinx else (2.4 if is_frost_wyrm else 2.2)), 0.0)
	add_child(_col_shape)


func get_scaled_max_hp() -> float:
	var base_hp := TITAN_BASE_HP
	if boss_variant == "forest_stag":
		base_hp = STAG_BASE_HP
	elif boss_variant == "magma_colossus":
		base_hp = MAGMA_BASE_HP
	elif boss_variant == "frost_wyrm":
		base_hp = FROST_WYRM_BASE_HP
	elif boss_variant == "sun_sphinx":
		base_hp = SUN_SPHINX_BASE_HP
	if GameConfig.match_pace == "blitz":
		return roundf(base_hp * BLITZ_HP_MULT)
	return base_hp


func _setup_visuals() -> void:
	var is_stag := (boss_variant == "forest_stag")
	var is_magma := (boss_variant == "magma_colossus")
	var is_frost_wyrm := (boss_variant == "frost_wyrm")
	var is_sun_sphinx := (boss_variant == "sun_sphinx")
	if is_stag:
		boss_name = "Celestial Forest Stag"
		if entity_id != DYNAMIC_PHASE3_ENTITY_ID:
			entity_id = STAG_ENTITY_ID
	elif is_magma:
		boss_name = "Calcifer Magma Colossus"
		if entity_id != DYNAMIC_PHASE3_ENTITY_ID:
			entity_id = MAGMA_ENTITY_ID
	elif is_frost_wyrm:
		boss_name = "Frostpeak Glacier Wyrm"
		if entity_id != DYNAMIC_PHASE3_ENTITY_ID:
			entity_id = FROST_WYRM_ENTITY_ID
	elif is_sun_sphinx:
		boss_name = "Dune Sphinx Sun-Guardian"
		if entity_id != DYNAMIC_PHASE3_ENTITY_ID:
			entity_id = SUN_SPHINX_ENTITY_ID
	max_hp = get_scaled_max_hp()
	hp = max_hp
	var path := "res://assets/models/custom/boss_arcane_golem.glb"
	if is_stag:
		path = "res://assets/models/custom/boss_forest_deer_spirit.glb"
	elif is_magma:
		path = "res://assets/models/custom/ghibli_magma_colossus_boss.glb"
	elif is_frost_wyrm:
		path = "res://assets/models/custom/boss_frost_wyrm.glb"
	elif is_sun_sphinx:
		path = "res://assets/models/custom/boss_sun_sphinx.glb"
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			_model_root = ps.instantiate() as Node3D
			add_child(_model_root)
			_core_node = _model_root.find_child("BossCore", true, false) as Node3D
			if _core_node == null:
				_core_node = _model_root.find_child("MagmaCore", true, false) as Node3D
			_arm_l = _model_root.find_child("BossArmL", true, false) as Node3D
			_arm_r = _model_root.find_child("BossArmR", true, false) as Node3D
			_crown_ring = _model_root.find_child("BossCrownRing", true, false) as Node3D
			if _crown_ring == null:
				_crown_ring = _model_root.find_child("MagmaHalo", true, false) as Node3D
			if is_instance_valid(_crown_ring):
				_crown_base_y = _crown_ring.position.y
			elif is_magma:
				_crown_base_y = 5.18
			elif is_frost_wyrm:
				_crown_base_y = 4.75
			elif is_sun_sphinx:
				_crown_base_y = 4.65

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 3.2 if is_magma else (3.15 if is_sun_sphinx else (3.1 if is_frost_wyrm else 2.9)), 0.8)
	lgt.light_color = Color(1.0, 0.46, 0.14) if is_magma else (Color(1.0, 0.80, 0.28) if is_sun_sphinx else (Color(0.38, 0.94, 1.0) if is_frost_wyrm else (Color(0.36, 0.96, 0.74) if is_stag else Color(0.28, 0.88, 0.78))))
	lgt.light_energy = 3.5 if (is_magma or is_sun_sphinx) else (3.4 if is_frost_wyrm else 2.8)
	lgt.omni_range = 20.0 if (is_magma or is_frost_wyrm or is_sun_sphinx) else 16.0
	add_child(lgt)
	_boss_light = lgt
	_base_light_energy = lgt.light_energy

	# Round 79: Glowing BossCore Weakpoint Halo (1.30x Crit target, explicit StandardMaterial3D NULL_MAT=0!)
	var wp_mesh := TorusMesh.new()
	wp_mesh.inner_radius = 0.56
	wp_mesh.outer_radius = 0.68
	wp_mesh.rings = 20
	wp_mesh.ring_segments = 10
	var wp_mat := StandardMaterial3D.new()
	wp_mat.albedo_color = Color(1.0, 0.92, 0.36, 0.85)
	wp_mat.emission_enabled = true
	wp_mat.emission = Color(1.0, 0.84, 0.24)
	wp_mat.emission_energy_multiplier = 2.8
	wp_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wp_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wp_mesh.material = wp_mat
	_core_weakpoint_halo = MeshInstance3D.new()
	_core_weakpoint_halo.name = "BossCoreWeakpointHalo"
	_core_weakpoint_halo.mesh = wp_mesh
	_core_weakpoint_halo.material_override = wp_mat
	_core_weakpoint_halo.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	_core_weakpoint_halo.position = Vector3(0.0, 3.05 if is_magma else (2.90 if is_sun_sphinx else (2.85 if is_frost_wyrm else 2.65)), 0.0)
	_core_weakpoint_halo.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_core_weakpoint_halo)

	# Round 79: Glowing ground telegraph warning ring for ALL 5 boss variants (including Titan & Forest Stag 1.0s Crystal Quake!)
	var tr_mesh := TorusMesh.new()
	var tr_outer: float = SOLAR_FLARE_RADIUS if is_sun_sphinx else (FROST_NOVA_RADIUS if is_frost_wyrm else (MAGMA_SLAM_RADIUS if is_magma else CRYSTAL_QUAKE_RADIUS))
	tr_mesh.inner_radius = maxf(2.0, tr_outer - 0.85)
	tr_mesh.outer_radius = tr_outer
	tr_mesh.rings = 28
	tr_mesh.ring_segments = 12
	var tr_col: Color = Color(1.0, 0.82, 0.24, 0.78) if is_sun_sphinx else (Color(0.32, 0.92, 1.0, 0.78) if is_frost_wyrm else (Color(1.0, 0.48, 0.10, 0.74) if is_magma else (Color(0.38, 0.98, 0.76, 0.76) if is_stag else Color(0.92, 0.44, 1.0, 0.78))))
	var tr_mat := StandardMaterial3D.new()
	tr_mat.albedo_color = tr_col
	tr_mat.emission_enabled = true
	tr_mat.emission = Color(tr_col.r, tr_col.g, tr_col.b)
	tr_mat.emission_energy_multiplier = 3.2
	tr_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tr_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tr_mesh.material = tr_mat
	_slam_telegraph_ring = MeshInstance3D.new()
	_slam_telegraph_ring.name = "SolarFlareTelegraphRing" if is_sun_sphinx else ("FrostNovaTelegraphRing" if is_frost_wyrm else ("MoltenSlamTelegraphRing" if is_magma else "CrystalQuakeTelegraphRing"))
	_slam_telegraph_ring.mesh = tr_mesh
	_slam_telegraph_ring.material_override = tr_mat
	_slam_telegraph_ring.position = Vector3(0.0, 0.22, 0.0)
	_slam_telegraph_ring.visible = false
	_slam_telegraph_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_slam_telegraph_ring)

	# Round 131 (AI Council Sprint 3): Plain CylinderMesh + shared StandardMaterial3D countdown fill disc (0 ShaderMaterial.new()!)
	var fill_mesh := CylinderMesh.new()
	fill_mesh.top_radius = maxf(1.8, tr_outer - 0.35)
	fill_mesh.bottom_radius = fill_mesh.top_radius
	fill_mesh.height = 0.06
	fill_mesh.radial_segments = 24
	fill_mesh.rings = 1
	var fill_mat := StandardMaterial3D.new()
	fill_mat.albedo_color = Color(tr_col.r, tr_col.g, tr_col.b, 0.30)
	fill_mat.emission_enabled = true
	fill_mat.emission = Color(tr_col.r, tr_col.g, tr_col.b)
	fill_mat.emission_energy_multiplier = 1.45
	fill_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fill_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	fill_mesh.material = fill_mat
	_slam_telegraph_fill = MeshInstance3D.new()
	_slam_telegraph_fill.name = "TelegraphCountdownFill"
	_slam_telegraph_fill.mesh = fill_mesh
	_slam_telegraph_fill.material_override = fill_mat
	_slam_telegraph_fill.position = Vector3(0.0, 0.14, 0.0)
	_slam_telegraph_fill.scale = Vector3(0.15, 1.0, 0.15)
	_slam_telegraph_fill.visible = false
	_slam_telegraph_fill.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_slam_telegraph_fill)

	_hp_label = Label3D.new()
	_hp_label.name = "BossOverheadLabel"
	var icon_str := "🔥" if is_magma else ("☀️" if is_sun_sphinx else ("❄️" if is_frost_wyrm else ("🦌" if is_stag else "👹")))
	_hp_label.text = "%s %s\nHP: %d / %d" % [icon_str, boss_name, int(hp), int(max_hp)]
	_hp_label.position = Vector3(0.0, 5.95 if is_magma else (5.85 if is_sun_sphinx else (5.75 if is_frost_wyrm else 5.25)), 0.0)
	_hp_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_hp_label.font_size = 44
	_hp_label.outline_size = 10
	_hp_label.modulate = Color(1.0, 0.80, 0.44) if is_magma else (Color(1.0, 0.90, 0.52) if is_sun_sphinx else (Color(0.76, 0.97, 1.0) if is_frost_wyrm else (Color(0.84, 1.0, 0.88) if is_stag else Color(0.72, 0.98, 0.88))))
	_hp_label.outline_modulate = Color(0.18, 0.06, 0.04) if is_magma else (Color(0.20, 0.11, 0.03) if is_sun_sphinx else (Color(0.06, 0.14, 0.24) if is_frost_wyrm else Color(0.06, 0.12, 0.10)))
	add_child(_hp_label)


func _process(delta: float) -> void:
	if not is_alive:
		return
	_t += delta
	if is_instance_valid(_core_node):
		_core_node.rotate_y(delta * (3.6 if phase >= 2 else 1.8))
	if is_instance_valid(_core_weakpoint_halo):
		_core_weakpoint_halo.global_position = get_boss_core_world_pos()
		_core_weakpoint_halo.rotate_z(delta * 2.4)
		var wp_s: float = 0.94 + 0.10 * sin(_t * 7.5)
		_core_weakpoint_halo.scale = Vector3(wp_s, wp_s, wp_s)
	if is_instance_valid(_crown_ring):
		_crown_ring.rotate_y(-delta * (2.5 if phase >= 2 else 1.2))
		_crown_ring.position.y = _crown_base_y + sin(_t * 2.8) * 0.12
	var swing := sin(_t * (4.2 if phase >= 2 else 2.2)) * 0.22
	if stagger_timer > 0.0:
		swing = 0.58 + sin(_t * 22.0) * 0.14
	elif _slam_telegraph_timer > 0.0:
		swing = -0.85
	if is_instance_valid(_arm_l):
		_arm_l.rotation.x = swing
	if is_instance_valid(_arm_r):
		_arm_r.rotation.x = swing if _slam_telegraph_timer > 0.0 else -swing
	if is_instance_valid(_slam_telegraph_ring):
		_slam_telegraph_ring.visible = (_slam_telegraph_timer > 0.0)
		if _slam_telegraph_ring.visible:
			var pulse := 0.92 + 0.12 * sin(_t * 18.0)
			_slam_telegraph_ring.scale = Vector3(pulse, 1.0, pulse)
	if is_instance_valid(_slam_telegraph_fill):
		_slam_telegraph_fill.visible = (_slam_telegraph_timer > 0.0)
		if _slam_telegraph_fill.visible:
			var prog: float = 1.0 - clampf(_slam_telegraph_timer / maxf(0.05, _slam_telegraph_max), 0.0, 1.0)
			var fsc: float = lerpf(0.15, 1.0, prog)
			_slam_telegraph_fill.scale = Vector3(fsc, 1.0, fsc)
	if _boss_hit_flash_timer > 0.0:
		_boss_hit_flash_timer = maxf(0.0, _boss_hit_flash_timer - delta)
		if _boss_hit_flash_timer <= 0.0:
			_clear_boss_hit_flash()
	if is_instance_valid(_phase2_enrage_aura) and _phase2_enrage_aura.visible:
		_phase2_enrage_aura.rotate_y(delta * 2.2)
		var epulse := 1.0 + 0.08 * sin(_t * 6.0)
		_phase2_enrage_aura.scale = Vector3(epulse, 1.0, epulse)
	if is_instance_valid(_hp_label):
		var is_stag := (boss_variant == "forest_stag")
		var is_magma := (boss_variant == "magma_colossus")
		var is_frost_wyrm := (boss_variant == "frost_wyrm")
		var is_sun_sphinx := (boss_variant == "sun_sphinx")
		var icon_str := "🔥" if is_magma else ("☀️" if is_sun_sphinx else ("❄️" if is_frost_wyrm else ("🦌" if is_stag else "👹")))
		var ph_tag := " [STAGGERED!]" if stagger_timer > 0.0 else (" [ENRAGED P2]" if phase >= 2 else "")
		var next_txt := "%s %s%s\nHP: %d / %d" % [icon_str, boss_name, ph_tag, int(maxf(0.0, ceil(hp))), int(max_hp)]
		if next_txt != _last_hp_label_text:
			_last_hp_label_text = next_txt
			_hp_label.text = next_txt
		if phase != _last_hp_label_phase:
			_last_hp_label_phase = phase
			_hp_label.modulate = (Color(0.50, 0.98, 1.0) if is_frost_wyrm else (Color(1.0, 0.78, 0.22) if is_sun_sphinx else Color(1.0, 0.56, 0.26))) if phase >= 2 else (Color(1.0, 0.80, 0.44) if is_magma else (Color(1.0, 0.90, 0.52) if is_sun_sphinx else (Color(0.76, 0.97, 1.0) if is_frost_wyrm else (Color(0.84, 1.0, 0.88) if is_stag else Color(0.72, 0.98, 0.88)))))


func _physics_process(delta: float) -> void:
	if not is_alive:
		return
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		if _has_net_pose:
			global_position = global_position.lerp(_net_target_pos, clampf(delta * 12.0, 0.0, 1.0))
			rotation.y = lerp_angle(rotation.y, _net_target_yaw, clampf(delta * 12.0, 0.0, 1.0))
		# Round 131 (AI Council Sprint 3): Client local telegraph/stagger interpolation & instant stagger cancel!
		if stagger_timer > 0.0:
			stagger_timer = maxf(0.0, stagger_timer - delta)
			_slam_telegraph_timer = 0.0
		elif _slam_telegraph_timer > 0.0:
			_slam_telegraph_timer = maxf(0.0, _slam_telegraph_timer - delta)
		return
	if world_ref == null:
		return
	if GameConfig.match_pace != "explore" and GameConfig.match_mode != "duel_1v1" and ("storm_zone" in world_ref) and world_ref.storm_zone != null:
		if float(world_ref.storm_zone.current_radius) <= 25.0:
			_apply_boss_defeated_local()
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_boss_defeated.rpc(0)
			if world_ref.has_method("_push_feed_all"):
				world_ref.call("_push_feed_all", GameConfig.tr_keyed("🌀 %s retreated as the Final Circle closed (<=25m)!", "🌀 %s ถอนทัพเมื่อวงสุดท้ายบีบแคบ (<=25m)!") % boss_name)
			return

	_cast_cd = maxf(0.0, _cast_cd - delta)
	_quake_cd = maxf(0.0, _quake_cd - delta)
	_phase2_shock_cd = maxf(0.0, _phase2_shock_cd - delta)
	if _provoked_aggro_timer > 0.0:
		_provoked_aggro_timer = maxf(0.0, _provoked_aggro_timer - delta)
		if _provoked_aggro_timer <= 0.0:
			_provoked_attacker_id = -1
	if primed_element_timer > 0.0:
		primed_element_timer = maxf(0.0, primed_element_timer - delta)
		if primed_element_timer <= 0.0:
			primed_element = ""

	# Round 102: BossCore Weakpoint Stagger-Break pauses boss movement & AoE attacks cleanly for 2.6s!
	if stagger_timer > 0.0:
		stagger_timer = maxf(0.0, stagger_timer - delta)
		_slam_telegraph_timer = 0.0
		velocity.x = lerpf(velocity.x, 0.0, clampf(delta * 12.0, 0.0, 1.0))
		velocity.z = lerpf(velocity.z, 0.0, clampf(delta * 12.0, 0.0, 1.0))
		velocity.y -= 26.0 * delta
		move_and_slide()
		return

	var is_magma := (boss_variant == "magma_colossus")
	var is_frost_wyrm := (boss_variant == "frost_wyrm")
	var is_sun_sphinx := (boss_variant == "sun_sphinx")

	# Complete telegraphed AoE attack once windup finishes (ALL 5 boss variants!)
	if _slam_telegraph_timer > 0.0:
		_slam_telegraph_timer = maxf(0.0, _slam_telegraph_timer - delta)
		velocity.x = lerpf(velocity.x, 0.0, clampf(delta * 10.0, 0.0, 1.0))
		velocity.z = lerpf(velocity.z, 0.0, clampf(delta * 10.0, 0.0, 1.0))
		if _slam_telegraph_timer <= 0.0:
			if is_frost_wyrm:
				_detonate_glacier_breath_nova()
			elif is_sun_sphinx:
				_detonate_solar_flare_burst()
			elif is_magma:
				_detonate_molten_ground_slam()
			else:
				_detonate_crystal_quake()

	var target: Combatant = null
	if GameConfig.match_pace != "explore" or _explore_provoked:
		target = _find_nearest_hero(42.0 if (is_magma or is_frost_wyrm or is_sun_sphinx) else 38.0)
		# Round 81: Anti-sniper cheese — wake and retaliate against long-range attackers (>42m) who shot the boss!
		if target == null and _provoked_aggro_timer > 0.0 and _provoked_attacker_id > 0 and "combatants" in world_ref:
			var prov_raw: Variant = world_ref.combatants.get(_provoked_attacker_id)
			if prov_raw is Combatant and is_instance_valid(prov_raw):
				var prov_c := prov_raw as Combatant
				if prov_c.life_state != Combatant.LifeState.ELIMINATED and global_position.distance_to(prov_c.global_position) <= 115.0:
					target = prov_c
	if is_instance_valid(target) and _slam_telegraph_timer <= 0.0:
		var to_t := target.global_position - global_position
		var flat_t := Vector3(to_t.x, 0.0, to_t.z)
		var dist := flat_t.length()
		if dist > 0.2:
			var yaw := atan2(flat_t.x, flat_t.z)
			rotation.y = lerp_angle(rotation.y, yaw, clampf(delta * 5.0, 0.0, 1.0))

		var dist_home := Vector2(global_position.x - home_pos.x, global_position.z - home_pos.z).length()
		var max_leash := 24.0 if is_magma else (15.5 if (is_frost_wyrm or is_sun_sphinx) else 16.0)
		if dist > 11.5 and dist_home < max_leash:
			var move_dir := flat_t.normalized()
			var spd := 4.4 if phase >= 2 else 3.2
			velocity.x = move_dir.x * spd
			velocity.z = move_dir.z * spd
		else:
			velocity.x = lerpf(velocity.x, 0.0, clampf(delta * 8.0, 0.0, 1.0))
			velocity.z = lerpf(velocity.z, 0.0, clampf(delta * 8.0, 0.0, 1.0))

		if _quake_cd <= 0.0 and dist <= (14.5 if is_magma else (13.8 if is_sun_sphinx else 13.5)):
			if is_magma:
				execute_molten_ground_slam(false)
				_quake_cd = 5.2 if phase >= 2 else 7.2
			elif is_frost_wyrm:
				execute_glacier_breath_nova(false)
				_quake_cd = 4.8 if phase >= 2 else 6.8
			elif is_sun_sphinx:
				execute_solar_flare_burst(false)
				_quake_cd = 4.6 if phase >= 2 else 6.6
			else:
				execute_crystal_quake(false)
				_quake_cd = 5.5 if phase >= 2 else 7.5
		elif _cast_cd <= 0.0:
			if is_magma:
				fire_ember_meteor_lob(target)
				_cast_cd = 2.25 if phase >= 2 else 3.1
			elif is_frost_wyrm:
				fire_aurora_ice_volley(target)
				_cast_cd = 1.75 if phase >= 2 else 2.55
			elif is_sun_sphinx:
				fire_solar_orb_volley(target)
				_cast_cd = 1.70 if phase >= 2 else 2.50
			else:
				_fire_arcane_volleys(target)
				_cast_cd = 1.85 if phase >= 2 else 2.6
	elif _slam_telegraph_timer <= 0.0:
		# Drift smoothly back to Altar center when unengaged
		var to_h := Vector3(home_pos.x - global_position.x, 0.0, home_pos.z - global_position.z)
		if to_h.length() > 1.2:
			var hdir := to_h.normalized()
			velocity.x = hdir.x * 2.8
			velocity.z = hdir.z * 2.8
		else:
			velocity.x = 0.0
			velocity.z = 0.0

	if not is_on_floor():
		velocity.y -= 24.0 * delta
	move_and_slide()
	var th := TerrainMath.get_height(global_position.x, global_position.z)
	if global_position.y < th:
		global_position.y = th

	if NetworkManager.is_networked and multiplayer.is_server():
		_net_sync_accum += delta
		if _net_sync_accum >= 0.1:
			_net_sync_accum = 0.0
			_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, _slam_telegraph_timer, _slam_telegraph_max, stagger_timer)


func _find_nearest_hero(max_range: float) -> Combatant:
	if world_ref == null or not ("combatants" in world_ref):
		return null
	var best: Combatant = null
	var best_d2 := max_range * max_range
	for c_raw in world_ref.combatants.values():
		var c := c_raw as Combatant
		if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		var d2 := global_position.distance_squared_to(c.global_position)
		if d2 < best_d2:
			best_d2 = d2
			best = c
	return best


func _fire_arcane_volleys(target: Combatant) -> void:
	if world_ref == null or not world_ref.has_method("spawn_projectile_for_all"):
		return
	var is_stag := (boss_variant == "forest_stag")
	var eid := entity_id
	var origin := global_position + Vector3(0.0, 2.75, 0.0)
	var base_dir := (target.global_position + Vector3(0.0, 1.05, 0.0) - origin).normalized()
	origin += base_dir * 1.35
	var angles: Array = [0.0, -0.22, 0.22] if phase >= 2 else [0.0]
	if is_stag:
		angles = [-0.36, -0.18, 0.0, 0.18, 0.36] if phase >= 2 else [-0.28, 0.0, 0.28]
	var dmg := (155.0 if phase >= 2 else 125.0) if is_stag else (175.0 if phase >= 2 else 145.0)
	for a in angles:
		var dir := base_dir.rotated(Vector3.UP, float(a))
		world_ref.call("spawn_projectile_for_all", eid, BOSS_TEAM_ID, origin, dir * 32.0, 0.0, dmg, 2.6, 5.0, "arcane")
	if world_ref.has_method("spawn_cast_flash"):
		world_ref.call("spawn_cast_flash", origin, Color(0.96, 0.56, 0.78) if is_stag else Color(0.28, 0.90, 0.78))
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "volley", origin, base_dir)


func execute_crystal_quake(immediate: bool = false) -> void:
	if world_ref == null:
		return
	var is_stag := (boss_variant == "forest_stag")
	_slam_telegraph_pos = global_position
	var ring_col := Color(0.96, 0.56, 0.78) if is_stag else Color(0.86, 0.44, 1.0)
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", _slam_telegraph_pos + Vector3(0.0, 0.22, 0.0), ring_col, CRYSTAL_QUAKE_RADIUS)
	if immediate:
		_slam_telegraph_timer = 0.0
		_detonate_crystal_quake()
	else:
		_slam_telegraph_timer = CRYSTAL_QUAKE_WINDUP
		_slam_telegraph_max = CRYSTAL_QUAKE_WINDUP
		if is_instance_valid(_slam_telegraph_ring):
			_slam_telegraph_ring.visible = true
		AudioManager.play_sfx_3d("crystal_quake_telegraph_charge", _slam_telegraph_pos + Vector3(0.0, 1.2, 0.0), -1.0)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, _slam_telegraph_timer, _slam_telegraph_max, stagger_timer)


func _execute_crystal_quake() -> void:
	execute_crystal_quake(false)


func _detonate_crystal_quake() -> void:
	if world_ref == null:
		return
	var qpos := _slam_telegraph_pos if _slam_telegraph_pos != Vector3.ZERO else global_position
	if is_instance_valid(_slam_telegraph_ring):
		_slam_telegraph_ring.visible = false
	if is_instance_valid(_slam_telegraph_fill):
		_slam_telegraph_fill.visible = false
	_clear_boss_hit_flash()
	var is_stag := (boss_variant == "forest_stag")
	AudioManager.play_sfx_3d("forest_stag_chime" if is_stag else "boss_roar", qpos, -1.0)
	var ring_col := Color(0.96, 0.56, 0.78) if is_stag else Color(0.76, 0.86, 0.36)
	var blast_col := Color(0.36, 0.98, 0.76) if is_stag else Color(0.32, 0.88, 0.74)
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", qpos + Vector3(0.0, 0.25, 0.0), ring_col, CRYSTAL_QUAKE_RADIUS)
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "crystal_quake", qpos + Vector3(0.0, 0.20, 0.0), Vector3.UP)
	if world_ref.has_method("trigger_aoe_damage"):
		world_ref.call("trigger_aoe_damage", entity_id, BOSS_TEAM_ID, qpos, CRYSTAL_QUAKE_RADIUS, 210.0 if phase >= 2 else 165.0, 13.0, blast_col)


# Round 53 Boss #3 Signature Attack 1 — Molten Ground Slam (telegraphed glowing amber-lava ring + AoE shockwave!)
func execute_molten_ground_slam(immediate: bool = false) -> void:
	if world_ref == null:
		return
	_slam_telegraph_pos = global_position
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", _slam_telegraph_pos + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.56, 0.12), MAGMA_SLAM_RADIUS)
	if immediate:
		_slam_telegraph_timer = 0.0
		_detonate_molten_ground_slam()
	else:
		_slam_telegraph_timer = 0.72 if phase >= 2 else 0.88
		_slam_telegraph_max = _slam_telegraph_timer
		if is_instance_valid(_slam_telegraph_ring):
			_slam_telegraph_ring.visible = true
		AudioManager.play_sfx_3d("caldera_forge_bellows_flare", _slam_telegraph_pos + Vector3(0.0, 1.5, 0.0), -1.0)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, _slam_telegraph_timer, _slam_telegraph_max, stagger_timer)


func _detonate_molten_ground_slam() -> void:
	if world_ref == null:
		return
	var slam_pos := _slam_telegraph_pos if _slam_telegraph_pos != Vector3.ZERO else global_position
	if is_instance_valid(_slam_telegraph_ring):
		_slam_telegraph_ring.visible = false
	if is_instance_valid(_slam_telegraph_fill):
		_slam_telegraph_fill.visible = false
	_clear_boss_hit_flash()
	AudioManager.play_sfx_3d("magma_boss_slam", slam_pos, -0.5)
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", slam_pos + Vector3(0.0, 0.28, 0.0), Color(1.0, 0.38, 0.06), MAGMA_SLAM_RADIUS)
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "crystal_quake", slam_pos + Vector3(0.0, 0.25, 0.0), Vector3.UP)
	if world_ref.has_method("trigger_aoe_damage"):
		world_ref.call("trigger_aoe_damage", entity_id, BOSS_TEAM_ID, slam_pos, MAGMA_SLAM_RADIUS, 235.0 if phase >= 2 else 185.0, 15.0, Color(1.0, 0.46, 0.10))


# Round 53 Boss #3 Signature Attack 2 — Ember Meteor Lob (launches 3 fiery volcanic projectiles at nearby combatants!)
func fire_ember_meteor_lob(primary_target: Combatant = null) -> int:
	if world_ref == null or not world_ref.has_method("spawn_projectile_for_all"):
		return 0
	var targets: Array[Combatant] = []
	if is_instance_valid(primary_target) and primary_target.life_state != Combatant.LifeState.ELIMINATED:
		targets.append(primary_target)
	if "combatants" in world_ref:
		for c_raw in world_ref.combatants.values():
			var c := c_raw as Combatant
			if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED or c in targets:
				continue
			if global_position.distance_squared_to(c.global_position) <= 44.0 * 44.0:
				targets.append(c)
				if targets.size() >= 3:
					break
	if targets.is_empty():
		return 0

	var origin := global_position + Vector3(0.0, 3.35, 0.0)
	var grav := 12.0
	var dmg := 175.0 if phase >= 2 else 140.0
	var launched := 0
	var fan_offsets := [0.0, -0.26, 0.26]
	for i in range(3):
		var tgt: Combatant = targets[i % targets.size()]
		var aim_pt := tgt.global_position + Vector3(0.0, 0.85, 0.0)
		var to_aim := aim_pt - origin
		var flat := Vector3(to_aim.x, 0.0, to_aim.z)
		var hdist := maxf(4.0, flat.length())
		var dir_flat := (flat / hdist) if flat.length_squared() > 0.01 else Vector3.FORWARD
		if i >= targets.size():
			dir_flat = dir_flat.rotated(Vector3.UP, float(fan_offsets[i]))
			aim_pt = origin + dir_flat * hdist
			aim_pt.y = TerrainMath.get_height(aim_pt.x, aim_pt.z) + 0.5
		var flight_t := clampf(hdist / (25.0 if phase >= 2 else 21.5), 0.55, 1.45)
		var vx := (aim_pt.x - origin.x) / flight_t
		var vz := (aim_pt.z - origin.z) / flight_t
		var vy := (aim_pt.y - origin.y + 0.5 * grav * flight_t * flight_t) / flight_t
		var launch_pos := origin + dir_flat * 1.45
		world_ref.call("spawn_projectile_for_all", entity_id, BOSS_TEAM_ID, launch_pos, Vector3(vx, vy, vz), grav, dmg, 3.2, 7.5, "fireball")
		launched += 1

	var base_dir := (targets[0].global_position - origin).normalized()
	if world_ref.has_method("spawn_cast_flash"):
		world_ref.call("spawn_cast_flash", origin, Color(1.0, 0.46, 0.10))
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "volley", origin, base_dir)
	return launched


# Round 60 Boss #4 Signature Attack 1 — Telegraphed Glacier Breath / Frost-Ring Nova (1.15s windup, r=9.0m, 195/245 DMG + 40% Frost Slow 3.0s!)
func execute_glacier_breath_nova(immediate: bool = false) -> void:
	if world_ref == null:
		return
	_slam_telegraph_pos = global_position
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", _slam_telegraph_pos + Vector3(0.0, 0.22, 0.0), Color(0.36, 0.94, 1.0), FROST_NOVA_RADIUS)
	if immediate:
		_slam_telegraph_timer = 0.0
		_detonate_glacier_breath_nova()
	else:
		_slam_telegraph_timer = FROST_NOVA_WINDUP
		_slam_telegraph_max = FROST_NOVA_WINDUP
		if is_instance_valid(_slam_telegraph_ring):
			_slam_telegraph_ring.visible = true
		AudioManager.play_sfx_3d("frost_wyrm_roar", _slam_telegraph_pos + Vector3(0.0, 1.5, 0.0), -1.2)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, _slam_telegraph_timer, _slam_telegraph_max, stagger_timer)


func _detonate_glacier_breath_nova() -> void:
	if world_ref == null:
		return
	var nova_pos := _slam_telegraph_pos if _slam_telegraph_pos != Vector3.ZERO else global_position
	if is_instance_valid(_slam_telegraph_ring):
		_slam_telegraph_ring.visible = false
	if is_instance_valid(_slam_telegraph_fill):
		_slam_telegraph_fill.visible = false
	_clear_boss_hit_flash()
	AudioManager.play_sfx_3d("frost_wyrm_blizzard", nova_pos, -0.5)
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", nova_pos + Vector3(0.0, 0.28, 0.0), Color(0.36, 0.95, 1.0), FROST_NOVA_RADIUS)
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "crystal_quake", nova_pos + Vector3(0.0, 0.25, 0.0), Vector3.UP)
	var nova_dmg: float = 245.0 if phase >= 2 else 195.0
	if world_ref.has_method("trigger_aoe_damage"):
		world_ref.call("trigger_aoe_damage", entity_id, BOSS_TEAM_ID, nova_pos, FROST_NOVA_RADIUS, nova_dmg, 13.5, Color(0.36, 0.95, 1.0))
	if "combatants" in world_ref:
		for c_raw in world_ref.combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var c := c_raw as Combatant
			if c.team_id == BOSS_TEAM_ID or c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			if nova_pos.distance_to(c.global_position) <= FROST_NOVA_RADIUS:
				if world_ref.has_method("has_aoe_line_of_sight_for_target") and not bool(world_ref.call("has_aoe_line_of_sight_for_target", nova_pos, c)):
					continue
				if c.has_method("apply_slow"):
					c.call("apply_slow", FROST_NOVA_SLOW_MULT, FROST_NOVA_SLOW_DURATION)
				else:
					c.frost_slow_timer = maxf(c.frost_slow_timer, FROST_NOVA_SLOW_DURATION)


# Round 60 Boss #4 Signature Attack 2 — Aurora Ice-Shard Fan Volley (3 bolts P1, 5 bolts P2!)
func fire_aurora_ice_volley(primary_target: Combatant = null) -> int:
	if world_ref == null or not world_ref.has_method("spawn_projectile_for_all"):
		return 0
	var tgt: Combatant = primary_target
	if not is_instance_valid(tgt) or tgt.life_state == Combatant.LifeState.ELIMINATED:
		tgt = _find_nearest_hero(44.0)
	if not is_instance_valid(tgt):
		return 0
	var origin := global_position + Vector3(0.0, 2.85, 0.0)
	var base_dir := (tgt.global_position + Vector3(0.0, 1.05, 0.0) - origin).normalized()
	if base_dir.length_squared() < 0.001:
		base_dir = Vector3.FORWARD
	origin += base_dir * 1.45
	var angles: Array = [-0.36, -0.18, 0.0, 0.18, 0.36] if phase >= 2 else [-0.22, 0.0, 0.22]
	var bolt_spd: float = 46.0 if phase >= 2 else 42.0
	var dmg: float = 160.0 if phase >= 2 else 130.0
	var launched: int = 0
	for a in angles:
		var dir := base_dir.rotated(Vector3.UP, float(a))
		world_ref.call("spawn_projectile_for_all", entity_id, BOSS_TEAM_ID, origin, dir * bolt_spd, 0.0, dmg, 1.8, 4.5, "arcane")
		launched += 1
	if world_ref.has_method("spawn_cast_flash"):
		world_ref.call("spawn_cast_flash", origin, Color(0.36, 0.95, 1.0))
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "volley", origin, base_dir)
	return launched


# Round 61 Boss #5 Signature Attack 1 — Telegraphed Solar Flare Pillar (1.15s windup, r=9.2m, 205/260 DMG + 14.0 KB + sphinx_solar_flare SFX!)
func execute_solar_flare_burst(immediate: bool = false) -> void:
	if world_ref == null:
		return
	_slam_telegraph_pos = global_position
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", _slam_telegraph_pos + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.84, 0.28), SOLAR_FLARE_RADIUS)
	if immediate:
		_slam_telegraph_timer = 0.0
		_detonate_solar_flare_burst()
	else:
		_slam_telegraph_timer = SOLAR_FLARE_WINDUP
		_slam_telegraph_max = SOLAR_FLARE_WINDUP
		if is_instance_valid(_slam_telegraph_ring):
			_slam_telegraph_ring.visible = true
		AudioManager.play_sfx_3d("sun_sphinx_solar_gong", _slam_telegraph_pos + Vector3(0.0, 1.5, 0.0), -1.0)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, _slam_telegraph_timer, _slam_telegraph_max, stagger_timer)


func _detonate_solar_flare_burst() -> void:
	if world_ref == null:
		return
	var flare_pos := _slam_telegraph_pos if _slam_telegraph_pos != Vector3.ZERO else global_position
	if is_instance_valid(_slam_telegraph_ring):
		_slam_telegraph_ring.visible = false
	if is_instance_valid(_slam_telegraph_fill):
		_slam_telegraph_fill.visible = false
	_clear_boss_hit_flash()
	AudioManager.play_sfx_3d("sphinx_solar_flare", flare_pos, -0.5)
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", flare_pos + Vector3(0.0, 0.28, 0.0), Color(1.0, 0.82, 0.22), SOLAR_FLARE_RADIUS)
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "crystal_quake", flare_pos + Vector3(0.0, 0.25, 0.0), Vector3.UP)
	var flare_dmg: float = 260.0 if phase >= 2 else 205.0
	if world_ref.has_method("trigger_aoe_damage"):
		world_ref.call("trigger_aoe_damage", entity_id, BOSS_TEAM_ID, flare_pos, SOLAR_FLARE_RADIUS, flare_dmg, 14.0, Color(1.0, 0.84, 0.26))


# Round 61 Boss #5 Signature Attack 2 — Golden Sand-Star Volley (3 bolts P1, 5 bolts P2 toward nearby targets!)
func fire_solar_orb_volley(primary_target: Combatant = null) -> int:
	if world_ref == null or not world_ref.has_method("spawn_projectile_for_all"):
		return 0
	var tgt: Combatant = primary_target
	if not is_instance_valid(tgt) or tgt.life_state == Combatant.LifeState.ELIMINATED:
		tgt = _find_nearest_hero(44.0)
	if not is_instance_valid(tgt):
		return 0
	var origin := global_position + Vector3(0.0, 2.95, 0.0)
	var base_dir := (tgt.global_position + Vector3(0.0, 1.05, 0.0) - origin).normalized()
	if base_dir.length_squared() < 0.001:
		base_dir = Vector3.FORWARD
	origin += base_dir * 1.45
	var angles: Array = [-0.36, -0.18, 0.0, 0.18, 0.36] if phase >= 2 else [-0.22, 0.0, 0.22]
	var bolt_spd: float = 46.0 if phase >= 2 else 42.0
	var dmg: float = 165.0 if phase >= 2 else 135.0
	var launched: int = 0
	for a in angles:
		var dir := base_dir.rotated(Vector3.UP, float(a))
		world_ref.call("spawn_projectile_for_all", entity_id, BOSS_TEAM_ID, origin, dir * bolt_spd, 0.0, dmg, 2.0, 5.0, "fireball")
		launched += 1
	if world_ref.has_method("spawn_cast_flash"):
		world_ref.call("spawn_cast_flash", origin, Color(1.0, 0.84, 0.28))
	if world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "boss", "volley", origin, base_dir)
	return launched


func _get_variant_enrage_color() -> Color:
	if boss_variant == "sun_sphinx":
		return Color(1.0, 0.84, 0.22)
	if boss_variant == "frost_wyrm":
		return Color(0.36, 0.96, 1.0)
	if boss_variant == "magma_colossus":
		return Color(1.0, 0.42, 0.10)
	if boss_variant == "forest_stag":
		return Color(0.38, 0.98, 0.76)
	return Color(0.92, 0.44, 1.0)


func _ensure_phase2_enrage_aura() -> void:
	var p2_col := _get_variant_enrage_color()
	if not is_instance_valid(_phase2_enrage_aura):
		var aura_mesh := TorusMesh.new()
		aura_mesh.inner_radius = 2.15
		aura_mesh.outer_radius = 2.75
		aura_mesh.rings = 24
		aura_mesh.ring_segments = 10
		var aura_mat := StandardMaterial3D.new()
		aura_mat.albedo_color = Color(p2_col.r, p2_col.g, p2_col.b, 0.86)
		aura_mat.emission_enabled = true
		aura_mat.emission = p2_col
		aura_mat.emission_energy_multiplier = 3.0
		aura_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		aura_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		aura_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		aura_mesh.material = aura_mat
		_phase2_enrage_aura = MeshInstance3D.new()
		_phase2_enrage_aura.name = "Phase2EnrageAura"
		_phase2_enrage_aura.mesh = aura_mesh
		_phase2_enrage_aura.material_override = aura_mat
		_phase2_enrage_aura.position = Vector3(0.0, 0.32, 0.0)
		_phase2_enrage_aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_phase2_enrage_aura)
	_phase2_enrage_aura.visible = true


func _apply_phase2_visuals_and_banner_local() -> void:
	_ensure_phase2_enrage_aura()
	if is_instance_valid(_boss_light):
		var max_energy := maxf(_base_light_energy, 1.0) * 1.6
		_boss_light.light_energy = minf(_boss_light.light_energy * 1.45, max_energy)
	var is_magma_p2 := (boss_variant == "magma_colossus")
	var is_frost_p2 := (boss_variant == "frost_wyrm")
	var is_sphinx_p2 := (boss_variant == "sun_sphinx")
	var p2_sfx := "sphinx_sand_roar" if is_sphinx_p2 else ("frost_wyrm_roar" if is_frost_p2 else ("magma_boss_slam" if is_magma_p2 else "boss_roar"))
	AudioManager.play_sfx_3d("boss_phase2_enrage", global_position, -0.5)
	AudioManager.play_sfx_3d(p2_sfx, global_position, 0.0)
	if world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("show_boss_enrage_banner"):
		world_ref.hud.call("show_boss_enrage_banner", boss_name, boss_variant)
	emit_signal("phase2_enraged", self)


func _trigger_phase2_enrage() -> void:
	if not is_alive or phase != 1 or hp <= 0.0 or hp > max_hp * 0.50:
		return
	phase = 2
	var is_magma_p2 := (boss_variant == "magma_colossus")
	var is_frost_p2 := (boss_variant == "frost_wyrm")
	var is_sphinx_p2 := (boss_variant == "sun_sphinx")
	if world_ref != null:
		if world_ref.has_method("spawn_aoe_ring_all"):
			var p2_col := Color(1.0, 0.84, 0.26) if is_sphinx_p2 else (Color(0.36, 0.96, 1.0) if is_frost_p2 else (Color(1.0, 0.42, 0.08) if is_magma_p2 else Color(1.0, 0.68, 0.28)))
			var p2_rad := 11.2 if is_sphinx_p2 else (11.0 if is_frost_p2 else (10.5 if is_magma_p2 else 9.5))
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.3, 0.0), p2_col, p2_rad)
		if world_ref.has_method("spawn_class_ability_vfx_all"):
			world_ref.call("spawn_class_ability_vfx_all", "boss", "crystal_quake", global_position + Vector3(0.0, 0.25, 0.0), Vector3.UP)
		if world_ref.has_method("_push_feed_all"):
			var p2_msg := _l("☀️ Dune Sphinx Sun-Guardian enters Phase 2 — Solar Storm!", "☀️ Dune Sphinx Sun-Guardian เข้าสู่เฟส 2 พายุสุริยัน!") if is_sphinx_p2 else (_l("❄️ Frostpeak Glacier Wyrm enters Phase 2 — Aurora Blizzard!", "❄️ Frostpeak Glacier Wyrm เข้าสู่เฟส 2 พายุหิมะออโรร่า!") if is_frost_p2 else (_l("🔥 %s enters Phase 2 — Lava Eruption! (Magma Slams & Meteor Barrage!)", "🔥 %s เข้าสู่เฟส 2 ปะทุลาวา! (ทุบพื้นลาวา & อุกกาบาตเพลิงรัว!)") % boss_name if is_magma_p2 else _l("🔥 %s enters Phase 2 — Enraged! (Triple-Wave Barrage!)", "🔥 %s เข้าสู่เฟส 2 คลั่ง! (โจมตีรัว 3 ทิศทาง)") % boss_name))
			world_ref.call("_push_feed_all", p2_msg)
	_apply_phase2_visuals_and_banner_local()
	if boss_variant == "forest_stag" and world_ref != null and "biome_spirit_service" in world_ref and world_ref.biome_spirit_service != null:
		var blm: Dictionary = world_ref.biome_spirit_service.trigger_forest_stag_bloom(entity_id, float(Time.get_ticks_msec()) * 0.001)
		if bool(blm.get("triggered", false)):
			AudioManager.play_sfx_3d(String(blm.get("sfx", "forest_stag_bloom_chime")), global_position + Vector3(0.0, 2.5, 0.0), -1.0)
			if world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 2.6, 0.0), blm.get("vfx_color", Color(0.28, 0.96, 0.62)), 2.6)
	elif boss_variant == "magma_colossus" and world_ref != null and "volcanic_oasis_service" in world_ref and world_ref.volcanic_oasis_service != null:
		var eru: Dictionary = world_ref.volcanic_oasis_service.trigger_magma_colossus_eruption(entity_id, float(Time.get_ticks_msec()) * 0.001)
		if bool(eru.get("triggered", false)):
			AudioManager.play_sfx_3d(String(eru.get("sfx", "magma_colossus_hearth_roar")), global_position + Vector3(0.0, 2.8, 0.0), -0.8)
			if world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 2.8, 0.0), eru.get("vfx_color", Color(1.0, 0.44, 0.08)), 3.0)
	elif (boss_variant == "frost_wyrm" or boss_variant == "sun_sphinx") and world_ref != null and "celestial_sky_service" in world_ref and world_ref.celestial_sky_service != null:
		var p2r: Dictionary = world_ref.celestial_sky_service.trigger_pantheon_boss_phase2(entity_id, boss_variant, float(Time.get_ticks_msec()) * 0.001)
		if bool(p2r.get("triggered", false)):
			AudioManager.play_sfx_3d(String(p2r.get("sfx", "sun_sphinx_solar_gong")), global_position + Vector3(0.0, 2.8, 0.0), -0.8)
			if world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 2.8, 0.0), p2r.get("vfx_color", Color(1.0, 0.84, 0.24)), 3.0)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, _slam_telegraph_timer, _slam_telegraph_max, stagger_timer)


func reset_contribution_tracker() -> void:
	team_damage.clear()
	boss_mvp_team_id = -1


func record_team_damage(src_team_id: int, dmg_amount: float) -> void:
	if src_team_id <= 0 or src_team_id == BOSS_TEAM_ID or dmg_amount <= 0.0:
		return
	team_damage[src_team_id] = float(team_damage.get(src_team_id, 0.0)) + dmg_amount


func get_boss_contribution_info(local_team_id: int = 1) -> Dictionary:
	var total_dmg: float = 0.0
	var leader_tid: int = -1
	var best_dmg: float = 0.0
	for tid_raw in team_damage.keys():
		var tid: int = int(tid_raw)
		var dmg_val: float = maxf(0.0, float(team_damage[tid_raw]))
		if dmg_val <= 0.0:
			continue
		total_dmg += dmg_val
		if dmg_val > best_dmg or (is_equal_approx(dmg_val, best_dmg) and (leader_tid == -1 or tid < leader_tid)):
			best_dmg = dmg_val
			leader_tid = tid

	var leader_name: String = ""
	if leader_tid > 0:
		leader_name = "Team %d" % leader_tid
		if world_ref != null and "combatants" in world_ref:
			var fallback_name: String = ""
			for c_raw in world_ref.combatants.values():
				if not (c_raw is Combatant) or not is_instance_valid(c_raw):
					continue
				var c := c_raw as Combatant
				if c.team_id != leader_tid:
					continue
				if not c.display_name.is_empty():
					if fallback_name.is_empty():
						fallback_name = c.display_name
					if c.life_state != Combatant.LifeState.ELIMINATED:
						leader_name = c.display_name
						fallback_name = c.display_name
						break
			if leader_name.begins_with("Team ") and not fallback_name.is_empty():
				leader_name = fallback_name

	var leader_pct: int = clampi(int(round((best_dmg / total_dmg) * 100.0)), 0, 100) if total_dmg > 0.0 else 0
	var local_dmg: float = maxf(0.0, float(team_damage.get(local_team_id, 0.0)))
	var local_pct: int = clampi(int(round((local_dmg / total_dmg) * 100.0)), 0, 100) if total_dmg > 0.0 else 0
	return {
		"phase": phase,
		"leader_team_id": leader_tid,
		"leader_name": leader_name,
		"leader_pct": leader_pct,
		"local_team_pct": local_pct,
		"total_damage": total_dmg
	}


func _resolve_boss_elemental_reaction(elem_a: String, elem_b: String) -> String:
	if elem_a.is_empty() or elem_b.is_empty() or elem_a == elem_b:
		return ""
	var pair := [elem_a, elem_b]
	pair.sort()
	var key := "%s+%s" % [pair[0], pair[1]]
	match key:
		"ember+frost":
			return "steam_burst"
		"ember+gale":
			return "blazing_cyclone"
		"frost+starlight":
			return "stellar_shatter"
		"gale+starlight":
			return "solar_nova"
		"ember+starlight":
			return "solar_nova"
		"frost+gale":
			return "stellar_shatter"
	return ""


func apply_elemental_prime(element: String, attacker_id: int = -1) -> String:
	if element.is_empty() or not is_alive:
		return ""
	if not primed_element.is_empty() and primed_element != element and primed_element_timer > 0.0:
		var rx := _resolve_boss_elemental_reaction(primed_element, element)
		primed_element = ""
		primed_element_timer = 0.0
		if not rx.is_empty():
			last_elemental_reaction = rx
			var rx_pos := get_boss_core_world_pos()
			var rx_col := Color(1.0, 0.72, 0.26) if rx == "blazing_cyclone" else (Color(0.56, 0.96, 1.0) if rx == "stellar_shatter" else (Color(1.0, 0.90, 0.42) if rx == "solar_nova" else Color(0.84, 0.96, 1.0)))
			AudioManager.play_sfx_3d("elemental_reaction_burst", rx_pos, -1.0)
			if world_ref != null:
				if world_ref.has_method("spawn_aoe_ring_all"):
					world_ref.call("spawn_aoe_ring_all", rx_pos, rx_col, 4.8)
				if world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", rx_pos, rx_col, 2.2)
				if world_ref.has_method("show_damage_number_all"):
					world_ref.call("show_damage_number_all", rx_pos + _next_dmg_num_offset(true), int(BOSS_REACTION_BONUS_DMG), rx_col, true)
				if attacker_id > 0 and "local_player" in world_ref and world_ref.local_player != null and world_ref.local_player.entity_id == attacker_id and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
					var rx_disp := _format_reaction_name(rx)
					world_ref.hud.call("push_combat_popup", _l("✨ Elemental Reaction: %s! (+%d DMG)", "✨ ปฏิกิริยาธาตุบอส: %s! (+%d DMG)") % [rx_disp, int(BOSS_REACTION_BONUS_DMG)], rx_col)
			return rx
	primed_element = element
	primed_element_timer = 5.5
	return ""


static func get_effective_boss_core_crit_mult() -> float:
	return BOSS_CORE_CRIT_MULT + GameConfig.get_realm_modifier_float("headshot_mult_bonus", 0.0)


static func resolve_killer_display_name(killer_id: int, dynamic_boss: WorldBoss = null) -> String:
	if killer_id == SUN_SPHINX_ENTITY_ID:
		return "Dune Sphinx Sun-Guardian"
	if killer_id == FROST_WYRM_ENTITY_ID:
		return "Frostpeak Glacier Wyrm"
	if killer_id == MAGMA_ENTITY_ID:
		return "Calcifer Magma Colossus"
	if killer_id == STAG_ENTITY_ID:
		return "Celestial Forest Stag"
	if killer_id == BOSS_ENTITY_ID:
		return "Arcane Crystal Titan"
	if killer_id == DYNAMIC_PHASE3_ENTITY_ID:
		if is_instance_valid(dynamic_boss) and not dynamic_boss.boss_name.is_empty():
			return dynamic_boss.boss_name
		return "Wandering World Boss"
	return "Arcane Storm"


func apply_damage_authority(amount: float, attacker_id: int, hit_pos: Vector3, attacker_team_id: int = -1) -> void:
	if not is_alive:
		return
	if amount > 0.0:
		_explore_provoked = true
	last_hit_was_core_crit = false
	last_hit_was_high_ground = false
	last_elemental_reaction = ""
	var hit_ray_dir: Vector3 = _pending_hit_ray_dir
	_pending_hit_ray_dir = Vector3.ZERO
	var hit_elem_override: String = _pending_hit_element
	_pending_hit_element = ""
	if attacker_id > 0:
		_provoked_attacker_id = attacker_id
		_provoked_aggro_timer = 10.0
	var eff_amount: float = amount
	var atk_c: Combatant = null
	if attacker_id > 0 and world_ref != null and "combatants" in world_ref:
		var atk_raw: Variant = world_ref.combatants.get(attacker_id)
		if atk_raw is Combatant:
			atk_c = atk_raw as Combatant
			if atk_c.class_id == "hunter" and atk_c._windseeker_shot_timer > 0.0:
				atk_c._windseeker_shot_timer = 0.0
				if atk_c.global_position.distance_to(hit_pos) >= 24.0:
					eff_amount *= 1.15
			elif atk_c.class_id == "assassin" and atk_c._shadow_exec_shot_timer > 0.0:
				atk_c._shadow_exec_shot_timer = 0.0
				if hp < max_hp * 0.45:
					eff_amount *= 1.18
			# Round 79: High-Ground Advantage (+10%) applies to WorldBoss too!
			if atk_c.global_position.y >= global_position.y + BOSS_HIGH_GROUND_Y_DELTA:
				eff_amount *= BOSS_HIGH_GROUND_MULT
				last_hit_was_high_ground = true

	# Round 79+81+117: Glowing BossCore Weakpoint Crit (1.30x Classic / 1.75x Headhunter — ray-projected cleanly!)
	if is_boss_core_hit(hit_pos, hit_ray_dir):
		var core_mult: float = get_effective_boss_core_crit_mult()
		eff_amount *= core_mult
		last_hit_was_core_crit = true
		AudioManager.play_sfx_3d("boss_core_weakpoint_crit", hit_pos, -1.0)
		AudioManager.play_sfx_3d("boss_core_shatter_burst", hit_pos, -2.5)
		if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
			world_ref.call("spawn_vfx_burst_all", hit_pos, Color(1.0, 0.88, 0.28), 1.6)
		if is_instance_valid(atk_c) and world_ref != null and "local_player" in world_ref and world_ref.local_player == atk_c:
			AudioManager.play_sfx("boss_core_weakpoint_crit", -2.5, 0.04, 1.04)
			if "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
				world_ref.hud.call("push_combat_popup", _l("💎 Boss Core Crit! (%.2fx)", "💎 คริติคอลแกนกลางบอส! (%.2fx)") % core_mult, Color(1.0, 0.90, 0.30))
		# Round 102: 3 BossCore Weakpoint Crits within 12s trigger a 2.6s Core Shatter Stagger-Break!
		if world_ref != null and "boss_chicken_service" in world_ref and world_ref.boss_chicken_service != null:
			var sres: Dictionary = world_ref.boss_chicken_service.record_boss_weakpoint_hit(entity_id, float(Time.get_ticks_msec()) * 0.001)
			if bool(sres.get("shattered", false)):
				stagger_timer = maxf(stagger_timer, float(sres.get("stagger_sec", 2.6)))
				_slam_telegraph_timer = 0.0
				if NetworkManager.is_networked and multiplayer.is_server():
					_rpc_sync_boss_state.rpc(global_position, rotation.y, hp, max_hp, phase, is_alive, 0.0, _slam_telegraph_max, stagger_timer)
				if world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", get_boss_core_world_pos(), Color(0.42, 0.94, 1.0), 2.3)
				var tl_ref: MatchTimelineTracker = world_ref.match_timeline if ("match_timeline" in world_ref and world_ref.match_timeline is MatchTimelineTracker) else null
				var el_sec: float = float(world_ref._match_elapsed) if "_match_elapsed" in world_ref else 0.0
				world_ref.boss_chicken_service.apply_boss_stagger_rewards(atk_c, sres, GameConfig.ui_language == "en", world_ref.hud if "hud" in world_ref else null, tl_ref, el_sec)
				if boss_variant == "forest_stag" and "biome_spirit_service" in world_ref and world_ref.biome_spirit_service != null:
					var blm_s: Dictionary = world_ref.biome_spirit_service.trigger_forest_stag_bloom(entity_id, float(Time.get_ticks_msec()) * 0.001)
					if bool(blm_s.get("triggered", false)):
						AudioManager.play_sfx_3d(String(blm_s.get("sfx", "forest_stag_bloom_chime")), get_boss_core_world_pos(), -1.5)

	# Round 79+81+88: 4-Way Elemental Reactions on WorldBoss (honoring captured Empowered Strike element, _pending_proj_element & Scroll Ascension!)
	if is_instance_valid(atk_c):
		var atk_elem: String = ""
		if not hit_elem_override.is_empty():
			atk_elem = hit_elem_override
		elif not atk_c.empowered_strike_element.is_empty():
			atk_elem = atk_c.empowered_strike_element
		elif not atk_c._pending_proj_element.is_empty():
			atk_elem = atk_c._pending_proj_element
		elif atk_c.active_scroll_id == "flame_scroll":
			atk_elem = "ember"
		elif atk_c.active_scroll_id == "river_scroll":
			atk_elem = "frost"
		elif atk_c.active_scroll_id == "gale_scroll":
			atk_elem = "gale"
		elif atk_c.active_scroll_id == "star_scroll":
			atk_elem = "starlight"
		if not atk_elem.is_empty():
			var rx_id := apply_elemental_prime(atk_elem, attacker_id)
			if not rx_id.is_empty():
				var sc_mult_b: float = atk_c.get_scroll_ascension_mult() if atk_c.has_method("get_scroll_ascension_mult") else 1.0
				eff_amount += BOSS_REACTION_BONUS_DMG * sc_mult_b

	var prev_hp: float = hp
	hp = maxf(0.0, hp - eff_amount)
	var dealt: float = maxf(0.0, prev_hp - hp)
	if dealt >= 1.0:
		trigger_boss_hit_flash(0.065)

	var resolved_team_id: int = attacker_team_id if (attacker_team_id > 0 and attacker_team_id != BOSS_TEAM_ID) else -1
	if is_instance_valid(atk_c):
		if resolved_team_id <= 0:
			resolved_team_id = atk_c.team_id
		atk_c.damage_dealt += eff_amount
		atk_c.add_power_charge(1)
		atk_c.apply_tempo_stride_hit_shave()
		if atk_c.has_perk("vampiric_edge") and atk_c.life_state != Combatant.LifeState.ELIMINATED:
			var prev_atk_hp := atk_c.hp
			atk_c.hp = minf(atk_c.max_hp, atk_c.hp + eff_amount * 0.12)
			var healed := int(round(atk_c.hp - prev_atk_hp))
			if healed > 0 and world_ref.has_method("show_heal_number_all"):
				world_ref.call("show_heal_number_all", atk_c.global_position + Vector3(0.0, 1.9, 0.0), healed, true)
		atk_c.emit_signal("stats_changed", atk_c)
	record_team_damage(resolved_team_id, dealt)

	if world_ref != null and world_ref.has_method("show_damage_number_all"):
		var dmg_col := Color(1.0, 0.88, 0.24) if last_hit_was_core_crit else Color(0.86, 0.50, 1.0)
		world_ref.call("show_damage_number_all", hit_pos + _next_dmg_num_offset(false), int(round(eff_amount)), dmg_col, last_hit_was_core_crit)

	if is_alive and phase == 1 and hp <= max_hp * 0.50 and hp > 0.0:
		_trigger_phase2_enrage()

	if hp <= 0.0:
		var cinfo: Dictionary = get_boss_contribution_info()
		boss_mvp_team_id = int(cinfo.get("leader_team_id", -1))
		_apply_boss_defeated_local()
		# Round 79: Boss MVP damage-leader team claims unified Shard payout (<= 160 total) + permanent Boss Blessing in on_world_boss_defeated()!
		if boss_mvp_team_id > 0 and world_ref != null and world_ref.has_method("_push_feed_all"):
			var lname: String = String(cinfo.get("leader_name", "Team %d" % boss_mvp_team_id))
			var lpct: int = int(cinfo.get("leader_pct", 0))
			world_ref.call("_push_feed_all", _l("👑 Boss MVP: %s (%d%% DMG) claimed the Boss Blessing & top loot!", "👑 Boss MVP: %s (%d%% DMG) คว้าสิทธิ์พรบอส & รางวัลหลัก!") % [lname, lpct])
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_sync_boss_contribution.rpc(team_damage, boss_mvp_team_id)
			_rpc_boss_defeated.rpc(attacker_id)
		if world_ref != null and world_ref.has_method("on_world_boss_defeated"):
			world_ref.call("on_world_boss_defeated", self, attacker_id)
	elif NetworkManager.is_networked and multiplayer.is_server() and dealt > 0.0:
		_rpc_sync_boss_contribution.rpc(team_damage, boss_mvp_team_id)


func _apply_boss_defeated_local() -> void:
	is_alive = false
	hp = 0.0
	_slam_telegraph_timer = 0.0
	if is_instance_valid(_slam_telegraph_ring):
		_slam_telegraph_ring.visible = false
	if is_instance_valid(_slam_telegraph_fill):
		_slam_telegraph_fill.visible = false
	_clear_boss_hit_flash()
	if is_instance_valid(_phase2_enrage_aura):
		_phase2_enrage_aura.visible = false
	visible = false
	if _col_shape != null:
		_col_shape.disabled = true


func trigger_boss_hit_flash(duration: float = 0.065) -> void:
	if not is_alive or not is_instance_valid(_model_root) or duration <= 0.0:
		return
	var fmat := Combatant._get_shared_hit_flash_mat()
	_clear_boss_hit_flash()
	var stack: Array[Node] = [_model_root]
	while not stack.is_empty():
		var cur: Node = stack.pop_back()
		if cur is MeshInstance3D:
			var mi := cur as MeshInstance3D
			if mi.visible and mi.mesh != null and (mi.material_overlay == null or mi.material_overlay == fmat):
				mi.material_overlay = fmat
				_boss_hit_flash_meshes.append(mi)
		for ch in cur.get_children():
			stack.append(ch)
	_boss_hit_flash_timer = maxf(_boss_hit_flash_timer, duration)


func _clear_boss_hit_flash() -> void:
	var fmat := Combatant._shared_hit_flash_mat
	for mi in _boss_hit_flash_meshes:
		if is_instance_valid(mi) and (fmat == null or mi.material_overlay == fmat):
			mi.material_overlay = null
	_boss_hit_flash_meshes.clear()
	_boss_hit_flash_timer = 0.0


@rpc("authority", "call_remote", "unreliable")
func _rpc_sync_boss_state(pos: Vector3, yaw: float, cur_hp: float, m_hp: float, cur_phase: int, alive_flag: bool, sync_telegraph: float = -1.0, sync_telegraph_max: float = 0.0, sync_stagger: float = -1.0) -> void:
	_net_target_pos = pos
	_net_target_yaw = yaw
	_has_net_pose = true
	var prev_hp := hp
	hp = cur_hp
	max_hp = m_hp
	if alive_flag and cur_hp < prev_hp - 0.5:
		trigger_boss_hit_flash(0.065)
	if sync_stagger >= 0.0:
		stagger_timer = sync_stagger
	if sync_telegraph >= 0.0:
		_slam_telegraph_timer = 0.0 if stagger_timer > 0.0 else sync_telegraph
	if sync_telegraph_max > 0.05:
		_slam_telegraph_max = sync_telegraph_max
	var prev_phase := phase
	phase = cur_phase
	if prev_phase < 2 and phase >= 2 and alive_flag:
		_apply_phase2_visuals_and_banner_local()
	if not alive_flag and is_alive:
		_apply_boss_defeated_local()


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_boss_contribution(dmg_map: Dictionary, mvp_tid: int) -> void:
	team_damage = dmg_map.duplicate()
	boss_mvp_team_id = mvp_tid


@rpc("authority", "call_remote", "reliable")
func _rpc_boss_defeated(_killer_id: int) -> void:
	_apply_boss_defeated_local()
	if world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("refresh_world_status"):
		world_ref.hud.call("refresh_world_status")
