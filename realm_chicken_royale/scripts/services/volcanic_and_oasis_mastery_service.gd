class_name VolcanicAndOasisMasteryService
extends RefCounted

# ==============================================================================
# ROUND 106 (PHASE 5 SPRINT 14): CALDERA MAGMA BOSS, GEYSER & OASIS SERVICE
# Pure RefCounted gameplay service — zero network annotations, R79 Rule-of-3 Pure!
#   1) Calcifer Magma Colossus Lava-Core Eruption & Victory Hearth Surge (ALL modes)
#   2) Basalt Thermal Geyser Sky-Ember Updraft (-1.5s Move CD, 10s ICD, ALL modes)
#   3) Sunfire Mirage Oasis Refresh & Calcifer Hall Tempering (Cozy Tour explore
#      ONLY — BR/Blitz receive pure 3D ambient harp/oud/bellows audio, 0 free loot!)
# ==============================================================================

const MAGMA_ERUPTION_CD: float = 20.0
const GEYSER_SKY_EMBER_CD: float = 10.0
const GEYSER_MOVE_CD_SHAVE: float = 1.5
const VICTORY_MOVE_CD_SHAVE: float = 2.5
const OASIS_HOSPITALITY_CD: float = 28.0
const CALDERA_HALL_HOSPITALITY_CD: float = 28.0
const AMBIENT_OUD_CD: float = 34.0

var _eruption_last_sec: Dictionary = {}
var _geyser_shave_last_sec: Dictionary = {}
var _oasis_last_sec: Dictionary = {}
var _hall_last_sec: Dictionary = {}
var _ambient_oud_last_sec: float = -99.0

var magma_eruptions_triggered: int = 0
var magma_victories_recorded: int = 0
var geyser_ember_boosts: int = 0
var oasis_refreshes_granted: int = 0
var caldera_temperings_granted: int = 0


func reset_match_state() -> void:
	_eruption_last_sec.clear()
	_geyser_shave_last_sec.clear()
	_oasis_last_sec.clear()
	_hall_last_sec.clear()
	_ambient_oud_last_sec = -99.0
	magma_eruptions_triggered = 0
	magma_victories_recorded = 0
	geyser_ember_boosts = 0
	oasis_refreshes_granted = 0
	caldera_temperings_granted = 0


func trigger_magma_colossus_eruption(boss_entity_id: int, now_sec: float) -> Dictionary:
	var last_t: float = float(_eruption_last_sec.get(boss_entity_id, -999.0))
	if now_sec - last_t < MAGMA_ERUPTION_CD:
		return {"triggered": false, "cd_left": MAGMA_ERUPTION_CD - (now_sec - last_t)}
	_eruption_last_sec[boss_entity_id] = now_sec
	magma_eruptions_triggered += 1
	return {
		"triggered": true,
		"sfx": "magma_colossus_hearth_roar",
		"vfx_color": Color(1.0, 0.44, 0.08),
		"count": magma_eruptions_triggered
	}


func apply_magma_colossus_victory(actor: Node, is_en: bool, hud: Node = null, match_timeline: Variant = null, match_elapsed: float = 0.0) -> Dictionary:
	if not is_instance_valid(actor):
		return {"applied": false}
	var move_shaved: float = 0.0
	if "move_ab_cd" in actor:
		var old_cd: float = float(actor.get("move_ab_cd"))
		var new_cd: float = maxf(0.0, old_cd - VICTORY_MOVE_CD_SHAVE)
		move_shaved = old_cd - new_cd
		actor.set("move_ab_cd", new_cd)
	if "_speed_boost_timer" in actor:
		actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), 3.0))
	magma_victories_recorded += 1
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	if is_lp and AudioManager != null:
		AudioManager.play_sfx("caldera_forge_bellows_flare", -3.0)
	var banner: String = "🔥 CALCIFER HEARTH SURGE! (-2.5s Move CD • Thermal Stride!)" if is_en else "🔥 พลังเตาหลอมคัลซิเฟอร์! (-2.5 วิ Move CD • ก้าวเพลิงอุ่น!)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(1.0, 0.60, 0.18))
	if is_lp and match_timeline != null and match_timeline.has_method("record_event"):
		match_timeline.call("record_event", "boss_slain", match_elapsed, "Calcifer Magma Colossus Vanquished!", "พิชิตยักษ์แมกมาคัลซิเฟอร์!", 4)
	return {"applied": true, "move_shaved": move_shaved, "banner": banner, "sfx": "caldera_forge_bellows_flare"}


