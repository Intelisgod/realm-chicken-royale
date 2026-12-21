class_name HudMatchResultController
extends RefCounted

const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")
const ITEM_CARD_SHADER := preload("res://assets/shaders/item_card.gdshader")

var hud: Control


func _init(hud_node: Control) -> void:
	hud = hud_node


func build_result_overlay() -> void:
	var res_ov := Control.new()
	res_ov.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	res_ov.visible = false
	hud.add_child(res_ov)
	hud._result_overlay = res_ov

	var dim := ColorRect.new()
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.color = Color(0.08, 0.07, 0.06, 0.66)
	res_ov.add_child(dim)

	var cc := CenterContainer.new()
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	res_ov.add_child(cc)

	var card_wrap := MarginContainer.new()
	card_wrap.name = "VictoryCardWrap"
	card_wrap.custom_minimum_size = Vector2(952, 608)
	card_wrap.add_theme_constant_override("margin_left", 0)
	card_wrap.add_theme_constant_override("margin_top", 0)
	card_wrap.add_theme_constant_override("margin_right", 0)
	card_wrap.add_theme_constant_override("margin_bottom", 0)
	cc.add_child(card_wrap)

	var foil_bg := ColorRect.new()
	foil_bg.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foil_bg.size_flags_vertical = Control.SIZE_EXPAND_FILL
	foil_bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var card_mat := ShaderMaterial.new()
	card_mat.shader = ITEM_CARD_SHADER
	card_mat.set_shader_parameter("rarity_color", GhibliUI.HONEY_GOLD)
	card_mat.set_shader_parameter("bg_dark", GhibliUI.PARCHMENT_BG)
	card_mat.set_shader_parameter("shimmer_strength", 0.78)
	card_mat.set_shader_parameter("shimmer_speed", 0.65)
	foil_bg.material = card_mat
	card_wrap.add_child(foil_bg)
	hud._result_card_mat = card_mat

	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	var res_bdr := GhibliUI.make_parchment_style(GhibliUI.BRASS, 14, 18, 14, Color(0.0, 0.0, 0.0, 0.0), 3)
	p.add_theme_stylebox_override("panel", res_bdr)
	card_wrap.add_child(p)
	hud._result_border = res_bdr

	var main_h := HBoxContainer.new()
	main_h.add_theme_constant_override("separation", 18)
	p.add_child(main_h)

	# Left Showcase Column: Warm Ghibli Sunlit/Sunset 3D Victory Podium
	var pod_frame := PanelContainer.new()
	pod_frame.name = "VictoryPodiumFrame"
	pod_frame.custom_minimum_size = Vector2(268, 0)
	pod_frame.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.BRASS, 12, 2, 2, 4, 4))
	main_h.add_child(pod_frame)

	var pod_inner := Control.new()
	pod_inner.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pod_inner.size_flags_vertical = Control.SIZE_EXPAND_FILL
	pod_frame.add_child(pod_inner)

	var pod_svc := SubViewportContainer.new()
	pod_svc.name = "VictoryPodiumViewportContainer"
	pod_svc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	pod_svc.stretch = true
	pod_svc.tooltip_text = GameConfig.tr_keyed("Drag mouse to rotate Champion 360°", "ลากเมาส์เพื่อหมุนดูแชมป์เปี้ยน 360°")
	pod_svc.gui_input.connect(func(ev: InputEvent):
		if ev is InputEventMouseButton:
			var mb := ev as InputEventMouseButton
			if mb.button_index == MOUSE_BUTTON_LEFT:
				hud._podium_dragging = mb.pressed
				if mb.pressed:
					hud._podium_drag_pause = 3.5
		elif ev is InputEventMouseMotion and bool(hud._podium_dragging) and hud._victory_podium_pivot != null:
			var mm := ev as InputEventMouseMotion
			hud._victory_podium_pivot.rotate_y(mm.relative.x * 0.014)
			hud._podium_drag_pause = 3.5
	)
	pod_inner.add_child(pod_svc)

	var pod_top_overlay := MarginContainer.new()
	pod_top_overlay.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	pod_top_overlay.offset_top = 8
	pod_top_overlay.offset_bottom = 58
	pod_top_overlay.add_theme_constant_override("margin_left", 8)
	pod_top_overlay.add_theme_constant_override("margin_right", 8)
	pod_top_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pod_inner.add_child(pod_top_overlay)
	var np := PanelContainer.new()
	np.name = "VictoryPodiumNameplate"
	np.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.11, 0.14, 0.13, 0.86), GhibliUI.HONEY_GOLD, 9, 2, 1, 8, 4))
	np.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pod_top_overlay.add_child(np)
	hud._podium_nameplate = np
	var pnp_vb := VBoxContainer.new()
	pnp_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	pnp_vb.add_theme_constant_override("separation", 1)
	pnp_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	np.add_child(pnp_vb)
	var p_name_lbl := Label.new()
	p_name_lbl.name = "VictoryPodiumPlayerName"
	p_name_lbl.text = GameConfig.player_name
	p_name_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p_name_lbl.clip_text = true
	p_name_lbl.add_theme_font_size_override("font_size", 14)
	p_name_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	hud._apply_outline(p_name_lbl, 2)
	pnp_vb.add_child(p_name_lbl)
	hud._podium_player_name_lbl = p_name_lbl
	var p_title_lbl := Label.new()
	p_title_lbl.name = "VictoryPodiumTitleLabel"
	p_title_lbl.text = GameConfig.get_selected_title_text()
	p_title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	p_title_lbl.clip_text = true
	p_title_lbl.add_theme_font_size_override("font_size", 12)
	p_title_lbl.add_theme_color_override("font_color", GameConfig.get_title_def(GameConfig.selected_title_id).get("color", Color(1.0, 0.90, 0.54)))
	hud._apply_outline(p_title_lbl, 2)
	pnp_vb.add_child(p_title_lbl)
	hud._podium_title_lbl = p_title_lbl

	var pod_overlay := MarginContainer.new()
	pod_overlay.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	pod_overlay.offset_top = -42
	pod_overlay.offset_bottom = -6
	pod_overlay.add_theme_constant_override("margin_left", 8)
	pod_overlay.add_theme_constant_override("margin_right", 8)
	pod_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pod_inner.add_child(pod_overlay)
	var em_btn := Button.new()
	em_btn.name = "PodiumEmoteBtn"
	em_btn.text = GameConfig.tr_ui("result_podium_emote", "🎉 ฉลองท่าเต้น! (ลากหมุน 360°)")
	em_btn.custom_minimum_size = Vector2(0, 32)
	em_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(em_btn, "primary_gold", 8, 8, 4)
	em_btn.pressed.connect(Callable(hud, "trigger_podium_celebration"))
	pod_overlay.add_child(em_btn)
	hud._podium_emote_btn = em_btn

	var pod_vp := SubViewport.new()
	pod_vp.name = "VictoryPodiumViewport"
	pod_vp.own_world_3d = true
	pod_vp.msaa_3d = Viewport.MSAA_4X
	pod_vp.render_target_update_mode = SubViewport.UPDATE_WHEN_VISIBLE
	pod_svc.add_child(pod_vp)
	hud._victory_podium_vp = pod_vp

	var pod_root := Node3D.new()
	pod_vp.add_child(pod_root)
	var p_env := Environment.new()
	var p_sky := Sky.new()
	var p_smat := ProceduralSkyMaterial.new()
	p_smat.sky_top_color = Color(0.42, 0.67, 0.88)
	p_smat.sky_horizon_color = Color(0.98, 0.86, 0.64)
	p_smat.ground_bottom_color = Color(0.32, 0.48, 0.28)
	p_smat.ground_horizon_color = Color(0.84, 0.82, 0.65)
	p_sky.sky_material = p_smat
	p_env.background_mode = Environment.BG_SKY
	p_env.sky = p_sky
	p_env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	p_env.ambient_light_color = Color(1.0, 0.94, 0.84)
	p_env.ambient_light_energy = 0.58
	p_env.tonemap_mode = Environment.TONE_MAPPER_ACES
	p_env.glow_enabled = true
	p_env.glow_intensity = 0.50
	var p_we := WorldEnvironment.new()
	p_we.environment = p_env
	pod_root.add_child(p_we)

	for pl_spec in [
		[Color(1.0, 0.92, 0.74), 1.50, Vector3(-34.0, 28.0, 0.0)],
		[Color(0.76, 0.90, 1.0), 0.75, Vector3(-22.0, -145.0, 0.0)]
	]:
		var dl := DirectionalLight3D.new()
		dl.light_color = pl_spec[0]
		dl.light_energy = float(pl_spec[1])
		dl.rotation_degrees = pl_spec[2]
		pod_root.add_child(dl)

	var pod_cam := Camera3D.new()
	setup_podium_camera(pod_cam)
	pod_root.add_child(pod_cam)
	hud._victory_podium_cam = pod_cam

	var pod_piv := Node3D.new()
	pod_piv.name = "VictoryPodiumPivot"
	pod_piv.position = Vector3(0.0, 0.16, 0.0)
	pod_root.add_child(pod_piv)
	hud._victory_podium_pivot = pod_piv

	var vb := VBoxContainer.new()
	vb.custom_minimum_size = Vector2(636, 0)
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 4)
	main_h.add_child(vb)

	var icon_row := HBoxContainer.new()
	icon_row.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(icon_row)
	var crest_box := PanelContainer.new()
	crest_box.custom_minimum_size = Vector2(42, 42)
	crest_box.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.HONEY_GOLD, 21, 2, 2, 6, 6))
	icon_row.add_child(crest_box)
	var r_icon := TextureRect.new()
	r_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r_icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r_icon.texture = hud._get_ui_tex("item_forge_anvil")
	crest_box.add_child(r_icon)
	hud._result_icon = r_icon

	var r_title := Label.new()
	r_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	r_title.add_theme_font_size_override("font_size", 25)
	GhibliUI.apply_ink_shadow(r_title, false, 1)
	vb.add_child(r_title)
	hud._result_title = r_title

	var grade_row := HBoxContainer.new()
	grade_row.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(grade_row)
	var grade_pill := PanelContainer.new()
	grade_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 10, 2, 1, 12, 3))
	grade_row.add_child(grade_pill)
	var g_lbl := Label.new()
	g_lbl.name = "MatchGradeBadge"
	g_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	g_lbl.add_theme_font_size_override("font_size", 13)
	g_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	hud._apply_outline(g_lbl, 2)
	grade_pill.add_child(g_lbl)
	hud._result_grade_lbl = g_lbl

	var r_sub := Label.new()
	r_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	r_sub.add_theme_font_size_override("font_size", 13)
	r_sub.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	vb.add_child(r_sub)
	hud._result_sub = r_sub

	var stat_grid := GridContainer.new()
	stat_grid.columns = 2
	stat_grid.add_theme_constant_override("h_separation", 8)
	stat_grid.add_theme_constant_override("v_separation", 5)
	vb.add_child(stat_grid)
	hud._result_stat_title_lbls.clear()
	for st in [
		["kills", "⚔️ สังหาร / ช่วยยิง", "⚔️ Kills / Assists", GhibliUI.HONEY_GOLD],
		["damage", "💥 ดาเมจรวม", "💥 Total Damage", GhibliUI.TERRACOTTA],
		["time", "⏱️ เอาชีวิตรอด", "⏱️ Survival Time", GhibliUI.SKY_CERULEAN],
		["weapon", "✨ ระดับอาวุธสูงสุด", "✨ Peak Weapon Tier", GhibliUI.LAVENDER_DUSK]
	]:
		var tile := PanelContainer.new()
		tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var sc: Color = st[3]
		tile.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(sc, 8, 10, 4, GhibliUI.VELLUM_ALT, 2))
		stat_grid.add_child(tile)
		var tv := VBoxContainer.new()
		tv.add_theme_constant_override("separation", 1)
		tile.add_child(tv)
		var tl := Label.new()
		tl.text = String(st[2]) if GameConfig.ui_language == "en" else String(st[1])
		tl.set_meta("th", String(st[1]))
		tl.set_meta("en", String(st[2]))
		tl.add_theme_font_size_override("font_size", 12)
		tl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		tv.add_child(tl)
		hud._result_stat_title_lbls[String(st[0])] = tl
		var tvl := Label.new()
		tvl.text = "—"
		tvl.add_theme_font_size_override("font_size", 15)
		tvl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		tv.add_child(tvl)
		hud._result_stat_vals[String(st[0])] = tvl

	var medals_row := HFlowContainer.new()
	medals_row.name = "MatchMedalsRow"
	medals_row.alignment = FlowContainer.ALIGNMENT_CENTER
	medals_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	medals_row.add_theme_constant_override("h_separation", 6)
	medals_row.add_theme_constant_override("v_separation", 4)
	vb.add_child(medals_row)
	hud._result_medals_row = medals_row

	# Post-Match Prestige Progression Card (XP + Class Mastery + Round 86 Prestige/Daily-Weekly/Stamp Strip!)
	var prog_card := PanelContainer.new()
	prog_card.name = "PostMatchProgressionCard"
	prog_card.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 9, 2, 1, 10, 5))
	vb.add_child(prog_card)
	hud._result_prog_card = prog_card
	var prog_vb := VBoxContainer.new()
	prog_vb.add_theme_constant_override("separation", 3)
	prog_card.add_child(prog_vb)

	var xp_lbl := Label.new()
	xp_lbl.name = "PostMatchXpLabel"
	xp_lbl.text = "⭐ Account Lv.1"
	xp_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	xp_lbl.add_theme_font_size_override("font_size", 12)
	xp_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	hud._apply_outline(xp_lbl, 2)
	prog_vb.add_child(xp_lbl)
	hud._result_xp_lbl = xp_lbl
	var xp_bar: ProgressBar = hud._make_bar(GhibliUI.HONEY_GOLD, 320, 6)
	xp_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	xp_bar.max_value = 100.0
	xp_bar.value = 0.0
	prog_vb.add_child(xp_bar)
	hud._result_xp_bar = xp_bar

	var mas_lbl := Label.new()
	mas_lbl.name = "PostMatchMasteryLabel"
	mas_lbl.text = "⚔️ Class Mastery Lv.1"
	mas_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mas_lbl.add_theme_font_size_override("font_size", 12)
	mas_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	hud._apply_outline(mas_lbl, 2)
	prog_vb.add_child(mas_lbl)
	hud._result_mastery_lbl = mas_lbl
	var mas_bar: ProgressBar = hud._make_bar(GhibliUI.SKY_CERULEAN, 320, 6)
	mas_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mas_bar.max_value = 80.0
	mas_bar.value = 0.0
	prog_vb.add_child(mas_bar)
	hud._result_mastery_bar = mas_bar

	# Round 86: Post-Match Prestige Tier + Daily/Weekly Contracts + Explorer Stamp Book Summary Strip!
	var ret_lbl := Label.new()
	ret_lbl.name = "PostMatchRetentionLabel"
	ret_lbl.text = "🥉 Bronze • 📅 Daily 0/1 • 📆 Weekly 0/1 • 📖 Stamps 0/14"
	ret_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	ret_lbl.add_theme_font_size_override("font_size", 12)
	ret_lbl.add_theme_color_override("font_color", Color(0.84, 0.96, 0.88))
	hud._apply_outline(ret_lbl, 2)
	prog_vb.add_child(ret_lbl)
	hud._result_retention_lbl = ret_lbl
	var pr_bar: ProgressBar = hud._make_bar(GhibliUI.SAGE_EMERALD.lerp(GhibliUI.HONEY_GOLD, 0.45), 320, 5)
	pr_bar.name = "PostMatchPrestigeBar"
	pr_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pr_bar.max_value = 100.0
	pr_bar.value = 0.0
	prog_vb.add_child(pr_bar)
	hud._result_prestige_bar = pr_bar

	var unl_lbl := Label.new()
	unl_lbl.name = "PostMatchUnlocksLabel"
	unl_lbl.custom_minimum_size = Vector2(560, 0)
	unl_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	unl_lbl.visible = false
	unl_lbl.add_theme_font_size_override("font_size", 12)
	unl_lbl.add_theme_color_override("font_color", Color(0.56, 0.98, 0.78))
	hud._apply_outline(unl_lbl, 2)
	prog_vb.add_child(unl_lbl)
	hud._result_unlocks_lbl = unl_lbl

	# Post-Match Combat Breakdown & Death Recap Card
	var recap_card := PanelContainer.new()
	recap_card.name = "PostMatchCombatRecapCard"
	var recap_style := GhibliUI.make_slate_style(Color(0.108, 0.144, 0.132, 0.95), GhibliUI.BRASS, 9, 2, 1, 10, 5)
	recap_card.add_theme_stylebox_override("panel", recap_style)
	vb.add_child(recap_card)
	hud._result_recap_card = recap_card
	hud._result_recap_style = recap_style
	var recap_vb := VBoxContainer.new()
	recap_vb.add_theme_constant_override("separation", 2)
	recap_card.add_child(recap_vb)

	var rt_lbl := Label.new()
	rt_lbl.name = "PostMatchRecapTitleLabel"
	rt_lbl.text = GameConfig.tr_keyed("⚡ Combat Highlights", "⚡ ไฮไลต์คอมแบตระดับตำนาน (Combat Highlights)")
	rt_lbl.add_theme_font_size_override("font_size", 12)
	rt_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	hud._apply_outline(rt_lbl, 2)
	recap_vb.add_child(rt_lbl)
	hud._result_recap_title_lbl = rt_lbl

	var rb_lbl := Label.new()
	rb_lbl.name = "PostMatchRecapBodyLabel"
	rb_lbl.text = ""
	rb_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rb_lbl.add_theme_font_size_override("font_size", 12)
	rb_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	hud._apply_outline(rb_lbl, 2)
	recap_vb.add_child(rb_lbl)
	hud._result_recap_body_lbl = rb_lbl

	var rs_lbl := Label.new()
	rs_lbl.name = "PostMatchRecapStatsLabel"
	rs_lbl.text = ""
	rs_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rs_lbl.add_theme_font_size_override("font_size", 12)
	rs_lbl.add_theme_color_override("font_color", Color(0.76, 0.96, 0.92))
	hud._apply_outline(rs_lbl, 2)
	recap_vb.add_child(rs_lbl)
	hud._result_recap_stats_lbl = rs_lbl

	# Round 94: Compact Timestamped Match Combat Timeline Highlight Strip!
	var tl_flow := HFlowContainer.new()
	tl_flow.name = "MatchTimelineFlow"
	tl_flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tl_flow.add_theme_constant_override("h_separation", 5)
	tl_flow.add_theme_constant_override("v_separation", 4)
	tl_flow.visible = false
	recap_vb.add_child(tl_flow)
	_timeline_flow = tl_flow

	# Round 97: Post-Match Nemesis & King-Slayer Rivalry Summary Strip!
	var rv_lbl := Label.new()
	rv_lbl.name = "PostMatchRivalSummaryLabel"
	rv_lbl.text = ""
	rv_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rv_lbl.add_theme_font_size_override("font_size", 12)
	rv_lbl.add_theme_color_override("font_color", Color(1.0, 0.78, 0.44))
	hud._apply_outline(rv_lbl, 2)
	rv_lbl.visible = false
	recap_vb.add_child(rv_lbl)
	_rival_summary_lbl = rv_lbl

	var duel_lbl := Label.new()
	duel_lbl.name = "DuelRoundBreakdownLabel"
	duel_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	duel_lbl.add_theme_font_size_override("font_size", 12)
	duel_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	duel_lbl.visible = false
	vb.add_child(duel_lbl)
	hud._result_duel_lbl = duel_lbl

	var lan_rem_lbl := Label.new()
	lan_rem_lbl.name = "LanRematchStatusLabel"
	lan_rem_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	lan_rem_lbl.add_theme_font_size_override("font_size", 13)
	lan_rem_lbl.add_theme_color_override("font_color", Color(0.54, 0.96, 0.72))
	hud._apply_outline(lan_rem_lbl, 2)
	lan_rem_lbl.visible = false
	vb.add_child(lan_rem_lbl)
	_lan_rematch_status_lbl = lan_rem_lbl

	var btn_row := HBoxContainer.new()
	btn_row.add_theme_constant_override("separation", 12)
	vb.add_child(btn_row)

	var again_btn := Button.new()
	again_btn.name = "ResultPlayAgainBtn"
	again_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	again_btn.custom_minimum_size = Vector2(0, 38)
	again_btn.text = GameConfig.tr_ui("result_play_again", "⚔️ เล่นใหม่อีกครั้ง (PLAY AGAIN)")
	again_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(again_btn, "primary_gold", 10, 14, 6)
	again_btn.pressed.connect(func():
		AudioManager.play_sfx("rematch_ready_chime", -3.0)
		hud.emit_signal("play_again_requested")
	)
	btn_row.add_child(again_btn)
	hud._result_again_btn = again_btn

	var menu_btn := Button.new()
	menu_btn.name = "ResultMainMenuBtn"
	menu_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	menu_btn.custom_minimum_size = Vector2(0, 38)
	menu_btn.text = GameConfig.tr_ui("hud_return_lobby", "🏠 กลับหน้าเมนูหลัก")
	menu_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(menu_btn, "slate", 10, 14, 6)
	menu_btn.pressed.connect(func(): hud.emit_signal("return_to_menu_requested"))
	btn_row.add_child(menu_btn)
	hud._result_menu_btn = menu_btn


