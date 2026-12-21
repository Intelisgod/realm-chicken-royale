extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R131StudioStage"
	root.add_child(stage)

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.24, 0.54, 0.86)
	smat.sky_horizon_color = Color(0.76, 0.88, 0.96)
	smat.ground_bottom_color = Color(0.28, 0.44, 0.24)
	smat.ground_horizon_color = Color(0.62, 0.78, 0.64)
	sky.sky_material = smat
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.90
	env.glow_enabled = true
	env.glow_intensity = 0.30
	var we := WorldEnvironment.new()
	we.environment = env
	stage.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.65
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-34.0, 34.0, 0.0)
	stage.add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.48
	fill.light_color = Color(0.78, 0.88, 1.0)
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-18.0, -145.0, 0.0)
	stage.add_child(fill)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(280.0, 280.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.32, 0.52, 0.27)
	fmat.roughness = 0.92
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)
	return stage


func _save_vp(path: String) -> void:
	for _i in range(6):
		await process_frame
	var img := root.get_viewport().get_texture().get_image()
	if img != null:
		img.save_png(path)
		print("SAVED: ", path, " (", img.get_width(), "x", img.get_height(), ")")


func _place_glb(stage: Node3D, path: String, pos: Vector3, rot_y: float, sc: float = 1.0) -> Node3D:
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("Failed to load " + path)
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees.y = rot_y
	inst.scale = Vector3.ONE * sc
	stage.add_child(inst)
	return inst


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	# Shot 1: Zero-Tex Rigged chicken_royal.glb (front center!) + 4 Optimized Heavy Enterable Buildings
	var st1 := _make_studio_stage()
	_place_glb(st1, "res://assets/models/custom/chicken_royal.glb", Vector3(0.0, 0.0, 12.0), 18.0, 3.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_sunstone_clocktower.glb", Vector3(-18.0, 0.0, -8.0),  18.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_koriko_seaside_inn.glb",  Vector3( -6.0, 0.0, -9.0),   8.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_grand_tavern_2f.glb",               Vector3(  7.0, 0.0, -9.0),  -8.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_windmill_house.glb",      Vector3( 19.0, 0.0, -8.0), -18.0, 1.0)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 6.2, 23.5), Vector3(0.0, 3.2, -2.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r131_01_chicken_royal_zero_tex_and_7_enterables_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: World Boss Telegraph Countdown Fill Disc + Shared Material-Overlay Hit-Flash in Studio Daylight!
	var st2 := _make_studio_stage()
	var wb_script := load("res://scripts/entities/world_boss.gd")
	var boss_left: Node3D = wb_script.new()
	boss_left.set("boss_variant", "magma_colossus")
	boss_left.set("boss_name", "Calcifer Magma Colossus")
	boss_left.position = Vector3(-9.5, 0.0, 0.0)
	st2.add_child(boss_left)
	boss_left.set("_slam_telegraph_max", 0.88)
	boss_left.set("_slam_telegraph_timer", 0.34) # ~61% countdown fill disc expanded!
	boss_left.call("trigger_boss_hit_flash", 5.0)

	var boss_right: Node3D = wb_script.new()
	boss_right.set("boss_variant", "frost_wyrm")
	boss_right.set("boss_name", "Frostpeak Glacier Wyrm")
	boss_right.position = Vector3(9.5, 0.0, 0.0)
	st2.add_child(boss_right)
	boss_right.set("_slam_telegraph_max", 1.15)
	boss_right.set("_slam_telegraph_timer", 0.28) # ~76% countdown fill disc expanded!

	var cam2 := Camera3D.new()
	cam2.fov = 44.0
	st2.add_child(cam2)
	cam2.look_at_from_position(Vector3(0.0, 14.5, 29.0), Vector3(0.0, 2.2, 0.0), Vector3.UP)
	cam2.current = true
	await _save_vp(OUT_DIR + "/r131_02_world_boss_countdown_fill_and_hit_flash_1080p.png")
	st2.queue_free()
	await process_frame
	quit(0)
