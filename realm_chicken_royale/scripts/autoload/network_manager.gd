extends Node

signal lobby_updated
signal game_starting
signal returned_to_lobby
signal connection_succeeded
signal connection_failed(reason: String)
signal server_disconnected
signal lan_hosts_updated(hosts: Array)
signal ready_state_changed(players_dict: Dictionary)
signal rtt_ping_updated(rtt_ms: int)
signal peer_scene_ready(peer_id: int)

const LAN_DISCOVERY_PORT: int = 7778
const LAN_BEACON_INTERVAL: float = 1.0
const LAN_HOST_TIMEOUT_SEC: float = 4.5
const LAN_BEACON_MAGIC: String = "RCR_LAN_V2"
const MAX_LAN_PLAYERS: int = 4

var players: Dictionary = {} # peer_id -> {"name": String, "class_id": String, "team_id": int}
var is_networked: bool = false
var _is_in_lobby: bool = false
var _hosted_port: int = GameConfig.DEFAULT_PORT
var _udp_broadcaster: PacketPeerUDP = null
var _udp_listener: PacketPeerUDP = null
var _lan_broadcast_accum: float = 0.0
var _lan_discovery_active: bool = false
var _discovered_hosts: Dictionary = {} # "ip:port" -> {ip, host_name, mode, players, port, _last_seen_ms}
var local_ready: bool = false
var last_rtt_ms: int = 0
var _rtt_ping_accum: float = 0.0
var pending_lobby_tab: String = ""
var last_room_preserved_notice: String = ""
var synced_lobby_modifier: String = "classic"
var _scene_ready_peers: Dictionary = {}
## LAN version check. The version travels as a raw packet (client -> host) and inside the lobby dict (host -> clients),
## not as a new RPC: adding an RPC would shift the RPC ids and break the whole autoload against older builds.
const VERSION_PACKET_PREFIX := "RCRV1:"
var local_version: String = SelfUpdater.BUILD_VERSION
var _peer_versions: Dictionary = {}  # host only: peer_id -> version


func _ready() -> void:
	multiplayer.peer_connected.connect(_on_peer_connected)
	multiplayer.peer_disconnected.connect(_on_peer_disconnected)
	multiplayer.connected_to_server.connect(_on_connected_to_server)
	multiplayer.connection_failed.connect(_on_connection_failed)
	multiplayer.server_disconnected.connect(_on_server_disconnected)
	if multiplayer is SceneMultiplayer:
		(multiplayer as SceneMultiplayer).peer_packet.connect(_on_peer_packet)


func _exit_tree() -> void:
	_stop_lan_beacon()
	stop_lan_discovery()


func _process(delta: float) -> void:
	if is_networked and _is_in_lobby and multiplayer.multiplayer_peer != null and multiplayer.is_server():
		_lan_broadcast_accum += delta
		if _lan_broadcast_accum >= LAN_BEACON_INTERVAL:
			_lan_broadcast_accum = 0.0
			_broadcast_lan_beacon()
	if _lan_discovery_active:
		poll_lan_discovery()
	if is_networked and multiplayer.multiplayer_peer != null and not multiplayer.is_server() and multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
		_rtt_ping_accum += delta
		if _rtt_ping_accum >= 1.5:
			_rtt_ping_accum = 0.0
			_rpc_rtt_ping.rpc_id(1, Time.get_ticks_msec())


func start_solo(bot_total: int = 24) -> void:
	leave_game()
	reset_scene_ready_barrier()
	is_networked = false
	GameConfig.match_mode = "solo"
	GameConfig.bot_count = bot_total
	GameConfig.world_seed = randi_range(10000, 999999)
	players = {
		1: {
			"name": GameConfig.player_name,
			"class_id": GameConfig.selected_class,
			"gender": GameConfig.selected_gender,
			"outfit_id": GameConfig.selected_outfit,
			"skin_id": GameConfig.selected_skin,
			"back_acc_id": GameConfig.selected_back_acc,
			"headgear_id": GameConfig.selected_headgear,
			"hero_hair_id": GameConfig.selected_hero_hair,
			"hero_hair_color_id": GameConfig.selected_hero_hair_color,
			"hero_skin_tone_id": GameConfig.selected_hero_skin_tone,
			"chicken_skin": GameConfig.selected_chicken_skin,
			"chicken_hat": GameConfig.selected_chicken_hat,
			"chicken_outfit": GameConfig.selected_chicken_outfit,
			"mount_skin": GameConfig.selected_mount_skin,
			"mount_hair": GameConfig.selected_mount_hair,
			"team_id": 1,
			"ready": false
		}
	}
	local_ready = false
	last_rtt_ms = 0
	_rtt_ping_accum = 0.0
	emit_signal("game_starting")