const PODIUM_HERO_X := -0.46
const PODIUM_CHICKEN_X := 0.56
# Red top of victory_podium_3d.glb is at y 0.739 (gold rim 0.945); scaled 0.85 -> 0.63. Hero and chicken used to stand
# at y 0, sunk 0.63 m into it, so the rim hid the chicken's lower half (and the hero's legs).
const PODIUM_TOP_Y := 0.63


# The podium column is tall and narrow (~268 x 560 px), so a vertical FOV cut the hero and the chicken off at the
# sides. Frame by WIDTH instead: always show hero (+ raised arms / weapon) and chicken side by side, whatever height.
static func setup_podium_camera(cam: Camera3D) -> void:
	cam.keep_aspect = Camera3D.KEEP_WIDTH
	cam.fov = 27.0
	cam.position = Vector3(0.05, 2.30, 4.60)
	cam.look_at_from_position(cam.position, Vector3(0.05, 1.48, 0.0), Vector3.UP)


func populate_victory_podium() -> void:
	var piv: Node3D = hud._victory_podium_pivot
	if piv == null or DisplayServer.get_name() == "headless":
		return
	for ch in piv.get_children():
		ch.queue_free()

	var pod_path := "res://assets/models/custom/victory_podium_3d.glb"
	if ResourceLoader.exists(pod_path):
		var p_ps: PackedScene = load(pod_path)
		if p_ps != null:
			var pod_m := p_ps.instantiate() as Node3D
			pod_m.scale = Vector3.ONE * 0.85
			piv.add_child(pod_m)

	var pl: PlayerController = hud._player
	var p_cls := pl.class_id if is_instance_valid(pl) else GameConfig.selected_class
	var p_gen := pl.gender if is_instance_valid(pl) else GameConfig.selected_gender
	var p_out := pl.outfit_id if is_instance_valid(pl) else GameConfig.selected_outfit
	var p_skn := pl.skin_id if is_instance_valid(pl) else GameConfig.selected_skin
	var p_acc := pl.back_acc_id if is_instance_valid(pl) else GameConfig.selected_back_acc
	var p_hg := pl.headgear_id if is_instance_valid(pl) else GameConfig.selected_headgear
	var p_hair := pl.hero_hair_id if is_instance_valid(pl) else GameConfig.selected_hero_hair
	var p_hcol := pl.hero_hair_color_id if is_instance_valid(pl) else GameConfig.selected_hero_hair_color
	var p_sktone := pl.hero_skin_tone_id if is_instance_valid(pl) else GameConfig.selected_hero_skin_tone
	var p_cskn := pl.chicken_skin if is_instance_valid(pl) else GameConfig.selected_chicken_skin
	var p_chat := pl.chicken_hat if is_instance_valid(pl) else GameConfig.selected_chicken_hat
	var p_coutfit := String(pl.chicken_outfit) if (is_instance_valid(pl) and "chicken_outfit" in pl) else GameConfig.selected_chicken_outfit

	var built := SkinApplier.build_dressed_hero(p_gen, p_cls, p_out, p_skn, true, p_acc, p_hg, p_hair, p_hcol, p_sktone)
	if built["node"] != null:
		var hero_m := built["node"] as Node3D
		var pose_y := 0.14 if p_cls == "mage" else 0.0
		var pose_yaw := 14.0 if p_cls == "warrior" else (6.0 if p_cls == "mage" else (-14.0 if p_cls == "assassin" else 22.0))
		hero_m.position = Vector3(PODIUM_HERO_X, PODIUM_TOP_Y + pose_y, 0.02)
		hero_m.rotation_degrees = Vector3(0.0, pose_yaw, 0.0)
		var p_wr: int = pl.weapon_rarity if is_instance_valid(pl) else 3
		SkinApplier.swap_weapon_model_tier(hero_m, p_cls, p_wr)
		piv.add_child(hero_m)
		SkinApplier.apply_weapon_rarity_glow(hero_m, p_wr)
		var cdef_v: Dictionary = GameConfig.CLASSES.get(p_cls, GameConfig.CLASSES["warrior"])
		var ccol: Color = cdef_v.get("color", GhibliUI.HONEY_GOLD).lerp(GhibliUI.HONEY_GOLD, 0.48)
		var vring := TorusMesh.new()
		vring.inner_radius = 0.42
		vring.outer_radius = 0.49
		var vmat := StandardMaterial3D.new()
		vmat.albedo_color = Color(ccol.r, ccol.g, ccol.b, 0.72)
		vmat.emission_enabled = true
		vmat.emission = ccol
		vmat.emission_energy_multiplier = 2.2
		vmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		vmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		vring.material = vmat
		var vring_mi := MeshInstance3D.new()
		vring_mi.name = "VictoryClassAuraRing"
		vring_mi.mesh = vring
		vring_mi.position = Vector3(PODIUM_HERO_X, PODIUM_TOP_Y + 0.02, 0.02)
		vring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		piv.add_child(vring_mi)
		var ap := built["anim"] as AnimationPlayer
		hud._podium_hero_anim = ap
		if ap != null:
			var pref_clips := ["Emote_Cheer", "Idle", "HumanArmature|Idle"]
			if p_cls == "mage":
				pref_clips = ["Emote_Wave", "Jump_Idle", "Idle", "HumanArmature|Idle"]
			elif p_cls == "warrior":
				pref_clips = ["Emote_Cheer", "Attack", "Idle", "HumanArmature|Idle"]
			for clip in pref_clips:
				if ap.has_animation(clip):
					ap.play(clip)
					break

	var ch_path := "res://assets/models/custom/chicken_royal.glb"
	if ResourceLoader.exists(ch_path):
		var c_ps: PackedScene = load(ch_path)
		if c_ps != null:
			var ch_m := c_ps.instantiate() as Node3D
			ch_m.position = Vector3(PODIUM_CHICKEN_X, PODIUM_TOP_Y, 0.30)
			ch_m.scale = Vector3.ONE * 0.85
			ch_m.rotation_degrees = Vector3(0.0, -18.0, 0.0)
			SkinApplier.apply_chicken_style(ch_m, p_cskn, p_chat, p_coutfit)
			piv.add_child(ch_m)
			var cap := ch_m.find_child("AnimationPlayer", true, false) as AnimationPlayer
			hud._podium_chicken_anim = cap
			if cap != null and cap.has_animation("Idle"):
				cap.play("Idle")


