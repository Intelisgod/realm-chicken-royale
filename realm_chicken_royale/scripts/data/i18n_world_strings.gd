class_name I18nWorldStrings
extends RefCounted

## Round 132 (Phase 10 Sprint 5 — AI Council Polish Sprint 4):
## Centralized 2D HUD, Forge, Contract & World EN/TH string lookup module
## keeping game_hud.gd (<= 12,050 LOC) and game_world.gd (<= 12,500 LOC) lean.

const BIOME_TP_LABELS := {
	"meadows": ["🌿 Meadows", "🌿 ทุ่งหญ้า"],
	"alpine_snow": ["❄️ Frostpeak", "❄️ หิมะ"],
	"sunstone_autumn": ["🍂 Sunstone", "🍂 ใบไม้ร่วง"],
	"desert_oasis": ["🏜️ Oasis", "🏜️ โอเอซิส"],
	"ancient_forest": ["🌲 Spirit Woods", "🌲 ป่าวิญญาณ"],
	"volcanic_caldera": ["🌋 Caldera", "🌋 ภูเขาไฟ"],
}

const ELEMENTAL_REACTIONS := {
	"steam_burst": ["💨 Steam Burst!", "💨 ระเบิดไอน้ำ! Steam Burst"],
	"blazing_cyclone": ["🔥 Blazing Cyclone!", "🔥 พายุเพลิง! Blazing Cyclone"],
	"glacial_shatter": ["❄️ Glacial Shatter!", "❄️ ผลึกน้ำแข็งแตก! Glacial Shatter"],
	"astral_tempest": ["✨ Astral Tempest!", "✨ พายุดารา! Astral Tempest"],
}

const TARGET_FALLBACKS := {
	"target": ["Target", "เป้าหมาย"],
	"enemy": ["⚔️ Enemy", "⚔️ ศัตรู"],
	"chicken": ["🐔 Chicken", "🐔 ไก่"],
	"forge": ["Forge", "เตาหลอม"],
	"partner": ["Ally Warrior", "คู่หูนักรบ"],
	"battlefield": ["Battlefield", "สนามรบ"],
	"skill_f": ["Skill [F]", "สกิล [F]"],
	"channeling": ["Channeling...", "กำลังใช้งาน..."],
}

const INITIAL_HUD_LABELS := {
	"zone_init": ["🌀 Phase 1 • 16s", "🌀 เฟส 1 • 16s"],
	"weather_clear": ["☀️ Sunny", "☀️ แดดใส"],
	"vault_key_tip": [
		"🔑 Spirit Vault Key — Unlock the [V] vault door at outer forts ([E]) for a Mythic weapon + 180 Shards",
		"🔑 กุญแจห้องนิรภัยวิญญาณ — นำไปไขประตู [V] ที่ป้อมรอบนอก (กด [E]) เพื่อรับอาวุธ Mythic + 180 Shards"
	],
	"vault_key_zero": ["🔑 Vault Key x0", "🔑 กุญแจนิรภัย x0"],
	"campfire_free": ["Free x1", "ฟรี x1"],
	"overcharge_zero": ["⚡ [R] Spirit Overcharge: 0%", "⚡ [R] พลังวิญญาณ Overcharge: 0%"],
	"rec_badge": ["⭐ Best", "⭐ แนะนำ"],
	"sf_title": ["[5] ✨ Awaken ★ Starforged Weapon (110 Shards)", "[5] ✨ ปลุกพลังอาวุธดารา ★ Starforged (110 Shards)"],
	"sf_desc": [
		"Awaken Tier 4 Mythic weapon (+6% DMG • +6% Fire Rate • +35% Overcharge)",
		"ปลุกพลังอาวุธตำนาน Tier 4 (+6% DMG • ยิงไวขึ้น 6% • +35% Overcharge)"
	],
	"scroll_harmony_hint": [
		"✨ Pair a Rune + Spirit Scroll to unlock Build Harmony automatically!",
		"✨ จับคู่รูน + คัมภีร์วิญญาณเพื่อปลดล็อกโบนัส Build Harmony อัตโนมัติ!"
	],
	"quick_craft_btn": [
		"⚡ Quick-Craft Recommended ([Space])",
		"⚡ หลอมด่วนแนะนำ (Quick-Craft [Space])"
	],
}

const FORGE_CORE_DESCS := {
	"weapon": [
		"Forge your class weapon to Mythic tier (Mythic ★x4 • +36% DMG)",
		"หลอมอัปเกรดอาวุธประจำคลาสสู่ระดับตำนาน (Mythic ★x4 • +36% DMG)"
	],
	"ability": [
		"Upgrade Movement & Combat skill runes for permanent CD reduction (-18%/-21% CD)",
		"อัปเกรดรูนสกิลเคลื่อนที่ & ต่อสู้ ลดคูลดาวน์ถาวร (-18%/-21% CD)"
	],
	"potions": [
		"Brew HP Potion x2 & Armor Potion x2 (Max 5 each • Auto-packed)",
		"ปรุงยา HP x2 และยาเกราะ x2 (พกสูงสุดอย่างละ 5 • เก็บเข้ากระเป๋าอัตโนมัติ)"
	],
	"resurrect": [
		"Ignite Phoenix Flame to revive your fallen Duo partner back into battle",
		"จุดไฟฟีนิกซ์เรียกคู่หูที่พลาดท่ากลับสู่สนามรบ"
	],
}