func start_solo_rival_duel() -> void:
	leave_game()
	reset_scene_ready_barrier()
	is_networked = false
	GameConfig.match_mode = "duel_1v1"
	if GameConfig.match_pace == "explore":
		GameConfig.match_pace = "standard"
	GameConfig.bot_count = 1
	GameConfig.solo_duo_partner = false
	GameConfig.world_seed = randi_range(10000, 999999)
	players = {
		1: {
			"name": GameConfig.player_name,
			"class_id": GameConfig.selected_class,
			"gender": GameConfig.selected_gender,
			"outfit_id": GameConfig.selected_outfit,
			"skin_id": GameConfig.selected_skin,
			"back_acc_id": GameConfig.selected_back_acc,
			"headgear_id": GameConfig.selected_headgear,
			"hero_hair_id": GameConfig.selected_hero_hair,
			"hero_hair_color_id": GameConfig.selected_hero_hair_color,
			"hero_skin_tone_id": GameConfig.selected_hero_skin_tone,
			"chicken_skin": GameConfig.selected_chicken_skin,
			"chicken_hat": GameConfig.selected_chicken_hat,
			"chicken_outfit": GameConfig.selected_chicken_outfit,
			"mount_skin": GameConfig.selected_mount_skin,
			"mount_hair": GameConfig.selected_mount_hair,
			"team_id": 1,
			"ready": false
		}
	}
	local_ready = false
	last_rtt_ms = 0
	_rtt_ping_accum = 0.0
	emit_signal("game_starting")


func host_game(port: int = GameConfig.DEFAULT_PORT) -> Error:
	leave_game()
	var peer := ENetMultiplayerPeer.new()
	var err := peer.create_server(port, MAX_LAN_PLAYERS - 1)
	if err != OK:
		return err
	peer.refuse_new_connections = false
	multiplayer.multiplayer_peer = peer
	is_networked = true
	_is_in_lobby = true
	_hosted_port = port
	players = {
		1: {
			"name": GameConfig.player_name,
			"class_id": GameConfig.selected_class,
			"gender": GameConfig.selected_gender,
			"outfit_id": GameConfig.selected_outfit,
			"skin_id": GameConfig.selected_skin,
			"back_acc_id": GameConfig.selected_back_acc,
			"headgear_id": GameConfig.selected_headgear,
			"hero_hair_id": GameConfig.selected_hero_hair,
			"hero_hair_color_id": GameConfig.selected_hero_hair_color,
			"hero_skin_tone_id": GameConfig.selected_hero_skin_tone,
			"chicken_skin": GameConfig.selected_chicken_skin,
			"chicken_hat": GameConfig.selected_chicken_hat,
			"chicken_outfit": GameConfig.selected_chicken_outfit,
			"mount_skin": GameConfig.selected_mount_skin,
			"mount_hair": GameConfig.selected_mount_hair,
			"team_id": 1,
			"ver": local_version,
			"ready": false
		}
	}
	_start_lan_beacon()
	emit_signal("lobby_updated")
	return OK


func join_game(ip: String, port: int = GameConfig.DEFAULT_PORT) -> Error:
	leave_game()
	var peer := ENetMultiplayerPeer.new()
	var err := peer.create_client(ip.strip_edges(), port)
	if err != OK:
		return err
	multiplayer.multiplayer_peer = peer
	is_networked = true
	return OK


func leave_game() -> void:
	_is_in_lobby = false
	pending_lobby_tab = ""
	last_room_preserved_notice = ""
	synced_lobby_modifier = "classic"
	_stop_lan_beacon()
	if multiplayer.multiplayer_peer != null:
		multiplayer.multiplayer_peer.close()
		multiplayer.multiplayer_peer = null
	is_networked = false
	local_ready = false
	last_rtt_ms = 0
	_rtt_ping_accum = 0.0
	reset_scene_ready_barrier()
	_peer_versions.clear()
	players.clear()
	ready_state_changed.emit(players)
	emit_signal("lobby_updated")


func is_remote_lan_client() -> bool:
	return is_networked and multiplayer.multiplayer_peer != null and not multiplayer.is_server()


func return_to_lobby_preserve_room() -> bool:
	if not is_networked:
		return false
	if multiplayer.multiplayer_peer != null and not multiplayer.is_server():
		return false
	_is_in_lobby = true
	local_ready = false
	for pid in players.keys():
		if players[pid] is Dictionary:
			(players[pid] as Dictionary)["ready"] = false
	if multiplayer.multiplayer_peer != null:
		multiplayer.multiplayer_peer.refuse_new_connections = false
		_start_lan_beacon()
		_rpc_return_to_lobby.rpc(players)
	else:
		_apply_return_to_lobby_local(players)
	return true


func _apply_return_to_lobby_local(lobby_dict: Dictionary) -> void:
	_is_in_lobby = true
	local_ready = false
	players = lobby_dict.duplicate(true)
	pending_lobby_tab = "lan"
	last_room_preserved_notice = "🟢 LAN Room Preserved — Pick class & Ready Up for the next match!" if GameConfig.ui_language == "en" else "🟢 รักษาห้อง LAN เดิมไว้แล้ว — เลือกคลาสและกดพร้อมเพื่อเริ่มรอบถัดไป!"
	ready_state_changed.emit(players)
	emit_signal("lobby_updated")
	emit_signal("returned_to_lobby")


