extends Control

signal craft_requested(forge_node: ForgeStation, craft_type: String)
signal closed

const UI_ICON_DIR := "res://assets/ui/icons/"
const ITEM_CARD_SHADER := preload("res://assets/shaders/item_card.gdshader")
const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")
const HOTKEY_ORDER: Array[String] = [
	"weapon", "ability", "potions", "resurrect",
	"starforge_awaken",
	"scroll_flame", "scroll_river", "scroll_gale", "scroll_star"
]

var _forge: ForgeStation = null
var _player: Combatant = null
var _has_dead_partner: bool = false
var _opened_frame: int = -1
var active_forge_tab: String = "core"

var _title_lbl: Label
var _sub_hdr_lbl: Label
var _tier_badge_lbl: Label
var _tier_pill_style: StyleBoxFlat
var _shards_lbl: Label
var _progress_bar: ProgressBar
var _status_lbl: Label
var _quick_craft_btn: Button
var _close_btn: Button
var _tab_core_btn: Button
var _tab_scrolls_btn: Button
var _core_tab_box: VBoxContainer
var _scrolls_tab_box: VBoxContainer
var _scroll_harmony_summary_lbl: Label
var _sink_hdr_lbl: Label
var _disenchant_hint_lbl: Label
var _stoke_hint_lbl: Label
var _recipe_btns: Dictionary = {}
var _recipe_cards: Dictionary = {}


class ForgeSocketFrame extends Control:
	var accent_color: Color = Color(0.788, 0.592, 0.275)

	func _draw() -> void:
		var sz := size
		if sz.x < 8.0 or sz.y < 8.0:
			return
		# Carved walnut wood outer frame
		draw_rect(Rect2(Vector2.ZERO, sz), Color(0.369, 0.259, 0.176, 0.96), false, 2.2)
		# Aged brass inner bezel
		var brass := accent_color.lerp(Color(0.788, 0.592, 0.275), 0.55)
		draw_rect(Rect2(2.0, 2.0, sz.x - 4.0, sz.y - 4.0), brass, false, 1.8)
		var hi := brass.lightened(0.42)
		hi.a = 0.88
		draw_line(Vector2(2.0, 2.0), Vector2(sz.x - 2.0, 2.0), hi, 1.2)
		draw_line(Vector2(2.0, 2.0), Vector2(2.0, sz.y - 2.0), hi, 1.2)
		var sh := Color(0.165, 0.129, 0.106, 0.72)
		draw_line(Vector2(2.0, sz.y - 2.0), Vector2(sz.x - 2.0, sz.y - 2.0), sh, 1.4)
		draw_line(Vector2(sz.x - 2.0, 2.0), Vector2(sz.x - 2.0, sz.y - 2.0), sh, 1.4)
		# Corner brass clasps
		var arm := minf(8.0, minf(sz.x, sz.y) * 0.22)
		var c_col := Color(0.95, 0.84, 0.52, 0.92)
		draw_polyline(PackedVector2Array([Vector2(1.0, arm), Vector2(1.0, 1.0), Vector2(arm, 1.0)]), c_col, 2.0)
		draw_polyline(PackedVector2Array([Vector2(sz.x - arm, 1.0), Vector2(sz.x - 1.0, 1.0), Vector2(sz.x - 1.0, arm)]), c_col, 2.0)
		draw_polyline(PackedVector2Array([Vector2(1.0, sz.y - arm), Vector2(1.0, sz.y - 1.0), Vector2(arm, sz.y - 1.0)]), c_col, 2.0)
		draw_polyline(PackedVector2Array([Vector2(sz.x - arm, sz.y - 1.0), Vector2(sz.x - 1.0, sz.y - 1.0), Vector2(sz.x - 1.0, sz.y - arm)]), c_col, 2.0)


func _l(en: String, th: String) -> String:
	return th if GameConfig.ui_language == "th" else en


func _load_icon(icon_name: String) -> Texture2D:
	return ResourceLoader.load(UI_ICON_DIR + icon_name + ".png") as Texture2D


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	visible = false
	_build_ui()
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_apply_core_ui_language")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)
	_apply_core_ui_language()


func _exit_tree() -> void:
	if GameConfig != null and GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_apply_core_ui_language")
		if GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.disconnect("gameplay_settings_changed", cb)


func refresh_dynamic_keybinds() -> void:
	var k_int: String = GameConfig.get_action_key_label("interact")
	var k_dis: String = GameConfig.get_action_key_label("disenchant")
	var k_jmp: String = GameConfig.get_action_key_label("jump")
	var k_cf: String = GameConfig.get_action_key_label("deploy_campfire")
	if _sub_hdr_lbl != null and is_instance_valid(_sub_hdr_lbl):
		_sub_hdr_lbl.text = GameConfig.tr_ui("forge_sub_hdr").replace("[Space]", "[%s]" % k_jmp).replace("[E/ESC]", "[%s/ESC]" % k_int)
	if _sink_hdr_lbl != null and is_instance_valid(_sink_hdr_lbl):
		_sink_hdr_lbl.text = GameConfig.tr_ui("forge_sinks_hdr").replace("[B ค้าง]", "[Hold %s]" % k_cf).replace("[Hold B]", "[Hold %s]" % k_cf)
	if _disenchant_hint_lbl != null and is_instance_valid(_disenchant_hint_lbl):
		_disenchant_hint_lbl.text = GameConfig.tr_ui("forge_disenchant_hint").replace("[X]", "[%s]" % k_dis)
	if _stoke_hint_lbl != null and is_instance_valid(_stoke_hint_lbl):
		_stoke_hint_lbl.text = GameConfig.tr_ui("forge_stoke_hint").replace("[E]", "[%s]" % k_int)


func _apply_core_ui_language() -> void:
	refresh_dynamic_keybinds()
	if _tab_core_btn != null and is_instance_valid(_tab_core_btn):
		_tab_core_btn.text = GameConfig.tr_ui("forge_tab_core", "⚒️ Core Craft [1–5]")
	if _tab_scrolls_btn != null and is_instance_valid(_tab_scrolls_btn):
		var base_sc_init := GameConfig.tr_ui("forge_tab_scrolls", "📜 Spirit Scrolls [6–9]")
		if not base_sc_init.contains("[6"):
			base_sc_init += " [6–9]"
		_tab_scrolls_btn.text = base_sc_init
	if _close_btn != null and is_instance_valid(_close_btn):
		_close_btn.text = GameConfig.tr_ui("forge_close", "✕ ปิดเตาหลอม [Esc]")
	for rkey in ["weapon", "ability", "potions", "resurrect"]:
		if _recipe_cards.has(rkey):
			var ce: Dictionary = _recipe_cards[rkey] as Dictionary
			var nlbl: Label = ce.get("name_lbl") as Label
			var hk_i: int = HOTKEY_ORDER.find(rkey)
			var loc_t: String = GameConfig.tr_ui("forge_rec_%s_title" % rkey)
			if is_instance_valid(nlbl):
				nlbl.text = ("[%d] %s" % [hk_i + 1, loc_t]) if hk_i >= 0 else loc_t
			var rbl: Label = ce.get("rec_lbl") as Label
			if is_instance_valid(rbl):
				rbl.text = GameConfig.tr_ui("forge_recommended")
			if rkey == "potions":
				var dlbl: Label = ce.get("desc_lbl") as Label
				if is_instance_valid(dlbl):
					dlbl.text = GameConfig.tr_ui("forge_rec_potions_desc")
	for sp_map in [
		["rune_overclock", "forge_sink_overclock"],
		["storm_ward_elixir", "forge_sink_ward"],
		["scroll_ascension", "forge_sink_ascend"]
	]:
		var sk: String = String(sp_map[0])
		var pref: String = String(sp_map[1])
		if _recipe_cards.has(sk):
			var sce: Dictionary = _recipe_cards[sk] as Dictionary
			var snl: Label = sce.get("name_lbl") as Label
			var sdl: Label = sce.get("desc_lbl") as Label
			if is_instance_valid(snl):
				snl.text = GameConfig.tr_ui(pref + "_title")
			if is_instance_valid(sdl):
				sdl.text = GameConfig.tr_ui(pref + "_desc")
	if visible and _player != null:
		_refresh()


