class_name DuelMatchController
extends RefCounted

# Round 85 (Monolith Decomposition Wave 2):
# Dedicated 1v1 Duel Bo3 Match & Arena Controller extracted cleanly from game_world.gd.
# Operates directly against `world` (GameWorld) state so all RPCs, HUD bindings, and
# external callers maintain 100% API parity while cutting ~430+ LOC from game_world.gd.

const DUEL_SCENE_READY_TIMEOUT: float = 4.5

var world: Node = null
var _last_round_winner_team: int = 0
var waiting_for_scene_ready: bool = false
var _scene_ready_timeout: float = 0.0


func _init(w: Node) -> void:
	world = w


func _l(en: String, th: String) -> String:
	return th if GameConfig.ui_language == "th" else en


func spawn_duel_crystal(broadcast_rpc: bool = true) -> Node3D:
	if is_instance_valid(world.duel_crystal_node):
		world.duel_crystal_node.queue_free()
		world.duel_crystal_node = null
	var cy: float = TerrainMath.get_height(0.0, 0.0)
	var holder := Node3D.new()
	holder.name = "DuelConvergenceCrystal"
	holder.position = Vector3(0.0, cy + 1.45, 0.0)
	world.add_child(holder)

	var core := MeshInstance3D.new()
	core.name = "CrystalPrism"
	var prism := PrismMesh.new()
	prism.size = Vector3(0.92, 1.45, 0.92)
	var cmat := StandardMaterial3D.new()
	cmat.albedo_color = Color(0.54, 0.96, 1.0)
	cmat.emission_enabled = true
	cmat.emission = Color(1.0, 0.86, 0.36)
	cmat.emission_energy_multiplier = 2.8
	cmat.roughness = 0.14
	cmat.metallic = 0.28
	prism.material = cmat
	core.mesh = prism
	holder.add_child(core)

	var halo := MeshInstance3D.new()
	halo.name = "CrystalHalo"
	var ring := TorusMesh.new()
	ring.inner_radius = 1.05
	ring.outer_radius = 1.24
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color(1.0, 0.88, 0.36, 0.86)
	rmat.emission_enabled = true
	rmat.emission = Color(1.0, 0.86, 0.32)
	rmat.emission_energy_multiplier = 2.4
	rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring.material = rmat
	halo.mesh = ring
	halo.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	holder.add_child(halo)

	var lgt := OmniLight3D.new()
	lgt.light_color = Color(1.0, 0.90, 0.44)
	lgt.light_energy = 3.2
	lgt.omni_range = 12.0
	holder.add_child(lgt)

	world.duel_crystal_node = holder
	world._duel_crystal_active = true
	AudioManager.play_sfx_3d("duel_crystal_spawn", holder.position, -2.5)
	world.spawn_aoe_ring(Vector3(0.0, cy + 0.18, 0.0), Color(1.0, 0.88, 0.36), 4.6)
	if broadcast_rpc and NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_sync_duel_crystal.rpc(true, 0)
	return holder


func clear_duel_crystal_authority() -> void:
	world._duel_crystal_active = false
	if is_instance_valid(world.duel_crystal_node):
		world.duel_crystal_node.queue_free()
	world.duel_crystal_node = null
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_sync_duel_crystal.rpc(false, 0)


func update_duel_crystal(delta: float) -> void:
	if not world._duel_crystal_active or not is_instance_valid(world.duel_crystal_node):
		return
	var t: float = Time.get_ticks_msec() * 0.001
	var cy: float = TerrainMath.get_height(0.0, 0.0)
	world.duel_crystal_node.position.y = cy + 1.45 + sin(t * 2.8) * 0.22
	world.duel_crystal_node.rotate_y(delta * 1.45)
	var is_host: bool = (not NetworkManager.is_networked) or world.multiplayer.is_server()
	if not is_host:
		return
	for c in world.combatants.values():
		if is_instance_valid(c) and (c.life_state == Combatant.LifeState.HUMAN or c.life_state == Combatant.LifeState.MOUNTED):
			if Vector2(c.global_position.x, c.global_position.z).length() <= 2.6:
				try_claim_duel_crystal(c)
				return


