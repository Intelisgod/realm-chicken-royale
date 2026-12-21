extends SceneTree
## Local player on a 3-kill streak (Champion halo) seen through the real third-person gameplay camera, plus a
## close side view of the halo. Output: %TEMP%/rcr_captures/champion_halo_<tag>_{cam,side}.png   Env: RCR_CH_TAG

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(200.0).timeout.connect(func(): printerr("CH watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_champ_tmp.cfg")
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
	if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
		gw.hud.toggle_photo_mode_hud()
	var poi: Vector3 = cfg.POI_LOCATIONS[0]["pos"]
	lp.global_position = Vector3(poi.x + 6.0, 0.0, poi.z + 6.0)
	lp.global_position.y = load("res://scripts/world/terrain_math.gd").get_height(lp.global_position.x, lp.global_position.z) + 0.1
	for _i in range(3):
		lp.on_kill_streak_increment_authority()
	lp._refresh_champion_streak_aura()
	for _f in range(60):
		await process_frame
	var out := OS.get_temp_dir().path_join("rcr_captures")
	DirAccess.make_dir_recursive_absolute(out)
	var tag := OS.get_environment("RCR_CH_TAG")
	var img: Image = root.get_texture().get_image()
	if img != null:
		img.save_png(out.path_join("champion_halo_%s_cam.png" % tag))
	lp.set_physics_process(false)
	var cam := Camera3D.new()
	cam.fov = 40.0
	root.add_child(cam)
	var p: Vector3 = lp.global_position
	cam.look_at_from_position(p + Vector3(3.2, 1.9, 1.2), p + Vector3(0, 1.5, 0), Vector3.UP)
	cam.current = true
	for _f in range(8):
		await process_frame
	img = root.get_texture().get_image()
	if img != null:
		img.save_png(out.path_join("champion_halo_%s_side.png" % tag))
	var au: Node3D = lp.find_child("ChampionStreakAura", true, false)
	var sk: Skeleton3D = lp._human_skeleton
	var hb: int = sk.find_bone("head") if sk != null else -1
	var head_y: float = (sk.global_transform * sk.get_bone_global_pose(hb)).origin.y if hb >= 0 else -1.0
	var top_y := -99.0
	var stk: Array = [lp._human_node]
	while not stk.is_empty():
		var n: Node = stk.pop_back()
		if n is MeshInstance3D and (n as MeshInstance3D).visible and (n as MeshInstance3D).mesh != null:
			top_y = maxf(top_y, ((n as MeshInstance3D).global_transform * (n as MeshInstance3D).get_aabb()).end.y)
		stk.append_array(n.get_children())
	print("CH heights feet=%.2f head_bone=%.2f model_top=%.2f halo=%.2f" % [lp.global_position.y, head_y, top_y, au.global_position.y])
	print("CH_DONE streak=%d aura=%s" % [lp.kill_streak, str(lp.find_child("ChampionStreakAura", true, false) != null)])
	quit(0)
