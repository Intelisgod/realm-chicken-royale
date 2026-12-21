class_name BossAndChickenTacticsService
extends RefCounted

# Round 102 — Pure RefCounted Boss Weakpoint Stagger-Break & Chicken Clutch Heroics Service (ZERO network annotations).
# 1. World Boss Weakpoint Stagger-Break:
#      3 BossCore weakpoint crits within 12.0s shatter the core (2.6s Boss Stagger, 22.0s boss immunity CD,
#      +18% OC, -2.5s Q/Shift/F CDs, +35 Shards, Match Timeline Highlight & boss_core_shatter_break SFX!)
# 2. Chicken Clutch Adrenaline & Triumphant Revive:
#      - Final <=3.0s of Chicken survival grants once-per-down Second Wind (1.8s sprint + chicken_clutch_adrenaline)
#      - Surviving Chicken -> Human grants Clutch Survivor (+150 Comeback Armor, -2.0s move CD + chicken_revive_triumph)
# 3. Golden Chicken Trophy Pickup Telemetry (trophy_pickup_gleam) & Catbus/Laputa Sanctuary Chime (24s CD)

const WEAKPOINT_HITS_REQUIRED := 3
const WEAKPOINT_WINDOW_SEC := 12.0
const BOSS_STAGGER_DUR := 2.6
const BOSS_STAGGER_IMMUNITY_CD := 22.0
const STAGGER_OC_GAIN := 18.0
const STAGGER_CD_SHAVE := 2.5
const STAGGER_SHARD_BONUS := 35

const CHICKEN_CLUTCH_THRESHOLD_SEC := 3.0
const CHICKEN_CLUTCH_GRACE_IFRAMES := 0.45
const CHICKEN_REVIVE_ARMOR := 150.0
const CHICKEN_REVIVE_MOVE_SHAVE := 2.0

const SANCTUARY_CHIME_CD := 24.0

var _boss_wp_hits: Dictionary = {} # boss_id -> {count, last_t}
var _boss_immune_until: Dictionary = {} # boss_id -> float
var _chicken_clutch_used: Dictionary = {} # actor_id -> bool
var _sanctuary_cd_until: Dictionary = {} # "actor_id:key" -> float

var boss_staggers_triggered: int = 0
var chicken_clutches_triggered: int = 0
var chicken_revives_triumphant: int = 0
var trophies_gleamed: int = 0


func reset() -> void:
	_boss_wp_hits.clear()
	_boss_immune_until.clear()
	_chicken_clutch_used.clear()
	_sanctuary_cd_until.clear()
	boss_staggers_triggered = 0
	chicken_clutches_triggered = 0
	chicken_revives_triumphant = 0
	trophies_gleamed = 0


func record_boss_weakpoint_hit(boss_id: int, now_sec: float) -> Dictionary:
	if now_sec < float(_boss_immune_until.get(boss_id, -999.0)):
		return {"shattered": false, "immune": true, "hits": 0}
	var prev: Dictionary = _boss_wp_hits.get(boss_id, {}) as Dictionary
	var cnt: int = 1
	if (now_sec - float(prev.get("last_t", -999.0))) <= WEAKPOINT_WINDOW_SEC:
		cnt = int(prev.get("count", 0)) + 1
	if cnt < WEAKPOINT_HITS_REQUIRED:
		_boss_wp_hits[boss_id] = {"count": cnt, "last_t": now_sec}
		return {"shattered": false, "immune": false, "hits": cnt, "required": WEAKPOINT_HITS_REQUIRED}
	_boss_wp_hits.erase(boss_id)
	_boss_immune_until[boss_id] = now_sec + BOSS_STAGGER_IMMUNITY_CD
	boss_staggers_triggered += 1
	return {
		"shattered": true,
		"immune": false,
		"hits": cnt,
		"stagger_sec": BOSS_STAGGER_DUR,
		"oc_gain": STAGGER_OC_GAIN,
		"cd_shave": STAGGER_CD_SHAVE,
		"bonus_shards": STAGGER_SHARD_BONUS,
		"sfx": "boss_core_shatter_break",
		"popup_en": "💥 BOSS CORE SHATTERED! (2.6s Stagger • +18% OC • -2.5s CDs • +35 Shards!)",
		"popup_th": "💥 ทำลายแกนคริสตัลบอสแตก! (ชะงัก 2.6 วิ • +18% OC • -2.5 วิ CD • +35 Shards!)",
	}