func try_claim_duel_crystal(claimer: Combatant) -> bool:
	if not world._duel_crystal_active or not is_instance_valid(claimer) or claimer.life_state == Combatant.LifeState.ELIMINATED:
		return false
	world._duel_crystal_active = false
	var cpos: Vector3 = world.duel_crystal_node.global_position if is_instance_valid(world.duel_crystal_node) else claimer.global_position + Vector3(0.0, 1.2, 0.0)
	if is_instance_valid(world.duel_crystal_node):
		world.duel_crystal_node.queue_free()
		world.duel_crystal_node = null
	claimer.hp = minf(claimer.max_hp, claimer.hp + 250.0)
	claimer.armor = minf(claimer.max_armor, claimer.armor + 300.0)
	claimer._speed_boost_timer = maxf(claimer._speed_boost_timer, 6.0)
	claimer.sync_inventory_now()
	AudioManager.play_sfx_3d("duel_crystal_claim", cpos, -1.5)
	world.spawn_vfx_burst_all(cpos, Color(1.0, 0.90, 0.38), 2.4)
	world.spawn_aoe_ring_all(Vector3(cpos.x, TerrainMath.get_height(cpos.x, cpos.z) + 0.18, cpos.z), Color(0.45, 0.95, 1.0), 5.2)
	world._push_feed_all(_l("💎 %s claimed the Duel Crystal! (+300 Armor • +250 HP • Haste 6s)", "💎 %s ยึดคริสตัลกลางสนามดวล! (+300 เกราะ • +250 HP • วิ่งไว 6 วิ)") % claimer.display_name)
	if world.local_player != null and claimer.entity_id == world.local_player.entity_id and world.hud != null and world.hud.has_method("push_combat_popup"):
		world.hud.call("push_combat_popup", _l("💎 Duel Crystal Claimed! (+300 Armor / +250 HP)", "💎 ยึดคริสตัลดวลสำเร็จ! (+300 เกราะ / +250 HP)"), Color(0.48, 0.96, 1.0))
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_sync_duel_crystal.rpc(false, claimer.entity_id)
	return true


func get_duel_scoreboard_info() -> Dictionary:
	var s1: int = int(world.duel_scores.get(1, 0))
	var s2: int = int(world.duel_scores.get(2, 0))
	var p1_name: String = world.local_player.display_name if is_instance_valid(world.local_player) else GameConfig.player_name
	var p2_name: String = "Rival"
	for c_raw in world.combatants.values():
		var c := c_raw as Combatant
		if not is_instance_valid(c):
			continue
		if c.team_id == 1:
			p1_name = c.display_name
		elif c.team_id == 2 or (c.team_id != 1 and p2_name == "Rival"):
			p2_name = c.display_name
	var is_mp: bool = (s1 >= world.duel_wins_to_claim - 1 or s2 >= world.duel_wins_to_claim - 1)
	var crys_dist_m: int = 0
	if world._duel_crystal_active and is_instance_valid(world.local_player):
		var c_pos: Vector3 = (world.duel_crystal_node as Node3D).global_position if is_instance_valid(world.duel_crystal_node) else Vector3.ZERO
		crys_dist_m = int(round(Vector2(world.local_player.global_position.x - c_pos.x, world.local_player.global_position.z - c_pos.z).length()))
	return {
		"active": (GameConfig.match_mode == "duel_1v1"),
		"round": world.duel_round,
		"wins_to_claim": world.duel_wins_to_claim,
		"p1_name": p1_name,
		"p1_score": s1,
		"p2_name": p2_name,
		"p2_score": s2,
		"is_match_point": is_mp,
		"overdrive": world.is_duel_overdrive,
		"crystal_active": world._duel_crystal_active,
		"crystal_dist_m": crys_dist_m,
		"countdown": world.duel_countdown_timer,
		"countdown_locked": is_duel_countdown_locked(),
		"loadout_tier": world.duel_round_loadout_label
	}