func _build_ui() -> void:
	var dim := ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.08, 0.07, 0.06, 0.62)
	add_child(dim)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)

	var panel := PanelContainer.new()
	panel.name = "ForgeModal"
	panel.custom_minimum_size = Vector2(752, 578)
	var style := GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 12, 18, 12, GhibliUI.PARCHMENT_BG, 3)
	style.shadow_size = 18
	panel.add_theme_stylebox_override("panel", style)
	center.add_child(panel)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 6)
	panel.add_child(vbox)

	# Header Bar: Forged Anvil Medallion + Title + Tier Badge + Golden Shard Purse
	var hdr_row := HBoxContainer.new()
	hdr_row.add_theme_constant_override("separation", 12)
	vbox.add_child(hdr_row)

	var anvil_wrap := Control.new()
	anvil_wrap.custom_minimum_size = Vector2(52, 52)
	hdr_row.add_child(anvil_wrap)
	var anvil_bg := ColorRect.new()
	anvil_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	anvil_bg.color = GhibliUI.TIMBER_DARK
	anvil_wrap.add_child(anvil_bg)
	var anvil_tex := TextureRect.new()
	anvil_tex.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	anvil_tex.offset_left = 3
	anvil_tex.offset_top = 3
	anvil_tex.offset_right = -3
	anvil_tex.offset_bottom = -3
	anvil_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	anvil_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	anvil_tex.texture = _load_icon("item_forge_anvil")
	anvil_wrap.add_child(anvil_tex)
	var anvil_fr := ForgeSocketFrame.new()
	anvil_fr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	anvil_fr.accent_color = GhibliUI.HONEY_GOLD
	anvil_wrap.add_child(anvil_fr)

	var title_box := VBoxContainer.new()
	title_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_box.add_theme_constant_override("separation", 2)
	hdr_row.add_child(title_box)

	var title_top := HBoxContainer.new()
	title_top.add_theme_constant_override("separation", 10)
	title_box.add_child(title_top)

	_title_lbl = Label.new()
	_title_lbl.text = "REALM FORGE"
	_title_lbl.add_theme_font_size_override("font_size", 24)
	_title_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	title_top.add_child(_title_lbl)

	var tier_pill := PanelContainer.new()
	_tier_pill_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 6, 1, 1, 10, 3)
	tier_pill.add_theme_stylebox_override("panel", _tier_pill_style)
	title_top.add_child(tier_pill)
	_tier_badge_lbl = Label.new()
	_tier_badge_lbl.text = "Gear: Common ★"
	_tier_badge_lbl.add_theme_font_size_override("font_size", 12)
	_tier_badge_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(_tier_badge_lbl, true, 2)
	tier_pill.add_child(_tier_badge_lbl)

	var sub_hdr := Label.new()
	_sub_hdr_lbl = sub_hdr
	sub_hdr.text = GameConfig.tr_ui("forge_sub_hdr")
	sub_hdr.add_theme_font_size_override("font_size", 12)
	sub_hdr.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	title_box.add_child(sub_hdr)

	var sh_pill := PanelContainer.new()
	sh_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.HONEY_GOLD, 10, 2, 2, 12, 8))
	hdr_row.add_child(sh_pill)
	var sh_h := HBoxContainer.new()
	sh_h.add_theme_constant_override("separation", 6)
	sh_pill.add_child(sh_h)
	var sh_ic := TextureRect.new()
	sh_ic.custom_minimum_size = Vector2(24, 24)
	sh_ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sh_ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	sh_ic.texture = _load_icon("item_shard")
	sh_h.add_child(sh_ic)
	_shards_lbl = Label.new()
	_shards_lbl.text = "0 Shards"
	_shards_lbl.add_theme_font_size_override("font_size", 18)
	_shards_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
	GhibliUI.apply_ink_shadow(_shards_lbl, true, 2)
	sh_h.add_child(_shards_lbl)

	# Round 76: Clean 2-Tab Forge Navigation Bar (Tab 1: Core Craft [1–5] | Tab 2: Spirit Scrolls [6–9] + ✨ Harmony Match)
	var tab_bar := HBoxContainer.new()
	tab_bar.name = "ForgeTabBar"
	tab_bar.add_theme_constant_override("separation", 10)
	vbox.add_child(tab_bar)

	_tab_core_btn = Button.new()
	_tab_core_btn.name = "ForgeTabCoreBtn"
	_tab_core_btn.text = "⚒️ Core Craft [1–5]"
	_tab_core_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tab_core_btn.custom_minimum_size = Vector2(0, 38)
	_tab_core_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(_tab_core_btn, "primary_gold", 8, 12, 6)
	_tab_core_btn.pressed.connect(func(): select_forge_tab("core", true))
	tab_bar.add_child(_tab_core_btn)

	_tab_scrolls_btn = Button.new()
	_tab_scrolls_btn.name = "ForgeTabScrollsBtn"
	_tab_scrolls_btn.text = "📜 Spirit Scrolls [6–9]"
	_tab_scrolls_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tab_scrolls_btn.custom_minimum_size = Vector2(0, 38)
	_tab_scrolls_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(_tab_scrolls_btn, "parchment", 8, 12, 6)
	_tab_scrolls_btn.pressed.connect(func(): select_forge_tab("scrolls", true))
	tab_bar.add_child(_tab_scrolls_btn)

	# TAB 1: Core Craft (2x2 Recipe Grid + Starforged Ascension)
	_core_tab_box = VBoxContainer.new()
	_core_tab_box.name = "ForgeCoreTabContainer"
	_core_tab_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_core_tab_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_core_tab_box.add_theme_constant_override("separation", 10)
	vbox.add_child(_core_tab_box)

	# 2x2 Craftsman's Illuminated Parchment Recipe Cards
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	_core_tab_box.add_child(grid)

	var is_en_init: bool = (GameConfig.ui_language == "en")
	var card_specs := {
		"weapon": {
			"accent": GhibliUI.HONEY_GOLD,
			"shimmer": 0.72,
			"icon": "weapon_warrior",
			"desc": _l("Forge your class weapon to Mythic tier (Mythic ★x4 • +36% DMG)", "หลอมอัปเกรดอาวุธประจำคลาสสู่ระดับตำนาน (Mythic ★x4 • +36% DMG)")
		},
		"ability": {
			"accent": GhibliUI.LAVENDER_DUSK,
			"shimmer": 0.55,
			"icon": "item_ability_scroll",
			"desc": I18nWorldStrings.forge_core_card_desc("ability", is_en_init)
		},
		"potions": {
			"accent": GhibliUI.SAGE_EMERALD,
			"shimmer": 0.32,
			"icon": "item_potion_hp",
			"desc": I18nWorldStrings.forge_core_card_desc("potions", is_en_init)
		},
		"resurrect": {
			"accent": GhibliUI.TERRACOTTA,
			"shimmer": 0.65,
			"icon": "item_revive_phoenix",
			"desc": I18nWorldStrings.forge_core_card_desc("resurrect", is_en_init)
		},
	}

	for rkey in ["weapon", "ability", "potions", "resurrect"]:
		var rec: Dictionary = ForgeStation.CRAFT_RECIPES[rkey]
		var spec: Dictionary = card_specs[rkey]
		var accent: Color = spec["accent"]

		var card := Control.new()
		card.custom_minimum_size = Vector2(318, 94)
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_child(card)

		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bmat := ShaderMaterial.new()
		bmat.shader = ITEM_CARD_SHADER
		bmat.set_shader_parameter("rarity_color", accent)
		bmat.set_shader_parameter("bg_dark", GhibliUI.PARCHMENT_CARD)
		bmat.set_shader_parameter("shimmer_strength", float(spec["shimmer"]))
		bg.material = bmat
		card.add_child(bg)

		var rim := PanelContainer.new()
		rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var rsb := StyleBoxFlat.new()
		rsb.bg_color = Color(0.0, 0.0, 0.0, 0.0)
		rsb.border_color = accent.darkened(0.15)
		rsb.set_border_width_all(2)
		rsb.set_corner_radius_all(10)
		rsb.set_content_margin_all(11)
		rim.add_theme_stylebox_override("panel", rsb)
		card.add_child(rim)

		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		rim.add_child(row)

		var icon_sock := Control.new()
		icon_sock.custom_minimum_size = Vector2(74, 74)
		icon_sock.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(icon_sock)
		var sock_bg := ColorRect.new()
		sock_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sock_bg.color = GhibliUI.TIMBER_DARK
		icon_sock.add_child(sock_bg)
		var icon_tex := TextureRect.new()
		icon_tex.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		icon_tex.offset_left = 4
		icon_tex.offset_top = 4
		icon_tex.offset_right = -4
		icon_tex.offset_bottom = -4
		icon_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		icon_tex.texture = _load_icon(String(spec["icon"]))
		icon_sock.add_child(icon_tex)
		var sframe := ForgeSocketFrame.new()
		sframe.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sframe.accent_color = accent
		icon_sock.add_child(sframe)

		var info := VBoxContainer.new()
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info.add_theme_constant_override("separation", 4)
		row.add_child(info)

		var name_lbl := Label.new()
		var hk_idx: int = HOTKEY_ORDER.find(rkey)
		name_lbl.text = ("[%d] %s" % [hk_idx + 1, String(rec["thai"])]) if hk_idx >= 0 else String(rec["thai"])
		name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		name_lbl.add_theme_font_size_override("font_size", 15)
		name_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		info.add_child(name_lbl)

		var desc_lbl := Label.new()
		desc_lbl.text = String(spec["desc"])
		desc_lbl.size_flags_vertical = Control.SIZE_EXPAND_FILL
		desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc_lbl.add_theme_font_size_override("font_size", 12)
		desc_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		info.add_child(desc_lbl)

		var foot := HBoxContainer.new()
		foot.add_theme_constant_override("separation", 6)
		info.add_child(foot)

		var time_lbl := Label.new()
		time_lbl.text = "⏱ %ds" % int(rec["time"])
		time_lbl.add_theme_font_size_override("font_size", 12)
		time_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
		foot.add_child(time_lbl)

		var rec_badge := PanelContainer.new()
		rec_badge.name = "RecBadge_%s" % rkey
		rec_badge.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.24, 0.16, 0.04, 0.96), Color(1.0, 0.88, 0.28), 5, 1, 1, 6, 1))
		rec_badge.visible = false
		foot.add_child(rec_badge)
		var rec_lbl := Label.new()
		rec_lbl.text = I18nWorldStrings.initial_hud_label("rec_badge", is_en_init)
		rec_lbl.add_theme_font_size_override("font_size", 12)
		rec_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.50))
		GhibliUI.apply_ink_shadow(rec_lbl, true, 2)
		rec_badge.add_child(rec_lbl)

		var spacer := Control.new()
		spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		foot.add_child(spacer)

		var cost_pill := PanelContainer.new()
		cost_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, accent, 6, 1, 1, 8, 2))
		foot.add_child(cost_pill)
		var cost_h := HBoxContainer.new()
		cost_h.add_theme_constant_override("separation", 4)
		cost_pill.add_child(cost_h)

		var cost_sh := TextureRect.new()
		cost_sh.custom_minimum_size = Vector2(15, 15)
		cost_sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		cost_sh.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		cost_sh.texture = _load_icon("item_shard")
		cost_h.add_child(cost_sh)

		var cost_lbl := Label.new()
		cost_lbl.text = "%d Shards" % int(rec["cost"])
		cost_lbl.add_theme_font_size_override("font_size", 13)
		cost_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
		GhibliUI.apply_ink_shadow(cost_lbl, true, 2)
		cost_h.add_child(cost_lbl)

		var btn := Button.new()
		btn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		btn.flat = true
		var hover_sb := StyleBoxFlat.new()
		hover_sb.bg_color = Color(0.85, 0.62, 0.20, 0.14)
		hover_sb.border_color = GhibliUI.HONEY_GOLD
		hover_sb.set_border_width_all(2)
		hover_sb.set_corner_radius_all(10)
		btn.add_theme_stylebox_override("hover", hover_sb)
		btn.pressed.connect(func(): _on_recipe_clicked(rkey))
		btn.mouse_entered.connect(func(): bmat.set_shader_parameter("hover_boost", 1.0))
		btn.mouse_exited.connect(func(): bmat.set_shader_parameter("hover_boost", 0.0))
		card.add_child(btn)

		_recipe_btns[rkey] = btn
		_recipe_cards[rkey] = {
			"card": card,
			"rim_sb": rsb,
			"accent": accent,
			"bg_mat": bmat,
			"base_shimmer": float(spec["shimmer"]),
			"icon_tex": icon_tex,
			"name_lbl": name_lbl,
			"desc_lbl": desc_lbl,
			"cost_lbl": cost_lbl,
			"time_lbl": time_lbl,
			"rec_badge": rec_badge,
			"rec_lbl": rec_lbl
		}

	# Round 60: Starforged Mythic Ascension Banner Card (requires Tier 4 Weapon + 110 Shards!)
	var sf_accent := Color(1.0, 0.86, 0.24)
	var sf_card := Control.new()
	sf_card.name = "StarforgeAwakenCard"
	sf_card.custom_minimum_size = Vector2(0, 62)
	sf_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_core_tab_box.add_child(sf_card)

	var sf_bg := ColorRect.new()
	sf_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sf_mat := ShaderMaterial.new()
	sf_mat.shader = ITEM_CARD_SHADER
	sf_mat.set_shader_parameter("rarity_color", sf_accent)
	sf_mat.set_shader_parameter("bg_dark", GhibliUI.PARCHMENT_CARD)
	sf_mat.set_shader_parameter("shimmer_strength", 0.86)
	sf_bg.material = sf_mat
	sf_card.add_child(sf_bg)

	var sf_rim := PanelContainer.new()
	sf_rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sf_rsb := StyleBoxFlat.new()
	sf_rsb.bg_color = Color(0.0, 0.0, 0.0, 0.0)
	sf_rsb.border_color = sf_accent
	sf_rsb.set_border_width_all(2)
	sf_rsb.set_corner_radius_all(10)
	sf_rsb.set_content_margin_all(8)
	sf_rim.add_theme_stylebox_override("panel", sf_rsb)
	sf_card.add_child(sf_rim)

	var sf_row := HBoxContainer.new()
	sf_row.add_theme_constant_override("separation", 10)
	sf_rim.add_child(sf_row)

	var sf_sock := Control.new()
	sf_sock.custom_minimum_size = Vector2(50, 50)
	sf_sock.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sf_row.add_child(sf_sock)
	var sf_sbg := ColorRect.new()
	sf_sbg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sf_sbg.color = GhibliUI.TIMBER_DARK
	sf_sock.add_child(sf_sbg)
	var sf_icon_tex := TextureRect.new()
	sf_icon_tex.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sf_icon_tex.offset_left = 3
	sf_icon_tex.offset_top = 3
	sf_icon_tex.offset_right = -3
	sf_icon_tex.offset_bottom = -3
	sf_icon_tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sf_icon_tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	sf_icon_tex.texture = _load_icon("item_forge_anvil")
	sf_sock.add_child(sf_icon_tex)
	var sf_frame := ForgeSocketFrame.new()
	sf_frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sf_frame.accent_color = sf_accent
	sf_sock.add_child(sf_frame)

	var sf_info := VBoxContainer.new()
	sf_info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sf_info.alignment = BoxContainer.ALIGNMENT_CENTER
	sf_info.add_theme_constant_override("separation", 2)
	sf_row.add_child(sf_info)

	var sf_title_lbl := Label.new()
	sf_title_lbl.name = "StarforgeAwakenTitleLabel"
	sf_title_lbl.text = I18nWorldStrings.initial_hud_label("sf_title", is_en_init)
	sf_title_lbl.add_theme_font_size_override("font_size", 14)
	sf_title_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sf_info.add_child(sf_title_lbl)

	var sf_desc_lbl := Label.new()
	sf_desc_lbl.name = "StarforgeAwakenDescLabel"
	sf_desc_lbl.text = I18nWorldStrings.initial_hud_label("sf_desc", is_en_init)
	sf_desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sf_desc_lbl.add_theme_font_size_override("font_size", 12)
	sf_desc_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	sf_info.add_child(sf_desc_lbl)

	var sf_right := VBoxContainer.new()
	sf_right.alignment = BoxContainer.ALIGNMENT_CENTER
	sf_right.add_theme_constant_override("separation", 2)
	sf_row.add_child(sf_right)

	var sf_cost_pill := PanelContainer.new()
	sf_cost_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, sf_accent, 6, 1, 1, 9, 3))
	sf_right.add_child(sf_cost_pill)
	var sf_cost_lbl := Label.new()
	sf_cost_lbl.name = "StarforgeAwakenStatusLabel"
	sf_cost_lbl.text = "110 Shards"
	sf_cost_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sf_cost_lbl.add_theme_font_size_override("font_size", 12)
	sf_cost_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.44))
	GhibliUI.apply_ink_shadow(sf_cost_lbl, true, 2)
	sf_cost_pill.add_child(sf_cost_lbl)

	var sf_time_lbl := Label.new()
	sf_time_lbl.text = "⏱ 9s"
	sf_time_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sf_time_lbl.add_theme_font_size_override("font_size", 12)
	sf_time_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	sf_right.add_child(sf_time_lbl)

	var sf_btn := Button.new()
	sf_btn.name = "StarforgeAwakenButton"
	sf_btn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sf_btn.flat = true
	var sf_hov := StyleBoxFlat.new()
	sf_hov.bg_color = Color(1.0, 0.86, 0.24, 0.18)
	sf_hov.border_color = Color(1.0, 0.94, 0.44)
	sf_hov.set_border_width_all(2)
	sf_hov.set_corner_radius_all(10)
	sf_btn.add_theme_stylebox_override("hover", sf_hov)
	sf_btn.pressed.connect(func(): _on_recipe_clicked("starforge_awaken"))
	sf_btn.mouse_entered.connect(func(): sf_mat.set_shader_parameter("hover_boost", 1.0))
	sf_btn.mouse_exited.connect(func(): sf_mat.set_shader_parameter("hover_boost", 0.0))
	sf_card.add_child(sf_btn)

	_recipe_btns["starforge_awaken"] = sf_btn
	_recipe_cards["starforge_awaken"] = {
		"card": sf_card,
		"rim_sb": sf_rsb,
		"accent": sf_accent,
		"bg_mat": sf_mat,
		"icon_tex": sf_icon_tex,
		"name_lbl": sf_title_lbl,
		"desc_lbl": sf_desc_lbl,
		"cost_lbl": sf_cost_lbl,
		"time_lbl": sf_time_lbl,
		"is_starforge": true
	}

	# TAB 2 (Round 76+81): Spacious 2x2 Spirit Enchantment Scrolls + Live ✨ Harmony Match + 3 Repeatable Endgame Shard Sinks!
	_scrolls_tab_box = VBoxContainer.new()
	_scrolls_tab_box.name = "ForgeScrollsTabContainer"
	_scrolls_tab_box.visible = false
	_scrolls_tab_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scrolls_tab_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scrolls_tab_box.add_theme_constant_override("separation", 8)
	vbox.add_child(_scrolls_tab_box)

	var sc_hdr := Label.new()
	sc_hdr.name = "SpiritScrollsHeaderLabel"
	var sc_t_std: float = GameConfig.get_forge_craft_time(5.0)
	var sc_ts_init: String = ("%ds" % int(round(sc_t_std))) if is_equal_approx(sc_t_std, round(sc_t_std)) else ("%.1fs" % sc_t_std)
	sc_hdr.text = GameConfig.tr_ui("forge_scrolls_hdr_fmt") % sc_ts_init
	sc_hdr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sc_hdr.add_theme_font_size_override("font_size", 13)
	sc_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_scrolls_tab_box.add_child(sc_hdr)

	var scroll_row := GridContainer.new()
	scroll_row.name = "SpiritScrollsRow"
	scroll_row.columns = 2
	scroll_row.add_theme_constant_override("h_separation", 12)
	scroll_row.add_theme_constant_override("v_separation", 8)
	_scrolls_tab_box.add_child(scroll_row)

	for sc_recipe in ["scroll_flame", "scroll_river", "scroll_gale", "scroll_star"]:
		var sc_rec: Dictionary = ForgeStation.CRAFT_RECIPES[sc_recipe]
		var sc_id: String = String(sc_rec["scroll_id"])
		var sdef: Dictionary = GameConfig.SPIRIT_SCROLLS[sc_id]
		var saccent: Color = sdef["color"]

		var sc_card := PanelContainer.new()
		sc_card.name = "ScrollCard_" + sc_id
		sc_card.custom_minimum_size = Vector2(318, 98)
		sc_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var sc_sb := StyleBoxFlat.new()
		sc_sb.bg_color = GhibliUI.PARCHMENT_CARD
		sc_sb.border_color = saccent.darkened(0.15)
		sc_sb.set_border_width_all(2)
		sc_sb.set_corner_radius_all(9)
		sc_sb.set_content_margin_all(10)
		sc_card.add_theme_stylebox_override("panel", sc_sb)
		scroll_row.add_child(sc_card)

		var sc_vb := VBoxContainer.new()
		sc_vb.add_theme_constant_override("separation", 4)
		sc_card.add_child(sc_vb)

		var sc_top := HBoxContainer.new()
		sc_top.add_theme_constant_override("separation", 6)
		sc_vb.add_child(sc_top)

		var sc_title := Label.new()
		var sc_hk: int = HOTKEY_ORDER.find(sc_recipe)
		var sc_base_label: String = ("[%d] %s %s" % [sc_hk + 1, String(sdef["icon"]), String(sdef["thai"])]) if sc_hk >= 0 else ("%s %s" % [String(sdef["icon"]), String(sdef["thai"])])
		sc_title.text = sc_base_label
		sc_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sc_title.clip_text = true
		sc_title.add_theme_font_size_override("font_size", 14)
		sc_title.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		sc_top.add_child(sc_title)

		var harm_badge := PanelContainer.new()
		harm_badge.name = "HarmonyMatchBadge_" + sc_id
		harm_badge.visible = false
		harm_badge.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.24, 0.16, 0.04, 0.96), Color(1.0, 0.88, 0.30), 6, 1, 1, 7, 2))
		sc_top.add_child(harm_badge)
		var harm_lbl := Label.new()
		harm_lbl.name = "HarmonyMatchLabel_" + sc_id
		harm_lbl.text = "✨ Harmony Match"
		harm_lbl.add_theme_font_size_override("font_size", 12)
		harm_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.54))
		GhibliUI.apply_ink_shadow(harm_lbl, true, 2)
		harm_badge.add_child(harm_lbl)

		var sc_desc := Label.new()
		sc_desc.text = String(sdef["short"])
		sc_desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		sc_desc.size_flags_vertical = Control.SIZE_EXPAND_FILL
		sc_desc.add_theme_font_size_override("font_size", 12)
		sc_desc.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		sc_vb.add_child(sc_desc)

		var sc_cost := Label.new()
		sc_cost.text = "💎 %d Shards • 5s" % int(sc_rec["cost"])
		sc_cost.add_theme_font_size_override("font_size", 12)
		sc_cost.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
		sc_vb.add_child(sc_cost)

		var sc_btn := Button.new()
		sc_btn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sc_btn.flat = true
		sc_btn.tooltip_text = String(sdef["desc"])
		var sc_hov := StyleBoxFlat.new()
		sc_hov.bg_color = Color(saccent.r, saccent.g, saccent.b, 0.16)
		sc_hov.border_color = saccent
		sc_hov.set_border_width_all(2)
		sc_hov.set_corner_radius_all(9)
		sc_btn.add_theme_stylebox_override("hover", sc_hov)
		sc_btn.pressed.connect(func(): _on_recipe_clicked(sc_recipe))
		sc_card.add_child(sc_btn)

		_recipe_btns[sc_recipe] = sc_btn
		_recipe_cards[sc_recipe] = {
			"card": sc_card,
			"rim_sb": sc_sb,
			"accent": saccent,
			"icon_tex": null,
			"name_lbl": sc_title,
			"base_title": sc_base_label,
			"desc_lbl": sc_desc,
			"cost_lbl": sc_cost,
			"harmony_badge": harm_badge,
			"harmony_lbl": harm_lbl,
			"scroll_id": sc_id
		}

	var harm_sum_card := PanelContainer.new()
	harm_sum_card.name = "ScrollHarmonySummaryCard"
	harm_sum_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 8, 10, 5, Color(0.985, 0.960, 0.890, 1.0), 1))
	_scrolls_tab_box.add_child(harm_sum_card)
	_scroll_harmony_summary_lbl = Label.new()
	_scroll_harmony_summary_lbl.name = "ScrollHarmonySummaryLabel"
	_scroll_harmony_summary_lbl.text = I18nWorldStrings.initial_hud_label("scroll_harmony_hint", is_en_init)
	_scroll_harmony_summary_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_scroll_harmony_summary_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_scroll_harmony_summary_lbl.add_theme_font_size_override("font_size", 12)
	_scroll_harmony_summary_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	harm_sum_card.add_child(_scroll_harmony_summary_lbl)

	# Round 79+81: 3 Repeatable Endgame Shard Sinks placed cleanly on Tab 2 matching tab title!
	var sink_hdr := Label.new()
	_sink_hdr_lbl = sink_hdr
	sink_hdr.name = "EndgameSinksHeader"
	sink_hdr.text = GameConfig.tr_ui("forge_sinks_hdr")
	sink_hdr.add_theme_font_size_override("font_size", 12)
	sink_hdr.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	_scrolls_tab_box.add_child(sink_hdr)

	var sink_row := HBoxContainer.new()
	sink_row.name = "EndgameSinksRow"
	sink_row.add_theme_constant_override("separation", 8)
	_scrolls_tab_box.add_child(sink_row)

	var sink_specs := [
		{
			"key": "rune_overclock",
			"title": "💠 รีโรล/โอเวอร์คล็อกรูน",
			"title_en": "💠 Rune Reroll / Overclock",
			"desc": "รีเซ็ต CD รูนทันที • เปลี่ยนรูนใหม่ • +20% พลังรูน",
			"desc_en": "Instant Rune CD reset • New Rune • +20% Power",
			"accent": Color(0.56, 0.72, 1.0)
		},
		{
			"key": "storm_ward_elixir",
			"title": "🛡️ น้ำยาต้านพายุ",
			"title_en": "🛡️ Storm Ward Elixir",
			"desc": "-40% ดาเมจพายุ 12 วิ • +200 โล่เสริม Overshield",
			"desc_en": "-40% Storm DMG for 12s • +200 Overshield",
			"accent": Color(0.32, 0.94, 0.96)
		},
		{
			"key": "scroll_ascension",
			"title": "✨ ยกระดับคัมภีร์",
			"title_en": "✨ Scroll Ascension",
			"desc": "+10% พลังคัมภีร์ & Harmony ต่อขั้น (สูงสุด Lv.3)",
			"desc_en": "+10% Scroll & Harmony power per rank (Max Lv.3)",
			"accent": Color(1.0, 0.80, 0.30)
		}
	]
	for sp_s in sink_specs:
		var skey: String = String(sp_s["key"])
		var srec: Dictionary = ForgeStation.CRAFT_RECIPES[skey]
		var sac: Color = sp_s["accent"]

		var scard := PanelContainer.new()
		scard.name = "EndgameSinkCard_" + skey
		scard.custom_minimum_size = Vector2(218, 70)
		scard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var s_rsb := StyleBoxFlat.new()
		s_rsb.bg_color = GhibliUI.PARCHMENT_CARD
		s_rsb.border_color = sac.darkened(0.10)
		s_rsb.set_border_width_all(2)
		s_rsb.set_corner_radius_all(8)
		s_rsb.set_content_margin_all(7)
		scard.add_theme_stylebox_override("panel", s_rsb)
		sink_row.add_child(scard)

		var svb := VBoxContainer.new()
		svb.add_theme_constant_override("separation", 2)
		scard.add_child(svb)

		var stop := HBoxContainer.new()
		stop.add_theme_constant_override("separation", 4)
		svb.add_child(stop)

		var stitle := Label.new()
		stitle.text = String(sp_s["title"])
		stitle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		stitle.clip_text = true
		stitle.add_theme_font_size_override("font_size", 12)
		stitle.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		stop.add_child(stitle)

		var scost := Label.new()
		scost.text = "%d💎" % int(srec["cost"])
		scost.add_theme_font_size_override("font_size", 12)
		scost.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
		stop.add_child(scost)

		var sdesc := Label.new()
		sdesc.text = String(sp_s["desc"])
		sdesc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		sdesc.add_theme_font_size_override("font_size", 12)
		sdesc.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		svb.add_child(sdesc)

		var sbtn := Button.new()
		sbtn.name = "EndgameSinkBtn_" + skey
		sbtn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		sbtn.flat = true
		var shov := StyleBoxFlat.new()
		shov.bg_color = Color(sac.r, sac.g, sac.b, 0.18)
		shov.border_color = sac
		shov.set_border_width_all(2)
		shov.set_corner_radius_all(8)
		sbtn.add_theme_stylebox_override("hover", shov)
		sbtn.pressed.connect(func(): _on_recipe_clicked(skey))
		scard.add_child(sbtn)

		_recipe_btns[skey] = sbtn
		_recipe_cards[skey] = {
			"card": scard,
			"rim_sb": s_rsb,
			"accent": sac,
			"name_lbl": stitle,
			"desc_lbl": sdesc,
			"cost_lbl": scost,
			"title_th": String(sp_s["title"]),
			"title_en": String(sp_s["title_en"]),
			"desc_th": String(sp_s["desc"]),
			"desc_en": String(sp_s["desc_en"]),
			"is_endgame_sink": true
		}

	var hint_bar := PanelContainer.new()
	hint_bar.name = "DisenchantHintBar"
	hint_bar.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 7, 10, 4, GhibliUI.VELLUM_ALT, 1))
	vbox.add_child(hint_bar)
	var hint_vb := VBoxContainer.new()
	hint_vb.add_theme_constant_override("separation", 2)
	hint_bar.add_child(hint_vb)
	var hint_lbl := Label.new()
	_disenchant_hint_lbl = hint_lbl
	hint_lbl.name = "DisenchantHintLabel"
	hint_lbl.text = GameConfig.tr_ui("forge_disenchant_hint")
	hint_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint_lbl.add_theme_font_size_override("font_size", 12)
	hint_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	hint_vb.add_child(hint_lbl)
	var stoke_tip_lbl := Label.new()
	_stoke_hint_lbl = stoke_tip_lbl
	stoke_tip_lbl.name = "StokeBellowsTipLabel"
	stoke_tip_lbl.text = GameConfig.tr_ui("forge_stoke_hint")
	stoke_tip_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stoke_tip_lbl.add_theme_font_size_override("font_size", 12)
	stoke_tip_lbl.add_theme_color_override("font_color", GhibliUI.TERRACOTTA.darkened(0.22))
	hint_vb.add_child(stoke_tip_lbl)

	_status_lbl = Label.new()
	_status_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_status_lbl.add_theme_font_size_override("font_size", 14)
	_status_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	vbox.add_child(_status_lbl)

	_progress_bar = GhibliUI.make_storybook_progress_bar(GhibliUI.HONEY_GOLD, 0, 18, false)
	_progress_bar.min_value = 0.0
	_progress_bar.max_value = 1.0
	_progress_bar.visible = false
	vbox.add_child(_progress_bar)

	var foot_row := HBoxContainer.new()
	foot_row.add_theme_constant_override("separation", 12)
	vbox.add_child(foot_row)

	_quick_craft_btn = Button.new()
	_quick_craft_btn.name = "QuickCraftButton"
	_quick_craft_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_quick_craft_btn.custom_minimum_size = Vector2(0, 44)
	_quick_craft_btn.text = I18nWorldStrings.initial_hud_label("quick_craft_btn", is_en_init)
	_quick_craft_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(_quick_craft_btn, "primary_gold", 8, 14, 8)
	_quick_craft_btn.pressed.connect(trigger_quick_craft)
	foot_row.add_child(_quick_craft_btn)

	_close_btn = Button.new()
	_close_btn.name = "ForgeCloseButton"
	_close_btn.custom_minimum_size = Vector2(190, 44)
	_close_btn.text = GameConfig.tr_ui("forge_close", "✕ ปิดเตาหลอม [Esc]")
	_close_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(_close_btn, "slate", 8, 12, 8)
	_close_btn.pressed.connect(close_forge)
	foot_row.add_child(_close_btn)


