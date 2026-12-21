extends SceneTree

## Round 108 (Phase 6 Sprint 1): Silent Forward+ Vulkan 4-Mode Performance Monitor Probe
## Measures real FPS, frame-time (avg/p95/max), draw calls, primitives, VRAM, node breakdown,
## and heaviest scene mesh groups across Solo BR (25P), Duo+Bot (25P), 1v1 Duel, and Cozy Tour.
## Run silently via tools/run_godot_silent.ps1 (zero GUI popup / zero focus steal).

const WARMUP_FRAMES: int = 35
const SAMPLE_FRAMES: int = 90

var _cfg: Node = null
var _net: Node = null


func _initialize() -> void:
	call_deferred("_run_probe")


func _run_probe() -> void:
	await process_frame
	_cfg = root.get_node_or_null("GameConfig")
	_net = root.get_node_or_null("NetworkManager")
	if _cfg == null:
		printerr("[PROBE] GameConfig autoload missing!")
		quit(1)
		return
	var tmp_cfg := "user://settings_probe_tmp.cfg"
	_cfg.call("set_settings_path", tmp_cfg)
	_cfg.set("world_seed", 2026108)
	_cfg.set("ui_language", "en")
	_cfg.set("player_name", "PerfProbeHero")
	_cfg.set("selected_class", "warrior")
	_cfg.set("time_of_day", "morning")
	_cfg.set("match_intro_enabled", false)
	if "sky_drop_entry_enabled" in _cfg:
		_cfg.set("sky_drop_entry_enabled", false)

	var gw_scene: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	if gw_scene == null:
		printerr("[PROBE] Failed to load res://scenes/game_world.tscn")
		quit(1)
		return

	var cap_dir: String = OS.get_environment("RCR_PROBE_CAPTURE_DIR").strip_edges()
	if cap_dir.is_empty():
		cap_dir = OS.get_temp_dir().path_join("rcr_r108_probe")
	DirAccess.make_dir_recursive_absolute(cap_dir)

	var out_json: String = OS.get_environment("RCR_PROBE_OUT").strip_edges()
	if out_json.is_empty():
		out_json = OS.get_temp_dir().path_join("rcr_r108_perf_probe.json")

	var modes := [
		{"id": "solo_br_25p", "label": "Solo BR (25P Standard)", "match_mode": "solo", "solo_duo": false, "pace": "standard", "bots": 24, "capture": "r108_01_perf_probe_solo_br_1080p.png"},
		{"id": "duo_bot_25p", "label": "Duo+Bot (25P Standard)", "match_mode": "solo", "solo_duo": true, "pace": "standard", "bots": 24, "capture": ""},
		{"id": "duel_1v1", "label": "1v1 Rival Duel (Bo3)", "match_mode": "duel_1v1", "solo_duo": false, "pace": "standard", "bots": 0, "capture": ""},
		{"id": "cozy_tour", "label": "Cozy Tour (Explore 0 Bots)", "match_mode": "solo", "solo_duo": false, "pace": "explore", "bots": 0, "capture": "r108_02_perf_probe_cozy_tour_1080p.png"}
	]

	var report := {
		"timestamp": Time.get_datetime_string_from_system(),
		"renderer": RenderingServer.get_video_adapter_name(),
		"vendor": RenderingServer.get_video_adapter_vendor(),
		"viewport_size": [root.size.x, root.size.y],
		"display_driver": DisplayServer.get_name(),
		"msaa_3d": ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d", 0),
		"modes": []
	}

	print("[PROBE] ===================================================================")
	print("[PROBE] Realm Chicken Royale — Silent Forward+ Vulkan 4-Mode Perf Baseline")
	print("[PROBE] GPU: %s (%s) | Viewport: %dx%d | MSAA_3D: %s" % [
		String(report["renderer"]), String(report["vendor"]), root.size.x, root.size.y, str(report["msaa_3d"])
	])
	print("[PROBE] ===================================================================")

	for m_raw in modes:
		var m: Dictionary = m_raw as Dictionary
		var res: Dictionary = await _measure_mode(gw_scene, m, cap_dir)
		(report["modes"] as Array).append(res)
		print("[PROBE] %-26s | load=%4dms | FPS=%5.1f | frame=%.2fms (p95=%.2fms proc=%.2fms phys=%.2fms) | DC=%4d (pk=%4d) | Prims=%7d | VRAM=%6.1fMB | Nodes=%5d (MI=%4d MM=%2d Omni=%2d PhysObj=%d Pairs=%d)" % [
			String(m["label"]),
			int(res["load_ms"]),
			float(res["avg_fps"]),
			float(res["avg_frame_ms"]),
			float(res["p95_frame_ms"]),
			float(res["avg_proc_ms"]),
			float(res["avg_phys_ms"]),
			int(res["avg_draw_calls"]),
			int(res["peak_draw_calls"]),
			int(res["avg_primitives"]),
			float(res["vram_mb"]),
			int(res["object_nodes"]),
			int(res["scene_counts"]["mesh_instances"]),
			int(res["scene_counts"]["multimeshes"]),
			int(res["scene_counts"]["omni_lights"]),
			int(res["phys_active_objects"]),
			int(res["phys_collision_pairs"])
		])

	var f := FileAccess.open(out_json, FileAccess.WRITE)
	if f != null:
		f.store_string(JSON.stringify(report, "\t"))
		f.close()
		print("[PROBE] Wrote JSON report: ", out_json)

	# Print top heavy meshes + per-stage load breakdown from Solo BR (mode 0)
	if not (report["modes"] as Array).is_empty():
		var m0: Dictionary = (report["modes"] as Array)[0] as Dictionary
		var bs0: Dictionary = m0.get("build_stages", {}) as Dictionary
		if not bs0.is_empty():
			print("[PROBE] --- Per-Stage Load Breakdown (Solo BR 25P | total_load=%dms | build_world=%dms) ---" % [int(m0["load_ms"]), int(bs0.get("total_build_ms", 0))])
			for sk in ["sky_lighting_ms", "terrain_mesh_ms", "terrain_collider_ms", "water_ms", "pois_forges_ms", "nature_flora_ms", "landmarks_biomes_ms", "enterables_ms", "props_chests_finalize_ms"]:
				var sv: int = int(bs0.get(sk, 0))
				var pct: float = (100.0 * float(sv) / maxf(1.0, float(m0["load_ms"])))
				print("[PROBE]   %-26s | %5dms (%4.1f%%)" % [sk, sv, pct])
		print("[PROBE] --- Top 12 Scene Mesh Groups by Vertex Count (Solo BR 25P) ---")
		for row in (m0.get("top_mesh_groups", []) as Array):
			var d: Dictionary = row as Dictionary
			print("[PROBE]   %-38s | count=%3d | verts=%8d | surfs=%4d" % [
				String(d["group"]), int(d["count"]), int(d["verts"]), int(d["surfaces"])
			])

	# Cleanup temporary settings file
	var abs_tmp := ProjectSettings.globalize_path(tmp_cfg)
	if FileAccess.file_exists(abs_tmp):
		DirAccess.remove_absolute(abs_tmp)
	if FileAccess.file_exists(abs_tmp + ".bak"):
		DirAccess.remove_absolute(abs_tmp + ".bak")
	_cfg.call("set_settings_path", "")
	print("[PROBE] COMPLETE")
	quit(0)


