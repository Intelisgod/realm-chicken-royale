class_name Projectile
extends Node3D

signal hit_impact(proj: Projectile, hit_pos: Vector3, direct_target: Node)

const HEADSHOT_Y_OFFSET: float = 1.44 # Top ~0.41m of 1.85m HUMAN capsule (cleanly above 1.38m chest/muzzle plane)
const HEADSHOT_MAX_Y_OFFSET: float = 1.92 # Tight upper head crown bound (prevents Halo Headshots above head)
const HEADSHOT_Y_OFFSET_CROUCH: float = 0.86 # Low-profile 1.15m crouch/slide head zone bottom
const HEADSHOT_MAX_Y_OFFSET_CROUCH: float = 1.18 # Low-profile 1.15m crouch/slide head crown top
const HEADSHOT_MAX_HORIZ_RADIUS: float = 0.26 # Tight horizontal head sphere radius
const CHICKEN_FORGIVENESS_MAX_TOTAL_RADIUS: float = 0.50 # Cap swept-capsule forgiveness on Chicken targets
const HEADSHOT_DAMAGE_MULT: float = 1.35

var owner_id: int = 0
var owner_team: int = 1
var damage: float = 200.0
var base_weapon_dmg: float = 0.0
var velocity: Vector3 = Vector3.ZERO
var gravity_accel: float = 0.0
var splash_radius: float = 0.0
var knockback_force: float = 0.0
var proj_type: String = "arrow" # "axe", "arcane", "sniper", "arrow", "fireball", "blast_arrow", "concussion", "throw_axe"
var is_mythic: bool = false
var is_headshot: bool = false
var is_crit: bool = false
var is_power_shot: bool = false
var is_high_ground: bool = false
var _spawn_y_initialized: bool = false
var spawn_y: float = 0.0:
	set(v):
		spawn_y = v
		_spawn_y_initialized = true
var max_life: float = 3.2
var owner_is_bot: bool = false
var world_ref: Node = null
var spawn_pos: Vector3 = Vector3.ZERO

var _life: float = 0.0
var _trail_accum: float = 0.0
var _visual: Node3D
var _spin_accents: Array[Node3D] = []
var _has_hit: bool = false
var _hit_via_forgiveness: bool = false

static var _puff_shader: Shader = null
static var _ribbon_shader: Shader = null
static var _rune_shader: Shader = null


static func _get_puff_shader() -> Shader:
	if _puff_shader == null and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		_puff_shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
	return _puff_shader


static func _get_ribbon_shader() -> Shader:
	if _ribbon_shader == null and ResourceLoader.exists("res://shaders/ghibli_vfx_ribbon.gdshader"):
		_ribbon_shader = load("res://shaders/ghibli_vfx_ribbon.gdshader") as Shader
	return _ribbon_shader


static func _get_rune_shader() -> Shader:
	if _rune_shader == null and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		_rune_shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
	return _rune_shader


func get_effect_color() -> Color:
	if is_mythic:
		match proj_type:
			"sniper":
				return Color(0.58, 0.44, 0.96)
			"arcane":
				return Color(0.32, 0.90, 0.84)
			"axe", "throw_axe":
				return Color(1.0, 0.68, 0.22)
			"arrow":
				return Color(0.34, 0.90, 0.58)
	match proj_type:
		"fireball":
			return Color(1.0, 0.56, 0.16)
		"concussion":
			return Color(0.68, 0.52, 0.92)
		"sniper":
			return Color(0.28, 0.72, 0.84)
		"arcane":
			return Color(0.26, 0.86, 0.74)
		"blast_arrow":
			return Color(0.34, 0.88, 0.56)
		"throw_axe":
			return Color(1.0, 0.66, 0.22)
		"axe":
			return Color(0.96, 0.70, 0.28)
		_:
			return Color(0.36, 0.86, 0.60)


func _ready() -> void:
	add_to_group("projectiles")
	if spawn_pos == Vector3.ZERO:
		spawn_pos = global_position if is_inside_tree() else position
	if not _spawn_y_initialized:
		spawn_y = global_position.y if is_inside_tree() else position.y
	_build_visual()


