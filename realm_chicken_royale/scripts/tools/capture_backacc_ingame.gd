extends SceneTree
## In-game back-accessory check: spawns the local player in a solo world with a given loadout, then captures
## close shots (behind / side) standing, running and mounted. Output: %TEMP%/rcr_captures/backacc_ingame/*.png
## Env: RCR_BA_GENDER, RCR_BA_OUTFIT, RCR_BA_ACC, RCR_BA_HAIR, RCR_BA_MOUNT, RCR_BA_TAG

var _cfg: Node = null
var _net: Node = null


func _initialize() -> void:
	call_deferred("_run")


func _env(k: String, d: String) -> String:
	var v := OS.get_environment(k)
	return d if v.is_empty() else v


func _run() -> void:
	await process_frame
	create_timer(240.0).timeout.connect(func(): printerr("BA_INGAME watchdog"); quit(2))
	_cfg = root.get_node("GameConfig")
	_net = root.get_node("NetworkManager")
	_cfg.set_settings_path("user://settings_backacc_tmp.cfg")
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/backacc_ingame")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var tag := _env("RCR_BA_TAG", "ba")
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.time_of_day = "morning"
	_cfg.sky_drop_entry_enabled = false
	_cfg.selected_gender = _env("RCR_BA_GENDER", "male")
	_cfg.selected_class = "assassin"
	_cfg.selected_outfit = _env("RCR_BA_OUTFIT", "royal_hero")
	_cfg.selected_back_acc = _env("RCR_BA_ACC", "soot_lantern_pack")
	_cfg.selected_hero_hair = _env("RCR_BA_HAIR", "outfit_default")
	_cfg.selected_mount_skin = _env("RCR_BA_MOUNT", "golden_cloud_pegasus")
	_net.start_solo(0)
	_cfg.world_seed = 20261221
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(20):
		await process_frame
	var lp = gw.local_player
	if lp == null:
		printerr("BA_INGAME no player")
		quit(1)
		return
	if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
		gw.hud.toggle_photo_mode_hud()
	var cam := Camera3D.new()
	cam.fov = 32.0
	root.add_child(cam)
	cam.current = true

	var shots := [["stand", false, 0.0], ["run", false, 7.0], ["mount", true, 0.0], ["mount_run", true, 12.0]]
	for sh in shots:
		if bool(sh[1]) and lp.life_state != lp.LifeState.MOUNTED:
			lp.remount_combat_cd = 0.0
			lp.mount_channel_left = 0.0
			lp.try_toggle_mount(true)
			lp._physics_process(0.80)
			for _f in range(10):
				await process_frame
		var spd := float(sh[2])
		for _f in range(40):
			if spd > 0.0:
				var fwd: Vector3 = -(lp._visual_pivot.global_transform.basis.z) if lp._visual_pivot != null else Vector3.FORWARD
				lp.velocity = Vector3(fwd.x, 0.0, fwd.z).normalized() * spd
			await process_frame
		var pivot: Node3D = lp._visual_pivot if lp._visual_pivot != null else lp
		var b := pivot.global_transform.basis
		var fw := -b.z
		fw.y = 0.0
		fw = fw.normalized()
		var rt := b.x
		var base_y := 1.65 if bool(sh[1]) else 0.95
		var tgt: Vector3 = lp.global_position + Vector3(0.0, base_y, 0.0)
		var views := {"back": -fw * 2.6 + Vector3(0.0, 0.5, 0.0), "side": rt * 2.6 + Vector3(0.0, 0.2, 0.0), "back_side": (-fw + rt * 0.8).normalized() * 2.6 + Vector3(0.0, 0.4, 0.0)}
		for vn in views:
			cam.look_at_from_position(tgt + views[vn], tgt, Vector3.UP)
			await process_frame
			await process_frame
			await RenderingServer.frame_post_draw
			var img := root.get_texture().get_image()
			var p := out_dir.path_join("%s_%s_%s.png" % [tag, sh[0], vn])
			img.save_png(p)
			print("[BA_INGAME] ", p, " state=", lp.life_state)
	print("BA_INGAME_DONE")
	quit(0)
