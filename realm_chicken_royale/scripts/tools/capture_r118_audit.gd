extends SceneTree

## Round 118 (Phase 8 Sprint 1) Silent Forward+ Vulkan 1080p Visual Audit:
## 1) r118_01_final_props_and_village_pack_1080p.png — Final 8 rebuilt props/ & village/ GLBs (100% complete!)
## 2) r118_02_forge_tab2_scrolls_and_sinks_en_1080p.png — Live Turbo Forge Tab 2 (Spirit Scrolls + 3 Endgame Sinks, 100% EN 0 Thai Leaks!)


func _initialize() -> void:
	call_deferred("_run")


func _save_shot(out_dir: String, filename: String) -> void:
	for _i in range(8):
		await process_frame
	var img: Image = root.get_texture().get_image()
	if img != null:
		var path := out_dir.path_join(filename)
		img.save_png(path)
		print("[R118_AUDIT] Saved: %s" % path)


func _run() -> void:
	var out_dir: String = OS.get_environment("RCR_R118_CAPTURE_DIR")
	if out_dir.is_empty():
		out_dir = OS.get_environment("TEMP")
	DirAccess.make_dir_recursive_absolute(out_dir)

	var gc: Node = root.get_node_or_null("GameConfig")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	var prev_mode: String = String(gc.get("match_mode")) if gc != null else "solo"
	var prev_bots: int = int(gc.get("bot_count")) if gc != null else 10
	var prev_tod: String = String(gc.get("time_of_day")) if gc != null else "morning"
	if gc != null:
		gc.call("set_ui_language", "en", false)

	# ------------------------------------------------------------------
	# Capture 1: Final 8 Rebuilt props/ & village/ GLBs Gallery
	# ------------------------------------------------------------------
	var stage := Node3D.new()
	stage.name = "R118PropsVillageGalleryStage"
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
	sun.rotation_degrees = Vector3(-40.0, 34.0, 0.0)
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(36.0, 36.0)
	floor_mi.mesh = plane
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.40, 0.60, 0.40)
	floor_mat.roughness = 0.92
	floor_mi.set_surface_override_material(0, floor_mat)
	stage.add_child(floor_mi)

	# Back row: pillar_decorated, chest_gold, chest, bottle_A_green
	# Front row: Rock_1, Rock_2, Rock_3, Fence
	var items := [
		{"path": "res://assets/models/props/pillar_decorated.glb", "pos": Vector3(-3.3, 0.25, -1.6), "rot_y": 0.25, "scale": 0.78},
		{"path": "res://assets/models/props/chest_gold.glb", "pos": Vector3(-1.0, 0.0, -1.6), "rot_y": 0.20, "scale": 1.15},
		{"path": "res://assets/models/props/chest.glb", "pos": Vector3(1.25, 0.0, -1.6), "rot_y": -0.22, "scale": 1.15},
		{"path": "res://assets/models/props/bottle_A_green.glb", "pos": Vector3(3.15, 0.0, -1.5), "rot_y": 0.15, "scale": 1.55},
		{"path": "res://assets/models/village/Rock_1.glb", "pos": Vector3(-2.75, 0.0, 1.45), "rot_y": 0.30, "scale": 1.45},
		{"path": "res://assets/models/village/Rock_2.glb", "pos": Vector3(-0.95, 0.0, 1.45), "rot_y": -0.25, "scale": 1.45},
		{"path": "res://assets/models/village/Rock_3.glb", "pos": Vector3(0.95, 0.0, 1.45), "rot_y": 0.40, "scale": 1.45},
		{"path": "res://assets/models/village/Fence.glb", "pos": Vector3(2.85, 0.18, 1.45), "rot_y": -0.25, "scale": 2.15},
	]
	for it in items:
		var ps: PackedScene = load(String(it["path"])) as PackedScene
		if ps != null:
			var inst: Node3D = ps.instantiate() as Node3D
			inst.position = it["pos"] as Vector3
			inst.rotation.y = float(it["rot_y"])
			inst.scale = Vector3.ONE * float(it["scale"])
			stage.add_child(inst)

	var cam := Camera3D.new()
	cam.fov = 40.0
	stage.add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 3.2, 7.6), Vector3(0.0, 1.05, -0.2), Vector3.UP)
	cam.current = true
	await _save_shot(out_dir, "r118_01_final_props_and_village_pack_1080p.png")
	stage.queue_free()
	await process_frame
	await process_frame

	# ------------------------------------------------------------------
	# Capture 2: Live Turbo Forge Tab 2 (Spirit Scrolls & 3 Endgame Sinks, EN 0 Thai Leaks!)
	# ------------------------------------------------------------------
	if gc != null:
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("bot_count", 0)
		gc.set("time_of_day", "morning")
		gc.call("set_realm_modifier", "turbo_forge", false)
	var gw_ps: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	if gw_ps != null:
		var gw := gw_ps.instantiate()
		root.add_child(gw)
		for _f in range(12):
			await process_frame
		var lp: Node = gw.get("local_player") as Node
		var fui: Control = gw.get("forge_ui") as Control
		var wb: Node = gw.get("world_builder") as Node
		var forges: Variant = wb.get("forges") if wb != null else null
		if is_instance_valid(lp) and is_instance_valid(fui) and forges is Array and not (forges as Array).is_empty():
			lp.set("shards", 260)
			lp.set("rune_id", "phoenix_feather")
			lp.set("active_scroll_id", "flame_scroll")
			fui.call("open_forge", (forges as Array)[0], lp, false)
			fui.call("select_forge_tab", "scrolls", false)
			await process_frame
			await process_frame
		await _save_shot(out_dir, "r118_02_forge_tab2_scrolls_and_sinks_en_1080p.png")
		gw.queue_free()
		await process_frame

	if gc != null:
		gc.call("set_realm_modifier", prev_mod, false)
		gc.set("match_mode", prev_mode)
		gc.set("bot_count", prev_bots)
		gc.set("time_of_day", prev_tod)
		gc.call("set_ui_language", prev_lang, false)
	quit(0)
