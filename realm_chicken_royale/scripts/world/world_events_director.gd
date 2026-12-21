class_name WorldEventsDirector
extends Node

## Round 79: Single Phase-Driven Event Director (replaces 8 independent overlapping timers in BR!)
## Disabled in Cozy Tour ("explore") and 1v1 Duel ("duel_1v1").
## Phase 2 (idx >= 1): Royal Airship / Supply Drop
## Phase 3 (idx >= 2): Dynamic Mid-Circle World Boss spawned inside StormZone.next_center
## Phase 4 (idx >= 3): Cursed Vault macro objective inside safe zone
## Phase 5 (idx >= 4): Final Crown Core convergence objective inside next_center

signal phase_event_triggered(phase_number: int, event_id: String, pos: Vector3)

const PHASE_EVENT_SCHEDULE := {
	2: {"id": "phase2_airship_supply", "title_th": "เรือเหาะเสบียงหลวง", "title_en": "Royal Supply Airship", "icon": "🎈"},
	3: {"id": "phase3_mid_circle_boss", "title_th": "บอสโลกกลางวงปลอดภัย", "title_en": "Mid-Circle World Boss", "icon": "👑"},
	4: {"id": "phase4_cursed_vault", "title_th": "ห้องนิรภัยต้องสาป", "title_en": "Cursed Vault", "icon": "🗝️"},
	5: {"id": "phase5_final_crown_core", "title_th": "แกนกลางมงกุฎสุดท้าย", "title_en": "Final Crown Core", "icon": "⭐"}
}

var world_ref: Node = null
var triggered_phases: Dictionary = {}
var event_history: Array[Dictionary] = []
var last_event_id: String = ""
var last_event_pos: Vector3 = Vector3.ZERO
var dynamic_mid_circle_boss: WorldBoss = null
var active_phase_event_label: String = ""
var _check_accum: float = 0.0


func bind_world(gw: Node) -> void:
	world_ref = gw
	reset_match_events()


func reset_match_events() -> void:
	triggered_phases.clear()
	event_history.clear()
	last_event_id = ""
	last_event_pos = Vector3.ZERO
	active_phase_event_label = ""
	if is_instance_valid(dynamic_mid_circle_boss):
		dynamic_mid_circle_boss.queue_free()
	dynamic_mid_circle_boss = null
	_check_accum = 0.0


func is_director_active() -> bool:
	if world_ref == null or not is_instance_valid(world_ref):
		return false
	if bool(world_ref.get("match_ended")):
		return false
	if GameConfig.match_mode == "duel_1v1" or GameConfig.match_pace == "explore":
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		return false
	return true


func tick(delta: float) -> void:
	if not is_director_active():
		return
	_check_accum += delta
	if _check_accum < 0.25:
		return
	_check_accum = 0.0
	var sz: Variant = world_ref.get("storm_zone")
	if sz == null or not is_instance_valid(sz):
		return
	var cur_phase_num: int = int(sz.phase_idx) + 1
	for p_num in [2, 3, 4, 5]:
		if cur_phase_num >= p_num and not triggered_phases.has(p_num):
			trigger_phase_event(p_num)
			break


func _resolve_next_center_dry_ground() -> Vector3:
	var target_xz := Vector2.ZERO
	var sz: Variant = world_ref.get("storm_zone") if world_ref != null else null
	if sz != null and is_instance_valid(sz):
		target_xz = sz.next_center if ("next_center" in sz) else sz.center
	if world_ref != null and world_ref.has_method("_find_safe_dry_ground_near"):
		return world_ref.call("_find_safe_dry_ground_near", target_xz, true)
	var gy := TerrainMath.get_height(target_xz.x, target_xz.y)
	return Vector3(target_xz.x, maxf(gy, GameConfig.WATER_LEVEL + 1.2), target_xz.y)


