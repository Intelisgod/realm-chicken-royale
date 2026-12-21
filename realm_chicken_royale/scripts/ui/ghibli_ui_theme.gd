extends RefCounted

# Shared Studio Ghibli Storybook UI Design System
# Warm Parchment, Carved Timber, Forest Slate, Aged Brass & Natural Watercolor Accents

const PARCHMENT_BG := Color(0.969, 0.937, 0.878, 0.96)       # #F7EFE0
const PARCHMENT_CARD := Color(0.980, 0.953, 0.902, 0.95)     # Warm illuminated card
const VELLUM_ALT := Color(0.929, 0.886, 0.800, 0.96)         # #EDE2CC
const VELLUM_DEEP := Color(0.865, 0.808, 0.706, 0.96)        # Pressed / inset vellum

const SLATE_HUD := Color(0.137, 0.180, 0.161, 0.88)          # #232E29 Forest Slate HUD
const TIMBER_DARK := Color(0.110, 0.145, 0.129, 0.94)        # #1C2521 Deep Timber
const TIMBER_WARM := Color(0.220, 0.165, 0.122, 0.92)        # Warm Walnut Timber

const BRASS := Color(0.788, 0.592, 0.275, 0.95)              # #C99746 Aged Brass
const BRASS_BRIGHT := Color(0.851, 0.620, 0.196, 1.0)        # #D99E32 Honey Gold
const CARVED_WOOD := Color(0.369, 0.259, 0.176, 0.95)        # #5E422D Carved Wood

const INK_ESPRESSO := Color(0.165, 0.129, 0.106, 1.0)        # #2A211B Espresso Ink
const INK_MUTED := Color(0.345, 0.278, 0.227, 1.0)           # Warm Sepia Ink
const CREAM_TEXT := Color(0.980, 0.953, 0.890, 1.0)          # #FAF3E3 Warm Cream
const OUTLINE_DARK := Color(0.106, 0.137, 0.122, 0.95)       # #1B231F Soft Forest Outline

const SAGE_EMERALD := Color(0.306, 0.549, 0.384, 1.0)        # #4E8C62
const SKY_CERULEAN := Color(0.294, 0.561, 0.722, 1.0)        # #4B8FB8
const TERRACOTTA := Color(0.788, 0.357, 0.282, 1.0)          # #C95B48
const HONEY_GOLD := Color(0.851, 0.620, 0.196, 1.0)          # #D99E32
const LAVENDER_DUSK := Color(0.482, 0.424, 0.659, 1.0)       # #7B6CA8

# Cartography Map Tokens
const MAP_SEA := Color(0.235, 0.427, 0.541, 0.96)            # Muted Storybook Cerulean
const MAP_SHORE := Color(0.910, 0.835, 0.655, 0.78)          # Warm Sand Rim
const MAP_MEADOW := Color(0.325, 0.533, 0.353, 0.97)         # Lush Sage Meadow
const MAP_ROAD := Color(0.761, 0.651, 0.475, 0.90)           # Warm Ochre Dirt Trail
const MAP_GRID := Color(0.165, 0.129, 0.106, 0.14)           # Subtle Sepia Ink Grid

const FONT_REGULAR_PATH := "res://assets/fonts/Prompt-Regular.ttf"
const FONT_SEMIBOLD_PATH := "res://assets/fonts/Prompt-SemiBold.ttf"
const SYSTEM_FONT_FALLBACKS := [
	"Prompt", "Leelawadee UI", "Sarabun", "Tahoma", "Segoe UI",
	"Segoe UI Emoji", "Segoe UI Symbol", "Noto Color Emoji"
]


static func _load_font_safe(res_path: String) -> Font:
	if ResourceLoader.exists(res_path):
		var loaded: Variant = ResourceLoader.load(res_path)
		if loaded is Font:
			return loaded as Font
	if FileAccess.file_exists(res_path):
		var ff := FontFile.new()
		if ff.load_dynamic_font(res_path) == OK:
			return ff
	return null


