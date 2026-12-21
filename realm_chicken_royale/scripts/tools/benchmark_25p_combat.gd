extends SceneTree

## Round 91 Automated 25-Player Active BR Combat Benchmark
## Launches a REAL 25-player (1 player + 24 active bots, match_mode="solo", match_pace="standard")
## live BR match, clusters all 25 combatants around Crown Forge (r <= 75m) so bots genuinely fight,
## shoot, cast abilities, spawn pooled VFX, and maneuver across trees, runs 30 warmup + 180 measured
## rendered frames, prints structured [BENCH_25P] telemetry, and writes $TEMP/rcr_bench_25p.json.

const WARMUP_FRAMES: int = 30
const MEASURE_FRAMES: int = 180
const BENCH_SEED: int = 20261218


func _initialize() -> void:
	call_deferred("_run")


func _count_physics_nodes(node: Node) -> int:
	if node == null:
		return 0
	var total: int = 0
	var stk: Array[Node] = [node]
	while not stk.is_empty():
		var cur: Node = stk.pop_back()
		if cur is PhysicsBody3D or cur is Area3D:
			total += 1
		for ch in cur.get_children():
			stk.append(ch)
	return total


func _count_vfx_pool_active(vfx_pool: Node) -> int:
	if vfx_pool == null or not is_instance_valid(vfx_pool):
		return 0
	var active: int = 0
	for arr_name in ["_dust_active", "_hit_active", "_ring_active"]:
		var arr_raw: Variant = vfx_pool.get(arr_name)
		if arr_raw is Array:
			for st_raw in (arr_raw as Array):
				if st_raw is Dictionary and float((st_raw as Dictionary).get("life", 0.0)) > 0.0:
					active += 1
	return active