func _measure_mode(gw_scene: PackedScene, spec: Dictionary, cap_dir: String) -> Dictionary:
	_cfg.set("match_mode", String(spec["match_mode"]))
	_cfg.set("solo_duo_partner", bool(spec["solo_duo"]))
	_cfg.set("match_pace", String(spec["pace"]))
	_cfg.set("bot_count", int(spec["bots"]))

	var t0_ms: int = Time.get_ticks_msec()
	var gw: Node = gw_scene.instantiate()
	root.add_child(gw)
	await process_frame
	await process_frame
	var load_ms: int = Time.get_ticks_msec() - t0_ms
	var build_stages: Dictionary = {}
	if ("world_builder" in gw) and gw.get("world_builder") != null and ("last_build_stage_ms" in gw.get("world_builder")):
		build_stages = (gw.get("world_builder").get("last_build_stage_ms") as Dictionary).duplicate()

	# Warmup frames for shader compilation + bot/physics stabilization
	for _w in range(WARMUP_FRAMES):
		await process_frame

	var frame_ms_arr: Array[float] = []
	var dc_sum: float = 0.0
	var dc_peak: int = 0
	var prim_sum: float = 0.0
	var proc_ms_sum: float = 0.0
	var phys_ms_sum: float = 0.0
	var vram_peak: float = 0.0
	var static_peak: float = 0.0
	var fps_sum: float = 0.0
	var prev_us: int = Time.get_ticks_usec()

	for _s in range(SAMPLE_FRAMES):
		await process_frame
		var now_us: int = Time.get_ticks_usec()
		var dt_ms: float = float(now_us - prev_us) / 1000.0
		prev_us = now_us
		frame_ms_arr.append(dt_ms)
		fps_sum += Performance.get_monitor(Performance.TIME_FPS)
		# Round 133 Fix (probe_vulkan_perf.gd:175): Clamp stale SceneTree monitor spikes to actual frame dt_ms
		var raw_proc_ms: float = Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		var raw_phys_ms: float = Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0
		proc_ms_sum += clampf(raw_proc_ms, 0.0, dt_ms)
		phys_ms_sum += clampf(raw_phys_ms, 0.0, dt_ms)
		var dc: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		dc_sum += float(dc)
		dc_peak = maxi(dc_peak, dc)
		prim_sum += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
		vram_peak = maxf(vram_peak, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED))
		static_peak = maxf(static_peak, Performance.get_monitor(Performance.MEMORY_STATIC))

	# Optional diagnostic 1080p screenshot AFTER frame sampling so PNG I/O never skews frame/proc timings!
	var cap_file: String = String(spec.get("capture", ""))
	var cap_saved: String = ""
	if not cap_file.is_empty() and DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		var img: Image = root.get_texture().get_image()
		if img != null and not img.is_empty():
			var full_cap: String = cap_dir.path_join(cap_file)
			if img.save_png(full_cap) == OK:
				cap_saved = full_cap
				print("[PROBE] Saved capture: ", full_cap)

	var obj_nodes: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var obj_orphans: int = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	var phys_objs: int = int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS))
	var phys_pairs: int = int(Performance.get_monitor(Performance.PHYSICS_3D_COLLISION_PAIRS))

	var scene_stats: Dictionary = _audit_scene_tree(gw)

	# Compute frame-time percentiles
	var sorted_ms: Array[float] = frame_ms_arr.duplicate()
	sorted_ms.sort()
	var sum_ms: float = 0.0
	for v in sorted_ms:
		sum_ms += v
	var avg_ms: float = sum_ms / maxf(1.0, float(sorted_ms.size()))
	var p50_ms: float = sorted_ms[int(sorted_ms.size() * 0.50)] if not sorted_ms.is_empty() else 0.0
	var p95_ms: float = sorted_ms[mini(sorted_ms.size() - 1, int(sorted_ms.size() * 0.95))] if not sorted_ms.is_empty() else 0.0
	var max_ms: float = sorted_ms[sorted_ms.size() - 1] if not sorted_ms.is_empty() else 0.0
	var eff_fps: float = 1000.0 / maxf(0.1, avg_ms)

	# Tear down GameWorld cleanly before next mode
	gw.queue_free()
	for _c in range(8):
		await process_frame

	return {
		"id": String(spec["id"]),
		"label": String(spec["label"]),
		"load_ms": load_ms,
		"build_stages": build_stages,
		"avg_fps": snappedf(eff_fps, 0.1),
		"monitor_fps": snappedf(fps_sum / float(SAMPLE_FRAMES), 0.1),
		"avg_frame_ms": snappedf(avg_ms, 0.01),
		"p50_frame_ms": snappedf(p50_ms, 0.01),
		"p95_frame_ms": snappedf(p95_ms, 0.01),
		"max_frame_ms": snappedf(max_ms, 0.01),
		"avg_proc_ms": snappedf(proc_ms_sum / float(SAMPLE_FRAMES), 0.01),
		"avg_phys_ms": snappedf(phys_ms_sum / float(SAMPLE_FRAMES), 0.01),
		"phys_active_objects": phys_objs,
		"phys_collision_pairs": phys_pairs,
		"avg_draw_calls": int(round(dc_sum / float(SAMPLE_FRAMES))),
		"peak_draw_calls": dc_peak,
		"avg_primitives": int(round(prim_sum / float(SAMPLE_FRAMES))),
		"vram_mb": snappedf(vram_peak / 1048576.0, 0.1),
		"static_mem_mb": snappedf(static_peak / 1048576.0, 0.1),
		"object_nodes": obj_nodes,
		"object_orphans": obj_orphans,
		"capture_path": cap_saved,
		"scene_counts": scene_stats["counts"],
		"top_mesh_groups": scene_stats["top_groups"]
	}


