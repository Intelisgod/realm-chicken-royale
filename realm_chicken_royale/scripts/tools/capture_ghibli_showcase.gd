extends SceneTree

var OUT_DIR: String = OS.get_temp_dir().path_join("rcr_captures/showcase")
var MODELS_DIR: String = ""
var VFX_DIR: String = ""
var _cfg: Node = null
var _net: Node = null
var _skin_applier: GDScript = null
var _terrain_math: GDScript = null


func _initialize() -> void:
	MODELS_DIR = OUT_DIR.path_join("models")
	VFX_DIR = OUT_DIR.path_join("vfx")
	DirAccess.make_dir_recursive_absolute(MODELS_DIR)
	DirAccess.make_dir_recursive_absolute(VFX_DIR)
	DirAccess.make_dir_recursive_absolute(OUT_DIR.path_join("ui_1280x720"))
	DirAccess.make_dir_recursive_absolute(OUT_DIR.path_join("ui_1920x1080"))
	call_deferred("_run")


func _run() -> void:
	await process_frame
	print("[SHOWCASE] Output dir: ", OUT_DIR)
	_cfg = root.get_node("GameConfig")
	_net = root.get_node("NetworkManager")
	var sc_cfg_path: String = OS.get_environment("RCR_SETTINGS_PATH").strip_edges()
	if sc_cfg_path.is_empty():
		sc_cfg_path = "user://settings_showcase_tmp.cfg"
	_cfg.set_settings_path(sc_cfg_path)
	_skin_applier = load("res://scripts/entities/skin_applier.gd") as GDScript
	_terrain_math = load("res://scripts/world/terrain_math.gd") as GDScript
	if not OS.has_environment("RCR_SILENT_RUN"):
		DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_BORDERLESS, true)

	if OS.get_environment("RCR_SHOWCASE_R107_MODE") == "1080":
		await _capture_r107_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R106_MODE") == "1080":
		await _capture_r106_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R105_MODE") == "1080":
		await _capture_r105_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R104_MODE") == "1080":
		await _capture_r104_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R103_MODE") == "1080":
		await _capture_r103_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R102_MODE") == "1080":
		await _capture_r102_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R101_MODE") == "1080":
		await _capture_r101_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R100_MODE") == "1080":
		await _capture_r100_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R99_MODE") == "1080":
		await _capture_r99_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R98_MODE") == "1080":
		await _capture_r98_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R97_MODE") == "1080":
		await _capture_r97_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R96_MODE") == "1080":
		await _capture_r96_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R95_MODE") == "1080":
		await _capture_r95_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R94_MODE") == "1080":
		await _capture_r94_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R93_MODE") == "1080":
		await _capture_r93_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_PHASE4_MODE") == "1080":
		await _capture_phase4_finale_1080()
	elif OS.get_environment("RCR_SHOWCASE_R88_MODE") == "1080":
		await _capture_r88_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R87_MODE") == "1080":
		await _capture_r87_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_SKIN_TONES_MODE") == "1080":
		await _capture_skin_tones_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R86_MODE") == "1080":
		await _capture_r86_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R85_MODE") == "1080":
		await _capture_r85_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R84_MODE") == "1080":
		await _capture_r84_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R83_MODE") == "1080":
		await _capture_r83_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R82_MODE") == "1080":
		await _capture_r82_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R81_MODE") == "1080":
		await _capture_r81_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R80_MODE") == "1080":
		await _capture_r80_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R70_MODE") == "1080":
		await _capture_r70_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R69_MODE") == "1080":
		await _capture_r69_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R68_MODE") == "1080":
		await _capture_r68_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R67_MODE") == "1080":
		await _capture_r67_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R66_MODE") == "1080":
		await _capture_r66_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R65_MODE") == "1080":
		await _capture_r65_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R64_MODE") == "1080":
		await _capture_r64_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R63_MODE") == "1080":
		await _capture_r63_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R62_MODE") == "1080":
		await _capture_r62_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R61_MODE") == "1080":
		await _capture_r61_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R60_MODE") == "1080":
		await _capture_r60_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R59_MODE") == "1080":
		await _capture_r59_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R58_MODE") == "1080":
		await _capture_r58_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R57_MODE") == "1080":
		await _capture_r57_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_HAIR_MODE") == "1080":
		await _capture_hair_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R56_MODE") == "1080":
		await _capture_r56_showcase_1080()
	elif OS.get_environment("RCR_SHOWCASE_R56_MODE") == "720":
		await _capture_r56_showcase_720()
	elif OS.get_environment("RCR_SHOWCASE_UI_1080_ONLY") == "1":
		await _capture_ui_suite(1920, 1080)
	elif OS.get_environment("RCR_SHOWCASE_UI_BOTH_ONLY") == "1":
		await _capture_ui_suite(1280, 720)
		await _capture_ui_suite(1920, 1080)
	else:
		await _capture_model_galleries()
		await _capture_vfx_showcase()
		await _capture_ui_suite(1280, 720)
		await _capture_ui_suite(1920, 1080)
		await _capture_r56_showcase_1080()
		await _capture_r56_showcase_720()

	# Restore clean defaults
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "class_default"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_mount_skin = "royal_chestnut"
	_cfg.solo_duo_partner = false
	_cfg.time_of_day = "morning"
	if _cfg.has_method("reset_gameplay_settings"):
		_cfg.call("reset_gameplay_settings", false)
	_cfg.save_settings(1.0, 1.0)
	_net.leave_game()
	if sc_cfg_path.ends_with("_tmp.cfg"):
		var abs_sc_cfg := ProjectSettings.globalize_path(sc_cfg_path)
		if FileAccess.file_exists(abs_sc_cfg):
			DirAccess.remove_absolute(abs_sc_cfg)
	_cfg.set_settings_path("")

	print("[SHOWCASE] ALL CAPTURES COMPLETE!")
	quit(0)


func _create_studio_stage(size_px: Vector2i = Vector2i(1440, 820)) -> Dictionary:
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
	floor_mesh.top_radius = 18.0
	floor_mesh.bottom_radius = 18.5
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
	cam.fov = 34.0
	vp.add_child(cam)

	var stage := Node3D.new()
	vp.add_child(stage)

	return {"vp": vp, "cam": cam, "stage": stage, "floor": floor_mi, "env": env}


func _clear_stage(stage: Node3D) -> void:
	for ch in stage.get_children():
		_skin_applier._retain_node_materials(ch)
		stage.remove_child(ch)
		ch.queue_free()


func _play_clip(node: Node, names: Array, adv: float) -> void:
	var ap := _skin_applier._find_anim_player(node) as AnimationPlayer
	if ap == null:
		return
	for nm in names:
		if ap.has_animation(String(nm)):
			ap.play(String(nm))
			ap.advance(adv)
			return


func _place_glb_in_stage(path: String, stage: Node3D, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO, sc: float = 1.0) -> Node3D:
	if not ResourceLoader.exists(path):
		return null
	var ps := load(path) as PackedScene
	if ps == null:
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees = rot_deg
	inst.scale = Vector3.ONE * sc
	stage.add_child(inst)
	return inst


func _capture_model_galleries() -> void:
	var st := _create_studio_stage(Vector2i(1440, 820))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	var floor_mi: MeshInstance3D = st["floor"]

	# 1. All 8 heroes_female/*.glb (staggered 2 rows of 4 across unobstructed X lanes so every heroine is clearly visible)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 3.15, 11.6), Vector3(0.0, 1.15, 0.0), Vector3.UP)
	var fem_specs := [
		{"outfit": "royal_heroine", "cls": "warrior", "skin": "royal_azure", "back": "seraph_wings", "hg": "elven_crown", "x": -3.15, "y": 0.0, "z": 1.2, "rot": 18.0},
		{"outfit": "valkyrie", "cls": "warrior", "skin": "crimson_valkyrie", "back": "royal_aegis_shield", "hg": "valkyrie_circlet", "x": -0.75, "y": 0.0, "z": 1.2, "rot": 160.0},
		{"outfit": "sorceress", "cls": "mage", "skin": "midnight_witch", "back": "arcane_halo", "hg": "witch_hat", "x": 1.55, "y": 0.0, "z": 1.2, "rot": -14.0},
		{"outfit": "royal_gown", "cls": "mage", "skin": "sakura_empress", "back": "butterfly_wings", "hg": "sakura_tiara", "x": 3.95, "y": 0.0, "z": 1.2, "rot": -20.0},
		{"outfit": "ranger", "cls": "hunter", "skin": "emerald_elf", "back": "fairy_leaf_wings", "hg": "ranger_hood", "x": -4.25, "y": 0.18, "z": -1.35, "rot": 18.0},
		{"outfit": "shadow", "cls": "assassin", "skin": "obsidian_gold", "back": "dual_katana", "hg": "royal_cat_ears", "x": -1.95, "y": 0.18, "z": -1.35, "rot": 152.0},
		{"outfit": "vanguard", "cls": "assassin", "skin": "solar_paladin", "back": "phoenix_wings", "hg": "celestial_helm", "x": 0.45, "y": 0.18, "z": -1.35, "rot": -12.0},
		{"outfit": "starlight", "cls": "hunter", "skin": "ocean_sovereign", "back": "starlight_mantle", "hg": "royal_crystal_diadem", "x": 2.85, "y": 0.18, "z": -1.35, "rot": -18.0},
	]
	for sp in fem_specs:
		var b: Dictionary = _skin_applier.build_dressed_hero("female", String(sp["cls"]), String(sp["outfit"]), String(sp["skin"]), true, String(sp["back"]), String(sp["hg"]))
		if b["node"] != null:
			var hn := b["node"] as Node3D
			_skin_applier.swap_weapon_model_tier(hn, String(sp["cls"]), 3)
			hn.position = Vector3(float(sp["x"]), float(sp["y"]), float(sp["z"]))
			hn.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
			stage.add_child(hn)
			_play_clip(hn, ["Idle_Axe", "Idle_Staff", "Idle_Rifle", "Idle_Bow", "Idle"], 0.16)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("01_heroes_female_all8.png"))
	_clear_stage(stage)
	await process_frame

	# 2. All 7 heroes_male/*.glb (staggered 3 front + 4 back across unobstructed X lanes)
	cam.look_at_from_position(Vector3(0.0, 3.10, 11.2), Vector3(0.0, 1.15, 0.0), Vector3.UP)
	var male_specs := [
		{"outfit": "royal_hero", "cls": "warrior", "skin": "royal_azure", "back": "seraph_wings", "hg": "dragon_crown", "x": -2.55, "y": 0.0, "z": 1.2, "rot": 16.0},
		{"outfit": "paladin", "cls": "warrior", "skin": "moonlight_paladin", "back": "royal_aegis_shield", "hg": "celestial_helm", "x": 0.0, "y": 0.0, "z": 1.2, "rot": 156.0},
		{"outfit": "king", "cls": "mage", "skin": "autumn_monarch", "back": "phoenix_wings", "hg": "phoenix_crown", "x": 2.55, "y": 0.0, "z": 1.2, "rot": -16.0},
		{"outfit": "ranger", "cls": "hunter", "skin": "emerald_elf", "back": "chicken_backpack", "hg": "ranger_hood", "x": -3.75, "y": 0.18, "z": -1.3, "rot": 148.0},
		{"outfit": "shadow", "cls": "assassin", "skin": "obsidian_gold", "back": "dual_katana", "hg": "none", "x": -1.25, "y": 0.18, "z": -1.3, "rot": 18.0},
		{"outfit": "royal_suit", "cls": "assassin", "skin": "kitsune_shrine", "back": "starlight_mantle", "hg": "royal_cat_ears", "x": 1.25, "y": 0.18, "z": -1.3, "rot": -10.0},
		{"outfit": "tactical", "cls": "hunter", "skin": "frost_queen", "back": "arcane_halo", "hg": "frost_diadem", "x": 3.75, "y": 0.18, "z": -1.3, "rot": -18.0},
	]
	for sp in male_specs:
		var b: Dictionary = _skin_applier.build_dressed_hero("male", String(sp["cls"]), String(sp["outfit"]), String(sp["skin"]), true, String(sp["back"]), String(sp["hg"]))
		if b["node"] != null:
			var hn := b["node"] as Node3D
			_skin_applier.swap_weapon_model_tier(hn, String(sp["cls"]), 3)
			hn.position = Vector3(float(sp["x"]), float(sp["y"]), float(sp["z"]))
			hn.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
			stage.add_child(hn)
			_play_clip(hn, ["Idle_Axe", "Idle_Staff", "Idle_Rifle", "Idle_Bow", "Idle"], 0.16)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("02_heroes_male_all7.png"))
	_clear_stage(stage)
	await process_frame

	# 3. All 4 characters/*.glb (Barbarian, Knight, Mage, Rogue_Hooded)
	cam.look_at_from_position(Vector3(0.0, 1.55, 6.2), Vector3(0.0, 0.95, 0.0), Vector3.UP)
	var char_specs := [
		{"file": "Barbarian.glb", "cls": "warrior", "skin": "crimson_valkyrie", "back": "dragon_wings", "hg": "dragon_crown", "x": -2.1, "rot": 18.0},
		{"file": "Knight.glb", "cls": "warrior", "skin": "royal_azure", "back": "royal_aegis_shield", "hg": "celestial_helm", "x": -0.7, "rot": 152.0},
		{"file": "Mage.glb", "cls": "mage", "skin": "arcane_amethyst", "back": "arcane_halo", "hg": "witch_hat", "x": 0.7, "rot": -12.0},
		{"file": "Rogue_Hooded.glb", "cls": "assassin", "skin": "emerald_elf", "back": "dual_katana", "hg": "ranger_hood", "x": 2.1, "rot": -20.0},
	]
	for sp in char_specs:
		var cpath := "res://assets/models/characters/" + String(sp["file"])
		var ci := _place_glb_in_stage(cpath, stage, Vector3(float(sp["x"]), 0.0, 0.0), Vector3(0.0, float(sp["rot"]), 0.0), 1.0)
		if ci != null:
			var csk := _skin_applier._find_skeleton(ci) as Skeleton3D
			if csk != null:
				var cdef: Dictionary = _cfg.CLASSES[String(sp["cls"])]
				_skin_applier._attach_weapon(csk, String(cdef["weapon_model"]), String(sp["cls"]), false, 1.0, true)
				_skin_applier._attach_back_accessory(ci, csk, String(sp["back"]), "male", true)
				_skin_applier._attach_headgear(ci, csk, String(sp["hg"]), "male", true)
			_skin_applier.apply_skin(ci, String(sp["skin"]))
			_play_clip(ci, ["Idle_Axe", "Idle_Staff", "Idle_Rifle", "Idle"], 0.16)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("03_characters_legacy4.png"))
	_clear_stage(stage)
	await process_frame

	# 4. Mounts (Horse.glb, Horse_White.glb, Pegasus wings, Unicorn horn, full armor + mounted riders)
	cam.look_at_from_position(Vector3(0.0, 2.25, 8.6), Vector3(0.0, 1.15, 0.0), Vector3.UP)
	var mount_specs := [
		{"mskin": "royal_chestnut", "skin": "royal_azure", "x": -2.8, "rot": 34.0, "rider": false},
		{"mskin": "silver_unicorn", "skin": "frost_queen", "x": -0.95, "rot": 28.0, "rider": false},
		{"mskin": "golden_pegasus", "skin": "solar_paladin", "x": 0.95, "rot": -28.0, "rider": true, "gender": "female"},
		{"mskin": "celestial_pegasus", "skin": "moonlight_paladin", "x": 2.8, "rot": -36.0, "rider": true, "gender": "male"},
	]
	for sp in mount_specs:
		var mdef: Dictionary = _cfg.MOUNT_SKINS[String(sp["mskin"])]
		var h_inst := _place_glb_in_stage(String(mdef["horse_model"]), stage, Vector3(float(sp["x"]), 0.0, 0.0), Vector3(0.0, float(sp["rot"]), 0.0), 0.46)
		if h_inst != null:
			_skin_applier.equip_warhorse_armor(h_inst, String(sp["skin"]), String(sp["mskin"]))
			_play_clip(h_inst, ["AnimalArmature|Idle"], 0.15)
			if bool(sp.get("rider", false)):
				var rb: Dictionary = _skin_applier.build_dressed_hero(String(sp["gender"]), "warrior", "class_default", String(sp["skin"]), true, "none", "elven_crown")
				if rb["node"] != null:
					var rider := rb["node"] as Node3D
					rider.position = Vector3(float(sp["x"]), 1.18, 0.02)
					rider.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
					stage.add_child(rider)
					_play_clip(rider, ["Sit_Chair_Idle", "Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("04_mounts_and_riders.png"))
	_clear_stage(stage)
	await process_frame

	# 5. Royal Chicken: Normal + Bruised (levels 1, 2, 3 with plasters & dizzy stars) + representative chicken hats
	cam.look_at_from_position(Vector3(0.0, 1.85, 7.6), Vector3(0.0, 0.85, 0.0), Vector3.UP)
	var ch_ps := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps != null:
		var ch_specs := [
			{"skin": "blue_royal", "hat": "crown", "bruise": 0, "x": -2.7, "z": 0.9, "rot": 20.0},
			{"skin": "blue_royal", "hat": "wizard", "bruise": 1, "x": -0.9, "z": 0.9, "rot": 12.0},
			{"skin": "sakura_chick", "hat": "frog_hood", "bruise": 2, "x": 0.9, "z": 0.9, "rot": -12.0},
			{"skin": "golden_chick", "hat": "rose_beret", "bruise": 3, "x": 2.7, "z": 0.9, "rot": -20.0},
			{"skin": "emerald_chick", "hat": "flower_crown", "bruise": 0, "x": -2.7, "z": -1.1, "rot": 18.0},
			{"skin": "snow_angel", "hat": "angel_halo", "bruise": 0, "x": -0.9, "z": -1.1, "rot": 8.0},
			{"skin": "starlight_indigo", "hat": "kitsune_ears", "bruise": 2, "x": 0.9, "z": -1.1, "rot": -8.0},
			{"skin": "crimson_phoenix", "hat": "dragon_helm", "bruise": 3, "x": 2.7, "z": -1.1, "rot": -18.0},
		]
		var prev_z: Array[int] = []
		for idx in range(ch_specs.size()):
			var sp: Dictionary = ch_specs[idx]
			var ci := ch_ps.instantiate() as Node3D
			ci.position = Vector3(float(sp["x"]), 0.0, float(sp["z"]))
			ci.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
			_skin_applier.apply_chicken_style(ci, String(sp["skin"]), String(sp["hat"]))
			if int(sp["bruise"]) > 0:
				prev_z = _skin_applier.apply_chicken_bruises(ci, String(sp["skin"]), int(sp["bruise"]), 1000 + idx * 777, prev_z)
			stage.add_child(ci)
			_play_clip(ci, ["Idle"], 0.15 * float(idx))
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("05_chicken_normal_bruised_hats.png"))
	_clear_stage(stage)
	await process_frame

	# 5b. Round 33 Studio Ghibli Cosmetics Showcase (Straw Hat, Kiki Red Bow, Traveler Satchel, Mushroom Cap & Chicken Straw Sunhat)
	cam.fov = 33.0
	cam.look_at_from_position(Vector3(0.15, 1.85, 7.6), Vector3(0.15, 0.90, 0.0), Vector3.UP)
	var r33_h1: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "ranger", "sylvan_fae", true, "ghibli_satchel", "meadow_straw_hat")
	if r33_h1["node"] != null:
		var hn1 := r33_h1["node"] as Node3D
		hn1.position = Vector3(-2.35, 0.0, 0.35)
		hn1.rotation_degrees = Vector3(0.0, 22.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.35)
	var r33_h2: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sorceress", "midnight_witch", true, "ghibli_satchel", "kiki_red_bow")
	if r33_h2["node"] != null:
		var hn2 := r33_h2["node"] as Node3D
		hn2.position = Vector3(-0.90, 0.0, 0.35)
		hn2.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Idle_Staff", "Idle"], 0.12)
	var r33_h3: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "royal_hero", "royal_azure", true, "ghibli_satchel", "kiki_red_bow")
	if r33_h3["node"] != null:
		var hn3 := r33_h3["node"] as Node3D
		hn3.position = Vector3(0.50, 0.0, 0.35)
		hn3.rotation_degrees = Vector3(0.0, -16.0, 0.0)
		stage.add_child(hn3)
		_play_clip(hn3, ["Emote_Cheer", "Idle"], 0.25)
	if ch_ps != null:
		var rc1 := ch_ps.instantiate() as Node3D
		rc1.position = Vector3(1.65, 0.0, 0.65)
		rc1.rotation_degrees = Vector3(0.0, -20.0, 0.0)
		_skin_applier.apply_chicken_style(rc1, "blue_royal", "mushroom_cap")
		stage.add_child(rc1)
		_play_clip(rc1, ["Idle"], 0.12)
		var rc2 := ch_ps.instantiate() as Node3D
		rc2.position = Vector3(2.70, 0.0, 0.35)
		rc2.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		_skin_applier.apply_chicken_style(rc2, "peach_blossom", "straw_sunhat")
		stage.add_child(rc2)
		_play_clip(rc2, ["Idle"], 0.35)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("11_round33_ghibli_cosmetics.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5c. Round 34 Studio Ghibli Outfits, Sky-Glider Wings, Aviator Goggles & Royal Chicken Emote_Dance/Aviator Cap Showcase
	cam.fov = 33.0
	cam.look_at_from_position(Vector3(0.10, 1.85, 7.6), Vector3(0.10, 0.90, 0.0), Vector3.UP)
	var r34_h1: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kiki_courier", "royal_azure", true, "ghibli_satchel", "kiki_red_bow")
	if r34_h1["node"] != null:
		var hn1 := r34_h1["node"] as Node3D
		hn1.position = Vector3(-2.35, 0.0, 0.35)
		hn1.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.32)
	var r34_h2: Dictionary = _skin_applier.build_dressed_hero("male", "hunter", "sky_aviator", "royal_azure", true, "sky_glider_pack", "aviator_goggles")
	if r34_h2["node"] != null:
		var hn2 := r34_h2["node"] as Node3D
		hn2.position = Vector3(-0.85, 0.0, 0.35)
		hn2.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Idle_Bow", "Idle"], 0.14)
	var r34_h3: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "sky_aviator", "royal_azure", true, "sky_glider_pack", "aviator_goggles")
	if r34_h3["node"] != null:
		var hn3 := r34_h3["node"] as Node3D
		hn3.position = Vector3(0.65, 0.0, 0.35)
		hn3.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage.add_child(hn3)
		_play_clip(hn3, ["Idle_Axe", "Idle"], 0.14)
	if ch_ps != null:
		var rc_av := ch_ps.instantiate() as Node3D
		rc_av.position = Vector3(2.05, 0.0, 0.55)
		rc_av.rotation_degrees = Vector3(0.0, -20.0, 0.0)
		_skin_applier.apply_chicken_style(rc_av, "blue_royal", "aviator_cap")
		stage.add_child(rc_av)
		_play_clip(rc_av, ["Emote_Dance", "Idle"], 0.25)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("12_round34_ghibli_aviator_kiki.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5d. Round 35 Ghibli Companions (Jiji Kitten Basket, Soot-Sprite Lantern, Cloud Beret, Chicken Soot-Crown/Cloud-Beret & 2 New Ghibli Mounts!)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 2.05, 8.8), Vector3(0.0, 0.96, 0.0), Vector3.UP)
	var r35_m1 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-3.05, 0.0, -0.55), Vector3(0.0, 34.0, 0.0), 0.44)
	if r35_m1 != null:
		_skin_applier.equip_warhorse_armor(r35_m1, "solar_paladin", "golden_cloud_pegasus")
		_play_clip(r35_m1, ["AnimalArmature|Idle"], 0.12)
	var r35_h1: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kiki_courier", "royal_azure", true, "kiki_jiji_basket", "cloud_halo_beret")
	if r35_h1["node"] != null:
		var hn1 := r35_h1["node"] as Node3D
		hn1.position = Vector3(-1.35, 0.0, 0.55)
		hn1.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Idle_Staff", "Idle"], 0.14)
	var r35_h2: Dictionary = _skin_applier.build_dressed_hero("male", "hunter", "sky_aviator", "royal_azure", true, "soot_lantern_pack", "cloud_halo_beret")
	if r35_h2["node"] != null:
		var hn2 := r35_h2["node"] as Node3D
		hn2.position = Vector3(-0.05, 0.0, 0.55)
		hn2.rotation_degrees = Vector3(0.0, 165.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Idle_Bow", "Idle"], 0.14)
	if ch_ps != null:
		var c_soot := ch_ps.instantiate() as Node3D
		c_soot.position = Vector3(1.10, 0.0, 0.75)
		c_soot.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		_skin_applier.apply_chicken_style(c_soot, "lavender_dream", "soot_crown")
		stage.add_child(c_soot)
		_play_clip(c_soot, ["Emote_Dance", "Idle"], 0.18)
		var c_cld := ch_ps.instantiate() as Node3D
		c_cld.position = Vector3(2.15, 0.0, 0.55)
		c_cld.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		_skin_applier.apply_chicken_style(c_cld, "blue_royal", "cloud_beret")
		stage.add_child(c_cld)
		_play_clip(c_cld, ["Idle"], 0.10)
	var r35_m2 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(3.15, 0.0, -0.55), Vector3(0.0, -34.0, 0.0), 0.44)
	if r35_m2 != null:
		_skin_applier.equip_warhorse_armor(r35_m2, "emerald_elf", "firefly_forest_steed")
		_play_clip(r35_m2, ["AnimalArmature|Idle"], 0.22)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("13_round35_ghibli_companions_mounts.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5e. Round 36 Wind Princess, Forest Wanderer, Totoro Leaf Hats & Kiki's Seaside Bakery Showcase!
	cam.fov = 35.0
	cam.look_at_from_position(Vector3(0.25, 2.35, 10.6), Vector3(0.25, 1.55, 0.0), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_seaside_bakery.glb", stage, Vector3(0.55, 0.0, -3.2), Vector3(0.0, 18.0, 0.0), 0.72)
	var r36_h1: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "wind_princess", "royal_azure", true, "sky_glider_pack", "none")
	if r36_h1["node"] != null:
		var hn1 := r36_h1["node"] as Node3D
		hn1.position = Vector3(-2.45, 0.0, 1.55)
		hn1.rotation_degrees = Vector3(0.0, 22.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.30)
	var r36_h2: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "forest_wanderer", "royal_azure", true, "ghibli_satchel", "totoro_leaf_hood")
	if r36_h2["node"] != null:
		var hn2 := r36_h2["node"] as Node3D
		hn2.position = Vector3(-0.75, 0.0, 1.65)
		hn2.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Emote_Cheer", "Idle"], 0.25)
	if ch_ps != null:
		var c_tot := ch_ps.instantiate() as Node3D
		c_tot.position = Vector3(1.15, 0.0, 1.90)
		c_tot.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		_skin_applier.apply_chicken_style(c_tot, "emerald_chick", "totoro_leaf")
		stage.add_child(c_tot)
		_play_clip(c_tot, ["Emote_Dance", "Idle"], 0.22)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("14_round36_wind_forest_bakery.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5f. Round 37 Spirit Bathhouse Crimson Lantern Arch, Haku Paper-Spirit Ribbons, Festival Mask, Onsen Towel+Yuzu & Spirit River Dragon Steed!
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.55, 11.4), Vector3(0.0, 1.75, -0.5), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_spirit_bathhouse_arch.glb", stage, Vector3(0.0, 0.0, -3.1), Vector3(0.0, 8.0, 0.0), 0.72)
	var r37_m1 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-3.25, 0.0, 0.65), Vector3(0.0, 38.0, 0.0), 0.44)
	if r37_m1 != null:
		_skin_applier.equip_warhorse_armor(r37_m1, "emerald_elf", "spirit_river_dragon_steed")
		_play_clip(r37_m1, ["AnimalArmature|Idle"], 0.14)
	var r37_h1: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "wind_princess", "royal_azure", true, "spirit_paper_wings", "bathhouse_mask")
	if r37_h1["node"] != null:
		var hn1 := r37_h1["node"] as Node3D
		hn1.position = Vector3(-1.35, 0.0, 1.85)
		hn1.rotation_degrees = Vector3(0.0, 26.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.28)
	var r37_h2: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "forest_wanderer", "royal_azure", true, "spirit_paper_wings", "bathhouse_mask")
	if r37_h2["node"] != null:
		var hn2 := r37_h2["node"] as Node3D
		hn2.position = Vector3(0.15, 0.0, 1.85)
		hn2.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Idle_Axe", "Idle"], 0.14)
	if ch_ps != null:
		var c_onsen := ch_ps.instantiate() as Node3D
		c_onsen.position = Vector3(1.55, 0.0, 2.05)
		c_onsen.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		_skin_applier.apply_chicken_style(c_onsen, "yuzu_onsen", "bathhouse_towel")
		stage.add_child(c_onsen)
		_play_clip(c_onsen, ["Idle"], 0.14)
		var c_lant := ch_ps.instantiate() as Node3D
		c_lant.position = Vector3(2.80, 0.0, 1.75)
		c_lant.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		_skin_applier.apply_chicken_style(c_lant, "blue_royal", "spirit_lantern")
		stage.add_child(c_lant)
		_play_clip(c_lant, ["Emote_Dance", "Idle"], 0.22)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("15_round37_spirit_bathhouse_onsen.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5g. Round 38 Spirit Wolf Princess, Howl Starlight Wizard, Calcifer Hearth Lantern & Yuzu Onsen Hot Spring Pool!
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.75, 11.2), Vector3(0.0, 1.15, -0.4), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_onsen_hot_spring.glb", stage, Vector3(0.0, 0.0, -2.55), Vector3(0.0, 18.0, 0.0), 0.78)
	var r38_h1: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "spirit_wolf_princess", "royal_azure", true, "none", "none")
	if r38_h1["node"] != null:
		var hn1 := r38_h1["node"] as Node3D
		hn1.position = Vector3(-2.65, 0.0, 1.85)
		hn1.rotation_degrees = Vector3(0.0, 24.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.28)
	var r38_h2: Dictionary = _skin_applier.build_dressed_hero("male", "mage", "howl_starlight_wizard", "royal_azure", true, "none", "none")
	if r38_h2["node"] != null:
		var hn2 := r38_h2["node"] as Node3D
		hn2.position = Vector3(-1.05, 0.0, 2.05)
		hn2.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Emote_Cheer", "Idle"], 0.24)
	var r38_h3: Dictionary = _skin_applier.build_dressed_hero("male", "mage", "howl_starlight_wizard", "royal_azure", true, "calcifer_lantern", "none")
	if r38_h3["node"] != null:
		var hn3 := r38_h3["node"] as Node3D
		hn3.position = Vector3(0.65, 0.0, 2.05)
		hn3.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage.add_child(hn3)
		_play_clip(hn3, ["Idle_Staff", "Idle"], 0.14)
	if ch_ps != null:
		var c_calc := ch_ps.instantiate() as Node3D
		c_calc.position = Vector3(2.25, 0.0, 1.95)
		c_calc.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_calc, "blue_royal", "calcifer_flame")
		stage.add_child(c_calc)
		_play_clip(c_calc, ["Emote_Dance", "Idle"], 0.22)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("16_round38_howl_wolf_calcifer_onsen.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5h. Round 39 Laputa Volucite Wings, Sky Captain Cap, Forest Spirit Stag Boss #2, Catbus Stop, Shrine & Ponyo/Acorn Hats!
	cam.fov = 37.0
	cam.look_at_from_position(Vector3(0.0, 3.05, 13.6), Vector3(0.0, 1.55, -0.8), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_catbus_meadow_stop.glb", stage, Vector3(-4.25, 0.0, -3.6), Vector3(0.0, 22.0, 0.0), 0.72)
	_place_glb_in_stage("res://assets/models/custom/boss_forest_deer_spirit.glb", stage, Vector3(0.10, 0.0, -3.8), Vector3(0.0, -12.0, 0.0), 0.96)
	_place_glb_in_stage("res://assets/models/custom/ghibli_laputa_guardian_shrine.glb", stage, Vector3(4.35, 0.0, -3.5), Vector3(0.0, -24.0, 0.0), 0.72)
	_place_glb_in_stage("res://assets/models/custom/ghibli_floating_sky_lantern.glb", stage, Vector3(-2.1, 3.6, -2.5), Vector3(0.0, 15.0, 0.0), 0.70)
	_place_glb_in_stage("res://assets/models/custom/ghibli_floating_sky_lantern.glb", stage, Vector3(2.3, 3.8, -2.4), Vector3(0.0, -20.0, 0.0), 0.70)
	var r39_m := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-3.35, 0.0, 1.05), Vector3(0.0, 36.0, 0.0), 0.44)
	if r39_m != null:
		_skin_applier.equip_warhorse_armor(r39_m, "starlight_valkyrie", "laputa_sky_pegasus")
		_play_clip(r39_m, ["AnimalArmature|Idle"], 0.14)
	var r39_h1: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "wind_princess", "royal_azure", true, "laputa_crystal_wings", "sky_captain_cap")
	if r39_h1["node"] != null:
		var hn1 := r39_h1["node"] as Node3D
		hn1.position = Vector3(-1.35, 0.0, 1.95)
		hn1.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.25)
	var r39_h2: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "sky_aviator", "royal_azure", true, "laputa_crystal_wings", "sky_captain_cap")
	if r39_h2["node"] != null:
		var hn2 := r39_h2["node"] as Node3D
		hn2.position = Vector3(0.15, 0.0, 2.05)
		hn2.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Idle_Axe", "Idle"], 0.14)
	if ch_ps != null:
		var c_pon := ch_ps.instantiate() as Node3D
		c_pon.position = Vector3(1.55, 0.0, 2.15)
		c_pon.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		_skin_applier.apply_chicken_style(c_pon, "ponyo_coral", "ponyo_bubble")
		stage.add_child(c_pon)
		_play_clip(c_pon, ["Emote_Dance", "Idle"], 0.22)
		var c_aco := ch_ps.instantiate() as Node3D
		c_aco.position = Vector3(2.85, 0.0, 1.95)
		c_aco.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		_skin_applier.apply_chicken_style(c_aco, "blue_royal", "acorn_beret")
		stage.add_child(c_aco)
		_play_clip(c_aco, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("17_round39_laputa_catbus_stag_ponyo.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5i. Round 40 Sophie Hatmaker, Pazu Sky Engineer, Kiki Broom, Sunflower Hat, Porco & Kodama Chickens, Sakura Pavilion & Airship Dock!
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.0, 3.2, 14.2), Vector3(0.0, 1.65, -0.6), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb", stage, Vector3(-3.8, 0.0, -3.6), Vector3(0.0, 22.0, 0.0), 0.72)
	_place_glb_in_stage("res://assets/models/custom/ghibli_sky_airship_dock.glb", stage, Vector3(3.6, 0.0, -3.4), Vector3(0.0, -28.0, 0.0), 0.68)
	var r40_m := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-3.55, 0.0, 1.15), Vector3(0.0, 34.0, 0.0), 0.44)
	if r40_m != null:
		_skin_applier.equip_warhorse_armor(r40_m, "crimson_valkyrie", "porco_crimson_pegasus")
		_play_clip(r40_m, ["AnimalArmature|Idle"], 0.14)
	var r40_h1: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sophie_hatmaker", "royal_azure", true, "none", "sunflower_bonnet")
	if r40_h1["node"] != null:
		var hn1 := r40_h1["node"] as Node3D
		hn1.position = Vector3(-1.55, 0.0, 2.05)
		hn1.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		stage.add_child(hn1)
		_play_clip(hn1, ["Emote_Wave", "Idle"], 0.25)
	var r40_h2: Dictionary = _skin_applier.build_dressed_hero("male", "hunter", "pazu_sky_engineer", "royal_azure", true, "none", "none")
	if r40_h2["node"] != null:
		var hn2 := r40_h2["node"] as Node3D
		hn2.position = Vector3(-0.20, 0.0, 2.15)
		hn2.rotation_degrees = Vector3(0.0, 12.0, 0.0)
		stage.add_child(hn2)
		_play_clip(hn2, ["Emote_Cheer", "Idle"], 0.22)
	var r40_h3: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sophie_hatmaker", "royal_azure", true, "kiki_broom_pack", "none")
	if r40_h3["node"] != null:
		var hn3 := r40_h3["node"] as Node3D
		hn3.position = Vector3(1.10, 0.0, 2.05)
		hn3.rotation_degrees = Vector3(0.0, 154.0, 0.0)
		stage.add_child(hn3)
		_play_clip(hn3, ["Idle_Staff", "Idle"], 0.14)
	if ch_ps != null:
		var c_porco := ch_ps.instantiate() as Node3D
		c_porco.position = Vector3(2.35, 0.0, 2.15)
		c_porco.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		_skin_applier.apply_chicken_style(c_porco, "blue_royal", "porco_goggles")
		stage.add_child(c_porco)
		_play_clip(c_porco, ["Emote_Dance", "Idle"], 0.20)
		var c_kod := ch_ps.instantiate() as Node3D
		c_kod.position = Vector3(3.55, 0.0, 1.90)
		c_kod.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		_skin_applier.apply_chicken_style(c_kod, "kodama_ivory", "kodama_sprout")
		stage.add_child(c_kod)
		_play_clip(c_kod, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("19_round40_sophie_pazu_kiki_pavilion_airship.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5j. Horse Rebuild Audit (Sakura Unicorn 3/4 + Chestnut Pure Side + Astral Pegasus + Mounted Chibi Rider!)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.65, 9.2), Vector3(0.0, 0.80, 0.6), Vector3.UP)
	var m_sak := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-3.35, 0.0, 1.05), Vector3(0.0, 26.0, 0.0), 0.48)
	if m_sak != null:
		_skin_applier.equip_warhorse_armor(m_sak, "sakura_empress", "sakura_steed")
		_play_clip(m_sak, ["AnimalArmature|Idle"], 0.14)
	var m_side := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(-1.05, 0.0, 0.65), Vector3(0.0, 88.0, 0.0), 0.48)
	if m_side != null:
		_skin_applier.equip_warhorse_armor(m_side, "royal_azure", "royal_chestnut")
		_play_clip(m_side, ["AnimalArmature|Idle"], 0.14)
	var m_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(1.25, 0.0, 0.90), Vector3(0.0, -30.0, 0.0), 0.48)
	if m_peg != null:
		_skin_applier.equip_warhorse_armor(m_peg, "starlight_valkyrie", "celestial_pegasus")
		_play_clip(m_peg, ["AnimalArmature|Idle"], 0.14)
	var mount_pivot := Node3D.new()
	mount_pivot.position = Vector3(3.45, 0.0, 0.85)
	mount_pivot.rotation_degrees = Vector3(0.0, -48.0, 0.0)
	stage.add_child(mount_pivot)
	var m_ride := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", mount_pivot, Vector3.ZERO, Vector3.ZERO, 0.48)
	if m_ride != null:
		_skin_applier.equip_warhorse_armor(m_ride, "crimson_valkyrie", "porco_crimson_pegasus")
		_play_clip(m_ride, ["AnimalArmature|Idle"], 0.14)
	var m_rider_d: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sophie_hatmaker", "crimson_valkyrie", true, "none", "sunflower_bonnet")
	if m_rider_d["node"] != null:
		var rn := m_rider_d["node"] as Node3D
		rn.position = Vector3(0.0, 0.70, -0.02)
		mount_pivot.add_child(rn)
		_play_clip(rn, ["Sit_Chair_Idle", "Idle"], 0.14)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("21_horse_ref_rebuild_audit.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5k. Exact 5-View Turnaround Audit (FRONT, 3/4 FRONT, SIDE, 3/4 REAR, REAR) matching user ref!
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.55, 10.0), Vector3(0.0, 0.75, 0.6), Vector3.UP)
	var turnaround_angles: Array = [-4.2, 0.0, -2.1, -38.0, 0.0, -90.0, 2.1, -138.0, 4.2, 180.0]
	for ti in range(5):
		var tx: float = float(turnaround_angles[ti * 2])
		var ty_deg: float = float(turnaround_angles[ti * 2 + 1])
		var m_tv := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(tx, 0.0, 0.6), Vector3(0.0, ty_deg, 0.0), 0.44)
		if m_tv != null:
			_skin_applier.equip_warhorse_armor(m_tv, "sakura_empress", "sakura_steed")
			_play_clip(m_tv, ["AnimalArmature|Idle"], 0.14)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("22_horse_5view_turnaround.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5l. Round 41 Studio Ghibli Bathhouse, Herb Conservatory & Spirit Enchantment Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.65, 12.2), Vector3(0.0, 1.45, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_herb_greenhouse.glb", stage, Vector3(-2.45, 0.0, -2.55), Vector3(0.0, 18.0, 0.0), 0.72)
	_place_glb_in_stage("res://assets/models/custom/ghibli_scroll_shrine_desk.glb", stage, Vector3(2.45, 0.0, -1.65), Vector3(0.0, -22.0, 0.0), 0.94)
	var m_konp := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-4.45, 0.0, 0.55), Vector3(0.0, 26.0, 0.0), 0.44)
	if m_konp != null:
		_skin_applier.equip_warhorse_armor(m_konp, "sakura_empress", "konpeito_star_pony")
		_play_clip(m_konp, ["AnimalArmature|Idle"], 0.14)
	var m_chih_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(4.55, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_chih_peg != null:
		_skin_applier.equip_warhorse_armor(m_chih_peg, "crimson_valkyrie", "chihiro_bathhouse_pegasus")
		_play_clip(m_chih_peg, ["AnimalArmature|Idle"], 0.14)
	var h_chihiro: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "chihiro_bathhouse", "sakura_empress", true, "totoro_umbrella_pack", "none")
	if h_chihiro["node"] != null:
		var hc_n := h_chihiro["node"] as Node3D
		hc_n.position = Vector3(-2.25, 0.0, 1.45)
		hc_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage.add_child(hc_n)
		_play_clip(hc_n, ["Emote_Wave", "Idle"], 0.18)
	var h_haku: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "haku_river_guardian", "celestial_gold", true, "none", "haku_dragon_circlet")
	if h_haku["node"] != null:
		var hh_n := h_haku["node"] as Node3D
		hh_n.position = Vector3(-0.90, 0.0, 1.50)
		hh_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hh_n)
		_play_clip(hh_n, ["Victory", "Idle"], 0.16)
	var h_umb_back: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "chihiro_bathhouse", "emerald_elf", true, "totoro_umbrella_pack", "none")
	if h_umb_back["node"] != null:
		var hu_n := h_umb_back["node"] as Node3D
		hu_n.position = Vector3(0.55, 0.0, 1.45)
		hu_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hu_n)
		_play_clip(hu_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_noface := ch_ps.instantiate() as Node3D
		c_noface.position = Vector3(1.90, 0.0, 1.65)
		c_noface.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_noface, "sakura_chick", "noface_mask")
		stage.add_child(c_noface)
		_play_clip(c_noface, ["Emote_Dance", "Idle"], 0.20)
		var c_origami := ch_ps.instantiate() as Node3D
		c_origami.position = Vector3(3.15, 0.0, 1.60)
		c_origami.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_origami, "haku_jade_spirit", "origami_bird")
		stage.add_child(c_origami)
		_play_clip(c_origami, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("23_round41_chihiro_haku_greenhouse_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5m. Round 42 Studio Ghibli Valley-of-the-Wind, Emishi & Clockwork Train Station Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.75, 12.6), Vector3(0.0, 1.50, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_clockwork_train_station.glb", stage, Vector3(-2.45, 0.0, -2.85), Vector3(0.0, 16.0, 0.0), 0.68)
	_place_glb_in_stage("res://assets/models/custom/ghibli_spirit_bridge_shrine.glb", stage, Vector3(2.55, 0.0, -2.35), Vector3(0.0, -20.0, 0.0), 0.78)
	var m_yakul := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(-4.55, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_yakul != null:
		_skin_applier.equip_warhorse_armor(m_yakul, "emerald_elf", "yakul_red_elk")
		_play_clip(m_yakul, ["AnimalArmature|Idle"], 0.14)
	var m_windpeg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(4.55, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_windpeg != null:
		_skin_applier.equip_warhorse_armor(m_windpeg, "royal_azure", "nausicaa_wind_pegasus")
		_play_clip(m_windpeg, ["AnimalArmature|Idle"], 0.14)
	var h_naus: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "nausicaa_glider", "royal_azure", true, "ohmu_plush_pack", "none")
	if h_naus["node"] != null:
		var hn_n := h_naus["node"] as Node3D
		hn_n.position = Vector3(-2.30, 0.0, 1.45)
		hn_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage.add_child(hn_n)
		_play_clip(hn_n, ["Emote_Wave", "Idle"], 0.18)
	var h_ashi: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "ashitaka_emishi", "crimson_valkyrie", true, "none", "mononoke_clay_mask")
	if h_ashi["node"] != null:
		var ha_n := h_ashi["node"] as Node3D
		ha_n.position = Vector3(-0.92, 0.0, 1.50)
		ha_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(ha_n)
		_play_clip(ha_n, ["Victory", "Idle"], 0.16)
	var h_ohmu_back: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "nausicaa_glider", "emerald_elf", true, "ohmu_plush_pack", "mononoke_clay_mask")
	if h_ohmu_back["node"] != null:
		var ho_n := h_ohmu_back["node"] as Node3D
		ho_n.position = Vector3(0.55, 0.0, 1.45)
		ho_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(ho_n)
		_play_clip(ho_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_jiji := ch_ps.instantiate() as Node3D
		c_jiji.position = Vector3(1.92, 0.0, 1.65)
		c_jiji.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_jiji, "blue_royal", "jiji_basket")
		stage.add_child(c_jiji)
		_play_clip(c_jiji, ["Emote_Dance", "Idle"], 0.20)
		var c_teto := ch_ps.instantiate() as Node3D
		c_teto.position = Vector3(3.15, 0.0, 1.60)
		c_teto.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_teto, "teto_amber_fox", "teto_squirrel")
		stage.add_child(c_teto)
		_play_clip(c_teto, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("25_round42_nausicaa_ashitaka_train_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5n. Dwarf Pony 7 Customizable Hairstyles Gallery (Bald/None + 6 Ghibli Hairstyles up close!)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 2.72, 9.2), Vector3(0.0, 1.02, -0.30), Vector3.UP)
	var hair_gallery := [
		# Front Row (4 ponies): Bald/None, Mushroom Braid, Twin Pigtails (Sakura Pink!), Princess Waves
		{"glb": "res://assets/models/mounts/Horse_White.glb", "skin": "sakura_empress", "mount": "konpeito_star_pony", "hair": "none", "pos": Vector3(-3.00, 0.0, 1.25), "rot": Vector3(0, 20, 0)},
		{"glb": "res://assets/models/mounts/Horse.glb", "skin": "royal_azure", "mount": "royal_chestnut", "hair": "mushroom_braid", "pos": Vector3(-1.00, 0.0, 1.35), "rot": Vector3(0, 10, 0)},
		{"glb": "res://assets/models/mounts/Horse_White.glb", "skin": "sakura_empress", "mount": "sakura_steed", "hair": "twin_pigtails", "pos": Vector3(1.00, 0.0, 1.35), "rot": Vector3(0, -10, 0)},
		{"glb": "res://assets/models/mounts/Horse_White.glb", "skin": "starlight_valkyrie", "mount": "silver_unicorn", "hair": "princess_waves", "pos": Vector3(3.00, 0.0, 1.25), "rot": Vector3(0, -20, 0)},
		# Back Row (3 ponies): Classic Shetland Crest, Fluffy Cloud Puff, Cozy Topknot Bun
		{"glb": "res://assets/models/mounts/Horse.glb", "skin": "emerald_elf", "mount": "yakul_red_elk", "hair": "royal_crest", "pos": Vector3(-2.35, 0.0, -1.75), "rot": Vector3(0, 24, 0)},
		{"glb": "res://assets/models/mounts/Horse_White.glb", "skin": "royal_azure", "mount": "celestial_pegasus", "hair": "cloud_puff", "pos": Vector3(0.0, 0.0, -1.85), "rot": Vector3(0, 0, 0)},
		{"glb": "res://assets/models/mounts/Horse_White.glb", "skin": "crimson_valkyrie", "mount": "nausicaa_wind_pegasus", "hair": "topknot_bun", "pos": Vector3(2.35, 0.0, -1.75), "rot": Vector3(0, -24, 0)},
	]
	for hs in hair_gallery:
		var mp := _place_glb_in_stage(String(hs["glb"]), stage, hs["pos"], hs["rot"], 0.49)
		if mp != null:
			_skin_applier.equip_warhorse_armor(mp, String(hs["skin"]), String(hs["mount"]), String(hs["hair"]))
			_play_clip(mp, ["AnimalArmature|Idle"], 0.12)
	for _i in range(6):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("27_pony_hairstyles_showcase.png"))
	_clear_stage(stage)
	await process_frame

	# 5o. Dwarf Pony 4-Tier Gait Stride Audit (Idle, Slow Walk, Diagonal Trot, Full Gallop side-by-side!)
	cam.fov = 33.0
	cam.look_at_from_position(Vector3(0.0, 1.55, 8.2), Vector3(0.0, 0.85, 0.0), Vector3.UP)
	var gait_specs := [
		{"clip": "AnimalArmature|Idle", "seek": 0.10, "mount": "royal_chestnut", "hair": "mushroom_braid", "glb": "res://assets/models/mounts/Horse.glb", "pos": Vector3(-2.85, 0.0, 0.0)},
		{"clip": "AnimalArmature|Walk", "seek": 0.22, "mount": "sakura_steed", "hair": "twin_pigtails", "glb": "res://assets/models/mounts/Horse_White.glb", "pos": Vector3(-0.95, 0.0, 0.0)},
		{"clip": "AnimalArmature|Trot", "seek": 0.16, "mount": "silver_unicorn", "hair": "royal_crest", "glb": "res://assets/models/mounts/Horse_White.glb", "pos": Vector3(0.95, 0.0, 0.0)},
		{"clip": "AnimalArmature|Gallop", "seek": 0.34, "mount": "celestial_pegasus", "hair": "princess_waves", "glb": "res://assets/models/mounts/Horse_White.glb", "pos": Vector3(2.85, 0.0, 0.0)},
	]
	for gs in gait_specs:
		var gp := _place_glb_in_stage(String(gs["glb"]), stage, gs["pos"], Vector3(0, 66, 0), 0.50)
		if gp != null:
			_skin_applier.equip_warhorse_armor(gp, "sakura_empress", String(gs["mount"]), String(gs["hair"]))
			var gap := gp.find_child("AnimationPlayer", true, false) as AnimationPlayer
			if gap != null and gap.has_animation(String(gs["clip"])):
				gap.play(String(gs["clip"]))
				gap.seek(float(gs["seek"]), true)
				gap.pause()
	for _i in range(6):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("28_pony_gait_stride_audit.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5p. Round 43 Studio Ghibli Adriatic Sea-Pilot & Moving Spirit Express Train Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.78, 12.8), Vector3(0.0, 1.48, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_spirit_express_train.glb", stage, Vector3(-2.65, 0.0, -2.95), Vector3(0.0, 24.0, 0.0), 0.52)
	_place_glb_in_stage("res://assets/models/custom/ghibli_adriatic_seaplane.glb", stage, Vector3(2.75, 0.35, -2.55), Vector3(0.0, -34.0, 0.0), 0.62)
	var m_ad_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-4.65, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_ad_peg != null:
		_skin_applier.equip_warhorse_armor(m_ad_peg, "crimson_valkyrie", "adriatic_crimson_pegasus", "royal_crest")
		_play_clip(m_ad_peg, ["AnimalArmature|Idle"], 0.14)
	var m_sp_pony := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(4.65, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_sp_pony != null:
		_skin_applier.equip_warhorse_armor(m_sp_pony, "celestial_gold", "spirit_express_pony", "mushroom_braid")
		_play_clip(m_sp_pony, ["AnimalArmature|Idle"], 0.14)
	var h_fio: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "fio_sea_mechanic", "royal_azure", true, "seaplane_prop_pack", "none")
	if h_fio["node"] != null:
		var hf_n := h_fio["node"] as Node3D
		hf_n.position = Vector3(-2.35, 0.0, 1.48)
		hf_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage.add_child(hf_n)
		_play_clip(hf_n, ["Emote_Wave", "Idle"], 0.18)
	var h_porco: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "porco_ace_pilot", "royal_azure", true, "none", "adriatic_flight_cap")
	if h_porco["node"] != null:
		var hp_n := h_porco["node"] as Node3D
		hp_n.position = Vector3(-0.95, 0.0, 1.52)
		hp_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hp_n)
		_play_clip(hp_n, ["Victory", "Idle"], 0.16)
	var h_prop_back: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "fio_sea_mechanic", "royal_azure", true, "seaplane_prop_pack", "adriatic_flight_cap")
	if h_prop_back["node"] != null:
		var hpb_n := h_prop_back["node"] as Node3D
		hpb_n.position = Vector3(0.55, 0.0, 1.48)
		hpb_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hpb_n)
		_play_clip(hpb_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_gog := ch_ps.instantiate() as Node3D
		c_gog.position = Vector3(1.95, 0.0, 1.65)
		c_gog.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_gog, "adriatic_crimson", "seaplane_goggles")
		stage.add_child(c_gog)
		_play_clip(c_gog, ["Emote_Dance", "Idle"], 0.20)
		var c_cond := ch_ps.instantiate() as Node3D
		c_cond.position = Vector3(3.20, 0.0, 1.60)
		c_cond.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_cond, "blue_royal", "spirit_conductor")
		stage.add_child(c_cond)
		_play_clip(c_cond, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("29_round43_porco_fio_seaplane_express_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5q. Round 44 Studio Ghibli Ponyo Sea-Bubble & Coastal Boathouse Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.75, 12.8), Vector3(0.0, 1.45, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_coastal_boathouse.glb", stage, Vector3(-2.65, 0.0, -3.15), Vector3(0.0, 22.0, 0.0), 0.56)
	_place_glb_in_stage("res://assets/models/custom/ghibli_tidal_treasure_chest.glb", stage, Vector3(2.85, 0.0, -2.50), Vector3(0.0, -28.0, 0.0), 0.96)
	var m_ponyo_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-4.65, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_ponyo_peg != null:
		_skin_applier.equip_warhorse_armor(m_ponyo_peg, "ocean_sovereign", "ponyo_seafoam_pegasus", "princess_waves")
		_play_clip(m_ponyo_peg, ["AnimalArmature|Idle"], 0.14)
	var m_harbor_pony := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(4.65, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_harbor_pony != null:
		_skin_applier.equip_warhorse_armor(m_harbor_pony, "royal_azure", "harbor_lantern_pony", "mushroom_braid")
		_play_clip(m_harbor_pony, ["AnimalArmature|Idle"], 0.14)
	var h_ponyo: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "ponyo_bubble_mage", "royal_azure", true, "goldfish_bubble_pack", "none")
	if h_ponyo["node"] != null:
		var hpo_n := h_ponyo["node"] as Node3D
		hpo_n.position = Vector3(-2.35, 0.0, 1.48)
		hpo_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage.add_child(hpo_n)
		_play_clip(hpo_n, ["Emote_Wave", "Idle"], 0.18)
	var h_sosuke: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "sosuke_harbor_captain", "royal_azure", true, "none", "harbor_sailor_cap")
	if h_sosuke["node"] != null:
		var hso_n := h_sosuke["node"] as Node3D
		hso_n.position = Vector3(-0.95, 0.0, 1.52)
		hso_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hso_n)
		_play_clip(hso_n, ["Victory", "Idle"], 0.16)
	var h_fish_back: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "ponyo_bubble_mage", "royal_azure", true, "goldfish_bubble_pack", "harbor_sailor_cap")
	if h_fish_back["node"] != null:
		var hfb_n := h_fish_back["node"] as Node3D
		hfb_n.position = Vector3(0.55, 0.0, 1.48)
		hfb_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hfb_n)
		_play_clip(hfb_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_crab := ch_ps.instantiate() as Node3D
		c_crab.position = Vector3(1.95, 0.0, 1.65)
		c_crab.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_crab, "seafoam_coral", "hermit_crab")
		stage.add_child(c_crab)
		_play_clip(c_crab, ["Emote_Dance", "Idle"], 0.20)
		var c_duck := ch_ps.instantiate() as Node3D
		c_duck.position = Vector3(3.20, 0.0, 1.60)
		c_duck.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_duck, "blue_royal", "rubber_ducky")
		stage.add_child(c_duck)
		_play_clip(c_duck, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("34_round44_ponyo_sosuke_harbor_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5r. Round 45 Studio Ghibli Arrietty Tiny-Garden & Whisper Clockwork Antique Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.85, 13.2), Vector3(0.0, 1.55, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_whisper_antique_shop.glb", stage, Vector3(-2.85, 0.0, -3.25), Vector3(0.0, 20.0, 0.0), 0.50)
	_place_glb_in_stage("res://assets/models/custom/ghibli_sunflower_windmill.glb", stage, Vector3(2.90, 0.0, -3.35), Vector3(0.0, -24.0, 0.0), 0.44)
	var m_arr_pony := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(-4.75, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_arr_pony != null:
		_skin_applier.equip_warhorse_armor(m_arr_pony, "emerald_elf", "arrietty_clover_pony", "mushroom_braid")
		_play_clip(m_arr_pony, ["AnimalArmature|Idle"], 0.14)
	var m_baron_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(4.75, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_baron_peg != null:
		_skin_applier.equip_warhorse_armor(m_baron_peg, "solar_paladin", "baron_clockwork_pegasus", "royal_crest")
		_play_clip(m_baron_peg, ["AnimalArmature|Idle"], 0.14)
	var h_arr: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "arrietty_borrower", "royal_azure", true, "borrower_pin_pack", "none")
	if h_arr["node"] != null:
		var ha_n := h_arr["node"] as Node3D
		ha_n.position = Vector3(-2.35, 0.0, 1.48)
		ha_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage.add_child(ha_n)
		_play_clip(ha_n, ["Idle_Bow", "Idle"], 0.18)
	var h_sho: Dictionary = _skin_applier.build_dressed_hero("male", "mage", "sho_garden_scholar", "royal_azure", true, "none", "arrietty_clip_bow")
	if h_sho["node"] != null:
		var hs_n := h_sho["node"] as Node3D
		hs_n.position = Vector3(-0.95, 0.0, 1.52)
		hs_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hs_n)
		_play_clip(hs_n, ["Victory", "Idle"], 0.16)
	var h_pin_back: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "arrietty_borrower", "royal_azure", true, "borrower_pin_pack", "arrietty_clip_bow")
	if h_pin_back["node"] != null:
		var hpb2_n := h_pin_back["node"] as Node3D
		hpb2_n.position = Vector3(0.55, 0.0, 1.48)
		hpb2_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hpb2_n)
		_play_clip(hpb2_n, ["Idle_Bow", "Idle"], 0.12)
	if ch_ps != null:
		var c_lady := ch_ps.instantiate() as Node3D
		c_lady.position = Vector3(1.95, 0.0, 1.65)
		c_lady.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_lady, "clover_meadow", "ladybug_cap")
		stage.add_child(c_lady)
		_play_clip(c_lady, ["Emote_Dance", "Idle"], 0.20)
		var c_tea := ch_ps.instantiate() as Node3D
		c_tea.position = Vector3(3.25, 0.0, 1.60)
		c_tea.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_tea, "blue_royal", "teacup_saucer")
		stage.add_child(c_tea)
		_play_clip(c_tea, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("38_round45_arrietty_sho_antique_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5s. Round 46 Studio Ghibli Kaguya Bamboo Moon-Shrine & Baron Starlight Balloon Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 3.05, 13.8), Vector3(0.0, 1.75, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_bamboo_moon_shrine.glb", stage, Vector3(-2.75, 0.0, -3.55), Vector3(0.0, 20.0, 0.0), 0.44)
	_place_glb_in_stage("res://assets/models/custom/ghibli_starlight_balloon.glb", stage, Vector3(2.85, 0.45, -3.65), Vector3(0.0, -24.0, 0.0), 0.42)
	var m_kag_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-4.85, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_kag_peg != null:
		_skin_applier.equip_warhorse_armor(m_kag_peg, "sylvan_fae", "kaguya_moon_steed", "mushroom_braid")
		_play_clip(m_kag_peg, ["AnimalArmature|Idle"], 0.14)
	var m_bar_pony := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(4.85, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_bar_pony != null:
		_skin_applier.equip_warhorse_armor(m_bar_pony, "emerald_elf", "baron_dapper_pony", "royal_crest")
		_play_clip(m_bar_pony, ["AnimalArmature|Idle"], 0.14)
	var h_kag: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kaguya_moon_princess", "royal_azure", true, "moon_cloud_ribbon", "none")
	if h_kag["node"] != null:
		var hk_n := h_kag["node"] as Node3D
		hk_n.position = Vector3(-2.35, 0.0, 1.50)
		hk_n.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hk_n)
		_play_clip(hk_n, ["Idle", "Victory"], 0.16)
	var h_bar: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "baron_cat_gentleman", "royal_azure", true, "none", "baron_tophat")
	if h_bar["node"] != null:
		var hb_n := h_bar["node"] as Node3D
		hb_n.position = Vector3(-0.92, 0.0, 1.54)
		hb_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hb_n)
		_play_clip(hb_n, ["Victory", "Idle"], 0.16)
	var h_kag_back: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kaguya_moon_princess", "royal_azure", true, "moon_cloud_ribbon", "none")
	if h_kag_back["node"] != null:
		var hkb_n := h_kag_back["node"] as Node3D
		hkb_n.position = Vector3(0.55, 0.0, 1.48)
		hkb_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hkb_n)
		_play_clip(hkb_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_bun := ch_ps.instantiate() as Node3D
		c_bun.position = Vector3(1.98, 0.0, 1.65)
		c_bun.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_bun, "lunar_pearl", "moon_bunny")
		stage.add_child(c_bun)
		_play_clip(c_bun, ["Emote_Dance", "Idle"], 0.20)
		var c_lot := ch_ps.instantiate() as Node3D
		c_lot.position = Vector3(3.28, 0.0, 1.60)
		c_lot.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_lot, "blue_royal", "lotus_lantern")
		stage.add_child(c_lot)
		_play_clip(c_lot, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("41_round46_kaguya_baron_moon_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5t. Round 47 Studio Ghibli Marnie Marsh-House & Jiro Paper-Plane Observatory Pack Showcase (all 8 new models + 2 mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 3.05, 13.8), Vector3(0.0, 1.75, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_marsh_house_mansion.glb", stage, Vector3(-2.75, 0.40, -3.55), Vector3(0.0, 22.0, 0.0), 0.44)
	_place_glb_in_stage("res://assets/models/custom/ghibli_paper_plane_observatory.glb", stage, Vector3(2.85, 0.0, -3.65), Vector3(0.0, -24.0, 0.0), 0.44)
	var m_mar_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-4.85, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_mar_peg != null:
		_skin_applier.equip_warhorse_armor(m_mar_peg, "sylvan_fae", "marnie_marsh_pegasus", "royal_wave")
		_play_clip(m_mar_peg, ["AnimalArmature|Idle"], 0.14)
	var m_jiro_steed := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(4.85, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_jiro_steed != null:
		_skin_applier.equip_warhorse_armor(m_jiro_steed, "emerald_elf", "jiro_wind_steed", "royal_crest")
		_play_clip(m_jiro_steed, ["AnimalArmature|Idle"], 0.14)
	var h_mar: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "marnie_marsh_dress", "royal_azure", true, "paper_plane_pack", "marnie_ribbon_hat")
	if h_mar["node"] != null:
		var hm_n := h_mar["node"] as Node3D
		hm_n.position = Vector3(-2.35, 0.0, 1.50)
		hm_n.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hm_n)
		_play_clip(hm_n, ["Idle", "Victory"], 0.16)
	var h_jir: Dictionary = _skin_applier.build_dressed_hero("male", "hunter", "jiro_sky_designer", "royal_azure", true, "paper_plane_pack", "none")
	if h_jir["node"] != null:
		var hj_n := h_jir["node"] as Node3D
		hj_n.position = Vector3(-0.92, 0.0, 1.54)
		hj_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hj_n)
		_play_clip(hj_n, ["Idle_Bow", "Idle"], 0.16)
	var h_mar_back: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "marnie_marsh_dress", "royal_azure", true, "paper_plane_pack", "marnie_ribbon_hat")
	if h_mar_back["node"] != null:
		var hmb_n := h_mar_back["node"] as Node3D
		hmb_n.position = Vector3(0.55, 0.0, 1.48)
		hmb_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hmb_n)
		_play_clip(hmb_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_crane := ch_ps.instantiate() as Node3D
		c_crane.position = Vector3(1.98, 0.0, 1.65)
		c_crane.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_crane, "marsh_mist_blue", "origami_crane")
		stage.add_child(c_crane)
		_play_clip(c_crane, ["Emote_Dance", "Idle"], 0.20)
		var c_boat := ch_ps.instantiate() as Node3D
		c_boat.position = Vector3(3.28, 0.0, 1.60)
		c_boat.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_boat, "blue_royal", "blue_rowboat")
		stage.add_child(c_boat)
		_play_clip(c_boat, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("43_round47_marnie_jiro_marsh_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5u. Round 48 Studio Ghibli Northern Snowy Alpine Biome Pack Showcase (all 9 new winter models + 2 snow mounts + 2 chicks!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 3.15, 14.0), Vector3(0.0, 1.85, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_alpine_snow_chalet.glb", stage, Vector3(-2.85, 0.25, -3.55), Vector3(0.0, 22.0, 0.0), 0.48)
	_place_glb_in_stage("res://assets/models/custom/ghibli_frost_crystal_shrine.glb", stage, Vector3(2.85, 0.25, -3.65), Vector3(0.0, -24.0, 0.0), 0.44)
	_place_glb_in_stage("res://assets/models/custom/ghibli_alpine_snow_pine.glb", stage, Vector3(-5.35, 0.0, -2.50), Vector3(0.0, 15.0, 0.0), 0.54)
	_place_glb_in_stage("res://assets/models/custom/ghibli_alpine_snow_pine.glb", stage, Vector3(5.35, 0.0, -2.50), Vector3(0.0, -20.0, 0.0), 0.54)
	var m_alp_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-4.85, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_alp_peg != null:
		_skin_applier.equip_warhorse_armor(m_alp_peg, "royal_azure", "alpine_snow_pegasus", "cloud_puff")
		_play_clip(m_alp_peg, ["AnimalArmature|Idle"], 0.14)
	var m_aur_steed := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(4.85, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_aur_steed != null:
		_skin_applier.equip_warhorse_armor(m_aur_steed, "moonlight_paladin", "aurora_winter_steed", "princess_waves")
		_play_clip(m_aur_steed, ["AnimalArmature|Idle"], 0.14)
	var h_nau: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "nausicaa_winter_cloak", "royal_azure", true, "alpine_ski_pack", "frost_ushanka_crown")
	if h_nau["node"] != null:
		var hn_n := h_nau["node"] as Node3D
		hn_n.position = Vector3(-2.35, 0.0, 1.50)
		hn_n.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hn_n)
		_play_clip(hn_n, ["Idle", "Victory"], 0.16)
	var h_hwl: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "howl_alpine_coat", "royal_azure", true, "alpine_ski_pack", "none")
	if h_hwl["node"] != null:
		var hh_n := h_hwl["node"] as Node3D
		hh_n.position = Vector3(-0.92, 0.0, 1.54)
		hh_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(hh_n)
		_play_clip(hh_n, ["Idle", "Victory"], 0.16)
	var h_nau_back: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "nausicaa_winter_cloak", "royal_azure", true, "alpine_ski_pack", "frost_ushanka_crown")
	if h_nau_back["node"] != null:
		var hnb_n := h_nau_back["node"] as Node3D
		hnb_n.position = Vector3(0.55, 0.0, 1.48)
		hnb_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hnb_n)
		_play_clip(hnb_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_sno := ch_ps.instantiate() as Node3D
		c_sno.position = Vector3(1.98, 0.0, 1.65)
		c_sno.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_sno, "alpine_frost_pearl", "snowman_tophat")
		stage.add_child(c_sno)
		_play_clip(c_sno, ["Emote_Dance", "Idle"], 0.20)
		var c_bea := ch_ps.instantiate() as Node3D
		c_bea.position = Vector3(3.28, 0.0, 1.60)
		c_bea.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_bea, "blue_royal", "alpine_knit_beanie")
		stage.add_child(c_bea)
		_play_clip(c_bea, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("48_round48_alpine_snow_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 5v. Round 49 Studio Ghibli Golden Dunes & Mirage Oasis Pack Showcase (all 9 new desert models + 2 desert mounts + 50th chicken hat milestone!)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 3.15, 14.0), Vector3(0.0, 1.85, -0.35), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/ghibli_desert_adobe_pavilion.glb", stage, Vector3(-2.85, 0.25, -3.55), Vector3(0.0, 22.0, 0.0), 0.46)
	_place_glb_in_stage("res://assets/models/custom/ghibli_mirage_oasis_shrine.glb", stage, Vector3(2.85, 0.25, -3.65), Vector3(0.0, -24.0, 0.0), 0.44)
	_place_glb_in_stage("res://assets/models/custom/ghibli_oasis_date_palm.glb", stage, Vector3(-5.35, 0.0, -2.50), Vector3(0.0, 15.0, 0.0), 0.50)
	_place_glb_in_stage("res://assets/models/custom/ghibli_oasis_date_palm.glb", stage, Vector3(5.35, 0.0, -2.50), Vector3(0.0, -20.0, 0.0), 0.50)
	var m_des_arab := _place_glb_in_stage("res://assets/models/mounts/Horse.glb", stage, Vector3(-4.85, 0.0, 0.55), Vector3(0.0, 28.0, 0.0), 0.44)
	if m_des_arab != null:
		_skin_applier.equip_warhorse_armor(m_des_arab, "royal_azure", "desert_dune_arabian", "princess_waves")
		_play_clip(m_des_arab, ["AnimalArmature|Idle"], 0.14)
	var m_oas_peg := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(4.85, 0.0, 0.55), Vector3(0.0, -28.0, 0.0), 0.44)
	if m_oas_peg != null:
		_skin_applier.equip_warhorse_armor(m_oas_peg, "royal_azure", "oasis_mirage_pegasus", "cloud_puff")
		_play_clip(m_oas_peg, ["AnimalArmature|Idle"], 0.14)
	var h_kush: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "kushana_desert_nomad", "royal_azure", true, "desert_carpet_pack", "desert_veil_turban")
	if h_kush["node"] != null:
		var hk_n := h_kush["node"] as Node3D
		hk_n.position = Vector3(-2.35, 0.0, 1.50)
		hk_n.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hk_n)
		_play_clip(hk_n, ["Idle", "Victory"], 0.16)
	var h_arren: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "arren_oasis_wanderer", "royal_azure", true, "desert_carpet_pack", "none")
	if h_arren["node"] != null:
		var ha_n := h_arren["node"] as Node3D
		ha_n.position = Vector3(-0.92, 0.0, 1.54)
		ha_n.rotation_degrees = Vector3(0.0, -4.0, 0.0)
		stage.add_child(ha_n)
		_play_clip(ha_n, ["Idle", "Victory"], 0.16)
	var h_kush_back: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "kushana_desert_nomad", "royal_azure", true, "desert_carpet_pack", "desert_veil_turban")
	if h_kush_back["node"] != null:
		var hkb_n := h_kush_back["node"] as Node3D
		hkb_n.position = Vector3(0.55, 0.0, 1.48)
		hkb_n.rotation_degrees = Vector3(0.0, 158.0, 0.0)
		stage.add_child(hkb_n)
		_play_clip(hkb_n, ["Idle"], 0.12)
	if ch_ps != null:
		var c_fez := ch_ps.instantiate() as Node3D
		c_fez.position = Vector3(1.98, 0.0, 1.65)
		c_fez.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(c_fez, "desert_amber_gold", "desert_fez")
		stage.add_child(c_fez)
		_play_clip(c_fez, ["Emote_Dance", "Idle"], 0.20)
		var c_cac := ch_ps.instantiate() as Node3D
		c_cac.position = Vector3(3.28, 0.0, 1.60)
		c_cac.rotation_degrees = Vector3(0.0, -22.0, 0.0)
		_skin_applier.apply_chicken_style(c_cac, "blue_royal", "cactus_blossom")
		stage.add_child(c_cac)
		_play_clip(c_cac, ["Idle"], 0.12)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("62_round49_desert_oasis_pack.png"))
	cam.fov = 34.0
	_clear_stage(stage)
	await process_frame

	# 6. 4-Class Standard & Mythic Weapons (8 total)
	cam.look_at_from_position(Vector3(0.0, 2.0, 6.8), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var w_specs := [
		{"path": "res://assets/models/custom/weapon_axe.glb", "pos": Vector3(-2.4, 0.35, 0.8), "rot": Vector3(0, 20, 0), "sc": 1.0},
		{"path": "res://assets/models/custom/weapon_staff.glb", "pos": Vector3(-0.8, 0.35, 0.8), "rot": Vector3(0, 20, 0), "sc": 0.9},
		{"path": "res://assets/models/custom/weapon_sniper.glb", "pos": Vector3(0.8, 0.95, 0.8), "rot": Vector3(48, 65, 0), "sc": 1.1},
		{"path": "res://assets/models/custom/weapon_bow.glb", "pos": Vector3(2.4, 0.95, 0.8), "rot": Vector3(0, 90, 0), "sc": 1.0},
		{"path": "res://assets/models/custom/weapon_mythic_axe.glb", "pos": Vector3(-2.4, 0.45, -1.0), "rot": Vector3(0, 18, 0), "sc": 1.05},
		{"path": "res://assets/models/custom/weapon_mythic_staff.glb", "pos": Vector3(-0.8, 0.40, -1.0), "rot": Vector3(0, 18, 0), "sc": 0.95},
		{"path": "res://assets/models/custom/weapon_mythic_sniper.glb", "pos": Vector3(0.8, 1.00, -1.0), "rot": Vector3(45, 70, 0), "sc": 1.05},
		{"path": "res://assets/models/custom/weapon_mythic_bow.glb", "pos": Vector3(2.4, 1.00, -1.0), "rot": Vector3(0, 88, 0), "sc": 0.98},
	]
	for ws in w_specs:
		_place_glb_in_stage(String(ws["path"]), stage, ws["pos"], ws["rot"], float(ws["sc"]))
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("06_weapons_standard_mythic8.png"))
	_clear_stage(stage)
	await process_frame

	# 7. Boss & Realm Events (boss_arcane_golem + altar, cursed_golden_vault, starfall_meteor_core)
	cam.look_at_from_position(Vector3(0.0, 3.8, 13.5), Vector3(0.0, 2.0, 0.0), Vector3.UP)
	_place_glb_in_stage("res://assets/models/custom/boss_arcane_altar.glb", stage, Vector3(-2.6, 0.0, 0.0), Vector3(0, 20, 0), 0.72)
	_place_glb_in_stage("res://assets/models/custom/boss_arcane_golem.glb", stage, Vector3(-2.6, 0.42, 0.0), Vector3(0, 18, 0), 0.92)
	_place_glb_in_stage("res://assets/models/custom/cursed_golden_vault.glb", stage, Vector3(1.6, 0.0, 1.0), Vector3(0, -24, 0), 1.05)
	_place_glb_in_stage("res://assets/models/custom/starfall_meteor_core.glb", stage, Vector3(4.2, 0.0, 0.2), Vector3(0, -18, 0), 1.05)
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("07_boss_and_realm_events.png"))
	_clear_stage(stage)
	await process_frame

	# 8. Village Architecture (House_1..3, Inn, Blacksmith, Mill, Bell_Tower, Stable)
	cam.look_at_from_position(Vector3(0.0, 6.2, 19.5), Vector3(0.0, 2.2, 0.0), Vector3.UP)
	var v_specs := [
		{"path": "res://assets/models/village/House_1.glb", "pos": Vector3(-5.8, 0.0, 2.2), "rot": Vector3(0, 18, 0), "sc": 1.0},
		{"path": "res://assets/models/village/House_2.glb", "pos": Vector3(-2.0, 0.0, 2.2), "rot": Vector3(0, 12, 0), "sc": 1.0},
		{"path": "res://assets/models/village/House_3.glb", "pos": Vector3(1.8, 0.0, 2.2), "rot": Vector3(0, -12, 0), "sc": 1.0},
		{"path": "res://assets/models/village/Inn.glb", "pos": Vector3(5.8, 0.0, 2.2), "rot": Vector3(0, -22, 0), "sc": 0.9},
		{"path": "res://assets/models/village/Blacksmith.glb", "pos": Vector3(-5.8, 0.0, -3.2), "rot": Vector3(0, 24, 0), "sc": 1.0},
		{"path": "res://assets/models/village/Mill.glb", "pos": Vector3(-1.8, 0.0, -3.4), "rot": Vector3(0, 10, 0), "sc": 0.95},
		{"path": "res://assets/models/village/Bell_Tower.glb", "pos": Vector3(2.0, 0.0, -3.4), "rot": Vector3(0, -10, 0), "sc": 0.95},
		{"path": "res://assets/models/village/Stable.glb", "pos": Vector3(5.8, 0.0, -3.2), "rot": Vector3(0, -24, 0), "sc": 0.95},
	]
	for vs in v_specs:
		_place_glb_in_stage(String(vs["path"]), stage, vs["pos"], vs["rot"], float(vs["sc"]))
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("08_village_architecture.png"))
	_clear_stage(stage)
	await process_frame

	# 9. Nature & Props (Trees, Autumn Trees, Birch, Bushes, Rocks, Village Props, Props/*, LootOrb, Trophy)
	cam.look_at_from_position(Vector3(0.0, 4.4, 15.5), Vector3(0.0, 1.4, 0.0), Vector3.UP)
	var np_specs := [
		{"path": "res://assets/models/nature/CommonTree_1.glb", "pos": Vector3(-5.6, 0.0, -2.8), "sc": 1.3},
		{"path": "res://assets/models/nature/CommonTree_2.glb", "pos": Vector3(-3.2, 0.0, -3.0), "sc": 1.3},
		{"path": "res://assets/models/nature/CommonTree_Autumn_1.glb", "pos": Vector3(-0.8, 0.0, -2.8), "sc": 1.3},
		{"path": "res://assets/models/nature/BirchTree_1.glb", "pos": Vector3(1.8, 0.0, -2.8), "sc": 1.3},
		{"path": "res://assets/models/nature/Bush_1.glb", "pos": Vector3(4.0, 0.0, -2.4), "sc": 1.5},
		{"path": "res://assets/models/nature/BushBerries_1.glb", "pos": Vector3(5.6, 0.0, -2.4), "sc": 1.5},
		{"path": "res://assets/models/village/Rock_1.glb", "pos": Vector3(-5.2, 0.0, 0.4), "sc": 1.2},
		{"path": "res://assets/models/village/Rock_2.glb", "pos": Vector3(-3.5, 0.0, 0.4), "sc": 1.2},
		{"path": "res://assets/models/village/Well.glb", "pos": Vector3(-1.4, 0.0, 0.2), "sc": 1.0},
		{"path": "res://assets/models/village/Cart.glb", "pos": Vector3(1.4, 0.0, 0.2), "sc": 1.0},
		{"path": "res://assets/models/village/Bonfire_Lit.glb", "pos": Vector3(3.8, 0.0, 0.4), "sc": 1.2},
		{"path": "res://assets/models/props/chest.glb", "pos": Vector3(-4.8, 0.0, 2.8), "sc": 0.9},
		{"path": "res://assets/models/props/chest_gold.glb", "pos": Vector3(-3.0, 0.0, 2.8), "sc": 0.9},
		{"path": "res://assets/models/props/banner_blue.glb", "pos": Vector3(-1.2, 0.0, 2.6), "sc": 0.75},
		{"path": "res://assets/models/props/banner_red.glb", "pos": Vector3(0.2, 0.0, 2.6), "sc": 0.75},
		{"path": "res://assets/models/props/bottle_A_green.glb", "pos": Vector3(1.5, 0.0, 3.0), "sc": 1.4},
		{"path": "res://assets/models/custom/loot_orb.glb", "pos": Vector3(2.8, 0.35, 3.0), "sc": 1.3},
		{"path": "res://assets/models/custom/chicken_trophy.glb", "pos": Vector3(4.1, 0.0, 3.0), "sc": 1.5},
		{"path": "res://assets/models/props/torch_lit.glb", "pos": Vector3(5.3, 0.0, 2.8), "sc": 1.0},
	]
	for ns in np_specs:
		_place_glb_in_stage(String(ns["path"]), stage, ns["pos"], Vector3(0, 16, 0), float(ns["sc"]))
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("09_nature_and_props.png"))
	_clear_stage(stage)
	await process_frame

	# 10. Hero Landmarks (Windmill, ClockBelltower, Waterwheel, Lighthouse, WishingFountain, SakuraArch, Observatory, Bridges)
	floor_mi.scale = Vector3(2.2, 1.0, 2.2)
	cam.look_at_from_position(Vector3(0.0, 7.2, 24.5), Vector3(0.0, 2.6, 0.0), Vector3.UP)
	var lm_specs := [
		{"path": "res://assets/models/custom/fantasy_windmill_tower.glb", "pos": Vector3(-8.4, 0.0, -3.5), "rot": Vector3(0, 22, 0), "sc": 0.65},
		{"path": "res://assets/models/custom/fantasy_clock_belltower.glb", "pos": Vector3(-4.2, 0.0, -4.0), "rot": Vector3(0, 14, 0), "sc": 0.62},
		{"path": "res://assets/models/custom/fantasy_waterwheel_mill.glb", "pos": Vector3(0.2, 0.0, -3.5), "rot": Vector3(0, -18, 0), "sc": 0.68},
		{"path": "res://assets/models/custom/crystal_lighthouse_tower.glb", "pos": Vector3(4.6, 0.0, -4.0), "rot": Vector3(0, -24, 0), "sc": 0.62},
		{"path": "res://assets/models/custom/fantasy_observatory_gazebo.glb", "pos": Vector3(8.8, 0.0, -3.2), "rot": Vector3(0, -28, 0), "sc": 0.62},
		{"path": "res://assets/models/custom/fountain_wishing_shrine.glb", "pos": Vector3(-7.0, 0.0, 2.8), "rot": Vector3(0, 18, 0), "sc": 0.72},
		{"path": "res://assets/models/custom/sakura_gazebo_arch.glb", "pos": Vector3(-2.4, 0.0, 2.8), "rot": Vector3(0, 12, 0), "sc": 0.68},
		{"path": "res://assets/models/custom/fantasy_stone_arch_bridge.glb", "pos": Vector3(2.6, 0.0, 2.8), "rot": Vector3(0, -18, 0), "sc": 0.56},
		{"path": "res://assets/models/custom/poi_signpost_lantern.glb", "pos": Vector3(7.2, 0.0, 3.4), "rot": Vector3(0, -24, 0), "sc": 0.85},
	]
	for ls in lm_specs:
		_place_glb_in_stage(String(ls["path"]), stage, ls["pos"], ls["rot"], float(ls["sc"]))
	for _i in range(5):
		await process_frame
	vp.get_texture().get_image().save_png(MODELS_DIR.path_join("10_hero_landmarks.png"))
	vp.queue_free()
	await process_frame


func _capture_vfx_showcase() -> void:
	DisplayServer.window_set_size(Vector2i(1280, 720))
	await process_frame

	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.bot_count = 4
	_net.start_solo(4)

	var gw := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(6):
		await process_frame
	gw.hud.visible = false
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)

	var lp := gw.local_player as Node3D
	if lp == null:
		gw.queue_free()
		return

	# Helper spot in Crown Forge sunlit meadow
	var cx := 0.0
	var cz := 10.0
	var cy: float = _terrain_math.get_height(cx, cz)

	# 1. Warrior: Axe swing/throw crescent + Heroic Leap dust/rune ripple
	lp.class_id = "warrior"
	lp.weapon_rarity = 3
	lp.sync_inventory_now()
	lp.global_position = Vector3(cx, cy + 0.05, cz)
	lp.velocity = Vector3.ZERO
	lp._cam_yaw = 0.28
	lp._cam_pitch = -0.18
	lp._visual_yaw = 0.28 + PI
	gw.spawn_class_ability_vfx("warrior", "move", lp.global_position + Vector3(-1.4, 0.1, -2.5), lp.global_position + Vector3(-1.4, 0.1, -2.5))
	gw.spawn_class_ability_vfx("warrior", "combat", lp.global_position + Vector3(1.4, 1.3, -2.2), Vector3(0.2, 0.0, -1.0))
	gw._spawn_projectile_local(lp.entity_id, lp.team_id, lp.global_position + Vector3(0.4, 1.4, -1.4), Vector3(0.0, 0.0, -18.0), 0.0, 360.0, 0.0, 0.0, "throw_axe")
	for _f in range(6):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	root.get_texture().get_image().save_png(VFX_DIR.path_join("01_warrior_axe_and_leap.png"))

	# 2. Mage: Fireball gouache flame/smoke + Arcane Soar wind ribbons
	lp.class_id = "mage"
	lp.weapon_rarity = 3
	lp.sync_inventory_now()
	lp.global_position = Vector3(cx + 8.0, float(_terrain_math.get_height(cx + 8.0, cz)) + 0.05, cz)
	lp._cam_yaw = 0.22
	lp._cam_pitch = -0.15
	lp._visual_yaw = 0.22 + PI
	gw.spawn_class_ability_vfx("mage", "move", lp.global_position + Vector3(-1.2, 0.4, -2.0), lp.global_position + Vector3(-1.2, 1.6, -4.0))
	gw.spawn_class_ability_vfx("mage", "combat", lp.global_position + Vector3(1.2, 1.3, -2.6), Vector3(0.0, 0.0, -1.0))
	gw._spawn_projectile_local(lp.entity_id, lp.team_id, lp.global_position + Vector3(0.6, 1.4, -1.8), Vector3(0.0, 0.0, -14.0), 0.0, 390.0, 3.8, 0.0, "fireball")
	for _f in range(6):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	root.get_texture().get_image().save_png(VFX_DIR.path_join("02_mage_fireball_and_soar.png"))

	# 3. Assassin: Sniper twilight tracer + Shadow Blink & Concussion ink/petal vortex (unobstructed open meadow sightline)
	lp.class_id = "assassin"
	lp.weapon_rarity = 3
	lp.sync_inventory_now()
	var ax_pos := Vector2(-4.0, 28.0)
	lp.global_position = Vector3(ax_pos.x, float(_terrain_math.get_height(ax_pos.x, ax_pos.y)) + 0.05, ax_pos.y)
	lp._cam_yaw = 0.05
	lp._cam_pitch = -0.18
	lp._visual_yaw = 0.05 + PI
	gw.spawn_class_ability_vfx("assassin", "move", lp.global_position + Vector3(1.5, 0.2, -2.2), lp.global_position + Vector3(1.5, 0.2, -5.2))
	gw.spawn_class_ability_vfx("assassin", "combat", lp.global_position + Vector3(-1.2, 0.8, -2.8), Vector3(0.0, 0.0, -1.0))
	gw._spawn_projectile_local(lp.entity_id, lp.team_id, lp.global_position + Vector3(0.0, 1.35, -1.5), Vector3(0.2, 0.0, -28.0), 0.0, 310.0, 0.0, 0.0, "sniper")
	for _f in range(5):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	root.get_texture().get_image().save_png(VFX_DIR.path_join("03_assassin_sniper_blink_concussion.png"))

	# 4. Hunter: Bow wind wake + Blast Arrow petal burst + Wind Dash
	lp.class_id = "hunter"
	lp.weapon_rarity = 3
	lp.sync_inventory_now()
	lp.global_position = Vector3(cx, float(_terrain_math.get_height(cx, cz - 14.0)) + 0.05, cz - 14.0)
	lp._cam_yaw = 0.24
	lp._cam_pitch = -0.16
	lp._visual_yaw = 0.24 + PI
	gw.spawn_class_ability_vfx("hunter", "move", lp.global_position + Vector3(-1.2, 0.2, -2.0), lp.global_position + Vector3(-1.2, 0.2, -4.5))
	gw.spawn_class_ability_vfx("hunter", "combat", lp.global_position + Vector3(1.4, 1.1, -2.8), Vector3(0.0, 0.0, -1.0))
	gw._spawn_projectile_local(lp.entity_id, lp.team_id, lp.global_position + Vector3(0.2, 1.4, -1.6), Vector3(-0.2, 0.0, -22.0), 0.0, 350.0, 3.6, 0.0, "blast_arrow")
	for _f in range(6):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	root.get_texture().get_image().save_png(VFX_DIR.path_join("04_hunter_bow_blast_winddash.png"))

	# 5. Runes: Shield Ward + Frost Nova + Phoenix Feather (unobstructed open meadow lawn)
	lp.class_id = "mage"
	lp.rune_id = "shield_ward"
	lp.rune_cd = 0.0
	lp.try_rune_ability()
	var rn_pos := Vector2(14.0, 29.0)
	lp.global_position = Vector3(rn_pos.x, float(_terrain_math.get_height(rn_pos.x, rn_pos.y)) + 0.05, rn_pos.y)
	lp._cam_yaw = 0.14
	lp._cam_pitch = -0.20
	lp._visual_yaw = 0.14 + PI
	gw.spawn_aoe_ring(lp.global_position + Vector3(-2.6, 0.25, -2.8), Color(0.42, 0.84, 1.0), 4.4)
	gw.spawn_vfx_burst(lp.global_position + Vector3(-2.6, 1.1, -2.8), Color(0.56, 0.92, 1.0), 1.8)
	gw.spawn_aoe_ring(lp.global_position + Vector3(2.6, 0.25, -2.8), Color(1.0, 0.56, 0.24), 3.6)
	gw.spawn_vfx_burst(lp.global_position + Vector3(2.6, 1.1, -2.8), Color(1.0, 0.68, 0.28), 1.8)
	for _f in range(6):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	root.get_texture().get_image().save_png(VFX_DIR.path_join("05_runes_shield_frost_phoenix.png"))

	# 6. World Boss Crystal Quake (framed to show outer mandala clearly beyond altar rim + crisp boss nameplate)
	var wb := gw.world_boss as Node3D
	if wb != null:
		lp.shield_ward_timer = 0.0
		var stand_wb: Vector3 = wb.global_position + Vector3(-4.2, 0.0, 9.8)
		stand_wb.y = float(_terrain_math.get_height(stand_wb.x, stand_wb.z)) + 0.05
		lp.global_position = stand_wb
		var to_wb := (wb.global_position + Vector3(0.0, 1.6, 0.0)) - stand_wb
		lp._cam_yaw = atan2(-to_wb.x, -to_wb.z)
		lp._cam_pitch = -0.14
		lp._visual_yaw = lp._cam_yaw + PI
		if wb.has_method("_execute_crystal_quake"):
			wb.call("_execute_crystal_quake")
		gw.spawn_aoe_ring(wb.global_position + Vector3(0.0, 0.30, 0.0), Color(0.36, 0.94, 0.72), 11.4)
		gw.spawn_vfx_burst(wb.global_position + Vector3(0.0, 2.4, 0.0), Color(0.36, 0.94, 0.82), 2.2)
		gw._spawn_projectile_local(wb.entity_id, wb.team_id, wb.global_position + Vector3(-1.4, 2.6, 1.2), Vector3(-4.0, 0.0, 6.0), 0.0, 120.0, 0.0, 0.0, "arcane")
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(VFX_DIR.path_join("06_world_boss_crystal_quake.png"))

	# 7. World Interactables (Arcane Shrine + Portable Campfire + Loot Pickups preserving PBR + Forge)
	if not gw.world_builder.shrines.is_empty():
		var sh0: Node3D = gw.world_builder.shrines[0] as Node3D
		var stand_in: Vector3 = sh0.global_position + Vector3(-4.8, 0.0, 5.2)
		stand_in.y = float(_terrain_math.get_height(stand_in.x, stand_in.z)) + 0.05
		lp.global_position = stand_in
		var to_in := (sh0.global_position + Vector3(0.8, 1.0, 0.0)) - stand_in
		lp._cam_yaw = atan2(-to_in.x, -to_in.z)
		lp._cam_pitch = -0.14
		lp._visual_yaw = lp._cam_yaw + PI
		gw._spawn_pickup_authority(sh0.global_position + Vector3(2.2, 0.1, 1.4), "potion_hp", "warrior", 1, 1)
		gw._spawn_pickup_authority(sh0.global_position + Vector3(3.2, 0.1, 1.8), "potion_armor", "warrior", 2, 1)
		gw._spawn_pickup_authority(sh0.global_position + Vector3(1.2, 0.1, 2.2), "chicken_trophy", "warrior", 3, 50)
		gw._spawn_pickup_authority(sh0.global_position + Vector3(2.2, 0.1, 2.6), "shards", "warrior", 2, 35)
		lp.campfire_charges = 1
		lp.campfire_cooldown = 0.0
		lp.try_deploy_campfire()
		for _f in range(8):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(VFX_DIR.path_join("07_world_interactables_ghibli.png"))

	gw.queue_free()
	await process_frame

	# 8. Round 39 Live Twilight World Panorama (Forest Spirit Stag Boss #2 + Floating Sky Lanterns + Cathedral Twilight!)
	var prev_tod: String = _cfg.time_of_day
	_cfg.time_of_day = "twilight"
	_net.start_solo(8)
	var gw_tw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_tw)
	for _f in range(6):
		await process_frame
	var lp_tw: Node3D = gw_tw.local_player as Node3D
	var wb2: Node3D = gw_tw.world_boss_2 as Node3D
	if is_instance_valid(lp_tw) and is_instance_valid(wb2):
		gw_tw.hud.show_boss_bar_forced = true
		var stand_tw: Vector3 = wb2.global_position + Vector3(-5.2, 0.0, 9.6)
		stand_tw.y = float(_terrain_math.get_height(stand_tw.x, stand_tw.z)) + 0.05
		lp_tw.global_position = stand_tw
		lp_tw.velocity = Vector3.ZERO
		var to_s2: Vector3 = (wb2.global_position + Vector3(0.0, 2.2, 0.0)) - stand_tw
		lp_tw._cam_yaw = atan2(-to_s2.x, -to_s2.z)
		lp_tw._cam_pitch = -0.06
		lp_tw._visual_yaw = lp_tw._cam_yaw + PI
		if wb2.has_method("_execute_crystal_quake"):
			wb2.call("_execute_crystal_quake")
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("18_round39_twilight_lanterns_stag_world.png"))
	gw_tw.queue_free()
	_cfg.time_of_day = prev_tod
	await process_frame

	# 9. Round 40 Live Sakura Breeze Weather + Sakura Wind-Chime Pavilion + Sophie Hatmaker w/ Kiki Broom!
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "sophie_hatmaker"
	_cfg.selected_back_acc = "kiki_broom_pack"
	_cfg.selected_headgear = "sunflower_bonnet"
	_net.start_solo(6)
	var gw_r40: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r40)
	for _f in range(6):
		await process_frame
	var lp_r40: Node3D = gw_r40.local_player as Node3D
	var pav_nd: Node3D = gw_r40.world_builder.wind_pavilion_node as Node3D
	if is_instance_valid(lp_r40) and is_instance_valid(pav_nd):
		var stand_p: Vector3 = pav_nd.global_position + Vector3(-2.6, 0.0, 8.2)
		stand_p.y = float(_terrain_math.get_height(stand_p.x, stand_p.z)) + 0.05
		lp_r40.global_position = stand_p
		lp_r40.velocity = Vector3.ZERO
		var to_pav: Vector3 = (pav_nd.global_position + Vector3(0.0, 2.2, 0.0)) - stand_p
		lp_r40._cam_yaw = atan2(-to_pav.x, -to_pav.z)
		lp_r40._cam_pitch = -0.05
		lp_r40._visual_yaw = lp_r40._cam_yaw + PI
		gw_r40.trigger_weather_event_authority("sakura_breeze")
		gw_r40.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("20_round40_sakura_weather_pavilion_live.png"))
	gw_r40.queue_free()
	await process_frame

	# 10. Round 41 Live Witch's Botanical Herb Greenhouse + Chihiro Bathhouse + Totoro Umbrella + Active Flame Scroll HUD!
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "chihiro_bathhouse"
	_cfg.selected_back_acc = "totoro_umbrella_pack"
	_cfg.selected_headgear = "none"
	_net.start_solo(6)
	var gw_r41: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r41)
	for _f in range(6):
		await process_frame
	var lp_r41: Node3D = gw_r41.local_player as Node3D
	var gh_nd: Node3D = gw_r41.world_builder.herb_greenhouse_node as Node3D
	if is_instance_valid(lp_r41) and is_instance_valid(gh_nd):
		var fwd_dir: Vector3 = gh_nd.global_transform.basis.z
		var stand_g: Vector3 = gh_nd.global_position + fwd_dir * 9.8 + gh_nd.global_transform.basis.x * 2.2
		stand_g.y = float(_terrain_math.get_height(stand_g.x, stand_g.z)) + 0.05
		lp_r41.global_position = stand_g
		lp_r41.velocity = Vector3.ZERO
		var to_gh: Vector3 = (gh_nd.global_position + Vector3(0.0, 2.2, 0.0)) - stand_g
		lp_r41._cam_yaw = atan2(-to_gh.x, -to_gh.z)
		lp_r41._cam_pitch = -0.06
		lp_r41._visual_yaw = lp_r41._cam_yaw + PI
		lp_r41.apply_spirit_scroll("flame_scroll")
		gw_r41.try_harvest_herb_greenhouse(lp_r41)
		gw_r41.hud.refresh_player_stats(lp_r41)
		gw_r41.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("24_round41_herb_greenhouse_scroll_live.png"))
	gw_r41.queue_free()
	await process_frame

	# 11. Round 42 Live Ghibli Clockwork Train Station + Nausicaa Ohmu Pack + Spirit Overcharge 100% Ultimate HUD!
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "nausicaa_glider"
	_cfg.selected_back_acc = "ohmu_plush_pack"
	_cfg.selected_headgear = "mononoke_clay_mask"
	_net.start_solo(6)
	var gw_r42: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r42)
	for _f in range(6):
		await process_frame
	var lp_r42: Node3D = gw_r42.local_player as Node3D
	var ts_nd: Node3D = gw_r42.world_builder.clockwork_station_node as Node3D
	if is_instance_valid(lp_r42) and is_instance_valid(ts_nd):
		var ts_fwd: Vector3 = ts_nd.global_transform.basis.z
		var stand_ts: Vector3 = ts_nd.global_position + ts_fwd * 8.4 + ts_nd.global_transform.basis.x * 1.4
		stand_ts.y = float(_terrain_math.get_height(stand_ts.x, stand_ts.z)) + 0.05
		lp_r42.global_position = stand_ts
		lp_r42.velocity = Vector3.ZERO
		var to_ts: Vector3 = (ts_nd.global_position + Vector3(0.0, 2.35, 0.0)) - stand_ts
		lp_r42._cam_yaw = atan2(-to_ts.x, -to_ts.z)
		lp_r42._cam_pitch = -0.05
		lp_r42._visual_yaw = lp_r42._cam_yaw + PI
		gw_r42.try_ring_train_station(lp_r42)
		lp_r42.overcharge = 100.0
		gw_r42.spawn_aoe_ring(lp_r42.global_position + Vector3(0.0, 0.30, 0.0), Color(1.0, 0.78, 0.28), 6.2)
		gw_r42.hud.refresh_player_stats(lp_r42)
		gw_r42.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("26_round42_train_station_overcharge_live.png"))
	gw_r42.queue_free()
	await process_frame

	# 12. Round 43 Live Moving Spirit Express Train Docked at Clockwork Station + Fio Sea-Mechanic + Seaplane Prop Pack + Minimap Train Beacon!
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "fio_sea_mechanic"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "seaplane_prop_pack"
	_cfg.selected_headgear = "adriatic_flight_cap"
	_net.start_solo(6)
	var gw_r43: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r43)
	for _f in range(6):
		await process_frame
	var lp_r43: Node3D = gw_r43.local_player as Node3D
	var tr_nd: Node3D = gw_r43.world_builder.spirit_express_train_node as Node3D
	if is_instance_valid(lp_r43) and is_instance_valid(tr_nd):
		gw_r43.trigger_spirit_express_docking_authority()
		var tr_pos: Vector3 = tr_nd.global_position
		var stand_tr: Vector3 = tr_pos + Vector3(8.2, 0.0, 6.2)
		stand_tr.y = float(_terrain_math.get_height(stand_tr.x, stand_tr.z)) + 0.05
		lp_r43.global_position = stand_tr
		lp_r43.velocity = Vector3.ZERO
		var look_mid: Vector3 = tr_pos + Vector3(-1.5, 2.0, 0.4)
		var to_tr: Vector3 = look_mid - stand_tr
		lp_r43._cam_yaw = atan2(-to_tr.x, -to_tr.z)
		lp_r43._cam_pitch = -0.04
		lp_r43._visual_yaw = lp_r43._cam_yaw + PI
		gw_r43.spawn_aoe_ring(tr_pos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.86, 0.34), 7.8)
		gw_r43.hud.refresh_player_stats(lp_r43)
		gw_r43.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("30_round43_seaplane_express_live.png"))
	gw_r43.queue_free()
	await process_frame

	# 13. Round 44 Live Coastal Boathouse + Glowing Tidal Treasure Chest + Ponyo Bubble Mage + Goldfish Pack & Harbor Cap + Live HUD Minimap!
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "ponyo_bubble_mage"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "goldfish_bubble_pack"
	_cfg.selected_headgear = "harbor_sailor_cap"
	_net.start_solo(6)
	var gw_r44: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r44)
	for _f in range(6):
		await process_frame
	var lp_r44: Node3D = gw_r44.local_player as Node3D
	var bh_nd: Node3D = gw_r44.world_builder.coastal_boathouse_node as Node3D
	var tt_nd: Node3D = gw_r44.world_builder.tidal_treasure_node as Node3D
	if is_instance_valid(lp_r44) and is_instance_valid(bh_nd) and is_instance_valid(tt_nd):
		gw_r44.trigger_tidal_treasure_drift_authority(0)
		var bh_pos: Vector3 = bh_nd.global_position
		var tt_pos: Vector3 = tt_nd.global_position
		# Place Tidal Treasure Chest photogenically beside the sunlit Coastal Boathouse front pier for a hero dual showcase shot!
		var chest_show: Vector3 = bh_pos + Vector3(3.2, 0.0, 6.2)
		chest_show.y = maxf(float(_terrain_math.get_height(chest_show.x, chest_show.z)), float(_cfg.WATER_LEVEL) + 0.14)
		tt_nd.position = chest_show
		gw_r44.world_builder._tidal_base_y = chest_show.y
		var stand_bh: Vector3 = bh_pos + Vector3(-7.4, 0.0, 7.6)
		stand_bh.y = maxf(float(_terrain_math.get_height(stand_bh.x, stand_bh.z)) + 0.06, float(_cfg.WATER_LEVEL) + 0.28)
		lp_r44.global_position = stand_bh
		lp_r44.velocity = Vector3.ZERO
		var look_mid44: Vector3 = bh_pos * 0.62 + chest_show * 0.38 + Vector3(0.0, 2.0, 0.0)
		var to_bh: Vector3 = look_mid44 - stand_bh
		lp_r44._cam_yaw = atan2(-to_bh.x, -to_bh.z)
		lp_r44._cam_pitch = -0.06
		lp_r44._visual_yaw = lp_r44._cam_yaw + PI
		gw_r44.spawn_aoe_ring(chest_show + Vector3(0.0, 0.35, 0.0), Color(0.28, 0.96, 1.0), 6.2)
		gw_r44.hud.refresh_player_stats(lp_r44)
		gw_r44.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("35_round44_boathouse_tidal_treasure_live.png"))
	gw_r44.queue_free()
	await process_frame

	# 14. Round 45 Live Whisper Clockwork Antique Shop + Sunflower Windmill + Arrietty Borrower Hunter + Golden Clockwork Scout Radar on HUD!
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "arrietty_borrower"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "borrower_pin_pack"
	_cfg.selected_headgear = "arrietty_clip_bow"
	_net.start_solo(6)
	var gw_r45: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r45)
	for _f in range(6):
		await process_frame
	var lp_r45: Node3D = gw_r45.local_player as Node3D
	var ws_nd: Node3D = gw_r45.world_builder.whisper_shop_node as Node3D
	if is_instance_valid(lp_r45) and is_instance_valid(ws_nd):
		var ws_pos: Vector3 = ws_nd.global_position
		var stand_ws: Vector3 = ws_pos + Vector3(7.4, 0.0, 8.2)
		stand_ws.y = float(_terrain_math.get_height(stand_ws.x, stand_ws.z)) + 0.06
		lp_r45.global_position = stand_ws
		lp_r45.velocity = Vector3.ZERO
		var look_ws: Vector3 = ws_pos + Vector3(0.0, 2.7, 0.0)
		var to_ws: Vector3 = look_ws - stand_ws
		lp_r45._cam_yaw = atan2(-to_ws.x, -to_ws.z)
		lp_r45._cam_pitch = -0.04
		lp_r45._visual_yaw = lp_r45._cam_yaw + PI
		gw_r45.try_ring_antique_clock(lp_r45)
		gw_r45.hud.refresh_player_stats(lp_r45)
		gw_r45.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("39_round45_antique_sunflower_live.png"))
	gw_r45.queue_free()
	await process_frame

	# 15. Round 46 Live Bamboo Moon-Shrine Pavilion + Floating Starlight Hot-Air Balloon + Moon Parcel Drop + Kaguya Moon Princess & Lunar Gravity HUD Buff!
	_cfg.time_of_day = "sunset"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kaguya_moon_princess"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "moon_cloud_ribbon"
	_cfg.selected_headgear = "none"
	_net.start_solo(6)
	var gw_r46: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r46)
	for _f in range(6):
		await process_frame
	var lp_r46: Node3D = gw_r46.local_player as Node3D
	var ms_nd: Node3D = gw_r46.world_builder.bamboo_moon_shrine_node as Node3D
	var sb_nd: Node3D = gw_r46.world_builder.starlight_balloon_node as Node3D
	if is_instance_valid(lp_r46) and is_instance_valid(ms_nd):
		var ms_pos: Vector3 = ms_nd.global_position
		# Frame Starlight Balloon hovering prominently above & behind Bamboo Moon-Shrine & drop glowing Moon Parcel clearly beside entrance (outside auto-claim radius)!
		gw_r46.world_builder.set_process(false)
		if is_instance_valid(sb_nd):
			sb_nd.position = ms_pos + Vector3(7.5, 9.2, -10.5)
			sb_nd.rotation_degrees = Vector3(0.0, -35.0, 0.0)
		var parcel_pos: Vector3 = ms_pos + Vector3(-5.2, 0.0, 6.2)
		gw_r46.trigger_balloon_supply_drop_authority(parcel_pos)
		var stand_ms: Vector3 = ms_pos + Vector3(-13.8, 0.0, 2.2)
		stand_ms.y = float(_terrain_math.get_height(stand_ms.x, stand_ms.z)) + 0.06
		lp_r46.global_position = stand_ms
		lp_r46.velocity = Vector3.ZERO
		var look_ms: Vector3 = ms_pos + Vector3(2.2, 5.4, -2.5)
		var to_ms: Vector3 = look_ms - stand_ms
		lp_r46._cam_yaw = atan2(-to_ms.x, -to_ms.z)
		lp_r46._cam_pitch = 0.08
		lp_r46._visual_yaw = lp_r46._cam_yaw + PI
		gw_r46.try_invoke_moon_shrine(lp_r46)
		gw_r46.hud.refresh_player_stats(lp_r46)
		gw_r46.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("42_round46_moon_shrine_balloon_live.png"))
	gw_r46.queue_free()
	_cfg.time_of_day = "morning"
	await process_frame

	# 16. Round 47 Live Marnie Tidal Marsh-House Manor + Paper-Plane Wind Observatory + Marnie Dress + Marsh Mist & Full 1km Minimap HUD!
	_cfg.time_of_day = "sunset"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "marnie_marsh_dress"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "paper_plane_pack"
	_cfg.selected_headgear = "marnie_ribbon_hat"
	_net.start_solo(6)
	var gw_r47: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r47)
	for _f in range(6):
		await process_frame
	var lp_r47: Node3D = gw_r47.local_player as Node3D
	var mh_nd: Node3D = gw_r47.world_builder.marsh_house_node as Node3D
	if is_instance_valid(lp_r47) and is_instance_valid(mh_nd):
		var mh_fwd: Vector3 = mh_nd.global_transform.basis.z
		var stand_mh: Vector3 = mh_nd.global_position + mh_fwd * 11.5 + mh_nd.global_transform.basis.x * 3.8
		stand_mh.y = maxf(float(_terrain_math.get_height(stand_mh.x, stand_mh.z)) + 0.06, float(_cfg.WATER_LEVEL) + 0.35)
		lp_r47.global_position = stand_mh
		lp_r47.velocity = Vector3.ZERO
		var look_mh: Vector3 = mh_nd.global_position + Vector3(0.0, 2.8, 0.0)
		var to_mh: Vector3 = look_mh - stand_mh
		lp_r47._cam_yaw = atan2(-to_mh.x, -to_mh.z)
		lp_r47._cam_pitch = 0.04
		lp_r47._visual_yaw = lp_r47._cam_yaw + PI
		gw_r47.try_enter_marsh_house_mist(lp_r47)
		gw_r47.hud.refresh_player_stats(lp_r47)
		gw_r47.hud.refresh_world_status()
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("44_round47_marsh_house_observatory_live.png"))
	gw_r47.queue_free()
	_cfg.time_of_day = "morning"
	await process_frame

	# 17. Round 48 Live Northern Snowy Alpine Biome Region (Snow Terrain, Snow Pines, Frost Crystal Shrine, Alpine Chalets & Frost Aegis HUD!)
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "nausicaa_winter_cloak"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "alpine_ski_pack"
	_cfg.selected_headgear = "frost_ushanka_crown"
	_net.start_solo(6)
	var gw_r48: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r48)
	for _f in range(6):
		await process_frame
	var lp_r48: Node3D = gw_r48.local_player as Node3D
	var fs_nd: Node3D = gw_r48.world_builder.alpine_frost_shrine_node as Node3D
	if is_instance_valid(lp_r48) and is_instance_valid(fs_nd):
		var fs_fwd: Vector3 = fs_nd.global_transform.basis.z
		var stand_fs: Vector3 = fs_nd.global_position + fs_fwd * 12.2 + fs_nd.global_transform.basis.x * 4.2
		stand_fs.y = maxf(float(_terrain_math.get_height(stand_fs.x, stand_fs.z)) + 0.08, float(_cfg.WATER_LEVEL) + 0.5)
		lp_r48.global_position = stand_fs
		lp_r48.velocity = Vector3.ZERO
		var look_fs: Vector3 = fs_nd.global_position + Vector3(0.0, 2.8, 0.0)
		var to_fs: Vector3 = look_fs - stand_fs
		lp_r48._cam_yaw = atan2(-to_fs.x, -to_fs.z)
		lp_r48._cam_pitch = 0.05
		lp_r48._visual_yaw = lp_r48._cam_yaw + PI
		gw_r48.try_claim_alpine_frost_shrine(lp_r48)
		gw_r48.hud.refresh_player_stats(lp_r48)
		gw_r48.hud.refresh_world_status()
		for _f in range(10):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("49_round48_frostpeak_alpine_live.png"))
	gw_r48.queue_free()
	_cfg.time_of_day = "morning"
	await process_frame

	# 18. Round 49 Live Southeastern Golden Dunes & Emerald Mirage Oasis Biome Region (Golden Dunes, Date Palms, Adobe Pavilions, Mirage Shrine & Sunburst HUD!)
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "kushana_desert_nomad"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "desert_carpet_pack"
	_cfg.selected_headgear = "desert_veil_turban"
	_net.start_solo(6)
	var gw_r49: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r49)
	for _f in range(6):
		await process_frame
	var lp_r49: Node3D = gw_r49.local_player as Node3D
	var os_nd: Node3D = gw_r49.world_builder.desert_oasis_shrine_node as Node3D
	if is_instance_valid(lp_r49) and is_instance_valid(os_nd):
		var os_fwd: Vector3 = os_nd.global_transform.basis.z
		var stand_os: Vector3 = os_nd.global_position + os_fwd * 13.0 + os_nd.global_transform.basis.x * 3.8
		stand_os.y = maxf(float(_terrain_math.get_height(stand_os.x, stand_os.z)) + 0.08, float(_cfg.WATER_LEVEL) + 0.5)
		lp_r49.global_position = stand_os
		lp_r49.velocity = Vector3.ZERO
		var look_os: Vector3 = os_nd.global_position + Vector3(0.0, 2.8, 0.0)
		var to_os: Vector3 = look_os - stand_os
		lp_r49._cam_yaw = atan2(-to_os.x, -to_os.z)
		lp_r49._cam_pitch = 0.04
		lp_r49._visual_yaw = lp_r49._cam_yaw + PI
		gw_r49.try_claim_desert_oasis_shrine(lp_r49)
		gw_r49.hud.refresh_player_stats(lp_r49)
		gw_r49.hud.refresh_world_status()
		for _f in range(10):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("63_round49_golden_dunes_live.png"))
	gw_r49.queue_free()
	_cfg.time_of_day = "morning"
	await process_frame


func _capture_ui_suite(w: int, h: int) -> void:
	var dir_path := OUT_DIR.path_join("ui_%dx%d" % [w, h])
	DisplayServer.window_set_size(Vector2i(w, h))
	if not OS.has_environment("RCR_SILENT_RUN"):
		DisplayServer.window_set_position(Vector2i(0, 0))
	await process_frame
	await process_frame

	# 1-3: Main Menu (Play, Locker, Host-active LAN/2P Lobby)
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.bot_count = 18
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "wizard"
	_cfg.selected_mount_skin = "celestial_pegasus"
	_cfg.selected_mount_hair = "mushroom_braid"

	var mm := (load("res://scenes/main_menu.tscn") as PackedScene).instantiate()
	root.add_child(mm)
	for _f in range(8):
		await process_frame
	mm.select_lobby_tab("play", false)
	for _f in range(4):
		await process_frame
	var img_play := root.get_texture().get_image()
	img_play.save_png(dir_path.path_join("01_main_menu_play.png"))
	print("[SHOWCASE] Saved ", dir_path.path_join("01_main_menu_play.png"), " size=", img_play.get_size())

	mm.select_lobby_tab("locker", false)
	mm.select_locker_category("outfit", false)
	for _f in range(18):
		await process_frame
	root.get_texture().get_image().save_png(dir_path.path_join("02_locker.png"))

	if w == 1920:
		# Wave 2 Showcase #1: Atelier 2.0 12 Ghibli Theme Sets Gallery + 8 Named Presets Header + Live 3D Valley Wind Preview!
		_cfg.save_wardrobe_preset(0, "นักบินสายลม", false)
		_cfg.save_wardrobe_preset(1, "แม่มดน้อยกิกิ", false)
		mm._rebuild_wardrobe_presets()
		mm.select_locker_category("themes", false)
		mm.apply_ghibli_theme_set_ui("valley_wind")
		for _f in range(28):
			await process_frame
		root.get_texture().get_image().save_png(dir_path.path_join("w2_01_atelier2_theme_sets.png"))
		print("[SHOWCASE] Saved ", dir_path.path_join("w2_01_atelier2_theme_sets.png"))

		# Wave 2 Showcase #2: Prestige Career Mastery Dashboard + Trophy Case + 12 Milestones + Equipped Lobby Prestige Title!
		_cfg.account_xp = 0
		_cfg.account_level = 1
		_cfg.class_mastery_xp = {"warrior": 0, "mage": 0, "hunter": 0, "assassin": 0}
		_cfg.unlocked_titles.assign(["novice_chick"])
		_cfg.selected_title_id = "novice_chick"
		_cfg.completed_milestones.clear()
		_cfg.career_mvp_badges.clear()
		_cfg.career_matches = 0
		_cfg.career_wins = 0
		_cfg.career_kills = 0
		_cfg.career_assists = 0
		_cfg.career_best_damage = 0
		_cfg.career_forges = 0
		_cfg.career_shrines = 0
		_cfg.career_biomes_max = 0
		_cfg.career_biomes_total = 0
		_cfg.progression_matches = 0
		_cfg.progression_wins = 0
		_cfg.progression_kills = 0
		_cfg.progression_assists = 0
		_cfg.progression_best_damage = 0
		_cfg.record_match_stats(true, 5, 2, 1850, false, "warrior", "duo_coop")
		_cfg.record_match_progression({
			"won": true, "kills": 5, "damage": 1850.0, "class_id": "warrior", "mode": "duo_coop",
			"biomes_visited": 4, "shrines_claimed": 2, "forges_crafted": 2, "duo_assists": 2,
			"mvp_badges": [["👑 ราชาแห่งสนามรบ (MVP)", Color.GOLD], ["🔨 ปรมาจารย์เตาหลอม (Forge Master)", Color.ORANGE]],
			"persist": false
		})
		_cfg.record_match_stats(true, 4, 2, 1690, false, "mage", "duo_coop")
		_cfg.record_match_progression({
			"won": true, "kills": 4, "damage": 1690.0, "class_id": "mage", "mode": "duo_coop",
			"biomes_visited": 3, "shrines_claimed": 1, "forges_crafted": 1, "duo_assists": 1,
			"mvp_badges": [["👑 ราชาแห่งสนามรบ (MVP)", Color.GOLD], ["🤝 คู่หูใจตรงกัน (Duo Harmony)", Color.PINK]],
			"persist": false
		})
		_cfg.record_match_progression({
			"won": false, "kills": 3, "damage": 1420.0, "class_id": "hunter", "mode": "solo",
			"biomes_visited": 2, "shrines_claimed": 1, "forges_crafted": 1, "duo_assists": 0,
			"mvp_badges": [["🎯 แม่นดั่งเหยี่ยว (Sharpshooter)", Color.RED]],
			"persist": false
		})
		_cfg.select_prestige_title("chicken_royalty", false)
		mm._refresh_career_dashboard()
		mm.select_lobby_tab("career", false)
		for _f in range(10):
			await process_frame
		root.get_texture().get_image().save_png(dir_path.path_join("w2_02_career_mastery_trophy.png"))
		print("[SHOWCASE] Saved ", dir_path.path_join("w2_02_career_mastery_trophy.png"))

	if w == 1280:
		# 31_aaa_locker_outfits_grid.png (Outfits 3D Grid + Starred Favorite + Studio Bar + Inspector Pill!)
		mm._equip_locker_item("outfit", "fio_sea_mechanic")
		_cfg.toggle_locker_favorite("outfit_f", "fio_sea_mechanic", false)
		mm._rebuild_locker_grid()
		for _f in range(16):
			await process_frame
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("31_aaa_locker_outfits_grid.png"))
		_cfg.toggle_locker_favorite("outfit_f", "fio_sea_mechanic", false)

		# 32_aaa_locker_chicken_hats_grid.png (17 Color Swatches + 38 Chicken Hats 3D Grid + Closeup Royal Chick!)
		mm.select_locker_category("chicken", false)
		mm._equip_locker_item("chicken_hat", "seaplane_goggles")
		for _f in range(40):
			await process_frame
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("32_aaa_locker_chicken_hats_grid.png"))

		# 33_aaa_locker_mount_hair_twilight.png (Mount Hairstyles 3D Grid + Gait Toggle + Twilight Studio Lighting!)
		mm.select_locker_category("mount", false)
		mm._set_mount_subtab("hair", false)
		mm._equip_locker_item("mount_skin", "sakura_steed")
		mm._equip_locker_item("mount_hair", "twin_pigtails")
		mm.set_stage_lighting_preset("twilight", false)
		for _f in range(40):
			await process_frame
		root.get_texture().get_image().save_png(MODELS_DIR.path_join("33_aaa_locker_mount_hair_twilight.png"))
		mm.set_stage_lighting_preset("morning", false)
		_cfg.selected_outfit = "royal_heroine"
		_cfg.selected_chicken_hat = "wizard"
		_cfg.selected_mount_skin = "celestial_pegasus"
		_cfg.selected_mount_hair = "mushroom_braid"

	mm.select_lobby_tab("lan", false)
	mm._on_host_clicked()
	# Add a simulated 2P partner in lobby list so host-active lobby list shows real multi-player formatting
	_net.players[2] = {
		"name": "Lady Roost",
		"class_id": "mage",
		"gender": "female",
		"outfit_id": "sorceress",
		"skin_id": "sakura_empress",
		"mount_skin": "silver_unicorn",
		"team_id": 1
	}
	mm._on_lobby_updated()
	for _f in range(5):
		await process_frame
	root.get_texture().get_image().save_png(dir_path.path_join("03_lobby_lan.png"))
	_net.leave_game()
	mm.queue_free()
	await process_frame

	# 4-10: Live Gameplay HUD, Minimap, Full Map, Compass, Forge Modal, Pause Menu, Match Summary + 3D Podium
	_cfg.solo_duo_partner = true
	_cfg.bot_count = 6
	_net.start_solo(6)
	var gw := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(8):
		await process_frame

	var lp := gw.local_player as Node3D
	if lp != null:
		lp.global_position = Vector3(14.0, float(_terrain_math.get_height(14.0, 18.0)) + 0.1, 18.0)
		lp._cam_yaw = 0.62
		lp._cam_pitch = -0.14
		lp._visual_yaw = 0.62 + PI
		lp.hp = 1140.0
		lp.armor = 860.0
		lp.shards = 215
		lp.weapon_rarity = 3
		lp.ability_rarity = 2
		lp.rune_id = "shield_ward"
		lp.blessing_timer = 12.5
		lp.move_ab_cd = 2.4
		lp.active_perks.assign(["vampiric_edge", "swift_wind"])
		lp.apply_spirit_scroll("flame_scroll")
		lp.overcharge = 100.0
		lp.sync_inventory_now()
		gw.spawn_supply_drop_authority(Vector3(4.0, float(_terrain_math.get_height(4.0, 8.0)), 8.0))
		gw.request_ping(lp.entity_id, lp.team_id, Vector3(-6.0, float(_terrain_math.get_height(-6.0, -8.0)), -8.0), lp.display_name)
		if gw.has_method("try_accept_bounty_contract"):
			gw.call("try_accept_bounty_contract", lp)
		gw.hud.show_boss_bar_forced = true
		gw.hud.flash_hitmarker(false, true)
		gw.hud.flash_damage_taken(lp.global_position + Vector3(12.0, 0.0, -4.0), 140.0, false)
		gw.hud.push_combat_popup("CRITICAL HIT! • 312 DMG", Color(1.0, 0.86, 0.24))
		gw.hud.refresh_player_stats(lp)
		gw.hud.refresh_world_status()

	for _f in range(8):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var hud_img := root.get_texture().get_image()
	hud_img.save_png(dir_path.path_join("04_gameplay_hud.png"))

	# 05_minimap.png: crisp cropped focus of top-right Minimap + Partner card + Duo Legend
	var img_w := hud_img.get_width()
	var img_h := hud_img.get_height()
	var mm_w := mini(img_w, int(round(float(img_w) * 0.34)))
	var mm_h := mini(img_h, int(round(float(img_h) * 0.56)))
	var mm_crop := hud_img.get_region(Rect2i(img_w - mm_w, 0, mm_w, mm_h))
	mm_crop.save_png(dir_path.path_join("05_minimap.png"))

	# 07_compass.png: crisp cropped focus of top-center Compass + Zone + Boss HP Banner
	var cmp_w := mini(img_w, int(round(float(img_w) * 0.52)))
	var cmp_h := mini(img_h, int(round(float(img_h) * 0.28)))
	var cmp_crop := hud_img.get_region(Rect2i(int((img_w - cmp_w) / 2), 0, cmp_w, cmp_h))
	cmp_crop.save_png(dir_path.path_join("07_compass.png"))

	# 06_full_map.png
	gw.trigger_spirit_express_docking_authority()
	gw.trigger_tidal_treasure_drift_authority(0)
	if gw.has_method("init_hot_zone_for_seed"):
		gw.call("init_hot_zone_for_seed", 12345)
	if gw.has_method("spawn_airship_parachute_crate"):
		gw.call("spawn_airship_parachute_crate", Vector2(58.0, -48.0))
	if lp != null:
		lp.clockwork_scout_timer = 14.0
		if gw.has_method("try_accept_bounty_contract"):
			gw.call("try_accept_bounty_contract", lp)
		var dp_map: Node3D = gw.get_partner_combatant() as Node3D if gw.has_method("get_partner_combatant") else null
		if is_instance_valid(dp_map):
			dp_map.global_position = Vector3(-92.0, float(_terrain_math.get_height(-92.0, 58.0)) + 0.1, 58.0)
	gw.hud.set_map_open(true)
	gw.hud.refresh_world_status()
	for _f in range(3):
		await process_frame
	# Keep Full Map unobstructed so all 5 Biomes, 5 Forges, 4 Watchtower 'W' pins & live Catbus pin read cleanly with zero overlap!
	gw.hud._full_map.notification(Control.NOTIFICATION_MOUSE_EXIT)
	for _f in range(4):
		await process_frame
	root.get_texture().get_image().save_png(dir_path.path_join("06_full_map.png"))
	gw.hud.set_map_open(false)

	# 08_forge_modal.png
	if lp != null and not gw.world_builder.forges.is_empty():
		gw.forge_ui.open_forge(gw.world_builder.forges[0], lp, false)
	for _f in range(5):
		await process_frame
	root.get_texture().get_image().save_png(dir_path.path_join("08_forge_modal.png"))
	gw.forge_ui.close_forge()

	# 09_pause_menu.png
	gw.hud.set_pause_open(true)
	for _f in range(5):
		await process_frame
	root.get_texture().get_image().save_png(dir_path.path_join("09_pause_menu.png"))
	gw.hud.set_pause_open(false)

	# 10_match_summary_podium.png (& Wave 2 w2_03_victory_progression.png at 1920x1080)
	if lp != null:
		lp.kills = 7
		lp.assists = 2
		lp.damage_dealt = 2480.0
		lp.weapon_rarity = 3
		gw.local_biomes_visited = 4
		gw.local_shrines_claimed = 2
		gw.local_forges_crafted = 2
		gw.local_duo_assists = 2
		gw.completed_contracts_count = 1
		gw.duo_harmony_count = 1
		gw._show_match_over_local(lp.team_id, lp.display_name)
	for _f in range(12):
		await process_frame
	var pod_img := root.get_texture().get_image()
	pod_img.save_png(dir_path.path_join("10_match_summary_podium.png"))
	if w == 1920:
		pod_img.save_png(dir_path.path_join("w2_03_victory_progression.png"))
		print("[SHOWCASE] Saved ", dir_path.path_join("w2_03_victory_progression.png"))

	gw.queue_free()
	_cfg.solo_duo_partner = false
	await process_frame

	# Wave 3 Showcase Live Shot (1920x1080): Enterable Hero Building (open doorways!) + Watchtower Ruin + Viaduct Spirit Express + Nausicaa Wind Glider!
	if w == 1920:
		_cfg.time_of_day = "morning"
		_cfg.match_pace = "standard"
		_cfg.selected_gender = "female"
		_cfg.selected_class = "hunter"
		_cfg.selected_outfit = "nausicaa_glider"
		_cfg.selected_skin = "royal_azure"
		_cfg.selected_back_acc = "none"
		_cfg.selected_headgear = "none"
		_net.start_solo(4)
		var gw_w3: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
		root.add_child(gw_w3)
		for _f in range(8):
			await process_frame
		var lp_w3: Node3D = gw_w3.local_player as Node3D
		if is_instance_valid(lp_w3) and gw_w3.world_builder != null:
			# Position Spirit Express Train prominently on the sweeping Stone Viaduct visible right across the left-center Golden Dunes span!
			gw_w3.world_builder.spirit_express_docked = true
			gw_w3.world_builder.update_spirit_express_pose(0.62)
			# Position gliding Nausicaa Hero high above Oasis Bazaar Forge #5 (clear of palm canopy!) looking NNW across ALL 4 Wave 3 highlights:
			#   - Center-left foreground (28m): Enterable Oasis Adobe Bazaar (246.5, 5.4, 184.5) showing wide-open sunlit archways + cupola!
			#   - Right-midground (72m): SE Vertical Watchtower Ruin (292.0, 14.4, 148.0) on Golden Dunes ridge w/ glowing cyan Updraft Crystal!
			#   - Left-center midground: 96-Arch Elevated Stone Viaduct & red-gold Spirit Express Train at angle 0.62 rad (175.0, y, 125.0)!
			#   - Foreground: Nausicaa gliding cleanly in open sky on procedural Mehve Wind Glider w/ live GliderPromptPanel HUD!
			var glide_pos := Vector3(254.0, 17.6, 212.0)
			var look_tgt := Vector3(246.0, 12.6, 142.0)
			var to_tgt: Vector3 = look_tgt - glide_pos
			lp_w3.global_position = glide_pos
			lp_w3.velocity = Vector3(0.0, -1.2, 0.0)
			lp_w3.move_and_slide()
			lp_w3._cam_yaw = atan2(-to_tgt.x, -to_tgt.z)
			lp_w3._cam_pitch = -0.07
			lp_w3._visual_yaw = lp_w3._cam_yaw + PI
			if lp_w3._visual_pivot != null:
				lp_w3._visual_pivot.rotation.y = lp_w3._visual_yaw
			lp_w3._glider_deploy_cd = 0.0
			lp_w3.try_toggle_glider(true)
			lp_w3._glider_unfurl_t = 1.0
			lp_w3._glider_bank_roll = 0.12
			lp_w3.set_physics_process(false)
			if gw_w3.storm_zone != null:
				gw_w3.storm_zone.visible = false
			gw_w3.hud.refresh_player_stats(lp_w3)
			gw_w3.hud.refresh_world_status()
			# Wait ~0.6s so initial deploy burst VFX fades cleanly, leaving crisp Mehve wings & wingtip trails!
			for _f in range(36):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var w3_img := root.get_texture().get_image()
			w3_img.save_png(MODELS_DIR.path_join("64_wave3_living_world_glider_viaduct.png"))
			w3_img.save_png(dir_path.path_join("64_wave3_living_world_glider_viaduct.png"))
			print("[SHOWCASE] Saved ", dir_path.path_join("64_wave3_living_world_glider_viaduct.png"), " size=", w3_img.get_size())
		gw_w3.queue_free()
		await process_frame

		# Round 53 Showcase Live Shot (1920x1080): Northern Calcifer Volcanic Caldera + Magma Colossus Boss #3 + Enterable Obsidian Hall + Thermal Geysers + Caldera Lantern Shrine + Ember Cedars + Golden Gust WeatherStatusPill!
		_cfg.time_of_day = "morning"
		_cfg.match_pace = "standard"
		_cfg.selected_gender = "female"
		_cfg.selected_class = "mage"
		_cfg.selected_outfit = "nausicaa_glider"
		_cfg.selected_skin = "royal_azure"
		_cfg.selected_back_acc = "none"
		_cfg.selected_headgear = "none"
		_net.start_solo(4)
		var gw_r53: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
		root.add_child(gw_r53)
		for _f in range(8):
			await process_frame
		var lp_r53: Node3D = gw_r53.local_player as Node3D
		if is_instance_valid(lp_r53) and gw_r53.world_builder != null:
			# Frame ALL Round 53 Caldera highlights unobstructed in one cinematic sweep from the SW rim looking ENE across:
			#   - Left-foreground (23m): Regional Shrine #5 (Caldera Lantern Shrine at (-34, 10.2, -310) w/ glowing CalderaEmberCore)
			#   - Center (38m): World Boss #3 (Calcifer Magma Colossus at (-6, 6.2, -308) on flat r=34m obsidian basin, facing camera!)
			#   - Right-foreground (48m): Volcanic Thermal Geyser (geyser_sw_pass at (2, y, -286) steaming into Golden Gust sky!)
			#   - Center-right midground: Enterable Calcifer Obsidian Hall ((70, 11.4, -312), open +Z archway facing straight into basin!)
			#   - Horizon: Dark obsidian basalt caldera rim with crisp glowing lava fissures & Ember Cedars!
			if is_instance_valid(gw_r53.world_boss_magma):
				gw_r53.world_boss_magma.set_physics_process(false)
				gw_r53.world_boss_magma.global_position = Vector3(6.0, 6.2, -324.0)
				gw_r53.world_boss_magma.rotation = Vector3(0.0, -0.82, 0.0)
			# Trigger Golden Gust dynamic weather + Caldera Ember Shrine blessing so WeatherStatusPill & Blessing strip display live with zero overlap!
			gw_r53.set_dynamic_weather("golden_gust")
			gw_r53._caldera_shrine_cd = 0.0
			gw_r53.try_claim_caldera_shrine(lp_r53)
			var r53_gy_here: float = float(_terrain_math.get_height(-30.0, -290.0))
			var r53_gy_back: float = float(_terrain_math.get_height(-37.0, -287.0))
			var r53_pos := Vector3(-30.0, maxf(r53_gy_here, r53_gy_back) + 4.8, -290.0)
			var r53_look := Vector3(18.0, 8.4, -314.0)
			var r53_to: Vector3 = r53_look - r53_pos
			lp_r53.global_position = r53_pos
			lp_r53.velocity = Vector3(0.0, -1.0, 0.0)
			lp_r53.move_and_slide()
			lp_r53._cam_yaw = atan2(-r53_to.x, -r53_to.z)
			lp_r53._cam_pitch = -0.19
			lp_r53._visual_yaw = lp_r53._cam_yaw + PI
			if lp_r53._visual_pivot != null:
				lp_r53._visual_pivot.rotation.y = lp_r53._visual_yaw
			lp_r53._glider_deploy_cd = 0.0
			lp_r53.try_toggle_glider(true)
			lp_r53._glider_unfurl_t = 1.0
			lp_r53._glider_bank_roll = -0.06
			lp_r53.set_physics_process(false)
			if gw_r53.storm_zone != null:
				gw_r53.storm_zone.visible = false
			gw_r53.hud.show_boss_bar_forced = true
			gw_r53.hud.refresh_player_stats(lp_r53)
			gw_r53.hud.refresh_world_status()
			# Clear transient mid-screen toast banners so Caldera Boss #3 & rim landmarks stay 100% unobstructed!
			if "_combat_popups" in gw_r53.hud:
				gw_r53.hud._combat_popups.clear()
			for _f in range(36):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var r53_img := root.get_texture().get_image()
			r53_img.save_png(MODELS_DIR.path_join("65_round53_volcanic_caldera_boss3.png"))
			r53_img.save_png(dir_path.path_join("65_round53_volcanic_caldera_boss3.png"))
			print("[SHOWCASE] Saved ", dir_path.path_join("65_round53_volcanic_caldera_boss3.png"), " size=", r53_img.get_size())
		gw_r53.queue_free()
		await process_frame

		# Round 54 Showcase Live Shot #1 (1920x1080): Hero gliding up to Laputa Floating Sky Citadel (+44m) w/ Levitation Crystal, 4 open colonnade archways, Dive Rings & Golden Sky-Lift Towers below!
		_cfg.time_of_day = "morning"
		_cfg.match_pace = "standard"
		_cfg.selected_gender = "female"
		_cfg.selected_class = "hunter"
		_cfg.selected_outfit = "nausicaa_glider"
		_cfg.selected_skin = "royal_azure"
		_cfg.selected_back_acc = "none"
		_cfg.selected_headgear = "none"
		_net.start_solo(4)
		var gw_r54_sky: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
		root.add_child(gw_r54_sky)
		for _f in range(8):
			await process_frame
		var lp_r54_sky: Node3D = gw_r54_sky.local_player as Node3D
		if is_instance_valid(lp_r54_sky) and gw_r54_sky.world_builder != null:
			# Clear transient clouds directly blocking camera-to-Laputa sightline if any
			var sky_pos := Vector3(48.0, 31.2, 14.0)
			var sky_look := Vector3(64.5, 42.8, -26.0)
			var sky_to: Vector3 = sky_look - sky_pos
			lp_r54_sky.global_position = sky_pos
			lp_r54_sky.velocity = Vector3(0.0, -1.0, 0.0)
			lp_r54_sky.move_and_slide()
			lp_r54_sky._cam_yaw = atan2(-sky_to.x, -sky_to.z)
			lp_r54_sky._cam_pitch = 0.16
			lp_r54_sky._visual_yaw = lp_r54_sky._cam_yaw + PI
			if lp_r54_sky._visual_pivot != null:
				lp_r54_sky._visual_pivot.rotation.y = lp_r54_sky._visual_yaw
			lp_r54_sky._glider_deploy_cd = 0.0
			lp_r54_sky.try_toggle_glider(true)
			lp_r54_sky._glider_unfurl_t = 1.0
			lp_r54_sky._glider_bank_roll = 0.08
			lp_r54_sky.set_physics_process(false)
			if gw_r54_sky.storm_zone != null:
				gw_r54_sky.storm_zone.visible = false
			gw_r54_sky.hud.refresh_player_stats(lp_r54_sky)
			gw_r54_sky.hud.refresh_world_status()
			if "_combat_popups" in gw_r54_sky.hud:
				gw_r54_sky.hud._combat_popups.clear()
			for _f in range(36):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var r54_sky_img := root.get_texture().get_image()
			r54_sky_img.save_png(MODELS_DIR.path_join("66_round54_laputa_sky_citadel_live.png"))
			r54_sky_img.save_png(dir_path.path_join("66_round54_laputa_sky_citadel_live.png"))
			print("[SHOWCASE] Saved ", dir_path.path_join("66_round54_laputa_sky_citadel_live.png"), " size=", r54_sky_img.get_size())
		gw_r54_sky.queue_free()
		await process_frame

		# Round 54 Showcase Live Shot #2 (1920x1080): Crown Forge Cozy Tour w/ 3 Turnip-Head Training Dummies (10m/18m/28m), Frost & Ember Tactical Barrels & live TrainingDpsPanel HUD!
		_cfg.time_of_day = "morning"
		_cfg.match_pace = "explore"
		_cfg.selected_gender = "female"
		_cfg.selected_class = "hunter"
		_cfg.selected_outfit = "fio_sea_mechanic"
		_cfg.selected_skin = "royal_azure"
		_cfg.selected_back_acc = "none"
		_cfg.selected_headgear = "none"
		_net.start_solo(0)
		var gw_r54_tr: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
		root.add_child(gw_r54_tr)
		for _f in range(8):
			await process_frame
		var lp_r54_tr: Node3D = gw_r54_tr.local_player as Node3D
		if is_instance_valid(lp_r54_tr) and gw_r54_tr.world_builder != null:
			gw_r54_tr.spawn_training_dummies_at_crown()
			# Bring the 2 local Crown Forge barrels cleanly to the flanks of the sunlit range so Frost Crystal + Ember Magma barrels frame the 3 Turnip-Head Dummies!
			var crown_p: Vector3 = _cfg.POI_LOCATIONS[0]["pos"]
			var frost_b: Node3D = null
			var ember_b: Node3D = null
			for tb_s in gw_r54_tr.world_builder.tactical_barrels:
				if is_instance_valid(tb_s):
					if frost_b == null and String(tb_s.get("prop_kind")) == "frost_barrel":
						frost_b = tb_s as Node3D
					elif ember_b == null and String(tb_s.get("prop_kind")) == "ember_barrel":
						ember_b = tb_s as Node3D
			if is_instance_valid(frost_b):
				var fx := crown_p.x - 12.6
				var fz := crown_p.z + 3.4
				frost_b.global_position = Vector3(fx, float(_terrain_math.get_height(fx, fz)) - 0.02, fz)
			if is_instance_valid(ember_b):
				var ex := crown_p.x - 14.2
				var ez := crown_p.z - 1.6
				ember_b.global_position = Vector3(ex, float(_terrain_math.get_height(ex, ez)) - 0.02, ez)
			var stand_tr := Vector3(crown_p.x - 6.8, float(_terrain_math.get_height(crown_p.x - 6.8, crown_p.z + 3.2)) + 0.06, crown_p.z + 3.2)
			var look_tr := Vector3(crown_p.x - 18.5, float(_terrain_math.get_height(crown_p.x - 18.5, crown_p.z + 0.8)) + 1.35, crown_p.z + 0.8)
			var to_tr: Vector3 = look_tr - stand_tr
			lp_r54_tr.global_position = stand_tr
			lp_r54_tr.velocity = Vector3.ZERO
			lp_r54_tr._cam_yaw = atan2(-to_tr.x, -to_tr.z)
			lp_r54_tr._cam_pitch = -0.05
			lp_r54_tr._visual_yaw = lp_r54_tr._cam_yaw + PI
			if lp_r54_tr._visual_pivot != null:
				lp_r54_tr._visual_pivot.rotation.y = lp_r54_tr._visual_yaw
			# Fire live training hits on Dummy #0 so TrainingDpsPanel HUD shows crisp rolling DPS + HEADSHOT badge!
			if not gw_r54_tr.world_builder.training_dummies.is_empty():
				var dm_s: Node3D = gw_r54_tr.world_builder.training_dummies[0] as Node3D
				if is_instance_valid(dm_s) and dm_s.has_method("take_prop_damage"):
					dm_s.call("take_prop_damage", 210.0, lp_r54_tr, dm_s.global_position + Vector3(0.0, 1.05, 0.0), false, false)
					dm_s.call("take_prop_damage", 284.0, lp_r54_tr, dm_s.global_position + Vector3(0.0, 1.56, 0.0), true, false)
			if gw_r54_tr.storm_zone != null:
				gw_r54_tr.storm_zone.visible = false
			if gw_r54_tr.hud != null:
				if gw_r54_tr.hud._first_match_guide_panel != null:
					gw_r54_tr.hud._first_match_guide_panel.visible = false
				gw_r54_tr.hud.refresh_player_stats(lp_r54_tr)
				gw_r54_tr.hud.refresh_world_status()
				if "_combat_popups" in gw_r54_tr.hud:
					gw_r54_tr.hud._combat_popups.clear()
			for _f in range(14):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var r54_tr_img := root.get_texture().get_image()
			r54_tr_img.save_png(MODELS_DIR.path_join("67_round54_cozy_training_dummies_barrels.png"))
			r54_tr_img.save_png(dir_path.path_join("67_round54_cozy_training_dummies_barrels.png"))
			print("[SHOWCASE] Saved ", dir_path.path_join("67_round54_cozy_training_dummies_barrels.png"), " size=", r54_tr_img.get_size())
		gw_r54_tr.queue_free()
		_cfg.match_pace = "standard"
		await process_frame

		# Round 55 Showcase Live Shot (1920x1080): Patrolling Royal Sky Airship dropping a Parachute Supply Crate over Hot-Zone Golden Forge (Crown Forge) w/ Guild Bounty Notice Board, [F] TacticalSpecialSlot & live BountyTrackerPanel HUD!
		_cfg.time_of_day = "morning"
		_cfg.match_pace = "standard"
		_cfg.selected_gender = "female"
		_cfg.selected_class = "hunter"
		_cfg.selected_outfit = "nausicaa_glider"
		_cfg.selected_skin = "royal_azure"
		_cfg.selected_back_acc = "none"
		_cfg.selected_headgear = "none"
		_net.start_solo(4)
		var gw_r55: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
		root.add_child(gw_r55)
		for _f in range(8):
			await process_frame
		var lp_r55: Node3D = gw_r55.local_player as Node3D
		if is_instance_valid(lp_r55) and gw_r55.world_builder != null:
			# Clear any stale initial random-seed kill-feed notices & set Crown Forge (POI #0) as the Hot-Zone Golden Forge everywhere!
			if gw_r55.hud != null and "_feed_vbox" in gw_r55.hud and is_instance_valid(gw_r55.hud._feed_vbox):
				for fch in gw_r55.hud._feed_vbox.get_children():
					fch.queue_free()
			gw_r55.hot_zone_poi_idx = 0
			if gw_r55.has_method("init_hot_zone_for_seed"):
				gw_r55.call("init_hot_zone_for_seed", 1)
			elif gw_r55.world_builder.has_method("set_hot_zone_poi_visual"):
				gw_r55.world_builder.call("set_hot_zone_poi_visual", 0)
			if gw_r55.hud != null and gw_r55.hud.has_method("push_kill_feed"):
				gw_r55.hud.push_kill_feed("🔥 HOT ZONE GOLDEN FORGE: Crown Forge (ป้อมปราการกลาง) — หีบ +35%% Shards • หลอมไว +20%%!", Color(1.0, 0.86, 0.24))
			# Pause Airship orbit briefly & pose Royal Sky Airship prominently in crisp 3/4 broadside profile soaring cleanly above Crown Forge!
			gw_r55.world_builder.set_process(false)
			if is_instance_valid(gw_r55.world_builder.sky_airship_node):
				var air_n55: Node3D = gw_r55.world_builder.sky_airship_node
				air_n55.position = Vector3(-4.5, 29.0, -18.0)
				air_n55.rotation = Vector3(0.0, 0.92, 0.04)
			# Clear transient clouds near Crown Forge so the Royal Sky Airship & Parachute Crate read crisply against blue sky!
			var cld_r55: Node3D = gw_r55.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
			if is_instance_valid(cld_r55):
				cld_r55.visible = false
			# Spawn live Parachute Supply Crate mid-descent directly beneath the Royal Sky Airship over the Hot-Zone Golden Forge!
			if gw_r55.has_method("spawn_airship_parachute_crate"):
				var cr55: Node3D = gw_r55.call("spawn_airship_parachute_crate", Vector2(0.8, 1.5)) as Node3D
				if is_instance_valid(cr55):
					cr55.position = Vector3(0.8, 15.2, 1.5)
					cr55.set_meta("fall_speed", 0.0)
			# Activate live Guild Bounty Contract so Top-Left BountyTrackerPanel displays cleanly alongside Bottom-Center [F] TacticalSpecialSlot!
			if gw_r55.has_method("try_accept_bounty_contract"):
				gw_r55.call("try_accept_bounty_contract", lp_r55)
			# Stand cleanly on the wide-open South Crown Forge plaza outside the r=21m Hot-Zone ring looking North across:
			#   - Right-foreground (~8m): Guild Bounty Notice Board #0 at (7.2, 6.5, 16.0)
			#   - Center-midground (~20m): Hot-Zone Golden Forge (0, 6.5, 0) + all 3 concentric golden sky aura rings & pillar
			#   - Center-sky: Descending Parachute Supply Crate w/ striped ParachuteCanopy & golden flare beam
			#   - Upper-sky: Patrolling Royal Sky Airship in crisp 3/4 profile!
			var stand_r55 := Vector3(1.2, float(_terrain_math.get_height(1.2, 20.5)) + 0.06, 20.5)
			var look_r55 := Vector3(0.8, 14.5, -4.0)
			var to_r55: Vector3 = look_r55 - stand_r55
			lp_r55.global_position = stand_r55
			lp_r55.velocity = Vector3.ZERO
			lp_r55._cam_yaw = atan2(-to_r55.x, -to_r55.z)
			lp_r55._cam_pitch = 0.22
			lp_r55._visual_yaw = lp_r55._cam_yaw + PI
			if lp_r55._visual_pivot != null:
				lp_r55._visual_pivot.rotation.y = lp_r55._visual_yaw
			lp_r55.hp = 1280.0
			lp_r55.armor = 920.0
			lp_r55.shards = 185
			lp_r55.weapon_rarity = 3
			lp_r55.tactical_f_cd = 0.0
			lp_r55.sync_inventory_now()
			if gw_r55.storm_zone != null:
				gw_r55.storm_zone.visible = false
			if gw_r55.hud != null:
				if gw_r55.hud._first_match_guide_panel != null:
					gw_r55.hud._first_match_guide_panel.visible = false
				gw_r55.hud.refresh_player_stats(lp_r55)
				gw_r55.hud.refresh_world_status()
				if "_combat_popups" in gw_r55.hud:
					gw_r55.hud._combat_popups.clear()
			for _f in range(14):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var r55_img := root.get_texture().get_image()
			r55_img.save_png(MODELS_DIR.path_join("68_round55_sky_airship_hotzone_bounty.png"))
			r55_img.save_png(dir_path.path_join("68_round55_sky_airship_hotzone_bounty.png"))
			print("[SHOWCASE] Saved ", dir_path.path_join("68_round55_sky_airship_hotzone_bounty.png"), " size=", r55_img.get_size())
		gw_r55.queue_free()
		await process_frame


func _capture_r56_showcase_1080() -> void:
	var r56_dir: String = OUT_DIR.path_join("r56")
	DirAccess.make_dir_recursive_absolute(r56_dir)

	# 1. r56_01_sky_calcifer_atelier.png (1920x1080): Bright Morning Ghibli Atelier Showcase displaying BOTH new Round 56 fashion themes!
	#    Left: sky_armada_pegasus (sky_braids) + SheetaSkyCaptain (front 3/4 + rear 3/4 w/ airship_propeller_pack) + Blue Chicken (sky_pilot)
	#    Right: Blue Chicken (calcifer_hoodie) + CalciferForgeSmith (front 3/4 w/ calcifer_ember_crown & calcifer_lantern) + calcifer_hearth_pony (calcifer_tuft)
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 26.5
	cam.look_at_from_position(Vector3(0.0, 1.62, 10.65), Vector3(0.0, 0.94, 0.25), Vector3.UP)

	var m_sky := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(-3.38, 0.0, -0.25), Vector3(0.0, 28.0, 0.0), 0.48)
	if m_sky != null:
		_skin_applier.equip_warhorse_armor(m_sky, "royal_azure", "sky_armada_pegasus", "sky_braids")
		_play_clip(m_sky, ["AnimalArmature|Idle"], 0.14)

	var sh_front_b: Dictionary = _skin_applier.build_dressed_hero("female", "hunter", "sheeta_sky_captain", "royal_azure", true, "airship_propeller_pack", "none")
	if sh_front_b["node"] != null:
		var sh_f := sh_front_b["node"] as Node3D
		sh_f.position = Vector3(-2.02, 0.0, 0.45)
		sh_f.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage.add_child(sh_f)
		_play_clip(sh_f, ["Idle", "Idle_Bow"], 0.16)

	var sh_rear_b: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sheeta_sky_captain", "royal_azure", true, "airship_propeller_pack", "none")
	if sh_rear_b["node"] != null:
		var sh_r := sh_rear_b["node"] as Node3D
		sh_r.position = Vector3(-0.84, 0.0, 0.35)
		sh_r.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		stage.add_child(sh_r)
		_play_clip(sh_r, ["Idle", "Idle_Staff"], 0.14)

	var ch_ps := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps != null:
		var ch_sky := ch_ps.instantiate() as Node3D
		ch_sky.position = Vector3(0.22, 0.0, 1.35)
		ch_sky.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		_skin_applier.apply_chicken_style(ch_sky, "sky_captain_cerulean", "wizard", "sky_pilot")
		stage.add_child(ch_sky)
		_play_clip(ch_sky, ["Idle"], 0.16)

		var ch_cal := ch_ps.instantiate() as Node3D
		ch_cal.position = Vector3(1.14, 0.0, 1.35)
		ch_cal.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		_skin_applier.apply_chicken_style(ch_cal, "calcifer_ember_glow", "wizard", "calcifer_hoodie")
		stage.add_child(ch_cal)
		_play_clip(ch_cal, ["Idle"], 0.28)

	var cf_front_b: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "calcifer_forge_smith", "royal_azure", true, "calcifer_lantern", "calcifer_ember_crown")
	if cf_front_b["node"] != null:
		var cf_f := cf_front_b["node"] as Node3D
		cf_f.position = Vector3(2.16, 0.0, 0.45)
		cf_f.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		stage.add_child(cf_f)
		_play_clip(cf_f, ["Idle_Axe", "Idle"], 0.16)

	var m_cal := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage, Vector3(3.42, 0.0, -0.25), Vector3(0.0, -28.0, 0.0), 0.48)
	if m_cal != null:
		_skin_applier.equip_warhorse_armor(m_cal, "royal_azure", "calcifer_hearth_pony", "calcifer_tuft")
		_play_clip(m_cal, ["AnimalArmature|Idle"], 0.18)

	for _i in range(8):
		await process_frame
	var img_at := vp.get_texture().get_image()
	img_at.save_png(r56_dir.path_join("r56_01_sky_calcifer_atelier.png"))
	img_at.save_png(MODELS_DIR.path_join("r56_01_sky_calcifer_atelier.png"))
	print("[SHOWCASE] Saved ", r56_dir.path_join("r56_01_sky_calcifer_atelier.png"), " size=", img_at.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# 2. r56_02_chicken_egg_pony_spur.png (1920x1080): Live Crown Forge Plaza gameplay shot of Blue Chicken wearing calcifer_hoodie right after dropping a glowing ChickenStarEggBomb ([Q]) with live FormActionBanner HUD!
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "male"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "calcifer_forge_smith"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_headgear = "calcifer_ember_crown"
	_cfg.selected_back_acc = "calcifer_lantern"
	_cfg.selected_chicken_skin = "calcifer_ember_glow"
	_cfg.selected_chicken_hat = "calcifer_flame"
	_cfg.selected_chicken_outfit = "calcifer_hoodie"
	_cfg.selected_mount_skin = "calcifer_hearth_pony"
	_cfg.selected_mount_hair = "calcifer_tuft"
	_net.start_solo(4)
	var gw_ch: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_ch)
	for _f in range(8):
		await process_frame
	var lp_ch: Node3D = gw_ch.local_player as Node3D
	if is_instance_valid(lp_ch):
		if gw_ch.hud != null and "_feed_vbox" in gw_ch.hud and is_instance_valid(gw_ch.hud._feed_vbox):
			for fch in gw_ch.hud._feed_vbox.get_children():
				fch.queue_free()
		var stand_ch := Vector3(-3.8, float(_terrain_math.get_height(-3.8, 10.8)) + 0.06, 10.8)
		var look_ch := Vector3(0.5, float(_terrain_math.get_height(0.5, 0.0)) + 1.20, 0.0)
		var to_ch: Vector3 = look_ch - stand_ch
		lp_ch.global_position = stand_ch
		lp_ch.velocity = Vector3.ZERO
		lp_ch._cam_yaw = atan2(-to_ch.x, -to_ch.z)
		lp_ch._cam_pitch = -0.17
		# Angle chicken slightly 3/4 so both calcifer_hoodie face/crest & glowing ChickenStarEggBomb beside/behind it read clearly!
		lp_ch._visual_yaw = lp_ch._cam_yaw + PI - 0.55
		if lp_ch._visual_pivot != null:
			lp_ch._visual_pivot.rotation.y = lp_ch._visual_yaw
		lp_ch.life_state = 2
		lp_ch.chicken_hp = 600.0
		lp_ch.chicken_timer = 10.8
		lp_ch.cluck_count = 1
		lp_ch.chicken_peck_cd = 0.0
		lp_ch.chicken_dash_cd = 0.0
		lp_ch.chicken_egg_cd = 0.0
		lp_ch._refresh_state_visuals()
		lp_ch.try_chicken_egg_bomb()
		# Place egg visibly on the right-front-flank of the chicken & expand telegraph ring nicely for maximum readability!
		if not gw_ch.active_chicken_eggs.is_empty():
			var egg_vis: Node3D = gw_ch.active_chicken_eggs[0] as Node3D
			if is_instance_valid(egg_vis):
				var egg_p := stand_ch + Vector3(1.35, 0.0, -0.45)
				egg_p.y = float(_terrain_math.get_height(egg_p.x, egg_p.z)) + 0.08
				egg_vis.global_position = egg_p
				egg_vis.set_meta("fuse_left", 0.36)
				gw_ch._update_chicken_eggs(0.04)
				egg_vis.set_meta("fuse_left", 9.0)
		# Position a chasing enemy bot in Crown Forge plaza background (~6m away) for dynamic combat storytelling!
		var foe_ch: Node3D = gw_ch.combatants.get(100) as Node3D
		if is_instance_valid(foe_ch):
			var foe_p := Vector3(-1.4, float(_terrain_math.get_height(-1.4, 5.2)) + 0.06, 5.2)
			foe_ch.global_position = foe_p
			foe_ch.set_physics_process(false)
			var to_lp_f: Vector3 = stand_ch - foe_p
			foe_ch._visual_yaw = atan2(to_lp_f.x, to_lp_f.z)
			if foe_ch._visual_pivot != null:
				foe_ch._visual_pivot.rotation.y = foe_ch._visual_yaw
		lp_ch.chicken_egg_cd = 5.4
		lp_ch.set_physics_process(false)
		if gw_ch.storm_zone != null:
			gw_ch.storm_zone.visible = false
		if gw_ch.hud != null:
			if gw_ch.hud._first_match_guide_panel != null:
				gw_ch.hud._first_match_guide_panel.visible = false
			gw_ch.hud.refresh_player_stats(lp_ch)
			gw_ch.hud.refresh_world_status()
			if "_combat_popups" in gw_ch.hud:
				gw_ch.hud._combat_popups.clear()
		for _f in range(10):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_ch := root.get_texture().get_image()
		img_ch.save_png(r56_dir.path_join("r56_02_chicken_egg_pony_spur.png"))
		img_ch.save_png(MODELS_DIR.path_join("r56_02_chicken_egg_pony_spur.png"))
		print("[SHOWCASE] Saved ", r56_dir.path_join("r56_02_chicken_egg_pony_spur.png"), " size=", img_ch.get_size())
	gw_ch.queue_free()
	await process_frame


func _capture_r56_showcase_720() -> void:
	var r56_dir: String = OUT_DIR.path_join("r56")
	DirAccess.make_dir_recursive_absolute(r56_dir)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	await process_frame
	await process_frame

	# 3. r56_03_pony_spur_hud_1280x720.png (1280x720): Live 720p gameplay shot of SheetaSkyCaptain riding sky_armada_pegasus (sky_braids!) mid-MountGallopSpurFX golden hoof-sparks with Mounted FormActionBanner HUD proving zero HUD overlap at 720p!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "airship_propeller_pack"
	_cfg.selected_headgear = "none"
	_cfg.selected_chicken_skin = "sky_captain_cerulean"
	_cfg.selected_chicken_hat = "cloud_beret"
	_cfg.selected_chicken_outfit = "sky_pilot"
	_cfg.selected_mount_skin = "sky_armada_pegasus"
	_cfg.selected_mount_hair = "sky_braids"
	_net.start_solo(4)
	var gw_mt: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_mt)
	for _f in range(8):
		await process_frame
	var lp_mt: Node3D = gw_mt.local_player as Node3D
	if is_instance_valid(lp_mt):
		if gw_mt.hud != null and "_feed_vbox" in gw_mt.hud and is_instance_valid(gw_mt.hud._feed_vbox):
			for fch in gw_mt.hud._feed_vbox.get_children():
				fch.queue_free()
		var stand_mt := Vector3(-6.2, float(_terrain_math.get_height(-6.2, 12.2)) + 0.06, 12.2)
		var look_mt := Vector3(2.2, float(_terrain_math.get_height(2.2, -1.0)) + 1.5, -1.0)
		var to_mt: Vector3 = look_mt - stand_mt
		lp_mt.global_position = stand_mt
		lp_mt.velocity = Vector3.ZERO
		lp_mt._cam_yaw = atan2(-to_mt.x, -to_mt.z)
		lp_mt._cam_pitch = -0.13
		# Turn pony ~62 deg oblique so Sheeta's airship_propeller_pack, sky_armada_pegasus wings, sky_braids hair AND trailing golden hoof-sparks are ALL vividly visible!
		lp_mt._visual_yaw = lp_mt._cam_yaw + PI - 1.08
		if lp_mt._visual_pivot != null:
			lp_mt._visual_pivot.rotation.y = lp_mt._visual_yaw
		lp_mt._set_mount_authority(true)
		lp_mt.update_mount_gait_for_speed(15.5, false, 0.016)
		if lp_mt._horse_anim != null and lp_mt._horse_anim.has_animation("AnimalArmature|Gallop"):
			lp_mt._horse_anim.play("AnimalArmature|Gallop")
			lp_mt._horse_anim.advance(0.18)
		lp_mt.hp = 1320.0
		lp_mt.armor = 940.0
		lp_mt.shards = 165
		lp_mt.weapon_rarity = 3
		lp_mt.mount_spur_cd = 0.0
		lp_mt.mount_vault_cd = 0.0
		lp_mt.try_mount_gallop_spur()
		lp_mt.set_physics_process(false)
		if gw_mt.storm_zone != null:
			gw_mt.storm_zone.visible = false
		if gw_mt.hud != null:
			if gw_mt.hud._first_match_guide_panel != null:
				gw_mt.hud._first_match_guide_panel.visible = false
			gw_mt.hud.refresh_player_stats(lp_mt)
			gw_mt.hud.refresh_world_status()
			if "_combat_popups" in gw_mt.hud:
				gw_mt.hud._combat_popups.clear()
		for _f in range(5):
			await process_frame
		# Trigger a fresh golden hoof-spark burst right before capture so sparks streak brightly in mid-motion!
		lp_mt._spawn_mount_spur_sparks_local(lp_mt.global_position, 14)
		for _f in range(4):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_mt := root.get_texture().get_image()
		img_mt.save_png(r56_dir.path_join("r56_03_pony_spur_hud_1280x720.png"))
		img_mt.save_png(MODELS_DIR.path_join("r56_03_pony_spur_hud_1280x720.png"))
		print("[SHOWCASE] Saved ", r56_dir.path_join("r56_03_pony_spur_hud_1280x720.png"), " size=", img_mt.get_size())
	gw_mt.queue_free()
	await process_frame


func _capture_hair_showcase_1080() -> void:
	var hair_dir: String = OUT_DIR.path_join("hair")
	DirAccess.make_dir_recursive_absolute(hair_dir)

	# 1. hair_01_atelier_hair_tab.png (1920x1080): Live main_menu.tscn Ghibli Atelier on the brand-new 💇 ทรงผม tab
	#    Shows symmetrical 4x2 8-tab grid, 🎨 สีผม swatch strip (13 swatches), hairstyle cards, AND close-up 3D SheetaSkyCaptain wearing fluffy_twintails in sakura_rose!
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "fluffy_twintails"
	_cfg.selected_hero_hair_color = "sakura_rose"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "wizard"
	_cfg.selected_chicken_outfit = "none"
	_cfg.selected_mount_skin = "sky_armada_pegasus"
	_cfg.selected_mount_hair = "sky_braids"

	var mm := (load("res://scenes/main_menu.tscn") as PackedScene).instantiate()
	root.add_child(mm)
	for _f in range(8):
		await process_frame
	mm.select_lobby_tab("locker", false)
	mm.select_locker_category("hair", false)
	mm._target_pivot_yaw = deg_to_rad(14.0)
	mm._has_target_pivot_yaw = true
	for _f in range(45):
		mm._process(0.05)
		await process_frame
	var img_at := root.get_texture().get_image()
	img_at.save_png(hair_dir.path_join("hair_01_atelier_hair_tab.png"))
	img_at.save_png(MODELS_DIR.path_join("hair_01_atelier_hair_tab.png"))
	print("[SHOWCASE] Saved ", hair_dir.path_join("hair_01_atelier_hair_tab.png"), " size=", img_at.get_size())
	mm.queue_free()
	await process_frame

	# 2. hair_02_mix_match_showcase.png (1920x1080): Live Forward+ Vulkan lineup of 6 Female & Male heroes mixing-and-matching
	#    DIFFERENT outfits + DIFFERENT standalone hairstyles + DIFFERENT hair colors + Headgear crowns on top!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 25.0
	cam.look_at_from_position(Vector3(0.0, 1.56, 8.95), Vector3(0.0, 1.06, 0.25), Vector3.UP)

	var mix_specs := [
		{"g": "female", "cls": "mage", "outfit": "sorceress", "skin": "royal_azure", "hair": "space_buns", "hcol": "lavender_mist", "hg": "none", "x": -2.95, "z": 0.18, "rot": 18.0, "anim": ["Idle", "Idle_Staff"]},
		{"g": "female", "cls": "hunter", "outfit": "sheeta_sky_captain", "skin": "royal_azure", "hair": "hime_long", "hcol": "silver_moon", "hg": "elven_crown", "x": -1.77, "z": 0.34, "rot": 12.0, "anim": ["Idle", "Idle_Bow"]},
		{"g": "male", "cls": "warrior", "outfit": "calcifer_forge_smith", "skin": "royal_azure", "hair": "howl_breeze", "hcol": "honey_blonde", "hg": "calcifer_ember_crown", "x": -0.59, "z": 0.44, "rot": 8.0, "anim": ["Idle", "Idle_Axe"]},
		{"g": "female", "cls": "warrior", "outfit": "royal_heroine", "skin": "royal_azure", "hair": "kiki_bob", "hcol": "auburn_copper", "hg": "none", "x": 0.59, "z": 0.44, "rot": -8.0, "anim": ["Idle", "Idle_Axe"]},
		{"g": "male", "cls": "hunter", "outfit": "pazu_sky_engineer", "skin": "royal_azure", "hair": "warrior_topknot", "hcol": "midnight_ink", "hg": "none", "x": 1.77, "z": 0.34, "rot": -28.0, "anim": ["Idle", "Idle_Bow"]},
		{"g": "female", "cls": "mage", "outfit": "arrietty_borrower", "skin": "royal_azure", "hair": "side_braid", "hcol": "sakura_rose", "hg": "none", "x": 2.95, "z": 0.18, "rot": -18.0, "anim": ["Idle", "Idle_Staff"]},
	]
	for sp in mix_specs:
		var b: Dictionary = _skin_applier.build_dressed_hero(
			String(sp["g"]),
			String(sp["cls"]),
			String(sp["outfit"]),
			String(sp["skin"]),
			false,
			"none",
			String(sp["hg"]),
			String(sp["hair"]),
			String(sp["hcol"])
		)
		if b["node"] != null:
			var hn := b["node"] as Node3D
			hn.position = Vector3(float(sp["x"]), 0.0, float(sp["z"]))
			hn.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
			stage.add_child(hn)
			_play_clip(hn, sp["anim"], 0.16)

	for _i in range(8):
		await process_frame
	var img_mix := vp.get_texture().get_image()
	img_mix.save_png(hair_dir.path_join("hair_02_mix_match_showcase.png"))
	img_mix.save_png(MODELS_DIR.path_join("hair_02_mix_match_showcase.png"))
	print("[SHOWCASE] Saved ", hair_dir.path_join("hair_02_mix_match_showcase.png"), " size=", img_mix.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame


func _capture_r57_showcase_1080() -> void:
	var r57_dir: String = OUT_DIR.path_join("r57")
	DirAccess.make_dir_recursive_absolute(r57_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r57_01_zipline_and_spirit_vault.png (1920x1080): Live gameplay showing Hero riding a Sky-Cable Zipline
	#    with overhead ghibli_zipline_trolley.glb, braided cable, Zipline anchor tower & Sunstone Spirit Vault ahead,
	#    plus visible VaultKeyBadge (🔑 กุญแจนิรภัย x1) & live Zipline FormActionBanner HUD!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "kodama_lantern_wreath"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "wizard"
	_cfg.selected_chicken_outfit = "frog_raincoat"
	_cfg.selected_mount_skin = "sky_armada_pegasus"
	_cfg.selected_mount_hair = "sky_braids"
	_net.start_solo(4)

	var gw_r57: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r57)
	for _f in range(8):
		await process_frame

	var lp_r57: Node3D = gw_r57.local_player as Node3D
	if is_instance_valid(lp_r57) and gw_r57.world_builder != null and gw_r57.world_builder.zipline_routes.size() >= 4:
		if gw_r57.hud != null and "_feed_vbox" in gw_r57.hud and is_instance_valid(gw_r57.hud._feed_vbox):
			for fch in gw_r57.hud._feed_vbox.get_children():
				fch.queue_free()
		var cld_r57: Node3D = gw_r57.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r57):
			cld_r57.visible = false
		if gw_r57.storm_zone != null:
			gw_r57.storm_zone.visible = false

		# Board Route #3 (Sunstone <-> Oasis Bazaar) heading North (forward=false) toward Tower A (256, -84),
		# with Sunstone Autumn Spirit Vault directly beyond Tower A at (256, -124)!
		lp_r57.vault_keys = 1
		lp_r57.hp = 1420.0
		lp_r57.armor = 1120.0
		lp_r57.shards = 240
		lp_r57.weapon_rarity = 3
		lp_r57.zipline_cd = 0.0
		lp_r57.try_start_zipline(3, false, 0.072)
		var rt3: Dictionary = gw_r57.world_builder.zipline_routes[3]
		var start_w3: Vector3 = rt3["start_world"]
		var end_w3: Vector3 = rt3["end_world"]
		var cable_pt3: Vector3 = start_w3.lerp(end_w3, 0.072)
		var to_tower_a: Vector3 = start_w3 - cable_pt3
		# Dramatic oblique 3/4 side-rear camera so hero, crisp overhead ghibli_zipline_trolley.glb, taut braided golden cable,
		# full Zipline anchor tower + pulley wheel AND sunlit Sunstone Valley & Spirit Vault all read cleanly with zero occlusion!
		lp_r57._cam_yaw = atan2(-to_tower_a.x, -to_tower_a.z) + 0.56
		lp_r57._cam_pitch = -0.11
		lp_r57.set_physics_process(false)
		if gw_r57.hud != null:
			if gw_r57.hud._first_match_guide_panel != null:
				gw_r57.hud._first_match_guide_panel.visible = false
			gw_r57.hud.refresh_player_stats(lp_r57)
			gw_r57.hud.refresh_world_status()
			if "_combat_popups" in gw_r57.hud:
				gw_r57.hud._combat_popups.clear()
		# Let the initial latch puff VFX fade completely (~0.7s) so ghibli_zipline_trolley.glb & Zipline anchor tower render razor-sharp!
		for _f in range(42):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_zip := root.get_texture().get_image()
		img_zip.save_png(r57_dir.path_join("r57_01_zipline_and_spirit_vault.png"))
		img_zip.save_png(MODELS_DIR.path_join("r57_01_zipline_and_spirit_vault.png"))
		print("[SHOWCASE] Saved ", r57_dir.path_join("r57_01_zipline_and_spirit_vault.png"), " size=", img_zip.get_size())

		# 2. r57_02_full_map_ziplines_vaults.png (1920x1080): Live Full Map [M] showing freshly baked 1:1 island map,
		#    all 4 Sky-Cable Zipline dashed golden lines, all 3 Spirit Vault [V] badges (1 emerald unlocked + 2 sealed gold) & updated legend!
		lp_r57.vault_keys = 1
		gw_r57.try_unlock_spirit_vault(lp_r57, 0)
		if gw_r57.hud != null:
			if "_feed_vbox" in gw_r57.hud and is_instance_valid(gw_r57.hud._feed_vbox):
				for fch in gw_r57.hud._feed_vbox.get_children():
					fch.queue_free()
			if "_combat_popups" in gw_r57.hud:
				gw_r57.hud._combat_popups.clear()
			gw_r57.hud.set_map_open(true)
			gw_r57.hud.refresh_player_stats(lp_r57)
			gw_r57.hud.refresh_world_status()
			for _f in range(4):
				await process_frame
			gw_r57.hud._full_map.notification(Control.NOTIFICATION_MOUSE_EXIT)
			for _f in range(4):
				await process_frame
			var img_map := root.get_texture().get_image()
			img_map.save_png(r57_dir.path_join("r57_02_full_map_ziplines_vaults.png"))
			img_map.save_png(MODELS_DIR.path_join("r57_02_full_map_ziplines_vaults.png"))
			print("[SHOWCASE] Saved ", r57_dir.path_join("r57_02_full_map_ziplines_vaults.png"), " size=", img_map.get_size())
			gw_r57.hud.set_map_open(false)

	gw_r57.queue_free()
	await process_frame

	# 3. r57_03_atelier_3d_thumbs_r57_fashion.png (1920x1080): Live main_menu.tscn Ghibli Atelier on 💇 ทรงผม tab
	#    proving all 14 brand-new baked 3D hairstyle portraits display crisply on the cards while the 3D hero wears
	#    kodama_lantern_wreath and the Blue Chicken wears frog_raincoat right on the turntable!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "kodama_lantern_wreath"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "wizard"
	_cfg.selected_chicken_outfit = "frog_raincoat"
	_cfg.selected_mount_skin = "sky_armada_pegasus"
	_cfg.selected_mount_hair = "sky_braids"

	var mm_r57 := (load("res://scenes/main_menu.tscn") as PackedScene).instantiate()
	root.add_child(mm_r57)
	for _f in range(8):
		await process_frame
	mm_r57.select_lobby_tab("locker", false)
	mm_r57.select_locker_category("hair", false)
	# Frame full turntable so BOTH the 3D Hero (showing kodama_lantern_wreath & twin_braids) AND the Blue Chicken (wearing frog_raincoat!) stand crisply beside the 💇 ทรงผม 3D portrait grid!
	mm_r57._cam_mode = "hero_full"
	mm_r57._focus_chicken = false
	mm_r57._focus_mount = false
	mm_r57._spin_frozen = true
	mm_r57._has_target_pivot_yaw = false
	mm_r57._stage_zoom_offset = -0.32
	if mm_r57._showcase_pivot != null:
		mm_r57._showcase_pivot.rotation.y = deg_to_rad(-8.0)
	if mm_r57._hero_model != null and is_instance_valid(mm_r57._hero_model):
		mm_r57._hero_model.rotation_degrees.y = 142.0
	if mm_r57._chicken_model != null and is_instance_valid(mm_r57._chicken_model):
		mm_r57._chicken_model.position = Vector3(0.92, 0.0, 0.72)
		mm_r57._chicken_model.rotation_degrees = Vector3(0.0, -24.0, 0.0)
	for _f in range(45):
		mm_r57._process(0.05)
		await process_frame
	var img_r57_at := root.get_texture().get_image()
	img_r57_at.save_png(r57_dir.path_join("r57_03_atelier_3d_thumbs_r57_fashion.png"))
	img_r57_at.save_png(MODELS_DIR.path_join("r57_03_atelier_3d_thumbs_r57_fashion.png"))
	print("[SHOWCASE] Saved ", r57_dir.path_join("r57_03_atelier_3d_thumbs_r57_fashion.png"), " size=", img_r57_at.get_size())
	mm_r57.queue_free()
	await process_frame


func _capture_r58_showcase_1080() -> void:
	var r58_dir: String = OUT_DIR.path_join("r58")
	DirAccess.make_dir_recursive_absolute(r58_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r58_01_grand_tavern_2f_interior_balcony.png (1920x1080): Live gameplay standing INSIDE Crown Forge's Grand Royal Ghibli Tavern Floor 2 (y=4.55m)
	#    Shows spacious hollow 2nd-floor timber hall, glowing Upstairs Gold Chest, wide open waist-high firing windows & Front Sniper Balcony overlooking Crown Forge plaza,
	#    plus live HighGroundBadge HUD ("⬆️ ที่สูง +10% DMG • [SPACE] ร่อนปีก")!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "kiki_innkeeper_dress"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "tavern_chef_beret"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "bee_hoodie"
	_cfg.selected_mount_skin = "konpeito_star_pony"
	_cfg.selected_mount_hair = "ribbon_crown"
	_net.start_solo(4)

	var gw_r58: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r58)
	for _f in range(8):
		await process_frame

	var lp_r58: Node3D = gw_r58.local_player as Node3D
	var crown_tav: Node3D = null
	if gw_r58.world_builder != null:
		for ent_n in gw_r58.world_builder.find_children("EnterableHeroBuilding_grand_tavern_2f_*", "Node3D", true, false):
			var end_n := ent_n as Node3D
			if end_n != null and end_n.global_position.length() < 45.0:
				crown_tav = end_n
				break
		var cld_r58: Node3D = gw_r58.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r58):
			cld_r58.visible = false
	if gw_r58.storm_zone != null:
		gw_r58.storm_zone.visible = false

	if is_instance_valid(lp_r58) and is_instance_valid(crown_tav):
		if gw_r58.hud != null and "_feed_vbox" in gw_r58.hud and is_instance_valid(gw_r58.hud._feed_vbox):
			for fch in gw_r58.hud._feed_vbox.get_children():
				fch.queue_free()
		# Move nearby bots out to plaza below so one enemy is visible down in Crown Forge plaza through the Sniper Balcony!
		var foe_plaza: Node3D = gw_r58.combatants.get(100) as Node3D
		if is_instance_valid(foe_plaza):
			var fp_w: Vector3 = Vector3(4.5, float(_terrain_math.get_height(4.5, -3.5)) + 0.06, -3.5)
			foe_plaza.global_position = fp_w
			foe_plaza.set_physics_process(false)
		# Stand inside Floor 2 timber hall at local (-1.05, 4.59, -2.35) looking toward Front Sniper Balcony Archway, Upstairs Gold Chest (2.2, 4.57, -0.4), Front-Right Window & Crown Forge Plaza below!
		var stand_2f: Vector3 = crown_tav.global_transform * Vector3(-1.05, 4.59, -2.35)
		var look_2f: Vector3 = crown_tav.global_transform * Vector3(1.15, 5.10, 6.40)
		var to_2f: Vector3 = look_2f - stand_2f
		lp_r58.global_position = stand_2f
		lp_r58.life_state = 0
		lp_r58.is_gliding = false
		lp_r58.is_ziplining = false
		# Ground player onto Floor 2 timber slab so is_on_floor() & is_on_high_ground() evaluate true -> live HighGroundBadge HUD!
		for _gr_sc in range(4):
			lp_r58.velocity = Vector3(0.0, -6.0, 0.0)
			lp_r58.move_and_slide()
		lp_r58.velocity = Vector3.ZERO
		lp_r58._cam_yaw = atan2(-to_2f.x, -to_2f.z)
		lp_r58._cam_pitch = -0.10
		lp_r58._visual_yaw = lp_r58._cam_yaw + PI + 0.25
		if lp_r58._visual_pivot != null:
			lp_r58._visual_pivot.rotation.y = lp_r58._visual_yaw
		if lp_r58._cam_pivot != null:
			lp_r58._cam_pivot.rotation = Vector3(lp_r58._cam_pitch, lp_r58._cam_yaw, 0.0)
		lp_r58.hp = 1380.0
		lp_r58.armor = 1040.0
		lp_r58.shards = 215
		lp_r58.weapon_rarity = 3
		lp_r58.sync_inventory_now()
		lp_r58._cam_cur_dist = 3.25
		for _ci in range(18):
			lp_r58._update_indoor_camera_boom(0.05, 3.25)
		lp_r58.set_physics_process(false)
		if gw_r58.hud != null:
			if gw_r58.hud._first_match_guide_panel != null:
				gw_r58.hud._first_match_guide_panel.visible = false
			gw_r58.hud.refresh_player_stats(lp_r58)
			gw_r58.hud.refresh_world_status()
			if "_combat_popups" in gw_r58.hud:
				gw_r58.hud._combat_popups.clear()
		for _f in range(12):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_2f := root.get_texture().get_image()
		img_2f.save_png(r58_dir.path_join("r58_01_grand_tavern_2f_interior_balcony.png"))
		img_2f.save_png(MODELS_DIR.path_join("r58_01_grand_tavern_2f_interior_balcony.png"))
		print("[SHOWCASE] Saved ", r58_dir.path_join("r58_01_grand_tavern_2f_interior_balcony.png"), " size=", img_2f.get_size())

	gw_r58.queue_free()
	await process_frame

	# 2. r58_02_grand_2f_town_scale_exterior.png (1920x1080): Live exterior gameplay view of Crown Forge plaza showcasing
	#    the massive AAA-scale 2-Story Grand Tavern (14.4x12.0m) towering beside TomboStripedAviator Hero & Crown Forge Altar!
	_cfg.selected_gender = "male"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "tombo_striped_aviator"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "tavern_chef_beret"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_ext: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_ext)
	for _f in range(8):
		await process_frame

	var lp_ext: Node3D = gw_ext.local_player as Node3D
	if gw_ext.storm_zone != null:
		gw_ext.storm_zone.visible = false
	# Keep Crown Forge plaza visually crisp without the floating Hot-Zone billboard cutting across the Grand Tavern's 2F sniper balcony!
	if gw_ext.world_builder != null:
		var hz_nd: Node3D = gw_ext.world_builder.find_child("HotZone*", true, false) as Node3D
		if is_instance_valid(hz_nd):
			hz_nd.visible = false
		for hz_c in gw_ext.find_children("*HotZone*", "Node3D", true, false):
			if hz_c is Node3D:
				(hz_c as Node3D).visible = false
		for lbl_c in gw_ext.find_children("*", "Label3D", true, false):
			if lbl_c is Label3D and "HOT ZONE" in (lbl_c as Label3D).text:
				(lbl_c as Label3D).visible = false
	if is_instance_valid(lp_ext):
		if gw_ext.hud != null and "_feed_vbox" in gw_ext.hud and is_instance_valid(gw_ext.hud._feed_vbox):
			for fch in gw_ext.hud._feed_vbox.get_children():
				fch.queue_free()
		# Stand in wide-open Crown Forge plaza beside the glowing Forge Altar (0, 6.5, 0), completely clear of Well/Banners,
		# looking directly across the Forge Altar at the towering 14.4x12.0m Grand Royal Ghibli Tavern 2F (19.0, 6.5, -16.5)!
		var stand_ext := Vector3(1.6, float(_terrain_math.get_height(1.6, 2.4)) + 0.06, 2.4)
		var look_ext := Vector3(14.5, 11.4, -12.2)
		var to_ext: Vector3 = look_ext - stand_ext
		lp_ext.global_position = stand_ext
		lp_ext.velocity = Vector3.ZERO
		lp_ext.life_state = 0
		lp_ext._cam_yaw = atan2(-to_ext.x, -to_ext.z) + 0.08
		lp_ext._cam_pitch = 0.05
		lp_ext._visual_yaw = lp_ext._cam_yaw + PI - 0.35
		if lp_ext._visual_pivot != null:
			lp_ext._visual_pivot.rotation.y = lp_ext._visual_yaw
		if lp_ext._cam_pivot != null:
			lp_ext._cam_pivot.rotation = Vector3(lp_ext._cam_pitch, lp_ext._cam_yaw, 0.0)
		lp_ext.hp = 1420.0
		lp_ext.armor = 1080.0
		lp_ext.shards = 240
		lp_ext.weapon_rarity = 3
		lp_ext.sync_inventory_now()
		lp_ext._cam_cur_dist = 4.30
		for _ci in range(16):
			lp_ext._update_indoor_camera_boom(0.05, 4.30)
		lp_ext.set_physics_process(false)
		if gw_ext.hud != null:
			if gw_ext.hud._first_match_guide_panel != null:
				gw_ext.hud._first_match_guide_panel.visible = false
			gw_ext.hud.refresh_player_stats(lp_ext)
			gw_ext.hud.refresh_world_status()
			if "_combat_popups" in gw_ext.hud:
				gw_ext.hud._combat_popups.clear()
		for _f in range(12):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_ext := root.get_texture().get_image()
		img_ext.save_png(r58_dir.path_join("r58_02_grand_2f_town_scale_exterior.png"))
		img_ext.save_png(MODELS_DIR.path_join("r58_02_grand_2f_town_scale_exterior.png"))
		print("[SHOWCASE] Saved ", r58_dir.path_join("r58_02_grand_2f_town_scale_exterior.png"), " size=", img_ext.get_size())

	gw_ext.queue_free()
	await process_frame

	# 3. r58_03_tavern_honeybee_fashion_atelier.png (1920x1080): Live Godot Forward+ Vulkan lineup showcasing ALL 5 Round 58 100% Free Cosmetics:
	#    Pony (ribbon_crown front 3/4) + KikiInnkeeperDress (+ tavern_chef_beret) + TomboStripedAviator (+ tavern_chef_beret)
	#    + Blue Chicken (bee_hoodie front 3/4 & rear 3/4 showing sky wings & zero comb poke-through) + Pony (ribbon_crown rear-side 3/4)
	var st58 := _create_studio_stage(Vector2i(1920, 1080))
	var vp58: SubViewport = st58["vp"]
	var cam58: Camera3D = st58["cam"]
	var stage58: Node3D = st58["stage"]
	cam58.fov = 25.0
	cam58.look_at_from_position(Vector3(0.0, 1.54, 11.75), Vector3(0.0, 0.94, 0.25), Vector3.UP)

	var m_rib_f := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage58, Vector3(-3.68, 0.0, -0.15), Vector3(0.0, 28.0, 0.0), 0.48)
	if m_rib_f != null:
		_skin_applier.equip_warhorse_armor(m_rib_f, "sakura_empress", "konpeito_star_pony", "ribbon_crown")
		_play_clip(m_rib_f, ["AnimalArmature|Idle"], 0.14)

	var kiki_b: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kiki_innkeeper_dress", "royal_azure", false, "none", "tavern_chef_beret")
	if kiki_b["node"] != null:
		var kiki_n := kiki_b["node"] as Node3D
		kiki_n.position = Vector3(-2.15, 0.0, 0.45)
		kiki_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage58.add_child(kiki_n)
		_play_clip(kiki_n, ["Emote_Wave", "Idle"], 0.22)

	var tombo_b: Dictionary = _skin_applier.build_dressed_hero("male", "hunter", "tombo_striped_aviator", "royal_azure", false, "none", "tavern_chef_beret")
	if tombo_b["node"] != null:
		var tombo_n := tombo_b["node"] as Node3D
		tombo_n.position = Vector3(-0.82, 0.0, 0.48)
		tombo_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage58.add_child(tombo_n)
		_play_clip(tombo_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps58 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps58 != null:
		var ch_bee_f := ch_ps58.instantiate() as Node3D
		ch_bee_f.position = Vector3(0.42, 0.0, 1.35)
		ch_bee_f.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		_skin_applier.apply_chicken_style(ch_bee_f, "blue_royal", "crown", "bee_hoodie")
		stage58.add_child(ch_bee_f)
		_play_clip(ch_bee_f, ["Idle"], 0.14)

		var ch_bee_r := ch_ps58.instantiate() as Node3D
		ch_bee_r.position = Vector3(1.52, 0.0, 1.32)
		ch_bee_r.rotation_degrees = Vector3(0.0, 146.0, 0.0)
		_skin_applier.apply_chicken_style(ch_bee_r, "blue_royal", "crown", "bee_hoodie")
		stage58.add_child(ch_bee_r)
		_play_clip(ch_bee_r, ["Idle"], 0.28)

	var m_rib_r := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage58, Vector3(3.52, 0.0, -0.10), Vector3(0.0, -124.0, 0.0), 0.48)
	if m_rib_r != null:
		_skin_applier.equip_warhorse_armor(m_rib_r, "sakura_empress", "sakura_steed", "ribbon_crown")
		_play_clip(m_rib_r, ["AnimalArmature|Idle"], 0.18)

	for _i in range(8):
		await process_frame
	var img_at58 := vp58.get_texture().get_image()
	img_at58.save_png(r58_dir.path_join("r58_03_tavern_honeybee_fashion_atelier.png"))
	img_at58.save_png(MODELS_DIR.path_join("r58_03_tavern_honeybee_fashion_atelier.png"))
	print("[SHOWCASE] Saved ", r58_dir.path_join("r58_03_tavern_honeybee_fashion_atelier.png"), " size=", img_at58.get_size())
	_clear_stage(stage58)
	vp58.queue_free()
	await process_frame


func _capture_r59_showcase_1080() -> void:
	var r59_dir: String = OUT_DIR.path_join("r59")
	DirAccess.make_dir_recursive_absolute(r59_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r59_01_fishing_pier_and_soot_goblin.png (1920x1080): Live gameplay on scenic Ghibli Fishing Pier
	#    showing PonyoSailorDress + ponyo_bubble_crown casting bamboo fishing rod over shimmering water with
	#    a leaping Ponyo Spirit Koi, Scurrying Soot-Sprite Gold Carrier on the nearby shoreline, & live Fishing FormActionBanner HUD!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "ponyo_sailor_dress"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "ponyo_bubble_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "koi_kigurumi"
	_cfg.selected_mount_skin = "sky_armada_pegasus"
	_cfg.selected_mount_hair = "sky_braids"
	_net.start_solo(4)

	var gw_r59: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r59)
	for _f in range(8):
		await process_frame

	var lp_r59: Node3D = gw_r59.local_player as Node3D
	if gw_r59.storm_zone != null:
		gw_r59.storm_zone.visible = false
	if gw_r59.world_builder != null:
		var cld_r59: Node3D = gw_r59.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r59):
			cld_r59.visible = false
		# Hide HotZone billboard if near river so framing stays crisp
		for lbl_c59 in gw_r59.find_children("*", "Label3D", true, false):
			if lbl_c59 is Label3D and "HOT ZONE" in (lbl_c59 as Label3D).text:
				(lbl_c59 as Label3D).visible = false

	if is_instance_valid(lp_r59) and gw_r59.world_builder != null and gw_r59.world_builder.fishing_spots.size() >= 6:
		# Move bots far away so they don't photobomb the fishing pier or chase the goblin during screenshot capture
		for cid_b59 in gw_r59.combatants.keys():
			var cb59: Node3D = gw_r59.combatants[cid_b59] as Node3D
			if is_instance_valid(cb59) and cb59 != lp_r59:
				cb59.global_position = Vector3(-180.0, float(_terrain_math.get_height(-180.0, 180.0)) + 0.1, 180.0)
				cb59.set_physics_process(false)

		# Use Pier #0 (meadow_river_pier: Whispering Riverbank Pier facing -Z over wide turquoise river!)
		var spot0: Dictionary = gw_r59.world_builder.fishing_spots[0] as Dictionary
		var pier_nd: Node3D = spot0["node"] as Node3D
		var water_pt: Vector3 = spot0["water_pos"] as Vector3

		# Place Ponyo heroine cleanly near the water edge of the wooden pier deck (y=0.32m), slightly left of lantern post!
		var stand_pier: Vector3 = pier_nd.global_transform * Vector3(-0.22, 0.36, 1.30)
		lp_r59.global_position = stand_pier
		lp_r59.velocity = Vector3.ZERO
		lp_r59.life_state = 0
		lp_r59.is_gliding = false
		lp_r59.is_ziplining = false
		lp_r59.hp = 1420.0
		lp_r59.armor = 1080.0
		lp_r59.shards = 240
		lp_r59.vault_keys = 1
		lp_r59.weapon_rarity = 3
		lp_r59.try_start_fishing(0)
		lp_r59.fishing_elapsed = 1.25
		lp_r59.sync_inventory_now()
		# Freeze fishing channel at 57% & angle hero slightly left-forward so the bamboo fishing rod extends cleanly over the bobber & water ripples!
		lp_r59.set_physics_process(false)
		var aim_w59: Vector3 = pier_nd.global_transform * Vector3(1.5, 0.0, 5.4)
		var to_w59: Vector3 = aim_w59 - stand_pier
		to_w59.y = 0.0
		if to_w59.length_squared() > 0.01:
			lp_r59._visual_yaw = atan2(to_w59.x, to_w59.z)
			if lp_r59._visual_pivot != null:
				lp_r59._visual_pivot.rotation.y = lp_r59._visual_yaw

		# Spawn a crisp leaping Ponyo Spirit Koi mid-arc cleanly over open turquoise water on SCREEN RIGHT (pier-local -X)!
		var koi_ps59 := load("res://assets/models/custom/ghibli_ponyo_koi_fish.glb") as PackedScene
		var showcase_koi: Node3D = null
		if koi_ps59 != null:
			showcase_koi = koi_ps59.instantiate() as Node3D
			if showcase_koi != null:
				var leap_pt: Vector3 = pier_nd.global_transform * Vector3(-2.15, 0.95, 4.85)
				showcase_koi.position = leap_pt
				showcase_koi.scale = Vector3.ONE * 1.55
				var koi_yaw: float = atan2(stand_pier.x - leap_pt.x, stand_pier.z - leap_pt.z) + 0.72
				showcase_koi.rotation = Vector3(deg_to_rad(-24.0), koi_yaw, deg_to_rad(12.0))
				gw_r59.add_child(showcase_koi)
				gw_r59.spawn_aoe_ring(Vector3(leap_pt.x, float(_cfg.WATER_LEVEL) + 0.08, leap_pt.z), Color(0.38, 0.98, 1.0), 2.8)

		# Spawn Scurrying Soot-Sprite Gold Carrier on the sunlit visible shoreline right across the shimmering water!
		# Probe along pier-local (+X = screen left, +Z) so the goblin stands prominently on dry emerald grass with zero label overlap!
		var gob_pos: Vector3 = pier_nd.global_transform * Vector3(6.2, 0.0, 9.5)
		var found_bank := false
		for bz_step in range(16):
			var z_try: float = 5.5 + float(bz_step) * 0.9
			var try_p: Vector3 = pier_nd.global_transform * Vector3(6.2, 0.0, z_try)
			var th_g: float = float(_terrain_math.get_height(try_p.x, try_p.z))
			if th_g >= float(_cfg.WATER_LEVEL) + 0.65:
				gob_pos = Vector3(try_p.x, th_g, try_p.z)
				found_bank = true
				break
		if not found_bank:
			for bx_step in range(16):
				var try_p2: Vector3 = pier_nd.global_transform * Vector3(5.8 + float(bx_step) * 0.85, 0.0, 6.5)
				var th_g2: float = float(_terrain_math.get_height(try_p2.x, try_p2.z))
				if th_g2 >= float(_cfg.WATER_LEVEL) + 0.65:
					gob_pos = Vector3(try_p2.x, th_g2, try_p2.z)
					break
		gob_pos.y = maxf(float(_terrain_math.get_height(gob_pos.x, gob_pos.z)), float(_cfg.WATER_LEVEL) + 0.65)
		var gob_nd59: Node3D = gw_r59.spawn_soot_gold_goblin(gob_pos)
		if is_instance_valid(gob_nd59):
			gob_nd59.global_position = gob_pos
			# Turn goblin playfully toward Ponyo & the camera so starry eyes & gold Konpeito sack gleam!
			var to_pier_g: Vector3 = stand_pier - gob_pos
			gob_nd59.rotation.y = atan2(to_pier_g.x, to_pier_g.z) + 0.22
			gw_r59._soot_goblin_waypoint = gob_pos
			gw_r59.set_process(false)

		# Clear noisy kill feed & popups so HUD is super clean while live Fishing FormActionBanner shines!
		if gw_r59.hud != null:
			if "_feed_vbox" in gw_r59.hud and is_instance_valid(gw_r59.hud._feed_vbox):
				for fch in gw_r59.hud._feed_vbox.get_children():
					fch.queue_free()
			if "_combat_popups" in gw_r59.hud:
				gw_r59.hud._combat_popups.clear()
			if gw_r59.hud._first_match_guide_panel != null:
				gw_r59.hud._first_match_guide_panel.visible = false

		# Oblique scenic 3/4 camera framing Ponyo + Bamboo Rod + Pier Lantern + Leaping Spirit Koi + Soot-Sprite Gold Carrier on visible sunlit shoreline!
		var pier_fwd_w: Vector3 = (water_pt - stand_pier)
		pier_fwd_w.y = 0.0
		var base_yaw: float = atan2(-pier_fwd_w.x, -pier_fwd_w.z)
		lp_r59._cam_yaw = base_yaw - 0.36
		lp_r59._cam_pitch = -0.14
		if lp_r59._cam_pivot != null:
			lp_r59._cam_pivot.rotation = Vector3(lp_r59._cam_pitch, lp_r59._cam_yaw, 0.0)
		lp_r59._cam_cur_dist = 5.45
		for _ci59 in range(16):
			lp_r59._update_indoor_camera_boom(0.05, 5.45)

		if gw_r59.hud != null:
			gw_r59.hud.refresh_player_stats(lp_r59)
			gw_r59.hud.refresh_world_status()
			if "_combat_popups" in gw_r59.hud:
				gw_r59.hud._combat_popups.clear()
		# Let spawn burst puff fade cleanly so Soot-Sprite Gold Carrier silhouette pops razor-sharp!
		for _f in range(38):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r59_01 := root.get_texture().get_image()
		img_r59_01.save_png(r59_dir.path_join("r59_01_fishing_pier_and_soot_goblin.png"))
		img_r59_01.save_png(MODELS_DIR.path_join("r59_01_fishing_pier_and_soot_goblin.png"))
		print("[SHOWCASE] Saved ", r59_dir.path_join("r59_01_fishing_pier_and_soot_goblin.png"), " size=", img_r59_01.get_size())

		# 2. r59_02_full_map_fishing_goblin.png (1920x1080): Live Full Map [M] showing freshly baked 1:1 island map
		#    with all 6 Fishing Pier badges, pulsing 💰 Soot-Sprite Gold Carrier icon & updated legend!
		if is_instance_valid(gob_nd59):
			# Place active goblin near sunlit central meadow-south so its pulsing 💰 icon stands completely clear of piers/bosses!
			var map_gob_p := Vector3(-48.0, float(_terrain_math.get_height(-48.0, 56.0)), 56.0)
			gob_nd59.global_position = map_gob_p
		if gw_r59.hud != null:
			if "_feed_vbox" in gw_r59.hud and is_instance_valid(gw_r59.hud._feed_vbox):
				for fch in gw_r59.hud._feed_vbox.get_children():
					fch.queue_free()
			if "_combat_popups" in gw_r59.hud:
				gw_r59.hud._combat_popups.clear()
			gw_r59.hud.set_map_open(true)
			gw_r59.hud.refresh_player_stats(lp_r59)
			gw_r59.hud.refresh_world_status()
			for _f in range(4):
				await process_frame
			gw_r59.hud._full_map.notification(Control.NOTIFICATION_MOUSE_EXIT)
			for _f in range(4):
				await process_frame
			var img_r59_02 := root.get_texture().get_image()
			img_r59_02.save_png(r59_dir.path_join("r59_02_full_map_fishing_goblin.png"))
			img_r59_02.save_png(MODELS_DIR.path_join("r59_02_full_map_fishing_goblin.png"))
			print("[SHOWCASE] Saved ", r59_dir.path_join("r59_02_full_map_fishing_goblin.png"), " size=", img_r59_02.get_size())
			gw_r59.hud.set_map_open(false)

	gw_r59.queue_free()
	await process_frame

	# 3. r59_03_ponyo_haku_koi_fashion_lineup.png (1920x1080): Live Godot Forward+ Vulkan lineup showcasing ALL 4 new Round 59
	#    100% Free Cosmetics (PonyoSailorDress + ponyo_bubble_crown, HakuShrineKimono + ponyo_bubble_crown, Blue Chicken in
	#    koi_kigurumi front & rear showing silky calico scales, butterfly fan tail & zero comb poke-through) + Soot-Sprite Gold Carrier!
	var st59 := _create_studio_stage(Vector2i(1920, 1080))
	var vp59: SubViewport = st59["vp"]
	var cam59: Camera3D = st59["cam"]
	var stage59: Node3D = st59["stage"]
	cam59.fov = 25.0
	cam59.look_at_from_position(Vector3(0.0, 1.48, 11.45), Vector3(0.0, 0.88, 0.20), Vector3.UP)

	var ponyo_b59: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "ponyo_sailor_dress", "royal_azure", false, "none", "ponyo_bubble_crown")
	if ponyo_b59["node"] != null:
		var ponyo_n := ponyo_b59["node"] as Node3D
		ponyo_n.position = Vector3(-2.95, 0.0, 0.25)
		ponyo_n.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		stage59.add_child(ponyo_n)
		_play_clip(ponyo_n, ["Emote_Wave", "Idle"], 0.22)

	var haku_b59: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "haku_shrine_kimono", "royal_azure", false, "none", "ponyo_bubble_crown")
	if haku_b59["node"] != null:
		var haku_n := haku_b59["node"] as Node3D
		haku_n.position = Vector3(-1.42, 0.0, 0.30)
		haku_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage59.add_child(haku_n)
		_play_clip(haku_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps59 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps59 != null:
		var ch_koi_f := ch_ps59.instantiate() as Node3D
		ch_koi_f.position = Vector3(0.02, 0.0, 1.15)
		ch_koi_f.rotation_degrees = Vector3(0.0, 22.0, 0.0)
		_skin_applier.apply_chicken_style(ch_koi_f, "blue_royal", "crown", "koi_kigurumi")
		stage59.add_child(ch_koi_f)
		_play_clip(ch_koi_f, ["Idle"], 0.14)

		var ch_koi_r := ch_ps59.instantiate() as Node3D
		ch_koi_r.position = Vector3(1.52, 0.0, 1.12)
		ch_koi_r.rotation_degrees = Vector3(0.0, 144.0, 0.0)
		_skin_applier.apply_chicken_style(ch_koi_r, "blue_royal", "crown", "koi_kigurumi")
		stage59.add_child(ch_koi_r)
		_play_clip(ch_koi_r, ["Idle"], 0.28)

	var gob_st59 := _place_glb_in_stage("res://assets/models/custom/ghibli_gold_soot_goblin.glb", stage59, Vector3(3.05, 0.0, 0.35), Vector3(0.0, -24.0, 0.0), 1.05)
	if gob_st59 != null:
		# Place a shimmering golden aura ring beneath the posing Soot-Sprite Gold Carrier
		var ga_mat := StandardMaterial3D.new()
		ga_mat.albedo_color = Color(1.0, 0.86, 0.28, 0.78)
		ga_mat.emission_enabled = true
		ga_mat.emission = Color(1.0, 0.80, 0.20)
		ga_mat.emission_energy_multiplier = 1.8
		ga_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ga_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var ga_t := TorusMesh.new()
		ga_t.inner_radius = 0.74
		ga_t.outer_radius = 0.88
		ga_t.material = ga_mat
		var ga_mi := MeshInstance3D.new()
		ga_mi.mesh = ga_t
		ga_mi.material_override = ga_mat
		ga_mi.position = Vector3(3.05, 0.04, 0.35)
		stage59.add_child(ga_mi)

	for _i in range(8):
		await process_frame
	var img_r59_03 := vp59.get_texture().get_image()
	img_r59_03.save_png(r59_dir.path_join("r59_03_ponyo_haku_koi_fashion_lineup.png"))
	img_r59_03.save_png(MODELS_DIR.path_join("r59_03_ponyo_haku_koi_fashion_lineup.png"))
	print("[SHOWCASE] Saved ", r59_dir.path_join("r59_03_ponyo_haku_koi_fashion_lineup.png"), " size=", img_r59_03.get_size())
	_clear_stage(stage59)
	vp59.queue_free()
	await process_frame


func _capture_r60_showcase_1080() -> void:
	var r60_dir: String = OUT_DIR.path_join("r60")
	DirAccess.make_dir_recursive_absolute(r60_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r60_01_frost_wyrm_boss4_live.png (1920x1080): Live Twilight Frostpeak Glacier Arena showcasing World Boss #4
	#    (Frostpeak Glacier Wyrm) framed with 6 crystal obelisks, glowing aurora ground rune, sky aurora ribbons,
	#    hero in SanFrostEmissary + aurora_braid_crown, and live icy Boss #4 HP Banner!
	_cfg.time_of_day = "twilight"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "san_frost_emissary"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "aurora_braid_crown"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "penguin_parka"
	_cfg.selected_mount_skin = "frostpeak_aurora_steed"
	_cfg.selected_mount_hair = "starlight_mane"
	_net.start_solo(4)

	var gw_r60: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r60)
	for _f in range(8):
		await process_frame

	var lp_r60: Node3D = gw_r60.local_player as Node3D
	if gw_r60.storm_zone != null:
		gw_r60.storm_zone.visible = false
	if gw_r60.world_builder != null:
		var cld_r60: Node3D = gw_r60.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r60):
			cld_r60.visible = false
		for lbl_c60 in gw_r60.find_children("*", "Label3D", true, false):
			if lbl_c60 is Label3D and "HOT ZONE" in (lbl_c60 as Label3D).text:
				(lbl_c60 as Label3D).visible = false

	if is_instance_valid(lp_r60) and gw_r60.world_builder != null and is_instance_valid(gw_r60.world_boss_frost_wyrm):
		for cid_b60 in gw_r60.combatants.keys():
			var cb60: Node3D = gw_r60.combatants[cid_b60] as Node3D
			if is_instance_valid(cb60) and cb60 != lp_r60:
				cb60.global_position = Vector3(190.0, float(_terrain_math.get_height(190.0, 190.0)) + 0.1, 190.0)
				cb60.set_physics_process(false)

		var wb4: Node3D = gw_r60.world_boss_frost_wyrm as Node3D
		var arena_pt: Vector3 = gw_r60.world_builder.frost_wyrm_arena_pos
		wb4.global_position = Vector3(arena_pt.x + 1.15, arena_pt.y, arena_pt.z - 0.65)
		wb4.rotation = Vector3(0.0, -0.32, 0.0)
		wb4.hp = 3680.0
		wb4.phase = 1
		wb4.set_physics_process(false)
		if wb4.has_method("_update_hp_label"):
			wb4.call("_update_hp_label")
		# Keep elevated FrostWyrmArenaSign clear of the top-center Boss #4 HP Banner
		var arena_sign60: Node3D = gw_r60.world_builder.frost_wyrm_arena_node.find_child("FrostWyrmArenaSign", true, false) as Node3D if is_instance_valid(gw_r60.world_builder.frost_wyrm_arena_node) else null
		if is_instance_valid(arena_sign60):
			arena_sign60.position = Vector3(-5.8, 6.2, -3.5)

		# Position SanFrostEmissary + aurora_braid_crown hero on left-foreground with separate silhouette from Frost Wyrm!
		var hero_pos_b4 := Vector3(arena_pt.x - 4.15, float(_terrain_math.get_height(arena_pt.x - 4.15, arena_pt.z + 8.35)) + 0.05, arena_pt.z + 8.35)
		lp_r60.global_position = hero_pos_b4
		lp_r60.velocity = Vector3.ZERO
		lp_r60.life_state = 0
		lp_r60.is_gliding = false
		lp_r60.is_ziplining = false
		lp_r60.hp = 1350.0
		lp_r60.armor = 920.0
		lp_r60.shards = 220
		lp_r60.weapon_rarity = 3
		lp_r60.sync_inventory_now()
		lp_r60.set_physics_process(false)

		var to_wyrm: Vector3 = wb4.global_position - hero_pos_b4
		to_wyrm.y = 0.0
		lp_r60._visual_yaw = atan2(to_wyrm.x, to_wyrm.z) + 0.16
		if lp_r60._visual_pivot != null:
			lp_r60._visual_pivot.rotation.y = lp_r60._visual_yaw
		# Frame camera left-behind hero looking gently down toward screen-right Frost Wyrm, glowing aurora rune & 6 crystal obelisks!
		var cam_aim_b4: Vector3 = Vector3(arena_pt.x + 0.35, arena_pt.y + 1.85, arena_pt.z + 0.45) - hero_pos_b4
		cam_aim_b4.y = 0.0
		lp_r60._cam_yaw = atan2(-cam_aim_b4.x, -cam_aim_b4.z) + 0.14
		lp_r60._cam_pitch = -0.14
		if lp_r60._cam_pivot != null:
			lp_r60._cam_pivot.rotation = Vector3(lp_r60._cam_pitch, lp_r60._cam_yaw, 0.0)
		lp_r60._cam_cur_dist = 4.90
		for _ci60 in range(16):
			lp_r60._update_indoor_camera_boom(0.05, 4.90)

		if gw_r60.hud != null:
			if "_feed_vbox" in gw_r60.hud and is_instance_valid(gw_r60.hud._feed_vbox):
				for fch in gw_r60.hud._feed_vbox.get_children():
					fch.queue_free()
			if "_combat_popups" in gw_r60.hud:
				gw_r60.hud._combat_popups.clear()
			if gw_r60.hud._first_match_guide_panel != null:
				gw_r60.hud._first_match_guide_panel.visible = false
			gw_r60.hud.refresh_player_stats(lp_r60)
			gw_r60.hud.refresh_world_status()
			gw_r60.hud._refresh_abilities_and_banners()

		for _f in range(14):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r60_01 := root.get_texture().get_image()
		img_r60_01.save_png(r60_dir.path_join("r60_01_frost_wyrm_boss4_live.png"))
		img_r60_01.save_png(MODELS_DIR.path_join("r60_01_frost_wyrm_boss4_live.png"))
		print("[SHOWCASE] Saved ", r60_dir.path_join("r60_01_frost_wyrm_boss4_live.png"), " size=", img_r60_01.get_size())

	gw_r60.queue_free()
	await process_frame

	# 2. r60_02_starforge_campfire_stew.png (1920x1080): Live sunlit Morning Crown Forge + Portable Campfire showcasing the
	#    unobstructed spinning Starforged Mythic Ascension Crystal above the Forge, bubbling Ghibli Campfire Stew Cauldron
	#    with steam & label, ★ STARFORGED (+12% DMG) Weapon Card badge, and 🍲 สตูว์จิบลิ + ❄️ พรมังกรหิมะ HUD Buff Pills!
	_cfg.time_of_day = "morning"
	_net.start_solo(4)
	var gw_r60b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r60b)
	for _f in range(8):
		await process_frame

	var lp_r60b: Node3D = gw_r60b.local_player as Node3D
	if gw_r60b.storm_zone != null:
		gw_r60b.storm_zone.visible = false
	if gw_r60b.world_builder != null:
		var cld_r60b: Node3D = gw_r60b.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r60b):
			cld_r60b.visible = false
		for lbl_c60b in gw_r60b.find_children("*", "Label3D", true, false):
			if lbl_c60b is Label3D and "HOT ZONE" in (lbl_c60b as Label3D).text:
				(lbl_c60b as Label3D).visible = false

	if is_instance_valid(lp_r60b) and gw_r60b.world_builder != null and gw_r60b.world_builder.forges.size() >= 1:
		for cid_b60b in gw_r60b.combatants.keys():
			var cb60b: Node3D = gw_r60b.combatants[cid_b60b] as Node3D
			if is_instance_valid(cb60b) and cb60b != lp_r60b:
				cb60b.global_position = Vector3(190.0, float(_terrain_math.get_height(190.0, 190.0)) + 0.1, 190.0)
				cb60b.set_physics_process(false)

		var forge0: Node3D = gw_r60b.world_builder.forges[0] as Node3D
		if is_instance_valid(forge0):
			forge0.is_hot_zone_forge = false
			forge0.finish_craft_visuals()
			var f_pos: Vector3 = forge0.global_position
			# Place hero cleanly left-foreground of Crown Forge anvil (well clear of the west cottage wall!)
			var h_fpos := Vector3(f_pos.x - 1.55, float(_terrain_math.get_height(f_pos.x - 1.55, f_pos.z + 3.55)) + 0.05, f_pos.z + 3.55)
			lp_r60b.global_position = h_fpos
			lp_r60b.velocity = Vector3.ZERO
			lp_r60b.life_state = 0
			lp_r60b.is_gliding = false
			lp_r60b.is_ziplining = false
			lp_r60b.weapon_rarity = 3
			lp_r60b.shards = 240
			lp_r60b.apply_starforged_weapon_authority()
			lp_r60b.apply_frost_wyrm_blessing_authority()
			lp_r60b.apply_campfire_feast_authority(38.0)
			lp_r60b.hp = lp_r60b.max_hp
			lp_r60b.armor = lp_r60b.max_armor
			lp_r60b.sync_inventory_now()
			lp_r60b.set_physics_process(false)

			# Start Starforged Mythic Ascension craft visuals so the radiant Starforge Crystal floats & spins unobstructed at Y=2.45m!
			forge0.begin_craft("starforge_awaken", lp_r60b.entity_id, lp_r60b.team_id, lp_r60b)
			forge0.craft_elapsed = 4.2
			forge0._process(0.18)
			forge0.set_process(false)

			# Deploy Cozy Ghibli Campfire Stew Cauldron right beside Crown Forge plaza!
			var stew_pos := Vector3(f_pos.x + 2.35, float(_terrain_math.get_height(f_pos.x + 2.35, f_pos.z + 1.25)), f_pos.z + 1.25)
			var cf_show: Node3D = gw_r60b.spawn_portable_campfire_authority(lp_r60b.entity_id, lp_r60b.team_id, stew_pos, lp_r60b.display_name)
			if is_instance_valid(cf_show):
				cf_show.rotation.y = -0.35

			# Aim hero & camera so Forge+Starforge Crystal (center), Hero (left-foreground), and Stew Cauldron (right-mid) all pop crystal-clear with open plaza background!
			var focus_mid := Vector3(f_pos.x + 0.60, f_pos.y + 1.40, f_pos.z + 0.45)
			var to_mid: Vector3 = focus_mid - h_fpos
			to_mid.y = 0.0
			lp_r60b._visual_yaw = atan2(to_mid.x, to_mid.z) - 0.14
			if lp_r60b._visual_pivot != null:
				lp_r60b._visual_pivot.rotation.y = lp_r60b._visual_yaw
			lp_r60b._cam_yaw = atan2(-to_mid.x, -to_mid.z) + 0.10
			lp_r60b._cam_pitch = -0.09
			if lp_r60b._cam_pivot != null:
				lp_r60b._cam_pivot.rotation = Vector3(lp_r60b._cam_pitch, lp_r60b._cam_yaw, 0.0)
			lp_r60b._cam_cur_dist = 4.10
			for _ci60b in range(16):
				lp_r60b._update_indoor_camera_boom(0.05, 4.10)

			if gw_r60b.hud != null:
				if "_feed_vbox" in gw_r60b.hud and is_instance_valid(gw_r60b.hud._feed_vbox):
					for fch in gw_r60b.hud._feed_vbox.get_children():
						fch.queue_free()
				if "_combat_popups" in gw_r60b.hud:
					gw_r60b.hud._combat_popups.clear()
				if gw_r60b.hud._first_match_guide_panel != null:
					gw_r60b.hud._first_match_guide_panel.visible = false
				gw_r60b.hud.refresh_player_stats(lp_r60b)
				gw_r60b.hud.refresh_world_status()
				gw_r60b.hud._refresh_abilities_and_banners()

			for _f in range(18):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img_r60_02 := root.get_texture().get_image()
			img_r60_02.save_png(r60_dir.path_join("r60_02_starforge_campfire_stew.png"))
			img_r60_02.save_png(MODELS_DIR.path_join("r60_02_starforge_campfire_stew.png"))
			print("[SHOWCASE] Saved ", r60_dir.path_join("r60_02_starforge_campfire_stew.png"), " size=", img_r60_02.get_size())

	gw_r60b.queue_free()
	await process_frame

	# 3. r60_03_round60_fashion_300_milestone.png (1920x1080): Live Forward+ Vulkan showcase lineup of the
	#    Round 60 302 Free Cosmetics Milestone: SanFrostEmissary + aurora_braid_crown, HowlAnniversaryPrince,
	#    Blue Chicken in penguin_parka (front + rear showing 0% comb poke-through!), and Dwarf Pony in
	#    frostpeak_aurora_steed + starlight_mane (front-3/4 showing 0% ear/eye clipping)!
	var st60 := _create_studio_stage(Vector2i(1920, 1080))
	var vp60: SubViewport = st60["vp"]
	var cam60: Camera3D = st60["cam"]
	var stage60: Node3D = st60["stage"]
	cam60.fov = 25.0
	cam60.look_at_from_position(Vector3(0.0, 1.50, 11.65), Vector3(0.0, 0.90, 0.20), Vector3.UP)

	var san_b60: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "san_frost_emissary", "royal_azure", false, "none", "none", "aurora_braid_crown", "outfit_default")
	if san_b60["node"] != null:
		var san_n := san_b60["node"] as Node3D
		san_n.position = Vector3(-3.12, 0.0, 0.30)
		san_n.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage60.add_child(san_n)
		_play_clip(san_n, ["Emote_Wave", "Idle"], 0.22)

	var howl_b60: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "howl_anniversary_prince", "royal_azure", false, "none", "none", "outfit_default", "outfit_default")
	if howl_b60["node"] != null:
		var howl_n := howl_b60["node"] as Node3D
		howl_n.position = Vector3(-1.58, 0.0, 0.34)
		howl_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage60.add_child(howl_n)
		_play_clip(howl_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps60 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps60 != null:
		var ch_peng_f := ch_ps60.instantiate() as Node3D
		ch_peng_f.position = Vector3(-0.18, 0.0, 1.25)
		ch_peng_f.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		_skin_applier.apply_chicken_style(ch_peng_f, "blue_royal", "crown", "penguin_parka")
		stage60.add_child(ch_peng_f)
		_play_clip(ch_peng_f, ["Idle"], 0.14)

		var ch_peng_r := ch_ps60.instantiate() as Node3D
		ch_peng_r.position = Vector3(1.16, 0.0, 1.22)
		ch_peng_r.rotation_degrees = Vector3(0.0, 146.0, 0.0)
		_skin_applier.apply_chicken_style(ch_peng_r, "blue_royal", "crown", "penguin_parka")
		stage60.add_child(ch_peng_r)
		_play_clip(ch_peng_r, ["Idle"], 0.28)

	var m_star60 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage60, Vector3(3.05, 0.0, 0.05), Vector3(0.0, -34.0, 0.0), 0.48)
	if m_star60 != null:
		_skin_applier.equip_warhorse_armor(m_star60, "royal_azure", "frostpeak_aurora_steed", "starlight_mane")
		_play_clip(m_star60, ["AnimalArmature|Idle"], 0.14)

	for _i in range(8):
		await process_frame
	var img_r60_03 := vp60.get_texture().get_image()
	img_r60_03.save_png(r60_dir.path_join("r60_03_round60_fashion_300_milestone.png"))
	img_r60_03.save_png(MODELS_DIR.path_join("r60_03_round60_fashion_300_milestone.png"))
	print("[SHOWCASE] Saved ", r60_dir.path_join("r60_03_round60_fashion_300_milestone.png"), " size=", img_r60_03.get_size())
	_clear_stage(stage60)
	vp60.queue_free()
	await process_frame


func _capture_r61_showcase_1080() -> void:
	var r61_dir: String = OUT_DIR.path_join("r61")
	DirAccess.make_dir_recursive_absolute(r61_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r61_01_sun_sphinx_boss5_live.png (1920x1080): Live Golden Sunset at Sunstone Sphinx Arena showcasing
	#    World Boss #5 (Dune Sphinx Sun-Guardian) framed with 6 sandstone-gold obelisks, glowing golden-turquoise
	#    sun-disc ground rune, hero in NausicaaOasisDancer + desert_ponytail_jewel + sun_carpet_wings, and live
	#    gold-turquoise Boss #5 HP Banner!
	_cfg.time_of_day = "sunset"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "nausicaa_oasis_dancer"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "sun_carpet_wings"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "desert_ponytail_jewel"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_chicken_skin = "oasis_turquoise_gold"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "camel_plush"
	_cfg.selected_mount_skin = "sun_sphinx_gold_steed"
	_cfg.selected_mount_hair = "princess_waves"
	_net.start_solo(4)

	var gw_r61: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r61)
	for _f in range(8):
		await process_frame

	var lp_r61: Node3D = gw_r61.local_player as Node3D
	if gw_r61.storm_zone != null:
		gw_r61.storm_zone.visible = false
	if gw_r61.world_builder != null:
		var cld_r61: Node3D = gw_r61.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r61):
			cld_r61.visible = false
		for lbl_c61 in gw_r61.find_children("*", "Label3D", true, false):
			if lbl_c61 is Label3D and "HOT ZONE" in (lbl_c61 as Label3D).text:
				(lbl_c61 as Label3D).visible = false

	if is_instance_valid(lp_r61) and gw_r61.world_builder != null and is_instance_valid(gw_r61.world_boss_sun_sphinx):
		for cid_b61 in gw_r61.combatants.keys():
			var cb61: Node3D = gw_r61.combatants[cid_b61] as Node3D
			if is_instance_valid(cb61) and cb61 != lp_r61:
				cb61.global_position = Vector3(-190.0, float(_terrain_math.get_height(-190.0, -190.0)) + 0.1, -190.0)
				cb61.set_physics_process(false)

		var wb5: Node3D = gw_r61.world_boss_sun_sphinx as Node3D
		var arena_pt5: Vector3 = gw_r61.world_builder.sun_sphinx_arena_pos
		wb5.global_position = Vector3(arena_pt5.x + 1.25, arena_pt5.y, arena_pt5.z - 0.70)
		wb5.rotation = Vector3(0.0, -0.32, 0.0)
		wb5.hp = 3850.0
		wb5.phase = 1
		wb5.set_physics_process(false)
		if wb5.has_method("_update_hp_label"):
			wb5.call("_update_hp_label")
		var arena_sign61: Node3D = gw_r61.world_builder.sun_sphinx_arena_node.find_child("SunSphinxArenaSign", true, false) as Node3D if is_instance_valid(gw_r61.world_builder.sun_sphinx_arena_node) else null
		if is_instance_valid(arena_sign61):
			arena_sign61.position = Vector3(-5.8, 6.2, -3.5)

		var hero_pos_b5 := Vector3(arena_pt5.x - 5.45, float(_terrain_math.get_height(arena_pt5.x - 5.45, arena_pt5.z + 8.95)) + 0.05, arena_pt5.z + 8.95)
		lp_r61.global_position = hero_pos_b5
		lp_r61.velocity = Vector3.ZERO
		lp_r61.life_state = 0
		lp_r61.is_gliding = false
		lp_r61.is_ziplining = false
		lp_r61.hp = 1350.0
		lp_r61.armor = 950.0
		lp_r61.shards = 240
		lp_r61.weapon_rarity = 3
		lp_r61.sync_inventory_now()
		lp_r61.set_physics_process(false)

		var to_sphinx: Vector3 = wb5.global_position - hero_pos_b5
		to_sphinx.y = 0.0
		lp_r61._visual_yaw = atan2(to_sphinx.x, to_sphinx.z) + 0.10
		if lp_r61._visual_pivot != null:
			lp_r61._visual_pivot.rotation.y = lp_r61._visual_yaw
		var cam_aim_b5: Vector3 = Vector3(arena_pt5.x + 0.15, arena_pt5.y + 1.95, arena_pt5.z + 0.35) - hero_pos_b5
		cam_aim_b5.y = 0.0
		lp_r61._cam_yaw = atan2(-cam_aim_b5.x, -cam_aim_b5.z) + 0.12
		lp_r61._cam_pitch = -0.14
		if lp_r61._cam_pivot != null:
			lp_r61._cam_pivot.rotation = Vector3(lp_r61._cam_pitch, lp_r61._cam_yaw, 0.0)
		lp_r61._cam_cur_dist = 5.25
		for _ci61 in range(16):
			lp_r61._update_indoor_camera_boom(0.05, 5.25)

		if gw_r61.hud != null:
			if "_feed_vbox" in gw_r61.hud and is_instance_valid(gw_r61.hud._feed_vbox):
				for fch in gw_r61.hud._feed_vbox.get_children():
					fch.queue_free()
			if "_combat_popups" in gw_r61.hud:
				gw_r61.hud._combat_popups.clear()
			if gw_r61.hud._first_match_guide_panel != null:
				gw_r61.hud._first_match_guide_panel.visible = false
			gw_r61.hud.refresh_player_stats(lp_r61)
			gw_r61.hud.refresh_world_status()
			gw_r61.hud._refresh_abilities_and_banners()

		for _f in range(14):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r61_01 := root.get_texture().get_image()
		img_r61_01.save_png(r61_dir.path_join("r61_01_sun_sphinx_boss5_live.png"))
		img_r61_01.save_png(MODELS_DIR.path_join("r61_01_sun_sphinx_boss5_live.png"))
		print("[SHOWCASE] Saved ", r61_dir.path_join("r61_01_sun_sphinx_boss5_live.png"), " size=", img_r61_01.get_size())

	gw_r61.queue_free()
	await process_frame

	# 2. r61_02_konpeito_starfall_sunsail.png (1920x1080): Live sunlit SE Oasis Dunes showcasing a sparkling
	#    Fallen Konpeito Starfall Meteor Crystal (☄️ ผลึกดาวทอง [E]) right near an Oasis Sun-Sail Wind Launcher
	#    (⛵ แท่นใบเรือลม), ☄️ ฝนดาวตกคอนเปโตะ Weather Pill, and all 3 stacked right-side Buff Pills
	#    (☀️ พรสฟิงซ์สุริยัน, ❄️ พรมังกรหิมะ, 🍲 สตูว์จิบลิ, zero overlap!).
	_cfg.time_of_day = "morning"
	_net.start_solo(4)
	var gw_r61b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r61b)
	for _f in range(8):
		await process_frame

	var lp_r61b: Node3D = gw_r61b.local_player as Node3D
	if gw_r61b.storm_zone != null:
		gw_r61b.storm_zone.visible = false
	if gw_r61b.world_builder != null:
		var cld_r61b: Node3D = gw_r61b.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r61b):
			cld_r61b.visible = false
		for lbl_c61b in gw_r61b.find_children("*", "Label3D", true, false):
			if lbl_c61b is Label3D and "HOT ZONE" in (lbl_c61b as Label3D).text:
				(lbl_c61b as Label3D).visible = false

	if is_instance_valid(lp_r61b) and gw_r61b.world_builder != null and gw_r61b.world_builder.sun_sail_pads.size() >= 1:
		for cid_b61b in gw_r61b.combatants.keys():
			var cb61b: Node3D = gw_r61b.combatants[cid_b61b] as Node3D
			if is_instance_valid(cb61b) and cb61b != lp_r61b:
				cb61b.global_position = Vector3(-190.0, float(_terrain_math.get_height(-190.0, -190.0)) + 0.1, -190.0)
				cb61b.set_physics_process(false)

		# Keep Boss #5 HP banner clear during Shot 2 so focus stays on Starfall Crystal, Sun-Sail Pad, Weather Pill & 3 Buff Pills!
		if is_instance_valid(gw_r61b.world_boss_sun_sphinx):
			gw_r61b.world_boss_sun_sphinx.is_alive = false
			gw_r61b.world_boss_sun_sphinx.set_physics_process(false)

		var pad0_d: Dictionary = gw_r61b.world_builder.sun_sail_pads[0]
		var pad0_pos: Vector3 = pad0_d["pos"] as Vector3
		var pad0_dir: Vector3 = (pad0_d["dir"] as Vector3)
		pad0_dir.y = 0.0
		pad0_dir = pad0_dir.normalized()
		var pad0_right := Vector3(-pad0_dir.z, 0.0, pad0_dir.x).normalized()

		# Place sparkling Golden Konpeito Starfall Meteor Crystal 4.7m to the LEFT (+pad0_right) of the Sun-Sail Pad!
		var cry_x: float = pad0_pos.x + pad0_right.x * 4.70 + pad0_dir.x * 0.40
		var cry_z: float = pad0_pos.z + pad0_right.z * 4.70 + pad0_dir.z * 0.40
		var cry_pos := Vector3(cry_x, float(_terrain_math.get_height(cry_x, cry_z)), cry_z)
		gw_r61b.set_dynamic_weather("konpeito_starfall")
		gw_r61b._spawn_starfall_crystal_local(9001, cry_pos, true)

		# Position hero cleanly in the open foreground between Crystal (+2.45m LEFT) and Sun-Sail Pad (-2.25m RIGHT),
		# 3.87m from the crystal (<= 4.2m [E] prompt live!) and 4.08m from the pad (> 3.0m) so ALL THREE silhouettes are 100% separate!
		var h_sx: float = pad0_pos.x + pad0_right.x * 2.25 + pad0_dir.x * 3.40
		var h_sz: float = pad0_pos.z + pad0_right.z * 2.25 + pad0_dir.z * 3.40
		var h_spos := Vector3(h_sx, float(_terrain_math.get_height(h_sx, h_sz)) + 0.05, h_sz)
		lp_r61b.global_position = h_spos
		lp_r61b.velocity = Vector3.ZERO
		lp_r61b.life_state = 0
		lp_r61b.is_gliding = false
		lp_r61b.is_ziplining = false
		lp_r61b.weapon_rarity = 3
		lp_r61b.shards = 285
		lp_r61b.apply_sun_sphinx_blessing_authority()
		lp_r61b.apply_frost_wyrm_blessing_authority()
		lp_r61b.apply_campfire_feast_authority(38.0)
		lp_r61b.hp = lp_r61b.max_hp
		lp_r61b.armor = lp_r61b.max_armor
		lp_r61b.sync_inventory_now()
		lp_r61b.set_physics_process(false)

		# Look straight along -pad0_dir toward the center of (Crystal, Sun-Sail Pad) so both sit side-by-side in crisp full view!
		var look_dir_oasis: Vector3 = -pad0_dir
		lp_r61b._visual_yaw = atan2(look_dir_oasis.x, look_dir_oasis.z) + 0.12
		if lp_r61b._visual_pivot != null:
			lp_r61b._visual_pivot.rotation.y = lp_r61b._visual_yaw
		lp_r61b._cam_yaw = atan2(-look_dir_oasis.x, -look_dir_oasis.z) + 0.04
		lp_r61b._cam_pitch = -0.10
		if lp_r61b._cam_pivot != null:
			lp_r61b._cam_pivot.rotation = Vector3(lp_r61b._cam_pitch, lp_r61b._cam_yaw, 0.0)
		lp_r61b._cam_cur_dist = 5.45
		for _ci61b in range(16):
			lp_r61b._update_indoor_camera_boom(0.05, 5.45)

		if gw_r61b.hud != null:
			if "_feed_vbox" in gw_r61b.hud and is_instance_valid(gw_r61b.hud._feed_vbox):
				for fch in gw_r61b.hud._feed_vbox.get_children():
					fch.queue_free()
			if "_combat_popups" in gw_r61b.hud:
				gw_r61b.hud._combat_popups.clear()
			if gw_r61b.hud._first_match_guide_panel != null:
				gw_r61b.hud._first_match_guide_panel.visible = false
			gw_r61b.hud.set_interaction_prompt("")
			gw_r61b.hud.refresh_player_stats(lp_r61b)
			gw_r61b.hud.refresh_world_status()
			gw_r61b.hud._refresh_abilities_and_banners()
			if gw_r61b.hud._boss_panel != null:
				gw_r61b.hud._boss_panel.visible = false

		for _f in range(16):
			await process_frame
		if gw_r61b.hud != null and gw_r61b.hud._boss_panel != null:
			gw_r61b.hud._boss_panel.visible = false
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r61_02 := root.get_texture().get_image()
		img_r61_02.save_png(r61_dir.path_join("r61_02_konpeito_starfall_sunsail.png"))
		img_r61_02.save_png(MODELS_DIR.path_join("r61_02_konpeito_starfall_sunsail.png"))
		print("[SHOWCASE] Saved ", r61_dir.path_join("r61_02_konpeito_starfall_sunsail.png"), " size=", img_r61_02.get_size())

	gw_r61b.queue_free()
	await process_frame

	# 3. r61_03_desert_royal_fashion_lineup.png (1920x1080): Live Forward+ Vulkan showcase lineup of Round 61's
	#    311 Free Cosmetics: NausicaaOasisDancer + desert_ponytail_jewel + sun_carpet_wings (front + rear showing
	#    billowing carpet wings & lanterns!), AshitakaDuneNomad, Blue Chicken in camel_plush (front + rear showing
	#    0% comb poke-through!), and Dwarf Pony in sun_sphinx_gold_steed!
	var st61 := _create_studio_stage(Vector2i(1920, 1080))
	var vp61: SubViewport = st61["vp"]
	var cam61: Camera3D = st61["cam"]
	var stage61: Node3D = st61["stage"]
	cam61.fov = 24.5
	cam61.look_at_from_position(Vector3(0.0, 1.54, 13.85), Vector3(0.0, 0.90, 0.20), Vector3.UP)

	var oasis_f61: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "nausicaa_oasis_dancer", "royal_azure", false, "sun_carpet_wings", "none", "desert_ponytail_jewel", "outfit_default")
	if oasis_f61["node"] != null:
		var of_n := oasis_f61["node"] as Node3D
		of_n.position = Vector3(-3.98, 0.0, 0.28)
		of_n.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage61.add_child(of_n)
		_play_clip(of_n, ["Emote_Wave", "Idle"], 0.22)

	var oasis_r61: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "nausicaa_oasis_dancer", "royal_azure", false, "sun_carpet_wings", "none", "desert_ponytail_jewel", "outfit_default")
	if oasis_r61["node"] != null:
		var or_n := oasis_r61["node"] as Node3D
		or_n.position = Vector3(-2.38, 0.0, 0.30)
		or_n.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage61.add_child(or_n)
		_play_clip(or_n, ["Idle"], 0.16)

	var nomad_f61: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "ashitaka_dune_nomad", "royal_azure", false, "none", "none", "outfit_default", "outfit_default")
	if nomad_f61["node"] != null:
		var nf_n := nomad_f61["node"] as Node3D
		nf_n.position = Vector3(-0.82, 0.0, 0.32)
		nf_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage61.add_child(nf_n)
		_play_clip(nf_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps61 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps61 != null:
		var ch_cam_f := ch_ps61.instantiate() as Node3D
		ch_cam_f.position = Vector3(0.54, 0.0, 1.32)
		ch_cam_f.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		_skin_applier.apply_chicken_style(ch_cam_f, "blue_royal", "crown", "camel_plush")
		stage61.add_child(ch_cam_f)
		_play_clip(ch_cam_f, ["Idle"], 0.14)

		var ch_cam_r := ch_ps61.instantiate() as Node3D
		ch_cam_r.position = Vector3(1.80, 0.0, 1.28)
		ch_cam_r.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		_skin_applier.apply_chicken_style(ch_cam_r, "blue_royal", "crown", "camel_plush")
		stage61.add_child(ch_cam_r)
		_play_clip(ch_cam_r, ["Idle"], 0.28)

	var m_sphinx61 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage61, Vector3(3.92, 0.0, 0.05), Vector3(0.0, -34.0, 0.0), 0.48)
	if m_sphinx61 != null:
		_skin_applier.equip_warhorse_armor(m_sphinx61, "royal_azure", "sun_sphinx_gold_steed", "none")
		_play_clip(m_sphinx61, ["AnimalArmature|Idle"], 0.14)

	for _i in range(8):
		await process_frame
	var img_r61_03 := vp61.get_texture().get_image()
	img_r61_03.save_png(r61_dir.path_join("r61_03_desert_royal_fashion_lineup.png"))
	img_r61_03.save_png(MODELS_DIR.path_join("r61_03_desert_royal_fashion_lineup.png"))
	print("[SHOWCASE] Saved ", r61_dir.path_join("r61_03_desert_royal_fashion_lineup.png"), " size=", img_r61_03.get_size())
	_clear_stage(stage61)
	vp61.queue_free()
	await process_frame


func _capture_r62_showcase_1080() -> void:
	var r62_dir: String = OUT_DIR.path_join("r62")
	DirAccess.make_dir_recursive_absolute(r62_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r62_01_clocktower_duo_synergy_live.png (1920x1080): Live Autumn scene outside Enterable #16
	#    Sunstone Autumn Clocktower Belfry showing open arched door, golden moon-clockface, East stairs & 2F balcony,
	#    Hero (SophieClockworkScribe + clockwork_twintails + clockwork_tophat) & Duo Partner (BaronClockworkGent)
	#    linked by glowing golden-sakura DuoSpiritTetherBeam, and live DuoSynergyPill HUD (zero overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = true
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "sophie_clockwork_scribe"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "clockwork_tophat"
	_cfg.selected_hero_hair = "clockwork_twintails"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_chicken_skin = "autumn_clockwork_brass"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "owl_clockwork"
	_cfg.selected_mount_skin = "baron_clockwork_steed"
	_cfg.selected_mount_hair = "autumn_braid_ribbons"
	_net.start_solo(4)

	var gw_r62a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r62a)
	for _f in range(8):
		await process_frame

	var lp_r62a: Node3D = gw_r62a.local_player as Node3D
	var dp_r62a: Node3D = gw_r62a.get_duo_partner_for(lp_r62a) as Node3D if is_instance_valid(lp_r62a) else null
	if gw_r62a.storm_zone != null:
		gw_r62a.storm_zone.visible = false
	if gw_r62a.world_builder != null:
		var cld_r62a: Node3D = gw_r62a.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r62a):
			cld_r62a.visible = false
		for lbl_c62a in gw_r62a.find_children("*", "Label3D", true, false):
			if lbl_c62a is Label3D and "HOT ZONE" in (lbl_c62a as Label3D).text:
				(lbl_c62a as Label3D).visible = false

	var ct_nd62: Node3D = gw_r62a.world_builder.enterable_clocktower_node as Node3D if gw_r62a.world_builder != null else null
	if is_instance_valid(lp_r62a) and is_instance_valid(dp_r62a) and is_instance_valid(ct_nd62):
		for cid_62a in gw_r62a.combatants.keys():
			var cb62a: Node3D = gw_r62a.combatants[cid_62a] as Node3D
			if is_instance_valid(cb62a) and cb62a != lp_r62a and cb62a != dp_r62a:
				cb62a.global_position = Vector3(-220.0, float(_terrain_math.get_height(-220.0, -220.0)) + 0.1, -220.0)
				cb62a.set_physics_process(false)

		# Dress Duo Partner in BaronClockworkGent + clockwork_tophat for Round 62 duo showcase!
		dp_r62a.gender = "male"
		dp_r62a.class_id = "warrior"
		dp_r62a.outfit_id = "baron_clockwork_gent"
		dp_r62a.skin_id = "royal_azure"
		dp_r62a.headgear_id = "clockwork_tophat"
		dp_r62a.hero_hair_id = "outfit_default"
		if dp_r62a._human_node != null and is_instance_valid(dp_r62a._human_node):
			_skin_applier._retain_node_materials(dp_r62a._human_node)
			dp_r62a._human_node.queue_free()
		var baron_built: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "baron_clockwork_gent", "royal_azure", true, "none", "clockwork_tophat", "outfit_default", "outfit_default")
		if baron_built["node"] != null and dp_r62a._visual_pivot != null:
			var bn_n: Node3D = baron_built["node"] as Node3D
			dp_r62a._human_node = bn_n
			dp_r62a._human_anim = baron_built["anim"]
			dp_r62a._visual_pivot.add_child(bn_n)
			_skin_applier.swap_weapon_model_tier(bn_n, "warrior", 3)
			_play_clip(bn_n, ["Emote_Cheer", "Idle_Axe", "Idle"], 0.22)

		var lp_w62: Vector3 = ct_nd62.global_transform * Vector3(-1.35, 0.0, 8.20)
		lp_w62.y = float(_terrain_math.get_height(lp_w62.x, lp_w62.z)) + 0.04
		var dp_w62: Vector3 = ct_nd62.global_transform * Vector3(2.85, 0.0, 7.80)
		dp_w62.y = float(_terrain_math.get_height(dp_w62.x, dp_w62.z)) + 0.04

		lp_r62a.global_position = lp_w62
		lp_r62a.velocity = Vector3.ZERO
		lp_r62a.life_state = 0
		lp_r62a.is_gliding = false
		lp_r62a.is_ziplining = false
		lp_r62a.weapon_rarity = 3
		lp_r62a.starforged_weapon = true
		lp_r62a.shards = 240
		lp_r62a.hp = 1150.0
		lp_r62a.armor = 720.0
		lp_r62a.overcharge = 45.0
		lp_r62a.sync_inventory_now()
		lp_r62a.set_physics_process(false)
		if lp_r62a._human_node != null:
			_skin_applier.swap_weapon_model_tier(lp_r62a._human_node, "mage", 3)
			_play_clip(lp_r62a._human_node, ["Emote_Wave", "Idle_Staff", "Idle"], 0.26)

		dp_r62a.global_position = dp_w62
		dp_r62a.velocity = Vector3.ZERO
		dp_r62a.life_state = 0
		dp_r62a.hp = 1280.0
		dp_r62a.armor = 780.0
		dp_r62a.overcharge = 40.0
		dp_r62a.set_physics_process(false)

		# 3/4 Front-East camera showcasing full Clocktower roof, arched doorway, golden moon-clockface, East stairs, 2F balcony,
		# and full-body Sophie & Baron unobstructed above HUD linked by glowing DuoSpiritTetherBeam!
		var cam62a := Camera3D.new()
		cam62a.name = "ShowcaseR62ClocktowerCam"
		cam62a.fov = 47.0
		gw_r62a.add_child(cam62a)
		var cam62a_pos: Vector3 = ct_nd62.global_transform * Vector3(13.80, 5.20, 19.60)
		var cam62a_gnd: float = float(_terrain_math.get_height(cam62a_pos.x, cam62a_pos.z))
		cam62a_pos.y = maxf(cam62a_pos.y, cam62a_gnd + 2.2)
		var cam62a_tgt: Vector3 = ct_nd62.global_transform * Vector3(1.10, 4.45, 1.40)
		cam62a.look_at_from_position(cam62a_pos, cam62a_tgt, Vector3.UP)
		cam62a.make_current()

		# Face both heroes 3/4 toward camera & each other
		var lp_to_cam: Vector3 = (cam62a_pos - lp_w62) * 0.72 + (dp_w62 - lp_w62) * 0.28
		lp_to_cam.y = 0.0
		lp_r62a._visual_yaw = atan2(lp_to_cam.x, lp_to_cam.z)
		if lp_r62a._visual_pivot != null:
			lp_r62a._visual_pivot.rotation.y = lp_r62a._visual_yaw
		var dp_to_cam: Vector3 = (cam62a_pos - dp_w62) * 0.72 + (lp_w62 - dp_w62) * 0.28
		dp_to_cam.y = 0.0
		dp_r62a._visual_yaw = atan2(dp_to_cam.x, dp_to_cam.z)
		if dp_r62a._visual_pivot != null:
			dp_r62a._visual_pivot.rotation.y = dp_r62a._visual_yaw

		# Trigger real Duo Team Synergy Resonance [X] so DuoSpiritTetherBeam + DuoSynergyPill HUD shine live!
		lp_r62a.clear_duo_resonance_authority(true)
		dp_r62a.clear_duo_resonance_authority(true)
		gw_r62a.request_duo_synergy_resonance(lp_r62a)

		if gw_r62a.hud != null:
			if "_feed_vbox" in gw_r62a.hud and is_instance_valid(gw_r62a.hud._feed_vbox):
				for fch62a in gw_r62a.hud._feed_vbox.get_children():
					fch62a.queue_free()
			if "_combat_popups" in gw_r62a.hud:
				gw_r62a.hud._combat_popups.clear()
			if gw_r62a.hud._first_match_guide_panel != null:
				gw_r62a.hud._first_match_guide_panel.visible = false
			gw_r62a.hud.set_interaction_prompt("")
			gw_r62a.hud.refresh_player_stats(lp_r62a)
			gw_r62a.hud.refresh_world_status()
			gw_r62a.hud._refresh_abilities_and_banners()

		for _f in range(12):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r62_01 := root.get_texture().get_image()
		img_r62_01.save_png(r62_dir.path_join("r62_01_clocktower_duo_synergy_live.png"))
		img_r62_01.save_png(MODELS_DIR.path_join("r62_01_clocktower_duo_synergy_live.png"))
		print("[SHOWCASE] Saved ", r62_dir.path_join("r62_01_clocktower_duo_synergy_live.png"), " size=", img_r62_01.get_size())

	gw_r62a.queue_free()
	_cfg.solo_duo_partner = false
	await process_frame

	# 2. r62_02_koriko_seaside_inn_live.png (1920x1080): Live sunlit western cliffside Enterable #17
	#    Koriko Seaside Cliffside Inn showing Mediterranean terracotta roof, striped awning arch,
	#    flower-boxed 2F terrace & coastal stairs!
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "sophie_clockwork_scribe"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "clockwork_twintails"
	_cfg.selected_hero_hair_color = "outfit_default"
	_net.start_solo(4)

	var gw_r62b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r62b)
	for _f in range(8):
		await process_frame

	var lp_r62b: Node3D = gw_r62b.local_player as Node3D
	if gw_r62b.storm_zone != null:
		gw_r62b.storm_zone.visible = false
	if gw_r62b.world_builder != null:
		var cld_r62b: Node3D = gw_r62b.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r62b):
			cld_r62b.visible = false
		for lbl_c62b in gw_r62b.find_children("*", "Label3D", true, false):
			if lbl_c62b is Label3D and "HOT ZONE" in (lbl_c62b as Label3D).text:
				(lbl_c62b as Label3D).visible = false

	var ki_nd62: Node3D = gw_r62b.world_builder.enterable_koriko_inn_node as Node3D if gw_r62b.world_builder != null else null
	if is_instance_valid(lp_r62b) and is_instance_valid(ki_nd62):
		for cid_62b in gw_r62b.combatants.keys():
			var cb62b: Node3D = gw_r62b.combatants[cid_62b] as Node3D
			if is_instance_valid(cb62b) and cb62b != lp_r62b:
				cb62b.global_position = Vector3(220.0, float(_terrain_math.get_height(220.0, 220.0)) + 0.1, 220.0)
				cb62b.set_physics_process(false)

		# Position Sophie cleanly in open sunlit forecourt in front of the striped bakery awning arch (unobstructed above HUD!)
		var ki_hero_pos: Vector3 = ki_nd62.global_transform * Vector3(-0.35, 0.0, 7.80)
		ki_hero_pos.y = float(_terrain_math.get_height(ki_hero_pos.x, ki_hero_pos.z)) + 0.04
		lp_r62b.global_position = ki_hero_pos
		lp_r62b.velocity = Vector3.ZERO
		lp_r62b.life_state = 0
		lp_r62b.is_gliding = false
		lp_r62b.is_ziplining = false
		lp_r62b.weapon_rarity = 3
		lp_r62b.shards = 215
		lp_r62b.hp = lp_r62b.max_hp
		lp_r62b.armor = 900.0
		lp_r62b.sync_inventory_now()
		lp_r62b.set_physics_process(false)
		if lp_r62b._human_node != null:
			_play_clip(lp_r62b._human_node, ["Emote_Wave", "Idle"], 0.25)

		var cam62b := Camera3D.new()
		cam62b.name = "ShowcaseR62KorikoInnCam"
		cam62b.fov = 47.0
		gw_r62b.add_child(cam62b)
		var cam62b_pos: Vector3 = ki_nd62.global_transform * Vector3(13.60, 5.10, 19.20)
		var cam62b_gnd: float = float(_terrain_math.get_height(cam62b_pos.x, cam62b_pos.z))
		cam62b_pos.y = maxf(cam62b_pos.y, cam62b_gnd + 2.2)
		var cam62b_tgt: Vector3 = ki_nd62.global_transform * Vector3(1.15, 4.10, 1.00)
		cam62b.look_at_from_position(cam62b_pos, cam62b_tgt, Vector3.UP)
		cam62b.make_current()

		var kb_face: Vector3 = cam62b_pos - ki_hero_pos
		kb_face.y = 0.0
		lp_r62b._visual_yaw = atan2(kb_face.x, kb_face.z) - 0.18
		if lp_r62b._visual_pivot != null:
			lp_r62b._visual_pivot.rotation.y = lp_r62b._visual_yaw

		if gw_r62b.hud != null:
			if "_feed_vbox" in gw_r62b.hud and is_instance_valid(gw_r62b.hud._feed_vbox):
				for fch62b in gw_r62b.hud._feed_vbox.get_children():
					fch62b.queue_free()
			if "_combat_popups" in gw_r62b.hud:
				gw_r62b.hud._combat_popups.clear()
			if gw_r62b.hud._first_match_guide_panel != null:
				gw_r62b.hud._first_match_guide_panel.visible = false
			gw_r62b.hud.set_interaction_prompt("")
			gw_r62b.hud.refresh_player_stats(lp_r62b)
			gw_r62b.hud.refresh_world_status()
			gw_r62b.hud._refresh_abilities_and_banners()

		for _f in range(14):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r62_02 := root.get_texture().get_image()
		img_r62_02.save_png(r62_dir.path_join("r62_02_koriko_seaside_inn_live.png"))
		img_r62_02.save_png(MODELS_DIR.path_join("r62_02_koriko_seaside_inn_live.png"))
		print("[SHOWCASE] Saved ", r62_dir.path_join("r62_02_koriko_seaside_inn_live.png"), " size=", img_r62_02.get_size())

	gw_r62b.queue_free()
	await process_frame

	# 3. r62_03_lobby_5boss_trophy_codex.png (1920x1080): Live 1080p Lobby 🏆 สถิติ (Career Dashboard)
	#    displaying the brand-new 👑 ทำเนียบ 5 บอสธาตุแห่งเกาะ (5-Boss Pantheon Codex) with populated boss kills
	#    & golden 👑 ครบทุกธาตุ! badge (zero overflow/clipping!).
	var sv_bk_sc62: Dictionary = _cfg.career_boss_kills.duplicate(true)
	var sv_w_sc62: int = _cfg.career_wins
	var sv_m_sc62: int = _cfg.career_matches
	var sv_k_sc62: int = _cfg.career_kills
	var sv_a_sc62: int = _cfg.career_assists
	var sv_d_sc62: int = _cfg.career_best_damage
	_cfg.career_wins = 12
	_cfg.career_matches = 18
	_cfg.career_kills = 64
	_cfg.career_assists = 21
	_cfg.career_best_damage = 8420
	_cfg.career_boss_kills = {
		"titan": 4,
		"forest_stag": 3,
		"magma_colossus": 2,
		"frost_wyrm": 2,
		"sun_sphinx": 3,
	}
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "sophie_clockwork_scribe"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "clockwork_tophat"
	_cfg.selected_hero_hair = "clockwork_twintails"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_chicken_skin = "autumn_clockwork_brass"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "owl_clockwork"
	_cfg.selected_mount_skin = "baron_clockwork_steed"
	_cfg.selected_mount_hair = "autumn_braid_ribbons"

	var mm_r62: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm_r62)
	for _f in range(6):
		await process_frame
	mm_r62.select_lobby_tab("career", false)
	mm_r62._refresh_career_dashboard()
	for _f in range(6):
		await process_frame
	var codex_card_sc: Control = mm_r62.find_child("CareerBossCodexCard", true, false) as Control
	if codex_card_sc != null:
		var anc_sc: Node = codex_card_sc.get_parent()
		while anc_sc != null and not (anc_sc is ScrollContainer):
			anc_sc = anc_sc.get_parent()
		if anc_sc is ScrollContainer:
			var sc_box: ScrollContainer = anc_sc as ScrollContainer
			sc_box.scroll_vertical = int(maxf(0.0, codex_card_sc.position.y - 16.0))
	for _f in range(10):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img_r62_03 := root.get_texture().get_image()
	img_r62_03.save_png(r62_dir.path_join("r62_03_lobby_5boss_trophy_codex.png"))
	img_r62_03.save_png(MODELS_DIR.path_join("r62_03_lobby_5boss_trophy_codex.png"))
	print("[SHOWCASE] Saved ", r62_dir.path_join("r62_03_lobby_5boss_trophy_codex.png"), " size=", img_r62_03.get_size())

	mm_r62.queue_free()
	_cfg.career_boss_kills = sv_bk_sc62
	_cfg.career_wins = sv_w_sc62
	_cfg.career_matches = sv_m_sc62
	_cfg.career_kills = sv_k_sc62
	_cfg.career_assists = sv_a_sc62
	_cfg.career_best_damage = sv_d_sc62
	await process_frame

	# 4. r62_04_clockwork_fashion_320_milestone.png (1920x1080): Live Forward+ Vulkan lineup of Round 62's
	#    320 Free Cosmetics Milestone: SophieClockworkScribe + clockwork_twintails (front & rear),
	#    BaronClockworkGent + clockwork_tophat, Blue Chicken in owl_clockwork (front & rear showing 0% comb
	#    poke-through!), and Dwarf Pony in baron_clockwork_steed + autumn_braid_ribbons (0% ear/eye clipping)!
	var st62 := _create_studio_stage(Vector2i(1920, 1080))
	var vp62: SubViewport = st62["vp"]
	var cam62: Camera3D = st62["cam"]
	var stage62: Node3D = st62["stage"]
	cam62.fov = 24.5
	cam62.look_at_from_position(Vector3(0.0, 1.54, 13.85), Vector3(0.0, 0.90, 0.20), Vector3.UP)

	var sophie_f62: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sophie_clockwork_scribe", "royal_azure", false, "none", "none", "clockwork_twintails", "outfit_default")
	if sophie_f62["node"] != null:
		var sf_n := sophie_f62["node"] as Node3D
		sf_n.position = Vector3(-3.98, 0.0, 0.28)
		sf_n.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage62.add_child(sf_n)
		_play_clip(sf_n, ["Emote_Wave", "Idle"], 0.22)

	var sophie_r62: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "sophie_clockwork_scribe", "royal_azure", false, "none", "none", "clockwork_twintails", "outfit_default")
	if sophie_r62["node"] != null:
		var sr_n := sophie_r62["node"] as Node3D
		sr_n.position = Vector3(-2.38, 0.0, 0.30)
		sr_n.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage62.add_child(sr_n)
		_play_clip(sr_n, ["Idle"], 0.16)

	var baron_f62: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "baron_clockwork_gent", "royal_azure", false, "none", "clockwork_tophat", "outfit_default", "outfit_default")
	if baron_f62["node"] != null:
		var bf_n := baron_f62["node"] as Node3D
		bf_n.position = Vector3(-0.82, 0.0, 0.32)
		bf_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage62.add_child(bf_n)
		_play_clip(bf_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps62 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps62 != null:
		var ch_owl_f := ch_ps62.instantiate() as Node3D
		ch_owl_f.position = Vector3(0.54, 0.0, 1.32)
		ch_owl_f.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		_skin_applier.apply_chicken_style(ch_owl_f, "blue_royal", "crown", "owl_clockwork")
		stage62.add_child(ch_owl_f)
		_play_clip(ch_owl_f, ["Idle"], 0.14)

		var ch_owl_r := ch_ps62.instantiate() as Node3D
		ch_owl_r.position = Vector3(1.80, 0.0, 1.28)
		ch_owl_r.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		_skin_applier.apply_chicken_style(ch_owl_r, "blue_royal", "crown", "owl_clockwork")
		stage62.add_child(ch_owl_r)
		_play_clip(ch_owl_r, ["Idle"], 0.28)

	var m_baron62 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage62, Vector3(3.88, 0.0, 0.05), Vector3(0.0, -34.0, 0.0), 0.48)
	if m_baron62 != null:
		_skin_applier.equip_warhorse_armor(m_baron62, "royal_azure", "baron_clockwork_steed", "autumn_braid_ribbons")
		_play_clip(m_baron62, ["AnimalArmature|Idle"], 0.14)

	for _i in range(8):
		await process_frame
	var img_r62_04 := vp62.get_texture().get_image()
	img_r62_04.save_png(r62_dir.path_join("r62_04_clockwork_fashion_320_milestone.png"))
	img_r62_04.save_png(MODELS_DIR.path_join("r62_04_clockwork_fashion_320_milestone.png"))
	print("[SHOWCASE] Saved ", r62_dir.path_join("r62_04_clockwork_fashion_320_milestone.png"), " size=", img_r62_04.get_size())
	_clear_stage(stage62)
	vp62.queue_free()
	await process_frame


func _capture_r63_showcase_1080() -> void:
	var r63_dir: String = OUT_DIR.path_join("r63")
	DirAccess.make_dir_recursive_absolute(r63_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r63_01_night_market_stalls_live.png (1920x1080): Live Twilight Spirit Night-Market Ramen & Dango Stall
	#    in Crown Forge plaza showing glowing red-cream lanterns, indigo noren, ramen bowls & dango tray,
	#    Hero in ChihiroFestivalYukata + festival_odango_buns + festival_taiko_halo with golden ChampionStreakAura,
	#    ChampionStreakPill (🔥 ไร้พ่าย x3) and FestivalVigorPill (🍜 พลังเทศกาล, zero HUD overlap!).
	_cfg.time_of_day = "twilight"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "chihiro_festival_yukata"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "festival_taiko_halo"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "festival_odango_buns"
	_cfg.selected_hero_hair_color = "midnight_ink"
	_cfg.selected_chicken_skin = "hanami_dango_tricolor"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "taiyaki_festival"
	_cfg.selected_mount_skin = "festival_lantern_steed"
	_cfg.selected_mount_hair = "sakura_festival_tassels"
	_net.start_solo(4)

	var gw_r63a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r63a)
	for _f in range(8):
		await process_frame

	var lp_r63a: Node3D = gw_r63a.local_player as Node3D
	if gw_r63a.storm_zone != null:
		gw_r63a.storm_zone.visible = false
	if gw_r63a.world_builder != null:
		var cld_r63a: Node3D = gw_r63a.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r63a):
			cld_r63a.visible = false
		for lbl_c63a in gw_r63a.find_children("*", "Label3D", true, false):
			if lbl_c63a is Label3D and "HOT ZONE" in (lbl_c63a as Label3D).text:
				(lbl_c63a as Label3D).visible = false

	if is_instance_valid(lp_r63a) and gw_r63a.world_builder != null and gw_r63a.world_builder.night_market_stalls.size() >= 1:
		for cid_63a in gw_r63a.combatants.keys():
			var cb63a: Node3D = gw_r63a.combatants[cid_63a] as Node3D
			if is_instance_valid(cb63a) and cb63a != lp_r63a:
				cb63a.global_position = Vector3(-220.0, float(_terrain_math.get_height(-220.0, -220.0)) + 0.1, -220.0)
				cb63a.set_physics_process(false)

		var nm0_d: Dictionary = gw_r63a.world_builder.night_market_stalls[0]
		var nm0_nd: Node3D = nm0_d.get("node") as Node3D
		if is_instance_valid(nm0_nd):
			var h_pos63a: Vector3 = nm0_nd.global_transform * Vector3(-1.55, 0.0, 2.35)
			h_pos63a.y = float(_terrain_math.get_height(h_pos63a.x, h_pos63a.z)) + 0.04
			lp_r63a.global_position = h_pos63a
			lp_r63a.velocity = Vector3.ZERO
			lp_r63a.life_state = 0
			lp_r63a.is_gliding = false
			lp_r63a.is_ziplining = false
			lp_r63a.weapon_rarity = 3
			lp_r63a.shards = 285
			lp_r63a.hp = lp_r63a.max_hp
			lp_r63a.armor = lp_r63a.max_armor
			lp_r63a.call("reset_kill_streak_authority")
			lp_r63a.call("on_kill_streak_increment_authority")
			lp_r63a.call("on_kill_streak_increment_authority")
			lp_r63a.call("on_kill_streak_increment_authority")
			lp_r63a.call("apply_festival_vigor_authority", 28.0)
			lp_r63a.sync_inventory_now()
			lp_r63a.set_physics_process(false)
			if lp_r63a._human_node != null:
				_skin_applier.swap_weapon_model_tier(lp_r63a._human_node, "mage", 3)
				_play_clip(lp_r63a._human_node, ["Emote_Wave", "Idle_Staff", "Idle"], 0.25)

			var cam63a := Camera3D.new()
			cam63a.name = "ShowcaseR63NightMarketCam"
			cam63a.fov = 45.0
			gw_r63a.add_child(cam63a)
			var cam63a_pos: Vector3 = nm0_nd.global_transform * Vector3(3.35, 2.30, 7.65)
			var cam63a_gnd: float = float(_terrain_math.get_height(cam63a_pos.x, cam63a_pos.z))
			cam63a_pos.y = maxf(cam63a_pos.y, cam63a_gnd + 1.8)
			var cam63a_tgt: Vector3 = nm0_nd.global_transform * Vector3(-0.35, 1.65, 0.45)
			cam63a.look_at_from_position(cam63a_pos, cam63a_tgt, Vector3.UP)
			cam63a.make_current()

			var f_dir63a: Vector3 = cam63a_pos - h_pos63a
			f_dir63a.y = 0.0
			lp_r63a._visual_yaw = atan2(f_dir63a.x, f_dir63a.z) - 0.12
			if lp_r63a._visual_pivot != null:
				lp_r63a._visual_pivot.rotation.y = lp_r63a._visual_yaw

			if gw_r63a.hud != null:
				if "_feed_vbox" in gw_r63a.hud and is_instance_valid(gw_r63a.hud._feed_vbox):
					for fch63a in gw_r63a.hud._feed_vbox.get_children():
						fch63a.queue_free()
				if "_combat_popups" in gw_r63a.hud:
					gw_r63a.hud._combat_popups.clear()
				if gw_r63a.hud._first_match_guide_panel != null:
					gw_r63a.hud._first_match_guide_panel.visible = false
				gw_r63a.hud.set_interaction_prompt("")
				gw_r63a.hud.refresh_player_stats(lp_r63a)
				gw_r63a.hud.refresh_world_status()
				gw_r63a.hud._refresh_abilities_and_banners()

			for _f in range(12):
				await process_frame
			if gw_r63a.hud != null and "_zone_banner" in gw_r63a.hud and is_instance_valid(gw_r63a.hud._zone_banner):
				gw_r63a.hud._zone_banner.visible = false
			await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img_r63_01 := root.get_texture().get_image()
			img_r63_01.save_png(r63_dir.path_join("r63_01_night_market_stalls_live.png"))
			img_r63_01.save_png(MODELS_DIR.path_join("r63_01_night_market_stalls_live.png"))
			print("[SHOWCASE] Saved ", r63_dir.path_join("r63_01_night_market_stalls_live.png"), " size=", img_r63_01.get_size())

	gw_r63a.queue_free()
	await process_frame

	# 2. r63_02_sky_lantern_altar_flock.png (1920x1080): Live Twilight Moon-Festival Sky Lantern Release Altar
	#    with a flock of 7 glowing golden Ghibli sky lanterns rising cleanly into the twilight sky,
	#    Hero in HakuFestivalHakama releasing lanterns, and live Minimap recon markers!
	_cfg.time_of_day = "twilight"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "male"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "haku_festival_hakama"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_r63b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r63b)
	for _f in range(8):
		await process_frame

	var lp_r63b: Node3D = gw_r63b.local_player as Node3D
	if gw_r63b.storm_zone != null:
		gw_r63b.storm_zone.visible = false
	if gw_r63b.world_builder != null:
		var cld_r63b: Node3D = gw_r63b.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r63b):
			cld_r63b.visible = false
		for lbl_c63b in gw_r63b.find_children("*", "Label3D", true, false):
			if lbl_c63b is Label3D and "HOT ZONE" in (lbl_c63b as Label3D).text:
				(lbl_c63b as Label3D).visible = false

	if is_instance_valid(lp_r63b) and gw_r63b.world_builder != null and gw_r63b.world_builder.sky_lantern_altars.size() >= 1:
		var sl0_d: Dictionary = gw_r63b.world_builder.sky_lantern_altars[0]
		var sl0_nd: Node3D = sl0_d.get("node") as Node3D
		var sl0_id: String = String(sl0_d.get("id", "sakura_hill_altar"))
		var sl0_pos: Vector3 = sl0_d.get("pos", Vector3(156.0, 8.4, 4.0)) as Vector3
		if is_instance_valid(sl0_nd):
			# Position 2 enemies within 85m (off-camera to the sides/rear) so live Minimap recon diamonds glow clearly!
			var placed_foes63b := 0
			for cid_63b in gw_r63b.combatants.keys():
				var cb63b: Node3D = gw_r63b.combatants[cid_63b] as Node3D
				if is_instance_valid(cb63b) and cb63b != lp_r63b:
					cb63b.set_physics_process(false)
					if placed_foes63b == 0:
						var f0p := Vector3(sl0_pos.x - 38.0, float(_terrain_math.get_height(sl0_pos.x - 38.0, sl0_pos.z + 24.0)) + 0.1, sl0_pos.z + 24.0)
						cb63b.global_position = f0p
						placed_foes63b += 1
					elif placed_foes63b == 1:
						var f1p := Vector3(sl0_pos.x + 34.0, float(_terrain_math.get_height(sl0_pos.x + 34.0, sl0_pos.z - 30.0)) + 0.1, sl0_pos.z - 30.0)
						cb63b.global_position = f1p
						placed_foes63b += 1
					else:
						cb63b.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)

			var h_pos63b: Vector3 = sl0_nd.global_transform * Vector3(-2.15, 0.0, 2.25)
			h_pos63b.y = float(_terrain_math.get_height(h_pos63b.x, h_pos63b.z)) + 0.04
			lp_r63b.global_position = h_pos63b
			lp_r63b.velocity = Vector3.ZERO
			lp_r63b.life_state = 0
			lp_r63b.is_gliding = false
			lp_r63b.is_ziplining = false
			lp_r63b.weapon_rarity = 3
			lp_r63b.shards = 160
			lp_r63b.overcharge = 35.0
			lp_r63b.hp = lp_r63b.max_hp
			lp_r63b.armor = lp_r63b.max_armor
			lp_r63b.sync_inventory_now()
			lp_r63b.set_physics_process(false)
			if lp_r63b._human_node != null:
				_skin_applier.swap_weapon_model_tier(lp_r63b._human_node, "warrior", 3)
				_play_clip(lp_r63b._human_node, ["Emote_Cheer", "Emote_Wave", "Idle"], 0.24)

			# Release real 7-lantern flock and lift ~0.48s so all 7 glowing golden lanterns float mid-frame in the twilight sky!
			gw_r63b.call("try_release_sky_lanterns", lp_r63b, sl0_id)
			for _lt in range(3):
				gw_r63b.call("_update_rising_sky_lanterns", 0.16)
			# Freeze sky lantern updates on capture frame while preserving their elevated positions
			gw_r63b.set_process(false)

			var cam63b := Camera3D.new()
			cam63b.name = "ShowcaseR63SkyLanternCam"
			cam63b.fov = 56.0
			gw_r63b.add_child(cam63b)
			var cam63b_pos: Vector3 = sl0_nd.global_transform * Vector3(6.10, 2.15, 10.60)
			var cam63b_gnd: float = float(_terrain_math.get_height(cam63b_pos.x, cam63b_pos.z))
			cam63b_pos.y = maxf(cam63b_pos.y, cam63b_gnd + 1.9)
			var cam63b_tgt: Vector3 = sl0_nd.global_transform * Vector3(-0.40, 4.10, 0.0)
			cam63b.look_at_from_position(cam63b_pos, cam63b_tgt, Vector3.UP)
			cam63b.make_current()

			var f_dir63b: Vector3 = cam63b_pos - h_pos63b
			f_dir63b.y = 0.0
			lp_r63b._visual_yaw = atan2(f_dir63b.x, f_dir63b.z) - 0.14
			if lp_r63b._visual_pivot != null:
				lp_r63b._visual_pivot.rotation.y = lp_r63b._visual_yaw

			if gw_r63b.hud != null:
				if "_feed_vbox" in gw_r63b.hud and is_instance_valid(gw_r63b.hud._feed_vbox):
					for fch63b in gw_r63b.hud._feed_vbox.get_children():
						fch63b.queue_free()
				if "_combat_popups" in gw_r63b.hud:
					gw_r63b.hud._combat_popups.clear()
				if gw_r63b.hud._first_match_guide_panel != null:
					gw_r63b.hud._first_match_guide_panel.visible = false
				gw_r63b.hud.set_interaction_prompt("")
				gw_r63b.hud.refresh_player_stats(lp_r63b)
				gw_r63b.hud.refresh_world_status()
				gw_r63b.hud._refresh_abilities_and_banners()

			for _f in range(12):
				await process_frame
			if gw_r63b.hud != null:
				if "_zone_banner" in gw_r63b.hud and is_instance_valid(gw_r63b.hud._zone_banner):
					gw_r63b.hud._zone_banner.visible = false
				if "_minimap" in gw_r63b.hud and is_instance_valid(gw_r63b.hud._minimap):
					gw_r63b.hud._minimap.queue_redraw()
			await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img_r63_02 := root.get_texture().get_image()
			img_r63_02.save_png(r63_dir.path_join("r63_02_sky_lantern_altar_flock.png"))
			img_r63_02.save_png(MODELS_DIR.path_join("r63_02_sky_lantern_altar_flock.png"))
			print("[SHOWCASE] Saved ", r63_dir.path_join("r63_02_sky_lantern_altar_flock.png"), " size=", img_r63_02.get_size())

	gw_r63b.queue_free()
	await process_frame

	# 3. r63_03_sakura_festival_fashion_20th.png (1920x1080): Live Forward+ Vulkan lineup of Theme Set #20
	#    (sakura_moon_night_market, 329 Free Cosmetics): ChihiroFestivalYukata + festival_odango_buns +
	#    festival_taiko_halo (front + rear!), HakuFestivalHakama, Blue Chicken in taiyaki_festival (front + rear
	#    showing 0% comb poke-through!), and Dwarf Pony in festival_lantern_steed + sakura_festival_tassels!
	var st63 := _create_studio_stage(Vector2i(1920, 1080))
	var vp63: SubViewport = st63["vp"]
	var cam63: Camera3D = st63["cam"]
	var stage63: Node3D = st63["stage"]
	cam63.fov = 24.5
	cam63.look_at_from_position(Vector3(0.0, 1.48, 12.15), Vector3(0.0, 0.88, 0.25), Vector3.UP)

	var chihiro_f63: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "chihiro_festival_yukata", "royal_azure", false, "festival_taiko_halo", "none", "festival_odango_buns", "midnight_ink")
	if chihiro_f63["node"] != null:
		var cf_n := chihiro_f63["node"] as Node3D
		cf_n.position = Vector3(-3.98, 0.0, 0.28)
		cf_n.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage63.add_child(cf_n)
		_play_clip(cf_n, ["Emote_Wave", "Idle"], 0.22)

	var chihiro_r63: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "chihiro_festival_yukata", "royal_azure", false, "festival_taiko_halo", "none", "festival_odango_buns", "midnight_ink")
	if chihiro_r63["node"] != null:
		var cr_n := chihiro_r63["node"] as Node3D
		cr_n.position = Vector3(-2.38, 0.0, 0.30)
		cr_n.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage63.add_child(cr_n)
		_play_clip(cr_n, ["Idle"], 0.16)

	var haku_f63: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "haku_festival_hakama", "royal_azure", false, "none", "none", "outfit_default", "outfit_default")
	if haku_f63["node"] != null:
		var hf_n := haku_f63["node"] as Node3D
		hf_n.position = Vector3(-0.82, 0.0, 0.32)
		hf_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage63.add_child(hf_n)
		_play_clip(hf_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps63 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps63 != null:
		var ch_tai_f := ch_ps63.instantiate() as Node3D
		ch_tai_f.position = Vector3(0.54, 0.0, 1.32)
		ch_tai_f.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		_skin_applier.apply_chicken_style(ch_tai_f, "blue_royal", "crown", "taiyaki_festival")
		stage63.add_child(ch_tai_f)
		_play_clip(ch_tai_f, ["Idle"], 0.14)

		var ch_tai_r := ch_ps63.instantiate() as Node3D
		ch_tai_r.position = Vector3(1.80, 0.0, 1.28)
		ch_tai_r.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		_skin_applier.apply_chicken_style(ch_tai_r, "blue_royal", "crown", "taiyaki_festival")
		stage63.add_child(ch_tai_r)
		_play_clip(ch_tai_r, ["Idle"], 0.28)

	var m_fest63 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage63, Vector3(3.88, 0.0, 0.05), Vector3(0.0, -34.0, 0.0), 0.48)
	if m_fest63 != null:
		_skin_applier.equip_warhorse_armor(m_fest63, "royal_azure", "festival_lantern_steed", "sakura_festival_tassels")
		_play_clip(m_fest63, ["AnimalArmature|Idle"], 0.14)

	for _i in range(8):
		await process_frame
	var img_r63_03 := vp63.get_texture().get_image()
	img_r63_03.save_png(r63_dir.path_join("r63_03_sakura_festival_fashion_20th.png"))
	img_r63_03.save_png(MODELS_DIR.path_join("r63_03_sakura_festival_fashion_20th.png"))
	print("[SHOWCASE] Saved ", r63_dir.path_join("r63_03_sakura_festival_fashion_20th.png"), " size=", img_r63_03.get_size())
	_clear_stage(stage63)
	vp63.queue_free()
	await process_frame


func _capture_r64_showcase_1080() -> void:
	var r64_dir: String = OUT_DIR.path_join("r64")
	DirAccess.make_dir_recursive_absolute(r64_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r64_01_sky_glider_ring_course_live.png (1920x1080): Live 1080p golden sky scene showing Hero
	#    (KikiSkyStarWitch + celestial_halfup_ribbon + starlight_witch_hat) gliding through the ornate
	#    Laputa Golden Sky-Glider Wind-Chime Ring Course with glowing rings ahead + live SkyMomentumPill!
	_cfg.time_of_day = "sunset"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	_cfg.selected_chicken_skin = "starlight_cloud_pastel"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "cloud_sheep"
	_cfg.selected_mount_skin = "sky_witch_comet_steed"
	_cfg.selected_mount_hair = "cloud_puff_curls"
	_net.start_solo(4)

	var gw_r64a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r64a)
	for _f in range(8):
		await process_frame

	var lp_r64a: Node3D = gw_r64a.local_player as Node3D
	if gw_r64a.storm_zone != null:
		gw_r64a.storm_zone.visible = false
	if gw_r64a.world_builder != null:
		var cld_r64a: Node3D = gw_r64a.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r64a):
			cld_r64a.visible = false
		for lbl_c64a in gw_r64a.find_children("*", "Label3D", true, false):
			if lbl_c64a is Label3D and "HOT ZONE" in (lbl_c64a as Label3D).text:
				(lbl_c64a as Label3D).visible = false

	if is_instance_valid(lp_r64a) and gw_r64a.world_builder != null and gw_r64a.world_builder.sky_glider_rings.size() >= 4:
		for cid_64a in gw_r64a.combatants.keys():
			var cb64a: Node3D = gw_r64a.combatants[cid_64a] as Node3D
			if is_instance_valid(cb64a) and cb64a != lp_r64a:
				cb64a.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb64a.set_physics_process(false)

		var sr0_d: Dictionary = gw_r64a.world_builder.sky_glider_rings[0]
		var sr0_id: String = String(sr0_d.get("id", "laputa_crown_0"))
		var sr0_nd: Node3D = sr0_d.get("node") as Node3D
		var sr0_dir: Vector3 = sr0_d.get("dir", Vector3.FORWARD) as Vector3
		if is_instance_valid(sr0_nd):
			gw_r64a.set_physics_process(false)
			gw_r64a._sky_ring_cds["%d:%s" % [lp_r64a.entity_id, sr0_id]] = 8.0
			var h_pos64a: Vector3 = sr0_nd.global_transform * Vector3(-0.15, -0.55, -3.60)
			lp_r64a.global_position = h_pos64a
			lp_r64a.velocity = sr0_dir * 13.5
			lp_r64a.life_state = 0
			lp_r64a.is_ziplining = false
			lp_r64a.is_gliding = true
			lp_r64a.call("_apply_glider_state_local", true)
			lp_r64a._glider_unfurl_t = 1.0
			if lp_r64a._glider_visual_node != null and is_instance_valid(lp_r64a._glider_visual_node):
				lp_r64a._glider_visual_node.visible = true
				lp_r64a._glider_visual_node.scale = Vector3.ONE
			lp_r64a.weapon_rarity = 3
			lp_r64a.shards = 240
			lp_r64a.overcharge = 45.0
			lp_r64a.hp = lp_r64a.max_hp
			lp_r64a.armor = lp_r64a.max_armor
			lp_r64a.sky_ring_combo = 2
			lp_r64a.sky_ring_combo_timer = 7.5
			lp_r64a.sky_ambush_timer = 2.1
			lp_r64a.sync_inventory_now()
			lp_r64a.set_physics_process(false)
			var hdir_xz: Vector3 = Vector3(sr0_dir.x, 0.0, sr0_dir.z).normalized()
			lp_r64a._visual_yaw = atan2(hdir_xz.x, hdir_xz.z)
			if lp_r64a._visual_pivot != null:
				lp_r64a._visual_pivot.rotation.y = lp_r64a._visual_yaw
			if lp_r64a._human_node != null:
				_skin_applier.swap_weapon_model_tier(lp_r64a._human_node, "mage", 3)
				_play_clip(lp_r64a._human_node, ["Jump_Idle", "HumanArmature|Jump", "Idle"], 0.12)
				lp_r64a.call("_apply_upper_body_procedural_pose", 0.016)

			# Subtle turquoise-gold wind motes trailing through Ring 0 without obscuring the gliding hero!
			gw_r64a.call("_vfx_spawn_petal_motes", sr0_nd.global_position, Color(0.42, 0.96, 1.0), 14, 2.8, 3.0, 1.05)

			var cam64a := Camera3D.new()
			cam64a.name = "ShowcaseR64SkyRingCam"
			cam64a.fov = 58.0
			gw_r64a.add_child(cam64a)
			var cam64a_pos: Vector3 = sr0_nd.global_transform * Vector3(1.15, 0.95, 5.20)
			var cam64a_tgt: Vector3 = sr0_nd.global_transform * Vector3(-0.35, -0.65, -10.00)
			cam64a.look_at_from_position(cam64a_pos, cam64a_tgt, Vector3.UP)
			cam64a.make_current()

			if gw_r64a.hud != null:
				if "_feed_vbox" in gw_r64a.hud and is_instance_valid(gw_r64a.hud._feed_vbox):
					for fch64a in gw_r64a.hud._feed_vbox.get_children():
						fch64a.queue_free()
				if "_combat_popups" in gw_r64a.hud:
					gw_r64a.hud._combat_popups.clear()
				if gw_r64a.hud._first_match_guide_panel != null:
					gw_r64a.hud._first_match_guide_panel.visible = false
				gw_r64a.hud.set_interaction_prompt("")
				gw_r64a.hud.refresh_player_stats(lp_r64a)
				gw_r64a.hud.refresh_world_status()
				gw_r64a.hud._refresh_abilities_and_banners()

			for _f in range(12):
				await process_frame
			if gw_r64a.hud != null and "_zone_banner" in gw_r64a.hud and is_instance_valid(gw_r64a.hud._zone_banner):
				gw_r64a.hud._zone_banner.visible = false
			if gw_r64a.hud != null and "_minimap" in gw_r64a.hud and is_instance_valid(gw_r64a.hud._minimap):
				gw_r64a.hud._minimap.queue_redraw()
			await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img_r64_01 := root.get_texture().get_image()
			img_r64_01.save_png(r64_dir.path_join("r64_01_sky_glider_ring_course_live.png"))
			img_r64_01.save_png(MODELS_DIR.path_join("r64_01_sky_glider_ring_course_live.png"))
			print("[SHOWCASE] Saved ", r64_dir.path_join("r64_01_sky_glider_ring_course_live.png"), " size=", img_r64_01.get_size())

	gw_r64a.queue_free()
	await process_frame

	# 2. r64_02_enchanted_wishing_well_live.png (1920x1080): Live 1080p sunlit Crown Garden showing
	#    the Enchanted Totoro Mossy Stone Wishing Well (turquoise water, coins, perched Kodama, sparkling wish burst!)
	#    with Hero (PazuSkyNavigator), [E] Wishing Well prompt, and live Minimap well & ring markers!
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 77777
	_cfg.selected_gender = "male"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "pazu_sky_navigator"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_r64b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r64b)
	for _f in range(8):
		await process_frame

	var lp_r64b: Node3D = gw_r64b.local_player as Node3D
	if gw_r64b.storm_zone != null:
		gw_r64b.storm_zone.visible = false
	if gw_r64b.world_builder != null:
		var cld_r64b: Node3D = gw_r64b.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r64b):
			cld_r64b.visible = false
		for lbl_c64b in gw_r64b.find_children("*", "Label3D", true, false):
			if lbl_c64b is Label3D and "HOT ZONE" in (lbl_c64b as Label3D).text:
				(lbl_c64b as Label3D).visible = false

	if is_instance_valid(lp_r64b) and gw_r64b.world_builder != null and gw_r64b.world_builder.wishing_wells.size() >= 1:
		for cid_64b in gw_r64b.combatants.keys():
			var cb64b: Node3D = gw_r64b.combatants[cid_64b] as Node3D
			if is_instance_valid(cb64b) and cb64b != lp_r64b:
				cb64b.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb64b.set_physics_process(false)

		var ww0_d: Dictionary = gw_r64b.world_builder.wishing_wells[0]
		var ww0_nd: Node3D = ww0_d.get("node") as Node3D
		var ww0_pos: Vector3 = ww0_d.get("pos", Vector3(-17.5, 6.5, 18.0)) as Vector3
		if is_instance_valid(ww0_nd):
			var ww0_lbl: Label3D = ww0_nd.find_child("WishingWellLabel", true, false) as Label3D
			if is_instance_valid(ww0_lbl):
				ww0_lbl.visible = false

			var h_pos64b: Vector3 = ww0_nd.global_transform * Vector3(2.15, 0.0, -1.65)
			h_pos64b.y = float(_terrain_math.get_height(h_pos64b.x, h_pos64b.z)) + 0.04
			lp_r64b.global_position = h_pos64b
			lp_r64b.velocity = Vector3.ZERO
			lp_r64b.life_state = 0
			lp_r64b.is_gliding = false
			lp_r64b.is_ziplining = false
			lp_r64b.sky_ambush_timer = 0.0
			lp_r64b.sky_ring_combo = 0
			lp_r64b.weapon_rarity = 3
			lp_r64b.shards = 210
			lp_r64b.overcharge = 45.0
			lp_r64b.hp = lp_r64b.max_hp
			lp_r64b.armor = lp_r64b.max_armor
			lp_r64b.sync_inventory_now()
			lp_r64b.set_physics_process(false)
			if lp_r64b._human_node != null:
				_skin_applier.swap_weapon_model_tier(lp_r64b._human_node, "warrior", 3)
				_play_clip(lp_r64b._human_node, ["Emote_Cheer", "Emote_Wave", "Idle"], 0.24)

			# Trigger real sparkling turquoise-gold wish fountain burst around the wishing well!
			gw_r64b.call("spawn_aoe_ring", ww0_pos + Vector3(0.0, 0.28, 0.0), Color(0.32, 0.96, 0.92), 4.0)
			gw_r64b.call("spawn_aoe_ring", ww0_pos + Vector3(0.0, 1.05, 0.0), Color(1.0, 0.86, 0.36), 3.0)
			gw_r64b.call("_spawn_wishing_well_sparkles", ww0_pos + Vector3(0.0, 1.15, 0.0))
			gw_r64b.call("_vfx_spawn_petal_motes", ww0_pos + Vector3(0.0, 1.25, 0.0), Color(0.42, 0.96, 0.94), 16, 2.2, 2.8, 1.15)

			var cam64b := Camera3D.new()
			cam64b.name = "ShowcaseR64WishingWellCam"
			cam64b.fov = 46.0
			gw_r64b.add_child(cam64b)
			var cam64b_pos: Vector3 = ww0_nd.global_transform * Vector3(-2.65, 2.45, -5.95)
			var cam64b_gnd: float = float(_terrain_math.get_height(cam64b_pos.x, cam64b_pos.z))
			cam64b_pos.y = maxf(cam64b_pos.y, cam64b_gnd + 2.0)
			var cam64b_tgt: Vector3 = ww0_nd.global_transform * Vector3(0.45, 1.48, 0.0)
			cam64b.look_at_from_position(cam64b_pos, cam64b_tgt, Vector3.UP)
			cam64b.make_current()

			var f_dir64b: Vector3 = cam64b_pos - h_pos64b
			f_dir64b.y = 0.0
			lp_r64b._visual_yaw = atan2(f_dir64b.x, f_dir64b.z) - 0.14
			if lp_r64b._visual_pivot != null:
				lp_r64b._visual_pivot.rotation.y = lp_r64b._visual_yaw

			if gw_r64b.hud != null:
				if "_feed_vbox" in gw_r64b.hud and is_instance_valid(gw_r64b.hud._feed_vbox):
					for fch64b in gw_r64b.hud._feed_vbox.get_children():
						fch64b.queue_free()
				if "_combat_popups" in gw_r64b.hud:
					gw_r64b.hud._combat_popups.clear()
				if gw_r64b.hud._first_match_guide_panel != null:
					gw_r64b.hud._first_match_guide_panel.visible = false
				gw_r64b.hud.set_interaction_prompt("⛲ [E] อธิษฐานบ่อน้ำศักดิ์สิทธิ์ (45 Shards • พรโอมิคุจิ 4 ระดับ)")
				gw_r64b.hud.refresh_player_stats(lp_r64b)
				gw_r64b.hud.refresh_world_status()
				gw_r64b.hud._refresh_abilities_and_banners()

			for _f in range(12):
				await process_frame
			if gw_r64b.hud != null:
				if "_zone_banner" in gw_r64b.hud and is_instance_valid(gw_r64b.hud._zone_banner):
					gw_r64b.hud._zone_banner.visible = false
				if "_minimap" in gw_r64b.hud and is_instance_valid(gw_r64b.hud._minimap):
					gw_r64b.hud._minimap.queue_redraw()
			await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img_r64_02 := root.get_texture().get_image()
			img_r64_02.save_png(r64_dir.path_join("r64_02_enchanted_wishing_well_live.png"))
			img_r64_02.save_png(MODELS_DIR.path_join("r64_02_enchanted_wishing_well_live.png"))
			print("[SHOWCASE] Saved ", r64_dir.path_join("r64_02_enchanted_wishing_well_live.png"), " size=", img_r64_02.get_size())

	gw_r64b.queue_free()
	await process_frame

	# 3. r64_03_sky_witch_cloud_lamb_30f_lineup.png (1920x1080): Live Forward+ Vulkan lineup of Theme Set #21
	#    (starlight_sky_witch_garden, 338 Free Cosmetics / 30th Female & 20th Hair Milestones):
	#    KikiSkyStarWitch + celestial_halfup_ribbon + starlight_witch_hat (front + rear!), PazuSkyNavigator,
	#    Blue Chicken in cloud_sheep (front + rear showing 0% comb poke-through!), and Dwarf Pony in
	#    sky_witch_comet_steed + cloud_puff_curls (0% ear/eye clipping)!
	var st64 := _create_studio_stage(Vector2i(1920, 1080))
	var vp64: SubViewport = st64["vp"]
	var cam64: Camera3D = st64["cam"]
	var stage64: Node3D = st64["stage"]
	cam64.fov = 24.5
	cam64.look_at_from_position(Vector3(0.0, 1.48, 12.20), Vector3(0.0, 0.88, 0.25), Vector3.UP)

	var kiki_f64: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kiki_sky_star_witch", "royal_azure", false, "none", "starlight_witch_hat", "celestial_halfup_ribbon", "midnight_ink")
	if kiki_f64["node"] != null:
		var kf_n := kiki_f64["node"] as Node3D
		kf_n.position = Vector3(-4.02, 0.0, 0.28)
		kf_n.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage64.add_child(kf_n)
		_play_clip(kf_n, ["Emote_Wave", "Idle"], 0.22)

	var kiki_r64: Dictionary = _skin_applier.build_dressed_hero("female", "mage", "kiki_sky_star_witch", "royal_azure", false, "none", "starlight_witch_hat", "celestial_halfup_ribbon", "midnight_ink")
	if kiki_r64["node"] != null:
		var kr_n := kiki_r64["node"] as Node3D
		kr_n.position = Vector3(-2.40, 0.0, 0.30)
		kr_n.rotation_degrees = Vector3(0.0, 152.0, 0.0)
		stage64.add_child(kr_n)
		_play_clip(kr_n, ["Idle"], 0.16)

	var pazu_f64: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", "pazu_sky_navigator", "royal_azure", false, "none", "none", "outfit_default", "outfit_default")
	if pazu_f64["node"] != null:
		var pf_n := pazu_f64["node"] as Node3D
		pf_n.position = Vector3(-0.82, 0.0, 0.32)
		pf_n.rotation_degrees = Vector3(0.0, 10.0, 0.0)
		stage64.add_child(pf_n)
		_play_clip(pf_n, ["Emote_Cheer", "Idle"], 0.18)

	var ch_ps64 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps64 != null:
		var ch_shp_f := ch_ps64.instantiate() as Node3D
		ch_shp_f.position = Vector3(0.56, 0.0, 1.32)
		ch_shp_f.rotation_degrees = Vector3(0.0, 20.0, 0.0)
		_skin_applier.apply_chicken_style(ch_shp_f, "starlight_cloud_pastel", "crown", "cloud_sheep")
		stage64.add_child(ch_shp_f)
		_play_clip(ch_shp_f, ["Idle"], 0.14)

		var ch_shp_r := ch_ps64.instantiate() as Node3D
		ch_shp_r.position = Vector3(1.82, 0.0, 1.28)
		ch_shp_r.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		_skin_applier.apply_chicken_style(ch_shp_r, "starlight_cloud_pastel", "crown", "cloud_sheep")
		stage64.add_child(ch_shp_r)
		_play_clip(ch_shp_r, ["Idle"], 0.28)

	var m_sky64 := _place_glb_in_stage("res://assets/models/mounts/Horse_White.glb", stage64, Vector3(3.88, 0.0, 0.05), Vector3(0.0, -34.0, 0.0), 0.48)
	if m_sky64 != null:
		_skin_applier.equip_warhorse_armor(m_sky64, "royal_azure", "sky_witch_comet_steed", "cloud_puff_curls")
		_play_clip(m_sky64, ["AnimalArmature|Idle"], 0.14)

	for _i in range(8):
		await process_frame
	var img_r64_03 := vp64.get_texture().get_image()
	img_r64_03.save_png(r64_dir.path_join("r64_03_sky_witch_cloud_lamb_30f_lineup.png"))
	img_r64_03.save_png(MODELS_DIR.path_join("r64_03_sky_witch_cloud_lamb_30f_lineup.png"))
	print("[SHOWCASE] Saved ", r64_dir.path_join("r64_03_sky_witch_cloud_lamb_30f_lineup.png"), " size=", img_r64_03.get_size())
	_clear_stage(stage64)
	vp64.queue_free()
	await process_frame


func _capture_r65_showcase_1080() -> void:
	var r65_dir: String = OUT_DIR.path_join("r65")
	DirAccess.make_dir_recursive_absolute(r65_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r65_01_combat_armor_shatter_hud.png (1920x1080): Live 1080p combat scene showcasing
	#    Armor-Break Shatter VFX + Cyan-Gold Fractured-Diamond Crosshair Burst + live TargetPreviewPanel
	#    (cracked armor flash & -DMG) + Left-Shoulder Camera View (_cam_shoulder_side = -1.0) with ZERO HUD overlap!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_r65a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r65a)
	for _f in range(8):
		await process_frame

	var lp_r65a: Node3D = gw_r65a.local_player as Node3D
	var eb_r65a: Node3D = gw_r65a.combatants.get(101) as Node3D
	if gw_r65a.storm_zone != null:
		gw_r65a.storm_zone.visible = false
	if gw_r65a.world_builder != null:
		var cld_r65a: Node3D = gw_r65a.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r65a):
			cld_r65a.visible = false
		for lbl_c65a in gw_r65a.find_children("*", "Label3D", true, false):
			if lbl_c65a is Label3D and "HOT ZONE" in (lbl_c65a as Label3D).text:
				(lbl_c65a as Label3D).visible = false

	if is_instance_valid(lp_r65a) and is_instance_valid(eb_r65a):
		gw_r65a.set_physics_process(false)
		for cid_65a in gw_r65a.combatants.keys():
			var cb65a: Node3D = gw_r65a.combatants[cid_65a] as Node3D
			if is_instance_valid(cb65a) and cb65a != lp_r65a and cb65a != eb_r65a:
				cb65a.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb65a.set_physics_process(false)

		# Position hero on sunlit road/meadow south of Crown Forge looking North toward enemy target
		var h_pos65a := Vector3(-11.5, float(_terrain_math.get_height(-11.5, 28.0)) + 0.04, 28.0)
		var t_pos65a := Vector3(-11.5, float(_terrain_math.get_height(-11.5, 18.5)) + 0.04, 18.5)
		lp_r65a.global_position = h_pos65a
		lp_r65a.velocity = Vector3.ZERO
		lp_r65a.life_state = 0
		lp_r65a.is_gliding = false
		lp_r65a.is_ziplining = false
		lp_r65a.weapon_rarity = 3
		lp_r65a.starforged_weapon = true
		lp_r65a.shards = 210
		lp_r65a.overcharge = 65.0
		lp_r65a.hp = 1280.0
		lp_r65a.armor = 720.0
		lp_r65a.sync_inventory_now()
		lp_r65a.set_physics_process(false)
		lp_r65a.set_process(false)

		# Configure Left-Shoulder Camera View (_cam_shoulder_side = -1.0) aimed squarely at enemy chest
		lp_r65a.reset_camera_to_self()
		lp_r65a._cam_shoulder_side = -1.0
		lp_r65a._cam_cur_shoulder_x = -0.58
		lp_r65a._cam_yaw = 0.0
		lp_r65a._aim_yaw = 0.0
		var aim_dy65a: float = (t_pos65a.y + 1.15) - (h_pos65a.y + 1.80)
		var aim_dz65a: float = absf(h_pos65a.z - t_pos65a.z) + 3.85
		lp_r65a._cam_pitch = atan2(aim_dy65a, aim_dz65a)
		lp_r65a._aim_pitch = lp_r65a._cam_pitch
		lp_r65a._combat_aim_timer = 1.0
		lp_r65a._visual_yaw = PI
		if lp_r65a._visual_pivot != null:
			lp_r65a._visual_pivot.rotation.y = PI
		if lp_r65a._human_node != null:
			_skin_applier.swap_weapon_model_tier(lp_r65a._human_node, "hunter", 3)
			_play_clip(lp_r65a._human_node, ["Idle_Bow", "Idle"], 0.16)
			lp_r65a.call("_apply_upper_body_procedural_pose", 0.016)
		if lp_r65a._cam_pivot != null and lp_r65a._spring_arm != null and lp_r65a._camera != null:
			lp_r65a._cam_pivot.position = Vector3(0.0, 1.55, 0.0)
			lp_r65a._cam_pivot.rotation = Vector3(lp_r65a._cam_pitch, lp_r65a._cam_yaw, 0.0)
			lp_r65a._spring_arm.position = Vector3(-0.58, 0.25, 0.0)
			lp_r65a._spring_arm.spring_length = 3.85
			lp_r65a._camera.position = Vector3(0.0, 0.0, 3.85)
			lp_r65a._camera.fov = 72.0
			lp_r65a._camera.make_current()

		await process_frame
		# Align enemy laterally with camera center axis so crosshair sits squarely on enemy chest!
		if lp_r65a._camera != null:
			var cam_fwd65a: Vector3 = -lp_r65a._camera.global_transform.basis.z
			var hit_line_t65a: float = (t_pos65a.z - lp_r65a._camera.global_position.z) / (cam_fwd65a.z if absf(cam_fwd65a.z) > 0.001 else -1.0)
			var center_pt65a: Vector3 = lp_r65a._camera.global_position + cam_fwd65a * hit_line_t65a
			t_pos65a.x = center_pt65a.x
			t_pos65a.y = float(_terrain_math.get_height(t_pos65a.x, t_pos65a.z)) + 0.04

		eb_r65a.set_physics_process(false)
		eb_r65a.set_process(false)
		eb_r65a.team_id = 101
		eb_r65a.life_state = 0
		eb_r65a.class_id = "warrior"
		eb_r65a.display_name = "Baron Crimson"
		eb_r65a.global_position = t_pos65a
		eb_r65a.hp = 1220.0
		eb_r65a.max_hp = 1500.0
		eb_r65a.armor = 180.0
		eb_r65a.max_armor = 1500.0
		eb_r65a.shield_ward_timer = 0.0
		eb_r65a.frost_aegis_timer = 0.0
		eb_r65a.shield_bash_timer = 0.0
		eb_r65a._visual_yaw = 0.0
		if eb_r65a._visual_pivot != null:
			eb_r65a._visual_pivot.rotation.y = 0.0
		if eb_r65a._human_node != null:
			_play_clip(eb_r65a._human_node, ["Idle"], 0.14)

		if gw_r65a.hud != null:
			if "_feed_vbox" in gw_r65a.hud and is_instance_valid(gw_r65a.hud._feed_vbox):
				for fch65a in gw_r65a.hud._feed_vbox.get_children():
					fch65a.queue_free()
			if "_combat_popups" in gw_r65a.hud:
				gw_r65a.hud._combat_popups.clear()
			if gw_r65a.hud._first_match_guide_panel != null:
				gw_r65a.hud._first_match_guide_panel.visible = false
			gw_r65a.hud.set_interaction_prompt("")
			gw_r65a.hud.refresh_player_stats(lp_r65a)
			gw_r65a.hud.refresh_world_status()
			gw_r65a.hud._refresh_abilities_and_banners()

		# Trigger real Armor-Break Shatter VFX + HUD Confirm + TargetPreviewPanel!
		eb_r65a.apply_damage_authority(220.0, lp_r65a.entity_id, eb_r65a.global_position + Vector3(0.0, 1.15, 0.0), Vector3.ZERO, false, true)
		gw_r65a.hud.flash_hitmarker(false, true)
		for _f in range(5):
			await process_frame
		# Lock HUD timers cleanly at vivid peak for crystal-clear screenshot inspection
		if gw_r65a.hud != null:
			if "_zone_banner" in gw_r65a.hud and is_instance_valid(gw_r65a.hud._zone_banner):
				gw_r65a.hud._zone_banner.visible = false
			gw_r65a.hud._armor_break_burst_timer = 0.30
			gw_r65a.hud._target_preview_timer = 2.45
			gw_r65a.hud._target_preview_break_flash = 0.45
			gw_r65a.hud._sync_target_preview_bars()
			gw_r65a.hud._layout_target_preview_panel()
			if gw_r65a.hud._crosshair != null:
				gw_r65a.hud._crosshair.queue_redraw()
			if "_minimap" in gw_r65a.hud and is_instance_valid(gw_r65a.hud._minimap):
				gw_r65a.hud._minimap.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r65_01 := root.get_texture().get_image()
		img_r65_01.save_png(r65_dir.path_join("r65_01_combat_armor_shatter_hud.png"))
		img_r65_01.save_png(MODELS_DIR.path_join("r65_01_combat_armor_shatter_hud.png"))
		print("[SHOWCASE] Saved ", r65_dir.path_join("r65_01_combat_armor_shatter_hud.png"), " size=", img_r65_01.get_size())

	gw_r65a.queue_free()
	await process_frame

	# 2. r65_02_painterly_water_terrain_clouds.png (1920x1080): Live 1080p golden-hour coastal & river vista
	#    showcasing Ghibli Painterly Water (stylized_water.gdshader), Gouache Terrain (stylized_terrain.gdshader),
	#    and Silver-Lined Cumulus Clouds (ghibli_sky_cloud.gdshader) with zero moiré or washed highlights!
	_cfg.time_of_day = "sunset"
	_cfg.world_seed = 77777
	_cfg.match_pace = "standard"
	_net.start_solo(4)

	var gw_r65b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r65b)
	for _f in range(8):
		await process_frame

	if gw_r65b.storm_zone != null:
		gw_r65b.storm_zone.visible = false
	for cid_65b in gw_r65b.combatants.keys():
		var cb65b: Node3D = gw_r65b.combatants[cid_65b] as Node3D
		if is_instance_valid(cb65b):
			cb65b.visible = false
			cb65b.set_physics_process(false)
			cb65b.set_process(false)
	for lbl_c65b in gw_r65b.find_children("*", "Label3D", true, false):
		if lbl_c65b is Label3D:
			(lbl_c65b as Label3D).visible = false
	if gw_r65b.hud != null:
		gw_r65b.hud.visible = false

	# Keep DriftingSkyClouds visible and frame a dramatic sunlit cloud bank right above the SE Estuary horizon!
	if gw_r65b.world_builder != null:
		var cld_r65b: Node3D = gw_r65b.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r65b):
			cld_r65b.visible = true
			if cld_r65b.get_child_count() >= 3:
				(cld_r65b.get_child(0) as Node3D).position = Vector3(135.0, 62.0, 560.0)
				(cld_r65b.get_child(1) as Node3D).position = Vector3(265.0, 74.0, 540.0)
				(cld_r65b.get_child(2) as Node3D).position = Vector3(40.0, 68.0, 585.0)

	var cam65b := Camera3D.new()
	cam65b.name = "ShowcaseR65CoastalVistaCam"
	cam65b.fov = 58.0
	cam65b.far = 1400.0
	gw_r65b.add_child(cam65b)
	var cam65b_pos := Vector3(158.0, maxf(float(_terrain_math.get_height(158.0, 292.0)) + 16.5, 22.0), 292.0)
	var cam65b_tgt := Vector3(114.0, 14.5, 485.0)
	cam65b.look_at_from_position(cam65b_pos, cam65b_tgt, Vector3.UP)
	cam65b.make_current()

	for _f in range(10):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img_r65_02 := root.get_texture().get_image()
	img_r65_02.save_png(r65_dir.path_join("r65_02_painterly_water_terrain_clouds.png"))
	img_r65_02.save_png(MODELS_DIR.path_join("r65_02_painterly_water_terrain_clouds.png"))
	print("[SHOWCASE] Saved ", r65_dir.path_join("r65_02_painterly_water_terrain_clouds.png"), " size=", img_r65_02.get_size())

	gw_r65b.queue_free()
	await process_frame

	# 3. r65_03_speedlines_fov_and_controls.png (1920x1080): Live 1080p high-speed aerial Sky-Glider flight
	#    showcasing Kinetic Ghibli Speed-Lines Vignette (_speed_lines_alpha) + Widened Dynamic FOV (80 deg)
	#    + [H] Keybind Cheat-Sheet showing [Y / ~] สลับมุมไหล่กล้อง (zero HUD overlap!).
	_cfg.time_of_day = "sunset"
	_cfg.world_seed = 77777
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	_net.start_solo(4)

	var gw_r65c: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r65c)
	for _f in range(8):
		await process_frame

	var lp_r65c: Node3D = gw_r65c.local_player as Node3D
	if gw_r65c.storm_zone != null:
		gw_r65c.storm_zone.visible = false
	for lbl_c65c in gw_r65c.find_children("*", "Label3D", true, false):
		if lbl_c65c is Label3D and "HOT ZONE" in (lbl_c65c as Label3D).text:
			(lbl_c65c as Label3D).visible = false

	if is_instance_valid(lp_r65c):
		gw_r65c.set_physics_process(false)
		for cid_65c in gw_r65c.combatants.keys():
			var cb65c: Node3D = gw_r65c.combatants[cid_65c] as Node3D
			if is_instance_valid(cb65c) and cb65c != lp_r65c:
				cb65c.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb65c.set_physics_process(false)

		# Position hero high in aerial Sky-Glider flight above Crown Valley facing South-East toward golden sky & sea!
		var fly_pos65c := Vector3(-18.0, 36.0, 12.0)
		var fly_dir65c := Vector3(0.45, 0.0, 0.89).normalized()
		var fly_yaw_cam65c: float = atan2(-fly_dir65c.x, -fly_dir65c.z)
		lp_r65c.global_position = fly_pos65c
		lp_r65c.velocity = fly_dir65c * 24.5
		lp_r65c.life_state = 0
		lp_r65c.is_ziplining = false
		lp_r65c.is_gliding = true
		lp_r65c.call("_apply_glider_state_local", true)
		lp_r65c._glider_unfurl_t = 1.0
		if lp_r65c._glider_visual_node != null and is_instance_valid(lp_r65c._glider_visual_node):
			lp_r65c._glider_visual_node.visible = true
			lp_r65c._glider_visual_node.scale = Vector3.ONE
		lp_r65c.sky_ring_combo = 2
		lp_r65c.sky_ring_combo_timer = 7.5
		lp_r65c.sky_ambush_timer = 2.1
		lp_r65c.weapon_rarity = 3
		lp_r65c.shards = 240
		lp_r65c.overcharge = 55.0
		lp_r65c.hp = lp_r65c.max_hp
		lp_r65c.armor = lp_r65c.max_armor
		lp_r65c.sync_inventory_now()
		lp_r65c.set_physics_process(false)
		lp_r65c.set_process(false)

		lp_r65c._visual_yaw = atan2(fly_dir65c.x, fly_dir65c.z)
		if lp_r65c._visual_pivot != null:
			lp_r65c._visual_pivot.rotation.y = lp_r65c._visual_yaw
		if lp_r65c._human_node != null:
			_skin_applier.swap_weapon_model_tier(lp_r65c._human_node, "mage", 3)
			_play_clip(lp_r65c._human_node, ["Jump_Idle", "HumanArmature|Jump", "Idle"], 0.12)
			lp_r65c.call("_apply_upper_body_procedural_pose", 0.016)

		lp_r65c._cam_shoulder_side = 1.0
		lp_r65c._cam_cur_shoulder_x = 0.58
		lp_r65c._cam_yaw = fly_yaw_cam65c
		lp_r65c._cam_pitch = -0.14
		if lp_r65c._cam_pivot != null and lp_r65c._spring_arm != null and lp_r65c._camera != null:
			lp_r65c._cam_pivot.position = Vector3(0.0, 1.55, 0.0)
			lp_r65c._cam_pivot.rotation = Vector3(lp_r65c._cam_pitch, lp_r65c._cam_yaw, 0.0)
			lp_r65c._spring_arm.position = Vector3(0.58, 0.25, 0.0)
			lp_r65c._spring_arm.spring_length = 5.2
			lp_r65c._camera.position = Vector3(0.0, 0.0, 5.2)
			lp_r65c._camera.fov = 80.0
			lp_r65c._camera.make_current()

		if gw_r65c.hud != null:
			if "_feed_vbox" in gw_r65c.hud and is_instance_valid(gw_r65c.hud._feed_vbox):
				for fch65c in gw_r65c.hud._feed_vbox.get_children():
					fch65c.queue_free()
			if "_combat_popups" in gw_r65c.hud:
				gw_r65c.hud._combat_popups.clear()
			if gw_r65c.hud._first_match_guide_panel != null:
				gw_r65c.hud._first_match_guide_panel.visible = false
			gw_r65c.hud.set_interaction_prompt("")
			gw_r65c.hud.refresh_player_stats(lp_r65c)
			gw_r65c.hud.refresh_world_status()
			gw_r65c.hud._refresh_abilities_and_banners()
			if gw_r65c.hud._quick_help_panel != null and not gw_r65c.hud._quick_help_panel.visible:
				gw_r65c.hud.toggle_quick_help()
			for _sl in range(10):
				gw_r65c.hud._process(0.1)

		for _f in range(8):
			await process_frame
		if gw_r65c.hud != null:
			if "_zone_banner" in gw_r65c.hud and is_instance_valid(gw_r65c.hud._zone_banner):
				gw_r65c.hud._zone_banner.visible = false
			gw_r65c.hud._speed_lines_alpha = 1.0
			if gw_r65c.hud._damage_overlay != null:
				gw_r65c.hud._damage_overlay.queue_redraw()
			if "_minimap" in gw_r65c.hud and is_instance_valid(gw_r65c.hud._minimap):
				gw_r65c.hud._minimap.queue_redraw()
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r65_03 := root.get_texture().get_image()
		img_r65_03.save_png(r65_dir.path_join("r65_03_speedlines_fov_and_controls.png"))
		img_r65_03.save_png(MODELS_DIR.path_join("r65_03_speedlines_fov_and_controls.png"))
		print("[SHOWCASE] Saved ", r65_dir.path_join("r65_03_speedlines_fov_and_controls.png"), " size=", img_r65_03.get_size())

	gw_r65c.queue_free()
	await process_frame


func _capture_r66_showcase_1080() -> void:
	var r66_dir: String = OUT_DIR.path_join("r66")
	DirAccess.make_dir_recursive_absolute(r66_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r66_01_elemental_reaction_dodge_hud.png (1920x1080): Live combat showing Glacial Shatter
	#    Elemental Reaction VFX + Perfect Dodge Wind-Step VFX + TargetPreviewPanel with TargetPrimeBadge (❄️ Frost)
	#    + Elemental Reaction Popup & Crosshair Ring (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	_net.start_solo(4)

	var gw_r66a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r66a)
	for _f in range(8):
		await process_frame

	var lp_r66a: Node3D = gw_r66a.get("local_player") as Node3D
	var combatants_r66a: Dictionary = gw_r66a.get("combatants") as Dictionary
	var eb_r66a: Node3D = combatants_r66a.get(101) as Node3D
	if gw_r66a.get("storm_zone") != null:
		(gw_r66a.get("storm_zone") as Node3D).visible = false
	var wb_r66a: Node = gw_r66a.get("world_builder") as Node
	if wb_r66a != null:
		var cld_r66a: Node3D = wb_r66a.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r66a):
			cld_r66a.visible = false
	for lbl_c66a in gw_r66a.find_children("*", "Label3D", true, false):
		if lbl_c66a is Label3D and "HOT ZONE" in (lbl_c66a as Label3D).text:
			(lbl_c66a as Label3D).visible = false

	if is_instance_valid(lp_r66a) and is_instance_valid(eb_r66a):
		gw_r66a.set_physics_process(false)
		for cid_66a in combatants_r66a.keys():
			var cb66a: Node3D = combatants_r66a[cid_66a] as Node3D
			if is_instance_valid(cb66a) and cb66a != lp_r66a and cb66a != eb_r66a:
				cb66a.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb66a.set_physics_process(false)

		var h_pos66a := Vector3(-11.5, float(_terrain_math.get_height(-11.5, 28.0)) + 0.04, 28.0)
		var t_pos66a := Vector3(-11.5, float(_terrain_math.get_height(-11.5, 19.2)) + 0.04, 19.2)
		lp_r66a.global_position = h_pos66a
		lp_r66a.set("velocity", Vector3.ZERO)
		lp_r66a.set("life_state", 0)
		lp_r66a.set("is_gliding", false)
		lp_r66a.set("is_ziplining", false)
		lp_r66a.set("weapon_rarity", 3)
		lp_r66a.set("starforged_weapon", true)
		lp_r66a.set("shards", 240)
		lp_r66a.set("overcharge", 72.0)
		lp_r66a.set("hp", 1320.0)
		lp_r66a.set("armor", 880.0)
		lp_r66a.set("_perfect_dodge_cd", 0.0)
		lp_r66a.call("sync_inventory_now")
		lp_r66a.set_physics_process(false)
		lp_r66a.set_process(false)

		lp_r66a.call("reset_camera_to_self")
		lp_r66a.set("_cam_shoulder_side", 1.0)
		lp_r66a.set("_cam_cur_shoulder_x", 0.58)
		lp_r66a.set("_cam_yaw", 0.0)
		lp_r66a.set("_aim_yaw", 0.0)
		var aim_dy66a: float = (t_pos66a.y + 1.10) - (h_pos66a.y + 1.80)
		var aim_dz66a: float = absf(h_pos66a.z - t_pos66a.z) + 3.85
		var pitch66a: float = atan2(aim_dy66a, aim_dz66a)
		lp_r66a.set("_cam_pitch", pitch66a)
		lp_r66a.set("_aim_pitch", pitch66a)
		lp_r66a.set("_combat_aim_timer", 1.0)
		lp_r66a.set("_visual_yaw", PI)
		var vp66a: Node3D = lp_r66a.get("_visual_pivot") as Node3D
		if vp66a != null:
			vp66a.rotation.y = PI
		var hn66a: Node3D = lp_r66a.get("_human_node") as Node3D
		if hn66a != null:
			_skin_applier.swap_weapon_model_tier(hn66a, "mage", 3)
			_play_clip(hn66a, ["Idle", "HumanArmature|Idle"], 0.14)
			lp_r66a.call("_apply_upper_body_procedural_pose", 0.016)
		var cpiv66a: Node3D = lp_r66a.get("_cam_pivot") as Node3D
		var sarm66a: Node3D = lp_r66a.get("_spring_arm") as Node3D
		var cam66a: Camera3D = lp_r66a.get("_camera") as Camera3D
		if cpiv66a != null and sarm66a != null and cam66a != null:
			cpiv66a.position = Vector3(0.0, 1.55, 0.0)
			cpiv66a.rotation = Vector3(pitch66a, 0.0, 0.0)
			sarm66a.position = Vector3(0.58, 0.25, 0.0)
			sarm66a.set("spring_length", 3.85)
			cam66a.position = Vector3(0.0, 0.0, 3.85)
			cam66a.fov = 72.0
			cam66a.make_current()

		await process_frame
		if cam66a != null:
			var cam_fwd66a: Vector3 = -cam66a.global_transform.basis.z
			var hit_line_t66a: float = (t_pos66a.z - cam66a.global_position.z) / (cam_fwd66a.z if absf(cam_fwd66a.z) > 0.001 else -1.0)
			var center_pt66a: Vector3 = cam66a.global_position + cam_fwd66a * hit_line_t66a
			t_pos66a.x = center_pt66a.x
			t_pos66a.y = float(_terrain_math.get_height(t_pos66a.x, t_pos66a.z)) + 0.04

		eb_r66a.set_physics_process(false)
		eb_r66a.set_process(false)
		eb_r66a.set("team_id", 101)
		eb_r66a.set("life_state", 0)
		eb_r66a.set("class_id", "warrior")
		eb_r66a.set("display_name", "Baron Crimson")
		eb_r66a.global_position = t_pos66a
		eb_r66a.set("hp", 1180.0)
		eb_r66a.set("max_hp", 1500.0)
		eb_r66a.set("armor", 420.0)
		eb_r66a.set("max_armor", 1500.0)
		eb_r66a.set("primed_element", "")
		eb_r66a.set("primed_element_timer", 0.0)
		eb_r66a.set("_elemental_reaction_cd", 0.0)
		eb_r66a.set("shield_ward_timer", 0.0)
		eb_r66a.set("frost_aegis_timer", 0.0)
		eb_r66a.set("shield_bash_timer", 0.0)
		eb_r66a.set("_visual_yaw", 0.0)
		var evp66a: Node3D = eb_r66a.get("_visual_pivot") as Node3D
		if evp66a != null:
			evp66a.rotation.y = 0.0
		var ehn66a: Node3D = eb_r66a.get("_human_node") as Node3D
		if ehn66a != null:
			_play_clip(ehn66a, ["Idle"], 0.14)

		var hud66a: Control = gw_r66a.get("hud") as Control
		if hud66a != null:
			var fvbox66a: Node = hud66a.get("_feed_vbox") as Node
			if is_instance_valid(fvbox66a):
				for fch66a in fvbox66a.get_children():
					fch66a.queue_free()
			if hud66a.get("_combat_popups") is Array:
				(hud66a.get("_combat_popups") as Array).clear()
			var fmg66a: Control = hud66a.get("_first_match_guide_panel") as Control
			if fmg66a != null:
				fmg66a.visible = false
			hud66a.call("set_interaction_prompt", "")
			hud66a.call("refresh_player_stats", lp_r66a)
			hud66a.call("refresh_world_status")
			hud66a.call("_refresh_abilities_and_banners")

		var lp_eid66a: int = int(lp_r66a.get("entity_id"))
		eb_r66a.call("apply_elemental_prime", "frost", lp_eid66a, 4.5)
		eb_r66a.call("apply_elemental_prime", "starlight", lp_eid66a, 4.5)
		eb_r66a.call("apply_elemental_prime", "frost", lp_eid66a, 4.5)
		lp_r66a.call("try_check_perfect_dodge", "forced_test")
		if hud66a != null:
			hud66a.call("show_target_health_preview", eb_r66a, 175.0, false)
			hud66a.call("flash_hitmarker", false, true)
		for _f in range(4):
			await process_frame
		if hud66a != null:
			var zb66a: Control = hud66a.get("_zone_banner") as Control
			if is_instance_valid(zb66a):
				zb66a.visible = false
			hud66a.set("_elemental_ring_timer", 0.36)
			hud66a.set("_wind_step_flash_timer", 0.30)
			hud66a.set("_target_preview_timer", 2.45)
			hud66a.call("_sync_target_preview_bars")
			hud66a.call("_layout_target_preview_panel")
			var ch66a: Control = hud66a.get("_crosshair") as Control
			if ch66a != null:
				ch66a.queue_redraw()
			var do66a: Control = hud66a.get("_damage_overlay") as Control
			if do66a != null:
				do66a.queue_redraw()
			var mm66a: Control = hud66a.get("_minimap") as Control
			if is_instance_valid(mm66a):
				mm66a.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r66_01 := root.get_texture().get_image()
		img_r66_01.save_png(r66_dir.path_join("r66_01_elemental_reaction_dodge_hud.png"))
		img_r66_01.save_png(MODELS_DIR.path_join("r66_01_elemental_reaction_dodge_hud.png"))
		print("[SHOWCASE] Saved ", r66_dir.path_join("r66_01_elemental_reaction_dodge_hud.png"), " size=", img_r66_01.get_size())

	gw_r66a.queue_free()
	await process_frame

	# 2. r66_02_tactical_ping_wheel_perf.png (1920x1080): Live 4-Way Ghibli Radial Tactical Ping Wheel
	#    + Color-Coded 3D Ping Beacons (Crimson Danger + Honey-Gold Forge) + Minimap Tactical Pins + PerfHudPanel!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "nausicaa_glider"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_r66b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r66b)
	for _f in range(8):
		await process_frame

	var lp_r66b: Node3D = gw_r66b.get("local_player") as Node3D
	var combatants_r66b: Dictionary = gw_r66b.get("combatants") as Dictionary
	if gw_r66b.get("storm_zone") != null:
		(gw_r66b.get("storm_zone") as Node3D).visible = false
	for lbl_c66b in gw_r66b.find_children("*", "Label3D", true, false):
		if lbl_c66b is Label3D and "HOT ZONE" in (lbl_c66b as Label3D).text:
			(lbl_c66b as Label3D).visible = false

	if is_instance_valid(lp_r66b):
		gw_r66b.set_physics_process(false)
		for cid_66b in combatants_r66b.keys():
			var cb66b: Node3D = combatants_r66b[cid_66b] as Node3D
			if is_instance_valid(cb66b) and cb66b != lp_r66b:
				cb66b.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb66b.set_physics_process(false)

		var h_pos66b := Vector3(14.0, float(_terrain_math.get_height(14.0, 32.0)) + 0.04, 32.0)
		lp_r66b.global_position = h_pos66b
		lp_r66b.set("velocity", Vector3.ZERO)
		lp_r66b.set("life_state", 0)
		lp_r66b.set("is_gliding", false)
		lp_r66b.set("is_ziplining", false)
		lp_r66b.set("vault_keys", 1)
		lp_r66b.set("shards", 285)
		lp_r66b.set("weapon_rarity", 2)
		lp_r66b.call("sync_inventory_now")
		lp_r66b.set_physics_process(false)
		lp_r66b.set_process(false)

		lp_r66b.call("reset_camera_to_self")
		lp_r66b.set("_cam_shoulder_side", 1.0)
		lp_r66b.set("_cam_cur_shoulder_x", 0.58)
		lp_r66b.set("_cam_yaw", 0.32)
		lp_r66b.set("_cam_pitch", -0.10)
		lp_r66b.set("_visual_yaw", PI + 0.32)
		var vp66b: Node3D = lp_r66b.get("_visual_pivot") as Node3D
		if vp66b != null:
			vp66b.rotation.y = PI + 0.32
		var hn66b: Node3D = lp_r66b.get("_human_node") as Node3D
		if hn66b != null:
			_play_clip(hn66b, ["Idle_Bow", "Idle"], 0.14)
		var cpiv66b: Node3D = lp_r66b.get("_cam_pivot") as Node3D
		var sarm66b: Node3D = lp_r66b.get("_spring_arm") as Node3D
		var cam66b: Camera3D = lp_r66b.get("_camera") as Camera3D
		if cpiv66b != null and sarm66b != null and cam66b != null:
			cpiv66b.position = Vector3(0.0, 1.65, 0.0)
			cpiv66b.rotation = Vector3(-0.10, 0.32, 0.0)
			sarm66b.position = Vector3(0.58, 0.25, 0.0)
			sarm66b.set("spring_length", 4.1)
			cam66b.position = Vector3(0.0, 0.0, 4.1)
			cam66b.fov = 72.0
			cam66b.make_current()

		var beacon_forge66b := Vector3(-4.5, float(_terrain_math.get_height(-4.5, 4.0)) + 0.2, 4.0)
		var beacon_danger66b := Vector3(13.5, float(_terrain_math.get_height(13.5, 9.0)) + 0.2, 9.0)
		var lp_eid66b: int = int(lp_r66b.get("entity_id"))
		var lp_tid66b: int = int(lp_r66b.get("team_id"))
		gw_r66b.call("request_ping", lp_eid66b, lp_tid66b, beacon_forge66b, "Nausicaa", "forge")
		gw_r66b.call("request_ping", lp_eid66b, lp_tid66b, beacon_danger66b, "Nausicaa", "danger")

		var hud66b: Control = gw_r66b.get("hud") as Control
		if hud66b != null:
			var fmg66b: Control = hud66b.get("_first_match_guide_panel") as Control
			if fmg66b != null:
				fmg66b.visible = false
			var zb66b: Control = hud66b.get("_zone_banner") as Control
			if is_instance_valid(zb66b):
				zb66b.visible = false
			hud66b.call("set_interaction_prompt", "")
			hud66b.call("refresh_player_stats", lp_r66b)
			hud66b.call("refresh_world_status")
			hud66b.call("_refresh_abilities_and_banners")
			if not bool(hud66b.call("is_perf_hud_visible")):
				hud66b.call("toggle_perf_hud")
			for _f in range(10):
				await process_frame
			hud66b.call("_refresh_perf_hud")
			hud66b.call("open_ping_wheel")
			var pw66b: Control = hud66b.find_child("PingWheelView", true, false) as Control
			if pw66b != null:
				pw66b.set_process(false)
				pw66b.set("selected_index", 0)
				pw66b.queue_redraw()
			var mm66b: Control = hud66b.get("_minimap") as Control
			if is_instance_valid(mm66b):
				mm66b.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r66_02 := root.get_texture().get_image()
		img_r66_02.save_png(r66_dir.path_join("r66_02_tactical_ping_wheel_perf.png"))
		img_r66_02.save_png(MODELS_DIR.path_join("r66_02_tactical_ping_wheel_perf.png"))
		print("[SHOWCASE] Saved ", r66_dir.path_join("r66_02_tactical_ping_wheel_perf.png"), " size=", img_r66_02.get_size())

	gw_r66b.queue_free()
	await process_frame

	# 3. r66_03_forge_stat_delta_ui.png (1920x1080): Live ForgeUI Modal showing Before->After Stat Deltas
	#    (⚔️ DMG: X -> Y, ⏱️ CD: X -> Y), ⭐ แนะนำ highlight & Stoke Bellows tip!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_r66c: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r66c)
	for _f in range(8):
		await process_frame

	var lp_r66c: Node3D = gw_r66c.get("local_player") as Node3D
	var wb_r66c: Node = gw_r66c.get("world_builder") as Node
	var forges_r66c: Array = wb_r66c.get("forges") as Array if wb_r66c != null else []
	var fg_r66c: Node3D = forges_r66c[0] as Node3D if not forges_r66c.is_empty() else null
	var fui_r66c: Control = gw_r66c.get("forge_ui") as Control
	var hud66c: Control = gw_r66c.get("hud") as Control
	if is_instance_valid(lp_r66c) and is_instance_valid(fg_r66c) and fui_r66c != null:
		gw_r66c.set_physics_process(false)
		lp_r66c.global_position = fg_r66c.global_position + Vector3(0.0, 0.0, 3.2)
		lp_r66c.set("life_state", 0)
		lp_r66c.set("class_id", "hunter")
		lp_r66c.set("weapon_rarity", 1)
		lp_r66c.set("ability_rarity", 0)
		lp_r66c.set("starforged_weapon", false)
		lp_r66c.set("active_scroll_id", "")
		lp_r66c.set("shards", 240)
		lp_r66c.call("sync_inventory_now")
		lp_r66c.set_physics_process(false)
		lp_r66c.set_process(false)
		lp_r66c.call("reset_camera_to_self")
		var cam66c: Camera3D = lp_r66c.get("_camera") as Camera3D
		if cam66c != null:
			cam66c.make_current()
		if hud66c != null:
			var fmg66c: Control = hud66c.get("_first_match_guide_panel") as Control
			if fmg66c != null:
				fmg66c.visible = false
			hud66c.call("refresh_player_stats", lp_r66c)
		fui_r66c.call("open_forge", fg_r66c, lp_r66c, false)
		for _f in range(6):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r66_03 := root.get_texture().get_image()
		img_r66_03.save_png(r66_dir.path_join("r66_03_forge_stat_delta_ui.png"))
		img_r66_03.save_png(MODELS_DIR.path_join("r66_03_forge_stat_delta_ui.png"))
		print("[SHOWCASE] Saved ", r66_dir.path_join("r66_03_forge_stat_delta_ui.png"), " size=", img_r66_03.get_size())

	gw_r66c.queue_free()
	await process_frame

	# 4. r66_04_postmatch_death_recap.png (1920x1080): Live Post-Match Result Screen (Defeat / Death Recap mode)
	#    showing PostMatchCombatRecapCard listing top 3 damage sources & combat breakdown!
	_cfg.time_of_day = "sunset"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	_net.start_solo(4)

	var gw_r66d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r66d)
	for _f in range(8):
		await process_frame

	var lp_r66d: Node3D = gw_r66d.get("local_player") as Node3D
	var hud66d: Control = gw_r66d.get("hud") as Control
	if is_instance_valid(lp_r66d) and hud66d != null:
		gw_r66d.set_physics_process(false)
		var prog_r66d: Dictionary = {
			"class_id": "mage",
			"xp_gained": 215,
			"level_before": 2,
			"level_after": 2,
			"class_xp_gained": 110,
			"class_lv_before": 1,
			"class_lv_after": 2,
			"new_milestones": [],
			"new_titles": [],
			"combat_recap": {
				"recent_damage": [
					{"attacker_name": "Archmage Lyra", "source": "Starlight Staff (Headshot)", "damage": 485.0, "hits": 2},
					{"attacker_name": "Magma Colossus", "source": "World Boss", "damage": 320.0, "hits": 1},
					{"attacker_name": "Baron Crimson", "source": "Elemental Reaction", "damage": 175.0, "hits": 1}
				],
				"elemental_reactions": 4,
				"perfect_dodges": 3,
				"armor_breaks": 2,
				"headshots": 3,
				"longest_hit_m": 68.4
			}
		}
		hud66d.call("show_match_result", false, "Archmage Lyra", 3, 2140, 265.0, 2, 1, [], [], prog_r66d)
		for _f in range(12):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r66_04 := root.get_texture().get_image()
		img_r66_04.save_png(r66_dir.path_join("r66_04_postmatch_death_recap.png"))
		img_r66_04.save_png(MODELS_DIR.path_join("r66_04_postmatch_death_recap.png"))
		print("[SHOWCASE] Saved ", r66_dir.path_join("r66_04_postmatch_death_recap.png"), " size=", img_r66_04.get_size())

	gw_r66d.queue_free()
	await process_frame


func _capture_r67_showcase_1080() -> void:
	var r67_dir: String = OUT_DIR.path_join("r67")
	DirAccess.make_dir_recursive_absolute(r67_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r67_01_lobby_crosshair_qol_settings.png (1920x1080): Live Main Menu Tab 5 (Settings)
	#    showing GameplayQolCard + Live LobbyCrosshairPreview (star + cyan) + Color Swatches + FOV/DmgScale Sliders + Toggles!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "star", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "cyan", false)
	if _cfg.has_method("set_base_fov"):
		_cfg.call("set_base_fov", 82.0, false)
	if _cfg.has_method("set_damage_number_scale"):
		_cfg.call("set_damage_number_scale", 1.15, false)
	if _cfg.has_method("set_auto_pickup_enabled"):
		_cfg.call("set_auto_pickup_enabled", true, false)
	if _cfg.has_method("set_invert_y"):
		_cfg.call("set_invert_y", false, false)
	if _cfg.has_method("set_show_perf_hud"):
		_cfg.call("set_show_perf_hud", true, false)

	var mm_r67: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm_r67)
	for _f in range(6):
		await process_frame
	mm_r67.call("select_lobby_tab", "settings", false)
	for _f in range(4):
		await process_frame
	var qol_card_r67: Control = mm_r67.find_child("GameplayQolCard", true, false) as Control
	if qol_card_r67 != null:
		var scr_parent: Node = qol_card_r67.get_parent()
		while scr_parent != null and not (scr_parent is ScrollContainer):
			scr_parent = scr_parent.get_parent()
		if scr_parent is ScrollContainer:
			var scr67 := scr_parent as ScrollContainer
			scr67.ensure_control_visible(qol_card_r67)
			scr67.scroll_vertical = int(maxf(0.0, qol_card_r67.position.y - 24.0))
	var lcp_r67: Control = mm_r67.find_child("LobbyCrosshairPreview", true, false) as Control
	if lcp_r67 != null:
		lcp_r67.queue_redraw()
	for _f in range(5):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img_r67_01 := root.get_texture().get_image()
	img_r67_01.save_png(r67_dir.path_join("r67_01_lobby_crosshair_qol_settings.png"))
	img_r67_01.save_png(MODELS_DIR.path_join("r67_01_lobby_crosshair_qol_settings.png"))
	print("[SHOWCASE] Saved ", r67_dir.path_join("r67_01_lobby_crosshair_qol_settings.png"), " size=", img_r67_01.get_size())

	mm_r67.queue_free()
	await process_frame
	await process_frame

	# 2. r67_02_showdown_guides_loot_toasts.png (1920x1080): Live in-match Final Showdown Banner + Storm SafeZoneGuidePanel
	#    + star/cyan Crosshair + 3 Stacked LootToastContainer Toasts + Minimap Rival Sonar Ring (0 HUD overlap!).
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "star", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "cyan", false)
	if _cfg.has_method("set_base_fov"):
		_cfg.call("set_base_fov", 76.0, false)
	if _cfg.has_method("set_show_perf_hud"):
		_cfg.call("set_show_perf_hud", false, false)
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	_net.start_solo(6)

	var gw_r67b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r67b)
	for _f in range(8):
		await process_frame

	var lp_r67b: Node3D = gw_r67b.get("local_player") as Node3D
	var combatants_r67b: Dictionary = gw_r67b.get("combatants") as Dictionary
	var eb_r67b: Node3D = combatants_r67b.get(101) as Node3D
	var wb_r67b: Node = gw_r67b.get("world_builder") as Node
	if wb_r67b != null:
		var cld_r67b: Node3D = wb_r67b.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r67b):
			cld_r67b.visible = false
	for lbl_c67b in gw_r67b.find_children("*", "Label3D", true, false):
		if lbl_c67b is Label3D and "HOT ZONE" in (lbl_c67b as Label3D).text:
			(lbl_c67b as Label3D).visible = false

	var sz_r67b: Node3D = gw_r67b.get("storm_zone") as Node3D
	if sz_r67b != null:
		sz_r67b.set("center", Vector2.ZERO)
		sz_r67b.set("current_radius", 240.0)
		sz_r67b.set("next_center", Vector2.ZERO)
		sz_r67b.set("next_radius", 52.0)

	if is_instance_valid(lp_r67b) and is_instance_valid(eb_r67b):
		gw_r67b.set_physics_process(false)
		for cid_67b in combatants_r67b.keys():
			var cb67b: Node3D = combatants_r67b[cid_67b] as Node3D
			if is_instance_valid(cb67b) and cb67b != lp_r67b and cb67b != eb_r67b:
				cb67b.set("life_state", 3)
				cb67b.call("_refresh_state_visuals")
				cb67b.set_physics_process(false)

		var h_pos67b := Vector3(-68.0, float(_terrain_math.get_height(-68.0, 38.0)) + 0.04, 38.0)
		var r_pos67b := Vector3(-24.0, float(_terrain_math.get_height(-24.0, -34.0)) + 0.04, -34.0)
		var dir67b: Vector3 = (r_pos67b - h_pos67b)
		dir67b.y = 0.0
		dir67b = dir67b.normalized()
		var cam_yaw67b: float = atan2(-dir67b.x, -dir67b.z)
		var vis_yaw67b: float = atan2(dir67b.x, dir67b.z)

		lp_r67b.global_position = h_pos67b
		lp_r67b.set("velocity", Vector3.ZERO)
		lp_r67b.set("life_state", 0)
		lp_r67b.set("is_gliding", false)
		lp_r67b.set("is_ziplining", false)
		lp_r67b.set("weapon_rarity", 3)
		lp_r67b.set("starforged_weapon", true)
		lp_r67b.set("shards", 320)
		lp_r67b.set("overcharge", 78.0)
		lp_r67b.set("hp", 1420.0)
		lp_r67b.set("armor", 960.0)
		lp_r67b.call("sync_inventory_now")
		lp_r67b.set_physics_process(false)
		lp_r67b.set_process(false)
		lp_r67b.call("reset_camera_to_self")
		lp_r67b.set("_cam_shoulder_side", 1.0)
		lp_r67b.set("_cam_cur_shoulder_x", 0.58)
		lp_r67b.set("_cam_yaw", cam_yaw67b)
		lp_r67b.set("_aim_yaw", cam_yaw67b)
		lp_r67b.set("_cam_pitch", -0.10)
		lp_r67b.set("_aim_pitch", -0.10)
		lp_r67b.set("_visual_yaw", vis_yaw67b)
		var vp67b: Node3D = lp_r67b.get("_visual_pivot") as Node3D
		if vp67b != null:
			vp67b.rotation.y = vis_yaw67b
		var hn67b: Node3D = lp_r67b.get("_human_node") as Node3D
		if hn67b != null:
			_skin_applier.swap_weapon_model_tier(hn67b, "mage", 3)
			_play_clip(hn67b, ["Idle_Staff", "Idle"], 0.14)
			lp_r67b.call("_apply_upper_body_procedural_pose", 0.016)
		var cpiv67b: Node3D = lp_r67b.get("_cam_pivot") as Node3D
		var sarm67b: Node3D = lp_r67b.get("_spring_arm") as Node3D
		var cam67b: Camera3D = lp_r67b.get("_camera") as Camera3D
		if cpiv67b != null and sarm67b != null and cam67b != null:
			cpiv67b.position = Vector3(0.0, 1.55, 0.0)
			cpiv67b.rotation = Vector3(-0.10, cam_yaw67b, 0.0)
			sarm67b.position = Vector3(0.58, 0.25, 0.0)
			sarm67b.set("spring_length", 4.1)
			cam67b.position = Vector3(0.0, 0.0, 4.1)
			cam67b.fov = 76.0
			cam67b.make_current()

		eb_r67b.set_physics_process(false)
		eb_r67b.set_process(false)
		eb_r67b.set("team_id", 101)
		eb_r67b.set("life_state", 0)
		eb_r67b.set("class_id", "warrior")
		eb_r67b.set("display_name", "Baron Crimson")
		eb_r67b.global_position = r_pos67b
		eb_r67b.call("_refresh_state_visuals")

		gw_r67b.set("final_showdown_active", false)
		gw_r67b.set("final_showdown_rival_name", "")
		gw_r67b.set("final_showdown_rival_pos", Vector3.ZERO)
		gw_r67b.call("_update_final_showdown", 0.05)
		gw_r67b.set("final_showdown_rival_pos", r_pos67b)
		gw_r67b.set("final_showdown_sonar_reveal_timer", 3.8)

		var hud67b: Control = gw_r67b.get("hud") as Control
		if hud67b != null:
			var fmg67b: Control = hud67b.get("_first_match_guide_panel") as Control
			if fmg67b != null:
				fmg67b.visible = false
			var zb67b: Control = hud67b.get("_zone_banner") as Control
			if is_instance_valid(zb67b):
				zb67b.visible = false
			hud67b.call("set_interaction_prompt", "")
			hud67b.call("refresh_player_stats", lp_r67b)
			hud67b.call("refresh_world_status")
			hud67b.call("_refresh_abilities_and_banners")
			hud67b.call("push_loot_pickup_toast", "💎 +45 Shards", Color(1.0, 0.84, 0.28))
			hud67b.call("push_loot_pickup_toast", "🧪 Health Potion (4/5)", Color(0.32, 0.96, 0.52))
			hud67b.call("push_loot_pickup_toast", "⚔️ Starlight Staff (Epic)", Color(0.76, 0.44, 1.0))
			for _f in range(12):
				await process_frame
			var fs_b67b: Control = hud67b.find_child("FinalShowdownBanner", true, false) as Control
			if fs_b67b != null:
				fs_b67b.visible = true
				fs_b67b.modulate = Color(1.0, 1.0, 1.0, 1.0)
			if is_instance_valid(zb67b):
				zb67b.visible = false
			hud67b.call("update_safe_zone_guide")
			hud67b.call("_layout_loot_toast_container")
			var ch67b: Control = hud67b.get("_crosshair") as Control
			if ch67b != null:
				ch67b.queue_redraw()
			var mm67b: Control = hud67b.get("_minimap") as Control
			if is_instance_valid(mm67b):
				mm67b.queue_redraw()
			var fm67b: Control = hud67b.get("_full_map") as Control
			if is_instance_valid(fm67b):
				fm67b.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r67_02 := root.get_texture().get_image()
		img_r67_02.save_png(r67_dir.path_join("r67_02_showdown_guides_loot_toasts.png"))
		img_r67_02.save_png(MODELS_DIR.path_join("r67_02_showdown_guides_loot_toasts.png"))
		print("[SHOWCASE] Saved ", r67_dir.path_join("r67_02_showdown_guides_loot_toasts.png"), " size=", img_r67_02.get_size())

	gw_r67b.queue_free()
	await process_frame
	await process_frame

	# 3. r67_03_chicken_clutch_partner_guide.png (1920x1080): Live Blue Chicken Clutch (2.2s remaining)
	#    with glowing golden ChickenClutchAura (NULL_MAT=0) near coastal shoreline + Duo PartnerEdgeIndicator (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = true
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_chicken_outfit = "none"
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "classic", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "cream", false)
	_net.start_solo(4)

	var gw_r67c: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r67c)
	for _f in range(8):
		await process_frame

	var lp_r67c: Node3D = gw_r67c.get("local_player") as Node3D
	var partner_r67c: Node3D = gw_r67c.call("get_partner_combatant") as Node3D
	var combatants_r67c: Dictionary = gw_r67c.get("combatants") as Dictionary
	if gw_r67c.get("storm_zone") != null:
		var sz67c: Node3D = gw_r67c.get("storm_zone") as Node3D
		sz67c.visible = false
		sz67c.set("next_radius", 500.0)
	for lbl_c67c in gw_r67c.find_children("*", "Label3D", true, false):
		if lbl_c67c is Label3D and "HOT ZONE" in (lbl_c67c as Label3D).text:
			(lbl_c67c as Label3D).visible = false

	if is_instance_valid(lp_r67c):
		gw_r67c.set_physics_process(false)
		for cid_67c in combatants_r67c.keys():
			var cb67c: Node3D = combatants_r67c[cid_67c] as Node3D
			if is_instance_valid(cb67c) and cb67c != lp_r67c and cb67c != partner_r67c:
				cb67c.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb67c.set_physics_process(false)

		var water_lvl67: float = float(_cfg.get("WATER_LEVEL"))
		var shore_dir67 := Vector2(-112.0, 108.0).normalized()
		var shore_pos67 := Vector3(-160.0, water_lvl67 + 0.25, 154.0)
		for r_scan: int in range(140, 480, 2):
			var sp2: Vector2 = shore_dir67 * float(r_scan)
			var sh_y: float = float(_terrain_math.get_height(sp2.x, sp2.y))
			if sh_y <= water_lvl67 + 0.30:
				shore_pos67 = Vector3(sp2.x, maxf(sh_y, water_lvl67 + 0.05), sp2.y)
				break

		var sea_look67 := Vector3(shore_dir67.x, 0.0, shore_dir67.y).normalized()
		var cam_yaw67c: float = atan2(-sea_look67.x, -sea_look67.z) + 0.55
		var chk_vis_yaw67c: float = atan2(sea_look67.x, sea_look67.z) + 0.30

		lp_r67c.global_position = shore_pos67
		lp_r67c.set("velocity", Vector3.ZERO)
		lp_r67c.set("life_state", 2)
		lp_r67c.set("chicken_timer", 2.2)
		lp_r67c.set("is_chicken_clutch", true)
		lp_r67c.set("is_chicken_swimming", true)
		lp_r67c.set("shards", 180)
		lp_r67c.call("_refresh_state_visuals")
		lp_r67c.set("chicken_timer", 2.2)
		lp_r67c.set("is_chicken_clutch", true)
		lp_r67c.call("_refresh_chicken_clutch_aura")
		var aura_r67c: MeshInstance3D = lp_r67c.find_child("ChickenClutchAura", true, false) as MeshInstance3D
		if is_instance_valid(aura_r67c):
			aura_r67c.visible = true
			aura_r67c.scale = Vector3(1.12, 1.0, 1.12)
		lp_r67c.set_physics_process(false)
		lp_r67c.set_process(false)
		lp_r67c.call("reset_camera_to_self")
		lp_r67c.set("_cam_yaw", cam_yaw67c)
		lp_r67c.set("_aim_yaw", cam_yaw67c)
		lp_r67c.set("_cam_pitch", -0.24)
		lp_r67c.set("_visual_yaw", chk_vis_yaw67c)
		var vp67c: Node3D = lp_r67c.get("_visual_pivot") as Node3D
		if vp67c != null:
			vp67c.rotation.y = chk_vis_yaw67c
		var cn67c: Node3D = lp_r67c.get("_chicken_node") as Node3D
		if cn67c != null:
			_play_clip(cn67c, ["Run", "Idle"], 0.14)
		var cpiv67c: Node3D = lp_r67c.get("_cam_pivot") as Node3D
		var sarm67c: Node3D = lp_r67c.get("_spring_arm") as Node3D
		var cam67c: Camera3D = lp_r67c.get("_camera") as Camera3D
		if cpiv67c != null and sarm67c != null and cam67c != null:
			cpiv67c.position = Vector3(0.0, 0.72, 0.0)
			cpiv67c.rotation = Vector3(-0.24, cam_yaw67c, 0.0)
			sarm67c.position = Vector3(0.28, 0.14, 0.0)
			sarm67c.set("spring_length", 2.85)
			cam67c.position = Vector3(0.0, 0.0, 2.85)
			cam67c.fov = 68.0
			cam67c.make_current()

		if is_instance_valid(partner_r67c):
			partner_r67c.set_physics_process(false)
			partner_r67c.set("life_state", 0)
			var cam_right67c := Vector3(cos(cam_yaw67c), 0.0, -sin(cam_yaw67c)).normalized()
			var cam_fwd67c := Vector3(-sin(cam_yaw67c), 0.0, -cos(cam_yaw67c)).normalized()
			var p_off67c := (cam_right67c * 58.0) - (cam_fwd67c * 32.0)
			var px67c: float = shore_pos67.x + p_off67c.x
			var pz67c: float = shore_pos67.z + p_off67c.z
			partner_r67c.global_position = Vector3(px67c, float(_terrain_math.get_height(px67c, pz67c)) + 0.05, pz67c)
			partner_r67c.call("_refresh_state_visuals")

		var hud67c: Control = gw_r67c.get("hud") as Control
		if hud67c != null:
			var fmg67c: Control = hud67c.get("_first_match_guide_panel") as Control
			if fmg67c != null:
				fmg67c.visible = false
			var zb67c: Control = hud67c.get("_zone_banner") as Control
			if is_instance_valid(zb67c):
				zb67c.visible = false
			hud67c.call("set_interaction_prompt", "")
			hud67c.call("refresh_player_stats", lp_r67c)
			hud67c.call("refresh_world_status")
			hud67c.call("_refresh_abilities_and_banners")
			for _f in range(6):
				await process_frame
			hud67c.call("_update_partner_edge_indicator")
			var mm67c: Control = hud67c.get("_minimap") as Control
			if is_instance_valid(mm67c):
				mm67c.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r67_03 := root.get_texture().get_image()
		img_r67_03.save_png(r67_dir.path_join("r67_03_chicken_clutch_partner_guide.png"))
		img_r67_03.save_png(MODELS_DIR.path_join("r67_03_chicken_clutch_partner_guide.png"))
		print("[SHOWCASE] Saved ", r67_dir.path_join("r67_03_chicken_clutch_partner_guide.png"), " size=", img_r67_03.get_size())

	gw_r67c.queue_free()
	await process_frame
	await process_frame

	# 4. r67_04_pause_menu_qol_controls.png (1920x1080): Live Pause Overlay ([ESC]) showcasing
	#    Crosshair Style/Color buttons, Base FOV slider, Auto-Pickup, Invert-Y, and FPS HUD controls cleanly inside PauseModalPanel (0 clipping!).
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "star", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "cyan", false)
	if _cfg.has_method("set_base_fov"):
		_cfg.call("set_base_fov", 82.0, false)
	if _cfg.has_method("set_auto_pickup_enabled"):
		_cfg.call("set_auto_pickup_enabled", true, false)
	if _cfg.has_method("set_invert_y"):
		_cfg.call("set_invert_y", false, false)
	if _cfg.has_method("set_show_perf_hud"):
		_cfg.call("set_show_perf_hud", true, false)
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(4)

	var gw_r67d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r67d)
	for _f in range(8):
		await process_frame

	var lp_r67d: Node3D = gw_r67d.get("local_player") as Node3D
	var hud67d: Control = gw_r67d.get("hud") as Control
	if is_instance_valid(lp_r67d) and hud67d != null:
		gw_r67d.set_physics_process(false)
		lp_r67d.set_physics_process(false)
		lp_r67d.set_process(false)
		lp_r67d.call("reset_camera_to_self")
		var cam67d: Camera3D = lp_r67d.get("_camera") as Camera3D
		if cam67d != null:
			cam67d.make_current()
		hud67d.call("refresh_player_stats", lp_r67d)
		hud67d.call("refresh_world_status")
		hud67d.call("set_pause_open", true)
		var plp67d: Control = hud67d.get("_pause_leader_panel") as Control
		if plp67d != null:
			plp67d.visible = true
		for _f in range(8):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r67_04 := root.get_texture().get_image()
		img_r67_04.save_png(r67_dir.path_join("r67_04_pause_menu_qol_controls.png"))
		img_r67_04.save_png(MODELS_DIR.path_join("r67_04_pause_menu_qol_controls.png"))
		print("[SHOWCASE] Saved ", r67_dir.path_join("r67_04_pause_menu_qol_controls.png"), " size=", img_r67_04.get_size())

	gw_r67d.queue_free()
	await process_frame


func _capture_r68_showcase_1080() -> void:
	var r68_dir: String = OUT_DIR.path_join("r68")
	DirAccess.make_dir_recursive_absolute(r68_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# 1. r68_01_boss_phase2_enrage_contrib.png (1920x1080): Live World Boss (Frost Wyrm) in Phase-2 Enrage
	#    showing glowing Phase2EnrageAura (NULL_MAT=0), BossEnrageBanner & WorldBossPanel + WorldBossContribLabel (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_sky_star_witch"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "starlight_witch_hat"
	_cfg.selected_hero_hair = "celestial_halfup_ribbon"
	_cfg.selected_hero_hair_color = "midnight_ink"
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "star", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "cyan", false)
	if _cfg.has_method("set_show_perf_hud"):
		_cfg.call("set_show_perf_hud", false, false)
	_net.start_solo(4)

	var gw_r68a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r68a)
	for _f in range(8):
		await process_frame

	var lp_r68a: Node3D = gw_r68a.get("local_player") as Node3D
	var combatants_r68a: Dictionary = gw_r68a.get("combatants") as Dictionary
	var wb_r68a: Node = gw_r68a.get("world_builder") as Node
	var boss_r68a: Node3D = gw_r68a.get("world_boss_frost_wyrm") as Node3D
	if wb_r68a != null:
		var cld_r68a: Node3D = wb_r68a.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld_r68a):
			cld_r68a.visible = false
	for lbl_c68a in gw_r68a.find_children("*", "Label3D", true, false):
		if lbl_c68a is Label3D and "HOT ZONE" in (lbl_c68a as Label3D).text:
			(lbl_c68a as Label3D).visible = false
	if gw_r68a.get("storm_zone") != null:
		(gw_r68a.get("storm_zone") as Node3D).visible = false

	if is_instance_valid(lp_r68a) and wb_r68a != null and is_instance_valid(boss_r68a):
		gw_r68a.set_physics_process(false)
		var eb_r68a: Node3D = combatants_r68a.get(101) as Node3D
		for cid_68a in combatants_r68a.keys():
			var cb68a: Node3D = combatants_r68a[cid_68a] as Node3D
			if is_instance_valid(cb68a) and cb68a != lp_r68a:
				cb68a.global_position = Vector3(190.0, float(_terrain_math.get_height(190.0, 190.0)) + 0.1, 190.0)
				cb68a.set_physics_process(false)

		var arena_pt68a: Vector3 = wb_r68a.get("frost_wyrm_arena_pos") as Vector3
		boss_r68a.global_position = Vector3(arena_pt68a.x + 1.25, arena_pt68a.y, arena_pt68a.z - 0.65)
		boss_r68a.rotation = Vector3(0.0, -0.34, 0.0)
		boss_r68a.set("is_alive", true)
		boss_r68a.visible = true
		boss_r68a.set("phase", 1)
		var b_mhp68a: float = float(boss_r68a.get("max_hp"))
		boss_r68a.set("hp", b_mhp68a)
		boss_r68a.call("reset_contribution_tracker")
		boss_r68a.set_physics_process(false)
		var arena_node68a: Node3D = wb_r68a.get("frost_wyrm_arena_node") as Node3D
		if is_instance_valid(arena_node68a):
			var arena_sign68a: Node3D = arena_node68a.find_child("FrostWyrmArenaSign", true, false) as Node3D
			if is_instance_valid(arena_sign68a):
				arena_sign68a.position = Vector3(-5.8, 6.2, -3.5)

		var hero_pos68a := Vector3(arena_pt68a.x - 4.15, float(_terrain_math.get_height(arena_pt68a.x - 4.15, arena_pt68a.z + 8.35)) + 0.05, arena_pt68a.z + 8.35)
		lp_r68a.global_position = hero_pos68a
		lp_r68a.set("velocity", Vector3.ZERO)
		lp_r68a.set("life_state", 0)
		lp_r68a.set("is_gliding", false)
		lp_r68a.set("is_ziplining", false)
		lp_r68a.set("hp", 1360.0)
		lp_r68a.set("armor", 920.0)
		lp_r68a.set("shards", 260)
		lp_r68a.set("overcharge", 74.0)
		lp_r68a.set("weapon_rarity", 3)
		lp_r68a.set("starforged_weapon", true)
		lp_r68a.call("sync_inventory_now")
		lp_r68a.set_physics_process(false)
		lp_r68a.set_process(false)

		var to_wyrm68a: Vector3 = boss_r68a.global_position - hero_pos68a
		to_wyrm68a.y = 0.0
		var vis_yaw68a: float = atan2(to_wyrm68a.x, to_wyrm68a.z) + 0.16
		lp_r68a.set("_visual_yaw", vis_yaw68a)
		var vp68a: Node3D = lp_r68a.get("_visual_pivot") as Node3D
		if vp68a != null:
			vp68a.rotation.y = vis_yaw68a
		var hn68a: Node3D = lp_r68a.get("_human_node") as Node3D
		if hn68a != null:
			_skin_applier.swap_weapon_model_tier(hn68a, "mage", 3)
			_play_clip(hn68a, ["Idle_Staff", "Idle"], 0.14)
			lp_r68a.call("_apply_upper_body_procedural_pose", 0.016)
		var cam_aim68a: Vector3 = Vector3(arena_pt68a.x + 0.35, arena_pt68a.y + 1.85, arena_pt68a.z + 0.45) - hero_pos68a
		cam_aim68a.y = 0.0
		var cam_yaw68a: float = atan2(-cam_aim68a.x, -cam_aim68a.z) + 0.14
		lp_r68a.call("reset_camera_to_self")
		lp_r68a.set("_cam_yaw", cam_yaw68a)
		lp_r68a.set("_aim_yaw", cam_yaw68a)
		lp_r68a.set("_cam_pitch", -0.14)
		var cpiv68a: Node3D = lp_r68a.get("_cam_pivot") as Node3D
		var sarm68a: Node3D = lp_r68a.get("_spring_arm") as Node3D
		var cam68a: Camera3D = lp_r68a.get("_camera") as Camera3D
		if cpiv68a != null and sarm68a != null and cam68a != null:
			cpiv68a.position = Vector3(0.0, 1.55, 0.0)
			cpiv68a.rotation = Vector3(-0.14, cam_yaw68a, 0.0)
			sarm68a.position = Vector3(0.58, 0.25, 0.0)
			sarm68a.set("spring_length", 4.90)
			cam68a.position = Vector3(0.0, 0.0, 4.90)
			cam68a.fov = 72.0
			cam68a.make_current()

		var lp_eid68a: int = int(lp_r68a.get("entity_id"))
		var eb_eid68a: int = int(eb_r68a.get("entity_id")) if is_instance_valid(eb_r68a) else 101
		boss_r68a.call("apply_damage_authority", b_mhp68a * 0.36, lp_eid68a, boss_r68a.global_position + Vector3(0.0, 1.6, 0.0), 1)
		boss_r68a.call("apply_damage_authority", b_mhp68a * 0.24, eb_eid68a, boss_r68a.global_position + Vector3(0.0, 1.6, 0.0), 101)
		if boss_r68a.has_method("_update_hp_label"):
			boss_r68a.call("_update_hp_label")
		var aura68a: MeshInstance3D = boss_r68a.get("_phase2_enrage_aura") as MeshInstance3D
		if is_instance_valid(aura68a):
			aura68a.visible = true
			aura68a.scale = Vector3(1.16, 1.0, 1.16)

		var hud68a: Control = gw_r68a.get("hud") as Control
		if hud68a != null:
			var fvbox68a: Node = hud68a.get("_feed_vbox") as Node
			if is_instance_valid(fvbox68a):
				for fch68a in fvbox68a.get_children():
					fch68a.queue_free()
			if hud68a.get("_combat_popups") is Array:
				(hud68a.get("_combat_popups") as Array).clear()
			var fmg68a: Control = hud68a.get("_first_match_guide_panel") as Control
			if fmg68a != null:
				fmg68a.visible = false
			var zb68a: Control = hud68a.get("_zone_banner") as Control
			if is_instance_valid(zb68a):
				zb68a.visible = false
			hud68a.call("set_interaction_prompt", "")
			hud68a.call("refresh_player_stats", lp_r68a)
			hud68a.call("refresh_world_status")
			hud68a.call("_refresh_abilities_and_banners")
			for _f in range(10):
				await process_frame
			var eb_ban68a: Control = hud68a.find_child("BossEnrageBanner", true, false) as Control
			if eb_ban68a != null:
				eb_ban68a.visible = true
				eb_ban68a.modulate = Color(1.0, 1.0, 1.0, 1.0)
			if is_instance_valid(zb68a):
				zb68a.visible = false
			hud68a.call("_refresh_abilities_and_banners")
			var mm68a: Control = hud68a.get("_minimap") as Control
			if is_instance_valid(mm68a):
				mm68a.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r68_01 := root.get_texture().get_image()
		img_r68_01.save_png(r68_dir.path_join("r68_01_boss_phase2_enrage_contrib.png"))
		img_r68_01.save_png(MODELS_DIR.path_join("r68_01_boss_phase2_enrage_contrib.png"))
		print("[SHOWCASE] Saved ", r68_dir.path_join("r68_01_boss_phase2_enrage_contrib.png"), " size=", img_r68_01.get_size())

	gw_r68a.queue_free()
	await process_frame
	await process_frame

	# 2. r68_02_class_power_mastery_bloodforge.png (1920x1080): Live Warrior Bloodforge Guard Power Shot Mastery
	#    showing golden BloodforgeGuardFX aura burst (NULL_MAT=0) + crisp "🛡️ Bloodforge Guard!" popup (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "valkyrie"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "classic", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "gold", false)
	_net.start_solo(4)

	var gw_r68b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r68b)
	for _f in range(8):
		await process_frame

	var lp_r68b: Node3D = gw_r68b.get("local_player") as Node3D
	var combatants_r68b: Dictionary = gw_r68b.get("combatants") as Dictionary
	var eb_r68b: Node3D = combatants_r68b.get(101) as Node3D
	if gw_r68b.get("storm_zone") != null:
		(gw_r68b.get("storm_zone") as Node3D).visible = false
	for lbl_c68b in gw_r68b.find_children("*", "Label3D", true, false):
		if lbl_c68b is Label3D and "HOT ZONE" in (lbl_c68b as Label3D).text:
			(lbl_c68b as Label3D).visible = false

	if is_instance_valid(lp_r68b):
		gw_r68b.set_physics_process(false)
		for cid_68b in combatants_r68b.keys():
			var cb68b: Node3D = combatants_r68b[cid_68b] as Node3D
			if is_instance_valid(cb68b) and cb68b != lp_r68b and cb68b != eb_r68b:
				cb68b.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb68b.set_physics_process(false)

		var h_pos68b := Vector3(-12.0, float(_terrain_math.get_height(-12.0, 24.0)) + 0.04, 24.0)
		var t_pos68b := Vector3(-12.0, float(_terrain_math.get_height(-12.0, 12.5)) + 0.04, 12.5)
		lp_r68b.global_position = h_pos68b
		lp_r68b.set("velocity", Vector3.ZERO)
		lp_r68b.set("life_state", 0)
		lp_r68b.set("is_gliding", false)
		lp_r68b.set("is_ziplining", false)
		lp_r68b.set("weapon_rarity", 3)
		lp_r68b.set("starforged_weapon", true)
		lp_r68b.set("hp", 1480.0)
		lp_r68b.set("armor", 720.0)
		lp_r68b.set("shards", 260)
		lp_r68b.set("overcharge", 64.0)
		lp_r68b.set("fire_cd", 0.0)
		lp_r68b.set("power_charge", 3)
		lp_r68b.call("sync_inventory_now")
		lp_r68b.set_physics_process(false)
		lp_r68b.set_process(false)
		lp_r68b.call("reset_camera_to_self")
		lp_r68b.set("_cam_shoulder_side", 1.0)
		lp_r68b.set("_cam_cur_shoulder_x", 0.60)
		lp_r68b.set("_cam_yaw", 0.0)
		lp_r68b.set("_aim_yaw", 0.0)
		lp_r68b.set("_cam_pitch", -0.10)
		lp_r68b.set("_aim_pitch", -0.10)
		lp_r68b.set("_combat_aim_timer", 1.2)
		lp_r68b.set("_visual_yaw", PI)
		var vp68b: Node3D = lp_r68b.get("_visual_pivot") as Node3D
		if vp68b != null:
			vp68b.rotation.y = PI
		var hn68b: Node3D = lp_r68b.get("_human_node") as Node3D
		if hn68b != null:
			_skin_applier.swap_weapon_model_tier(hn68b, "warrior", 3)
			_play_clip(hn68b, ["Idle_Axe", "Idle"], 0.14)
			lp_r68b.call("_apply_upper_body_procedural_pose", 0.016)
		var cpiv68b: Node3D = lp_r68b.get("_cam_pivot") as Node3D
		var sarm68b: Node3D = lp_r68b.get("_spring_arm") as Node3D
		var cam68b: Camera3D = lp_r68b.get("_camera") as Camera3D
		if cpiv68b != null and sarm68b != null and cam68b != null:
			cpiv68b.position = Vector3(0.0, 1.55, 0.0)
			cpiv68b.rotation = Vector3(-0.10, 0.0, 0.0)
			sarm68b.position = Vector3(0.60, 0.24, 0.0)
			sarm68b.set("spring_length", 3.65)
			cam68b.position = Vector3(0.0, 0.0, 3.65)
			cam68b.fov = 72.0
			cam68b.make_current()

		if is_instance_valid(eb_r68b):
			eb_r68b.set_physics_process(false)
			eb_r68b.set_process(false)
			eb_r68b.set("team_id", 101)
			eb_r68b.set("life_state", 0)
			eb_r68b.set("class_id", "assassin")
			eb_r68b.set("display_name", "Shadow Rival")
			eb_r68b.global_position = t_pos68b
			eb_r68b.set("_visual_yaw", 0.0)
			eb_r68b.call("_refresh_state_visuals")

		var hud68b: Control = gw_r68b.get("hud") as Control
		if hud68b != null:
			var fvbox68b: Node = hud68b.get("_feed_vbox") as Node
			if is_instance_valid(fvbox68b):
				for fch68b in fvbox68b.get_children():
					fch68b.queue_free()
			if hud68b.get("_combat_popups") is Array:
				(hud68b.get("_combat_popups") as Array).clear()
			var fmg68b: Control = hud68b.get("_first_match_guide_panel") as Control
			if fmg68b != null:
				fmg68b.visible = false
			var zb68b: Control = hud68b.get("_zone_banner") as Control
			if is_instance_valid(zb68b):
				zb68b.visible = false
			hud68b.call("set_interaction_prompt", "")

		lp_r68b.call("try_primary_fire", t_pos68b + Vector3(0.0, 1.25, 0.0))
		if hud68b != null:
			hud68b.call("refresh_player_stats", lp_r68b)
			hud68b.call("refresh_world_status")
			hud68b.call("_refresh_abilities_and_banners")
			if is_instance_valid(eb_r68b):
				hud68b.call("show_target_health_preview", eb_r68b, 210.0, false)
			var ch68b: Control = hud68b.get("_crosshair") as Control
			if ch68b != null:
				ch68b.queue_redraw()
		# Advance 8 frames (~0.13s) so BloodforgeGuardFX golden puff becomes translucent while golden ring & sparks burst cleanly!
		for _f in range(8):
			await process_frame
		if hud68b != null:
			var zb68b2: Control = hud68b.get("_zone_banner") as Control
			if is_instance_valid(zb68b2):
				zb68b2.visible = false
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r68_02 := root.get_texture().get_image()
		img_r68_02.save_png(r68_dir.path_join("r68_02_class_power_mastery_bloodforge.png"))
		img_r68_02.save_png(MODELS_DIR.path_join("r68_02_class_power_mastery_bloodforge.png"))
		print("[SHOWCASE] Saved ", r68_dir.path_join("r68_02_class_power_mastery_bloodforge.png"), " size=", img_r68_02.get_size())

	gw_r68b.queue_free()
	await process_frame
	await process_frame

	# 3. r68_03_duo_spectator_hud_cheer.png (1920x1080): Live Duo Spectator Mode watching living teammate
	#    with golden SpectatorCheerVFX (NULL_MAT=0) + SpectatorHudPanel showing Partner stats + "✨ กำลังชุบชีวิตคุณที่เตาหลอม! (65%)" (skill bar hidden, 0 overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = true
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	if _cfg.has_method("set_crosshair_style"):
		_cfg.call("set_crosshair_style", "classic", false)
	if _cfg.has_method("set_crosshair_color"):
		_cfg.call("set_crosshair_color", "cream", false)
	_net.start_solo(4)

	var gw_r68c: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r68c)
	for _f in range(8):
		await process_frame

	var lp_r68c: Node3D = gw_r68c.get("local_player") as Node3D
	var partner_r68c: Node3D = gw_r68c.call("get_partner_combatant") as Node3D
	var combatants_r68c: Dictionary = gw_r68c.get("combatants") as Dictionary
	var wb_r68c: Node = gw_r68c.get("world_builder") as Node
	if gw_r68c.get("storm_zone") != null:
		(gw_r68c.get("storm_zone") as Node3D).visible = false
	for lbl_c68c in gw_r68c.find_children("*", "Label3D", true, false):
		if lbl_c68c is Label3D and "HOT ZONE" in (lbl_c68c as Label3D).text:
			(lbl_c68c as Label3D).visible = false

	if is_instance_valid(lp_r68c) and is_instance_valid(partner_r68c) and wb_r68c != null:
		gw_r68c.set_physics_process(false)
		for cid_68c in combatants_r68c.keys():
			var cb68c: Node3D = combatants_r68c[cid_68c] as Node3D
			if is_instance_valid(cb68c) and cb68c != lp_r68c and cb68c != partner_r68c:
				cb68c.global_position = Vector3(-240.0, float(_terrain_math.get_height(-240.0, -240.0)) + 0.1, -240.0)
				cb68c.set_physics_process(false)

		var forges68c: Array = wb_r68c.get("forges") as Array
		var fg68c: Node3D = forges68c[0] as Node3D if not forges68c.is_empty() else null
		var p_pos68c: Vector3 = (fg68c.global_position + Vector3(-2.65, 0.0, 1.85)) if is_instance_valid(fg68c) else Vector3(-2.65, 6.55, 1.85)
		p_pos68c.y = float(_terrain_math.get_height(p_pos68c.x, p_pos68c.z)) + 0.04

		partner_r68c.set_physics_process(false)
		partner_r68c.set_process(false)
		partner_r68c.set("life_state", 0)
		partner_r68c.set("class_id", "mage")
		partner_r68c.set("hp", 1320.0)
		partner_r68c.set("max_hp", 1600.0)
		partner_r68c.set("armor", 780.0)
		partner_r68c.set("kills", 4)
		partner_r68c.set("shards", 115)
		partner_r68c.set("overcharge", 46.0)
		partner_r68c.global_position = p_pos68c
		partner_r68c.call("_refresh_state_visuals")
		if is_instance_valid(fg68c):
			var to_fg68c: Vector3 = fg68c.global_position - p_pos68c
			to_fg68c.y = 0.0
			var pyaw68c: float = atan2(to_fg68c.x, to_fg68c.z)
			partner_r68c.set("_visual_yaw", pyaw68c)
			var pvp68c: Node3D = partner_r68c.get("_visual_pivot") as Node3D
			if pvp68c != null:
				pvp68c.rotation.y = pyaw68c
			var phn68c: Node3D = partner_r68c.get("_human_node") as Node3D
			if phn68c != null:
				_play_clip(phn68c, ["Idle_Staff", "Idle"], 0.14)

		lp_r68c.set_physics_process(false)
		lp_r68c.set_process(false)
		lp_r68c.call("reset_camera_to_self")
		lp_r68c.set("life_state", 3)
		lp_r68c.set("_spectate_target", partner_r68c)
		lp_r68c.set("_spectator_cheer_cd", 0.0)
		lp_r68c.call("_refresh_state_visuals")
		lp_r68c.set("_spectate_target", partner_r68c)

		if is_instance_valid(fg68c):
			gw_r68c.call("request_forge_craft", fg68c, "resurrect", partner_r68c)
			fg68c.set("bellows_stoked_this_craft", true)
			fg68c.set("craft_duration", 10.0)
			fg68c.set("craft_elapsed", 6.5)
			fg68c.call("_process", 0.001)
			fg68c.set_process(false)
			fg68c.set_physics_process(false)
			var sb_fg68c: Node3D = fg68c.get("_smoke_beacon") as Node3D
			if is_instance_valid(sb_fg68c):
				sb_fg68c.set("emitting", false)
				sb_fg68c.visible = false

		var cam_yaw68c: float = -0.42
		var cpiv68c: Node3D = lp_r68c.get("_cam_pivot") as Node3D
		var sarm68c: Node3D = lp_r68c.get("_spring_arm") as Node3D
		var cam68c: Camera3D = lp_r68c.get("_camera") as Camera3D
		if cpiv68c != null and sarm68c != null and cam68c != null:
			cpiv68c.global_position = p_pos68c + Vector3(0.95, 1.68, -0.35)
			cpiv68c.rotation = Vector3(-0.16, cam_yaw68c, 0.0)
			sarm68c.position = Vector3(0.35, 0.18, 0.0)
			sarm68c.set("spring_length", 4.35)
			cam68c.position = Vector3(0.0, 0.0, 4.35)
			cam68c.fov = 72.0
			cam68c.make_current()

		var hud68c: Control = gw_r68c.get("hud") as Control
		if hud68c != null:
			var fvbox68c: Node = hud68c.get("_feed_vbox") as Node
			if is_instance_valid(fvbox68c):
				for fch68c in fvbox68c.get_children():
					fch68c.queue_free()
			if hud68c.get("_combat_popups") is Array:
				(hud68c.get("_combat_popups") as Array).clear()
			var fmg68c: Control = hud68c.get("_first_match_guide_panel") as Control
			if fmg68c != null:
				fmg68c.visible = false
			var zb68c: Control = hud68c.get("_zone_banner") as Control
			if is_instance_valid(zb68c):
				zb68c.visible = false
			hud68c.call("set_interaction_prompt", "")

		lp_r68c.call("try_spectator_cheer")
		if hud68c != null:
			hud68c.call("refresh_player_stats", lp_r68c)
			hud68c.call("refresh_world_status")
			hud68c.call("_refresh_abilities_and_banners")
			hud68c.call("_update_spectator_hud_panel")
			for _f in range(5):
				await process_frame
			var zb68c2: Control = hud68c.get("_zone_banner") as Control
			if is_instance_valid(zb68c2):
				zb68c2.visible = false
			hud68c.call("_update_spectator_hud_panel")
			var ch68c: Control = hud68c.get("_crosshair") as Control
			if ch68c != null:
				ch68c.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r68_03 := root.get_texture().get_image()
		img_r68_03.save_png(r68_dir.path_join("r68_03_duo_spectator_hud_cheer.png"))
		img_r68_03.save_png(MODELS_DIR.path_join("r68_03_duo_spectator_hud_cheer.png"))
		print("[SHOWCASE] Saved ", r68_dir.path_join("r68_03_duo_spectator_hud_cheer.png"), " size=", img_r68_03.get_size())

	gw_r68c.queue_free()
	await process_frame
	await process_frame

	# 4. r68_04_fullmap_travel_route_smart_ping.png (1920x1080): Live Full Map [M] showing
	#    Smart Forge/Boss Pings + Dashed Golden Travel Route Line + Clamped Dark-Slate ETA Pill ("📏 X ม. • 🚶 Y วิ • 🐴 Z วิ") + Updated Bottom Legend Hint (0 clipping/overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = true
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_net.start_solo(4)

	var gw_r68d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r68d)
	for _f in range(8):
		await process_frame

	var lp_r68d: Node3D = gw_r68d.get("local_player") as Node3D
	var hud68d: Control = gw_r68d.get("hud") as Control
	var wb_r68d: Node = gw_r68d.get("world_builder") as Node
	if is_instance_valid(lp_r68d) and hud68d != null and wb_r68d != null:
		gw_r68d.set_physics_process(false)
		lp_r68d.set_physics_process(false)
		lp_r68d.set_process(false)
		lp_r68d.global_position = Vector3(-165.0, float(_terrain_math.get_height(-165.0, 125.0)) + 0.05, 125.0)
		lp_r68d.call("reset_camera_to_self")
		var cam68d: Camera3D = lp_r68d.get("_camera") as Camera3D
		if cam68d != null:
			cam68d.make_current()

		var sz68d: Node = gw_r68d.get("storm_zone") as Node
		if sz68d != null:
			sz68d.set("center", Vector2(0.0, 0.0))
			sz68d.set("current_radius", 340.0)
			sz68d.set("next_center", Vector2(20.0, -20.0))
			sz68d.set("next_radius", 160.0)

		hud68d.call("refresh_player_stats", lp_r68d)
		hud68d.call("refresh_world_status")
		hud68d.call("set_map_open", true)
		for _f in range(4):
			await process_frame

		var fm68d: Control = hud68d.get("_full_map") as Control
		var lp_eid68d: int = int(lp_r68d.get("entity_id"))
		var lp_tid68d: int = int(lp_r68d.get("team_id"))
		var lp_name68d: String = String(lp_r68d.get("display_name"))
		gw_r68d.call("clear_team_pings", lp_tid68d)

		var boss_d68d: Node3D = gw_r68d.get("world_boss_frost_wyrm") as Node3D
		if is_instance_valid(boss_d68d) and fm68d != null:
			var b_xz68d := Vector2(boss_d68d.global_position.x, boss_d68d.global_position.z)
			var b_ptype68d: String = String(fm68d.call("resolve_map_ping_type_at_world", b_xz68d))
			gw_r68d.call("request_ping", lp_eid68d, lp_tid68d, boss_d68d.global_position, lp_name68d, b_ptype68d)

		var forges68d: Array = wb_r68d.get("forges") as Array
		var fg_d68d: Node3D = forges68d[2] as Node3D if forges68d.size() > 2 else (forges68d[0] as Node3D if not forges68d.is_empty() else null)
		if is_instance_valid(fg_d68d) and fm68d != null:
			var f_xz68d := Vector2(fg_d68d.global_position.x, fg_d68d.global_position.z)
			var f_ptype68d: String = String(fm68d.call("resolve_map_ping_type_at_world", f_xz68d))
			gw_r68d.call("request_ping", lp_eid68d, lp_tid68d, fg_d68d.global_position, lp_name68d, f_ptype68d)

		if fm68d != null:
			fm68d.queue_redraw()
		for _f in range(6):
			await process_frame
		var zb68d: Control = hud68d.get("_zone_banner") as Control
		if is_instance_valid(zb68d):
			zb68d.visible = false
		var fmg68d: Control = hud68d.get("_first_match_guide_panel") as Control
		if is_instance_valid(fmg68d):
			fmg68d.visible = false
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r68_04 := root.get_texture().get_image()
		img_r68_04.save_png(r68_dir.path_join("r68_04_fullmap_travel_route_smart_ping.png"))
		img_r68_04.save_png(MODELS_DIR.path_join("r68_04_fullmap_travel_route_smart_ping.png"))
		print("[SHOWCASE] Saved ", r68_dir.path_join("r68_04_fullmap_travel_route_smart_ping.png"), " size=", img_r68_04.get_size())

	gw_r68d.queue_free()
	await process_frame


func _capture_r69_showcase_1080() -> void:
	var r69_dir := OUT_DIR.path_join("r69")
	DirAccess.make_dir_recursive_absolute(r69_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	root.size = Vector2i(1920, 1080)
	for _i in range(4):
		await process_frame

	# 1. r69_01_lobby_dropzone_skydrop_ui.png (1920x1080): Live Main Menu Tab 1 ("เล่นเกม")
	#    showing "🗺️ จุดลงสนาม" (LobbyDropZoneOpt = "❄️ หมู่บ้านหิมะอัลไพน์ (Frostpeak)") + "🪂 ร่อนลงจากฟ้า (Sky-Drop)" ON
	#    alongside 3D hero / pony / blue chicken on podium (0 clipping/overflow!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_mount_skin = "royal_chestnut"
	if _cfg.has_method("set_preferred_drop_zone"):
		_cfg.call("set_preferred_drop_zone", "alpine", false)
	if _cfg.has_method("set_sky_drop_entry_enabled"):
		_cfg.call("set_sky_drop_entry_enabled", true, false)

	var mm_r69: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm_r69)
	for _f in range(8):
		await process_frame
	mm_r69.call("select_lobby_tab", "play", false)
	mm_r69.call("_sync_play_mode_ui")
	for _f in range(4):
		await process_frame
	var dz_opt69: Control = mm_r69.find_child("LobbyDropZoneOpt", true, false) as Control
	if dz_opt69 != null:
		var scr_p69: Node = dz_opt69.get_parent()
		while scr_p69 != null and not (scr_p69 is ScrollContainer):
			scr_p69 = scr_p69.get_parent()
		if scr_p69 is ScrollContainer:
			(scr_p69 as ScrollContainer).scroll_vertical = 0
	for _f in range(4):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img_r69_01 := root.get_texture().get_image()
	img_r69_01.save_png(r69_dir.path_join("r69_01_lobby_dropzone_skydrop_ui.png"))
	img_r69_01.save_png(MODELS_DIR.path_join("r69_01_lobby_dropzone_skydrop_ui.png"))
	print("[SHOWCASE] Saved ", r69_dir.path_join("r69_01_lobby_dropzone_skydrop_ui.png"), " size=", img_r69_01.get_size())

	mm_r69.queue_free()
	await process_frame
	await process_frame

	# 2. r69_02_skydrop_glider_landing_ring.png (1920x1080): Live Sky-Drop Glider Descent on Nausicaa Mehve
	#    over Alpine Frostpeak with glowing golden-turquoise DropZoneLandingRing (NULL_MAT=0) below
	#    + SkyDropBanner + Weather-Elemental Synergy Pill ("🌸 ซากุระเสริมธาตุลม +15%") (0 overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "wind_princess"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "none"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	if _cfg.has_method("set_preferred_drop_zone"):
		_cfg.call("set_preferred_drop_zone", "alpine", false)
	if _cfg.has_method("set_sky_drop_entry_enabled"):
		_cfg.call("set_sky_drop_entry_enabled", true, false)
	_net.start_solo(4)
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777

	var gw_r69b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r69b)
	for _f in range(8):
		await process_frame

	var lp_r69b: Node3D = gw_r69b.get("local_player") as Node3D
	var combatants_r69b: Dictionary = gw_r69b.get("combatants") as Dictionary
	var wb_r69b: Node = gw_r69b.get("world_builder") as Node
	if gw_r69b.get("storm_zone") != null:
		(gw_r69b.get("storm_zone") as Node3D).visible = false
	for lbl_c69b in gw_r69b.find_children("*", "Label3D", true, false):
		if lbl_c69b is Label3D and "HOT ZONE" in (lbl_c69b as Label3D).text:
			(lbl_c69b as Label3D).visible = false

	if is_instance_valid(lp_r69b):
		gw_r69b.set_physics_process(false)
		for cid_69b in combatants_r69b.keys():
			var cb69b: Node3D = combatants_r69b[cid_69b] as Node3D
			if is_instance_valid(cb69b) and cb69b != lp_r69b:
				cb69b.global_position = Vector3(-340.0, float(_terrain_math.get_height(-340.0, -340.0)) + 0.1, -340.0)
				cb69b.set_physics_process(false)

		gw_r69b.call("trigger_weather_event_authority", "sakura_breeze")
		gw_r69b.set("active_weather_id", "sakura_breeze")
		gw_r69b.set("active_weather_timer", 18.0)
		gw_r69b.call("trigger_sky_drop_entry", lp_r69b, "alpine")

		var alp_g69b: Vector3 = gw_r69b.call("resolve_drop_zone_spawn", "alpine") as Vector3
		var gy69b: float = maxf(float(_terrain_math.get_height(alp_g69b.x, alp_g69b.z)), -1.8 + 1.2)
		var ring_gpos69b := Vector3(alp_g69b.x, gy69b, alp_g69b.z)
		# Position gliding hero mid-descent (~7.6m above & ~8.3m behind landing ring) so BOTH Nausicaa Mehve glider & golden-turquoise DropZoneLandingRing frame cleanly below SkyDropBanner!
		var hero_gpos69b := ring_gpos69b + Vector3(-3.4, 7.6, 7.6)
		lp_r69b.global_position = hero_gpos69b
		var to_ring69b := Vector3(ring_gpos69b.x - hero_gpos69b.x, 0.0, ring_gpos69b.z - hero_gpos69b.z).normalized()
		lp_r69b.set("velocity", to_ring69b * 12.5)
		lp_r69b.set("life_state", 0)
		lp_r69b.set("is_gliding", true)
		lp_r69b.call("_apply_glider_state_local", true)
		lp_r69b.set("_glider_unfurl_t", 1.0)
		var gvis69b: Node3D = lp_r69b.get("_glider_visual_node") as Node3D
		if is_instance_valid(gvis69b):
			gvis69b.visible = true
			gvis69b.scale = Vector3.ONE
			gvis69b.position = Vector3(0.0, 1.68, -0.16)
			gvis69b.rotation = Vector3(-0.08, 0.0, -0.06)
		lp_r69b.set("weapon_rarity", 3)
		lp_r69b.set("shards", 180)
		lp_r69b.set("overcharge", 48.0)
		lp_r69b.call("sync_inventory_now")
		lp_r69b.set_physics_process(false)
		lp_r69b.set_process(false)
		var vis_yaw69b: float = atan2(to_ring69b.x, to_ring69b.z)
		lp_r69b.set("_visual_yaw", vis_yaw69b)
		var vp69b: Node3D = lp_r69b.get("_visual_pivot") as Node3D
		if vp69b != null:
			vp69b.rotation.y = vis_yaw69b
			vp69b.rotation.x = 0.14
		var hn69b: Node3D = lp_r69b.get("_human_node") as Node3D
		if hn69b != null:
			_play_clip(hn69b, ["Jump_Idle", "HumanArmature|Jump", "Idle"], 0.12)
			lp_r69b.call("_apply_upper_body_procedural_pose", 0.016)

		if is_instance_valid(wb_r69b) and wb_r69b.has_method("_update_drop_zone_landing_rings"):
			wb_r69b.call("_update_drop_zone_landing_rings", 0.25)

		var cam69b := Camera3D.new()
		cam69b.name = "ShowcaseR69SkyDropCam"
		cam69b.fov = 68.0
		gw_r69b.add_child(cam69b)
		var back_dir69b := -to_ring69b
		var right_dir69b := Vector3(-to_ring69b.z, 0.0, to_ring69b.x).normalized()
		var cam69b_pos := hero_gpos69b + back_dir69b * 4.7 + right_dir69b * 1.45 + Vector3(0.0, 2.35, 0.0)
		var cam69b_tgt := (hero_gpos69b + Vector3(0.0, 0.90, 0.0)).lerp(ring_gpos69b + Vector3(0.0, 1.0, 0.0), 0.14)
		cam69b.look_at_from_position(cam69b_pos, cam69b_tgt, Vector3.UP)
		cam69b.make_current()

		var hud69b: Control = gw_r69b.get("hud") as Control
		if hud69b != null:
			var fvbox69b: Node = hud69b.get("_feed_vbox") as Node
			if is_instance_valid(fvbox69b):
				for fch69b in fvbox69b.get_children():
					fch69b.queue_free()
			if hud69b.get("_combat_popups") is Array:
				(hud69b.get("_combat_popups") as Array).clear()
			var fmg69b: Control = hud69b.get("_first_match_guide_panel") as Control
			if fmg69b != null:
				fmg69b.visible = false
			var zb69b: Control = hud69b.get("_zone_banner") as Control
			if is_instance_valid(zb69b):
				zb69b.visible = false
			hud69b.call("set_interaction_prompt", "")
			hud69b.call("refresh_player_stats", lp_r69b)
			hud69b.call("refresh_world_status")
			hud69b.call("_refresh_abilities_and_banners")
			hud69b.call("_update_weather_status_pill")
			hud69b.call("show_sky_drop_banner", "❄️ หมู่บ้านหิมะอัลไพน์ (Frostpeak)")
			for _f in range(10):
				await process_frame
			var sdb69b: Control = hud69b.find_child("SkyDropBanner", true, false) as Control
			if sdb69b != null:
				sdb69b.visible = true
				sdb69b.modulate = Color(1.0, 1.0, 1.0, 1.0)
			if is_instance_valid(zb69b):
				zb69b.visible = false
			var mm69b: Control = hud69b.get("_minimap") as Control
			if is_instance_valid(mm69b):
				mm69b.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r69_02 := root.get_texture().get_image()
		img_r69_02.save_png(r69_dir.path_join("r69_02_skydrop_glider_landing_ring.png"))
		img_r69_02.save_png(MODELS_DIR.path_join("r69_02_skydrop_glider_landing_ring.png"))
		print("[SHOWCASE] Saved ", r69_dir.path_join("r69_02_skydrop_glider_landing_ring.png"), " size=", img_r69_02.get_size())

	gw_r69b.queue_free()
	await process_frame
	await process_frame

	# 3. r69_03_explore_practice_sandbox_sunset.png (1920x1080): Live Explore Practice Sandbox in Live Sunset Mood
	#    showing PracticeSandboxPanel (expanded top-left), ★ Starforged Weapon, and Sparring Knight (888)
	#    sparring live at Crown Training Grounds (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "explore"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "valkyrie"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	if _cfg.has_method("set_preferred_drop_zone"):
		_cfg.call("set_preferred_drop_zone", "random", false)
	if _cfg.has_method("set_sky_drop_entry_enabled"):
		_cfg.call("set_sky_drop_entry_enabled", false, false)
	_net.start_solo(0)
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.world_seed = 77777

	var gw_r69c: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r69c)
	for _f in range(8):
		await process_frame

	var lp_r69c: Node3D = gw_r69c.get("local_player") as Node3D
	if gw_r69c.get("storm_zone") != null:
		(gw_r69c.get("storm_zone") as Node3D).visible = false
	for lbl_c69c in gw_r69c.find_children("*", "Label3D", true, false):
		if lbl_c69c is Label3D and "HOT ZONE" in (lbl_c69c as Label3D).text:
			(lbl_c69c as Label3D).visible = false

	if is_instance_valid(lp_r69c):
		gw_r69c.set_physics_process(false)
		gw_r69c.call("sandbox_cycle_time_of_day") # morning -> sunset live!
		var h_pos69c := Vector3(-7.6, float(_terrain_math.get_height(-7.6, 3.2)) + 0.04, 3.2)
		var b_pos69c := Vector3(-12.2, float(_terrain_math.get_height(-12.2, 0.2)) + 0.04, 0.2)
		lp_r69c.global_position = h_pos69c
		lp_r69c.set("velocity", Vector3.ZERO)
		lp_r69c.set("life_state", 0)
		lp_r69c.set("is_gliding", false)
		lp_r69c.set("weapon_rarity", 3)
		lp_r69c.set("ability_rarity", 3)
		lp_r69c.set("starforged_weapon", true)
		lp_r69c.set("shards", 840)
		lp_r69c.set("overcharge", 100.0)
		lp_r69c.call("_refresh_weapon_rarity_visuals")
		lp_r69c.call("_refresh_starforged_weapon_aura")
		lp_r69c.call("sync_inventory_now")
		lp_r69c.set_physics_process(false)
		lp_r69c.set_process(false)

		gw_r69c.call("sandbox_toggle_sparring_bot")
		var sbot69c: Node3D = (gw_r69c.get("combatants") as Dictionary).get(888) as Node3D
		if is_instance_valid(sbot69c):
			sbot69c.set_physics_process(false)
			sbot69c.set_process(false)
			sbot69c.set("life_state", 0)
			sbot69c.set("hp", 1320.0)
			sbot69c.set("armor", 640.0)
			sbot69c.global_position = b_pos69c
			var to_hero69c := Vector3(h_pos69c.x - b_pos69c.x, 0.0, h_pos69c.z - b_pos69c.z).normalized()
			var byaw69c: float = atan2(to_hero69c.x, to_hero69c.z)
			sbot69c.set("_visual_yaw", byaw69c)
			var bvp69c: Node3D = sbot69c.get("_visual_pivot") as Node3D
			if bvp69c != null:
				bvp69c.rotation.y = byaw69c
			sbot69c.call("_refresh_state_visuals")
			var bhn69c: Node3D = sbot69c.get("_human_node") as Node3D
			if bhn69c != null:
				_play_clip(bhn69c, ["Idle_Axe", "Idle"], 0.14)

		var to_bot69c := Vector3(b_pos69c.x - h_pos69c.x, 0.0, b_pos69c.z - h_pos69c.z).normalized()
		var hyaw69c: float = atan2(to_bot69c.x, to_bot69c.z)
		lp_r69c.set("_visual_yaw", hyaw69c)
		var vp69c: Node3D = lp_r69c.get("_visual_pivot") as Node3D
		if vp69c != null:
			vp69c.rotation.y = hyaw69c
		var hn69c: Node3D = lp_r69c.get("_human_node") as Node3D
		if hn69c != null:
			_skin_applier.swap_weapon_model_tier(hn69c, "warrior", 3)
			_play_clip(hn69c, ["Idle_Axe", "Idle"], 0.20)
			lp_r69c.call("_apply_upper_body_procedural_pose", 0.016)
		var cam_yaw69c: float = atan2(-to_bot69c.x, -to_bot69c.z) + 0.10
		lp_r69c.call("reset_camera_to_self")
		lp_r69c.set("_cam_yaw", cam_yaw69c)
		lp_r69c.set("_aim_yaw", cam_yaw69c)
		lp_r69c.set("_cam_pitch", -0.10)
		var cpiv69c: Node3D = lp_r69c.get("_cam_pivot") as Node3D
		var sarm69c: Node3D = lp_r69c.get("_spring_arm") as Node3D
		var cam69c: Camera3D = lp_r69c.get("_camera") as Camera3D
		if cpiv69c != null and sarm69c != null and cam69c != null:
			cpiv69c.position = Vector3(0.0, 1.58, 0.0)
			cpiv69c.rotation = Vector3(-0.10, cam_yaw69c, 0.0)
			sarm69c.position = Vector3(0.68, 0.24, 0.0)
			sarm69c.set("spring_length", 3.85)
			cam69c.position = Vector3(0.0, 0.0, 3.85)
			cam69c.fov = 72.0
			cam69c.make_current()

		var hud69c: Control = gw_r69c.get("hud") as Control
		if hud69c != null:
			var fvbox69c: Node = hud69c.get("_feed_vbox") as Node
			if is_instance_valid(fvbox69c):
				for fch69c in fvbox69c.get_children():
					fch69c.queue_free()
			if hud69c.get("_combat_popups") is Array:
				(hud69c.get("_combat_popups") as Array).clear()
			var fmg69c: Control = hud69c.get("_first_match_guide_panel") as Control
			if fmg69c != null:
				fmg69c.visible = false
			var zb69c: Control = hud69c.get("_zone_banner") as Control
			if is_instance_valid(zb69c):
				zb69c.visible = false
			hud69c.call("set_interaction_prompt", "")
			hud69c.call("set_sandbox_panel_collapsed", false)
			hud69c.call("refresh_player_stats", lp_r69c)
			hud69c.call("refresh_world_status")
			hud69c.call("_refresh_abilities_and_banners")
			hud69c.call("_update_practice_sandbox_panel")
			if is_instance_valid(sbot69c):
				hud69c.call("show_target_health_preview", sbot69c, 195.0, true)
			hud69c.call("show_training_dps_hit", 285.0, 195.0, true, false)
			for _f in range(10):
				await process_frame
			if is_instance_valid(zb69c):
				zb69c.visible = false
			var mm69c: Control = hud69c.get("_minimap") as Control
			if is_instance_valid(mm69c):
				mm69c.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r69_03 := root.get_texture().get_image()
		img_r69_03.save_png(r69_dir.path_join("r69_03_explore_practice_sandbox_sunset.png"))
		img_r69_03.save_png(MODELS_DIR.path_join("r69_03_explore_practice_sandbox_sunset.png"))
		print("[SHOWCASE] Saved ", r69_dir.path_join("r69_03_explore_practice_sandbox_sunset.png"), " size=", img_r69_03.get_size())

	gw_r69c.queue_free()
	await process_frame
	await process_frame

	# 4. r69_04_duel_1v1_match_point_scoreboard.png (1920x1080): Live 1v1 Duel Arena Match Point (1 - 1)
	#    showcasing DuelScoreboardPanel ("⚔️ DUEL R3 • Hero [ 1 ] — [ 1 ] Rival • 🔥 MATCH POINT!")
	#    facing off against the 1v1 opponent (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.player_name = "Hero"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "kiki_courier"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "kiki_red_bow"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(1)
	_cfg.match_mode = "duel_1v1"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777

	var gw_r69d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r69d)
	for _f in range(8):
		await process_frame

	var lp_r69d: Node3D = gw_r69d.get("local_player") as Node3D
	var combatants_r69d: Dictionary = gw_r69d.get("combatants") as Dictionary
	var rv_r69d: Node3D = combatants_r69d.get(100) as Node3D
	if is_instance_valid(lp_r69d):
		gw_r69d.set_physics_process(false)
		gw_r69d.set("duel_round", 3)
		gw_r69d.set("duel_scores", {1: 1, 2: 1})
		var h_pos69d := Vector3(-4.0, float(_terrain_math.get_height(-4.0, 23.5)) + 0.04, 23.5)
		var r_pos69d := Vector3(3.2, float(_terrain_math.get_height(3.2, 18.5)) + 0.04, 18.5)

		if is_instance_valid(rv_r69d):
			rv_r69d.set_physics_process(false)
			rv_r69d.set_process(false)
			rv_r69d.set("team_id", 2)
			rv_r69d.set("display_name", "Rival")
			rv_r69d.set("life_state", 0)
			rv_r69d.set("class_id", "assassin")
			rv_r69d.set("weapon_rarity", 3)
			rv_r69d.set("starforged_weapon", true)
			rv_r69d.set("hp", 1400.0)
			rv_r69d.set("armor", 720.0)
			rv_r69d.global_position = r_pos69d
			var to_h69d := Vector3(h_pos69d.x - r_pos69d.x, 0.0, h_pos69d.z - r_pos69d.z).normalized()
			var ryaw69d: float = atan2(to_h69d.x, to_h69d.z)
			rv_r69d.set("_visual_yaw", ryaw69d)
			var rvp69d: Node3D = rv_r69d.get("_visual_pivot") as Node3D
			if rvp69d != null:
				rvp69d.rotation.y = ryaw69d
			rv_r69d.call("_refresh_state_visuals")
			var nl69d: Label3D = rv_r69d.get("_name_label") as Label3D
			if is_instance_valid(nl69d):
				nl69d.text = "Rival"
			var rhn69d: Node3D = rv_r69d.get("_human_node") as Node3D
			if rhn69d != null:
				_play_clip(rhn69d, ["Idle_Axe", "Idle"], 0.14)

		lp_r69d.global_position = h_pos69d
		lp_r69d.set("velocity", Vector3.ZERO)
		lp_r69d.set("life_state", 0)
		lp_r69d.set("is_gliding", false)
		lp_r69d.set("weapon_rarity", 3)
		lp_r69d.set("ability_rarity", 3)
		lp_r69d.set("starforged_weapon", true)
		lp_r69d.set("hp", 1550.0)
		lp_r69d.set("armor", 800.0)
		lp_r69d.set("overcharge", 75.0)
		lp_r69d.call("_refresh_weapon_rarity_visuals")
		lp_r69d.call("_refresh_starforged_weapon_aura")
		lp_r69d.call("sync_inventory_now")
		lp_r69d.set_physics_process(false)
		lp_r69d.set_process(false)

		var to_r69d := Vector3(r_pos69d.x - h_pos69d.x, 0.0, r_pos69d.z - h_pos69d.z).normalized()
		var hyaw69d: float = atan2(to_r69d.x, to_r69d.z)
		lp_r69d.set("_visual_yaw", hyaw69d)
		var vp69d: Node3D = lp_r69d.get("_visual_pivot") as Node3D
		if vp69d != null:
			vp69d.rotation.y = hyaw69d
		var hn69d: Node3D = lp_r69d.get("_human_node") as Node3D
		if hn69d != null:
			_skin_applier.swap_weapon_model_tier(hn69d, "mage", 3)
			_play_clip(hn69d, ["Idle_Staff", "Idle"], 0.16)
			lp_r69d.call("_apply_upper_body_procedural_pose", 0.016)
		var cam_yaw69d: float = atan2(-to_r69d.x, -to_r69d.z) + 0.10
		lp_r69d.call("reset_camera_to_self")
		lp_r69d.set("_cam_yaw", cam_yaw69d)
		lp_r69d.set("_aim_yaw", cam_yaw69d)
		lp_r69d.set("_cam_pitch", -0.10)
		var cpiv69d: Node3D = lp_r69d.get("_cam_pivot") as Node3D
		var sarm69d: Node3D = lp_r69d.get("_spring_arm") as Node3D
		var cam69d: Camera3D = lp_r69d.get("_camera") as Camera3D
		if cpiv69d != null and sarm69d != null and cam69d != null:
			cpiv69d.position = Vector3(0.0, 1.56, 0.0)
			cpiv69d.rotation = Vector3(-0.10, cam_yaw69d, 0.0)
			sarm69d.position = Vector3(0.55, 0.22, 0.0)
			sarm69d.set("spring_length", 3.85)
			cam69d.position = Vector3(0.0, 0.0, 3.85)
			cam69d.fov = 72.0
			cam69d.make_current()

		var hud69d: Control = gw_r69d.get("hud") as Control
		if hud69d != null:
			var fvbox69d: Node = hud69d.get("_feed_vbox") as Node
			if is_instance_valid(fvbox69d):
				for fch69d in fvbox69d.get_children():
					fch69d.queue_free()
			if hud69d.get("_combat_popups") is Array:
				(hud69d.get("_combat_popups") as Array).clear()
			var fmg69d: Control = hud69d.get("_first_match_guide_panel") as Control
			if fmg69d != null:
				fmg69d.visible = false
			var zb69d: Control = hud69d.get("_zone_banner") as Control
			if is_instance_valid(zb69d):
				zb69d.visible = false
			var db69d: Control = hud69d.find_child("DuelRoundBanner", true, false) as Control
			if is_instance_valid(db69d):
				db69d.visible = false
			hud69d.call("set_interaction_prompt", "")
			hud69d.call("refresh_player_stats", lp_r69d)
			hud69d.call("refresh_world_status")
			hud69d.call("_refresh_abilities_and_banners")
			hud69d.call("_update_duel_scoreboard_panel")
			if is_instance_valid(rv_r69d):
				hud69d.call("show_target_health_preview", rv_r69d, 145.0, false)
			for _f in range(10):
				await process_frame
			if is_instance_valid(zb69d):
				zb69d.visible = false
			if is_instance_valid(db69d):
				db69d.visible = false
			hud69d.call("_update_duel_scoreboard_panel")
			hud69d.call("_layout_target_preview_panel")
			var mm69d: Control = hud69d.get("_minimap") as Control
			if is_instance_valid(mm69d):
				mm69d.queue_redraw()
		await process_frame
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r69_04 := root.get_texture().get_image()
		img_r69_04.save_png(r69_dir.path_join("r69_04_duel_1v1_match_point_scoreboard.png"))
		img_r69_04.save_png(MODELS_DIR.path_join("r69_04_duel_1v1_match_point_scoreboard.png"))
		print("[SHOWCASE] Saved ", r69_dir.path_join("r69_04_duel_1v1_match_point_scoreboard.png"), " size=", img_r69_04.get_size())

	gw_r69d.queue_free()
	await process_frame


func _capture_r70_showcase_1080() -> void:
	var r70_dir := OUT_DIR.path_join("r70")
	DirAccess.make_dir_recursive_absolute(r70_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	root.size = Vector2i(1920, 1080)
	for _i in range(4):
		await process_frame

	# 1. r70_01_pony_hoof_kick_road_gallop.png (1920x1080): Live Mounted Dwarf Pony on Ghibli Stone Road
	#    executing Pony Hoof-Kick (MountHoofKickFX + MountRoadDustFX, NULL_MAT=0) with upgraded FormActionBanner!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.player_name = "Hero"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_mount_skin = "sky_armada_pegasus"
	_cfg.selected_mount_hair = "sky_braids"
	if _cfg.has_method("set_preferred_drop_zone"):
		_cfg.call("set_preferred_drop_zone", "random", false)
	if _cfg.has_method("set_sky_drop_entry_enabled"):
		_cfg.call("set_sky_drop_entry_enabled", false, false)
	_net.start_solo(4)
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777

	var gw_r70a: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r70a)
	for _f in range(8):
		await process_frame

	var lp_r70a: Node3D = gw_r70a.get("local_player") as Node3D
	var combatants_r70a: Dictionary = gw_r70a.get("combatants") as Dictionary
	var eb_r70a: Node3D = combatants_r70a.get(101) as Node3D
	if gw_r70a.get("storm_zone") != null:
		(gw_r70a.get("storm_zone") as Node3D).visible = false
	for lbl_c70a in gw_r70a.find_children("*", "Label3D", true, false):
		if lbl_c70a is Label3D and "HOT ZONE" in (lbl_c70a as Label3D).text:
			(lbl_c70a as Label3D).visible = false

	if is_instance_valid(lp_r70a):
		gw_r70a.set_physics_process(false)
		for cid_70a in combatants_r70a.keys():
			var cb70a: Node3D = combatants_r70a[cid_70a] as Node3D
			if is_instance_valid(cb70a) and cb70a != lp_r70a and cb70a != eb_r70a:
				cb70a.global_position = Vector3(-340.0, float(_terrain_math.get_height(-340.0, -340.0)) + 0.1, -340.0)
				cb70a.set_physics_process(false)

		# Scenic open cobblestone/sandstone road spot clear of nearby Zipline/Shrine signs
		var road_pos70a := Vector3(54.0, float(_terrain_math.get_height(54.0, 4.70)) + 0.05, 4.70)
		var tgt_pos70a := Vector3(56.6, float(_terrain_math.get_height(56.6, 4.92)) + 0.05, 4.92)
		lp_r70a.global_position = road_pos70a
		lp_r70a.set("velocity", Vector3.ZERO)
		lp_r70a.set("is_gliding", false)
		lp_r70a.set("weapon_rarity", 3)
		lp_r70a.set("starforged_weapon", true)
		lp_r70a.set("hp", 1360.0)
		lp_r70a.set("armor", 920.0)
		lp_r70a.set("shards", 260)
		lp_r70a.set("overcharge", 72.0)
		lp_r70a.set("mount_hoof_kick_cd", 0.0)
		lp_r70a.set("mount_spur_cd", 0.0)
		lp_r70a.set("mount_vault_cd", 0.0)
		lp_r70a.call("_set_mount_authority", true)
		lp_r70a.set("is_mount_on_road", true)
		lp_r70a.set("mount_spur_timer", 1.2)
		lp_r70a.call("sync_inventory_now")

		var to_tgt70a := Vector3(tgt_pos70a.x - road_pos70a.x, 0.0, tgt_pos70a.z - road_pos70a.z).normalized()
		var kick_cam_yaw70a: float = atan2(-to_tgt70a.x, -to_tgt70a.z)
		var vis_yaw70a: float = atan2(to_tgt70a.x, to_tgt70a.z)
		lp_r70a.set("_visual_yaw", vis_yaw70a)
		var vp70a: Node3D = lp_r70a.get("_visual_pivot") as Node3D
		if vp70a != null:
			vp70a.rotation.y = vis_yaw70a
		var hanim70a: AnimationPlayer = lp_r70a.get("_horse_anim") as AnimationPlayer
		if hanim70a != null and hanim70a.has_animation("AnimalArmature|Gallop"):
			hanim70a.play("AnimalArmature|Gallop")
			hanim70a.advance(0.18)

		if is_instance_valid(eb_r70a):
			eb_r70a.set_physics_process(false)
			eb_r70a.set_process(false)
			eb_r70a.set("team_id", 101)
			eb_r70a.set("life_state", 0)
			eb_r70a.set("class_id", "warrior")
			eb_r70a.set("hp", 1180.0)
			eb_r70a.set("armor", 420.0)
			eb_r70a.global_position = tgt_pos70a
			eb_r70a.set("primed_element", "ember")
			eb_r70a.set("primed_element_timer", 5.0)
			eb_r70a.set("_elemental_reaction_cd", 0.0)
			var to_h70a := -to_tgt70a
			var eyaw70a: float = atan2(to_h70a.x, to_h70a.z)
			eb_r70a.set("_visual_yaw", eyaw70a)
			var evp70a: Node3D = eb_r70a.get("_visual_pivot") as Node3D
			if evp70a != null:
				evp70a.rotation.y = eyaw70a
			eb_r70a.call("_refresh_state_visuals")
			var ehn70a: Node3D = eb_r70a.get("_human_node") as Node3D
			if ehn70a != null:
				_play_clip(ehn70a, ["Idle_Axe", "Idle"], 0.14)

		lp_r70a.set_physics_process(false)
		lp_r70a.set_process(false)

		# Oblique 3/4 side view showing full Dwarf Pony + Rider + Stone Road + Hoof-Kick FX + Rear Road Dust FX + Rival
		var cam70a_yaw: float = kick_cam_yaw70a + 1.06
		lp_r70a.call("reset_camera_to_self")
		lp_r70a.set("_cam_yaw", cam70a_yaw)
		lp_r70a.set("_aim_yaw", cam70a_yaw)
		lp_r70a.set("_cam_pitch", -0.18)
		var cpiv70a: Node3D = lp_r70a.get("_cam_pivot") as Node3D
		var sarm70a: Node3D = lp_r70a.get("_spring_arm") as Node3D
		var cam70a: Camera3D = lp_r70a.get("_camera") as Camera3D
		if cpiv70a != null and sarm70a != null and cam70a != null:
			cpiv70a.position = Vector3(0.0, 1.55, 0.0)
			cpiv70a.rotation = Vector3(-0.18, cam70a_yaw, 0.0)
			sarm70a.position = Vector3(0.18, 0.25, 0.0)
			sarm70a.set("spring_length", 5.20)
			cam70a.position = Vector3(0.0, 0.0, 5.20)
			cam70a.fov = 70.0
			cam70a.make_current()

		var hud70a: Control = gw_r70a.get("hud") as Control
		if hud70a != null:
			var fvbox70a: Node = hud70a.get("_feed_vbox") as Node
			if is_instance_valid(fvbox70a):
				for fch70a in fvbox70a.get_children():
					fch70a.queue_free()
			if hud70a.get("_combat_popups") is Array:
				(hud70a.get("_combat_popups") as Array).clear()
			var fmg70a: Control = hud70a.get("_first_match_guide_panel") as Control
			if fmg70a != null:
				fmg70a.visible = false
			var zb70a: Control = hud70a.get("_zone_banner") as Control
			if is_instance_valid(zb70a):
				zb70a.visible = false
			hud70a.call("set_interaction_prompt", "")

		# Trigger live Hoof-Kick + Road Dust FX right before capture (1 extra dust puff right behind rear hooves!)
		lp_r70a.call("try_mount_hoof_kick", kick_cam_yaw70a)
		lp_r70a.call("_spawn_mount_road_dust_local", road_pos70a - to_tgt70a * 0.95)
		lp_r70a.call("_spawn_mount_road_dust_local", road_pos70a - to_tgt70a * 1.45)
		lp_r70a.set("is_mount_on_road", true)
		lp_r70a.set("mount_hoof_kick_cd", 0.0)
		lp_r70a.set("mount_spur_cd", 0.0)
		lp_r70a.set("mount_vault_cd", 0.0)
		lp_r70a.set("mount_spur_timer", 0.0)
		if hud70a != null:
			hud70a.call("refresh_player_stats", lp_r70a)
			hud70a.call("refresh_world_status")
			hud70a.call("_refresh_abilities_and_banners")
			if is_instance_valid(eb_r70a):
				hud70a.call("show_target_health_preview", eb_r70a, 95.0, false)
			for _f in range(3):
				await process_frame
			var zb70a2: Control = hud70a.get("_zone_banner") as Control
			if is_instance_valid(zb70a2):
				zb70a2.visible = false
			hud70a.call("_layout_target_preview_panel")
			var mm70a: Control = hud70a.get("_minimap") as Control
			if is_instance_valid(mm70a):
				mm70a.queue_redraw()
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r70_01 := root.get_texture().get_image()
		img_r70_01.save_png(r70_dir.path_join("r70_01_pony_hoof_kick_road_gallop.png"))
		img_r70_01.save_png(MODELS_DIR.path_join("r70_01_pony_hoof_kick_road_gallop.png"))
		print("[SHOWCASE] Saved ", r70_dir.path_join("r70_01_pony_hoof_kick_road_gallop.png"), " size=", img_r70_01.get_size())

	gw_r70a.queue_free()
	await process_frame
	await process_frame

	# 2. r70_02_saddle_vault_ambush_strike.png (1920x1080): Live Saddle-Vault Empowered Ambush + 6-Biome Explorer Milestone
	#    showing vault jump off the pony with crisp Saddle-Vault +12% & 6-Biome Explorer milestone popups (0 HUD overlap!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = false
	_cfg.player_name = "Hero"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "valkyrie"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_mount_skin = "royal_chestnut"
	_cfg.selected_mount_hair = "outfit_default"
	_net.start_solo(4)
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777

	var gw_r70b: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r70b)
	for _f in range(8):
		await process_frame

	var lp_r70b: Node3D = gw_r70b.get("local_player") as Node3D
	var combatants_r70b: Dictionary = gw_r70b.get("combatants") as Dictionary
	var eb_r70b: Node3D = combatants_r70b.get(101) as Node3D
	if gw_r70b.get("storm_zone") != null:
		(gw_r70b.get("storm_zone") as Node3D).visible = false
	for lbl_c70b in gw_r70b.find_children("*", "Label3D", true, false):
		if lbl_c70b is Label3D and "HOT ZONE" in (lbl_c70b as Label3D).text:
			(lbl_c70b as Label3D).visible = false

	if is_instance_valid(lp_r70b):
		gw_r70b.set_physics_process(false)
		for cid_70b in combatants_r70b.keys():
			var cb70b: Node3D = combatants_r70b[cid_70b] as Node3D
			if is_instance_valid(cb70b) and cb70b != lp_r70b and cb70b != eb_r70b:
				cb70b.global_position = Vector3(-340.0, float(_terrain_math.get_height(-340.0, -340.0)) + 0.1, -340.0)
				cb70b.set_physics_process(false)

		var launch_pos70b := Vector3(54.0, float(_terrain_math.get_height(54.0, 4.70)) + 0.05, 4.70)
		var target_pos70b := Vector3(61.5, float(_terrain_math.get_height(61.5, 5.35)) + 0.05, 5.35)
		var dir_b70 := Vector3(target_pos70b.x - launch_pos70b.x, 0.0, target_pos70b.z - launch_pos70b.z).normalized()
		var hyaw70b: float = atan2(dir_b70.x, dir_b70.z)

		lp_r70b.global_position = launch_pos70b
		lp_r70b.set("velocity", Vector3.ZERO)
		lp_r70b.set("is_gliding", false)
		lp_r70b.set("weapon_rarity", 3)
		lp_r70b.set("starforged_weapon", true)
		lp_r70b.set("shards", 180)
		lp_r70b.set("overcharge", 70.0)
		lp_r70b.set("armor", 720.0)
		lp_r70b.call("_set_mount_authority", true)
		lp_r70b.set("_visual_yaw", hyaw70b)
		lp_r70b.set("mount_vault_cd", 0.0)

		if is_instance_valid(eb_r70b):
			eb_r70b.set_physics_process(false)
			eb_r70b.set_process(false)
			eb_r70b.set("team_id", 101)
			eb_r70b.set("life_state", 0)
			eb_r70b.set("class_id", "assassin")
			eb_r70b.set("hp", 1250.0)
			eb_r70b.set("armor", 500.0)
			eb_r70b.global_position = target_pos70b
			var eyaw70b: float = atan2(-dir_b70.x, -dir_b70.z)
			eb_r70b.set("_visual_yaw", eyaw70b)
			var evp70b: Node3D = eb_r70b.get("_visual_pivot") as Node3D
			if evp70b != null:
				evp70b.rotation.y = eyaw70b
			eb_r70b.call("_refresh_state_visuals")

		# Place decorative Dwarf Pony cleanly at launch_pos70b (slightly behind/below hero leap) so zero lens clipping!
		var pony_scene70b: PackedScene = load("res://assets/models/mounts/Horse_White.glb") as PackedScene
		var pony_vis70b: Node3D = pony_scene70b.instantiate() as Node3D if pony_scene70b != null else null
		if pony_vis70b != null:
			pony_vis70b.name = "ShowcaseVaultPony"
			pony_vis70b.scale = Vector3.ONE * 0.48
			pony_vis70b.position = launch_pos70b
			pony_vis70b.rotation.y = hyaw70b
			_skin_applier.equip_warhorse_armor(pony_vis70b, "valkyrie", "royal_chestnut", "outfit_default")
			gw_r70b.add_child(pony_vis70b)
			_play_clip(pony_vis70b, ["AnimalArmature|Gallop", "AnimalArmature|Idle"], 0.14)

		var hud70b: Control = gw_r70b.get("hud") as Control
		if hud70b != null:
			var fvbox70b: Node = hud70b.get("_feed_vbox") as Node
			if is_instance_valid(fvbox70b):
				for fch70b in fvbox70b.get_children():
					fch70b.queue_free()
			var fmg70b: Control = hud70b.get("_first_match_guide_panel") as Control
			if fmg70b != null:
				fmg70b.visible = false
			var zb70b: Control = hud70b.get("_zone_banner") as Control
			if is_instance_valid(zb70b):
				zb70b.visible = false
			hud70b.call("set_interaction_prompt", "")

		# Visit first 5 biomes, clear popups, then trigger Saddle-Vault + 6th Biome Explorer milestone!
		for bid70b in ["meadows", "alpine_snow", "sunstone_autumn", "desert_oasis", "ancient_forest"]:
			gw_r70b.call("record_biome_visit", lp_r70b, bid70b)
		if hud70b != null and hud70b.get("_combat_popups") is Array:
			(hud70b.get("_combat_popups") as Array).clear()

		lp_r70b.call("try_mount_dismount_vault")
		gw_r70b.call("record_biome_visit", lp_r70b, "volcanic_caldera")

		# Pose hero mid-vault leap ahead and above the pony with Starforged axe raised!
		lp_r70b.global_position = launch_pos70b + dir_b70 * 2.15 + Vector3(0.0, 2.05, 0.0)
		lp_r70b.set_physics_process(false)
		lp_r70b.set_process(false)
		var vp70b: Node3D = lp_r70b.get("_visual_pivot") as Node3D
		if vp70b != null:
			vp70b.rotation.y = hyaw70b
			vp70b.rotation.x = 0.10
		var hn70b: Node3D = lp_r70b.get("_human_node") as Node3D
		if hn70b != null:
			_skin_applier.swap_weapon_model_tier(hn70b, "warrior", 3)
			_play_clip(hn70b, ["Jump_Idle", "HumanArmature|Jump"], 0.16)
			lp_r70b.call("_apply_upper_body_procedural_pose", 0.016)
		lp_r70b.call("_refresh_weapon_rarity_visuals")
		lp_r70b.call("_refresh_starforged_weapon_aura")

		# Dedicated oblique side-3/4 showcase camera framing pony + launch ring + airborne hero + target cleanly!
		var side_b70 := Vector3(-dir_b70.z, 0.0, dir_b70.x).normalized()
		var cam70b := Camera3D.new()
		cam70b.name = "ShowcaseR70VaultCam"
		cam70b.fov = 68.0
		gw_r70b.add_child(cam70b)
		var cam70b_pos := launch_pos70b - dir_b70 * 2.45 + side_b70 * 4.85 + Vector3(0.0, 2.95, 0.0)
		var cam70b_tgt := launch_pos70b + dir_b70 * 1.95 + Vector3(0.0, 1.45, 0.0)
		cam70b.look_at_from_position(cam70b_pos, cam70b_tgt, Vector3.UP)
		cam70b.make_current()

		if hud70b != null:
			hud70b.call("refresh_player_stats", lp_r70b)
			hud70b.call("refresh_world_status")
			hud70b.call("_refresh_abilities_and_banners")
			if is_instance_valid(eb_r70b):
				hud70b.call("show_target_health_preview", eb_r70b, 0.0, false)
			for _f in range(3):
				await process_frame
			var zb70b2: Control = hud70b.get("_zone_banner") as Control
			if is_instance_valid(zb70b2):
				zb70b2.visible = false
			hud70b.call("_layout_target_preview_panel")
			var ch70b: Control = hud70b.get("_crosshair") as Control
			if ch70b != null:
				ch70b.queue_redraw()
			var mm70b: Control = hud70b.get("_minimap") as Control
			if is_instance_valid(mm70b):
				mm70b.queue_redraw()
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r70_02 := root.get_texture().get_image()
		img_r70_02.save_png(r70_dir.path_join("r70_02_saddle_vault_ambush_strike.png"))
		img_r70_02.save_png(MODELS_DIR.path_join("r70_02_saddle_vault_ambush_strike.png"))
		print("[SHOWCASE] Saved ", r70_dir.path_join("r70_02_saddle_vault_ambush_strike.png"), " size=", img_r70_02.get_size())

	gw_r70b.queue_free()
	await process_frame
	await process_frame

	# 3. r70_03_fullmap_6biome_conquest_sidebar.png (1920x1080): Live Full Map [M] showing upgraded
	#    MapTacticalSidebar with 🧭 สำรวจ 6 ไบโอม (6/6) golden badges + live ✨ ธาตุ • ⚡ หลบ • 🛡️ เจาะ • 🐴 Xm stats strip (0 clipping/overflow!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 77777
	_cfg.solo_duo_partner = true
	_cfg.player_name = "Hero"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_net.start_solo(4)

	var gw_r70c: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_r70c)
	for _f in range(8):
		await process_frame

	var lp_r70c: Node3D = gw_r70c.get("local_player") as Node3D
	var hud70c: Control = gw_r70c.get("hud") as Control
	var wb_r70c: Node = gw_r70c.get("world_builder") as Node
	if is_instance_valid(lp_r70c) and hud70c != null and wb_r70c != null:
		gw_r70c.set_physics_process(false)
		lp_r70c.set_physics_process(false)
		lp_r70c.set_process(false)
		lp_r70c.global_position = Vector3(-115.0, float(_terrain_math.get_height(-115.0, 95.0)) + 0.05, 95.0)
		lp_r70c.call("reset_camera_to_self")
		var cam70c: Camera3D = lp_r70c.get("_camera") as Camera3D
		if cam70c != null:
			cam70c.make_current()

		for bid70c in ["meadows", "alpine_snow", "sunstone_autumn", "desert_oasis", "ancient_forest", "volcanic_caldera"]:
			gw_r70c.call("record_biome_visit", lp_r70c, bid70c)
		lp_r70c.set("elemental_reactions_triggered", 5)
		lp_r70c.set("perfect_dodges_count", 3)
		lp_r70c.set("armor_breaks_inflicted", 4)
		lp_r70c.set("mount_distance_traveled_m", 428.0)
		lp_r70c.set("kills", 4)
		lp_r70c.set("damage_dealt", 1850.0)

		var sz70c: Node = gw_r70c.get("storm_zone") as Node
		if sz70c != null:
			sz70c.set("center", Vector2(0.0, 0.0))
			sz70c.set("current_radius", 340.0)
			sz70c.set("next_center", Vector2(15.0, -25.0))
			sz70c.set("next_radius", 160.0)

		var fm70c: Control = hud70c.get("_full_map") as Control
		var lp_eid70c: int = int(lp_r70c.get("entity_id"))
		var lp_tid70c: int = int(lp_r70c.get("team_id"))
		var lp_name70c: String = String(lp_r70c.get("display_name"))
		gw_r70c.call("clear_team_pings", lp_tid70c)
		var forges70c: Array = wb_r70c.get("forges") as Array
		var fg_70c: Node3D = forges70c[2] as Node3D if forges70c.size() > 2 else (forges70c[0] as Node3D if not forges70c.is_empty() else null)
		if is_instance_valid(fg_70c) and fm70c != null:
			var f_xz70c := Vector2(fg_70c.global_position.x, fg_70c.global_position.z)
			var f_pt70c: String = String(fm70c.call("resolve_map_ping_type_at_world", f_xz70c))
			gw_r70c.call("request_ping", lp_eid70c, lp_tid70c, fg_70c.global_position, lp_name70c, f_pt70c)

		hud70c.call("refresh_player_stats", lp_r70c)
		hud70c.call("refresh_world_status")
		hud70c.call("set_map_open", true)
		hud70c.call("_refresh_map_biome_progress_card")
		if fm70c != null:
			fm70c.queue_redraw()
		for _f in range(6):
			await process_frame
		var zb70c: Control = hud70c.get("_zone_banner") as Control
		if is_instance_valid(zb70c):
			zb70c.visible = false
		var fmg70c: Control = hud70c.get("_first_match_guide_panel") as Control
		if is_instance_valid(fmg70c):
			fmg70c.visible = false
		await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img_r70_03 := root.get_texture().get_image()
		img_r70_03.save_png(r70_dir.path_join("r70_03_fullmap_6biome_conquest_sidebar.png"))
		img_r70_03.save_png(MODELS_DIR.path_join("r70_03_fullmap_6biome_conquest_sidebar.png"))
		print("[SHOWCASE] Saved ", r70_dir.path_join("r70_03_fullmap_6biome_conquest_sidebar.png"), " size=", img_r70_03.get_size())

	gw_r70c.queue_free()
	await process_frame
	await process_frame

	# 4. r70_04_lobby_lan2p_ready_ping_ui.png (1920x1080): Live Main Menu Tab 3 ("🌐 LAN 2P")
	#    showing Host IP Card (📋 คัดลอก IP) + LanReadyCheckCard (✅ พร้อมลุย! (Ready) + 🟢 โฮสต์ (0ms) Ping Badge + ready checkmarks)
	#    alongside our 3D podium (0 clipping/overflow!).
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.solo_duo_partner = true
	_cfg.player_name = "Hero"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_cfg.selected_chicken_skin = "blue_royal"
	_cfg.selected_chicken_hat = "crown"
	_cfg.selected_mount_skin = "royal_chestnut"

	var mm_r70: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm_r70)
	for _f in range(8):
		await process_frame
	mm_r70.call("select_lobby_tab", "lan", false)
	mm_r70.call("_on_host_clicked")
	var net_players70: Dictionary = _net.get("players") as Dictionary
	net_players70[2] = {
		"name": "Partner",
		"class_id": "mage",
		"gender": "female",
		"outfit_id": "kiki_sky_star_witch",
		"skin_id": "royal_azure",
		"back_acc_id": "none",
		"headgear_id": "starlight_witch_hat",
		"hero_hair_id": "outfit_default",
		"hero_hair_color_id": "outfit_default",
		"chicken_skin": "sakura_chick",
		"chicken_hat": "ribbon_bow",
		"chicken_outfit": "none",
		"mount_skin": "sky_armada_pegasus",
		"mount_hair": "sky_braids",
		"team_id": 1,
		"ready": true
	}
	_net.call("set_local_ready", true)
	mm_r70.call("_on_lobby_updated")
	mm_r70.call("_refresh_lan_ready_and_ping_ui")
	for _f in range(4):
		await process_frame
	var rdy_btn70d: Node = mm_r70.find_child("LanReadyBtn", true, false)
	if rdy_btn70d != null:
		var scr_p70d: Node = rdy_btn70d.get_parent()
		while scr_p70d != null and not (scr_p70d is ScrollContainer):
			scr_p70d = scr_p70d.get_parent()
		if scr_p70d is ScrollContainer:
			(scr_p70d as ScrollContainer).scroll_vertical = 0
	for _f in range(4):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img_r70_04 := root.get_texture().get_image()
	img_r70_04.save_png(r70_dir.path_join("r70_04_lobby_lan2p_ready_ping_ui.png"))
	img_r70_04.save_png(MODELS_DIR.path_join("r70_04_lobby_lan2p_ready_ping_ui.png"))
	print("[SHOWCASE] Saved ", r70_dir.path_join("r70_04_lobby_lan2p_ready_ping_ui.png"), " size=", img_r70_04.get_size())

	_net.call("leave_game")
	mm_r70.queue_free()
	await process_frame


func _capture_r80_showcase_1080() -> void:
	var r80_dir: String = OUT_DIR.path_join("r80")
	DirAccess.make_dir_recursive_absolute(r80_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# -------------------------------------------------------------------------
	# SHOT 0: r80_00_river_bridge_waterwheel_scale_angle_fix.png
	# Exact riverbank camera angle reproducing the user's screenshot:
	# Hero standing on the sunny riverbank looking across perpendicular StoneArchBridge_1 & rebuilt WaterwheelMill_1!
	# -------------------------------------------------------------------------
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "explore"
	_cfg.world_seed = 20261215
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "ranger_beret"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "honey_blonde"
	_cfg.colorblind_mode = "normal"
	_cfg.ui_language = "th"
	_cfg.show_perf_hud = false
	_net.start_solo(0)

	var gw0: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw0)
	for _f in range(10):
		await process_frame

	var lp0: Node3D = gw0.local_player as Node3D
	var wb0: Node = gw0.world_builder
	if is_instance_valid(lp0) and wb0 != null:
		var cld0: Node3D = wb0.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld0):
			cld0.visible = false
		if gw0.storm_zone != null:
			gw0.storm_zone.visible = false
		var b1: Node3D = wb0.find_child("StoneArchBridge_3", true, false) as Node3D
		var m1: Node3D = wb0.find_child("WaterwheelMill_1", true, false) as Node3D
		if is_instance_valid(b1):
			var cinfo0: Dictionary = _terrain_math.get_river_crossing_info(Vector2(b1.global_position.x, b1.global_position.z))
			var rtan0: Vector2 = cinfo0["tangent"] as Vector2
			var rnorm0: Vector2 = cinfo0["normal"] as Vector2
			var mid0: Vector2 = cinfo0["mid"] as Vector2
			# Place hero on flat sunlit east riverbank slightly downstream looking upstream across StoneArchBridge_3 toward WaterwheelMill_1!
			var side_sign: float = -1.0
			if is_instance_valid(m1):
				var to_m: Vector2 = Vector2(m1.global_position.x - mid0.x, m1.global_position.z - mid0.y)
				if to_m.dot(rtan0) > 0.0:
					rtan0 = -rtan0 # stand on the side opposite to Mill so Mill sits neatly in background behind the bridge!
			var bank_pt2: Vector2 = mid0 + rnorm0 * (float(cinfo0["span_width"]) * 0.56 * side_sign) + rtan0 * 14.5
			var bank_y: float = maxf(float(_terrain_math.get_height(bank_pt2.x, bank_pt2.y)), float(_cfg.WATER_LEVEL) + 0.45)
			lp0.global_position = Vector3(bank_pt2.x, bank_y + 0.06, bank_pt2.y)
			var look_target0: Vector3 = b1.global_position + Vector3(0.0, 2.0, 0.0)
			if is_instance_valid(m1):
				look_target0 = b1.global_position.lerp(m1.global_position, 0.30) + Vector3(0.0, 2.2, 0.0)
			var to_lt0: Vector3 = look_target0 - (lp0.global_position + Vector3(0.0, 1.8, 0.0))
			lp0._cam_yaw = atan2(-to_lt0.x, -to_lt0.z)
			lp0._cam_pitch = -0.10
			lp0._visual_yaw = lp0._cam_yaw + PI
			if lp0._visual_pivot != null:
				lp0._visual_pivot.rotation.y = lp0._visual_yaw
			if lp0._cam_pivot != null:
				lp0._cam_pivot.rotation = Vector3(lp0._cam_pitch, lp0._cam_yaw, 0.0)
			lp0.set_physics_process(false)
			if gw0.hud != null:
				if gw0.hud._first_match_guide_panel != null:
					gw0.hud._first_match_guide_panel.visible = false
				if gw0.hud.has_method("set_sandbox_panel_collapsed"):
					gw0.hud.call("set_sandbox_panel_collapsed", true)
				gw0.hud.refresh_player_stats(lp0)
				gw0.hud.refresh_world_status()
			for _f in range(10):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img0 := root.get_texture().get_image()
			img0.save_png(r80_dir.path_join("r80_00_river_bridge_waterwheel_scale_angle_fix.png"))
			if not brain_dir.is_empty():
				img0.save_png(brain_dir.path_join("r80_00_river_bridge_waterwheel_scale_angle_fix.png"))
			print("[SHOWCASE] Saved r80_00_river_bridge_waterwheel_scale_angle_fix.png size=", img0.get_size())

		# SHOT 0b: Close-up of rebuilt human-scale WaterwheelMill_1 dipping directly into the real river (0 floating cyan trough!)
		if is_instance_valid(m1):
			var mcinfo: Dictionary = _terrain_math.get_river_crossing_info(Vector2(m1.global_position.x, m1.global_position.z))
			var mtan: Vector2 = mcinfo["tangent"] as Vector2
			var mnorm: Vector2 = mcinfo["normal"] as Vector2
			# Stand on opposite dry bank looking directly across the river at WaterwheelMill_1's oak wheel & front door!
			var m_to_center: Vector2 = (mcinfo["center"] as Vector2) - Vector2(m1.global_position.x, m1.global_position.z)
			var opp_dir: Vector2 = m_to_center.normalized() if m_to_center.length_squared() > 0.1 else mnorm
			var obs2: Vector2 = (mcinfo["center"] as Vector2) + opp_dir * 13.5 - mtan * 6.5
			var obs_y: float = maxf(float(_terrain_math.get_height(obs2.x, obs2.y)), float(_cfg.WATER_LEVEL) + 0.55)
			lp0.global_position = Vector3(obs2.x, obs_y + 0.06, obs2.y)
			var m_look: Vector3 = m1.global_position + Vector3(0.0, 2.2, 0.0)
			var to_ml: Vector3 = m_look - (lp0.global_position + Vector3(0.0, 1.8, 0.0))
			lp0._cam_yaw = atan2(-to_ml.x, -to_ml.z)
			lp0._cam_pitch = -0.06
			lp0._visual_yaw = lp0._cam_yaw + PI
			if lp0._visual_pivot != null:
				lp0._visual_pivot.rotation.y = lp0._visual_yaw
			if lp0._cam_pivot != null:
				lp0._cam_pivot.rotation = Vector3(lp0._cam_pitch, lp0._cam_yaw, 0.0)
			for _f in range(8):
				await process_frame
			var img0b := root.get_texture().get_image()
			img0b.save_png(r80_dir.path_join("r80_00b_waterwheel_mill_closeup.png"))
			if not brain_dir.is_empty():
				img0b.save_png(brain_dir.path_join("r80_00b_waterwheel_mill_closeup.png"))
			print("[SHOWCASE] Saved r80_00b_waterwheel_mill_closeup.png size=", img0b.get_size())

		# ---------------------------------------------------------------------
		# SHOT 4: r80_04_multimesh_island_aerial_perf.png
		# High aerial island vista verifying 360 Trees + 96 Viaduct MultiMesh (NULL_MAT=0) + live Perf HUD!
		# ---------------------------------------------------------------------
		wb0.call("update_omni_light_culling", lp0.global_position)
		if gw0.hud != null:
			_cfg.set_show_perf_hud(true, false)
			gw0.hud.call("_refresh_perf_hud")
			if gw0.hud._perf_hud_panel != null:
				gw0.hud._perf_hud_panel.visible = true
		var aerial_cam := Camera3D.new()
		aerial_cam.fov = 52.0
		aerial_cam.far = 1400.0
		root.add_child(aerial_cam)
		aerial_cam.look_at_from_position(Vector3(145.0, 128.0, 210.0), Vector3(12.0, 6.0, 8.0), Vector3.UP)
		aerial_cam.current = true
		for _f in range(12):
			await process_frame
		if gw0.hud != null:
			gw0.hud.call("_refresh_perf_hud")
		for _f in range(4):
			await process_frame
		var img4 := root.get_texture().get_image()
		img4.save_png(r80_dir.path_join("r80_04_multimesh_island_aerial_perf.png"))
		if not brain_dir.is_empty():
			img4.save_png(brain_dir.path_join("r80_04_multimesh_island_aerial_perf.png"))
		print("[SHOWCASE] Saved r80_04_multimesh_island_aerial_perf.png size=", img4.get_size())
		aerial_cam.queue_free()
		_cfg.set_show_perf_hud(false, false)

	gw0.queue_free()
	await process_frame
	await process_frame

	# -------------------------------------------------------------------------
	# SHOT 3: r80_03_parallel_three_contracts_hud.png
	# Live Standard BR HUD showing 3 Parallel Active Royal Contracts (Combat/World/Mastery + Career XP)
	# + Colorblind-safe (Protanopia) amber-gold Threat Arc + clean 5-Cluster HUD!
	# -------------------------------------------------------------------------
	_cfg.match_pace = "standard"
	_cfg.time_of_day = "morning"
	_cfg.set_colorblind_mode("protanopia", false)
	_cfg.set_ui_language("th", false)
	_net.start_solo(6)

	var gw3: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw3)
	for _f in range(10):
		await process_frame
	var lp3: Node3D = gw3.local_player as Node3D
	if is_instance_valid(lp3):
		var cld3: Node3D = gw3.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld3):
			cld3.visible = false
		lp3.hp = 1280.0
		lp3.armor = 920.0
		lp3.shards = 165
		lp3.weapon_rarity = 2
		lp3.set_physics_process(false)
		# Advance parallel contracts slightly so progress bars show live activity
		var cslots3: Array = gw3.call("get_parallel_contract_slots") as Array
		for cs3_raw in cslots3:
			var cs3: Dictionary = cs3_raw as Dictionary
			var kind3: String = String(cs3.get("id", ""))
			var tgt3: float = float(cs3.get("target", 2.0))
			if tgt3 >= 2.0:
				gw3.call("advance_royal_contract", lp3.entity_id, kind3, maxf(1.0, floor(tgt3 * 0.5)))
		if gw3.hud != null:
			if gw3.hud._first_match_guide_panel != null:
				gw3.hud._first_match_guide_panel.visible = false
			gw3.hud.refresh_player_stats(lp3)
			gw3.hud.refresh_world_status()
			# Push two live Protanopia Colorblind-safe amber-gold directional threat arcs!
			var threat_pos_l: Vector3 = lp3.global_position + Vector3(-16.0, 1.0, -12.0)
			var threat_pos_r: Vector3 = lp3.global_position + Vector3(18.0, 1.0, -8.0)
			if gw3.hud.has_method("flash_damage_taken"):
				gw3.hud.call("flash_damage_taken", threat_pos_l, 260.0, false, "hp")
				gw3.hud.call("flash_damage_taken", threat_pos_r, 210.0, false, "hp")
		for _f in range(8):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img3 := root.get_texture().get_image()
		img3.save_png(r80_dir.path_join("r80_03_parallel_three_contracts_hud.png"))
		if not brain_dir.is_empty():
			img3.save_png(brain_dir.path_join("r80_03_parallel_three_contracts_hud.png"))
		print("[SHOWCASE] Saved r80_03_parallel_three_contracts_hud.png size=", img3.get_size())
	gw3.queue_free()
	await process_frame
	await process_frame

	# -------------------------------------------------------------------------
	# SHOT 1 & SHOT 2: Lobby Career Meta 2.0 & Lobby Settings Accessibility Panel
	# -------------------------------------------------------------------------
	_cfg.set_colorblind_mode("protanopia", false)
	_cfg.set_ui_language("th", false)
	_cfg.account_xp = 3850
	_cfg.career_matches = 28
	_cfg.career_wins = 14
	_cfg.career_kills = 96
	_cfg.career_assists = 31
	_cfg.career_best_damage = 4480
	for b_e in _cfg.WORLD_BOSS_CODEX:
		_cfg.record_boss_defeat(String(b_e["id"]), false)
	_cfg.select_prestige_title("pantheon_conqueror", false)
	_cfg.class_mastery_xp = {"warrior": 1450, "mage": 980, "hunter": 2100, "assassin": 640}
	_cfg.career_history.clear()
	_cfg.career_class_stats.clear()
	for hi in range(25):
		_cfg.record_match_stats(hi % 2 == 0, 3 + (hi % 5), hi % 3, 1950 + hi * 65, false, ["hunter", "warrior", "mage", "assassin"][hi % 4], "solo")

	var mm80: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm80)
	for _f in range(10):
		await process_frame
	mm80.call("select_lobby_tab", "career", false)
	mm80.call("_refresh_career_dashboard")
	for _f in range(8):
		await process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	var img1 := root.get_texture().get_image()
	img1.save_png(r80_dir.path_join("r80_01_career_meta_pantheon_milestones.png"))
	if not brain_dir.is_empty():
		img1.save_png(brain_dir.path_join("r80_01_career_meta_pantheon_milestones.png"))
	print("[SHOWCASE] Saved r80_01_career_meta_pantheon_milestones.png size=", img1.get_size())

	# SHOT 2: Settings Tab 5 scrolled directly onto LobbyAccessibilityPanel (Colorblind + EN/TH + Keybind Remapper)
	mm80.call("select_lobby_tab", "settings", false)
	for _f in range(6):
		await process_frame
	var a11y_nd: Control = mm80.find_child("LobbyAccessibilityPanel", true, false) as Control
	if a11y_nd != null:
		var scr_p: Node = a11y_nd.get_parent()
		while scr_p != null and not (scr_p is ScrollContainer):
			scr_p = scr_p.get_parent()
		if scr_p is ScrollContainer:
			var sc := scr_p as ScrollContainer
			sc.ensure_control_visible(a11y_nd)
	for _f in range(6):
		await process_frame
	var img2 := root.get_texture().get_image()
	img2.save_png(r80_dir.path_join("r80_02_settings_keybind_colorblind_lang.png"))
	if not brain_dir.is_empty():
		img2.save_png(brain_dir.path_join("r80_02_settings_keybind_colorblind_lang.png"))
	print("[SHOWCASE] Saved r80_02_settings_keybind_colorblind_lang.png size=", img2.get_size())

	_cfg.set_colorblind_mode("normal", false)
	_cfg.set_ui_language("th", false)
	mm80.queue_free()
	await process_frame


func _capture_r81_showcase_1080() -> void:
	var r81_dir: String = OUT_DIR.path_join("r81")
	DirAccess.make_dir_recursive_absolute(r81_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 20261215
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "ranger_beret"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "honey_blonde"
	_cfg.colorblind_mode = "normal"
	_cfg.ui_language = "th"
	_cfg.show_perf_hud = false
	_net.start_solo(4)

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(10):
		await process_frame

	var lp: Node3D = gw.local_player as Node3D
	var wb: Node = gw.world_builder
	if is_instance_valid(lp) and wb != null:
		var cld: Node3D = wb.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld):
			cld.visible = false
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		lp.set_physics_process(false)

		# SHOT 1: r81_01_bosscore_real_projectile_crit.png
		# Real sniper/fireball projectile striking glowing BossCore (1.30x Crit) + Elemental Combo!
		var boss_nd: Node3D = gw.world_boss as Node3D
		if is_instance_valid(boss_nd):
			boss_nd.is_alive = true
			boss_nd.visible = true
			if boss_nd._col_shape != null:
				boss_nd._col_shape.disabled = false
			boss_nd.hp = boss_nd.max_hp
			var bpos: Vector3 = boss_nd.global_position
			var core_p: Vector3 = boss_nd.call("get_boss_core_world_pos") as Vector3
			var stand2 := Vector2(bpos.x, bpos.z) + Vector2(0.0, 12.5)
			var sy: float = float(_terrain_math.get_height(stand2.x, stand2.y))
			lp.global_position = Vector3(stand2.x, sy + 0.06, stand2.y)
			var to_core: Vector3 = core_p - (lp.global_position + Vector3(0.0, 1.5, 0.0))
			lp._cam_yaw = atan2(-to_core.x, -to_core.z)
			lp._cam_pitch = -0.02
			lp._visual_yaw = lp._cam_yaw + PI
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			await physics_frame
			# Prime ember with a real fireball then land a real sniper shot into BossCore!
			var fb_p: Node = gw.call("spawn_projectile_for_all", lp.entity_id, lp.team_id, core_p + Vector3(0.0, 0.0, 4.5), Vector3(0.0, 0.0, -90.0), 0.0, 180.0, 0.0, 0.0, "fireball", false)
			for _pf1 in range(10):
				await physics_frame
				if not is_instance_valid(fb_p):
					break
			var sn_p: Node = gw.call("spawn_projectile_for_all", lp.entity_id, lp.team_id, core_p + Vector3(0.0, 0.0, 4.5), Vector3(0.0, 0.0, -90.0), 0.0, 260.0, 0.0, 0.0, "sniper", false)
			for _pf2 in range(10):
				await physics_frame
				if not is_instance_valid(sn_p):
					break
			if gw.hud != null:
				gw.hud.refresh_player_stats(lp)
				gw.hud.refresh_world_status()
			for _f in range(3):
				await process_frame
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			var img1 := root.get_texture().get_image()
			img1.save_png(r81_dir.path_join("r81_01_bosscore_real_projectile_crit.png"))
			if not brain_dir.is_empty():
				img1.save_png(brain_dir.path_join("r81_01_bosscore_real_projectile_crit.png"))
			print("[SHOWCASE] Saved r81_01_bosscore_real_projectile_crit.png size=", img1.get_size())

		# SHOT 2: r81_02_2f_crouch_cover_clean_sightline.png
		# Hero crouched behind real AAA Grand 2F interior counter (1.06m) aiming cleanly over sill & out window!
		var g2f_found: Node3D = null
		var g2f_stack: Array = [wb]
		while not g2f_stack.is_empty():
			var cur_n: Node = g2f_stack.pop_back()
			if cur_n is Node3D and cur_n.has_meta("grand_two_story_building"):
				g2f_found = cur_n as Node3D
				break
			for ch in cur_n.get_children():
				g2f_stack.append(ch)
		if is_instance_valid(g2f_found):
			lp.global_position = g2f_found.to_global(Vector3(4.2, 4.58, 1.50))
			lp.call("set_crouching", true)
			var look_out: Vector3 = g2f_found.to_global(Vector3(4.5, 5.65, 15.0))
			var to_o: Vector3 = look_out - (lp.global_position + Vector3(0.0, 1.08, 0.0))
			lp._cam_yaw = atan2(-to_o.x, -to_o.z)
			lp._cam_pitch = -0.06
			lp._visual_yaw = lp._cam_yaw + PI
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			if gw.hud != null:
				gw.hud.refresh_player_stats(lp)
				if gw.hud.has_method("push_combat_popup"):
					gw.hud.call("push_combat_popup", "🛡️ หมอบหลังที่กำบัง 2F (1.06m) — เล็งพ้นขอบโต๊ะ 100%!", Color(0.58, 0.96, 0.78))
			for _f in range(8):
				await process_frame
			var img2 := root.get_texture().get_image()
			img2.save_png(r81_dir.path_join("r81_02_2f_crouch_cover_clean_sightline.png"))
			if not brain_dir.is_empty():
				img2.save_png(brain_dir.path_join("r81_02_2f_crouch_cover_clean_sightline.png"))
			print("[SHOWCASE] Saved r81_02_2f_crouch_cover_clean_sightline.png size=", img2.get_size())
			lp.call("set_crouching", false)

		# SHOT 3: r81_03_forge_tab2_endgame_sinks_clean.png (+ Tab 1 bonus check)
		lp.shards = 320
		lp.weapon_rarity = 3
		lp.rune_id = "gale_wind_surge"
		lp.active_scroll_id = "gale_scroll"
		lp.scroll_ascension_level = 1
		lp.rune_overclock_stacks = 1
		var fg_nd: Node = wb.forges[0] if ("forges" in wb and wb.forges.size() > 0) else null
		if fg_nd != null and gw.forge_ui != null:
			gw.forge_ui.open_forge(fg_nd, lp, false)
			gw.forge_ui.select_forge_tab("scrolls", false)
			for _f in range(8):
				await process_frame
			var img3 := root.get_texture().get_image()
			img3.save_png(r81_dir.path_join("r81_03_forge_tab2_endgame_sinks_clean.png"))
			if not brain_dir.is_empty():
				img3.save_png(brain_dir.path_join("r81_03_forge_tab2_endgame_sinks_clean.png"))
			print("[SHOWCASE] Saved r81_03_forge_tab2_endgame_sinks_clean.png size=", img3.get_size())
			gw.forge_ui.select_forge_tab("core", false)
			for _f in range(6):
				await process_frame
			var img3b := root.get_texture().get_image()
			img3b.save_png(r81_dir.path_join("r81_03b_forge_tab1_clean_5cards.png"))
			if not brain_dir.is_empty():
				img3b.save_png(brain_dir.path_join("r81_03b_forge_tab1_clean_5cards.png"))
			print("[SHOWCASE] Saved r81_03b_forge_tab1_clean_5cards.png size=", img3b.get_size())
			gw.forge_ui.close_forge()

	gw.queue_free()
	await process_frame


func _capture_r82_showcase_1080() -> void:
	var r82_dir: String = OUT_DIR.path_join("r82")
	DirAccess.make_dir_recursive_absolute(r82_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1: r82_01_duel_countdown_swap_cursor_unlocked.png
	# Live 1v1 Duel Bo3 countdown with unlocked cursor & clickable 8 Class/Rune Swap buttons!
	_cfg.time_of_day = "morning"
	_cfg.match_pace = "standard"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "ranger_beret"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "honey_blonde"
	_cfg.colorblind_mode = "normal"
	_cfg.ui_language = "th"
	_cfg.show_perf_hud = false
	_net.start_solo_rival_duel()
	_cfg.world_seed = 20261215

	var gw_d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_d)
	for _f in range(10):
		await process_frame
	if is_instance_valid(gw_d.local_player):
		gw_d.local_player.set_physics_process(false)
		gw_d.duel_countdown_timer = 2.8
		if gw_d.hud != null:
			if gw_d.hud._first_match_guide_panel != null:
				gw_d.hud._first_match_guide_panel.visible = false
			gw_d.hud.refresh_player_stats(gw_d.local_player)
			gw_d.hud.refresh_world_status()
	for _f in range(6):
		await process_frame
	var img1 := root.get_texture().get_image()
	img1.save_png(r82_dir.path_join("r82_01_duel_countdown_swap_cursor_unlocked.png"))
	if not brain_dir.is_empty():
		img1.save_png(brain_dir.path_join("r82_01_duel_countdown_swap_cursor_unlocked.png"))
	print("[SHOWCASE] Saved r82_01_duel_countdown_swap_cursor_unlocked.png size=", img1.get_size())
	gw_d.queue_free()
	await process_frame
	await process_frame

	# SHOT 2 & SHOT 3: Field Anvil grounded on 2F floor + Enemy Duo Squads paired formation!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.solo_duo_partner = true
	_cfg.bot_count = 18
	_net.start_solo(18)

	var gw_duo: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_duo)
	for _f in range(10):
		await process_frame
	var lp: Node3D = gw_duo.local_player as Node3D
	var wb: Node = gw_duo.world_builder
	if is_instance_valid(lp) and wb != null:
		var cld: Node3D = wb.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld):
			cld.visible = false
		if gw_duo.hud != null and gw_duo.hud._first_match_guide_panel != null:
			gw_duo.hud._first_match_guide_panel.visible = false
		lp.set_physics_process(false)

		# SHOT 2: r82_02_field_anvil_2f_floor_grounded.png
		var g2f: Node3D = null
		var stk: Array = [wb]
		while not stk.is_empty():
			var cn: Node = stk.pop_back()
			if cn is Node3D and cn.has_meta("grand_two_story_building"):
				g2f = cn as Node3D
				break
			for ch in cn.get_children():
				stk.append(ch)
		if is_instance_valid(g2f):
			var floor2_pt: Vector3 = g2f.to_global(Vector3(-1.2, 4.58, 2.2))
			var anv_pt: Vector3 = g2f.to_global(Vector3(-1.2, 4.65, 5.2))
			lp.global_position = floor2_pt
			await physics_frame
			gw_duo.call("spawn_field_anvil_authority", lp.entity_id, lp.team_id, anv_pt, "Hero")
			var look_anv: Vector3 = anv_pt + Vector3(0.0, 0.75, 0.0)
			var to_a: Vector3 = look_anv - (lp.global_position + Vector3(0.0, 1.45, 0.0))
			lp._cam_yaw = atan2(-to_a.x, -to_a.z)
			lp._cam_pitch = -0.14
			lp._visual_yaw = lp._cam_yaw + PI
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			if gw_duo.hud != null:
				gw_duo.hud.refresh_player_stats(lp)
				gw_duo.hud.refresh_world_status()
			for _f in range(8):
				await process_frame
			var img2 := root.get_texture().get_image()
			img2.save_png(r82_dir.path_join("r82_02_field_anvil_2f_floor_grounded.png"))
			if not brain_dir.is_empty():
				img2.save_png(brain_dir.path_join("r82_02_field_anvil_2f_floor_grounded.png"))
			print("[SHOWCASE] Saved r82_02_field_anvil_2f_floor_grounded.png size=", img2.get_size())

		# SHOT 3: r82_03_enemy_duo_squads_paired_formation.png
		# Frame a real paired Enemy Duo squad [S1] standing together on clean open ground!
		if gw_duo.hud != null:
			if "_combat_popups" in gw_duo.hud:
				gw_duo.hud._combat_popups.clear()
			if gw_duo.hud.has_method("set_interaction_prompt"):
				gw_duo.hud.call("set_interaction_prompt", "")
		var pair_bots: Array = []
		for c_raw in gw_duo.combatants.values():
			if c_raw is Node3D and is_instance_valid(c_raw) and "team_id" in c_raw and int(c_raw.get("team_id")) == 100:
				c_raw.set_physics_process(false)
				pair_bots.append(c_raw as Node3D)
		if pair_bots.size() >= 2:
			var b_a: Node3D = pair_bots[0]
			var b_b: Node3D = pair_bots[1]
			var mid_pos: Vector3 = (b_a.global_position + b_b.global_position) * 0.5
			var sep_dir: Vector3 = (b_b.global_position - b_a.global_position)
			sep_dir.y = 0.0
			var perp: Vector3 = Vector3(-sep_dir.z, 0.0, sep_dir.x).normalized()
			if perp.length_squared() < 0.01:
				perp = Vector3(0.0, 0.0, 1.0)
			if gw_duo.hud != null and gw_duo.hud.has_method("push_combat_popup"):
				var pd: float = b_a.global_position.distance_to(b_b.global_position)
				gw_duo.hud.call("push_combat_popup", "⚔️ ทีมบอทคู่ศัตรู [S1] เดินเกาะกลุ่มพร้อมกัน (ห่าง %.1f ม.)" % pd, Color(1.0, 0.72, 0.42))
			var d_cam := Camera3D.new()
			d_cam.fov = 44.0
			root.add_child(d_cam)
			d_cam.look_at_from_position(mid_pos + perp * 9.5 + Vector3(0.0, 4.6, 0.0), mid_pos + Vector3(0.0, 1.15, 0.0), Vector3.UP)
			d_cam.current = true
			for _f in range(8):
				await process_frame
			var img3 := root.get_texture().get_image()
			img3.save_png(r82_dir.path_join("r82_03_enemy_duo_squads_paired_formation.png"))
			if not brain_dir.is_empty():
				img3.save_png(brain_dir.path_join("r82_03_enemy_duo_squads_paired_formation.png"))
			print("[SHOWCASE] Saved r82_03_enemy_duo_squads_paired_formation.png size=", img3.get_size())
			d_cam.queue_free()

	_cfg.solo_duo_partner = false
	_cfg.match_mode = "solo"
	gw_duo.queue_free()
	await process_frame


func _capture_r83_showcase_1080() -> void:
	var r83_dir: String = OUT_DIR.path_join("r83")
	DirAccess.make_dir_recursive_absolute(r83_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	_cfg.time_of_day = "morning"
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "ranger_beret"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "honey_blonde"
	_cfg.colorblind_mode = "normal"
	_cfg.ui_language = "th"
	_cfg.show_perf_hud = false
	_net.start_solo(0)
	_cfg.world_seed = 20261218

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(12):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node = gw.world_builder
	if is_instance_valid(lp) and wb != null:
		lp.set_physics_process(false)
		var cld: Node3D = wb.get_node_or_null("DriftingSkyClouds") as Node3D
		if is_instance_valid(cld):
			cld.visible = false
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		if gw.storm_zone != null:
			gw.storm_zone.visible = false

		var cam := Camera3D.new()
		cam.fov = 48.0
		cam.far = 1600.0
		root.add_child(cam)
		cam.current = true

		# SHOT 1: r83_01_waterwheel_mill_flat_terrace_depth_river.png
		# Close-up of WaterwheelMill_1 on its flat terrace (zero wall-in-hill clipping) & rich water_depth emerald river!
		var mill1: Node3D = wb.find_child("WaterwheelMill_1", true, false) as Node3D
		if is_instance_valid(mill1):
			var mp: Vector3 = mill1.global_position
			var to_riv: Vector3 = mill1.global_transform.basis.x.normalized()
			var along_riv: Vector3 = mill1.global_transform.basis.z.normalized()
			cam.look_at_from_position(mp + to_riv * 16.5 + along_riv * 11.5 + Vector3(0.0, 6.2, 0.0), mp + Vector3(0.0, 2.0, 0.0), Vector3.UP)
			if gw.hud != null:
				gw.hud.visible = false
			for _f in range(10):
				await process_frame
			var img1 := root.get_texture().get_image()
			img1.save_png(r83_dir.path_join("r83_01_waterwheel_mill_flat_terrace_depth_river.png"))
			if not brain_dir.is_empty():
				img1.save_png(brain_dir.path_join("r83_01_waterwheel_mill_flat_terrace_depth_river.png"))
			print("[SHOWCASE] Saved r83_01_waterwheel_mill_flat_terrace_depth_river.png size=", img1.get_size())

		# SHOT 2: r83_02_aerial_perf_fps_lift.png
		# High aerial view over river corridor & Central Lagoon with live Perf HUD showing batching + FPS lift!
		_cfg.show_perf_hud = true
		if gw.hud != null:
			gw.hud.visible = true
			if "_perf_hud_visible" in gw.hud:
				gw.hud._perf_hud_visible = true
			if "_perf_hud_panel" in gw.hud and gw.hud._perf_hud_panel != null:
				gw.hud._perf_hud_panel.visible = true
		cam.fov = 52.0
		cam.look_at_from_position(Vector3(165.0, 145.0, 210.0), Vector3(38.0, 2.0, 10.0), Vector3.UP)
		# Let Engine.get_frames_per_second() settle past initial 1s world-load window (~1.3s real frames) so Perf HUD shows true steady aerial FPS!
		var t_settle0: int = Time.get_ticks_msec()
		while Time.get_ticks_msec() - t_settle0 < 1350:
			await process_frame
		if gw.hud != null:
			gw.hud._perf_hud_accum = 1.0
			gw.hud._process(0.05)
			gw.hud.refresh_world_status()
		await process_frame
		await process_frame
		var img2 := root.get_texture().get_image()
		img2.save_png(r83_dir.path_join("r83_02_aerial_perf_fps_lift.png"))
		if not brain_dir.is_empty():
			img2.save_png(brain_dir.path_join("r83_02_aerial_perf_fps_lift.png"))
		print("[SHOWCASE] Saved r83_02_aerial_perf_fps_lift.png size=", img2.get_size())

		# SHOT 3: r83_03_ghibli_zipline_timber_pylon_cozy_quiet.png
		# Pick the tallest elevated Zipline Tower so the Ghibli Timber-and-Stone Pylon base + struts + cozy quiet unprovoked Boss all read clearly!
		_cfg.show_perf_hud = false
		if gw.hud != null:
			if "_perf_hud_visible" in gw.hud:
				gw.hud._perf_hud_visible = false
			if "_perf_hud_panel" in gw.hud and gw.hud._perf_hud_panel != null:
				gw.hud._perf_hud_panel.visible = false
		var z_holder: Node3D = null
		var best_pier_h: float = -1.0
		for p_raw in wb.find_children("ZiplineStonePier", "MeshInstance3D", true, false):
			var p_mi := p_raw as MeshInstance3D
			if p_mi.mesh is CylinderMesh:
				var ph: float = (p_mi.mesh as CylinderMesh).height
				if ph > best_pier_h:
					best_pier_h = ph
					z_holder = p_mi.get_parent() as Node3D
		if is_instance_valid(z_holder):
			var zp: Vector3 = z_holder.global_position
			var z_fwd: Vector3 = z_holder.global_transform.basis.z.normalized()
			var z_rt: Vector3 = z_holder.global_transform.basis.x.normalized()
			lp.global_position = zp + z_fwd * 4.2 + z_rt * 3.0
			lp.global_position.y = float(_terrain_math.get_height(lp.global_position.x, lp.global_position.z)) + 0.08
			if is_instance_valid(gw.world_boss):
				gw.world_boss.set("_explore_provoked", false)
				gw.world_boss.set_physics_process(false)
				var bp3: Vector3 = zp - z_fwd * 12.0 + z_rt * 8.5
				bp3.y = float(_terrain_math.get_height(bp3.x, bp3.z)) + 0.1
				gw.world_boss.global_position = bp3
			gw.call("_update_final_circle_tension")
			if gw.hud != null:
				gw.hud.refresh_player_stats(lp)
				gw.hud.refresh_world_status()
				gw.hud._refresh_abilities_and_banners()
			var g_here: float = float(_terrain_math.get_height(zp.x, zp.z))
			cam.fov = 48.0
			cam.look_at_from_position(zp + z_fwd * 14.5 + z_rt * 9.5 + Vector3(0.0, 2.2, 0.0), Vector3(zp.x, lerpf(g_here, zp.y, 0.55), zp.z), Vector3.UP)
			for _f in range(10):
				await process_frame
			var img3 := root.get_texture().get_image()
			img3.save_png(r83_dir.path_join("r83_03_ghibli_zipline_timber_pylon_cozy_quiet.png"))
			if not brain_dir.is_empty():
				img3.save_png(brain_dir.path_join("r83_03_ghibli_zipline_timber_pylon_cozy_quiet.png"))
			print("[SHOWCASE] Saved r83_03_ghibli_zipline_timber_pylon_cozy_quiet.png size=", img3.get_size())

		# SHOT 4: r83_04_biome_native_props_oasis_alpine.png (+ 4b Alpine Snow courtyard)
		if gw.hud != null:
			gw.hud.visible = false
		var oasis_c: Vector3 = _cfg.POI_LOCATIONS[4]["pos"]
		cam.fov = 50.0
		cam.look_at_from_position(oasis_c + Vector3(-22.5, 13.5, 24.0), oasis_c + Vector3(1.5, 2.5, -2.5), Vector3.UP)
		for _f in range(10):
			await process_frame
		var img4 := root.get_texture().get_image()
		img4.save_png(r83_dir.path_join("r83_04_biome_native_props_oasis_alpine.png"))
		if not brain_dir.is_empty():
			img4.save_png(brain_dir.path_join("r83_04_biome_native_props_oasis_alpine.png"))
		print("[SHOWCASE] Saved r83_04_biome_native_props_oasis_alpine.png size=", img4.get_size())

		var alpine_c: Vector3 = _cfg.POI_LOCATIONS[1]["pos"]
		cam.look_at_from_position(alpine_c + Vector3(2.0, 14.5, 27.0), alpine_c + Vector3(-2.0, 2.5, -2.0), Vector3.UP)
		for _f in range(10):
			await process_frame
		var img4b := root.get_texture().get_image()
		img4b.save_png(r83_dir.path_join("r83_04b_alpine_native_props.png"))
		if not brain_dir.is_empty():
			img4b.save_png(brain_dir.path_join("r83_04b_alpine_native_props.png"))
		print("[SHOWCASE] Saved r83_04b_alpine_native_props.png size=", img4b.get_size())

		cam.queue_free()

	_cfg.match_pace = "standard"
	_cfg.show_perf_hud = false
	gw.queue_free()
	await process_frame


func _capture_r84_showcase_1080() -> void:
	var r84_dir: String = OUT_DIR.path_join("r84")
	DirAccess.make_dir_recursive_absolute(r84_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	_cfg.time_of_day = "morning"
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.solo_duo_partner = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "honey_blonde"
	_cfg.set_colorblind_mode("normal", false)
	_cfg.set_ui_language("en", false)
	_cfg.reset_keybinds_to_default(false)
	_cfg.show_perf_hud = false
	_net.start_solo(4)
	_cfg.world_seed = 20261218

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(12):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	if is_instance_valid(lp):
		lp.set_physics_process(false)
		lp.shards = 420
		lp.weapon_rarity = 3
		lp.ability_rarity = 2
		lp.hp = 1380.0
		lp.armor = 1240.0
		lp.hp_potions = 3
		lp.armor_potions = 2
		lp.overcharge = 78.0
		var cld: Node3D = gw.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D if gw.world_builder != null else null
		if is_instance_valid(cld):
			cld.visible = false
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			gw.hud._apply_core_ui_language()
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()

		# SHOT 1: r84_01_full_english_ui_hud_forge.png
		# English mode (ui_language = "en") showing full English HUD + ForgeUI open cleanly (zero Thai leak!)
		if gw.forge_ui != null:
			var fg0_84 = gw.world_builder.forges[0] if (gw.world_builder != null and gw.world_builder.forges.size() > 0) else null
			gw.forge_ui._apply_core_ui_language()
			if fg0_84 != null:
				gw.forge_ui.open_forge(fg0_84, lp, false)
			gw.forge_ui._refresh()
		for _f in range(10):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img1 := root.get_texture().get_image()
		img1.save_png(r84_dir.path_join("r84_01_full_english_ui_hud_forge.png"))
		if not brain_dir.is_empty():
			img1.save_png(brain_dir.path_join("r84_01_full_english_ui_hud_forge.png"))
		print("[SHOWCASE] Saved r84_01_full_english_ui_hud_forge.png size=", img1.get_size())
		if gw.forge_ui != null:
			gw.forge_ui.close_forge()

		# SHOT 2: r84_02_compact_1row_buff_tray_720p_1080p.png
		# Live combat HUD with 6 simultaneous buffs in strictly 1 compact horizontal row above unclipped SkillBar ("Heroic Leap" fully readable!)
		lp.camp_feast_timer = 18.0
		lp.frost_wyrm_blessing = true
		lp.sun_sphinx_blessing = true
		lp.sky_ring_combo = 2
		lp.sky_ring_combo_timer = 12.0
		lp.forge_ember_rush_timer = 7.5
		lp.storm_ward_timer = 11.0
		if gw.hud != null:
			if "_combat_popups" in gw.hud:
				gw.hud._combat_popups.clear()
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			gw.hud._refresh_abilities_and_banners()
		for _f in range(10):
			await process_frame
		var img2 := root.get_texture().get_image()
		img2.save_png(r84_dir.path_join("r84_02_compact_1row_buff_tray_720p_1080p.png"))
		if not brain_dir.is_empty():
			img2.save_png(brain_dir.path_join("r84_02_compact_1row_buff_tray_720p_1080p.png"))
		print("[SHOWCASE] Saved r84_02_compact_1row_buff_tray_720p_1080p.png size=", img2.get_size())

		# SHOT 3: r84_03_pause_accessibility_colorblind_map.png
		# Pause Menu open on Accessibility & Keys tab with Protanopia active + conflict auto-swap banner visible!
		_cfg.set_colorblind_mode("protanopia", false)
		_cfg.set_action_keybind("ability_combat", KEY_E, false)
		if gw.hud != null:
			gw.hud.set_pause_open(true)
			gw.hud.set_pause_right_tab("a11y", false)
			if gw.hud._pause_kb_swap_lbl != null:
				gw.hud._pause_kb_swap_lbl.text = _cfg.tr_ui("keybind_swapped_fmt") % _cfg.get_action_display_name("interact")
				gw.hud._pause_kb_swap_lbl.visible = true
			gw.hud.refresh_world_status()
		for _f in range(10):
			await process_frame
		var img3 := root.get_texture().get_image()
		img3.save_png(r84_dir.path_join("r84_03_pause_accessibility_colorblind_map.png"))
		if not brain_dir.is_empty():
			img3.save_png(brain_dir.path_join("r84_03_pause_accessibility_colorblind_map.png"))
		print("[SHOWCASE] Saved r84_03_pause_accessibility_colorblind_map.png size=", img3.get_size())
		if gw.hud != null:
			gw.hud.set_pause_open(false)
		_cfg.reset_keybinds_to_default(false)
		_cfg.set_colorblind_mode("normal", false)

	gw.queue_free()
	await process_frame
	await process_frame

	# SHOT 4: r84_04_career_tab_clean_dropdown_mastery.png
	# Lobby Career Tab in English showing clean Prestige Title Dropdown + 1-line summary + 4-Class Mastery & Per-Class Stats above the fold!
	_cfg.set_ui_language("en", false)
	_cfg.account_xp = 28500
	_cfg._recompute_account_level()
	_cfg.career_matches = 24
	_cfg.career_wins = 9
	_cfg.career_kills = 68
	_cfg.career_assists = 14
	_cfg.career_best_damage = 4120
	_cfg.class_mastery_xp = {"warrior": 1420, "mage": 980, "hunter": 1860, "assassin": 740}
	var mm: Node = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate()
	root.add_child(mm)
	for _f in range(10):
		await process_frame
	mm.select_lobby_tab("career", false)
	for _f in range(16):
		mm._process(0.05)
		await process_frame
	var img4 := root.get_texture().get_image()
	img4.save_png(r84_dir.path_join("r84_04_career_tab_clean_dropdown_mastery.png"))
	if not brain_dir.is_empty():
		img4.save_png(brain_dir.path_join("r84_04_career_tab_clean_dropdown_mastery.png"))
	print("[SHOWCASE] Saved r84_04_career_tab_clean_dropdown_mastery.png size=", img4.get_size())
	mm.queue_free()
	await process_frame
	_cfg.set_ui_language("th", false)
	_cfg.set_colorblind_mode("normal", false)
	_cfg.reset_keybinds_to_default(false)


func _capture_r85_showcase_1080() -> void:
	var r85_dir: String = OUT_DIR.path_join("r85")
	DirAccess.make_dir_recursive_absolute(r85_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	_cfg.time_of_day = "morning"
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.solo_duo_partner = false
	_cfg.bot_difficulty = "veteran"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_back_acc = "none"
	_cfg.selected_headgear = "elven_crown"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "honey_blonde"
	_cfg.set_colorblind_mode("normal", false)
	_cfg.set_ui_language("en", false)
	_cfg.reset_keybinds_to_default(false)
	_cfg.show_perf_hud = false
	_cfg.explorer_stamps_collected.clear()
	for si85 in range(10):
		_cfg.stamp_explorer_poi(String(_cfg.EXPLORER_STAMP_BOOK_POIS[si85]["id"]), false)
	_net.start_solo(4)
	_cfg.world_seed = 20261218

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(12):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	if is_instance_valid(lp):
		lp.set_physics_process(false)
		lp.shards = 315
		lp.weapon_rarity = 3
		lp.ability_rarity = 2
		lp.hp = 1420.0
		lp.armor = 1280.0
		lp.overcharge = 66.0
		var cld: Node3D = gw.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D if gw.world_builder != null else null
		if is_instance_valid(cld):
			cld.visible = false
		if gw.storm_zone != null:
			gw.storm_zone.visible = false
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			gw.hud._apply_core_ui_language()
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()

		# SHOT 1: r85_01_explorer_stamp_book_map_ui.png (1920x1080)
		# Full Map [M] with Explorer Stamp Book open showing 10/14 stamped gold seals vs 4 unvisited cards!
		if gw.hud != null:
			gw.hud.set_map_open(true)
			gw.hud.set_stamp_book_open(true)
			gw.hud.refresh_stamp_book()
		for _f in range(10):
			await process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		var img1 := root.get_texture().get_image()
		img1.save_png(r85_dir.path_join("r85_01_explorer_stamp_book_map_ui.png"))
		if not brain_dir.is_empty():
			img1.save_png(brain_dir.path_join("r85_01_explorer_stamp_book_map_ui.png"))
		print("[SHOWCASE] Saved r85_01_explorer_stamp_book_map_ui.png size=", img1.get_size())
		if gw.hud != null:
			gw.hud.set_stamp_book_open(false)
			gw.hud.set_map_open(false)

		# SHOT 2: r85_02_bot_2f_combat_verticality.png (1920x1080)
		# Veteran Bot holding Grand Tavern 2F balcony / stair landing firing down at hero in Crown Forge courtyard!
		var crown_tav: Node3D = null
		if gw.world_builder != null:
			for ent_n in gw.world_builder.find_children("EnterableHeroBuilding_grand_tavern_2f_*", "Node3D", true, false):
				var end_n := ent_n as Node3D
				if end_n != null and end_n.global_position.length() < 45.0:
					crown_tav = end_n
					break
		var bot_2f: Node3D = gw.combatants.get(100) as Node3D
		if is_instance_valid(crown_tav) and is_instance_valid(bot_2f):
			# Position Veteran Bot clearly standing atop the open 2F balcony corner/overlook + 2nd bot ascending exterior stairs!
			var perch_w: Vector3 = crown_tav.global_transform * Vector3(2.85, 5.15, 5.25)
			bot_2f.global_position = perch_w
			bot_2f.set_physics_process(false)
			var bot_stairs: Node3D = gw.combatants.get(101) as Node3D
			if is_instance_valid(bot_stairs):
				var st_mid: Vector3 = crown_tav.global_transform * Vector3(5.65, 2.55, 2.25)
				bot_stairs.global_position = st_mid
				bot_stairs.set_physics_process(false)
			var court_w: Vector3 = crown_tav.global_transform * Vector3(0.4, 0.05, 16.5)
			court_w.y = float(_terrain_math.get_height(court_w.x, court_w.z)) + 0.08
			lp.global_position = court_w
			lp.life_state = 0
			lp.is_gliding = false
			var look_v: Vector3 = (perch_w + Vector3(0.0, 0.35, 0.0)) - (court_w + Vector3(0.0, 1.5, 0.0))
			lp._cam_yaw = atan2(-look_v.x, -look_v.z)
			lp._cam_pitch = 0.09
			lp._visual_yaw = atan2(look_v.x, look_v.z)
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			var to_lp: Vector3 = court_w - perch_w
			if bot_2f._visual_pivot != null:
				bot_2f._visual_pivot.rotation.y = atan2(to_lp.x, to_lp.z)
			gw.spawn_vfx_burst(perch_w + Vector3(0.0, 1.15, 0.0), Color(1.0, 0.80, 0.32), 1.4)
			if gw.hud != null:
				if "_poi_banner" in gw.hud and gw.hud._poi_banner != null:
					gw.hud._poi_banner.visible = false
				if "_combat_popups" in gw.hud:
					gw.hud._combat_popups.clear()
				gw.hud.refresh_player_stats(lp)
				gw.hud.refresh_world_status()
		for _f in range(10):
			await process_frame
		var img2 := root.get_texture().get_image()
		img2.save_png(r85_dir.path_join("r85_02_bot_2f_combat_verticality.png"))
		if not brain_dir.is_empty():
			img2.save_png(brain_dir.path_join("r85_02_bot_2f_combat_verticality.png"))
		print("[SHOWCASE] Saved r85_02_bot_2f_combat_verticality.png size=", img2.get_size())

		# SHOT 3: r85_03_catbus_scenic_glider_aerodynamics.png (1920x1080)
		# Hero with fully unfurled 3D Mehve Wind Glider wings in dramatic Pitch-Dive (+32%) soaring over Sunstone Valley!
		var dive_pos := Vector3(54.0, 31.0, -28.0)
		dive_pos.y = maxf(dive_pos.y, float(_terrain_math.get_height(dive_pos.x, dive_pos.z)) + 18.0)
		lp.global_position = dive_pos
		lp.life_state = 0
		lp._glider_deploy_cd = 0.0
		lp.try_toggle_glider(true)
		lp.is_gliding = true
		lp.glider_dive_speed_bonus = 0.32
		lp._glider_unfurl_t = 1.0
		lp._cam_yaw = -0.68
		lp._cam_pitch = -0.34
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation = Vector3(-0.22, lp._visual_yaw, 0.14)
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		if lp.has_method("_update_glider_visual"):
			for _gf in range(8):
				lp.call("_update_glider_visual", 0.12)
		gw._vfx_spawn_petal_motes(dive_pos + Vector3(0.0, 0.4, 0.0), Color(1.0, 0.90, 0.48), 16, 2.8, 1.4, 1.2)
		if gw.hud != null:
			if "_poi_banner" in gw.hud and gw.hud._poi_banner != null:
				gw.hud._poi_banner.visible = false
			if "_combat_popups" in gw.hud:
				gw.hud._combat_popups.clear()
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			gw.hud._refresh_abilities_and_banners()
		for _f in range(10):
			await process_frame
		var img3 := root.get_texture().get_image()
		img3.save_png(r85_dir.path_join("r85_03_catbus_scenic_glider_aerodynamics.png"))
		if not brain_dir.is_empty():
			img3.save_png(brain_dir.path_join("r85_03_catbus_scenic_glider_aerodynamics.png"))
		print("[SHOWCASE] Saved r85_03_catbus_scenic_glider_aerodynamics.png size=", img3.get_size())

	gw.queue_free()
	await process_frame
	await process_frame

	# SHOT 4: r85_04_lobby_prestige_rank_daily_weekly.png (1920x1080)
	# Lobby Career Tab showing Prestige Rank Tier badge (Royal Crown) + PrestigeRankDailyCard (Daily/Weekly Contracts + Stamps)!
	_cfg.set_ui_language("en", false)
	_cfg.account_xp = 3850
	_cfg._recompute_account_level()
	_cfg.career_matches = 28
	_cfg.career_wins = 10
	_cfg.career_kills = 82
	_cfg.career_assists = 16
	_cfg.career_best_damage = 4480
	_cfg.class_mastery_xp = {"warrior": 1620, "mage": 1140, "hunter": 2100, "assassin": 890}
	var rot_s85: Dictionary = _cfg.get_rotating_contracts_for_date("2026-12-18")
	var d_kind_s85: String = String((rot_s85["daily"] as Dictionary)["kind"])
	_cfg.advance_rotating_contracts(d_kind_s85, float((rot_s85["daily"] as Dictionary)["target"]) * 0.6, false, "2026-12-18")
	var mm: Node = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate()
	root.add_child(mm)
	for _f in range(10):
		await process_frame
	mm.select_lobby_tab("career", false)
	for _f in range(16):
		mm._process(0.05)
		await process_frame
	var img4 := root.get_texture().get_image()
	img4.save_png(r85_dir.path_join("r85_04_lobby_prestige_rank_daily_weekly.png"))
	if not brain_dir.is_empty():
		img4.save_png(brain_dir.path_join("r85_04_lobby_prestige_rank_daily_weekly.png"))
	print("[SHOWCASE] Saved r85_04_lobby_prestige_rank_daily_weekly.png size=", img4.get_size())
	mm.queue_free()
	await process_frame
	_cfg.set_ui_language("th", false)
	_cfg.set_colorblind_mode("normal", false)
	_cfg.reset_keybinds_to_default(false)


func _capture_r86_showcase_1080() -> void:
	var r86_dir: String = OUT_DIR.path_join("r86")
	DirAccess.make_dir_recursive_absolute(r86_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	_cfg.set_ui_language("en", false)
	_cfg.set_colorblind_mode("normal", false)
	_cfg.match_mode = "solo"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 20261218
	_cfg.time_of_day = "morning"
	_cfg.selected_class = "hunter"
	_cfg.selected_gender = "female"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_hero_hair = "twin_braids"
	_cfg.selected_hero_hair_color = "golden_straw"
	_cfg.selected_headgear = "elven_crown"
	_cfg.account_xp = 3850
	_cfg._recompute_account_level()
	_cfg.career_wins = 10
	_cfg.explorer_stamps_collected.clear()
	for si in range(10):
		_cfg.explorer_stamps_collected.append(String(_cfg.EXPLORER_STAMP_BOOK_POIS[si]["id"]))
	var rot_s86: Dictionary = _cfg.get_rotating_contracts_for_date("2026-12-18")
	var d_kind_s86: String = String((rot_s86["daily"] as Dictionary)["kind"])
	_cfg.advance_rotating_contracts(d_kind_s86, float((rot_s86["daily"] as Dictionary)["target"]) * 0.7, false, "2026-12-18")

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame

	var lp: Node = gw.local_player
	if is_instance_valid(lp):
		lp.set_ui_blocked(true)
		lp.shards = 410
		lp.weapon_rarity = 3
		lp.ability_rarity = 3
		lp.hp = 1480.0
		lp.armor = 1360.0
		lp.overcharge = 78.0
		var cld: Node3D = gw.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D if gw.world_builder != null else null
		if is_instance_valid(cld):
			cld.visible = false
		if gw.storm_zone != null:
			gw.storm_zone.visible = false
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			gw.hud._apply_core_ui_language()

		# SHOT 1: r86_01_post_match_result_en_retention_strip.png (1920x1080)
		# Full EN Match Result Victory Podium + Localized Stat Tiles + Prestige/Daily/Weekly/Stamp Strip + Prompt Font!
		if gw.hud != null:
			gw.hud.show_match_result(true, _cfg.player_name, 7, 4680, 495.0, 4, 2, [], [], {
				"xp_gained": 420, "level_before": 11, "level_after": 12,
				"class_id": "hunter", "class_xp_gained": 260, "class_lv_before": 6, "class_lv_after": 7,
				"combat_recap": {"elemental_reactions": 4, "perfect_dodges": 5, "armor_breaks": 6, "headshots": 9, "longest_hit_m": 84.5}
			})
		for _f in range(12):
			await process_frame
		var img1 := root.get_texture().get_image()
		img1.save_png(r86_dir.path_join("r86_01_post_match_result_en_retention_strip.png"))
		if not brain_dir.is_empty():
			img1.save_png(brain_dir.path_join("r86_01_post_match_result_en_retention_strip.png"))
		print("[SHOWCASE] Saved r86_01_post_match_result_en_retention_strip.png size=", img1.get_size())
		if gw.hud != null:
			gw.hud._result_overlay.visible = false

		# Freeze bots during visual showcase shots so hero never gets interrupted by stray shots!
		for c_raw in gw.combatants.values():
			if c_raw is Node and is_instance_valid(c_raw) and c_raw != lp:
				(c_raw as Node).set_physics_process(false)
		lp.set_physics_process(false)

		# SHOT 2: r86_02_en_form_action_banners_mounted_slide.png (1920x1080)
		# EN Live HUD Mounted on Royal Road with localized FormActionBanner (Road +12%) + Vault Key Badge (x2) + clean Prompt typography!
		var road_p := Vector3(14.0, 0.0, 6.0)
		road_p.y = float(_terrain_math.get_height(road_p.x, road_p.z)) + 0.12
		lp.global_position = road_p
		lp.hp = 1480.0
		lp.armor = 1360.0
		lp.life_state = 1 # MOUNTED (HUMAN=0, MOUNTED=1, CHICKEN=2)
		lp.is_mount_on_road = true
		lp.mount_spur_timer = 1.4
		lp.vault_keys = 2
		lp._cam_yaw = -0.55
		lp._cam_pitch = -0.14
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation = Vector3(0.0, lp._visual_yaw, 0.0)
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		if lp.has_method("_refresh_state_visuals"):
			lp.call("_refresh_state_visuals")
		if gw.hud != null:
			if "_poi_banner" in gw.hud and gw.hud._poi_banner != null:
				gw.hud._poi_banner.visible = false
			if "_combat_popups" in gw.hud:
				gw.hud._combat_popups.clear()
			if "_feed_entries" in gw.hud:
				gw.hud._feed_entries.clear()
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			gw.hud._update_form_action_banner()
			gw.hud._update_vault_key_badge()
		for _f in range(10):
			await process_frame
		var img2 := root.get_texture().get_image()
		img2.save_png(r86_dir.path_join("r86_02_en_form_action_banners_mounted_slide.png"))
		if not brain_dir.is_empty():
			img2.save_png(brain_dir.path_join("r86_02_en_form_action_banners_mounted_slide.png"))
		print("[SHOWCASE] Saved r86_02_en_form_action_banners_mounted_slide.png size=", img2.get_size())

		# SHOT 3: r86_03_aerodynamic_glider_dive_fov_flare.png (1920x1080)
		# High-altitude Glider Pitch-Dive showcasing widened Aerodynamic FOV (+6.5 deg!), unfurled Mehve wings & crisp EN Wind Glider banner!
		lp.life_state = 0
		lp.is_mount_on_road = false
		lp.mount_spur_timer = 0.0
		lp.vault_keys = 0
		var dive_p := Vector3(52.0, 26.0, -52.0)
		dive_p.y = maxf(dive_p.y, float(_terrain_math.get_height(dive_p.x, dive_p.z)) + 16.0)
		lp.global_position = dive_p
		lp._glider_deploy_cd = 0.0
		lp.try_toggle_glider(true)
		lp.is_gliding = true
		lp.glider_dive_speed_bonus = 0.35
		lp._glider_unfurl_t = 1.0
		lp._cam_yaw = -0.62
		lp._cam_pitch = -0.28
		lp._visual_yaw = lp._cam_yaw + PI
		if lp.has_method("_refresh_state_visuals"):
			lp.call("_refresh_state_visuals")
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation = Vector3(-0.22, lp._visual_yaw, 0.14)
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		if lp.has_method("_update_glider_visual"):
			for _gf in range(10):
				lp.call("_update_glider_visual", 0.12)
		if lp.has_method("_update_dynamic_fov"):
			for _ff in range(12):
				lp.call("_update_dynamic_fov", 0.10)
		gw._vfx_spawn_petal_motes(dive_p + Vector3(0.0, 0.4, 0.0), Color(0.68, 0.96, 1.0), 18, 3.0, 1.4, 1.2)
		if gw.hud != null:
			if "_poi_banner" in gw.hud and gw.hud._poi_banner != null:
				gw.hud._poi_banner.visible = false
			if "_combat_popups" in gw.hud:
				gw.hud._combat_popups.clear()
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			gw.hud._refresh_abilities_and_banners()
		for _f in range(10):
			await process_frame
		var img3 := root.get_texture().get_image()
		img3.save_png(r86_dir.path_join("r86_03_aerodynamic_glider_dive_fov_flare.png"))
		if not brain_dir.is_empty():
			img3.save_png(brain_dir.path_join("r86_03_aerodynamic_glider_dive_fov_flare.png"))
		print("[SHOWCASE] Saved r86_03_aerodynamic_glider_dive_fov_flare.png size=", img3.get_size())

	gw.queue_free()
	await process_frame
	await process_frame

	# SHOT 4: r86_04_duel_match_point_en_hud.png (1920x1080)
	# 1v1 Duel Bo3 Match Point (1-1) Arena with Match Point Scoreboard + EN HUD & Prompt Typography!
	_cfg.match_mode = "duel_1v1"
	_cfg.match_pace = "standard"
	_cfg.world_seed = 20261218
	var gw_d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_d)
	for _f in range(14):
		await process_frame
	var lp_d: Node = gw_d.local_player
	if is_instance_valid(lp_d):
		lp_d.set_ui_blocked(true)
		gw_d.duel_round = 3
		gw_d.duel_wins_to_claim = 2
		gw_d.duel_scores = {1: 1, 2: 1}
		gw_d._update_final_circle_tension()
		if gw_d.hud != null:
			if gw_d.hud._first_match_guide_panel != null:
				gw_d.hud._first_match_guide_panel.visible = false
			gw_d.hud._apply_core_ui_language()
			gw_d.hud.refresh_player_stats(lp_d)
			gw_d.hud.refresh_world_status()
			gw_d.hud._update_duel_scoreboard_panel()
	for _f in range(10):
		await process_frame
	var img4 := root.get_texture().get_image()
	img4.save_png(r86_dir.path_join("r86_04_duel_match_point_en_hud.png"))
	if not brain_dir.is_empty():
		img4.save_png(brain_dir.path_join("r86_04_duel_match_point_en_hud.png"))
	print("[SHOWCASE] Saved r86_04_duel_match_point_en_hud.png size=", img4.get_size())
	gw_d.queue_free()
	await process_frame
	_cfg.match_mode = "solo"
	_cfg.set_ui_language("th", false)
	_cfg.set_colorblind_mode("normal", false)
	_cfg.reset_keybinds_to_default(false)


func _capture_skin_tones_showcase_1080() -> void:
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	var out_dir: String = OUT_DIR.path_join("r86_audit")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)

	# SHOT 1: Live Studio Locker Outfit Tab showing the 10 circular Skin Tone swatches + Warm Caramel hero!
	_cfg.set_ui_language("th", false)
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_headgear = "none"
	_cfg.selected_back_acc = "none"
	_cfg.selected_hero_hair = "outfit_default"
	_cfg.selected_hero_hair_color = "outfit_default"
	_cfg.selected_hero_skin_tone = "warm_caramel"
	var mm := (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm)
	for _f in range(10):
		await process_frame
	mm.call("select_lobby_tab", "locker", false)
	mm.call("select_locker_category", "outfit", false)
	for _f in range(14):
		await process_frame
	var img1 := root.get_texture().get_image()
	img1.save_png(out_dir.path_join("skin_tones_01_locker_ui_live.png"))
	if not brain_dir.is_empty():
		img1.save_png(brain_dir.path_join("skin_tones_01_locker_ui_live.png"))
	print("[SHOWCASE] Saved skin_tones_01_locker_ui_live.png size=", img1.get_size())
	mm.queue_free()
	await process_frame
	await process_frame

	# SHOT 2: Studio Ghibli 7-Hero Skin Tone Lineup (Female & Male across Porcelain Ivory -> Deep Espresso + Moonlit Elf)
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 30.0
	cam.look_at_from_position(Vector3(0.0, 2.05, 8.8), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var lineup := [
		{"g": "female", "cls": "mage", "outfit": "royal_heroine", "tone": "porcelain_ivory", "x": -3.15},
		{"g": "male", "cls": "warrior", "outfit": "royal_hero", "tone": "outfit_default", "x": -2.10},
		{"g": "female", "cls": "hunter", "outfit": "wind_princess", "tone": "honey_gold", "x": -1.05},
		{"g": "male", "cls": "assassin", "outfit": "pazu_sky_navigator", "tone": "warm_caramel", "x": 0.0},
		{"g": "female", "cls": "warrior", "outfit": "kiki_courier", "tone": "cinnamon_bronze", "x": 1.05},
		{"g": "male", "cls": "mage", "outfit": "howl_starlight_wizard", "tone": "deep_espresso", "x": 2.10},
		{"g": "female", "cls": "mage", "outfit": "kaguya_moon_princess", "tone": "moonlit_elf", "x": 3.15},
	]
	for sp in lineup:
		var b: Dictionary = _skin_applier.build_dressed_hero(String(sp["g"]), String(sp["cls"]), String(sp["outfit"]), "royal_azure", false, "none", "none", "outfit_default", "outfit_default", String(sp["tone"]))
		if b["node"] != null:
			var hn := b["node"] as Node3D
			hn.position = Vector3(float(sp["x"]), 0.0, 0.0)
			hn.rotation_degrees = Vector3(0.0, 8.0 if float(sp["x"]) < 0.0 else (-8.0 if float(sp["x"]) > 0.0 else 0.0), 0.0)
			stage.add_child(hn)
			_play_clip(hn, ["Idle", "HumanArmature|Idle"], 0.15)
	for _f in range(10):
		await process_frame
	var img2 := vp.get_texture().get_image()
	img2.save_png(out_dir.path_join("skin_tones_02_hero_lineup_1080p.png"))
	if not brain_dir.is_empty():
		img2.save_png(brain_dir.path_join("skin_tones_02_hero_lineup_1080p.png"))
	print("[SHOWCASE] Saved skin_tones_02_hero_lineup_1080p.png size=", img2.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame
	_cfg.selected_hero_skin_tone = "outfit_default"


func _capture_r87_showcase_1080() -> void:
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	var out_dir: String = OUT_DIR.path_join("r87")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_SHOWCASE_EXPORT_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)

	# SHOT 1: r87_01_smooth_ghibli_bushes_gallery.png (1920x1080)
	# Close-up studio showcase of all 5 re-sculpted smooth Studio Ghibli bushes!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 30.0
	cam.look_at_from_position(Vector3(0.0, 2.35, 7.6), Vector3(0.0, 0.55, 0.0), Vector3.UP)
	var bush_specs := [
		{"path": "res://assets/models/nature/Bush_1.glb", "x": -3.10, "rot": 15.0},
		{"path": "res://assets/models/nature/BushBerries_1.glb", "x": -1.55, "rot": -25.0},
		{"path": "res://assets/models/custom/ghibli_snow_holly_bush.glb", "x": 0.00, "rot": 10.0},
		{"path": "res://assets/models/custom/ghibli_desert_sage_bush.glb", "x": 1.55, "rot": 35.0},
		{"path": "res://assets/models/custom/ghibli_autumn_shrub.glb", "x": 3.10, "rot": -18.0},
	]
	for bs in bush_specs:
		_place_glb_in_stage(String(bs["path"]), stage, Vector3(float(bs["x"]), 0.0, 0.0), Vector3(0.0, float(bs["rot"]), 0.0), 1.15)
	for _f in range(8):
		await process_frame
	var img1 := vp.get_texture().get_image()
	img1.save_png(out_dir.path_join("r87_01_smooth_ghibli_bushes_gallery.png"))
	if not brain_dir.is_empty():
		img1.save_png(brain_dir.path_join("r87_01_smooth_ghibli_bushes_gallery.png"))
	print("[SHOWCASE] Saved r87_01_smooth_ghibli_bushes_gallery.png size=", img1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# Live World shots (2, 3, 4) in Standard Morning Ghibli sunshine!
	_cfg.match_pace = "explore"
	_cfg.match_mode = "solo"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.set_ui_language("th", false)
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.selected_hero_skin_tone = "outfit_default"
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud._photo_mode_hud = true
			gw.hud.refresh_player_stats(lp)

		var cam3 := Camera3D.new()
		cam3.fov = 52.0
		cam3.far = 1400.0
		root.add_child(cam3)
		cam3.current = true

		# SHOT 2: r87_02_alpine_snow_viaduct_clean.png (Frostpeak Snow + Snow Holly Bush + Clean Viaduct Ring!)
		var snow_bush_pt := Vector3(-165.0, float(_terrain_math.get_height(-165.0, -165.0)), -165.0)
		for brec in wb.placed_bush_records:
			if "snow_holly" in String(brec["path"]):
				var bp: Vector3 = brec["pos"]
				if Vector2(bp.x, bp.z).length() > 165.0 and Vector2(bp.x, bp.z).length() < 200.0:
					snow_bush_pt = bp
					break
		var out_dir_v := Vector2(snow_bush_pt.x, snow_bush_pt.z).normalized()
		var cam2_pos := snow_bush_pt - Vector3(out_dir_v.x, 0.0, out_dir_v.y) * 5.2 + Vector3(0.0, 2.2, 0.0)
		cam2_pos.y = maxf(cam2_pos.y, float(_terrain_math.get_height(cam2_pos.x, cam2_pos.z)) + 1.8)
		var look2 := snow_bush_pt + Vector3(out_dir_v.x, 0.0, out_dir_v.y) * 14.0 + Vector3(0.0, 1.4, 0.0)
		cam3.look_at_from_position(cam2_pos, look2, Vector3.UP)
		for _f in range(10):
			await process_frame
		var img2 := root.get_texture().get_image()
		img2.save_png(out_dir.path_join("r87_02_alpine_snow_viaduct_clean.png"))
		if not brain_dir.is_empty():
			img2.save_png(brain_dir.path_join("r87_02_alpine_snow_viaduct_clean.png"))
		print("[SHOWCASE] Saved r87_02_alpine_snow_viaduct_clean.png size=", img2.get_size())

		# SHOT 3: r87_03_river_bridge_zero_clipping.png (Clean Stone Arch River Bridge with 0 trees/bushes clipping!)
		var br0 := wb.find_child("StoneArchBridge_0", true, false) as Node3D
		if br0 != null:
			var bp3: Vector3 = br0.global_position
			var c3_pos := bp3 + Vector3(18.0, 9.5, 16.0)
			cam3.look_at_from_position(c3_pos, bp3 + Vector3(0.0, 1.2, 0.0), Vector3.UP)
			for _f in range(10):
				await process_frame
			var img3 := root.get_texture().get_image()
			img3.save_png(out_dir.path_join("r87_03_river_bridge_zero_clipping.png"))
			if not brain_dir.is_empty():
				img3.save_png(brain_dir.path_join("r87_03_river_bridge_zero_clipping.png"))
			print("[SHOWCASE] Saved r87_03_river_bridge_zero_clipping.png size=", img3.get_size())

		# SHOT 4: r87_04_relocated_observatory_and_dry_relic.png (Relocated StarlightObservatory_0 clear of Viaduct!)
		var obs0 := wb.find_child("StarlightObservatory_0", true, false) as Node3D
		if obs0 != null:
			var op4: Vector3 = obs0.global_position
			var c4_pos := op4 + Vector3(14.0, 7.5, 14.0)
			c4_pos.y = maxf(c4_pos.y, float(_terrain_math.get_height(c4_pos.x, c4_pos.z)) + 4.5)
			cam3.look_at_from_position(c4_pos, op4 + Vector3(0.0, 2.2, 0.0), Vector3.UP)
			for _f in range(10):
				await process_frame
			var img4 := root.get_texture().get_image()
			img4.save_png(out_dir.path_join("r87_04_relocated_observatory_and_dry_relic.png"))
			if not brain_dir.is_empty():
				img4.save_png(brain_dir.path_join("r87_04_relocated_observatory_and_dry_relic.png"))
			print("[SHOWCASE] Saved r87_04_relocated_observatory_and_dry_relic.png size=", img4.get_size())

		cam3.queue_free()
	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"


func _capture_r88_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r88_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)

	# SHOT 1: r88_01_duel_clean_r1_no_early_overdrive.png (Live 1v1 Duel Bo3 Round 1 — Clean FIGHT! banner, ZERO instant 0s Overdrive!)
	_cfg.match_pace = "standard"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.set_ui_language("en", false)
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "royal_heroine"
	_net.start_solo_rival_duel()
	var gw_d: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw_d)
	for _f in range(12):
		await process_frame
	gw_d.duel_countdown_timer = 0.0
	gw_d._duel_round_elapsed = 0.0
	gw_d.is_duel_overdrive = false
	gw_d._process(0.15)
	if gw_d.hud != null:
		if gw_d.hud._first_match_guide_panel != null:
			gw_d.hud._first_match_guide_panel.visible = false
		if gw_d.hud.has_method("show_duel_banner"):
			gw_d.hud.call("show_duel_banner", "⚔️ FIGHT! — ROUND 1 (Rare)", "Clean R1 Start • Overdrive Armed at 45s (Phase 3 Safe!)")
		gw_d.hud.refresh_world_status()
	for _f in range(10):
		await process_frame
	var img1 := root.get_texture().get_image()
	img1.save_png(out_dir.path_join("r88_01_duel_clean_r1_no_early_overdrive.png"))
	if not brain_dir.is_empty():
		img1.save_png(brain_dir.path_join("r88_01_duel_clean_r1_no_early_overdrive.png"))
	print("[SHOWCASE] Saved r88_01_duel_clean_r1_no_early_overdrive.png od=", gw_d.is_duel_overdrive, " size=", img1.get_size())
	gw_d.queue_free()
	await process_frame

	# SHOT 2 & 3: Live World (Forge Tier 4 Max Ability Guard + Phase 3 Mid-Circle Boss Core Crit & Separation)
	_cfg.match_pace = "explore"
	_cfg.match_mode = "solo"
	_cfg.time_of_day = "morning"
	_cfg.set_ui_language("en", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	if is_instance_valid(lp) and gw.world_builder != null:
		lp.set_physics_process(false)
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)

		# SHOT 2: Forge Tier 4 Max Ability & Weapon Guard (disabled MAX ★ button, accurate +6% Starforged copy!)
		lp.weapon_rarity = 3
		lp.ability_rarity = 3
		lp.starforged_weapon = false
		lp.shards = 240
		if gw.forge_ui != null and not gw.world_builder.forges.is_empty():
			gw.forge_ui.open_forge(gw.world_builder.forges[0], lp, false)
			for _f in range(10):
				await process_frame
			var img2 := root.get_texture().get_image()
			img2.save_png(out_dir.path_join("r88_02_forge_t4_ability_max_guard.png"))
			if not brain_dir.is_empty():
				img2.save_png(brain_dir.path_join("r88_02_forge_t4_ability_max_guard.png"))
			print("[SHOWCASE] Saved r88_02_forge_t4_ability_max_guard.png size=", img2.get_size())
			gw.forge_ui.close_forge()
			await process_frame

		# SHOT 3: Phase 3 Mid-Circle Boss vs Warrior Cleave + BossCore Crit Burst!
		if gw.events_director != null:
			var sp_b := Vector3(44.0, float(_terrain_math.get_height(44.0, 28.0)), 28.0)
			var p3b: Node3D = gw.events_director._spawn_mid_circle_world_boss(sp_b)
			if is_instance_valid(p3b):
				lp.class_id = "warrior"
				lp.global_position = p3b.global_position + Vector3(-2.6, 0.0, 3.2)
				lp.rotation.y = atan2(p3b.global_position.x - lp.global_position.x, p3b.global_position.z - lp.global_position.z)
				if gw.has_method("spawn_aoe_ring_all"):
					gw.call("spawn_aoe_ring_all", p3b.global_position + Vector3(0.0, 0.28, 0.0), Color(1.0, 0.86, 0.28), 5.6)
				if gw.has_method("spawn_vfx_burst_all"):
					gw.call("spawn_vfx_burst_all", p3b.call("get_boss_core_world_pos"), Color(1.0, 0.90, 0.34), 2.2)
				if gw.hud != null:
					gw.hud._photo_mode_hud = true
					gw.hud.refresh_player_stats(lp)
				var cam3 := Camera3D.new()
				cam3.fov = 50.0
				cam3.far = 1400.0
				root.add_child(cam3)
				cam3.current = true
				var cpos3: Vector3 = p3b.global_position + Vector3(-8.5, 4.6, 10.5)
				cpos3.y = maxf(cpos3.y, float(_terrain_math.get_height(cpos3.x, cpos3.z)) + 2.4)
				cam3.look_at_from_position(cpos3, p3b.global_position + Vector3(0.0, 2.3, 0.0), Vector3.UP)
				for _f in range(10):
					await process_frame
				var img3 := root.get_texture().get_image()
				img3.save_png(out_dir.path_join("r88_03_phase3_boss_cleave_and_core_crit.png"))
				if not brain_dir.is_empty():
					img3.save_png(brain_dir.path_join("r88_03_phase3_boss_cleave_and_core_crit.png"))
				print("[SHOWCASE] Saved r88_03_phase3_boss_cleave_and_core_crit.png size=", img3.get_size())
				cam3.queue_free()
	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"


func _capture_phase4_finale_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("phase4_finale_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)

	# SHOT 1: r90_01_en_locker_and_hud_clean.png (100% English Display-Layer MainMenu Locker — 0 Thai leaks!)
	_cfg.time_of_day = "morning"
	_cfg.set_ui_language("en", false)
	_cfg.set_colorblind_mode("normal", false)
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "sheeta_sky_captain"
	_cfg.selected_skin = "royal_azure"
	_cfg.selected_hero_hair = "fluffy_twintails"
	_cfg.selected_hero_hair_color = "sakura_rose"
	var mm: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm)
	for _f in range(10):
		await process_frame
	mm.select_lobby_tab("locker", false)
	mm.select_locker_category("outfit", false)
	for _f in range(28):
		mm._process(0.05)
		await process_frame
	var img_r90 := root.get_texture().get_image()
	img_r90.save_png(out_dir.path_join("r90_01_en_locker_and_hud_clean.png"))
	if not brain_dir.is_empty():
		img_r90.save_png(brain_dir.path_join("r90_01_en_locker_and_hud_clean.png"))
	print("[SHOWCASE] Saved r90_01_en_locker_and_hud_clean.png size=", img_r90.get_size())
	mm.queue_free()
	await process_frame

	# SHOTS 2, 3, 4: Live World in Cozy Tour EN (Stone Bridge Ramps, Observatory/Onsen Terraces + Zipline Struts, Cozy Clean HUD + 3D Colorblind + Pooled Petals/Label3D)
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_colorblind_mode("normal", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)

		# SHOT 4 FIRST (with live Cozy EN HUD + Clean View button + Deuteranopia 3D LootPickup + Pooled Petals & CRIT Label3D!)
		_cfg.set_colorblind_mode("deuteranopia", false)
		var stand_p := Vector3(-6.0, float(_terrain_math.get_height(-6.0, 14.5)) + 0.08, 14.5)
		var look_p := Vector3(0.0, float(_terrain_math.get_height(0.0, 0.0)) + 1.8, 0.0)
		var to_p := look_p - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_p.x, -to_p.z)
		lp._cam_pitch = -0.10
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		var pk_sc := load("res://scripts/world/loot_pickup.gd") as GDScript
		var cb_pk: Node3D = pk_sc.new() as Node3D
		cb_pk.set("kind", "weapon")
		cb_pk.set("class_id", "warrior")
		cb_pk.set("rarity", 3)
		cb_pk.position = Vector3(-2.6, float(_terrain_math.get_height(-2.6, 8.8)) + 0.45, 8.8)
		gw.add_child(cb_pk)
		if is_instance_valid(gw.vfx_pool):
			gw.vfx_pool.spawn_petal_motes(Vector3(-2.6, float(_terrain_math.get_height(-2.6, 8.8)) + 1.2, 8.8), Color(1.0, 0.72, 0.88), 16, 2.2, 1.4, 2.5)
			gw.vfx_pool.spawn_floating_label(Vector3(-2.6, float(_terrain_math.get_height(-2.6, 8.8)) + 2.3, 8.8), "CRIT! 480", Color(1.0, 0.86, 0.16), Color(0.18, 0.06, 0.02), 62, 12, 0.6, 2.5, true)
		if gw.hud != null:
			gw.hud._photo_mode_hud = false
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
		for _f in range(12):
			await process_frame
		var img_r92 := root.get_texture().get_image()
		img_r92.save_png(out_dir.path_join("r92_01_cozy_clean_hud_and_25p_perf.png"))
		if not brain_dir.is_empty():
			img_r92.save_png(brain_dir.path_join("r92_01_cozy_clean_hud_and_25p_perf.png"))
		print("[SHOWCASE] Saved r92_01_cozy_clean_hud_and_25p_perf.png size=", img_r92.get_size())
		cb_pk.queue_free()
		_cfg.set_colorblind_mode("normal", false)

		# Switch to clean photo view via toggle_photo_mode_hud() for architectural world shots (R91-1 & R91-2)
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
			gw.hud.refresh_player_stats(lp)
		var cam4 := Camera3D.new()
		cam4.fov = 50.0
		cam4.far = 1400.0
		root.add_child(cam4)
		cam4.current = true

		# SHOT 2: r91_01_stone_bridge_approaches_clean.png (StoneArchBridge_0 dry graded approach ramps + seated abutments + crisp 2-split shadows!)
		var br0 := wb.find_child("StoneArchBridge_0", true, false) as Node3D
		if br0 != null:
			var bp: Vector3 = br0.global_position
			var cpos := bp + Vector3(17.5, 8.0, 15.5)
			cpos.y = maxf(cpos.y, float(_terrain_math.get_height(cpos.x, cpos.z)) + 4.0)
			cam4.look_at_from_position(cpos, bp + Vector3(0.0, 0.8, 0.0), Vector3.UP)
			for _f in range(12):
				await process_frame
			var img_br := root.get_texture().get_image()
			img_br.save_png(out_dir.path_join("r91_01_stone_bridge_approaches_clean.png"))
			if not brain_dir.is_empty():
				img_br.save_png(brain_dir.path_join("r91_01_stone_bridge_approaches_clean.png"))
			print("[SHOWCASE] Saved r91_01_stone_bridge_approaches_clean.png size=", img_br.get_size())

		# SHOT 3: r91_02_observatory_onsen_terraces_zipline.png (Flat-terraced StarlightObservatory_0 + Viaduct + Zipline cross-braces unobstructed!)
		var obs0 := wb.find_child("StarlightObservatory_0", true, false) as Node3D
		if obs0 != null:
			var op: Vector3 = obs0.global_position
			var cpos2 := op + Vector3(-13.5, 5.8, 12.0)
			cpos2.y = maxf(cpos2.y, float(_terrain_math.get_height(cpos2.x, cpos2.z)) + 3.8)
			cam4.look_at_from_position(cpos2, op + Vector3(0.0, 1.8, 0.0), Vector3.UP)
			for _f in range(12):
				await process_frame
			var img_obs := root.get_texture().get_image()
			img_obs.save_png(out_dir.path_join("r91_02_observatory_onsen_terraces_zipline.png"))
			if not brain_dir.is_empty():
				img_obs.save_png(brain_dir.path_join("r91_02_observatory_onsen_terraces_zipline.png"))
			print("[SHOWCASE] Saved r91_02_observatory_onsen_terraces_zipline.png size=", img_obs.get_size())

		cam4.queue_free()
	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_ui_language("th", false)


func _capture_r93_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r93_v11_sprint1_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r93_02_ghibli_village_props_showcase.png — All 6 upgraded Ghibli village GLBs side-by-side!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 30.0
	cam.look_at_from_position(Vector3(0.0, 2.35, 8.2), Vector3(0.0, 0.52, 0.0), Vector3.UP)
	var prop_specs := [
		{"path": "res://assets/models/village/Rock_1.glb", "pos": Vector3(-3.30, 0.0, 0.15), "rot": 22.0, "sc": 1.15},
		{"path": "res://assets/models/village/Rock_2.glb", "pos": Vector3(-2.05, 0.0, -0.10), "rot": -18.0, "sc": 1.15},
		{"path": "res://assets/models/village/Rock_3.glb", "pos": Vector3(-0.78, 0.0, 0.25), "rot": 14.0, "sc": 1.15},
		{"path": "res://assets/models/village/Barrel.glb", "pos": Vector3(0.45, 0.0, 0.10), "rot": 18.0, "sc": 1.35},
		{"path": "res://assets/models/village/Crate.glb", "pos": Vector3(1.52, 0.0, 0.12), "rot": -22.0, "sc": 1.32},
		{"path": "res://assets/models/village/Cart.glb", "pos": Vector3(3.05, 0.0, -0.05), "rot": -38.0, "sc": 0.96},
	]
	for ps in prop_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_props := vp.get_texture().get_image()
	img_props.save_png(out_dir.path_join("r93_02_ghibli_village_props_showcase.png"))
	if not brain_dir.is_empty():
		img_props.save_png(brain_dir.path_join("r93_02_ghibli_village_props_showcase.png"))
	print("[SHOWCASE] Saved r93_02_ghibli_village_props_showcase.png size=", img_props.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOT 2 (MainMenu Settings + Gamepad Focus Ring): r93_04_gamepad_settings_and_ui_focus.png
	_cfg.time_of_day = "morning"
	_cfg.set_ui_language("en", false)
	_cfg.set_colorblind_mode("normal", false)
	_cfg.set_gamepad_glyph_style("playstation", false)
	_cfg.set_active_input_device("gamepad", 0)
	var mm: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm)
	for _f in range(10):
		await process_frame
	mm.select_lobby_tab("settings", false)
	for _f in range(6):
		await process_frame
	var gp_card := mm.find_child("GamepadSettingsCard", true, false) as Control
	var gp_opt := mm.find_child("GamepadGlyphOption", true, false) as Control
	var scroll_p := gp_card.get_parent() if gp_card != null else null
	while scroll_p != null and not (scroll_p is ScrollContainer):
		scroll_p = scroll_p.get_parent()
	if scroll_p is ScrollContainer and gp_card != null:
		(scroll_p as ScrollContainer).ensure_control_visible(gp_card)
	if gp_opt != null:
		gp_opt.grab_focus()
	for _f in range(20):
		mm._process(0.05)
		await process_frame
	var img_gp_ui := root.get_texture().get_image()
	img_gp_ui.save_png(out_dir.path_join("r93_04_gamepad_settings_and_ui_focus.png"))
	if not brain_dir.is_empty():
		img_gp_ui.save_png(brain_dir.path_join("r93_04_gamepad_settings_and_ui_focus.png"))
	print("[SHOWCASE] Saved r93_04_gamepad_settings_and_ui_focus.png size=", img_gp_ui.get_size())
	mm.queue_free()
	await process_frame

	# SHOTS 3 & 4 (Live World): Gamepad HUD Glyphs + Triplanar Frostpeak/Caldera Cliffs!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_gamepad_glyph_style("xbox", false)
	_cfg.set_active_input_device("gamepad", 0)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
		# SHOT 3: r93_03_gamepad_hud_glyphs_in_world.png (Unobstructed Hero + Crown Forge + Upgraded Barrel/Crate/Cart + Xbox Gamepad HUD Badge & Glyphs!)
		var stand_f := Vector3(-1.2, float(_terrain_math.get_height(-1.2, 8.6)) + 0.08, 8.6)
		var look_f := Vector3(-3.2, float(_terrain_math.get_height(-3.2, -2.0)) + 1.5, -2.0)
		var to_f := look_f - stand_f
		lp.global_position = stand_f
		lp._cam_yaw = atan2(-to_f.x, -to_f.z)
		lp._cam_pitch = -0.10
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if gw.hud != null:
			gw.hud._photo_mode_hud = false
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.set_interaction_prompt(_cfg.tr_keyed("[{interact}] Open Crown Forge • Craft Legendary Gear", "[{interact}] เปิดเตาหลอม Crown Forge"))
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
		for _f in range(14):
			await process_frame
		var img_gp_hud := root.get_texture().get_image()
		img_gp_hud.save_png(out_dir.path_join("r93_03_gamepad_hud_glyphs_in_world.png"))
		if not brain_dir.is_empty():
			img_gp_hud.save_png(brain_dir.path_join("r93_03_gamepad_hud_glyphs_in_world.png"))
		print("[SHOWCASE] Saved r93_03_gamepad_hud_glyphs_in_world.png size=", img_gp_hud.get_size())

		# SHOT 4: r93_01_triplanar_cliffs_frostpeak_caldera.png (Steep Frostpeak Alpine Mountain Cliffs + Caldera Rim Triplanar Strata!)
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
			gw.hud.call("_on_gameplay_settings_changed")
		var cam_c := Camera3D.new()
		cam_c.fov = 48.0
		cam_c.far = 1400.0
		root.add_child(cam_c)
		cam_c.current = true
		# Position looking squarely across steep Calcifer Caldera basalt escarpment + Frostpeak alpine cliff strata (rock_blend > 0.6)!
		var cp_c := Vector3(-16.0, float(_terrain_math.get_height(-16.0, -238.0)) + 15.0, -238.0)
		var tg_c := Vector3(18.0, float(_terrain_math.get_height(18.0, -322.0)) + 6.0, -322.0)
		cam_c.look_at_from_position(cp_c, tg_c, Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_cliffs := root.get_texture().get_image()
		img_cliffs.save_png(out_dir.path_join("r93_01_triplanar_cliffs_frostpeak_caldera.png"))
		if not brain_dir.is_empty():
			img_cliffs.save_png(brain_dir.path_join("r93_01_triplanar_cliffs_frostpeak_caldera.png"))
		print("[SHOWCASE] Saved r93_01_triplanar_cliffs_frostpeak_caldera.png size=", img_cliffs.get_size())
		cam_c.queue_free()
	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_active_input_device("kbm")
	_cfg.set_gamepad_glyph_style("auto", false)
	_cfg.set_ui_language("th", false)


func _capture_r94_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r94_v11_sprint2_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r94_01_ghibli_town_and_chest_props_gallery.png — All 8 upgraded in-place town & treasure chest GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 2.85, 11.4), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var p94_specs := [
		{"path": "res://assets/models/props/banner_blue.glb", "pos": Vector3(-3.85, 0.0, -1.10), "rot": 18.0, "sc": 0.85},
		{"path": "res://assets/models/village/Well.glb", "pos": Vector3(-2.15, 0.0, -0.55), "rot": 24.0, "sc": 1.15},
		{"path": "res://assets/models/village/MarketStand_1.glb", "pos": Vector3(0.05, 0.0, -0.75), "rot": 12.0, "sc": 1.15},
		{"path": "res://assets/models/props/banner_red.glb", "pos": Vector3(2.20, 0.0, -1.10), "rot": -16.0, "sc": 0.85},
		{"path": "res://assets/models/props/torch_lit.glb", "pos": Vector3(3.55, 0.0, -0.35), "rot": -20.0, "sc": 1.20},
		{"path": "res://assets/models/village/Bonfire_Lit.glb", "pos": Vector3(-2.40, 0.0, 1.35), "rot": 10.0, "sc": 1.35},
		{"path": "res://assets/models/props/chest.glb", "pos": Vector3(-0.45, 0.0, 1.45), "rot": 18.0, "sc": 0.82},
		{"path": "res://assets/models/props/chest_gold.glb", "pos": Vector3(1.55, 0.0, 1.45), "rot": -18.0, "sc": 0.82},
	]
	for ps in p94_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r94_01_ghibli_town_and_chest_props_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r94_01_ghibli_town_and_chest_props_gallery.png"))
	print("[SHOWCASE] Saved r94_01_ghibli_town_and_chest_props_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3, 4 (Live World): Crown Forge Town Overhaul, Post-Match Combat Timeline Victory, Spectator Free Tactical Drone Cam!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null:
			if gw.hud._first_match_guide_panel != null:
				gw.hud._first_match_guide_panel.visible = false
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)

		# SHOT 2: r94_02_crown_forge_town_square_overhaul.png (Clean View of revamped Crown Forge plaza with Well, Guild Banners, Street Lanterns, Bonfire, Chests, Barrel/Crate/Cart!)
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var cam_t := Camera3D.new()
		cam_t.fov = 50.0
		cam_t.far = 1400.0
		root.add_child(cam_t)
		cam_t.current = true
		var cp_t := Vector3(-8.2, float(_terrain_math.get_height(-8.2, 15.2)) + 5.2, 15.2)
		var tg_t := Vector3(0.5, float(_terrain_math.get_height(0.5, -1.5)) + 2.0, -1.5)
		cam_t.look_at_from_position(cp_t, tg_t, Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_town := root.get_texture().get_image()
		img_town.save_png(out_dir.path_join("r94_02_crown_forge_town_square_overhaul.png"))
		if not brain_dir.is_empty():
			img_town.save_png(brain_dir.path_join("r94_02_crown_forge_town_square_overhaul.png"))
		print("[SHOWCASE] Saved r94_02_crown_forge_town_square_overhaul.png size=", img_town.get_size())
		cam_t.queue_free()

		# SHOT 3: r94_04_spectator_free_tactical_cam_hud.png (Live Spectator Free Tactical Drone Cam soaring above Crown Forge!)
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		lp.life_state = 3 # Combatant.LifeState.ELIMINATED
		lp.toggle_spectate_free_cam(1)
		if lp._cam_pivot != null:
			lp._cam_pivot.global_position = Vector3(-14.0, float(_terrain_math.get_height(-14.0, 22.0)) + 14.5, 22.0)
			lp._cam_yaw = atan2(14.0, -22.0)
			lp._cam_pitch = -0.44
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		if gw.hud != null:
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.force_spectator_preview = true
			gw.hud._spectator_preview_info = {
				"active": true, "target_id": 102, "target_name": "Kiki (Sky Mage)", "target_class": "mage",
				"target_team": 0, "is_teammate": true, "hp": 1240, "max_hp": 1500, "armor": 680, "max_armor": 900,
				"kills": 4, "shards": 85, "can_forge_revive": true, "forge_revive_in_progress": false,
				"forge_revive_progress": 0.0, "nearest_forge_name": "Crown Forge", "nearest_forge_dist_m": 24,
				"cheer_cd": 0.0, "free_cam": true, "zoom": 4.6
			}
			gw.hud.call("_update_spectator_hud_panel")
		for _f in range(12):
			await process_frame
		var img_spec := root.get_texture().get_image()
		img_spec.save_png(out_dir.path_join("r94_04_spectator_free_tactical_cam_hud.png"))
		if not brain_dir.is_empty():
			img_spec.save_png(brain_dir.path_join("r94_04_spectator_free_tactical_cam_hud.png"))
		print("[SHOWCASE] Saved r94_04_spectator_free_tactical_cam_hud.png size=", img_spec.get_size())

		# SHOT 4: r94_03_match_combat_timeline_victory.png (Post-Match Victory Screen EN with Timestamped Match Combat Timeline Highlight Strip!)
		lp.life_state = 0
		lp.reset_camera_to_self()
		if gw.hud != null:
			gw.hud.force_spectator_preview = false
			gw.hud.call("_update_spectator_hud_panel")
			var tl_sc := load("res://scripts/services/match_timeline_tracker.gd") as GDScript
			var tl_demo: Object = tl_sc.new()
			tl_demo.call("record_event", "elim", 28.0, "First Blood", "สังหารแรก", 3)
			tl_demo.call("record_event", "forge_craft", 54.0, "Mythic Forge", "หลอมอาวุธตำนาน", 2)
			tl_demo.call("record_event", "chicken_clutch", 92.0, "Chicken Clutch!", "รอดตายร่างไก่!", 4)
			tl_demo.call("record_event", "boss_slay", 134.0, "Boss Slain!", "โค่นบอสโลก!", 5)
			tl_demo.call("record_event", "victory", 168.0, "Victory Royale!", "คว้าชัยชนะ!", 5)
			var tl_hi: Array = tl_demo.call("get_highlights", 5) as Array
			gw.hud.show_match_result(true, "Hero", 7, 3420, 168.0, 3, 2, [], [
				["👑 Crown Champion", Color(1.0, 0.84, 0.24)],
				["🐉 Boss Slayer", Color(0.84, 0.56, 1.0)],
				["🐥 Clutch Survivor", Color(0.42, 0.96, 0.64)]
			], {
				"xp_gained": 420, "mastery_xp_gained": 210, "class_id": "hunter",
				"combat_recap": {"elemental_reactions": 4, "perfect_dodges": 3, "armor_breaks": 5, "headshots": 6, "longest_hit_m": 64.2},
				"match_timeline": tl_hi
			})
		for _f in range(16):
			await process_frame
		var img_tl := root.get_texture().get_image()
		img_tl.save_png(out_dir.path_join("r94_03_match_combat_timeline_victory.png"))
		if not brain_dir.is_empty():
			img_tl.save_png(brain_dir.path_join("r94_03_match_combat_timeline_victory.png"))
		print("[SHOWCASE] Saved r94_03_match_combat_timeline_victory.png size=", img_tl.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_ui_language("th", false)


func _capture_r95_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r95_v11_sprint3_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r95_01_ghibli_forest_trees_and_belltower_gallery.png — All 7 Ghibli Forest Trees + Bell Tower!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.1, 4.4, 19.2), Vector3(0.1, 2.0, 0.0), Vector3.UP)
	var p95_specs := [
		{"path": "res://assets/models/nature/CommonTree_1.glb", "pos": Vector3(-6.8, 0.0, -0.4), "rot": 18.0, "sc": 1.04},
		{"path": "res://assets/models/nature/CommonTree_2.glb", "pos": Vector3(-4.9, 0.0, -0.9), "rot": -22.0, "sc": 0.94},
		{"path": "res://assets/models/nature/CommonTree_3.glb", "pos": Vector3(-3.1, 0.0, -0.3), "rot": 12.0, "sc": 0.90},
		{"path": "res://assets/models/village/Bell_Tower.glb", "pos": Vector3(-0.3, 0.0, -0.6), "rot": 22.0, "sc": 0.96},
		{"path": "res://assets/models/nature/BirchTree_1.glb", "pos": Vector3(2.2, 0.0, -0.3), "rot": -14.0, "sc": 0.90},
		{"path": "res://assets/models/nature/BirchTree_2.glb", "pos": Vector3(3.8, 0.0, -0.9), "rot": 24.0, "sc": 0.86},
		{"path": "res://assets/models/nature/CommonTree_Autumn_1.glb", "pos": Vector3(5.4, 0.0, -0.2), "rot": -18.0, "sc": 1.02},
		{"path": "res://assets/models/nature/CommonTree_Autumn_2.glb", "pos": Vector3(7.1, 0.0, -0.8), "rot": 16.0, "sc": 0.92},
	]
	for ps in p95_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r95_01_ghibli_forest_trees_and_belltower_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r95_01_ghibli_forest_trees_and_belltower_gallery.png"))
	print("[SHOWCASE] Saved r95_01_ghibli_forest_trees_and_belltower_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3, 4 (Live World): Forest Vista, Crown Forge Bell Tower Close-Up, Practice Sandbox Live DPS Telemetry!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		# SHOT 2: r95_02_emerald_birch_autumn_forest_vista.png (Clean Ghibli Emerald Oak + Silver Birch + Sunstone Autumn Forest Vista!)
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var cam_v := Camera3D.new()
		cam_v.fov = 52.0
		cam_v.far = 1400.0
		root.add_child(cam_v)
		cam_v.current = true
		# Pass 2: Elevated unobstructed ridge vantage well above tree canopies (+22m) overlooking Emerald Oak + Birch + Sunstone Autumn Forest!
		var cp_v := Vector3(112.0, float(_terrain_math.get_height(112.0, 56.0)) + 22.0, 56.0)
		var tg_v := Vector3(198.0, float(_terrain_math.get_height(198.0, -24.0)) + 4.0, -24.0)
		cam_v.look_at_from_position(cp_v, tg_v, Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_vis := root.get_texture().get_image()
		img_vis.save_png(out_dir.path_join("r95_02_emerald_birch_autumn_forest_vista.png"))
		if not brain_dir.is_empty():
			img_vis.save_png(brain_dir.path_join("r95_02_emerald_birch_autumn_forest_vista.png"))
		print("[SHOWCASE] Saved r95_02_emerald_birch_autumn_forest_vista.png size=", img_vis.get_size())

		# SHOT 3: r95_03_crown_forge_bell_tower_closeup.png (Hero shot of Crown Forge Bell Tower at (-14, h, +11)!)
		var crown_c: Vector3 = _cfg.POI_LOCATIONS[0]["pos"]
		var bt_pos := Vector3(crown_c.x - 14.0, float(_terrain_math.get_height(crown_c.x - 14.0, crown_c.z + 11.0)), crown_c.z + 11.0)
		var cp_b := bt_pos + Vector3(11.5, 7.2, 13.0)
		var tg_b := bt_pos + Vector3(0.0, 6.2, 0.0)
		cam_v.fov = 44.0
		cam_v.look_at_from_position(cp_b, tg_b, Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_bt := root.get_texture().get_image()
		img_bt.save_png(out_dir.path_join("r95_03_crown_forge_bell_tower_closeup.png"))
		if not brain_dir.is_empty():
			img_bt.save_png(brain_dir.path_join("r95_03_crown_forge_bell_tower_closeup.png"))
		print("[SHOWCASE] Saved r95_03_crown_forge_bell_tower_closeup.png size=", img_bt.get_size())
		cam_v.queue_free()

		# SHOT 4: r95_04_practice_sandbox_live_dps_meter.png (EN Practice Range + Training Dummies + Sparring Knight + Upgraded PracticeDpsTelemetryBox!)
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var stand_p := Vector3(crown_c.x - 10.5, float(_terrain_math.get_height(crown_c.x - 10.5, crown_c.z + 5.8)) + 0.08, crown_c.z + 5.8)
		var look_p := Vector3(crown_c.x - 15.2, float(_terrain_math.get_height(crown_c.x - 15.2, crown_c.z + 0.5)) + 1.5, crown_c.z + 0.5)
		var to_p := look_p - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_p.x, -to_p.z)
		lp._cam_pitch = -0.08
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		gw.call("sandbox_toggle_sparring_bot")
		if gw.combatants.has(888):
			var sbot95: Node3D = gw.combatants[888] as Node3D
			if is_instance_valid(sbot95):
				sbot95.set_physics_process(false)
				var sp_pos := Vector3(crown_c.x - 12.2, float(_terrain_math.get_height(crown_c.x - 12.2, crown_c.z + 2.8)) + 0.06, crown_c.z + 2.8)
				sbot95.global_position = sp_pos
		gw.call("reset_practice_dps", false)
		gw.call("on_training_dummy_damaged", lp, 320.0, true, false)
		gw.call("on_training_dummy_damaged", lp, 240.0, false, false)
		gw.call("record_practice_damage", 485.0, true, false, "sparring_bot")
		if gw.hud != null:
			gw.hud.call("_on_gameplay_settings_changed")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", false)
			gw.hud.call("_update_practice_sandbox_panel")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
		for _f in range(14):
			await process_frame
		var img_dps := root.get_texture().get_image()
		img_dps.save_png(out_dir.path_join("r95_04_practice_sandbox_live_dps_meter.png"))
		if not brain_dir.is_empty():
			img_dps.save_png(brain_dir.path_join("r95_04_practice_sandbox_live_dps_meter.png"))
		print("[SHOWCASE] Saved r95_04_practice_sandbox_live_dps_meter.png size=", img_dps.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_ui_language("th", false)


func _capture_r96_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r96_v11_sprint4_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r96_01_ghibli_village_buildings_gallery.png — ALL 8 upgraded village architecture GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.2, 7.6, 26.2), Vector3(0.2, 1.8, -0.4), Vector3.UP)
	var p96_specs := [
		{"path": "res://assets/models/village/Inn.glb", "pos": Vector3(-6.8, 0.0, -3.6), "rot": 20.0, "sc": 0.90},
		{"path": "res://assets/models/village/Mill.glb", "pos": Vector3(-1.8, 0.0, -3.8), "rot": 12.0, "sc": 0.94},
		{"path": "res://assets/models/village/Blacksmith.glb", "pos": Vector3(3.4, 0.0, -3.4), "rot": -16.0, "sc": 0.94},
		{"path": "res://assets/models/village/Stable.glb", "pos": Vector3(8.2, 0.0, -1.6), "rot": -28.0, "sc": 0.78},
		{"path": "res://assets/models/village/House_1.glb", "pos": Vector3(-7.6, 0.0, 2.8), "rot": 24.0, "sc": 0.88},
		{"path": "res://assets/models/village/House_2.glb", "pos": Vector3(-3.6, 0.0, 3.0), "rot": 14.0, "sc": 0.86},
		{"path": "res://assets/models/village/House_3.glb", "pos": Vector3(0.6, 0.0, 3.2), "rot": -14.0, "sc": 0.94},
		{"path": "res://assets/models/village/Fence.glb", "pos": Vector3(4.2, 0.20, 3.6), "rot": -12.0, "sc": 2.4},
	]
	for ps in p96_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r96_01_ghibli_village_buildings_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r96_01_ghibli_village_buildings_gallery.png"))
	print("[SHOWCASE] Saved r96_01_ghibli_village_buildings_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOT 2 (MainMenu Lobby): r96_03_lobby_realm_modifiers_selector.png — EN Lobby Match Options Drawer w/ RealmModifierOption!
	_cfg.time_of_day = "morning"
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("sky_leap", false)
	var mm: Control = (load("res://scenes/main_menu.tscn") as PackedScene).instantiate() as Control
	root.add_child(mm)
	for _f in range(10):
		await process_frame
	mm.call("set_match_options_expanded", true, false)
	mm.call("_refresh_realm_modifier_ui")
	for _f in range(10):
		await process_frame
	var img_mm := root.get_texture().get_image()
	img_mm.save_png(out_dir.path_join("r96_03_lobby_realm_modifiers_selector.png"))
	if not brain_dir.is_empty():
		img_mm.save_png(brain_dir.path_join("r96_03_lobby_realm_modifiers_selector.png"))
	print("[SHOWCASE] Saved r96_03_lobby_realm_modifiers_selector.png size=", img_mm.get_size())
	mm.queue_free()
	await process_frame

	# SHOTS 3 & 4 (Live World): Crown Forge Blacksmith Overhaul + Live Sky-Leap Realm Modifier HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("sky_leap", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		# SHOT 3: r96_02_crown_forge_blacksmith_overhaul.png — Sunlit hero shot of the upgraded Ghibli Blacksmith.glb in Crown Forge!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var crown_c: Vector3 = _cfg.POI_LOCATIONS[0]["pos"]
		var bs_pos := Vector3(crown_c.x - 10.5, float(_terrain_math.get_height(crown_c.x - 10.5, crown_c.z - 8.5)), crown_c.z - 8.5)
		var cam_bs := Camera3D.new()
		cam_bs.fov = 44.0
		cam_bs.far = 1400.0
		root.add_child(cam_bs)
		cam_bs.current = true
		var cp_bs := bs_pos + Vector3(3.2, 5.2, 13.8)
		var tg_bs := bs_pos + Vector3(-1.2, 3.2, 0.0)
		cam_bs.look_at_from_position(cp_bs, tg_bs, Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_bs := root.get_texture().get_image()
		img_bs.save_png(out_dir.path_join("r96_02_crown_forge_blacksmith_overhaul.png"))
		if not brain_dir.is_empty():
			img_bs.save_png(brain_dir.path_join("r96_02_crown_forge_blacksmith_overhaul.png"))
		print("[SHOWCASE] Saved r96_02_crown_forge_blacksmith_overhaul.png size=", img_bs.get_size())
		cam_bs.queue_free()

		# SHOT 4: r96_04_realm_modifier_live_hud_sky_leap.png — Live EN World with Hero mid-air Sky-Leap + RealmModifierHudBadge in TopRightDock!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var stand_l := Vector3(crown_c.x - 1.5, float(_terrain_math.get_height(crown_c.x - 1.5, crown_c.z + 11.2)) + 2.8, crown_c.z + 11.2)
		var look_l := Vector3(crown_c.x - 9.5, float(_terrain_math.get_height(crown_c.x - 9.5, crown_c.z - 8.5)) + 2.6, crown_c.z - 8.5)
		var to_l := look_l - stand_l
		lp.global_position = stand_l
		lp._cam_yaw = atan2(-to_l.x, -to_l.z)
		lp._cam_pitch = -0.08
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
		for _f in range(14):
			await process_frame
		var img_hud := root.get_texture().get_image()
		img_hud.save_png(out_dir.path_join("r96_04_realm_modifier_live_hud_sky_leap.png"))
		if not brain_dir.is_empty():
			img_hud.save_png(brain_dir.path_join("r96_04_realm_modifier_live_hud_sky_leap.png"))
		print("[SHOWCASE] Saved r96_04_realm_modifier_live_hud_sky_leap.png size=", img_hud.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r97_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r97_v11_sprint5_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r97_01_ghibli_core_interactables_gallery.png — ALL 9 upgraded core interactables & final props!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.0, 5.2, 18.8), Vector3(0.0, 1.4, -0.4), Vector3.UP)
	var p97_specs := [
		{"path": "res://assets/models/props/pillar_decorated.glb", "pos": Vector3(-6.2, 0.0, -2.4), "rot": 18.0, "sc": 0.90},
		{"path": "res://assets/models/custom/arcane_shrine.glb", "pos": Vector3(-3.2, 0.0, -2.2), "rot": 14.0, "sc": 1.05},
		{"path": "res://assets/models/custom/forge_anvil_altar.glb", "pos": Vector3(0.6, 0.0, -2.6), "rot": -16.0, "sc": 0.85},
		{"path": "res://assets/models/custom/poi_signpost_lantern.glb", "pos": Vector3(4.6, 0.0, -2.0), "rot": -18.0, "sc": 1.05},
		{"path": "res://assets/models/custom/arcane_jump_pad.glb", "pos": Vector3(-4.4, 0.15, 2.2), "rot": 12.0, "sc": 0.78},
		{"path": "res://assets/models/custom/golden_relic_chest.glb", "pos": Vector3(-1.0, 0.25, 2.4), "rot": 12.0, "sc": 1.05},
		{"path": "res://assets/models/custom/mythic_dragon_chest.glb", "pos": Vector3(1.6, 0.28, 2.4), "rot": -14.0, "sc": 1.05},
		{"path": "res://assets/models/props/bottle_A_green.glb", "pos": Vector3(3.8, 0.0, 2.8), "rot": 0.0, "sc": 1.45},
		{"path": "res://assets/models/custom/loot_orb.glb", "pos": Vector3(5.2, 0.82, 2.8), "rot": 22.0, "sc": 1.85},
	]
	for ps in p97_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r97_01_ghibli_core_interactables_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r97_01_ghibli_core_interactables_gallery.png"))
	print("[SHOWCASE] Saved r97_01_ghibli_core_interactables_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3, 4 (Live World): Crown Forge Altar Close-up, Meadow Shrine/JumpPad/Chests Diorama, Post-Match Nemesis Avenged Victory!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		# SHOT 2: r97_02_crown_forge_altar_and_shrine_closeup.png — Crown Forge Anvil Altar hero close-up!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var crown_c: Vector3 = _cfg.POI_LOCATIONS[0]["pos"]
		var cf_h: float = float(_terrain_math.get_height(crown_c.x, crown_c.z))
		var cam_f := Camera3D.new()
		cam_f.fov = 44.0
		cam_f.far = 1400.0
		root.add_child(cam_f)
		cam_f.current = true
		cam_f.look_at_from_position(Vector3(crown_c.x + 5.6, cf_h + 3.4, crown_c.z + 6.4), Vector3(crown_c.x - 1.2, cf_h + 1.4, crown_c.z - 0.8), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_cf := root.get_texture().get_image()
		img_cf.save_png(out_dir.path_join("r97_02_crown_forge_altar_and_shrine_closeup.png"))
		if not brain_dir.is_empty():
			img_cf.save_png(brain_dir.path_join("r97_02_crown_forge_altar_and_shrine_closeup.png"))
		print("[SHOWCASE] Saved r97_02_crown_forge_altar_and_shrine_closeup.png size=", img_cf.get_size())

		# SHOT 3: r97_03_shrine_jumppad_and_dragon_chest_world.png — Live meadow showcase of Shrine, JumpPad, Relic/Dragon Chests & Signpost!
		var dio_root := Node3D.new()
		dio_root.name = "R97LiveMeadowDiorama"
		gw.add_child(dio_root)
		var base_xz := Vector2(-42.0, 48.0)
		var dio_items := [
			{"p": "res://assets/models/custom/arcane_shrine.glb", "ox": 0.0, "oz": -2.4, "rot": 10.0, "sc": 1.15, "rad": 1.35},
			{"p": "res://assets/models/custom/arcane_jump_pad.glb", "ox": -4.6, "oz": 0.4, "rot": 0.0, "sc": 0.85, "rad": 1.75},
			{"p": "res://assets/models/custom/golden_relic_chest.glb", "ox": 3.4, "oz": -0.4, "rot": -20.0, "sc": 1.15, "rad": 0.78},
			{"p": "res://assets/models/custom/mythic_dragon_chest.glb", "ox": 5.4, "oz": 1.4, "rot": -32.0, "sc": 1.15, "rad": 0.88},
			{"p": "res://assets/models/custom/poi_signpost_lantern.glb", "ox": -2.8, "oz": -3.2, "rot": 22.0, "sc": 1.15, "rad": 0.35},
			{"p": "res://assets/models/props/bottle_A_green.glb", "ox": 1.2, "oz": 1.2, "rot": 0.0, "sc": 1.4, "rad": 0.25},
			{"p": "res://assets/models/custom/loot_orb.glb", "ox": -1.2, "oz": 1.4, "rot": 18.0, "sc": 1.6, "y_off": 0.9, "rad": 0.3},
		]
		for di in dio_items:
			var dx: float = base_xz.x + float(di["ox"])
			var dz: float = base_xz.y + float(di["oz"])
			var drad: float = float(di.get("rad", 0.5))
			var dy: float = float(_terrain_math.get_height(dx, dz))
			for ri in range(8):
				var ra: float = (float(ri) / 8.0) * TAU
				dy = maxf(dy, float(_terrain_math.get_height(dx + cos(ra) * drad, dz + sin(ra) * drad)))
			dy += float(di.get("y_off", 0.0))
			_place_glb_in_stage(String(di["p"]), dio_root, Vector3(dx, dy, dz), Vector3(0.0, float(di["rot"]), 0.0), float(di["sc"]))
		var mid_h: float = float(_terrain_math.get_height(base_xz.x, base_xz.y))
		cam_f.fov = 44.0
		cam_f.look_at_from_position(Vector3(base_xz.x + 1.2, mid_h + 4.4, base_xz.y + 11.2), Vector3(base_xz.x + 0.4, mid_h + 1.3, base_xz.y - 0.8), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_dio := root.get_texture().get_image()
		img_dio.save_png(out_dir.path_join("r97_03_shrine_jumppad_and_dragon_chest_world.png"))
		if not brain_dir.is_empty():
			img_dio.save_png(brain_dir.path_join("r97_03_shrine_jumppad_and_dragon_chest_world.png"))
		print("[SHOWCASE] Saved r97_03_shrine_jumppad_and_dragon_chest_world.png size=", img_dio.get_size())
		dio_root.queue_free()
		cam_f.queue_free()

		# SHOT 4: r97_04_nemesis_avenged_postmatch_rivalry.png — Live EN Post-Match Victory Screen w/ Nemesis Avenged & King-Slayer Rivalry Strip!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		if gw.hud != null:
			var tl_sc := load("res://scripts/services/match_timeline_tracker.gd") as GDScript
			var tl_demo: Object = tl_sc.new()
			tl_demo.call("record_event", "elim", 26.0, "First Blood", "สังหารแรก", 3)
			tl_demo.call("record_event", "elim", 64.0, "King-Slayer!", "โค่นราชา!", 4)
			tl_demo.call("record_event", "elim", 112.0, "Nemesis Avenged!", "ล้างแค้นคู่ปรับ!", 4)
			tl_demo.call("record_event", "boss_slay", 148.0, "Boss Slain!", "โค่นบอสโลก!", 5)
			tl_demo.call("record_event", "victory", 182.0, "Victory Royale!", "คว้าชัยชนะ!", 5)
			var nem_sc := load("res://scripts/services/nemesis_rival_service.gd") as GDScript
			var nem_demo: Object = nem_sc.new()
			nem_demo.call("record_damage", 201, 1, 340.0, "Baron Crimson")
			nem_demo.call("record_elimination", 1, 201, "Hero", "Baron Crimson", true)
			var rv_str: String = String(nem_demo.call("get_post_match_rivalry_summary", 1, true))
			gw.hud.show_match_result(true, "Hero", 8, 3890, 182.0, 3, 2, [], [
				["👑 Crown Champion", Color(1.0, 0.84, 0.24)],
				["⚔️ Nemesis Hunter", Color(1.0, 0.56, 0.36)],
				["🐉 Boss Slayer", Color(0.84, 0.56, 1.0)]
			], {
				"xp_gained": 480, "mastery_xp_gained": 240, "class_id": "warrior",
				"combat_recap": {"elemental_reactions": 5, "perfect_dodges": 4, "armor_breaks": 6, "headshots": 5, "longest_hit_m": 58.6},
				"match_timeline": tl_demo.call("get_highlights", 5),
				"rivalry_summary": rv_str
			})
		for _f in range(16):
			await process_frame
		var img_rv := root.get_texture().get_image()
		img_rv.save_png(out_dir.path_join("r97_04_nemesis_avenged_postmatch_rivalry.png"))
		if not brain_dir.is_empty():
			img_rv.save_png(brain_dir.path_join("r97_04_nemesis_avenged_postmatch_rivalry.png"))
		print("[SHOWCASE] Saved r97_04_nemesis_avenged_postmatch_rivalry.png size=", img_rv.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r98_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r98_v11_sprint6_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r98_01_ghibli_outpost_sanctuary_gallery.png — ALL 8 upgraded outpost, sanctuary & harbor GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.0, 6.2, 22.8), Vector3(0.0, 1.8, -0.4), Vector3.UP)
	var p98_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/arcane_waystone_portal.glb", "pos": Vector3(-7.4, 0.0, -3.2), "rot": 18.0, "sc": 0.90},
		{"path": "res://assets/models/custom/fantasy_harbor_sailboat.glb", "pos": Vector3(-2.6, 0.0, -3.4), "rot": 28.0, "sc": 0.72},
		{"path": "res://assets/models/custom/fantasy_adventurer_tent.glb", "pos": Vector3(2.8, 0.0, -3.0), "rot": -22.0, "sc": 0.92},
		{"path": "res://assets/models/custom/fantasy_market_stall.glb", "pos": Vector3(7.4, 0.0, -2.6), "rot": -20.0, "sc": 0.88},
		{"path": "res://assets/models/custom/crystal_fountain.glb", "pos": Vector3(-5.0, 0.0, 2.2), "rot": 14.0, "sc": 0.76},
		{"path": "res://assets/models/custom/fantasy_campfire_outpost.glb", "pos": Vector3(-0.2, 0.0, 2.4), "rot": 12.0, "sc": 0.95},
		{"path": "res://assets/models/custom/portable_healing_campfire.glb", "pos": Vector3(3.4, 0.0, 2.8), "rot": -10.0, "sc": 1.15},
		{"path": "res://assets/models/custom/mana_crystal_barrel.glb", "pos": Vector3(6.2, 0.0, 2.9), "rot": -18.0, "sc": 1.35},
	]
	for ps: Dictionary in p98_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r98_01_ghibli_outpost_sanctuary_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r98_01_ghibli_outpost_sanctuary_gallery.png"))
	print("[SHOWCASE] Saved r98_01_ghibli_outpost_sanctuary_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3, 4 (Live World): Waystone/Fountain/Mana Barrel Meadow, Adventurer Camp/Stall/Stoked Campfire, Harbor Sailboat + Live EN Hearth Warmth HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		# SHOT 2: r98_02_waystone_portal_and_crystal_fountain_world.png — Live sunlit meadow showcase!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_sanc := Node3D.new()
		dio_sanc.name = "R98SanctuaryDiorama"
		gw.add_child(dio_sanc)
		var base_s := Vector2(-42.0, 48.0)
		var sanc_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/arcane_waystone_portal.glb", "ox": -4.2, "oz": -2.2, "rot": 24.0, "sc": 1.05},
			{"p": "res://assets/models/custom/crystal_fountain.glb", "ox": 2.4, "oz": -1.4, "rot": -16.0, "sc": 1.00},
			{"p": "res://assets/models/custom/mana_crystal_barrel.glb", "ox": -1.2, "oz": 1.6, "rot": 12.0, "sc": 1.15},
			{"p": "res://assets/models/custom/mana_crystal_barrel.glb", "ox": 0.4, "oz": 2.2, "rot": -38.0, "sc": 1.08},
		]
		for di: Dictionary in sanc_items:
			var dx: float = base_s.x + float(di["ox"])
			var dz: float = base_s.y + float(di["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz))
			_place_glb_in_stage(String(di["p"]), dio_sanc, Vector3(dx, dy, dz), Vector3(0.0, float(di["rot"]), 0.0), float(di["sc"]))
		var mid_hs: float = float(_terrain_math.get_height(base_s.x, base_s.y))
		var cam_w := Camera3D.new()
		cam_w.fov = 44.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_s.x + 0.6, mid_hs + 4.4, base_s.y + 11.4), Vector3(base_s.x - 0.6, mid_hs + 1.6, base_s.y - 1.2), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r98_02_waystone_portal_and_crystal_fountain_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r98_02_waystone_portal_and_crystal_fountain_world.png"))
		print("[SHOWCASE] Saved r98_02_waystone_portal_and_crystal_fountain_world.png size=", img_s2.get_size())
		dio_sanc.queue_free()

		# SHOT 3: r98_03_adventurer_camp_stall_and_campfire_world.png — Live sunlit camp outpost + live stoked PortableCampfire!
		var dio_camp := Node3D.new()
		dio_camp.name = "R98OutpostCampDiorama"
		gw.add_child(dio_camp)
		var base_c := Vector2(-42.0, 48.0)
		var camp_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/fantasy_adventurer_tent.glb", "ox": -4.6, "oz": -2.4, "rot": 26.0, "sc": 1.02},
			{"p": "res://assets/models/custom/fantasy_market_stall.glb", "ox": 4.4, "oz": -2.2, "rot": -26.0, "sc": 1.00},
			{"p": "res://assets/models/custom/fantasy_campfire_outpost.glb", "ox": -0.6, "oz": -0.4, "rot": 12.0, "sc": 1.08},
		]
		for di2: Dictionary in camp_items:
			var dx2: float = base_c.x + float(di2["ox"])
			var dz2: float = base_c.y + float(di2["oz"])
			var dy2: float = float(_terrain_math.get_height(dx2, dz2))
			_place_glb_in_stage(String(di2["p"]), dio_camp, Vector3(dx2, dy2, dz2), Vector3(0.0, float(di2["rot"]), 0.0), float(di2["sc"]))
		var cf_pos := Vector3(base_c.x + 1.8, float(_terrain_math.get_height(base_c.x + 1.8, base_c.y + 2.4)), base_c.y + 2.4)
		lp.shards = 120
		var live_cf: Node3D = gw.spawn_portable_campfire_authority(lp.entity_id, lp.team_id, cf_pos, lp.display_name)
		if is_instance_valid(live_cf) and live_cf.has_method("stoke_campfire"):
			live_cf.call("stoke_campfire", lp)
		var mid_hc: float = float(_terrain_math.get_height(base_c.x, base_c.y))
		cam_w.look_at_from_position(Vector3(base_c.x + 0.4, mid_hc + 4.3, base_c.y + 11.4), Vector3(base_c.x + 0.0, mid_hc + 1.4, base_c.y - 0.8), Vector3.UP)
		for _f in range(14):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r98_03_adventurer_camp_stall_and_campfire_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r98_03_adventurer_camp_stall_and_campfire_world.png"))
		print("[SHOWCASE] Saved r98_03_adventurer_camp_stall_and_campfire_world.png size=", img_s3.get_size())
		if is_instance_valid(live_cf):
			gw.active_campfires.erase(live_cf)
			live_cf.queue_free()
		dio_camp.queue_free()
		cam_w.queue_free()

		# SHOT 4: r98_04_harbor_sailboat_and_hearth_warmth_hud.png — Live seaside harbor with upgraded sailboat + EN Hearth Warmth HUD!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var pier_nd: Node3D = wb.get("harbor_pier_node") as Node3D
		var boat_nd: Node3D = wb.get("harbor_boat_node") as Node3D
		if is_instance_valid(pier_nd) and is_instance_valid(boat_nd):
			var stand_h: Vector3 = pier_nd.global_transform * Vector3(0.0, 0.35, -3.2)
			var look_h: Vector3 = boat_nd.global_position + Vector3(0.0, 2.2, 0.0)
			var to_h: Vector3 = look_h - stand_h
			lp.global_position = stand_h
			lp._cam_yaw = atan2(-to_h.x, -to_h.z)
			lp._cam_pitch = -0.09
			lp._visual_yaw = lp._cam_yaw + PI
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			lp._cam_cur_dist = 4.6
		if "sanctuary_service" in gw and gw.sanctuary_service != null:
			gw.sanctuary_service.grant_warmth_direct(lp.entity_id, Time.get_ticks_msec() * 0.001, 25.0)
		lp.overcharge = 64.0
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "🔥 Hearth Warmth! (+6% Speed & OOC Armor Regen 25s)", Color(1.0, 0.84, 0.38))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r98_04_harbor_sailboat_and_hearth_warmth_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r98_04_harbor_sailboat_and_hearth_warmth_hud.png"))
		print("[SHOWCASE] Saved r98_04_harbor_sailboat_and_hearth_warmth_hud.png size=", img_s4.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r99_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r99_v11_sprint7_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r99_01_ghibli_monuments_and_events_gallery.png — ALL 8 upgraded monument, event & victory GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.0, 6.4, 24.5), Vector3(0.0, 1.9, -0.5), Vector3.UP)
	var p99_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/boss_arcane_altar.glb", "pos": Vector3(-7.6, 0.0, -3.6), "rot": 18.0, "sc": 0.56},
		{"path": "res://assets/models/custom/mythic_statue_hero.glb", "pos": Vector3(-2.4, 0.0, -3.4), "rot": 14.0, "sc": 0.92},
		{"path": "res://assets/models/custom/wind_crystal_spire.glb", "pos": Vector3(2.8, 0.0, -3.4), "rot": -16.0, "sc": 0.88},
		{"path": "res://assets/models/custom/stone_dragon_guardian.glb", "pos": Vector3(7.6, 0.0, -2.6), "rot": -24.0, "sc": 1.08},
		{"path": "res://assets/models/custom/cursed_golden_vault.glb", "pos": Vector3(-5.0, 0.0, 2.5), "rot": 14.0, "sc": 0.95},
		{"path": "res://assets/models/custom/starfall_meteor_core.glb", "pos": Vector3(-0.6, 0.0, 2.6), "rot": 12.0, "sc": 0.92},
		{"path": "res://assets/models/custom/victory_trophy_pedestal.glb", "pos": Vector3(3.4, 0.0, 2.9), "rot": -12.0, "sc": 1.15},
		{"path": "res://assets/models/custom/king_bounty_crown.glb", "pos": Vector3(6.2, 0.65, 3.3), "rot": -18.0, "sc": 2.45},
	]
	for ps: Dictionary in p99_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r99_01_ghibli_monuments_and_events_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r99_01_ghibli_monuments_and_events_gallery.png"))
	print("[SHOWCASE] Saved r99_01_ghibli_monuments_and_events_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3, 4 (Live World): Events/Altar/Victory Diorama, Monuments/Wind Spire Diorama, Live Wind-Gate Gale Mastery x3 + Ghibli Icons HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		# Helper: Uphill max footprint grounding (0 sinking on hills!)
		var sample_max_y := func(cx: float, cz: float, rad: float) -> float:
			var my: float = float(_terrain_math.get_height(cx, cz))
			for ri in range(8):
				var ra: float = (float(ri) / 8.0) * TAU
				my = maxf(my, float(_terrain_math.get_height(cx + cos(ra) * rad, cz + sin(ra) * rad)))
			return my

		# SHOT 2: r99_02_cursed_vault_starfall_and_boss_altar_world.png
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_ev := Node3D.new()
		dio_ev.name = "R99EventsDiorama"
		gw.add_child(dio_ev)
		var base_e := Vector2(-42.0, 48.0)
		var ev_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/boss_arcane_altar.glb", "ox": 0.0, "oz": -4.6, "rot": 10.0, "sc": 0.68, "rad": 3.0},
			{"p": "res://assets/models/custom/cursed_golden_vault.glb", "ox": -4.2, "oz": 0.2, "rot": 22.0, "sc": 1.05, "rad": 1.6},
			{"p": "res://assets/models/custom/starfall_meteor_core.glb", "ox": 4.0, "oz": 0.0, "rot": -18.0, "sc": 1.02, "rad": 1.6},
			{"p": "res://assets/models/custom/victory_trophy_pedestal.glb", "ox": 0.2, "oz": 1.2, "rot": 0.0, "sc": 1.10, "rad": 0.85},
			{"p": "res://assets/models/custom/king_bounty_crown.glb", "ox": -1.6, "oz": 2.2, "rot": 18.0, "sc": 2.2, "rad": 0.4, "y_off": 0.08},
		]
		for di: Dictionary in ev_items:
			var dx: float = base_e.x + float(di["ox"])
			var dz: float = base_e.y + float(di["oz"])
			var dy: float = float(sample_max_y.call(dx, dz, float(di["rad"]))) + float(di.get("y_off", 0.0))
			_place_glb_in_stage(String(di["p"]), dio_ev, Vector3(dx, dy, dz), Vector3(0.0, float(di["rot"]), 0.0), float(di["sc"]))
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		var cam_w := Camera3D.new()
		cam_w.fov = 48.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.6, mid_he + 4.6, base_e.y + 11.2), Vector3(base_e.x - 0.2, mid_he + 1.6, base_e.y - 1.2), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r99_02_cursed_vault_starfall_and_boss_altar_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r99_02_cursed_vault_starfall_and_boss_altar_world.png"))
		print("[SHOWCASE] Saved r99_02_cursed_vault_starfall_and_boss_altar_world.png size=", img_s2.get_size())
		dio_ev.queue_free()

		# SHOT 3: r99_03_hero_statue_dragon_and_wind_spire_world.png
		var dio_mon := Node3D.new()
		dio_mon.name = "R99MonumentsDiorama"
		gw.add_child(dio_mon)
		var mon_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/mythic_statue_hero.glb", "ox": -4.0, "oz": -1.2, "rot": 22.0, "sc": 1.02, "rad": 1.8},
			{"p": "res://assets/models/custom/wind_crystal_spire.glb", "ox": 0.4, "oz": -2.4, "rot": 0.0, "sc": 0.96, "rad": 1.4},
			{"p": "res://assets/models/custom/stone_dragon_guardian.glb", "ox": 4.2, "oz": -0.4, "rot": -24.0, "sc": 1.12, "rad": 1.4},
		]
		for di2: Dictionary in mon_items:
			var dx2: float = base_e.x + float(di2["ox"])
			var dz2: float = base_e.y + float(di2["oz"])
			var dy2: float = float(sample_max_y.call(dx2, dz2, float(di2["rad"])))
			_place_glb_in_stage(String(di2["p"]), dio_mon, Vector3(dx2, dy2, dz2), Vector3(0.0, float(di2["rot"]), 0.0), float(di2["sc"]))
		cam_w.fov = 46.0
		cam_w.look_at_from_position(Vector3(base_e.x + 0.4, mid_he + 4.4, base_e.y + 11.0), Vector3(base_e.x + 0.0, mid_he + 1.9, base_e.y - 1.2), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r99_03_hero_statue_dragon_and_wind_spire_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r99_03_hero_statue_dragon_and_wind_spire_world.png"))
		print("[SHOWCASE] Saved r99_03_hero_statue_dragon_and_wind_spire_world.png size=", img_s3.get_size())
		dio_mon.queue_free()
		cam_w.queue_free()

		# SHOT 4: r99_04_wind_momentum_chain_and_ghibli_icons_hud.png — Live EN HUD beside WindGate w/ GALE MASTERY x3 & 24 Ghibli Icons!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		if wb.wind_gates.size() > 0 and is_instance_valid(wb.wind_gates[0]):
			var wg_nd: Node3D = wb.wind_gates[0] as Node3D
			var stand_w: Vector3 = wg_nd.global_position + Vector3(0.0, 0.0, 5.2)
			stand_w.y = float(_terrain_math.get_height(stand_w.x, stand_w.z)) + 0.05
			var look_w: Vector3 = wg_nd.global_position + Vector3(0.0, 2.0, 0.0)
			var to_w: Vector3 = look_w - stand_w
			lp.global_position = stand_w
			lp._cam_yaw = atan2(-to_w.x, -to_w.z)
			lp._cam_pitch = -0.07
			lp._visual_yaw = lp._cam_yaw + PI
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			lp._cam_cur_dist = 4.6
		lp.overcharge = 82.0
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "✨ GALE MASTERY x3! (+15% OC • -3s CDs • +35 Shards!)", Color(1.0, 0.88, 0.36))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r99_04_wind_momentum_chain_and_ghibli_icons_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r99_04_wind_momentum_chain_and_ghibli_icons_hud.png"))
		print("[SHOWCASE] Saved r99_04_wind_momentum_chain_and_ghibli_icons_hud.png size=", img_s4.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r100_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r100_centennial_sprint8_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r100_01_centennial_ghibli_landmarks_gallery.png — ALL 8 upgraded Centennial Landmarks & Gateways!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 7.6, 28.5), Vector3(0.0, 3.0, -1.0), Vector3.UP)
	var p100_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/crystal_lighthouse_tower.glb", "pos": Vector3(-8.4, 0.0, -5.2), "rot": 22.0, "sc": 0.62},
		{"path": "res://assets/models/custom/fantasy_clock_belltower.glb", "pos": Vector3(-2.6, 0.0, -5.5), "rot": 10.0, "sc": 0.62},
		{"path": "res://assets/models/custom/fantasy_windmill_tower.glb", "pos": Vector3(3.4, 0.0, -4.8), "rot": -16.0, "sc": 0.78},
		{"path": "res://assets/models/custom/fantasy_stone_arch.glb", "pos": Vector3(9.4, 0.0, -4.2), "rot": -22.0, "sc": 0.72},
		{"path": "res://assets/models/custom/wind_boost_arch.glb", "pos": Vector3(-7.4, 0.0, 2.2), "rot": 16.0, "sc": 0.78},
		{"path": "res://assets/models/custom/fountain_wishing_shrine.glb", "pos": Vector3(-2.0, 0.0, 2.6), "rot": 12.0, "sc": 0.85},
		{"path": "res://assets/models/custom/royal_bounty_board.glb", "pos": Vector3(2.8, 0.0, 3.0), "rot": -12.0, "sc": 1.05},
		{"path": "res://assets/models/custom/victory_podium_3d.glb", "pos": Vector3(6.8, 0.0, 3.4), "rot": -18.0, "sc": 0.95},
	]
	for ps: Dictionary in p100_specs:
		_place_glb_in_stage(String(ps["path"]), stage, ps["pos"] as Vector3, Vector3(0.0, float(ps["rot"]), 0.0), float(ps["sc"]))
	for _f in range(10):
		await process_frame
	var img_gal := vp.get_texture().get_image()
	img_gal.save_png(out_dir.path_join("r100_01_centennial_ghibli_landmarks_gallery.png"))
	if not brain_dir.is_empty():
		img_gal.save_png(brain_dir.path_join("r100_01_centennial_ghibli_landmarks_gallery.png"))
	print("[SHOWCASE] Saved r100_01_centennial_ghibli_landmarks_gallery.png size=", img_gal.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3, 4 (Live World): 3 Towering Skyline Landmarks, 5 Plaza & Gateway Centerpieces, Live EN Wind-Gate + Centennial Sovereign HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		var sample_max_y := func(cx: float, cz: float, rad: float) -> float:
			var my: float = float(_terrain_math.get_height(cx, cz))
			for ri in range(8):
				var ra: float = (float(ri) / 8.0) * TAU
				my = maxf(my, float(_terrain_math.get_height(cx + cos(ra) * rad, cz + sin(ra) * rad)))
			return my

		# SHOT 2: r100_02_lighthouse_clocktower_and_windmill_world.png — 3 Centennial Skyline Towers in open sunlit meadow!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_sky := Node3D.new()
		dio_sky.name = "R100SkylineDiorama"
		gw.add_child(dio_sky)
		var base_e := Vector2(-42.0, 48.0)
		var sky_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/crystal_lighthouse_tower.glb", "ox": -4.6, "oz": -2.4, "rot": 20.0, "sc": 0.68, "rad": 1.8},
			{"p": "res://assets/models/custom/fantasy_clock_belltower.glb", "ox": 0.2, "oz": -3.2, "rot": 6.0, "sc": 0.66, "rad": 1.8},
			{"p": "res://assets/models/custom/fantasy_windmill_tower.glb", "ox": 4.8, "oz": -1.8, "rot": -18.0, "sc": 0.80, "rad": 2.0},
		]
		for di: Dictionary in sky_items:
			var dx: float = base_e.x + float(di["ox"])
			var dz: float = base_e.y + float(di["oz"])
			var dy: float = float(sample_max_y.call(dx, dz, float(di["rad"])))
			_place_glb_in_stage(String(di["p"]), dio_sky, Vector3(dx, dy, dz), Vector3(0.0, float(di["rot"]), 0.0), float(di["sc"]))
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		var cam_w := Camera3D.new()
		cam_w.fov = 52.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 5.2, base_e.y + 11.2), Vector3(base_e.x + 0.0, mid_he + 3.4, base_e.y - 2.4), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r100_02_lighthouse_clocktower_and_windmill_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r100_02_lighthouse_clocktower_and_windmill_world.png"))
		print("[SHOWCASE] Saved r100_02_lighthouse_clocktower_and_windmill_world.png size=", img_s2.get_size())
		dio_sky.queue_free()

		# SHOT 3: r100_03_wind_arch_stone_arch_fountain_bounty_podium_world.png — 5 Centennial Gateways & Plaza Centerpieces!
		var dio_plz := Node3D.new()
		dio_plz.name = "R100PlazaDiorama"
		gw.add_child(dio_plz)
		var plz_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/fantasy_stone_arch.glb", "ox": 0.0, "oz": -4.6, "rot": 6.0, "sc": 0.72, "rad": 2.4},
			{"p": "res://assets/models/custom/wind_boost_arch.glb", "ox": -4.6, "oz": -0.8, "rot": 24.0, "sc": 0.78, "rad": 1.8},
			{"p": "res://assets/models/custom/fountain_wishing_shrine.glb", "ox": -0.2, "oz": 0.4, "rot": 8.0, "sc": 0.84, "rad": 1.8},
			{"p": "res://assets/models/custom/royal_bounty_board.glb", "ox": 4.4, "oz": -1.2, "rot": -24.0, "sc": 1.02, "rad": 1.0},
			{"p": "res://assets/models/custom/victory_podium_3d.glb", "ox": 3.8, "oz": 2.2, "rot": -14.0, "sc": 0.84, "rad": 1.4},
		]
		for di2: Dictionary in plz_items:
			var dx2: float = base_e.x + float(di2["ox"])
			var dz2: float = base_e.y + float(di2["oz"])
			var dy2: float = float(sample_max_y.call(dx2, dz2, float(di2["rad"])))
			_place_glb_in_stage(String(di2["p"]), dio_plz, Vector3(dx2, dy2, dz2), Vector3(0.0, float(di2["rot"]), 0.0), float(di2["sc"]))
		cam_w.fov = 50.0
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 4.8, base_e.y + 11.2), Vector3(base_e.x + 0.0, mid_he + 2.0, base_e.y - 1.4), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r100_03_wind_arch_stone_arch_fountain_bounty_podium_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r100_03_wind_arch_stone_arch_fountain_bounty_podium_world.png"))
		print("[SHOWCASE] Saved r100_03_wind_arch_stone_arch_fountain_bounty_podium_world.png size=", img_s3.get_size())
		dio_plz.queue_free()
		cam_w.queue_free()

		# SHOT 4: r100_04_centennial_pilgrimage_sovereign_and_wind_gate_hud.png — Live EN HUD before upgraded WindGate + Centennial Sovereign Popup!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		if wb.wind_gates.size() > 0 and is_instance_valid(wb.wind_gates[0]):
			var wg_nd: Node3D = wb.wind_gates[0] as Node3D
			var stand_w: Vector3 = wg_nd.global_position + Vector3(0.0, 0.0, 5.6)
			stand_w.y = float(_terrain_math.get_height(stand_w.x, stand_w.z)) + 0.05
			var look_w: Vector3 = wg_nd.global_position + Vector3(0.0, 2.3, 0.0)
			var to_w: Vector3 = look_w - stand_w
			lp.global_position = stand_w
			lp._cam_yaw = atan2(-to_w.x, -to_w.z)
			lp._cam_pitch = -0.06
			lp._visual_yaw = lp._cam_yaw + PI
			if lp._visual_pivot != null:
				lp._visual_pivot.rotation.y = lp._visual_yaw
			if lp._cam_pivot != null:
				lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
			lp._cam_cur_dist = 4.6
		lp.overcharge = 100.0
		lp.shards = 240
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "👑 CENTENNIAL ISLAND SOVEREIGN (10 Landmarks)! (+125 Shards • +30% OC • Full Refresh!)", Color(1.0, 0.88, 0.36))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r100_04_centennial_pilgrimage_sovereign_and_wind_gate_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r100_04_centennial_pilgrimage_sovereign_and_wind_gate_hud.png"))
		print("[SHOWCASE] Saved r100_04_centennial_pilgrimage_sovereign_and_wind_gate_hud.png size=", img_s4.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r101_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r101_v11_sprint9_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r101_01_ghibli_standard_and_mythic_weapons_gallery.png — ALL 8 upgraded Standard & Mythic Weapons!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 2.35, 7.6), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var w101_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/weapon_axe.glb", "pos": Vector3(-2.6, 0.42, 0.9), "rot": Vector3(0.0, 16.0, 0.0), "sc": 1.08},
		{"path": "res://assets/models/custom/weapon_staff.glb", "pos": Vector3(-0.9, 0.42, 0.9), "rot": Vector3(0.0, 14.0, 0.0), "sc": 0.96},
		{"path": "res://assets/models/custom/weapon_sniper.glb", "pos": Vector3(0.85, 0.95, 0.9), "rot": Vector3(0.0, 82.0, 18.0), "sc": 1.18},
		{"path": "res://assets/models/custom/weapon_bow.glb", "pos": Vector3(2.55, 1.00, 0.9), "rot": Vector3(0.0, 82.0, 0.0), "sc": 1.06},
		{"path": "res://assets/models/custom/weapon_mythic_axe.glb", "pos": Vector3(-2.6, 0.50, -1.1), "rot": Vector3(0.0, 14.0, 0.0), "sc": 1.05},
		{"path": "res://assets/models/custom/weapon_mythic_staff.glb", "pos": Vector3(-0.9, 0.46, -1.1), "rot": Vector3(0.0, 14.0, 0.0), "sc": 0.98},
		{"path": "res://assets/models/custom/weapon_mythic_sniper.glb", "pos": Vector3(0.85, 1.08, -1.1), "rot": Vector3(0.0, 82.0, 18.0), "sc": 1.18},
		{"path": "res://assets/models/custom/weapon_mythic_bow.glb", "pos": Vector3(2.55, 1.12, -1.1), "rot": Vector3(0.0, 82.0, 0.0), "sc": 1.04},
	]
	for ws: Dictionary in w101_specs:
		_place_glb_in_stage(String(ws["path"]), stage, ws["pos"] as Vector3, ws["rot"] as Vector3, float(ws["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r101_01_ghibli_standard_and_mythic_weapons_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r101_01_ghibli_standard_and_mythic_weapons_gallery.png"))
	print("[SHOWCASE] Saved r101_01_ghibli_standard_and_mythic_weapons_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	await process_frame

	# SHOT 2 (Studio Stage): r101_02_four_classes_holding_mythic_weapons_stage.png — All 4 Classes holding Mythic Weapons in-hand!
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.85, 7.2), Vector3(0.0, 1.02, 0.0), Vector3.UP)
	var hero_lineup: Array[Dictionary] = [
		{"g": "male", "cls": "warrior", "out": "royal_hero", "x": -2.55, "rot": 18.0},
		{"g": "female", "cls": "mage", "out": "royal_heroine", "x": -0.85, "rot": 10.0},
		{"g": "male", "cls": "assassin", "out": "haku_festival_hakama", "x": 0.85, "rot": -42.0},
		{"g": "female", "cls": "hunter", "out": "kushana_desert_nomad", "x": 2.55, "rot": -42.0},
	]
	for hl: Dictionary in hero_lineup:
		var hb: Dictionary = _skin_applier.build_dressed_hero(String(hl["g"]), String(hl["cls"]), String(hl["out"]), "royal_azure", true, "none", "none")
		var hnd: Node3D = hb.get("node", null) as Node3D
		if hnd != null:
			hnd.position = Vector3(float(hl["x"]), 0.0, 0.0)
			hnd.rotation_degrees = Vector3(0.0, float(hl["rot"]), 0.0)
			stage.add_child(hnd)
			_skin_applier.swap_weapon_model_tier(hnd, String(hl["cls"]), 4)
			_skin_applier.apply_weapon_rarity_glow(hnd, 4)
			_play_clip(hnd, ["Idle", "Victory"], 0.14)
	for _f in range(10):
		await process_frame
	var img_s2 := vp.get_texture().get_image()
	img_s2.save_png(out_dir.path_join("r101_02_four_classes_holding_mythic_weapons_stage.png"))
	if not brain_dir.is_empty():
		img_s2.save_png(brain_dir.path_join("r101_02_four_classes_holding_mythic_weapons_stage.png"))
	print("[SHOWCASE] Saved r101_02_four_classes_holding_mythic_weapons_stage.png size=", img_s2.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 3 & 4 (Live World): Blacksmith Armory Courtyard Display + Live EN Hunter Mythic Bow Windstring Tempo HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false

		# SHOT 3: r101_03_warrior_and_mage_weapons_world_closeup.png — Upgraded Forge Anvil & Artisan Weapons in sunlit meadow!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_arm := Node3D.new()
		dio_arm.name = "R101ArmoryDiorama"
		gw.add_child(dio_arm)
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		_place_glb_in_stage("res://assets/models/custom/forge_anvil_altar.glb", dio_arm, Vector3(base_e.x, mid_he + 0.12, base_e.y - 1.6), Vector3(0.0, 12.0, 0.0), 1.05)
		var arm_w: Array[Dictionary] = [
			{"p": "res://assets/models/custom/weapon_mythic_axe.glb", "ox": -2.4, "oy": 1.10, "oz": 0.6, "rot": Vector3(0.0, 18.0, 12.0), "sc": 1.35},
			{"p": "res://assets/models/custom/weapon_mythic_staff.glb", "ox": -0.9, "oy": 1.05, "oz": 0.9, "rot": Vector3(0.0, 14.0, -8.0), "sc": 1.25},
			{"p": "res://assets/models/custom/weapon_mythic_sniper.glb", "ox": 0.65, "oy": 1.62, "oz": 0.9, "rot": Vector3(0.0, 82.0, 18.0), "sc": 1.38},
			{"p": "res://assets/models/custom/weapon_mythic_bow.glb", "ox": 2.75, "oy": 1.65, "oz": 0.6, "rot": Vector3(0.0, 80.0, 0.0), "sc": 1.30},
		]
		for aw: Dictionary in arm_w:
			var dx: float = base_e.x + float(aw["ox"])
			var dz: float = base_e.y + float(aw["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(aw["oy"])
			_place_glb_in_stage(String(aw["p"]), dio_arm, Vector3(dx, dy, dz), aw["rot"] as Vector3, float(aw["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 44.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.2, mid_he + 2.8, base_e.y + 6.8), Vector3(base_e.x, mid_he + 1.4, base_e.y - 0.6), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r101_03_warrior_and_mage_weapons_world_closeup.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r101_03_warrior_and_mage_weapons_world_closeup.png"))
		print("[SHOWCASE] Saved r101_03_warrior_and_mage_weapons_world_closeup.png size=", img_s3.get_size())
		dio_arm.queue_free()
		cam_w.queue_free()

		# SHOT 4: r101_04_weapon_flow_mastery_and_mythic_bow_hud.png — Live EN HUD w/ Mythic Greatbow & Windstring Tempo popup!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		lp.class_id = "hunter"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 4.0, float(_terrain_math.get_height(base_e.x + 4.0, base_e.y + 4.0)) + 0.05, base_e.y + 4.0)
		lp.global_position = stand_p
		lp._cam_yaw = 0.22
		lp._cam_pitch = -0.10
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.2
		lp.overcharge = 86.0
		lp.shards = 195
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "🏹 WINDSTRING TEMPO! (+14% OC • -1.8s CDs • Breeze!)", Color(1.0, 0.88, 0.42))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r101_04_weapon_flow_mastery_and_mythic_bow_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r101_04_weapon_flow_mastery_and_mythic_bow_hud.png"))
		print("[SHOWCASE] Saved r101_04_weapon_flow_mastery_and_mythic_bow_hud.png size=", img_s4.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r102_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r102_v11_sprint10_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r102_01_ghibli_boss_trophy_shrines_gallery.png — ALL 7 upgraded R102 GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.0, 5.2, 18.6), Vector3(0.0, 2.4, -0.4), Vector3.UP)
	var g102_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/boss_arcane_golem.glb", "pos": Vector3(-6.2, 0.0, -2.0), "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.94},
		{"path": "res://assets/models/custom/fantasy_observatory_gazebo.glb", "pos": Vector3(-0.2, 0.0, -3.2), "rot": Vector3(0.0, -12.0, 0.0), "sc": 0.70},
		{"path": "res://assets/models/custom/ghibli_laputa_guardian_shrine.glb", "pos": Vector3(6.2, 0.0, -2.0), "rot": Vector3(0.0, -22.0, 0.0), "sc": 0.96},
		{"path": "res://assets/models/custom/chicken_trophy.glb", "pos": Vector3(-4.8, 0.0, 3.0), "rot": Vector3(0.0, 22.0, 0.0), "sc": 1.85},
		{"path": "res://assets/models/custom/ghibli_floating_sky_lantern.glb", "pos": Vector3(-2.1, 1.35, 3.2), "rot": Vector3(0.0, 12.0, 0.0), "sc": 1.50},
		{"path": "res://assets/models/custom/ghibli_scroll_shrine_desk.glb", "pos": Vector3(0.9, 0.0, 3.2), "rot": Vector3(0.0, -10.0, 0.0), "sc": 1.15},
		{"path": "res://assets/models/custom/ghibli_catbus_meadow_stop.glb", "pos": Vector3(5.2, 0.0, 3.0), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.72},
	]
	for gs: Dictionary in g102_specs:
		_place_glb_in_stage(String(gs["path"]), stage, gs["pos"] as Vector3, gs["rot"] as Vector3, float(gs["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r102_01_ghibli_boss_trophy_shrines_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r102_01_ghibli_boss_trophy_shrines_gallery.png"))
	print("[SHOWCASE] Saved r102_01_ghibli_boss_trophy_shrines_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3 & 4 (Live World): Clean sunlit meadow dioramas + Live EN Boss Core Shatter Stagger HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	_cfg.world_seed = 20261218
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		# Clear any random foreground trees/foliage within 18m of the sunlit diorama lawn so shots 2-4 are 100% unobstructed!
		var clr_stack: Array[Node] = [wb]
		while not clr_stack.is_empty():
			var cn_c: Node = clr_stack.pop_back()
			if cn_c is Node3D and cn_c != wb:
				var cn_nm: String = cn_c.name.to_lower()
				if ("tree" in cn_nm or "birch" in cn_nm or "pine" in cn_nm or "bush" in cn_nm or "rock" in cn_nm):
					var gp_c: Vector3 = (cn_c as Node3D).global_position
					if Vector2(gp_c.x - base_e.x, gp_c.z - base_e.y).length() < 18.0:
						(cn_c as Node3D).visible = false
						continue
			for ch_c in cn_c.get_children():
				clr_stack.append(ch_c)

		# SHOT 2: r102_02_laputa_boss_titan_and_trophy_world.png — Laputa Arcane Titan Golem, Golden Chicken Trophy & Floating Sky Lanterns in sunlit meadow!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_b := Node3D.new()
		dio_b.name = "R102BossTrophyDiorama"
		gw.add_child(dio_b)
		var b_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/boss_arcane_golem.glb", "ox": -1.4, "oy": -0.04, "oz": -1.2, "rot": Vector3(0.0, 18.0, 0.0), "sc": 1.12},
			{"p": "res://assets/models/custom/victory_trophy_pedestal.glb", "ox": 2.4, "oy": -0.04, "oz": 0.6, "rot": Vector3(0.0, -18.0, 0.0), "sc": 0.68},
			{"p": "res://assets/models/custom/chicken_trophy.glb", "ox": 2.4, "oy": 0.84, "oz": 0.6, "rot": Vector3(0.0, -24.0, 0.0), "sc": 1.95},
			{"p": "res://assets/models/custom/ghibli_floating_sky_lantern.glb", "ox": -4.2, "oy": 2.5, "oz": 0.2, "rot": Vector3(0.0, 16.0, 0.0), "sc": 1.45},
			{"p": "res://assets/models/custom/ghibli_floating_sky_lantern.glb", "ox": 3.8, "oy": 3.0, "oz": -0.6, "rot": Vector3(0.0, -18.0, 0.0), "sc": 1.35},
		]
		for bi: Dictionary in b_items:
			var dx: float = base_e.x + float(bi["ox"])
			var dz: float = base_e.y + float(bi["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(bi["oy"])
			_place_glb_in_stage(String(bi["p"]), dio_b, Vector3(dx, dy, dz), bi["rot"] as Vector3, float(bi["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 44.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 3.4, base_e.y + 9.2), Vector3(base_e.x + 0.2, mid_he + 2.3, base_e.y - 0.6), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r102_02_laputa_boss_titan_and_trophy_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r102_02_laputa_boss_titan_and_trophy_world.png"))
		print("[SHOWCASE] Saved r102_02_laputa_boss_titan_and_trophy_world.png size=", img_s2.get_size())
		dio_b.queue_free()

		# SHOT 3: r102_03_observatory_laputa_shrine_catbus_stop_world.png — Observatory Gazebo, Laputa Shrine, Scroll Desk & Catbus Stop!
		var dio_s := Node3D.new()
		dio_s.name = "R102SanctuaryDiorama"
		gw.add_child(dio_s)
		var s_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/fantasy_observatory_gazebo.glb", "ox": -4.6, "oy": -0.06, "oz": -1.8, "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.85},
			{"p": "res://assets/models/custom/ghibli_laputa_guardian_shrine.glb", "ox": 0.4, "oy": -0.04, "oz": -2.4, "rot": Vector3(0.0, -8.0, 0.0), "sc": 1.05},
			{"p": "res://assets/models/custom/ghibli_scroll_shrine_desk.glb", "ox": 0.4, "oy": -0.02, "oz": 2.0, "rot": Vector3(0.0, -10.0, 0.0), "sc": 1.15},
			{"p": "res://assets/models/custom/ghibli_catbus_meadow_stop.glb", "ox": 4.9, "oy": -0.04, "oz": 0.2, "rot": Vector3(0.0, -28.0, 0.0), "sc": 0.92},
		]
		for si: Dictionary in s_items:
			var dx: float = base_e.x + float(si["ox"])
			var dz: float = base_e.y + float(si["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(si["oy"])
			_place_glb_in_stage(String(si["p"]), dio_s, Vector3(dx, dy, dz), si["rot"] as Vector3, float(si["sc"]))
		cam_w.look_at_from_position(Vector3(base_e.x + 0.6, mid_he + 4.4, base_e.y + 11.4), Vector3(base_e.x + 0.3, mid_he + 2.2, base_e.y - 0.8), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r102_03_observatory_laputa_shrine_catbus_stop_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r102_03_observatory_laputa_shrine_catbus_stop_world.png"))
		print("[SHOWCASE] Saved r102_03_observatory_laputa_shrine_catbus_stop_world.png size=", img_s3.get_size())
		dio_s.queue_free()
		cam_w.queue_free()

		# SHOT 4: r102_04_boss_core_shatter_stagger_live_hud.png — Live EN HUD facing Staggered Laputa Arcane Titan w/ Core Shatter popup!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var boss_n: Node3D = gw.world_boss as Node3D
		var b_pos := Vector3(base_e.x, mid_he - 0.04, base_e.y - 3.6)
		if is_instance_valid(boss_n):
			boss_n.set_physics_process(false)
			boss_n.global_position = b_pos
			boss_n.rotation = Vector3(0.0, 0.14, 0.0)
			boss_n.hp = boss_n.max_hp * 0.62
			boss_n.stagger_timer = 2.4
		lp.class_id = "mage"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 0.8, float(_terrain_math.get_height(base_e.x + 0.8, base_e.y + 4.8)) + 0.05, base_e.y + 4.8)
		var look_b := b_pos + Vector3(0.0, 2.8, 0.0)
		var to_b := look_b - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_b.x, -to_b.z)
		lp._cam_pitch = -0.06
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.6
		lp.overcharge = 94.0
		lp.shards = 265
		if gw.hud != null:
			gw.hud.show_boss_bar_forced = true
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "💥 BOSS CORE SHATTERED! (2.6s Stagger • +18% OC • -2.5s CDs • +35 Shards!)", Color(0.42, 0.94, 1.0))
		if gw.has_method("spawn_vfx_burst_all") and is_instance_valid(boss_n):
			gw.call("spawn_vfx_burst_all", boss_n.get_boss_core_world_pos(), Color(0.42, 0.94, 1.0), 2.2)
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r102_04_boss_core_shatter_stagger_live_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r102_04_boss_core_shatter_stagger_live_hud.png"))
		print("[SHOWCASE] Saved r102_04_boss_core_shatter_stagger_live_hud.png size=", img_s4.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r103_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r103_v11_sprint11_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r103_01_ghibli_spirit_coast_and_stag_gallery.png — ALL 8 upgraded R103 GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 7.2, 26.2), Vector3(0.0, 2.6, -0.6), Vector3.UP)
	var g103_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/ghibli_spirit_bathhouse_arch.glb", "pos": Vector3(-8.8, 0.0, -5.6), "rot": Vector3(0.0, 14.0, 0.0), "sc": 0.68},
		{"path": "res://assets/models/custom/ghibli_seaside_bakery.glb", "pos": Vector3(-2.6, 0.0, -5.8), "rot": Vector3(0.0, 12.0, 0.0), "sc": 0.74},
		{"path": "res://assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb", "pos": Vector3(3.6, 0.0, -5.6), "rot": Vector3(0.0, -12.0, 0.0), "sc": 0.74},
		{"path": "res://assets/models/custom/ghibli_sky_airship_dock.glb", "pos": Vector3(9.4, 0.45, -5.0), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.74},
		{"path": "res://assets/models/custom/boss_forest_deer_spirit.glb", "pos": Vector3(-8.0, 0.0, 3.2), "rot": Vector3(0.0, 26.0, 0.0), "sc": 1.02},
		{"path": "res://assets/models/custom/sakura_gazebo_arch.glb", "pos": Vector3(-2.4, 0.0, 3.4), "rot": Vector3(0.0, 10.0, 0.0), "sc": 0.78},
		{"path": "res://assets/models/custom/ghibli_onsen_hot_spring.glb", "pos": Vector3(3.4, 0.25, 3.2), "rot": Vector3(0.0, -14.0, 0.0), "sc": 0.66},
		{"path": "res://assets/models/custom/harbor_wooden_pier.glb", "pos": Vector3(9.2, 1.35, 6.6), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.50},
	]
	for gs: Dictionary in g103_specs:
		_place_glb_in_stage(String(gs["path"]), stage, gs["pos"] as Vector3, gs["rot"] as Vector3, float(gs["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r103_01_ghibli_spirit_coast_and_stag_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r103_01_ghibli_spirit_coast_and_stag_gallery.png"))
	print("[SHOWCASE] Saved r103_01_ghibli_spirit_coast_and_stag_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3 & 4 (Live World): Clean sunlit meadow dioramas + Live EN Shishigami Forest Stag HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	_cfg.world_seed = 20261218
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		# Clear any random foreground trees/foliage within 18m of the sunlit diorama lawn so shots 2-4 are 100% unobstructed!
		var clr_stack: Array[Node] = [wb]
		while not clr_stack.is_empty():
			var cn_c: Node = clr_stack.pop_back()
			if cn_c is Node3D and cn_c != wb:
				var cn_nm: String = cn_c.name.to_lower()
				if ("tree" in cn_nm or "birch" in cn_nm or "pine" in cn_nm or "bush" in cn_nm or "rock" in cn_nm):
					var gp_c: Vector3 = (cn_c as Node3D).global_position
					if Vector2(gp_c.x - base_e.x, gp_c.z - base_e.y).length() < 18.0:
						(cn_c as Node3D).visible = false
						continue
			for ch_c in cn_c.get_children():
				clr_stack.append(ch_c)

		# SHOT 2: r103_02_forest_stag_spirit_onsen_and_bathhouse_world.png — Shishigami Forest Stag, Yuzu Onsen, Spirit Bathhouse Arch & Sakura Arch!
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_a := Node3D.new()
		dio_a.name = "R103SpiritStagDiorama"
		gw.add_child(dio_a)
		var a_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_spirit_bathhouse_arch.glb", "ox": -4.6, "oy": -0.06, "oz": -3.2, "rot": Vector3(0.0, 16.0, 0.0), "sc": 0.85},
			{"p": "res://assets/models/custom/boss_forest_deer_spirit.glb", "ox": -0.4, "oy": -0.04, "oz": -0.8, "rot": Vector3(0.0, 22.0, 0.0), "sc": 1.15},
			{"p": "res://assets/models/custom/ghibli_onsen_hot_spring.glb", "ox": 4.2, "oy": 0.16, "oz": -0.4, "rot": Vector3(0.0, -18.0, 0.0), "sc": 0.78},
			{"p": "res://assets/models/custom/sakura_gazebo_arch.glb", "ox": 3.8, "oy": -0.04, "oz": -4.4, "rot": Vector3(0.0, -14.0, 0.0), "sc": 0.90},
		]
		for ai: Dictionary in a_items:
			var dx: float = base_e.x + float(ai["ox"])
			var dz: float = base_e.y + float(ai["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(ai["oy"])
			_place_glb_in_stage(String(ai["p"]), dio_a, Vector3(dx, dy, dz), ai["rot"] as Vector3, float(ai["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 44.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 4.4, base_e.y + 10.8), Vector3(base_e.x + 0.2, mid_he + 2.4, base_e.y - 1.6), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r103_02_forest_stag_spirit_onsen_and_bathhouse_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r103_02_forest_stag_spirit_onsen_and_bathhouse_world.png"))
		print("[SHOWCASE] Saved r103_02_forest_stag_spirit_onsen_and_bathhouse_world.png size=", img_s2.get_size())
		dio_a.queue_free()

		# SHOT 3: r103_03_seaside_bakery_pavilion_pier_and_airship_dock_world.png — Kiki's Bakery, Sakura Pavilion, Sky Airship Dock & Harbor Pier!
		var dio_b := Node3D.new()
		dio_b.name = "R103CoastTownDiorama"
		gw.add_child(dio_b)
		var b_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_seaside_bakery.glb", "ox": -5.2, "oy": -0.06, "oz": -2.6, "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.90},
			{"p": "res://assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb", "ox": 0.8, "oy": -0.04, "oz": -3.0, "rot": Vector3(0.0, -10.0, 0.0), "sc": 0.85},
			{"p": "res://assets/models/custom/ghibli_sky_airship_dock.glb", "ox": 6.0, "oy": 0.55, "oz": -2.0, "rot": Vector3(0.0, -26.0, 0.0), "sc": 0.88},
			{"p": "res://assets/models/custom/harbor_wooden_pier.glb", "ox": 4.2, "oy": 0.65, "oz": 4.2, "rot": Vector3(0.0, 74.0, 0.0), "sc": 0.48},
		]
		for bi: Dictionary in b_items:
			var dx: float = base_e.x + float(bi["ox"])
			var dz: float = base_e.y + float(bi["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(bi["oy"])
			_place_glb_in_stage(String(bi["p"]), dio_b, Vector3(dx, dy, dz), bi["rot"] as Vector3, float(bi["sc"]))
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 6.4, base_e.y + 11.4), Vector3(base_e.x + 0.4, mid_he + 2.2, base_e.y - 1.4), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r103_03_seaside_bakery_pavilion_pier_and_airship_dock_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r103_03_seaside_bakery_pavilion_pier_and_airship_dock_world.png"))
		print("[SHOWCASE] Saved r103_03_seaside_bakery_pavilion_pier_and_airship_dock_world.png size=", img_s3.get_size())
		dio_b.queue_free()
		cam_w.queue_free()

		# SHOT 4: r103_04_shishigami_stag_bloom_and_onsen_live_hud.png — Live EN HUD facing Shishigami Forest Stag Spirit w/ Antler Bloom VFX!
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var stag_n: Node3D = gw.world_boss_2 as Node3D
		var s_pos := Vector3(base_e.x, mid_he - 0.04, base_e.y - 3.6)
		if is_instance_valid(stag_n):
			stag_n.set_physics_process(false)
			stag_n.global_position = s_pos
			stag_n.rotation = Vector3(0.0, 0.24, 0.0)
			stag_n.hp = stag_n.max_hp * 0.48
		lp.class_id = "hunter"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 0.8, float(_terrain_math.get_height(base_e.x + 0.8, base_e.y + 4.8)) + 0.05, base_e.y + 4.8)
		var look_b := s_pos + Vector3(0.0, 2.6, 0.0)
		var to_b := look_b - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_b.x, -to_b.z)
		lp._cam_pitch = -0.06
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.6
		lp.overcharge = 92.0
		lp.shards = 285
		if gw.hud != null:
			gw.hud.show_boss_bar_forced = true
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "🦌 SHISHIGAMI VERDANT GRACE! (+180 Armor • +200 HP • 3s Breeze!)", Color(0.32, 0.96, 0.66))
		if gw.has_method("spawn_vfx_burst_all"):
			gw.call("spawn_vfx_burst_all", s_pos + Vector3(0.0, 2.8, 0.0), Color(0.28, 0.96, 0.62), 2.4)
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r103_04_shishigami_stag_bloom_and_onsen_live_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r103_04_shishigami_stag_bloom_and_onsen_live_hud.png"))
		print("[SHOWCASE] Saved r103_04_shishigami_stag_bloom_and_onsen_live_hud.png size=", img_s4.get_size())

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r104_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r104_v11_sprint12_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r104_01_ghibli_spirit_express_and_adriatic_gallery.png — ALL 8 upgraded R104 GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 7.2, 26.8), Vector3(0.0, 2.6, -0.8), Vector3.UP)
	var g104_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/ghibli_clockwork_train_station.glb", "pos": Vector3(-8.8, 0.0, -5.6), "rot": Vector3(0.0, 16.0, 0.0), "sc": 0.68},
		{"path": "res://assets/models/custom/ghibli_herb_greenhouse.glb", "pos": Vector3(-2.6, 0.0, -5.6), "rot": Vector3(0.0, 12.0, 0.0), "sc": 0.76},
		{"path": "res://assets/models/custom/ghibli_coastal_boathouse.glb", "pos": Vector3(3.6, 1.30, -5.2), "rot": Vector3(0.0, -14.0, 0.0), "sc": 0.62},
		{"path": "res://assets/models/custom/ghibli_whisper_antique_shop.glb", "pos": Vector3(9.4, 0.0, -5.2), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.74},
		{"path": "res://assets/models/custom/ghibli_spirit_express_train.glb", "pos": Vector3(-7.6, 0.0, 3.6), "rot": Vector3(0.0, 58.0, 0.0), "sc": 0.84},
		{"path": "res://assets/models/custom/ghibli_spirit_bridge_shrine.glb", "pos": Vector3(-1.4, 0.0, 3.4), "rot": Vector3(0.0, 10.0, 0.0), "sc": 0.90},
		{"path": "res://assets/models/custom/ghibli_adriatic_seaplane.glb", "pos": Vector3(4.2, 0.0, 3.4), "rot": Vector3(0.0, -34.0, 0.0), "sc": 0.78},
		{"path": "res://assets/models/custom/ghibli_tidal_treasure_chest.glb", "pos": Vector3(9.4, 0.0, 4.0), "rot": Vector3(0.0, -24.0, 0.0), "sc": 1.30},
	]
	for gs: Dictionary in g104_specs:
		_place_glb_in_stage(String(gs["path"]), stage, gs["pos"] as Vector3, gs["rot"] as Vector3, float(gs["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r104_01_ghibli_spirit_express_and_adriatic_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r104_01_ghibli_spirit_express_and_adriatic_gallery.png"))
	print("[SHOWCASE] Saved r104_01_ghibli_spirit_express_and_adriatic_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3 & 4 (Live World): Clean sunlit meadow dioramas + Live EN Spirit Express Tailwind HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "warrior"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	_cfg.world_seed = 20261218
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		var clr_stack: Array[Node] = [wb]
		while not clr_stack.is_empty():
			var cn_c: Node = clr_stack.pop_back()
			if cn_c is Node3D and cn_c != wb:
				var cn_nm: String = cn_c.name.to_lower()
				if ("tree" in cn_nm or "birch" in cn_nm or "pine" in cn_nm or "bush" in cn_nm or "rock" in cn_nm):
					var gp_c: Vector3 = (cn_c as Node3D).global_position
					if Vector2(gp_c.x - base_e.x, gp_c.z - base_e.y).length() < 20.0:
						(cn_c as Node3D).visible = false
						continue
			for ch_c in cn_c.get_children():
				clr_stack.append(ch_c)

		# SHOT 2: r104_02_spirit_express_station_and_bridge_shrine_world.png
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_a := Node3D.new()
		dio_a.name = "R104TransitDiorama"
		gw.add_child(dio_a)
		var a_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_clockwork_train_station.glb", "ox": -5.0, "oy": -0.06, "oz": -2.8, "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.85},
			{"p": "res://assets/models/custom/ghibli_spirit_express_train.glb", "ox": 0.8, "oy": -0.02, "oz": 1.6, "rot": Vector3(0.0, 62.0, 0.0), "sc": 0.92},
			{"p": "res://assets/models/custom/ghibli_spirit_bridge_shrine.glb", "ox": 1.2, "oy": -0.04, "oz": -3.8, "rot": Vector3(0.0, -8.0, 0.0), "sc": 0.95},
			{"p": "res://assets/models/custom/ghibli_herb_greenhouse.glb", "ox": 5.8, "oy": -0.06, "oz": -2.0, "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.86},
		]
		for ai: Dictionary in a_items:
			var dx: float = base_e.x + float(ai["ox"])
			var dz: float = base_e.y + float(ai["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(ai["oy"])
			_place_glb_in_stage(String(ai["p"]), dio_a, Vector3(dx, dy, dz), ai["rot"] as Vector3, float(ai["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 44.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 6.2, base_e.y + 11.8), Vector3(base_e.x + 0.4, mid_he + 2.3, base_e.y - 1.4), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r104_02_spirit_express_station_and_bridge_shrine_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r104_02_spirit_express_station_and_bridge_shrine_world.png"))
		print("[SHOWCASE] Saved r104_02_spirit_express_station_and_bridge_shrine_world.png size=", img_s2.get_size())
		dio_a.queue_free()

		# SHOT 3: r104_03_adriatic_seaplane_boathouse_antique_and_tidal_world.png
		var dio_b := Node3D.new()
		dio_b.name = "R104AdriaticDiorama"
		gw.add_child(dio_b)
		var b_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_whisper_antique_shop.glb", "ox": -5.0, "oy": -0.06, "oz": -2.4, "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.90},
			{"p": "res://assets/models/custom/ghibli_adriatic_seaplane.glb", "ox": 0.4, "oy": 0.02, "oz": 1.6, "rot": Vector3(0.0, -34.0, 0.0), "sc": 0.95},
			{"p": "res://assets/models/custom/ghibli_coastal_boathouse.glb", "ox": 5.4, "oy": 1.15, "oz": -2.2, "rot": Vector3(0.0, -28.0, 0.0), "sc": 0.72},
			{"p": "res://assets/models/custom/ghibli_tidal_treasure_chest.glb", "ox": -2.6, "oy": 0.04, "oz": 2.4, "rot": Vector3(0.0, 18.0, 0.0), "sc": 1.25},
		]
		for bi: Dictionary in b_items:
			var dx: float = base_e.x + float(bi["ox"])
			var dz: float = base_e.y + float(bi["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(bi["oy"])
			_place_glb_in_stage(String(bi["p"]), dio_b, Vector3(dx, dy, dz), bi["rot"] as Vector3, float(bi["sc"]))
		cam_w.look_at_from_position(Vector3(base_e.x + 0.4, mid_he + 6.2, base_e.y + 11.8), Vector3(base_e.x + 0.3, mid_he + 2.3, base_e.y - 1.2), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r104_03_adriatic_seaplane_boathouse_antique_and_tidal_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r104_03_adriatic_seaplane_boathouse_antique_and_tidal_world.png"))
		print("[SHOWCASE] Saved r104_03_adriatic_seaplane_boathouse_antique_and_tidal_world.png size=", img_s3.get_size())
		dio_b.queue_free()
		cam_w.queue_free()

		# SHOT 4: r104_04_spirit_express_tailwind_and_antique_live_hud.png
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var dio_h := Node3D.new()
		dio_h.name = "R104HudProps"
		gw.add_child(dio_h)
		_place_glb_in_stage("res://assets/models/custom/ghibli_spirit_express_train.glb", dio_h, Vector3(base_e.x - 1.2, mid_he - 0.02, base_e.y - 4.2), Vector3(0.0, 56.0, 0.0), 1.02)
		_place_glb_in_stage("res://assets/models/custom/ghibli_whisper_antique_shop.glb", dio_h, Vector3(base_e.x + 5.6, float(_terrain_math.get_height(base_e.x + 5.6, base_e.y - 5.2)) - 0.06, base_e.y - 5.2), Vector3(0.0, -28.0, 0.0), 0.90)
		lp.class_id = "warrior"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 0.6, float(_terrain_math.get_height(base_e.x + 0.6, base_e.y + 4.2)) + 0.05, base_e.y + 4.2)
		var look_t := Vector3(base_e.x + 0.8, mid_he + 2.4, base_e.y - 4.4)
		var to_t := look_t - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_t.x, -to_t.z)
		lp._cam_pitch = -0.06
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.6
		lp.overcharge = 96.0
		lp.shards = 310
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "🚂 SPIRIT EXPRESS TAILWIND! (-2s Move CD • Steam Stride!)", Color(0.96, 0.78, 0.36))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r104_04_spirit_express_tailwind_and_antique_live_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r104_04_spirit_express_tailwind_and_antique_live_hud.png"))
		print("[SHOWCASE] Saved r104_04_spirit_express_tailwind_and_antique_live_hud.png size=", img_s4.get_size())
		dio_h.queue_free()

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)



func _capture_r105_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r105_v11_sprint13_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): r105_01_ghibli_moon_marsh_and_alpine_gallery.png — ALL 8 upgraded R105 GLBs!
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 7.6, 28.0), Vector3(0.0, 3.0, -0.8), Vector3.UP)
	var g105_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/ghibli_bamboo_moon_shrine.glb", "pos": Vector3(-9.2, 0.0, -5.8), "rot": Vector3(0.0, 16.0, 0.0), "sc": 0.64},
		{"path": "res://assets/models/custom/ghibli_marsh_house_mansion.glb", "pos": Vector3(-2.6, 0.72, -5.6), "rot": Vector3(0.0, 14.0, 0.0), "sc": 0.62},
		{"path": "res://assets/models/custom/ghibli_starlight_balloon.glb", "pos": Vector3(3.8, 0.0, -5.8), "rot": Vector3(0.0, -14.0, 0.0), "sc": 0.68},
		{"path": "res://assets/models/custom/ghibli_paper_plane_observatory.glb", "pos": Vector3(9.6, 0.0, -5.4), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.66},
		{"path": "res://assets/models/custom/ghibli_sunflower_windmill.glb", "pos": Vector3(-8.4, 0.0, 3.6), "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.68},
		{"path": "res://assets/models/custom/ghibli_alpine_snow_chalet.glb", "pos": Vector3(-2.4, 0.16, 3.6), "rot": Vector3(0.0, 12.0, 0.0), "sc": 0.76},
		{"path": "res://assets/models/custom/ghibli_alpine_snow_pine.glb", "pos": Vector3(2.4, 0.12, 4.0), "rot": Vector3(0.0, 10.0, 0.0), "sc": 0.96},
		{"path": "res://assets/models/custom/ghibli_frost_crystal_shrine.glb", "pos": Vector3(8.2, 0.08, 3.4), "rot": Vector3(0.0, -20.0, 0.0), "sc": 0.72},
	]
	for gs: Dictionary in g105_specs:
		_place_glb_in_stage(String(gs["path"]), stage, gs["pos"] as Vector3, gs["rot"] as Vector3, float(gs["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r105_01_ghibli_moon_marsh_and_alpine_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r105_01_ghibli_moon_marsh_and_alpine_gallery.png"))
	print("[SHOWCASE] Saved r105_01_ghibli_moon_marsh_and_alpine_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3 & 4 (Live World): Clean sunlit dioramas + Live EN Frostpeak Glacier Resolve HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "assassin"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	_cfg.world_seed = 20261218
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		var clr_stack: Array[Node] = [wb]
		while not clr_stack.is_empty():
			var cn_c: Node = clr_stack.pop_back()
			if cn_c is Node3D and cn_c != wb:
				var cn_nm: String = cn_c.name.to_lower()
				if ("tree" in cn_nm or "birch" in cn_nm or "pine" in cn_nm or "bush" in cn_nm or "rock" in cn_nm):
					var gp_c: Vector3 = (cn_c as Node3D).global_position
					if Vector2(gp_c.x - base_e.x, gp_c.z - base_e.y).length() < 20.0:
						(cn_c as Node3D).visible = false
						continue
			for ch_c in cn_c.get_children():
				clr_stack.append(ch_c)

		# SHOT 2: r105_02_bamboo_moon_marsh_house_sunflower_and_balloon_world.png
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_a := Node3D.new()
		dio_a.name = "R105MoonMarshDiorama"
		gw.add_child(dio_a)
		var a_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_sunflower_windmill.glb", "ox": -6.2, "oy": -0.06, "oz": -1.4, "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.78},
			{"p": "res://assets/models/custom/ghibli_bamboo_moon_shrine.glb", "ox": -0.3, "oy": -0.04, "oz": -2.4, "rot": Vector3(0.0, 6.0, 0.0), "sc": 0.72},
			{"p": "res://assets/models/custom/ghibli_marsh_house_mansion.glb", "ox": 6.2, "oy": 0.80, "oz": -2.0, "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.72},
			{"p": "res://assets/models/custom/ghibli_starlight_balloon.glb", "ox": 1.6, "oy": 2.0, "oz": -6.2, "rot": Vector3(0.0, -14.0, 0.0), "sc": 0.66},
		]
		for ai: Dictionary in a_items:
			var dx: float = base_e.x + float(ai["ox"])
			var dz: float = base_e.y + float(ai["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(ai["oy"])
			_place_glb_in_stage(String(ai["p"]), dio_a, Vector3(dx, dy, dz), ai["rot"] as Vector3, float(ai["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 45.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.5, mid_he + 6.8, base_e.y + 15.6), Vector3(base_e.x + 0.4, mid_he + 3.6, base_e.y - 2.4), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r105_02_bamboo_moon_marsh_house_sunflower_and_balloon_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r105_02_bamboo_moon_marsh_house_sunflower_and_balloon_world.png"))
		print("[SHOWCASE] Saved r105_02_bamboo_moon_marsh_house_sunflower_and_balloon_world.png size=", img_s2.get_size())
		dio_a.queue_free()

		# SHOT 3: r105_03_paper_observatory_alpine_chalet_pine_and_frost_shrine_world.png
		var dio_b := Node3D.new()
		dio_b.name = "R105AlpineDiorama"
		gw.add_child(dio_b)
		var b_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_paper_plane_observatory.glb", "ox": -6.6, "oy": -0.06, "oz": -1.8, "rot": Vector3(0.0, 20.0, 0.0), "sc": 0.78},
			{"p": "res://assets/models/custom/ghibli_alpine_snow_chalet.glb", "ox": 0.0, "oy": 0.14, "oz": -2.0, "rot": Vector3(0.0, 6.0, 0.0), "sc": 0.86},
			{"p": "res://assets/models/custom/ghibli_alpine_snow_pine.glb", "ox": -3.4, "oy": 0.08, "oz": -3.2, "rot": Vector3(0.0, 14.0, 0.0), "sc": 1.02},
			{"p": "res://assets/models/custom/ghibli_alpine_snow_pine.glb", "ox": 3.4, "oy": 0.08, "oz": -3.0, "rot": Vector3(0.0, -22.0, 0.0), "sc": 0.96},
			{"p": "res://assets/models/custom/ghibli_frost_crystal_shrine.glb", "ox": 6.6, "oy": 0.04, "oz": -1.8, "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.80},
		]
		for bi: Dictionary in b_items:
			var dx: float = base_e.x + float(bi["ox"])
			var dz: float = base_e.y + float(bi["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(bi["oy"])
			_place_glb_in_stage(String(bi["p"]), dio_b, Vector3(dx, dy, dz), bi["rot"] as Vector3, float(bi["sc"]))
		cam_w.look_at_from_position(Vector3(base_e.x + 0.2, mid_he + 6.4, base_e.y + 14.8), Vector3(base_e.x + 0.1, mid_he + 2.8, base_e.y - 2.0), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r105_03_paper_observatory_alpine_chalet_pine_and_frost_shrine_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r105_03_paper_observatory_alpine_chalet_pine_and_frost_shrine_world.png"))
		print("[SHOWCASE] Saved r105_03_paper_observatory_alpine_chalet_pine_and_frost_shrine_world.png size=", img_s3.get_size())
		dio_b.queue_free()
		cam_w.queue_free()

		# SHOT 4: r105_04_frostpeak_glacier_resolve_and_moon_shrine_live_hud.png
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var dio_h := Node3D.new()
		dio_h.name = "R105HudProps"
		gw.add_child(dio_h)
		_place_glb_in_stage("res://assets/models/custom/ghibli_frost_crystal_shrine.glb", dio_h, Vector3(base_e.x - 1.0, mid_he + 0.04, base_e.y - 4.8), Vector3(0.0, 14.0, 0.0), 0.92)
		_place_glb_in_stage("res://assets/models/custom/ghibli_alpine_snow_chalet.glb", dio_h, Vector3(base_e.x + 5.6, float(_terrain_math.get_height(base_e.x + 5.6, base_e.y - 5.2)) + 0.14, base_e.y - 5.2), Vector3(0.0, -28.0, 0.0), 0.86)
		lp.class_id = "assassin"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 0.6, float(_terrain_math.get_height(base_e.x + 0.6, base_e.y + 4.2)) + 0.05, base_e.y + 4.2)
		var look_t := Vector3(base_e.x + 0.6, mid_he + 2.8, base_e.y - 4.8)
		var to_t := look_t - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_t.x, -to_t.z)
		lp._cam_pitch = -0.06
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.6
		lp.overcharge = 94.0
		lp.shards = 325
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "❄️ FROSTPEAK GLACIER RESOLVE! (Slow Cleansed • -2s Move CD!)", Color(0.56, 0.94, 1.0))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r105_04_frostpeak_glacier_resolve_and_moon_shrine_live_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r105_04_frostpeak_glacier_resolve_and_moon_shrine_live_hud.png"))
		print("[SHOWCASE] Saved r105_04_frostpeak_glacier_resolve_and_moon_shrine_live_hud.png size=", img_s4.get_size())
		dio_h.queue_free()

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)


# ==============================================================================
# ROUND 106 (Phase 5 Sprint 14) 1080p SHOWCASE — 8 Caldera, Magma Boss & Oasis GLBs (110 Phase-5 GLBs!)
# ==============================================================================
func _capture_r106_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r106_v11_sprint14_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): All 8 R106 Studio Ghibli Caldera, Magma Boss & Oasis GLBs
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 9.2, 28.6), Vector3(0.0, 2.8, -0.4), Vector3.UP)
	var g106_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/ghibli_volcanic_caldera_forge.glb", "pos": Vector3(-8.4, 0.36, -3.4), "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.62},
		{"path": "res://assets/models/custom/ghibli_caldera_lantern_shrine.glb", "pos": Vector3(-1.4, 0.32, -4.0), "rot": Vector3(0.0, 14.0, 0.0), "sc": 0.80},
		{"path": "res://assets/models/custom/ghibli_mirage_oasis_shrine.glb", "pos": Vector3(5.0, 0.24, -4.0), "rot": Vector3(0.0, -14.0, 0.0), "sc": 0.72},
		{"path": "res://assets/models/custom/ghibli_desert_adobe_pavilion.glb", "pos": Vector3(11.0, 0.22, -2.6), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.78},
		{"path": "res://assets/models/custom/ghibli_magma_colossus_boss.glb", "pos": Vector3(-6.2, 0.05, 3.8), "rot": Vector3(0.0, 20.0, 0.0), "sc": 0.92},
		{"path": "res://assets/models/custom/ghibli_basalt_geyser_spire.glb", "pos": Vector3(-0.8, 0.36, 4.0), "rot": Vector3(0.0, 12.0, 0.0), "sc": 0.88},
		{"path": "res://assets/models/custom/ghibli_volcanic_ember_cedar.glb", "pos": Vector3(4.6, 0.32, 3.8), "rot": Vector3(0.0, -12.0, 0.0), "sc": 0.82},
		{"path": "res://assets/models/custom/ghibli_oasis_date_palm.glb", "pos": Vector3(9.4, 0.26, 3.8), "rot": Vector3(0.0, -20.0, 0.0), "sc": 0.84},
	]
	for gs: Dictionary in g106_specs:
		_place_glb_in_stage(String(gs["path"]), stage, gs["pos"] as Vector3, gs["rot"] as Vector3, float(gs["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r106_01_ghibli_caldera_and_oasis_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r106_01_ghibli_caldera_and_oasis_gallery.png"))
	print("[SHOWCASE] Saved r106_01_ghibli_caldera_and_oasis_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3 & 4 (Live World): Deterministic sunlit dioramas + Live EN Calcifer Hearth Surge HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "mage"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	_cfg.world_seed = 20261218
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		var clr_stack: Array[Node] = [wb]
		while not clr_stack.is_empty():
			var cn_c: Node = clr_stack.pop_back()
			if cn_c is Node3D and cn_c != wb:
				var cn_nm: String = cn_c.name.to_lower()
				if ("tree" in cn_nm or "birch" in cn_nm or "pine" in cn_nm or "bush" in cn_nm or "rock" in cn_nm):
					var gp_c: Vector3 = (cn_c as Node3D).global_position
					if Vector2(gp_c.x - base_e.x, gp_c.z - base_e.y).length() < 20.0:
						(cn_c as Node3D).visible = false
						continue
			for ch_c in cn_c.get_children():
				clr_stack.append(ch_c)

		# SHOT 2: r106_02_magma_colossus_caldera_forge_shrine_and_geyser_world.png
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_a := Node3D.new()
		dio_a.name = "R106CalderaDiorama"
		gw.add_child(dio_a)
		var a_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_volcanic_ember_cedar.glb", "ox": -9.4, "oy": 0.24, "oz": -0.6, "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.80},
			{"p": "res://assets/models/custom/ghibli_volcanic_caldera_forge.glb", "ox": -5.6, "oy": 0.25, "oz": -3.2, "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.72},
			{"p": "res://assets/models/custom/ghibli_magma_colossus_boss.glb", "ox": 0.6, "oy": 0.02, "oz": -0.6, "rot": Vector3(0.0, 10.0, 0.0), "sc": 0.98},
			{"p": "res://assets/models/custom/ghibli_caldera_lantern_shrine.glb", "ox": 6.4, "oy": 0.22, "oz": -2.4, "rot": Vector3(0.0, -22.0, 0.0), "sc": 0.88},
			{"p": "res://assets/models/custom/ghibli_basalt_geyser_spire.glb", "ox": 5.0, "oy": 0.26, "oz": 2.4, "rot": Vector3(0.0, -32.0, 0.0), "sc": 0.84},
		]
		for ai: Dictionary in a_items:
			var dx: float = base_e.x + float(ai["ox"])
			var dz: float = base_e.y + float(ai["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(ai["oy"])
			_place_glb_in_stage(String(ai["p"]), dio_a, Vector3(dx, dy, dz), ai["rot"] as Vector3, float(ai["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 45.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.0, mid_he + 6.8, base_e.y + 16.4), Vector3(base_e.x - 0.4, mid_he + 2.8, base_e.y - 1.8), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r106_02_magma_colossus_caldera_forge_shrine_and_geyser_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r106_02_magma_colossus_caldera_forge_shrine_and_geyser_world.png"))
		print("[SHOWCASE] Saved r106_02_magma_colossus_caldera_forge_shrine_and_geyser_world.png size=", img_s2.get_size())
		dio_a.queue_free()

		# SHOT 3: r106_03_mirage_oasis_shrine_adobe_pavilion_palm_and_cedar_world.png
		var dio_b := Node3D.new()
		dio_b.name = "R106OasisDiorama"
		gw.add_child(dio_b)
		var b_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_oasis_date_palm.glb", "ox": -6.2, "oy": 0.16, "oz": -1.4, "rot": Vector3(0.0, 26.0, 0.0), "sc": 0.96},
			{"p": "res://assets/models/custom/ghibli_mirage_oasis_shrine.glb", "ox": -0.6, "oy": 0.12, "oz": -2.2, "rot": Vector3(0.0, 8.0, 0.0), "sc": 0.84},
			{"p": "res://assets/models/custom/ghibli_desert_adobe_pavilion.glb", "ox": 6.0, "oy": 0.16, "oz": -1.8, "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.88},
			{"p": "res://assets/models/custom/ghibli_oasis_date_palm.glb", "ox": 2.8, "oy": 0.16, "oz": -4.6, "rot": Vector3(0.0, -40.0, 0.0), "sc": 0.92},
		]
		for bi: Dictionary in b_items:
			var dx: float = base_e.x + float(bi["ox"])
			var dz: float = base_e.y + float(bi["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(bi["oy"])
			_place_glb_in_stage(String(bi["p"]), dio_b, Vector3(dx, dy, dz), bi["rot"] as Vector3, float(bi["sc"]))
		cam_w.look_at_from_position(Vector3(base_e.x + 0.4, mid_he + 6.4, base_e.y + 14.6), Vector3(base_e.x + 0.2, mid_he + 3.0, base_e.y - 2.0), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r106_03_mirage_oasis_shrine_adobe_pavilion_palm_and_cedar_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r106_03_mirage_oasis_shrine_adobe_pavilion_palm_and_cedar_world.png"))
		print("[SHOWCASE] Saved r106_03_mirage_oasis_shrine_adobe_pavilion_palm_and_cedar_world.png size=", img_s3.get_size())
		dio_b.queue_free()
		cam_w.queue_free()

		# SHOT 4: r106_04_magma_colossus_hearth_surge_and_oasis_live_hud.png
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var dio_h := Node3D.new()
		dio_h.name = "R106HudProps"
		gw.add_child(dio_h)
		_place_glb_in_stage("res://assets/models/custom/ghibli_magma_colossus_boss.glb", dio_h, Vector3(base_e.x - 1.2, mid_he + 0.04, base_e.y - 4.8), Vector3(0.0, 18.0, 0.0), 1.02)
		_place_glb_in_stage("res://assets/models/custom/ghibli_mirage_oasis_shrine.glb", dio_h, Vector3(base_e.x + 5.8, float(_terrain_math.get_height(base_e.x + 5.8, base_e.y - 5.4)) + 0.14, base_e.y - 5.4), Vector3(0.0, -26.0, 0.0), 0.78)
		lp.class_id = "mage"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 0.6, float(_terrain_math.get_height(base_e.x + 0.6, base_e.y + 4.4)) + 0.05, base_e.y + 4.4)
		var look_t := Vector3(base_e.x + 0.6, mid_he + 2.9, base_e.y - 4.8)
		var to_t := look_t - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_t.x, -to_t.z)
		lp._cam_pitch = -0.06
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.6
		lp.overcharge = 96.0
		lp.shards = 360
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "🔥 CALCIFER HEARTH SURGE! (-2.5s Move CD • Thermal Stride!)", Color(1.0, 0.62, 0.18))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r106_04_magma_colossus_hearth_surge_and_oasis_live_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r106_04_magma_colossus_hearth_surge_and_oasis_live_hud.png"))
		print("[SHOWCASE] Saved r106_04_magma_colossus_hearth_surge_and_oasis_live_hud.png size=", img_s4.get_size())
		dio_h.queue_free()

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)


# ==============================================================================
# ROUND 107 (Phase 5 Sprint 15) 1080p SHOWCASE — 5/5 Boss Pantheon & Celestial Sky (118 Phase-5 GLBs!)
# ==============================================================================
func _capture_r107_showcase_1080() -> void:
	var out_dir: String = OUT_DIR.path_join("r107_v11_sprint15_1080p")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var brain_dir: String = OS.get_environment("RCR_BRAIN_SHOWCASE_DIR").strip_edges()
	if not brain_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(brain_dir)
	DisplayServer.window_set_size(Vector2i(1920, 1080))
	await process_frame
	await process_frame

	# SHOT 1 (Studio Stage): All 8 R107 Studio Ghibli Boss #4/#5 & Celestial Sky GLBs
	var st := _create_studio_stage(Vector2i(1920, 1080))
	var vp: SubViewport = st["vp"]
	var cam: Camera3D = st["cam"]
	var stage: Node3D = st["stage"]
	cam.fov = 40.0
	cam.look_at_from_position(Vector3(0.0, 9.6, 30.2), Vector3(0.0, 3.2, -0.5), Vector3.UP)
	var g107_specs: Array[Dictionary] = [
		{"path": "res://assets/models/custom/ghibli_laputa_floating_citadel.glb", "pos": Vector3(-8.8, 4.4, -5.6), "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.36},
		{"path": "res://assets/models/custom/ghibli_royal_sky_airship.glb", "pos": Vector3(1.2, 4.4, -6.0), "rot": Vector3(0.0, -34.0, 0.0), "sc": 0.56},
		{"path": "res://assets/models/custom/ghibli_sky_glider_ring.glb", "pos": Vector3(9.6, 4.0, -5.2), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.72},
		{"path": "res://assets/models/custom/boss_frost_wyrm.glb", "pos": Vector3(-8.6, 0.06, 4.2), "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.96},
		{"path": "res://assets/models/custom/boss_sun_sphinx.glb", "pos": Vector3(-1.8, 0.04, 4.2), "rot": Vector3(0.0, 10.0, 0.0), "sc": 0.96},
		{"path": "res://assets/models/custom/ghibli_konpeito_meteor_crystal.glb", "pos": Vector3(3.2, 0.04, 5.2), "rot": Vector3(0.0, -14.0, 0.0), "sc": 1.35},
		{"path": "res://assets/models/custom/ghibli_starforge_anvil_crystal.glb", "pos": Vector3(6.2, 1.45, 5.2), "rot": Vector3(0.0, -18.0, 0.0), "sc": 1.90},
		{"path": "res://assets/models/custom/ghibli_sky_parachute_crate.glb", "pos": Vector3(10.0, 0.04, 4.4), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.96},
	]
	for gs: Dictionary in g107_specs:
		_place_glb_in_stage(String(gs["path"]), stage, gs["pos"] as Vector3, gs["rot"] as Vector3, float(gs["sc"]))
	for _f in range(10):
		await process_frame
	var img_s1 := vp.get_texture().get_image()
	img_s1.save_png(out_dir.path_join("r107_01_ghibli_pantheon_bosses_and_sky_gallery.png"))
	if not brain_dir.is_empty():
		img_s1.save_png(brain_dir.path_join("r107_01_ghibli_pantheon_bosses_and_sky_gallery.png"))
	print("[SHOWCASE] Saved r107_01_ghibli_pantheon_bosses_and_sky_gallery.png size=", img_s1.get_size())
	_clear_stage(stage)
	vp.queue_free()
	await process_frame

	# SHOTS 2, 3 & 4 (Live World): Deterministic sunlit dioramas + Live EN Solar Pharaoh Radiance HUD!
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.sky_drop_entry_enabled = false
	_cfg.set_ui_language("en", false)
	_cfg.set_active_input_device("kbm")
	_cfg.set_realm_modifier("classic", false)
	_net.start_solo(0)
	_cfg.world_seed = 20261218
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(14):
		await process_frame
	var lp: Node3D = gw.local_player as Node3D
	var wb: Node3D = gw.world_builder as Node3D
	if is_instance_valid(lp) and is_instance_valid(wb):
		lp.set_physics_process(false)
		if gw.hud != null and gw.hud._first_match_guide_panel != null:
			gw.hud._first_match_guide_panel.visible = false
		var base_e := Vector2(-42.0, 48.0)
		var mid_he: float = float(_terrain_math.get_height(base_e.x, base_e.y))
		var clr_stack: Array[Node] = [wb]
		while not clr_stack.is_empty():
			var cn_c: Node = clr_stack.pop_back()
			if cn_c is Node3D and cn_c != wb:
				var cn_nm: String = cn_c.name.to_lower()
				if ("tree" in cn_nm or "birch" in cn_nm or "pine" in cn_nm or "bush" in cn_nm or "rock" in cn_nm):
					var gp_c: Vector3 = (cn_c as Node3D).global_position
					if Vector2(gp_c.x - base_e.x, gp_c.z - base_e.y).length() < 20.0:
						(cn_c as Node3D).visible = false
						continue
			for ch_c in cn_c.get_children():
				clr_stack.append(ch_c)

		# SHOT 2: r107_02_frost_wyrm_sun_sphinx_and_konpeito_starforge_world.png
		if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		var dio_a := Node3D.new()
		dio_a.name = "R107BossPantheonDiorama"
		gw.add_child(dio_a)
		var a_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/boss_frost_wyrm.glb", "ox": -4.6, "oy": 0.04, "oz": -1.8, "rot": Vector3(0.0, 22.0, 0.0), "sc": 1.05},
			{"p": "res://assets/models/custom/boss_sun_sphinx.glb", "ox": 4.4, "oy": 0.02, "oz": -1.8, "rot": Vector3(0.0, -22.0, 0.0), "sc": 1.05},
			{"p": "res://assets/models/custom/ghibli_konpeito_meteor_crystal.glb", "ox": -0.2, "oy": 0.02, "oz": 1.8, "rot": Vector3(0.0, 14.0, 0.0), "sc": 1.35},
			{"p": "res://assets/models/custom/ghibli_starforge_anvil_crystal.glb", "ox": -0.2, "oy": 2.95, "oz": 1.8, "rot": Vector3(0.0, -18.0, 0.0), "sc": 1.75},
		]
		for ai: Dictionary in a_items:
			var dx: float = base_e.x + float(ai["ox"])
			var dz: float = base_e.y + float(ai["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(ai["oy"])
			_place_glb_in_stage(String(ai["p"]), dio_a, Vector3(dx, dy, dz), ai["rot"] as Vector3, float(ai["sc"]))
		var cam_w := Camera3D.new()
		cam_w.fov = 45.0
		cam_w.far = 1400.0
		root.add_child(cam_w)
		cam_w.current = true
		cam_w.look_at_from_position(Vector3(base_e.x + 0.0, mid_he + 6.0, base_e.y + 14.2), Vector3(base_e.x + 0.0, mid_he + 2.6, base_e.y - 1.2), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s2 := root.get_texture().get_image()
		img_s2.save_png(out_dir.path_join("r107_02_frost_wyrm_sun_sphinx_and_konpeito_starforge_world.png"))
		if not brain_dir.is_empty():
			img_s2.save_png(brain_dir.path_join("r107_02_frost_wyrm_sun_sphinx_and_konpeito_starforge_world.png"))
		print("[SHOWCASE] Saved r107_02_frost_wyrm_sun_sphinx_and_konpeito_starforge_world.png size=", img_s2.get_size())
		dio_a.queue_free()

		# SHOT 3: r107_03_laputa_citadel_royal_airship_sky_ring_and_crate_world.png
		var dio_b := Node3D.new()
		dio_b.name = "R107SkySetpiecesDiorama"
		gw.add_child(dio_b)
		var b_items: Array[Dictionary] = [
			{"p": "res://assets/models/custom/ghibli_laputa_floating_citadel.glb", "ox": -6.2, "oy": 5.2, "oz": -4.4, "rot": Vector3(0.0, 22.0, 0.0), "sc": 0.42},
			{"p": "res://assets/models/custom/ghibli_royal_sky_airship.glb", "ox": 3.4, "oy": 5.8, "oz": -3.6, "rot": Vector3(0.0, -34.0, 0.0), "sc": 0.68},
			{"p": "res://assets/models/custom/ghibli_sky_glider_ring.glb", "ox": 0.4, "oy": 3.6, "oz": 1.6, "rot": Vector3(0.0, 18.0, 0.0), "sc": 0.68},
			{"p": "res://assets/models/custom/ghibli_sky_parachute_crate.glb", "ox": 6.4, "oy": 0.08, "oz": 1.8, "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.96},
		]
		for bi: Dictionary in b_items:
			var dx: float = base_e.x + float(bi["ox"])
			var dz: float = base_e.y + float(bi["oz"])
			var dy: float = float(_terrain_math.get_height(dx, dz)) + float(bi["oy"])
			_place_glb_in_stage(String(bi["p"]), dio_b, Vector3(dx, dy, dz), bi["rot"] as Vector3, float(bi["sc"]))
		cam_w.look_at_from_position(Vector3(base_e.x + 0.6, mid_he + 7.2, base_e.y + 17.6), Vector3(base_e.x + 0.2, mid_he + 4.4, base_e.y - 2.2), Vector3.UP)
		for _f in range(12):
			await process_frame
		var img_s3 := root.get_texture().get_image()
		img_s3.save_png(out_dir.path_join("r107_03_laputa_citadel_royal_airship_sky_ring_and_crate_world.png"))
		if not brain_dir.is_empty():
			img_s3.save_png(brain_dir.path_join("r107_03_laputa_citadel_royal_airship_sky_ring_and_crate_world.png"))
		print("[SHOWCASE] Saved r107_03_laputa_citadel_royal_airship_sky_ring_and_crate_world.png size=", img_s3.get_size())
		dio_b.queue_free()
		cam_w.queue_free()

		# SHOT 4: r107_04_pantheon_solar_radiance_and_sky_citadel_live_hud.png
		if gw.hud != null and bool(gw.hud.get("_photo_mode_hud")):
			gw.hud.toggle_photo_mode_hud()
		if lp._camera != null:
			lp._camera.current = true
		var dio_h := Node3D.new()
		dio_h.name = "R107HudProps"
		gw.add_child(dio_h)
		_place_glb_in_stage("res://assets/models/custom/boss_sun_sphinx.glb", dio_h, Vector3(base_e.x - 1.4, mid_he + 0.04, base_e.y - 5.2), Vector3(0.0, 20.0, 0.0), 1.04)
		_place_glb_in_stage("res://assets/models/custom/boss_frost_wyrm.glb", dio_h, Vector3(base_e.x + 5.2, float(_terrain_math.get_height(base_e.x + 5.2, base_e.y - 5.6)) + 0.06, base_e.y - 5.6), Vector3(0.0, -24.0, 0.0), 1.02)
		_place_glb_in_stage("res://assets/models/custom/ghibli_royal_sky_airship.glb", dio_h, Vector3(base_e.x + 1.8, mid_he + 9.2, base_e.y - 12.0), Vector3(0.0, -32.0, 0.0), 0.54)
		lp.class_id = "hunter"
		lp.weapon_rarity = 4
		lp.starforged_weapon = true
		lp.sync_inventory_now()
		var stand_p := Vector3(base_e.x + 0.6, float(_terrain_math.get_height(base_e.x + 0.6, base_e.y + 4.4)) + 0.05, base_e.y + 4.4)
		var look_t := Vector3(base_e.x + 0.6, mid_he + 3.0, base_e.y - 5.2)
		var to_t := look_t - stand_p
		lp.global_position = stand_p
		lp._cam_yaw = atan2(-to_t.x, -to_t.z)
		lp._cam_pitch = -0.05
		lp._visual_yaw = lp._cam_yaw + PI
		if lp._visual_pivot != null:
			lp._visual_pivot.rotation.y = lp._visual_yaw
		if lp._cam_pivot != null:
			lp._cam_pivot.rotation = Vector3(lp._cam_pitch, lp._cam_yaw, 0.0)
		lp._cam_cur_dist = 4.6
		lp.overcharge = 98.0
		lp.shards = 415
		if gw.hud != null:
			gw.hud.call("set_interaction_prompt", "")
			if gw.hud.has_method("set_sandbox_panel_collapsed"):
				gw.hud.call("set_sandbox_panel_collapsed", true)
			gw.hud.call("_on_gameplay_settings_changed")
			gw.hud.refresh_player_stats(lp)
			gw.hud.refresh_world_status()
			if gw.hud.has_method("push_combat_popup"):
				gw.hud.call("push_combat_popup", "☀️ SOLAR PHARAOH RADIANCE! (-2.5s Move CD • Solar Stride!)", Color(1.0, 0.88, 0.34))
		for _f in range(14):
			await process_frame
		var img_s4 := root.get_texture().get_image()
		img_s4.save_png(out_dir.path_join("r107_04_pantheon_solar_radiance_and_sky_citadel_live_hud.png"))
		if not brain_dir.is_empty():
			img_s4.save_png(brain_dir.path_join("r107_04_pantheon_solar_radiance_and_sky_citadel_live_hud.png"))
		print("[SHOWCASE] Saved r107_04_pantheon_solar_radiance_and_sky_citadel_live_hud.png size=", img_s4.get_size())
		dio_h.queue_free()

	gw.queue_free()
	await process_frame
	_cfg.match_pace = "standard"
	_cfg.set_realm_modifier("classic", false)
	_cfg.set_ui_language("th", false)
