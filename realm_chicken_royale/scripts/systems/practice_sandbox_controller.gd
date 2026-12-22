class_name PracticeSandboxController
extends RefCounted

# Round 98 (Monolith Micro-Diet Wave 3):
# Dedicated Practice Sandbox & Training Range DPS orchestration controller extracted
# from game_world.gd to reduce core monolith size while preserving 100% API parity.
# Pure RefCounted helper — zero network annotations; host/explore callers route here.

const SPARRING_BOT_ID: int = 888
const SPARRING_TEAM_ID: int = 88

var world: Node = null


func _init(w: Node) -> void:
	world = w


func can_use_practice_sandbox() -> bool:
	if world == null:
		return false
	if world.match_ended or GameConfig.match_pace != "explore" or GameConfig.match_mode == "duel_1v1":
		return false
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		return false
	return is_instance_valid(world.local_player) and world.local_player.life_state != Combatant.LifeState.ELIMINATED


func sandbox_switch_player_class(new_class_id: String) -> bool:
	if not can_use_practice_sandbox():
		return false
	return world.local_player.switch_class_live(new_class_id)


func sandbox_cycle_player_weapon_tier() -> Dictionary:
	if not can_use_practice_sandbox():
		return {}
	return world.local_player.sandbox_cycle_weapon_tier()


func sandbox_refill_power() -> bool:
	if not can_use_practice_sandbox():
		return false
	var lp: Combatant = world.local_player
	lp.hp = lp.max_hp
	lp.armor = lp.max_armor
	lp.overcharge = Combatant.OVERCHARGE_MAX
	lp.fire_cd = 0.0
	lp.move_ab_cd = 0.0
	lp.combat_ab_cd = 0.0
	lp.tactical_f_cd = 0.0
	lp.rune_cd = 0.0
	lp.potion_use_cd = 0.0
	lp.remount_combat_cd = 0.0
	lp.shards = mini(9999, lp.shards + 500)
	AudioManager.play_sfx("sandbox_power_refill", -3.0)
	lp.sync_inventory_now()
	return true


func sandbox_cycle_time_of_day() -> String:
	if world == null or world.match_ended or GameConfig.match_pace != "explore" or GameConfig.match_mode == "duel_1v1":
		return GameConfig.time_of_day
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		return GameConfig.time_of_day
	var tod_cycle: Array = world.SANDBOX_TOD_CYCLE
	var cur_idx: int = tod_cycle.find(GameConfig.time_of_day)
	var next_tod: String = String(tod_cycle[(cur_idx + 1) % tod_cycle.size()]) if cur_idx >= 0 else "morning"
	GameConfig.time_of_day = next_tod
	if world.world_builder != null and world.world_builder.has_method("apply_time_of_day_live"):
		world.world_builder.call("apply_time_of_day_live", next_tod, 2.5)
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_sync_weather_state.rpc(world.current_weather_id, next_tod)
	if world.hud != null:
		world.hud.refresh_world_status()
	return next_tod


func sandbox_cycle_weather() -> String:
	if world == null or world.match_ended or GameConfig.match_pace != "explore" or GameConfig.match_mode == "duel_1v1":
		return ""
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		return ""
	var w_order: Array = world.SANDBOX_WEATHER_ORDER
	var cur_idx: int = w_order.find(world.current_weather_id)
	var next_idx: int = (cur_idx + 1) % w_order.size() if cur_idx >= 0 else 0
	var next_wid: String = String(w_order[next_idx])
	return String(world.trigger_weather_event_authority(next_wid))


func sandbox_toggle_sparring_bot() -> Dictionary:
	if NetworkManager.is_networked:
		return {"active": false, "bot_id": SPARRING_BOT_ID, "lan_disabled": true}
	if not can_use_practice_sandbox():
		return {"active": false, "bot_id": SPARRING_BOT_ID}
	var existing: Variant = world.combatants.get(SPARRING_BOT_ID)
	if existing is Combatant and is_instance_valid(existing):
		var ex_c := existing as Combatant
		world.combatants.erase(SPARRING_BOT_ID)
		if ex_c.get_parent() == world:
			world.remove_child(ex_c)
		ex_c.queue_free()
		if ex_c.life_state != Combatant.LifeState.ELIMINATED:
			if world.hud != null:
				world.hud.refresh_world_status()
			return {"active": false, "bot_id": SPARRING_BOT_ID}

	var lp: Combatant = world.local_player
	var fwd := Vector3(sin(lp._visual_yaw), 0.0, cos(lp._visual_yaw)).normalized()
	if lp.has_method("get_camera_yaw"):
		var cy: float = float(lp.call("get_camera_yaw"))
		fwd = Vector3(-sin(cy), 0.0, -cos(cy)).normalized()
	if fwd.length_squared() < 0.001:
		fwd = Vector3.FORWARD
	var desired2 := Vector2(lp.global_position.x + fwd.x * 16.0, lp.global_position.z + fwd.z * 16.0)
	var spawn_pos: Vector3 = world._find_safe_dry_ground_near(desired2, true)

	var bot := BotController.new()
	bot.name = "SparringBot_%d" % SPARRING_BOT_ID
	bot.entity_id = SPARRING_BOT_ID
	bot.display_name = "Sparring Knight"
	bot.class_id = "warrior"
	bot.gender = "male"
	bot.outfit_id = "paladin"
	bot.skin_id = "royal_azure"
	bot.team_id = SPARRING_TEAM_ID
	bot.is_bot = true
	bot.world_ref = world
	bot.position = spawn_pos
	world.add_child(bot)
	world.combatants[SPARRING_BOT_ID] = bot
	world._connect_combatant_signals(bot)
	world.spawn_aoe_ring(spawn_pos, Color(0.96, 0.78, 0.34), 2.4)
	if world.hud != null:
		world.hud.refresh_world_status()
	return {"active": true, "bot_id": SPARRING_BOT_ID}


