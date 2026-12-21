extends SceneTree

## Round 111 (Phase 6 Sprint 4): 1080p Silent Forward+ Vulkan Studio Gallery for the 5 Rebuilt Heavy World GLBs
## Renders r111_01_rebuilt_heavy_world_props_gallery_1080p.png for visual Pass-2 inspection!


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cap_dir: String = OS.get_environment("RCR_R111_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r111_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	var stage := Node3D.new()
	root.add_child(stage)

	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.34, 0.62, 0.92)
	smat.sky_horizon_color = Color(0.86, 0.92, 0.96)
	smat.ground_bottom_color = Color(0.32, 0.48, 0.30)
	smat.ground_horizon_color = Color(0.66, 0.78, 0.64)
	sky.sky_material = smat
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.68
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.environment = e
	stage.add_child(env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40.0, 32.0, 0.0)
	sun.light_energy = 1.40
	sun.light_color = Color(1.0, 0.94, 0.84)
	sun.shadow_enabled = true
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(56.0, 38.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.38, 0.58, 0.34)
	fmat.roughness = 0.88
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)

	var items := [
		{"p": "res://assets/models/custom/ghibli_vertical_watchtower_ruin.glb", "pos": Vector3(-5.8, 0.0, -4.2), "rot": 20.0, "sc": 0.72},
		{"p": "res://assets/models/custom/ghibli_zipline_anchor_tower.glb", "pos": Vector3(0.4, 0.0, -4.0), "rot": -28.0, "sc": 0.84},
		{"p": "res://assets/models/custom/ghibli_desert_sun_sail_pad.glb", "pos": Vector3(5.6, 0.0, -2.6), "rot": -22.0, "sc": 1.05},
		{"p": "res://assets/models/custom/ghibli_night_market_food_stall.glb", "pos": Vector3(-2.6, 0.12, 1.4), "rot": 18.0, "sc": 0.95},
		{"p": "res://assets/models/custom/ghibli_gold_soot_goblin.glb", "pos": Vector3(2.2, 0.0, 2.6), "rot": -24.0, "sc": 1.45},
	]
	for it in items:
		var ps := load(String(it["p"])) as PackedScene
		if ps != null:
			var nd := ps.instantiate() as Node3D
			nd.position = it["pos"]
			nd.rotation_degrees = Vector3(0.0, float(it["rot"]), 0.0)
			nd.scale = Vector3.ONE * float(it["sc"])
			stage.add_child(nd)

	var cam := Camera3D.new()
	cam.position = Vector3(0.2, 3.8, 10.6)
	cam.fov = 44.0
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 1.85, -1.0), Vector3.UP)
	cam.current = true

	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img: Image = root.get_texture().get_image()
	if img != null and not img.is_empty():
		var out_p := cap_dir.path_join("r111_01_rebuilt_heavy_world_props_gallery_1080p.png")
		img.save_png(out_p)
		print("[R111_AUDIT] Saved: ", out_p)

	stage.queue_free()
	quit(0)
