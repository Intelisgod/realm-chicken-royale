extends SceneTree

## Round 110 (Phase 6 Sprint 3): 1080p Silent Forward+ Vulkan Studio Gallery for the 5 Rebuilt Heavy World GLBs
## Renders r110_01_rebuilt_heavy_world_glbs_gallery_1080p.png for visual Pass-2 inspection!


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cap_dir: String = OS.get_environment("RCR_R110_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r110_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	var stage := Node3D.new()
	root.add_child(stage)

	var env := WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.36, 0.64, 0.94)
	smat.sky_horizon_color = Color(0.86, 0.92, 0.96)
	smat.ground_bottom_color = Color(0.34, 0.50, 0.32)
	smat.ground_horizon_color = Color(0.68, 0.80, 0.66)
	sky.sky_material = smat
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.72
	e.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.environment = e
	stage.add_child(env)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-40.0, 32.0, 0.0)
	sun.light_energy = 1.45
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.shadow_enabled = true
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(46.0, 32.0)
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.42, 0.64, 0.36)
	fmat.roughness = 0.88
	pm.material = fmat
	floor_mi.mesh = pm
	stage.add_child(floor_mi)

	var items := [
		{"p": "res://assets/models/custom/ghibli_ancient_spirit_canopy_tree.glb", "pos": Vector3(-5.2, 0.0, -4.6), "rot": 15.0, "sc": 0.58},
		{"p": "res://assets/models/custom/ghibli_wishing_well_fountain.glb", "pos": Vector3(-1.4, 0.10, -1.6), "rot": -18.0, "sc": 1.12},
		{"p": "res://assets/models/custom/ghibli_fishing_pier_dock.glb", "pos": Vector3(4.2, 0.30, -2.4), "rot": -28.0, "sc": 0.92},
		{"p": "res://assets/models/props/chest.glb", "pos": Vector3(-1.35, 0.0, 2.35), "rot": 22.0, "sc": 1.25},
		{"p": "res://assets/models/props/chest_gold.glb", "pos": Vector3(1.45, 0.0, 2.35), "rot": -22.0, "sc": 1.25},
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
	cam.position = Vector3(0.2, 3.6, 8.8)
	cam.fov = 44.0
	stage.add_child(cam)
	cam.look_at(Vector3(0.0, 1.55, -0.8), Vector3.UP)
	cam.current = true

	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img: Image = root.get_texture().get_image()
	if img != null and not img.is_empty():
		var out_p := cap_dir.path_join("r110_01_rebuilt_heavy_world_glbs_gallery_1080p.png")
		img.save_png(out_p)
		print("[R110_AUDIT] Saved: ", out_p)

	stage.queue_free()
	quit(0)
