extends SceneTree

var _cfg: Node = null
var _net: Node = null
var _skin_applier: GDScript = null
var _terrain_math: GDScript = null


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var out_dir: String = OS.get_temp_dir().path_join("rcr_captures/r139_audit")
	DirAccess.make_dir_recursive_absolute(out_dir)
	print("[R139_AUDIT] Output dir: ", out_dir)

	_cfg = root.get_node("GameConfig")
	_net = root.get_node("NetworkManager")
	var sc_cfg_path: String = OS.get_environment("RCR_SETTINGS_PATH").strip_edges()
	if sc_cfg_path.is_empty():
		sc_cfg_path = "user://settings_audit_tmp.cfg"
	_cfg.set_settings_path(sc_cfg_path)
	_skin_applier = load("res://scripts/entities/skin_applier.gd") as GDScript
	_terrain_math = load("res://scripts/world/terrain_math.gd") as GDScript

	if not OS.has_environment("RCR_SILENT_RUN"):
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)

	var prev_career: int = int(_cfg.career_matches)

	await _capture_shot1_polished_bosses_and_landmarks(out_dir)
	await _capture_shot2_hud_gamepad_perks_and_sandbox(out_dir)
	await _capture_shot3_mainmenu_gamepad(out_dir)

	# Restore clean defaults & remove temporary audit config
	_cfg.career_matches = prev_career
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "class_default"
	_cfg.selected_skin = "royal_azure"
	_cfg.time_of_day = "morning"
	_cfg.sky_drop_entry_enabled = true
	_cfg.set_active_input_device("kbm")
	if _cfg.has_method("reset_gameplay_settings"):
		_cfg.call("reset_gameplay_settings", false)
	_cfg.save_settings(1.0, 1.0)
	_net.leave_game()
	if sc_cfg_path.ends_with("_tmp.cfg"):
		var abs_sc_cfg: String = ProjectSettings.globalize_path(sc_cfg_path)
		if FileAccess.file_exists(abs_sc_cfg):
			DirAccess.remove_absolute(abs_sc_cfg)
	_cfg.set_settings_path("")

	print("R139_AUDIT_ALL_DONE")
	quit(0)


func _create_studio_stage(size_px: Vector2i = Vector2i(1920, 1080)) -> Dictionary:
	var vp := SubViewport.new()
	vp.size = size_px
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X
	root.add_child(vp)

	var env := Environment.new()
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.32, 0.62, 0.90)
	smat.sky_horizon_color = Color(0.92, 0.90, 0.78)
	smat.ground_bottom_color = Color(0.30, 0.44, 0.28)
	smat.ground_horizon_color = Color(0.76, 0.84, 0.68)
	sky.sky_material = smat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.98, 0.94, 0.86)
	env.ambient_light_energy = 0.62
	env.ssao_enabled = true
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_hdr_threshold = 1.4
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.45
	sun.light_color = Color(1.0, 0.94, 0.82)
	sun.rotation_degrees = Vector3(-34.0, 32.0, 0.0)
	sun.shadow_enabled = true
	vp.add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.58
	fill.light_color = Color(0.72, 0.88, 1.0)
	fill.rotation_degrees = Vector3(-22.0, -54.0, 0.0)
	vp.add_child(fill)

	var rim := DirectionalLight3D.new()
	rim.light_energy = 0.65
	rim.light_color = Color(1.0, 0.88, 0.66)
	rim.rotation_degrees = Vector3(-20.0, -148.0, 0.0)
	vp.add_child(rim)

	var floor_mesh := CylinderMesh.new()
	floor_mesh.top_radius = 28.0
	floor_mesh.bottom_radius = 28.5
	floor_mesh.height = 0.4
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.46, 0.66, 0.40)
	fmat.roughness = 0.86
	floor_mesh.material = fmat
	var floor_mi := MeshInstance3D.new()
	floor_mi.mesh = floor_mesh
	floor_mi.position = Vector3(0.0, -0.2, 0.0)
	vp.add_child(floor_mi)

	var cam := Camera3D.new()
	cam.fov = 40.0
	vp.add_child(cam)

	var stage := Node3D.new()
	vp.add_child(stage)

	return {"vp": vp, "cam": cam, "stage": stage, "floor": floor_mi, "env": env}


func _clear_stage(stage: Node3D) -> void:
	for ch in stage.get_children():
		if _skin_applier != null and _skin_applier.has_method("_retain_node_materials"):
			_skin_applier._retain_node_materials(ch)
		stage.remove_child(ch)
		ch.queue_free()