func is_duel_countdown_locked() -> bool:
	return GameConfig.match_mode == "duel_1v1" and (waiting_for_scene_ready or world.duel_countdown_timer > 0.0) and not world.match_ended


func begin_duel_scene_ready_barrier() -> bool:
	if GameConfig.match_mode == "duel_1v1" and NetworkManager.is_networked and NetworkManager.players.size() >= 2:
		waiting_for_scene_ready = true
		_scene_ready_timeout = DUEL_SCENE_READY_TIMEOUT
		NetworkManager.notify_local_scene_ready()
		return true
	waiting_for_scene_ready = false
	_scene_ready_timeout = 0.0
	return false


func tick_scene_ready_barrier(delta: float) -> bool:
	if not waiting_for_scene_ready:
		return false
	if world != null and world.match_ended:
		waiting_for_scene_ready = false
		_scene_ready_timeout = 0.0
		return false
	_scene_ready_timeout = maxf(0.0, _scene_ready_timeout - maxf(0.0, delta))
	if NetworkManager.are_all_human_peers_scene_ready() or _scene_ready_timeout <= 0.0:
		waiting_for_scene_ready = false
		_scene_ready_timeout = 0.0
		start_duel_round_countdown_authority(3.0)
		return true
	return false


func on_peer_disconnected_during_barrier(peer_id: int) -> void:
	NetworkManager._scene_ready_peers.erase(peer_id)
	if not waiting_for_scene_ready:
		return
	var remaining_humans := 0
	for pid_raw in NetworkManager.players.keys():
		var pid := int(pid_raw)
		if pid <= 0 or pid == peer_id:
			continue
		var info: Variant = NetworkManager.players[pid_raw]
		if info is Dictionary and bool((info as Dictionary).get("is_bot", false)):
			continue
		remaining_humans += 1
	var remaining_combatants := 0
	if world != null and "combatants" in world:
		for cid_raw in world.combatants.keys():
			if int(cid_raw) == peer_id:
				continue
			var c: Variant = world.combatants[cid_raw]
			if is_instance_valid(c) and c.life_state != Combatant.LifeState.ELIMINATED:
				remaining_combatants += 1
	if remaining_humans <= 1 or NetworkManager.are_all_human_peers_scene_ready():
		waiting_for_scene_ready = false
		_scene_ready_timeout = 0.0
		if remaining_combatants >= 2 and world != null and not world.match_ended:
			start_duel_round_countdown_authority(3.0)
		elif world != null and not world.match_ended and world.has_method("_check_match_end_authority"):
			world.call("_check_match_end_authority")


func sync_duel_round_history(round_hist: Array) -> void:
	if world == null or not ("duel_round_history" in world):
		return
	world.duel_round_history.clear()
	for item in round_hist:
		if item is Dictionary:
			world.duel_round_history.append((item as Dictionary).duplicate(true))


func get_duel_round_rarity(round_num: int) -> int:
	if round_num <= 1:
		return 1 # Rare
	elif round_num == 2:
		return 2 # Epic
	return 3 # Legendary


