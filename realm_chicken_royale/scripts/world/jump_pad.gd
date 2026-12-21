class_name JumpPad
extends Node3D

var pad_id: int = 0
var launch_dir: Vector3 = Vector3.FORWARD
var launch_forward_speed: float = 19.5
var launch_up_speed: float = 21.5

var _ring_node: Node3D
var _cooldowns: Dictionary = {} # entity_id -> time_left


func _ready() -> void:
	_build_visual()


func _build_visual() -> void:
	var path := "res://assets/models/custom/arcane_jump_pad.glb"
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			add_child(inst)

	# Hovering Ghibli sky-wind rune halo + updraft brush-ribbon collar
	_ring_node = MeshInstance3D.new()
	_ring_node.name = "JumpPadHalo"
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var pm := PlaneMesh.new()
		pm.size = Vector2(2.75, 2.75)
		var rmat := ShaderMaterial.new()
		rmat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		rmat.set_shader_parameter("mode", 0)
		rmat.set_shader_parameter("rune_color", Color(0.34, 0.88, 0.98, 0.92))
		rmat.set_shader_parameter("wash_color", Color(0.45, 0.84, 0.96, 0.36))
		rmat.set_shader_parameter("accent_color", Color(0.98, 0.96, 0.84, 1.0))
		rmat.set_shader_parameter("petal_count", 6.0)
		rmat.set_shader_parameter("spin_speed", 1.15)
		rmat.set_shader_parameter("emission_boost", 1.50)
		_ring_node.mesh = pm
		_ring_node.material_override = rmat

		if ResourceLoader.exists("res://shaders/ghibli_vfx_ribbon.gdshader"):
			var updraft := MeshInstance3D.new()
			updraft.name = "JumpPadWindRibbon"
			var cyl := CylinderMesh.new()
			cyl.top_radius = 1.24
			cyl.bottom_radius = 1.04
			cyl.height = 1.15
			cyl.radial_segments = 24
			cyl.cap_top = false
			cyl.cap_bottom = false
			var wmat := ShaderMaterial.new()
			wmat.shader = load("res://shaders/ghibli_vfx_ribbon.gdshader") as Shader
			wmat.set_shader_parameter("color_core", Color(0.92, 0.98, 1.0, 1.0))
			wmat.set_shader_parameter("color_edge", Color(0.32, 0.86, 0.98, 0.72))
			wmat.set_shader_parameter("color_accent", Color(0.60, 0.96, 0.84, 1.0))
			wmat.set_shader_parameter("scroll_speed", 2.6)
			wmat.set_shader_parameter("brush_freq", 6.0)
			wmat.set_shader_parameter("petal_cutout", 0.35)
			wmat.set_shader_parameter("emission_boost", 1.45)
			updraft.mesh = cyl
			updraft.material_override = wmat
			updraft.position = Vector3(0.0, 0.25, 0.0)
			updraft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_ring_node.add_child(updraft)
	else:
		var tm := TorusMesh.new()
		tm.inner_radius = 1.12
		tm.outer_radius = 1.28
		tm.rings = 24
		tm.ring_segments = 8
		var rmat := StandardMaterial3D.new()
		rmat.albedo_color = Color(0.24, 0.92, 1.0, 0.72)
		rmat.emission_enabled = true
		rmat.emission = Color(0.22, 0.90, 1.0)
		rmat.emission_energy_multiplier = 2.8
		rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = rmat
		_ring_node.mesh = tm
	_ring_node.position = Vector3(0.0, 0.65, 0.0)
	_ring_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ring_node)

	var light := OmniLight3D.new()
	light.position = Vector3(0.0, 1.15, 0.0)
	light.light_color = Color(0.24, 0.90, 1.0)
	light.light_energy = 2.2 if GameConfig.time_of_day == "twilight" else 1.35
	light.omni_range = 8.5
	add_child(light)

	var hum_st := AudioManager.get_stream("ambient_arcane_hum")
	if hum_st != null:
		var hum := AudioStreamPlayer3D.new()
		hum.name = "ArcaneHumAudio"
		hum.bus = AudioManager.BUS_AMBIENT
		hum.stream = hum_st
		hum.max_distance = 22.0
		hum.unit_size = 4.2
		hum.volume_db = -14.0
		hum.position = Vector3(0.0, 0.8, 0.0)
		add_child(hum)
		if DisplayServer.get_name() != "headless":
			hum.play()


func _process(delta: float) -> void:
	if _ring_node != null:
		_ring_node.rotate_y(delta * 1.8)
		_ring_node.position.y = 0.68 + sin(Time.get_ticks_msec() * 0.005) * 0.14
	for eid in _cooldowns.keys():
		_cooldowns[eid] = float(_cooldowns[eid]) - delta
		if float(_cooldowns[eid]) <= 0.0:
			_cooldowns.erase(eid)


func can_launch(entity_id: int) -> bool:
	return not _cooldowns.has(entity_id)


func trigger_launch(c: Combatant) -> Vector3:
	_cooldowns[c.entity_id] = 1.1
	var dir_xz := Vector3(launch_dir.x, 0.0, launch_dir.z)
	if dir_xz.length_squared() < 0.01:
		dir_xz = Vector3(sin(c._visual_yaw), 0.0, cos(c._visual_yaw))
	dir_xz = dir_xz.normalized()
	var vel := dir_xz * launch_forward_speed + Vector3(0.0, launch_up_speed, 0.0)
	c.velocity = vel
	return vel
