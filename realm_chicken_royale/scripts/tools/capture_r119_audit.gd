extends SceneTree

## Round 119 (Phase 8 Sprint 2) Silent Forward+ Vulkan 1080p Visual Audit:
## 1) r119_01_final_nature_forest_trees_pack_1080p.png — All 7 rebuilt Ghibli forest trees (100% nature/ 9/9 complete!)
## 2) r119_02_live_island_forest_and_biome_vista_1080p.png — Live Cozy Tour island vista showcasing new MultiMesh meadow, birch & autumn trees!


func _initialize() -> void:
	call_deferred("_run")


func _save_shot(out_dir: String, filename: String) -> void:
	for _i in range(8):
		await process_frame
	var img: Image = root.get_texture().get_image()
	if img != null:
		var path := out_dir.path_join(filename)
		img.save_png(path)
		print("[R119_AUDIT] Saved: %s" % path)


func _run() -> void:
	var out_dir: String = OS.get_environment("RCR_R119_CAPTURE_DIR")
	if out_dir.is_empty():
		out_dir = OS.get_environment("TEMP")
	DirAccess.make_dir_recursive_absolute(out_dir)

	var gc: Node = root.get_node_or_null("GameConfig")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mode: String = String(gc.get("match_mode")) if gc != null else "solo"
	var prev_bots: int = int(gc.get("bot_count")) if gc != null else 10
	var prev_tod: String = String(gc.get("time_of_day")) if gc != null else "morning"
	if gc != null:
		gc.call("set_ui_language", "en", false)

	# ------------------------------------------------------------------
	# Capture 1: 7 Rebuilt Studio Ghibli Forest Trees Gallery
	# ------------------------------------------------------------------
	var stage := Node3D.new()
	stage.name = "R119ForestGalleryStage"
	root.add_child(stage)

	var env_node := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.32, 0.60, 0.92)
	sky_mat.sky_horizon_color = Color(0.84, 0.92, 0.98)
	sky_mat.ground_bottom_color = Color(0.36, 0.56, 0.38)
	sky_mat.ground_horizon_color = Color(0.64, 0.78, 0.66)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env_node.environment = env
	stage.add_child(env_node)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.60
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-38.0, 34.0, 0.0)
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(48.0, 48.0)
	floor_mi.mesh = plane
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.38, 0.58, 0.38)
	floor_mat.roughness = 0.92
	floor_mi.set_surface_override_material(0, floor_mat)
	stage.add_child(floor_mi)

	# Staggered crescent displaying all 7 trees unobstructed
	var items := [
		{"path": "res://assets/models/nature/CommonTree_1.glb", "pos": Vector3(-5.8, 0.0, 0.5), "rot_y": 0.25},
		{"path": "res://assets/models/nature/CommonTree_2.glb", "pos": Vector3(-3.8, 0.0, -0.8), "rot_y": -0.20},
		{"path": "res://assets/models/nature/CommonTree_3.glb", "pos": Vector3(-1.9, 0.0, 0.6), "rot_y": 0.15},
		{"path": "res://assets/models/nature/BirchTree_1.glb", "pos": Vector3(0.0, 0.0, -0.7), "rot_y": 0.30},
		{"path": "res://assets/models/nature/BirchTree_2.glb", "pos": Vector3(1.85, 0.0, 0.5), "rot_y": -0.25},
		{"path": "res://assets/models/nature/CommonTree_Autumn_1.glb", "pos": Vector3(3.85, 0.0, -0.8), "rot_y": 0.18},
		{"path": "res://assets/models/nature/CommonTree_Autumn_2.glb", "pos": Vector3(5.85, 0.0, 0.5), "rot_y": -0.22},
	]
	for it in items:
		var ps: PackedScene = load(String(it["path"])) as PackedScene
		if ps != null:
			var inst: Node3D = ps.instantiate() as Node3D
			inst.position = it["pos"] as Vector3
			inst.rotation.y = float(it["rot_y"])
			stage.add_child(inst)

	var cam := Camera3D.new()
	cam.fov = 38.0
	stage.add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 3.8, 13.8), Vector3(0.0, 1.9, -0.1), Vector3.UP)
	cam.current = true
	await _save_shot(out_dir, "r119_01_final_nature_forest_trees_pack_1080p.png")
	stage.queue_free()
	await process_frame
	await process_frame

	# ------------------------------------------------------------------
	# Capture 2: Live Cozy Tour Island Vista (Sunstone Autumn & Meadow MultiMesh Trees!)
	# ------------------------------------------------------------------
	if gc != null:
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("bot_count", 0)
		gc.set("time_of_day", "morning")
	var gw_ps: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	if gw_ps != null:
		var gw := gw_ps.instantiate()
		root.add_child(gw)
		for _f in range(12):
			await process_frame
		await _save_shot(out_dir, "r119_02_live_island_forest_and_biome_vista_1080p.png")
		gw.queue_free()
		await process_frame

	if gc != null:
		gc.set("match_mode", prev_mode)
		gc.set("bot_count", prev_bots)
		gc.set("time_of_day", prev_tod)
		gc.call("set_ui_language", prev_lang, false)
	quit(0)