func select_forge_tab(tab_id: String, play_sfx: bool = true) -> void:
	var norm := "scrolls" if tab_id == "scrolls" else "core"
	var changed := (norm != active_forge_tab)
	active_forge_tab = norm
	if _core_tab_box != null:
		_core_tab_box.visible = (active_forge_tab == "core")
	if _scrolls_tab_box != null:
		_scrolls_tab_box.visible = (active_forge_tab == "scrolls")
	if _tab_core_btn != null:
		GhibliUI.apply_button_style(_tab_core_btn, "primary_gold" if active_forge_tab == "core" else "parchment", 8, 12, 6)
	if _tab_scrolls_btn != null:
		GhibliUI.apply_button_style(_tab_scrolls_btn, "primary_gold" if active_forge_tab == "scrolls" else "parchment", 8, 12, 6)
	if play_sfx and changed:
		AudioManager.play_sfx("forge_tab_flip", -5.5)


func open_forge(forge: ForgeStation, player: Combatant, has_dead_partner: bool) -> void:
	_forge = forge
	_player = player
	_has_dead_partner = has_dead_partner
	_opened_frame = Engine.get_process_frames()
	visible = true
	select_forge_tab("core", false)
	_refresh()
	if GameConfig.is_gamepad_active():
		GamepadUiNavigator.ensure_focus_in_container(self, _quick_craft_btn)


