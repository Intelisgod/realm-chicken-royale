class_name TacticalProp
extends StaticBody3D

signal detonated(prop: TacticalProp, prop_kind: String, attacker_id: int, attacker_team: int, blast_pos: Vector3)
signal dummy_hit(prop: TacticalProp, attacker: Node, dmg: float, is_headshot: bool, is_melee: bool, hit_pos: Vector3)

const BARREL_MAX_HP: float = 75.0
const BARREL_BLAST_RADIUS: float = 6.5
const BARREL_CHAIN_RADIUS: float = 6.8
const FROST_BARREL_DMG: float = 110.0
const FROST_BARREL_SLOW_DUR: float = 2.5
const EMBER_BARREL_DMG: float = 140.0
const EMBER_BARREL_BURN_DUR: float = 3.0
const BARREL_RESPAWN_TIME: float = 45.0

const DUMMY_HEADSHOT_Y_OFFSET: float = 1.44
const DUMMY_COLLIDER_HEIGHT: float = 1.85
const DUMMY_COLLIDER_RADIUS: float = 0.42
const BARREL_COLLIDER_RADIUS: float = 0.46
const BARREL_COLLIDER_HEIGHT: float = 1.25

var prop_id: int = 0
var prop_kind: String = "frost_barrel" # "frost_barrel", "ember_barrel", "training_dummy"
var max_hp: float = BARREL_MAX_HP
var hp: float = BARREL_MAX_HP
var is_exploded: bool = false
var range_label: String = ""
var world_ref: Node = null

var _visual_root: Node3D = null
var _col: CollisionShape3D = null
var _light: OmniLight3D = null
var _label: Label3D = null
var _respawn_timer: float = 0.0
var _pulse_time: float = 0.0
var _wobble_pitch: float = 0.0
var _wobble_roll: float = 0.0
var _wobble_vp: float = 0.0
var _wobble_vr: float = 0.0
var _hit_flash_timer: float = 0.0


func _ready() -> void:
	if prop_kind == "training_dummy":
		max_hp = 999999.0
		hp = max_hp
	else:
		max_hp = BARREL_MAX_HP
		hp = max_hp
	_build_visual()
	_build_collider()


func _get_glb_path() -> String:
	match prop_kind:
		"frost_barrel":
			return "res://assets/models/custom/ghibli_frost_crystal_barrel.glb"
		"ember_barrel":
			return "res://assets/models/custom/ghibli_ember_magma_barrel.glb"
		"training_dummy":
			return "res://assets/models/custom/ghibli_training_dummy_knight.glb"
		_:
			return "res://assets/models/custom/ghibli_frost_crystal_barrel.glb"


func _build_visual() -> void:
	_visual_root = Node3D.new()
	_visual_root.name = "TacticalPropVisual"
	add_child(_visual_root)

	var path := _get_glb_path()
	var loaded := false
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			if inst != null:
				_visual_root.add_child(inst)
				loaded = true

	if not loaded:
		_build_fallback_mesh()

	if prop_kind == "frost_barrel" or prop_kind == "ember_barrel":
		_light = OmniLight3D.new()
		_light.position = Vector3(0.0, 1.18, 0.0)
		_light.light_color = Color(0.38, 0.94, 1.0) if prop_kind == "frost_barrel" else Color(1.0, 0.50, 0.14)
		_light.light_energy = 1.65
		_light.omni_range = 7.2
		_visual_root.add_child(_light)
	elif prop_kind == "training_dummy":
		_label = Label3D.new()
		_refresh_dummy_label()
		_label.position = Vector3(0.0, 2.28, 0.0)
		_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_label.font_size = 38
		_label.pixel_size = 0.0080
		_label.outline_size = 10
		_label.modulate = Color(1.0, 0.94, 0.62)
		_label.outline_modulate = Color(0.10, 0.08, 0.06)
		add_child(_label)
		if GameConfig.has_signal("gameplay_settings_changed"):
			var cb := Callable(self, "_refresh_dummy_label")
			if not GameConfig.is_connected("gameplay_settings_changed", cb):
				GameConfig.connect("gameplay_settings_changed", cb)


func _refresh_dummy_label() -> void:
	if is_instance_valid(_label):
		_label.text = (GameConfig.tr_keyed("🎯 Training Dummy (%s)", "🎯 หุ่นซ้อมยิง (%s)") % range_label) if not range_label.is_empty() else GameConfig.tr_keyed("🎯 Training Dummy", "🎯 หุ่นซ้อมยิง")


