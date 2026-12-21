class_name AlpineAndMoonSanctuaryService
extends RefCounted

# Round 105 — Pure RefCounted Frostpeak Alpine, Aerodrome & Bamboo Moon Sanctuary Service (ZERO network annotations).
# Honors Round 79 Rule-of-3 Consensus:
#   - Cozy Tour ("explore"): Bamboo Moon Blessing (+120 Armor/+15% OC) & Marsh House Rest (+150 HP/+20 Shards) active!
#   - BR / Blitz: Moon/Marsh/Balloon sites play pure spatial Ghibli chimes (ZERO free Mini-POI heal/shard handout!).
#   - ALL Modes (Tactical Movement & Anti-Slow Utility):
#       1) Frostpeak Glacier Resolve (<=12.5m of FrostCrystalShrine -> clears frost slow & -2.0s Move CD, 22s CD)
#       2) Paper-Plane Aerodrome / Sunflower Windmill Updraft (<=17m -> -1.5s Move CD & 2.0s Stride, 20s CD)

const FROST_RESOLVE_CD := 22.0
const FROST_MOVE_SHAVE := 2.0
const AERODROME_UPDRAFT_CD := 20.0
const AERODROME_MOVE_SHAVE := 1.5
const AERODROME_STRIDE_SEC := 2.0

const MOON_SHRINE_CD := 28.0
const MOON_COZY_ARMOR := 120.0
const MOON_COZY_OC := 15.0
const MARSH_HOUSE_CD := 28.0
const MARSH_COZY_HP := 150.0
const MARSH_COZY_SHARDS := 20
const BALLOON_AMBIENT_CD := 30.0

var _site_cd_until: Dictionary = {} # "actor_id:site_key" -> float

var frost_resolves_triggered: int = 0
var aerodrome_updrafts_triggered: int = 0
var moon_blessings_triggered: int = 0
var marsh_rests_triggered: int = 0


func reset() -> void:
	_site_cd_until.clear()
	frost_resolves_triggered = 0
	aerodrome_updrafts_triggered = 0
	moon_blessings_triggered = 0
	marsh_rests_triggered = 0


func evaluate_sanctuary_resonance(actor_id: int, site_key: String, match_pace: String, now_sec: float) -> Dictionary:
	var ck: String = "%d:%s" % [actor_id, site_key]
	if now_sec < float(_site_cd_until.get(ck, -999.0)):
		return {"triggered": false, "on_cd": true}
	var is_cozy: bool = (match_pace == "explore")
	match site_key:
		"frost_crystal_shrine":
			_site_cd_until[ck] = now_sec + FROST_RESOLVE_CD
			frost_resolves_triggered += 1
			return {
				"triggered": true,
				"sfx": "frost_crystal_resonance",
				"clear_frost_slow": true,
				"move_cd_shave": FROST_MOVE_SHAVE,
				"popup_en": "❄️ FROSTPEAK GLACIER RESOLVE! (Slow Cleansed • -2s Move CD!)",
				"popup_th": "❄️ พลังผลึกธารน้ำแข็ง! (ล้างสโลว์ • -2 วิ CD เคลื่อนที่!)",
			}
		"paper_observatory", "sunflower_windmill":
			_site_cd_until[ck] = now_sec + AERODROME_UPDRAFT_CD
			aerodrome_updrafts_triggered += 1
			return {
				"triggered": true,
				"sfx": "paper_plane_updraft_chime",
				"move_cd_shave": AERODROME_MOVE_SHAVE,
				"stride_sec": AERODROME_STRIDE_SEC,
				"popup_en": "✈️ AERODROME UPDRAFT! (-1.5s Move CD • Meadow Tailwind!)",
				"popup_th": "✈️ กระแสลมเครื่องร่อนกระดาษ! (-1.5 วิ CD เคลื่อนที่ • ลมส่ง!)",
			}
		"bamboo_moon_shrine":
			_site_cd_until[ck] = now_sec + MOON_SHRINE_CD
			if is_cozy:
				moon_blessings_triggered += 1
			return {
				"triggered": true,
				"sfx": "bamboo_moon_flute_chime",
				"armor_restore": MOON_COZY_ARMOR if is_cozy else 0.0,
				"oc_gain": MOON_COZY_OC if is_cozy else 0.0,
				"popup_en": "🎋 Kaguya Bamboo Moon Serenity! (+120 Armor • +15% OC)" if is_cozy else "",
				"popup_th": "🎋 พรจันทร์ศาลเจ้าไผ่คางุยะ! (+120 เกราะ • +15% OC)" if is_cozy else "",
			}
		"marsh_house_mansion":
			_site_cd_until[ck] = now_sec + MARSH_HOUSE_CD
			if is_cozy:
				marsh_rests_triggered += 1
			return {
				"triggered": true,
				"sfx": "marsh_house_musicbox",
				"hp_restore": MARSH_COZY_HP if is_cozy else 0.0,
				"bonus_shards": MARSH_COZY_SHARDS if is_cozy else 0,
				"popup_en": "🏡 Marnie's Lakeside Rest! (+150 HP • +20 Shards)" if is_cozy else "",
				"popup_th": "🏡 พักผ่อนคฤหาสน์ริมบึงมาร์นี! (+150 HP • +20 Shards)" if is_cozy else "",
			}
		"starlight_balloon":
			_site_cd_until[ck] = now_sec + BALLOON_AMBIENT_CD
			return {"triggered": true, "sfx": "starlight_balloon_burner"}
		_:
			return {"triggered": false}


