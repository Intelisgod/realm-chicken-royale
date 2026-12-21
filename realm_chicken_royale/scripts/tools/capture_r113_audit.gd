extends SceneTree

## Round 113 (Phase 7 Sprint 1): 1080p Silent Forward+ Vulkan Audit
## Captures:
##   1. r113_01_rebuilt_scenic_infra_gallery_1080p.png (all 6 rebuilt scenic infrastructure & prop GLBs)
##   2. r113_02_mutator_recap_result_1080p.png (Post-Match Victory Recap with active 🔥 Turbo Forge Mutator badge in EN)


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cap_dir: String = OS.get_environment("RCR_R113_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r113_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	# --- Capture 1: 6 Rebuilt Scenic Infrastructure & Prop GLBs Studio Gallery ---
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
	pm.size = Vector2(90.0, 70.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.36, 0.56, 0.34)
	fmat.roughness = 0.88
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)

	var items := [
		{"p": "res://assets/models/custom/ghibli_viaduct_arch_segment.glb", "pos": Vector3(-7.6, 1.5, -9.8), "rot": 18.0, "sc": 0.65},
		{"p": "res://assets/models/custom/fantasy_waterwheel_mill.glb", "pos": Vector3(0.4, 0.8, -8.5), "rot": -26.0, "sc": 0.82},
		{"p": "res://assets/models/custom/fantasy_stone_arch_bridge.glb", "pos": Vector3(7.4, 1.8, -6.5), "rot": -28.0, "sc": 0.42},
		{"p": "res://assets/models/custom/fantasy_wooden_bridge.glb", "pos": Vector3(-5.8, 1.6, -1.2), "rot": 64.0, "sc": 0.44},
		{"p": "res://assets/models/custom/ghibli_training_dummy_knight.glb", "pos": Vector3(-0.2, 0.0, 2.2), "rot": 14.0, "sc": 1.65},
		{"p": "res://assets/models/custom/ghibli_ponyo_koi_fish.glb", "pos": Vector3(2.8, 0.9, 2.8), "rot": -52.0, "sc": 3.4},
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
	cam.position = Vector3(0.0, 4.8, 12.2)
	cam.fov = 44.0
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 2.1, -2.5), Vector3.UP)
	cam.current = true

	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img1: Image = root.get_texture().get_image()
	if img1 != null and not img1.is_empty():
		var out1 := cap_dir.path_join("r113_01_rebuilt_scenic_infra_gallery_1080p.png")
		img1.save_png(out1)
		print("[R113_AUDIT] Saved: ", out1)

	stage.queue_free()
	await process_frame
	await process_frame

	# --- Capture 2: Post-Match Victory Recap with Active Custom Mutator Badge (EN, 0 Thai Leaks) ---
	var gc: Node = root.get_node_or_null("/root/GameConfig")
	var nm: Node = root.get_node_or_null("/root/NetworkManager")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	var prev_pace: String = String(gc.get("match_pace")) if gc != null else "standard"
	if gc != null:
		gc.set("ui_language", "en")
		gc.call("set_realm_modifier", "turbo_forge", false)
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
		var hud: Node = gw.get("hud")
		if hud != null and hud.has_method("show_match_result"):
			var prog := {
				"xp_gained": 240,
				"telemetry_snapshot": {"move_cd": {"move_ab_casts": 7, "move_cd_shave_sec": 4.2}},
			}
			hud.call("show_match_result", true, "Hero", 8, 4620, 318.0, 3, 2, [], [], prog)
		for _f3 in range(14):
			await process_frame
		await RenderingServer.frame_post_draw
		var img2: Image = root.get_texture().get_image()
		if img2 != null and not img2.is_empty():
			var out2 := cap_dir.path_join("r113_02_mutator_recap_result_1080p.png")
			img2.save_png(out2)
			print("[R113_AUDIT] Saved: ", out2)
		gw.queue_free()
		await process_frame

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.call("set_realm_modifier", prev_mod, false)
		gc.set("match_pace", prev_pace)
		gc.call("save_settings")
	quit(0)