func apply_duel_round_loadout(c: Combatant, round_num: int) -> void:
	if not is_instance_valid(c):
		return
	var r_idx: int = get_duel_round_rarity(round_num)
	world.duel_round_loadout_label = String(GameConfig.RARITY_TIERS[clampi(r_idx, 0, GameConfig.RARITY_TIERS.size() - 1)]["name"])
	# Round 88 P0 Fix: Restore pure base class max_hp/max_armor, clear crouch capsule & mastery timers (zero R1 Perk snowball!)
	if c.is_crouching:
		c.set_crouching(false)
	c._apply_class_stats()
	c.set_weapon_class("")  # every round starts with the class's own weapon
	c.weapon_rarity = r_idx
	c.ability_rarity = r_idx
	# Round 82+88: Clean equalized round reset (zero R1->R2/R3 gear/perk/sink snowball!)
	c.shards = 50
	c.overcharge = 50.0
	if "overcharge_pct" in c:
		c.set("overcharge_pct", 50.0)
	c.hp = c.max_hp
	c.armor = c.max_armor
	c.hp_potions = 2
	c.armor_potions = 2
	c.active_perks.clear()
	c.perk_points = 0
	c.starforged_weapon = false
	c.frost_wyrm_blessing = false
	c.scroll_ascension_level = 0
	c.rune_overclock_stacks = 0
	c.overshield_hp = 0.0
	c.max_overshield_hp = 0.0
	c.storm_ward_timer = 0.0
	if c.active_scroll_id.is_empty():
		c.apply_spirit_scroll(world.get_class_recommended_scroll(c.class_id))
	if c.rune_id.is_empty():
		var rkeys: Array = GameConfig.RUNES.keys()
		if not rkeys.is_empty():
			c.rune_id = String(rkeys[posmod(round_num + c.entity_id, rkeys.size())])
	c._refresh_weapon_glow()
	c.sync_inventory_now()
	if c.has_method("sync_perks_to_clients"):
		c.sync_perks_to_clients()
	if NetworkManager.is_networked and world.multiplayer.is_server():
		c._rpc_sync_storm_ward.rpc(0.0, 0.0, 0.0)
		c._rpc_sync_r60_buffs.rpc(false, false, 0.0)


func start_duel_round_countdown_authority(seconds: float = 3.0) -> void:
	if GameConfig.match_mode != "duel_1v1" or world.match_ended:
		return
	var r_idx: int = get_duel_round_rarity(world.duel_round)
	world.duel_round_loadout_label = String(GameConfig.RARITY_TIERS[clampi(r_idx, 0, GameConfig.RARITY_TIERS.size() - 1)]["name"])
	world.duel_countdown_timer = maxf(0.0, seconds)
	world._duel_countdown_last_sec = int(ceilf(world.duel_countdown_timer))
	var ds1_cd: int = int(world.duel_scores.get(1, 0))
	var ds2_cd: int = int(world.duel_scores.get(2, 0))
	var is_mp_cd: bool = (ds1_cd >= world.duel_wins_to_claim - 1 or ds2_cd >= world.duel_wins_to_claim - 1)
	AudioManager.play_sfx("duel_match_point_drum" if is_mp_cd else "duel_round_countdown_beep", -2.2)
	if world.hud != null and world.hud.has_method("show_duel_banner"):
		world.hud.call("show_duel_banner", "⚔️ 1v1 DUEL — ROUND %d (%s)" % [world.duel_round, world.duel_round_loadout_label], _l("Starting in %.0fs • Swap class/rune before the round begins!", "นับถอยหลัง %.0f วิ • สลับคลาส/รูนได้ก่อนเริ่มยก!") % ceilf(seconds))
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_duel_countdown.rpc(world.duel_countdown_timer, world.duel_round, r_idx)


func request_duel_between_round_swap(actor: Combatant, new_class_id: String = "", new_rune_id: String = "") -> bool:
	if not is_instance_valid(actor) or GameConfig.match_mode != "duel_1v1" or not is_duel_countdown_locked():
		return false
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		world._rpc_request_duel_swap.rpc_id(1, actor.entity_id, new_class_id, new_rune_id)
		return true
	return apply_duel_between_round_swap_authority(actor, new_class_id, new_rune_id)


func apply_duel_between_round_swap_authority(actor: Combatant, new_class_id: String, new_rune_id: String) -> bool:
	if not is_instance_valid(actor):
		return false
	var changed := false
	if not new_class_id.is_empty() and GameConfig.CLASSES.has(new_class_id) and actor.class_id != new_class_id:
		if actor.switch_class_live(new_class_id):
			actor.apply_spirit_scroll(world.get_class_recommended_scroll(new_class_id))
			changed = true
	if not new_rune_id.is_empty() and GameConfig.RUNES.has(new_rune_id) and actor.rune_id != new_rune_id:
		actor.rune_id = new_rune_id
		changed = true
	if changed:
		# Round 129 (P4-C2): Sync class/rune swap to LAN Clients BEFORE apply_duel_round_loadout()
		# so Client switch_class_live() runs first, then receives authoritative 100% HP/Armor sync!
		if NetworkManager.is_networked and world.multiplayer.is_server():
			world._rpc_sync_duel_swap.rpc(actor.entity_id, actor.class_id, actor.rune_id)
		apply_duel_round_loadout(actor, world.duel_round)
		AudioManager.play_sfx("lan_peer_ready_chime", -3.0)
		if world.hud != null:
			world.hud.refresh_world_status()
	return changed


