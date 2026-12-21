class_name LandmarkPilgrimageService
extends RefCounted

# Round 100 (Centennial Sprint) — Pure RefCounted service (ZERO network annotations; authority stays in game_world.gd).
# Manages:
# 1. Island Landmark Discovery Insight (+10 Shards / +6% Overcharge per unique landmark)
# 2. 3-Tier Centennial Pilgrimage Mastery:
#      Tier 1 (3 landmarks): Trailblazer (+40 Shards, +15% OC, -2.0s CDs)
#      Tier 2 (6 landmarks): Horizon Wayfarer (+75 Shards, +20% OC, +150 Armor, -3.0s CDs + Timeline)
#      Tier 3 (10 landmarks): Centennial Island Sovereign (+125 Shards, +30% OC, +250 Armor, -5.0s CDs, 15s Breeze + Timeline)
# 3. Grand Skyline Proximity Chime Cooldowns (24s per actor+landmark key)
# 4. Royal Bounty Board Seal Acceptance Telemetry

const INSIGHT_SHARDS := 10
const INSIGHT_OC := 6.0

const TIER1_COUNT := 3
const TIER1_SHARDS := 40
const TIER1_OC := 15.0
const TIER1_CD_SHAVE := 2.0

const TIER2_COUNT := 6
const TIER2_SHARDS := 75
const TIER2_OC := 20.0
const TIER2_CD_SHAVE := 3.0
const TIER2_ARMOR := 150.0

const TIER3_COUNT := 10
const TIER3_SHARDS := 125
const TIER3_OC := 30.0
const TIER3_CD_SHAVE := 5.0
const TIER3_ARMOR := 250.0
const TIER3_HASTE_SEC := 15.0

const LANDMARK_AMBIENT_CD := 24.0

var _visited_by_actor: Dictionary = {} # actor_id -> Dictionary(landmark_id -> true)
var _highest_tier_by_actor: Dictionary = {} # actor_id -> int (0..3)
var _ambient_cd_until: Dictionary = {} # "actor_id:landmark_key" -> float

var total_landmarks_discovered: int = 0
var tier1_unlocks: int = 0
var tier2_unlocks: int = 0
var tier3_sovereign_unlocks: int = 0
var bounty_seals_stamped: int = 0


func reset() -> void:
	_visited_by_actor.clear()
	_highest_tier_by_actor.clear()
	_ambient_cd_until.clear()
	total_landmarks_discovered = 0
	tier1_unlocks = 0
	tier2_unlocks = 0
	tier3_sovereign_unlocks = 0
	bounty_seals_stamped = 0


func get_visited_count(actor_id: int) -> int:
	var vis: Dictionary = _visited_by_actor.get(actor_id, {}) as Dictionary
	return vis.size()


func get_pilgrimage_tier(actor_id: int) -> int:
	return int(_highest_tier_by_actor.get(actor_id, 0))


