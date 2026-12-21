class_name WorldStaticTables
extends RefCounted

## Round 108 (Phase 6 Sprint 1): Pure Static World Constant Tables (RefCounted — zero network RPCs, zero runtime state)
## Extracted verbatim from game_world.gd to reclaim ~285 LOC headroom and eliminate per-0.1s landmark array allocation.

const BOT_NAMES := [
	"Sir Cluck", "Archmage Ember", "Shadow Beak", "Ranger Talon", "Knight Feather",
	"Lady Roost", "Pyro Wing", "Viper Crest", "Lord Peck", "Mystic Comb",
	"Hawk Eye", "Baron Egg", "Frost Quill", "Blaze Spur", "Baroness Wren",
	"Nimbus Jay", "Gale Swallow", "Sable Finch", "Amber Crane", "Breeze Ibis",
	"Tide Plover", "Marnie Lark", "Jiro Falcon", "Zephyr Rook"
]

const ENEMY_SQUAD_TINTS := [
	Color(1.0, 0.42, 0.38),
	Color(1.0, 0.66, 0.28),
	Color(0.96, 0.44, 0.76),
	Color(0.76, 0.52, 1.0),
	Color(1.0, 0.86, 0.34),
	Color(0.98, 0.54, 0.48),
	Color(0.84, 0.64, 0.98),
	Color(1.0, 0.74, 0.42),
	Color(0.94, 0.46, 0.60)
]

const EXPLORER_BIOME_LABELS := {
	"meadows": "🌿 ทุ่งหญ้า",
	"alpine_snow": "❄️ หิมะ",
	"sunstone_autumn": "🍂 ใบไม้ร่วง",
	"desert_oasis": "🏜️ โอเอซิส",
	"ancient_forest": "🌲 ป่าวิญญาณ",
	"volcanic_caldera": "🌋 ภูเขาไฟ"
}

const EXTRA_ROYAL_CONTRACTS := [
	{"id": "elemental_combo", "icon": "✨", "thai": "จุดคอมโบธาตุ Elemental Reaction 2 ครั้ง", "en": "Trigger 2 Elemental Reactions", "target": 2, "shards": 90, "armor": 160.0, "perk": true},
	{"id": "perfect_dodge", "icon": "⚡", "thai": "หลบฉับพลัน Perfect Dodge 2 ครั้ง", "en": "Perform 2 Perfect Dodges", "target": 2, "shards": 95, "armor": 180.0, "perk": true}
]

const DYNAMIC_WEATHER_META := {
	"clear": {"thai": "แดดใสสายลมอุ่น", "icon": "☀️", "glider_mult": 1.0, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(0.98, 0.94, 0.78)},
	"golden_gust": {"thai": "ลมทองคำพัดแรง", "icon": "🌬️", "glider_mult": 1.20, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(1.0, 0.86, 0.36)},
	"sakura_breeze": {"thai": "สายลมกลีบซากุระ", "icon": "🌸", "glider_mult": 1.0, "speed_mult": 1.14, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(1.0, 0.68, 0.82)},
	"mist_veil": {"thai": "หมอกเย็นเหมันต์", "icon": "❄️", "glider_mult": 1.0, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(0.62, 0.88, 0.98)},
	"starlight_petals": {"thai": "ละอองกลีบดาวจรัส", "icon": "✨", "glider_mult": 1.0, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(1.0, 0.74, 0.90)},
	"konpeito_starfall": {"thai": "ฝนดาวตกคอนเปโตะ", "icon": "☄️", "glider_mult": 1.08, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(1.0, 0.78, 0.94)},
	"golden_updraft": {"thai": "กระแสลมร่อนเวหา", "icon": "🌬️", "glider_mult": 1.15, "speed_mult": 1.0, "jump_mult": 1.28, "cd_mult": 1.35, "col": Color(1.0, 0.88, 0.42)},
	"alpine_snow_drift": {"thai": "หิมะโปรยอัลไพน์", "icon": "❄️", "glider_mult": 1.0, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(0.76, 0.92, 1.0)},
	"starlight_shower": {"thai": "ฝนแสงดาวโปรยปราย", "icon": "✨", "glider_mult": 1.0, "speed_mult": 1.0, "jump_mult": 1.0, "cd_mult": 1.0, "col": Color(0.84, 0.68, 1.0)}
}