func pick_duel_counter_loadout(loser_class: String, winner_class: String, difficulty: String) -> Dictionary:
	if difficulty in ["chill", "easy"]:
		return {"class_id": loser_class, "rune_id": "", "adapted": false}
	const COUNTER_RUNE := {
		"warrior": "frost_nova",
		"mage": "shield_ward",
		"assassin": "shield_ward",
		"hunter": "gale_wind_surge",
	}
	const COUNTER_CLASS := {
		"warrior": "mage",
		"mage": "assassin",
		"assassin": "warrior",
		"hunter": "assassin",
	}
	var next_cls: String = loser_class
	if difficulty in ["veteran", "hard"]:
		var cand_cls: String = String(COUNTER_CLASS.get(winner_class, loser_class))
		if GameConfig.CLASSES.has(cand_cls):
			next_cls = cand_cls
	var cand_rune: String = String(COUNTER_RUNE.get(winner_class, "shield_ward"))
	if not GameConfig.RUNES.has(cand_rune):
		cand_rune = "shield_ward"
	return {
		"class_id": next_cls,
		"rune_id": cand_rune,
		"adapted": (next_cls != loser_class) or (not cand_rune.is_empty()),
	}


func start_next_duel_round_authority(round_winner_team: int, round_winner_name: String) -> void:
	if world._duel_reset_pending:
		return
	world._duel_reset_pending = true
	_last_round_winner_team = round_winner_team
	world.duel_round += 1
	var s1: int = int(world.duel_scores.get(1, 0))
	var s2: int = int(world.duel_scores.get(2, 0))
	var is_mp: bool = (s1 >= world.duel_wins_to_claim - 1 or s2 >= world.duel_wins_to_claim - 1)
	var sub: String = (_l("⚔️ Mutual KO Draw! (Score %d - %d) • Starting Round %d!", "⚔️ น็อกพร้อมกัน เสมอ! (คะแนน %d - %d) • เริ่ม Round %d!") % [s1, s2, world.duel_round]) if round_winner_team == 0 else (_l("%s wins the round! (Score %d - %d) • Starting Round %d!", "%s ชนะรอบนี้! (คะแนน %d - %d) • เริ่ม Round %d!") % [round_winner_name, s1, s2, world.duel_round])
	notify_duel_round_local(world.duel_round, world.duel_scores.duplicate(), sub)
	if is_mp:
		AudioManager.play_sfx("duel_match_point_horn", -2.0)
	if NetworkManager.is_networked and world.multiplayer.is_server():
		if world.get_method_argument_count(&"_rpc_duel_round_update") >= 4:
			world._rpc_duel_round_update.rpc(world.duel_round, world.duel_scores.duplicate(), sub, world.duel_round_history.duplicate(true))
		else:
			world._rpc_duel_round_update.rpc(world.duel_round, world.duel_scores.duplicate(), sub)
	if DisplayServer.get_name() == "headless":
		reset_duel_arena_authority()
	else:
		var tw: Tween = world.create_tween()
		tw.tween_interval(2.0)
		tw.tween_callback(world._reset_duel_arena_authority)


