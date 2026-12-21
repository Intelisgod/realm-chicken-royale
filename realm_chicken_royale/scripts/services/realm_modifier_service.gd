class_name RealmModifierService
extends RefCounted

## Round 96 (Phase 5 v1.1 Sprint 4): Curated Realm Match Mutators & Custom Rules Engine.
## Pure RefCounted catalog and rule resolver with zero network calls.
## Default "classic" preserves 100% vanilla balance across all modes and legacy tests.

const MODIFIER_ORDER: Array[String] = [
	"classic",
	"sky_leap",
	"turbo_forge",
	"headhunter",
	"golden_chicken",
	"blizzard_hardcore",
]

const MODIFIERS: Dictionary = {
	"classic": {
		"id": "classic",
		"icon": "⚖️",
		"name_en": "Classic Royale",
		"name_th": "คลาสสิกมาตรฐาน",
		"short_en": "Classic",
		"short_th": "คลาสสิก",
		"desc_en": "Standard balanced Realm Chicken Royale rules.",
		"desc_th": "กติกาสมดุลมาตรฐานของ Realm Chicken Royale",
		"accent": Color(0.88, 0.84, 0.68),
		"rules": {},
	},
	"sky_leap": {
		"id": "sky_leap",
		"icon": "🪽",
		"name_en": "Low-Gravity Sky-Leap",
		"name_th": "แรงโน้มถ่วงต่ำลอยฟ้า",
		"short_en": "Sky-Leap",
		"short_th": "ลอยฟ้า",
		"desc_en": "62% Gravity • +24% Jump Impulse — Miyazaki aerial dogfights!",
		"desc_th": "แรงโน้มถ่วง 62% • กระโดดสูง +24% — ดวลเวหาสไตล์จิบลิ!",
		"accent": Color(0.46, 0.88, 1.0),
		"rules": {
			"gravity_mult": 0.62,
			"jump_mult": 1.24,
			"glider_speed_mult": 1.18,
		},
	},
	"turbo_forge": {
		"id": "turbo_forge",
		"icon": "🔥",
		"name_en": "Turbo Forge & Overcharge",
		"name_th": "เตาหลอมเร่งสปีด",
		"short_en": "Turbo Forge",
		"short_th": "หลอมสปีด",
		"desc_en": "2x Shards • 2x Faster Forge • +65% Overcharge gain!",
		"desc_th": "ได้ Shards x2 • หลอมไวขึ้น 2 เท่า • สะสม Overcharge +65%!",
		"accent": Color(1.0, 0.62, 0.22),
		"rules": {
			"shard_gain_mult": 2.0,
			"forge_time_mult": 0.50,
			"overcharge_gain_mult": 1.65,
		},
	},
	"headhunter": {
		"id": "headhunter",
		"icon": "🎯",
		"name_en": "Headhunter Crits",
		"name_th": "นักล่าเฮดช็อต",
		"short_en": "Headhunter",
		"short_th": "เฮดช็อต",
		"desc_en": "+45% Headshot Multiplier • High-skill precision duels!",
		"desc_th": "โบนัสเฮดช็อต +45% • ดวลวัดความแม่นขั้นเทพ!",
		"accent": Color(1.0, 0.36, 0.32),
		"rules": {
			"headshot_mult_bonus": 0.45,
			"overcharge_gain_mult": 1.20,
		},
	},
	"golden_chicken": {
		"id": "golden_chicken",
		"icon": "🐥",
		"name_en": "Golden Chicken Frenzy",
		"name_th": "ไก่ทองคำซิ่งคลั่ง",
		"short_en": "Chicken Frenzy",
		"short_th": "ไก่ซิ่งคลั่ง",
		"desc_en": "Fast 60% Chicken Revive Time • +25% Shard Windfall!",
		"desc_th": "คืนร่างไก่ไวขึ้น 40% • แจกโบนัส Shards +25%!",
		"accent": Color(1.0, 0.86, 0.26),
		"rules": {
			"chicken_revive_mult": 0.60,
			"shard_gain_mult": 1.25,
		},
	},
	"blizzard_hardcore": {
		"id": "blizzard_hardcore",
		"icon": "❄️",
		"name_en": "Frostpeak Survival",
		"name_th": "พายุหิมะเอาชีวิตรอด",
		"short_en": "Frostpeak",
		"short_th": "พายุหิมะ",
		"desc_en": "Blizzard Snowstorm • +250 Starting Armor • +35% Overcharge!",
		"desc_th": "หิมะโปรยทั้งเกาะ • เริ่มต้นเกราะ +250 • Overcharge +35%!",
		"accent": Color(0.68, 0.90, 1.0),
		"rules": {
			"force_weather": "snow",
			"start_armor_bonus": 250.0,
			"overcharge_gain_mult": 1.35,
		},
	},
}


