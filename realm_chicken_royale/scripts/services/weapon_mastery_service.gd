class_name WeaponMasteryService
extends RefCounted

# Round 101 — Pure RefCounted Class Weapon Mastery & Rhythmic Flow Service (ZERO network annotations).
# Rewards rhythmic weapon mastery across all 4 classes WITHOUT inflating raw single-hit damage:
#   - Warrior  (3 hits / 6.5s): Axe Cleave Flow    (+12% OC, -1.5s CDs, +80 Battle Armor)
#   - Mage     (3 hits / 6.5s): Arcane Harmony     (+14% OC, -1.8s CDs)
#   - Assassin (2 precision hits >=16m or crit / 7.5s): Deadeye Focus (+15% OC, -2.0s CDs)
#   - Hunter   (3 hits / 6.5s): Windstring Tempo   (+14% OC, -1.8s CDs, 2.5s Breeze Pace)
# Mythic / Starforged weapons shorten Flow internal cooldown from 10.0s -> 7.5s and trigger
# a ceremonial unsheathe chime (12.0s anti-spam CD).

const FLOW_WINDOW_DEFAULT := 6.5
const FLOW_WINDOW_ASSASSIN := 7.5
const FLOW_CD_STANDARD := 10.0
const FLOW_CD_MYTHIC := 7.5
const ASSASSIN_PRECISION_DIST := 16.0
const MYTHIC_UNSHEATHE_CD := 12.0

const CLASS_FLOW_SPECS := {
	"warrior": {
		"req_hits": 3, "window": FLOW_WINDOW_DEFAULT,
		"oc_gain": 12.0, "cd_shave": 1.5, "armor_restore": 80.0, "haste_sec": 0.0,
		"sfx": "weapon_flow_warrior_clang",
		"popup_en": "⚔️ AXE CLEAVE FLOW! (+12% OC • -1.5s CDs • +80 Armor)",
		"popup_th": "⚔️ จังหวะขวานศึกต่อเนื่อง! (+12% OC • -1.5 วิ CD • +80 เกราะ)",
	},
	"mage": {
		"req_hits": 3, "window": FLOW_WINDOW_DEFAULT,
		"oc_gain": 14.0, "cd_shave": 1.8, "armor_restore": 0.0, "haste_sec": 0.0,
		"sfx": "weapon_flow_mage_chord",
		"popup_en": "✨ ARCANE HARMONY! (+14% OC • -1.8s CDs)",
		"popup_th": "✨ เวทมนตร์ประสานจังหวะ! (+14% OC • -1.8 วิ CD)",
	},
	"assassin": {
		"req_hits": 2, "window": FLOW_WINDOW_ASSASSIN,
		"oc_gain": 15.0, "cd_shave": 2.0, "armor_restore": 0.0, "haste_sec": 0.0,
		"sfx": "weapon_flow_assassin_ping",
		"popup_en": "🎯 DEADEYE FOCUS! (+15% OC • -2.0s CDs)",
		"popup_th": "🎯 สมาธิสไนเปอร์แม่นยำ! (+15% OC • -2.0 วิ CD)",
	},
	"hunter": {
		"req_hits": 3, "window": FLOW_WINDOW_DEFAULT,
		"oc_gain": 14.0, "cd_shave": 1.8, "armor_restore": 0.0, "haste_sec": 2.5,
		"sfx": "weapon_flow_hunter_twang",
		"popup_en": "🏹 WINDSTRING TEMPO! (+14% OC • -1.8s CDs • Breeze!)",
		"popup_th": "🏹 จังหวะศรสายลม! (+14% OC • -1.8 วิ CD • สายลมเร่ง!)",
	},
}

var _streaks: Dictionary = {} # actor_id -> {cls, count, last_t}
var _flow_cd_until: Dictionary = {} # actor_id -> float
var _flow_triggers_by_actor: Dictionary = {} # actor_id -> int
var _unsheathe_cd_until: Dictionary = {} # actor_id -> float

var total_flow_triggers: int = 0
var mythic_unsheathes_played: int = 0
var triggers_by_class: Dictionary = {"warrior": 0, "mage": 0, "assassin": 0, "hunter": 0}


func reset() -> void:
	_streaks.clear()
	_flow_cd_until.clear()
	_flow_triggers_by_actor.clear()
	_unsheathe_cd_until.clear()
	total_flow_triggers = 0
	mythic_unsheathes_played = 0
	triggers_by_class = {"warrior": 0, "mage": 0, "assassin": 0, "hunter": 0}


func get_actor_flow_count(actor_id: int) -> int:
	return int(_flow_triggers_by_actor.get(actor_id, 0))


