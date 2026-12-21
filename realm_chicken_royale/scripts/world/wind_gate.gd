class_name WindGate
extends Node3D

signal boost_triggered(gate: WindGate, combatant: Node)

var gate_index: int = 0
var _cooldowns: Dictionary = {} # entity_id -> float seconds remaining
var _pulse_time: float = 0.0
var _light: OmniLight3D = null
var _swirl_ring: MeshInstance3D = null


func _ready() -> void:
	_build_visual()


func _build_visual() -> void:
	var path := "res://assets/models/custom/wind_boost_arch.glb"
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			add_child(inst)

	# Side pillar colliders + mossy stone foundation plinths so Wind Gates stay solidly grounded on hills
	var plinth_mat := StandardMaterial3D.new()
	plinth_mat.albedo_color = Color(0.48, 0.52, 0.44)
	plinth_mat.roughness = 0.84
	for sx in [-2.25, 2.25]:
		var pm := CylinderMesh.new()
		pm.top_radius = 0.68
		pm.bottom_radius = 0.78
		pm.height = 1.25
		pm.radial_segments = 8
		pm.material = plinth_mat
		var pmi := MeshInstance3D.new()
		pmi.mesh = pm
		pmi.position = Vector3(sx, -0.56, 0.0)
		add_child(pmi)
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(1.05, 3.4, 1.05)
		cs.shape = box
		cs.position = Vector3(sx, 1.7, 0.0)
		sb.add_child(cs)
		add_child(sb)

	# Spinning emerald-clover Ghibli wind mandala inside arch passage
	_swirl_ring = MeshInstance3D.new()
	_swirl_ring.name = "WindGateSwirlRing"
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var pm := PlaneMesh.new()
		pm.size = Vector2(2.65, 2.65)
		var smat := ShaderMaterial.new()
		smat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		smat.set_shader_parameter("mode", 0)
		smat.set_shader_parameter("rune_color", Color(0.32, 0.92, 0.64, 0.90))
		smat.set_shader_parameter("wash_color", Color(0.42, 0.90, 0.72, 0.28))
		smat.set_shader_parameter("accent_color", Color(0.98, 0.96, 0.84, 1.0))
		smat.set_shader_parameter("petal_count", 6.0)
		smat.set_shader_parameter("spin_speed", 1.35)
		smat.set_shader_parameter("emission_boost", 1.45)
		_swirl_ring.mesh = pm
		_swirl_ring.material_override = smat
	else:
		var tm := TorusMesh.new()
		tm.inner_radius = 1.08
		tm.outer_radius = 1.18
		var tmat := StandardMaterial3D.new()
		tmat.albedo_color = Color(0.24, 1.0, 0.68, 0.65)
		tmat.emission_enabled = true
		tmat.emission = Color(0.20, 0.98, 0.62)
		tmat.emission_energy_multiplier = 3.2
		tmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		tmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = tmat
		_swirl_ring.mesh = tm
	_swirl_ring.position = Vector3(0.0, 2.55, 0.0)
	_swirl_ring.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	_swirl_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_swirl_ring)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 2.6, 0.0)
	_light.light_color = Color(0.24, 1.0, 0.65)
	_light.light_energy = 2.4
	_light.omni_range = 12.0
	add_child(_light)

	# Soft rising emerald wind motes
	if DisplayServer.get_name() != "headless":
		var motes := GPUParticles3D.new()
		motes.position = Vector3(0.0, 1.6, 0.0)
		motes.amount = 18
		motes.lifetime = 1.6
		motes.preprocess = 0.6
		var pmat := ParticleProcessMaterial.new()
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pmat.emission_box_extents = Vector3(1.5, 1.2, 0.45)
		pmat.direction = Vector3(0.0, 0.35, 1.0)
		pmat.spread = 35.0
		pmat.gravity = Vector3(0.0, 0.4, 0.0)
		pmat.initial_velocity_min = 1.2
		pmat.initial_velocity_max = 2.6
		pmat.scale_min = 0.45
		pmat.scale_max = 0.95
		motes.process_material = pmat
		var sm := SphereMesh.new()
		sm.radius = 0.08
		sm.height = 0.16
		sm.radial_segments = 10
		sm.rings = 6
		if ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
			var emat := ShaderMaterial.new()
			emat.shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
			emat.set_shader_parameter("color_highlight", Color(0.94, 1.0, 0.88, 1.0))
			emat.set_shader_parameter("color_mid", Color(0.34, 0.92, 0.66, 0.88))
			emat.set_shader_parameter("color_shadow", Color(0.18, 0.56, 0.44, 0.88))
			emat.set_shader_parameter("rim_color", Color(0.96, 0.98, 0.80, 1.0))
			emat.set_shader_parameter("puff_displacement", 0.14)
			emat.set_shader_parameter("emission_boost", 1.45)
			emat.set_shader_parameter("dissolve", 0.12)
			sm.material = emat
		else:
			var emat := StandardMaterial3D.new()
			emat.albedo_color = Color(0.32, 1.0, 0.72)
			emat.emission_enabled = true
			emat.emission = Color(0.24, 1.0, 0.64)
			emat.emission_energy_multiplier = 3.6
			emat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			sm.material = emat
		motes.draw_pass_1 = sm
		motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(motes)


func _process(delta: float) -> void:
	_pulse_time += delta
	if _swirl_ring != null:
		_swirl_ring.rotate_y(delta * 2.2)
		var pulse := 1.0 + 0.06 * sin(_pulse_time * 3.8 + float(gate_index))
		_swirl_ring.scale = Vector3(pulse, 1.0, pulse)
	if _light != null:
		_light.light_energy = 2.1 + 0.55 * sin(_pulse_time * 3.2)
	if not _cooldowns.is_empty():
		var expired: Array = []
		for k in _cooldowns.keys():
			_cooldowns[k] = float(_cooldowns[k]) - delta
			if float(_cooldowns[k]) <= 0.0:
				expired.append(k)
		for k in expired:
			_cooldowns.erase(k)


func try_trigger_for(combatant: Node) -> bool:
	if combatant == null or not is_instance_valid(combatant):
		return false
	var eid := int(combatant.get("entity_id"))
	if float(_cooldowns.get(eid, 0.0)) > 0.0:
		return false
	var cpos: Vector3 = (combatant as Node3D).global_position
	var flat_dist := Vector2(cpos.x - global_position.x, cpos.z - global_position.z).length()
	if flat_dist > 2.55 or absf(cpos.y - global_position.y) > 3.2:
		return false
	_cooldowns[eid] = 7.5
	AudioManager.play_sfx_3d("wind_boost", global_position + Vector3(0.0, 2.0, 0.0), -2.5)
	boost_triggered.emit(self, combatant)
	return true
