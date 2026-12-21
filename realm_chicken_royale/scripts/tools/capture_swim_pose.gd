extends SceneTree
## Puts the local player in a river and renders the swim pose: crawl (moving) and treading (still), side + rear.
## Output: %TEMP%/rcr_captures/swim/<tag>_<pose>_<view>.png   Env: RCR_SW_TAG

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(200.0).timeout.connect(func(): printerr("SW watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_swim_tmp.cfg")
	cfg.match_mode = "solo"
	cfg.match_pace = "explore"
	cfg.time_of_day = "morning"
	cfg.sky_drop_entry_enabled = false
	net.start_solo(0)
	cfg.world_seed = 20261221
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(20):
		await process_frame
	var lp = gw.local_player
	var wb = gw.world_builder
	if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
		gw.hud.toggle_photo_mode_hud()
	lp.set_physics_process(false)
	var br: Node3D = wb.get_node("FantasyWoodenBridges").get_child(0)
	# 7 m upstream of the bridge, mid-river (bridge local X runs along the river)
	var spot: Vector3 = br.global_transform * Vector3(7.0, 0.0, 0.0)
	spot.y = cfg.WATER_LEVEL - 0.52
	var flow_dir: Vector3 = br.global_transform.basis.x.normalized()
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/swim")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var tag := OS.get_environment("RCR_SW_TAG")
	var cam := Camera3D.new()
	cam.fov = 45.0
	root.add_child(cam)
	var yaw := atan2(flow_dir.x, flow_dir.z)
	for pose in ["crawl", "tread"]:
		var moving: bool = pose == "crawl"
		lp.global_position = spot
		lp.velocity = flow_dir * (4.0 if moving else 0.0)
		lp._visual_yaw = yaw
		lp._visual_pivot.rotation.y = yaw
		for f in range(90):
			lp._update_animations(moving, true, 4.0 if moving else 0.0, 0.016)
			await process_frame
		var fwd: Vector3 = lp._visual_pivot.global_transform.basis.z.normalized()
		var right: Vector3 = fwd.cross(Vector3.UP).normalized()
		for view in ["side", "rear"]:
			var eye: Vector3 = spot + (right * 4.2 + Vector3(0, 1.3, 0) if view == "side" else -fwd * 4.5 + Vector3(0, 2.0, 0))
			if view == "side":
				eye += fwd * 0.6
			cam.look_at_from_position(eye, spot + Vector3(0, 0.55, 0) + fwd * 0.3, Vector3.UP)
			cam.current = true
			for f2 in range(6):
				lp._update_animations(moving, true, 4.0 if moving else 0.0, 0.016)
				await process_frame
			var img: Image = root.get_texture().get_image()
			if img != null:
				img.save_png(out_dir.path_join("%s_%s_%s.png" % [tag, pose, view]))
		print("SW %s swim_w=%.2f move_w=%.2f rot_x=%.2f pos=%s clip=%s" % [pose, lp._swim_w, lp._swim_move_w, lp._human_node.rotation.x, str(lp._human_node.position), lp._human_anim.current_animation])
	print("SW_DONE")
	quit(0)