func close_forge() -> void:
	if not visible:
		return
	visible = false
	emit_signal("closed")


func _on_recipe_clicked(rkey: String) -> void:
	if _forge == null or _player == null or _forge.is_forging:
		return
	if not ForgeStation.CRAFT_RECIPES.has(rkey):
		return
	if _recipe_btns.has(rkey) and (_recipe_btns[rkey] as Button).disabled:
		return
	var cost := int(ForgeStation.CRAFT_RECIPES[rkey]["cost"])
	if _player.shards < cost:
		return
	if rkey == "starforge_awaken":
		var already_sf: bool = bool(_player.get("starforged_weapon")) if ("starforged_weapon" in _player) else false
		if _player.weapon_rarity < 3 or already_sf:
			return
	emit_signal("craft_requested", _forge, rkey)
	if "world_ref" in _player and _player.world_ref != null and "hud" in _player.world_ref and _player.world_ref.hud != null and _player.world_ref.hud.has_method("push_combat_popup"):
		_player.world_ref.hud.call("push_combat_popup", _l("🔥 Forging — Guard the Forge!", "🔥 กำลังหลอม — คุ้มกันเตาหลอมไว้!"), Color(1.0, 0.78, 0.30))
	close_forge()


func get_recommended_recipe() -> String:
	if _forge == null or _player == null or _forge.is_forging:
		return ""
	var order: Array[String] = []
	if (GameConfig.match_mode == "duo_coop" or GameConfig.solo_duo_partner) and _has_dead_partner:
		order.append("resurrect")
	if _player.weapon_rarity < 3:
		order.append("weapon")
	else:
		var already_sf_rec: bool = bool(_player.get("starforged_weapon")) if ("starforged_weapon" in _player) else false
		if not already_sf_rec and ForgeStation.CRAFT_RECIPES.has("starforge_awaken"):
			order.append("starforge_awaken")
	if _player.ability_rarity < 3:
		order.append("ability")
	if _player.active_scroll_id.is_empty():
		var rec_scroll := "scroll_flame"
		match _player.class_id:
			"warrior":
				rec_scroll = "scroll_river"
			"mage":
				rec_scroll = "scroll_star"
			"hunter":
				rec_scroll = "scroll_gale"
			_:
				rec_scroll = "scroll_flame"
		order.append(rec_scroll)
	order.append("potions")
	if _player.storm_ward_timer <= 0.1 and ForgeStation.CRAFT_RECIPES.has("storm_ward_elixir"):
		order.append("storm_ward_elixir")
	if _player.scroll_ascension_level < 3 and ForgeStation.CRAFT_RECIPES.has("scroll_ascension"):
		order.append("scroll_ascension")
	if ForgeStation.CRAFT_RECIPES.has("rune_overclock"):
		order.append("rune_overclock")
	if not ("weapon" in order):
		order.append("weapon")
	for rk in order:
		var cost := int(ForgeStation.CRAFT_RECIPES[rk]["cost"])
		if _player.shards >= cost:
			return rk
	return ""