func reset_chicken_down_state(actor_id: int) -> void:
	_chicken_clutch_used.erase(actor_id)


func evaluate_chicken_clutch(actor_id: int, time_remaining: float) -> Dictionary:
	if time_remaining <= 0.0 or time_remaining > CHICKEN_CLUTCH_THRESHOLD_SEC:
		return {"triggered": false}
	if bool(_chicken_clutch_used.get(actor_id, false)):
		return {"triggered": false, "already_used": true}
	_chicken_clutch_used[actor_id] = true
	chicken_clutches_triggered += 1
	return {
		"triggered": true,
		"dash_reset": true,
		"grace_iframes": CHICKEN_CLUTCH_GRACE_IFRAMES,
		"sfx": "chicken_clutch_adrenaline",
		"popup_en": "🐥 SECOND WIND CLUTCH! (Final 3s Dash Reset & Feather Grace!)",
		"popup_th": "🐥 แรงฮึดน้องไก่เฮือกสุดท้าย! (รีเซ็ตพุ่ง & อมตะขนนก 3 วิสุดท้าย!)",
	}


func record_chicken_revive_triumph(actor_id: int) -> Dictionary:
	_chicken_clutch_used.erase(actor_id)
	chicken_revives_triumphant += 1
	return {
		"armor_restore": CHICKEN_REVIVE_ARMOR,
		"move_cd_shave": CHICKEN_REVIVE_MOVE_SHAVE,
		"sfx": "chicken_revive_triumph",
		"popup_en": "🔥 CLUTCH SURVIVOR! (+150 Comeback Armor • -2s Movement CD!)",
		"popup_th": "🔥 รอดตายคืนร่างสุดปาฏิหาริย์! (+150 เกราะคืนชีพ • -2 วิ CD เคลื่อนที่!)",
	}


func record_trophy_gleam() -> Dictionary:
	trophies_gleamed += 1
	return {"sfx": "trophy_pickup_gleam", "total": trophies_gleamed}


func should_play_sanctuary_chime(actor_id: int, sanctuary_key: String, now_sec: float) -> bool:
	var ck: String = "%d:%s" % [actor_id, sanctuary_key]
	if now_sec < float(_sanctuary_cd_until.get(ck, -999.0)):
		return false
	_sanctuary_cd_until[ck] = now_sec + SANCTUARY_CHIME_CD
	return true


func apply_boss_stagger_rewards(attacker: Node, sres: Dictionary, is_en: bool, hud: Node, timeline: MatchTimelineTracker, elapsed_sec: float) -> void:
	if not is_instance_valid(attacker) or not bool(sres.get("shattered", false)):
		return
	var sh: int = int(sres.get("bonus_shards", 0))
	if sh > 0 and "shards" in attacker:
		attacker.set("shards", int(attacker.get("shards")) + sh)
	var oc_add: float = float(sres.get("oc_gain", 0.0))
	var oc_buff: float = float(attacker.get("overcharge_buff_timer")) if "overcharge_buff_timer" in attacker else 0.0
	if oc_add > 0.0 and oc_buff <= 0.0 and attacker.has_method("add_overcharge"):
		attacker.call("add_overcharge", oc_add)
	var cd_sh: float = float(sres.get("cd_shave", 0.0))
	if cd_sh > 0.0 and attacker.has_method("shave_ability_cooldowns"):
		attacker.call("shave_ability_cooldowns", cd_sh)
	var is_lp: bool = bool(attacker.get("is_local_player")) if "is_local_player" in attacker else false
	var sfx_nm: String = String(sres.get("sfx", ""))
	if not sfx_nm.is_empty():
		if is_lp:
			AudioManager.play_sfx(sfx_nm, -1.5)
		elif attacker is Node3D:
			AudioManager.play_sfx_3d(sfx_nm, (attacker as Node3D).global_position, -2.5)
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", String(sres.get("popup_en" if is_en else "popup_th", "")), Color(0.42, 0.94, 1.0))
	if is_lp and timeline != null:
		timeline.record_event("boss_stagger", elapsed_sec, "Boss Core Shattered!", "ทำลายแกนคริสตัลบอส!", 4)


func get_telemetry_summary() -> Dictionary:
	return {
		"boss_staggers_triggered": boss_staggers_triggered,
		"chicken_clutches_triggered": chicken_clutches_triggered,
		"chicken_revives_triumphant": chicken_revives_triumphant,
		"trophies_gleamed": trophies_gleamed,
	}