func on_volcanic_geyser_launch(actor: Node, gpos: Vector3, now_sec: float, is_en: bool, hud: Node = null) -> Dictionary:
	if not is_instance_valid(actor):
		return {"shaved": false}
	if AudioManager != null:
		AudioManager.play_sfx_3d("basalt_geyser_steam_whoosh", gpos + Vector3(0.0, 1.8, 0.0), -2.0)
	var aid: int = int(actor.get("entity_id")) if ("entity_id" in actor) else 0
	var last_t: float = float(_geyser_shave_last_sec.get(aid, -999.0))
	if now_sec - last_t < GEYSER_SKY_EMBER_CD:
		return {"shaved": false, "sfx": "basalt_geyser_steam_whoosh"}
	_geyser_shave_last_sec[aid] = now_sec
	var shaved: float = 0.0
	if "move_ab_cd" in actor:
		var old_cd: float = float(actor.get("move_ab_cd"))
		var new_cd: float = maxf(0.0, old_cd - GEYSER_MOVE_CD_SHAVE)
		shaved = old_cd - new_cd
		actor.set("move_ab_cd", new_cd)
	geyser_ember_boosts += 1
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	var banner: String = "🌋 BASALT THERMAL UPDRAFT! (-1.5s Move CD!)" if is_en else "🌋 แรงพวยพุ่งบะซอลต์! (-1.5 วิ Move CD!)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(1.0, 0.66, 0.22))
	return {"shaved": true, "move_shaved": shaved, "banner": banner, "sfx": "basalt_geyser_steam_whoosh"}


func apply_oasis_sanctuary_refresh(actor: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node = null) -> Dictionary:
	if not is_instance_valid(actor):
		return {"triggered": false, "cozy_reward": false}
	var aid: int = int(actor.get("entity_id")) if ("entity_id" in actor) else 0
	var last_t: float = float(_oasis_last_sec.get(aid, -999.0))
	if now_sec - last_t < OASIS_HOSPITALITY_CD:
		return {"triggered": false, "cozy_reward": false}
	_oasis_last_sec[aid] = now_sec
	var is_cozy: bool = (match_pace == "explore")
	var pos: Vector3 = (actor as Node3D).global_position if (actor is Node3D) else Vector3.ZERO
	if not is_cozy:
		if AudioManager != null:
			AudioManager.play_sfx_3d("oasis_desert_oud_breeze", pos + Vector3(0.0, 2.0, 0.0), -6.5)
		return {"triggered": true, "cozy_reward": false, "ambient_only": true, "sfx": "oasis_desert_oud_breeze"}
	var hp_add: float = 0.0
	var arm_add: float = 0.0
	if "hp" in actor and "max_hp" in actor:
		var old_hp: float = float(actor.get("hp"))
		var new_hp: float = minf(float(actor.get("max_hp")), old_hp + 120.0)
		hp_add = new_hp - old_hp
		actor.set("hp", new_hp)
	if "armor" in actor and "max_armor" in actor:
		var old_a: float = float(actor.get("armor"))
		var new_a: float = minf(float(actor.get("max_armor")), old_a + 120.0)
		arm_add = new_a - old_a
		actor.set("armor", new_a)
	if "_speed_boost_timer" in actor:
		actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), 3.0))
	oasis_refreshes_granted += 1
	if AudioManager != null:
		AudioManager.play_sfx_3d("mirage_oasis_harp_chime", pos + Vector3(0.0, 1.8, 0.0), -3.5)
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	var banner: String = "☀️ OASIS SUNBURST REFRESH! (+120 HP • +120 Armor • Breeze)" if is_en else "☀️ พรธารน้ำโอเอซิสสุริยัน! (+120 เลือด • +120 เกราะ • ลมทะเลทราย)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(1.0, 0.88, 0.34))
	return {"triggered": true, "cozy_reward": true, "hp_add": hp_add, "armor_add": arm_add, "banner": banner, "sfx": "mirage_oasis_harp_chime"}