const REGIONAL_SHRINE_SPECS := [
	{
		"id": "meadow_renewal",
		"node_prop": "wishing_fountain_node",
		"title": "ศาลเจ้าน้ำพุแห่งทุ่งหญ้า",
		"title_en": "Meadow Renewal Shrine",
		"desc": "พรแห่งทุ่งหญ้า (22 วิ): ฟื้น +30 HP/วิ & +12% ไวเมื่ออยู่นอกการต่อสู้ ([E] ร่าย 1.5 วิ • CD รวม 60 วิ)",
		"blessing_short": "ฟื้น +30 HP/วิ & +12% ไว (นอกต่อสู้)",
		"glyph": "M",
		"icon": "🌿",
		"col": Color(0.36, 0.96, 0.62),
		"sfx": "wishing_fountain_chime",
		"duo_sfx": "shrine_blessing"
	},
	{
		"id": "frost_ward",
		"node_prop": "alpine_frost_shrine_node",
		"title": "ศาลเจ้าคริสตัลหิมะ",
		"title_en": "Frostpeak Ward Shrine",
		"desc": "พรแห่งเหมันต์ (22 วิ): ลดดาเมจพายุ -35% & ความเร็วขี่ม้า +15% ([E] ร่าย 1.5 วิ • CD รวม 60 วิ)",
		"blessing_short": "ลดดาเมจพายุ -35% & ขี่ม้าไว +15%",
		"glyph": "F",
		"icon": "❄️",
		"col": Color(0.56, 0.92, 1.0),
		"sfx": "alpine_chime_shrine",
		"duo_sfx": "frost_aegis_duo_link"
	},
	{
		"id": "autumn_gale",
		"node_prop": "laputa_shrine_node",
		"title": "ศาลเจ้าสายลมซันสโตน",
		"title_en": "Sunstone Gale Shrine",
		"desc": "พรแห่งสายลมใบไม้ร่วง (22 วิ): วิ่งไว +14% & กระโดดสูง +15% ([E] ร่าย 1.5 วิ • CD รวม 60 วิ)",
		"blessing_short": "วิ่งไว +14% & กระโดดสูง +15%",
		"glyph": "G",
		"icon": "🍂",
		"col": Color(1.0, 0.72, 0.34),
		"sfx": "wind_chime_pavilion",
		"duo_sfx": "shrine_blessing"
	},
	{
		"id": "oasis_sunburst",
		"node_prop": "desert_oasis_shrine_node",
		"title": "วิหารโอเอซิสสุริยัน",
		"title_en": "Emerald Mirage Oasis Shrine",
		"desc": "พรแห่งโอเอซิสสุริยัน (22 วิ): รีเฟรชสกิลไว +14% & เรดาร์สแกน 110 ม. ([E] ร่าย 1.5 วิ • CD รวม 60 วิ)",
		"blessing_short": "รีสกิลไว +14% & เรดาร์ 110 ม.",
		"glyph": "O",
		"icon": "☀️",
		"col": Color(1.0, 0.84, 0.30),
		"sfx": "desert_oasis_chime",
		"duo_sfx": "mirage_duo_link"
	},
	{
		"id": "caldera_ember",
		"node_prop": "caldera_shrine_node",
		"title": "ศาลเจ้าเตาไฟคัลซิเฟอร์",
		"title_en": "Calcifer Caldera Lantern Shrine",
		"desc": "พรเตาไฟคัลซิเฟอร์ (25 วิ): หลอม Forge ไว +25% & เครื่องร่อนไว +22% ([E] ร่าย 1.5 วิ • CD รวม 60 วิ)",
		"blessing_short": "หลอมไว +25% & เครื่องร่อนไว +22%",
		"blessing_dur": 25.0,
		"glyph": "C",
		"icon": "🔥",
		"col": Color(1.0, 0.56, 0.18),
		"sfx": "caldera_shrine_chime",
		"duo_sfx": "caldera_shrine_chime"
	}
]

