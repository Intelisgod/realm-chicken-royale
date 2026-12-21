extends SceneTree
## LAN stall test: one HOST and one CLIENT process on 127.0.0.1. After the duo match loads, the client freezes its
## main thread for RCR_NT_STALL ms (like a first-run shader compile). Reports whether the host kept the client
## (human) or replaced it with a duo bot. Env: RCR_NT_ROLE=host|client, RCR_NT_PORT, RCR_NT_STALL (client only).

var role := ""
var t0 := 0


func _log(s: String) -> void:
	print("NT[%s %5.1fs] %s" % [role, (Time.get_ticks_msec() - t0) / 1000.0, s])


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	t0 = Time.get_ticks_msec()
	role = OS.get_environment("RCR_NT_ROLE")
	var port := int(OS.get_environment("RCR_NT_PORT")) if OS.has_environment("RCR_NT_PORT") else 7799
	create_timer(150.0).timeout.connect(func(): _log("watchdog"); quit(2))
	await process_frame
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_lan_%s_tmp.cfg" % role)
	cfg.player_name = "Host" if role == "host" else "Partner"
	cfg.sky_drop_entry_enabled = false
	cfg.match_pace = "explore"
	var ML: GDScript = load("res://scripts/services/match_loader.gd")
	net.game_starting.connect(func(): _log("game_starting -> loading world"); ML.transition_to_scene(self, "res://scenes/game_world.tscn", true))
	get_multiplayer().peer_disconnected.connect(func(id): _log("PEER DISCONNECTED id=%d" % id))
	get_multiplayer().server_disconnected.connect(func(): _log("SERVER DISCONNECTED"))
	if role == "host":
		_log("host_game -> %s" % str(net.host_game(port)))
		var w := 0
		while net.players.size() < 2 and w < 600:
			await process_frame
			w += 1
		_log("lobby players=%d -> start duo_coop" % net.players.size())
		net.start_hosted_match("duo_coop", 2)
	else:
		await create_timer(1.5).timeout
		_log("join -> %s" % str(net.join_game("127.0.0.1", port)))
	# wait for the world
	var gw: Node = null
	while gw == null:
		await process_frame
		gw = root.get_node_or_null("GameWorld")
		if gw == null:
			for c in root.get_children():
				if c.has_method("handle_peer_disconnected_authority"):
					gw = c
	_log("world ready (%s)" % gw.name)
	if role == "client":
		await create_timer(3.0).timeout
		var stall := int(OS.get_environment("RCR_NT_STALL"))
		_log("FREEZING main thread %d ms (simulated first-run shader compile)" % stall)
		OS.delay_msec(stall)
		_log("unfrozen; connected=%s" % str(get_multiplayer().has_multiplayer_peer() and get_multiplayer().multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED))
		await create_timer(6.0).timeout
		_log("RESULT client still connected=%s" % str(get_multiplayer().has_multiplayer_peer() and get_multiplayer().multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED))
		await create_timer(12.0).timeout  # stay connected until the host has reported
	else:
		var client_id := 0
		for pid in net.players.keys():
			if int(pid) != 1:
				client_id = int(pid)
		await create_timer(3.0 + float(OS.get_environment("RCR_NT_STALL")) / 1000.0 + 8.0).timeout
		var human: bool = gw.combatants.has(client_id)
		var bots := 0
		for k in gw.combatants.keys():
			if int(k) >= 900 and int(k) < 990:
				bots += 1
		_log("RESULT partner(id %d) still human=%s, duo replacement bots=%d" % [client_id, str(human), bots])
		await create_timer(8.0).timeout  # stay up until the client has reported
	quit(0)
