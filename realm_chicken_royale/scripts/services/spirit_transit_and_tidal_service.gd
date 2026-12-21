class_name SpiritTransitAndTidalService
extends RefCounted

# Round 104 — Pure RefCounted Spirit Express Transit, Adriatic Cove & Chikyu-ya Hospitality Service (ZERO network annotations).
# Honors Round 79 Rule-of-3 Consensus:
#   - Cozy Tour ("explore"): Herb Greenhouse Tonic (+100 HP / +15 Shards) & Chikyu-ya Clockwork Chime (-3s CDs) active!
#   - BR / Blitz: Sanctuary visits play pure spatial Ghibli chimes (ZERO free Mini-POI heal/shard handout!).
#   - ALL Modes:
#       1) Moving Spirit Express Rail-Tailwind (<=10.5m of SpiritExpressTrain -> -2.0s Move CD & 2.5s Stride, 20s CD)
#       2) Tidal Treasure Sea-Pearl Claim highlight & telemetry (tidal_pearl_unlock)

const EXPRESS_RIDE_CD := 20.0
const EXPRESS_MOVE_SHAVE := 2.0
const EXPRESS_STRIDE_SEC := 2.5

const GREENHOUSE_CD := 28.0
const GREENHOUSE_COZY_HP := 100.0
const GREENHOUSE_COZY_SHARDS := 15
const ANTIQUE_CD := 26.0
const ANTIQUE_COZY_CD_SHAVE := 3.0
const AMBIENT_CD := 26.0

var _site_cd_until: Dictionary = {} # "actor_id:site_key" -> float
var _express_cd_until: Dictionary = {} # actor_id -> float

var express_rides_triggered: int = 0
var tidal_pearls_claimed: int = 0
var greenhouse_tonics_granted: int = 0
var antique_chimes_triggered: int = 0


func reset() -> void:
	_site_cd_until.clear()
	_express_cd_until.clear()
	express_rides_triggered = 0
	tidal_pearls_claimed = 0
	greenhouse_tonics_granted = 0
	antique_chimes_triggered = 0


func evaluate_express_tailwind(actor_id: int, now_sec: float) -> Dictionary:
	if now_sec < float(_express_cd_until.get(actor_id, -999.0)):
		return {"triggered": false, "on_cd": true}
	_express_cd_until[actor_id] = now_sec + EXPRESS_RIDE_CD
	express_rides_triggered += 1
	return {
		"triggered": true,
		"move_cd_shave": EXPRESS_MOVE_SHAVE,
		"stride_sec": EXPRESS_STRIDE_SEC,
		"sfx": "spirit_express_whistle_chime",
		"popup_en": "🚂 SPIRIT EXPRESS TAILWIND! (-2s Move CD • Steam Stride!)",
		"popup_th": "🚂 สายลมรถไฟวิญญาณ! (-2 วิ CD เคลื่อนที่ • วิ่งไวรับลม!)",
	}


func record_tidal_pearl_claim(actor: Node, is_en: bool, hud: Node, timeline: MatchTimelineTracker, elapsed_sec: float) -> Dictionary:
	tidal_pearls_claimed += 1
	AudioManager.play_sfx("tidal_pearl_unlock", -1.5)
	var is_lp: bool = is_instance_valid(actor) and ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", "🐚 TIDAL SEA-PEARL UNLOCKED! (Coastal Bounty Claimed!)" if is_en else "🐚 ไข่มุกหีบสมบัติทะเล! (พิชิตขุมทรัพย์ชายฝั่ง!)", Color(0.32, 0.96, 1.0))
	if is_lp and timeline != null:
		timeline.record_event("milestone", elapsed_sec, "Tidal Sea-Pearl Claimed!", "คว้าหีบไข่มุกทะเล!", 3)
	return {"sfx": "tidal_pearl_unlock", "total": tidal_pearls_claimed}


func evaluate_cove_site_visit(actor_id: int, site_key: String, match_pace: String, now_sec: float) -> Dictionary:
	var ck: String = "%d:%s" % [actor_id, site_key]
	if now_sec < float(_site_cd_until.get(ck, -999.0)):
		return {"triggered": false, "on_cd": true}
	var is_cozy: bool = (match_pace == "explore")
	match site_key:
		"herb_greenhouse":
			_site_cd_until[ck] = now_sec + GREENHOUSE_CD
			if is_cozy:
				greenhouse_tonics_granted += 1
			return {
				"triggered": true,
				"sfx": "greenhouse_herb_rustle",
				"hp_restore": GREENHOUSE_COZY_HP if is_cozy else 0.0,
				"bonus_shards": GREENHOUSE_COZY_SHARDS if is_cozy else 0,
				"popup_en": "🌿 Botanical Greenhouse Tonic! (+100 HP • +15 Shards)" if is_cozy else "",
				"popup_th": "🌿 สมุนไพรเรือนกระจก! (+100 HP • +15 Shards)" if is_cozy else "",
			}
		"whisper_antique_shop":
			_site_cd_until[ck] = now_sec + ANTIQUE_CD
			antique_chimes_triggered += 1
			return {
				"triggered": true,
				"sfx": "antique_clockwork_chime",
				"cd_shave": ANTIQUE_COZY_CD_SHAVE if is_cozy else 0.0,
				"popup_en": "🕰️ Chikyu-ya Baron Clockwork Chime! (-3s Cooldowns)" if is_cozy else "",
				"popup_th": "🕰️ เสียงนาฬิกาไขลานร้านของเก่า! (-3 วิ คูลดาวน์)" if is_cozy else "",
			}
		"adriatic_seaplane":
			_site_cd_until[ck] = now_sec + AMBIENT_CD
			return {"triggered": true, "sfx": "seaplane_prop_hum_chime"}
		"clockwork_station":
			_site_cd_until[ck] = now_sec + AMBIENT_CD
			return {"triggered": true, "sfx": "spirit_express_whistle_chime"}
		_:
			return {"triggered": false}


