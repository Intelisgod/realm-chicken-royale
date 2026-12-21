extends Node

signal gameplay_settings_changed
signal input_device_changed(device: String)

const WORLD_SCALE: float = 2.4
const MAP_RADIUS: float = 528.0
const ISLAND_LAND_RADIUS: float = 442.0
const ISLAND_SAND_RADIUS: float = 456.0
const WATER_LEVEL: float = -1.8
const DEFAULT_PORT: int = 7777
const BOT_VS_PLAYER_DAMAGE_MULT: float = 0.72
const PROJECTILE_GRAV_COMP_MAX_DIST: float = 38.0

const POI_LOCATIONS := [
	{
		"id": "crown_forge",
		"name": "Crown Forge",
		"thai": "ป้อมปราการกลาง",
		"pos": Vector3(0.0, 0.0, 0.0),
		"radius": 30.0,
		"height": 6.5,
		"theme": "castle"
	},
	{
		"id": "timber_forge",
		"name": "Timber Forge",
		"thai": "หมู่บ้านหิมะอัลไพน์",
		"pos": Vector3(-187.0, 0.0, -211.0),
		"radius": 26.0,
		"height": 8.5,
		"theme": "timber"
	},
	{
		"id": "sunstone_forge",
		"name": "Sunstone Forge",
		"thai": "หมู่บ้านใบไม้ร่วง",
		"pos": Vector3(221.0, 0.0, -115.0),
		"radius": 26.0,
		"height": 8.0,
		"theme": "autumn"
	},
	{
		"id": "highland_forge",
		"name": "Highland Forge",
		"thai": "หอคอยฝั่งใต้",
		"pos": Vector3(-101.0, 0.0, 230.0),
		"radius": 26.0,
		"height": 9.5,
		"theme": "highland"
	},
	{
		"id": "oasis_bazaar_forge",
		"name": "Oasis Bazaar Forge",
		"thai": "ตลาดโอเอซิส",
		"pos": Vector3(232.0, 5.4, 198.0),
		"radius": 36.0,
		"height": 5.4,
		"theme": "oasis"
	}
]

const MATCH_PACE_PRESETS := [
	{"id": "standard", "title": "👑 มาตรฐาน (8–10 นาที)"},
	{"id": "blitz", "title": "⚡ โหมดไว Blitz (3 นาที)"},
	{"id": "explore", "title": "🌿 ชมเกาะอิสระ (Cozy Tour — ปลอดบอท)"}
]

const BOT_DIFFICULTY_PRESETS := {
	"chill": {
		"title": "🌿 ชิล (มือใหม่)",
		"dmg_mult": 0.62,
		"spread_mult": 1.25,
		"pause_mult": 1.20,
		"aggro_range_mult": 0.82,
		"use_tactical_f": false,
		"tactical_f_chance": 0.0,
		"check_element_mismatch": false,
		"use_slide_vault": false,
		"use_mount_combat": false,
		"use_balcony_leap": false,
		"use_2f_cover_peek": false,
		"ember_rush_aggro": false,
		"harmony_build_iq": false
	},
	"normal": {
		"title": "⚔️ ปกติ (สมดุล)",
		"dmg_mult": 0.72,
		"spread_mult": 1.0,
		"pause_mult": 1.0,
		"aggro_range_mult": 1.0,
		"use_tactical_f": true,
		"tactical_f_chance": 0.48,
		"check_element_mismatch": true,
		"use_slide_vault": true,
		"use_mount_combat": true,
		"use_balcony_leap": false,
		"use_2f_cover_peek": true,
		"ember_rush_aggro": true,
		"harmony_build_iq": true
	},
	"veteran": {
		"title": "👑 มือโปร (BR Veteran)",
		"dmg_mult": 0.96,
		"spread_mult": 0.68,
		"pause_mult": 0.65,
		"aggro_range_mult": 1.18,
		"use_tactical_f": true,
		"tactical_f_chance": 0.88,
		"check_element_mismatch": true,
		"use_slide_vault": true,
		"use_mount_combat": true,
		"use_balcony_leap": true,
		"use_2f_cover_peek": true,
		"ember_rush_aggro": true,
		"harmony_build_iq": true
	}
}

const RARITY_MULTS := [1.00, 1.12, 1.24, 1.36]

const RARITY_TIERS := [
	{"name": "Common", "color": Color(0.75, 0.80, 0.86), "mult": 1.00, "shards": 25},
	{"name": "Rare", "color": Color(0.22, 0.90, 0.45), "mult": 1.12, "shards": 30},
	{"name": "Epic", "color": Color(0.74, 0.36, 1.00), "mult": 1.24, "shards": 42},
	{"name": "Legendary", "color": Color(1.00, 0.62, 0.10), "mult": 1.36, "shards": 55}
]

const CLASSES := {
	"warrior": {
		"id": "warrior",
		"title": "Warrior",
		"subtitle": "อัศวินขวานรูน",
		"model": "res://assets/models/heroes_female/RoyalHeroine.glb",
		"weapon_model": "res://assets/models/custom/weapon_axe.glb",
		"mythic_weapon_name": "Dragonlord Greataxe",
		"mythic_weapon_model": "res://assets/models/custom/weapon_mythic_axe.glb",
		"color": Color(0.95, 0.35, 0.25),
		"max_hp": 1750.0,
		"max_armor": 1500.0,
		"move_speed": 7.6,
		"weapon_name": "Runic Battleaxe",
		"damage": 245.0,
		"fire_cooldown": 0.62,
		"proj_speed": 78.0,
		"proj_gravity": 2.8,
		"proj_splash": 0.0,
		"proj_type": "axe",
		"range_pref": 22.0,
		"move_ability": {"name": "Heroic Leap", "desc": "กระโดดทุบพื้น 185 DMG", "cooldown": 7.5},
		"combat_ability": {"name": "Throwing Axe", "desc": "ขว้างขวานหนัก 360 DMG", "cooldown": 5.5},
		"passive": {"name": "Battle Forged", "desc": "ฟื้นเกราะ +18/วิ นอกการต่อสู้ & +180 เกราะเมื่อสังหาร"}
	},
	"mage": {
		"id": "mage",
		"title": "Mage",
		"subtitle": "จอมเวทเพลิงคริสตัล",
		"model": "res://assets/models/heroes_female/RoyalHeroine.glb",
		"weapon_model": "res://assets/models/custom/weapon_staff.glb",
		"mythic_weapon_name": "Astral Moonstaff",
		"mythic_weapon_model": "res://assets/models/custom/weapon_mythic_staff.glb",
		"color": Color(0.32, 0.65, 1.0),
		"max_hp": 1500.0,
		"max_armor": 1500.0,
		"move_speed": 7.4,
		"weapon_name": "Stone Staff",
		"damage": 145.0,
		"fire_cooldown": 0.34,
		"proj_speed": 104.0,
		"proj_gravity": 0.0,
		"proj_splash": 0.0,
		"proj_type": "arcane",
		"range_pref": 30.0,
		"move_ability": {"name": "Soar", "desc": "เหินเวหาพุ่งตามมุมกล้อง", "cooldown": 8.5},
		"combat_ability": {"name": "Fireball", "desc": "ลูกไฟระเบิด AoE 390 DMG", "cooldown": 6.0},
		"passive": {"name": "Arcane Surge", "desc": "ดื่มยาแรงขึ้น +30% (+585) & ยิงโดนลดคูลดาวน์สกิล"}
	},
	"assassin": {
		"id": "assassin",
		"title": "Assassin",
		"subtitle": "นักฆ่าสไนเปอร์พิษ",
		"model": "res://assets/models/heroes_female/RoyalHeroine.glb",
		"weapon_model": "res://assets/models/custom/weapon_sniper.glb",
		"mythic_weapon_name": "Voidstalker Railgun",
		"mythic_weapon_model": "res://assets/models/custom/weapon_mythic_sniper.glb",
		"color": Color(0.65, 0.38, 0.96),
		"max_hp": 1500.0,
		"max_armor": 1500.0,
		"move_speed": 7.8,
		"weapon_name": "Venom Sniper",
		"damage": 310.0,
		"fire_cooldown": 0.84,
		"proj_speed": 210.0,
		"proj_gravity": 0.0,
		"proj_splash": 0.0,
		"proj_type": "sniper",
		"range_pref": 42.0,
		"move_ability": {"name": "Blink", "desc": "วาร์ปพุ่งไปข้างหน้าทันที", "cooldown": 7.0},
		"combat_ability": {"name": "Concussion Bomb", "desc": "ระเบิดผลักกระเด็น 270 DMG", "cooldown": 6.5},
		"passive": {"name": "Phantom Stride", "desc": "สไนเปอร์ไกล >=26m ติดคริ +16% & Blink เพิ่มความเร็ววิ่ง"}
	},
	"hunter": {
		"id": "hunter",
		"title": "Hunter",
		"subtitle": "พรานธนูเอลฟ์",
		"model": "res://assets/models/heroes_female/RoyalHeroine.glb",
		"weapon_model": "res://assets/models/custom/weapon_bow.glb",
		"mythic_weapon_name": "Celestial Phoenix Bow",
		"mythic_weapon_model": "res://assets/models/custom/weapon_mythic_bow.glb",
		"color": Color(0.25, 0.88, 0.48),
		"max_hp": 1500.0,
		"max_armor": 1500.0,
		"move_speed": 7.7,
		"weapon_name": "Elven Longbow",
		"damage": 255.0,
		"fire_cooldown": 0.62,
		"proj_speed": 132.0,
		"proj_gravity": 1.0,
		"proj_splash": 0.0,
		"proj_type": "arrow",
		"range_pref": 34.0,
		"move_ability": {"name": "Dodge Roll", "desc": "กลิ้งหลบ + วิ่งไวชั่วคราว", "cooldown": 5.0},
		"combat_ability": {"name": "Blast Arrow", "desc": "ธนูระเบิด AoE 350 DMG", "cooldown": 5.8},
		"passive": {"name": "Wild Trail", "desc": "วิ่งบนทุ่งหญ้าไวขึ้น +12% & ยิงธนูรัวหลัง Dodge Roll"}
	}
}

const OUTFITS := {
	"female": [
		{"id": "class_default", "title": "ชุดประจำคลาส (Auto)"},
		{"id": "royal_heroine", "title": "ชุดจอมเวทราชวงศ์ (Realm Royal)", "model": "res://assets/models/heroes_female/RoyalHeroine.glb"},
		{"id": "valkyrie", "title": "ชุดอัศวินหญิง Valkyrie", "model": "res://assets/models/heroes_female/Medieval.glb"},
		{"id": "sorceress", "title": "ชุดแม่มดจอมเวท", "model": "res://assets/models/heroes_female/Witch.glb"},
		{"id": "royal_gown", "title": "ชุดราตรีเจ้าหญิงรอยัล", "model": "res://assets/models/heroes_female/Formal.glb"},
		{"id": "ranger", "title": "ชุดพรานป่าหญิง", "model": "res://assets/models/heroes_female/Adventurer.glb"},
		{"id": "shadow", "title": "ชุดสตรีทนักฆ่าหญิง", "model": "res://assets/models/heroes_female/Punk.glb"},
		{"id": "vanguard", "title": "ชุดคอมมานโดหญิง", "model": "res://assets/models/heroes_female/Soldier.glb"},
		{"id": "starlight", "title": "ชุดเกราะสตาร์ไลท์", "model": "res://assets/models/heroes_female/SciFi.glb"},
		{"id": "kiki_courier", "title": "ชุดแม่มดน้อยส่งของ Ghibli (Kiki Courier)", "model": "res://assets/models/heroes_female/KikiCourier.glb"},
		{"id": "wind_princess", "title": "ชุดเจ้าหญิงสายลม Ghibli (Wind Princess)", "model": "res://assets/models/heroes_female/WindPrincess.glb"},
		{"id": "spirit_wolf_princess", "title": "ชุดเจ้าหญิงหมาป่าป่ารัตนชาติ (Spirit Wolf Princess)", "model": "res://assets/models/heroes_female/SpiritWolfPrincess.glb"},
		{"id": "sophie_hatmaker", "title": "ชุดสาวร้านหมวกโซฟี Ghibli (Sophie Hatmaker)", "model": "res://assets/models/heroes_female/SophieHatmaker.glb"},
		{"id": "chihiro_bathhouse", "title": "ชุดจิฮิโระโรงอาบน้ำ Ghibli (Chihiro Bathhouse)", "model": "res://assets/models/heroes_female/ChihiroBathhouse.glb"},
		{"id": "nausicaa_glider", "title": "ชุดเจ้าหญิงหุบเขาสายลม Ghibli (Nausicaa Valley Glider)", "model": "res://assets/models/heroes_female/NausicaaGlider.glb"},
		{"id": "fio_sea_mechanic", "title": "ชุดช่างเครื่องบินทะเลฟีโอ Ghibli (Fio Sea-Mechanic)", "model": "res://assets/models/heroes_female/FioSeaMechanic.glb"},
		{"id": "ponyo_bubble_mage", "title": "ชุดภูตฟองสมุทรโปเนียว Ghibli (Ponyo Sea-Bubble)", "model": "res://assets/models/heroes_female/PonyoBubbleMage.glb"},
		{"id": "arrietty_borrower", "title": "ชุดอาริเอตตี้คนตัวจิ๋ว Ghibli (Arrietty Tiny Borrower)", "model": "res://assets/models/heroes_female/ArriettyBorrower.glb"},
		{"id": "kaguya_moon_princess", "title": "ชุดเจ้าหญิงจันทราคางุยะ Ghibli (Kaguya Moon Princess)", "model": "res://assets/models/heroes_female/KaguyaMoonPrincess.glb"},
		{"id": "marnie_marsh_dress", "title": "ชุดฤดูร้อนคฤหาสน์หนองน้ำมาร์นี Ghibli (Marnie Marsh Dress)", "model": "res://assets/models/heroes_female/MarnieMarshDress.glb"},
		{"id": "nausicaa_winter_cloak", "title": "ชุดคลุมเหมันต์แห่งหุบเขาอัลไพน์ Ghibli (Nausicaa Winter Cloak)", "model": "res://assets/models/heroes_female/NausicaaWinterCloak.glb"},
		{"id": "kushana_desert_nomad", "title": "ชุดเจ้าหญิงทะเลทรายโอเอซิส Ghibli (Kushana Desert Nomad)", "model": "res://assets/models/heroes_female/KushanaDesertNomad.glb"},
		{"id": "sheeta_sky_captain", "title": "ชุดกัปตันเรือเหาะลาพิวต้า Ghibli (Sheeta Sky Captain)", "model": "res://assets/models/heroes_female/SheetaSkyCaptain.glb"},
		{"id": "kiki_innkeeper_dress", "title": "ชุดแม่ครัวโรงเตี๊ยมกิกิ Ghibli (Cozy Tavern Innkeeper)", "model": "res://assets/models/heroes_female/KikiInnkeeperDress.glb"},
		{"id": "ponyo_sailor_dress", "title": "ชุดกะลาสีชายฝั่งโปเนียว Ghibli (Ponyo Coastal Sailor)", "model": "res://assets/models/heroes_female/PonyoSailorDress.glb"},
		{"id": "san_frost_emissary", "title": "ทูตออโรร่าฟรอสต์พีค [60th] (San Frost Emissary)", "model": "res://assets/models/heroes_female/SanFrostEmissary.glb"},
		{"id": "nausicaa_oasis_dancer", "title": "เจ้าหญิงโอเอซิสสุริยัน (Nausicaa Oasis Princess)", "model": "res://assets/models/heroes_female/NausicaaOasisDancer.glb"},
		{"id": "sophie_clockwork_scribe", "title": "นักบันทึกหอนาฬิกาฤดูใบไม้ร่วง (Sophie Clockwork Scribe)", "model": "res://assets/models/heroes_female/SophieClockworkScribe.glb"},
		{"id": "chihiro_festival_yukata", "title": "ยูกาตะเทศกาลจันทร์ซากุระ (Chihiro Festival Yukata)", "model": "res://assets/models/heroes_female/ChihiroFestivalYukata.glb"},
		{"id": "kiki_sky_star_witch", "title": "แม่มดน้อยแห่งดวงดาว [30th] (Kiki Sky-Star Witch)", "model": "res://assets/models/heroes_female/KikiSkyStarWitch.glb"}
	],
	"male": [
		{"id": "class_default", "title": "ชุดประจำคลาส (Auto)"},
		{"id": "royal_hero", "title": "ชุดอัศวินราชวงศ์ (Realm Royal)", "model": "res://assets/models/heroes_male/RoyalHero.glb"},
		{"id": "paladin", "title": "ชุดอัศวินเกราะเหล็ก", "model": "res://assets/models/heroes_male/KnightCharacter.glb"},
		{"id": "king", "title": "ชุดราชันย์นักรบ", "model": "res://assets/models/heroes_male/King.glb"},
		{"id": "ranger", "title": "ชุดนักผจญภัยชาย", "model": "res://assets/models/heroes_male/Adventurer.glb"},
		{"id": "shadow", "title": "ชุดนักฆ่าเงา", "model": "res://assets/models/heroes_male/Punk.glb"},
		{"id": "royal_suit", "title": "ชุดสูทเจ้าชาย", "model": "res://assets/models/heroes_male/Suit.glb"},
		{"id": "tactical", "title": "ชุดเกราะจู่โจม", "model": "res://assets/models/heroes_male/Swat.glb"},
		{"id": "sky_aviator", "title": "ชุดนักบินเหินฟ้า Ghibli (Sky Aviator)", "model": "res://assets/models/heroes_male/SkyAviator.glb"},
		{"id": "forest_wanderer", "title": "ชุดนักพเนจรป่า Ghibli (Forest Wanderer)", "model": "res://assets/models/heroes_male/ForestWanderer.glb"},
		{"id": "howl_starlight_wizard", "title": "ชุดพ่อมดคฤหาสน์ดารา Ghibli (Howl Starlight Wizard)", "model": "res://assets/models/heroes_male/HowlStarlightWizard.glb"},
		{"id": "pazu_sky_engineer", "title": "ชุดช่างเรือเหาะปาซู Ghibli (Pazu Sky Engineer)", "model": "res://assets/models/heroes_male/PazuSkyEngineer.glb"},
		{"id": "haku_river_guardian", "title": "ชุดฮาคุผู้พิทักษ์สายน้ำ Ghibli (Haku River Guardian)", "model": "res://assets/models/heroes_male/HakuRiverGuardian.glb"},
		{"id": "ashitaka_emishi", "title": "ชุดเจ้าชายอาชิทากะ Ghibli (Ashitaka Emishi)", "model": "res://assets/models/heroes_male/AshitakaEmishi.glb"},
		{"id": "porco_ace_pilot", "title": "ชุดนักบินเอซแห่งเอเดรียติก Ghibli (Porco Ace Pilot)", "model": "res://assets/models/heroes_male/PorcoAcePilot.glb"},
		{"id": "sosuke_harbor_captain", "title": "ชุดกัปตันท่าเรือโซสุเกะ Ghibli (Sosuke Harbor Captain)", "model": "res://assets/models/heroes_male/SosukeHarborCaptain.glb"},
		{"id": "sho_garden_scholar", "title": "ชุดนักพฤกษศาสตร์สวนลับโช Ghibli (Sho Garden Scholar)", "model": "res://assets/models/heroes_male/ShoGardenScholar.glb"},
		{"id": "baron_cat_gentleman", "title": "ชุดสุภาพบุรุษแมวบารอน Ghibli (Baron Cat Gentleman)", "model": "res://assets/models/heroes_male/BaronCatGentleman.glb"},
		{"id": "jiro_sky_designer", "title": "ชุดวิศวกรนักออกแบบปีกนภาจิโร่ Ghibli (Jiro Sky Designer)", "model": "res://assets/models/heroes_male/JiroSkyDesigner.glb"},
		{"id": "howl_alpine_coat", "title": "ชุดโค้ทขนแกะหิมะอัลไพน์ฮาวล์ Ghibli (Howl Alpine Coat)", "model": "res://assets/models/heroes_male/HowlAlpineCoat.glb"},
		{"id": "arren_oasis_wanderer", "title": "ชุดนักเดินทางทะเลทรายโอเอซิส Ghibli (Arren Oasis Wanderer)", "model": "res://assets/models/heroes_male/ArrenOasisWanderer.glb"},
		{"id": "calcifer_forge_smith", "title": "ชุดช่างหลอมคัลซิเฟอร์ Ghibli (Calcifer Forge Smith)", "model": "res://assets/models/heroes_male/CalciferForgeSmith.glb"},
		{"id": "tombo_striped_aviator", "title": "ชุดนักผจญภัยเสื้อลายทาง Ghibli (Tombo Striped Adventurer)", "model": "res://assets/models/heroes_male/TomboStripedAviator.glb"},
		{"id": "haku_shrine_kimono", "title": "ชุดกิโมโนศาลเจ้าสายน้ำฮาคุ Ghibli (Haku Shrine Kimono)", "model": "res://assets/models/heroes_male/HakuShrineKimono.glb"},
		{"id": "howl_anniversary_prince", "title": "เจ้าชายดาราฉลองครบรอบ 60 (Howl Star Prince)", "model": "res://assets/models/heroes_male/HowlAnniversaryPrince.glb"},
		{"id": "ashitaka_dune_nomad", "title": "เจ้าชายนักเดินทางเนินทราย (Ashitaka Dune Nomad)", "model": "res://assets/models/heroes_male/AshitakaDuneNomad.glb"},
		{"id": "baron_clockwork_gent", "title": "สุภาพบุรุษนาฬิกาจักรกลบารอน (Baron Clockwork Gent)", "model": "res://assets/models/heroes_male/BaronClockworkGent.glb"},
		{"id": "haku_festival_hakama", "title": "ฮาโอริเทศกาลโคมวิญญาณ (Haku Festival Hakama)", "model": "res://assets/models/heroes_male/HakuFestivalHakama.glb"},
		{"id": "pazu_sky_navigator", "title": "นักเดินอากาศลาพิวต้า (Pazu Sky Navigator)", "model": "res://assets/models/heroes_male/PazuSkyNavigator.glb"}
	]
}

const FEMALE_CLASS_MODELS := {
	"warrior": "res://assets/models/heroes_female/RoyalHeroine.glb",
	"mage": "res://assets/models/heroes_female/RoyalHeroine.glb",
	"assassin": "res://assets/models/heroes_female/RoyalHeroine.glb",
	"hunter": "res://assets/models/heroes_female/RoyalHeroine.glb"
}

const MALE_CLASS_MODELS := {
	"warrior": "res://assets/models/heroes_male/RoyalHero.glb",
	"mage": "res://assets/models/heroes_male/RoyalHero.glb",
	"assassin": "res://assets/models/heroes_male/RoyalHero.glb",
	"hunter": "res://assets/models/heroes_male/RoyalHero.glb"
}

const SKINS := {
	"royal_azure": {
		"id": "royal_azure",
		"title": "Royal Azure",
		"thai": "น้ำเงิน-ทอง รอยัล",
		"primary": Color(0.14, 0.44, 0.90),
		"secondary": Color(0.10, 0.16, 0.34),
		"trim_metal": Color(0.98, 0.78, 0.22),
		"hair": Color(0.92, 0.74, 0.38),
		"gem_glow": Color(0.24, 0.88, 1.0),
		"cape": Color(0.10, 0.32, 0.78),
		"metallic": 0.25,
		"roughness": 0.45
	},
	"sakura_empress": {
		"id": "sakura_empress",
		"title": "Sakura Empress",
		"thai": "ซากุระ-ขาวมุก",
		"primary": Color(0.96, 0.46, 0.68),
		"secondary": Color(0.92, 0.88, 0.94),
		"trim_metal": Color(0.98, 0.72, 0.62),
		"hair": Color(0.98, 0.72, 0.84),
		"gem_glow": Color(1.0, 0.36, 0.78),
		"cape": Color(0.86, 0.32, 0.56),
		"metallic": 0.18,
		"roughness": 0.42
	},
	"crimson_valkyrie": {
		"id": "crimson_valkyrie",
		"title": "Crimson Valkyrie",
		"thai": "แดงเพลิง-ทอง",
		"primary": Color(0.82, 0.14, 0.20),
		"secondary": Color(0.16, 0.14, 0.18),
		"trim_metal": Color(1.0, 0.78, 0.20),
		"hair": Color(0.92, 0.92, 0.96),
		"gem_glow": Color(1.0, 0.46, 0.10),
		"cape": Color(0.68, 0.08, 0.14),
		"metallic": 0.32,
		"roughness": 0.40
	},
	"arcane_amethyst": {
		"id": "arcane_amethyst",
		"title": "Arcane Amethyst",
		"thai": "ม่วงจอมเวท-เงิน",
		"primary": Color(0.52, 0.24, 0.88),
		"secondary": Color(0.18, 0.14, 0.34),
		"trim_metal": Color(0.84, 0.88, 0.96),
		"hair": Color(0.82, 0.74, 0.98),
		"gem_glow": Color(0.76, 0.42, 1.0),
		"cape": Color(0.38, 0.16, 0.72),
		"metallic": 0.22,
		"roughness": 0.44
	},
	"emerald_elf": {
		"id": "emerald_elf",
		"title": "Emerald Ranger",
		"thai": "เขียวมรกต-ทอง",
		"primary": Color(0.14, 0.64, 0.36),
		"secondary": Color(0.42, 0.26, 0.16),
		"trim_metal": Color(0.94, 0.76, 0.26),
		"hair": Color(0.56, 0.32, 0.18),
		"gem_glow": Color(0.30, 1.0, 0.54),
		"cape": Color(0.10, 0.48, 0.26),
		"metallic": 0.15,
		"roughness": 0.52
	},
	"obsidian_gold": {
		"id": "obsidian_gold",
		"title": "Obsidian Eclipse",
		"thai": "ดำทมิฬ-นีออน",
		"primary": Color(0.12, 0.13, 0.18),
		"secondary": Color(0.22, 0.24, 0.32),
		"trim_metal": Color(0.98, 0.76, 0.18),
		"hair": Color(0.14, 0.15, 0.20),
		"gem_glow": Color(0.18, 0.92, 1.0),
		"cape": Color(0.10, 0.11, 0.16),
		"metallic": 0.55,
		"roughness": 0.35
	},
	"celestial_gold": {
		"id": "celestial_gold",
		"title": "Celestial Seraph",
		"thai": "ขาวมุก-ทองศักดิ์สิทธิ์",
		"primary": Color(0.95, 0.94, 0.90),
		"secondary": Color(0.84, 0.74, 0.52),
		"trim_metal": Color(1.0, 0.82, 0.28),
		"hair": Color(1.0, 0.90, 0.62),
		"gem_glow": Color(0.32, 0.94, 1.0),
		"cape": Color(0.92, 0.88, 0.78),
		"metallic": 0.28,
		"roughness": 0.36
	},
	"frost_queen": {
		"id": "frost_queen",
		"title": "Frost Monarch",
		"thai": "น้ำแข็งคริสตัล-เงิน",
		"primary": Color(0.38, 0.78, 0.98),
		"secondary": Color(0.18, 0.32, 0.54),
		"trim_metal": Color(0.88, 0.94, 1.0),
		"hair": Color(0.92, 0.96, 1.0),
		"gem_glow": Color(0.45, 0.96, 1.0),
		"cape": Color(0.24, 0.60, 0.88),
		"metallic": 0.34,
		"roughness": 0.32
	},
	"solar_paladin": {
		"id": "solar_paladin",
		"title": "Solar Paladin",
		"thai": "ทองสุริยัน-แดงหลวง",
		"primary": Color(0.96, 0.76, 0.22),
		"secondary": Color(0.68, 0.14, 0.18),
		"trim_metal": Color(1.0, 0.90, 0.42),
		"hair": Color(0.98, 0.84, 0.42),
		"gem_glow": Color(1.0, 0.68, 0.14),
		"cape": Color(0.78, 0.16, 0.18),
		"metallic": 0.52,
		"roughness": 0.28
	},
	"midnight_witch": {
		"id": "midnight_witch",
		"title": "Midnight Starlight",
		"thai": "น้ำเงินรัตติกาล-ม่วงดารา",
		"primary": Color(0.16, 0.14, 0.42),
		"secondary": Color(0.38, 0.16, 0.62),
		"trim_metal": Color(0.98, 0.82, 0.28),
		"hair": Color(0.76, 0.82, 1.0),
		"gem_glow": Color(0.34, 0.94, 1.0),
		"cape": Color(0.26, 0.12, 0.48),
		"metallic": 0.24,
		"roughness": 0.38
	},
	"starlight_valkyrie": {
		"id": "starlight_valkyrie",
		"title": "Starlight Seraph",
		"thai": "มุกดารา-โรสโกลด์",
		"primary": Color(0.78, 0.84, 0.98),
		"secondary": Color(0.28, 0.24, 0.48),
		"trim_metal": Color(0.98, 0.74, 0.56),
		"hair": Color(0.98, 0.86, 0.94),
		"gem_glow": Color(0.32, 0.96, 1.0),
		"cape": Color(0.42, 0.48, 0.88),
		"metallic": 0.34,
		"roughness": 0.32
	},
	"autumn_monarch": {
		"id": "autumn_monarch",
		"title": "Autumn Sovereign",
		"thai": "อำพันเพลิง-บรอนซ์ทอง",
		"primary": Color(0.86, 0.36, 0.14),
		"secondary": Color(0.26, 0.14, 0.10),
		"trim_metal": Color(1.0, 0.82, 0.28),
		"hair": Color(0.96, 0.64, 0.26),
		"gem_glow": Color(1.0, 0.72, 0.18),
		"cape": Color(0.68, 0.18, 0.10),
		"metallic": 0.38,
		"roughness": 0.36
	},
	"moonlight_paladin": {
		"id": "moonlight_paladin",
		"title": "Moonlight Paladin",
		"thai": "เงินจันทรา-ครามทอง",
		"primary": Color(0.84, 0.90, 0.98),
		"secondary": Color(0.16, 0.22, 0.44),
		"trim_metal": Color(1.0, 0.86, 0.36),
		"hair": Color(0.86, 0.92, 1.0),
		"gem_glow": Color(0.36, 0.92, 1.0),
		"cape": Color(0.22, 0.34, 0.78),
		"metallic": 0.44,
		"roughness": 0.30
	},
	"kitsune_shrine": {
		"id": "kitsune_shrine",
		"title": "Kitsune Shrine",
		"thai": "ขาวบริสุทธิ์-แดงชาด",
		"primary": Color(0.96, 0.94, 0.92),
		"secondary": Color(0.86, 0.16, 0.22),
		"trim_metal": Color(1.0, 0.80, 0.24),
		"hair": Color(0.98, 0.96, 0.98),
		"gem_glow": Color(1.0, 0.46, 0.20),
		"cape": Color(0.88, 0.14, 0.20),
		"metallic": 0.20,
		"roughness": 0.40
	},
	"sylvan_fae": {
		"id": "sylvan_fae",
		"title": "Sylvan Fae",
		"thai": "มรกตพนา-ทองคำชมพู",
		"primary": Color(0.24, 0.82, 0.56),
		"secondary": Color(0.14, 0.36, 0.24),
		"trim_metal": Color(1.0, 0.86, 0.34),
		"hair": Color(0.76, 1.0, 0.84),
		"gem_glow": Color(0.38, 1.0, 0.72),
		"cape": Color(1.0, 0.62, 0.80),
		"metallic": 0.24,
		"roughness": 0.36
	},
	"ocean_sovereign": {
		"id": "ocean_sovereign",
		"title": "Ocean Sovereign",
		"thai": "สมุทรไพลิน-ไข่มุก",
		"primary": Color(0.16, 0.66, 0.92),
		"secondary": Color(0.10, 0.24, 0.46),
		"trim_metal": Color(0.92, 0.96, 1.0),
		"hair": Color(0.70, 0.94, 1.0),
		"gem_glow": Color(0.28, 0.94, 1.0),
		"cape": Color(0.14, 0.44, 0.86),
		"metallic": 0.38,
		"roughness": 0.28
	}
}

const BACK_ACCESSORIES := [
	{"id": "none", "title": "ผ้าคลุมเดิม (Default)", "slot": "default", "bone": "", "slot_label": "ผ้าคลุมชุดเดิม (Default Cape)"},
	{"id": "seraph_wings", "title": "ปีกวัลคีรี (Seraph Wings)", "model": "res://assets/models/custom/acc_wings_seraph.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "dragon_wings", "title": "ปีกมังกรราชันย์ (Dragon Wings)", "model": "res://assets/models/custom/acc_wings_dragon.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "arcane_halo", "title": "วงแหวนคริสตัลจอมเวท (Arcane Halo)", "model": "res://assets/models/custom/acc_arcane_halo.glb", "slot": "halo", "bone": "spine_03", "slot_label": "วงแหวนหลัง (Back Halo)"},
	{"id": "royal_aegis_shield", "title": "โล่เกียรติยศอัศวิน (Aegis Back-Shield)", "model": "res://assets/models/custom/acc_shield_royal_crest.glb", "slot": "forearm_l", "bone": "lowerarm_l", "slot_label": "สวมแขนซ้าย (Left Forearm)"},
	{"id": "butterfly_wings", "title": "ปีกผีเสื้อคริสตัล (Prism Butterfly Wings)", "model": "res://assets/models/custom/acc_wings_butterfly_crystal.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "chicken_backpack", "title": "กระเป๋าน้องไก่ฟ้าตุ๊กตา (Mini Blue Chicken Pack)", "model": "res://assets/models/custom/acc_chicken_plush_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "dual_katana", "title": "ดาบคาตานะคู่ไขว้หลัง (Royal Dual-Katana Pack)", "model": "res://assets/models/custom/acc_dual_katana_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "aurora_wings", "title": "ปีกคริสตัลออโรร่า (Aurora Seraph Wings)", "model": "res://assets/models/custom/acc_wings_aurora_seraph.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "phoenix_wings", "title": "ปีกเพลิงฟีนิกซ์สุริยัน (Celestial Phoenix Wings)", "model": "res://assets/models/custom/acc_wings_celestial_phoenix.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "starlight_mantle", "title": "ผ้าคลุมดาราเซเลสเชียล (Starlight Mantle)", "model": "res://assets/models/custom/acc_wings_starlight_mantle.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีก/ผ้าคลุมหลัง (Upper Back Mantle)"},
	{"id": "fairy_leaf_wings", "title": "ปีกใบไม้ภูตพฤกษา (Sylvan Fairy Leaf Wings)", "model": "res://assets/models/custom/acc_wings_fairy_leaf.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "ghibli_satchel", "title": "กระเป๋านักเดินทางทุ่งหญ้า (Ghibli Meadow Rucksack)", "model": "res://assets/models/custom/acc_back_ghibli_satchel.glb", "slot": "waist_hip", "bone": "spine_01", "slot_label": "คาดเอว/สะโพก (Waist / Hip)"},
	{"id": "sky_glider_pack", "title": "ปีกเครื่องร่อนสายลม Ghibli (Sky Glider Wings)", "model": "res://assets/models/custom/acc_back_sky_glider_pack.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกเครื่องร่อน (Upper Back Wings)"},
	{"id": "kiki_jiji_basket", "title": "ตะกร้าน้องแมวดำ Jiji (Kiki's Kitten Basket)", "model": "res://assets/models/custom/acc_back_kiki_jiji_basket.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "soot_lantern_pack", "title": "โคมเขม่าน้อยแสนซน (Soot-Sprite Lantern Pack)", "model": "res://assets/models/custom/acc_back_soot_lantern_pack.glb", "slot": "waist_hip", "bone": "spine_01", "slot_label": "คาดเอว/สะโพก (Waist / Hip)"},
	{"id": "spirit_paper_wings", "title": "ริบบิ้นกระดาษวิญญาณฮาคุ (Haku Paper-Spirit Ribbons)", "model": "res://assets/models/custom/acc_back_spirit_paper_wings.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "calcifer_lantern", "title": "ตะเกียงภูตไฟคัลซิเฟอร์ (Calcifer Hearth Pack)", "model": "res://assets/models/custom/acc_back_calcifer_lantern_cloak.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "laputa_crystal_wings", "title": "ปีกผลึกฟ้าลาพิวต้า (Laputa Volucite Wings)", "model": "res://assets/models/custom/acc_back_laputa_crystal_wings.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "kiki_broom_pack", "title": "ไม้กวาดวิเศษกิกิ & โคมไฟ (Kiki Broom & Lantern)", "model": "res://assets/models/custom/acc_back_kiki_broom_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "totoro_umbrella_pack", "title": "ร่มฝนโทโทโร่ & ห่อลูกโอ๊ค (Totoro Umbrella Pack)", "model": "res://assets/models/custom/acc_back_totoro_umbrella_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "ohmu_plush_pack", "title": "กระเป๋าตุ๊กตาโอห์มตาฟ้า Ghibli (Ohmu Plush Pack)", "model": "res://assets/models/custom/acc_back_ohmu_plush_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "seaplane_prop_pack", "title": "ปีกเครื่องบินทะเลใบพัดทองเหลือง (Adriatic Seaplane Pack)", "model": "res://assets/models/custom/acc_back_seaplane_prop_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "goldfish_bubble_pack", "title": "เป้ฟองสมุทรปลาทองโปเนียว (Ponyo Goldfish Bubble Pack)", "model": "res://assets/models/custom/acc_back_goldfish_bubble_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "borrower_pin_pack", "title": "เป้เข็มหมุดดาบ & หลอดด้ายอาริเอตตี้ (Borrower Pin Pack)", "model": "res://assets/models/custom/acc_back_borrower_pin_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "moon_cloud_ribbon", "title": "วงแหวนพระจันทร์เสี้ยวเมฆาทองคางุยะ (Kaguya Moon Cloud Halo)", "model": "res://assets/models/custom/acc_back_moon_cloud_ribbon.glb", "slot": "halo", "bone": "spine_03", "slot_label": "วงแหวนหลัง (Back Halo)"},
	{"id": "paper_plane_pack", "title": "กระเป๋านักออกแบบ & เครื่องบินกระดาษจิโร่ (Jiro Paper-Plane Pack)", "model": "res://assets/models/custom/acc_back_paper_plane_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "alpine_ski_pack", "title": "เป้สกีไม้ & ตะเกียงหิมะอัลไพน์ (Alpine Ski Expedition Pack)", "model": "res://assets/models/custom/acc_back_alpine_ski_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "desert_carpet_pack", "title": "พรมวิเศษม้วน & ตะเกียงโอเอซิส (Desert Magic Carpet Pack)", "model": "res://assets/models/custom/acc_back_desert_carpet_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "airship_propeller_pack", "title": "เป้ใบพัดเรือเหาะทองเหลืองคู่ (Royal Airship Propeller Pack)", "model": "res://assets/models/custom/acc_back_airship_propeller_pack.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "kodama_lantern_wreath", "title": "วงแหวนตะเกียงโคดามะเรืองแสง (Kodama Lantern Wreath)", "model": "res://assets/models/custom/acc_back_kodama_lantern_wreath.glb", "slot": "back", "bone": "spine_03", "slot_label": "ติดหลัง (Upper Back)"},
	{"id": "sun_carpet_wings", "title": "ริบบิ้นพรมสุริยัน & ตะเกียงโอเอซิส (Sun-Carpet Wing Ribbons)", "model": "res://assets/models/custom/acc_back_sun_carpet_wings.glb", "slot": "wings", "bone": "spine_03", "slot_label": "ปีกหลัง (Upper Back Wings)"},
	{"id": "festival_taiko_halo", "title": "วงแหวนกลองไทโกะเทศกาลวิญญาณ (Festival Taiko Drum Halo)", "model": "res://assets/models/custom/acc_back_festival_taiko_halo.glb", "slot": "halo", "bone": "spine_03", "slot_label": "วงแหวนหลัง (Back Halo)"}
]

const TIME_OF_DAY_PRESETS := [
	{"id": "morning", "title": "☀️ เช้าแดดสดใส (Morning Sun)"},
	{"id": "sunset", "title": "🌅 ยามเย็นสีทอง (Golden Sunset)"},
	{"id": "twilight", "title": "🌙 ราตรีเวทมนตร์ (Twilight Arcane)"}
]

const DROP_ZONE_PRESETS := [
	{"id": "random", "title": "🎲 สุ่มตามดวง (Random)", "pos2": Vector2.ZERO},
	{"id": "crown", "title": "🏰 ป้อมปราการกลาง (Crown Forge)", "pos2": Vector2(0.0, 22.0)},
	{"id": "alpine", "title": "❄️ หมู่บ้านหิมะอัลไพน์ (Frostpeak)", "pos2": Vector2(-175.0, -168.0)},
	{"id": "sunstone", "title": "🍂 หมู่บ้านใบไม้ร่วง (Sunstone)", "pos2": Vector2(200.0, -84.0)},
	{"id": "highland", "title": "🌿 หอคอยทุ่งหญ้าใต้ (Highland)", "pos2": Vector2(-95.0, 184.0)},
	{"id": "oasis", "title": "🏜️ ตลาดโอเอซิส (Oasis Bazaar)", "pos2": Vector2(220.0, 182.0)},
	{"id": "spirit_forest", "title": "🌲 ป่าวิญญาณโบราณ (Spirit Forest)", "pos2": Vector2(-232.0, 168.0)},
	{"id": "caldera", "title": "🌋 ปล่องภูเขาไฟคัลซิเฟอร์ (Caldera)", "pos2": Vector2(18.0, -304.0)}
]

const CHICKEN_SKINS := {
	"blue_royal": {"id": "blue_royal", "title": "ฟ้าสดใส (Blue Royal)"},
	"sakura_chick": {"id": "sakura_chick", "title": "ชมพูพีช (Sakura Peach)", "primary": Color(1.0, 0.64, 0.78), "light": Color(1.0, 0.84, 0.90), "mid": Color(0.95, 0.50, 0.68)},
	"golden_chick": {"id": "golden_chick", "title": "ไก่ทองคำ (Golden Royal)", "primary": Color(1.0, 0.80, 0.22), "light": Color(1.0, 0.92, 0.56), "mid": Color(0.94, 0.66, 0.14)},
	"arcane_chick": {"id": "arcane_chick", "title": "ม่วงเวทมนตร์ (Arcane Mystic)", "primary": Color(0.60, 0.36, 0.96), "light": Color(0.80, 0.66, 1.0), "mid": Color(0.46, 0.24, 0.84)},
	"emerald_chick": {"id": "emerald_chick", "title": "เขียวมรกต (Emerald Sprite)", "primary": Color(0.24, 0.86, 0.56), "light": Color(0.64, 0.98, 0.78), "mid": Color(0.14, 0.68, 0.42)},
	"snow_angel": {"id": "snow_angel", "title": "หิมะสีมุก (Snow Angel Pearl)", "primary": Color(0.93, 0.96, 1.0), "light": Color(1.0, 1.0, 1.0), "mid": Color(0.76, 0.88, 0.98)},
	"crimson_phoenix": {"id": "crimson_phoenix", "title": "เพลิงฟีนิกซ์ (Flame Phoenix)", "primary": Color(1.0, 0.42, 0.22), "light": Color(1.0, 0.78, 0.42), "mid": Color(0.88, 0.24, 0.16)},
	"starlight_indigo": {"id": "starlight_indigo", "title": "ครามดารา (Starlight Indigo)", "primary": Color(0.32, 0.44, 0.96), "light": Color(0.64, 0.82, 1.0), "mid": Color(0.20, 0.28, 0.78)},
	"mint_cloud": {"id": "mint_cloud", "title": "เขียวมินต์พาสเทล (Mint Cloud)", "primary": Color(0.46, 0.94, 0.82), "light": Color(0.80, 1.0, 0.94), "mid": Color(0.28, 0.78, 0.68)},
	"peach_blossom": {"id": "peach_blossom", "title": "พีชซอฟต์ครีม (Peach Blossom)", "primary": Color(1.0, 0.72, 0.56), "light": Color(1.0, 0.90, 0.80), "mid": Color(0.95, 0.50, 0.44)},
	"lavender_dream": {"id": "lavender_dream", "title": "ลาเวนเดอร์ทไวไลท์ (Twilight Lavender)", "primary": Color(0.76, 0.66, 0.98), "light": Color(0.92, 0.88, 1.0), "mid": Color(0.58, 0.46, 0.86)},
	"yuzu_onsen": {"id": "yuzu_onsen", "title": "ส้มยูซุออนเซ็น (Sunny Yuzu Onsen)", "primary": Color(1.0, 0.82, 0.34), "light": Color(1.0, 0.96, 0.78), "mid": Color(0.96, 0.64, 0.16)},
	"ponyo_coral": {"id": "ponyo_coral", "title": "ปะการังโปเนียว (Ponyo Coral Red)", "primary": Color(1.0, 0.48, 0.44), "light": Color(1.0, 0.84, 0.78), "mid": Color(0.92, 0.28, 0.28)},
	"kodama_ivory": {"id": "kodama_ivory", "title": "ภูตไม้โคดามะเรืองแสง (Kodama Spirit Ivory)", "primary": Color(0.92, 0.99, 0.94), "light": Color(0.98, 1.0, 0.98), "mid": Color(0.68, 0.92, 0.80)},
	"haku_jade_spirit": {"id": "haku_jade_spirit", "title": "เขียวหยกสายน้ำฮาคุ (Haku Jade Spirit)", "primary": Color(0.28, 0.86, 0.78), "light": Color(0.76, 1.0, 0.96), "mid": Color(0.16, 0.66, 0.62)},
	"teto_amber_fox": {"id": "teto_amber_fox", "title": "กระรอกจิ้งจอกน้อยเทโตะอำพัน (Teto Amber Fox)", "primary": Color(0.92, 0.52, 0.22), "light": Color(1.0, 0.92, 0.76), "mid": Color(0.72, 0.34, 0.14)},
	"adriatic_crimson": {"id": "adriatic_crimson", "title": "แดงเอซทะเลเอเดรียติก (Adriatic Ace Crimson)", "primary": Color(0.90, 0.22, 0.22), "light": Color(1.0, 0.92, 0.84), "mid": Color(0.68, 0.12, 0.14)},
	"seafoam_coral": {"id": "seafoam_coral", "title": "ฟองสมุทรอควาปะการัง (Ponyo Seafoam Aqua)", "primary": Color(0.24, 0.84, 0.88), "light": Color(0.78, 0.98, 1.0), "mid": Color(0.96, 0.48, 0.44)},
	"clover_meadow": {"id": "clover_meadow", "title": "ทุ่งโคลเวอร์อาริเอตตี้ (Borrower Clover Meadow)", "primary": Color(0.26, 0.78, 0.44), "light": Color(0.84, 0.98, 0.84), "mid": Color(0.88, 0.24, 0.28)},
	"lunar_pearl": {"id": "lunar_pearl", "title": "ไข่มุกจันทราคางุยะ (Kaguya Lunar Pearl)", "primary": Color(0.88, 0.96, 0.92), "light": Color(1.0, 0.98, 0.90), "mid": Color(0.56, 0.86, 0.78)},
	"marsh_mist_blue": {"id": "marsh_mist_blue", "title": "ฟ้าม่านหมอกหนองน้ำมาร์นี (Marnie Marsh Mist Blue)", "primary": Color(0.54, 0.84, 0.96), "light": Color(0.96, 0.97, 0.99), "mid": Color(0.32, 0.62, 0.84)},
	"alpine_frost_pearl": {"id": "alpine_frost_pearl", "title": "ไข่มุกน้ำแข็งเกล็ดหิมะอัลไพน์ (Alpine Frost Pearl)", "primary": Color(0.76, 0.94, 1.0), "light": Color(0.99, 0.99, 1.0), "mid": Color(0.46, 0.78, 0.96)},
	"desert_amber_gold": {"id": "desert_amber_gold", "title": "ทองคำอำพันเนินทรายโอเอซิส (Desert Amber Gold)", "primary": Color(0.96, 0.72, 0.28), "light": Color(1.0, 0.95, 0.80), "mid": Color(0.84, 0.50, 0.16)},
	"calcifer_ember_glow": {"id": "calcifer_ember_glow", "title": "คัลซิเฟอร์ส้มเพลิง (Calcifer Ember)", "primary": Color(0.98, 0.48, 0.24), "light": Color(1.0, 0.86, 0.54), "mid": Color(0.86, 0.28, 0.16)},
	"sky_captain_cerulean": {"id": "sky_captain_cerulean", "title": "กัปตันนภาคราม (Sky Captain Cerulean)", "primary": Color(0.24, 0.64, 0.94), "light": Color(0.96, 0.97, 1.0), "mid": Color(0.14, 0.36, 0.78)},
	"glacier_wyrm_frost": {"id": "glacier_wyrm_frost", "title": "ฟ้าคริสตัลมังกรหิมะ (Glacier Wyrm Frost)", "primary": Color(0.42, 0.88, 1.0), "light": Color(0.95, 0.99, 1.0), "mid": Color(0.20, 0.72, 0.84)},
	"starforge_anniversary_gold": {"id": "starforge_anniversary_gold", "title": "ทองดาราฉลองครบรอบ 60 (Starforge Anniversary Gold)", "primary": Color(0.98, 0.82, 0.36), "light": Color(1.0, 0.96, 0.80), "mid": Color(0.86, 0.58, 0.16)},
	"oasis_turquoise_gold": {"id": "oasis_turquoise_gold", "title": "เทอร์ควอยซ์ทองโอเอซิส (Oasis Turquoise Gold)", "primary": Color(0.18, 0.80, 0.82), "light": Color(0.98, 0.94, 0.72), "mid": Color(0.94, 0.72, 0.22)},
	"konpeito_starfall_pastel": {"id": "konpeito_starfall_pastel", "title": "ลูกกวาดดาวตกพาสเทล (Konpeito Starfall Pastel)", "primary": Color(0.98, 0.72, 0.88), "light": Color(0.94, 0.98, 0.96), "mid": Color(0.68, 0.88, 0.98)},
	"autumn_clockwork_brass": {"id": "autumn_clockwork_brass", "title": "ทองเหลืองฤดูใบไม้ร่วง (Autumn Clockwork Brass)", "primary": Color(0.90, 0.56, 0.24), "light": Color(1.0, 0.92, 0.72), "mid": Color(0.68, 0.30, 0.16)},
	"hanami_dango_tricolor": {"id": "hanami_dango_tricolor", "title": "ดังโงะสามสีฮานามิ (Hanami Tricolor Dango)", "primary": Color(0.98, 0.72, 0.82), "light": Color(0.99, 0.98, 0.94), "mid": Color(0.56, 0.86, 0.60)},
	"starlight_cloud_pastel": {"id": "starlight_cloud_pastel", "title": "ปุยเมฆพาสเทลดวงดาว (Starlight Cloud Pastel)", "primary": Color(0.76, 0.90, 1.0), "light": Color(0.99, 0.98, 0.93), "mid": Color(0.56, 0.78, 0.98)}
}

const CHICKEN_HATS := [
	{"id": "crown", "title": "มงกุฎทองเดิม (Royal Crown)"},
	{"id": "wizard", "title": "หมวกจอมเวทติดดาว (Wizard Hat)", "model": "res://assets/models/custom/chicken_hat_wizard.glb"},
	{"id": "knight", "title": "หมวกเขาอัศวินจิ๋ว (Mini Knight Helm)", "model": "res://assets/models/custom/chicken_hat_knight.glb"},
	{"id": "ninja", "title": "ผ้าคาดหัวนินจา (Shinobi Band)", "model": "res://assets/models/custom/chicken_hat_ninja.glb"},
	{"id": "pirate", "title": "หมวกกัปตันโจรสลัด (Captain Tricorne)", "model": "res://assets/models/custom/chicken_hat_pirate.glb"},
	{"id": "chef", "title": "หมวกเชฟรอยัล (Royal Chef)", "model": "res://assets/models/custom/chicken_hat_chef.glb"},
	{"id": "flower_crown", "title": "มงกุฎดอกซากุระ (Sakura Flower Crown)", "model": "res://assets/models/custom/chicken_hat_flower_crown.glb"},
	{"id": "angel_halo", "title": "วงแหวนนางฟ้าน้อย (Cherub Angel Halo)", "model": "res://assets/models/custom/chicken_hat_angel_halo.glb"},
	{"id": "viking", "title": "หมวกไวกิ้งเขาคู่จิ๋ว (Mini Viking Helm)", "model": "res://assets/models/custom/chicken_hat_viking_helm.glb"},
	{"id": "bunny_ears", "title": "หูกระต่ายน้อยพาสเทล (Pastel Bunny Ears)", "model": "res://assets/models/custom/chicken_hat_bunny_ears.glb"},
	{"id": "samurai_kabuto", "title": "หมวกซามูไรโชกุนจิ๋ว (Shogun Samurai Kabuto)", "model": "res://assets/models/custom/chicken_hat_samurai_kabuto.glb"},
	{"id": "admiral_hat", "title": "หมวกจอมพลเรือราชวงศ์ (Royal Admiral Hat)", "model": "res://assets/models/custom/chicken_hat_captain_admiral.glb"},
	{"id": "frost_wizard", "title": "หมวกจอมเวทเหมันต์ (Frost Crystal Wizard)", "model": "res://assets/models/custom/chicken_hat_frost_wizard.glb"},
	{"id": "dragon_hood", "title": "ฮู้ดมังกรน้อยตุ๊กตา (Baby Dragon Plush Hood)", "model": "res://assets/models/custom/chicken_hat_dragon_hood.glb"},
	{"id": "star_beret", "title": "หมวกเบเรต์ดวงดาว (Starlight Royal Beret)", "model": "res://assets/models/custom/chicken_hat_star_beret.glb"},
	{"id": "kitsune_ears", "title": "หูจิ้งจอกคิตสึเนะ (Kitsune Spirit Ears)", "model": "res://assets/models/custom/chicken_hat_kitsune_ears.glb"},
	{"id": "dragon_helm", "title": "หมวกอัศวินมังกรทอง (Dragon Knight Helm)", "model": "res://assets/models/custom/chicken_hat_dragon_helm.glb"},
	{"id": "frog_hood", "title": "ฮู้ดกบน้อยเจ้าชาย (Frog Prince Hood)", "model": "res://assets/models/custom/chicken_hat_frog_hood.glb"},
	{"id": "rose_beret", "title": "หมวกเบเรต์กุหลาบแดง (Royal Rose Beret)", "model": "res://assets/models/custom/chicken_hat_rose_beret.glb"},
	{"id": "mushroom_cap", "title": "หมวกเห็ดแดงป่ามหัศจรรย์ (Forest Toadstool Cap)", "model": "res://assets/models/custom/chicken_hat_mushroom_cap.glb"},
	{"id": "straw_sunhat", "title": "หมวกฟางทุ่งหญ้าน้องไก่ (Mini Meadow Sunhat)", "model": "res://assets/models/custom/chicken_hat_straw_sunhat.glb"},
	{"id": "aviator_cap", "title": "หมวกนักบินหนังน้องไก่ (Mini Aviator Cap)", "model": "res://assets/models/custom/chicken_hat_aviator_cap.glb"},
	{"id": "soot_crown", "title": "แก๊งเขม่าน้อย & ลูกกวาดดาว (Soot-Sprite Nest)", "model": "res://assets/models/custom/chicken_hat_soot_crown.glb"},
	{"id": "cloud_beret", "title": "หมวกเบเรต์ก้อนเมฆจิ๋ว (Mini Cloud Beret)", "model": "res://assets/models/custom/chicken_hat_cloud_beret.glb"},
	{"id": "totoro_leaf", "title": "ใบบัวร่มฝนภูตป่าจิ๋ว (Totoro Lotus Leaf)", "model": "res://assets/models/custom/chicken_hat_totoro_leaf.glb"},
	{"id": "bathhouse_towel", "title": "ผ้าขนหนูออนเซ็น & ส้มยูซุ (Onsen Towel & Yuzu)", "model": "res://assets/models/custom/chicken_hat_bathhouse_towel.glb"},
	{"id": "spirit_lantern", "title": "ซุ้มโคมโรงอาบน้ำวิญญาณจิ๋ว (Spirit Lantern Arch)", "model": "res://assets/models/custom/chicken_hat_spirit_lantern.glb"},
	{"id": "calcifer_flame", "title": "ภูตไฟน้อยคัลซิเฟอร์ (Mini Calcifer Flame)", "model": "res://assets/models/custom/chicken_hat_calcifer_flame.glb"},
	{"id": "ponyo_bubble", "title": "ฟองน้ำปลาทองโปเนียว (Ponyo Seafoam Bubble)", "model": "res://assets/models/custom/chicken_hat_ponyo_bubble.glb"},
	{"id": "acorn_beret", "title": "หมวกไหมพรมลูกโอ๊คจิบลิ (Forest Acorn Knit Cap)", "model": "res://assets/models/custom/chicken_hat_acorn_beret.glb"},
	{"id": "porco_goggles", "title": "แว่นนักบินหมูแดงพอร์โก (Porco Red-Scarf Goggles)", "model": "res://assets/models/custom/chicken_hat_porco_goggles.glb"},
	{"id": "kodama_sprout", "title": "ภูตไม้โคดามะ & ยอดอ่อน (Kodama Forest Buddy)", "model": "res://assets/models/custom/chicken_hat_kodama_sprout.glb"},
	{"id": "noface_mask", "title": "หน้ากากผีไร้หน้า & ป้ายทอง (Mini No-Face Mask)", "model": "res://assets/models/custom/chicken_hat_noface_mask.glb"},
	{"id": "origami_bird", "title": "ฝูงนกกระดาษวิญญาณฮาคุ (Haku Origami Birds)", "model": "res://assets/models/custom/chicken_hat_origami_bird.glb"},
	{"id": "jiji_basket", "title": "ตะกร้าแมวดำจิจิ & โบว์แดง (Jiji Ribbon Basket)", "model": "res://assets/models/custom/chicken_hat_jiji_basket.glb"},
	{"id": "teto_squirrel", "title": "กระรอกจิ้งจอกน้อยเทโตะ (Teto Fox-Squirrel Buddy)", "model": "res://assets/models/custom/chicken_hat_teto_squirrel.glb"},
	{"id": "seaplane_goggles", "title": "หมวกนักบินทะเลใบพัดจิ๋ว (Seaplane Prop Cap)", "model": "res://assets/models/custom/chicken_hat_seaplane_goggles.glb"},
	{"id": "spirit_conductor", "title": "หมวกนายสถานีรถไฟวิญญาณ (Spirit Express Conductor)", "model": "res://assets/models/custom/chicken_hat_spirit_conductor.glb"},
	{"id": "hermit_crab", "title": "น้องปูเสฉวนเปลือกหอยสีมุก (Tidal Hermit Crab)", "model": "res://assets/models/custom/chicken_hat_hermit_crab.glb"},
	{"id": "rubber_ducky", "title": "น้องเป็ดยางห่วงชูชีพจิ๋ว (Harbor Rubber Ducky)", "model": "res://assets/models/custom/chicken_hat_rubber_ducky.glb"},
	{"id": "ladybug_cap", "title": "น้องเต่าทองใบโคลเวอร์ (Garden Ladybug Leaf)", "model": "res://assets/models/custom/chicken_hat_ladybug_cap.glb"},
	{"id": "teacup_saucer", "title": "ถ้วยชาคาโมมายล์ขอบทอง (Porcelain Teacup Hat)", "model": "res://assets/models/custom/chicken_hat_teacup_saucer.glb"},
	{"id": "moon_bunny", "title": "กระต่ายน้อยตำข้าวพระจันทร์ (Moon Rabbit Ears)", "model": "res://assets/models/custom/chicken_hat_moon_bunny.glb"},
	{"id": "lotus_lantern", "title": "โคมดอกบัวชมพูแสงเทียน (Ghibli Lotus Lantern)", "model": "res://assets/models/custom/chicken_hat_lotus_lantern.glb"},
	{"id": "origami_crane", "title": "นกกระดาษพับโอริกามิจิโร่ (Origami Paper Crane)", "model": "res://assets/models/custom/chicken_hat_origami_crane.glb"},
	{"id": "blue_rowboat", "title": "เรือพายไม้สีฟ้ามาร์นี (Marnie Sky Rowboat)", "model": "res://assets/models/custom/chicken_hat_blue_rowboat.glb"},
	{"id": "snowman_tophat", "title": "ตุ๊กตาหิมะจอมป่วนหมวกทรงสูง (Snowman Tophat Chick)", "model": "res://assets/models/custom/chicken_hat_snowman_tophat.glb"},
	{"id": "alpine_knit_beanie", "title": "หมวกไหมพรมอัลไพน์ & แว่นสกี (Alpine Knit Beanie)", "model": "res://assets/models/custom/chicken_hat_alpine_knit_beanie.glb"},
	{"id": "desert_fez", "title": "หมวกเฟซสุลต่าน & ตะเกียงจิ๋ว (Sultan Desert Fez)", "model": "res://assets/models/custom/chicken_hat_desert_fez.glb"},
	{"id": "cactus_blossom", "title": "กระบองเพชรยิ้มดอกซากุระ [50th] (Smiling Cactus Blossom)", "model": "res://assets/models/custom/chicken_hat_cactus_blossom.glb"}
]

const CHICKEN_OUTFITS := [
	{"id": "none", "title": "ไม่ใส่ชุด (Classic Bare Feathers)", "model": "", "hides_hat": false, "hides_comb": false},
	{"id": "xmas_tree", "title": "ชุดต้นคริสต์มาสดาวทอง (Festive Pine Tree Suit)", "model": "res://assets/models/custom/chicken_outfit_xmas_tree.glb", "hides_hat": true, "hides_comb": true},
	{"id": "santa_claus", "title": "ชุดซานต้าครอสพุงกลม (Plush Santa Chick)", "model": "res://assets/models/custom/chicken_outfit_santa_claus.glb", "hides_hat": true, "hides_comb": true},
	{"id": "winter_scarf", "title": "ชุดผ้าพันคอฤดูหนาว & ถุงของขวัญ (Cozy Winter Scarf)", "model": "res://assets/models/custom/chicken_outfit_winter_scarf.glb", "hides_hat": false, "hides_comb": false},
	{"id": "carol_cape", "title": "ชุดผ้าคลุมแดงขอบขนขาว & เทียนอุ่น (Holiday Carol Cape)", "model": "res://assets/models/custom/chicken_outfit_carol_cape.glb", "hides_hat": true, "hides_comb": true},
	{"id": "snowman_buddy", "title": "ชุดสโนว์แมนผ้าพันคอลายทาง (Snowman Buddy Suit)", "model": "res://assets/models/custom/chicken_outfit_snowman_buddy.glb", "hides_hat": true, "hides_comb": true},
	{"id": "stollen_loaf", "title": "ชุดขนมปังสโตลเลนห่มครีม (Cozy Stollen Loaf)", "model": "res://assets/models/custom/chicken_outfit_stollen_loaf.glb", "hides_hat": true, "hides_comb": true},
	{"id": "star_angel", "title": "ชุดวันซีส์นางฟ้าหิมะดาวน้อย (Star Angel Onesie)", "model": "res://assets/models/custom/chicken_outfit_star_angel.glb", "hides_hat": true, "hides_comb": true},
	{"id": "ugly_sweater", "title": "ชุดสเวตเตอร์คริสต์มาสแว่นกลม (Holiday Sweater & Glasses)", "model": "res://assets/models/custom/chicken_outfit_ugly_sweater.glb", "hides_hat": true, "hides_comb": true},
	{"id": "reindeer_bell", "title": "ชุดกวางเรนเดียร์กระดิ่งทอง (Jingle Reindeer Suit)", "model": "res://assets/models/custom/chicken_outfit_reindeer_bell.glb", "hides_hat": true, "hides_comb": true},
	{"id": "sky_pilot", "title": "ชุดนักบินเรือเหาะแว่นทองเหลือง (Sky Captain Bomber Suit)", "model": "res://assets/models/custom/chicken_outfit_sky_pilot.glb", "hides_hat": true, "hides_comb": true},
	{"id": "calcifer_hoodie", "title": "ชุดฮู้ดดี้เปลวไฟคัลซิเฟอร์ (Calcifer Flame Hoodie)", "model": "res://assets/models/custom/chicken_outfit_calcifer_hoodie.glb", "hides_hat": true, "hides_comb": true},
	{"id": "frog_raincoat", "title": "ชุดกันฝนกบเหลืองใบบัว (Sunny Frog Raincoat)", "model": "res://assets/models/custom/chicken_outfit_frog_raincoat.glb", "hides_hat": true, "hides_comb": true},
	{"id": "bee_hoodie", "title": "ชุดฮู้ดดี้ผึ้งน้อยน้ำผึ้งทอง (Honeybee Plush Hoodie)", "model": "res://assets/models/custom/chicken_outfit_bee_hoodie.glb", "hides_hat": true, "hides_comb": true},
	{"id": "koi_kigurumi", "title": "ชุดปลาคาร์ปวิญญาณแสนซน (Spirit Koi Kigurumi)", "model": "res://assets/models/custom/chicken_outfit_koi_kigurumi.glb", "hides_hat": true, "hides_comb": true},
	{"id": "penguin_parka", "title": "ชุดพาร์ก้าน้องเพนกวินขั้วโลก (Emperor Penguin Parka)", "model": "res://assets/models/custom/chicken_outfit_penguin_parka.glb", "hides_hat": true, "hides_comb": true},
	{"id": "camel_plush", "title": "ชุดน้องอูฐตุ๊กตาโอเอซิส (Plush Baby Camel Hoodie)", "model": "res://assets/models/custom/chicken_outfit_camel_plush.glb", "hides_hat": true, "hides_comb": true},
	{"id": "owl_clockwork", "title": "ชุดฮู้ดดี้น้องนกฮูกหอนาฬิกา (Cozy Autumn Owl Hoodie)", "model": "res://assets/models/custom/chicken_outfit_owl_clockwork.glb", "hides_hat": true, "hides_comb": true},
	{"id": "taiyaki_festival", "title": "ชุดฮัปปิเทศกาล & ฮู้ดไทยากิทอง (Golden Taiyaki Festival Coat)", "model": "res://assets/models/custom/chicken_outfit_taiyaki_festival.glb", "hides_hat": true, "hides_comb": true},
	{"id": "cloud_sheep", "title": "ชุดแกะน้อยก้อนเมฆปุยฝ้าย (Fluffy Sky-Cloud Lamb Hoodie)", "model": "res://assets/models/custom/chicken_outfit_cloud_sheep.glb", "hides_hat": true, "hides_comb": true}
]

const RUNES := {
	"shield_ward": {
		"id": "shield_ward",
		"name": "Shield Ward",
		"thai": "โล่บาเรียเวท",
		"desc": "+450 เกราะ & ลดดาเมจ 30% นาน 4.5 วิ",
		"cooldown": 24.0,
		"color": Color(0.24, 0.90, 1.0),
		"icon": "rune_shield_ward"
	},
	"frost_nova": {
		"id": "frost_nova",
		"name": "Frost Nova",
		"thai": "คลื่นน้ำแข็งแช่แข็ง",
		"desc": "ระเบิดน้ำแข็ง 8.5m (240 DMG + สโลว์ 45% 4 วิ)",
		"cooldown": 22.0,
		"color": Color(0.42, 0.78, 1.0),
		"icon": "rune_frost_nova"
	},
	"phoenix_feather": {
		"id": "phoenix_feather",
		"name": "Phoenix Feather",
		"thai": "ขนนกฟีนิกซ์",
		"desc": "ฟื้นไก่ไว -40% & กดใช้ฟื้น +320 HP + วิ่งไว 4 วิ",
		"cooldown": 28.0,
		"color": Color(1.0, 0.56, 0.18),
		"icon": "rune_phoenix_feather"
	},
	"spirit_lantern_ward": {
		"id": "spirit_lantern_ward",
		"name": "Spirit Lantern Ward",
		"thai": "โคมวิญญาณฟื้นฟู",
		"desc": "วางโคมวิญญาณฟื้น +90 HP/วิ นาน 5 วิ (6.5m รวมคู่หู)",
		"cooldown": 26.0,
		"color": Color(0.46, 0.96, 0.72),
		"icon": "rune_phoenix_feather"
	},
	"gale_wind_surge": {
		"id": "gale_wind_surge",
		"name": "Totoro Gale Surge",
		"thai": "ลมส่งปีกร่อนโทโทโร่",
		"desc": "พุ่งขึ้นฟ้า +14.5m กางปีกร่อนทันที & วิ่งไว +20% 4 วิ",
		"cooldown": 20.0,
		"color": Color(0.54, 0.90, 1.0),
		"icon": "rune_shield_ward"
	}
}

const EMOTE_CHOICES := [
	{"id": "cheer", "title": "👑 ฉลองชัย", "banner": "👑 ROYAL EMOTE!"},
	{"id": "cluck", "title": "🐔 กุ๊กไก่เยาะเย้ย", "banner": "🐔 CLUCK ROYALE!"},
	{"id": "taunt", "title": "⚔️ ท้าดวล", "banner": "⚔️ COME AT ME!"},
	{"id": "thanks", "title": "🙏 ขอบคุณคู่หู", "banner": "🙏 THANK YOU, PARTNER!"},
	{"id": "love", "title": "💖 ส่งหัวใจ", "banner": "💖 ROYAL LOVE!"},
	{"id": "flex", "title": "🔥 พลังตำนาน", "banner": "🔥 UNSTOPPABLE!"}
]

const HERO_HAIRSTYLES := [
	{"id": "outfit_default", "title": "✨ ทรงผมเดิมประจำชุด (Outfit Default)", "model": "", "style_tag": "default"},
	{"id": "twin_braids", "title": "🎀 เปียคู่โบว์นภา (Classic Twin Braids)", "model": "res://assets/models/custom/hero_hair_twin_braids.glb", "style_tag": "cute"},
	{"id": "kiki_bob", "title": "✂️ บ๊อบสั้นแม่มดน้อย (Kiki Cozy Bob)", "model": "res://assets/models/custom/hero_hair_kiki_bob.glb", "style_tag": "cute"},
	{"id": "hime_long", "title": "🌕 ผมยาวฮิเมะคัทจันทรา (Kaguya Hime Cut)", "model": "res://assets/models/custom/hero_hair_hime_long.glb", "style_tag": "cute"},
	{"id": "high_ponytail", "title": "💫 หางม้าสูงปราดเปรียว (Chihiro High Ponytail)", "model": "res://assets/models/custom/hero_hair_high_ponytail.glb", "style_tag": "cute"},
	{"id": "fluffy_twintails", "title": "⭐ ทวินเทลฟูริบบิ้นดาว (Starlight Twintails)", "model": "res://assets/models/custom/hero_hair_fluffy_twintails.glb", "style_tag": "cute"},
	{"id": "space_buns", "title": "🍡 ซาลาเปาคู่สุดคิวท์ (Double Space Buns)", "model": "res://assets/models/custom/hero_hair_space_buns.glb", "style_tag": "cute"},
	{"id": "side_braid", "title": "🌿 เปียเดี่ยวพาดไหล่โซฟี (Sophie Side Braid)", "model": "res://assets/models/custom/hero_hair_side_braid.glb", "style_tag": "cute"},
	{"id": "princess_waves", "title": "👑 ลอนเจ้าหญิงฟูหวาน (Marnie Princess Waves)", "model": "res://assets/models/custom/hero_hair_princess_waves.glb", "style_tag": "cute"},
	{"id": "howl_breeze", "title": "🌬️ ผมประบ่าสายลมฮาวล์ (Howl Layered Breeze)", "model": "res://assets/models/custom/hero_hair_howl_breeze.glb", "style_tag": "cool"},
	{"id": "haku_bob", "title": "🐉 บ๊อบเรียวสายน้ำฮาคุ (Haku River Bob)", "model": "res://assets/models/custom/hero_hair_haku_bob.glb", "style_tag": "cool"},
	{"id": "pazu_short", "title": "⚓ ผมสั้นช่างเรือเหาะ (Pazu Windswept Short)", "model": "res://assets/models/custom/hero_hair_pazu_short.glb", "style_tag": "cool"},
	{"id": "warrior_topknot", "title": "🏹 มวยผมนักรบหางม้าหลัง (Ashitaka Topknot)", "model": "res://assets/models/custom/hero_hair_warrior_topknot.glb", "style_tag": "cool"},
	{"id": "calcifer_spiky", "title": "🔥 ผมตั้งเปลวไฟจอมซน (Calcifer Spiky Crest)", "model": "res://assets/models/custom/hero_hair_calcifer_spiky.glb", "style_tag": "cool"},
	{"id": "scholar_curls", "title": "📖 ผมแสกข้างหยักศกสุภาพบุรุษ (Sho Scholar Curls)", "model": "res://assets/models/custom/hero_hair_scholar_curls.glb", "style_tag": "cool"},
	{"id": "aurora_braid_crown", "title": "มงกุฎเปียออโรร่าเกลียวคลื่น (Aurora Braid Crown)", "model": "res://assets/models/custom/hero_hair_aurora_braid_crown.glb", "style_tag": "cute"},
	{"id": "desert_ponytail_jewel", "title": "หางม้าสูงประดับอัญมณีโอเอซิส (Oasis Jewel Ponytail)", "model": "res://assets/models/custom/hero_hair_desert_ponytail_jewel.glb", "style_tag": "cute"},
	{"id": "clockwork_twintails", "title": "ทวินเทลริบบิ้นเฟืองทองฤดูใบไม้ร่วง (Clockwork Autumn Twintails)", "model": "res://assets/models/custom/hero_hair_clockwork_twintails.glb", "style_tag": "cute"},
	{"id": "festival_odango_buns", "title": "มวยผมคู่โอดังโงะปิ่นซากุระ (Festival Odango Buns)", "model": "res://assets/models/custom/hero_hair_festival_odango_buns.glb", "style_tag": "cute"},
	{"id": "celestial_halfup_ribbon", "title": "ผมลอนยาวผูกโบว์ดาวครึ่งศีรษะ [20th] (Celestial Half-Up Ribbon)", "model": "res://assets/models/custom/hero_hair_celestial_halfup_ribbon.glb", "style_tag": "cute"}
]

const HERO_HAIR_COLORS := [
	{"id": "outfit_default", "title": "✨ สีเดิมตามชุด/สกิน (Default)", "color": Color(0.55, 0.36, 0.22), "is_default": true},
	{"id": "chestnut_brown", "title": "น้ำตาลเกาลัด (Chestnut)", "color": Color(0.42, 0.24, 0.14)},
	{"id": "honey_blonde", "title": "บลอนด์น้ำผึ้ง (Honey Blonde)", "color": Color(0.95, 0.78, 0.36)},
	{"id": "midnight_ink", "title": "ดำขลับรัตติกาล (Midnight Ink)", "color": Color(0.11, 0.12, 0.16)},
	{"id": "auburn_copper", "title": "ส้มทองแดง (Auburn Copper)", "color": Color(0.76, 0.32, 0.18)},
	{"id": "sakura_rose", "title": "ชมพูซากุระ (Sakura Rose)", "color": Color(0.96, 0.58, 0.72)},
	{"id": "silver_moon", "title": "เงินแสงจันทร์ (Silver Moon)", "color": Color(0.84, 0.88, 0.96)},
	{"id": "sky_cerulean", "title": "ฟ้านภาลาพิวต้า (Sky Cerulean)", "color": Color(0.30, 0.68, 0.96)},
	{"id": "calcifer_ember", "title": "แดงเพลิงคัลซิเฟอร์ (Calcifer Ember)", "color": Color(0.92, 0.28, 0.20)},
	{"id": "lavender_mist", "title": "ม่วงลาเวนเดอร์ (Lavender Mist)", "color": Color(0.68, 0.54, 0.94)},
	{"id": "mint_forest", "title": "เขียวมินต์พงไพร (Forest Mint)", "color": Color(0.34, 0.80, 0.64)},
	{"id": "cocoa_espresso", "title": "โกโก้เข้ม (Dark Cocoa)", "color": Color(0.24, 0.15, 0.11)},
	{"id": "snow_pearl", "title": "ขาวไข่มุกหิมะ (Snow Pearl)", "color": Color(0.96, 0.95, 0.92)}
]

const HERO_SKIN_TONES := [
	{"id": "outfit_default", "title": "✨ สีผิวเดิม (Classic Peach)", "title_en": "✨ Classic Peach (Default)", "color": Color(0.99, 0.85, 0.75), "blush": Color(0.98, 0.56, 0.59), "is_default": true},
	{"id": "porcelain_ivory", "title": "ขาวนวลพอร์ซเลน (Porcelain Ivory)", "title_en": "Porcelain Ivory", "color": Color(1.00, 0.92, 0.86), "blush": Color(0.98, 0.64, 0.68)},
	{"id": "soft_rose", "title": "ขาวอมชมพูซากุระ (Soft Rose)", "title_en": "Soft Rose", "color": Color(0.99, 0.85, 0.80), "blush": Color(0.97, 0.56, 0.62)},
	{"id": "warm_cream", "title": "ครีมอบอุ่น (Warm Cream)", "title_en": "Warm Cream", "color": Color(0.97, 0.83, 0.68), "blush": Color(0.96, 0.56, 0.54)},
	{"id": "honey_gold", "title": "ผิวน้ำผึ้งทอง (Honey Gold)", "title_en": "Honey Gold", "color": Color(0.90, 0.72, 0.54), "blush": Color(0.90, 0.48, 0.44)},
	{"id": "sun_tan", "title": "ผิวแทนอาบแดด (Sun-Kissed Tan)", "title_en": "Sun-Kissed Tan", "color": Color(0.81, 0.60, 0.42), "blush": Color(0.84, 0.42, 0.38)},
	{"id": "warm_caramel", "title": "คาราเมลอบอุ่น (Warm Caramel)", "title_en": "Warm Caramel", "color": Color(0.71, 0.49, 0.33), "blush": Color(0.76, 0.36, 0.33)},
	{"id": "cinnamon_bronze", "title": "บรอนซ์อบเชย (Cinnamon Bronze)", "title_en": "Cinnamon Bronze", "color": Color(0.58, 0.38, 0.25), "blush": Color(0.68, 0.30, 0.28)},
	{"id": "rich_cocoa", "title": "โกโก้เข้มเนียน (Rich Cocoa)", "title_en": "Rich Cocoa", "color": Color(0.45, 0.28, 0.19), "blush": Color(0.58, 0.25, 0.24)},
	{"id": "deep_espresso", "title": "เอสเปรสโซ่เข้มสง่า (Deep Espresso)", "title_en": "Deep Espresso", "color": Color(0.32, 0.20, 0.14), "blush": Color(0.48, 0.20, 0.20)},
	{"id": "moonlit_elf", "title": "พรายแสงจันทร์ (Moonlit Elf)", "title_en": "Moonlit Elf", "color": Color(0.88, 0.90, 0.96), "blush": Color(0.78, 0.62, 0.86)}
]

const HERO_HEADGEAR := [
	{"id": "none", "title": "มงกุฎเดิมประจำชุด (Default)"},
	{"id": "elven_crown", "title": "มงกุฎเอลฟ์จันทรา (Moonlight Elven)", "model": "res://assets/models/custom/acc_head_elven_crown.glb"},
	{"id": "dragon_crown", "title": "มงกุฎราชันย์มังกร (Dragon Sovereign)", "model": "res://assets/models/custom/acc_head_dragon_tiara.glb"},
	{"id": "witch_hat", "title": "หมวกแม่มดดวงดาว (Starlight Witch)", "model": "res://assets/models/custom/acc_head_witch_hat.glb"},
	{"id": "celestial_helm", "title": "หมวกเกราะเซเลสเชียล (Celestial Valkyrie)", "model": "res://assets/models/custom/acc_head_celestial_helm.glb"},
	{"id": "ranger_hood", "title": "ฮู้ดพรานป่าเอลฟ์ (Emerald Ranger Hood)", "model": "res://assets/models/custom/acc_head_ranger_hood.glb"},
	{"id": "frost_diadem", "title": "มงกุฎผลึกน้ำแข็ง (Frost Monarch Diadem)", "model": "res://assets/models/custom/acc_head_frost_diadem.glb"},
	{"id": "phoenix_crown", "title": "มงกุฎเพลิงฟีนิกซ์ (Phoenix Flame Crown)", "model": "res://assets/models/custom/acc_head_phoenix_crown.glb"},
	{"id": "valkyrie_circlet", "title": "เทียร่าปีกวาลคีรีทองคำ (Sun-Valkyrie Circlet)", "model": "res://assets/models/custom/acc_head_valkyrie_tiara_gold.glb"},
	{"id": "royal_cat_ears", "title": "หูแมวดารารอยัล (Royal Starlight Cat-Ears)", "model": "res://assets/models/custom/acc_head_royal_cat_ears.glb"},
	{"id": "sakura_tiara", "title": "มงกุฎดอกซากุระเรืองแสง (Sakura Blossom Tiara)", "model": "res://assets/models/custom/acc_head_sakura_tiara.glb"},
	{"id": "royal_crystal_diadem", "title": "เทียร่าผลึกสมุทรคริสตัล (Royal Crystal Diadem)", "model": "res://assets/models/custom/acc_head_crystal_diadem.glb"},
	{"id": "meadow_straw_hat", "title": "หมวกฟางทุ่งหญ้า Ghibli (Meadow Straw Hat)", "model": "res://assets/models/custom/acc_head_meadow_straw_hat.glb"},
	{"id": "kiki_red_bow", "title": "โบว์แดงใหญ่กิกิ (Kiki Crimson Ribbon Bow)", "model": "res://assets/models/custom/acc_head_kiki_red_bow.glb"},
	{"id": "aviator_goggles", "title": "แว่นตานักบินทองเหลือง (Sky Aviator Goggles)", "model": "res://assets/models/custom/acc_head_aviator_goggles.glb"},
	{"id": "cloud_halo_beret", "title": "หมวกเบเรต์เมฆาสีครีม (Miyazaki Cloud Beret)", "model": "res://assets/models/custom/acc_head_cloud_halo_beret.glb"},
	{"id": "totoro_leaf_hood", "title": "ฮู้ดใบไม้ภูตป่าโทโทโร่ (Totoro Spirit Leaf)", "model": "res://assets/models/custom/acc_head_totoro_leaf_hood.glb"},
	{"id": "bathhouse_mask", "title": "หน้ากากจิ้งจอกเทศกาลโรงอาบน้ำ (Spirit Festival Mask)", "model": "res://assets/models/custom/acc_head_bathhouse_mask.glb"},
	{"id": "sky_captain_cap", "title": "หมวกกัปตันเรือเหาะลาพิวต้า (Sky Captain Cap)", "model": "res://assets/models/custom/acc_head_sky_captain_cap.glb"},
	{"id": "sunflower_bonnet", "title": "หมวกฟางดอกทานตะวันโซฟี (Sophie Sunflower Hat)", "model": "res://assets/models/custom/acc_head_sunflower_bonnet.glb"},
	{"id": "haku_dragon_circlet", "title": "รัดเกล้ามังกรหยกฮาคุ (Haku River Dragon Circlet)", "model": "res://assets/models/custom/acc_head_haku_dragon_circlet.glb"},
	{"id": "mononoke_clay_mask", "title": "หน้ากากดินเผาเจ้าหญิงโมโนโนเกะ (Mononoke Clay Mask)", "model": "res://assets/models/custom/acc_head_mononoke_clay_mask.glb"},
	{"id": "adriatic_flight_cap", "title": "หมวกหนังนักบินเอเดรียติก & แว่นอำพัน (Adriatic Flight Cap)", "model": "res://assets/models/custom/acc_head_adriatic_flight_cap.glb"},
	{"id": "harbor_sailor_cap", "title": "หมวกกะลาสีท่าเรือขาวสมอทอง (Harbor Sailor Cap)", "model": "res://assets/models/custom/acc_head_harbor_sailor_cap.glb"},
	{"id": "arrietty_clip_bow", "title": "คลิปไม้หนีบผมยักษ์ & โคลเวอร์ (Arrietty Hair Clip)", "model": "res://assets/models/custom/acc_head_arrietty_clip_bow.glb"},
	{"id": "baron_tophat", "title": "หมวกทรงสูงสุภาพบุรุษแมวบารอน (Baron Gentleman Top Hat)", "model": "res://assets/models/custom/acc_head_baron_tophat.glb"},
	{"id": "marnie_ribbon_hat", "title": "หมวกสานริบบิ้นฟ้าดอกเดซีมาร์นี (Marnie Summer Ribbon Hat)", "model": "res://assets/models/custom/acc_head_marnie_ribbon_hat.glb"},
	{"id": "frost_ushanka_crown", "title": "หมวกขนแกะอุชานก้าคริสตัลหิมะ (Frost Ushanka Crown)", "model": "res://assets/models/custom/acc_head_frost_ushanka_crown.glb"},
	{"id": "desert_veil_turban", "title": "ผ้าโพกไหมโอเอซิส & ขนนกสีขาว (Royal Oasis Silk Turban)", "model": "res://assets/models/custom/acc_head_desert_veil_turban.glb"},
	{"id": "calcifer_ember_crown", "title": "มงกุฎเปลวไฟคัลซิเฟอร์ (Calcifer Hearth Crown)", "model": "res://assets/models/custom/acc_head_calcifer_ember_crown.glb"},
	{"id": "tavern_chef_beret", "title": "หมวกเบเรต์เชฟขนมปังรวงทอง (Tavern Baker Beret)", "model": "res://assets/models/custom/acc_head_tavern_chef_beret.glb"},
	{"id": "ponyo_bubble_crown", "title": "เทียร่าฟองสมุทรและปลาดาวทอง (Ponyo Sea-Bubble Crown)", "model": "res://assets/models/custom/acc_head_ponyo_bubble_crown.glb"},
	{"id": "clockwork_tophat", "title": "หมวกทรงสูงเฟืองทองบารอน (Baron Clockwork Tophat)", "model": "res://assets/models/custom/acc_head_clockwork_tophat.glb"},
	{"id": "starlight_witch_hat", "title": "หมวกแม่มดดวงดาวปลายงอ (Starlight Crooked Witch Hat)", "model": "res://assets/models/custom/acc_head_starlight_witch_hat.glb"}
]

const MATCH_PERKS := {
	"vampiric_edge": {
		"id": "vampiric_edge",
		"name": "Vampiric Edge",
		"thai": "ดูดเลือดนักรบ",
		"desc": "ฟื้นพลังชีวิต +12% ของทุกดาเมจที่โจมตีโดน",
		"color": Color(0.98, 0.28, 0.42),
		"icon": "🩸"
	},
	"swift_wind": {
		"id": "swift_wind",
		"name": "Windrunner",
		"thai": "สายลมว่องไว",
		"desc": "ความเร็ววิ่งและขี่ม้าเพิ่มขึ้นถาวร +15%",
		"color": Color(0.24, 0.98, 0.72),
		"icon": "🍃"
	},
	"arcane_haste": {
		"id": "arcane_haste",
		"name": "Arcane Haste",
		"thai": "ร่ายเวทสายฟ้า",
		"desc": "ลดคูลดาวน์ทุกสกิลและรูนถาวร -20%",
		"color": Color(0.42, 0.78, 1.0),
		"icon": "⚡"
	},
	"titan_plating": {
		"id": "titan_plating",
		"name": "Titan Plating",
		"thai": "เกราะไททัน",
		"desc": "เกราะสูงสุด +350 และฟื้นเกราะทันที +350",
		"color": Color(0.30, 0.86, 1.0),
		"icon": "🛡️"
	},
	"crit_mastery": {
		"id": "crit_mastery",
		"name": "Precision Mastery",
		"thai": "คมดาบคริติคอล",
		"desc": "พลังโจมตีอาวุธและสกิลเพิ่มขึ้นถาวร +14%",
		"color": Color(1.0, 0.74, 0.22),
		"icon": "⚔️"
	},
	"tempo_stride": {
		"id": "tempo_stride",
		"name": "Tempo Stride",
		"thai": "ก้าวพริ้วเร่งจังหวะ",
		"desc": "ความไวโจมตี +10% และลดคูลดาวน์สกิลเคลื่อนที่ -15% เมื่อโจมตีโดนศัตรู",
		"color": Color(0.38, 0.94, 0.78),
		"icon": "💨"
	},
	"phoenix_heart": {
		"id": "phoenix_heart",
		"name": "Phoenix Heart",
		"thai": "หัวใจฟีนิกซ์",
		"desc": "พลังชีวิตสูงสุด +300 ฟื้นทันที & ฟื้นร่างไก่ไวขึ้น 30%",
		"color": Color(1.0, 0.48, 0.18),
		"icon": "🔥"
	},
	"frost_rounds": {
		"id": "frost_rounds",
		"name": "Frostbite Rounds",
		"thai": "กระสุนเหมันต์",
		"desc": "โจมตีอาวุธโดนศัตรูทำให้ติดน้ำแข็งสโลว์ -30% นาน 1.8 วิ",
		"color": Color(0.36, 0.90, 1.0),
		"icon": "❄️"
	}
}

const MOUNT_SKINS := {
	"royal_chestnut": {
		"id": "royal_chestnut",
		"title": "Royal Warhorse (ม้าศึกราชวงศ์)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": false,
		"use_crupper": true,
		"coat_tint": Color(1.0, 1.0, 1.0),
		"mane_tint": Color(1.0, 1.0, 1.0),
		"glow_mane": false,
		"armor_override": {},
		"trail_color": Color(1.0, 0.84, 0.36)
	},
	"silver_unicorn": {
		"id": "silver_unicorn",
		"title": "Moonlight Unicorn (ยูนิคอร์นแสงจันทร์)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"coat_tint": Color(0.95, 0.98, 1.0),
		"mane_tint": Color(0.68, 0.90, 1.0),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.74, 0.86, 1.0),
			"trim_metal": Color(0.96, 0.98, 1.0),
			"cape": Color(0.22, 0.62, 0.98),
			"gem_glow": Color(0.32, 0.96, 1.0),
			"metallic": 0.78
		},
		"trail_color": Color(0.35, 0.95, 1.0)
	},
	"shadow_nightmare": {
		"id": "shadow_nightmare",
		"title": "Obsidian Nightmare (อาชาเงาเพลิง)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"coat_tint": Color(0.14, 0.11, 0.20),
		"mane_tint": Color(1.0, 0.38, 0.10),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.22, 0.12, 0.34),
			"trim_metal": Color(1.0, 0.50, 0.14),
			"cape": Color(0.76, 0.12, 0.18),
			"gem_glow": Color(1.0, 0.40, 0.08),
			"metallic": 0.84
		},
		"trail_color": Color(1.0, 0.42, 0.12)
	},
	"golden_pegasus": {
		"id": "golden_pegasus",
		"title": "Solar Pegasus (เพกาซัสทองสุริยัน)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.92, 0.72),
		"mane_tint": Color(1.0, 0.78, 0.22),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.96, 0.76, 0.24),
			"trim_metal": Color(1.0, 0.92, 0.48),
			"cape": Color(0.88, 0.28, 0.14),
			"gem_glow": Color(1.0, 0.88, 0.28),
			"metallic": 0.88
		},
		"trail_color": Color(1.0, 0.88, 0.28)
	},
	"frost_stallion": {
		"id": "frost_stallion",
		"title": "Glacier Stallion (อาชาคริสตัลน้ำแข็ง)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"coat_tint": Color(0.76, 0.92, 1.0),
		"mane_tint": Color(0.28, 0.88, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.32, 0.74, 0.98),
			"trim_metal": Color(0.90, 0.96, 1.0),
			"cape": Color(0.16, 0.48, 0.88),
			"gem_glow": Color(0.36, 0.96, 1.0),
			"metallic": 0.82
		},
		"trail_color": Color(0.42, 0.94, 1.0)
	},
	"sakura_steed": {
		"id": "sakura_steed",
		"title": "Sakura Blossom (อาชาซากุระรอยัล)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"coat_tint": Color(1.0, 0.90, 0.94),
		"mane_tint": Color(1.0, 0.56, 0.78),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.96, 0.50, 0.72),
			"trim_metal": Color(1.0, 0.84, 0.66),
			"cape": Color(0.88, 0.34, 0.60),
			"gem_glow": Color(1.0, 0.46, 0.82),
			"metallic": 0.72
		},
		"trail_color": Color(1.0, 0.62, 0.84)
	},
	"celestial_pegasus": {
		"id": "celestial_pegasus",
		"title": "Astral Pegasus (เพกาซัสแสงดารา)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.92, 0.96, 1.0),
		"mane_tint": Color(0.32, 0.92, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.34, 0.66, 0.98),
			"trim_metal": Color(1.0, 0.86, 0.36),
			"cape": Color(0.24, 0.78, 1.0),
			"gem_glow": Color(0.36, 0.96, 1.0),
			"metallic": 0.86
		},
		"trail_color": Color(0.38, 0.94, 1.0)
	},
	"emerald_sylph": {
		"id": "emerald_sylph",
		"title": "Emerald Sylph (เพกาซัสมรกตพงไพร)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.86, 1.0, 0.92),
		"mane_tint": Color(0.22, 0.94, 0.58),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.16, 0.68, 0.42),
			"trim_metal": Color(0.98, 0.82, 0.28),
			"cape": Color(0.18, 0.84, 0.52),
			"gem_glow": Color(0.30, 1.0, 0.62),
			"metallic": 0.80
		},
		"trail_color": Color(0.28, 0.98, 0.62)
	},
	"moonlight_pegasus": {
		"id": "moonlight_pegasus",
		"title": "Moonlight Pegasus (เพกาซัสจันทราเงิน)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.92, 0.95, 1.0),
		"mane_tint": Color(0.68, 0.78, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.26, 0.34, 0.72),
			"trim_metal": Color(0.96, 0.98, 1.0),
			"cape": Color(0.34, 0.52, 0.98),
			"gem_glow": Color(0.56, 0.88, 1.0),
			"metallic": 0.90
		},
		"trail_color": Color(0.58, 0.84, 1.0)
	},
	"crimson_kitsune_steed": {
		"id": "crimson_kitsune_steed",
		"title": "Shrine Flame Pegasus (เพกาซัสเพลิงชาด)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.96, 0.95),
		"mane_tint": Color(0.96, 0.22, 0.26),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.88, 0.16, 0.22),
			"trim_metal": Color(1.0, 0.82, 0.26),
			"cape": Color(0.96, 0.24, 0.28),
			"gem_glow": Color(1.0, 0.54, 0.18),
			"metallic": 0.84
		},
		"trail_color": Color(1.0, 0.36, 0.26)
	},
	"sylvan_pegasus": {
		"id": "sylvan_pegasus",
		"title": "Sylvan Leaf Pegasus (เพกาซัสใบไม้พฤกษา)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.90, 1.0, 0.92),
		"mane_tint": Color(0.32, 0.94, 0.62),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.20, 0.76, 0.52),
			"trim_metal": Color(1.0, 0.84, 0.32),
			"cape": Color(1.0, 0.60, 0.80),
			"gem_glow": Color(0.36, 1.0, 0.72),
			"metallic": 0.76
		},
		"trail_color": Color(0.34, 0.98, 0.68)
	},
	"ocean_tide_steed": {
		"id": "ocean_tide_steed",
		"title": "Ocean Tide Pegasus (เพกาซัสเกลียวคลื่นสมุทร)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.88, 0.96, 1.0),
		"mane_tint": Color(0.24, 0.82, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.14, 0.56, 0.90),
			"trim_metal": Color(0.94, 0.98, 1.0),
			"cape": Color(0.20, 0.78, 0.98),
			"gem_glow": Color(0.32, 0.96, 1.0),
			"metallic": 0.88
		},
		"trail_color": Color(0.28, 0.92, 1.0)
	},
	"golden_cloud_pegasus": {
		"id": "golden_cloud_pegasus",
		"title": "Golden Cloud Pegasus (เพกาซัสเมฆาทอง)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.94, 0.80),
		"mane_tint": Color(1.0, 0.82, 0.34),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.92, 0.72, 0.24),
			"trim_metal": Color(1.0, 0.94, 0.72),
			"cape": Color(0.36, 0.72, 0.94),
			"gem_glow": Color(1.0, 0.90, 0.44),
			"metallic": 0.78
		},
		"trail_color": Color(1.0, 0.88, 0.42)
	},
	"firefly_forest_steed": {
		"id": "firefly_forest_steed",
		"title": "Firefly Forest Unicorn (ยูนิคอร์นหิ่งห้อยป่า)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.84, 0.96, 0.86),
		"mane_tint": Color(0.76, 1.0, 0.38),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.22, 0.56, 0.34),
			"trim_metal": Color(0.92, 0.78, 0.30),
			"cape": Color(0.32, 0.72, 0.42),
			"gem_glow": Color(0.84, 1.0, 0.44),
			"metallic": 0.64
		},
		"trail_color": Color(0.82, 1.0, 0.42)
	},
	"spirit_river_dragon_steed": {
		"id": "spirit_river_dragon_steed",
		"title": "Spirit River Dragon Steed (อาชามังกรสายน้ำฮาคุ)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.94, 0.99, 0.98),
		"mane_tint": Color(0.24, 0.86, 0.78),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.18, 0.66, 0.60),
			"trim_metal": Color(0.96, 0.80, 0.30),
			"cape": Color(0.86, 0.24, 0.22),
			"gem_glow": Color(0.36, 0.98, 0.88),
			"metallic": 0.76
		},
		"trail_color": Color(0.32, 0.96, 0.86)
	},
	"laputa_sky_pegasus": {
		"id": "laputa_sky_pegasus",
		"title": "Laputa Volucite Pegasus (เพกาซัสศิลาฟ้าลาพิวต้า)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.92, 0.98, 1.0),
		"mane_tint": Color(0.24, 0.90, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.22, 0.72, 0.96),
			"trim_metal": Color(0.96, 0.78, 0.28),
			"cape": Color(0.16, 0.36, 0.72),
			"gem_glow": Color(0.28, 0.94, 1.0),
			"metallic": 0.84
		},
		"trail_color": Color(0.28, 0.92, 1.0)
	},
	"porco_crimson_pegasus": {
		"id": "porco_crimson_pegasus",
		"title": "Crimson Aviator Pegasus (เพกาซัสพอร์โกปีกแดง)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.95, 0.88),
		"mane_tint": Color(0.94, 0.24, 0.22),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.88, 0.20, 0.22),
			"trim_metal": Color(0.96, 0.78, 0.26),
			"cape": Color(0.98, 0.94, 0.84),
			"gem_glow": Color(1.0, 0.78, 0.26),
			"metallic": 0.78
		},
		"trail_color": Color(1.0, 0.42, 0.34)
	},
	"konpeito_star_pony": {
		"id": "konpeito_star_pony",
		"title": "Konpeito Starlight Pony (ม้าลูกกวาดดาวพาสเทล)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.99, 0.94, 0.98),
		"mane_tint": Color(0.76, 0.58, 0.98),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.78, 0.56, 0.96),
			"trim_metal": Color(1.0, 0.86, 0.44),
			"cape": Color(0.98, 0.62, 0.82),
			"gem_glow": Color(1.0, 0.78, 0.94),
			"metallic": 0.56
		},
		"trail_color": Color(0.88, 0.66, 1.0)
	},
	"chihiro_bathhouse_pegasus": {
		"id": "chihiro_bathhouse_pegasus",
		"title": "Bathhouse Coral Pegasus (เพกาซัสโรงอาบน้ำปะการัง)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.96, 0.92),
		"mane_tint": Color(0.94, 0.44, 0.48),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.90, 0.40, 0.44),
			"trim_metal": Color(0.98, 0.80, 0.30),
			"cape": Color(0.78, 0.22, 0.30),
			"gem_glow": Color(1.0, 0.82, 0.36),
			"metallic": 0.68
		},
		"trail_color": Color(1.0, 0.52, 0.52)
	},
	"yakul_red_elk": {
		"id": "yakul_red_elk",
		"title": "Yakul Red Forest Pony (ม้าแคระยากุลป่าตะวันออก)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.94, 0.56, 0.38),
		"mane_tint": Color(0.32, 0.18, 0.12),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.18, 0.52, 0.38),
			"trim_metal": Color(0.96, 0.80, 0.30),
			"cape": Color(0.80, 0.22, 0.20),
			"gem_glow": Color(0.34, 0.96, 0.72),
			"metallic": 0.54
		},
		"trail_color": Color(0.96, 0.58, 0.32)
	},
	"nausicaa_wind_pegasus": {
		"id": "nausicaa_wind_pegasus",
		"title": "Valley Wind Pegasus (เพกาซัสหุบเขาสายลม)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.94, 0.98, 1.0),
		"mane_tint": Color(0.24, 0.62, 0.96),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.18, 0.48, 0.84),
			"trim_metal": Color(0.98, 0.86, 0.42),
			"cape": Color(0.96, 0.94, 0.86),
			"gem_glow": Color(0.38, 0.94, 1.0),
			"metallic": 0.72
		},
		"trail_color": Color(0.42, 0.90, 1.0)
	},
	"adriatic_crimson_pegasus": {
		"id": "adriatic_crimson_pegasus",
		"title": "Adriatic Crimson Pegasus (เพกาซัสแดงเอเดรียติก)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.96, 0.92),
		"mane_tint": Color(0.90, 0.20, 0.20),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.86, 0.18, 0.18),
			"trim_metal": Color(0.98, 0.82, 0.32),
			"cape": Color(0.18, 0.66, 0.36),
			"gem_glow": Color(0.36, 0.90, 1.0),
			"metallic": 0.68
		},
		"trail_color": Color(1.0, 0.34, 0.28)
	},
	"spirit_express_pony": {
		"id": "spirit_express_pony",
		"title": "Spirit Express Pony (อาชารถไฟวิญญาณ)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.24, 0.28, 0.44),
		"mane_tint": Color(1.0, 0.84, 0.36),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.78, 0.20, 0.22),
			"trim_metal": Color(0.98, 0.84, 0.34),
			"cape": Color(0.22, 0.56, 0.50),
			"gem_glow": Color(1.0, 0.90, 0.44),
			"metallic": 0.72
		},
		"trail_color": Color(1.0, 0.86, 0.38)
	},
	"ponyo_seafoam_pegasus": {
		"id": "ponyo_seafoam_pegasus",
		"title": "Ponyo Seafoam Pegasus (เพกาซัสฟองสมุทรโปเนียว)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.88, 0.98, 1.0),
		"mane_tint": Color(1.0, 0.48, 0.44),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.20, 0.80, 0.88),
			"trim_metal": Color(1.0, 0.84, 0.36),
			"cape": Color(1.0, 0.44, 0.40),
			"gem_glow": Color(0.32, 0.96, 1.0),
			"metallic": 0.68
		},
		"trail_color": Color(0.34, 0.96, 0.98)
	},
	"harbor_lantern_pony": {
		"id": "harbor_lantern_pony",
		"title": "Harbor Lantern Pony (อาชาตะเกียงท่าเรือโซสุเกะ)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.96, 0.88, 0.72),
		"mane_tint": Color(0.18, 0.40, 0.76),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.16, 0.36, 0.68),
			"trim_metal": Color(1.0, 0.82, 0.30),
			"cape": Color(0.94, 0.32, 0.28),
			"gem_glow": Color(1.0, 0.86, 0.36),
			"metallic": 0.62
		},
		"trail_color": Color(1.0, 0.84, 0.38)
	},
	"arrietty_clover_pony": {
		"id": "arrietty_clover_pony",
		"title": "Arrietty Clover Pony (ม้าแคระสวนโคลเวอร์อาริเอตตี้)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.96, 0.92, 0.82),
		"mane_tint": Color(0.84, 0.24, 0.28),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.24, 0.68, 0.36),
			"trim_metal": Color(0.98, 0.80, 0.28),
			"cape": Color(0.86, 0.22, 0.28),
			"gem_glow": Color(1.0, 0.90, 0.42),
			"metallic": 0.58
		},
		"trail_color": Color(0.42, 0.94, 0.56)
	},
	"baron_clockwork_pegasus": {
		"id": "baron_clockwork_pegasus",
		"title": "Baron Clockwork Pegasus (เพกาซัสไขลานบารอน)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.98, 0.94, 0.84),
		"mane_tint": Color(0.96, 0.72, 0.22),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.20, 0.46, 0.52),
			"trim_metal": Color(1.0, 0.82, 0.30),
			"cape": Color(0.86, 0.34, 0.24),
			"gem_glow": Color(1.0, 0.86, 0.36),
			"metallic": 0.82
		},
		"trail_color": Color(1.0, 0.84, 0.34)
	},
	"kaguya_moon_steed": {
		"id": "kaguya_moon_steed",
		"title": "Kaguya Moon Pegasus (เพกาซัสจันทราคางุยะ)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.96, 0.99, 0.96),
		"mane_tint": Color(0.56, 0.90, 0.80),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.46, 0.82, 0.72),
			"trim_metal": Color(1.0, 0.86, 0.34),
			"cape": Color(0.92, 0.36, 0.48),
			"gem_glow": Color(1.0, 0.92, 0.54),
			"metallic": 0.78
		},
		"trail_color": Color(0.86, 0.98, 0.76)
	},
	"baron_dapper_pony": {
		"id": "baron_dapper_pony",
		"title": "Baron Dapper Pony (ม้าแคระสุภาพบุรุษบารอน)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": false,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.96, 0.90, 0.78),
		"mane_tint": Color(0.68, 0.40, 0.18),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.22, 0.54, 0.40),
			"trim_metal": Color(0.98, 0.80, 0.28),
			"cape": Color(0.82, 0.20, 0.22),
			"gem_glow": Color(0.24, 0.92, 0.60),
			"metallic": 0.66
		},
		"trail_color": Color(0.28, 0.94, 0.64)
	},
	"marnie_marsh_pegasus": {
		"id": "marnie_marsh_pegasus",
		"title": "Marnie Marsh Mist Pegasus (เพกาซัสหนองน้ำมาร์นี)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.92, 0.97, 1.0),
		"mane_tint": Color(0.96, 0.82, 0.44),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.32, 0.68, 0.92),
			"trim_metal": Color(0.98, 0.92, 0.74),
			"cape": Color(0.46, 0.84, 0.96),
			"gem_glow": Color(0.56, 0.94, 1.0),
			"metallic": 0.78
		},
		"trail_color": Color(0.56, 0.92, 1.0)
	},
	"jiro_wind_steed": {
		"id": "jiro_wind_steed",
		"title": "Jiro Sky-Draft Steed (อาชาปีกนภาวิศวกรจิโร่)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": false,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.96, 0.92, 0.82),
		"mane_tint": Color(0.22, 0.30, 0.46),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.22, 0.34, 0.56),
			"trim_metal": Color(0.98, 0.82, 0.30),
			"cape": Color(0.94, 0.88, 0.74),
			"gem_glow": Color(0.34, 0.88, 1.0),
			"metallic": 0.72
		},
		"trail_color": Color(0.42, 0.88, 1.0)
	},
	"alpine_snow_pegasus": {
		"id": "alpine_snow_pegasus",
		"title": "Alpine Snowfall Pegasus (เพกาซัสเกล็ดหิมะอัลไพน์)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.94, 0.98, 1.0),
		"mane_tint": Color(0.56, 0.88, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.24, 0.56, 0.88),
			"trim_metal": Color(0.92, 0.96, 1.0),
			"cape": Color(0.84, 0.24, 0.28),
			"gem_glow": Color(0.52, 0.96, 1.0),
			"metallic": 0.78
		},
		"trail_color": Color(0.68, 0.94, 1.0)
	},
	"aurora_winter_steed": {
		"id": "aurora_winter_steed",
		"title": "Aurora Solstice Steed (อาชาแสงเหนือเหมันต์)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": false,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.22, 0.30, 0.52),
		"mane_tint": Color(0.44, 0.96, 0.86),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.20, 0.28, 0.48),
			"trim_metal": Color(0.98, 0.88, 0.44),
			"cape": Color(0.34, 0.86, 0.92),
			"gem_glow": Color(0.44, 0.98, 0.86),
			"metallic": 0.74
		},
		"trail_color": Color(0.44, 0.96, 0.86)
	},
	"desert_dune_arabian": {
		"id": "desert_dune_arabian",
		"title": "Golden Dune Arabian (อาชาทะเลทรายทองคำ)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": false,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.96, 0.78, 0.46),
		"mane_tint": Color(0.99, 0.92, 0.66),
		"glow_mane": false,
		"armor_override": {
			"primary": Color(0.84, 0.34, 0.20),
			"trim_metal": Color(1.0, 0.82, 0.28),
			"cape": Color(0.14, 0.68, 0.72),
			"gem_glow": Color(0.24, 0.94, 0.90),
			"metallic": 0.72
		},
		"trail_color": Color(1.0, 0.80, 0.34)
	},
	"oasis_mirage_pegasus": {
		"id": "oasis_mirage_pegasus",
		"title": "Mirage Oasis Pegasus (เพกาซัสโอเอซิสสุริยัน)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.94, 0.80),
		"mane_tint": Color(0.22, 0.90, 0.88),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.14, 0.68, 0.72),
			"trim_metal": Color(1.0, 0.84, 0.30),
			"cape": Color(0.92, 0.44, 0.22),
			"gem_glow": Color(1.0, 0.86, 0.30),
			"metallic": 0.82
		},
		"trail_color": Color(0.30, 0.96, 0.92)
	},
	"calcifer_hearth_pony": {
		"id": "calcifer_hearth_pony",
		"title": "Calcifer Hearth Pony (ม้าเตาไฟคัลซิเฟอร์)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": false,
		"coat_tint": Color(0.76, 0.36, 0.20),
		"mane_tint": Color(1.0, 0.56, 0.18),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.84, 0.30, 0.16),
			"trim_metal": Color(1.0, 0.82, 0.28),
			"cape": Color(0.98, 0.50, 0.18),
			"gem_glow": Color(1.0, 0.72, 0.22),
			"metallic": 0.76
		},
		"trail_color": Color(1.0, 0.58, 0.20)
	},
	"sky_armada_pegasus": {
		"id": "sky_armada_pegasus",
		"title": "Royal Sky Armada Pegasus (เพกาซัสเรือเหาะหลวง)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.97, 0.96, 0.92),
		"mane_tint": Color(0.18, 0.46, 0.88),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.16, 0.42, 0.84),
			"trim_metal": Color(0.98, 0.80, 0.28),
			"cape": Color(0.86, 0.24, 0.26),
			"gem_glow": Color(0.32, 0.92, 1.0),
			"metallic": 0.82
		},
		"trail_color": Color(0.34, 0.82, 1.0)
	},
	"frostpeak_aurora_steed": {
		"id": "frostpeak_aurora_steed",
		"title": "ม้าแคระออโรร่าฟรอสต์พีค (Frostpeak Aurora Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.95, 0.99, 1.0),
		"mane_tint": Color(0.42, 0.94, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.24, 0.78, 0.96),
			"trim_metal": Color(0.98, 0.90, 0.54),
			"cape": Color(0.32, 0.88, 0.86),
			"gem_glow": Color(0.48, 0.98, 1.0),
			"metallic": 0.84
		},
		"trail_color": Color(0.44, 0.96, 1.0)
	},
	"anniversary_star_steed": {
		"id": "anniversary_star_steed",
		"title": "ม้าแคระดาราฉลองครบรอบ 60 (60th Anniversary Star Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.18, 0.24, 0.46),
		"mane_tint": Color(1.0, 0.88, 0.48),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.16, 0.22, 0.44),
			"trim_metal": Color(1.0, 0.88, 0.42),
			"cape": Color(0.84, 0.22, 0.30),
			"gem_glow": Color(1.0, 0.92, 0.52),
			"metallic": 0.86
		},
		"trail_color": Color(1.0, 0.88, 0.44)
	},
	"sun_sphinx_gold_steed": {
		"id": "sun_sphinx_gold_steed",
		"title": "ม้าแคระสุริยันสฟิงซ์ทอง (Sun Sphinx Gold Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.93, 0.76),
		"mane_tint": Color(0.18, 0.84, 0.86),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.95, 0.72, 0.22),
			"trim_metal": Color(1.0, 0.90, 0.44),
			"cape": Color(0.14, 0.68, 0.74),
			"gem_glow": Color(0.28, 0.96, 0.92),
			"metallic": 0.86
		},
		"trail_color": Color(1.0, 0.84, 0.34)
	},
	"konpeito_comet_steed": {
		"id": "konpeito_comet_steed",
		"title": "ม้าแคระดาวตกคอนเปโตะ (Konpeito Comet Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.99, 0.95, 0.98),
		"mane_tint": Color(1.0, 0.66, 0.86),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.56, 0.88, 0.98),
			"trim_metal": Color(1.0, 0.88, 0.44),
			"cape": Color(0.98, 0.62, 0.84),
			"gem_glow": Color(1.0, 0.86, 0.52),
			"metallic": 0.74
		},
		"trail_color": Color(1.0, 0.74, 0.92)
	},
	"baron_clockwork_steed": {
		"id": "baron_clockwork_steed",
		"title": "ม้าแคระหอนาฬิกาบารอน (Baron Clockwork Steed)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.84, 0.54, 0.34),
		"mane_tint": Color(0.98, 0.76, 0.28),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.18, 0.44, 0.32),
			"trim_metal": Color(1.0, 0.82, 0.30),
			"cape": Color(0.76, 0.20, 0.22),
			"gem_glow": Color(1.0, 0.86, 0.34),
			"metallic": 0.84
		},
		"trail_color": Color(1.0, 0.78, 0.28)
	},
	"koriko_seaside_steed": {
		"id": "koriko_seaside_steed",
		"title": "ม้าแคระชายฝั่งโคริโกะ (Koriko Seaside Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.99, 0.96, 0.90),
		"mane_tint": Color(0.24, 0.76, 0.94),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.88, 0.38, 0.28),
			"trim_metal": Color(1.0, 0.88, 0.44),
			"cape": Color(0.20, 0.68, 0.90),
			"gem_glow": Color(0.36, 0.94, 1.0),
			"metallic": 0.74
		},
		"trail_color": Color(0.36, 0.88, 1.0)
	},
	"festival_lantern_steed": {
		"id": "festival_lantern_steed",
		"title": "ม้าแคระโคมแดงเทศกาล (Festival Lantern Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(1.0, 0.95, 0.86),
		"mane_tint": Color(0.96, 0.24, 0.22),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.86, 0.18, 0.20),
			"trim_metal": Color(1.0, 0.84, 0.30),
			"cape": Color(0.96, 0.36, 0.24),
			"gem_glow": Color(1.0, 0.82, 0.32),
			"metallic": 0.78
		},
		"trail_color": Color(1.0, 0.54, 0.26)
	},
	"sakura_moon_steed": {
		"id": "sakura_moon_steed",
		"title": "ม้าแคระจันทราซากุระ [20th Set] (Sakura Moon Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.98, 0.91, 0.96),
		"mane_tint": Color(1.0, 0.58, 0.78),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.22, 0.26, 0.54),
			"trim_metal": Color(1.0, 0.88, 0.42),
			"cape": Color(0.98, 0.54, 0.72),
			"gem_glow": Color(1.0, 0.76, 0.88),
			"metallic": 0.82
		},
		"trail_color": Color(1.0, 0.70, 0.86)
	},
	"sky_witch_comet_steed": {
		"id": "sky_witch_comet_steed",
		"title": "ม้าแคระดาวหางแม่มดฟ้า (Sky-Witch Comet Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.95, 0.96, 1.0),
		"mane_tint": Color(0.42, 0.74, 1.0),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.18, 0.24, 0.56),
			"trim_metal": Color(1.0, 0.86, 0.36),
			"cape": Color(0.88, 0.28, 0.38),
			"gem_glow": Color(0.48, 0.94, 1.0),
			"metallic": 0.82
		},
		"trail_color": Color(0.52, 0.88, 1.0)
	},
	"wishing_well_jade_steed": {
		"id": "wishing_well_jade_steed",
		"title": "ม้าแคระหยกบ่ออธิษฐาน (Wishing Well Jade Steed)",
		"horse_model": "res://assets/models/mounts/Horse_White.glb",
		"use_unicorn": true,
		"use_crupper": true,
		"use_wings": true,
		"coat_tint": Color(0.88, 0.98, 0.95),
		"mane_tint": Color(0.24, 0.88, 0.78),
		"glow_mane": true,
		"armor_override": {
			"primary": Color(0.14, 0.58, 0.56),
			"trim_metal": Color(1.0, 0.88, 0.40),
			"cape": Color(0.26, 0.82, 0.76),
			"gem_glow": Color(0.44, 1.0, 0.88),
			"metallic": 0.78
		},
		"trail_color": Color(0.32, 0.96, 0.84)
	},
	"carnival_masquerade_pony": {
		"id": "carnival_masquerade_pony",
		"title": "🎭 ม้าแคระหน้ากากคาร์นิวัล (Carnival Masquerade Pony)",
		"horse_model": "res://assets/models/mounts/Horse.glb",
		"custom_saddle_glb": "res://assets/models/custom/mount_carnival_cape.glb",
		"custom_head_glb": "res://assets/models/custom/mount_carnival_mask.glb",
		"use_peytral": false,
		"use_unicorn": false,
		"use_crupper": false,
		"use_wings": false,
		"preserve_native_coat": true,
		"default_hair": "carnival_feather_bob",
		"coat_tint": Color(0.84, 0.50, 0.30),
		"mane_tint": Color(0.28, 0.18, 0.13),
		"glow_mane": false,
		"armor_override": {},
		"trail_color": Color(0.98, 0.62, 0.78)
	}
}

const SPIRIT_SCROLLS := {
	"flame_scroll": {
		"id": "flame_scroll",
		"recipe": "scroll_flame",
		"icon": "🔥",
		"name": "Calcifer Flame Scroll",
		"thai": "คัมภีร์เพลิงคัลซิเฟอร์",
		"short": "เพลิง +10% DMG & เผา 36",
		"desc_en": "Flame +10% DMG & 36 Burn",
		"desc": "โจมตีอาวุธแรงขึ้น +10% & เผาไหม้เป้าหมาย +36 DMG นาน 3 วิ",
		"desc_full_en": "Weapon hits deal +10% DMG & inflict +36 Burn DMG over 3s",
		"color": Color(1.0, 0.48, 0.20),
		"sfx": "scroll_flame_ignite"
	},
	"river_scroll": {
		"id": "river_scroll",
		"recipe": "scroll_river",
		"icon": "🌊",
		"name": "Haku River Ward",
		"thai": "คัมภีร์สายน้ำฮาคุ",
		"short": "+180 เกราะ & ฟื้น +14/วิ",
		"desc_en": "+180 Max Armor & +14/s Regen",
		"desc": "เพิ่มเกราะสูงสุด +180 ทันที & ฟื้นเกราะ +14/วิ นอกการต่อสู้",
		"desc_full_en": "+180 Max Armor instantly & +14/s Armor Regen out of combat",
		"color": Color(0.24, 0.88, 0.80),
		"sfx": "scroll_river_ward"
	},
	"gale_scroll": {
		"id": "gale_scroll",
		"recipe": "scroll_gale",
		"icon": "🍃",
		"name": "Totoro Gale Scroll",
		"thai": "คัมภีร์สายลมโทโทโร่",
		"short": "+14% วิ่งไว & -18% CD",
		"desc_en": "+14% Move Speed & -18% CD",
		"desc": "ความเร็วเคลื่อนที่ +14% & ลดคูลดาวน์ทุกสกิลและรูน -18%",
		"desc_full_en": "+14% Move Speed & -18% Cooldown across all abilities & runes",
		"color": Color(0.42, 0.94, 0.56),
		"sfx": "scroll_gale_rush"
	},
	"star_scroll": {
		"id": "star_scroll",
		"recipe": "scroll_star",
		"icon": "✨",
		"name": "Konpeito Starlight",
		"thai": "คัมภีร์ลูกกวาดดาว",
		"short": "+16% คริ/+10% เวท • โค่นฟื้น",
		"desc_en": "+16% Crit/+10% Spell • Elim Heal",
		"desc": "คริติคอล +16%, เวทโจมตี +10% & ล้มศัตรูฟื้น +180 HP และ +120 เกราะ",
		"desc_full_en": "+16% Crit, +10% Spell DMG & Eliminations restore +180 HP and +120 Armor",
		"color": Color(0.86, 0.62, 1.0),
		"sfx": "scroll_starlight_burst"
	}
}

# Round 71: 4-Way Ghibli Elemental Build Harmonies (Class + Active Rune + Spirit Scroll synergy!)
const BUILD_HARMONIES := {
	"sunfire_hearth": {
		"id": "sunfire_hearth",
		"icon": "🔥",
		"name": "Sunfire Hearth",
		"thai": "สุริยันเตาผิง",
		"short": "ธาตุ +12% & ดูดเลือด +45 HP",
		"desc_en": "Elem +12% & +45 HP Leech",
		"desc": "ผสานคัมภีร์เพลิง + รูนฟีนิกซ์/Warrior/Mage: ปฏิกิริยาธาตุแรงขึ้น +12% และฟื้น +45 HP ทุกครั้งที่จุดระเบิดธาตุ",
		"desc_full_en": "Flame Scroll + Phoenix/Warrior/Mage: +12% Elemental Reaction DMG & heal +45 HP on every reaction",
		"color": Color(1.0, 0.56, 0.24),
		"scroll_id": "flame_scroll",
		"reaction_dmg_mult": 1.12,
		"reaction_leech_hp": 45.0
	},
	"river_blossom": {
		"id": "river_blossom",
		"icon": "🌊",
		"name": "River Blossom",
		"thai": "บุปผาสายน้ำ",
		"short": "ฮีล +18% & รูนเสริมเกราะ +120",
		"desc_en": "Heals +18% & +120 Rune Armor",
		"desc": "ผสานคัมภีร์สายน้ำ + รูนป้องกัน/ฟื้นฟู/Warrior/Mage: ยาและกองไฟแรงขึ้น +18% และกดรูนได้เกราะเสริม +120",
		"desc_full_en": "River Scroll + Ward/Warrior/Mage: Potions & Campfires +18% stronger & Rune casts grant +120 Armor",
		"color": Color(0.32, 0.90, 0.84),
		"scroll_id": "river_scroll",
		"heal_mult": 1.18,
		"rune_bonus_armor": 120.0
	},
	"meadow_tempest": {
		"id": "meadow_tempest",
		"icon": "🍃",
		"name": "Meadow Tempest",
		"thai": "สายลมทุ่งหญ้า",
		"short": "สไลด์/ร่อน +12% & CD -15%",
		"desc_en": "Slide/Glide +12% & -15% Move CD",
		"desc": "ผสานคัมภีร์สายลม + รูนสายลม/Hunter/Assassin: สไลด์และปีกร่อนเร็วขึ้น +12% & ลดคูลดาวน์สไลด์/สกิลเคลื่อนไหว -15%",
		"desc_full_en": "Gale Scroll + Wind/Hunter/Assassin: +12% Slide & Glider speed & -15% Slide/Movement CD",
		"color": Color(0.46, 0.96, 0.62),
		"scroll_id": "gale_scroll",
		"mobility_speed_mult": 1.12,
		"mobility_cd_mult": 0.85
	},
	"astral_konpeito": {
		"id": "astral_konpeito",
		"icon": "✨",
		"name": "Astral Konpeito",
		"thai": "ดาราคอนเปโตะ",
		"short": "ชาร์จอัลติ +20% & คริ/ชาร์จ +10%",
		"desc_en": "Ult +20% & Crit/Power +10%",
		"desc": "ผสานคัมภีร์ลูกกวาดดาว + รูนใดก็ได้/Hunter/Assassin/Mage: สะสม Overcharge ไวขึ้น +20% และนัดคริ/ชาร์จแรงขึ้น +10%",
		"desc_full_en": "Star Scroll + any Rune/Hunter/Assassin/Mage: +20% faster Overcharge gain & +10% Crit/Power Shot DMG",
		"color": Color(0.88, 0.68, 1.0),
		"scroll_id": "star_scroll",
		"overcharge_gain_mult": 1.20,
		"crit_power_mult": 1.10
	}
}

static func resolve_build_harmony(class_id: String, rune_id: String, scroll_id: String) -> String:
	if scroll_id.is_empty():
		return ""
	match scroll_id:
		"flame_scroll":
			if rune_id == "phoenix_feather" or class_id in ["warrior", "mage"]:
				return "sunfire_hearth"
		"river_scroll":
			if rune_id in ["shield_ward", "frost_nova", "spirit_lantern_ward"] or class_id in ["warrior", "mage"]:
				return "river_blossom"
		"gale_scroll":
			if rune_id == "gale_wind_surge" or class_id in ["hunter", "assassin"]:
				return "meadow_tempest"
		"star_scroll":
			if not rune_id.is_empty() or class_id in ["assassin", "hunter", "mage"]:
				return "astral_konpeito"
	return ""

const CLASS_OVERCHARGES := {
	"warrior": {
		"id": "titan_earthshaker",
		"icon": "⚔️",
		"name": "Titan Earthshaker",
		"thai": "ปฐพีสะเทือนราชันย์",
		"desc": "ระเบิดคลื่นทอง 10.5m (420 DMG + ผลักกระเด็น) & รับเกราะ +420 ทันที + วิ่งไว 5 วิ",
		"color": Color(1.0, 0.72, 0.24),
		"sfx": "overcharge_warrior_slam"
	},
	"mage": {
		"id": "starfall_barrage",
		"icon": "☄️",
		"name": "Starfall Meteor Barrage",
		"thai": "พายุอุกกาบาตดารา",
		"desc": "ยิงอุกกาบาตดารา 3 ลูก (280 DMG AoE/ลูก) + ฟื้น +220 HP & รีเซ็ตคูลดาวน์ Fireball",
		"color": Color(0.42, 0.82, 1.0),
		"sfx": "overcharge_mage_barrage"
	},
	"assassin": {
		"id": "phantom_tempest",
		"icon": "🌙",
		"name": "Phantom Tempest",
		"thai": "พายุเงาไร้ลักษณ์",
		"desc": "คลื่นเงา 8.5m (260 DMG + สโลว์ 3.5 วิ), +240 เกราะ, รีเซ็ต Blink & การันตีครินัดถัดไป",
		"color": Color(0.76, 0.44, 1.0),
		"sfx": "overcharge_assassin_tempest"
	},
	"hunter": {
		"id": "gale_volley",
		"icon": "🍃",
		"name": "Gale Volley Barrage",
		"thai": "ฝนศรสายลมเอลฟ์",
		"desc": "ยิงศรสายลม 5 ดอกรวด (240 DMG/ดอก) + รับเกราะ +200 & ยิงรัว -35% CD นาน 5 วิ",
		"color": Color(0.32, 0.94, 0.56),
		"sfx": "overcharge_hunter_volley"
	}
}

const CLASS_TACTICAL_SPECIAL := {
	"warrior": {
		"name": "โล่กระแทก",
		"en": "Shield Bash",
		"cd": 12.0,
		"desc": "ยกโล่ลดดาเมจ 35% (1 วิ) + ผลักศัตรูรอบตัว",
		"icon": "🛡️",
		"color": Color(1.0, 0.80, 0.28)
	},
	"mage": {
		"name": "คลื่นผลักเวท",
		"en": "Arcane Pulse",
		"cd": 12.0,
		"desc": "ปล่อยคลื่นเวท 7 ม. ผลักศัตรูถอย + ฟื้น Overcharge 12%",
		"icon": "🌀",
		"color": Color(0.38, 0.90, 1.0)
	},
	"hunter": {
		"name": "ศรพลุสอดแนม",
		"en": "Scout Flare",
		"cd": 12.0,
		"desc": "ยิงพลุเผยตำแหน่งศัตรู 55 ม. นาน 6 วิ (แชร์คู่หู)",
		"icon": "🏹",
		"color": Color(1.0, 0.88, 0.34)
	},
	"assassin": {
		"name": "ม่านควันลวงตา",
		"en": "Smoke Veil",
		"cd": 12.0,
		"desc": "ปล่อยม่านควัน 6.5 ม. 3.5 วิ (+18% ไว • หลุดล็อกเป้าบอท)",
		"icon": "💨",
		"color": Color(0.74, 0.52, 1.0)
	}
}

const ROYAL_CONTRACT_SLOTS := ["combat", "world", "mastery"]
const ROYAL_CONTRACTS := [
	{"id": "loot_chests", "slot": "world", "icon": "📦", "thai": "เปิดหีบสมบัติ 2 ใบ", "en": "Open 2 Chests", "target": 2, "shards": 75, "armor": 150.0, "career_xp": 35, "perk": false},
	{"id": "deal_damage", "slot": "combat", "icon": "⚔️", "thai": "สร้างความเสียหาย 600 DMG", "en": "Deal 600 Damage", "target": 600, "shards": 85, "armor": 180.0, "career_xp": 40, "perk": false},
	{"id": "forge_item", "slot": "world", "icon": "🔥", "thai": "หลอมไอเทมที่เตาหลอม Forge", "en": "Forge 1 Item", "target": 1, "shards": 95, "armor": 150.0, "career_xp": 45, "perk": true},
	{"id": "claim_elim", "slot": "combat", "icon": "👑", "thai": "โค่นศัตรูหรือไก่ 1 ตัว", "en": "Eliminate 1 Foe/Chicken", "target": 1, "shards": 115, "armor": 200.0, "career_xp": 50, "perk": true},
	{"id": "elemental_combo", "slot": "mastery", "icon": "⚡", "thai": "จุดคอมโบธาตุ 1 ครั้ง", "en": "Trigger 1 Elemental Combo", "target": 1, "shards": 95, "armor": 180.0, "career_xp": 45, "perk": false},
	{"id": "perfect_dodge", "slot": "mastery", "icon": "💨", "thai": "หลบกระสุนฉิวเฉียด 1 ครั้ง", "en": "1 Perfect Dodge", "target": 1, "shards": 90, "armor": 160.0, "career_xp": 45, "perk": false},
	{"id": "visit_biomes", "slot": "world", "icon": "🧭", "thai": "สำรวจดินแดนเพิ่ม 2 ไบโอม", "en": "Explore 2 Biomes", "target": 2, "shards": 80, "armor": 140.0, "career_xp": 40, "perk": false},
	{"id": "bounty_complete", "slot": "combat", "icon": "🎯", "thai": "พิชิตสัญญาค่าหัว 1 ครั้ง", "en": "Complete 1 Guild Bounty", "target": 1, "shards": 120, "armor": 200.0, "career_xp": 55, "perk": true},
	{"id": "starforged_craft", "slot": "mastery", "icon": "🌟", "thai": "หลอมหรืออัปเกรดระดับสูง 1 ครั้ง", "en": "Craft High-Tier/Ascend", "target": 1, "shards": 110, "armor": 180.0, "career_xp": 55, "perk": true}
]

const DEFAULT_SETTINGS_PATH := "user://settings.cfg"
var _settings_path: String = ""
var pending_disconnect_notice: String = ""

const MOUNT_HAIRSTYLES := [
	{"id": "mushroom_braid", "title": "🎀 บ๊อบหน้าม้าเปียข้าง (Mushroom Braid)", "model": "res://assets/models/custom/mount_hair_mushroom_braid.glb"},
	{"id": "none", "title": "✨ ไม่มีผม (Bald / Sleek Pony)", "model": ""},
	{"id": "royal_crest", "title": "🐴 แผงคอสั้นน่ารัก (Classic Shetland Crest)", "model": "res://assets/models/custom/mount_hair_royal_crest.glb"},
	{"id": "twin_pigtails", "title": "🎀 ทวินเทลโบว์คู่ (Twin Ribbon Pigtails)", "model": "res://assets/models/custom/mount_hair_twin_pigtails.glb"},
	{"id": "princess_waves", "title": "👑 ลอนเจ้าหญิงดาวทอง (Princess Ringlets)", "model": "res://assets/models/custom/mount_hair_princess_waves.glb"},
	{"id": "cloud_puff", "title": "☁️ ปุยเมฆหยิกฟู (Fluffy Cloud Puff)", "model": "res://assets/models/custom/mount_hair_cloud_puff.glb"},
	{"id": "topknot_bun", "title": "🔔 มวยผมจุกกระดิ่งทอง (Cozy Topknot Bun)", "model": "res://assets/models/custom/mount_hair_topknot_bun.glb"},
	{"id": "calcifer_tuft", "title": "🔥 ปอยผมเปลวไฟคัลซิเฟอร์ (Calcifer Flame Tuft)", "model": "res://assets/models/custom/mount_hair_calcifer_tuft.glb"},
	{"id": "sky_braids", "title": "⚓ เปียคู่ริบบิ้นกัปตันนภา (Sky Captain Braids)", "model": "res://assets/models/custom/mount_hair_sky_braids.glb"},
	{"id": "ribbon_crown", "title": "🌸 มงกุฎเปียริบบิ้นเทศกาล (Festival Ribbon Crown)", "model": "res://assets/models/custom/mount_hair_ribbon_crown.glb"},
	{"id": "starlight_mane", "title": "แผงคอดาราลูกกวาดดาว (Starlight Konpeito Mane)", "model": "res://assets/models/custom/mount_hair_starlight_mane.glb"},
	{"id": "autumn_braid_ribbons", "title": "เปียฤดูใบไม้ร่วงริบบิ้นใบเมเปิ้ล (Autumn Maple Braid)", "model": "res://assets/models/custom/mount_hair_autumn_braid_ribbons.glb"},
	{"id": "sakura_festival_tassels", "title": "ผ้าคาดหัวเทศกาลซากุระ & กระดิ่งทอง (Sakura Festival Headband)", "model": "res://assets/models/custom/mount_hair_sakura_festival_tassels.glb"},
	{"id": "cloud_puff_curls", "title": "แผงคอลอนปุยเมฆประดับดาว (Cumulus Cloud-Puff Curls)", "model": "res://assets/models/custom/mount_hair_cloud_puff_curls.glb"},
	{"id": "carnival_feather_bob", "title": "🎭 บ๊อบหน้าม้าขนนกชมพูคาร์นิวัล (Carnival Feather Bob)", "model": "res://assets/models/custom/mount_hair_carnival_bob.glb"}
]

const WARDROBE_PRESET_SLOTS: int = 8
const CLASS_MASTERY_MAX_LEVEL: int = 10

const PRESTIGE_TITLES := {
	"novice_chick": {
		"id": "novice_chick",
		"title": "🐥 ลูกเจี๊ยบนักผจญภัย",
		"en": "Novice Chick",
		"desc": "ฉายาเริ่มต้นสำหรับผู้กล้าแห่งอาณาจักรไก่สีฟ้า",
		"color": Color(0.56, 0.88, 1.0)
	},
	"meadow_knight": {
		"id": "meadow_knight",
		"title": "⚔️ อัศวินทุ่งหญ้าสายลม",
		"en": "Meadow Knight",
		"desc": "ปลดล็อกเมื่อ Warrior Mastery ถึง Lv.3",
		"color": Color(0.96, 0.46, 0.34)
	},
	"sky_mage": {
		"id": "sky_mage",
		"title": "✨ จอมเวทแห่งนภาลาพิวต้า",
		"en": "Sky Mage",
		"desc": "ปลดล็อกเมื่อ Mage Mastery ถึง Lv.3",
		"color": Color(0.42, 0.78, 1.0)
	},
	"forest_archer": {
		"id": "forest_archer",
		"title": "🏹 พรานธนูพงไพร",
		"en": "Forest Archer",
		"desc": "ปลดล็อกเมื่อ Hunter Mastery ถึง Lv.3",
		"color": Color(0.32, 0.90, 0.56)
	},
	"shadow_blade": {
		"id": "shadow_blade",
		"title": "🌙 คมดาบเงาไร้เสียง",
		"en": "Shadow Blade",
		"desc": "ปลดล็อกเมื่อ Assassin Mastery ถึง Lv.3",
		"color": Color(0.76, 0.50, 1.0)
	},
	"oasis_explorer": {
		"id": "oasis_explorer",
		"title": "🧭 นักสำรวจโอเอซิส 4 ดินแดน",
		"en": "Oasis Explorer",
		"desc": "ปลดล็อกเมื่อเยือนครบ 4 ไบโอมในแมตช์เดียว หรือรับพรศาลเจ้า 5 ครั้ง",
		"color": Color(1.0, 0.84, 0.36)
	},
	"master_forger": {
		"id": "master_forger",
		"title": "🔥 ปรมาจารย์ช่างหลอมคัลซิเฟอร์",
		"en": "Master Forger",
		"desc": "ปลดล็อกเมื่อหลอมไอเทมที่เตา Forge สะสมครบ 5 ชิ้น",
		"color": Color(1.0, 0.58, 0.24)
	},
	"duo_guardian": {
		"id": "duo_guardian",
		"title": "🤝 ผู้พิทักษ์คู่หูใจประสาน",
		"en": "Duo Guardian",
		"desc": "ปลดล็อกเมื่อช่วยคู่หู (Duo Assists) สะสมครบ 3 ครั้ง",
		"color": Color(0.96, 0.60, 0.78)
	},
	"chicken_royalty": {
		"id": "chicken_royalty",
		"title": "👑 ราชนิกุลไก่สีฟ้า",
		"en": "Chicken Royalty",
		"desc": "ปลดล็อกเมื่อคว้าชัย Victory Royale อย่างน้อย 1 ครั้ง",
		"color": Color(1.0, 0.88, 0.32)
	},
	"titan_slayer": {
		"id": "titan_slayer",
		"title": "👹 ผู้พิชิตไททันแห่งเกาะ",
		"en": "Titan Slayer",
		"desc": "ปลดล็อกเมื่อสังหารสะสม 15 ตัว หรือทำดาเมจ 2,000+ ในแมตช์เดียว",
		"color": Color(0.96, 0.38, 0.34)
	},
	"veteran_10": {
		"id": "veteran_10",
		"title": "⭐ ผู้เฒ่าสายลม Lv.10",
		"en": "Wind Veteran Lv.10",
		"desc": "ปลดล็อกเมื่อ Account Level ถึง Lv.10",
		"color": Color(0.54, 0.94, 0.88)
	},
	"ghibli_legend": {
		"id": "ghibli_legend",
		"title": "🌟 ตำนานแห่งสตูดิโอจิบลิ",
		"en": "Ghibli Legend",
		"desc": "ปลดล็อกเมื่อพิชิตความสำเร็จครบ 8 รายการ หรือชนะสะสม 5 ครั้ง",
		"color": Color(1.0, 0.92, 0.54)
	},
	"pantheon_conqueror": {
		"id": "pantheon_conqueror",
		"title": "👑 จักรพรรดิพิชิต 5 มหาบอส",
		"en": "5-Boss Pantheon",
		"desc": "พิชิตมหาบอสประจำเกาะครบทั้ง 5 ตน (รับโบนัส +400 Career XP)",
		"color": Color(1.0, 0.86, 0.24)
	},
	"six_biome_nomad": {
		"id": "six_biome_nomad",
		"title": "🗺️ จอมเดินทางครบ 6 ดินแดน",
		"en": "Six-Biome Nomad",
		"desc": "สำรวจครบทั้ง 6 ไบโอมบนเกาะในแมตช์เดียว",
		"color": Color(0.42, 0.96, 0.72)
	},
	"starforge_artisan": {
		"id": "starforge_artisan",
		"title": "🌟 ปรมาจารย์ Starforged",
		"en": "Starforge Artisan",
		"desc": "หลอมอาวุธ Starforged / Mythic Ascended สะสมครบ 3 ครั้ง",
		"color": Color(1.0, 0.76, 0.28)
	},
	"elemental_savant": {
		"id": "elemental_savant",
		"title": "⚡ นักปราชญ์ปฏิกิริยาธาตุ",
		"en": "Elemental Savant",
		"desc": "จุดปฏิกิริยาธาตุ 4-Way Elemental Combo สะสมครบ 10 ครั้ง",
		"color": Color(0.46, 0.90, 1.0)
	},
	"untouchable_duelist": {
		"id": "untouchable_duelist",
		"title": "💨 จ้าวพริ้วไหวหลบหลีก",
		"en": "Untouchable Duelist",
		"desc": "หลบกระสุนฉิวเฉียด (Perfect Dodge) สะสมครบ 10 ครั้ง",
		"color": Color(0.76, 0.94, 1.0)
	},
	"bounty_legend": {
		"id": "bounty_legend",
		"title": "🎯 นักล่าค่าหัวระดับตำนาน",
		"en": "Bounty Legend",
		"desc": "พิชิตสัญญา Guild Bounty สะสมครบ 5 ครั้ง",
		"color": Color(1.0, 0.56, 0.34)
	},
	"warrior_vanguard_5": {
		"id": "warrior_vanguard_5",
		"title": "🛡️ แม่ทัพขวานเหล็ก Lv.5",
		"en": "Warrior Vanguard Lv.5",
		"desc": "Warrior Mastery ถึง Lv.5",
		"color": Color(0.98, 0.44, 0.32)
	},
	"warrior_paragon_10": {
		"id": "warrior_paragon_10",
		"title": "🔥 จักรพรรดิ Warrior Lv.10",
		"en": "Warrior Paragon Lv.10",
		"desc": "Warrior Mastery ถึง Lv.10 สูงสุด",
		"color": Color(1.0, 0.68, 0.24)
	},
	"mage_archon_5": {
		"id": "mage_archon_5",
		"title": "🔮 มหาจอมเวทดารา Lv.5",
		"en": "Mage Archon Lv.5",
		"desc": "Mage Mastery ถึง Lv.5",
		"color": Color(0.44, 0.78, 1.0)
	},
	"mage_astral_10": {
		"id": "mage_astral_10",
		"title": "✨ จักรพรรดินีจันทรา Mage Lv.10",
		"en": "Astral Mage Lv.10",
		"desc": "Mage Mastery ถึง Lv.10 สูงสุด",
		"color": Color(0.62, 0.88, 1.0)
	},
	"hunter_sentinel_5": {
		"id": "hunter_sentinel_5",
		"title": "🏹 ผู้พิทักษ์พนาไพร Lv.5",
		"en": "Hunter Sentinel Lv.5",
		"desc": "Hunter Mastery ถึง Lv.5",
		"color": Color(0.32, 0.92, 0.56)
	},
	"hunter_sovereign_10": {
		"id": "hunter_sovereign_10",
		"title": "🌿 ราชันย์ศรฟีนิกซ์ Hunter Lv.10",
		"en": "Hunter Sovereign Lv.10",
		"desc": "Hunter Mastery ถึง Lv.10 สูงสุด",
		"color": Color(0.48, 1.0, 0.68)
	},
	"assassin_phantom_5": {
		"id": "assassin_phantom_5",
		"title": "🌙 พรายเงาจันทรา Lv.5",
		"en": "Assassin Phantom Lv.5",
		"desc": "Assassin Mastery ถึง Lv.5",
		"color": Color(0.76, 0.48, 1.0)
	},
	"assassin_eclipse_10": {
		"id": "assassin_eclipse_10",
		"title": "🌌 จอมสุริยคราส Assassin Lv.10",
		"en": "Assassin Eclipse Lv.10",
		"desc": "Assassin Mastery ถึง Lv.10 สูงสุด",
		"color": Color(0.88, 0.62, 1.0)
	},
	"veteran_25": {
		"id": "veteran_25",
		"title": "💠 ผู้กล้าระดับเงิน Lv.25",
		"en": "Silver Veteran Lv.25",
		"desc": "ปลดล็อกเมื่อ Account Level ถึง Lv.25",
		"color": Color(0.72, 0.88, 0.98)
	},
	"veteran_50": {
		"id": "veteran_50",
		"title": "🏆 มหาบุรุษทองคำ Lv.50",
		"en": "Golden Champion Lv.50",
		"desc": "ปลดล็อกเมื่อ Account Level ถึง Lv.50",
		"color": Color(1.0, 0.84, 0.30)
	},
	"veteran_100": {
		"id": "veteran_100",
		"title": "👑 อมตะแห่งอาณาจักรไก่ Lv.100",
		"en": "Immortal Royale Lv.100",
		"desc": "ปลดล็อกเมื่อ Account Level ถึง Lv.100",
		"color": Color(1.0, 0.94, 0.56)
	},
	"stamp_cartographer": {
		"id": "stamp_cartographer",
		"title": "📖 นักวาดแผนที่ตราประทับ Ghibli",
		"en": "Ghibli Stamp Cartographer",
		"desc": "สะสมตราประทับสมุดนักสำรวจครบทั้ง 14 แห่ง",
		"color": Color(0.98, 0.84, 0.36)
	}
}

# Round 85: Cozy [M] Explorer Stamp Book (14 Scenic Ghibli Mini-POIs — Career XP & Prestige Title, 0 cosmetic paywalls!)
const EXPLORER_STAMP_BOOK_POIS: Array[Dictionary] = [
	{"id": "seaside_bakery", "icon": "🥐", "title_th": "ร้านขนมปังกิกิ", "title_en": "Kiki's Bakery", "biome_th": "ชายฝั่ง", "biome_en": "Coast"},
	{"id": "bathhouse_arch", "icon": "🏮", "title_th": "ซุ้มโรงอาบน้ำ", "title_en": "Spirit Bathhouse", "biome_th": "หุบเขา", "biome_en": "Valley"},
	{"id": "wind_pavilion", "icon": "🎐", "title_th": "ศาลาซากุระรับลม", "title_en": "Wind Pavilion", "biome_th": "ซากุระ", "biome_en": "Sakura"},
	{"id": "airship_dock", "icon": "⛵", "title_th": "ท่าเรือเหาะคลาวด์กัล", "title_en": "Airship Dock", "biome_th": "สันเขา", "biome_en": "Ridge"},
	{"id": "herb_greenhouse", "icon": "🌿", "title_th": "เรือนสมุนไพรแม่มด", "title_en": "Herb Greenhouse", "biome_th": "ทุ่งหญ้า", "biome_en": "Meadow"},
	{"id": "train_station", "icon": "🚂", "title_th": "สถานีรถไฟไขลาน", "title_en": "Clockwork Station", "biome_th": "รางรถไฟ", "biome_en": "Viaduct"},
	{"id": "spirit_bridge", "icon": "🌉", "title_th": "สะพานวิญญาณ", "title_en": "Spirit Bridge", "biome_th": "แม่น้ำ", "biome_en": "River"},
	{"id": "seaplane_cove", "icon": "✈️", "title_th": "อ่าวเครื่องบินทะเล", "title_en": "Seaplane Cove", "biome_th": "อ่าวใต้", "biome_en": "Cove"},
	{"id": "boathouse", "icon": "⚓", "title_th": "อู่เรือชายฝั่ง", "title_en": "Coastal Boathouse", "biome_th": "ท่าเรือ", "biome_en": "Harbor"},
	{"id": "antique_shop", "icon": "🕰️", "title_th": "ร้านของเก่ากระซิบ", "title_en": "Antique Shop", "biome_th": "หมู่บ้าน", "biome_en": "Village"},
	{"id": "sunflower_mill", "icon": "🌻", "title_th": "กังหันดอกทานตะวัน", "title_en": "Sunflower Mill", "biome_th": "ใบไม้ร่วง", "biome_en": "Autumn"},
	{"id": "moon_shrine", "icon": "🎋", "title_th": "ศาลเจ้าไผ่จันทรา", "title_en": "Bamboo Moon-Shrine", "biome_th": "ป่าวิญญาณ", "biome_en": "Forest"},
	{"id": "marsh_house", "icon": "🏡", "title_th": "คฤหาสน์หนองน้ำมาร์นี", "title_en": "Marnie Marsh-House", "biome_th": "ชายฝั่งตก", "biome_en": "Marsh"},
	{"id": "paper_obs", "icon": "🛩️", "title_th": "หอดูดาวเครื่องบินกระดาษ", "title_en": "Paper Observatory", "biome_th": "ยอดเขา", "biome_en": "Alpine"}
]

# Round 85: Post-25hr Retention Loop — Deterministic Daily & Weekly Rotating Contracts + 6 Career Prestige Rank Tiers
const DAILY_ROTATING_CONTRACTS: Array[Dictionary] = [
	{"id": "daily_chests", "kind": "loot_chests", "target": 5.0, "xp": 120, "icon": "🧰", "title_th": "เปิดหีบสมบัติ 5 ใบ", "title_en": "Open 5 Loot Chests"},
	{"id": "daily_damage", "kind": "deal_damage", "target": 1800.0, "xp": 120, "icon": "⚔️", "title_th": "ทำดาเมจรวม 1,800", "title_en": "Deal 1,800 Damage"},
	{"id": "daily_forge", "kind": "forge_item", "target": 2.0, "xp": 120, "icon": "🔥", "title_th": "หลอมไอเทมที่เตา Forge 2 ชิ้น", "title_en": "Craft 2 Items at Forge"},
	{"id": "daily_mount", "kind": "travel_mount", "target": 240.0, "xp": 120, "icon": "🐴", "title_th": "ควบม้าแคระสำรวจ 240 ม.", "title_en": "Ride Pony 240m"},
	{"id": "daily_shrine", "kind": "claim_shrine", "target": 1.0, "xp": 120, "icon": "✦", "title_th": "รับพรศาลเจ้าภูมิภาค 1 แห่ง", "title_en": "Claim 1 Regional Shrine"},
	{"id": "daily_skills", "kind": "use_abilities", "target": 8.0, "xp": 120, "icon": "✨", "title_th": "ใช้สกิลคลาสหรือรูน 8 ครั้ง", "title_en": "Cast 8 Class or Rune Skills"}
]

const WEEKLY_ROTATING_CONTRACTS: Array[Dictionary] = [
	{"id": "weekly_chests", "kind": "loot_chests", "target": 18.0, "xp": 350, "icon": "👑", "title_th": "นักล่าสมบัติ: เปิดหีบครบ 18 ใบ", "title_en": "Treasure Seeker: Open 18 Chests"},
	{"id": "weekly_damage", "kind": "deal_damage", "target": 7500.0, "xp": 350, "icon": "💥", "title_th": "จอมยุทธ์แห่งเกาะ: ทำดาเมจ 7,500", "title_en": "Island Champion: Deal 7,500 Damage"},
	{"id": "weekly_forge", "kind": "forge_item", "target": 6.0, "xp": 350, "icon": "⚒️", "title_th": "ช่างหลอมแห่งราชอาณาจักร: หลอม 6 ชิ้น", "title_en": "Master Smith: Forge 6 Items"},
	{"id": "weekly_kills", "kind": "claim_elim", "target": 10.0, "xp": 350, "icon": "🎯", "title_th": "ผู้พิชิตศึก: สังหารศัตรูครบ 10 ราย", "title_en": "Royale Victor: Score 10 Eliminations"},
	{"id": "weekly_shrines", "kind": "claim_shrine", "target": 4.0, "xp": 350, "icon": "🌿", "title_th": "ผู้จาริก 6 ดินแดน: รับพรศาลเจ้า 4 ครั้ง", "title_en": "Realm Pilgrim: Claim 4 Shrines"}
]

const PRESTIGE_RANK_TIERS: Array[Dictionary] = [
	{"id": "bronze", "min_score": 0, "icon": "🥉", "title_th": "บรอนซ์ (Bronze)", "title_en": "Bronze", "color": Color(0.84, 0.56, 0.34)},
	{"id": "silver", "min_score": 600, "icon": "🥈", "title_th": "ซิลเวอร์ (Silver)", "title_en": "Silver", "color": Color(0.82, 0.88, 0.94)},
	{"id": "gold", "min_score": 1600, "icon": "🥇", "title_th": "โกลด์ (Gold)", "title_en": "Gold", "color": Color(1.0, 0.84, 0.30)},
	{"id": "emerald", "min_score": 3200, "icon": "💚", "title_th": "เอเมอรัลด์ (Emerald)", "title_en": "Emerald", "color": Color(0.32, 0.92, 0.62)},
	{"id": "royal_crown", "min_score": 5500, "icon": "👑", "title_th": "รอยัลคราวน์ (Royal Crown)", "title_en": "Royal Crown", "color": Color(0.98, 0.68, 0.28)},
	{"id": "ghibli_sovereign", "min_score": 9000, "icon": "✨", "title_th": "ราชาแห่งสายลม Ghibli Sovereign", "title_en": "Ghibli Sovereign", "color": Color(0.76, 0.94, 1.0)}
]

const CAREER_MILESTONES := [
	{"id": "first_voyage", "category": "Exploration", "icon": "🧭", "title": "ก้าวแรกสู่เกาะไก่สีฟ้า", "desc": "เล่นจบแมตช์แรกในโหมดใดก็ได้", "target": 1, "xp_bonus": 50, "reward_title": ""},
	{"id": "first_victory", "category": "Combat", "icon": "👑", "title": "มงกุฎแรกแห่งอาณาจักร", "desc": "คว้าชัย Victory Royale 1 ครั้ง", "target": 1, "xp_bonus": 120, "reward_title": "chicken_royalty"},
	{"id": "four_biomes", "category": "Exploration", "icon": "🌍", "title": "นักเดินทาง 4 ดินแดน", "desc": "สำรวจครบ 4 ไบโอมในแมตช์เดียว", "target": 4, "xp_bonus": 100, "reward_title": "oasis_explorer"},
	{"id": "six_biomes", "category": "Exploration", "icon": "🗺️", "title": "นักสำรวจครบ 6 ดินแดน", "desc": "สำรวจครบทั้ง 6 ไบโอมในแมตช์เดียว", "target": 6, "xp_bonus": 180, "reward_title": "six_biome_nomad"},
	{"id": "shrine_pilgrim", "category": "Exploration", "icon": "✦", "title": "ผู้แสวงบุญศาลเจ้าภูมิภาค", "desc": "รับพรศาลเจ้าภูมิภาคสะสมครบ 5 ครั้ง", "target": 5, "xp_bonus": 90, "reward_title": "oasis_explorer"},
	{"id": "shrine_devotee_15", "category": "Exploration", "icon": "⛩️", "title": "ผู้ศรัทธา 15 ศาลเจ้า", "desc": "รับพรศาลเจ้าภูมิภาคสะสมครบ 15 ครั้ง", "target": 15, "xp_bonus": 150, "reward_title": ""},
	{"id": "forge_artisan", "category": "Forge", "icon": "🔥", "title": "ช่างหลอมเตาไฟคัลซิเฟอร์", "desc": "หลอมไอเทมที่เตา Forge สะสมครบ 5 ชิ้น", "target": 5, "xp_bonus": 100, "reward_title": "master_forger"},
	{"id": "forge_master_20", "category": "Forge", "icon": "⚒️", "title": "ยอดช่างหลอม 20 ชิ้น", "desc": "หลอมไอเทมที่เตา Forge สะสมครบ 20 ชิ้น", "target": 20, "xp_bonus": 170, "reward_title": ""},
	{"id": "starforged_3", "category": "Forge", "icon": "🌟", "title": "ผู้ตีอาวุธ Starforged", "desc": "หลอมอาวุธ Starforged/Ascended สะสมครบ 3 ครั้ง", "target": 3, "xp_bonus": 200, "reward_title": "starforge_artisan"},
	{"id": "duo_bond", "category": "Duo", "icon": "🤝", "title": "คู่หูใจประสาน", "desc": "ช่วยคู่หู (Duo Assists) สะสมครบ 3 ครั้ง", "target": 3, "xp_bonus": 95, "reward_title": "duo_guardian"},
	{"id": "duo_veteran_15", "category": "Duo", "icon": "💞", "title": "พันธมิตรไร้เทียมทาน", "desc": "ช่วยคู่หู (Duo Assists) สะสมครบ 15 ครั้ง", "target": 15, "xp_bonus": 160, "reward_title": ""},
	{"id": "slayer_15", "category": "Combat", "icon": "⚔️", "title": "นักล่าแห่งหุบเขา (15 Kills)", "desc": "สังหารศัตรูสะสมครบ 15 ตัว", "target": 15, "xp_bonus": 110, "reward_title": "titan_slayer"},
	{"id": "slayer_50", "category": "Combat", "icon": "🗡️", "title": "ขุนพลผู้ไร้พ่าย (50 Kills)", "desc": "สังหารศัตรูสะสมครบ 50 ตัว", "target": 50, "xp_bonus": 180, "reward_title": ""},
	{"id": "slayer_150", "category": "Combat", "icon": "💀", "title": "ตำนานผู้พิชิต (150 Kills)", "desc": "สังหารศัตรูสะสมครบ 150 ตัว", "target": 150, "xp_bonus": 260, "reward_title": ""},
	{"id": "damage_2000", "category": "Combat", "icon": "💥", "title": "พลังทำลาย 2,000 DMG", "desc": "สร้างความเสียหาย 2,000+ ในแมตช์เดียว", "target": 2000, "xp_bonus": 100, "reward_title": "titan_slayer"},
	{"id": "damage_4000", "category": "Combat", "icon": "☄️", "title": "มหาพายุทำลาย 4,000 DMG", "desc": "สร้างความเสียหาย 4,000+ ในแมตช์เดียว", "target": 4000, "xp_bonus": 190, "reward_title": ""},
	{"id": "wins_5", "category": "Combat", "icon": "🏆", "title": "แชมป์ 5 สมัย", "desc": "คว้าชัย Victory Royale สะสมครบ 5 ครั้ง", "target": 5, "xp_bonus": 180, "reward_title": "ghibli_legend"},
	{"id": "wins_15", "category": "Combat", "icon": "👑", "title": "ราชันย์ 15 มงกุฎ", "desc": "คว้าชัย Victory Royale สะสมครบ 15 ครั้ง", "target": 15, "xp_bonus": 280, "reward_title": ""},
	{"id": "wins_30", "category": "Combat", "icon": "🌟", "title": "จักรพรรดิไร้พ่าย 30 มงกุฎ", "desc": "คว้าชัย Victory Royale สะสมครบ 30 ครั้ง", "target": 30, "xp_bonus": 400, "reward_title": ""},
	{"id": "boss_first", "category": "Boss", "icon": "🐉", "title": "ผู้โค่นมหาบอสตนแรก", "desc": "ปราบ World Boss ใดก็ได้ 1 ตน", "target": 1, "xp_bonus": 110, "reward_title": ""},
	{"id": "boss_pantheon_5", "category": "Boss", "icon": "👑", "title": "ผู้พิชิต 5 มหาบอส (Pantheon)", "desc": "ปราบ World Boss ประจำเกาะครบทั้ง 5 ตน", "target": 5, "xp_bonus": 400, "reward_title": "pantheon_conqueror"},
	{"id": "elemental_combos_10", "category": "Mastery", "icon": "⚡", "title": "ปฏิกิริยาธาตุ 10 คอมโบ", "desc": "จุดคอมโบ 4-Way Elemental Reaction ครบ 10 ครั้ง", "target": 10, "xp_bonus": 150, "reward_title": "elemental_savant"},
	{"id": "perfect_dodges_10", "category": "Mastery", "icon": "💨", "title": "หลบฉิวเฉียด 10 ครั้ง", "desc": "ทำ Perfect Dodge สะสมครบ 10 ครั้ง", "target": 10, "xp_bonus": 150, "reward_title": "untouchable_duelist"},
	{"id": "bounties_5", "category": "Combat", "icon": "🎯", "title": "นักล่าค่าหัว 5 สัญญา", "desc": "พิชิตสัญญา Guild Bounty สะสมครบ 5 ครั้ง", "target": 5, "xp_bonus": 160, "reward_title": "bounty_legend"},
	{"id": "contracts_15", "category": "Exploration", "icon": "📜", "title": "ผู้พิชิต 15 Royal Contracts", "desc": "ทำภารกิจ Royal Contract สำเร็จสะสม 15 ครั้ง", "target": 15, "xp_bonus": 175, "reward_title": ""},
	{"id": "warrior_mastery_3", "category": "Mastery", "icon": "🛡️", "title": "ยอดอัศวิน Warrior Lv.3", "desc": "เลื่อนระดับ Warrior Mastery ถึง Lv.3", "target": 3, "xp_bonus": 80, "reward_title": "meadow_knight"},
	{"id": "warrior_mastery_5", "category": "Mastery", "icon": "⚔️", "title": "แม่ทัพ Warrior Lv.5", "desc": "เลื่อนระดับ Warrior Mastery ถึง Lv.5", "target": 5, "xp_bonus": 140, "reward_title": "warrior_vanguard_5"},
	{"id": "warrior_mastery_10", "category": "Mastery", "icon": "🔥", "title": "จักรพรรดิ Warrior Lv.10", "desc": "เลื่อนระดับ Warrior Mastery ถึง Lv.10 สูงสุด", "target": 10, "xp_bonus": 320, "reward_title": "warrior_paragon_10"},
	{"id": "mage_mastery_3", "category": "Mastery", "icon": "🔮", "title": "ยอดจอมเวท Mage Lv.3", "desc": "เลื่อนระดับ Mage Mastery ถึง Lv.3", "target": 3, "xp_bonus": 80, "reward_title": "sky_mage"},
	{"id": "mage_mastery_5", "category": "Mastery", "icon": "✨", "title": "มหาจอมเวท Mage Lv.5", "desc": "เลื่อนระดับ Mage Mastery ถึง Lv.5", "target": 5, "xp_bonus": 140, "reward_title": "mage_archon_5"},
	{"id": "mage_mastery_10", "category": "Mastery", "icon": "🌟", "title": "จักรพรรดินี Mage Lv.10", "desc": "เลื่อนระดับ Mage Mastery ถึง Lv.10 สูงสุด", "target": 10, "xp_bonus": 320, "reward_title": "mage_astral_10"},
	{"id": "hunter_mastery_3", "category": "Mastery", "icon": "🏹", "title": "ยอดพรานธนู Hunter Lv.3", "desc": "เลื่อนระดับ Hunter Mastery ถึง Lv.3", "target": 3, "xp_bonus": 80, "reward_title": "forest_archer"},
	{"id": "hunter_mastery_5", "category": "Mastery", "icon": "🌿", "title": "ผู้พิทักษ์ Hunter Lv.5", "desc": "เลื่อนระดับ Hunter Mastery ถึง Lv.5", "target": 5, "xp_bonus": 140, "reward_title": "hunter_sentinel_5"},
	{"id": "hunter_mastery_10", "category": "Mastery", "icon": "🦅", "title": "ราชันย์ Hunter Lv.10", "desc": "เลื่อนระดับ Hunter Mastery ถึง Lv.10 สูงสุด", "target": 10, "xp_bonus": 320, "reward_title": "hunter_sovereign_10"},
	{"id": "assassin_mastery_3", "category": "Mastery", "icon": "🗡️", "title": "ยอดนักฆ่า Assassin Lv.3", "desc": "เลื่อนระดับ Assassin Mastery ถึง Lv.3", "target": 3, "xp_bonus": 80, "reward_title": "shadow_blade"},
	{"id": "assassin_mastery_5", "category": "Mastery", "icon": "🌙", "title": "พรายเงา Assassin Lv.5", "desc": "เลื่อนระดับ Assassin Mastery ถึง Lv.5", "target": 5, "xp_bonus": 140, "reward_title": "assassin_phantom_5"},
	{"id": "assassin_mastery_10", "category": "Mastery", "icon": "🌌", "title": "จอมสุริยคราส Assassin Lv.10", "desc": "เลื่อนระดับ Assassin Mastery ถึง Lv.10 สูงสุด", "target": 10, "xp_bonus": 320, "reward_title": "assassin_eclipse_10"},
	{"id": "account_lv_25", "category": "Prestige", "icon": "💠", "title": "ผู้กล้าระดับเงิน Lv.25", "desc": "เลื่อนระดับ Account Level ถึง Lv.25", "target": 25, "xp_bonus": 220, "reward_title": "veteran_25"},
	{"id": "account_lv_50", "category": "Prestige", "icon": "🏆", "title": "มหาบุรุษทองคำ Lv.50", "desc": "เลื่อนระดับ Account Level ถึง Lv.50", "target": 50, "xp_bonus": 350, "reward_title": "veteran_50"},
	{"id": "account_lv_100", "category": "Prestige", "icon": "👑", "title": "อมตะแห่งอาณาจักร Lv.100", "desc": "เลื่อนระดับ Account Level ถึง Lv.100", "target": 100, "xp_bonus": 600, "reward_title": "veteran_100"}
]

const GHIBLI_THEME_SETS := [
	{
		"id": "valley_wind",
		"name": "🌬️ หุบเขาสายลม (Valley Wind)",
		"en": "Valley Wind",
		"desc": "เจ้าหญิงเครื่องร่อนสายลม • ปีกเครื่องร่อน • กระรอกน้อยเทโตะ • เพกาซัสสายลม",
		"accent": Color(0.28, 0.64, 0.92),
		"gender": "female",
		"outfit": "nausicaa_glider",
		"skin": "royal_azure",
		"headgear": "aviator_goggles",
		"back_acc": "sky_glider_pack",
		"chicken_skin": "teto_amber_fox",
		"chicken_hat": "teto_squirrel",
		"chicken_outfit": "none",
		"mount_skin": "nausicaa_wind_pegasus",
		"mount_hair": "cloud_puff"
	},
	{
		"id": "spirited_bathhouse",
		"name": "🏮 โรงอาบน้ำวิญญาณ (Spirited Bathhouse)",
		"en": "Spirited Bathhouse",
		"desc": "ชุดจิฮิโระ • หน้ากากเทศกาล • ริบบิ้นกระดาษฮาคุ • น้องไก่หยกออนเซ็น • เพกาซัสปะการัง",
		"accent": Color(0.90, 0.36, 0.42),
		"gender": "female",
		"outfit": "chihiro_bathhouse",
		"skin": "royal_azure",
		"headgear": "bathhouse_mask",
		"back_acc": "spirit_paper_wings",
		"chicken_skin": "haku_jade_spirit",
		"chicken_hat": "bathhouse_towel",
		"chicken_outfit": "none",
		"mount_skin": "chihiro_bathhouse_pegasus",
		"mount_hair": "topknot_bun"
	},
	{
		"id": "kiki_delivery",
		"name": "🎀 แม่มดน้อยส่งของ (Kiki Delivery)",
		"en": "Kiki Delivery",
		"desc": "แม่มดน้อยกิกิ • โบว์แดงใหญ่ • ไม้กวาดวิเศษ • ตะกร้าแมวจิจิ • ม้าลูกกวาดดาว",
		"accent": Color(0.86, 0.24, 0.36),
		"gender": "female",
		"outfit": "kiki_courier",
		"skin": "royal_azure",
		"headgear": "kiki_red_bow",
		"back_acc": "kiki_broom_pack",
		"chicken_skin": "sakura_chick",
		"chicken_hat": "jiji_basket",
		"chicken_outfit": "none",
		"mount_skin": "konpeito_star_pony",
		"mount_hair": "twin_pigtails"
	},
	{
		"id": "howl_starlight",
		"name": "✨ ปราสาทดาราฮาวล์ (Howl Starlight)",
		"en": "Howl Starlight",
		"desc": "พ่อมดคฤหาสน์ดารา • เบเรต์เมฆา • ตะเกียงคัลซิเฟอร์ • น้องไก่ครามดารา • เพกาซัสแสงดารา",
		"accent": Color(0.46, 0.56, 0.96),
		"gender": "male",
		"outfit": "howl_starlight_wizard",
		"skin": "royal_azure",
		"headgear": "cloud_halo_beret",
		"back_acc": "calcifer_lantern",
		"chicken_skin": "starlight_indigo",
		"chicken_hat": "calcifer_flame",
		"chicken_outfit": "none",
		"mount_skin": "celestial_pegasus",
		"mount_hair": "princess_waves"
	},
	{
		"id": "alpine_solstice",
		"name": "❄️ เหมันต์อัลไพน์ (Alpine Solstice)",
		"en": "Alpine Solstice",
		"desc": "ชุดคลุมเหมันต์ • อุชานก้าคริสตัล • เป้สกีไม้ • น้องไก่หิมะผ้าพันคอ • เพกาซัสเกล็ดหิมะ",
		"accent": Color(0.48, 0.84, 0.98),
		"gender": "female",
		"outfit": "nausicaa_winter_cloak",
		"skin": "royal_azure",
		"headgear": "frost_ushanka_crown",
		"back_acc": "alpine_ski_pack",
		"chicken_skin": "alpine_frost_pearl",
		"chicken_hat": "alpine_knit_beanie",
		"chicken_outfit": "winter_scarf",
		"mount_skin": "alpine_snow_pegasus",
		"mount_hair": "cloud_puff"
	},
	{
		"id": "golden_dunes_oasis",
		"name": "☀️ โอเอซิสทรายทอง (Golden Dunes Oasis)",
		"en": "Golden Dunes Oasis",
		"desc": "เจ้าหญิงทะเลทราย • ผ้าโพกไหมโอเอซิส • พรมวิเศษ • น้องไก่สุลต่านอำพัน • เพกาซัสโอเอซิส",
		"accent": Color(0.95, 0.72, 0.24),
		"gender": "female",
		"outfit": "kushana_desert_nomad",
		"skin": "royal_azure",
		"headgear": "desert_veil_turban",
		"back_acc": "desert_carpet_pack",
		"chicken_skin": "desert_amber_gold",
		"chicken_hat": "desert_fez",
		"chicken_outfit": "none",
		"mount_skin": "oasis_mirage_pegasus",
		"mount_hair": "royal_crest"
	},
	{
		"id": "laputa_sky",
		"name": "☁️ เกาะลอยฟ้าลาพิวต้า (Laputa Sky)",
		"en": "Laputa Sky",
		"desc": "ช่างเรือเหาะปาซู • หมวกกัปตันเรือเหาะ • ปีกผลึกฟ้าลาพิวต้า • น้องไก่ม่านหมอก • เพกาซัสศิลาฟ้า",
		"accent": Color(0.28, 0.78, 0.96),
		"gender": "male",
		"outfit": "pazu_sky_engineer",
		"skin": "royal_azure",
		"headgear": "sky_captain_cap",
		"back_acc": "laputa_crystal_wings",
		"chicken_skin": "marsh_mist_blue",
		"chicken_hat": "cloud_beret",
		"chicken_outfit": "none",
		"mount_skin": "laputa_sky_pegasus",
		"mount_hair": "cloud_puff"
	},
	{
		"id": "moon_princess",
		"name": "🌕 เจ้าหญิงจันทรา (Moon Princess)",
		"en": "Moon Princess",
		"desc": "เจ้าหญิงคางุยะ • มงกุฎซากุระ • วงแหวนเมฆาจันทรา • น้องไก่ไข่มุกกระต่ายจันทร์ • เพกาซัสคางุยะ",
		"accent": Color(0.68, 0.88, 0.78),
		"gender": "female",
		"outfit": "kaguya_moon_princess",
		"skin": "royal_azure",
		"headgear": "sakura_tiara",
		"back_acc": "moon_cloud_ribbon",
		"chicken_skin": "lunar_pearl",
		"chicken_hat": "moon_bunny",
		"chicken_outfit": "none",
		"mount_skin": "kaguya_moon_steed",
		"mount_hair": "princess_waves"
	},
	{
		"id": "forest_spirit",
		"name": "🌿 พงไพรวิญญาณ (Forest Spirit)",
		"en": "Forest Spirit",
		"desc": "เจ้าหญิงหมาป่า • หน้ากากโมโนโนเกะ • ร่มฝนโทโทโร่ • น้องไก่ภูตโคดามะ • ยูนิคอร์นหิ่งห้อย",
		"accent": Color(0.28, 0.76, 0.44),
		"gender": "female",
		"outfit": "spirit_wolf_princess",
		"skin": "royal_azure",
		"headgear": "mononoke_clay_mask",
		"back_acc": "totoro_umbrella_pack",
		"chicken_skin": "kodama_ivory",
		"chicken_hat": "kodama_sprout",
		"chicken_outfit": "none",
		"mount_skin": "firefly_forest_steed",
		"mount_hair": "mushroom_braid"
	},
	{
		"id": "crimson_aviator",
		"name": "✈️ นักบินเอซสีชาด (Crimson Aviator)",
		"en": "Crimson Aviator",
		"desc": "นักบินพอร์โก • หมวกหนังเอเดรียติก • เป้ใบพัดทะเล • น้องไก่แดงพอร์โก • เพกาซัสปีกแดง",
		"accent": Color(0.88, 0.24, 0.22),
		"gender": "male",
		"outfit": "porco_ace_pilot",
		"skin": "royal_azure",
		"headgear": "adriatic_flight_cap",
		"back_acc": "seaplane_prop_pack",
		"chicken_skin": "adriatic_crimson",
		"chicken_hat": "porco_goggles",
		"chicken_outfit": "none",
		"mount_skin": "porco_crimson_pegasus",
		"mount_hair": "royal_crest"
	},
	{
		"id": "soot_workshop",
		"name": "🍀 โรงงานเขม่าน้อย (Soot Workshop)",
		"en": "Soot Workshop",
		"desc": "อาริเอตตี้คนตัวจิ๋ว • คลิปหนีบผมโคลเวอร์ • โคมเขม่าน้อย • น้องไก่โคลเวอร์ • ม้าแคระโคลเวอร์",
		"accent": Color(0.36, 0.74, 0.42),
		"gender": "female",
		"outfit": "arrietty_borrower",
		"skin": "royal_azure",
		"headgear": "arrietty_clip_bow",
		"back_acc": "soot_lantern_pack",
		"chicken_skin": "clover_meadow",
		"chicken_hat": "soot_crown",
		"chicken_outfit": "none",
		"mount_skin": "arrietty_clover_pony",
		"mount_hair": "topknot_bun"
	},
	{
		"id": "royal_classic",
		"name": "👑 รอยัลคลาสสิก (Royal Classic)",
		"en": "Royal Classic",
		"desc": "ชุดราชวงศ์ทองสุริยัน • เทียร่าปีกวาลคีรี • ปีกเซราฟ • น้องไก่ทองคำมงกุฎ • เพกาซัสทองสุริยัน",
		"accent": Color(0.96, 0.76, 0.22),
		"gender": "female",
		"outfit": "royal_heroine",
		"skin": "solar_paladin",
		"headgear": "valkyrie_circlet",
		"back_acc": "seraph_wings",
		"chicken_skin": "golden_chick",
		"chicken_hat": "crown",
		"chicken_outfit": "none",
		"mount_skin": "golden_pegasus",
		"mount_hair": "princess_waves"
	},
	{
		"id": "calcifer_caldera_smith",
		"name": "🔥 ช่างหลอมคัลซิเฟอร์ (Calcifer Caldera)",
		"en": "Calcifer Caldera",
		"desc": "ช่างหลอมคัลซิเฟอร์ • มงกุฎเปลวไฟ • ตะเกียงภูตไฟ • น้องไก่ฮู้ดดี้ไฟ • ม้าเตาไฟคัลซิเฟอร์",
		"accent": Color(0.98, 0.48, 0.20),
		"gender": "male",
		"outfit": "calcifer_forge_smith",
		"skin": "royal_azure",
		"headgear": "calcifer_ember_crown",
		"back_acc": "calcifer_lantern",
		"chicken_skin": "calcifer_ember_glow",
		"chicken_hat": "calcifer_flame",
		"chicken_outfit": "calcifer_hoodie",
		"mount_skin": "calcifer_hearth_pony",
		"mount_hair": "calcifer_tuft"
	},
	{
		"id": "royal_sky_armada",
		"name": "⚓ กองเรือเหาะหลวง (Royal Sky Armada)",
		"en": "Royal Sky Armada",
		"desc": "กัปตันเรือเหาะชีต้า • หมวกกัปตัน • เป้ใบพัดเรือเหาะ • น้องไก่นักบิน • เพกาซัสเรือเหาะหลวง",
		"accent": Color(0.22, 0.56, 0.90),
		"gender": "female",
		"outfit": "sheeta_sky_captain",
		"skin": "royal_azure",
		"headgear": "sky_captain_cap",
		"back_acc": "airship_propeller_pack",
		"chicken_skin": "sky_captain_cerulean",
		"chicken_hat": "cloud_beret",
		"chicken_outfit": "sky_pilot",
		"mount_skin": "sky_armada_pegasus",
		"mount_hair": "sky_braids"
	},
	{
		"id": "cozy_tavern_bakery",
		"name": "🥐 โรงเตี๊ยมขนมปังกิกิ (Cozy Tavern Bakery)",
		"en": "Cozy Tavern Bakery",
		"desc": "แม่ครัวโรงเตี๊ยมกิกิ • เบเรต์เชฟขนมปัง • ตะเกียงโคดามะ • น้องไก่ฮู้ดดี้ผึ้งน้อย • ม้าเปียริบบิ้นเทศกาล",
		"accent": Color(0.92, 0.62, 0.34),
		"gender": "female",
		"outfit": "kiki_innkeeper_dress",
		"skin": "royal_azure",
		"headgear": "tavern_chef_beret",
		"hero_hair": "side_braid",
		"hero_hair_color": "chestnut_brown",
		"back_acc": "kodama_lantern_wreath",
		"chicken_skin": "golden_chick",
		"chicken_hat": "crown",
		"chicken_outfit": "bee_hoodie",
		"mount_skin": "konpeito_star_pony",
		"mount_hair": "ribbon_crown"
	},
	{
		"id": "ponyo_coastal_harbor",
		"name": "🐠 ชายฝั่งโปเนียว & พรายน้ำ (Ponyo Coastal Harbor)",
		"en": "Ponyo Coastal Harbor",
		"desc": "กะลาสีโปเนียว • เทียร่าฟองสมุทร • โคมโคดามะ • น้องไก่ปลาคาร์ปวิญญาณ • เพกาซัสเรือเหาะหลวง",
		"accent": Color(0.28, 0.84, 0.88),
		"gender": "female",
		"outfit": "ponyo_sailor_dress",
		"skin": "royal_azure",
		"headgear": "ponyo_bubble_crown",
		"hero_hair": "kiki_bob",
		"hero_hair_color": "auburn_copper",
		"back_acc": "kodama_lantern_wreath",
		"chicken_skin": "sakura_chick",
		"chicken_hat": "crown",
		"chicken_outfit": "koi_kigurumi",
		"mount_skin": "sky_armada_pegasus",
		"mount_hair": "sky_braids"
	},
	{
		"id": "frostpeak_aurora_royalty",
		"name": "❄️ ราชวงศ์ออโรร่าฟรอสต์พีค [60th]",
		"en": "Frostpeak Aurora Royalty",
		"desc": "ทูตออโรร่าฟรอสต์พีค • มงกุฎเปียออโรร่า • ปีกออโรร่า • น้องไก่พาร์ก้าเพนกวิน • อาชาออโรร่าแผงคอดารา",
		"accent": Color(0.42, 0.90, 1.0),
		"gender": "female",
		"outfit": "san_frost_emissary",
		"skin": "royal_azure",
		"headgear": "none",
		"hero_hair": "aurora_braid_crown",
		"hero_hair_color": "snow_pearl",
		"back_acc": "aurora_wings",
		"chicken_skin": "glacier_wyrm_frost",
		"chicken_hat": "crown",
		"chicken_outfit": "penguin_parka",
		"mount_skin": "frostpeak_aurora_steed",
		"mount_hair": "starlight_mane"
	},
	{
		"id": "sunstone_oasis_dynasty",
		"name": "☀️ ราชวงศ์สุริยันโอเอซิส",
		"en": "Sunstone Oasis Dynasty",
		"desc": "เจ้าหญิงโอเอซิสสุริยัน • หางม้าประดับอัญมณีโอเอซิส • ริบบิ้นพรมสุริยัน • น้องไก่ฮู้ดอูฐตุ๊กตา • อาชาสฟิงซ์ทอง",
		"accent": Color(0.98, 0.78, 0.28),
		"gender": "female",
		"outfit": "nausicaa_oasis_dancer",
		"skin": "royal_azure",
		"headgear": "none",
		"hero_hair": "desert_ponytail_jewel",
		"hero_hair_color": "midnight_ink",
		"back_acc": "sun_carpet_wings",
		"chicken_skin": "oasis_turquoise_gold",
		"chicken_hat": "crown",
		"chicken_outfit": "camel_plush",
		"mount_skin": "sun_sphinx_gold_steed",
		"mount_hair": "princess_waves"
	},
	{
		"id": "sunstone_clockwork_atelier",
		"name": "🕰️ ช่างนาฬิกาฤดูใบไม้ร่วงซันสโตน",
		"en": "Sunstone Clockwork Atelier",
		"desc": "นักบันทึกหอนาฬิกา • ทวินเทลเฟืองทอง • หมวกทรงสูงบารอน • น้องไก่นกฮูก • อาชาหอนาฬิกาเปียเมเปิ้ล",
		"accent": Color(0.92, 0.54, 0.24),
		"gender": "female",
		"outfit": "sophie_clockwork_scribe",
		"male_outfit": "baron_clockwork_gent",
		"skin": "royal_azure",
		"headgear": "clockwork_tophat",
		"hero_hair": "clockwork_twintails",
		"hero_hair_color": "chestnut_brown",
		"back_acc": "none",
		"chicken_skin": "autumn_clockwork_brass",
		"chicken_hat": "crown",
		"chicken_outfit": "owl_clockwork",
		"mount_skin": "baron_clockwork_steed",
		"mount_hair": "autumn_braid_ribbons"
	},
	{
		"id": "sakura_moon_night_market",
		"name": "🏮 เทศกาลโคมจันทร์ซากุระ [Set #20]",
		"en": "Sakura Moon Night-Market",
		"desc": "ยูกาตะเทศกาลจันทร์ซากุระ • มวยผมโอดังโงะ • วงแหวนกลองไทโกะ • น้องไก่ดังโงะชุดไทยากิ • อาชาโคมแดงผ้าคาดหัวซากุระ",
		"accent": Color(0.98, 0.46, 0.54),
		"gender": "female",
		"outfit": "chihiro_festival_yukata",
		"male_outfit": "haku_festival_hakama",
		"skin": "royal_azure",
		"headgear": "none",
		"hero_hair": "festival_odango_buns",
		"hero_hair_color": "midnight_ink",
		"back_acc": "festival_taiko_halo",
		"chicken_skin": "hanami_dango_tricolor",
		"chicken_hat": "crown",
		"chicken_outfit": "taiyaki_festival",
		"mount_skin": "festival_lantern_steed",
		"mount_hair": "sakura_festival_tassels"
	},
	{
		"id": "starlight_sky_witch_garden",
		"name": "🌟 สวนอธิษฐานแม่มดแห่งดวงดาว",
		"en": "Starlight Sky-Witch Garden",
		"desc": "แม่มดน้อยแห่งดวงดาว [30th] • ผมลอนโบว์ดาว [20th] • หมวกแม่มดดวงดาว • น้องไก่แกะน้อยเมฆปุย • อาชาดาวหางลอนปุยเมฆ",
		"accent": Color(0.46, 0.84, 1.0),
		"gender": "female",
		"outfit": "kiki_sky_star_witch",
		"male_outfit": "pazu_sky_navigator",
		"skin": "royal_azure",
		"headgear": "starlight_witch_hat",
		"hero_hair": "celestial_halfup_ribbon",
		"hero_hair_color": "midnight_ink",
		"back_acc": "none",
		"chicken_skin": "starlight_cloud_pastel",
		"chicken_hat": "crown",
		"chicken_outfit": "cloud_sheep",
		"mount_skin": "sky_witch_comet_steed",
		"mount_hair": "cloud_puff_curls"
	}
]

const WORLD_BOSS_CODEX := [
	{
		"id": "titan",
		"icon": "👹",
		"name": "Arcane Crystal Titan",
		"thai": "ไททันคริสตัลเวท",
		"biome_thai": "ป้อมปราการกลาง (Crown Forge)",
		"blessing_thai": "+250 เกราะ • +120 Shards • 1 Perk",
		"color": Color(0.84, 0.45, 1.0)
	},
	{
		"id": "forest_stag",
		"icon": "🦌",
		"name": "Celestial Forest Stag",
		"thai": "กวางวิญญาณแห่งพงไพร",
		"biome_thai": "ป่าวิญญาณโบราณ (Ancient Forest)",
		"blessing_thai": "+200 เกราะ • สปีดพงไพร 12 วิ",
		"color": Color(0.38, 0.96, 0.78)
	},
	{
		"id": "magma_colossus",
		"icon": "🔥",
		"name": "Calcifer Magma Colossus",
		"thai": "โกเลมลาวาคัลซิเฟอร์",
		"biome_thai": "ปล่องภูเขาไฟ (Calcifer Caldera)",
		"blessing_thai": "คัมภีร์เพลิงคัลซิเฟอร์ • +150 Shards",
		"color": Color(1.0, 0.56, 0.18)
	},
	{
		"id": "frost_wyrm",
		"icon": "❄️",
		"name": "Frostpeak Glacier Wyrm",
		"thai": "มังกรหิมะฟรอสต์พีค",
		"biome_thai": "ยอดเขาหิมะอัลไพน์ (Frostpeak)",
		"blessing_thai": "+250 เกราะถาวร • ฟื้น +18 เกราะ/วิ",
		"color": Color(0.42, 0.92, 1.0)
	},
	{
		"id": "sun_sphinx",
		"icon": "☀️",
		"name": "Dune Sphinx Sun-Guardian",
		"thai": "สฟิงซ์สุริยันโอเอซิส",
		"biome_thai": "โอเอซิสทรายทอง (Golden Dunes)",
		"blessing_thai": "+200 Max HP • -10% CD • +12% OC",
		"color": Color(1.0, 0.82, 0.26)
	}
]

var player_name: String = "Hero"
var selected_class: String = "warrior"
var selected_gender: String = "female"
var selected_outfit: String = "class_default"
var selected_skin: String = "royal_azure"
var selected_back_acc: String = "none"
var selected_headgear: String = "none"
var selected_hero_hair: String = "outfit_default"
var selected_hero_hair_color: String = "outfit_default"
var selected_hero_skin_tone: String = "outfit_default"
var selected_chicken_skin: String = "blue_royal"
var selected_chicken_hat: String = "crown"
var selected_chicken_outfit: String = "none"
var selected_mount_skin: String = "royal_chestnut"
var selected_mount_hair: String = "mushroom_braid"
var selected_partner_skin: String = "sakura_empress"
var selected_partner_mount: String = "silver_unicorn"
var locker_favorites: Dictionary = {}
var wardrobe_presets: Array[Dictionary] = [{}, {}, {}, {}, {}, {}, {}, {}]
var account_xp: int = 0
var account_level: int = 1
var class_mastery_xp: Dictionary = {"warrior": 0, "mage": 0, "hunter": 0, "assassin": 0}
var selected_title_id: String = "novice_chick"
var unlocked_titles: Array[String] = ["novice_chick"]
var completed_milestones: Array[String] = []
var career_mvp_badges: Dictionary = {}
var career_forges: int = 0
var career_shrines: int = 0
var career_biomes_max: int = 0
var career_biomes_total: int = 0
var career_starforged: int = 0
var career_elemental_combos: int = 0
var career_perfect_dodges: int = 0
var career_bounties: int = 0
var career_contracts: int = 0
var explorer_stamps_collected: Array[String] = []
var rotating_contract_state: Dictionary = {}
var career_class_stats: Dictionary = {} # class_id -> {matches, wins, kills, assists, damage}
const CAREER_HISTORY_MAX: int = 25

# Round 80+84 Full Accessibility Suite: Interactive Keybind Remapper (w/ Conflict Auto-Swap), 3 Colorblind Palettes (Full Storm/Threat/Rarity Roles), Core-UI EN/TH (195+ Keys)!
const COLORBLIND_MODES := ["normal", "protanopia", "deuteranopia", "tritanopia"]
const COLORBLIND_PALETTES := {
	"normal": {
		"label_th": "ปกติ (Standard Ghibli)", "label_en": "Normal (Standard)",
		"threat_arc": Color(1.0, 0.28, 0.24),
		"armor_hit": Color(0.28, 0.86, 1.0),
		"shield_break": Color(0.68, 0.98, 1.0),
		"boss_hit": Color(1.0, 0.78, 0.22),
		"enemy_icon": Color(1.0, 0.34, 0.28),
		"ally_icon": Color(0.32, 0.94, 0.62),
		"storm_safe": Color(0.95, 0.96, 1.0),
		"storm_danger": Color(0.74, 0.36, 0.96),
		"rarity": [Color(0.84, 0.86, 0.90), Color(0.32, 0.72, 1.0), Color(0.76, 0.42, 0.98), Color(1.0, 0.76, 0.24), Color(1.0, 0.44, 0.28)]
	},
	"protanopia": {
		"label_th": "ตาบอดสีแดง (Protanopia)", "label_en": "Protanopia (Red-Weak)",
		"threat_arc": Color(1.0, 0.78, 0.14),
		"armor_hit": Color(0.20, 0.68, 1.0),
		"shield_break": Color(0.82, 0.96, 1.0),
		"boss_hit": Color(0.98, 0.92, 0.36),
		"enemy_icon": Color(1.0, 0.76, 0.12),
		"ally_icon": Color(0.24, 0.72, 1.0),
		"storm_safe": Color(0.96, 0.98, 1.0),
		"storm_danger": Color(0.18, 0.46, 0.96),
		"rarity": [Color(0.86, 0.88, 0.92), Color(0.26, 0.74, 1.0), Color(0.46, 0.54, 0.98), Color(1.0, 0.84, 0.18), Color(0.98, 0.94, 0.48)]
	},
	"deuteranopia": {
		"label_th": "ตาบอดสีเขียว (Deuteranopia)", "label_en": "Deuteranopia (Green-Weak)",
		"threat_arc": Color(1.0, 0.66, 0.08),
		"armor_hit": Color(0.16, 0.72, 1.0),
		"shield_break": Color(0.86, 0.95, 1.0),
		"boss_hit": Color(1.0, 0.90, 0.34),
		"enemy_icon": Color(0.98, 0.64, 0.10),
		"ally_icon": Color(0.16, 0.76, 0.98),
		"storm_safe": Color(0.98, 0.96, 0.88),
		"storm_danger": Color(0.32, 0.44, 0.96),
		"rarity": [Color(0.86, 0.88, 0.92), Color(0.18, 0.74, 1.0), Color(0.48, 0.56, 0.98), Color(1.0, 0.78, 0.16), Color(1.0, 0.92, 0.42)]
	},
	"tritanopia": {
		"label_th": "ตาบอดสีน้ำเงิน (Tritanopia)", "label_en": "Tritanopia (Blue-Weak)",
		"threat_arc": Color(1.0, 0.24, 0.36),
		"armor_hit": Color(0.18, 0.90, 0.88),
		"shield_break": Color(0.76, 1.0, 0.96),
		"boss_hit": Color(1.0, 0.52, 0.36),
		"enemy_icon": Color(1.0, 0.26, 0.42),
		"ally_icon": Color(0.22, 0.90, 0.86),
		"storm_safe": Color(0.98, 0.96, 0.96),
		"storm_danger": Color(0.94, 0.26, 0.58),
		"rarity": [Color(0.88, 0.88, 0.90), Color(0.20, 0.88, 0.86), Color(0.96, 0.46, 0.68), Color(1.0, 0.54, 0.36), Color(1.0, 0.24, 0.38)]
	}
}
const UI_LANGUAGES := ["th", "en"]
const REBINDABLE_ACTIONS := [
	{"action": "move_forward", "default": KEY_W, "th": "เดินหน้า", "en": "Move Forward"},
	{"action": "move_back", "default": KEY_S, "th": "ถอยหลัง", "en": "Move Back"},
	{"action": "move_left", "default": KEY_A, "th": "เดินซ้าย", "en": "Move Left"},
	{"action": "move_right", "default": KEY_D, "th": "เดินขวา", "en": "Move Right"},
	{"action": "jump", "default": KEY_SPACE, "th": "กระโดด / เครื่องร่อน", "en": "Jump / Glider"},
	{"action": "interact", "default": KEY_E, "th": "เก็บ / เปิด / เตาหลอม", "en": "Interact / Forge"},
	{"action": "disenchant", "default": KEY_X, "th": "ย่อยของเป็น Shards", "en": "Disenchant Loot"},
	{"action": "mount", "default": KEY_Z, "th": "ขี่ / ลงม้าแคระ", "en": "Summon Mount"},
	{"action": "tactical_slide", "default": KEY_CTRL, "th": "หมอบ / สไลด์สายลม", "en": "Crouch / Wind-Slide"},
	{"action": "ability_movement", "default": KEY_SHIFT, "th": "สกิลเคลื่อนที่", "en": "Movement Skill"},
	{"action": "ability_combat", "default": KEY_Q, "th": "สกิลโจมตี", "en": "Combat Skill"},
	{"action": "tactical_special", "default": KEY_F, "th": "ท่าพิเศษประจำคลาส", "en": "Class Special"},
	{"action": "ability_rune", "default": KEY_C, "th": "สกิลรูน", "en": "Rune Ability"},
	{"action": "ability_overcharge", "default": KEY_R, "th": "อัลติ Overcharge", "en": "Overcharge Ult"},
	{"action": "potion_hp", "default": KEY_1, "th": "ดื่มยาพลังชีวิต", "en": "Health Potion"},
	{"action": "potion_armor", "default": KEY_2, "th": "ดื่มยาเกราะ", "en": "Armor Potion"},
	{"action": "ping", "default": KEY_G, "th": "ปักหมุด / วงล้อสั่งการ", "en": "Tactical Ping Wheel"},
	{"action": "emote", "default": KEY_T, "th": "ท่าทาง & อุปกรณ์", "en": "Emote / Utility Wheel"},
	{"action": "deploy_campfire", "default": KEY_B, "th": "กองไฟ / ค้าง=ทั่งหลอม", "en": "Campfire / Hold Anvil"},
	{"action": "toggle_map", "default": KEY_M, "th": "แผนที่เต็มเกาะ", "en": "Full Island Map"},
	{"action": "quick_help", "default": KEY_H, "th": "เปิด/ปิดคู่มือปุ่ม", "en": "Quick-Help Overlay"},
	{"action": "duo_synergy", "default": KEY_U, "th": "ประสานพลังคู่หู", "en": "Duo Resonance Synergy"},
	{"action": "camera_shoulder", "default": KEY_Y, "th": "สลับมุมไหล่กล้อง", "en": "Swap Camera Shoulder"},
	{"action": "walk_toggle", "default": KEY_CAPSLOCK, "th": "สลับเดินช้าชมวิว", "en": "Toggle Scenic Walk"},
	{"action": "photo_mode", "default": KEY_F9, "th": "โหมดถ่ายภาพ (ซ่อน HUD)", "en": "Photo Mode (Hide HUD)"}
]
const CORE_UI_STRINGS := {
	# Top Bar & Lobby Navigation
	"tab_play": {"th": "⚔️ เล่นเกม", "en": "⚔️ Play"},
	"tab_locker": {"th": "✨ แต่งตัว", "en": "✨ Locker"},
	"tab_lan": {"th": "🌐 LAN 2P", "en": "🌐 LAN 2P"},
	"tab_career": {"th": "🏆 สถิติ & คลัง", "en": "🏆 Career"},
	"tab_settings": {"th": "⚙️ ตั้งค่า", "en": "⚙️ Settings"},
	"quick_guide_btn": {"th": "? คู่มือ 15 วิ", "en": "? 15s Guide"},
	"quick_guide_tip": {"th": "เปิด/ปิดคู่มือการเล่นเบื้องต้น 15 วินาที", "en": "Toggle 15-second beginner gameplay guide"},
	"name_placeholder": {"th": "ชื่อนักรบ...", "en": "Hero Name..."},
	"lobby_drag_hint": {"th": "ลากหมุน 360° • เลื่อนล้อเมาส์ซูมเข้า/ออก", "en": "Drag to orbit 360° • Scroll to zoom"},
	"lobby_stage_hint_play": {"th": "คลิกขวาหรือลากซ้ายหมุนดูฮีโร่ & น้องไก่", "en": "Drag to inspect Hero & Chicken"},
	# Play Tab: Mode Cards, Duel, Class Cards & Match Options
	"play_mode_hdr": {"th": "🗺️ เลือกโหมดการเล่น (3 โหมดหลัก)", "en": "🗺️ Select Game Mode"},
	"mode_br_title": {"th": "⚔️ Battle Royale", "en": "⚔️ Battle Royale"},
	"mode_br_sub": {"th": "ลุยเดี่ยว 24 บอท", "en": "Solo vs 24 Bots"},
	"mode_br_sub_fmt": {"th": "ลุยเดี่ยว %d บอท", "en": "Solo vs %d Bots"},
	"mode_duo_title": {"th": "🤝 Duo + Bot", "en": "🤝 Duo + Bot"},
	"mode_duo_sub": {"th": "จับคู่บอท AI ลุย", "en": "Paired w/ AI Partner"},
	"mode_explore_title": {"th": "🌿 Cozy Tour", "en": "🌿 Cozy Tour"},
	"mode_explore_sub": {"th": "ชมเกาะ & ซ้อมมือ", "en": "Scenic & Practice"},
	"duel_1v1_btn": {"th": "🔥 ดวล 1v1 vs Rival Bot (Bo3 • Rare → Epic → Legendary)", "en": "🔥 1v1 Rival Duel (Bo3 • Rare → Epic → Legendary)"},
	"choose_class_hdr": {"th": "⚔️ เลือกคลาสฮีโร่ (4 คลาส)", "en": "⚔️ Choose Hero Class (4 Classes)"},
	"class_warrior_sub": {"th": "นักรบขวานคู่ • ถึกพุ่งชน", "en": "Axe Bruiser • High HP Leap"},
	"class_mage_sub": {"th": "จอมเวทคริสตัล • บิน & ยาแรง", "en": "Arcane Caster • Soar & Potions"},
	"class_assassin_sub": {"th": "นักฆ่าสไนเปอร์ • วาร์ป & คริแรง", "en": "Sniper Marksman • Blink & Crit"},
	"class_hunter_sub": {"th": "พรานธนูสายลม • กลิ้ง & สอดแนม", "en": "Wind Archer • Roll & Recon"},
	"cozy_info_banner": {"th": "🌿 โหมด Cozy Tour ซ้อมมือ: ปลอดบอทศัตรู • ปลอดวงหมอกบีบ • เรียกม้า [{mount}] ทันที เหมาะสำหรับเดินชมเกาะและลองสกิล!", "en": "🌿 Cozy Tour Sandbox: Zero enemy bots • Zero storm • Instant [{mount}] Mount — explore the island and test any class freely!"},
	"match_options_fmt": {"th": "⚙️ ตั้งค่าแมตช์ (%s • %d บอท%s) %s", "en": "⚙️ Match Options (%s • %d Bots%s) %s"},
	"drop_zone_lbl": {"th": "🗺️ จุดลงสนาม:", "en": "🗺️ Drop Zone:"},
	"sky_drop_chk": {"th": "🪂 ร่อนลงจากฟ้า (Sky-Drop)", "en": "🪂 Sky-Drop Glider Entry"},
	"atmosphere_lbl": {"th": "บรรยากาศ:", "en": "Atmosphere:"},
	"pace_lbl": {"th": "จังหวะเกม (Pace):", "en": "Match Pace:"},
	"bots_lbl": {"th": "จำนวนบอทในเกาะ:", "en": "Island Bot Count:"},
	"bot_diff_lbl": {"th": "ระดับความเก่งบอท AI:", "en": "Bot AI Difficulty:"},
	"duo_bot_chk": {"th": "🤝 เปิดบอทคู่หู (Duo Bot Partner)", "en": "🤝 Enable Duo Bot Partner"},
	"partner_lbl": {"th": "คู่หู:", "en": "Partner:"},
	"stage_attack_btn": {"th": "⚔️ ท่าโจมตี", "en": "⚔️ Attack Pose"},
	"stage_chicken_btn": {"th": "ดูน้องไก่สีฟ้า", "en": "View Chicken"},
	"stage_hero_btn": {"th": "กลับไปดูฮีโร่", "en": "View Hero"},
	"stage_random_btn": {"th": "สุ่มลุค 🎲", "en": "Randomize 🎲"},
	"open_locker_btn": {"th": "✨ แต่งชุด ทรงผม ปีก & น้องไก่สีฟ้า (เปิด Locker)", "en": "✨ Customize Outfits, Hair, Wings & Chicken (Locker)"},
	"play_cta_solo": {"th": "⚔️  เริ่มเกม (BATTLE ROYALE)", "en": "⚔️  PLAY BATTLE ROYALE"},
	"play_cta_blitz": {"th": "⚡  เริ่มเกม (BLITZ ROYALE)", "en": "⚡  PLAY BLITZ ROYALE"},
	"play_cta_duo": {"th": "🤝  เริ่มเกม (DUO + BOT)", "en": "🤝  PLAY DUO + BOT"},
	"play_cta_explore": {"th": "🌿  เริ่มชมเกาะ (COZY TOUR)", "en": "🌿  START COZY TOUR"},
	"play_cta_duel": {"th": "⚔️  เริ่มดวล 1v1 (DUEL Bo3)", "en": "⚔️  START 1v1 DUEL"},
	# Locker Tab
	"locker_hdr": {"th": "✨ ห้องแต่งตัว (Ghibli Atelier 2.0)", "en": "✨ Wardrobe Studio (Ghibli Atelier 2.0)"},
	"locker_items_fmt": {"th": "%d ชิ้น", "en": "%d Items"},
	"locker_presets_lbl": {"th": "⭐ ลุค (8):", "en": "⭐ Looks (8):"},
	"locker_save_btn": {"th": "💾 บันทึก", "en": "💾 Save"},
	"locker_equip_btn": {"th": "✨ ใส่", "en": "✨ Equip"},
	"locker_rename_btn": {"th": "✏️ เปลี่ยนชื่อ", "en": "✏️ Rename"},
	"locker_rename_ph": {"th": "ตั้งชื่อลุค (เช่น นักบินสายลม)...", "en": "Name preset (e.g. Sky Pilot)..."},
	"locker_themes_fmt": {"th": "🎬 เซตธีม Ghibli (%d เซต) — แต่งครบทั้งตัว + ไก่ + ม้าในคลิกเดียว!", "en": "🎬 Ghibli Theme Sets (%d Sets) — 1-Click Hero + Chicken + Steed!"},
	"locker_search_ph": {"th": "🔍 ค้นหาชื่อชุด ทรงผม หมวก น้องไก่ หรือม้า...", "en": "🔍 Search outfits, hair, hats, chickens, mounts..."},
	"locker_fav_btn": {"th": "★ ที่ชอบ", "en": "★ Favorites"},
	"locker_fav_on": {"th": "★ ที่ชอบ: เปิด", "en": "★ Favs: ON"},
	"locker_cat_outfit": {"th": "👗 ชุดฮีโร่", "en": "👗 Outfits"},
	"locker_cat_hair": {"th": "💇 ทรงผม", "en": "💇 Hair"},
	"locker_cat_back": {"th": "🪽 ปีก/หลัง", "en": "🪽 Back"},
	"locker_cat_head": {"th": "🎩 หมวกฮีโร่", "en": "🎩 Hats"},
	"locker_cat_skin": {"th": "🎨 สีชุด", "en": "🎨 Colors"},
	"locker_cat_chicken": {"th": "🐥 น้องไก่", "en": "🐥 Chicken"},
	"locker_cat_mount": {"th": "🐴 ม้าศึก", "en": "🐴 Mount"},
	"locker_cat_emote": {"th": "💃 ท่า & ลุค", "en": "💃 Emotes"},
	"locker_chip_all": {"th": "ทั้งหมด", "en": "All"},
	"locker_chip_cute": {"th": "🎀 น่ารัก", "en": "🎀 Cute"},
	"locker_chip_cool": {"th": "✨ เท่-ยูนิเซ็กส์", "en": "✨ Unisex"},
	"locker_chip_equipped": {"th": "สวมอยู่", "en": "Equipped"},
	"locker_chip_arm_waist": {"th": "แขน/เอว", "en": "Arm/Waist"},
	"locker_chip_wings_back": {"th": "ปีก/หลัง", "en": "Wings/Back"},
	"locker_chip_ghibli": {"th": "ธีม Ghibli", "en": "Ghibli"},
	"locker_rand_btn": {"th": "🎲 สุ่มลุค", "en": "🎲 Random"},
	"locker_view_chicken": {"th": "🐥 ดูน้องไก่", "en": "🐥 Chicken"},
	"locker_view_mount": {"th": "🐴 ดูม้าศึก", "en": "🐴 Mount"},
	"locker_empty_hdr": {"th": "🔎 ยังไม่มีไอเทมที่ตรงกับตัวกรองตอนนี้", "en": "🔎 No items match the active filter"},
	"locker_empty_reset": {"th": "🔓 แสดงไอเทมทั้งหมด (ปิดตัวกรอง)", "en": "🔓 Show All Items (Clear Filters)"},
	"locker_skin_hdr": {"th": "🎨 ย้อมสีชุดตัวละคร — คลิกหรือเอาเมาส์ชี้เพื่อลองสีสดๆ", "en": "🎨 Hero Outfit Tint — Hover or click to preview live"},
	"locker_skin_orig": {"th": "✨ สีต้นฉบับชุด (Original)", "en": "✨ Original Outfit Palette"},
	"locker_emote_hdr": {"th": "💃 ทดลองท่าทางฮีโร่ & น้องไก่ (Emote Studio)", "en": "💃 Hero & Chicken Emote Studio"},
	# LAN 2P Tab
	"lan_hdr": {"th": "🌐 เล่น 2 คนผ่าน LAN / Wi-Fi (Duo Co-op & 1v1 Duel)", "en": "🌐 2-Player LAN / Wi-Fi (Duo Co-op & 1v1 Duel)"},
	"lan_tab_hdr": {"th": "🌐 เล่น 2 คนกับเพื่อน (LAN / Wi-Fi / Radmin VPN)", "en": "🌐 Play 2P with a Friend (LAN / Wi-Fi / Radmin VPN)"},
	"lan_host_btn": {"th": "🏰 สร้างห้อง (Host)", "en": "🏰 Host Room"},
	"lan_join_btn": {"th": "🔗 เข้าห้อง (Join)", "en": "🔗 Join Room"},
	"lan_ip_info_fmt": {"th": "IP ห้องของคุณ: %s (Port: %d)\nให้เครื่องเพื่อนพิมพ์ IP นี้แล้วกด Join (หรือสแกน LAN อัตโนมัติ)", "en": "Your Room IP: %s (Port: %d)\nShare this IP with your partner, or let them auto-discover on LAN"},
	"lan_copy_ip_btn": {"th": "📋 คัดลอก IP", "en": "📋 Copy IP"},
	"lan_start_duo_btn": {"th": "⚔️ เริ่ม Duo Co-op (ทีมเดียวกันสู้บอท)", "en": "⚔️ Start Duo Co-op (Team vs Bots)"},
	"lan_start_cozy_btn": {"th": "🌿 เริ่ม Cozy Tour (2P เดินชมเกาะชิลล์ๆ)", "en": "🌿 Start Cozy Tour (2P Scenic Roam)"},
	"lan_start_duel_btn": {"th": "🔥 เริ่ม 1v1 Duel (Best of 3 ดวลกันเอง!)", "en": "🔥 Start 1v1 Duel (Best of 3!)"},
	"lan_ip_placeholder": {"th": "เช่น 192.168.1.15", "en": "e.g. 192.168.1.15"},
	"lan_connect_btn": {"th": "เชื่อมต่อ", "en": "Connect"},
	"lan_not_in_room": {"th": "⏳ ยังไม่ได้เข้าห้อง LAN (กด สร้างห้อง หรือ เข้าห้อง)", "en": "⏳ Not in a LAN room yet (click Host or Join)"},
	"lan_roster_empty": {"th": "ผู้เล่นในห้อง (0 คน): ยังไม่มีผู้เล่นเชื่อมต่อ", "en": "Players in Room (0): No players connected"},
	"lan_roster_fmt": {"th": "ผู้เล่นในห้อง (%d คน):\n%s", "en": "Players in Room (%d):\n%s"},
	"lan_ping_hdr": {"th": "📡 สัญญาณ LAN:", "en": "📡 LAN Signal:"},
	"lan_ping_host": {"th": "🟢 โฮสต์ (0ms)", "en": "🟢 Host (0ms)"},
	"lan_ping_exc_fmt": {"th": "🟢 ดีเยี่ยม (%dms)", "en": "🟢 Excellent (%dms)"},
	"lan_ping_good_fmt": {"th": "🟡 ปานกลาง (%dms)", "en": "🟡 Good (%dms)"},
	"lan_ping_poor_fmt": {"th": "🔴 ช้า (%dms)", "en": "🔴 Poor (%dms)"},
	"lan_ready_btn": {"th": "✅ พร้อมลุย! (Ready)", "en": "✅ Ready Up!"},
	"lan_ready_btn_on": {"th": "✅ พร้อมลุยแล้ว! (Ready ✓)", "en": "✅ Ready! (✓)"},
	"lan_ready_empty": {"th": "⏳ ยังไม่มีผู้เล่นในห้อง LAN (กด สร้างห้อง หรือ เข้าห้อง)", "en": "⏳ No players in LAN room (click Host or Join)"},
	"lan_ready_state_yes": {"th": "พร้อมลุย!", "en": "Ready!"},
	"lan_ready_state_no": {"th": "รอพร้อม", "en": "Waiting"},
	"lan_ready_all_fmt": {"th": "🎉 ทุกคนพร้อมลุย! (%d/%d)", "en": "🎉 Everyone is Ready! (%d/%d)"},
	"lan_ready_cnt_fmt": {"th": "ความพร้อมในห้อง (%d/%d):", "en": "Room Ready Check (%d/%d):"},
	"lan_badge_all_ready_fmt": {"th": "🎉 ทุกคนพร้อมลุย! (%d คน) — เลือกโหมดเริ่มเกมได้เลย", "en": "🎉 Everyone Ready! (%d) — Pick a mode to start"},
	"lan_badge_wait_ready_fmt": {"th": "⏳ ครบ %d คนแล้ว — รอทุกคนกดปุ่ม Ready!", "en": "⏳ %d players joined — waiting for everyone to Ready Up!"},
	"lan_badge_wait_peer_fmt": {"th": "⏳ รอเพื่อนเข้าห้อง (%d/2) — หรือกดเริ่ม Duo Co-op + บอทได้ทันที", "en": "⏳ Waiting for partner (%d/2) — or launch Duo Co-op + Bot now"},
	"lan_gender_f": {"th": "หญิง", "en": "F"},
	"lan_gender_m": {"th": "ชาย", "en": "M"},
	"lan_leave_btn": {"th": "🚪 ออกจากห้อง", "en": "🚪 Leave Room"},
	"lan_scan_btn": {"th": "🔍 ค้นหาห้อง LAN อัตโนมัติ", "en": "🔍 Auto-Discover LAN Rooms"},
	"lan_scan_stop_btn": {"th": "⏹️ หยุดค้นหาห้อง LAN (กำลังสแกน...)", "en": "⏹️ Stop LAN Scan (Scanning...)"},
	"lan_scan_hint": {"th": "กดค้นหาเพื่อสแกนหาห้องเพื่อนใน Wi-Fi / LAN เดียวกันอัตโนมัติ (คลิกห้องเพื่อเข้าร่วมทันที)", "en": "Scan local Wi-Fi/LAN for friends' rooms automatically (click a room to join)."},
	"lan_scan_active": {"th": "📡 กำลังค้นหาห้อง LAN บนเครือข่ายเดียวกัน...", "en": "📡 Scanning local network for LAN rooms..."},
	"lan_scan_empty_active": {"th": "📡 กำลังสแกนหาห้อง LAN... (ให้เครื่องโฮสต์กด 'สร้างห้อง (Host)' ก่อน)", "en": "📡 Scanning for LAN rooms... (Ask the host to click 'Host Room' first)"},
	"lan_scan_empty_idle": {"th": "ยังไม่พบห้อง LAN — กดค้นหา หรือกรอก IP เครื่องโฮสต์โดยตรง", "en": "No LAN rooms found — click Scan or enter the host IP directly"},
	"lan_scan_found_fmt": {"th": "✅ พบ %d ห้อง LAN — คลิกเพื่อกรอก IP และเข้าร่วมทันที!", "en": "✅ Found %d LAN room(s) — click to join immediately!"},
	"lan_host_btn_fmt": {"th": "🏰 %s (%s:%d) • %s • %d คน — คลิกเข้าร่วม!", "en": "🏰 %s (%s:%d) • %s • %dP — Click to Join!"},
	"lan_status_left": {"th": "🚪 ออกจากห้อง LAN เรียบร้อยแล้ว", "en": "🚪 Left LAN room"},
	"lan_status_duel_need2": {"th": "⚠️ โหมด 1v1 LAN ต้องมีผู้เล่นอย่างน้อย 2 คน! (ถ้าเล่นคนเดียว กดปุ่ม 'ดวล 1v1 vs Rival Bot' ในแท็บ เล่นเกม)", "en": "⚠️ 1v1 LAN Duel needs at least 2 players! (For solo, use '1v1 Rival Duel' on the Play tab)"},
	"lan_status_duel_max2": {"th": "⚠️ โหมด 1v1 LAN รองรับเฉพาะผู้เล่น 2 คนพอดี! (มีมากกว่า 2 คน ให้เลือก Duo Co-op หรือ 2v2 LAN)", "en": "⚠️ 1v1 LAN Duel requires exactly 2 players! (With 3–4 players, pick Duo Co-op or 2v2 LAN)"},
	"lan_status_unready_fmt": {"th": "⚠️ ผู้เล่นยังไม่กด Ready: %s — กดปุ่มเริ่มอีกครั้งภายใน 6 วิเพื่อบังคับเริ่ม!", "en": "⚠️ Not ready yet: %s — click Start again within 6s to force start!"},
	"lan_copied_ip_fmt": {"th": "📋 คัดลอก IP: %s แล้ว!", "en": "📋 Copied IP: %s!"},
	"lan_status_host_err_fmt": {"th": "เปิดห้องไม่สำเร็จ (Error %d)", "en": "Failed to host room (Error %d)"},
	"lan_status_host_ok": {"th": "เปิดห้องแล้ว! รอเพื่อนกดเข้ามา...", "en": "Room hosted! Waiting for your partner to join..."},
	"lan_status_ip_empty": {"th": "⚠️ กรุณากรอก IP ของเครื่องโฮสต์ หรือเลือกห้องที่พบด้านล่าง", "en": "⚠️ Enter the host's IP address or pick a discovered room below"},
	"lan_status_join_err_fmt": {"th": "เชื่อมต่อไม่สำเร็จ (Error %d)", "en": "Connection failed (Error %d)"},
	"lan_status_connecting_fmt": {"th": "กำลังเชื่อมต่อไปยัง %s ...", "en": "Connecting to %s ..."},
	"lan_status_connected": {"th": "เชื่อมต่อเข้าห้องสำเร็จ! กด Ready เพื่อแจ้งโฮสต์...", "en": "Connected to room! Click Ready to notify the host..."},
	"lan_conn_failed": {"th": "ไม่สามารถเชื่อมต่อโฮสต์ได้ (ตรวจสอบ IP / Firewall / Port 7777)", "en": "Could not connect to host (check IP / Firewall / UDP Port 7777)"},
	"lan_host_disconnected_notice": {"th": "📡 โฮสต์หลุดการเชื่อมต่อหรือปิดห้องแล้ว — ระบบพากลับสู่หน้าหลักเรียบร้อย", "en": "📡 Host disconnected or closed the room — returned to Main Menu."},
	"lan_disconnect_title": {"th": "📡 ขาดการเชื่อมต่อจากโฮสต์ LAN", "en": "📡 LAN Host Disconnected"},
	"lan_disconnect_ok": {"th": "✓ รับทราบ", "en": "✓ Got it"},
	# 15-Second Quick Guide Popup
	"guide_15s_title": {"th": "🧭 คู่มือเล่นเป็นใน 15 วินาที", "en": "🧭 Learn to Play in 15 Seconds"},
	"guide_15s_step1": {"th": "1️⃣ เก็บ & ย่อย: กด [E] เปิดหีบ/เก็บของ • กด [X] ย่อยของเป็น Shards", "en": "1️⃣ Loot & Disenchant: Press [E] to open chests/loot • [X] turns gear into Shards"},
	"guide_15s_step2": {"th": "2️⃣ หลอมที่เตา Forge: หลอมอาวุธตำนาน/คัมภีร์วิญญาณ • กด [G] ปักหมุด/ขอแบ่งยา", "en": "2️⃣ Craft at a Forge: Forge Legendary gear & Spirit Scrolls • [G] opens Ping Wheel"},
	"guide_15s_step3": {"th": "3️⃣ กฎไก่ 3 ชีวิต: HP หมดจะเป็นไก่ — หนีรอด 12 วิ คืนร่างคน! (เป็นไก่ได้สูงสุด 3 ครั้ง)", "en": "3️⃣ 3-Life Chicken Rule: Hit 0 HP to become a chicken — survive 12s to revive! (Max 3 times)"},
	"guide_15s_ok": {"th": "✓ เข้าใจแล้ว! พร้อมลุย", "en": "✓ Got it! Let's Play"},
	# Career Tab
	"career_title": {"th": "🏆 สถิติตลอดกาล, 40 เป้าหมาย & ประวัติ 25 แมตช์", "en": "🏆 Career Stats, 40 Milestones & 25-Match Log"},
	"career_xp_fmt": {"th": "%d / %d XP สู่ระดับถัดไป (แฟชั่นครบ %d ชิ้นปลดล็อกฟรีตั้งแต่เริ่ม!)", "en": "%d / %d XP to next level (All %d cosmetics unlocked free from day 1!)"},
	"career_titles_hdr": {"th": "🏅 ฉายาเกียรติยศ (Prestige Titles — แสดงใต้ชื่อใน Lobby & โพเดียมชัยชนะ)", "en": "🏅 Prestige Title (Shown in Lobby & Victory Podium)"},
	"career_titles_unlocked_fmt": {"th": "ปลดล็อกแล้ว %d / %d ฉายา • เปลี่ยนได้ทันทีจากเมนูด้านบน", "en": "Unlocked %d / %d Titles • Switch anytime via dropdown above"},
	"career_mastery_hdr": {"th": "⚔️ ความชำนาญ 4 คลาส & สถิติแยกคลาส (Mastery Lv.1–10)", "en": "⚔️ 4-Class Mastery & Per-Class Stats (Lv.1–10)"},
	"career_stat_wins": {"th": "🏆 ชนะ / แมตช์", "en": "🏆 Wins / Matches"},
	"career_stat_kills": {"th": "⚔️ สังหารรวม", "en": "⚔️ Total Kills"},
	"career_stat_assists": {"th": "🤝 ช่วยเหลือคู่หู", "en": "🤝 Duo Assists"},
	"career_stat_dmg": {"th": "💥 ดาเมจสูงสุด", "en": "💥 Best Damage"},
	"career_boss_hdr": {"th": "👑 ทำเนียบ 5 บอสธาตุแห่งเกาะ (5-Boss Pantheon Codex)", "en": "👑 5-Boss Elemental Pantheon Codex"},
	"career_boss_sub_fmt": {"th": "ปราบแล้ว %d / 5 บอส • พิชิตครบ 5 ธาตุเพื่อเกียรติยศ!", "en": "Defeated %d / 5 Bosses • Conquer all 5 elements for prestige!"},
	"career_codex_hdr": {"th": "📜 คลังอาวุธตำนานระดับ 4 (Mythic Forged Codex)", "en": "📜 Tier 4 Mythic Forged Codex"},
	"career_history_fmt": {"th": "🕒 ประวัติแมตช์ล่าสุด (Recent %d Matches)", "en": "🕒 Recent Match History (Last %d)"},
	"career_goto_settings": {"th": "⚙️ ไปหน้าตั้งค่าเมาส์ / เสียง / การเข้าถึง", "en": "⚙️ Open Controls, Audio & Accessibility Settings"},
	# Settings & Accessibility Tab
	"settings_title": {"th": "⚙️ ตั้งค่าระบบ, เสียง, กราฟิก & การเข้าถึง", "en": "⚙️ Audio, Graphics, Controls & Accessibility"},
	"settings_controls_hdr": {"th": "🖱️ การควบคุมเมาส์ (Controls)", "en": "🖱️ Mouse Controls"},
	"settings_mouse_sens": {"th": "ความไวเมาส์:", "en": "Mouse Sens:"},
	"settings_sens_hint": {"th": "ปรับได้ 0.33x – 2.50x (ค่าเริ่มต้น 1.00x) • ปรับในเมนูพักเกม [ESC] ได้ด้วย", "en": "Range 0.33x – 2.50x (default 1.00x) • Also adjustable in [ESC] Pause Menu"},
	"settings_qol_hdr": {"th": "🎯 เป้าเล็ง & การเล่น (Crosshair & Gameplay QoL)", "en": "🎯 Crosshair & Gameplay QoL"},
	"settings_xhair_style": {"th": "สไตล์เป้า:", "en": "Reticle:"},
	"settings_xhair_color": {"th": "สีเป้า:", "en": "Color:"},
	"settings_fov": {"th": "มุมมอง (FOV):", "en": "Field of View:"},
	"settings_dmg_scale": {"th": "ขนาดเลข DMG:", "en": "DMG Numbers:"},
	"settings_ui_scale": {"th": "ขนาด UI (Scale):", "en": "UI Scale:"},
	"settings_auto_pickup": {"th": "เก็บของอัตโนมัติ (Auto-Pickup)", "en": "Auto-Pickup Loot"},
	"settings_invert_y": {"th": "กลับแกน Y (Invert Y)", "en": "Invert Y-Axis"},
	"settings_perf_hud": {"th": "แสดง FPS & Perf HUD", "en": "Show FPS & Perf HUD"},
	"settings_hud_minimal": {"th": "HUD แบบเรียบง่าย", "en": "Minimal HUD"},
	"settings_reset_qol": {"th": "↺ รีเซ็ตค่าเกมเพลย์", "en": "↺ Reset Gameplay"},
	"settings_accessibility": {"th": "♿ การเข้าถึง, ภาษา & ปุ่มลัด (Accessibility)", "en": "♿ Accessibility, Language & Keybinds"},
	"cb_label": {"th": "โหมดสีถนอมสายตา:", "en": "Colorblind Palette:"},
	"lang_label": {"th": "ภาษาหน้าจอหลัก:", "en": "Core UI Language:"},
	"keybind_header": {"th": "⌨️ ปรับแต่งปุ่มควบคุม (Keybind Remapper)", "en": "⌨️ Interactive Keybind Remapper"},
	"keybind_reset": {"th": "↺ รีเซ็ตปุ่มเริ่มต้น", "en": "↺ Reset Default Keys"},
	"keybind_press_any": {"th": "กดปุ่มใหม่...", "en": "Press any key..."},
	"keybind_swapped_fmt": {"th": "⇄ สลับกับ %s อัตโนมัติ!", "en": "⇄ Swapped w/ %s"},
	"forge_rec_starforge_awaken_title": {"th": "ปลุกพลังอาวุธดารา (Starforged)", "en": "Starforged Ascension"},
	"settings_audio": {"th": "🔊 ตั้งค่าเสียง (Audio)", "en": "🔊 Audio Settings"},
	"settings_master_vol": {"th": "เสียงรวม (Master):", "en": "Master Volume:"},
	"settings_sfx_vol": {"th": "เสียงเอฟเฟกต์ (SFX):", "en": "SFX Volume:"},
	"settings_bgm_vol": {"th": "ดนตรี Ghibli (BGM):", "en": "Ghibli Music:"},
	"settings_audio_dev": {"th": "อุปกรณ์เสียงออก:", "en": "Output Device:"},
	"settings_test_sound": {"th": "🔔 ทดสอบเสียง (Test Sound)", "en": "🔔 Test Audio Output"},
	"settings_gfx_hdr": {"th": "✨ กราฟิก & แสงเงา (Graphics)", "en": "✨ Graphics & Lighting"},
	"settings_bloom": {"th": "✨ Bloom แสงฟุ้ง", "en": "✨ Ghibli Bloom"},
	"settings_shadow": {"th": "เงา:", "en": "Shadows:"},
	# Forge UI (Tab 1 & Tab 2)
	"forge_title": {"th": "REALM FORGE", "en": "REALM FORGE"},
	"forge_sub_hdr": {"th": "เตาหลอมช่างตีเหล็ก — กด [1–9] หลอมด่วน • [Tab] สลับแท็บ • [Space] หลอมแนะนำ • [E/ESC] ปิด", "en": "Blacksmith Forge — [1–9] Quick Craft • [Tab] Switch Tab • [Space] Smart Craft • [E/ESC] Close"},
	"forge_shards_fmt": {"th": "%d Shards", "en": "%d Shards"},
	"forge_tab_core": {"th": "⚒️ หลอมหลัก [1–5]", "en": "⚒️ Core Craft [1–5]"},
	"forge_tab_scrolls": {"th": "📜 คัมภีร์วิญญาณ & Endgame Sinks", "en": "📜 Spirit Scrolls & Sinks"},
	"forge_close": {"th": "✕ ปิดเตาหลอม [Esc]", "en": "✕ Close Forge [Esc]"},
	"forge_recommended": {"th": "⭐ แนะนำ", "en": "⭐ BEST"},
	"forge_status_idle": {"th": "กด [1–9] เลือกสูตรหลอมทันที • [Space] หลอมแนะนำ • [E]/[ESC] ปิด", "en": "Press [1–9] to forge immediately • [Space] Smart Craft • [E]/[ESC] Close"},
	"forge_status_forging_fmt": {"th": "🔥 กำลังหลอม: %s (%.0f%%) — เสาลำแสงควันกำลังลอยขึ้นฟ้า!", "en": "🔥 Forging: %s (%.0f%%) — Chimney smoke plume active!"},
	"forge_disenchant_hint": {"th": "💡 กด [X] ย่อยไอเทมบนพื้นเป็น Shards (25–55/ชิ้น) • เมื่อเริ่มหลอมหน้าต่างจะปิดอัตโนมัติเพื่อให้คุ้มกันเตาได้ทันที!", "en": "💡 Press [X] to disenchant floor loot into Shards (25–55 each) • Window auto-closes so you can guard the Forge!"},
	"forge_stoke_hint": {"th": "💡 กด [E] ซ้ำที่เตาหลอมระหว่างหลอมเพื่อเร่งไฟ (-2.0 วิ • 1 ครั้ง/รอบ)", "en": "💡 Press [E] on an active Forge to stoke the bellows (-2.0s craft time • once per craft)"},
	"forge_quick_forging": {"th": "🔥 กำลังหลอมไอเทม...", "en": "🔥 Forge In Progress..."},
	"forge_quick_insufficient": {"th": "⚡ Shards ไม่พอสำหรับหลอมด่วน", "en": "⚡ Not Enough Shards for Quick-Craft"},
	"forge_quick_fmt": {"th": "⚡ หลอมด่วน: %s (%d Shards) [Space]", "en": "⚡ Quick-Craft: %s (%d Shards) [Space]"},
	"forge_scrolls_hdr_fmt": {"th": "📜 คัมภีร์มนตราวิญญาณ Ghibli (Spirit Scrolls • 40 Shards • %s) — คัมภีร์ที่เข้าชุดกับคลาส/รูนจะขึ้นป้าย ✨ Harmony Match", "en": "📜 Ghibli Spirit Scrolls (40 Shards • %s) — Matching scrolls gain ✨ Harmony Match bonus!"},
	"forge_harmony_match": {"th": "✨ Harmony Match", "en": "✨ Harmony Match"},
	"forge_harmony_summary_fmt": {"th": "คลาส: %s • รูนปัจจุบัน: %s • พบคัมภีร์ ✨ Harmony Match %d สูตร!", "en": "Class: %s • Active Rune: %s • %d ✨ Harmony Match scroll(s) found!"},
	"forge_no_rune": {"th": "ยังไม่มีรูน", "en": "None"},
	"forge_sinks_hdr": {"th": "💎 ENDGAME SHARD SINKS (หลอมซ้ำได้ท้ายเกม • ใช้ได้ทั้งเตาหลักและทั่งหลอมพกพา [B ค้าง])", "en": "💎 ENDGAME SHARD SINKS (Repeatable late-game • Works at Forge & Portable Anvil [Hold B])"},
	"forge_equipped": {"th": "✓ กำลังใช้งานอยู่", "en": "✓ Equipped"},
	"forge_rec_weapon_title": {"th": "อาวุธตำนาน", "en": "Legendary Weapon"},
	"forge_rec_ability_title": {"th": "รูนสกิลตำนาน", "en": "Legendary Ability Rune"},
	"forge_rec_potions_title": {"th": "ชุดยาฟื้นฟู x2", "en": "Potion Bundle (2+2)"},
	"forge_rec_potions_desc": {"th": "ปรุงยา HP x2 และยาเกราะ x2 (พกสูงสุดอย่างละ 5 • เก็บเข้ากระเป๋าอัตโนมัติ)", "en": "Brew 2× Health & 2× Armor Potions (cap 5 each • auto-stashed)"},
	"forge_rec_resurrect_title": {"th": "ชุบชีวิตคู่หู", "en": "Resurrect Partner"},
	"forge_rec_resurrect_solo": {"th": "เปิดใช้งานเมื่อมีคู่หู (Duo Co-op / Duo Bot)", "en": "Available in Duo Co-op or Duo Bot mode"},
	"forge_rec_resurrect_dead": {"th": "คู่หูถูกกำจัด! กดเพื่อชุบชีวิตกลับมาทันที", "en": "Partner eliminated! Forge now to bring them back"},
	"forge_rec_resurrect_alive": {"th": "คู่หูของคุณยังมีชีวิตอยู่ (พร้อมใช้เมื่อคู่หูพลาดท่า)", "en": "Your partner is alive (ready if they fall)"},
	"forge_rec_starforge_title": {"th": "[5] ✨ ปลุกพลังอาวุธดารา ★ Starforged (110 Shards)", "en": "[5] ✨ Starforged Ascension ★ (110 Shards)"},
	"forge_rec_starforge_done": {"th": "ปลุกพลังแล้ว ★", "en": "Awakened ★"},
	"forge_rec_starforge_done_desc": {"th": "ปลุกพลังแล้ว ★ — อาวุธดารา +6% DMG & ยิงไวขึ้น 6% เปิดใช้งานถาวร!", "en": "Awakened ★ — Starforged +6% DMG & +6% Fire Rate permanently active!"},
	"forge_rec_starforge_need": {"th": "ต้องถืออาวุธตำนาน Tier 4 ก่อน", "en": "Requires Tier 4 Weapon"},
	"forge_rec_starforge_need_desc": {"th": "ต้องถืออาวุธตำนาน Tier 4 ก่อน — หลอมอาวุธระดับตำนาน (★x4) เพื่อปลดล็อกการปลุกพลังดารา!", "en": "Requires a Tier 4 Legendary Weapon first — forge your Mythic weapon to unlock Starforged!"},
	"forge_rec_starforge_ready": {"th": "✨ พร้อมปลุกพลัง! อัปเกรดอาวุธ Tier 4 เป็น ★ STARFORGED (+6% DMG • ยิงไว 6% • +35% Overcharge)", "en": "✨ Ready! Ascend Tier 4 Weapon to ★ STARFORGED (+6% DMG • +6% Fire Rate • +35% Overcharge)"},
	"forge_sink_overclock_title": {"th": "💠 รีโรล/โอเวอร์คล็อกรูน", "en": "💠 Rune Overclock"},
	"forge_sink_overclock_desc": {"th": "รีเซ็ต CD รูนทันที • เปลี่ยนรูนใหม่ • +20% พลังรูน", "en": "Reset Rune CD • Reroll Rune • +20% Rune Power"},
	"forge_sink_ward_title": {"th": "🛡️ น้ำยาต้านพายุ", "en": "🛡️ Storm-Ward Elixir"},
	"forge_sink_ward_desc": {"th": "-40% ดาเมจพายุ 12 วิ • +200 โล่เสริม Overshield", "en": "-40% Storm DMG for 12s • +200 Overshield"},
	"forge_sink_ascend_title": {"th": "✨ ยกระดับคัมภีร์", "en": "✨ Scroll Ascension"},
	"forge_sink_ascend_desc": {"th": "+10% พลังคัมภีร์ & Harmony ต่อขั้น (สูงสุด Lv.3)", "en": "+10% Scroll & Harmony power per rank (max Lv.3)"},
	# Primary HUD, Contracts, Pause Menu, Quick-Help, Map & Result Summary
	"hud_alive": {"th": "รอดชีวิต", "en": "Alive"},
	"hud_kills": {"th": "สังหาร", "en": "Kills"},
	"hud_shards": {"th": "เศษผลึก", "en": "SHARDS"},
	"hud_armor": {"th": "เกราะ", "en": "ARMOR"},
	"hud_hp": {"th": "พลังชีวิต", "en": "HEALTH"},
	"hud_phase_fmt": {"th": "🌀 เฟส %d • %ds", "en": "🌀 Phase %d • %ds"},
	"hud_phase_shrink_fmt": {"th": "⚡ เฟส %d กำลังบีบ!", "en": "⚡ Phase %d Closing!"},
	"hud_cozy_mode": {"th": "🌿 Cozy Tour • อิสระ", "en": "🌿 Cozy Tour • Free Roam"},
	"hud_potion_hp": {"th": "ยา HP", "en": "HP Pot"},
	"hud_potion_armor": {"th": "ยาเกราะ", "en": "Arm Pot"},
	"hud_campfire": {"th": "กองไฟฟื้นฟู", "en": "Campfire"},
	"hud_campfire_free_fmt": {"th": "ฟรี x%d | ⚒️85", "en": "Free x%d | ⚒️85"},
	"hud_help_hint_fmt": {"th": "[%s] ปักหมุด • [%s] คู่มือปุ่ม", "en": "[%s] Ping • [%s] Controls"},
	"hud_map_hint_fmt": {"th": "[%s] แผนที่", "en": "[%s] Map"},
	"hud_in_zone": {"th": "✓ ในวง", "en": "✓ Safe"},
	"hud_free_roam": {"th": "🌿 อิสระ", "en": "🌿 Cozy"},
	"hud_storm_warn": {"th": "อยู่ในเขตหมอกเวทมนตร์! รีบวิ่งเข้าวงปลอดภัย!", "en": "OUTSIDE SAFE ZONE! Move inside the safe ring!"},
	"hud_overcharge_ready_fmt": {"th": "%s [%s] พร้อมใช้ท่าไม้ตาย: %s!", "en": "%s [%s] OVERCHARGE READY: %s!"},
	"hud_overcharge_pct_fmt": {"th": "%s [%s] %s • %d%%", "en": "%s [%s] %s • %d%%"},
	"hud_skill_mount": {"th": "ขี่ม้า", "en": "Mount"},
	"hud_skill_riding": {"th": "กำลังขี่", "en": "Riding"},
	"hud_skill_mount_cd_fmt": {"th": "รอ %.1fs", "en": "CD %.1fs"},
	"hud_skill_ping": {"th": "ปักหมุด", "en": "Ping"},
	"hud_skill_rune_empty": {"th": "ว่าง (รูน)", "en": "No Rune"},
	"hud_contract_com": {"th": "[COM]", "en": "[COM]"},
	"hud_contract_wor": {"th": "[WOR]", "en": "[WOR]"},
	"hud_contract_mas": {"th": "[MAS]", "en": "[MAS]"},
	"hud_contract_hdr": {"th": "📜 สัญญาภารกิจ (3 สาย)", "en": "📜 Contracts (3 Tracks)"},
	"hud_contract_done": {"th": "สำเร็จ!", "en": "DONE!"},
	"hud_partner_prefix": {"th": "คู่หู:", "en": "Partner:"},
	"hud_partner_pot_ready_fmt": {"th": "🧪 ยาฉุกเฉิน [%s]: พร้อมช่วย!", "en": "🧪 Emergency Pot [%s]: Ready!"},
	"hud_top3_hdr": {"th": "🏆 TOP 3 สังหารสูงสุด", "en": "🏆 TOP 3 ELIMINATIONS"},
	"hud_map_hdr_fmt": {"th": "🗺️ แผนที่ยุทธวิธี — คลิกซ้าย: ปักหมุด • คลิกขวา: ลบหมุด ([%s] / [Tab] / [ESC] ปิด)", "en": "🗺️ Tactical Island Map — LMB: Smart Ping • RMB: Clear Ping ([%s] / [Tab] / [ESC] Close)"},
	"hud_map_presets_hdr": {"th": "🔍 ชั้นข้อมูลแผนที่ (3 Presets)", "en": "🔍 Map Layer Presets (3 Modes)"},
	"hud_map_preset_combat": {"th": "โหมด Combat Core: วงพายุ, เตา Forge, เสบียง, คู่หู & หมุดทีม", "en": "Combat Core: Storm ring, Forges, Supply Drops, Partner & Pings"},
	"hud_map_preset_bosses": {"th": "โหมด Bosses & Shrines: เพิ่มบอส 5 ตัว, ศาลเจ้า, ห้องนิรภัย & หอสายลม", "en": "Bosses & Shrines: Adds 5 World Bosses, Shrines, Vaults & Wind Towers"},
	"hud_map_preset_full": {"th": "โหมด Full World: แสดงครบทุกจุดชมวิว ตลาดค่ำ ท่าตกปลา & แลนด์มาร์ก", "en": "Full World: All scenic overlooks, Night Markets, Fishing & Landmarks"},
	"hud_map_biome_fmt": {"th": "🧭 สำรวจ 6 ไบโอม (%d/6)", "en": "🧭 Explore 6 Biomes (%d/6)"},
	"hud_map_legend_foot": {"th": "วางเมาส์บนหมุดเพื่อดูรายละเอียด • คลิกซ้าย: ปักหมุดอัตโนมัติ (เตา/บอส/รวมพล) • คลิกขวา: ลบหมุด", "en": "Hover any marker for distance & details • LMB: Smart Ping • RMB: Clear"},
	"hud_perk_draft_hdr": {"th": "🌟 เลือก Perk — กด [{perk_1}] [{perk_2}] [{perk_3}] (Alt+คลิก)", "en": "🌟 Draft Match Perk — Press [{perk_1}] [{perk_2}] [{perk_3}] (Alt+Click)"},
	"hud_sandbox_hdr": {"th": "🛠️ สนามซ้อม (Alt+คลิก)", "en": "🛠️ Practice Sandbox (Alt+Click)"},
	"hud_onboarding_hdr_fmt": {"th": "🧭 ภารกิจมือใหม่ (%d/5) • [%s] คู่มือปุ่ม", "en": "🧭 First-Match Guide (%d/5) • [%s] Controls"},
	"hud_pause_title": {"th": "⏸ หยุดเกมชั่วคราว (PAUSED)", "en": "⏸ GAME PAUSED"},
	"hud_pause_controls_tab": {"th": "⌨️ คู่มือปุ่ม", "en": "⌨️ Controls"},
	"hud_pause_a11y_tab": {"th": "♿ การเข้าถึง & ตั้งปุ่ม", "en": "♿ Accessibility & Keys"},
	"hud_pause_controls_hdr": {"th": "⌨️ คู่มือปุ่มควบคุม (ซิงค์จาก InputMap อัตโนมัติ)", "en": "⌨️ Live Controls Cheat-Sheet (Synced w/ InputMap)"},
	"hud_pause_a11y_hdr": {"th": "♿ ปรับโหมดสี, ภาษา & ปุ่มลัดได้ระหว่างเกม", "en": "♿ Live Colorblind, Language & Keybind Remapper"},
	"hud_pause_top3_hdr": {"th": "🏆 TOP 3 สังหารสูงสุด (รอบนี้)", "en": "🏆 TOP 3 ELIMINATIONS (MATCH)"},
	"hud_resume": {"th": "▶ เล่นต่อ (Resume)", "en": "▶ Resume Match"},
	"hud_return_lobby": {"th": "🏠 กลับหน้าล็อบบี้", "en": "🏠 Return to Lobby"},
	"hud_quick_help_hdr": {"th": "⌨️ คู่มือปุ่มควบคุมด่วน (ซิงค์จาก InputMap อัตโนมัติ)", "en": "⌨️ Quick Controls Reference (Live InputMap Sync)"},
	"hud_kb_grp_move": {"th": "🏃 การเคลื่อนที่ (Movement)", "en": "🏃 Movement"},
	"hud_kb_grp_combat": {"th": "⚔️ ต่อสู้ & สกิล (Combat)", "en": "⚔️ Combat & Skills"},
	"hud_kb_grp_forms": {"th": "🐥 โหมดไก่ & 🐴 ขี่ม้าแคระ", "en": "🐥 Chicken & 🐴 Mount"},
	"hud_kb_grp_items": {"th": "🔥 ไอเทมและเตาหลอม", "en": "🔥 Items & Forge"},
	"hud_kb_grp_team": {"th": "🗺️ ทีมและแผนที่", "en": "🗺️ Team & Map"},
	"result_victory": {"th": "👑 VICTORY ROYALE! คว้ามงกุฎสำเร็จ!", "en": "👑 VICTORY ROYALE!"},
	"result_eliminated": {"th": "🍗 จบการแข่งขัน (ELIMINATED)", "en": "🍗 MATCH COMPLETE (ELIMINATED)"},
	"result_play_again": {"th": "⚔️ เล่นอีกรอบ (Play Again)", "en": "⚔️ Play Again"},
	"result_podium_emote": {"th": "🎉 ฉลองท่าเต้น! (ลากหมุน 360°)", "en": "🎉 Celebrate Dance! (Drag 360°)"},
	"stamp_book_btn_fmt": {"th": "📖 สมุดตราประทับ (%d/14)", "en": "📖 Stamp Book (%d/14)"},
	"stamp_book_hdr_fmt": {"th": "📖 สมุดตราประทับนักสำรวจ Ghibli (%d / 14 แห่ง)", "en": "📖 Ghibli Explorer Stamp Book (%d / 14 POIs)"},
	"stamp_book_sub_open": {"th": "เยือนแลนด์มาร์กแสนอบอุ่นเพื่อประทับตราทอง • ครบ 14 แห่งรับ +250 XP & ฉายาพิเศษ", "en": "Visit cozy Ghibli landmarks to stamp your book • 14/14 awards +250 XP & Cartographer Title"},
	"stamp_book_sub_done": {"th": "👑 ครบทั้ง 14 แห่งแล้ว! ปลดล็อกฉายา นักวาดแผนที่ตราประทับ Ghibli เรียบร้อย", "en": "👑 All 14/14 Stamped! Unlocked Ghibli Stamp Cartographer Title"},
	"stamp_book_close": {"th": "🗺️ กลับหน้าแผนที่", "en": "🗺️ Back to Map"},
	"prestige_card_hdr": {"th": "👑 ระดับเกียรติยศ & สัญญาหมุนเวียน (Prestige & Daily/Weekly)", "en": "👑 Career Prestige Rank & Rotating Contracts"},
	"daily_contract_tag": {"th": "☀️ ภารกิจรายวัน", "en": "☀️ Daily Contract"},
	"weekly_contract_tag": {"th": "🌟 ภารกิจรายสัปดาห์", "en": "🌟 Weekly Contract"},
	"contract_claimed": {"th": "✓ สำเร็จแล้ว!", "en": "✓ Claimed!"}
}

var colorblind_mode: String = "normal"
var ui_language: String = "th"
var custom_keybinds: Dictionary = {} # action_name -> physical_keycode (int)
var last_keybind_swapped_action: String = ""
var progression_matches: int = 0
var progression_wins: int = 0
var progression_kills: int = 0
var progression_assists: int = 0
var progression_best_damage: int = 0
var solo_duo_partner: bool = false
var time_of_day: String = "morning" # "morning", "sunset", "twilight"
var bloom_enabled: bool = true
var shadow_quality: String = "high" # "low", "medium", "high"
const DEFAULT_MOUSE_SENSITIVITY: float = 0.0024
const MIN_MOUSE_SENSITIVITY: float = 0.0008
const MAX_MOUSE_SENSITIVITY: float = 0.0060
const DEFAULT_GAMEPAD_SENSITIVITY: float = 1.0
const MIN_GAMEPAD_SENSITIVITY: float = 0.30
const MAX_GAMEPAD_SENSITIVITY: float = 2.50
const DEFAULT_GAMEPAD_DEADZONE: float = 0.16
const MIN_GAMEPAD_DEADZONE: float = 0.08
const MAX_GAMEPAD_DEADZONE: float = 0.35
const GAMEPAD_GLYPH_STYLES := ["auto", "xbox", "playstation", "nintendo"]

const CROSSHAIR_STYLES := ["classic", "dot", "star", "cross"]
const CROSSHAIR_COLORS := {
	"cream": Color(0.985, 0.960, 0.895),
	"emerald": Color(0.32, 0.96, 0.62),
	"cyan": Color(0.34, 0.90, 1.0),
	"gold": Color(1.0, 0.84, 0.28),
	"coral": Color(1.0, 0.46, 0.42)
}
const MIN_BASE_FOV: float = 64.0
const MAX_BASE_FOV: float = 88.0
const DEFAULT_BASE_FOV: float = 72.0
const MIN_DMG_NUM_SCALE: float = 0.75
const MAX_DMG_NUM_SCALE: float = 1.40
const DEFAULT_DMG_NUM_SCALE: float = 1.0
const MIN_UI_SCALE: float = 1.0
const MAX_UI_SCALE: float = 1.25
const DEFAULT_UI_SCALE: float = 1.0

var master_volume: float = 1.0
var sfx_volume: float = 1.0
var music_volume: float = 0.85
var audio_output_device: String = "Default"
var mouse_sensitivity: float = DEFAULT_MOUSE_SENSITIVITY
var gamepad_sensitivity: float = DEFAULT_GAMEPAD_SENSITIVITY
var gamepad_deadzone: float = DEFAULT_GAMEPAD_DEADZONE
var gamepad_invert_y: bool = false
var gamepad_vibration: bool = true
var gamepad_glyph_style: String = "auto"
var active_input_device: String = "kbm" # "kbm" | "gamepad"
var last_joy_device_id: int = 0
var crosshair_style: String = "classic"
var crosshair_color_id: String = "cream"
var base_fov: float = DEFAULT_BASE_FOV
var invert_y: bool = false
var auto_pickup_enabled: bool = true
var show_perf_hud: bool = false
var hud_minimal: bool = true  # Minimal HUD: HP/Armor + skills + minimap, rest contextual (HudMinimalModeController)
var damage_number_scale: float = DEFAULT_DMG_NUM_SCALE
var ui_scale: float = DEFAULT_UI_SCALE
var screen_shake_scale: float = 1.0 # 0.0 = Reduce Motion (Off), 1.0 = Full
var preferred_drop_zone: String = "random"
var sky_drop_entry_enabled: bool = true
var career_matches: int = 0
var career_wins: int = 0
var career_kills: int = 0
var career_assists: int = 0
var career_best_damage: int = 0
var career_boss_kills: Dictionary = {"titan": 0, "forest_stag": 0, "magma_colossus": 0, "frost_wyrm": 0, "sun_sphinx": 0}
var career_history: Array[Dictionary] = [] # Last 25 matches [{win, cls, kills, assists, dmg, mode}]
var match_mode: String = "solo" # "solo", "duo_coop", "duel_1v1"
var match_pace: String = "standard" # "standard" (8-10 min), "blitz" (3 min), "explore" (Cozy Tour)
var active_realm_modifier: String = "classic" # Round 96: Curated Realm Match Modifiers (classic/sky_leap/turbo_forge/headhunter/golden_chicken/blizzard_hardcore)


func set_realm_modifier(mod_id: String, persist: bool = true) -> void:
	var clean_id: String = mod_id if RealmModifierService.is_valid(mod_id) else "classic"
	if active_realm_modifier == clean_id and not persist:
		return
	active_realm_modifier = clean_id
	if persist:
		save_settings()
	gameplay_settings_changed.emit()


func get_realm_modifier_float(key: String, fallback: float = 1.0) -> float:
	return RealmModifierService.get_rule_float(active_realm_modifier, key, fallback)
var bot_difficulty: String = "normal" # "chill", "normal", "veteran"
var bot_count: int = 24
var world_seed: int = 20261215
var host_ip: String = "127.0.0.1"
var port: int = DEFAULT_PORT


static func is_silent_automated_run() -> bool:
	return OS.has_environment("RCR_SILENT_RUN") or DisplayServer.get_name() == "headless"


func set_mouse_sensitivity(val: float, persist: bool = true) -> void:
	mouse_sensitivity = clampf(val, MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY)
	if persist:
		save_settings()


func set_gamepad_sensitivity(val: float, persist: bool = true) -> void:
	gamepad_sensitivity = clampf(val, MIN_GAMEPAD_SENSITIVITY, MAX_GAMEPAD_SENSITIVITY)
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_gamepad_deadzone(val: float, persist: bool = true) -> void:
	gamepad_deadzone = clampf(val, MIN_GAMEPAD_DEADZONE, MAX_GAMEPAD_DEADZONE)
	for act in ["move_left", "move_right", "move_forward", "move_back"]:
		if InputMap.has_action(act):
			InputMap.action_set_deadzone(act, gamepad_deadzone)
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_gamepad_invert_y(val: bool, persist: bool = true) -> void:
	gamepad_invert_y = val
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_gamepad_vibration(val: bool, persist: bool = true) -> void:
	gamepad_vibration = val
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_gamepad_glyph_style(style_id: String, persist: bool = true) -> void:
	var clean_st := style_id.strip_edges().to_lower()
	gamepad_glyph_style = clean_st if (clean_st in GAMEPAD_GLYPH_STYLES) else "auto"
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func is_gamepad_active() -> bool:
	return active_input_device == "gamepad"


func set_active_input_device(device: String, joy_id: int = -1) -> void:
	var clean_dev := "gamepad" if device.strip_edges().to_lower() == "gamepad" else "kbm"
	if joy_id >= 0:
		last_joy_device_id = joy_id
	if active_input_device == clean_dev:
		return
	active_input_device = clean_dev
	input_device_changed.emit(active_input_device)
	gameplay_settings_changed.emit()


func get_resolved_gamepad_glyph_style(style_override: String = "") -> String:
	var st := style_override.strip_edges().to_lower() if not style_override.is_empty() else gamepad_glyph_style
	if st in ["xbox", "playstation", "nintendo"]:
		return st
	var jname := Input.get_joy_name(last_joy_device_id).to_lower()
	if ("sony" in jname) or ("dualshock" in jname) or ("dualsense" in jname) or ("ps4" in jname) or ("ps5" in jname) or ("playstation" in jname):
		return "playstation"
	if ("nintendo" in jname) or ("switch" in jname) or ("joy-con" in jname) or ("pro controller" in jname):
		return "nintendo"
	return "xbox"


func get_gamepad_action_glyph(action_name: String, style_override: String = "") -> String:
	var st := get_resolved_gamepad_glyph_style(style_override)
	const GLYPHS_XBOX := {
		"jump": "A", "tactical_slide": "B", "interact": "X", "mount": "Y",
		"ability_movement": "LB", "ability_combat": "RB",
		"tactical_special": "LS", "ping": "RS",
		"fire": "RT", "aim": "LT",
		"potion_hp": "D↑", "potion_armor": "D↓",
		"ability_rune": "D←", "ability_overcharge": "D→",
		"toggle_map": "⊞", "pause": "☰",
		"disenchant": "HOLD X", "emote": "D←", "duo_synergy": "LB+RB",
		"deploy_campfire": "D↓", "camera_shoulder": "RS",
		"perk_pick_1": "D←", "perk_pick_2": "D↑", "perk_pick_3": "D→"
	}
	const GLYPHS_PS := {
		"jump": "✕", "tactical_slide": "○", "interact": "□", "mount": "△",
		"ability_movement": "L1", "ability_combat": "R1",
		"tactical_special": "L3", "ping": "R3",
		"fire": "R2", "aim": "L2",
		"potion_hp": "D↑", "potion_armor": "D↓",
		"ability_rune": "D←", "ability_overcharge": "D→",
		"toggle_map": "⬚", "pause": "OPT",
		"disenchant": "HOLD □", "emote": "D←", "duo_synergy": "L1+R1",
		"deploy_campfire": "D↓", "camera_shoulder": "R3",
		"perk_pick_1": "D←", "perk_pick_2": "D↑", "perk_pick_3": "D→"
	}
	const GLYPHS_NINTENDO := {
		"jump": "B", "tactical_slide": "A", "interact": "Y", "mount": "X",
		"ability_movement": "L", "ability_combat": "R",
		"tactical_special": "LS", "ping": "RS",
		"fire": "ZR", "aim": "ZL",
		"potion_hp": "D↑", "potion_armor": "D↓",
		"ability_rune": "D←", "ability_overcharge": "D→",
		"toggle_map": "−", "pause": "＋",
		"disenchant": "HOLD Y", "emote": "D←", "duo_synergy": "L+R",
		"deploy_campfire": "D↓", "camera_shoulder": "RS",
		"perk_pick_1": "D←", "perk_pick_2": "D↑", "perk_pick_3": "D→"
	}
	var tbl: Dictionary = GLYPHS_PS if st == "playstation" else (GLYPHS_NINTENDO if st == "nintendo" else GLYPHS_XBOX)
	return String(tbl.get(action_name, ""))


func get_gamepad_badge_text() -> String:
	var st := get_resolved_gamepad_glyph_style()
	match st:
		"playstation":
			return "🎮 PS"
		"nintendo":
			return "🎮 SWITCH"
		_:
			return "🎮 XBOX"


func set_crosshair_style(style_id: String, persist: bool = true) -> void:
	var clean_style := style_id.strip_edges().to_lower()
	crosshair_style = clean_style if (clean_style in CROSSHAIR_STYLES) else "classic"
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_crosshair_color(color_id: String, persist: bool = true) -> void:
	var clean_col := color_id.strip_edges().to_lower()
	crosshair_color_id = clean_col if CROSSHAIR_COLORS.has(clean_col) else "cream"
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func get_crosshair_color() -> Color:
	if CROSSHAIR_COLORS.has(crosshair_color_id):
		return CROSSHAIR_COLORS[crosshair_color_id]
	return CROSSHAIR_COLORS["cream"]


func set_colorblind_mode(mode_id: String, persist: bool = true) -> void:
	var clean := mode_id.strip_edges().to_lower()
	colorblind_mode = clean if (clean in COLORBLIND_MODES) else "normal"
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func get_cb_color(role: String, fallback: Color = Color.WHITE) -> Color:
	var pal: Dictionary = COLORBLIND_PALETTES.get(colorblind_mode, COLORBLIND_PALETTES["normal"]) as Dictionary
	if pal.has(role):
		return pal[role] as Color
	return fallback


func get_rarity_color(rarity: int) -> Color:
	var pal: Dictionary = COLORBLIND_PALETTES.get(colorblind_mode, COLORBLIND_PALETTES["normal"]) as Dictionary
	var arr: Array = pal.get("rarity", []) as Array
	var idx: int = clampi(rarity, 0, maxi(0, arr.size() - 1))
	if idx < arr.size():
		return arr[idx] as Color
	return Color.WHITE


func set_ui_language(lang_id: String, persist: bool = true) -> void:
	var clean := lang_id.strip_edges().to_lower()
	ui_language = clean if (clean in UI_LANGUAGES) else "th"
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func tr_ui(key: String, fallback: String = "") -> String:
	var txt: String = fallback if not fallback.is_empty() else key
	if CORE_UI_STRINGS.has(key):
		var entry: Dictionary = CORE_UI_STRINGS[key] as Dictionary
		if entry.has(ui_language):
			txt = String(entry[ui_language])
		else:
			txt = String(entry.get("th", fallback))
	return _resolve_key_tokens(txt)


func _resolve_key_tokens(txt: String) -> String:
	if not ("{" in txt):
		return txt
	const KEY_TOKENS := {
		"{interact}": "interact",
		"{disenchant}": "disenchant",
		"{jump}": "jump",
		"{slide}": "tactical_slide",
		"{move}": "ability_movement",
		"{combat}": "ability_combat",
		"{rune}": "ability_rune",
		"{special}": "tactical_special",
		"{ult}": "ability_overcharge",
		"{mount}": "mount",
		"{ping}": "ping",
		"{emote}": "emote",
		"{help}": "quick_help",
		"{campfire}": "deploy_campfire",
		"{map}": "toggle_map",
		"{potion_hp}": "potion_hp",
		"{potion_armor}": "potion_armor",
		"{photo}": "photo_mode",
		"{duo}": "duo_synergy",
		"{perk_1}": "perk_pick_1",
		"{perk_2}": "perk_pick_2",
		"{perk_3}": "perk_pick_3"
	}
	for tok in KEY_TOKENS.keys():
		if tok in txt:
			txt = txt.replace(String(tok), get_action_key_label(String(KEY_TOKENS[tok])))
	return txt


func tr_keyed(en: String, th: String) -> String:
	return _resolve_key_tokens(th if ui_language == "th" else en)


func get_localized_class_passive(class_id: String) -> String:
	var cid: String = class_id.strip_edges().to_lower()
	if not CLASSES.has(cid):
		cid = "warrior"
	var pdef: Dictionary = CLASSES[cid].get("passive", {}) as Dictionary
	var pname: String = String(pdef.get("name", ""))
	if ui_language == "th":
		return "%s — %s" % [pname, String(pdef.get("desc", ""))]
	match cid:
		"warrior":
			return "%s — +18 Armor/s out of combat, +180 Armor on elimination & +16%% Max HP (1,750)" % pname
		"mage":
			return "%s — +30%% Potion power (+585), skill CD shave on hit & Arcane Flow cast haste" % pname
		"hunter":
			return "%s — +12%% meadow sprint speed & +25%% faster bow draw after Dodge Roll" % pname
		"assassin":
			return "%s — +16%% long-range sniper crit (>=26m), Blink haste & +25%% Ambush" % pname
		_:
			return pname


func get_localized_preset_label(category: String, id: String) -> String:
	var cat: String = category.strip_edges().to_lower()
	var key: String = id.strip_edges().to_lower()
	var is_en: bool = (ui_language == "en")
	match cat:
		"pace":
			match key:
				"standard":
					return "👑 Standard (8–10 min)" if is_en else "👑 มาตรฐาน (8–10 นาที)"
				"blitz":
					return "⚡ Blitz Mode (3 min)" if is_en else "⚡ โหมดไว Blitz (3 นาที)"
				"explore":
					return "🌿 Cozy Tour (Bot-Free Roam)" if is_en else "🌿 ชมเกาะอิสระ (Cozy Tour — ปลอดบอท)"
		"difficulty":
			match key:
				"chill":
					return "🌿 Chill (Beginner)" if is_en else "🌿 ชิล (มือใหม่)"
				"normal":
					return "⚔️ Normal (Balanced)" if is_en else "⚔️ ปกติ (สมดุล)"
				"veteran":
					return "👑 Veteran (BR Pro)" if is_en else "👑 มือโปร (BR Veteran)"
		"drop_zone":
			match key:
				"random":
					return "🎲 Random Drop" if is_en else "🎲 สุ่มตามดวง (Random)"
				"crown":
					return "🏰 Crown Forge (Center)" if is_en else "🏰 ป้อมปราการกลาง (Crown Forge)"
				"alpine":
					return "❄️ Frostpeak Alpine" if is_en else "❄️ หมู่บ้านหิมะอัลไพน์ (Frostpeak)"
				"sunstone":
					return "🍂 Sunstone Autumn Village" if is_en else "🍂 หมู่บ้านใบไม้ร่วง (Sunstone)"
				"highland":
					return "🌿 South Highland Tower" if is_en else "🌿 หอคอยทุ่งหญ้าใต้ (Highland)"
				"oasis":
					return "🏜️ Oasis Bazaar" if is_en else "🏜️ ตลาดโอเอซิส (Oasis Bazaar)"
				"spirit_forest":
					return "🌲 Ancient Spirit Forest" if is_en else "🌲 ป่าวิญญาณโบราณ (Spirit Forest)"
				"caldera":
					return "🌋 Calcifer Caldera" if is_en else "🌋 ปล่องภูเขาไฟคัลซิเฟอร์ (Caldera)"
		"tod":
			match key:
				"morning":
					return "☀️ Morning Sun" if is_en else "☀️ เช้าแดดสดใส (Morning Sun)"
				"sunset":
					return "🌅 Golden Sunset" if is_en else "🌅 ยามเย็นสีทอง (Golden Sunset)"
				"twilight":
					return "🌙 Twilight Arcane" if is_en else "🌙 ราตรีเวทมนตร์ (Twilight Arcane)"
		"shadow":
			match key:
				"high":
					return "High" if is_en else "สูง (High)"
				"medium":
					return "Medium" if is_en else "กลาง (Med)"
				"low":
					return "Low (Off)" if is_en else "ปิดเงา (Low)"
		"crosshair_style":
			match key:
				"classic":
					return "Classic" if is_en else "คลาสสิก (Classic)"
				"dot":
					return "Precision Dot" if is_en else "จุดแม่นยำ (Dot)"
				"star":
					return "Ghibli Star" if is_en else "ดาวจิบลิ (Star)"
				"cross":
					return "Crosshair" if is_en else "กากบาท (Cross)"
		"crosshair_color":
			match key:
				"cream":
					return "Cream" if is_en else "ครีม (Cream)"
				"emerald":
					return "Emerald" if is_en else "มรกต (Emerald)"
				"cyan":
					return "Cyan" if is_en else "ฟ้าใส (Cyan)"
				"gold":
					return "Gold" if is_en else "ทอง (Gold)"
				"coral":
					return "Coral" if is_en else "ปะการัง (Coral)"
	return key.replace("_", " ").capitalize()


const CAREER_MILESTONES_EN := {
	"first_voyage": {"title": "First Voyage to Blue-Chicken Island", "desc": "Complete your first match in any mode"},
	"first_victory": {"title": "First Crown of the Realm", "desc": "Win 1 Victory Royale"},
	"four_biomes": {"title": "4-Biome Explorer", "desc": "Visit 4 distinct biomes in a single match"},
	"six_biomes": {"title": "6-Biome Grand Nomad", "desc": "Explore all 6 island biomes in a single match"},
	"shrine_pilgrim": {"title": "Regional Shrine Pilgrim", "desc": "Claim 5 Regional Shrine blessings total"},
	"shrine_devotee_15": {"title": "Devoted Shrine Seeker (15)", "desc": "Claim 15 Regional Shrine blessings total"},
	"forge_artisan": {"title": "Calcifer Forge Artisan", "desc": "Craft 5 items at Realm Forges total"},
	"forge_master_20": {"title": "Master Blacksmith (20 Crafts)", "desc": "Craft 20 items at Realm Forges total"},
	"starforged_3": {"title": "Starforged Weaponsmith", "desc": "Forge 3 Starforged / Ascended weapons total"},
	"duo_bond": {"title": "Harmonious Duo Partner", "desc": "Earn 3 Duo Assists total"},
	"duo_veteran_15": {"title": "Unbreakable Alliance (15)", "desc": "Earn 15 Duo Assists total"},
	"slayer_15": {"title": "Valley Hunter (15 Kills)", "desc": "Eliminate 15 enemies total"},
	"slayer_50": {"title": "Undefeated Commander (50 Kills)", "desc": "Eliminate 50 enemies total"},
	"slayer_150": {"title": "Legendary Conqueror (150 Kills)", "desc": "Eliminate 150 enemies total"},
	"damage_2000": {"title": "2,000 DMG Powerhouse", "desc": "Deal 2,000+ damage in a single match"},
	"damage_4000": {"title": "4,000 DMG Tempest", "desc": "Deal 4,000+ damage in a single match"},
	"wins_5": {"title": "5-Time Champion", "desc": "Win 5 Victory Royales total"},
	"wins_15": {"title": "15-Crown Monarch", "desc": "Win 15 Victory Royales total"},
	"wins_30": {"title": "30-Crown Undefeated Sovereign", "desc": "Win 30 Victory Royales total"},
	"boss_first": {"title": "First World Boss Slayer", "desc": "Defeat any 1 World Boss"},
	"boss_pantheon_5": {"title": "5-Boss Pantheon Conqueror", "desc": "Defeat all 5 Elemental World Bosses"},
	"elemental_combos_10": {"title": "10 Elemental Reactions", "desc": "Trigger 10 4-Way Elemental Combos total"},
	"perfect_dodges_10": {"title": "10 Perfect Dodges", "desc": "Pull off 10 Perfect Dodges total"},
	"bounties_5": {"title": "5 Guild Bounties Claimed", "desc": "Complete 5 Guild Bounties total"},
	"contracts_15": {"title": "15 Royal Contracts Master", "desc": "Complete 15 Royal Contracts total"},
	"warrior_mastery_3": {"title": "Warrior Mastery Lv.3", "desc": "Reach Warrior Mastery Lv.3"},
	"warrior_mastery_5": {"title": "Warrior Vanguard Lv.5", "desc": "Reach Warrior Mastery Lv.5"},
	"warrior_mastery_10": {"title": "Warrior Paragon Lv.10", "desc": "Reach max Warrior Mastery Lv.10"},
	"mage_mastery_3": {"title": "Mage Mastery Lv.3", "desc": "Reach Mage Mastery Lv.3"},
	"mage_mastery_5": {"title": "Mage Archon Lv.5", "desc": "Reach Mage Mastery Lv.5"},
	"mage_mastery_10": {"title": "Astral Mage Lv.10", "desc": "Reach max Mage Mastery Lv.10"},
	"hunter_mastery_3": {"title": "Hunter Mastery Lv.3", "desc": "Reach Hunter Mastery Lv.3"},
	"hunter_mastery_5": {"title": "Hunter Sentinel Lv.5", "desc": "Reach Hunter Mastery Lv.5"},
	"hunter_mastery_10": {"title": "Hunter Sovereign Lv.10", "desc": "Reach max Hunter Mastery Lv.10"},
	"assassin_mastery_3": {"title": "Assassin Mastery Lv.3", "desc": "Reach Assassin Mastery Lv.3"},
	"assassin_mastery_5": {"title": "Assassin Phantom Lv.5", "desc": "Reach Assassin Mastery Lv.5"},
	"assassin_mastery_10": {"title": "Assassin Eclipse Lv.10", "desc": "Reach max Assassin Mastery Lv.10"},
	"account_lv_25": {"title": "Silver Veteran Lv.25", "desc": "Reach Account Level 25"},
	"account_lv_50": {"title": "Golden Champion Lv.50", "desc": "Reach Account Level 50"},
	"account_lv_100": {"title": "Immortal Royale Lv.100", "desc": "Reach Account Level 100"}
}


func get_localized_milestone_text(ms: Dictionary) -> Dictionary:
	var ms_id: String = String(ms.get("id", ""))
	if ui_language == "en" and CAREER_MILESTONES_EN.has(ms_id):
		return CAREER_MILESTONES_EN[ms_id] as Dictionary
	return {
		"title": String(ms.get("title", ms_id)),
		"desc": String(ms.get("desc", ""))
	}


func get_default_keycode_for_action(action_name: String) -> int:
	for row in REBINDABLE_ACTIONS:
		if String(row["action"]) == action_name:
			return int(row["default"])
	return KEY_NONE


func get_action_keycode(action_name: String) -> int:
	if custom_keybinds.has(action_name):
		return int(custom_keybinds[action_name])
	return get_default_keycode_for_action(action_name)


func get_action_keyboard_label(action_name: String) -> String:
	var kc: int = get_action_keycode(action_name)
	if kc == KEY_NONE and InputMap.has_action(action_name):
		for ev in InputMap.action_get_events(action_name):
			if ev is InputEventKey:
				var ek := ev as InputEventKey
				var ev_kc: int = int(ek.physical_keycode) if ek.physical_keycode != KEY_NONE else int(ek.keycode)
				if ev_kc != KEY_NONE:
					kc = ev_kc
					break
	if kc == KEY_NONE:
		const NON_REBINDABLE_DEFAULTS := {
			"perk_pick_1": KEY_3,
			"perk_pick_2": KEY_4,
			"perk_pick_3": KEY_5,
			"pause": KEY_ESCAPE
		}
		kc = int(NON_REBINDABLE_DEFAULTS.get(action_name, KEY_NONE))
	if kc == KEY_NONE:
		return "?"
	match kc:
		KEY_SPACE:
			return "SPACE"
		KEY_SHIFT:
			return "SHIFT"
		KEY_CTRL:
			return "CTRL"
		KEY_ALT:
			return "ALT"
		KEY_TAB:
			return "TAB"
		KEY_CAPSLOCK:
			return "CAPS"
		KEY_ESCAPE:
			return "ESC"
		KEY_QUOTELEFT:
			return "~"
		_:
			var s := OS.get_keycode_string(kc as Key)
			return s.to_upper() if not s.is_empty() else "?"


func get_action_key_label(action_name: String) -> String:
	if active_input_device == "gamepad":
		var gp_glyph := get_gamepad_action_glyph(action_name)
		if not gp_glyph.is_empty():
			return gp_glyph
	return get_action_keyboard_label(action_name)


func get_action_display_name(action_name: String) -> String:
	for row in REBINDABLE_ACTIONS:
		if String(row["action"]) == action_name:
			return String(row.get(ui_language, row.get("th", action_name)))
	return action_name


func set_action_keybind(action_name: String, keycode: int, persist: bool = true) -> bool:
	var def_kc: int = get_default_keycode_for_action(action_name)
	if def_kc == KEY_NONE or keycode == KEY_NONE or keycode == KEY_ESCAPE:
		return false
	last_keybind_swapped_action = ""
	var prev_kc: int = get_action_keycode(action_name)
	if prev_kc != keycode:
		# Round 84 Keybind Conflict Guard: Auto-swap if another rebindable action already owns `keycode`!
		for row in REBINDABLE_ACTIONS:
			var other_act: String = String(row["action"])
			if other_act == action_name:
				continue
			if get_action_keycode(other_act) == keycode:
				var other_def: int = int(row["default"])
				if prev_kc == other_def:
					custom_keybinds.erase(other_act)
				else:
					custom_keybinds[other_act] = prev_kc
				last_keybind_swapped_action = other_act
				break
	if keycode == def_kc:
		custom_keybinds.erase(action_name)
	else:
		custom_keybinds[action_name] = keycode
	apply_custom_keybinds()
	gameplay_settings_changed.emit()
	if persist:
		save_settings()
	return true


func reset_keybinds_to_default(persist: bool = true) -> void:
	last_keybind_swapped_action = ""
	custom_keybinds.clear()
	apply_custom_keybinds()
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func apply_custom_keybinds() -> void:
	for row in REBINDABLE_ACTIONS:
		var act: String = String(row["action"])
		var target_kc: int = get_action_keycode(act)
		if not InputMap.has_action(act):
			InputMap.add_action(act)
		# Preserve non-key events (e.g. MMB on ping) and secondary arrow/tab/tilde defaults while updating primary key!
		var keep_events: Array[InputEvent] = []
		for ev in InputMap.action_get_events(act):
			if not (ev is InputEventKey):
				keep_events.append(ev)
			elif act in ["move_forward", "move_back", "move_left", "move_right", "toggle_map", "camera_shoulder"]:
				var ek := ev as InputEventKey
				var k_val: int = ek.physical_keycode if ek.physical_keycode != KEY_NONE else ek.keycode
				if k_val in [KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_TAB, KEY_QUOTELEFT]:
					keep_events.append(ev)
		InputMap.action_erase_events(act)
		var primary_ev := InputEventKey.new()
		primary_ev.physical_keycode = target_kc as Key
		InputMap.action_add_event(act, primary_ev)
		if act == "camera_shoulder":
			var has_tilde := false
			for kev0 in keep_events:
				if kev0 is InputEventKey and ((kev0 as InputEventKey).physical_keycode == KEY_QUOTELEFT or (kev0 as InputEventKey).keycode == KEY_QUOTELEFT):
					has_tilde = true
					break
			if not has_tilde and target_kc != KEY_QUOTELEFT:
				var tilde_ev := InputEventKey.new()
				tilde_ev.physical_keycode = KEY_QUOTELEFT
				keep_events.append(tilde_ev)
		for kev in keep_events:
			if not InputMap.action_has_event(act, kev):
				InputMap.action_add_event(act, kev)


func get_lobby_emblem_for_player() -> Dictionary:
	var lv: int = _recompute_account_level()
	if lv >= 100:
		return {"icon": "🌟", "label": "Immortal Lv.100", "color": Color(1.0, 0.94, 0.56)}
	if lv >= 50:
		return {"icon": "🏆", "label": "Golden Lv.50", "color": Color(1.0, 0.84, 0.30)}
	if "pantheon_conqueror" in unlocked_titles or get_unique_bosses_conquered() >= 5:
		return {"icon": "👑", "label": "5-Boss Pantheon", "color": Color(1.0, 0.86, 0.24)}
	var max_cm: int = 1
	for cid in ["warrior", "mage", "hunter", "assassin"]:
		max_cm = maxi(max_cm, get_class_mastery_level(cid))
	if max_cm >= 10:
		return {"icon": "🔥", "label": "Mastery Lv.10", "color": Color(1.0, 0.68, 0.26)}
	if lv >= 25:
		return {"icon": "💠", "label": "Silver Lv.25", "color": Color(0.72, 0.88, 0.98)}
	if max_cm >= 5:
		return {"icon": "✦", "label": "Mastery Lv.5+", "color": Color(0.56, 0.92, 1.0)}
	return {"icon": "🐥", "label": "Lv.%d" % lv, "color": Color(0.68, 0.90, 1.0)}


func get_per_class_career_stats() -> Dictionary:
	var out: Dictionary = {}
	for cid in ["warrior", "mage", "hunter", "assassin"]:
		var raw: Dictionary = career_class_stats.get(cid, {}) as Dictionary
		var m_cnt: int = maxi(0, int(raw.get("matches", 0)))
		var w_cnt: int = maxi(0, int(raw.get("wins", 0)))
		var k_cnt: int = maxi(0, int(raw.get("kills", 0)))
		var a_cnt: int = maxi(0, int(raw.get("assists", 0)))
		var d_sum: float = maxf(0.0, float(raw.get("damage", 0.0)))
		# Backfill gracefully from career_history if class_stats is empty on older saves
		if m_cnt == 0 and not career_history.is_empty():
			for h in career_history:
				if String(h.get("cls", "")) == cid:
					m_cnt += 1
					if bool(h.get("win", false)):
						w_cnt += 1
					k_cnt += maxi(0, int(h.get("kills", 0)))
					a_cnt += maxi(0, int(h.get("assists", 0)))
					d_sum += maxf(0.0, float(h.get("dmg", 0.0)))
		var deaths: int = maxi(1, m_cnt - w_cnt)
		var win_pct: float = (float(w_cnt) / float(maxi(1, m_cnt))) * 100.0 if m_cnt > 0 else 0.0
		var kda: float = float(k_cnt + a_cnt) / float(deaths) if m_cnt > 0 else 0.0
		var avg_dmg: float = d_sum / float(maxi(1, m_cnt)) if m_cnt > 0 else 0.0
		out[cid] = {
			"matches": m_cnt,
			"wins": w_cnt,
			"win_rate": win_pct,
			"kills": k_cnt,
			"assists": a_cnt,
			"kda": kda,
			"avg_damage": avg_dmg
		}
	return out


func set_base_fov(val: float, persist: bool = true) -> void:
	base_fov = clampf(val, MIN_BASE_FOV, MAX_BASE_FOV)
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_invert_y(val: bool, persist: bool = true) -> void:
	invert_y = val
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_auto_pickup_enabled(val: bool, persist: bool = true) -> void:
	auto_pickup_enabled = val
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_show_perf_hud(val: bool, persist: bool = true) -> void:
	show_perf_hud = val
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_hud_minimal(val: bool, persist: bool = true) -> void:
	hud_minimal = val
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_damage_number_scale(val: float, persist: bool = true) -> void:
	damage_number_scale = clampf(val, MIN_DMG_NUM_SCALE, MAX_DMG_NUM_SCALE)
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_screen_shake_scale(val: float, persist: bool = true) -> void:
	screen_shake_scale = clampf(val, 0.0, 1.0)
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func get_effective_screen_shake(base_amount: float) -> float:
	if base_amount <= 0.0 or screen_shake_scale <= 0.001:
		return 0.0
	return base_amount * clampf(screen_shake_scale, 0.0, 1.0)


func apply_ui_scale() -> void:
	if not is_inside_tree():
		return
	var win := get_window()
	if win != null:
		win.content_scale_factor = clampf(ui_scale, MIN_UI_SCALE, MAX_UI_SCALE)


func set_ui_scale(val: float, persist: bool = true) -> void:
	ui_scale = clampf(val, MIN_UI_SCALE, MAX_UI_SCALE)
	apply_ui_scale()
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func get_drop_zone_preset(zone_id: String = "") -> Dictionary:
	var target := zone_id.strip_edges().to_lower()
	if target.is_empty():
		target = preferred_drop_zone.strip_edges().to_lower()
	for entry in DROP_ZONE_PRESETS:
		if String(entry.get("id", "")) == target:
			return entry
	return DROP_ZONE_PRESETS[0]


func set_preferred_drop_zone(zone_id: String, persist: bool = true) -> void:
	var clean_id := zone_id.strip_edges().to_lower()
	var resolved := "random"
	for entry in DROP_ZONE_PRESETS:
		if String(entry.get("id", "")) == clean_id:
			resolved = clean_id
			break
	preferred_drop_zone = resolved
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func set_sky_drop_entry_enabled(enabled: bool, persist: bool = true) -> void:
	sky_drop_entry_enabled = enabled
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func reset_gameplay_settings(persist: bool = true) -> void:
	crosshair_style = "classic"
	crosshair_color_id = "cream"
	base_fov = DEFAULT_BASE_FOV
	invert_y = false
	auto_pickup_enabled = true
	show_perf_hud = false
	hud_minimal = true
	damage_number_scale = DEFAULT_DMG_NUM_SCALE
	ui_scale = DEFAULT_UI_SCALE
	screen_shake_scale = 1.0
	apply_ui_scale()
	preferred_drop_zone = "random"
	sky_drop_entry_enabled = true
	gamepad_sensitivity = DEFAULT_GAMEPAD_SENSITIVITY
	gamepad_deadzone = DEFAULT_GAMEPAD_DEADZONE
	gamepad_invert_y = false
	gamepad_vibration = true
	gamepad_glyph_style = "auto"
	gameplay_settings_changed.emit()
	if persist:
		save_settings()


func get_forge_craft_time(base_time: float) -> float:
	return base_time * (1.15 if match_pace == "standard" else 1.0)


func get_bot_difficulty_preset() -> Dictionary:
	return BOT_DIFFICULTY_PRESETS.get(bot_difficulty, BOT_DIFFICULTY_PRESETS["normal"])


static func get_hero_model_path(gender: String, class_id: String, outfit_id: String = "class_default") -> String:
	var g := "female" if gender == "female" else "male"
	if outfit_id != "class_default" and OUTFITS.has(g):
		for entry in OUTFITS[g]:
			if entry["id"] == outfit_id and entry.has("model"):
				return String(entry["model"])
	if g == "female":
		return String(FEMALE_CLASS_MODELS.get(class_id, FEMALE_CLASS_MODELS["warrior"]))
	return String(MALE_CLASS_MODELS.get(class_id, MALE_CLASS_MODELS["warrior"]))


static func get_back_accessory_model_path(acc_id: String) -> String:
	for entry in BACK_ACCESSORIES:
		if String(entry["id"]) == acc_id and entry.has("model"):
			return String(entry["model"])
	return ""


static func get_back_accessory_def(acc_id: String) -> Dictionary:
	for entry in BACK_ACCESSORIES:
		if String(entry["id"]) == acc_id:
			return entry
	return BACK_ACCESSORIES[0]


static func get_back_accessory_slot(acc_id: String) -> String:
	return String(get_back_accessory_def(acc_id).get("slot", "back"))


static func get_back_accessory_slot_label(acc_id: String) -> String:
	return String(get_back_accessory_def(acc_id).get("slot_label", "ติดหลัง (Upper Back)"))


const CHICKEN_HATS_KEEP_COMB := ["", "crown", "ninja", "flower_crown", "angel_halo", "bunny_ears", "kitsune_ears"]


static func get_chicken_hat_model_path(hat_id: String) -> String:
	for entry in CHICKEN_HATS:
		if String(entry["id"]) == hat_id and entry.has("model"):
			return String(entry["model"])
	return ""


static func chicken_hat_hides_comb(hat_id: String) -> bool:
	if hat_id in CHICKEN_HATS_KEEP_COMB:
		return false
	for entry in CHICKEN_HATS:
		if String(entry["id"]) == hat_id:
			return bool(entry.get("hides_comb", true))
	return false


static func get_chicken_outfit_def(outfit_id: String) -> Dictionary:
	for entry in CHICKEN_OUTFITS:
		if String(entry["id"]) == outfit_id:
			return entry
	return CHICKEN_OUTFITS[0]


static func get_chicken_outfit_model_path(outfit_id: String) -> String:
	var def := get_chicken_outfit_def(outfit_id)
	return String(def.get("model", ""))


static func get_headgear_model_path(hg_id: String) -> String:
	for entry in HERO_HEADGEAR:
		if String(entry["id"]) == hg_id and entry.has("model"):
			return String(entry["model"])
	return ""


static func get_hero_hair_def(hair_id: String) -> Dictionary:
	for entry in HERO_HAIRSTYLES:
		if String(entry["id"]) == hair_id:
			return entry
	return HERO_HAIRSTYLES[0]


static func get_hero_hair_model_path(hair_id: String) -> String:
	var def := get_hero_hair_def(hair_id)
	return String(def.get("model", ""))


static func get_hero_hair_color_def(color_id: String) -> Dictionary:
	for entry in HERO_HAIR_COLORS:
		if String(entry["id"]) == color_id:
			return entry
	return HERO_HAIR_COLORS[0]


static func get_hero_skin_tone_def(tone_id: String) -> Dictionary:
	for entry in HERO_SKIN_TONES:
		if String(entry["id"]) == tone_id:
			return entry
	return HERO_SKIN_TONES[0]


static func is_cosmetic_unlocked(_cat: String = "", _item_id: String = "") -> bool:
	return true


static func get_total_free_cosmetics_count() -> int:
	var total: int = 0
	for cat_arr in [OUTFITS["female"], OUTFITS["male"], HERO_HAIRSTYLES, HERO_HAIR_COLORS, BACK_ACCESSORIES, HERO_HEADGEAR, CHICKEN_HATS, CHICKEN_OUTFITS, MOUNT_HAIRSTYLES]:
		total += (cat_arr as Array).size()
	for cat_dict in [SKINS, CHICKEN_SKINS, MOUNT_SKINS]:
		total += (cat_dict as Dictionary).size()
	return total


static func get_mount_hair_model_path(hair_id: String) -> String:
	for entry in MOUNT_HAIRSTYLES:
		if String(entry["id"]) == hair_id and entry.has("model"):
			return String(entry["model"])
	return ""


func is_locker_favorite(cat: String, item_id: String) -> bool:
	return bool(locker_favorites.get("%s:%s" % [cat, item_id], false))


func toggle_locker_favorite(cat: String, item_id: String, persist: bool = true) -> bool:
	var key := "%s:%s" % [cat, item_id]
	var now_fav := not bool(locker_favorites.get(key, false))
	if now_fav:
		locker_favorites[key] = true
	else:
		locker_favorites.erase(key)
	if persist:
		save_settings()
	return now_fav


func _ensure_wardrobe_presets_size() -> void:
	while wardrobe_presets.size() < WARDROBE_PRESET_SLOTS:
		wardrobe_presets.append({})
	while wardrobe_presets.size() > WARDROBE_PRESET_SLOTS:
		wardrobe_presets.pop_back()


func save_wardrobe_preset(slot_idx: int, custom_name: String = "", persist: bool = true) -> Dictionary:
	_ensure_wardrobe_presets_size()
	if slot_idx < 0 or slot_idx >= WARDROBE_PRESET_SLOTS:
		return {}
	var pname := custom_name.strip_edges()
	if pname.is_empty():
		var prev_slot: Dictionary = wardrobe_presets[slot_idx]
		if not prev_slot.is_empty() and not String(prev_slot.get("name", "")).strip_edges().is_empty():
			pname = String(prev_slot.get("name", "")).strip_edges()
	if pname.is_empty():
		var gen_str := ("Female" if selected_gender == "female" else "Male") if ui_language == "en" else ("หญิง" if selected_gender == "female" else "ชาย")
		var out_title := selected_outfit.replace("_", " ").capitalize() if ui_language == "en" else selected_outfit
		for entry in OUTFITS.get(selected_gender, []):
			if String(entry["id"]) == selected_outfit:
				var raw_ot := String(entry["title"])
				if ui_language == "en":
					var o_idx := raw_ot.rfind(" (")
					var c_idx := raw_ot.find(")", o_idx) if o_idx >= 0 else -1
					if o_idx >= 0 and c_idx > o_idx + 2:
						out_title = raw_ot.substr(o_idx + 2, c_idx - o_idx - 2).strip_edges()
				else:
					out_title = raw_ot.split(" (")[0]
				break
		pname = "%s • %s" % [gen_str, out_title]
	var data := {
		"name": pname,
		"class_id": selected_class,
		"gender": selected_gender,
		"outfit": selected_outfit,
		"skin": selected_skin,
		"back_acc": selected_back_acc,
		"headgear": selected_headgear,
		"hero_hair": selected_hero_hair,
		"hero_hair_color": selected_hero_hair_color,
		"hero_skin_tone": selected_hero_skin_tone,
		"chicken_skin": selected_chicken_skin,
		"chicken_hat": selected_chicken_hat,
		"chicken_outfit": selected_chicken_outfit,
		"mount_skin": selected_mount_skin,
		"mount_hair": selected_mount_hair,
	}
	wardrobe_presets[slot_idx] = data
	if persist:
		save_settings()
	return data


func apply_wardrobe_preset(slot_idx: int, persist: bool = true) -> bool:
	_ensure_wardrobe_presets_size()
	if slot_idx < 0 or slot_idx >= WARDROBE_PRESET_SLOTS:
		return false
	var data: Dictionary = wardrobe_presets[slot_idx]
	if data.is_empty():
		return false
	var cls := String(data.get("class_id", selected_class))
	if CLASSES.has(cls):
		selected_class = cls
	var gen := String(data.get("gender", selected_gender))
	selected_gender = "female" if gen == "female" else "male"
	selected_outfit = String(data.get("outfit", "class_default"))
	var sk := String(data.get("skin", selected_skin))
	if SKINS.has(sk):
		selected_skin = sk
	selected_back_acc = String(data.get("back_acc", "none"))
	selected_headgear = String(data.get("headgear", "none"))
	var hhr := String(data.get("hero_hair", "outfit_default"))
	selected_hero_hair = String(get_hero_hair_def(hhr).get("id", "outfit_default"))
	var hhcol := String(data.get("hero_hair_color", "outfit_default"))
	selected_hero_hair_color = String(get_hero_hair_color_def(hhcol).get("id", "outfit_default"))
	var hskin := String(data.get("hero_skin_tone", "outfit_default"))
	selected_hero_skin_tone = String(get_hero_skin_tone_def(hskin).get("id", "outfit_default"))
	var csk := String(data.get("chicken_skin", selected_chicken_skin))
	if CHICKEN_SKINS.has(csk):
		selected_chicken_skin = csk
	selected_chicken_hat = String(data.get("chicken_hat", "crown"))
	var coutfit := String(data.get("chicken_outfit", "none"))
	selected_chicken_outfit = String(get_chicken_outfit_def(coutfit).get("id", "none"))
	var msk := String(data.get("mount_skin", selected_mount_skin))
	if MOUNT_SKINS.has(msk):
		selected_mount_skin = msk
	selected_mount_hair = String(data.get("mount_hair", selected_mount_hair))
	if persist:
		save_settings()
	return true


func load_wardrobe_preset(slot_idx: int, persist: bool = true) -> bool:
	return apply_wardrobe_preset(slot_idx, persist)


func rename_wardrobe_preset(slot_idx: int, new_name: String, persist: bool = true) -> bool:
	_ensure_wardrobe_presets_size()
	if slot_idx < 0 or slot_idx >= WARDROBE_PRESET_SLOTS:
		return false
	var clean_name := new_name.strip_edges()
	if clean_name.is_empty():
		return false
	var data: Dictionary = wardrobe_presets[slot_idx]
	if data.is_empty():
		return false
	data["name"] = clean_name
	wardrobe_presets[slot_idx] = data
	if persist:
		save_settings()
	return true


func get_ghibli_theme_set(set_id: String) -> Dictionary:
	for entry in GHIBLI_THEME_SETS:
		if String(entry["id"]) == set_id:
			return entry
	return {}


func apply_ghibli_theme_set(set_id: String, persist: bool = true) -> Dictionary:
	var theme := get_ghibli_theme_set(set_id)
	if theme.is_empty():
		return {}
	var gen := String(theme.get("gender", selected_gender))
	selected_gender = "female" if gen == "female" else "male"
	var out_id := String(theme.get("outfit", "class_default"))
	for oe in OUTFITS.get(selected_gender, []):
		if String(oe["id"]) == out_id:
			selected_outfit = out_id
			break
	var sk := String(theme.get("skin", "royal_azure"))
	if SKINS.has(sk):
		selected_skin = sk
	var hg := String(theme.get("headgear", "none"))
	for hge in HERO_HEADGEAR:
		if String(hge["id"]) == hg:
			selected_headgear = hg
			break
	var hhr := String(theme.get("hero_hair", "outfit_default"))
	selected_hero_hair = String(get_hero_hair_def(hhr).get("id", "outfit_default"))
	var hhcol := String(theme.get("hero_hair_color", "outfit_default"))
	selected_hero_hair_color = String(get_hero_hair_color_def(hhcol).get("id", "outfit_default"))
	var ba := String(theme.get("back_acc", "none"))
	for bae in BACK_ACCESSORIES:
		if String(bae["id"]) == ba:
			selected_back_acc = ba
			break
	var csk := String(theme.get("chicken_skin", "blue_royal"))
	if CHICKEN_SKINS.has(csk):
		selected_chicken_skin = csk
	var chat := String(theme.get("chicken_hat", "crown"))
	for che in CHICKEN_HATS:
		if String(che["id"]) == chat:
			selected_chicken_hat = chat
			break
	var cout := String(theme.get("chicken_outfit", "none"))
	selected_chicken_outfit = String(get_chicken_outfit_def(cout).get("id", "none"))
	var msk := String(theme.get("mount_skin", "royal_chestnut"))
	if MOUNT_SKINS.has(msk):
		selected_mount_skin = msk
	var mhr := String(theme.get("mount_hair", "mushroom_braid"))
	for mhe in MOUNT_HAIRSTYLES:
		if String(mhe["id"]) == mhr:
			selected_mount_hair = mhr
			break
	if persist:
		save_settings()
	return theme


func validate_ghibli_theme_sets() -> Array[String]:
	var errors: Array[String] = []
	for theme in GHIBLI_THEME_SETS:
		var sid := String(theme.get("id", "?"))
		var gen := String(theme.get("gender", "female"))
		var out_ok := false
		for oe in OUTFITS.get(gen, []):
			if String(oe["id"]) == String(theme.get("outfit", "")):
				out_ok = true
				break
		if not out_ok:
			errors.append("%s: invalid outfit '%s' for gender '%s'" % [sid, String(theme.get("outfit", "")), gen])
		if not SKINS.has(String(theme.get("skin", ""))):
			errors.append("%s: invalid skin '%s'" % [sid, String(theme.get("skin", ""))])
		var hg_ok := false
		for hge in HERO_HEADGEAR:
			if String(hge["id"]) == String(theme.get("headgear", "")):
				hg_ok = true
				break
		if not hg_ok:
			errors.append("%s: invalid headgear '%s'" % [sid, String(theme.get("headgear", ""))])
		if theme.has("hero_hair"):
			var hh_val := String(theme.get("hero_hair", ""))
			var hh_ok := false
			for hhe in HERO_HAIRSTYLES:
				if String(hhe["id"]) == hh_val:
					hh_ok = true
					break
			if not hh_ok:
				errors.append("%s: invalid hero_hair '%s'" % [sid, hh_val])
		if theme.has("hero_hair_color"):
			var hhc_val := String(theme.get("hero_hair_color", ""))
			var hhc_ok := false
			for hhce in HERO_HAIR_COLORS:
				if String(hhce["id"]) == hhc_val:
					hhc_ok = true
					break
			if not hhc_ok:
				errors.append("%s: invalid hero_hair_color '%s'" % [sid, hhc_val])
		var ba_ok := false
		for bae in BACK_ACCESSORIES:
			if String(bae["id"]) == String(theme.get("back_acc", "")):
				ba_ok = true
				break
		if not ba_ok:
			errors.append("%s: invalid back_acc '%s'" % [sid, String(theme.get("back_acc", ""))])
		if not CHICKEN_SKINS.has(String(theme.get("chicken_skin", ""))):
			errors.append("%s: invalid chicken_skin '%s'" % [sid, String(theme.get("chicken_skin", ""))])
		var ch_ok := false
		for che in CHICKEN_HATS:
			if String(che["id"]) == String(theme.get("chicken_hat", "")):
				ch_ok = true
				break
		if not ch_ok:
			errors.append("%s: invalid chicken_hat '%s'" % [sid, String(theme.get("chicken_hat", ""))])
		var co_ok := false
		for coe in CHICKEN_OUTFITS:
			if String(coe["id"]) == String(theme.get("chicken_outfit", "")):
				co_ok = true
				break
		if not co_ok:
			errors.append("%s: invalid chicken_outfit '%s'" % [sid, String(theme.get("chicken_outfit", ""))])
		if not MOUNT_SKINS.has(String(theme.get("mount_skin", ""))):
			errors.append("%s: invalid mount_skin '%s'" % [sid, String(theme.get("mount_skin", ""))])
		var mh_ok := false
		for mhe in MOUNT_HAIRSTYLES:
			if String(mhe["id"]) == String(theme.get("mount_hair", "")):
				mh_ok = true
				break
		if not mh_ok:
			errors.append("%s: invalid mount_hair '%s'" % [sid, String(theme.get("mount_hair", ""))])
	return errors


func get_xp_for_level(lv: int) -> int:
	return 100 + (maxi(1, lv) - 1) * 60


func get_account_level_progress() -> Dictionary:
	var rem: int = maxi(0, account_xp)
	var lv: int = 1
	var need: int = get_xp_for_level(lv)
	while rem >= need and lv < 100:
		rem -= need
		lv += 1
		need = get_xp_for_level(lv)
	account_level = lv
	return {
		"level": lv,
		"total_xp": maxi(0, account_xp),
		"xp_in_level": rem,
		"xp_needed": need,
		"ratio": clampf(float(rem) / float(maxi(1, need)), 0.0, 1.0)
	}


func _recompute_account_level() -> int:
	var prog := get_account_level_progress()
	account_level = int(prog["level"])
	return account_level


func get_class_mastery_xp_for_level(lv: int) -> int:
	return 80 + (maxi(1, lv) - 1) * 50


func get_class_mastery_progress(class_id: String) -> Dictionary:
	var cid := class_id if CLASSES.has(class_id) else "warrior"
	var total_xp: int = maxi(0, int(class_mastery_xp.get(cid, 0)))
	var rem: int = total_xp
	var lv: int = 1
	while lv < CLASS_MASTERY_MAX_LEVEL:
		var need: int = get_class_mastery_xp_for_level(lv)
		if rem < need:
			return {
				"class_id": cid,
				"level": lv,
				"max_level": CLASS_MASTERY_MAX_LEVEL,
				"xp": total_xp,
				"xp_in_level": rem,
				"xp_needed": need,
				"ratio": clampf(float(rem) / float(maxi(1, need)), 0.0, 1.0),
				"is_max": false
			}
		rem -= need
		lv += 1
	var cap_need: int = get_class_mastery_xp_for_level(CLASS_MASTERY_MAX_LEVEL - 1)
	return {
		"class_id": cid,
		"level": CLASS_MASTERY_MAX_LEVEL,
		"max_level": CLASS_MASTERY_MAX_LEVEL,
		"xp": total_xp,
		"xp_in_level": cap_need,
		"xp_needed": cap_need,
		"ratio": 1.0,
		"is_max": true
	}


func get_class_mastery_level(class_id: String) -> int:
	return int(get_class_mastery_progress(class_id).get("level", 1))


func get_title_def(title_id: String) -> Dictionary:
	if PRESTIGE_TITLES.has(title_id):
		return PRESTIGE_TITLES[title_id]
	return PRESTIGE_TITLES["novice_chick"]


func get_selected_title_text() -> String:
	var tdef := get_title_def(selected_title_id)
	if ui_language == "en":
		return String(tdef.get("en", tdef.get("title", "Novice Chick")))
	return String(tdef.get("title", "🐥 ลูกเจี๊ยบนักผจญภัย"))


func is_title_unlocked(title_id: String) -> bool:
	return title_id == "novice_chick" or (title_id in unlocked_titles)


func select_prestige_title(title_id: String, persist: bool = true) -> bool:
	if not PRESTIGE_TITLES.has(title_id):
		return false
	if not is_title_unlocked(title_id):
		return false
	selected_title_id = title_id
	if persist:
		save_settings()
	return true


func _unlock_title_internal(title_id: String, newly_unlocked: Array[String]) -> void:
	if title_id.is_empty() or not PRESTIGE_TITLES.has(title_id):
		return
	if not (title_id in unlocked_titles):
		unlocked_titles.append(title_id)
		newly_unlocked.append(title_id)


func _get_milestone_current_value(ms_id: String) -> int:
	match ms_id:
		"first_voyage":
			return maxi(career_matches, progression_matches)
		"first_victory", "wins_5", "wins_15", "wins_30":
			return maxi(career_wins, progression_wins)
		"four_biomes", "six_biomes":
			return career_biomes_max
		"shrine_pilgrim", "shrine_devotee_15":
			return career_shrines
		"forge_artisan", "forge_master_20":
			return career_forges
		"starforged_3":
			return career_starforged
		"duo_bond", "duo_veteran_15":
			return maxi(career_assists, progression_assists)
		"slayer_15", "slayer_50", "slayer_150":
			return maxi(career_kills, progression_kills)
		"damage_2000", "damage_4000":
			return maxi(career_best_damage, progression_best_damage)
		"boss_first", "boss_pantheon_5":
			return get_unique_bosses_conquered()
		"elemental_combos_10":
			return career_elemental_combos
		"perfect_dodges_10":
			return career_perfect_dodges
		"bounties_5":
			return career_bounties
		"contracts_15":
			return career_contracts
		"warrior_mastery_3", "warrior_mastery_5", "warrior_mastery_10":
			return get_class_mastery_level("warrior")
		"mage_mastery_3", "mage_mastery_5", "mage_mastery_10":
			return get_class_mastery_level("mage")
		"hunter_mastery_3", "hunter_mastery_5", "hunter_mastery_10":
			return get_class_mastery_level("hunter")
		"assassin_mastery_3", "assassin_mastery_5", "assassin_mastery_10":
			return get_class_mastery_level("assassin")
		"account_lv_25", "account_lv_50", "account_lv_100":
			return _recompute_account_level()
		_:
			return 0


func get_milestone_progress(ms_id: String) -> Dictionary:
	for ms in CAREER_MILESTONES:
		if String(ms["id"]) == ms_id:
			var target: int = maxi(1, int(ms["target"]))
			var cur: int = _get_milestone_current_value(ms_id)
			var is_done: bool = (ms_id in completed_milestones) or (cur >= target)
			return {
				"id": ms_id,
				"current": mini(cur, target) if is_done else cur,
				"target": target,
				"done": is_done,
				"ratio": 1.0 if is_done else clampf(float(cur) / float(target), 0.0, 1.0)
			}
	return {"id": ms_id, "current": 0, "target": 1, "done": false, "ratio": 0.0}


func record_match_progression(summary: Dictionary) -> Dictionary:
	var won: bool = bool(summary.get("won", false))
	var kills_c: int = maxi(0, int(summary.get("kills", 0)))
	var dmg_val: float = maxf(0.0, float(summary.get("damage", 0.0)))
	var dmg_int: int = int(round(dmg_val))
	var raw_cls: String = String(summary.get("class_id", selected_class))
	var cid: String = raw_cls if CLASSES.has(raw_cls) else selected_class
	var mode_id: String = String(summary.get("mode", match_mode))
	var biomes_c: int = maxi(0, int(summary.get("biomes_visited", 0)))
	var shrines_c: int = maxi(0, int(summary.get("shrines_claimed", 0)))
	var forges_c: int = maxi(0, int(summary.get("forges_crafted", 0)))
	var duo_assists_c: int = maxi(0, int(summary.get("duo_assists", 0)))
	var starforged_c: int = maxi(0, int(summary.get("starforged_crafted", 0)))
	var elem_combos_c: int = maxi(0, int(summary.get("elemental_combos", 0)))
	var perf_dodges_c: int = maxi(0, int(summary.get("perfect_dodges", 0)))
	var bounties_c: int = maxi(0, int(summary.get("bounties_completed", 0)))
	var contracts_c: int = maxi(0, int(summary.get("contracts_completed", 0)))
	var contract_bonus_xp: int = maxi(0, int(summary.get("contract_xp", 0)))
	var persist_flag: bool = bool(summary.get("persist", true))

	var badge_names: Array[String] = []
	var raw_badges: Variant = summary.get("mvp_badges", [])
	if raw_badges is Array:
		for b_item in (raw_badges as Array):
			var b_label: String = ""
			if b_item is Array and (b_item as Array).size() > 0:
				b_label = String((b_item as Array)[0]).strip_edges()
			elif b_item is Dictionary:
				b_label = String((b_item as Dictionary).get("name", (b_item as Dictionary).get("title", (b_item as Dictionary).get("id", "")))).strip_edges()
			elif b_item is String:
				b_label = String(b_item).strip_edges()
			if not b_label.is_empty():
				badge_names.append(b_label)
				career_mvp_badges[b_label] = int(career_mvp_badges.get(b_label, 0)) + 1

	# Track progression-side tallies cleanly without double-counting career_matches when record_match_stats also ran
	progression_matches += 1
	if won:
		progression_wins += 1
	progression_kills += kills_c
	progression_assists += duo_assists_c
	progression_best_damage = maxi(progression_best_damage, dmg_int)
	career_forges += forges_c
	career_shrines += shrines_c
	career_biomes_total += biomes_c
	career_biomes_max = maxi(career_biomes_max, biomes_c)
	career_starforged += starforged_c
	career_elemental_combos += elem_combos_c
	career_perfect_dodges += perf_dodges_c
	career_bounties += bounties_c
	career_contracts += contracts_c

	var level_before: int = _recompute_account_level()
	var class_lv_before: int = get_class_mastery_level(cid)

	var part_xp: int = 30 if mode_id == "explore" else 45
	var win_xp: int = 110 if won else 0
	var kill_xp: int = kills_c * 22
	var dmg_xp: int = mini(120, int(dmg_val / 25.0))
	var obj_xp: int = biomes_c * 12 + shrines_c * 18 + forges_c * 20 + duo_assists_c * 25 + contract_bonus_xp
	var badge_xp: int = badge_names.size() * 15
	var xp_gained: int = part_xp + win_xp + kill_xp + dmg_xp + obj_xp + badge_xp

	var class_xp_gained: int = 35 + (65 if won else 0) + kills_c * 18 + mini(80, int(dmg_val / 35.0)) + forges_c * 12 + duo_assists_c * 15
	class_mastery_xp[cid] = maxi(0, int(class_mastery_xp.get(cid, 0))) + class_xp_gained
	var class_lv_after: int = get_class_mastery_level(cid)

	account_xp += xp_gained
	_recompute_account_level()

	var new_milestones: Array[String] = []
	var new_titles: Array[String] = []
	if not ("novice_chick" in unlocked_titles):
		unlocked_titles.append("novice_chick")

	for ms in CAREER_MILESTONES:
		var ms_id: String = String(ms["id"])
		if ms_id in completed_milestones:
			continue
		var tgt: int = maxi(1, int(ms["target"]))
		var cur_v: int = _get_milestone_current_value(ms_id)
		if cur_v >= tgt:
			completed_milestones.append(ms_id)
			new_milestones.append(ms_id)
			var ms_bonus: int = maxi(0, int(ms.get("xp_bonus", 0)))
			if ms_bonus > 0:
				account_xp += ms_bonus
				xp_gained += ms_bonus
			var r_title: String = String(ms.get("reward_title", ""))
			if not r_title.is_empty():
				_unlock_title_internal(r_title, new_titles)

	var level_after: int = _recompute_account_level()
	if level_after >= 10:
		_unlock_title_internal("veteran_10", new_titles)
	if level_after >= 25:
		_unlock_title_internal("veteran_25", new_titles)
	if level_after >= 50:
		_unlock_title_internal("veteran_50", new_titles)
	if level_after >= 100:
		_unlock_title_internal("veteran_100", new_titles)
	if completed_milestones.size() >= 8 or maxi(career_wins, progression_wins) >= 5:
		_unlock_title_internal("ghibli_legend", new_titles)
	if get_unique_bosses_conquered() >= 5:
		_unlock_title_internal("pantheon_conqueror", new_titles)

	if persist_flag:
		save_settings()

	return {
		"xp_gained": xp_gained,
		"level_before": level_before,
		"level_after": level_after,
		"class_id": cid,
		"class_xp_gained": class_xp_gained,
		"class_lv_before": class_lv_before,
		"class_lv_after": class_lv_after,
		"new_milestones": new_milestones,
		"new_titles": new_titles,
		"badges": badge_names
	}


func record_match_stats(is_victory: bool, kills_c: int, assists_c: int, dmg_c: int, persist: bool = true, cls_id: String = "", mode_id: String = "") -> void:
	career_matches += 1
	if is_victory:
		career_wins += 1
	career_kills += maxi(0, kills_c)
	career_assists += maxi(0, assists_c)
	career_best_damage = maxi(career_best_damage, maxi(0, dmg_c))
	var entry := {
		"win": is_victory,
		"cls": selected_class if cls_id.is_empty() else cls_id,
		"kills": maxi(0, kills_c),
		"assists": maxi(0, assists_c),
		"dmg": maxi(0, dmg_c),
		"mode": match_mode if mode_id.is_empty() else mode_id
	}
	var stat_cid: String = String(entry["cls"])
	if CLASSES.has(stat_cid):
		var cstat: Dictionary = career_class_stats.get(stat_cid, {"matches": 0, "wins": 0, "kills": 0, "assists": 0, "damage": 0}) as Dictionary
		cstat["matches"] = int(cstat.get("matches", 0)) + 1
		if is_victory:
			cstat["wins"] = int(cstat.get("wins", 0)) + 1
		cstat["kills"] = int(cstat.get("kills", 0)) + maxi(0, kills_c)
		cstat["assists"] = int(cstat.get("assists", 0)) + maxi(0, assists_c)
		cstat["damage"] = int(cstat.get("damage", 0)) + maxi(0, dmg_c)
		career_class_stats[stat_cid] = cstat
	career_history.push_front(entry)
	while career_history.size() > CAREER_HISTORY_MAX:
		career_history.pop_back()
	if persist:
		save_settings()


func record_boss_defeat(boss_variant: String, persist: bool = true) -> int:
	var bid: String = boss_variant.strip_edges().to_lower()
	var valid_ids: Array[String] = []
	for entry in WORLD_BOSS_CODEX:
		valid_ids.append(String(entry["id"]))
	if not (bid in valid_ids):
		return 0
	var next_cnt: int = maxi(0, int(career_boss_kills.get(bid, 0))) + 1
	career_boss_kills[bid] = next_cnt
	# Round 80: Wire 5-Boss Pantheon Title + 400 Career XP promised in WORLD_BOSS_CODEX!
	var newly_unlocked: Array[String] = []
	if get_unique_bosses_conquered() >= 1 and not ("boss_first" in completed_milestones):
		completed_milestones.append("boss_first")
		account_xp += 110
		_recompute_account_level()
	if get_unique_bosses_conquered() >= WORLD_BOSS_CODEX.size():
		_unlock_title_internal("pantheon_conqueror", newly_unlocked)
		if not ("boss_pantheon_5" in completed_milestones):
			completed_milestones.append("boss_pantheon_5")
			account_xp += 400
			_recompute_account_level()
			var am := get_node_or_null("/root/AudioManager")
			if am != null and am.has_method("play_sfx"):
				am.call("play_sfx", "pantheon_title_fanfare", -2.0)
	if persist:
		save_settings()
	return next_cnt


func get_unique_bosses_conquered() -> int:
	var conquered: int = 0
	for entry in WORLD_BOSS_CODEX:
		var bid: String = String(entry["id"])
		if int(career_boss_kills.get(bid, 0)) >= 1:
			conquered += 1
	return conquered


# --- ROUND 85: EXPLORER STAMP BOOK (14 MINI-POIS), DAILY/WEEKLY ROTATING CONTRACTS & 6 PRESTIGE RANKS ---

func has_explorer_stamp(poi_id: String) -> bool:
	return poi_id in explorer_stamps_collected


func get_explorer_stamp_count() -> int:
	return explorer_stamps_collected.size()


func stamp_explorer_poi(poi_id: String, persist: bool = true) -> Dictionary:
	var valid_poi := false
	for entry in EXPLORER_STAMP_BOOK_POIS:
		if String(entry["id"]) == poi_id:
			valid_poi = true
			break
	if not valid_poi:
		return {"ok": false, "is_new": false, "count": explorer_stamps_collected.size(), "completed_all": false, "xp_awarded": 0}
	if poi_id in explorer_stamps_collected:
		return {"ok": true, "is_new": false, "count": explorer_stamps_collected.size(), "completed_all": explorer_stamps_collected.size() >= EXPLORER_STAMP_BOOK_POIS.size(), "xp_awarded": 0}
	var prev_rank: int = int(get_prestige_rank_info().get("index", 0))
	explorer_stamps_collected.append(poi_id)
	var xp_gain: int = 35
	var completed_all: bool = (explorer_stamps_collected.size() >= EXPLORER_STAMP_BOOK_POIS.size())
	var unlocked_now: Array[String] = []
	if completed_all:
		xp_gain += 250
		_unlock_title_internal("stamp_cartographer", unlocked_now)
	account_xp += xp_gain
	_recompute_account_level()
	var new_rank: int = int(get_prestige_rank_info().get("index", 0))
	var am := get_node_or_null("/root/AudioManager")
	if am != null and am.has_method("play_sfx"):
		am.call("play_sfx", "stamp_book_ink_press", -2.5)
		if new_rank > prev_rank:
			am.call("play_sfx", "prestige_rank_ascend", -2.0)
	if persist:
		save_settings()
	return {
		"ok": true,
		"is_new": true,
		"poi_id": poi_id,
		"count": explorer_stamps_collected.size(),
		"total": EXPLORER_STAMP_BOOK_POIS.size(),
		"completed_all": completed_all,
		"xp_awarded": xp_gain,
		"title_unlocked": not unlocked_now.is_empty(),
		"rank_promoted": new_rank > prev_rank
	}


func get_prestige_rank_info(xp_override: int = -1, wins_override: int = -1) -> Dictionary:
	var use_xp: int = maxi(0, account_xp) if xp_override < 0 else maxi(0, xp_override)
	var use_wins: int = maxi(career_wins, progression_wins) if wins_override < 0 else maxi(0, wins_override)
	var score: int = use_xp + use_wins * 250
	var tier_idx: int = 0
	for i in range(PRESTIGE_RANK_TIERS.size()):
		if score >= int(PRESTIGE_RANK_TIERS[i]["min_score"]):
			tier_idx = i
	var cur: Dictionary = PRESTIGE_RANK_TIERS[tier_idx]
	var is_max: bool = (tier_idx >= PRESTIGE_RANK_TIERS.size() - 1)
	var min_s: int = int(cur["min_score"])
	var next_s: int = min_s if is_max else int(PRESTIGE_RANK_TIERS[tier_idx + 1]["min_score"])
	var ratio: float = 1.0 if is_max else clampf(float(score - min_s) / float(maxi(1, next_s - min_s)), 0.0, 1.0)
	return {
		"id": String(cur["id"]),
		"index": tier_idx,
		"icon": String(cur["icon"]),
		"title_th": String(cur["title_th"]),
		"title_en": String(cur["title_en"]),
		"title": String(cur["title_en"]) if ui_language == "en" else String(cur["title_th"]),
		"color": cur["color"] as Color,
		"score": score,
		"min_score": min_s,
		"next_score": next_s,
		"ratio": ratio,
		"is_max": is_max
	}


static func _deterministic_key_hash(key_str: String) -> int:
	var h: int = 2166136261
	for i in range(key_str.length()):
		h = int(((h ^ key_str.unicode_at(i)) * 16777619) & 0x7FFFFFFF)
	return absi(h)


static func _date_to_week_key(date_str: String) -> String:
	var parts := date_str.split("-")
	if parts.size() >= 3:
		var y: int = int(parts[0])
		var m: int = clampi(int(parts[1]), 1, 12)
		var d: int = clampi(int(parts[2]), 1, 31)
		var doy: int = (m - 1) * 30 + d
		var wk: int = clampi(int(floorf(float(doy - 1) / 7.0)) + 1, 1, 53)
		return "%04d-W%02d" % [y, wk]
	return "2026-W01"


func get_today_date_key() -> String:
	return Time.get_date_string_from_system()


func get_rotating_contracts_for_date(date_str: String = "") -> Dictionary:
	var day_key: String = date_str.strip_edges()
	if day_key.is_empty():
		day_key = get_today_date_key()
	var week_key: String = _date_to_week_key(day_key)
	var d_idx: int = _deterministic_key_hash("D|" + day_key) % DAILY_ROTATING_CONTRACTS.size()
	var w_idx: int = _deterministic_key_hash("W|" + week_key) % WEEKLY_ROTATING_CONTRACTS.size()
	var d_def: Dictionary = DAILY_ROTATING_CONTRACTS[d_idx].duplicate()
	var w_def: Dictionary = WEEKLY_ROTATING_CONTRACTS[w_idx].duplicate()

	if String(rotating_contract_state.get("daily_key", "")) != day_key:
		rotating_contract_state["daily_key"] = day_key
		rotating_contract_state["daily_progress"] = 0.0
		rotating_contract_state["daily_done"] = false
	if String(rotating_contract_state.get("weekly_key", "")) != week_key:
		rotating_contract_state["weekly_key"] = week_key
		rotating_contract_state["weekly_progress"] = 0.0
		rotating_contract_state["weekly_done"] = false

	d_def["date_key"] = day_key
	d_def["progress"] = float(rotating_contract_state.get("daily_progress", 0.0))
	d_def["done"] = bool(rotating_contract_state.get("daily_done", false))
	w_def["week_key"] = week_key
	w_def["progress"] = float(rotating_contract_state.get("weekly_progress", 0.0))
	w_def["done"] = bool(rotating_contract_state.get("weekly_done", false))
	return {"daily": d_def, "weekly": w_def, "daily_key": day_key, "weekly_key": week_key}


func advance_rotating_contracts(contract_kind: String, delta_val: float, persist: bool = true, date_override: String = "") -> Array[Dictionary]:
	var completed_now: Array[Dictionary] = []
	if delta_val <= 0.0 or contract_kind.is_empty():
		return completed_now
	const KIND_ALIASES := {
		"forge_craft": "forge_item",
		"kills": "claim_elim"
	}
	var norm_kind: String = String(KIND_ALIASES.get(contract_kind, contract_kind))
	var rot := get_rotating_contracts_for_date(date_override)
	var prev_rank: int = int(get_prestige_rank_info().get("index", 0))
	var changed := false

	var d_def: Dictionary = rot["daily"]
	var d_kind_norm: String = String(KIND_ALIASES.get(String(d_def["kind"]), String(d_def["kind"])))
	if not bool(d_def["done"]) and d_kind_norm == norm_kind:
		var np_d: float = minf(float(d_def["target"]), float(d_def["progress"]) + delta_val)
		rotating_contract_state["daily_progress"] = np_d
		changed = true
		if np_d >= float(d_def["target"]):
			rotating_contract_state["daily_done"] = true
			var dxp: int = int(d_def.get("xp", 120))
			account_xp += dxp
			career_contracts += 1
			completed_now.append({"slot": "daily", "id": String(d_def["id"]), "xp": dxp, "title_th": String(d_def["title_th"]), "title_en": String(d_def["title_en"])})

	var w_def: Dictionary = rot["weekly"]
	var w_kind_norm: String = String(KIND_ALIASES.get(String(w_def["kind"]), String(w_def["kind"])))
	if not bool(w_def["done"]) and w_kind_norm == norm_kind:
		var np_w: float = minf(float(w_def["target"]), float(w_def["progress"]) + delta_val)
		rotating_contract_state["weekly_progress"] = np_w
		changed = true
		if np_w >= float(w_def["target"]):
			rotating_contract_state["weekly_done"] = true
			var wxp: int = int(w_def.get("xp", 350))
			account_xp += wxp
			career_contracts += 1
			completed_now.append({"slot": "weekly", "id": String(w_def["id"]), "xp": wxp, "title_th": String(w_def["title_th"]), "title_en": String(w_def["title_en"])})

	if not completed_now.is_empty():
		_recompute_account_level()
		var new_rank: int = int(get_prestige_rank_info().get("index", 0))
		var am := get_node_or_null("/root/AudioManager")
		if am != null and am.has_method("play_sfx"):
			am.call("play_sfx", "weekly_contract_seal", -2.0)
			if new_rank > prev_rank:
				am.call("play_sfx", "prestige_rank_ascend", -1.5)
	if changed and persist:
		save_settings()
	return completed_now


func _ready() -> void:
	_ensure_input_map()
	load_settings()
	if not Input.joy_connection_changed.is_connected(_on_joy_connection_changed):
		Input.joy_connection_changed.connect(_on_joy_connection_changed)
	call_deferred("_apply_global_ui_theme")


func _on_joy_connection_changed(device: int, connected: bool) -> void:
	if is_silent_automated_run():
		return
	if connected:
		last_joy_device_id = device
		set_active_input_device("gamepad", device)
		if has_node("/root/AudioManager"):
			var am := get_node("/root/AudioManager")
			if am.has_method("play_sfx"):
				am.call("play_sfx", "gamepad_connected_chime", -4.0)
	elif Input.get_connected_joypads().is_empty():
		set_active_input_device("kbm")


func _input(event: InputEvent) -> void:
	if is_silent_automated_run():
		return
	if event is InputEventJoypadButton:
		var jb := event as InputEventJoypadButton
		if jb.pressed:
			set_active_input_device("gamepad", jb.device)
	elif event is InputEventJoypadMotion:
		var jm := event as InputEventJoypadMotion
		if absf(jm.axis_value) >= maxf(0.45, gamepad_deadzone + 0.22):
			set_active_input_device("gamepad", jm.device)
	elif event is InputEventKey:
		var ke := event as InputEventKey
		if ke.pressed and not ke.echo:
			set_active_input_device("kbm")
	elif event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		if mb.pressed:
			set_active_input_device("kbm")
	elif event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if mm.relative.length_squared() >= 64.0:
			set_active_input_device("kbm")


func _apply_global_ui_theme() -> void:
	if not ResourceLoader.exists("res://scripts/ui/ghibli_ui_theme.gd"):
		return
	var theme_scr: Variant = ResourceLoader.load("res://scripts/ui/ghibli_ui_theme.gd")
	if theme_scr != null and theme_scr is Script:
		theme_scr.call("apply_global_theme")


func get_settings_path() -> String:
	if not _settings_path.is_empty():
		return _settings_path
	var env_path := OS.get_environment("RCR_SETTINGS_PATH").strip_edges()
	if not env_path.is_empty():
		return env_path
	return DEFAULT_SETTINGS_PATH


func set_settings_path(path: String) -> void:
	_settings_path = path.strip_edges()


func save_settings(master_vol: float = -1.0, sfx_vol: float = -1.0, music_vol: float = -1.0, out_dev: String = "") -> void:
	if master_vol >= 0.0:
		master_volume = clampf(master_vol, 0.0, 1.0)
	if sfx_vol >= 0.0:
		sfx_volume = clampf(sfx_vol, 0.0, 1.0)
	if music_vol >= 0.0:
		music_volume = clampf(music_vol, 0.0, 1.0)
	if not out_dev.is_empty():
		audio_output_device = out_dev
	var target_path := get_settings_path()
	var tmp_path := target_path + ".tmp"
	var bak_path := target_path + ".bak"
	var abs_target := ProjectSettings.globalize_path(target_path)
	var abs_tmp := ProjectSettings.globalize_path(tmp_path)
	var abs_bak := ProjectSettings.globalize_path(bak_path)
	var abs_dir := abs_target.get_base_dir()
	if not abs_dir.is_empty():
		DirAccess.make_dir_recursive_absolute(abs_dir)
	var cfg := ConfigFile.new()
	if cfg.load(target_path) != OK and FileAccess.file_exists(bak_path):
		cfg.load(bak_path)
	cfg.set_value("profile", "player_name", player_name)
	cfg.set_value("profile", "selected_class", selected_class)
	cfg.set_value("profile", "selected_gender", selected_gender)
	cfg.set_value("profile", "selected_outfit", selected_outfit)
	cfg.set_value("profile", "selected_skin", selected_skin)
	cfg.set_value("profile", "selected_back_acc", selected_back_acc)
	cfg.set_value("profile", "selected_headgear", selected_headgear)
	cfg.set_value("profile", "selected_hero_hair", selected_hero_hair)
	cfg.set_value("profile", "selected_hero_hair_color", selected_hero_hair_color)
	cfg.set_value("profile", "selected_hero_skin_tone", selected_hero_skin_tone)
	cfg.set_value("profile", "selected_chicken_skin", selected_chicken_skin)
	cfg.set_value("profile", "selected_chicken_hat", selected_chicken_hat)
	cfg.set_value("profile", "selected_chicken_outfit", selected_chicken_outfit)
	cfg.set_value("profile", "selected_mount_skin", selected_mount_skin)
	cfg.set_value("profile", "selected_mount_hair", selected_mount_hair)
	cfg.set_value("profile", "selected_partner_skin", selected_partner_skin)
	cfg.set_value("profile", "selected_partner_mount", selected_partner_mount)
	cfg.set_value("world", "solo_duo_partner", solo_duo_partner)
	cfg.set_value("world", "time_of_day", time_of_day)
	cfg.set_value("world", "match_pace", match_pace)
	cfg.set_value("world", "realm_modifier", active_realm_modifier)
	cfg.set_value("world", "bot_difficulty", bot_difficulty)
	cfg.set_value("graphics", "bloom_enabled", bloom_enabled)
	cfg.set_value("graphics", "shadow_quality", shadow_quality)
	cfg.set_value("career", "matches", career_matches)
	cfg.set_value("career", "wins", career_wins)
	cfg.set_value("career", "kills", career_kills)
	cfg.set_value("career", "assists", career_assists)
	cfg.set_value("career", "best_damage", career_best_damage)
	cfg.set_value("career", "boss_kills", career_boss_kills)
	cfg.set_value("career", "history", career_history)
	cfg.set_value("career", "class_stats", career_class_stats)
	cfg.set_value("progression", "account_xp", maxi(0, account_xp))
	cfg.set_value("progression", "account_level", maxi(1, account_level))
	cfg.set_value("progression", "class_mastery_xp", class_mastery_xp)
	cfg.set_value("progression", "selected_title_id", selected_title_id)
	cfg.set_value("progression", "unlocked_titles", unlocked_titles)
	cfg.set_value("progression", "completed_milestones", completed_milestones)
	cfg.set_value("progression", "career_mvp_badges", career_mvp_badges)
	cfg.set_value("progression", "career_forges", career_forges)
	cfg.set_value("progression", "career_shrines", career_shrines)
	cfg.set_value("progression", "career_biomes_max", career_biomes_max)
	cfg.set_value("progression", "career_biomes_total", career_biomes_total)
	cfg.set_value("progression", "career_starforged", career_starforged)
	cfg.set_value("progression", "career_elemental_combos", career_elemental_combos)
	cfg.set_value("progression", "career_perfect_dodges", career_perfect_dodges)
	cfg.set_value("progression", "career_bounties", career_bounties)
	cfg.set_value("progression", "career_contracts", career_contracts)
	cfg.set_value("progression", "explorer_stamps", explorer_stamps_collected)
	cfg.set_value("progression", "rotating_contracts", rotating_contract_state)
	cfg.set_value("progression", "progression_matches", progression_matches)
	cfg.set_value("progression", "progression_wins", progression_wins)
	cfg.set_value("progression", "progression_kills", progression_kills)
	cfg.set_value("progression", "progression_assists", progression_assists)
	cfg.set_value("progression", "progression_best_damage", progression_best_damage)
	_ensure_wardrobe_presets_size()
	cfg.set_value("locker", "favorites", locker_favorites)
	cfg.set_value("locker", "presets", wardrobe_presets)
	cfg.set_value("audio", "master_volume", clampf(master_volume, 0.0, 1.0))
	cfg.set_value("audio", "sfx_volume", clampf(sfx_volume, 0.0, 1.0))
	cfg.set_value("audio", "music_volume", clampf(music_volume, 0.0, 1.0))
	cfg.set_value("audio", "output_device", audio_output_device if not audio_output_device.is_empty() else "Default")
	cfg.set_value("controls", "mouse_sensitivity", clampf(mouse_sensitivity, MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY))
	cfg.set_value("gamepad", "sensitivity", clampf(gamepad_sensitivity, MIN_GAMEPAD_SENSITIVITY, MAX_GAMEPAD_SENSITIVITY))
	cfg.set_value("gamepad", "deadzone", clampf(gamepad_deadzone, MIN_GAMEPAD_DEADZONE, MAX_GAMEPAD_DEADZONE))
	cfg.set_value("gamepad", "invert_y", gamepad_invert_y)
	cfg.set_value("gamepad", "vibration", gamepad_vibration)
	cfg.set_value("gamepad", "glyph_style", gamepad_glyph_style if (gamepad_glyph_style in GAMEPAD_GLYPH_STYLES) else "auto")
	cfg.set_value("gameplay", "crosshair_style", crosshair_style if (crosshair_style in CROSSHAIR_STYLES) else "classic")
	cfg.set_value("gameplay", "crosshair_color_id", crosshair_color_id if CROSSHAIR_COLORS.has(crosshair_color_id) else "cream")
	cfg.set_value("gameplay", "base_fov", clampf(base_fov, MIN_BASE_FOV, MAX_BASE_FOV))
	cfg.set_value("gameplay", "invert_y", invert_y)
	cfg.set_value("gameplay", "auto_pickup_enabled", auto_pickup_enabled)
	cfg.set_value("gameplay", "show_perf_hud", show_perf_hud)
	cfg.set_value("gameplay", "hud_minimal", hud_minimal)
	cfg.set_value("gameplay", "damage_number_scale", clampf(damage_number_scale, MIN_DMG_NUM_SCALE, MAX_DMG_NUM_SCALE))
	cfg.set_value("gameplay", "ui_scale", clampf(ui_scale, MIN_UI_SCALE, MAX_UI_SCALE))
	cfg.set_value("gameplay", "preferred_drop_zone", String(get_drop_zone_preset(preferred_drop_zone).get("id", "random")))
	cfg.set_value("gameplay", "sky_drop_entry_enabled", sky_drop_entry_enabled)
	cfg.set_value("accessibility", "colorblind_mode", colorblind_mode if (colorblind_mode in COLORBLIND_MODES) else "normal")
	cfg.set_value("accessibility", "ui_language", ui_language if (ui_language in UI_LANGUAGES) else "th")
	cfg.set_value("accessibility", "screen_shake_scale", clampf(screen_shake_scale, 0.0, 1.0))
	cfg.set_value("keybinds", "custom_keybinds", custom_keybinds)
	var err := cfg.save(tmp_path)
	if err != OK:
		printerr("[GameConfig] Failed saving settings to %s (err=%d)" % [tmp_path, err])
		if FileAccess.file_exists(abs_tmp):
			DirAccess.remove_absolute(abs_tmp)
		return
	var had_prev_target := FileAccess.file_exists(abs_target)
	if had_prev_target:
		var bak_err := DirAccess.copy_absolute(abs_target, abs_bak)
		if bak_err != OK:
			printerr("[GameConfig] Warning: failed writing backup %s (err=%d)" % [bak_path, bak_err])
	var move_err := DirAccess.rename_absolute(abs_tmp, abs_target)
	if move_err != OK:
		var cp_err := DirAccess.copy_absolute(abs_tmp, abs_target)
		if cp_err == OK:
			DirAccess.remove_absolute(abs_tmp)
		else:
			printerr("[GameConfig] Failed replacing settings %s from %s (rename=%d copy=%d)" % [target_path, tmp_path, move_err, cp_err])
	if not had_prev_target and FileAccess.file_exists(abs_target):
		DirAccess.copy_absolute(abs_target, abs_bak)


func load_settings() -> Dictionary:
	var out := {
		"master_volume": master_volume,
		"sfx_volume": sfx_volume,
		"music_volume": music_volume,
		"output_device": audio_output_device,
		"mouse_sensitivity": mouse_sensitivity,
		"crosshair_style": crosshair_style,
		"crosshair_color_id": crosshair_color_id,
		"base_fov": base_fov,
		"invert_y": invert_y,
		"auto_pickup_enabled": auto_pickup_enabled,
		"show_perf_hud": show_perf_hud,
		"hud_minimal": hud_minimal,
		"damage_number_scale": damage_number_scale,
		"ui_scale": ui_scale,
		"preferred_drop_zone": preferred_drop_zone,
		"sky_drop_entry_enabled": sky_drop_entry_enabled
	}
	var target_path := get_settings_path()
	var bak_path := target_path + ".bak"
	var cfg := ConfigFile.new()
	var load_err: int = ERR_FILE_CORRUPT
	if FileAccess.file_exists(target_path):
		var raw_cfg_txt: String = FileAccess.get_file_as_string(target_path).strip_edges()
		if raw_cfg_txt.begins_with("[") and raw_cfg_txt.find("=") != -1:
			load_err = cfg.load(target_path)
	else:
		load_err = ERR_FILE_NOT_FOUND
	if load_err != OK or (cfg.get_sections().is_empty() and FileAccess.file_exists(bak_path)):
		var bak_cfg := ConfigFile.new()
		if FileAccess.file_exists(bak_path) and bak_cfg.load(bak_path) == OK and not bak_cfg.get_sections().is_empty():
			cfg = bak_cfg
			var abs_target := ProjectSettings.globalize_path(target_path)
			var abs_bak := ProjectSettings.globalize_path(bak_path)
			DirAccess.copy_absolute(abs_bak, abs_target)
		elif load_err != OK:
			sky_drop_entry_enabled = (career_matches == 0)
			out["sky_drop_entry_enabled"] = sky_drop_entry_enabled
			return out
	player_name = String(cfg.get_value("profile", "player_name", player_name))
	var cls := String(cfg.get_value("profile", "selected_class", selected_class))
	if CLASSES.has(cls):
		selected_class = cls
	var gen := String(cfg.get_value("profile", "selected_gender", selected_gender))
	selected_gender = "female" if gen == "female" else "male"
	selected_outfit = String(cfg.get_value("profile", "selected_outfit", selected_outfit))
	var sk := String(cfg.get_value("profile", "selected_skin", selected_skin))
	if SKINS.has(sk):
		selected_skin = sk
	var ba := String(cfg.get_value("profile", "selected_back_acc", selected_back_acc))
	for entry in BACK_ACCESSORIES:
		if String(entry["id"]) == ba:
			selected_back_acc = ba
			break
	var hg := String(cfg.get_value("profile", "selected_headgear", selected_headgear))
	for hge in HERO_HEADGEAR:
		if String(hge["id"]) == hg:
			selected_headgear = hg
			break
	var hh := String(cfg.get_value("profile", "selected_hero_hair", selected_hero_hair))
	for hhe in HERO_HAIRSTYLES:
		if String(hhe["id"]) == hh:
			selected_hero_hair = hh
			break
	var hhc := String(cfg.get_value("profile", "selected_hero_hair_color", selected_hero_hair_color))
	for hhce in HERO_HAIR_COLORS:
		if String(hhce["id"]) == hhc:
			selected_hero_hair_color = hhc
			break
	var hst := String(cfg.get_value("profile", "selected_hero_skin_tone", selected_hero_skin_tone))
	for hste in HERO_SKIN_TONES:
		if String(hste["id"]) == hst:
			selected_hero_skin_tone = hst
			break
	solo_duo_partner = bool(cfg.get_value("world", "solo_duo_partner", solo_duo_partner))
	var tod := String(cfg.get_value("world", "time_of_day", time_of_day))
	for t_entry in TIME_OF_DAY_PRESETS:
		if String(t_entry["id"]) == tod:
			time_of_day = tod
			break
	var mp := String(cfg.get_value("world", "match_pace", match_pace))
	if mp in ["standard", "blitz", "explore"]:
		match_pace = mp
	var rm := String(cfg.get_value("world", "realm_modifier", active_realm_modifier))
	if RealmModifierService.is_valid(rm):
		active_realm_modifier = rm
	var bd := String(cfg.get_value("world", "bot_difficulty", bot_difficulty))
	if BOT_DIFFICULTY_PRESETS.has(bd):
		bot_difficulty = bd
	var cs := String(cfg.get_value("profile", "selected_chicken_skin", selected_chicken_skin))
	if CHICKEN_SKINS.has(cs):
		selected_chicken_skin = cs
	var ch := String(cfg.get_value("profile", "selected_chicken_hat", selected_chicken_hat))
	for h_entry in CHICKEN_HATS:
		if String(h_entry["id"]) == ch:
			selected_chicken_hat = ch
			break
	var co := String(cfg.get_value("profile", "selected_chicken_outfit", selected_chicken_outfit))
	for o_entry in CHICKEN_OUTFITS:
		if String(o_entry["id"]) == co:
			selected_chicken_outfit = co
			break
	var ms := String(cfg.get_value("profile", "selected_mount_skin", selected_mount_skin))
	if MOUNT_SKINS.has(ms):
		selected_mount_skin = ms
	var mh := String(cfg.get_value("profile", "selected_mount_hair", selected_mount_hair))
	for mhe in MOUNT_HAIRSTYLES:
		if String(mhe["id"]) == mh:
			selected_mount_hair = mh
			break
	var ps := String(cfg.get_value("profile", "selected_partner_skin", selected_partner_skin))
	if SKINS.has(ps):
		selected_partner_skin = ps
	var pm := String(cfg.get_value("profile", "selected_partner_mount", selected_partner_mount))
	if MOUNT_SKINS.has(pm):
		selected_partner_mount = pm
	bloom_enabled = bool(cfg.get_value("graphics", "bloom_enabled", bloom_enabled))
	var sq := String(cfg.get_value("graphics", "shadow_quality", shadow_quality))
	if sq in ["low", "medium", "high"]:
		shadow_quality = sq
	career_matches = int(cfg.get_value("career", "matches", career_matches))
	career_wins = int(cfg.get_value("career", "wins", career_wins))
	career_kills = int(cfg.get_value("career", "kills", career_kills))
	career_assists = int(cfg.get_value("career", "assists", career_assists))
	career_best_damage = int(cfg.get_value("career", "best_damage", career_best_damage))
	var raw_bk: Variant = cfg.get_value("career", "boss_kills", {})
	career_boss_kills = {"titan": 0, "forest_stag": 0, "magma_colossus": 0, "frost_wyrm": 0, "sun_sphinx": 0}
	if raw_bk is Dictionary:
		for bk_entry in WORLD_BOSS_CODEX:
			var bk_id: String = String(bk_entry["id"])
			career_boss_kills[bk_id] = maxi(0, int((raw_bk as Dictionary).get(bk_id, 0)))
	var raw_hist = cfg.get_value("career", "history", [])
	career_history.clear()
	if raw_hist is Array:
		for item in raw_hist:
			if item is Dictionary:
				career_history.append(item)
				if career_history.size() >= CAREER_HISTORY_MAX:
					break
	var raw_cs = cfg.get_value("career", "class_stats", {})
	career_class_stats.clear()
	if raw_cs is Dictionary:
		for ck in (raw_cs as Dictionary).keys():
			if CLASSES.has(String(ck)) and (raw_cs as Dictionary)[ck] is Dictionary:
				career_class_stats[String(ck)] = ((raw_cs as Dictionary)[ck] as Dictionary).duplicate()
	var raw_fav = cfg.get_value("locker", "favorites", {})
	locker_favorites.clear()
	if raw_fav is Dictionary:
		for k in raw_fav.keys():
			if bool(raw_fav[k]):
				locker_favorites[String(k)] = true
	var raw_presets = cfg.get_value("locker", "presets", [])
	wardrobe_presets = []
	_ensure_wardrobe_presets_size()
	if raw_presets is Array:
		for pi in range(mini(WARDROBE_PRESET_SLOTS, raw_presets.size())):
			if raw_presets[pi] is Dictionary:
				wardrobe_presets[pi] = (raw_presets[pi] as Dictionary).duplicate()
	account_xp = maxi(0, int(cfg.get_value("progression", "account_xp", account_xp)))
	_recompute_account_level()
	var raw_cm: Variant = cfg.get_value("progression", "class_mastery_xp", {})
	class_mastery_xp = {"warrior": 0, "mage": 0, "hunter": 0, "assassin": 0}
	if raw_cm is Dictionary:
		for cid_key in ["warrior", "mage", "hunter", "assassin"]:
			class_mastery_xp[cid_key] = maxi(0, int((raw_cm as Dictionary).get(cid_key, 0)))
	var raw_ut: Variant = cfg.get_value("progression", "unlocked_titles", ["novice_chick"])
	unlocked_titles = ["novice_chick"]
	if raw_ut is Array:
		for ut_item in (raw_ut as Array):
			var ut_s: String = String(ut_item)
			if PRESTIGE_TITLES.has(ut_s) and not (ut_s in unlocked_titles):
				unlocked_titles.append(ut_s)
	var saved_tid: String = String(cfg.get_value("progression", "selected_title_id", "novice_chick"))
	selected_title_id = saved_tid if (PRESTIGE_TITLES.has(saved_tid) and is_title_unlocked(saved_tid)) else "novice_chick"
	var raw_ms: Variant = cfg.get_value("progression", "completed_milestones", [])
	completed_milestones.clear()
	if raw_ms is Array:
		for ms_item in (raw_ms as Array):
			var ms_s: String = String(ms_item)
			if not ms_s.is_empty() and not (ms_s in completed_milestones):
				completed_milestones.append(ms_s)
	var raw_mvp: Variant = cfg.get_value("progression", "career_mvp_badges", {})
	career_mvp_badges.clear()
	if raw_mvp is Dictionary:
		for bk in (raw_mvp as Dictionary).keys():
			var bcnt: int = int((raw_mvp as Dictionary)[bk])
			if bcnt > 0:
				career_mvp_badges[String(bk)] = bcnt
	career_forges = maxi(0, int(cfg.get_value("progression", "career_forges", career_forges)))
	career_shrines = maxi(0, int(cfg.get_value("progression", "career_shrines", career_shrines)))
	career_biomes_max = maxi(0, int(cfg.get_value("progression", "career_biomes_max", career_biomes_max)))
	career_biomes_total = maxi(0, int(cfg.get_value("progression", "career_biomes_total", career_biomes_total)))
	career_starforged = maxi(0, int(cfg.get_value("progression", "career_starforged", career_starforged)))
	career_elemental_combos = maxi(0, int(cfg.get_value("progression", "career_elemental_combos", career_elemental_combos)))
	career_perfect_dodges = maxi(0, int(cfg.get_value("progression", "career_perfect_dodges", career_perfect_dodges)))
	career_bounties = maxi(0, int(cfg.get_value("progression", "career_bounties", career_bounties)))
	career_contracts = maxi(0, int(cfg.get_value("progression", "career_contracts", career_contracts)))
	var raw_stamps: Variant = cfg.get_value("progression", "explorer_stamps", [])
	explorer_stamps_collected.clear()
	if raw_stamps is Array:
		for st_item in (raw_stamps as Array):
			var st_s := String(st_item)
			if not st_s.is_empty() and not (st_s in explorer_stamps_collected):
				explorer_stamps_collected.append(st_s)
	var raw_rot: Variant = cfg.get_value("progression", "rotating_contracts", {})
	rotating_contract_state = (raw_rot as Dictionary).duplicate() if (raw_rot is Dictionary) else {}
	progression_matches = maxi(0, int(cfg.get_value("progression", "progression_matches", progression_matches)))
	progression_wins = maxi(0, int(cfg.get_value("progression", "progression_wins", progression_wins)))
	progression_kills = maxi(0, int(cfg.get_value("progression", "progression_kills", progression_kills)))
	progression_assists = maxi(0, int(cfg.get_value("progression", "progression_assists", progression_assists)))
	progression_best_damage = maxi(0, int(cfg.get_value("progression", "progression_best_damage", progression_best_damage)))
	master_volume = clampf(float(cfg.get_value("audio", "master_volume", 1.0)), 0.0, 1.0)
	sfx_volume = clampf(float(cfg.get_value("audio", "sfx_volume", 1.0)), 0.0, 1.0)
	music_volume = clampf(float(cfg.get_value("audio", "music_volume", 0.85)), 0.0, 1.0)
	audio_output_device = String(cfg.get_value("audio", "output_device", "Default"))
	mouse_sensitivity = clampf(float(cfg.get_value("controls", "mouse_sensitivity", DEFAULT_MOUSE_SENSITIVITY)), MIN_MOUSE_SENSITIVITY, MAX_MOUSE_SENSITIVITY)
	gamepad_sensitivity = clampf(float(cfg.get_value("gamepad", "sensitivity", DEFAULT_GAMEPAD_SENSITIVITY)), MIN_GAMEPAD_SENSITIVITY, MAX_GAMEPAD_SENSITIVITY)
	gamepad_deadzone = clampf(float(cfg.get_value("gamepad", "deadzone", DEFAULT_GAMEPAD_DEADZONE)), MIN_GAMEPAD_DEADZONE, MAX_GAMEPAD_DEADZONE)
	gamepad_invert_y = bool(cfg.get_value("gamepad", "invert_y", false))
	gamepad_vibration = bool(cfg.get_value("gamepad", "vibration", true))
	var gp_gs := String(cfg.get_value("gamepad", "glyph_style", "auto")).strip_edges().to_lower()
	gamepad_glyph_style = gp_gs if (gp_gs in GAMEPAD_GLYPH_STYLES) else "auto"
	for gp_act in ["move_left", "move_right", "move_forward", "move_back"]:
		if InputMap.has_action(gp_act):
			InputMap.action_set_deadzone(gp_act, gamepad_deadzone)
	var ch_style := String(cfg.get_value("gameplay", "crosshair_style", "classic")).strip_edges().to_lower()
	crosshair_style = ch_style if (ch_style in CROSSHAIR_STYLES) else "classic"
	var ch_col := String(cfg.get_value("gameplay", "crosshair_color_id", "cream")).strip_edges().to_lower()
	crosshair_color_id = ch_col if CROSSHAIR_COLORS.has(ch_col) else "cream"
	base_fov = clampf(float(cfg.get_value("gameplay", "base_fov", DEFAULT_BASE_FOV)), MIN_BASE_FOV, MAX_BASE_FOV)
	invert_y = bool(cfg.get_value("gameplay", "invert_y", false))
	auto_pickup_enabled = bool(cfg.get_value("gameplay", "auto_pickup_enabled", true))
	show_perf_hud = bool(cfg.get_value("gameplay", "show_perf_hud", false))
	hud_minimal = bool(cfg.get_value("gameplay", "hud_minimal", true))
	damage_number_scale = clampf(float(cfg.get_value("gameplay", "damage_number_scale", DEFAULT_DMG_NUM_SCALE)), MIN_DMG_NUM_SCALE, MAX_DMG_NUM_SCALE)
	ui_scale = clampf(float(cfg.get_value("gameplay", "ui_scale", DEFAULT_UI_SCALE)), MIN_UI_SCALE, MAX_UI_SCALE)
	apply_ui_scale()
	var dz_id := String(cfg.get_value("gameplay", "preferred_drop_zone", "random")).strip_edges().to_lower()
	preferred_drop_zone = String(get_drop_zone_preset(dz_id).get("id", "random"))
	sky_drop_entry_enabled = bool(cfg.get_value("gameplay", "sky_drop_entry_enabled", career_matches == 0))
	var cb_raw := String(cfg.get_value("accessibility", "colorblind_mode", "normal")).strip_edges().to_lower()
	colorblind_mode = cb_raw if (cb_raw in COLORBLIND_MODES) else "normal"
	var lang_raw := String(cfg.get_value("accessibility", "ui_language", "th")).strip_edges().to_lower()
	ui_language = lang_raw if (lang_raw in UI_LANGUAGES) else "th"
	screen_shake_scale = clampf(float(cfg.get_value("accessibility", "screen_shake_scale", 1.0)), 0.0, 1.0)
	var raw_kb: Variant = cfg.get_value("keybinds", "custom_keybinds", {})
	custom_keybinds.clear()
	if raw_kb is Dictionary:
		for k_act in (raw_kb as Dictionary).keys():
			var act_s := String(k_act)
			var kc_v := int((raw_kb as Dictionary)[k_act])
			if get_default_keycode_for_action(act_s) != KEY_NONE and kc_v != KEY_NONE:
				custom_keybinds[act_s] = kc_v
	apply_custom_keybinds()
	out["colorblind_mode"] = colorblind_mode
	out["ui_language"] = ui_language
	out["custom_keybinds"] = custom_keybinds.duplicate()
	out["master_volume"] = master_volume
	out["sfx_volume"] = sfx_volume
	out["music_volume"] = music_volume
	out["output_device"] = audio_output_device
	out["mouse_sensitivity"] = mouse_sensitivity
	out["gamepad_sensitivity"] = gamepad_sensitivity
	out["gamepad_deadzone"] = gamepad_deadzone
	out["gamepad_invert_y"] = gamepad_invert_y
	out["gamepad_vibration"] = gamepad_vibration
	out["gamepad_glyph_style"] = gamepad_glyph_style
	out["crosshair_style"] = crosshair_style
	out["crosshair_color_id"] = crosshair_color_id
	out["base_fov"] = base_fov
	out["invert_y"] = invert_y
	out["auto_pickup_enabled"] = auto_pickup_enabled
	out["show_perf_hud"] = show_perf_hud
	out["hud_minimal"] = hud_minimal
	out["damage_number_scale"] = damage_number_scale
	out["ui_scale"] = ui_scale
	out["screen_shake_scale"] = screen_shake_scale
	out["preferred_drop_zone"] = preferred_drop_zone
	out["sky_drop_entry_enabled"] = sky_drop_entry_enabled
	gameplay_settings_changed.emit()
	return out


func _ensure_input_map() -> void:
	_add_key_action("move_forward", [KEY_W, KEY_UP])
	_add_key_action("move_back", [KEY_S, KEY_DOWN])
	_add_key_action("move_left", [KEY_A, KEY_LEFT])
	_add_key_action("move_right", [KEY_D, KEY_RIGHT])
	_add_key_action("jump", [KEY_SPACE])
	_add_mouse_action("fire", [MOUSE_BUTTON_LEFT])
	_add_mouse_action("aim", [MOUSE_BUTTON_RIGHT])
	_add_key_action("interact", [KEY_E])
	_add_key_action("disenchant", [KEY_X])
	_add_key_action("mount", [KEY_Z])
	_add_key_action("mount_walk", [KEY_ALT, KEY_CTRL])
	_add_key_action("tactical_slide", [KEY_CTRL])
	_add_key_action("ability_movement", [KEY_SHIFT])
	_add_key_action("ability_combat", [KEY_Q])
	_add_key_action("tactical_special", [KEY_F])
	_add_key_action("ability_rune", [KEY_C])
	_add_key_action("ability_overcharge", [KEY_R])
	_add_key_action("potion_hp", [KEY_1])
	_add_key_action("potion_armor", [KEY_2])
	_add_key_action("perk_pick_1", [KEY_3, KEY_F5])
	_add_key_action("perk_pick_2", [KEY_4, KEY_F6])
	_add_key_action("perk_pick_3", [KEY_5, KEY_F7])
	_add_key_action("ping", [KEY_G])
	_add_mouse_action("ping", [MOUSE_BUTTON_MIDDLE])
	_add_key_action("emote", [KEY_T])
	_add_key_action("duo_synergy", [KEY_U])
	_add_key_action("camera_shoulder", [KEY_Y, KEY_QUOTELEFT])
	# Optional legacy/rebindable quick-key aliases (kept off primary Combat HUD; also accessible via [G] Ping Wheel & [T] Utility Wheel)
	_add_key_action("share_supplies", [KEY_K])
	_add_key_action("inspect_weapon", [KEY_V])
	_add_key_action("deploy_campfire", [KEY_B])
	_add_key_action("quick_help", [KEY_H])
	_add_key_action("walk_toggle", [KEY_CAPSLOCK])
	_add_key_action("photo_mode", [KEY_F9])
	_add_key_action("toggle_map", [KEY_M, KEY_TAB])
	_add_key_action("pause", [KEY_ESCAPE])
	_ensure_gamepad_input_map()


func _ensure_gamepad_input_map() -> void:
	# Left Stick locomotion + triggers
	_add_joy_axis_action("move_left", JOY_AXIS_LEFT_X, -1.0, gamepad_deadzone)
	_add_joy_axis_action("move_right", JOY_AXIS_LEFT_X, 1.0, gamepad_deadzone)
	_add_joy_axis_action("move_forward", JOY_AXIS_LEFT_Y, -1.0, gamepad_deadzone)
	_add_joy_axis_action("move_back", JOY_AXIS_LEFT_Y, 1.0, gamepad_deadzone)
	_add_joy_axis_action("fire", JOY_AXIS_TRIGGER_RIGHT, 1.0, 0.25)
	_add_joy_axis_action("aim", JOY_AXIS_TRIGGER_LEFT, 1.0, 0.22)
	# Face buttons, bumpers, stick clicks & D-Pad
	_add_joy_button_action("jump", [JOY_BUTTON_A])
	_add_joy_button_action("tactical_slide", [JOY_BUTTON_B])
	_add_joy_button_action("interact", [JOY_BUTTON_X])
	_add_joy_button_action("mount", [JOY_BUTTON_Y])
	_add_joy_button_action("ability_movement", [JOY_BUTTON_LEFT_SHOULDER])
	_add_joy_button_action("ability_combat", [JOY_BUTTON_RIGHT_SHOULDER])
	_add_joy_button_action("tactical_special", [JOY_BUTTON_LEFT_STICK])
	_add_joy_button_action("ping", [JOY_BUTTON_RIGHT_STICK])
	_add_joy_button_action("potion_hp", [JOY_BUTTON_DPAD_UP])
	_add_joy_button_action("potion_armor", [JOY_BUTTON_DPAD_DOWN])
	_add_joy_button_action("ability_rune", [JOY_BUTTON_DPAD_LEFT])
	_add_joy_button_action("ability_overcharge", [JOY_BUTTON_DPAD_RIGHT])
	_add_joy_button_action("toggle_map", [JOY_BUTTON_BACK])
	_add_joy_button_action("pause", [JOY_BUTTON_START])


func _add_joy_button_action(action_name: String, buttons: Array) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name)
	for b in buttons:
		var ev := InputEventJoypadButton.new()
		ev.button_index = b
		ev.device = -1
		if not InputMap.action_has_event(action_name, ev):
			InputMap.action_add_event(action_name, ev)


func _add_joy_axis_action(action_name: String, axis: JoyAxis, axis_sign: float, dz: float = 0.16) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name, dz)
	else:
		InputMap.action_set_deadzone(action_name, dz)
	var ev := InputEventJoypadMotion.new()
	ev.axis = axis
	ev.axis_value = axis_sign
	ev.device = -1
	if not InputMap.action_has_event(action_name, ev):
		InputMap.action_add_event(action_name, ev)


func _add_key_action(action_name: String, keys: Array) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		if not InputMap.action_has_event(action_name, ev):
			InputMap.action_add_event(action_name, ev)


func _add_mouse_action(action_name: String, buttons: Array) -> void:
	if not InputMap.has_action(action_name):
		InputMap.add_action(action_name)
	for b in buttons:
		var ev := InputEventMouseButton.new()
		ev.button_index = b
		if not InputMap.action_has_event(action_name, ev):
			InputMap.action_add_event(action_name, ev)


var runtime_terrain_cache: Dictionary = {}
var runtime_terrain_cache_order: Array[int] = []
var runtime_flora_cache: Dictionary = {}
var runtime_flora_cache_order: Array[int] = []
var runtime_material_cache: Dictionary = {}


func clear_runtime_terrain_cache() -> void:
	runtime_terrain_cache.clear()
	runtime_terrain_cache_order.clear()


func clear_runtime_flora_cache() -> void:
	runtime_flora_cache.clear()
	runtime_flora_cache_order.clear()


func clear_runtime_material_cache() -> void:
	runtime_material_cache.clear()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_EXIT_TREE:
		clear_runtime_terrain_cache()
		clear_runtime_flora_cache()
		clear_runtime_material_cache()
