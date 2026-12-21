extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R136StudioStage"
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
	env.ambient_light_energy = 0.92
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
	fill.light_energy = 0.50
	fill.light_color = Color(0.78, 0.88, 1.0)
	fill.shadow_enabled = false
	fill.rotation_degrees = Vector3(-18.0, -145.0, 0.0)
	stage.add_child(fill)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(360.0, 360.0)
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

	# Shot 1: 8 Iconic Archway, Chalet, Vault, Stone Bridge & Monument GLBs Planar Polish
	var st1 := _make_studio_stage()
	# Back row (arches, chalet, greenhouse & stone bridge)
	_place_glb(st1, "res://assets/models/custom/ghibli_spirit_bathhouse_arch.glb", Vector3(-18.5, 0.0, -12.0),  16.0, 0.90)
	_place_glb(st1, "res://assets/models/custom/ghibli_alpine_snow_chalet.glb",    Vector3( -6.5, 0.0, -12.5),  10.0, 0.92)
	_place_glb(st1, "res://assets/models/custom/ghibli_herb_greenhouse.glb",       Vector3(  6.5, 0.0, -12.0), -10.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/fantasy_stone_arch_bridge.glb",    Vector3( 20.5, 0.4, -12.5), -24.0, 0.65)
	# Front row (stone arch, cursed vault, starfall meteor core & victory trophy pedestal)
	_place_glb(st1, "res://assets/models/custom/fantasy_stone_arch.glb",           Vector3(-15.0, 0.0,   2.0),  18.0, 0.85)
	_place_glb(st1, "res://assets/models/custom/cursed_golden_vault.glb",          Vector3( -4.5, 0.0,   3.5),   8.0, 1.15)
	_place_glb(st1, "res://assets/models/custom/starfall_meteor_core.glb",         Vector3(  5.5, 0.0,   3.5), -10.0, 1.10)
	_place_glb(st1, "res://assets/models/custom/victory_trophy_pedestal.glb",      Vector3( 16.0, 0.0,   3.0), -18.0, 1.10)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.5, 9.8, 31.5), Vector3(0.5, 4.2, -4.5), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r136_01_8_arches_chalets_vaults_and_bridges_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live 25P Solo BR Showcase — Single-Pass SkinApplier + Shared Overhead Bars + Single-Pass Finalize
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
		if gc.has_method("clear_runtime_terrain_cache"):
			gc.call("clear_runtime_terrain_cache")
		if gc.has_method("clear_runtime_flora_cache"):
			gc.call("clear_runtime_flora_cache")
		if gc.has_method("clear_runtime_material_cache"):
			gc.call("clear_runtime_material_cache")
		gc.set("match_mode", "solo")
		gc.set("match_pace", "standard")
		gc.set("bot_count", 24)
		gc.set("time_of_day", "morning")
		gc.set("world_seed", 424242)
		gc.set("ui_language", "en")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var t0 := Time.get_ticks_msec()
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _k in range(8):
		await process_frame
	var cold_ms := Time.get_ticks_msec() - t0
	var wb: Node = gw.get("world_builder") as Node
	var mat_cache_n: int = (gc.get("runtime_material_cache") as Dictionary).size() if gc != null else 0
	if wb != null:
		print("R136_25P_COLD_MS=", cold_ms, " MAT_CACHE=", mat_cache_n, " MA_BEF=", wb.get("sky_label3d_total_before_ma"), " MA_AFT=", wb.get("sky_label3d_visible_after_ma"), " OMNI_FADE=", wb.get("omni_fade_configured_count"), " STAGES=", JSON.stringify(wb.get("last_build_stage_ms")))

	# Line up 6 diverse bots clearly in the open southern Crown Plaza courtyard (unobstructed by central statue!)
	var combatants: Dictionary = gw.get("combatants") as Dictionary
	var lp: Node3D = gw.get("local_player") as Node3D
	if lp != null:
		lp.global_position = Vector3(0.0, 6.6, 26.0)
		var slot_x := [-5.0, -3.0, -1.0, 1.0, 3.0, 5.0]
		var bi := 0
		for cid in combatants.keys():
			if int(cid) == 1:
				continue
			var b: Node3D = combatants[cid] as Node3D
			if b != null and bi < slot_x.size():
				b.set_physics_process(false)
				b.global_position = Vector3(slot_x[bi], 6.55, 18.0)
				b.rotation_degrees.y = 0.0
				var vpiv: Node3D = b.get("_visual_pivot") as Node3D
				if vpiv != null:
					vpiv.visible = true
				if bi == 5 and b.has_method("_refresh_state_visuals"):
					b.set("life_state", 2) # Chicken state to showcase orange shared bar material swap!
					b.call("_refresh_state_visuals")
				if b.has_method("_refresh_overhead_ui"):
					b.call("_refresh_overhead_ui")
				bi += 1
		var cam2 := Camera3D.new()
		cam2.fov = 46.0
		gw.add_child(cam2)
		cam2.look_at_from_position(Vector3(0.0, 9.0, 27.5), Vector3(0.0, 7.8, 18.0), Vector3.UP)
		cam2.current = true
		await _save_vp(OUT_DIR + "/r136_02_25p_single_pass_skins_and_shared_bars_1080p.png")

	gw.queue_free()
	await process_frame
	await process_frame
	quit(0)