func trigger_phase_event(phase_number: int) -> Dictionary:
	if not is_director_active() or not PHASE_EVENT_SCHEDULE.has(phase_number):
		return {"ok": false}
	if triggered_phases.has(phase_number):
		return {"ok": false, "already_triggered": true}
	var spec: Dictionary = PHASE_EVENT_SCHEDULE[phase_number]
	var ev_id: String = String(spec["id"])
	var spawn_pos: Vector3 = _resolve_next_center_dry_ground()
	triggered_phases[phase_number] = ev_id
	last_event_id = ev_id
	last_event_pos = spawn_pos
	var is_th := (GameConfig.ui_language == "th")
	var ev_title: String = String(spec["title_th"]) if is_th else String(spec.get("title_en", spec["title_th"]))
	active_phase_event_label = ("%s เฟส %d: %s" if is_th else "%s Phase %d: %s") % [String(spec["icon"]), phase_number, ev_title]

	match phase_number:
		2:
			# Phase 2: Coordinated Royal Airship Crate + Supply Drop inside safe zone
			if world_ref.has_method("spawn_airship_parachute_crate"):
				world_ref.call("spawn_airship_parachute_crate", Vector2(spawn_pos.x, spawn_pos.z))
			if world_ref.has_method("_spawn_random_supply_drop_authority"):
				world_ref.call("_spawn_random_supply_drop_authority")
		3:
			# Phase 3: Dynamic Mid-Circle World Boss spawned cleanly inside StormZone.next_center!
			dynamic_mid_circle_boss = _spawn_mid_circle_world_boss(spawn_pos)
		4:
			# Phase 4: Cursed Vault objective inside safe zone
			if world_ref.has_method("trigger_realm_event_authority"):
				world_ref.call("trigger_realm_event_authority", "cursed_vault")
		5:
			# Phase 5: Final Crown Core convergence objective inside next_center!
			if world_ref.has_method("trigger_realm_event_authority"):
				world_ref.call("trigger_realm_event_authority", "starfall_meteor")

	AudioManager.play_sfx("event_director_phase_fanfare", -2.5)
	if world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", spawn_pos + Vector3(0.0, 0.4, 0.0), Color(1.0, 0.86, 0.34), 8.5)
	if world_ref.has_method("_push_feed_all"):
		world_ref.call("_push_feed_all", ("%s Phase %d Macro Event: %s ปรากฏกลางวงปลอดภัย!" if is_th else "%s Phase %d Macro Event: %s has appeared in the safe zone!") % [String(spec["icon"]), phase_number, ev_title])
	var hud_nd: Variant = world_ref.get("hud")
	if hud_nd != null and is_instance_valid(hud_nd):
		if hud_nd.has_method("push_combat_popup"):
			hud_nd.call("push_combat_popup", "%s Phase %d: %s!" % [String(spec["icon"]), phase_number, ev_title], Color(1.0, 0.90, 0.42))
		if hud_nd.has_method("refresh_world_status"):
			hud_nd.call("refresh_world_status")

	var rec := {"ok": true, "phase": phase_number, "event_id": ev_id, "pos": spawn_pos, "boss": dynamic_mid_circle_boss}
	event_history.append(rec)
	phase_event_triggered.emit(phase_number, ev_id, spawn_pos)
	return rec


