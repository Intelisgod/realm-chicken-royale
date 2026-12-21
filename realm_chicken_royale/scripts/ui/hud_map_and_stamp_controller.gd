class_name HudMapAndStampController
extends RefCounted

const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")

var hud: Control


func _init(hud_node: Control) -> void:
	hud = hud_node


func build_map_overlay(full_map_view: Control) -> void:
	var map_overlay := Control.new()
	map_overlay.name = "FullMapOverlay"
	map_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map_overlay.visible = false
	hud.add_child(map_overlay)
	hud._map_overlay = map_overlay

	var dim := ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.08, 0.07, 0.06, 0.60)
	map_overlay.add_child(dim)

	var cc := CenterContainer.new()
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	map_overlay.add_child(cc)

	var box := PanelContainer.new()
	box.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 12, 12, 8, GhibliUI.PARCHMENT_BG, 3))
	cc.add_child(box)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 5)
	box.add_child(vb)

	var hdr_row := HBoxContainer.new()
	hdr_row.add_theme_constant_override("separation", 8)
	vb.add_child(hdr_row)
	var hdr := Label.new()
	hud._map_hdr_lbl = hdr
	hdr.text = GameConfig.tr_ui("hud_map_hdr_fmt") % GameConfig.get_action_key_label("toggle_map")
	hdr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hdr.add_theme_font_size_override("font_size", 13)
	hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	hdr_row.add_child(hdr)

	var stamp_btn := Button.new()
	stamp_btn.name = "StampBookToggleButton"
	stamp_btn.text = GameConfig.tr_ui("stamp_book_btn_fmt") % GameConfig.get_explorer_stamp_count()
	stamp_btn.custom_minimum_size = Vector2(168, 28)
	stamp_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(stamp_btn, "primary_gold", 7, 8, 3)
	stamp_btn.pressed.connect(func():
		AudioManager.play_sfx("stamp_book_ink_press", -4.5)
		hud.set_stamp_book_open(not bool(hud._stamp_book_open))
	)
	hdr_row.add_child(stamp_btn)
	hud._stamp_book_toggle_btn = stamp_btn

	var body_h := HBoxContainer.new()
	body_h.add_theme_constant_override("separation", 10)
	vb.add_child(body_h)

	full_map_view.name = "FullMapView"
	full_map_view.clip_contents = true
	full_map_view.custom_minimum_size = Vector2(520, 520)
	full_map_view.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	full_map_view.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	full_map_view.mouse_filter = Control.MOUSE_FILTER_STOP
	body_h.add_child(full_map_view)
	hud._full_map = full_map_view

	# Cozy [M] Explorer Stamp Book (14 Mini-POIs Parchment Notebook Panel)
	var sb_panel := PanelContainer.new()
	sb_panel.name = "ExplorerStampBookPanel"
	sb_panel.custom_minimum_size = Vector2(520, 520)
	sb_panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	sb_panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sb_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 10, 12, 10, GhibliUI.VELLUM_ALT, 2))
	sb_panel.visible = false
	body_h.add_child(sb_panel)
	hud._stamp_book_panel = sb_panel

	var sb_vb := VBoxContainer.new()
	sb_vb.add_theme_constant_override("separation", 6)
	sb_panel.add_child(sb_vb)

	var sb_top := HBoxContainer.new()
	sb_top.add_theme_constant_override("separation", 8)
	sb_vb.add_child(sb_top)
	var sb_hdr := Label.new()
	sb_hdr.name = "StampBookHeaderLabel"
	sb_hdr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sb_hdr.add_theme_font_size_override("font_size", 14)
	sb_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sb_top.add_child(sb_hdr)
	hud._stamp_book_hdr_lbl = sb_hdr

	var sb_close := Button.new()
	sb_close.name = "StampBookCloseButton"
	sb_close.text = GameConfig.tr_ui("stamp_book_close")
	sb_close.custom_minimum_size = Vector2(128, 28)
	sb_close.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(sb_close, "parchment", 6, 8, 3)
	sb_close.pressed.connect(func(): hud.set_stamp_book_open(false))
	sb_top.add_child(sb_close)
	hud._stamp_book_close_btn = sb_close

	var sb_sub := Label.new()
	sb_sub.name = "StampBookSubLabel"
	sb_sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sb_sub.add_theme_font_size_override("font_size", 12)
	sb_sub.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	sb_vb.add_child(sb_sub)
	hud._stamp_book_sub_lbl = sb_sub

	var sb_grid := GridContainer.new()
	sb_grid.name = "ExplorerStampBookGrid"
	sb_grid.columns = 2
	sb_grid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	sb_grid.add_theme_constant_override("h_separation", 8)
	sb_grid.add_theme_constant_override("v_separation", 6)
	sb_vb.add_child(sb_grid)
	hud._stamp_book_grid = sb_grid
	refresh_stamp_book()

	# Right Tactical Sidebar: Layer Filter + Legend + 6-Biome Conquest Card + Live TOP 3 Leaderboard
	var side_vb := VBoxContainer.new()
	side_vb.name = "MapTacticalSidebar"
	side_vb.custom_minimum_size = Vector2(360, 0)
	side_vb.add_theme_constant_override("separation", 5)
	body_h.add_child(side_vb)

	var layer_card := PanelContainer.new()
	layer_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 9, 8, 6, GhibliUI.VELLUM_ALT, 1))
	side_vb.add_child(layer_card)
	var layer_vb := VBoxContainer.new()
	layer_vb.add_theme_constant_override("separation", 5)
	layer_card.add_child(layer_vb)
	var layer_hdr := Label.new()
	hud._map_layer_hdr_lbl = layer_hdr
	layer_hdr.text = GameConfig.tr_ui("hud_map_presets_hdr")
	layer_hdr.add_theme_font_size_override("font_size", 13)
	layer_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	layer_vb.add_child(layer_hdr)

	var preset_row := HBoxContainer.new()
	preset_row.name = "MapPresetButtonsRow"
	preset_row.add_theme_constant_override("separation", 4)
	layer_vb.add_child(preset_row)
	hud._map_preset_btns.clear()
	for pspec in [
		{"id": "combat_core", "label": "⚔️ Combat"},
		{"id": "bosses_shrines", "label": "🐉 Bosses"},
		{"id": "full_world", "label": "🌿 Full"}
	]:
		var pid: String = String(pspec["id"])
		var pbtn := Button.new()
		pbtn.name = "MapPresetBtn_%s" % pid
		pbtn.text = String(pspec["label"])
		pbtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		pbtn.custom_minimum_size = Vector2(0, 30)
		pbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(pbtn, "primary_gold" if pid == "combat_core" else "parchment", 7, 6, 4)
		pbtn.pressed.connect(func(): hud.set_full_map_preset(pid, true))
		preset_row.add_child(pbtn)
		hud._map_preset_btns[pid] = pbtn

	var sc_toggle := CheckBox.new()
	sc_toggle.name = "MapScenicLayerToggle"
	sc_toggle.visible = false
	sc_toggle.button_pressed = false
	sc_toggle.toggled.connect(func(on: bool):
		hud.set_full_map_preset("full_world" if on else "combat_core", false)
	)
	layer_vb.add_child(sc_toggle)
	hud._map_scenic_toggle = sc_toggle

	var sub_lbl := Label.new()
	sub_lbl.name = "MapPresetDescLabel"
	sub_lbl.text = GameConfig.tr_ui("hud_map_preset_combat")
	sub_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub_lbl.add_theme_font_size_override("font_size", 12)
	sub_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	layer_vb.add_child(sub_lbl)
	hud._map_layer_sub_lbl = sub_lbl

	var key_card := PanelContainer.new()
	key_card.name = "MapVisualLegendCard"
	key_card.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 2, 1, 8, 6))
	side_vb.add_child(key_card)
	var leg_grid := GridContainer.new()
	leg_grid.name = "MapVisualLegendGrid"
	leg_grid.columns = 2
	leg_grid.add_theme_constant_override("h_separation", 8)
	leg_grid.add_theme_constant_override("v_separation", 4)
	key_card.add_child(leg_grid)
	for lspec in [
		{"th": "◆ เตา Forge / 🔥 Hot-Zone", "en": "◆ Forge / 🔥 Hot-Zone", "col": Color(1.0, 0.88, 0.34)},
		{"th": "⭐ เสบียง / 🔮 พยากรณ์วง", "en": "⭐ Drops / 🔮 Forecast", "col": Color(0.86, 0.96, 1.0)},
		{"th": "🐉 บอส 5 ตัว / ✦ ศาลเจ้า", "en": "🐉 5 Bosses / ✦ Shrines", "col": Color(0.74, 0.98, 0.84)},
		{"th": "📍 หมุดทีม [{ping}] / 🤝 คู่หู", "en": "📍 Pings [{ping}] / 🤝 Partner", "col": Color(0.56, 0.92, 1.0)}
	]:
		var ll_item := Label.new()
		ll_item.text = GameConfig.tr_keyed(String(lspec["en"]), String(lspec["th"]))
		ll_item.set_meta("leg_th", String(lspec["th"]))
		ll_item.set_meta("leg_en", String(lspec["en"]))
		ll_item.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ll_item.add_theme_font_size_override("font_size", 12)
		ll_item.add_theme_color_override("font_color", lspec["col"] as Color)
		hud._apply_outline(ll_item, 2)
		leg_grid.add_child(ll_item)

	# 6-Biome Conquest & Live Match Combat Stats Card
	var bio_card := PanelContainer.new()
	bio_card.name = "MapBiomeProgressCard"
	var bio_style := GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 2, 1, 8, 4)
	bio_card.add_theme_stylebox_override("panel", bio_style)
	side_vb.add_child(bio_card)
	hud._map_biome_card = bio_card
	hud._map_biome_style = bio_style

	var bio_vb := VBoxContainer.new()
	bio_vb.add_theme_constant_override("separation", 3)
	bio_card.add_child(bio_vb)

	var bio_hdr := Label.new()
	bio_hdr.name = "MapBiomeProgressHeader"
	bio_hdr.text = GameConfig.tr_ui("hud_map_biome_fmt", "🧭 สำรวจ 6 ไบโอม (%d/6)") % 0
	bio_hdr.add_theme_font_size_override("font_size", 12)
	bio_hdr.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	hud._apply_outline(bio_hdr, 2)
	bio_vb.add_child(bio_hdr)
	hud._map_biome_hdr_lbl = bio_hdr

	var bio_grid := GridContainer.new()
	bio_grid.name = "MapBiomeGrid"
	bio_grid.columns = 3
	bio_grid.add_theme_constant_override("h_separation", 4)
	bio_grid.add_theme_constant_override("v_separation", 3)
	bio_vb.add_child(bio_grid)
	hud._map_biome_badges.clear()
	for spec in hud.MAP_BIOME_BADGE_SPECS:
		var bid: String = String(spec["id"])
		var b_pan := PanelContainer.new()
		b_pan.name = "BiomeBadge_%s" % bid
		b_pan.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var b_sty := GhibliUI.make_slate_style(Color(0.082, 0.108, 0.104, 0.90), Color(0.24, 0.29, 0.27, 0.78), 5, 1, 1, 4, 2)
		b_pan.add_theme_stylebox_override("panel", b_sty)
		bio_grid.add_child(b_pan)
		var b_lbl := Label.new()
		b_lbl.name = "BiomeBadgeLabel_%s" % bid
		b_lbl.text = I18nWorldStrings.biome_tp_label(bid, GameConfig.ui_language == "en")
		b_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b_lbl.add_theme_font_size_override("font_size", 12)
		b_lbl.add_theme_color_override("font_color", Color(0.56, 0.62, 0.60, 0.88))
		hud._apply_outline(b_lbl, 2)
		b_pan.add_child(b_lbl)
		hud._map_biome_badges[bid] = {"panel": b_pan, "style": b_sty, "label": b_lbl}

	var bio_stats := Label.new()
	bio_stats.name = "MapBiomeStatsLabel"
	bio_stats.text = GameConfig.tr_keyed("✨ Elem 0 • ⚡ Dodge 0 • 🛡️ Break 0 • 🐴 0m", "✨ ธาตุ 0 • ⚡ หลบ 0 • 🛡️ เจาะ 0 • 🐴 0m")
	bio_stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	bio_stats.add_theme_font_size_override("font_size", 12)
	bio_stats.add_theme_color_override("font_color", Color(0.86, 0.96, 0.94))
	hud._apply_outline(bio_stats, 2)
	bio_vb.add_child(bio_stats)
	hud._map_biome_stats_lbl = bio_stats

	var leader_panel := PanelContainer.new()
	leader_panel.name = "LiveLeaderboardPanel"
	leader_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 8, 2, 1, 8, 4))
	leader_panel.visible = false
	side_vb.add_child(leader_panel)
	hud._leader_panel = leader_panel
	var lb_vb := VBoxContainer.new()
	lb_vb.add_theme_constant_override("separation", 1)
	leader_panel.add_child(lb_vb)
	var lb_hdr := Label.new()
	hud._leader_hdr_lbl = lb_hdr
	lb_hdr.text = GameConfig.tr_ui("hud_top3_hdr")
	lb_hdr.add_theme_font_size_override("font_size", 12)
	lb_hdr.add_theme_color_override("font_color", Color(1.0, 0.90, 0.44))
	hud._apply_outline(lb_hdr, 2)
	lb_vb.add_child(lb_hdr)
	hud._leader_lbls.clear()
	for _li in range(3):
		var ll := Label.new()
		ll.text = ""
		ll.add_theme_font_size_override("font_size", 12)
		hud._apply_outline(ll, 2)
		lb_vb.add_child(ll)
		hud._leader_lbls.append(ll)

	var map_foot := PanelContainer.new()
	map_foot.name = "MapLegendFooter"
	map_foot.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 2, 1, 10, 4))
	vb.add_child(map_foot)
	var foot_vb := VBoxContainer.new()
	foot_vb.add_theme_constant_override("separation", 1)
	map_foot.add_child(foot_vb)

	var status_lbl := Label.new()
	status_lbl.name = "MapStatusLabel"
	status_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status_lbl.add_theme_font_size_override("font_size", 12)
	status_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	hud._apply_outline(status_lbl, 2)
	status_lbl.text = GameConfig.tr_keyed("⏳ Next Supply Drop: 42s  •  🌀 Storm Phase 1  •  ✦ 5 Regional Shrines Ready", "⏳ Supply Drop ถัดไป: 42s  •  🌀 หมอกเฟส 1  •  ✦ ศาลเจ้าภูมิภาค 5 แห่งพร้อมชิงพร")
	foot_vb.add_child(status_lbl)
	hud._map_status_lbl = status_lbl

	var legend_lbl := Label.new()
	hud._map_legend_foot_lbl = legend_lbl
	legend_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	legend_lbl.add_theme_font_size_override("font_size", 12)
	legend_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	legend_lbl.text = GameConfig.tr_ui("hud_map_legend_foot")
	foot_vb.add_child(legend_lbl)
	refresh_map_biome_progress_card()