func _build_fallback_mesh() -> void:
	if prop_kind == "training_dummy":
		var wood_mat := StandardMaterial3D.new()
		wood_mat.albedo_color = Color(0.62, 0.44, 0.26)
		wood_mat.roughness = 0.84
		var head_mat := StandardMaterial3D.new()
		head_mat.albedo_color = Color(0.95, 0.88, 0.72)
		head_mat.roughness = 0.72

		var body_m := CylinderMesh.new()
		body_m.top_radius = 0.34
		body_m.bottom_radius = 0.30
		body_m.height = 1.38
		body_m.material = wood_mat
		var body_mi := MeshInstance3D.new()
		body_mi.mesh = body_m
		body_mi.position = Vector3(0.0, 0.69, 0.0)
		_visual_root.add_child(body_mi)

		var head_m := SphereMesh.new()
		head_m.radius = 0.24
		head_m.height = 0.46
		head_m.material = head_mat
		var head_mi := MeshInstance3D.new()
		head_mi.mesh = head_m
		head_mi.position = Vector3(0.0, 1.62, 0.0)
		_visual_root.add_child(head_mi)
	else:
		var mat := StandardMaterial3D.new()
		if prop_kind == "frost_barrel":
			mat.albedo_color = Color(0.32, 0.76, 0.96)
			mat.emission_enabled = true
			mat.emission = Color(0.24, 0.82, 1.0)
			mat.emission_energy_multiplier = 0.85
		else:
			mat.albedo_color = Color(0.82, 0.28, 0.14)
			mat.emission_enabled = true
			mat.emission = Color(1.0, 0.44, 0.10)
			mat.emission_energy_multiplier = 0.95
		mat.roughness = 0.55
		var cyl_m := CylinderMesh.new()
		cyl_m.top_radius = BARREL_COLLIDER_RADIUS * 0.92
		cyl_m.bottom_radius = BARREL_COLLIDER_RADIUS
		cyl_m.height = BARREL_COLLIDER_HEIGHT
		cyl_m.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = cyl_m
		mi.position = Vector3(0.0, BARREL_COLLIDER_HEIGHT * 0.5, 0.0)
		_visual_root.add_child(mi)


func _build_collider() -> void:
	_col = CollisionShape3D.new()
	_col.name = "TacticalPropCollider"
	if prop_kind == "training_dummy":
		var cap := CapsuleShape3D.new()
		cap.radius = DUMMY_COLLIDER_RADIUS
		cap.height = DUMMY_COLLIDER_HEIGHT
		_col.shape = cap
		_col.position = Vector3(0.0, DUMMY_COLLIDER_HEIGHT * 0.5, 0.0)
	else:
		var cyl := CylinderShape3D.new()
		cyl.radius = BARREL_COLLIDER_RADIUS
		cyl.height = BARREL_COLLIDER_HEIGHT
		_col.shape = cyl
		_col.position = Vector3(0.0, BARREL_COLLIDER_HEIGHT * 0.5, 0.0)
	add_child(_col)


func _process(delta: float) -> void:
	var dt := minf(delta, 0.05)
	if prop_kind == "training_dummy":
		if absf(_wobble_pitch) > 0.0005 or absf(_wobble_roll) > 0.0005 or absf(_wobble_vp) > 0.001 or absf(_wobble_vr) > 0.001:
			const K_SPRING: float = 82.0
			const C_DAMP: float = 7.4
			var ap := -K_SPRING * _wobble_pitch - C_DAMP * _wobble_vp
			var ar := -K_SPRING * _wobble_roll - C_DAMP * _wobble_vr
			_wobble_vp += ap * dt
			_wobble_vr += ar * dt
			_wobble_pitch = clampf(_wobble_pitch + _wobble_vp * dt, -0.58, 0.58)
			_wobble_roll = clampf(_wobble_roll + _wobble_vr * dt, -0.58, 0.58)
			if is_instance_valid(_visual_root):
				_visual_root.rotation = Vector3(_wobble_pitch, 0.0, _wobble_roll)
		elif is_instance_valid(_visual_root) and _visual_root.rotation != Vector3.ZERO:
			_visual_root.rotation = Vector3.ZERO
		if is_instance_valid(_visual_root) and _visual_root.scale != Vector3.ONE:
			_visual_root.scale = _visual_root.scale.lerp(Vector3.ONE, minf(1.0, dt * 14.0))
		return

	if is_exploded:
		var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
		if is_host:
			_respawn_timer -= delta
			if _respawn_timer <= 0.0:
				reset_prop()
		return

	_pulse_time += delta * 3.2
	var p := 0.5 + 0.5 * sin(_pulse_time + float(prop_id))
	if _hit_flash_timer > 0.0:
		_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
	if is_instance_valid(_light):
		var flash_boost := 2.4 if _hit_flash_timer > 0.0 else 0.0
		_light.light_energy = 1.35 + 0.70 * p + flash_boost
	if is_instance_valid(_visual_root):
		var sc := 1.0 + 0.016 * p + (0.04 if _hit_flash_timer > 0.0 else 0.0)
		_visual_root.scale = Vector3(sc, 1.0 + 0.020 * p, sc)
		if _hit_flash_timer > 0.0:
			_visual_root.rotation = Vector3(sin(_pulse_time * 18.0) * 0.07, 0.0, cos(_pulse_time * 16.0) * 0.07)
		elif _visual_root.rotation != Vector3.ZERO:
			_visual_root.rotation = Vector3.ZERO