func check_transit_and_cove_ambiance(actor: Node3D, wb: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node) -> String:
	if not is_instance_valid(actor) or wb == null:
		return ""
	var aid: int = int(actor.get("entity_id")) if "entity_id" in actor else 0
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	# 1. Moving Spirit Express Train Rail-Tailwind (ALL modes — crisp mobility synergy!)
	if "spirit_express_train_node" in wb:
		var tr_v: Variant = wb.get("spirit_express_train_node")
		if tr_v is Node3D and is_instance_valid(tr_v):
			if actor.global_position.distance_squared_to((tr_v as Node3D).global_position) <= 10.5 * 10.5:
				var tres: Dictionary = evaluate_express_tailwind(aid, now_sec)
				if bool(tres.get("triggered", false)):
					if "move_ab_cd" in actor:
						actor.set("move_ab_cd", maxf(0.0, float(actor.get("move_ab_cd")) - float(tres["move_cd_shave"])))
					if "_speed_boost_timer" in actor:
						actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), float(tres["stride_sec"])))
					AudioManager.play_sfx_3d(String(tres["sfx"]), (tr_v as Node3D).global_position + Vector3(0.0, 2.6, 0.0), -2.0)
					if is_lp and hud != null and hud.has_method("push_combat_popup"):
						hud.call("push_combat_popup", String(tres["popup_en" if is_en else "popup_th"]), Color(0.96, 0.78, 0.36))
					return String(tres["sfx"])
	# 2. Static Ghibli Cove & Town Landmarks (R79 Rule-of-3 Pure!)
	var sites: Array = [
		["herb_greenhouse_node", "herb_greenhouse", 11.5],
		["whisper_shop_node", "whisper_antique_shop", 13.0],
		["seaplane_cove_node", "adriatic_seaplane", 16.5],
		["clockwork_station_node", "clockwork_station", 15.0],
	]
	for st in sites:
		var prop_nm: String = String(st[0])
		if prop_nm in wb:
			var nd: Variant = wb.get(prop_nm)
			if nd is Node3D and is_instance_valid(nd):
				var rad: float = float(st[2])
				if actor.global_position.distance_squared_to((nd as Node3D).global_position) <= rad * rad:
					var sres: Dictionary = evaluate_cove_site_visit(aid, String(st[1]), match_pace, now_sec)
					if bool(sres.get("triggered", false)):
						var sfx_id: String = String(sres.get("sfx", ""))
						if not sfx_id.is_empty():
							AudioManager.play_sfx_3d(sfx_id, (nd as Node3D).global_position + Vector3(0.0, 2.4, 0.0), -2.5)
						match String(st[1]):
							"herb_greenhouse":
								AudioManager.play_sfx_3d("garden_harp_sparkle", (nd as Node3D).global_position + Vector3(0.0, 2.0, 0.0), -4.5)
							"whisper_antique_shop":
								AudioManager.play_sfx_3d("borrower_pin_glint", (nd as Node3D).global_position + Vector3(0.0, 2.0, 0.0), -4.5)
							"clockwork_station":
								AudioManager.play_sfx_3d("clockwork_gears_spin", (nd as Node3D).global_position + Vector3(0.0, 2.2, 0.0), -4.5)
						var hp_r: float = float(sres.get("hp_restore", 0.0))
						if hp_r > 0.0 and "hp" in actor and "max_hp" in actor:
							actor.set("hp", minf(float(actor.get("max_hp")), float(actor.get("hp")) + hp_r))
						var sh_b: int = int(sres.get("bonus_shards", 0))
						if sh_b > 0 and "shards" in actor:
							actor.set("shards", int(actor.get("shards")) + sh_b)
						var cd_s: float = float(sres.get("cd_shave", 0.0))
						if cd_s > 0.0 and actor.has_method("shave_ability_cooldowns"):
							actor.call("shave_ability_cooldowns", cd_s)
						var msg: String = String(sres.get("popup_en" if is_en else "popup_th", ""))
						if is_lp and not msg.is_empty() and hud != null and hud.has_method("push_combat_popup"):
							hud.call("push_combat_popup", msg, Color(0.56, 0.94, 0.72))
						return sfx_id
	return ""


func get_telemetry_summary() -> Dictionary:
	return {
		"express_rides_triggered": express_rides_triggered,
		"tidal_pearls_claimed": tidal_pearls_claimed,
		"greenhouse_tonics_granted": greenhouse_tonics_granted,
		"antique_chimes_triggered": antique_chimes_triggered,
	}
