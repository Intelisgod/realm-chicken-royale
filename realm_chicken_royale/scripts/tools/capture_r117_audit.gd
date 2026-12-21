extends SceneTree

## Round 117 (Phase 7 Sprint 5 — Phase 7 Finale) Silent Forward+ Vulkan 1080p Visual Audit:
## 1) r117_01_rebuilt_village_architecture_pack_1080p.png — All 8 rebuilt Ghibli Village Architecture GLBs
## 2) r117_02_lan_discovery_beacon_rules_1080p.png — MainMenu TabLan Auto-Discover LAN Rooms w/ live Realm Rules badges (EN 0 Thai leaks)


func _initialize() -> void:
	call_deferred("_run")


func _save_shot(out_dir: String, filename: String) -> void:
	for _i in range(8):
		await process_frame
	var img: Image = root.get_texture().get_image()
	if img != null:
		var path := out_dir.path_join(filename)
		img.save_png(path)
		print("[R117_AUDIT] Saved: %s" % path)


func _run() -> void:
	var out_dir: String = OS.get_environment("RCR_R117_CAPTURE_DIR")
	if out_dir.is_empty():
		out_dir = OS.get_environment("TEMP")
	DirAccess.make_dir_recursive_absolute(out_dir)

	var gc: Node = root.get_node_or_null("GameConfig")
	var nm: Node = root.get_node_or_null("NetworkManager")
	var prev_lang: String = String(gc.get("ui_language")) if gc != null else "th"
	var prev_mod: String = String(gc.get("active_realm_modifier")) if gc != null else "classic"
	if gc != null:
		gc.call("set_ui_language", "en", false)

	# ------------------------------------------------------------------
	# Capture 1: 8 Rebuilt Iconic Studio Ghibli Village Architecture GLBs
	# ------------------------------------------------------------------
	var stage := Node3D.new()
	stage.name = "R117VillageGalleryStage"
	root.add_child(stage)

	var env_node := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.32, 0.60, 0.92)
	sky_mat.sky_horizon_color = Color(0.84, 0.92, 0.98)
	sky_mat.ground_bottom_color = Color(0.36, 0.56, 0.38)
	sky_mat.ground_horizon_color = Color(0.64, 0.78, 0.66)
	sky.sky_material = sky_mat
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.72
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env_node.environment = env
	stage.add_child(env_node)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.60
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.shadow_enabled = true
	sun.rotation_degrees = Vector3(-38.0, 34.0, 0.0)
	stage.add_child(sun)

	var floor_mi := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(64.0, 64.0)
	floor_mi.mesh = plane
	var floor_mat := StandardMaterial3D.new()
	floor_mat.albedo_color = Color(0.40, 0.60, 0.40)
	floor_mat.roughness = 0.92
	floor_mi.set_surface_override_material(0, floor_mat)
	stage.add_child(floor_mi)

	# Back row (tall landmarks spaced cleanly): Bell_Tower, Inn, Mill, Stable
	# Front row (staggered between gaps so ALL 8 buildings including Blacksmith hearth/anvil are 100% unobstructed!)
	var items := [
		{"path": "res://assets/models/village/Bell_Tower.glb", "pos": Vector3(-7.6, 0.0, -3.4), "rot_y": 0.24},
		{"path": "res://assets/models/village/Inn.glb", "pos": Vector3(-2.6, 0.0, -3.6), "rot_y": 0.14},
		{"path": "res://assets/models/village/Mill.glb", "pos": Vector3(2.4, 0.0, -3.4), "rot_y": -0.14},
		{"path": "res://assets/models/village/Stable.glb", "pos": Vector3(7.5, 0.0, -3.3), "rot_y": -0.22},
		{"path": "res://assets/models/village/House_1.glb", "pos": Vector3(-6.2, 0.0, 3.0), "rot_y": 0.22},
		{"path": "res://assets/models/village/House_2.glb", "pos": Vector3(-2.2, 0.0, 3.0), "rot_y": 0.08},
		{"path": "res://assets/models/village/House_3.glb", "pos": Vector3(1.4, 0.0, 3.0), "rot_y": -0.08},
		{"path": "res://assets/models/village/Blacksmith.glb", "pos": Vector3(5.6, 0.0, 3.0), "rot_y": -0.20},
	]
	for it in items:
		var ps: PackedScene = load(String(it["path"])) as PackedScene
		if ps != null:
			var inst: Node3D = ps.instantiate() as Node3D
			inst.position = it["pos"] as Vector3
			inst.rotation.y = float(it["rot_y"])
			stage.add_child(inst)

	var cam := Camera3D.new()
	cam.fov = 38.0
	stage.add_child(cam)
	cam.look_at_from_position(Vector3(0.0, 8.4, 19.6), Vector3(0.0, 1.75, -0.3), Vector3.UP)
	cam.current = true
	await _save_shot(out_dir, "r117_01_rebuilt_village_architecture_pack_1080p.png")
	stage.queue_free()
	await process_frame
	await process_frame

	# ------------------------------------------------------------------
	# Capture 2: MainMenu TabLan Auto-Discover LAN Rooms w/ Synced Rules Badges
	# ------------------------------------------------------------------
	var mm_ps: PackedScene = load("res://scenes/main_menu.tscn") as PackedScene
	if mm_ps != null:
		var mm := mm_ps.instantiate()
		root.add_child(mm)
		for _f in range(10):
			await process_frame
		if mm.has_method("select_lobby_tab"):
			mm.call("select_lobby_tab", "lan", false)
		if nm != null:
			nm.call("ingest_lan_beacon_packet", JSON.stringify({"magic": "RCR_LAN_V2", "ip": "192.168.1.21", "host_name": "KikiBakery", "mode": "duo_coop", "players": 1, "port": 7777, "realm_mod": "turbo_forge"}), "192.168.1.21")
			nm.call("ingest_lan_beacon_packet", JSON.stringify({"magic": "RCR_LAN_V2", "ip": "192.168.1.34", "host_name": "HowlCastle", "mode": "duel_1v1", "players": 1, "port": 7777, "realm_mod": "blizzard_hardcore"}), "192.168.1.34")
			nm.call("ingest_lan_beacon_packet", JSON.stringify({"magic": "RCR_LAN_V2", "ip": "192.168.1.48", "host_name": "TotoroMeadow", "mode": "duo_coop", "players": 2, "port": 7777, "realm_mod": "classic"}), "192.168.1.48")
			nm.emit_signal("lan_hosts_updated", nm.call("get_discovered_lan_hosts"))
		if mm.has_method("_refresh_discovered_lan_hosts"):
			mm.call("_refresh_discovered_lan_hosts")
		await _save_shot(out_dir, "r117_02_lan_discovery_beacon_rules_1080p.png")
		if nm != null:
			var dh: Variant = nm.get("_discovered_hosts")
			if dh is Dictionary:
				(dh as Dictionary).clear()
		mm.queue_free()
		await process_frame

	if gc != null:
		gc.call("set_realm_modifier", prev_mod, false)
		gc.call("set_ui_language", prev_lang, false)
	quit(0)
