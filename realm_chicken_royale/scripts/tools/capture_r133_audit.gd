extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"
const MatchLoaderScript := preload("res://scripts/services/match_loader.gd")


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R133StudioStage"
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
	env.glow_intensity = 0.30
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

	# Shot 1: Top 8 Hero Landmarks Planar Polish in Daylight Studio Showcase
	var st1 := _make_studio_stage()
	_place_glb(st1, "res://assets/models/custom/ghibli_laputa_floating_citadel.glb", Vector3(-16.0, 12.0, -14.0),  14.0, 0.52)
	_place_glb(st1, "res://assets/models/custom/ghibli_royal_sky_airship.glb",       Vector3( 15.0, 13.5, -13.0), -28.0, 0.60)
	_place_glb(st1, "res://assets/models/custom/fantasy_clock_belltower.glb",        Vector3(  0.0,  0.0, -14.0),   0.0, 0.90)
	_place_glb(st1, "res://assets/models/custom/ghibli_sunflower_windmill.glb",      Vector3(-19.5,  0.0,  -3.0),  20.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/fantasy_observatory_gazebo.glb",     Vector3( -7.5,  0.0,   1.5),  10.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/fountain_wishing_shrine.glb",        Vector3(  4.5,  0.0,   3.0),  -6.0, 1.05)
	_place_glb(st1, "res://assets/models/custom/ghibli_bamboo_moon_shrine.glb",      Vector3( 14.0,  0.0,   1.5), -14.0, 0.95)
	_place_glb(st1, "res://assets/models/custom/ghibli_mirage_oasis_shrine.glb",     Vector3( 23.0,  0.0,  -3.5), -22.0, 1.00)

	var cam1 := Camera3D.new()
	cam1.fov = 46.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(1.0, 12.0, 34.0), Vector3(1.0, 6.0, -5.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r133_01_top_8_hero_landmarks_planar_polish_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Studio Ghibli MatchLoader Overlay (EN) over MainMenu
	var gc := root.get_node_or_null("GameConfig")
	if gc != null:
		gc.set("ui_language", "en")
		gc.set("match_mode", "solo")
		gc.set("match_pace", "standard")
		gc.set("active_realm_modifier", "turbo_forge")
	var mm_ps := load("res://scenes/main_menu.tscn") as PackedScene
	var mm := mm_ps.instantiate()
	root.add_child(mm)
	for _k in range(6):
		await process_frame
	var ov_en: Node = MatchLoaderScript.create_preview_overlay(self, "", "🏝️ Building Ghibli Island & Biomes...", 0.78)
	await _save_vp(OUT_DIR + "/r133_02_ghibli_match_loader_overlay_en_1080p.png")
	ov_en.queue_free()
	await process_frame

	# Shot 3: Studio Ghibli MatchLoader Overlay (TH) over MainMenu
	if gc != null:
		gc.set("ui_language", "th")
		gc.set("match_mode", "duel_1v1")
		gc.set("match_pace", "standard")
		gc.set("active_realm_modifier", "classic")
	var ov_th: Node = MatchLoaderScript.create_preview_overlay(self, "", "🏝️ กำลังสร้างเกาะและไบโอม Ghibli...", 0.64)
	await _save_vp(OUT_DIR + "/r133_03_ghibli_match_loader_overlay_th_1080p.png")
	ov_th.queue_free()
	mm.queue_free()
	await process_frame
	quit(0)
