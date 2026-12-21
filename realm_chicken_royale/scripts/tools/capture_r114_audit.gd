extends SceneTree

## Round 114 (Phase 7 Sprint 2): 1080p Silent Forward+ Vulkan Audit
## Captures:
##   1. r114_01_rebuilt_legacy_interactive_props_gallery_1080p.png (all 6 rebuilt legacy interactive prop GLBs)
##   2. r114_02_forge_turbo_timer_and_sandbox_mutator_1080p.png (Cozy Tour with SandboxMutatorBtn + ForgeUI showing live 2x Turbo Forge ⚡ timers in EN)


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cap_dir: String = OS.get_environment("RCR_R114_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r114_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	# --- Capture 1: 6 Rebuilt Legacy Interactive Prop GLBs Studio Gallery ---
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
		{"p": "res://assets/models/custom/ghibli_bounty_notice_board.glb", "pos": Vector3(-3.6, 0.0, -2.2), "rot": 18.0, "sc": 1.15},
		{"p": "res://assets/models/custom/ghibli_heal_totem_lantern.glb", "pos": Vector3(-0.1, 0.0, -2.0), "rot": 15.0, "sc": 1.40},
		{"p": "res://assets/models/custom/ghibli_gale_jump_geyser_pad.glb", "pos": Vector3(3.7, 0.25, -1.8), "rot": -15.0, "sc": 1.05},
		{"p": "res://assets/models/custom/ghibli_zipline_trolley.glb", "pos": Vector3(-2.8, 0.25, 2.0), "rot": 22.0, "sc": 1.75},
		{"p": "res://assets/models/custom/ghibli_golden_vault_key.glb", "pos": Vector3(0.5, 1.05, 2.2), "rot": 18.0, "sc": 1.85},
		{"p": "res://assets/models/custom/ghibli_fishing_rod_bobber.glb", "pos": Vector3(3.2, 0.95, 2.0), "rot": -75.0, "sc": 1.35},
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
	cam.position = Vector3(0.2, 3.1, 8.2)
	cam.fov = 44.0
	stage.add_child(cam)
	cam.look_at(Vector3(0.1, 1.25, -0.4), Vector3.UP)
	cam.current = true

	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img1: Image = root.get_texture().get_image()
	if img1 != null and not img1.is_empty():
		var out1 := cap_dir.path_join("r114_01_rebuilt_legacy_interactive_props_gallery_1080p.png")
		img1.save_png(out1)
		print("[R114_AUDIT] Saved: ", out1)

	stage.queue_free()
	await process_frame
	await process_frame

	# --- Capture 2: Cozy Tour Live Sandbox Mutator Cycler + ForgeUI 2x Turbo Forge Effective Timers (EN) ---
	var gc: Node = root.get_node_or_null("/root/GameConfig")
	var nm: Node = root.get_node_or_null("/root/NetworkManager")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	var prev_pace: String = String(gc.get("match_pace")) if gc != null else "standard"
	if gc != null:
		gc.set("ui_language", "en")
		gc.call("set_realm_modifier", "sky_leap", false)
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
		var lp: Node = gw.get("local_player")
		if hud != null:
			# Cycle once from sky_leap -> turbo_forge using our new SandboxMutatorBtn handler!
			var rc: Variant = hud.call("_res_c")
			if rc != null:
				var next_m: String = String(rc.call("sandbox_cycle_realm_mutator"))
				print("[R114_AUDIT] Sandbox cycled mutator -> ", next_m)
			var wb: Node = gw.get("world_builder")
			var forges: Array = wb.get("forges") if wb != null else []
			var forge_ui: Node = gw.get("forge_ui")
			if lp != null and not forges.is_empty() and forge_ui != null:
				lp.set("shards", 260)
				forge_ui.call("open_forge", forges[0], lp, false)
		for _f3 in range(12):
			await process_frame
		await RenderingServer.frame_post_draw
		var img2: Image = root.get_texture().get_image()
		if img2 != null and not img2.is_empty():
			var out2 := cap_dir.path_join("r114_02_forge_turbo_timer_and_sandbox_mutator_1080p.png")
			img2.save_png(out2)
			print("[R114_AUDIT] Saved: ", out2)
		gw.queue_free()
		await process_frame

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.call("set_realm_modifier", prev_mod, false)
		gc.set("match_pace", prev_pace)
		gc.call("save_settings")
	quit(0)