func trigger_quick_craft() -> String:
	var rec_key := get_recommended_recipe()
	if rec_key.is_empty():
		return ""
	AudioManager.play_sfx("quick_craft", -3.5)
	_on_recipe_clicked(rec_key)
	return rec_key


func trigger_recipe_hotkey(slot_num: int) -> bool:
	if not visible or _forge == null or _player == null or _forge.is_forging:
		return false
	if slot_num < 1 or slot_num > HOTKEY_ORDER.size():
		return false
	var rkey: String = HOTKEY_ORDER[slot_num - 1]
	if not ForgeStation.CRAFT_RECIPES.has(rkey):
		return false
	_refresh()
	if _recipe_btns.has(rkey) and (_recipe_btns[rkey] as Button).disabled:
		return false
	var cost: int = int(ForgeStation.CRAFT_RECIPES[rkey]["cost"])
	if _player.shards < cost:
		return false
	if rkey == "starforge_awaken":
		var already_sf: bool = bool(_player.get("starforged_weapon")) if ("starforged_weapon" in _player) else false
		if _player.weapon_rarity < 3 or already_sf:
			return false
	AudioManager.play_sfx("forge_quick_hotkey", -3.0)
	_on_recipe_clicked(rkey)
	return true


func _process(_delta: float) -> void:
	if visible:
		_refresh()


