class_name TeleporterPad
extends Node3D

signal warped(pad: TeleporterPad, dest_pad: TeleporterPad, combatant: Node)

var pad_index: int = 0
var destination_label: String = "Highland"
var partner_pad: TeleporterPad = null
var _cooldowns: Dictionary = {} # entity_id -> float seconds remaining
var _swirl_ring: MeshInstance3D = null
var _light: OmniLight3D = null
var _waystone_lbl: Label3D = null
var _t: float = 0.0


func _ready() -> void:
	_build_visual()
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_refresh_waystone_label")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)


func _refresh_waystone_label() -> void:
	if is_instance_valid(_waystone_lbl):
		_waystone_lbl.text = GameConfig.tr_keyed("🌀 Waystone ➜ %s", "🌀 แท่นวาร์ป ➜ %s") % destination_label


func _build_visual() -> void:
	var path := "res://assets/models/custom/arcane_waystone_portal.glb"
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			add_child(inst)

	# Deep mossy-slate stone foundation plinth so Waystone stays firmly seated on sloped hills
	var plinth_mat := StandardMaterial3D.new()
	plinth_mat.albedo_color = Color(0.42, 0.45, 0.44)
	plinth_mat.roughness = 0.84
	var pm := CylinderMesh.new()
	pm.top_radius = 2.12
	pm.bottom_radius = 2.34
	pm.height = 1.25
	pm.radial_segments = 10
	pm.material = plinth_mat
	var pmi := MeshInstance3D.new()
	pmi.mesh = pm
	pmi.position = Vector3(0.0, -0.58, 0.0)
	add_child(pmi)

	# Floating Ghibli lavender-sky portal mandala inside the obelisk crown
	_swirl_ring = MeshInstance3D.new()
	_swirl_ring.name = "PortalSwirlRing"
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var pl := PlaneMesh.new()
		pl.size = Vector2(2.65, 2.65)
		var smat := ShaderMaterial.new()
		smat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		smat.set_shader_parameter("mode", 0)
		smat.set_shader_parameter("rune_color", Color(0.68, 0.56, 0.98, 0.94))
		smat.set_shader_parameter("wash_color", Color(0.42, 0.80, 0.96, 0.36))
		smat.set_shader_parameter("accent_color", Color(1.0, 0.94, 0.84, 1.0))
		smat.set_shader_parameter("petal_count", 8.0)
		smat.set_shader_parameter("spin_speed", 1.25)
		smat.set_shader_parameter("emission_boost", 1.65)
		_swirl_ring.mesh = pl
		_swirl_ring.material_override = smat
	else:
		var tm := TorusMesh.new()
		tm.inner_radius = 1.05
		tm.outer_radius = 1.18
		var tmat := StandardMaterial3D.new()
		tmat.albedo_color = Color(0.72, 0.34, 1.0, 0.78)
		tmat.emission_enabled = true
		tmat.emission = Color(0.68, 0.30, 1.0)
		tmat.emission_energy_multiplier = 3.2
		tmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		tmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = tmat
		_swirl_ring.mesh = tm
	_swirl_ring.position = Vector3(0.0, 1.45, 0.0)
	_swirl_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_swirl_ring)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 1.8, 0.0)
	_light.light_color = Color(0.68, 0.34, 1.0)
	_light.light_energy = 2.6
	_light.omni_range = 13.0
	add_child(_light)

	var lbl := Label3D.new()
	lbl.name = "WaystoneLabel"
	lbl.text = GameConfig.tr_keyed("🌀 Waystone ➜ %s", "🌀 แท่นวาร์ป ➜ %s") % destination_label
	lbl.position = Vector3(0.0, 4.45, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 34
	lbl.outline_size = 8
	lbl.modulate = Color(0.84, 0.62, 1.0)
	lbl.outline_modulate = Color(0.06, 0.03, 0.12)
	add_child(lbl)
	_waystone_lbl = lbl

	if DisplayServer.get_name() != "headless":
		var sparks := GPUParticles3D.new()
		sparks.position = Vector3(0.0, 0.45, 0.0)
		sparks.amount = 22
		sparks.lifetime = 1.9
		sparks.preprocess = 0.7
		var pmat := ParticleProcessMaterial.new()
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pmat.emission_ring_axis = Vector3(0.0, 1.0, 0.0)
		pmat.emission_ring_radius = 1.25
		pmat.emission_ring_inner_radius = 0.45
		pmat.emission_ring_height = 0.25
		pmat.direction = Vector3(0.0, 1.0, 0.0)
		pmat.spread = 15.0
		pmat.gravity = Vector3(0.0, 0.55, 0.0)
		pmat.initial_velocity_min = 1.0
		pmat.initial_velocity_max = 2.2
		pmat.scale_min = 0.5
		pmat.scale_max = 1.0
		sparks.process_material = pmat
		var sm := SphereMesh.new()
		sm.radius = 0.085
		sm.height = 0.17
		sm.radial_segments = 10
		sm.rings = 6
		if ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
			var emat := ShaderMaterial.new()
			emat.shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
			emat.set_shader_parameter("color_highlight", Color(0.96, 0.94, 1.0, 1.0))
			emat.set_shader_parameter("color_mid", Color(0.68, 0.52, 0.98, 0.90))
			emat.set_shader_parameter("color_shadow", Color(0.32, 0.46, 0.78, 0.90))
			emat.set_shader_parameter("rim_color", Color(0.56, 0.92, 1.0, 1.0))
			emat.set_shader_parameter("puff_displacement", 0.14)
			emat.set_shader_parameter("emission_boost", 1.55)
			emat.set_shader_parameter("dissolve", 0.12)
			sm.material = emat
		else:
			var emat := StandardMaterial3D.new()
			emat.albedo_color = Color(0.45, 0.94, 1.0)
			emat.emission_enabled = true
			emat.emission = Color(0.68, 0.34, 1.0)
			emat.emission_energy_multiplier = 3.8
			emat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			sm.material = emat
		sparks.draw_pass_1 = sm
		sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(sparks)


func _process(delta: float) -> void:
	_t += delta
	if _swirl_ring != null:
		_swirl_ring.rotate_y(delta * 2.4)
		_swirl_ring.position.y = 1.45 + sin(_t * 2.8 + float(pad_index)) * 0.28
	if _light != null:
		_light.light_energy = 2.2 + 0.65 * sin(_t * 3.5)
	if not _cooldowns.is_empty():
		var expired: Array = []
		for k in _cooldowns.keys():
			_cooldowns[k] = float(_cooldowns[k]) - delta
			if float(_cooldowns[k]) <= 0.0:
				expired.append(k)
		for k in expired:
			_cooldowns.erase(k)


func set_entity_cooldown(eid: int, sec: float) -> void:
	_cooldowns[eid] = sec


func is_ready_for(eid: int) -> bool:
	return float(_cooldowns.get(eid, 0.0)) <= 0.0


func try_teleport_combatant(combatant: Node) -> bool:
	if partner_pad == null or not is_instance_valid(partner_pad) or combatant == null or not is_instance_valid(combatant):
		return false
	var eid := int(combatant.get("entity_id"))
	if float(_cooldowns.get(eid, 0.0)) > 0.0:
		return false
	var cpos: Vector3 = (combatant as Node3D).global_position
	var flat_d := Vector2(cpos.x - global_position.x, cpos.z - global_position.z).length()
	if flat_d > 2.05 or absf(cpos.y - global_position.y) > 2.4:
		return false
	# Set shared 12s cooldown on BOTH pads so hero never immediately warps back!
	set_entity_cooldown(eid, 12.0)
	partner_pad.set_entity_cooldown(eid, 12.0)
	var dest_pos := partner_pad.global_position + Vector3(0.0, 0.65, 2.35)
	dest_pos.y = TerrainMath.get_height(dest_pos.x, dest_pos.z) + 0.55
	(combatant as Node3D).global_position = dest_pos
	AudioManager.play_sfx_3d("portal_warp", dest_pos, -1.5)
	warped.emit(self, partner_pad, combatant)
	return true
