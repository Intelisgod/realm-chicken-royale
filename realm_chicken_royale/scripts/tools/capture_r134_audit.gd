extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R134StudioStage"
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

	# Shot 1: 8 Iconic Monument, Shrine & Transit GLBs Planar Polish in Daylight Studio Showcase
	var st1 := _make_studio_stage()
	# Back row (tall towers & sky balloon)
	_place_glb(st1, "res://assets/models/custom/crystal_lighthouse_tower.glb",      Vector3(-19.5,  0.0, -13.0),  16.0, 0.88)
	_place_glb(st1, "res://assets/models/custom/fantasy_windmill_tower.glb",        Vector3( -6.5,  0.0, -13.5),  10.0, 0.92)
	_place_glb(st1, "res://assets/models/custom/ghibli_starlight_balloon.glb",      Vector3(  7.5,  8.5, -12.0), -14.0, 0.85)
	_place_glb(st1, "res://assets/models/custom/ghibli_laputa_guardian_shrine.glb", Vector3( 20.5,  0.0, -12.5), -18.0, 0.95)
	# Front row (shrines, crown monument, harbor pier & Spirit Express train)
	_place_glb(st1, "res://assets/models/custom/ghibli_frost_crystal_shrine.glb",   Vector3(-17.0,  0.0,   2.5),  14.0, 1.00)
	_place_glb(st1, "res://assets/models/custom/king_bounty_crown.glb",             Vector3( -5.5,  0.2,   4.5),  12.0, 4.50)
	_place_glb(st1, "res://assets/models/custom/harbor_wooden_pier.glb",            Vector3(  6.5,  0.0,   3.5), -16.0, 0.90)
	_place_glb(st1, "res://assets/models/custom/ghibli_spirit_express_train.glb",   Vector3( 19.5,  0.0,   2.5), -52.0, 0.78)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(1.0, 11.5, 34.0), Vector3(1.0, 5.2, -5.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r134_01_8_monuments_and_transit_planar_polish_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live GameWorld Cold Parallel Terrain + Splatmap Visual Parity Audit
	var wb_script: GDScript = load("res://scripts/world/world_builder.gd") as GDScript
	if wb_script != null and wb_script.has_method("clear_terrain_cache"):
		wb_script.call("clear_terrain_cache")
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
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
		print("R134_COLD_TOTAL_MS=", cold_total_ms, " STAGES=", JSON.stringify(wb.get("last_build_stage_ms")))
		# Hide HUD so Shot 2 shows crystal-clear panoramic terrain & 6-biome splatmap parity
		var hud: CanvasLayer = gw.get("hud") as CanvasLayer
		if hud != null:
			hud.visible = false
		var cam2 := Camera3D.new()
		cam2.fov = 52.0
		cam2.far = 1400.0
		gw.add_child(cam2)
		# Elevated scenic panorama overlooking Crown Plaza, cobblestone roads, river valley, Alpine snow, Volcanic Caldera & Sunstone autumn
		cam2.look_at_from_position(Vector3(-42.0, 72.0, 118.0), Vector3(12.0, 6.0, -96.0), Vector3.UP)
		cam2.current = true
		await _save_vp(OUT_DIR + "/r134_02_parallel_terrain_splatmap_parity_1080p.png")

	gw.queue_free()
	await process_frame
	await process_frame

	# Quick Warm Terrain Cache Verification Print (same seed 424242)
	var t1 := Time.get_ticks_msec()
	var gw2 := gw_ps.instantiate()
	root.add_child(gw2)
	for _k2 in range(4):
		await process_frame
	var warm_total_ms := Time.get_ticks_msec() - t1
	var wb2: Node = gw2.get("world_builder") as Node
	if wb2 != null:
		print("R134_WARM_TOTAL_MS=", warm_total_ms, " STAGES=", JSON.stringify(wb2.get("last_build_stage_ms")))
	gw2.queue_free()
	await process_frame
	quit(0)
