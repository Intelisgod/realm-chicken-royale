extends SceneTree

const OUT_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"


func _initialize() -> void:
	call_deferred("_run")


func _make_studio_stage() -> Node3D:
	var stage := Node3D.new()
	stage.name = "R130StudioStage"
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


func _add_plinth(stage: Node3D, pos: Vector3, r: float = 0.72, h: float = 0.42) -> void:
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


func _compute_aabb(node: Node3D) -> AABB:
	var has_box := false
	var box := AABB()
	var stack: Array[Node] = [node]
	while not stack.is_empty():
		var cur: Node = stack.pop_back()
		if cur is MeshInstance3D:
			var mi := cur as MeshInstance3D
			if mi.mesh != null:
				var mb: AABB = mi.get_aabb()
				var xf: Transform3D = node.global_transform.affine_inverse() * mi.global_transform
				for ci in range(8):
					var pt: Vector3 = xf * mb.get_endpoint(ci)
					if not has_box:
						box = AABB(pt, Vector3.ZERO)
						has_box = true
					else:
						box = box.expand(pt)
		for ch in cur.get_children():
			stack.append(ch)
	return box if has_box else AABB(Vector3(-0.2, 0.0, -0.2), Vector3(0.4, 0.4, 0.4))


func _place_glb_on_plinth(stage: Node3D, path: String, plinth_xz: Vector2, plinth_h: float, rot_deg: Vector3, target_span: float) -> Node3D:
	var ps := load(path) as PackedScene
	if ps == null:
		push_error("Failed to load " + path)
		return null
	var holder := Node3D.new()
	holder.position = Vector3(plinth_xz.x, plinth_h + 0.04, plinth_xz.y)
	holder.rotation_degrees = rot_deg
	stage.add_child(holder)
	var inst := ps.instantiate() as Node3D
	holder.add_child(inst)
	var box := _compute_aabb(inst)
	var max_dim := maxf(0.05, maxf(box.size.x, maxf(box.size.y, box.size.z)))
	var sc := target_span / max_dim
	inst.scale = Vector3.ONE * sc
	var center_xz := box.position + box.size * 0.5
	inst.position = Vector3(-center_xz.x * sc, -box.position.y * sc, -center_xz.z * sc)
	return holder


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)

	# Shot 1: All 10 Optimized Base Mount Barding & Chicken Comedy Props (AABB-Centered on Stone Plinths, 0 Embedded Textures!)
	var st1 := _make_studio_stage()
	var back_row := [
		["res://assets/models/custom/mount_saddle.glb",         -5.0, Vector3(0.0,  28.0, 0.0), 1.45],
		["res://assets/models/custom/mount_peytral.glb",        -2.5, Vector3(0.0,  22.0, 0.0), 1.45],
		["res://assets/models/custom/mount_wings_pegasus.glb",   0.0, Vector3(0.0,   0.0, 0.0), 1.75],
		["res://assets/models/custom/mount_crupper_banner.glb",  2.5, Vector3(0.0, -24.0, 0.0), 1.55],
		["res://assets/models/custom/mount_unicorn_horn.glb",    5.0, Vector3(0.0, -25.0, 0.0), 1.35],
	]
	for b in back_row:
		var bx: float = float(b[1])
		_add_plinth(st1, Vector3(bx, 0.0, -1.6), 0.78, 0.48)
		_place_glb_on_plinth(st1, String(b[0]), Vector2(bx, -1.6), 0.48, b[2] as Vector3, float(b[3]))

	var front_row := [
		["res://assets/models/custom/mount_chamfron.glb",                -4.5, Vector3(0.0,  22.0, 0.0), 1.15],
		["res://assets/models/custom/chicken_prop_single_bandaid.glb",   -2.25, Vector3(24.0, 14.0, 0.0), 1.10],
		["res://assets/models/custom/chicken_prop_cross_bandaid.glb",     0.0, Vector3(24.0,  0.0, 0.0), 1.10],
		["res://assets/models/custom/chicken_prop_gauze_patch.glb",       2.25, Vector3(24.0,-14.0, 0.0), 1.10],
		["res://assets/models/custom/chicken_prop_cartoon_bump.glb",      4.5, Vector3(0.0,  -20.0, 0.0), 1.05],
	]
	for f in front_row:
		var fx: float = float(f[1])
		_add_plinth(st1, Vector3(fx, 0.0, 1.8), 0.68, 0.42)
		_place_glb_on_plinth(st1, String(f[0]), Vector2(fx, 1.8), 0.42, f[2] as Vector3, float(f[3]))

	var cam1 := Camera3D.new()
	cam1.fov = 42.0
	st1.add_child(cam1)
	cam1.look_at_from_position(Vector3(0.0, 3.6, 11.4), Vector3(0.0, 1.15, 0.0), Vector3.UP)
	cam1.current = true
	await _save_vp(OUT_DIR + "/r130_01_10_mount_barding_and_chicken_props_pack_1080p.png")
	st1.queue_free()
	await process_frame

	# Shot 2: Live Mounted Horse with Optimized Barding + High-Ground Critical & Shield Break Feedback HUD
	var gc := root.get_node_or_null("GameConfig")
	var prev_lang := "en"
	if gc != null:
		prev_lang = String(gc.get("ui_language"))
		gc.set("ui_language", "en")
		gc.set("match_mode", "solo")
		gc.set("match_pace", "explore")
		gc.set("bot_count", 0)
		gc.set("selected_mount_skin", "celestial_pegasus")

	var gw_ps := load("res://scenes/game_world.tscn") as PackedScene
	var gw := gw_ps.instantiate()
	root.add_child(gw)
	for _f in range(18):
		await process_frame

	var lp = gw.get("local_player")
	var hud = gw.get("hud")
	var tm = load("res://scripts/world/terrain_math.gd")
	if is_instance_valid(lp):
		var px: float = -42.0
		var pz: float = -30.0
		var py: float = float(tm.call("get_height", px, pz)) + 0.25
		(lp as Node3D).global_position = Vector3(px, py, pz)
		lp.set("yaw", 2.25)
		lp.set("pitch", 0.05)
		lp.call("try_toggle_mount", true)
		gw.call("_notify_local_hit", false, true, true)
		gw.call("_play_shield_break_local", Vector3(px + 6.0, py + 1.2, pz - 6.0), int(lp.get("entity_id")))
	if hud != null:
		hud.call("refresh_world_status")
	for _f2 in range(10):
		await process_frame
	await _save_vp(OUT_DIR + "/r130_02_live_mounted_barding_and_audio_combat_hud_1080p.png")

	if gc != null:
		gc.set("ui_language", prev_lang)
	gw.queue_free()
	await process_frame
	quit(0)
