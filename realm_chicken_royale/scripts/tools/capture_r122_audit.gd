extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R122StudioStage"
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

	# Shot 1: All 8 Optimized Hero Landmarks in 2 neat sunlit rows
	var st1 := _make_studio_stage()
	# Back row (tall towers & shrines)
	_place_glb(st1, "res://assets/models/custom/fantasy_clock_belltower.glb",    Vector3(-18.5, 0.0, -9.0),  15.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_sunflower_windmill.glb",  Vector3( -6.2, 0.0, -9.0),   6.0)
	_place_glb(st1, "res://assets/models/custom/fantasy_observatory_gazebo.glb", Vector3(  6.2, 0.0, -9.0),  -6.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_bamboo_moon_shrine.glb",  Vector3( 18.5, 0.0, -9.0), -15.0)
	# Front row (altars, fountain, statues)
	_place_glb(st1, "res://assets/models/custom/boss_arcane_altar.glb",          Vector3(-15.5, 0.0,  7.0),  12.0)
	_place_glb(st1, "res://assets/models/custom/fountain_wishing_shrine.glb",    Vector3( -5.0, 0.0,  7.0),   4.0)
	_place_glb(st1, "res://assets/models/custom/mythic_statue_hero.glb",         Vector3(  5.2, 0.0,  7.0),  -8.0)
	_place_glb(st1, "res://assets/models/custom/stone_dragon_guardian.glb",      Vector3( 15.0, 0.0,  7.0), -18.0)

	var cam1 := Camera3D.new()
	cam1.fov = 44.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 15.5, 42.0), Vector3(0.0, 4.8, -1.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r122_01_8_hero_landmarks_pack_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live [M] Full Tactical Map in EN Mode (0 Thai Arena/Market/Lantern/Well labels!) + EN Event Feed
	var gc := root.get_node_or_null("GameConfig")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("active_realm_modifier", "turbo_forge")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _f in range(18):
		await process_frame

	var hud = gw.get("hud")
	if hud != null:
		hud.call("set_map_open", true)
		var fm = hud.get("_full_map")
		if fm != null and fm.has_method("set_layer_preset"):
			fm.call("set_layer_preset", "full_world")
		hud.call("push_kill_feed", "☄️ Konpeito Starfall! Harvest Star Crystals for Shards & Legendary loot!", Color(1.0, 0.80, 0.94))
		hud.call("push_kill_feed", "💰 Soot-Sprite Gold Carrier spotted! Hunt it down within 45s!", Color(1.0, 0.88, 0.30))
		hud.call("refresh_world_status")
	for _f2 in range(10):
		await process_frame
	await _save_vp(OUT_DIR + "/r122_02_en_full_tactical_map_and_events_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.set("active_realm_modifier", "classic")
	gw.queue_free()
	await process_frame
	quit(0)
