extends SceneTree
## LAN version check, HOST + CLIENT processes on 127.0.0.1 (lobby only). Also runs inside an older release build
## (--main-pack old.pck --script <this file>) to check a new build against a real old one.
## Env: RCR_NT_ROLE=host|client, RCR_NT_PORT, RCR_NT_VER (optional fake version)


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	var role := OS.get_environment("RCR_NT_ROLE")
	var port := int(OS.get_environment("RCR_NT_PORT"))
	create_timer(50.0).timeout.connect(func(): print("LV[%s] watchdog" % role); quit(2))
	await process_frame
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_lanver_%s_tmp.cfg" % role)
	cfg.player_name = "Host" if role == "host" else "Partner"
	var has_check: bool = net.has_method("get_version_mismatches")
	if has_check and OS.has_environment("RCR_NT_VER"):
		net.local_version = OS.get_environment("RCR_NT_VER")
	var started := [false]
	net.game_starting.connect(func(): started[0] = true)
	if role == "host":
		net.host_game(port)
	else:
		await create_timer(1.5).timeout
		net.join_game("127.0.0.1", port)
	var t := Time.get_ticks_msec()
	while net.players.size() < 2 and Time.get_ticks_msec() - t < 20000:
		await process_frame
	await create_timer(1.5).timeout
	print("LV[%s] players=%d names=%s check=%s text=%s" % [role, net.players.size(), str(net.players.values().map(func(p): return p["name"])), str(has_check), net.get_version_mismatch_text() if has_check else "-"])
	if role == "host":
		net.start_hosted_match("duo_coop", 2)
	await create_timer(2.0).timeout
	print("LV[%s] match_started=%s" % [role, str(started[0])])
	if role == "host":
		await create_timer(1.0).timeout
	quit(0)