func set_local_ready(is_ready: bool) -> void:
	local_ready = is_ready
	var my_id := 1
	if is_networked and multiplayer.multiplayer_peer != null:
		my_id = multiplayer.get_unique_id()
	if players.has(my_id) and players[my_id] is Dictionary:
		players[my_id]["ready"] = is_ready
	if AudioManager != null and AudioManager.has_method("play_sfx"):
		AudioManager.play_sfx("lan_ready_chime", -4.0)
	if is_networked and multiplayer.multiplayer_peer != null:
		if multiplayer.is_server():
			_broadcast_lobby()
			return
		elif multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
			_rpc_set_player_ready.rpc_id(1, is_ready)
	ready_state_changed.emit(players)
	emit_signal("lobby_updated")


func are_all_players_ready() -> bool:
	if players.is_empty():
		return false
	for p_raw in players.values():
		if not (p_raw is Dictionary):
			return false
		if not bool((p_raw as Dictionary).get("ready", false)):
			return false
	return true


func get_connection_quality_info() -> Dictionary:
	var is_host_or_offline := (not is_networked) or (multiplayer.multiplayer_peer != null and multiplayer.is_server()) or (multiplayer.multiplayer_peer == null and last_rtt_ms <= 0)
	if is_host_or_offline:
		return {
			"rtt_ms": 0,
			"tier": "excellent",
			"label_th": "🟢 โฮสต์ (0ms)",
			"label_en": "🟢 Host (0ms)",
			"label": GameConfig.tr_ui("lan_ping_host", "🟢 โฮสต์ (0ms)")
		}
	var rtt := clampi(last_rtt_ms, 0, 9999)
	if rtt <= 60:
		return {
			"rtt_ms": rtt,
			"tier": "excellent",
			"label_th": "🟢 ดีเยี่ยม (%dms)" % rtt,
			"label_en": "🟢 Excellent (%dms)" % rtt,
			"label": GameConfig.tr_ui("lan_ping_exc_fmt", "🟢 ดีเยี่ยม (%dms)") % rtt
		}
	if rtt <= 150:
		return {
			"rtt_ms": rtt,
			"tier": "good",
			"label_th": "🟡 ปานกลาง (%dms)" % rtt,
			"label_en": "🟡 Good (%dms)" % rtt,
			"label": GameConfig.tr_ui("lan_ping_good_fmt", "🟡 ปานกลาง (%dms)") % rtt
		}
	return {
		"rtt_ms": rtt,
		"tier": "poor",
		"label_th": "🔴 ช้า (%dms)" % rtt,
		"label_en": "🔴 Poor (%dms)" % rtt,
		"label": GameConfig.tr_ui("lan_ping_poor_fmt", "🔴 ช้า (%dms)") % rtt
	}


func update_local_selection(p_name: String, class_id: String, gender: String = GameConfig.selected_gender, outfit_id: String = GameConfig.selected_outfit, skin_id: String = GameConfig.selected_skin, back_acc_id: String = GameConfig.selected_back_acc, chicken_skin: String = GameConfig.selected_chicken_skin, chicken_hat: String = GameConfig.selected_chicken_hat, headgear_id: String = GameConfig.selected_headgear, mount_skin: String = GameConfig.selected_mount_skin, mount_hair: String = GameConfig.selected_mount_hair, chicken_outfit: String = GameConfig.selected_chicken_outfit, hero_hair_id: String = GameConfig.selected_hero_hair, hero_hair_color_id: String = GameConfig.selected_hero_hair_color, hero_skin_tone_id: String = GameConfig.selected_hero_skin_tone) -> void:
	var valid_hero_hair := String(GameConfig.get_hero_hair_def(hero_hair_id).get("id", "outfit_default"))
	var valid_hero_hair_color := String(GameConfig.get_hero_hair_color_def(hero_hair_color_id).get("id", "outfit_default"))
	var valid_hero_skin_tone := String(GameConfig.get_hero_skin_tone_def(hero_skin_tone_id).get("id", "outfit_default"))
	GameConfig.player_name = p_name
	GameConfig.selected_class = class_id
	GameConfig.selected_gender = gender
	GameConfig.selected_outfit = outfit_id
	GameConfig.selected_skin = skin_id
	GameConfig.selected_back_acc = back_acc_id
	GameConfig.selected_headgear = headgear_id
	GameConfig.selected_hero_hair = valid_hero_hair
	GameConfig.selected_hero_hair_color = valid_hero_hair_color
	GameConfig.selected_hero_skin_tone = valid_hero_skin_tone
	GameConfig.selected_chicken_skin = chicken_skin
	GameConfig.selected_chicken_hat = chicken_hat
	GameConfig.selected_chicken_outfit = chicken_outfit
	GameConfig.selected_mount_skin = mount_skin
	GameConfig.selected_mount_hair = mount_hair
	GameConfig.save_settings()
	if not is_networked or multiplayer.multiplayer_peer == null:
		return
	var my_id := multiplayer.get_unique_id()
	if multiplayer.is_server():
		if players.has(my_id):
			players[my_id]["name"] = p_name
			players[my_id]["class_id"] = class_id
			players[my_id]["gender"] = gender
			players[my_id]["outfit_id"] = outfit_id
			players[my_id]["skin_id"] = skin_id
			players[my_id]["back_acc_id"] = back_acc_id
			players[my_id]["headgear_id"] = headgear_id
			players[my_id]["hero_hair_id"] = valid_hero_hair
			players[my_id]["hero_hair_color_id"] = valid_hero_hair_color
			players[my_id]["hero_skin_tone_id"] = valid_hero_skin_tone
			players[my_id]["chicken_skin"] = chicken_skin
			players[my_id]["chicken_hat"] = chicken_hat
			players[my_id]["chicken_outfit"] = chicken_outfit
			players[my_id]["mount_skin"] = mount_skin
			players[my_id]["mount_hair"] = mount_hair
			_broadcast_lobby()
	else:
		_rpc_register_player.rpc_id(1, p_name, class_id, gender, outfit_id, skin_id, back_acc_id, chicken_skin, chicken_hat, headgear_id, mount_skin, mount_hair, chicken_outfit, valid_hero_hair, valid_hero_hair_color, valid_hero_skin_tone)


