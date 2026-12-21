extends SceneTree

## Round 115 (Phase 7 Sprint 3): 1080p Silent Forward+ Vulkan Audit
## Captures:
##   1. r115_01_rebuilt_foliage_and_village_props_gallery_1080p.png (all 6 rebuilt foliage + village props)
##   2. r115_02_blizzard_snow_and_pause_mutator_rules_1080p.png (Live Frostpeak Survival blizzard match-start snow + [ESC] Pause Menu Active Mutator Rules in EN)


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cap_dir: String = OS.get_environment("RCR_R115_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r115_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	# --- Capture 1: 6 Rebuilt Foliage & Village Prop GLBs Studio Gallery ---
	var stage := Node3D.new()
	root.add_child(stage)

	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.32, 0.60, 0.92)
	smat.sky_horizon_color = Color(0.86, 0.92, 0.96)
	smat.ground_bottom_color = Color(0.30, 0.48, 0.30)
	smat.ground_horizon_color = Color(0.64, 0.78, 0.62)
	sky.sky_material = smat
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.68
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.environment = e
	stage.add_child(env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38.0, 34.0, 0.0)
	sun.light_energy = 1.40
	sun.light_color = Color(1.0, 0.94, 0.84)
	sun.shadow_enabled = true
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(56.0, 38.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.36, 0.56, 0.34)
	fmat.roughness = 0.88
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)

	var items := [
		{"p": "res://assets/models/village/Cart.glb", "pos": Vector3(-2.4, 0.0, -1.2), "rot": 32.0, "sc": 1.65},
		{"p": "res://assets/models/village/Well.glb", "pos": Vector3(2.2, 0.0, -1.4), "rot": -24.0, "sc": 1.65},
		{"p": "res://assets/models/custom/ghibli_desert_sage_bush.glb", "pos": Vector3(-3.3, 0.12, 2.0), "rot": 18.0, "sc": 1.15},
		{"p": "res://assets/models/custom/ghibli_autumn_shrub.glb", "pos": Vector3(-1.1, 0.12, 2.2), "rot": -15.0, "sc": 1.15},
		{"p": "res://assets/models/nature/BushBerries_1.glb", "pos": Vector3(1.1, 0.12, 2.2), "rot": 12.0, "sc": 1.15},
		{"p": "res://assets/models/nature/Bush_1.glb", "pos": Vector3(3.3, 0.12, 2.0), "rot": -20.0, "sc": 1.15},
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
	cam.position = Vector3(0.0, 2.8, 7.6)
	cam.fov = 44.0
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 0.95, 0.2), Vector3.UP)
	cam.current = true

	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img1: Image = root.get_texture().get_image()
	if img1 != null and not img1.is_empty():
		var out1 := cap_dir.path_join("r115_01_rebuilt_foliage_and_village_props_gallery_1080p.png")
		img1.save_png(out1)
		print("[R115_AUDIT] Saved: ", out1)

	stage.queue_free()
	await process_frame
	await process_frame

	# --- Capture 2: Frostpeak Survival Blizzard Match-Start Snow + [ESC] Pause Menu Active Mutator Rules (EN) ---
	var gc: Node = root.get_node_or_null("/root/GameConfig")
	var nm: Node = root.get_node_or_null("/root/NetworkManager")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	var prev_pace: String = String(gc.get("match_pace")) if gc != null else "standard"
	if gc != null:
		gc.set("ui_language", "en")
		gc.call("set_realm_modifier", "blizzard_hardcore", false)
		gc.set("match_pace", "explore")
		gc.set("world_seed", 12345)
	if nm != null:
		nm.call("start_solo", 0)

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	if gw_ps != null:
		var gw := gw_ps.instantiate()
		root.add_child(gw)
		for _f2 in range(12):
			await process_frame
		print("[R115_AUDIT] Blizzard match weather_id=", gw.get("current_weather_id"))
		var hud: Node = gw.get("hud")
		if hud != null and hud.has_method("set_pause_open"):
			hud.call("set_pause_open", true)
		for _f3 in range(12):
			await process_frame
		await RenderingServer.frame_post_draw
		var img2: Image = root.get_texture().get_image()
		if img2 != null and not img2.is_empty():
			var out2 := cap_dir.path_join("r115_02_blizzard_snow_and_pause_mutator_rules_1080p.png")
			img2.save_png(out2)
			print("[R115_AUDIT] Saved: ", out2)
		gw.queue_free()
		await process_frame

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.call("set_realm_modifier", prev_mod, false)
		gc.set("match_pace", prev_pace)
		gc.call("save_settings")
	quit(0)
