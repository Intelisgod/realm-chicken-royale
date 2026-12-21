extends SceneTree
## Probe: turn the local player into the chicken and count how many chicken_cluck voices actually start in the 3D pool.
## Prints CLUCK_PROBE lines. Run through run_godot_silent.ps1 (needs a non-headless display server).

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(150.0).timeout.connect(func(): printerr("CLUCK_PROBE watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	var am: Node = root.get_node("AudioManager")
	cfg.set_settings_path("user://settings_cluck_tmp.cfg")
	cfg.match_mode = "solo"
	cfg.match_pace = "explore"
	cfg.sky_drop_entry_enabled = false
	net.start_solo(0)
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(30):
		await process_frame
	var lp = gw.local_player
	var cluck: AudioStream = am._streams.get("chicken_cluck")
	print("CLUCK_PROBE stream=%s sfx_vol=%.2f master=%.2f" % [str(cluck), float(am.sfx_volume), float(am.master_volume)])
	lp.apply_damage_authority(5000.0, 100, lp.global_position)
	print("CLUCK_PROBE life_state=%d chicken_timer=%.1f" % [int(lp.life_state), float(lp.chicken_timer)])
	var buk: AudioStream = am._streams.get("chicken_buk")
	for phase in ["idle", "walk"]:
		if phase == "walk":
			Input.action_press("move_forward")
		var n_full := 0
		var n_buk := 0
		var was_playing := {}
		var t0 := Time.get_ticks_msec()
		var maxv := 0.0
		while Time.get_ticks_msec() - t0 < 6000:
			await process_frame
			maxv = maxf(maxv, Vector2(lp.velocity.x, lp.velocity.z).length())
			for i in range(am._pool_3d.size()):
				var p: AudioStreamPlayer3D = am._pool_3d[i]
				var on: bool = p.playing and (p.stream == cluck or p.stream == buk)
				if on and not bool(was_playing.get(i, false)):
					if p.stream == cluck:
						n_full += 1
					else:
						n_buk += 1
				was_playing[i] = on
		print("CLUCK_PROBE %s 6s: full_bawk=%d buk=%d (max speed %.1f)" % [phase, n_full, n_buk, maxv])
	Input.action_release("move_forward")
	quit(0)
