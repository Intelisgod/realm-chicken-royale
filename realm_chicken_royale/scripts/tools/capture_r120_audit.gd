extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R120StudioStage"
	root.add_child(stage)

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.26, 0.56, 0.88)
	smat.sky_horizon_color = Color(0.76, 0.88, 0.96)
	smat.ground_bottom_color = Color(0.28, 0.44, 0.24)
	smat.ground_horizon_color = Color(0.62, 0.78, 0.64)
	sky.sky_material = smat
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.85
	var we := WorldEnvironment.new()
	we.environment = env
	stage.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.65
	sun.light_color = Color(1.0, 0.95, 0.84)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-36.0, 32.0, 0.0)
	stage.add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.42
	fill.light_color = Color(0.78, 0.88, 1.0)
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-20.0, -140.0, 0.0)
	stage.add_child(fill)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(220.0, 220.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.32, 0.52, 0.26)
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


func _place_glb(stage: Node3D, path: String, pos: Vector3, rot_y_deg: float) -> Node3D:
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("Failed to load " + path)
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees.y = rot_y_deg
	stage.add_child(inst)
	return inst


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	# 1. Shot 1: 4 Flagship AAA Grand 2-Story Estates
	var st1 := _make_studio_stage()
	_place_glb(st1, "res://assets/models/custom/ghibli_grand_tavern_2f.glb",       Vector3(-23.0, 0.0, -10.0), 18.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_aaa_townhouse_2f.glb",      Vector3(-6.5,  0.0,  11.0), 12.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_grand_alpine_lodge_2f.glb", Vector3( 10.5, 0.0, -10.0), -14.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_grand_bazaar_villa_2f.glb", Vector3( 21.0, 0.0,  12.0), -20.0)
	var cam1 := Camera3D.new()
	cam1.fov = 44.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(1.0, 18.5, 52.0), Vector3(1.0, 4.5, 0.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r120_01_grand_2f_estates_pack_1080p.png")
	st1.queue_free()
	await process_frame

	# 2. Shot 2: 4 Enterable Landmarks (Clocktower, Koriko Inn, Windmill House, Harbor Lighthouse)
	var st2 := _make_studio_stage()
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_sunstone_clocktower.glb", Vector3(-19.5, 0.0, 0.0),  16.0)
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_koriko_seaside_inn.glb",  Vector3(-6.2,  0.0, 1.5),   8.0)
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_windmill_house.glb",      Vector3( 7.2,  0.0, 1.0),  -12.0)
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_harbor_lighthouse.glb",   Vector3(19.0,  0.0, -0.5), -18.0)
	var cam2 := Camera3D.new()
	cam2.fov = 42.0
	st2.add_child(cam2)
	cam2.look_at_from_position(Vector3(0.0, 12.5, 42.0), Vector3(0.0, 5.2, 0.0), Vector3.UP)
	cam2.current = true
	await _save_vp(OUT_DIR + "/r120_02_clocktower_koriko_windmill_lighthouse_1080p.png")
	st2.queue_free()
	await process_frame

	# 3. Shot 3: Live 1v1 Rival Duel Overdrive Crystal + Rival Bot Contestation + Scoreboard HUD (EN)
	var gc := root.get_node_or_null("GameConfig")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_mode", "duel_1v1")
		gc.set("match_pace", "normal")
		gc.set("active_realm_modifier", "classic")
		gc.set("bot_difficulty", "hard")
		gc.set("selected_class", "warrior")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _f in range(18):
		await process_frame

	# Clear countdown & trigger Overdrive + Center Duel Crystal so both Crystal & HUD pill show clearly!
	gw.set("duel_countdown_timer", 0.0)
	gw.call("activate_duel_overdrive_authority")
	var lp = gw.get("local_player")
	var tm = load("res://scripts/world/terrain_math.gd")
	var crys_nd: Node3D = gw.get("duel_crystal_node") as Node3D
	var crys_pos: Vector3 = crys_nd.global_position if is_instance_valid(crys_nd) else Vector3(0.0, float(tm.call("get_height", 0.0, 0.0)) + 1.45, 0.0)
	if lp != null and is_instance_valid(lp):
		var cy: float = float(tm.call("get_height", 8.5, 8.5))
		lp.global_position = Vector3(8.5, cy + 0.2, 8.5)
		var to_c: Vector3 = crys_pos - (lp as Node3D).global_position
		lp.set("yaw", atan2(-to_c.x, -to_c.z))
		lp.set("pitch", -0.10)
	# Position Rival Bot cleanly across the crystal and verify contestation AI!
	var combs: Dictionary = gw.get("combatants") as Dictionary
	for c_raw in combs.values():
		if c_raw != null and is_instance_valid(c_raw) and bool(c_raw.get("is_bot")):
			var by: float = float(tm.call("get_height", -8.0, -7.5))
			c_raw.global_position = Vector3(-8.0, by + 0.2, -7.5)
			if c_raw.has_method("should_contest_duel_crystal"):
				print("DUEL_BOT_CONTEST=", c_raw.call("should_contest_duel_crystal", lp))
	var hud = gw.get("hud")
	if hud != null:
		hud.call("refresh_world_status")
	for _f2 in range(18):
		await process_frame
	if hud != null and hud.has_method("_update_duel_scoreboard_panel"):
		hud.call("_update_duel_scoreboard_panel")
	for _f3 in range(4):
		await process_frame
	await _save_vp(OUT_DIR + "/r120_03_duel_overdrive_crystal_and_hud_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
	gw.queue_free()
	await process_frame
	quit(0)