func trigger_podium_celebration() -> bool:
	var played := false
	AudioManager.play_sfx("podium_dance_fanfare", -2.5)
	if hud._podium_hero_anim != null and is_instance_valid(hud._podium_hero_anim):
		for clip in ["Emote_Dance", "Emote_Cheer", "Attack", "Idle"]:
			if hud._podium_hero_anim.has_animation(clip):
				hud._podium_hero_anim.play(clip, 0.08)
				played = true
				break
	if hud._podium_chicken_anim != null and is_instance_valid(hud._podium_chicken_anim):
		for cclip in ["Emote_HappySpin", "Emote_Dance", "Jump"]:
			if hud._podium_chicken_anim.has_animation(cclip):
				hud._podium_chicken_anim.play(cclip, 0.08)
				played = true
				break
	return played


func _format_active_mutator_suffix(is_en_res: bool) -> String:
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	if not RealmModifierService.is_custom(mod_id):
		return ""
	return "  •  %s" % RealmModifierService.get_badge_text(mod_id, is_en_res)


func show_match_result(is_victory: bool, winner_name: String, kills_count: int, damage_total: int = 0, elapsed_sec: float = 0.0, w_rarity: int = 0, assists_count: int = 0, duel_history: Array = [], mvp_badges: Array = [], match_progression: Dictionary = {}) -> void:
	hud.close_emote_wheel()
	hud.close_ping_wheel()
	hud._pause_overlay.visible = false
	if hud._map_overlay != null:
		hud._map_overlay.visible = false
	hud._result_overlay.visible = true
	hud.update_safe_zone_guide()
	hud._update_partner_edge_indicator()
	hud._update_spectator_hud_panel()
	hud._update_practice_sandbox_panel()
	hud._update_duel_scoreboard_panel()
	populate_victory_podium()

	var pl: PlayerController = hud._player
	var local_pname: String = pl.display_name if is_instance_valid(pl) else GameConfig.player_name
	var title_def: Dictionary = GameConfig.get_title_def(GameConfig.selected_title_id)
	if hud._podium_player_name_lbl != null:
		hud._podium_player_name_lbl.text = "%s  (Lv.%d)" % [local_pname, GameConfig.account_level]
	var is_en_res: bool = (GameConfig.ui_language == "en")
	var pod_svc_nd := hud._result_overlay.find_child("VictoryPodiumViewportContainer", true, false) as Control if hud._result_overlay != null else null
	if pod_svc_nd != null:
		pod_svc_nd.tooltip_text = GameConfig.tr_keyed("Drag mouse to rotate Champion 360°", "ลากเมาส์เพื่อหมุนดูแชมป์เปี้ยน 360°")
	if hud._podium_title_lbl != null:
		hud._podium_title_lbl.text = String(title_def.get("en", title_def.get("title", "Adventurer Chick"))) if is_en_res else String(title_def.get("title", "🐥 ลูกเจี๊ยบนักผจญภัย"))
		hud._podium_title_lbl.add_theme_color_override("font_color", title_def.get("color", Color(1.0, 0.90, 0.54)))

	for sk in hud._result_stat_title_lbls.keys():
		var st_lbl := hud._result_stat_title_lbls[sk] as Label
		if is_instance_valid(st_lbl) and st_lbl.has_meta("en"):
			st_lbl.text = String(st_lbl.get_meta("en")) if is_en_res else String(st_lbl.get_meta("th"))

	var mins := int(elapsed_sec) / 60
	var secs := int(elapsed_sec) % 60
	var ridx := clampi(w_rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
	var rtier: Dictionary = GameConfig.RARITY_TIERS[ridx]
	var rname: String = String(rtier["name"])
	var rcol: Color = GhibliUI.get_rarity_color(ridx)
	var stars := "★".repeat(ridx + 1)

	if hud._result_stat_vals.has("kills"):
		(hud._result_stat_vals["kills"] as Label).text = "%d Kills  •  %d Assists" % [kills_count, assists_count]
	if hud._result_stat_vals.has("damage"):
		(hud._result_stat_vals["damage"] as Label).text = "%d DMG" % damage_total
	if hud._result_stat_vals.has("time"):
		(hud._result_stat_vals["time"] as Label).text = ("%02d:%02d min" % [mins, secs]) if is_en_res else ("%02d:%02d นาที" % [mins, secs])
	if hud._result_stat_vals.has("weapon"):
		var wlbl := hud._result_stat_vals["weapon"] as Label
		wlbl.text = "%s %s" % [rname, stars]
		wlbl.add_theme_color_override("font_color", rcol.darkened(0.15))

	var prank: Dictionary = GameConfig.get_prestige_rank_info()
	if hud._result_grade_lbl != null:
		var grade: String = hud.compute_combat_grade(is_victory, kills_count, damage_total, assists_count)
		var gtitle := ("Realm Legend" if grade == "S+" else ("Ghibli Ace" if grade == "S" else ("Elite Hero" if grade == "A" else "Brave Adventurer"))) if is_en_res else ("ตำนานแห่งอาณาจักร" if grade == "S+" else ("ยอดนักรบจิบลิ" if grade == "S" else ("ผู้กล้าชั้นเยี่ยม" if grade == "A" else "นักผจญภัยหน้าใหม่")))
		var p_txt := "%s %s" % [String(prank.get("icon", "🥉")), String(prank.get("title_en", "Bronze")) if is_en_res else String(prank.get("title_th", "บรอนซ์"))]
		hud._result_grade_lbl.text = ("⭐ Grade: [ %s ] %s  •  %s" % [grade, gtitle, p_txt]) if is_en_res else ("⭐ เกรดการรบ: [ %s ] %s  •  %s" % [grade, gtitle, p_txt])
		hud._result_grade_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.54) if grade.begins_with("S") else GhibliUI.CREAM_TEXT)

	var mut_sub_suf: String = _format_active_mutator_suffix(is_en_res)
	if is_victory:
		hud._result_title.text = GameConfig.tr_ui("result_victory", "👑 VICTORY ROYALE!")
		hud._result_title.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD.lerp(GhibliUI.HONEY_GOLD, 0.45))
		hud._result_sub.text = (("Champion of the Blue Chicken Realm: %s" % winner_name) if is_en_res else ("แชมป์เปี้ยนแห่งอาณาจักรไก่สีฟ้า: %s" % winner_name)) + mut_sub_suf
		if hud._result_card_mat != null:
			hud._result_card_mat.set_shader_parameter("rarity_color", GhibliUI.HONEY_GOLD)
			hud._result_card_mat.set_shader_parameter("bg_dark", GhibliUI.PARCHMENT_BG)
		if hud._result_border != null:
			hud._result_border.border_color = GhibliUI.HONEY_GOLD
		if hud._result_icon != null:
			hud._result_icon.texture = hud._get_ui_tex("item_forge_anvil")
		if hud._podium_emote_btn != null:
			hud._podium_emote_btn.text = GameConfig.tr_ui("result_podium_emote")
	else:
		hud._result_title.text = GameConfig.tr_ui("result_eliminated", "☠️ ELIMINATED")
		hud._result_title.add_theme_color_override("font_color", GhibliUI.TERRACOTTA.darkened(0.10))
		hud._result_sub.text = (("Match Winner: %s — Ready for another run!" % winner_name) if is_en_res else ("ผู้ชนะรอบนี้: %s — ลองลุยใหม่อีกครั้ง!" % winner_name)) + mut_sub_suf
		if hud._result_card_mat != null:
			hud._result_card_mat.set_shader_parameter("rarity_color", GhibliUI.TERRACOTTA)
			hud._result_card_mat.set_shader_parameter("bg_dark", GhibliUI.PARCHMENT_BG)
		if hud._result_border != null:
			hud._result_border.border_color = GhibliUI.TERRACOTTA
		if hud._result_icon != null:
			hud._result_icon.texture = hud._get_ui_tex("item_revive_phoenix")
		if hud._podium_emote_btn != null:
			hud._podium_emote_btn.text = "🙇 Hero Bow! (Drag 360°)" if is_en_res else "🙇 คำนับนักรบ! (ลากหมุน 360°)"

	if hud._result_medals_row != null:
		for ch in hud._result_medals_row.get_children():
			hud._result_medals_row.remove_child(ch)
			ch.queue_free()
		var medals: Array = []
		if not mvp_badges.is_empty():
			medals = mvp_badges.duplicate()
			AudioManager.play_sfx("mvp_badge_unlock", -3.0)
		else:
			if is_victory:
				medals.append(["👑 Realm Champion" if is_en_res else "👑 แชมป์อาณาจักร", GhibliUI.HONEY_GOLD])
			if ridx >= 3:
				medals.append(["🔥 Master Forger" if is_en_res else "🔥 นักหลอมตำนาน", GhibliUI.TERRACOTTA])
			if kills_count >= 4:
				medals.append(["⚔️ Royal Slayer" if is_en_res else "⚔️ นักล่าสังหาร", GhibliUI.TERRACOTTA])
			if assists_count >= 1:
				medals.append(["🤝 Top Partner" if is_en_res else "🤝 คู่หูยอดเยี่ยม", GhibliUI.SKY_CERULEAN])
			if damage_total >= 1500:
				medals.append(["💥 Heavy Hitter" if is_en_res else "💥 จอมทำลายล้าง", GhibliUI.LAVENDER_DUSK])
			if elapsed_sec >= 120.0:
				medals.append(["⏱️ Survivor" if is_en_res else "⏱️ ผู้รอดชีวิต", GhibliUI.SAGE_EMERALD])
		if medals.is_empty():
			medals.append(["🛡️ Brave Warrior" if is_en_res else "🛡️ นักรบกล้าหาญ", GhibliUI.SKY_CERULEAN])
		for mi in range(mini(4, medals.size())):
			var m_entry: Array = medals[mi]
			var mcol: Color = m_entry[1]
			var mp := PanelContainer.new()
			mp.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, mcol, 10, 2, 1, 10, 4))
			hud._result_medals_row.add_child(mp)
			var ml := Label.new()
			ml.text = String(m_entry[0])
			ml.add_theme_font_size_override("font_size", 12)
			ml.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
			hud._apply_outline(ml, 2)
			mp.add_child(ml)

	# Post-Match Progression Card
	var prog: Dictionary = match_progression
	if prog.is_empty() and hud._world != null and ("last_match_progression" in hud._world):
		var wp: Variant = hud._world.get("last_match_progression")
		if wp is Dictionary:
			prog = wp as Dictionary
	var acc_p: Dictionary = GameConfig.get_account_level_progress()
	var p_cls_id: String = String(prog.get("class_id", pl.class_id if is_instance_valid(pl) else GameConfig.selected_class))
	if not GameConfig.CLASSES.has(p_cls_id):
		p_cls_id = GameConfig.selected_class
	var cls_p: Dictionary = GameConfig.get_class_mastery_progress(p_cls_id)
	var cls_title_p: String = String(GameConfig.CLASSES[p_cls_id]["title"])
	if hud._result_prog_card != null:
		hud._result_prog_card.visible = true
		var xp_gained: int = int(prog.get("xp_gained", 0))
		var lv_before: int = int(prog.get("level_before", int(acc_p["level"])))
		var lv_after: int = int(prog.get("level_after", int(acc_p["level"])))
		var leveled_up: bool = lv_after > lv_before
		if hud._result_xp_lbl != null:
			if xp_gained > 0:
				var lu_tag: String = ("  🎉 LEVEL UP! (Lv.%d → Lv.%d)" % [lv_before, lv_after]) if leveled_up else ("  •  Lv.%d" % lv_after)
				hud._result_xp_lbl.text = "⭐ +%d XP%s  (%d / %d XP)" % [xp_gained, lu_tag, int(acc_p["xp_in_level"]), int(acc_p["xp_needed"])]
			else:
				hud._result_xp_lbl.text = "⭐ Account Lv.%d  •  %d / %d XP" % [int(acc_p["level"]), int(acc_p["xp_in_level"]), int(acc_p["xp_needed"])]
		if hud._result_xp_bar != null:
			hud._result_xp_bar.max_value = float(maxi(1, int(acc_p["xp_needed"])))
			hud._result_xp_bar.value = float(int(acc_p["xp_in_level"]))

		var cxp_gained: int = int(prog.get("class_xp_gained", 0))
		var clv_before: int = int(prog.get("class_lv_before", int(cls_p["level"])))
		var clv_after: int = int(prog.get("class_lv_after", int(cls_p["level"])))
		var cls_up: bool = clv_after > clv_before
		if hud._result_mastery_lbl != null:
			if cxp_gained > 0:
				var clu_tag: String = ("Lv.%d → Lv.%d ⬆️" % [clv_before, clv_after]) if cls_up else ("Lv.%d / %d" % [clv_after, GameConfig.CLASS_MASTERY_MAX_LEVEL])
				hud._result_mastery_lbl.text = "⚔️ %s Mastery: +%d XP  •  %s" % [cls_title_p, cxp_gained, clu_tag]
			else:
				hud._result_mastery_lbl.text = "⚔️ %s Mastery: Lv.%d / %d  (%d / %d XP)" % [cls_title_p, int(cls_p["level"]), GameConfig.CLASS_MASTERY_MAX_LEVEL, int(cls_p["xp_in_level"]), int(cls_p["xp_needed"])]
		if hud._result_mastery_bar != null:
			hud._result_mastery_bar.max_value = float(maxi(1, int(cls_p["xp_needed"])))
			hud._result_mastery_bar.value = float(int(cls_p["xp_in_level"]))

		# Round 86: Prestige Rank Progress + Daily/Weekly Contract & Explorer Stamp Summary!
		if hud._result_retention_lbl != null:
			var rot_c: Dictionary = GameConfig.get_rotating_contracts_for_date()
			var dc: Dictionary = rot_c.get("daily", {}) as Dictionary
			var wc: Dictionary = rot_c.get("weekly", {}) as Dictionary
			var d_prog: int = int(round(float(dc.get("progress", 0.0))))
			var d_tgt: int = maxi(1, int(round(float(dc.get("target", 1.0)))))
			var w_prog: int = int(round(float(wc.get("progress", 0.0))))
			var w_tgt: int = maxi(1, int(round(float(wc.get("target", 1.0)))))
			var st_cnt: int = GameConfig.get_explorer_stamp_count()
			var st_tot: int = GameConfig.EXPLORER_STAMP_BOOK_POIS.size()
			var p_icon: String = String(prank.get("icon", "🥉"))
			var p_name: String = String(prank.get("title_en", "Bronze")) if is_en_res else String(prank.get("title_th", "บรอนซ์"))
			var p_pts: int = int(prank.get("score", 0))
			var p_next: int = int(prank.get("next_score", 0))
			var p_max: bool = bool(prank.get("is_max", false))
			var p_pts_txt: String = ("MAX (%d Pts)" % p_pts) if p_max else ("%d / %d Pts" % [p_pts, p_next])
			var d_tag: String = ("✓" if bool(dc.get("done", false)) else ("%d/%d" % [d_prog, d_tgt]))
			var w_tag: String = ("✓" if bool(wc.get("done", false)) else ("%d/%d" % [w_prog, w_tgt]))
			hud._result_retention_lbl.text = ("%s %s (%s)  •  📅 Daily %s  •  📆 Weekly %s  •  📖 %d/%d" % [p_icon, p_name, p_pts_txt, d_tag, w_tag, st_cnt, st_tot]) if is_en_res else ("%s %s (%s)  •  📅 รายวัน %s  •  📆 รายสัปดาห์ %s  •  📖 ตรา %d/%d" % [p_icon, p_name, p_pts_txt, d_tag, w_tag, st_cnt, st_tot])
		if hud._result_prestige_bar != null:
			var p_frac: float = clampf(float(prank.get("ratio", 1.0)), 0.0, 1.0)
			hud._result_prestige_bar.max_value = 100.0
			hud._result_prestige_bar.value = p_frac * 100.0

		var unlock_parts: PackedStringArray = PackedStringArray()
		var new_ms_raw: Variant = prog.get("new_milestones", [])
		if new_ms_raw is Array and not (new_ms_raw as Array).is_empty():
			var ms_names: PackedStringArray = PackedStringArray()
			for ms_id_v in (new_ms_raw as Array):
				var ms_id_s: String = String(ms_id_v)
				var ms_disp: String = ms_id_s
				for ms_def in GameConfig.CAREER_MILESTONES:
					if String(ms_def["id"]) == ms_id_s:
						ms_disp = "%s %s" % [String(ms_def["icon"]), String(ms_def["title"])]
						break
				ms_names.append(ms_disp)
			unlock_parts.append(("🏆 New Milestones: " if is_en_res else "🏆 ความสำเร็จใหม่: ") + ", ".join(ms_names))
		var new_t_raw: Variant = prog.get("new_titles", [])
		if new_t_raw is Array and not (new_t_raw as Array).is_empty():
			var t_names: PackedStringArray = PackedStringArray()
			for t_id_v in (new_t_raw as Array):
				var td_u: Dictionary = GameConfig.get_title_def(String(t_id_v))
				t_names.append(String(td_u.get("en", td_u.get("title", String(t_id_v)))) if is_en_res else String(td_u.get("title", String(t_id_v))))
			unlock_parts.append(("🏅 New Titles: " if is_en_res else "🏅 ฉายาใหม่: ") + ", ".join(t_names))
		if hud._result_unlocks_lbl != null:
			if not unlock_parts.is_empty():
				hud._result_unlocks_lbl.text = "  |  ".join(unlock_parts)
				hud._result_unlocks_lbl.visible = true
			else:
				hud._result_unlocks_lbl.visible = false
		if leveled_up or cls_up:
			if AudioManager.get_stream("level_up_fanfare") != null:
				AudioManager.play_sfx("level_up_fanfare", -2.5)
		elif not unlock_parts.is_empty():
			if AudioManager.get_stream("milestone_unlock") != null:
				AudioManager.play_sfx("milestone_unlock", -2.5)

	if hud._result_recap_card != null:
		var recap: Dictionary = {}
		var raw_prog_recap: Variant = prog.get("combat_recap", null)
		if raw_prog_recap is Dictionary and not (raw_prog_recap as Dictionary).is_empty():
			recap = raw_prog_recap as Dictionary
		elif is_instance_valid(pl) and pl.has_method("get_combat_recap_summary"):
			var raw_p_recap: Variant = pl.call("get_combat_recap_summary")
			if raw_p_recap is Dictionary:
				recap = raw_p_recap as Dictionary
		var r_react: int = int(recap.get("elemental_reactions", 0))
		var r_dodge: int = int(recap.get("perfect_dodges", 0))
		var r_break: int = int(recap.get("armor_breaks", 0))
		var r_hs: int = int(recap.get("headshots", 0))
		var r_long: float = float(recap.get("longest_hit_m", 0.0))
		hud._result_recap_card.visible = true
		if is_victory:
			if hud._result_recap_style != null:
				hud._result_recap_style.border_color = GhibliUI.HONEY_GOLD
			if hud._result_recap_title_lbl != null:
				hud._result_recap_title_lbl.text = "⚡ Combat Highlights" if is_en_res else "⚡ ไฮไลต์คอมแบตระดับตำนาน (Combat Highlights)"
				hud._result_recap_title_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
			if hud._result_recap_body_lbl != null:
				hud._result_recap_body_lbl.text = ("✨ Elemental Reactions: %d   •   ⚡ Perfect Dodges: %d   •   🛡️ Armor Breaks: %d" % [r_react, r_dodge, r_break]) if is_en_res else ("✨ ปฏิกิริยาธาตุ (Elemental Reactions): %d   •   ⚡ หลบพริ้ว (Perfect Dodges): %d   •   🛡️ เจาะเกราะ (Armor Breaks): %d" % [r_react, r_dodge, r_break])
			if hud._result_recap_stats_lbl != null:
				var mob_s111 := _format_mobility_telemetry_suffix(prog, is_en_res)
				hud._result_recap_stats_lbl.text = (("🎯 Headshots: %d   •   📏 Longest Hit: %.1fm" % [r_hs, r_long]) if is_en_res else ("🎯 ยิงหัว (Headshots): %d   •   📏 ระยะยิงไกลสุด (Longest Hit): %.1f ม." % [r_hs, r_long])) + mob_s111
		else:
			if hud._result_recap_style != null:
				hud._result_recap_style.border_color = GhibliUI.TERRACOTTA
			if hud._result_recap_title_lbl != null:
				hud._result_recap_title_lbl.text = "📋 Death Recap" if is_en_res else "📋 สรุปความเสียหายก่อนพลาดท่า (Death Recap)"
				hud._result_recap_title_lbl.add_theme_color_override("font_color", Color(1.0, 0.72, 0.60))
			var raw_dmg_list: Variant = recap.get("recent_damage", [])
			var dmg_lines: PackedStringArray = PackedStringArray()
			if raw_dmg_list is Array and not (raw_dmg_list as Array).is_empty():
				var sorted_dmg: Array = (raw_dmg_list as Array).duplicate()
				sorted_dmg.sort_custom(func(a: Variant, b: Variant) -> bool:
					var da: float = float((a as Dictionary).get("damage", 0.0)) if a is Dictionary else 0.0
					var db: float = float((b as Dictionary).get("damage", 0.0)) if b is Dictionary else 0.0
					return da > db
				)
				for di in range(mini(3, sorted_dmg.size())):
					if not (sorted_dmg[di] is Dictionary):
						continue
					var d_e: Dictionary = sorted_dmg[di] as Dictionary
					var atk_n: String = String(d_e.get("attacker_name", "Enemy" if is_en_res else "ศัตรู"))
					var src_n: String = String(d_e.get("source", "Attack" if is_en_res else "โจมตี"))
					var dmg_amt: int = int(round(float(d_e.get("damage", 0.0))))
					var hits_n: int = maxi(1, int(d_e.get("hits", 1)))
					dmg_lines.append(("• %s • %s • -%d DMG (%d hits)" % [atk_n, src_n, dmg_amt, hits_n]) if is_en_res else ("• %s • %s • -%d DMG (%d นัด)" % [atk_n, src_n, dmg_amt, hits_n]))
			if dmg_lines.is_empty():
				dmg_lines.append("• Eliminated during the final skirmish" if is_en_res else "• ได้รับความเสียหายฉับพลันจากสมรภูมิสุดท้าย")
			if hud._result_recap_body_lbl != null:
				hud._result_recap_body_lbl.text = "\n".join(dmg_lines)
			if hud._result_recap_stats_lbl != null:
				var mob_d111 := _format_mobility_telemetry_suffix(prog, is_en_res)
				hud._result_recap_stats_lbl.text = (("✨ Reactions %d  •  ⚡ Dodges %d  •  🛡️ Breaks %d  •  🎯 Headshots %d  •  📏 Longest %.1fm" % [r_react, r_dodge, r_break, r_hs, r_long]) if is_en_res else ("✨ ธาตุ %d  •  ⚡ หลบพริ้ว %d  •  🛡️ เจาะเกราะ %d  •  🎯 หัว %d  •  📏 ไกลสุด %.1f ม." % [r_react, r_dodge, r_break, r_hs, r_long])) + mob_d111

		# Round 94: Populate Timestamped Match Combat Timeline Highlight Chips!
		if _timeline_flow != null and is_instance_valid(_timeline_flow):
			for ch_tl in _timeline_flow.get_children():
				ch_tl.queue_free()
			var raw_tl: Variant = prog.get("match_timeline", [])
			var tl_arr: Array = (raw_tl as Array) if (raw_tl is Array) else []
			if tl_arr.is_empty() and hud._world != null and ("match_timeline" in hud._world) and hud._world.match_timeline != null:
				tl_arr = hud._world.match_timeline.get_highlights(5)
			if not tl_arr.is_empty():
				var has_peak := false
				for ti in range(mini(5, tl_arr.size())):
					if not (tl_arr[ti] is Dictionary):
						continue
					var te: Dictionary = tl_arr[ti] as Dictionary
					var acc_c: Color = te.get("color", GhibliUI.HONEY_GOLD) if (te.get("color") is Color) else GhibliUI.HONEY_GOLD
					if int(te.get("priority", 2)) >= 4:
						has_peak = true
					var pill := PanelContainer.new()
					pill.name = "TimelineChip_%d" % ti
					pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.08, 0.11, 0.10, 0.92), acc_c, 7, 2, 1, 7, 2))
					var plbl := Label.new()
					var t_txt := String(te.get("en" if is_en_res else "th", te.get("en", "")))
					plbl.text = "%s %s %s" % [String(te.get("time_str", "00:00")), String(te.get("icon", "✦")), t_txt]
					plbl.add_theme_font_size_override("font_size", 12)
					plbl.add_theme_color_override("font_color", acc_c.lerp(Color.WHITE, 0.35))
					hud._apply_outline(plbl, 2)
					pill.add_child(plbl)
					_timeline_flow.add_child(pill)
				_timeline_flow.visible = true
				if has_peak or is_victory:
					AudioManager.play_sfx("timeline_mvp_fanfare", -5.5)
				else:
					AudioManager.play_sfx("timeline_highlight_chime", -6.0)
			else:
				_timeline_flow.visible = false
		if _rival_summary_lbl != null and is_instance_valid(_rival_summary_lbl):
			var rv_txt: String = String(prog.get("rivalry_summary", ""))
			if rv_txt.is_empty() and hud._world != null and ("nemesis_service" in hud._world) and hud._world.nemesis_service != null and is_instance_valid(hud._player):
				rv_txt = hud._world.nemesis_service.get_post_match_rivalry_summary(hud._player.entity_id, is_en_res)
			_rival_summary_lbl.text = rv_txt
			_rival_summary_lbl.visible = not rv_txt.is_empty()

	if hud._result_duel_lbl != null:
		if not duel_history.is_empty():
			var parts: PackedStringArray = PackedStringArray()
			for entry_raw in duel_history:
				var e: Dictionary = entry_raw
				var od_tag := "⚡" if bool(e.get("overdrive", false)) else ""
				parts.append("R%d: %s (%ds%s)" % [int(e.get("round", 1)), String(e.get("winner", "?")), int(round(float(e.get("duration", 0.0)))), od_tag])
			hud._result_duel_lbl.text = ("⚔️ Duel Rounds: " if is_en_res else "⚔️ สรุปการดวลรายรอบ: ") + "  •  ".join(parts)
			hud._result_duel_lbl.visible = true
		else:
			hud._result_duel_lbl.visible = false

	_lan_rematch_requested = false
	if _lan_rematch_status_lbl != null and is_instance_valid(_lan_rematch_status_lbl):
		_lan_rematch_status_lbl.text = ""
		_lan_rematch_status_lbl.visible = false
	refresh_lan_result_buttons(NetworkManager.is_remote_lan_client(), false)