func prune_training_dps_history(now_s: float) -> void:
	if world == null:
		return
	var cutoff: float = now_s - float(world.TRAINING_DPS_WINDOW_SEC)
	var kept: Array[Dictionary] = []
	for entry in world.training_dps_history:
		if float(entry.get("time", 0.0)) >= cutoff:
			kept.append(entry)
	world.training_dps_history = kept


func record_training_dummy_hit(dmg: float, is_headshot: bool = false, is_melee: bool = false) -> Dictionary:
	var now_s: float = Time.get_ticks_msec() * 0.001
	prune_training_dps_history(now_s)
	world.training_dps_history.append({
		"time": now_s,
		"dmg": dmg,
		"is_headshot": is_headshot,
		"is_melee": is_melee
	})
	world._training_last_hit = {
		"dmg": dmg,
		"is_headshot": is_headshot,
		"is_melee": is_melee
	}
	var snap: Dictionary = world.practice_dps.record_hit(dmg, now_s, is_headshot, is_melee, "dummy")
	if float(snap.get("milestone_crossed", 0.0)) > 0.0:
		AudioManager.play_sfx("practice_dps_milestone", -3.0)
	if is_instance_valid(world.local_player) and ("weapon_mastery_service" in world) and world.weapon_mastery_service != null:
		var lp_w: Combatant = world.local_player as Combatant
		var w_myth: bool = (lp_w.weapon_rarity >= 3 or lp_w.starforged_weapon)
		var wf_r: Dictionary = world.weapon_mastery_service.record_weapon_hit(lp_w.entity_id, lp_w.get_weapon_class(), now_s, w_myth, 20.0 if not is_melee else 2.5, is_headshot)
		if bool(wf_r.get("triggered", false)):
			world.weapon_mastery_service.apply_weapon_flow(lp_w, wf_r, GameConfig.ui_language == "en", world.hud, world.match_timeline, world._match_elapsed)
	return get_training_rolling_dps()


func record_practice_damage(dmg: float, is_crit: bool = false, is_melee: bool = false, source: String = "sparring_bot") -> Dictionary:
	var now_s: float = Time.get_ticks_msec() * 0.001
	var snap: Dictionary = world.practice_dps.record_hit(dmg, now_s, is_crit, is_melee, source)
	if float(snap.get("milestone_crossed", 0.0)) > 0.0:
		AudioManager.play_sfx("practice_dps_milestone", -3.0)
	if world.hud != null and world.hud.has_method("show_training_dps_hit"):
		world.hud.call("show_training_dps_hit", dmg, is_crit, float(snap.get("live_dps", dmg)), is_melee)
	return snap


func reset_practice_dps(play_sfx: bool = true) -> void:
	world.practice_dps.reset()
	world.training_dps_history.clear()
	world._training_last_hit.clear()
	if play_sfx:
		AudioManager.play_sfx("practice_dps_reset", -4.5)
	if world.hud != null and world.hud.has_method("refresh_practice_dps_telemetry"):
		world.hud.call("refresh_practice_dps_telemetry", world.practice_dps.get_snapshot(Time.get_ticks_msec() * 0.001))


func get_training_rolling_dps() -> Dictionary:
	var now_s: float = Time.get_ticks_msec() * 0.001
	prune_training_dps_history(now_s)
	var total_dmg: float = 0.0
	var earliest_t: float = now_s
	for entry in world.training_dps_history:
		total_dmg += float(entry.get("dmg", 0.0))
		earliest_t = minf(earliest_t, float(entry.get("time", now_s)))
	var span: float = clampf(now_s - earliest_t, 1.0, float(world.TRAINING_DPS_WINDOW_SEC))
	var rolling_dps: float = (total_dmg / span) if not world.training_dps_history.is_empty() else 0.0
	return {
		"dps": rolling_dps,
		"last_dmg": float(world._training_last_hit.get("dmg", 0.0)),
		"is_headshot": bool(world._training_last_hit.get("is_headshot", false)),
		"is_melee": bool(world._training_last_hit.get("is_melee", false)),
		"hits": world.training_dps_history.size()
	}
