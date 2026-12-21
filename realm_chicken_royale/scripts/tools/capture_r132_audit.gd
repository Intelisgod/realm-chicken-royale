extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R132StudioStage"
	root.add_child(stage)

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.24, 0.54, 0.86)
	smat.sky_horizon_color = Color(0.76, 0.88, 0.96)
	smat.ground_bottom_color = Color(0.28, 0.44, 0.24)
	smat.ground_horizon_color = Color(0.62, 0.78, 0.64)
	sky.sky_material = smat
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.90
	env.glow_enabled = true
	env.glow_intensity = 0.28
	var we := WorldEnvironment.new()
	we.environment = env
	stage.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.65
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-34.0, 34.0, 0.0)
	stage.add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.48
	fill.light_color = Color(0.78, 0.88, 1.0)
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-18.0, -145.0, 0.0)
	stage.add_child(fill)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(320.0, 320.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.32, 0.52, 0.27)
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


func _place_glb(stage: Node3D, path: String, pos: Vector3, rot_y: float, sc: float = 1.0) -> Node3D:
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("Failed to load " + path)
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees.y = rot_y
	inst.scale = Vector3.ONE * sc
	stage.add_child(inst)
	return inst


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	var mode := OS.get_environment("RCR_R132_MODE").strip_edges().to_lower()
	if mode == "720p_125":
		await _run_720p_125_audit()
		quit(0)
		return

	# Shot 1: All 10 Planar-Polished Enterables (17/17 Complete!) in Studio Daylight
	var st1 := _make_studio_stage()
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_boathouse.glb",          Vector3(-24.0, 0.0, -12.0),  20.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_harbor_lighthouse.glb",  Vector3(-12.0, 0.0, -15.0),  12.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_spirit_greenhouse.glb",  Vector3(  0.0, 0.0, -16.0),   0.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_desert_tea_inn.glb",     Vector3( 12.0, 0.0, -15.0), -12.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_bathhouse_pavilion.glb", Vector3( 24.0, 0.0, -12.0), -20.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_kodama_treehouse.glb",   Vector3(-21.0, 0.0,   4.0),  18.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_kiki_bakery.glb",        Vector3(-10.5, 0.0,   5.0),   8.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_inn.glb",                Vector3(  0.0, 0.0,   5.0),   0.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_chalet.glb",             Vector3( 10.5, 0.0,   5.0),  -8.0)
	_place_glb(st1, "res://assets/models/custom/ghibli_enterable_adobe_bazaar.glb",       Vector3( 21.0, 0.0,   4.0), -18.0)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 15.5, 36.0), Vector3(0.0, 3.6, -4.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r132_01_final_10_enterables_planar_polish_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live EN Mode — ForgeUI Tab 2 (Spirit Scrolls desc_en + Build Harmony Match + Endgame Sinks) + Theme Font HUD
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
		gc.set("ui_language", "en")
		gc.set("match_mode", "solo_br")
		gc.set("match_pace", "explore")
		gc.set("sky_drop_entry_enabled", false)
		gc.call("set_ui_scale", 1.0, false)
	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _i in range(18):
		await process_frame
	if gw.local_player != null:
		gw.local_player.shards = 240
		gw.local_player.class_id = "mage"
		gw.local_player.rune_id = "phoenix_feather"
		gw.local_player.weapon_rarity = 3
	if gw.hud != null and gw.hud.has_method("on_elemental_reaction_confirm"):
		gw.hud.call("on_elemental_reaction_confirm", "blazing_cyclone", "Rival Mage", 215.0)
	if gw.forge_ui != null and gw.world_builder != null and not gw.world_builder.forges.is_empty():
		gw.forge_ui.open_forge(gw.world_builder.forges[0], gw.local_player, false)
		gw.forge_ui.select_forge_tab("scrolls", false)
		gw.forge_ui._refresh()
	await _save_vp(OUT_DIR + "/r132_02_en_forge_scrolls_and_live_hud_typography_1080p.png")
	gw.queue_free()
	await process_frame
	quit(0)


func _run_720p_125_audit() -> void:
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
		gc.set("ui_language", "en")
		gc.set("match_mode", "solo_br")
		gc.set("match_pace", "standard")
		gc.set("bot_count", 6)
		gc.set("sky_drop_entry_enabled", false)
		gc.call("set_ui_scale", 1.25, false)
	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _i in range(18):
		await process_frame
	if gw.local_player != null:
		gw.local_player.shards = 180
		if gw.local_player.has_method("grant_perk_point"):
			gw.local_player.call("grant_perk_point", "R132 720p Audit")
	if gw.hud != null:
		if gw.hud.has_method("on_elemental_reaction_confirm"):
			gw.hud.call("on_elemental_reaction_confirm", "glacial_shatter", "Bot", 160.0)
		var vp_sz: Vector2 = root.get_viewport().get_visible_rect().size
		print("[R132-720P-125] viewport=", vp_sz, " ui_scale=", gc.get("ui_scale") if gc != null else 1.0, " content_scale_factor=", root.content_scale_factor)
		# Capture Live 5-Cluster HUD + Perk Prompt at 720p @ 125%
		await _save_vp(OUT_DIR + "/r132_03_audit_720p_ui_scale_125_live_hud.png")
		# Check Pause Modal & Map Overlay bounding rects at 720p @ 125%
		gw.hud.set_pause_open(true)
		for _j in range(4):
			await process_frame
		if gw.hud._pause_overlay != null:
			var p_card := gw.hud._pause_overlay.find_child("PauseCard", true, false) as Control
			if p_card == null:
				for ch in gw.hud._pause_overlay.get_children():
					if ch is CenterContainer and ch.get_child_count() > 0:
						p_card = ch.get_child(0) as Control
						break
			if p_card != null:
				var pr := p_card.get_global_rect()
				print("[R132-720P-125] PauseModal rect=", pr, " fits_vp=", (pr.position.x >= -1.0 and pr.position.y >= -1.0 and pr.end.x <= vp_sz.x + 1.0 and pr.end.y <= vp_sz.y + 1.0))
		await _save_vp(OUT_DIR + "/r132_04_audit_720p_ui_scale_125_pause_modal.png")
		gw.hud.set_pause_open(false)
	if gc != null:
		gc.call("set_ui_scale", 1.0, false)
	gw.queue_free()
	await process_frame