func _place_glb_in_stage(path: String, stage: Node3D, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO, sc: float = 1.0) -> Node3D:
	if not ResourceLoader.exists(path):
		push_error("[R139_AUDIT] Missing GLB: " + path)
		return null
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("[R139_AUDIT] Failed to load GLB: " + path)
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees = rot_deg
	inst.scale = Vector3.ONE * sc
	stage.add_child(inst)
	return inst


func _capture_shot1_polished_bosses_and_landmarks(out_dir: String) -> void:
	var st: Dictionary = _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]

	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 9.6, 30.8), Vector3(0.0, 2.8, -0.8), Vector3.UP)

	var specs: Array[Dictionary] = [
		# Back row: ancient spirit canopy tree, arcane golem, magma colossus, sakura gazebo arch
		{"path": "res://assets/models/custom/ghibli_ancient_spirit_canopy_tree.glb", "pos": Vector3(-10.5, 0.0, -5.8), "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.58},
		{"path": "res://assets/models/custom/boss_arcane_golem.glb",                "pos": Vector3( -3.4, 0.0, -5.4), "rot": Vector3(0.0, 14.0, 0.0), "sc": 0.90},
		{"path": "res://assets/models/custom/ghibli_magma_colossus_boss.glb",       "pos": Vector3(  3.4, 0.0, -5.4), "rot": Vector3(0.0,-14.0, 0.0), "sc": 0.88},
		{"path": "res://assets/models/custom/sakura_gazebo_arch.glb",               "pos": Vector3( 10.2, 0.0, -5.4), "rot": Vector3(0.0,-20.0, 0.0), "sc": 0.76},
		# Front row: forest deer spirit, frost wyrm, sun sphinx, royal bounty board
		{"path": "res://assets/models/custom/boss_forest_deer_spirit.glb",          "pos": Vector3( -9.6, 0.0,  3.4), "rot": Vector3(0.0, 24.0, 0.0), "sc": 0.92},
		{"path": "res://assets/models/custom/boss_frost_wyrm.glb",                  "pos": Vector3( -3.4, 0.0,  3.8), "rot": Vector3(0.0, 12.0, 0.0), "sc": 0.88},
		{"path": "res://assets/models/custom/boss_sun_sphinx.glb",                  "pos": Vector3(  3.4, 0.0,  3.8), "rot": Vector3(0.0,-12.0, 0.0), "sc": 0.88},
		{"path": "res://assets/models/custom/royal_bounty_board.glb",               "pos": Vector3(  9.4, 0.0,  3.8), "rot": Vector3(0.0,-22.0, 0.0), "sc": 1.10},
	]
	for sp: Dictionary in specs:
		_place_glb_in_stage(String(sp["path"]), stage, sp["pos"] as Vector3, sp["rot"] as Vector3, float(sp["sc"]))

	for _f in range(10):
		await process_frame

	var p1: String = out_dir.path_join("r139_01_8_polished_bosses_and_landmarks_1080p.png")
	var img1: Image = vp.get_texture().get_image()
	img1.save_png(p1)
	print("[R139_AUDIT] Saved ", p1, " size=", img1.get_size())

	_clear_stage(stage)
	vp.queue_free()
	await process_frame


func _capture_shot2_hud_gamepad_perks_and_sandbox(out_dir: String) -> void:
	_cfg.career_matches = 0
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.bot_count = 0
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.set_ui_language("en", false)
	_cfg.ui_language = "en"
	_cfg.set_gamepad_glyph_style("xbox", false)
	_cfg.set_active_input_device("gamepad", 0)
	if _cfg.has_method("mark_gamepad_active"):
		_cfg.call("mark_gamepad_active", true)
	_net.start_solo(0)

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(12):
		await process_frame
	for _pf in range(3):
		await physics_frame

	var lp: Node3D = gw.get("local_player") as Node3D
	var hud: Node = gw.get("hud") as Node
	if is_instance_valid(lp):
		lp.set_physics_process(false)
		var stand_x: float = 5.2
		var stand_z: float = 18.8
		var gy: float = float(_terrain_math.get_height(stand_x, stand_z)) if _terrain_math != null else 4.0
		lp.global_position = Vector3(stand_x, gy + 0.05, stand_z)
		var cam_yaw: float = deg_to_rad(-18.0)
		lp.set("_cam_yaw", cam_yaw)
		lp.set("_cam_pitch", -0.10)
		var piv: Node3D = lp.get("_cam_pivot") as Node3D
		if piv != null:
			piv.rotation = Vector3(-0.10, cam_yaw, 0.0)
		var cam_lp: Camera3D = lp.get("_camera") as Camera3D
		if cam_lp != null:
			cam_lp.current = true
		if lp.has_method("grant_perk_point"):
			lp.call("grant_perk_point", "Cozy Tour")
		var choices: Array = lp.get("perk_choices") as Array
		if int(lp.get("perk_points")) <= 0 or choices.is_empty():
			lp.set("perk_points", 1)
			var fallback_choices: Array[String] = []
			for k in _cfg.MATCH_PERKS.keys():
				fallback_choices.append(String(k))
				if fallback_choices.size() >= 3:
					break
			lp.set("perk_choices", fallback_choices)

	if is_instance_valid(hud):
		if hud.has_method("set_sandbox_panel_collapsed"):
			hud.call("set_sandbox_panel_collapsed", false)
		if hud.has_method("_apply_core_ui_language"):
			hud.call("_apply_core_ui_language")
		if hud.has_method("_refresh_dynamic_keybinds"):
			hud.call("_refresh_dynamic_keybinds")
		if hud.has_method("_refresh_sandbox_localized_labels"):
			hud.call("_refresh_sandbox_localized_labels")
		if hud.has_method("_update_practice_sandbox_panel"):
			hud.call("_update_practice_sandbox_panel")
		if is_instance_valid(lp) and hud.has_method("refresh_player_stats"):
			hud.call("refresh_player_stats", lp)
		if hud.has_method("refresh_world_status"):
			hud.call("refresh_world_status")

	for _f2 in range(8):
		await process_frame

	if is_instance_valid(hud):
		var guide_p: Control = hud.get("_first_match_guide_panel") as Control
		var sb_p: Control = hud.get("_sandbox_panel") as Control
		var pk_p: Control = hud.get("_perk_draft_panel") as Control
		var pk_hdr: Label = hud.get("_perk_draft_hdr_lbl") as Label
		var pk_btns: Array = hud.get("_perk_draft_btns") as Array
		var pk_labels: Array[String] = []
		for b in pk_btns:
			if b is Button and (b as Button).visible:
				pk_labels.append((b as Button).text.split("\n")[0])
		print("[R139_AUDIT] SHOT2_VERIFY: guide_visible=%s sandbox_visible=%s perk_visible=%s perk_hdr='%s' perk_btns=%s" % [
			str(guide_p.visible if guide_p != null else null),
			str(sb_p.visible if sb_p != null else null),
			str(pk_p.visible if pk_p != null else null),
			pk_hdr.text if pk_hdr != null else "",
			JSON.stringify(pk_labels)
		])

	var p2: String = out_dir.path_join("r139_02_hud_gamepad_perks_and_sandbox_1080p.png")
	var img2: Image = root.get_texture().get_image()
	img2.save_png(p2)
	print("[R139_AUDIT] Saved ", p2, " size=", img2.get_size())

	gw.queue_free()
	await process_frame
	await process_frame


func _capture_shot3_mainmenu_gamepad(out_dir: String) -> void:
	_net.leave_game()
	_cfg.set_ui_language("en", false)
	_cfg.set_gamepad_glyph_style("xbox", false)
	_cfg.set_active_input_device("gamepad", 0)

	var mm: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm)
	for _f in range(10):
		await process_frame

	_cfg.set_active_input_device("gamepad", 0)
	if mm.has_method("select_lobby_tab"):
		mm.call("select_lobby_tab", "play", false)
	if mm.has_method("_on_input_device_changed"):
		mm.call("_on_input_device_changed", "gamepad")
	var cta_btn: Button = mm.get("_play_cta_btn") as Button
	if cta_btn != null and is_instance_valid(cta_btn):
		cta_btn.focus_mode = Control.FOCUS_ALL
		cta_btn.grab_focus()

	for _f2 in range(8):
		await process_frame

	var hint_lbl: Label = mm.get("_hint_lbl") as Label
	var gp_status: Label = mm.get("_gp_status_lbl") as Label
	print("[R139_AUDIT] SHOT3_VERIFY: gamepad_active=%s cta_focus=%s hint='%s' gp_status='%s'" % [
		str(_cfg.is_gamepad_active()),
		str(cta_btn.has_focus() if is_instance_valid(cta_btn) else false),
		hint_lbl.text if is_instance_valid(hint_lbl) else "",
		gp_status.text if is_instance_valid(gp_status) else ""
	])

	var p3: String = out_dir.path_join("r139_03_mainmenu_gamepad_1080p.png")
	var img3: Image = root.get_texture().get_image()
	img3.save_png(p3)
	print("[R139_AUDIT] Saved ", p3, " size=", img3.get_size())

	mm.queue_free()
	await process_frame
	await process_frame