func refresh_lan_result_buttons(is_remote_client: bool = false, rematch_requested: bool = false) -> void:
	_lan_rematch_requested = rematch_requested
	var is_en_b: bool = (GameConfig.ui_language == "en")
	if hud._result_again_btn != null and is_instance_valid(hud._result_again_btn):
		if is_remote_client:
			if rematch_requested:
				hud._result_again_btn.text = "⏳ Rematch Sent — Waiting for Host..." if is_en_b else "⏳ ส่งคำขอแล้ว — รอโฮสต์กดเริ่มใหม่..."
				hud._result_again_btn.disabled = true
			else:
				hud._result_again_btn.text = "🔄 Request Rematch (Ping Host)" if is_en_b else "🔄 ขอเล่นอีกครั้ง (ส่งถึงโฮสต์)"
				hud._result_again_btn.disabled = false
		else:
			hud._result_again_btn.text = GameConfig.tr_ui("result_play_again", "⚔️ เล่นใหม่อีกครั้ง (PLAY AGAIN)")
			hud._result_again_btn.disabled = false
	if hud._result_menu_btn != null and is_instance_valid(hud._result_menu_btn):
		if is_remote_client:
			hud._result_menu_btn.text = "🚪 Leave LAN Room" if is_en_b else "🚪 ออกจากห้อง LAN"
		elif NetworkManager != null and NetworkManager.is_networked:
			hud._result_menu_btn.text = "🏠 Return to LAN Room (Keep Room)" if is_en_b else "🏠 กลับห้อง LAN (ไม่หลุดห้อง)"
		else:
			hud._result_menu_btn.text = GameConfig.tr_ui("hud_return_lobby", "🏠 กลับหน้าเมนูหลัก")


