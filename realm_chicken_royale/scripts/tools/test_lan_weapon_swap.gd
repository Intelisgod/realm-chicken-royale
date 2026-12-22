extends SceneTree
## LAN weapon swap test: HOST + CLIENT processes on 127.0.0.1 (duo co-op). The host drops a Bow next to the
## partner and a Staff next to itself; each presses E (request_interact) on its own pickup. Both sides then report
## what weapon each player holds (model on the hand), whether the old weapon dropped, and the host checks the
## partner's shot reached it as an arrow with the full (unclamped) bow damage.
## Env: RCR_NT_ROLE=host|client, RCR_NT_PORT

var role := ""
var t0 := 0


func _log(s: String) -> void:
	print("WSL[%s %5.1fs] %s" % [role, (Time.get_ticks_msec() - t0) / 1000.0, s])


func _initialize() -> void:
	call_deferred("_run")


func _held(gw: Node, eid: int) -> String:
	var c = gw.combatants.get(eid)
	if c == null:
		return "missing"
	var wa: Node = c._human_node.find_child("WeaponAttachment", true, false) if is_instance_valid(c._human_node) else null
	return "%s%s(model=%s)" % ["starforged " if c.starforged_weapon else "", c.get_weapon_class(), String(wa.get_meta("weapon_path", "")).get_file() if wa != null else "?"]


func _find_pickup(gw: Node, kind_cls: String, near: Vector3) -> Node:
	for p in gw.pickups.values():
		if is_instance_valid(p) and not p.picked_up and p.kind == "weapon" and p.class_id == kind_cls and p.global_position.distance_to(near) < 4.0:
			return p
	return null


func _run() -> void:
	t0 = Time.get_ticks_msec()
	role = OS.get_environment("RCR_NT_ROLE")
	var port := int(OS.get_environment("RCR_NT_PORT")) if OS.has_environment("RCR_NT_PORT") else 7798
	create_timer(150.0).timeout.connect(func(): _log("watchdog"); quit(2))
	await process_frame
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_lanws_%s_tmp.cfg" % role)
	cfg.player_name = "Host" if role == "host" else "Partner"
	cfg.selected_class = "warrior"
	cfg.sky_drop_entry_enabled = false
	cfg.match_pace = "explore"
	var ML: GDScript = load("res://scripts/services/match_loader.gd")
	net.game_starting.connect(func(): ML.transition_to_scene(self, "res://scenes/game_world.tscn", true))
	if role == "host":
		net.host_game(port)
		var w := 0
		while net.players.size() < 2 and w < 600:
			await process_frame
			w += 1
		net.start_hosted_match("duo_coop", 2)
	else:
		await create_timer(1.5).timeout
		net.join_game("127.0.0.1", port)
	var gw: Node = null
	while gw == null:
		await process_frame
		for c in root.get_children():
			if c.has_method("handle_peer_disconnected_authority"):
				gw = c
	await create_timer(4.0).timeout
	var me: int = get_multiplayer().get_unique_id()
	var other := 0
	for pid in net.players.keys():
		if int(pid) != me:
			other = int(pid)
	var lp = gw.local_player
	_log("ready me=%d other=%d my=%s other=%s" % [me, other, _held(gw, me), _held(gw, other)])
	if role == "host":
		var partner = gw.combatants.get(other)
		gw._spawn_pickup_authority(partner.global_position + Vector3(1.0, 0.0, 0.0), "weapon", "hunter", 2, 0)
		gw._spawn_pickup_authority(lp.global_position + Vector3(1.0, 0.0, 0.0), "weapon", "mage", 3, 777)  # LootPickup.STARFORGED_AMOUNT (class names do not compile in --script): must show on both sides
	await create_timer(1.5).timeout
	var my_new := "mage" if role == "host" else "hunter"
	var p: Node = _find_pickup(gw, my_new, lp.global_position)
	_log("my pickup visible=%s" % str(p != null))
	if p != null:
		gw.request_interact(lp.entity_id, p)
	await create_timer(2.0).timeout
	var old_dropped: bool = _find_pickup(gw, "warrior", lp.global_position) != null
	_log("after swap my=%s other=%s old_axe_on_ground=%s" % [_held(gw, me), _held(gw, other), str(old_dropped)])
	if role == "client":
		lp.fire_cd = 0.0
		lp.try_primary_fire(lp.global_position + Vector3(0, 1.4, 40))
		_log("fired")
		await create_timer(3.0).timeout
	else:
		var seen := ""
		var want: float = float(cfg.CLASSES["hunter"]["damage"]) * float(cfg.RARITY_TIERS[2]["mult"])
		var t := 0
		while seen.is_empty() and t < 300:
			await process_frame
			t += 1
			for pr in get_nodes_in_group("projectiles"):
				if int(pr.owner_id) == other:
					seen = "type=%s dmg=%.0f (bow base x Epic = %.0f)" % [pr.proj_type, pr.damage, want]
		_log("partner shot on host: %s" % (seen if not seen.is_empty() else "NONE"))
		await create_timer(6.0).timeout
	_log("final my=%s other=%s" % [_held(gw, me), _held(gw, other)])
	quit(0)
