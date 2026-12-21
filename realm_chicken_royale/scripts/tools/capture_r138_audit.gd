extends Node

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"

func _ready() -> void:
	call_deferred("_run")

func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	await _capture_headgear_showcase()
	await _capture_alpine_vista_and_cozy_forge()
	print("R138_AUDIT_ALL_DONE")
	get_tree().quit()


func _capture_headgear_showcase() -> void:
	var stage := Node3D.new()
	stage.name = "R138HeadgearStage"
	get_tree().root.add_child(stage)

	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(0.76, 0.89, 0.96)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(0.96, 0.97, 1.0)
	e.ambient_light_energy = 0.78
	env.environment = e
	stage.add_child(env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-32.0, 24.0, 0.0)
	sun.light_energy = 1.25
	stage.add_child(sun)

	var cam := Camera3D.new()
	cam.fov = 26.0
	cam.current = true
	stage.add_child(cam)

	var combos := [
		["female", "starlight_witch_hat", "twin_braids", "mint_forest", "starlight_witch_hat"],
		["female", "clockwork_tophat", "twin_braids", "mint_forest", "clockwork_tophat"],
		["female", "witch_hat", "twin_braids", "mint_forest", "witch_hat"],
		["female", "marnie_ribbon_hat", "twin_braids", "mint_forest", "marnie_ribbon_hat"],
		["female", "meadow_straw_hat", "twin_braids", "mint_forest", "meadow_straw_hat"],
		["female", "baron_tophat", "twin_braids", "mint_forest", "baron_tophat"],
		["female", "cloud_halo_beret", "twin_braids", "mint_forest", "cloud_halo_beret"],
		["female", "totoro_leaf_hood", "twin_braids", "mint_forest", "totoro_leaf_hood"],
		["female", "sky_captain_cap", "twin_braids", "mint_forest", "sky_captain_cap"],
		["female", "harbor_sailor_cap", "twin_braids", "mint_forest", "harbor_sailor_cap"],
		["female", "frost_diadem", "twin_braids", "mint_forest", "frost_diadem"],
		["female", "calcifer_ember_crown", "twin_braids", "mint_forest", "calcifer_ember_crown"],
		["male", "starlight_witch_hat", "calcifer_spiky", "chestnut_brown", "male_spiky+starlight"],
		["male", "meadow_straw_hat", "pazu_short", "honey_blonde", "male_pazu+straw"],
	]
	var cols := 7
	var dx := 1.06
	var dy := 1.48
	for i in range(combos.size()):
		var sp: Array = combos[i]
		var row := i / cols
		var col := i % cols
		var x := (float(col) - float(cols - 1) * 0.5) * dx
		var y := (0.5 - float(row)) * dy - 1.32
		var built := SkinApplier.build_dressed_hero(sp[0], "assassin", "royal_knight", "royal_azure", false, "none", sp[1], sp[2], sp[3])
		var hero: Node3D = built["node"]
		if hero != null:
			hero.position = Vector3(x, y, -float(row) * 0.45)
			hero.rotation_degrees.y = 10.0 if (col % 2 == 0) else -10.0
			_hide_below_chest(hero)
			stage.add_child(hero)
		var lbl := Label3D.new()
		lbl.text = String(sp[4])
		lbl.font_size = 22
		lbl.pixel_size = 0.0031
		lbl.outline_size = 8
		lbl.modulate = Color(0.08, 0.10, 0.14)
		lbl.outline_modulate = Color(1.0, 1.0, 1.0)
		lbl.position = Vector3(x, y + 1.04, 0.35 - float(row) * 0.45)
		stage.add_child(lbl)

	cam.position = Vector3(0.0, 0.48, 9.6)
	cam.look_at(Vector3(0.0, 0.28, -0.2), Vector3.UP)
	for _f in range(5):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(OUT_DIR + "/r138_01_all_33_headgears_snug_fit_1080p.png")
	stage.queue_free()
	await get_tree().process_frame