func record_weapon_hit(actor_id: int, class_id: String, now_sec: float, is_mythic: bool = false, hit_dist: float = 0.0, is_precision: bool = false) -> Dictionary:
	var cid: String = class_id if CLASS_FLOW_SPECS.has(class_id) else "warrior"
	var spec: Dictionary = CLASS_FLOW_SPECS[cid] as Dictionary
	if now_sec < float(_flow_cd_until.get(actor_id, -999.0)):
		return {"triggered": false, "on_cd": true, "streak": 0, "class_id": cid}
	# Assassin Deadeye Focus counts only long-range (>=16m) or headshot/crit precision hits!
	if cid == "assassin" and (not is_precision) and hit_dist < ASSASSIN_PRECISION_DIST:
		return {"triggered": false, "on_cd": false, "precision_missed": true, "streak": 0, "class_id": cid}

	var win: float = float(spec["window"])
	var prev: Dictionary = _streaks.get(actor_id, {}) as Dictionary
	var streak: int = 1
	if String(prev.get("cls", "")) == cid and (now_sec - float(prev.get("last_t", -999.0))) <= win:
		streak = int(prev.get("count", 0)) + 1
	var req: int = int(spec["req_hits"])
	if streak < req:
		_streaks[actor_id] = {"cls": cid, "count": streak, "last_t": now_sec}
		return {"triggered": false, "on_cd": false, "streak": streak, "req": req, "class_id": cid}

	# Trigger Class Weapon Flow!
	_streaks.erase(actor_id)
	var cd_dur: float = FLOW_CD_MYTHIC if is_mythic else FLOW_CD_STANDARD
	_flow_cd_until[actor_id] = now_sec + cd_dur
	total_flow_triggers += 1
	triggers_by_class[cid] = int(triggers_by_class.get(cid, 0)) + 1
	var actor_cnt: int = int(_flow_triggers_by_actor.get(actor_id, 0)) + 1
	_flow_triggers_by_actor[actor_id] = actor_cnt
	return {
		"triggered": true,
		"on_cd": false,
		"class_id": cid,
		"streak": streak,
		"actor_flow_count": actor_cnt,
		"timeline_milestone": (actor_cnt == 3),
		"cd_applied": cd_dur,
		"oc_gain": float(spec["oc_gain"]),
		"cd_shave": float(spec["cd_shave"]),
		"armor_restore": float(spec["armor_restore"]),
		"haste_sec": float(spec["haste_sec"]),
		"sfx": String(spec["sfx"]),
		"popup_en": String(spec["popup_en"]),
		"popup_th": String(spec["popup_th"]),
	}


func should_play_mythic_unsheathe(actor_id: int, now_sec: float) -> bool:
	if now_sec < float(_unsheathe_cd_until.get(actor_id, -999.0)):
		return false
	_unsheathe_cd_until[actor_id] = now_sec + MYTHIC_UNSHEATHE_CD
	mythic_unsheathes_played += 1
	return true


func apply_weapon_flow(actor: Node, fres: Dictionary, is_en: bool, hud: Node, timeline: MatchTimelineTracker, elapsed_sec: float) -> void:
	if not is_instance_valid(actor) or not bool(fres.get("triggered", false)):
		return
	var oc_add: float = float(fres.get("oc_gain", 0.0))
	if oc_add > 0.0 and actor.has_method("add_overcharge"):
		actor.call("add_overcharge", oc_add)
	var cd_sh: float = float(fres.get("cd_shave", 0.0))
	if cd_sh > 0.0 and actor.has_method("shave_ability_cooldowns"):
		actor.call("shave_ability_cooldowns", cd_sh)
	var arm_add: float = float(fres.get("armor_restore", 0.0))
	if arm_add > 0.0 and "armor" in actor and "max_armor" in actor:
		actor.set("armor", minf(float(actor.get("max_armor")), float(actor.get("armor")) + arm_add))
	var h_sec: float = float(fres.get("haste_sec", 0.0))
	if h_sec > 0.0 and "_speed_boost_timer" in actor:
		actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), h_sec))
	var is_lp: bool = bool(actor.get("is_local_player")) if "is_local_player" in actor else false
	var sfx_nm: String = String(fres.get("sfx", ""))
	if not sfx_nm.is_empty():
		if is_lp:
			AudioManager.play_sfx(sfx_nm, -2.0)
		elif actor is Node3D:
			AudioManager.play_sfx_3d(sfx_nm, (actor as Node3D).global_position + Vector3(0.0, 1.4, 0.0), -4.5)
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", String(fres.get("popup_en" if is_en else "popup_th", "")), Color(1.0, 0.88, 0.42))
	if is_lp and bool(fres.get("timeline_milestone", false)) and timeline != null:
		timeline.record_event("milestone", elapsed_sec, "Weapon Flow Master (3x)", "ปรมาจารย์จังหวะอาวุธ (3x)", 3)


func get_telemetry_summary() -> Dictionary:
	return {
		"total_flow_triggers": total_flow_triggers,
		"mythic_unsheathes_played": mythic_unsheathes_played,
		"triggers_by_class": triggers_by_class.duplicate(),
	}