func _audit_scene_tree(root_nd: Node) -> Dictionary:
	var counts := {
		"total_nodes": 0,
		"mesh_instances": 0,
		"mesh_instances_visible": 0,
		"multimeshes": 0,
		"omni_lights": 0,
		"omni_lights_shadowed": 0,
		"spot_lights": 0,
		"gpu_particles": 0,
		"collision_shapes": 0,
		"audio_3d": 0
	}
	var groups: Dictionary = {} # group_key -> {count, verts, surfaces}
	var stack: Array[Node] = [root_nd]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		counts["total_nodes"] = int(counts["total_nodes"]) + 1
		if nd is MeshInstance3D:
			var mi := nd as MeshInstance3D
			counts["mesh_instances"] = int(counts["mesh_instances"]) + 1
			if mi.is_visible_in_tree():
				counts["mesh_instances_visible"] = int(counts["mesh_instances_visible"]) + 1
			if mi.mesh != null:
				var sc: int = mi.mesh.get_surface_count()
				var vc: int = 0
				for si in range(sc):
					var arrs := mi.mesh.surface_get_arrays(si)
					if arrs.size() > Mesh.ARRAY_VERTEX and arrs[Mesh.ARRAY_VERTEX] is PackedVector3Array:
						vc += (arrs[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
				var grp_key: String = _group_key_for_mesh(mi)
				if not groups.has(grp_key):
					groups[grp_key] = {"group": grp_key, "count": 0, "verts": 0, "surfaces": 0}
				var gd: Dictionary = groups[grp_key] as Dictionary
				gd["count"] = int(gd["count"]) + 1
				gd["verts"] = int(gd["verts"]) + vc
				gd["surfaces"] = int(gd["surfaces"]) + sc
		elif nd is MultiMeshInstance3D:
			counts["multimeshes"] = int(counts["multimeshes"]) + 1
		elif nd is OmniLight3D:
			counts["omni_lights"] = int(counts["omni_lights"]) + 1
			if (nd as OmniLight3D).shadow_enabled:
				counts["omni_lights_shadowed"] = int(counts["omni_lights_shadowed"]) + 1
		elif nd is SpotLight3D:
			counts["spot_lights"] = int(counts["spot_lights"]) + 1
		elif nd is GPUParticles3D:
			counts["gpu_particles"] = int(counts["gpu_particles"]) + 1
		elif nd is CollisionShape3D:
			counts["collision_shapes"] = int(counts["collision_shapes"]) + 1
		elif nd is AudioStreamPlayer3D:
			counts["audio_3d"] = int(counts["audio_3d"]) + 1
		for ch in nd.get_children():
			stack.append(ch)

	var top_arr: Array[Dictionary] = []
	for k in groups.keys():
		top_arr.append(groups[k] as Dictionary)
	top_arr.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return int(a["verts"]) > int(b["verts"])
	)
	var trimmed: Array[Dictionary] = []
	for i in range(mini(12, top_arr.size())):
		trimmed.append(top_arr[i])
	return {"counts": counts, "top_groups": trimmed}


func _group_key_for_mesh(mi: MeshInstance3D) -> String:
	var cur: Node = mi
	for _d in range(5):
		if cur == null:
			break
		var sf: String = cur.scene_file_path
		if not sf.is_empty():
			return sf.get_file()
		cur = cur.get_parent()
	var par: Node = mi.get_parent()
	if par != null:
		return "%s/%s" % [par.name.rstrip("0123456789_"), mi.name.rstrip("0123456789_")]
	return mi.name.rstrip("0123456789_")
