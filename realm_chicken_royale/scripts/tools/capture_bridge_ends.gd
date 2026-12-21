extends SceneTree
## Renders both ends of every wooden river bridge from a low side angle and reports how high the deck end floats
## above the terrain. Output: %TEMP%/rcr_captures/bridge_ends/<tag>_<bridge>_<end>.png   Env: RCR_BE_TAG

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(200.0).timeout.connect(func(): printerr("BE watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_bridge_tmp.cfg")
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
	lp.visible = false
	var TM: GDScript = load("res://scripts/world/terrain_math.gd")
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/bridge_ends")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var tag := OS.get_environment("RCR_BE_TAG")
	var root_br: Node = wb.get_node_or_null("FantasyWoodenBridges")
	var cam := Camera3D.new()
	cam.fov = 55.0
	root.add_child(cam)
	for h in root_br.get_children():
		var hn := h as Node3D
		var half: float = float(hn.get_meta("bridge_span_len")) * 0.5
		for e in [-1, 1]:
			var end_w: Vector3 = hn.global_transform * Vector3(0.0, 0.0, e * half)
			var ground: float = TM.get_height(end_w.x, end_w.z)
			print("BE %s end%+d deck_y=%.2f ground=%.2f gap=%.2f" % [hn.name, e, end_w.y, ground, end_w.y - ground])
			var space: PhysicsDirectSpaceState3D = lp.get_world_3d().direct_space_state
			var line := ""
			for dd in [-2.0, -1.0, 0.0, 1.0, 2.0, 3.0, 4.0]:
				var pw: Vector3 = hn.global_transform * Vector3(0.0, 0.0, e * (half + dd))
				var q := PhysicsRayQueryParameters3D.create(pw + Vector3(0, 6, 0), pw + Vector3(0, -8, 0))
				q.exclude = []
				var hits := ""
				var from := pw + Vector3(0, 6, 0)
				for _k in 3:
					q.from = from
					var hit := space.intersect_ray(q)
					if hit.is_empty():
						break
					var col: Node = hit["collider"]
					hits += "%s@%.2f " % [col.name.substr(0, 14), (hit["position"] as Vector3).y]
					q.exclude = q.exclude + [hit["rid"]]
				line += "\n   d%+.0f tm=%.2f hits=%s" % [dd, TM.get_height(pw.x, pw.z), hits]
			print("BE   probe" + line)
			var side: Vector3 = hn.global_transform.basis.x.normalized()
			var along: Vector3 = hn.global_transform.basis.z.normalized() * float(e)
			var eye: Vector3 = end_w + side * 6.5 + along * 4.0
			eye.y = maxf(TM.get_height(eye.x, eye.z), end_w.y - 1.0) + 1.6
			cam.look_at_from_position(eye, end_w + along * 0.8 + Vector3(0, -0.2, 0), Vector3.UP)
			cam.current = true
			for _f in range(12):
				await process_frame
			var img: Image = root.get_texture().get_image()
			if img != null: img.save_png(out_dir.path_join("%s_%s_%s.png" % [tag, hn.name, "L" if e < 0 else "R"]))
	print("BE_DONE")
	quit(0)