func _build_visual() -> void:
	_visual = Node3D.new()
	add_child(_visual)

	if DisplayServer.get_name() == "headless":
		return

	var col := get_effect_color()
	match proj_type:
		"fireball":
			# Calcifer-style warm amber/tangerine gouache flame puff + trailing fire ribbon
			_add_gouache_puff(0.34, Color(1.0, 0.96, 0.76), Color(1.0, 0.54, 0.14), Color(0.64, 0.20, 0.14), Color(1.0, 0.86, 0.44), 0.18, 2.8, 1.55)
			_add_brush_ribbon(0.36, 1.25, Color(1.0, 0.94, 0.72), Color(0.98, 0.48, 0.14), Color(0.86, 0.26, 0.16), 4.2, 0.22)
			if is_mythic:
				_add_rune_halo(0.68, Color(1.0, 0.88, 0.42), Color(0.42, 0.82, 0.96, 0.35), 2.4)
			_add_light(col, 2.4, 9.0)
		"concussion":
			# Dusk-lavender ink-mist sphere + twilight rune ring
			_add_gouache_puff(0.26, Color(0.92, 0.86, 1.0), Color(0.66, 0.50, 0.90), Color(0.26, 0.18, 0.42), Color(0.84, 0.74, 1.0), 0.16, 2.2, 1.40)
			_add_rune_halo(0.58, Color(0.82, 0.70, 1.0), Color(0.38, 0.28, 0.62, 0.32), 2.2)
			_add_light(col, 1.7, 7.0)
		"sniper":
			# Crisp indigo-teal twilight brush-stroke tracer ribbon
			var s_len := 1.85 if is_mythic else 1.28
			var s_wid := 0.24 if is_mythic else 0.16
			var s_edge := Color(0.46, 0.34, 0.88) if is_mythic else Color(0.22, 0.56, 0.78)
			var s_acc := Color(1.0, 0.84, 0.44) if is_mythic else Color(0.44, 0.34, 0.76)
			_add_brush_ribbon(s_wid, s_len, Color(0.92, 0.98, 1.0), s_edge, s_acc, 5.5, 0.14)
			_add_gouache_puff(0.09 if is_mythic else 0.065, Color(0.96, 0.98, 1.0), s_edge, Color(0.18, 0.18, 0.36), Color(0.84, 0.92, 1.0), 0.06, 2.4, 1.65)
			if is_mythic:
				_add_light(col, 2.0, 7.5)
		"arcane":
			# Ancient Laputa-style emerald-cyan spirit orb + rune tail
			var a_rad := 0.24 if is_mythic else 0.18
			var a_mid := Color(0.30, 0.88, 0.80) if not is_mythic else Color(0.38, 0.94, 0.86)
			_add_gouache_puff(a_rad, Color(0.90, 1.0, 0.95), a_mid, Color(0.14, 0.38, 0.44), Color(0.76, 1.0, 0.92), 0.12, 2.1, 1.55)
			_add_brush_ribbon(0.22 if is_mythic else 0.16, 0.95 if is_mythic else 0.68, Color(0.90, 1.0, 0.94), a_mid, Color(0.94, 0.86, 0.44), 3.6, 0.22)
			var halo_col := Color(1.0, 0.88, 0.44) if is_mythic else Color(0.48, 0.96, 0.82)
			_add_rune_halo(0.64 if is_mythic else 0.48, halo_col, Color(0.22, 0.76, 0.68, 0.28), 2.2)
			if is_mythic:
				_add_light(col, 2.1, 7.5)
		"blast_arrow":
			# Meadow-emerald & sun-gold feathered wind-stream arrow wake
			_add_brush_ribbon(0.22, 1.10, Color(0.96, 0.98, 0.82), Color(0.30, 0.84, 0.54), Color(1.0, 0.76, 0.28), 4.6, 0.24)
			_add_gouache_puff(0.12, Color(1.0, 0.95, 0.76), Color(0.96, 0.68, 0.24), Color(0.24, 0.56, 0.34), Color(0.92, 1.0, 0.82), 0.10, 2.4, 1.55)
			_add_light(col, 1.6, 6.0)
		"axe", "throw_axe":
			# Golden-amber gouache crescent slash ribbon attached to spinning axe
			var arc_col := Color(1.0, 0.72, 0.22) if is_mythic else Color(0.98, 0.66, 0.22)
			_add_crescent_slash_ribbon(0.64 if (proj_type == "throw_axe" or is_mythic) else 0.48, arc_col)
			if proj_type == "throw_axe" or is_mythic:
				_add_gouache_puff(0.22 if is_mythic else 0.18, Color(1.0, 0.96, 0.78), arc_col, Color(0.58, 0.28, 0.16), Color(1.0, 0.88, 0.48), 0.12, 2.2, 1.35)
				_add_light(col, 1.9 if is_mythic else 1.3, 6.8 if is_mythic else 5.2)
			var axe_path := "res://assets/models/custom/weapon_mythic_axe.glb" if is_mythic else "res://assets/models/custom/weapon_axe.glb"
			if ResourceLoader.exists(axe_path):
				var ps: PackedScene = load(axe_path)
				if ps != null:
					var m := ps.instantiate() as Node3D
					m.scale = Vector3.ONE * (0.94 if (proj_type == "throw_axe" or is_mythic) else 0.65)
					m.position = Vector3(0.0, -0.3, 0.0)
					_visual.add_child(m)
					return
			_add_gouache_puff(0.22, Color(1.0, 0.95, 0.76), arc_col, Color(0.58, 0.28, 0.16), Color(1.0, 0.88, 0.48), 0.12, 2.0, 1.4)
		_:
			# Hunter primary arrow: feathered jade-and-gold wind-stream arrow wake
			var ar_len := 1.25 if is_mythic else 0.86
			var ar_wid := 0.20 if is_mythic else 0.14
			_add_brush_ribbon(ar_wid, ar_len, Color(0.96, 0.98, 0.84), Color(0.30, 0.84, 0.56), Color(0.98, 0.82, 0.34), 4.4, 0.24)
			if is_mythic:
				_add_gouache_puff(0.11, Color(1.0, 0.96, 0.78), Color(0.98, 0.82, 0.32), Color(0.24, 0.58, 0.42), Color(1.0, 0.94, 0.66), 0.08, 2.4, 1.6)
				_add_light(col, 1.7, 6.2)

	if velocity.length_squared() > 0.01:
		look_at(global_position + velocity.normalized(), Vector3.UP)