func set_full_map_preset(preset_id: String, play_sfx: bool = true) -> void:
	var clean_p := preset_id.strip_edges().to_lower()
	if not (clean_p in ["combat_core", "bosses_shrines", "full_world"]):
		clean_p = "combat_core"
	if hud._full_map != null and hud._full_map.has_method("set_map_layer_preset"):
		hud._full_map.call("set_map_layer_preset", clean_p)
	if hud._map_scenic_toggle != null:
		hud._map_scenic_toggle.set_pressed_no_signal(clean_p == "full_world")
	for pid in hud._map_preset_btns.keys():
		var b := hud._map_preset_btns[pid] as Button
		if is_instance_valid(b):
			GhibliUI.apply_button_style(b, "primary_gold" if String(pid) == clean_p else "parchment", 7, 6, 4)
	if hud._map_layer_sub_lbl != null:
		match clean_p:
			"combat_core":
				hud._map_layer_sub_lbl.text = GameConfig.tr_ui("hud_map_preset_combat")
			"bosses_shrines":
				hud._map_layer_sub_lbl.text = GameConfig.tr_ui("hud_map_preset_bosses")
			"full_world":
				hud._map_layer_sub_lbl.text = GameConfig.tr_ui("hud_map_preset_full")
	if play_sfx:
		AudioManager.play_sfx("map_preset_switch", -5.5)