func _spawn_mid_circle_world_boss(spawn_pos: Vector3) -> WorldBoss:
	if world_ref == null:
		return null
	var variants := ["titan", "forest_stag", "frost_wyrm", "sun_sphinx", "magma_colossus"]
	# Round 88: Prevent Phase 3 Mid-Circle Boss from duplicating a living static boss inside the safe zone!
	var storm_c := Vector2.ZERO
	var storm_r := 140.0
	if world_ref.has_method("get_storm_center"):
		storm_c = world_ref.call("get_storm_center") as Vector2
	if world_ref.has_method("get_storm_radius"):
		storm_r = float(world_ref.call("get_storm_radius"))
	var living_in_zone_variants: Dictionary = {}
	var static_by_variant: Dictionary = {}
	var existing_bosses: Array = world_ref.call("get_all_world_bosses") as Array if world_ref.has_method("get_all_world_bosses") else []
	for eb_raw in existing_bosses:
		if eb_raw is WorldBoss and is_instance_valid(eb_raw):
			var eb := eb_raw as WorldBoss
			if eb.entity_id == WorldBoss.DYNAMIC_PHASE3_ENTITY_ID:
				continue
			var evar: String = eb.boss_variant if not eb.boss_variant.is_empty() else "titan"
			static_by_variant[evar] = eb
			if eb.is_alive and Vector2(eb.global_position.x, eb.global_position.z).distance_to(storm_c) <= storm_r + 12.0:
				living_in_zone_variants[evar] = true
	var base_idx: int = absi(int(GameConfig.world_seed)) % variants.size()
	var chosen_variant: String = variants[base_idx]
	for off in range(variants.size()):
		var cand: String = variants[(base_idx + off) % variants.size()]
		if not living_in_zone_variants.has(cand):
			chosen_variant = cand
			break
	# Retire matching unengaged outer-storm static twin so two identical boss variants never coexist!
	if static_by_variant.has(chosen_variant):
		var twin: WorldBoss = static_by_variant[chosen_variant] as WorldBoss
		if is_instance_valid(twin) and twin.is_alive and not living_in_zone_variants.has(chosen_variant) and twin.team_damage.is_empty():
			twin.is_alive = false
			twin.visible = false
	# Keep >= 36m separation from any remaining living static boss inside the safe zone
	var final_pos := spawn_pos
	for eb_raw2 in existing_bosses:
		if eb_raw2 is WorldBoss and is_instance_valid(eb_raw2):
			var eb2 := eb_raw2 as WorldBoss
			if eb2.is_alive and eb2.entity_id != WorldBoss.DYNAMIC_PHASE3_ENTITY_ID:
				var d2 := Vector2(final_pos.x - eb2.global_position.x, final_pos.z - eb2.global_position.z)
				if d2.length() < 36.0:
					var push_dir := d2.normalized() if d2.length_squared() > 0.01 else Vector2(1.0, 0.0)
					var shifted := Vector2(eb2.global_position.x, eb2.global_position.z) + push_dir * 38.0
					if shifted.distance_to(storm_c) > maxf(18.0, storm_r - 12.0):
						shifted = storm_c + (shifted - storm_c).normalized() * maxf(18.0, storm_r - 12.0)
					final_pos = Vector3(shifted.x, TerrainMath.get_height(shifted.x, shifted.y), shifted.y)
	var boss: WorldBoss = null
	if world_ref.has_method("spawn_dynamic_phase3_boss_local"):
		boss = world_ref.call("spawn_dynamic_phase3_boss_local", chosen_variant, final_pos) as WorldBoss
	else:
		if is_instance_valid(dynamic_mid_circle_boss):
			dynamic_mid_circle_boss.queue_free()
			dynamic_mid_circle_boss = null
		boss = WorldBoss.new()
		boss.name = "Phase3DynamicWorldBoss"
		boss.boss_variant = chosen_variant
		boss.entity_id = WorldBoss.DYNAMIC_PHASE3_ENTITY_ID
		boss.world_ref = world_ref
		boss.position = final_pos + Vector3(0.0, 0.35, 0.0)
		world_ref.add_child(boss)
		boss.home_pos = boss.global_position
		if "dynamic_phase3_boss" in world_ref:
			world_ref.set("dynamic_phase3_boss", boss)
	dynamic_mid_circle_boss = boss
	if world_ref.has_method("broadcast_dynamic_phase3_boss_rpc"):
		world_ref.call("broadcast_dynamic_phase3_boss_rpc", chosen_variant, final_pos)
	return boss


func get_active_director_status() -> Dictionary:
	return {
		"active": is_director_active(),
		"triggered_count": triggered_phases.size(),
		"triggered_phases": triggered_phases.duplicate(),
		"last_event_id": last_event_id,
		"last_event_pos": last_event_pos,
		"label": active_phase_event_label,
		"has_phase3_boss": is_instance_valid(dynamic_mid_circle_boss) and dynamic_mid_circle_boss.is_alive
	}


