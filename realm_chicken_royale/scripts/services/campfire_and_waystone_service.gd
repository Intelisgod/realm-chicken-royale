class_name CampfireAndWaystoneService
extends RefCounted

# Round 98 (Phase 5 / v1.1 Sprint 6):
# Pure RefCounted gameplay service coordinating Campfire Hearth Warmth + Duo/Stoke
# bonuses, Arcane Waystone Phase Stride + Overcharge cooldown guard, Mana Barrel
# Overcharge & Cooldown Surge, and Crystal Fountain sanctuary chime throttling.
# Strictly deterministic & network-free (zero network annotations).

const CAMPFIRE_WARMTH_DWELL_SEC: float = 2.2
const CAMPFIRE_WARMTH_DURATION: float = 25.0
const CAMPFIRE_WARMTH_SPEED_MULT: float = 1.06
const CAMPFIRE_WARMTH_OOC_ARMOR_REGEN: float = 7.5
const CAMPFIRE_WARMTH_OOC_ARMOR_MULT: float = 1.12
const CAMPFIRE_DUO_HEAL_MULT: float = 1.25
const CAMPFIRE_STOKE_COST: int = 15
const CAMPFIRE_STOKE_EXTEND_SEC: float = 10.0
const CAMPFIRE_STOKE_HEAL_MULT: float = 1.50

const WAYSTONE_STRIDE_DURATION: float = 4.5
const WAYSTONE_OC_GAIN: float = 12.0
const WAYSTONE_OC_CD_SEC: float = 15.0

const MANA_BARREL_OC_GAIN: float = 15.0
const MANA_BARREL_CD_SHAVE_SEC: float = 2.0
const MANA_BARREL_SURGE_RADIUS: float = 6.5

const FOUNTAIN_CHIME_CD_SEC: float = 6.0

var _campfire_dwell: Dictionary = {}       # entity_id -> float accumulated dwell sec
var _warmth_until: Dictionary = {}         # entity_id -> float expiry timestamp sec
var _waystone_oc_last: Dictionary = {}     # entity_id -> float last OC timestamp sec
var _fountain_chime_last: Dictionary = {}  # entity_id -> float last sanctuary chime sec

var campfires_warmed: int = 0
var campfires_stoked: int = 0
var waystones_traversed: int = 0
var waystone_oc_grants: int = 0
var mana_surges_triggered: int = 0
var fountain_chimes_played: int = 0


func reset() -> void:
	_campfire_dwell.clear()
	_warmth_until.clear()
	_waystone_oc_last.clear()
	_fountain_chime_last.clear()
	campfires_warmed = 0
	campfires_stoked = 0
	waystones_traversed = 0
	waystone_oc_grants = 0
	mana_surges_triggered = 0
	fountain_chimes_played = 0


func accumulate_campfire_dwell(entity_id: int, dt: float, now_sec: float) -> Dictionary:
	var add_dt: float = maxf(0.0, dt)
	var cur_dwell: float = float(_campfire_dwell.get(entity_id, 0.0)) + add_dt
	var rem: float = get_warmth_remaining(entity_id, now_sec)
	if cur_dwell >= CAMPFIRE_WARMTH_DWELL_SEC:
		_campfire_dwell[entity_id] = 0.0
		if rem <= CAMPFIRE_WARMTH_DURATION - 4.0:
			_warmth_until[entity_id] = now_sec + CAMPFIRE_WARMTH_DURATION
			campfires_warmed += 1
			return {
				"granted_warmth": true,
				"dwell_sec": CAMPFIRE_WARMTH_DWELL_SEC,
				"warmth_remaining": CAMPFIRE_WARMTH_DURATION
			}
		return {
			"granted_warmth": false,
			"dwell_sec": 0.0,
			"warmth_remaining": rem
		}
	_campfire_dwell[entity_id] = cur_dwell
	return {
		"granted_warmth": false,
		"dwell_sec": cur_dwell,
		"warmth_remaining": rem
	}


func clear_campfire_dwell(entity_id: int) -> void:
	_campfire_dwell.erase(entity_id)


func grant_warmth_direct(entity_id: int, now_sec: float, duration_sec: float = CAMPFIRE_WARMTH_DURATION) -> void:
	var prev_end: float = float(_warmth_until.get(entity_id, 0.0))
	var next_end: float = now_sec + maxf(1.0, duration_sec)
	_warmth_until[entity_id] = maxf(prev_end, next_end)
	campfires_warmed += 1


func is_warmth_active(entity_id: int, now_sec: float) -> bool:
	return float(_warmth_until.get(entity_id, 0.0)) > now_sec


func get_warmth_remaining(entity_id: int, now_sec: float) -> float:
	return maxf(0.0, float(_warmth_until.get(entity_id, 0.0)) - now_sec)


func record_campfire_stoke(entity_id: int, now_sec: float) -> Dictionary:
	campfires_stoked += 1
	var prev_end: float = float(_warmth_until.get(entity_id, 0.0))
	_warmth_until[entity_id] = maxf(prev_end, now_sec + CAMPFIRE_WARMTH_DURATION)
	return {
		"cost": CAMPFIRE_STOKE_COST,
		"extend_sec": CAMPFIRE_STOKE_EXTEND_SEC,
		"heal_mult": CAMPFIRE_STOKE_HEAL_MULT
	}


func record_waystone_transit(entity_id: int, now_sec: float) -> Dictionary:
	waystones_traversed += 1
	var last_oc: float = float(_waystone_oc_last.get(entity_id, -9999.0))
	var grant_oc: float = 0.0
	if now_sec - last_oc >= WAYSTONE_OC_CD_SEC:
		_waystone_oc_last[entity_id] = now_sec
		waystone_oc_grants += 1
		grant_oc = WAYSTONE_OC_GAIN
	return {
		"grant_stride": true,
		"stride_dur": WAYSTONE_STRIDE_DURATION,
		"grant_oc": grant_oc,
		"oc_on_cd": (grant_oc <= 0.0)
	}


func record_mana_barrel_burst(entity_id: int) -> Dictionary:
	mana_surges_triggered += 1
	return {
		"oc_gain": MANA_BARREL_OC_GAIN,
		"cd_shave_sec": MANA_BARREL_CD_SHAVE_SEC,
		"entity_id": entity_id
	}


func should_play_fountain_chime(entity_id: int, now_sec: float) -> bool:
	var last_t: float = float(_fountain_chime_last.get(entity_id, -9999.0))
	if now_sec - last_t >= FOUNTAIN_CHIME_CD_SEC:
		_fountain_chime_last[entity_id] = now_sec
		fountain_chimes_played += 1
		return true
	return false


func get_telemetry_summary() -> Dictionary:
	return {
		"campfires_warmed": campfires_warmed,
		"campfires_stoked": campfires_stoked,
		"waystones_traversed": waystones_traversed,
		"waystone_oc_grants": waystone_oc_grants,
		"mana_surges_triggered": mana_surges_triggered,
		"fountain_chimes_played": fountain_chimes_played
	}