func set_lan_rematch_requested(requested: bool) -> void:
	refresh_lan_result_buttons(true, requested)
	if requested and _lan_rematch_status_lbl != null and is_instance_valid(_lan_rematch_status_lbl):
		var is_en_b: bool = (GameConfig.ui_language == "en")
		_lan_rematch_status_lbl.text = "📨 Rematch request sent to Host — waiting for restart..." if is_en_b else "📨 ส่งคำขอแก้มือถึงโฮสต์แล้ว — รอโฮสต์กดเริ่มรอบใหม่..."
		_lan_rematch_status_lbl.add_theme_color_override("font_color", Color(0.62, 0.90, 1.0))
		_lan_rematch_status_lbl.visible = true
	if hud._result_overlay != null and hud._result_overlay.visible:
		focus_overlay_for_gamepad(hud._result_overlay, hud._result_menu_btn if requested else hud._result_again_btn)


func _format_mobility_telemetry_suffix(prog: Dictionary, is_en: bool) -> String:
	var raw_snap: Variant = prog.get("telemetry_snapshot", null)
	if not (raw_snap is Dictionary):
		return ""
	var raw_mcd: Variant = (raw_snap as Dictionary).get("move_cd", null)
	if not (raw_mcd is Dictionary):
		return ""
	var mcd := raw_mcd as Dictionary
	var casts_n: int = int(mcd.get("move_ab_casts", 0))
	var sh_sec: float = float(mcd.get("move_cd_shave_sec", 0.0))
	if casts_n <= 0 and sh_sec < 0.05:
		return ""
	return ("   •   💨 Mobility: %d casts (-%.1fs CD)" % [casts_n, sh_sec]) if is_en else ("   •   💨 คล่องตัว: ใช้ %d ครั้ง (ร่น %.1f วิ CD)" % [casts_n, sh_sec])


func show_lan_rematch_request_banner(requester_name: String) -> void:
	if _lan_rematch_status_lbl == null or not is_instance_valid(_lan_rematch_status_lbl):
		return
	var is_en_b: bool = (GameConfig.ui_language == "en")
	var clean_n: String = requester_name.strip_edges()
	if clean_n.is_empty():
		clean_n = "Partner" if is_en_b else "เพื่อนร่วมห้อง"
	_lan_rematch_status_lbl.text = ("🤝 %s wants a Rematch! Click PLAY AGAIN to restart." % clean_n) if is_en_b else ("🤝 %s ขอเล่นแก้มืออีกครั้ง! กดเล่นใหม่ได้เลย" % clean_n)
	_lan_rematch_status_lbl.add_theme_color_override("font_color", Color(0.46, 0.98, 0.68))
	_lan_rematch_status_lbl.visible = true


