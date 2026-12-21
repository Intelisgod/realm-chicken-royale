extends SceneTree
## Screenshot of the main menu with the in-game update box, faking "a newer release is available".
## Output: %TEMP%/rcr_captures/update_button_<lang>.png  (Env RCR_UB_LANG=th|en)

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(90.0).timeout.connect(func(): printerr("UB watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	cfg.set_settings_path("user://settings_ub_tmp.cfg")
	cfg.ui_language = OS.get_environment("RCR_UB_LANG") if OS.has_environment("RCR_UB_LANG") else "th"
	var menu: Node = (load(ProjectSettings.get_setting("application/run/main_scene")) as PackedScene).instantiate()
	root.add_child(menu)
	for _f in range(40):
		await process_frame
	var SU: GDScript = load("res://scripts/ui/self_updater.gd")
	var su = null
	for c in menu.get_children():
		if c.get_script() == SU:
			su = c
	if su == null:
		su = SU.new()
		menu.add_child(su)
		await process_frame
	su.apply_release_info({"tag_name": "v2026.12.21d", "body": "", "assets": [
		{"name": "RealmChickenRoyale.pck", "size": 206559424, "browser_download_url": "https://example.invalid/x.pck"}]})
	for _f in range(20):
		await process_frame
	var out := OS.get_temp_dir().path_join("rcr_captures")
	DirAccess.make_dir_recursive_absolute(out)
	var p := out.path_join("update_button_%s.png" % cfg.ui_language)
	root.get_texture().get_image().save_png(p)
	# second shot: mid-download look
	su.state = su.State.DOWNLOADING
	su._button.disabled = true
	su._button.text = cfg.tr_keyed("Downloading…", "กำลังโหลด…")
	su._bar.visible = true
	su._bar.value = 42.0
	su._label.text = cfg.tr_keyed("Downloading update… %d / %d MB", "กำลังโหลดอัปเดต… %d / %d MB") % [83, 197]
	su.set_process(false)
	for _f in range(10):
		await process_frame
	root.get_texture().get_image().save_png(out.path_join("update_button_%s_downloading.png" % cfg.ui_language))
	print("UB_DONE " + p)
	quit(0)