const TACTICAL_PING_SPECS := {
	"danger": {"type": "danger", "color": Color(0.98, 0.28, 0.24), "label": "⚔️ ศัตรู!"},
	"move": {"type": "move", "color": Color(0.28, 0.90, 0.52), "label": "🧭 รวมพล"},
	"forge": {"type": "forge", "color": Color(1.0, 0.78, 0.24), "label": "🔥 เตาหลอม"},
	"loot": {"type": "loot", "color": Color(0.32, 0.80, 1.0), "label": "🎁 ไอเทมดี"},
	"need_heal": {"type": "need_heal", "color": Color(0.28, 0.96, 0.52), "label": "🧪 ขอ/แบ่งยา"}
}

const LANDMARK_DISCOVERY_SPECS := [
	["wishing_fountain_node", "meadow_renewal", "Meadow Renewal Shrine", "ศาลเจ้าน้ำพุแห่งทุ่งหญ้า"],
	["laputa_shrine_node", "autumn_gale", "Sunstone Gale Shrine", "ศาลเจ้าสายลมซันสโตน"],
	["alpine_frost_shrine_node", "frost_shrine", "Frostpeak Ward Shrine", "ศาลเจ้าคริสตัลหิมะ"],
	["desert_oasis_shrine_node", "oasis_shrine", "Emerald Mirage Oasis Shrine", "วิหารโอเอซิสสุริยัน"],
	["caldera_shrine_node", "caldera_shrine", "Calcifer Caldera Shrine", "ศาลเจ้าเตาไฟคัลซิเฟอร์"],
	["seaside_bakery_node", "seaside_bakery", "Kiki's Seaside Bakery", "ร้านขนมปังริมทะเลกิกิ"],
	["bathhouse_arch_node", "bathhouse_arch", "Spirit Bathhouse Arch", "ซุ้มโรงอาบน้ำวิญญาณ"],
	["onsen_pool_node", "onsen_pool", "Yuzu Onsen Hot Spring", "บ่อน้ำพุร้อนยูซุออนเซ็น"],
	["wind_pavilion_node", "wind_pavilion", "Sakura Wind-Chime Pavilion", "ศาลาซากุระรับลม"],
	["airship_dock_node", "airship_dock", "Cloudgull Airship Dock", "ท่าเรือเหาะคลาวด์กัล"],
	["herb_greenhouse_node", "herb_greenhouse", "Witch Herb Greenhouse", "เรือนสมุนไพรแม่มด"],
	["clockwork_station_node", "train_station", "Clockwork Train Station", "สถานีรถไฟไขลาน"],
	["seaplane_cove_node", "seaplane_cove", "Adriatic Seaplane Cove", "อ่าวเครื่องบินทะเล Adriatic"],
	["coastal_boathouse_node", "boathouse", "Ghibli Coastal Boathouse", "อู่เรือชายฝั่ง Ghibli"],
	["whisper_shop_node", "antique_shop", "Whisper Antique Shop", "ร้านของเก่ากระซิบความทรงจำ"],
	["sunflower_windmill_node", "sunflower_mill", "Sunflower Windmill", "กังหันดอกทานตะวัน"],
	["bamboo_moon_shrine_node", "moon_shrine", "Kaguya Bamboo Moon-Shrine", "ศาลเจ้าไผ่จันทราคางุยะ"],
	["marsh_house_node", "marsh_house", "Marnie Marsh-House", "คฤหาสน์หนองน้ำมาร์นี"],
	["paper_observatory_node", "paper_obs", "Jiro Paper-Plane Observatory", "หอดูดาวเครื่องบินกระดาษ"],
	["enterable_windmill_node", "enterable_windmill_house", "Sunflower Windmill Cottage", "กระท่อมกังหันลมทุ่งทานตะวัน"],
	["enterable_boathouse_node", "enterable_seaside_boathouse", "Seaside Ghibli Boathouse", "เรือนอู่เรือชายทะเล Ghibli"],
	["enterable_clocktower_node", "enterable_sunstone_clocktower", "Sunstone Autumn Clocktower", "หอนาฬิกาฤดูใบไม้ร่วงซันสโตน"],
	["enterable_koriko_inn_node", "enterable_koriko_seaside_inn", "Koriko Seaside Inn", "โรงเตี๊ยมชายฝั่งโคริโกะ"],
	["lighthouse_node", "coastal_lighthouse", "Koriko Coastal Lighthouse", "ประภาคารคริสตัลโคริโกะ"],
	["clock_tower_node", "royal_clock_belltower", "Royal Clock Belltower", "หอระฆังนาฬิกาหลวง"]
]