func reset_duel_arena_props_local(storm_seed: int) -> void:
	# Round 88: Purge any in-flight projectiles from the previous round so they never hit during countdown!
	for ch_raw in world.get_children():
		if ch_raw is Projectile and is_instance_valid(ch_raw):
			(ch_raw as Node).queue_free()
	for pk_id in world.pickups.keys():
		var pk_node: Variant = world.pickups[pk_id]
		if pk_node is Node and is_instance_valid(pk_node):
			(pk_node as Node).queue_free()
	world.pickups.clear()
	for cf_raw in world.active_campfires:
		if cf_raw is Node and is_instance_valid(cf_raw):
			(cf_raw as Node).queue_free()
	world.active_campfires.clear()
	for fa_raw in world.active_field_anvils:
		if fa_raw is Node and is_instance_valid(fa_raw):
			(fa_raw as Node).queue_free()
	world.active_field_anvils.clear()
	if world.world_builder != null:
		if "chests" in world.world_builder:
			for ch_raw in world.world_builder.chests:
				if ch_raw is LootChest and is_instance_valid(ch_raw):
					(ch_raw as LootChest).reset_chest()
		if "mana_barrels" in world.world_builder:
			for mb_raw in world.world_builder.mana_barrels:
				var mb := mb_raw as ManaBarrel
				if is_instance_valid(mb):
					mb.reset_barrel()
		if "tactical_props" in world.world_builder:
			for tp_raw in world.world_builder.tactical_props:
				if tp_raw is TacticalProp and is_instance_valid(tp_raw) and (tp_raw as TacticalProp).has_method("reset_prop"):
					(tp_raw as TacticalProp).call("reset_prop")
	if world.storm_zone != null:
		world.storm_zone.init_storm(storm_seed, true)
	AudioManager.play_sfx("duel_round_reset_gong", -2.5)