func _run() -> void:
	await process_frame

	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	var tm: GDScript = load("res://scripts/world/terrain_math.gd") as GDScript

	var bench_cfg_path: String = "user://settings_bench_25p_tmp.cfg"
	if cfg.has_method("set_settings_path"):
		cfg.call("set_settings_path", bench_cfg_path)

	# Configure REAL 25-player Solo Standard BR match (1 human + 24 active AI bots)
	cfg.set("match_mode", "solo")
	cfg.set("match_pace", "standard")
	cfg.set("bot_count", 24)
	cfg.set("solo_duo_partner", false)
	cfg.set("bot_difficulty", "normal")
	cfg.set("time_of_day", "morning")
	cfg.set("sky_drop_entry_enabled", false)
	cfg.set("preferred_drop_zone", "crown_forge")
	cfg.set("selected_class", "warrior")
	cfg.set("selected_gender", "female")
	cfg.set("selected_outfit", "royal_heroine")
	net.call("start_solo", 24)
	cfg.set("world_seed", BENCH_SEED)

	var gw_ps: PackedScene = load("res://scenes/game_world.tscn") as PackedScene
	var gw: Node = gw_ps.instantiate()
	root.add_child(gw)

	# Let scene initialize completely
	for _i in range(4):
		await process_frame

	# Hide first-match guide popup if present so HUD & 3D scene render unobstructed
	var hud_ref: Variant = gw.get("hud")
	if hud_ref != null and is_instance_valid(hud_ref):
		var guide_p: Variant = (hud_ref as Object).get("_first_match_guide_panel")
		if guide_p != null and is_instance_valid(guide_p) and guide_p is Control:
			(guide_p as Control).visible = false

	# Place local player + all 24 active bots cleanly around Crown Forge (r <= 75m) in lively combat sightlines!
	var combatants: Dictionary = gw.get("combatants") as Dictionary
	var lp: Node3D = gw.get("local_player") as Node3D
	if lp != null and is_instance_valid(lp):
		var px: float = 34.0
		var pz: float = 24.0
		var py: float = float(tm.call("get_height", px, pz)) + 0.65
		lp.global_position = Vector3(px, py, pz)
		lp.set("_cam_yaw", atan2(px, pz))
		lp.set("_cam_pitch", -0.14)

	var bot_nodes: Array[Node3D] = []
	for cid in combatants.keys():
		var c_raw: Variant = combatants[cid]
		if c_raw is Node3D and is_instance_valid(c_raw):
			var c_nd := c_raw as Node3D
			if bool(c_nd.get("is_bot")):
				bot_nodes.append(c_nd)

	var rng := RandomNumberGenerator.new()
	rng.seed = BENCH_SEED + 91
	for bi in range(bot_nodes.size()):
		var bot: Node3D = bot_nodes[bi]
		var ring_tier: int = bi % 3
		var radius: float = 16.0 if ring_tier == 0 else (38.0 if ring_tier == 1 else 64.0)
		var ang: float = (float(bi) / maxf(1.0, float(bot_nodes.size()))) * TAU + rng.randf_range(-0.10, 0.10)
		var bx: float = cos(ang) * radius
		var bz: float = sin(ang) * radius
		var bpos: Vector3
		if gw.has_method("_find_safe_dry_ground_near"):
			bpos = gw.call("_find_safe_dry_ground_near", Vector2(bx, bz), false)
			if Vector2(bpos.x, bpos.z).length() > 74.0:
				var clamped_v2: Vector2 = Vector2(bx, bz).normalized() * minf(radius, 70.0)
				bpos = Vector3(clamped_v2.x, float(tm.call("get_height", clamped_v2.x, clamped_v2.y)) + 0.65, clamped_v2.y)
		else:
			bpos = Vector3(bx, float(tm.call("get_height", bx, bz)) + 0.65, bz)
		bot.global_position = bpos
		bot.set("velocity", Vector3.ZERO)
		bot.set("_roam_target", Vector3(rng.randf_range(-28.0, 28.0), float(tm.call("get_height", 0.0, 0.0)), rng.randf_range(-28.0, 28.0)))
		bot.set("_ai_timer", 0.0)
		bot.set("_bot_fire_pause", 0.0)
		bot.set("_target_acquire_delay", 0.0)

	# Keep camera framing the 25-player Crown Forge arena + perimeter trees cleanly
	var bench_cam: Camera3D = null
	var use_orbit_cam: bool = false
	if lp != null and is_instance_valid(lp):
		var player_cam := lp.find_child("Camera3D", true, false) as Camera3D
		if player_cam == null:
			bench_cam = Camera3D.new()
			bench_cam.name = "Bench25PCamera"
			bench_cam.fov = 68.0
			bench_cam.far = 900.0
			gw.add_child(bench_cam)
			bench_cam.current = true
			use_orbit_cam = true
		else:
			player_cam.current = true
			bench_cam = player_cam

	# Warmup 30 frames while bots acquire targets, fire, move & cast abilities
	for w_i in range(WARMUP_FRAMES):
		if lp != null and is_instance_valid(lp):
			lp.set("hp", float(lp.get("max_hp")))
			lp.set("armor", float(lp.get("max_armor")))
		if use_orbit_cam and bench_cam != null:
			var wa: float = float(w_i) * 0.025
			var cx: float = cos(wa) * 52.0
			var cz: float = sin(wa) * 52.0
			bench_cam.look_at_from_position(Vector3(cx, float(tm.call("get_height", cx, cz)) + 16.0, cz), Vector3(0.0, 8.5, 0.0), Vector3.UP)
		await process_frame

	# Measured 180-frame active BR combat telemetry loop
	var frame_ms_samples: Array[float] = []
	frame_ms_samples.resize(MEASURE_FRAMES)
	var draw_call_sum: float = 0.0
	var draw_call_max: int = 0
	var prim_sum: float = 0.0
	var prim_max: int = 0
	var vfx_active_sum: float = 0.0
	var vfx_active_max: int = 0
	var vfx_pool_node: Node = gw.get("vfx_pool") as Node

	var prev_us: int = Time.get_ticks_usec()
	for fi in range(MEASURE_FRAMES):
		if lp != null and is_instance_valid(lp):
			# Keep local observer alive so match never early-exits during the 180-frame window
			lp.set("hp", float(lp.get("max_hp")))
			lp.set("armor", float(lp.get("max_armor")))
			lp.set("_cam_yaw", atan2(34.0, 24.0) + sin(float(fi) * 0.035) * 0.42)
		if use_orbit_cam and bench_cam != null:
			var fa: float = float(WARMUP_FRAMES + fi) * 0.022
			var cx: float = cos(fa) * 54.0
			var cz: float = sin(fa) * 54.0
			bench_cam.look_at_from_position(Vector3(cx, float(tm.call("get_height", cx, cz)) + 15.5, cz), Vector3(0.0, 8.2, 0.0), Vector3.UP)

		await process_frame
		var now_us: int = Time.get_ticks_usec()
		var dt_ms: float = maxf(0.001, float(now_us - prev_us) / 1000.0)
		prev_us = now_us
		frame_ms_samples[fi] = dt_ms

		var dc: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		var pr: int = int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
		var va: int = _count_vfx_pool_active(vfx_pool_node)
		draw_call_sum += float(dc)
		draw_call_max = maxi(draw_call_max, dc)
		prim_sum += float(pr)
		prim_max = maxi(prim_max, pr)
		vfx_active_sum += float(va)
		vfx_active_max = maxi(vfx_active_max, va)

	var active_bots: int = 0
	for bot in bot_nodes:
		if is_instance_valid(bot) and int(bot.get("life_state")) != 3:
			active_bots += 1

	var physics_nodes: int = _count_physics_nodes(gw)
	var physics_active_3d: int = int(Performance.get_monitor(Performance.PHYSICS_3D_ACTIVE_OBJECTS))

	# Frame-time statistics (avg, p99, max, 1% low FPS)
	var sorted_ms: Array[float] = frame_ms_samples.duplicate()
	sorted_ms.sort()
	var sum_ms: float = 0.0
	for s_ms in sorted_ms:
		sum_ms += s_ms
	var avg_ms: float = sum_ms / float(MEASURE_FRAMES)
	var avg_fps: float = 1000.0 / maxf(0.001, avg_ms)
	var p99_idx: int = clampi(int(ceil(0.99 * float(MEASURE_FRAMES))) - 1, 0, MEASURE_FRAMES - 1)
	var p99_ms: float = sorted_ms[p99_idx]
	var max_ms: float = sorted_ms[MEASURE_FRAMES - 1]
	var tail_n: int = maxi(1, int(ceil(0.01 * float(MEASURE_FRAMES))))
	var tail_sum: float = 0.0
	for ti in range(MEASURE_FRAMES - tail_n, MEASURE_FRAMES):
		tail_sum += sorted_ms[ti]
	var p1_low_fps: float = 1000.0 / maxf(0.001, tail_sum / float(tail_n))

	var avg_draw_calls: int = int(round(draw_call_sum / float(MEASURE_FRAMES)))
	var avg_primitives: int = int(round(prim_sum / float(MEASURE_FRAMES)))
	var avg_vfx_active: int = int(round(vfx_active_sum / float(MEASURE_FRAMES)))

	var vfx_stats: Dictionary = {}
	if vfx_pool_node != null and is_instance_valid(vfx_pool_node) and vfx_pool_node.has_method("get_pool_stats"):
		vfx_stats = vfx_pool_node.call("get_pool_stats") as Dictionary

	print("[BENCH_25P] frames=%d avg_fps=%.1f p1_low_fps=%.1f avg_ms=%.2f p99_ms=%.2f max_ms=%.2f active_bots=%d draw_calls=%d primitives=%d physics_nodes=%d vfx_pool_active=%d" % [
		MEASURE_FRAMES,
		avg_fps,
		p1_low_fps,
		avg_ms,
		p99_ms,
		max_ms,
		active_bots,
		avg_draw_calls,
		avg_primitives,
		physics_nodes,
		vfx_active_max,
	])

	var summary := {
		"benchmark": "rcr_25p_active_br_combat",
		"display_driver": DisplayServer.get_name(),
		"world_seed": BENCH_SEED,
		"match_mode": "solo",
		"match_pace": "standard",
		"total_combatants": combatants.size(),
		"warmup_frames": WARMUP_FRAMES,
		"frames": MEASURE_FRAMES,
		"avg_fps": snapped(avg_fps, 0.1),
		"p1_low_fps": snapped(p1_low_fps, 0.1),
		"avg_ms": snapped(avg_ms, 0.01),
		"p99_ms": snapped(p99_ms, 0.01),
		"max_ms": snapped(max_ms, 0.01),
		"active_bots": active_bots,
		"spawned_bots": bot_nodes.size(),
		"draw_calls": avg_draw_calls,
		"draw_calls_max": draw_call_max,
		"primitives": avg_primitives,
		"primitives_max": prim_max,
		"physics_nodes": physics_nodes,
		"physics_active_3d": physics_active_3d,
		"vfx_pool_active": vfx_active_max,
		"vfx_pool_active_avg": avg_vfx_active,
		"vfx_pool_stats": vfx_stats,
	}

	var out_path: String = OS.get_temp_dir().path_join("rcr_bench_25p.json")
	var fa := FileAccess.open(out_path, FileAccess.WRITE)
	if fa != null:
		fa.store_string(JSON.stringify(summary, "\t"))
		fa.close()
		print("[BENCH_25P] Saved JSON summary -> ", out_path)
	else:
		push_error("[BENCH_25P] Failed to write JSON summary to " + out_path)

	gw.queue_free()
	await process_frame
	quit(0)