func check_alpine_and_moon_ambiance(actor: Node3D, wb: Node, match_pace: String, now_sec: float, is_en: bool, hud: Node) -> String:
	if not is_instance_valid(actor) or wb == null:
		return ""
	var aid: int = int(actor.get("entity_id")) if "entity_id" in actor else 0
	var is_lp: bool = ("is_local_player" in actor) and bool(actor.get("is_local_player"))
	var sites: Array = [
		["alpine_frost_shrine_node", "frost_crystal_shrine", 12.5],
		["paper_observatory_node", "paper_observatory", 16.5],
		["sunflower_windmill_node", "sunflower_windmill", 15.5],
		["bamboo_moon_shrine_node", "bamboo_moon_shrine", 13.5],
		["marsh_house_node", "marsh_house_mansion", 14.5],
		["starlight_balloon_node", "starlight_balloon", 34.0],
	]
	for st in sites:
		var prop_nm: String = String(st[0])
		if prop_nm in wb:
			var nd: Variant = wb.get(prop_nm)
			if nd is Node3D and is_instance_valid(nd):
				var rad: float = float(st[2])
				if actor.global_position.distance_squared_to((nd as Node3D).global_position) <= rad * rad:
					var res: Dictionary = evaluate_sanctuary_resonance(aid, String(st[1]), match_pace, now_sec)
					if bool(res.get("triggered", false)):
						var sfx_id: String = String(res.get("sfx", ""))
						if not sfx_id.is_empty():
							AudioManager.play_sfx_3d(sfx_id, (nd as Node3D).global_position + Vector3(0.0, 2.6, 0.0), -2.5)
						if String(st[1]) == "paper_observatory":
							AudioManager.play_sfx_3d("paper_plane_relay", (nd as Node3D).global_position + Vector3(0.0, 2.4, 0.0), -4.5)
						if bool(res.get("clear_frost_slow", false)):
							if "frost_slow_timer" in actor:
								actor.set("frost_slow_timer", 0.0)
							if "frost_barrel_slow_timer" in actor:
								actor.set("frost_barrel_slow_timer", 0.0)
						var mv_s: float = float(res.get("move_cd_shave", 0.0))
						if mv_s > 0.0 and "move_ab_cd" in actor:
							actor.set("move_ab_cd", maxf(0.0, float(actor.get("move_ab_cd")) - mv_s))
						var str_s: float = float(res.get("stride_sec", 0.0))
						if str_s > 0.0 and "_speed_boost_timer" in actor:
							actor.set("_speed_boost_timer", maxf(float(actor.get("_speed_boost_timer")), str_s))
						var arm_r: float = float(res.get("armor_restore", 0.0))
						if arm_r > 0.0 and "armor" in actor and "max_armor" in actor:
							actor.set("armor", minf(float(actor.get("max_armor")), float(actor.get("armor")) + arm_r))
						var oc_g: float = float(res.get("oc_gain", 0.0))
						var oc_b: float = float(actor.get("overcharge_buff_timer")) if "overcharge_buff_timer" in actor else 0.0
						if oc_g > 0.0 and oc_b <= 0.0 and actor.has_method("add_overcharge"):
							actor.call("add_overcharge", oc_g)
						var hp_r: float = float(res.get("hp_restore", 0.0))
						if hp_r > 0.0 and "hp" in actor and "max_hp" in actor:
							actor.set("hp", minf(float(actor.get("max_hp")), float(actor.get("hp")) + hp_r))
						var sh_b: int = int(res.get("bonus_shards", 0))
						if sh_b > 0 and "shards" in actor:
							actor.set("shards", int(actor.get("shards")) + sh_b)
						var msg: String = String(res.get("popup_en" if is_en else "popup_th", ""))
						if is_lp and not msg.is_empty() and hud != null and hud.has_method("push_combat_popup"):
							hud.call("push_combat_popup", msg, Color(0.56, 0.94, 1.0))
						return sfx_id
	return ""


func get_telemetry_summary() -> Dictionary:
	return {
		"frost_resolves_triggered": frost_resolves_triggered,
		"aerodrome_updrafts_triggered": aerodrome_updrafts_triggered,
		"moon_blessings_triggered": moon_blessings_triggered,
		"marsh_rests_triggered": marsh_rests_triggered,
	}
