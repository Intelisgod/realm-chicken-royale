extends SceneTree
## Live capture of the real Minimal HUD mode (GameConfig.hud_minimal), no mockup tricks.
##   1) right after spawn (flash-on-start: belt/weapon/stats visible for 4s)
##   2) after the flash settles, with a pending Perk -> chip instead of the full draft panel
##   3) same moment, Perk chip expanded (Alt+click)
## Output: %TEMP%/rcr_captures/hud_minimal_live/*.png

var _cfg: Node = null
var _net: Node = null


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var out_dir: String = OS.get_temp_dir().path_join("rcr_captures/hud_minimal_live")
	DirAccess.make_dir_recursive_absolute(out_dir)
	_cfg = root.get_node("GameConfig")
	_net = root.get_node("NetworkManager")
	_cfg.set_settings_path("user://settings_hud_live_tmp.cfg")
	var tm: GDScript = load("res://scripts/world/terrain_math.gd") as GDScript
	_cfg.career_matches = 3
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.bot_count = 0
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.set_ui_language("th", false)
	_cfg.set_active_input_device("kbm")
	_cfg.hud_minimal = true
	_net.start_solo(0)

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(12):
		await process_frame
	var lp: Node3D = gw.get("local_player") as Node3D
	var hud: Control = gw.get("hud") as Control
	if is_instance_valid(lp):
		lp.set_physics_process(false)
		var gy: float = float(tm.get_height(5.2, 18.8))
		lp.global_position = Vector3(5.2, gy + 0.05, 18.8)
		var yaw: float = deg_to_rad(-18.0)
		lp.set("_cam_yaw", yaw)
		lp.set("_cam_pitch", -0.10)
		var piv: Node3D = lp.get("_cam_pivot") as Node3D
		if piv != null:
			piv.rotation = Vector3(-0.10, yaw, 0.0)
	for _f2 in range(6):
		await process_frame
	_save(out_dir.path_join("1_spawn_flash.png"))

	await create_timer(4.6).timeout
	if is_instance_valid(lp) and lp.has_method("grant_perk_point"):
		lp.call("grant_perk_point", "Cozy Tour")
	await create_timer(3.2).timeout  # let the perk popup text fade
	_save(out_dir.path_join("2_minimal_resting_perk_chip.png"))

	var mc: Node = hud.get("_minimal_ctrl")
	if mc != null and mc.get("perk_chip") != null:
		(mc.get("perk_chip") as Button).pressed.emit()
	for _f3 in range(4):
		await process_frame
	_save(out_dir.path_join("3_perk_chip_expanded.png"))

	gw.queue_free()
	_net.leave_game()
	var abs_cfg: String = ProjectSettings.globalize_path("user://settings_hud_live_tmp.cfg")
	if FileAccess.file_exists(abs_cfg):
		DirAccess.remove_absolute(abs_cfg)
	_cfg.set_settings_path("")
	print("HUD_LIVE_DONE ", out_dir)
	quit(0)


func _save(path: String) -> void:
	var img: Image = root.get_texture().get_image()
	img.save_png(path)
	print("[HUD_LIVE] Saved ", path)
