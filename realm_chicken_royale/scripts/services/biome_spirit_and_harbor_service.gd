class_name BiomeSpiritAndHarborService
extends RefCounted

# Round 103 — Pure RefCounted Forest Stag Spirit & Coastal Sanctuary Hospitality Service (ZERO network annotations).
# Honors Round 79 Rule-of-3 Consensus:
#   - Cozy Tour ("explore"): Onsen Thermal Soak (+120 HP) & Koriko Bakery Fresh Loaf (+25 Shards / 3.5s Stride) active!
#   - BR / Blitz: Sanctuary visits play pure spatial Ghibli chimes (ZERO free Mini-POI heal/shard handout!).
#   - ALL Modes (Combat Mastery):
#       1) Forest Stag Spirit Bloom pulse (20s CD) & Shishigami Verdant Grace victory reward (+180 Armor, +200 HP, 3s Breeze)
#       2) Coastal Sea-Breeze Flanking (Slide/Glider near Harbor Pier / Sky Airship Dock -> -1.5s Move CD, 1.6s Breeze, 14s CD)

const STAG_BLOOM_CD := 20.0
const STAG_VICTORY_ARMOR := 180.0
const STAG_VICTORY_HP := 200.0
const STAG_VICTORY_BREEZE_SEC := 3.0

const ONSEN_SOAK_CD := 18.0
const ONSEN_COZY_HEAL := 120.0
const BAKERY_LOAF_CD := 30.0
const BAKERY_COZY_SHARDS := 25
const BAKERY_COZY_STRIDE_SEC := 3.5
const SANCTUARY_CHIME_CD := 24.0
const HARBOR_AMBIENT_CD := 26.0
const COASTAL_FLANK_CD := 14.0
const COASTAL_FLANK_CD_SHAVE := 1.5
const COASTAL_FLANK_BREEZE_SEC := 1.6

var _stag_bloom_cd_until: Dictionary = {} # boss_id -> float
var _site_cd_until: Dictionary = {} # "actor_id:site_key" -> float
var _flank_cd_until: Dictionary = {} # actor_id -> float

var stag_blooms_triggered: int = 0
var stag_victories_blessed: int = 0
var onsen_soaks_triggered: int = 0
var bakery_visits_triggered: int = 0
var coastal_flanks_triggered: int = 0


func reset() -> void:
	_stag_bloom_cd_until.clear()
	_site_cd_until.clear()
	_flank_cd_until.clear()
	stag_blooms_triggered = 0
	stag_victories_blessed = 0
	onsen_soaks_triggered = 0
	bakery_visits_triggered = 0
	coastal_flanks_triggered = 0


func trigger_forest_stag_bloom(boss_id: int, now_sec: float) -> Dictionary:
	if now_sec < float(_stag_bloom_cd_until.get(boss_id, -999.0)):
		return {"triggered": false, "on_cd": true}
	_stag_bloom_cd_until[boss_id] = now_sec + STAG_BLOOM_CD
	stag_blooms_triggered += 1
	return {
		"triggered": true,
		"sfx": "forest_stag_bloom_chime",
		"vfx_color": Color(0.28, 0.96, 0.62),
		"popup_en": "🦌 SHISHIGAMI ANTLER BLOOM! (Emerald Spirit Dew Radiance!)",
		"popup_th": "🦌 กวางเทพเจ้าป่าผลิบาน! (ละอองพฤกษามรกตส่องสว่าง!)",
	}


func record_forest_stag_victory(_victor_id: int) -> Dictionary:
	stag_victories_blessed += 1
	return {
		"armor_restore": STAG_VICTORY_ARMOR,
		"hp_restore": STAG_VICTORY_HP,
		"breeze_sec": STAG_VICTORY_BREEZE_SEC,
		"sfx": "forest_stag_bloom_chime",
		"popup_en": "🦌 SHISHIGAMI VERDANT GRACE! (+180 Armor • +200 HP • 3s Breeze!)",
		"popup_th": "🦌 พรพฤกษาแห่งกวางเทพ! (+180 เกราะ • +200 HP • วิ่งไว 3 วิ!)",
	}