func get_displayed_craft_time(base_time: float) -> float:
	var is_hz: bool = (is_instance_valid(_forge) and "is_hot_zone" in _forge and bool(_forge.get("is_hot_zone")))
	return ForgeStation.get_effective_craft_duration(base_time, _player, is_hz)


func _refresh() -> void:
	if _forge == null or _player == null:
		return
	_title_lbl.text = _forge.forge_name.to_upper()
	_shards_lbl.text = "%d Shards" % _player.shards

	var wr := clampi(_player.weapon_rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
	var ar := clampi(_player.ability_rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
	var is_sf_w: bool = bool(_player.get("starforged_weapon")) if ("starforged_weapon" in _player) else false
	var is_en: bool = (GameConfig.ui_language == "en")
	refresh_dynamic_keybinds()
	var w_name := String(GameConfig.RARITY_TIERS[wr]["name"])
	var rar_cb_col: Color = GhibliUI.get_rarity_color(wr)
	if _tier_pill_style != null:
		_tier_pill_style.border_color = Color(1.0, 0.90, 0.34) if is_sf_w else rar_cb_col
	if _tier_badge_lbl != null:
		if is_sf_w:
			_tier_badge_lbl.text = "Weapon: ★ STARFORGED %s  |  Skill Tier %d" % ["★".repeat(wr + 1), ar + 1]
			_tier_badge_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.46))
		else:
			_tier_badge_lbl.text = "Weapon: %s %s  |  Skill Tier %d" % [w_name, "★".repeat(wr + 1), ar + 1]
			_tier_badge_lbl.add_theme_color_override("font_color", rar_cb_col.lightened(0.32) if GameConfig.colorblind_mode != "normal" else GhibliUI.CREAM_TEXT)

	var forging := _forge.is_forging
	_progress_bar.visible = forging
	if forging:
		_progress_bar.value = _forge.get_progress()
		var rrec_act: Dictionary = ForgeStation.CRAFT_RECIPES.get(_forge.active_craft_type, {}) as Dictionary
		var rname: String = GameConfig.tr_ui("forge_rec_%s_title" % _forge.active_craft_type, String(rrec_act.get("thai", _forge.active_craft_type))) if is_en else String(rrec_act.get("thai", _forge.active_craft_type))
		_status_lbl.text = GameConfig.tr_ui("forge_status_forging_fmt") % [rname, _forge.get_progress() * 100.0]
		_status_lbl.add_theme_color_override("font_color", GhibliUI.TERRACOTTA.darkened(0.15))
	else:
		var k_jmp_idle: String = GameConfig.get_action_key_label("jump")
		var k_int_idle: String = GameConfig.get_action_key_label("interact")
		var idle_txt: String = GameConfig.tr_ui("forge_status_idle").replace("[Space]", "[%s]" % k_jmp_idle).replace("[E]", "[%s]" % k_int_idle)
		var ft_mult: float = GameConfig.get_realm_modifier_float("forge_time_mult", 1.0)
		if ft_mult < 0.99:
			idle_txt += "  •  %s" % (_l("🔥 Turbo Forge 2× Speed", "🔥 เตาหลอมสปีด 2×"))
			_status_lbl.add_theme_color_override("font_color", Color(0.76, 0.32, 0.08))
		else:
			_status_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		_status_lbl.text = idle_txt

	var rec_k := get_recommended_recipe()
	if _recipe_cards.has("weapon"):
		var w_entry: Dictionary = _recipe_cards["weapon"]
		(w_entry["icon_tex"] as TextureRect).texture = _load_icon("weapon_%s" % _player.get_weapon_class())
		var cdef := _player.get_weapon_def()
		var base_dmg := float(cdef.get("damage", 200.0))
		var cur_dmg := int(round(base_dmg * float(GameConfig.RARITY_TIERS[wr]["mult"]) * (Combatant.STARFORGED_DMG_MULT if is_sf_w else 1.0)))
		var leg_dmg := int(round(base_dmg * float(GameConfig.RARITY_TIERS[3]["mult"])))
		if wr >= 3:
			if is_sf_w:
				(w_entry["desc_lbl"] as Label).text = ("★ STARFORGED MAXED! (%d DMG • +6%% DMG & +6%% Fire Rate)" % cur_dmg) if is_en else ("★ STARFORGED สมบูรณ์แล้ว! (%d DMG • +6%% DMG & ยิงไว +6%%)" % cur_dmg)
			else:
				var sf_dmg := int(round(float(cur_dmg) * Combatant.STARFORGED_DMG_MULT))
				(w_entry["desc_lbl"] as Label).text = ("★ STARFORGED READY (+6%% DMG: %d → %d) • Max Tier 4! Ascend below" % [cur_dmg, sf_dmg]) if is_en else ("★ STARFORGED READY (+6%% DMG: %d → %d) • Tier 4 สูงสุด! ปลุกพลังดาราด้านล่าง" % [cur_dmg, sf_dmg])
		else:
			var pct_gain := int(round(((float(leg_dmg) / maxf(1.0, float(cur_dmg))) - 1.0) * 100.0))
			(w_entry["desc_lbl"] as Label).text = ("⚔️ DMG: %d → %d (+%d%%) • Tier %d → Tier 4 (★x4 • 80m Smoke)" % [cur_dmg, leg_dmg, pct_gain, wr + 1]) if is_en else ("⚔️ DMG: %d → %d (+%d%%) • Tier %d → Tier 4 (★x4 • เสาควัน 80m)" % [cur_dmg, leg_dmg, pct_gain, wr + 1])

	if _recipe_cards.has("ability"):
		var a_entry: Dictionary = _recipe_cards["ability"]
		var cdef_ab := _player.get_class_def()
		var m_cd_base := float((cdef_ab.get("move_ability", {}) as Dictionary).get("cooldown", 7.0))
		var c_cd_base := float((cdef_ab.get("combat_ability", {}) as Dictionary).get("cooldown", 6.0))
		var cur_m_cd := m_cd_base * (1.0 - 0.06 * float(ar))
		var cur_c_cd := c_cd_base * (1.0 - 0.07 * float(ar))
		var leg_m_cd := m_cd_base * (1.0 - 0.06 * 3.0)
		var leg_c_cd := c_cd_base * (1.0 - 0.07 * 3.0)
		var km_lbl: String = GameConfig.get_action_key_label("ability_movement")
		var kc_lbl: String = GameConfig.get_action_key_label("ability_combat")
		if ar >= 3:
			(a_entry["desc_lbl"] as Label).text = ("⏱️ CD: %.1fs / %.1fs • Max Tier 4 Skill Rune (-18%%/-21%% CD)" % [cur_m_cd, cur_c_cd]) if is_en else ("⏱️ CD: %.1fs / %.1fs • รูนสกิลตำนาน Tier 4 สูงสุด (-18%%/-21%% CD)" % [cur_m_cd, cur_c_cd])
		else:
			(a_entry["desc_lbl"] as Label).text = ("⏱️ CD: %.1fs→%.1fs (%s) • %.1fs→%.1fs (%s) • Tier %d → Tier 4" % [cur_m_cd, leg_m_cd, km_lbl, cur_c_cd, leg_c_cd, kc_lbl, ar + 1]) if is_en else ("⏱️ CD: %.1fs→%.1fs (%s) • %.1fs→%.1fs (%s) • Tier %d → Tier 4 (-18%%/-21%% CD)" % [cur_m_cd, leg_m_cd, km_lbl, cur_c_cd, leg_c_cd, kc_lbl, ar + 1])

	for rkey in _recipe_btns.keys():
		var btn: Button = _recipe_btns[rkey]
		var centry: Dictionary = _recipe_cards[rkey]
		var card: Control = centry["card"]
		var cost_lbl: Label = centry["cost_lbl"]
		var desc_lbl: Label = centry["desc_lbl"]
		var rim_sb: StyleBoxFlat = centry["rim_sb"]
		var accent: Color = centry["accent"]
		var is_rec: bool = (not rec_k.is_empty() and String(rkey) == rec_k and not forging)

		var rec_dict: Dictionary = ForgeStation.CRAFT_RECIPES.get(rkey, {"cost": 110, "time": 9.0, "thai": "ปลุกพลังอาวุธดารา ★ Starforged"})
		var cost := int(rec_dict.get("cost", 110))
		var base_rec_t := float(rec_dict.get("time", 9.0))
		var std_t := GameConfig.get_forge_craft_time(base_rec_t)
		var craft_t := get_displayed_craft_time(base_rec_t)
		var time_str := ("%ds" % int(round(craft_t))) if is_equal_approx(craft_t, round(craft_t)) else ("%.1fs" % craft_t)
		var is_boosted_t := (craft_t < std_t - 0.15)
		if centry.has("time_lbl") and centry["time_lbl"] != null:
			var t_lbl: Label = centry["time_lbl"] as Label
			t_lbl.text = ("⏱ %s ⚡" % time_str) if is_boosted_t else ("⏱ %s" % time_str)
			t_lbl.add_theme_color_override("font_color", Color(0.82, 0.36, 0.06) if is_boosted_t else GhibliUI.INK_MUTED)
		var can_afford := _player.shards >= cost
		if bool(centry.get("is_starforge", false)):
			var has_t4 := (_player.weapon_rarity >= 3)
			var recipe_exists := ForgeStation.CRAFT_RECIPES.has("starforge_awaken")
			var sf_can_craft := recipe_exists and has_t4 and (not is_sf_w) and can_afford and (not forging)
			btn.disabled = not sf_can_craft
			var sf_title: Label = centry.get("name_lbl", null) as Label
			if sf_title != null:
				var sf_base_t: String = GameConfig.tr_ui("forge_rec_starforge_title")
				sf_title.text = ("⭐ " + sf_base_t) if is_rec else sf_base_t
			rim_sb.set_border_width_all(3 if is_rec else 2)
			var sf_mat: ShaderMaterial = centry.get("bg_mat", null) as ShaderMaterial
			if centry.has("icon_tex") and centry["icon_tex"] != null:
				(centry["icon_tex"] as TextureRect).texture = _load_icon("weapon_%s" % _player.get_weapon_class())
			if is_sf_w:
				card.modulate.a = 0.94
				rim_sb.border_color = Color(1.0, 0.90, 0.34)
				desc_lbl.text = GameConfig.tr_ui("forge_rec_starforge_done_desc")
				cost_lbl.text = GameConfig.tr_ui("forge_rec_starforge_done")
				cost_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.48))
				if sf_mat != null:
					sf_mat.set_shader_parameter("shimmer_strength", 0.95)
			elif not has_t4:
				card.modulate.a = 0.56
				rim_sb.border_color = Color(0.55, 0.50, 0.44, 0.55)
				desc_lbl.text = GameConfig.tr_ui("forge_rec_starforge_need_desc")
				cost_lbl.text = GameConfig.tr_ui("forge_rec_starforge_need")
				cost_lbl.add_theme_color_override("font_color", Color(0.98, 0.78, 0.48))
				if sf_mat != null:
					sf_mat.set_shader_parameter("shimmer_strength", 0.16)
			elif sf_can_craft:
				card.modulate.a = 1.0
				rim_sb.border_color = Color(1.0, 0.90, 0.28)
				desc_lbl.text = GameConfig.tr_ui("forge_rec_starforge_ready")
				cost_lbl.text = "✨ %d Shards" % cost
				cost_lbl.add_theme_color_override("font_color", Color(1.0, 0.96, 0.52))
				if sf_mat != null:
					sf_mat.set_shader_parameter("shimmer_strength", 1.0 if is_rec else 0.94)
			else:
				card.modulate.a = 0.62
				rim_sb.border_color = Color(0.68, 0.56, 0.34, 0.72)
				desc_lbl.text = ("Ascend Tier 4 Weapon to ★ STARFORGED (+6%% DMG • +6%% Fire Rate • Need %d more Shards)" % maxi(0, cost - _player.shards)) if is_en else ("ปลุกพลังอาวุธตำนาน Tier 4 สู่ ★ STARFORGED (+6%% DMG • ยิงไว 6%% • ขาดอีก %d Shards)" % maxi(0, cost - _player.shards))
				cost_lbl.text = "%d Shards" % cost
				cost_lbl.add_theme_color_override("font_color", Color(0.98, 0.48, 0.42))
				if sf_mat != null:
					sf_mat.set_shader_parameter("shimmer_strength", 0.36)
			continue
		if bool(centry.get("is_endgame_sink", false)):
			var sk_title_lbl: Label = centry.get("name_lbl", null) as Label
			if sk_title_lbl != null:
				sk_title_lbl.text = String(centry.get("title_en" if is_en else "title_th", sk_title_lbl.text))
			desc_lbl.text = String(centry.get("desc_en" if is_en else "desc_th", desc_lbl.text))
			var sk_check: Dictionary = ForgeStation.can_actor_craft_recipe(String(rkey), _player)
			var sk_ok: bool = bool(sk_check.get("ok", false))
			btn.disabled = forging or (not can_afford) or (not sk_ok)
			card.modulate.a = 0.54 if btn.disabled else 1.0
			rim_sb.set_border_width_all(3 if is_rec else 2)
			rim_sb.border_color = Color(1.0, 0.90, 0.28) if is_rec else (accent if not btn.disabled else Color(0.55, 0.50, 0.44, 0.55))
			var sink_t_tag: String = ("%s ⚡" % time_str) if is_boosted_t else time_str
			if String(rkey) == "scroll_ascension":
				var sc_lv: int = int(_player.get("scroll_ascension_level")) if ("scroll_ascension_level" in _player) else 0
				cost_lbl.text = "MAX ★" if sc_lv >= 3 else ("Lv.%d→%d • %d💎" % [sc_lv, sc_lv + 1, cost])
			elif String(rkey) == "rune_overclock":
				var ro_st: int = int(_player.get("rune_overclock_stacks")) if ("rune_overclock_stacks" in _player) else 0
				if ro_st >= 3:
					cost_lbl.text = ("MAX +60%% • Reroll %d💎" % cost) if is_en else ("MAX +60%% • สุ่มใหม่ %d💎" % cost)
				else:
					cost_lbl.text = ("x%d • %d💎" % [ro_st, cost]) if ro_st > 0 else ("%d💎" % cost)
			else:
				cost_lbl.text = "%d💎 • %s" % [cost, sink_t_tag]
			cost_lbl.add_theme_color_override("font_color", Color(0.82, 0.36, 0.06) if (is_boosted_t and can_afford and String(rkey) == "storm_ward_elixir") else (GhibliUI.CARVED_WOOD if can_afford else Color(0.78, 0.24, 0.22)))
			continue
		var can_have_partner := (GameConfig.match_mode == "duo_coop" or GameConfig.solo_duo_partner)
		var need_res: bool = (String(rkey) == "resurrect" and (not can_have_partner or not _has_dead_partner))
		var is_max_weapon: bool = (String(rkey) == "weapon" and wr >= 3)
		var is_max_ability: bool = (String(rkey) == "ability" and ar >= 3)
		var is_cur_scroll: bool = centry.has("scroll_id") and String(centry["scroll_id"]) == _player.active_scroll_id
		btn.disabled = forging or (not can_afford) or need_res or is_cur_scroll or is_max_weapon or is_max_ability
		card.modulate.a = 0.52 if (btn.disabled and not forging and not is_cur_scroll) else 1.0
		rim_sb.set_border_width_all(3 if is_rec else 2)
		if is_rec:
			rim_sb.border_color = Color(1.0, 0.90, 0.28)
		else:
			rim_sb.border_color = accent if is_cur_scroll else (accent.darkened(0.10) if not btn.disabled else Color(0.55, 0.50, 0.44, 0.55))
		if centry.has("rec_badge") and centry["rec_badge"] != null:
			(centry["rec_badge"] as Control).visible = is_rec
		if centry.has("rec_lbl") and centry["rec_lbl"] != null:
			(centry["rec_lbl"] as Label).text = GameConfig.tr_ui("forge_recommended", "⭐ แนะนำ")
		if centry.has("bg_mat") and centry["bg_mat"] != null:
			var cmat: ShaderMaterial = centry["bg_mat"] as ShaderMaterial
			var b_shim: float = float(centry.get("base_shimmer", 0.5))
			cmat.set_shader_parameter("shimmer_strength", 0.96 if is_rec else (0.14 if btn.disabled else b_shim))
		if centry.has("scroll_id"):
			var sc_id_cur: String = String(centry["scroll_id"])
			var sdef_cur: Dictionary = GameConfig.SPIRIT_SCROLLS.get(sc_id_cur, {}) as Dictionary
			var sc_title_lbl: Label = centry.get("name_lbl", null) as Label
			var sc_hk_i: int = HOTKEY_ORDER.find(String(rkey))
			var sc_nm_loc: String = String(sdef_cur.get("name", sc_id_cur)) if is_en else String(sdef_cur.get("thai", sc_id_cur))
			var sc_base_t: String = ("[%d] %s %s" % [sc_hk_i + 1, String(sdef_cur.get("icon", "📜")), sc_nm_loc]) if sc_hk_i >= 0 else ("%s %s" % [String(sdef_cur.get("icon", "📜")), sc_nm_loc])
			if sc_title_lbl != null:
				sc_title_lbl.text = ("⭐ %s" % sc_base_t) if is_rec else sc_base_t
			var harm_id: String = GameConfig.resolve_build_harmony(_player.class_id, _player.rune_id, sc_id_cur)
			var has_harm: bool = not harm_id.is_empty()
			var h_badge: Control = centry.get("harmony_badge", null) as Control
			if h_badge != null:
				h_badge.visible = has_harm
			var sc_short_loc: String = String(sdef_cur.get("desc_en", sdef_cur.get("name", ""))) if is_en else String(sdef_cur.get("short", ""))
			if has_harm:
				var hdef: Dictionary = GameConfig.BUILD_HARMONIES.get(harm_id, {}) as Dictionary
				var h_title_loc: String = String(hdef.get("name", harm_id)) if is_en else String(hdef.get("thai", harm_id))
				var h_short_loc: String = String(hdef.get("desc_en", hdef.get("name", ""))) if is_en else String(hdef.get("short", ""))
				desc_lbl.text = "%s\n✨ Harmony: %s (%s)" % [sc_short_loc, h_title_loc, h_short_loc]
				if not is_rec and not btn.disabled:
					rim_sb.border_color = Color(1.0, 0.86, 0.28)
					rim_sb.set_border_width_all(3)
			else:
				desc_lbl.text = sc_short_loc
			if is_cur_scroll:
				cost_lbl.text = GameConfig.tr_ui("forge_equipped")
				cost_lbl.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.2))
			else:
				cost_lbl.text = ("%s • %d💎" % [GameConfig.tr_ui("forge_recommended"), cost]) if is_rec else ("💎 %d Shards • %s" % [cost, time_str])
				cost_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD if can_afford else Color(0.78, 0.24, 0.22))
		else:
			var core_name_lbl: Label = centry.get("name_lbl", null) as Label
			if core_name_lbl != null:
				var c_hk_i: int = HOTKEY_ORDER.find(String(rkey))
				var c_title_loc: String = GameConfig.tr_ui("forge_rec_%s_title" % String(rkey), String(rec_dict.get("thai", rkey))) if is_en else String(rec_dict.get("thai", rkey))
				core_name_lbl.text = ("[%d] %s" % [c_hk_i + 1, c_title_loc]) if c_hk_i >= 0 else c_title_loc
			if String(rkey) == "potions":
				desc_lbl.text = _l("Brew HP Potion x2 & Armor Potion x2 (Max 5 each • Auto-packed)", "ปรุงยา HP x2 และยาเกราะ x2 (พกสูงสุดอย่างละ 5 • เก็บเข้ากระเป๋าอัตโนมัติ)")
			if is_max_weapon or is_max_ability:
				cost_lbl.text = _l("MAX TIER 4", "สูงสุด Tier 4")
				cost_lbl.add_theme_color_override("font_color", Color(0.84, 0.80, 0.66))
			else:
				cost_lbl.text = "%d Shards" % cost
				cost_lbl.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44) if can_afford else Color(0.98, 0.48, 0.42))

		if rkey == "resurrect":
			if not can_have_partner:
				desc_lbl.text = GameConfig.tr_ui("forge_rec_resurrect_solo")
			elif _has_dead_partner:
				desc_lbl.text = GameConfig.tr_ui("forge_rec_resurrect_dead")
			else:
				desc_lbl.text = GameConfig.tr_ui("forge_rec_resurrect_alive")

	# Round 76+84: Live Harmony Match summary & Scrolls Tab badge count (Full EN/TH)
	var harm_matches: int = 0
	for sc_rk in ["scroll_flame", "scroll_river", "scroll_gale", "scroll_star"]:
		var sc_c: Dictionary = _recipe_cards.get(sc_rk, {}) as Dictionary
		var sc_id_m: String = String(sc_c.get("scroll_id", ""))
		if not sc_id_m.is_empty() and not GameConfig.resolve_build_harmony(_player.class_id, _player.rune_id, sc_id_m).is_empty():
			harm_matches += 1
	if _tab_core_btn != null:
		_tab_core_btn.text = GameConfig.tr_ui("forge_tab_core", "⚒️ หลอมหลัก [1–5]")
	var sc_hdr_live := _scrolls_tab_box.get_node_or_null("SpiritScrollsHeaderLabel") as Label if _scrolls_tab_box != null else null
	if sc_hdr_live != null:
		var sc_t_live: float = get_displayed_craft_time(5.0)
		var sc_ts: String = ("%ds" % int(round(sc_t_live))) if is_equal_approx(sc_t_live, round(sc_t_live)) else ("%.1fs" % sc_t_live)
		sc_hdr_live.text = GameConfig.tr_ui("forge_scrolls_hdr_fmt") % sc_ts
	if _tab_scrolls_btn != null:
		var base_sc := GameConfig.tr_ui("forge_tab_scrolls", "📜 Spirit Scrolls [6–9]")
		if not base_sc.contains("[6"):
			base_sc += " [6–9]"
		_tab_scrolls_btn.text = ("%s • ✨%d" % [base_sc, harm_matches]) if harm_matches > 0 else base_sc
	if _close_btn != null:
		_close_btn.text = GameConfig.tr_ui("forge_close", "✕ ปิดเตาหลอม [Esc]")
	if _scroll_harmony_summary_lbl != null:
		var cls_t: String = String(GameConfig.CLASSES.get(_player.class_id, {}).get("title", _player.class_id))
		var rune_t: String = GameConfig.tr_ui("forge_no_rune")
		if not _player.rune_id.is_empty() and GameConfig.RUNES.has(_player.rune_id):
			var rdef: Dictionary = GameConfig.RUNES[_player.rune_id]
			rune_t = "💠 %s" % (String(rdef.get("name", _player.rune_id)) if is_en else String(rdef.get("thai", _player.rune_id)))
		_scroll_harmony_summary_lbl.text = GameConfig.tr_ui("forge_harmony_summary_fmt") % [cls_t, rune_t, harm_matches]

	if _quick_craft_btn != null:
		if forging:
			_quick_craft_btn.disabled = true
			_quick_craft_btn.text = GameConfig.tr_ui("forge_quick_forging")
		elif rec_k.is_empty():
			_quick_craft_btn.disabled = true
			_quick_craft_btn.text = GameConfig.tr_ui("forge_quick_insufficient")
		else:
			_quick_craft_btn.disabled = false
			var r_info: Dictionary = ForgeStation.CRAFT_RECIPES[rec_k]
			var r_loc_nm: String = GameConfig.tr_ui("forge_rec_%s_title" % rec_k, String(r_info.get("thai", rec_k))) if is_en else String(r_info.get("thai", rec_k))
			if is_en and rec_k == "starforge_awaken":
				r_loc_nm = GameConfig.tr_ui("forge_rec_starforge_awaken_title", "Starforged Ascension")
			var k_sp_q: String = GameConfig.get_action_key_label("jump")
			_quick_craft_btn.text = (GameConfig.tr_ui("forge_quick_fmt") % [r_loc_nm, int(r_info["cost"])]).replace("[Space]", "[%s]" % k_sp_q)


