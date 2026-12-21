extends SceneTree

## Round 109 (Phase 6 Sprint 2): 1080p Silent Forward+ Vulkan LAN UI Visual Proof
## Captures:
##   1) r109_01_lan_client_rematch_result_1080p.png — Match Result Overlay with LAN Client Rematch button + Host Rematch Request banner (EN)
##   2) r109_02_lan_preserved_lobby_room_1080p.png  — Main Menu auto-routed to TabLan with preserved 2P LAN Room & Notice (EN)


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	var tmp_cfg := "user://settings_r109_cap_tmp.cfg"
	cfg.call("set_settings_path", tmp_cfg)
	cfg.set("ui_language", "en")
	cfg.set("world_seed", 2026109)
	cfg.set("player_name", "HostHero")
	cfg.set("selected_class", "warrior")
	cfg.set("match_mode", "duo_coop")
	cfg.set("match_pace", "explore")
	cfg.set("bot_count", 0)
	cfg.set("match_intro_enabled", false)
	if "sky_drop_entry_enabled" in cfg:
		cfg.set("sky_drop_entry_enabled", false)

	var cap_dir: String = OS.get_environment("RCR_R109_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r109_audit")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	# Shot 1: Match Result Screen with LAN Client Rematch Flow & Request Banner
	var gw_ps: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	var gw: Node = gw_ps.instantiate()
	root.add_child(gw)
	for _i in range(25):
		await process_frame
	var hud: Node = gw.get("hud")
	if is_instance_valid(hud):
		var prog := {
			"xp_gained": 240, "level_before": 12, "level_after": 12, "level_progress": 0.65,
			"class_xp_gained": 180, "class_level_before": 4, "class_level_after": 4,
			"combat_recap": {"elemental_reactions": 3, "perfect_dodges": 2, "armor_breaks": 2, "headshots": 4, "longest_hit_m": 46.5},
			"match_timeline": [
				{"time_str": "01:12", "icon": "🩸", "en": "First Blood!", "th": "First Blood!", "priority": 3, "color": Color(1.0, 0.42, 0.36)},
				{"time_str": "03:40", "icon": "🐉", "en": "World Boss Slain!", "th": "World Boss Slain!", "priority": 4, "color": Color(1.0, 0.86, 0.24)},
				{"time_str": "05:08", "icon": "🏆", "en": "Victory Royale!", "th": "Victory Royale!", "priority": 5, "color": Color(1.0, 0.90, 0.34)}
			]
		}
		hud.call("show_match_result", true, "HostHero & KikiPartner", 7, 3420, 308.0, 3, 4, [], [["🤝 Duo Harmony", Color(1.0, 0.62, 0.80)]], prog)
		var res_c: Variant = hud.call("_res_c")
		if res_c != null:
			res_c.call("refresh_lan_result_buttons", true, false)
		hud.call("show_lan_rematch_request", "KikiPartner")
	for _f in range(12):
		await process_frame
	await RenderingServer.frame_post_draw
	var img1: Image = root.get_texture().get_image()
	if img1 != null and not img1.is_empty():
		var p1 := cap_dir.path_join("r109_01_lan_client_rematch_result_1080p.png")
		img1.save_png(p1)
		print("[R109_AUDIT] Saved: ", p1)
	gw.queue_free()
	for _c in range(6):
		await process_frame

	# Shot 2: Preserved 2P LAN Room Auto-Routed to TabLan
	net.set("is_networked", true)
	net.set("_is_in_lobby", false)
	net.set("players", {
		1: {"name": "HostHero", "class_id": "warrior", "gender": "female", "skin_id": "royal_azure", "mount_skin": "royal_chestnut", "team_id": 1, "ready": true},
		2: {"name": "KikiPartner", "class_id": "mage", "gender": "female", "skin_id": "sakura_empress", "mount_skin": "royal_chestnut", "team_id": 1, "ready": true}
	})
	net.call("return_to_lobby_preserve_room")
	var mm_ps: PackedScene = load("res://scenes/main_menu.tscn") as PackedScene
	var mm: Node = mm_ps.instantiate()
	root.add_child(mm)
	for _f2 in range(18):
		await process_frame
	await RenderingServer.frame_post_draw
	var img2: Image = root.get_texture().get_image()
	if img2 != null and not img2.is_empty():
		var p2 := cap_dir.path_join("r109_02_lan_preserved_lobby_room_1080p.png")
		img2.save_png(p2)
		print("[R109_AUDIT] Saved: ", p2)
	mm.queue_free()
	net.call("leave_game")

	var abs_tmp := ProjectSettings.globalize_path(tmp_cfg)
	if FileAccess.file_exists(abs_tmp):
		DirAccess.remove_absolute(abs_tmp)
	if FileAccess.file_exists(abs_tmp + ".bak"):
		DirAccess.remove_absolute(abs_tmp + ".bak")
	cfg.call("set_settings_path", "")
	print("[R109_AUDIT] DONE")
	quit(0)
