class_name ArcaneShrine
extends Node3D

const RECHARGE_TIME := 45.0

var shrine_id: int = 0
var shrine_name: String = "Arcane Shrine"
var is_ready: bool = true
var recharge_timer: float = 0.0

var _halo_mesh: MeshInstance3D
var _light: OmniLight3D
var _particles: GPUParticles3D
var _hum_audio: AudioStreamPlayer3D
var _base_y: float = 0.0


func _ready() -> void:
	_build_visual()


func _build_visual() -> void:
	var path := "res://assets/models/custom/arcane_shrine.glb"
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			add_child(inst)

	# Painterly Ghibli turquoise-sky floral blessing circle
	_halo_mesh = MeshInstance3D.new()
	_halo_mesh.name = "ShrineFloorHalo"
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var pm := PlaneMesh.new()
		pm.size = Vector2(4.7, 4.7)
		var rmat := ShaderMaterial.new()
		rmat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		rmat.set_shader_parameter("mode", 0)
		rmat.set_shader_parameter("rune_color", Color(0.28, 0.92, 0.84, 0.92))
		rmat.set_shader_parameter("wash_color", Color(0.38, 0.86, 0.92, 0.34))
		rmat.set_shader_parameter("accent_color", Color(0.98, 0.96, 0.84, 1.0))
		rmat.set_shader_parameter("petal_count", 8.0)
		rmat.set_shader_parameter("spin_speed", 0.55)
		rmat.set_shader_parameter("inner_wash", 0.38)
		rmat.set_shader_parameter("emission_boost", 1.45)
		_halo_mesh.mesh = pm
		_halo_mesh.material_override = rmat
	else:
		var tm := TorusMesh.new()
		tm.inner_radius = 1.95
		tm.outer_radius = 2.18
		tm.rings = 28
		tm.ring_segments = 8
		var rmat := StandardMaterial3D.new()
		rmat.albedo_color = Color(0.18, 0.96, 0.86, 0.72)
		rmat.emission_enabled = true
		rmat.emission = Color(0.16, 0.95, 0.86)
		rmat.emission_energy_multiplier = 2.8
		rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = rmat
		_halo_mesh.mesh = tm
	_halo_mesh.position = Vector3(0.0, 0.14, 0.0)
	_halo_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_halo_mesh)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 2.05, 0.0)
	_light.light_color = Color(0.18, 0.96, 0.88)
	_light.light_energy = 2.6 if GameConfig.time_of_day == "twilight" else 1.65
	_light.omni_range = 10.5
	add_child(_light)

	# Soft rising blessing motes
	_particles = GPUParticles3D.new()
	_particles.name = "ShrineMotes"
	_particles.position = Vector3(0.0, 1.35, 0.0)
	_particles.amount = 18
	_particles.lifetime = 2.4
	_particles.preprocess = 1.0
	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pmat.emission_sphere_radius = 1.1
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 22.0
	pmat.gravity = Vector3(0.0, 0.25, 0.0)
	pmat.initial_velocity_min = 0.45
	pmat.initial_velocity_max = 0.95
	pmat.scale_min = 0.45
	pmat.scale_max = 1.05
	_particles.process_material = pmat

	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		var sph := SphereMesh.new()
		sph.radius = 0.085
		sph.height = 0.17
		sph.radial_segments = 10
		sph.rings = 6
		var smat := ShaderMaterial.new()
		smat.shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
		smat.set_shader_parameter("color_highlight", Color(0.96, 1.0, 0.92, 1.0))
		smat.set_shader_parameter("color_mid", Color(0.32, 0.94, 0.86, 0.88))
		smat.set_shader_parameter("color_shadow", Color(0.18, 0.56, 0.62, 0.88))
		smat.set_shader_parameter("rim_color", Color(0.98, 0.98, 0.84, 1.0))
		smat.set_shader_parameter("puff_displacement", 0.14)
		smat.set_shader_parameter("emission_boost", 1.45)
		smat.set_shader_parameter("dissolve", 0.12)
		sph.material = smat
		_particles.draw_pass_1 = sph
	else:
		var grad := Gradient.new()
		grad.offsets = PackedFloat32Array([0.0, 0.45, 1.0])
		grad.colors = PackedColorArray([Color(1, 1, 1, 1), Color(0.25, 1.0, 0.90, 0.55), Color(0.25, 1.0, 0.90, 0.0)])
		var rtex := GradientTexture2D.new()
		rtex.width = 24
		rtex.height = 24
		rtex.fill = GradientTexture2D.FILL_RADIAL
		rtex.fill_from = Vector2(0.5, 0.5)
		rtex.fill_to = Vector2(0.5, 0.0)
		rtex.gradient = grad
		var qm := QuadMesh.new()
		qm.size = Vector2(0.16, 0.16)
		var mmat := StandardMaterial3D.new()
		mmat.albedo_color = Color(0.32, 1.0, 0.92)
		mmat.albedo_texture = rtex
		mmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		mmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		qm.material = mmat
		_particles.draw_pass_1 = qm
	_particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_particles)

	_base_y = _halo_mesh.position.y

	var hum_st := AudioManager.get_stream("ambient_arcane_hum")
	if hum_st != null:
		_hum_audio = AudioStreamPlayer3D.new()
		_hum_audio.name = "ArcaneHumAudio"
		_hum_audio.bus = AudioManager.BUS_AMBIENT
		_hum_audio.stream = hum_st
		_hum_audio.max_distance = 24.0
		_hum_audio.unit_size = 4.5
		_hum_audio.volume_db = -13.0
		_hum_audio.position = Vector3(0.0, 1.8, 0.0)
		add_child(_hum_audio)
		if DisplayServer.get_name() != "headless":
			_hum_audio.play()


func _process(delta: float) -> void:
	if not is_ready:
		recharge_timer = maxf(0.0, recharge_timer - delta)
		if recharge_timer <= 0.0:
			set_ready_state(true)
	if is_ready and _halo_mesh != null:
		_halo_mesh.rotate_y(delta * 1.1)
		_halo_mesh.position.y = _base_y + sin(Time.get_ticks_msec() * 0.004) * 0.07


func set_ready_state(ready: bool) -> void:
	is_ready = ready
	if ready:
		recharge_timer = 0.0
	else:
		recharge_timer = RECHARGE_TIME
	if _halo_mesh != null:
		_halo_mesh.visible = ready
	if _hum_audio != null and DisplayServer.get_name() != "headless":
		if ready and not _hum_audio.playing:
			_hum_audio.play()
		elif not ready and _hum_audio.playing:
			_hum_audio.stop()
	if _particles != null:
		_particles.emitting = ready
	if _light != null:
		_light.light_energy = (2.6 if GameConfig.time_of_day == "twilight" else 1.65) if ready else 0.15


func activate_shrine() -> void:
	set_ready_state(false)
