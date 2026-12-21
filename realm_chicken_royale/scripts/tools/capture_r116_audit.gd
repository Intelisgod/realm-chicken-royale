extends SceneTree

## Round 116 (Phase 7 Sprint 4) Silent Forward+ Vulkan 1080p Visual Audit:
## 1) r116_01_rebuilt_snow_bush_and_town_props_gallery_1080p.png — 8 rebuilt Ghibli town & alpine props
## 2) r116_02_lan_room_synced_rules_1080p.png — MainMenu TabLan Ready Room w/ synced Room Rules (EN 0 Thai leaks)
## 3) r116_03_chicken_frenzy_revive_bar_1080p.png — Live Golden Chicken Frenzy 7.2s ⚡Fast full-scale revive HUD bar


func _initialize() -> void:
	call_deferred("_run")


func _save_shot(out_dir: String, filename: String) -> void:
	for _i in range(8):
		await process_frame
	var img: Image = root.get_texture().get_image()
	if img != null:
		var path := out_dir.path_join(filename)
		img.save_png(path)
		print("[R116_AUDIT] Saved: %s" % path)


func _run() -> void:
	var out_dir: String = OS.get_environment("RCR_R116_CAPTURE_DIR")
	if out_dir.is_empty():
		out_dir = OS.get_environment("TEMP")
	DirAccess.make_dir_recursive_absolute(out_dir)

	var gc: Node = root.get_node_or_null("GameConfig")
	var nm: Node = root.get_node_or_null("NetworkManager")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	var prev_mode: String = String(gc.get("match_mode")) if gc != null else "solo"
	var prev_bots: int = int(gc.get("bot_count")) if gc != null else 10
	var prev_tod: String = String(gc.get("time_of_day")) if gc != null else "morning"
	if gc != null:
		gc.call("set_ui_language", "en", false)

	# ------------------------------------------------------------------
	# Capture 1: 8 Rebuilt Ghibli Town & Alpine Bush Props Gallery
	# ------------------------------------------------------------------
	var stage := Node3D.new()
	stage.name = "R116GalleryStage"
	root.add_child(stage)

	var env_node := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.36, 0.64, 0.94)
	sky_mat.sky_horizon_color = Color(0.84, 0.92, 0.98)
	sky_mat.ground_bottom_color = Color(0.42, 0.62, 0.44)
	sky_mat.ground_horizon_color = Color(0.68, 0.82, 0.72)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.75
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env_node.environment = env
	stage.add_child(env_node)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.65
	sun.light_color = Color(1.0, 0.96, 0.88)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-42.0, 32.0, 0.0)
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(36.0, 36.0)
	floor_mi.mesh = plane
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.42, 0.65, 0.44)
	floor_mat.roughness = 0.92
	floor_mi.set_surface_override_material(0, floor_mat)
	stage.add_child(floor_mi)

	# Back row (tall props): banner_red, MarketStand_1, torch_lit, banner_blue
	# Front row (ground props): ghibli_snow_holly_bush, Barrel, Bonfire_Lit, Crate
	var items := [
		{"path": "res://assets/models/props/banner_red.glb", "pos": Vector3(-3.2, 0.0, -1.8), "rot_y": 0.20, "scale": 0.88},
		{"path": "res://assets/models/village/MarketStand_1.glb", "pos": Vector3(-0.9, 0.0, -1.9), "rot_y": -0.22, "scale": 1.35},
		{"path": "res://assets/models/props/torch_lit.glb", "pos": Vector3(1.15, 0.0, -1.7), "rot_y": 0.15, "scale": 1.15},
		{"path": "res://assets/models/props/banner_blue.glb", "pos": Vector3(3.0, 0.0, -1.8), "rot_y": -0.20, "scale": 0.88},
		{"path": "res://assets/models/custom/ghibli_snow_holly_bush.glb", "pos": Vector3(-2.7, 0.24, 1.35), "rot_y": 0.35, "scale": 1.05},
		{"path": "res://assets/models/village/Barrel.glb", "pos": Vector3(-0.85, 0.0, 1.45), "rot_y": 0.45, "scale": 1.55},
		{"path": "res://assets/models/village/Bonfire_Lit.glb", "pos": Vector3(0.85, 0.04, 1.45), "rot_y": 0.20, "scale": 1.45},
		{"path": "res://assets/models/village/Crate.glb", "pos": Vector3(2.55, 0.0, 1.45), "rot_y": -0.42, "scale": 1.55},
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
	cam.look_at_from_position(Vector3(0.0, 3.25, 7.6), Vector3(0.0, 1.15, -0.35), Vector3.UP)
	cam.current = true
	await _save_shot(out_dir, "r116_01_rebuilt_snow_bush_and_town_props_gallery_1080p.png")
	stage.queue_free()
	await process_frame
	await process_frame

	# ------------------------------------------------------------------
	# Capture 2: MainMenu TabLan Ready Room w/ Synced Room Rules (EN)
	# ------------------------------------------------------------------
	if gc != null:
		gc.call("set_realm_modifier", "golden_chicken", false)
	var mm_ps: PackedScene = load("res://scenes/main_menu.tscn") as PackedScene
	if mm_ps != null:
		var mm := mm_ps.instantiate()
		root.add_child(mm)
		for _f in range(10):
			await process_frame
		if nm != null:
			nm.set("players", {
				1: {"name": "KikiHost", "class_id": "mage", "gender": "female", "skin_id": "royal_azure", "mount_skin": "royal_chestnut", "ready": true, "team_id": 1},
				2: {"name": "HowlPeer", "class_id": "hunter", "gender": "male", "skin_id": "emerald_ranger", "mount_skin": "snow_pegasus", "ready": true, "team_id": 1},
			})
			nm.set("synced_lobby_modifier", "golden_chicken")
		if mm.has_method("select_lobby_tab"):
			mm.call("select_lobby_tab", "lan", false)
		if nm != null:
			nm.emit_signal("lobby_updated")
		await _save_shot(out_dir, "r116_02_lan_room_synced_rules_1080p.png")
		if nm != null:
			nm.set("players", {})
			nm.set("synced_lobby_modifier", "classic")
		mm.queue_free()
		await process_frame
		await process_frame

	# ------------------------------------------------------------------
	# Capture 3: Live Golden Chicken Frenzy 7.2s ⚡Fast Full-Scale Revive HUD Bar
	# ------------------------------------------------------------------
	if gc != null:
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("bot_count", 0)
		gc.set("time_of_day", "morning")
		gc.call("set_realm_modifier", "golden_chicken", false)
	var gw_ps: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	if gw_ps != null:
		var gw := gw_ps.instantiate()
		root.add_child(gw)
		for _f in range(14):
			await process_frame
		var lp: Node = gw.get("local_player") as Node
		if is_instance_valid(lp):
			lp.set("life_state", 2) # LifeState.CHICKEN
			lp.set("cluck_count", 1)
			lp.set("chicken_hp", 600.0)
			var eff_t: float = float(lp.call("get_effective_chicken_revive_time"))
			lp.set("chicken_timer", eff_t)
			lp.call("_refresh_state_visuals")
			for _cf in range(4):
				await process_frame
			print("[R116_AUDIT] Chicken effective max=%.2fs timer=%.2fs" % [eff_t, float(lp.get("chicken_timer"))])
		await _save_shot(out_dir, "r116_03_chicken_frenzy_revive_bar_1080p.png")
		gw.queue_free()
		await process_frame

	if gc != null:
		gc.call("set_realm_modifier", prev_mod, false)
		gc.set("match_mode", prev_mode)
		gc.set("bot_count", prev_bots)
		gc.set("time_of_day", prev_tod)
		gc.call("set_ui_language", prev_lang, false)
	quit(0)