static func get_all_ids() -> Array[String]:
	return MODIFIER_ORDER.duplicate()


static func is_valid(mod_id: String) -> bool:
	return MODIFIERS.has(mod_id)


static func is_custom(mod_id: String) -> bool:
	return MODIFIERS.has(mod_id) and mod_id != "classic"


static func get_modifier(mod_id: String) -> Dictionary:
	return MODIFIERS.get(mod_id, MODIFIERS["classic"]) as Dictionary


static func get_rule_float(mod_id: String, key: String, fallback: float = 1.0) -> float:
	if mod_id == "classic" or not MODIFIERS.has(mod_id):
		return fallback
	var rules: Dictionary = (MODIFIERS[mod_id] as Dictionary).get("rules", {}) as Dictionary
	return float(rules.get(key, fallback))


static func get_rule_string(mod_id: String, key: String, fallback: String = "") -> String:
	if mod_id == "classic" or not MODIFIERS.has(mod_id):
		return fallback
	var rules: Dictionary = (MODIFIERS[mod_id] as Dictionary).get("rules", {}) as Dictionary
	return String(rules.get(key, fallback))


static func get_localized_name(mod_id: String, is_en: bool = false) -> String:
	var m: Dictionary = get_modifier(mod_id)
	return "%s %s" % [String(m["icon"]), String(m["name_en"] if is_en else m["name_th"])]


static func get_localized_desc(mod_id: String, is_en: bool = false) -> String:
	var m: Dictionary = get_modifier(mod_id)
	return String(m["desc_en"] if is_en else m["desc_th"])


static func get_badge_text(mod_id: String, is_en: bool = false) -> String:
	var m: Dictionary = get_modifier(mod_id)
	return "%s %s" % [String(m["icon"]), String(m["short_en"] if is_en else m["short_th"])]


static func get_accent_color(mod_id: String) -> Color:
	var m: Dictionary = get_modifier(mod_id)
	return m.get("accent", Color(1.0, 0.88, 0.42)) as Color


