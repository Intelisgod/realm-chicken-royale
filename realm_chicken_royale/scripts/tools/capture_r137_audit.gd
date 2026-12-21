extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R137StudioStage"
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

	# Shot 1: 8 Iconic Altar, Spire, Wind Gate, Mansion, Antique Shop, Onsen, Podium & Observatory GLBs Planar Polish
	var st1 := _make_studio_stage()
	# Back row (mansion, antique shop, observatory, wind crystal spire)
	_place_glb(st1, "res://assets/models/custom/ghibli_marsh_house_mansion.glb",     Vector3(-18.5, 0.0, -12.5),  16.0, 0.90)
	_place_glb(st1, "res://assets/models/custom/ghibli_whisper_antique_shop.glb",    Vector3( -6.0, 0.0, -12.0),  12.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/ghibli_paper_plane_observatory.glb", Vector3(  6.5, 0.0, -12.0), -12.0, 0.92)
	_place_glb(st1, "res://assets/models/custom/wind_crystal_spire.glb",             Vector3( 19.0, 0.0, -12.5), -18.0, 0.90)
	# Front row (boss arcane altar, wind boost arch, onsen hot spring, victory podium 3d)
	_place_glb(st1, "res://assets/models/custom/boss_arcane_altar.glb",              Vector3(-15.5, 0.0,   3.0),  18.0, 0.82)
	_place_glb(st1, "res://assets/models/custom/wind_boost_arch.glb",                Vector3( -4.5, 0.0,   3.0),   8.0, 0.85)
	_place_glb(st1, "res://assets/models/custom/ghibli_onsen_hot_spring.glb",        Vector3(  6.0, 0.0,   3.5), -10.0, 0.85)
	_place_glb(st1, "res://assets/models/custom/victory_podium_3d.glb",              Vector3( 16.5, 0.0,   3.5), -20.0, 1.05)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.5, 10.2, 32.5), Vector3(0.5, 4.4, -4.5), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r137_01_8_landmarks_shrines_onsen_and_observatory_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live Riverbank Dressing (O(1) Height-Grid + Seed-Cached MultiMesh) + Waterwheel Mill + Cached Chests + Ghibli HUD
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
		if gc.has_method("clear_runtime_terrain_cache"):
			gc.call("clear_runtime_terrain_cache")
		if gc.has_method("clear_runtime_flora_cache"):
			gc.call("clear_runtime_flora_cache")
		if gc.has_method("clear_runtime_material_cache"):
			gc.call("clear_runtime_material_cache")
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("bot_count", 0)
		gc.set("time_of_day", "morning")
		gc.set("world_seed", 424242)
		gc.set("ui_language", "en")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var t0 := Time.get_ticks_msec()
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _k in range(8):
		await process_frame
	var cold_ms := Time.get_ticks_msec() - t0
	var wb: Node = gw.get("world_builder") as Node
	if wb != null:
		print("R137_COZY_COLD_MS=", cold_ms, " STAGES=", JSON.stringify(wb.get("last_build_stage_ms")))

	# Frame the lush Central Lagoon & riverbend shoreline showing O(1)-grid reeds, cattails, mossy boulders, pebbles, Waterwheel Mill & Ghibli HUD!
	var tm: Script = load("res://scripts/world/terrain_math.gd") as Script
	var focus_pt := Vector3(114.0, 2.2, 86.0)
	var cam_pos := Vector3(132.0, 7.6, 108.0)
	if tm != null:
		var ch0: float = float(tm.call("get_height", cam_pos.x, cam_pos.z))
		cam_pos.y = maxf(ch0 + 3.4, 7.2)

	var cam2 := Camera3D.new()
	cam2.fov = 52.0
	gw.add_child(cam2)
	cam2.look_at_from_position(cam_pos, focus_pt, Vector3.UP)
	cam2.current = true
	await _save_vp(OUT_DIR + "/r137_02_riverbank_grid_dressing_and_ghibli_hud_1080p.png")

	gw.queue_free()
	await process_frame
	await process_frame
	quit(0)
