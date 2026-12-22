extends SceneTree
## Captures the pickup prompt with the weapon comparison line, over the real HUD.
## Output: %TEMP%/rcr_captures/weapon_compare/<n>.png

const CASES := [["hunter", 3], ["mage", 0], ["warrior", 1], ["hunter", 1]]


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(100.0).timeout.connect(func(): printerr("WC watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	cfg.set_settings_path("user://settings_wcmp_tmp.cfg")
	cfg.match_mode = "solo"
	cfg.match_pace = "explore"
	cfg.time_of_day = "morning"
	cfg.sky_drop_entry_enabled = false
	cfg.selected_class = "hunter"
	root.get_node("NetworkManager").start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(60):
		await process_frame
	var lp = gw.local_player
	lp.weapon_rarity = 1
	cfg.set_auto_pickup_enabled(false, false)
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/weapon_compare")
	DirAccess.make_dir_recursive_absolute(out_dir)
	for i in CASES.size():
		var p = gw._spawn_pickup_authority(lp.global_position + Vector3(0.9, 0.0, 0.0), "weapon", CASES[i][0], CASES[i][1], 0)
		for _f in range(30):
			await process_frame
		print("WC %d prompt='%s' cmp='%s' visible=%s" % [i, gw.hud._prompt_lbl.text, gw.hud._prompt_cmp_lbl.text, str(gw.hud._prompt_cmp_lbl.is_visible_in_tree())])
		var img: Image = root.get_texture().get_image()
		if img != null:
			img.save_png(out_dir.path_join("%d.png" % i))
		gw._remove_pickup_local(p.pickup_id)
		await process_frame
	quit(0)
