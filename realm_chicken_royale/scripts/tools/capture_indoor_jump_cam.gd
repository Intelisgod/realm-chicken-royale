extends SceneTree
## Indoor jump camera check: puts the local player on the ground floor of 2-storey houses, lifts them to jump-apex
## height and reports whether the gameplay camera stays under the 1F ceiling. Saves the camera view.
## Output: %TEMP%/rcr_captures/indoor_jump/<tag>_<n>_{ground,apex}.png   Env: RCR_IJ_TAG

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(200.0).timeout.connect(func(): printerr("IJ watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_indoor_tmp.cfg")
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
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/indoor_jump")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var tag := OS.get_environment("RCR_IJ_TAG")
	var spots: Array = []
	for s in wb._interior_chest_spots:
		if int(s.get("floor", 1)) == 1:
			spots.append(s)
	var space: PhysicsDirectSpaceState3D = lp.get_world_3d().direct_space_state
	var n := 0
	var bad := 0
	for s in spots:
		if n >= 2:
			break
		var p: Vector3 = s["pos"]
		# a spot with a ceiling 2.0-4.5 m above the floor = ground floor under an upper storey
		var up := PhysicsRayQueryParameters3D.create(p + Vector3(0, 0.5, 0), p + Vector3(0, 6.0, 0), 1)
		var hit := space.intersect_ray(up)
		if hit.is_empty():
			continue
		var ceil_y: float = (hit["position"] as Vector3).y
		if ceil_y - p.y < 2.0 or ceil_y - p.y > 4.5:
			continue
		var stand := p + Vector3(0.9, 0.05, 0.9)
		lp.global_position = stand
		lp._cam_yaw = deg_to_rad(float(n * 90 + 30))
		lp._cam_pitch = -0.15
		for _f in range(25):
			await process_frame
		var cam: Camera3D = lp._camera
		var img := root.get_texture().get_image()
		img.save_png(out_dir.path_join("%s_%d_ground.png" % [tag, n]))
		for pitch in [-0.15, -0.70, -1.10]:
			lp._cam_pitch = pitch
			lp.global_position = stand + Vector3(0, 1.25, 0)   # jump apex
			for _f in range(25):
				await process_frame
			var cam_y: float = cam.global_position.y
			var pivot_y: float = lp._cam_pivot.global_position.y
			img = root.get_texture().get_image()
			img.save_png(out_dir.path_join("%s_%d_apex_p%d.png" % [tag, n, int(absf(pitch) * 100)]))
			var ok := cam_y < ceil_y - 0.05 and pivot_y < ceil_y
			if not ok:
				bad += 1
			print("[IJ] spot%d ceiling h=%.2f pitch=%.2f apex: pivot_y=%.2f cam_y=%.2f ceiling=%.2f -> %s" % [n, ceil_y - p.y, pitch, pivot_y, cam_y, ceil_y, "OK" if ok else "ABOVE CEILING"])
			lp.global_position = stand
			for _f in range(10):
				await process_frame
		n += 1
	print("IJ_DONE spots=%d above_ceiling=%d" % [n, bad])
	quit(0)