func record_landmark_visit(actor_id: int, landmark_id: String) -> Dictionary:
	var lid: String = landmark_id.strip_edges()
	if lid.is_empty():
		return {"is_new": false, "count": get_visited_count(actor_id), "tier": 0}
	if not _visited_by_actor.has(actor_id):
		_visited_by_actor[actor_id] = {}
	var vis: Dictionary = _visited_by_actor[actor_id] as Dictionary
	if vis.has(lid):
		return {"is_new": false, "count": vis.size(), "tier": 0}
	vis[lid] = true
	total_landmarks_discovered += 1
	var cnt: int = vis.size()
	var prev_tier: int = int(_highest_tier_by_actor.get(actor_id, 0))

	var res: Dictionary = {
		"is_new": true,
		"landmark_id": lid,
		"count": cnt,
		"insight_shards": INSIGHT_SHARDS,
		"insight_oc": INSIGHT_OC,
		"tier": 0,
		"bonus_shards": 0,
		"bonus_oc": 0.0,
		"cd_shave": 0.0,
		"armor_restore": 0.0,
		"haste_sec": 0.0,
		"is_centennial_sovereign": false,
		"timeline_event": false,
		"sfx": "",
		"popup_en": "",
		"popup_th": "",
	}

	if cnt >= TIER3_COUNT and prev_tier < 3:
		_highest_tier_by_actor[actor_id] = 3
		tier3_sovereign_unlocks += 1
		res["tier"] = 3
		res["bonus_shards"] = TIER3_SHARDS
		res["bonus_oc"] = TIER3_OC
		res["cd_shave"] = TIER3_CD_SHAVE
		res["armor_restore"] = TIER3_ARMOR
		res["haste_sec"] = TIER3_HASTE_SEC
		res["is_centennial_sovereign"] = true
		res["timeline_event"] = true
		res["sfx"] = "centennial_mastery_fanfare"
		res["popup_en"] = "👑 CENTENNIAL ISLAND SOVEREIGN (10 Landmarks)! (+125 Shards • +30% OC • +250 Armor • Full Refresh!)"
		res["popup_th"] = "👑 จ้าวแห่งเกาะฉลองครบรอบ 100 (10 แลนด์มาร์ก)! (+125 Shards • +30% OC • +250 เกราะ • รีเซ็ตสกิล!)"
	elif cnt >= TIER2_COUNT and prev_tier < 2:
		_highest_tier_by_actor[actor_id] = 2
		tier2_unlocks += 1
		res["tier"] = 2
		res["bonus_shards"] = TIER2_SHARDS
		res["bonus_oc"] = TIER2_OC
		res["cd_shave"] = TIER2_CD_SHAVE
		res["armor_restore"] = TIER2_ARMOR
		res["timeline_event"] = true
		res["sfx"] = "landmark_pilgrimage_chime"
		res["popup_en"] = "🧭 Horizon Wayfarer (6 Landmarks)! (+75 Shards • +20% OC • +150 Armor • -3s CDs)"
		res["popup_th"] = "🧭 นักเดินทางขอบฟ้า (6 แลนด์มาร์ก)! (+75 Shards • +20% OC • +150 เกราะ • -3 วิ CD)"
	elif cnt >= TIER1_COUNT and prev_tier < 1:
		_highest_tier_by_actor[actor_id] = 1
		tier1_unlocks += 1
		res["tier"] = 1
		res["bonus_shards"] = TIER1_SHARDS
		res["bonus_oc"] = TIER1_OC
		res["cd_shave"] = TIER1_CD_SHAVE
		res["sfx"] = "landmark_pilgrimage_chime"
		res["popup_en"] = "🗺️ Island Trailblazer (3 Landmarks)! (+40 Shards • +15% OC • -2s CDs)"
		res["popup_th"] = "🗺️ นักบุกเบิกเกาะ (3 แลนด์มาร์ก)! (+40 Shards • +15% OC • -2 วิ CD)"
	return res


func should_play_landmark_ambient(actor_id: int, landmark_key: String, now_sec: float) -> bool:
	var ck: String = "%d:%s" % [actor_id, landmark_key]
	if now_sec < float(_ambient_cd_until.get(ck, -999.0)):
		return false
	_ambient_cd_until[ck] = now_sec + LANDMARK_AMBIENT_CD
	return true


func record_bounty_accepted(_actor_id: int) -> Dictionary:
	bounty_seals_stamped += 1
	return {
		"sfx": "bounty_board_seal_stamp",
		"total_seals": bounty_seals_stamped,
	}


func format_banner_subtitle(title_th: String, count: int, is_en: bool) -> String:
	if is_en:
		return "🌸 Ghibli Pilgrimage (%d/10 Landmarks)" % count
	return "%s • 🌸 สำรวจ Ghibli (%d/10 จุด)" % [title_th, count]


