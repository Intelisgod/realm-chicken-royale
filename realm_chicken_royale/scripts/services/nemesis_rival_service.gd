class_name NemesisRivalService
extends RefCounted

## Round 97 (Phase 5 v1.1 Sprint 5): Nemesis & Rival Grudge + King-Slayer Telemetry Service.
## Pure RefCounted combat rivalry tracker with zero network calls.
## Tracks pairwise damage, marks Nemesis Rivals (>= 220 DMG taken), rewards Revenge (+90 Shards / +20% OC),
## tracks King-Slayer dethronements, and formats concise EN/TH Post-Match Rivalry summaries.

const NEMESIS_MARK_DMG_THRESHOLD: float = 220.0
const NEMESIS_AVENGE_SHARDS: int = 90
const NEMESIS_AVENGE_OC: float = 20.0

var _dmg_taken: Dictionary = {} # victim_id -> { attacker_id: float }
var _names: Dictionary = {} # entity_id -> String
var _nemesis_of: Dictionary = {} # player_id -> nemesis_entity_id
var _avenged_by: Dictionary = {} # player_id -> Array[String]
var _king_slays_by: Dictionary = {} # player_id -> int


func reset() -> void:
	_dmg_taken.clear()
	_names.clear()
	_nemesis_of.clear()
	_avenged_by.clear()
	_king_slays_by.clear()


func record_damage(attacker_id: int, victim_id: int, dmg: float, attacker_name: String = "") -> Dictionary:
	if dmg <= 0.0 or attacker_id <= 0 or victim_id <= 0 or attacker_id == victim_id:
		return {"newly_marked": false, "nemesis_id": -1, "nemesis_name": "", "total_dmg": 0.0}
	if not attacker_name.is_empty():
		_names[attacker_id] = attacker_name
	if not _dmg_taken.has(victim_id):
		_dmg_taken[victim_id] = {}
	var vmap: Dictionary = _dmg_taken[victim_id] as Dictionary
	var prev_tot: float = float(vmap.get(attacker_id, 0.0))
	var new_tot: float = prev_tot + dmg
	vmap[attacker_id] = new_tot

	# Re-evaluate top nemesis candidate for victim_id
	var cur_nem: int = int(_nemesis_of.get(victim_id, -1))
	var cur_nem_dmg: float = float(vmap.get(cur_nem, 0.0)) if cur_nem > 0 else 0.0
	var newly_marked := false
	if new_tot >= NEMESIS_MARK_DMG_THRESHOLD and attacker_id != cur_nem and new_tot > cur_nem_dmg:
		_nemesis_of[victim_id] = attacker_id
		cur_nem = attacker_id
		newly_marked = true
	return {
		"newly_marked": newly_marked,
		"nemesis_id": cur_nem,
		"nemesis_name": String(_names.get(cur_nem, attacker_name)),
		"total_dmg": new_tot,
	}


func record_elimination(killer_id: int, victim_id: int, killer_name: String = "", victim_name: String = "", victim_was_king: bool = false) -> Dictionary:
	if not killer_name.is_empty():
		_names[killer_id] = killer_name
	if not victim_name.is_empty():
		_names[victim_id] = victim_name

	var avenged := false
	var king_slayer := false
	var bonus_shards := 0
	var bonus_oc := 0.0

	if killer_id > 0 and victim_id > 0 and killer_id != victim_id:
		var k_nem: int = int(_nemesis_of.get(killer_id, -1))
		if k_nem == victim_id:
			avenged = true
			bonus_shards += NEMESIS_AVENGE_SHARDS
			bonus_oc += NEMESIS_AVENGE_OC
			_nemesis_of.erase(killer_id)
			if not _avenged_by.has(killer_id):
				_avenged_by[killer_id] = []
			var av_arr: Array = _avenged_by[killer_id] as Array
			av_arr.append(victim_name if not victim_name.is_empty() else String(_names.get(victim_id, "Rival")))
		if victim_was_king:
			king_slayer = true
			_king_slays_by[killer_id] = int(_king_slays_by.get(killer_id, 0)) + 1
		# Mark killer as victim's active nemesis for Duo/Duel grudge telemetry
		_nemesis_of[victim_id] = killer_id

	return {
		"avenged": avenged,
		"king_slayer": king_slayer,
		"bonus_shards": bonus_shards,
		"bonus_oc": bonus_oc,
		"victim_name": victim_name,
		"killer_name": killer_name,
	}


func get_nemesis_info(player_id: int) -> Dictionary:
	var nem_id: int = int(_nemesis_of.get(player_id, -1))
	var nem_name: String = String(_names.get(nem_id, "")) if nem_id > 0 else ""
	var dmg_taken: float = 0.0
	if nem_id > 0 and _dmg_taken.has(player_id):
		dmg_taken = float((_dmg_taken[player_id] as Dictionary).get(nem_id, 0.0))
	var av_arr: Array = _avenged_by.get(player_id, []) as Array
	return {
		"has_nemesis": nem_id > 0,
		"nemesis_id": nem_id,
		"nemesis_name": nem_name,
		"damage_taken": dmg_taken,
		"avenged_count": av_arr.size(),
		"last_avenged_name": String(av_arr[-1]) if not av_arr.is_empty() else "",
		"king_slayer_count": int(_king_slays_by.get(player_id, 0)),
	}


func get_post_match_rivalry_summary(player_id: int, is_en: bool = false) -> String:
	var info: Dictionary = get_nemesis_info(player_id)
	var parts: Array[String] = []
	var av_cnt: int = int(info.get("avenged_count", 0))
	var ks_cnt: int = int(info.get("king_slayer_count", 0))
	if av_cnt > 0:
		var last_av: String = String(info.get("last_avenged_name", "Rival"))
		if is_en:
			parts.append("⚔️ Nemesis Avenged: %s (+%d Shards)" % [last_av, av_cnt * NEMESIS_AVENGE_SHARDS])
		else:
			parts.append("⚔️ ล้างแค้นคู่ปรับสำเร็จ: %s (+%d Shards)" % [last_av, av_cnt * NEMESIS_AVENGE_SHARDS])
	elif bool(info.get("has_nemesis", false)):
		var nm: String = String(info.get("nemesis_name", "Rival"))
		var dt: int = int(round(float(info.get("damage_taken", 0.0))))
		if is_en:
			parts.append("🎯 Arch-Rival: %s (%d DMG taken)" % [nm, dt])
		else:
			parts.append("🎯 คู่ปรับตัวฉกาจ: %s (รับดาเมจ %d)" % [nm, dt])
	if ks_cnt > 0:
		if is_en:
			parts.append("👑 King-Slayer x%d" % ks_cnt)
		else:
			parts.append("👑 ผู้โค่นราชา x%d" % ks_cnt)
	return "  •  ".join(parts)