func is_headshot_hit(hit_pos: Vector3) -> bool:
	if prop_kind != "training_dummy":
		return false
	return hit_pos.y >= global_position.y + DUMMY_HEADSHOT_Y_OFFSET


func take_prop_damage(amount: float, attacker: Node, hit_pos: Vector3, is_headshot: bool = false, is_melee: bool = false) -> void:
	if amount <= 0.0:
		return
	var attacker_id: int = 0
	var attacker_team: int = 0
	if is_instance_valid(attacker):
		if "entity_id" in attacker:
			attacker_id = int(attacker.get("entity_id"))
		if "team_id" in attacker:
			attacker_team = int(attacker.get("team_id"))
	var eff_pos := hit_pos if hit_pos != Vector3.ZERO else (global_position + Vector3(0.0, 1.05, 0.0))

	if prop_kind == "training_dummy":
		var eff_hs := is_headshot or ((not is_melee) and is_headshot_hit(eff_pos))
		_play_dummy_hit_fx(eff_pos, attacker, eff_hs, is_melee)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_dummy_hit_fx.rpc(eff_pos, eff_hs, is_melee)
		if is_instance_valid(world_ref):
			if world_ref.has_method("show_training_dummy_number_all"):
				world_ref.call("show_training_dummy_number_all", eff_pos, int(round(amount)), eff_hs, is_melee)
			elif world_ref.has_method("show_damage_number_all"):
				var dcol := Color(1.0, 0.88, 0.24) if eff_hs else (Color(1.0, 0.68, 0.24) if is_melee else Color(1.0, 0.96, 0.82))
				world_ref.call("show_damage_number_all", eff_pos, int(round(amount)), dcol, eff_hs)
			if world_ref.has_method("on_training_dummy_damaged"):
				world_ref.call("on_training_dummy_damaged", attacker, amount, eff_hs, is_melee)
		dummy_hit.emit(self, attacker, amount, eff_hs, is_melee, eff_pos)
		return

	if is_exploded:
		return

	hp = maxf(0.0, hp - amount)
	_hit_flash_timer = 0.22
	var bcol := Color(0.42, 0.94, 1.0) if prop_kind == "frost_barrel" else Color(1.0, 0.56, 0.18)
	if is_instance_valid(world_ref) and world_ref.has_method("show_damage_number_all"):
		world_ref.call("show_damage_number_all", eff_pos, int(round(amount)), bcol, false)

	if hp <= 0.0:
		_detonate_authority(attacker_id, attacker_team)


func _play_dummy_hit_fx(hit_pos: Vector3, attacker: Node, is_headshot: bool, is_melee: bool) -> void:
	var push_dir := Vector3(0.0, 0.0, -1.0)
	if is_instance_valid(attacker) and attacker is Node3D:
		var flat := global_position - (attacker as Node3D).global_position
		flat.y = 0.0
		if flat.length_squared() > 0.001:
			push_dir = flat.normalized()
	var local_push := global_transform.basis.inverse() * push_dir
	var impulse := 5.6 if (is_headshot or is_melee) else 3.8
	_wobble_vp += local_push.z * impulse
	_wobble_vr -= local_push.x * impulse
	if is_instance_valid(_visual_root):
		_visual_root.scale = Vector3(1.12, 0.88, 1.12) if is_headshot else Vector3(1.07, 0.93, 1.07)

	AudioManager.play_sfx_3d("dummy_wood_thwack", hit_pos, -1.5)
	if is_headshot:
		AudioManager.play_sfx_3d("crit_hit", hit_pos, -3.5)
	if is_instance_valid(world_ref) and world_ref.has_method("spawn_vfx_burst"):
		var vcol := Color(1.0, 0.86, 0.22) if is_headshot else (Color(1.0, 0.66, 0.26) if is_melee else Color(0.94, 0.84, 0.56))
		world_ref.call("spawn_vfx_burst", hit_pos, vcol, 1.35 if is_headshot else 0.90)


