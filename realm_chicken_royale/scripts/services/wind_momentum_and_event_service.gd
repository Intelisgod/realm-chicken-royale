class_name WindMomentumAndEventService
extends RefCounted

# Round 99 (Phase 5 / v1.1 Sprint 7 — Pre-Centennial Sprint):
# Pure RefCounted gameplay service coordinating Wind-Gate & Watchtower Updraft
# Gale Momentum Chains (Tier 1 -> Tier 2 -> Tier 3 with 8s same-source anti-farm),
# Realm Event Contest Mastery (Cursed Golden Vault & Starfall Meteor Core surges +
# First-Claimer bonus), and Ancient Monument Resonance chime throttling.
# Strictly deterministic & network-free (zero network annotations).

const WIND_CHAIN_WINDOW_SEC: float = 22.0
const WIND_SAME_SOURCE_CD_SEC: float = 8.0
const WIND_TIER1_OC: float = 8.0
const WIND_TIER2_OC: float = 12.0
const WIND_TIER2_CD_SHAVE: float = 2.0
const WIND_TIER3_OC: float = 15.0
const WIND_TIER3_CD_SHAVE: float = 3.0
const WIND_TIER3_SHARDS: int = 35

const EVENT_SURGE_OC: float = 20.0
const EVENT_SURGE_CD_SHAVE: float = 2.5
const EVENT_FIRST_CLAIM_SHARDS: int = 45
const MONUMENT_CHIME_CD_SEC: float = 14.0

var _chain_state: Dictionary = {}         # entity_id -> {tier, last_t, src_times}
var _first_event_claimed: bool = false
var _monument_chime_last: Dictionary = {} # entity_id -> float last chime sec

var wind_chains_triggered: int = 0
var max_wind_chain: int = 0
var gale_masteries_reached: int = 0
var vaults_unlocked: int = 0
var starfalls_claimed: int = 0
var monument_chimes_played: int = 0


func reset() -> void:
	_chain_state.clear()
	_first_event_claimed = false
	_monument_chime_last.clear()
	wind_chains_triggered = 0
	max_wind_chain = 0
	gale_masteries_reached = 0
	vaults_unlocked = 0
	starfalls_claimed = 0
	monument_chimes_played = 0


func get_active_chain_tier(entity_id: int, now_sec: float) -> int:
	if not _chain_state.has(entity_id):
		return 0
	var st: Dictionary = _chain_state[entity_id] as Dictionary
	if now_sec - float(st.get("last_t", -9999.0)) > WIND_CHAIN_WINDOW_SEC:
		return 0
	return int(st.get("tier", 0))


func record_wind_traversal(entity_id: int, source_key: String, now_sec: float) -> Dictionary:
	var st: Dictionary = _chain_state.get(entity_id, {"tier": 0, "last_t": -9999.0, "src_times": {}}) as Dictionary
	var src_times: Dictionary = st.get("src_times", {}) as Dictionary
	var prev_src_t: float = float(src_times.get(source_key, -9999.0))
	var cur_tier: int = get_active_chain_tier(entity_id, now_sec)
	if now_sec - prev_src_t < WIND_SAME_SOURCE_CD_SEC:
		return {
			"triggered": false,
			"on_source_cd": true,
			"tier": cur_tier,
			"oc_gain": 0.0,
			"cd_shave": 0.0,
			"bonus_shards": 0,
			"is_max_tier": false,
			"sfx": "",
			"popup_en": "",
			"popup_th": ""
		}

	var next_tier: int = mini(3, cur_tier + 1) if cur_tier > 0 else 1
	src_times[source_key] = now_sec
	st["tier"] = next_tier
	st["last_t"] = now_sec
	st["src_times"] = src_times
	_chain_state[entity_id] = st

	wind_chains_triggered += 1
	if next_tier > max_wind_chain:
		max_wind_chain = next_tier

	var oc_gain: float = WIND_TIER1_OC
	var cd_shave: float = 0.0
	var bonus_shards: int = 0
	var sfx: String = "wind_chain_chime"
	var pop_en: String = "🍃 Gale Momentum x1! (+8% OC)"
	var pop_th: String = "🍃 โมเมนตัมสายลม x1! (+8% OC)"
	if next_tier == 2:
		oc_gain = WIND_TIER2_OC
		cd_shave = WIND_TIER2_CD_SHAVE
		pop_en = "🌪️ Gale Momentum x2! (+12% OC & -2s CDs)"
		pop_th = "🌪️ โมเมนตัมสายลม x2! (+12% OC & ลดคูลดาวน์ 2 วิ)"
	elif next_tier >= 3:
		oc_gain = WIND_TIER3_OC
		cd_shave = WIND_TIER3_CD_SHAVE
		bonus_shards = WIND_TIER3_SHARDS
		sfx = "gale_chain_max_fanfare"
		gale_masteries_reached += 1
		pop_en = "✨ GALE MASTERY x3! (+15% OC • -3s CDs • +35 Shards!)"
		pop_th = "✨ เจ้าแห่งสายลม x3! (+15% OC • ลดคูลดาวน์ 3 วิ • +35 Shards!)"

	return {
		"triggered": true,
		"on_source_cd": false,
		"tier": next_tier,
		"oc_gain": oc_gain,
		"cd_shave": cd_shave,
		"bonus_shards": bonus_shards,
		"is_max_tier": (next_tier >= 3),
		"sfx": sfx,
		"popup_en": pop_en,
		"popup_th": pop_th
	}


func record_realm_event_claim(entity_id: int, event_type: String) -> Dictionary:
	var is_vault: bool = (event_type == "cursed_vault")
	if is_vault:
		vaults_unlocked += 1
	else:
		starfalls_claimed += 1
	var is_first: bool = not _first_event_claimed
	_first_event_claimed = true
	return {
		"entity_id": entity_id,
		"event_type": event_type,
		"oc_gain": EVENT_SURGE_OC,
		"cd_shave": EVENT_SURGE_CD_SHAVE,
		"first_claim_bonus": EVENT_FIRST_CLAIM_SHARDS if is_first else 0,
		"is_first_claim": is_first,
		"sfx": "cursed_vault_unseal_gong" if is_vault else "starfall_core_resonance"
	}


func should_play_monument_chime(entity_id: int, now_sec: float) -> bool:
	var last_t: float = float(_monument_chime_last.get(entity_id, -9999.0))
	if now_sec - last_t >= MONUMENT_CHIME_CD_SEC:
		_monument_chime_last[entity_id] = now_sec
		monument_chimes_played += 1
		return true
	return false


func get_telemetry_summary() -> Dictionary:
	return {
		"wind_chains_triggered": wind_chains_triggered,
		"max_wind_chain": max_wind_chain,
		"gale_masteries_reached": gale_masteries_reached,
		"vaults_unlocked": vaults_unlocked,
		"starfalls_claimed": starfalls_claimed,
		"monument_chimes_played": monument_chimes_played
	}