static func get_ui_font(bold: bool = false) -> Font:
	var primary: Font = _load_font_safe(FONT_SEMIBOLD_PATH if bold else FONT_REGULAR_PATH)
	if primary == null and bold:
		primary = _load_font_safe(FONT_REGULAR_PATH)
	var sys_fb := SystemFont.new()
	sys_fb.font_names = PackedStringArray(SYSTEM_FONT_FALLBACKS)
	sys_fb.font_weight = 600 if bold else 400
	if primary == null:
		return sys_fb
	var fv := FontVariation.new()
	fv.base_font = primary
	fv.spacing_bottom = 0
	fv.fallbacks = [sys_fb]
	return fv


static func build_app_theme() -> Theme:
	var th := Theme.new()
	th.set_meta(&"ghibli_ui_theme", true)
	var ui_font: Font = get_ui_font(false)
	if ui_font != null:
		th.default_font = ui_font
	th.set_constant("line_spacing", "Label", 0)
	th.set_constant("line_spacing", "RichTextLabel", 1)
	return th


static func apply_global_theme(target: Node = null) -> Theme:
	var ml: MainLoop = Engine.get_main_loop()
	var root_win: Window = (ml as SceneTree).root if (ml is SceneTree) else null
	var th: Theme = null
	if root_win != null and root_win.theme != null and root_win.theme.has_meta(&"ghibli_ui_theme"):
		th = root_win.theme
	else:
		th = build_app_theme()
		if root_win != null:
			root_win.theme = th
	if target is Control:
		(target as Control).theme = th
	elif target is Window:
		(target as Window).theme = th
	return th


static func apply_ink_shadow(lbl: Label, on_dark: bool = true, outline_sz: int = 3) -> void:
	if lbl == null:
		return
	if on_dark:
		lbl.add_theme_color_override("font_outline_color", OUTLINE_DARK)
		lbl.add_theme_constant_override("outline_size", outline_sz)
		lbl.add_theme_color_override("font_shadow_color", Color(0.06, 0.08, 0.07, 0.55))
		lbl.add_theme_constant_override("shadow_offset_x", 0)
		lbl.add_theme_constant_override("shadow_offset_y", 1)
	else:
		lbl.add_theme_color_override("font_outline_color", Color(0.98, 0.95, 0.89, 0.55))
		lbl.add_theme_constant_override("outline_size", mini(1, outline_sz))
		lbl.add_theme_color_override("font_shadow_color", Color(0.24, 0.18, 0.13, 0.18))
		lbl.add_theme_constant_override("shadow_offset_x", 0)
		lbl.add_theme_constant_override("shadow_offset_y", 1)


static func make_parchment_style(border_col: Color = CARVED_WOOD, corner: int = 12, pad_h: int = 16, pad_v: int = 14, bg_col: Color = PARCHMENT_BG, border_w: int = 2) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg_col
	sb.border_color = border_col
	sb.set_border_width_all(border_w)
	sb.set_corner_radius_all(corner)
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.12, 0.09, 0.07, 0.36)
	sb.shadow_size = 10
	sb.shadow_offset = Vector2(0, 3)
	return sb


static func make_slate_style(bg_col: Color = SLATE_HUD, border_col: Color = BRASS, corner: int = 9, border_left: int = 3, border_other: int = 1, pad_h: int = 12, pad_v: int = 8) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg_col
	sb.border_color = border_col
	sb.border_width_left = border_left
	sb.border_width_top = border_other
	sb.border_width_right = border_other
	sb.border_width_bottom = border_other
	sb.set_corner_radius_all(corner)
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	sb.shadow_color = Color(0.08, 0.09, 0.08, 0.34)
	sb.shadow_size = 6
	sb.shadow_offset = Vector2(0, 2)
	return sb


static func _get_runtime_ui_cache() -> Dictionary:
	var ml: MainLoop = Engine.get_main_loop()
	if ml is SceneTree:
		var cfg: Node = (ml as SceneTree).root.get_node_or_null("GameConfig")
		if cfg != null and ("runtime_material_cache" in cfg):
			return cfg.get("runtime_material_cache") as Dictionary
	return {}


