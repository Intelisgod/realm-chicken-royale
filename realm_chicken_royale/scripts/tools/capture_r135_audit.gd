extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R135StudioStage"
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
	env.ambient_light_energy = 0.92
	env.glow_enabled = true
	env.glow_intensity = 0.28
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
	fill.light_energy = 0.50
	fill.light_color = Color(0.78, 0.88, 1.0)
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-18.0, -145.0, 0.0)
	stage.add_child(fill)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(360.0, 360.0)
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

	# Shot 1: 8 Iconic Sanctuary, Forge, Bridge & Guardian GLBs Planar Polish
	var st1 := _make_studio_stage()
	# Back row (forges, pavilion & aerial glider ring)
	_place_glb(st1, "res://assets/models/custom/ghibli_volcanic_caldera_forge.glb",      Vector3(-19.0, 0.0, -11.5),  18.0, 0.92)
	_place_glb(st1, "res://assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb",  Vector3( -6.5, 0.0, -12.0),  10.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/ghibli_sky_glider_ring.glb",             Vector3(  6.5, 6.8, -11.0), -12.0, 0.85)
	_place_glb(st1, "res://assets/models/custom/fantasy_wooden_bridge.glb",              Vector3( 19.5, 0.6, -11.5), -24.0, 0.72)
	# Front row (statue, dragon guardian, royal forge anvil & caldera lantern shrine)
	_place_glb(st1, "res://assets/models/custom/mythic_statue_hero.glb",                 Vector3(-14.5, 0.0,   3.0),  16.0, 1.05)
	_place_glb(st1, "res://assets/models/custom/forge_anvil_altar.glb",                  Vector3( -4.5, 0.0,   4.0),   6.0, 1.35)
	_place_glb(st1, "res://assets/models/custom/stone_dragon_guardian.glb",              Vector3(  5.5, 0.0,   3.5), -14.0, 1.05)
	_place_glb(st1, "res://assets/models/custom/ghibli_caldera_lantern_shrine.glb",      Vector3( 16.5, 0.0,   2.5), -22.0, 0.95)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.5, 9.5, 30.5), Vector3(0.5, 4.0, -4.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r135_01_8_sanctuaries_forges_and_bridges_planar_polish_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live GameWorld Cold Parallel MeadowFlora + Trees/Bushes/Rocks Ground-Level Visual Parity Audit
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
		if gc.has_method("clear_runtime_terrain_cache"):
			gc.call("clear_runtime_terrain_cache")
		if gc.has_method("clear_runtime_flora_cache"):
			gc.call("clear_runtime_flora_cache")
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("time_of_day", "morning")
		gc.set("world_seed", 424242)
		gc.set("ui_language", "en")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var t0 := Time.get_ticks_msec()
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _k in range(10):
		await process_frame
	var cold_total_ms := Time.get_ticks_msec() - t0
	var wb: Node = gw.get("world_builder") as Node
	if wb != null:
		print("R135_COLD_TOTAL_MS=", cold_total_ms, " GRASS=", wb.get("grass_count"), " FLOWERS=", wb.get("flower_count"), " STAGES=", JSON.stringify(wb.get("last_build_stage_ms")))
		var cam2 := Camera3D.new()
		cam2.fov = 56.0
		cam2.far = 1200.0
		gw.add_child(cam2)
		# Low scenic meadow hill viewpoint showing lush grass clumps, wildflowers, clean cobblestone road edge & trees!
		cam2.look_at_from_position(Vector3(38.0, 14.5, 68.0), Vector3(8.0, 6.2, 6.0), Vector3.UP)
		cam2.current = true
		await _save_vp(OUT_DIR + "/r135_02_parallel_meadow_flora_and_biomes_1080p.png")

	gw.queue_free()
	await process_frame
	await process_frame

	# Warm Flora + Terrain Cache Check (same seed 424242)
	var t1 := Time.get_ticks_msec()
	var gw2 := gw_ps.instantiate()
	root.add_child(gw2)
	for _k2 in range(4):
		await process_frame
	var warm_total_ms := Time.get_ticks_msec() - t1
	var wb2: Node = gw2.get("world_builder") as Node
	if wb2 != null:
		print("R135_WARM_TOTAL_MS=", warm_total_ms, " GRASS=", wb2.get("grass_count"), " FLOWERS=", wb2.get("flower_count"), " STAGES=", JSON.stringify(wb2.get("last_build_stage_ms")))
	gw2.queue_free()
	await process_frame
	quit(0)