## Round 112 (Phase 6 Sprint 5): Zero-bloat "🎲 Surprise Realm" replayability generator.
## Pure static RefCounted helper (zero network calls) that rolls a fresh playable combo:
##   class_id + custom realm_modifier + time_of_day + named drop_zone + EN/TH summary.
const SURPRISE_CLASSES: Array[String] = ["warrior", "mage", "assassin", "hunter"]
const SURPRISE_CLASS_LABELS_EN: Dictionary = {
	"warrior": "⚔️ Warrior",
	"mage": "🔮 Mage",
	"assassin": "🗡️ Assassin",
	"hunter": "🏹 Hunter",
}
const SURPRISE_CLASS_LABELS_TH: Dictionary = {
	"warrior": "⚔️ นักรบ",
	"mage": "🔮 จอมเวท",
	"assassin": "🗡️ นักฆ่า",
	"hunter": "🏹 พรานธนู",
}
const SURPRISE_TODS: Array[String] = ["morning", "sunset", "twilight"]
const SURPRISE_TOD_LABELS_EN: Dictionary = {
	"morning": "☀️ Morning",
	"sunset": "🌅 Golden Sunset",
	"twilight": "🌙 Twilight",
}
const SURPRISE_TOD_LABELS_TH: Dictionary = {
	"morning": "☀️ เช้าแดดใส",
	"sunset": "🌅 ยามเย็นสีทอง",
	"twilight": "🌙 ราตรีเวทมนตร์",
}
const SURPRISE_DROP_ZONES: Array[String] = [
	"crown",
	"alpine",
	"sunstone",
	"highland",
	"oasis",
	"spirit_forest",
	"caldera",
]
const SURPRISE_DROP_LABELS_EN: Dictionary = {
	"crown": "🏰 Crown Forge",
	"alpine": "❄️ Frostpeak",
	"sunstone": "🍂 Sunstone",
	"highland": "🌿 Highland",
	"oasis": "🏜️ Oasis Bazaar",
	"spirit_forest": "🌲 Spirit Forest",
	"caldera": "🌋 Caldera",
}
const SURPRISE_DROP_LABELS_TH: Dictionary = {
	"crown": "🏰 ป้อมกลาง",
	"alpine": "❄️ หมู่บ้านหิมะ",
	"sunstone": "🍂 หมู่บ้านใบไม้ร่วง",
	"highland": "🌿 ทุ่งหญ้าใต้",
	"oasis": "🏜️ ตลาดโอเอซิส",
	"spirit_forest": "🌲 ป่าวิญญาณ",
	"caldera": "🌋 ปล่องภูเขาไฟ",
}


static func get_custom_ids() -> Array[String]:
	var out: Array[String] = []
	for mid in MODIFIER_ORDER:
		if mid != "classic":
			out.append(mid)
	return out


static func roll_surprise_realm(rng_seed: int = -1, prev_class: String = "", prev_mod: String = "") -> Dictionary:
	var rng := RandomNumberGenerator.new()
	if rng_seed >= 0:
		rng.seed = int(rng_seed)
	else:
		rng.randomize()

	var custom_mods: Array[String] = get_custom_ids()
	var class_id: String = SURPRISE_CLASSES[rng.randi_range(0, SURPRISE_CLASSES.size() - 1)]
	var mod_id: String = custom_mods[rng.randi_range(0, custom_mods.size() - 1)]
	if rng_seed < 0 and class_id == prev_class and mod_id == prev_mod and custom_mods.size() > 1:
		var alt_idx: int = (custom_mods.find(mod_id) + 1) % custom_mods.size()
		mod_id = custom_mods[alt_idx]

	var tod_id: String = SURPRISE_TODS[rng.randi_range(0, SURPRISE_TODS.size() - 1)]
	var drop_id: String = SURPRISE_DROP_ZONES[rng.randi_range(0, SURPRISE_DROP_ZONES.size() - 1)]

	var mod_en: String = get_badge_text(mod_id, true)
	var mod_th: String = get_badge_text(mod_id, false)
	var summary_en: String = "🎲 %s • %s • %s • %s" % [
		String(SURPRISE_CLASS_LABELS_EN.get(class_id, class_id)),
		mod_en,
		String(SURPRISE_TOD_LABELS_EN.get(tod_id, tod_id)),
		String(SURPRISE_DROP_LABELS_EN.get(drop_id, drop_id)),
	]
	var summary_th: String = "🎲 %s • %s • %s • %s" % [
		String(SURPRISE_CLASS_LABELS_TH.get(class_id, class_id)),
		mod_th,
		String(SURPRISE_TOD_LABELS_TH.get(tod_id, tod_id)),
		String(SURPRISE_DROP_LABELS_TH.get(drop_id, drop_id)),
	]
	return {
		"class_id": class_id,
		"modifier_id": mod_id,
		"time_of_day": tod_id,
		"drop_zone": drop_id,
		"summary_en": summary_en,
		"summary_th": summary_th,
	}