func reset_duel_arena_authority() -> void:
	world._duel_reset_pending = false
	world.is_duel_overdrive = false
	world._duel_round_elapsed = 0.0
	clear_duel_crystal_authority()
	world._night_market_cds.clear()
	world._sky_lantern_cds.clear()
	world.sky_lantern_revealed_enemies.clear()
	world._sky_ring_cds.clear()
	world._wishing_well_cds.clear()
	if world.match_ended:
		return
	var is_duel_mode: bool = (GameConfig.match_mode == "duel_1v1")
	var next_storm_seed: int = GameConfig.world_seed + world.duel_round * 17
	if is_duel_mode:
		if NetworkManager.is_networked and world.multiplayer.is_server():
			for pk_id in world.pickups.keys():
				world._rpc_remove_pickup.rpc(int(pk_id))
		reset_duel_arena_props_local(next_storm_seed)
		if NetworkManager.is_networked and world.multiplayer.is_server():
			world._rpc_reset_duel_arena.rpc(next_storm_seed)
	var peer_ids: Array = world.combatants.keys()
	peer_ids.sort()
	var idx := 0
	var rune_keys: Array = GameConfig.RUNES.keys()
	for cid in peer_ids:
		var c: Combatant = world.combatants[cid]
		if not is_instance_valid(c):
			continue
		var side: float = -1.0 if idx == 0 else 1.0
		var sx: float = side * 34.0
		var sz: float = side * 12.0
		var spawn_pos := Vector3(sx, TerrainMath.get_height(sx, sz) + 0.6, sz)
		c.global_position = spawn_pos
		c.velocity = Vector3.ZERO
		c.life_state = Combatant.LifeState.HUMAN
		c.cluck_count = 0
		c.fire_cd = 0.0
		c.move_ab_cd = 0.0
		c.combat_ab_cd = 0.0
		c.rune_cd = 0.0
		c.tactical_f_cd = 0.0
		c.tactical_slide_cd = 0.0
		c.tactical_slide_timer = 0.0
		c.is_sliding_downhill = false
		c.forge_ember_rush_timer = 0.0
		c.forge_ember_rush_pyro_ready = false
		c.primed_element = ""
		c.primed_element_timer = 0.0
		c._elemental_reaction_cd = 0.0
		c.empowered_strike_timer = 0.0
		c.empowered_strike_element = ""
		c.empowered_strike_source = ""
		c.empowered_counter_timer = 0.0
		c.mount_vault_empowered_timer = 0.0
		c.smoke_veil_timer = 0.0
		c.scout_flare_timer = 0.0
		c.shield_bash_timer = 0.0
		c.shield_ward_timer = 0.0
		c.frost_slow_timer = 0.0
		c.custom_slow_timer = 0.0
		c.custom_slow_mult = 1.0
		c._clear_campfire_feast_bonus()
		c.clear_sun_sphinx_blessing_authority()
		c.clear_duo_resonance_authority(true)
		c.clear_festival_vigor_authority()
		c.reset_kill_streak_authority()
		c.sky_ambush_timer = 0.0
		c.sky_ring_combo = 0
		c.sky_ring_combo_timer = 0.0
		c._was_gliding_prev = false
		c.fishing_speed_surge_timer = 0.0
		c.gale_rune_surge_timer = 0.0
		if c.is_fishing:
			c.cancel_fishing(true)
		c.overcharge_buff_timer = 0.0
		c.power_charge = 0
		c.arcane_flow_stacks = 0
		c.ambush_primed = false
		c._scroll_burn_timer = 0.0
		c._scroll_burn_tick = 0.0
		c._scroll_burn_attacker = 0
		if "island_blessing_id" in c:
			c.set("island_blessing_id", "")
		if "island_blessing_timer" in c:
			c.set("island_blessing_timer", 0.0)
		if "potion_channel_left" in c:
			c.set("potion_channel_left", 0.0)
		if "potion_use_cd" in c:
			c.set("potion_use_cd", 0.0)
		if "mount_channel_left" in c:
			c.set("mount_channel_left", 0.0)
		if "remount_combat_cd" in c:
			c.set("remount_combat_cd", 0.0)
		if "chicken_iframe_timer" in c:
			c.set("chicken_iframe_timer", 0.0)
		if "shrine_channel_left" in c:
			c.set("shrine_channel_left", 0.0)
		if "shrine_channel_label" in c:
			c.set("shrine_channel_label", "")
		c.blessing_timer = 0.0
		c.gale_haste_timer = 0.0
		c.pollen_aura_timer = 0.0
		c.clockwork_scout_timer = 0.0
		c.lunar_gravity_timer = 0.0
		c.moonbeam_revive_timer = 0.0
		c.marsh_mist_timer = 0.0
		c.paper_plane_sight_timer = 0.0
		c.frost_aegis_timer = 0.0
		c.mirage_haste_timer = 0.0
		c._tempo_stride_shave_icd = 0.0
		c._move_shave_budget = Combatant.MOVE_CD_SHAVE_WINDOW_CAP
		c.chicken_timer = 0.0
		c._last_attacker_id = -1
		world._active_shrine_channels.erase(c.entity_id)
		if is_duel_mode and c.is_bot and world.duel_round >= 2 and _last_round_winner_team > 0 and c.team_id != _last_round_winner_team:
			var win_cls := ""
			for wc_raw in world.combatants.values():
				var wc := wc_raw as Combatant
				if is_instance_valid(wc) and wc.team_id == _last_round_winner_team:
					win_cls = wc.class_id
					break
			var adapt: Dictionary = pick_duel_counter_loadout(c.class_id, win_cls, GameConfig.bot_difficulty)
			if bool(adapt.get("adapted", false)):
				var a_cls: String = String(adapt.get("class_id", c.class_id))
				var a_rune: String = String(adapt.get("rune_id", ""))
				var did_adapt := false
				if a_cls != c.class_id and GameConfig.CLASSES.has(a_cls):
					if c.switch_class_live(a_cls):
						c.apply_spirit_scroll(world.get_class_recommended_scroll(a_cls))
						did_adapt = true
				if not a_rune.is_empty() and GameConfig.RUNES.has(a_rune) and c.rune_id != a_rune:
					c.rune_id = a_rune
					did_adapt = true
				if did_adapt:
					var cls_disp: String = String(GameConfig.CLASSES[c.class_id]["title"])
					var rune_def: Dictionary = GameConfig.RUNES.get(c.rune_id, {})
					var rune_disp: String = _l(String(rune_def.get("name", c.rune_id)), String(rune_def.get("thai", c.rune_id)))
					world._push_feed_all(_l("🧠 Rival %s adapted for Round %d (%s • %s)!", "🧠 คู่ปรับ %s ปรับแผนรับมือ Round %d (%s • %s)!") % [c.display_name, world.duel_round, cls_disp, rune_disp])
					if NetworkManager.is_networked and world.multiplayer.is_server():
						world._rpc_sync_duel_swap.rpc(c.entity_id, c.class_id, c.rune_id)
		if c.rune_id.is_empty() and not rune_keys.is_empty():
			c.rune_id = String(rune_keys[(world.duel_round + idx) % rune_keys.size()])
		if is_duel_mode:
			apply_duel_round_loadout(c, world.duel_round)
		else:
			c.hp = c.max_hp
			c.armor = minf(c.max_armor, c.max_armor * 0.5 + GameConfig.get_realm_modifier_float("start_armor_bonus", 0.0))
			c.overcharge = 0.0
			if "overcharge_pct" in c:
				c.set("overcharge_pct", 0.0)
			c.hp_potions = clampi(maxi(1, c.hp_potions), 1, 5)
			c.armor_potions = clampi(maxi(1, c.armor_potions), 1, 5)
		c._refresh_state_visuals()
		c.sync_inventory_now()
		if c.has_method("sync_meta_state_to_clients"):
			c.call("sync_meta_state_to_clients")
		if NetworkManager.is_networked:
			c._rpc_resurrect_teleport.rpc(spawn_pos)
			c._rpc_sync_life_state.rpc(c.life_state, c.hp, c.armor, c.chicken_hp, c.chicken_timer, c.cluck_count)
		idx += 1
	if not is_duel_mode:
		if world.storm_zone != null:
			world.storm_zone.init_storm(next_storm_seed, true)
		if world.world_builder != null:
			for mb_raw in world.world_builder.mana_barrels:
				var mb := mb_raw as ManaBarrel
				if is_instance_valid(mb):
					mb.reset_barrel()
	if is_duel_mode:
		start_duel_round_countdown_authority(3.0)