func apply_caldera_hall_tempering(actor: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node = null) -> Dictionary:
	if not is_instance_valid(actor):
		return {"triggered": false, "cozy_reward": false}
	var aid: int = int(actor.get("entity_id")) if ("entity_id" in actor) else 0
	var last_t: float = float(_hall_last_sec.get(aid, -999.0))
	if now_sec - last_t < CALDERA_HALL_HOSPITALITY_CD:
		return {"triggered": false, "cozy_reward": false}
	_hall_last_sec[aid] = now_sec
	var is_cozy: bool = (match_pace == "explore")
	var pos: Vector3 = (actor as Node3D).global_position if (actor is Node3D) else Vector3.ZERO
	if not is_cozy:
		if AudioManager != null:
			AudioManager.play_sfx_3d("caldera_forge_bellows_flare", pos + Vector3(0.0, 2.0, 0.0), -7.0)
		return {"triggered": true, "cozy_reward": false, "ambient_only": true, "sfx": "caldera_forge_bellows_flare"}
	var oc_add: float = 0.0
	if "overcharge" in actor:
		var oc_act: float = float(actor.get("overcharge_active")) if ("overcharge_active" in actor) else 0.0
		if oc_act <= 0.0:
			var old_oc: float = float(actor.get("overcharge"))
			var new_oc: float = minf(100.0, old_oc + 15.0)
			oc_add = new_oc - old_oc
			actor.set("overcharge", new_oc)
	if actor.has_method("add_shards"):
		actor.call("add_shards", 20)
	caldera_temperings_granted += 1
	if AudioManager != null:
		AudioManager.play_sfx_3d("caldera_forge_bellows_flare", pos + Vector3(0.0, 1.8, 0.0), -3.5)
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	var banner: String = "🔥 CALCIFER HALL TEMPERING! (+15% OC • +20 Shards)" if is_en else "🔥 ตีเหล็กเตาหลอมคัลซิเฟอร์! (+15% อัลติ • +20 Shards)"
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", banner, Color(1.0, 0.56, 0.16))
	return {"triggered": true, "cozy_reward": true, "oc_add": oc_add, "shards": 20, "banner": banner, "sfx": "caldera_forge_bellows_flare"}


func check_caldera_and_oasis_ambiance(player: Node, wb: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node = null) -> void:
	if not is_instance_valid(player) or not (player is Node3D) or not is_instance_valid(wb):
		return
	var ppos: Vector3 = (player as Node3D).global_position
	if "desert_oasis_shrine_node" in wb:
		var o_nd: Variant = wb.get("desert_oasis_shrine_node")
		if o_nd is Node3D and is_instance_valid(o_nd):
			var d_sq: float = ppos.distance_squared_to((o_nd as Node3D).global_position)
			if d_sq <= 9.0 * 9.0:
				apply_oasis_sanctuary_refresh(player, match_pace, now_sec, is_en, hud)
			elif d_sq <= 22.0 * 22.0 and now_sec - _ambient_oud_last_sec >= AMBIENT_OUD_CD:
				_ambient_oud_last_sec = now_sec
				if AudioManager != null:
					AudioManager.play_sfx_3d("oasis_desert_oud_breeze", (o_nd as Node3D).global_position + Vector3(0.0, 2.4, 0.0), -6.5)
	if "volcanic_hall_node" in wb:
		var h_nd: Variant = wb.get("volcanic_hall_node")
		if h_nd is Node3D and is_instance_valid(h_nd):
			if ppos.distance_squared_to((h_nd as Node3D).global_position) <= 8.5 * 8.5:
				apply_caldera_hall_tempering(player, match_pace, now_sec, is_en, hud)


func get_telemetry_summary() -> Dictionary:
	return {
		"magma_eruptions": magma_eruptions_triggered,
		"magma_victories": magma_victories_recorded,
		"geyser_ember_boosts": geyser_ember_boosts,
		"oasis_refreshes": oasis_refreshes_granted,
		"caldera_temperings": caldera_temperings_granted
	}