func apply_forest_stag_victory(victor: Node, is_en: bool, hud: Node, timeline: MatchTimelineTracker, elapsed_sec: float) -> Dictionary:
	if not is_instance_valid(victor):
		return {}
	var aid: int = int(victor.get("entity_id")) if "entity_id" in victor else 0
	var res: Dictionary = record_forest_stag_victory(aid)
	if "armor" in victor and "max_armor" in victor:
		victor.set("armor", minf(float(victor.get("max_armor")), float(victor.get("armor")) + float(res["armor_restore"])))
	if "hp" in victor and "max_hp" in victor:
		victor.set("hp", minf(float(victor.get("max_hp")), float(victor.get("hp")) + float(res["hp_restore"])))
	if "_speed_boost_timer" in victor:
		victor.set("_speed_boost_timer", maxf(float(victor.get("_speed_boost_timer")), float(res["breeze_sec"])))
	AudioManager.play_sfx(String(res["sfx"]), -1.2)
	var is_lp: bool = bool(victor.get("is_local_player")) if "is_local_player" in victor else false
	if is_lp and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", String(res["popup_en" if is_en else "popup_th"]), Color(0.32, 0.96, 0.66))
	if is_lp and timeline != null:
		timeline.record_event("boss_slain", elapsed_sec, "Shishigami Stag Vanquished!", "พิชิตกวางเทพเจ้าป่า!", 4)
	return res


func evaluate_coastal_flank(actor_id: int, is_near_harbor: bool, now_sec: float) -> Dictionary:
	if not is_near_harbor:
		return {"triggered": false, "too_far": true}
	if now_sec < float(_flank_cd_until.get(actor_id, -999.0)):
		return {"triggered": false, "on_cd": true}
	_flank_cd_until[actor_id] = now_sec + COASTAL_FLANK_CD
	coastal_flanks_triggered += 1
	return {
		"triggered": true,
		"move_cd_shave": COASTAL_FLANK_CD_SHAVE,
		"breeze_sec": COASTAL_FLANK_BREEZE_SEC,
		"sfx": "harbor_bell_gull_chime",
		"popup_en": "⛵ SEA-BREEZE FLANK! (-1.5s Move CD • Coastal Tailwind!)",
		"popup_th": "⛵ ลมทะเลหนุนหลัง! (-1.5 วิ CD เคลื่อนที่ • วิ่งไวรับลม!)",
	}


func evaluate_sanctuary_visit(actor_id: int, site_key: String, match_pace: String, now_sec: float) -> Dictionary:
	var ck: String = "%d:%s" % [actor_id, site_key]
	if now_sec < float(_site_cd_until.get(ck, -999.0)):
		return {"triggered": false, "on_cd": true}
	var is_cozy: bool = (match_pace == "explore")
	match site_key:
		"yuzu_onsen":
			_site_cd_until[ck] = now_sec + ONSEN_SOAK_CD
			onsen_soaks_triggered += 1
			return {
				"triggered": true,
				"sfx": "onsen_steam_soak",
				"hp_restore": ONSEN_COZY_HEAL if is_cozy else 0.0,
				"popup_en": "♨️ Yuzu Onsen Soak! (+120 HP Warm Spring Restoration)" if is_cozy else "",
				"popup_th": "♨️ แช่บ่อน้ำพุร้อนส้มยูซุ! (+120 HP ฟื้นพลังอบอุ่น)" if is_cozy else "",
			}
		"seaside_bakery":
			_site_cd_until[ck] = now_sec + BAKERY_LOAF_CD
			bakery_visits_triggered += 1
			return {
				"triggered": true,
				"sfx": "bakery_hearth_chime",
				"bonus_shards": BAKERY_COZY_SHARDS if is_cozy else 0,
				"stride_sec": BAKERY_COZY_STRIDE_SEC if is_cozy else 0.0,
				"popup_en": "🥐 Koriko Bakery Warm Loaf! (+25 Shards • Cheerful Stride)" if is_cozy else "",
				"popup_th": "🥐 ขนมปังอุ่นร้านกิกิริมทะเล! (+25 Shards • วิ่งสดชื่น)" if is_cozy else "",
			}
		"spirit_bathhouse":
			_site_cd_until[ck] = now_sec + SANCTUARY_CHIME_CD
			return {"triggered": true, "sfx": "spirit_bathhouse_gong"}
		"sakura_pavilion":
			_site_cd_until[ck] = now_sec + SANCTUARY_CHIME_CD
			return {"triggered": true, "sfx": "forest_stag_bloom_chime"}
		"harbor_pier", "airship_dock":
			_site_cd_until[ck] = now_sec + HARBOR_AMBIENT_CD
			return {"triggered": true, "sfx": "harbor_bell_gull_chime"}
		_:
			return {"triggered": false}