func activate_duel_overdrive_authority() -> void:
	if world.is_duel_overdrive or world.match_ended:
		return
	world.is_duel_overdrive = true
	activate_duel_overdrive_local()
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_duel_overdrive.rpc()


func activate_duel_overdrive_local() -> void:
	world.is_duel_overdrive = true
	AudioManager.play_sfx("overdrive_horn", -2.0)
	for c in world.combatants.values():
		if is_instance_valid(c) and c.life_state != Combatant.LifeState.ELIMINATED:
			world.spawn_aoe_ring(c.global_position + Vector3(0.0, 0.2, 0.0), Color(1.0, 0.78, 0.16), 3.6)
			world.spawn_vfx_burst(c.global_position + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.84, 0.22), 1.6)
	if world.hud != null:
		if world.hud.has_method("show_duel_banner"):
			world.hud.call("show_duel_banner", "⚡ SUDDEN DEATH OVERDRIVE!", _l("+35% All Damage & Power Crystal spawned in the arena!", "+35% ดาเมจทั้งหมด & คริสตัลพลังเกิดกลางสนาม!"))
		world.hud.push_kill_feed(_l("⚡ DUEL OVERDRIVE ACTIVE! (+35% DMG & Center Power Crystal)", "⚡ DUEL OVERDRIVE เปิดใช้งาน! (+35% DMG & คริสตัลพลังกลางสนาม)"), Color(1.0, 0.82, 0.22))
		world.hud.refresh_world_status()
	# Round 88: Avoid duplicate _rpc_sync_duel_crystal when _rpc_duel_overdrive already invokes activate_duel_overdrive_local on Clients!
	spawn_duel_crystal(false)


func notify_duel_round_local(next_round: int, scores_dict: Dictionary, sub_msg: String, round_hist: Array = []) -> void:
	world.duel_round = next_round
	world.duel_scores = scores_dict
	if not round_hist.is_empty():
		sync_duel_round_history(round_hist)
	AudioManager.play_sfx("match_start", -3.5)
	if world.hud != null:
		if world.hud.has_method("show_duel_banner"):
			world.hud.call("show_duel_banner", "⚔️ 1v1 DUEL — ROUND %d" % world.duel_round, sub_msg)
		world.hud.push_kill_feed("⚔️ %s" % sub_msg, Color(1.0, 0.78, 0.24))
		world.hud.refresh_world_status()