func _unhandled_input(event: InputEvent) -> void:
	if not visible or Engine.get_process_frames() == _opened_frame:
		return
	if event is InputEventJoypadButton:
		var handled_gp := GamepadUiNavigator.handle_ui_gamepad_input(
			event,
			self,
			func(_step: int): select_forge_tab("scrolls" if active_forge_tab == "core" else "core", true),
			func(): close_forge()
		)
		if handled_gp:
			get_viewport().set_input_as_handled()
			return
	if event.is_action_pressed("pause") or event.is_action_pressed("interact"):
		close_forge()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("jump"):
		trigger_quick_craft()
		get_viewport().set_input_as_handled()
	elif event is InputEventKey:
		var kev: InputEventKey = event as InputEventKey
		if kev.pressed and not kev.echo:
			if kev.keycode == KEY_TAB:
				select_forge_tab("scrolls" if active_forge_tab == "core" else "core", true)
				get_viewport().set_input_as_handled()
				return
			var slot_n: int = 0
			if kev.keycode >= KEY_1 and kev.keycode <= KEY_9:
				slot_n = int(kev.keycode - KEY_1) + 1
			elif kev.keycode >= KEY_KP_1 and kev.keycode <= KEY_KP_9:
				slot_n = int(kev.keycode - KEY_KP_1) + 1
			if slot_n >= 1 and slot_n <= HOTKEY_ORDER.size():
				trigger_recipe_hotkey(slot_n)
				get_viewport().set_input_as_handled()