func _add_gouache_puff(radius: float, hi: Color, mid: Color, sh: Color, rim: Color, disp: float, spd: float, boost: float) -> void:
	var sm := SphereMesh.new()
	sm.radius = radius
	sm.height = radius * 2.0
	sm.radial_segments = 14
	sm.rings = 10
	var shd := _get_puff_shader()
	if shd != null:
		var mat := ShaderMaterial.new()
		mat.shader = shd
		mat.set_shader_parameter("color_highlight", Color(hi.r, hi.g, hi.b, 1.0))
		mat.set_shader_parameter("color_mid", Color(mid.r, mid.g, mid.b, 0.94))
		mat.set_shader_parameter("color_shadow", Color(sh.r, sh.g, sh.b, 0.94))
		mat.set_shader_parameter("rim_color", Color(rim.r, rim.g, rim.b, 1.0))
		mat.set_shader_parameter("puff_displacement", disp)
		mat.set_shader_parameter("scroll_speed", spd)
		mat.set_shader_parameter("emission_boost", boost)
		mat.set_shader_parameter("edge_softness", 0.08)
		mat.set_shader_parameter("seed_offset", randf() * 12.0)
		sm.material = mat
	else:
		var fallback_mat := StandardMaterial3D.new()
		fallback_mat.albedo_color = mid
		fallback_mat.emission_enabled = true
		fallback_mat.emission = mid
		fallback_mat.emission_energy_multiplier = 1.4
		fallback_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = fallback_mat
	var mi := MeshInstance3D.new()
	mi.mesh = sm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_visual.add_child(mi)


func _add_brush_ribbon(width: float, length: float, core: Color, edge: Color, accent: Color, spd: float, petal: float) -> void:
	var shd := _get_ribbon_shader()
	if shd == null:
		return
	var mat := ShaderMaterial.new()
	mat.shader = shd
	mat.set_shader_parameter("color_core", Color(core.r, core.g, core.b, 1.0))
	mat.set_shader_parameter("color_edge", Color(edge.r, edge.g, edge.b, 0.92))
	mat.set_shader_parameter("color_accent", Color(accent.r, accent.g, accent.b, 1.0))
	mat.set_shader_parameter("scroll_speed", spd)
	mat.set_shader_parameter("petal_cutout", petal)
	mat.set_shader_parameter("is_mythic", 1.0 if is_mythic else 0.0)
	mat.set_shader_parameter("emission_boost", 1.75 if is_mythic else 1.45)

	# Crossed twin ribbons along local +Z so projectile wake reads richly from any camera angle
	for rot_z in [0.0, 90.0]:
		var pm := PlaneMesh.new()
		pm.size = Vector2(length, width)
		pm.subdivide_width = 6
		pm.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = pm
		mi.position = Vector3(0.0, 0.0, length * 0.38)
		mi.rotation_degrees = Vector3(0.0, 90.0, rot_z)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_visual.add_child(mi)


func _add_rune_halo(size_r: float, rune_col: Color, wash_col: Color, spin_spd: float) -> void:
	var shd := _get_rune_shader()
	if shd == null:
		return
	var qm := PlaneMesh.new()
	qm.size = Vector2(size_r * 2.0, size_r * 2.0)
	var mat := ShaderMaterial.new()
	mat.shader = shd
	mat.set_shader_parameter("mode", 0)
	mat.set_shader_parameter("rune_color", Color(rune_col.r, rune_col.g, rune_col.b, 0.95))
	mat.set_shader_parameter("wash_color", wash_col)
	mat.set_shader_parameter("accent_color", Color(1.0, 0.97, 0.85, 1.0))
	mat.set_shader_parameter("spin_speed", spin_spd)
	mat.set_shader_parameter("petal_count", 6.0)
	mat.set_shader_parameter("inner_wash", 0.22)
	mat.set_shader_parameter("emission_boost", 1.65)
	qm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = qm
	mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_visual.add_child(mi)
	_spin_accents.append(mi)


func _add_crescent_slash_ribbon(radius: float, col: Color) -> void:
	var shd := _get_ribbon_shader()
	if shd == null:
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var segs := 14
	var half_w := radius * 0.28
	for i in range(segs):
		var t0 := float(i) / float(segs)
		var t1 := float(i + 1) / float(segs)
		var a0 := lerpf(-PI * 0.65, PI * 0.65, t0)
		var a1 := lerpf(-PI * 0.65, PI * 0.65, t1)
		var r_in := radius - half_w
		var r_out := radius + half_w
		var p00 := Vector3(0.0, sin(a0) * r_in, cos(a0) * r_in)
		var p01 := Vector3(0.0, sin(a0) * r_out, cos(a0) * r_out)
		var p10 := Vector3(0.0, sin(a1) * r_in, cos(a1) * r_in)
		var p11 := Vector3(0.0, sin(a1) * r_out, cos(a1) * r_out)
		st.set_uv(Vector2(t0, 0.0)); st.add_vertex(p00)
		st.set_uv(Vector2(t0, 1.0)); st.add_vertex(p01)
		st.set_uv(Vector2(t1, 1.0)); st.add_vertex(p11)
		st.set_uv(Vector2(t0, 0.0)); st.add_vertex(p00)
		st.set_uv(Vector2(t1, 1.0)); st.add_vertex(p11)
		st.set_uv(Vector2(t1, 0.0)); st.add_vertex(p10)
	st.generate_normals()
	var mesh := st.commit()
	var mat := ShaderMaterial.new()
	mat.shader = shd
	mat.set_shader_parameter("color_core", Color(1.0, 0.96, 0.80, 1.0))
	mat.set_shader_parameter("color_edge", Color(col.r, col.g, col.b, 0.90))
	mat.set_shader_parameter("color_accent", Color(0.98, 0.48, 0.28, 1.0))
	mat.set_shader_parameter("scroll_speed", 4.5)
	mat.set_shader_parameter("petal_cutout", 0.35)
	mat.set_shader_parameter("is_mythic", 1.0 if is_mythic else 0.0)
	mat.set_shader_parameter("emission_boost", 1.75 if is_mythic else 1.45)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_visual.add_child(mi)