func detonate(attacker_id: int = 0, attacker_team: int = 0) -> void:
	if prop_kind == "training_dummy" or is_exploded:
		return
	_detonate_authority(attacker_id, attacker_team)


func _detonate_authority(attacker_id: int, attacker_team: int) -> void:
	if is_exploded or prop_kind == "training_dummy":
		return
	is_exploded = true
	hp = 0.0
	_respawn_timer = BARREL_RESPAWN_TIME
	var bpos := global_position + Vector3(0.0, 0.72, 0.0)
	_apply_detonation_local(bpos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_detonate.rpc(bpos)
	detonated.emit(self, prop_kind, attacker_id, attacker_team, bpos)
	if detonated.get_connections().is_empty() and is_instance_valid(world_ref) and world_ref.has_method("on_tactical_barrel_detonated"):
		world_ref.call("on_tactical_barrel_detonated", self, prop_kind, attacker_id, attacker_team, bpos)


func _apply_detonation_local(blast_pos: Vector3) -> void:
	is_exploded = true
	hp = 0.0
	_respawn_timer = BARREL_RESPAWN_TIME
	if is_instance_valid(_visual_root):
		_visual_root.visible = false
	if is_instance_valid(_col):
		_col.set_deferred("disabled", true)

	var is_frost := (prop_kind == "frost_barrel")
	var sfx_nm := "frost_barrel_shatter" if is_frost else "ember_barrel_blast"
	AudioManager.play_sfx_3d(sfx_nm, blast_pos, -0.5)

	if is_instance_valid(world_ref):
		if is_frost:
			if world_ref.has_method("spawn_aoe_ring"):
				world_ref.call("spawn_aoe_ring", blast_pos + Vector3(0.0, 0.12, 0.0), Color(0.42, 0.94, 1.0), BARREL_BLAST_RADIUS)
				world_ref.call("spawn_aoe_ring", blast_pos + Vector3(0.0, 0.45, 0.0), Color(0.76, 0.96, 1.0), 4.4)
			if world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", blast_pos + Vector3(0.0, 0.55, 0.0), Color(0.46, 0.95, 1.0), 2.55)
			if world_ref.has_method("_vfx_spawn_petal_motes"):
				world_ref.call("_vfx_spawn_petal_motes", blast_pos + Vector3(0.0, 0.55, 0.0), Color(0.64, 0.96, 1.0), 18, 4.2, 3.2, 1.05)
		else:
			if world_ref.has_method("spawn_aoe_ring"):
				world_ref.call("spawn_aoe_ring", blast_pos + Vector3(0.0, 0.12, 0.0), Color(1.0, 0.48, 0.12), BARREL_BLAST_RADIUS)
				world_ref.call("spawn_aoe_ring", blast_pos + Vector3(0.0, 0.45, 0.0), Color(1.0, 0.82, 0.28), 4.6)
			if world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", blast_pos + Vector3(0.0, 0.55, 0.0), Color(1.0, 0.54, 0.14), 2.75)
			if world_ref.has_method("_vfx_spawn_petal_motes"):
				world_ref.call("_vfx_spawn_petal_motes", blast_pos + Vector3(0.0, 0.55, 0.0), Color(1.0, 0.72, 0.22), 20, 4.4, 3.8, 1.15)


func reset_prop() -> void:
	if prop_kind == "training_dummy":
		return
	_apply_reset_local()
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_reset_prop.rpc()


func _apply_reset_local() -> void:
	is_exploded = false
	hp = max_hp
	_respawn_timer = 0.0
	_hit_flash_timer = 0.0
	if is_instance_valid(_visual_root):
		_visual_root.visible = true
		_visual_root.scale = Vector3.ONE
		_visual_root.rotation = Vector3.ZERO
	if is_instance_valid(_col):
		_col.set_deferred("disabled", false)


@rpc("authority", "call_remote", "reliable")
func _rpc_detonate(blast_pos: Vector3 = Vector3.ZERO) -> void:
	var bpos := blast_pos if blast_pos != Vector3.ZERO else (global_position + Vector3(0.0, 0.72, 0.0))
	_apply_detonation_local(bpos)


@rpc("authority", "call_remote", "reliable")
func _rpc_reset_prop() -> void:
	_apply_reset_local()


@rpc("authority", "call_remote", "unreliable")
func _rpc_dummy_hit_fx(hit_pos: Vector3, is_headshot: bool, is_melee: bool) -> void:
	_play_dummy_hit_fx(hit_pos, null, is_headshot, is_melee)
