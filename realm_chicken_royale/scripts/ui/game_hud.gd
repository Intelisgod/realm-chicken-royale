extends Control

const MapNameLayout := preload("res://scripts/ui/map_name_layout.gd")

signal return_to_menu_requested
signal play_again_requested
signal resume_requested

const UI_ICON_DIR := "res://assets/ui/icons/"
const SKILL_SLOT_SHADER := preload("res://assets/shaders/skill_slot.gdshader")
const ITEM_CARD_SHADER := preload("res://assets/shaders/item_card.gdshader")
const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")

const ISLAND_BLESSING_META := {
	"meadow_renewal": {"icon": "🌿", "title": "พรทุ่งหญ้าฟื้นฟู", "title_en": "Meadow Renewal", "desc": "+30 HP/s นอกต่อสู้ • +12% ไว", "desc_en": "+30 HP/s OOC • +12% Speed", "col": Color(0.56, 0.98, 0.72), "border": Color(0.306, 0.549, 0.384)},
	"frost_ward": {"icon": "❄️", "title": "พรเกราะเหมันต์", "title_en": "Frost Ward", "desc": "-35% ดาเมจหมอก • +15% ม้าไว", "desc_en": "-35% Storm DMG • +15% Mount Spd", "col": Color(0.68, 0.94, 1.0), "border": Color(0.294, 0.561, 0.722)},
	"autumn_gale": {"icon": "🍃", "title": "พรสายลมใบไม้ร่วง", "title_en": "Autumn Gale", "desc": "+14% ไว • +15% กระโดด", "desc_en": "+14% Speed • +15% Jump", "col": Color(1.0, 0.90, 0.52), "border": Color(0.851, 0.620, 0.196)},
	"oasis_sunburst": {"icon": "☀️", "title": "พรโอเอซิสสุริยัน", "title_en": "Oasis Sunburst", "desc": "+14% รีสกิล • เรดาร์ 110m", "desc_en": "+14% Skill CD • 110m Radar", "col": Color(1.0, 0.88, 0.44), "border": Color(0.851, 0.620, 0.196)},
	"caldera_ember": {"icon": "🔥", "title": "พรเตาไฟคัลซิเฟอร์", "title_en": "Caldera Ember", "desc": "หลอมไว +25% • ร่อนไว +22%", "desc_en": "+25% Forge Spd • +22% Glide", "col": Color(1.0, 0.66, 0.32), "border": Color(0.922, 0.431, 0.165)}
}

const PERK_EN_DESC := {
	"vampiric_edge": "Restore +12% of all damage dealt as HP",
	"swift_wind": "+15% permanent run & mount speed",
	"arcane_haste": "-20% permanent skill & rune cooldowns",
	"titan_plating": "+350 Max Armor & restore +350 Armor now",
	"crit_mastery": "+14% permanent weapon & ability damage",
	"tempo_stride": "+10% attack speed & -15% move skill CD on hit",
	"phoenix_heart": "+300 Max HP healed now & 30% faster Chicken revive",
	"frost_rounds": "Weapon hits chill enemies (-30% speed for 1.8s)"
}

const SKILL_EN_DESC := {
	"Heroic Leap": "Leap & slam the ground for 185 DMG",
	"Throwing Axe": "Hurl a heavy axe for 360 DMG",
	"Soar": "Soar skyward along your camera aim",
	"Fireball": "Launch an explosive 390 DMG AoE fireball",
	"Blink": "Instantly teleport forward through danger",
	"Concussion Bomb": "Knockback blast dealing 270 DMG",
	"Dodge Roll": "Tactical roll + brief sprint burst",
	"Blast Arrow": "Explosive AoE arrow dealing 350 DMG"
}

const RUNE_EN_DESC := {
	"shield_ward": "+450 Armor & -30% DMG taken for 4.5s",
	"frost_nova": "8.5m frost blast (240 DMG + 45% slow for 4s)",
	"phoenix_feather": "-40% Chicken revive time & +320 HP + 4s sprint",
	"spirit_lantern_ward": "Place lantern healing +90 HP/s for 5s (6.5m, heals partner)",
	"gale_wind_surge": "Launch +14.5m skyward with instant Glider & +20% speed for 4s"
}

const TACTICAL_EN_DESC := {
	"warrior": "Raise shield (-35% DMG for 1s) & knock back nearby foes",
	"mage": "7m Arcane wave knocks foes back & grants +12% Overcharge",
	"hunter": "Reveal enemies within 55m for 6s (shared with partner)",
	"assassin": "6.5m smoke veil for 3.5s (+18% speed & breaks bot lock)"
}

const BIOME_DISPLAY_META := {
	"alpine_snow": {"icon": "❄️", "thai": "ยอดเขาหิมะอัลไพน์", "en": "FROSTPEAK ALPINE", "col": Color(0.76, 0.94, 1.0)},
	"autumn_sunstone": {"icon": "🍂", "thai": "หุบเขาใบไม้ร่วง", "en": "SUNSTONE AUTUMN", "col": Color(1.0, 0.84, 0.52)},
	"emerald_meadow": {"icon": "🌿", "thai": "ทุ่งหญ้ามรกต", "en": "EMERALD MEADOWS", "col": Color(0.68, 0.98, 0.74)},
	"desert_oasis": {"icon": "☀️", "thai": "โอเอซิสทรายทอง", "en": "GOLDEN DUNES OASIS", "col": Color(1.0, 0.88, 0.44)},
	"ancient_forest": {"icon": "🌲", "thai": "ป่าวิญญาณโบราณ", "en": "ANCIENT SPIRIT FOREST", "col": Color(0.56, 0.98, 0.84)},
	"volcanic_caldera": {"icon": "🌋", "thai": "ปล่องภูเขาไฟคัลซิเฟอร์", "en": "CALCIFER CALDERA", "col": Color(1.0, 0.56, 0.24)},
	"coastal_beach": {"icon": "🏖️", "thai": "ชายหาดลมทะเล", "en": "COASTAL SHORES", "col": Color(0.96, 0.90, 0.68)}
}

const MAP_BIOME_BADGE_SPECS: Array[Dictionary] = [
	{"id": "meadows", "label": "🌿 ทุ่งหญ้า"},
	{"id": "alpine_snow", "label": "❄️ หิมะ"},
	{"id": "sunstone_autumn", "label": "🍂 ใบไม้ร่วง"},
	{"id": "desert_oasis", "label": "🏜️ โอเอซิส"},
	{"id": "ancient_forest", "label": "🌲 ป่าวิญญาณ"},
	{"id": "volcanic_caldera", "label": "🌋 ภูเขาไฟ"}
]


static func get_biome_display_name(biome_id: String, include_icon: bool = true) -> String:
	var meta: Dictionary = BIOME_DISPLAY_META.get(biome_id, BIOME_DISPLAY_META["emerald_meadow"])
	var name_txt: String = String(meta.get("en", meta["thai"])) if GameConfig.ui_language == "en" else String(meta["thai"])
	return ("%s %s" % [String(meta["icon"]), name_txt]) if include_icon else name_txt

var _world: Node = null
var _player: PlayerController = null

var _alive_lbl: Label
var _zone_lbl: Label
var _zone_pill_style: StyleBoxFlat
var _supply_pill: PanelContainer
var _supply_lbl: Label
var _event_pill: PanelContainer
var _event_lbl: Label
var _weather_pill: PanelContainer
var _weather_lbl: Label
var _weather_pill_style: StyleBoxFlat
var _weather_status_wrap: HBoxContainer
var _weather_status_pill: PanelContainer
var _weather_status_lbl: Label
var _weather_status_style: StyleBoxFlat
var _high_ground_badge: PanelContainer
var _high_ground_lbl: Label
var _high_ground_style: StyleBoxFlat
var _high_ground_was_visible: bool = false
var _high_ground_sfx_last_ms: int = 0
var _scroll_pill: PanelContainer
var _scroll_lbl: Label
var _scroll_pill_style: StyleBoxFlat
var _overcharge_panel: PanelContainer
var _overcharge_style: StyleBoxFlat
var _overcharge_bar: ProgressBar
var _overcharge_fill: StyleBoxFlat
var _overcharge_lbl: Label
var _contract_pill: PanelContainer
var _contract_lbl: Label
var _bounty_tracker_panel: PanelContainer
var _bounty_tracker_style: StyleBoxFlat
var _bounty_tracker_lbl: Label
var _champion_streak_pill: PanelContainer
var _champion_streak_style: StyleBoxFlat
var _champion_streak_lbl: Label
var _sky_momentum_pill: PanelContainer
var _sky_momentum_style: StyleBoxFlat
var _sky_momentum_lbl: Label
var _heartbeat_cd: float = 0.0
var _forge_prog_pill: PanelContainer
var _forge_prog_lbl: Label
var _forge_prog_bar: ProgressBar
var _partner_panel: PanelContainer
var _partner_lbl: Label
var _partner_hp: ProgressBar
var _partner_arm: ProgressBar
var _partner_potion_lbl: Label
var _partner_status_icons_lbl: Label
var _spectator_ping_row: HBoxContainer
var _spectator_ping_danger_btn: Button
var _spectator_ping_forge_btn: Button
var _duel_countdown_panel: PanelContainer
var _duel_countdown_big_lbl: Label
var _duel_countdown_sub_lbl: Label
var _duel_swap_class_btns: Dictionary = {}
var _duel_swap_rune_btns: Dictionary = {}
var _duel_countdown_cursor_active: bool = false
var _quick_help_panel: PanelContainer
var _quick_help_lbl: Label
var _first_match_guide_panel: PanelContainer
var _first_match_guide_timer: float = 0.0
var _first_match_guide_dismissed: bool = false
var _onboarding_hdr_lbl: Label
var _onboarding_step_lbl: Label
var _onboarding_steps_done: Dictionary = {}
const ONBOARDING_STEPS := [
	{"id": "loot", "label": "1/5 เปิดหีบหรือเก็บไอเทม [{interact}]", "en": "1/5 Open a chest or loot an item [{interact}]"},
	{"id": "disenchant", "label": "2/5 ย่อยไอเทมเป็น Shards [{disenchant}]", "en": "2/5 Disenchant loot into Shards [{disenchant}]"},
	{"id": "forge", "label": "3/5 หลอมอาวุธ/ยาที่เตา Forge (ดูเข็มทิศ)", "en": "3/5 Craft gear/potions at a Forge (check compass)"},
	{"id": "combat_chicken", "label": "4/5 ปะทะศัตรู หรือหนีรอดร่างไก่", "en": "4/5 Fight a rival or survive Chicken form"},
	{"id": "safe_zone", "label": "5/5 เคลื่อนที่เข้าวงปลอดภัย (เขตขาว)", "en": "5/5 Rotate into the Safe Zone (white ring)"}
]
var _channel_panel: PanelContainer
var _channel_style: StyleBoxFlat
var _channel_lbl: Label
var _channel_bar: ProgressBar
var _channel_fill: StyleBoxFlat

var _feed_vbox: VBoxContainer
var _prompt_panel: PanelContainer
var _prompt_lbl: Label
var _prompt_cmp_lbl: Label  # weapon comparison: second line of the pickup prompt
var _base_interaction_prompt: String = ""
var _chicken_banner: PanelContainer
var _chicken_lbl: Label
var _chicken_bar: ProgressBar
var _chicken_dash_pill: PanelContainer
var _chicken_dash_style: StyleBoxFlat
var _chicken_dash_lbl: Label
var _streak_banner: PanelContainer
var _streak_lbl: Label
var _multikill_bar: ProgressBar
var _streak_tween: Tween = null
var _boss_panel: PanelContainer
var _boss_panel_style: StyleBoxFlat
var _boss_lbl: Label
var _boss_bar: ProgressBar
var _boss_contrib_lbl: Label
var show_boss_bar_forced: bool = false
var _perk_draft_panel: PanelContainer
var _perk_draft_btns: Array[Button] = []
var _active_perks_lbl: Label
var _storm_phase_banner: PanelContainer
var _storm_phase_lbl: Label
var _storm_phase_tween: Tween = null
var _zone_banner: PanelContainer
var _zone_banner_lbl: Label
var _zone_banner_tween: Tween = null
var _duel_banner: PanelContainer
var _duel_banner_lbl: Label
var _duel_banner_tween: Tween = null
var _forge_threat_banner: PanelContainer
var _forge_threat_lbl: Label
var _forge_threat_tween: Tween = null
var _final_showdown_banner: PanelContainer
var _final_showdown_lbl: Label
var _final_showdown_tween: Tween = null
var _boss_enrage_banner: PanelContainer
var _boss_enrage_lbl: Label
var _photo_hidden_label3ds: Array[Label3D] = []
var _boss_enrage_tween: Tween = null
var _sky_drop_banner: PanelContainer
var _sky_drop_lbl: Label
var _sky_drop_tween: Tween = null
var _duel_scoreboard_panel: PanelContainer
var _duel_scoreboard_style: StyleBoxFlat
var _duel_scoreboard_lbl: Label
var _duel_scoreboard_is_match_point: bool = false
var _duel_scoreboard_last_txt: String = ""
var _duel_scoreboard_preview_info: Dictionary = {}
var force_duel_scoreboard_preview: bool = false:
	set(v):
		force_duel_scoreboard_preview = v
		_update_duel_scoreboard_panel()
var _sandbox_panel: PanelContainer
var _sandbox_style: StyleBoxFlat
var _sandbox_hdr_lbl: Label
var _sandbox_collapse_btn: Button
var _sandbox_body: VBoxContainer
var _sandbox_class_btns: Dictionary = {}
var _sandbox_tier_btn: Button
var _sandbox_refill_btn: Button
var _sandbox_tod_btn: Button
var _sandbox_weather_btn: Button
var _sandbox_bot_btn: Button
var _sandbox_mutator_btn: Button
var _sandbox_collapsed: bool = false
var _sandbox_sparring_active: bool = false
var _sandbox_last_cls: String = ""
var _sandbox_last_bot_state: int = -1
var force_sandbox_preview: bool = false:
	set(v):
		force_sandbox_preview = v
		_update_practice_sandbox_panel()
var _safe_zone_guide_panel: PanelContainer
var _safe_zone_guide_lbl: Label
var _safe_zone_guide_style: StyleBoxFlat
var force_safe_zone_guide_preview: bool = false
var _partner_edge_indicator: PanelContainer
var _partner_edge_lbl: Label
var _partner_edge_style: StyleBoxFlat
var _top_left_dock: VBoxContainer
var _top_right_dock: VBoxContainer
var _bot_left_panel: PanelContainer
var _bottom_right_dock: VBoxContainer
var _loot_toast_container: VBoxContainer
var _unified_buff_tray: HBoxContainer
var _last_buff_expire_tick_ms: int = 0
var _hud_shards_tag_lbl: Label
var _hp_pot_key_lbl: Label
var _hp_pot_cap_lbl: Label
var _arm_pot_key_lbl: Label
var _arm_pot_cap_lbl: Label
var _campfire_key_lbl: Label
var _campfire_cap_lbl: Label
var _help_hint_lbl: Label
var _cozy_clean_hud_btn: Button
var _cozy_clean_restore_pill: PanelContainer
var _cozy_clean_restore_btn: Button
var _map_hdr_lbl: Label
var _map_layer_hdr_lbl: Label
var _map_legend_foot_lbl: Label
var _stamp_book_toggle_btn: Button
var _stamp_book_panel: PanelContainer
var _stamp_book_hdr_lbl: Label
var _stamp_book_sub_lbl: Label
var _stamp_book_grid: GridContainer
var _stamp_book_close_btn: Button
var _stamp_book_open: bool = false
var _leader_hdr_lbl: Label
var _perk_draft_hdr_lbl: Label
var _harmony_tray_chip: PanelContainer
var _harmony_tray_lbl: Label
var _harmony_tray_style: StyleBoxFlat
var _ember_rush_tray_chip: PanelContainer
var _ember_rush_tray_lbl: Label
var _ember_rush_tray_style: StyleBoxFlat
var _storm_warn: Label
var _top_center_box: VBoxContainer

const CROSSHAIR_STYLE_LIST := ["classic", "dot", "star", "cross"]
const CROSSHAIR_COLOR_ID_LIST := ["cream", "emerald", "cyan", "gold", "coral"]
const CROSSHAIR_STYLE_LABELS := {
	"classic": "🎯 เป้า: คลาสสิก",
	"dot": "🎯 เป้า: จุดแม่นยำ",
	"star": "🎯 เป้า: ดาวจิบลิ",
	"cross": "🎯 เป้า: กากบาท"
}
const CROSSHAIR_COLOR_LABELS := {
	"cream": "🎨 สี: ครีม",
	"emerald": "🎨 สี: มรกต",
	"cyan": "🎨 สี: ฟ้าใส",
	"gold": "🎨 สี: ทอง",
	"coral": "🎨 สี: ปะการัง"
}
const CROSSHAIR_COLOR_MAP_FALLBACK := {
	"cream": Color(0.985, 0.960, 0.895),
	"emerald": Color(0.32, 0.96, 0.62),
	"cyan": Color(0.34, 0.90, 1.0),
	"gold": Color(1.0, 0.84, 0.28),
	"coral": Color(1.0, 0.46, 0.42)
}

static var _ui_tex_cache: Dictionary = {}


static func _get_ui_tex(icon_name: String) -> Texture2D:
	if icon_name.is_empty():
		return null
	if _ui_tex_cache.has(icon_name):
		return _ui_tex_cache[icon_name] as Texture2D
	var path := UI_ICON_DIR + icon_name + ".png"
	var tex := ResourceLoader.load(path) as Texture2D
	_ui_tex_cache[icon_name] = tex
	return tex


static func _get_skill_icon_key(class_id: String, slot_kind: String) -> String:
	if slot_kind == "mount":
		return "skill_mount"
	if slot_kind == "ping":
		return "skill_ping"
	if slot_kind == "tactical":
		match class_id:
			"warrior": return "rune_shield_ward"
			"mage": return "rune_frost_nova"
			"hunter": return "rune_phoenix_feather"
			"assassin": return "skill_assassin_blink"
			_: return "rune_shield_ward"
	if slot_kind == "move":
		match class_id:
			"warrior": return "skill_warrior_leap"
			"mage": return "skill_mage_soar"
			"assassin": return "skill_assassin_blink"
			"hunter": return "skill_hunter_dodge"
			_: return "skill_warrior_leap"
	match class_id:
		"warrior": return "skill_warrior_axe"
		"mage": return "skill_mage_fireball"
		"assassin": return "skill_assassin_bomb"
		"hunter": return "skill_hunter_blast"
		_: return "skill_warrior_axe"


var _bot_left_style: StyleBoxFlat
var _class_crest: ClassCrestIcon
var _weapon_card_bg: ColorRect
var _weapon_card_bezel: BeveledSocketFrame
var _weapon_icon: TextureRect
var _weapon_stars_lbl: Label
var _hp_bar: SegmentedVitalsBar
var _arm_bar: SegmentedVitalsBar
var _shards_lbl: Label
var _vault_key_badge: PanelContainer
var _vault_key_lbl: Label
var _weapon_lbl: Label
var _rarity_pill: PanelContainer
var _rarity_pill_style: StyleBoxFlat
var _rarity_lbl: Label
var _starforged_badge: PanelContainer
var _starforged_style: StyleBoxFlat
var _starforged_lbl: Label
var _passive_lbl: Label
var _hp_pot_pill: Control
var _hp_pot_bezel: BeveledSocketFrame
var _hp_pot_lbl: Label
var _arm_pot_pill: Control
var _arm_pot_bezel: BeveledSocketFrame
var _arm_pot_lbl: Label
var _campfire_pill: Control
var _campfire_bezel: BeveledSocketFrame
var _campfire_lbl: Label
var _potion_lbl: Label

var _ab_move_lbl: Label
var _ab_combat_lbl: Label
var _ab_tactical_lbl: Label
var _ab_rune_lbl: Label
var _ab_mount_lbl: Label
var _ab_ping_lbl: Label
var _ab_move_bar: ProgressBar
var _ab_combat_bar: ProgressBar
var _ab_tactical_bar: ProgressBar
var _ab_rune_bar: ProgressBar
var _ab_mount_bar: ProgressBar
var _ab_ping_bar: ProgressBar
var _ab_cards: Array[Dictionary] = []
var _ab_tactical_card: Dictionary = {}
var _ab_tactical_slot: Control
var _skill_bar_panel: PanelContainer
var _spectator_hud_panel: PanelContainer
var _spectator_hud_style: StyleBoxFlat
var _spectator_top_lbl: Label
var _spectator_revive_pill: PanelContainer
var _spectator_revive_style: StyleBoxFlat
var _spectator_revive_lbl: Label
var _spectator_hint_lbl: Label
var force_spectator_preview: bool = false
var _spectator_preview_info: Dictionary = {}
var _buff_pill: PanelContainer
var _buff_pill_style: StyleBoxFlat
var _buff_lbl: Label
var _camp_feast_pill: PanelContainer
var _camp_feast_style: StyleBoxFlat
var _camp_feast_lbl: Label
var _storm_ward_pill: PanelContainer
var _storm_ward_style: StyleBoxFlat
var _storm_ward_lbl: Label
var _frost_blessing_pill: PanelContainer
var _frost_blessing_style: StyleBoxFlat
var _frost_blessing_lbl: Label
var _sun_sphinx_blessing_pill: PanelContainer
var _sun_sphinx_blessing_style: StyleBoxFlat
var _sun_sphinx_blessing_lbl: Label
var _duo_synergy_pill: PanelContainer
var _duo_synergy_style: StyleBoxFlat
var _duo_synergy_lbl: Label
var _festival_vigor_pill: PanelContainer
var _festival_vigor_style: StyleBoxFlat
var _festival_vigor_lbl: Label
var _glider_prompt_panel: PanelContainer
var _glider_prompt_style: StyleBoxFlat
var _glider_prompt_lbl: Label
var _form_action_banner: PanelContainer
var _form_action_style: StyleBoxFlat
var _form_action_lbl: Label
var _training_dps_panel: PanelContainer
var _training_dps_style: StyleBoxFlat
var _training_dps_title_lbl: Label
var _training_dps_val_lbl: Label
var _training_dps_last_lbl: Label
var _training_dps_badge_pill: PanelContainer
var _training_dps_badge_style: StyleBoxFlat
var _training_dps_badge_lbl: Label
var _training_dps_idle_timer: float = 0.0
var _emote_wheel: EmoteWheelView
var _ping_wheel: PingWheelView

var _crosshair: Control
var _damage_overlay: Control
var _hit_vignette_alpha: float = 0.0
var _hit_vignette_color: Color = Color(0.788, 0.357, 0.282)
var _storm_warn_pulse_alpha: float = 0.0
var _damage_arcs: Array[Dictionary] = []
var _hitmarker_timer: float = 0.0
var _hitmarker_col: Color = Color(0.98, 0.95, 0.89)
var _hitmarker_is_crit: bool = false
var _high_ground_hit_timer: float = 0.0
var _crosshair_bloom: float = 0.0
var _armor_break_burst_timer: float = 0.0
var _chicken_knock_burst_timer: float = 0.0
var _elemental_ring_timer: float = 0.0
var _elemental_ring_col: Color = Color(0.62, 0.96, 1.0)
var _wind_step_flash_timer: float = 0.0
var _speed_lines_alpha: float = 0.0
var _combat_popups: Array[Dictionary] = []

var _target_preview_panel: PanelContainer
var _target_preview_style: StyleBoxFlat
var _target_class_badge: PanelContainer
var _target_class_style: StyleBoxFlat
var _target_class_lbl: Label
var _target_name_lbl: Label
var _target_prime_badge: PanelContainer
var _target_prime_style: StyleBoxFlat
var _target_prime_lbl: Label
var _target_dmg_lbl: Label
var _target_arm_bar: ProgressBar
var _target_arm_bg: StyleBoxFlat
var _target_arm_fill: StyleBoxFlat
var _target_hp_bar: ProgressBar
var _target_hp_fill: StyleBoxFlat
var _target_preview_victim: Object = null
var _target_preview_victim_id: int = 0
var _target_preview_cum_dmg: float = 0.0
var _target_preview_timer: float = 0.0
var _target_preview_break_flash: float = 0.0
var _target_preview_armor_broke: bool = false
var _minimap: Control
var _compass: Control
var _photo_mode_hud: bool = false
var _hud_chrome_nodes: Array[CanvasItem] = []
var _map_overlay: Control
var _full_map: Control
var _map_status_lbl: Label
var _map_scenic_toggle: CheckBox
var _map_preset_btns: Dictionary = {}
var _map_layer_sub_lbl: Label
var _leader_panel: PanelContainer
var _leader_lbls: Array[Label] = []
var _map_biome_card: PanelContainer
var _map_biome_style: StyleBoxFlat
var _map_biome_hdr_lbl: Label
var _map_biome_badges: Dictionary = {}
var _map_biome_stats_lbl: Label
var _pause_leader_panel: PanelContainer
var _pause_leader_lbls: Array[Label] = []

var _pause_overlay: Control
var _pause_title_lbl: Label
var _pause_resume_btn: Button
var _pause_quit_btn: Button
var _pause_passive_lbl: Label
var _result_again_btn: Button
var _result_menu_btn: Button
var _last_compass_sig: String = ""
var _last_crosshair_sig: String = ""
var _last_ability_sig: String = ""
var _hud_dirty_redraws_skipped: int = 0
var _pause_keybinds_box: VBoxContainer
var _pause_right_tab: String = "controls"
var _pause_controls_tab_btn: Button
var _pause_a11y_tab_btn: Button
var _pause_controls_hdr_lbl: Label
var _pause_a11y_panel: VBoxContainer
var _pause_a11y_hdr_lbl: Label
var _pause_cb_lbl: Label
var _pause_cb_opt: OptionButton
var _pause_lang_lbl: Label
var _pause_lang_opt: OptionButton
var _pause_kb_reset_btn: Button
var _pause_kb_swap_lbl: Label
var _pause_kb_grid: GridContainer
var _pause_kb_buttons: Dictionary = {}
var _pause_kb_labels: Dictionary = {}
var _pause_listening_keybind_action: String = ""
var _pause_sens_lbl: Label
var _pause_master_lbl: Label
var _pause_sfx_lbl: Label
var _pause_music_lbl: Label
var _pause_shadow_lbl: Label
var _pause_fov_lbl: Label
var _pause_uis_lbl: Label
var _pause_leader_hdr_lbl: Label
var _perf_hud_panel: PanelContainer
var _perf_hud_lbl: Label
var _perf_hud_visible: bool = false
var _perf_hud_accum: float = 0.0
var _perf_hud_check: CheckButton
var _sens_slider: HSlider
var _sens_val_lbl: Label
var _master_slider: HSlider
var _master_val_lbl: Label
var _sfx_slider: HSlider
var _sfx_val_lbl: Label
var _ui_scale_slider: HSlider
var _ui_scale_val_lbl: Label
var _music_slider: HSlider
var _music_val_lbl: Label
var _bloom_check: CheckButton
var _shadow_opt: OptionButton
var _pause_xhair_style_btn: Button
var _pause_xhair_color_btn: Button
var _pause_fov_slider: HSlider
var _pause_fov_val_lbl: Label
var _pause_auto_pickup_check: CheckButton
var _pause_invert_y_check: CheckButton
var _result_overlay: Control
var _result_card_mat: ShaderMaterial
var _result_border: StyleBoxFlat
var _result_icon: TextureRect
var _result_title: Label
var _result_grade_lbl: Label
var _result_sub: Label
var _result_stat_vals: Dictionary = {}
var _result_stat_title_lbls: Dictionary = {}
var _result_medals_row: HFlowContainer
var _result_prog_card: PanelContainer
var _result_xp_lbl: Label
var _result_xp_bar: ProgressBar
var _result_mastery_lbl: Label
var _result_mastery_bar: ProgressBar
var _result_retention_lbl: Label
var _result_prestige_bar: ProgressBar
var _result_unlocks_lbl: Label
var _map_ctrl: HudMapAndStampController = null
var _result_ctrl: HudMatchResultController = null
var _minimal_ctrl: HudMinimalModeController = null
var _result_recap_card: PanelContainer
var _result_recap_style: StyleBoxFlat
var _result_recap_title_lbl: Label
var _result_recap_body_lbl: Label
var _result_recap_stats_lbl: Label
var _result_duel_lbl: Label
var _podium_nameplate: PanelContainer
var _podium_player_name_lbl: Label
var _podium_title_lbl: Label
var _victory_podium_vp: SubViewport
var _victory_podium_pivot: Node3D
var _victory_podium_cam: Camera3D
var _podium_hero_anim: AnimationPlayer
var _podium_chicken_anim: AnimationPlayer
var _podium_dragging: bool = false
var _podium_drag_pause: float = 0.0
var _podium_emote_btn: Button


class SegmentedVitalsBar extends Control:
	var max_value: float = 1500.0
	var value: float = 1500.0
	var trail_value: float = 1500.0
	var trail_hold: float = 0.0
	var _initialized: bool = false
	var bar_color: Color = Color(0.306, 0.549, 0.384)
	var trail_color: Color = Color(0.98, 0.90, 0.72, 0.92)
	var low_pulse_color: Color = Color(0.84, 0.28, 0.22)
	var segment_step: float = 250.0
	var prefix_label: String = ""
	var low_pulse_enabled: bool = false
	var _left_lbl: Label = null
	var _right_lbl: Label = null

	func _ensure_labels() -> void:
		if _left_lbl != null:
			return
		var row := HBoxContainer.new()
		row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		row.add_theme_constant_override("separation", 4)
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(row)

		var pad_l := Control.new()
		pad_l.custom_minimum_size = Vector2(6, 0)
		row.add_child(pad_l)

		_left_lbl = Label.new()
		_left_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_left_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_left_lbl.add_theme_font_size_override("font_size", 12)
		_left_lbl.add_theme_color_override("font_color", Color(0.992, 0.969, 0.914, 1.0))
		_left_lbl.add_theme_color_override("font_outline_color", Color(0.055, 0.075, 0.065, 1.0))
		_left_lbl.add_theme_constant_override("outline_size", 4)
		_left_lbl.add_theme_color_override("font_shadow_color", Color(0.03, 0.04, 0.03, 0.90))
		_left_lbl.add_theme_constant_override("shadow_offset_y", 1)
		row.add_child(_left_lbl)

		_right_lbl = Label.new()
		_right_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		_right_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_right_lbl.add_theme_font_size_override("font_size", 12)
		_right_lbl.add_theme_color_override("font_color", Color(0.992, 0.969, 0.914, 1.0))
		_right_lbl.add_theme_color_override("font_outline_color", Color(0.055, 0.075, 0.065, 1.0))
		_right_lbl.add_theme_constant_override("outline_size", 4)
		_right_lbl.add_theme_color_override("font_shadow_color", Color(0.03, 0.04, 0.03, 0.90))
		_right_lbl.add_theme_constant_override("shadow_offset_y", 1)
		row.add_child(_right_lbl)

		var pad_r := Control.new()
		pad_r.custom_minimum_size = Vector2(6, 0)
		row.add_child(pad_r)

	func set_vitals(cur: float, mx: float) -> void:
		_ensure_labels()
		max_value = maxf(1.0, mx)
		var clamped := clampf(cur, 0.0, max_value)
		if not _initialized:
			value = clamped
			trail_value = clamped
			trail_hold = 0.0
			_initialized = true
		elif clamped < value - 0.5:
			trail_value = maxf(trail_value, value)
			trail_hold = 0.30
		elif clamped > value + 0.5:
			trail_value = maxf(trail_value, clamped)
		value = clamped
		trail_value = clampf(trail_value, value, max_value)
		_left_lbl.text = prefix_label
		_right_lbl.text = "%d / %d" % [int(ceil(value)), int(max_value)]
		queue_redraw()

	func tick_trail(delta: float) -> bool:
		var dirty := false
		if trail_hold > 0.0:
			trail_hold = maxf(0.0, trail_hold - delta)
		elif trail_value > value + 0.25:
			var speed := maxf(140.0, (trail_value - value) * 4.2)
			trail_value = move_toward(trail_value, value, speed * delta)
			dirty = true
		if low_pulse_enabled and max_value > 0.0 and (value / max_value) < 0.30:
			dirty = true
		if dirty:
			queue_redraw()
		return dirty

	func _draw() -> void:
		_ensure_labels()
		var sz := size
		if sz.x < 12.0 or sz.y < 6.0:
			return
		var rect := Rect2(Vector2.ZERO, sz)
		# Deep Forest Timber trough
		draw_rect(rect, Color(0.082, 0.110, 0.098, 0.96))

		var tr_ratio := clampf(trail_value / maxf(1.0, max_value), 0.0, 1.0)
		var val_ratio := clampf(value / maxf(1.0, max_value), 0.0, 1.0)
		if tr_ratio > val_ratio + 0.002:
			draw_rect(Rect2(1.5, 1.5, maxf(0.0, (sz.x - 3.0) * tr_ratio), sz.y - 3.0), trail_color)

		var fill_c := bar_color
		if low_pulse_enabled and val_ratio < 0.30:
			var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
			fill_c = bar_color.lerp(low_pulse_color, 0.48 + 0.42 * pulse)

		var fill_w := maxf(0.0, (sz.x - 3.0) * val_ratio)
		if fill_w > 0.5:
			draw_rect(Rect2(1.5, 1.5, fill_w, sz.y - 3.0), fill_c)
			draw_rect(Rect2(1.5, 1.5, fill_w, (sz.y - 3.0) * 0.32), Color(1.0, 0.98, 0.90, 0.14))
			draw_rect(Rect2(1.5, sz.y * 0.45, fill_w, (sz.y - 3.0) * 0.52), Color(0.04, 0.06, 0.05, 0.22))

		if segment_step > 1.0 and max_value > segment_step:
			var tick_v := segment_step
			while tick_v < max_value - 1.0:
				var tx := 1.5 + (sz.x - 3.0) * (tick_v / max_value)
				var is_major := int(round(tick_v)) % int(round(segment_step * 2.0)) == 0
				draw_line(Vector2(tx, 1.5), Vector2(tx, sz.y - 1.5), Color(0.106, 0.137, 0.122, 0.78 if is_major else 0.48), 1.6 if is_major else 1.0)
				tick_v += segment_step

		draw_rect(rect, Color(0.788, 0.592, 0.275, 0.72), false, 1.2)


class ClassCrestIcon extends Control:
	var class_id: String = "warrior"
	var accent_color: Color = Color(0.851, 0.620, 0.196)

	func _draw() -> void:
		var sz := size
		var ctr := sz * 0.5
		var rad := minf(sz.x, sz.y) * 0.46
		var hex := PackedVector2Array()
		for i in range(6):
			var ang := -PI * 0.5 + float(i) * (TAU / 6.0)
			hex.append(ctr + Vector2(cos(ang), sin(ang)) * rad)
		# Forest slate enamel & aged brass medallion
		draw_colored_polygon(hex, Color(0.137, 0.180, 0.161, 0.96))
		draw_circle(ctr, rad * 0.60, Color(accent_color.r, accent_color.g, accent_color.b, 0.20))
		var rim := hex.duplicate()
		rim.append(hex[0])
		draw_polyline(rim, Color(0.788, 0.592, 0.275, 0.98), 2.2, true)

		var fg := Color(0.980, 0.953, 0.890)
		var gold := Color(0.95, 0.82, 0.42)
		if class_id == "warrior":
			draw_line(ctr + Vector2(-7, 7), ctr + Vector2(7, -7), fg, 2.4)
			var blade := PackedVector2Array([ctr + Vector2(-1, -9), ctr + Vector2(9, -6), ctr + Vector2(6, 3), ctr + Vector2(-1, -1)])
			draw_colored_polygon(blade, gold)
		elif class_id == "mage":
			draw_arc(ctr, rad * 0.48, 0.0, TAU, 20, gold, 1.8)
			var star := PackedVector2Array([
				ctr + Vector2(0, -10), ctr + Vector2(3, -3), ctr + Vector2(10, 0), ctr + Vector2(3, 3),
				ctr + Vector2(0, 10), ctr + Vector2(-3, 3), ctr + Vector2(-10, 0), ctr + Vector2(-3, -3)
			])
			draw_colored_polygon(star, fg)
		elif class_id == "assassin":
			draw_line(ctr + Vector2(-8, 7), ctr + Vector2(7, -8), fg, 2.4)
			draw_line(ctr + Vector2(8, 7), ctr + Vector2(-7, -8), fg, 2.4)
			draw_circle(ctr, 3.0, gold)
		else:
			draw_arc(ctr + Vector2(-3, 0), 9.0, -1.05, 1.05, 14, gold, 2.4)
			draw_line(ctr + Vector2(-6, 0), ctr + Vector2(9, 0), fg, 2.0)
			var tip := PackedVector2Array([ctr + Vector2(10, 0), ctr + Vector2(5, -3.5), ctr + Vector2(5, 3.5)])
			draw_colored_polygon(tip, gold)


class BeveledSocketFrame extends Control:
	var frame_color: Color = Color(0.788, 0.592, 0.275)
	var corner_size: float = 8.0
	var show_rivets: bool = true

	func _draw() -> void:
		var sz := size
		if sz.x < 10.0 or sz.y < 10.0:
			return
		# Carved walnut wood outer frame
		draw_rect(Rect2(Vector2.ZERO, sz), Color(0.369, 0.259, 0.176, 0.96), false, 2.2)
		# Aged brass mid frame tinted with rarity/accent
		var mid_col := frame_color.lerp(Color(0.788, 0.592, 0.275), 0.45)
		draw_rect(Rect2(1.8, 1.8, sz.x - 3.6, sz.y - 3.6), mid_col, false, 1.8)
		# Warm sunlit top-left bevel
		var hi := mid_col.lightened(0.45)
		hi.a = 0.85
		draw_line(Vector2(2.0, 2.0), Vector2(sz.x - 2.0, 2.0), hi, 1.2)
		draw_line(Vector2(2.0, 2.0), Vector2(2.0, sz.y - 2.0), hi, 1.2)
		# Espresso inner shadow bevel
		var sh := Color(0.165, 0.129, 0.106, 0.78)
		draw_line(Vector2(2.0, sz.y - 2.0), Vector2(sz.x - 2.0, sz.y - 2.0), sh, 1.4)
		draw_line(Vector2(sz.x - 2.0, 2.0), Vector2(sz.x - 2.0, sz.y - 2.0), sh, 1.4)
		# Delicate hairline groove
		draw_rect(Rect2(3.6, 3.6, sz.x - 7.2, sz.y - 7.2), Color(mid_col.r, mid_col.g, mid_col.b, 0.34), false, 1.0)

		var br_col := Color(0.92, 0.78, 0.44, 0.95)
		var arm := minf(corner_size, minf(sz.x, sz.y) * 0.24)
		draw_polyline(PackedVector2Array([Vector2(1.0, arm), Vector2(1.0, 1.0), Vector2(arm, 1.0)]), br_col, 2.0)
		draw_polyline(PackedVector2Array([Vector2(sz.x - arm, 1.0), Vector2(sz.x - 1.0, 1.0), Vector2(sz.x - 1.0, arm)]), br_col, 2.0)
		draw_polyline(PackedVector2Array([Vector2(1.0, sz.y - arm), Vector2(1.0, sz.y - 1.0), Vector2(arm, sz.y - 1.0)]), br_col, 2.0)
		draw_polyline(PackedVector2Array([Vector2(sz.x - arm, sz.y - 1.0), Vector2(sz.x - 1.0, sz.y - 1.0), Vector2(sz.x - 1.0, sz.y - arm)]), br_col, 2.0)
		if show_rivets:
			var r_col := Color(0.98, 0.92, 0.68, 0.92)
			for pt: Vector2 in [Vector2(4.2, 4.2), Vector2(sz.x - 4.2, 4.2), Vector2(4.2, sz.y - 4.2), Vector2(sz.x - 4.2, sz.y - 4.2)]:
				draw_circle(pt, 1.4, r_col)


class AbilityIconView extends Control:
	var slot_kind: String = "move"
	var class_id: String = "warrior"
	var rune_id: String = ""
	var accent_color: Color = Color(0.294, 0.561, 0.722)
	var cd_ratio: float = 1.0
	var cd_seconds: float = 0.0
	var is_ready: bool = true
	var is_active: bool = false
	var ready_flash: float = 0.0
	var _loaded_icon_key: String = ""
	var _tex_rect: TextureRect = null
	var _mat: ShaderMaterial = null
	var _bezel: BeveledSocketFrame = null
	var _cd_scrim: ColorRect = null
	var _cd_lbl: Label = null

	func _ensure_widgets() -> void:
		if _tex_rect != null:
			return
		var bg_rect := ColorRect.new()
		bg_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		bg_rect.color = Color(0.110, 0.145, 0.129, 0.96)
		bg_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(bg_rect)

		_tex_rect = TextureRect.new()
		_tex_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_tex_rect.offset_left = 3
		_tex_rect.offset_top = 3
		_tex_rect.offset_right = -3
		_tex_rect.offset_bottom = -3
		_tex_rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_tex_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		_tex_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_mat = ShaderMaterial.new()
		_mat.shader = SKILL_SLOT_SHADER
		_tex_rect.material = _mat
		add_child(_tex_rect)

		_bezel = BeveledSocketFrame.new()
		_bezel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_bezel.corner_size = 8.0
		_bezel.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_bezel)

		_cd_scrim = ColorRect.new()
		_cd_scrim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_cd_scrim.offset_left = 4
		_cd_scrim.offset_top = 4
		_cd_scrim.offset_right = -4
		_cd_scrim.offset_bottom = -14
		_cd_scrim.color = Color(0.09, 0.11, 0.10, 0.42)
		_cd_scrim.visible = false
		_cd_scrim.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_cd_scrim)

		_cd_lbl = Label.new()
		_cd_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		_cd_lbl.offset_top = 2
		_cd_lbl.offset_bottom = -15
		_cd_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_cd_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		_cd_lbl.add_theme_font_size_override("font_size", 17)
		_cd_lbl.add_theme_color_override("font_color", Color(0.992, 0.969, 0.914))
		_cd_lbl.add_theme_color_override("font_outline_color", Color(0.055, 0.075, 0.065, 1.0))
		_cd_lbl.add_theme_constant_override("outline_size", 5)
		_cd_lbl.visible = false
		_cd_lbl.mouse_filter = Control.MOUSE_FILTER_IGNORE
		add_child(_cd_lbl)

	func _ready() -> void:
		sync_visuals()

	func _resolve_skill_icon_key() -> String:
		if slot_kind == "mount":
			return "skill_mount"
		if slot_kind == "ping":
			return "skill_ping"
		if slot_kind == "tactical":
			match class_id:
				"warrior": return "rune_shield_ward"
				"mage": return "rune_frost_nova"
				"hunter": return "rune_phoenix_feather"
				"assassin": return "skill_assassin_blink"
				_: return "rune_shield_ward"
		if slot_kind == "rune":
			if GameConfig.RUNES.has(rune_id):
				return String(GameConfig.RUNES[rune_id]["icon"])
			return "item_ability_scroll"
		if slot_kind == "move":
			match class_id:
				"warrior": return "skill_warrior_leap"
				"mage": return "skill_mage_soar"
				"assassin": return "skill_assassin_blink"
				"hunter": return "skill_hunter_dodge"
				_: return "skill_warrior_leap"
		match class_id:
			"warrior": return "skill_warrior_axe"
			"mage": return "skill_mage_fireball"
			"assassin": return "skill_assassin_bomb"
			"hunter": return "skill_hunter_blast"
			_: return "skill_warrior_axe"

	func sync_visuals() -> void:
		_ensure_widgets()
		var key := _resolve_skill_icon_key()
		if key != _loaded_icon_key:
			_loaded_icon_key = key
			_tex_rect.texture = ResourceLoader.load(UI_ICON_DIR + key + ".png") as Texture2D
		if _mat != null:
			_mat.set_shader_parameter("cd_ratio", clampf(cd_ratio, 0.0, 1.0))
			_mat.set_shader_parameter("is_ready", is_ready)
			_mat.set_shader_parameter("is_active", is_active)
			_mat.set_shader_parameter("ready_flash", clampf(ready_flash, 0.0, 1.0))
			_mat.set_shader_parameter("accent_color", accent_color)
		if _bezel != null:
			var target_col := Color(0.851, 0.620, 0.196) if is_active else (accent_color if is_ready else Color(0.369, 0.259, 0.176))
			if _bezel.frame_color != target_col:
				_bezel.frame_color = target_col
				_bezel.queue_redraw()
		if _cd_lbl != null:
			if not is_ready and cd_seconds > 0.05:
				_cd_lbl.text = "%.1f" % cd_seconds if cd_seconds < 10.0 else "%d" % int(ceil(cd_seconds))
				_cd_lbl.visible = true
				if _cd_scrim != null:
					_cd_scrim.visible = true
			else:
				_cd_lbl.visible = false
				if _cd_scrim != null:
					_cd_scrim.visible = false


class EmoteWheelView extends Control:
	const UTILITY_SLICES := [
		{"id": "__inspect_weapon__", "title": "🔍 ชมอาวุธ", "en": "🔍 Inspect Weapon"},
		{"id": "__walk_toggle__", "title": "🚶 เดินช้าชมวิว", "en": "🚶 Scenic Walk"}
	]
	const EMOTE_EN_TITLES := {
		"cheer": "👑 Victory Cheer",
		"cluck": "🐔 Royal Cluck",
		"taunt": "⚔️ Battle Taunt",
		"thanks": "🙏 Thank Partner",
		"love": "💖 Royal Love",
		"flex": "🔥 Mythic Flex"
	}
	var selected_index: int = 0
	var _prev_sel_index: int = -1
	var _center_tex: Texture2D = null

	func _init() -> void:
		custom_minimum_size = Vector2(360, 360)
		size = Vector2(360, 360)
		visible = false
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func get_wheel_entries() -> Array[Dictionary]:
		var entries: Array[Dictionary] = []
		for em in GameConfig.EMOTE_CHOICES:
			entries.append(em)
		for ut in UTILITY_SLICES:
			entries.append(ut)
		return entries

	func _process(_delta: float) -> void:
		if not visible:
			return
		var entries := get_wheel_entries()
		var local_m := get_local_mouse_position() - (size * 0.5)
		if local_m.length() >= 22.0:
			var n := maxi(1, entries.size())
			var slice_arc := TAU / float(n)
			var start_a := -PI * 0.5 - slice_arc * 0.5
			var ang := atan2(local_m.y, local_m.x)
			var rel := fposmod(ang - start_a, TAU)
			selected_index = clampi(int(floor(rel / slice_arc)), 0, n - 1)
			if selected_index != _prev_sel_index:
				_prev_sel_index = selected_index
				AudioManager.play_sfx("ping_wheel_slice_tick", -8.0)
		queue_redraw()

	func get_selected_emote_id() -> String:
		var entries := get_wheel_entries()
		var idx := clampi(selected_index, 0, entries.size() - 1)
		return String(entries[idx]["id"])

	func _draw() -> void:
		var sz := size
		if sz.x < 40.0:
			return
		if _center_tex == null:
			_center_tex = ResourceLoader.load(UI_ICON_DIR + "emote_crown_cheer.png") as Texture2D
		var ctr := sz * 0.5
		var r_out := 168.0
		var r_in := 46.0
		var slice_cols := [
			Color(0.851, 0.620, 0.196),
			Color(0.294, 0.561, 0.722),
			Color(0.788, 0.357, 0.282),
			Color(0.306, 0.549, 0.384),
			Color(0.86, 0.48, 0.64),
			Color(0.482, 0.424, 0.659),
			Color(0.32, 0.84, 0.92),
			Color(0.46, 0.86, 0.54)
		]
		var font := get_theme_default_font()
		var entries := get_wheel_entries()
		var n := maxi(1, entries.size())
		var slice_arc := TAU / float(n)
		var start_a := -PI * 0.5 - slice_arc * 0.5
		for i in range(n):
			var a0 := start_a + float(i) * slice_arc + 0.030
			var a1 := start_a + float(i + 1) * slice_arc - 0.030
			var is_sel := (i == selected_index)
			var pts := PackedVector2Array()
			for s in range(13):
				var a := lerpf(a0, a1, float(s) / 12.0)
				pts.append(ctr + Vector2(cos(a), sin(a)) * (r_out + (5.0 if is_sel else 0.0)))
			for s in range(12, -1, -1):
				var a := lerpf(a0, a1, float(s) / 12.0)
				pts.append(ctr + Vector2(cos(a), sin(a)) * r_in)
			var col: Color = slice_cols[i % slice_cols.size()]
			var fill_c := Color(0.969, 0.937, 0.878, 0.96).lerp(col, 0.26) if is_sel else Color(0.137, 0.180, 0.161, 0.92)
			draw_colored_polygon(pts, fill_c)
			var rim := pts.duplicate()
			rim.append(pts[0])
			draw_polyline(rim, Color(0.851, 0.620, 0.196, 0.98) if is_sel else Color(0.788, 0.592, 0.275, 0.62), 2.5 if is_sel else 1.4)

			if font != null:
				var amid := (a0 + a1) * 0.5
				var pos := ctr + Vector2(cos(amid), sin(amid)) * ((r_in + r_out) * 0.52)
				var em_id: String = String(entries[i].get("id", ""))
				var em_th: String = String(entries[i]["title"])
				var em_en: String = String(entries[i].get("en", EMOTE_EN_TITLES.get(em_id, em_th)))
				var title_txt: String = GameConfig.tr_keyed(em_en, em_th)
				if is_sel:
					draw_string(font, pos + Vector2(-60.0, 4.0), title_txt, HORIZONTAL_ALIGNMENT_CENTER, 120.0, 12, Color(0.165, 0.129, 0.106))
				else:
					draw_string_outline(font, pos + Vector2(-60.0, 4.0), title_txt, HORIZONTAL_ALIGNMENT_CENTER, 120.0, 12, 3, Color(0.106, 0.137, 0.122, 0.96))
					draw_string(font, pos + Vector2(-60.0, 4.0), title_txt, HORIZONTAL_ALIGNMENT_CENTER, 120.0, 12, Color(0.980, 0.953, 0.890))

		draw_circle(ctr, r_in - 3.0, Color(0.110, 0.145, 0.129, 0.96))
		draw_arc(ctr, r_in - 3.0, 0.0, TAU, 32, Color(0.788, 0.592, 0.275, 0.96), 2.4)
		if _center_tex != null:
			draw_texture_rect(_center_tex, Rect2(ctr - Vector2(22.0, 22.0), Vector2(44.0, 44.0)), false)


class PingWheelView extends Control:
	const PING_QUADRANTS := [
		{"id": "danger", "title": "⚔️ ศัตรูที่นี่", "en": "⚔️ Enemy Here", "sub": "DANGER", "col": Color(0.98, 0.28, 0.24)},
		{"id": "move", "title": "🧭 รวมพลที่นี่", "en": "🧭 Rally Here", "sub": "MOVE", "col": Color(0.28, 0.90, 0.52)},
		{"id": "forge", "title": "🔥 ไปเตาหลอม", "en": "🔥 Go to Forge", "sub": "FORGE", "col": Color(1.0, 0.78, 0.24)},
		{"id": "loot", "title": "🎁 ไอเทมดี", "en": "🎁 Good Loot", "sub": "LOOT", "col": Color(0.32, 0.80, 1.0)},
		{"id": "need_heal", "title": "🧪 ขอ/แบ่งยา", "en": "🧪 Need / Share", "sub": "HEAL", "col": Color(0.28, 0.96, 0.52)}
	]
	var selected_index: int = 1
	var _prev_sel_index: int = -1
	var _center_tex: Texture2D = null

	func _init() -> void:
		custom_minimum_size = Vector2(376, 376)
		size = Vector2(376, 376)
		visible = false
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _process(_delta: float) -> void:
		if not visible:
			return
		var local_m := get_local_mouse_position() - (size * 0.5)
		if local_m.length() >= 20.0:
			var n := PING_QUADRANTS.size()
			var slice_arc := TAU / float(n)
			var start_a := -PI * 0.5 - slice_arc * 0.5
			var ang := atan2(local_m.y, local_m.x)
			var rel := fposmod(ang - start_a, TAU)
			selected_index = clampi(int(floor(rel / slice_arc)), 0, n - 1)
			if selected_index != _prev_sel_index:
				_prev_sel_index = selected_index
				AudioManager.play_sfx("ping_wheel_slice_tick", -8.0)
		queue_redraw()

	func get_selected_ping_type() -> String:
		var idx := clampi(selected_index, 0, PING_QUADRANTS.size() - 1)
		return String(PING_QUADRANTS[idx]["id"])

	func _draw() -> void:
		var sz := size
		if sz.x < 40.0:
			return
		if _center_tex == null:
			_center_tex = ResourceLoader.load(UI_ICON_DIR + "skill_ping.png") as Texture2D
		var ctr := sz * 0.5
		var r_out := 174.0
		var r_in := 50.0
		var font := get_theme_default_font()
		var n := PING_QUADRANTS.size()
		var slice_arc := TAU / float(n)
		var start_a := -PI * 0.5 - slice_arc * 0.5
		for i in range(n):
			var q: Dictionary = PING_QUADRANTS[i]
			var a0 := start_a + float(i) * slice_arc + 0.040
			var a1 := start_a + float(i + 1) * slice_arc - 0.040
			var is_sel := (i == selected_index)
			var pts := PackedVector2Array()
			for s in range(17):
				var a := lerpf(a0, a1, float(s) / 16.0)
				pts.append(ctr + Vector2(cos(a), sin(a)) * (r_out + (6.0 if is_sel else 0.0)))
			for s in range(16, -1, -1):
				var a := lerpf(a0, a1, float(s) / 16.0)
				pts.append(ctr + Vector2(cos(a), sin(a)) * r_in)
			var col: Color = q["col"]
			var fill_c := Color(0.976, 0.945, 0.886, 0.97).lerp(col, 0.28) if is_sel else Color(0.118, 0.158, 0.142, 0.92)
			draw_colored_polygon(pts, fill_c)
			var rim := pts.duplicate()
			rim.append(pts[0])
			var rim_c := Color(0.851, 0.620, 0.196, 0.98).lerp(col, 0.35) if is_sel else col.darkened(0.25)
			rim_c.a = 0.98 if is_sel else 0.72
			draw_polyline(rim, rim_c, 3.0 if is_sel else 1.6)

			if font != null:
				var amid := (a0 + a1) * 0.5
				var pos := ctr + Vector2(cos(amid), sin(amid)) * ((r_in + r_out) * 0.505)
				var title_txt := GameConfig.tr_keyed(String(q.get("en", q["title"])), String(q["title"]))
				var sub_txt := String(q["sub"])
				if is_sel:
					draw_string(font, pos + Vector2(-64.0, -1.0), title_txt, HORIZONTAL_ALIGNMENT_CENTER, 128.0, 12, Color(0.145, 0.110, 0.088))
					draw_string(font, pos + Vector2(-50.0, 15.0), sub_txt, HORIZONTAL_ALIGNMENT_CENTER, 100.0, 12, col.darkened(0.32))
				else:
					draw_string_outline(font, pos + Vector2(-64.0, -1.0), title_txt, HORIZONTAL_ALIGNMENT_CENTER, 128.0, 12, 3, Color(0.085, 0.115, 0.102, 0.96))
					draw_string(font, pos + Vector2(-64.0, -1.0), title_txt, HORIZONTAL_ALIGNMENT_CENTER, 128.0, 12, Color(0.985, 0.958, 0.902))
					draw_string_outline(font, pos + Vector2(-50.0, 15.0), sub_txt, HORIZONTAL_ALIGNMENT_CENTER, 100.0, 12, 2, Color(0.085, 0.115, 0.102, 0.92))
					draw_string(font, pos + Vector2(-50.0, 15.0), sub_txt, HORIZONTAL_ALIGNMENT_CENTER, 100.0, 12, col.lightened(0.28))

		var sel_q: Dictionary = PING_QUADRANTS[clampi(selected_index, 0, n - 1)]
		var sel_col: Color = sel_q["col"]
		draw_circle(ctr, r_in - 3.0, Color(0.102, 0.138, 0.125, 0.96))
		draw_arc(ctr, r_in - 3.0, 0.0, TAU, 32, sel_col.lerp(Color(0.851, 0.620, 0.196), 0.35), 2.6)
		if _center_tex != null:
			draw_texture_rect(_center_tex, Rect2(ctr - Vector2(18.0, 18.0), Vector2(36.0, 36.0)), false)
		elif font != null:
			draw_string(font, ctr + Vector2(-36.0, 4.0), "PING", HORIZONTAL_ALIGNMENT_CENTER, 72.0, 12, Color(1.0, 0.94, 0.72))


class MiniSlotIcon extends Control:
	var icon_kind: String = "shard"

	func _draw() -> void:
		var fn := "item_shard" if icon_kind == "shard" else ("item_potion_hp" if icon_kind == "hp_pot" else "item_potion_armor")
		var tex := ResourceLoader.load(UI_ICON_DIR + fn + ".png") as Texture2D
		if tex != null:
			draw_texture_rect(tex, Rect2(Vector2.ZERO, size), false)
		else:
			var ctr := size * 0.5
			draw_circle(ctr, 6.0, Color(0.851, 0.620, 0.196))


class MapCartography:
	const BAKED_MAP_PATH := "res://assets/ui/island_map_topdown.png"
	const BIOME_REGION_BANNERS := [
		{"id": "alpine_snow", "en": "FROSTPEAK ALPINE", "thai": "ยอดเขาหิมะอัลไพน์", "pos": Vector2(-295.0, -330.0), "col": Color(0.76, 0.94, 1.0, 0.92), "outline": Color(0.06, 0.14, 0.24, 0.92)},
		{"id": "autumn_sunstone", "en": "SUNSTONE AUTUMN", "thai": "หุบเขาใบไม้ร่วง", "pos": Vector2(265.0, -248.0), "col": Color(1.0, 0.84, 0.52, 0.92), "outline": Color(0.18, 0.10, 0.05, 0.92)},
		{"id": "emerald_meadow", "en": "EMERALD MEADOWS", "thai": "ทุ่งหญ้ามรกต", "pos": Vector2(-112.0, 118.0), "col": Color(0.68, 0.98, 0.74, 0.92), "outline": Color(0.06, 0.16, 0.09, 0.92)},
		{"id": "desert_oasis", "en": "GOLDEN DUNES OASIS", "thai": "โอเอซิสทรายทอง", "pos": Vector2(246.0, 310.0), "col": Color(1.0, 0.88, 0.44, 0.94), "outline": Color(0.22, 0.12, 0.04, 0.92)},
		{"id": "ancient_forest", "en": "ANCIENT SPIRIT FOREST", "thai": "ป่าวิญญาณโบราณ", "pos": Vector2(-248.0, 178.0), "col": Color(0.56, 0.98, 0.84, 0.95), "outline": Color(0.05, 0.18, 0.14, 0.94)},
		{"id": "volcanic_caldera", "en": "CALCIFER CALDERA", "thai": "ปล่องภูเขาไฟคัลซิเฟอร์", "pos": Vector2(18.0, -422.0), "col": Color(1.0, 0.62, 0.28, 0.95), "outline": Color(0.24, 0.08, 0.03, 0.94)}
	]
	const STATIC_LANDMARK_SPECS := [
		{"prop": "fountain_node", "title": "น้ำพุคริสตัล Highland", "title_en": "Highland Crystal Fountain", "cat": "จุดชมวิว Highland (SW)", "cat_en": "Highland Vista (SW)", "desc": "น้ำพุคริสตัลฝั่งตะวันตกเฉียงใต้ใกล้ Highland Forge จุดพักชมวิว", "desc_en": "SW crystal fountain near Highland Forge — peaceful scenic lookout", "glyph": "+", "col": Color(0.36, 0.94, 0.68)},
		{"prop": "lighthouse_node", "title": "ประภาคาร & ท่าเรือ", "title_en": "Lighthouse & Harbor", "cat": "จุดชมวิวชายฝั่ง (SW)", "cat_en": "Coastal Vista (SW)", "desc": "หอคอยสูงชายฝั่งตะวันตกเฉียงใต้ พร้อมหีบลูทระดับสูง", "desc_en": "Tall SW coastal lighthouse overlooking high-tier loot chests", "glyph": "L", "col": Color(0.28, 0.66, 0.96)},
		{"prop": "harbor_pier_node", "title": "ท่าเรือประมงไม้", "title_en": "Wooden Fishing Pier", "cat": "ท่าเทียบเรือ (SW)", "cat_en": "Coastal Pier (SW)", "desc": "สะพานไม้ยื่นลงทะเลตะวันตกเฉียงใต้ จุดปะทะระยะใกล้", "desc_en": "SW wooden pier jutting into the cove for close-quarters fights", "glyph": "P", "col": Color(0.84, 0.62, 0.30)},
		{"prop": "seaside_bakery_node", "title": "เบเกอรี่ริมทะเล", "title_en": "Seaside Bakery", "cat": "ร้านขนมปังกิกิ (SW)", "cat_en": "Kiki's Bakery (SW)", "desc": "ร้านขนมปังอุ่นๆ ชายฝั่งตะวันตกเฉียงใต้ อุดมด้วยยาฟื้นพลัง", "desc_en": "Warm SW seaside bakery stocked with healing potions", "glyph": "B", "col": Color(0.92, 0.44, 0.26)},
		{"prop": "bathhouse_arch_node", "title": "ซุ้มโรงอาบน้ำ", "title_en": "Spirit Bathhouse Arch", "cat": "สะพานแดงฝั่งตะวันออก", "cat_en": "Eastern Red Bridge", "desc": "ซุ้มประตูแดงหน้าย่านออนเซ็นฝั่งตะวันออก", "desc_en": "Crimson lantern archway leading to the eastern hot springs", "glyph": "A", "col": Color(0.90, 0.26, 0.22)},
		{"prop": "onsen_pool_node", "title": "บ่อออนเซ็น", "title_en": "Yuzu Onsen Pool", "cat": "บ่อน้ำร้อนฝั่งตะวันออก", "cat_en": "Eastern Hot Spring", "desc": "บ่อน้ำร้อนออนเซ็นฝั่งตะวันออก จุดชมวิวและสำรวจลูท", "desc_en": "Steaming eastern yuzu hot spring for cozy soaking & loot", "glyph": "~", "col": Color(0.26, 0.88, 0.90)},
		{"prop": "laputa_shrine_node", "title": "ศิลาลาพิวต้า (Autumn Gale)", "title_en": "Laputa Stone (Autumn Gale)", "cat": "ศาลเจ้าประจำภูมิภาค (NE)", "cat_en": "Regional Shrine (NE)", "desc": "กด [{interact}] 1.5s รับพร Autumn Gale (+14% วิ่งไว & +15% กระโดด)", "desc_en": "Press [{interact}] 1.5s for Autumn Gale (+14% Speed & +15% Jump)", "glyph": "*", "col": Color(0.98, 0.72, 0.42)},
		{"prop": "wind_pavilion_node", "title": "ศาลาซากุระ", "title_en": "Sakura Wind Pavilion", "cat": "สวนลมฝั่งเหนือ", "cat_en": "Northern Wind Garden", "desc": "ศาลาซากุระริมเนินฝั่งเหนือ ระหว่าง Crown และ Sunstone", "desc_en": "Hilltop sakura pavilion between Crown Forge and Sunstone", "glyph": "W", "col": Color(0.98, 0.62, 0.78)},
		{"prop": "airship_dock_node", "title": "ท่าเรือเหาะ", "title_en": "Sky Airship Dock", "cat": "อู่เรือเหาะ (SE)", "cat_en": "Airship Mooring (SE)", "desc": "ท่าเทียบเรือเหาะฝั่งตะวันออกเฉียงใต้ พร้อม Jump Pad บินสูง", "desc_en": "SE airship pier equipped with a high-altitude Jump Pad", "glyph": "D", "col": Color(0.38, 0.90, 0.80)},
		{"prop": "herb_greenhouse_node", "title": "เรือนสมุนไพร", "title_en": "Botanical Herb Greenhouse", "cat": "เรือนกระจกพฤกษา (NE)", "cat_en": "Sunlit Conservatory (NE)", "desc": "เรือนปลูกสมุนไพรฝั่งตะวันออกเฉียงเหนือ มักพบ Potion และเครื่องราง", "desc_en": "NE botanical greenhouse rich in potions and runes", "glyph": "H", "col": Color(0.42, 0.94, 0.62)},
		{"prop": "clockwork_station_node", "title": "สถานีรถไฟภูต", "title_en": "Spirit Express Station", "cat": "ชานชาลาฝั่งตะวันตก", "cat_en": "Western Railway Platform", "desc": "ชานชาลาฝั่งตะวันตก จุดจอดเทียบขบวนรถไฟ Spirit Express", "desc_en": "Western clockwork platform where the Spirit Express stops", "glyph": "T", "col": Color(0.98, 0.82, 0.32)},
		{"prop": "seaplane_cove_node", "title": "อ่าวเครื่องบินทะเล", "title_en": "Crimson Seaplane Cove", "cat": "อ่าวลับนักบิน (SE)", "cat_en": "Pilot's Secret Cove (SE)", "desc": "อ่าวเครื่องบินสีแดงฝั่งตะวันออกเฉียงใต้ พร้อมหีบเสบียงริมน้ำ", "desc_en": "SE crimson seaplane hideout with waterside supply chests", "glyph": "S", "col": Color(0.96, 0.30, 0.24)},
		{"prop": "coastal_boathouse_node", "title": "อู่เรือชายฝั่ง", "title_en": "Coastal Boathouse", "cat": "อู่ไม้ริมหาด (NE)", "cat_en": "Beachside Boathouse (NE)", "desc": "โกดังเรือริมหาดฝั่งตะวันออกเฉียงเหนือ จุดพบ Tidal Chest บ่อย", "desc_en": "NE seaside timber boathouse where Tidal Chests often wash ashore", "glyph": "C", "col": Color(0.24, 0.84, 0.90)},
		{"prop": "whisper_shop_node", "title": "ร้านของเก่า", "title_en": "Whisper Antique Shop", "cat": "ร้านเครื่องดนตรีโบราณ (NW)", "cat_en": "Hilltop Antique Shop (NW)", "desc": "บ้านเก่าบนเนินฝั่งตะวันตกเฉียงเหนือ ซ่อน Shards และไอเทมแรร์", "desc_en": "NW hilltop antique shop hiding Shards and rare gear", "glyph": "Q", "col": Color(0.96, 0.78, 0.28)},
		{"prop": "sunflower_windmill_node", "title": "กังหันทานตะวัน", "title_en": "Sunflower Windmill", "cat": "ทุ่งกังหันลมทอง (SE)", "cat_en": "Golden Windmill Field (SE)", "desc": "หอกังหันลมสูงฝั่งตะวันออกเฉียงใต้ เหมาะสอดแนมเส้นทางศัตรู", "desc_en": "Tall SE windmill tower with clear sightlines over valley routes", "glyph": "F", "col": Color(1.0, 0.86, 0.22)},
		{"prop": "bamboo_moon_shrine_node", "title": "ศาลเจ้าไผ่จันทรา", "title_en": "Bamboo Moon Shrine", "cat": "ดงไผ่ฝั่งตะวันออก", "cat_en": "Eastern Bamboo Grove", "desc": "ศาลเจ้ากลางป่าไผ่ฝั่งตะวันออก จุดสำรวจและรับ Moon Parcel", "desc_en": "Serene eastern bamboo shrine near Moon Parcel drop zones", "glyph": "M", "col": Color(0.42, 0.90, 0.66)},
		{"prop": "marsh_house_node", "title": "คฤหาสน์หนองน้ำ", "title_en": "Marshland Manor", "cat": "บ้านริมบึง (SW)", "cat_en": "Lakeside Manor (SW)", "desc": "คฤหาสน์กลางบึงฝั่งตะวันตกเฉียงใต้ พร้อมเรือพายและจุดลูท", "desc_en": "SW marshside manor with rowboats and tucked-away chests", "glyph": "R", "col": Color(0.52, 0.88, 1.0)},
		{"prop": "paper_observatory_node", "title": "หอเครื่องบินกระดาษ", "title_en": "Paper Glider Observatory", "cat": "หอชมวิวฝั่งเหนือ (NNW)", "cat_en": "Northern Lookout (NNW)", "desc": "หอชมวิวฝั่งเหนือค่อนตะวันตก เปิดโล่งเห็นรอบทิศทาง", "desc_en": "Open NNW hilltop observatory with panoramic island views", "glyph": "O", "col": Color(1.0, 0.90, 0.44)},
		{"prop": "starlight_balloon_node", "title": "บอลลูนแสงจันทร์", "title_en": "Starlight Balloon", "cat": "บอลลูนนำทางบนฟ้า", "cat_en": "Sky Navigation Balloon", "desc": "บอลลูนลมร้อนลอยวนรอบเกาะ จุดอ้างอิงทิศทางบนฟ้า", "desc_en": "Drifting sky lantern balloon dropping Moon Parcels across the island", "glyph": "U", "col": Color(0.44, 0.58, 0.98)},
		{"prop": "alpine_frost_shrine_node", "title": "ศาลเจ้าคริสตัลหิมะ", "title_en": "Alpine Frost Shrine", "cat": "ศาลเจ้าประจำภูมิภาค (NW)", "cat_en": "Regional Shrine (NW)", "desc": "กด [{interact}] 1.5s รับพร Frost Ward (ลดดาเมจหมอก -35% & ม้าไว +15%)", "desc_en": "Press [{interact}] 1.5s for Frost Ward (-35% Storm DMG & +15% Mount Spd)", "glyph": "I", "col": Color(0.56, 0.92, 1.0)},
		{"prop": "desert_oasis_shrine_node", "title": "วิหารโอเอซิสสุริยัน", "title_en": "Oasis Sunburst Shrine", "cat": "ศาลเจ้าประจำภูมิภาค (SE)", "cat_en": "Regional Shrine (SE)", "desc": "กด [{interact}] 1.5s รับพร Oasis Sunburst (รีสกิลไว +14% & เรดาร์ 110m)", "desc_en": "Press [{interact}] 1.5s for Oasis Sunburst (+14% Skill CD & 110m Radar)", "glyph": "V", "col": Color(1.0, 0.84, 0.30)},
		{"prop": "caldera_shrine_node", "title": "ศาลเจ้าเตาไฟคัลซิเฟอร์", "title_en": "Calcifer Caldera Shrine", "cat": "ศาลเจ้าประจำภูมิภาค (N)", "cat_en": "Regional Shrine (N)", "desc": "กด [{interact}] 1.5s รับพร Caldera Ember (หลอมไว +25% • ร่อนไว +22%)", "desc_en": "Press [{interact}] 1.5s for Caldera Ember (+25% Forge Spd & +22% Glide)", "glyph": "C", "col": Color(1.0, 0.52, 0.20)}
	]

	static var _tex_checked: bool = false
	static var _cached_tex: Texture2D = null
	static var _cached_sea_col: Color = Color(0.145, 0.335, 0.482, 1.0)

	static func get_island_map_tex() -> Texture2D:
		if not _tex_checked:
			_tex_checked = true
			if ResourceLoader.exists(BAKED_MAP_PATH):
				_cached_tex = ResourceLoader.load(BAKED_MAP_PATH) as Texture2D
				if _cached_tex != null:
					var img := _cached_tex.get_image()
					if img != null and img.get_width() >= 4 and img.get_height() >= 4:
						var c := img.get_pixel(2, 2)
						_cached_sea_col = Color(c.r, c.g, c.b, 1.0)
		return _cached_tex

	static func draw_baked_island_layer(ctrl: CanvasItem, sz: Vector2, center_px: Vector2, scale_px: float) -> void:
		var tex := get_island_map_tex()
		ctrl.draw_rect(Rect2(Vector2.ZERO, sz), _cached_sea_col)
		if tex != null:
			var half_px := GameConfig.MAP_RADIUS * scale_px
			var map_rect := Rect2(center_px - Vector2(half_px, half_px), Vector2(half_px * 2.0, half_px * 2.0))
			ctrl.draw_texture_rect(tex, map_rect, false)
		else:
			ctrl.draw_circle(center_px, GameConfig.ISLAND_SAND_RADIUS * scale_px, Color(0.910, 0.835, 0.655, 0.84))
			ctrl.draw_circle(center_px, GameConfig.ISLAND_LAND_RADIUS * scale_px, Color(0.325, 0.533, 0.353, 0.97))
			var c_poi: Vector3 = GameConfig.POI_LOCATIONS[0]["pos"]
			var c_pt := center_px + Vector2(c_poi.x, c_poi.z) * scale_px
			for i in range(1, GameConfig.POI_LOCATIONS.size()):
				var p3: Vector3 = GameConfig.POI_LOCATIONS[i]["pos"]
				ctrl.draw_line(c_pt, center_px + Vector2(p3.x, p3.z) * scale_px, Color(0.761, 0.651, 0.475, 0.90), 3.6)

	static func draw_outlined_text(ctrl: CanvasItem, font: Font, pos: Vector2, text: String, width: float, font_size: int, col: Color, outline_px: int = 3, outline_col: Color = Color(0.055, 0.082, 0.075, 0.95), align: HorizontalAlignment = HORIZONTAL_ALIGNMENT_CENTER) -> void:
		if font == null or text.is_empty():
			return
		ctrl.draw_string_outline(font, pos, text, align, width, font_size, outline_px, outline_col)
		ctrl.draw_string(font, pos, text, align, width, font_size, col)

	static func gather_static_landmarks(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		for spec in STATIC_LANDMARK_SPECS:
			var prop_name: String = String(spec["prop"])
			if prop_name in wb:
				var nd: Variant = wb.get(prop_name)
				if nd is Node3D and is_instance_valid(nd):
					var entry: Dictionary = spec.duplicate()
					entry["node"] = nd
					out.append(entry)
		return out

	static func gather_regional_shrines(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null:
			return out
		if world_ref.has_method("get_regional_shrine_nodes"):
			var raw: Variant = world_ref.call("get_regional_shrine_nodes")
			if raw is Array and not (raw as Array).is_empty():
				for item_v in (raw as Array):
					if item_v is Dictionary:
						var item: Dictionary = item_v
						var nd: Variant = item.get("node")
						if nd is Node3D and is_instance_valid(nd):
							var sh_t_th: String = String(item.get("title", "ศาลเจ้าประจำภูมิภาค"))
							var sh_t_en: String = String(item.get("title_en", sh_t_th))
							out.append({
								"node": nd,
								"title": GameConfig.tr_keyed(sh_t_en, sh_t_th),
								"cat": GameConfig.tr_keyed("Regional Shrine", String(item.get("cat", "ศาลเจ้าประจำภูมิภาค (Regional Shrine)"))),
								"desc": GameConfig.tr_keyed("Press [{interact}] 1.5s for Island Blessing (60s shared CD)", String(item.get("desc", "กด [{interact}] 1.5s รับพร Island Blessing (คูลดาวน์รวม 60s)")).replace("[E]", "[{interact}]")),
								"glyph": String(item.get("glyph", "✦")),
								"col": item.get("col", Color(0.45, 0.94, 0.82)),
								"cooldown_left": float(item.get("cooldown_left", 0.0))
							})
				if not out.is_empty():
					if world_ref.world_builder != null and "caldera_shrine_node" in world_ref.world_builder:
						var cnd: Variant = world_ref.world_builder.get("caldera_shrine_node")
						if cnd is Node3D and is_instance_valid(cnd):
							var has_cal := false
							for ex in out:
								if ex.get("node") == cnd:
									has_cal = true
									break
							if not has_cal:
								out.append({
									"node": cnd,
									"title": GameConfig.tr_keyed("Calcifer Caldera Shrine", "ศาลเจ้าเตาไฟคัลซิเฟอร์"),
									"cat": GameConfig.tr_keyed("Regional Shrine", "ศาลเจ้าประจำภูมิภาค (Regional Shrine)"),
									"desc": GameConfig.tr_keyed("Press [{interact}] 1.5s for Caldera Ember (+25% Forge Spd & +22% Glide)", "กด [{interact}] 1.5s รับพร Caldera Ember (หลอมไว +25% • ร่อนไว +22%)"),
									"glyph": "C",
									"col": Color(1.0, 0.52, 0.20),
									"cooldown_left": 0.0
								})
					return out
		if world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		var fallback_specs := [
			{"prop": "wishing_fountain_node", "title": GameConfig.tr_keyed("Meadow Renewal Shrine", "ศาลเจ้าทุ่งหญ้า Meadow Renewal"), "desc": GameConfig.tr_keyed("Press [{interact}] 1.5s: +30 HP/s OOC • +12% Speed", "กด [{interact}] 1.5s: +30 HP/s นอกต่อสู้ • +12% วิ่งไว"), "glyph": "🌿", "col": Color(0.36, 0.94, 0.62)},
			{"prop": "alpine_frost_shrine_node", "title": GameConfig.tr_keyed("Frostpeak Ward Shrine", "ศาลเจ้าคริสตัลหิมะ Frost Ward"), "desc": GameConfig.tr_keyed("Press [{interact}] 1.5s: -35% Storm DMG • +15% Mount", "กด [{interact}] 1.5s: ลดดาเมจหมอก -35% • ม้าไว +15%"), "glyph": "❄", "col": Color(0.56, 0.92, 1.0)},
			{"prop": "laputa_shrine_node", "title": GameConfig.tr_keyed("Sunstone Gale Shrine", "ศิลาลาพิวต้า Autumn Gale"), "desc": GameConfig.tr_keyed("Press [{interact}] 1.5s: +14% Speed • +15% Jump", "กด [{interact}] 1.5s: +14% วิ่งไว • +15% กระโดด"), "glyph": "🍃", "col": Color(0.98, 0.72, 0.42)},
			{"prop": "desert_oasis_shrine_node", "title": GameConfig.tr_keyed("Oasis Sunburst Shrine", "วิหารโอเอซิส Oasis Sunburst"), "desc": GameConfig.tr_keyed("Press [{interact}] 1.5s: +14% Skill CD • 110m Radar", "กด [{interact}] 1.5s: รีสกิลไว +14% • เรดาร์ 110m"), "glyph": "☀", "col": Color(1.0, 0.84, 0.30)},
			{"prop": "caldera_shrine_node", "title": GameConfig.tr_keyed("Calcifer Caldera Shrine", "ศาลเจ้าเตาไฟคัลซิเฟอร์"), "desc": GameConfig.tr_keyed("Press [{interact}] 1.5s: +25% Forge Spd • +22% Glide", "กด [{interact}] 1.5s: หลอมไว +25% • ร่อนไว +22%"), "glyph": "C", "col": Color(1.0, 0.52, 0.20)}
		]
		for fspec in fallback_specs:
			var pname := String(fspec["prop"])
			if pname in wb:
				var fnd: Variant = wb.get(pname)
				if fnd is Node3D and is_instance_valid(fnd):
					out.append({
						"node": fnd,
						"title": String(fspec["title"]),
						"cat": GameConfig.tr_keyed("Regional Shrine", "ศาลเจ้าประจำภูมิภาค (Regional Shrine)"),
						"desc": String(fspec["desc"]),
						"glyph": String(fspec["glyph"]),
						"col": fspec["col"],
						"cooldown_left": 0.0
					})
		return out

	static func gather_watchtower_updrafts(world_ref: Node) -> Array[Node3D]:
		var out: Array[Node3D] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if "watchtower_updraft_nodes" in wb:
			var arr: Variant = wb.get("watchtower_updraft_nodes")
			if arr is Array:
				for item in (arr as Array):
					if item is Node3D and is_instance_valid(item):
						out.append(item as Node3D)
		return out

	static func gather_volcanic_geysers(world_ref: Node) -> Array[Node3D]:
		var out: Array[Node3D] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if "volcanic_geyser_nodes" in wb:
			var arr: Variant = wb.get("volcanic_geyser_nodes")
			if arr is Array:
				for item in (arr as Array):
					if item is Node3D and is_instance_valid(item):
						out.append(item as Node3D)
		return out

	static func get_laputa_citadel_node(world_ref: Node) -> Node3D:
		if world_ref == null or world_ref.world_builder == null:
			return null
		var wb: Object = world_ref.world_builder
		if "laputa_citadel_node" in wb:
			var lnd: Variant = wb.get("laputa_citadel_node")
			if lnd is Node3D and is_instance_valid(lnd):
				return lnd as Node3D
		return null

	static func gather_sky_lifts(world_ref: Node) -> Array[Node3D]:
		var out: Array[Node3D] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if "sky_lift_nodes" in wb:
			var arr: Variant = wb.get("sky_lift_nodes")
			if arr is Array:
				for item in (arr as Array):
					if item is Node3D and is_instance_valid(item):
						out.append(item as Node3D)
		return out

	static func get_visible_catbus_node(world_ref: Node) -> Node3D:
		if world_ref == null or world_ref.world_builder == null:
			return null
		var wb: Object = world_ref.world_builder
		if "visible_catbus_node" in wb:
			var cnd: Variant = wb.get("visible_catbus_node")
			if cnd is Node3D and is_instance_valid(cnd):
				return cnd as Node3D
		return null

	static func get_sky_airship_info(world_ref: Node) -> Dictionary:
		if world_ref == null or world_ref.world_builder == null:
			return {}
		var wb: Object = world_ref.world_builder
		if not ("sky_airship_node" in wb):
			return {}
		var nd: Variant = wb.get("sky_airship_node")
		if not (nd is Node3D) or not is_instance_valid(nd):
			return {}
		var air_nd := nd as Node3D
		var heading := air_nd.rotation.y
		if "sky_airship_heading" in wb:
			heading = float(wb.get("sky_airship_heading"))
		return {"node": air_nd, "heading": heading}

	static func gather_airship_crates(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("airship_crates" in world_ref):
			return out
		var raw: Variant = world_ref.get("airship_crates")
		if not (raw is Array):
			return out
		for item in (raw as Array):
			if item is Node3D and is_instance_valid(item):
				var nd := item as Node3D
				var is_op := (
					(nd.has_meta("is_opened") and bool(nd.get_meta("is_opened")))
					or ("is_opened" in nd and bool(nd.get("is_opened")))
					or (nd.has_meta("is_claimed") and bool(nd.get_meta("is_claimed")))
					or ("is_claimed" in nd and bool(nd.get("is_claimed")))
				)
				if is_op:
					continue
				var landed := true
				if nd.has_meta("is_landed"):
					landed = bool(nd.get_meta("is_landed"))
				elif "is_landed" in nd:
					landed = bool(nd.get("is_landed"))
				elif "landed" in nd:
					landed = bool(nd.get("landed"))
				elif "is_dropping" in nd:
					landed = not bool(nd.get("is_dropping"))
				elif "is_falling" in nd:
					landed = not bool(nd.get("is_falling"))
				out.append({"node": nd, "pos": nd.global_position, "landed": landed})
			elif item is Dictionary:
				var d := item as Dictionary
				if bool(d.get("opened", false)) or bool(d.get("is_opened", false)) or bool(d.get("claimed", false)):
					continue
				var nd_v: Variant = d.get("node", null)
				var pos_v := Vector3.ZERO
				if nd_v is Node3D and is_instance_valid(nd_v):
					pos_v = (nd_v as Node3D).global_position
				elif d.has("pos") and d["pos"] is Vector3:
					pos_v = d["pos"] as Vector3
				else:
					continue
				var landed_d := bool(d.get("landed", d.get("is_landed", not bool(d.get("dropping", d.get("is_falling", false))))))
				out.append({"node": nd_v, "pos": pos_v, "landed": landed_d})
		return out

	static func get_hot_zone_poi_index(world_ref: Node) -> int:
		if world_ref == null:
			return -1
		if "hot_zone_poi_idx" in world_ref:
			var idx := int(world_ref.get("hot_zone_poi_idx"))
			if idx >= 0 and idx < GameConfig.POI_LOCATIONS.size():
				return idx
		if world_ref.has_method("get_hot_zone_poi"):
			var hz: Variant = world_ref.call("get_hot_zone_poi")
			if hz is Dictionary and not (hz as Dictionary).is_empty():
				var hz_id := String((hz as Dictionary).get("id", ""))
				for i in range(GameConfig.POI_LOCATIONS.size()):
					if String(GameConfig.POI_LOCATIONS[i]["id"]) == hz_id:
						return i
		return -1

	static func get_active_bounty_info(world_ref: Node, player_ref: PlayerController) -> Dictionary:
		if world_ref == null or not is_instance_valid(player_ref) or not world_ref.has_method("get_active_bounty_info"):
			return {}
		var raw: Variant = world_ref.call("get_active_bounty_info", player_ref.entity_id)
		if raw is Dictionary and bool((raw as Dictionary).get("active", false)):
			return raw as Dictionary
		return {}

	static func gather_bounty_boards(world_ref: Node) -> Array[Node3D]:
		var out: Array[Node3D] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if "bounty_board_nodes" in wb:
			var arr: Variant = wb.get("bounty_board_nodes")
			if arr is Array:
				for item in (arr as Array):
					if item is Node3D and is_instance_valid(item):
						out.append(item as Node3D)
		return out

	static func gather_gale_ring_pads(world_ref: Node) -> Array[Node3D]:
		var out: Array[Node3D] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if "gale_ring_pads" in wb:
			var arr: Variant = wb.get("gale_ring_pads")
			if arr is Array:
				for item in (arr as Array):
					if item is Node3D and is_instance_valid(item):
						out.append(item as Node3D)
		return out

	static func gather_zipline_routes(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		var raw: Variant = wb.get("zipline_routes")
		if not (raw is Array):
			return out
		var idx: int = 0
		for item_v in (raw as Array):
			idx += 1
			if not (item_v is Dictionary):
				continue
			var d: Dictionary = item_v as Dictionary
			var ta_v: Variant = d.get("tower_a_pos", d.get("start_world", null))
			var tb_v: Variant = d.get("tower_b_pos", d.get("end_world", null))
			if not (ta_v is Vector3) or not (tb_v is Vector3):
				continue
			var ta: Vector3 = ta_v as Vector3
			var tb: Vector3 = tb_v as Vector3
			var len_f: float = float(d.get("length", ta.distance_to(tb)))
			out.append({
				"id": String(d.get("id", "zipline_%d" % idx)),
				"name": String(d.get("name", "สายเคเบิล #%d" % idx)),
				"tower_a_pos": ta,
				"tower_b_pos": tb,
				"length": len_f
			})
		return out

	static func gather_spirit_vaults(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		var raw: Variant = wb.get("spirit_vaults")
		if not (raw is Array):
			return out
		var idx: int = 0
		for item_v in (raw as Array):
			idx += 1
			if not (item_v is Dictionary):
				continue
			var d: Dictionary = item_v as Dictionary
			var pos_v: Vector3 = Vector3.ZERO
			var nd_v: Variant = d.get("node", null)
			if nd_v is Node3D and is_instance_valid(nd_v):
				pos_v = (nd_v as Node3D).global_position
			elif d.has("pos") and d["pos"] is Vector3:
				pos_v = d["pos"] as Vector3
			else:
				continue
			out.append({
				"id": String(d.get("id", "spirit_vault_%d" % idx)),
				"name": String(d.get("name", "ห้องนิรภัยวิญญาณ #%d" % idx)),
				"pos": pos_v,
				"is_unlocked": bool(d.get("is_unlocked", false))
			})
		return out

	static func draw_zipline_route(ctrl: CanvasItem, pt_a: Vector2, pt_b: Vector2, scale_k: float, is_hovered: bool = false) -> void:
		var dash_len: float = maxf(3.5, 6.2 * scale_k)
		var line_w: float = (2.6 if is_hovered else 2.0) * scale_k
		ctrl.draw_dashed_line(pt_a, pt_b, Color(0.08, 0.11, 0.10, 0.85), line_w + 1.6, dash_len)
		ctrl.draw_dashed_line(pt_a, pt_b, Color(1.0, 0.90, 0.40, 0.98) if is_hovered else Color(0.98, 0.84, 0.34, 0.94), line_w, dash_len)
		ctrl.draw_dashed_line(pt_a, pt_b, Color(0.56, 0.96, 1.0, 0.56), maxf(0.8, 0.9 * scale_k), dash_len * 0.55)
		var dot_r: float = (4.2 if is_hovered else 3.4) * scale_k
		for end_pt: Vector2 in [pt_a, pt_b]:
			if is_hovered:
				ctrl.draw_arc(end_pt, dot_r + 3.2 * scale_k, 0.0, TAU, 16, Color(0.58, 0.96, 1.0, 0.92), 1.7)
			ctrl.draw_circle(end_pt, dot_r + 1.1, Color(0.09, 0.11, 0.10, 0.96))
			ctrl.draw_circle(end_pt, dot_r, Color(0.92, 0.72, 0.24, 0.98))
			ctrl.draw_circle(end_pt, maxf(1.2, dot_r * 0.42), Color(1.0, 0.96, 0.78, 0.99))

	static func draw_spirit_vault_badge(ctrl: CanvasItem, pt: Vector2, is_unlocked: bool, scale_k: float, font: Font, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009)
		var r: float = 7.6 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (4.8 + pulse * 2.4) * scale_k, 0.0, TAU, 24, Color(1.0, 0.94, 0.52, 0.96), 2.2)
		if is_unlocked:
			ctrl.draw_arc(pt, r + (2.6 + pulse * 1.4) * scale_k, 0.0, TAU, 20, Color(0.32, 0.94, 0.58, 0.86), 1.7 * scale_k)
		else:
			ctrl.draw_arc(pt, r + (2.8 + pulse * 3.2) * scale_k, 0.0, TAU, 22, Color(1.0, 0.80, 0.22, 0.92 - pulse * 0.30), 1.9 * scale_k)
		# Mini padlock shackle arch atop shield
		var sh_c: Vector2 = pt + Vector2(0.0, -r * 0.88)
		var sh_col: Color = Color(0.46, 0.98, 0.68, 0.95) if is_unlocked else Color(1.0, 0.90, 0.42, 0.98)
		ctrl.draw_arc(sh_c, r * 0.44, PI, TAU, 10, Color(0.08, 0.10, 0.09, 0.95), 2.8 * scale_k)
		ctrl.draw_arc(sh_c, r * 0.44, PI, TAU, 10, sh_col, 1.5 * scale_k)
		# Shield pentagon body
		var outer_s := PackedVector2Array([
			pt + Vector2(-r, -r * 0.68),
			pt + Vector2(r, -r * 0.68),
			pt + Vector2(r * 0.92, r * 0.26),
			pt + Vector2(0.0, r * 1.08),
			pt + Vector2(-r * 0.92, r * 0.26)
		])
		var inner_r: float = r * 0.82
		var inner_s := PackedVector2Array([
			pt + Vector2(-inner_r, -inner_r * 0.66),
			pt + Vector2(inner_r, -inner_r * 0.66),
			pt + Vector2(inner_r * 0.90, inner_r * 0.25),
			pt + Vector2(0.0, inner_r * 1.04),
			pt + Vector2(-inner_r * 0.90, inner_r * 0.25)
		])
		ctrl.draw_colored_polygon(outer_s, Color(0.09, 0.11, 0.10, 0.98))
		var body_col: Color = Color(0.18, 0.68, 0.42, 0.98) if is_unlocked else Color(0.92, 0.68, 0.16, 0.98)
		var rim_col: Color = Color(0.62, 1.0, 0.78, 0.96) if is_unlocked else Color(1.0, 0.94, 0.62, 0.96)
		ctrl.draw_colored_polygon(inner_s, body_col)
		var rim_loop := outer_s.duplicate()
		rim_loop.append(outer_s[0])
		ctrl.draw_polyline(rim_loop, rim_col, 1.3 * scale_k)
		if font != null:
			var fsz: int = maxi(8, int(roundf(10.0 * scale_k)))
			draw_outlined_text(ctrl, font, pt + Vector2(-8.0 * scale_k, 4.0 * scale_k), "V", 16.0 * scale_k, fsz, Color(0.99, 0.98, 0.92, 0.99), 2, Color(0.06, 0.08, 0.07, 0.98))
		if is_unlocked:
			var ck_pt: Vector2 = pt + Vector2(r * 0.78, -r * 0.64)
			var ck_r: float = maxf(3.2, 4.2 * scale_k)
			ctrl.draw_circle(ck_pt, ck_r + 0.9, Color(0.06, 0.12, 0.09, 0.98))
			ctrl.draw_circle(ck_pt, ck_r, Color(0.24, 0.88, 0.50, 0.99))
			ctrl.draw_polyline(PackedVector2Array([
				ck_pt + Vector2(-ck_r * 0.48, 0.0),
				ck_pt + Vector2(-ck_r * 0.10, ck_r * 0.42),
				ck_pt + Vector2(ck_r * 0.52, -ck_r * 0.40)
			]), Color(0.99, 1.0, 0.97, 0.99), maxf(1.3, 1.6 * scale_k))

	static func gather_fishing_spots(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		var raw: Variant = wb.get("fishing_spots")
		if not (raw is Array):
			return out
		var idx: int = 0
		for item_v in (raw as Array):
			idx += 1
			if not (item_v is Dictionary):
				continue
			var d: Dictionary = item_v as Dictionary
			var pos_v: Vector3 = Vector3.ZERO
			var nd_v: Variant = d.get("node", null)
			if d.has("pos") and d["pos"] is Vector3:
				pos_v = d["pos"] as Vector3
			elif nd_v is Node3D and is_instance_valid(nd_v):
				pos_v = (nd_v as Node3D).global_position
			else:
				continue
			var ch: int = int(d.get("charges", 3))
			var mx: int = maxi(1, int(d.get("max_charges", 3)))
			var rt: float = float(d.get("respawn_timer", 0.0))
			var is_rdy: bool = (ch > 0) or (GameConfig.match_pace == "explore")
			out.append({
				"id": String(d.get("id", "fishing_spot_%d" % idx)),
				"name": String(d.get("name", "ท่าตกปลาวิญญาณ #%d" % idx)),
				"pos": pos_v,
				"charges": ch,
				"max_charges": mx,
				"respawn_timer": rt,
				"ready": is_rdy
			})
		return out

	static func get_soot_goblin_info(world_ref: Node) -> Dictionary:
		if world_ref == null:
			return {}
		var act_v: Variant = world_ref.get("soot_goblin_active")
		if not bool(act_v):
			return {}
		var nd_v: Variant = world_ref.get("soot_goblin_node")
		if not (nd_v is Node3D) or not is_instance_valid(nd_v):
			return {}
		var g_nd: Node3D = nd_v as Node3D
		var hp_v: Variant = world_ref.get("soot_goblin_hp")
		var mhp_v: Variant = world_ref.get("soot_goblin_max_hp")
		var tl_v: Variant = world_ref.get("soot_goblin_time_left")
		return {
			"node": g_nd,
			"pos": g_nd.global_position,
			"hp": float(hp_v) if hp_v != null else 850.0,
			"max_hp": float(mhp_v) if mhp_v != null else 850.0,
			"time_left": float(tl_v) if tl_v != null else 0.0
		}

	static func draw_fishing_pier_badge(ctrl: CanvasItem, pt: Vector2, is_ready: bool, scale_k: float, _font: Font, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0085)
		var r: float = 6.9 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (4.5 + pulse * 2.2) * scale_k, 0.0, TAU, 24, Color(1.0, 0.92, 0.44, 0.96), 2.1)
		if is_ready:
			ctrl.draw_arc(pt, r + (2.3 + pulse * 2.6) * scale_k, 0.0, TAU, 20, Color(0.26, 0.94, 0.98, 0.90 - pulse * 0.28), 1.7 * scale_k)
		else:
			ctrl.draw_arc(pt, r + 1.8 * scale_k, 0.0, TAU, 18, Color(0.56, 0.62, 0.64, 0.52), 1.2 * scale_k)
		# Crisp circular aqua-gold medallion (muted cool gray when resting)
		ctrl.draw_circle(pt, r + 1.1 * scale_k, Color(0.06, 0.10, 0.12, 0.96))
		var bg_col: Color = Color(0.10, 0.48, 0.62, 0.98) if is_ready else Color(0.32, 0.36, 0.39, 0.90)
		var rim_col: Color = Color(1.0, 0.88, 0.40, 0.98) if is_ready else Color(0.62, 0.67, 0.70, 0.82)
		ctrl.draw_circle(pt, r, bg_col)
		ctrl.draw_arc(pt, r, 0.0, TAU, 20, rim_col, 1.5 * scale_k)
		# Stylized crisp koi-fish vector icon facing right inside medallion
		var f_col: Color = Color(1.0, 0.90, 0.44, 0.99) if is_ready else Color(0.76, 0.80, 0.82, 0.86)
		var f_acc: Color = Color(0.52, 0.99, 1.0, 0.98) if is_ready else Color(0.56, 0.60, 0.63, 0.80)
		var body_pts := PackedVector2Array([
			pt + Vector2(r * 0.62, 0.0),
			pt + Vector2(r * 0.16, -r * 0.42),
			pt + Vector2(-r * 0.34, -r * 0.24),
			pt + Vector2(-r * 0.66, -r * 0.44),
			pt + Vector2(-r * 0.48, 0.0),
			pt + Vector2(-r * 0.66, r * 0.44),
			pt + Vector2(-r * 0.34, r * 0.24),
			pt + Vector2(r * 0.16, r * 0.42)
		])
		ctrl.draw_colored_polygon(body_pts, f_col)
		ctrl.draw_line(pt + Vector2(-r * 0.16, -r * 0.22), pt + Vector2(r * 0.10, r * 0.18), f_acc, maxf(1.0, 1.2 * scale_k))
		ctrl.draw_circle(pt + Vector2(r * 0.30, -r * 0.08), maxf(0.9, 1.1 * scale_k), Color(0.06, 0.10, 0.12, 0.98))

	static func draw_soot_goblin_badge(ctrl: CanvasItem, pt: Vector2, scale_k: float, font: Font, draw_label: bool = false, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.014)
		var r: float = 7.6 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (6.4 + pulse * 3.0) * scale_k, 0.0, TAU, 26, Color(1.0, 0.95, 0.52, 0.98), 2.4)
		# Pulsing gold-magenta Treasure Goblin rings
		ctrl.draw_arc(pt, r + (3.6 + pulse * 4.8) * scale_k, 0.0, TAU, 24, Color(1.0, 0.28, 0.84, 0.95 - pulse * 0.30), 2.1 * scale_k)
		ctrl.draw_arc(pt, r + (1.8 + pulse * 2.2) * scale_k, 0.0, TAU, 22, Color(1.0, 0.86, 0.22, 0.96), 1.6 * scale_k)
		# Dark outline + magenta-rimmed golden coin medallion
		ctrl.draw_circle(pt, r + 1.3 * scale_k, Color(0.10, 0.05, 0.12, 0.98))
		ctrl.draw_circle(pt, r, Color(0.46, 0.10, 0.44, 0.98))
		ctrl.draw_arc(pt, r, 0.0, TAU, 22, Color(1.0, 0.86, 0.26, 0.99), 1.8 * scale_k)
		# Stylized golden treasure sack silhouette inside medallion
		var bag_pts := PackedVector2Array([
			pt + Vector2(-r * 0.24, -r * 0.56),
			pt + Vector2(r * 0.24, -r * 0.56),
			pt + Vector2(r * 0.16, -r * 0.26),
			pt + Vector2(r * 0.56, r * 0.16),
			pt + Vector2(r * 0.42, r * 0.58),
			pt + Vector2(-r * 0.42, r * 0.58),
			pt + Vector2(-r * 0.56, r * 0.16),
			pt + Vector2(-r * 0.16, -r * 0.26)
		])
		ctrl.draw_colored_polygon(bag_pts, Color(1.0, 0.84, 0.22, 0.99))
		ctrl.draw_line(pt + Vector2(-r * 0.22, -r * 0.26), pt + Vector2(r * 0.22, -r * 0.26), Color(1.0, 0.34, 0.86, 0.99), maxf(1.3, 1.7 * scale_k))
		ctrl.draw_circle(pt + Vector2(0.0, r * 0.18), maxf(1.5, 2.0 * scale_k), Color(1.0, 0.98, 0.72, 0.98))
		if draw_label and font != null:
			draw_outlined_text(ctrl, font, pt + Vector2(-60.0, 15.0 * scale_k), "💰 GOLD GOBLIN!", 120.0, 10, Color(1.0, 0.86, 0.36, 0.99), 3, Color(0.24, 0.04, 0.22, 0.98))

	static func get_frost_wyrm_info(world_ref: Node) -> Dictionary:
		if world_ref == null or not ("world_boss_frost_wyrm" in world_ref):
			return {}
		var wb_raw: Variant = world_ref.get("world_boss_frost_wyrm")
		if not (wb_raw is Node3D) or not is_instance_valid(wb_raw):
			return {}
		var wb_nd: Node3D = wb_raw as Node3D
		if not bool(wb_nd.get("is_alive")):
			return {}
		var hp_v: Variant = wb_nd.get("hp")
		var mhp_v: Variant = wb_nd.get("max_hp")
		var ph_v: Variant = wb_nd.get("phase")
		var nm_v: Variant = wb_nd.get("boss_name")
		return {
			"node": wb_nd,
			"pos": wb_nd.global_position,
			"hp": float(hp_v) if hp_v != null else 4600.0,
			"max_hp": float(mhp_v) if mhp_v != null else 4600.0,
			"phase": int(ph_v) if ph_v != null else 1,
			"name": String(nm_v) if nm_v != null else "Frostpeak Glacier Wyrm"
		}

	static func get_frost_wyrm_arena_xz(world_ref: Node) -> Variant:
		if world_ref != null and "world_builder" in world_ref and world_ref.world_builder != null:
			var wb: Object = world_ref.world_builder
			if "frost_wyrm_arena_pos" in wb:
				var ap_v: Variant = wb.get("frost_wyrm_arena_pos")
				if ap_v is Vector3 and (ap_v as Vector3).length_squared() > 1.0:
					var ap3: Vector3 = ap_v as Vector3
					return Vector2(ap3.x, ap3.z)
			if "frost_wyrm_arena_node" in wb:
				var an_v: Variant = wb.get("frost_wyrm_arena_node")
				if an_v is Node3D and is_instance_valid(an_v):
					var an3: Vector3 = (an_v as Node3D).global_position
					return Vector2(an3.x, an3.z)
		var fw_live: Dictionary = get_frost_wyrm_info(world_ref)
		if not fw_live.is_empty():
			var wp3: Vector3 = fw_live["pos"] as Vector3
			return Vector2(wp3.x, wp3.z)
		var tm_scr: Script = TerrainMath
		var tm_consts: Dictionary = tm_scr.get_script_constant_map() if tm_scr != null else {}
		if tm_consts.has("FROST_WYRM_ARENA_CENTER"):
			var c_v: Variant = tm_consts["FROST_WYRM_ARENA_CENTER"]
			if c_v is Vector2:
				return c_v as Vector2
		return null

	static func draw_frost_wyrm_marker(ctrl: CanvasItem, pt: Vector2, scale_k: float, font: Font, draw_label: bool = false, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0095 + 0.8)
		var r: float = 7.2 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (5.8 + pulse * 2.6) * scale_k, 0.0, TAU, 26, Color(0.84, 0.99, 1.0, 0.98), 2.4)
		ctrl.draw_arc(pt, r + (3.2 + pulse * 4.4) * scale_k, 0.0, TAU, 22, Color(0.32, 0.92, 1.0, 0.95 - pulse * 0.32), 2.1 * scale_k)
		var outer_d := PackedVector2Array([
			pt + Vector2(0.0, -r - 1.5 * scale_k),
			pt + Vector2(r + 0.4 * scale_k, 0.0),
			pt + Vector2(0.0, r + 1.5 * scale_k),
			pt + Vector2(-r - 0.4 * scale_k, 0.0)
		])
		var mid_d := PackedVector2Array([
			pt + Vector2(0.0, -r),
			pt + Vector2(r * 0.86, 0.0),
			pt + Vector2(0.0, r),
			pt + Vector2(-r * 0.86, 0.0)
		])
		var core_d := PackedVector2Array([
			pt + Vector2(0.0, -r * 0.46),
			pt + Vector2(r * 0.40, 0.0),
			pt + Vector2(0.0, r * 0.46),
			pt + Vector2(-r * 0.40, 0.0)
		])
		ctrl.draw_colored_polygon(outer_d, Color(0.05, 0.12, 0.18, 0.98))
		ctrl.draw_colored_polygon(mid_d, Color(0.32, 0.88, 1.0, 0.99))
		ctrl.draw_colored_polygon(core_d, Color(0.92, 0.99, 1.0, 0.99))
		var rim_d := outer_d.duplicate()
		rim_d.append(outer_d[0])
		ctrl.draw_polyline(rim_d, Color(0.76, 0.98, 1.0, 0.96), maxf(1.2, 1.4 * scale_k))
		if draw_label and font != null:
			var fsz: int = 9 if scale_k < 0.9 else 10
			draw_outlined_text(ctrl, font, pt + Vector2(-62.0, 17.5 * scale_k), GameConfig.tr_keyed("❄️ Frost Wyrm Arena", "❄️ ลานมังกรหิมะ"), 124.0, fsz, Color(0.76, 0.98, 1.0, 0.99), 3, Color(0.04, 0.12, 0.20, 0.98))

	static func get_sun_sphinx_info(world_ref: Node) -> Dictionary:
		if world_ref == null or not ("world_boss_sun_sphinx" in world_ref):
			return {}
		var wb_raw: Variant = world_ref.get("world_boss_sun_sphinx")
		if not (wb_raw is Node3D) or not is_instance_valid(wb_raw):
			return {}
		var wb_nd: Node3D = wb_raw as Node3D
		if not bool(wb_nd.get("is_alive")):
			return {}
		var hp_v: Variant = wb_nd.get("hp")
		var mhp_v: Variant = wb_nd.get("max_hp")
		var ph_v: Variant = wb_nd.get("phase")
		var nm_v: Variant = wb_nd.get("boss_name")
		return {
			"node": wb_nd,
			"pos": wb_nd.global_position,
			"hp": float(hp_v) if hp_v != null else 4800.0,
			"max_hp": float(mhp_v) if mhp_v != null else 4800.0,
			"phase": int(ph_v) if ph_v != null else 1,
			"name": String(nm_v) if nm_v != null else "Dune Sphinx Sun-Guardian"
		}

	static func get_sun_sphinx_arena_xz(world_ref: Node) -> Variant:
		if world_ref != null and "world_builder" in world_ref and world_ref.world_builder != null:
			var wb: Object = world_ref.world_builder
			if "sun_sphinx_arena_pos" in wb:
				var ap_v: Variant = wb.get("sun_sphinx_arena_pos")
				if ap_v is Vector3 and (ap_v as Vector3).length_squared() > 1.0:
					var ap3: Vector3 = ap_v as Vector3
					return Vector2(ap3.x, ap3.z)
			if "sun_sphinx_arena_node" in wb:
				var an_v: Variant = wb.get("sun_sphinx_arena_node")
				if an_v is Node3D and is_instance_valid(an_v):
					var an3: Vector3 = (an_v as Node3D).global_position
					return Vector2(an3.x, an3.z)
		var sx_live: Dictionary = get_sun_sphinx_info(world_ref)
		if not sx_live.is_empty():
			var wp3: Vector3 = sx_live["pos"] as Vector3
			return Vector2(wp3.x, wp3.z)
		var tm_scr: Script = TerrainMath
		var tm_consts: Dictionary = tm_scr.get_script_constant_map() if tm_scr != null else {}
		if tm_consts.has("SUN_SPHINX_ARENA_CENTER"):
			var c_v: Variant = tm_consts["SUN_SPHINX_ARENA_CENTER"]
			if c_v is Vector2:
				return c_v as Vector2
		return null

	static func draw_sun_sphinx_marker(ctrl: CanvasItem, pt: Vector2, scale_k: float, font: Font, draw_label: bool = false, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0095 + 1.6)
		var r: float = 7.4 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (6.0 + pulse * 2.8) * scale_k, 0.0, TAU, 26, Color(1.0, 0.96, 0.62, 0.98), 2.4)
		ctrl.draw_arc(pt, r + (3.4 + pulse * 4.5) * scale_k, 0.0, TAU, 24, Color(0.24, 0.90, 0.88, 0.94 - pulse * 0.30), 2.1 * scale_k)
		var outer_d := PackedVector2Array([
			pt + Vector2(0.0, -r - 1.5 * scale_k),
			pt + Vector2(r + 0.6 * scale_k, 0.0),
			pt + Vector2(0.0, r + 1.5 * scale_k),
			pt + Vector2(-r - 0.6 * scale_k, 0.0)
		])
		var mid_d := PackedVector2Array([
			pt + Vector2(0.0, -r),
			pt + Vector2(r * 0.88, 0.0),
			pt + Vector2(0.0, r),
			pt + Vector2(-r * 0.88, 0.0)
		])
		var core_d := PackedVector2Array([
			pt + Vector2(0.0, -r * 0.44),
			pt + Vector2(r * 0.40, 0.0),
			pt + Vector2(0.0, r * 0.44),
			pt + Vector2(-r * 0.40, 0.0)
		])
		ctrl.draw_colored_polygon(outer_d, Color(0.16, 0.10, 0.04, 0.98))
		ctrl.draw_colored_polygon(mid_d, Color(1.0, 0.80, 0.24, 0.99))
		ctrl.draw_colored_polygon(core_d, Color(0.26, 0.94, 0.92, 0.99))
		var rim_d := outer_d.duplicate()
		rim_d.append(outer_d[0])
		ctrl.draw_polyline(rim_d, Color(1.0, 0.94, 0.56, 0.98), maxf(1.2, 1.4 * scale_k))
		if draw_label and font != null:
			var fsz: int = 9 if scale_k < 0.9 else 10
			draw_outlined_text(ctrl, font, pt + Vector2(-68.0, 17.5 * scale_k), GameConfig.tr_keyed("☀️ Sun Sphinx Arena", "☀️ ลานสฟิงซ์สุริยัน"), 136.0, fsz, Color(1.0, 0.92, 0.50, 0.99), 3, Color(0.20, 0.12, 0.04, 0.98))

	static func gather_phase6_enterables(world_ref: Node) -> Array[Dictionary]:
		var clock_xz: Vector2 = Vector2(262.0, -214.0)
		var koriko_xz: Vector2 = Vector2(-304.0, -18.0)
		var clock_found: bool = false
		var koriko_found: bool = false
		if world_ref != null and "world_builder" in world_ref and world_ref.world_builder != null:
			var wb: Object = world_ref.world_builder
			if "enterable_clocktower_node" in wb:
				var cn_v: Variant = wb.get("enterable_clocktower_node")
				if cn_v is Node3D and is_instance_valid(cn_v):
					var cn3: Vector3 = (cn_v as Node3D).global_position
					clock_xz = Vector2(cn3.x, cn3.z)
					clock_found = true
			if "enterable_koriko_inn_node" in wb:
				var kn_v: Variant = wb.get("enterable_koriko_inn_node")
				if kn_v is Node3D and is_instance_valid(kn_v):
					var kn3: Vector3 = (kn_v as Node3D).global_position
					koriko_xz = Vector2(kn3.x, kn3.z)
					koriko_found = true
			var wb_scr: Script = wb.get_script() as Script
			if wb_scr != null:
				var cmap: Dictionary = wb_scr.get_script_constant_map()
				if not clock_found and cmap.has("ENTERABLE_CLOCKTOWER_POS") and cmap["ENTERABLE_CLOCKTOWER_POS"] is Vector2:
					clock_xz = cmap["ENTERABLE_CLOCKTOWER_POS"] as Vector2
				if not koriko_found and cmap.has("ENTERABLE_KORIKO_INN_POS") and cmap["ENTERABLE_KORIKO_INN_POS"] is Vector2:
					koriko_xz = cmap["ENTERABLE_KORIKO_INN_POS"] as Vector2
		return [
			{
				"id": "sunstone_clocktower",
				"pos": clock_xz,
				"label": "🕰️ หอนาฬิกาซันสโตน",
				"title": "🕰️ หอนาฬิกาซันสโตน (Sunstone Clocktower)",
				"cat": "อาคาร 2 ชั้นเข้าได้ #16 • Autumn Belfry",
				"desc": "หอนาฬิกาฤดูใบไม้ร่วง 2 ชั้นเดินเข้าได้ มีหีบทองชั้น 1–2 และระเบียงชมวิวกระโดดร่อน!",
				"col": Color(0.98, 0.74, 0.34),
				"outline": Color(0.20, 0.11, 0.04, 0.96)
			},
			{
				"id": "koriko_seaside_inn",
				"pos": koriko_xz,
				"label": "🏡 โรงเตี๊ยมโคริโกะ",
				"title": "🏡 โรงเตี๊ยมโคริโกะ (Koriko Seaside Inn)",
				"cat": "อาคาร 2 ชั้นเข้าได้ #17 • Seaside Inn",
				"desc": "โรงเตี๊ยมชายฝั่งโคริโกะ 2 ชั้นเดินเข้าได้ มีหีบทองชั้น 1–2 และระเบียงรับลมทะเล!",
				"col": Color(0.98, 0.64, 0.50),
				"outline": Color(0.22, 0.09, 0.06, 0.96)
			}
		]

	static func draw_phase6_enterable_marker(ctrl: CanvasItem, pt: Vector2, label_text: String, col: Color, outline_col: Color, font: Font, is_hovered: bool = false) -> void:
		if is_hovered:
			var hpulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			ctrl.draw_arc(pt, 9.5 + hpulse * 2.5, 0.0, TAU, 22, Color(1.0, 0.94, 0.52, 0.96), 2.0)
		var house := PackedVector2Array([
			pt + Vector2(0.0, -5.6),
			pt + Vector2(5.2, -0.8),
			pt + Vector2(4.0, 4.8),
			pt + Vector2(-4.0, 4.8),
			pt + Vector2(-5.2, -0.8)
		])
		ctrl.draw_circle(pt, 6.2, Color(0.08, 0.09, 0.08, 0.72))
		ctrl.draw_colored_polygon(house, col)
		var rim := house.duplicate()
		rim.append(house[0])
		ctrl.draw_polyline(rim, Color(0.99, 0.96, 0.88, 0.92), 1.2)
		if font != null and not label_text.is_empty():
			draw_outlined_text(ctrl, font, pt + Vector2(-66.0, 15.0), label_text, 132.0, 9, col.lightened(0.26), 3, outline_col)

	static func gather_starfall_crystals(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("starfall_crystals" in world_ref):
			return out
		var raw_arr: Variant = world_ref.get("starfall_crystals")
		if not (raw_arr is Array):
			return out
		for entry_v in (raw_arr as Array):
			if not (entry_v is Dictionary):
				continue
			var entry: Dictionary = entry_v as Dictionary
			if bool(entry.get("harvested", false)):
				continue
			var pos_v: Variant = entry.get("pos", null)
			var pos3: Vector3 = Vector3.ZERO
			var has_pos: bool = false
			if pos_v is Vector3:
				pos3 = pos_v as Vector3
				has_pos = true
			else:
				var nd_v: Variant = entry.get("node", null)
				if nd_v is Node3D and is_instance_valid(nd_v):
					pos3 = (nd_v as Node3D).global_position
					has_pos = true
			if not has_pos:
				continue
			out.append({
				"id": int(entry.get("id", -1)),
				"pos": pos3,
				"is_golden": bool(entry.get("is_golden", false)),
				"ttl": float(entry.get("ttl", 0.0))
			})
		return out

	static func draw_starfall_crystal_marker(ctrl: CanvasItem, pt: Vector2, is_golden: bool, scale_k: float, font: Font, draw_label: bool = false, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0115 + (0.0 if is_golden else 1.7))
		var r: float = (6.8 if is_golden else 5.6) * scale_k
		var outer_col: Color = Color(1.0, 0.86, 0.28, 0.99) if is_golden else Color(1.0, 0.74, 0.92, 0.98)
		var ring_col: Color = Color(1.0, 0.90, 0.36, 0.94 - pulse * 0.32) if is_golden else Color(0.98, 0.80, 0.96, 0.90 - pulse * 0.32)
		var core_col: Color = Color(1.0, 0.99, 0.84, 0.99) if is_golden else Color(0.84, 0.99, 0.96, 0.99)
		if is_hovered:
			ctrl.draw_arc(pt, r + (5.2 + pulse * 2.4) * scale_k, 0.0, TAU, 22, Color(1.0, 0.96, 0.68, 0.98), 2.2)
		ctrl.draw_arc(pt, r + (2.4 + pulse * 3.8) * scale_k, 0.0, TAU, 20, ring_col, 1.8 * scale_k)
		# Sparkling 4-point Konpeito sugar-star diamond
		var k_in: float = r * 0.38
		var star_out := PackedVector2Array([
			pt + Vector2(0.0, -(r + 1.2 * scale_k)),
			pt + Vector2(k_in + 0.8 * scale_k, -(k_in + 0.8 * scale_k)),
			pt + Vector2(r + 1.2 * scale_k, 0.0),
			pt + Vector2(k_in + 0.8 * scale_k, k_in + 0.8 * scale_k),
			pt + Vector2(0.0, r + 1.2 * scale_k),
			pt + Vector2(-(k_in + 0.8 * scale_k), k_in + 0.8 * scale_k),
			pt + Vector2(-(r + 1.2 * scale_k), 0.0),
			pt + Vector2(-(k_in + 0.8 * scale_k), -(k_in + 0.8 * scale_k))
		])
		var star_in := PackedVector2Array([
			pt + Vector2(0.0, -r),
			pt + Vector2(k_in, -k_in),
			pt + Vector2(r, 0.0),
			pt + Vector2(k_in, k_in),
			pt + Vector2(0.0, r),
			pt + Vector2(-k_in, k_in),
			pt + Vector2(-r, 0.0),
			pt + Vector2(-k_in, -k_in)
		])
		ctrl.draw_colored_polygon(star_out, Color(0.14, 0.08, 0.16, 0.96))
		ctrl.draw_colored_polygon(star_in, outer_col)
		ctrl.draw_circle(pt, maxf(1.4, r * 0.28), core_col)
		if draw_label and font != null:
			var ltxt: String = "☄️ ดาวทอง" if is_golden else "☄️ คอนเปโตะ"
			var lcol: Color = Color(1.0, 0.94, 0.52, 0.99) if is_golden else Color(1.0, 0.86, 0.96, 0.98)
			draw_outlined_text(ctrl, font, pt + Vector2(-46.0, -10.5 * scale_k), ltxt, 92.0, 9, lcol, 2, Color(0.14, 0.06, 0.16, 0.96))

	static func gather_sun_sail_pads(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if not ("sun_sail_pads" in wb):
			return out
		var raw_pads: Variant = wb.get("sun_sail_pads")
		if not (raw_pads is Array):
			return out
		for entry_v in (raw_pads as Array):
			if not (entry_v is Dictionary):
				continue
			var entry: Dictionary = entry_v as Dictionary
			var pos_v: Variant = entry.get("pos", null)
			var pos3: Vector3 = Vector3.ZERO
			var has_pos: bool = false
			if pos_v is Vector3:
				pos3 = pos_v as Vector3
				has_pos = true
			else:
				var nd_v: Variant = entry.get("node", null)
				if nd_v is Node3D and is_instance_valid(nd_v):
					pos3 = (nd_v as Node3D).global_position
					has_pos = true
			if not has_pos:
				continue
			var dir_v: Variant = entry.get("dir", Vector3(0.0, 0.0, -1.0))
			var dir3: Vector3 = dir_v as Vector3 if (dir_v is Vector3) else Vector3(0.0, 0.0, -1.0)
			out.append({
				"id": String(entry.get("id", "")),
				"name": String(entry.get("name", "แท่นใบเรือลม")),
				"pos": pos3,
				"dir": dir3
			})
		return out

	static func draw_sun_sail_pad_chevron(ctrl: CanvasItem, pt: Vector2, launch_dir: Vector3, scale_k: float, _font: Font, is_hovered: bool = false) -> void:
		var fwd := Vector2(launch_dir.x, launch_dir.z)
		if fwd.length_squared() < 0.001:
			fwd = Vector2(0.0, -1.0)
		else:
			fwd = fwd.normalized()
		var right := Vector2(-fwd.y, fwd.x)
		var r: float = 6.2 * scale_k
		if is_hovered:
			var hpulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			ctrl.draw_arc(pt, r + (4.2 + hpulse * 2.2) * scale_k, 0.0, TAU, 22, Color(1.0, 0.90, 0.42, 0.96), 2.0)
		var outer := PackedVector2Array([
			pt + fwd * (r * 1.18),
			pt - fwd * (r * 0.78) + right * (r * 0.96),
			pt - fwd * (r * 0.34),
			pt - fwd * (r * 0.78) - right * (r * 0.96)
		])
		var inner := PackedVector2Array([
			pt + fwd * (r * 0.92),
			pt - fwd * (r * 0.56) + right * (r * 0.70),
			pt - fwd * (r * 0.22),
			pt - fwd * (r * 0.56) - right * (r * 0.70)
		])
		ctrl.draw_colored_polygon(outer, Color(0.08, 0.14, 0.14, 0.95))
		ctrl.draw_colored_polygon(inner, Color(0.18, 0.82, 0.84, 0.96))
		var rim := outer.duplicate()
		rim.append(outer[0])
		ctrl.draw_polyline(rim, Color(1.0, 0.84, 0.30, 0.98), maxf(1.2, 1.5 * scale_k))
		ctrl.draw_line(pt + fwd * (r * 0.74), pt - fwd * (r * 0.20), Color(1.0, 0.92, 0.50, 0.95), maxf(1.2, 1.4 * scale_k))

	static func gather_scout_flare_enemies(world_ref: Node, player_ref: PlayerController, max_range: float = 55.0) -> Array[Combatant]:
		var out: Array[Combatant] = []
		if world_ref == null or not is_instance_valid(player_ref):
			return out
		if not ("scout_flare_timer" in player_ref) or float(player_ref.scout_flare_timer) <= 0.0:
			return out
		if not ("combatants" in world_ref):
			return out
		for c_raw in world_ref.combatants.values():
			if c_raw is Combatant and is_instance_valid(c_raw):
				var other := c_raw as Combatant
				if other == player_ref or other.team_id == player_ref.team_id or other.life_state == Combatant.LifeState.ELIMINATED:
					continue
				if player_ref.global_position.distance_to(other.global_position) <= max_range:
					out.append(other)
		return out

	static func gather_night_market_stalls(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if not ("night_market_stalls" in wb):
			return out
		var raw: Variant = wb.get("night_market_stalls")
		if not (raw is Array):
			return out
		var idx: int = 0
		for entry_v in (raw as Array):
			idx += 1
			if not (entry_v is Dictionary):
				continue
			var d: Dictionary = entry_v as Dictionary
			var pos3: Vector3 = Vector3.ZERO
			var has_pos: bool = false
			var nd_v: Variant = d.get("node", null)
			if nd_v is Node3D and is_instance_valid(nd_v):
				pos3 = (nd_v as Node3D).global_position
				has_pos = true
			elif d.has("pos") and d["pos"] is Vector3:
				pos3 = d["pos"] as Vector3
				has_pos = true
			if not has_pos:
				continue
			out.append({
				"id": String(d.get("id", "night_market_%d" % idx)),
				"name": String(d.get("name", "ตลาดค่ำราเมงและดังโงะ #%d" % idx)),
				"name_en": String(d.get("name_en", "Night-Market Stall #%d" % idx)),
				"pos": pos3,
				"node": nd_v
			})
		return out

	static func gather_sky_lantern_altars(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if not ("sky_lantern_altars" in wb):
			return out
		var raw: Variant = wb.get("sky_lantern_altars")
		if not (raw is Array):
			return out
		var cds_dict: Dictionary = {}
		if "_sky_lantern_cds" in world_ref:
			var raw_cds: Variant = world_ref.get("_sky_lantern_cds")
			if raw_cds is Dictionary:
				cds_dict = raw_cds as Dictionary
		var idx: int = 0
		for entry_v in (raw as Array):
			idx += 1
			if not (entry_v is Dictionary):
				continue
			var d: Dictionary = entry_v as Dictionary
			var pos3: Vector3 = Vector3.ZERO
			var has_pos: bool = false
			var nd_v: Variant = d.get("node", null)
			if nd_v is Node3D and is_instance_valid(nd_v):
				pos3 = (nd_v as Node3D).global_position
				has_pos = true
			elif d.has("pos") and d["pos"] is Vector3:
				pos3 = d["pos"] as Vector3
				has_pos = true
			if not has_pos:
				continue
			var aid: String = String(d.get("id", "sky_lantern_altar_%d" % idx))
			var cd_left: float = float(cds_dict.get(aid, 0.0)) if cds_dict.has(aid) else 0.0
			out.append({
				"id": aid,
				"name": String(d.get("name", "แท่นปล่อยโคมลอย #%d" % idx)),
				"name_en": String(d.get("name_en", "Sky Lantern Altar #%d" % idx)),
				"pos": pos3,
				"node": nd_v,
				"cd_left": maxf(0.0, cd_left),
				"ready": cd_left <= 0.1
			})
		return out

	static func gather_sky_lantern_revealed_enemies(world_ref: Node, player_ref: PlayerController) -> Array[Combatant]:
		var out: Array[Combatant] = []
		if world_ref == null or not is_instance_valid(player_ref):
			return out
		if not ("sky_lantern_revealed_enemies" in world_ref) or not ("combatants" in world_ref):
			return out
		var raw_rev: Variant = world_ref.get("sky_lantern_revealed_enemies")
		if not (raw_rev is Dictionary) or (raw_rev as Dictionary).is_empty():
			return out
		var rev_dict: Dictionary = raw_rev as Dictionary
		var combs_v: Variant = world_ref.get("combatants")
		if not (combs_v is Dictionary):
			return out
		var combs: Dictionary = combs_v as Dictionary
		for eid_raw in rev_dict.keys():
			if float(rev_dict[eid_raw]) <= 0.0:
				continue
			var c_raw: Variant = combs.get(eid_raw, null)
			if c_raw == null and (eid_raw is String) and String(eid_raw).is_valid_int():
				c_raw = combs.get(int(String(eid_raw)), null)
			elif c_raw == null and (eid_raw is int):
				c_raw = combs.get(str(eid_raw), null)
			if c_raw is Combatant and is_instance_valid(c_raw):
				var other: Combatant = c_raw as Combatant
				if other == player_ref or other.team_id == player_ref.team_id or other.life_state == Combatant.LifeState.ELIMINATED:
					continue
				if not (other in out):
					out.append(other)
		return out

	static func draw_night_market_stall_badge(ctrl: CanvasItem, pt: Vector2, scale_k: float, font: Font, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0085 + 0.5)
		var r: float = 7.0 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (4.6 + pulse * 2.4) * scale_k, 0.0, TAU, 24, Color(1.0, 0.92, 0.48, 0.98), 2.1)
		ctrl.draw_arc(pt, r + (2.0 + pulse * 2.0) * scale_k, 0.0, TAU, 20, Color(1.0, 0.62, 0.34, 0.84 - pulse * 0.24), 1.6 * scale_k)
		ctrl.draw_circle(pt, r + 1.2 * scale_k, Color(0.14, 0.06, 0.06, 0.96))
		ctrl.draw_circle(pt, r, Color(0.76, 0.18, 0.16, 0.98))
		ctrl.draw_arc(pt, r, 0.0, TAU, 20, Color(1.0, 0.86, 0.42, 0.98), 1.5 * scale_k)
		# Crisp warm ramen bowl silhouette + golden steam accents
		var bowl_pts := PackedVector2Array([
			pt + Vector2(-r * 0.58, 0.0),
			pt + Vector2(r * 0.58, 0.0),
			pt + Vector2(r * 0.42, r * 0.48),
			pt + Vector2(-r * 0.42, r * 0.48)
		])
		ctrl.draw_colored_polygon(bowl_pts, Color(1.0, 0.94, 0.78, 0.98))
		ctrl.draw_line(pt + Vector2(-r * 0.56, -r * 0.12), pt + Vector2(r * 0.56, -r * 0.12), Color(1.0, 0.84, 0.32, 0.98), maxf(1.2, 1.5 * scale_k))
		ctrl.draw_line(pt + Vector2(-r * 0.24, -r * 0.52), pt + Vector2(-r * 0.24, -r * 0.24), Color(1.0, 0.95, 0.84, 0.92), maxf(1.0, 1.2 * scale_k))
		ctrl.draw_line(pt + Vector2(r * 0.06, -r * 0.58), pt + Vector2(r * 0.06, -r * 0.26), Color(1.0, 0.95, 0.84, 0.92), maxf(1.0, 1.2 * scale_k))
		ctrl.draw_line(pt + Vector2(r * 0.32, -r * 0.48), pt + Vector2(r * 0.32, -r * 0.24), Color(1.0, 0.95, 0.84, 0.92), maxf(1.0, 1.2 * scale_k))
		if font != null and scale_k >= 0.95:
			draw_outlined_text(ctrl, font, pt + Vector2(-40.0, 15.0 * scale_k), GameConfig.tr_keyed("🍜 Night Market", "🍜 ตลาดค่ำ"), 80.0, 9, Color(1.0, 0.90, 0.56, 0.98), 2, Color(0.20, 0.06, 0.05, 0.96))

	static func draw_sky_lantern_altar_badge(ctrl: CanvasItem, pt: Vector2, is_ready: bool, scale_k: float, font: Font, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0095 + 1.4)
		var r: float = 7.2 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (4.8 + pulse * 2.5) * scale_k, 0.0, TAU, 24, Color(1.0, 0.94, 0.56, 0.98), 2.2)
		if is_ready:
			ctrl.draw_arc(pt, r + (2.4 + pulse * 2.8) * scale_k, 0.0, TAU, 20, Color(1.0, 0.78, 0.28, 0.90 - pulse * 0.28), 1.8 * scale_k)
		else:
			ctrl.draw_arc(pt, r + 1.8 * scale_k, 0.0, TAU, 18, Color(0.62, 0.56, 0.52, 0.56), 1.2 * scale_k)
		ctrl.draw_circle(pt, r + 1.2 * scale_k, Color(0.14, 0.08, 0.05, 0.96))
		var bg_c: Color = Color(0.32, 0.14, 0.12, 0.98) if is_ready else Color(0.30, 0.30, 0.32, 0.90)
		var rim_c: Color = Color(1.0, 0.86, 0.34, 0.99) if is_ready else Color(0.68, 0.64, 0.60, 0.82)
		ctrl.draw_circle(pt, r, bg_c)
		ctrl.draw_arc(pt, r, 0.0, TAU, 20, rim_c, 1.5 * scale_k)
		# Glowing Japanese sky lantern silhouette
		var l_body: Color = Color(1.0, 0.78, 0.26, 0.99) if is_ready else Color(0.76, 0.72, 0.68, 0.86)
		var l_core: Color = Color(1.0, 0.97, 0.78, 0.99) if is_ready else Color(0.86, 0.84, 0.82, 0.84)
		var lant_pts := PackedVector2Array([
			pt + Vector2(-r * 0.34, -r * 0.54),
			pt + Vector2(r * 0.34, -r * 0.54),
			pt + Vector2(r * 0.48, -r * 0.10),
			pt + Vector2(r * 0.32, r * 0.44),
			pt + Vector2(-r * 0.32, r * 0.44),
			pt + Vector2(-r * 0.48, -r * 0.10)
		])
		ctrl.draw_colored_polygon(lant_pts, l_body)
		ctrl.draw_circle(pt + Vector2(0.0, -r * 0.04), maxf(1.4, r * 0.24), l_core)
		ctrl.draw_line(pt + Vector2(-r * 0.28, r * 0.48), pt + Vector2(r * 0.28, r * 0.48), Color(0.92, 0.28, 0.22, 0.98), maxf(1.2, 1.5 * scale_k))
		if font != null and scale_k >= 0.95:
			draw_outlined_text(ctrl, font, pt + Vector2(-40.0, 15.5 * scale_k), GameConfig.tr_keyed("🏮 Sky Lanterns", "🏮 โคมลอย"), 80.0, 9, Color(1.0, 0.92, 0.52, 0.98) if is_ready else Color(0.80, 0.78, 0.76, 0.86), 2, Color(0.18, 0.08, 0.04, 0.96))

	static func draw_sky_lantern_revealed_enemy(ctrl: CanvasItem, pt: Vector2, scale_k: float, font: Font, enemy_name: String = "") -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.015)
		var r: float = 5.4 * scale_k
		ctrl.draw_arc(pt, r + (3.6 + pulse * 4.4) * scale_k, 0.0, TAU, 20, Color(1.0, 0.84, 0.28, 0.94 - pulse * 0.32), 2.0 * scale_k)
		ctrl.draw_arc(pt, r + (1.4 + pulse * 1.8) * scale_k, 0.0, TAU, 18, Color(0.98, 0.24, 0.22, 0.94), 1.6 * scale_k)
		var outer := PackedVector2Array([
			pt + Vector2(0.0, -(r + 1.3 * scale_k)),
			pt + Vector2(r + 1.1 * scale_k, 0.0),
			pt + Vector2(0.0, r + 1.3 * scale_k),
			pt + Vector2(-(r + 1.1 * scale_k), 0.0)
		])
		var mid := PackedVector2Array([
			pt + Vector2(0.0, -r),
			pt + Vector2(r * 0.90, 0.0),
			pt + Vector2(0.0, r),
			pt + Vector2(-r * 0.90, 0.0)
		])
		var core := PackedVector2Array([
			pt + Vector2(0.0, -r * 0.44),
			pt + Vector2(r * 0.40, 0.0),
			pt + Vector2(0.0, r * 0.44),
			pt + Vector2(-r * 0.40, 0.0)
		])
		ctrl.draw_colored_polygon(outer, Color(0.16, 0.05, 0.05, 0.98))
		ctrl.draw_colored_polygon(mid, Color(0.98, 0.26, 0.22, 0.99))
		ctrl.draw_colored_polygon(core, Color(1.0, 0.90, 0.36, 0.99))
		var rim := outer.duplicate()
		rim.append(outer[0])
		ctrl.draw_polyline(rim, Color(1.0, 0.88, 0.36, 0.98), maxf(1.1, 1.4 * scale_k))
		if font != null and not enemy_name.is_empty():
			draw_outlined_text(ctrl, font, pt + Vector2(-56.0, -11.0 * scale_k), "🏮 %s" % enemy_name, 112.0, 9, Color(1.0, 0.88, 0.46, 0.99), 2, Color(0.22, 0.05, 0.05, 0.96))

	static func _extract_world_pos3(entry: Variant) -> Dictionary:
		if entry is Vector3:
			return {"ok": true, "pos": entry as Vector3}
		if entry is Node3D and is_instance_valid(entry):
			return {"ok": true, "pos": (entry as Node3D).global_position}
		if entry is Dictionary:
			var d: Dictionary = entry as Dictionary
			var nd_v: Variant = d.get("node", null)
			if nd_v is Node3D and is_instance_valid(nd_v):
				return {"ok": true, "pos": (nd_v as Node3D).global_position}
			for pk in ["pos", "position", "world_pos"]:
				if d.has(pk) and d[pk] is Vector3:
					return {"ok": true, "pos": d[pk] as Vector3}
		return {"ok": false, "pos": Vector3.ZERO}

	static func gather_wishing_wells(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if not ("wishing_wells" in wb):
			return out
		var raw: Variant = wb.get("wishing_wells")
		if not (raw is Array):
			return out
		var cds_dict: Dictionary = {}
		for cd_prop in ["_wishing_well_cds", "wishing_well_cds"]:
			if cd_prop in world_ref:
				var raw_cds: Variant = world_ref.get(cd_prop)
				if raw_cds is Dictionary:
					cds_dict = raw_cds as Dictionary
					break
		var idx: int = 0
		for entry_v in (raw as Array):
			idx += 1
			var pos_res: Dictionary = _extract_world_pos3(entry_v)
			if not bool(pos_res["ok"]):
				continue
			var d: Dictionary = entry_v as Dictionary if (entry_v is Dictionary) else {}
			var wid: String = String(d.get("id", "wishing_well_%d" % idx))
			var cd_left: float = float(d.get("cooldown_left", d.get("cd_left", -1.0)))
			if cd_left < 0.0 and not cds_dict.is_empty():
				if cds_dict.has(wid):
					cd_left = float(cds_dict.get(wid, 0.0))
				else:
					var lp_v: Variant = world_ref.get("local_player") if ("local_player" in world_ref) else null
					if lp_v is Combatant and is_instance_valid(lp_v):
						var ekey := "%d:%s" % [(lp_v as Combatant).entity_id, wid]
						if cds_dict.has(ekey):
							cd_left = float(cds_dict.get(ekey, 0.0))
			var is_ready: bool = bool(d.get("ready", d.get("is_ready", true))) if cd_left < 0.0 else (cd_left <= 0.1)
			out.append({
				"id": wid,
				"name": String(d.get("name", "บ่ออธิษฐานศักดิ์สิทธิ์ #%d" % idx)),
				"name_en": String(d.get("name_en", "Enchanted Wishing Well #%d" % idx)),
				"pos": pos_res["pos"] as Vector3,
				"cd_left": maxf(0.0, cd_left),
				"ready": is_ready
			})
		return out

	static func gather_sky_glider_rings(world_ref: Node) -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
			return out
		var wb: Object = world_ref.world_builder
		if not ("sky_glider_rings" in wb):
			return out
		var raw: Variant = wb.get("sky_glider_rings")
		if not (raw is Array) or (raw as Array).is_empty():
			return out
		var arr: Array = raw as Array
		var grouped: Dictionary = {}
		var group_order: Array[String] = []
		var c_idx: int = 0
		for entry_v in arr:
			if entry_v is Dictionary:
				var d: Dictionary = entry_v as Dictionary
				var sub_arr: Variant = null
				for rk in ["rings", "positions", "ring_positions", "nodes", "points"]:
					if d.has(rk) and d[rk] is Array:
						sub_arr = d[rk]
						break
				if sub_arr is Array:
					c_idx += 1
					var ring_pts: Array[Vector3] = []
					for sub_item in (sub_arr as Array):
						var pr: Dictionary = _extract_world_pos3(sub_item)
						if bool(pr["ok"]):
							ring_pts.append(pr["pos"] as Vector3)
					if not ring_pts.is_empty():
						out.append({
							"id": String(d.get("id", "sky_course_%d" % c_idx)),
							"name": String(d.get("name", "เส้นทางวงแหวนร่อน #%d" % c_idx)),
							"name_en": String(d.get("name_en", "Sky-Glider Course #%d" % c_idx)),
							"rings": ring_pts
						})
					continue
			var pr_flat: Dictionary = _extract_world_pos3(entry_v)
			if not bool(pr_flat["ok"]):
				continue
			var fd: Dictionary = entry_v as Dictionary if (entry_v is Dictionary) else {}
			var cid: String = ""
			if fd.has("course_id"):
				cid = String(fd.get("course_id"))
			elif fd.has("course"):
				cid = String(fd.get("course"))
			elif fd.has("course_idx"):
				cid = "sky_course_%d" % (int(fd.get("course_idx")) + 1)
			else:
				cid = "sky_course_%d" % (int(group_order.size()) + 1 if grouped.is_empty() else 1)
			if not grouped.has(cid):
				grouped[cid] = {
					"id": cid,
					"name": String(fd.get("course_name", fd.get("name", "เส้นทางวงแหวนร่อน #%d" % (group_order.size() + 1)))),
					"name_en": String(fd.get("course_name_en", "Sky-Glider Course #%d" % (group_order.size() + 1))),
					"items": []
				}
				group_order.append(cid)
			(grouped[cid]["items"] as Array).append({
				"order": int(fd.get("ring_idx", fd.get("index", fd.get("order", (grouped[cid]["items"] as Array).size())))),
				"pos": pr_flat["pos"] as Vector3
			})
		for cid_key in group_order:
			var grp: Dictionary = grouped[cid_key] as Dictionary
			var items: Array = grp["items"] as Array
			items.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["order"]) < int(b["order"]))
			var sorted_pts: Array[Vector3] = []
			for it in items:
				sorted_pts.append(it["pos"] as Vector3)
			if not sorted_pts.is_empty():
				out.append({
					"id": String(grp["id"]),
					"name": String(grp["name"]),
					"name_en": String(grp["name_en"]),
					"rings": sorted_pts
				})
		return out

	static func draw_wishing_well_badge(ctrl: CanvasItem, pt: Vector2, is_ready: bool, scale_k: float, font: Font, is_hovered: bool = false) -> void:
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0085 + 0.9)
		var r: float = 7.2 * scale_k
		if is_hovered:
			ctrl.draw_arc(pt, r + (4.8 + pulse * 2.4) * scale_k, 0.0, TAU, 24, Color(1.0, 0.94, 0.56, 0.98), 2.2)
		if is_ready:
			ctrl.draw_arc(pt, r + (2.3 + pulse * 2.6) * scale_k, 0.0, TAU, 20, Color(0.28, 0.96, 0.92, 0.90 - pulse * 0.28), 1.7 * scale_k)
		else:
			ctrl.draw_arc(pt, r + 1.8 * scale_k, 0.0, TAU, 18, Color(0.54, 0.64, 0.64, 0.54), 1.2 * scale_k)
		ctrl.draw_circle(pt, r + 1.2 * scale_k, Color(0.05, 0.11, 0.12, 0.96))
		var bg_c: Color = Color(0.08, 0.54, 0.58, 0.98) if is_ready else Color(0.28, 0.34, 0.35, 0.90)
		var rim_c: Color = Color(1.0, 0.88, 0.36, 0.99) if is_ready else Color(0.62, 0.68, 0.68, 0.82)
		ctrl.draw_circle(pt, r, bg_c)
		ctrl.draw_arc(pt, r, 0.0, TAU, 20, rim_c, 1.5 * scale_k)
		# Stylized crisp turquoise-gold wishing well basin + sparkling fountain jet
		var water_c: Color = Color(0.56, 0.99, 0.98, 0.99) if is_ready else Color(0.70, 0.78, 0.78, 0.84)
		var stone_c: Color = Color(1.0, 0.91, 0.52, 0.98) if is_ready else Color(0.76, 0.76, 0.74, 0.85)
		var basin_pts := PackedVector2Array([
			pt + Vector2(-r * 0.56, r * 0.08),
			pt + Vector2(r * 0.56, r * 0.08),
			pt + Vector2(r * 0.42, r * 0.50),
			pt + Vector2(-r * 0.42, r * 0.50)
		])
		ctrl.draw_colored_polygon(basin_pts, stone_c)
		ctrl.draw_line(pt + Vector2(-r * 0.58, r * 0.04), pt + Vector2(r * 0.58, r * 0.04), water_c, maxf(1.2, 1.5 * scale_k))
		ctrl.draw_line(pt + Vector2(0.0, r * 0.04), pt + Vector2(0.0, -r * 0.46), water_c, maxf(1.3, 1.6 * scale_k))
		ctrl.draw_arc(pt + Vector2(-r * 0.22, -r * 0.22), r * 0.22, PI, TAU * 0.85, 8, water_c, maxf(1.0, 1.2 * scale_k))
		ctrl.draw_arc(pt + Vector2(r * 0.22, -r * 0.22), r * 0.22, PI * 1.15, TAU, 8, water_c, maxf(1.0, 1.2 * scale_k))
		ctrl.draw_circle(pt + Vector2(0.0, -r * 0.54), maxf(1.1, r * 0.16), Color(1.0, 0.96, 0.68, 0.98))
		if font != null and scale_k >= 0.95:
			draw_outlined_text(ctrl, font, pt + Vector2(-46.0, 15.5 * scale_k), GameConfig.tr_keyed("⛲ Wishing Well", "⛲ บ่ออธิษฐาน"), 92.0, 9, Color(0.56, 0.98, 0.96, 0.99) if is_ready else Color(0.76, 0.82, 0.82, 0.86), 2, Color(0.04, 0.12, 0.13, 0.96))

	static func draw_sky_ring_course(ctrl: CanvasItem, ring_pts: Array[Vector2], scale_k: float, font: Font, is_hovered: bool = false, label_text: String = "") -> void:
		if ring_pts.is_empty():
			return
		var pulse: float = 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
		var dash_len: float = maxf(3.5, 5.8 * scale_k)
		var line_w: float = (2.4 if is_hovered else 1.7) * scale_k
		var line_col: Color = Color(0.56, 0.98, 1.0, 0.95) if is_hovered else Color(0.32, 0.90, 0.96, 0.68)
		for ri in range(ring_pts.size() - 1):
			var pa: Vector2 = ring_pts[ri]
			var pb: Vector2 = ring_pts[ri + 1]
			ctrl.draw_dashed_line(pa, pb, Color(0.05, 0.11, 0.13, 0.68), line_w + 1.4, dash_len)
			ctrl.draw_dashed_line(pa, pb, line_col, line_w, dash_len)
		var dot_r: float = (5.0 if is_hovered else 4.1) * scale_k
		for r_idx in range(ring_pts.size()):
			var rp: Vector2 = ring_pts[r_idx]
			if is_hovered:
				ctrl.draw_arc(rp, dot_r + (3.6 + pulse * 2.0) * scale_k, 0.0, TAU, 18, Color(1.0, 0.92, 0.44, 0.95), 1.8)
			ctrl.draw_circle(rp, dot_r + 1.1 * scale_k, Color(0.05, 0.11, 0.13, 0.92))
			ctrl.draw_circle(rp, dot_r * 0.62, Color(0.16, 0.74, 0.88, 0.86))
			ctrl.draw_arc(rp, dot_r, 0.0, TAU, 16, Color(0.46, 0.96, 1.0, 0.98), maxf(1.3, 1.7 * scale_k))
			ctrl.draw_circle(rp, maxf(1.2, dot_r * 0.34), Color(1.0, 0.92, 0.46, 0.98))
		if font != null and scale_k >= 0.95 and not label_text.is_empty():
			var mid_pt: Vector2 = ring_pts[int(ring_pts.size() / 2)]
			draw_outlined_text(ctrl, font, mid_pt + Vector2(-46.0, 13.5 * scale_k), label_text, 92.0, 9, Color(0.64, 0.98, 1.0, 0.98), 2, Color(0.04, 0.12, 0.14, 0.96))

	static func draw_airship_chevron(ctrl: CanvasItem, pt: Vector2, heading: float, scale_k: float, font: Font, draw_label: bool = true) -> void:
		var fwd := Vector2(sin(heading), cos(heading)).normalized()
		if fwd.length_squared() < 0.01:
			fwd = Vector2(0.0, -1.0)
		var right := Vector2(-fwd.y, fwd.x)
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0085)
		ctrl.draw_arc(pt, (8.5 + pulse * 3.8) * scale_k, 0.0, TAU, 22, Color(1.0, 0.84, 0.28, 0.86 - pulse * 0.28), 1.7)
		var outer := PackedVector2Array([
			pt + fwd * (10.5 * scale_k),
			pt - fwd * (4.5 * scale_k) + right * (6.8 * scale_k),
			pt - fwd * (8.5 * scale_k) + right * (3.0 * scale_k),
			pt - fwd * (6.0 * scale_k),
			pt - fwd * (8.5 * scale_k) - right * (3.0 * scale_k),
			pt - fwd * (4.5 * scale_k) - right * (6.8 * scale_k)
		])
		ctrl.draw_colored_polygon(outer, Color(0.10, 0.08, 0.08, 0.96))
		var inner := PackedVector2Array([
			pt + fwd * (9.0 * scale_k),
			pt - fwd * (3.8 * scale_k) + right * (5.4 * scale_k),
			pt - fwd * (7.0 * scale_k) + right * (2.2 * scale_k),
			pt - fwd * (4.6 * scale_k),
			pt - fwd * (7.0 * scale_k) - right * (2.2 * scale_k),
			pt - fwd * (3.8 * scale_k) - right * (5.4 * scale_k)
		])
		ctrl.draw_colored_polygon(inner, Color(0.88, 0.20, 0.20, 0.99))
		ctrl.draw_line(pt + fwd * (8.2 * scale_k), pt - fwd * (4.5 * scale_k), Color(1.0, 0.88, 0.34, 0.99), 2.1 * scale_k)
		ctrl.draw_circle(pt + fwd * (1.2 * scale_k), 2.0 * scale_k, Color(1.0, 0.94, 0.56, 0.99))
		if draw_label and font != null:
			draw_outlined_text(ctrl, font, pt + Vector2(-36.0, 14.0 * scale_k), "AIRSHIP", 72.0, 9 if scale_k < 1.0 else 10, Color(1.0, 0.90, 0.44, 0.99), 2)

	static func draw_parachute_crate_icon(ctrl: CanvasItem, pt: Vector2, landed: bool, scale_k: float, font: Font, draw_label: bool = false) -> void:
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
		var r := 4.8 * scale_k
		ctrl.draw_arc(pt, (6.2 + pulse * 3.8) * scale_k, 0.0, TAU, 18, Color(1.0, 0.86, 0.28, 0.92 - pulse * 0.32), 1.7)
		if not landed:
			var ch_c := pt + Vector2(0.0, -7.2 * scale_k)
			ctrl.draw_arc(ch_c, 5.2 * scale_k, PI, TAU, 12, Color(1.0, 0.96, 0.84, 0.96), 2.0)
			ctrl.draw_line(ch_c + Vector2(-4.4 * scale_k, 0.0), pt + Vector2(-r * 0.65, -r), Color(1.0, 0.90, 0.52, 0.85), 1.1)
			ctrl.draw_line(ch_c + Vector2(4.4 * scale_k, 0.0), pt + Vector2(r * 0.65, -r), Color(1.0, 0.90, 0.52, 0.85), 1.1)
		ctrl.draw_rect(Rect2(pt - Vector2(r + 1.0, r + 1.0), Vector2((r + 1.0) * 2.0, (r + 1.0) * 2.0)), Color(0.10, 0.08, 0.06, 0.96))
		ctrl.draw_rect(Rect2(pt - Vector2(r, r), Vector2(r * 2.0, r * 2.0)), Color(1.0, 0.84, 0.24, 0.99))
		ctrl.draw_line(pt + Vector2(-r, -r * 0.25), pt + Vector2(r, -r * 0.25), Color(0.84, 0.20, 0.16, 0.95), 1.8 * scale_k)
		ctrl.draw_line(pt + Vector2(-r, r * 0.35), pt + Vector2(r, r * 0.35), Color(0.84, 0.20, 0.16, 0.95), 1.8 * scale_k)
		ctrl.draw_rect(Rect2(pt - Vector2(r, r), Vector2(r * 2.0, r * 2.0)), Color(1.0, 0.96, 0.72, 0.92), false, 1.1)
		if draw_label and font != null:
			draw_outlined_text(ctrl, font, pt + Vector2(-38.0, 14.0 * scale_k), "PARACHUTE" if not landed else "CRATE", 76.0, 9, Color(1.0, 0.92, 0.46, 0.98), 2)

	static func draw_bounty_target_ring(ctrl: CanvasItem, pt: Vector2, scale_k: float, font: Font, target_name: String = "") -> void:
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
		var outer_r := (8.0 + pulse * 4.5) * scale_k
		var inner_r := 5.2 * scale_k
		ctrl.draw_arc(pt, outer_r, 0.0, TAU, 24, Color(1.0, 0.82, 0.26, 0.92 - pulse * 0.28), 2.1)
		ctrl.draw_arc(pt, inner_r, 0.0, TAU, 20, Color(0.98, 0.24, 0.20, 0.98), 2.2)
		ctrl.draw_circle(pt, 2.4 * scale_k, Color(1.0, 0.90, 0.34, 0.99))
		var tk := 9.0 * scale_k
		var tk_in := 3.8 * scale_k
		for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
			ctrl.draw_line(pt + dir * tk_in, pt + dir * tk, Color(0.98, 0.28, 0.22, 0.96), 1.8)
		if font != null and not target_name.is_empty():
			draw_outlined_text(ctrl, font, pt + Vector2(-68.0, -13.0 * scale_k), "🎯 %s" % target_name, 136.0, 10, Color(1.0, 0.84, 0.40, 0.99), 3)

	static func get_biome_label_thai(biome_id: String) -> String:
		if GameConfig.ui_language == "en":
			match biome_id:
				"alpine_snow": return "❄️ Frostpeak Alpine"
				"autumn_sunstone": return "🍂 Sunstone Valley"
				"desert_oasis": return "☀️ Oasis Dunes"
				"ancient_forest": return "🌲 Spirit Forest"
				"volcanic_caldera": return "🌋 Calcifer Caldera"
				"coastal_beach": return "🏖️ Coastal Breeze"
				_: return "🌿 Emerald Meadows"
		match biome_id:
			"alpine_snow": return "❄️ ยอดเขาหิมะอัลไพน์"
			"autumn_sunstone": return "🍂 หุบเขาใบไม้ร่วง"
			"desert_oasis": return "☀️ โอเอซิสทรายทอง"
			"ancient_forest": return "🌲 ป่าวิญญาณโบราณ"
			"volcanic_caldera": return "🌋 ปล่องภูเขาไฟคัลซิเฟอร์"
			"coastal_beach": return "🏖️ ชายหาดลมทะเล"
			_: return "🌿 ทุ่งหญ้ามรกต"


class MinimapView extends Control:
	var world_ref: Node = null
	var player_ref: PlayerController = null

	var _used_name_rects: Array[Rect2] = []

	func _init() -> void:
		clip_contents = true

	func _draw_place_name(font: Font, text: String, anchor: Vector2, fsz: int, col: Color, outline: int, outline_col: Color, must_draw: bool) -> void:
		MapNameLayout.draw_name(self, _used_name_rects, font, text, anchor, fsz, col, outline, outline_col, must_draw)

	func _draw() -> void:
		var sz := size
		var center_px := sz * 0.5
		var radar_rad := 180.0 if GameConfig.match_mode == "duel_1v1" else 260.0
		var scale_px := (minf(sz.x, sz.y) * 0.5) / radar_rad
		var focus_w := Vector2(player_ref.global_position.x, player_ref.global_position.z) if is_instance_valid(player_ref) else Vector2.ZERO
		var map_origin_px := center_px - focus_w * scale_px

		# Zoomed Local Radar around player using 1:1 Baked Top-Down Island Map + Range Rings
		MapCartography.draw_baked_island_layer(self, sz, map_origin_px, scale_px)
		draw_arc(center_px, 110.0 * scale_px, 0.0, TAU, 32, Color(0.98, 0.95, 0.86, 0.14), 1.0)
		draw_arc(center_px, 210.0 * scale_px, 0.0, TAU, 40, Color(0.98, 0.95, 0.86, 0.14), 1.0)

		var font := get_theme_default_font()
		var inner_rect := Rect2(Vector2(18.0, 18.0), sz - Vector2(36.0, 36.0))
		var hz_idx := MapCartography.get_hot_zone_poi_index(world_ref)
		# Keep names off the player arrow and off the RIVAL mark
		_used_name_rects.clear()
		_used_name_rects.append(Rect2(center_px - Vector2(9.0, 9.0), Vector2(18.0, 18.0)))
		MapNameLayout.reserve_rival(self, _used_name_rects, world_ref, font, map_origin_px, scale_px)
		for poi_i in range(GameConfig.POI_LOCATIONS.size()):
			var poi: Dictionary = GameConfig.POI_LOCATIONS[poi_i]
			var p3: Vector3 = poi["pos"]
			var pp_poi := map_origin_px + Vector2(p3.x, p3.z) * scale_px
			var poi_r := float(poi["radius"]) * scale_px
			if poi_i == hz_idx:
				var hzp := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
				draw_circle(pp_poi, poi_r + 3.0, Color(1.0, 0.80, 0.18, 0.16))
				draw_arc(pp_poi, poi_r + 2.5 + hzp * 4.5, 0.0, TAU, 28, Color(1.0, 0.86, 0.24, 0.92 - hzp * 0.30), 2.2)
				draw_arc(pp_poi, poi_r, 0.0, TAU, 28, Color(1.0, 0.72, 0.18, 0.88), 1.8)
			else:
				draw_arc(pp_poi, poi_r, 0.0, TAU, 24, Color(0.98, 0.92, 0.72, 0.24), 1.1)
			var short_name := String(poi["name"]).replace(" Forge", "").to_upper()
			if font != null and inner_rect.has_point(pp_poi):
				_draw_place_name(font, short_name, pp_poi + Vector2(0, -12), 9, Color(1.0, 0.94, 0.52, 0.99) if poi_i == hz_idx else Color(0.99, 0.95, 0.86, 0.96), 3, Color(0.06, 0.07, 0.06, 0.95), true)
				if poi_i == hz_idx:
					_draw_place_name(font, "🔥 HOT ZONE", pp_poi + Vector2(0, 15), 8, Color(1.0, 0.88, 0.30, 0.99), 2, Color(0.06, 0.07, 0.06, 0.95), true)
		if font != null:
			for b_spec in MapCartography.BIOME_REGION_BANNERS:
				var bw: Vector2 = b_spec["pos"]
				if bw.distance_to(focus_w) > radar_rad + 60.0:
					continue
				var bpx := map_origin_px + bw * scale_px
				if not inner_rect.has_point(bpx):
					continue
				var bcol: Color = b_spec["col"]
				var bol: Color = b_spec["outline"]
				_draw_place_name(font, String(b_spec["en"]), bpx, 8, Color(bcol.r, bcol.g, bcol.b, 0.52), 2, Color(bol.r, bol.g, bol.b, 0.65), false)

		if world_ref != null and world_ref.world_builder != null:
			for f in world_ref.world_builder.forges:
				if is_instance_valid(f):
					var fp := map_origin_px + Vector2(f.global_position.x, f.global_position.z) * scale_px
					var fcol := Color(0.95, 0.45, 0.18) if f.is_forging else Color(0.95, 0.78, 0.34)
					var r := 5.2 if f.is_forging else 3.8
					draw_colored_polygon(PackedVector2Array([fp + Vector2(0, -r), fp + Vector2(r, 0), fp + Vector2(0, r), fp + Vector2(-r, 0)]), fcol)
					if f.is_forging:
						var pulse := 6.5 + 4.0 * (0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008))
						draw_arc(fp, pulse, 0.0, TAU, 20, Color(1.0, 0.68, 0.24, 0.88), 1.5)
			for rsh_mm in MapCartography.gather_regional_shrines(world_ref):
				var rsh_nd: Node3D = rsh_mm["node"]
				var rsh_w := Vector2(rsh_nd.global_position.x, rsh_nd.global_position.z)
				if rsh_w.distance_to(focus_w) > radar_rad + 22.0:
					continue
				var rsh_pt := map_origin_px + rsh_w * scale_px
				var rsh_c: Color = rsh_mm["col"]
				draw_arc(rsh_pt, 5.2, 0.0, TAU, 16, Color(rsh_c.r, rsh_c.g, rsh_c.b, 0.85), 1.4)
				draw_circle(rsh_pt, 3.0, rsh_c)
			for wt_nd in MapCartography.gather_watchtower_updrafts(world_ref):
				var wt_w := Vector2(wt_nd.global_position.x, wt_nd.global_position.z)
				if wt_w.distance_to(focus_w) > radar_rad + 22.0:
					continue
				var wt_pt := map_origin_px + wt_w * scale_px
				draw_circle(wt_pt, 5.0, Color(0.06, 0.14, 0.18, 0.92))
				draw_arc(wt_pt, 5.2, 0.0, TAU, 16, Color(0.32, 0.92, 1.0, 0.94), 1.5)
				if font != null:
					MapCartography.draw_outlined_text(self, font, wt_pt + Vector2(-6.0, 3.5), "W", 12.0, 8, Color(0.74, 0.98, 1.0, 0.98), 2)
			for vg_nd in MapCartography.gather_volcanic_geysers(world_ref):
				var vg_w := Vector2(vg_nd.global_position.x, vg_nd.global_position.z)
				if vg_w.distance_to(focus_w) > radar_rad + 22.0:
					continue
				var vg_pt := map_origin_px + vg_w * scale_px
				draw_circle(vg_pt, 5.0, Color(0.18, 0.09, 0.05, 0.94))
				draw_arc(vg_pt, 5.3, 0.0, TAU, 16, Color(0.32, 0.94, 1.0, 0.94), 1.5)
				if font != null:
					MapCartography.draw_outlined_text(self, font, vg_pt + Vector2(-6.0, 3.5), "G", 12.0, 8, Color(1.0, 0.72, 0.34, 0.98), 2)
			for sl_nd in MapCartography.gather_sky_lifts(world_ref):
				var sl_w := Vector2(sl_nd.global_position.x, sl_nd.global_position.z)
				if sl_w.distance_to(focus_w) > radar_rad + 22.0:
					continue
				var sl_pt := map_origin_px + sl_w * scale_px
				draw_circle(sl_pt, 5.1, Color(0.14, 0.12, 0.05, 0.95))
				draw_arc(sl_pt, 5.4, 0.0, TAU, 16, Color(1.0, 0.88, 0.36, 0.96), 1.6)
				if font != null:
					MapCartography.draw_outlined_text(self, font, sl_pt + Vector2(-6.0, 3.5), "L", 12.0, 8, Color(1.0, 0.94, 0.56, 0.99), 2)
			for zr_mm in MapCartography.gather_zipline_routes(world_ref):
				var zta: Vector3 = zr_mm["tower_a_pos"] as Vector3
				var ztb: Vector3 = zr_mm["tower_b_pos"] as Vector3
				var za_w := Vector2(zta.x, zta.z)
				var zb_w := Vector2(ztb.x, ztb.z)
				var zmid_w := (za_w + zb_w) * 0.5
				if za_w.distance_to(focus_w) > radar_rad + 140.0 and zb_w.distance_to(focus_w) > radar_rad + 140.0 and zmid_w.distance_to(focus_w) > radar_rad + 140.0:
					continue
				MapCartography.draw_zipline_route(self, map_origin_px + za_w * scale_px, map_origin_px + zb_w * scale_px, 0.78, false)
			for sv_mm in MapCartography.gather_spirit_vaults(world_ref):
				var svp3: Vector3 = sv_mm["pos"] as Vector3
				var sv_w := Vector2(svp3.x, svp3.z)
				if sv_w.distance_to(focus_w) > radar_rad + 28.0:
					continue
				MapCartography.draw_spirit_vault_badge(self, map_origin_px + sv_w * scale_px, bool(sv_mm["is_unlocked"]), 0.78, font, false)
			var _cozy_map_mm: bool = (GameConfig.match_pace == "explore")
			if _cozy_map_mm:
				for fs_mm in MapCartography.gather_fishing_spots(world_ref):
					var fsp3: Vector3 = fs_mm["pos"] as Vector3
					var fs_w := Vector2(fsp3.x, fsp3.z)
					if fs_w.distance_to(focus_w) > radar_rad + 28.0:
						continue
					MapCartography.draw_fishing_pier_badge(self, map_origin_px + fs_w * scale_px, bool(fs_mm["ready"]), 0.78, font, false)
				for nm_mm in MapCartography.gather_night_market_stalls(world_ref):
					var nmp3: Vector3 = nm_mm["pos"] as Vector3
					var nm_w := Vector2(nmp3.x, nmp3.z)
					if nm_w.distance_to(focus_w) > radar_rad + 30.0:
						continue
					MapCartography.draw_night_market_stall_badge(self, map_origin_px + nm_w * scale_px, 0.80, font, false)
				for sl_a_mm in MapCartography.gather_sky_lantern_altars(world_ref):
					var slap3: Vector3 = sl_a_mm["pos"] as Vector3
					var sla_w := Vector2(slap3.x, slap3.z)
					if sla_w.distance_to(focus_w) > radar_rad + 30.0:
						continue
					MapCartography.draw_sky_lantern_altar_badge(self, map_origin_px + sla_w * scale_px, bool(sl_a_mm["ready"]), 0.80, font, false)
			for sr_mm in MapCartography.gather_sky_glider_rings(world_ref):
				var sr_pts_mm: Array[Vector2] = []
				var sr_near := false
				for r3 in (sr_mm["rings"] as Array):
					var rp3: Vector3 = r3 as Vector3
					var rw := Vector2(rp3.x, rp3.z)
					if rw.distance_to(focus_w) <= radar_rad + 140.0:
						sr_near = true
					sr_pts_mm.append(map_origin_px + rw * scale_px)
				if sr_near:
					MapCartography.draw_sky_ring_course(self, sr_pts_mm, 0.78, font, false, "")
			if _cozy_map_mm:
				for ww_mm in MapCartography.gather_wishing_wells(world_ref):
					var wwp3: Vector3 = ww_mm["pos"] as Vector3
					var ww_w := Vector2(wwp3.x, wwp3.z)
					if ww_w.distance_to(focus_w) > radar_rad + 30.0:
						continue
					MapCartography.draw_wishing_well_badge(self, map_origin_px + ww_w * scale_px, bool(ww_mm["ready"]), 0.80, font, false)
			var laputa_mm := MapCartography.get_laputa_citadel_node(world_ref)
			if laputa_mm != null:
				var lc_w := Vector2(laputa_mm.global_position.x, laputa_mm.global_position.z)
				if lc_w.distance_to(focus_w) <= radar_rad + 36.0:
					var lc_pt := map_origin_px + lc_w * scale_px
					var lcp := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
					draw_arc(lc_pt, 7.2 + lcp * 3.2, 0.0, TAU, 20, Color(0.48, 0.96, 1.0, 0.85 - lcp * 0.25), 1.6)
					draw_colored_polygon(PackedVector2Array([lc_pt + Vector2(0.0, -6.4), lc_pt + Vector2(6.0, 0.0), lc_pt + Vector2(0.0, 6.4), lc_pt + Vector2(-6.0, 0.0)]), Color(1.0, 0.88, 0.34, 0.98))
					draw_colored_polygon(PackedVector2Array([lc_pt + Vector2(0.0, -2.8), lc_pt + Vector2(2.6, 0.0), lc_pt + Vector2(0.0, 2.8), lc_pt + Vector2(-2.6, 0.0)]), Color(0.58, 0.98, 1.0, 0.98))
					if font != null:
						MapCartography.draw_outlined_text(self, font, lc_pt + Vector2(9.0, 10.0), "LAPUTA", 56.0, 8, Color(1.0, 0.95, 0.58, 0.98), 2, Color(0.055, 0.082, 0.075, 0.95), HORIZONTAL_ALIGNMENT_LEFT)
			var catbus_mm := MapCartography.get_visible_catbus_node(world_ref)
			if catbus_mm != null and catbus_mm.visible:
				var cb_w := Vector2(catbus_mm.global_position.x, catbus_mm.global_position.z)
				if cb_w.distance_to(focus_w) <= radar_rad + 28.0:
					var cb_pt := map_origin_px + cb_w * scale_px
					var cbp := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
					draw_arc(cb_pt, 5.0 + cbp * 3.0, 0.0, TAU, 16, Color(1.0, 0.82, 0.28, 0.92), 1.6)
					draw_circle(cb_pt, 3.6, Color(1.0, 0.72, 0.18, 0.98))
			for lm in MapCartography.gather_static_landmarks(world_ref):
				var lnd: Node3D = lm["node"]
				var lw := Vector2(lnd.global_position.x, lnd.global_position.z)
				if lw.distance_to(focus_w) > radar_rad + 22.0:
					continue
				var lpt := map_origin_px + lw * scale_px
				var lcol: Color = lm["col"]
				draw_circle(lpt, 3.4, Color(0.08, 0.11, 0.10, 0.92))
				draw_circle(lpt, 2.4, lcol)
			if "tidal_treasure_active" in world_ref.world_builder and world_ref.world_builder.tidal_treasure_active and is_instance_valid(world_ref.world_builder.tidal_treasure_node):
				var tt_nd: Node3D = world_ref.world_builder.tidal_treasure_node
				var ttpt := map_origin_px + Vector2(tt_nd.global_position.x, tt_nd.global_position.z) * scale_px
				var ttpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.013)
				draw_arc(ttpt, 4.8 + ttpulse * 4.0, 0.0, TAU, 18, Color(0.32, 0.98, 1.0, 0.95 - ttpulse * 0.35), 2.0)
				draw_colored_polygon(PackedVector2Array([ttpt + Vector2(0, -3.6), ttpt + Vector2(3.2, 0), ttpt + Vector2(0, 3.6), ttpt + Vector2(-3.2, 0)]), Color(0.42, 0.98, 1.0, 0.98))
			if "moon_parcel_node" in world_ref.world_builder and bool(world_ref.world_builder.moon_parcel_active) and is_instance_valid(world_ref.world_builder.moon_parcel_node):
				var mp_nd: Node3D = world_ref.world_builder.moon_parcel_node
				var mppt := map_origin_px + Vector2(mp_nd.global_position.x, mp_nd.global_position.z) * scale_px
				var p_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
				draw_arc(mppt, 4.8 + p_pulse * 3.0, 0.0, TAU, 18, Color(1.0, 0.94, 0.44, 0.92), 1.4)
				draw_circle(mppt, 3.2, Color(1.0, 0.86, 0.28, 0.98))
			if world_ref != null and "local_player" in world_ref and is_instance_valid(world_ref.local_player):
				var lp_sc: Combatant = world_ref.local_player
				var has_oasis_rad: bool = lp_sc.has_method("has_oasis_radar") and bool(lp_sc.call("has_oasis_radar"))
				var has_clock_rad: bool = ("clockwork_scout_timer" in lp_sc) and float(lp_sc.clockwork_scout_timer) > 0.0
				if has_oasis_rad or has_clock_rad:
					var rad_m := 110.0 if has_oasis_rad else 145.0
					var lp_p := map_origin_px + Vector2(lp_sc.global_position.x, lp_sc.global_position.z) * scale_px
					var sc_pulse := fmod(Time.get_ticks_msec() * 0.0012, 1.0)
					draw_arc(lp_p, (rad_m * scale_px) * sc_pulse, 0.0, TAU, 32, Color(1.0, 0.88, 0.36, 0.85 * (1.0 - sc_pulse)), 1.6)
					draw_arc(lp_p, rad_m * scale_px, 0.0, TAU, 32, Color(1.0, 0.88, 0.36, 0.34), 1.0)
			if "spirit_express_train_node" in world_ref.world_builder and is_instance_valid(world_ref.world_builder.spirit_express_train_node):
				var orad: float = float(world_ref.world_builder.spirit_express_orbit_radius)
				draw_arc(map_origin_px, orad * scale_px, 0.0, TAU, 48, Color(0.98, 0.84, 0.44, 0.22), 1.0)
				var tr_nd: Node3D = world_ref.world_builder.spirit_express_train_node
				var trpt := map_origin_px + Vector2(tr_nd.global_position.x, tr_nd.global_position.z) * scale_px
				var is_docked: bool = bool(world_ref.world_builder.spirit_express_docked)
				var tpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
				if is_docked:
					draw_arc(trpt, 5.2 + tpulse * 4.2, 0.0, TAU, 18, Color(1.0, 0.88, 0.34, 0.95 - tpulse * 0.35), 2.0)
				draw_rect(Rect2(trpt - Vector2(3.4, 2.6), Vector2(6.8, 5.2)), Color(0.94, 0.24, 0.22, 0.98))
				draw_rect(Rect2(trpt - Vector2(2.2, 1.4), Vector2(4.4, 2.8)), Color(1.0, 0.90, 0.46, 0.98))
		if world_ref != null and "active_campfires" in world_ref:
			var cfpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
			for cf in world_ref.active_campfires:
				if is_instance_valid(cf):
					var cfp := map_origin_px + Vector2(cf.global_position.x, cf.global_position.z) * scale_px
					draw_arc(cfp, 4.4 + cfpulse * 2.0, 0.0, TAU, 14, Color(1.0, 0.66, 0.22, 0.85), 1.5)
					draw_circle(cfp, 2.4, Color(1.0, 0.84, 0.36, 0.96))
		if world_ref != null and "active_field_anvils" in world_ref:
			for fa in world_ref.active_field_anvils:
				if is_instance_valid(fa):
					var fap := map_origin_px + Vector2(fa.global_position.x, fa.global_position.z) * scale_px
					draw_arc(fap, 5.2, 0.0, TAU, 14, Color(0.36, 0.96, 1.0, 0.92), 1.6)
					draw_colored_polygon(PackedVector2Array([fap + Vector2(0, -3.5), fap + Vector2(3.5, 0), fap + Vector2(0, 3.5), fap + Vector2(-3.5, 0)]), Color(1.0, 0.88, 0.36, 0.98))
		if world_ref != null and "_duel_crystal_active" in world_ref and world_ref._duel_crystal_active and is_instance_valid(world_ref.duel_crystal_node):
			var dcp := map_origin_px + Vector2(world_ref.duel_crystal_node.global_position.x, world_ref.duel_crystal_node.global_position.z) * scale_px
			var dcpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
			draw_arc(dcp, 5.2 + dcpulse * 3.8, 0.0, TAU, 16, Color(0.45, 0.96, 1.0, 0.95 - dcpulse * 0.35), 1.8)
			draw_colored_polygon(PackedVector2Array([dcp + Vector2(0, -4.6), dcp + Vector2(4.0, 0), dcp + Vector2(0, 4.6), dcp + Vector2(-4.0, 0)]), Color(1.0, 0.90, 0.38))
		if world_ref != null and "world_boss" in world_ref and is_instance_valid(world_ref.world_boss) and world_ref.world_boss.is_alive:
			var wb: Node3D = world_ref.world_boss
			var wbp := map_origin_px + Vector2(wb.global_position.x, wb.global_position.z) * scale_px
			var bpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009)
			draw_arc(wbp, 5.2 + bpulse * 3.5, 0.0, TAU, 16, Color(0.84, 0.45, 0.98, 0.92 - bpulse * 0.35), 1.8)
			draw_circle(wbp, 3.4, Color(0.88, 0.50, 1.0, 0.96))
		if world_ref != null and "world_boss_2" in world_ref and is_instance_valid(world_ref.world_boss_2) and world_ref.world_boss_2.is_alive:
			var wb2: Node3D = world_ref.world_boss_2
			var wb2p := map_origin_px + Vector2(wb2.global_position.x, wb2.global_position.z) * scale_px
			var bpulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009 + 1.2)
			draw_arc(wb2p, 5.2 + bpulse2 * 3.5, 0.0, TAU, 16, Color(0.36, 0.96, 0.78, 0.92 - bpulse2 * 0.35), 1.8)
			draw_circle(wb2p, 3.4, Color(0.42, 0.98, 0.80, 0.96))
		if world_ref != null and "world_boss_magma" in world_ref and is_instance_valid(world_ref.world_boss_magma) and world_ref.world_boss_magma.is_alive:
			var wb3: Node3D = world_ref.world_boss_magma
			var wb3p := map_origin_px + Vector2(wb3.global_position.x, wb3.global_position.z) * scale_px
			var bpulse3 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009 + 2.4)
			draw_arc(wb3p, 5.4 + bpulse3 * 3.8, 0.0, TAU, 16, Color(1.0, 0.56, 0.14, 0.94 - bpulse3 * 0.32), 2.0)
			draw_circle(wb3p, 3.6, Color(1.0, 0.72, 0.22, 0.98))
		if world_ref != null and "dynamic_phase3_boss" in world_ref and is_instance_valid(world_ref.dynamic_phase3_boss) and world_ref.dynamic_phase3_boss.is_alive:
			var wbd: Node3D = world_ref.dynamic_phase3_boss
			var wbdp := map_origin_px + Vector2(wbd.global_position.x, wbd.global_position.z) * scale_px
			var bpulsed := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
			draw_arc(wbdp, 6.2 + bpulsed * 4.2, 0.0, TAU, 18, Color(1.0, 0.88, 0.26, 0.98 - bpulsed * 0.28), 2.2)
			draw_circle(wbdp, 4.0, Color(1.0, 0.34, 0.32, 0.98))
		var fw_arena_mm: Variant = MapCartography.get_frost_wyrm_arena_xz(world_ref)
		if fw_arena_mm is Vector2:
			var fa_w: Vector2 = fw_arena_mm as Vector2
			if fa_w.distance_to(focus_w) <= radar_rad + 32.0:
				var fa_pt: Vector2 = map_origin_px + fa_w * scale_px
				draw_arc(fa_pt, 16.5 * scale_px, 0.0, TAU, 24, Color(0.42, 0.94, 1.0, 0.42), 1.3)
		var fw_mm: Dictionary = MapCartography.get_frost_wyrm_info(world_ref)
		if not fw_mm.is_empty():
			var wb4_pos: Vector3 = fw_mm["pos"] as Vector3
			var wb4_w := Vector2(wb4_pos.x, wb4_pos.z)
			if wb4_w.distance_to(focus_w) <= radar_rad + 32.0:
				MapCartography.draw_frost_wyrm_marker(self, map_origin_px + wb4_w * scale_px, 0.72, font, true, false)
		elif fw_arena_mm is Vector2 and font != null:
			var fa_w2: Vector2 = fw_arena_mm as Vector2
			if fa_w2.distance_to(focus_w) <= radar_rad + 24.0:
				_draw_place_name(font, GameConfig.tr_keyed("❄️ Frost Wyrm Arena", "❄️ ลานมังกรหิมะ"), map_origin_px + fa_w2 * scale_px + Vector2(0.0, 12.0), 8, Color(0.72, 0.95, 1.0, 0.86), 2, Color(0.04, 0.12, 0.20, 0.92), true)
		var sx_arena_mm: Variant = MapCartography.get_sun_sphinx_arena_xz(world_ref)
		if sx_arena_mm is Vector2:
			var sa_w: Vector2 = sx_arena_mm as Vector2
			if sa_w.distance_to(focus_w) <= radar_rad + 32.0:
				var sa_pt: Vector2 = map_origin_px + sa_w * scale_px
				draw_arc(sa_pt, 16.5 * scale_px, 0.0, TAU, 24, Color(1.0, 0.82, 0.28, 0.44), 1.3)
		var sx_mm: Dictionary = MapCartography.get_sun_sphinx_info(world_ref)
		if not sx_mm.is_empty():
			var wb5_pos: Vector3 = sx_mm["pos"] as Vector3
			var wb5_w := Vector2(wb5_pos.x, wb5_pos.z)
			if wb5_w.distance_to(focus_w) <= radar_rad + 32.0:
				MapCartography.draw_sun_sphinx_marker(self, map_origin_px + wb5_w * scale_px, 0.72, font, true, false)
		elif sx_arena_mm is Vector2 and font != null:
			var sa_w2: Vector2 = sx_arena_mm as Vector2
			if sa_w2.distance_to(focus_w) <= radar_rad + 24.0:
				_draw_place_name(font, GameConfig.tr_keyed("☀️ Sun Sphinx Arena", "☀️ ลานสฟิงซ์สุริยัน"), map_origin_px + sa_w2 * scale_px + Vector2(0.0, 12.0), 8, Color(1.0, 0.90, 0.48, 0.88), 2, Color(0.20, 0.12, 0.04, 0.92), true)
		for sf_mm in MapCartography.gather_starfall_crystals(world_ref):
			var sf_p3: Vector3 = sf_mm["pos"] as Vector3
			var sf_w := Vector2(sf_p3.x, sf_p3.z)
			if sf_w.distance_to(focus_w) <= radar_rad + 36.0:
				MapCartography.draw_starfall_crystal_marker(self, map_origin_px + sf_w * scale_px, bool(sf_mm["is_golden"]), 0.76, font, false, false)
		if world_ref != null and "realm_events" in world_ref:
			var epulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			for ev in world_ref.realm_events:
				if is_instance_valid(ev) and not ev.is_claimed:
					var evp := map_origin_px + Vector2(ev.global_position.x, ev.global_position.z) * scale_px
					var ecol := Color(1.0, 0.84, 0.32) if ev.event_type == "cursed_vault" else Color(0.45, 0.96, 1.0)
					draw_arc(evp, 4.6 + epulse * 3.8, 0.0, TAU, 16, Color(ecol.r, ecol.g, ecol.b, 0.95 - epulse * 0.35), 1.8)
					draw_circle(evp, 3.0, ecol)

		var safe_status := ""
		var safe_col := Color(0.64, 0.96, 0.72)
		if world_ref != null and world_ref.storm_zone != null and GameConfig.match_pace != "explore":
			var szone: StormZone = world_ref.storm_zone
			var sc := map_origin_px + szone.center * scale_px
			var cb_sd_m: Color = GameConfig.get_cb_color("storm_danger", Color(0.68, 0.40, 0.86))
			var cb_ss_m: Color = GameConfig.get_cb_color("storm_safe", Color(0.98, 0.96, 0.88))
			draw_arc(sc, szone.current_radius * scale_px, 0.0, TAU, 48, Color(cb_sd_m.r, cb_sd_m.g, cb_sd_m.b, 0.95), 2.4)
			var nc := map_origin_px + szone.next_center * scale_px
			draw_arc(nc, szone.next_radius * scale_px, 0.0, TAU, 48, Color(cb_ss_m.r, cb_ss_m.g, cb_ss_m.b, 0.88), 1.6)
			# Round 72: Golden Dashed Future Storm Forecast Ring (+2 Safe Zone Intel) on Minimap!
			if is_instance_valid(player_ref) and world_ref.has_method("get_team_storm_forecast"):
				var fc_m: Dictionary = world_ref.call("get_team_storm_forecast", player_ref.team_id)
				if bool(fc_m.get("valid", false)):
					var fc_c: Vector2 = map_origin_px + (fc_m.get("center", Vector2.ZERO) as Vector2) * scale_px
					var fc_r: float = maxf(2.5, float(fc_m.get("radius", 40.0)) * scale_px)
					var fc_pulse: float = 0.78 + 0.22 * sin(Time.get_ticks_msec() * 0.008)
					var fc_col := Color(1.0, 0.86, 0.28, 0.88 * fc_pulse)
					var dash_n: int = 24
					var step_a: float = TAU / float(dash_n)
					for di in range(dash_n):
						var a0: float = float(di) * step_a
						var a1: float = a0 + step_a * 0.56
						draw_arc(fc_c, fc_r, a0, a1, 3, Color(0.22, 0.13, 0.02, 0.76), 3.2)
						draw_arc(fc_c, fc_r, a0, a1, 3, fc_col, 1.8)
					draw_colored_polygon(PackedVector2Array([
						fc_c + Vector2(0.0, -3.2), fc_c + Vector2(3.2, 0.0),
						fc_c + Vector2(0.0, 3.2), fc_c + Vector2(-3.2, 0.0)
					]), Color(1.0, 0.92, 0.44, 0.92))
			if is_instance_valid(player_ref):
				var p2 := Vector2(player_ref.global_position.x, player_ref.global_position.z)
				var dist_to_edge := p2.distance_to(szone.next_center) - szone.next_radius
				if dist_to_edge > 1.0:
					draw_line(map_origin_px + p2 * scale_px, nc, Color(0.98, 0.95, 0.88, 0.55), 1.3)
					safe_status = "➜ %dm" % int(ceil(dist_to_edge))
					safe_col = Color(1.0, 0.84, 0.56)
				else:
					safe_status = GameConfig.tr_ui("hud_in_zone", "✓ ในวง")
		elif GameConfig.match_pace == "explore":
			safe_status = GameConfig.tr_ui("hud_free_roam", "🌿 อิสระ")

		if world_ref != null and "supply_drops" in world_ref:
			var spulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009)
			for ch in world_ref.supply_drops:
				if is_instance_valid(ch) and not ch.is_opened:
					var sp := map_origin_px + Vector2(ch.global_position.x, ch.global_position.z) * scale_px
					draw_arc(sp, 5.5 + spulse * 5.0, 0.0, TAU, 18, Color(1.0, 0.86, 0.30, 0.92 - spulse * 0.4), 1.8)
					var dpts := PackedVector2Array([
						sp + Vector2(0, -5.0), sp + Vector2(4.5, 0),
						sp + Vector2(0, 5.0), sp + Vector2(-4.5, 0)
					])
					draw_colored_polygon(dpts, Color(1.0, 0.88, 0.28))

		if world_ref != null and "active_pings" in world_ref:
			var pulse_t := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			for p_entry in world_ref.active_pings:
				var bp: Vector3 = p_entry["pos"]
				var ptype: String = String(p_entry.get("ping_type", "move"))
				var fallback_pcol := Color(0.98, 0.28, 0.24) if ptype == "danger" else (Color(1.0, 0.78, 0.24) if ptype == "forge" else (Color(0.32, 0.80, 1.0) if ptype == "loot" else Color(0.28, 0.90, 0.52)))
				var pcol: Color = p_entry.get("color", fallback_pcol)
				var mp_ping := map_origin_px + Vector2(bp.x, bp.z) * scale_px
				draw_arc(mp_ping, 5.2 + pulse_t * 6.5, 0.0, TAU, 20, Color(pcol.r, pcol.g, pcol.b, 0.95 - pulse_t * 0.45), 1.9)
				if ptype == "danger":
					draw_colored_polygon(PackedVector2Array([mp_ping + Vector2(0, -5.2), mp_ping + Vector2(4.8, 3.8), mp_ping + Vector2(-4.8, 3.8)]), pcol.lightened(0.18))
					if font != null:
						MapCartography.draw_outlined_text(self, font, mp_ping + Vector2(-12.0, -7.0), "!", 24.0, 10, Color(1.0, 0.96, 0.86), 2)
				elif ptype == "forge":
					draw_colored_polygon(PackedVector2Array([mp_ping + Vector2(0, -5.0), mp_ping + Vector2(4.5, 0), mp_ping + Vector2(0, 5.0), mp_ping + Vector2(-4.5, 0)]), pcol.lightened(0.2))
				elif ptype == "loot":
					draw_rect(Rect2(mp_ping - Vector2(3.6, 3.6), Vector2(7.2, 7.2)), pcol.lightened(0.2))
				else:
					draw_circle(mp_ping, 3.4, pcol.lightened(0.25))
					draw_arc(mp_ping, 3.4, 0.0, TAU, 14, Color(0.08, 0.12, 0.10, 0.9), 1.0)

		if world_ref != null and world_ref.has_method("get_final_showdown_info"):
			var fs_raw_mm: Variant = world_ref.call("get_final_showdown_info")
			if fs_raw_mm is Dictionary:
				var fs_mm: Dictionary = fs_raw_mm as Dictionary
				if bool(fs_mm.get("active", false)) and float(fs_mm.get("sonar_reveal_timer", 0.0)) > 0.0 and fs_mm.get("rival_pos") is Vector3:
					var rp3_mm: Vector3 = fs_mm["rival_pos"] as Vector3
					var rpt_mm := map_origin_px + Vector2(rp3_mm.x, rp3_mm.z) * scale_px
					var clamped_r_mm := Vector2(clampf(rpt_mm.x, 12.0, sz.x - 12.0), clampf(rpt_mm.y, 26.0, sz.y - 26.0))
					var fsp_mm := fmod(Time.get_ticks_msec() * 0.0016, 1.0)
					var cb_enemy_mm: Color = GameConfig.get_cb_color("enemy_icon", Color(1.0, 0.28, 0.22))
					draw_arc(clamped_r_mm, 5.8 + fsp_mm * 10.5, 0.0, TAU, 24, Color(cb_enemy_mm.r, cb_enemy_mm.g, cb_enemy_mm.b, 0.95 * (1.0 - fsp_mm)), 2.2)
					draw_arc(clamped_r_mm, 7.2, 0.0, TAU, 20, Color(1.0, 0.84, 0.26, 0.95), 1.8)
					draw_circle(clamped_r_mm, 3.5, Color(cb_enemy_mm.r, cb_enemy_mm.g, cb_enemy_mm.b, 0.98))
					if font != null:
						MapNameLayout.draw_rival(self, font, clamped_r_mm)

		if world_ref != null and world_ref.has_method("get_partner_combatant"):
			var partner: Combatant = world_ref.call("get_partner_combatant")
			if is_instance_valid(partner) and partner.life_state != Combatant.LifeState.ELIMINATED:
				var pp := map_origin_px + Vector2(partner.global_position.x, partner.global_position.z) * scale_px
				var cb_ally_mm: Color = GameConfig.get_cb_color("ally_icon", Color(0.42, 0.88, 1.0))
				var pcol := Color(0.95, 0.65, 0.22) if partner.life_state == Combatant.LifeState.CHICKEN else cb_ally_mm
				draw_circle(pp, 4.8, pcol)

		if world_ref != null and "kill_leader_id" in world_ref and int(world_ref.kill_leader_id) > 0:
			var king: Combatant = world_ref.combatants.get(int(world_ref.kill_leader_id)) as Combatant
			if is_instance_valid(king) and king.life_state != Combatant.LifeState.ELIMINATED:
				var kp := map_origin_px + Vector2(king.global_position.x, king.global_position.z) * scale_px
				var kpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
				draw_arc(kp, 6.0 + kpulse * 4.0, 0.0, TAU, 18, Color(1.0, 0.84, 0.24, 0.92 - kpulse * 0.35), 1.8)
				draw_colored_polygon(PackedVector2Array([kp + Vector2(-4.5, 3.0), kp + Vector2(-5.2, -3.2), kp + Vector2(-1.8, -0.5), kp + Vector2(0.0, -4.8), kp + Vector2(1.8, -0.5), kp + Vector2(5.2, -3.2), kp + Vector2(4.5, 3.0)]), Color(1.0, 0.86, 0.24))

		# Round 55: Patrolling Royal Sky Airship, Parachute Crates, Hunter [F] Scout Flare (55m) & Active Bounty Target
		var airship_mm := MapCartography.get_sky_airship_info(world_ref)
		if not airship_mm.is_empty():
			var as_nd: Node3D = airship_mm["node"]
			var as_w := Vector2(as_nd.global_position.x, as_nd.global_position.z)
			if as_w.distance_to(focus_w) <= radar_rad + 46.0:
				var as_pt := map_origin_px + as_w * scale_px
				MapCartography.draw_airship_chevron(self, as_pt, float(airship_mm["heading"]), 0.86, font, true)
		for ac_mm in MapCartography.gather_airship_crates(world_ref):
			var cp3: Vector3 = ac_mm["pos"]
			var cw := Vector2(cp3.x, cp3.z)
			if cw.distance_to(focus_w) <= radar_rad + 26.0:
				MapCartography.draw_parachute_crate_icon(self, map_origin_px + cw * scale_px, bool(ac_mm["landed"]), 0.85, font, false)
		if is_instance_valid(player_ref) and ("scout_flare_timer" in player_ref) and float(player_ref.scout_flare_timer) > 0.0:
			var fl_p := map_origin_px + Vector2(player_ref.global_position.x, player_ref.global_position.z) * scale_px
			var fl_r := 55.0 * scale_px
			var fl_sw := fmod(Time.get_ticks_msec() * 0.0014, 1.0)
			draw_arc(fl_p, fl_r * fl_sw, 0.0, TAU, 32, Color(1.0, 0.88, 0.30, 0.88 * (1.0 - fl_sw)), 1.8)
			draw_arc(fl_p, fl_r, 0.0, TAU, 32, Color(1.0, 0.88, 0.34, 0.45), 1.3)
			var ep_fl := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.014)
			for fo_c in MapCartography.gather_scout_flare_enemies(world_ref, player_ref, 55.0):
				var ep := map_origin_px + Vector2(fo_c.global_position.x, fo_c.global_position.z) * scale_px
				draw_arc(ep, 4.4 + ep_fl * 2.8, 0.0, TAU, 16, Color(1.0, 0.84, 0.28, 0.90 - ep_fl * 0.30), 1.5)
				draw_colored_polygon(PackedVector2Array([ep + Vector2(0, -4.2), ep + Vector2(4.0, 0), ep + Vector2(0, 4.2), ep + Vector2(-4.0, 0)]), Color(0.98, 0.26, 0.22, 0.98))
		for sl_fo in MapCartography.gather_sky_lantern_revealed_enemies(world_ref, player_ref):
			var sl_ep := map_origin_px + Vector2(sl_fo.global_position.x, sl_fo.global_position.z) * scale_px
			var clamped_sl := Vector2(clampf(sl_ep.x, 12.0, sz.x - 12.0), clampf(sl_ep.y, 26.0, sz.y - 26.0))
			MapCartography.draw_sky_lantern_revealed_enemy(self, clamped_sl, 0.90, font, "")
		var b_mm := MapCartography.get_active_bounty_info(world_ref, player_ref)
		if not b_mm.is_empty() and b_mm.has("target_pos") and b_mm["target_pos"] is Vector3:
			var bp3: Vector3 = b_mm["target_pos"]
			var bpt := map_origin_px + Vector2(bp3.x, bp3.z) * scale_px
			var clamped_b := Vector2(clampf(bpt.x, 12.0, sz.x - 12.0), clampf(bpt.y, 26.0, sz.y - 26.0))
			MapCartography.draw_bounty_target_ring(self, clamped_b, 0.88, font, "")
		var gob_mm: Dictionary = MapCartography.get_soot_goblin_info(world_ref)
		if not gob_mm.is_empty():
			var gp3_mm: Vector3 = gob_mm["pos"] as Vector3
			var g_w_mm := Vector2(gp3_mm.x, gp3_mm.z)
			if g_w_mm.distance_to(focus_w) <= 180.0:
				var g_pt_mm := map_origin_px + g_w_mm * scale_px
				var clamped_g := Vector2(clampf(g_pt_mm.x, 12.0, sz.x - 12.0), clampf(g_pt_mm.y, 26.0, sz.y - 26.0))
				MapCartography.draw_soot_goblin_badge(self, clamped_g, 0.88, font, false, false)

		if is_instance_valid(player_ref):
			var mp := map_origin_px + Vector2(player_ref.global_position.x, player_ref.global_position.z) * scale_px
			var yaw := player_ref.get_camera_yaw()
			var fwd := Vector2(-sin(yaw), -cos(yaw))
			var right := Vector2(cos(yaw), -sin(yaw))
			var pts := PackedVector2Array([
				mp + fwd * 8.0,
				mp - fwd * 4.5 + right * 5.0,
				mp - fwd * 2.5,
				mp - fwd * 4.5 - right * 5.0
			])
			draw_colored_polygon(pts, Color(0.165, 0.129, 0.106))
			var pts_in := PackedVector2Array([
				mp + fwd * 6.8,
				mp - fwd * 3.8 + right * 4.0,
				mp - fwd * 2.0,
				mp - fwd * 3.8 - right * 4.0
			])
			draw_colored_polygon(pts_in, Color(1.0, 0.92, 0.36))

		# Header biome micro-pill & footer micro-pills in Forest Slate
		if font != null:
			if is_instance_valid(player_ref):
				var cur_bid := TerrainMath.get_biome_id(player_ref.global_position.x, player_ref.global_position.z)
				var b_txt := MapCartography.get_biome_label_thai(cur_bid)
				var b_col: Color = Color(1.0, 0.62, 0.28) if cur_bid == "volcanic_caldera" else (Color(0.56, 0.98, 0.84) if cur_bid == "ancient_forest" else (Color(1.0, 0.88, 0.44) if cur_bid == "desert_oasis" else (Color(0.76, 0.94, 1.0) if cur_bid == "alpine_snow" else (Color(1.0, 0.84, 0.52) if cur_bid == "autumn_sunstone" else Color(0.74, 0.98, 0.78)))))
				draw_rect(Rect2(18.0, 5.0, sz.x - 36.0, 17.0), Color(0.110, 0.145, 0.129, 0.86))
				draw_string(font, Vector2(20.0, 17.5), b_txt, HORIZONTAL_ALIGNMENT_CENTER, sz.x - 40.0, 10, b_col)
			if not safe_status.is_empty():
				draw_rect(Rect2(5.0, sz.y - 22.0, 62.0, 17.0), Color(0.137, 0.180, 0.161, 0.88))
				draw_string(font, Vector2(7.0, sz.y - 9.0), safe_status, HORIZONTAL_ALIGNMENT_CENTER, 58.0, 11, safe_col)
			draw_rect(Rect2(sz.x - 68.0, sz.y - 22.0, 63.0, 17.0), Color(0.137, 0.180, 0.161, 0.88))
			var map_k_lbl: String = GameConfig.get_action_key_label("toggle_map")
			draw_string(font, Vector2(sz.x - 66.0, sz.y - 9.0), GameConfig.tr_ui("hud_map_hint_fmt", "[%s] แผนที่") % map_k_lbl, HORIZONTAL_ALIGNMENT_CENTER, 59.0, 11, Color(0.980, 0.953, 0.890))

		# Carved Wood + Aged Brass Map Frame
		draw_rect(Rect2(Vector2.ZERO, sz), Color(0.369, 0.259, 0.176, 0.96), false, 3.0)
		draw_rect(Rect2(1.5, 1.5, sz.x - 3.0, sz.y - 3.0), Color(0.788, 0.592, 0.275, 0.92), false, 1.6)
		var gold := Color(0.92, 0.78, 0.42, 0.98)
		var arm := 12.0
		draw_polyline(PackedVector2Array([Vector2(0, arm), Vector2(0, 0), Vector2(arm, 0)]), gold, 2.4)
		draw_polyline(PackedVector2Array([Vector2(sz.x - arm, 0), Vector2(sz.x, 0), Vector2(sz.x, arm)]), gold, 2.4)
		draw_polyline(PackedVector2Array([Vector2(0, sz.y - arm), Vector2(0, sz.y), Vector2(arm, sz.y)]), gold, 2.4)
		draw_polyline(PackedVector2Array([Vector2(sz.x - arm, sz.y), Vector2(sz.x, sz.y), Vector2(sz.x, sz.y - arm)]), gold, 2.4)


class FullMapView extends Control:
	const MAP_LAYER_PRESETS := ["combat_core", "bosses_shrines", "full_world"]
	var world_ref: Node = null
	var player_ref: PlayerController = null
	var map_layer_preset: String = "combat_core"
	var show_scenic_pois: bool = false
	var _map_hotspots: Array[Dictionary] = []
	var _hover_px: Vector2 = Vector2.ZERO
	var _has_hover: bool = false
	var _hovered_hotspot: Dictionary = {}
	var _island_map_tex: Texture2D = null
	var _last_eta_pill_rect: Rect2 = Rect2()

	func _init() -> void:
		clip_contents = true
		_island_map_tex = MapCartography.get_island_map_tex()

	func set_map_layer_preset(preset_id: String) -> void:
		var clean_p := preset_id.strip_edges().to_lower()
		if not (clean_p in MAP_LAYER_PRESETS):
			clean_p = "combat_core"
		map_layer_preset = clean_p
		show_scenic_pois = (map_layer_preset == "full_world")
		_rebuild_hotspots(size)
		_update_hover_target()
		queue_redraw()

	func get_map_layer_preset() -> String:
		return map_layer_preset

	func is_layer_enabled(layer_id: String) -> bool:
		if layer_id == "combat_core":
			return true
		if layer_id == "bosses_shrines":
			return map_layer_preset == "bosses_shrines" or map_layer_preset == "full_world"
		return map_layer_preset == "full_world" or show_scenic_pois

	func set_show_scenic_pois(enabled: bool) -> void:
		set_map_layer_preset("full_world" if enabled else "combat_core")

	func _notification(what: int) -> void:
		if what == NOTIFICATION_MOUSE_EXIT:
			_has_hover = false
			_hovered_hotspot = {}
			queue_redraw()

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventMouseButton:
			var mb := event as InputEventMouseButton
			if mb.button_index == MOUSE_BUTTON_LEFT and mb.pressed:
				_ping_at_pixel(mb.position)
				accept_event()
			elif mb.button_index == MOUSE_BUTTON_RIGHT and mb.pressed:
				clear_pings_via_map()
				accept_event()
		elif event is InputEventMouseMotion:
			var mm := event as InputEventMouseMotion
			_has_hover = true
			_hover_px = mm.position
			_rebuild_hotspots(size)
			_update_hover_target()
			queue_redraw()

	func _get_scale_px(sz: Vector2) -> float:
		return (minf(sz.x, sz.y) * 0.50) / GameConfig.MAP_RADIUS

	func ping_at_normalized_pos(norm_uv: Vector2) -> void:
		_ping_at_pixel(Vector2(size.x * norm_uv.x, size.y * norm_uv.y))

	func set_hover_world_pos(w_xz: Vector2) -> void:
		var sz := size if (size.x >= 40.0 and size.y >= 40.0) else custom_minimum_size
		var center_px := sz * 0.5
		var scale_px := _get_scale_px(sz)
		_has_hover = true
		_hover_px = center_px + w_xz * scale_px
		_rebuild_hotspots(sz)
		_update_hover_target()
		queue_redraw()

	func resolve_map_ping_type_at_world(w_xz: Vector2) -> String:
		var sz := size if (size.x >= 40.0 and size.y >= 40.0) else custom_minimum_size
		if sz.x < 40.0 or sz.y < 40.0:
			sz = Vector2(520.0, 520.0)
		var scale_px := _get_scale_px(sz)
		var best_type := "move"
		var best_px_dist := 26.001
		if world_ref != null:
			var wb_list: Array = world_ref.call("get_all_world_bosses") if world_ref.has_method("get_all_world_bosses") else []
			for wb_raw in wb_list:
				if wb_raw is Node3D and is_instance_valid(wb_raw as Node3D):
					var wb := wb_raw as Node3D
					var is_alive_b: bool = bool(wb.get("is_alive")) if ("is_alive" in wb) else true
					if not is_alive_b:
						continue
					var b_xz := Vector2(wb.global_position.x, wb.global_position.z)
					var b_px_d := w_xz.distance_to(b_xz) * scale_px
					if b_px_d <= 26.0 and b_px_d < best_px_dist:
						best_px_dist = b_px_d
						best_type = "danger"
		var checked_forges := false
		if world_ref != null and ("world_builder" in world_ref) and world_ref.world_builder != null and ("forges" in world_ref.world_builder):
			var f_arr: Variant = world_ref.world_builder.forges
			if f_arr is Array and not (f_arr as Array).is_empty():
				checked_forges = true
				for f in (f_arr as Array):
					if f is Node3D and is_instance_valid(f as Node3D):
						var f_nd := f as Node3D
						var f_xz := Vector2(f_nd.global_position.x, f_nd.global_position.z)
						var f_px_d := w_xz.distance_to(f_xz) * scale_px
						if f_px_d <= 26.0 and f_px_d < best_px_dist:
							best_px_dist = f_px_d
							best_type = "forge"
		if not checked_forges:
			for poi in GameConfig.POI_LOCATIONS:
				var p3: Vector3 = poi["pos"]
				var f_xz := Vector2(p3.x, p3.z)
				var f_px_d := w_xz.distance_to(f_xz) * scale_px
				if f_px_d <= 26.0 and f_px_d < best_px_dist:
					best_px_dist = f_px_d
					best_type = "forge"
		return best_type

	func clear_pings_via_map() -> int:
		if world_ref == null or not is_instance_valid(player_ref):
			return 0
		var cleared := 0
		if world_ref.has_method("clear_team_pings"):
			var res: Variant = world_ref.call("clear_team_pings", player_ref.team_id)
			if res is int:
				cleared = int(res)
		elif "active_pings" in world_ref:
			var keep: Array[Dictionary] = []
			for p_entry in world_ref.active_pings:
				if int(p_entry.get("team_id", -1)) == player_ref.team_id:
					if is_instance_valid(p_entry.get("node")):
						(p_entry["node"] as Node).queue_free()
					cleared += 1
				else:
					keep.append(p_entry)
			world_ref.active_pings = keep
			if cleared > 0 and AudioManager.get_stream("map_ping_clear") != null:
				AudioManager.play_sfx("map_ping_clear", -4.0)
		queue_redraw()
		return cleared

	func get_travel_route_info() -> Dictionary:
		if not is_instance_valid(player_ref) or player_ref.life_state == Combatant.LifeState.ELIMINATED:
			return {"active": false}
		var p_xz := Vector2(player_ref.global_position.x, player_ref.global_position.z)
		var has_target := false
		var target_xz := Vector2.ZERO
		var route_source := ""
		if world_ref != null and ("active_pings" in world_ref):
			var pings: Array = world_ref.active_pings
			for pi in range(pings.size() - 1, -1, -1):
				var p_entry: Variant = pings[pi]
				if p_entry is Dictionary and int((p_entry as Dictionary).get("team_id", -1)) == player_ref.team_id:
					var ppos: Variant = (p_entry as Dictionary).get("pos", null)
					if ppos is Vector3:
						var v3 := ppos as Vector3
						target_xz = Vector2(v3.x, v3.z)
						has_target = true
						route_source = "ping"
						break
		if not has_target and world_ref != null and ("storm_zone" in world_ref) and world_ref.storm_zone != null and GameConfig.match_pace != "explore":
			var szone: StormZone = world_ref.storm_zone
			var to_player := p_xz - szone.next_center
			var dist_from_center := to_player.length()
			if dist_from_center > szone.next_radius:
				if dist_from_center > 0.001:
					target_xz = szone.next_center + (to_player / dist_from_center) * szone.next_radius
				else:
					target_xz = szone.next_center
				has_target = true
				route_source = "safe_zone"
		if not has_target:
			return {"active": false}
		var dist_m: float = p_xz.distance_to(target_xz)
		var dist_int: int = int(round(dist_m))
		var walk_sec: int = maxi(1, int(round(dist_m / 7.2))) if dist_m >= 1.0 else 0
		var mount_sec: int = maxi(1, int(round(dist_m / 12.6))) if dist_m >= 1.0 else 0
		var eta_text := "📏 %d ม. • 🚶 %d วิ • 🐴 %d วิ" % [dist_int, walk_sec, mount_sec]
		return {
			"active": true,
			"source": route_source,
			"player_xz": p_xz,
			"target_xz": target_xz,
			"distance_m": dist_m,
			"distance_disp_m": dist_int,
			"walk_sec": walk_sec,
			"mount_sec": mount_sec,
			"eta_text": eta_text
		}

	func _draw_travel_route_and_eta(sz: Vector2, center_px: Vector2, scale_px: float, font: Font) -> void:
		_last_eta_pill_rect = Rect2()
		var info := get_travel_route_info()
		if not bool(info.get("active", false)):
			return
		var p_xz: Vector2 = info["player_xz"]
		var t_xz: Vector2 = info["target_xz"]
		var p_px := center_px + p_xz * scale_px
		var t_px := center_px + t_xz * scale_px
		if p_px.distance_to(t_px) > 2.0:
			draw_dashed_line(p_px, t_px, Color(0.06, 0.08, 0.07, 0.72), 4.2, 8.0)
			draw_dashed_line(p_px, t_px, Color(1.0, 0.86, 0.28, 0.96), 2.4, 8.0)
		if String(info.get("source", "")) == "safe_zone":
			draw_circle(t_px, 4.4, Color(0.08, 0.11, 0.10, 0.92))
			draw_arc(t_px, 4.4, 0.0, TAU, 16, Color(1.0, 0.88, 0.34, 0.96), 1.8)
		var eta_txt := String(info.get("eta_text", ""))
		var mid_px := (p_px + t_px) * 0.5
		var text_w := 156.0
		if font != null:
			text_w = font.get_string_size(eta_txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
		var pill_sz := Vector2(maxf(168.0, text_w + 24.0), 25.0)
		var pill_pos := mid_px + Vector2(-pill_sz.x * 0.5, -pill_sz.y - 6.0)
		pill_pos.x = clampf(pill_pos.x, 8.0, maxf(8.0, sz.x - pill_sz.x - 8.0))
		pill_pos.y = clampf(pill_pos.y, 8.0, maxf(8.0, sz.y - pill_sz.y - 8.0))
		var pill_rect := Rect2(pill_pos, pill_sz)
		_last_eta_pill_rect = pill_rect
		draw_rect(Rect2(pill_pos + Vector2(1.5, 2.0), pill_sz), Color(0.02, 0.03, 0.03, 0.65))
		draw_rect(pill_rect, Color(0.082, 0.118, 0.108, 0.94))
		draw_rect(pill_rect, Color(1.0, 0.86, 0.28, 0.95), false, 1.5)
		if font != null:
			MapCartography.draw_outlined_text(self, font, pill_pos + Vector2(6.0, 17.0), eta_txt, pill_sz.x - 12.0, 12, Color(1.0, 0.94, 0.66, 0.99), 2, Color(0.05, 0.08, 0.07, 0.98), HORIZONTAL_ALIGNMENT_CENTER)

	func _ping_at_pixel(px: Vector2) -> void:
		if world_ref == null or not is_instance_valid(player_ref) or not world_ref.has_method("request_ping"):
			return
		var sz := size
		if sz.x < 40.0 or sz.y < 40.0:
			return
		var center_px := sz * 0.5
		var scale_px := _get_scale_px(sz)
		var w_xz := (px - center_px) / maxf(0.001, scale_px)
		if w_xz.length() > GameConfig.MAP_RADIUS - 4.0:
			w_xz = w_xz.normalized() * (GameConfig.MAP_RADIUS - 4.0)
		var wy := TerrainMath.get_height(w_xz.x, w_xz.y)
		var ping_type := resolve_map_ping_type_at_world(w_xz)
		world_ref.call("request_ping", player_ref.entity_id, player_ref.team_id, Vector3(w_xz.x, wy, w_xz.y), player_ref.display_name, ping_type)
		queue_redraw()

	func _rebuild_hotspots(sz: Vector2) -> void:
		_map_hotspots.clear()
		if sz.x < 40.0 or sz.y < 40.0:
			return
		var center_px := sz * 0.5
		var scale_px := _get_scale_px(sz)
		# 1. All Forge Stations dynamically from GameConfig.POI_LOCATIONS (including #5 Oasis Bazaar Forge & Hot-Zone!)
		var hz_hs_idx := MapCartography.get_hot_zone_poi_index(world_ref)
		var hz_poi_id := String(GameConfig.POI_LOCATIONS[hz_hs_idx]["id"]) if (hz_hs_idx >= 0 and hz_hs_idx < GameConfig.POI_LOCATIONS.size()) else ""
		var added_forge_ids: Array[String] = []
		if world_ref != null and world_ref.world_builder != null and "forges" in world_ref.world_builder:
			for f in world_ref.world_builder.forges:
				if is_instance_valid(f):
					var fp2 := Vector2(f.global_position.x, f.global_position.z)
					var f_id := String(f.forge_id)
					added_forge_ids.append(f_id)
					var is_hz := (not hz_poi_id.is_empty() and f_id == hz_poi_id)
					var thai_sub := ""
					for poi in GameConfig.POI_LOCATIONS:
						if String(poi["id"]) == f_id:
							thai_sub = String(poi.get("thai", ""))
							break
					var f_desc := "🔥 กำลังหลอมไอเทมอยู่ — รีบไปแย่งชิงหรือคุ้มกัน!" if f.is_forging else ("%s — กด [E] หลอมอาวุธตำนาน/ยา/คัมภีร์/ชุบคู่หู" % (thai_sub if not thai_sub.is_empty() else "เตาหลอมอาณาจักร"))
					if is_hz:
						f_desc = "🔥 HOT ZONE (+35% ลูททอง & Shards!) • " + f_desc
					_map_hotspots.append({
						"px": center_px + fp2 * scale_px,
						"world": fp2,
						"title": String(f.forge_name).to_upper(),
						"cat": "🔥 HOT ZONE (+35%) • เตาหลอมทองคำ" if is_hz else "เตาหลอมหลัก • Forge Station",
						"desc": f_desc,
						"col": Color(1.0, 0.84, 0.22) if is_hz else (Color(0.98, 0.52, 0.18) if f.is_forging else Color(0.96, 0.78, 0.32)),
						"radius": 22.0 if is_hz else 20.0
					})
		for poi in GameConfig.POI_LOCATIONS:
			if String(poi["id"]) in added_forge_ids:
				continue
			var p3: Vector3 = poi["pos"]
			var wp := Vector2(p3.x, p3.z)
			_map_hotspots.append({
				"px": center_px + wp * scale_px,
				"world": wp,
				"title": String(poi["name"]).to_upper(),
				"cat": "ภูมิภาคหลัก • Forge Zone",
				"desc": "%s — เตาหลอมอาวุธหลักและหีบเสบียงจำนวนมาก" % String(poi.get("thai", "")),
				"col": Color(0.96, 0.78, 0.32),
				"radius": 18.0
			})
		# 2. All 4 Regional Elemental Shrines (always shown on Tactical Map!)
		var shrine_nodes: Array[Node3D] = []
		for sh_info in MapCartography.gather_regional_shrines(world_ref):
			var sh_nd: Node3D = sh_info["node"]
			shrine_nodes.append(sh_nd)
			var swp := Vector2(sh_nd.global_position.x, sh_nd.global_position.z)
			var cd_l: float = float(sh_info.get("cooldown_left", 0.0))
			var desc_txt := String(sh_info["desc"])
			if cd_l > 0.5:
				desc_txt = GameConfig.tr_keyed("⏳ Recharging (%ds) • %s", "⏳ กำลังฟื้นพลัง (%ds) • %s") % [int(ceil(cd_l)), desc_txt]
			_map_hotspots.append({
				"px": center_px + swp * scale_px,
				"world": swp,
				"title": String(sh_info["title"]),
				"cat": String(sh_info["cat"]),
				"desc": desc_txt,
				"col": sh_info["col"],
				"radius": 20.0
			})
		# 2b. Wave 3 Watchtower Updraft Ruins (always shown on Tactical Map!) & Visible Catbus Shuttle
		var wt_list := MapCartography.gather_watchtower_updrafts(world_ref)
		for wi in range(wt_list.size()):
			var wt_nd: Node3D = wt_list[wi]
			var wtwp := Vector2(wt_nd.global_position.x, wt_nd.global_position.z)
			_map_hotspots.append({
				"px": center_px + wtwp * scale_px,
				"world": wtwp,
				"title": "หอคอยสายลม #%d (Watchtower Updraft)" % (wi + 1),
				"cat": "หอคอยสายลม • กระโดดกางเครื่องร่อน",
				"desc": "หอคอยสายลม • กระโดดกางเครื่องร่อน — เข้าคริสตัลสายลมเพื่อพุ่งขึ้นฟ้าและร่อนข้ามเกาะ!",
				"col": Color(0.32, 0.92, 1.0),
				"radius": 18.0
			})
		# 2c. Round 53 Volcanic Thermal Geysers (always shown on Tactical Map!)
		var vg_list := MapCartography.gather_volcanic_geysers(world_ref)
		for gi in range(vg_list.size()):
			var vg_nd: Node3D = vg_list[gi]
			var vgwp := Vector2(vg_nd.global_position.x, vg_nd.global_position.z)
			_map_hotspots.append({
				"px": center_px + vgwp * scale_px,
				"world": vgwp,
				"title": "น้ำพุร้อนภูเขาไฟ #%d (Thermal Geyser)" % (gi + 1),
				"cat": "น้ำพุร้อนภูเขาไฟ • พุ่งขึ้นกางเครื่องร่อน",
				"desc": "น้ำพุร้อนภูเขาไฟ • พุ่งขึ้นกางเครื่องร่อน — พุ่งขึ้นฟ้าด้วยแรงดันไอน้ำร้อนและกางปีกเครื่องร่อนทันที!",
				"col": Color(1.0, 0.56, 0.18),
				"radius": 18.0
			})
		# 2d. Round 54 Laputa Floating Sky Citadel & 3 Golden Sky-Lift Towers (always shown on Tactical Map!)
		var laputa_hs := MapCartography.get_laputa_citadel_node(world_ref)
		if laputa_hs != null:
			var lc_wp := Vector2(laputa_hs.global_position.x, laputa_hs.global_position.z)
			_map_hotspots.append({
				"px": center_px + lc_wp * scale_px,
				"world": lc_wp,
				"title": "LAPUTA SKY (+44m)",
				"cat": "ปราสาทลอยฟ้าลาพิวต้า • Sky Citadel",
				"desc": "ปราสาทลอยฟ้าลาพิวต้า (+44 ม.) • ขึ้นทางหอสายลม [L] หรือร่อนจากหอคอย",
				"col": Color(1.0, 0.88, 0.36),
				"radius": 24.0
			})
		var sl_list := MapCartography.gather_sky_lifts(world_ref)
		for sli in range(sl_list.size()):
			var sl_nd: Node3D = sl_list[sli]
			var sl_wp := Vector2(sl_nd.global_position.x, sl_nd.global_position.z)
			_map_hotspots.append({
				"px": center_px + sl_wp * scale_px,
				"world": sl_wp,
				"title": "หอสายลมขึ้นฟ้า #%d (Sky-Lift [L])" % (sli + 1),
				"cat": "หอสายลมขึ้นปราสาทลอยฟ้า • Sky-Lift Tower",
				"desc": "หอสายลมขึ้นปราสาทลอยฟ้า (+35 ม.)",
				"col": Color(1.0, 0.86, 0.34),
				"radius": 18.0
			})
		# 2e. Round 57 Sky-Cable Ziplines (4 routes) & Ancient Spirit Vaults (3 outer-town vaults [V])
		for zr_hs in MapCartography.gather_zipline_routes(world_ref):
			var zta_h: Vector3 = zr_hs["tower_a_pos"] as Vector3
			var ztb_h: Vector3 = zr_hs["tower_b_pos"] as Vector3
			var za_wp := Vector2(zta_h.x, zta_h.z)
			var zb_wp := Vector2(ztb_h.x, ztb_h.z)
			var zm_wp := (za_wp + zb_wp) * 0.5
			var z_title: String = "🚠 สายสลิง Zipline: %s" % String(zr_hs["name"])
			var z_desc: String = "กด [E] ที่เสาเพื่อโหนสายสลิงข้ามหุบเขา (%.0f ม.) • กด [SPACE] กลางทางดีดตัวกางเครื่องร่อน!" % float(zr_hs["length"])
			for z_pt_w: Vector2 in [za_wp, zb_wp, zm_wp]:
				_map_hotspots.append({
					"px": center_px + z_pt_w * scale_px,
					"world": z_pt_w,
					"title": z_title,
					"cat": "สายเคเบิลสายลม • Sky-Cable Zipline",
					"desc": z_desc,
					"col": Color(1.0, 0.88, 0.36),
					"radius": 18.0
				})
		for sv_hs in MapCartography.gather_spirit_vaults(world_ref):
			var svp_h: Vector3 = sv_hs["pos"] as Vector3
			var sv_wp := Vector2(svp_h.x, svp_h.z)
			var sv_un: bool = bool(sv_hs["is_unlocked"])
			var sv_nm: String = String(sv_hs["name"])
			_map_hotspots.append({
				"px": center_px + sv_wp * scale_px,
				"world": sv_wp,
				"title": "🔑 [V] %s" % sv_nm,
				"cat": "ห้องนิรภัยวิญญาณ • Ancient Spirit Vault",
				"desc": "✅ เปิดผนึกแล้ว — สมบัติภายในห้องนิรภัยถูกปลดล็อกเรียบร้อย" if sv_un else "🔒 ปิดผนึก — ใช้กุญแจนิรภัย 1 ดอก กด [E] เปิดรับอาวุธ Mythic + 180 Shards + ยา + 35% Overcharge!",
				"col": Color(0.32, 0.94, 0.58) if sv_un else Color(1.0, 0.82, 0.24),
				"radius": 20.0
			})
		# 2f. Round 59: 6 Scenic Ghibli Fishing Piers & Active Soot-Sprite Gold Carrier (Loot Goblin!)
		for fs_hs in MapCartography.gather_fishing_spots(world_ref):
			var fsp_h: Vector3 = fs_hs["pos"] as Vector3
			var fs_wp := Vector2(fsp_h.x, fsp_h.z)
			var fs_nm: String = String(fs_hs["name"])
			var fs_ch: int = int(fs_hs["charges"])
			var fs_mx: int = maxi(1, int(fs_hs["max_charges"]))
			var fs_rt: float = float(fs_hs["respawn_timer"])
			var fs_rdy: bool = bool(fs_hs["ready"])
			var fs_desc: String = ""
			if GameConfig.match_pace == "explore":
				fs_desc = "🐟 ตกปลาได้ไม่จำกัด (Cozy Tour) — กด [E] เหวี่ยงเบ็ดตกปลาวิญญาณริมท่าไม้!"
			elif fs_rdy:
				fs_desc = "🐟 พร้อมตกปลา (%d/%d ครั้ง) — กด [E] ตกปลาลุ้น HP/เกราะ, Shards, อาวุธตำนาน & กุญแจนิรภัย!" % [fs_ch, fs_mx]
			else:
				fs_desc = "⏳ ปลากำลังพักฟื้น (เหลือ %.0f วิ) — รอฝูงปลากลับมาที่ท่าไม้" % ceil(maxf(0.0, fs_rt))
			_map_hotspots.append({
				"px": center_px + fs_wp * scale_px,
				"world": fs_wp,
				"title": "🎣 %s" % fs_nm,
				"cat": "ท่าตกปลาวิญญาณ • Fishing Pier",
				"desc": fs_desc,
				"col": Color(0.28, 0.94, 0.98) if fs_rdy else Color(0.58, 0.64, 0.66),
				"radius": 18.0
			})
		var gob_hs: Dictionary = MapCartography.get_soot_goblin_info(world_ref)
		if not gob_hs.is_empty():
			var gp_h: Vector3 = gob_hs["pos"] as Vector3
			var g_wp := Vector2(gp_h.x, gp_h.z)
			var g_hp: int = int(ceil(maxf(0.0, float(gob_hs["hp"]))))
			var g_mhp: int = maxi(1, int(round(float(gob_hs["max_hp"]))))
			var g_tl: int = int(ceil(maxf(0.0, float(gob_hs["time_left"]))))
			_map_hotspots.append({
				"px": center_px + g_wp * scale_px,
				"world": g_wp,
				"title": "💰 ภูตถ่านหินหอบทอง (Soot Gold Carrier)",
				"cat": "ภูตสมบัติวิ่งหนี • Treasure Goblin",
				"desc": "ไล่ยิงหรือฟันให้ทัน! (HP %d/%d • เหลือ %d วิ) ดรอป +150 Shards, กุญแจนิรภัย & อาวุธตำนาน!" % [g_hp, g_mhp, g_tl],
				"col": Color(1.0, 0.42, 0.86),
				"radius": 24.0
			})
		var catbus_hs := MapCartography.get_visible_catbus_node(world_ref)
		if catbus_hs != null and catbus_hs.visible:
			var cb_wp := Vector2(catbus_hs.global_position.x, catbus_hs.global_position.z)
			_map_hotspots.append({
				"px": center_px + cb_wp * scale_px,
				"world": cb_wp,
				"title": "รถแมวด่วนพิเศษ (Catbus Express)",
				"cat": "พาหนะด่วนรอบเกาะ • Live Shuttle",
				"desc": "รถแมว Catbus วิ่งวนรับส่งผู้เล่นตามป้ายจอดรอบเกาะ — กด [E] ที่ป้ายเพื่อโดยสารทันที!",
				"col": Color(1.0, 0.78, 0.24),
				"radius": 20.0
			})
		# 3. Paired Teleporters, Active Supply Drops, Active Events & World Bosses
		if world_ref != null and world_ref.world_builder != null:
			var wb: Object = world_ref.world_builder
			if "teleporters" in wb:
				for ti in range(wb.teleporters.size()):
					var tp_nd = wb.teleporters[ti]
					if tp_nd is Node3D and is_instance_valid(tp_nd):
						var twp := Vector2(tp_nd.global_position.x, tp_nd.global_position.z)
						_map_hotspots.append({
							"px": center_px + twp * scale_px,
							"world": twp,
							"title": "ศิลาวาร์ปอาเคน #%d (Waystone)" % (ti + 1),
							"cat": "ประตูวาร์ปข้ามเกาะ",
							"desc": "เดินเข้าประตูเพื่อวาร์ปไปยังศิลาคู่อีกฝั่งทันที (CD 12s)",
							"col": Color(0.84, 0.58, 1.0),
							"radius": 18.0
						})
			if "tidal_treasure_active" in wb and wb.tidal_treasure_active and is_instance_valid(wb.tidal_treasure_node):
				var tnd: Node3D = wb.tidal_treasure_node
				var twp := Vector2(tnd.global_position.x, tnd.global_position.z)
				_map_hotspots.append({
					"px": center_px + twp * scale_px,
					"world": twp,
					"title": "หีบสมบัติลอยทะเล (Tidal Chest)",
					"cat": "อีเวนต์ชายฝั่ง",
					"desc": "หีบสมบัติหายาก + Shards พิเศษริมชายฝั่ง",
					"col": Color(0.38, 0.98, 1.0),
					"radius": 20.0
				})
			if "moon_parcel_node" in wb and bool(wb.moon_parcel_active) and is_instance_valid(wb.moon_parcel_node):
				var mnd: Node3D = wb.moon_parcel_node
				var mwp := Vector2(mnd.global_position.x, mnd.global_position.z)
				_map_hotspots.append({
					"px": center_px + mwp * scale_px,
					"world": mwp,
					"title": "พัสดุแสงจันทร์ (Moon Parcel)",
					"cat": "อีเวนต์ศาลเจ้าไผ่",
					"desc": "ของขวัญองค์หญิงคางุยะ มอบอุปกรณ์และเกราะหายาก",
					"col": Color(1.0, 0.90, 0.42),
					"radius": 20.0
				})
		if world_ref != null and "supply_drops" in world_ref:
			for sd in world_ref.supply_drops:
				if is_instance_valid(sd) and not sd.is_opened:
					var sdwp := Vector2(sd.global_position.x, sd.global_position.z)
					_map_hotspots.append({
						"px": center_px + sdwp * scale_px,
						"world": sdwp,
						"title": "⭐ SUPPLY DROP (หีบเสบียงตำนาน)",
						"cat": "เสบียงพิเศษจากฟ้า",
						"desc": "อาวุธระดับ Mythic + รูนสกิล + ยา + 60 Shards",
						"col": Color(1.0, 0.88, 0.28),
						"radius": 20.0
					})
		# 3b. Round 55: Patrolling Royal Sky Airship, Parachute Crates, Bounty Boards & Active Bounty Target
		var airship_hs := MapCartography.get_sky_airship_info(world_ref)
		if not airship_hs.is_empty():
			var as_nd_h: Node3D = airship_hs["node"]
			var as_wp := Vector2(as_nd_h.global_position.x, as_nd_h.global_position.z)
			_map_hotspots.append({
				"px": center_px + as_wp * scale_px,
				"world": as_wp,
				"title": "ROYAL SKY AIRSHIP",
				"cat": "เรือเหาะหลวงลาดตระเวน • Live Airship",
				"desc": "เรือเหาะหลวงบินวนทั่วเกาะและปล่อยหีบเสบียงร่มชูชีพ (Parachute Crate)",
				"col": Color(0.96, 0.34, 0.26),
				"radius": 22.0
			})
		for ac_hs in MapCartography.gather_airship_crates(world_ref):
			var acp3: Vector3 = ac_hs["pos"]
			var ac_wp := Vector2(acp3.x, acp3.z)
			var is_landed_h: bool = bool(ac_hs["landed"])
			_map_hotspots.append({
				"px": center_px + ac_wp * scale_px,
				"world": ac_wp,
				"title": "🪂 PARACHUTE CRATE" if not is_landed_h else "📦 AIRSHIP CRATE",
				"cat": "หีบเสบียงร่มชูชีพจากเรือเหาะหลวง",
				"desc": "กำลังร่อนลงพื้นด้วยร่มชูชีพ! รีบไปชิงไอเทมแรร์และ Shards" if not is_landed_h else "ลงจอดแล้ว! กด [E] เปิดรับอาวุธหายาก ยา และ Shards",
				"col": Color(1.0, 0.84, 0.24),
				"radius": 20.0
			})
		var b_boards_hs := MapCartography.gather_bounty_boards(world_ref)
		for bbi in range(b_boards_hs.size()):
			var bb_nd: Node3D = b_boards_hs[bbi]
			var bb_wp := Vector2(bb_nd.global_position.x, bb_nd.global_position.z)
			_map_hotspots.append({
				"px": center_px + bb_wp * scale_px,
				"world": bb_wp,
				"title": "📜 ป้ายล่าค่าหัว #%d (Bounty Board)" % (bbi + 1),
				"cat": "ภารกิจล่าค่าหัว • Bounty Contract",
				"desc": "กด [E] รับสัญญาล่าค่าหัวศัตรูใกล้เคียงเพื่อรับ Shards และรางวัลพิเศษ!",
				"col": Color(0.96, 0.34, 0.28),
				"radius": 18.0
			})
		var active_b_hs := MapCartography.get_active_bounty_info(world_ref, player_ref)
		if not active_b_hs.is_empty() and active_b_hs.has("target_pos") and active_b_hs["target_pos"] is Vector3:
			var btp3: Vector3 = active_b_hs["target_pos"]
			var bt_wp := Vector2(btp3.x, btp3.z)
			var bt_name := String(active_b_hs.get("target_name", "เป้าหมาย"))
			var bt_sec := int(ceil(maxf(0.0, float(active_b_hs.get("time_left", 0.0)))))
			_map_hotspots.append({
				"px": center_px + bt_wp * scale_px,
				"world": bt_wp,
				"title": "🎯 BOUNTY: %s" % bt_name,
				"cat": "เป้าหมายล่าค่าหัว • Active Bounty",
				"desc": "กำจัด %s ภายใน %d วิ เพื่อรับรางวัลล่าค่าหัว!" % [bt_name, bt_sec],
				"col": Color(0.98, 0.28, 0.24),
				"radius": 24.0
			})
		if world_ref != null and "realm_events" in world_ref:
			for ev in world_ref.realm_events:
				if is_instance_valid(ev) and not ev.is_claimed:
					var evwp := Vector2(ev.global_position.x, ev.global_position.z)
					var is_v: bool = (ev.event_type == "cursed_vault")
					_map_hotspots.append({
						"px": center_px + evwp * scale_px,
						"world": evwp,
						"title": "🗝️ ห้องนิรภัยต้องสาป (Cursed Vault)" if is_v else "🌠 ดาวตกสตาร์ฟอลล์ (Starfall)",
						"cat": "อีเวนต์พิเศษประจำเกาะ",
						"desc": "ปลดผนึกชิงอาวุธ Mythic และคริสตัลจำนวนมาก" if is_v else "เก็บดาวตกเพื่อรับอุปกรณ์หายากและ Shards",
						"col": Color(1.0, 0.84, 0.28) if is_v else Color(0.42, 0.96, 1.0),
						"radius": 20.0
					})
		if world_ref != null and "world_boss" in world_ref and is_instance_valid(world_ref.world_boss) and world_ref.world_boss.is_alive:
			var b1: Node3D = world_ref.world_boss
			var b1p := Vector2(b1.global_position.x, b1.global_position.z)
			_map_hotspots.append({
				"px": center_px + b1p * scale_px,
				"world": b1p,
				"title": "TITAN GUARDIAN BOSS",
				"cat": "บอสใหญ่ประจำเกาะ",
				"desc": "กำจัดเพื่อรับอาวุธ Mythic + Rune ระดับสูงสุด",
				"col": Color(0.86, 0.45, 1.0),
				"radius": 22.0
			})
		if world_ref != null and "world_boss_2" in world_ref and is_instance_valid(world_ref.world_boss_2) and world_ref.world_boss_2.is_alive:
			var b2: Node3D = world_ref.world_boss_2
			var b2p := Vector2(b2.global_position.x, b2.global_position.z)
			_map_hotspots.append({
				"px": center_px + b2p * scale_px,
				"world": b2p,
				"title": "FOREST SPIRIT STAG",
				"cat": "เทพกวางผู้พิทักษ์ป่า",
				"desc": "บอสเคลื่อนที่ ดรอปอาวุธ Mythic และคริสตัล Forge",
				"col": Color(0.40, 0.98, 0.80),
				"radius": 22.0
			})
		if world_ref != null and "world_boss_magma" in world_ref and is_instance_valid(world_ref.world_boss_magma) and world_ref.world_boss_magma.is_alive:
			var b3: Node3D = world_ref.world_boss_magma
			var b3p := Vector2(b3.global_position.x, b3.global_position.z)
			_map_hotspots.append({
				"px": center_px + b3p * scale_px,
				"world": b3p,
				"title": "CALCIFER MAGMA COLOSSUS",
				"cat": "บอสยักษ์ภูเขาไฟคัลซิเฟอร์ (#3)",
				"desc": "บอสปล่องภูเขาไฟฝั่งเหนือ — กำจัดเพื่อรับอาวุธ Mythic และคริสตัล Forge!",
				"col": Color(1.0, 0.58, 0.18),
				"radius": 22.0
			})
		var fw_hs: Dictionary = MapCartography.get_frost_wyrm_info(world_ref)
		if not fw_hs.is_empty():
			var b4p3: Vector3 = fw_hs["pos"] as Vector3
			var b4p := Vector2(b4p3.x, b4p3.z)
			_map_hotspots.append({
				"px": center_px + b4p * scale_px,
				"world": b4p,
				"title": "❄️ FROSTPEAK GLACIER WYRM",
				"cat": "บอสมังกรหิมะออโรร่า (#4) • ลานมังกรหิมะ",
				"desc": "บอสมังกรน้ำแข็งฟรอสต์พีค — กำจัดรับอาวุธ Mythic + 200 Shards + กุญแจนิรภัย + พรมังกรหิมะ (+250 เกราะ, +18/วิ)!",
				"col": Color(0.40, 0.94, 1.0),
				"radius": 24.0
			})
		else:
			var fw_ar_hs: Variant = MapCartography.get_frost_wyrm_arena_xz(world_ref)
			if fw_ar_hs is Vector2:
				var faw: Vector2 = fw_ar_hs as Vector2
				_map_hotspots.append({
					"px": center_px + faw * scale_px,
					"world": faw,
					"title": "❄️ ลานมังกรหิมะ (Frostpeak Glacier Arena)",
					"cat": "ลานประลองน้ำแข็ง • Glacier Arena",
					"desc": "ลานเสาคริสตัลออโรร่าแห่งยอดเขาหิมะอัลไพน์",
					"col": Color(0.56, 0.90, 1.0),
					"radius": 20.0
				})
		var sx_hs: Dictionary = MapCartography.get_sun_sphinx_info(world_ref)
		if not sx_hs.is_empty():
			var b5p3: Vector3 = sx_hs["pos"] as Vector3
			var b5p := Vector2(b5p3.x, b5p3.z)
			_map_hotspots.append({
				"px": center_px + b5p * scale_px,
				"world": b5p,
				"title": "☀️ DUNE SPHINX SUN-GUARDIAN",
				"cat": "บอสสฟิงซ์สุริยันโอเอซิส (#5) • ลานสฟิงซ์สุริยัน",
				"desc": "บอสสฟิงซ์ทะเลทรายโอเอซิส — กำจัดรับอาวุธ Mythic + 200 Shards + กุญแจนิรภัย + พรสฟิงซ์สุริยัน (+200 HP, -10% CD, +12% OC)!",
				"col": Color(1.0, 0.82, 0.28),
				"radius": 24.0
			})
		else:
			var sx_ar_hs: Variant = MapCartography.get_sun_sphinx_arena_xz(world_ref)
			if sx_ar_hs is Vector2:
				var saw: Vector2 = sx_ar_hs as Vector2
				_map_hotspots.append({
					"px": center_px + saw * scale_px,
					"world": saw,
					"title": "☀️ ลานสฟิงซ์สุริยัน (Sunstone Sphinx Arena)",
					"cat": "ลานประลองโอเอซิส • Sunstone Sphinx Arena",
					"desc": "ลานเสาศิลาทรายทองแห่งโอเอซิสทะเลทรายตะวันออกเฉียงใต้",
					"col": Color(1.0, 0.84, 0.34),
					"radius": 20.0
				})
		for sf_hs in MapCartography.gather_starfall_crystals(world_ref):
			var sfp3: Vector3 = sf_hs["pos"] as Vector3
			var sfwp := Vector2(sfp3.x, sfp3.z)
			var is_g_sf: bool = bool(sf_hs["is_golden"])
			_map_hotspots.append({
				"px": center_px + sfwp * scale_px,
				"world": sfwp,
				"title": "☄️ ผลึกดาวคอนเปโตะทองคำ (Golden Konpeito)" if is_g_sf else "☄️ ผลึกดาวคอนเปโตะ (Konpeito Meteor)",
				"cat": "ฝนดาวตกคอนเปโตะ • Konpeito Starfall",
				"desc": "กด [E] เก็บรับ +95 Shards +25% OC + ยา และอาวุธ Mythic + กุญแจนิรภัย!" if is_g_sf else "กด [E] เก็บรับ +95 Shards +25% Overcharge + ยา HP/เกราะ!",
				"col": Color(1.0, 0.88, 0.32) if is_g_sf else Color(1.0, 0.76, 0.92),
				"radius": 18.0
			})
		for pad_hs in MapCartography.gather_sun_sail_pads(world_ref):
			var padp3: Vector3 = pad_hs["pos"] as Vector3
			var padwp := Vector2(padp3.x, padp3.z)
			var pad_nm: String = String(pad_hs["name"])
			_map_hotspots.append({
				"px": center_px + padwp * scale_px,
				"world": padwp,
				"title": "⛵ %s" % pad_nm,
				"cat": "แท่นใบเรือลมโอเอซิส • Sun-Sail Launch Pad",
				"desc": "เดินขึ้นแท่นใบเรือลมเพื่อพุ่งขึ้นฟ้าตามกระแสลมทะเลทรายและกางปีกร่อนทันที!",
				"col": Color(0.24, 0.88, 0.88),
				"radius": 16.0
			})
		# Round 62: Enterable Buildings Phase 6 (#16 Sunstone Clocktower & #17 Koriko Seaside Inn)
		for p6_hs in MapCartography.gather_phase6_enterables(world_ref):
			var p6_wp: Vector2 = p6_hs["pos"] as Vector2
			_map_hotspots.append({
				"px": center_px + p6_wp * scale_px,
				"world": p6_wp,
				"title": String(p6_hs["title"]),
				"cat": String(p6_hs["cat"]),
				"desc": String(p6_hs["desc"]),
				"col": p6_hs["col"],
				"radius": 18.0
			})
		# Round 63: 3 Night-Market Ramen/Dango Stalls & 3 Sky Lantern Release Altars
		for nm_hs in MapCartography.gather_night_market_stalls(world_ref):
			var nmp3_h: Vector3 = nm_hs["pos"] as Vector3
			var nm_wp := Vector2(nmp3_h.x, nmp3_h.z)
			var nm_title := "🍜 %s" % String(nm_hs["name"])
			var nm_cost := "ฟรี! (Cozy Tour)" if GameConfig.match_pace == "explore" else "25 Shards"
			_map_hotspots.append({
				"px": center_px + nm_wp * scale_px,
				"world": nm_wp,
				"title": nm_title,
				"cat": "ตลาดค่ำราเมง & ดังโงะ • Night-Market Stall",
				"desc": "กด [E] ซื้อราเมง/ดังโงะ (%s) ฟื้น +350 HP/+250 เกราะ & บัฟพลังเทศกาล 30 วิ (+10%% ยิงไว • +8%% ไว • แชร์คู่หู 20m!)" % nm_cost,
				"col": Color(1.0, 0.56, 0.34),
				"radius": 18.0
			})
		for sla_hs in MapCartography.gather_sky_lantern_altars(world_ref):
			var slap3_h: Vector3 = sla_hs["pos"] as Vector3
			var sla_wp := Vector2(slap3_h.x, slap3_h.z)
			var sla_title := "🏮 %s" % String(sla_hs["name"])
			var sla_cd: float = float(sla_hs.get("cd_left", 0.0))
			var sla_desc := "กด [E] ปล่อยฝูงโคมลอย 7 ดวง สแกนศัตรู 85m นาน 8 วิ + รับ +30%% Overcharge & +55 Shards (รวมคู่หู)!" if sla_cd <= 0.1 else ("⏳ กำลังเตรียมโคมลอยรอบใหม่ (%ds) — รอปล่อยโคมสแกน 85m" % int(ceil(sla_cd)))
			_map_hotspots.append({
				"px": center_px + sla_wp * scale_px,
				"world": sla_wp,
				"title": sla_title,
				"cat": "แท่นปล่อยโคมลอยขอพร • Sky Lantern Altar",
				"desc": sla_desc,
				"col": Color(1.0, 0.80, 0.32) if sla_cd <= 0.1 else Color(0.68, 0.64, 0.60),
				"radius": 19.0
			})
		# Round 64: 3 Enchanted Wishing Wells & 3 Aerial Sky-Glider Ring Courses
		for ww_hs in MapCartography.gather_wishing_wells(world_ref):
			var wwp3_h: Vector3 = ww_hs["pos"] as Vector3
			var ww_wp := Vector2(wwp3_h.x, wwp3_h.z)
			var ww_title := "⛲ %s" % String(ww_hs["name"])
			var ww_cd: float = float(ww_hs.get("cd_left", 0.0))
			var ww_cost := "ฟรี! (Cozy Tour)" if GameConfig.match_pace == "explore" else "45 Shards"
			var ww_desc := "กด [E] โยนเหรียญขอพรโอมิคุจิ (%s) รับพรสุ่ม 4 ระดับ (ฟื้นพลัง + Overcharge + Shards/อาวุธแรร์!)" % ww_cost if bool(ww_hs["ready"]) else ("⏳ น้ำพุแห่งพรกำลังชาร์จพลัง (%ds) — รออธิษฐานรอบถัดไป" % int(ceil(ww_cd)))
			_map_hotspots.append({
				"px": center_px + ww_wp * scale_px,
				"world": ww_wp,
				"title": ww_title,
				"cat": "บ่ออธิษฐานศักดิ์สิทธิ์ • Enchanted Wishing Well",
				"desc": ww_desc,
				"col": Color(0.32, 0.96, 0.92) if bool(ww_hs["ready"]) else Color(0.56, 0.66, 0.66),
				"radius": 19.0
			})
		for sr_hs in MapCartography.gather_sky_glider_rings(world_ref):
			var sr_title := "🌬️ %s" % String(sr_hs["name"])
			for r3_h in (sr_hs["rings"] as Array):
				var rp3_h: Vector3 = r3_h as Vector3
				var r_wp := Vector2(rp3_h.x, rp3_h.z)
				_map_hotspots.append({
					"px": center_px + r_wp * scale_px,
					"world": r_wp,
					"title": sr_title,
					"cat": "เส้นทางวงแหวนร่อนเวหา • Sky-Glider Rings",
					"desc": "ร่อนเครื่องร่อนผ่านวงแหวนรับบูสต์ความเร็วเวหา + พิชิตครบ 3 ห่วงรับ +60 Shards!",
					"col": Color(0.42, 0.96, 1.0),
					"radius": 15.0
				})
		# 4. Optional Scenic Ghibli Landmarks Layer (revealed when [x] จุดชมวิว is enabled!)
		if show_scenic_pois:
			for lm in MapCartography.gather_static_landmarks(world_ref):
				var lnd: Node3D = lm["node"]
				if lnd in shrine_nodes:
					continue
				var wp := Vector2(lnd.global_position.x, lnd.global_position.z)
				_map_hotspots.append({
					"px": center_px + wp * scale_px,
					"world": wp,
					"title": GameConfig.tr_keyed(String(lm.get("title_en", lm["title"])), String(lm["title"])),
					"cat": GameConfig.tr_keyed(String(lm.get("cat_en", lm["cat"])), String(lm["cat"])),
					"desc": GameConfig.tr_keyed(String(lm.get("desc_en", lm["desc"])), String(lm["desc"])),
					"col": lm["col"],
					"radius": 18.0
				})

	func _classify_hotspot_layer(hs: Dictionary) -> String:
		var cat := String(hs.get("cat", "")).to_lower()
		var title := String(hs.get("title", "")).to_lower()
		if ("forge" in cat) or ("เตาหลอม" in cat) or ("supply" in cat) or ("เสบียง" in cat) or ("hot zone" in cat) or ("bounty" in cat) or ("ค่าหัว" in cat):
			return "combat_core"
		if ("boss" in cat) or ("บอส" in cat) or ("shrine" in cat) or ("ศาลเจ้า" in cat) or ("vault" in cat) or ("นิรภัย" in cat) or ("หอ" in title) or ("tower" in cat) or ("laputa" in cat):
			return "bosses_shrines"
		return "full_world"

	func get_visible_map_hotspots() -> Array[Dictionary]:
		var out: Array[Dictionary] = []
		for hs in _map_hotspots:
			if is_layer_enabled(_classify_hotspot_layer(hs)):
				out.append(hs)
		return out

	func _update_hover_target() -> void:
		_hovered_hotspot = {}
		if not _has_hover:
			return
		var best_dist := 18.0
		for hs in get_visible_map_hotspots():
			var hp: Vector2 = hs["px"]
			var d := _hover_px.distance_to(hp)
			var max_r: float = float(hs.get("radius", 18.0))
			if d <= max_r and d < best_dist:
				best_dist = d
				_hovered_hotspot = hs

	func _draw_cartography_pin(pt: Vector2, glyph: String, fill_col: Color, font: Font, is_hovered: bool, radius: float = 7.2) -> void:
		if is_hovered:
			var hpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			draw_arc(pt, radius + 4.0 + hpulse * 2.5, 0.0, TAU, 24, Color(1.0, 0.92, 0.42, 0.96), 2.2)
		draw_circle(pt + Vector2(0.8, 1.4), radius + 1.4, Color(0.03, 0.05, 0.05, 0.72))
		draw_circle(pt, radius + 1.1, Color(0.08, 0.11, 0.10, 0.98))
		draw_circle(pt, radius, fill_col.darkened(0.14))
		draw_arc(pt, radius, 0.0, TAU, 20, Color(0.98, 0.96, 0.90, 0.86), 1.3)
		if font != null and not glyph.is_empty():
			MapCartography.draw_outlined_text(self, font, pt + Vector2(-8.0, 4.0), glyph, 16.0, 10, Color(0.99, 0.98, 0.94, 0.98), 2, Color(0.06, 0.09, 0.08, 0.98))

	func _draw_compass_rose(sz: Vector2, font: Font) -> void:
		var rc := Vector2(sz.x - 28.0, 28.0)
		draw_circle(rc, 16.0, Color(0.08, 0.12, 0.14, 0.78))
		draw_arc(rc, 16.0, 0.0, TAU, 28, Color(0.82, 0.64, 0.30, 0.92), 1.6)
		draw_colored_polygon(PackedVector2Array([rc + Vector2(0.0, -13.0), rc + Vector2(3.6, -2.0), rc, rc + Vector2(-3.6, -2.0)]), Color(0.98, 0.38, 0.28, 0.98))
		draw_colored_polygon(PackedVector2Array([rc + Vector2(0.0, 12.0), rc + Vector2(3.0, 2.0), rc, rc + Vector2(-3.0, 2.0)]), Color(0.88, 0.86, 0.78, 0.72))
		draw_colored_polygon(PackedVector2Array([rc + Vector2(12.0, 0.0), rc + Vector2(2.0, 2.8), rc, rc + Vector2(2.0, -2.8)]), Color(0.88, 0.86, 0.78, 0.62))
		draw_colored_polygon(PackedVector2Array([rc + Vector2(-12.0, 0.0), rc + Vector2(-2.0, 2.8), rc, rc + Vector2(-2.0, -2.8)]), Color(0.88, 0.86, 0.78, 0.62))
		if font != null:
			MapCartography.draw_outlined_text(self, font, rc + Vector2(-8.0, -17.0), "N", 16.0, 10, Color(1.0, 0.92, 0.56, 0.98), 2)

	func _draw_hover_tooltip(sz: Vector2, font: Font) -> void:
		if not _has_hover or _hovered_hotspot.is_empty() or font == null:
			return
		var hcol: Color = _hovered_hotspot.get("col", Color(0.96, 0.82, 0.38))
		var hp: Vector2 = _hovered_hotspot["px"]
		var card_sz := Vector2(308.0, 88.0)
		var ox := 16.0 if hp.x < sz.x * 0.55 else -(card_sz.x + 16.0)
		var oy := -(card_sz.y + 16.0) if hp.y > sz.y * 0.58 else 16.0
		var pos := Vector2(clampf(hp.x + ox, 8.0, sz.x - card_sz.x - 8.0), clampf(hp.y + oy, 8.0, sz.y - card_sz.y - 8.0))
		var r := Rect2(pos, card_sz)
		draw_rect(Rect2(pos + Vector2(2.0, 3.0), card_sz), Color(0.02, 0.03, 0.03, 0.65))
		draw_rect(r, Color(0.085, 0.125, 0.115, 0.96))
		draw_rect(r, hcol.lightened(0.15), false, 1.8)
		draw_line(hp, Vector2(clampf(hp.x, pos.x + 4.0, pos.x + card_sz.x - 4.0), clampf(hp.y, pos.y + 4.0, pos.y + card_sz.y - 4.0)), hcol, 1.5)
		draw_string(font, pos + Vector2(10.0, 16.0), String(_hovered_hotspot.get("cat", "")).to_upper(), HORIZONTAL_ALIGNMENT_LEFT, card_sz.x - 20.0, 9, hcol.lightened(0.28))
		draw_string(font, pos + Vector2(10.0, 32.0), String(_hovered_hotspot.get("title", "")), HORIZONTAL_ALIGNMENT_LEFT, card_sz.x - 20.0, 13, Color(0.99, 0.97, 0.91))
		draw_multiline_string(font, pos + Vector2(10.0, 46.0), String(_hovered_hotspot.get("desc", "")), HORIZONTAL_ALIGNMENT_LEFT, card_sz.x - 20.0, 10, 2, Color(0.84, 0.89, 0.85))
		var footer_txt := "คลิกซ้ายปักหมุดตำแหน่งนี้"
		if is_instance_valid(player_ref):
			var p_xz := Vector2(player_ref.global_position.x, player_ref.global_position.z)
			var w_xz: Vector2 = _hovered_hotspot.get("world", p_xz)
			footer_txt = "ระยะ %.0f ม. • คลิกซ้ายปักหมุด" % p_xz.distance_to(w_xz)
		draw_string(font, pos + Vector2(10.0, 77.0), footer_txt, HORIZONTAL_ALIGNMENT_LEFT, card_sz.x - 20.0, 9, Color(1.0, 0.88, 0.48, 0.94))

	func _draw() -> void:
		var sz := size
		var center_px := sz * 0.5
		var scale_px := _get_scale_px(sz)
		_island_map_tex = MapCartography.get_island_map_tex()
		_rebuild_hotspots(sz)
		if _has_hover:
			_update_hover_target()

		# 1. AAA Baked 1:1 Top-Down Island Map + 6x6 Coordinate Grid (A-F / 1-6)
		MapCartography.draw_baked_island_layer(self, sz, center_px, scale_px)
		var font := get_theme_default_font()
		var grid_cols := ["A", "B", "C", "D", "E", "F"]
		for g in range(1, 6):
			var gx := sz.x * (float(g) / 6.0)
			var gy := sz.y * (float(g) / 6.0)
			draw_line(Vector2(gx, 0.0), Vector2(gx, sz.y), Color(0.98, 0.95, 0.86, 0.16), 1.0)
			draw_line(Vector2(0.0, gy), Vector2(sz.x, gy), Color(0.98, 0.95, 0.86, 0.16), 1.0)
		if font != null:
			for gi in range(6):
				var cell_cx := sz.x * ((float(gi) + 0.5) / 6.0)
				var cell_cy := sz.y * ((float(gi) + 0.5) / 6.0)
				MapCartography.draw_outlined_text(self, font, Vector2(cell_cx - 10.0, 16.0), grid_cols[gi], 20.0, 10, Color(0.96, 0.93, 0.82, 0.72), 2)
				MapCartography.draw_outlined_text(self, font, Vector2(6.0, cell_cy + 4.0), str(gi + 1), 16.0, 10, Color(0.96, 0.93, 0.82, 0.72), 2, Color(0.055, 0.082, 0.075, 0.95), HORIZONTAL_ALIGNMENT_LEFT)
		_draw_compass_rose(sz, font)

		# 2. Storm Zone Rings (hidden in Cozy Tour explore mode, matching Minimap + Colorblind Pipeline!)
		if world_ref != null and world_ref.storm_zone != null and GameConfig.match_pace != "explore":
			var szone: StormZone = world_ref.storm_zone
			var sc := center_px + szone.center * scale_px
			var cb_sd_f: Color = GameConfig.get_cb_color("storm_danger", Color(0.76, 0.44, 0.94))
			var cb_ss_f: Color = GameConfig.get_cb_color("storm_safe", Color(0.99, 0.97, 0.90))
			draw_arc(sc, szone.current_radius * scale_px, 0.0, TAU, 64, Color(cb_sd_f.r, cb_sd_f.g, cb_sd_f.b, 0.94), 3.0)
			var nc := center_px + szone.next_center * scale_px
			draw_arc(nc, szone.next_radius * scale_px, 0.0, TAU, 64, Color(cb_ss_f.r, cb_ss_f.g, cb_ss_f.b, 0.90), 2.0)
			# Round 72: Golden Dashed Future Storm Forecast Ring (+2 Safe Zone Intel) on Full Map [M]!
			if is_instance_valid(player_ref) and world_ref.has_method("get_team_storm_forecast"):
				var fc_f: Dictionary = world_ref.call("get_team_storm_forecast", player_ref.team_id)
				if bool(fc_f.get("valid", false)):
					var fc_c: Vector2 = center_px + (fc_f.get("center", Vector2.ZERO) as Vector2) * scale_px
					var fc_r: float = maxf(6.0, float(fc_f.get("radius", 40.0)) * scale_px)
					var fc_pulse: float = 0.80 + 0.20 * sin(Time.get_ticks_msec() * 0.008)
					draw_circle(fc_c, fc_r, Color(1.0, 0.86, 0.28, 0.08 * fc_pulse))
					var dash_n_f: int = 28
					var step_af: float = TAU / float(dash_n_f)
					for di in range(dash_n_f):
						var a0: float = float(di) * step_af
						var a1: float = a0 + step_af * 0.58
						draw_arc(fc_c, fc_r, a0, a1, 4, Color(0.24, 0.14, 0.02, 0.80), 4.6)
						draw_arc(fc_c, fc_r, a0, a1, 4, Color(1.0, 0.88, 0.30, 0.98 * fc_pulse), 2.8)
					draw_colored_polygon(PackedVector2Array([
						fc_c + Vector2(0.0, -5.0), fc_c + Vector2(5.0, 0.0),
						fc_c + Vector2(0.0, 5.0), fc_c + Vector2(-5.0, 0.0)
					]), Color(1.0, 0.94, 0.48, 0.96))
					if font != null:
						var fc_lbl_txt: String = "🔮 พยากรณ์วงเฟส %d" % int(fc_f.get("phase_number", 2))
						var lbl_y: float = clampf(fc_c.y - fc_r - 6.0, 26.0, sz.y - 18.0)
						MapCartography.draw_outlined_text(self, font, Vector2(fc_c.x - 76.0, lbl_y), fc_lbl_txt, 152.0, 11, Color(1.0, 0.94, 0.46, 0.99), 3, Color(0.18, 0.12, 0.02, 0.98))

		# 3. Tier 1: Major Forge Regions & ALL 6 Distinct World Biomes (Clean Outlined Cartography Typography)
		if font != null:
			for b_spec in MapCartography.BIOME_REGION_BANNERS:
				var b_pos := center_px + (b_spec["pos"] as Vector2) * scale_px
				var b_col: Color = b_spec["col"]
				var b_ol: Color = b_spec["outline"]
				var b_id := String(b_spec["id"])
				MapCartography.draw_outlined_text(self, font, b_pos + Vector2(-92.0, 0.0), String(b_spec["en"]), 184.0, 11, b_col, 3, b_ol)
				if b_id == "ancient_forest" or b_id == "volcanic_caldera":
					var sub_c := Color(1.0, 0.86, 0.62, 0.94) if b_id == "volcanic_caldera" else Color(0.82, 1.0, 0.92, 0.92)
					MapCartography.draw_outlined_text(self, font, b_pos + Vector2(-92.0, 12.0), String(b_spec["thai"]), 184.0, 9, sub_c, 2, b_ol)
		var hz_full_idx := MapCartography.get_hot_zone_poi_index(world_ref)
		for poi_i in range(GameConfig.POI_LOCATIONS.size()):
			var poi: Dictionary = GameConfig.POI_LOCATIONS[poi_i]
			var p3: Vector3 = poi["pos"]
			var pp := center_px + Vector2(p3.x, p3.z) * scale_px
			var poi_r_px := float(poi["radius"]) * scale_px
			if poi_i == hz_full_idx:
				var hzp_f := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
				draw_circle(pp, poi_r_px + 5.0, Color(1.0, 0.80, 0.18, 0.18))
				draw_arc(pp, poi_r_px + 4.0 + hzp_f * 7.5, 0.0, TAU, 36, Color(1.0, 0.88, 0.24, 0.94 - hzp_f * 0.32), 2.8)
				draw_arc(pp, poi_r_px + 1.5, 0.0, TAU, 36, Color(1.0, 0.72, 0.16, 0.92), 2.2)
			else:
				draw_arc(pp, poi_r_px, 0.0, TAU, 32, Color(0.99, 0.92, 0.70, 0.30), 1.3)
			if font != null:
				var title_en := String(poi["name"]).to_upper()
				var sub_th := String(poi.get("thai", ""))
				MapCartography.draw_outlined_text(self, font, pp + Vector2(-95.0, -34.0), title_en, 190.0, 12, Color(1.0, 0.94, 0.44, 0.99) if poi_i == hz_full_idx else Color(1.0, 0.96, 0.84, 0.99), 4)
				MapCartography.draw_outlined_text(self, font, pp + Vector2(-95.0, -21.0), sub_th, 190.0, 10, Color(0.86, 0.96, 0.86, 0.94), 3)
				if poi_i == hz_full_idx:
					MapCartography.draw_outlined_text(self, font, pp + Vector2(-84.0, 26.0), "🔥 HOT ZONE (+35%)", 168.0, 10, Color(1.0, 0.88, 0.28, 0.99), 3, Color(0.22, 0.09, 0.03, 0.98))

		var hovered_title: String = String(_hovered_hotspot.get("title", "")) if not _hovered_hotspot.is_empty() else ""
		var show_bosses_shrines: bool = is_layer_enabled("bosses_shrines")
		var show_full_world: bool = is_layer_enabled("full_world")
		var regional_shrines := MapCartography.gather_regional_shrines(world_ref)
		var shrine_nodes: Array[Node3D] = []
		for rsh in regional_shrines:
			var rnd: Node3D = rsh["node"]
			shrine_nodes.append(rnd)
			if show_bosses_shrines:
				var rpt := center_px + Vector2(rnd.global_position.x, rnd.global_position.z) * scale_px
				var rcol: Color = rsh["col"]
				var on_cd: bool = float(rsh.get("cooldown_left", 0.0)) > 0.5
				var draw_c := rcol.darkened(0.45) if on_cd else rcol
				if not on_cd:
					var spulse_r := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.007)
					draw_arc(rpt, 9.5 + spulse_r * 3.0, 0.0, TAU, 20, Color(rcol.r, rcol.g, rcol.b, 0.65), 1.6)
				_draw_cartography_pin(rpt, String(rsh["glyph"]), draw_c, font, hovered_title == String(rsh["title"]), 7.8)

		if show_bosses_shrines:
			# Wave 3: 4 Watchtower Updraft Ruins
			var wt_draw_list := MapCartography.gather_watchtower_updrafts(world_ref)
			for wi_d in range(wt_draw_list.size()):
				var wt_nd: Node3D = wt_draw_list[wi_d]
				var wt_pt := center_px + Vector2(wt_nd.global_position.x, wt_nd.global_position.z) * scale_px
				var wt_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008 + float(wi_d))
				draw_arc(wt_pt, 8.8 + wt_pulse * 2.8, 0.0, TAU, 18, Color(0.32, 0.92, 1.0, 0.68), 1.5)
				var wt_title := "หอคอยสายลม #%d (Watchtower Updraft)" % (wi_d + 1)
				_draw_cartography_pin(wt_pt, "W", Color(0.22, 0.82, 0.98), font, hovered_title == wt_title, 7.0)

			# Round 53: 4 Volcanic Thermal Geysers
			var vg_draw_list := MapCartography.gather_volcanic_geysers(world_ref)
			for gi_d in range(vg_draw_list.size()):
				var vg_nd: Node3D = vg_draw_list[gi_d]
				var vg_pt := center_px + Vector2(vg_nd.global_position.x, vg_nd.global_position.z) * scale_px
				var vg_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009 + float(gi_d) * 1.1)
				draw_arc(vg_pt, 9.0 + vg_pulse * 3.0, 0.0, TAU, 18, Color(0.30, 0.92, 1.0, 0.78), 1.6)
				var vg_title := "น้ำพุร้อนภูเขาไฟ #%d (Thermal Geyser)" % (gi_d + 1)
				_draw_cartography_pin(vg_pt, "G", Color(1.0, 0.48, 0.16), font, hovered_title == vg_title, 7.2)
				var ch_y := vg_pt.y - 10.5 - vg_pulse * 1.5
				draw_polyline(PackedVector2Array([Vector2(vg_pt.x - 4.2, ch_y + 2.6), Vector2(vg_pt.x, ch_y - 1.2), Vector2(vg_pt.x + 4.2, ch_y + 2.6)]), Color(0.45, 0.96, 1.0, 0.96), 1.8)

			# Round 54: 3 Golden Sky-Lift Towers & Laputa Floating Sky Citadel
			var laputa_draw := MapCartography.get_laputa_citadel_node(world_ref)
			var laputa_pt := Vector2.ZERO
			var has_laputa := (laputa_draw != null)
			if has_laputa:
				laputa_pt = center_px + Vector2(laputa_draw.global_position.x, laputa_draw.global_position.z) * scale_px
			var sl_draw_list := MapCartography.gather_sky_lifts(world_ref)
			for sli_d in range(sl_draw_list.size()):
				var sl_nd: Node3D = sl_draw_list[sli_d]
				var sl_pt := center_px + Vector2(sl_nd.global_position.x, sl_nd.global_position.z) * scale_px
				if has_laputa:
					draw_dashed_line(sl_pt, laputa_pt, Color(1.0, 0.90, 0.44, 0.42), 1.4, 5.0)
				var sl_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0085 + float(sli_d) * 1.4)
				draw_arc(sl_pt, 9.2 + sl_pulse * 2.8, 0.0, TAU, 18, Color(1.0, 0.88, 0.36, 0.80), 1.6)
				var sl_title := "หอสายลมขึ้นฟ้า #%d (Sky-Lift [L])" % (sli_d + 1)
				_draw_cartography_pin(sl_pt, "L", Color(0.95, 0.76, 0.20), font, hovered_title == sl_title, 7.2)
				var sl_ch_y := sl_pt.y - 10.6 - sl_pulse * 1.4
				draw_polyline(PackedVector2Array([Vector2(sl_pt.x - 4.0, sl_ch_y + 2.5), Vector2(sl_pt.x, sl_ch_y - 1.2), Vector2(sl_pt.x + 4.0, sl_ch_y + 2.5)]), Color(1.0, 0.94, 0.52, 0.98), 1.8)
			if has_laputa:
				var lc_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0075)
				if hovered_title == "LAPUTA SKY (+44m)":
					draw_arc(laputa_pt, 16.5 + lc_pulse * 3.0, 0.0, TAU, 26, Color(1.0, 0.96, 0.56, 0.98), 2.4)
				draw_circle(laputa_pt, 11.5, Color(0.28, 0.76, 0.96, 0.20))
				draw_arc(laputa_pt, 11.5 + lc_pulse * 4.0, 0.0, TAU, 26, Color(0.46, 0.96, 1.0, 0.88 - lc_pulse * 0.28), 2.0)
				draw_arc(laputa_pt, 10.2, 0.0, TAU, 24, Color(1.0, 0.88, 0.36, 0.82), 1.5)
				var lc_outer := PackedVector2Array([laputa_pt + Vector2(0.0, -10.8), laputa_pt + Vector2(10.0, 0.0), laputa_pt + Vector2(0.0, 10.8), laputa_pt + Vector2(-10.0, 0.0)])
				var lc_mid := PackedVector2Array([laputa_pt + Vector2(0.0, -9.2), laputa_pt + Vector2(8.5, 0.0), laputa_pt + Vector2(0.0, 9.2), laputa_pt + Vector2(-8.5, 0.0)])
				var lc_core := PackedVector2Array([laputa_pt + Vector2(0.0, -4.2), laputa_pt + Vector2(3.8, 0.0), laputa_pt + Vector2(0.0, 4.2), laputa_pt + Vector2(-3.8, 0.0)])
				draw_colored_polygon(lc_outer, Color(0.08, 0.12, 0.14, 0.96))
				draw_colored_polygon(lc_mid, Color(1.0, 0.88, 0.34, 0.99))
				draw_colored_polygon(lc_core, Color(0.56, 0.98, 1.0, 0.99))
				if font != null:
					MapCartography.draw_outlined_text(self, font, laputa_pt + Vector2(14.0, 16.0), "LAPUTA SKY (+44m)", 140.0, 12, Color(1.0, 0.96, 0.58, 0.99), 3, Color(0.06, 0.10, 0.14, 0.98), HORIZONTAL_ALIGNMENT_LEFT)

			# Round 57: 4 Sky-Cable Zipline Routes & 3 Ancient Spirit Vaults [V]
			for zr_f in MapCartography.gather_zipline_routes(world_ref):
				var zta_f: Vector3 = zr_f["tower_a_pos"] as Vector3
				var ztb_f: Vector3 = zr_f["tower_b_pos"] as Vector3
				var za_pt := center_px + Vector2(zta_f.x, zta_f.z) * scale_px
				var zb_pt := center_px + Vector2(ztb_f.x, ztb_f.z) * scale_px
				var z_title_f: String = "🚠 สายสลิง Zipline: %s" % String(zr_f["name"])
				MapCartography.draw_zipline_route(self, za_pt, zb_pt, 1.05, hovered_title == z_title_f)
			for sv_f in MapCartography.gather_spirit_vaults(world_ref):
				var svp_f: Vector3 = sv_f["pos"] as Vector3
				var sv_pt := center_px + Vector2(svp_f.x, svp_f.z) * scale_px
				var sv_title_f: String = "🔑 [V] %s" % String(sv_f["name"])
				MapCartography.draw_spirit_vault_badge(self, sv_pt, bool(sv_f["is_unlocked"]), 1.04, font, hovered_title == sv_title_f)
		if show_full_world and GameConfig.match_pace == "explore":
			# Round 59: 6 Scenic Ghibli Fishing Piers (Cozy Tour only in Round 79!)
			for fs_f in MapCartography.gather_fishing_spots(world_ref):
				var fsp_f: Vector3 = fs_f["pos"] as Vector3
				var fs_pt := center_px + Vector2(fsp_f.x, fsp_f.z) * scale_px
				var fs_title_f: String = "🎣 %s" % String(fs_f["name"])
				MapCartography.draw_fishing_pier_badge(self, fs_pt, bool(fs_f["ready"]), 1.02, font, hovered_title == fs_title_f)

		if world_ref != null and world_ref.world_builder != null:
			for f in world_ref.world_builder.forges:
				if is_instance_valid(f):
					var fp := center_px + Vector2(f.global_position.x, f.global_position.z) * scale_px
					var fcol := Color(0.96, 0.46, 0.14) if f.is_forging else Color(0.96, 0.78, 0.34)
					var fr := 7.0 if f.is_forging else 5.5
					if hovered_title == String(f.forge_name).to_upper():
						draw_arc(fp, fr + 5.5, 0.0, TAU, 20, Color(1.0, 0.92, 0.42, 0.96), 2.2)
					draw_colored_polygon(PackedVector2Array([fp + Vector2(0, -fr), fp + Vector2(fr, 0), fp + Vector2(0, fr), fp + Vector2(-fr, 0)]), fcol)
					draw_polyline(PackedVector2Array([fp + Vector2(0, -fr), fp + Vector2(fr, 0), fp + Vector2(0, fr), fp + Vector2(-fr, 0), fp + Vector2(0, -fr)]), Color(0.10, 0.12, 0.10, 0.95), 1.4)
					if f.is_forging:
						var pulse := 10.0 + 6.0 * (0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008))
						draw_arc(fp, pulse, 0.0, TAU, 24, Color(1.0, 0.68, 0.22, 0.88), 2.0)
			if show_full_world and "secret_relics" in world_ref.world_builder and is_instance_valid(player_ref):
				for sr in world_ref.world_builder.secret_relics:
					if is_instance_valid(sr) and not sr.is_opened and player_ref.global_position.distance_to(sr.global_position) <= 125.0:
						var rpt := center_px + Vector2(sr.global_position.x, sr.global_position.z) * scale_px
						draw_arc(rpt, 6.0, 0.0, TAU, 16, Color(1.0, 0.86, 0.28, 0.95), 2.0)
						draw_colored_polygon(PackedVector2Array([rpt + Vector2(0, -5.0), rpt + Vector2(4.4, 0), rpt + Vector2(0, 5.0), rpt + Vector2(-4.4, 0)]), Color(0.38, 0.98, 0.68))
			if show_full_world and "teleporters" in world_ref.world_builder and world_ref.world_builder.teleporters.size() >= 2:
				var tp0: Node3D = world_ref.world_builder.teleporters[0]
				var tp1: Node3D = world_ref.world_builder.teleporters[1]
				if is_instance_valid(tp0) and is_instance_valid(tp1):
					var p0 := center_px + Vector2(tp0.global_position.x, tp0.global_position.z) * scale_px
					var p1 := center_px + Vector2(tp1.global_position.x, tp1.global_position.z) * scale_px
					draw_dashed_line(p0, p1, Color(0.80, 0.56, 1.0, 0.72), 1.8, 7.0)
					for tp_pt in [p0, p1]:
						draw_circle(tp_pt, 5.4, Color(0.10, 0.14, 0.13, 0.90))
						draw_arc(tp_pt, 5.4, 0.0, TAU, 16, Color(0.84, 0.58, 1.0, 0.96), 2.2)
						draw_circle(tp_pt, 2.2, Color(0.45, 0.95, 1.0, 0.95))

			# 4. Optional Scenic POIs & Environmental Props Layer (hidden by default for crisp tactical clarity!)
			if show_scenic_pois:
				for jp in world_ref.world_builder.jump_pads:
					if is_instance_valid(jp):
						var jpt := center_px + Vector2(jp.global_position.x, jp.global_position.z) * scale_px
						var chev := PackedVector2Array([jpt + Vector2(0, -5.0), jpt + Vector2(4.4, 3.2), jpt + Vector2(-4.4, 3.2)])
						draw_colored_polygon(chev, Color(0.45, 0.95, 1.0, 0.96))
				for sh in world_ref.world_builder.shrines:
					if is_instance_valid(sh):
						var spt := center_px + Vector2(sh.global_position.x, sh.global_position.z) * scale_px
						var scol := Color(0.32, 0.96, 0.82, 0.98) if sh.is_ready else Color(0.48, 0.55, 0.54, 0.55)
						draw_circle(spt, 4.6, Color(0.10, 0.14, 0.13, 0.86))
						draw_line(spt + Vector2(-3.8, 0.0), spt + Vector2(3.8, 0.0), scol, 2.2)
						draw_line(spt + Vector2(0.0, -3.8), spt + Vector2(0.0, 3.8), scol, 2.2)
				if "wind_gates" in world_ref.world_builder:
					for wg in world_ref.world_builder.wind_gates:
						if is_instance_valid(wg):
							var wpt := center_px + Vector2(wg.global_position.x, wg.global_position.z) * scale_px
							draw_circle(wpt, 4.4, Color(0.10, 0.14, 0.13, 0.84))
							draw_arc(wpt, 4.2, 0.0, TAU, 16, Color(0.55, 1.0, 0.72, 0.94), 2.0)
				if "mana_barrels" in world_ref.world_builder:
					for mb in world_ref.world_builder.mana_barrels:
						if is_instance_valid(mb) and not mb.is_exploded:
							var bpt := center_px + Vector2(mb.global_position.x, mb.global_position.z) * scale_px
							draw_circle(bpt, 3.2, Color(0.45, 0.92, 1.0, 0.90))
							draw_arc(bpt, 4.0, 0.0, TAU, 12, Color(0.80, 0.45, 1.0, 0.82), 1.1)
				if "spirit_bridge_nodes" in world_ref.world_builder:
					for sb_nd in world_ref.world_builder.spirit_bridge_nodes:
						if is_instance_valid(sb_nd):
							var sbpt := center_px + Vector2(sb_nd.global_position.x, sb_nd.global_position.z) * scale_px
							draw_circle(sbpt, 3.0, Color(0.96, 0.32, 0.26, 0.92))
							draw_circle(sbpt, 1.2, Color(1.0, 0.90, 0.56, 0.98))
				if "catbus_stops" in world_ref.world_builder:
					for cstop in world_ref.world_builder.catbus_stops:
						if is_instance_valid(cstop):
							var cspt := center_px + Vector2(cstop.global_position.x, cstop.global_position.z) * scale_px
							draw_circle(cspt, 4.0, Color(0.12, 0.10, 0.08, 0.96))
							draw_circle(cspt, 2.8, Color(1.0, 0.84, 0.28, 0.98))
				for lm in MapCartography.gather_static_landmarks(world_ref):
					var lnd: Node3D = lm["node"]
					if lnd in shrine_nodes:
						continue
					var lpt := center_px + Vector2(lnd.global_position.x, lnd.global_position.z) * scale_px
					if String(lm["prop"]) == "lighthouse_node":
						var sweep := fmod(Time.get_ticks_msec() * 0.0022, TAU)
						draw_arc(lpt, 11.5, sweep, sweep + 1.25, 14, Color(1.0, 0.95, 0.65, 0.88), 2.0)
					var lm_cur_title: String = GameConfig.tr_keyed(String(lm.get("title_en", lm["title"])), String(lm["title"]))
					_draw_cartography_pin(lpt, String(lm["glyph"]), lm["col"], font, hovered_title == lm_cur_title, 7.0)

			# 5. Tier 3: Live Scenic World Events (Full World layer)
			if show_full_world and "tidal_treasure_active" in world_ref.world_builder and world_ref.world_builder.tidal_treasure_active and is_instance_valid(world_ref.world_builder.tidal_treasure_node):
				var tt_nd: Node3D = world_ref.world_builder.tidal_treasure_node
				var ttpt := center_px + Vector2(tt_nd.global_position.x, tt_nd.global_position.z) * scale_px
				var ttpulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.013)
				draw_arc(ttpt, 8.2 + ttpulse2 * 6.0, 0.0, TAU, 22, Color(0.32, 0.98, 1.0, 0.95 - ttpulse2 * 0.35), 2.4)
				draw_colored_polygon(PackedVector2Array([ttpt + Vector2(0, -6.2), ttpt + Vector2(5.4, 0), ttpt + Vector2(0, 6.2), ttpt + Vector2(-5.4, 0)]), Color(0.42, 0.98, 1.0, 0.98))
				MapCartography.draw_outlined_text(self, font, ttpt + Vector2(-58.0, 17.0), "TIDAL CHEST", 116.0, 12, Color(0.68, 1.0, 1.0), 3)
			if show_full_world and "moon_parcel_node" in world_ref.world_builder and bool(world_ref.world_builder.moon_parcel_active) and is_instance_valid(world_ref.world_builder.moon_parcel_node):
				var mp_nd: Node3D = world_ref.world_builder.moon_parcel_node
				var mppt := center_px + Vector2(mp_nd.global_position.x, mp_nd.global_position.z) * scale_px
				var p_pf := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
				draw_arc(mppt, 7.5 + p_pf * 4.2, 0.0, TAU, 26, Color(1.0, 0.94, 0.46, 0.94), 1.8)
				draw_circle(mppt, 5.2, Color(1.0, 0.86, 0.28, 0.98))
				MapCartography.draw_outlined_text(self, font, mppt + Vector2(-58.0, 17.0), "MOON PARCEL", 116.0, 12, Color(1.0, 0.95, 0.60), 3)
			if world_ref != null and "local_player" in world_ref and is_instance_valid(world_ref.local_player):
				var lp_sf: Combatant = world_ref.local_player
				var has_oasis_rad_f: bool = lp_sf.has_method("has_oasis_radar") and bool(lp_sf.call("has_oasis_radar"))
				var has_clock_rad_f: bool = ("clockwork_scout_timer" in lp_sf) and float(lp_sf.clockwork_scout_timer) > 0.0
				if has_oasis_rad_f or has_clock_rad_f:
					var rad_fm := 110.0 if has_oasis_rad_f else 145.0
					var lp_fp := center_px + Vector2(lp_sf.global_position.x, lp_sf.global_position.z) * scale_px
					var sc_pf := fmod(Time.get_ticks_msec() * 0.0012, 1.0)
					draw_arc(lp_fp, (rad_fm * scale_px) * sc_pf, 0.0, TAU, 44, Color(1.0, 0.88, 0.36, 0.85 * (1.0 - sc_pf)), 2.2)
					draw_arc(lp_fp, rad_fm * scale_px, 0.0, TAU, 44, Color(1.0, 0.88, 0.36, 0.42), 1.4)
			if show_full_world and "spirit_express_train_node" in world_ref.world_builder and is_instance_valid(world_ref.world_builder.spirit_express_train_node):
				var orad_f: float = float(world_ref.world_builder.spirit_express_orbit_radius) * scale_px
				for di in range(36):
					var a0 := (float(di) / 36.0) * TAU
					var a1 := a0 + (TAU / 36.0) * 0.55
					draw_arc(center_px, orad_f, a0, a1, 4, Color(1.0, 0.88, 0.48, 0.52), 1.6)
				var tr_nd: Node3D = world_ref.world_builder.spirit_express_train_node
				var trpt := center_px + Vector2(tr_nd.global_position.x, tr_nd.global_position.z) * scale_px
				var is_docked: bool = bool(world_ref.world_builder.spirit_express_docked)
				var tpulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
				draw_arc(trpt, (8.2 if is_docked else 6.2) + tpulse2 * (6.0 if is_docked else 2.5), 0.0, TAU, 20, Color(1.0, 0.88, 0.32, 0.94), 2.2 if is_docked else 1.6)
				draw_rect(Rect2(trpt - Vector2(5.2, 3.8), Vector2(10.4, 7.6)), Color(0.92, 0.22, 0.20, 0.98))
				draw_rect(Rect2(trpt - Vector2(3.4, 2.0), Vector2(6.8, 4.0)), Color(1.0, 0.90, 0.46, 0.98))
				if is_docked:
					MapCartography.draw_outlined_text(self, font, trpt + Vector2(-52.0, 18.0), "TRAIN DOCKED!", 104.0, 12, Color(1.0, 0.94, 0.52), 3)

			var catbus_f := MapCartography.get_visible_catbus_node(world_ref) if show_full_world else null
			if catbus_f != null and catbus_f.visible:
				var cbpt := center_px + Vector2(catbus_f.global_position.x, catbus_f.global_position.z) * scale_px
				var cbpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
				draw_arc(cbpt, 8.2 + cbpulse * 4.5, 0.0, TAU, 20, Color(1.0, 0.84, 0.30, 0.92 - cbpulse * 0.30), 2.0)
				# Adorable golden-amber Catbus badge with tiny cat ears
				var ear_l := PackedVector2Array([cbpt + Vector2(-5.4, -3.4), cbpt + Vector2(-4.0, -7.8), cbpt + Vector2(-1.2, -3.4)])
				var ear_r := PackedVector2Array([cbpt + Vector2(5.4, -3.4), cbpt + Vector2(4.0, -7.8), cbpt + Vector2(1.2, -3.4)])
				draw_colored_polygon(ear_l, Color(0.96, 0.68, 0.16, 0.98))
				draw_colored_polygon(ear_r, Color(0.96, 0.68, 0.16, 0.98))
				draw_rect(Rect2(cbpt - Vector2(6.0, 4.0), Vector2(12.0, 8.0)), Color(0.96, 0.70, 0.18, 0.98))
				draw_rect(Rect2(cbpt - Vector2(4.2, 2.2), Vector2(8.4, 4.4)), Color(1.0, 0.95, 0.64, 0.98))
				MapCartography.draw_outlined_text(self, font, cbpt + Vector2(-40.0, 16.0), "CATBUS", 80.0, 9, Color(1.0, 0.92, 0.48), 2)

		if world_ref != null and "active_campfires" in world_ref:
			var cfpulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
			for cf in world_ref.active_campfires:
				if is_instance_valid(cf):
					var cfp := center_px + Vector2(cf.global_position.x, cf.global_position.z) * scale_px
					draw_arc(cfp, 7.5 + cfpulse2 * 3.0, 0.0, TAU, 16, Color(1.0, 0.66, 0.22, 0.90), 2.0)
					draw_circle(cfp, 3.8, Color(1.0, 0.86, 0.36, 0.96))
		if world_ref != null and "active_field_anvils" in world_ref:
			for fa in world_ref.active_field_anvils:
				if is_instance_valid(fa):
					var fap := center_px + Vector2(fa.global_position.x, fa.global_position.z) * scale_px
					draw_arc(fap, 8.2, 0.0, TAU, 18, Color(0.36, 0.96, 1.0, 0.95), 2.2)
					draw_colored_polygon(PackedVector2Array([fap + Vector2(0, -5.5), fap + Vector2(5.5, 0), fap + Vector2(0, 5.5), fap + Vector2(-5.5, 0)]), Color(1.0, 0.90, 0.38, 0.98))
					MapCartography.draw_outlined_text(self, font, fap + Vector2(-46.0, 16.0), "⚒️ ANVIL", 92.0, 10, Color(0.74, 0.98, 1.0), 2)
		if world_ref != null and "_duel_crystal_active" in world_ref and world_ref._duel_crystal_active and is_instance_valid(world_ref.duel_crystal_node):
			var dcp := center_px + Vector2(world_ref.duel_crystal_node.global_position.x, world_ref.duel_crystal_node.global_position.z) * scale_px
			var dcpulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
			draw_arc(dcp, 9.5 + dcpulse2 * 5.0, 0.0, TAU, 20, Color(0.45, 0.96, 1.0, 0.96 - dcpulse2 * 0.35), 2.2)
			draw_colored_polygon(PackedVector2Array([dcp + Vector2(0, -6.5), dcp + Vector2(5.6, 0), dcp + Vector2(0, 6.5), dcp + Vector2(-5.6, 0)]), Color(1.0, 0.90, 0.38))
		if show_bosses_shrines and world_ref != null and "dynamic_phase3_boss" in world_ref and is_instance_valid(world_ref.dynamic_phase3_boss) and world_ref.dynamic_phase3_boss.is_alive:
			var wbd: Node3D = world_ref.dynamic_phase3_boss
			var wbdp := center_px + Vector2(wbd.global_position.x, wbd.global_position.z) * scale_px
			var bpulsed := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
			draw_arc(wbdp, 10.5 + bpulsed * 5.8, 0.0, TAU, 24, Color(1.0, 0.88, 0.26, 0.98 - bpulsed * 0.28), 2.6)
			draw_colored_polygon(PackedVector2Array([wbdp + Vector2(0, -7.8), wbdp + Vector2(7.0, 0), wbdp + Vector2(0, 7.8), wbdp + Vector2(-7.0, 0)]), Color(1.0, 0.34, 0.28))
			MapCartography.draw_outlined_text(self, font, wbdp + Vector2(-72.0, 21.0), "👑 PHASE 3 BOSS", 144.0, 12, Color(1.0, 0.94, 0.46), 3)
		if show_bosses_shrines and world_ref != null and "world_boss" in world_ref and is_instance_valid(world_ref.world_boss) and world_ref.world_boss.is_alive:
			var wb: Node3D = world_ref.world_boss
			var wbp := center_px + Vector2(wb.global_position.x, wb.global_position.z) * scale_px
			var bpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009)
			draw_arc(wbp, 9.0 + bpulse * 5.0, 0.0, TAU, 20, Color(0.84, 0.42, 0.98, 0.95 - bpulse * 0.35), 2.2)
			draw_colored_polygon(PackedVector2Array([wbp + Vector2(0, -6.5), wbp + Vector2(5.8, 0), wbp + Vector2(0, 6.5), wbp + Vector2(-5.8, 0)]), Color(0.86, 0.45, 1.0))
			MapCartography.draw_outlined_text(self, font, wbp + Vector2(-48.0, 19.0), "TITAN BOSS", 96.0, 12, Color(0.96, 0.78, 1.0), 3)
		if show_bosses_shrines and world_ref != null and "world_boss_2" in world_ref and is_instance_valid(world_ref.world_boss_2) and world_ref.world_boss_2.is_alive:
			var wb2: Node3D = world_ref.world_boss_2
			var wb2p := center_px + Vector2(wb2.global_position.x, wb2.global_position.z) * scale_px
			var bpulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009 + 1.2)
			draw_arc(wb2p, 9.0 + bpulse2 * 5.0, 0.0, TAU, 20, Color(0.36, 0.96, 0.78, 0.95 - bpulse2 * 0.35), 2.2)
			draw_colored_polygon(PackedVector2Array([wb2p + Vector2(0, -6.5), wb2p + Vector2(5.8, 0), wb2p + Vector2(0, 6.5), wb2p + Vector2(-5.8, 0)]), Color(0.42, 0.98, 0.80))
			MapCartography.draw_outlined_text(self, font, wb2p + Vector2(-52.0, 19.0), "FOREST STAG", 104.0, 12, Color(0.76, 1.0, 0.90), 3)
		if show_bosses_shrines and world_ref != null and "world_boss_magma" in world_ref and is_instance_valid(world_ref.world_boss_magma) and world_ref.world_boss_magma.is_alive:
			var wb3: Node3D = world_ref.world_boss_magma
			var wb3p := center_px + Vector2(wb3.global_position.x, wb3.global_position.z) * scale_px
			var bpulse3 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009 + 2.4)
			draw_arc(wb3p, 9.2 + bpulse3 * 5.2, 0.0, TAU, 22, Color(1.0, 0.52, 0.14, 0.96 - bpulse3 * 0.32), 2.4)
			draw_colored_polygon(PackedVector2Array([wb3p + Vector2(0, -6.8), wb3p + Vector2(6.0, 0), wb3p + Vector2(0, 6.8), wb3p + Vector2(-6.0, 0)]), Color(1.0, 0.72, 0.22))
			MapCartography.draw_outlined_text(self, font, wb3p + Vector2(-58.0, 19.0), "MAGMA COLOSSUS", 116.0, 12, Color(1.0, 0.84, 0.42), 3)
		if show_bosses_shrines:
			var fw_arena_f: Variant = MapCartography.get_frost_wyrm_arena_xz(world_ref)
			if fw_arena_f is Vector2:
				var fa_pt_f: Vector2 = center_px + (fw_arena_f as Vector2) * scale_px
				draw_circle(fa_pt_f, 16.5 * scale_px, Color(0.32, 0.86, 1.0, 0.14))
				draw_arc(fa_pt_f, 16.5 * scale_px, 0.0, TAU, 28, Color(0.46, 0.96, 1.0, 0.64), 1.5)
			var fw_f: Dictionary = MapCartography.get_frost_wyrm_info(world_ref)
			if not fw_f.is_empty():
				var wb4_p3: Vector3 = fw_f["pos"] as Vector3
				var wb4p: Vector2 = center_px + Vector2(wb4_p3.x, wb4_p3.z) * scale_px
				MapCartography.draw_frost_wyrm_marker(self, wb4p, 1.06, font, true, hovered_title == "❄️ FROSTPEAK GLACIER WYRM")
			elif fw_arena_f is Vector2 and font != null:
				var fa_pt_lbl: Vector2 = center_px + (fw_arena_f as Vector2) * scale_px
				MapCartography.draw_outlined_text(self, font, fa_pt_lbl + Vector2(-62.0, 16.0), GameConfig.tr_keyed("❄️ Frost Wyrm Arena", "❄️ ลานมังกรหิมะ"), 124.0, 12, Color(0.72, 0.95, 1.0, 0.92), 3, Color(0.04, 0.12, 0.20, 0.96))
			var sx_arena_f: Variant = MapCartography.get_sun_sphinx_arena_xz(world_ref)
			if sx_arena_f is Vector2:
				var sa_pt_f: Vector2 = center_px + (sx_arena_f as Vector2) * scale_px
				draw_circle(sa_pt_f, 16.5 * scale_px, Color(1.0, 0.80, 0.24, 0.15))
				draw_arc(sa_pt_f, 16.5 * scale_px, 0.0, TAU, 28, Color(0.24, 0.88, 0.88, 0.68), 1.6)
			var sx_f: Dictionary = MapCartography.get_sun_sphinx_info(world_ref)
			if not sx_f.is_empty():
				var wb5_p3: Vector3 = sx_f["pos"] as Vector3
				var wb5p: Vector2 = center_px + Vector2(wb5_p3.x, wb5_p3.z) * scale_px
				MapCartography.draw_sun_sphinx_marker(self, wb5p, 1.06, font, true, hovered_title == "☀️ DUNE SPHINX SUN-GUARDIAN")
			elif sx_arena_f is Vector2 and font != null:
				var sa_pt_lbl: Vector2 = center_px + (sx_arena_f as Vector2) * scale_px
				MapCartography.draw_outlined_text(self, font, sa_pt_lbl + Vector2(-68.0, 16.0), GameConfig.tr_keyed("☀️ Sun Sphinx Arena", "☀️ ลานสฟิงซ์สุริยัน"), 136.0, 12, Color(1.0, 0.90, 0.48, 0.94), 3, Color(0.20, 0.12, 0.04, 0.96))
		if show_full_world:
			for pad_f in MapCartography.gather_sun_sail_pads(world_ref):
				var pad_p3: Vector3 = pad_f["pos"] as Vector3
				var pad_pt: Vector2 = center_px + Vector2(pad_p3.x, pad_p3.z) * scale_px
				var pad_t: String = "⛵ %s" % String(pad_f["name"])
				MapCartography.draw_sun_sail_pad_chevron(self, pad_pt, pad_f["dir"] as Vector3, 0.98, font, hovered_title == pad_t)
			for sf_f in MapCartography.gather_starfall_crystals(world_ref):
				var sf_p3_f: Vector3 = sf_f["pos"] as Vector3
				var sf_pt_f: Vector2 = center_px + Vector2(sf_p3_f.x, sf_p3_f.z) * scale_px
				var is_g_f: bool = bool(sf_f["is_golden"])
				var sf_ht: String = "☄️ ผลึกดาวคอนเปโตะทองคำ (Golden Konpeito)" if is_g_f else "☄️ ผลึกดาวคอนเปโตะ (Konpeito Meteor)"
				MapCartography.draw_starfall_crystal_marker(self, sf_pt_f, is_g_f, 1.08, font, true, hovered_title == sf_ht)
			for p6_f in MapCartography.gather_phase6_enterables(world_ref):
				var p6_wp_f: Vector2 = p6_f["pos"] as Vector2
				var p6_pt_f: Vector2 = center_px + p6_wp_f * scale_px
				MapCartography.draw_phase6_enterable_marker(
					self,
					p6_pt_f,
					String(p6_f["label"]),
					p6_f["col"] as Color,
					p6_f["outline"] as Color,
					font,
					hovered_title == String(p6_f["title"])
				)
			if GameConfig.match_pace == "explore":
				for nm_f in MapCartography.gather_night_market_stalls(world_ref):
					var nmp3_f: Vector3 = nm_f["pos"] as Vector3
					var nm_pt_f: Vector2 = center_px + Vector2(nmp3_f.x, nmp3_f.z) * scale_px
					var nm_ht: String = "🍜 %s" % String(nm_f["name"])
					MapCartography.draw_night_market_stall_badge(self, nm_pt_f, 1.02, font, hovered_title == nm_ht)
				for sla_f in MapCartography.gather_sky_lantern_altars(world_ref):
					var slap3_f: Vector3 = sla_f["pos"] as Vector3
					var sla_pt_f: Vector2 = center_px + Vector2(slap3_f.x, slap3_f.z) * scale_px
					var sla_ht: String = "🏮 %s" % String(sla_f["name"])
					MapCartography.draw_sky_lantern_altar_badge(self, sla_pt_f, bool(sla_f["ready"]), 1.04, font, hovered_title == sla_ht)
			for sr_f in MapCartography.gather_sky_glider_rings(world_ref):
				var sr_pts_f: Array[Vector2] = []
				for r3_f in (sr_f["rings"] as Array):
					var rp3_f: Vector3 = r3_f as Vector3
					sr_pts_f.append(center_px + Vector2(rp3_f.x, rp3_f.z) * scale_px)
				var sr_ht: String = "🌬️ %s" % String(sr_f["name"])
				MapCartography.draw_sky_ring_course(self, sr_pts_f, 1.02, font, hovered_title == sr_ht, "🌬️ วงแหวนร่อน")
			if GameConfig.match_pace == "explore":
				for ww_f in MapCartography.gather_wishing_wells(world_ref):
					var wwp3_f: Vector3 = ww_f["pos"] as Vector3
					var ww_pt_f: Vector2 = center_px + Vector2(wwp3_f.x, wwp3_f.z) * scale_px
					var ww_ht: String = "⛲ %s" % String(ww_f["name"])
					MapCartography.draw_wishing_well_badge(self, ww_pt_f, bool(ww_f["ready"]), 1.02, font, hovered_title == ww_ht)
		if show_bosses_shrines and world_ref != null and "realm_events" in world_ref:
			var epulse2 := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			for ev in world_ref.realm_events:
				if is_instance_valid(ev) and not ev.is_claimed:
					var evp := center_px + Vector2(ev.global_position.x, ev.global_position.z) * scale_px
					var is_v: bool = (ev.event_type == "cursed_vault")
					var ecol := Color(1.0, 0.84, 0.28) if is_v else Color(0.42, 0.96, 1.0)
					draw_arc(evp, 8.5 + epulse2 * 5.0, 0.0, TAU, 20, Color(ecol.r, ecol.g, ecol.b, 0.95 - epulse2 * 0.35), 2.2)
					draw_colored_polygon(PackedVector2Array([evp + Vector2(0, -6.2), evp + Vector2(5.4, 0), evp + Vector2(0, 6.2), evp + Vector2(-5.4, 0)]), ecol)
					var elbl := ("VAULT %.0fs" % maxf(0.0, ev.unlock_time_left)) if (is_v and ev.is_unlocking) else ("VAULT" if is_v else "STARFALL")
					MapCartography.draw_outlined_text(self, font, evp + Vector2(-52.0, -11.0), elbl, 104.0, 10, ecol.lightened(0.20), 3)

		if world_ref != null and "supply_drops" in world_ref:
			var spulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.009)
			for ch in world_ref.supply_drops:
				if is_instance_valid(ch) and not ch.is_opened:
					var sp := center_px + Vector2(ch.global_position.x, ch.global_position.z) * scale_px
					draw_arc(sp, 8.0 + spulse * 7.0, 0.0, TAU, 20, Color(1.0, 0.86, 0.28, 0.92 - spulse * 0.4), 2.2)
					var dpts := PackedVector2Array([sp + Vector2(0, -7.5), sp + Vector2(6.5, 0), sp + Vector2(0, 7.5), sp + Vector2(-6.5, 0)])
					draw_colored_polygon(dpts, Color(1.0, 0.88, 0.28))

		if world_ref != null and "active_pings" in world_ref:
			var pulse_t := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
			for p_entry in world_ref.active_pings:
				var bp: Vector3 = p_entry["pos"]
				var ptype: String = String(p_entry.get("ping_type", "move"))
				var fallback_pcol := Color(0.98, 0.28, 0.24) if ptype == "danger" else (Color(1.0, 0.78, 0.24) if ptype == "forge" else (Color(0.32, 0.80, 1.0) if ptype == "loot" else Color(0.28, 0.90, 0.52)))
				var pcol: Color = p_entry.get("color", fallback_pcol)
				var mp := center_px + Vector2(bp.x, bp.z) * scale_px
				draw_arc(mp, 8.2 + pulse_t * 9.0, 0.0, TAU, 24, Color(pcol.r, pcol.g, pcol.b, 0.95 - pulse_t * 0.45), 2.5)
				var plbl_txt := "⚔️ ศัตรู!" if ptype == "danger" else ("🔥 เตาหลอม" if ptype == "forge" else ("🎁 ไอเทมดี" if ptype == "loot" else "🧭 รวมพล"))
				if ptype == "danger":
					draw_colored_polygon(PackedVector2Array([mp + Vector2(0, -7.2), mp + Vector2(6.5, 5.2), mp + Vector2(-6.5, 5.2)]), pcol.lightened(0.18))
				elif ptype == "forge":
					draw_colored_polygon(PackedVector2Array([mp + Vector2(0, -7.0), mp + Vector2(6.0, 0), mp + Vector2(0, 7.0), mp + Vector2(-6.0, 0)]), pcol.lightened(0.20))
				elif ptype == "loot":
					draw_rect(Rect2(mp - Vector2(5.0, 5.0), Vector2(10.0, 10.0)), pcol.lightened(0.20))
				else:
					draw_circle(mp, 5.0, pcol.lightened(0.25))
				if font != null:
					MapCartography.draw_outlined_text(self, font, mp + Vector2(-46.0, -11.0), plbl_txt, 92.0, 10, pcol.lightened(0.28), 3)

		if world_ref != null and world_ref.has_method("get_final_showdown_info"):
			var fs_raw_fm: Variant = world_ref.call("get_final_showdown_info")
			if fs_raw_fm is Dictionary:
				var fs_fm: Dictionary = fs_raw_fm as Dictionary
				if bool(fs_fm.get("active", false)) and float(fs_fm.get("sonar_reveal_timer", 0.0)) > 0.0 and fs_fm.get("rival_pos") is Vector3:
					var rp3_fm: Vector3 = fs_fm["rival_pos"] as Vector3
					var rpt_fm := center_px + Vector2(rp3_fm.x, rp3_fm.z) * scale_px
					var fsp_fm := fmod(Time.get_ticks_msec() * 0.0016, 1.0)
					var cb_enemy_fm: Color = GameConfig.get_cb_color("enemy_icon", Color(1.0, 0.28, 0.22))
					draw_arc(rpt_fm, 8.5 + fsp_fm * 16.0, 0.0, TAU, 28, Color(cb_enemy_fm.r, cb_enemy_fm.g, cb_enemy_fm.b, 0.95 * (1.0 - fsp_fm)), 2.6)
					draw_arc(rpt_fm, 10.5, 0.0, TAU, 24, Color(1.0, 0.84, 0.26, 0.96), 2.0)
					draw_circle(rpt_fm, 5.0, Color(cb_enemy_fm.r, cb_enemy_fm.g, cb_enemy_fm.b, 0.98))
					if font != null:
						var rname_fm := String(fs_fm.get("rival_name", "RIVAL"))
						var rtag_fm := "⚔️ %s" % (rname_fm if not rname_fm.is_empty() else "FINAL RIVAL")
						MapCartography.draw_outlined_text(self, font, rpt_fm + Vector2(-56.0, -13.0), rtag_fm, 112.0, 10, Color(1.0, 0.92, 0.44), 3)

		if world_ref != null and world_ref.has_method("get_partner_combatant"):
			var partner: Combatant = world_ref.call("get_partner_combatant")
			if is_instance_valid(partner) and partner.life_state != Combatant.LifeState.ELIMINATED:
				var pp := center_px + Vector2(partner.global_position.x, partner.global_position.z) * scale_px
				var cb_ally_fm: Color = GameConfig.get_cb_color("ally_icon", Color(0.42, 0.88, 1.0))
				var pcol := Color(0.95, 0.65, 0.22) if partner.life_state == Combatant.LifeState.CHICKEN else cb_ally_fm
				draw_circle(pp, 6.5, pcol)
				MapCartography.draw_outlined_text(self, font, pp + Vector2(-42.0, -10.0), partner.display_name, 84.0, 11, pcol, 3)

		if world_ref != null and "kill_leader_id" in world_ref and int(world_ref.kill_leader_id) > 0:
			var king: Combatant = world_ref.combatants.get(int(world_ref.kill_leader_id)) as Combatant
			if is_instance_valid(king) and king.life_state != Combatant.LifeState.ELIMINATED:
				var kp := center_px + Vector2(king.global_position.x, king.global_position.z) * scale_px
				var kpulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
				draw_arc(kp, 9.5 + kpulse * 6.5, 0.0, TAU, 22, Color(1.0, 0.84, 0.24, 0.94 - kpulse * 0.4), 2.4)
				draw_colored_polygon(PackedVector2Array([kp + Vector2(-7.0, 4.5), kp + Vector2(-8.0, -5.0), kp + Vector2(-2.6, -1.0), kp + Vector2(0.0, -7.5), kp + Vector2(2.6, -1.0), kp + Vector2(8.0, -5.0), kp + Vector2(7.0, 4.5)]), Color(1.0, 0.86, 0.24))
				MapCartography.draw_outlined_text(self, font, kp + Vector2(-58.0, -14.0), "%s (+80)" % king.display_name, 116.0, 11, Color(1.0, 0.90, 0.38), 3)

		if show_full_world:
			var bb_draw_list := MapCartography.gather_bounty_boards(world_ref)
			for bbi_d in range(bb_draw_list.size()):
				var bb_nd: Node3D = bb_draw_list[bbi_d]
				var bb_pt := center_px + Vector2(bb_nd.global_position.x, bb_nd.global_position.z) * scale_px
				var bb_title := "📜 ป้ายล่าค่าหัว #%d (Bounty Board)" % (bbi_d + 1)
				_draw_cartography_pin(bb_pt, "B", Color(0.88, 0.24, 0.20), font, hovered_title == bb_title, 6.2)
		var airship_f := MapCartography.get_sky_airship_info(world_ref)
		if not airship_f.is_empty():
			var as_nd_f: Node3D = airship_f["node"]
			var as_pt_f := center_px + Vector2(as_nd_f.global_position.x, as_nd_f.global_position.z) * scale_px
			if hovered_title == "ROYAL SKY AIRSHIP":
				draw_arc(as_pt_f, 16.0, 0.0, TAU, 24, Color(1.0, 0.94, 0.46, 0.96), 2.2)
			MapCartography.draw_airship_chevron(self, as_pt_f, float(airship_f["heading"]), 1.15, font, true)
		for ac_f in MapCartography.gather_airship_crates(world_ref):
			var acp3_f: Vector3 = ac_f["pos"]
			var ac_pt_f := center_px + Vector2(acp3_f.x, acp3_f.z) * scale_px
			MapCartography.draw_parachute_crate_icon(self, ac_pt_f, bool(ac_f["landed"]), 1.08, font, true)
		if is_instance_valid(player_ref) and ("scout_flare_timer" in player_ref) and float(player_ref.scout_flare_timer) > 0.0:
			var fl_fp := center_px + Vector2(player_ref.global_position.x, player_ref.global_position.z) * scale_px
			var fl_fr := 55.0 * scale_px
			var fl_fsw := fmod(Time.get_ticks_msec() * 0.0014, 1.0)
			draw_arc(fl_fp, fl_fr * fl_fsw, 0.0, TAU, 36, Color(1.0, 0.88, 0.30, 0.88 * (1.0 - fl_fsw)), 2.0)
			draw_arc(fl_fp, fl_fr, 0.0, TAU, 36, Color(1.0, 0.88, 0.34, 0.48), 1.5)
			var ep_ff := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.014)
			for fo_fc in MapCartography.gather_scout_flare_enemies(world_ref, player_ref, 55.0):
				var fep := center_px + Vector2(fo_fc.global_position.x, fo_fc.global_position.z) * scale_px
				draw_arc(fep, 6.2 + ep_ff * 3.5, 0.0, TAU, 18, Color(1.0, 0.84, 0.28, 0.92 - ep_ff * 0.30), 1.8)
				draw_colored_polygon(PackedVector2Array([fep + Vector2(0, -5.6), fep + Vector2(5.2, 0), fep + Vector2(0, 5.6), fep + Vector2(-5.2, 0)]), Color(0.98, 0.26, 0.22, 0.98))
		for sl_fo_f in MapCartography.gather_sky_lantern_revealed_enemies(world_ref, player_ref):
			var sl_fep := center_px + Vector2(sl_fo_f.global_position.x, sl_fo_f.global_position.z) * scale_px
			MapCartography.draw_sky_lantern_revealed_enemy(self, sl_fep, 1.15, font, sl_fo_f.display_name)
		var b_full := MapCartography.get_active_bounty_info(world_ref, player_ref)
		if not b_full.is_empty() and b_full.has("target_pos") and b_full["target_pos"] is Vector3:
			var bfp3: Vector3 = b_full["target_pos"]
			var bfpt := center_px + Vector2(bfp3.x, bfp3.z) * scale_px
			MapCartography.draw_bounty_target_ring(self, bfpt, 1.15, font, String(b_full.get("target_name", "")))
		if show_full_world:
			var gob_f: Dictionary = MapCartography.get_soot_goblin_info(world_ref)
			if not gob_f.is_empty():
				var gfp3: Vector3 = gob_f["pos"] as Vector3
				var gfpt := center_px + Vector2(gfp3.x, gfp3.z) * scale_px
				MapCartography.draw_soot_goblin_badge(self, gfpt, 1.18, font, true, hovered_title == "💰 ภูตถ่านหินหอบทอง (Soot Gold Carrier)")

		_draw_travel_route_and_eta(sz, center_px, scale_px, font)

		if is_instance_valid(player_ref):
			var mp := center_px + Vector2(player_ref.global_position.x, player_ref.global_position.z) * scale_px
			var yaw := player_ref.get_camera_yaw()
			var fwd := Vector2(-sin(yaw), -cos(yaw))
			var right := Vector2(cos(yaw), -sin(yaw))
			var pts_out := PackedVector2Array([mp + fwd * 12.0, mp - fwd * 7.0 + right * 7.6, mp - fwd * 4.0, mp - fwd * 7.0 - right * 7.6])
			draw_colored_polygon(pts_out, Color(0.165, 0.129, 0.106))
			var pts := PackedVector2Array([mp + fwd * 10.5, mp - fwd * 6.0 + right * 6.4, mp - fwd * 3.2, mp - fwd * 6.0 - right * 6.4])
			draw_colored_polygon(pts, Color(1.0, 0.92, 0.34))

		# 6. Interactive Hover Card & Carved Wood/Brass Border
		_draw_hover_tooltip(sz, font)
		draw_rect(Rect2(Vector2.ZERO, sz), Color(0.369, 0.259, 0.176, 0.96), false, 3.6)
		draw_rect(Rect2(2.0, 2.0, sz.x - 4.0, sz.y - 4.0), Color(0.788, 0.592, 0.275, 0.92), false, 1.8)


class CompassView extends Control:
	const COMPASS_SIGNAL_TYPES := ["storm", "forges", "pings", "partner", "active_boss_drop", "threat"]
	var world_ref: Node = null
	var player_ref: PlayerController = null

	const CARDINALS := {
		0: "N", 45: "NE", 90: "E", 135: "SE",
		180: "S", 225: "SW", 270: "W", 315: "NW"
	}

	func _bearing_deg(from_pos: Vector3, to_pos: Vector3) -> float:
		var dx := to_pos.x - from_pos.x
		var dz := to_pos.z - from_pos.z
		return fposmod(rad_to_deg(atan2(dx, -dz)), 360.0)

	func _draw() -> void:
		var sz := size
		if sz.x < 40.0 or sz.y < 16.0:
			return
		var mid_x := sz.x * 0.5
		var bar_h := 30.0
		var half_fov := 75.0
		var px_per_deg := (sz.x * 0.46) / half_fov

		# High-contrast edge-faded Forest Slate strip with Aged Brass rail
		var slices := 24
		var slice_w := sz.x / float(slices)
		for si in range(slices):
			var u := (float(si) + 0.5) / float(slices)
			var edge_a := 0.45 + 0.55 * sin(u * PI)
			draw_rect(Rect2(float(si) * slice_w, 0.0, slice_w + 0.6, bar_h), Color(0.110, 0.145, 0.129, 0.86 * edge_a))
			draw_line(Vector2(float(si) * slice_w, bar_h), Vector2(float(si + 1) * slice_w, bar_h), Color(0.788, 0.592, 0.275, 0.90 * edge_a), 1.6)

		var heading_deg := 0.0
		if is_instance_valid(player_ref):
			heading_deg = fposmod(rad_to_deg(-player_ref.get_camera_yaw()), 360.0)

		var font := get_theme_default_font()
		var ol_col := Color(0.06, 0.08, 0.07, 0.98)
		for deg_i in range(0, 360, 15):
			var diff := wrapf(float(deg_i) - heading_deg, -180.0, 180.0)
			if absf(diff) > half_fov:
				continue
			var x := mid_x + diff * px_per_deg
			var edge_fade := clampf(1.0 - maxf(0.0, (absf(diff) - (half_fov - 16.0)) / 18.0), 0.35, 1.0)
			var is_card := CARDINALS.has(deg_i)
			var is_major := (deg_i % 90 == 0)
			var tick_h := 7.0 if is_major else (5.0 if is_card else 3.0)
			var tcol := Color(0.95, 0.82, 0.36, 0.98 * edge_fade) if is_major else Color(0.980, 0.953, 0.890, 0.92 * edge_fade)
			draw_line(Vector2(x, bar_h - 1.5), Vector2(x, bar_h - 1.5 - tick_h), tcol, 1.8 if is_major else 1.2)
			if is_card and font != null:
				var lbl: String = CARDINALS[deg_i]
				var fsz := 14 if is_major else 12
				draw_string_outline(font, Vector2(x - 14.0, 16.0), lbl, HORIZONTAL_ALIGNMENT_CENTER, 28.0, fsz, 3, Color(0.06, 0.08, 0.07, 0.98 * edge_fade))
				draw_string(font, Vector2(x - 14.0, 16.0), lbl, HORIZONTAL_ALIGNMENT_CENTER, 28.0, fsz, tcol)

		# Round 76: Combat-Only Compass — Strictly 6 Core Signal Types (Storm, Forges, Pings, Partner, Active Boss/Drop, Threat)!
		if is_instance_valid(player_ref) and world_ref != null:
			var p_pos := player_ref.global_position
			var cy := bar_h - 8.0
			# 1. Storm Safe-Zone Bearing (shown when outside next safe circle)
			if "storm_zone" in world_ref and world_ref.storm_zone != null and GameConfig.match_pace != "explore":
				var sz_c: StormZone = world_ref.storm_zone
				var p_xz := Vector2(p_pos.x, p_pos.z)
				if p_xz.distance_to(sz_c.next_center) > sz_c.next_radius:
					var safe_target := Vector3(sz_c.next_center.x, p_pos.y, sz_c.next_center.y)
					var sb := _bearing_deg(p_pos, safe_target)
					var sdiff := clampf(wrapf(sb - heading_deg, -180.0, 180.0), -half_fov, half_fov)
					var smx := mid_x + sdiff * px_per_deg
					draw_arc(Vector2(smx, cy), 4.6, 0.0, TAU, 14, Color(0.95, 0.96, 1.0, 0.95), 1.8)
					draw_circle(Vector2(smx, cy), 2.0, Color(0.76, 0.56, 1.0, 0.98))
			# 2. Town Forges (active forging or nearest <= 165m)
			if world_ref.world_builder != null:
				for f in world_ref.world_builder.forges:
					if is_instance_valid(f):
						var dist := p_pos.distance_to(f.global_position)
						if not f.is_forging and dist > 165.0:
							continue
						var b := _bearing_deg(p_pos, f.global_position)
						var diff := wrapf(b - heading_deg, -180.0, 180.0)
						if absf(diff) <= half_fov:
							var mx := mid_x + diff * px_per_deg
							var fcol := Color(0.96, 0.46, 0.16, 0.96) if f.is_forging else Color(0.851, 0.620, 0.196, 0.86)
							draw_circle(Vector2(mx, cy), 3.8 if f.is_forging else 2.6, fcol)
			# 3. Active Team Pings ([G] Smart Tactical Pings)
			if "active_pings" in world_ref:
				for p_entry in world_ref.active_pings:
					var bp: Vector3 = p_entry["pos"]
					var pcol: Color = p_entry.get("color", Color(0.42, 0.94, 1.0))
					var b := _bearing_deg(p_pos, bp)
					var diff := clampf(wrapf(b - heading_deg, -180.0, 180.0), -half_fov, half_fov)
					var mx := mid_x + diff * px_per_deg
					var pts := PackedVector2Array([
						Vector2(mx, cy - 5.0), Vector2(mx + 4.4, cy),
						Vector2(mx, cy + 5.0), Vector2(mx - 4.4, cy)
					])
					draw_colored_polygon(pts, pcol)
			# 4. Alive Duo Partner
			if world_ref.has_method("get_partner_combatant"):
				var partner: Combatant = world_ref.call("get_partner_combatant")
				if is_instance_valid(partner) and partner.life_state != Combatant.LifeState.ELIMINATED:
					var b := _bearing_deg(p_pos, partner.global_position)
					var diff := clampf(wrapf(b - heading_deg, -180.0, 180.0), -half_fov, half_fov)
					var mx := mid_x + diff * px_per_deg
					var pcol := Color(0.95, 0.65, 0.22) if partner.life_state == Combatant.LifeState.CHICKEN else Color(0.42, 0.88, 1.0)
					draw_circle(Vector2(mx, cy), 4.0, pcol)
			# 5. Active Boss (nearest alive within 240m) & Active Supply Drops / Airship Crates / Vault
			var best_boss_pos: Vector3 = Vector3.ZERO
			var best_boss_d2: float = 240.0 * 240.0
			var best_boss_col: Color = Color(0.84, 0.42, 0.98, 0.96)
			for b_pair in [
				["world_boss", Color(0.84, 0.42, 0.98, 0.96)],
				["world_boss_2", Color(0.36, 0.96, 0.78, 0.96)],
				["world_boss_magma", Color(1.0, 0.58, 0.16, 0.98)],
				["world_boss_frost_wyrm", Color(0.34, 0.92, 1.0, 0.99)],
				["world_boss_sun_sphinx", Color(1.0, 0.80, 0.24, 0.99)],
				["dynamic_phase3_boss", Color(1.0, 0.38, 0.30, 0.99)]
			]:
				var bk: String = String(b_pair[0])
				if bk in world_ref:
					var bnd: Variant = world_ref.get(bk)
					if bnd is Node3D and is_instance_valid(bnd) and bool(bnd.get("is_alive")):
						var bd2: float = p_pos.distance_squared_to((bnd as Node3D).global_position)
						if bd2 < best_boss_d2:
							best_boss_d2 = bd2
							best_boss_pos = (bnd as Node3D).global_position
							best_boss_col = b_pair[1] as Color
			if best_boss_d2 < 240.0 * 240.0:
				var wb_b := _bearing_deg(p_pos, best_boss_pos)
				var wb_diff := clampf(wrapf(wb_b - heading_deg, -180.0, 180.0), -half_fov, half_fov)
				var bmx := mid_x + wb_diff * px_per_deg
				draw_colored_polygon(PackedVector2Array([Vector2(bmx, cy - 5.2), Vector2(bmx + 4.6, cy), Vector2(bmx, cy + 5.2), Vector2(bmx - 4.6, cy)]), best_boss_col)
			if "supply_drops" in world_ref:
				for ch in world_ref.supply_drops:
					if is_instance_valid(ch) and not ch.is_opened:
						var b := _bearing_deg(p_pos, ch.global_position)
						var diff := clampf(wrapf(b - heading_deg, -180.0, 180.0), -half_fov, half_fov)
						var mx := mid_x + diff * px_per_deg
						draw_colored_polygon(PackedVector2Array([Vector2(mx, cy - 5.5), Vector2(mx + 4.8, cy), Vector2(mx, cy + 5.5), Vector2(mx - 4.8, cy)]), Color(1.0, 0.86, 0.28))
			for ac_c in MapCartography.gather_airship_crates(world_ref):
				var acp_c: Vector3 = ac_c["pos"]
				var ac_b := _bearing_deg(p_pos, acp_c)
				var ac_diff := clampf(wrapf(ac_b - heading_deg, -180.0, 180.0), -half_fov, half_fov)
				var cmx := mid_x + ac_diff * px_per_deg
				draw_rect(Rect2(cmx - 3.6, cy - 3.6, 7.2, 7.2), Color(1.0, 0.84, 0.24, 0.98))
			# 6. Combat Threats (Scout Flare / Sky Lantern revealed enemies & Active Bounty Target)
			for fl_enemy in MapCartography.gather_scout_flare_enemies(world_ref, player_ref, 55.0):
				var fb := _bearing_deg(p_pos, fl_enemy.global_position)
				var fdiff := clampf(wrapf(fb - heading_deg, -180.0, 180.0), -half_fov, half_fov)
				var fmx := mid_x + fdiff * px_per_deg
				draw_colored_polygon(PackedVector2Array([Vector2(fmx, cy - 5.2), Vector2(fmx + 4.2, cy + 3.2), Vector2(fmx - 4.2, cy + 3.2)]), Color(0.98, 0.26, 0.22, 0.98))
			for sl_enemy in MapCartography.gather_sky_lantern_revealed_enemies(world_ref, player_ref):
				var slb := _bearing_deg(p_pos, sl_enemy.global_position)
				var sldiff := clampf(wrapf(slb - heading_deg, -180.0, 180.0), -half_fov, half_fov)
				var slmx := mid_x + sldiff * px_per_deg
				MapCartography.draw_sky_lantern_revealed_enemy(self, Vector2(slmx, cy), 0.72, font, "")
			var b_cmp := MapCartography.get_active_bounty_info(world_ref, player_ref)
			if not b_cmp.is_empty() and b_cmp.has("target_pos") and b_cmp["target_pos"] is Vector3:
				var bp_c: Vector3 = b_cmp["target_pos"]
				var bb := _bearing_deg(p_pos, bp_c)
				var bdiff := clampf(wrapf(bb - heading_deg, -180.0, 180.0), -half_fov, half_fov)
				var bmx_c := mid_x + bdiff * px_per_deg
				var bpulse_c := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
				draw_arc(Vector2(bmx_c, cy), 5.6 + bpulse_c * 2.2, 0.0, TAU, 16, Color(1.0, 0.84, 0.28, 0.95), 1.7)
				draw_arc(Vector2(bmx_c, cy), 3.6, 0.0, TAU, 14, Color(0.98, 0.24, 0.20, 0.99), 1.8)
				draw_circle(Vector2(bmx_c, cy), 1.8, Color(1.0, 0.92, 0.42, 0.99))

		var tri := PackedVector2Array([
			Vector2(mid_x, bar_h + 1.0), Vector2(mid_x - 4.5, bar_h - 5.0), Vector2(mid_x + 4.5, bar_h - 5.0)
		])
		draw_colored_polygon(tri, Color(0.95, 0.82, 0.36))
		var pill_rect := Rect2(mid_x - 25.0, bar_h + 2.0, 50.0, 17.0)
		draw_rect(pill_rect, Color(0.110, 0.145, 0.129, 0.90))
		draw_rect(pill_rect, Color(0.788, 0.592, 0.275, 0.85), false, 1.2)
		if font != null:
			var deg_str := "%03d°" % (int(round(heading_deg)) % 360)
			draw_string_outline(font, Vector2(mid_x - 24.0, bar_h + 14.5), deg_str, HORIZONTAL_ALIGNMENT_CENTER, 48.0, 11, 2, ol_col)
			draw_string(font, Vector2(mid_x - 24.0, bar_h + 14.5), deg_str, HORIZONTAL_ALIGNMENT_CENTER, 48.0, 11, Color(0.980, 0.953, 0.890, 0.98))


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_build_hud()
	_apply_core_ui_language()
	_minimal_ctrl = HudMinimalModeController.new(self)  # Minimal HUD mode (GameConfig.hud_minimal)
	add_child(_minimal_ctrl); _minimal_ctrl.setup()
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_on_gameplay_settings_changed")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)


func _apply_outline(lbl: Label, outline_sz: int = 3, outline_col: Color = GhibliUI.OUTLINE_DARK) -> void:
	lbl.add_theme_color_override("font_outline_color", outline_col)
	lbl.add_theme_constant_override("outline_size", outline_sz)
	lbl.add_theme_color_override("font_shadow_color", Color(0.06, 0.08, 0.07, 0.55))
	lbl.add_theme_constant_override("shadow_offset_x", 0)
	lbl.add_theme_constant_override("shadow_offset_y", 1)


func _make_glass_style(bg: Color, border: Color, corner: int = 8, border_left: int = 2, border_other: int = 1, pad_h: int = 10, pad_v: int = 6) -> StyleBoxFlat:
	return GhibliUI.make_slate_style(bg, border, corner, border_left, border_other, pad_h, pad_v)


func _make_panel_style(bg: Color, border: Color) -> StyleBoxFlat:
	return GhibliUI.make_parchment_style(border, 12, 16, 14, bg, 2)


func _build_hud() -> void:
	# 1. Consolidated Top-Left Match Telemetry Stack (Compact width <= 278px, zero center overlap at 1280x720!)
	var top_left := VBoxContainer.new()
	_top_left_dock = top_left
	top_left.position = Vector2(14, 12)
	top_left.custom_minimum_size = Vector2(268, 0)
	top_left.add_theme_constant_override("separation", 5)
	top_left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top_left)

	var pill_row := HBoxContainer.new()
	pill_row.add_theme_constant_override("separation", 6)
	pill_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(pill_row)

	var stat_pill := PanelContainer.new()
	stat_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 3, 1, 10, 5))
	stat_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill_row.add_child(stat_pill)
	_alive_lbl = Label.new()
	_alive_lbl.text = "👑 13  |  ⚔️ 0"
	_alive_lbl.add_theme_font_size_override("font_size", 14)
	_alive_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	_apply_outline(_alive_lbl, 3)
	stat_pill.add_child(_alive_lbl)

	var zone_pill := PanelContainer.new()
	_zone_pill_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SKY_CERULEAN, 8, 3, 1, 10, 5)
	zone_pill.add_theme_stylebox_override("panel", _zone_pill_style)
	zone_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pill_row.add_child(zone_pill)
	_zone_lbl = Label.new()
	_zone_lbl.text = I18nWorldStrings.initial_hud_label("zone_init", GameConfig.ui_language == "en")
	_zone_lbl.add_theme_font_size_override("font_size", 13)
	_zone_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_zone_lbl, 3)
	zone_pill.add_child(_zone_lbl)

	# Round 69: Explore / Practice Sandbox Control Dock (compact <= 286px, collapsible, 0 overlap at 1280x720 & 1920x1080!)
	_sandbox_panel = PanelContainer.new()
	_sandbox_panel.name = "PracticeSandboxPanel"
	_sandbox_panel.custom_minimum_size = Vector2(268, 0)
	_sandbox_panel.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_sandbox_style = GhibliUI.make_slate_style(Color(0.105, 0.145, 0.132, 0.94), GhibliUI.BRASS, 9, 3, 1, 7, 5)
	_sandbox_panel.add_theme_stylebox_override("panel", _sandbox_style)
	_sandbox_panel.visible = false
	_sandbox_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	top_left.add_child(_sandbox_panel)

	var sb_root := VBoxContainer.new()
	sb_root.add_theme_constant_override("separation", 4)
	sb_root.mouse_filter = Control.MOUSE_FILTER_PASS
	_sandbox_panel.add_child(sb_root)

	var sb_hdr := HBoxContainer.new()
	sb_hdr.add_theme_constant_override("separation", 4)
	sb_hdr.mouse_filter = Control.MOUSE_FILTER_PASS
	sb_root.add_child(sb_hdr)

	_sandbox_hdr_lbl = Label.new()
	_sandbox_hdr_lbl.name = "SandboxHeaderLabel"
	_sandbox_hdr_lbl.text = GameConfig.tr_ui("hud_sandbox_hdr", "🛠️ สนามซ้อม (Alt+คลิก)")
	_sandbox_hdr_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sandbox_hdr_lbl.clip_text = true
	_sandbox_hdr_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_sandbox_hdr_lbl.add_theme_font_size_override("font_size", 12)
	_sandbox_hdr_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	_apply_outline(_sandbox_hdr_lbl, 2)
	sb_hdr.add_child(_sandbox_hdr_lbl)

	_sandbox_collapse_btn = Button.new()
	_sandbox_collapse_btn.name = "SandboxCollapseBtn"
	_sandbox_collapse_btn.text = "[−]"
	_sandbox_collapse_btn.custom_minimum_size = Vector2(28, 20)
	_sandbox_collapse_btn.focus_mode = Control.FOCUS_NONE
	_sandbox_collapse_btn.tooltip_text = GameConfig.tr_keyed("Collapse / Expand Sandbox Panel", "ย่อ/ขยายแผง Sandbox")
	_sandbox_collapse_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_sandbox_collapse_btn, "slate", 5, 4, 1)
	_sandbox_collapse_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		set_sandbox_panel_collapsed(not _sandbox_collapsed)
	)
	sb_hdr.add_child(_sandbox_collapse_btn)

	_sandbox_body = VBoxContainer.new()
	_sandbox_body.name = "SandboxBody"
	_sandbox_body.add_theme_constant_override("separation", 3)
	_sandbox_body.mouse_filter = Control.MOUSE_FILTER_PASS
	sb_root.add_child(_sandbox_body)

	var sb_row1 := HBoxContainer.new()
	sb_row1.add_theme_constant_override("separation", 3)
	sb_row1.mouse_filter = Control.MOUSE_FILTER_PASS
	_sandbox_body.add_child(sb_row1)
	_sandbox_class_btns.clear()
	for cls_spec in [
		{"id": "warrior", "label": "⚔️ WAR"},
		{"id": "mage", "label": "✨ MAG"},
		{"id": "hunter", "label": "🏹 HNT"},
		{"id": "assassin", "label": "🗡️ ASN"},
	]:
		var cid_s: String = String(cls_spec["id"])
		var cbtn := _make_sandbox_btn(String(cls_spec["label"]), 12, 3, 2)
		cbtn.name = "SandboxClassBtn_%s" % cid_s
		cbtn.tooltip_text = GameConfig.tr_keyed("Switch class to %s immediately", "สลับคลาสเป็น %s ทันที") % cid_s.capitalize()
		cbtn.pressed.connect(func():
			AudioManager.play_sfx("sandbox_tool_click", -5.5)
			if _world != null and _world.has_method("sandbox_switch_player_class"):
				_world.call("sandbox_switch_player_class", cid_s)
			if is_instance_valid(_player):
				refresh_player_stats(_player)
			_update_practice_sandbox_panel()
			refresh_world_status()
		)
		sb_row1.add_child(cbtn)
		_sandbox_class_btns[cid_s] = cbtn

	var sb_row2 := HBoxContainer.new()
	sb_row2.add_theme_constant_override("separation", 4)
	sb_row2.mouse_filter = Control.MOUSE_FILTER_PASS
	_sandbox_body.add_child(sb_row2)

	_sandbox_tier_btn = _make_sandbox_btn(GameConfig.tr_keyed("⭐ Weapon Tier", "⭐ ระดับอาวุธ"), 12, 5, 2)
	_sandbox_tier_btn.name = "SandboxWeaponTierBtn"
	_sandbox_tier_btn.tooltip_text = GameConfig.tr_keyed("Cycle weapon tier: Common → Rare → Epic → Legendary → ★ Starforged", "วนระดับอาวุธ Common → Rare → Epic → Legendary → ★ Starforged")
	_sandbox_tier_btn.pressed.connect(func():
		AudioManager.play_sfx("sandbox_tool_click", -5.5)
		if _world != null and _world.has_method("sandbox_cycle_player_weapon_tier"):
			_world.call("sandbox_cycle_player_weapon_tier")
		if is_instance_valid(_player):
			refresh_player_stats(_player)
		_update_practice_sandbox_panel()
	)
	sb_row2.add_child(_sandbox_tier_btn)

	_sandbox_refill_btn = _make_sandbox_btn(GameConfig.tr_keyed("⚡ Full Power", "⚡ เต็มพลัง"), 12, 5, 2)
	_sandbox_refill_btn.name = "SandboxRefillBtn"
	_sandbox_refill_btn.tooltip_text = GameConfig.tr_keyed("Refill HP / Armor / 100% Overcharge + Reset Cooldowns + Shards!", "เติม HP / เกราะ / Overcharge 100% + รีเซ็ตคูลดาวน์ + Shards!")
	_sandbox_refill_btn.pressed.connect(func():
		AudioManager.play_sfx("sandbox_tool_click", -5.5)
		if _world != null and _world.has_method("sandbox_refill_power"):
			_world.call("sandbox_refill_power")
		if is_instance_valid(_player):
			refresh_player_stats(_player)
		_update_practice_sandbox_panel()
	)
	sb_row2.add_child(_sandbox_refill_btn)
	_sandbox_mutator_btn = _make_sandbox_btn(GameConfig.tr_keyed("✨ Rules", "✨ กฎพิเศษ"), 12, 4, 2)
	_sandbox_mutator_btn.name = "SandboxMutatorBtn"
	_sandbox_mutator_btn.tooltip_text = GameConfig.tr_keyed("Cycle Realm Rules live (Sky-Leap, Turbo Forge, Blizzard...)", "สลับกฎพิเศษ Realm Rules สดทันที (ลอยฟ้า, หลอมสปีด, พายุหิมะ...)")
	_sandbox_mutator_btn.pressed.connect(func(): _res_c().sandbox_cycle_realm_mutator())
	sb_row2.add_child(_sandbox_mutator_btn)

	var sb_row3 := HBoxContainer.new()
	sb_row3.add_theme_constant_override("separation", 3)
	sb_row3.mouse_filter = Control.MOUSE_FILTER_PASS
	_sandbox_body.add_child(sb_row3)

	_sandbox_tod_btn = _make_sandbox_btn(GameConfig.tr_keyed("🌤️ Time", "🌤️ แสงเวลา"), 12, 3, 2)
	_sandbox_tod_btn.name = "SandboxTimeOfDayBtn"
	_sandbox_tod_btn.tooltip_text = GameConfig.tr_keyed("Cycle time of day: Morning → Sunset → Twilight", "สลับเวลา เช้า → เย็น → ค่ำ แบบเรียลไทม์")
	_sandbox_tod_btn.pressed.connect(func():
		AudioManager.play_sfx("sandbox_tool_click", -5.5)
		if _world != null and _world.has_method("sandbox_cycle_time_of_day"):
			_world.call("sandbox_cycle_time_of_day")
		_update_practice_sandbox_panel()
	)
	sb_row3.add_child(_sandbox_tod_btn)

	_sandbox_weather_btn = _make_sandbox_btn(GameConfig.tr_keyed("🌦️ Weather", "🌦️ อากาศ"), 12, 3, 2)
	_sandbox_weather_btn.name = "SandboxWeatherBtn"
	_sandbox_weather_btn.tooltip_text = GameConfig.tr_keyed("Cycle weather & test Weather-Elemental Synergy", "สลับสภาพอากาศ & ทดสอบ Weather-Elemental Synergy")
	_sandbox_weather_btn.pressed.connect(func():
		AudioManager.play_sfx("sandbox_tool_click", -5.5)
		if _world != null and _world.has_method("sandbox_cycle_weather"):
			_world.call("sandbox_cycle_weather")
		_update_weather_status_pill()
		refresh_world_status()
		_update_practice_sandbox_panel()
	)
	sb_row3.add_child(_sandbox_weather_btn)

	_sandbox_bot_btn = _make_sandbox_btn(GameConfig.tr_keyed("🤖 Spar Bot", "🤖 บอทซ้อม"), 12, 3, 2)
	_sandbox_bot_btn.name = "SandboxSparringBotBtn"
	_sandbox_bot_btn.tooltip_text = GameConfig.tr_keyed("Spawn / Dismiss Sparring Bot (Test elemental combos & dodges)", "เสก / เก็บอัศวินบอทซ้อมมือ (ทดสอบคอมโบธาตุ & หลบพริ้ว)")
	_sandbox_bot_btn.pressed.connect(func():
		AudioManager.play_sfx("sandbox_tool_click", -5.5)
		if _world != null and _world.has_method("sandbox_toggle_sparring_bot"):
			var s_res: Variant = _world.call("sandbox_toggle_sparring_bot")
			if s_res is Dictionary:
				_sandbox_sparring_active = bool((s_res as Dictionary).get("active", false))
		_update_practice_sandbox_panel()
		refresh_world_status()
	)
	sb_row3.add_child(_sandbox_bot_btn)

	_supply_pill = PanelContainer.new()
	_supply_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.HONEY_GOLD, 8, 3, 1, 10, 4))
	_supply_pill.visible = false
	_supply_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_supply_pill)
	_supply_lbl = Label.new()
	_supply_lbl.text = ""
	_supply_lbl.add_theme_font_size_override("font_size", 12)
	_supply_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.48))
	_apply_outline(_supply_lbl, 3)
	_supply_lbl.visible = false
	_supply_pill.add_child(_supply_lbl)

	_event_pill = PanelContainer.new()
	_event_pill.name = "RealmEventPill"
	_event_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SKY_CERULEAN, 8, 3, 1, 10, 4))
	_event_pill.visible = false
	_event_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_event_pill)
	_event_lbl = Label.new()
	_event_lbl.text = ""
	_event_lbl.add_theme_font_size_override("font_size", 12)
	_event_lbl.add_theme_color_override("font_color", Color(0.68, 0.94, 1.0))
	_apply_outline(_event_lbl, 3)
	_event_pill.add_child(_event_lbl)

	_weather_pill = PanelContainer.new()
	_weather_pill.name = "WeatherEventBanner"
	_weather_pill_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, Color(1.0, 0.68, 0.82), 8, 3, 1, 10, 4)
	_weather_pill.add_theme_stylebox_override("panel", _weather_pill_style)
	_weather_pill.visible = false
	_weather_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_weather_pill)
	_weather_lbl = Label.new()
	_weather_lbl.text = ""
	_weather_lbl.add_theme_font_size_override("font_size", 12)
	_weather_lbl.add_theme_color_override("font_color", Color(1.0, 0.84, 0.92))
	_apply_outline(_weather_lbl, 3)
	_weather_pill.add_child(_weather_lbl)

	_scroll_pill = PanelContainer.new()
	_scroll_pill.name = "ActiveScrollBadge"
	_scroll_pill_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, Color(1.0, 0.78, 0.34), 8, 3, 1, 10, 4)
	_scroll_pill.add_theme_stylebox_override("panel", _scroll_pill_style)
	_scroll_pill.visible = false
	_scroll_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	top_left.add_child(_scroll_pill)
	_scroll_lbl = Label.new()
	_scroll_lbl.text = ""
	_scroll_lbl.add_theme_font_size_override("font_size", 12)
	_scroll_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.64))
	_apply_outline(_scroll_lbl, 3)
	_scroll_pill.add_child(_scroll_lbl)

	_contract_pill = PanelContainer.new()
	_contract_pill.name = "RoyalContractPill"
	_contract_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.BRASS, 8, 3, 1, 10, 4))
	_contract_pill.visible = false
	_contract_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_contract_pill)
	_contract_lbl = Label.new()
	_contract_lbl.text = ""
	_contract_lbl.add_theme_font_size_override("font_size", 12)
	_contract_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	_apply_outline(_contract_lbl, 3)
	_contract_pill.add_child(_contract_lbl)

	# Round 55: Active Bounty Contract Tracker Pill (compact Top-Left card, visible only while a Bounty Contract is active!)
	_bounty_tracker_panel = PanelContainer.new()
	_bounty_tracker_panel.name = "BountyTrackerPanel"
	_bounty_tracker_style = GhibliUI.make_slate_style(Color(0.165, 0.092, 0.092, 0.94), Color(1.0, 0.78, 0.28), 8, 4, 1, 10, 5)
	_bounty_tracker_panel.add_theme_stylebox_override("panel", _bounty_tracker_style)
	_bounty_tracker_panel.visible = false
	_bounty_tracker_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_bounty_tracker_panel)
	_bounty_tracker_lbl = Label.new()
	_bounty_tracker_lbl.name = "BountyTrackerLabel"
	_bounty_tracker_lbl.text = ""
	_bounty_tracker_lbl.add_theme_font_size_override("font_size", 12)
	_bounty_tracker_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.58))
	_apply_outline(_bounty_tracker_lbl, 3)
	_bounty_tracker_panel.add_child(_bounty_tracker_lbl)

	_forge_prog_pill = PanelContainer.new()
	_forge_prog_pill.name = "ForgeProgressPill"
	_forge_prog_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.TERRACOTTA, 8, 3, 1, 10, 5))
	_forge_prog_pill.visible = false
	_forge_prog_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_forge_prog_pill)
	var fp_vb := VBoxContainer.new()
	fp_vb.add_theme_constant_override("separation", 3)
	fp_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_forge_prog_pill.add_child(fp_vb)
	_forge_prog_lbl = Label.new()
	_forge_prog_lbl.text = GameConfig.tr_keyed("🔥 Forging...", "🔥 กำลังหลอม...")
	_forge_prog_lbl.add_theme_font_size_override("font_size", 12)
	_forge_prog_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.46))
	_apply_outline(_forge_prog_lbl, 2)
	fp_vb.add_child(_forge_prog_lbl)
	_forge_prog_bar = _make_bar(GhibliUI.HONEY_GOLD, 196, 6)
	_forge_prog_bar.max_value = 1.0
	fp_vb.add_child(_forge_prog_bar)

	# Round 54 Live Cozy Tour Training DPS Meter (tucked cleanly in Top-Left stack, hidden during normal combat, auto-fades after 6s idle!)
	_training_dps_panel = PanelContainer.new()
	_training_dps_panel.name = "TrainingDpsPanel"
	_training_dps_panel.custom_minimum_size = Vector2(264, 0)
	_training_dps_style = GhibliUI.make_slate_style(Color(0.105, 0.142, 0.132, 0.94), GhibliUI.HONEY_GOLD, 9, 3, 1, 10, 6)
	_training_dps_panel.add_theme_stylebox_override("panel", _training_dps_style)
	_training_dps_panel.visible = false
	_training_dps_panel.modulate.a = 0.0
	_training_dps_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_training_dps_panel)
	var td_vb := VBoxContainer.new()
	td_vb.add_theme_constant_override("separation", 3)
	td_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_training_dps_panel.add_child(td_vb)
	_training_dps_title_lbl = Label.new()
	_training_dps_title_lbl.name = "TrainingDpsTitleLabel"
	_training_dps_title_lbl.text = GameConfig.tr_keyed("🎯 Practice Range (Training DPS)", "🎯 สนามซ้อมยิง (Training DPS)")
	_training_dps_title_lbl.add_theme_font_size_override("font_size", 12)
	_training_dps_title_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.52))
	_apply_outline(_training_dps_title_lbl, 2)
	td_vb.add_child(_training_dps_title_lbl)
	var td_mid := HBoxContainer.new()
	td_mid.add_theme_constant_override("separation", 8)
	td_mid.alignment = BoxContainer.ALIGNMENT_BEGIN
	td_mid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	td_vb.add_child(td_mid)
	_training_dps_val_lbl = Label.new()
	_training_dps_val_lbl.name = "TrainingDpsValueLabel"
	_training_dps_val_lbl.text = "0 DPS"
	_training_dps_val_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_training_dps_val_lbl.add_theme_font_size_override("font_size", 19)
	_training_dps_val_lbl.add_theme_color_override("font_color", Color(1.0, 0.96, 0.72))
	_apply_outline(_training_dps_val_lbl, 3)
	td_mid.add_child(_training_dps_val_lbl)
	_training_dps_badge_pill = PanelContainer.new()
	_training_dps_badge_pill.name = "TrainingDpsBadgePill"
	_training_dps_badge_style = GhibliUI.make_slate_style(Color(0.14, 0.18, 0.16, 0.96), GhibliUI.SAGE_EMERALD, 6, 1, 1, 7, 2)
	_training_dps_badge_pill.add_theme_stylebox_override("panel", _training_dps_badge_style)
	_training_dps_badge_pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_training_dps_badge_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	td_mid.add_child(_training_dps_badge_pill)
	_training_dps_badge_lbl = Label.new()
	_training_dps_badge_lbl.name = "TrainingDpsBadgeLabel"
	_training_dps_badge_lbl.text = "🎯 HIT"
	_training_dps_badge_lbl.add_theme_font_size_override("font_size", 12)
	_training_dps_badge_lbl.add_theme_color_override("font_color", Color(0.64, 0.98, 0.84))
	_apply_outline(_training_dps_badge_lbl, 2)
	_training_dps_badge_pill.add_child(_training_dps_badge_lbl)
	_training_dps_last_lbl = Label.new()
	_training_dps_last_lbl.name = "TrainingDpsLastHitLabel"
	_training_dps_last_lbl.text = GameConfig.tr_keyed("Last Hit: 0", "นัดล่าสุด: 0")
	_training_dps_last_lbl.add_theme_font_size_override("font_size", 12)
	_training_dps_last_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_training_dps_last_lbl, 2)
	td_vb.add_child(_training_dps_last_lbl)

	# Round 76: Event-Driven 5-Step Onboarding Checklist (shown on career_matches == 0, NEVER auto-fades at 18s!)
	_first_match_guide_panel = PanelContainer.new()
	_first_match_guide_panel.name = "FirstMatchGuidePanel"
	_first_match_guide_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.115, 0.155, 0.140, 0.94), GhibliUI.HONEY_GOLD, 9, 3, 1, 10, 6))
	_first_match_guide_panel.visible = is_onboarding_mode_eligible()
	_first_match_guide_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_left.add_child(_first_match_guide_panel)
	var fmg_vb := VBoxContainer.new()
	fmg_vb.add_theme_constant_override("separation", 2)
	fmg_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_first_match_guide_panel.add_child(fmg_vb)
	_onboarding_hdr_lbl = Label.new()
	_onboarding_hdr_lbl.name = "OnboardingHeaderLabel"
	_onboarding_hdr_lbl.add_theme_font_size_override("font_size", 12)
	_onboarding_hdr_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.48))
	_apply_outline(_onboarding_hdr_lbl, 2)
	fmg_vb.add_child(_onboarding_hdr_lbl)
	_onboarding_step_lbl = Label.new()
	_onboarding_step_lbl.name = "OnboardingStepLabel"
	_onboarding_step_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_onboarding_step_lbl.add_theme_font_size_override("font_size", 12)
	_onboarding_step_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_onboarding_step_lbl, 2)
	fmg_vb.add_child(_onboarding_step_lbl)
	_refresh_onboarding_checklist()

	# 2. Top-Right Dock (Minimap -> Partner Status -> Kill Feed stacked cleanly with zero collisions!)
	var top_right := VBoxContainer.new()
	_top_right_dock = top_right
	top_right.name = "TopRightDock"
	top_right.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	top_right.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	top_right.offset_left = -222
	top_right.offset_top = 12
	top_right.offset_right = -14
	top_right.offset_bottom = 560
	top_right.add_theme_constant_override("separation", 6)
	top_right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(top_right)

	var mm_wrap := HBoxContainer.new()
	mm_wrap.alignment = BoxContainer.ALIGNMENT_END
	mm_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_right.add_child(mm_wrap)
	_minimap = MinimapView.new()
	_minimap.custom_minimum_size = Vector2(204, 204)
	_minimap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mm_wrap.add_child(_minimap)

	_partner_panel = PanelContainer.new()
	_partner_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SKY_CERULEAN, 8, 3, 1, 10, 6))
	_partner_panel.visible = false
	_partner_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_right.add_child(_partner_panel)

	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 3)
	pv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_partner_panel.add_child(pv)
	_partner_lbl = Label.new()
	_partner_lbl.text = GameConfig.tr_keyed("Partner: ...", "คู่หู: ...")
	_partner_lbl.add_theme_font_size_override("font_size", 13)
	_partner_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_partner_lbl, 3)
	pv.add_child(_partner_lbl)
	_partner_arm = _make_bar(GhibliUI.SKY_CERULEAN, 184, 7)
	_partner_hp = _make_bar(GhibliUI.SAGE_EMERALD, 184, 9)
	pv.add_child(_partner_arm)
	pv.add_child(_partner_hp)
	_partner_potion_lbl = Label.new()
	_partner_potion_lbl.name = "PartnerPotionReadyLabel"
	_partner_potion_lbl.text = GameConfig.tr_keyed("🧪 Emergency Pot [{ping}]: Ready!", "🧪 ยาฉุกเฉิน [{ping}]: พร้อมช่วย!")
	_partner_potion_lbl.add_theme_font_size_override("font_size", 12)
	_partner_potion_lbl.add_theme_color_override("font_color", Color(0.56, 0.98, 0.72))
	_apply_outline(_partner_potion_lbl, 2)
	pv.add_child(_partner_potion_lbl)
	_partner_status_icons_lbl = Label.new()
	_partner_status_icons_lbl.name = "PartnerStatusIconsLabel"
	_partner_status_icons_lbl.text = GameConfig.tr_keyed("⚡0%  •  🧪Ready  •  🔥0/50", "⚡0%  •  🧪พร้อม  •  🔥0/50")
	_partner_status_icons_lbl.add_theme_font_size_override("font_size", 12)
	_partner_status_icons_lbl.add_theme_color_override("font_color", Color(0.92, 0.95, 1.0))
	_apply_outline(_partner_status_icons_lbl, 2)
	pv.add_child(_partner_status_icons_lbl)

	_feed_vbox = VBoxContainer.new()
	_feed_vbox.add_theme_constant_override("separation", 4)
	_feed_vbox.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_right.add_child(_feed_vbox)

	# Crosshair & Damage Overlay
	_crosshair = Control.new()
	_crosshair.name = "Crosshair"
	_crosshair.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_crosshair.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_crosshair.draw.connect(_draw_crosshair)
	add_child(_crosshair)

	_damage_overlay = Control.new()
	_damage_overlay.name = "DamageOverlay"
	_damage_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_damage_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_damage_overlay.draw.connect(_draw_damage_overlay)
	add_child(_damage_overlay)

	# 3. Top-Center Compass & Banners (440px wide -> 420..860 at 1280px, clean gap from both corners!)
	_compass = CompassView.new()
	_compass.name = "TopCompassBar"
	_compass.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_compass.offset_left = -220
	_compass.offset_top = 8
	_compass.offset_right = 220
	_compass.offset_bottom = 58
	_compass.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_compass)

	# 3b. Round 53 Sleek Live Weather Pill (tucked cleanly between Top Compass & Minimap — zero overlap at 1280x720 & 1920x1080!)
	_weather_status_wrap = HBoxContainer.new()
	_weather_status_wrap.name = "WeatherStatusDock"
	_weather_status_wrap.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_weather_status_wrap.offset_left = -414
	_weather_status_wrap.offset_top = 12
	_weather_status_wrap.offset_right = -230
	_weather_status_wrap.offset_bottom = 44
	_weather_status_wrap.alignment = BoxContainer.ALIGNMENT_END
	_weather_status_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_weather_status_wrap)
	_weather_status_pill = PanelContainer.new()
	_weather_status_pill.name = "WeatherStatusPill"
	_weather_status_pill.size_flags_horizontal = Control.SIZE_SHRINK_END
	_weather_status_pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_weather_status_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 3, 1, 8, 4)
	_weather_status_pill.add_theme_stylebox_override("panel", _weather_status_style)
	_weather_status_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_weather_status_wrap.add_child(_weather_status_pill)
	_weather_status_lbl = Label.new()
	_weather_status_lbl.name = "WeatherStatusLabel"
	_weather_status_lbl.text = I18nWorldStrings.initial_hud_label("weather_clear", GameConfig.ui_language == "en")
	_weather_status_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_weather_status_lbl.add_theme_font_size_override("font_size", 12)
	_weather_status_lbl.add_theme_color_override("font_color", Color(0.99, 0.96, 0.84))
	_apply_outline(_weather_status_lbl, 2)
	_weather_status_pill.add_child(_weather_status_lbl)

	var top_center := VBoxContainer.new()
	top_center.name = "TopCenterStack"
	top_center.set_anchors_preset(Control.PRESET_CENTER_TOP)
	top_center.offset_left = -240
	top_center.offset_top = 64
	top_center.offset_right = 240
	top_center.offset_bottom = 188
	top_center.add_theme_constant_override("separation", 6)
	top_center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top_center_box = top_center
	add_child(top_center)

	# Round 69: 1v1 Duel Live Scoreboard Pill (compact brass/crimson pill at top of TopCenterStack, mutually aware of TargetPreviewPanel/SafeZoneGuidePanel!)
	_duel_scoreboard_panel = PanelContainer.new()
	_duel_scoreboard_panel.name = "DuelScoreboardPanel"
	_duel_scoreboard_panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_duel_scoreboard_style = GhibliUI.make_slate_style(Color(0.195, 0.085, 0.098, 0.94), GhibliUI.BRASS, 9, 3, 1, 12, 4)
	_duel_scoreboard_panel.add_theme_stylebox_override("panel", _duel_scoreboard_style)
	_duel_scoreboard_panel.visible = false
	_duel_scoreboard_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_duel_scoreboard_panel)
	_duel_scoreboard_lbl = Label.new()
	_duel_scoreboard_lbl.name = "DuelScoreboardLabel"
	_duel_scoreboard_lbl.text = "⚔️ DUEL R1  •  P1 [ 0 ] — [ 0 ] P2"
	_duel_scoreboard_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_duel_scoreboard_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_duel_scoreboard_lbl.clip_text = true
	_duel_scoreboard_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_duel_scoreboard_lbl.add_theme_font_size_override("font_size", 12)
	_duel_scoreboard_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_duel_scoreboard_lbl, 3)
	_duel_scoreboard_panel.add_child(_duel_scoreboard_lbl)

	_storm_warn = Label.new()
	_storm_warn.text = GameConfig.tr_keyed("Inside the Arcane Storm! Run to the white Safe Zone!", "อยู่ในเขตหมอกเวทมนตร์! รีบวิ่งเข้าวงขาว!")
	_storm_warn.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_storm_warn.add_theme_font_size_override("font_size", 18)
	_storm_warn.add_theme_color_override("font_color", Color(0.95, 0.72, 1.0))
	_apply_outline(_storm_warn, 3)
	_storm_warn.visible = false
	top_center.add_child(_storm_warn)

	_chicken_banner = PanelContainer.new()
	_chicken_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.HONEY_GOLD, 10, 3, 1, 14, 8))
	_chicken_banner.visible = false
	_chicken_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_chicken_banner)
	var cb := VBoxContainer.new()
	cb.add_theme_constant_override("separation", 4)
	_chicken_banner.add_child(cb)
	_chicken_lbl = Label.new()
	_chicken_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_chicken_lbl.add_theme_font_size_override("font_size", 17)
	_chicken_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
	_apply_outline(_chicken_lbl, 3)
	cb.add_child(_chicken_lbl)
	_chicken_bar = _make_bar(GhibliUI.HONEY_GOLD, 420, 11)
	_chicken_bar.max_value = Combatant.CHICKEN_REVIVE_TIME
	cb.add_child(_chicken_bar)

	var dash_row := HBoxContainer.new()
	dash_row.alignment = BoxContainer.ALIGNMENT_CENTER
	dash_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cb.add_child(dash_row)
	_chicken_dash_pill = PanelContainer.new()
	_chicken_dash_pill.name = "ChickenDashPill"
	_chicken_dash_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SKY_CERULEAN, 8, 2, 1, 10, 3)
	_chicken_dash_pill.add_theme_stylebox_override("panel", _chicken_dash_style)
	_chicken_dash_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dash_row.add_child(_chicken_dash_pill)
	_chicken_dash_lbl = Label.new()
	_chicken_dash_lbl.name = "ChickenDashLabel"
	_chicken_dash_lbl.text = GameConfig.tr_keyed("🪶 [Shift] Flap Dash: Ready!", "🪶 [Shift] พุ่งกระพือปีก: พร้อม!")
	_chicken_dash_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_chicken_dash_lbl.add_theme_font_size_override("font_size", 12)
	_chicken_dash_lbl.add_theme_color_override("font_color", Color(0.56, 0.98, 0.88))
	_apply_outline(_chicken_dash_lbl, 2)
	_chicken_dash_pill.add_child(_chicken_dash_lbl)

	_streak_banner = PanelContainer.new()
	_streak_banner.name = "KillStreakBanner"
	_streak_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.HONEY_GOLD, 10, 4, 1, 16, 7))
	_streak_banner.visible = false
	_streak_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_streak_banner)
	var st_vb := VBoxContainer.new()
	st_vb.add_theme_constant_override("separation", 4)
	st_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_streak_banner.add_child(st_vb)
	_streak_lbl = Label.new()
	_streak_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_streak_lbl.add_theme_font_size_override("font_size", 20)
	_streak_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.48))
	_apply_outline(_streak_lbl, 4)
	st_vb.add_child(_streak_lbl)
	_multikill_bar = _make_bar(GhibliUI.HONEY_GOLD, 340, 5)
	_multikill_bar.max_value = Combatant.MULTI_KILL_WINDOW
	_multikill_bar.visible = false
	st_vb.add_child(_multikill_bar)

	_boss_panel = PanelContainer.new()
	_boss_panel.name = "WorldBossPanel"
	_boss_panel_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.LAVENDER_DUSK, 10, 3, 1, 14, 6)
	_boss_panel.add_theme_stylebox_override("panel", _boss_panel_style)
	_boss_panel.visible = false
	_boss_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_boss_panel)
	var bvb := VBoxContainer.new()
	bvb.add_theme_constant_override("separation", 4)
	bvb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_panel.add_child(bvb)
	_boss_lbl = Label.new()
	_boss_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_lbl.add_theme_font_size_override("font_size", 14)
	_boss_lbl.add_theme_color_override("font_color", Color(0.95, 0.84, 1.0))
	_apply_outline(_boss_lbl, 3)
	bvb.add_child(_boss_lbl)
	_boss_bar = _make_bar(GhibliUI.LAVENDER_DUSK, 420, 11)
	_boss_bar.max_value = 4500.0
	bvb.add_child(_boss_bar)
	_boss_contrib_lbl = Label.new()
	_boss_contrib_lbl.name = "WorldBossContribLabel"
	_boss_contrib_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_contrib_lbl.add_theme_font_size_override("font_size", 12)
	_boss_contrib_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.68))
	_apply_outline(_boss_contrib_lbl, 2)
	_boss_contrib_lbl.visible = false
	bvb.add_child(_boss_contrib_lbl)

	_storm_phase_banner = PanelContainer.new()
	_storm_phase_banner.name = "StormPhaseBanner"
	_storm_phase_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.LAVENDER_DUSK, 10, 4, 1, 16, 7))
	_storm_phase_banner.visible = false
	_storm_phase_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_storm_phase_banner)
	_storm_phase_lbl = Label.new()
	_storm_phase_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_storm_phase_lbl.add_theme_font_size_override("font_size", 18)
	_storm_phase_lbl.add_theme_color_override("font_color", Color(0.96, 0.84, 1.0))
	_apply_outline(_storm_phase_lbl, 3)
	_storm_phase_banner.add_child(_storm_phase_lbl)

	_zone_banner = PanelContainer.new()
	_zone_banner.name = "ZoneDiscoveryBanner"
	_zone_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 10, 3, 1, 16, 6))
	_zone_banner.visible = false
	_zone_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_zone_banner)
	_zone_banner_lbl = Label.new()
	_zone_banner_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zone_banner_lbl.add_theme_font_size_override("font_size", 17)
	_zone_banner_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_zone_banner_lbl, 3)
	_zone_banner.add_child(_zone_banner_lbl)

	_duel_banner = PanelContainer.new()
	_duel_banner.name = "DuelRoundBanner"
	_duel_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.TERRACOTTA, 10, 4, 1, 16, 7))
	_duel_banner.visible = false
	_duel_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_duel_banner)
	_duel_banner_lbl = Label.new()
	_duel_banner_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_duel_banner_lbl.add_theme_font_size_override("font_size", 19)
	_duel_banner_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
	_apply_outline(_duel_banner_lbl, 3)
	_duel_banner.add_child(_duel_banner_lbl)

	_forge_threat_banner = PanelContainer.new()
	_forge_threat_banner.name = "ForgeThreatBanner"
	_forge_threat_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.24, 0.075, 0.075, 0.95), Color(1.0, 0.78, 0.24), 10, 4, 1, 16, 7))
	_forge_threat_banner.visible = false
	_forge_threat_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_forge_threat_banner)
	_forge_threat_lbl = Label.new()
	_forge_threat_lbl.name = "ForgeThreatLabel"
	_forge_threat_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_forge_threat_lbl.add_theme_font_size_override("font_size", 16)
	_forge_threat_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.48))
	_apply_outline(_forge_threat_lbl, 3)
	_forge_threat_banner.add_child(_forge_threat_lbl)

	_final_showdown_banner = PanelContainer.new()
	_final_showdown_banner.name = "FinalShowdownBanner"
	_final_showdown_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.245, 0.072, 0.068, 0.96), Color(1.0, 0.84, 0.28), 10, 4, 1, 16, 7))
	_final_showdown_banner.visible = false
	_final_showdown_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_final_showdown_banner)
	_final_showdown_lbl = Label.new()
	_final_showdown_lbl.name = "FinalShowdownLabel"
	_final_showdown_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_final_showdown_lbl.add_theme_font_size_override("font_size", 17)
	_final_showdown_lbl.add_theme_color_override("font_color", Color(1.0, 0.93, 0.56))
	_apply_outline(_final_showdown_lbl, 3)
	_final_showdown_banner.add_child(_final_showdown_lbl)

	_boss_enrage_banner = PanelContainer.new()
	_boss_enrage_banner.name = "BossEnrageBanner"
	_boss_enrage_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.275, 0.058, 0.058, 0.96), Color(1.0, 0.80, 0.24), 10, 4, 1, 16, 7))
	_boss_enrage_banner.visible = false
	_boss_enrage_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_boss_enrage_banner)
	_boss_enrage_lbl = Label.new()
	_boss_enrage_lbl.name = "BossEnrageLabel"
	_boss_enrage_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_enrage_lbl.add_theme_font_size_override("font_size", 17)
	_boss_enrage_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.48))
	_apply_outline(_boss_enrage_lbl, 3)
	_boss_enrage_banner.add_child(_boss_enrage_lbl)

	# Round 69: Sky-Drop Glider Entry Banner (crisp sky-blue/gold toast inside TopCenterStack, mutually exclusive via _hide_toast_banners!)
	_sky_drop_banner = PanelContainer.new()
	_sky_drop_banner.name = "SkyDropBanner"
	_sky_drop_banner.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.082, 0.162, 0.235, 0.96), GhibliUI.SKY_CERULEAN.lerp(GhibliUI.HONEY_GOLD, 0.45), 10, 4, 1, 16, 7))
	_sky_drop_banner.visible = false
	_sky_drop_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top_center.add_child(_sky_drop_banner)
	_sky_drop_lbl = Label.new()
	_sky_drop_lbl.name = "SkyDropLabel"
	_sky_drop_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_sky_drop_lbl.add_theme_font_size_override("font_size", 17)
	_sky_drop_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.66))
	_apply_outline(_sky_drop_lbl, 3)
	_sky_drop_banner.add_child(_sky_drop_lbl)

	# 4. Bottom-Left Hero Card (width 364px -> 14..378, leaves 54px gap before center Skill Bar at 1280x720!)
	var bot_left := PanelContainer.new()
	_bot_left_panel = bot_left
	bot_left.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	bot_left.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bot_left.offset_left = 14
	bot_left.offset_top = -184
	bot_left.offset_right = 378
	bot_left.offset_bottom = -12
	_bot_left_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 12, 3, 1, 10, 7)
	bot_left.add_theme_stylebox_override("panel", _bot_left_style)
	bot_left.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bot_left)

	var bl_v := VBoxContainer.new()
	bl_v.add_theme_constant_override("separation", 4)
	bl_v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bot_left.add_child(bl_v)

	var hdr_row := HBoxContainer.new()
	hdr_row.add_theme_constant_override("separation", 10)
	hdr_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bl_v.add_child(hdr_row)

	var wcard_wrap := Control.new()
	wcard_wrap.name = "WeaponRarityCard"
	wcard_wrap.custom_minimum_size = Vector2(72, 86)
	wcard_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr_row.add_child(wcard_wrap)

	_weapon_card_bg = ColorRect.new()
	_weapon_card_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var wc_mat := ShaderMaterial.new()
	wc_mat.shader = ITEM_CARD_SHADER
	wc_mat.set_shader_parameter("bg_dark", GhibliUI.TIMBER_DARK)
	_weapon_card_bg.material = wc_mat
	_weapon_card_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wcard_wrap.add_child(_weapon_card_bg)

	_weapon_icon = TextureRect.new()
	_weapon_icon.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_weapon_icon.offset_left = 5
	_weapon_icon.offset_top = 4
	_weapon_icon.offset_right = -5
	_weapon_icon.offset_bottom = 65
	_weapon_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_weapon_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_weapon_icon.texture = _get_ui_tex("weapon_warrior")
	_weapon_icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wcard_wrap.add_child(_weapon_icon)

	var star_band := ColorRect.new()
	star_band.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	star_band.offset_top = -18
	star_band.offset_left = 2
	star_band.offset_right = -2
	star_band.offset_bottom = -2
	star_band.color = Color(0.110, 0.145, 0.129, 0.90)
	star_band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wcard_wrap.add_child(star_band)

	_weapon_stars_lbl = Label.new()
	_weapon_stars_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_weapon_stars_lbl.text = "★"
	_weapon_stars_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_weapon_stars_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_weapon_stars_lbl.add_theme_font_size_override("font_size", 12)
	_apply_outline(_weapon_stars_lbl, 2)
	star_band.add_child(_weapon_stars_lbl)

	_weapon_card_bezel = BeveledSocketFrame.new()
	_weapon_card_bezel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_weapon_card_bezel.corner_size = 8.0
	wcard_wrap.add_child(_weapon_card_bezel)

	_class_crest = ClassCrestIcon.new()
	_class_crest.name = "ClassCrestIcon"
	_class_crest.custom_minimum_size = Vector2(26, 26)
	_class_crest.position = Vector2(-5, -5)
	_class_crest.size = Vector2(26, 26)
	_class_crest.mouse_filter = Control.MOUSE_FILTER_IGNORE
	wcard_wrap.add_child(_class_crest)

	var hdr_info := VBoxContainer.new()
	hdr_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr_info.add_theme_constant_override("separation", 2)
	hdr_info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr_row.add_child(hdr_info)

	var w_row := HBoxContainer.new()
	w_row.add_theme_constant_override("separation", 6)
	w_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr_info.add_child(w_row)

	_weapon_lbl = Label.new()
	_weapon_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_weapon_lbl.clip_text = true
	_weapon_lbl.add_theme_font_size_override("font_size", 14)
	_apply_outline(_weapon_lbl, 3)
	w_row.add_child(_weapon_lbl)

	_rarity_pill = PanelContainer.new()
	_rarity_pill_style = GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.BRASS, 5, 1, 1, 6, 1)
	_rarity_pill.add_theme_stylebox_override("panel", _rarity_pill_style)
	_rarity_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	w_row.add_child(_rarity_pill)
	_rarity_lbl = Label.new()
	_rarity_lbl.text = "COMMON"
	_rarity_lbl.add_theme_font_size_override("font_size", 12)
	_apply_outline(_rarity_lbl, 2)
	_rarity_pill.add_child(_rarity_lbl)

	# Round 60: Shimmering Gold ★ STARFORGED (+12% DMG) Weapon Card Badge!
	_starforged_badge = PanelContainer.new()
	_starforged_badge.name = "StarforgedWeaponBadge"
	_starforged_badge.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_starforged_style = GhibliUI.make_slate_style(Color(0.22, 0.16, 0.05, 0.96), Color(1.0, 0.88, 0.28), 6, 3, 1, 7, 1)
	_starforged_badge.add_theme_stylebox_override("panel", _starforged_style)
	_starforged_badge.visible = false
	_starforged_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr_info.add_child(_starforged_badge)
	_starforged_lbl = Label.new()
	_starforged_lbl.name = "StarforgedWeaponLabel"
	_starforged_lbl.text = "★ STARFORGED (+6% DMG)"
	_starforged_lbl.add_theme_font_size_override("font_size", 12)
	_starforged_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.56))
	_apply_outline(_starforged_lbl, 2)
	_starforged_badge.add_child(_starforged_lbl)

	_passive_lbl = Label.new()
	_passive_lbl.clip_text = true
	_passive_lbl.add_theme_font_size_override("font_size", 12)
	_passive_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.54))
	_apply_outline(_passive_lbl, 2)
	hdr_info.add_child(_passive_lbl)

	_active_perks_lbl = Label.new()
	_active_perks_lbl.name = "ActivePerksLabel"
	_active_perks_lbl.clip_text = true
	_active_perks_lbl.add_theme_font_size_override("font_size", 12)
	_active_perks_lbl.add_theme_color_override("font_color", Color(0.68, 0.94, 1.0))
	_active_perks_lbl.visible = false
	_apply_outline(_active_perks_lbl, 2)
	hdr_info.add_child(_active_perks_lbl)

	_arm_bar = SegmentedVitalsBar.new()
	_arm_bar.name = "ArmorSegmentedBar"
	_arm_bar.custom_minimum_size = Vector2(246, 18)
	_arm_bar.bar_color = GhibliUI.SKY_CERULEAN
	_arm_bar.trail_color = Color(0.90, 0.96, 1.0, 0.90)
	_arm_bar.prefix_label = GameConfig.tr_ui("hud_armor", "เกราะ")
	_arm_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr_info.add_child(_arm_bar)

	_hp_bar = SegmentedVitalsBar.new()
	_hp_bar.name = "HealthSegmentedBar"
	_hp_bar.custom_minimum_size = Vector2(246, 22)
	_hp_bar.bar_color = GhibliUI.SAGE_EMERALD
	_hp_bar.trail_color = Color(1.0, 0.90, 0.78, 0.92)
	_hp_bar.prefix_label = GameConfig.tr_ui("hud_hp", "พลังชีวิต")
	_hp_bar.low_pulse_enabled = true
	_hp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hdr_info.add_child(_hp_bar)

	# Lower Belt: Golden Shards Pill + Potion Slots [1] & [2]
	var bot_row := HBoxContainer.new()
	bot_row.add_theme_constant_override("separation", 6)
	bot_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bl_v.add_child(bot_row)

	var shard_pill := PanelContainer.new()
	shard_pill.custom_minimum_size = Vector2(96, 44)
	shard_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_WARM, GhibliUI.HONEY_GOLD, 8, 2, 1, 8, 3))
	bot_row.add_child(shard_pill)
	var sh_h := HBoxContainer.new()
	sh_h.add_theme_constant_override("separation", 5)
	shard_pill.add_child(sh_h)
	var sh_ic := MiniSlotIcon.new()
	sh_ic.icon_kind = "shard"
	sh_ic.custom_minimum_size = Vector2(24, 24)
	sh_h.add_child(sh_ic)
	var sh_v := VBoxContainer.new()
	sh_v.add_theme_constant_override("separation", -2)
	sh_h.add_child(sh_v)
	var sh_tag := Label.new()
	_hud_shards_tag_lbl = sh_tag
	sh_tag.text = GameConfig.tr_ui("hud_shards", "SHARDS")
	sh_tag.add_theme_font_size_override("font_size", 12)
	sh_tag.add_theme_color_override("font_color", Color(0.95, 0.84, 0.52))
	_apply_outline(sh_tag, 2)
	sh_v.add_child(sh_tag)
	_shards_lbl = Label.new()
	_shards_lbl.add_theme_font_size_override("font_size", 15)
	_shards_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.44))
	_apply_outline(_shards_lbl, 3)
	sh_v.add_child(_shards_lbl)

	var hp_slot := _build_potion_tile("[%s]" % GameConfig.get_action_key_label("potion_hp"), "item_potion_hp", GameConfig.tr_ui("hud_potion_hp", "ยา HP"), GhibliUI.SAGE_EMERALD)
	_hp_pot_pill = hp_slot["root"] as Control
	_hp_pot_bezel = hp_slot["bezel"] as BeveledSocketFrame
	_hp_pot_lbl = hp_slot["count"] as Label
	_hp_pot_key_lbl = hp_slot["key_lbl"] as Label
	_hp_pot_cap_lbl = hp_slot["cap_lbl"] as Label
	_potion_lbl = _hp_pot_lbl
	bot_row.add_child(_hp_pot_pill)

	var arm_slot := _build_potion_tile("[%s]" % GameConfig.get_action_key_label("potion_armor"), "item_potion_armor", GameConfig.tr_ui("hud_potion_armor", "ยาเกราะ"), GhibliUI.SKY_CERULEAN)
	_arm_pot_pill = arm_slot["root"] as Control
	_arm_pot_bezel = arm_slot["bezel"] as BeveledSocketFrame
	_arm_pot_lbl = arm_slot["count"] as Label
	_arm_pot_key_lbl = arm_slot["key_lbl"] as Label
	_arm_pot_cap_lbl = arm_slot["cap_lbl"] as Label
	bot_row.add_child(_arm_pot_pill)

	# 4b. Round 57 Compact Golden Spirit Vault Key Badge (anchored snugly above Bottom-Left Hero Card, 0 overlap at 1280x720 & 1920x1080!)
	_vault_key_badge = PanelContainer.new()
	_vault_key_badge.name = "VaultKeyBadge"
	_vault_key_badge.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_vault_key_badge.grow_horizontal = Control.GROW_DIRECTION_END
	_vault_key_badge.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_vault_key_badge.offset_left = 14
	_vault_key_badge.offset_top = -230
	_vault_key_badge.offset_right = 210
	_vault_key_badge.offset_bottom = -198
	_vault_key_badge.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.168, 0.132, 0.068, 0.95), GhibliUI.HONEY_GOLD, 8, 3, 1, 10, 4))
	_vault_key_badge.visible = false
	_vault_key_badge.mouse_filter = Control.MOUSE_FILTER_PASS
	_vault_key_badge.tooltip_text = I18nWorldStrings.initial_hud_label("vault_key_tip", GameConfig.ui_language == "en")
	add_child(_vault_key_badge)
	_vault_key_lbl = Label.new()
	_vault_key_lbl.name = "VaultKeyBadgeLabel"
	_vault_key_lbl.text = I18nWorldStrings.initial_hud_label("vault_key_zero", GameConfig.ui_language == "en")
	_vault_key_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_vault_key_lbl.add_theme_font_size_override("font_size", 13)
	_vault_key_lbl.add_theme_color_override("font_color", Color(1.0, 0.93, 0.48))
	_apply_outline(_vault_key_lbl, 3)
	_vault_key_badge.add_child(_vault_key_lbl)

	# 5. Bottom-Right Stack (Pure Campfire [B] Utility — all buff pills consolidated into UnifiedBuffTray above Skill Bar!)
	var bot_right := VBoxContainer.new()
	_bottom_right_dock = bot_right
	bot_right.name = "BottomRightDock"
	bot_right.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	bot_right.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	bot_right.grow_vertical = Control.GROW_DIRECTION_BEGIN
	bot_right.offset_left = -220
	bot_right.offset_top = -92
	bot_right.offset_right = -14
	bot_right.offset_bottom = -12
	bot_right.alignment = BoxContainer.ALIGNMENT_END
	bot_right.add_theme_constant_override("separation", 4)
	bot_right.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bot_right)

	_cozy_clean_hud_btn = Button.new()
	_cozy_clean_hud_btn.name = "CozyCleanHudBtn"
	_cozy_clean_hud_btn.text = GameConfig.tr_keyed("🌿 Clean View [{photo}]", "🌿 ซ่อน HUD ชมวิว [{photo}]")
	_cozy_clean_hud_btn.tooltip_text = GameConfig.tr_keyed("Toggle distraction-free Cozy Tour Clean View (hides HUD & 3D labels)", "สลับโหมดชมวิวสะอาดตา (ซ่อนแผง HUD และป้าย 3 มิติทั้งหมด)")
	_cozy_clean_hud_btn.size_flags_horizontal = Control.SIZE_SHRINK_END
	_cozy_clean_hud_btn.custom_minimum_size = Vector2(0, 26)
	_cozy_clean_hud_btn.focus_mode = Control.FOCUS_NONE
	_cozy_clean_hud_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_cozy_clean_hud_btn, "sage", 7, 10, 3)
	_cozy_clean_hud_btn.visible = (GameConfig.match_pace == "explore")
	_cozy_clean_hud_btn.pressed.connect(func(): toggle_photo_mode_hud())
	bot_right.add_child(_cozy_clean_hud_btn)

	var cf_wrap := HBoxContainer.new()
	cf_wrap.size_flags_horizontal = Control.SIZE_SHRINK_END
	cf_wrap.alignment = BoxContainer.ALIGNMENT_END
	cf_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bot_right.add_child(cf_wrap)
	var cf_slot := _build_potion_tile("[%s]" % GameConfig.get_action_key_label("deploy_campfire"), "item_forge_anvil", GameConfig.tr_ui("hud_campfire", "กองไฟฟื้นฟู"), GhibliUI.SAGE_EMERALD)
	_campfire_pill = cf_slot["root"] as Control
	_campfire_pill.name = "CampfireHudPill"
	_campfire_pill.custom_minimum_size = Vector2(184, 44)
	_campfire_bezel = cf_slot["bezel"] as BeveledSocketFrame
	_campfire_lbl = cf_slot["count"] as Label
	_campfire_key_lbl = cf_slot["key_lbl"] as Label
	_campfire_cap_lbl = cf_slot["cap_lbl"] as Label
	_campfire_lbl.text = I18nWorldStrings.initial_hud_label("campfire_free", GameConfig.ui_language == "en")
	cf_wrap.add_child(_campfire_pill)

	var help_hint_pill := PanelContainer.new()
	help_hint_pill.name = "CombatHelpHintPill"
	help_hint_pill.size_flags_horizontal = Control.SIZE_SHRINK_END
	help_hint_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 7, 2, 1, 8, 3))
	help_hint_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bot_right.add_child(help_hint_pill)
	var help_hint_lbl := Label.new()
	_help_hint_lbl = help_hint_lbl
	help_hint_lbl.text = GameConfig.tr_ui("hud_help_hint_fmt") % [GameConfig.get_action_key_label("ping"), GameConfig.get_action_key_label("quick_help")]
	help_hint_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	help_hint_lbl.add_theme_font_size_override("font_size", 12)
	help_hint_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(help_hint_lbl, 2)
	help_hint_pill.add_child(help_hint_lbl)

	# Round 90: Subtle Corner Restore Hint visible ONLY during Cozy Tour Clean View (_photo_mode_hud + explore)!
	_cozy_clean_restore_pill = PanelContainer.new()
	_cozy_clean_restore_pill.name = "CozyCleanRestoreHint"
	_cozy_clean_restore_pill.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_cozy_clean_restore_pill.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_cozy_clean_restore_pill.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_cozy_clean_restore_pill.offset_left = -220
	_cozy_clean_restore_pill.offset_top = -42
	_cozy_clean_restore_pill.offset_right = -14
	_cozy_clean_restore_pill.offset_bottom = -12
	_cozy_clean_restore_pill.modulate = Color(1.0, 1.0, 1.0, 0.78)
	_cozy_clean_restore_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.095, 0.132, 0.120, 0.78), GhibliUI.SAGE_EMERALD, 8, 2, 1, 4, 2))
	_cozy_clean_restore_pill.visible = false
	add_child(_cozy_clean_restore_pill)
	_cozy_clean_restore_btn = Button.new()
	_cozy_clean_restore_btn.name = "CozyCleanRestoreBtn"
	_cozy_clean_restore_btn.text = GameConfig.tr_keyed("🌿 Restore HUD [{photo}]", "🌿 แสดง HUD [{photo}]")
	_cozy_clean_restore_btn.focus_mode = Control.FOCUS_NONE
	_cozy_clean_restore_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_cozy_clean_restore_btn, "slate", 6, 8, 2)
	_cozy_clean_restore_btn.pressed.connect(func(): toggle_photo_mode_hud())
	_cozy_clean_restore_pill.add_child(_cozy_clean_restore_btn)
	_apply_colorblind_vital_accents()

	# 6. Bottom-Center 6-Socket Enamel & Brass Skill Bar (Round 84: widened to 504px / 76px cards so Heroic Leap & skills NEVER clip to "...")
	var ab_panel := PanelContainer.new()
	ab_panel.name = "SkillBarPanel"
	_skill_bar_panel = ab_panel
	ab_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	ab_panel.offset_left = -256
	ab_panel.offset_top = -112
	ab_panel.offset_right = 256
	ab_panel.offset_bottom = -12
	ab_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.BRASS, 12, 2, 2, 8, 6))
	ab_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(ab_panel)

	var ab_h := HBoxContainer.new()
	ab_h.alignment = BoxContainer.ALIGNMENT_CENTER
	ab_h.add_theme_constant_override("separation", 3)
	ab_h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ab_panel.add_child(ab_h)

	var c_move := _make_ability_card(ab_h, GhibliUI.SKY_CERULEAN, "move", GameConfig.get_action_key_label("ability_movement"))
	var c_combat := _make_ability_card(ab_h, GhibliUI.TERRACOTTA, "combat", GameConfig.get_action_key_label("ability_combat"))
	var c_tactical := _make_ability_card(ab_h, GhibliUI.HONEY_GOLD, "tactical", GameConfig.get_action_key_label("tactical_special"))
	(c_tactical["card"] as Control).name = "TacticalSpecialSlot"
	var c_rune := _make_ability_card(ab_h, GhibliUI.LAVENDER_DUSK, "rune", GameConfig.get_action_key_label("ability_rune"))
	var c_mount := _make_ability_card(ab_h, GhibliUI.HONEY_GOLD, "mount", GameConfig.get_action_key_label("mount"))
	var c_ping := _make_ability_card(ab_h, GhibliUI.SAGE_EMERALD, "ping", GameConfig.get_action_key_label("ping"))
	_ab_cards = [c_move, c_combat, c_rune, c_mount, c_ping]
	_ab_tactical_card = c_tactical
	_ab_tactical_slot = c_tactical["card"] as Control

	_ab_move_lbl = c_move["label"] as Label
	_ab_move_bar = c_move["bar"] as ProgressBar
	_ab_combat_lbl = c_combat["label"] as Label
	_ab_combat_bar = c_combat["bar"] as ProgressBar
	_ab_tactical_lbl = c_tactical["label"] as Label
	_ab_tactical_bar = c_tactical["bar"] as ProgressBar
	_ab_rune_lbl = c_rune["label"] as Label
	_ab_rune_bar = c_rune["bar"] as ProgressBar
	_ab_mount_lbl = c_mount["label"] as Label
	_ab_mount_bar = c_mount["bar"] as ProgressBar
	_ab_ping_lbl = c_ping["label"] as Label
	_ab_ping_bar = c_ping["bar"] as ProgressBar

	# 6b. Spirit Overcharge Ultimate Meter cleanly nested above the 6-Socket Skill Bar!
	_overcharge_panel = PanelContainer.new()
	_overcharge_panel.name = "SpiritOverchargeBar"
	_overcharge_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_overcharge_panel.offset_left = -252
	_overcharge_panel.offset_top = -142
	_overcharge_panel.offset_right = 252
	_overcharge_panel.offset_bottom = -116
	_overcharge_style = GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.BRASS, 8, 2, 1, 8, 3)
	_overcharge_panel.add_theme_stylebox_override("panel", _overcharge_style)
	_overcharge_panel.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(_overcharge_panel)
	var oc_wrap := Control.new()
	oc_wrap.custom_minimum_size = Vector2(484, 18)
	oc_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overcharge_panel.add_child(oc_wrap)
	_overcharge_bar = ProgressBar.new()
	_overcharge_bar.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overcharge_bar.max_value = 100.0
	_overcharge_bar.value = 0.0
	_overcharge_bar.show_percentage = false
	_overcharge_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var oc_bg := StyleBoxFlat.new()
	oc_bg.bg_color = Color(0.09, 0.12, 0.11, 0.88)
	oc_bg.set_corner_radius_all(5)
	_overcharge_fill = StyleBoxFlat.new()
	_overcharge_fill.bg_color = GhibliUI.HONEY_GOLD
	_overcharge_fill.set_corner_radius_all(5)
	_overcharge_bar.add_theme_stylebox_override("background", oc_bg)
	_overcharge_bar.add_theme_stylebox_override("fill", _overcharge_fill)
	oc_wrap.add_child(_overcharge_bar)
	_overcharge_lbl = Label.new()
	_overcharge_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overcharge_lbl.text = I18nWorldStrings.initial_hud_label("overcharge_zero", GameConfig.ui_language == "en")
	_overcharge_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_overcharge_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_overcharge_lbl.add_theme_font_size_override("font_size", 12)
	_overcharge_lbl.add_theme_color_override("font_color", Color(1.0, 1.0, 1.0))
	_apply_outline(_overcharge_lbl, 3)
	oc_wrap.add_child(_overcharge_lbl)

	# 6c. Bottom-Center Spectator HUD Bar (shown when ELIMINATED or previewed, hides SkillBarPanel to guarantee 0 overlap)
	_spectator_hud_panel = PanelContainer.new()
	_spectator_hud_panel.name = "SpectatorHudPanel"
	_spectator_hud_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_spectator_hud_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_spectator_hud_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_spectator_hud_panel.custom_minimum_size = Vector2(560, 76)
	_spectator_hud_panel.offset_left = -280
	_spectator_hud_panel.offset_top = -90
	_spectator_hud_panel.offset_right = 280
	_spectator_hud_panel.offset_bottom = -14
	_spectator_hud_style = GhibliUI.make_slate_style(Color(0.095, 0.132, 0.120, 0.95), GhibliUI.BRASS, 11, 3, 2, 12, 5)
	_spectator_hud_panel.add_theme_stylebox_override("panel", _spectator_hud_style)
	_spectator_hud_panel.visible = false
	_spectator_hud_panel.mouse_filter = Control.MOUSE_FILTER_PASS
	add_child(_spectator_hud_panel)

	var spec_vb := VBoxContainer.new()
	spec_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	spec_vb.add_theme_constant_override("separation", 2)
	spec_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_spectator_hud_panel.add_child(spec_vb)

	_spectator_top_lbl = Label.new()
	_spectator_top_lbl.name = "SpectatorTopLabel"
	_spectator_top_lbl.text = GameConfig.tr_keyed("👁️ Spectating: -", "👁️ กำลังรับชม: -")
	_spectator_top_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_spectator_top_lbl.clip_text = true
	_spectator_top_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_spectator_top_lbl.add_theme_font_size_override("font_size", 13)
	_spectator_top_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_spectator_top_lbl, 2)
	spec_vb.add_child(_spectator_top_lbl)

	var spec_mid_row := HBoxContainer.new()
	spec_mid_row.alignment = BoxContainer.ALIGNMENT_CENTER
	spec_mid_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	spec_vb.add_child(spec_mid_row)

	_spectator_revive_pill = PanelContainer.new()
	_spectator_revive_pill.name = "SpectatorRevivePill"
	_spectator_revive_style = GhibliUI.make_slate_style(Color(0.115, 0.165, 0.145, 0.95), GhibliUI.BRASS, 6, 2, 1, 10, 2)
	_spectator_revive_pill.add_theme_stylebox_override("panel", _spectator_revive_style)
	_spectator_revive_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	spec_mid_row.add_child(_spectator_revive_pill)

	_spectator_revive_lbl = Label.new()
	_spectator_revive_lbl.name = "SpectatorReviveLabel"
	_spectator_revive_lbl.text = GameConfig.tr_keyed("👁️ Watching remaining fighters", "👁️ กำลังชมผู้เล่นอื่นในสนามรบ")
	_spectator_revive_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_spectator_revive_lbl.clip_text = true
	_spectator_revive_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_spectator_revive_lbl.add_theme_font_size_override("font_size", 12)
	_spectator_revive_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.56))
	_apply_outline(_spectator_revive_lbl, 2)
	_spectator_revive_pill.add_child(_spectator_revive_lbl)

	_spectator_hint_lbl = Label.new()
	_spectator_hint_lbl.name = "SpectatorHintLabel"
	_spectator_hint_lbl.text = GameConfig.tr_keyed("[LMB/RMB] Switch View  •  [E] Cheer Partner (+4% OC!)", "[คลิกซ้าย/ขวา] เปลี่ยนมุมมอง  •  [E] กดเชียร์คู่หู (+4% OC!)")
	_spectator_hint_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_spectator_hint_lbl.clip_text = true
	_spectator_hint_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_spectator_hint_lbl.add_theme_font_size_override("font_size", 12)
	_spectator_hint_lbl.add_theme_color_override("font_color", Color(0.86, 0.92, 0.85))
	_apply_outline(_spectator_hint_lbl, 2)
	spec_vb.add_child(_spectator_hint_lbl)

	_spectator_ping_row = HBoxContainer.new()
	_spectator_ping_row.name = "SpectatorPingButtonsRow"
	_spectator_ping_row.alignment = BoxContainer.ALIGNMENT_CENTER
	_spectator_ping_row.add_theme_constant_override("separation", 8)
	_spectator_ping_row.visible = false
	spec_vb.add_child(_spectator_ping_row)

	_spectator_ping_danger_btn = Button.new()
	_spectator_ping_danger_btn.name = "SpectatorPingDangerBtn"
	_spectator_ping_danger_btn.text = GameConfig.tr_keyed("⚠️ Ping Danger [G]", "⚠️ ปักหมุดอันตราย [G]")
	_spectator_ping_danger_btn.custom_minimum_size = Vector2(180, 28)
	_spectator_ping_danger_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_spectator_ping_danger_btn, "terracotta", 6, 8, 3)
	_spectator_ping_danger_btn.pressed.connect(func():
		if is_instance_valid(_player) and _player.has_method("try_spectator_ping"):
			_player.call("try_spectator_ping", "danger")
	)
	_spectator_ping_row.add_child(_spectator_ping_danger_btn)

	_spectator_ping_forge_btn = Button.new()
	_spectator_ping_forge_btn.name = "SpectatorPingForgeBtn"
	_spectator_ping_forge_btn.text = GameConfig.tr_keyed("🔥 Ping Revive Forge [F]", "🔥 ชี้เตาชุบชีวิต [F]")
	_spectator_ping_forge_btn.custom_minimum_size = Vector2(168, 28)
	_spectator_ping_forge_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_spectator_ping_forge_btn, "primary_gold", 6, 8, 3)
	_spectator_ping_forge_btn.pressed.connect(func():
		if is_instance_valid(_player) and _player.has_method("try_spectator_ping"):
			_player.call("try_spectator_ping", "forge")
	)
	_spectator_ping_row.add_child(_spectator_ping_forge_btn)

	# Round 77: 1v1 Duel Bo3 3-Second Locked-Movement Countdown & Between-Round Class/Rune Swap Overlay!
	_duel_countdown_panel = PanelContainer.new()
	_duel_countdown_panel.name = "DuelCountdownPanel"
	_duel_countdown_panel.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_duel_countdown_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_duel_countdown_panel.offset_left = -256
	_duel_countdown_panel.offset_top = 124
	_duel_countdown_panel.offset_right = 256
	_duel_countdown_panel.offset_bottom = 286
	_duel_countdown_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.115, 0.145, 0.160, 0.96), GhibliUI.HONEY_GOLD, 12, 3, 2, 14, 10))
	_duel_countdown_panel.visible = false
	add_child(_duel_countdown_panel)
	var dc_vb := VBoxContainer.new()
	dc_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	dc_vb.add_theme_constant_override("separation", 6)
	_duel_countdown_panel.add_child(dc_vb)
	_duel_countdown_big_lbl = Label.new()
	_duel_countdown_big_lbl.name = "DuelCountdownBigLabel"
	_duel_countdown_big_lbl.text = "⚔️ ROUND 1 • RARE • 3"
	_duel_countdown_big_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_duel_countdown_big_lbl.add_theme_font_size_override("font_size", 22)
	_duel_countdown_big_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.44))
	_apply_outline(_duel_countdown_big_lbl, 3)
	dc_vb.add_child(_duel_countdown_big_lbl)
	_duel_countdown_sub_lbl = Label.new()
	_duel_countdown_sub_lbl.name = "DuelCountdownSubLabel"
	_duel_countdown_sub_lbl.text = GameConfig.tr_keyed("🔒 Movement locked during countdown • Swap class/rune before round start!", "🔒 ล็อกการเคลื่อนที่ระหว่างนับถอยหลัง • สลับคลาส/รูนได้ก่อนเริ่มยก!")
	_duel_countdown_sub_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_duel_countdown_sub_lbl.add_theme_font_size_override("font_size", 12)
	_duel_countdown_sub_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_duel_countdown_sub_lbl, 2)
	dc_vb.add_child(_duel_countdown_sub_lbl)

	var cls_swap_row := HBoxContainer.new()
	cls_swap_row.name = "DuelSwapClassRow"
	cls_swap_row.alignment = BoxContainer.ALIGNMENT_CENTER
	cls_swap_row.add_theme_constant_override("separation", 6)
	dc_vb.add_child(cls_swap_row)
	for sw_cid in ["warrior", "mage", "assassin", "hunter"]:
		var sw_btn := Button.new()
		sw_btn.name = "DuelSwapClass_%s" % sw_cid
		var sw_cdef: Dictionary = GameConfig.CLASSES.get(sw_cid, {})
		sw_btn.text = String(sw_cdef.get("title", sw_cid.capitalize()))
		sw_btn.custom_minimum_size = Vector2(106, 30)
		sw_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(sw_btn, "slate", 7, 8, 4)
		var captured_cid: String = sw_cid
		sw_btn.pressed.connect(func():
			AudioManager.play_sfx("duel_loadout_swap_click", -3.0)
			if _world != null and is_instance_valid(_player) and _world.has_method("request_duel_between_round_swap"):
				_world.call("request_duel_between_round_swap", _player, captured_cid, "")
		)
		cls_swap_row.add_child(sw_btn)
		_duel_swap_class_btns[sw_cid] = sw_btn

	var rune_swap_row := HBoxContainer.new()
	rune_swap_row.name = "DuelSwapRuneRow"
	rune_swap_row.alignment = BoxContainer.ALIGNMENT_CENTER
	rune_swap_row.add_theme_constant_override("separation", 6)
	dc_vb.add_child(rune_swap_row)
	var r_keys_all: Array = GameConfig.RUNES.keys()
	var rune_short_map := {
		"shield_ward": "🛡️ โล่บาเรีย",
		"frost_nova": "❄️ น้ำแข็ง",
		"phoenix_feather": "🔥 ฟีนิกซ์",
		"spirit_lantern_ward": "🏮 โคมวิญญาณ",
		"gale_wind_surge": "🍃 พายุลม"
	}
	var rune_short_en := {
		"shield_ward": "🛡️ Shield",
		"frost_nova": "❄️ Frost",
		"phoenix_feather": "🔥 Phoenix",
		"spirit_lantern_ward": "🏮 Lantern",
		"gale_wind_surge": "🍃 Gale"
	}
	for r_i in range(mini(4, r_keys_all.size())):
		var sw_rid: String = String(r_keys_all[r_i])
		var sw_rdef: Dictionary = GameConfig.RUNES[sw_rid]
		var r_btn := Button.new()
		r_btn.name = "DuelSwapRune_%s" % sw_rid
		var r_th_t: String = String(rune_short_map.get(sw_rid, "💠 %s" % String(sw_rdef.get("thai", sw_rid)).split(" ")[0]))
		var r_en_t: String = String(rune_short_en.get(sw_rid, "💠 %s" % String(sw_rdef.get("name", sw_rid)).split(" ")[0]))
		r_btn.text = r_en_t if GameConfig.ui_language == "en" else r_th_t
		r_btn.set_meta("th_txt", r_th_t)
		r_btn.set_meta("en_txt", r_en_t)
		r_btn.custom_minimum_size = Vector2(114, 28)
		r_btn.clip_text = true
		r_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(r_btn, "cerulean", 7, 6, 3)
		var captured_rid: String = sw_rid
		r_btn.pressed.connect(func():
			AudioManager.play_sfx("duel_loadout_swap_click", -3.0)
			if _world != null and is_instance_valid(_player) and _world.has_method("request_duel_between_round_swap"):
				_world.call("request_duel_between_round_swap", _player, "", captured_rid)
		)
		rune_swap_row.add_child(r_btn)
		_duel_swap_rune_btns[sw_rid] = r_btn

	_hud_chrome_nodes = [top_left, top_right, _crosshair, _compass, _weather_status_wrap, top_center, bot_left, bot_right, ab_panel, _overcharge_panel]

	# Round 76+84: Strictly 1-Row Compact Horizontal UnifiedBuffTray (HBoxContainer, <= 42px tall even with 5–8 simultaneous buffs!)
	_unified_buff_tray = HBoxContainer.new()
	_unified_buff_tray.name = "UnifiedBuffTray"
	_unified_buff_tray.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_unified_buff_tray.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_unified_buff_tray.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_unified_buff_tray.offset_left = -260
	_unified_buff_tray.offset_top = -174
	_unified_buff_tray.offset_right = 260
	_unified_buff_tray.offset_bottom = -146
	_unified_buff_tray.alignment = BoxContainer.ALIGNMENT_CENTER
	_unified_buff_tray.add_theme_constant_override("separation", 4)
	_unified_buff_tray.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_unified_buff_tray)
	_hud_chrome_nodes.append(_unified_buff_tray)

	# 1) High-Ground Overwatch Chip inside UnifiedBuffTray
	_high_ground_badge = PanelContainer.new()
	_high_ground_badge.name = "HighGroundBadge"
	_high_ground_badge.custom_minimum_size = Vector2(104, 26)
	_high_ground_style = GhibliUI.make_slate_style(Color(0.112, 0.160, 0.196, 0.95), GhibliUI.HONEY_GOLD.lerp(GhibliUI.SKY_CERULEAN, 0.18), 7, 2, 1, 7, 2)
	_high_ground_badge.add_theme_stylebox_override("panel", _high_ground_style)
	_high_ground_badge.visible = false
	_high_ground_badge.mouse_filter = Control.MOUSE_FILTER_PASS
	_high_ground_badge.tooltip_text = GameConfig.tr_keyed("⬆️ High Ground Advantage — Attacking foes >= 3.2m below grants +10% DMG • +22% Accuracy • Press [SPACE] to Glide!", "⬆️ ความได้เปรียบจากที่สูง — โจมตีศัตรูต่ำกว่า >= 3.2m แรงขึ้น +10% DMG • แม่น +22% • กด [SPACE] ร่อน/แท่นลม!")
	_unified_buff_tray.add_child(_high_ground_badge)
	_high_ground_lbl = Label.new()
	_high_ground_lbl.name = "HighGroundBadgeLabel"
	_high_ground_lbl.text = GameConfig.tr_keyed("⬆️ High Ground +10%", "⬆️ ที่สูง +10%")
	_high_ground_lbl.add_theme_font_size_override("font_size", 12)
	_high_ground_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.56))
	_apply_outline(_high_ground_lbl, 2)
	_high_ground_badge.add_child(_high_ground_lbl)

	# 2) Active Blessing / Power Shot / Empowered Core Chip (no fixed 420px clip!)
	_buff_pill = PanelContainer.new()
	_buff_pill.name = "BlessingBuffPill"
	_buff_pill.custom_minimum_size = Vector2(104, 26)
	_buff_pill_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SAGE_EMERALD, 7, 2, 1, 7, 2)
	_buff_pill.add_theme_stylebox_override("panel", _buff_pill_style)
	_buff_pill.visible = false
	_buff_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_unified_buff_tray.add_child(_buff_pill)
	_buff_lbl = Label.new()
	_buff_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_buff_lbl.add_theme_font_size_override("font_size", 12)
	_buff_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_buff_lbl, 2)
	_buff_pill.add_child(_buff_lbl)

	# 3) Empowered Strike / Sky Momentum Chip
	_sky_momentum_pill = PanelContainer.new()
	_sky_momentum_pill.name = "SkyMomentumPill"
	_sky_momentum_pill.custom_minimum_size = Vector2(104, 26)
	_sky_momentum_style = GhibliUI.make_slate_style(Color(0.088, 0.168, 0.212, 0.95), Color(0.36, 0.94, 0.98), 7, 2, 1, 7, 2)
	_sky_momentum_pill.add_theme_stylebox_override("panel", _sky_momentum_style)
	_sky_momentum_pill.visible = false
	_sky_momentum_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_sky_momentum_pill.tooltip_text = GameConfig.tr_keyed("🌬️ Sky Ace (3 Rings = +60 Shards) • ⚡ Empowered Strike (+20% DMG + Element 3.0s!)", "🌬️ จ้าวเวหา (3 ห่วง = +60 Shards) • ⚡ Empowered Strike (+20% DMG + ธาตุ 3.0 วิ!)")
	_unified_buff_tray.add_child(_sky_momentum_pill)
	_sky_momentum_lbl = Label.new()
	_sky_momentum_lbl.name = "SkyMomentumLabel"
	_sky_momentum_lbl.text = "⚡ +20% 3.0s"
	_sky_momentum_lbl.add_theme_font_size_override("font_size", 12)
	_sky_momentum_lbl.add_theme_color_override("font_color", Color(0.76, 0.98, 1.0))
	_apply_outline(_sky_momentum_lbl, 2)
	_sky_momentum_pill.add_child(_sky_momentum_lbl)

	# 4) Build Harmony Chip
	_harmony_tray_chip = PanelContainer.new()
	_harmony_tray_chip.name = "BuildHarmonyTrayChip"
	_harmony_tray_chip.custom_minimum_size = Vector2(96, 26)
	_harmony_tray_style = GhibliUI.make_slate_style(Color(0.165, 0.125, 0.215, 0.95), Color(1.0, 0.84, 0.34), 7, 2, 1, 7, 2)
	_harmony_tray_chip.add_theme_stylebox_override("panel", _harmony_tray_style)
	_harmony_tray_chip.visible = false
	_harmony_tray_chip.mouse_filter = Control.MOUSE_FILTER_PASS
	_unified_buff_tray.add_child(_harmony_tray_chip)
	_harmony_tray_lbl = Label.new()
	_harmony_tray_lbl.name = "BuildHarmonyTrayLabel"
	_harmony_tray_lbl.text = "✨ HARMONY"
	_harmony_tray_lbl.add_theme_font_size_override("font_size", 12)
	_harmony_tray_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.62))
	_apply_outline(_harmony_tray_lbl, 2)
	_harmony_tray_chip.add_child(_harmony_tray_lbl)

	# 5) Forge Ember-Rush Chip
	_ember_rush_tray_chip = PanelContainer.new()
	_ember_rush_tray_chip.name = "EmberRushTrayChip"
	_ember_rush_tray_chip.custom_minimum_size = Vector2(96, 26)
	_ember_rush_tray_style = GhibliUI.make_slate_style(Color(0.205, 0.112, 0.072, 0.95), Color(1.0, 0.56, 0.20), 7, 2, 1, 7, 2)
	_ember_rush_tray_chip.add_theme_stylebox_override("panel", _ember_rush_tray_style)
	_ember_rush_tray_chip.visible = false
	_ember_rush_tray_chip.mouse_filter = Control.MOUSE_FILTER_PASS
	_ember_rush_tray_chip.tooltip_text = GameConfig.tr_keyed("🔥 Forge Ember-Rush — +10% Move Speed + Next Shot Ignites!", "🔥 Forge Ember-Rush — +10% วิ่งไว + นัดหน้าติดไฟ!")
	_unified_buff_tray.add_child(_ember_rush_tray_chip)
	_ember_rush_tray_lbl = Label.new()
	_ember_rush_tray_lbl.name = "EmberRushTrayLabel"
	_ember_rush_tray_lbl.text = "🔥 12s"
	_ember_rush_tray_lbl.add_theme_font_size_override("font_size", 12)
	_ember_rush_tray_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.52))
	_apply_outline(_ember_rush_tray_lbl, 2)
	_ember_rush_tray_chip.add_child(_ember_rush_tray_lbl)

	# 6) Killstreak Champion Chip
	_champion_streak_pill = PanelContainer.new()
	_champion_streak_pill.name = "ChampionStreakPill"
	_champion_streak_pill.custom_minimum_size = Vector2(104, 26)
	_champion_streak_style = GhibliUI.make_slate_style(Color(0.245, 0.088, 0.092, 0.95), Color(1.0, 0.80, 0.24), 7, 2, 1, 7, 2)
	_champion_streak_pill.add_theme_stylebox_override("panel", _champion_streak_style)
	_champion_streak_pill.visible = false
	_champion_streak_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_champion_streak_pill.tooltip_text = GameConfig.tr_keyed("🔥 Undefeated Champion (3+ Killstreak) — +100 Max Armor, +10% Overcharge Gain & 120 Shards Bounty!", "🔥 แชมป์ไร้พ่าย (3+ Kills ติดต่อกัน) — +100 เกราะสูงสุด, +10% ชาร์จ Overcharge & ค่าหัว 120 Shards!")
	_unified_buff_tray.add_child(_champion_streak_pill)
	_champion_streak_lbl = Label.new()
	_champion_streak_lbl.name = "ChampionStreakLabel"
	_champion_streak_lbl.text = GameConfig.tr_keyed("🔥 Streak x3", "🔥 ไร้พ่าย x3")
	_champion_streak_lbl.add_theme_font_size_override("font_size", 12)
	_champion_streak_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.56))
	_apply_outline(_champion_streak_lbl, 2)
	_champion_streak_pill.add_child(_champion_streak_lbl)

	# 7) Duo Team Synergy [U] Chip
	_duo_synergy_pill = PanelContainer.new()
	_duo_synergy_pill.name = "DuoSynergyPill"
	_duo_synergy_pill.custom_minimum_size = Vector2(114, 26)
	_duo_synergy_style = GhibliUI.make_slate_style(Color(0.200, 0.112, 0.152, 0.95), Color(1.0, 0.74, 0.84), 7, 2, 1, 7, 2)
	_duo_synergy_pill.add_theme_stylebox_override("panel", _duo_synergy_style)
	_duo_synergy_pill.visible = false
	_duo_synergy_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_duo_synergy_pill.tooltip_text = GameConfig.tr_keyed("🤝 Duo Resonance [U] — Restores +250 HP & +250 Armor, +20% Overcharge, +12% DMG & +12% Speed for 10s!", "🤝 ประสานพลังคู่หู [U] — ฟื้น +250 HP & +250 เกราะ, +20% Overcharge, +12% DMG & +12% วิ่งไว 10 วิ!")
	_unified_buff_tray.add_child(_duo_synergy_pill)
	_duo_synergy_lbl = Label.new()
	_duo_synergy_lbl.name = "DuoSynergyLabel"
	_duo_synergy_lbl.text = GameConfig.tr_keyed("🤝 [U] Ready", "🤝 [U] พร้อม")
	_duo_synergy_lbl.add_theme_font_size_override("font_size", 12)
	_duo_synergy_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.74))
	_apply_outline(_duo_synergy_lbl, 2)
	_duo_synergy_pill.add_child(_duo_synergy_lbl)

	# 8) Festival Vigor Chip
	_festival_vigor_pill = PanelContainer.new()
	_festival_vigor_pill.name = "FestivalVigorPill"
	_festival_vigor_pill.custom_minimum_size = Vector2(104, 26)
	_festival_vigor_style = GhibliUI.make_slate_style(Color(0.228, 0.102, 0.118, 0.95), Color(1.0, 0.68, 0.36), 7, 2, 1, 7, 2)
	_festival_vigor_pill.add_theme_stylebox_override("panel", _festival_vigor_style)
	_festival_vigor_pill.visible = false
	_festival_vigor_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_festival_vigor_pill.tooltip_text = GameConfig.tr_keyed("🍜 Night Market Festival Vigor — +10% Fire Rate (CD x0.90) & +8% Move Speed for 30s!", "🍜 พลังเทศกาลตลาดค่ำ — ยิงไวขึ้น +10% (CD x0.90) & วิ่งไวขึ้น +8% นาน 30 วิ!")
	_unified_buff_tray.add_child(_festival_vigor_pill)
	_festival_vigor_lbl = Label.new()
	_festival_vigor_lbl.name = "FestivalVigorLabel"
	_festival_vigor_lbl.text = GameConfig.tr_keyed("🍜 Festival 30s", "🍜 เทศกาล 30s")
	_festival_vigor_lbl.add_theme_font_size_override("font_size", 12)
	_festival_vigor_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.66))
	_apply_outline(_festival_vigor_lbl, 2)
	_festival_vigor_pill.add_child(_festival_vigor_lbl)

	# 9) Sun Sphinx Solar Boon Chip
	_sun_sphinx_blessing_pill = PanelContainer.new()
	_sun_sphinx_blessing_pill.name = "SunSphinxBlessingPill"
	_sun_sphinx_blessing_pill.custom_minimum_size = Vector2(104, 26)
	_sun_sphinx_blessing_style = GhibliUI.make_slate_style(Color(0.196, 0.140, 0.056, 0.95), Color(1.0, 0.82, 0.24), 7, 2, 1, 7, 2)
	_sun_sphinx_blessing_pill.add_theme_stylebox_override("panel", _sun_sphinx_blessing_style)
	_sun_sphinx_blessing_pill.visible = false
	_sun_sphinx_blessing_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_sun_sphinx_blessing_pill.tooltip_text = GameConfig.tr_keyed("☀️ Sun Sphinx Solar Boon — +200 Permanent Max HP, -10% Skill Cooldowns & +12% Overcharge Gain!", "☀️ พรสฟิงซ์สุริยันโอเอซิส — +200 HP สูงสุดถาวร, ลดคูลดาวน์ทุกสกิล -10% & ชาร์จ Overcharge ไวขึ้น +12%!")
	_unified_buff_tray.add_child(_sun_sphinx_blessing_pill)
	_sun_sphinx_blessing_lbl = Label.new()
	_sun_sphinx_blessing_lbl.name = "SunSphinxBlessingLabel"
	_sun_sphinx_blessing_lbl.text = GameConfig.tr_keyed("☀️ Sun Sphinx Boon", "☀️ พรสฟิงซ์สุริยัน")
	_sun_sphinx_blessing_lbl.add_theme_font_size_override("font_size", 12)
	_sun_sphinx_blessing_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.56))
	_apply_outline(_sun_sphinx_blessing_lbl, 2)
	_sun_sphinx_blessing_pill.add_child(_sun_sphinx_blessing_lbl)

	# 10) Frost Wyrm Blessing Chip
	_frost_blessing_pill = PanelContainer.new()
	_frost_blessing_pill.name = "FrostWyrmBlessingPill"
	_frost_blessing_pill.custom_minimum_size = Vector2(104, 26)
	_frost_blessing_style = GhibliUI.make_slate_style(Color(0.082, 0.162, 0.204, 0.95), Color(0.38, 0.92, 1.0), 7, 2, 1, 7, 2)
	_frost_blessing_pill.add_theme_stylebox_override("panel", _frost_blessing_style)
	_frost_blessing_pill.visible = false
	_frost_blessing_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_frost_blessing_pill.tooltip_text = GameConfig.tr_keyed("❄️ Frostpeak Glacier Boon — +250 Permanent Max Armor & +18 Armor/s Out-of-Combat Regen!", "❄️ พรมังกรหิมะฟรอสต์พีค — +250 เกราะสูงสุดถาวร & ฟื้นเกราะ +18/วิ นอกการต่อสู้!")
	_unified_buff_tray.add_child(_frost_blessing_pill)
	_frost_blessing_lbl = Label.new()
	_frost_blessing_lbl.name = "FrostWyrmBlessingLabel"
	_frost_blessing_lbl.text = GameConfig.tr_keyed("❄️ Frost Wyrm Boon", "❄️ พรมังกรหิมะ")
	_frost_blessing_lbl.add_theme_font_size_override("font_size", 12)
	_frost_blessing_lbl.add_theme_color_override("font_color", Color(0.76, 0.97, 1.0))
	_apply_outline(_frost_blessing_lbl, 2)
	_frost_blessing_pill.add_child(_frost_blessing_lbl)

	# 11) Campfire Stew Feast Chip
	_camp_feast_pill = PanelContainer.new()
	_camp_feast_pill.name = "CampfireFeastPill"
	_camp_feast_pill.custom_minimum_size = Vector2(104, 26)
	_camp_feast_style = GhibliUI.make_slate_style(Color(0.184, 0.128, 0.072, 0.95), Color(1.0, 0.78, 0.28), 7, 2, 1, 7, 2)
	_camp_feast_pill.add_theme_stylebox_override("panel", _camp_feast_style)
	_camp_feast_pill.visible = false
	_camp_feast_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_camp_feast_pill.tooltip_text = GameConfig.tr_keyed("🍲 Warm Ghibli Stew — +150 Max Armor, +15 HP/s & +12 Armor/s Regen, and +8% Move Speed!", "🍲 สตูว์จิบลิอุ่นใจ — +150 เกราะสูงสุด, ฟื้น +15 HP/วิ & +12 เกราะ/วิ และวิ่งไว +8%!")
	_unified_buff_tray.add_child(_camp_feast_pill)
	_camp_feast_lbl = Label.new()
	_camp_feast_lbl.name = "CampfireFeastLabel"
	_camp_feast_lbl.text = GameConfig.tr_keyed("🍲 Ghibli Stew 40s", "🍲 สตูว์จิบลิ 40s")
	_camp_feast_lbl.add_theme_font_size_override("font_size", 12)
	_camp_feast_lbl.add_theme_color_override("font_color", Color(1.0, 0.93, 0.62))
	_apply_outline(_camp_feast_lbl, 2)
	_camp_feast_pill.add_child(_camp_feast_lbl)

	# 12) Round 79: Storm-Ward Elixir Overshield Chip
	_storm_ward_pill = PanelContainer.new()
	_storm_ward_pill.name = "StormWardElixirPill"
	_storm_ward_pill.custom_minimum_size = Vector2(96, 26)
	_storm_ward_style = GhibliUI.make_slate_style(Color(0.068, 0.168, 0.214, 0.95), Color(0.36, 0.96, 1.0), 7, 2, 1, 7, 2)
	_storm_ward_pill.add_theme_stylebox_override("panel", _storm_ward_style)
	_storm_ward_pill.visible = false
	_storm_ward_pill.mouse_filter = Control.MOUSE_FILTER_PASS
	_storm_ward_pill.tooltip_text = GameConfig.tr_keyed("🛡️ Storm-Ward Elixir — -40% Storm Damage for 12s + +200 Overshield!", "🛡️ น้ำยาต้านพายุ Storm-Ward Elixir — ลดดาเมจพายุ -40% นาน 12 วิ + โล่เสริม Overshield +200!")
	_unified_buff_tray.add_child(_storm_ward_pill)
	_storm_ward_lbl = Label.new()
	_storm_ward_lbl.name = "StormWardElixirLabel"
	_storm_ward_lbl.text = GameConfig.tr_keyed("🛡️ Storm-Ward 12s (+200)", "🛡️ ต้านพายุ 12s (+200)")
	_storm_ward_lbl.add_theme_font_size_override("font_size", 12)
	_storm_ward_lbl.add_theme_color_override("font_color", Color(0.68, 0.98, 1.0))
	_apply_outline(_storm_ward_lbl, 2)
	_storm_ward_pill.add_child(_storm_ward_lbl)

	# Wave 3: Universal Nausicaa Wind Glider HUD Prompt Pill above Skill Bar!
	_glider_prompt_panel = PanelContainer.new()
	_glider_prompt_panel.name = "GliderPromptPanel"
	_glider_prompt_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_glider_prompt_panel.offset_left = -190
	_glider_prompt_panel.offset_top = -208
	_glider_prompt_panel.offset_right = 190
	_glider_prompt_panel.offset_bottom = -178
	_glider_prompt_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SKY_CERULEAN, 9, 3, 1, 14, 4)
	_glider_prompt_panel.add_theme_stylebox_override("panel", _glider_prompt_style)
	_glider_prompt_panel.visible = false
	_glider_prompt_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_glider_prompt_panel)
	_glider_prompt_lbl = Label.new()
	_glider_prompt_lbl.name = "GliderPromptLabel"
	_glider_prompt_lbl.text = GameConfig.tr_keyed("🪽 Press [Space] to Deploy Wind Glider", "🪽 กด [Space] กางปีกเครื่องร่อน")
	_glider_prompt_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_glider_prompt_lbl.add_theme_font_size_override("font_size", 13)
	_glider_prompt_lbl.add_theme_color_override("font_color", Color(0.74, 0.96, 1.0))
	_apply_outline(_glider_prompt_lbl, 3)
	_glider_prompt_panel.add_child(_glider_prompt_lbl)

	# Round 56: Context-Aware Chicken & Mounted Action HUD Banner above Skill/Overcharge Bar!
	_form_action_banner = PanelContainer.new()
	_form_action_banner.name = "FormActionBanner"
	_form_action_banner.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_form_action_banner.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_form_action_banner.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_form_action_banner.offset_left = -224
	_form_action_banner.offset_top = -176
	_form_action_banner.offset_right = 224
	_form_action_banner.offset_bottom = -146
	_form_action_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.SKY_CERULEAN, 9, 3, 1, 10, 4)
	_form_action_banner.add_theme_stylebox_override("panel", _form_action_style)
	_form_action_banner.visible = false
	_form_action_banner.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_form_action_banner)
	_form_action_lbl = Label.new()
	_form_action_lbl.name = "FormActionLabel"
	_form_action_lbl.text = ""
	_form_action_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_form_action_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_form_action_lbl.add_theme_font_size_override("font_size", 12)
	_form_action_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_form_action_lbl, 2)
	_form_action_banner.add_child(_form_action_lbl)

	# Centered Action Channel Progress Bar (Potion 1.15s / Mount 0.75s / Regional Shrine 1.5s) — cleanly below Crosshair!
	_channel_panel = PanelContainer.new()
	_channel_panel.name = "ChannelProgressBarPanel"
	_channel_panel.set_anchors_preset(Control.PRESET_CENTER)
	_channel_panel.offset_left = -156
	_channel_panel.offset_top = 48
	_channel_panel.offset_right = 156
	_channel_panel.offset_bottom = 94
	_channel_style = GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.HONEY_GOLD, 9, 3, 1, 10, 5)
	_channel_panel.add_theme_stylebox_override("panel", _channel_style)
	_channel_panel.visible = false
	_channel_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_channel_panel)
	var ch_vb := VBoxContainer.new()
	ch_vb.add_theme_constant_override("separation", 3)
	ch_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_channel_panel.add_child(ch_vb)
	_channel_lbl = Label.new()
	_channel_lbl.name = "ChannelProgressLabel"
	_channel_lbl.text = GameConfig.tr_keyed("Channeling...", "กำลังใช้งาน...")
	_channel_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_channel_lbl.add_theme_font_size_override("font_size", 12)
	_channel_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_channel_lbl, 2)
	ch_vb.add_child(_channel_lbl)
	_channel_bar = ProgressBar.new()
	_channel_bar.name = "ChannelProgressBar"
	_channel_bar.custom_minimum_size = Vector2(280, 10)
	_channel_bar.min_value = 0.0
	_channel_bar.max_value = 1.0
	_channel_bar.value = 0.0
	_channel_bar.show_percentage = false
	_channel_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var ch_bg := StyleBoxFlat.new()
	ch_bg.bg_color = Color(0.08, 0.11, 0.10, 0.92)
	ch_bg.set_corner_radius_all(5)
	_channel_fill = StyleBoxFlat.new()
	_channel_fill.bg_color = GhibliUI.HONEY_GOLD
	_channel_fill.set_corner_radius_all(5)
	_channel_bar.add_theme_stylebox_override("background", ch_bg)
	_channel_bar.add_theme_stylebox_override("fill", _channel_fill)
	ch_vb.add_child(_channel_bar)

	# Collapsible [H] Dynamic InputMap Keybind Cheat-Sheet (Top-Center below Compass, clear of Crosshair & Bottom Skill Bar!)
	_quick_help_panel = PanelContainer.new()
	_quick_help_panel.name = "QuickHelpBar"
	_quick_help_panel.z_index = 5
	_quick_help_panel.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_quick_help_panel.offset_left = -384
	_quick_help_panel.offset_top = 62
	_quick_help_panel.offset_right = 384
	_quick_help_panel.offset_bottom = 62
	_quick_help_panel.custom_minimum_size = Vector2(768, 0)
	_quick_help_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.102, 0.138, 0.125, 0.94), GhibliUI.BRASS, 10, 3, 1, 12, 6))
	_quick_help_panel.visible = false
	_quick_help_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_quick_help_panel)
	_quick_help_lbl = Label.new()
	_quick_help_lbl.name = "QuickHelpDynamicLabel"
	_quick_help_lbl.text = ""
	_quick_help_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_quick_help_lbl.add_theme_font_size_override("font_size", 12)
	_quick_help_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_quick_help_lbl, 2)
	_quick_help_panel.add_child(_quick_help_lbl)

	# Round 65/66: Compact Target Health, Armor & Primed Element Micro-Preview Bar (296x42px, dynamically below TopCompassBar & any Top-Center banners!)
	_target_preview_panel = PanelContainer.new()
	_target_preview_panel.name = "TargetPreviewPanel"
	_target_preview_panel.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_target_preview_panel.offset_left = -148
	_target_preview_panel.offset_top = 64
	_target_preview_panel.offset_right = 148
	_target_preview_panel.offset_bottom = 106
	_target_preview_panel.custom_minimum_size = Vector2(296, 42)
	_target_preview_style = GhibliUI.make_slate_style(Color(0.098, 0.132, 0.122, 0.94), GhibliUI.BRASS, 8, 3, 1, 8, 3)
	_target_preview_panel.add_theme_stylebox_override("panel", _target_preview_style)
	_target_preview_panel.visible = false
	_target_preview_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_target_preview_panel)

	var tp_vb := VBoxContainer.new()
	tp_vb.add_theme_constant_override("separation", 2)
	tp_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_target_preview_panel.add_child(tp_vb)

	var tp_hdr := HBoxContainer.new()
	tp_hdr.add_theme_constant_override("separation", 5)
	tp_hdr.custom_minimum_size = Vector2(280, 16)
	tp_hdr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tp_vb.add_child(tp_hdr)

	_target_class_badge = PanelContainer.new()
	_target_class_badge.name = "TargetClassBadge"
	_target_class_style = GhibliUI.make_slate_style(Color(0.145, 0.185, 0.165, 0.98), GhibliUI.HONEY_GOLD, 4, 1, 1, 4, 0)
	_target_class_badge.add_theme_stylebox_override("panel", _target_class_style)
	_target_class_badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_target_class_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tp_hdr.add_child(_target_class_badge)
	_target_class_lbl = Label.new()
	_target_class_lbl.name = "TargetClassLabel"
	_target_class_lbl.text = "⚔️ WAR"
	_target_class_lbl.add_theme_font_size_override("font_size", 12)
	_target_class_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.72))
	_apply_outline(_target_class_lbl, 2)
	_target_class_badge.add_child(_target_class_lbl)

	_target_name_lbl = Label.new()
	_target_name_lbl.name = "TargetNameLabel"
	_target_name_lbl.text = "Target"
	_target_name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_target_name_lbl.clip_text = true
	_target_name_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_target_name_lbl.add_theme_font_size_override("font_size", 12)
	_target_name_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_target_name_lbl, 2)
	tp_hdr.add_child(_target_name_lbl)

	_target_prime_badge = PanelContainer.new()
	_target_prime_badge.name = "TargetPrimeBadge"
	_target_prime_style = GhibliUI.make_slate_style(Color(0.11, 0.16, 0.19, 0.96), Color(0.42, 0.90, 1.0), 4, 1, 1, 4, 0)
	_target_prime_badge.add_theme_stylebox_override("panel", _target_prime_style)
	_target_prime_badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_target_prime_badge.visible = false
	_target_prime_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tp_hdr.add_child(_target_prime_badge)
	_target_prime_lbl = Label.new()
	_target_prime_lbl.name = "TargetPrimeLabel"
	_target_prime_lbl.text = "❄️ Frost"
	_target_prime_lbl.add_theme_font_size_override("font_size", 12)
	_target_prime_lbl.add_theme_color_override("font_color", Color(0.84, 0.97, 1.0))
	_apply_outline(_target_prime_lbl, 2)
	_target_prime_badge.add_child(_target_prime_lbl)

	_target_dmg_lbl = Label.new()
	_target_dmg_lbl.name = "TargetDamageLabel"
	_target_dmg_lbl.text = "-0"
	_target_dmg_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_target_dmg_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_target_dmg_lbl.add_theme_font_size_override("font_size", 12)
	_target_dmg_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.44))
	_apply_outline(_target_dmg_lbl, 2)
	tp_hdr.add_child(_target_dmg_lbl)

	var tp_bars := VBoxContainer.new()
	tp_bars.add_theme_constant_override("separation", 2)
	tp_bars.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tp_vb.add_child(tp_bars)

	_target_arm_bar = ProgressBar.new()
	_target_arm_bar.name = "TargetArmorBar"
	_target_arm_bar.custom_minimum_size = Vector2(280, 5)
	_target_arm_bar.max_value = 1500.0
	_target_arm_bar.value = 1500.0
	_target_arm_bar.show_percentage = false
	_target_arm_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_target_arm_bg = StyleBoxFlat.new()
	_target_arm_bg.bg_color = Color(0.08, 0.11, 0.10, 0.92)
	_target_arm_bg.set_corner_radius_all(2)
	_target_arm_fill = StyleBoxFlat.new()
	_target_arm_fill.bg_color = GhibliUI.SKY_CERULEAN
	_target_arm_fill.set_corner_radius_all(2)
	_target_arm_bar.add_theme_stylebox_override("background", _target_arm_bg)
	_target_arm_bar.add_theme_stylebox_override("fill", _target_arm_fill)
	tp_bars.add_child(_target_arm_bar)

	_target_hp_bar = ProgressBar.new()
	_target_hp_bar.name = "TargetHpBar"
	_target_hp_bar.custom_minimum_size = Vector2(280, 6)
	_target_hp_bar.max_value = 1500.0
	_target_hp_bar.value = 1500.0
	_target_hp_bar.show_percentage = false
	_target_hp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tp_hp_bg := StyleBoxFlat.new()
	tp_hp_bg.bg_color = Color(0.08, 0.11, 0.10, 0.92)
	tp_hp_bg.set_corner_radius_all(2)
	_target_hp_fill = StyleBoxFlat.new()
	_target_hp_fill.bg_color = GhibliUI.SAGE_EMERALD
	_target_hp_fill.set_corner_radius_all(2)
	_target_hp_bar.add_theme_stylebox_override("background", tp_hp_bg)
	_target_hp_bar.add_theme_stylebox_override("fill", _target_hp_fill)
	tp_bars.add_child(_target_hp_bar)

	# Round 67: Storm Safe-Zone Directional Guide Pill (compact violet-gold pill dynamically placed below Compass / Banners / QuickHelp / TargetPreview)
	_safe_zone_guide_panel = PanelContainer.new()
	_safe_zone_guide_panel.name = "SafeZoneGuidePanel"
	_safe_zone_guide_panel.set_anchors_preset(Control.PRESET_CENTER_TOP)
	_safe_zone_guide_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_safe_zone_guide_panel.offset_left = -140
	_safe_zone_guide_panel.offset_top = 64
	_safe_zone_guide_panel.offset_right = 140
	_safe_zone_guide_panel.offset_bottom = 90
	_safe_zone_guide_panel.custom_minimum_size = Vector2(220, 26)
	_safe_zone_guide_style = GhibliUI.make_slate_style(Color(0.145, 0.105, 0.212, 0.93), Color(0.86, 0.64, 1.0).lerp(GhibliUI.HONEY_GOLD, 0.42), 8, 3, 1, 10, 3)
	_safe_zone_guide_panel.add_theme_stylebox_override("panel", _safe_zone_guide_style)
	_safe_zone_guide_panel.visible = false
	_safe_zone_guide_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_safe_zone_guide_panel)
	_safe_zone_guide_lbl = Label.new()
	_safe_zone_guide_lbl.name = "SafeZoneGuideLabel"
	_safe_zone_guide_lbl.text = GameConfig.tr_keyed("🌀 Safe Zone 0m ↑", "🌀 เข้าวงปลอดภัย 0 ม. ↑")
	_safe_zone_guide_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_safe_zone_guide_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_safe_zone_guide_lbl.add_theme_font_size_override("font_size", 12)
	_safe_zone_guide_lbl.add_theme_color_override("font_color", Color(0.96, 0.88, 1.0))
	_apply_outline(_safe_zone_guide_lbl, 2)
	_safe_zone_guide_panel.add_child(_safe_zone_guide_lbl)

	# Round 67: Off-Screen Duo Partner Edge Indicator (emerald-gold pill clamped neatly inside 48px viewport margins avoiding HUD bars)
	_partner_edge_indicator = PanelContainer.new()
	_partner_edge_indicator.name = "PartnerEdgeIndicator"
	_partner_edge_indicator.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_partner_edge_indicator.custom_minimum_size = Vector2(126, 26)
	_partner_edge_style = GhibliUI.make_slate_style(Color(0.082, 0.168, 0.136, 0.94), GhibliUI.SAGE_EMERALD.lerp(GhibliUI.HONEY_GOLD, 0.48), 9, 3, 1, 10, 3)
	_partner_edge_indicator.add_theme_stylebox_override("panel", _partner_edge_style)
	_partner_edge_indicator.visible = false
	_partner_edge_indicator.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_partner_edge_indicator)
	_partner_edge_lbl = Label.new()
	_partner_edge_lbl.name = "PartnerEdgeLabel"
	_partner_edge_lbl.text = GameConfig.tr_keyed("🤝 Partner 0m ↑", "🤝 คู่หู 0m ↑")
	_partner_edge_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_partner_edge_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_partner_edge_lbl.add_theme_font_size_override("font_size", 12)
	_partner_edge_lbl.add_theme_color_override("font_color", Color(0.84, 1.0, 0.86))
	_apply_outline(_partner_edge_lbl, 2)
	_partner_edge_indicator.add_child(_partner_edge_lbl)

	# Round 67: Floating Loot Pickup Toast Stack (bottom-right above Campfire [B] card, max 3 items, 2.2s smooth fade)
	_loot_toast_container = VBoxContainer.new()
	_loot_toast_container.name = "LootToastContainer"
	_loot_toast_container.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_loot_toast_container.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_loot_toast_container.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_loot_toast_container.offset_left = -326
	_loot_toast_container.offset_top = -196
	_loot_toast_container.offset_right = -16
	_loot_toast_container.offset_bottom = -96
	_loot_toast_container.alignment = BoxContainer.ALIGNMENT_END
	_loot_toast_container.add_theme_constant_override("separation", 3)
	_loot_toast_container.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_loot_toast_container)

	# Interaction Prompt Pill cleanly above Buff Pill
	_prompt_panel = PanelContainer.new()
	_prompt_panel.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	_prompt_panel.offset_left = -240
	_prompt_panel.offset_top = -238
	_prompt_panel.offset_right = 240
	_prompt_panel.offset_bottom = -196
	_prompt_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.HONEY_GOLD, 10, 3, 1, 14, 6))
	_prompt_panel.visible = false
	_prompt_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_prompt_panel)
	_prompt_lbl = Label.new()
	_prompt_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt_lbl.add_theme_font_size_override("font_size", 15)
	_prompt_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(_prompt_lbl, 3)
	var prompt_vb := VBoxContainer.new()
	prompt_vb.add_theme_constant_override("separation", 0)
	_prompt_panel.add_child(prompt_vb)
	prompt_vb.add_child(_prompt_lbl)
	_prompt_cmp_lbl = _prompt_lbl.duplicate() as Label
	prompt_vb.add_child(_prompt_cmp_lbl)

	# 3-Card Tactical Match Perk Draft Panel (Left-Mid off center Crosshair, 720p-safe, [3]/[4]/[5] or Alt+Click!)
	_perk_draft_panel = PanelContainer.new()
	_perk_draft_panel.name = "PerkDraftPanel"
	_perk_draft_panel.set_anchors_preset(Control.PRESET_CENTER_LEFT)
	_perk_draft_panel.offset_left = 14
	_perk_draft_panel.offset_top = -114
	_perk_draft_panel.offset_right = 290
	_perk_draft_panel.offset_bottom = 114
	_perk_draft_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 10, 10, 8, Color(0.976, 0.945, 0.886, 0.96), 2))
	_perk_draft_panel.visible = false
	add_child(_perk_draft_panel)
	var pd_vb := VBoxContainer.new()
	pd_vb.add_theme_constant_override("separation", 5)
	_perk_draft_panel.add_child(pd_vb)
	var pd_hdr := Label.new()
	_perk_draft_hdr_lbl = pd_hdr
	pd_hdr.text = GameConfig.tr_ui("hud_perk_draft_hdr")
	pd_hdr.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pd_hdr.add_theme_font_size_override("font_size", 12)
	pd_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	pd_vb.add_child(pd_hdr)
	var pd_col := VBoxContainer.new()
	pd_col.add_theme_constant_override("separation", 5)
	pd_vb.add_child(pd_col)
	_perk_draft_btns.clear()
	for pi in range(3):
		var pbtn := Button.new()
		pbtn.name = "PerkPickBtn_%d" % (3 + pi)
		pbtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pbtn.custom_minimum_size = Vector2(252, 54)
		pbtn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		pbtn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		pbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(pbtn, "slate", 8, 8, 4)
		var idx_cap := pi
		pbtn.pressed.connect(func():
			if is_instance_valid(_player) and idx_cap < _player.perk_choices.size():
				_player.select_match_perk(_player.perk_choices[idx_cap])
		)
		pd_col.add_child(pbtn)
		_perk_draft_btns.append(pbtn)

	# 6-Slice Radial Emote Wheel ([T] Hold/Tap)
	_emote_wheel = EmoteWheelView.new()
	_emote_wheel.name = "EmoteWheelView"
	_emote_wheel.set_anchors_preset(Control.PRESET_CENTER)
	_emote_wheel.offset_left = -170
	_emote_wheel.offset_top = -170
	_emote_wheel.offset_right = 170
	_emote_wheel.offset_bottom = 170
	add_child(_emote_wheel)

	# 4-Way Tactical Ping Wheel ([G] Hold >= 0.18s)
	_ping_wheel = PingWheelView.new()
	_ping_wheel.name = "PingWheelView"
	_ping_wheel.set_anchors_preset(Control.PRESET_CENTER)
	_ping_wheel.offset_left = -180
	_ping_wheel.offset_top = -180
	_ping_wheel.offset_right = 180
	_ping_wheel.offset_bottom = 180
	add_child(_ping_wheel)

	var raw_saved_ph: Variant = GameConfig.get("show_perf_hud")
	_perf_hud_visible = bool(raw_saved_ph) if raw_saved_ph != null else false

	# Optional FPS & Perf Mini-Badge (tucked cleanly beside VaultKeyBadge above Hero Card — 0 overlap at 720p & 1080p!)
	_perf_hud_panel = PanelContainer.new()
	_perf_hud_panel.name = "PerfHudPanel"
	_perf_hud_panel.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_perf_hud_panel.grow_horizontal = Control.GROW_DIRECTION_END
	_perf_hud_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_perf_hud_panel.offset_left = 14
	_perf_hud_panel.offset_top = -274
	_perf_hud_panel.offset_right = 210
	_perf_hud_panel.offset_bottom = -236
	_perf_hud_panel.custom_minimum_size = Vector2(178, 38)
	_perf_hud_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.095, 0.130, 0.118, 0.90), GhibliUI.BRASS, 7, 2, 1, 7, 3))
	_perf_hud_panel.visible = _perf_hud_visible
	_perf_hud_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_perf_hud_panel)
	_perf_hud_lbl = Label.new()
	_perf_hud_lbl.name = "PerfHudLabel"
	_perf_hud_lbl.text = "⚡ 60 FPS\n🌿 Culled: 0 • ✨ FX: 0/0"
	_perf_hud_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_perf_hud_lbl.add_theme_font_size_override("font_size", 12)
	_perf_hud_lbl.add_theme_color_override("font_color", Color(0.92, 0.98, 0.86))
	_apply_outline(_perf_hud_lbl, 2)
	_perf_hud_panel.add_child(_perf_hud_lbl)

	_build_map_overlay()
	_build_pause_overlay()
	_build_result_overlay()
	_refresh_dynamic_keybinds()
	_update_practice_sandbox_panel()
	_update_duel_scoreboard_panel()


func _build_potion_tile(key_str: String, icon_name: String, cap_text: String, accent: Color) -> Dictionary:
	var wrap := PanelContainer.new()
	wrap.custom_minimum_size = Vector2(118, 44)
	wrap.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, accent, 8, 2, 1, 5, 3))
	wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 5)
	wrap.add_child(row)

	var sock := Control.new()
	sock.custom_minimum_size = Vector2(36, 36)
	row.add_child(sock)
	var bg := ColorRect.new()
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.color = GhibliUI.TIMBER_DARK
	sock.add_child(bg)
	var tr := TextureRect.new()
	tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tr.offset_left = 2
	tr.offset_top = 2
	tr.offset_right = -2
	tr.offset_bottom = -2
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	tr.texture = _get_ui_tex(icon_name)
	sock.add_child(tr)
	var bez := BeveledSocketFrame.new()
	bez.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bez.frame_color = accent
	bez.corner_size = 5.0
	bez.show_rivets = false
	sock.add_child(bez)

	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	info.add_theme_constant_override("separation", 0)
	row.add_child(info)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 3)
	info.add_child(top)
	var k_lbl := Label.new()
	k_lbl.text = key_str
	k_lbl.add_theme_font_size_override("font_size", 12)
	k_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.50))
	_apply_outline(k_lbl, 2)
	top.add_child(k_lbl)
	var cnt := Label.new()
	cnt.text = "x1"
	cnt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cnt.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	cnt.add_theme_font_size_override("font_size", 13)
	cnt.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(cnt, 2)
	top.add_child(cnt)
	var sub := Label.new()
	sub.text = cap_text
	sub.add_theme_font_size_override("font_size", 12)
	sub.add_theme_color_override("font_color", Color(0.92, 0.90, 0.84))
	_apply_outline(sub, 2)
	info.add_child(sub)

	return {"root": wrap, "bezel": bez, "count": cnt, "key_lbl": k_lbl, "cap_lbl": sub}


func _make_ability_card(parent_box: HBoxContainer, accent: Color, slot_kind: String, key_text: String) -> Dictionary:
	var card := Control.new()
	card.custom_minimum_size = Vector2(96, 84) if slot_kind == "tactical" else Vector2(76, 84)
	card.mouse_filter = Control.MOUSE_FILTER_PASS
	parent_box.add_child(card)

	var style := StyleBoxFlat.new()
	style.bg_color = GhibliUI.TIMBER_DARK
	style.border_color = accent

	var vb := VBoxContainer.new()
	vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_theme_constant_override("separation", 2)
	vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	card.add_child(vb)

	var sock_wrap := CenterContainer.new()
	sock_wrap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vb.add_child(sock_wrap)

	var sock_box := Control.new()
	sock_box.custom_minimum_size = Vector2(56, 56)
	sock_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sock_wrap.add_child(sock_box)

	var icon_view := AbilityIconView.new()
	icon_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	icon_view.slot_kind = slot_kind
	icon_view.accent_color = accent
	icon_view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sock_box.add_child(icon_view)

	# High-Contrast Espresso & Aged-Brass Keycap Chip
	var kbadge := PanelContainer.new()
	var ksb := StyleBoxFlat.new()
	ksb.bg_color = Color(0.110, 0.086, 0.068, 0.98)
	ksb.border_color = GhibliUI.BRASS
	ksb.set_border_width_all(1)
	ksb.set_corner_radius_all(4)
	ksb.content_margin_left = 5
	ksb.content_margin_right = 5
	ksb.content_margin_top = 0
	ksb.content_margin_bottom = 1
	kbadge.add_theme_stylebox_override("panel", ksb)
	kbadge.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	kbadge.offset_left = -24
	kbadge.offset_right = 24
	kbadge.offset_top = -14
	kbadge.offset_bottom = 3
	kbadge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sock_box.add_child(kbadge)

	var klbl := Label.new()
	klbl.text = key_text
	klbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	klbl.add_theme_font_size_override("font_size", 12)
	klbl.add_theme_color_override("font_color", Color(0.992, 0.965, 0.886))
	_apply_outline(klbl, 3, Color(0.055, 0.045, 0.035, 1.0))
	kbadge.add_child(klbl)

	var bar := ProgressBar.new()
	bar.custom_minimum_size = Vector2(54, 4)
	bar.max_value = 1.0
	bar.value = 1.0
	bar.show_percentage = false
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(0.110, 0.145, 0.129, 0.96)
	bg.set_corner_radius_all(2)
	var fill := StyleBoxFlat.new()
	fill.bg_color = accent
	fill.set_corner_radius_all(2)
	bar.add_theme_stylebox_override("background", bg)
	bar.add_theme_stylebox_override("fill", fill)
	vb.add_child(bar)

	var lbl := Label.new()
	lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lbl.clip_text = true
	lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lbl.add_theme_font_size_override("font_size", 12)
	_apply_outline(lbl, 2)
	vb.add_child(lbl)

	return {"card": card, "style": style, "icon": icon_view, "label": lbl, "key_lbl": klbl, "bar": bar, "fill": fill, "was_ready": true}


func _make_bar(col: Color, width: int, height: int) -> ProgressBar:
	return GhibliUI.make_storybook_progress_bar(col, width, height, true)


func _map_c() -> HudMapAndStampController:
	if _map_ctrl == null:
		_map_ctrl = HudMapAndStampController.new(self)
	return _map_ctrl


func _res_c() -> HudMatchResultController:
	if _result_ctrl == null:
		_result_ctrl = HudMatchResultController.new(self)
	return _result_ctrl


func _build_map_overlay() -> void:
	_map_c().build_map_overlay(FullMapView.new())


static func _format_event_label(ev: InputEvent) -> String:
	if ev is InputEventMouseButton:
		match (ev as InputEventMouseButton).button_index:
			MOUSE_BUTTON_LEFT: return GameConfig.tr_keyed("LMB", "คลิกซ้าย")
			MOUSE_BUTTON_RIGHT: return GameConfig.tr_keyed("RMB", "คลิกขวา")
			MOUSE_BUTTON_MIDDLE: return GameConfig.tr_keyed("MMB", "คลิกกลาง")
			_: return "Mouse"
	if ev is InputEventKey:
		var kev := ev as InputEventKey
		var kc: Key = kev.physical_keycode if kev.physical_keycode != KEY_NONE else kev.keycode
		match kc:
			KEY_SPACE: return "Space"
			KEY_SHIFT: return "Shift"
			KEY_CTRL: return "Ctrl"
			KEY_ALT: return "Alt"
			KEY_ESCAPE: return "ESC"
			KEY_TAB: return "Tab"
			KEY_CAPSLOCK: return "CapsLock"
			KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT: return ""
			_:
				var s := OS.get_keycode_string(kc)
				return s if not s.is_empty() else ""
	return ""


static func _format_action_keys(action_name: String, fallback: String = "") -> String:
	if not InputMap.has_action(action_name):
		return fallback
	var parts: Array[String] = []
	for ev in InputMap.action_get_events(action_name):
		var lbl := _format_event_label(ev)
		if not lbl.is_empty() and not (lbl in parts):
			parts.append(lbl)
	if parts.is_empty():
		return fallback
	return "/".join(parts)


static func _build_keybind_groups() -> Array[Dictionary]:
	var is_en: bool = (GameConfig.ui_language == "en")
	var move_wasd := "%s%s%s%s" % [
		_format_action_keys("move_forward", "W"),
		_format_action_keys("move_left", "A"),
		_format_action_keys("move_back", "S"),
		_format_action_keys("move_right", "D")
	]
	if is_en:
		return [
			{
				"title": GameConfig.tr_ui("hud_kb_grp_move", "🏃 Movement"),
				"items": [
					"[%s] Move" % move_wasd,
					"[%s] Jump / Glider / Zipline • [%s] Crouch / Wind-Slide" % [_format_action_keys("jump", "Space"), _format_action_keys("tactical_slide", "Ctrl")],
					"[%s] Summon Mount" % _format_action_keys("mount", "Z"),
					"[%s] Scenic Walk" % _format_action_keys("walk_toggle", "Caps"),
					"[%s] Swap Camera Shoulder" % _format_action_keys("camera_shoulder", "Y/~")
				]
			},
			{
				"title": GameConfig.tr_ui("hud_kb_grp_combat", "⚔️ Combat & Skills"),
				"items": [
					"[LMB] Attack • [RMB] Aim (ADS)",
					"[%s] Move Skill • [%s] Combat Skill • [%s] Class Special" % [_format_action_keys("ability_movement", "Shift"), _format_action_keys("ability_combat", "Q"), _format_action_keys("tactical_special", "F")],
					"[%s] Rune • [%s] Overcharge Ult • [3/4/5] Draft Perk" % [_format_action_keys("ability_rune", "C"), _format_action_keys("ability_overcharge", "R")]
				]
			},
			{
				"title": GameConfig.tr_ui("hud_kb_grp_forms", "🐥 Chicken & 🐴 Mount"),
				"items": [
					"Chicken: [LMB] Peck • [%s] Dash • [%s] Egg Bomb" % [_format_action_keys("ability_movement", "Shift"), _format_action_keys("ability_combat", "Q")],
					"Mount: [LMB] Kick • [%s] Sprint • [%s] Dismount Leap" % [_format_action_keys("ability_movement", "Shift"), _format_action_keys("ability_combat", "Q")]
				]
			},
			{
				"title": GameConfig.tr_ui("hud_kb_grp_items", "🔥 Items & Forge"),
				"items": [
					"[%s] Interact / Chest / Forge / Shrine / Zipline / Fish" % _format_action_keys("interact", "E"),
					"[%s] Disenchant (Hold = Sweep)" % _format_action_keys("disenchant", "X"),
					"[%s] HP Pot • [%s] Armor Pot • [%s] Campfire / Hold Anvil" % [_format_action_keys("potion_hp", "1"), _format_action_keys("potion_armor", "2"), _format_action_keys("deploy_campfire", "B")]
				]
			},
			{
				"title": GameConfig.tr_ui("hud_kb_grp_team", "🗺️ Team & Map"),
				"items": [
					"[%s] Island Map (3 Presets)" % _format_action_keys("toggle_map", "M/Tab"),
					"[%s] Smart Ping Wheel (5-Way) • [%s] Duo Synergy • [%s] Emote" % [_format_action_keys("ping", "G"), _format_action_keys("duo_synergy", "U"), _format_action_keys("emote", "T")],
					"[%s] Quick Help • [%s] Photo Mode • [ESC] Pause" % [_format_action_keys("quick_help", "H"), _format_action_keys("photo_mode", "F9")]
				]
			}
		]
	return [
		{
			"title": GameConfig.tr_ui("hud_kb_grp_move", "🏃 การเคลื่อนที่ (Movement)"),
			"items": [
				"[%s] เดิน" % move_wasd,
				"[%s] กระโดด / กางปีก / ดีดตัวสลิง • [%s] สไลด์สายลม (ลงเนิน +28%%)" % [_format_action_keys("jump", "Space"), _format_action_keys("tactical_slide", "Ctrl/V")],
				"[%s] เรียกม้าศึก" % _format_action_keys("mount", "Z"),
				"[%s] เดินช้าชมวิว" % _format_action_keys("walk_toggle", "CapsLock"),
				"[%s] กดค้างเดินช้าม้า" % _format_action_keys("mount_walk", "Alt/Ctrl"),
				"[%s] สลับมุมไหล่กล้อง (ซ้าย/ขวา)" % ("Y / ~" if GameConfig.get_action_key_label("camera_shoulder") == "Y" else GameConfig.get_action_key_label("camera_shoulder"))
			]
		},
		{
			"title": GameConfig.tr_ui("hud_kb_grp_combat", "⚔️ ต่อสู้ & สกิล (Combat)"),
			"items": [
				"[%s] โจมตี" % _format_action_keys("fire", "คลิกซ้าย"),
				"[%s] เล็ง (ADS)" % _format_action_keys("aim", "คลิกขวา"),
				"[%s] สกิลเคลื่อนที่" % _format_action_keys("ability_movement", "Shift"),
				"[%s] สกิลต่อสู้" % _format_action_keys("ability_combat", "Q"),
				"[%s] สกิลยุทธวิธีประจำคลาส" % _format_action_keys("tactical_special", "F"),
				"[%s] สกิลรูน" % _format_action_keys("ability_rune", "C"),
				"[%s] ท่าไม้ตาย Overcharge" % _format_action_keys("ability_overcharge", "R"),
				"[%s/%s/%s] เลือก Perk" % [
					_format_action_keys("perk_pick_1", "3"),
					_format_action_keys("perk_pick_2", "4"),
					_format_action_keys("perk_pick_3", "5")
				]
			]
		},
		{
			"title": GameConfig.tr_ui("hud_kb_grp_forms", "🐥 โหมดไก่ & 🐴 ขี่ม้าแคระ"),
			"items": [
				"ไก่ [%s] จิกไล่" % _format_action_keys("fire", "คลิกซ้าย"),
				"ไก่ [%s] พุ่งหนี" % _format_action_keys("ability_movement", "Shift"),
				"ไก่ [%s] ไข่ดาวระเบิดขน" % _format_action_keys("ability_combat", "Q"),
				"ม้า [%s] เตะสะบัด (กระเด็น + ลม)" % _format_action_keys("fire", "คลิกซ้าย"),
				"ม้า [%s] เร่งฝีเท้า" % _format_action_keys("ability_movement", "Shift"),
				"ม้า [%s] พุ่งลงหลังม้า" % _format_action_keys("ability_combat", "Q")
			]
		},
		{
			"title": GameConfig.tr_ui("hud_kb_grp_items", "🔥 ไอเทมและเตาหลอม"),
			"items": [
				"[%s] เก็บของ/เปิดหีบ/Forge/ศาลเจ้า/Zipline/ตกปลา" % _format_action_keys("interact", "E"),
				"[%s] ย่อยของ • [%s ค้าง] กวาดย่อย" % [_format_action_keys("disenchant", "X"), _format_action_keys("disenchant", "X")],
				"[%s] ยา HP • [%s] ยาเกราะ • [%s] กองไฟ" % [_format_action_keys("potion_hp", "1"), _format_action_keys("potion_armor", "2"), _format_action_keys("deploy_campfire", "B")]
			]
		},
		{
			"title": GameConfig.tr_ui("hud_kb_grp_team", "🗺️ ทีมและแผนที่"),
			"items": [
				"[%s] แผนที่ 3 โหมด" % _format_action_keys("toggle_map", "M/Tab"),
				"[%s กด/ค้าง] ปักหมุดอัจฉริยะ 5 ทิศ (รวม 🧪 ขอ/แบ่งยา)" % GameConfig.get_action_key_label("ping"),
				"[%s] ประสานพลังคู่หู • [%s] วงล้อ Emote/ชมอาวุธ" % [_format_action_keys("duo_synergy", "U"), _format_action_keys("emote", "T")],
				"[%s] คู่มือ • [%s] ซ่อน HUD • [%s] พักเกม" % [
					_format_action_keys("quick_help", "H"),
					_format_action_keys("photo_mode", "F9"),
					_format_action_keys("pause", "ESC")
				]
			]
		}
	]


func _sync_hud_keycap_labels() -> void:
	# Round 84: Sync ALL live HUD keycaps dynamically whenever custom_keybinds change!
	var slot_actions := ["ability_movement", "ability_combat", "ability_rune", "mount", "ping"]
	for i in range(mini(_ab_cards.size(), slot_actions.size())):
		var kl: Label = _ab_cards[i].get("key_lbl", null) as Label
		if is_instance_valid(kl):
			kl.text = GameConfig.get_action_key_label(slot_actions[i])
	if not _ab_tactical_card.is_empty():
		var tkl: Label = _ab_tactical_card.get("key_lbl", null) as Label
		if is_instance_valid(tkl):
			tkl.text = GameConfig.get_action_key_label("tactical_special")
	if _hp_pot_key_lbl != null and is_instance_valid(_hp_pot_key_lbl):
		_hp_pot_key_lbl.text = "[%s]" % GameConfig.get_action_key_label("potion_hp")
	if _arm_pot_key_lbl != null and is_instance_valid(_arm_pot_key_lbl):
		_arm_pot_key_lbl.text = "[%s]" % GameConfig.get_action_key_label("potion_armor")
	if _campfire_key_lbl != null and is_instance_valid(_campfire_key_lbl):
		_campfire_key_lbl.text = "[%s]" % GameConfig.get_action_key_label("deploy_campfire")
	if _help_hint_lbl != null and is_instance_valid(_help_hint_lbl):
		_help_hint_lbl.text = GameConfig.tr_ui("hud_help_hint_fmt") % [GameConfig.get_action_key_label("ping"), GameConfig.get_action_key_label("quick_help")]
	if _map_hdr_lbl != null and is_instance_valid(_map_hdr_lbl):
		_map_hdr_lbl.text = GameConfig.tr_ui("hud_map_hdr_fmt") % GameConfig.get_action_key_label("toggle_map")
	_refresh_cozy_clean_hud_btn()
	_refresh_onboarding_checklist()
	_map_c().refresh_map_biome_progress_card()
	refresh_stamp_book()
	_refresh_pause_keybind_buttons()


func _refresh_pause_keybind_buttons() -> void:
	var lang: String = GameConfig.ui_language
	for row in GameConfig.REBINDABLE_ACTIONS:
		var act: String = String(row["action"])
		if _pause_kb_labels.has(act) and is_instance_valid(_pause_kb_labels[act]):
			(_pause_kb_labels[act] as Label).text = String(row.get(lang, row.get("th", act)))
		if _pause_kb_buttons.has(act) and is_instance_valid(_pause_kb_buttons[act]):
			var kb_btn := _pause_kb_buttons[act] as Button
			if _pause_listening_keybind_action == act:
				kb_btn.text = GameConfig.tr_ui("keybind_press_any", "Press any key...")
				GhibliUI.apply_button_style(kb_btn, "primary_gold", 6, 5, 2)
			else:
				var is_custom := GameConfig.custom_keybinds.has(act)
				kb_btn.text = "[%s]" % GameConfig.get_action_keyboard_label(act)
				GhibliUI.apply_button_style(kb_btn, "cerulean" if is_custom else "parchment", 6, 5, 2)


func set_pause_right_tab(tab_id: String, play_sfx: bool = true) -> void:
	var norm := "a11y" if tab_id == "a11y" else "controls"
	var changed := (norm != _pause_right_tab)
	_pause_right_tab = norm
	_pause_listening_keybind_action = ""
	if _pause_keybinds_box != null:
		_pause_keybinds_box.visible = (norm == "controls")
	if _pause_controls_hdr_lbl != null:
		_pause_controls_hdr_lbl.visible = (norm == "controls")
	if _pause_a11y_panel != null:
		_pause_a11y_panel.visible = (norm == "a11y")
	if _pause_controls_tab_btn != null:
		GhibliUI.apply_button_style(_pause_controls_tab_btn, "primary_gold" if norm == "controls" else "parchment", 7, 8, 3)
	if _pause_a11y_tab_btn != null:
		GhibliUI.apply_button_style(_pause_a11y_tab_btn, "primary_gold" if norm == "a11y" else "parchment", 7, 8, 3)
	if norm == "a11y":
		_sync_pause_a11y_controls()
		if play_sfx and changed:
			AudioManager.play_sfx("pause_a11y_open", -4.5)
	elif play_sfx and changed:
		AudioManager.play_sfx("ui_click", -6.0)


func _sync_pause_a11y_controls(refresh_keybinds: bool = true) -> void:
	if _pause_cb_opt != null and is_instance_valid(_pause_cb_opt):
		var lbl_key := "label_en" if GameConfig.ui_language == "en" else "label_th"
		for ci in range(_pause_cb_opt.item_count):
			var cmode := String(_pause_cb_opt.get_item_metadata(ci))
			var cpal: Dictionary = GameConfig.COLORBLIND_PALETTES.get(cmode, {}) as Dictionary
			_pause_cb_opt.set_item_text(ci, String(cpal.get(lbl_key, cmode.capitalize())))
			if cmode == GameConfig.colorblind_mode:
				_pause_cb_opt.select(ci)
	if _pause_lang_opt != null and is_instance_valid(_pause_lang_opt):
		for li in range(_pause_lang_opt.item_count):
			if String(_pause_lang_opt.get_item_metadata(li)) == GameConfig.ui_language:
				_pause_lang_opt.select(li)
				break
	if refresh_keybinds:
		_refresh_pause_keybind_buttons()


func _input(event: InputEvent) -> void:
	if event is InputEventJoypadButton and _res_c().handle_hud_gamepad_input(event):
		get_viewport().set_input_as_handled()
		return
	if is_pause_open() and not _pause_listening_keybind_action.is_empty() and event is InputEventKey:
		var ek := event as InputEventKey
		if ek.pressed and not ek.echo:
			var kc: int = int(ek.physical_keycode) if ek.physical_keycode != KEY_NONE else int(ek.keycode)
			if kc == KEY_ESCAPE:
				_pause_listening_keybind_action = ""
				_refresh_pause_keybind_buttons()
				AudioManager.play_sfx("ui_click", -6.0)
			elif kc != KEY_NONE:
				var ok := GameConfig.set_action_keybind(_pause_listening_keybind_action, kc, true)
				_pause_listening_keybind_action = ""
				_refresh_pause_keybind_buttons()
				if ok:
					var swapped_act: String = GameConfig.last_keybind_swapped_action
					if not swapped_act.is_empty():
						AudioManager.play_sfx("keybind_conflict_swap", -3.5)
						if _pause_kb_swap_lbl != null and is_instance_valid(_pause_kb_swap_lbl):
							_pause_kb_swap_lbl.text = GameConfig.tr_ui("keybind_swapped_fmt", "⇄ Auto-swapped with \"%s\"") % GameConfig.get_action_display_name(swapped_act)
							_pause_kb_swap_lbl.visible = true
					else:
						AudioManager.play_sfx("keybind_rebind_confirm", -4.0)
						if _pause_kb_swap_lbl != null and is_instance_valid(_pause_kb_swap_lbl):
							_pause_kb_swap_lbl.visible = false
			get_viewport().set_input_as_handled()


func _refresh_dynamic_keybinds() -> void:
	var groups := _build_keybind_groups()
	if _quick_help_lbl != null and is_instance_valid(_quick_help_lbl):
		var q_lines: PackedStringArray = PackedStringArray()
		for grp in groups:
			var items_arr: Array = grp["items"]
			q_lines.append("%s:  %s" % [String(grp["title"]), " • ".join(items_arr)])
		_quick_help_lbl.text = "\n".join(q_lines)
	if _pause_keybinds_box != null and is_instance_valid(_pause_keybinds_box):
		for ch in _pause_keybinds_box.get_children():
			_pause_keybinds_box.remove_child(ch)
			ch.queue_free()
		for grp in groups:
			var gh := Label.new()
			gh.text = String(grp["title"])
			gh.add_theme_font_size_override("font_size", 12)
			gh.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
			_pause_keybinds_box.add_child(gh)
			var items_arr: Array = grp["items"]
			var gl := Label.new()
			gl.text = "  •  ".join(items_arr)
			gl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			gl.add_theme_font_size_override("font_size", 12)
			gl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
			_pause_keybinds_box.add_child(gl)
	_sync_hud_keycap_labels()


func _build_pause_overlay() -> void:
	_pause_overlay = Control.new()
	_pause_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_overlay.visible = false
	add_child(_pause_overlay)

	var dim := ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.08, 0.07, 0.06, 0.62)
	_pause_overlay.add_child(dim)

	var cc := CenterContainer.new()
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_pause_overlay.add_child(cc)

	var p := PanelContainer.new()
	p.name = "PauseModalPanel"
	p.custom_minimum_size = Vector2(856, 468)
	p.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 14, 15, 7, GhibliUI.PARCHMENT_BG, 3))
	cc.add_child(p)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 3)
	p.add_child(vb)

	_pause_title_lbl = Label.new()
	_pause_title_lbl.name = "PauseTitleLabel"
	_pause_title_lbl.text = GameConfig.tr_ui("hud_pause_title", "⏸️ พักเกม (PAUSED)")
	_pause_title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_pause_title_lbl.add_theme_font_size_override("font_size", 20)
	_pause_title_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	vb.add_child(_pause_title_lbl)

	_pause_passive_lbl = Label.new()
	_pause_passive_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_pause_passive_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_pause_passive_lbl.add_theme_font_size_override("font_size", 12)
	_pause_passive_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	vb.add_child(_pause_passive_lbl)

	var cols := HBoxContainer.new()
	cols.add_theme_constant_override("separation", 12)
	cols.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(cols)

	# Left Column: Controls (Mouse Sensitivity), Audio, Graphics, Gameplay QoL & Live TOP 3 Leaderboard
	var left_col := VBoxContainer.new()
	left_col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_col.add_theme_constant_override("separation", 3)
	cols.add_child(left_col)

	var sens_row := HBoxContainer.new()
	sens_row.add_theme_constant_override("separation", 8)
	left_col.add_child(sens_row)
	var sens_l := Label.new()
	_pause_sens_lbl = sens_l
	sens_l.text = GameConfig.tr_ui("settings_mouse_sens", "🖱️ ความไวเมาส์:")
	sens_l.custom_minimum_size = Vector2(126, 0)
	sens_l.add_theme_font_size_override("font_size", 13)
	sens_l.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sens_row.add_child(sens_l)
	_sens_slider = HSlider.new()
	_sens_slider.name = "PauseMouseSensitivitySlider"
	_sens_slider.min_value = 33.0
	_sens_slider.max_value = 250.0
	_sens_slider.step = 1.0
	_sens_slider.value = clampf(roundf((GameConfig.mouse_sensitivity / GameConfig.DEFAULT_MOUSE_SENSITIVITY) * 100.0), 33.0, 250.0)
	_sens_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_sens_slider, false)
	sens_row.add_child(_sens_slider)
	_sens_val_lbl = Label.new()
	_sens_val_lbl.name = "PauseMouseSensitivityValLabel"
	_sens_val_lbl.custom_minimum_size = Vector2(82, 0)
	_sens_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_sens_val_lbl.add_theme_font_size_override("font_size", 12)
	_sens_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_sens_val_lbl.text = "%d%% (%.2fx)" % [int(round(_sens_slider.value)), _sens_slider.value / 100.0]
	sens_row.add_child(_sens_val_lbl)
	_sens_slider.value_changed.connect(func(v: float):
		GameConfig.set_mouse_sensitivity((v / 100.0) * GameConfig.DEFAULT_MOUSE_SENSITIVITY, false)
		_sens_val_lbl.text = "%d%% (%.2fx)" % [int(round(v)), v / 100.0]
	)
	_sens_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_mouse_sensitivity((_sens_slider.value / 100.0) * GameConfig.DEFAULT_MOUSE_SENSITIVITY, true)
	)

	var m_row := HBoxContainer.new()
	m_row.add_theme_constant_override("separation", 8)
	left_col.add_child(m_row)
	var ml := Label.new()
	_pause_master_lbl = ml
	ml.text = GameConfig.tr_ui("settings_master_vol", "เสียงรวม (Master):")
	ml.custom_minimum_size = Vector2(126, 0)
	ml.add_theme_font_size_override("font_size", 13)
	ml.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	m_row.add_child(ml)
	_master_slider = HSlider.new()
	_master_slider.min_value = 0.0
	_master_slider.max_value = 100.0
	_master_slider.step = 1.0
	_master_slider.value = roundf(AudioManager.master_volume * 100.0)
	_master_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_master_slider, false)
	m_row.add_child(_master_slider)
	_master_val_lbl = Label.new()
	_master_val_lbl.custom_minimum_size = Vector2(46, 0)
	_master_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_master_val_lbl.add_theme_font_size_override("font_size", 13)
	_master_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_master_val_lbl.text = "%d%%" % int(_master_slider.value)
	m_row.add_child(_master_val_lbl)
	_master_slider.value_changed.connect(func(v: float):
		AudioManager.set_master_volume(v / 100.0, true)
		_master_val_lbl.text = "%d%%" % int(round(v))
	)
	_master_slider.drag_ended.connect(func(_changed: bool):
		AudioManager.set_master_volume(_master_slider.value / 100.0, true)
	)

	var s_row := HBoxContainer.new()
	s_row.add_theme_constant_override("separation", 8)
	left_col.add_child(s_row)
	var sl := Label.new()
	_pause_sfx_lbl = sl
	sl.text = GameConfig.tr_ui("settings_sfx_vol", "เสียงเอฟเฟกต์ (SFX):")
	sl.custom_minimum_size = Vector2(126, 0)
	sl.add_theme_font_size_override("font_size", 13)
	sl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	s_row.add_child(sl)
	_sfx_slider = HSlider.new()
	_sfx_slider.min_value = 0.0
	_sfx_slider.max_value = 100.0
	_sfx_slider.step = 1.0
	_sfx_slider.value = roundf(AudioManager.sfx_volume * 100.0)
	_sfx_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_sfx_slider, false)
	s_row.add_child(_sfx_slider)
	_sfx_val_lbl = Label.new()
	_sfx_val_lbl.custom_minimum_size = Vector2(46, 0)
	_sfx_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_sfx_val_lbl.add_theme_font_size_override("font_size", 13)
	_sfx_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_sfx_val_lbl.text = "%d%%" % int(_sfx_slider.value)
	s_row.add_child(_sfx_val_lbl)
	_sfx_slider.value_changed.connect(func(v: float):
		AudioManager.set_sfx_volume(v / 100.0, true)
		_sfx_val_lbl.text = "%d%%" % int(round(v))
	)
	_sfx_slider.drag_ended.connect(func(_changed: bool):
		AudioManager.set_sfx_volume(_sfx_slider.value / 100.0, true)
	)

	var bgm_row := HBoxContainer.new()
	bgm_row.add_theme_constant_override("separation", 8)
	left_col.add_child(bgm_row)
	var bgl := Label.new()
	_pause_music_lbl = bgl
	bgl.text = GameConfig.tr_ui("settings_bgm_vol", "ดนตรี Ghibli (BGM):")
	bgl.custom_minimum_size = Vector2(126, 0)
	bgl.add_theme_font_size_override("font_size", 13)
	bgl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	bgm_row.add_child(bgl)
	_music_slider = HSlider.new()
	_music_slider.name = "PauseMusicSlider"
	_music_slider.min_value = 0.0
	_music_slider.max_value = 100.0
	_music_slider.step = 1.0
	_music_slider.value = roundf(AudioManager.music_volume * 100.0)
	_music_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_music_slider, false)
	bgm_row.add_child(_music_slider)
	_music_val_lbl = Label.new()
	_music_val_lbl.custom_minimum_size = Vector2(46, 0)
	_music_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_music_val_lbl.add_theme_font_size_override("font_size", 13)
	_music_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_music_val_lbl.text = "%d%%" % int(_music_slider.value)
	bgm_row.add_child(_music_val_lbl)
	_music_slider.value_changed.connect(func(v: float):
		AudioManager.set_music_volume(v / 100.0, true)
		_music_val_lbl.text = "%d%%" % int(round(v))
	)
	_music_slider.drag_ended.connect(func(_changed: bool):
		AudioManager.set_music_volume(_music_slider.value / 100.0, true)
	)

	var gfx_row := HBoxContainer.new()
	gfx_row.add_theme_constant_override("separation", 8)
	left_col.add_child(gfx_row)
	_bloom_check = CheckButton.new()
	_bloom_check.name = "PauseBloomCheck"
	_bloom_check.text = "✨ Bloom"
	_bloom_check.button_pressed = GameConfig.bloom_enabled
	_bloom_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_bloom_check, false)
	_bloom_check.toggled.connect(func(on: bool):
		GameConfig.bloom_enabled = on
		GameConfig.save_settings()
		if _world != null and _world.world_builder != null and _world.world_builder.has_method("apply_graphics_settings"):
			_world.world_builder.call("apply_graphics_settings")
	)
	gfx_row.add_child(_bloom_check)

	var sh_lbl := Label.new()
	_pause_shadow_lbl = sh_lbl
	sh_lbl.text = GameConfig.tr_ui("settings_shadow", "เงา:")
	sh_lbl.add_theme_font_size_override("font_size", 12)
	sh_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gfx_row.add_child(sh_lbl)
	_shadow_opt = OptionButton.new()
	_shadow_opt.name = "PauseShadowOption"
	_shadow_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_shadow_opt.custom_minimum_size = Vector2(0, 28)
	_shadow_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_shadow_opt, false)
	var is_en_sq: bool = (GameConfig.ui_language == "en")
	var sq_items := [["high", I18nWorldStrings.shadow_quality_label(0, is_en_sq)], ["medium", I18nWorldStrings.shadow_quality_label(1, is_en_sq)], ["low", I18nWorldStrings.shadow_quality_label(2, is_en_sq)]]
	var sel_sq := 0
	for si in range(sq_items.size()):
		_shadow_opt.add_item(sq_items[si][1])
		_shadow_opt.set_item_metadata(si, sq_items[si][0])
		if sq_items[si][0] == GameConfig.shadow_quality:
			sel_sq = si
	_shadow_opt.select(sel_sq)
	_shadow_opt.item_selected.connect(func(idx: int):
		GameConfig.shadow_quality = String(_shadow_opt.get_item_metadata(idx))
		GameConfig.save_settings()
		if _world != null and _world.world_builder != null and _world.world_builder.has_method("apply_graphics_settings"):
			_world.world_builder.call("apply_graphics_settings")
	)
	gfx_row.add_child(_shadow_opt)

	# Round 67: Compact Crosshair Style/Color Cycle Row
	var xhair_row := HBoxContainer.new()
	xhair_row.add_theme_constant_override("separation", 6)
	left_col.add_child(xhair_row)
	_pause_xhair_style_btn = Button.new()
	_pause_xhair_style_btn.name = "PauseCrosshairStyleBtn"
	_pause_xhair_style_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_xhair_style_btn.custom_minimum_size = Vector2(0, 28)
	_pause_xhair_style_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_pause_xhair_style_btn, "slate", 7, 8, 3)
	_pause_xhair_style_btn.pressed.connect(func():
		var cur_st: String = String(get_active_crosshair_config().get("style", "classic"))
		var idx: int = CROSSHAIR_STYLE_LIST.find(cur_st)
		var next_st: String = CROSSHAIR_STYLE_LIST[(idx + 1) % CROSSHAIR_STYLE_LIST.size()]
		if GameConfig.has_method("set_crosshair_style"):
			GameConfig.call("set_crosshair_style", next_st, true)
		elif "crosshair_style" in GameConfig:
			GameConfig.set("crosshair_style", next_st)
		_sync_pause_qol_controls()
		if _crosshair != null:
			_crosshair.queue_redraw()
	)
	xhair_row.add_child(_pause_xhair_style_btn)

	_pause_xhair_color_btn = Button.new()
	_pause_xhair_color_btn.name = "PauseCrosshairColorBtn"
	_pause_xhair_color_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_xhair_color_btn.custom_minimum_size = Vector2(0, 28)
	_pause_xhair_color_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_pause_xhair_color_btn, "slate", 7, 8, 3)
	_pause_xhair_color_btn.pressed.connect(func():
		var raw_cid: Variant = GameConfig.get("crosshair_color_id")
		var cur_cid: String = String(raw_cid) if raw_cid != null else "cream"
		var idx: int = CROSSHAIR_COLOR_ID_LIST.find(cur_cid)
		var next_cid: String = CROSSHAIR_COLOR_ID_LIST[(idx + 1) % CROSSHAIR_COLOR_ID_LIST.size()]
		if GameConfig.has_method("set_crosshair_color"):
			GameConfig.call("set_crosshair_color", next_cid, true)
		elif "crosshair_color_id" in GameConfig:
			GameConfig.set("crosshair_color_id", next_cid)
		_sync_pause_qol_controls()
		if _crosshair != null:
			_crosshair.queue_redraw()
	)
	xhair_row.add_child(_pause_xhair_color_btn)

	# Round 67: Compact Base FOV Slider Row (64° - 88°)
	var fov_row := HBoxContainer.new()
	fov_row.add_theme_constant_override("separation", 8)
	left_col.add_child(fov_row)
	var fov_l := Label.new()
	_pause_fov_lbl = fov_l
	fov_l.text = GameConfig.tr_ui("settings_fov", "🎥 มุมกล้อง (FOV):")
	fov_l.custom_minimum_size = Vector2(126, 0)
	fov_l.add_theme_font_size_override("font_size", 12)
	fov_l.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	fov_row.add_child(fov_l)
	_pause_fov_slider = HSlider.new()
	_pause_fov_slider.name = "PauseFovSlider"
	_pause_fov_slider.min_value = 64.0
	_pause_fov_slider.max_value = 88.0
	_pause_fov_slider.step = 1.0
	var raw_init_fov: Variant = GameConfig.get("base_fov")
	_pause_fov_slider.value = clampf(float(raw_init_fov) if raw_init_fov != null else 72.0, 64.0, 88.0)
	_pause_fov_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_pause_fov_slider, false)
	fov_row.add_child(_pause_fov_slider)
	_pause_fov_val_lbl = Label.new()
	_pause_fov_val_lbl.name = "PauseFovValLabel"
	_pause_fov_val_lbl.custom_minimum_size = Vector2(46, 0)
	_pause_fov_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_pause_fov_val_lbl.add_theme_font_size_override("font_size", 12)
	_pause_fov_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_pause_fov_val_lbl.text = "%d°" % int(round(_pause_fov_slider.value))
	fov_row.add_child(_pause_fov_val_lbl)
	_pause_fov_slider.value_changed.connect(func(v: float):
		if GameConfig.has_method("set_base_fov"):
			GameConfig.call("set_base_fov", v, false)
		elif "base_fov" in GameConfig:
			GameConfig.set("base_fov", v)
		_pause_fov_val_lbl.text = "%d°" % int(round(v))
	)
	_pause_fov_slider.drag_ended.connect(func(_changed: bool):
		if GameConfig.has_method("set_base_fov"):
			GameConfig.call("set_base_fov", _pause_fov_slider.value, true)
		elif "base_fov" in GameConfig:
			GameConfig.set("base_fov", _pause_fov_slider.value)
	)

	# Round 67: Compact Gameplay Toggle Row (Auto-Pickup + Invert Y + Perf Mini-HUD)
	var perf_row := HBoxContainer.new()
	perf_row.add_theme_constant_override("separation", 6)
	left_col.add_child(perf_row)
	_pause_auto_pickup_check = CheckButton.new()
	_pause_auto_pickup_check.name = "PauseAutoPickupCheck"
	_pause_auto_pickup_check.text = GameConfig.tr_keyed("🧲 Auto-Pickup", "🧲 เก็บอัตโนมัติ")
	var raw_ap: Variant = GameConfig.get("auto_pickup_enabled")
	_pause_auto_pickup_check.button_pressed = bool(raw_ap) if raw_ap != null else true
	_pause_auto_pickup_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_pause_auto_pickup_check, false)
	_pause_auto_pickup_check.toggled.connect(func(on: bool):
		if GameConfig.has_method("set_auto_pickup_enabled"):
			GameConfig.call("set_auto_pickup_enabled", on, true)
		elif "auto_pickup_enabled" in GameConfig:
			GameConfig.set("auto_pickup_enabled", on)
	)
	perf_row.add_child(_pause_auto_pickup_check)

	_pause_invert_y_check = CheckButton.new()
	_pause_invert_y_check.name = "PauseInvertYCheck"
	_pause_invert_y_check.text = GameConfig.tr_keyed("↕️ Invert Y-Axis", "↕️ กลับแกน Y")
	var raw_iy: Variant = GameConfig.get("invert_y")
	_pause_invert_y_check.button_pressed = bool(raw_iy) if raw_iy != null else false
	_pause_invert_y_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_pause_invert_y_check, false)
	_pause_invert_y_check.toggled.connect(func(on: bool):
		if GameConfig.has_method("set_invert_y"):
			GameConfig.call("set_invert_y", on, true)
		elif "invert_y" in GameConfig:
			GameConfig.set("invert_y", on)
	)
	perf_row.add_child(_pause_invert_y_check)

	_perf_hud_check = CheckButton.new()
	_perf_hud_check.name = "PausePerfHudCheck"
	_perf_hud_check.text = "📊 FPS HUD"
	_perf_hud_check.button_pressed = _perf_hud_visible
	_perf_hud_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_perf_hud_check, false)
	_perf_hud_check.toggled.connect(func(on: bool):
		if _perf_hud_visible != on:
			toggle_perf_hud()
	)
	perf_row.add_child(_perf_hud_check)
	_sync_pause_qol_controls()

	_pause_leader_panel = PanelContainer.new()
	_pause_leader_panel.name = "PauseLeaderboardPanel"
	_pause_leader_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 8, 3, 1, 10, 6))
	_pause_leader_panel.visible = false
	left_col.add_child(_pause_leader_panel)
	var plb_vb := VBoxContainer.new()
	plb_vb.add_theme_constant_override("separation", 2)
	_pause_leader_panel.add_child(plb_vb)
	var plb_hdr := Label.new()
	_pause_leader_hdr_lbl = plb_hdr
	plb_hdr.text = GameConfig.tr_ui("hud_pause_top3_hdr", "🏆 TOP 3 สังหารสูงสุด (รอบนี้)")
	plb_hdr.add_theme_font_size_override("font_size", 12)
	plb_hdr.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
	_apply_outline(plb_hdr, 2)
	plb_vb.add_child(plb_hdr)
	_pause_leader_lbls.clear()
	for pli in range(3):
		var pll := Label.new()
		pll.text = ""
		pll.add_theme_font_size_override("font_size", 12)
		_apply_outline(pll, 2)
		plb_vb.add_child(pll)
		_pause_leader_lbls.append(pll)

	# Right Column: Dynamic Controls Cheat-Sheet + Round 84 Compact Pause Accessibility Panel (<= 640px tall at 720p!)
	var help_card := PanelContainer.new()
	help_card.name = "PauseDynamicKeybindsCard"
	help_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	help_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 10, 12, 8, GhibliUI.VELLUM_ALT, 1))
	cols.add_child(help_card)
	var kb_outer := VBoxContainer.new()
	kb_outer.add_theme_constant_override("separation", 3)
	help_card.add_child(kb_outer)

	var r_tab_row := HBoxContainer.new()
	r_tab_row.name = "PauseRightTabBar"
	r_tab_row.add_theme_constant_override("separation", 6)
	kb_outer.add_child(r_tab_row)
	_pause_controls_tab_btn = Button.new()
	_pause_controls_tab_btn.name = "PauseControlsTabBtn"
	_pause_controls_tab_btn.text = GameConfig.tr_ui("hud_pause_controls_tab", "⌨️ คู่มือปุ่ม")
	_pause_controls_tab_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_controls_tab_btn.custom_minimum_size = Vector2(0, 24)
	_pause_controls_tab_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_pause_controls_tab_btn, "primary_gold", 6, 8, 2)
	_pause_controls_tab_btn.pressed.connect(func(): set_pause_right_tab("controls", true))
	r_tab_row.add_child(_pause_controls_tab_btn)

	_pause_a11y_tab_btn = Button.new()
	_pause_a11y_tab_btn.name = "PauseAccessibilityTabBtn"
	_pause_a11y_tab_btn.text = GameConfig.tr_ui("hud_pause_a11y_tab", "♿ การเข้าถึง & ตั้งปุ่ม")
	_pause_a11y_tab_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_a11y_tab_btn.custom_minimum_size = Vector2(0, 24)
	_pause_a11y_tab_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_pause_a11y_tab_btn, "parchment", 6, 8, 2)
	_pause_a11y_tab_btn.pressed.connect(func(): set_pause_right_tab("a11y", true))
	r_tab_row.add_child(_pause_a11y_tab_btn)

	var kb_hdr := Label.new()
	_pause_controls_hdr_lbl = kb_hdr
	kb_hdr.text = GameConfig.tr_ui("hud_pause_controls_hdr", "⌨️ คู่มือปุ่มควบคุม (ซิงค์จาก InputMap อัตโนมัติ)")
	kb_hdr.add_theme_font_size_override("font_size", 12)
	kb_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	kb_outer.add_child(kb_hdr)
	_pause_keybinds_box = VBoxContainer.new()
	_pause_keybinds_box.name = "PauseKeybindsBox"
	_pause_keybinds_box.add_theme_constant_override("separation", 1)
	kb_outer.add_child(_pause_keybinds_box)

	# Round 84: Compact In-Match Pause Accessibility Panel (Colorblind + EN/TH Language + Interactive Keybind Remapper!)
	_pause_a11y_panel = VBoxContainer.new()
	_pause_a11y_panel.name = "PauseAccessibilityPanel"
	_pause_a11y_panel.visible = false
	_pause_a11y_panel.add_theme_constant_override("separation", 5)
	kb_outer.add_child(_pause_a11y_panel)

	_pause_a11y_hdr_lbl = Label.new()
	_pause_a11y_hdr_lbl.text = GameConfig.tr_ui("hud_pause_a11y_hdr", "♿ ปรับโหมดสี, ภาษา & ปุ่มลัดได้ระหว่างเกม")
	_pause_a11y_hdr_lbl.add_theme_font_size_override("font_size", 12)
	_pause_a11y_hdr_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	_pause_a11y_panel.add_child(_pause_a11y_hdr_lbl)

	var p_cb_row := HBoxContainer.new()
	p_cb_row.add_theme_constant_override("separation", 6)
	_pause_a11y_panel.add_child(p_cb_row)
	_pause_cb_lbl = Label.new()
	_pause_cb_lbl.text = GameConfig.tr_ui("cb_label")
	_pause_cb_lbl.custom_minimum_size = Vector2(124, 0)
	_pause_cb_lbl.add_theme_font_size_override("font_size", 12)
	_pause_cb_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	p_cb_row.add_child(_pause_cb_lbl)
	_pause_cb_opt = OptionButton.new()
	_pause_cb_opt.name = "PauseColorblindOption"
	_pause_cb_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_cb_opt.custom_minimum_size = Vector2(0, 28)
	_pause_cb_opt.fit_to_longest_item = false
	_pause_cb_opt.clip_text = true
	_pause_cb_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_pause_cb_opt, false)
	for ci in range(GameConfig.COLORBLIND_MODES.size()):
		var cmode := String(GameConfig.COLORBLIND_MODES[ci])
		var cpal: Dictionary = GameConfig.COLORBLIND_PALETTES.get(cmode, {}) as Dictionary
		_pause_cb_opt.add_item(String(cpal.get("label_th", cmode.capitalize())), ci)
		_pause_cb_opt.set_item_metadata(ci, cmode)
	_pause_cb_opt.item_selected.connect(func(idx: int):
		var chosen := String(_pause_cb_opt.get_item_metadata(idx))
		GameConfig.set_colorblind_mode(chosen, true)
		AudioManager.play_sfx("accessibility_palette_chime", -5.0)
	)
	p_cb_row.add_child(_pause_cb_opt)

	var p_lang_row := HBoxContainer.new()
	p_lang_row.add_theme_constant_override("separation", 6)
	_pause_a11y_panel.add_child(p_lang_row)
	_pause_lang_lbl = Label.new()
	_pause_lang_lbl.text = GameConfig.tr_ui("lang_label")
	_pause_lang_lbl.custom_minimum_size = Vector2(124, 0)
	_pause_lang_lbl.add_theme_font_size_override("font_size", 12)
	_pause_lang_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	p_lang_row.add_child(_pause_lang_lbl)
	_pause_lang_opt = OptionButton.new()
	_pause_lang_opt.name = "PauseLanguageOption"
	_pause_lang_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_lang_opt.custom_minimum_size = Vector2(0, 28)
	_pause_lang_opt.fit_to_longest_item = false
	_pause_lang_opt.clip_text = true
	_pause_lang_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_pause_lang_opt, false)
	_pause_lang_opt.add_item("🌐 ไทย (TH)", 0)
	_pause_lang_opt.set_item_metadata(0, "th")
	_pause_lang_opt.add_item("🌐 English (EN)", 1)
	_pause_lang_opt.set_item_metadata(1, "en")
	_pause_lang_opt.item_selected.connect(func(idx: int):
		var chosen_l := String(_pause_lang_opt.get_item_metadata(idx))
		GameConfig.set_ui_language(chosen_l, true)
		AudioManager.play_sfx("language_switch_chime", -4.5)
	)
	p_lang_row.add_child(_pause_lang_opt)

	var p_kb_bar := HBoxContainer.new()
	p_kb_bar.add_theme_constant_override("separation", 6)
	_pause_a11y_panel.add_child(p_kb_bar)
	_pause_kb_swap_lbl = Label.new()
	_pause_kb_swap_lbl.name = "PauseKeybindSwapNoticeLabel"
	_pause_kb_swap_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_kb_swap_lbl.clip_text = true
	_pause_kb_swap_lbl.visible = false
	_pause_kb_swap_lbl.add_theme_font_size_override("font_size", 12)
	_pause_kb_swap_lbl.add_theme_color_override("font_color", GhibliUI.SKY_CERULEAN.darkened(0.24))
	p_kb_bar.add_child(_pause_kb_swap_lbl)
	_pause_kb_reset_btn = Button.new()
	_pause_kb_reset_btn.name = "PauseKeybindResetBtn"
	_pause_kb_reset_btn.text = GameConfig.tr_ui("keybind_reset")
	_pause_kb_reset_btn.custom_minimum_size = Vector2(132, 26)
	_pause_kb_reset_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_pause_kb_reset_btn, "parchment", 6, 8, 2)
	_pause_kb_reset_btn.pressed.connect(func():
		_pause_listening_keybind_action = ""
		GameConfig.reset_keybinds_to_default(true)
		if _pause_kb_swap_lbl != null:
			_pause_kb_swap_lbl.visible = false
		AudioManager.play_sfx("ui_click", -5.0)
	)
	p_kb_bar.add_child(_pause_kb_reset_btn)

	var p_kb_scroll := ScrollContainer.new()
	p_kb_scroll.name = "PauseKeybindRemapScroll"
	p_kb_scroll.follow_focus = true
	p_kb_scroll.custom_minimum_size = Vector2(0, 162)
	p_kb_scroll.clip_contents = true
	p_kb_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_pause_a11y_panel.add_child(p_kb_scroll)
	_pause_kb_grid = GridContainer.new()
	_pause_kb_grid.name = "PauseKeybindRemapGrid"
	_pause_kb_grid.columns = 2
	_pause_kb_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_kb_grid.add_theme_constant_override("h_separation", 8)
	_pause_kb_grid.add_theme_constant_override("v_separation", 4)
	p_kb_scroll.add_child(_pause_kb_grid)
	_pause_kb_buttons.clear()
	_pause_kb_labels.clear()
	for kb_row in GameConfig.REBINDABLE_ACTIONS:
		var act_name: String = String(kb_row["action"])
		var kl := Label.new()
		kl.text = String(kb_row.get(GameConfig.ui_language, kb_row.get("th", act_name)))
		kl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		kl.clip_text = true
		kl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		kl.add_theme_font_size_override("font_size", 12)
		kl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		_pause_kb_grid.add_child(kl)
		_pause_kb_labels[act_name] = kl
		var kbtn := Button.new()
		kbtn.name = "PauseKeybindBtn_%s" % act_name
		kbtn.text = "[%s]" % GameConfig.get_action_key_label(act_name)
		kbtn.custom_minimum_size = Vector2(92, 24)
		kbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(kbtn, "parchment", 6, 5, 2)
		kbtn.pressed.connect(func():
			_pause_listening_keybind_action = act_name
			_refresh_pause_keybind_buttons()
			AudioManager.play_sfx("ui_click", -6.0)
		)
		_pause_kb_grid.add_child(kbtn)
		_pause_kb_buttons[act_name] = kbtn

	# Round 76: UI Scale Slider (100%-125%) tucked cleanly at bottom of right column (keeps PauseModal <= 640px at 720p!)
	var uis_row := HBoxContainer.new()
	uis_row.add_theme_constant_override("separation", 8)
	kb_outer.add_child(uis_row)
	var uis_lbl := Label.new()
	_pause_uis_lbl = uis_lbl
	uis_lbl.text = GameConfig.tr_ui("settings_ui_scale", "🔎 ขนาด UI:")
	uis_lbl.custom_minimum_size = Vector2(88, 0)
	uis_lbl.add_theme_font_size_override("font_size", 12)
	uis_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	uis_row.add_child(uis_lbl)
	_ui_scale_slider = HSlider.new()
	_ui_scale_slider.name = "PauseUIScaleSlider"
	_ui_scale_slider.min_value = 100.0
	_ui_scale_slider.max_value = 125.0
	_ui_scale_slider.step = 5.0
	_ui_scale_slider.value = clampf(roundf(GameConfig.ui_scale * 100.0), 100.0, 125.0)
	_ui_scale_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_ui_scale_slider, false)
	uis_row.add_child(_ui_scale_slider)
	_ui_scale_val_lbl = Label.new()
	_ui_scale_val_lbl.custom_minimum_size = Vector2(48, 0)
	_ui_scale_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_ui_scale_val_lbl.add_theme_font_size_override("font_size", 12)
	_ui_scale_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_ui_scale_val_lbl.text = "%d%%" % int(round(_ui_scale_slider.value))
	uis_row.add_child(_ui_scale_val_lbl)
	_ui_scale_slider.value_changed.connect(func(v: float):
		GameConfig.set_ui_scale(v / 100.0, true)
		_ui_scale_val_lbl.text = "%d%%" % int(round(v))
	)
	_ui_scale_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_ui_scale(_ui_scale_slider.value / 100.0, true)
	)

	var action_row := HBoxContainer.new()
	action_row.add_theme_constant_override("separation", 12)
	vb.add_child(action_row)

	_pause_resume_btn = Button.new()
	_pause_resume_btn.name = "PauseResumeBtn"
	_pause_resume_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_resume_btn.custom_minimum_size = Vector2(0, 42)
	_pause_resume_btn.text = GameConfig.tr_ui("hud_resume", "▶ เล่นต่อ (Resume)")
	_pause_resume_btn.add_theme_font_size_override("font_size", 15)
	GhibliUI.apply_button_style(_pause_resume_btn, "primary_gold", 10, 14, 8)
	_pause_resume_btn.pressed.connect(func():
		set_pause_open(false)
		emit_signal("resume_requested")
	)
	action_row.add_child(_pause_resume_btn)

	_pause_quit_btn = Button.new()
	_pause_quit_btn.name = "PauseReturnLobbyBtn"
	_pause_quit_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pause_quit_btn.custom_minimum_size = Vector2(0, 42)
	_pause_quit_btn.text = GameConfig.tr_ui("hud_return_lobby", "🏠 กลับหน้าเมนูหลัก (Main Menu)")
	_pause_quit_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(_pause_quit_btn, "slate", 10, 14, 8)
	_pause_quit_btn.pressed.connect(func(): emit_signal("return_to_menu_requested"))
	action_row.add_child(_pause_quit_btn)


func _build_result_overlay() -> void:
	_res_c().build_result_overlay()


func bind_world(world_node: Node, player_node: PlayerController) -> void:
	_world = world_node
	_player = player_node
	(_minimap as MinimapView).world_ref = world_node
	(_minimap as MinimapView).player_ref = player_node
	(_compass as CompassView).world_ref = world_node
	(_compass as CompassView).player_ref = player_node
	if _full_map != null:
		(_full_map as FullMapView).world_ref = world_node
		(_full_map as FullMapView).player_ref = player_node
	var raw_ph: Variant = GameConfig.get("show_perf_hud")
	_perf_hud_visible = bool(raw_ph) if raw_ph != null else false
	if _perf_hud_check != null:
		_perf_hud_check.set_pressed_no_signal(_perf_hud_visible)
	if _perf_hud_panel != null:
		if _perf_hud_visible:
			_refresh_perf_hud()
		_perf_hud_panel.visible = _perf_hud_visible and (not _photo_mode_hud)
	refresh_player_stats(player_node)
	_update_practice_sandbox_panel()
	_update_duel_scoreboard_panel()


func get_active_crosshair_config() -> Dictionary:
	var raw_style: Variant = GameConfig.get("crosshair_style")
	var style_s: String = String(raw_style).strip_edges().to_lower() if raw_style != null else "classic"
	if not (style_s in CROSSHAIR_STYLE_LIST):
		style_s = "classic"
	var col: Color = CROSSHAIR_COLOR_MAP_FALLBACK["cream"]
	if GameConfig.has_method("get_crosshair_color"):
		var raw_col: Variant = GameConfig.call("get_crosshair_color")
		if raw_col is Color:
			col = raw_col as Color
	else:
		var raw_cid: Variant = GameConfig.get("crosshair_color_id")
		var cid: String = String(raw_cid).strip_edges().to_lower() if raw_cid != null else "cream"
		col = CROSSHAIR_COLOR_MAP_FALLBACK.get(cid, col)
	return {"style": style_s, "color": col}


func _draw_crosshair() -> void:
	if _crosshair == null:
		return
	if (_pause_overlay != null and _pause_overlay.visible) or (_result_overlay != null and _result_overlay.visible) or (_map_overlay != null and _map_overlay.visible):
		return
	var sz := _crosshair.size
	if sz.x < 10.0 or sz.y < 10.0:
		return
	var ctr := sz * 0.5
	var is_ads: bool = is_instance_valid(_player) and _player._is_ads
	var cls_id: String = _player.get_weapon_class() if is_instance_valid(_player) else "warrior"
	var bloom_px: float = _crosshair_bloom * (4.5 if is_ads else 9.0)
	var outline := Color(0.106, 0.137, 0.122, 0.88)
	var xcfg: Dictionary = get_active_crosshair_config()
	var x_style: String = String(xcfg.get("style", "classic"))
	var base_col: Color = xcfg.get("color", CROSSHAIR_COLOR_MAP_FALLBACK["cream"])
	var c := Color(base_col.r, base_col.g, base_col.b, 0.96)
	var raw_cid: Variant = GameConfig.get("crosshair_color_id")
	var is_default_cream: bool = (raw_cid == null or String(raw_cid).strip_edges().to_lower() == "cream")

	match x_style:
		"dot":
			var dot_r: float = 3.0 if is_ads else 3.7
			if bloom_px > 0.35 or not is_ads:
				var ring_r: float = (7.5 if is_ads else 10.5) + bloom_px
				var ring_a: float = clampf((0.50 if is_ads else 0.68) + _crosshair_bloom * 0.25, 0.0, 0.92)
				_crosshair.draw_arc(ctr, ring_r, 0.0, TAU, 24, Color(outline.r, outline.g, outline.b, ring_a * 0.85), 3.0)
				_crosshair.draw_arc(ctr, ring_r, 0.0, TAU, 24, Color(c.r, c.g, c.b, ring_a), 1.35)
			_crosshair.draw_circle(ctr, dot_r + 1.8, outline)
			_crosshair.draw_circle(ctr, dot_r, c)
			_crosshair.draw_circle(ctr, 1.15, Color(1.0, 0.99, 0.95, 0.95))
		"star":
			var gap_s: float = (4.5 if is_ads else 7.2) + bloom_px * 0.85
			var seg_s: float = 9.0 if is_ads else 11.2
			var hw_s: float = 2.2 if is_ads else 2.6
			for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				var perp := Vector2(-dir.y, dir.x)
				var spts := PackedVector2Array([
					ctr + dir * gap_s,
					ctr + dir * (gap_s + seg_s * 0.36) + perp * hw_s,
					ctr + dir * (gap_s + seg_s),
					ctr + dir * (gap_s + seg_s * 0.36) - perp * hw_s
				])
				var srim := spts.duplicate()
				srim.append(spts[0])
				_crosshair.draw_polyline(srim, outline, 2.8, true)
				_crosshair.draw_colored_polygon(spts, c)
			_crosshair.draw_circle(ctr, 5.0, Color(c.r, c.g, c.b, 0.24))
			var spark_r: float = 2.8 if is_ads else 3.2
			var spark_pts := PackedVector2Array([
				ctr + Vector2(0.0, -spark_r),
				ctr + Vector2(spark_r, 0.0),
				ctr + Vector2(0.0, spark_r),
				ctr + Vector2(-spark_r, 0.0)
			])
			var spark_rim := spark_pts.duplicate()
			spark_rim.append(spark_pts[0])
			_crosshair.draw_polyline(spark_rim, outline, 2.4, true)
			_crosshair.draw_colored_polygon(spark_pts, c)
			_crosshair.draw_circle(ctr, 1.25, Color(1.0, 0.99, 0.92, 0.98))
		"cross":
			var gap_c: float = (2.6 if is_ads else 5.0) + bloom_px * 0.90
			var seg_c: float = 9.5 if is_ads else 11.5
			for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				var p1 := ctr + dir * gap_c
				var p2 := ctr + dir * (gap_c + seg_c)
				_crosshair.draw_line(p1, p2, outline, 3.3)
				_crosshair.draw_line(p1, p2, c, 1.55)
			_crosshair.draw_circle(ctr, 2.3, outline)
			_crosshair.draw_circle(ctr, 1.25, c)
		_:
			match cls_id:
				"warrior":
					var rad := (11.0 if is_ads else 14.5) + bloom_px
					var acc := Color(1.0, 0.86, 0.42, 0.96) if is_default_cream else c
					_crosshair.draw_arc(ctr, rad, -0.58, 0.58, 12, outline, 4.4)
					_crosshair.draw_arc(ctr, rad, -0.58, 0.58, 12, acc, 2.3)
					_crosshair.draw_arc(ctr, rad, PI - 0.58, PI + 0.58, 12, outline, 4.4)
					_crosshair.draw_arc(ctr, rad, PI - 0.58, PI + 0.58, 12, acc, 2.3)
					for dy: float in [-1.0, 1.0]:
						var p1 := ctr + Vector2(0.0, dy * (rad * 0.52))
						var p2 := ctr + Vector2(0.0, dy * (rad * 0.52 + 4.5))
						_crosshair.draw_line(p1, p2, outline, 3.6)
						_crosshair.draw_line(p1, p2, c, 1.8)
					_crosshair.draw_circle(ctr, 3.5, outline)
					_crosshair.draw_circle(ctr, 2.1, acc)
				"mage":
					var pulse := sin(Time.get_ticks_msec() * 0.006) * 0.9
					var rad := (10.5 if is_ads else 13.5) + bloom_px + pulse
					var mc := Color(0.45, 0.88, 1.0, 0.95) if is_default_cream else c
					var ember := Color(1.0, 0.68, 0.30, 0.96) if is_default_cream else c.lightened(0.18)
					_crosshair.draw_arc(ctr, rad, 0.0, TAU, 28, outline, 3.6)
					_crosshair.draw_arc(ctr, rad, 0.0, TAU, 28, mc, 1.7)
					for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
						var tip := ctr + dir * (rad + 4.5)
						var perp := Vector2(-dir.y, dir.x)
						var dpts := PackedVector2Array([
							tip + dir * 3.0, tip + perp * 2.4,
							tip - dir * 3.0, tip - perp * 2.4
						])
						_crosshair.draw_colored_polygon(dpts, ember)
					_crosshair.draw_circle(ctr, 3.6, outline)
					_crosshair.draw_circle(ctr, 2.2, ember)
				"assassin":
					var gap := (3.0 if is_ads else 6.0) + bloom_px * 0.85
					var seg := 14.0 if is_ads else 11.5
					var sc := (Color(0.76, 0.62, 0.98, 0.95) if is_ads else c) if is_default_cream else c
					var dot_c := Color(0.55, 0.96, 0.68, 0.98) if is_default_cream else c
					for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
						var p1 := ctr + dir * gap
						var p2 := ctr + dir * (gap + seg)
						_crosshair.draw_line(p1, p2, outline, 3.4)
						_crosshair.draw_line(p1, p2, sc, 1.6)
					for sx: float in [-1.0, 1.0]:
						var mx := ctr.x + sx * (gap + seg * 0.55)
						_crosshair.draw_line(Vector2(mx, ctr.y - 3.0), Vector2(mx, ctr.y + 3.0), outline, 2.8)
						_crosshair.draw_line(Vector2(mx, ctr.y - 2.5), Vector2(mx, ctr.y + 2.5), dot_c, 1.4)
					_crosshair.draw_circle(ctr, 2.8, outline)
					_crosshair.draw_circle(ctr, 1.5, dot_c)
				"hunter":
					var rad := (12.0 if is_ads else 16.0) + bloom_px
					var hc := Color(0.52, 0.94, 0.62, 0.96) if is_default_cream else c
					_crosshair.draw_arc(ctr, rad, -0.78, 0.78, 14, outline, 3.8)
					_crosshair.draw_arc(ctr, rad, -0.78, 0.78, 14, hc, 1.9)
					_crosshair.draw_arc(ctr, rad, PI - 0.78, PI + 0.78, 14, outline, 3.8)
					_crosshair.draw_arc(ctr, rad, PI - 0.78, PI + 0.78, 14, hc, 1.9)
					for ti in range(1, 4):
						var ty := ctr.y + 6.0 + float(ti) * 5.0
						var tw := 7.0 - float(ti) * 1.4
						_crosshair.draw_line(Vector2(ctr.x - tw, ty), Vector2(ctr.x + tw, ty), outline, 3.0)
						_crosshair.draw_line(Vector2(ctr.x - tw, ty), Vector2(ctr.x + tw, ty), c, 1.5)
					_crosshair.draw_circle(ctr, 3.3, outline)
					_crosshair.draw_circle(ctr, 1.9, hc)
				_:
					var gap := (4.0 if is_ads else 7.0) + bloom_px
					var seg := 8.5 if is_ads else 10.0
					for dir: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
						var p1 := ctr + dir * gap
						var p2 := ctr + dir * (gap + seg)
						_crosshair.draw_line(p1, p2, outline, 4.2)
						_crosshair.draw_line(p1, p2, c, 2.2)
					_crosshair.draw_circle(ctr, 3.4, outline)
					_crosshair.draw_circle(ctr, 2.0, c)

	if _hitmarker_timer > 0.0:
		var prog := clampf(_hitmarker_timer / (0.24 if _hitmarker_is_crit else 0.16), 0.0, 1.0)
		var pop_scale := lerpf(0.92, 1.42 if _hitmarker_is_crit else 1.24, prog)
		var m := 13.5 * pop_scale
		var i := 5.5 * pop_scale
		var hcol := Color(_hitmarker_col.r, _hitmarker_col.g, _hitmarker_col.b, clampf(prog * 1.35, 0.0, 1.0))
		for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
			var h1: Vector2 = ctr + corner * m
			var h2: Vector2 = ctr + corner * i
			_crosshair.draw_line(h1, h2, outline, 4.8)
			_crosshair.draw_line(h1, h2, hcol, 2.8)
			if _hitmarker_is_crit:
				var c1: Vector2 = ctr + corner * (m + 5.5)
				var c2: Vector2 = ctr + corner * (m + 2.0)
				_crosshair.draw_line(c1, c2, outline, 4.2)
				_crosshair.draw_line(c1, c2, Color(0.92, 0.36, 0.24, hcol.a), 2.4)

	if _high_ground_hit_timer > 0.0:
		var hg_prog: float = clampf(_high_ground_hit_timer / 1.15, 0.0, 1.0)
		var hg_alpha: float = clampf(hg_prog * 2.2, 0.0, 1.0)
		var lift_y: float = (1.0 - hg_prog) * 7.0
		var apex: Vector2 = ctr + Vector2(0.0, -25.0 - lift_y)
		var chev_pts := PackedVector2Array([apex + Vector2(-7.0, 5.0), apex, apex + Vector2(7.0, 5.0)])
		_crosshair.draw_polyline(chev_pts, Color(0.06, 0.08, 0.07, hg_alpha * 0.95), 4.2, true)
		_crosshair.draw_polyline(chev_pts, Color(1.0, 0.92, 0.38, hg_alpha), 2.2, true)

	if _armor_break_burst_timer > 0.0:
		var ab_frac: float = 1.0 - clampf(_armor_break_burst_timer / 0.38, 0.0, 1.0)
		var ab_ease: float = 1.0 - pow(1.0 - ab_frac, 2.2)
		var ab_alpha: float = clampf((_armor_break_burst_timer / 0.38) * 1.45, 0.0, 1.0)
		var ab_rad: float = lerpf(15.0, 38.0, ab_ease)
		var cyan_c := Color(0.38, 0.96, 1.0, ab_alpha)
		var gold_c := Color(1.0, 0.88, 0.36, ab_alpha)
		var ab_ol := Color(0.06, 0.10, 0.12, ab_alpha * 0.92)
		for qi in range(4):
			var q_ang: float = PI * 0.25 + float(qi) * (PI * 0.5)
			var q_dir := Vector2(cos(q_ang), sin(q_ang))
			var q_perp := Vector2(-q_dir.y, q_dir.x)
			var shard_c: Vector2 = ctr + q_dir * (ab_rad * 0.92)
			var sh_len: float = lerpf(8.5, 4.2, ab_frac)
			var sh_w: float = lerpf(4.4, 1.8, ab_frac)
			var shard_pts := PackedVector2Array([
				shard_c + q_dir * sh_len,
				shard_c + q_perp * sh_w,
				shard_c - q_dir * (sh_len * 0.55),
				shard_c - q_perp * sh_w
			])
			_crosshair.draw_colored_polygon(shard_pts, cyan_c if (qi % 2 == 0) else gold_c)
			var sh_rim := shard_pts.duplicate()
			sh_rim.append(shard_pts[0])
			_crosshair.draw_polyline(sh_rim, ab_ol, 1.5)
		for ai in range(4):
			var a0: float = float(ai) * (PI * 0.5) - 0.30
			var a1: float = a0 + 0.60
			_crosshair.draw_arc(ctr, ab_rad * 0.72, a0, a1, 8, ab_ol, 4.2)
			_crosshair.draw_arc(ctr, ab_rad * 0.72, a0, a1, 8, cyan_c if ai % 2 == 0 else gold_c, 2.2)

	if _chicken_knock_burst_timer > 0.0:
		var ck_frac: float = 1.0 - clampf(_chicken_knock_burst_timer / 0.48, 0.0, 1.0)
		var ck_ease: float = 1.0 - pow(1.0 - ck_frac, 2.0)
		var ck_alpha: float = clampf((_chicken_knock_burst_timer / 0.48) * 1.40, 0.0, 1.0)
		var ck_rad: float = lerpf(15.0, 42.0, ck_ease)
		var ck_gold := Color(1.0, 0.88, 0.32, ck_alpha)
		var ck_cream := Color(1.0, 0.96, 0.78, ck_alpha)
		var ck_ol := Color(0.14, 0.09, 0.04, ck_alpha * 0.92)
		_crosshair.draw_arc(ctr, ck_rad, 0.0, TAU, 28, ck_ol, 4.4)
		_crosshair.draw_arc(ctr, ck_rad, 0.0, TAU, 28, ck_gold, 2.2)
		for fi in range(6):
			var f_ang: float = -PI * 0.5 + float(fi) * (TAU / 6.0) + ck_frac * 0.35
			var f_dir := Vector2(cos(f_ang), sin(f_ang))
			var f_perp := Vector2(-f_dir.y, f_dir.x)
			var f_base: Vector2 = ctr + f_dir * (ck_rad * 0.76)
			var f_len: float = lerpf(9.5, 5.5, ck_frac)
			var f_w: float = lerpf(3.4, 1.8, ck_frac)
			var feather_pts := PackedVector2Array([
				f_base + f_dir * f_len,
				f_base + f_dir * (f_len * 0.30) + f_perp * f_w,
				f_base - f_dir * (f_len * 0.35),
				f_base + f_dir * (f_len * 0.30) - f_perp * f_w
			])
			_crosshair.draw_colored_polygon(feather_pts, ck_cream if (fi % 2 == 0) else ck_gold)
			var f_rim := feather_pts.duplicate()
			f_rim.append(feather_pts[0])
			_crosshair.draw_polyline(f_rim, ck_ol, 1.2)

	if _elemental_ring_timer > 0.0:
		var er_frac: float = 1.0 - clampf(_elemental_ring_timer / 0.42, 0.0, 1.0)
		var er_ease: float = 1.0 - pow(1.0 - er_frac, 2.2)
		var er_alpha: float = clampf((_elemental_ring_timer / 0.42) * 1.45, 0.0, 1.0)
		var er_rad: float = lerpf(16.0, 46.0, er_ease)
		var er_c := Color(_elemental_ring_col.r, _elemental_ring_col.g, _elemental_ring_col.b, er_alpha)
		var er_ol := Color(0.06, 0.08, 0.10, er_alpha * 0.90)
		_crosshair.draw_arc(ctr, er_rad, 0.0, TAU, 32, er_ol, 5.2)
		_crosshair.draw_arc(ctr, er_rad, 0.0, TAU, 32, er_c, 2.6)
		_crosshair.draw_arc(ctr, er_rad * 0.68, 0.0, TAU, 24, Color(1.0, 0.97, 0.88, er_alpha * 0.85), 1.6)
		for si in range(8):
			var sa: float = float(si) * (TAU / 8.0) + er_frac * 0.45
			var sdir := Vector2(cos(sa), sin(sa))
			var sp1: Vector2 = ctr + sdir * (er_rad * 0.84)
			var sp2: Vector2 = ctr + sdir * (er_rad + 6.5)
			_crosshair.draw_line(sp1, sp2, er_ol, 3.2)
			_crosshair.draw_line(sp1, sp2, er_c, 1.6)

	var font := get_theme_default_font()
	if font != null and not _combat_popups.is_empty():
		var banner_bottom := 64.0
		if _top_center_box != null:
			for ch in _top_center_box.get_children():
				if ch is Control and (ch as Control).visible:
					var br: Rect2 = (ch as Control).get_global_rect()
					banner_bottom = maxf(banner_bottom, br.end.y)
		if _duel_scoreboard_panel != null and _duel_scoreboard_panel.visible:
			banner_bottom = maxf(banner_bottom, _duel_scoreboard_panel.get_global_rect().end.y)
		if _duel_countdown_panel != null and _duel_countdown_panel.visible:
			banner_bottom = maxf(banner_bottom, _duel_countdown_panel.get_global_rect().end.y)
		if _target_preview_panel != null and _target_preview_panel.visible:
			banner_bottom = maxf(banner_bottom, _target_preview_panel.get_global_rect().end.y)
		if _safe_zone_guide_panel != null and _safe_zone_guide_panel.visible:
			banner_bottom = maxf(banner_bottom, _safe_zone_guide_panel.get_global_rect().end.y)
		var safe_top := banner_bottom + 14.0
		var safe_bot := ctr.y - 110.0
		var stack_above := (safe_bot - safe_top) >= 64.0
		for idx in range(_combat_popups.size()):
			var pop: Dictionary = _combat_popups[idx]
			var rem: float = float(pop["timer"])
			var dur: float = maxf(0.01, float(pop["max_time"]))
			var frac := 1.0 - clampf(rem / dur, 0.0, 1.0)
			var alpha := clampf((rem / dur) * 2.2, 0.0, 1.0)
			var py: float
			if stack_above:
				py = minf(safe_bot, safe_top + 22.0 + float(idx) * 28.0) - frac * 6.0
			else:
				py = ctr.y + 72.0 + float(idx) * 28.0 + frac * 8.0
			var txt: String = String(pop["text"])
			var pcol: Color = pop["col"]
			var t_sz: Vector2 = font.get_string_size(txt, HORIZONTAL_ALIGNMENT_CENTER, -1, 14)
			var bw := maxf(168.0, t_sz.x + 28.0)
			var pill_rect := Rect2(ctr.x - bw * 0.5, py - 16.0, bw, 24.0)
			_crosshair.draw_rect(pill_rect, Color(0.137, 0.180, 0.161, alpha * 0.88), true)
			_crosshair.draw_rect(pill_rect, Color(0.788, 0.592, 0.275, alpha * 0.90), false, 1.4)
			var draw_col := Color(pcol.r, pcol.g, pcol.b, alpha)
			var draw_ol := Color(0.06, 0.08, 0.07, alpha * 0.98)
			_crosshair.draw_string_outline(font, Vector2(ctr.x - 320.0, py), txt, HORIZONTAL_ALIGNMENT_CENTER, 640.0, 14, 3, draw_ol)
			_crosshair.draw_string(font, Vector2(ctr.x - 320.0, py), txt, HORIZONTAL_ALIGNMENT_CENTER, 640.0, 14, draw_col)


func _draw_damage_overlay() -> void:
	if _damage_overlay == null:
		return
	var sz := _damage_overlay.size
	if sz.x < 10.0 or sz.y < 10.0:
		return

	var low_hp_alpha := 0.0
	if is_instance_valid(_player) and _player.life_state == Combatant.LifeState.HUMAN and _player.max_hp > 0.0:
		var hp_ratio := _player.hp / _player.max_hp
		if hp_ratio < 0.30:
			var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
			low_hp_alpha = (1.0 - hp_ratio / 0.30) * (0.14 + 0.14 * pulse)

	var vig_a := maxf(maxf(_hit_vignette_alpha, low_hp_alpha), _storm_warn_pulse_alpha)
	if vig_a > 0.005:
		var base_c := GhibliUI.TERRACOTTA
		if _hit_vignette_alpha >= low_hp_alpha and _hit_vignette_alpha >= _storm_warn_pulse_alpha:
			base_c = _hit_vignette_color
		elif _storm_warn_pulse_alpha > low_hp_alpha:
			base_c = GameConfig.get_cb_color("storm_danger", GhibliUI.LAVENDER_DUSK)
		for layer in range(3):
			var band := 18.0 + float(layer) * 24.0
			var la := vig_a * (0.42 - float(layer) * 0.12)
			var lc := Color(base_c.r, base_c.g, base_c.b, clampf(la, 0.0, 0.65))
			_damage_overlay.draw_rect(Rect2(0.0, 0.0, sz.x, band), lc)
			_damage_overlay.draw_rect(Rect2(0.0, sz.y - band, sz.x, band), lc)
			_damage_overlay.draw_rect(Rect2(0.0, band, band, maxf(0.0, sz.y - band * 2.0)), lc)
			_damage_overlay.draw_rect(Rect2(sz.x - band, band, band, maxf(0.0, sz.y - band * 2.0)), lc)

	if _speed_lines_alpha > 0.005 and not _photo_mode_hud:
		var s_ctr := sz * 0.5
		var hx := maxf(1.0, s_ctr.x)
		var hy := maxf(1.0, s_ctr.y)
		var t_sec := float(Time.get_ticks_msec()) * 0.001
		var streak_count := 36
		for si in range(streak_count):
			var base_ang := (float(si) / float(streak_count)) * TAU
			var jitter_a := sin(float(si) * 2.37 + floor(t_sec * 11.0 + float(si) * 0.4) * 0.65) * 0.028
			var ang := base_ang + jitter_a
			var dir := Vector2(cos(ang), sin(ang))
			var t_edge := minf(hx / maxf(0.0001, absf(dir.x)), hy / maxf(0.0001, absf(dir.y)))
			var pulse_w := 0.55 + 0.45 * sin(t_sec * 15.0 + float(si) * 1.9)
			var inner_frac := lerpf(0.885, 0.945, 0.5 + 0.5 * cos(float(si) * 3.1 + t_sec * 9.0))
			var p_out := s_ctr + dir * (t_edge * 1.005)
			var p_in := s_ctr + dir * (t_edge * inner_frac)
			var perp := Vector2(-dir.y, dir.x)
			var w_out := lerpf(1.6, 3.2, pulse_w) * _speed_lines_alpha
			var streak_col := Color(0.76, 0.96, 1.0, _speed_lines_alpha * 0.50 * pulse_w) if (si % 3 == 0) else Color(0.99, 0.97, 0.92, _speed_lines_alpha * 0.44 * pulse_w)
			var tri_edge := PackedVector2Array([
				p_out + perp * (w_out * 1.35),
				p_out - perp * (w_out * 1.35),
				p_in
			])
			_damage_overlay.draw_colored_polygon(tri_edge, Color(0.14, 0.30, 0.42, _speed_lines_alpha * 0.16 * pulse_w))
			var tri_streak := PackedVector2Array([
				p_out + perp * w_out,
				p_out - perp * w_out,
				p_in
			])
			_damage_overlay.draw_colored_polygon(tri_streak, streak_col)

	if _wind_step_flash_timer > 0.0 and not _photo_mode_hud:
		var ws_frac: float = 1.0 - clampf(_wind_step_flash_timer / 0.38, 0.0, 1.0)
		var ws_alpha: float = clampf((_wind_step_flash_timer / 0.38) * 1.35, 0.0, 1.0)
		var ws_col := Color(0.38, 0.96, 0.68).lerp(Color(1.0, 0.90, 0.44), 0.35 + 0.35 * sin(ws_frac * PI))
		for wl in range(2):
			var wband := 14.0 + float(wl) * 18.0
			var wlc := Color(ws_col.r, ws_col.g, ws_col.b, ws_alpha * (0.28 - float(wl) * 0.11))
			_damage_overlay.draw_rect(Rect2(0.0, 0.0, sz.x, wband), wlc)
			_damage_overlay.draw_rect(Rect2(0.0, sz.y - wband, sz.x, wband), wlc)
			_damage_overlay.draw_rect(Rect2(0.0, wband, wband, maxf(0.0, sz.y - wband * 2.0)), wlc)
			_damage_overlay.draw_rect(Rect2(sz.x - wband, wband, wband, maxf(0.0, sz.y - wband * 2.0)), wlc)
		var wctr := sz * 0.5
		var whx := maxf(1.0, wctr.x)
		var why := maxf(1.0, wctr.y)
		for wi in range(16):
			var wang := (float(wi) / 16.0) * TAU + ws_frac * 0.25
			var wdir := Vector2(cos(wang), sin(wang))
			var wedge := minf(whx / maxf(0.0001, absf(wdir.x)), why / maxf(0.0001, absf(wdir.y)))
			var wp_out := wctr + wdir * (wedge * 0.99)
			var wp_in := wctr + wdir * (wedge * lerpf(0.89, 0.84, ws_frac))
			_damage_overlay.draw_line(wp_out, wp_in, Color(ws_col.r, ws_col.g, ws_col.b, ws_alpha * 0.58), 2.4)

	if not _damage_arcs.is_empty() and is_instance_valid(_player):
		var center := sz * 0.5
		var yaw := _player.get_camera_yaw()
		var fwd := Vector2(-sin(yaw), -cos(yaw))
		var right := Vector2(cos(yaw), -sin(yaw))
		var p_pos := _player.global_position
		for arc in _damage_arcs:
			var src: Vector3 = arc["src_pos"]
			var to_src := Vector2(src.x - p_pos.x, src.z - p_pos.z)
			if to_src.length_squared() < 0.04:
				continue
			to_src = to_src.normalized()
			var f_dot := to_src.dot(fwd)
			var r_dot := to_src.dot(right)
			var ang := atan2(-f_dot, r_dot)
			var fade := clampf(float(arc["timer"]) / maxf(0.01, float(arc["max_time"])), 0.0, 1.0)
			var base_col: Color = arc["col"]
			var glow_col := Color(base_col.r, base_col.g, base_col.b, fade * 0.34)
			var acol := Color(base_col.r, base_col.g, base_col.b, fade * 0.92)
			var core_col := Color(1.0, 0.94, 0.86, fade * 0.85)
			var rad := 98.0
			var arc_kind: String = String(arc.get("kind", "hp"))
			_damage_overlay.draw_arc(center, rad, ang - 0.38, ang + 0.38, 18, glow_col, 15.0)
			_damage_overlay.draw_arc(center, rad, ang - 0.34, ang + 0.34, 18, acol, 7.5)
			_damage_overlay.draw_arc(center, rad, ang - 0.24, ang + 0.24, 14, core_col, 2.2)
			if arc_kind == "shield_break":
				var sh_col := GameConfig.get_cb_color("shield_break", Color(0.84, 0.99, 1.0))
				sh_col.a = fade * 0.95
				_damage_overlay.draw_arc(center, rad + 9.0, ang - 0.44, ang - 0.14, 10, sh_col, 3.2)
				_damage_overlay.draw_arc(center, rad + 9.0, ang + 0.14, ang + 0.44, 10, sh_col, 3.2)
			var dir2 := Vector2(cos(ang), sin(ang))
			var perp2 := Vector2(-dir2.y, dir2.x)
			var tri := PackedVector2Array([
				center + dir2 * (rad + 16.0),
				center + dir2 * (rad + 2.0) + perp2 * 9.0,
				center + dir2 * (rad + 2.0) - perp2 * 9.0
			])
			_damage_overlay.draw_colored_polygon(tri, acol)


func _process(delta: float) -> void:
	if _hitmarker_timer > 0.0:
		_hitmarker_timer = maxf(0.0, _hitmarker_timer - delta)
		_crosshair.queue_redraw()
	if _high_ground_hit_timer > 0.0:
		_high_ground_hit_timer = maxf(0.0, _high_ground_hit_timer - delta)
		_crosshair.queue_redraw()
	if _armor_break_burst_timer > 0.0:
		_armor_break_burst_timer = maxf(0.0, _armor_break_burst_timer - delta)
		_crosshair.queue_redraw()
	if _chicken_knock_burst_timer > 0.0:
		_chicken_knock_burst_timer = maxf(0.0, _chicken_knock_burst_timer - delta)
		_crosshair.queue_redraw()
	if _elemental_ring_timer > 0.0:
		_elemental_ring_timer = maxf(0.0, _elemental_ring_timer - delta)
		_crosshair.queue_redraw()
	if _crosshair_bloom > 0.0:
		_crosshair_bloom = maxf(0.0, _crosshair_bloom - delta * 3.8)
		_crosshair.queue_redraw()
	if not _combat_popups.is_empty():
		var keep_pops: Array[Dictionary] = []
		for pop in _combat_popups:
			pop["timer"] = float(pop["timer"]) - delta
			if float(pop["timer"]) > 0.0:
				keep_pops.append(pop)
		_combat_popups = keep_pops
		_crosshair.queue_redraw()
	var redraw_dmg := false
	if _hit_vignette_alpha > 0.0:
		_hit_vignette_alpha = maxf(0.0, _hit_vignette_alpha - delta * 1.45)
		redraw_dmg = true
	if _storm_warn_pulse_alpha > 0.0:
		_storm_warn_pulse_alpha = maxf(0.0, _storm_warn_pulse_alpha - delta * 0.28)
		redraw_dmg = true
	if not _damage_arcs.is_empty():
		var next_arcs: Array[Dictionary] = []
		for arc in _damage_arcs:
			arc["timer"] = float(arc["timer"]) - delta
			if float(arc["timer"]) > 0.0:
				next_arcs.append(arc)
		_damage_arcs = next_arcs
		redraw_dmg = true
	if is_instance_valid(_player) and _player.life_state == Combatant.LifeState.HUMAN and _player.max_hp > 0.0 and (_player.hp / _player.max_hp) < 0.30:
		redraw_dmg = true
		_heartbeat_cd -= delta
		if _heartbeat_cd <= 0.0:
			_heartbeat_cd = 1.15
			if DisplayServer.get_name() != "headless":
				AudioManager.play_sfx("heartbeat_low", -8.0)
	else:
		_heartbeat_cd = 0.0
	var target_speed_a := 0.0
	if not _photo_mode_hud and is_instance_valid(_player) and _player.life_state != Combatant.LifeState.ELIMINATED and _player.has_method("get_speed_intensity"):
		var sp_raw: Variant = _player.call("get_speed_intensity")
		var sp_val: float = float(sp_raw) if sp_raw != null else 0.0
		if sp_val > 0.15:
			target_speed_a = clampf((sp_val - 0.15) / 0.85, 0.0, 1.0)
	var prev_speed_a := _speed_lines_alpha
	_speed_lines_alpha = 0.0 if _photo_mode_hud else move_toward(_speed_lines_alpha, target_speed_a, delta * (4.5 if target_speed_a > _speed_lines_alpha else 3.2))
	if _speed_lines_alpha > 0.005 or prev_speed_a > 0.005:
		redraw_dmg = true
	if _wind_step_flash_timer > 0.0:
		_wind_step_flash_timer = maxf(0.0, _wind_step_flash_timer - delta)
		redraw_dmg = true
	if redraw_dmg and _damage_overlay != null:
		_damage_overlay.queue_redraw()
	if _perf_hud_visible and not _photo_mode_hud:
		_perf_hud_accum += delta
		if _perf_hud_accum >= 0.35:
			_perf_hud_accum = 0.0
			_refresh_perf_hud()
	if _target_preview_panel != null and _target_preview_timer > 0.0:
		_target_preview_timer = maxf(0.0, _target_preview_timer - delta)
		if _target_preview_break_flash > 0.0:
			_target_preview_break_flash = maxf(0.0, _target_preview_break_flash - delta)
		if _target_preview_timer <= 0.0 or _photo_mode_hud:
			_target_preview_panel.visible = false
			if _target_preview_timer <= 0.0:
				_target_preview_panel.modulate.a = 0.0
				_target_preview_cum_dmg = 0.0
				_target_preview_victim = null
				_target_preview_victim_id = 0
		else:
			_layout_target_preview_panel()
			_sync_target_preview_bars()
			_target_preview_panel.visible = true
			_target_preview_panel.modulate.a = 1.0 if _target_preview_timer >= 0.40 else clampf(_target_preview_timer / 0.40, 0.0, 1.0)
	if is_instance_valid(_arm_bar):
		_arm_bar.tick_trail(delta)
	if is_instance_valid(_hp_bar):
		_hp_bar.tick_trail(delta)
	for entry in _ab_cards:
		var ic: AbilityIconView = entry.get("icon") as AbilityIconView
		if ic != null and ic.ready_flash > 0.0:
			ic.ready_flash = maxf(0.0, ic.ready_flash - delta * 2.8)
			ic.sync_visuals()
	if not _ab_tactical_card.is_empty():
		var tic: AbilityIconView = _ab_tactical_card.get("icon") as AbilityIconView
		if tic != null and tic.ready_flash > 0.0:
			tic.ready_flash = maxf(0.0, tic.ready_flash - delta * 2.8)
			tic.sync_visuals()
	if _starforged_badge != null and _starforged_badge.visible and _starforged_style != null:
		var sf_shimmer := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.008)
		_starforged_style.border_color = Color(1.0, 0.84, 0.22).lerp(Color(1.0, 0.98, 0.72), sf_shimmer * 0.65)
		if _starforged_lbl != null:
			_starforged_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.44).lerp(Color(1.0, 0.99, 0.82), sf_shimmer * 0.55))
	if _champion_streak_pill != null and _champion_streak_pill.visible and _champion_streak_style != null:
		var cs_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.010)
		_champion_streak_style.border_color = Color(1.0, 0.76, 0.22).lerp(Color(1.0, 0.95, 0.62), cs_pulse * 0.60)
	if _sky_momentum_pill != null and _sky_momentum_pill.visible and _sky_momentum_style != null:
		var sm_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.011)
		_sky_momentum_style.border_color = Color(0.36, 0.94, 0.98).lerp(Color(1.0, 0.90, 0.44), sm_pulse * 0.45)
	if _duel_scoreboard_panel != null and _duel_scoreboard_panel.visible and _duel_scoreboard_is_match_point and _duel_scoreboard_style != null:
		var mp_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.012)
		_duel_scoreboard_style.border_color = Color(1.0, 0.42, 0.22).lerp(Color(1.0, 0.92, 0.44), mp_pulse * 0.72)
	if _player != null:
		# Round 76: Event-driven 5-Step Onboarding Checklist NEVER auto-fades at 18s (advances via notify_onboarding_event!)
		_refresh_abilities_and_banners()
		if _compass != null:
			var yaw_q: int = int(round(_player.get_camera_yaw() * 180.0))
			var px_q: int = int(round(_player.global_position.x * 2.0))
			var pz_q: int = int(round(_player.global_position.z * 2.0))
			var c_sig: String = "%d:%d:%d:%s" % [yaw_q, px_q, pz_q, GameConfig.colorblind_mode]
			if c_sig != _last_compass_sig:
				_last_compass_sig = c_sig
				_compass.queue_redraw()
			else:
				_hud_dirty_redraws_skipped += 1
		var has_lantern_recon: bool = false
		if _world != null and ("sky_lantern_revealed_enemies" in _world):
			var raw_slr: Variant = _world.get("sky_lantern_revealed_enemies")
			if raw_slr is Dictionary and not (raw_slr as Dictionary).is_empty():
				has_lantern_recon = true
		var has_showdown_sonar: bool = false
		if _world != null and _world.has_method("get_final_showdown_info"):
			var fs_p: Variant = _world.call("get_final_showdown_info")
			if fs_p is Dictionary and bool((fs_p as Dictionary).get("active", false)) and float((fs_p as Dictionary).get("sonar_reveal_timer", 0.0)) > 0.0:
				has_showdown_sonar = true
		if _minimap != null and ((("scout_flare_timer" in _player) and float(_player.scout_flare_timer) > 0.0) or (_world != null and bool(_world.get("soot_goblin_active"))) or has_lantern_recon or has_showdown_sonar):
			_minimap.queue_redraw()
		if _map_overlay != null and _map_overlay.visible and _full_map != null and _world != null:
			var has_team_pings: bool = ("active_pings" in _world) and not (_world.active_pings as Array).is_empty()
			if bool(_world.get("soot_goblin_active")) or has_lantern_recon or has_showdown_sonar or has_team_pings:
				_full_map.queue_redraw()
		if _crosshair != null:
			var bow_q: int = int(round((float(_player.bow_draw_ratio) if ("bow_draw_ratio" in _player) else 0.0) * 50.0))
			var ads_q: int = 1 if (("is_ads" in _player) and bool(_player.is_ads)) else 0
			var x_sig: String = "%d:%d:%d:%d:%d:%s:%s" % [int(_player.life_state), bow_q, ads_q, int(round(_crosshair_bloom * 40.0)), int(_combat_popups.size()), GameConfig.crosshair_style, GameConfig.crosshair_color_id]
			if x_sig != _last_crosshair_sig:
				_last_crosshair_sig = x_sig
				_crosshair.queue_redraw()
			else:
				_hud_dirty_redraws_skipped += 1
	elif force_spectator_preview:
		_update_spectator_hud_panel()
	if _training_dps_panel != null and _training_dps_idle_timer > 0.0:
		_training_dps_idle_timer = maxf(0.0, _training_dps_idle_timer - delta)
		if _training_dps_idle_timer <= 0.0 or _photo_mode_hud:
			_training_dps_panel.visible = false
			_training_dps_panel.modulate.a = 0.0
		elif _training_dps_idle_timer < 0.75:
			_training_dps_panel.visible = true
			_training_dps_panel.modulate.a = clampf(_training_dps_idle_timer / 0.75, 0.0, 1.0)
		else:
			_training_dps_panel.visible = true
			_training_dps_panel.modulate.a = 1.0
	if _result_overlay != null and _result_overlay.visible and _victory_podium_pivot != null:
		if _podium_drag_pause > 0.0:
			_podium_drag_pause = maxf(0.0, _podium_drag_pause - delta)
		elif not _podium_dragging:
			_victory_podium_pivot.rotate_y(delta * 0.42)


func trigger_crosshair_bloom(amount: float = 1.0) -> void:
	var hg_mult: float = 0.78 if (is_instance_valid(_player) and _player.has_method("is_on_high_ground") and bool(_player.call("is_on_high_ground"))) else 1.0
	_crosshair_bloom = minf(1.45, _crosshair_bloom + amount * hg_mult)
	if _crosshair != null:
		_crosshair.queue_redraw()


func _l(en: String, th: String) -> String:
	return th if GameConfig.ui_language == "th" else en


func push_combat_popup(text: String, col: Color = Color(1.0, 0.90, 0.42)) -> void:
	for i in range(_combat_popups.size()):
		var pop: Dictionary = _combat_popups[i]
		var base_t: String = String(pop.get("base_text", pop.get("text", "")))
		if base_t == text:
			var cnt: int = int(pop.get("count", 1)) + 1
			pop["count"] = cnt
			pop["base_text"] = base_t
			pop["text"] = "%s ×%d" % [base_t, cnt]
			pop["col"] = col
			pop["timer"] = 1.45
			pop["max_time"] = 1.45
			if i != _combat_popups.size() - 1:
				_combat_popups.remove_at(i)
				_combat_popups.append(pop)
			if _crosshair != null:
				_crosshair.queue_redraw()
			return
	while _combat_popups.size() >= 2:
		_combat_popups.pop_front()
	_combat_popups.append({"text": text, "base_text": text, "count": 1, "col": col, "timer": 1.45, "max_time": 1.45})
	if _crosshair != null:
		_crosshair.queue_redraw()


func flash_hitmarker(is_chicken: bool, is_crit: bool = false) -> void:
	_hitmarker_is_crit = is_crit
	_hitmarker_timer = 0.24 if is_crit else 0.16
	_hitmarker_col = GhibliUI.TERRACOTTA if is_crit else (GhibliUI.HONEY_GOLD if is_chicken else Color(1.0, 0.92, 0.44))
	_crosshair.queue_redraw()


func show_high_ground_hit_cue() -> void:
	_high_ground_hit_timer = 1.15
	if not _hitmarker_is_crit:
		_hitmarker_timer = maxf(_hitmarker_timer, 0.22)
		_hitmarker_col = Color(1.0, 0.92, 0.36)
	var refreshed_existing: bool = false
	for pop in _combat_popups:
		if String(pop.get("text", "")).begins_with("⬆️ HIGH GROUND"):
			pop["timer"] = 1.45
			pop["max_time"] = 1.45
			refreshed_existing = true
			break
	if not refreshed_existing:
		push_combat_popup("⬆️ HIGH GROUND +10%", Color(1.0, 0.92, 0.38))
	if _crosshair != null:
		_crosshair.queue_redraw()


func show_hit_feedback(is_chicken: bool = false, is_crit: bool = false, is_high_ground: bool = false) -> void:
	flash_hitmarker(is_chicken, is_crit)
	if is_high_ground:
		show_high_ground_hit_cue()


func on_armor_break_confirm(victim: Variant = null) -> void:
	_armor_break_burst_timer = 0.38
	push_combat_popup(_l("🛡️ Armor Shattered!", "🛡️ เกราะแตก! (Armor Shattered!)"), Color(0.46, 0.96, 1.0))
	if victim is Object and is_instance_valid(victim as Object) and (victim as Object).get_instance_id() == _target_preview_victim_id:
		_target_preview_armor_broke = true
		_target_preview_break_flash = 0.55
		_sync_target_preview_bars()
	if _crosshair != null:
		_crosshair.queue_redraw()


func on_chicken_knockdown_confirm(_victim: Variant = null) -> void:
	_chicken_knock_burst_timer = 0.48
	push_combat_popup(_l("🐔 Chickened! Finish them!", "🐔 แปลงเป็นไก่แล้ว! รีบปิดงาน!"), Color(1.0, 0.88, 0.32))
	if _crosshair != null:
		_crosshair.queue_redraw()


func on_elemental_reaction_confirm(reaction_id: String, target_name: String = "", bonus_dmg: float = 0.0) -> void:
	var label_txt := I18nWorldStrings.elemental_reaction_banner(reaction_id, GameConfig.ui_language == "en")
	var col := Color(0.76, 0.96, 1.0)
	match reaction_id:
		"steam_burst": col = Color(0.62, 0.96, 1.0)
		"blazing_cyclone": col = Color(1.0, 0.56, 0.22)
		"glacial_shatter": col = Color(0.46, 0.90, 1.0)
		"astral_tempest": col = Color(0.86, 0.72, 1.0)
	if bonus_dmg > 0.5:
		if not target_name.is_empty():
			label_txt = "%s (%s +%d)" % [label_txt, target_name, int(round(bonus_dmg))]
		else:
			label_txt = "%s (+%d DMG)" % [label_txt, int(round(bonus_dmg))]
	elif not target_name.is_empty():
		label_txt = "%s (%s)" % [label_txt, target_name]
	_elemental_ring_timer = 0.42
	_elemental_ring_col = col
	push_combat_popup(label_txt, col)
	if _crosshair != null:
		_crosshair.queue_redraw()


func on_perfect_dodge_confirm(_threat_type: String = "projectile") -> void:
	_wind_step_flash_timer = 0.38
	push_combat_popup(GameConfig.tr_keyed("⚡ Perfect Dodge! (+15% OC & +10% Counter DMG)", "⚡ หลบพริ้วสมบูรณ์แบบ! (+15% OC & สวนแรง +10%)"), Color(0.46, 0.98, 0.72))
	if _damage_overlay != null:
		_damage_overlay.queue_redraw()


func show_forge_threat_alert(forge_name: String, dist_m: float) -> void:
	if _forge_threat_banner == null or _forge_threat_lbl == null:
		return
	_hide_toast_banners(_forge_threat_banner)
	if _quick_help_panel != null:
		_quick_help_panel.visible = false
	_forge_threat_lbl.text = GameConfig.tr_keyed("🔥 Enemy raiding %s! (%.0fm)", "🔥 ศัตรูกำลังบุก %s! (%.0f ม.)") % [forge_name, dist_m]
	if _photo_mode_hud:
		_forge_threat_banner.visible = false
		return
	_forge_threat_banner.visible = true
	_forge_threat_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	if _forge_threat_tween != null and _forge_threat_tween.is_valid():
		_forge_threat_tween.kill()
	_forge_threat_tween = create_tween()
	_forge_threat_tween.tween_interval(2.6)
	_forge_threat_tween.tween_property(_forge_threat_banner, "modulate:a", 0.0, 0.65)
	_forge_threat_tween.chain().tween_callback(func():
		if is_instance_valid(_forge_threat_banner):
			_forge_threat_banner.visible = false
	)


static func _dir_arrow_from_screen_vec(v: Vector2) -> String:
	if v.length_squared() < 0.0001:
		return "↑"
	var ang := atan2(v.y, v.x)
	var oct := posmod(int(round(ang / (PI * 0.25))), 8)
	var arrows := ["→", "↘", "↓", "↙", "←", "↖", "↑", "↗"]
	return arrows[oct]


func _get_top_center_stack_bottom() -> float:
	var top_y: float = 64.0
	if _compass != null and _compass.visible:
		top_y = maxf(top_y, _compass.offset_bottom + 6.0)
	if _top_center_box != null:
		var box_top: float = _top_center_box.offset_top
		var acc_y: float = box_top
		var sep: float = float(_top_center_box.get_theme_constant("separation"))
		var any_vis := false
		for ch in _top_center_box.get_children():
			if ch is Control and (ch as Control).visible:
				var c := ch as Control
				var ch_h: float = c.size.y if c.size.y > 4.0 else c.get_combined_minimum_size().y
				if c.size.y > 4.0:
					top_y = maxf(top_y, box_top + c.position.y + ch_h + 6.0)
				else:
					if any_vis:
						acc_y += sep
					acc_y += ch_h
					top_y = maxf(top_y, acc_y + 6.0)
				any_vis = true
	if _quick_help_panel != null and _quick_help_panel.visible:
		var qh_h: float = _quick_help_panel.size.y if _quick_help_panel.size.y > 4.0 else _quick_help_panel.get_combined_minimum_size().y
		top_y = maxf(top_y, _quick_help_panel.offset_top + qh_h + 6.0)
	return top_y


func _layout_target_preview_panel() -> void:
	var top_y: float = _get_top_center_stack_bottom()
	if _target_preview_panel != null:
		_target_preview_panel.offset_top = top_y
		_target_preview_panel.offset_bottom = top_y + 42.0
	_layout_safe_zone_guide_panel(top_y)


func _layout_safe_zone_guide_panel(base_top_y: float = -1.0) -> void:
	if _safe_zone_guide_panel == null:
		return
	var top_y: float = base_top_y if base_top_y >= 0.0 else _get_top_center_stack_bottom()
	if _target_preview_panel != null and _target_preview_panel.visible:
		top_y = maxf(top_y, _target_preview_panel.offset_bottom + 6.0)
	var g_h: float = maxf(26.0, _safe_zone_guide_panel.get_combined_minimum_size().y)
	_safe_zone_guide_panel.offset_top = top_y
	_safe_zone_guide_panel.offset_bottom = top_y + g_h


func update_safe_zone_guide(force_preview: bool = false) -> void:
	if _safe_zone_guide_panel == null or _safe_zone_guide_lbl == null:
		return
	var use_preview: bool = force_preview or force_safe_zone_guide_preview
	if _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible):
		_safe_zone_guide_panel.visible = false
		return
	if not is_instance_valid(_player) or _player.life_state == Combatant.LifeState.ELIMINATED:
		_safe_zone_guide_panel.visible = false
		return
	var has_storm: bool = (_world != null and ("storm_zone" in _world) and _world.storm_zone != null)
	if not use_preview:
		if not has_storm or GameConfig.match_pace == "explore" or GameConfig.match_mode == "duel_1v1":
			_safe_zone_guide_panel.visible = false
			return
	var safe_center := Vector2.ZERO
	var next_r: float = 120.0
	if has_storm:
		var szone: StormZone = _world.storm_zone
		safe_center = szone.next_center
		next_r = szone.next_radius
	var p_xz := Vector2(_player.global_position.x, _player.global_position.z)
	var to_safe: Vector2 = safe_center - p_xz
	var dist_to_safe: float = to_safe.length()
	if not use_preview and dist_to_safe <= next_r:
		_safe_zone_guide_panel.visible = false
		return
	var dist_edge_m: int = maxi(1, int(ceil(maxf(0.0, dist_to_safe - next_r))))
	var yaw: float = _player.get_camera_yaw()
	var fwd := Vector2(-sin(yaw), -cos(yaw))
	var right := Vector2(cos(yaw), -sin(yaw))
	var arrow := "↑"
	if to_safe.length_squared() > 0.01:
		var dn := to_safe.normalized()
		arrow = _dir_arrow_from_screen_vec(Vector2(dn.dot(right), -dn.dot(fwd)))
	var storm_runner_on: bool = bool(_player.get("is_storm_runner_active")) if ("is_storm_runner_active" in _player) else false
	if storm_runner_on:
		_safe_zone_guide_lbl.text = GameConfig.tr_keyed("🌀 Safe Zone %dm %s • 🌪️ Storm Runner +10%%", "🌀 เข้าวงปลอดภัย %d ม. %s • 🌪️ สายลมหนีพายุ +10%%") % [dist_edge_m, arrow]
		if _safe_zone_guide_style != null:
			_safe_zone_guide_style.border_color = Color(1.0, 0.86, 0.32)
	else:
		_safe_zone_guide_lbl.text = GameConfig.tr_keyed("🌀 Safe Zone %dm %s", "🌀 เข้าวงปลอดภัย %d ม. %s") % [dist_edge_m, arrow]
		if _safe_zone_guide_style != null:
			_safe_zone_guide_style.border_color = Color(0.86, 0.64, 1.0).lerp(GhibliUI.HONEY_GOLD, 0.42)
	_layout_safe_zone_guide_panel()
	_safe_zone_guide_panel.visible = true


func _layout_loot_toast_container() -> void:
	if _loot_toast_container == null:
		return
	var vp_sz: Vector2 = size if (size.x > 10.0 and size.y > 10.0) else get_viewport_rect().size
	var bot_offset: float = -96.0
	var dock_right_x: float = vp_sz.x + (_bottom_right_dock.offset_right if _bottom_right_dock != null else -14.0)
	var dock_bot_y: float = vp_sz.y + (_bottom_right_dock.offset_bottom if _bottom_right_dock != null else -12.0)
	var dock_top_y: float = vp_sz.y - 84.0
	var legend_top_y: float = dock_bot_y
	var buff_left_x: float = dock_right_x - 180.0
	if _bottom_right_dock != null:
		var sep: float = float(_bottom_right_dock.get_theme_constant("separation"))
		var stack_h: float = 0.0
		var vis_cnt: int = 0
		var highest_y: float = dock_bot_y
		for ch in _bottom_right_dock.get_children():
			if ch is Control and (ch as Control).visible:
				var c := ch as Control
				var ch_h: float = maxf(c.size.y, c.get_combined_minimum_size().y)
				if ch_h > 1.0:
					if vis_cnt > 0:
						stack_h += sep
					stack_h += ch_h
					vis_cnt += 1
				var cr := c.get_global_rect()
				if cr.size.y > 2.0:
					highest_y = minf(highest_y, cr.position.y - global_position.y)
				if c is HBoxContainer:
					for hch in c.get_children():
						if hch is Control and (hch as Control).visible:
							var hc := hch as Control
							var hcr := hc.get_global_rect()
							var hw: float = maxf(hcr.size.x, hc.get_combined_minimum_size().x)
							var hx: float = (hcr.position.x - global_position.x) if hcr.size.x > 2.0 else (dock_right_x - hw)
							buff_left_x = minf(buff_left_x, hx)
				else:
					var cw: float = maxf(cr.size.x, c.get_combined_minimum_size().x)
					var cx: float = (cr.position.x - global_position.x) if cr.size.x > 2.0 else (dock_right_x - cw)
					buff_left_x = minf(buff_left_x, cx)
		var min_top_y: float = dock_bot_y - stack_h
		dock_top_y = minf(highest_y, min_top_y)
		var dock_top_offset: float = dock_top_y - vp_sz.y
		bot_offset = minf(-96.0, dock_top_offset - 8.0)

	var top_right_bot_y: float = 220.0
	if _top_right_dock != null:
		for ch in _top_right_dock.get_children():
			if ch is Control and (ch as Control).visible:
				var c := ch as Control
				if c == _feed_vbox:
					for fc in _feed_vbox.get_children():
						if fc is Control and (fc as Control).visible:
							var fcr := (fc as Control).get_global_rect()
							if fcr.size.y > 2.0:
								top_right_bot_y = maxf(top_right_bot_y, fcr.end.y - global_position.y)
				else:
					var cr := c.get_global_rect()
					if cr.size.y > 2.0:
						top_right_bot_y = maxf(top_right_bot_y, cr.end.y - global_position.y)

	var needed_h: float = 0.0
	var toast_cnt: int = 0
	for lc in _loot_toast_container.get_children():
		if lc is Control and (lc as Control).visible:
			var c := lc as Control
			var lh: float = maxf(22.0, maxf(c.size.y, c.get_combined_minimum_size().y))
			if toast_cnt > 0:
				needed_h += 3.0
			needed_h += lh
			toast_cnt += 1
	needed_h = maxf(needed_h, 24.0)

	var top_edge_if_above: float = (vp_sz.y + bot_offset) - needed_h
	var use_dense: bool = (toast_cnt > 0 and top_edge_if_above < top_right_bot_y + 6.0)
	var max_lbl_w: float = 286.0
	if use_dense:
		# Dense 720p fallback: tuck strictly between SkillBarPanel/SpectatorHudPanel and Campfire/buff-pill column, above DuoLegendPanel
		var skill_right_x: float = (vp_sz.x * 0.5) + 224.0
		if _spectator_hud_panel != null and _spectator_hud_panel.visible:
			var sp_r_x: float = (vp_sz.x * 0.5) + _spectator_hud_panel.offset_right
			if _spectator_hud_panel.size.x > 4.0:
				sp_r_x = _spectator_hud_panel.get_global_rect().end.x - global_position.x
			skill_right_x = maxf(skill_right_x, sp_r_x)
		var right_x: float = buff_left_x - 8.0
		var max_w: float = maxf(210.0, right_x - (skill_right_x + 8.0))
		max_lbl_w = maxf(186.0, max_w - 24.0)
		var right_off: float = -(vp_sz.x - right_x)
		var left_off: float = right_off - max_w
		var safe_bot_y: float = legend_top_y - 6.0
		if _skill_bar_panel != null and _skill_bar_panel.visible:
			safe_bot_y = minf(safe_bot_y, vp_sz.y - 42.0)
		if _spectator_hud_panel != null and _spectator_hud_panel.visible and right_x - (skill_right_x + 8.0) < 210.0:
			var sp_top_y: float = vp_sz.y + _spectator_hud_panel.offset_top
			if _spectator_hud_panel.size.y > 4.0:
				sp_top_y = _spectator_hud_panel.get_global_rect().position.y - global_position.y
			safe_bot_y = minf(safe_bot_y, sp_top_y - 6.0)
			max_w = maxf(210.0, right_x - ((vp_sz.x * 0.5) + 224.0 + 8.0))
			max_lbl_w = maxf(186.0, max_w - 24.0)
			left_off = right_off - max_w
		_loot_toast_container.offset_left = left_off
		_loot_toast_container.offset_right = right_off
		_loot_toast_container.offset_bottom = -(vp_sz.y - safe_bot_y)
		_loot_toast_container.offset_top = -(vp_sz.y - safe_bot_y) - 104.0
	else:
		_loot_toast_container.offset_left = -326.0
		_loot_toast_container.offset_right = -16.0
		_loot_toast_container.offset_bottom = bot_offset
		_loot_toast_container.offset_top = bot_offset - 104.0

	for lc in _loot_toast_container.get_children():
		if lc is PanelContainer:
			for sub in lc.get_children():
				if sub is Label:
					var lbl := sub as Label
					# Measure with the font and size the label is drawn with; a smaller size here cut the end off with "..."
					var lbl_font: Font = lbl.get_theme_font("font")
					var nat_w: float = lbl_font.get_string_size(lbl.text, HORIZONTAL_ALIGNMENT_RIGHT, -1, lbl.get_theme_font_size("font_size")).x + 8.0 if lbl_font != null else 200.0
					lbl.clip_text = true
					lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
					lbl.custom_minimum_size.x = minf(nat_w, max_lbl_w)


func push_loot_pickup_toast(text: String, col: Color = Color(1.0, 0.90, 0.44)) -> void:
	if _loot_toast_container == null or text.is_empty():
		return
	while _loot_toast_container.get_child_count() >= 3:
		var oldest := _loot_toast_container.get_child(0)
		_loot_toast_container.remove_child(oldest)
		oldest.queue_free()
	var pill := PanelContainer.new()
	pill.name = "LootPickupToast"
	pill.size_flags_horizontal = Control.SIZE_SHRINK_END
	pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := GhibliUI.make_slate_style(Color(0.105, 0.145, 0.130, 0.93), col, 7, 3, 1, 9, 3)
	pill.add_theme_stylebox_override("panel", sb)
	var lbl := Label.new()
	lbl.text = text
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	lbl.clip_text = true
	lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	lbl.add_theme_font_size_override("font_size", 12)
	lbl.add_theme_color_override("font_color", col.lightened(0.24))
	_apply_outline(lbl, 2)
	pill.add_child(lbl)
	pill.modulate.a = 0.0
	_loot_toast_container.add_child(pill)
	_loot_toast_container.visible = (not _photo_mode_hud)
	_layout_loot_toast_container()
	var tw := pill.create_tween()
	tw.tween_property(pill, "modulate:a", 1.0, 0.12)
	tw.tween_interval(1.63)
	tw.tween_property(pill, "modulate:a", 0.0, 0.45)
	tw.chain().tween_callback(pill.queue_free)


func _collect_visible_child_rects(container: Control, out_rects: Array[Rect2]) -> void:
	if container == null or not container.visible:
		return
	for ch in container.get_children():
		if ch is Control and (ch as Control).visible:
			var c := ch as Control
			var gr := c.get_global_rect()
			if gr.size.x > 2.0 and gr.size.y > 2.0:
				out_rects.append(Rect2(gr.position - global_position, gr.size))


func _get_occupied_hud_rects(vp_sz: Vector2) -> Array[Rect2]:
	var rects: Array[Rect2] = []
	var direct_ctrls: Array[Control] = [
		_compass, _weather_status_wrap, _high_ground_badge, _quick_help_panel,
		_target_preview_panel, _safe_zone_guide_panel, _prompt_panel, _glider_prompt_panel,
		_form_action_banner, _buff_pill, _overcharge_panel, _skill_bar_panel, _spectator_hud_panel,
		_perk_draft_panel, _perf_hud_panel, _vault_key_badge, _channel_panel, _bot_left_panel
	]
	for ctrl in direct_ctrls:
		if ctrl != null and ctrl.visible:
			var gr := ctrl.get_global_rect()
			if gr.size.x > 2.0 and gr.size.y > 2.0:
				rects.append(Rect2(gr.position - global_position, gr.size))
	_collect_visible_child_rects(_top_center_box, rects)
	_collect_visible_child_rects(_top_left_dock, rects)
	_collect_visible_child_rects(_top_right_dock, rects)
	_collect_visible_child_rects(_bottom_right_dock, rects)
	_collect_visible_child_rects(_loot_toast_container, rects)
	rects.append(Rect2(vp_sz * 0.5 - Vector2(68.0, 54.0), Vector2(136.0, 108.0)))
	return rects


func _rect_overlaps_any(cand: Rect2, occupied: Array[Rect2]) -> bool:
	for r in occupied:
		if cand.grow(4.0).intersects(r):
			return true
	return false


func _update_partner_edge_indicator() -> void:
	if _partner_edge_indicator == null or _partner_edge_lbl == null:
		return
	if _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible):
		_partner_edge_indicator.visible = false
		return
	if not is_instance_valid(_player) or _player.life_state == Combatant.LifeState.ELIMINATED:
		_partner_edge_indicator.visible = false
		return
	var partner: Combatant = null
	if _world != null and _world.has_method("get_partner_combatant"):
		var p_raw: Variant = _world.call("get_partner_combatant")
		if p_raw is Combatant:
			partner = p_raw as Combatant
	if partner == null or not is_instance_valid(partner) or partner.life_state == Combatant.LifeState.ELIMINATED:
		_partner_edge_indicator.visible = false
		return
	var vp_sz: Vector2 = size
	if vp_sz.x < 100.0 or vp_sz.y < 100.0:
		var vrect := get_viewport_rect()
		vp_sz = vrect.size if vrect.size.x >= 100.0 else Vector2(1280.0, 720.0)
	var dist_f: float = _player.global_position.distance_to(partner.global_position)
	var p_world: Vector3 = partner.global_position + Vector3(0.0, 1.35, 0.0)
	var yaw: float = _player.get_camera_yaw()
	var fwd := Vector2(-sin(yaw), -cos(yaw))
	var right := Vector2(cos(yaw), -sin(yaw))
	var delta_xz := Vector2(partner.global_position.x - _player.global_position.x, partner.global_position.z - _player.global_position.z)
	var screen_dir := Vector2(delta_xz.dot(right), -delta_xz.dot(fwd))
	if screen_dir.length_squared() < 0.0001:
		screen_dir = Vector2(0.0, -1.0)
	else:
		screen_dir = screen_dir.normalized()

	var vp := get_viewport()
	var cam: Camera3D = vp.get_camera_3d() if vp != null else null
	var is_behind := false
	var is_offscreen := false
	var proj := vp_sz * 0.5
	if cam != null and is_instance_valid(cam):
		is_behind = cam.is_position_behind(p_world)
		proj = cam.unproject_position(p_world)
		var raw_vp_sz: Vector2 = vp.get_visible_rect().size
		if raw_vp_sz.x > 1.0 and raw_vp_sz.y > 1.0 and (absf(raw_vp_sz.x - vp_sz.x) > 1.0 or absf(raw_vp_sz.y - vp_sz.y) > 1.0):
			proj = proj * (vp_sz / raw_vp_sz)
		is_offscreen = is_behind or proj.x < 48.0 or proj.x > (vp_sz.x - 48.0) or proj.y < 48.0 or proj.y > (vp_sz.y - 48.0)
	else:
		var f_dot := delta_xz.dot(fwd)
		var r_dot := delta_xz.dot(right)
		is_behind = (f_dot <= 0.0)
		is_offscreen = is_behind or absf(r_dot) > maxf(1.0, f_dot) * 0.85
		if not is_behind and f_dot > 0.1:
			proj = Vector2(vp_sz.x * 0.5 + (r_dot / f_dot) * (vp_sz.x * 0.45), vp_sz.y * 0.48)

	if not is_offscreen and dist_f <= 32.0:
		_partner_edge_indicator.visible = false
		return

	var arrow: String = _dir_arrow_from_screen_vec(screen_dir)
	_partner_edge_lbl.text = GameConfig.tr_keyed("🤝 Partner %dm %s", "🤝 คู่หู %dm %s") % [int(round(dist_f)), arrow]
	if _partner_edge_style != null:
		if partner.life_state == Combatant.LifeState.CHICKEN:
			_partner_edge_style.border_color = Color(1.0, 0.72, 0.24)
			_partner_edge_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.52))
		else:
			_partner_edge_style.border_color = GhibliUI.SAGE_EMERALD.lerp(GhibliUI.HONEY_GOLD, 0.48)
			_partner_edge_lbl.add_theme_color_override("font_color", Color(0.84, 1.0, 0.86))

	var min_sz: Vector2 = _partner_edge_indicator.get_combined_minimum_size()
	var pill_sz := Vector2(maxf(min_sz.x, _partner_edge_indicator.size.x), maxf(min_sz.y, _partner_edge_indicator.size.y))
	pill_sz = Vector2(maxf(126.0, pill_sz.x), maxf(26.0, pill_sz.y))

	var min_x: float = 48.0
	var max_x: float = maxf(min_x, vp_sz.x - 48.0 - pill_sz.x)
	var min_y: float = 48.0
	var max_y: float = maxf(min_y, vp_sz.y - 48.0 - pill_sz.y)
	var inner_min_y: float = clampf(152.0, min_y, max_y)
	var inner_max_y: float = clampf(vp_sz.y - 196.0 - pill_sz.y, inner_min_y, max_y)

	var cand_ctr: Vector2
	if is_offscreen:
		var box_cx: float = (min_x + max_x + pill_sz.x) * 0.5
		var box_cy: float = (inner_min_y + inner_max_y + pill_sz.y) * 0.5
		var half_bx: float = maxf(30.0, (max_x - min_x) * 0.5)
		var half_by: float = maxf(30.0, (inner_max_y - inner_min_y) * 0.5)
		var tx: float = half_bx / maxf(0.0001, absf(screen_dir.x))
		var ty: float = half_by / maxf(0.0001, absf(screen_dir.y))
		cand_ctr = Vector2(box_cx, box_cy) + screen_dir * minf(tx, ty)
	else:
		cand_ctr = proj
		if cand_ctr.distance_to(vp_sz * 0.5) < 74.0:
			cand_ctr.y = vp_sz.y * 0.5 - 88.0

	var pos := Vector2(
		clampf(cand_ctr.x - pill_sz.x * 0.5, min_x, max_x),
		clampf(cand_ctr.y - pill_sz.y * 0.5, inner_min_y, inner_max_y)
	)
	var occupied: Array[Rect2] = _get_occupied_hud_rects(vp_sz)
	if _rect_overlaps_any(Rect2(pos, pill_sz), occupied):
		var best_pos: Vector2 = pos
		var best_d2: float = 1e18
		var found_clear := false
		var test_points: Array[Vector2] = []
		for r_hit in occupied:
			if Rect2(pos, pill_sz).grow(4.0).intersects(r_hit):
				test_points.append(Vector2(pos.x, r_hit.end.y + 6.0))
				test_points.append(Vector2(pos.x, r_hit.position.y - pill_sz.y - 6.0))
				test_points.append(Vector2(r_hit.position.x - pill_sz.x - 6.0, pos.y))
				test_points.append(Vector2(r_hit.end.x + 6.0, pos.y))
		test_points.append_array([
			Vector2(min_x, vp_sz.y * 0.5 - pill_sz.y * 0.5),
			Vector2(max_x, vp_sz.y * 0.5 - pill_sz.y * 0.5),
			Vector2(vp_sz.x * 0.5 - pill_sz.x * 0.5, inner_min_y),
			Vector2(vp_sz.x * 0.5 - pill_sz.x * 0.5, inner_max_y),
			Vector2(vp_sz.x * 0.34 - pill_sz.x * 0.5, inner_min_y),
			Vector2(vp_sz.x * 0.66 - pill_sz.x * 0.5, inner_min_y),
			Vector2(vp_sz.x * 0.34 - pill_sz.x * 0.5, inner_max_y),
			Vector2(vp_sz.x * 0.66 - pill_sz.x * 0.5, inner_max_y),
		])
		for tp in test_points:
			var cp := Vector2(clampf(tp.x, min_x, max_x), clampf(tp.y, min_y, max_y))
			if not _rect_overlaps_any(Rect2(cp, pill_sz), occupied):
				var d2 := cp.distance_squared_to(pos)
				if not found_clear or d2 < best_d2:
					found_clear = true
					best_d2 = d2
					best_pos = cp
		if found_clear:
			pos = best_pos
	_partner_edge_indicator.position = pos
	_partner_edge_indicator.visible = true


func _sync_target_preview_bars() -> void:
	if _target_preview_panel == null:
		return
	var v_obj: Object = _target_preview_victim
	var is_en_tp: bool = (GameConfig.ui_language == "en")
	var t_name: String = I18nWorldStrings.target_fallback_label("target", is_en_tp)
	var cls_tag: String = I18nWorldStrings.target_fallback_label("enemy", is_en_tp)
	var badge_col: Color = GhibliUI.HONEY_GOLD
	var hp_val: float = 0.0
	var hp_max: float = 1500.0
	var arm_val: float = 0.0
	var arm_max: float = 1500.0
	var is_chicken_t: bool = false
	var is_boss_t: bool = false
	if v_obj != null and is_instance_valid(v_obj):
		if "boss_name" in v_obj:
			is_boss_t = true
			t_name = String(v_obj.get("boss_name"))
			cls_tag = "👑 BOSS"
			badge_col = GhibliUI.LAVENDER_DUSK
			hp_val = maxf(0.0, float(v_obj.get("hp"))) if ("hp" in v_obj) else 0.0
			hp_max = maxf(1.0, float(v_obj.get("max_hp"))) if ("max_hp" in v_obj) else 4500.0
			arm_val = 0.0
			arm_max = 1.0
		else:
			if "display_name" in v_obj:
				t_name = String(v_obj.get("display_name"))
			elif "name" in v_obj:
				t_name = String(v_obj.get("name"))
			var ls_val: int = int(v_obj.get("life_state")) if ("life_state" in v_obj) else Combatant.LifeState.HUMAN
			is_chicken_t = (ls_val == Combatant.LifeState.CHICKEN)
			if is_chicken_t:
				cls_tag = I18nWorldStrings.target_fallback_label("chicken", is_en_tp)
				badge_col = GhibliUI.HONEY_GOLD
				hp_val = maxf(0.0, float(v_obj.get("chicken_hp"))) if ("chicken_hp" in v_obj) else (maxf(0.0, float(v_obj.get("hp"))) if ("hp" in v_obj) else 0.0)
				hp_max = Combatant.CHICKEN_MAX_HP
				arm_val = 0.0
				arm_max = 1.0
			else:
				var cid: String = String(v_obj.get("class_id")) if ("class_id" in v_obj) else ""
				match cid:
					"warrior":
						cls_tag = "⚔️ WAR"
						badge_col = Color(0.95, 0.42, 0.32)
					"mage":
						cls_tag = "✨ MAG"
						badge_col = Color(0.42, 0.78, 1.0)
					"assassin":
						cls_tag = "⚡ ASN"
						badge_col = Color(0.76, 0.54, 1.0)
					"hunter":
						cls_tag = "🎯 HNT"
						badge_col = Color(0.48, 0.92, 0.58)
					_:
						cls_tag = "🎯 TARGET"
						badge_col = GhibliUI.BRASS
				hp_val = maxf(0.0, float(v_obj.get("hp"))) if ("hp" in v_obj) else 0.0
				hp_max = maxf(1.0, float(v_obj.get("max_hp"))) if ("max_hp" in v_obj) else 1500.0
				arm_val = maxf(0.0, float(v_obj.get("armor"))) if ("armor" in v_obj) else 0.0
				arm_max = maxf(1.0, float(v_obj.get("max_armor"))) if ("max_armor" in v_obj) else 1500.0
	if _target_name_lbl != null:
		_target_name_lbl.text = t_name
	if _target_class_lbl != null:
		_target_class_lbl.text = cls_tag
	if _target_class_style != null:
		_target_class_style.border_color = badge_col
	if _target_dmg_lbl != null:
		_target_dmg_lbl.text = ("-%d" % int(round(_target_preview_cum_dmg))) if _target_preview_cum_dmg > 0.5 else ""
		_target_dmg_lbl.add_theme_color_override("font_color", Color(0.54, 0.98, 1.0) if _target_preview_break_flash > 0.0 else Color(1.0, 0.88, 0.44))
	if _target_prime_badge != null and _target_prime_lbl != null:
		var prime_el: String = ""
		if v_obj != null and is_instance_valid(v_obj):
			if v_obj.has_method("get_primed_element"):
				prime_el = String(v_obj.call("get_primed_element"))
			elif "primed_element" in v_obj:
				prime_el = String(v_obj.get("primed_element"))
		var prime_txt := ""
		var prime_col := Color(0.42, 0.90, 1.0)
		match prime_el:
			"frost":
				prime_txt = "❄️ Frost"
				prime_col = Color(0.42, 0.90, 1.0)
			"ember":
				prime_txt = "🔥 Ember"
				prime_col = Color(1.0, 0.56, 0.24)
			"gale":
				prime_txt = "🌪️ Gale"
				prime_col = Color(0.48, 0.96, 0.72)
			"starlight":
				prime_txt = "✨ Starlight"
				prime_col = Color(0.92, 0.76, 1.0)
		if prime_txt.is_empty():
			_target_prime_badge.visible = false
		else:
			_target_prime_badge.visible = true
			_target_prime_lbl.text = prime_txt
			_target_prime_lbl.add_theme_color_override("font_color", prime_col.lightened(0.28))
			if _target_prime_style != null:
				_target_prime_style.border_color = prime_col
	if _target_arm_bar != null:
		_target_arm_bar.max_value = arm_max
		_target_arm_bar.value = clampf(arm_val, 0.0, arm_max)
	if _target_hp_bar != null:
		_target_hp_bar.max_value = hp_max
		_target_hp_bar.value = clampf(hp_val, 0.0, hp_max)
	if _target_hp_fill != null:
		_target_hp_fill.bg_color = Color(0.96, 0.68, 0.22) if is_chicken_t else (GhibliUI.LAVENDER_DUSK if is_boss_t else GhibliUI.SAGE_EMERALD)
	if _target_preview_break_flash > 0.0:
		var crack_pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.045)
		var crack_col := Color(0.32, 0.94, 1.0).lerp(Color(0.90, 0.99, 1.0), crack_pulse)
		if _target_preview_style != null:
			_target_preview_style.border_color = crack_col
		if _target_arm_bg != null:
			_target_arm_bg.bg_color = Color(0.14, 0.48, 0.62, 0.96).lerp(Color(0.44, 0.94, 1.0, 0.98), crack_pulse * 0.65)
			_target_arm_bg.set_border_width_all(1)
			_target_arm_bg.border_color = crack_col
	else:
		if _target_preview_style != null:
			_target_preview_style.border_color = badge_col.lerp(GhibliUI.BRASS, 0.45)
		if _target_arm_bg != null:
			_target_arm_bg.bg_color = Color(0.08, 0.11, 0.10, 0.92)
			_target_arm_bg.set_border_width_all(0)


func show_target_health_preview(victim: Variant, dmg_amount: float = 0.0, broke_armor: bool = false) -> void:
	if _target_preview_panel == null or not (victim is Object) or not is_instance_valid(victim as Object):
		return
	var v_obj: Object = victim as Object
	var vid: int = v_obj.get_instance_id()
	if vid == _target_preview_victim_id and _target_preview_timer > 0.0:
		_target_preview_cum_dmg += maxf(0.0, dmg_amount)
	else:
		_target_preview_victim = v_obj
		_target_preview_victim_id = vid
		_target_preview_cum_dmg = maxf(0.0, dmg_amount)
		_target_preview_armor_broke = false
	if broke_armor:
		_target_preview_armor_broke = true
		_target_preview_break_flash = 0.55
	_target_preview_timer = 2.60
	_layout_target_preview_panel()
	_sync_target_preview_bars()
	if _photo_mode_hud:
		_target_preview_panel.visible = false
	else:
		_target_preview_panel.visible = true
		_target_preview_panel.modulate.a = 1.0


func flash_damage_taken(source_pos: Vector3, amount: float, is_storm: bool = false, hit_kind: String = "hp") -> void:
	var intensity := clampf(0.28 + (amount / 450.0) * 0.48, 0.30, 0.78)
	var arc_col := GameConfig.get_cb_color("threat_arc", Color(0.92, 0.32, 0.24))
	var vig_col := GameConfig.get_cb_color("threat_arc", GhibliUI.TERRACOTTA)
	var arc_dur := 1.25
	if is_storm:
		vig_col = GameConfig.get_cb_color("storm_danger", GhibliUI.LAVENDER_DUSK)
		arc_col = vig_col
	else:
		match hit_kind:
			"shield_break":
				arc_col = GameConfig.get_cb_color("shield_break", Color(0.68, 0.98, 1.0))
				vig_col = GameConfig.get_cb_color("armor_hit", Color(0.32, 0.88, 1.0))
				intensity = clampf(intensity + 0.16, 0.45, 0.86)
				arc_dur = 1.45
			"armor":
				arc_col = GameConfig.get_cb_color("armor_hit", Color(0.28, 0.86, 1.0))
				vig_col = arc_col.darkened(0.10)
			"boss":
				arc_col = GameConfig.get_cb_color("boss_hit", Color(1.0, 0.78, 0.22))
				vig_col = arc_col.darkened(0.08)
			_:
				arc_col = GameConfig.get_cb_color("threat_arc", Color(0.92, 0.32, 0.24))
				vig_col = GameConfig.get_cb_color("threat_arc", GhibliUI.TERRACOTTA)
	_hit_vignette_alpha = maxf(_hit_vignette_alpha, intensity)
	_hit_vignette_color = vig_col
	if not is_storm:
		if _damage_arcs.size() >= 4:
			_damage_arcs.pop_front()
		_damage_arcs.append({
			"src_pos": source_pos,
			"timer": arc_dur,
			"max_time": arc_dur,
			"col": arc_col,
			"kind": hit_kind
		})
	if _damage_overlay != null:
		_damage_overlay.queue_redraw()


func set_interaction_prompt(text: String) -> void:
	_base_interaction_prompt = text
	_update_starfall_interact_prompt()


func _update_starfall_interact_prompt() -> void:
	if _prompt_panel == null or _prompt_lbl == null:
		return
	if _photo_mode_hud:
		_prompt_panel.visible = false
		return
	var lines := _base_interaction_prompt.split("\n", true, 1)
	_prompt_cmp_lbl.visible = lines.size() > 1
	_prompt_panel.offset_top = -260.0 if lines.size() > 1 else -238.0
	if not _base_interaction_prompt.is_empty():
		_prompt_panel.visible = true
		_prompt_lbl.text = lines[0]
		if lines.size() > 1 and _prompt_cmp_lbl.text != lines[1]:
			_prompt_cmp_lbl.text = lines[1]
			var up := lines[1].contains("▲")
			_prompt_cmp_lbl.add_theme_color_override("font_color", GhibliUI.HONEY_GOLD if up == lines[1].contains("▼") else (Color(0.45, 0.96, 0.68) if up else Color(1.0, 0.62, 0.56)))
		return
	if _world != null and is_instance_valid(_player) and _player.life_state == Combatant.LifeState.HUMAN:
		var near_crystal: Dictionary = {}
		var best_d: float = 4.25
		var p_pos: Vector3 = _player.global_position
		for sf_c in MapCartography.gather_starfall_crystals(_world):
			var d: float = p_pos.distance_to(sf_c["pos"] as Vector3)
			if d <= best_d:
				best_d = d
				near_crystal = sf_c
		if not near_crystal.is_empty():
			var is_gold: bool = bool(near_crystal.get("is_golden", false))
			_prompt_lbl.text = GameConfig.tr_keyed("☄️ [{interact}] Pick up Golden Star Crystal!", "☄️ [{interact}] เก็บผลึกดาวคอนเปโตะ (ดาวทอง!)") if is_gold else GameConfig.tr_keyed("☄️ [{interact}] Pick up Konpeito Star Crystal", "☄️ [{interact}] เก็บผลึกดาวคอนเปโตะ")
			_prompt_panel.visible = true
			return
	_prompt_panel.visible = false
	_prompt_lbl.text = ""


func show_training_dps_hit(dmg: float, is_headshot: bool, rolling_dps: float, is_melee: bool = false) -> void:
	if _training_dps_panel == null:
		return
	_training_dps_idle_timer = 6.0
	if _training_dps_title_lbl != null:
		_training_dps_title_lbl.text = GameConfig.tr_keyed("🎯 Training Range DPS", "🎯 สนามซ้อมยิง (Training DPS)")
	if _training_dps_val_lbl != null:
		_training_dps_val_lbl.text = "%.0f DPS" % maxf(0.0, rolling_dps)
	if _training_dps_last_lbl != null:
		_training_dps_last_lbl.text = GameConfig.tr_keyed("Last Hit: %.0f", "นัดล่าสุด: %.0f") % maxf(0.0, dmg)
	var badge_txt := "🎯 HIT"
	var badge_col := Color(0.64, 0.98, 0.84)
	var border_col := GhibliUI.SAGE_EMERALD
	if is_headshot:
		badge_txt = "💀 HEADSHOT!"
		badge_col = Color(1.0, 0.44, 0.36)
		border_col = Color(1.0, 0.78, 0.24)
	elif is_melee:
		badge_txt = "🪓 MELEE CLEAVE!"
		badge_col = Color(1.0, 0.86, 0.36)
		border_col = Color(1.0, 0.70, 0.20)
	if _training_dps_badge_lbl != null:
		_training_dps_badge_lbl.text = badge_txt
		_training_dps_badge_lbl.add_theme_color_override("font_color", badge_col)
	if _training_dps_badge_style != null:
		_training_dps_badge_style.border_color = border_col
	if _training_dps_style != null:
		_training_dps_style.border_color = border_col if (is_headshot or is_melee) else GhibliUI.HONEY_GOLD
	if _result_ctrl != null and _world != null and "practice_dps" in _world:
		_result_ctrl.sync_practice_dps_telemetry(_world.practice_dps.get_snapshot(Time.get_ticks_msec() * 0.001), true)
	if not _photo_mode_hud:
		_training_dps_panel.visible = true
		_training_dps_panel.modulate.a = 1.0


func refresh_practice_dps_telemetry(snap: Dictionary) -> void:
	if _result_ctrl != null:
		_result_ctrl.sync_practice_dps_telemetry(snap)


func _hide_toast_banners(except_banner: Control) -> void:
	for b in [_streak_banner, _storm_phase_banner, _zone_banner, _duel_banner, _forge_threat_banner, _final_showdown_banner, _boss_enrage_banner, _sky_drop_banner]:
		if b != null and b != except_banner:
			b.visible = false


func show_sky_drop_banner(zone_title: String) -> void:
	if _sky_drop_banner == null or _sky_drop_lbl == null:
		return
	_hide_toast_banners(_sky_drop_banner)
	if _quick_help_panel != null:
		_quick_help_panel.visible = false
	var z_disp: String = zone_title.strip_edges()
	if z_disp.is_empty():
		z_disp = GameConfig.tr_keyed("Blue Chicken Island", "เกาะอาณาจักรไก่")
	_sky_drop_lbl.text = GameConfig.tr_keyed("🪂 Sky-Dropping into %s! (Steer with WASD)", "🪂 กำลังร่อนลงสู่ %s! (บังคับด้วย WASD)") % z_disp
	if _photo_mode_hud:
		_sky_drop_banner.visible = false
		return
	_sky_drop_banner.visible = true
	_sky_drop_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	_layout_target_preview_panel()
	if _sky_drop_tween != null and _sky_drop_tween.is_valid():
		_sky_drop_tween.kill()
	_sky_drop_tween = create_tween()
	_sky_drop_tween.tween_interval(3.55)
	_sky_drop_tween.tween_property(_sky_drop_banner, "modulate:a", 0.0, 0.65)
	_sky_drop_tween.chain().tween_callback(func():
		if is_instance_valid(_sky_drop_banner):
			_sky_drop_banner.visible = false
			_layout_target_preview_panel()
	)


func show_boss_enrage_banner(boss_name: String, _variant: String = "") -> void:
	if _boss_enrage_banner == null or _boss_enrage_lbl == null:
		return
	_hide_toast_banners(_boss_enrage_banner)
	if _quick_help_panel != null:
		_quick_help_panel.visible = false
	var bname_disp: String = boss_name.strip_edges()
	if bname_disp.is_empty():
		bname_disp = "World Boss"
	_boss_enrage_lbl.text = GameConfig.tr_keyed("🔥 BOSS ENRAGED! %s (PHASE 2!)", "🔥 บอสคลั่งเฟส 2! %s (PHASE 2 ENRAGE!)") % bname_disp
	if _photo_mode_hud:
		_boss_enrage_banner.visible = false
		return
	_boss_enrage_banner.visible = true
	_boss_enrage_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	_layout_target_preview_panel()
	if _boss_enrage_tween != null and _boss_enrage_tween.is_valid():
		_boss_enrage_tween.kill()
	_boss_enrage_tween = create_tween()
	_boss_enrage_tween.tween_interval(3.35)
	_boss_enrage_tween.tween_property(_boss_enrage_banner, "modulate:a", 0.0, 0.65)
	_boss_enrage_tween.chain().tween_callback(func():
		if is_instance_valid(_boss_enrage_banner):
			_boss_enrage_banner.visible = false
			_layout_target_preview_panel()
	)


func show_final_showdown_banner(rival_name: String) -> void:
	if _final_showdown_banner == null or _final_showdown_lbl == null:
		return
	_hide_toast_banners(_final_showdown_banner)
	if _quick_help_panel != null:
		_quick_help_panel.visible = false
	var rname_disp: String = rival_name.strip_edges()
	if rname_disp.is_empty():
		rname_disp = GameConfig.tr_keyed("Final Rival", "คู่ปรับคนสุดท้าย")
	_final_showdown_lbl.text = GameConfig.tr_keyed("⚔️ FINAL SHOWDOWN — vs %s!", "⚔️ ศึกตัดสินแชมป์เปี้ยน! FINAL SHOWDOWN — vs %s") % rname_disp
	if _photo_mode_hud:
		_final_showdown_banner.visible = false
		return
	_final_showdown_banner.visible = true
	_final_showdown_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	_layout_target_preview_panel()
	if _final_showdown_tween != null and _final_showdown_tween.is_valid():
		_final_showdown_tween.kill()
	_final_showdown_tween = create_tween()
	_final_showdown_tween.tween_interval(3.85)
	_final_showdown_tween.tween_property(_final_showdown_banner, "modulate:a", 0.0, 0.65)
	_final_showdown_tween.chain().tween_callback(func():
		if is_instance_valid(_final_showdown_banner):
			_final_showdown_banner.visible = false
	)


func show_kill_streak_banner(kills_count: int, killer_name: String) -> void:
	if _streak_banner == null or _streak_lbl == null:
		return
	_hide_toast_banners(_streak_banner)
	var tier := "UNSTOPPABLE KING! 🏆"
	if kills_count == 2:
		tier = "DOUBLE CLUCK! 🔥"
	elif kills_count == 3:
		tier = "TRIPLE FEATHER! ⚡"
	elif kills_count == 4:
		tier = "ROYAL RAMPAGE! 👑"
	_streak_lbl.text = "%s — %s (%d KILLS)" % [tier, killer_name, kills_count]
	if _multikill_bar != null:
		_multikill_bar.visible = false
	_streak_banner.visible = true
	_streak_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	if _streak_tween != null and _streak_tween.is_valid():
		_streak_tween.kill()
	_streak_tween = create_tween()
	_streak_tween.tween_interval(2.4)
	_streak_tween.tween_property(_streak_banner, "modulate:a", 0.0, 0.65)
	_streak_tween.chain().tween_callback(func():
		if is_instance_valid(_streak_banner):
			_streak_banner.visible = false
	)


func show_multi_kill_banner(combo_count: int, killer_name: String) -> void:
	if _streak_banner == null or _streak_lbl == null:
		return
	_hide_toast_banners(_streak_banner)
	var title := "👑 GODLIKE %dx MULTI-KILL!" % combo_count
	if combo_count == 2:
		title = "⚡ RAPID DOUBLE KILL!"
	elif combo_count == 3:
		title = "🔥 TRIPLE COMBO!"
	elif combo_count == 4:
		title = "💥 QUADRA FRENZY!"
	_streak_lbl.text = "%s — %s (+20 Shards)" % [title, killer_name]
	if _multikill_bar != null:
		_multikill_bar.visible = true
		_multikill_bar.value = Combatant.MULTI_KILL_WINDOW
	_streak_banner.visible = true
	_streak_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	if _streak_tween != null and _streak_tween.is_valid():
		_streak_tween.kill()
	_streak_tween = create_tween()
	_streak_tween.tween_interval(2.6)
	_streak_tween.tween_property(_streak_banner, "modulate:a", 0.0, 0.65)
	_streak_tween.chain().tween_callback(func():
		if is_instance_valid(_streak_banner):
			_streak_banner.visible = false
	)


func trigger_storm_countdown_warning(phase_num: int, secs_left: float) -> void:
	_storm_warn_pulse_alpha = maxf(_storm_warn_pulse_alpha, 0.56)
	if _damage_overlay != null:
		_damage_overlay.queue_redraw()
	push_combat_popup(GameConfig.tr_keyed("⏳ Arcane Storm Phase %d closing in %ds!", "⏳ หมอกเวทมนตร์เฟส %d จะบีบวงใน %d วิ!") % [phase_num, int(ceil(secs_left))], Color(0.84, 0.68, 1.0))


func show_storm_phase_banner(phase_num: int, dps_val: float) -> void:
	if _storm_phase_banner == null or _storm_phase_lbl == null:
		return
	_hide_toast_banners(_storm_phase_banner)
	_storm_phase_lbl.text = GameConfig.tr_keyed("⚡ ARCANE STORM PHASE %d — SHRINKING! (%d DPS)", "⚡ ARCANE STORM PHASE %d — กำลังบีบวง! (DMG %d/วิ)") % [phase_num, int(round(dps_val))]
	_storm_phase_banner.visible = true
	_storm_phase_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	if _storm_phase_tween != null and _storm_phase_tween.is_valid():
		_storm_phase_tween.kill()
	_storm_phase_tween = create_tween()
	_storm_phase_tween.tween_interval(3.0)
	_storm_phase_tween.tween_property(_storm_phase_banner, "modulate:a", 0.0, 0.75)
	_storm_phase_tween.chain().tween_callback(func():
		if is_instance_valid(_storm_phase_banner):
			_storm_phase_banner.visible = false
	)


func show_zone_banner(poi_name: String, poi_thai: String) -> void:
	if _zone_banner == null or _zone_banner_lbl == null:
		return
	_hide_toast_banners(_zone_banner)
	if GameConfig.ui_language == "en" or poi_thai.is_empty():
		_zone_banner_lbl.text = "🏰 %s" % poi_name
	else:
		_zone_banner_lbl.text = "🏰 %s — %s" % [poi_name, poi_thai]
	_zone_banner.visible = true
	_zone_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	if _zone_banner_tween != null and _zone_banner_tween.is_valid():
		_zone_banner_tween.kill()
	_zone_banner_tween = create_tween()
	_zone_banner_tween.tween_interval(2.4)
	_zone_banner_tween.tween_property(_zone_banner, "modulate:a", 0.0, 0.70)
	_zone_banner_tween.chain().tween_callback(func():
		if is_instance_valid(_zone_banner):
			_zone_banner.visible = false
	)


func show_duel_banner(title_txt: String, sub_txt: String) -> void:
	if _duel_banner == null or _duel_banner_lbl == null:
		return
	_hide_toast_banners(_duel_banner)
	_duel_banner_lbl.text = "%s\n%s" % [title_txt, sub_txt]
	_duel_banner.visible = true
	_duel_banner.modulate = Color(1.0, 1.0, 1.0, 1.0)
	if _duel_banner_tween != null and _duel_banner_tween.is_valid():
		_duel_banner_tween.kill()
	_duel_banner_tween = create_tween()
	_duel_banner_tween.tween_interval(2.6)
	_duel_banner_tween.tween_property(_duel_banner, "modulate:a", 0.0, 0.65)
	_duel_banner_tween.chain().tween_callback(func():
		if is_instance_valid(_duel_banner):
			_duel_banner.visible = false
	)


func push_kill_feed(msg: String, border_col: Color = GhibliUI.BRASS) -> void:
	var pill := PanelContainer.new()
	pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sb := GhibliUI.make_slate_style(Color(0.118, 0.155, 0.142, 0.92), border_col, 7, 1, 1, 11, 5)
	sb.border_width_left = 2
	sb.border_width_right = 4
	pill.add_theme_stylebox_override("panel", sb)

	var lbl := Label.new()
	lbl.text = msg
	lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lbl.add_theme_font_size_override("font_size", 12)
	lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	_apply_outline(lbl, 2)
	pill.add_child(lbl)

	pill.modulate.a = 0.0
	_feed_vbox.add_child(pill)
	while _feed_vbox.get_child_count() > 4:
		var old_kf := _feed_vbox.get_child(0)
		_feed_vbox.remove_child(old_kf)
		old_kf.queue_free()
	var tw := pill.create_tween()
	tw.tween_property(pill, "modulate:a", 1.0, 0.14)
	tw.tween_interval(4.4)
	tw.tween_property(pill, "modulate:a", 0.0, 0.7)
	tw.chain().tween_callback(pill.queue_free)


func refresh_player_stats(_c: Combatant) -> void:
	if _player == null:
		return
	var cdef := _player.get_class_def()
	var c_col: Color = cdef.get("color", GhibliUI.BRASS)
	var r_idx := clampi(_player.weapon_rarity, 0, 3)
	var rar: Dictionary = GameConfig.RARITY_TIERS[r_idx]
	var rar_col: Color = GameConfig.get_rarity_color(r_idx) if GameConfig.colorblind_mode != "normal" else (rar["color"] as Color)

	if _bot_left_style != null:
		_bot_left_style.border_color = GhibliUI.BRASS.lerp(c_col, 0.45)
	if _class_crest != null:
		_class_crest.class_id = _player.class_id
		_class_crest.accent_color = c_col
		_class_crest.queue_redraw()
	if _weapon_icon != null:
		_weapon_icon.texture = _get_ui_tex("weapon_%s" % _player.get_weapon_class())
	var is_starforged: bool = bool(_player.get("starforged_weapon")) if ("starforged_weapon" in _player) else false
	if _weapon_card_bg != null and _weapon_card_bg.material is ShaderMaterial:
		var wmat := _weapon_card_bg.material as ShaderMaterial
		wmat.set_shader_parameter("rarity_color", Color(1.0, 0.88, 0.30) if is_starforged else rar_col)
		wmat.set_shader_parameter("shimmer_strength", 1.0 if is_starforged else [0.08, 0.32, 0.65, 0.92][r_idx])
	if _weapon_card_bezel != null:
		_weapon_card_bezel.frame_color = Color(1.0, 0.90, 0.36) if is_starforged else rar_col
		_weapon_card_bezel.queue_redraw()
	if _weapon_stars_lbl != null:
		_weapon_stars_lbl.text = "★ STAR ★" if is_starforged else "★".repeat(r_idx + 1)
		_weapon_stars_lbl.add_theme_color_override("font_color", Color(1.0, 0.96, 0.52) if is_starforged else rar_col.lightened(0.22))

	var wdef: Dictionary = _player.get_weapon_def()
	var w_title := String(wdef.get("mythic_weapon_name", wdef["weapon_name"])) if r_idx >= 3 else String(wdef["weapon_name"])
	_weapon_lbl.text = w_title
	_weapon_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.58) if is_starforged else rar_col.lightened(0.18))
	if _rarity_lbl != null and _rarity_pill_style != null:
		var r_name := String(rar["name"]).to_upper()
		_rarity_lbl.text = r_name
		_rarity_lbl.add_theme_color_override("font_color", rar_col.lightened(0.28))
		_rarity_pill_style.border_color = rar_col
		_rarity_pill_style.bg_color = GhibliUI.TIMBER_DARK.lerp(rar_col, 0.22)
	if _starforged_badge != null:
		_starforged_badge.visible = is_starforged and (not _photo_mode_hud)

	if _passive_lbl != null and cdef.has("passive"):
		var pdef: Dictionary = cdef["passive"]
		if _player.has_method("get_passive_live_status"):
			var pst: Dictionary = _player.call("get_passive_live_status")
			var badge: String = String(pst.get("badge", ""))
			var is_act: bool = bool(pst.get("active", false))
			if GameConfig.ui_language == "en":
				match _player.class_id:
					"warrior":
						badge = "🛡️ Armor +18/s" if is_act else "Armor Ready"
					"mage":
						var mf_st: int = int(_player.get("arcane_flow_stacks")) if ("arcane_flow_stacks" in _player) else 0
						badge = ("✨ Flow x%d (+%d%%)" % [mf_st, mf_st * 6]) if mf_st > 0 else "Pot +30% / Flow"
					"assassin":
						var amb_p: bool = bool(_player.get("ambush_primed")) if ("ambush_primed" in _player) else is_act
						var spd_t: float = float(_player.get("_speed_boost_timer")) if ("_speed_boost_timer" in _player) else 0.0
						badge = "🗡️ Ambush +25%!" if amb_p else ("💨 Swift Stride" if spd_t > 0.0 else "Charging Ambush")
					"hunter":
						var h_fast: bool = (float(_player.get("_speed_boost_timer")) > 0.0) if ("_speed_boost_timer" in _player) else false
						badge = "🏹 Rapid Bow +25%!" if h_fast else ("🌿 Meadow +12%" if is_act else "Meadow +12% / Roll")
					_:
						badge = "Active"
			var pcol: Color = pst.get("color", Color(1.0, 0.90, 0.54))
			_passive_lbl.text = "★ %s • %s" % [String(pdef["name"]), badge] if not badge.is_empty() else "★ %s • %s" % [String(cdef["title"]), String(pdef["name"])]
			_passive_lbl.add_theme_color_override("font_color", pcol if is_act else Color(1.0, 0.90, 0.54))
		else:
			_passive_lbl.text = "★ %s • %s" % [String(cdef["title"]), String(pdef["name"])]
	if _active_perks_lbl != null:
		if not _player.active_perks.is_empty():
			var p_tags: PackedStringArray = PackedStringArray()
			for pid in _player.active_perks:
				var pd: Dictionary = GameConfig.MATCH_PERKS.get(pid, {})
				var pk_nm: String = GameConfig.tr_keyed(String(pd.get("name", pid)), String(pd.get("thai", pid)))
				p_tags.append("%s%s" % [String(pd.get("icon", "✦")), pk_nm])
			_active_perks_lbl.text = "Perks: %s" % "  •  ".join(p_tags)
			_active_perks_lbl.visible = true
		else:
			_active_perks_lbl.visible = false

	if _scroll_pill != null and _scroll_lbl != null:
		if not _player.active_scroll_id.is_empty() and GameConfig.SPIRIT_SCROLLS.has(_player.active_scroll_id):
			var sdef: Dictionary = GameConfig.SPIRIT_SCROLLS[_player.active_scroll_id]
			var scol: Color = sdef["color"]
			var h_id: String = _player.get_active_build_harmony() if _player.has_method("get_active_build_harmony") else ""
			_scroll_pill.visible = true
			if not h_id.is_empty() and GameConfig.BUILD_HARMONIES.has(h_id):
				var hdef: Dictionary = GameConfig.BUILD_HARMONIES[h_id]
				var hcol: Color = hdef["color"]
				if GameConfig.ui_language == "en":
					_scroll_pill.tooltip_text = "%s\n✨ Harmony %s: %s" % [String(sdef.get("name", sdef["thai"])), String(hdef["name"]), String(hdef["desc"])]
					_scroll_lbl.text = "%s %s • ✨ %s" % [String(sdef["icon"]), String(sdef.get("name", sdef["thai"])), String(hdef["name"])]
				else:
					_scroll_pill.tooltip_text = "%s\n✨ ผสานพลัง %s (%s): %s" % [String(sdef["desc"]), String(hdef["thai"]), String(hdef["name"]), String(hdef["desc"])]
					_scroll_lbl.text = "%s %s • ✨ ผสาน%s" % [String(sdef["icon"]), String(sdef["thai"]), String(hdef["thai"])]
				_scroll_lbl.add_theme_color_override("font_color", hcol.lerp(Color(1.0, 0.98, 0.86), 0.35))
				if _scroll_pill_style != null:
					_scroll_pill_style.border_color = GhibliUI.HONEY_GOLD.lerp(hcol, 0.45)
			else:
				_scroll_pill.tooltip_text = String(sdef["desc"])
				_scroll_lbl.text = ("%s %s" % [String(sdef["icon"]), String(sdef.get("name", sdef["thai"]))]) if GameConfig.ui_language == "en" else ("%s %s • %s" % [String(sdef["icon"]), String(sdef["thai"]), String(sdef["short"])])
				_scroll_lbl.add_theme_color_override("font_color", scol.lightened(0.28))
				if _scroll_pill_style != null:
					_scroll_pill_style.border_color = scol
		else:
			_scroll_pill.visible = false

	if _overcharge_panel != null and _overcharge_bar != null and _overcharge_lbl != null:
		var oc_val := clampf(_player.overcharge, 0.0, Combatant.OVERCHARGE_MAX)
		var odef: Dictionary = GameConfig.CLASS_OVERCHARGES.get(_player.class_id, GameConfig.CLASS_OVERCHARGES["warrior"])
		var ocol: Color = odef["color"]
		var is_oc_ready := (oc_val >= Combatant.OVERCHARGE_MAX - 0.01)
		var k_ult_h: String = GameConfig.get_action_key_label("ability_overcharge")
		var ult_nm: String = String(odef.get("name", "Overcharge")) if GameConfig.ui_language == "en" else String(odef.get("thai", "Overcharge"))
		_overcharge_bar.value = oc_val
		if _overcharge_fill != null:
			_overcharge_fill.bg_color = ocol.darkened(0.24) if is_oc_ready else ocol.darkened(0.42)
		if _overcharge_style != null:
			_overcharge_style.border_color = Color(1.0, 0.90, 0.34) if is_oc_ready else GhibliUI.BRASS
		if is_oc_ready:
			_overcharge_lbl.text = GameConfig.tr_ui("hud_overcharge_ready_fmt") % [String(odef["icon"]), k_ult_h, ult_nm]
			_overcharge_lbl.add_theme_color_override("font_color", Color(1.0, 1.0, 1.0))
		else:
			_overcharge_lbl.text = GameConfig.tr_ui("hud_overcharge_pct_fmt") % [String(odef["icon"]), k_ult_h, ult_nm, int(round(oc_val))]
			_overcharge_lbl.add_theme_color_override("font_color", Color(0.98, 0.96, 0.90))
		_overcharge_panel.tooltip_text = "[%s] %s (%s)\n%s" % [k_ult_h, String(odef["thai"]), String(odef["name"]), String(odef["desc"])]

	_arm_bar.prefix_label = GameConfig.tr_ui("hud_armor", "เกราะ")
	_hp_bar.prefix_label = GameConfig.tr_ui("hud_hp", "พลังชีวิต")
	_arm_bar.set_vitals(_player.armor, _player.max_armor)
	_hp_bar.set_vitals(_player.hp, _player.max_hp)

	_shards_lbl.text = "%d" % _player.shards
	var k_hp_p: String = GameConfig.get_action_key_label("potion_hp")
	var k_arm_p: String = GameConfig.get_action_key_label("potion_armor")
	var k_cf_p: String = GameConfig.get_action_key_label("deploy_campfire")
	if _hp_pot_lbl != null:
		_hp_pot_lbl.text = "x%d/5" % _player.hp_potions
		_hp_pot_pill.modulate.a = 1.0 if _player.hp_potions > 0 else 0.45
		_hp_pot_pill.tooltip_text = ("[%s] Health Potion (1.15s • CD 3s • Max 5) — +450 HP (Mage +585)" % k_hp_p) if GameConfig.ui_language == "en" else ("[%s] ยาฟื้นพลัง HP (ดื่ม 1.15s • CD 3s • พกสูงสุด 5) — ฟื้น +450 HP (Mage +585)" % k_hp_p)
	if _arm_pot_lbl != null:
		_arm_pot_lbl.text = "x%d/5" % _player.armor_potions
		_arm_pot_pill.modulate.a = 1.0 if _player.armor_potions > 0 else 0.45
		_arm_pot_pill.tooltip_text = ("[%s] Armor Potion (1.15s • CD 3s • Max 5) — +450 Armor (Mage +585)" % k_arm_p) if GameConfig.ui_language == "en" else ("[%s] ยาเกราะ Armor (ดื่ม 1.15s • CD 3s • พกสูงสุด 5) — ฟื้น +450 เกราะ (Mage +585)" % k_arm_p)
	if _campfire_lbl != null and _campfire_pill != null:
		if _player.campfire_cooldown > 0.1:
			_campfire_lbl.text = "%ds" % int(ceil(_player.campfire_cooldown))
			_campfire_pill.modulate.a = 0.52
		elif _player.campfire_charges > 0:
			_campfire_lbl.text = GameConfig.tr_ui("hud_campfire_free_fmt", "ฟรี x%d | ⚒️85") % _player.campfire_charges
			_campfire_pill.modulate.a = 1.0
		else:
			_campfire_lbl.text = "35 | ⚒️85💎"
			_campfire_pill.modulate.a = 1.0 if _player.shards >= 35 else 0.48
		_campfire_pill.tooltip_text = ("[%s] Tap = Campfire (Free x1 or 35💎) • Hold 0.4s = Portable Field Anvil (85💎)" % k_cf_p) if GameConfig.ui_language == "en" else ("[%s] แตะ = กองไฟฟื้นพลัง (ฟรี x1 หรือ 35💎) • กดค้าง 0.4 วิ = กางทั่งหลอมพกพา Field Anvil (85💎)" % k_cf_p)
	var w_dmg := int(round(float(wdef["damage"]) * float(rar["mult"]) * (Combatant.STARFORGED_DMG_MULT if is_starforged else 1.0)))
	_weapon_lbl.tooltip_text = I18nWorldStrings.weapon_tooltip(w_title, String(rar["name"]), r_idx + 1, w_dmg, is_starforged, GameConfig.ui_language == "en")
	_update_vault_key_badge()
	_update_form_action_banner()
	_update_high_ground_badge()
	_update_r60_buff_pills()
	_update_r63_festival_pills()
	_update_r64_sky_momentum_pill()
	_update_practice_sandbox_panel()


func _update_ability_card_entry(entry: Dictionary, ratio: float, cd_sec: float, accent: Color, is_ready: bool, is_active: bool = false, r_id: String = "") -> void:
	if entry.is_empty():
		return
	var bar := entry["bar"] as ProgressBar
	var fill := entry["fill"] as StyleBoxFlat
	var style := entry["style"] as StyleBoxFlat
	var lbl := entry["label"] as Label
	var ic := entry["icon"] as AbilityIconView
	var was_ready := bool(entry.get("was_ready", true))

	bar.value = clampf(ratio, 0.0, 1.0)
	fill.bg_color = accent if is_ready else accent.darkened(0.42)
	style.border_color = GhibliUI.HONEY_GOLD if is_active else (accent if is_ready else GhibliUI.CARVED_WOOD)
	lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT if is_ready else Color(0.68, 0.64, 0.58))

	if ic != null:
		if not was_ready and is_ready:
			ic.ready_flash = 1.0
		entry["was_ready"] = is_ready
		ic.class_id = _player.class_id if _player != null else "warrior"
		ic.rune_id = r_id
		ic.accent_color = accent
		ic.cd_ratio = ratio
		ic.cd_seconds = cd_sec
		ic.is_ready = is_ready
		ic.is_active = is_active
		ic.sync_visuals()


func _update_ability_card(card_idx: int, ratio: float, cd_sec: float, accent: Color, is_ready: bool, is_active: bool = false, r_id: String = "") -> void:
	if card_idx < 0 or card_idx >= _ab_cards.size():
		return
	_update_ability_card_entry(_ab_cards[card_idx], ratio, cd_sec, accent, is_ready, is_active, r_id)


func toggle_photo_mode_hud() -> bool:
	_photo_mode_hud = not _photo_mode_hud
	AudioManager.play_sfx("ui_click", -6.0)
	for nd in _hud_chrome_nodes:
		if is_instance_valid(nd):
			nd.visible = not _photo_mode_hud
	if _photo_mode_hud:
		if _unified_buff_tray != null:
			_unified_buff_tray.visible = false
		if _buff_pill != null:
			_buff_pill.visible = false
		if _glider_prompt_panel != null:
			_glider_prompt_panel.visible = false
		if _form_action_banner != null:
			_form_action_banner.visible = false
		if _channel_panel != null:
			_channel_panel.visible = false
		if _prompt_panel != null:
			_prompt_panel.visible = false
		if _quick_help_panel != null:
			_quick_help_panel.visible = false
		if _perk_draft_panel != null:
			_perk_draft_panel.visible = false
		if _first_match_guide_panel != null:
			_first_match_guide_panel.visible = false
		if _training_dps_panel != null:
			_training_dps_panel.visible = false
		if _bounty_tracker_panel != null:
			_bounty_tracker_panel.visible = false
		if _vault_key_badge != null:
			_vault_key_badge.visible = false
		if _high_ground_badge != null:
			_high_ground_badge.visible = false
		if _camp_feast_pill != null:
			_camp_feast_pill.visible = false
		if _frost_blessing_pill != null:
			_frost_blessing_pill.visible = false
		if _sun_sphinx_blessing_pill != null:
			_sun_sphinx_blessing_pill.visible = false
		if _duo_synergy_pill != null:
			_duo_synergy_pill.visible = false
		if _festival_vigor_pill != null:
			_festival_vigor_pill.visible = false
		if _champion_streak_pill != null:
			_champion_streak_pill.visible = false
		if _sky_momentum_pill != null:
			_sky_momentum_pill.visible = false
		if _starforged_badge != null:
			_starforged_badge.visible = false
		if _target_preview_panel != null:
			_target_preview_panel.visible = false
		if _safe_zone_guide_panel != null:
			_safe_zone_guide_panel.visible = false
		if _partner_edge_indicator != null:
			_partner_edge_indicator.visible = false
		if _forge_threat_banner != null:
			_forge_threat_banner.visible = false
		if _final_showdown_banner != null:
			_final_showdown_banner.visible = false
		if _boss_enrage_banner != null:
			_boss_enrage_banner.visible = false
		if _sky_drop_banner != null:
			_sky_drop_banner.visible = false
		if _duel_scoreboard_panel != null:
			_duel_scoreboard_panel.visible = false
		if _sandbox_panel != null:
			_sandbox_panel.visible = false
		if _boss_panel != null:
			_boss_panel.visible = false
		if _contract_pill != null:
			_contract_pill.visible = false
		if _spectator_hud_panel != null:
			_spectator_hud_panel.visible = false
		if _loot_toast_container != null:
			_loot_toast_container.visible = false
		if _perf_hud_panel != null:
			_perf_hud_panel.visible = false
		close_ping_wheel()
		close_emote_wheel()
		_speed_lines_alpha = 0.0
		_wind_step_flash_timer = 0.0
		if _damage_overlay != null:
			_damage_overlay.queue_redraw()
		# Round 78: Pure F9 Photo Mode hides 100% of Label3D nodes across the world tree!
		_photo_hidden_label3ds.clear()
		if _world != null and is_instance_valid(_world):
			var l_stack: Array[Node] = [_world]
			while not l_stack.is_empty():
				var nd_l: Node = l_stack.pop_back()
				for ch_l in nd_l.get_children():
					if ch_l is Label3D:
						var l3_p := ch_l as Label3D
						if l3_p.visible:
							l3_p.visible = false
							_photo_hidden_label3ds.append(l3_p)
					else:
						l_stack.append(ch_l)
	else:
		for l3_r in _photo_hidden_label3ds:
			if is_instance_valid(l3_r):
				l3_r.visible = true
		_photo_hidden_label3ds.clear()
		if is_instance_valid(_player):
			refresh_player_stats(_player)
			if _loot_toast_container != null:
				_loot_toast_container.visible = true
				_layout_loot_toast_container()
			if _target_preview_panel != null and _target_preview_timer > 0.0:
				_layout_target_preview_panel()
				_target_preview_panel.visible = true
			update_safe_zone_guide()
			_update_partner_edge_indicator()
			_update_spectator_hud_panel()
			_update_practice_sandbox_panel()
			_update_duel_scoreboard_panel()
			if _perf_hud_panel != null:
				_perf_hud_panel.visible = _perf_hud_visible
				if _perf_hud_visible:
					_refresh_perf_hud()
		elif _perf_hud_panel != null:
			_perf_hud_panel.visible = _perf_hud_visible
			if _loot_toast_container != null:
				_loot_toast_container.visible = true
			_update_spectator_hud_panel()
			_update_practice_sandbox_panel()
			_update_duel_scoreboard_panel()
		else:
			if _loot_toast_container != null:
				_loot_toast_container.visible = true
			_update_spectator_hud_panel()
			_update_practice_sandbox_panel()
			_update_duel_scoreboard_panel()
	_refresh_cozy_clean_hud_btn()
	return _photo_mode_hud


func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED:
		if _spectator_hud_panel != null and _spectator_hud_panel.visible:
			_layout_spectator_hud_panel()
		if _loot_toast_container != null and _loot_toast_container.visible:
			_layout_loot_toast_container()


func set_spectator_preview_info(info: Dictionary) -> void:
	_spectator_preview_info = info.duplicate(true)
	force_spectator_preview = not info.is_empty()
	_update_spectator_hud_panel()


func _layout_spectator_hud_panel() -> void:
	if _spectator_hud_panel == null:
		return
	var vp_sz: Vector2 = size if (size.x > 10.0 and size.y > 10.0) else get_viewport_rect().size
	if vp_sz.x < 100.0 or vp_sz.y < 100.0:
		vp_sz = Vector2(1280.0, 720.0)
	var sp_h: float = maxf(76.0, _spectator_hud_panel.get_combined_minimum_size().y)
	var cx: float = vp_sz.x * 0.5
	var bot_y: float = vp_sz.y - 14.0
	var top_y: float = bot_y - sp_h
	var min_left_x: float = 14.0
	if _bot_left_panel != null and _bot_left_panel.visible:
		var bl_right: float = (_bot_left_panel.get_global_rect().end.x - global_position.x) if _bot_left_panel.size.x > 4.0 else _bot_left_panel.offset_right
		min_left_x = maxf(min_left_x, bl_right + 8.0)
	var max_right_x: float = vp_sz.x - 14.0
	if _bottom_right_dock != null:
		var dock_right_x: float = vp_sz.x + _bottom_right_dock.offset_right
		for ch in _bottom_right_dock.get_children():
			if ch is Control and (ch as Control).visible:
				var c := ch as Control
				var cr := c.get_global_rect()
				var c_top_y: float = (cr.position.y - global_position.y) if cr.size.y > 2.0 else (vp_sz.y - 44.0)
				var c_bot_y: float = (cr.end.y - global_position.y) if cr.size.y > 2.0 else (vp_sz.y - 12.0)
				if c_bot_y >= top_y - 4.0 and c_top_y <= bot_y + 4.0:
					if c is HBoxContainer:
						for hch in c.get_children():
							if hch is Control and (hch as Control).visible:
								var hc := hch as Control
								var hcr := hc.get_global_rect()
								var hw: float = maxf(hcr.size.x, hc.get_combined_minimum_size().x)
								var hx: float = (hcr.position.x - global_position.x) if hcr.size.x > 2.0 else (dock_right_x - hw)
								max_right_x = minf(max_right_x, hx - 8.0)
					else:
						var cw: float = maxf(cr.size.x, c.get_combined_minimum_size().x)
						var cx_l: float = (cr.position.x - global_position.x) if cr.size.x > 2.0 else (dock_right_x - cw)
						max_right_x = minf(max_right_x, cx_l - 8.0)
	var avail_w: float = maxf(320.0, max_right_x - min_left_x)
	var sp_w: float = minf(560.0, avail_w)
	_spectator_hud_panel.custom_minimum_size = Vector2(sp_w, 76.0)
	var max_inner_w: float = maxf(240.0, sp_w - 32.0)
	var font := get_theme_default_font()
	if _spectator_revive_lbl != null:
		var rev_nat: float = (font.get_string_size(_spectator_revive_lbl.text, HORIZONTAL_ALIGNMENT_CENTER, -1, 11).x + 8.0) if font != null else max_inner_w
		_spectator_revive_lbl.custom_minimum_size.x = minf(rev_nat, max_inner_w - 24.0)
	sp_h = maxf(76.0, _spectator_hud_panel.get_combined_minimum_size().y)
	var left_x: float = cx - sp_w * 0.5
	if left_x + sp_w > max_right_x:
		left_x = max_right_x - sp_w
	if left_x < min_left_x:
		left_x = min_left_x
	_spectator_hud_panel.offset_left = left_x - cx
	_spectator_hud_panel.offset_right = _spectator_hud_panel.offset_left + sp_w
	_spectator_hud_panel.offset_bottom = -14.0
	_spectator_hud_panel.offset_top = -14.0 - sp_h


func _resolve_spectate_display_info() -> Dictionary:
	if force_spectator_preview and not _spectator_preview_info.is_empty():
		return _spectator_preview_info
	if is_instance_valid(_player):
		if _player.has_method("get_spectate_info"):
			var raw_info: Variant = _player.call("get_spectate_info")
			if raw_info is Dictionary and bool((raw_info as Dictionary).get("active", false)):
				return raw_info as Dictionary
		var spec_t: Combatant = _player._spectate_target if ("_spectate_target" in _player) else null
		if is_instance_valid(spec_t) and spec_t.life_state != Combatant.LifeState.ELIMINATED:
			var is_mate: bool = (spec_t.team_id == _player.team_id)
			var nf_name := I18nWorldStrings.target_fallback_label("forge", GameConfig.ui_language == "en")
			var nf_dist := 0.0
			var rev_prog := 0.0
			var rev_active := false
			if _world != null and _world.has_method("find_nearest_forge"):
				var nf: Variant = _world.call("find_nearest_forge", spec_t.global_position, 900.0)
				if nf is Node3D and is_instance_valid(nf as Node3D):
					var f_nd := nf as Node3D
					if "forge_name" in f_nd:
						nf_name = String(f_nd.get("forge_name"))
					nf_dist = spec_t.global_position.distance_to(f_nd.global_position)
			if _world != null and ("world_builder" in _world) and _world.world_builder != null and ("forges" in _world.world_builder):
				for f_raw in _world.world_builder.forges:
					if is_instance_valid(f_raw) and bool(f_raw.get("is_forging")) and int(f_raw.get("active_owner_team")) == _player.team_id and String(f_raw.get("active_craft_type")) == "resurrect":
						rev_active = true
						var dur_f: float = maxf(0.1, float(f_raw.get("craft_duration")))
						rev_prog = clampf(float(f_raw.get("craft_elapsed")) / dur_f, 0.0, 1.0)
						break
			var cheer_cd_v: float = float(_player.get("_spectator_cheer_cd")) if ("_spectator_cheer_cd" in _player) else 0.0
			return {
				"active": true,
				"target_id": spec_t.entity_id,
				"target_name": spec_t.display_name,
				"target_class": spec_t.class_id,
				"target_team": spec_t.team_id,
				"is_teammate": is_mate,
				"hp": int(round(spec_t.hp)),
				"max_hp": int(round(spec_t.max_hp)),
				"armor": int(round(spec_t.armor)),
				"max_armor": int(round(spec_t.max_armor)),
				"kills": spec_t.kills,
				"shards": spec_t.shards,
				"can_forge_revive": (is_mate and spec_t.shards >= 50),
				"forge_revive_in_progress": rev_active,
				"forge_revive_progress": rev_prog,
				"nearest_forge_name": nf_name,
				"nearest_forge_dist_m": nf_dist,
				"cheer_cd": cheer_cd_v
			}
	if force_spectator_preview:
		return {
			"active": true,
			"target_name": I18nWorldStrings.target_fallback_label("partner", GameConfig.ui_language == "en"),
			"target_class": "warrior",
			"is_teammate": true,
			"hp": 1450,
			"max_hp": 1750,
			"armor": 980,
			"kills": 3,
			"shards": 65,
			"forge_revive_in_progress": false,
			"forge_revive_progress": 0.0,
			"nearest_forge_name": "Crown Forge",
			"nearest_forge_dist_m": 42,
			"cheer_cd": 0.0
		}
	return {
		"active": false,
		"target_name": I18nWorldStrings.target_fallback_label("battlefield", GameConfig.ui_language == "en"),
		"target_class": "observer",
		"is_teammate": false,
		"hp": 0,
		"max_hp": 0,
		"armor": 0,
		"kills": 0,
		"shards": 0,
		"forge_revive_in_progress": false,
		"forge_revive_progress": 0.0,
		"nearest_forge_name": I18nWorldStrings.target_fallback_label("forge", GameConfig.ui_language == "en"),
		"nearest_forge_dist_m": 0,
		"cheer_cd": 0.0
	}


func _update_spectator_hud_panel() -> void:
	if _spectator_hud_panel == null:
		return
	var hide_for_ui: bool = _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible)
	var is_elim: bool = is_instance_valid(_player) and _player.life_state == Combatant.LifeState.ELIMINATED
	var should_show: bool = (not hide_for_ui) and (is_elim or force_spectator_preview)
	if not should_show:
		_spectator_hud_panel.visible = false
		var keep_skill_hidden := _photo_mode_hud or is_elim or force_spectator_preview
		if _skill_bar_panel != null:
			_skill_bar_panel.visible = (not keep_skill_hidden)
		if _overcharge_panel != null:
			_overcharge_panel.visible = (not keep_skill_hidden)
		return

	var is_en_sp: bool = (GameConfig.ui_language == "en")
	var info: Dictionary = _resolve_spectate_display_info()
	var t_name: String = String(info.get("target_name", "Battlefield" if is_en_sp else "สนามรบ"))
	if t_name.is_empty():
		t_name = "Battlefield" if is_en_sp else "สนามรบ"
	var cls_id: String = String(info.get("target_class", "warrior")).strip_edges().to_lower()
	var cls_title: String = cls_id.capitalize()
	if GameConfig.CLASSES.has(cls_id):
		cls_title = String((GameConfig.CLASSES[cls_id] as Dictionary).get("title", cls_title))
	elif cls_id == "observer":
		cls_title = "Observer"
	var hp_v: int = int(info.get("hp", 0))
	var max_hp_v: int = int(info.get("max_hp", 0))
	var arm_v: int = int(info.get("armor", 0))
	var kills_v: int = int(info.get("kills", 0))
	if _spectator_top_lbl != null:
		_spectator_top_lbl.text = ("👁️ Spectating: %s (%s)  •  ❤️ %d/%d  •  🛡️ %d  •  ⚔️ %d Kills" % [t_name, cls_title, hp_v, max_hp_v, arm_v, kills_v]) if is_en_sp else ("👁️ กำลังรับชม: %s (%s)  •  ❤️ %d/%d  •  🛡️ %d  •  ⚔️ %d Kills" % [t_name, cls_title, hp_v, max_hp_v, arm_v, kills_v])

	var is_mate: bool = bool(info.get("is_teammate", false))
	var rev_active: bool = bool(info.get("forge_revive_in_progress", false))
	var shards_v: int = int(info.get("shards", 0))
	var nf_name: String = String(info.get("nearest_forge_name", "Forge" if is_en_sp else "เตาหลอม"))
	if nf_name.is_empty():
		nf_name = "Forge" if is_en_sp else "เตาหลอม"
	var nf_dist: int = int(round(float(info.get("nearest_forge_dist_m", 0.0))))
	if _spectator_revive_lbl != null:
		if rev_active:
			var rev_pct: int = clampi(int(round(float(info.get("forge_revive_progress", 0.0)) * 100.0)), 0, 100)
			_spectator_revive_lbl.text = ("✨ Reviving you at the Forge! (%d%%)" % rev_pct) if is_en_sp else ("✨ กำลังชุบชีวิตคุณที่เตาหลอม! (%d%%)" % rev_pct)
			_spectator_revive_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.46))
			if _spectator_revive_style != null:
				_spectator_revive_style.bg_color = Color(0.24, 0.17, 0.05, 0.96)
				_spectator_revive_style.border_color = GhibliUI.HONEY_GOLD
			if _spectator_hud_style != null:
				_spectator_hud_style.border_color = GhibliUI.HONEY_GOLD
		elif is_mate:
			_spectator_revive_lbl.text = ("🔥 Partner has %d/50 Shards • Nearest Forge: %s (%dm)" % [shards_v, nf_name, nf_dist]) if is_en_sp else ("🔥 คู่หูมี %d/50 Shards • เตาใกล้สุด: %s (%d ม.)" % [shards_v, nf_name, nf_dist])
			var ready_rev: bool = shards_v >= 50
			_spectator_revive_lbl.add_theme_color_override("font_color", Color(0.54, 0.98, 0.68) if ready_rev else Color(1.0, 0.80, 0.36))
			if _spectator_revive_style != null:
				_spectator_revive_style.bg_color = Color(0.08, 0.18, 0.12, 0.95) if ready_rev else Color(0.19, 0.14, 0.06, 0.95)
				_spectator_revive_style.border_color = GhibliUI.SAGE_EMERALD if ready_rev else Color(0.95, 0.68, 0.22)
			if _spectator_hud_style != null:
				_spectator_hud_style.border_color = GhibliUI.SAGE_EMERALD if ready_rev else GhibliUI.BRASS
		else:
			_spectator_revive_lbl.text = "👁️ Watching other players in the Realm" if is_en_sp else "👁️ กำลังชมผู้เล่นอื่นในสนามรบ"
			_spectator_revive_lbl.add_theme_color_override("font_color", Color(0.90, 0.94, 0.92))
			if _spectator_revive_style != null:
				_spectator_revive_style.bg_color = Color(0.115, 0.155, 0.145, 0.94)
				_spectator_revive_style.border_color = GhibliUI.SKY_CERULEAN
			if _spectator_hud_style != null:
				_spectator_hud_style.border_color = GhibliUI.BRASS

	var cheer_cd: float = float(info.get("cheer_cd", 0.0))
	if _spectator_ping_row != null:
		_spectator_ping_row.visible = is_mate
	if _spectator_hint_lbl != null:
		if cheer_cd > 0.05:
			_spectator_hint_lbl.text = (GameConfig.tr_keyed("[Click] Switch Cam • [{ping}] Danger • [{special}] Ping Forge • [{interact}] Cheer %.0fs", "[คลิก] เปลี่ยนมุมมอง • [{ping}] เตือนภัย • [{special}] ชี้เตาชุบ • [{interact}] เชียร์ %.0f วิ") % ceil(cheer_cd)) if is_mate else (GameConfig.tr_keyed("[LMB/RMB] Switch Cam  •  [{interact}] Cheer ready in %.0fs", "[คลิกซ้าย/ขวา] เปลี่ยนมุมมอง  •  [{interact}] เชียร์พร้อมใน %.0f วิ") % ceil(cheer_cd))
			_spectator_hint_lbl.add_theme_color_override("font_color", Color(1.0, 0.84, 0.48))
		else:
			var fc_tag: String = GameConfig.tr_keyed("🦅 Free Cam ([{jump}] Follow)", "🦅 กล้องอิสระ ([{jump}] ตามเพื่อน)") if bool(info.get("free_cam", false)) else GameConfig.tr_keyed("[{jump}] Free Cam • [Scroll] Zoom", "[{jump}] กล้องอิสระ • [Scroll] ซูม")
			_spectator_hint_lbl.text = (GameConfig.tr_keyed("[Click] Switch • %s • [{interact}] Cheer (+4%% OC!)", "[คลิก] เปลี่ยนคน • %s • [{interact}] เชียร์ (+4%% OC!)") % fc_tag) if is_mate else (GameConfig.tr_keyed("[LMB/RMB] Switch • %s", "[คลิกซ้าย/ขวา] เปลี่ยนคน • %s") % fc_tag)
			_spectator_hint_lbl.add_theme_color_override("font_color", Color(0.86, 0.96, 0.88) if is_mate else Color(0.86, 0.90, 0.88))

	if _skill_bar_panel != null:
		_skill_bar_panel.visible = false
	if _overcharge_panel != null:
		_overcharge_panel.visible = false
	_spectator_hud_panel.visible = true
	_layout_spectator_hud_panel()
	if _loot_toast_container != null and _loot_toast_container.visible:
		_layout_loot_toast_container()


static func _compact_skill_label(raw_name: String) -> String:
	match raw_name:
		"Concussion Bomb":
			return "Concussion"
		"Throwing Axe":
			return "Throw Axe"
		"Heroic Leap":
			return "Hero Leap"
		"Blast Arrow":
			return "Blast"
		"Phoenix Feather":
			return "Phoenix"
		"Spirit Lantern", "Spirit Lantern Ward":
			return "Lantern"
		"Gale Wind Surge", "Totoro Gale Surge":
			return "Gale Surge"
		"Shield Ward":
			return "Ward"
		"Shield Bash":
			return "Shield"
		"Arcane Pulse":
			return "Arc Pulse"
		"Scout Flare":
			return "Flare"
		"Smoke Veil":
			return "Smoke"
		"คลื่นน้ำแข็งแช่แข็ง":
			return "คลื่นน้ำแข็ง"
		"โคมวิญญาณฟื้นฟู":
			return "โคมวิญญาณ"
		"ลมส่งปีกร่อนโทโทโร่":
			return "ลมปีกร่อน"
		_:
			return raw_name


func _refresh_abilities_and_banners() -> void:
	if not is_instance_valid(_player):
		return
	var is_en_hud: bool = (GameConfig.ui_language == "en")
	var cdef := _player.get_class_def()
	var c_col: Color = cdef["color"]
	var m_name: String = cdef["move_ability"]["name"]
	var c_name: String = cdef["combat_ability"]["name"]
	var has_sun_sphinx_cd: bool = ("sun_sphinx_blessing" in _player) and bool(_player.get("sun_sphinx_blessing"))
	var haste_mult := (0.80 if _player.has_perk("arcane_haste") else 1.0) * (0.82 if _player.active_scroll_id == "gale_scroll" else 1.0) * (0.90 if has_sun_sphinx_cd else 1.0)
	var m_max := maxf(0.1, float(cdef["move_ability"]["cooldown"]) * (1.0 - 0.06 * float(_player.ability_rarity)) * haste_mult)
	var c_max := maxf(0.1, float(cdef["combat_ability"]["cooldown"]) * (1.0 - 0.07 * float(_player.ability_rarity)) * haste_mult)
	var is_chick := (_player.life_state == Combatant.LifeState.CHICKEN)
	var m_ready := _player.move_ab_cd <= 0.05 and not is_chick
	var c_ready := _player.combat_ab_cd <= 0.05 and not is_chick
	var p_ready := _player._ping_cd <= 0.05
	var is_mounted := (_player.life_state == Combatant.LifeState.MOUNTED)
	var remount_cd: float = float(_player.remount_combat_cd) if ("remount_combat_cd" in _player) else 0.0
	var mount_ready := (not is_chick) and (remount_cd <= 0.05)

	var has_rune := (not _player.rune_id.is_empty()) and GameConfig.RUNES.has(_player.rune_id)
	var rune_def: Dictionary = GameConfig.RUNES.get(_player.rune_id, {})
	var rune_name := (String(rune_def.get("name", "Rune")) if is_en_hud else String(rune_def.get("thai", "ว่าง (รูน)"))) if has_rune else GameConfig.tr_ui("hud_skill_rune_empty", "ว่าง (รูน)")
	var rune_col: Color = rune_def.get("color", GhibliUI.LAVENDER_DUSK) if has_rune else Color(0.45, 0.42, 0.38)
	var rune_max := maxf(0.1, float(rune_def.get("cooldown", 24.0)) * haste_mult)
	var rune_ready := has_rune and _player.rune_cd <= 0.05 and not is_chick
	var rune_active := has_rune and (_player.rune_id == "shield_ward" and _player.shield_ward_timer > 0.05) and not is_chick

	var rdy_bits: int = (1 if m_ready else 0) | (2 if c_ready else 0) | (4 if rune_ready else 0) | (8 if mount_ready else 0) | (16 if p_ready else 0)
	var ab_sig: String = "%s|%s|%d|%d|%d|%d|%d|%d|%d|%d|%s|%s|%d" % [
		GameConfig.ui_language, _player.class_id, int(_player.life_state), rdy_bits,
		int(ceilf(maxf(0.0, _player.move_ab_cd) * 10.0)), int(ceilf(maxf(0.0, _player.combat_ab_cd) * 10.0)),
		int(ceilf(maxf(0.0, _player.rune_cd) * 10.0)), int(ceilf(maxf(0.0, _player._ping_cd) * 10.0)), int(ceilf(maxf(0.0, remount_cd) * 10.0)),
		int(ceilf(maxf(0.0, float(_player.tactical_f_cd) if ("tactical_f_cd" in _player) else 0.0) * 10.0)),
		_player.rune_id, _player.mount_skin, 1 if rune_active else 0
	]
	if ab_sig != _last_ability_sig:
		_last_ability_sig = ab_sig
		_ab_move_lbl.text = _compact_skill_label(m_name)
		_ab_combat_lbl.text = _compact_skill_label(c_name)
		_ab_rune_lbl.text = _compact_skill_label(rune_name)
		_ab_mount_lbl.text = GameConfig.tr_ui("hud_skill_riding") if is_mounted else ((GameConfig.tr_ui("hud_skill_mount_cd_fmt") % remount_cd) if remount_cd > 0.05 else GameConfig.tr_ui("hud_skill_mount"))
		_ab_ping_lbl.text = GameConfig.tr_ui("hud_skill_ping")

		_update_ability_card(0, 0.0 if is_chick else (1.0 - _player.move_ab_cd / m_max), _player.move_ab_cd, c_col, m_ready)
		_update_ability_card(1, 0.0 if is_chick else (1.0 - _player.combat_ab_cd / c_max), _player.combat_ab_cd, c_col.lightened(0.14), c_ready)
		_update_ability_card(2, 0.0 if (is_chick or not has_rune) else (1.0 - _player.rune_cd / rune_max), _player.rune_cd if has_rune else 0.0, rune_col, rune_ready, rune_active, _player.rune_id)
		_update_ability_card(3, 0.0 if is_chick else (1.0 - clampf(remount_cd / 2.75, 0.0, 1.0)), remount_cd, GhibliUI.HONEY_GOLD, mount_ready, is_mounted)
		_update_ability_card(4, 1.0 - _player._ping_cd / 1.0, _player._ping_cd, GhibliUI.SAGE_EMERALD, p_ready)
	else:
		_hud_dirty_redraws_skipped += 1

	# Round 55: [F] Class Tactical Special Tile (TacticalSpecialSlot)
	if not _ab_tactical_card.is_empty():
		var tdef: Dictionary = GameConfig.CLASS_TACTICAL_SPECIAL.get(_player.class_id, GameConfig.CLASS_TACTICAL_SPECIAL["warrior"])
		var t_name := String(tdef.get("name", I18nWorldStrings.target_fallback_label("skill_f", GameConfig.ui_language == "en")))
		var t_en := String(tdef.get("en", "Tactical"))
		var t_desc := String(tdef.get("desc", ""))
		var t_max := maxf(0.1, float(tdef.get("cd", Combatant.TACTICAL_F_COOLDOWN)))
		var t_col: Color = tdef.get("color", GhibliUI.HONEY_GOLD)
		var t_cd := float(_player.tactical_f_cd) if ("tactical_f_cd" in _player) else 0.0
		var t_ready := (t_cd <= 0.05) and (_player.life_state == Combatant.LifeState.HUMAN)
		var t_active := (
			(("shield_bash_timer" in _player) and float(_player.shield_bash_timer) > 0.05)
			or (("scout_flare_timer" in _player) and float(_player.scout_flare_timer) > 0.05)
			or (("smoke_veil_timer" in _player) and float(_player.smoke_veil_timer) > 0.05)
		) and not is_chick
		if _ab_tactical_lbl != null:
			_ab_tactical_lbl.text = _compact_skill_label(t_en) if is_en_hud else t_name
		_update_ability_card_entry(_ab_tactical_card, 0.0 if is_chick else (1.0 - t_cd / t_max), t_cd, t_col, t_ready, t_active)
		if _ab_tactical_slot != null:
			var t_desc_en: String = String(TACTICAL_EN_DESC.get(_player.class_id, t_desc))
			_ab_tactical_slot.tooltip_text = GameConfig.tr_keyed("[{special}] %s\n%s\nCD: %.0fs", "[{special}] %s (%s)\n%s\nCD: %.0fs") % ([t_en, t_desc_en, t_max] if is_en_hud else [t_name, t_en, t_desc, t_max])

	if _channel_panel != null and not _photo_mode_hud and _player.has_method("get_active_channel_info"):
		var ch_info: Dictionary = _player.call("get_active_channel_info")
		if bool(ch_info.get("active", false)):
			var ch_txt: String = String(ch_info.get("label", I18nWorldStrings.target_fallback_label("channeling", GameConfig.ui_language == "en")))
			var ch_prog: float = clampf(float(ch_info.get("progress", 0.0)), 0.0, 1.0)
			var ch_left: float = maxf(0.0, float(ch_info.get("time_left", 0.0)))
			var ch_col: Color = ch_info.get("color", GhibliUI.HONEY_GOLD)
			_channel_panel.visible = true
			_channel_lbl.text = "%s • %.1fs" % [ch_txt, ch_left]
			_channel_bar.value = ch_prog
			if _channel_fill != null:
				_channel_fill.bg_color = ch_col
			if _channel_style != null:
				_channel_style.border_color = ch_col
		else:
			_channel_panel.visible = false
	elif _channel_panel != null:
		_channel_panel.visible = false

	if _hp_pot_pill != null and _arm_pot_pill != null and "potion_use_cd" in _player:
		var pot_cd := float(_player.potion_use_cd)
		if pot_cd > 0.05:
			_hp_pot_pill.modulate.a = 0.45
			_arm_pot_pill.modulate.a = 0.45
		else:
			_hp_pot_pill.modulate.a = 1.0 if _player.hp_potions > 0 else 0.45
			_arm_pot_pill.modulate.a = 1.0 if _player.armor_potions > 0 else 0.45

	if _ab_cards.size() >= 5:
		var m_def: Dictionary = cdef["move_ability"]
		var cb_def: Dictionary = cdef["combat_ability"]
		var mnt_def: Dictionary = GameConfig.MOUNT_SKINS.get(_player.mount_skin, GameConfig.MOUNT_SKINS["royal_chestnut"])
		var m_desc_loc: String = GameConfig.tr_keyed(String(SKILL_EN_DESC.get(m_name, m_def.get("desc", ""))), String(m_def.get("desc", "")))
		var c_desc_loc: String = GameConfig.tr_keyed(String(SKILL_EN_DESC.get(c_name, cb_def.get("desc", ""))), String(cb_def.get("desc", "")))
		(_ab_cards[0]["card"] as Control).tooltip_text = GameConfig.tr_keyed("[{move}] %s\n%s\nCooldown: %.1fs", "[{move}] %s\n%s\nคูลดาวน์: %.1f วินาที") % [m_name, m_desc_loc, m_max]
		(_ab_cards[1]["card"] as Control).tooltip_text = GameConfig.tr_keyed("[{combat}] %s\n%s\nCooldown: %.1fs", "[{combat}] %s\n%s\nคูลดาวน์: %.1f วินาที") % [c_name, c_desc_loc, c_max]
		if has_rune:
			var r_desc_loc: String = GameConfig.tr_keyed(String(RUNE_EN_DESC.get(_player.rune_id, rune_def.get("desc", ""))), String(rune_def.get("desc", "")))
			(_ab_cards[2]["card"] as Control).tooltip_text = GameConfig.tr_keyed("[{rune}] Rune: %s\n%s\nCooldown: %.0fs", "[{rune}] รูน %s (%s)\n%s\nคูลดาวน์: %.0f วินาที") % ([String(rune_def.get("name", rune_name)), r_desc_loc, rune_max] if is_en_hud else [rune_name, String(rune_def.get("name", "")), String(rune_def.get("desc", "")), rune_max])
		else:
			(_ab_cards[2]["card"] as Control).tooltip_text = GameConfig.tr_keyed("[{rune}] Tactical Rune Slot (Empty)\nOpen Treasure Chests or Supply Drops to find a Rune", "[{rune}] ช่องสกิลรูนเสริม (ว่าง)\nเปิดหีบสมบัติหรือ Supply Drop เพื่อเก็บ Tactical Rune")
		var mnt_title: String = String(mnt_def.get("title", "Royal Warhorse"))
		if is_en_hud and " (" in mnt_title:
			mnt_title = mnt_title.split(" (")[0]
		(_ab_cards[3]["card"] as Control).tooltip_text = GameConfig.tr_keyed("[{mount}] Summon Mount: %s (0.75s cast • Instant in Cozy Tour)\nMount Speed x2.12 • 2.75s combat remount CD", "[{mount}] เรียกพาหนะ: %s (ร่าย 0.75s • ทันทีใน Cozy Tour)\nความเร็วขี่ม้า x2.12 • คูลดาวน์หลังโดนตี 2.75s") % mnt_title
		(_ab_cards[4]["card"] as Control).tooltip_text = GameConfig.tr_keyed("[{ping}] Tactical Ping Beacon\nPlace a 3D light pillar to alert your partner", "[{ping}] ปักหมุดยุทธวิธี (Ping Beacon)\nส่งเสาแสง 3 มิติแจ้งตำแหน่งให้คู่หู")

	if _player.life_state == Combatant.LifeState.CHICKEN:
		_chicken_banner.visible = true
		_chicken_bar.visible = true
		var eff_chk_max: float = _player.get_effective_chicken_revive_time() if _player.has_method("get_effective_chicken_revive_time") else Combatant.CHICKEN_REVIVE_TIME
		_chicken_bar.max_value = maxf(0.1, eff_chk_max)
		var is_en_chk: bool = (GameConfig.ui_language == "en")
		var fast_tag: String = (" ⚡Fast" if is_en_chk else " ⚡ฟื้นไว") if (eff_chk_max < Combatant.CHICKEN_REVIVE_TIME - 0.1) else ""
		if is_en_chk:
			_chicken_lbl.text = "🐔 You are a Chicken! (Clucks %d/%d — 3rd Cluck Eliminates) • Survive %.1fs%s (HP %d) • Fast Swim!" % [mini(_player.cluck_count, Combatant.MAX_CLUCKS), Combatant.MAX_CLUCKS, maxf(0.0, _player.chicken_timer), fast_tag, int(ceil(_player.chicken_hp))]
		else:
			_chicken_lbl.text = "🐔 คุณกลายเป็นไก่! (ชีวิตไก่ %d/%d — พลาดครบ 3 ครั้งถูกกำจัด) • หนีรอด %.1f วิ%s (HP %d) • ลงน้ำว่ายไว!" % [mini(_player.cluck_count, Combatant.MAX_CLUCKS), Combatant.MAX_CLUCKS, maxf(0.0, _player.chicken_timer), fast_tag, int(ceil(_player.chicken_hp))]
		_chicken_bar.value = _player.chicken_timer
		if _chicken_dash_pill != null and _chicken_dash_lbl != null:
			_chicken_dash_pill.visible = true
			var dash_cd: float = float(_player.get("chicken_dash_cd")) if ("chicken_dash_cd" in _player) else 0.0
			if dash_cd <= 0.05:
				_chicken_dash_lbl.text = GameConfig.tr_keyed("🪶 [{move}] Flap Dash: Ready!", "🪶 [{move}] พุ่งกระพือปีก: พร้อม!")
				_chicken_dash_lbl.add_theme_color_override("font_color", Color(0.56, 0.98, 0.88))
				if _chicken_dash_style != null:
					_chicken_dash_style.border_color = GhibliUI.SKY_CERULEAN
			else:
				_chicken_dash_lbl.text = GameConfig.tr_keyed("🪶 [{move}] Flap Dash: %.1fs", "🪶 [{move}] พุ่งกระพือปีก: %.1f วิ") % dash_cd
				_chicken_dash_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.56))
				if _chicken_dash_style != null:
					_chicken_dash_style.border_color = GhibliUI.BRASS
	elif _player.life_state == Combatant.LifeState.ELIMINATED:
		_chicken_banner.visible = true
		_chicken_bar.visible = false
		if _chicken_dash_pill != null:
			_chicken_dash_pill.visible = false
		var spec_t: Combatant = _player._spectate_target if "_spectate_target" in _player else null
		var revive_hint := GameConfig.tr_keyed("3/3 Clucks Used — LMB/RMB Switch Cam", "ครบ 3 ชีวิตไก่ — คลิกซ้าย/ขวาเปลี่ยนกล้อง")
		if (GameConfig.match_mode == "duo_coop" or GameConfig.solo_duo_partner) and _world != null and _world.has_method("get_partner_combatant"):
			var mate: Combatant = _world.call("get_partner_combatant") as Combatant
			if is_instance_valid(mate) and mate.life_state != Combatant.LifeState.ELIMINATED:
				if mate.shards >= 50:
					revive_hint = GameConfig.tr_keyed("✨ Partner %s has %d Shards (Ready to Revive at Forge!)", "✨ คู่หู %s มี %d Shards (พร้อมชุบชีวิตคุณที่เตา Forge!)") % [mate.display_name, mate.shards]
				else:
					revive_hint = GameConfig.tr_keyed("💎 Partner %s has %d/50 Shards (Need %d more to Revive at Forge)", "💎 คู่หู %s มี %d/50 Shards (ขาดอีก %d เพื่อชุบชีวิตที่ Forge)") % [mate.display_name, mate.shards, 50 - mate.shards]
		if is_instance_valid(spec_t) and spec_t.life_state != Combatant.LifeState.ELIMINATED:
			_chicken_lbl.text = GameConfig.tr_keyed("👁️ Spectating: %s (HP %d) • %s", "👁️ รับชม: %s (HP %d) • %s") % [spec_t.display_name, int(ceil(spec_t.hp)), revive_hint]
		else:
			_chicken_lbl.text = GameConfig.tr_keyed("☠️ You Were Eliminated • %s", "☠️ คุณถูกกำจัดแล้ว • %s") % revive_hint
	else:
		_chicken_banner.visible = false
		_chicken_bar.visible = true
		if _chicken_dash_pill != null:
			_chicken_dash_pill.visible = false

	_storm_warn.visible = (_world != null and _world.is_pos_in_storm(_player.global_position))
	if _multikill_bar != null and _multikill_bar.visible:
		_multikill_bar.value = maxf(0.0, _player.multi_kill_timer)
	if _boss_panel != null and _world != null:
		var prev_boss_vis: bool = _boss_panel.visible
		var prev_contrib_vis: bool = _boss_contrib_lbl.visible if _boss_contrib_lbl != null else false
		var chosen_wb: Node3D = null
		var best_wb_d := 1e9
		var is_cozy_quiet: bool = (GameConfig.match_pace == "explore" and not show_boss_bar_forced)
		var wb_list: Array = _world.call("get_all_world_bosses") if _world.has_method("get_all_world_bosses") else []
		for wb_raw in wb_list:
			if wb_raw != null and is_instance_valid(wb_raw) and wb_raw.is_alive:
				# Round 83 Cozy Tour Quiet Guard: Hide Boss HP bar near peaceful unprovoked bosses in explore mode!
				if is_cozy_quiet and not bool(wb_raw.get("_explore_provoked")):
					continue
				var wb_c := wb_raw as Node3D
				var bd := _player.global_position.distance_to(wb_c.global_position)
				if (show_boss_bar_forced or bd <= 62.0) and bd < best_wb_d:
					best_wb_d = bd
					chosen_wb = wb_c
		if chosen_wb != null and not _photo_mode_hud:
			_boss_panel.visible = true
			var b_var: String = String(chosen_wb.boss_variant) if ("boss_variant" in chosen_wb) else ""
			var is_stag_b: bool = (b_var == "forest_stag")
			var is_magma_b: bool = (b_var == "magma_colossus") or ("world_boss_magma" in _world and chosen_wb == _world.world_boss_magma)
			var is_frost_b: bool = (b_var == "frost_wyrm") or ("world_boss_frost_wyrm" in _world and chosen_wb == _world.get("world_boss_frost_wyrm"))
			var is_sphinx_b: bool = (b_var == "sun_sphinx") or ("world_boss_sun_sphinx" in _world and chosen_wb == _world.get("world_boss_sun_sphinx"))
			var b_icon := "☀️" if is_sphinx_b else ("❄️" if is_frost_b else ("🌋" if is_magma_b else ("🦌" if is_stag_b else "👹")))
			var ptag := (" ☀️ ENRAGED" if is_sphinx_b else (" ❄️ ENRAGED" if is_frost_b else " 🔥 ENRAGED")) if chosen_wb.phase >= 2 else ""
			_boss_lbl.text = "%s %s%s — HP %d / %d" % [b_icon, chosen_wb.boss_name, ptag, int(maxf(0.0, ceil(chosen_wb.hp))), int(chosen_wb.max_hp)]
			_boss_lbl.add_theme_color_override("font_color", Color(1.0, 0.93, 0.50) if is_sphinx_b else (Color(0.74, 0.97, 1.0) if is_frost_b else (Color(1.0, 0.84, 0.46) if is_magma_b else (Color(0.76, 1.0, 0.90) if is_stag_b else Color(0.95, 0.84, 1.0)))))
			if _boss_panel_style != null:
				_boss_panel_style.border_color = Color(0.22, 0.88, 0.86) if is_sphinx_b else (Color(0.34, 0.92, 1.0) if is_frost_b else (Color(1.0, 0.56, 0.18) if is_magma_b else (Color(0.36, 0.96, 0.78) if is_stag_b else GhibliUI.LAVENDER_DUSK)))
			var bfill := _boss_bar.get_theme_stylebox("fill")
			if bfill is StyleBoxFlat:
				(bfill as StyleBoxFlat).bg_color = Color(0.98, 0.74, 0.18) if is_sphinx_b else (Color(0.24, 0.78, 0.98) if is_frost_b else (Color(0.96, 0.44, 0.14) if is_magma_b else (Color(0.28, 0.84, 0.66) if is_stag_b else GhibliUI.LAVENDER_DUSK)))
			_boss_bar.max_value = chosen_wb.max_hp
			_boss_bar.value = chosen_wb.hp
			if _boss_contrib_lbl != null:
				if chosen_wb.has_method("get_boss_contribution_info"):
					var local_tid: int = _player.team_id if is_instance_valid(_player) else 1
					var raw_cinfo: Variant = chosen_wb.call("get_boss_contribution_info", local_tid)
					if raw_cinfo is Dictionary:
						var cinfo: Dictionary = raw_cinfo as Dictionary
						var c_phase: int = int(cinfo.get("phase", chosen_wb.phase))
						var total_dmg: float = float(cinfo.get("total_damage", 0.0))
						if total_dmg > 0.0 or c_phase >= 2:
							var leader_name: String = String(cinfo.get("leader_name", "—"))
							var leader_pct: int = int(cinfo.get("leader_pct", 0))
							var local_pct: int = int(cinfo.get("local_team_pct", 0))
							_boss_contrib_lbl.text = GameConfig.tr_keyed("⚡ Phase %d • 👑 Top DMG: %s (%d%%) • Your Team: %d%%", "⚡ เฟส %d • 👑 ผู้นำดาเมจ: %s (%d%%) • ทีมคุณ: %d%%") % [c_phase, leader_name, leader_pct, local_pct]
							_boss_contrib_lbl.visible = true
						else:
							_boss_contrib_lbl.visible = false
					else:
						_boss_contrib_lbl.visible = false
				else:
					_boss_contrib_lbl.visible = false
		else:
			_boss_panel.visible = false
			if _boss_contrib_lbl != null:
				_boss_contrib_lbl.visible = false
		var cur_contrib_vis: bool = _boss_contrib_lbl.visible if _boss_contrib_lbl != null else false
		if prev_boss_vis != _boss_panel.visible or prev_contrib_vis != cur_contrib_vis:
			_layout_target_preview_panel()
	_update_spectator_hud_panel()
	if _perk_draft_panel != null:
		if _player.perk_points > 0 and not _player.perk_choices.is_empty() and not _photo_mode_hud:
			_perk_draft_panel.visible = true
			if _first_match_guide_panel != null:
				_first_match_guide_panel.visible = false
			for pi in range(_perk_draft_btns.size()):
				var b := _perk_draft_btns[pi]
				if pi < _player.perk_choices.size():
					var pid: String = _player.perk_choices[pi]
					var pd: Dictionary = GameConfig.MATCH_PERKS.get(pid, {})
					var pk_title_d: String = GameConfig.tr_keyed(String(pd.get("name", pid)), String(pd.get("thai", pid)))
					var pk_desc_d: String = GameConfig.tr_keyed(String(PERK_EN_DESC.get(pid, pd.get("desc", ""))), String(pd.get("desc", "")))
					var pk_key := GameConfig.get_action_key_label("perk_pick_%d" % (pi + 1))
					b.text = "[%s] %s %s\n%s" % [pk_key, String(pd.get("icon", "✦")), pk_title_d, pk_desc_d]
					b.visible = true
				else:
					b.visible = false
		else:
			_perk_draft_panel.visible = false
	if _buff_pill != null and _buff_lbl != null and not _photo_mode_hud:
		var buffs: Array[String] = []
		var top_border := GhibliUI.SAGE_EMERALD
		var top_col := GhibliUI.CREAM_TEXT
		# 1-Slot Non-Stacking Utility Island Blessing (Wave 1 Consolidated 4 Regional Shrines)
		var active_bless_id := String(_player.island_blessing_id) if ("island_blessing_id" in _player) else ""
		var active_bless_t := float(_player.island_blessing_timer) if ("island_blessing_timer" in _player) else 0.0
		var has_island_blessing := (active_bless_t > 0.05 and not active_bless_id.is_empty())
		if has_island_blessing:
			var bmeta: Dictionary = ISLAND_BLESSING_META.get(active_bless_id, {})
			var b_icon := String(bmeta.get("icon", "✨"))
			var b_title := GameConfig.tr_keyed(String(bmeta.get("title_en", bmeta.get("title", active_bless_id))), String(bmeta.get("title", active_bless_id)))
			var b_desc := GameConfig.tr_keyed(String(bmeta.get("desc_en", bmeta.get("desc", ""))), String(bmeta.get("desc", "")))
			buffs.append("%s %s %.0fs" % [b_icon, b_title, ceil(active_bless_t)])
			_buff_pill.tooltip_text = ("%s %s (%s)" % [b_icon, b_title, b_desc]) if not b_desc.is_empty() else ("%s %s" % [b_icon, b_title])
			top_col = bmeta.get("col", Color(0.68, 0.96, 0.80))
			top_border = bmeta.get("border", GhibliUI.SAGE_EMERALD)
		if _player.shield_ward_timer > 0.05:
			buffs.append(GameConfig.tr_keyed("🛡️ Shield Ward (-30%%) %.0fs", "🛡️ โล่บาเรีย (-30%%) %.0fs") % ceil(_player.shield_ward_timer))
			if buffs.size() == 1:
				top_col = Color(0.65, 0.94, 1.0)
				top_border = GhibliUI.SKY_CERULEAN
		if "shield_bash_timer" in _player and float(_player.shield_bash_timer) > 0.05:
			buffs.append(GameConfig.tr_keyed("🛡️ Shield Bash (-35%% DMG) %.1fs", "🛡️ โล่กระแทก (-35%% DMG) %.1fs") % float(_player.shield_bash_timer))
			if buffs.size() == 1:
				top_col = Color(1.0, 0.90, 0.44)
				top_border = GhibliUI.HONEY_GOLD
		if "scout_flare_timer" in _player and float(_player.scout_flare_timer) > 0.05:
			buffs.append(GameConfig.tr_keyed("🏹 Scout Flare (55m) %.0fs", "🏹 พลุสอดแนม (55ม.) %.0fs") % ceil(float(_player.scout_flare_timer)))
			if buffs.size() == 1:
				top_col = Color(1.0, 0.92, 0.46)
				top_border = GhibliUI.HONEY_GOLD
		if "smoke_veil_timer" in _player and float(_player.smoke_veil_timer) > 0.05:
			buffs.append(GameConfig.tr_keyed("💨 Smoke Veil (+18%% Spd) %.1fs", "💨 ม่านควันลวงตา (+18%% ไว) %.1fs") % float(_player.smoke_veil_timer))
			if buffs.size() == 1:
				top_col = Color(0.84, 0.68, 1.0)
				top_border = GhibliUI.LAVENDER_DUSK
		if _player.frost_slow_timer > 0.05:
			buffs.append(GameConfig.tr_keyed("❄️ Chilled (-45%% Spd) %.0fs", "❄️ แช่แข็ง (-45%% ไว) %.0fs") % ceil(_player.frost_slow_timer))
			if buffs.size() == 1:
				top_col = Color(0.76, 0.92, 1.0)
				top_border = GhibliUI.SKY_CERULEAN
		if "frost_barrel_slow_timer" in _player and float(_player.frost_barrel_slow_timer) > 0.05:
			buffs.append(GameConfig.tr_keyed("❄️ Frost Barrel (-30%% Spd) %.0fs", "❄️ ถังน้ำแข็ง (-30%% ไว) %.0fs") % ceil(float(_player.frost_barrel_slow_timer)))
			if buffs.size() == 1:
				top_col = Color(0.72, 0.94, 1.0)
				top_border = GhibliUI.SKY_CERULEAN
		if not has_island_blessing:
			if _player.frost_aegis_timer > 0.05:
				buffs.append(GameConfig.tr_keyed("❄️ Frost Aegis %.0fs", "❄️ เกราะน้ำแข็ง %.0fs") % ceil(_player.frost_aegis_timer))
				if buffs.size() == 1:
					top_col = Color(0.74, 0.96, 1.0)
					top_border = GhibliUI.SKY_CERULEAN
			if _player.mirage_haste_timer > 0.05:
				buffs.append(GameConfig.tr_keyed("☀️ Oasis Mirage %.0fs", "☀️ มิราจโอเอซิส %.0fs") % ceil(_player.mirage_haste_timer))
				if buffs.size() == 1:
					top_col = Color(1.0, 0.90, 0.44)
					top_border = GhibliUI.HONEY_GOLD
			if _player.gale_haste_timer > 0.05:
				buffs.append(GameConfig.tr_keyed("🍃 Gale Haste %.0fs", "🍃 สายลมเร่งไว %.0fs") % ceil(_player.gale_haste_timer))
				if buffs.size() == 1:
					top_col = Color(0.62, 0.98, 0.72)
					top_border = GhibliUI.SAGE_EMERALD
			if _player.blessing_timer > 0.05:
				buffs.append(GameConfig.tr_keyed("✨ Shrine Blessing %.0fs", "✨ ศิลาเวท %.0fs") % ceil(_player.blessing_timer))
		if _world != null and "is_duel_overdrive" in _world and _world.is_duel_overdrive:
			buffs.append("⚡ DUEL OVERDRIVE (+35% DMG)")
			if buffs.size() == 1:
				top_col = Color(1.0, 0.90, 0.44)
				top_border = GhibliUI.HONEY_GOLD
		var pmax_h: int = _player.get_power_charge_max() if _player.has_method("get_power_charge_max") else Combatant.POWER_CHARGE_MAX
		if _player.power_charge >= pmax_h:
			buffs.append("⚡ POWER SHOT (+35% DMG!)")
			if buffs.size() == 1:
				top_col = Color(1.0, 0.92, 0.48)
				top_border = GhibliUI.HONEY_GOLD
		elif _player.power_charge > 0 and buffs.is_empty():
			var pips := "●".repeat(_player.power_charge) + "○".repeat(maxi(0, pmax_h - _player.power_charge))
			buffs.append(GameConfig.tr_keyed("⚡ Power Shot Charge: %s (%d/%d)", "⚡ ชาร์จพลังคอมโบ: %s (%d/%d)") % [pips, _player.power_charge, pmax_h])
		if _player.has_method("has_empowered_strike") and bool(_player.call("has_empowered_strike")):
			# Empowered Strike has its own dedicated chip in UnifiedBuffTray (SkyMomentumPill) — avoid duplicate text!
			if _sky_momentum_pill == null or not _sky_momentum_pill.visible:
				buffs.append("✨ EMPOWERED STRIKE (+20% DMG)")
			if buffs.size() == 1:
				top_col = Color(0.62, 0.98, 1.0)
				top_border = GhibliUI.SKY_CERULEAN
		if _player.is_mythic_ascended:
			buffs.append("🌟 MYTHIC ASCENDED (+5% DMG)")

		if buffs.is_empty():
			_buff_pill.visible = false
		else:
			_buff_pill.visible = true
			var shown := buffs.slice(0, 4)
			var extra := " (+%d)" % (buffs.size() - 4) if buffs.size() > 4 else ""
			_buff_lbl.text = "  |  ".join(shown) + extra
			_buff_lbl.add_theme_color_override("font_color", top_col)
			if _buff_pill_style != null:
				_buff_pill_style.border_color = top_border

	# Wave 3: Universal Wind Glider HUD Prompt Pill above Skill Bar!
	if _glider_prompt_panel != null and _glider_prompt_lbl != null:
		var show_glider_ui := false
		var zip_gl_raw: Variant = _player.get("is_ziplining") if is_instance_valid(_player) else null
		var is_zip_now: bool = bool(zip_gl_raw) if zip_gl_raw != null else false
		var fish_gl_raw: Variant = _player.get("is_fishing") if is_instance_valid(_player) else null
		var is_fish_now: bool = bool(fish_gl_raw) if fish_gl_raw != null else false
		if not _photo_mode_hud and is_instance_valid(_player) and _player.life_state == Combatant.LifeState.HUMAN and not is_zip_now and not is_fish_now:
			if _player.is_gliding:
				show_glider_ui = true
				var eff_gs: float = float(_player.call("get_effective_glider_speed")) if _player.has_method("get_effective_glider_speed") else Combatant.GLIDER_AIR_SPEED
				var g_pct := int(round(((eff_gs / Combatant.GLIDER_AIR_SPEED) - 1.0) * 100.0))
				_glider_prompt_lbl.text = (GameConfig.tr_keyed("🪽 Wind Glider (+%d%% Dive!) • [{jump}] Stow", "🪽 เครื่องร่อนสายลม (+%d%%) • [{jump}] พับปีก") % g_pct) if g_pct > 1 else GameConfig.tr_keyed("🪽 Wind Glider • [{jump}] Stow", "🪽 เครื่องร่อนสายลม • [{jump}] พับปีก")
				_glider_prompt_lbl.add_theme_color_override("font_color", Color(1.0, 0.93, 0.56))
				if _glider_prompt_style != null:
					_glider_prompt_style.border_color = GhibliUI.HONEY_GOLD
					_glider_prompt_style.bg_color = Color(0.118, 0.165, 0.175, 0.92)
			elif _world != null and _world.has_method("get_nearby_balcony_leap_ring") and is_instance_valid(_world.call("get_nearby_balcony_leap_ring", _player)):
				show_glider_ui = true
				_glider_prompt_lbl.text = GameConfig.tr_keyed("🌀 Press [{jump}] to Launch from Balcony Wind Ring!", "🌀 กด [{jump}] พุ่งแท่นลมระเบียงตามมุมกล้อง!")
				_glider_prompt_lbl.add_theme_color_override("font_color", Color(0.56, 1.0, 0.96))
				if _glider_prompt_style != null:
					_glider_prompt_style.border_color = Color(0.42, 0.96, 1.0)
					_glider_prompt_style.bg_color = Color(0.088, 0.172, 0.195, 0.94)
			elif _player.can_deploy_glider():
				show_glider_ui = true
				_glider_prompt_lbl.text = GameConfig.tr_keyed("🪽 Press [{jump}] to Deploy Wind Glider", "🪽 กด [{jump}] กางปีกเครื่องร่อน")
				_glider_prompt_lbl.add_theme_color_override("font_color", Color(0.74, 0.96, 1.0))
				if _glider_prompt_style != null:
					_glider_prompt_style.border_color = GhibliUI.SKY_CERULEAN
					_glider_prompt_style.bg_color = GhibliUI.SLATE_HUD
		_glider_prompt_panel.visible = show_glider_ui
		if show_glider_ui:
			var top_y := -176.0
			if _prompt_panel != null and _prompt_panel.visible:
				top_y = minf(top_y, _prompt_panel.offset_top - 8.0)
			_glider_prompt_panel.offset_top = top_y
			_glider_prompt_panel.offset_bottom = top_y + 30.0
	_update_vault_key_badge()
	_update_form_action_banner()
	_update_high_ground_badge()
	_update_r60_buff_pills()
	_update_starfall_interact_prompt()
	_update_bounty_tracker_pill()
	_update_duo_synergy_pill()
	_update_r63_festival_pills()
	_update_r64_sky_momentum_pill()
	_update_unified_tray_extra_chips()
	_layout_unified_buff_tray()
	_layout_loot_toast_container()
	update_safe_zone_guide()
	_update_partner_edge_indicator()
	_update_practice_sandbox_panel()
	_update_duel_scoreboard_panel()


func _update_r60_buff_pills() -> void:
	if _photo_mode_hud or not is_instance_valid(_player):
		if _camp_feast_pill != null:
			_camp_feast_pill.visible = false
		if _storm_ward_pill != null:
			_storm_ward_pill.visible = false
		if _frost_blessing_pill != null:
			_frost_blessing_pill.visible = false
		if _sun_sphinx_blessing_pill != null:
			_sun_sphinx_blessing_pill.visible = false
		if _duo_synergy_pill != null:
			_duo_synergy_pill.visible = false
		if _festival_vigor_pill != null:
			_festival_vigor_pill.visible = false
		if _champion_streak_pill != null:
			_champion_streak_pill.visible = false
		if _sky_momentum_pill != null:
			_sky_momentum_pill.visible = false
		if _starforged_badge != null:
			_starforged_badge.visible = false
		return
	var is_en_b: bool = (GameConfig.ui_language == "en")
	var any_expiring_soon: bool = false
	var feast_raw: Variant = _player.get("camp_feast_timer") if ("camp_feast_timer" in _player) else null
	var feast_t: float = float(feast_raw) if feast_raw != null else 0.0
	if _camp_feast_pill != null and _camp_feast_lbl != null:
		if feast_t > 0.05:
			_camp_feast_lbl.text = ("🍲 Stew %ds" % int(ceil(feast_t))) if is_en_b else ("🍲 สตูว์จิบลิ %ds" % int(ceil(feast_t)))
			_camp_feast_pill.visible = true
			if feast_t <= 3.0:
				any_expiring_soon = true
		else:
			_camp_feast_pill.visible = false
	var sw_t: float = float(_player.get("storm_ward_timer")) if ("storm_ward_timer" in _player) else 0.0
	var sw_sh: float = float(_player.get("overshield_hp")) if ("overshield_hp" in _player) else 0.0
	if _storm_ward_pill != null and _storm_ward_lbl != null:
		if sw_t > 0.05:
			_storm_ward_lbl.text = ("🛡️ Ward %ds" % int(ceil(sw_t))) if is_en_b else ("🛡️ ต้านพายุ %ds" % int(ceil(sw_t)))
			_storm_ward_pill.tooltip_text = "🛡️ Storm-Ward Elixir: -40%% Storm DMG (%ds) • +%d Overshield" % [int(ceil(sw_t)), int(round(sw_sh))]
			_storm_ward_pill.visible = true
			if sw_t <= 3.0:
				any_expiring_soon = true
		else:
			_storm_ward_pill.visible = false
	var fw_b_raw: Variant = _player.get("frost_wyrm_blessing") if ("frost_wyrm_blessing" in _player) else null
	var has_fw_b: bool = bool(fw_b_raw) if fw_b_raw != null else false
	if _frost_blessing_pill != null and _frost_blessing_lbl != null:
		if has_fw_b:
			_frost_blessing_lbl.text = "❄️ Frost Wyrm" if is_en_b else "❄️ พรมังกรหิมะ"
			_frost_blessing_pill.visible = true
		else:
			_frost_blessing_pill.visible = false
	var sx_b_raw: Variant = _player.get("sun_sphinx_blessing") if ("sun_sphinx_blessing" in _player) else null
	var has_sx_b: bool = bool(sx_b_raw) if sx_b_raw != null else false
	if _sun_sphinx_blessing_pill != null and _sun_sphinx_blessing_lbl != null:
		if has_sx_b:
			_sun_sphinx_blessing_lbl.text = "☀️ Sun Sphinx" if is_en_b else "☀️ พรสฟิงซ์สุริยัน"
			_sun_sphinx_blessing_pill.visible = true
		else:
			_sun_sphinx_blessing_pill.visible = false
	var sf_raw: Variant = _player.get("starforged_weapon") if ("starforged_weapon" in _player) else null
	var is_sf_live: bool = bool(sf_raw) if sf_raw != null else false
	if _starforged_badge != null:
		_starforged_badge.visible = is_sf_live
	if any_expiring_soon and DisplayServer.get_name() != "headless":
		var now_exp_ms: int = Time.get_ticks_msec()
		if now_exp_ms - _last_buff_expire_tick_ms >= 1000:
			_last_buff_expire_tick_ms = now_exp_ms
			AudioManager.play_sfx("buff_tray_expire_tick", -10.0)


func _update_duo_synergy_pill() -> void:
	if _duo_synergy_pill == null or _duo_synergy_lbl == null:
		return
	if _photo_mode_hud or not is_instance_valid(_player) or _player.life_state == Combatant.LifeState.ELIMINATED:
		_duo_synergy_pill.visible = false
		return
	var has_partner: bool = false
	var partner_alive: bool = false
	var is_ready: bool = false
	var active_timer: float = 0.0
	var cd_val: float = 0.0
	var pair_label: String = ""
	if _world != null and _world.has_method("get_duo_synergy_state"):
		var raw_ds: Variant = _world.call("get_duo_synergy_state", _player)
		if raw_ds is Dictionary:
			var ds: Dictionary = raw_ds as Dictionary
			has_partner = bool(ds.get("has_partner", false))
			partner_alive = bool(ds.get("partner_alive", false))
			is_ready = bool(ds.get("ready", false))
			active_timer = float(ds.get("active_timer", 0.0))
			cd_val = float(ds.get("cd", 0.0))
			pair_label = String(ds.get("pair_label", ""))
	else:
		if "duo_resonance_timer" in _player:
			active_timer = float(_player.get("duo_resonance_timer"))
		if "duo_resonance_cd" in _player:
			cd_val = float(_player.get("duo_resonance_cd"))
		if "duo_resonance_pair_label" in _player:
			pair_label = String(_player.get("duo_resonance_pair_label"))
		if _world != null and _world.has_method("get_partner_combatant"):
			var mate_v: Variant = _world.call("get_partner_combatant")
			if mate_v is Combatant and is_instance_valid(mate_v):
				var mate: Combatant = mate_v as Combatant
				has_partner = true
				partner_alive = (mate.life_state != Combatant.LifeState.ELIMINATED)
				var dist_m: float = _player.global_position.distance_to(mate.global_position)
				is_ready = partner_alive and mate.life_state == Combatant.LifeState.HUMAN and _player.life_state == Combatant.LifeState.HUMAN and dist_m <= 34.0 and cd_val <= 0.05

	var k_duo_u: String = GameConfig.get_action_key_label("duo_synergy")
	var is_en_duo: bool = (GameConfig.ui_language == "en")
	if active_timer > 0.05:
		_duo_synergy_lbl.text = ("🤝 Duo +12%% DMG (%ds)" % int(ceil(active_timer))) if is_en_duo else ("🤝 ประสานพลัง +12%% DMG (%ds)" % int(ceil(active_timer)))
		_duo_synergy_lbl.add_theme_color_override("font_color", Color(1.0, 0.96, 0.62))
		if _duo_synergy_style != null:
			_duo_synergy_style.bg_color = Color(0.240, 0.122, 0.156, 0.96)
			_duo_synergy_style.border_color = Color(1.0, 0.84, 0.40)
		if not pair_label.is_empty():
			_duo_synergy_pill.tooltip_text = I18nWorldStrings.duo_synergy_tooltip(pair_label, is_en_duo)
		_duo_synergy_pill.visible = true
	elif not has_partner:
		_duo_synergy_pill.visible = false
	elif is_ready:
		_duo_synergy_lbl.text = ("🤝 [%s] Duo Ready!" % k_duo_u) if is_en_duo else ("🤝 [%s] ประสานพร้อม!" % k_duo_u)
		_duo_synergy_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.74))
		if _duo_synergy_style != null:
			_duo_synergy_style.bg_color = Color(0.200, 0.112, 0.152, 0.95)
			_duo_synergy_style.border_color = Color(1.0, 0.74, 0.84)
		_duo_synergy_pill.tooltip_text = "🤝 [%s] Duo Synergy! +250 HP/Armor, +20%% Overcharge & +12%% DMG for 10s!" % k_duo_u
		_duo_synergy_pill.visible = true
	elif cd_val > 0.05:
		_duo_synergy_lbl.text = ("🤝 Duo CD %ds" % int(ceil(cd_val))) if is_en_duo else ("🤝 ประสาน CD %ds" % int(ceil(cd_val)))
		_duo_synergy_lbl.add_theme_color_override("font_color", Color(0.88, 0.84, 0.80))
		if _duo_synergy_style != null:
			_duo_synergy_style.bg_color = Color(0.142, 0.132, 0.158, 0.92)
			_duo_synergy_style.border_color = Color(0.76, 0.62, 0.58)
		_duo_synergy_pill.visible = true
	elif partner_alive:
		_duo_synergy_lbl.text = "🤝 Duo (<34m)" if is_en_duo else "🤝 ประสาน (<34m)"
		_duo_synergy_lbl.add_theme_color_override("font_color", Color(0.95, 0.86, 0.90))
		if _duo_synergy_style != null:
			_duo_synergy_style.bg_color = Color(0.145, 0.120, 0.160, 0.92)
			_duo_synergy_style.border_color = Color(0.84, 0.64, 0.74)
		_duo_synergy_pill.visible = true
	else:
		_duo_synergy_pill.visible = false


func _update_r63_festival_pills() -> void:
	if _photo_mode_hud or not is_instance_valid(_player) or _player.life_state == Combatant.LifeState.ELIMINATED:
		if _festival_vigor_pill != null:
			_festival_vigor_pill.visible = false
		if _champion_streak_pill != null:
			_champion_streak_pill.visible = false
		if _sky_momentum_pill != null:
			_sky_momentum_pill.visible = false
		return
	var is_en_f: bool = (GameConfig.ui_language == "en")
	if _festival_vigor_pill != null and _festival_vigor_lbl != null:
		var vig_raw: Variant = _player.get("festival_vigor_timer") if ("festival_vigor_timer" in _player) else null
		var vig_t: float = float(vig_raw) if vig_raw != null else 0.0
		if vig_t > 0.05:
			_festival_vigor_lbl.text = ("🍜 Festival %ds" % int(ceil(vig_t))) if is_en_f else ("🍜 พลังเทศกาล %ds" % int(ceil(vig_t)))
			_festival_vigor_pill.visible = true
		else:
			_festival_vigor_pill.visible = false
	if _champion_streak_pill != null and _champion_streak_lbl != null:
		var ks_raw: Variant = _player.get("kill_streak") if ("kill_streak" in _player) else null
		var ks_val: int = int(ks_raw) if ks_raw != null else 0
		if ks_val >= 3:
			_champion_streak_lbl.text = ("🔥 Streak x%d" % ks_val) if is_en_f else ("🔥 ไร้พ่าย x%d" % ks_val)
			_champion_streak_pill.visible = true
		else:
			_champion_streak_pill.visible = false


func _update_r64_sky_momentum_pill() -> void:
	if _sky_momentum_pill == null or _sky_momentum_lbl == null:
		return
	if _photo_mode_hud or not is_instance_valid(_player) or _player.life_state == Combatant.LifeState.ELIMINATED:
		_sky_momentum_pill.visible = false
		return
	var is_en_sm: bool = (GameConfig.ui_language == "en")
	var amb_raw: Variant = _player.get("sky_ambush_timer") if ("sky_ambush_timer" in _player) else null
	var emp_raw: Variant = _player.get("empowered_strike_timer") if ("empowered_strike_timer" in _player) else null
	var amb_t: float = maxf(float(amb_raw) if amb_raw != null else 0.0, float(emp_raw) if emp_raw != null else 0.0)
	var ring_raw: Variant = _player.get("sky_ring_combo") if ("sky_ring_combo" in _player) else null
	var ring_c: int = int(ring_raw) if ring_raw != null else 0
	if amb_t > 0.0 and ring_c > 0:
		_sky_momentum_lbl.text = ("⚡ Empowered Strike %.1fs • %d/3" % [amb_t, ring_c]) if is_en_sm else ("⚡ Empowered Strike %.1fs • %d/3 ห่วง" % [amb_t, ring_c])
		_sky_momentum_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.62))
		if _sky_momentum_style != null:
			_sky_momentum_style.bg_color = Color(0.118, 0.148, 0.218, 0.96)
			_sky_momentum_style.border_color = Color(1.0, 0.86, 0.34)
		_sky_momentum_pill.visible = true
	elif amb_t > 0.0:
		_sky_momentum_lbl.text = "⚡ Empowered Strike %.1fs (+20%% DMG)" % amb_t
		_sky_momentum_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.56))
		if _sky_momentum_style != null:
			_sky_momentum_style.bg_color = Color(0.145, 0.142, 0.220, 0.96)
			_sky_momentum_style.border_color = Color(1.0, 0.84, 0.28)
		_sky_momentum_pill.visible = true
	elif ring_c > 0:
		_sky_momentum_lbl.text = ("🌬️ Sky Rings %d/3" % ring_c) if is_en_sm else ("🌬️ จ้าวเวหา %d/3 ห่วง" % ring_c)
		_sky_momentum_lbl.add_theme_color_override("font_color", Color(0.76, 0.98, 1.0))
		if _sky_momentum_style != null:
			_sky_momentum_style.bg_color = Color(0.088, 0.168, 0.212, 0.96)
			_sky_momentum_style.border_color = Color(0.36, 0.94, 0.98)
		_sky_momentum_pill.visible = true
	else:
		_sky_momentum_pill.visible = false


func _update_high_ground_badge() -> void:
	if _high_ground_badge == null or _high_ground_lbl == null:
		return
	if _photo_mode_hud or not is_instance_valid(_player):
		_high_ground_badge.visible = false
		return
	var on_hg: bool = _player.is_on_high_ground() if _player.has_method("is_on_high_ground") else false
	if on_hg and not _high_ground_was_visible:
		var now_hg_ms: int = Time.get_ticks_msec()
		if now_hg_ms - _high_ground_sfx_last_ms >= 1500:
			_high_ground_sfx_last_ms = now_hg_ms
			AudioManager.play_sfx("high_ground_overwatch_lock", -7.5)
	_high_ground_was_visible = on_hg
	if on_hg:
		_high_ground_lbl.text = GameConfig.tr_keyed("⬆️ High +10% • Acc +22% • [{jump}] Glide", "⬆️ ที่สูง +10% DMG • แม่น +22% • [{jump}] แท่นลม")
	_high_ground_badge.visible = on_hg


func _update_unified_tray_extra_chips() -> void:
	if _harmony_tray_chip != null and _harmony_tray_lbl != null:
		var show_harm := false
		if not _photo_mode_hud and is_instance_valid(_player) and _player.life_state != Combatant.LifeState.ELIMINATED:
			var hid: String = _player.get_active_build_harmony() if _player.has_method("get_active_build_harmony") else (String(_player.get("active_build_harmony")) if ("active_build_harmony" in _player) else "")
			if not hid.is_empty():
				var hdef: Dictionary = GameConfig.BUILD_HARMONIES.get(hid, {}) as Dictionary
				var h_icon := String(hdef.get("icon", "✨"))
				var h_title := String(hdef.get("thai", "HARMONY"))
				_harmony_tray_lbl.text = "%s HARMONY" % h_icon
				_harmony_tray_chip.tooltip_text = "%s %s — %s" % [h_icon, h_title, String(hdef.get("desc", "Build Harmony Synergy"))]
				show_harm = true
		_harmony_tray_chip.visible = show_harm
	if _ember_rush_tray_chip != null and _ember_rush_tray_lbl != null:
		var er_t: float = float(_player.get("forge_ember_rush_timer")) if (is_instance_valid(_player) and ("forge_ember_rush_timer" in _player)) else 0.0
		if not _photo_mode_hud and is_instance_valid(_player) and _player.life_state == Combatant.LifeState.HUMAN and er_t > 0.05:
			_ember_rush_tray_lbl.text = "🔥 Ember-Rush %.0fs" % ceil(er_t)
			_ember_rush_tray_chip.visible = true
		else:
			_ember_rush_tray_chip.visible = false


func _layout_unified_buff_tray() -> void:
	if _unified_buff_tray == null:
		return
	var vp_w: float = size.x if size.x > 100.0 else get_viewport_rect().size.x
	if vp_w < 100.0:
		vp_w = 1280.0
	var vis_chips: Array[Control] = []
	var nat_widths: Array[float] = []
	var chip_labels: Array[Label] = []
	for ch in _unified_buff_tray.get_children():
		if ch is Control and (ch as Control).visible:
			var cc := ch as Control
			vis_chips.append(cc)
			var cl: Label = (cc.get_child(0) as Label) if (cc.get_child_count() > 0 and cc.get_child(0) is Label) else null
			chip_labels.append(cl)
			var nat_w: float = maxf(cc.custom_minimum_size.x, 48.0)
			if cl != null:
				var fnt: Font = cl.get_theme_font("font")
				if fnt != null:
					var fsz: int = cl.get_theme_font_size("font_size")
					nat_w = maxf(nat_w, ceilf(fnt.get_string_size(cl.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x) + 18.0)
				else:
					nat_w = maxf(nat_w, cc.get_combined_minimum_size().x)
			else:
				nat_w = maxf(nat_w, cc.get_combined_minimum_size().x)
			nat_widths.append(nat_w)
	var vis_cnt: int = vis_chips.size()
	_unified_buff_tray.visible = (vis_cnt > 0) and (not _photo_mode_hud)
	if not _unified_buff_tray.visible:
		return
	var sep_px: float = 3.0 if vis_cnt >= 6 else 4.0
	_unified_buff_tray.add_theme_constant_override("separation", int(sep_px))
	var est_w: float = 0.0
	for nw in nat_widths:
		est_w += nw
	if vis_cnt > 1:
		est_w += float(vis_cnt - 1) * sep_px
	# Round 84: Synchronous adaptive 1-row budget clamp when 7-10 simultaneous buffs stack at 1280x720 -> 0 OOB, 0 overlap, strictly 1 compact row!
	var max_tray_w: float = vp_w - 28.0
	var need_clamp: bool = (est_w > max_tray_w and vis_cnt > 0)
	var per_chip_cap: float = maxf(104.0, floorf((max_tray_w - float(maxi(0, vis_cnt - 1)) * sep_px) / float(maxi(1, vis_cnt))))
	est_w = 0.0
	for ci in range(vis_cnt):
		var cc: Control = vis_chips[ci]
		var cl: Label = chip_labels[ci]
		var nw: float = nat_widths[ci]
		var floor_w: float = maxf(cc.custom_minimum_size.x, 114.0 if cc.name == "DuoSynergyPill" else 104.0)
		if cl != null:
			if need_clamp and nw > per_chip_cap:
				var cap_w: float = maxf(floor_w, per_chip_cap)
				cl.clip_text = true
				cl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
				cl.custom_minimum_size.x = maxf(64.0, cap_w - 18.0)
				est_w += cap_w
			else:
				cl.clip_text = false
				cl.custom_minimum_size.x = 0.0
				est_w += nw
		else:
			est_w += nw
	if vis_cnt > 1:
		est_w += float(vis_cnt - 1) * sep_px
	var tray_w: float = minf(maxf(220.0, est_w + 6.0), max_tray_w)
	var half_w: float = tray_w * 0.5
	var top_anchor: float = -146.0
	if _spectator_hud_panel != null and _spectator_hud_panel.visible:
		top_anchor = minf(top_anchor, _spectator_hud_panel.offset_top - 6.0)
	if _form_action_banner != null and _form_action_banner.visible:
		top_anchor = minf(top_anchor, _form_action_banner.offset_top - 6.0)
	if _glider_prompt_panel != null and _glider_prompt_panel.visible:
		top_anchor = minf(top_anchor, _glider_prompt_panel.offset_top - 6.0)
	if _prompt_panel != null and _prompt_panel.visible:
		top_anchor = minf(top_anchor, _prompt_panel.offset_top - 6.0)
	# Round 84: If a wide 6-8 buff row would reach BotLeft Hero Card (x <= 382 at y >= -184), lift tray cleanly above BotLeft so 1-row stays 0-overlap!
	var left_edge_x: float = vp_w * 0.5 - half_w
	if _bot_left_panel != null and _bot_left_panel.visible and left_edge_x < 386.0 and top_anchor > -190.0:
		top_anchor = -190.0
	_unified_buff_tray.offset_left = -half_w
	_unified_buff_tray.offset_right = half_w
	_unified_buff_tray.offset_bottom = top_anchor
	_unified_buff_tray.offset_top = top_anchor - 28.0


func set_full_map_preset(preset_id: String, play_sfx: bool = true) -> void:
	_map_c().set_full_map_preset(preset_id, play_sfx)


func get_full_map_preset() -> String:
	if _full_map != null and _full_map.has_method("get_map_layer_preset"):
		return String(_full_map.call("get_map_layer_preset"))
	return "combat_core"


func notify_onboarding_event(step_id: String) -> bool:
	var key := step_id.strip_edges().to_lower()
	var valid := false
	for st in ONBOARDING_STEPS:
		if String(st["id"]) == key:
			valid = true
			break
	if not valid or _onboarding_steps_done.has(key):
		return false
	_onboarding_steps_done[key] = true
	AudioManager.play_sfx("onboarding_step_complete", -4.5)
	_refresh_onboarding_checklist()
	return true


func get_onboarding_completed_count() -> int:
	return _onboarding_steps_done.size()


func is_onboarding_mode_eligible() -> bool:
	return GameConfig.career_matches == 0 and GameConfig.match_pace != "explore" and GameConfig.match_mode != "duel_1v1"


func _refresh_onboarding_checklist() -> void:
	if _first_match_guide_panel == null:
		return
	var done_cnt := _onboarding_steps_done.size()
	var total_cnt := ONBOARDING_STEPS.size()
	if _onboarding_hdr_lbl != null:
		_onboarding_hdr_lbl.text = GameConfig.tr_keyed("🧭 New Player Guide (%d/%d) • [{help}] Controls", "🧭 ภารกิจมือใหม่ (%d/%d) • [{help}] ซ่อน/เปิดปุ่ม") % [done_cnt, total_cnt]
	if done_cnt >= total_cnt:
		if _onboarding_step_lbl != null:
			_onboarding_step_lbl.text = GameConfig.tr_keyed("🎉 All 5 steps complete! Ready to claim the Crown!", "🎉 ครบ 5 ขั้นตอนแล้ว! พร้อมชิงมงกุฎราชาไก่!")
		_first_match_guide_dismissed = true
		_first_match_guide_panel.visible = false
		return
	var next_label := ""
	for st in ONBOARDING_STEPS:
		if not _onboarding_steps_done.has(String(st["id"])):
			next_label = GameConfig.tr_keyed(String(st.get("en", st["label"])), String(st["label"]))
			break
	if _onboarding_step_lbl != null:
		_onboarding_step_lbl.text = "▶ %s" % next_label
	if is_onboarding_mode_eligible() and not _first_match_guide_dismissed and not _photo_mode_hud:
		_first_match_guide_panel.visible = true
	else:
		_first_match_guide_panel.visible = false


func _make_sandbox_btn(txt: String, font_sz: int = 12, pad_h: int = 4, pad_v: int = 2) -> Button:
	var b := Button.new()
	b.text = txt
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", font_sz)
	GhibliUI.apply_button_style(b, "slate", 6, pad_h, pad_v)
	return b


func set_sandbox_panel_collapsed(collapsed: bool) -> void:
	_sandbox_collapsed = collapsed
	if _sandbox_body != null:
		_sandbox_body.visible = not collapsed
	if _sandbox_collapse_btn != null:
		_sandbox_collapse_btn.text = "[+]" if collapsed else "[−]"
	if _sandbox_panel != null:
		_sandbox_panel.reset_size()


func _refresh_cozy_clean_hud_btn() -> void:
	_res_c().refresh_cozy_clean_hud_btn()


func _refresh_sandbox_localized_labels() -> void:
	_res_c().refresh_sandbox_localized_labels()


func _update_practice_sandbox_panel() -> void:
	_refresh_cozy_clean_hud_btn()
	if _sandbox_panel == null:
		return
	var prev_vis: bool = _sandbox_panel.visible
	var hide_for_ui: bool = _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible)
	var is_lan_client_sb: bool = NetworkManager.is_networked and is_inside_tree() and multiplayer.multiplayer_peer != null and not multiplayer.is_server()
	var should_show: bool = (not hide_for_ui) and (((GameConfig.match_pace == "explore") and not is_lan_client_sb) or force_sandbox_preview)
	_sandbox_panel.visible = should_show
	if not should_show:
		return
	var changed_layout: bool = (not prev_vis)
	var active_cls: String = _player.class_id if is_instance_valid(_player) else GameConfig.selected_class
	if active_cls != _sandbox_last_cls:
		_sandbox_last_cls = active_cls
		changed_layout = true
		for cid_key in _sandbox_class_btns.keys():
			var cbtn: Button = _sandbox_class_btns[cid_key] as Button
			if cbtn != null:
				var is_act: bool = (String(cid_key) == active_cls)
				GhibliUI.apply_button_style(cbtn, "primary_gold" if is_act else "slate", 6, 3, 2)
				cbtn.set_meta("is_active_class", is_act)
	var bot_on: bool = _sandbox_sparring_active
	if _world != null:
		if _world.has_method("is_sandbox_sparring_bot_active"):
			bot_on = bool(_world.call("is_sandbox_sparring_bot_active"))
		elif "combatants" in _world:
			var cmap: Variant = _world.get("combatants")
			if cmap is Dictionary:
				var dmap: Dictionary = cmap as Dictionary
				var b_obj: Variant = dmap.get(888, null)
				bot_on = (b_obj is Object) and is_instance_valid(b_obj as Object) and (int((b_obj as Object).get("life_state")) != Combatant.LifeState.ELIMINATED)
	_sandbox_sparring_active = bot_on
	var bot_state_int: int = 1 if bot_on else 0
	if _sandbox_bot_btn != null and bot_state_int != _sandbox_last_bot_state:
		_sandbox_last_bot_state = bot_state_int
		changed_layout = true
		GhibliUI.apply_button_style(_sandbox_bot_btn, "sage" if bot_on else "slate", 6, 3, 2)
		_sandbox_bot_btn.tooltip_text = GameConfig.tr_keyed("🤖 Sparring Bot Active (Click to dismiss)", "🤖 บอทซ้อมกำลังทำงาน (คลิกเพื่อเก็บ)") if bot_on else GameConfig.tr_keyed("Spawn / Dismiss Sparring Bot (Test elemental combos & dodges)", "เสก / เก็บอัศวินบอทซ้อมมือ (ทดสอบคอมโบธาตุ & หลบพริ้ว)")
	if changed_layout:
		_sandbox_panel.reset_size()


func set_duel_scoreboard_preview_info(info: Dictionary) -> void:
	_duel_scoreboard_preview_info = info.duplicate(true)
	force_duel_scoreboard_preview = not info.is_empty()
	_update_duel_scoreboard_panel()


func _update_duel_scoreboard_panel() -> void:
	if _duel_scoreboard_panel == null or _duel_scoreboard_lbl == null:
		return
	var prev_vis: bool = _duel_scoreboard_panel.visible
	var hide_for_ui: bool = _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible)
	if hide_for_ui:
		_duel_scoreboard_panel.visible = false
		if _duel_countdown_panel != null:
			_duel_countdown_panel.visible = false
		_duel_scoreboard_is_match_point = false
		if prev_vis:
			_layout_target_preview_panel()
		return
	var info: Dictionary = {}
	if _world != null and _world.has_method("get_duel_scoreboard_info"):
		var raw_info: Variant = _world.call("get_duel_scoreboard_info")
		if raw_info is Dictionary:
			info = raw_info as Dictionary
	var is_active: bool = bool(info.get("active", false))
	if not is_active and force_duel_scoreboard_preview:
		if not _duel_scoreboard_preview_info.is_empty():
			info = _duel_scoreboard_preview_info
		else:
			info = {
				"active": true,
				"round": int(_world.get("duel_round")) if (_world != null and "duel_round" in _world) else 2,
				"wins_to_claim": int(_world.get("duel_wins_to_claim")) if (_world != null and "duel_wins_to_claim" in _world) else 2,
				"p1_name": _player.display_name if is_instance_valid(_player) else GameConfig.player_name,
				"p1_score": 1,
				"p2_name": "Rival Champion",
				"p2_score": 1,
				"is_match_point": true,
				"overdrive": false
			}
		is_active = true
	if not is_active:
		_duel_scoreboard_panel.visible = false
		if _duel_countdown_panel != null:
			_duel_countdown_panel.visible = false
		_duel_scoreboard_is_match_point = false
		if prev_vis:
			_layout_target_preview_panel()
		return
	var r_num: int = maxi(1, int(info.get("round", 1)))
	var p1_name: String = String(info.get("p1_name", "P1")).strip_edges()
	if p1_name.is_empty():
		p1_name = "P1"
	var p2_name: String = String(info.get("p2_name", "P2")).strip_edges()
	if p2_name.is_empty():
		p2_name = "P2"
	var p1_sc: int = int(info.get("p1_score", 0))
	var p2_sc: int = int(info.get("p2_score", 0))
	var is_mp: bool = bool(info.get("is_match_point", false))
	var prev_mp: bool = _duel_scoreboard_is_match_point
	_duel_scoreboard_is_match_point = is_mp
	var tier_lbl: String = String(info.get("loadout_tier", "Rare"))
	var cd_val: float = float(info.get("countdown", 0.0))
	var cd_locked: bool = bool(info.get("countdown_locked", false))
	if _duel_countdown_panel != null:
		var show_cd: bool = cd_locked and cd_val > 0.0 and not (_result_overlay != null and _result_overlay.visible)
		_duel_countdown_panel.visible = show_cd
		if show_cd:
			if not _duel_countdown_cursor_active:
				_duel_countdown_cursor_active = true
				Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			if _zone_banner != null:
				_zone_banner.visible = false
			if _duel_countdown_big_lbl != null:
				_duel_countdown_big_lbl.text = "⚔️ ROUND %d • %s • %d" % [r_num, tier_lbl.to_upper(), maxi(1, int(ceilf(cd_val)))]
			if _duel_countdown_sub_lbl != null:
				_duel_countdown_sub_lbl.text = ("🖱️ Cursor Unlocked (%.1fs) • %s Loadout (+50%% OC) • Click to Swap Class/Rune!" % [cd_val, tier_lbl]) if GameConfig.ui_language == "en" else ("🖱️ เคอร์เซอร์ปลดล็อก (%.1f วิ) • โหลดเอาต์ %s (+50%% OC) • คลิกสลับคลาส/รูนได้เลย!" % [cd_val, tier_lbl])
			if is_instance_valid(_player):
				for cid_k in _duel_swap_class_btns.keys():
					var sb_c: Button = _duel_swap_class_btns[cid_k] as Button
					if is_instance_valid(sb_c):
						GhibliUI.apply_button_style(sb_c, "primary_gold" if String(cid_k) == _player.class_id else "slate", 7, 8, 4)
				for rid_k in _duel_swap_rune_btns.keys():
					var sb_r: Button = _duel_swap_rune_btns[rid_k] as Button
					if is_instance_valid(sb_r):
						if sb_r.has_meta("en_txt"):
							sb_r.text = String(sb_r.get_meta("en_txt")) if GameConfig.ui_language == "en" else String(sb_r.get_meta("th_txt"))
						GhibliUI.apply_button_style(sb_r, "sage" if String(rid_k) == _player.rune_id else "cerulean", 7, 6, 3)
		elif _duel_countdown_cursor_active:
			_duel_countdown_cursor_active = false
			var pause_vis: bool = (_pause_overlay != null and _pause_overlay.visible)
			var res_vis: bool = (_result_overlay != null and _result_overlay.visible)
			var map_vis: bool = (_map_overlay != null and _map_overlay.visible)
			if not GameConfig.is_silent_automated_run() and not pause_vis and not res_vis and not map_vis:
				Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	var txt: String = "⚔️ DUEL R%d (%s)  •  %s [ %d ] — [ %d ] %s" % [r_num, tier_lbl, p1_name, p1_sc, p2_sc, p2_name]
	if bool(info.get("crystal_active", false)):
		txt += "  •  💎 %dm" % int(info.get("crystal_dist_m", 0))
	if is_mp:
		txt += "  🔥 MATCH POINT!"
	var text_changed: bool = (txt != _duel_scoreboard_last_txt) or (not prev_vis) or (is_mp != prev_mp)
	_duel_scoreboard_panel.visible = true
	if text_changed:
		_duel_scoreboard_last_txt = txt
		_duel_scoreboard_lbl.text = txt
		var font := get_theme_default_font()
		if font != null:
			var nat_w: float = font.get_string_size(txt, HORIZONTAL_ALIGNMENT_CENTER, -1, 12).x + 8.0
			_duel_scoreboard_lbl.custom_minimum_size.x = minf(nat_w, 520.0)
		_duel_scoreboard_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.62) if is_mp else GhibliUI.CREAM_TEXT)
		if _duel_scoreboard_style != null:
			if is_mp:
				_duel_scoreboard_style.bg_color = Color(0.255, 0.072, 0.082, 0.96)
				_duel_scoreboard_style.border_color = Color(1.0, 0.72, 0.24)
			else:
				_duel_scoreboard_style.bg_color = Color(0.195, 0.085, 0.098, 0.94)
				_duel_scoreboard_style.border_color = GhibliUI.BRASS
		_duel_scoreboard_panel.reset_size()
	if not prev_vis or text_changed:
		_layout_target_preview_panel()


func _update_vault_key_badge() -> void:
	if _vault_key_badge == null or _vault_key_lbl == null:
		return
	if _photo_mode_hud or not is_instance_valid(_player):
		_vault_key_badge.visible = false
		return
	var vk_raw: Variant = _player.get("vault_keys")
	var v_keys: int = int(vk_raw) if vk_raw != null else 0
	if v_keys > 0:
		_vault_key_lbl.text = ("🔑 Vault Key x%d" % v_keys) if GameConfig.ui_language == "en" else ("🔑 กุญแจนิรภัย x%d" % v_keys)
		_vault_key_badge.visible = true
	else:
		_vault_key_badge.visible = false


static func _fmt_form_cd(cd_val: float, is_en: bool = false) -> String:
	if cd_val <= 0.05:
		return "Ready!" if is_en else "พร้อม!"
	return ("%.1fs" if is_en else "%.1fวิ") % cd_val


func _update_form_action_banner() -> void:
	if _form_action_banner == null or _form_action_lbl == null:
		return
	var show_form_banner := false
	var is_en_fb: bool = (GameConfig.ui_language == "en")
	if not _photo_mode_hud and is_instance_valid(_player):
		var fish_raw: Variant = _player.get("is_fishing")
		var is_fish: bool = bool(fish_raw) if fish_raw != null else false
		var zip_raw: Variant = _player.get("is_ziplining")
		var is_zip: bool = bool(zip_raw) if zip_raw != null else false
		if is_fish and _player.life_state != Combatant.LifeState.ELIMINATED:
			show_form_banner = true
			var f_el_raw: Variant = _player.get("fishing_elapsed")
			var f_el: float = float(f_el_raw) if f_el_raw != null else 0.0
			var f_dur: float = 2.2
			var scr_cur: Script = _player.get_script() as Script
			while scr_cur != null:
				var cmap: Dictionary = scr_cur.get_script_constant_map()
				if cmap.has("FISHING_CHANNEL_TIME"):
					f_dur = maxf(0.1, float(cmap["FISHING_CHANNEL_TIME"]))
					break
				scr_cur = scr_cur.get_base_script()
			var f_pct: int = clampi(int(round((f_el / f_dur) * 100.0)), 0, 100)
			_form_action_lbl.add_theme_font_size_override("font_size", 12)
			_form_action_lbl.text = GameConfig.tr_keyed("🎣 Spirit Fishing... %d%% ([{jump}] Cancel)", "🎣 กำลังตกปลาวิญญาณ... %d%% ([{jump}] ยกเลิก)") % f_pct
			_form_action_lbl.add_theme_color_override("font_color", Color(0.84, 0.99, 1.0))
			if _form_action_style != null:
				_form_action_style.content_margin_left = 10
				_form_action_style.content_margin_right = 10
				_form_action_style.border_color = Color(0.28, 0.94, 0.96).lerp(GhibliUI.HONEY_GOLD, 0.34)
				_form_action_style.bg_color = Color(0.078, 0.162, 0.192, 0.95)
		elif is_zip and _player.life_state != Combatant.LifeState.ELIMINATED:
			show_form_banner = true
			_form_action_lbl.add_theme_font_size_override("font_size", 12)
			var z_spd: float = float(_player.get("zipline_current_speed")) if ("zipline_current_speed" in _player) else 24.0
			var z_fast: bool = z_spd > 25.5
			_form_action_lbl.text = (GameConfig.tr_keyed("🚠 Sky-Cable Zipline (%.0f m/s!) • [{jump}] Launch Glider!", "🚠 โหนสายเคเบิลลงเนิน (%.0f m/s!) • [{jump}] ดีดตัวกางปีก!") % z_spd) if z_fast else GameConfig.tr_keyed("🚠 Sky-Cable Zipline • [{jump}] Launch Glider!", "🚠 กำลังโหนสายเคเบิลสายลม • [{jump}] ดีดตัวกางปีกร่อน!")
			_form_action_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.62))
			if _form_action_style != null:
				_form_action_style.content_margin_left = 10
				_form_action_style.content_margin_right = 10
				_form_action_style.border_color = GhibliUI.HONEY_GOLD.lerp(GhibliUI.SKY_CERULEAN, 0.35)
				_form_action_style.bg_color = Color(0.112, 0.156, 0.188, 0.95)
		elif _player.life_state == Combatant.LifeState.CHICKEN:
			show_form_banner = true
			var peck_raw: Variant = _player.get("chicken_peck_cd")
			var dash_raw: Variant = _player.get("chicken_dash_cd")
			var egg_raw: Variant = _player.get("chicken_egg_cd")
			var peck_cd: float = float(peck_raw) if peck_raw != null else 0.0
			var dash_cd_f: float = float(dash_raw) if dash_raw != null else 0.0
			var egg_cd: float = float(egg_raw) if egg_raw != null else 0.0
			_form_action_lbl.add_theme_font_size_override("font_size", 12)
			_form_action_lbl.text = GameConfig.tr_keyed("🐥 Chicken Mode • [LMB] Peck %s • [{move}] Dash %s • [{combat}] Egg Bomb %s", "🐥 โหมดไก่สู้กลับ • [LMB] จิกไล่ %s • [{move}] พุ่งหนี %s • [{combat}] ไข่ดาวระเบิดขน %s") % [
				_fmt_form_cd(peck_cd, is_en_fb),
				_fmt_form_cd(dash_cd_f, is_en_fb),
				_fmt_form_cd(egg_cd, is_en_fb),
			]
			_form_action_lbl.add_theme_color_override("font_color", Color(0.99, 0.96, 0.84))
			if _form_action_style != null:
				_form_action_style.content_margin_left = 10
				_form_action_style.content_margin_right = 10
				_form_action_style.border_color = GhibliUI.SKY_CERULEAN.lerp(GhibliUI.HONEY_GOLD, 0.45)
				_form_action_style.bg_color = Color(0.105, 0.148, 0.176, 0.94)
		elif _player.life_state == Combatant.LifeState.MOUNTED:
			show_form_banner = true
			var kick_cd: float = 0.0
			var spur_cd: float = 0.0
			var vault_cd: float = 0.0
			var on_road: bool = false
			var spur_t_raw: Variant = _player.get("mount_spur_timer")
			var spur_t: float = float(spur_t_raw) if spur_t_raw != null else 0.0
			if _player.has_method("get_mount_status_info"):
				var raw_ms: Variant = _player.call("get_mount_status_info")
				if raw_ms is Dictionary:
					var ms: Dictionary = raw_ms as Dictionary
					kick_cd = float(ms.get("hoof_kick_cd", 0.0))
					spur_cd = float(ms.get("spur_cd", 0.0))
					vault_cd = float(ms.get("vault_cd", 0.0))
					on_road = bool(ms.get("on_road", false))
			else:
				var k_raw: Variant = _player.get("mount_hoof_kick_cd")
				var s_raw: Variant = _player.get("mount_spur_cd")
				var v_raw: Variant = _player.get("mount_vault_cd")
				var r_raw: Variant = _player.get("is_mount_on_road")
				kick_cd = float(k_raw) if k_raw != null else 0.0
				spur_cd = float(s_raw) if s_raw != null else 0.0
				vault_cd = float(v_raw) if v_raw != null else 0.0
				on_road = bool(r_raw) if r_raw != null else false
			var mount_txt: String = ""
			if on_road:
				var spur_rd: String = GameConfig.tr_keyed("⚡ Boost!", "⚡ไว!") if spur_t > 0.05 else _fmt_form_cd(spur_cd, is_en_fb)
				mount_txt = GameConfig.tr_keyed("🐴 [LMB] Kick %s | [{move}] Spur %s | [{combat}] Vault %s | 🛣️ Road +12%%", "🐴 [LMB] เตะ %s | [{move}] เร่ง %s | [{combat}] พุ่ง %s | 🛣️ ทางหิน +12%%") % [
					_fmt_form_cd(kick_cd, is_en_fb),
					spur_rd,
					_fmt_form_cd(vault_cd, is_en_fb),
				]
			else:
				var spur_txt: String = GameConfig.tr_keyed("⚡ Boost!", "⚡ พุ่งไว!") if spur_t > 0.05 else _fmt_form_cd(spur_cd, is_en_fb)
				mount_txt = GameConfig.tr_keyed("🐴 Steed • [LMB] Hoof Kick %s • [{move}] Gallop Spur %s • [{combat}] Vault(+20%%) %s", "🐴 ม้าศึก • [LMB] เตะสะบัด %s • [{move}] เร่งฝีเท้า %s • [{combat}] พุ่งลง(+20%%) %s") % [
					_fmt_form_cd(kick_cd, is_en_fb),
					spur_txt,
					_fmt_form_cd(vault_cd, is_en_fb),
				]
			var is_lit: bool = (spur_t > 0.05) or on_road
			_form_action_lbl.add_theme_font_size_override("font_size", 12)
			_form_action_lbl.text = mount_txt
			_form_action_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.56) if is_lit else Color(0.92, 0.99, 0.88))
			if _form_action_style != null:
				_form_action_style.content_margin_left = 8
				_form_action_style.content_margin_right = 8
				_form_action_style.border_color = GhibliUI.HONEY_GOLD if is_lit else GhibliUI.BRASS.lerp(GhibliUI.SAGE_EMERALD, 0.52)
				_form_action_style.bg_color = Color(0.145, 0.160, 0.118, 0.94) if is_lit else Color(0.108, 0.152, 0.128, 0.94)
		elif _player.life_state == Combatant.LifeState.HUMAN:
			var sl_t_raw: Variant = _player.get("tactical_slide_timer")
			var sl_t: float = float(sl_t_raw) if sl_t_raw != null else 0.0
			if sl_t > 0.02:
				show_form_banner = true
				var dh_raw: Variant = _player.get("is_sliding_downhill")
				var is_dh: bool = bool(dh_raw) if dh_raw != null else false
				_form_action_lbl.add_theme_font_size_override("font_size", 12)
				_form_action_lbl.text = GameConfig.tr_keyed("💨 Downhill Wind-Slide (+28% Speed!) • Press [{jump}] to Vault!", "💨 สไลด์สายลมลงเนิน (+28% ไว!) • กด [{jump}] พุ่งกระโดด!") if is_dh else GameConfig.tr_keyed("💨 Wind-Slide (-15% DMG Taken) • Press [{jump}] to Vault!", "💨 สไลด์สายลม (-15% ดาเมจ) • กด [{jump}] พุ่งกระโดด!")
				_form_action_lbl.add_theme_color_override("font_color", Color(0.72, 1.0, 0.88))
				if _form_action_style != null:
					_form_action_style.content_margin_left = 10
					_form_action_style.content_margin_right = 10
					_form_action_style.border_color = Color(0.46, 0.96, 0.78)
					_form_action_style.bg_color = Color(0.088, 0.168, 0.154, 0.94)
			elif _player.get("is_crouching") == true:
				# Round 84: Forge Ember-Rush consolidated strictly into UnifiedBuffTray (_ember_rush_tray_chip) — zero duplicate FormActionBanner!
				show_form_banner = true
				_form_action_lbl.add_theme_font_size_override("font_size", 12)
				_form_action_lbl.text = GameConfig.tr_keyed("🥷 Crouch Cover (1.15m • +18% Accuracy) • [{slide}] or [{jump}] to Stand", "🥷 หมอบหลบที่กำบัง (1.15m • แม่น +18%) • กด [{slide}] หรือ [{jump}] ลุกขึ้น")
				_form_action_lbl.add_theme_color_override("font_color", Color(0.76, 0.96, 0.84))
				if _form_action_style != null:
					_form_action_style.content_margin_left = 10
					_form_action_style.content_margin_right = 10
					_form_action_style.border_color = Color(0.44, 0.88, 0.66)
					_form_action_style.bg_color = Color(0.095, 0.155, 0.135, 0.94)
	_form_action_banner.visible = show_form_banner
	if show_form_banner:
		_form_action_banner.reset_size()
		var fb_top: float = -176.0
		if _glider_prompt_panel != null and _glider_prompt_panel.visible:
			fb_top = minf(fb_top, _glider_prompt_panel.offset_top - 36.0)
		if _prompt_panel != null and _prompt_panel.visible:
			var pr_top: float = _prompt_panel.offset_top
			var pr_bot: float = pr_top + maxf(42.0, _prompt_panel.size.y)
			if fb_top < pr_bot + 4.0 and (fb_top + 32.0) > (pr_top - 4.0):
				fb_top = pr_top - 38.0
		_form_action_banner.offset_top = fb_top
		_form_action_banner.offset_bottom = fb_top + 30.0
	_layout_unified_buff_tray()


func _update_bounty_tracker_pill() -> void:
	if _bounty_tracker_panel == null or _bounty_tracker_lbl == null:
		return
	if _photo_mode_hud or _world == null or not is_instance_valid(_player):
		_bounty_tracker_panel.visible = false
		return
	var b_info := MapCartography.get_active_bounty_info(_world, _player)
	if b_info.is_empty():
		_bounty_tracker_panel.visible = false
		return
	var t_name := String(b_info.get("target_name", GameConfig.tr_keyed("Target", "เป้าหมาย")))
	var dist_f := float(b_info.get("distance", -1.0))
	if dist_f < 0.0 and b_info.has("target_pos") and b_info["target_pos"] is Vector3:
		dist_f = _player.global_position.distance_to(b_info["target_pos"] as Vector3)
	var t_dist := int(round(maxf(0.0, dist_f)))
	var t_sec := int(ceil(maxf(0.0, float(b_info.get("time_left", 0.0)))))
	_bounty_tracker_lbl.text = GameConfig.tr_keyed("🎯 Bounty: %s • %dm • %ds", "🎯 ล่าค่าหัว: %s • %dม. • %dวิ") % [t_name, t_dist, t_sec]
	_bounty_tracker_panel.visible = true


func _update_weather_status_pill() -> void:
	if _weather_status_pill == null or _weather_status_lbl == null:
		return
	if _photo_mode_hud:
		_weather_status_pill.visible = false
		return
	var cw_id: String = "clear"
	if _world != null and ("current_weather_id" in _world):
		var raw_wid := String(_world.get("current_weather_id"))
		if not raw_wid.is_empty():
			cw_id = raw_wid
	_weather_status_pill.visible = true
	var is_en_w: bool = (GameConfig.ui_language == "en")
	var base_txt: String = "☀️ Clear Skies" if is_en_w else "☀️ แดดใส"
	var base_col: Color = Color(0.99, 0.96, 0.84)
	var border_col: Color = GhibliUI.BRASS
	var bg_col: Color = GhibliUI.SLATE_HUD
	var tip_txt: String = "Clear Skies — Sunny Ghibli meadow breeze across the island" if is_en_w else "อากาศแจ่มใส (Clear Skies) — ท้องฟ้าสีครามแจ่มใสเหนือเกาะ"
	match cw_id:
		"golden_gust":
			base_txt = "🌬️ Golden Gust (+20% Glide)" if is_en_w else "🌬️ ลมทองคำ (ร่อน +20%)"
			base_col = Color(1.0, 0.93, 0.54)
			border_col = GhibliUI.HONEY_GOLD
			bg_col = Color(0.145, 0.135, 0.095, 0.90)
			tip_txt = "Golden Wind Gust — +20% Wind Glider air speed island-wide!" if is_en_w else "ลมทองคำ (Golden Wind Gust) — ความเร็วเครื่องร่อน +20% ทั่วเกาะ!"
		"sakura_breeze":
			base_txt = "🌸 Sakura Breeze (+14% Spd)" if is_en_w else "🌸 สายลมซากุระ (+14% ไว)"
			base_col = Color(1.0, 0.84, 0.92)
			border_col = Color(1.0, 0.66, 0.82)
			bg_col = Color(0.155, 0.115, 0.145, 0.90)
			tip_txt = "Sakura Breeze — +14% move speed & +12 HP/s regen outside storm" if is_en_w else "สายลมกลีบซากุระ (Sakura Breeze) — เดินไว +14% & ฟื้น +12 HP/วิ นอกพายุ"
		"mist_veil", "alpine_snow_drift":
			base_txt = "❄️ Mist Veil" if is_en_w else "❄️ หมอกเย็นเหมันต์"
			base_col = Color(0.80, 0.94, 1.0)
			border_col = Color(0.56, 0.86, 0.98)
			bg_col = Color(0.110, 0.140, 0.170, 0.90)
			tip_txt = "Mist Veil — Soft island mist & +15% Frost elemental resonance" if is_en_w else "หมอกเย็นเหมันต์ (Mist Veil) — หมอกบางลอยคลุมเกาะและเสริมธาตุน้ำแข็ง +15%"
		"golden_updraft":
			base_txt = "🌬️ Updraft (+28% Jump)" if is_en_w else "🌬️ ลมร่อนเวหา (+28% โดด)"
			base_col = Color(1.0, 0.92, 0.56)
			border_col = GhibliUI.HONEY_GOLD
			bg_col = Color(0.150, 0.135, 0.095, 0.90)
			tip_txt = "Golden Updraft — +28% jump lift & faster movement cooldowns" if is_en_w else "กระแสลมร่อนเวหา (Golden Updraft) — โดดสูง +28% & รีเฟรชสกิลเคลื่อนที่ไวขึ้น"
		"starlight_petals", "starlight_shower":
			base_txt = "✨ Starlight Petals" if is_en_w else "✨ กลีบดาวจรัส"
			base_col = Color(1.0, 0.84, 0.95)
			border_col = Color(0.96, 0.64, 0.84)
			bg_col = Color(0.135, 0.115, 0.165, 0.90)
			tip_txt = "Starlight Petals — Glowing petals and starlight drift across the realm" if is_en_w else "กลีบดาวจรัส (Starlight Petals) — ละอองกลีบดอกไม้และแสงดาวโปรยปรายทั่วเกาะ"
		"konpeito_starfall":
			base_txt = "☄️ Starfall (+8% Glide)" if is_en_w else "☄️ ฝนดาวตกคอนเปโตะ (ร่อน +8%)"
			base_col = Color(1.0, 0.86, 0.96)
			border_col = Color(1.0, 0.78, 0.94)
			bg_col = Color(0.165, 0.112, 0.172, 0.92)
			tip_txt = GameConfig.tr_keyed("Konpeito Starfall — Collect star crystals for Shards & Legendary gear +8% Glide speed!", "ฝนดาวตกคอนเปโตะ (Konpeito Starfall) — เก็บผลึกดาวรับ Shards & อาวุธตำนาน + เครื่องร่อนไวขึ้น +8%!")
		_:
			if cw_id != "clear" and _world != null and ("weather_name_thai" in _world):
				var custom_th := String(_world.get("weather_name_thai"))
				if not custom_th.is_empty():
					base_txt = custom_th

	var syn_label: String = ""
	var syn_el: String = ""
	if _world != null and _world.has_method("get_weather_elemental_synergy"):
		var raw_syn: Variant = _world.call("get_weather_elemental_synergy")
		if raw_syn is Dictionary:
			var syn_dict: Dictionary = raw_syn as Dictionary
			syn_label = String(syn_dict.get("label_th", "")).strip_edges()
			syn_el = String(syn_dict.get("boosted_element", "")).strip_edges().to_lower()
			if is_en_w and not syn_label.is_empty():
				const WEATHER_SYN_EN := {
					"sakura_breeze": "🌸 Sakura Boosts Gale +15%",
					"golden_updraft": "☀️ Updraft Boosts Ember +15%",
					"mist_veil": "❄️ Mist Boosts Frost +15%",
					"alpine_snow_drift": "❄️ Snow Boosts Frost +15%",
					"starlight_shower": "✨ Starlight Boosts Astral +15%",
					"golden_gust": "🌬️ Golden Gust Boosts Gale +15%",
					"starlight_petals": "✨ Petals Boost Starlight +15%",
					"konpeito_starfall": "☄️ Starfall Boosts Starlight +15%"
				}
				syn_label = String(syn_dict.get("label_en", WEATHER_SYN_EN.get(cw_id, "⚡ +15%% %s Synergy" % syn_el.capitalize())))

	if not syn_label.is_empty():
		var full_txt: String = "%s\n%s" % [base_txt, syn_label]
		_weather_status_lbl.text = full_txt
		_weather_status_lbl.add_theme_font_size_override("font_size", 12)
		var font := get_theme_default_font()
		var max_w: float = 0.0
		if font != null:
			max_w = maxf(
				font.get_string_size(base_txt, HORIZONTAL_ALIGNMENT_CENTER, -1, 10).x,
				font.get_string_size(syn_label, HORIZONTAL_ALIGNMENT_CENTER, -1, 10).x
			)
		if max_w > 164.0:
			_weather_status_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			_weather_status_lbl.custom_minimum_size.x = 164.0
		else:
			_weather_status_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
			_weather_status_lbl.custom_minimum_size.x = 0.0
		if cw_id == "clear":
			match syn_el:
				"gale":
					border_col = Color(0.46, 0.94, 0.72)
					base_col = Color(0.84, 1.0, 0.92)
				"ember":
					border_col = GhibliUI.HONEY_GOLD
					base_col = Color(1.0, 0.93, 0.56)
				"frost":
					border_col = GhibliUI.SKY_CERULEAN
					base_col = Color(0.82, 0.96, 1.0)
				"starlight":
					border_col = Color(0.92, 0.68, 1.0)
					base_col = Color(0.98, 0.88, 1.0)
		tip_txt += "\n⚡ " + syn_label
	else:
		_weather_status_lbl.text = base_txt
		_weather_status_lbl.add_theme_font_size_override("font_size", 12)
		_weather_status_lbl.autowrap_mode = TextServer.AUTOWRAP_OFF
		_weather_status_lbl.custom_minimum_size.x = 0.0

	_weather_status_lbl.add_theme_color_override("font_color", base_col)
	if _weather_status_style != null:
		_weather_status_style.border_color = border_col
		_weather_status_style.bg_color = bg_col
	_weather_status_pill.tooltip_text = tip_txt
	_weather_status_pill.reset_size()


func refresh_world_status() -> void:
	if _world == null or _player == null:
		return
	var alive: int = _world.get_alive_count()
	if GameConfig.match_mode == "duel_1v1" and "duel_round" in _world and "duel_scores" in _world:
		var s1 := int(_world.duel_scores.get(1, 0))
		var s2 := int(_world.duel_scores.get(2, 0))
		_alive_lbl.text = "⚔️ R%d  |  %d - %d" % [_world.duel_round, s1, s2]
	else:
		_alive_lbl.text = "👑 %d   |   ⚔️ %d" % [alive, _player.kills]

	if _world.storm_zone != null:
		var sz: StormZone = _world.storm_zone
		if GameConfig.match_pace == "explore":
			_zone_lbl.text = GameConfig.tr_ui("hud_cozy_mode", "🌿 ชมเกาะอิสระ • ปลอดวงบีบ")
			_zone_lbl.add_theme_color_override("font_color", Color(0.68, 0.98, 0.78))
			if _zone_pill_style != null:
				_zone_pill_style.border_color = GhibliUI.SAGE_EMERALD
		elif sz.is_shrinking:
			_zone_lbl.text = (GameConfig.tr_ui("hud_phase_shrink_fmt") % [sz.phase_idx + 1]) + (" • %.0fs" % maxf(0.0, sz.timer_left))
			_zone_lbl.add_theme_color_override("font_color", Color(0.95, 0.78, 1.0))
			if _zone_pill_style != null:
				_zone_pill_style.border_color = GameConfig.get_cb_color("storm_danger", GhibliUI.LAVENDER_DUSK)
		else:
			_zone_lbl.text = GameConfig.tr_ui("hud_phase_fmt") % [sz.phase_idx + 1, int(ceil(maxf(0.0, sz.timer_left)))]
			_zone_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
			if _zone_pill_style != null:
				_zone_pill_style.border_color = GhibliUI.SKY_CERULEAN

	if _supply_lbl != null and _world.has_method("find_nearest_supply_drop"):
		var sdrop: LootChest = _world.call("find_nearest_supply_drop", _player.global_position, 900.0)
		if is_instance_valid(sdrop):
			var sd_m := int(round(_player.global_position.distance_to(sdrop.global_position)))
			_supply_lbl.text = "⭐ Supply Drop: %dm" % sd_m
			_supply_lbl.visible = true
			if _supply_pill != null:
				_supply_pill.visible = true
		else:
			_supply_lbl.visible = false
			if _supply_pill != null:
				_supply_pill.visible = false

	if _event_pill != null and _event_lbl != null and _world.has_method("get_active_realm_event"):
		var aev: RealmEventNode = _world.call("get_active_realm_event") as RealmEventNode
		if is_instance_valid(aev) and not aev.is_claimed:
			var ev_m := int(round(_player.global_position.distance_to(aev.global_position)))
			if aev.event_type == "cursed_vault":
				if aev.is_unlocking:
					_event_lbl.text = GameConfig.tr_keyed("⏳ Unlocking Vault %.1fs (%dm)", "⏳ ปลดผนึกนิรภัย %.1fs (%dm)") % [maxf(0.0, aev.unlock_time_left), ev_m]
				else:
					_event_lbl.text = GameConfig.tr_keyed("🗝️ Cursed Vault: %dm", "🗝️ ห้องนิรภัยต้องสาป: %dm") % ev_m
				_event_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
			else:
				_event_lbl.text = GameConfig.tr_keyed("🌠 Starfall Meteor: %dm", "🌠 ดาวตกสตาร์ฟอลล์: %dm") % ev_m
				_event_lbl.add_theme_color_override("font_color", Color(0.68, 0.94, 1.0))
			_event_pill.visible = true
		else:
			_event_pill.visible = false

	_update_bounty_tracker_pill()
	_update_weather_status_pill()
	_update_duo_synergy_pill()
	_update_r63_festival_pills()
	_update_r64_sky_momentum_pill()
	_update_unified_tray_extra_chips()
	_layout_unified_buff_tray()
	_layout_loot_toast_container()
	update_safe_zone_guide()
	_update_partner_edge_indicator()
	_update_practice_sandbox_panel()
	_update_duel_scoreboard_panel()
	if _weather_pill != null and _weather_lbl != null:
		var wid: String = String(_world.current_weather_id) if ("current_weather_id" in _world) else "clear"
		var wrem: float = float(_world.weather_timer) if ("weather_timer" in _world) else 0.0
		if wid in ["sakura_breeze", "golden_updraft"] and wrem > 0.05:
			_weather_pill.visible = true
			if wid == "sakura_breeze":
				_weather_lbl.text = GameConfig.tr_keyed("🌸 Sakura Breeze (+14%% Spd • +12 HP/s) • %.0fs", "🌸 สายลมซากุระ (+14%% ไว • +12 HP/วิ) • %.0fs") % ceil(wrem)
				_weather_lbl.add_theme_color_override("font_color", Color(1.0, 0.84, 0.92))
				if _weather_pill_style != null:
					_weather_pill_style.border_color = Color(1.0, 0.66, 0.82)
			else:
				_weather_lbl.text = GameConfig.tr_keyed("🌬️ Golden Updraft (+28%% Jump • Fast CD) • %.0fs", "🌬️ ลมร่อนเวหา (+28%% โดด • CD ไว) • %.0fs") % ceil(wrem)
				_weather_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
				if _weather_pill_style != null:
					_weather_pill_style.border_color = GhibliUI.HONEY_GOLD
		else:
			_weather_pill.visible = false

	# Round 80+84: 3 Parallel Active Royal Contracts (Combat / World / Mastery) with Full EN/TH Localization & Career XP!
	if _contract_pill != null and _contract_lbl != null:
		var is_en_c: bool = (GameConfig.ui_language == "en")
		if GameConfig.match_pace == "explore":
			_contract_pill.visible = false
		elif _world.has_method("get_parallel_contract_slots"):
			var cslots: Array = _world.call("get_parallel_contract_slots") as Array
			if not cslots.is_empty():
				var lines: PackedStringArray = PackedStringArray()
				for cs_raw in cslots:
					var cs: Dictionary = cs_raw as Dictionary
					var cp: int = int(round(float(cs.get("progress", 0.0))))
					var ct: int = maxi(1, int(cs.get("target", 1)))
					var xp_v: int = int(cs.get("career_xp", 40))
					var slot_id_c: String = String(cs.get("slot", "combat")).strip_edges().to_lower()
					var s_icon: String = "⚔️" if slot_id_c == "combat" else ("🌍" if slot_id_c == "world" else "★")
					var c_title: String = String(cs.get("thai", ""))
					if is_en_c:
						c_title = String(cs.get("en", ""))
						if c_title.is_empty():
							var cid_lkp: String = String(cs.get("id", ""))
							for rc_d in GameConfig.ROYAL_CONTRACTS:
								if String(rc_d.get("id", "")) == cid_lkp:
									c_title = String(rc_d.get("en", cid_lkp))
									break
							if c_title.is_empty():
								c_title = cid_lkp.capitalize()
					lines.append("%s %s (%d/%d) +%dXP" % [s_icon, c_title, mini(cp, ct), ct, xp_v])
				_contract_lbl.text = "\n".join(lines)
				_contract_pill.visible = true
			else:
				_contract_pill.visible = false
		elif _world.has_method("get_active_contract_info"):
			var cinfo: Dictionary = _world.call("get_active_contract_info")
			if not cinfo.is_empty():
				var c_prog := int(round(float(cinfo.get("progress", 0.0))))
				var c_tgt := int(cinfo.get("target", 1))
				var c_done := int(cinfo.get("completed_count", 0))
				var done_tag := (" • 🏆%d" % c_done) if c_done > 0 else ""
				var c_txt_s: String = String(cinfo.get("en", cinfo.get("thai", ""))) if is_en_c else String(cinfo.get("thai", ""))
				_contract_lbl.text = "📜 %s %s (%d/%d)%s" % [String(cinfo.get("icon", "📜")), c_txt_s, mini(c_prog, c_tgt), c_tgt, done_tag]
				_contract_pill.visible = true
			else:
				_contract_pill.visible = false

	if _forge_prog_pill != null and _world.world_builder != null:
		var active_forge: ForgeStation = null
		for f in _world.world_builder.forges:
			if is_instance_valid(f) and f.is_forging and f.active_owner_team == _player.team_id:
				active_forge = f
				break
		if active_forge != null:
			var r_info: Dictionary = ForgeStation.CRAFT_RECIPES.get(active_forge.active_craft_type, {})
			var rem := maxf(0.0, active_forge.craft_duration - active_forge.craft_elapsed)
			_forge_prog_pill.visible = true
			var fp_nm: String = GameConfig.tr_keyed(String(r_info.get("name", "Forging")), String(r_info.get("thai", "กำลังหลอม")))
			_forge_prog_lbl.text = "🔥 %s • %.1fs" % [fp_nm, rem]
			_forge_prog_bar.value = clampf(active_forge.craft_elapsed / maxf(0.1, active_forge.craft_duration), 0.0, 1.0)
		else:
			_forge_prog_pill.visible = false

	if GameConfig.match_mode == "duo_coop" or GameConfig.solo_duo_partner:
		var partner: Combatant = _world.get_partner_combatant()
		if is_instance_valid(partner):
			_partner_panel.visible = true
			var dist_m := int(round(_player.global_position.distance_to(partner.global_position)))
			if partner.life_state == Combatant.LifeState.ELIMINATED:
				_partner_lbl.text = _l("Partner %s: Eliminated (Revive at Forge!)", "คู่หู %s: ถูกกำจัด (ชุบที่เตา!)") % partner.display_name
			elif partner.life_state == Combatant.LifeState.CHICKEN:
				_partner_lbl.text = _l("Partner %s: Chicken! (%.0fs • %dm)", "คู่หู %s: เป็นไก่! (%.0fs • %dm)") % [partner.display_name, partner.chicken_timer, dist_m]
			else:
				_partner_lbl.text = _l("Partner: %s (%dm) • ⚡%d%%", "คู่หู: %s (%dm) • ⚡%d%%") % [partner.display_name, dist_m, int(round(partner.overcharge))]
			_partner_arm.max_value = partner.max_armor
			_partner_arm.value = partner.armor
			_partner_hp.max_value = partner.max_hp
			_partner_hp.value = partner.hp
			if _partner_potion_lbl != null and "_duo_potion_toss_cd" in _world:
				var cd_left := float(_world._duo_potion_toss_cd)
				var harm_ready := (not ("_duo_harmony_cd" in _world)) or float(_world._duo_harmony_cd) <= 0.1
				if cd_left <= 0.1:
					_partner_potion_lbl.text = GameConfig.tr_keyed("🧪 Pot [{ping}]: Ready • 🤝 [{duo}] Duo", "🧪 ยา [{ping}]: พร้อม • 🤝 [{duo}] คู่หู") if harm_ready else GameConfig.tr_keyed("🧪 Emergency Pot [{ping}]: Ready!", "🧪 ยาฉุกเฉิน [{ping}]: พร้อมช่วย!")
					_partner_potion_lbl.add_theme_color_override("font_color", Color(0.56, 0.98, 0.72))
				else:
					_partner_potion_lbl.text = GameConfig.tr_keyed("🧪 Emergency Pot: %ds%s", "🧪 ยาฉุกเฉิน: %ds%s") % [int(ceil(cd_left)), GameConfig.tr_keyed(" • 🤝 [{duo}] Ready", " • 🤝 [{duo}] พร้อม") if harm_ready else ""]
					_partner_potion_lbl.add_theme_color_override("font_color", Color(1.0, 0.86, 0.44))
			if _partner_status_icons_lbl != null:
				var oc_pct_p: int = clampi(int(round(partner.overcharge)), 0, 100)
				var ult_txt: String = GameConfig.tr_keyed("⚡ULT Ready!", "⚡ULTพร้อม!") if oc_pct_p >= 100 else ("⚡%d%%" % oc_pct_p)
				var pot_cd_p: float = float(_world._duo_potion_toss_cd) if ("_duo_potion_toss_cd" in _world) else 0.0
				var pot_txt: String = GameConfig.tr_keyed("🧪Ready", "🧪พร้อม") if pot_cd_p <= 0.1 else ("🧪%ds" % int(ceil(pot_cd_p)))
				var partner_forging := false
				if _world.world_builder != null and "forges" in _world.world_builder:
					for fg_raw in _world.world_builder.forges:
						var fg := fg_raw as ForgeStation
						if is_instance_valid(fg) and fg.is_forging and fg.active_owner_id == partner.entity_id:
							partner_forging = true
							break
				var forge_txt: String = GameConfig.tr_keyed("🔥Forging!", "🔥กำลังหลอม!") if partner_forging else (GameConfig.tr_keyed("🔥Forge Ready(%d)", "🔥เตาพร้อม(%d)") % partner.shards if partner.shards >= 50 else ("🔥%d/50" % partner.shards))
				_partner_status_icons_lbl.text = "%s • %s • %s" % [ult_txt, pot_txt, forge_txt]
				_partner_status_icons_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.46) if (oc_pct_p >= 100 or partner_forging) else Color(0.86, 0.96, 0.98))

	if _leader_panel != null and _world != null and "combatants" in _world:
		if GameConfig.match_mode == "duel_1v1":
			_leader_panel.visible = false
			if _pause_leader_panel != null:
				_pause_leader_panel.visible = false
		else:
			var ranked: Array = []
			for c_raw in _world.combatants.values():
				var c := c_raw as Combatant
				if is_instance_valid(c) and c.kills > 0:
					ranked.append(c)
			ranked.sort_custom(func(a: Combatant, b: Combatant) -> bool:
				if a.kills != b.kills:
					return a.kills > b.kills
				return a.damage_dealt > b.damage_dealt
			)
			if ranked.is_empty():
				_leader_panel.visible = false
				if _pause_leader_panel != null:
					_pause_leader_panel.visible = false
			else:
				_leader_panel.visible = true
				if _pause_leader_panel != null:
					_pause_leader_panel.visible = true
				var crowns := ["👑", "🥈", "🥉"]
				for li in range(_leader_lbls.size()):
					var lbl := _leader_lbls[li]
					var plbl: Label = _pause_leader_lbls[li] if li < _pause_leader_lbls.size() else null
					if li < ranked.size():
						var rc: Combatant = ranked[li]
						var alive_mark := "" if rc.life_state != Combatant.LifeState.ELIMINATED else " ☠"
						var txt := "%s %s — %d Kills%s" % [crowns[li], rc.display_name, rc.kills, alive_mark]
						var is_me := (rc == _player)
						var col := Color(0.68, 0.94, 1.0) if is_me else (Color(1.0, 0.90, 0.44) if li == 0 else GhibliUI.CREAM_TEXT)
						lbl.text = txt
						lbl.add_theme_color_override("font_color", col)
						lbl.visible = true
						if plbl != null:
							plbl.text = txt
							plbl.add_theme_color_override("font_color", col)
							plbl.visible = true
					else:
						lbl.visible = false
						if plbl != null:
							plbl.visible = false

	if _map_status_lbl != null and _world != null:
		var is_en_ms: bool = (GameConfig.ui_language == "en")
		var cur_biome_txt := ""
		if is_instance_valid(_player):
			var cur_bid_s := TerrainMath.get_biome_id(_player.global_position.x, _player.global_position.z)
			if is_en_ms:
				var en_bnames := {"meadows": "🌿 Emerald Meadows", "alpine_snow": "❄️ Frostpeak Alpine", "sunstone_autumn": "🍁 Sunstone Valley", "desert_oasis": "🏜️ Oasis Bazaar", "ancient_forest": "🌲 Spirit Forest", "volcanic_caldera": "🌋 Calcifer Caldera"}
				cur_biome_txt = "  •  " + String(en_bnames.get(cur_bid_s, "🌿 Emerald Meadows"))
			else:
				cur_biome_txt = "  •  " + MapCartography.get_biome_label_thai(cur_bid_s)
		var map_mut_suf: String = ("  •  %s" % RealmModifierService.get_badge_text(GameConfig.active_realm_modifier, is_en_ms)) if RealmModifierService.is_custom(GameConfig.active_realm_modifier) else ""
		if GameConfig.match_pace == "explore":
			_map_status_lbl.text = (("🌿 Cozy Tour Free Roam%s • No Storm • [Space] Mid-Air Glider" % cur_biome_txt) if is_en_ms else ("🌿 โหมดชมเกาะอิสระ (Cozy Tour)%s • ปลอดวงหมอกบีบ • [Space] กลางอากาศกางเครื่องร่อน" % cur_biome_txt)) + map_mut_suf
		else:
			var active_drops := 0
			if "supply_drops" in _world:
				for ch in _world.supply_drops:
					if is_instance_valid(ch) and not ch.is_opened:
						active_drops += 1
			var drop_str := ""
			if GameConfig.match_mode == "duel_1v1":
				drop_str = ("⚡ DUEL OVERDRIVE ACTIVE!" if is_en_ms else "⚡ DUEL OVERDRIVE เปิดใช้งาน!") if ("is_duel_overdrive" in _world and _world.is_duel_overdrive) else ("⚔️ 1v1 Duel Round %d" % int(_world.duel_round))
			elif active_drops > 0:
				drop_str = ("⭐ Supply Drops Ready (%d)!" % active_drops) if is_en_ms else ("⭐ หีบ Supply Drop รอเก็บ (%d จุด)!" % active_drops)
			else:
				var ev_lbl: String = ""
				if "events_director" in _world and _world.events_director != null and "active_phase_event_label" in _world.events_director:
					ev_lbl = String(_world.events_director.active_phase_event_label)
				drop_str = ev_lbl if not ev_lbl.is_empty() else ("🎈 Phase 2: Supply Drop Airship" if is_en_ms else "🎈 เฟส 2: Supply Drop เรือเหาะเสบียง")
			var storm_str := (("🌀 Phase %d" % (int(_world.storm_zone.phase_idx) + 1)) if is_en_ms else ("🌀 หมอกเฟส %d" % (int(_world.storm_zone.phase_idx) + 1))) if _world.storm_zone != null else ("🌀 Storm Calm" if is_en_ms else "🌀 หมอกปกติ")
			_map_status_lbl.text = (("%s   •   %s%s   •   ✦ 5 Regional Shrines" % [drop_str, storm_str, cur_biome_txt]) if is_en_ms else ("%s   •   %s%s   •   ✦ ศาลเจ้าภูมิภาค 5 แห่ง" % [drop_str, storm_str, cur_biome_txt])) + map_mut_suf

	_minimap.queue_redraw()
	if _map_overlay != null and _map_overlay.visible:
		_refresh_map_biome_progress_card()
		if _full_map != null:
			_full_map.queue_redraw()


func toggle_quick_help() -> bool:
	if _first_match_guide_panel != null and _first_match_guide_panel.visible:
		_first_match_guide_dismissed = true
		_first_match_guide_panel.visible = false
	if _quick_help_panel != null:
		_refresh_dynamic_keybinds()
		_quick_help_panel.visible = not _quick_help_panel.visible
		if _quick_help_panel.visible:
			_hide_toast_banners(null)
			var qh_top: float = 66.0
			if _duel_scoreboard_panel != null and _duel_scoreboard_panel.visible:
				var ds_h: float = maxf(26.0, _duel_scoreboard_panel.get_combined_minimum_size().y)
				qh_top = maxf(qh_top, 64.0 + ds_h + 6.0)
			_quick_help_panel.offset_top = qh_top
			_quick_help_panel.offset_bottom = qh_top
		_layout_target_preview_panel()
		update_safe_zone_guide()
		return _quick_help_panel.visible
	return false


func is_map_open() -> bool:
	return _map_overlay != null and _map_overlay.visible


func set_stamp_book_open(open: bool) -> void:
	_map_c().set_stamp_book_open(open)


func is_stamp_book_open() -> bool:
	return _stamp_book_open and _stamp_book_panel != null and _stamp_book_panel.visible


func refresh_stamp_book() -> void:
	_map_c().refresh_stamp_book()


func set_map_open(open: bool) -> void:
	_map_c().set_map_open(open)


func is_emote_wheel_open() -> bool:
	return _emote_wheel != null and _emote_wheel.visible


func open_emote_wheel() -> void:
	if _emote_wheel == null:
		return
	if _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible):
		return
	close_ping_wheel()
	_emote_wheel.selected_index = 0
	_emote_wheel.visible = true
	_emote_wheel.queue_redraw()


func close_emote_wheel() -> void:
	if _emote_wheel != null:
		_emote_wheel.visible = false


func confirm_emote_wheel() -> String:
	if _emote_wheel == null:
		return "cheer"
	var eid := _emote_wheel.get_selected_emote_id()
	_emote_wheel.visible = false
	return eid


func is_ping_wheel_open() -> bool:
	return _ping_wheel != null and _ping_wheel.visible


func open_ping_wheel() -> void:
	if _ping_wheel == null:
		return
	if _photo_mode_hud or is_pause_open() or is_map_open() or (_result_overlay != null and _result_overlay.visible):
		return
	close_emote_wheel()
	_ping_wheel.selected_index = 1
	_ping_wheel.visible = true
	_ping_wheel.queue_redraw()


func close_ping_wheel() -> void:
	if _ping_wheel != null:
		_ping_wheel.visible = false


func confirm_ping_wheel() -> String:
	if _ping_wheel == null:
		return "move"
	var ptype := _ping_wheel.get_selected_ping_type()
	_ping_wheel.visible = false
	return ptype


func is_perf_hud_visible() -> bool:
	return _perf_hud_visible


func toggle_perf_hud() -> bool:
	_perf_hud_visible = not _perf_hud_visible
	_perf_hud_accum = 0.0
	if _perf_hud_check != null:
		_perf_hud_check.set_pressed_no_signal(_perf_hud_visible)
	if GameConfig.has_method("set_show_perf_hud"):
		GameConfig.call("set_show_perf_hud", _perf_hud_visible, true)
	elif "show_perf_hud" in GameConfig:
		GameConfig.set("show_perf_hud", _perf_hud_visible)
	if _perf_hud_panel != null:
		if _perf_hud_visible:
			_refresh_perf_hud()
		_perf_hud_panel.visible = _perf_hud_visible and (not _photo_mode_hud)
	return _perf_hud_visible


func _sync_pause_qol_controls() -> void:
	var xcfg: Dictionary = get_active_crosshair_config()
	var x_style: String = String(xcfg.get("style", "classic"))
	var x_col: Color = xcfg.get("color", CROSSHAIR_COLOR_MAP_FALLBACK["cream"])
	var raw_cid: Variant = GameConfig.get("crosshair_color_id")
	var cid: String = String(raw_cid).strip_edges().to_lower() if raw_cid != null else "cream"
	if not CROSSHAIR_COLOR_LABELS.has(cid):
		cid = "cream"
	if _pause_xhair_style_btn != null:
		_pause_xhair_style_btn.text = ("🎯 Reticle: %s" % x_style.capitalize()) if GameConfig.ui_language == "en" else String(CROSSHAIR_STYLE_LABELS.get(x_style, "🎯 เป้า: คลาสสิก"))
	if _pause_xhair_color_btn != null:
		_pause_xhair_color_btn.text = ("🎨 Color: %s" % cid.capitalize()) if GameConfig.ui_language == "en" else String(CROSSHAIR_COLOR_LABELS.get(cid, "🎨 สี: ครีม"))
		_pause_xhair_color_btn.add_theme_color_override("font_color", x_col.lightened(0.22))
	if _pause_fov_slider != null:
		var raw_fov: Variant = GameConfig.get("base_fov")
		var fov_v: float = clampf(float(raw_fov) if raw_fov != null else 72.0, 64.0, 88.0)
		_pause_fov_slider.set_value_no_signal(fov_v)
		if _pause_fov_val_lbl != null:
			_pause_fov_val_lbl.text = "%d°" % int(round(fov_v))
	if _pause_auto_pickup_check != null:
		var raw_ap: Variant = GameConfig.get("auto_pickup_enabled")
		_pause_auto_pickup_check.set_pressed_no_signal(bool(raw_ap) if raw_ap != null else true)
	if _pause_invert_y_check != null:
		var raw_iy: Variant = GameConfig.get("invert_y")
		_pause_invert_y_check.set_pressed_no_signal(bool(raw_iy) if raw_iy != null else false)
	if _perf_hud_check != null:
		_perf_hud_check.set_pressed_no_signal(_perf_hud_visible)


func _on_gameplay_settings_changed() -> void:
	var raw_ph: Variant = GameConfig.get("show_perf_hud")
	var ph_val: bool = bool(raw_ph) if raw_ph != null else _perf_hud_visible
	if _perf_hud_visible != ph_val:
		_perf_hud_visible = ph_val
		if _perf_hud_panel != null:
			if _perf_hud_visible:
				_refresh_perf_hud()
			_perf_hud_panel.visible = _perf_hud_visible and (not _photo_mode_hud)
	_sync_pause_qol_controls()
	_apply_core_ui_language()
	_apply_colorblind_vital_accents()
	_refresh_dynamic_keybinds()
	_res_c().refresh_gamepad_badge()
	if _ui_scale_slider != null and is_instance_valid(_ui_scale_slider):
		var upct := clampf(roundf(GameConfig.ui_scale * 100.0), 100.0, 125.0)
		if not is_equal_approx(_ui_scale_slider.value, upct):
			_ui_scale_slider.set_value_no_signal(upct)
		if _ui_scale_val_lbl != null:
			_ui_scale_val_lbl.text = "%d%%" % int(round(upct))
	_last_compass_sig = ""
	_last_crosshair_sig = ""
	_last_ability_sig = ""
	if _player != null:
		refresh_player_stats(_player)
	if _crosshair != null:
		_crosshair.queue_redraw()
	if _minimap != null:
		_minimap.queue_redraw()
	if _full_map != null:
		_full_map.queue_redraw()


func _apply_core_ui_language() -> void:
	_res_c().apply_core_ui_language()


func _apply_colorblind_vital_accents() -> void:
	_res_c().apply_colorblind_vital_accents()


func _refresh_pause_passive_and_shadow_labels() -> void:
	_res_c().refresh_pause_passive_and_shadow_labels()


func _refresh_perf_hud() -> void:
	if _perf_hud_lbl == null:
		return
	var fps_val: int = int(round(Engine.get_frames_per_second()))
	var culled_n: int = 0
	var active_fx: int = 0
	var total_fx: int = 0
	var active_omni: int = 0
	var total_omni: int = 0
	var tree_mm: int = 0
	var viaduct_mm: int = 0
	if _world != null and ("world_builder" in _world):
		var wb: Object = _world.get("world_builder") as Object
		if wb != null and is_instance_valid(wb) and wb.has_method("get_world_perf_stats"):
			var raw_ps: Variant = wb.call("get_world_perf_stats")
			if raw_ps is Dictionary:
				var ps: Dictionary = raw_ps as Dictionary
				culled_n = int(ps.get("culled_mesh_count", 0))
				active_fx = int(ps.get("active_particle_emitters", 0))
				total_fx = int(ps.get("total_particle_emitters", 0))
				active_omni = int(ps.get("active_omni_lights", 0))
				total_omni = int(ps.get("total_omni_lights", 0))
				tree_mm = int(ps.get("tree_multimesh_count", 0))
				viaduct_mm = int(ps.get("viaduct_multimesh_count", 0))
	var net_ping_txt: String = ""
	var is_net: bool = bool(NetworkManager.get("is_networked")) if ("is_networked" in NetworkManager) else false
	var rtt_prop: int = int(NetworkManager.get("last_rtt_ms")) if ("last_rtt_ms" in NetworkManager) else 0
	var rtt_info: int = 0
	if NetworkManager.has_method("get_connection_quality_info"):
		var raw_qi: Variant = NetworkManager.call("get_connection_quality_info")
		if raw_qi is Dictionary:
			rtt_info = int((raw_qi as Dictionary).get("rtt_ms", 0))
	var rtt_ms: int = maxi(rtt_prop, rtt_info)
	if is_net or rtt_ms > 0:
		net_ping_txt = " • 📶 %dms" % maxi(0, rtt_ms)
	_perf_hud_lbl.text = "⚡ %d FPS%s • 💡 %d/%d Lights\n🌿 Culled: %d • ✨ FX: %d/%d • 🌳 MM: %d+%d" % [fps_val, net_ping_txt, active_omni, total_omni, culled_n, active_fx, total_fx, tree_mm, viaduct_mm]


func _refresh_map_biome_progress_card() -> void:
	_map_c().refresh_map_biome_progress_card()


func is_pause_open() -> bool:
	return _pause_overlay.visible


func set_pause_open(open: bool) -> void:
	if open:
		close_emote_wheel()
		close_ping_wheel()
	_pause_overlay.visible = open
	if not open:
		_pause_listening_keybind_action = ""
	if open:
		_refresh_dynamic_keybinds()
		_sync_pause_qol_controls()
		_sync_pause_a11y_controls()
		_refresh_pause_passive_and_shadow_labels()
		if _sens_slider != null:
			var spct := clampf(roundf((GameConfig.mouse_sensitivity / GameConfig.DEFAULT_MOUSE_SENSITIVITY) * 100.0), 33.0, 250.0)
			_sens_slider.set_value_no_signal(spct)
			if _sens_val_lbl != null:
				_sens_val_lbl.text = "%d%% (%.2fx)" % [int(round(spct)), spct / 100.0]
		if _master_slider != null:
			_master_slider.set_value_no_signal(roundf(AudioManager.master_volume * 100.0))
			_master_val_lbl.text = "%d%%" % int(_master_slider.value)
		if _sfx_slider != null:
			_sfx_slider.set_value_no_signal(roundf(AudioManager.sfx_volume * 100.0))
			_sfx_val_lbl.text = "%d%%" % int(_sfx_slider.value)
		if _music_slider != null:
			_music_slider.set_value_no_signal(roundf(AudioManager.music_volume * 100.0))
			_music_val_lbl.text = "%d%%" % int(_music_slider.value)
		if _bloom_check != null:
			_bloom_check.set_pressed_no_signal(GameConfig.bloom_enabled)
		if _shadow_opt != null:
			for si in range(_shadow_opt.item_count):
				if String(_shadow_opt.get_item_metadata(si)) == GameConfig.shadow_quality:
					_shadow_opt.select(si)
					break
	update_safe_zone_guide()
	_update_partner_edge_indicator()
	_update_spectator_hud_panel()
	_update_practice_sandbox_panel()
	_update_duel_scoreboard_panel()
	if open:
		_res_c().focus_overlay_for_gamepad(_pause_overlay, _pause_resume_btn)


func _populate_victory_podium() -> void:
	_res_c().populate_victory_podium()


func trigger_podium_celebration() -> bool:
	return _res_c().trigger_podium_celebration()


static func compute_combat_grade(is_victory: bool, kills_count: int, damage_total: int, assists_count: int) -> String:
	var score := (45 if is_victory else 0) + kills_count * 16 + assists_count * 8 + int(damage_total / 120)
	if score >= 95:
		return "S+"
	elif score >= 70:
		return "S"
	elif score >= 42:
		return "A"
	return "B"


func show_match_result(is_victory: bool, winner_name: String, kills_count: int, damage_total: int = 0, elapsed_sec: float = 0.0, w_rarity: int = 0, assists_count: int = 0, duel_history: Array = [], mvp_badges: Array = [], match_progression: Dictionary = {}) -> void:
	_res_c().show_match_result(is_victory, winner_name, kills_count, damage_total, elapsed_sec, w_rarity, assists_count, duel_history, mvp_badges, match_progression)
	var pref_btn: Control = _result_again_btn if (_result_again_btn != null and not _result_again_btn.disabled) else _result_menu_btn
	_res_c().focus_overlay_for_gamepad(_result_overlay, pref_btn)

func set_lan_rematch_requested(requested: bool) -> void: _res_c().set_lan_rematch_requested(requested)
func show_lan_rematch_request(requester_name: String) -> void: _res_c().show_lan_rematch_request_banner(requester_name)
