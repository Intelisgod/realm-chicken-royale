extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R123StudioStage"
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
	pm.size = Vector2(260.0, 260.0)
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


func _place_glb(stage: Node3D, path: String, pos: Vector3, rot_y_deg: float, sc: float = 1.0) -> Node3D:
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("Failed to load " + path)
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees.y = rot_y_deg
	inst.scale = Vector3.ONE * sc
	stage.add_child(inst)
	return inst


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	# Shot 1: All 10 Optimized Sky, Harbor, Windmill & Alpine Landmarks
	var st1 := _make_studio_stage()
	# Sky tier (Airship, Laputa Floating Citadel, Starlight Balloon)
	_place_glb(st1, "res://assets/models/custom/ghibli_royal_sky_airship.glb",       Vector3(-21.0, 15.0, -14.0),  28.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/ghibli_laputa_floating_citadel.glb", Vector3(  0.0, 16.0, -18.0),  10.0, 0.75)
	_place_glb(st1, "res://assets/models/custom/ghibli_starlight_balloon.glb",       Vector3( 21.0, 13.5, -14.0), -18.0, 1.05)
	# Mid ground tier (Lighthouse, Windmill Tower, Stone Arch, Alpine Snow Chalet)
	_place_glb(st1, "res://assets/models/custom/crystal_lighthouse_tower.glb",       Vector3(-22.0,  0.0,  -4.0),  16.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/fantasy_windmill_tower.glb",         Vector3( -7.5,  0.0,  -4.0),  10.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/fantasy_stone_arch.glb",             Vector3(  7.5,  0.0,  -4.0),  -8.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_alpine_snow_chalet.glb",      Vector3( 22.0,  0.0,  -4.0), -16.0, 1.0)
	# Front row (Harbor Wooden Pier, Laputa Guardian Shrine, Arcane Waystone Portal)
	_place_glb(st1, "res://assets/models/custom/harbor_wooden_pier.glb",             Vector3(-15.0,  0.0,  11.0),  12.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/ghibli_laputa_guardian_shrine.glb",  Vector3(  0.0,  0.0,  10.0),   0.0, 1.15)
	_place_glb(st1, "res://assets/models/custom/arcane_waystone_portal.glb",         Vector3( 15.0,  0.0,  10.5), -14.0, 1.15)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 16.0, 52.0), Vector3(0.0, 7.5, -4.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r123_01_10_sky_harbor_alpine_landmarks_pack_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live Duo+Bot Golden Chicken Frenzy Vista + EN Sanctuary/Discovery/Reward HUD
	var gc := root.get_node_or_null("GameConfig")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_mode", "duo_bot")
		gc.set("match_pace", "normal")
		gc.set("active_realm_modifier", "golden_chicken")
		gc.set("bot_difficulty", "hard")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _f in range(18):
		await process_frame

	var lp = gw.get("local_player")
	var hud = gw.get("hud")
	var tm = load("res://scripts/world/terrain_math.gd")
	if is_instance_valid(lp):
		var py: float = float(tm.call("get_height", 36.0, 12.0))
		(lp as Node3D).global_position = Vector3(36.0, py + 0.25, 12.0)
		lp.set("yaw", -0.65)
		lp.set("pitch", 0.08)
	if hud != null:
		hud.call("push_combat_popup", "👑 All 6 Ghibli Biomes Mastered! (+200 Max Armor!)", Color(1.0, 0.88, 0.30))
		hud.call("push_kill_feed", "🌿 Hero claimed Meadow Renewal Shrine! (60s shared CD)", Color(0.36, 0.94, 0.62))
		hud.call("push_kill_feed", "💰 Hero caught the Soot-Sprite Gold Carrier! (+150 Shards • +25% OC • Vault Key & Mythic Loot!)", Color(1.0, 0.90, 0.32))
		hud.call("push_kill_feed", "☄️ Hero harvested a Golden Konpeito Crystal (Mythic Weapon & Vault Key)!", Color(1.0, 0.88, 0.36))
		hud.call("refresh_world_status")
	for _f2 in range(12):
		await process_frame
	await _save_vp(OUT_DIR + "/r123_02_live_chicken_clutch_and_en_sanctuary_hud_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.set("active_realm_modifier", "classic")
	gw.queue_free()
	await process_frame
	quit(0)