func assign_match_teams(mode: String) -> void:
	# Assign team IDs cleanly:
	# - duo_coop with <= 2 human peers: both on Team 1 (Co-op vs Enemy Duo Bots!)
	# - duo_coop with 3-4 human peers: clean 2v2 LAN Squads (first 2 peers Team 1, next 2 peers Team 2!)
	# - duel_1v1 / solo: each peer on their own team (idx + 1)
	var sorted_ids := players.keys()
	sorted_ids.sort()
	for idx in range(sorted_ids.size()):
		var pid: int = sorted_ids[idx]
		if mode == "duo_coop":
			players[pid]["team_id"] = 1 if (sorted_ids.size() <= 2 or idx < 2) else 2
		else:
			players[pid]["team_id"] = idx + 1


func get_unready_player_names() -> Array[String]:
	var unready: Array[String] = []
	var sorted_ids := players.keys()
	sorted_ids.sort()
	for pid in sorted_ids:
		var info: Variant = players[pid]
		if info is Dictionary and not bool((info as Dictionary).get("ready", false)):
			unready.append(String((info as Dictionary).get("name", "Player %d" % int(pid))))
	return unready


func reset_scene_ready_barrier() -> void:
	_scene_ready_peers.clear()


func mark_peer_scene_ready(peer_id: int) -> void:
	if peer_id <= 0:
		return
	_scene_ready_peers[peer_id] = true
	peer_scene_ready.emit(peer_id)


func are_all_human_peers_scene_ready() -> bool:
	if players.is_empty():
		return false
	var human_count := 0
	for pid_raw in players.keys():
		var pid := int(pid_raw)
		var info: Variant = players[pid_raw]
		if info is Dictionary and bool((info as Dictionary).get("is_bot", false)):
			continue
		if pid <= 0:
			continue
		human_count += 1
		if not bool(_scene_ready_peers.get(pid, false)):
			return false
	return human_count > 0


func notify_local_scene_ready() -> void:
	if is_networked and multiplayer.has_multiplayer_peer():
		if multiplayer.is_server():
			mark_peer_scene_ready(1)
		elif multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
			_rpc_notify_scene_ready.rpc_id(1)
	else:
		mark_peer_scene_ready(1)


func start_hosted_match(mode: String, bot_total: int) -> void:
	if not is_networked or not multiplayer.is_server():
		return
	if not get_version_mismatches().is_empty():
		push_warning("LAN match not started: " + get_version_mismatch_text())
		return
	_is_in_lobby = false
	_stop_lan_beacon()
	reset_scene_ready_barrier()
	if multiplayer.multiplayer_peer != null:
		multiplayer.multiplayer_peer.refuse_new_connections = true
	GameConfig.match_mode = mode
	if mode == "duel_1v1" and GameConfig.match_pace == "explore":
		GameConfig.match_pace = "standard"
	GameConfig.bot_count = 0 if mode == "duel_1v1" else bot_total
	GameConfig.world_seed = randi_range(10000, 999999)

	assign_match_teams(mode)

	_rpc_begin_match.rpc(mode, GameConfig.bot_count, GameConfig.world_seed, players, GameConfig.time_of_day, GameConfig.match_pace, GameConfig.bot_difficulty, GameConfig.preferred_drop_zone, GameConfig.sky_drop_entry_enabled, GameConfig.active_realm_modifier)