func _add_light(col: Color, energy: float, rng: float) -> void:
	var light := OmniLight3D.new()
	light.light_color = col
	light.light_energy = energy
	light.omni_range = rng
	_visual.add_child(light)


func get_forgiveness_radius() -> float:
	if owner_is_bot:
		return 0.0
	match proj_type:
		"axe", "throw_axe", "fireball", "concussion":
			return 0.30
		"arcane", "blast_arrow":
			return 0.25
		"arrow":
			return 0.21
		"sniper":
			return 0.12
		_:
			return 0.22


func evaluate_direct_headshot(target: Node, hit_pos: Vector3) -> bool:
	if _hit_via_forgiveness:
		return false
	if target is TacticalProp:
		var tp := target as TacticalProp
		if tp.prop_kind == "training_dummy":
			return hit_pos.y >= tp.global_position.y + HEADSHOT_Y_OFFSET and hit_pos.y <= tp.global_position.y + HEADSHOT_MAX_Y_OFFSET
		return false
	if not (target is Combatant):
		return false
	var c := target as Combatant
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	var rel_y: float = hit_pos.y - c.global_position.y
	var low_p: bool = c.has_method("is_low_profile") and bool(c.call("is_low_profile"))
	var min_hs_y: float = HEADSHOT_Y_OFFSET_CROUCH if low_p else HEADSHOT_Y_OFFSET
	var max_hs_y: float = HEADSHOT_MAX_Y_OFFSET_CROUCH if low_p else HEADSHOT_MAX_Y_OFFSET
	if rel_y < min_hs_y or rel_y > max_hs_y:
		return false
	var hdist: float = Vector2(hit_pos.x - c.global_position.x, hit_pos.z - c.global_position.z).length()
	return hdist <= HEADSHOT_MAX_HORIZ_RADIUS


func get_attacker_headshot_mult() -> float:
	if world_ref != null and "combatants" in world_ref:
		var atk: Variant = world_ref.combatants.get(owner_id)
		if atk is Combatant and is_instance_valid(atk) and atk.has_method("get_headshot_mult"):
			return float(atk.call("get_headshot_mult"))
	return HEADSHOT_DAMAGE_MULT


func get_effective_spawn_y() -> float:
	if _spawn_y_initialized:
		return spawn_y
	if is_inside_tree():
		return global_position.y
	return position.y


func evaluate_high_ground(target: Node) -> bool:
	if not (target is Combatant):
		return false
	var c := target as Combatant
	if c.entity_id == owner_id or c.team_id == owner_team:
		return false
	if not _spawn_y_initialized and not is_inside_tree() and position == Vector3.ZERO:
		return false
	return Combatant.has_high_ground_advantage(get_effective_spawn_y(), c.global_position.y)


func compute_direct_hit_damage(target: Node, hit_pos: Vector3) -> Dictionary:
	var allow_hs := (splash_radius <= 0.0 or proj_type == "throw_axe")
	var hs := is_headshot or (allow_hs and evaluate_direct_headshot(target, hit_pos))
	var hs_mult := get_attacker_headshot_mult() if hs else 1.0
	var hg := evaluate_high_ground(target)
	var hg_mult := Combatant.HIGH_GROUND_DAMAGE_MULT if hg else 1.0
	is_high_ground = hg
	if target is Combatant and world_ref != null and "combatants" in world_ref:
		var atk_raw: Variant = world_ref.combatants.get(owner_id)
		if atk_raw is Combatant and is_instance_valid(atk_raw):
			var atk_c := atk_raw as Combatant
			atk_c._hg_eval_victim_id = (target as Combatant).entity_id
			atk_c._hg_eval_was_hg = hg
			atk_c._hg_eval_pframe = Engine.get_process_frames()
			atk_c._hg_eval_phframe = Engine.get_physics_frames()
			atk_c._hg_eval_hit_pos = hit_pos
	var dmg_out := damage * hs_mult * hg_mult
	var crit_out := is_crit or hs or is_power_shot
	return {
		"damage": dmg_out,
		"is_headshot": hs,
		"is_crit": crit_out,
		"headshot_mult": hs_mult,
		"is_high_ground": hg,
		"high_ground_mult": hg_mult,
	}