func _capture_alpine_vista_and_cozy_forge() -> void:
	GameConfig.match_mode = "solo"
	GameConfig.match_pace = "explore"
	GameConfig.world_seed = 42
	GameConfig.time_of_day = "morning"
	GameConfig.sky_drop_entry_enabled = false
	GameConfig.selected_gender = "female"
	GameConfig.selected_headgear = "starlight_witch_hat"
	GameConfig.selected_hero_hair = "twin_braids"
	GameConfig.selected_hero_hair_color = "mint_forest"
	var gw := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	get_tree().root.add_child(gw)
	for _f in range(4):
		await get_tree().process_frame
	for _pf in range(3):
		await get_tree().physics_frame

	# Verify TreeMultiMeshGrid LOD & visibility_range_end!
	var tree_grid: Node = gw.world_builder.find_child("TreeMultiMeshGrid", true, false)
	var min_lod := 999.0
	var min_vre := 999.0
	var mm_cnt := 0
	if tree_grid != null:
		for ch in tree_grid.get_children():
			if ch is MultiMeshInstance3D:
				var mmi := ch as MultiMeshInstance3D
				mm_cnt += 1
				min_lod = minf(min_lod, mmi.lod_bias)
				min_vre = minf(min_vre, mmi.visibility_range_end)
	print("TREE_MM_VERIFY: count=%d min_lod=%.1f min_vre=%.1f" % [mm_cnt, min_lod, min_vre])

	# Shot 2: Alpine Snow Pines + Viaduct + Sky Clouds + Snow Mountains (exact User Image vista!)
	var lp: PlayerController = gw.local_player
	var cam2 := Camera3D.new()
	cam2.fov = 62.0
	cam2.far = 1800.0
	gw.add_child(cam2)
	cam2.current = true
	if gw.hud != null:
		gw.hud.visible = false
	# Position right near the NE-NW Alpine/Caldera border looking across Frostpeak pines, viaduct, clouds & snowy peaks!
	var cam_pos := Vector3(-18.0, TerrainMath.get_height(-18.0, -185.0) + 14.0, -185.0)
	cam2.position = cam_pos
	cam2.look_at(Vector3(-195.0, TerrainMath.get_height(-195.0, -230.0) + 18.0, -230.0), Vector3.UP)
	for _f2 in range(6):
		await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(OUT_DIR + "/r138_02_alpine_snow_pines_clouds_and_mountains_1080p.png")

	# Shot 3: Live Cozy Tour Timber Forge + REAL KEY_E press opening ForgeUI!
	cam2.current = false
	cam2.queue_free()
	if gw.hud != null:
		gw.hud.visible = true
	if lp._camera != null:
		lp._camera.current = true
	var timber_forge: ForgeStation = gw.world_builder.forges[0]
	for f in gw.world_builder.forges:
		if "Timber" in f.forge_name:
			timber_forge = f
			break
	lp.global_position = timber_forge.global_position + Vector3(0.0, 0.25, 2.8)
	lp.shards = 250
	lp._cam_yaw = 0.0
	lp._cam_pitch = -0.26
	lp._update_interaction_scanner()
	for _f3 in range(3):
		await get_tree().process_frame

	var closed_seen := [false]
	gw.forge_ui.closed.connect(func(): closed_seen[0] = true)
	var ev := InputEventKey.new()
	ev.physical_keycode = KEY_E
	ev.keycode = KEY_E
	ev.pressed = true
	get_tree().root.push_input(ev)
	for _f4 in range(5):
		await get_tree().process_frame
	print("COZY_KEY_E_OPEN_VERIFY: forge=%s forge_ui.visible=%s closed_same_frame=%s ui_blocked=%s" % [
		timber_forge.forge_name, str(gw.forge_ui.visible), str(closed_seen[0]), str(lp._ui_blocked)
	])
	get_viewport().get_texture().get_image().save_png(OUT_DIR + "/r138_03_cozy_tour_forge_interact_e_1080p.png")

	# Verify pressing E on next frame closes ForgeUI cleanly!
	var ev_c := InputEventKey.new()
	ev_c.physical_keycode = KEY_E
	ev_c.keycode = KEY_E
	ev_c.pressed = true
	get_tree().root.push_input(ev_c)
	await get_tree().process_frame
	print("COZY_KEY_E_CLOSE_VERIFY: forge_ui.visible=%s closed_fired=%s ui_blocked=%s" % [
		str(gw.forge_ui.visible), str(closed_seen[0]), str(lp._ui_blocked)
	])

	gw.queue_free()
	await get_tree().process_frame


func _hide_below_chest(n: Node) -> void:
	if n is MeshInstance3D:
		var nm := n.name.to_lower()
		if "boot" in nm or "leg" in nm or "skirt" in nm or "pelvis" in nm or "thigh" in nm or "shoe" in nm or "pants" in nm or "cape" in nm:
			(n as MeshInstance3D).visible = false
	for ch in n.get_children():
		_hide_below_chest(ch)