static func _pick(pair: Array, is_en: bool) -> String:
	if pair.size() < 2:
		return String(pair[0]) if not pair.is_empty() else ""
	return String(pair[0]) if is_en else String(pair[1])


static func biome_tp_label(biome_id: String, is_en: bool) -> String:
	if BIOME_TP_LABELS.has(biome_id):
		return _pick(BIOME_TP_LABELS[biome_id], is_en)
	return biome_id.capitalize()


static func elemental_reaction_banner(reaction_id: String, is_en: bool) -> String:
	if ELEMENTAL_REACTIONS.has(reaction_id):
		return _pick(ELEMENTAL_REACTIONS[reaction_id], is_en)
	return "✨ Elemental Reaction!" if is_en else "✨ ปฏิกิริยาธาตุ! Elemental Reaction"


static func target_fallback_label(kind: String, is_en: bool) -> String:
	if TARGET_FALLBACKS.has(kind):
		return _pick(TARGET_FALLBACKS[kind], is_en)
	return kind


static func initial_hud_label(key: String, is_en: bool) -> String:
	if INITIAL_HUD_LABELS.has(key):
		return _pick(INITIAL_HUD_LABELS[key], is_en)
	return key


static func forge_core_card_desc(rkey: String, is_en: bool) -> String:
	if FORGE_CORE_DESCS.has(rkey):
		return _pick(FORGE_CORE_DESCS[rkey], is_en)
	return ""


static func weapon_tooltip(w_title: String, rar_name: String, stars: int, w_dmg: int, is_starforged: bool, is_en: bool) -> String:
	if is_en:
		var sf_tip := "\n★ STARFORGED (+6% DMG • +6% Fire Rate)" if is_starforged else ""
		return "%s (%s ★x%d)\nBase Damage: %d DMG%s" % [w_title, rar_name, stars, w_dmg, sf_tip]
	var sf_tip_th := "\n★ STARFORGED (+6% DMG • ยิงไวขึ้น 6%)" if is_starforged else ""
	return "%s (%s ★x%d)\nดาเมจพื้นฐาน: %d DMG%s" % [w_title, rar_name, stars, w_dmg, sf_tip_th]


static func duo_synergy_tooltip(pair_label: String, is_en: bool) -> String:
	if is_en:
		return "🤝 Duo Synergy (%s) — +12%% DMG & +12%% Move Speed!" % pair_label
	return "🤝 ประสานพลังคู่หู (%s) — +12%% DMG & +12%% วิ่งไว!" % pair_label


static func shadow_quality_label(idx: int, is_en: bool) -> String:
	match idx:
		0:
			return "High" if is_en else "สูง (High)"
		1:
			return "Medium" if is_en else "กลาง (Med)"
		_:
			return "Off (Low)" if is_en else "ปิดเงา (Low)"


static func pause_passive_label(class_title: String, passive_name: String, passive_desc: String, is_en: bool) -> String:
	if is_en:
		return "★ %s Passive (%s): %s" % [class_title, passive_name, passive_desc]
	return "★ Passive คลาส %s (%s): %s" % [class_title, passive_name, passive_desc]


static func share_supply_label(kind: String, is_en: bool) -> String:
	match kind:
		"potion_hp":
			return "HP Potion x1" if is_en else "ยา HP x1"
		"potion_armor":
			return "Armor Potion x1" if is_en else "ยาเกราะ x1"
		_:
			return "30 Shards"


static func share_supply_feed(actor_name: String, shared_label: String, is_en: bool) -> String:
	if is_en:
		return "🎁 %s shared %s with their partner!" % [actor_name, shared_label]
	return "🎁 %s แบ่ง %s ให้คู่หู!" % [actor_name, shared_label]


static func share_supply_partner_ack(partner_name: String, shared_label: String, is_en: bool) -> String:
	if is_en:
		return "💙 %s: \"Thanks for the %s, partner! Let's push!\"" % [partner_name, shared_label]
	return "💙 %s: \"ขอบใจสำหรับ %s นะคู่หู! ลุยต่อเลย!\"" % [partner_name, shared_label]


static func area_disenchant_toast(cnt: int, total_sh: int, is_en: bool) -> String:
	if is_en:
		return "✨ Sweep-Disenchanted %d items → +%d Shards!" % [cnt, total_sh]
	return "✨ ย่อยด่วน %d ชิ้น → +%d Shards!" % [cnt, total_sh]


static func rune_short_label(rune_id: String, fallback_name: String, is_en: bool) -> String:
	const SHORT_EN := {
		"shield_ward": "🛡️ Shield",
		"frost_nova": "❄️ Frost",
		"phoenix_feather": "🔥 Phoenix",
		"spirit_lantern_ward": "🏮 Lantern",
		"gale_wind_surge": "🍃 Gale"
	}
	const SHORT_TH := {
		"shield_ward": "🛡️ โล่บาเรีย",
		"frost_nova": "❄️ น้ำแข็ง",
		"phoenix_feather": "🔥 ฟีนิกซ์",
		"spirit_lantern_ward": "🏮 โคมวิญญาณ",
		"gale_wind_surge": "🍃 พายุลม"
	}
	if is_en and SHORT_EN.has(rune_id):
		return String(SHORT_EN[rune_id])
	if (not is_en) and SHORT_TH.has(rune_id):
		return String(SHORT_TH[rune_id])
	return "💠 %s" % fallback_name