func _start_lan_beacon() -> void:
	_stop_lan_beacon()
	_udp_broadcaster = PacketPeerUDP.new()
	_udp_broadcaster.set_broadcast_enabled(true)
	_lan_broadcast_accum = 0.0
	_broadcast_lan_beacon()


func _stop_lan_beacon() -> void:
	if _udp_broadcaster != null:
		_udp_broadcaster.close()
		_udp_broadcaster = null
	_lan_broadcast_accum = 0.0


func build_lan_beacon_payload() -> String:
	var local_ips := get_local_lan_ips()
	var adv_ip := String(local_ips[0]) if not local_ips.is_empty() else "127.0.0.1"
	var payload := {
		"magic": LAN_BEACON_MAGIC,
		"ip": adv_ip,
		"host_name": GameConfig.player_name,
		"mode": GameConfig.match_mode,
		"players": clampi(maxi(1, players.size()), 1, MAX_LAN_PLAYERS),
		"max_players": MAX_LAN_PLAYERS,
		"port": _hosted_port,
		"realm_mod": GameConfig.active_realm_modifier if RealmModifierService.is_valid(GameConfig.active_realm_modifier) else "classic"
	}
	return JSON.stringify(payload)


func _broadcast_lan_beacon() -> void:
	if _udp_broadcaster == null:
		return
	var data := build_lan_beacon_payload().to_utf8_buffer()
	if _udp_broadcaster.set_dest_address("255.255.255.255", LAN_DISCOVERY_PORT) == OK:
		_udp_broadcaster.put_packet(data)
	# Also unicast to loopback so same-PC 2-instance testing discovers instantly even on restricted NICs
	if _udp_broadcaster.set_dest_address("127.0.0.1", LAN_DISCOVERY_PORT) == OK:
		_udp_broadcaster.put_packet(data)


func start_lan_discovery(listen_port: int = LAN_DISCOVERY_PORT) -> Error:
	stop_lan_discovery()
	_udp_listener = PacketPeerUDP.new()
	var err := _udp_listener.bind(listen_port, "*")
	if err != OK:
		_udp_listener.close()
		_udp_listener = null
		_lan_discovery_active = false
		return err
	_lan_discovery_active = true
	return OK


func stop_lan_discovery() -> void:
	_lan_discovery_active = false
	if _udp_listener != null:
		_udp_listener.close()
		_udp_listener = null


func ingest_lan_beacon_packet(raw_json: String, sender_ip: String = "") -> bool:
	var parsed: Variant = JSON.parse_string(raw_json)
	if not (parsed is Dictionary):
		return false
	var d := parsed as Dictionary
	if String(d.get("magic", "")) != LAN_BEACON_MAGIC:
		return false
	var adv_ip := String(d.get("ip", "")).strip_edges()
	var host_ip := sender_ip.strip_edges()
	if host_ip.is_empty() or host_ip == "0.0.0.0" or host_ip == "127.0.0.1" or host_ip == "::1":
		host_ip = adv_ip if not adv_ip.is_empty() else (host_ip if not host_ip.is_empty() else "127.0.0.1")
	var host_port := clampi(int(d.get("port", GameConfig.DEFAULT_PORT)), 1024, 65535)
	var host_name := String(d.get("host_name", "LAN Host")).strip_edges().left(24)
	if host_name.is_empty():
		host_name = "LAN Host"
	var host_mode := String(d.get("mode", "duo_coop"))
	var host_players := clampi(int(d.get("players", 1)), 1, MAX_LAN_PLAYERS)
	var host_mod := String(d.get("realm_mod", "classic"))
	if not RealmModifierService.is_valid(host_mod):
		host_mod = "classic"
	var key := "%s:%d" % [host_ip, host_port]
	_discovered_hosts[key] = {
		"ip": host_ip,
		"host_name": host_name,
		"mode": host_mode,
		"players": host_players,
		"port": host_port,
		"realm_mod": host_mod,
		"_last_seen_ms": Time.get_ticks_msec()
	}
	return true


func poll_lan_discovery() -> Array:
	var changed := false
	if _udp_listener != null and _udp_listener.is_bound():
		while _udp_listener.get_available_packet_count() > 0:
			var pkt := _udp_listener.get_packet()
			var sip := _udp_listener.get_packet_ip()
			if ingest_lan_beacon_packet(pkt.get_string_from_utf8(), sip):
				changed = true
	var now_ms := Time.get_ticks_msec()
	var timeout_ms := int(LAN_HOST_TIMEOUT_SEC * 1000.0)
	for k in _discovered_hosts.keys():
		var entry: Dictionary = _discovered_hosts[k]
		if now_ms - int(entry.get("_last_seen_ms", 0)) > timeout_ms:
			_discovered_hosts.erase(k)
			changed = true
	var hosts := get_discovered_lan_hosts()
	if changed:
		lan_hosts_updated.emit(hosts)
	return hosts


