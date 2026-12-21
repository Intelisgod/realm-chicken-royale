extends SceneTree

## Round 112 (Phase 6 Sprint 5 — Phase 6 Finale): 1080p Silent Forward+ Vulkan Audit
## Captures:
##   1. r112_01_rebuilt_final_world_props_gallery_1080p.png (all 6 rebuilt Dec-17 world prop GLBs)
##   2. r112_02_surprise_realm_lobby_1080p.png (Main Menu Play Tab after 1-click 🎲 Surprise Realm in EN)


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cap_dir: String = OS.get_environment("RCR_R112_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r112_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	# --- Capture 1: 6 Rebuilt Heavy World Prop GLBs Studio Gallery ---
	var stage := Node3D.new()
	root.add_child(stage)

	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.32, 0.60, 0.92)
	smat.sky_horizon_color = Color(0.86, 0.92, 0.96)
	smat.ground_bottom_color = Color(0.32, 0.48, 0.30)
	smat.ground_horizon_color = Color(0.66, 0.78, 0.64)
	sky.sky_material = smat
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.68
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.environment = e
	stage.add_child(env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38.0, 32.0, 0.0)
	sun.light_energy = 1.42
	sun.light_color = Color(1.0, 0.94, 0.84)
	sun.shadow_enabled = true
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(56.0, 38.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.38, 0.58, 0.34)
	fmat.roughness = 0.88
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)

	var items := [
		{"p": "res://assets/models/custom/ghibli_spirit_vault_gate.glb", "pos": Vector3(-5.2, 0.0, -3.6), "rot": 22.0, "sc": 0.78},
		{"p": "res://assets/models/custom/ghibli_sky_lantern_shrine.glb", "pos": Vector3(0.0, 0.0, -2.6), "rot": 8.0, "sc": 1.0},
		{"p": "res://assets/models/custom/ghibli_sky_lift_mooring_tower.glb", "pos": Vector3(5.3, 0.0, -3.4), "rot": -24.0, "sc": 0.82},
		{"p": "res://assets/models/custom/ghibli_ember_magma_barrel.glb", "pos": Vector3(-2.6, 0.0, 2.2), "rot": 20.0, "sc": 1.35},
		{"p": "res://assets/models/custom/ghibli_campfire_soup_pot.glb", "pos": Vector3(0.0, 0.0, 2.4), "rot": 10.0, "sc": 1.35},
		{"p": "res://assets/models/custom/ghibli_frost_crystal_barrel.glb", "pos": Vector3(2.6, 0.0, 2.2), "rot": -20.0, "sc": 1.35},
	]
	for it in items:
		var ps := load(String(it["p"])) as PackedScene
		if ps != null:
			var nd := ps.instantiate() as Node3D
			nd.position = it["pos"]
			nd.rotation_degrees = Vector3(0.0, float(it["rot"]), 0.0)
			nd.scale = Vector3.ONE * float(it["sc"])
			stage.add_child(nd)

	var cam := Camera3D.new()
	cam.position = Vector3(0.0, 3.6, 10.8)
	cam.fov = 44.0
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 1.75, -0.8), Vector3.UP)
	cam.current = true

	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img1: Image = root.get_texture().get_image()
	if img1 != null and not img1.is_empty():
		var out1 := cap_dir.path_join("r112_01_rebuilt_final_world_props_gallery_1080p.png")
		img1.save_png(out1)
		print("[R112_AUDIT] Saved: ", out1)

	stage.queue_free()
	await process_frame
	await process_frame

	# --- Capture 2: Main Menu Play Tab with 🎲 Surprise Realm Active (EN) ---
	var gc: Node = root.get_node_or_null("/root/GameConfig")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_cls: String = String(gc.get("selected_class")) if gc != null else "warrior"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	var prev_tod: String = String(gc.get("time_of_day")) if gc != null else "morning"
	var prev_dz: String = String(gc.get("preferred_drop_zone")) if gc != null else "random"
	if gc != null:
		gc.set("ui_language", "en")

	var menu_ps := load("res://scenes/main_menu.tscn") as PackedScene
	if menu_ps != null:
		var menu := menu_ps.instantiate()
		root.add_child(menu)
		for _f2 in range(10):
			await process_frame
		if menu.has_method("apply_surprise_realm"):
			var roll: Dictionary = menu.call("apply_surprise_realm", 2026112, false)
			print("[R112_AUDIT] Surprise roll: ", roll)
		for _f3 in range(14):
			await process_frame
		await RenderingServer.frame_post_draw
		var img2: Image = root.get_texture().get_image()
		if img2 != null and not img2.is_empty():
			var out2 := cap_dir.path_join("r112_02_surprise_realm_lobby_1080p.png")
			img2.save_png(out2)
			print("[R112_AUDIT] Saved: ", out2)
		menu.queue_free()
		await process_frame

	# Restore user settings cleanly so audit leaves zero config drift
	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.set("selected_class", prev_cls)
		gc.set("time_of_day", prev_tod)
		gc.call("set_realm_modifier", prev_mod, false)
		if gc.has_method("set_preferred_drop_zone"):
			gc.call("set_preferred_drop_zone", prev_dz, false)
		gc.call("save_settings")
	quit(0)
