extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R129StudioStage"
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
	env.glow_intensity = 0.35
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
	pm.size = Vector2(220.0, 220.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.32, 0.52, 0.27)
	fmat.roughness = 0.92
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)
	return stage


func _add_plinth(stage: Node3D, pos: Vector3, r: float = 0.72, h: float = 0.45) -> void:
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r * 1.12
	cm.height = h
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.64, 0.60, 0.54)
	mat.roughness = 0.85
	cm.material = mat
	mi.mesh = cm
	mi.position = Vector3(pos.x, h * 0.5, pos.z)
	stage.add_child(mi)


func _save_vp(path: String) -> void:
	for _i in range(6):
		await process_frame
	var img := root.get_viewport().get_texture().get_image()
	if img != null:
		img.save_png(path)
		print("SAVED: ", path, " (", img.get_width(), "x", img.get_height(), ")")


func _place_glb(stage: Node3D, path: String, pos: Vector3, rot_deg: Vector3, sc: float = 1.0) -> Node3D:
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("Failed to load " + path)
		return null
	var inst := ps.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees = rot_deg
	inst.scale = Vector3.ONE * sc
	stage.add_child(inst)
	return inst


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	# Shot 1: ALL 8/8 Class Weapons (4 Standard + 4 Mythic Tier-4) + Wind Crystal Spire + Chicken Trophy (0 Embedded Textures!)
	var st1 := _make_studio_stage()
	# Left & Right Hero Framing: Wind Crystal Spire & Golden Chicken Trophy
	_place_glb(st1, "res://assets/models/custom/wind_crystal_spire.glb", Vector3(-6.2, 0.0, -2.4), Vector3(0.0, 22.0, 0.0), 0.72)
	_add_plinth(st1, Vector3(6.2, 0.0, -2.2), 1.05, 0.55)
	_place_glb(st1, "res://assets/models/custom/chicken_trophy.glb", Vector3(6.2, 0.55, -2.2), Vector3(0.0, -22.0, 0.0), 1.75)

	# Back row: 4 Mythic Tier-4 Weapons elevated on stone plinths
	var mythic_specs := [
		["res://assets/models/custom/weapon_mythic_axe.glb",    -3.3, Vector3(0.0, 28.0, 0.0), 1.85, 1.45],
		["res://assets/models/custom/weapon_mythic_staff.glb",  -1.1, Vector3(0.0, 20.0, 0.0), 1.65, 1.55],
		["res://assets/models/custom/weapon_mythic_sniper.glb",  1.1, Vector3(0.0, 72.0, 10.0), 1.95, 1.55],
		["res://assets/models/custom/weapon_mythic_bow.glb",     3.3, Vector3(0.0, 58.0, 0.0), 1.85, 1.55],
	]
	for ms in mythic_specs:
		var mx: float = float(ms[1])
		_add_plinth(st1, Vector3(mx, 0.0, -1.6), 0.68, 0.55)
		_place_glb(st1, String(ms[0]), Vector3(mx, float(ms[4]), -1.6), ms[2] as Vector3, float(ms[3]))

	# Front row: 4 Standard Class Weapons elevated on lower stone plinths
	var std_specs := [
		["res://assets/models/custom/weapon_axe.glb",    -3.3, Vector3(0.0, 28.0, 0.0), 1.75, 1.15],
		["res://assets/models/custom/weapon_staff.glb",  -1.1, Vector3(0.0, 20.0, 0.0), 1.55, 1.25],
		["res://assets/models/custom/weapon_sniper.glb",  1.1, Vector3(0.0, 72.0, 10.0), 1.85, 1.25],
		["res://assets/models/custom/weapon_bow.glb",     3.3, Vector3(0.0, 58.0, 0.0), 1.75, 1.25],
	]
	for ss in std_specs:
		var sx: float = float(ss[1])
		_add_plinth(st1, Vector3(sx, 0.0, 1.6), 0.62, 0.42)
		_place_glb(st1, String(ss[0]), Vector3(sx, float(ss[4]), 1.6), ss[2] as Vector3, float(ss[3]))

	var cam1 := Camera3D.new()
	cam1.fov = 42.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 3.8, 12.2), Vector3(0.0, 1.75, -0.5), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r129_01_all_8_class_weapons_spire_and_trophy_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Cozy Tour ("explore") -> 1v1 Rival Duel Transition Proof (Zero Sandbox HUD Overlap + Clean Duel HUD & POI Discovery!)
	var gc := root.get_node_or_null("GameConfig")
	var nm := root.get_node_or_null("NetworkManager")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_pace", "explore") # Simulate coming straight from Cozy Tour!
		gc.set("selected_class", "warrior")
	if nm != null:
		nm.call("start_solo_rival_duel")
	if gc != null:
		print("[R129-AUDIT] After start_solo_rival_duel: match_mode=", gc.get("match_mode"), " match_pace=", gc.get("match_pace"))

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _f in range(18):
		await process_frame

	var lp = gw.get("local_player")
	if is_instance_valid(lp):
		lp.set("weapon_rarity", 3) # Equip optimized Mythic Axe!
		lp.call("sync_inventory_now")
		gw.set("_last_poi_id", "")
		gw.call("_check_poi_discovery")
	for _f2 in range(10):
		await process_frame
	await _save_vp(OUT_DIR + "/r129_02_cozy_to_duel_clean_hud_and_poi_ambient_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
	gw.queue_free()
	await process_frame
	quit(0)