func has_splash_los(space: PhysicsDirectSpaceState3D, impact_pos: Vector3, target: Combatant, base_excludes: Array[RID] = []) -> bool:
	if space == null or not is_instance_valid(target):
		return false
	var dir: Vector3 = velocity.normalized() if velocity.length_squared() >= 0.001 else Vector3.UP
	var origin_a: Vector3 = impact_pos - dir * 0.28 + Vector3(0.0, 0.14, 0.0)
	var origin_b: Vector3 = impact_pos - dir * 0.08 + Vector3(0.0, 0.14, 0.0)
	return _has_line_of_sight_to_target(space, origin_a, target, base_excludes) and _has_line_of_sight_to_target(space, origin_b, target, base_excludes)


func _has_line_of_sight_to_target(space: PhysicsDirectSpaceState3D, from_pos: Vector3, target: Combatant, base_excludes: Array[RID]) -> bool:
	if space == null or not is_instance_valid(target):
		return false
	if target.life_state == Combatant.LifeState.CHICKEN:
		return _has_los_to_point(space, from_pos, target, target.global_position + Vector3(0.0, 0.55, 0.0), base_excludes)
	var low_p: bool = target.has_method("is_low_profile") and bool(target.call("is_low_profile"))
	var primary_y: float = 0.58 if low_p else 1.0
	var fallback_y: float = 0.88 if low_p else 1.35
	if _has_los_to_point(space, from_pos, target, target.global_position + Vector3(0.0, primary_y, 0.0), base_excludes):
		return true
	return _has_los_to_point(space, from_pos, target, target.global_position + Vector3(0.0, fallback_y, 0.0), base_excludes)


func _has_los_to_point(space: PhysicsDirectSpaceState3D, from_pos: Vector3, target: Combatant, target_center: Vector3, base_excludes: Array[RID]) -> bool:
	if from_pos.distance_squared_to(target_center) < 0.0004:
		return true
	var los_q := PhysicsRayQueryParameters3D.create(from_pos, target_center, 1)
	los_q.collide_with_areas = false
	los_q.collide_with_bodies = true
	var los_excludes: Array[RID] = base_excludes.duplicate()
	for _los_try in range(4):
		los_q.exclude = los_excludes
		var los_res := space.intersect_ray(los_q)
		if los_res.is_empty():
			return true
		var los_col: Node = los_res.get("collider")
		if los_col == target:
			return true
		var los_eid: Variant = los_col.get("entity_id") if los_col != null else null
		var is_self: bool = (los_eid is int and int(los_eid) == owner_id)
		var is_mate: bool = (los_col != null and los_col.has_method("get_team_id") and int(los_col.call("get_team_id")) == owner_team)
		if is_self or is_mate:
			var col_rid: RID = los_res.get("rid", RID())
			if col_rid.is_valid() and not los_excludes.has(col_rid):
				los_excludes.append(col_rid)
				continue
			return true
		# Blocked by solid cover/wall/terrain!
		return false
	return false


static func _closest_point_segment_to_vertical_capsule(a: Vector3, b: Vector3, cap_x: float, cap_z: float, cap_y0: float, cap_y1: float) -> Dictionary:
	var ab_xz: Vector2 = Vector2(b.x - a.x, b.z - a.z)
	var len_sq_xz: float = ab_xz.length_squared()
	var t_xz: float = 0.0
	if len_sq_xz > 1e-6:
		t_xz = clampf(Vector2(cap_x - a.x, cap_z - a.z).dot(ab_xz) / len_sq_xz, 0.0, 1.0)
	var candidates: Array[float] = [0.0, t_xz, 1.0]
	var d_seg: Vector3 = b - a
	var d_len_sq: float = d_seg.length_squared()
	if d_len_sq > 1e-6:
		candidates.append(clampf((Vector3(cap_x, cap_y0, cap_z) - a).dot(d_seg) / d_len_sq, 0.0, 1.0))
		candidates.append(clampf((Vector3(cap_x, cap_y1, cap_z) - a).dot(d_seg) / d_len_sq, 0.0, 1.0))
	if absf(d_seg.y) > 1e-6:
		candidates.append(clampf((cap_y0 - a.y) / d_seg.y, 0.0, 1.0))
		candidates.append(clampf((cap_y1 - a.y) / d_seg.y, 0.0, 1.0))
	var best_d: float = 1e9
	var best_p: Vector3 = b
	var best_t: float = 1.0
	for t: float in candidates:
		var p: Vector3 = a.lerp(b, t)
		var cy: float = clampf(p.y, cap_y0, cap_y1)
		var d: float = p.distance_to(Vector3(cap_x, cy, cap_z))
		if d < best_d:
			best_d = d
			best_p = p
			best_t = t
	return {"dist": best_d, "hit_pos": best_p, "t": best_t}