func refresh_cozy_clean_hud_btn() -> void:
	var is_explore: bool = (GameConfig.match_pace == "explore")
	var modal_open: bool = hud.is_pause_open() or hud.is_map_open() or (hud._result_overlay != null and hud._result_overlay.visible)
	if hud._cozy_clean_hud_btn != null and is_instance_valid(hud._cozy_clean_hud_btn):
		hud._cozy_clean_hud_btn.text = GameConfig.tr_keyed("🌿 Clean View [{photo}]", "🌿 ซ่อน HUD ชมวิว [{photo}]")
		hud._cozy_clean_hud_btn.tooltip_text = GameConfig.tr_keyed("Toggle distraction-free Cozy Tour Clean View (hides HUD & 3D labels)", "สลับโหมดชมวิวสะอาดตา (ซ่อนแผง HUD และป้าย 3 มิติทั้งหมด)")
		hud._cozy_clean_hud_btn.visible = is_explore and (not hud._photo_mode_hud)
	if hud._cozy_clean_restore_btn != null and is_instance_valid(hud._cozy_clean_restore_btn):
		hud._cozy_clean_restore_btn.text = GameConfig.tr_keyed("🌿 Restore HUD [{photo}]", "🌿 แสดง HUD [{photo}]")
	if hud._cozy_clean_restore_pill != null and is_instance_valid(hud._cozy_clean_restore_pill):
		hud._cozy_clean_restore_pill.visible = is_explore and hud._photo_mode_hud and (not modal_open)


func refresh_sandbox_state() -> void:
	var is_net_lan: bool = (NetworkManager != null and NetworkManager.is_networked)
	var is_client_lan: bool = is_net_lan and hud != null and hud.is_inside_tree() and hud.multiplayer.multiplayer_peer != null and (not hud.multiplayer.is_server())
	var is_host_lan: bool = is_net_lan and (not is_client_lan)
	if hud._sandbox_hdr_lbl != null and is_instance_valid(hud._sandbox_hdr_lbl):
		if is_host_lan:
			hud._sandbox_hdr_lbl.text = GameConfig.tr_keyed("🛠️ Host Sandbox (LAN Host Only)", "🛠️ สนามซ้อม (เฉพาะโฮสต์ LAN)")
		else:
			hud._sandbox_hdr_lbl.text = GameConfig.tr_ui("hud_sandbox_hdr", "🛠️ สนามซ้อม (Alt+คลิก)")
	if hud._sandbox_bot_btn != null and is_instance_valid(hud._sandbox_bot_btn):
		hud._sandbox_bot_btn.disabled = is_net_lan
		if is_net_lan:
			hud._sandbox_bot_btn.tooltip_text = GameConfig.tr_keyed("Sparring Bot disabled in LAN", "ปิดบอทซ้อมในโหมด LAN")
		else:
			hud._sandbox_bot_btn.tooltip_text = GameConfig.tr_keyed("🤖 Sparring Bot Active (Click to dismiss)", "🤖 บอทซ้อมกำลังทำงาน (คลิกเพื่อเก็บ)") if hud._sandbox_sparring_active else GameConfig.tr_keyed("Spawn / Dismiss Sparring Bot (Test elemental combos & dodges)", "เสก / เก็บอัศวินบอทซ้อมมือ (ทดสอบคอมโบธาตุ & หลบพริ้ว)")


func refresh_sandbox_localized_labels() -> void:
	refresh_sandbox_state()
	if hud._sandbox_collapse_btn != null and is_instance_valid(hud._sandbox_collapse_btn):
		hud._sandbox_collapse_btn.tooltip_text = GameConfig.tr_keyed("Collapse / Expand Sandbox Panel", "ย่อ/ขยายแผง Sandbox")
	for cid_key in hud._sandbox_class_btns.keys():
		var cbtn: Button = hud._sandbox_class_btns[cid_key] as Button
		if is_instance_valid(cbtn):
			cbtn.tooltip_text = GameConfig.tr_keyed("Switch class to %s immediately", "สลับคลาสเป็น %s ทันที") % String(cid_key).capitalize()
	if hud._sandbox_tier_btn != null and is_instance_valid(hud._sandbox_tier_btn):
		hud._sandbox_tier_btn.text = GameConfig.tr_keyed("⭐ Weapon Tier", "⭐ ระดับอาวุธ")
		hud._sandbox_tier_btn.tooltip_text = GameConfig.tr_keyed("Cycle weapon tier: Common → Rare → Epic → Legendary → ★ Starforged", "วนระดับอาวุธ Common → Rare → Epic → Legendary → ★ Starforged")
	if hud._sandbox_refill_btn != null and is_instance_valid(hud._sandbox_refill_btn):
		hud._sandbox_refill_btn.text = GameConfig.tr_keyed("⚡ Full Power", "⚡ เต็มพลัง")
		hud._sandbox_refill_btn.tooltip_text = GameConfig.tr_keyed("Refill HP / Armor / 100% Overcharge + Reset Cooldowns + Shards!", "เติม HP / เกราะ / Overcharge 100% + รีเซ็ตคูลดาวน์ + Shards!")
	if hud._sandbox_tod_btn != null and is_instance_valid(hud._sandbox_tod_btn):
		hud._sandbox_tod_btn.text = GameConfig.tr_keyed("🌤️ Time", "🌤️ แสงเวลา")
		hud._sandbox_tod_btn.tooltip_text = GameConfig.tr_keyed("Cycle time of day: Morning → Sunset → Twilight", "สลับเวลา เช้า → เย็น → ค่ำ แบบเรียลไทม์")
	if hud._sandbox_weather_btn != null and is_instance_valid(hud._sandbox_weather_btn):
		hud._sandbox_weather_btn.text = GameConfig.tr_keyed("🌦️ Weather", "🌦️ อากาศ")
		hud._sandbox_weather_btn.tooltip_text = GameConfig.tr_keyed("Cycle weather & test Weather-Elemental Synergy", "สลับสภาพอากาศ & ทดสอบ Weather-Elemental Synergy")
	if hud._sandbox_bot_btn != null and is_instance_valid(hud._sandbox_bot_btn):
		hud._sandbox_bot_btn.text = GameConfig.tr_keyed("🤖 Spar Bot", "🤖 บอทซ้อม")
	refresh_sandbox_state()
	if hud._sandbox_mutator_btn != null and is_instance_valid(hud._sandbox_mutator_btn):
		var is_en_sb := (GameConfig.ui_language == "en")
		var cur_mod_sb: String = String(GameConfig.active_realm_modifier)
		hud._sandbox_mutator_btn.text = RealmModifierService.get_badge_text(cur_mod_sb, is_en_sb) if RealmModifierService.is_custom(cur_mod_sb) else GameConfig.tr_keyed("✨ Rules", "✨ กฎพิเศษ")
		hud._sandbox_mutator_btn.tooltip_text = GameConfig.tr_keyed("Cycle Realm Rules live (Sky-Leap, Turbo Forge, Blizzard...)", "สลับกฎพิเศษ Realm Rules สดทันที (ลอยฟ้า, หลอมสปีด, พายุหิมะ...)")


## Round 114 (Phase 7 Sprint 2): Live Cozy Tour Sandbox Realm Mutator cycler (zero game_world LOC bloat!).
func sandbox_cycle_realm_mutator() -> String:
	var ids: Array[String] = RealmModifierService.get_all_ids()
	if ids.is_empty():
		return "classic"
	var cur_idx: int = ids.find(String(GameConfig.active_realm_modifier))
	var next_id: String = ids[(cur_idx + 1) % ids.size()]
	GameConfig.set_realm_modifier(next_id, false)
	AudioManager.play_sfx("modifier_select_chime", -5.0)
	var forced_w: String = RealmModifierService.get_rule_string(next_id, "force_weather", "")
	if hud._world != null and hud._world.has_method("set_dynamic_weather"):
		if forced_w == "snow":
			hud._world.call("set_dynamic_weather", "alpine_snow_drift")
		elif not forced_w.is_empty():
			hud._world.call("set_dynamic_weather", forced_w)
		elif next_id == "classic":
			hud._world.call("set_dynamic_weather", "clear")
	var is_en_m := (GameConfig.ui_language == "en")
	if hud._sandbox_mutator_btn != null and is_instance_valid(hud._sandbox_mutator_btn):
		hud._sandbox_mutator_btn.text = RealmModifierService.get_badge_text(next_id, is_en_m) if RealmModifierService.is_custom(next_id) else GameConfig.tr_keyed("✨ Rules", "✨ กฎพิเศษ")
	if hud.has_method("_update_weather_status_pill"):
		hud.call("_update_weather_status_pill")
	if hud.has_method("refresh_world_status"):
		hud.call("refresh_world_status")
	if hud.has_method("push_combat_popup"):
		var m_lbl: String = RealmModifierService.get_localized_name(next_id, is_en_m)
		hud.call("push_combat_popup", ("✨ Realm Rule: %s" % m_lbl) if is_en_m else ("✨ กฎพิเศษ: %s" % m_lbl), RealmModifierService.get_accent_color(next_id))
	if RealmModifierService.is_custom(next_id) and hud.has_method("push_kill_feed"):
		hud.call("push_kill_feed", "%s %s — %s" % [GameConfig.tr_keyed("✨ REALM MODIFIER:", "✨ กฎพิเศษประจำแมตช์:"), RealmModifierService.get_localized_name(next_id, is_en_m), RealmModifierService.get_localized_desc(next_id, is_en_m)], RealmModifierService.get_accent_color(next_id))
	return next_id


