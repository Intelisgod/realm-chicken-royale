extends SceneTree
## Weapon swap test: a warrior picks up each other weapon type with E (interact path), the old weapon drops,
## shots use the new weapon's projectile, and a capture of each held weapon is saved.
## Output: %TEMP%/rcr_captures/weapon_swap/<n>_<weapon>.png ; prints WS lines.

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(240.0).timeout.connect(func(): printerr("WS watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	cfg.set_settings_path("user://settings_wswap_tmp.cfg")
	cfg.match_mode = "solo"
	cfg.match_pace = "explore"
	cfg.time_of_day = "morning"
	cfg.sky_drop_entry_enabled = false
	cfg.selected_class = "warrior"
	root.get_node("NetworkManager").start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(20):
		await process_frame
	var lp = gw.local_player
	if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
		gw.hud.toggle_photo_mode_hud()
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/weapon_swap")
	DirAccess.make_dir_recursive_absolute(out_dir)
	print("WS start class=%s weapon=%s rar=%d" % [lp.class_id, lp.get_weapon_class(), lp.weapon_rarity])
	var ok := true
	var i := 0
	for wc in ["hunter", "mage", "assassin", "warrior"]:
		var before_wc: String = lp.get_weapon_class()
		var before_rar: int = lp.weapon_rarity
		var p = gw._spawn_pickup_authority(lp.global_position + Vector3(1.2, 0.0, 0.0), "weapon", wc, 1 + (i % 3), 0)
		await physics_frame
		var prompt: String = p.get_prompt_text(lp)
		gw.request_interact(lp.entity_id, p)
		await process_frame
		var dropped := 0
		for q in gw.pickups.values():
			if is_instance_valid(q) and not q.picked_up and q.kind == "weapon" and q.class_id == before_wc and q.rarity == before_rar:
				dropped += 1
		var wa: Node = lp._human_node.find_child("WeaponAttachment", true, false)
		var wpath: String = String(wa.get_meta("weapon_path", "")) if wa != null else ""
		var exp_path: String = String(cfg.CLASSES[wc]["mythic_weapon_model" if lp.weapon_rarity >= 3 else "weapon_model"])
		lp.fire_cd = 0.0
		var before_proj: int = gw.get_tree().get_nodes_in_group("projectiles").size()
		lp.try_primary_fire(lp.global_position + Vector3(0, 1.4, 30))
		await physics_frame
		var ptype := ""
		for pr in gw.get_tree().get_nodes_in_group("projectiles"):
			ptype = String(pr.get("proj_type"))
		var want_ptype: String = String(cfg.CLASSES[wc]["proj_type"])
		var row_ok: bool = lp.get_weapon_class() == wc and (dropped >= 1 or before_wc == wc) and wpath == exp_path and lp.get_weapon_def()["weapon_name"] == cfg.CLASSES[wc]["weapon_name"]
		ok = ok and row_ok
		print("WS %s: prompt='%s' held=%s rar=%d dropped_old=%d model=%s proj=%s(want %s, melee=%s) ok=%s" % [wc, prompt, lp.get_weapon_class(), lp.weapon_rarity, dropped, wpath.get_file(), ptype, want_ptype, str(lp.last_primary_was_melee_cleave), str(row_ok)])
		for _f in range(40):
			await process_frame
		var fcam := Camera3D.new()
		fcam.fov = 40.0
		gw.add_child(fcam)
		var yaw: float = lp._visual_pivot.global_rotation.y if lp._visual_pivot != null else 0.0
		var fwd := Vector3(sin(yaw), 0.0, cos(yaw))
		var head: Vector3 = lp.global_position + Vector3(0, 1.0, 0)
		fcam.global_position = head + fwd * 3.2 + Vector3(0.9, 0.5, 0)
		fcam.look_at(head, Vector3.UP)
		fcam.make_current()
		for _f in range(4):
			await process_frame
		var img: Image = root.get_texture().get_image()
		fcam.queue_free()
		if img != null:
			img.save_png(out_dir.path_join("%d_%s.png" % [i, wc]))
		i += 1
	# client sync path
	lp._rpc_sync_inventory(2, 1, 0, 0, 0, lp.hp, lp.armor, 0, 0.0, "", -1, -1, -1, -1.0, "mage")
	ok = ok and lp.get_weapon_class() == "mage"
	print("WS sync -> %s" % lp.get_weapon_class())
	print("WS_RESULT ok=%s" % str(ok))
	quit(0)