const SENSORY_MINI_POIS := {
	"seaside_bakery": {
		"wb_prop": "seaside_bakery_node",
		"title_en": "Kiki's Seaside Bakery",
		"title_th": "ร้านขนมปังริมทะเลกิกิ",
		"icon": "🥐",
		"sfx": "bakery_bell_chime",
		"vfx_style": "steam",
		"color": Color(1.0, 0.88, 0.56),
		"toast_th": "🥐 กลิ่นขนมปังอบใหม่หอมกรุ่นลอยออกจากร้านกิกิ",
		"radius": 6.4
	},
	"bathhouse_arch": {
		"wb_prop": "bathhouse_arch_node",
		"title_en": "Spirit Bathhouse Arch",
		"title_th": "ซุ้มโรงอาบน้ำวิญญาณ",
		"icon": "🏮",
		"sfx": "bathhouse_lantern_chime",
		"vfx_style": "steam",
		"color": Color(1.0, 0.72, 0.42),
		"toast_th": "🏮 โคมไฟซุ้มโรงอาบน้ำวิญญาณสั่นไหวส่งเสียงกรุ๊งกริ๊ง",
		"radius": 6.4
	},
	"wind_pavilion": {
		"wb_prop": "wind_pavilion_node",
		"title_en": "Sakura Wind-Chime Pavilion",
		"title_th": "ศาลาซากุระรับลม",
		"icon": "🎐",
		"sfx": "wind_chime_pavilion",
		"vfx_style": "petals",
		"color": Color(1.0, 0.72, 0.86),
		"toast_th": "🎐 กระดิ่งลมศาลาซากุระบรรเลงท่ามกลางกลีบดอกไม้ปลิวไสว",
		"radius": 6.4
	},
	"airship_dock": {
		"wb_prop": "airship_dock_node",
		"title_en": "Cloudgull Airship Dock",
		"title_th": "ท่าเรือเหาะคลาวด์กัล",
		"icon": "⛵",
		"sfx": "airship_propeller_bell",
		"vfx_style": "sparkle",
		"color": Color(0.68, 0.92, 1.0),
		"toast_th": "⛵ ระฆังท่าเรือเหาะกังวานพร้อมสายลมพัดผ่านใบเรือ",
		"radius": 6.8
	},
	"herb_greenhouse": {
		"wb_prop": "herb_greenhouse_node",
		"title_en": "Witch Herb Greenhouse",
		"title_th": "เรือนสมุนไพรแม่มด",
		"icon": "🌿",
		"sfx": "herb_greenhouse_harvest",
		"vfx_style": "petals",
		"color": Color(0.54, 0.96, 0.62),
		"toast_th": "🌿 กลิ่นสมุนไพรและละอองเรือนกระจกแม่มดลอยฟุ้งอ่อนๆ",
		"radius": 6.2
	},
	"train_station": {
		"wb_prop": "clockwork_station_node",
		"title_en": "Clockwork Train Station",
		"title_th": "สถานีรถไฟไขลาน",
		"icon": "🚂",
		"sfx": "train_station_bell",
		"vfx_style": "steam",
		"color": Color(1.0, 0.86, 0.44),
		"toast_th": "🚂 ระฆังสถานีรถไฟไขลานดังกังวานพร้อมไอน้ำสีขาวนวล",
		"radius": 6.8
	},
	"spirit_bridge": {
		"wb_prop": "spirit_bridge_nodes",
		"title_en": "Spirit Bridge Crossing",
		"title_th": "สะพานวิญญาณ Ghibli",
		"icon": "🌉",
		"sfx": "shrine_blessing",
		"vfx_style": "sparkle",
		"color": Color(0.56, 0.96, 0.92),
		"toast_th": "🌉 แสงวิญญาณเรืองรองอ่อนโยนเหนือราวสะพานไม้",
		"radius": 6.5
	},
	"seaplane_cove": {
		"wb_prop": "seaplane_cove_node",
		"title_en": "Adriatic Seaplane Cove",
		"title_th": "อ่าวเครื่องบินทะเล Adriatic",
		"icon": "✈️",
		"sfx": "seaplane_prop_rev",
		"vfx_style": "steam",
		"color": Color(0.46, 0.90, 1.0),
		"toast_th": "✈️ ใบพัดเครื่องบินทะเลหมุนรับลมทะเลและละอองคลื่นใส",
		"radius": 7.0
	},
	"boathouse": {
		"wb_prop": "coastal_boathouse_node",
		"title_en": "Ghibli Coastal Boathouse",
		"title_th": "อู่เรือชายฝั่ง Ghibli",
		"icon": "⚓",
		"sfx": "harbor_bell_chime",
		"vfx_style": "sparkle",
		"color": Color(0.62, 0.92, 1.0),
		"toast_th": "⚓ ระฆังทองเหลืองอู่เรือชายฝั่งกังวานรับเสียงคลื่น",
		"radius": 6.5
	},
	"antique_shop": {
		"wb_prop": "whisper_shop_node",
		"title_en": "Whisper Antique Shop",
		"title_th": "ร้านของเก่ากระซิบความทรงจำ",
		"icon": "🕰️",
		"sfx": "antique_clock_chime",
		"vfx_style": "sparkle",
		"color": Color(1.0, 0.84, 0.48),
		"toast_th": "🕰️ นาฬิกาโบราณในร้านกระซิบความทรงจำตีบอกเวลาอย่างนุ่มนวล",
		"radius": 6.2
	},
	"sunflower_mill": {
		"wb_prop": "sunflower_windmill_node",
		"title_en": "Sunflower Windmill",
		"title_th": "กังหันดอกทานตะวัน",
		"icon": "🌻",
		"sfx": "sunflower_pollen_gust",
		"vfx_style": "petals",
		"color": Color(1.0, 0.90, 0.34),
		"toast_th": "🌻 กังหันดอกทานตะวันพัดละอองเกสรสีทองระยิบระยับ",
		"radius": 6.8
	},
	"moon_shrine": {
		"wb_prop": "bamboo_moon_shrine_node",
		"title_en": "Kaguya Bamboo Moon-Shrine",
		"title_th": "ศาลเจ้าไผ่จันทราคางุยะ",
		"icon": "🎋",
		"sfx": "bamboo_flute_chime",
		"vfx_style": "sparkle",
		"color": Color(0.74, 0.96, 1.0),
		"toast_th": "🎋 เสียงขลุ่ยไม้ไผ่ก้องกังวานกลางศาลเจ้าจันทราคางุยะ",
		"radius": 6.4
	},
	"marsh_house": {
		"wb_prop": "marsh_house_node",
		"title_en": "Marnie Marsh-House",
		"title_th": "คฤหาสน์หนองน้ำมาร์นี",
		"icon": "🏡",
		"sfx": "marsh_tide_bell",
		"vfx_style": "steam",
		"color": Color(0.76, 0.94, 0.96),
		"toast_th": "🏡 กระดิ่งริมหนองน้ำมาร์นีดังแผ่วเบาในสายหมอกอุ่น",
		"radius": 6.5
	},
	"paper_obs": {
		"wb_prop": "paper_observatory_node",
		"title_en": "Jiro Paper-Plane Observatory",
		"title_th": "หอดูดาวเครื่องบินกระดาษ",
		"icon": "🛩️",
		"sfx": "wind_observatory_chime",
		"vfx_style": "petals",
		"color": Color(0.92, 0.96, 1.0),
		"toast_th": "🛩️ กังหันลมหอดูดาวส่งเสียงใสพร้อมกระแสลมสดชื่น",
		"radius": 6.6
	}
}