func apply_core_ui_language() -> void:
	if hud._hud_shards_tag_lbl != null and is_instance_valid(hud._hud_shards_tag_lbl):
		hud._hud_shards_tag_lbl.text = GameConfig.tr_ui("hud_shards", "SHARDS")
	if hud._arm_bar != null and is_instance_valid(hud._arm_bar):
		hud._arm_bar.prefix_label = GameConfig.tr_ui("hud_armor", "เกราะ")
		if is_instance_valid(hud._player):
			hud._arm_bar.set_vitals(hud._player.armor, hud._player.max_armor)
	if hud._hp_bar != null and is_instance_valid(hud._hp_bar):
		hud._hp_bar.prefix_label = GameConfig.tr_ui("hud_hp", "พลังชีวิต")
		if is_instance_valid(hud._player):
			hud._hp_bar.set_vitals(hud._player.hp, hud._player.max_hp)
	if hud._hp_pot_cap_lbl != null and is_instance_valid(hud._hp_pot_cap_lbl):
		hud._hp_pot_cap_lbl.text = GameConfig.tr_ui("hud_potion_hp", "ยา HP")
	if hud._arm_pot_cap_lbl != null and is_instance_valid(hud._arm_pot_cap_lbl):
		hud._arm_pot_cap_lbl.text = GameConfig.tr_ui("hud_potion_armor", "ยาเกราะ")
	if hud._campfire_cap_lbl != null and is_instance_valid(hud._campfire_cap_lbl):
		hud._campfire_cap_lbl.text = GameConfig.tr_ui("hud_campfire", "กองไฟฟื้นฟู")
	if hud._storm_warn != null and is_instance_valid(hud._storm_warn):
		hud._storm_warn.text = GameConfig.tr_ui("hud_storm_warn")
	if hud._perk_draft_hdr_lbl != null and is_instance_valid(hud._perk_draft_hdr_lbl):
		hud._perk_draft_hdr_lbl.text = GameConfig.tr_ui("hud_perk_draft_hdr")
	refresh_sandbox_state()
	if hud._map_layer_hdr_lbl != null and is_instance_valid(hud._map_layer_hdr_lbl):
		hud._map_layer_hdr_lbl.text = GameConfig.tr_ui("hud_map_presets_hdr")
	if hud._map_legend_foot_lbl != null and is_instance_valid(hud._map_legend_foot_lbl):
		hud._map_legend_foot_lbl.text = GameConfig.tr_ui("hud_map_legend_foot")
	if hud._leader_hdr_lbl != null and is_instance_valid(hud._leader_hdr_lbl):
		hud._leader_hdr_lbl.text = GameConfig.tr_ui("hud_top3_hdr")
	if hud._pause_title_lbl != null and is_instance_valid(hud._pause_title_lbl):
		hud._pause_title_lbl.text = GameConfig.tr_ui("hud_pause_title", "⏸️ พักเกม (PAUSED)")
	if hud._pause_controls_tab_btn != null and is_instance_valid(hud._pause_controls_tab_btn):
		hud._pause_controls_tab_btn.text = GameConfig.tr_ui("hud_pause_controls_tab")
	if hud._pause_a11y_tab_btn != null and is_instance_valid(hud._pause_a11y_tab_btn):
		hud._pause_a11y_tab_btn.text = GameConfig.tr_ui("hud_pause_a11y_tab")
	if hud._pause_controls_hdr_lbl != null and is_instance_valid(hud._pause_controls_hdr_lbl):
		hud._pause_controls_hdr_lbl.text = GameConfig.tr_ui("hud_pause_controls_hdr")
	if hud._pause_a11y_hdr_lbl != null and is_instance_valid(hud._pause_a11y_hdr_lbl):
		hud._pause_a11y_hdr_lbl.text = GameConfig.tr_ui("hud_pause_a11y_hdr")
	if hud._pause_cb_lbl != null and is_instance_valid(hud._pause_cb_lbl):
		hud._pause_cb_lbl.text = GameConfig.tr_ui("cb_label")
	if hud._pause_lang_lbl != null and is_instance_valid(hud._pause_lang_lbl):
		hud._pause_lang_lbl.text = GameConfig.tr_ui("lang_label")
	if hud._pause_kb_reset_btn != null and is_instance_valid(hud._pause_kb_reset_btn):
		hud._pause_kb_reset_btn.text = GameConfig.tr_ui("keybind_reset")
	if hud._pause_sens_lbl != null and is_instance_valid(hud._pause_sens_lbl):
		hud._pause_sens_lbl.text = GameConfig.tr_ui("settings_mouse_sens")
	if hud._pause_master_lbl != null and is_instance_valid(hud._pause_master_lbl):
		hud._pause_master_lbl.text = GameConfig.tr_ui("settings_master_vol")
	if hud._pause_sfx_lbl != null and is_instance_valid(hud._pause_sfx_lbl):
		hud._pause_sfx_lbl.text = GameConfig.tr_ui("settings_sfx_vol")
	if hud._pause_music_lbl != null and is_instance_valid(hud._pause_music_lbl):
		hud._pause_music_lbl.text = GameConfig.tr_ui("settings_bgm_vol")
	if hud._pause_shadow_lbl != null and is_instance_valid(hud._pause_shadow_lbl):
		hud._pause_shadow_lbl.text = GameConfig.tr_ui("settings_shadow")
	if hud._pause_fov_lbl != null and is_instance_valid(hud._pause_fov_lbl):
		hud._pause_fov_lbl.text = GameConfig.tr_ui("settings_fov")
	if hud._pause_uis_lbl != null and is_instance_valid(hud._pause_uis_lbl):
		hud._pause_uis_lbl.text = GameConfig.tr_ui("settings_ui_scale")
	if hud._pause_leader_hdr_lbl != null and is_instance_valid(hud._pause_leader_hdr_lbl):
		hud._pause_leader_hdr_lbl.text = GameConfig.tr_ui("hud_pause_top3_hdr")
	if hud._pause_auto_pickup_check != null and is_instance_valid(hud._pause_auto_pickup_check):
		hud._pause_auto_pickup_check.text = GameConfig.tr_ui("settings_auto_pickup")
	if hud._pause_invert_y_check != null and is_instance_valid(hud._pause_invert_y_check):
		hud._pause_invert_y_check.text = GameConfig.tr_ui("settings_invert_y")
	if hud._perf_hud_check != null and is_instance_valid(hud._perf_hud_check):
		hud._perf_hud_check.text = "📊 FPS HUD"
	if hud._pause_resume_btn != null and is_instance_valid(hud._pause_resume_btn):
		hud._pause_resume_btn.text = GameConfig.tr_ui("hud_resume", "▶ เล่นต่อ (Resume)")
	if hud._pause_quit_btn != null and is_instance_valid(hud._pause_quit_btn):
		hud._pause_quit_btn.text = GameConfig.tr_ui("hud_return_lobby", "🏠 กลับหน้าเมนูหลัก (Main Menu)")
	if hud._result_again_btn != null and is_instance_valid(hud._result_again_btn):
		hud._result_again_btn.text = GameConfig.tr_ui("result_play_again", "⚔️ เล่นใหม่อีกครั้ง (PLAY AGAIN)")
	if hud._result_menu_btn != null and is_instance_valid(hud._result_menu_btn):
		hud._result_menu_btn.text = GameConfig.tr_ui("hud_return_lobby", "🏠 กลับหน้าเมนูหลัก")
	if hud._podium_emote_btn != null and is_instance_valid(hud._podium_emote_btn):
		hud._podium_emote_btn.text = GameConfig.tr_ui("result_podium_emote")
	if hud._spectator_ping_danger_btn != null and is_instance_valid(hud._spectator_ping_danger_btn):
		hud._spectator_ping_danger_btn.text = GameConfig.tr_keyed("⚠️ Ping Danger [{ping}]", "⚠️ ปักหมุดอันตราย [{ping}]")
	if hud._spectator_ping_forge_btn != null and is_instance_valid(hud._spectator_ping_forge_btn):
		hud._spectator_ping_forge_btn.text = GameConfig.tr_keyed("🔥 Ping Revive Forge [{special}]", "🔥 ชี้เตาชุบชีวิต [{special}]")
	if hud._training_dps_title_lbl != null and is_instance_valid(hud._training_dps_title_lbl):
		hud._training_dps_title_lbl.text = GameConfig.tr_keyed("🎯 Training Range DPS", "🎯 สนามซ้อมยิง (Training DPS)")
	if _practice_dps_last_snap.size() > 0:
		sync_practice_dps_telemetry(_practice_dps_last_snap)
	refresh_realm_modifier_badge()
	hud._sync_pause_a11y_controls(false)
	refresh_pause_passive_and_shadow_labels()
	refresh_sandbox_localized_labels()
	apply_colorblind_vital_accents()
	hud._sync_hud_keycap_labels()
	if hud._world != null:
		hud.refresh_world_status()


func apply_colorblind_vital_accents() -> void:
	var is_cb: bool = (GameConfig.colorblind_mode != "normal")
	var hp_col: Color = GhibliUI.SAGE_EMERALD
	var arm_col: Color = GhibliUI.SKY_CERULEAN
	if is_cb:
		hp_col = GameConfig.get_cb_color("objective_gold", GameConfig.get_cb_color("boss_hit", Color(0.98, 0.78, 0.20))).darkened(0.10)
		arm_col = GameConfig.get_cb_color("ally_safe", GameConfig.get_cb_color("armor_hit", Color(0.18, 0.78, 1.0)))
	if hud._hp_bar != null and is_instance_valid(hud._hp_bar):
		hud._hp_bar.bar_color = hp_col
		hud._hp_bar.low_pulse_color = GameConfig.get_cb_color("threat_arc", Color(0.84, 0.28, 0.22)) if is_cb else Color(0.84, 0.28, 0.22)
		hud._hp_bar.queue_redraw()
	if hud._arm_bar != null and is_instance_valid(hud._arm_bar):
		hud._arm_bar.bar_color = arm_col
		hud._arm_bar.queue_redraw()


func refresh_pause_passive_and_shadow_labels() -> void:
	if hud._pause_passive_lbl != null and is_instance_valid(hud._player):
		var cdef: Dictionary = hud._player.get_class_def() as Dictionary
		if cdef.has("passive"):
			var pdef: Dictionary = cdef["passive"]
			var p_desc_loc: String = ""
			if GameConfig.has_method("get_localized_class_passive"):
				var raw_lp: Variant = GameConfig.call("get_localized_class_passive", hud._player.class_id)
				if raw_lp is Dictionary:
					p_desc_loc = String((raw_lp as Dictionary).get("desc", (raw_lp as Dictionary).get("text", "")))
				elif raw_lp != null:
					p_desc_loc = String(raw_lp)
			var is_en_p: bool = (GameConfig.ui_language == "en")
			var mut_p_line: String = format_pause_mutator_line(is_en_p)
			if is_en_p:
				if p_desc_loc.is_empty():
					const EN_PASSIVE_FALLBACK := {
						"warrior": "Regen +18 Armor/s OOC, +180 Armor on elim & +15% HP",
						"mage": "Potions +30% (+585) & Arcane Flow +8% speed/mana",
						"hunter": "+12% meadow speed & faster bow after Roll",
						"assassin": "Phantom Stride +16% sniper crit >=26m & Blink speed"
					}
					p_desc_loc = String(EN_PASSIVE_FALLBACK.get(hud._player.class_id, String(pdef["name"])))
				hud._pause_passive_lbl.text = ("★ %s Passive (%s): %s" % [String(cdef["title"]), String(pdef["name"]), p_desc_loc]) + mut_p_line
			else:
				hud._pause_passive_lbl.text = ("★ Passive คลาส %s (%s): %s" % [String(cdef["title"]), String(pdef["name"]), p_desc_loc if not p_desc_loc.is_empty() else String(pdef["desc"])]) + mut_p_line
	if hud._shadow_opt != null and hud._shadow_opt.item_count >= 3:
		if GameConfig.ui_language == "en":
			hud._shadow_opt.set_item_text(0, "High")
			hud._shadow_opt.set_item_text(1, "Medium")
			hud._shadow_opt.set_item_text(2, "Low (Off)")
		else:
			hud._shadow_opt.set_item_text(0, "สูง (High)")
			hud._shadow_opt.set_item_text(1, "กลาง (Med)")
			hud._shadow_opt.set_item_text(2, "ปิดเงา (Low)")


## Round 115 (Phase 7 Sprint 3): In-match active Realm Mutator rules line for [ESC] Pause Menu.
func format_pause_mutator_line(is_en: bool) -> String:
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	if not RealmModifierService.is_custom(mod_id):
		return ""
	return "\n✨ %s — %s" % [RealmModifierService.get_localized_name(mod_id, is_en), RealmModifierService.get_localized_desc(mod_id, is_en)]


var _gamepad_badge_panel: PanelContainer = null
var _gamepad_badge_lbl: Label = null
var _realm_mod_badge_panel: PanelContainer = null
var _realm_mod_badge_lbl: Label = null
var _realm_mod_badge_style: StyleBoxFlat = null
var _timeline_flow: HFlowContainer = null
var _rival_summary_lbl: Label = null
var _practice_dps_box: VBoxContainer = null
var _practice_dps_peak_lbl: Label = null
var _practice_dps_src_lbl: Label = null
var _practice_dps_reset_btn: Button = null
var _practice_dps_last_snap: Dictionary = {}
var _lan_rematch_status_lbl: Label = null
var _lan_rematch_requested: bool = false