func get_discovered_lan_hosts() -> Array:
	var now_ms := Time.get_ticks_msec()
	var timeout_ms := int(LAN_HOST_TIMEOUT_SEC * 1000.0)
	var out: Array = []
	for k in _discovered_hosts.keys():
		var entry: Dictionary = _discovered_hosts[k]
		if now_ms - int(entry.get("_last_seen_ms", 0)) > timeout_ms:
			_discovered_hosts.erase(k)
			continue
		out.append({
			"ip": String(entry["ip"]),
			"host_name": String(entry["host_name"]),
			"mode": String(entry["mode"]),
			"players": int(entry["players"]),
			"port": int(entry["port"]),
			"realm_mod": String(entry.get("realm_mod", "classic"))
		})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var an := String(a.get("host_name", ""))
		var bn := String(b.get("host_name", ""))
		if an != bn:
			return an < bn
		return String(a.get("ip", "")) < String(b.get("ip", ""))
	)
	return out


static func get_ipv4_lan_priority_tier(addr: String) -> int:
	if ":" in addr:
		return 99
	var parts := addr.strip_edges().split(".")
	if parts.size() != 4:
		return 99
	for part in parts:
		if not part.is_valid_int():
			return 99
		var v := int(part)
		if v < 0 or v > 255:
			return 99
	var p0 := int(parts[0])
	var p1 := int(parts[1])
	if p0 == 0 or p0 == 127 or (p0 == 169 and p1 == 254):
		return 99
	if p0 == 192 and p1 == 168:
		return 0
	if p0 == 10:
		return 1
	if p0 == 172 and p1 >= 16 and p1 <= 31:
		return 2
	return 3


static func prioritize_lan_ipv4_list(raw_addrs: PackedStringArray) -> PackedStringArray:
	var ranked: Array[Dictionary] = []
	var seen: Dictionary = {}
	for i in range(raw_addrs.size()):
		var addr := String(raw_addrs[i]).strip_edges()
		if addr.is_empty() or seen.has(addr):
			continue
		var tier := get_ipv4_lan_priority_tier(addr)
		if tier >= 99:
			continue
		seen[addr] = true
		ranked.append({"addr": addr, "tier": tier, "idx": i})
	ranked.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if int(a["tier"]) != int(b["tier"]):
			return int(a["tier"]) < int(b["tier"])
		return int(a["idx"]) < int(b["idx"])
	)
	var out := PackedStringArray()
	for entry in ranked:
		out.append(String(entry["addr"]))
	if out.is_empty():
		out.append("127.0.0.1")
	return out


func get_local_lan_ips() -> PackedStringArray:
	return prioritize_lan_ipv4_list(IP.get_local_addresses())


# A machine that freezes while entering the match (first-run shader compile, slow disk) stops answering ENet for
# several seconds; with ENet's default 5-30 s timeout the host dropped that player and a duo bot took over.
# Tolerate long load hitches. A player who quits normally still leaves at once (ENet sends a disconnect packet).
const PEER_TIMEOUT_LIMIT := 64
const PEER_TIMEOUT_MIN_MS := 45000
const PEER_TIMEOUT_MAX_MS := 90000


func _apply_peer_timeout(peer_id: int) -> void:
	var ep := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if ep == null:
		return
	var pp: ENetPacketPeer = ep.get_peer(peer_id)
	if pp != null:
		pp.set_timeout(PEER_TIMEOUT_LIMIT, PEER_TIMEOUT_MIN_MS, PEER_TIMEOUT_MAX_MS)


func _on_peer_connected(id: int) -> void:
	if multiplayer.is_server():
		_apply_peer_timeout(id)
		var assigned_team := 1 if players.size() < 2 else 2
		players[id] = {
			"name": "Player %d" % id,
			"class_id": "mage",
			"gender": "female",
			"outfit_id": "class_default",
			"skin_id": "sakura_empress",
			"back_acc_id": "seraph_wings",
			"headgear_id": "elven_crown",
			"hero_hair_id": "outfit_default",
			"hero_hair_color_id": "outfit_default",
			"hero_skin_tone_id": "outfit_default",
			"chicken_skin": "sakura_chick",
			"chicken_hat": "wizard",
			"chicken_outfit": "none",
			"mount_skin": "silver_unicorn",
			"mount_hair": "twin_pigtails",
			"team_id": assigned_team,
			"ready": false
		}
		_broadcast_lobby()


func _on_peer_packet(id: int, packet: PackedByteArray) -> void:
	if not is_networked or not multiplayer.is_server() or packet.size() > 64:
		return
	var txt := packet.get_string_from_utf8()
	if not txt.begins_with(VERSION_PACKET_PREFIX):
		return
	_peer_versions[id] = txt.trim_prefix(VERSION_PACKET_PREFIX).strip_edges().left(24)
	if players.has(id) and players[id] is Dictionary:
		players[id]["ver"] = _peer_versions[id]
		_broadcast_lobby()