static func apply_button_style(btn: Button, variant: String = "parchment", corner: int = 8, pad_h: int = 12, pad_v: int = 6) -> void:
	if btn == null:
		return
	var ui_cache: Dictionary = _get_runtime_ui_cache()
	var ckey := "ui_btn|%s|%d|%d|%d" % [variant, corner, pad_h, pad_v]
	var bundle: Array
	if ui_cache.has(ckey):
		bundle = ui_cache[ckey] as Array
	else:
		var bg := VELLUM_ALT
		var hov := PARCHMENT_CARD
		var prs := VELLUM_DEEP
		var dis := Color(0.76, 0.72, 0.65, 0.72)
		var bdr := CARVED_WOOD
		var fg := INK_ESPRESSO
		var fg_dis := INK_MUTED

		match variant:
			"primary_gold":
				bg = Color(0.78, 0.55, 0.16, 0.98)
				hov = Color(0.88, 0.65, 0.22, 1.0)
				prs = Color(0.64, 0.43, 0.12, 1.0)
				dis = Color(0.45, 0.38, 0.28, 0.65)
				bdr = Color(0.42, 0.27, 0.10, 1.0)
				fg = CREAM_TEXT
				fg_dis = Color(0.88, 0.84, 0.76, 0.75)
			"sage":
				bg = Color(0.24, 0.48, 0.33, 0.96)
				hov = Color(0.31, 0.58, 0.40, 1.0)
				prs = Color(0.18, 0.38, 0.25, 1.0)
				bdr = Color(0.14, 0.28, 0.19, 1.0)
				fg = CREAM_TEXT
			"cerulean":
				bg = Color(0.24, 0.48, 0.64, 0.96)
				hov = Color(0.31, 0.58, 0.75, 1.0)
				prs = Color(0.18, 0.37, 0.50, 1.0)
				bdr = Color(0.13, 0.27, 0.37, 1.0)
				fg = CREAM_TEXT
			"terracotta":
				bg = Color(0.70, 0.30, 0.23, 0.96)
				hov = Color(0.80, 0.38, 0.30, 1.0)
				prs = Color(0.56, 0.22, 0.17, 1.0)
				bdr = Color(0.40, 0.15, 0.11, 1.0)
				fg = CREAM_TEXT
			"slate":
				bg = SLATE_HUD
				hov = Color(0.19, 0.25, 0.22, 0.95)
				prs = TIMBER_DARK
				bdr = BRASS
				fg = CREAM_TEXT
			_:
				pass

		var sb_n := make_parchment_style(bdr, corner, pad_h, pad_v, bg, 2)
		sb_n.shadow_size = 3
		sb_n.shadow_offset = Vector2(0, 1)
		var sb_h := sb_n.duplicate() as StyleBoxFlat
		sb_h.bg_color = hov
		sb_h.border_color = BRASS_BRIGHT if variant in ["primary_gold", "slate"] else BRASS
		var sb_p := sb_n.duplicate() as StyleBoxFlat
		sb_p.bg_color = prs
		var sb_d := sb_n.duplicate() as StyleBoxFlat
		sb_d.bg_color = dis
		sb_d.border_color = Color(bdr.r, bdr.g, bdr.b, 0.45)

		var sb_f := sb_h.duplicate() as StyleBoxFlat
		sb_f.border_color = HONEY_GOLD
		sb_f.set_border_width_all(3)

		bundle = [sb_n, sb_h, sb_p, sb_f, sb_d, fg, fg_dis]
		if not ui_cache.is_empty() or (Engine.get_main_loop() is SceneTree and (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameConfig") != null):
			ui_cache[ckey] = bundle

	var b_fg: Color = bundle[5]
	var b_fg_dis: Color = bundle[6]
	btn.add_theme_stylebox_override("normal", bundle[0] as StyleBoxFlat)
	btn.add_theme_stylebox_override("hover", bundle[1] as StyleBoxFlat)
	btn.add_theme_stylebox_override("pressed", bundle[2] as StyleBoxFlat)
	btn.add_theme_stylebox_override("focus", bundle[3] as StyleBoxFlat)
	btn.add_theme_stylebox_override("disabled", bundle[4] as StyleBoxFlat)
	btn.add_theme_color_override("font_color", b_fg)
	btn.add_theme_color_override("font_hover_color", b_fg)
	btn.add_theme_color_override("font_pressed_color", b_fg)
	btn.add_theme_color_override("font_focus_color", b_fg)
	btn.add_theme_color_override("font_disabled_color", b_fg_dis)


static func apply_option_style(opt: OptionButton, dark_surface: bool = false) -> void:
	if opt == null:
		return
	var bg := TIMBER_DARK if dark_surface else VELLUM_ALT
	var hov := Color(0.18, 0.24, 0.21, 0.96) if dark_surface else PARCHMENT_CARD
	var bdr := BRASS if dark_surface else CARVED_WOOD
	var fg := CREAM_TEXT if dark_surface else INK_ESPRESSO

	var sb := make_parchment_style(bdr, 8, 10, 6, bg, 1)
	sb.shadow_size = 2
	var sb_h := sb.duplicate() as StyleBoxFlat
	sb_h.bg_color = hov
	sb_h.border_color = BRASS

	var sb_f := sb_h.duplicate() as StyleBoxFlat
	sb_f.border_color = HONEY_GOLD
	sb_f.set_border_width_all(3)

	opt.add_theme_stylebox_override("normal", sb)
	opt.add_theme_stylebox_override("hover", sb_h)
	opt.add_theme_stylebox_override("pressed", sb_h)
	opt.add_theme_stylebox_override("focus", sb_f)
	opt.add_theme_color_override("font_color", fg)
	opt.add_theme_color_override("font_hover_color", fg)
	opt.add_theme_color_override("font_pressed_color", fg)
	opt.add_theme_color_override("font_focus_color", fg)

	var pop := opt.get_popup()
	if pop != null:
		var pop_sb := make_parchment_style(BRASS, 8, 8, 6, PARCHMENT_BG, 2)
		var pop_hov := make_parchment_style(BRASS, 6, 8, 5, Color(0.86, 0.78, 0.62, 0.98), 1)
		pop_hov.shadow_size = 0
		pop.add_theme_stylebox_override("panel", pop_sb)
		pop.add_theme_stylebox_override("hover", pop_hov)
		pop.add_theme_color_override("font_color", INK_ESPRESSO)
		pop.add_theme_color_override("font_hover_color", INK_ESPRESSO)
		pop.add_theme_font_size_override("font_size", 13)


static func apply_line_edit_style(le: LineEdit, dark_surface: bool = false) -> void:
	if le == null:
		return
	var bg := TIMBER_DARK if dark_surface else PARCHMENT_CARD
	var bdr := BRASS if dark_surface else CARVED_WOOD
	var fg := CREAM_TEXT if dark_surface else INK_ESPRESSO
	var ph := Color(0.75, 0.72, 0.64, 0.70) if dark_surface else Color(0.45, 0.38, 0.32, 0.75)
	var sb := make_parchment_style(bdr, 8, 10, 6, bg, 1)
	sb.shadow_size = 1
	var sb_f := sb.duplicate() as StyleBoxFlat
	sb_f.border_color = HONEY_GOLD
	sb_f.set_border_width_all(2)
	le.add_theme_stylebox_override("normal", sb)
	le.add_theme_stylebox_override("focus", sb_f)
	le.add_theme_color_override("font_color", fg)
	le.add_theme_color_override("font_placeholder_color", ph)
	le.add_theme_color_override("caret_color", HONEY_GOLD if dark_surface else INK_ESPRESSO)


static func apply_spinbox_style(spin: SpinBox, dark_surface: bool = false) -> void:
	if spin == null:
		return
	var le := spin.get_line_edit()
	if le != null:
		apply_line_edit_style(le, dark_surface)
		le.alignment = HORIZONTAL_ALIGNMENT_CENTER
		le.add_theme_font_size_override("font_size", 13)
	var bg := TIMBER_DARK if dark_surface else VELLUM_ALT
	var hov := Color(0.18, 0.24, 0.21, 0.96) if dark_surface else PARCHMENT_CARD
	var prs := Color(0.12, 0.16, 0.14, 0.98) if dark_surface else VELLUM_DEEP
	var bdr := BRASS if dark_surface else CARVED_WOOD
	var sb_n := make_parchment_style(bdr, 5, 4, 2, bg, 1)
	sb_n.shadow_size = 0
	var sb_h := sb_n.duplicate() as StyleBoxFlat
	sb_h.bg_color = hov
	sb_h.border_color = BRASS
	var sb_p := sb_n.duplicate() as StyleBoxFlat
	sb_p.bg_color = prs
	for key in ["up_background", "down_background"]:
		spin.add_theme_stylebox_override(key, sb_n)
		spin.add_theme_stylebox_override(key + "_hovered", sb_h)
		spin.add_theme_stylebox_override(key + "_pressed", sb_p)
		spin.add_theme_stylebox_override(key + "_disabled", sb_n)
	var ic_col := CREAM_TEXT if dark_surface else INK_ESPRESSO
	for ckey in ["up_icon_modulate", "down_icon_modulate", "up_hover_icon_modulate", "down_hover_icon_modulate", "up_pressed_icon_modulate", "down_pressed_icon_modulate"]:
		spin.add_theme_color_override(ckey, ic_col)
	spin.add_theme_constant_override("field_and_buttons_separation", 3)


static func apply_check_style(cb: CheckButton, dark_surface: bool = false) -> void:
	if cb == null:
		return
	var fg := CREAM_TEXT if dark_surface else INK_ESPRESSO
	cb.add_theme_color_override("font_color", fg)
	cb.add_theme_color_override("font_hover_color", fg)
	cb.add_theme_color_override("font_pressed_color", fg)
	cb.add_theme_color_override("font_focus_color", fg)


static func apply_slider_style(sl: HSlider, dark_surface: bool = false) -> void:
	if sl == null:
		return
	var ui_cache: Dictionary = _get_runtime_ui_cache()
	var skey := "ui_sl|1" if dark_surface else "ui_sl|0"
	var pair: Array
	if ui_cache.has(skey):
		pair = ui_cache[skey] as Array
	else:
		var trk := StyleBoxFlat.new()
		trk.bg_color = Color(0.24, 0.28, 0.25, 0.90) if dark_surface else Color(0.78, 0.71, 0.59, 0.95)
		trk.set_corner_radius_all(4)
		trk.content_margin_top = 4
		trk.content_margin_bottom = 4
		var grab := StyleBoxFlat.new()
		grab.bg_color = HONEY_GOLD
		grab.set_corner_radius_all(4)
		pair = [trk, grab]
		if Engine.get_main_loop() is SceneTree and (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameConfig") != null:
			ui_cache[skey] = pair
	sl.add_theme_stylebox_override("slider", pair[0] as StyleBoxFlat)
	sl.add_theme_stylebox_override("grabber_area", pair[1] as StyleBoxFlat)
	sl.add_theme_stylebox_override("grabber_area_highlight", pair[1] as StyleBoxFlat)


static func make_storybook_progress_bar(fill_col: Color, width: int, height: int, dark_trough: bool = true) -> ProgressBar:
	var pb := ProgressBar.new()
	pb.custom_minimum_size = Vector2(width, height)
	pb.show_percentage = false
	var bg := StyleBoxFlat.new()
	bg.bg_color = TIMBER_DARK if dark_trough else VELLUM_DEEP
	bg.border_color = Color(CARVED_WOOD.r, CARVED_WOOD.g, CARVED_WOOD.b, 0.75)
	bg.set_border_width_all(1)
	bg.set_corner_radius_all(4)
	var fill := StyleBoxFlat.new()
	fill.bg_color = fill_col
	fill.set_corner_radius_all(3)
	pb.add_theme_stylebox_override("background", bg)
	pb.add_theme_stylebox_override("fill", fill)
	return pb


static func get_rarity_color(rarity_idx: int) -> Color:
	var ml: MainLoop = Engine.get_main_loop()
	if ml is SceneTree:
		var cfg: Node = (ml as SceneTree).root.get_node_or_null("GameConfig")
		if cfg != null and ("colorblind_mode" in cfg) and String(cfg.get("colorblind_mode")) != "normal" and cfg.has_method("get_rarity_color"):
			return cfg.call("get_rarity_color", rarity_idx) as Color
	match clampi(rarity_idx, 0, 3):
		0: return Color(0.54, 0.52, 0.48) # Warm Stone Pewter
		1: return SAGE_EMERALD            # Sage Emerald
		2: return LAVENDER_DUSK           # Lavender Dusk
		_: return HONEY_GOLD              # Honey Gold