func check_coastal_and_sanctuary_ambiance(actor: Node3D, wb: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node) -> String:
	if not is_instance_valid(actor) or wb == null:
		return ""
	var aid: int = int(actor.get("entity_id")) if "entity_id" in actor else 0
	var sites: Array = [
		["onsen_pool_node", "yuzu_onsen", 7.8],
		["seaside_bakery_node", "seaside_bakery", 12.5],
		["bathhouse_arch_node", "spirit_bathhouse", 13.5],
		["wind_pavilion_node", "sakura_pavilion", 14.0],
		["harbor_pier_node", "harbor_pier", 18.0],
		["airship_dock_node", "airship_dock", 18.0],
	]
	for st in sites:
		var prop_nm: String = String(st[0])
		if prop_nm in wb:
			var nd: Variant = wb.get(prop_nm)
			if nd is Node3D and is_instance_valid(nd):
				var rad: float = float(st[2])
				if actor.global_position.distance_squared_to((nd as Node3D).global_position) <= rad * rad:
					var sres: Dictionary = evaluate_sanctuary_visit(aid, String(st[1]), match_pace, now_sec)
					if bool(sres.get("triggered", false)):
						var sfx_id: String = String(sres.get("sfx", ""))
						if not sfx_id.is_empty():
							AudioManager.play_sfx_3d(sfx_id, (nd as Node3D).global_position + Vector3(0.0, 2.2, 0.0), -2.5)
						if String(st[1]) == "seaside_bakery" and match_pace == "explore":
							AudioManager.play_sfx_3d("bakery_pastry_heal", (nd as Node3D).global_position + Vector3(0.0, 2.0, 0.0), -4.5)
						var hp_r: float = float(sres.get("hp_restore", 0.0))
						if hp_r > 0.0 and "hp" in actor and "max_hp" in actor:
							actor.set("hp", minf(float(actor.get("max_hp")), float(actor.get("hp")) + hp_r))
						var sh_b: int = int(sres.get("bonus_shards", 0))
						if sh_b > 0 and "shards" in actor:
							actor.set("shards", int(actor.get("shards")) + sh_b)
						var str_s: float = float(sres.get("stride_sec", 0.0))
						if str_s > 0.0 and "_speed_boost_timer" in actor:
							actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), str_s))
						var msg: String = String(sres.get("popup_en" if is_en else "popup_th", ""))
						var is_lp: bool = bool(actor.get("is_local_player")) if "is_local_player" in actor else false
						if is_lp and not msg.is_empty() and hud != null and hud.has_method("push_combat_popup"):
							hud.call("push_combat_popup", msg, Color(0.46, 0.94, 0.86))
						return sfx_id
	return ""


func get_telemetry_summary() -> Dictionary:
	return {
		"stag_blooms_triggered": stag_blooms_triggered,
		"stag_victories_blessed": stag_victories_blessed,
		"onsen_soaks_triggered": onsen_soaks_triggered,
		"bakery_visits_triggered": bakery_visits_triggered,
		"coastal_flanks_triggered": coastal_flanks_triggered,
	}