func apply_pilgrimage_rewards(actor: Node, res: Dictionary, match_pace: String, is_en: bool, hud: Node, timeline: MatchTimelineTracker, elapsed_sec: float) -> void:
	if not is_instance_valid(actor) or not bool(res.get("is_new", false)):
		return
	# Honor Round 79 Rule-of-3 BR Consensus: Scenic Mini-POIs never vend free Shards/OC/stat-buffs in BR/Blitz!
	# Full Pilgrimage Mastery stat & shard rewards apply in Cozy Tour ("explore"); BR/Blitz grants pure prestige telemetry & audio!
	var is_cozy: bool = (match_pace == "explore")
	if is_cozy:
		var total_sh: int = int(res.get("bonus_shards", 0))
		if total_sh > 0 and "shards" in actor:
			actor.set("shards", int(actor.get("shards")) + total_sh)
		var total_oc: float = float(res.get("insight_oc", 0.0)) + float(res.get("bonus_oc", 0.0))
		if total_oc > 0.0 and actor.has_method("add_overcharge"):
			actor.call("add_overcharge", total_oc)
		var cd_shave: float = float(res.get("cd_shave", 0.0))
		if cd_shave > 0.0 and actor.has_method("shave_ability_cooldowns"):
			actor.call("shave_ability_cooldowns", cd_shave)
		var arm_add: float = float(res.get("armor_restore", 0.0))
		if arm_add > 0.0 and "armor" in actor and "max_armor" in actor:
			actor.set("armor", minf(float(actor.get("max_armor")), float(actor.get("armor")) + arm_add))
		var haste_sec: float = float(res.get("haste_sec", 0.0))
		if haste_sec > 0.0 and "_speed_boost_timer" in actor:
			actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), haste_sec))
	var tier: int = int(res.get("tier", 0))
	if tier > 0:
		var sfx_nm: String = String(res.get("sfx", ""))
		if not sfx_nm.is_empty():
			AudioManager.play_sfx(sfx_nm, -1.0 if tier >= 3 else -2.0)
		if hud != null and hud.has_method("push_combat_popup"):
			var msg: String = ""
			if is_cozy:
				msg = String(res.get("popup_en" if is_en else "popup_th", ""))
			else:
				if tier >= 3:
					msg = "👑 CENTENNIAL ISLAND SOVEREIGN (10 Landmarks Discovered!)" if is_en else "👑 จ้าวแห่งเกาะฉลองครบรอบ 100 (สำรวจครบ 10 แลนด์มาร์ก!)"
				elif tier == 2:
					msg = "🧭 Horizon Wayfarer (6 Landmarks Discovered!)" if is_en else "🧭 นักเดินทางขอบฟ้า (สำรวจครบ 6 แลนด์มาร์ก!)"
				else:
					msg = "🗺️ Island Trailblazer (3 Landmarks Discovered!)" if is_en else "🗺️ นักบุกเบิกเกาะ (สำรวจครบ 3 แลนด์มาร์ก!)"
			var col: Color = Color(1.0, 0.88, 0.36) if tier >= 3 else Color(0.56, 0.96, 0.84)
			hud.call("push_combat_popup", msg, col)
		if bool(res.get("timeline_event", false)) and timeline != null:
			var t_en: String = "Centennial Sovereign (10 Landmarks)" if tier >= 3 else "Horizon Wayfarer (6 Landmarks)"
			var t_th: String = "จ้าวแห่งเกาะครบรอบ 100 (10 แลนด์มาร์ก)" if tier >= 3 else "นักเดินทางขอบฟ้า (6 แลนด์มาร์ก)"
			timeline.record_event("milestone", elapsed_sec, t_en, t_th, 4 if tier >= 3 else 3)


func check_skyline_ambient(actor: Node3D, wb: Node, now_sec: float) -> String:
	if not is_instance_valid(actor) or wb == null:
		return ""
	var aid: int = int(actor.get("entity_id")) if "entity_id" in actor else 0
	var checks: Array = [
		["lighthouse_node", "coastal_lighthouse", 28.0, "lighthouse_beacon_horn"],
		["clock_tower_node", "royal_clock_belltower", 24.0, "clocktower_centennial_toll"],
	]
	for ch in checks:
		var prop_nm: String = String(ch[0])
		if prop_nm in wb:
			var nd: Variant = wb.get(prop_nm)
			if nd is Node3D and is_instance_valid(nd):
				var rad: float = float(ch[2])
				if actor.global_position.distance_squared_to((nd as Node3D).global_position) <= rad * rad:
					var lkey: String = String(ch[1])
					if should_play_landmark_ambient(aid, lkey, now_sec):
						var sfx_id: String = String(ch[3])
						AudioManager.play_sfx_3d(sfx_id, (nd as Node3D).global_position + Vector3(0.0, 4.0, 0.0), -2.5)
						return sfx_id
	if "catbus_stops" in wb:
		var stops: Array = wb.get("catbus_stops") as Array
		for si in range(stops.size()):
			var st_nd: Variant = stops[si]
			if st_nd is Node3D and is_instance_valid(st_nd):
				if actor.global_position.distance_squared_to((st_nd as Node3D).global_position) <= 16.0 * 16.0:
					if should_play_landmark_ambient(aid, "catbus_stop_%d" % si, now_sec):
						AudioManager.play_sfx_3d("catbus_bell_arrival", (st_nd as Node3D).global_position + Vector3(0.0, 2.2, 0.0), -2.5)
						return "catbus_bell_arrival"
	return ""


func get_telemetry_summary() -> Dictionary:
	return {
		"total_landmarks_discovered": total_landmarks_discovered,
		"tier1_unlocks": tier1_unlocks,
		"tier2_unlocks": tier2_unlocks,
		"tier3_sovereign_unlocks": tier3_sovereign_unlocks,
		"bounty_seals_stamped": bounty_seals_stamped,
	}