func set_stamp_book_open(open: bool) -> void:
	hud._stamp_book_open = open
	if hud._stamp_book_panel != null and is_instance_valid(hud._stamp_book_panel):
		hud._stamp_book_panel.visible = open
	if hud._full_map != null and is_instance_valid(hud._full_map):
		hud._full_map.visible = not open
	if open:
		refresh_stamp_book()


func refresh_stamp_book() -> void:
	var cnt: int = GameConfig.get_explorer_stamp_count()
	var total: int = GameConfig.EXPLORER_STAMP_BOOK_POIS.size()
	var is_en: bool = (GameConfig.ui_language == "en")
	if hud._stamp_book_toggle_btn != null and is_instance_valid(hud._stamp_book_toggle_btn):
		hud._stamp_book_toggle_btn.text = GameConfig.tr_ui("stamp_book_btn_fmt") % cnt
	if hud._stamp_book_hdr_lbl != null and is_instance_valid(hud._stamp_book_hdr_lbl):
		hud._stamp_book_hdr_lbl.text = GameConfig.tr_ui("stamp_book_hdr_fmt") % cnt
	if hud._stamp_book_sub_lbl != null and is_instance_valid(hud._stamp_book_sub_lbl):
		hud._stamp_book_sub_lbl.text = GameConfig.tr_ui("stamp_book_sub_done" if cnt >= total else "stamp_book_sub_open")
	if hud._stamp_book_close_btn != null and is_instance_valid(hud._stamp_book_close_btn):
		hud._stamp_book_close_btn.text = GameConfig.tr_ui("stamp_book_close")
	var grid: GridContainer = hud._stamp_book_grid as GridContainer
	if grid == null or not is_instance_valid(grid):
		return
	var sb_on: StyleBoxFlat = null
	var sb_off: StyleBoxFlat = null
	if GameConfig != null:
		sb_on = GameConfig.runtime_material_cache.get("ui_stamp_card|1", null) as StyleBoxFlat
		sb_off = GameConfig.runtime_material_cache.get("ui_stamp_card|0", null) as StyleBoxFlat
	if sb_on == null:
		sb_on = GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 7, 8, 5, Color(0.992, 0.962, 0.858, 0.99), 2)
		if GameConfig != null:
			GameConfig.runtime_material_cache["ui_stamp_card|1"] = sb_on
	if sb_off == null:
		sb_off = GhibliUI.make_parchment_style(GhibliUI.BRASS.darkened(0.15), 7, 8, 5, Color(0.935, 0.905, 0.835, 0.88), 1)
		if GameConfig != null:
			GameConfig.runtime_material_cache["ui_stamp_card|0"] = sb_off
	var reuse_ok: bool = (grid.get_child_count() == total)
	if not reuse_ok:
		for ch in grid.get_children():
			grid.remove_child(ch)
			ch.queue_free()
	for ei in range(total):
		var entry: Dictionary = GameConfig.EXPLORER_STAMP_BOOK_POIS[ei]
		var pid: String = String(entry["id"])
		var stamped: bool = GameConfig.has_explorer_stamp(pid)
		var card: PanelContainer = null
		var seal_lbl: Label = null
		var t_lbl: Label = null
		var b_lbl: Label = null
		if reuse_ok:
			card = grid.get_child(ei) as PanelContainer
			if card != null and card.name == "StampCard_%s" % pid and card.has_meta("seal_lbl"):
				seal_lbl = card.get_meta("seal_lbl") as Label
				t_lbl = card.get_meta("title_lbl") as Label
				b_lbl = card.get_meta("biome_lbl") as Label
		if card == null or seal_lbl == null or t_lbl == null or b_lbl == null:
			card = PanelContainer.new()
			card.name = "StampCard_%s" % pid
			card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			card.custom_minimum_size = Vector2(236, 52)
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 6)
			card.add_child(row)
			seal_lbl = Label.new()
			seal_lbl.custom_minimum_size = Vector2(26, 0)
			seal_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			seal_lbl.add_theme_font_size_override("font_size", 18)
			row.add_child(seal_lbl)
			var info_vb := VBoxContainer.new()
			info_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			info_vb.add_theme_constant_override("separation", 1)
			row.add_child(info_vb)
			t_lbl = Label.new()
			t_lbl.clip_text = true
			t_lbl.add_theme_font_size_override("font_size", 12)
			info_vb.add_child(t_lbl)
			b_lbl = Label.new()
			b_lbl.clip_text = true
			b_lbl.add_theme_font_size_override("font_size", 12)
			info_vb.add_child(b_lbl)
			card.set_meta("seal_lbl", seal_lbl)
			card.set_meta("title_lbl", t_lbl)
			card.set_meta("biome_lbl", b_lbl)
			grid.add_child(card)
		var prev_st: int = int(card.get_meta("stamped_state", -1))
		var cur_st: int = 1 if stamped else 0
		if prev_st != cur_st:
			card.set_meta("stamped_state", cur_st)
			card.add_theme_stylebox_override("panel", sb_on if stamped else sb_off)
			seal_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO if stamped else GhibliUI.INK_MUTED)
			t_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO if stamped else GhibliUI.INK_MUTED)
			b_lbl.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.22) if stamped else GhibliUI.INK_MUTED)
		seal_lbl.text = String(entry["icon"]) if stamped else "◌"
		var t_txt: String = String(entry["title_en"]) if is_en else String(entry["title_th"])
		t_lbl.text = ("%s ✓" % t_txt) if stamped else t_txt
		var b_txt: String = String(entry["biome_en"]) if is_en else String(entry["biome_th"])
		b_lbl.text = ("🏅 Stamped • %s" % b_txt if is_en else "🏅 ประทับตราแล้ว • %s" % b_txt) if stamped else ("Unvisited • %s" % b_txt if is_en else "ยังไม่เคยเยือน • %s" % b_txt)