## Players whose build differs from ours: [{name, ver}] ("" = a build too old to report one).
## Host: every registered peer. Client: only the host matters.
func get_version_mismatches() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not is_networked:
		return out
	var is_client := is_remote_lan_client()
	for pid in players.keys():
		if not (players[pid] is Dictionary) or (is_client and int(pid) != 1):
			continue
		var info: Dictionary = players[pid]
		if not is_client and not info.has("ver"):
			continue  # connected but not registered yet
		var ver := String(info.get("ver", ""))
		if ver != local_version:
			out.append({"name": String(info.get("name", "Player %s" % str(pid))), "ver": ver})
	return out


func get_version_mismatch_text() -> String:
	var bad := get_version_mismatches()
	if bad.is_empty():
		return ""
	var lines: PackedStringArray = []
	for m in bad:
		var v := String(m["ver"])
		lines.append("%s: %s" % [m["name"], v if v != "" else GameConfig.tr_keyed("older version", "รุ่นเก่า")])
	return GameConfig.tr_keyed(
		"⚠️ Game versions differ, so the match can't start. You: %s • %s. Update every machine with the button on the main menu.",
		"⚠️ เวอร์ชันเกมไม่ตรงกัน เริ่มเกมไม่ได้ (คุณ: %s • %s) กดปุ่มอัปเดตที่หน้าเมนูให้ทุกเครื่องเป็นรุ่นเดียวกันก่อน") % [local_version, ", ".join(lines)]


func _on_peer_disconnected(id: int) -> void:
	players.erase(id)
	_peer_versions.erase(id)
	_scene_ready_peers.erase(id)
	if multiplayer.is_server():
		_broadcast_lobby()


func _on_connected_to_server() -> void:
	_apply_peer_timeout(1)
	if multiplayer is SceneMultiplayer:
		(multiplayer as SceneMultiplayer).send_bytes((VERSION_PACKET_PREFIX + local_version).to_utf8_buffer(), 1)  # before register: same reliable channel
	_rpc_register_player.rpc_id(1, GameConfig.player_name, GameConfig.selected_class, GameConfig.selected_gender, GameConfig.selected_outfit, GameConfig.selected_skin, GameConfig.selected_back_acc, GameConfig.selected_chicken_skin, GameConfig.selected_chicken_hat, GameConfig.selected_headgear, GameConfig.selected_mount_skin, GameConfig.selected_mount_hair, GameConfig.selected_chicken_outfit, GameConfig.selected_hero_hair, GameConfig.selected_hero_hair_color, GameConfig.selected_hero_skin_tone)
	emit_signal("connection_succeeded")


func _on_connection_failed() -> void:
	leave_game()
	emit_signal("connection_failed", GameConfig.tr_ui("lan_conn_failed", "ไม่สามารถเชื่อมต่อโฮสต์ได้ (ตรวจสอบ IP / Firewall / Port 7777)"))


func _on_server_disconnected() -> void:
	leave_game()
	emit_signal("server_disconnected")


func broadcast_lobby_settings() -> void:
	synced_lobby_modifier = GameConfig.active_realm_modifier if RealmModifierService.is_valid(GameConfig.active_realm_modifier) else "classic"
	if is_networked and multiplayer.multiplayer_peer != null and multiplayer.is_server():
		_broadcast_lobby()
		if _udp_broadcaster != null:
			_broadcast_lan_beacon()
	else:
		emit_signal("lobby_updated")


func _broadcast_lobby() -> void:
	synced_lobby_modifier = GameConfig.active_realm_modifier if RealmModifierService.is_valid(GameConfig.active_realm_modifier) else "classic"
	_rpc_sync_lobby.rpc(players, synced_lobby_modifier)


@rpc("any_peer", "reliable")
func _rpc_register_player(p_name: String, class_id: String, gender: String = "female", outfit_id: String = "class_default", skin_id: String = "royal_azure", back_acc_id: String = "none", chicken_skin: String = "blue_royal", chicken_hat: String = "crown", headgear_id: String = "none", mount_skin: String = "royal_chestnut", mount_hair: String = "mushroom_braid", chicken_outfit: String = "none", hero_hair_id: String = "outfit_default", hero_hair_color_id: String = "outfit_default", hero_skin_tone_id: String = "outfit_default") -> void:
	if not multiplayer.is_server():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender <= 0:
		sender = 1
	if not GameConfig.CLASSES.has(class_id):
		class_id = "warrior"
	if not GameConfig.SKINS.has(skin_id):
		skin_id = "royal_azure"
	var prev_team := int((players.get(sender, {}) as Dictionary).get("team_id", 1 if players.size() <= 2 else 2))
	players[sender] = {
		"name": p_name.strip_edges().left(18) if not p_name.strip_edges().is_empty() else ("Player %d" % sender),
		"class_id": class_id,
		"gender": "female" if gender == "female" else "male",
		"outfit_id": outfit_id,
		"skin_id": skin_id,
		"back_acc_id": back_acc_id,
		"headgear_id": headgear_id,
		"hero_hair_id": String(GameConfig.get_hero_hair_def(hero_hair_id).get("id", "outfit_default")),
		"hero_hair_color_id": String(GameConfig.get_hero_hair_color_def(hero_hair_color_id).get("id", "outfit_default")),
		"hero_skin_tone_id": String(GameConfig.get_hero_skin_tone_def(hero_skin_tone_id).get("id", "outfit_default")),
		"chicken_skin": chicken_skin if GameConfig.CHICKEN_SKINS.has(chicken_skin) else "blue_royal",
		"chicken_hat": chicken_hat,
		"chicken_outfit": String(GameConfig.get_chicken_outfit_def(chicken_outfit).get("id", "none")),
		"mount_skin": mount_skin if GameConfig.MOUNT_SKINS.has(mount_skin) else "royal_chestnut",
		"mount_hair": mount_hair,
		"team_id": prev_team,
		"ver": String(_peer_versions.get(sender, local_version if sender == 1 else "")),
		"ready": bool((players.get(sender, {}) as Dictionary).get("ready", false))
	}
	_broadcast_lobby()


