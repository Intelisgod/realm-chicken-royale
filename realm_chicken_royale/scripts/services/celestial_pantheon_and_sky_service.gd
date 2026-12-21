class_name CelestialPantheonAndSkyService
extends RefCounted

# ==============================================================================
# ROUND 107 (PHASE 5 SPRINT 15): 5/5 WORLD BOSS PANTHEON & CELESTIAL SKY SERVICE
# Pure RefCounted gameplay service — zero network annotations, R79 Rule-of-3 Pure!
#   1) Frostpeak Glacier Wyrm (#4) & Dune Sphinx Sun-Guardian (#5) Phase 2
#      Climaxes + MVP Victory Flourishes & Match Timeline Highlights (ALL modes)
#   2) Sky-Glider Ring Ace Slipstream (-2.0s Move CD, 12s ICD, ALL modes)
#   3) Laputa Floating Sky Citadel Aether Sanctuary (Cozy Tour explore ONLY —
#      BR/Blitz receive pure ethereal 3D crystal hum + distant Sky Airship horn!)
# ==============================================================================

const BOSS_PHASE2_CD: float = 20.0
const SKY_RING_ACE_CD: float = 12.0
const SKY_RING_MOVE_CD_SHAVE: float = 2.0
const BOSS_VICTORY_MOVE_CD_SHAVE: float = 2.5
const CITADEL_GRACE_CD: float = 30.0
const AIRSHIP_HORN_CD: float = 38.0

var _p2_last_sec: Dictionary = {}
var _ring_ace_last_sec: Dictionary = {}
var _citadel_last_sec: Dictionary = {}
var _airship_horn_last_sec: float = -99.0

var pantheon_phase2_triggered: int = 0
var pantheon_victories_recorded: int = 0
var sky_ring_ace_boosts: int = 0
var citadel_graces_granted: int = 0
var airship_horns_played: int = 0


func reset_match_state() -> void:
	_p2_last_sec.clear()
	_ring_ace_last_sec.clear()
	_citadel_last_sec.clear()
	_airship_horn_last_sec = -99.0
	pantheon_phase2_triggered = 0
	pantheon_victories_recorded = 0
	sky_ring_ace_boosts = 0
	citadel_graces_granted = 0
	airship_horns_played = 0


func trigger_pantheon_boss_phase2(boss_entity_id: int, boss_variant: String, now_sec: float) -> Dictionary:
	if boss_variant != "frost_wyrm" and boss_variant != "sun_sphinx":
		return {"triggered": false}
	var last_t: float = float(_p2_last_sec.get(boss_entity_id, -999.0))
	if now_sec - last_t < BOSS_PHASE2_CD:
		return {"triggered": false, "cd_left": BOSS_PHASE2_CD - (now_sec - last_t)}
	_p2_last_sec[boss_entity_id] = now_sec
	pantheon_phase2_triggered += 1
	var is_wyrm: bool = (boss_variant == "frost_wyrm")
	return {
		"triggered": true,
		"sfx": "frost_wyrm_aurora_roar" if is_wyrm else "sun_sphinx_solar_gong",
		"vfx_color": Color(0.36, 0.94, 1.0) if is_wyrm else Color(1.0, 0.84, 0.24),
		"count": pantheon_phase2_triggered,
	}