func set_map_open(open: bool) -> void:
	if open:
		hud.close_emote_wheel()
		hud.close_ping_wheel()
	if hud._map_overlay != null:
		hud._map_overlay.visible = open
		if open:
			set_stamp_book_open(false)
			refresh_stamp_book()
			refresh_map_biome_progress_card()
			if hud._full_map != null:
				hud._full_map.queue_redraw()
			if GameConfig.is_gamepad_active():
				GamepadUiNavigator.ensure_focus_in_container(hud._map_overlay)
	hud.update_safe_zone_guide()
	hud._update_partner_edge_indicator()
	hud._update_spectator_hud_panel()
	hud._update_practice_sandbox_panel()
	hud._update_duel_scoreboard_panel()


func refresh_map_biome_progress_card() -> void:
	if hud._map_biome_card == null or hud._map_biome_hdr_lbl == null:
		return
	var visited: Array[String] = []
	var w: Node = hud._world
	if w != null and w.has_method("get_biome_discovery_progress"):
		var raw_bp: Variant = w.call("get_biome_discovery_progress")
		if raw_bp is Dictionary:
			var bp: Dictionary = raw_bp as Dictionary
			var raw_vis: Variant = bp.get("visited", [])
			if raw_vis is Array:
				for b_item in (raw_vis as Array):
					var bid: String = String(b_item).strip_edges()
					if not bid.is_empty() and not (bid in visited):
						visited.append(bid)
	elif w != null and ("visited_biomes" in w):
		var raw_vb: Variant = w.get("visited_biomes")
		if raw_vb is Array:
			for b_item in (raw_vb as Array):
				var bid: String = String(b_item).strip_edges()
				if not bid.is_empty() and not (bid in visited):
					visited.append(bid)

	var vis_cnt: int = 0
	for spec in hud.MAP_BIOME_BADGE_SPECS:
		if String(spec["id"]) in visited:
			vis_cnt += 1
	var all_six: bool = (vis_cnt >= 6)
	var is_en_bio: bool = (GameConfig.ui_language == "en")
	var en_bio_short := {"meadows": "🌿 Meadow", "alpine_snow": "❄️ Alpine", "sunstone_autumn": "🍁 Autumn", "desert_oasis": "🏜️ Oasis", "ancient_forest": "🌲 Forest", "volcanic_caldera": "🌋 Caldera"}
	var leg_grid_nd: Node = hud._map_overlay.find_child("MapVisualLegendGrid", true, false) if hud._map_overlay != null else null
	if leg_grid_nd != null:
		for lch in leg_grid_nd.get_children():
			if lch is Label and lch.has_meta("leg_en"):
				(lch as Label).text = GameConfig.tr_keyed(String(lch.get_meta("leg_en")), String(lch.get_meta("leg_th")))
	if hud._map_layer_sub_lbl != null and is_instance_valid(hud._map_layer_sub_lbl):
		var cur_p_id: String = String(hud._full_map.get("map_layer_preset")) if (hud._full_map != null and "map_layer_preset" in hud._full_map) else "combat_core"
		var pkey_sub: String = "hud_map_preset_combat" if cur_p_id == "combat_core" else ("hud_map_preset_bosses" if cur_p_id == "bosses_shrines" else "hud_map_preset_full")
		hud._map_layer_sub_lbl.text = GameConfig.tr_ui(pkey_sub)
	for spec in hud.MAP_BIOME_BADGE_SPECS:
		var bid: String = String(spec["id"])
		var is_vis: bool = (bid in visited)
		var entry: Dictionary = hud._map_biome_badges.get(bid, {})
		if entry.is_empty():
			continue
		var b_style := entry.get("style") as StyleBoxFlat
		var b_lbl := entry.get("label") as Label
		if b_lbl != null:
			b_lbl.text = String(en_bio_short.get(bid, String(spec["label"]))) if is_en_bio else String(spec["label"])
		if is_vis:
			if b_style != null:
				b_style.bg_color = Color(0.185, 0.245, 0.125, 0.96) if all_six else Color(0.125, 0.245, 0.175, 0.95)
				b_style.border_color = GhibliUI.HONEY_GOLD if all_six else GhibliUI.SAGE_EMERALD.lerp(GhibliUI.HONEY_GOLD, 0.55)
			if b_lbl != null:
				b_lbl.add_theme_color_override("font_color", Color(1.0, 0.95, 0.62))
		else:
			if b_style != null:
				b_style.bg_color = Color(0.082, 0.108, 0.104, 0.90)
				b_style.border_color = Color(0.24, 0.29, 0.27, 0.78)
			if b_lbl != null:
				b_lbl.add_theme_color_override("font_color", Color(0.56, 0.62, 0.60, 0.88))

	hud._map_biome_hdr_lbl.text = GameConfig.tr_ui("hud_map_biome_fmt", "🧭 สำรวจ 6 ไบโอม (%d/6)") % vis_cnt
	if vis_cnt >= 6:
		hud._map_biome_hdr_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.34))
		if hud._map_biome_style != null:
			hud._map_biome_style.border_color = GhibliUI.HONEY_GOLD
			hud._map_biome_style.bg_color = Color(0.155, 0.165, 0.110, 0.92)
	elif vis_cnt >= 3:
		hud._map_biome_hdr_lbl.add_theme_color_override("font_color", Color(0.70, 0.98, 0.78))
		if hud._map_biome_style != null:
			hud._map_biome_style.border_color = GhibliUI.SAGE_EMERALD.lerp(GhibliUI.HONEY_GOLD, 0.40)
			hud._map_biome_style.bg_color = GhibliUI.SLATE_HUD
	else:
		hud._map_biome_hdr_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
		if hud._map_biome_style != null:
			hud._map_biome_style.border_color = GhibliUI.BRASS
			hud._map_biome_style.bg_color = GhibliUI.SLATE_HUD

	if hud._map_biome_stats_lbl != null:
		var elem_n: int = 0
		var dodge_n: int = 0
		var break_n: int = 0
		var mount_dist_f: float = -1.0
		var pl: PlayerController = hud._player
		if is_instance_valid(pl):
			if pl.has_method("get_combat_recap_summary"):
				var raw_rec: Variant = pl.call("get_combat_recap_summary")
				if raw_rec is Dictionary:
					var rec: Dictionary = raw_rec as Dictionary
					elem_n = int(rec.get("elemental_reactions", 0))
					dodge_n = int(rec.get("perfect_dodges", 0))
					break_n = int(rec.get("armor_breaks", 0))
					if rec.has("mount_distance_m"):
						mount_dist_f = float(rec.get("mount_distance_m", 0.0))
			if mount_dist_f < 0.0 and pl.has_method("get_mount_status_info"):
				var raw_ms: Variant = pl.call("get_mount_status_info")
				if raw_ms is Dictionary:
					mount_dist_f = float((raw_ms as Dictionary).get("distance_m", 0.0))
			if mount_dist_f < 0.0:
				var raw_md: Variant = pl.get("mount_distance_traveled_m")
				mount_dist_f = float(raw_md) if raw_md != null else 0.0
		var mount_m: int = int(round(maxf(0.0, mount_dist_f)))
		hud._map_biome_stats_lbl.text = ("✨ Elem %d • ⚡ Dodge %d • 🛡️ Break %d • 🐴 %dm" % [elem_n, dodge_n, break_n, mount_m]) if is_en_bio else ("✨ ธาตุ %d • ⚡ หลบ %d • 🛡️ เจาะ %d • 🐴 %dm" % [elem_n, dodge_n, break_n, mount_m])
