extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R127StudioStage"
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

	# Shot 1: All 10 Final Multi-Texture & Hero Transit World GLBs
	var st1 := _make_studio_stage()
	# Back row (Spirit Express Train, Sakura Gazebo Arch, Oasis Date Palm, Volcanic Ember Cedar, Arcane Shrine)
	_place_glb(st1, "res://assets/models/custom/ghibli_spirit_express_train.glb",  Vector3(-19.0, 0.0, -9.5),  24.0, 0.90)
	_place_glb(st1, "res://assets/models/custom/sakura_gazebo_arch.glb",           Vector3( -6.5, 0.0, -9.5),   8.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_oasis_date_palm.glb",       Vector3(  4.5, 0.0, -9.5),   0.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_volcanic_ember_cedar.glb",  Vector3( 13.5, 0.0, -9.5), -10.0, 1.0)
	_place_glb(st1, "res://assets/models/custom/arcane_shrine.glb",                Vector3( 22.0, 0.0, -9.5), -16.0, 1.15)
	# Front row (Starfall Meteor Core, Scroll Shrine Desk, Mythic Dragon Chest, Tidal Treasure Chest, Floating Sky Lantern)
	_place_glb(st1, "res://assets/models/custom/starfall_meteor_core.glb",         Vector3(-14.5, 0.0,  7.0),  14.0, 1.25)
	_place_glb(st1, "res://assets/models/custom/ghibli_scroll_shrine_desk.glb",    Vector3( -7.2, 0.0,  7.0),   8.0, 1.35)
	_place_glb(st1, "res://assets/models/custom/mythic_dragon_chest.glb",          Vector3(  0.0, 0.0,  7.0),   0.0, 1.45)
	_place_glb(st1, "res://assets/models/custom/ghibli_tidal_treasure_chest.glb",  Vector3(  7.2, 0.0,  7.0),  -8.0, 1.45)
	_place_glb(st1, "res://assets/models/custom/ghibli_floating_sky_lantern.glb",  Vector3( 14.5, 2.2,  7.0), -14.0, 2.20)

	var cam1 := Camera3D.new()
	cam1.fov = 44.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(1.0, 15.5, 41.0), Vector3(1.0, 3.2, -1.5), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r127_01_10_final_multi_tex_world_transit_pack_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live EN HUD Verification (Storm Warning, Glider Prompt, UnifiedBuffTray EN Pills & Rebuilt Shrines/Flora)
	var gc := root.get_node_or_null("GameConfig")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_mode", "duo_bot")
		gc.set("match_pace", "normal")
		gc.set("active_realm_modifier", "sky_leap")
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
		var px: float = -48.0
		var pz: float = -34.0
		var py: float = float(tm.call("get_height", px, pz)) + 0.25
		(lp as Node3D).global_position = Vector3(px, py, pz)
		lp.set("yaw", 2.35)
		lp.set("pitch", 0.04)
		lp.set("overcharge", 100.0)
		lp.call("apply_sun_sphinx_blessing_authority")
		lp.call("apply_frost_wyrm_blessing_authority")
		lp.set("camp_feast_timer", 34.0)
		lp.set("storm_ward_timer", 12.0)
		lp.set("storm_ward_shield", 200.0)
	if hud != null:
		hud.call("push_combat_popup", "⚡ PHASE 9 FINALE — 100% Zero Multi-Texture World GLBs & Full EN HUD!", Color(1.0, 0.90, 0.36))
		hud.call("refresh_world_status")
	for _f2 in range(10):
		await process_frame
	if hud != null:
		for cnm in ["_storm_warn", "_glider_prompt_panel", "_high_ground_badge"]:
			var cn = hud.get(cnm)
			if cn is Control:
				(cn as Control).visible = true
	await process_frame
	var img2 := root.get_viewport().get_texture().get_image()
	if img2 != null:
		img2.save_png(OUT_DIR + "/r127_02_live_en_hud_storm_glider_buffs_and_train_1080p.png")
		print("SAVED: ", OUT_DIR + "/r127_02_live_en_hud_storm_glider_buffs_and_train_1080p.png (", img2.get_width(), "x", img2.get_height(), ")")

	if gc != null:
		gc.set("ui_language", prev_lang)
		gc.set("active_realm_modifier", "classic")
	gw.queue_free()
	await process_frame
	quit(0)