func apply_pantheon_boss_victory(actor: Node, boss_variant: String, is_en: bool, hud: Node = null, match_timeline: Variant = null, match_elapsed: float = 0.0) -> Dictionary:
	if not is_instance_valid(actor) or (boss_variant != "frost_wyrm" and boss_variant != "sun_sphinx"):
		return {"applied": false}
	var is_wyrm: bool = (boss_variant == "frost_wyrm")
	var move_shaved: float = 0.0
	if "move_ab_cd" in actor:
		var old_cd: float = float(actor.get("move_ab_cd"))
		var new_cd: float = maxf(0.0, old_cd - BOSS_VICTORY_MOVE_CD_SHAVE)
		move_shaved = old_cd - new_cd
		actor.set("move_ab_cd", new_cd)
	if is_wyrm and "frost_slow_timer" in actor:
		actor.set("frost_slow_timer", 0.0)
	if "_speed_boost_timer" in actor:
		actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), 3.0))
	pantheon_victories_recorded += 1
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	var sfx: String = "frost_wyrm_aurora_roar" if is_wyrm else "sun_sphinx_solar_gong"
	if is_lp and AudioManager != null:
		AudioManager.play_sfx(sfx, -3.5)
	var banner: String = ""
	if is_wyrm:
		banner = "❄️ AURORA GLACIER WARD! (Slow Cleansed • -2.5s Move CD!)" if is_en else "❄️ พรแสงเหนือมังกรหิมะ! (ล้างสโลว์ • -2.5 วิ Move CD!)"
	else:
		banner = "☀️ SOLAR PHARAOH RADIANCE! (-2.5s Move CD • Solar Stride!)" if is_en else "☀️ รัศมีสุริยันฟาโรห์! (-2.5 วิ Move CD • ก้าวแสงตะวัน!)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(0.46, 0.96, 1.0) if is_wyrm else Color(1.0, 0.88, 0.34))
	if is_lp and match_timeline != null and match_timeline.has_method("record_event"):
		if is_wyrm:
			match_timeline.call("record_event", "boss_slain", match_elapsed, "Frostpeak Glacier Wyrm Vanquished!", "พิชิตมังกรหิมะยอดเขาน้ำแข็ง!", 4)
		else:
			match_timeline.call("record_event", "boss_slain", match_elapsed, "Dune Sphinx Sun-Guardian Vanquished!", "พิชิตสฟิงซ์ผู้พิทักษ์สุริยัน!", 4)
	return {"applied": true, "move_shaved": move_shaved, "banner": banner, "sfx": sfx}


func on_sky_ring_ace_chain(actor: Node, rpos: Vector3, now_sec: float, is_en: bool, hud: Node = null) -> Dictionary:
	if not is_instance_valid(actor):
		return {"shaved": false}
	if AudioManager != null:
		AudioManager.play_sfx_3d("sky_glider_ring_chord", rpos, -2.0)
	var aid: int = int(actor.get("entity_id")) if ("entity_id" in actor) else 0
	var last_t: float = float(_ring_ace_last_sec.get(aid, -999.0))
	if now_sec - last_t < SKY_RING_ACE_CD:
		return {"shaved": false, "sfx": "sky_glider_ring_chord"}
	_ring_ace_last_sec[aid] = now_sec
	var shaved: float = 0.0
	if "move_ab_cd" in actor:
		var old_cd: float = float(actor.get("move_ab_cd"))
		var new_cd: float = maxf(0.0, old_cd - SKY_RING_MOVE_CD_SHAVE)
		shaved = old_cd - new_cd
		actor.set("move_ab_cd", new_cd)
	sky_ring_ace_boosts += 1
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	if is_lp and AudioManager != null:
		AudioManager.play_sfx("sky_ace_boost", -3.0)
	var banner: String = "🌬️ SKY RING ACE SLIPSTREAM! (-2.0s Move CD!)" if is_en else "🌬️ กระแสลมเซียนเวหา 3 ห่วง! (-2.0 วิ Move CD!)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(0.46, 0.94, 1.0))
	return {"shaved": true, "move_shaved": shaved, "banner": banner, "sfx": "sky_glider_ring_chord"}


