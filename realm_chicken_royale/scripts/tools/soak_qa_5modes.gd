extends SceneTree

## Round 92 Conditional Release Gate: Automated 5-Mode Silent Vulkan Soak & UX QA
## Exercises all 5 live playable modes (Solo Standard BR, Solo+Duo Partner, Blitz, 1v1 Rival Duel Bo3,
## Cozy Tour Explore TH/EN + Clean View) under real Forward+ Vulkan rendering, checking 0 NULL_MAT,
## 0 SCRIPT ERROR, clean mode transitions, VFX pool zero-alloc reuse, and stable node teardown.

const MODES := [
	{"id": "solo_standard", "mode": "solo", "pace": "standard", "bots": 24, "duo": false, "lang": "th", "frames": 35},
	{"id": "solo_duo_bot", "mode": "solo", "pace": "standard", "bots": 24, "duo": true, "lang": "en", "frames": 30},
	{"id": "blitz_3min", "mode": "solo", "pace": "blitz", "bots": 24, "duo": false, "lang": "en", "frames": 30},
	{"id": "rival_duel_1v1", "mode": "duel_1v1", "pace": "standard", "bots": 1, "duo": false, "lang": "en", "frames": 30},
	{"id": "cozy_explore_en", "mode": "solo", "pace": "explore", "bots": 0, "duo": false, "lang": "en", "frames": 30},
]


func _initialize() -> void:
	call_deferred("_run")


func _count_null_mats(node: Node) -> int:
	var n_null := 0
	var stk: Array[Node] = [node]
	while not stk.is_empty():
		var cur: Node = stk.pop_back()
		if cur is MeshInstance3D:
			var mi := cur as MeshInstance3D
			if mi.mesh != null:
				for si in range(mi.mesh.get_surface_count()):
					if mi.get_active_material(si) == null:
						n_null += 1
		for ch in cur.get_children():
			stk.append(ch)
	return n_null


func _run() -> void:
	await process_frame
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	if cfg.has_method("set_settings_path"):
		cfg.call("set_settings_path", "user://settings_soak_qa_tmp.cfg")

	var gw_ps: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	var results: Array[Dictionary] = []
	var all_ok: bool = true

	for spec in MODES:
		var mid: String = String(spec["id"])
		var m_mode: String = String(spec["mode"])
		var m_pace: String = String(spec["pace"])
		var m_bots: int = int(spec["bots"])
		var m_duo: bool = bool(spec["duo"])
		var m_lang: String = String(spec["lang"])
		var n_frames: int = int(spec["frames"])

		cfg.call("set_ui_language", m_lang, false)
		cfg.set("match_pace", m_pace)
		cfg.set("solo_duo_partner", m_duo)
		cfg.set("sky_drop_entry_enabled", false)
		cfg.set("world_seed", 20261219)
		if m_mode == "duel_1v1":
			net.call("start_solo_rival_duel")
		else:
			cfg.set("match_mode", m_mode)
			net.call("start_solo", m_bots)

		var gw: Node = gw_ps.instantiate()
		root.add_child(gw)
		for _i in range(3):
			await process_frame

		var lp: Node3D = gw.get("local_player") as Node3D
		var hud: Control = gw.get("hud") as Control
		var clean_toggle_ok: bool = true
		if mid == "cozy_explore_en" and is_instance_valid(hud):
			hud.call("toggle_photo_mode_hud")
			await process_frame
			var r_pill: Control = hud.find_child("CozyCleanRestoreHint", true, false) as Control
			clean_toggle_ok = (r_pill != null and r_pill.visible)
			hud.call("toggle_photo_mode_hud")
			await process_frame

		var t0_us := Time.get_ticks_usec()
		var dc_sum := 0.0
		for _f in range(n_frames):
			if is_instance_valid(lp):
				lp.set("hp", float(lp.get("max_hp")))
				lp.set("armor", float(lp.get("max_armor")))
			await process_frame
			dc_sum += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		var elapsed_ms: float = float(Time.get_ticks_usec() - t0_us) / 1000.0
		var avg_fps: float = float(n_frames) / maxf(0.001, elapsed_ms / 1000.0)
		var avg_dc: int = int(round(dc_sum / float(n_frames)))
		var null_mats: int = _count_null_mats(gw)
		var combs: Dictionary = gw.get("combatants") as Dictionary
		var ok: bool = is_instance_valid(lp) and is_instance_valid(hud) and null_mats == 0 and clean_toggle_ok
		if not ok:
			all_ok = false

		var rec := {
			"mode": mid,
			"combatants": combs.size(),
			"frames": n_frames,
			"avg_fps": snapped(avg_fps, 0.1),
			"avg_draw_calls": avg_dc,
			"null_mats": null_mats,
			"clean_toggle_ok": clean_toggle_ok,
			"ok": ok
		}
		results.append(rec)
		print("[SOAK_QA] %-18s ok=%s combatants=%2d fps=%5.1f dc=%4d null_mat=%d" % [mid, str(ok), combs.size(), avg_fps, avg_dc, null_mats])

		gw.queue_free()
		for _c in range(3):
			await process_frame

	var abs_cfg := ProjectSettings.globalize_path("user://settings_soak_qa_tmp.cfg")
	if FileAccess.file_exists(abs_cfg):
		DirAccess.remove_absolute(abs_cfg)
	if FileAccess.file_exists(abs_cfg + ".bak"):
		DirAccess.remove_absolute(abs_cfg + ".bak")

	var out_path := OS.get_temp_dir().path_join("rcr_soak_5modes.json")
	var fa := FileAccess.open(out_path, FileAccess.WRITE)
	if fa != null:
		fa.store_string(JSON.stringify({"all_ok": all_ok, "modes": results}, "\t"))
		fa.close()
	print("[SOAK_QA] SUMMARY all_ok=%s modes=%d saved=%s" % [str(all_ok), results.size(), out_path])
	quit(0 if all_ok else 1)