func process_weather_effects(delta: float) -> void:
	if world_ref == null or not is_instance_valid(world_ref):
		return
	var is_host: bool = (not NetworkManager.is_networked) or world_ref.multiplayer.is_server()
	var forced_mod_w: String = RealmModifierService.get_rule_string(GameConfig.active_realm_modifier, "force_weather", "")
	if is_host and GameConfig.match_mode != "duel_1v1" and forced_mod_w.is_empty():
		world_ref.weather_timer = maxf(0.0, world_ref.weather_timer - delta)
		if world_ref.weather_timer <= 0.0:
			world_ref._dynamic_weather_idx = (world_ref._dynamic_weather_idx + 1) % world_ref.DYNAMIC_WEATHER_CYCLE.size()
			var next_wid: String = String(world_ref.DYNAMIC_WEATHER_CYCLE[world_ref._dynamic_weather_idx])
			if next_wid == "konpeito_starfall":
				world_ref._starfall_spawn_timer = world_ref.STARFALL_INTERVAL_STANDARD if (GameConfig.match_pace == "standard" or GameConfig.match_pace == "explore") else world_ref.STARFALL_INTERVAL_BLITZ
				world_ref.spawn_konpeito_starfall_authority()
			else:
				world_ref.set_dynamic_weather(next_wid)
	var lp: Variant = world_ref.get("local_player")
	var lp_valid: bool = (lp is Node3D and is_instance_valid(lp))
	var wid: String = String(world_ref.get("current_weather_id"))
	match wid:
		"golden_gust", "golden_updraft":
			world_ref._dynamic_weather_vfx_accum += delta
			if world_ref._dynamic_weather_vfx_accum >= 0.65 and lp_valid:
				world_ref._dynamic_weather_vfx_accum = 0.0
				world_ref._vfx_spawn_petal_motes((lp as Node3D).global_position + Vector3(0.0, 2.6, 0.0), Color(1.0, 0.88, 0.40), 7, 6.2, 1.4, 1.1)
		"sakura_breeze":
			world_ref._dynamic_weather_vfx_accum += delta
			if world_ref._dynamic_weather_vfx_accum >= 0.55 and lp_valid:
				world_ref._dynamic_weather_vfx_accum = 0.0
				world_ref._vfx_spawn_petal_motes((lp as Node3D).global_position + Vector3(0.0, 2.4, 0.0), Color(1.0, 0.68, 0.82), 6, 5.2, 1.8, 1.15)
			if is_host:
				world_ref._dynamic_weather_comfort_accum += delta
				if world_ref._dynamic_weather_comfort_accum >= 1.0:
					world_ref._dynamic_weather_comfort_accum = 0.0
					for c_raw in world_ref.combatants.values():
						var cc := c_raw as Combatant
						if is_instance_valid(cc) and cc.life_state != Combatant.LifeState.ELIMINATED and cc.hp < cc.max_hp and not world_ref.is_pos_in_storm(cc.global_position):
							cc.hp = minf(cc.max_hp, cc.hp + 12.0)
							if cc == lp:
								cc.emit_signal("stats_changed", cc)
							elif NetworkManager.is_networked and not cc.is_bot and cc != lp:
								cc.sync_inventory_now()
		"mist_veil", "alpine_snow_drift":
			world_ref._dynamic_weather_vfx_accum += delta
			if world_ref._dynamic_weather_vfx_accum >= 0.60 and lp_valid:
				world_ref._dynamic_weather_vfx_accum = 0.0
				world_ref._vfx_spawn_petal_motes((lp as Node3D).global_position + Vector3(0.0, 2.5, 0.0), Color(0.64, 0.90, 1.0), 6, 5.8, 1.4, 1.25)
		"konpeito_starfall":
			world_ref._dynamic_weather_vfx_accum += delta
			if world_ref._dynamic_weather_vfx_accum >= 0.55 and lp_valid:
				world_ref._dynamic_weather_vfx_accum = 0.0
				world_ref._vfx_spawn_petal_motes((lp as Node3D).global_position + Vector3(0.0, 3.2, 0.0), Color(1.0, 0.78, 0.94), 8, 6.8, 1.6, 1.35)
		"starlight_petals", "starlight_shower":
			world_ref._dynamic_weather_vfx_accum += delta
			if world_ref._dynamic_weather_vfx_accum >= 0.70 and lp_valid:
				world_ref._dynamic_weather_vfx_accum = 0.0
				world_ref._vfx_spawn_petal_motes((lp as Node3D).global_position + Vector3(0.0, 2.5, 0.0), Color(1.0, 0.76, 0.90), 6, 5.6, 1.8, 1.3)
			if is_host:
				world_ref._dynamic_weather_comfort_accum += delta
				if world_ref._dynamic_weather_comfort_accum >= 2.0:
					world_ref._dynamic_weather_comfort_accum = 0.0
					for c_raw in world_ref.combatants.values():
						var cc := c_raw as Combatant
						if is_instance_valid(cc) and cc.life_state != Combatant.LifeState.ELIMINATED and cc.hp < cc.max_hp and cc._out_of_combat_timer >= 3.0 and not world_ref.is_pos_in_storm(cc.global_position):
							cc.hp = minf(cc.max_hp, cc.hp + 8.0)
							if cc == lp:
								cc.emit_signal("stats_changed", cc)
							elif NetworkManager.is_networked and not cc.is_bot and cc != lp:
								cc.sync_inventory_now()
