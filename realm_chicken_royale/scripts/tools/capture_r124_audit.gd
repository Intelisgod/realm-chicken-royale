extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R124StudioStage"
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

	# Shot 1: All 10 Optimized Sanctuary, Forge, Outpost & Shrine Landmarks
	var st1 := _make_studio_stage()
	# Back row (5 larger pavilions / shrines / greenhouses / arches)
	_place_glb(st1, "res://assets/models/custom/ghibli_onsen_hot_spring.glb",          Vector3(-18.5, 0.0, -7.5),  14.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb", Vector3(-9.2, 0.0, -7.5),   8.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_mirage_oasis_shrine.glb",       Vector3(  0.0, 0.0, -7.5),   0.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_herb_greenhouse.glb",           Vector3(  9.2, 0.0, -7.5),  -8.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/wind_boost_arch.glb",                  Vector3( 18.5, 0.0, -7.5), -14.0, 1.0)
	# Front row (5 tactical interactables / altars / outposts)
	_place_glb(st1, "res://assets/models/custom/fantasy_campfire_outpost.glb",         Vector3(-14.5, 0.0,  6.5),  18.0, 1.15)
	_place_glb(st1, "res://assets/models/custom/forge_anvil_altar.glb",                Vector3( -7.2, 0.0,  6.5),  12.0, 1.25)
	_place_glb(st1, "res://assets/models/custom/crystal_fountain.glb",                 Vector3(  0.0, 0.0,  6.5),   0.0, 1.15)
	_place_glb(st1, "res://assets/models/custom/royal_bounty_board.glb",               Vector3(  7.2, 0.0,  6.5), -12.0, 1.25)
	_place_glb(st1, "res://assets/models/custom/victory_trophy_pedestal.glb",          Vector3( 14.5, 0.0,  6.5), -16.0, 1.25)

	var cam1 := Camera3D.new()
	cam1.fov = 44.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 13.5, 34.0), Vector3(0.0, 2.8, -1.5), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r124_01_10_sanctuary_forge_outpost_pack_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live EN Turbo Forge Match — Optimized Forge + Bounty/Multi-Kill Dynamic Shards & EN Live Feeds
	var gc := root.get_node_or_null("GameConfig")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_mode", "duo_bot")
		gc.set("match_pace", "normal")
		gc.set("active_realm_modifier", "turbo_forge")
		gc.set("bot_difficulty", "hard")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _f in range(18):
		await process_frame

	var lp = gw.get("local_player")
	var hud = gw.get("hud")
	var tm = load("res://scripts/world/terrain_math.gd")
	var fg = gw.call("find_nearest_forge", Vector3.ZERO, 300.0)
	if is_instance_valid(lp) and is_instance_valid(fg):
		var fpos: Vector3 = (fg as Node3D).global_position
		var ppos: Vector3 = fpos + Vector3(0.0, 0.0, 11.5)
		ppos.y = float(tm.call("get_height", ppos.x, ppos.z)) + 0.25
		(lp as Node3D).global_position = ppos
		lp.set("yaw", 0.0)
		lp.set("pitch", 0.04)
		lp.set("rune_id", "gale_wind_surge")
		gw.call("spawn_portable_campfire_authority", int(lp.get("entity_id")), int(lp.get("team_id")), fpos + Vector3(-4.2, 0.0, 4.2), "Hero")
	if hud != null:
		hud.call("push_combat_popup", "🏆 Slayed Champion Aurelia! (+240 Shards • +1 HP Pot • +1 Armor Pot)", Color(1.0, 0.88, 0.30))
		hud.call("push_kill_feed", "🏆 Hero slayed Champion Aurelia for +240 Shards!", Color(1.0, 0.88, 0.30))
		hud.call("push_kill_feed", "⚡ RAPID 2x MULTI-KILL! Hero (+40 Shards • +80 Armor)", Color(1.0, 0.86, 0.22))
		hud.call("push_kill_feed", "🤝 Duo Vault Share! Hero shared Vault loot with Partner (+180 Shards • +180 Armor • Pots & Perk)", Color(1.0, 0.86, 0.34))
		hud.call("push_kill_feed", "🔥 Bellows Stoked! (-2.0s • 3.8s left) • 🌋 Volcanic Thermal Geyser Ready", Color(1.0, 0.78, 0.30))
		hud.call("refresh_world_status")
	for _f2 in range(12):
		await process_frame
	await _save_vp(OUT_DIR + "/r124_02_live_forge_bounty_campfire_en_hud_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.set("active_realm_modifier", "classic")
	gw.queue_free()
	await process_frame
	quit(0)