func apply_laputa_citadel_grace(actor: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node = null) -> Dictionary:
	if not is_instance_valid(actor):
		return {"triggered": false, "cozy_reward": false}
	var aid: int = int(actor.get("entity_id")) if ("entity_id" in actor) else 0
	var last_t: float = float(_citadel_last_sec.get(aid, -999.0))
	if now_sec - last_t < CITADEL_GRACE_CD:
		return {"triggered": false, "cozy_reward": false}
	_citadel_last_sec[aid] = now_sec
	var is_cozy: bool = (match_pace == "explore")
	var pos: Vector3 = (actor as Node3D).global_position if (actor is Node3D) else Vector3.ZERO
	if not is_cozy:
		if AudioManager != null:
			AudioManager.play_sfx_3d("laputa_citadel_aether_hum", pos + Vector3(0.0, 2.2, 0.0), -6.0)
		return {"triggered": true, "cozy_reward": false, "ambient_only": true, "sfx": "laputa_citadel_aether_hum"}
	var hp_add: float = 0.0
	var arm_add: float = 0.0
	var oc_add: float = 0.0
	if "hp" in actor and "max_hp" in actor:
		var old_hp: float = float(actor.get("hp"))
		var new_hp: float = minf(float(actor.get("max_hp")), old_hp + 150.0)
		hp_add = new_hp - old_hp
		actor.set("hp", new_hp)
	if "armor" in actor and "max_armor" in actor:
		var old_a: float = float(actor.get("armor"))
		var new_a: float = minf(float(actor.get("max_armor")), old_a + 150.0)
		arm_add = new_a - old_a
		actor.set("armor", new_a)
	if "overcharge" in actor:
		var oc_act: float = float(actor.get("overcharge_active")) if ("overcharge_active" in actor) else 0.0
		if oc_act <= 0.0:
			var old_oc: float = float(actor.get("overcharge"))
			var new_oc: float = minf(100.0, old_oc + 20.0)
			oc_add = new_oc - old_oc
			actor.set("overcharge", new_oc)
	citadel_graces_granted += 1
	if AudioManager != null:
		AudioManager.play_sfx_3d("laputa_citadel_aether_hum", pos + Vector3(0.0, 2.2, 0.0), -3.0)
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	var banner: String = "💎 LAPUTA LEVITATION GRACE! (+150 HP • +150 Armor • +20% OC)" if is_en else "💎 พรศิลาลอยฟ้าลาพิวต้า! (+150 เลือด • +150 เกราะ • +20% อัลติ)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(0.42, 0.92, 1.0))
	return {"triggered": true, "cozy_reward": true, "hp_add": hp_add, "armor_add": arm_add, "oc_add": oc_add, "banner": banner, "sfx": "laputa_citadel_aether_hum"}


func check_sky_citadel_and_airship_ambiance(player: Node, wb: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node = null) -> void:
	if not is_instance_valid(player) or not (player is Node3D) or not is_instance_valid(wb):
		return
	var ppos: Vector3 = (player as Node3D).global_position
	if "laputa_citadel_node" in wb:
		var c_nd: Variant = wb.get("laputa_citadel_node")
		if c_nd is Node3D and is_instance_valid(c_nd):
			if ppos.distance_squared_to((c_nd as Node3D).global_position) <= 14.5 * 14.5:
				apply_laputa_citadel_grace(player, match_pace, now_sec, is_en, hud)
	if "sky_airship_node" in wb and now_sec - _airship_horn_last_sec >= AIRSHIP_HORN_CD:
		var a_nd: Variant = wb.get("sky_airship_node")
		if a_nd is Node3D and is_instance_valid(a_nd):
			var apos: Vector3 = (a_nd as Node3D).global_position
			var dxz: float = Vector2(ppos.x - apos.x, ppos.z - apos.z).length()
			if dxz <= 38.0:
				_airship_horn_last_sec = now_sec
				airship_horns_played += 1
				if AudioManager != null:
					AudioManager.play_sfx_3d("sky_airship_horn_distant", apos, -5.5)


func get_telemetry_summary() -> Dictionary:
	return {
		"pantheon_phase2": pantheon_phase2_triggered,
		"pantheon_victories": pantheon_victories_recorded,
		"sky_ring_ace_boosts": sky_ring_ace_boosts,
		"citadel_graces": citadel_graces_granted,
		"airship_horns": airship_horns_played
	}