func _physics_process(delta: float) -> void:
	if _has_hit:
		return
	_life += delta
	if _life >= max_life:
		queue_free()
		return

	if proj_type == "axe" or proj_type == "throw_axe":
		_visual.rotate_x(delta * 18.0)
	for acc in _spin_accents:
		if is_instance_valid(acc):
			acc.rotate_z(delta * 4.5)

	var prev_pos := global_position
	velocity.y -= gravity_accel * delta
	var next_pos := prev_pos + velocity * delta

	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state if (is_inside_tree() and get_world_3d() != null) else null
	var excludes: Array[RID] = []
	var res: Dictionary = {}
	if space != null:
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(prev_pos, next_pos)
		q.collide_with_areas = false
		q.collide_with_bodies = true
		for _ray_try in range(4):
			q.exclude = excludes
			res = space.intersect_ray(q)
			if res.is_empty():
				break
			var ray_col: Node = res.get("collider")
			var ray_eid: Variant = ray_col.get("entity_id") if ray_col != null else null
			var is_self: bool = (ray_eid is int and int(ray_eid) == owner_id)
			var is_mate: bool = (ray_col != null and ray_col.has_method("get_team_id") and int(ray_col.call("get_team_id")) == owner_team)
			if is_self or is_mate:
				var col_rid: RID = res.get("rid", RID())
				if col_rid.is_valid() and not excludes.has(col_rid):
					excludes.append(col_rid)
					res = {}
					continue
				res = {}
			break

	var seg_end: Vector3 = next_pos
	var wall_hit: bool = false
	var wall_pos: Vector3 = Vector3.ZERO
	var direct_ray_target: Node = null
	var direct_ray_pos: Vector3 = Vector3.ZERO
	if not res.is_empty():
		var collider: Node = res.get("collider")
		# Volatile Arcane Mana Barrel hit -> instant detonation!
		if collider is ManaBarrel:
			(collider as ManaBarrel).detonate(owner_id, owner_team)
			_trigger_impact(res["position"] as Vector3, null)
			return
		# Round 54 Tactical Props (Frost/Ember Explosive Barrels & Cozy Training Dummies!)
		if collider is TacticalProp:
			_trigger_impact(res["position"] as Vector3, collider)
			return
		# Round 55 Shootable Airship Parachute Crates (direct collider hit pops ParachuteCanopy!)
		if collider != null:
			var crate_hit: Node = null
			if collider.has_meta("airship_crate_ref"):
				crate_hit = collider.get_meta("airship_crate_ref") as Node
			elif collider.get_parent() != null and collider.get_parent().has_meta("airship_parachute_crate"):
				crate_hit = collider.get_parent()
			if is_instance_valid(crate_hit):
				_trigger_impact(res["position"] as Vector3, crate_hit)
				return
		# Round 59 Scurrying Soot-Sprite Gold Carrier (direct collider hit!)
		if collider != null:
			var goblin_hit: Node = null
			if collider.has_meta("soot_gold_goblin"):
				goblin_hit = collider
			elif collider.get_parent() != null and collider.get_parent().has_meta("soot_gold_goblin"):
				goblin_hit = collider.get_parent()
			if is_instance_valid(goblin_hit):
				_trigger_impact(res["position"] as Vector3, goblin_hit)
				return
		if collider is Combatant or collider is WorldBoss:
			direct_ray_target = collider
			direct_ray_pos = res["position"] as Vector3
			seg_end = direct_ray_pos
		else:
			wall_hit = true
			wall_pos = res["position"] as Vector3
			seg_end = wall_pos

	# Round 59 Scurrying Soot-Sprite Gold Carrier (generous 1.25m capsule check!)
	if world_ref != null and "soot_goblin_active" in world_ref and bool(world_ref.get("soot_goblin_active")):
		var gob_v: Variant = world_ref.get("soot_goblin_node")
		if gob_v is Node3D and is_instance_valid(gob_v):
			var gob_nd := gob_v as Node3D
			var gg: Vector3 = gob_nd.global_position
			var g_info: Dictionary = _closest_point_segment_to_vertical_capsule(prev_pos, seg_end, gg.x, gg.z, gg.y + 0.12, gg.y + 1.48)
			if float(g_info["dist"]) <= 1.25:
				_trigger_impact(g_info["hit_pos"] as Vector3, gob_nd)
				return

	# Round 55 Shootable Airship Parachute Crates (generous sky-shot canopy/crate check!)
	if world_ref != null and "airship_crates" in world_ref:
		var crates_arr: Variant = world_ref.get("airship_crates")
		if crates_arr is Array:
			for cr_raw in crates_arr:
				if not (cr_raw is Node3D) or not is_instance_valid(cr_raw):
					continue
				var cr := cr_raw as Node3D
				if bool(cr.get_meta("is_landed", false)) or bool(cr.get_meta("is_opened", false)) or bool(cr.get_meta("parachute_popped", false)):
					continue
				var cg := cr.global_position
				var c_info := _closest_point_segment_to_vertical_capsule(prev_pos, seg_end, cg.x, cg.z, cg.y + 0.10, cg.y + 4.60)
				if float(c_info["dist"]) <= 2.35:
					_trigger_impact(c_info["hit_pos"] as Vector3, cr)
					return

	var forg_rad: float = get_forgiveness_radius()
	if forg_rad > 0.0 and world_ref != null and "combatants" in world_ref:
		var best_t: float = 0.999 if is_instance_valid(direct_ray_target) else 2.0
		var best_pos: Vector3 = seg_end
		var best_enemy: Combatant = null
		for c_raw in world_ref.combatants.values():
			var c: Combatant = c_raw as Combatant
			if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			if c == direct_ray_target or c.entity_id == owner_id or c.team_id == owner_team:
				continue
			var y0: float = 0.30
			var y1: float = 1.75
			var cap_r: float = 0.50
			var low_p_tgt: bool = false
			if c.life_state == Combatant.LifeState.CHICKEN:
				y0 = 0.20
				y1 = 0.95
				cap_r = 0.45
			elif c.life_state == Combatant.LifeState.MOUNTED:
				y0 = 0.35
				y1 = 2.15
				cap_r = 0.62
			elif c.has_method("is_low_profile") and bool(c.call("is_low_profile")):
				low_p_tgt = true
				y0 = 0.16
				y1 = minf(float(c.call("get_active_capsule_height")), 1.02)
				cap_r = 0.42
			var gp: Vector3 = c.global_position
			var info: Dictionary = _closest_point_segment_to_vertical_capsule(prev_pos, seg_end, gp.x, gp.z, gp.y + y0, gp.y + y1)
			var eff_rad: float = minf(cap_r + forg_rad, CHICKEN_FORGIVENESS_MAX_TOTAL_RADIUS) if c.life_state == Combatant.LifeState.CHICKEN else (minf(cap_r + forg_rad * 0.45, 0.52) if low_p_tgt else (cap_r + forg_rad))
			if float(info["dist"]) <= eff_rad and float(info["t"]) < best_t:
				var cand_pos: Vector3 = info["hit_pos"] as Vector3
				# Round 81: Never curve forgiveness shots downward over a 1.06m 2F counter onto a crouched player!
				if low_p_tgt and cand_pos.y > gp.y + 1.12:
					continue
				var los_ok: bool = (space == null) or (_has_line_of_sight_to_target(space, prev_pos, c, excludes) and _has_line_of_sight_to_target(space, cand_pos, c, excludes))
				if los_ok:
					best_t = float(info["t"])
					best_pos = cand_pos
					best_enemy = c
		if is_instance_valid(best_enemy):
			_hit_via_forgiveness = true
			_trigger_impact(best_pos, best_enemy)
			return

	if is_instance_valid(direct_ray_target):
		_hit_via_forgiveness = false
		_trigger_impact(direct_ray_pos, direct_ray_target)
		return

	if wall_hit:
		AudioManager.play_sfx_3d("crouch_cover_ricochet", wall_pos, -8.0)
		_trigger_impact(wall_pos, null)
		return

	var th := TerrainMath.get_height(next_pos.x, next_pos.z)
	if next_pos.y <= th:
		_trigger_impact(Vector3(next_pos.x, th, next_pos.z), null)
		return

	global_position = next_pos
	_spawn_trail_step(delta, prev_pos)
	if velocity.length_squared() > 0.1 and proj_type != "axe" and proj_type != "throw_axe":
		look_at(global_position + velocity.normalized(), Vector3.UP)