func _ensure_practice_dps_telemetry_ui() -> void:
	if _practice_dps_box != null and is_instance_valid(_practice_dps_box):
		return
	if hud == null or hud._training_dps_panel == null or not is_instance_valid(hud._training_dps_panel):
		return
	if hud._training_dps_panel.get_child_count() <= 0:
		return
	var td_vb := hud._training_dps_panel.get_child(0) as VBoxContainer
	if td_vb == null:
		return
	hud._training_dps_panel.mouse_filter = Control.MOUSE_FILTER_PASS
	td_vb.mouse_filter = Control.MOUSE_FILTER_PASS
	_practice_dps_box = VBoxContainer.new()
	_practice_dps_box.name = "PracticeDpsTelemetryBox"
	_practice_dps_box.add_theme_constant_override("separation", 2)
	_practice_dps_box.mouse_filter = Control.MOUSE_FILTER_PASS
	td_vb.add_child(_practice_dps_box)

	var sep := ColorRect.new()
	sep.custom_minimum_size = Vector2(0, 1)
	sep.color = Color(0.95, 0.80, 0.38, 0.35)
	sep.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_practice_dps_box.add_child(sep)

	_practice_dps_peak_lbl = Label.new()
	_practice_dps_peak_lbl.name = "PracticeDpsPeakStatsLbl"
	_practice_dps_peak_lbl.add_theme_font_size_override("font_size", 12)
	_practice_dps_peak_lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.56))
	hud._apply_outline(_practice_dps_peak_lbl, 2)
	_practice_dps_box.add_child(_practice_dps_peak_lbl)

	var footer := HBoxContainer.new()
	footer.name = "PracticeDpsFooterRow"
	footer.add_theme_constant_override("separation", 6)
	footer.mouse_filter = Control.MOUSE_FILTER_PASS
	_practice_dps_box.add_child(footer)

	_practice_dps_src_lbl = Label.new()
	_practice_dps_src_lbl.name = "PracticeDpsSourceLbl"
	_practice_dps_src_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_practice_dps_src_lbl.add_theme_font_size_override("font_size", 12)
	_practice_dps_src_lbl.add_theme_color_override("font_color", Color(0.76, 0.96, 0.86))
	hud._apply_outline(_practice_dps_src_lbl, 2)
	footer.add_child(_practice_dps_src_lbl)

	_practice_dps_reset_btn = Button.new()
	_practice_dps_reset_btn.name = "PracticeDpsResetBtn"
	_practice_dps_reset_btn.text = GameConfig.tr_keyed("↺ Reset", "↺ รีเซ็ต")
	_practice_dps_reset_btn.add_theme_font_size_override("font_size", 12)
	_practice_dps_reset_btn.add_theme_color_override("font_color", Color(1.0, 0.95, 0.80))
	_practice_dps_reset_btn.add_theme_stylebox_override("normal", GhibliUI.make_slate_style(Color(0.22, 0.16, 0.14, 0.94), GhibliUI.HONEY_GOLD, 6, 1, 1, 7, 1))
	_practice_dps_reset_btn.add_theme_stylebox_override("hover", GhibliUI.make_slate_style(Color(0.32, 0.22, 0.16, 0.98), Color(1.0, 0.86, 0.36), 6, 1, 1, 7, 1))
	_practice_dps_reset_btn.add_theme_stylebox_override("pressed", GhibliUI.make_slate_style(Color(0.16, 0.12, 0.10, 0.98), GhibliUI.HONEY_GOLD, 6, 1, 1, 7, 1))
	_practice_dps_reset_btn.focus_mode = Control.FOCUS_NONE
	_practice_dps_reset_btn.pressed.connect(func():
		if hud != null and hud._world != null and hud._world.has_method("reset_practice_dps"):
			hud._world.call("reset_practice_dps", true)
	)
	footer.add_child(_practice_dps_reset_btn)


func sync_practice_dps_telemetry(snap: Dictionary, preserve_header: bool = false) -> void:
	_ensure_practice_dps_telemetry_ui()
	_practice_dps_last_snap = snap.duplicate()
	if _practice_dps_box == null or not is_instance_valid(_practice_dps_box):
		return
	var active: bool = bool(snap.get("active", false))
	var peak_dps: float = float(snap.get("peak_dps", 0.0))
	var burst_1s: float = float(snap.get("peak_1s_burst", 0.0))
	var total_dmg: float = float(snap.get("total_damage", 0.0))
	var hits: int = int(snap.get("hit_count", 0))
	var crit_pct: float = float(snap.get("crit_pct", 0.0))
	var src_key: String = String(snap.get("last_source", "dummy"))
	var mile: float = float(snap.get("highest_milestone", 0.0))

	if not active:
		if not preserve_header:
			if hud._training_dps_val_lbl != null:
				hud._training_dps_val_lbl.text = "0 DPS"
			if hud._training_dps_last_lbl != null:
				hud._training_dps_last_lbl.text = GameConfig.tr_keyed("Last Hit: 0", "นัดล่าสุด: 0")
		if _practice_dps_peak_lbl != null:
			_practice_dps_peak_lbl.text = GameConfig.tr_keyed("🔥 Peak 0 • ⚡ 1s 0 • 💥 0", "🔥 สูงสุด 0 • ⚡ 1วิ 0 • 💥 0")
		if _practice_dps_src_lbl != null:
			_practice_dps_src_lbl.text = GameConfig.tr_keyed("🎯 Ready • 0 hits", "🎯 พร้อมซ้อม • 0 นัด")
		if _practice_dps_reset_btn != null:
			_practice_dps_reset_btn.text = GameConfig.tr_keyed("↺ Reset", "↺ รีเซ็ต")
		return

	if hud._training_dps_last_lbl != null:
		hud._training_dps_last_lbl.text = GameConfig.tr_keyed("Last Hit: %.0f", "นัดล่าสุด: %.0f") % maxf(0.0, float(snap.get("last_hit_dmg", 0.0)))

	if _practice_dps_peak_lbl != null:
		_practice_dps_peak_lbl.text = GameConfig.tr_keyed(
			"🔥 Peak %.0f • ⚡ 1s %.0f • 💥 %.0f",
			"🔥 สูงสุด %.0f • ⚡ 1วิ %.0f • 💥 %.0f"
		) % [peak_dps, burst_1s, total_dmg]
	var src_txt: String = GameConfig.tr_keyed("🤖 Spar Bot", "🤖 บอทซ้อม") if src_key == "sparring_bot" else GameConfig.tr_keyed("🎯 Dummy", "🎯 หุ่นซ้อม")
	var mile_tag: String = ""
	if mile >= 2000.0:
		mile_tag = " ★★★"
	elif mile >= 1000.0:
		mile_tag = " ★★"
	elif mile >= 500.0:
		mile_tag = " ★"
	if _practice_dps_src_lbl != null:
		_practice_dps_src_lbl.text = GameConfig.tr_keyed(
			"%s • %dh (%.0f%% Crit)%s",
			"%s • %d นัด (คริ %.0f%%)%s"
		) % [src_txt, hits, crit_pct, mile_tag]
	if _practice_dps_reset_btn != null:
		_practice_dps_reset_btn.text = GameConfig.tr_keyed("↺ Reset", "↺ รีเซ็ต")


func refresh_gamepad_badge() -> void:
	if hud == null or not is_instance_valid(hud):
		return
	var should_show: bool = GameConfig.is_gamepad_active() and (not bool(hud._photo_mode_hud))
	if _gamepad_badge_panel == null or not is_instance_valid(_gamepad_badge_panel):
		if not should_show:
			return
		var p := PanelContainer.new()
		p.name = "GamepadDeviceBadge"
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.size_flags_horizontal = Control.SIZE_SHRINK_END
		p.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 8, 2, 1, 10, 3))
		var lbl := Label.new()
		lbl.name = "GamepadDeviceBadgeLabel"
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		lbl.add_theme_font_size_override("font_size", 12)
		lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.54))
		hud._apply_outline(lbl, 2)
		p.add_child(lbl)
		if hud._top_right_dock != null and is_instance_valid(hud._top_right_dock):
			hud._top_right_dock.add_child(p)
			hud._top_right_dock.move_child(p, mini(1, hud._top_right_dock.get_child_count() - 1))
		else:
			p.anchor_left = 1.0
			p.anchor_right = 1.0
			p.anchor_top = 0.0
			p.anchor_bottom = 0.0
			p.offset_left = -124
			p.offset_right = -14
			p.offset_top = 222
			p.offset_bottom = 250
			hud.add_child(p)
		_gamepad_badge_panel = p
		_gamepad_badge_lbl = lbl
	if is_instance_valid(_gamepad_badge_panel):
		_gamepad_badge_panel.visible = should_show
	if should_show and is_instance_valid(_gamepad_badge_lbl):
		_gamepad_badge_lbl.text = GameConfig.get_gamepad_badge_text()
	refresh_realm_modifier_badge()


func refresh_realm_modifier_badge() -> void:
	if hud == null or not is_instance_valid(hud):
		return
	var mod_id: String = GameConfig.active_realm_modifier
	var should_show: bool = RealmModifierService.is_custom(mod_id) and (not bool(hud._photo_mode_hud))
	if _realm_mod_badge_panel == null or not is_instance_valid(_realm_mod_badge_panel):
		if not should_show:
			return
		var p := PanelContainer.new()
		p.name = "RealmModifierHudBadge"
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.size_flags_horizontal = Control.SIZE_SHRINK_END
		_realm_mod_badge_style = GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, RealmModifierService.get_accent_color(mod_id), 8, 2, 1, 10, 3)
		p.add_theme_stylebox_override("panel", _realm_mod_badge_style)
		var lbl := Label.new()
		lbl.name = "RealmModifierHudBadgeLabel"
		lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		lbl.add_theme_font_size_override("font_size", 12)
		hud._apply_outline(lbl, 2)
		p.add_child(lbl)
		if hud._top_right_dock != null and is_instance_valid(hud._top_right_dock):
			hud._top_right_dock.add_child(p)
			hud._top_right_dock.move_child(p, mini(1, hud._top_right_dock.get_child_count() - 1))
		else:
			p.anchor_left = 1.0
			p.anchor_right = 1.0
			p.anchor_top = 0.0
			p.anchor_bottom = 0.0
			p.offset_left = -156
			p.offset_right = -14
			p.offset_top = 254
			p.offset_bottom = 282
			hud.add_child(p)
		_realm_mod_badge_panel = p
		_realm_mod_badge_lbl = lbl
	if is_instance_valid(_realm_mod_badge_panel):
		_realm_mod_badge_panel.visible = should_show
	if should_show and is_instance_valid(_realm_mod_badge_lbl):
		var acc: Color = RealmModifierService.get_accent_color(mod_id)
		_realm_mod_badge_lbl.text = RealmModifierService.get_badge_text(mod_id, GameConfig.ui_language == "en")
		_realm_mod_badge_lbl.add_theme_color_override("font_color", acc.lightened(0.28))
		if _realm_mod_badge_style != null:
			_realm_mod_badge_style.border_color = acc


func focus_overlay_for_gamepad(overlay: Control, preferred: Control = null) -> void:
	if not GameConfig.is_gamepad_active():
		return
	GamepadUiNavigator.ensure_focus_in_container(overlay, preferred)


func handle_hud_gamepad_input(event: InputEvent) -> bool:
	if not (event is InputEventJoypadButton):
		return false
	if hud._pause_overlay != null and hud._pause_overlay.visible:
		return GamepadUiNavigator.handle_ui_gamepad_input(
			event,
			hud._pause_overlay,
			Callable(),
			func(): hud.emit_signal("resume_requested")
		)
	if hud._result_overlay != null and hud._result_overlay.visible:
		return GamepadUiNavigator.handle_ui_gamepad_input(
			event,
			hud._result_overlay,
			Callable(),
			func(): hud.emit_signal("return_to_menu_requested")
		)
	if hud._map_overlay != null and hud._map_overlay.visible:
		return GamepadUiNavigator.handle_ui_gamepad_input(
			event,
			hud._map_overlay,
			Callable(),
			func(): hud.set_map_open(false)
		)
	return false
