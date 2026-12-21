extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R121StudioStage"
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

	# Shot 1: 5 Enterable Hero Buildings (Greenhouse, Boathouse, Kiki Bakery, Kodama Treehouse, Desert Tea Inn)
	var st1 := _make_studio_stage()
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_spirit_greenhouse.glb", Vector3(-21.0, 0.0, -5.0),  16.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_boathouse.glb",         Vector3(-10.5, 0.0,  6.5),  10.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_kiki_bakery.glb",       Vector3(  0.0, 0.0, -6.0),   0.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_kodama_treehouse.glb",  Vector3( 10.5, 0.0,  6.5), -10.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_desert_tea_inn.glb",    Vector3( 21.0, 0.0, -5.0), -16.0)
	var cam1 := Camera3D.new()
	cam1.fov = 44.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 14.5, 44.0), Vector3(0.0, 4.2, 0.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r121_01_greenhouse_boathouse_bakery_kodama_tea_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Final 4 Enterable Hero Buildings (Inn, Bathhouse Pavilion, Chalet, Adobe Bazaar)
	var st2 := _make_studio_stage()
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_inn.glb",                Vector3(-18.5, 0.0, 0.5),  16.0)
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_bathhouse_pavilion.glb", Vector3( -6.0, 0.0, 0.0),   6.0)
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_chalet.glb",             Vector3(  6.5, 0.0, 0.0),  -8.0)
	_place_glb(st2, "res://assets/models/custom/ghibli_enterable_adobe_bazaar.glb",       Vector3( 18.5, 0.0, 0.5), -16.0)
	var cam2 := Camera3D.new()
	cam2.fov = 42.0
	st2.add_child(cam2)
	cam2.look_at_from_position(Vector3(0.0, 11.5, 38.0), Vector3(0.0, 4.0, 0.0), Vector3.UP)
	cam2.current = true
	await _save_vp(OUT_DIR + "/r121_02_inn_bathhouse_chalet_adobe_bazaar_1080p.png")
	st2.queue_free()
	await process_frame

	# Shot 3: Live Duo+Bot World Boss PvPvE MVP + EN Kill/Assist/Turbo-Forge Duo Synergy Feeds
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
	var wb = gw.get("world_boss")
	var hud = gw.get("hud")
	if is_instance_valid(lp) and is_instance_valid(wb):
		var bp: Vector3 = (wb as Node3D).global_position
		var tm = load("res://scripts/world/terrain_math.gd")
		var py: float = float(tm.call("get_height", bp.x, bp.z + 17.5))
		(lp as Node3D).global_position = Vector3(bp.x, py + 0.25, bp.z + 17.5)
		var to_b: Vector3 = bp - (lp as Node3D).global_position
		lp.set("yaw", atan2(-to_b.x, -to_b.z))
		lp.set("pitch", -0.08)
		wb.set("hp", float(wb.get("max_hp")) * 0.42)
		wb.set("phase", 2)
		if wb.has_method("record_team_damage"):
			wb.call("record_team_damage", int(lp.get("team_id")), 2400.0)
			wb.call("record_team_damage", 2, 1350.0)
		# Trigger live EN Turbo-Forge Duo Synergy + Kill Feed sample cleanly
		if hud != null:
			hud.call("push_combat_popup", "🤝 DUO SYNERGY! +50 Shards & +150 Armor", Color(0.28, 1.0, 0.72))
			hud.call("push_kill_feed", "Hero eliminated Luna! (+Assist: Aria)", Color(0.95, 0.82, 0.36))
			hud.call("push_kill_feed", "🛡️ Enemy shield broken! Focus fire!", Color(0.32, 0.94, 1.0))
			hud.call("refresh_world_status")
	for _f2 in range(14):
		await process_frame
	await _save_vp(OUT_DIR + "/r121_03_live_world_boss_mvp_and_en_feeds_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.set("active_realm_modifier", "classic")
	gw.queue_free()
	await process_frame
	quit(0)