func _spawn_trail_step(delta: float, spawn_pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var parent_node := get_parent()
	if parent_node == null:
		return
	var interval := 0.022 if is_mythic else (0.024 if (proj_type == "fireball" or proj_type == "concussion") else 0.032)
	_trail_accum += delta
	if _trail_accum < interval:
		return
	_trail_accum = 0.0

	var col := get_effect_color()
	var rad := 0.22 if proj_type == "fireball" else (0.17 if (proj_type == "concussion" or proj_type == "throw_axe" or proj_type == "blast_arrow") else 0.11)
	if is_mythic:
		rad *= 1.35

	var sm := SphereMesh.new()
	sm.radius = rad
	sm.height = rad * 2.0
	sm.radial_segments = 10
	sm.rings = 6

	var mat: ShaderMaterial = null
	var shd := _get_puff_shader()
	if shd != null:
		mat = ShaderMaterial.new()
		mat.shader = shd
		var hi_col := col.lightened(0.55)
		var sh_col := col.darkened(0.42)
		if proj_type == "fireball":
			# Watercolor heat-smoke puff behind Calcifer fireball
			hi_col = Color(0.98, 0.88, 0.70)
			sh_col = Color(0.42, 0.28, 0.32)
			col = Color(0.84, 0.56, 0.44)
		elif proj_type == "concussion":
			hi_col = Color(0.90, 0.84, 0.98)
			sh_col = Color(0.24, 0.18, 0.38)
		elif proj_type == "sniper":
			hi_col = Color(0.90, 0.96, 1.0)
			sh_col = Color(0.18, 0.22, 0.44)
		mat.set_shader_parameter("color_highlight", Color(hi_col.r, hi_col.g, hi_col.b, 1.0))
		mat.set_shader_parameter("color_mid", Color(col.r, col.g, col.b, 0.72))
		mat.set_shader_parameter("color_shadow", Color(sh_col.r, sh_col.g, sh_col.b, 0.72))
		mat.set_shader_parameter("rim_color", Color(hi_col.r, hi_col.g, hi_col.b, 1.0))
		mat.set_shader_parameter("puff_displacement", 0.18)
		mat.set_shader_parameter("scroll_speed", 1.6)
		mat.set_shader_parameter("dissolve", 0.12)
		mat.set_shader_parameter("alpha_fade", 0.78)
		mat.set_shader_parameter("emission_boost", 1.25)
		mat.set_shader_parameter("seed_offset", randf() * 14.0)
		sm.material = mat
	else:
		var fallback_trail := StandardMaterial3D.new()
		fallback_trail.albedo_color = Color(col.r, col.g, col.b, 0.72)
		fallback_trail.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		fallback_trail.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = fallback_trail

	var mi := MeshInstance3D.new()
	mi.mesh = sm
	mi.position = spawn_pos + Vector3(randf_range(-0.08, 0.08), randf_range(-0.06, 0.08), randf_range(-0.08, 0.08))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent_node.add_child(mi)

	var is_smoke := (proj_type == "fireball" or proj_type == "concussion" or proj_type == "blast_arrow")
	var target_scale := Vector3.ONE * (1.85 if is_smoke else 0.35)
	var dur := 0.32 if is_smoke else 0.24
	var tw := mi.create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", target_scale, dur).set_ease(Tween.EASE_OUT)
	tw.tween_property(mi, "position:y", mi.position.y + (0.42 if is_smoke else 0.16), dur)
	if mat != null:
		tw.tween_property(mat, "shader_parameter/dissolve", 0.92, dur)
		tw.tween_property(mat, "shader_parameter/alpha_fade", 0.0, dur)
	tw.chain().tween_callback(mi.queue_free)


func get_elemental_prime_type() -> String:
	match proj_type:
		"fireball":
			return "ember"
		"blast_arrow", "concussion":
			return "gale"
		"sniper":
			return "starlight"
		"arcane":
			if owner_id == WorldBoss.FROST_WYRM_ENTITY_ID:
				return "frost"
	if is_headshot:
		return "starlight"
	return ""


func _get_damage_source_label(atk_c: Combatant) -> String:
	if owner_id < 0:
		return "World Boss"
	var base_src: String = "Attack"
	match proj_type:
		"fireball":
			base_src = "Fireball"
		"throw_axe":
			base_src = "Throwing Axe"
		"concussion":
			base_src = "Concussion Bomb"
		"blast_arrow":
			base_src = "Blast Arrow"
		_:
			if is_instance_valid(atk_c):
				var cdef: Dictionary = atk_c.get_weapon_def()
				base_src = String(cdef.get("mythic_weapon_name", cdef.get("weapon_name", "Attack"))) if is_mythic else String(cdef.get("weapon_name", "Attack"))
			else:
				match proj_type:
					"axe":
						base_src = "Runic Battleaxe"
					"arcane":
						base_src = "Crystal Staff"
					"sniper":
						base_src = "Twilight Carbine"
					"arrow":
						base_src = "Elven Longbow"
	if is_headshot:
		return "%s (Headshot)" % base_src
	return base_src


func _trigger_impact(pos: Vector3, direct_target: Node) -> void:
	if _has_hit:
		return
	_has_hit = true
	if is_inside_tree():
		global_position = pos
	else:
		position = pos
	if direct_target is Combatant and evaluate_high_ground(direct_target):
		is_high_ground = true
	var atk_owner: Combatant = null
	if world_ref != null and "combatants" in world_ref:
		var atk_sp_raw: Variant = world_ref.combatants.get(owner_id)
		if atk_sp_raw is Combatant and is_instance_valid(atk_sp_raw):
			atk_owner = atk_sp_raw as Combatant
			if splash_radius > 0.0:
				atk_owner._pending_splash_spawn_y = get_effective_spawn_y()
				atk_owner._pending_splash_msec = Time.get_ticks_msec()
	if (direct_target is Combatant or direct_target is TacticalProp) and (splash_radius <= 0.0 or proj_type == "throw_axe"):
		if evaluate_direct_headshot(direct_target, pos):
			is_headshot = true
			is_crit = true
	if is_power_shot:
		is_crit = true

	var proj_elem: String = get_elemental_prime_type()
	var is_enemy_combatant: bool = (direct_target is Combatant and (direct_target as Combatant).team_id != owner_team and (direct_target as Combatant).life_state != Combatant.LifeState.ELIMINATED)
	var is_live_boss: bool = (direct_target is WorldBoss and (direct_target as WorldBoss).is_alive and owner_team != WorldBoss.BOSS_TEAM_ID)
	if is_instance_valid(atk_owner) and (is_enemy_combatant or is_live_boss):
		var origin_ref: Vector3 = spawn_pos if spawn_pos != Vector3.ZERO else atk_owner.global_position
		var hit_dist_m: float = origin_ref.distance_to(pos)
		if is_headshot:
			atk_owner.headshots_landed += 1
		atk_owner.longest_hit_m = maxf(atk_owner.longest_hit_m, hit_dist_m)
	if is_instance_valid(atk_owner):
		atk_owner._pending_proj_element = proj_elem
		atk_owner._pending_damage_source = _get_damage_source_label(atk_owner)

	var no_signal_handlers: bool = hit_impact.get_connections().is_empty()
	emit_signal("hit_impact", self, pos, direct_target)

	if is_instance_valid(atk_owner):
		atk_owner._pending_proj_element = ""
		atk_owner._pending_damage_source = ""

	if no_signal_handlers and not proj_elem.is_empty():
		if is_enemy_combatant:
			(direct_target as Combatant).apply_elemental_prime(proj_elem, owner_id, Combatant.ELEMENTAL_PRIME_DEFAULT_DURATION)
		elif splash_radius > 0.0 and world_ref != null and "combatants" in world_ref:
			for c_raw in world_ref.combatants.values():
				if c_raw is Combatant and is_instance_valid(c_raw):
					var c := c_raw as Combatant
					if c.team_id != owner_team and c.life_state != Combatant.LifeState.ELIMINATED:
						if pos.distance_to(c.global_position + Vector3(0.0, 0.9, 0.0)) <= splash_radius:
							c.apply_elemental_prime(proj_elem, owner_id, Combatant.ELEMENTAL_PRIME_DEFAULT_DURATION)

	queue_free()