@rpc("any_peer", "reliable")
func _rpc_set_player_ready(is_ready: bool) -> void:
	if not is_networked or multiplayer.multiplayer_peer == null or not multiplayer.is_server():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender <= 0:
		sender = 1
	if players.has(sender) and players[sender] is Dictionary:
		players[sender]["ready"] = is_ready
		_broadcast_lobby()


@rpc("any_peer", "unreliable_ordered")
func _rpc_rtt_ping(sent_ms: int) -> void:
	if not is_networked or multiplayer.multiplayer_peer == null or not multiplayer.is_server():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender > 0:
		_rpc_rtt_pong.rpc_id(sender, sent_ms)


@rpc("authority", "unreliable_ordered")
func _rpc_rtt_pong(sent_ms: int) -> void:
	last_rtt_ms = clampi(Time.get_ticks_msec() - sent_ms, 0, 9999)
	rtt_ping_updated.emit(last_rtt_ms)


@rpc("authority", "call_local", "reliable")
func _rpc_sync_lobby(lobby_dict: Dictionary, room_mod: String = "") -> void:
	var prev_ready: Dictionary = {}
	for k in players.keys():
		if players[k] is Dictionary:
			prev_ready[k] = bool((players[k] as Dictionary).get("ready", false))
	var any_newly_ready: bool = false
	for k in lobby_dict.keys():
		if lobby_dict[k] is Dictionary:
			var now_r: bool = bool((lobby_dict[k] as Dictionary).get("ready", false))
			if now_r and not bool(prev_ready.get(k, false)):
				any_newly_ready = true
	players = lobby_dict.duplicate(true)
	if not room_mod.is_empty() and RealmModifierService.is_valid(room_mod):
		synced_lobby_modifier = room_mod
		if is_remote_lan_client():
			GameConfig.active_realm_modifier = room_mod
	var my_id := multiplayer.get_unique_id() if (is_networked and multiplayer.multiplayer_peer != null) else 1
	if players.has(my_id) and players[my_id] is Dictionary:
		local_ready = bool((players[my_id] as Dictionary).get("ready", local_ready))
	if any_newly_ready and AudioManager != null:
		AudioManager.play_sfx("lan_peer_ready_chime", -3.0)
	ready_state_changed.emit(players)
	emit_signal("lobby_updated")


@rpc("any_peer", "call_local", "reliable")
func _rpc_notify_scene_ready() -> void:
	if is_networked and multiplayer.has_multiplayer_peer() and not multiplayer.is_server():
		return
	var sender := multiplayer.get_remote_sender_id() if (is_networked and multiplayer.has_multiplayer_peer()) else 1
	if sender <= 0:
		sender = 1
	mark_peer_scene_ready(sender)


@rpc("authority", "call_local", "reliable")
func _rpc_begin_match(mode: String, bots: int, seed_val: int, lobby_dict: Dictionary, tod: String = "morning", pace: String = "standard", bot_diff: String = "normal", pref_drop_zone: String = "random", sky_drop_en: bool = false, realm_mod: String = "classic") -> void:
	_is_in_lobby = false
	_stop_lan_beacon()
	reset_scene_ready_barrier()
	GameConfig.match_mode = mode
	GameConfig.bot_count = bots
	GameConfig.world_seed = seed_val
	GameConfig.time_of_day = tod
	GameConfig.match_pace = pace
	GameConfig.bot_difficulty = bot_diff
	GameConfig.preferred_drop_zone = pref_drop_zone if not pref_drop_zone.is_empty() else "random"
	GameConfig.sky_drop_entry_enabled = sky_drop_en
	GameConfig.active_realm_modifier = realm_mod if RealmModifierService.is_valid(realm_mod) else "classic"
	players = lobby_dict.duplicate(true)
	emit_signal("game_starting")


@rpc("authority", "call_local", "reliable")
func _rpc_return_to_lobby(lobby_dict: Dictionary) -> void:
	_apply_return_to_lobby_local(lobby_dict)
