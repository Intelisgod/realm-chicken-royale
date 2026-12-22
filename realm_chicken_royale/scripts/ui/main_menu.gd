extends Control

const UI_ICON_DIR := "res://assets/ui/icons/"
const LOCKER_THUMB_DIR := "res://assets/ui/locker_thumbs/"
const ITEM_CARD_SHADER := preload("res://assets/shaders/item_card.gdshader")
const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")

const LOCKER_CATEGORIES := [
	{"id": "outfit", "label": "👗 ชุดฮีโร่"},
	{"id": "hair", "label": "💇 ทรงผม"},
	{"id": "back", "label": "🪽 ปีก/หลัง"},
	{"id": "head", "label": "👑 หมวกฮีโร่"},
	{"id": "skin", "label": "🎨 สีชุด"},
	{"id": "chicken", "label": "🐥 น้องไก่"},
	{"id": "mount", "label": "🐎 ม้าศึก"},
	{"id": "emote", "label": "💃 ท่า & ลุค"}
]

var _stage_root: Node3D
var _stage_env: Environment
var _stage_sun: DirectionalLight3D
var _stage_fill: DirectionalLight3D
var _stage_rim: DirectionalLight3D
var _showcase_pivot: Node3D
var _cam: Camera3D
var _cam_look_current: Vector3 = Vector3(-0.22, 0.96, 0.0)
var _cam_mode: String = "hero_full"
var _stage_zoom_offset: float = 0.0
var _target_pivot_yaw: float = 0.0
var _has_target_pivot_yaw: bool = false
var _spin_frozen: bool = false
var _stage_lighting_id: String = "morning"
var _locker_photo_mode: bool = false
var _hero_model: Node3D
var _hero_anim: AnimationPlayer
var _chicken_model: Node3D
var _chicken_anim: AnimationPlayer
var _mount_model: Node3D
var _mount_anim: AnimationPlayer
var _stage_vfx_ring: MeshInstance3D
var _stage_vfx_timer: float = 0.0
var _attack_preview_timer: float = 0.0
var _chicken_emote_timer: float = 0.0
var _mount_applied_sig: String = ""
var _focus_chicken: bool = false
var _focus_mount: bool = false
var _is_dragging: bool = false
var _auto_spin_pause: float = 0.0
var _left_panel: PanelContainer
var _chicken_focus_btn: Button
var _locker_chicken_btn: Button
var _locker_mount_btn: Button
var _play_cta_wrap: Control
var _play_cta_btn: Button
var _hint_pill: PanelContainer
var _active_tab: String = "play"
var _active_locker_cat: String = "outfit"
var _mount_subtab: String = "skin" # "skin" or "hair"
var _chicken_subtab: String = "hat" # "hat" or "outfit"
var _tab_buttons: Dictionary = {}
var _tab_panels: Dictionary = {}
var _locker_cat_buttons: Dictionary = {}
var _locker_search_edit: LineEdit
var _locker_fav_only: bool = false
var _locker_fav_only_btn: Button
var _locker_filter_chip: String = "all" # "all", "equipped", "arm_waist", "wings_back", "ghibli", "cute", "cool"
var _locker_filter_chip_buttons: Dictionary = {}
var _locker_filter_chips_row: HBoxContainer
var _locker_themes_btn: Button
var _locker_themes_wrap: VBoxContainer
var _header_preset_opt: OptionButton
var _header_preset_rename_edit: LineEdit
var _header_preset_load_btn: Button
var _chicken_outfit_warn_banner: PanelContainer
var _chicken_outfit_warn_lbl: Label
var _outfit_custom_hair_banner: PanelContainer
var _outfit_custom_hair_lbl: Label
var _hair_color_header_lbl: Label
var _skin_tone_header_lbl: Label
var _locker_count_lbl: Label
var _locker_context_strip: VBoxContainer
var _locker_grid: GridContainer
var _locker_empty_card: PanelContainer
var _locker_empty_lbl: Label
var _locker_reset_filter_btn: Button
var _locker_skin_wrap: VBoxContainer
var _locker_emote_wrap: VBoxContainer
var _locker_preset_box: VBoxContainer
var _locker_studio_bar: PanelContainer
var _studio_spin_btn: Button
var _studio_photo_btn: Button
var _studio_tod_buttons: Dictionary = {}
var _photo_exit_pill: PanelContainer
var _locker_inspector_pill: PanelContainer
var _locker_inspector_lbl: Label
var _locker_gender_buttons: Dictionary = {}
var _chick_swatch_styles: Dictionary = {}
var _hair_color_swatch_styles: Dictionary = {}
var _hair_color_swatch_buttons: Dictionary = {}
var _skin_tone_swatch_styles: Dictionary = {}
var _skin_tone_swatch_buttons: Dictionary = {}
var _chicken_sub_buttons: Dictionary = {}
var _mount_sub_buttons: Dictionary = {}
var _thumb_cache: Dictionary = {}
var _hover_preview_timer: Timer = null
var _hover_preview_pending: Dictionary = {}
var _is_hover_previewing: bool = false

var _name_edit: LineEdit
var _lobby_title_lbl: Label
var _prestige_daily_card: PanelContainer
var _prestige_rank_badge_lbl: Label
var _prestige_rank_bar: ProgressBar
var _daily_contract_lbl: Label
var _weekly_contract_lbl: Label
var _bot_spin: SpinBox
var _ip_edit: LineEdit
var _status_lbl: Label
var _lobby_lbl: Label
var _lan_ready_lbl: Label
var _lan_ip_info_lbl: Label
var _lan_copy_ip_btn: Button
var _lan_ready_btn: Button
var _lan_leave_btn: Button
var _lan_roster_card: PanelContainer
var _lan_force_start_mode: String = ""
var _lan_force_start_msec: int = 0
var _solo_rival_duel_btn: Button
var _lan_ready_status_lbl: Label
var _lan_ping_badge_lbl: Label
var _lan_scan_btn: Button
var _lan_scan_lbl: Label
var _lan_hosts_box: VBoxContainer
var _lan_scanning: bool = false
var _lan_poll_accum: float = 0.0
var _lan_last_hosts_sig: String = ""
var _host_box: VBoxContainer
var _join_box: VBoxContainer
var _class_desc_lbl: Label
var _class_buttons: Dictionary = {}
var _class_card_styles: Dictionary = {}
var _gender_buttons: Dictionary = {}
var _outfit_opt: OptionButton
var _hero_hair_opt: OptionButton
var _hero_hair_color_opt: OptionButton
var _hero_skin_tone_opt: OptionButton
var _back_acc_opt: OptionButton
var _headgear_opt: OptionButton
var _chick_skin_opt: OptionButton
var _chick_hat_opt: OptionButton
var _chick_outfit_opt: OptionButton
var _mount_opt: OptionButton
var _mount_hair_opt: OptionButton
var _mount_gait_btn: Button
var _mount_gait_idx: int = 0

const MOUNT_GAIT_MODES := [
	{"id": "idle", "clip": "AnimalArmature|Idle", "label": "🐾 ยืน", "en": "🐾 Idle", "speed": 1.0},
	{"id": "walk", "clip": "AnimalArmature|Walk", "label": "🐾 เดินช้า", "en": "🐾 Walk", "speed": 1.0},
	{"id": "trot", "clip": "AnimalArmature|Trot", "label": "🐾 วิ่งเหยาะ", "en": "🐾 Trot", "speed": 1.05},
	{"id": "gallop", "clip": "AnimalArmature|Gallop", "label": "🐾 ควบเร็ว", "en": "🐾 Gallop", "speed": 1.12}
]
var _tod_opt: OptionButton
var _pace_opt: OptionButton
var _realm_mod_row: HBoxContainer
var _realm_mod_lbl: Label
var _realm_mod_opt: OptionButton
var _realm_mod_desc_lbl: Label
var _drop_zone_row: HBoxContainer
var _drop_zone_opt: OptionButton
var _sky_drop_check: CheckButton
var _bot_diff_opt: OptionButton
var _duo_bot_check: CheckButton
var _partner_style_row: HBoxContainer
var _partner_skin_opt: OptionButton
var _partner_mount_opt: OptionButton
var _mode_buttons: Dictionary = {}
var _mode_card_styles: Dictionary = {}
var _pace_row: HBoxContainer
var _bot_row: HBoxContainer
var _diff_row: HBoxContainer
var _cozy_info_card: PanelContainer
var _match_options_toggle_btn: Button
var _surprise_realm_btn: Button
var _surprise_realm_banner: PanelContainer
var _surprise_realm_lbl: Label
var _surprise_realm_last_roll: Dictionary = {}
var _match_options_card: PanelContainer
var _match_options_drawer: VBoxContainer
var _match_options_expanded: bool = false
var _cta_lbl: Label
var _cta_mat: ShaderMaterial
var _cta_sb: StyleBoxFlat
var _skin_original_btn: Button
var _onboarding_card: PanelContainer
var _quick_guide_btn: Button
var _guide_dismissed: bool = false
var _bloom_check: CheckButton
var _shadow_opt: OptionButton
var _codex_grid: GridContainer
var _boss_codex_grid: GridContainer
var _boss_codex_summary_lbl: Label
var _history_box: VBoxContainer
var _career_lbl: Label
var _career_xp_lvl_lbl: Label
var _career_xp_bar: ProgressBar
var _career_xp_detail_lbl: Label
var _career_title_opt: OptionButton
var _career_title_summary_lbl: Label
var _career_mastery_box: VBoxContainer
var _career_stat_vals: Dictionary = {}
var _career_stat_titles: Dictionary = {}
var _career_mvp_box: VBoxContainer
var _career_milestones_box: VBoxContainer
var _skin_buttons: Dictionary = {}
var _skin_card_styles: Dictionary = {}
var _sens_slider: HSlider
var _sens_pct_lbl: Label
var _master_slider: HSlider
var _master_pct_lbl: Label
var _sfx_slider: HSlider
var _sfx_pct_lbl: Label
var _music_slider: HSlider
var _music_pct_lbl: Label
var _audio_dev_opt: OptionButton
var _test_audio_btn: Button
var _audio_status_lbl: Label
var _crosshair_preview: LobbyCrosshairPreview
var _crosshair_style_opt: OptionButton
var _crosshair_color_buttons: Dictionary = {}
var _crosshair_color_styles: Dictionary = {}
var _fov_slider: HSlider
var _fov_val_lbl: Label
var _dmg_scale_slider: HSlider
var _dmg_scale_val_lbl: Label
var _ui_scale_slider: HSlider
var _ui_scale_val_lbl: Label
var _shake_lbl: Label
var _shake_slider: HSlider
var _shake_val_lbl: Label
var _auto_pickup_check: CheckButton
var _invert_y_check: CheckButton
var _perf_hud_check: CheckButton
var _hud_minimal_check: CheckButton
var _gameplay_reset_btn: Button
var _gp_section_hdr: Label
var _gp_status_lbl: Label
var _gp_sens_lbl: Label
var _gp_sens_slider: HSlider
var _gp_sens_val_lbl: Label
var _gp_dz_lbl: Label
var _gp_dz_slider: HSlider
var _gp_dz_val_lbl: Label
var _gp_invert_check: CheckButton
var _gp_vib_check: CheckButton
var _gp_glyph_lbl: Label
var _gp_glyph_opt: OptionButton
var _career_section_hdr: Label
var _settings_section_hdr: Label
var _audio_section_hdr: Label
var _a11y_section_hdr: Label
var _cb_lbl: Label
var _colorblind_opt: OptionButton
var _lang_lbl: Label
var _lang_opt: OptionButton
var _keybind_hdr_lbl: Label
var _keybind_grid: GridContainer
var _keybind_buttons: Dictionary = {}
var _keybind_labels: Dictionary = {}
var _keybind_reset_btn: Button
var _keybind_swap_lbl: Label
var _listening_keybind_action: String = ""
var _i18n_ctrls: Dictionary = {}
var _mode_card_labels: Dictionary = {}
var _class_sub_labels: Dictionary = {}
var _locker_chip_btns: Dictionary = {}
var _locker_empty_head_lbl: Label
var _locker_skin_title_lbl: Label
var _locker_emote_hdr_lbl: Label
var _locker_rand_btn: Button
var _stage_atk_btn: Button
var _stage_rand_btn: Button
var _quick_locker_btn: Button
var _cozy_info_lbl: Label
var _career_goto_settings_btn: Button
var _hdr_preset_save_btn: Button
var _hdr_preset_ren_btn: Button
var _guide_title_lbl: Label
var _guide_step_labels: Array[Label] = []
var _guide_ok_btn: Button
var _lan_hdr_lbl: Label
var _lan_host_open_btn: Button
var _lan_join_open_btn: Button
var _lan_start_duo_btn: Button
var _lan_start_cozy_btn: Button
var _lan_start_duel_btn: Button
var _lan_connect_btn: Button
var _lan_ping_hdr_lbl: Label
var _hint_lbl: Label
var _studio_flip_btn: Button
var _studio_rst_zoom_btn: Button
var _photo_exit_btn: Button
var _career_history_hdr: Label
var _locker_themes_hdr_lbl: Label
var _locker_themes_grid: GridContainer
var _locker_emote_buttons: Dictionary = {}
var _locker_emote_atk_btn: Button
var _locker_emote_chick_btn: Button


func _ready() -> void:
	GhibliUI.apply_global_theme(self)
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	_hover_preview_timer = Timer.new()
	_hover_preview_timer.one_shot = true
	_hover_preview_timer.wait_time = 0.14
	_hover_preview_timer.timeout.connect(_apply_pending_hover_preview)
	add_child(_hover_preview_timer)
	_build_3d_stage()
	_build_ui()
	_refresh_class_preview()
	AudioManager.play_bgm("bgm_ghibli_menu", 0.9, -11.5)
	add_child(SelfUpdater.new())  # release build only: "new version - update" button (GitHub Releases)

	NetworkManager.lobby_updated.connect(_on_lobby_updated)
	NetworkManager.game_starting.connect(_on_game_starting)
	NetworkManager.connection_succeeded.connect(_on_connected)
	NetworkManager.connection_failed.connect(_on_conn_failed)
	if not NetworkManager.ready_state_changed.is_connected(_on_ready_state_changed):
		NetworkManager.ready_state_changed.connect(_on_ready_state_changed)
	if not NetworkManager.rtt_ping_updated.is_connected(_on_rtt_ping_updated):
		NetworkManager.rtt_ping_updated.connect(_on_rtt_ping_updated)
	if not AudioManager.audio_settings_changed.is_connected(_sync_audio_ui_controls):
		AudioManager.audio_settings_changed.connect(_sync_audio_ui_controls)
	if not GameConfig.gameplay_settings_changed.is_connected(_sync_gameplay_ui_controls):
		GameConfig.gameplay_settings_changed.connect(_sync_gameplay_ui_controls)
	if GameConfig.has_signal("input_device_changed") and not GameConfig.input_device_changed.is_connected(_on_input_device_changed):
		GameConfig.input_device_changed.connect(_on_input_device_changed)
	_refresh_lobby_hint_label()
	_refresh_gamepad_ui_labels()
	if GameConfig.is_gamepad_active():
		_focus_active_tab_for_gamepad()
	if not GameConfig.pending_disconnect_notice.is_empty():
		var dc_notice: String = GameConfig.pending_disconnect_notice
		GameConfig.pending_disconnect_notice = ""
		_show_host_disconnect_notice(dc_notice)


func _show_host_disconnect_notice(msg: String) -> void:
	if _status_lbl != null and is_instance_valid(_status_lbl):
		_status_lbl.text = msg
	var old_panel := get_node_or_null("HostDisconnectNoticePanel")
	if old_panel != null and is_instance_valid(old_panel):
		old_panel.queue_free()
	var overlay := ColorRect.new()
	overlay.name = "HostDisconnectNoticePanel"
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.color = Color(0.06, 0.08, 0.12, 0.56)
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(overlay)

	var cc := CenterContainer.new()
	cc.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.add_child(cc)

	var card := PanelContainer.new()
	card.custom_minimum_size = Vector2(460, 0)
	card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 14, 22, 18, Color(0.98, 0.95, 0.90, 0.98), 2))
	cc.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 12)
	card.add_child(vb)

	var title_lbl := Label.new()
	title_lbl.name = "HostDisconnectTitleLabel"
	title_lbl.text = GameConfig.tr_ui("lan_disconnect_title", "📡 LAN Host Disconnected")
	title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title_lbl.add_theme_font_size_override("font_size", 18)
	title_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	vb.add_child(title_lbl)

	var body_lbl := Label.new()
	body_lbl.name = "HostDisconnectBodyLabel"
	body_lbl.text = msg
	body_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	body_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body_lbl.add_theme_font_size_override("font_size", 14)
	body_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	vb.add_child(body_lbl)

	var ok_btn := Button.new()
	ok_btn.name = "HostDisconnectDismissBtn"
	ok_btn.text = GameConfig.tr_ui("lan_disconnect_ok", "✓ Got it")
	ok_btn.custom_minimum_size = Vector2(180, 36)
	ok_btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	ok_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(ok_btn, "primary_gold", 8, 16, 6)
	ok_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -5.0)
		if is_instance_valid(overlay):
			overlay.queue_free()
	)
	vb.add_child(ok_btn)


func _exit_tree() -> void:
	_stop_lan_discovery_safe()
	if NetworkManager != null:
		if NetworkManager.ready_state_changed.is_connected(_on_ready_state_changed):
			NetworkManager.ready_state_changed.disconnect(_on_ready_state_changed)
		if NetworkManager.rtt_ping_updated.is_connected(_on_rtt_ping_updated):
			NetworkManager.rtt_ping_updated.disconnect(_on_rtt_ping_updated)
	if AudioManager != null and AudioManager.audio_settings_changed.is_connected(_sync_audio_ui_controls):
		AudioManager.audio_settings_changed.disconnect(_sync_audio_ui_controls)
	if GameConfig != null and GameConfig.gameplay_settings_changed.is_connected(_sync_gameplay_ui_controls):
		GameConfig.gameplay_settings_changed.disconnect(_sync_gameplay_ui_controls)
	if GameConfig != null and GameConfig.has_signal("input_device_changed") and GameConfig.input_device_changed.is_connected(_on_input_device_changed):
		GameConfig.input_device_changed.disconnect(_on_input_device_changed)
	for nd in [_hero_model, _mount_model, _chicken_model]:
		if nd != null and is_instance_valid(nd):
			SkinApplier._retain_node_materials(nd)


func _update_stage_spotlight_visibility() -> void:
	var solo_spotlight := (_active_tab == "locker") and (not _locker_photo_mode)
	if _hero_model != null and is_instance_valid(_hero_model):
		_hero_model.visible = not (solo_spotlight and (_focus_chicken or _focus_mount))
	if _chicken_model != null and is_instance_valid(_chicken_model):
		_chicken_model.visible = not (solo_spotlight and _focus_mount)
	if _mount_model != null and is_instance_valid(_mount_model):
		_mount_model.visible = not (solo_spotlight and _focus_chicken)


func _build_3d_stage() -> void:
	var svc := SubViewportContainer.new()
	svc.set_anchors_preset(Control.PRESET_FULL_RECT)
	svc.stretch = true
	svc.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(svc)

	var vp := SubViewport.new()
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X
	svc.add_child(vp)

	_stage_root = Node3D.new()
	vp.add_child(_stage_root)

	# Warm Studio Ghibli Sunlit Storybook Sky & Soft Meadow Atmosphere
	var env := Environment.new()
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.28, 0.56, 0.84)
	smat.sky_horizon_color = Color(0.90, 0.89, 0.78)
	smat.sky_curve = 0.16
	smat.ground_bottom_color = Color(0.28, 0.43, 0.25)
	smat.ground_horizon_color = Color(0.72, 0.82, 0.64)
	smat.sun_angle_max = 24.0
	sky.sky_material = smat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.96, 0.92, 0.84)
	env.ambient_light_energy = 0.38
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = GameConfig.bloom_enabled
	env.glow_intensity = 0.28
	env.glow_bloom = 0.07
	env.glow_hdr_threshold = 1.15
	env.fog_enabled = true
	env.fog_light_color = Color(0.86, 0.89, 0.82)
	env.fog_density = 0.008
	env.fog_sky_affect = 0.12
	_stage_env = env
	var we := WorldEnvironment.new()
	we.environment = env
	_stage_root.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.93, 0.79)
	sun.light_energy = 1.02
	sun.rotation_degrees = Vector3(-34, 34, 0)
	sun.shadow_enabled = (GameConfig.shadow_quality != "low")
	_stage_sun = sun
	_stage_root.add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_color = Color(0.74, 0.88, 1.0)
	fill.light_energy = 0.30
	fill.rotation_degrees = Vector3(-20, -48, 0)
	_stage_fill = fill
	_stage_root.add_child(fill)

	var rim := DirectionalLight3D.new()
	rim.light_color = Color(1.0, 0.88, 0.68)
	rim.light_energy = 0.35
	rim.rotation_degrees = Vector3(-22, -146, 0)
	_stage_rim = rim
	_stage_root.add_child(rim)

	_cam = Camera3D.new()
	_cam.position = Vector3(-0.56, 1.46, 3.74)
	_cam.look_at_from_position(_cam.position, Vector3(-0.22, 0.96, 0.0), Vector3.UP)
	_stage_root.add_child(_cam)

	_showcase_pivot = Node3D.new()
	_showcase_pivot.position = Vector3(0.42, -0.35, 0.0)
	_stage_root.add_child(_showcase_pivot)

	# Warm golden-sky cast-preview ring on the meadow dais
	var rmesh := TorusMesh.new()
	rmesh.inner_radius = 0.72
	rmesh.outer_radius = 0.90
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color(0.95, 0.76, 0.30, 0.85)
	rmat.emission_enabled = true
	rmat.emission = Color(0.95, 0.76, 0.30)
	rmat.emission_energy_multiplier = 2.6
	rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rmesh.material = rmat
	_stage_vfx_ring = MeshInstance3D.new()
	_stage_vfx_ring.name = "StageCastRing"
	_stage_vfx_ring.mesh = rmesh
	_stage_vfx_ring.position = Vector3(-0.35, 0.05, 0.0)
	_stage_vfx_ring.visible = false
	_stage_vfx_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_showcase_pivot.add_child(_stage_vfx_ring)

	# Warm sunlit meadow pollen / firefly motes around the dais
	var sp := GPUParticles3D.new()
	sp.name = "MenuSparkles"
	sp.position = Vector3(0.15, 1.15, 0.0)
	sp.amount = 24
	sp.lifetime = 4.0
	sp.preprocess = 1.5
	var spmat := ParticleProcessMaterial.new()
	spmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	spmat.emission_box_extents = Vector3(1.9, 1.1, 1.7)
	spmat.direction = Vector3(0.0, 1.0, 0.0)
	spmat.spread = 45.0
	spmat.gravity = Vector3(0.0, 0.10, 0.0)
	spmat.initial_velocity_min = 0.10
	spmat.initial_velocity_max = 0.32
	spmat.scale_min = 0.45
	spmat.scale_max = 1.0
	sp.process_material = spmat
	var sm := SphereMesh.new()
	sm.radius = 0.024
	sm.height = 0.048
	var smat_p := StandardMaterial3D.new()
	smat_p.albedo_color = Color(1.0, 0.92, 0.56)
	smat_p.emission_enabled = true
	smat_p.emission = Color(1.0, 0.88, 0.44)
	smat_p.emission_energy_multiplier = 2.8
	smat_p.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.material = smat_p
	sp.draw_pass_1 = sm
	sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_showcase_pivot.add_child(sp)

	# Pedestal Forge Altar
	if ResourceLoader.exists("res://assets/models/custom/forge_anvil_altar.glb"):
		var fps: PackedScene = load("res://assets/models/custom/forge_anvil_altar.glb")
		if fps != null:
			var altar := fps.instantiate() as Node3D
			altar.scale = Vector3.ONE * 0.75
			altar.position = Vector3(1.25, -0.35, -1.25)
			_showcase_pivot.add_child(altar)

	# Storybook Sunlit Stone & Sage-Moss Meadow Dais
	var cyl := CylinderMesh.new()
	cyl.top_radius = 2.45
	cyl.bottom_radius = 2.68
	cyl.height = 0.36
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.84, 0.78, 0.67)
	fmat.roughness = 0.82
	fmat.metallic = 0.05
	cyl.material = fmat
	var floor_mi := MeshInstance3D.new()
	floor_mi.mesh = cyl
	floor_mi.position = Vector3(0, -0.18, 0)
	_showcase_pivot.add_child(floor_mi)

	var grass_disc := CylinderMesh.new()
	grass_disc.top_radius = 2.26
	grass_disc.bottom_radius = 2.30
	grass_disc.height = 0.04
	var gmat := StandardMaterial3D.new()
	gmat.albedo_color = Color(0.36, 0.56, 0.34)
	gmat.roughness = 0.88
	grass_disc.material = gmat
	var grass_mi := MeshInstance3D.new()
	grass_mi.mesh = grass_disc
	grass_mi.position = Vector3(0, 0.0, 0)
	_showcase_pivot.add_child(grass_mi)

	var rim_torus := TorusMesh.new()
	rim_torus.inner_radius = 2.24
	rim_torus.outer_radius = 2.36
	var r_brass := StandardMaterial3D.new()
	r_brass.albedo_color = Color(0.79, 0.59, 0.28)
	r_brass.roughness = 0.42
	r_brass.metallic = 0.45
	rim_torus.material = r_brass
	var rim_mi := MeshInstance3D.new()
	rim_mi.mesh = rim_torus
	rim_mi.position = Vector3(0, 0.01, 0)
	_showcase_pivot.add_child(rim_mi)

	# Royal Chicken next to hero!
	if ResourceLoader.exists("res://assets/models/custom/chicken_royal.glb"):
		var cps: PackedScene = load("res://assets/models/custom/chicken_royal.glb")
		if cps != null:
			_chicken_model = cps.instantiate() as Node3D
			_chicken_model.position = Vector3(1.05, 0.0, 0.55)
			_chicken_model.rotation_degrees = Vector3(0, -18, 0)
			SkinApplier.apply_chicken_style(_chicken_model, GameConfig.selected_chicken_skin, GameConfig.selected_chicken_hat, GameConfig.selected_chicken_outfit)
			_showcase_pivot.add_child(_chicken_model)
			_chicken_anim = _play_loop(_chicken_model, "Idle")

	# Fantasy Armored Mount staged behind-left of hero!
	_refresh_mount_preview(false)

	# Charming 3D hillside diorama behind the pedestal (attached to _stage_root so it stays grounded while hero rotates)
	_build_lobby_diorama()


func _disable_mesh_shadows_recursive(node: Node) -> void:
	if node is GeometryInstance3D:
		(node as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for ch in node.get_children():
		_disable_mesh_shadows_recursive(ch)


func _build_lobby_diorama() -> void:
	if _stage_root == null:
		return
	var diorama := Node3D.new()
	diorama.name = "LobbyHillsideDiorama"
	_stage_root.add_child(diorama)

	# Wide meadow ground disc just beneath the pedestal
	var ground_mesh := CylinderMesh.new()
	ground_mesh.top_radius = 64.0
	ground_mesh.bottom_radius = 64.0
	ground_mesh.height = 0.4
	ground_mesh.radial_segments = 36
	var ground_mat := StandardMaterial3D.new()
	ground_mat.albedo_color = Color(0.32, 0.50, 0.28)
	ground_mat.roughness = 0.95
	ground_mesh.material = ground_mat
	var ground_mi := MeshInstance3D.new()
	ground_mi.mesh = ground_mesh
	ground_mi.position = Vector3(4.0, -0.66, -12.0)
	ground_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	diorama.add_child(ground_mi)

	# Layered rolling Ghibli hillside mounds (framed around hero/mount/chicken trio without clipping the pedestal)
	var hill_specs := [
		{"pos": Vector3(-5.8, -2.5, -18.0), "scale": Vector3(11.5, 4.9, 8.5), "col": Color(0.35, 0.55, 0.30)},
		{"pos": Vector3(13.5, -2.4, -19.2), "scale": Vector3(12.2, 5.5, 8.8), "col": Color(0.39, 0.57, 0.30)},
		{"pos": Vector3(5.2, -3.2, -23.5), "scale": Vector3(14.0, 4.8, 9.2), "col": Color(0.33, 0.52, 0.32)},
		{"pos": Vector3(-16.5, -3.6, -24.5), "scale": Vector3(14.5, 6.8, 10.5), "col": Color(0.32, 0.50, 0.36)},
		{"pos": Vector3(24.0, -3.4, -22.0), "scale": Vector3(14.0, 6.4, 10.5), "col": Color(0.34, 0.51, 0.34)},
		{"pos": Vector3(0.5, -5.0, -36.0), "scale": Vector3(24.0, 10.2, 12.5), "col": Color(0.33, 0.50, 0.42)},
		{"pos": Vector3(19.5, -5.4, -39.0), "scale": Vector3(26.0, 11.4, 13.0), "col": Color(0.35, 0.49, 0.47)}
	]
	for hs in hill_specs:
		var sm := SphereMesh.new()
		sm.radius = 1.0
		sm.height = 2.0
		sm.radial_segments = 24
		sm.rings = 12
		var hm := StandardMaterial3D.new()
		hm.albedo_color = hs["col"] as Color
		hm.roughness = 0.94
		sm.material = hm
		var hmi := MeshInstance3D.new()
		hmi.mesh = sm
		hmi.position = hs["pos"] as Vector3
		hmi.scale = hs["scale"] as Vector3
		hmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		diorama.add_child(hmi)

	# Reused village cottages, windmill, trees, bushes & rocks
	var prop_specs := [
		{"path": "res://assets/models/village/Mill.glb", "pos": Vector3(12.2, 2.7, -18.2), "rot_y": -28.0, "scale": 1.15},
		{"path": "res://assets/models/village/House_1.glb", "pos": Vector3(-4.2, 1.95, -17.2), "rot_y": 32.0, "scale": 0.85},
		{"path": "res://assets/models/village/House_2.glb", "pos": Vector3(7.6, 1.25, -22.2), "rot_y": -18.0, "scale": 0.72},
		{"path": "res://assets/models/nature/CommonTree_1.glb", "pos": Vector3(-7.6, 1.75, -16.2), "rot_y": 15.0, "scale": 0.95},
		{"path": "res://assets/models/nature/BirchTree_1.glb", "pos": Vector3(-1.8, 0.95, -15.4), "rot_y": -40.0, "scale": 0.82},
		{"path": "res://assets/models/nature/CommonTree_Autumn_1.glb", "pos": Vector3(9.4, 1.95, -16.8), "rot_y": 24.0, "scale": 0.88},
		{"path": "res://assets/models/nature/CommonTree_2.glb", "pos": Vector3(16.0, 2.45, -18.8), "rot_y": -55.0, "scale": 1.05},
		{"path": "res://assets/models/nature/CommonTree_1.glb", "pos": Vector3(1.8, 0.85, -20.5), "rot_y": 60.0, "scale": 0.85},
		{"path": "res://assets/models/nature/BirchTree_1.glb", "pos": Vector3(11.6, 1.05, -23.0), "rot_y": 10.0, "scale": 0.80},
		{"path": "res://assets/models/nature/Bush_1.glb", "pos": Vector3(-3.2, -0.45, -7.4), "rot_y": 20.0, "scale": 0.85},
		{"path": "res://assets/models/nature/BushBerries_1.glb", "pos": Vector3(5.6, -0.45, -7.8), "rot_y": -35.0, "scale": 0.90},
		{"path": "res://assets/models/nature/Bush_1.glb", "pos": Vector3(7.4, -0.45, -9.2), "rot_y": 48.0, "scale": 0.78},
		{"path": "res://assets/models/village/Rock_1.glb", "pos": Vector3(-4.4, -0.42, -8.2), "rot_y": 12.0, "scale": 0.75},
		{"path": "res://assets/models/village/Rock_2.glb", "pos": Vector3(6.4, -0.42, -8.6), "rot_y": -62.0, "scale": 0.65}
	]
	var scene_cache: Dictionary = {}
	for ps in prop_specs:
		var p_path: String = String(ps["path"])
		if not scene_cache.has(p_path):
			scene_cache[p_path] = ResourceLoader.load(p_path) as PackedScene if ResourceLoader.exists(p_path) else null
		var packed: PackedScene = scene_cache[p_path] as PackedScene
		if packed == null:
			continue
		var inst := packed.instantiate() as Node3D
		if inst == null:
			continue
		inst.position = ps["pos"] as Vector3
		inst.rotation_degrees = Vector3(0.0, float(ps["rot_y"]), 0.0)
		inst.scale = Vector3.ONE * float(ps["scale"])
		_disable_mesh_shadows_recursive(inst)
		diorama.add_child(inst)

	# Soft stylized cumulus cloud clusters in the upper sky
	var cloud_mat := StandardMaterial3D.new()
	cloud_mat.albedo_color = Color(0.97, 0.96, 0.93)
	cloud_mat.roughness = 0.96
	cloud_mat.emission_enabled = true
	cloud_mat.emission = Color(0.86, 0.88, 0.92)
	cloud_mat.emission_energy_multiplier = 0.32
	var cloud_mesh := SphereMesh.new()
	cloud_mesh.radius = 1.0
	cloud_mesh.height = 2.0
	cloud_mesh.radial_segments = 16
	cloud_mesh.rings = 10
	cloud_mesh.material = cloud_mat
	var cloud_clusters := [
		{"center": Vector3(-5.5, 11.5, -36.0), "puffs": [[Vector3(0, 0, 0), Vector3(3.8, 1.9, 2.2)], [Vector3(-2.6, -0.3, 0.2), Vector3(2.4, 1.4, 1.8)], [Vector3(2.5, -0.2, 0.1), Vector3(2.6, 1.5, 1.8)], [Vector3(0.6, 1.1, -0.2), Vector3(2.2, 1.5, 1.7)]]},
		{"center": Vector3(11.5, 13.0, -40.0), "puffs": [[Vector3(0, 0, 0), Vector3(4.6, 2.2, 2.4)], [Vector3(-3.2, -0.4, 0.3), Vector3(2.9, 1.6, 2.0)], [Vector3(3.3, -0.3, 0.2), Vector3(3.0, 1.6, 2.0)], [Vector3(-0.8, 1.3, -0.2), Vector3(2.5, 1.7, 1.9)], [Vector3(1.5, 1.0, -0.1), Vector3(2.2, 1.4, 1.8)]]},
		{"center": Vector3(24.5, 9.8, -34.0), "puffs": [[Vector3(0, 0, 0), Vector3(3.4, 1.7, 2.0)], [Vector3(-2.1, -0.2, 0.1), Vector3(2.2, 1.3, 1.6)], [Vector3(2.0, -0.2, 0.2), Vector3(2.0, 1.2, 1.6)]]},
		{"center": Vector3(3.2, 9.2, -44.0), "puffs": [[Vector3(0, 0, 0), Vector3(3.2, 1.4, 1.8)], [Vector3(-2.0, -0.2, 0.1), Vector3(2.0, 1.1, 1.5)], [Vector3(2.1, -0.2, 0.1), Vector3(2.1, 1.1, 1.5)]]}
	]
	for cl in cloud_clusters:
		var cnode := Node3D.new()
		cnode.position = cl["center"] as Vector3
		diorama.add_child(cnode)
		for pf in (cl["puffs"] as Array):
			var pmi := MeshInstance3D.new()
			pmi.mesh = cloud_mesh
			pmi.position = pf[0] as Vector3
			pmi.scale = pf[1] as Vector3
			pmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			cnode.add_child(pmi)


func _play_loop(node: Node, clip_name: String) -> AnimationPlayer:
	if node is AnimationPlayer:
		var ap := node as AnimationPlayer
		if ap.has_animation(clip_name):
			var anim := ap.get_animation(clip_name)
			if anim != null:
				anim.loop_mode = Animation.LOOP_LINEAR
			ap.play(clip_name)
		return ap
	for ch in node.get_children():
		var found := _play_loop(ch, clip_name)
		if found != null:
			return found
	return null


func _get_preview_weapon_suffix() -> String:
	match GameConfig.selected_class:
		"mage":
			return "Staff"
		"assassin":
			return "Rifle"
		"hunter":
			return "Bow"
		_:
			return "Axe"


func _refresh_class_preview(ovr: Dictionary = {}) -> void:
	if _hero_model != null and is_instance_valid(_hero_model):
		SkinApplier._retain_node_materials(_hero_model)
		_hero_model.queue_free()
		_hero_model = null
	_hero_anim = null
	_attack_preview_timer = 0.0

	var use_gender := String(ovr.get("gender", GameConfig.selected_gender))
	var use_class := String(ovr.get("class_id", GameConfig.selected_class))
	var use_outfit := String(ovr.get("outfit", GameConfig.selected_outfit))
	var use_skin := String(ovr.get("skin", GameConfig.selected_skin))
	var use_back := String(ovr.get("back_acc", GameConfig.selected_back_acc))
	var use_hg := String(ovr.get("headgear", GameConfig.selected_headgear))
	var use_hair := String(ovr.get("hero_hair", GameConfig.selected_hero_hair))
	var use_hair_col := String(ovr.get("hero_hair_color", GameConfig.selected_hero_hair_color))
	var use_skin_tone := String(ovr.get("hero_skin_tone", GameConfig.selected_hero_skin_tone))

	var built := SkinApplier.build_dressed_hero(use_gender, use_class, use_outfit, use_skin, true, use_back, use_hg, use_hair, use_hair_col, use_skin_tone)
	if built["node"] != null:
		_hero_model = built["node"]
		_hero_model.position = Vector3(-0.35, 0.0, 0.0)
		_showcase_pivot.add_child(_hero_model)
		_hero_anim = built["anim"]
		if _hero_anim != null:
			var w_suf := _get_preview_weapon_suffix()
			for clip in ["Idle_" + w_suf, "Idle", "HumanArmature|Idle"]:
				if _hero_anim.has_animation(clip):
					_hero_anim.play(clip)
					break

	var cdef: Dictionary = GameConfig.CLASSES[GameConfig.selected_class]
	if ovr.is_empty():
		_play_stage_cast_vfx(cdef["color"], 0.45)
	var m_sig := "%s|%s|%s" % [use_skin, GameConfig.selected_mount_skin, GameConfig.selected_mount_hair]
	if _mount_model != null and is_instance_valid(_mount_model) and _mount_applied_sig != m_sig:
		SkinApplier.equip_warhorse_armor(_mount_model, use_skin, GameConfig.selected_mount_skin, GameConfig.selected_mount_hair)
		_mount_applied_sig = m_sig
	var sdef: Dictionary = GameConfig.SKINS.get(GameConfig.selected_skin, GameConfig.SKINS["royal_azure"])
	if _class_desc_lbl != null:
		var pdef: Dictionary = cdef.get("passive", {})
		var tdef: Dictionary = GameConfig.CLASS_TACTICAL_SPECIAL.get(GameConfig.selected_class, {})
		var odef: Dictionary = GameConfig.CLASS_OVERCHARGES.get(GameConfig.selected_class, {})
		var pmax: int = int(Combatant.POWER_CHARGE_MAX_BY_CLASS.get(GameConfig.selected_class, 4))
		var k_mv: String = GameConfig.get_action_key_label("ability_movement")
		var k_cb: String = GameConfig.get_action_key_label("ability_combat")
		var k_sp: String = GameConfig.get_action_key_label("tactical_special")
		var k_ult: String = GameConfig.get_action_key_label("ability_overcharge")
		if GameConfig.ui_language == "en":
			_class_desc_lbl.text = "%s (%s) — %s (DMG %d • Power Shot every %d hits)\n[%s] %s  |  [%s] %s  |  [%s] %s %s\n[%s] Ult: %s %s  |  Passive: %s" % [
				cdef["title"], "Female" if GameConfig.selected_gender == "female" else "Male",
				cdef["weapon_name"], int(cdef["damage"]), pmax,
				k_mv, cdef["move_ability"]["name"], k_cb, cdef["combat_ability"]["name"],
				k_sp, String(tdef.get("icon", "⚡")), String(tdef.get("en", tdef.get("name", "Tactical"))),
				k_ult, String(odef.get("icon", "✨")), String(odef.get("name", "Overcharge")),
				GameConfig.get_localized_class_passive(GameConfig.selected_class)
			]
		else:
			_class_desc_lbl.text = "%s (%s) — %s (DMG %d • Power Shot ทุก %d นัด)\n[%s] %s  |  [%s] %s  |  [%s] %s %s\n[%s] อัลติ: %s %s  |  Passive: %s" % [
				cdef["title"], "หญิง" if GameConfig.selected_gender == "female" else "ชาย",
				cdef["weapon_name"], int(cdef["damage"]), pmax,
				k_mv, cdef["move_ability"]["name"], k_cb, cdef["combat_ability"]["name"],
				k_sp, String(tdef.get("icon", "⚡")), String(tdef.get("name", "Tactical")),
				k_ult, String(odef.get("icon", "✨")), String(odef.get("thai", "Overcharge")),
				GameConfig.get_localized_class_passive(GameConfig.selected_class)
			]

	for cid in _class_buttons.keys():
		var is_sel: bool = (cid == GameConfig.selected_class)
		var btn: Button = _class_buttons[cid]
		btn.modulate = Color.WHITE if is_sel else Color(0.95, 0.93, 0.90)
		if _class_card_styles.has(cid):
			var cinfo: Dictionary = _class_card_styles[cid]
			var rsb: StyleBoxFlat = cinfo["rim"]
			var acc: Color = GameConfig.CLASSES[cid]["color"]
			rsb.border_color = GhibliUI.HONEY_GOLD if is_sel else Color(acc.r, acc.g, acc.b, 0.55)
			rsb.set_border_width_all(3 if is_sel else 1)
			var mat: ShaderMaterial = cinfo["mat"]
			if mat != null:
				mat.set_shader_parameter("shimmer_strength", 0.72 if is_sel else 0.14)
	for gid in _gender_buttons.keys():
		var gbtn: Button = _gender_buttons[gid]
		var is_gsel: bool = (gid == GameConfig.selected_gender)
		GhibliUI.apply_button_style(gbtn, "primary_gold" if is_gsel else "parchment", 8, 10, 6)
	for gid in _locker_gender_buttons.keys():
		var lgbtn: Button = _locker_gender_buttons[gid]
		if is_instance_valid(lgbtn):
			var is_lgsel: bool = (gid == GameConfig.selected_gender)
			GhibliUI.apply_button_style(lgbtn, "primary_gold" if is_lgsel else "parchment", 8, 10, 5)
	for sid in _skin_buttons.keys():
		var sbtn: Button = _skin_buttons[sid]
		var is_ssel: bool = (sid == GameConfig.selected_skin)
		if _skin_card_styles.has(sid):
			var sb: StyleBoxFlat = _skin_card_styles[sid]
			sb.border_color = GhibliUI.HONEY_GOLD if is_ssel else GhibliUI.CARVED_WOOD
			sb.set_border_width_all(3 if is_ssel else 1)
		sbtn.modulate = Color.WHITE
	if _skin_original_btn != null and is_instance_valid(_skin_original_btn):
		var is_orig := (GameConfig.selected_skin == "royal_azure")
		_skin_original_btn.text = GameConfig.tr_keyed("✓ ✨ Original Outfit Palette (Active)", "✓ ✨ สีต้นฉบับชุด (Original — ใช้งานอยู่)") if is_orig else GameConfig.tr_keyed("✨ Original Outfit Palette", "✨ สีต้นฉบับชุด (Original)")
		_skin_original_btn.tooltip_text = GameConfig.tr_keyed("Reset outfit dye to the authentic original palette of the current outfit (Ghibli / Royal)", "ล้างการย้อมสี กลับไปใช้โทนสีต้นฉบับแท้ของชุดปัจจุบัน (สำหรับชุด Ghibli / Royal)")
		GhibliUI.apply_button_style(_skin_original_btn, "primary_gold" if is_orig else "parchment", 8, 10, 5)
	if ovr.is_empty():
		_update_locker_inspector_default()
	_update_stage_spotlight_visibility()


func _populate_outfits() -> void:
	if _outfit_opt == null:
		return
	_outfit_opt.clear()
	var list: Array = GameConfig.OUTFITS.get(GameConfig.selected_gender, [])
	var sel_idx := 0
	for i in range(list.size()):
		var item: Dictionary = list[i]
		_outfit_opt.add_item(String(item["title"]))
		_outfit_opt.set_item_metadata(i, String(item["id"]))
		if String(item["id"]) == GameConfig.selected_outfit:
			sel_idx = i
	_outfit_opt.select(sel_idx)
	if sel_idx < list.size():
		GameConfig.selected_outfit = String(list[sel_idx]["id"])


func _push_selection_to_net() -> void:
	NetworkManager.update_local_selection(
		_name_edit.text if _name_edit != null else GameConfig.player_name,
		GameConfig.selected_class,
		GameConfig.selected_gender,
		GameConfig.selected_outfit,
		GameConfig.selected_skin,
		GameConfig.selected_back_acc,
		GameConfig.selected_chicken_skin,
		GameConfig.selected_chicken_hat,
		GameConfig.selected_headgear,
		GameConfig.selected_mount_skin,
		GameConfig.selected_mount_hair,
		GameConfig.selected_chicken_outfit,
		GameConfig.selected_hero_hair,
		GameConfig.selected_hero_hair_color,
		GameConfig.selected_hero_skin_tone
	)


func _refresh_mount_preview(play_fx: bool = true, ovr: Dictionary = {}) -> void:
	if _showcase_pivot == null:
		return
	if _mount_model != null and is_instance_valid(_mount_model):
		SkinApplier._retain_node_materials(_mount_model)
		_mount_model.queue_free()
		_mount_model = null
	_mount_anim = null
	var use_skin := String(ovr.get("skin", GameConfig.selected_skin))
	var use_mskin := String(ovr.get("mount_skin", GameConfig.selected_mount_skin))
	var use_mhair := String(ovr.get("mount_hair", GameConfig.selected_mount_hair))
	var mdef: Dictionary = GameConfig.MOUNT_SKINS.get(use_mskin, GameConfig.MOUNT_SKINS["royal_chestnut"])
	var mpath := String(mdef.get("horse_model", "res://assets/models/mounts/Horse.glb"))
	if not ResourceLoader.exists(mpath):
		return
	var mps: PackedScene = load(mpath)
	if mps == null:
		return
	_mount_model = mps.instantiate() as Node3D
	_mount_model.position = Vector3(-1.68, 0.0, -1.28)
	_mount_model.rotation_degrees = Vector3(0, 26, 0)
	_mount_model.scale = Vector3.ONE * 0.44
	SkinApplier.equip_warhorse_armor(_mount_model, use_skin, use_mskin, use_mhair)
	_mount_applied_sig = "%s|%s|%s" % [use_skin, use_mskin, use_mhair]
	_showcase_pivot.add_child(_mount_model)
	_mount_anim = _mount_model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _mount_anim != null:
		for gmode in MOUNT_GAIT_MODES:
			var gclip: String = String(gmode["clip"])
			if _mount_anim.has_animation(gclip):
				_mount_anim.get_animation(gclip).loop_mode = Animation.LOOP_LINEAR
		_apply_mount_gait_preview(false)
	else:
		_mount_anim = _play_loop(_mount_model, "AnimalArmature|Idle")
	if play_fx:
		AudioManager.play_sfx("horse_summon", -5.0)
		_play_stage_cast_vfx(mdef.get("trail_color", Color(1.0, 0.84, 0.36)), 0.55)
	if ovr.is_empty():
		_update_locker_inspector_default()
	_update_stage_spotlight_visibility()


func _refresh_chicken_preview(play_sfx: bool = true, ovr: Dictionary = {}) -> void:
	if _chicken_model != null and is_instance_valid(_chicken_model):
		var use_cskin := String(ovr.get("chicken_skin", GameConfig.selected_chicken_skin))
		var use_chat := String(ovr.get("chicken_hat", GameConfig.selected_chicken_hat))
		var use_coutfit := String(ovr.get("chicken_outfit", GameConfig.selected_chicken_outfit))
		SkinApplier.apply_chicken_style(_chicken_model, use_cskin, use_chat, use_coutfit)
		if play_sfx:
			AudioManager.play_sfx("chicken_customize", -4.0)
			_play_stage_cast_vfx(GhibliUI.SKY_CERULEAN, 0.45)
	if ovr.is_empty():
		_update_locker_inspector_default()
	_update_stage_spotlight_visibility()


func _play_stage_cast_vfx(col: Color, duration: float = 0.60) -> void:
	if _stage_vfx_ring == null or _stage_vfx_ring.mesh == null:
		return
	var mat := (_stage_vfx_ring.mesh as TorusMesh).material as StandardMaterial3D
	if mat != null:
		mat.albedo_color = Color(col.r, col.g, col.b, 0.85)
		mat.emission = col
	_stage_vfx_ring.position = Vector3(1.05, 0.05, 0.55) if _focus_chicken else (Vector3(-1.68, 0.05, -1.28) if _focus_mount else Vector3(-0.35, 0.05, 0.0))
	_stage_vfx_ring.scale = Vector3(0.4, 1.0, 0.4)
	_stage_vfx_ring.visible = true
	_stage_vfx_timer = duration


func trigger_preview_attack() -> void:
	if _focus_chicken:
		toggle_chicken_focus()
	_auto_spin_pause = 2.0
	var cdef: Dictionary = GameConfig.CLASSES.get(GameConfig.selected_class, GameConfig.CLASSES["warrior"])
	_play_stage_cast_vfx(cdef["color"], 0.65)
	match GameConfig.selected_class:
		"warrior":
			AudioManager.play_sfx("axe_swing", -4.0)
		"mage":
			AudioManager.play_sfx("fireball_cast", -4.0)
		"assassin":
			AudioManager.play_sfx("sniper_shot", -4.0)
		_:
			AudioManager.play_sfx("bow_shoot", -4.0)
	if _hero_anim != null:
		var w_suf := _get_preview_weapon_suffix()
		for clip in ["Attack_" + w_suf, "Attack", "HumanArmature|Punch", "HumanArmature|SwordSlash"]:
			if _hero_anim.has_animation(clip):
				_hero_anim.play(clip)
				_attack_preview_timer = 0.72
				if GameConfig.selected_class == "hunter":
					SkinApplier.set_bow_arrow_visible(_hero_model, true)
				break


func preview_hero_emote(clip_name: String) -> bool:
	if _focus_chicken:
		toggle_chicken_focus()
	if _focus_mount:
		toggle_mount_focus()
	_auto_spin_pause = 2.6
	match clip_name:
		"Emote_Wave":
			AudioManager.play_sfx("emote_wave_chime", -3.0)
			_play_stage_cast_vfx(GhibliUI.SKY_CERULEAN, 0.65)
		"Emote_Dance":
			AudioManager.play_sfx("emote_sparkle", -3.0)
			_play_stage_cast_vfx(GhibliUI.HONEY_GOLD, 0.65)
		_:
			AudioManager.play_sfx("emote_cheer", -3.5)
			_play_stage_cast_vfx(GhibliUI.SAGE_EMERALD, 0.65)
	if _hero_anim != null:
		for clip in [clip_name, "Emote_Cheer", "Attack", "Idle"]:
			if _hero_anim.has_animation(clip):
				_hero_anim.play(clip, 0.10)
				_attack_preview_timer = 1.45
				return true
	return false


func preview_chicken_emote(clip_name: String = "Emote_Dance") -> bool:
	_auto_spin_pause = 2.6
	AudioManager.play_sfx("chicken_emote_dance", -2.5)
	_play_stage_cast_vfx(GhibliUI.SKY_CERULEAN, 0.65)
	if _chicken_anim != null:
		for clip in [clip_name, "Emote_Dance", "Emote_HappySpin", "Jump"]:
			if _chicken_anim.has_animation(clip):
				_chicken_anim.play(clip, 0.08)
				_chicken_emote_timer = 1.55
				return true
	return false


func randomize_hero_look() -> void:
	var gens := ["female", "male"]
	var clss := ["warrior", "mage", "assassin", "hunter"]
	var sks := GameConfig.SKINS.keys()
	GameConfig.selected_gender = String(gens[randi() % gens.size()])
	GameConfig.selected_class = String(clss[randi() % clss.size()])
	GameConfig.selected_skin = String(sks[randi() % sks.size()])
	var out_list: Array = GameConfig.OUTFITS.get(GameConfig.selected_gender, [])
	if not out_list.is_empty():
		var pick_out: Dictionary = out_list[randi() % out_list.size()]
		GameConfig.selected_outfit = String(pick_out["id"])
	_populate_outfits()
	if not GameConfig.HERO_HAIRSTYLES.is_empty():
		var h_idx: int = randi() % GameConfig.HERO_HAIRSTYLES.size()
		GameConfig.selected_hero_hair = String(GameConfig.HERO_HAIRSTYLES[h_idx]["id"])
		if _hero_hair_opt != null:
			_hero_hair_opt.select(h_idx)
	if not GameConfig.HERO_HAIR_COLORS.is_empty():
		var hc_idx: int = randi() % GameConfig.HERO_HAIR_COLORS.size()
		GameConfig.selected_hero_hair_color = String(GameConfig.HERO_HAIR_COLORS[hc_idx]["id"])
		if _hero_hair_color_opt != null:
			_hero_hair_color_opt.select(hc_idx)
	if GameConfig.HERO_SKIN_TONES.size() > 1:
		var st_idx: int = randi() % (GameConfig.HERO_SKIN_TONES.size() - 1)
		GameConfig.selected_hero_skin_tone = String(GameConfig.HERO_SKIN_TONES[st_idx]["id"])
		if _hero_skin_tone_opt != null:
			_hero_skin_tone_opt.select(st_idx)
	var acc_idx := randi() % GameConfig.BACK_ACCESSORIES.size()
	GameConfig.selected_back_acc = String(GameConfig.BACK_ACCESSORIES[acc_idx]["id"])
	if _back_acc_opt != null:
		_back_acc_opt.select(acc_idx)
	var hg_idx := randi() % GameConfig.HERO_HEADGEAR.size()
	GameConfig.selected_headgear = String(GameConfig.HERO_HEADGEAR[hg_idx]["id"])
	if _headgear_opt != null:
		_headgear_opt.select(hg_idx)
	var csk_keys := GameConfig.CHICKEN_SKINS.keys()
	var csk_idx := randi() % csk_keys.size()
	GameConfig.selected_chicken_skin = String(csk_keys[csk_idx])
	if _chick_skin_opt != null:
		_chick_skin_opt.select(csk_idx)
	var chat_idx := randi() % GameConfig.CHICKEN_HATS.size()
	GameConfig.selected_chicken_hat = String(GameConfig.CHICKEN_HATS[chat_idx]["id"])
	if _chick_hat_opt != null:
		_chick_hat_opt.select(chat_idx)
	var cout_idx := randi() % GameConfig.CHICKEN_OUTFITS.size()
	GameConfig.selected_chicken_outfit = String(GameConfig.CHICKEN_OUTFITS[cout_idx]["id"])
	if _chick_outfit_opt != null:
		_chick_outfit_opt.select(cout_idx)
	var msk_keys := GameConfig.MOUNT_SKINS.keys()
	var msk_idx := randi() % msk_keys.size()
	GameConfig.selected_mount_skin = String(msk_keys[msk_idx])
	if _mount_opt != null:
		_mount_opt.select(msk_idx)
	var mhr_idx := randi() % GameConfig.MOUNT_HAIRSTYLES.size()
	GameConfig.selected_mount_hair = String(GameConfig.MOUNT_HAIRSTYLES[mhr_idx]["id"])
	if _mount_hair_opt != null:
		_mount_hair_opt.select(mhr_idx)
	_refresh_chicken_preview(true)
	_refresh_mount_preview(false)
	AudioManager.play_sfx("emote_cheer", -5.0)
	_push_selection_to_net()
	_refresh_class_preview()
	_rebuild_locker_context_strip()
	_rebuild_locker_grid()
	_refresh_locker_swatches()
	_update_chicken_outfit_warn_banner()
	_update_outfit_custom_hair_banner()
	GameConfig.save_settings()


func toggle_chicken_focus() -> void:
	_focus_chicken = not _focus_chicken
	if _focus_chicken and _focus_mount:
		_focus_mount = false
		if _locker_mount_btn != null:
			_locker_mount_btn.text = GameConfig.tr_ui("locker_view_mount")
	_auto_spin_pause = 2.5
	if _focus_chicken:
		_cam_mode = "chicken"
		_target_pivot_yaw = 0.0
		_has_target_pivot_yaw = true
	else:
		_cam_mode = "hero_full"
	var txt := GameConfig.tr_ui("stage_hero_btn") if _focus_chicken else GameConfig.tr_ui("stage_chicken_btn")
	if _chicken_focus_btn != null:
		_chicken_focus_btn.text = txt
	if _locker_chicken_btn != null:
		_locker_chicken_btn.text = GameConfig.tr_keyed("Back to Hero", "กลับดูฮีโร่") if _focus_chicken else GameConfig.tr_ui("locker_view_chicken")
	if _focus_chicken:
		AudioManager.play_sfx("chicken_buk", -3.0)
		_play_stage_cast_vfx(GhibliUI.SKY_CERULEAN, 0.55)
		if _chicken_anim != null and _chicken_anim.has_animation("Jump"):
			_chicken_anim.play("Jump")
	elif _chicken_anim != null and _chicken_anim.has_animation("Idle"):
		_chicken_anim.play("Idle")
	_update_stage_spotlight_visibility()


func toggle_mount_focus() -> void:
	_focus_mount = not _focus_mount
	if _focus_mount and _focus_chicken:
		_focus_chicken = false
		if _chicken_focus_btn != null:
			_chicken_focus_btn.text = GameConfig.tr_ui("stage_chicken_btn")
		if _locker_chicken_btn != null:
			_locker_chicken_btn.text = GameConfig.tr_ui("locker_view_chicken")
	_auto_spin_pause = 2.5
	if _focus_mount:
		_cam_mode = "mount_head" if (_active_locker_cat == "mount" and _mount_subtab == "hair") else "mount"
		_target_pivot_yaw = 0.0
		_has_target_pivot_yaw = true
	else:
		_cam_mode = "hero_full"
	if _locker_mount_btn != null:
		_locker_mount_btn.text = GameConfig.tr_keyed("Back to Hero", "กลับดูฮีโร่") if _focus_mount else GameConfig.tr_ui("locker_view_mount")
	if _focus_mount:
		var mdef: Dictionary = GameConfig.MOUNT_SKINS.get(GameConfig.selected_mount_skin, GameConfig.MOUNT_SKINS["royal_chestnut"])
		AudioManager.play_sfx("horse_summon", -4.5)
		_play_stage_cast_vfx(mdef.get("trail_color", Color(1.0, 0.84, 0.36)), 0.55)
		if _mount_gait_idx == 0:
			_mount_gait_idx = 1 # Show cute smooth slow stepping immediately on focus!
		_apply_mount_gait_preview(false)
	else:
		_mount_gait_idx = 0
		_apply_mount_gait_preview(false)
	_update_stage_spotlight_visibility()


func _apply_mount_gait_preview(play_sfx: bool = true) -> String:
	var gmode: Dictionary = MOUNT_GAIT_MODES[posmod(_mount_gait_idx, MOUNT_GAIT_MODES.size())]
	var clip: String = String(gmode["clip"])
	var spd: float = float(gmode["speed"])
	if _mount_gait_btn != null:
		_mount_gait_btn.text = String(gmode.get("en", gmode["label"])) if GameConfig.ui_language == "en" else String(gmode["label"])
	if _mount_anim != null and _mount_anim.has_animation(clip):
		_mount_anim.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
		_mount_anim.play(clip, 0.18)
		_mount_anim.speed_scale = spd
	if play_sfx:
		AudioManager.play_sfx("ui_click", -5.0)
	return clip


func cycle_mount_gait_preview(step: int = 1) -> String:
	_mount_gait_idx = posmod(_mount_gait_idx + step, MOUNT_GAIT_MODES.size())
	if not _focus_mount:
		toggle_mount_focus()
	return _apply_mount_gait_preview(true)


func toggle_locker_spin_freeze(play_sfx: bool = true) -> bool:
	_spin_frozen = not _spin_frozen
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	if _studio_spin_btn != null:
		_studio_spin_btn.text = GameConfig.tr_keyed("▶️ Spin", "▶️ หมุน") if _spin_frozen else GameConfig.tr_keyed("⏸️ Freeze", "⏸️ หยุดหมุน")
		GhibliUI.apply_button_style(_studio_spin_btn, "primary_gold" if _spin_frozen else "slate", 7, 8, 4)
	return _spin_frozen


func flip_stage_view(play_sfx: bool = true) -> void:
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	if _showcase_pivot != null:
		_target_pivot_yaw = wrapf(_showcase_pivot.rotation.y + PI, -PI * 2.0, PI * 2.0)
		_has_target_pivot_yaw = true
		_auto_spin_pause = 3.5


func reset_stage_zoom(play_sfx: bool = true) -> void:
	_stage_zoom_offset = 0.0
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)


func reset_locker_filters(play_sfx: bool = true) -> void:
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	_locker_fav_only = false
	_locker_filter_chip = "all"
	if _locker_fav_only_btn != null:
		_locker_fav_only_btn.text = GameConfig.tr_ui("locker_fav_btn")
		GhibliUI.apply_button_style(_locker_fav_only_btn, "parchment", 7, 8, 4)
	_sync_locker_filter_chip_styles()
	if _locker_search_edit != null and not _locker_search_edit.text.is_empty():
		_locker_search_edit.text = ""
	_rebuild_locker_grid()
	_update_locker_inspector_default()


func toggle_locker_photo_mode(play_sfx: bool = true) -> bool:
	_locker_photo_mode = not _locker_photo_mode
	if play_sfx:
		AudioManager.play_sfx("ui_click", -5.0)
	if _left_panel != null:
		_left_panel.visible = not _locker_photo_mode
	if _photo_exit_pill != null:
		_photo_exit_pill.visible = _locker_photo_mode
	if _play_cta_wrap != null:
		_play_cta_wrap.visible = (not _locker_photo_mode) and (_active_tab == "play" or _active_tab == "locker")
	if _locker_inspector_pill != null:
		_locker_inspector_pill.visible = (_active_tab == "locker" and not _locker_photo_mode)
	if _studio_photo_btn != null:
		GhibliUI.apply_button_style(_studio_photo_btn, "primary_gold" if _locker_photo_mode else "slate", 7, 8, 4)
	_update_stage_spotlight_visibility()
	return _locker_photo_mode


func set_stage_lighting_preset(preset_id: String, play_sfx: bool = false) -> void:
	_stage_lighting_id = preset_id if preset_id in ["morning", "sunset", "twilight"] else "morning"
	GameConfig.time_of_day = _stage_lighting_id
	if _tod_opt != null:
		for ti in range(_tod_opt.item_count):
			if String(_tod_opt.get_item_metadata(ti)) == _stage_lighting_id:
				_tod_opt.select(ti)
				break
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	if _stage_env != null and _stage_env.sky != null and _stage_env.sky.sky_material is ProceduralSkyMaterial:
		var smat := _stage_env.sky.sky_material as ProceduralSkyMaterial
		match _stage_lighting_id:
			"sunset":
				smat.sky_top_color = Color(0.30, 0.34, 0.64)
				smat.sky_horizon_color = Color(0.98, 0.68, 0.42)
				smat.ground_bottom_color = Color(0.30, 0.26, 0.20)
				smat.ground_horizon_color = Color(0.84, 0.62, 0.42)
				_stage_env.ambient_light_color = Color(1.0, 0.84, 0.66)
				_stage_env.ambient_light_energy = 0.40
				_stage_env.fog_light_color = Color(0.90, 0.68, 0.50)
				if _stage_sun != null:
					_stage_sun.light_color = Color(1.0, 0.76, 0.48)
					_stage_sun.light_energy = 1.15
					_stage_sun.rotation_degrees = Vector3(-18.0, 42.0, 0.0)
				if _stage_rim != null:
					_stage_rim.light_color = Color(1.0, 0.68, 0.42)
					_stage_rim.light_energy = 0.48
			"twilight":
				smat.sky_top_color = Color(0.10, 0.14, 0.30)
				smat.sky_horizon_color = Color(0.38, 0.32, 0.58)
				smat.ground_bottom_color = Color(0.14, 0.22, 0.20)
				smat.ground_horizon_color = Color(0.28, 0.34, 0.46)
				_stage_env.ambient_light_color = Color(0.70, 0.78, 1.0)
				_stage_env.ambient_light_energy = 0.42
				_stage_env.fog_light_color = Color(0.30, 0.32, 0.50)
				if _stage_sun != null:
					_stage_sun.light_color = Color(0.74, 0.86, 1.0)
					_stage_sun.light_energy = 0.90
					_stage_sun.rotation_degrees = Vector3(-28.0, 26.0, 0.0)
				if _stage_rim != null:
					_stage_rim.light_color = Color(0.46, 0.88, 1.0)
					_stage_rim.light_energy = 0.50
			_:
				smat.sky_top_color = Color(0.28, 0.56, 0.84)
				smat.sky_horizon_color = Color(0.90, 0.89, 0.78)
				smat.ground_bottom_color = Color(0.28, 0.43, 0.25)
				smat.ground_horizon_color = Color(0.72, 0.82, 0.64)
				_stage_env.ambient_light_color = Color(0.96, 0.92, 0.84)
				_stage_env.ambient_light_energy = 0.38
				_stage_env.fog_light_color = Color(0.86, 0.89, 0.82)
				if _stage_sun != null:
					_stage_sun.light_color = Color(1.0, 0.93, 0.79)
					_stage_sun.light_energy = 1.02
					_stage_sun.rotation_degrees = Vector3(-34.0, 34.0, 0.0)
				if _stage_rim != null:
					_stage_rim.light_color = Color(1.0, 0.88, 0.68)
					_stage_rim.light_energy = 0.35
	for tid in _studio_tod_buttons.keys():
		var tbtn := _studio_tod_buttons[tid] as Button
		if is_instance_valid(tbtn):
			GhibliUI.apply_button_style(tbtn, "primary_gold" if tid == _stage_lighting_id else "slate", 7, 7, 4)


func select_lobby_tab(tab_id: String, play_sfx: bool = true) -> void:
	if not _tab_panels.has(tab_id):
		return
	if _locker_photo_mode:
		toggle_locker_photo_mode(false)
	_active_tab = tab_id
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	for tid in _tab_panels.keys():
		(_tab_panels[tid] as Control).visible = (tid == tab_id)
	for tid in _tab_buttons.keys():
		var tb: Button = _tab_buttons[tid]
		var is_cur: bool = (tid == tab_id)
		GhibliUI.apply_button_style(tb, "primary_gold" if is_cur else "slate", 8, 10, 6)
	if _left_panel != null:
		_left_panel.offset_right = 500 if tab_id == "locker" else 464
	if _play_cta_wrap != null:
		_play_cta_wrap.visible = (tab_id == "play" or tab_id == "locker")
	if _locker_studio_bar != null:
		_locker_studio_bar.visible = (tab_id == "locker" or _locker_photo_mode)
	if _locker_inspector_pill != null:
		_locker_inspector_pill.visible = (tab_id == "locker")
	if _onboarding_card != null:
		_onboarding_card.visible = (tab_id == "play") and (GameConfig.career_matches == 0) and (not _guide_dismissed)
	if _hint_pill != null:
		_hint_pill.offset_right = -20
	if tab_id != "lan" and _lan_scanning:
		_stop_lan_discovery_safe()
	if tab_id == "locker":
		_rebuild_wardrobe_presets()
		select_locker_category(_active_locker_cat, false)
	else:
		if tab_id == "settings" or tab_id == "career":
			_sync_audio_ui_controls()
			_sync_sensitivity_ui_controls()
			_sync_gameplay_ui_controls()
		if tab_id == "career":
			_refresh_career_dashboard()
		if tab_id == "play":
			_sync_play_mode_ui()
		if tab_id == "lan":
			_refresh_lan_ready_and_ping_ui()
		_cam_mode = "hero_full"
		_has_target_pivot_yaw = false
		if _focus_chicken:
			toggle_chicken_focus()
		if _focus_mount:
			toggle_mount_focus()
	_update_stage_spotlight_visibility()
	if GameConfig.is_gamepad_active() and _tab_panels.has(tab_id):
		if tab_id == "play" and _play_cta_btn != null and is_instance_valid(_play_cta_btn) and _play_cta_btn.is_visible_in_tree():
			_play_cta_btn.focus_mode = Control.FOCUS_ALL
			GamepadUiNavigator.ensure_focus_in_container(_tab_panels[tab_id] as Control, _play_cta_btn)
		else:
			GamepadUiNavigator.ensure_focus_in_container(_tab_panels[tab_id] as Control)


func _focus_active_tab_for_gamepad() -> void:
	if not is_instance_valid(self) or not is_inside_tree() or not GameConfig.is_gamepad_active():
		return
	if _active_tab == "play" and _play_cta_btn != null and is_instance_valid(_play_cta_btn) and _play_cta_btn.is_visible_in_tree():
		var vp := get_viewport()
		var cur: Control = vp.gui_get_focus_owner() if vp != null else null
		var play_root: Control = _tab_panels.get("play", null) as Control
		if cur != null and is_instance_valid(cur) and cur.is_visible_in_tree() and (cur == _play_cta_btn or (play_root != null and play_root.is_ancestor_of(cur))):
			return
		_play_cta_btn.focus_mode = Control.FOCUS_ALL
		_play_cta_btn.grab_focus()
		return
	if _tab_panels.has(_active_tab):
		GamepadUiNavigator.ensure_focus_in_container(_tab_panels[_active_tab] as Control)


func _on_input_device_changed(_device: String) -> void:
	if not is_instance_valid(self) or not is_inside_tree():
		return
	_refresh_lobby_hint_label()
	_refresh_gamepad_ui_labels()
	if GameConfig.is_gamepad_active():
		_focus_active_tab_for_gamepad()


func cycle_lobby_tab(step: int) -> void:
	var order: Array[String] = ["play", "locker", "lan", "career", "settings"]
	var avail: Array[String] = []
	for tid in order:
		if _tab_panels.has(tid):
			avail.append(tid)
	if avail.is_empty():
		return
	var idx := avail.find(_active_tab)
	var next_id := avail[posmod((0 if idx < 0 else idx) + step, avail.size())]
	select_lobby_tab(next_id, false)


func _input(event: InputEvent) -> void:
	if not _listening_keybind_action.is_empty() and event is InputEventKey:
		var ek := event as InputEventKey
		if ek.pressed and not ek.echo:
			var kc: int = int(ek.physical_keycode) if ek.physical_keycode != KEY_NONE else int(ek.keycode)
			if kc == KEY_ESCAPE:
				_listening_keybind_action = ""
				_refresh_keybind_buttons()
				AudioManager.play_sfx("ui_click", -6.0)
			elif kc != KEY_NONE:
				var ok := GameConfig.set_action_keybind(_listening_keybind_action, kc, true)
				_listening_keybind_action = ""
				_refresh_keybind_buttons()
				if ok:
					var swapped_act: String = GameConfig.last_keybind_swapped_action
					if not swapped_act.is_empty():
						AudioManager.play_sfx("keybind_conflict_swap", -3.5)
						if _keybind_swap_lbl != null and is_instance_valid(_keybind_swap_lbl):
							_keybind_swap_lbl.text = GameConfig.tr_ui("keybind_swapped_fmt", "⇄ Auto-swapped with \"%s\"") % GameConfig.get_action_display_name(swapped_act)
							_keybind_swap_lbl.visible = true
					else:
						AudioManager.play_sfx("keybind_rebind_confirm", -4.0)
						if _keybind_swap_lbl != null and is_instance_valid(_keybind_swap_lbl):
							_keybind_swap_lbl.visible = false
			get_viewport().set_input_as_handled()
			return
	if event is InputEventJoypadButton and _listening_keybind_action.is_empty():
		var jb := event as InputEventJoypadButton
		var vp_gp := get_viewport()
		var cur_focus: Control = vp_gp.gui_get_focus_owner() if vp_gp != null else null
		var cta_visible: bool = (_play_cta_wrap != null and is_instance_valid(_play_cta_wrap) and _play_cta_wrap.visible and _play_cta_btn != null and is_instance_valid(_play_cta_btn) and not _play_cta_btn.disabled)
		var active_root: Control = (_tab_panels.get(_active_tab, self) as Control) if _tab_panels.has(_active_tab) else self
		if jb.pressed and cta_visible:
			if jb.button_index == JOY_BUTTON_START:
				if cur_focus == _play_cta_btn:
					AudioManager.play_sfx("gamepad_confirm_click", -6.0)
					_play_cta_btn.pressed.emit()
				else:
					_play_cta_btn.grab_focus()
					AudioManager.play_sfx("gamepad_focus_tick", -8.0)
				get_viewport().set_input_as_handled()
				return
			if cur_focus == _play_cta_btn:
				if jb.button_index == JOY_BUTTON_A:
					AudioManager.play_sfx("gamepad_confirm_click", -6.0)
					_play_cta_btn.pressed.emit()
					get_viewport().set_input_as_handled()
					return
				elif jb.button_index in [JOY_BUTTON_DPAD_LEFT, JOY_BUTTON_DPAD_UP, JOY_BUTTON_DPAD_RIGHT, JOY_BUTTON_DPAD_DOWN]:
					var list_back := GamepadUiNavigator.collect_focusable_controls(active_root)
					if not list_back.is_empty():
						var tgt_back: Control = list_back[list_back.size() - 1] if (jb.button_index == JOY_BUTTON_DPAD_LEFT or jb.button_index == JOY_BUTTON_DPAD_UP) else list_back[0]
						tgt_back.grab_focus()
						AudioManager.play_sfx("gamepad_focus_tick", -8.0)
						get_viewport().set_input_as_handled()
						return
			elif _active_tab == "play":
				var list_play := GamepadUiNavigator.collect_focusable_controls(active_root)
				if jb.button_index == JOY_BUTTON_DPAD_DOWN and not list_play.is_empty() and cur_focus == list_play[list_play.size() - 1]:
					_play_cta_btn.grab_focus()
					AudioManager.play_sfx("gamepad_focus_tick", -8.0)
					get_viewport().set_input_as_handled()
					return
				if jb.button_index == JOY_BUTTON_DPAD_RIGHT and cur_focus != null and not (cur_focus is Slider or cur_focus is OptionButton or cur_focus is SpinBox) and cur_focus.focus_neighbor_right == _play_cta_btn.get_path():
					_play_cta_btn.grab_focus()
					AudioManager.play_sfx("gamepad_focus_tick", -8.0)
					get_viewport().set_input_as_handled()
					return
		var handled_gp := GamepadUiNavigator.handle_ui_gamepad_input(
			event,
			active_root,
			func(step: int): cycle_lobby_tab(step),
			func():
				if _locker_photo_mode:
					toggle_locker_photo_mode(false)
				elif _active_tab != "play":
					select_lobby_tab("play", true)
		)
		if handled_gp:
			get_viewport().set_input_as_handled()
			return
	if event is InputEventMouseButton:
		var mb := event as InputEventMouseButton
		var panel_right := (_left_panel.get_global_rect().end.x + 12.0) if (_left_panel != null and _left_panel.visible) else 0.0
		var over_guide := (_onboarding_card != null and _onboarding_card.visible and _onboarding_card.get_global_rect().has_point(mb.position))
		if mb.button_index == MOUSE_BUTTON_LEFT:
			if mb.pressed:
				if mb.position.x > panel_right and mb.position.y > 68.0 and not over_guide:
					_is_dragging = true
					_has_target_pivot_yaw = false
					_auto_spin_pause = 3.5
			else:
				_is_dragging = false
		elif mb.pressed and mb.position.x > panel_right and mb.position.y > 68.0 and not over_guide:
			if mb.button_index == MOUSE_BUTTON_WHEEL_UP:
				_stage_zoom_offset = clampf(_stage_zoom_offset - 0.16, -0.82, 1.10)
			elif mb.button_index == MOUSE_BUTTON_WHEEL_DOWN:
				_stage_zoom_offset = clampf(_stage_zoom_offset + 0.16, -0.82, 1.10)
	elif event is InputEventMouseMotion and _is_dragging and _showcase_pivot != null:
		var mm := event as InputEventMouseMotion
		_showcase_pivot.rotation.y += mm.relative.x * 0.011
		_has_target_pivot_yaw = false
		_auto_spin_pause = 3.5


func _process(delta: float) -> void:
	if _lan_scanning:
		_lan_poll_accum += delta
		if _lan_poll_accum >= 0.35:
			_lan_poll_accum = 0.0
			if NetworkManager != null and NetworkManager.has_method("poll_lan_discovery"):
				NetworkManager.call("poll_lan_discovery")
			_refresh_discovered_lan_hosts()
	if _auto_spin_pause > 0.0:
		_auto_spin_pause = maxf(0.0, _auto_spin_pause - delta)
	if _showcase_pivot != null and not _is_dragging:
		if _has_target_pivot_yaw:
			_showcase_pivot.rotation.y = lerp_angle(_showcase_pivot.rotation.y, _target_pivot_yaw, clampf(delta * 7.5, 0.0, 1.0))
			if absf(wrapf(_showcase_pivot.rotation.y - _target_pivot_yaw, -PI, PI)) < 0.015:
				_showcase_pivot.rotation.y = _target_pivot_yaw
				_has_target_pivot_yaw = false
		elif _auto_spin_pause <= 0.0 and not _spin_frozen and _active_tab != "locker" and not _focus_chicken and not _focus_mount and _cam_mode == "hero_full":
			_showcase_pivot.rotation.y += delta * 0.24

	if _attack_preview_timer > 0.0:
		_attack_preview_timer -= delta
		if _attack_preview_timer <= 0.0 and _hero_anim != null:
			if GameConfig.selected_class == "hunter":
				SkinApplier.set_bow_arrow_visible(_hero_model, false)
			var w_suf := _get_preview_weapon_suffix()
			for clip in ["Idle_" + w_suf, "Idle", "HumanArmature|Idle"]:
				if _hero_anim.has_animation(clip):
					_hero_anim.play(clip)
					break

	if _chicken_emote_timer > 0.0:
		_chicken_emote_timer -= delta
		if _chicken_emote_timer <= 0.0 and _chicken_anim != null and _chicken_anim.has_animation("Idle"):
			_chicken_anim.play("Idle", 0.12)

	if _hero_model != null and is_instance_valid(_hero_model):
		var back_vis := _hero_model.find_child("BackAccVisual", true, false) as Node3D
		if back_vis != null and back_vis.has_meta("base_transform"):
			var base_xf: Transform3D = back_vis.get_meta("base_transform")
			var acc_id: String = String(back_vis.get_meta("acc_id", ""))
			var t_s := Time.get_ticks_msec() * 0.001
			if acc_id == "arcane_halo":
				var spin := Transform3D(Basis(Vector3.FORWARD, t_s * 0.55), Vector3(0.0, sin(t_s * 2.2) * 0.035, 0.0))
				back_vis.transform = base_xf * spin
			elif "wings" in acc_id or acc_id == "sky_glider_pack":
				var breath := 1.0 + sin(t_s * 2.6) * 0.038
				var sway := sin(t_s * 2.6) * 0.045
				back_vis.transform = base_xf * Transform3D(Basis(Vector3.RIGHT, sway).scaled(Vector3(breath, 1.0, breath)), Vector3.ZERO)

	if _stage_vfx_timer > 0.0 and _stage_vfx_ring != null:
		_stage_vfx_timer = maxf(0.0, _stage_vfx_timer - delta)
		var p := 1.0 - (_stage_vfx_timer / 0.65)
		var sc := lerpf(0.45, 2.25, clampf(p, 0.0, 1.0))
		_stage_vfx_ring.scale = Vector3(sc, 1.0, sc)
		var mat := (_stage_vfx_ring.mesh as TorusMesh).material as StandardMaterial3D
		if mat != null:
			mat.albedo_color.a = clampf((_stage_vfx_timer / 0.65) * 0.85, 0.0, 0.85)
		if _stage_vfx_timer <= 0.0:
			_stage_vfx_ring.visible = false

	if _cam != null:
		var tgt_pos := Vector3(-0.56, 1.46, 3.74)
		var tgt_look := Vector3(-0.22, 0.96, 0.0)
		if _locker_photo_mode and not _focus_chicken and not _focus_mount:
			tgt_pos = Vector3(0.08, 1.38, 3.85)
			tgt_look = Vector3(0.18, 0.88, 0.0)
		elif _focus_chicken and _chicken_model != null and is_instance_valid(_chicken_model):
			var cpos := _chicken_model.global_position
			var cx_off := 0.0 if _locker_photo_mode else -0.22
			tgt_pos = cpos + Vector3(cx_off - 0.18, 0.90, 2.24)
			tgt_look = cpos + Vector3(cx_off, 0.56, 0.0)
		elif _focus_mount and _mount_model != null and is_instance_valid(_mount_model):
			var mpos := _mount_model.global_position
			var mx_off := 0.0 if _locker_photo_mode else -0.22
			if _cam_mode == "mount_head":
				tgt_pos = mpos + Vector3(mx_off - 0.34, 1.24, 1.94)
				tgt_look = mpos + Vector3(mx_off + 0.02, 0.86, 0.14)
			else:
				tgt_pos = mpos + Vector3(mx_off - 0.38, 1.05, 2.55)
				tgt_look = mpos + Vector3(mx_off, 0.68, 0.0)
		elif _cam_mode == "hero_head" and _hero_model != null and is_instance_valid(_hero_model):
			var hpos := _hero_model.global_position
			tgt_pos = hpos + Vector3(-0.34, 1.56, 2.02)
			tgt_look = hpos + Vector3(-0.18, 1.38, 0.0)
		elif _cam_mode == "hero_back":
			tgt_pos = Vector3(-0.44, 1.48, 3.10)
			tgt_look = Vector3(-0.14, 1.02, 0.0)
		elif _active_tab == "locker":
			tgt_pos = Vector3(-0.54, 1.44, 3.62)
			tgt_look = Vector3(-0.18, 0.94, 0.0)
		if absf(_stage_zoom_offset) > 0.001:
			var dvec := tgt_pos - tgt_look
			var cur_d := maxf(0.1, dvec.length())
			var new_d := maxf(1.20, cur_d + _stage_zoom_offset)
			tgt_pos = tgt_look + dvec.normalized() * new_d
		_cam.position = _cam.position.lerp(tgt_pos, clampf(delta * 6.5, 0.0, 1.0))
		_cam_look_current = _cam_look_current.lerp(tgt_look, clampf(delta * 6.5, 0.0, 1.0))
		_cam.look_at(_cam_look_current, Vector3.UP)


func _apply_stage_graphics() -> void:
	if _stage_env != null:
		_stage_env.glow_enabled = GameConfig.bloom_enabled
	if _stage_sun != null:
		_stage_sun.shadow_enabled = (GameConfig.shadow_quality != "low")


func _sync_audio_ui_controls() -> void:
	if _master_slider != null and is_instance_valid(_master_slider):
		var mv := roundf(AudioManager.master_volume * 100.0)
		_master_slider.set_value_no_signal(mv)
		if _master_pct_lbl != null and is_instance_valid(_master_pct_lbl):
			_master_pct_lbl.text = "%d%%" % int(round(mv))
	if _sfx_slider != null and is_instance_valid(_sfx_slider):
		var sv := roundf(AudioManager.sfx_volume * 100.0)
		_sfx_slider.set_value_no_signal(sv)
		if _sfx_pct_lbl != null and is_instance_valid(_sfx_pct_lbl):
			_sfx_pct_lbl.text = "%d%%" % int(round(sv))
	if _music_slider != null and is_instance_valid(_music_slider):
		var bv := roundf(AudioManager.music_volume * 100.0)
		_music_slider.set_value_no_signal(bv)
		if _music_pct_lbl != null and is_instance_valid(_music_pct_lbl):
			_music_pct_lbl.text = "%d%%" % int(round(bv))
	if _audio_dev_opt != null and is_instance_valid(_audio_dev_opt):
		for di in range(_audio_dev_opt.item_count):
			if String(_audio_dev_opt.get_item_metadata(di)) == AudioManager.output_device:
				_audio_dev_opt.select(di)
				break


func _sync_sensitivity_ui_controls() -> void:
	if _sens_slider != null and is_instance_valid(_sens_slider):
		var pct := clampf(roundf((GameConfig.mouse_sensitivity / GameConfig.DEFAULT_MOUSE_SENSITIVITY) * 100.0), 33.0, 250.0)
		_sens_slider.set_value_no_signal(pct)
		if _sens_pct_lbl != null and is_instance_valid(_sens_pct_lbl):
			_sens_pct_lbl.text = "%d%% (%.2fx)" % [int(round(pct)), pct / 100.0]


func _sync_gameplay_ui_controls() -> void:
	if _crosshair_style_opt != null and is_instance_valid(_crosshair_style_opt):
		for si in range(_crosshair_style_opt.item_count):
			if String(_crosshair_style_opt.get_item_metadata(si)) == GameConfig.crosshair_style:
				_crosshair_style_opt.select(si)
				break
	for cid in _crosshair_color_buttons.keys():
		var btn: Button = _crosshair_color_buttons[cid] as Button
		var sb: StyleBoxFlat = _crosshair_color_styles.get(cid) as StyleBoxFlat
		var is_sel: bool = (String(cid) == GameConfig.crosshair_color_id)
		if btn != null and is_instance_valid(btn):
			btn.text = "✓" if is_sel else ""
		if sb != null:
			sb.border_color = GhibliUI.HONEY_GOLD if is_sel else GhibliUI.CARVED_WOOD
			sb.set_border_width_all(3 if is_sel else 1)
			sb.shadow_size = 3 if is_sel else 1
	if _fov_slider != null and is_instance_valid(_fov_slider):
		var target_fov := clampf(roundf(GameConfig.base_fov), GameConfig.MIN_BASE_FOV, GameConfig.MAX_BASE_FOV)
		if not is_equal_approx(_fov_slider.value, target_fov):
			_fov_slider.set_value_no_signal(target_fov)
		if _fov_val_lbl != null and is_instance_valid(_fov_val_lbl):
			_fov_val_lbl.text = "%d°" % int(round(target_fov))
	if _dmg_scale_slider != null and is_instance_valid(_dmg_scale_slider):
		var pct := clampf(roundf(GameConfig.damage_number_scale * 100.0), 75.0, 140.0)
		if not is_equal_approx(_dmg_scale_slider.value, pct):
			_dmg_scale_slider.set_value_no_signal(pct)
		if _dmg_scale_val_lbl != null and is_instance_valid(_dmg_scale_val_lbl):
			_dmg_scale_val_lbl.text = "%d%%" % int(round(pct))
	if _ui_scale_slider != null and is_instance_valid(_ui_scale_slider):
		var upct := clampf(roundf(GameConfig.ui_scale * 100.0), 100.0, 125.0)
		if not is_equal_approx(_ui_scale_slider.value, upct):
			_ui_scale_slider.set_value_no_signal(upct)
		if _ui_scale_val_lbl != null and is_instance_valid(_ui_scale_val_lbl):
			_ui_scale_val_lbl.text = "%d%%" % int(round(upct))
	if _shake_slider != null and is_instance_valid(_shake_slider):
		var spct_sh := clampf(roundf(GameConfig.screen_shake_scale * 100.0), 0.0, 100.0)
		if not is_equal_approx(_shake_slider.value, spct_sh):
			_shake_slider.set_value_no_signal(spct_sh)
		if _shake_val_lbl != null and is_instance_valid(_shake_val_lbl):
			_shake_val_lbl.text = "%d%%" % int(round(spct_sh))
	if _auto_pickup_check != null and is_instance_valid(_auto_pickup_check):
		_auto_pickup_check.set_pressed_no_signal(GameConfig.auto_pickup_enabled)
	if _invert_y_check != null and is_instance_valid(_invert_y_check):
		_invert_y_check.set_pressed_no_signal(GameConfig.invert_y)
	if _perf_hud_check != null and is_instance_valid(_perf_hud_check):
		_perf_hud_check.set_pressed_no_signal(GameConfig.show_perf_hud)
	if _hud_minimal_check != null and is_instance_valid(_hud_minimal_check):
		_hud_minimal_check.set_pressed_no_signal(GameConfig.hud_minimal)
	if _colorblind_opt != null and is_instance_valid(_colorblind_opt):
		_sync_option_by_meta(_colorblind_opt, GameConfig.colorblind_mode)
	if _lang_opt != null and is_instance_valid(_lang_opt):
		_sync_option_by_meta(_lang_opt, GameConfig.ui_language)
	_sync_gamepad_ui_controls()
	_refresh_keybind_buttons()
	_apply_core_ui_language()
	_sync_drop_zone_ui_controls()
	if _crosshair_preview != null and is_instance_valid(_crosshair_preview):
		_crosshair_preview.queue_redraw()


func _refresh_keybind_buttons() -> void:
	var lang: String = GameConfig.ui_language
	for row in GameConfig.REBINDABLE_ACTIONS:
		var act: String = String(row["action"])
		if _keybind_labels.has(act) and is_instance_valid(_keybind_labels[act]):
			(_keybind_labels[act] as Label).text = String(row.get(lang, row.get("th", act)))
		if _keybind_buttons.has(act) and is_instance_valid(_keybind_buttons[act]):
			var kb_btn := _keybind_buttons[act] as Button
			if _listening_keybind_action == act:
				kb_btn.text = GameConfig.tr_ui("keybind_press_any", "กดปุ่มใหม่...")
				GhibliUI.apply_button_style(kb_btn, "primary_gold", 6, 6, 3)
			else:
				var is_custom := GameConfig.custom_keybinds.has(act)
				kb_btn.text = "[%s]" % GameConfig.get_action_keyboard_label(act)
				GhibliUI.apply_button_style(kb_btn, "cerulean" if is_custom else "parchment", 6, 6, 3)


func _sync_gamepad_ui_controls() -> void:
	if _gp_sens_slider != null and is_instance_valid(_gp_sens_slider):
		var spct := clampf(roundf(GameConfig.gamepad_sensitivity * 100.0), 30.0, 250.0)
		if not is_equal_approx(_gp_sens_slider.value, spct):
			_gp_sens_slider.set_value_no_signal(spct)
		if _gp_sens_val_lbl != null and is_instance_valid(_gp_sens_val_lbl):
			_gp_sens_val_lbl.text = "%d%%" % int(round(spct))
	if _gp_dz_slider != null and is_instance_valid(_gp_dz_slider):
		var dzpct := clampf(roundf(GameConfig.gamepad_deadzone * 100.0), 8.0, 35.0)
		if not is_equal_approx(_gp_dz_slider.value, dzpct):
			_gp_dz_slider.set_value_no_signal(dzpct)
		if _gp_dz_val_lbl != null and is_instance_valid(_gp_dz_val_lbl):
			_gp_dz_val_lbl.text = "%d%%" % int(round(dzpct))
	if _gp_invert_check != null and is_instance_valid(_gp_invert_check):
		_gp_invert_check.set_pressed_no_signal(GameConfig.gamepad_invert_y)
	if _gp_vib_check != null and is_instance_valid(_gp_vib_check):
		_gp_vib_check.set_pressed_no_signal(GameConfig.gamepad_vibration)
	if _gp_glyph_opt != null and is_instance_valid(_gp_glyph_opt):
		_sync_option_by_meta(_gp_glyph_opt, GameConfig.gamepad_glyph_style)


func _refresh_lobby_hint_label() -> void:
	if _hint_lbl == null or not is_instance_valid(_hint_lbl):
		return
	if GameConfig.is_gamepad_active():
		var st: String = GameConfig.get_resolved_gamepad_glyph_style()
		var tab_l: String = GameConfig.get_gamepad_action_glyph("ability_movement", st)
		var tab_r: String = GameConfig.get_gamepad_action_glyph("ability_combat", st)
		var ok_g: String = GameConfig.get_gamepad_action_glyph("jump", st)
		var back_g: String = GameConfig.get_gamepad_action_glyph("tactical_slide", st)
		_hint_lbl.text = GameConfig.tr_keyed(
			"🎮 %s/%s Tabs • %s Select • %s Back" % [tab_l, tab_r, ok_g, back_g],
			"🎮 %s/%s แท็บ • %s เลือก • %s กลับ" % [tab_l, tab_r, ok_g, back_g]
		)
	else:
		_hint_lbl.text = GameConfig.tr_ui("lobby_drag_hint")


func _refresh_gamepad_ui_labels() -> void:
	var st: String = GameConfig.get_resolved_gamepad_glyph_style()
	var tab_l: String = GameConfig.get_gamepad_action_glyph("ability_movement", st)
	var tab_r: String = GameConfig.get_gamepad_action_glyph("ability_combat", st)
	var tabs_g: String = "%s/%s" % [tab_l, tab_r]
	if _gp_section_hdr != null and is_instance_valid(_gp_section_hdr):
		_gp_section_hdr.text = GameConfig.tr_keyed("🎮 Controller / Gamepad (%s Tabs)" % tabs_g, "🎮 คอนโทรลเลอร์ / จอยเกม (%s สลับแท็บ)" % tabs_g)
	_refresh_lobby_hint_label()
	if _gp_status_lbl != null and is_instance_valid(_gp_status_lbl):
		var pads := Input.get_connected_joypads()
		if GameConfig.is_gamepad_active() or not pads.is_empty():
			_gp_status_lbl.text = "%s • %s" % [GameConfig.get_gamepad_badge_text(), GameConfig.tr_keyed("Active", "พร้อมใช้งาน")]
		else:
			_gp_status_lbl.text = GameConfig.tr_keyed("Plug & Play Ready", "รองรับเสียบเล่นทันที")
	if _gp_sens_lbl != null and is_instance_valid(_gp_sens_lbl):
		_gp_sens_lbl.text = GameConfig.tr_keyed("Stick Aim Speed", "ความไวจอยขวา")
	if _gp_dz_lbl != null and is_instance_valid(_gp_dz_lbl):
		_gp_dz_lbl.text = GameConfig.tr_keyed("Stick Deadzone", "เดดโซนก้านจอย")
	if _gp_glyph_lbl != null and is_instance_valid(_gp_glyph_lbl):
		_gp_glyph_lbl.text = GameConfig.tr_keyed("Button Prompts", "ไอคอนปุ่มจอย")
	if _gp_invert_check != null and is_instance_valid(_gp_invert_check):
		_gp_invert_check.text = GameConfig.tr_keyed("Invert Stick Y", "กลับแกน Y จอย")
	if _gp_vib_check != null and is_instance_valid(_gp_vib_check):
		_gp_vib_check.text = GameConfig.tr_keyed("Vibration / Rumble", "ระบบสั่นจอย")
	if _gp_glyph_opt != null and is_instance_valid(_gp_glyph_opt):
		var is_en := (GameConfig.ui_language == "en")
		for gi in range(_gp_glyph_opt.item_count):
			var g_id := String(_gp_glyph_opt.get_item_metadata(gi))
			match g_id:
				"auto":
					_gp_glyph_opt.set_item_text(gi, "Auto Detect" if is_en else "ตรวจจับอัตโนมัติ (Auto)")
				"xbox":
					_gp_glyph_opt.set_item_text(gi, "Xbox (A/B/X/Y • LB/RB)")
				"playstation":
					_gp_glyph_opt.set_item_text(gi, "PlayStation (✕/○/□/△ • L1/R1)")
				"nintendo":
					_gp_glyph_opt.set_item_text(gi, "Nintendo Switch (B/A/Y/X • L/R)")


func _apply_core_ui_language() -> void:
	var tab_keys := {
		"play": "tab_play",
		"locker": "tab_locker",
		"lan": "tab_lan",
		"career": "tab_career",
		"settings": "tab_settings"
	}
	for tid in tab_keys.keys():
		if _tab_buttons.has(tid) and is_instance_valid(_tab_buttons[tid]):
			(_tab_buttons[tid] as Button).text = GameConfig.tr_ui(String(tab_keys[tid]))
	for k_ui in _i18n_ctrls.keys():
		var ctrl_v: Variant = _i18n_ctrls[k_ui]
		if ctrl_v != null and is_instance_valid(ctrl_v):
			if ctrl_v is Label:
				(ctrl_v as Label).text = GameConfig.tr_ui(String(k_ui))
			elif ctrl_v is Button:
				(ctrl_v as Button).text = GameConfig.tr_ui(String(k_ui))
	if _quick_guide_btn != null and is_instance_valid(_quick_guide_btn):
		_quick_guide_btn.text = GameConfig.tr_ui("quick_guide_btn", "? 15s Guide")
		_quick_guide_btn.tooltip_text = GameConfig.tr_ui("quick_guide_tip", "Toggle 15s Guide")
	if _name_edit != null and is_instance_valid(_name_edit):
		_name_edit.placeholder_text = GameConfig.tr_ui("name_placeholder", "Hero Name...")
	for mid in _mode_card_labels.keys():
		var pair: Dictionary = _mode_card_labels[mid] as Dictionary
		var t_lbl: Label = pair.get("title") as Label
		var s_lbl: Label = pair.get("sub") as Label
		var k_pref := "mode_br" if String(mid) == "br" else ("mode_duo" if String(mid) == "duo_bot" else "mode_explore")
		if is_instance_valid(t_lbl):
			t_lbl.text = GameConfig.tr_ui(k_pref + "_title")
		if is_instance_valid(s_lbl):
			if String(mid) == "br":
				s_lbl.text = GameConfig.tr_ui("mode_br_sub_fmt", "Solo vs %d Bots") % int(GameConfig.bot_count)
			else:
				s_lbl.text = GameConfig.tr_ui(k_pref + "_sub")
	if _solo_rival_duel_btn != null and is_instance_valid(_solo_rival_duel_btn):
		_solo_rival_duel_btn.text = GameConfig.tr_ui("duel_1v1_btn")
	for cid in _class_sub_labels.keys():
		var cs_lbl: Label = _class_sub_labels[cid] as Label
		if is_instance_valid(cs_lbl):
			cs_lbl.text = GameConfig.tr_ui("class_%s_sub" % String(cid), cs_lbl.text)
	if _cozy_info_lbl != null and is_instance_valid(_cozy_info_lbl):
		_cozy_info_lbl.text = GameConfig.tr_ui("cozy_info_banner")
	if _surprise_realm_btn != null and is_instance_valid(_surprise_realm_btn):
		_surprise_realm_btn.text = GameConfig.tr_keyed("🎲 Surprise", "🎲 สุ่มโลก")
		_surprise_realm_btn.tooltip_text = GameConfig.tr_keyed("Roll a random Class, Realm Rule, Time of Day & Drop Zone", "สุ่มอาชีพ กฎพิเศษ ช่วงเวลา และจุดกระโดดในคลิกเดียว")
	if _surprise_realm_lbl != null and is_instance_valid(_surprise_realm_lbl) and not _surprise_realm_last_roll.is_empty():
		var is_en_sr := (GameConfig.ui_language == "en")
		_surprise_realm_lbl.text = String(_surprise_realm_last_roll.get("summary_en" if is_en_sr else "summary_th", ""))
	if _sky_drop_check != null and is_instance_valid(_sky_drop_check):
		_sky_drop_check.text = GameConfig.tr_ui("sky_drop_chk")
	if _duo_bot_check != null and is_instance_valid(_duo_bot_check):
		_duo_bot_check.text = GameConfig.tr_ui("duo_bot_chk")
	if _stage_atk_btn != null and is_instance_valid(_stage_atk_btn):
		_stage_atk_btn.text = GameConfig.tr_ui("stage_attack_btn")
	if _chicken_focus_btn != null and is_instance_valid(_chicken_focus_btn):
		_chicken_focus_btn.text = GameConfig.tr_ui("stage_hero_btn") if _focus_chicken else GameConfig.tr_ui("stage_chicken_btn")
	if _stage_rand_btn != null and is_instance_valid(_stage_rand_btn):
		_stage_rand_btn.text = GameConfig.tr_ui("stage_random_btn")
	if _quick_locker_btn != null and is_instance_valid(_quick_locker_btn):
		_quick_locker_btn.text = GameConfig.tr_ui("open_locker_btn")
	# Locker Tab localization
	if _hdr_preset_save_btn != null and is_instance_valid(_hdr_preset_save_btn):
		_hdr_preset_save_btn.text = GameConfig.tr_ui("locker_save_btn")
	if _header_preset_load_btn != null and is_instance_valid(_header_preset_load_btn):
		_header_preset_load_btn.text = GameConfig.tr_ui("locker_equip_btn")
	if _hdr_preset_ren_btn != null and is_instance_valid(_hdr_preset_ren_btn):
		_hdr_preset_ren_btn.text = GameConfig.tr_ui("locker_rename_btn")
	if _header_preset_rename_edit != null and is_instance_valid(_header_preset_rename_edit):
		_header_preset_rename_edit.placeholder_text = GameConfig.tr_ui("locker_rename_ph")
	if _locker_themes_btn != null and is_instance_valid(_locker_themes_btn):
		_locker_themes_btn.text = GameConfig.tr_ui("locker_themes_fmt") % GameConfig.GHIBLI_THEME_SETS.size()
	for cat_id in _locker_cat_buttons.keys():
		var cb_btn: Button = _locker_cat_buttons[cat_id] as Button
		if is_instance_valid(cb_btn):
			var cat_txt := GameConfig.tr_ui("locker_cat_%s" % String(cat_id), cb_btn.text)
			cb_btn.text = cat_txt
			cb_btn.tooltip_text = cat_txt
	if _locker_search_edit != null and is_instance_valid(_locker_search_edit):
		_locker_search_edit.placeholder_text = GameConfig.tr_ui("locker_search_ph")
	if _locker_fav_only_btn != null and is_instance_valid(_locker_fav_only_btn):
		_locker_fav_only_btn.text = GameConfig.tr_ui("locker_fav_on") if _locker_fav_only else GameConfig.tr_ui("locker_fav_btn")
		_locker_fav_only_btn.tooltip_text = GameConfig.tr_keyed("Filter to starred ★ favorites — click again to show all", "กรองแสดงเฉพาะไอเทมที่กด ★ หัวใจไว้ — คลิกซ้ำเพื่อดูทั้งหมด")
	for chip_id in _locker_chip_btns.keys():
		var ch_b: Button = _locker_chip_btns[chip_id] as Button
		if is_instance_valid(ch_b):
			ch_b.text = GameConfig.tr_ui("locker_chip_%s" % String(chip_id), ch_b.text)
	if _locker_chicken_btn != null and is_instance_valid(_locker_chicken_btn):
		_locker_chicken_btn.text = GameConfig.tr_keyed("Back to Hero", "กลับดูฮีโร่") if _focus_chicken else GameConfig.tr_ui("locker_view_chicken")
	if _locker_mount_btn != null and is_instance_valid(_locker_mount_btn):
		_locker_mount_btn.text = GameConfig.tr_keyed("Back to Hero", "กลับดูฮีโร่") if _focus_mount else GameConfig.tr_ui("locker_view_mount")
	if _locker_rand_btn != null and is_instance_valid(_locker_rand_btn):
		_locker_rand_btn.text = GameConfig.tr_ui("locker_rand_btn")
	if _locker_empty_head_lbl != null and is_instance_valid(_locker_empty_head_lbl):
		_locker_empty_head_lbl.text = GameConfig.tr_ui("locker_empty_hdr")
	if _locker_reset_filter_btn != null and is_instance_valid(_locker_reset_filter_btn):
		_locker_reset_filter_btn.text = GameConfig.tr_ui("locker_empty_reset")
	if _locker_skin_title_lbl != null and is_instance_valid(_locker_skin_title_lbl):
		_locker_skin_title_lbl.text = GameConfig.tr_ui("locker_skin_hdr")
	if _skin_original_btn != null and is_instance_valid(_skin_original_btn):
		var is_orig_lang := (GameConfig.selected_skin == "royal_azure")
		_skin_original_btn.text = GameConfig.tr_keyed("✓ ✨ Original Outfit Palette (Active)", "✓ ✨ สีต้นฉบับชุด (Original — ใช้งานอยู่)") if is_orig_lang else GameConfig.tr_keyed("✨ Original Outfit Palette", "✨ สีต้นฉบับชุด (Original)")
		_skin_original_btn.tooltip_text = GameConfig.tr_keyed("Reset outfit dye to the authentic original palette of the current outfit (Ghibli / Royal)", "ล้างการย้อมสี กลับไปใช้โทนสีต้นฉบับแท้ของชุดปัจจุบัน (สำหรับชุด Ghibli / Royal)")
	for sid_l in _skin_buttons.keys():
		var sb_l: Button = _skin_buttons[sid_l] as Button
		if is_instance_valid(sb_l) and GameConfig.SKINS.has(sid_l):
			var sk_i: Dictionary = GameConfig.SKINS[sid_l]
			sb_l.text = String(sk_i["title"]) if GameConfig.ui_language == "en" else String(sk_i["thai"])
			sb_l.tooltip_text = String(sk_i["title"]) if GameConfig.ui_language == "en" else ("%s (%s)" % [String(sk_i["title"]), String(sk_i["thai"])])
	if _locker_emote_hdr_lbl != null and is_instance_valid(_locker_emote_hdr_lbl):
		_locker_emote_hdr_lbl.text = GameConfig.tr_ui("locker_emote_hdr")
	var em_tip := GameConfig.tr_keyed("Preview hero emote (or chicken dance when focused on chicken)", "ลองดูท่า Emote ของฮีโร่ (หรือท่าเต้นน้องไก่เมื่อซูมดูน้องไก่)")
	for em_k in _locker_emote_buttons.keys():
		var eb: Button = _locker_emote_buttons[em_k] as Button
		if is_instance_valid(eb):
			match String(em_k):
				"Emote_Wave":
					eb.text = GameConfig.tr_keyed("👋 Wave", "👋 โบกมือ")
				"Emote_Cheer":
					eb.text = GameConfig.tr_keyed("🎉 Cheer", "🎉 ดีใจ")
				"Emote_Dance":
					eb.text = GameConfig.tr_keyed("💃 Dance", "💃 เต้นรำ")
			eb.tooltip_text = em_tip
	if _locker_emote_atk_btn != null and is_instance_valid(_locker_emote_atk_btn):
		_locker_emote_atk_btn.text = GameConfig.tr_keyed("⚔️ Attack Pose", "⚔️ ท่าฟัน/ยิงอาวุธ")
	if _locker_emote_chick_btn != null and is_instance_valid(_locker_emote_chick_btn):
		_locker_emote_chick_btn.text = GameConfig.tr_keyed("🐥 Chicken Dance", "🐥 น้องไก่เต้นรำ")
	if _mount_gait_btn != null and is_instance_valid(_mount_gait_btn):
		var gmode_cur: Dictionary = MOUNT_GAIT_MODES[posmod(_mount_gait_idx, MOUNT_GAIT_MODES.size())]
		_mount_gait_btn.text = String(gmode_cur.get("en", gmode_cur["label"])) if GameConfig.ui_language == "en" else String(gmode_cur["label"])
		_mount_gait_btn.tooltip_text = GameConfig.tr_keyed("Click to cycle mount gait preview (Idle / Walk / Trot / Gallop)", "คลิกเพื่อสลับดูท่าก้าวขาม้า (ยืน / เดินช้า / วิ่งเหยาะ / ควบเร็ว)")
	_refresh_lobby_hint_label()
	if _studio_spin_btn != null and is_instance_valid(_studio_spin_btn):
		_studio_spin_btn.text = GameConfig.tr_keyed("▶️ Spin", "▶️ หมุน") if _spin_frozen else GameConfig.tr_keyed("⏸️ Freeze", "⏸️ หยุดหมุน")
	if _studio_flip_btn != null and is_instance_valid(_studio_flip_btn):
		_studio_flip_btn.tooltip_text = GameConfig.tr_keyed("Flip front / back view instantly", "หมุนดูหน้า-หลังทันที")
	for st_tid in _studio_tod_buttons.keys():
		var st_tb: Button = _studio_tod_buttons[st_tid] as Button
		if is_instance_valid(st_tb):
			match String(st_tid):
				"morning":
					st_tb.text = GameConfig.tr_keyed("☀️ Day", "☀️ เช้า")
				"sunset":
					st_tb.text = GameConfig.tr_keyed("🌅 Dusk", "🌅 เย็น")
				"twilight":
					st_tb.text = GameConfig.tr_keyed("🌙 Night", "🌙 ค่ำ")
	if _studio_rst_zoom_btn != null and is_instance_valid(_studio_rst_zoom_btn):
		_studio_rst_zoom_btn.tooltip_text = GameConfig.tr_keyed("Reset camera zoom", "รีเซ็ตระยะซูมกล้อง")
	if _studio_photo_btn != null and is_instance_valid(_studio_photo_btn):
		_studio_photo_btn.text = GameConfig.tr_keyed("📷 Full View", "📷 ชมเต็มจอ")
	if _photo_exit_btn != null and is_instance_valid(_photo_exit_btn):
		_photo_exit_btn.text = GameConfig.tr_keyed("✨ Back to Locker", "✨ กลับหน้าแต่งตัว")
	_rebuild_theme_sets_gallery()
	_rebuild_locker_context_strip()
	_rebuild_locker_grid()
	_refresh_locker_swatches()
	_sync_locker_filter_chip_styles()
	_rebuild_wardrobe_presets()
	# 15s Quick Guide Popup
	if _guide_title_lbl != null and is_instance_valid(_guide_title_lbl):
		_guide_title_lbl.text = GameConfig.tr_ui("guide_15s_title")
	for gi in range(_guide_step_labels.size()):
		var gsl: Label = _guide_step_labels[gi]
		if is_instance_valid(gsl):
			gsl.text = GameConfig.tr_ui("guide_15s_step%d" % (gi + 1))
	if _guide_ok_btn != null and is_instance_valid(_guide_ok_btn):
		_guide_ok_btn.text = GameConfig.tr_ui("guide_15s_ok")
	# LAN Tab
	if _lan_hdr_lbl != null and is_instance_valid(_lan_hdr_lbl):
		_lan_hdr_lbl.text = GameConfig.tr_ui("lan_tab_hdr")
	if _lan_host_open_btn != null and is_instance_valid(_lan_host_open_btn):
		_lan_host_open_btn.text = GameConfig.tr_ui("lan_host_btn")
	if _lan_join_open_btn != null and is_instance_valid(_lan_join_open_btn):
		_lan_join_open_btn.text = GameConfig.tr_ui("lan_join_btn")
	if _lan_ip_info_lbl != null and is_instance_valid(_lan_ip_info_lbl):
		var ips_txt := ", ".join(NetworkManager.get_local_lan_ips())
		_lan_ip_info_lbl.text = GameConfig.tr_ui("lan_ip_info_fmt") % [ips_txt, GameConfig.DEFAULT_PORT]
	if _lan_copy_ip_btn != null and is_instance_valid(_lan_copy_ip_btn):
		_lan_copy_ip_btn.text = GameConfig.tr_ui("lan_copy_ip_btn")
	if _lan_start_duo_btn != null and is_instance_valid(_lan_start_duo_btn):
		_lan_start_duo_btn.text = GameConfig.tr_ui("lan_start_duo_btn")
	if _lan_start_cozy_btn != null and is_instance_valid(_lan_start_cozy_btn):
		_lan_start_cozy_btn.text = GameConfig.tr_ui("lan_start_cozy_btn")
	if _lan_start_duel_btn != null and is_instance_valid(_lan_start_duel_btn):
		_lan_start_duel_btn.text = GameConfig.tr_ui("lan_start_duel_btn")
	if _ip_edit != null and is_instance_valid(_ip_edit):
		_ip_edit.placeholder_text = GameConfig.tr_ui("lan_ip_placeholder")
	if _lan_connect_btn != null and is_instance_valid(_lan_connect_btn):
		_lan_connect_btn.text = GameConfig.tr_ui("lan_connect_btn")
	if _lan_ping_hdr_lbl != null and is_instance_valid(_lan_ping_hdr_lbl):
		_lan_ping_hdr_lbl.text = GameConfig.tr_ui("lan_ping_hdr")
	if _lan_leave_btn != null and is_instance_valid(_lan_leave_btn):
		_lan_leave_btn.text = GameConfig.tr_ui("lan_leave_btn")
	if _lan_scan_btn != null and is_instance_valid(_lan_scan_btn):
		_lan_scan_btn.text = GameConfig.tr_ui("lan_scan_stop_btn") if _lan_scanning else GameConfig.tr_ui("lan_scan_btn")
	if _lan_scan_lbl != null and is_instance_valid(_lan_scan_lbl) and not _lan_scanning and _lan_last_hosts_sig.is_empty():
		_lan_scan_lbl.text = GameConfig.tr_ui("lan_scan_hint")
	if _lan_scanning or not _lan_last_hosts_sig.is_empty():
		_lan_last_hosts_sig = "__lang_refresh__"
		_refresh_discovered_lan_hosts()
	_on_lobby_updated()
	# Career & Settings Tab
	if _career_section_hdr != null and is_instance_valid(_career_section_hdr):
		_career_section_hdr.text = GameConfig.tr_ui("career_title")
	for sk_id in _career_stat_titles.keys():
		var st_l: Label = _career_stat_titles[sk_id] as Label
		if is_instance_valid(st_l):
			st_l.text = GameConfig.tr_ui("career_stat_%s" % String(sk_id))
	if _career_goto_settings_btn != null and is_instance_valid(_career_goto_settings_btn):
		_career_goto_settings_btn.text = GameConfig.tr_ui("career_goto_settings")
	if _settings_section_hdr != null and is_instance_valid(_settings_section_hdr):
		_settings_section_hdr.text = GameConfig.tr_ui("settings_title")
	if _audio_section_hdr != null and is_instance_valid(_audio_section_hdr):
		_audio_section_hdr.text = GameConfig.tr_ui("settings_audio")
	if _a11y_section_hdr != null and is_instance_valid(_a11y_section_hdr):
		_a11y_section_hdr.text = GameConfig.tr_ui("settings_accessibility")
	if _cb_lbl != null and is_instance_valid(_cb_lbl):
		_cb_lbl.text = GameConfig.tr_ui("cb_label")
	if _lang_lbl != null and is_instance_valid(_lang_lbl):
		_lang_lbl.text = GameConfig.tr_ui("lang_label")
	if _keybind_hdr_lbl != null and is_instance_valid(_keybind_hdr_lbl):
		_keybind_hdr_lbl.text = GameConfig.tr_ui("keybind_header")
	if _keybind_reset_btn != null and is_instance_valid(_keybind_reset_btn):
		_keybind_reset_btn.text = GameConfig.tr_ui("keybind_reset")
	if _auto_pickup_check != null and is_instance_valid(_auto_pickup_check):
		_auto_pickup_check.text = GameConfig.tr_ui("settings_auto_pickup")
	if _invert_y_check != null and is_instance_valid(_invert_y_check):
		_invert_y_check.text = GameConfig.tr_ui("settings_invert_y")
	if _perf_hud_check != null and is_instance_valid(_perf_hud_check):
		_perf_hud_check.text = GameConfig.tr_ui("settings_perf_hud")
	if _hud_minimal_check != null and is_instance_valid(_hud_minimal_check):
		_hud_minimal_check.text = GameConfig.tr_ui("settings_hud_minimal")
	if _shake_lbl != null and is_instance_valid(_shake_lbl):
		_shake_lbl.text = GameConfig.tr_keyed("Screen Shake (Motion)", "แรงกล้องสั่น (ลดเวียนหัว)")
	if _gameplay_reset_btn != null and is_instance_valid(_gameplay_reset_btn):
		_gameplay_reset_btn.text = GameConfig.tr_ui("settings_reset_qol")
	_refresh_gamepad_ui_labels()
	if _test_audio_btn != null and is_instance_valid(_test_audio_btn):
		_test_audio_btn.text = GameConfig.tr_ui("settings_test_sound")
	if _bloom_check != null and is_instance_valid(_bloom_check):
		_bloom_check.text = GameConfig.tr_ui("settings_bloom")
	if _colorblind_opt != null and is_instance_valid(_colorblind_opt):
		var lbl_key := "label_en" if GameConfig.ui_language == "en" else "label_th"
		for ci in range(_colorblind_opt.item_count):
			var cmode := String(_colorblind_opt.get_item_metadata(ci))
			var cpal: Dictionary = GameConfig.COLORBLIND_PALETTES.get(cmode, {}) as Dictionary
			_colorblind_opt.set_item_text(ci, String(cpal.get(lbl_key, cmode.capitalize())))
	# Refresh Lobby & Settings dropdown labels live on TH <-> EN switch!
	if _drop_zone_opt != null and is_instance_valid(_drop_zone_opt):
		for di in range(_drop_zone_opt.item_count):
			var dz_id := String(_drop_zone_opt.get_item_metadata(di))
			_drop_zone_opt.set_item_text(di, GameConfig.get_localized_preset_label("drop_zone", dz_id))
	if _tod_opt != null and is_instance_valid(_tod_opt):
		for ti in range(_tod_opt.item_count):
			var tod_id := String(_tod_opt.get_item_metadata(ti))
			_tod_opt.set_item_text(ti, GameConfig.get_localized_preset_label("tod", tod_id))
	if _pace_opt != null and is_instance_valid(_pace_opt):
		for pi in range(_pace_opt.item_count):
			var pid := String(_pace_opt.get_item_metadata(pi))
			_pace_opt.set_item_text(pi, GameConfig.get_localized_preset_label("pace", pid))
	_refresh_realm_modifier_ui()
	if _bot_diff_opt != null and is_instance_valid(_bot_diff_opt):
		for bdi in range(_bot_diff_opt.item_count):
			var bdk := String(_bot_diff_opt.get_item_metadata(bdi))
			_bot_diff_opt.set_item_text(bdi, GameConfig.get_localized_preset_label("difficulty", bdk))
	if _partner_mount_opt != null and is_instance_valid(_partner_mount_opt):
		for pmi in range(_partner_mount_opt.item_count):
			var pmid := String(_partner_mount_opt.get_item_metadata(pmi))
			if GameConfig.MOUNT_SKINS.has(pmid):
				_partner_mount_opt.set_item_text(pmi, _short_locker_title(String(GameConfig.MOUNT_SKINS[pmid]["title"]), pmid))
	if _shadow_opt != null and is_instance_valid(_shadow_opt):
		for si in range(_shadow_opt.item_count):
			var sq_id := String(_shadow_opt.get_item_metadata(si))
			_shadow_opt.set_item_text(si, GameConfig.get_localized_preset_label("shadow", sq_id))
	if _crosshair_style_opt != null and is_instance_valid(_crosshair_style_opt):
		for csi in range(_crosshair_style_opt.item_count):
			var cs_id := String(_crosshair_style_opt.get_item_metadata(csi))
			_crosshair_style_opt.set_item_text(csi, GameConfig.get_localized_preset_label("crosshair_style", cs_id))
	for ch_cid in _crosshair_color_buttons.keys():
		var ch_btn: Button = _crosshair_color_buttons[ch_cid] as Button
		if is_instance_valid(ch_btn):
			ch_btn.tooltip_text = GameConfig.get_localized_preset_label("crosshair_color", String(ch_cid))
	if _audio_dev_opt != null and is_instance_valid(_audio_dev_opt):
		for adi in range(_audio_dev_opt.item_count):
			var dmeta := String(_audio_dev_opt.get_item_metadata(adi))
			if dmeta == "Default":
				_audio_dev_opt.set_item_text(adi, GameConfig.tr_keyed("🔊 Windows Default", "🔊 ค่าเริ่มต้น Windows (Default)"))
	if _audio_status_lbl != null and is_instance_valid(_audio_status_lbl):
		_audio_status_lbl.text = GameConfig.tr_keyed("Output: %s", "ช่องเสียง: %s") % AudioManager.output_device
	if _career_history_hdr != null and is_instance_valid(_career_history_hdr):
		_career_history_hdr.text = GameConfig.tr_ui("career_history_fmt") % GameConfig.CAREER_HISTORY_MAX
	_sync_play_mode_ui()
	_refresh_class_preview()
	_refresh_career_dashboard()


func _sync_drop_zone_ui_controls() -> void:
	if _drop_zone_opt != null and is_instance_valid(_drop_zone_opt):
		var dz_id := String(GameConfig.preferred_drop_zone) if "preferred_drop_zone" in GameConfig else "random"
		_sync_option_by_meta(_drop_zone_opt, dz_id)
	if _sky_drop_check != null and is_instance_valid(_sky_drop_check):
		var sd_on := bool(GameConfig.sky_drop_entry_enabled) if "sky_drop_entry_enabled" in GameConfig else false
		if _sky_drop_check.button_pressed != sd_on:
			_sky_drop_check.set_pressed_no_signal(sd_on)


func select_play_mode(mode_id: String, play_sfx: bool = true) -> void:
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	match mode_id:
		"explore":
			GameConfig.match_pace = "explore"
			GameConfig.solo_duo_partner = false
		"duo_bot":
			GameConfig.solo_duo_partner = true
			if GameConfig.match_pace == "explore":
				GameConfig.match_pace = "standard"
		_:
			GameConfig.solo_duo_partner = false
			if GameConfig.match_pace == "explore":
				GameConfig.match_pace = "standard"
	GameConfig.save_settings()
	_sync_play_mode_ui()


func _get_active_play_mode() -> String:
	if GameConfig.match_pace == "explore":
		return "explore"
	if GameConfig.solo_duo_partner:
		return "duo_bot"
	return "br"


func set_match_options_expanded(expanded: bool, play_sfx: bool = true) -> void:
	_match_options_expanded = expanded
	if _match_options_card != null and is_instance_valid(_match_options_card):
		_match_options_card.visible = expanded
	if _match_options_drawer != null and is_instance_valid(_match_options_drawer):
		_match_options_drawer.visible = expanded
	_refresh_match_options_toggle_label()
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)


func _refresh_match_options_toggle_label() -> void:
	if _match_options_toggle_btn == null or not is_instance_valid(_match_options_toggle_btn):
		return
	var arrow := "▾" if _match_options_expanded else "▸"
	var pace_tag := "Cozy" if GameConfig.match_pace == "explore" else ("Blitz" if GameConfig.match_pace == "blitz" else "Standard")
	var sky_tag := " • 🪂" if GameConfig.sky_drop_entry_enabled else ""
	if RealmModifierService.is_custom(GameConfig.active_realm_modifier):
		var rm_icon: String = String(RealmModifierService.get_modifier(GameConfig.active_realm_modifier).get("icon", "✨"))
		sky_tag += " • %s" % rm_icon
	_match_options_toggle_btn.text = GameConfig.tr_ui("match_options_fmt", "⚙️ Match Options (%s • %d Bots%s) %s") % [pace_tag, int(GameConfig.bot_count), sky_tag, arrow]
	if _mode_card_labels.has("br"):
		var br_sub: Label = (_mode_card_labels["br"] as Dictionary).get("sub") as Label
		if is_instance_valid(br_sub):
			br_sub.text = GameConfig.tr_ui("mode_br_sub_fmt", "Solo vs %d Bots") % int(GameConfig.bot_count)


func _sync_play_mode_ui() -> void:
	var active_mode := _get_active_play_mode()
	var is_explore := (active_mode == "explore")
	for mid in _mode_card_styles.keys():
		var is_sel: bool = (String(mid) == active_mode)
		var minfo: Dictionary = _mode_card_styles[mid]
		var msb: StyleBoxFlat = minfo["style"]
		var macc: Color = minfo["accent"]
		msb.border_color = GhibliUI.HONEY_GOLD if is_sel else macc.darkened(0.18)
		msb.set_border_width_all(3 if is_sel else 1)
		msb.bg_color = Color(0.99, 0.96, 0.88, 1.0) if is_sel else GhibliUI.PARCHMENT_CARD
	_sync_option_by_meta(_pace_opt, GameConfig.match_pace)
	_refresh_realm_modifier_ui()
	_sync_drop_zone_ui_controls()
	if _drop_zone_row != null and is_instance_valid(_drop_zone_row):
		_drop_zone_row.visible = true
	if _sky_drop_check != null and is_instance_valid(_sky_drop_check):
		_sky_drop_check.visible = true
	if _duo_bot_check != null and is_instance_valid(_duo_bot_check):
		_duo_bot_check.set_pressed_no_signal(GameConfig.solo_duo_partner)
		_duo_bot_check.visible = not is_explore
	if _bot_row != null and is_instance_valid(_bot_row):
		_bot_row.visible = not is_explore
	if _diff_row != null and is_instance_valid(_diff_row):
		_diff_row.visible = not is_explore
	if _partner_style_row != null and is_instance_valid(_partner_style_row):
		_partner_style_row.visible = (not is_explore) and GameConfig.solo_duo_partner
	if _cozy_info_card != null and is_instance_valid(_cozy_info_card):
		_cozy_info_card.visible = is_explore
	_refresh_match_options_toggle_label()
	if _cta_lbl != null and is_instance_valid(_cta_lbl):
		if is_explore:
			_cta_lbl.text = GameConfig.tr_ui("play_cta_explore", "🌿  เริ่มชมเกาะ (COZY TOUR)")
			if _cta_mat != null:
				_cta_mat.set_shader_parameter("rarity_color", GhibliUI.SAGE_EMERALD)
				_cta_mat.set_shader_parameter("bg_dark", Color(0.16, 0.44, 0.28, 0.96))
			if _cta_sb != null:
				_cta_sb.border_color = Color(0.56, 0.96, 0.72)
		elif active_mode == "duo_bot":
			_cta_lbl.text = GameConfig.tr_ui("play_cta_duo", "🤝  เริ่มเกม (DUO + BOT)")
			if _cta_mat != null:
				_cta_mat.set_shader_parameter("rarity_color", GhibliUI.SKY_CERULEAN)
				_cta_mat.set_shader_parameter("bg_dark", Color(0.16, 0.36, 0.56, 0.96))
			if _cta_sb != null:
				_cta_sb.border_color = Color(0.58, 0.88, 1.0)
		elif GameConfig.match_pace == "blitz":
			_cta_lbl.text = "⚡  PLAY BLITZ ROYALE" if GameConfig.ui_language == "en" else "⚡  เริ่มเกม (BLITZ ROYALE)"
			if _cta_mat != null:
				_cta_mat.set_shader_parameter("rarity_color", GhibliUI.HONEY_GOLD)
				_cta_mat.set_shader_parameter("bg_dark", Color(0.58, 0.34, 0.10, 0.96))
			if _cta_sb != null:
				_cta_sb.border_color = GhibliUI.BRASS_BRIGHT
		else:
			_cta_lbl.text = GameConfig.tr_ui("play_cta_solo", "⚔️  เริ่มเกม (BATTLE ROYALE)")
			if _cta_mat != null:
				_cta_mat.set_shader_parameter("rarity_color", GhibliUI.HONEY_GOLD)
				_cta_mat.set_shader_parameter("bg_dark", Color(0.56, 0.36, 0.10, 0.96))
			if _cta_sb != null:
				_cta_sb.border_color = GhibliUI.BRASS_BRIGHT


func toggle_quick_guide(play_sfx: bool = true) -> bool:
	if _onboarding_card == null:
		return false
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	_onboarding_card.visible = not _onboarding_card.visible
	if not _onboarding_card.visible:
		_guide_dismissed = true
	return _onboarding_card.visible


func _load_ui_icon(icon_name: String) -> Texture2D:
	return ResourceLoader.load(UI_ICON_DIR + icon_name + ".png") as Texture2D


func _make_section_header(txt: String) -> Label:
	var l := Label.new()
	l.text = txt
	l.add_theme_font_size_override("font_size", 16)
	l.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	return l


func _build_ui() -> void:
	# 1. Storybook Timber & Aged-Brass Top Navigation Bar (Responsive at 1280x720 & 1920x1080)
	var top_bar := PanelContainer.new()
	top_bar.name = "LobbyTopBar"
	top_bar.set_anchors_preset(Control.PRESET_TOP_WIDE)
	top_bar.offset_bottom = 62
	var top_sb := GhibliUI.make_slate_style(GhibliUI.TIMBER_DARK, GhibliUI.BRASS, 0, 0, 0, 18, 8)
	top_sb.border_width_bottom = 2
	top_bar.add_theme_stylebox_override("panel", top_sb)
	add_child(top_bar)

	var top_h := HBoxContainer.new()
	top_h.add_theme_constant_override("separation", 12)
	top_bar.add_child(top_h)

	var brand_h := HBoxContainer.new()
	brand_h.add_theme_constant_override("separation", 8)
	top_h.add_child(brand_h)
	var emblem := TextureRect.new()
	emblem.custom_minimum_size = Vector2(34, 34)
	emblem.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	emblem.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	emblem.texture = _load_ui_icon("item_forge_anvil")
	brand_h.add_child(emblem)
	var title := Label.new()
	title.text = "REALM CHICKEN ROYALE"
	title.add_theme_font_size_override("font_size", 20)
	title.add_theme_color_override("font_color", Color(1.0, 0.90, 0.56))
	GhibliUI.apply_ink_shadow(title, true, 3)
	brand_h.add_child(title)

	var nav_h := HBoxContainer.new()
	nav_h.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nav_h.alignment = BoxContainer.ALIGNMENT_CENTER
	nav_h.add_theme_constant_override("separation", 6)
	top_h.add_child(nav_h)

	for tpair in [
		["play", "⚔️ เล่นเกม"],
		["locker", "✨ แต่งตัว"],
		["lan", "🌐 LAN 2P"],
		["career", "🏆 สถิติ"],
		["settings", "⚙️ ตั้งค่า"]
	]:
		var tid: String = tpair[0]
		var tb := Button.new()
		tb.name = "TabBtn_%s" % tid
		tb.text = tpair[1]
		tb.custom_minimum_size = Vector2(88, 36)
		tb.add_theme_font_size_override("font_size", 13)
		tb.pressed.connect(func(): select_lobby_tab(tid, true))
		nav_h.add_child(tb)
		_tab_buttons[tid] = tb

	# Right Side of Top Bar: 15s Guide Button + Name Edit + Career Trophy Pill
	var right_h := HBoxContainer.new()
	right_h.add_theme_constant_override("separation", 6)
	top_h.add_child(right_h)

	_quick_guide_btn = Button.new()
	_quick_guide_btn.name = "QuickGuideToggleBtn"
	_quick_guide_btn.text = "? คู่มือ 15 วิ"
	_quick_guide_btn.tooltip_text = "เปิด/ปิดคู่มือการเล่นเบื้องต้น 15 วินาที"
	_quick_guide_btn.custom_minimum_size = Vector2(96, 34)
	_quick_guide_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_quick_guide_btn, "cerulean", 8, 8, 5)
	_quick_guide_btn.pressed.connect(func(): toggle_quick_guide(true))
	right_h.add_child(_quick_guide_btn)

	var name_title_vb := VBoxContainer.new()
	name_title_vb.name = "HeroNameTitleBox"
	name_title_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	name_title_vb.add_theme_constant_override("separation", 1)
	right_h.add_child(name_title_vb)

	_name_edit = LineEdit.new()
	_name_edit.text = GameConfig.player_name
	_name_edit.placeholder_text = GameConfig.tr_ui("name_placeholder", "ชื่อฮีโร่")
	_name_edit.custom_minimum_size = Vector2(184, 26)
	_name_edit.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_line_edit_style(_name_edit, true)
	_name_edit.text_changed.connect(func(txt: String):
		GameConfig.player_name = txt
		_push_selection_to_net()
	)
	name_title_vb.add_child(_name_edit)

	_lobby_title_lbl = Label.new()
	_lobby_title_lbl.name = "LobbyPrestigeTitleLabel"
	_lobby_title_lbl.text = GameConfig.get_selected_title_text()
	_lobby_title_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_lobby_title_lbl.clip_text = true
	_lobby_title_lbl.custom_minimum_size = Vector2(184, 16)
	_lobby_title_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_lobby_title_lbl.add_theme_font_size_override("font_size", 12)
	_lobby_title_lbl.add_theme_color_override("font_color", GameConfig.get_title_def(GameConfig.selected_title_id).get("color", Color(1.0, 0.90, 0.56)))
	GhibliUI.apply_ink_shadow(_lobby_title_lbl, true, 2)
	name_title_vb.add_child(_lobby_title_lbl)

	var career_pill := PanelContainer.new()
	career_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 2, 1, 10, 4))
	right_h.add_child(career_pill)
	_career_lbl = Label.new()
	_career_lbl.name = "CareerStatsLabel"
	_career_lbl.text = "Lv.%d • 🏆 %d/%d • ⚔️ %d" % [GameConfig.account_level, GameConfig.career_wins, GameConfig.career_matches, GameConfig.career_kills]
	_career_lbl.add_theme_font_size_override("font_size", 12)
	_career_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	GhibliUI.apply_ink_shadow(_career_lbl, true, 2)
	career_pill.add_child(_career_lbl)

	# 2. Left Floating Storybook Parchment Drawer (Anchored top-to-bottom for 1280x720 & 1920x1080)
	_left_panel = PanelContainer.new()
	_left_panel.anchor_left = 0.0
	_left_panel.anchor_top = 0.0
	_left_panel.anchor_right = 0.0
	_left_panel.anchor_bottom = 1.0
	_left_panel.offset_left = 18
	_left_panel.offset_top = 74
	_left_panel.offset_right = 464
	_left_panel.offset_bottom = -18
	_left_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 14, 16, 10, GhibliUI.PARCHMENT_BG, 3))
	add_child(_left_panel)

	var scroll := ScrollContainer.new()
	scroll.name = "LeftDrawerScroll"
	scroll.follow_focus = true
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_left_panel.add_child(scroll)

	var drawer_vb := VBoxContainer.new()
	drawer_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	drawer_vb.add_theme_constant_override("separation", 10)
	scroll.add_child(drawer_vb)

	# === TAB 1: PLAY ===
	var tab_play := VBoxContainer.new()
	tab_play.name = "TabPlay"
	tab_play.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_play.add_theme_constant_override("separation", 6)
	drawer_vb.add_child(tab_play)
	_tab_panels["play"] = tab_play

	var mode_hdr := _make_section_header(GameConfig.tr_ui("play_mode_hdr"))
	_i18n_ctrls["play_mode_hdr"] = mode_hdr
	tab_play.add_child(mode_hdr)

	var mode_row := HBoxContainer.new()
	mode_row.name = "LobbyModeCardsRow"
	mode_row.add_theme_constant_override("separation", 6)
	tab_play.add_child(mode_row)
	for mspec in [
		{"id": "br", "title": GameConfig.tr_ui("mode_br_title"), "sub": GameConfig.tr_ui("mode_br_sub_fmt", "Solo vs %d Bots") % int(GameConfig.bot_count), "accent": GhibliUI.HONEY_GOLD},
		{"id": "duo_bot", "title": GameConfig.tr_ui("mode_duo_title"), "sub": GameConfig.tr_ui("mode_duo_sub"), "accent": GhibliUI.SKY_CERULEAN},
		{"id": "explore", "title": GameConfig.tr_ui("mode_explore_title"), "sub": GameConfig.tr_ui("mode_explore_sub"), "accent": GhibliUI.SAGE_EMERALD}
	]:
		var mid: String = String(mspec["id"])
		var macc: Color = mspec["accent"]
		var mcard := PanelContainer.new()
		mcard.name = "ModeCard_%s" % mid
		mcard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		mcard.custom_minimum_size = Vector2(0, 56)
		var msb := GhibliUI.make_parchment_style(macc, 9, 7, 6, GhibliUI.PARCHMENT_CARD, 2)
		mcard.add_theme_stylebox_override("panel", msb)
		mode_row.add_child(mcard)

		var mwrap := Control.new()
		mwrap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		mwrap.size_flags_vertical = Control.SIZE_EXPAND_FILL
		mcard.add_child(mwrap)

		var mvb := VBoxContainer.new()
		mvb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mvb.alignment = BoxContainer.ALIGNMENT_CENTER
		mvb.add_theme_constant_override("separation", 2)
		mvb.mouse_filter = Control.MOUSE_FILTER_IGNORE
		mwrap.add_child(mvb)
		var mt := Label.new()
		mt.text = String(mspec["title"])
		mt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		mt.clip_text = true
		mt.add_theme_font_size_override("font_size", 12)
		mt.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		mvb.add_child(mt)
		var msub := Label.new()
		msub.text = String(mspec["sub"])
		msub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		msub.clip_text = true
		msub.add_theme_font_size_override("font_size", 12)
		msub.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		mvb.add_child(msub)
		_mode_card_labels[mid] = {"title": mt, "sub": msub}

		var mbtn := Button.new()
		mbtn.name = "ModeBtn_%s" % mid
		mbtn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		mbtn.flat = true
		mbtn.pressed.connect(func(): select_play_mode(mid, true))
		mwrap.add_child(mbtn)
		_mode_buttons[mid] = mbtn
		_mode_card_styles[mid] = {"style": msb, "accent": macc}

	_solo_rival_duel_btn = Button.new()
	_solo_rival_duel_btn.name = "SoloRivalDuelBtn"
	_solo_rival_duel_btn.text = GameConfig.tr_ui("duel_1v1_btn")
	_solo_rival_duel_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_solo_rival_duel_btn.clip_text = true
	_solo_rival_duel_btn.custom_minimum_size = Vector2(0, 32)
	_solo_rival_duel_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_solo_rival_duel_btn, "terracotta", 8, 10, 5)
	_solo_rival_duel_btn.pressed.connect(_on_solo_rival_duel_clicked)
	tab_play.add_child(_solo_rival_duel_btn)

	var cls_hdr := _make_section_header(GameConfig.tr_ui("choose_class_hdr"))
	_i18n_ctrls["choose_class_hdr"] = cls_hdr
	tab_play.add_child(cls_hdr)

	var cls_grid := GridContainer.new()
	cls_grid.columns = 2
	cls_grid.add_theme_constant_override("h_separation", 8)
	cls_grid.add_theme_constant_override("v_separation", 6)
	tab_play.add_child(cls_grid)

	for cid in ["warrior", "mage", "assassin", "hunter"]:
		var cdef: Dictionary = GameConfig.CLASSES[cid]
		var acc: Color = cdef["color"]

		var card := Control.new()
		card.custom_minimum_size = Vector2(194, 80)
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cls_grid.add_child(card)

		var bg := ColorRect.new()
		bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var bmat := ShaderMaterial.new()
		bmat.shader = ITEM_CARD_SHADER
		bmat.set_shader_parameter("rarity_color", acc)
		bmat.set_shader_parameter("bg_dark", GhibliUI.PARCHMENT_CARD)
		bmat.set_shader_parameter("shimmer_strength", 0.14)
		bg.material = bmat
		card.add_child(bg)

		var rim := PanelContainer.new()
		rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		var rsb := StyleBoxFlat.new()
		rsb.bg_color = Color(0.0, 0.0, 0.0, 0.0)
		rsb.border_color = acc
		rsb.set_border_width_all(1)
		rsb.set_corner_radius_all(9)
		rsb.content_margin_left = 7
		rsb.content_margin_right = 7
		rsb.content_margin_top = 5
		rsb.content_margin_bottom = 5
		rim.add_theme_stylebox_override("panel", rsb)
		card.add_child(rim)

		var ch := HBoxContainer.new()
		ch.add_theme_constant_override("separation", 7)
		rim.add_child(ch)

		var ic_wrap := PanelContainer.new()
		ic_wrap.custom_minimum_size = Vector2(50, 50)
		ic_wrap.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ic_wrap.clip_children = CanvasItem.CLIP_CHILDREN_AND_DRAW
		var isb := GhibliUI.make_parchment_style(acc, 8, 2, 2, GhibliUI.VELLUM_ALT, 2)
		ic_wrap.add_theme_stylebox_override("panel", isb)
		ch.add_child(ic_wrap)

		var ic := TextureRect.new()
		ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		ic.texture = _load_ui_icon("weapon_%s" % cid)
		ic_wrap.add_child(ic)

		var info := VBoxContainer.new()
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		info.alignment = BoxContainer.ALIGNMENT_CENTER
		info.add_theme_constant_override("separation", 2)
		ch.add_child(info)
		var cname := Label.new()
		cname.text = String(cdef["title"])
		cname.add_theme_font_size_override("font_size", 15)
		cname.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		info.add_child(cname)
		var csub := Label.new()
		csub.text = GameConfig.tr_ui("class_%s_sub" % cid, String(cdef["subtitle"]))
		csub.clip_text = false
		csub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		csub.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		csub.add_theme_font_size_override("font_size", 12)
		csub.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		info.add_child(csub)
		_class_sub_labels[cid] = csub

		var btn := Button.new()
		btn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		btn.flat = true
		btn.mouse_entered.connect(func(): bmat.set_shader_parameter("hover_boost", 0.8))
		btn.mouse_exited.connect(func(): bmat.set_shader_parameter("hover_boost", 0.0))
		btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click", -6.0)
			GameConfig.selected_class = cid
			_push_selection_to_net()
			_refresh_class_preview()
		)
		card.add_child(btn)
		_class_buttons[cid] = btn
		_class_card_styles[cid] = {"rim": rsb, "mat": bmat}

	var desc_card := PanelContainer.new()
	desc_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 10, 12, 10, GhibliUI.VELLUM_ALT, 1))
	tab_play.add_child(desc_card)
	_class_desc_lbl = Label.new()
	_class_desc_lbl.name = "ClassDescriptionLabel"
	_class_desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_class_desc_lbl.add_theme_font_size_override("font_size", 12)
	_class_desc_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	desc_card.add_child(_class_desc_lbl)

	_cozy_info_card = PanelContainer.new()
	_cozy_info_card.name = "CozyTourInfoCard"
	_cozy_info_card.visible = (GameConfig.match_pace == "explore")
	_cozy_info_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.SAGE_EMERALD, 8, 10, 8, Color(0.91, 0.96, 0.90, 1.0), 2))
	tab_play.add_child(_cozy_info_card)
	var cozy_lbl := Label.new()
	_cozy_info_lbl = cozy_lbl
	cozy_lbl.text = GameConfig.tr_ui("cozy_info_banner")
	cozy_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cozy_lbl.add_theme_font_size_override("font_size", 12)
	cozy_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_cozy_info_card.add_child(cozy_lbl)

	# Round 76 + Round 112: Collapsible ⚙️ Match Options Drawer + 1-Click 🎲 Surprise Realm Button!
	var match_opts_row := HBoxContainer.new()
	match_opts_row.name = "MatchOptionsActionRow"
	match_opts_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	match_opts_row.add_theme_constant_override("separation", 6)
	tab_play.add_child(match_opts_row)

	_match_options_toggle_btn = Button.new()
	_match_options_toggle_btn.name = "MatchOptionsToggleBtn"
	_match_options_toggle_btn.text = "⚙️ Match Options ▸"
	_match_options_toggle_btn.custom_minimum_size = Vector2(0, 32)
	_match_options_toggle_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_match_options_toggle_btn.clip_text = true
	_match_options_toggle_btn.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_match_options_toggle_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_match_options_toggle_btn, "parchment", 8, 10, 6)
	_match_options_toggle_btn.pressed.connect(func(): set_match_options_expanded(not _match_options_expanded, true))
	match_opts_row.add_child(_match_options_toggle_btn)

	_surprise_realm_btn = Button.new()
	_surprise_realm_btn.name = "SurpriseRealmBtn"
	_surprise_realm_btn.text = GameConfig.tr_keyed("🎲 Surprise", "🎲 สุ่มโลก")
	_surprise_realm_btn.tooltip_text = GameConfig.tr_keyed("Roll a random Class, Realm Rule, Time of Day & Drop Zone", "สุ่มอาชีพ กฎพิเศษ ช่วงเวลา และจุดกระโดดในคลิกเดียว")
	_surprise_realm_btn.custom_minimum_size = Vector2(118, 32)
	_surprise_realm_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_surprise_realm_btn, "cerulean", 8, 10, 6)
	_surprise_realm_btn.pressed.connect(func(): apply_surprise_realm(-1, true))
	match_opts_row.add_child(_surprise_realm_btn)

	_surprise_realm_banner = PanelContainer.new()
	_surprise_realm_banner.name = "SurpriseRealmBanner"
	_surprise_realm_banner.visible = false
	_surprise_realm_banner.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_surprise_realm_banner.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 8, 10, 6, Color(0.99, 0.96, 0.86, 1.0), 2))
	tab_play.add_child(_surprise_realm_banner)
	_surprise_realm_lbl = Label.new()
	_surprise_realm_lbl.name = "SurpriseRealmSummaryLabel"
	_surprise_realm_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_surprise_realm_lbl.add_theme_font_size_override("font_size", 12)
	_surprise_realm_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_surprise_realm_banner.add_child(_surprise_realm_lbl)

	_match_options_card = PanelContainer.new()
	_match_options_card.name = "MatchOptionsDrawerCard"
	_match_options_card.visible = false
	_match_options_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_match_options_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 9, 10, 6, GhibliUI.PARCHMENT_CARD, 1))
	tab_play.add_child(_match_options_card)

	_match_options_drawer = VBoxContainer.new()
	_match_options_drawer.name = "MatchOptionsDrawer"
	_match_options_drawer.visible = false
	_match_options_drawer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_match_options_drawer.add_theme_constant_override("separation", 6)
	_match_options_card.add_child(_match_options_drawer)

	# Drop Zone & Sky-Drop at top of MatchOptionsDrawer (instant access on expand, zero 720p scroll cutoff!)
	_drop_zone_row = HBoxContainer.new()
	_drop_zone_row.name = "DropZoneRow"
	_drop_zone_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_drop_zone_row.add_theme_constant_override("separation", 8)
	_match_options_drawer.add_child(_drop_zone_row)
	var dz_lbl := Label.new()
	dz_lbl.text = GameConfig.tr_ui("drop_zone_lbl")
	_i18n_ctrls["drop_zone_lbl"] = dz_lbl
	dz_lbl.custom_minimum_size = Vector2(114, 0)
	dz_lbl.add_theme_font_size_override("font_size", 13)
	dz_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_drop_zone_row.add_child(dz_lbl)
	_drop_zone_opt = OptionButton.new()
	_drop_zone_opt.name = "LobbyDropZoneOpt"
	_drop_zone_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_drop_zone_opt.custom_minimum_size = Vector2(0, 32)
	_drop_zone_opt.fit_to_longest_item = false
	_drop_zone_opt.clip_text = true
	_drop_zone_opt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_drop_zone_opt.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_option_style(_drop_zone_opt, false)
	var dz_presets: Array = GameConfig.DROP_ZONE_PRESETS if "DROP_ZONE_PRESETS" in GameConfig else [
		{"id": "random", "title": "🎲 สุ่มตามดวง (Random)", "pos2": Vector2.ZERO}
	]
	var cur_dz := String(GameConfig.preferred_drop_zone) if "preferred_drop_zone" in GameConfig else "random"
	var sel_dz := 0
	for dzi in range(dz_presets.size()):
		var dz_entry: Dictionary = dz_presets[dzi]
		var dz_id := String(dz_entry.get("id", "random"))
		_drop_zone_opt.add_item(GameConfig.get_localized_preset_label("drop_zone", dz_id))
		_drop_zone_opt.set_item_metadata(dzi, dz_id)
		if dz_id == cur_dz:
			sel_dz = dzi
	if _drop_zone_opt.item_count > 0:
		_drop_zone_opt.select(sel_dz)
	_drop_zone_opt.item_selected.connect(func(idx: int):
		AudioManager.play_sfx("ui_click", -6.0)
		var chosen_dz := String(_drop_zone_opt.get_item_metadata(idx))
		if GameConfig.has_method("set_preferred_drop_zone"):
			GameConfig.set_preferred_drop_zone(chosen_dz, true)
	)
	_drop_zone_row.add_child(_drop_zone_opt)

	_sky_drop_check = CheckButton.new()
	_sky_drop_check.name = "LobbySkyDropCheck"
	_sky_drop_check.text = "🪂 ร่อนลงจากฟ้า (Sky-Drop)"
	_sky_drop_check.button_pressed = bool(GameConfig.sky_drop_entry_enabled) if "sky_drop_entry_enabled" in GameConfig else false
	_sky_drop_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_sky_drop_check.custom_minimum_size = Vector2(0, 30)
	_sky_drop_check.clip_text = true
	_sky_drop_check.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_check_style(_sky_drop_check, false)
	_sky_drop_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("ui_click", -6.0)
		if GameConfig.has_method("set_sky_drop_entry_enabled"):
			GameConfig.set_sky_drop_entry_enabled(on, true)
		_refresh_match_options_toggle_label()
	)
	_match_options_drawer.add_child(_sky_drop_check)

	# Atmosphere & Pace
	var tod_row := HBoxContainer.new()
	tod_row.add_theme_constant_override("separation", 8)
	_match_options_drawer.add_child(tod_row)
	var tod_lbl := Label.new()
	tod_lbl.text = GameConfig.tr_ui("atmosphere_lbl")
	_i18n_ctrls["atmosphere_lbl"] = tod_lbl
	tod_lbl.custom_minimum_size = Vector2(88, 0)
	tod_lbl.add_theme_font_size_override("font_size", 13)
	tod_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	tod_row.add_child(tod_lbl)
	_tod_opt = OptionButton.new()
	_tod_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_tod_opt.custom_minimum_size = Vector2(0, 34)
	_tod_opt.fit_to_longest_item = false
	_tod_opt.clip_text = true
	_tod_opt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_tod_opt.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_option_style(_tod_opt, false)
	var sel_tod := 0
	for i in range(GameConfig.TIME_OF_DAY_PRESETS.size()):
		var tinfo: Dictionary = GameConfig.TIME_OF_DAY_PRESETS[i]
		var tid_p := String(tinfo["id"])
		_tod_opt.add_item(GameConfig.get_localized_preset_label("tod", tid_p))
		_tod_opt.set_item_metadata(i, tid_p)
		if tid_p == GameConfig.time_of_day:
			sel_tod = i
	_tod_opt.select(sel_tod)
	_tod_opt.item_selected.connect(func(idx: int):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.time_of_day = String(_tod_opt.get_item_metadata(idx))
		GameConfig.save_settings()
	)
	tod_row.add_child(_tod_opt)

	_pace_row = HBoxContainer.new()
	_pace_row.add_theme_constant_override("separation", 8)
	_match_options_drawer.add_child(_pace_row)
	var pace_lbl := Label.new()
	pace_lbl.text = GameConfig.tr_ui("pace_lbl")
	_i18n_ctrls["pace_lbl"] = pace_lbl
	pace_lbl.custom_minimum_size = Vector2(114, 0)
	pace_lbl.add_theme_font_size_override("font_size", 13)
	pace_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_pace_row.add_child(pace_lbl)
	_pace_opt = OptionButton.new()
	_pace_opt.name = "MatchPaceOption"
	_pace_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pace_opt.custom_minimum_size = Vector2(0, 34)
	_pace_opt.fit_to_longest_item = false
	_pace_opt.clip_text = true
	_pace_opt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_pace_opt.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_option_style(_pace_opt, false)
	var sel_pace := 0
	for pi in range(GameConfig.MATCH_PACE_PRESETS.size()):
		var pinfo: Dictionary = GameConfig.MATCH_PACE_PRESETS[pi]
		var pid_p := String(pinfo["id"])
		_pace_opt.add_item(GameConfig.get_localized_preset_label("pace", pid_p))
		_pace_opt.set_item_metadata(pi, pid_p)
		if pid_p == GameConfig.match_pace:
			sel_pace = pi
	_pace_opt.select(sel_pace)
	_pace_opt.item_selected.connect(func(idx: int):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.match_pace = String(_pace_opt.get_item_metadata(idx))
		if GameConfig.match_pace == "explore":
			GameConfig.solo_duo_partner = false
		GameConfig.save_settings()
		_sync_play_mode_ui()
	)
	_pace_row.add_child(_pace_opt)

	_realm_mod_row = HBoxContainer.new()
	_realm_mod_row.name = "RealmModifierRow"
	_realm_mod_row.add_theme_constant_override("separation", 8)
	_match_options_drawer.add_child(_realm_mod_row)
	_realm_mod_lbl = Label.new()
	_realm_mod_lbl.name = "RealmModifierLabel"
	_realm_mod_lbl.text = GameConfig.tr_keyed("✨ Rules:", "✨ กฎพิเศษ:")
	_realm_mod_lbl.custom_minimum_size = Vector2(114, 0)
	_realm_mod_lbl.add_theme_font_size_override("font_size", 13)
	_realm_mod_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_realm_mod_row.add_child(_realm_mod_lbl)
	_realm_mod_opt = OptionButton.new()
	_realm_mod_opt.name = "RealmModifierOption"
	_realm_mod_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_realm_mod_opt.custom_minimum_size = Vector2(0, 34)
	_realm_mod_opt.fit_to_longest_item = false
	_realm_mod_opt.clip_text = true
	_realm_mod_opt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_realm_mod_opt.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_option_style(_realm_mod_opt, false)
	var mod_ids := RealmModifierService.get_all_ids()
	var is_en_rm := (GameConfig.ui_language == "en")
	for mi in range(mod_ids.size()):
		var mid_s := mod_ids[mi]
		_realm_mod_opt.add_item(RealmModifierService.get_localized_name(mid_s, is_en_rm))
		_realm_mod_opt.set_item_metadata(mi, mid_s)
	_realm_mod_opt.item_selected.connect(func(idx: int):
		AudioManager.play_sfx("modifier_select_chime", -5.5)
		var picked_m := String(_realm_mod_opt.get_item_metadata(idx))
		GameConfig.set_realm_modifier(picked_m, true)
		_refresh_realm_modifier_ui()
		NetworkManager.broadcast_lobby_settings()
		_refresh_match_options_toggle_label()
	)
	_realm_mod_row.add_child(_realm_mod_opt)
	_realm_mod_desc_lbl = Label.new()
	_realm_mod_desc_lbl.name = "RealmModifierDescLabel"
	_realm_mod_desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_realm_mod_desc_lbl.add_theme_font_size_override("font_size", 12)
	_realm_mod_desc_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	_match_options_drawer.add_child(_realm_mod_desc_lbl)
	_refresh_realm_modifier_ui()

	_bot_row = HBoxContainer.new()
	_bot_row.name = "BotCountRow"
	_bot_row.add_theme_constant_override("separation", 8)
	_match_options_drawer.add_child(_bot_row)
	var bot_l := Label.new()
	bot_l.text = GameConfig.tr_ui("bots_lbl")
	_i18n_ctrls["bots_lbl"] = bot_l
	bot_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bot_l.add_theme_font_size_override("font_size", 13)
	bot_l.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_bot_row.add_child(bot_l)
	_bot_spin = SpinBox.new()
	_bot_spin.min_value = 0
	_bot_spin.max_value = 24
	_bot_spin.value = GameConfig.bot_count
	_bot_spin.custom_minimum_size = Vector2(104, 34)
	GhibliUI.apply_spinbox_style(_bot_spin, false)
	_bot_spin.value_changed.connect(func(v: float):
		GameConfig.bot_count = int(v)
		_refresh_match_options_toggle_label()
	)
	_bot_row.add_child(_bot_spin)

	_diff_row = HBoxContainer.new()
	_diff_row.name = "BotDifficultyRow"
	_diff_row.add_theme_constant_override("separation", 8)
	_match_options_drawer.add_child(_diff_row)
	var diff_l := Label.new()
	diff_l.text = GameConfig.tr_ui("bot_diff_lbl")
	_i18n_ctrls["bot_diff_lbl"] = diff_l
	diff_l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	diff_l.add_theme_font_size_override("font_size", 13)
	diff_l.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_diff_row.add_child(diff_l)
	_bot_diff_opt = OptionButton.new()
	_bot_diff_opt.name = "BotDifficultyOption"
	_bot_diff_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bot_diff_opt.custom_minimum_size = Vector2(0, 34)
	_bot_diff_opt.fit_to_longest_item = false
	_bot_diff_opt.clip_text = true
	_bot_diff_opt.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_option_style(_bot_diff_opt, false)
	var diff_keys := ["chill", "normal", "veteran"]
	var sel_diff := 1
	for di in range(diff_keys.size()):
		var dk: String = String(diff_keys[di])
		_bot_diff_opt.add_item(GameConfig.get_localized_preset_label("difficulty", dk))
		_bot_diff_opt.set_item_metadata(di, dk)
		if dk == GameConfig.bot_difficulty:
			sel_diff = di
	_bot_diff_opt.select(sel_diff)
	_bot_diff_opt.item_selected.connect(func(idx: int):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.bot_difficulty = String(_bot_diff_opt.get_item_metadata(idx))
		GameConfig.save_settings()
	)
	_diff_row.add_child(_bot_diff_opt)

	_duo_bot_check = CheckButton.new()
	_duo_bot_check.name = "SoloDuoPartnerCheck"
	_duo_bot_check.text = "🤝 เปิดบอทคู่หู (Duo Bot Partner)"
	_duo_bot_check.button_pressed = GameConfig.solo_duo_partner
	_duo_bot_check.custom_minimum_size = Vector2(0, 32)
	_duo_bot_check.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_check_style(_duo_bot_check, false)
	_duo_bot_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.solo_duo_partner = on
		if on and GameConfig.match_pace == "explore":
			GameConfig.match_pace = "standard"
		GameConfig.save_settings()
		_sync_play_mode_ui()
	)
	_match_options_drawer.add_child(_duo_bot_check)

	_partner_style_row = HBoxContainer.new()
	_partner_style_row.name = "PartnerStyleRow"
	_partner_style_row.visible = GameConfig.solo_duo_partner
	_partner_style_row.add_theme_constant_override("separation", 6)
	_match_options_drawer.add_child(_partner_style_row)
	var psl := Label.new()
	psl.text = GameConfig.tr_ui("partner_lbl")
	_i18n_ctrls["partner_lbl"] = psl
	psl.add_theme_font_size_override("font_size", 12)
	psl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_partner_style_row.add_child(psl)
	_partner_skin_opt = OptionButton.new()
	_partner_skin_opt.name = "PartnerSkinOption"
	_partner_skin_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_partner_skin_opt.custom_minimum_size = Vector2(0, 32)
	_partner_skin_opt.fit_to_longest_item = false
	_partner_skin_opt.clip_text = true
	_partner_skin_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_partner_skin_opt, false)
	var psk_keys := GameConfig.SKINS.keys()
	var sel_ps := 0
	for i in range(psk_keys.size()):
		var skid: String = String(psk_keys[i])
		_partner_skin_opt.add_item(String(GameConfig.SKINS[skid]["title"]))
		_partner_skin_opt.set_item_metadata(i, skid)
		if skid == GameConfig.selected_partner_skin:
			sel_ps = i
	_partner_skin_opt.select(sel_ps)
	_partner_skin_opt.item_selected.connect(func(idx: int):
		GameConfig.selected_partner_skin = String(_partner_skin_opt.get_item_metadata(idx))
		GameConfig.save_settings()
	)
	_partner_style_row.add_child(_partner_skin_opt)

	_partner_mount_opt = OptionButton.new()
	_partner_mount_opt.name = "PartnerMountOption"
	_partner_mount_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_partner_mount_opt.custom_minimum_size = Vector2(0, 32)
	_partner_mount_opt.fit_to_longest_item = false
	_partner_mount_opt.clip_text = true
	_partner_mount_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_partner_mount_opt, false)
	var pm_keys := GameConfig.MOUNT_SKINS.keys()
	var sel_pm := 0
	for i in range(pm_keys.size()):
		var pmid: String = String(pm_keys[i])
		_partner_mount_opt.add_item(_short_locker_title(String(GameConfig.MOUNT_SKINS[pmid]["title"]), pmid))
		_partner_mount_opt.set_item_metadata(i, pmid)
		if pmid == GameConfig.selected_partner_mount:
			sel_pm = i
	_partner_mount_opt.select(sel_pm)
	_partner_mount_opt.item_selected.connect(func(idx: int):
		GameConfig.selected_partner_mount = String(_partner_mount_opt.get_item_metadata(idx))
		GameConfig.save_settings()
	)
	_partner_style_row.add_child(_partner_mount_opt)

	# Stage Quick Action Row
	var prev_row := HBoxContainer.new()
	prev_row.add_theme_constant_override("separation", 6)
	tab_play.add_child(prev_row)
	var atk_prev_btn := Button.new()
	_stage_atk_btn = atk_prev_btn
	atk_prev_btn.text = GameConfig.tr_ui("stage_attack_btn")
	atk_prev_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	atk_prev_btn.custom_minimum_size = Vector2(0, 36)
	atk_prev_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(atk_prev_btn, "parchment", 8, 8, 6)
	atk_prev_btn.pressed.connect(trigger_preview_attack)
	prev_row.add_child(atk_prev_btn)

	_chicken_focus_btn = Button.new()
	_chicken_focus_btn.text = GameConfig.tr_ui("stage_chicken_btn")
	_chicken_focus_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_chicken_focus_btn.custom_minimum_size = Vector2(0, 36)
	_chicken_focus_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_chicken_focus_btn, "cerulean", 8, 8, 6)
	_chicken_focus_btn.pressed.connect(toggle_chicken_focus)
	prev_row.add_child(_chicken_focus_btn)

	var rand_btn := Button.new()
	_stage_rand_btn = rand_btn
	rand_btn.name = "RandomizeHeroBtn"
	rand_btn.text = GameConfig.tr_ui("stage_random_btn")
	rand_btn.custom_minimum_size = Vector2(96, 36)
	rand_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(rand_btn, "sage", 8, 8, 6)
	rand_btn.pressed.connect(randomize_hero_look)
	prev_row.add_child(rand_btn)

	var quick_lock := Button.new()
	_quick_locker_btn = quick_lock
	quick_lock.text = GameConfig.tr_ui("open_locker_btn")
	quick_lock.custom_minimum_size = Vector2(0, 38)
	quick_lock.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(quick_lock, "slate", 8, 12, 6)
	quick_lock.pressed.connect(func(): select_lobby_tab("locker", true))
	tab_play.add_child(quick_lock)

	# === TAB 2: AAA STUDIO LOCKER (Category Sub-Tabs, 3D Visual Portrait Grid, Search, Favorites, Hover Preview & Presets) ===
	var tab_locker := VBoxContainer.new()
	tab_locker.name = "TabLocker"
	tab_locker.visible = false
	tab_locker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_locker.add_theme_constant_override("separation", 4)
	drawer_vb.add_child(tab_locker)
	_tab_panels["locker"] = tab_locker

	# Hidden backwards-compatible OptionButtons container (keeps Career/Save/Net/Tests 100% synced)
	var compat_holder := VBoxContainer.new()
	compat_holder.name = "LockerCompatOptions"
	compat_holder.visible = false
	tab_locker.add_child(compat_holder)

	var lk_hdr_row := HBoxContainer.new()
	lk_hdr_row.add_theme_constant_override("separation", 8)
	tab_locker.add_child(lk_hdr_row)
	var lk_title := _make_section_header(GameConfig.tr_ui("locker_hdr"))
	_i18n_ctrls["locker_hdr"] = lk_title
	lk_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lk_hdr_row.add_child(lk_title)
	var cnt_pill := PanelContainer.new()
	cnt_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 2, 1, 8, 3))
	lk_hdr_row.add_child(cnt_pill)
	_locker_count_lbl = Label.new()
	_locker_count_lbl.name = "LockerCountLabel"
	_locker_count_lbl.text = "16 ชิ้น"
	_locker_count_lbl.add_theme_font_size_override("font_size", 12)
	_locker_count_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.58))
	cnt_pill.add_child(_locker_count_lbl)

	# Promoted 8 Named Loadout Presets Bar directly in Locker Header (Save / Load / Rename!)
	var hdr_preset_panel := PanelContainer.new()
	hdr_preset_panel.name = "LockerHeaderPresetsPanel"
	hdr_preset_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 9, 8, 4, GhibliUI.VELLUM_ALT, 1))
	tab_locker.add_child(hdr_preset_panel)
	var hp_vb := VBoxContainer.new()
	hp_vb.add_theme_constant_override("separation", 3)
	hdr_preset_panel.add_child(hp_vb)

	var hp_row1 := HBoxContainer.new()
	hp_row1.add_theme_constant_override("separation", 5)
	hp_vb.add_child(hp_row1)
	var hp_lbl := Label.new()
	hp_lbl.text = GameConfig.tr_ui("locker_presets_lbl")
	_i18n_ctrls["locker_presets_lbl"] = hp_lbl
	hp_lbl.add_theme_font_size_override("font_size", 12)
	hp_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	hp_row1.add_child(hp_lbl)
	_header_preset_opt = OptionButton.new()
	_header_preset_opt.name = "LockerHeaderPresetOption"
	_header_preset_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_header_preset_opt.custom_minimum_size = Vector2(0, 25)
	_header_preset_opt.fit_to_longest_item = false
	_header_preset_opt.clip_text = true
	_header_preset_opt.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_header_preset_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_header_preset_opt, false)
	_header_preset_opt.item_selected.connect(func(_idx: int): _sync_header_preset_controls())
	hp_row1.add_child(_header_preset_opt)

	var hp_save := Button.new()
	_hdr_preset_save_btn = hp_save
	hp_save.name = "LockerHeaderPresetSaveBtn"
	hp_save.text = GameConfig.tr_ui("locker_save_btn")
	hp_save.custom_minimum_size = Vector2(68, 25)
	hp_save.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(hp_save, "sage", 6, 6, 3)
	hp_save.pressed.connect(func():
		var idx: int = maxi(0, _header_preset_opt.selected) if _header_preset_opt != null else 0
		var custom_nm: String = _header_preset_rename_edit.text.strip_edges() if _header_preset_rename_edit != null else ""
		AudioManager.play_sfx("ui_click", -5.0)
		GameConfig.save_wardrobe_preset(idx, custom_nm, true)
		_rebuild_wardrobe_presets()
		if _locker_inspector_lbl != null:
			var saved_n: String = String(GameConfig.wardrobe_presets[idx].get("name", "Preset"))
			_locker_inspector_lbl.text = GameConfig.tr_keyed("💾 Saved Slot %d: %s!", "💾 บันทึกลุคช่อง %d: %s เรียบร้อย!") % [idx + 1, saved_n]
	)
	hp_row1.add_child(hp_save)

	_header_preset_load_btn = Button.new()
	_header_preset_load_btn.name = "LockerHeaderPresetLoadBtn"
	_header_preset_load_btn.text = "✨ ใส่"
	_header_preset_load_btn.custom_minimum_size = Vector2(54, 25)
	_header_preset_load_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_header_preset_load_btn, "primary_gold", 6, 6, 3)
	_header_preset_load_btn.pressed.connect(func():
		var idx: int = maxi(0, _header_preset_opt.selected) if _header_preset_opt != null else 0
		apply_wardrobe_preset_ui(idx)
	)
	hp_row1.add_child(_header_preset_load_btn)

	var hp_row2 := HBoxContainer.new()
	hp_row2.add_theme_constant_override("separation", 5)
	hp_vb.add_child(hp_row2)
	_header_preset_rename_edit = LineEdit.new()
	_header_preset_rename_edit.name = "LockerHeaderPresetRenameEdit"
	_header_preset_rename_edit.placeholder_text = "ตั้งชื่อลุค (เช่น นักบินสายลม)..."
	_header_preset_rename_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_header_preset_rename_edit.custom_minimum_size = Vector2(0, 24)
	_header_preset_rename_edit.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_line_edit_style(_header_preset_rename_edit, false)
	hp_row2.add_child(_header_preset_rename_edit)

	var hp_ren := Button.new()
	_hdr_preset_ren_btn = hp_ren
	hp_ren.name = "LockerHeaderPresetRenameBtn"
	hp_ren.text = GameConfig.tr_ui("locker_rename_btn")
	hp_ren.custom_minimum_size = Vector2(88, 24)
	hp_ren.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(hp_ren, "parchment", 6, 6, 2)
	hp_ren.pressed.connect(func():
		var idx: int = maxi(0, _header_preset_opt.selected) if _header_preset_opt != null else 0
		var new_nm: String = _header_preset_rename_edit.text.strip_edges() if _header_preset_rename_edit != null else ""
		if new_nm.is_empty():
			return
		AudioManager.play_sfx("ui_click", -5.0)
		if GameConfig.rename_wardrobe_preset(idx, new_nm, true):
			_rebuild_wardrobe_presets()
			if _locker_inspector_lbl != null:
				_locker_inspector_lbl.text = GameConfig.tr_keyed("✏️ Renamed Slot %d to \"%s\"!", "✏️ ตั้งชื่อลุคช่อง %d เป็น \"%s\" แล้ว!") % [idx + 1, new_nm]
		else:
			GameConfig.save_wardrobe_preset(idx, new_nm, true)
			_rebuild_wardrobe_presets()
	)
	hp_row2.add_child(hp_ren)

	# Prominent 1-Click Curated Ghibli Theme Sets Sub-Tab Banner Button
	_locker_themes_btn = Button.new()
	_locker_themes_btn.name = "LockerThemeSetsBtn"
	_locker_themes_btn.text = "🎬 เซตธีม Ghibli (%d เซต) — แต่งครบทั้งตัว + ไก่ + ม้าในคลิกเดียว!" % GameConfig.GHIBLI_THEME_SETS.size()
	_locker_themes_btn.custom_minimum_size = Vector2(0, 28)
	_locker_themes_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_locker_themes_btn, "cerulean", 8, 10, 3)
	_locker_themes_btn.pressed.connect(func(): select_locker_category("themes", true))
	tab_locker.add_child(_locker_themes_btn)

	# 8 Category Sub-Tabs in a symmetrical 4x2 grid (crisp at 1280x720 & 1920x1080)
	var cat_box := VBoxContainer.new()
	cat_box.name = "LockerCategoryTabs"
	cat_box.add_theme_constant_override("separation", 3)
	tab_locker.add_child(cat_box)
	var cat_row1 := HBoxContainer.new()
	cat_row1.add_theme_constant_override("separation", 5)
	cat_box.add_child(cat_row1)
	var cat_row2 := HBoxContainer.new()
	cat_row2.add_theme_constant_override("separation", 5)
	cat_box.add_child(cat_row2)
	for ci in range(LOCKER_CATEGORIES.size()):
		var cinfo: Dictionary = LOCKER_CATEGORIES[ci]
		var cat_id := String(cinfo["id"])
		var cbtn := Button.new()
		cbtn.name = "LockerCatBtn_%s" % cat_id
		cbtn.text = String(cinfo["label"])
		cbtn.tooltip_text = String(cinfo["label"])
		cbtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cbtn.custom_minimum_size = Vector2(0, 26)
		cbtn.clip_text = true
		cbtn.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		cbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(cbtn, "parchment", 7, 5, 2)
		cbtn.pressed.connect(func(): select_locker_category(cat_id, true))
		if ci < 4:
			cat_row1.add_child(cbtn)
		else:
			cat_row2.add_child(cbtn)
		_locker_cat_buttons[cat_id] = cbtn

	# Search Bar + Favorites-Only Star Toggle
	var filter_row := HBoxContainer.new()
	filter_row.add_theme_constant_override("separation", 6)
	tab_locker.add_child(filter_row)
	_locker_search_edit = LineEdit.new()
	_locker_search_edit.name = "LockerSearchEdit"
	_locker_search_edit.placeholder_text = "🔍 ค้นหาชื่อชุด ทรงผม หมวก น้องไก่ หรือม้า..."
	_locker_search_edit.clear_button_enabled = true
	_locker_search_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_locker_search_edit.custom_minimum_size = Vector2(0, 28)
	_locker_search_edit.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_line_edit_style(_locker_search_edit, false)
	_locker_search_edit.text_changed.connect(func(_t: String): _rebuild_locker_grid())
	filter_row.add_child(_locker_search_edit)

	_locker_fav_only_btn = Button.new()
	_locker_fav_only_btn.name = "LockerFavFilterBtn"
	_locker_fav_only_btn.text = GameConfig.tr_ui("locker_fav_btn")
	_locker_fav_only_btn.tooltip_text = GameConfig.tr_keyed("Filter to starred ★ favorites — click again to show all", "กรองแสดงเฉพาะไอเทมที่กด ★ หัวใจไว้ — คลิกซ้ำเพื่อดูทั้งหมด")
	_locker_fav_only_btn.custom_minimum_size = Vector2(82, 28)
	_locker_fav_only_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_locker_fav_only_btn, "parchment", 7, 8, 4)
	_locker_fav_only_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		_locker_fav_only = not _locker_fav_only
		_locker_fav_only_btn.text = GameConfig.tr_ui("locker_fav_on") if _locker_fav_only else GameConfig.tr_ui("locker_fav_btn")
		GhibliUI.apply_button_style(_locker_fav_only_btn, "primary_gold" if _locker_fav_only else "parchment", 7, 8, 4)
		_rebuild_locker_grid()
	)
	filter_row.add_child(_locker_fav_only_btn)

	# Smart Filter Chips Row (Dynamic per category: Hair uses ทั้งหมด / น่ารัก / เท่-ยูนิเซ็กส์ / ที่ใส่; others use ทั้งหมด / สวมอยู่ / แขน/เอว / ปีก/หลัง / ธีม Ghibli)
	_locker_filter_chips_row = HBoxContainer.new()
	_locker_filter_chips_row.name = "LockerFilterChipsRow"
	_locker_filter_chips_row.add_theme_constant_override("separation", 4)
	tab_locker.add_child(_locker_filter_chips_row)
	for chip_pair in [
		["all", "ทั้งหมด"],
		["cute", "🎀 น่ารัก"],
		["cool", "✨ เท่-ยูนิเซ็กส์"],
		["equipped", "สวมอยู่"],
		["arm_waist", "แขน/เอว"],
		["wings_back", "ปีก/หลัง"],
		["ghibli", "ธีม Ghibli"]
	]:
		var chip_id: String = String(chip_pair[0])
		var chip_btn := Button.new()
		chip_btn.name = "LockerChipBtn_%s" % chip_id
		chip_btn.text = GameConfig.tr_ui("locker_chip_%s" % chip_id, String(chip_pair[1]))
		_locker_chip_btns[chip_id] = chip_btn
		chip_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		chip_btn.custom_minimum_size = Vector2(0, 23)
		chip_btn.clip_text = true
		chip_btn.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		chip_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(chip_btn, "primary_gold" if chip_id == _locker_filter_chip else "parchment", 6, 4, 2)
		chip_btn.pressed.connect(func(): set_locker_filter_chip(chip_id, true))
		_locker_filter_chips_row.add_child(chip_btn)
		_locker_filter_chip_buttons[chip_id] = chip_btn
	_sync_locker_filter_chip_styles()

	# Curated 1-Click Ghibli Theme Sets Gallery (visible when _active_locker_cat == "themes")
	_locker_themes_wrap = VBoxContainer.new()
	_locker_themes_wrap.name = "LockerThemeSetsWrap"
	_locker_themes_wrap.visible = false
	_locker_themes_wrap.add_theme_constant_override("separation", 6)
	tab_locker.add_child(_locker_themes_wrap)
	_locker_themes_hdr_lbl = Label.new()
	_locker_themes_hdr_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_locker_themes_hdr_lbl.add_theme_font_size_override("font_size", 12)
	_locker_themes_hdr_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_locker_themes_wrap.add_child(_locker_themes_hdr_lbl)
	_locker_themes_grid = GridContainer.new()
	_locker_themes_grid.name = "LockerThemeSetsGrid"
	_locker_themes_grid.columns = 2
	_locker_themes_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_locker_themes_grid.add_theme_constant_override("h_separation", 7)
	_locker_themes_grid.add_theme_constant_override("v_separation", 7)
	_locker_themes_wrap.add_child(_locker_themes_grid)
	_rebuild_theme_sets_gallery()

	# Contextual Sub-Controls (Gender / 17 Chicken Feather Swatches / Mount Sub-Tabs + Gait)
	_locker_context_strip = VBoxContainer.new()
	_locker_context_strip.name = "LockerContextStrip"
	_locker_context_strip.add_theme_constant_override("separation", 3)
	tab_locker.add_child(_locker_context_strip)

	# Quick Camera Focus & Randomize Bar (pinned near top of Locker so it stays reachable!)
	var lk_act := HBoxContainer.new()
	lk_act.name = "LockerQuickActionBar"
	lk_act.add_theme_constant_override("separation", 6)
	tab_locker.add_child(lk_act)
	_locker_chicken_btn = Button.new()
	_locker_chicken_btn.text = "🐥 ดูน้องไก่"
	_locker_chicken_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_locker_chicken_btn.custom_minimum_size = Vector2(0, 27)
	_locker_chicken_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_locker_chicken_btn, "cerulean", 8, 8, 3)
	_locker_chicken_btn.pressed.connect(toggle_chicken_focus)
	lk_act.add_child(_locker_chicken_btn)
	_locker_mount_btn = Button.new()
	_locker_mount_btn.name = "LockerMountPreviewBtn"
	_locker_mount_btn.text = "🐎 ดูม้าศึก"
	_locker_mount_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_locker_mount_btn.custom_minimum_size = Vector2(0, 27)
	_locker_mount_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_locker_mount_btn, "parchment", 8, 8, 3)
	_locker_mount_btn.pressed.connect(toggle_mount_focus)
	lk_act.add_child(_locker_mount_btn)
	var lk_rand := Button.new()
	_locker_rand_btn = lk_rand
	lk_rand.text = GameConfig.tr_ui("locker_rand_btn")
	lk_rand.custom_minimum_size = Vector2(90, 27)
	lk_rand.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(lk_rand, "sage", 8, 8, 3)
	lk_rand.pressed.connect(randomize_hero_look)
	lk_act.add_child(lk_rand)

	# 3-Column Visual 3D Portrait Grid
	_locker_grid = GridContainer.new()
	_locker_grid.name = "LockerVisualGrid"
	_locker_grid.columns = 3
	_locker_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_locker_grid.add_theme_constant_override("h_separation", 7)
	_locker_grid.add_theme_constant_override("v_separation", 7)
	tab_locker.add_child(_locker_grid)

	# Helpful Empty-State Card (shown instead of blank void when ★ filter or search returns 0 items)
	_locker_empty_card = PanelContainer.new()
	_locker_empty_card.name = "LockerEmptyStateCard"
	_locker_empty_card.visible = false
	_locker_empty_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_locker_empty_card.custom_minimum_size = Vector2(0, 170)
	_locker_empty_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 12, 16, 16, GhibliUI.PARCHMENT_CARD, 2))
	tab_locker.add_child(_locker_empty_card)
	var empty_vb := VBoxContainer.new()
	empty_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	empty_vb.add_theme_constant_override("separation", 10)
	_locker_empty_card.add_child(empty_vb)
	var empty_head := Label.new()
	_locker_empty_head_lbl = empty_head
	empty_head.text = GameConfig.tr_ui("locker_empty_hdr")
	empty_head.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	empty_head.add_theme_font_size_override("font_size", 15)
	empty_head.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	empty_vb.add_child(empty_head)
	_locker_empty_lbl = Label.new()
	_locker_empty_lbl.text = ""
	_locker_empty_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_locker_empty_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_locker_empty_lbl.add_theme_font_size_override("font_size", 12)
	_locker_empty_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	empty_vb.add_child(_locker_empty_lbl)
	_locker_reset_filter_btn = Button.new()
	_locker_reset_filter_btn.name = "LockerResetFilterBtn"
	_locker_reset_filter_btn.text = "🔓 แสดงไอเทมทั้งหมด (ปิดตัวกรอง)"
	_locker_reset_filter_btn.custom_minimum_size = Vector2(240, 38)
	_locker_reset_filter_btn.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_locker_reset_filter_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_locker_reset_filter_btn, "primary_gold", 9, 14, 6)
	_locker_reset_filter_btn.pressed.connect(func(): reset_locker_filters(true))
	empty_vb.add_child(_locker_reset_filter_btn)

	# Dedicated Skin Swatch Grid Container (visible in "skin" category)
	_locker_skin_wrap = VBoxContainer.new()
	_locker_skin_wrap.name = "LockerSkinWrap"
	_locker_skin_wrap.visible = false
	_locker_skin_wrap.add_theme_constant_override("separation", 6)
	tab_locker.add_child(_locker_skin_wrap)
	var skin_title := Label.new()
	_locker_skin_title_lbl = skin_title
	skin_title.text = GameConfig.tr_ui("locker_skin_hdr")
	skin_title.add_theme_font_size_override("font_size", 12)
	skin_title.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_locker_skin_wrap.add_child(skin_title)

	_skin_original_btn = Button.new()
	_skin_original_btn.name = "SkinOriginalResetBtn"
	_skin_original_btn.text = GameConfig.tr_keyed("✨ Original Outfit Palette", "✨ สีต้นฉบับชุด (Original)")
	_skin_original_btn.tooltip_text = GameConfig.tr_keyed("Reset outfit dye to the authentic original palette of the current outfit (Ghibli / Royal)", "ล้างการย้อมสี กลับไปใช้โทนสีต้นฉบับแท้ของชุดปัจจุบัน (สำหรับชุด Ghibli / Royal)")
	_skin_original_btn.custom_minimum_size = Vector2(0, 36)
	_skin_original_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_skin_original_btn, "primary_gold" if GameConfig.selected_skin == "royal_azure" else "parchment", 8, 10, 5)
	_skin_original_btn.mouse_entered.connect(func(): _schedule_hover_preview("skin", "royal_azure", GameConfig.tr_keyed("Original Outfit Palette", "สีต้นฉบับชุด (Original Palette)")))
	_skin_original_btn.mouse_exited.connect(_cancel_or_revert_hover_preview)
	_skin_original_btn.pressed.connect(func():
		_equip_locker_item("skin", "royal_azure")
	)
	_locker_skin_wrap.add_child(_skin_original_btn)

	var skin_grid := GridContainer.new()
	skin_grid.columns = 4
	skin_grid.add_theme_constant_override("h_separation", 6)
	skin_grid.add_theme_constant_override("v_separation", 6)
	_locker_skin_wrap.add_child(skin_grid)
	for sid_raw in GameConfig.SKINS.keys():
		var sid: String = String(sid_raw)
		var sk_info: Dictionary = GameConfig.SKINS[sid]
		var scol: Color = sk_info["primary"]
		var sbtn := Button.new()
		sbtn.text = String(sk_info["title"]) if GameConfig.ui_language == "en" else String(sk_info["thai"])
		sbtn.tooltip_text = String(sk_info["title"]) if GameConfig.ui_language == "en" else ("%s (%s)" % [String(sk_info["title"]), String(sk_info["thai"])])
		sbtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sbtn.custom_minimum_size = Vector2(0, 42)
		sbtn.clip_text = true
		sbtn.add_theme_font_size_override("font_size", 12)

		var sk_sb := GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 8, 6, 4, scol, 1)
		sk_sb.shadow_size = 2
		var sk_hov := sk_sb.duplicate() as StyleBoxFlat
		sk_hov.bg_color = scol.lightened(0.14)
		sk_hov.border_color = GhibliUI.HONEY_GOLD
		sbtn.add_theme_stylebox_override("normal", sk_sb)
		sbtn.add_theme_stylebox_override("hover", sk_hov)
		sbtn.add_theme_stylebox_override("pressed", sk_sb)
		var luma := scol.r * 0.299 + scol.g * 0.587 + scol.b * 0.114
		var text_c := GhibliUI.INK_ESPRESSO if luma > 0.58 else GhibliUI.CREAM_TEXT
		sbtn.add_theme_color_override("font_color", text_c)
		sbtn.add_theme_color_override("font_hover_color", text_c)
		sbtn.add_theme_color_override("font_pressed_color", text_c)

		sbtn.mouse_entered.connect(func():
			var sk_prev := String(sk_info["title"]) if GameConfig.ui_language == "en" else ("%s (%s)" % [String(sk_info["title"]), String(sk_info["thai"])])
			_schedule_hover_preview("skin", sid, sk_prev)
		)
		sbtn.mouse_exited.connect(_cancel_or_revert_hover_preview)
		sbtn.pressed.connect(func():
			_equip_locker_item("skin", sid)
		)
		skin_grid.add_child(sbtn)
		_skin_buttons[sid] = sbtn
		_skin_card_styles[sid] = sk_sb

	# Dedicated Emotes + 3 Saved Wardrobe Presets Container (visible in "emote" category)
	_locker_emote_wrap = VBoxContainer.new()
	_locker_emote_wrap.name = "LockerEmoteWrap"
	_locker_emote_wrap.visible = false
	_locker_emote_wrap.add_theme_constant_override("separation", 8)
	tab_locker.add_child(_locker_emote_wrap)

	var em_hdr := Label.new()
	_locker_emote_hdr_lbl = em_hdr
	em_hdr.text = GameConfig.tr_ui("locker_emote_hdr")
	em_hdr.add_theme_font_size_override("font_size", 12)
	em_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_locker_emote_wrap.add_child(em_hdr)

	var lk_emote_row := HBoxContainer.new()
	lk_emote_row.name = "LockerEmoteRow"
	lk_emote_row.add_theme_constant_override("separation", 6)
	_locker_emote_wrap.add_child(lk_emote_row)
	_locker_emote_buttons.clear()
	for em_spec in [
		[GameConfig.tr_keyed("👋 Wave", "👋 โบกมือ"), "Emote_Wave", "parchment"],
		[GameConfig.tr_keyed("🎉 Cheer", "🎉 ดีใจ"), "Emote_Cheer", "sage"],
		[GameConfig.tr_keyed("💃 Dance", "💃 เต้นรำ"), "Emote_Dance", "primary_gold"],
	]:
		var ebtn := Button.new()
		ebtn.name = "Locker" + String(em_spec[1]) + "Btn"
		ebtn.text = String(em_spec[0])
		ebtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		ebtn.custom_minimum_size = Vector2(0, 34)
		ebtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(ebtn, String(em_spec[2]), 8, 6, 4)
		var em_clip: String = String(em_spec[1])
		ebtn.tooltip_text = GameConfig.tr_keyed("Preview hero emote (or chicken dance when focused on chicken)", "ลองดูท่า Emote ของฮีโร่ (หรือท่าเต้นน้องไก่เมื่อซูมดูน้องไก่)")
		ebtn.pressed.connect(func():
			if _focus_chicken:
				var c_clip := "Emote_HappySpin" if em_clip == "Emote_Cheer" else "Emote_Dance"
				preview_chicken_emote(c_clip)
			else:
				preview_hero_emote(em_clip)
		)
		lk_emote_row.add_child(ebtn)
		_locker_emote_buttons[em_clip] = ebtn

	var em_row2 := HBoxContainer.new()
	em_row2.add_theme_constant_override("separation", 6)
	_locker_emote_wrap.add_child(em_row2)
	var hero_atk_em := Button.new()
	_locker_emote_atk_btn = hero_atk_em
	hero_atk_em.text = GameConfig.tr_keyed("⚔️ Attack Pose", "⚔️ ท่าฟัน/ยิงอาวุธ")
	hero_atk_em.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	hero_atk_em.custom_minimum_size = Vector2(0, 32)
	hero_atk_em.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(hero_atk_em, "terracotta", 8, 8, 4)
	hero_atk_em.pressed.connect(trigger_preview_attack)
	em_row2.add_child(hero_atk_em)
	var chick_dance_em := Button.new()
	_locker_emote_chick_btn = chick_dance_em
	chick_dance_em.text = GameConfig.tr_keyed("🐥 Chicken Dance", "🐥 น้องไก่เต้นรำ")
	chick_dance_em.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	chick_dance_em.custom_minimum_size = Vector2(0, 32)
	chick_dance_em.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(chick_dance_em, "cerulean", 8, 8, 4)
	chick_dance_em.pressed.connect(func():
		if not _focus_chicken:
			toggle_chicken_focus()
		preview_chicken_emote("Emote_Dance")
	)
	em_row2.add_child(chick_dance_em)

	_locker_preset_box = VBoxContainer.new()
	_locker_preset_box.name = "WardrobePresetsBox"
	_locker_preset_box.add_theme_constant_override("separation", 6)
	_locker_emote_wrap.add_child(_locker_preset_box)
	_rebuild_wardrobe_presets()

	# Populate invisible backwards-compat OptionButtons (synced cleanly with cards & verify_game.gd)
	var gen_compat := HBoxContainer.new()
	compat_holder.add_child(gen_compat)
	for g_pair in [["female", "ตัวละครหญิง"], ["male", "ตัวละครชาย"]]:
		var gid: String = g_pair[0]
		var gbtn := Button.new()
		gbtn.text = g_pair[1]
		gen_compat.add_child(gbtn)
		_gender_buttons[gid] = gbtn

	_outfit_opt = OptionButton.new()
	compat_holder.add_child(_outfit_opt)
	_populate_outfits()

	_hero_hair_opt = OptionButton.new()
	_hero_hair_opt.name = "HeroHairOption"
	compat_holder.add_child(_hero_hair_opt)
	var sel_hh_idx: int = 0
	for i in range(GameConfig.HERO_HAIRSTYLES.size()):
		var hhe: Dictionary = GameConfig.HERO_HAIRSTYLES[i]
		_hero_hair_opt.add_item(String(hhe["title"]))
		_hero_hair_opt.set_item_metadata(i, String(hhe["id"]))
		if String(hhe["id"]) == GameConfig.selected_hero_hair:
			sel_hh_idx = i
	_hero_hair_opt.select(sel_hh_idx)

	_hero_hair_color_opt = OptionButton.new()
	_hero_hair_color_opt.name = "HeroHairColorOption"
	compat_holder.add_child(_hero_hair_color_opt)
	var sel_hhc_idx: int = 0
	for i in range(GameConfig.HERO_HAIR_COLORS.size()):
		var hhce: Dictionary = GameConfig.HERO_HAIR_COLORS[i]
		_hero_hair_color_opt.add_item(String(hhce["title"]))
		_hero_hair_color_opt.set_item_metadata(i, String(hhce["id"]))
		if String(hhce["id"]) == GameConfig.selected_hero_hair_color:
			sel_hhc_idx = i
	_hero_hair_color_opt.select(sel_hhc_idx)

	_hero_skin_tone_opt = OptionButton.new()
	_hero_skin_tone_opt.name = "HeroSkinToneOption"
	compat_holder.add_child(_hero_skin_tone_opt)
	var sel_hst_idx: int = 0
	for i in range(GameConfig.HERO_SKIN_TONES.size()):
		var hste: Dictionary = GameConfig.HERO_SKIN_TONES[i]
		_hero_skin_tone_opt.add_item(String(hste["title"]))
		_hero_skin_tone_opt.set_item_metadata(i, String(hste["id"]))
		if String(hste["id"]) == GameConfig.selected_hero_skin_tone:
			sel_hst_idx = i
	_hero_skin_tone_opt.select(sel_hst_idx)

	_back_acc_opt = OptionButton.new()
	compat_holder.add_child(_back_acc_opt)
	var sel_acc_idx := 0
	for i in range(GameConfig.BACK_ACCESSORIES.size()):
		var entry: Dictionary = GameConfig.BACK_ACCESSORIES[i]
		_back_acc_opt.add_item(String(entry["title"]))
		_back_acc_opt.set_item_metadata(i, String(entry["id"]))
		if String(entry["id"]) == GameConfig.selected_back_acc:
			sel_acc_idx = i
	_back_acc_opt.select(sel_acc_idx)

	_headgear_opt = OptionButton.new()
	_headgear_opt.name = "HeroHeadgearOption"
	compat_holder.add_child(_headgear_opt)
	var sel_hg_idx := 0
	for i in range(GameConfig.HERO_HEADGEAR.size()):
		var hge: Dictionary = GameConfig.HERO_HEADGEAR[i]
		_headgear_opt.add_item(String(hge["title"]))
		_headgear_opt.set_item_metadata(i, String(hge["id"]))
		if String(hge["id"]) == GameConfig.selected_headgear:
			sel_hg_idx = i
	_headgear_opt.select(sel_hg_idx)

	_chick_skin_opt = OptionButton.new()
	compat_holder.add_child(_chick_skin_opt)
	var cs_keys := GameConfig.CHICKEN_SKINS.keys()
	var sel_cs := 0
	for i in range(cs_keys.size()):
		var csid: String = String(cs_keys[i])
		_chick_skin_opt.add_item(String(GameConfig.CHICKEN_SKINS[csid]["title"]))
		_chick_skin_opt.set_item_metadata(i, csid)
		if csid == GameConfig.selected_chicken_skin:
			sel_cs = i
	_chick_skin_opt.select(sel_cs)

	_chick_hat_opt = OptionButton.new()
	compat_holder.add_child(_chick_hat_opt)
	var sel_ch := 0
	for i in range(GameConfig.CHICKEN_HATS.size()):
		var hinfo: Dictionary = GameConfig.CHICKEN_HATS[i]
		_chick_hat_opt.add_item(String(hinfo["title"]))
		_chick_hat_opt.set_item_metadata(i, String(hinfo["id"]))
		if String(hinfo["id"]) == GameConfig.selected_chicken_hat:
			sel_ch = i
	_chick_hat_opt.select(sel_ch)

	_chick_outfit_opt = OptionButton.new()
	compat_holder.add_child(_chick_outfit_opt)
	var sel_co := 0
	for i in range(GameConfig.CHICKEN_OUTFITS.size()):
		var oinfo: Dictionary = GameConfig.CHICKEN_OUTFITS[i]
		_chick_outfit_opt.add_item(String(oinfo["title"]))
		_chick_outfit_opt.set_item_metadata(i, String(oinfo["id"]))
		if String(oinfo["id"]) == GameConfig.selected_chicken_outfit:
			sel_co = i
	_chick_outfit_opt.select(sel_co)

	_mount_opt = OptionButton.new()
	_mount_opt.name = "MountSkinOption"
	compat_holder.add_child(_mount_opt)
	var sel_ms := 0
	var m_keys := GameConfig.MOUNT_SKINS.keys()
	for i in range(m_keys.size()):
		var mid: String = String(m_keys[i])
		var minfo: Dictionary = GameConfig.MOUNT_SKINS[mid]
		_mount_opt.add_item(String(minfo["title"]))
		_mount_opt.set_item_metadata(i, mid)
		if mid == GameConfig.selected_mount_skin:
			sel_ms = i
	_mount_opt.select(sel_ms)

	_mount_hair_opt = OptionButton.new()
	_mount_hair_opt.name = "MountHairOption"
	compat_holder.add_child(_mount_hair_opt)
	var sel_mh := 0
	for i in range(GameConfig.MOUNT_HAIRSTYLES.size()):
		var hinfo: Dictionary = GameConfig.MOUNT_HAIRSTYLES[i]
		_mount_hair_opt.add_item(String(hinfo["title"]))
		_mount_hair_opt.set_item_metadata(i, String(hinfo["id"]))
		if String(hinfo["id"]) == GameConfig.selected_mount_hair:
			sel_mh = i
	_mount_hair_opt.select(sel_mh)

	_mount_gait_btn = Button.new()
	_mount_gait_btn.name = "MountGaitPreviewBtn"
	_mount_gait_btn.text = GameConfig.tr_keyed("🐾 Idle", "🐾 ยืน")
	_mount_gait_btn.tooltip_text = GameConfig.tr_keyed("Click to cycle mount gait preview (Idle / Walk / Trot / Gallop)", "คลิกเพื่อสลับดูท่าก้าวขาม้า (ยืน / เดินช้า / วิ่งเหยาะ / ควบเร็ว)")
	_mount_gait_btn.custom_minimum_size = Vector2(96, 30)
	_mount_gait_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_mount_gait_btn, "sage", 8, 6, 4)
	_mount_gait_btn.pressed.connect(func(): cycle_mount_gait_preview(1))
	compat_holder.add_child(_mount_gait_btn)

	# === TAB 3: 2P LAN (Host / Join / Duo Co-op / 1v1 Duel) ===
	var tab_lan := VBoxContainer.new()
	tab_lan.name = "TabLan"
	tab_lan.visible = false
	tab_lan.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_lan.add_theme_constant_override("separation", 10)
	drawer_vb.add_child(tab_lan)
	_tab_panels["lan"] = tab_lan

	var mp_lbl := Label.new()
	_lan_hdr_lbl = mp_lbl
	mp_lbl.text = GameConfig.tr_ui("lan_tab_hdr")
	mp_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	mp_lbl.add_theme_font_size_override("font_size", 16)
	mp_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	tab_lan.add_child(mp_lbl)

	var mp_btns := HBoxContainer.new()
	mp_btns.add_theme_constant_override("separation", 8)
	tab_lan.add_child(mp_btns)

	var host_open_btn := Button.new()
	_lan_host_open_btn = host_open_btn
	host_open_btn.text = GameConfig.tr_ui("lan_host_btn")
	host_open_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	host_open_btn.custom_minimum_size = Vector2(0, 44)
	host_open_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(host_open_btn, "primary_gold", 8, 12, 8)
	host_open_btn.pressed.connect(_on_host_clicked)
	mp_btns.add_child(host_open_btn)

	var join_open_btn := Button.new()
	_lan_join_open_btn = join_open_btn
	join_open_btn.text = GameConfig.tr_ui("lan_join_btn")
	join_open_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	join_open_btn.custom_minimum_size = Vector2(0, 44)
	join_open_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(join_open_btn, "cerulean", 8, 12, 8)
	join_open_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		_host_box.visible = false
		_join_box.visible = true
		if not _lan_scanning:
			toggle_lan_discovery(false)
	)
	mp_btns.add_child(join_open_btn)

	_host_box = VBoxContainer.new()
	_host_box.visible = false
	_host_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_host_box.add_theme_constant_override("separation", 8)
	tab_lan.add_child(_host_box)

	var ip_card := PanelContainer.new()
	ip_card.name = "LanHostIpCard"
	ip_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ip_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 8, 10, 8, GhibliUI.VELLUM_ALT, 1))
	_host_box.add_child(ip_card)
	var ip_vb := VBoxContainer.new()
	ip_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ip_vb.add_theme_constant_override("separation", 6)
	ip_card.add_child(ip_vb)
	var ips := ", ".join(NetworkManager.get_local_lan_ips())
	_lan_ip_info_lbl = Label.new()
	_lan_ip_info_lbl.name = "LanHostIpInfoLabel"
	_lan_ip_info_lbl.text = GameConfig.tr_ui("lan_ip_info_fmt") % [ips, GameConfig.DEFAULT_PORT]
	_lan_ip_info_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lan_ip_info_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_ip_info_lbl.add_theme_font_size_override("font_size", 13)
	_lan_ip_info_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	ip_vb.add_child(_lan_ip_info_lbl)

	_lan_copy_ip_btn = Button.new()
	_lan_copy_ip_btn.name = "LanCopyIpBtn"
	_lan_copy_ip_btn.text = GameConfig.tr_ui("lan_copy_ip_btn")
	_lan_copy_ip_btn.custom_minimum_size = Vector2(0, 32)
	_lan_copy_ip_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_copy_ip_btn.clip_text = true
	_lan_copy_ip_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_lan_copy_ip_btn, "primary_gold", 8, 10, 5)
	_lan_copy_ip_btn.pressed.connect(_on_copy_lan_ip_clicked)
	ip_vb.add_child(_lan_copy_ip_btn)

	var duo_btn := Button.new()
	_lan_start_duo_btn = duo_btn
	duo_btn.name = "LanStartDuoBtn"
	duo_btn.text = GameConfig.tr_ui("lan_start_duo_btn")
	duo_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	duo_btn.clip_text = true
	duo_btn.custom_minimum_size = Vector2(0, 42)
	duo_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(duo_btn, "sage", 8, 12, 8)
	duo_btn.pressed.connect(func():
		var pace_ov := "standard" if GameConfig.match_pace == "explore" else ""
		_try_start_hosted_lan_match("duo_coop", int(_bot_spin.value), pace_ov)
	)
	_host_box.add_child(duo_btn)

	var cozy_lan_btn := Button.new()
	_lan_start_cozy_btn = cozy_lan_btn
	cozy_lan_btn.name = "LanStartCozyBtn"
	cozy_lan_btn.text = GameConfig.tr_ui("lan_start_cozy_btn")
	cozy_lan_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	cozy_lan_btn.clip_text = true
	cozy_lan_btn.custom_minimum_size = Vector2(0, 42)
	cozy_lan_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(cozy_lan_btn, "cerulean", 8, 12, 8)
	cozy_lan_btn.pressed.connect(func(): _try_start_hosted_lan_match("duo_coop", 0, "explore"))
	_host_box.add_child(cozy_lan_btn)

	var duel_btn := Button.new()
	_lan_start_duel_btn = duel_btn
	duel_btn.name = "LanStartDuelBtn"
	duel_btn.text = GameConfig.tr_ui("lan_start_duel_btn")
	duel_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	duel_btn.clip_text = true
	duel_btn.custom_minimum_size = Vector2(0, 42)
	duel_btn.add_theme_font_size_override("font_size", 14)
	GhibliUI.apply_button_style(duel_btn, "terracotta", 8, 12, 8)
	duel_btn.pressed.connect(func():
		var pace_ov := "standard" if GameConfig.match_pace == "explore" else ""
		_try_start_hosted_lan_match("duel_1v1", 0, pace_ov)
	)
	_host_box.add_child(duel_btn)

	_join_box = VBoxContainer.new()
	_join_box.visible = false
	_join_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_join_box.add_theme_constant_override("separation", 8)
	tab_lan.add_child(_join_box)

	var jrow := HBoxContainer.new()
	jrow.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	jrow.add_theme_constant_override("separation", 8)
	_join_box.add_child(jrow)
	_ip_edit = LineEdit.new()
	_ip_edit.text = ""
	_ip_edit.placeholder_text = GameConfig.tr_ui("lan_ip_placeholder")
	_ip_edit.custom_minimum_size = Vector2(0, 38)
	_ip_edit.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_ip_edit.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_line_edit_style(_ip_edit, false)
	jrow.add_child(_ip_edit)
	var conn_btn := Button.new()
	_lan_connect_btn = conn_btn
	conn_btn.text = GameConfig.tr_ui("lan_connect_btn")
	conn_btn.custom_minimum_size = Vector2(96, 38)
	conn_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(conn_btn, "primary_gold", 8, 12, 6)
	conn_btn.pressed.connect(_on_join_clicked)
	jrow.add_child(conn_btn)

	# Round 77: Shared Live Room Roster Card visible to BOTH Host & Client!
	_lan_roster_card = PanelContainer.new()
	_lan_roster_card.name = "LanRosterCard"
	_lan_roster_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_roster_card.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 3, 1, 10, 8))
	tab_lan.add_child(_lan_roster_card)
	var lobby_vb := VBoxContainer.new()
	lobby_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	lobby_vb.add_theme_constant_override("separation", 5)
	_lan_roster_card.add_child(lobby_vb)
	_lan_ready_lbl = Label.new()
	_lan_ready_lbl.name = "LanReadyBadge"
	_lan_ready_lbl.text = GameConfig.tr_ui("lan_not_in_room")
	_lan_ready_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lan_ready_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_ready_lbl.add_theme_font_size_override("font_size", 12)
	_lan_ready_lbl.add_theme_color_override("font_color", GhibliUI.HONEY_GOLD)
	GhibliUI.apply_ink_shadow(_lan_ready_lbl, true, 2)
	lobby_vb.add_child(_lan_ready_lbl)
	_lobby_lbl = Label.new()
	_lobby_lbl.name = "LanRosterLabel"
	_lobby_lbl.text = GameConfig.tr_ui("lan_roster_empty")
	_lobby_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lobby_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lobby_lbl.add_theme_font_size_override("font_size", 12)
	_lobby_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(_lobby_lbl, true, 2)
	lobby_vb.add_child(_lobby_lbl)

	# Round 70 Pillar 2: Live Ready Check + Connection Quality Ping Card
	var ready_card := PanelContainer.new()
	ready_card.name = "LanReadyCheckCard"
	ready_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ready_card.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 9, 3, 1, 10, 8))
	tab_lan.add_child(ready_card)
	var ready_vb := VBoxContainer.new()
	ready_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ready_vb.add_theme_constant_override("separation", 6)
	ready_card.add_child(ready_vb)

	var ping_row := HBoxContainer.new()
	ping_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ping_row.add_theme_constant_override("separation", 6)
	ready_vb.add_child(ping_row)
	var ping_hdr := Label.new()
	_lan_ping_hdr_lbl = ping_hdr
	ping_hdr.text = GameConfig.tr_ui("lan_ping_hdr")
	ping_hdr.add_theme_font_size_override("font_size", 12)
	ping_hdr.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(ping_hdr, true, 2)
	ping_row.add_child(ping_hdr)

	_lan_ping_badge_lbl = Label.new()
	_lan_ping_badge_lbl.name = "LanPingBadgeLabel"
	_lan_ping_badge_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_ping_badge_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_lan_ping_badge_lbl.clip_text = true
	_lan_ping_badge_lbl.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_ink_shadow(_lan_ping_badge_lbl, true, 2)
	ping_row.add_child(_lan_ping_badge_lbl)

	_lan_ready_status_lbl = Label.new()
	_lan_ready_status_lbl.name = "LanReadyStatusLabel"
	_lan_ready_status_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_ready_status_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lan_ready_status_lbl.add_theme_font_size_override("font_size", 12)
	_lan_ready_status_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(_lan_ready_status_lbl, true, 2)
	ready_vb.add_child(_lan_ready_status_lbl)

	var ready_act_row := HBoxContainer.new()
	ready_act_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ready_act_row.add_theme_constant_override("separation", 8)
	ready_vb.add_child(ready_act_row)

	_lan_ready_btn = Button.new()
	_lan_ready_btn.name = "LanReadyBtn"
	_lan_ready_btn.text = GameConfig.tr_ui("lan_ready_btn")
	_lan_ready_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lan_ready_btn.custom_minimum_size = Vector2(0, 36)
	_lan_ready_btn.clip_text = true
	_lan_ready_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_lan_ready_btn, "cerulean", 8, 10, 6)
	_lan_ready_btn.pressed.connect(func():
		NetworkManager.set_local_ready(not NetworkManager.local_ready)
	)
	ready_act_row.add_child(_lan_ready_btn)

	_lan_leave_btn = Button.new()
	_lan_leave_btn.name = "LanLeaveRoomBtn"
	_lan_leave_btn.text = GameConfig.tr_ui("lan_leave_btn")
	_lan_leave_btn.custom_minimum_size = Vector2(126, 36)
	_lan_leave_btn.clip_text = true
	_lan_leave_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_lan_leave_btn, "terracotta", 8, 10, 6)
	_lan_leave_btn.pressed.connect(_on_leave_lan_room_clicked)
	ready_act_row.add_child(_lan_leave_btn)

	# Wave 2 UDP LAN Auto-Discovery Panel (Safe has_method wiring to NetworkManager!)
	var lan_disc_panel := PanelContainer.new()
	lan_disc_panel.name = "LanDiscoveryPanel"
	lan_disc_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.SKY_CERULEAN, 9, 10, 8, GhibliUI.VELLUM_ALT, 2))
	tab_lan.add_child(lan_disc_panel)
	var lan_disc_vb := VBoxContainer.new()
	lan_disc_vb.add_theme_constant_override("separation", 6)
	lan_disc_panel.add_child(lan_disc_vb)

	_lan_scan_btn = Button.new()
	_lan_scan_btn.name = "LanAutoDiscoverBtn"
	_lan_scan_btn.text = GameConfig.tr_ui("lan_scan_btn")
	_lan_scan_btn.custom_minimum_size = Vector2(0, 36)
	_lan_scan_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(_lan_scan_btn, "sage", 8, 10, 6)
	_lan_scan_btn.pressed.connect(func(): toggle_lan_discovery(true))
	lan_disc_vb.add_child(_lan_scan_btn)

	_lan_scan_lbl = Label.new()
	_lan_scan_lbl.name = "LanDiscoveryStatusLabel"
	_lan_scan_lbl.text = GameConfig.tr_ui("lan_scan_hint")
	_lan_scan_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_lan_scan_lbl.add_theme_font_size_override("font_size", 12)
	_lan_scan_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	lan_disc_vb.add_child(_lan_scan_lbl)

	_lan_hosts_box = VBoxContainer.new()
	_lan_hosts_box.name = "LanDiscoveredHostsBox"
	_lan_hosts_box.add_theme_constant_override("separation", 5)
	lan_disc_vb.add_child(_lan_hosts_box)

	_status_lbl = Label.new()
	_status_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_status_lbl.add_theme_font_size_override("font_size", 13)
	_status_lbl.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.20))
	tab_lan.add_child(_status_lbl)

	# === TAB 4: CAREER STATS & MYTHIC CODEX (Cleanly separated from Settings!) ===
	var tab_career := VBoxContainer.new()
	tab_career.name = "TabCareer"
	tab_career.visible = false
	tab_career.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_career.add_theme_constant_override("separation", 8)
	drawer_vb.add_child(tab_career)
	_tab_panels["career"] = tab_career

	_career_section_hdr = _make_section_header(GameConfig.tr_ui("career_title"))
	tab_career.add_child(_career_section_hdr)

	# 1. Account Level & XP Bar Card
	var xp_card := PanelContainer.new()
	xp_card.name = "CareerAccountXpCard"
	xp_card.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 10, 3, 2, 12, 9))
	tab_career.add_child(xp_card)
	var xp_vb := VBoxContainer.new()
	xp_vb.add_theme_constant_override("separation", 5)
	xp_card.add_child(xp_vb)
	_career_xp_lvl_lbl = Label.new()
	_career_xp_lvl_lbl.name = "CareerAccountLevelLabel"
	_career_xp_lvl_lbl.text = "⭐ Account Lv.1  •  %s" % GameConfig.get_selected_title_text()
	_career_xp_lvl_lbl.add_theme_font_size_override("font_size", 14)
	_career_xp_lvl_lbl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
	GhibliUI.apply_ink_shadow(_career_xp_lvl_lbl, true, 2)
	xp_vb.add_child(_career_xp_lvl_lbl)
	_career_xp_bar = GhibliUI.make_storybook_progress_bar(GhibliUI.HONEY_GOLD, 260, 12, true)
	_career_xp_bar.name = "CareerAccountXpBar"
	_career_xp_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_career_xp_bar.max_value = 100.0
	_career_xp_bar.value = 0.0
	xp_vb.add_child(_career_xp_bar)
	_career_xp_detail_lbl = Label.new()
	_career_xp_detail_lbl.name = "CareerAccountXpDetailLabel"
	_career_xp_detail_lbl.text = "0 / 100 XP สู่ระดับถัดไป (แฟชั่นทุกชิ้น %d ชิ้นปลดล็อกฟรีตั้งแต่เริ่ม!)" % GameConfig.get_total_free_cosmetics_count()
	_career_xp_detail_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_career_xp_detail_lbl.add_theme_font_size_override("font_size", 12)
	_career_xp_detail_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	xp_vb.add_child(_career_xp_detail_lbl)

	# 1b. Round 85: Career Prestige Rank Tier (6 Tiers) & Deterministic Daily/Weekly Rotating Contracts Card
	_prestige_daily_card = PanelContainer.new()
	_prestige_daily_card.name = "PrestigeRankDailyCard"
	_prestige_daily_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 9, 10, 8, GhibliUI.VELLUM_ALT, 2))
	tab_career.add_child(_prestige_daily_card)
	var pd_vb := VBoxContainer.new()
	pd_vb.add_theme_constant_override("separation", 5)
	_prestige_daily_card.add_child(pd_vb)
	var pd_hdr := Label.new()
	pd_hdr.text = GameConfig.tr_ui("prestige_card_hdr")
	_i18n_ctrls["prestige_card_hdr"] = pd_hdr
	pd_hdr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	pd_hdr.add_theme_font_size_override("font_size", 12)
	pd_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	pd_vb.add_child(pd_hdr)
	_prestige_rank_badge_lbl = Label.new()
	_prestige_rank_badge_lbl.name = "PrestigeRankBadgeLabel"
	_prestige_rank_badge_lbl.add_theme_font_size_override("font_size", 13)
	_prestige_rank_badge_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	pd_vb.add_child(_prestige_rank_badge_lbl)
	_prestige_rank_bar = GhibliUI.make_storybook_progress_bar(GhibliUI.HONEY_GOLD, 260, 10, false)
	_prestige_rank_bar.name = "PrestigeRankProgressBar"
	_prestige_rank_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_prestige_rank_bar.max_value = 100.0
	pd_vb.add_child(_prestige_rank_bar)
	_daily_contract_lbl = Label.new()
	_daily_contract_lbl.name = "DailyRotatingContractLabel"
	_daily_contract_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_daily_contract_lbl.add_theme_font_size_override("font_size", 12)
	_daily_contract_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	pd_vb.add_child(_daily_contract_lbl)
	_weekly_contract_lbl = Label.new()
	_weekly_contract_lbl.name = "WeeklyRotatingContractLabel"
	_weekly_contract_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_weekly_contract_lbl.add_theme_font_size_override("font_size", 12)
	_weekly_contract_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	pd_vb.add_child(_weekly_contract_lbl)

	# 2. Round 84 Clean Prestige Title Dropdown (Redundant 23-button wall removed so Class Mastery + Stats + 40 Milestones sit front & center!)
	var title_card := PanelContainer.new()
	title_card.name = "CareerPrestigeTitlesCard"
	title_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 9, 10, 8, GhibliUI.VELLUM_ALT, 1))
	tab_career.add_child(title_card)
	var title_vb := VBoxContainer.new()
	title_vb.add_theme_constant_override("separation", 5)
	title_card.add_child(title_vb)
	var title_hdr := Label.new()
	title_hdr.text = GameConfig.tr_ui("career_titles_hdr")
	_i18n_ctrls["career_titles_hdr"] = title_hdr
	title_hdr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	title_hdr.add_theme_font_size_override("font_size", 12)
	title_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	title_vb.add_child(title_hdr)
	_career_title_opt = OptionButton.new()
	_career_title_opt.name = "PrestigeTitleOption"
	_career_title_opt.custom_minimum_size = Vector2(0, 32)
	_career_title_opt.fit_to_longest_item = false
	_career_title_opt.clip_text = true
	_career_title_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_career_title_opt, false)
	_career_title_opt.item_selected.connect(func(idx: int):
		var chosen_tid: String = String(_career_title_opt.get_item_metadata(idx))
		if GameConfig.select_prestige_title(chosen_tid, true):
			AudioManager.play_sfx("career_dropdown_select", -4.5)
			_refresh_career_dashboard()
	)
	title_vb.add_child(_career_title_opt)
	_career_title_summary_lbl = Label.new()
	_career_title_summary_lbl.name = "PrestigeTitleSummaryLabel"
	_career_title_summary_lbl.text = GameConfig.tr_ui("career_titles_unlocked_fmt") % [1, GameConfig.PRESTIGE_TITLES.size()]
	_career_title_summary_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_career_title_summary_lbl.add_theme_font_size_override("font_size", 12)
	_career_title_summary_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	title_vb.add_child(_career_title_summary_lbl)

	# 3. 4-Class Mastery Progress Bars (Lv.1-10)
	var mast_card := PanelContainer.new()
	mast_card.name = "CareerClassMasteryCard"
	mast_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 9, 10, 8, GhibliUI.VELLUM_ALT, 1))
	tab_career.add_child(mast_card)
	var mast_outer := VBoxContainer.new()
	mast_outer.add_theme_constant_override("separation", 6)
	mast_card.add_child(mast_outer)
	var mast_hdr := Label.new()
	mast_hdr.text = GameConfig.tr_ui("career_mastery_hdr")
	_i18n_ctrls["career_mastery_hdr"] = mast_hdr
	mast_hdr.add_theme_font_size_override("font_size", 13)
	mast_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	mast_outer.add_child(mast_hdr)
	_career_mastery_box = VBoxContainer.new()
	_career_mastery_box.name = "CareerClassMasteryBox"
	_career_mastery_box.add_theme_constant_override("separation", 5)
	mast_outer.add_child(_career_mastery_box)

	# 4. Core Career Stat Tiles
	var cr_grid := GridContainer.new()
	cr_grid.columns = 2
	cr_grid.add_theme_constant_override("h_separation", 8)
	cr_grid.add_theme_constant_override("v_separation", 8)
	tab_career.add_child(cr_grid)
	for stat_item in [
		["wins", GameConfig.tr_ui("career_stat_wins"), "%d / %d" % [GameConfig.career_wins, GameConfig.career_matches], GhibliUI.HONEY_GOLD],
		["kills", GameConfig.tr_ui("career_stat_kills"), "%d" % GameConfig.career_kills, GhibliUI.TERRACOTTA],
		["assists", GameConfig.tr_ui("career_stat_assists"), "%d" % GameConfig.career_assists, GhibliUI.SKY_CERULEAN],
		["dmg", GameConfig.tr_ui("career_stat_dmg"), "%d" % GameConfig.career_best_damage, GhibliUI.LAVENDER_DUSK]
	]:
		var sp := PanelContainer.new()
		sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		sp.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(stat_item[3], 8, 10, 8, GhibliUI.VELLUM_ALT, 2))
		cr_grid.add_child(sp)
		var sv := VBoxContainer.new()
		sp.add_child(sv)
		var st_t := Label.new()
		st_t.text = String(stat_item[1])
		st_t.add_theme_font_size_override("font_size", 12)
		st_t.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		sv.add_child(st_t)
		_career_stat_titles[String(stat_item[0])] = st_t
		var st_v := Label.new()
		st_v.text = String(stat_item[2])
		st_v.add_theme_font_size_override("font_size", 20)
		st_v.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		sv.add_child(st_v)
		_career_stat_vals[String(stat_item[0])] = st_v

	# 4b. Round 62: 5-Boss Elemental Pantheon Trophy Codex (purely celebratory — 0 cosmetics locked!)
	var boss_codex_card := PanelContainer.new()
	boss_codex_card.name = "CareerBossCodexCard"
	boss_codex_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 9, 10, 8, GhibliUI.VELLUM_ALT, 1))
	tab_career.add_child(boss_codex_card)
	var boss_codex_vb := VBoxContainer.new()
	boss_codex_vb.add_theme_constant_override("separation", 5)
	boss_codex_card.add_child(boss_codex_vb)
	var boss_codex_hdr := Label.new()
	boss_codex_hdr.text = GameConfig.tr_ui("career_boss_hdr")
	_i18n_ctrls["career_boss_hdr"] = boss_codex_hdr
	boss_codex_hdr.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	boss_codex_hdr.add_theme_font_size_override("font_size", 13)
	boss_codex_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	boss_codex_vb.add_child(boss_codex_hdr)
	_boss_codex_summary_lbl = Label.new()
	_boss_codex_summary_lbl.name = "BossCodexSummaryLabel"
	_boss_codex_summary_lbl.text = "ปราบแล้ว 0 / 5 บอส • พิชิตครบ 5 ธาตุเพื่อเกียรติยศ!"
	_boss_codex_summary_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_boss_codex_summary_lbl.add_theme_font_size_override("font_size", 12)
	_boss_codex_summary_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	boss_codex_vb.add_child(_boss_codex_summary_lbl)
	_boss_codex_grid = GridContainer.new()
	_boss_codex_grid.name = "BossCodexGrid"
	_boss_codex_grid.columns = 1
	_boss_codex_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_boss_codex_grid.add_theme_constant_override("h_separation", 6)
	_boss_codex_grid.add_theme_constant_override("v_separation", 5)
	boss_codex_vb.add_child(_boss_codex_grid)

	# 5. Persistent MVP Badges Trophy Case
	var mvp_card := PanelContainer.new()
	mvp_card.name = "CareerMvpTrophyCard"
	mvp_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 9, 10, 8, GhibliUI.VELLUM_ALT, 1))
	tab_career.add_child(mvp_card)
	_career_mvp_box = VBoxContainer.new()
	_career_mvp_box.name = "CareerMvpTrophyBox"
	_career_mvp_box.add_theme_constant_override("separation", 5)
	mvp_card.add_child(_career_mvp_box)

	# 6. Career & Exploration Milestones Progress List
	var ms_card := PanelContainer.new()
	ms_card.name = "CareerMilestonesCard"
	ms_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.SAGE_EMERALD, 9, 10, 8, GhibliUI.VELLUM_ALT, 1))
	tab_career.add_child(ms_card)
	_career_milestones_box = VBoxContainer.new()
	_career_milestones_box.name = "CareerMilestonesBox"
	_career_milestones_box.add_theme_constant_override("separation", 5)
	ms_card.add_child(_career_milestones_box)

	var cdx_hdr := Label.new()
	cdx_hdr.text = GameConfig.tr_ui("career_codex_hdr")
	_i18n_ctrls["career_codex_hdr"] = cdx_hdr
	cdx_hdr.add_theme_font_size_override("font_size", 14)
	cdx_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	tab_career.add_child(cdx_hdr)

	_codex_grid = GridContainer.new()
	_codex_grid.name = "MythicCodexGrid"
	_codex_grid.columns = 2
	_codex_grid.add_theme_constant_override("h_separation", 8)
	_codex_grid.add_theme_constant_override("v_separation", 8)
	tab_career.add_child(_codex_grid)
	var leg_mult := float(GameConfig.RARITY_TIERS[3]["mult"])
	for cid in ["warrior", "mage", "assassin", "hunter"]:
		var cdef: Dictionary = GameConfig.CLASSES[cid]
		var acc: Color = cdef["color"]
		var cp := PanelContainer.new()
		cp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cp.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 8, 8, 6, GhibliUI.VELLUM_ALT, 1))
		_codex_grid.add_child(cp)
		var ch := HBoxContainer.new()
		ch.add_theme_constant_override("separation", 6)
		cp.add_child(ch)
		var wic := TextureRect.new()
		wic.custom_minimum_size = Vector2(32, 32)
		wic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		wic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		wic.texture = _load_ui_icon("weapon_%s" % cid)
		ch.add_child(wic)
		var cvb := VBoxContainer.new()
		cvb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cvb.add_theme_constant_override("separation", 1)
		ch.add_child(cvb)
		var wn := Label.new()
		wn.text = String(cdef.get("mythic_weapon_name", cdef["weapon_name"]))
		wn.clip_text = true
		wn.add_theme_font_size_override("font_size", 12)
		wn.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		cvb.add_child(wn)
		var wd := Label.new()
		wd.text = "%s • %d DMG ★★★★" % [String(cdef["title"]), int(round(float(cdef["damage"]) * leg_mult))]
		wd.add_theme_font_size_override("font_size", 12)
		wd.add_theme_color_override("font_color", acc.darkened(0.22))
		cvb.add_child(wd)

	var hist_card := PanelContainer.new()
	hist_card.name = "CareerHistoryCard"
	hist_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 8, 10, 8, GhibliUI.VELLUM_ALT, 1))
	tab_career.add_child(hist_card)
	var hist_outer := VBoxContainer.new()
	hist_outer.add_theme_constant_override("separation", 4)
	hist_card.add_child(hist_outer)
	var hist_hdr := Label.new()
	_career_history_hdr = hist_hdr
	hist_hdr.text = GameConfig.tr_ui("career_history_fmt") % GameConfig.CAREER_HISTORY_MAX
	hist_hdr.add_theme_font_size_override("font_size", 12)
	hist_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	hist_outer.add_child(hist_hdr)
	var hist_scroll := ScrollContainer.new()
	hist_scroll.name = "CareerHistoryScroll"
	hist_scroll.follow_focus = true
	hist_scroll.custom_minimum_size = Vector2(0, 132)
	hist_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	hist_outer.add_child(hist_scroll)
	_history_box = VBoxContainer.new()
	_history_box.name = "CareerHistoryBox"
	_history_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_history_box.add_theme_constant_override("separation", 3)
	hist_scroll.add_child(_history_box)

	var jump_set_btn := Button.new()
	_career_goto_settings_btn = jump_set_btn
	jump_set_btn.text = GameConfig.tr_ui("career_goto_settings")
	jump_set_btn.custom_minimum_size = Vector2(0, 36)
	jump_set_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(jump_set_btn, "slate", 8, 12, 6)
	jump_set_btn.pressed.connect(func(): select_lobby_tab("settings", true))
	tab_career.add_child(jump_set_btn)

	# === TAB 5: DEDICATED SETTINGS (Controls, Audio & Graphics) ===
	var tab_settings := VBoxContainer.new()
	tab_settings.name = "TabSettings"
	tab_settings.visible = false
	tab_settings.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tab_settings.add_theme_constant_override("separation", 9)
	drawer_vb.add_child(tab_settings)
	_tab_panels["settings"] = tab_settings

	_settings_section_hdr = _make_section_header(GameConfig.tr_ui("settings_title"))
	tab_settings.add_child(_settings_section_hdr)

	var ctrl_hdr := Label.new()
	ctrl_hdr.text = GameConfig.tr_ui("settings_controls_hdr")
	_i18n_ctrls["settings_controls_hdr"] = ctrl_hdr
	ctrl_hdr.add_theme_font_size_override("font_size", 14)
	ctrl_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	tab_settings.add_child(ctrl_hdr)

	var sens_row := HBoxContainer.new()
	sens_row.add_theme_constant_override("separation", 8)
	tab_settings.add_child(sens_row)
	var sens_lbl := Label.new()
	sens_lbl.text = GameConfig.tr_ui("settings_mouse_sens")
	_i18n_ctrls["settings_mouse_sens"] = sens_lbl
	sens_lbl.custom_minimum_size = Vector2(96, 0)
	sens_lbl.add_theme_font_size_override("font_size", 13)
	sens_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sens_row.add_child(sens_lbl)
	_sens_slider = HSlider.new()
	_sens_slider.name = "MouseSensitivitySlider"
	_sens_slider.min_value = 33.0
	_sens_slider.max_value = 250.0
	_sens_slider.step = 1.0
	_sens_slider.value = clampf(roundf((GameConfig.mouse_sensitivity / GameConfig.DEFAULT_MOUSE_SENSITIVITY) * 100.0), 33.0, 250.0)
	_sens_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_sens_slider, false)
	sens_row.add_child(_sens_slider)
	_sens_pct_lbl = Label.new()
	_sens_pct_lbl.name = "MouseSensitivityValueLabel"
	_sens_pct_lbl.text = "%d%% (%.2fx)" % [int(round(_sens_slider.value)), _sens_slider.value / 100.0]
	_sens_pct_lbl.custom_minimum_size = Vector2(88, 0)
	_sens_pct_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_sens_pct_lbl.add_theme_font_size_override("font_size", 12)
	_sens_pct_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sens_row.add_child(_sens_pct_lbl)
	_sens_slider.value_changed.connect(func(v: float):
		GameConfig.set_mouse_sensitivity((v / 100.0) * GameConfig.DEFAULT_MOUSE_SENSITIVITY, false)
		if is_instance_valid(_sens_pct_lbl):
			_sens_pct_lbl.text = "%d%% (%.2fx)" % [int(round(v)), v / 100.0]
	)
	_sens_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_mouse_sensitivity((_sens_slider.value / 100.0) * GameConfig.DEFAULT_MOUSE_SENSITIVITY, true)
	)

	var sens_rst_row := HBoxContainer.new()
	sens_rst_row.add_theme_constant_override("separation", 8)
	tab_settings.add_child(sens_rst_row)
	var sens_hint := Label.new()
	sens_hint.text = GameConfig.tr_ui("settings_sens_hint")
	_i18n_ctrls["settings_sens_hint"] = sens_hint
	sens_hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	sens_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sens_hint.add_theme_font_size_override("font_size", 12)
	sens_hint.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	sens_rst_row.add_child(sens_hint)
	var sens_rst_btn := Button.new()
	sens_rst_btn.text = "↺ 100%"
	sens_rst_btn.custom_minimum_size = Vector2(68, 28)
	sens_rst_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(sens_rst_btn, "parchment", 7, 6, 3)
	sens_rst_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.set_mouse_sensitivity(GameConfig.DEFAULT_MOUSE_SENSITIVITY, true)
		_sync_sensitivity_ui_controls()
	)
	sens_rst_row.add_child(sens_rst_btn)

	tab_settings.add_child(HSeparator.new())

	var qol_card := PanelContainer.new()
	qol_card.name = "GameplayQolCard"
	qol_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	qol_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 10, 10, 8, GhibliUI.PARCHMENT_CARD, 2))
	tab_settings.add_child(qol_card)

	var qol_vb := VBoxContainer.new()
	qol_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	qol_vb.add_theme_constant_override("separation", 7)
	qol_card.add_child(qol_vb)

	var qol_hdr := Label.new()
	qol_hdr.text = GameConfig.tr_ui("settings_qol_hdr")
	_i18n_ctrls["settings_qol_hdr"] = qol_hdr
	qol_hdr.add_theme_font_size_override("font_size", 13)
	qol_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	qol_vb.add_child(qol_hdr)

	var ch_top_row := HBoxContainer.new()
	ch_top_row.add_theme_constant_override("separation", 10)
	qol_vb.add_child(ch_top_row)

	_crosshair_preview = LobbyCrosshairPreview.new()
	_crosshair_preview.name = "LobbyCrosshairPreview"
	_crosshair_preview.custom_minimum_size = Vector2(72, 72)
	_crosshair_preview.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	ch_top_row.add_child(_crosshair_preview)

	var ch_ctrl_vb := VBoxContainer.new()
	ch_ctrl_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ch_ctrl_vb.add_theme_constant_override("separation", 6)
	ch_top_row.add_child(ch_ctrl_vb)

	var ch_style_row := HBoxContainer.new()
	ch_style_row.add_theme_constant_override("separation", 6)
	ch_ctrl_vb.add_child(ch_style_row)
	var ch_style_lbl := Label.new()
	ch_style_lbl.text = GameConfig.tr_ui("settings_xhair_style")
	_i18n_ctrls["settings_xhair_style"] = ch_style_lbl
	ch_style_lbl.custom_minimum_size = Vector2(60, 0)
	ch_style_lbl.add_theme_font_size_override("font_size", 12)
	ch_style_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	ch_style_row.add_child(ch_style_lbl)
	_crosshair_style_opt = OptionButton.new()
	_crosshair_style_opt.name = "LobbyCrosshairStyleOpt"
	_crosshair_style_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_crosshair_style_opt.custom_minimum_size = Vector2(0, 30)
	_crosshair_style_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_crosshair_style_opt, false)
	var ch_styles := ["classic", "dot", "star", "cross"]
	for csi in range(ch_styles.size()):
		var cs_id: String = String(ch_styles[csi])
		_crosshair_style_opt.add_item(GameConfig.get_localized_preset_label("crosshair_style", cs_id), csi)
		_crosshair_style_opt.set_item_metadata(csi, cs_id)
	_crosshair_style_opt.item_selected.connect(func(idx: int):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.set_crosshair_style(String(_crosshair_style_opt.get_item_metadata(idx)), true)
	)
	ch_style_row.add_child(_crosshair_style_opt)

	var ch_col_row := HBoxContainer.new()
	ch_col_row.add_theme_constant_override("separation", 6)
	ch_ctrl_vb.add_child(ch_col_row)
	var ch_col_lbl := Label.new()
	ch_col_lbl.text = GameConfig.tr_ui("settings_xhair_color")
	_i18n_ctrls["settings_xhair_color"] = ch_col_lbl
	ch_col_lbl.custom_minimum_size = Vector2(60, 0)
	ch_col_lbl.add_theme_font_size_override("font_size", 12)
	ch_col_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	ch_col_row.add_child(ch_col_lbl)
	_crosshair_color_buttons.clear()
	_crosshair_color_styles.clear()
	for cid in ["cream", "emerald", "cyan", "gold", "coral"]:
		var cval: Color = GameConfig.CROSSHAIR_COLORS[cid]
		var is_csel: bool = (cid == GameConfig.crosshair_color_id)
		var swb := Button.new()
		swb.name = "CrosshairColorSwatch_%s" % cid
		swb.text = "✓" if is_csel else ""
		swb.tooltip_text = GameConfig.get_localized_preset_label("crosshair_color", cid)
		swb.custom_minimum_size = Vector2(28, 28)
		swb.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		swb.add_theme_font_size_override("font_size", 12)
		var csb := GhibliUI.make_parchment_style(
			GhibliUI.HONEY_GOLD if is_csel else GhibliUI.CARVED_WOOD,
			14, 0, 0, cval, 3 if is_csel else 1
		)
		csb.shadow_size = 3 if is_csel else 1
		csb.shadow_offset = Vector2(0, 1)
		var chov := csb.duplicate() as StyleBoxFlat
		chov.bg_color = cval.lightened(0.10)
		chov.border_color = GhibliUI.HONEY_GOLD
		chov.set_border_width_all(3)
		swb.add_theme_stylebox_override("normal", csb)
		swb.add_theme_stylebox_override("hover", chov)
		swb.add_theme_stylebox_override("pressed", csb)
		swb.add_theme_stylebox_override("focus", chov)
		var cluma: float = cval.r * 0.299 + cval.g * 0.587 + cval.b * 0.114
		var c_fg: Color = GhibliUI.INK_ESPRESSO if cluma > 0.62 else GhibliUI.CREAM_TEXT
		var c_out: Color = Color(0.98, 0.95, 0.89, 0.90) if cluma > 0.62 else GhibliUI.OUTLINE_DARK
		swb.add_theme_color_override("font_color", c_fg)
		swb.add_theme_color_override("font_hover_color", c_fg)
		swb.add_theme_color_override("font_pressed_color", c_fg)
		swb.add_theme_color_override("font_outline_color", c_out)
		swb.add_theme_constant_override("outline_size", 2)
		var chosen_cid: String = cid
		swb.pressed.connect(func():
			AudioManager.play_sfx("ui_click", -6.0)
			GameConfig.set_crosshair_color(chosen_cid, true)
		)
		ch_col_row.add_child(swb)
		_crosshair_color_buttons[cid] = swb
		_crosshair_color_styles[cid] = csb

	var fov_row := HBoxContainer.new()
	fov_row.add_theme_constant_override("separation", 8)
	qol_vb.add_child(fov_row)
	var fov_lbl := Label.new()
	fov_lbl.text = GameConfig.tr_ui("settings_fov")
	_i18n_ctrls["settings_fov"] = fov_lbl
	fov_lbl.custom_minimum_size = Vector2(96, 0)
	fov_lbl.add_theme_font_size_override("font_size", 12)
	fov_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	fov_row.add_child(fov_lbl)
	_fov_slider = HSlider.new()
	_fov_slider.name = "LobbyFovSlider"
	_fov_slider.min_value = GameConfig.MIN_BASE_FOV
	_fov_slider.max_value = GameConfig.MAX_BASE_FOV
	_fov_slider.step = 1.0
	_fov_slider.value = clampf(roundf(GameConfig.base_fov), GameConfig.MIN_BASE_FOV, GameConfig.MAX_BASE_FOV)
	_fov_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_fov_slider, false)
	fov_row.add_child(_fov_slider)
	_fov_val_lbl = Label.new()
	_fov_val_lbl.name = "LobbyFovValueLabel"
	_fov_val_lbl.text = "%d°" % int(round(_fov_slider.value))
	_fov_val_lbl.custom_minimum_size = Vector2(44, 0)
	_fov_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_fov_val_lbl.add_theme_font_size_override("font_size", 12)
	_fov_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	fov_row.add_child(_fov_val_lbl)
	_fov_slider.value_changed.connect(func(v: float):
		GameConfig.set_base_fov(v, true)
		if is_instance_valid(_fov_val_lbl):
			_fov_val_lbl.text = "%d°" % int(round(v))
	)
	_fov_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_base_fov(_fov_slider.value, true)
	)

	var dmg_row := HBoxContainer.new()
	dmg_row.add_theme_constant_override("separation", 8)
	qol_vb.add_child(dmg_row)
	var dmg_lbl := Label.new()
	dmg_lbl.text = GameConfig.tr_ui("settings_dmg_scale")
	_i18n_ctrls["settings_dmg_scale"] = dmg_lbl
	dmg_lbl.custom_minimum_size = Vector2(96, 0)
	dmg_lbl.add_theme_font_size_override("font_size", 12)
	dmg_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	dmg_row.add_child(dmg_lbl)
	_dmg_scale_slider = HSlider.new()
	_dmg_scale_slider.name = "LobbyDmgScaleSlider"
	_dmg_scale_slider.min_value = 75.0
	_dmg_scale_slider.max_value = 140.0
	_dmg_scale_slider.step = 1.0
	_dmg_scale_slider.value = clampf(roundf(GameConfig.damage_number_scale * 100.0), 75.0, 140.0)
	_dmg_scale_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_dmg_scale_slider, false)
	dmg_row.add_child(_dmg_scale_slider)
	_dmg_scale_val_lbl = Label.new()
	_dmg_scale_val_lbl.name = "LobbyDmgScaleValueLabel"
	_dmg_scale_val_lbl.text = "%d%%" % int(round(_dmg_scale_slider.value))
	_dmg_scale_val_lbl.custom_minimum_size = Vector2(44, 0)
	_dmg_scale_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_dmg_scale_val_lbl.add_theme_font_size_override("font_size", 12)
	_dmg_scale_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	dmg_row.add_child(_dmg_scale_val_lbl)
	_dmg_scale_slider.value_changed.connect(func(v: float):
		GameConfig.set_damage_number_scale(v / 100.0, true)
		if is_instance_valid(_dmg_scale_val_lbl):
			_dmg_scale_val_lbl.text = "%d%%" % int(round(v))
	)
	_dmg_scale_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_damage_number_scale(_dmg_scale_slider.value / 100.0, true)
	)

	var uis_row := HBoxContainer.new()
	uis_row.name = "LobbyUIScaleRow"
	uis_row.add_theme_constant_override("separation", 8)
	qol_vb.add_child(uis_row)
	var uis_lbl := Label.new()
	uis_lbl.text = GameConfig.tr_ui("settings_ui_scale")
	_i18n_ctrls["settings_ui_scale"] = uis_lbl
	uis_lbl.custom_minimum_size = Vector2(96, 0)
	uis_lbl.add_theme_font_size_override("font_size", 12)
	uis_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	uis_row.add_child(uis_lbl)
	_ui_scale_slider = HSlider.new()
	_ui_scale_slider.name = "LobbyUIScaleSlider"
	_ui_scale_slider.min_value = 100.0
	_ui_scale_slider.max_value = 125.0
	_ui_scale_slider.step = 5.0
	_ui_scale_slider.value = clampf(roundf(GameConfig.ui_scale * 100.0), 100.0, 125.0)
	_ui_scale_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_ui_scale_slider, false)
	uis_row.add_child(_ui_scale_slider)
	_ui_scale_val_lbl = Label.new()
	_ui_scale_val_lbl.name = "LobbyUIScaleValueLabel"
	_ui_scale_val_lbl.text = "%d%%" % int(round(_ui_scale_slider.value))
	_ui_scale_val_lbl.custom_minimum_size = Vector2(44, 0)
	_ui_scale_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_ui_scale_val_lbl.add_theme_font_size_override("font_size", 12)
	_ui_scale_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	uis_row.add_child(_ui_scale_val_lbl)
	_ui_scale_slider.value_changed.connect(func(v: float):
		GameConfig.set_ui_scale(v / 100.0, true)
		if is_instance_valid(_ui_scale_val_lbl):
			_ui_scale_val_lbl.text = "%d%%" % int(round(v))
	)
	_ui_scale_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_ui_scale(_ui_scale_slider.value / 100.0, true)
	)

	var sh_row := HBoxContainer.new()
	sh_row.add_theme_constant_override("separation", 6)
	qol_vb.add_child(sh_row)
	_shake_lbl = Label.new()
	_shake_lbl.text = GameConfig.tr_keyed("Screen Shake (Motion)", "แรงกล้องสั่น (ลดเวียนหัว)")
	_shake_lbl.custom_minimum_size = Vector2(142, 0)
	_shake_lbl.add_theme_font_size_override("font_size", 12)
	_shake_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sh_row.add_child(_shake_lbl)
	_shake_slider = HSlider.new()
	_shake_slider.name = "LobbyScreenShakeSlider"
	_shake_slider.min_value = 0.0
	_shake_slider.max_value = 100.0
	_shake_slider.step = 10.0
	_shake_slider.value = clampf(roundf(GameConfig.screen_shake_scale * 100.0), 0.0, 100.0)
	_shake_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_shake_slider, false)
	sh_row.add_child(_shake_slider)
	_shake_val_lbl = Label.new()
	_shake_val_lbl.name = "LobbyScreenShakeValueLabel"
	_shake_val_lbl.text = "%d%%" % int(round(_shake_slider.value))
	_shake_val_lbl.custom_minimum_size = Vector2(44, 0)
	_shake_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_shake_val_lbl.add_theme_font_size_override("font_size", 12)
	_shake_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	sh_row.add_child(_shake_val_lbl)
	_shake_slider.value_changed.connect(func(v: float):
		GameConfig.set_screen_shake_scale(v / 100.0, true)
		if is_instance_valid(_shake_val_lbl):
			_shake_val_lbl.text = "%d%%" % int(round(v))
	)
	_shake_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_screen_shake_scale(_shake_slider.value / 100.0, true)
	)

	var qol_tog_row1 := HBoxContainer.new()
	qol_tog_row1.add_theme_constant_override("separation", 6)
	qol_vb.add_child(qol_tog_row1)
	_auto_pickup_check = CheckButton.new()
	_auto_pickup_check.name = "LobbyAutoPickupCheck"
	_auto_pickup_check.text = "เก็บของอัตโนมัติ (Auto-Pickup)"
	_auto_pickup_check.button_pressed = GameConfig.auto_pickup_enabled
	_auto_pickup_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_auto_pickup_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_auto_pickup_check, false)
	_auto_pickup_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.set_auto_pickup_enabled(on, true)
	)
	qol_tog_row1.add_child(_auto_pickup_check)

	_invert_y_check = CheckButton.new()
	_invert_y_check.name = "LobbyInvertYCheck"
	_invert_y_check.text = "กลับแกน Y (Invert Y)"
	_invert_y_check.button_pressed = GameConfig.invert_y
	_invert_y_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_invert_y_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_invert_y_check, false)
	_invert_y_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.set_invert_y(on, true)
	)
	qol_tog_row1.add_child(_invert_y_check)

	var qol_tog_row2 := HBoxContainer.new()
	qol_tog_row2.add_theme_constant_override("separation", 6)
	qol_vb.add_child(qol_tog_row2)
	_perf_hud_check = CheckButton.new()
	_perf_hud_check.name = "LobbyPerfHudCheck"
	_perf_hud_check.text = "แสดง FPS & Perf HUD"
	_perf_hud_check.button_pressed = GameConfig.show_perf_hud
	_perf_hud_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_perf_hud_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_perf_hud_check, false)
	_perf_hud_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.set_show_perf_hud(on, true)
	)
	qol_tog_row2.add_child(_perf_hud_check)
	_hud_minimal_check = CheckButton.new()
	_hud_minimal_check.name = "LobbyHudMinimalCheck"
	_hud_minimal_check.text = GameConfig.tr_ui("settings_hud_minimal")
	_hud_minimal_check.tooltip_text = GameConfig.tr_keyed("Keep only HP/Armor, skills & minimap on screen; other info appears when needed", "แสดงแค่เลือด/เกราะ สกิล และมินิแมป ที่เหลือโผล่เมื่อจำเป็น")
	_hud_minimal_check.button_pressed = GameConfig.hud_minimal
	_hud_minimal_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_hud_minimal_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_hud_minimal_check, false)
	_hud_minimal_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.set_hud_minimal(on, true)
	)
	qol_tog_row2.add_child(_hud_minimal_check)

	_gameplay_reset_btn = Button.new()
	_gameplay_reset_btn.name = "LobbyGameplayResetBtn"
	_gameplay_reset_btn.text = "↺ รีเซ็ตค่าเกมเพลย์"
	_gameplay_reset_btn.custom_minimum_size = Vector2(138, 28)
	_gameplay_reset_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_gameplay_reset_btn, "parchment", 7, 8, 4)
	_gameplay_reset_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		GameConfig.reset_gameplay_settings(true)
	)
	qol_tog_row2.add_child(_gameplay_reset_btn)

	# Round 93 Full Gamepad / Controller Configuration Card (Sensitivity, Deadzone, Invert Y, Vibration & Glyph Style)
	var gp_card := PanelContainer.new()
	gp_card.name = "GamepadSettingsCard"
	gp_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gp_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 10, 10, 8, GhibliUI.PARCHMENT_CARD, 2))
	tab_settings.add_child(gp_card)
	var gp_vb := VBoxContainer.new()
	gp_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	gp_vb.add_theme_constant_override("separation", 6)
	gp_card.add_child(gp_vb)
	var gp_top := HBoxContainer.new()
	gp_top.add_theme_constant_override("separation", 8)
	gp_vb.add_child(gp_top)
	_gp_section_hdr = Label.new()
	_gp_section_hdr.name = "GamepadSettingsHeader"
	_gp_section_hdr.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_gp_section_hdr.add_theme_font_size_override("font_size", 13)
	_gp_section_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gp_top.add_child(_gp_section_hdr)
	_gp_status_lbl = Label.new()
	_gp_status_lbl.name = "GamepadStatusBadge"
	_gp_status_lbl.add_theme_font_size_override("font_size", 12)
	_gp_status_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	gp_top.add_child(_gp_status_lbl)

	var gp_sens_row := HBoxContainer.new()
	gp_sens_row.add_theme_constant_override("separation", 6)
	gp_vb.add_child(gp_sens_row)
	_gp_sens_lbl = Label.new()
	_gp_sens_lbl.custom_minimum_size = Vector2(124, 0)
	_gp_sens_lbl.add_theme_font_size_override("font_size", 12)
	_gp_sens_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gp_sens_row.add_child(_gp_sens_lbl)
	_gp_sens_slider = HSlider.new()
	_gp_sens_slider.name = "GamepadSensitivitySlider"
	_gp_sens_slider.min_value = 30.0
	_gp_sens_slider.max_value = 250.0
	_gp_sens_slider.step = 5.0
	_gp_sens_slider.value = clampf(roundf(GameConfig.gamepad_sensitivity * 100.0), 30.0, 250.0)
	_gp_sens_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_gp_sens_slider, false)
	gp_sens_row.add_child(_gp_sens_slider)
	_gp_sens_val_lbl = Label.new()
	_gp_sens_val_lbl.custom_minimum_size = Vector2(46, 0)
	_gp_sens_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_gp_sens_val_lbl.add_theme_font_size_override("font_size", 12)
	_gp_sens_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gp_sens_row.add_child(_gp_sens_val_lbl)
	_gp_sens_slider.value_changed.connect(func(v: float):
		GameConfig.set_gamepad_sensitivity(v / 100.0, false)
		if is_instance_valid(_gp_sens_val_lbl):
			_gp_sens_val_lbl.text = "%d%%" % int(round(v))
	)
	_gp_sens_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_gamepad_sensitivity(_gp_sens_slider.value / 100.0, true)
	)

	var gp_dz_row := HBoxContainer.new()
	gp_dz_row.add_theme_constant_override("separation", 6)
	gp_vb.add_child(gp_dz_row)
	_gp_dz_lbl = Label.new()
	_gp_dz_lbl.custom_minimum_size = Vector2(124, 0)
	_gp_dz_lbl.add_theme_font_size_override("font_size", 12)
	_gp_dz_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gp_dz_row.add_child(_gp_dz_lbl)
	_gp_dz_slider = HSlider.new()
	_gp_dz_slider.name = "GamepadDeadzoneSlider"
	_gp_dz_slider.min_value = 8.0
	_gp_dz_slider.max_value = 35.0
	_gp_dz_slider.step = 1.0
	_gp_dz_slider.value = clampf(roundf(GameConfig.gamepad_deadzone * 100.0), 8.0, 35.0)
	_gp_dz_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_gp_dz_slider, false)
	gp_dz_row.add_child(_gp_dz_slider)
	_gp_dz_val_lbl = Label.new()
	_gp_dz_val_lbl.custom_minimum_size = Vector2(46, 0)
	_gp_dz_val_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_gp_dz_val_lbl.add_theme_font_size_override("font_size", 12)
	_gp_dz_val_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gp_dz_row.add_child(_gp_dz_val_lbl)
	_gp_dz_slider.value_changed.connect(func(v: float):
		GameConfig.set_gamepad_deadzone(v / 100.0, false)
		if is_instance_valid(_gp_dz_val_lbl):
			_gp_dz_val_lbl.text = "%d%%" % int(round(v))
	)
	_gp_dz_slider.drag_ended.connect(func(_changed: bool):
		GameConfig.set_gamepad_deadzone(_gp_dz_slider.value / 100.0, true)
	)

	var gp_glyph_row := HBoxContainer.new()
	gp_glyph_row.add_theme_constant_override("separation", 8)
	gp_vb.add_child(gp_glyph_row)
	_gp_glyph_lbl = Label.new()
	_gp_glyph_lbl.custom_minimum_size = Vector2(124, 0)
	_gp_glyph_lbl.add_theme_font_size_override("font_size", 12)
	_gp_glyph_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gp_glyph_row.add_child(_gp_glyph_lbl)
	_gp_glyph_opt = OptionButton.new()
	_gp_glyph_opt.name = "GamepadGlyphOption"
	_gp_glyph_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_gp_glyph_opt.custom_minimum_size = Vector2(0, 30)
	_gp_glyph_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_gp_glyph_opt, false)
	for gi in range(GameConfig.GAMEPAD_GLYPH_STYLES.size()):
		var g_id: String = String(GameConfig.GAMEPAD_GLYPH_STYLES[gi])
		_gp_glyph_opt.add_item(g_id.capitalize(), gi)
		_gp_glyph_opt.set_item_metadata(gi, g_id)
	_gp_glyph_opt.item_selected.connect(func(idx: int):
		var chosen := String(_gp_glyph_opt.get_item_metadata(idx))
		GameConfig.set_gamepad_glyph_style(chosen, true)
		AudioManager.play_sfx("gamepad_confirm_click", -6.0)
	)
	gp_glyph_row.add_child(_gp_glyph_opt)

	var gp_tog_row := HBoxContainer.new()
	gp_tog_row.add_theme_constant_override("separation", 6)
	gp_vb.add_child(gp_tog_row)
	_gp_invert_check = CheckButton.new()
	_gp_invert_check.name = "GamepadInvertYCheck"
	_gp_invert_check.button_pressed = GameConfig.gamepad_invert_y
	_gp_invert_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_gp_invert_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_gp_invert_check, false)
	_gp_invert_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("gamepad_confirm_click", -6.0)
		GameConfig.set_gamepad_invert_y(on, true)
	)
	gp_tog_row.add_child(_gp_invert_check)
	_gp_vib_check = CheckButton.new()
	_gp_vib_check.name = "GamepadVibrationCheck"
	_gp_vib_check.button_pressed = GameConfig.gamepad_vibration
	_gp_vib_check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_gp_vib_check.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_check_style(_gp_vib_check, false)
	_gp_vib_check.toggled.connect(func(on: bool):
		AudioManager.play_sfx("gamepad_confirm_click", -6.0)
		GameConfig.set_gamepad_vibration(on, true)
	)
	gp_tog_row.add_child(_gp_vib_check)
	_sync_gamepad_ui_controls()
	_refresh_gamepad_ui_labels()

	# Round 80 Full Accessibility Suite: Colorblind Palettes, Core-UI EN/TH Toggle & Interactive Keybind Remapper!
	var a11y_card := PanelContainer.new()
	a11y_card.name = "LobbyAccessibilityPanel"
	a11y_card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	a11y_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.SKY_CERULEAN, 10, 10, 8, GhibliUI.PARCHMENT_CARD, 2))
	tab_settings.add_child(a11y_card)

	var a11y_vb := VBoxContainer.new()
	a11y_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	a11y_vb.add_theme_constant_override("separation", 7)
	a11y_card.add_child(a11y_vb)

	_a11y_section_hdr = Label.new()
	_a11y_section_hdr.name = "LobbyAccessibilityHeader"
	_a11y_section_hdr.text = GameConfig.tr_ui("settings_accessibility")
	_a11y_section_hdr.add_theme_font_size_override("font_size", 13)
	_a11y_section_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	a11y_vb.add_child(_a11y_section_hdr)

	var cb_row := HBoxContainer.new()
	cb_row.name = "LobbyColorblindRow"
	cb_row.add_theme_constant_override("separation", 8)
	a11y_vb.add_child(cb_row)
	_cb_lbl = Label.new()
	_cb_lbl.text = GameConfig.tr_ui("cb_label")
	_cb_lbl.custom_minimum_size = Vector2(148, 0)
	_cb_lbl.add_theme_font_size_override("font_size", 12)
	_cb_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	cb_row.add_child(_cb_lbl)
	_colorblind_opt = OptionButton.new()
	_colorblind_opt.name = "LobbyColorblindOption"
	_colorblind_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_colorblind_opt.custom_minimum_size = Vector2(0, 30)
	_colorblind_opt.fit_to_longest_item = false
	_colorblind_opt.clip_text = true
	_colorblind_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_colorblind_opt, false)
	for ci in range(GameConfig.COLORBLIND_MODES.size()):
		var cmode := String(GameConfig.COLORBLIND_MODES[ci])
		var cpal: Dictionary = GameConfig.COLORBLIND_PALETTES.get(cmode, {}) as Dictionary
		_colorblind_opt.add_item(String(cpal.get("label_th", cmode.capitalize())), ci)
		_colorblind_opt.set_item_metadata(ci, cmode)
	_colorblind_opt.item_selected.connect(func(idx: int):
		var chosen := String(_colorblind_opt.get_item_metadata(idx))
		GameConfig.set_colorblind_mode(chosen, true)
		AudioManager.play_sfx("accessibility_palette_chime", -5.0)
	)
	cb_row.add_child(_colorblind_opt)

	var lang_row := HBoxContainer.new()
	lang_row.name = "LobbyLanguageRow"
	lang_row.add_theme_constant_override("separation", 8)
	a11y_vb.add_child(lang_row)
	_lang_lbl = Label.new()
	_lang_lbl.text = GameConfig.tr_ui("lang_label")
	_lang_lbl.custom_minimum_size = Vector2(148, 0)
	_lang_lbl.add_theme_font_size_override("font_size", 12)
	_lang_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	lang_row.add_child(_lang_lbl)
	_lang_opt = OptionButton.new()
	_lang_opt.name = "LobbyLanguageOption"
	_lang_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_lang_opt.custom_minimum_size = Vector2(0, 30)
	_lang_opt.fit_to_longest_item = false
	_lang_opt.clip_text = true
	_lang_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_lang_opt, false)
	_lang_opt.add_item("[TH] ไทย (Thai)", 0)
	_lang_opt.set_item_metadata(0, "th")
	_lang_opt.add_item("[EN] English", 1)
	_lang_opt.set_item_metadata(1, "en")
	_lang_opt.item_selected.connect(func(idx: int):
		var chosen_lang := String(_lang_opt.get_item_metadata(idx))
		GameConfig.set_ui_language(chosen_lang, true)
		AudioManager.play_sfx("language_switch_chime", -4.5)
	)
	lang_row.add_child(_lang_opt)

	var kb_hdr_row := HBoxContainer.new()
	kb_hdr_row.add_theme_constant_override("separation", 8)
	a11y_vb.add_child(kb_hdr_row)
	_keybind_hdr_lbl = Label.new()
	_keybind_hdr_lbl.text = GameConfig.tr_ui("keybind_header")
	_keybind_hdr_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_keybind_hdr_lbl.add_theme_font_size_override("font_size", 12)
	_keybind_hdr_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	kb_hdr_row.add_child(_keybind_hdr_lbl)
	_keybind_reset_btn = Button.new()
	_keybind_reset_btn.name = "LobbyKeybindResetBtn"
	_keybind_reset_btn.text = GameConfig.tr_ui("keybind_reset")
	_keybind_reset_btn.custom_minimum_size = Vector2(128, 26)
	_keybind_reset_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_keybind_reset_btn, "parchment", 6, 8, 3)
	_keybind_reset_btn.pressed.connect(func():
		_listening_keybind_action = ""
		GameConfig.reset_keybinds_to_default(true)
		if _keybind_swap_lbl != null and is_instance_valid(_keybind_swap_lbl):
			_keybind_swap_lbl.visible = false
		AudioManager.play_sfx("ui_click", -5.0)
	)
	kb_hdr_row.add_child(_keybind_reset_btn)

	_keybind_swap_lbl = Label.new()
	_keybind_swap_lbl.name = "LobbyKeybindSwapNoticeLabel"
	_keybind_swap_lbl.visible = false
	_keybind_swap_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_keybind_swap_lbl.add_theme_font_size_override("font_size", 12)
	_keybind_swap_lbl.add_theme_color_override("font_color", GhibliUI.SKY_CERULEAN.darkened(0.24))
	a11y_vb.add_child(_keybind_swap_lbl)

	var kb_scroll := ScrollContainer.new()
	kb_scroll.name = "LobbyKeybindScroll"
	kb_scroll.follow_focus = true
	kb_scroll.custom_minimum_size = Vector2(0, 170)
	kb_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	a11y_vb.add_child(kb_scroll)
	_keybind_grid = GridContainer.new()
	_keybind_grid.name = "LobbyKeybindGrid"
	_keybind_grid.columns = 2
	_keybind_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_keybind_grid.add_theme_constant_override("h_separation", 8)
	_keybind_grid.add_theme_constant_override("v_separation", 4)
	kb_scroll.add_child(_keybind_grid)
	_keybind_buttons.clear()
	_keybind_labels.clear()
	for kb_row in GameConfig.REBINDABLE_ACTIONS:
		var act_name: String = String(kb_row["action"])
		var kl := Label.new()
		kl.text = String(kb_row.get("th", act_name))
		kl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		kl.clip_text = true
		kl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		kl.add_theme_font_size_override("font_size", 12)
		kl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		_keybind_grid.add_child(kl)
		_keybind_labels[act_name] = kl

		var kbtn := Button.new()
		kbtn.name = "KeybindBtn_%s" % act_name
		kbtn.text = "[%s]" % GameConfig.get_action_key_label(act_name)
		kbtn.custom_minimum_size = Vector2(96, 26)
		kbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(kbtn, "parchment", 6, 6, 3)
		kbtn.pressed.connect(func():
			_listening_keybind_action = act_name
			_refresh_keybind_buttons()
			AudioManager.play_sfx("ui_click", -6.0)
		)
		_keybind_grid.add_child(kbtn)
		_keybind_buttons[act_name] = kbtn

	_sync_gameplay_ui_controls()

	tab_settings.add_child(HSeparator.new())

	_audio_section_hdr = Label.new()
	_audio_section_hdr.text = GameConfig.tr_ui("settings_audio")
	_audio_section_hdr.add_theme_font_size_override("font_size", 14)
	_audio_section_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	tab_settings.add_child(_audio_section_hdr)

	var m_row := HBoxContainer.new()
	m_row.add_theme_constant_override("separation", 10)
	tab_settings.add_child(m_row)
	var m_lbl := Label.new()
	m_lbl.text = GameConfig.tr_ui("settings_master_vol")
	_i18n_ctrls["settings_master_vol"] = m_lbl
	m_lbl.custom_minimum_size = Vector2(128, 0)
	m_lbl.add_theme_font_size_override("font_size", 13)
	m_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	m_row.add_child(m_lbl)
	_master_slider = HSlider.new()
	_master_slider.min_value = 0.0
	_master_slider.max_value = 100.0
	_master_slider.step = 1.0
	_master_slider.value = roundf(AudioManager.master_volume * 100.0)
	_master_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_master_slider, false)
	m_row.add_child(_master_slider)
	_master_pct_lbl = Label.new()
	_master_pct_lbl.text = "%d%%" % int(_master_slider.value)
	_master_pct_lbl.custom_minimum_size = Vector2(42, 0)
	_master_pct_lbl.add_theme_font_size_override("font_size", 13)
	_master_pct_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	m_row.add_child(_master_pct_lbl)
	_master_slider.value_changed.connect(func(v: float):
		AudioManager.set_master_volume(v / 100.0, true)
		if is_instance_valid(_master_pct_lbl):
			_master_pct_lbl.text = "%d%%" % int(round(v))
	)
	_master_slider.drag_ended.connect(func(_changed: bool):
		AudioManager.set_master_volume(_master_slider.value / 100.0, true)
	)

	var s_row := HBoxContainer.new()
	s_row.add_theme_constant_override("separation", 10)
	tab_settings.add_child(s_row)
	var s_lbl := Label.new()
	s_lbl.text = GameConfig.tr_ui("settings_sfx_vol")
	_i18n_ctrls["settings_sfx_vol"] = s_lbl
	s_lbl.custom_minimum_size = Vector2(128, 0)
	s_lbl.add_theme_font_size_override("font_size", 13)
	s_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	s_row.add_child(s_lbl)
	_sfx_slider = HSlider.new()
	_sfx_slider.min_value = 0.0
	_sfx_slider.max_value = 100.0
	_sfx_slider.step = 1.0
	_sfx_slider.value = roundf(AudioManager.sfx_volume * 100.0)
	_sfx_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_sfx_slider, false)
	s_row.add_child(_sfx_slider)
	_sfx_pct_lbl = Label.new()
	_sfx_pct_lbl.text = "%d%%" % int(_sfx_slider.value)
	_sfx_pct_lbl.custom_minimum_size = Vector2(42, 0)
	_sfx_pct_lbl.add_theme_font_size_override("font_size", 13)
	_sfx_pct_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	s_row.add_child(_sfx_pct_lbl)
	_sfx_slider.value_changed.connect(func(v: float):
		AudioManager.set_sfx_volume(v / 100.0, true)
		if is_instance_valid(_sfx_pct_lbl):
			_sfx_pct_lbl.text = "%d%%" % int(round(v))
	)
	_sfx_slider.drag_ended.connect(func(_changed: bool):
		AudioManager.set_sfx_volume(_sfx_slider.value / 100.0, true)
	)

	var bgm_row := HBoxContainer.new()
	bgm_row.add_theme_constant_override("separation", 10)
	tab_settings.add_child(bgm_row)
	var bgm_lbl := Label.new()
	bgm_lbl.text = GameConfig.tr_ui("settings_bgm_vol")
	_i18n_ctrls["settings_bgm_vol"] = bgm_lbl
	bgm_lbl.custom_minimum_size = Vector2(128, 0)
	bgm_lbl.add_theme_font_size_override("font_size", 13)
	bgm_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	bgm_row.add_child(bgm_lbl)
	_music_slider = HSlider.new()
	_music_slider.name = "MusicVolumeSlider"
	_music_slider.min_value = 0.0
	_music_slider.max_value = 100.0
	_music_slider.step = 1.0
	_music_slider.value = roundf(AudioManager.music_volume * 100.0)
	_music_slider.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	GhibliUI.apply_slider_style(_music_slider, false)
	bgm_row.add_child(_music_slider)
	_music_pct_lbl = Label.new()
	_music_pct_lbl.text = "%d%%" % int(_music_slider.value)
	_music_pct_lbl.custom_minimum_size = Vector2(42, 0)
	_music_pct_lbl.add_theme_font_size_override("font_size", 13)
	_music_pct_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	bgm_row.add_child(_music_pct_lbl)
	_music_slider.value_changed.connect(func(v: float):
		AudioManager.set_music_volume(v / 100.0, true)
		if is_instance_valid(_music_pct_lbl):
			_music_pct_lbl.text = "%d%%" % int(round(v))
	)
	_music_slider.drag_ended.connect(func(_changed: bool):
		AudioManager.set_music_volume(_music_slider.value / 100.0, true)
	)

	var dev_row := HBoxContainer.new()
	dev_row.add_theme_constant_override("separation", 8)
	tab_settings.add_child(dev_row)
	var dev_lbl := Label.new()
	dev_lbl.text = GameConfig.tr_ui("settings_audio_dev")
	_i18n_ctrls["settings_audio_dev"] = dev_lbl
	dev_lbl.custom_minimum_size = Vector2(128, 0)
	dev_lbl.add_theme_font_size_override("font_size", 13)
	dev_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	dev_row.add_child(dev_lbl)
	_audio_dev_opt = OptionButton.new()
	_audio_dev_opt.name = "AudioOutputDeviceOption"
	_audio_dev_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_audio_dev_opt.clip_text = true
	GhibliUI.apply_option_style(_audio_dev_opt, false)
	var avail_devs := AudioManager.get_available_output_devices()
	var sel_dev_idx := 0
	for di in range(avail_devs.size()):
		var dname: String = avail_devs[di]
		_audio_dev_opt.add_item(GameConfig.tr_keyed("🔊 Windows Default", "🔊 ค่าเริ่มต้น Windows (Default)") if dname == "Default" else dname, di)
		_audio_dev_opt.set_item_metadata(di, dname)
		if dname == AudioManager.output_device:
			sel_dev_idx = di
	_audio_dev_opt.select(sel_dev_idx)
	dev_row.add_child(_audio_dev_opt)

	var test_row := HBoxContainer.new()
	test_row.add_theme_constant_override("separation", 8)
	tab_settings.add_child(test_row)
	_test_audio_btn = Button.new()
	_test_audio_btn.name = "TestAudioBtn"
	_test_audio_btn.text = GameConfig.tr_ui("settings_test_sound")
	_test_audio_btn.custom_minimum_size = Vector2(190, 32)
	GhibliUI.apply_button_style(_test_audio_btn, "primary_gold", 8, 12, 6)
	test_row.add_child(_test_audio_btn)
	_audio_status_lbl = Label.new()
	_audio_status_lbl.text = GameConfig.tr_keyed("Output: %s", "ช่องเสียง: %s") % AudioManager.output_device
	_audio_status_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_audio_status_lbl.clip_text = true
	_audio_status_lbl.add_theme_font_size_override("font_size", 12)
	_audio_status_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	test_row.add_child(_audio_status_lbl)

	_audio_dev_opt.item_selected.connect(func(idx: int):
		var chosen := String(_audio_dev_opt.get_item_metadata(idx))
		AudioManager.set_output_device(chosen, true)
		_audio_status_lbl.text = GameConfig.tr_keyed("Switched output: %s", "เปลี่ยนช่องเสียง: %s") % AudioManager.output_device
		AudioManager.play_test_sound()
	)
	_test_audio_btn.pressed.connect(func():
		AudioManager.play_test_sound()
		_audio_status_lbl.text = GameConfig.tr_keyed("🎵 Playing test sound -> %s", "🎵 กำลังเล่นเสียงทดสอบ -> %s") % AudioManager.output_device
	)

	tab_settings.add_child(HSeparator.new())

	var gfx_hdr := Label.new()
	gfx_hdr.text = GameConfig.tr_ui("settings_gfx_hdr")
	_i18n_ctrls["settings_gfx_hdr"] = gfx_hdr
	gfx_hdr.add_theme_font_size_override("font_size", 14)
	gfx_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	tab_settings.add_child(gfx_hdr)

	var gfx_row := HBoxContainer.new()
	gfx_row.add_theme_constant_override("separation", 8)
	tab_settings.add_child(gfx_row)
	_bloom_check = CheckButton.new()
	_bloom_check.name = "LobbyBloomCheck"
	_bloom_check.text = "✨ Bloom"
	_bloom_check.button_pressed = GameConfig.bloom_enabled
	_bloom_check.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_check_style(_bloom_check, false)
	_bloom_check.toggled.connect(func(on: bool):
		GameConfig.bloom_enabled = on
		GameConfig.save_settings()
		_apply_stage_graphics()
	)
	gfx_row.add_child(_bloom_check)

	var sq_lbl := Label.new()
	sq_lbl.text = GameConfig.tr_ui("settings_shadow")
	_i18n_ctrls["settings_shadow"] = sq_lbl
	sq_lbl.add_theme_font_size_override("font_size", 13)
	sq_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	gfx_row.add_child(sq_lbl)
	_shadow_opt = OptionButton.new()
	_shadow_opt.name = "LobbyShadowOption"
	_shadow_opt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_shadow_opt.custom_minimum_size = Vector2(0, 32)
	_shadow_opt.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_option_style(_shadow_opt, false)
	var sq_list := ["high", "medium", "low"]
	var sel_sq := 0
	for si in range(sq_list.size()):
		var sq_id: String = String(sq_list[si])
		_shadow_opt.add_item(GameConfig.get_localized_preset_label("shadow", sq_id))
		_shadow_opt.set_item_metadata(si, sq_id)
		if sq_id == GameConfig.shadow_quality:
			sel_sq = si
	_shadow_opt.select(sel_sq)
	_shadow_opt.item_selected.connect(func(idx: int):
		GameConfig.shadow_quality = String(_shadow_opt.get_item_metadata(idx))
		GameConfig.save_settings()
		_apply_stage_graphics()
	)
	gfx_row.add_child(_shadow_opt)

	# 3. Prominent Bottom-Right Storybook Dynamic PLAY CTA Button
	_play_cta_wrap = Control.new()
	_play_cta_wrap.name = "PlaySoloCta"
	_play_cta_wrap.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_play_cta_wrap.offset_left = -312
	_play_cta_wrap.offset_top = -124
	_play_cta_wrap.offset_right = -20
	_play_cta_wrap.offset_bottom = -58
	add_child(_play_cta_wrap)

	var cta_bg := ColorRect.new()
	cta_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cta_mat = ShaderMaterial.new()
	_cta_mat.shader = ITEM_CARD_SHADER
	_cta_mat.set_shader_parameter("rarity_color", GhibliUI.HONEY_GOLD)
	_cta_mat.set_shader_parameter("bg_dark", Color(0.56, 0.36, 0.10, 0.96))
	_cta_mat.set_shader_parameter("shimmer_strength", 0.88)
	cta_bg.material = _cta_mat
	_play_cta_wrap.add_child(cta_bg)

	var cta_rim := PanelContainer.new()
	cta_rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_cta_sb = GhibliUI.make_parchment_style(GhibliUI.BRASS_BRIGHT, 12, 12, 8, Color(0.72, 0.48, 0.14, 0.25), 2)
	cta_rim.add_theme_stylebox_override("panel", _cta_sb)
	_play_cta_wrap.add_child(cta_rim)

	_cta_lbl = Label.new()
	_cta_lbl.name = "PlayCtaLabel"
	_cta_lbl.text = "⚔️  เริ่มเกม (BATTLE ROYALE)"
	_cta_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_cta_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	_cta_lbl.add_theme_font_size_override("font_size", 18)
	_cta_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(_cta_lbl, true, 3)
	cta_rim.add_child(_cta_lbl)

	var solo_btn := Button.new()
	_play_cta_btn = solo_btn
	solo_btn.name = "PlaySoloCtaButton"
	solo_btn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	solo_btn.flat = true
	solo_btn.focus_mode = Control.FOCUS_ALL
	solo_btn.add_theme_stylebox_override("focus", GamepadUiNavigator.make_focus_ring_style(12))
	solo_btn.mouse_entered.connect(func(): _cta_mat.set_shader_parameter("hover_boost", 1.0))
	solo_btn.mouse_exited.connect(func():
		if not solo_btn.has_focus():
			_cta_mat.set_shader_parameter("hover_boost", 0.0)
	)
	solo_btn.focus_entered.connect(func():
		if _cta_mat != null:
			_cta_mat.set_shader_parameter("hover_boost", 1.0)
	)
	solo_btn.focus_exited.connect(func():
		if _cta_mat != null:
			_cta_mat.set_shader_parameter("hover_boost", 0.0)
	)
	solo_btn.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -4.0)
		GameConfig.player_name = _name_edit.text.strip_edges() if not _name_edit.text.strip_edges().is_empty() else "Hero"
		var bots_to_spawn := 0 if GameConfig.match_pace == "explore" else int(_bot_spin.value)
		NetworkManager.start_solo(bots_to_spawn)
	)
	_play_cta_wrap.add_child(solo_btn)
	var cta_path := solo_btn.get_path()
	for edge_ctrl in [
		_mode_buttons.get("explore", null),
		_solo_rival_duel_btn,
		_class_buttons.get("mage", null),
		_class_buttons.get("hunter", null),
		_surprise_realm_btn
	]:
		if edge_ctrl is Control and is_instance_valid(edge_ctrl):
			(edge_ctrl as Control).focus_neighbor_right = cta_path
	if _mode_buttons.has("br") and is_instance_valid(_mode_buttons["br"]):
		solo_btn.focus_neighbor_left = (_mode_buttons["br"] as Control).get_path()
	if _solo_rival_duel_btn != null and is_instance_valid(_solo_rival_duel_btn):
		solo_btn.focus_neighbor_top = _solo_rival_duel_btn.get_path()

	# 4. Subtle bottom-right turntable hint pill
	_hint_pill = PanelContainer.new()
	_hint_pill.set_anchors_preset(Control.PRESET_BOTTOM_RIGHT)
	_hint_pill.offset_left = -312
	_hint_pill.offset_top = -50
	_hint_pill.offset_right = -20
	_hint_pill.offset_bottom = -18
	_hint_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hint_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 8, 1, 1, 10, 4))
	add_child(_hint_pill)
	var hint_lbl := Label.new()
	_hint_lbl = hint_lbl
	_refresh_lobby_hint_label()
	hint_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint_lbl.add_theme_font_size_override("font_size", 12)
	hint_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(hint_lbl, true, 2)
	_hint_pill.add_child(hint_lbl)

	# 5. Floating Top-Right 3D Studio Control Bar (Visible in Locker / Photo Mode!)
	_locker_studio_bar = PanelContainer.new()
	_locker_studio_bar.name = "LockerStudioBar"
	_locker_studio_bar.visible = false
	_locker_studio_bar.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_locker_studio_bar.offset_left = -568
	_locker_studio_bar.offset_top = 72
	_locker_studio_bar.offset_right = -18
	_locker_studio_bar.offset_bottom = 112
	_locker_studio_bar.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 10, 2, 1, 8, 4))
	add_child(_locker_studio_bar)
	var st_h := HBoxContainer.new()
	st_h.add_theme_constant_override("separation", 5)
	_locker_studio_bar.add_child(st_h)

	_studio_spin_btn = Button.new()
	_studio_spin_btn.name = "StudioSpinFreezeBtn"
	_studio_spin_btn.text = GameConfig.tr_keyed("⏸️ Freeze", "⏸️ หยุดหมุน")
	_studio_spin_btn.custom_minimum_size = Vector2(92, 28)
	_studio_spin_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_studio_spin_btn, "slate", 7, 8, 4)
	_studio_spin_btn.pressed.connect(func(): toggle_locker_spin_freeze(true))
	st_h.add_child(_studio_spin_btn)

	var flip_btn := Button.new()
	_studio_flip_btn = flip_btn
	flip_btn.name = "StudioFlipViewBtn"
	flip_btn.text = "🔄 180°"
	flip_btn.tooltip_text = GameConfig.tr_keyed("Flip front / back view instantly", "หมุนดูหน้า-หลังทันที")
	flip_btn.custom_minimum_size = Vector2(68, 28)
	flip_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(flip_btn, "slate", 7, 7, 4)
	flip_btn.pressed.connect(func(): flip_stage_view(true))
	st_h.add_child(flip_btn)

	for tod_spec in [
		["morning", GameConfig.tr_keyed("☀️ Day", "☀️ เช้า")],
		["sunset", GameConfig.tr_keyed("🌅 Dusk", "🌅 เย็น")],
		["twilight", GameConfig.tr_keyed("🌙 Night", "🌙 ค่ำ")]
	]:
		var tid: String = String(tod_spec[0])
		var tbtn := Button.new()
		tbtn.name = "StudioLightBtn_%s" % tid
		tbtn.text = String(tod_spec[1])
		tbtn.custom_minimum_size = Vector2(64, 28)
		tbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(tbtn, "primary_gold" if tid == _stage_lighting_id else "slate", 7, 7, 4)
		tbtn.pressed.connect(func(): set_stage_lighting_preset(tid, true))
		st_h.add_child(tbtn)
		_studio_tod_buttons[tid] = tbtn

	var rst_zoom := Button.new()
	_studio_rst_zoom_btn = rst_zoom
	rst_zoom.name = "StudioResetZoomBtn"
	rst_zoom.text = "🔍 1x"
	rst_zoom.tooltip_text = GameConfig.tr_keyed("Reset camera zoom", "รีเซ็ตระยะซูมกล้อง")
	rst_zoom.custom_minimum_size = Vector2(56, 28)
	rst_zoom.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(rst_zoom, "slate", 7, 6, 4)
	rst_zoom.pressed.connect(func(): reset_stage_zoom(true))
	st_h.add_child(rst_zoom)

	_studio_photo_btn = Button.new()
	_studio_photo_btn.name = "StudioPhotoModeBtn"
	_studio_photo_btn.text = GameConfig.tr_keyed("📷 Full View", "📷 ชมเต็มจอ")
	_studio_photo_btn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_studio_photo_btn.custom_minimum_size = Vector2(90, 28)
	_studio_photo_btn.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(_studio_photo_btn, "slate", 7, 8, 4)
	_studio_photo_btn.pressed.connect(func(): toggle_locker_photo_mode(true))
	st_h.add_child(_studio_photo_btn)

	# 6. Floating Bottom Inspector Pill (Clear of Left Drawer & Bottom-Right CTA at 1280x720+)
	_locker_inspector_pill = PanelContainer.new()
	_locker_inspector_pill.name = "LockerInspectorPill"
	_locker_inspector_pill.visible = false
	_locker_inspector_pill.anchor_left = 0.0
	_locker_inspector_pill.anchor_top = 1.0
	_locker_inspector_pill.anchor_right = 1.0
	_locker_inspector_pill.anchor_bottom = 1.0
	_locker_inspector_pill.offset_left = 516
	_locker_inspector_pill.offset_top = -54
	_locker_inspector_pill.offset_right = -302
	_locker_inspector_pill.offset_bottom = -18
	_locker_inspector_pill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_locker_inspector_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.BRASS, 10, 3, 1, 12, 5))
	add_child(_locker_inspector_pill)
	_locker_inspector_lbl = Label.new()
	_locker_inspector_lbl.name = "LockerInspectorLabel"
	_locker_inspector_lbl.clip_text = true
	_locker_inspector_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_locker_inspector_lbl.add_theme_font_size_override("font_size", 12)
	_locker_inspector_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	GhibliUI.apply_ink_shadow(_locker_inspector_lbl, true, 2)
	_locker_inspector_pill.add_child(_locker_inspector_lbl)

	# 7. Floating Photo-Mode Exit Pill
	_photo_exit_pill = PanelContainer.new()
	_photo_exit_pill.name = "LockerPhotoExitPill"
	_photo_exit_pill.visible = false
	_photo_exit_pill.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	_photo_exit_pill.offset_left = 24
	_photo_exit_pill.offset_top = -64
	_photo_exit_pill.offset_right = 264
	_photo_exit_pill.offset_bottom = -18
	_photo_exit_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 10, 2, 2, 8, 6))
	add_child(_photo_exit_pill)
	var exit_btn := Button.new()
	_photo_exit_btn = exit_btn
	exit_btn.text = GameConfig.tr_keyed("✨ Back to Locker", "✨ กลับหน้าแต่งตัว")
	exit_btn.custom_minimum_size = Vector2(216, 34)
	exit_btn.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(exit_btn, "primary_gold", 8, 12, 6)
	exit_btn.pressed.connect(func(): toggle_locker_photo_mode(true))
	_photo_exit_pill.add_child(exit_btn)

	# 8. Dismissible 15-Second First-Match Quick Guide Card (Top-Right Sky, clear of Hero Stage!)
	_onboarding_card = PanelContainer.new()
	_onboarding_card.name = "FirstMatchGuideCard"
	_onboarding_card.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	_onboarding_card.offset_left = -356
	_onboarding_card.offset_top = 74
	_onboarding_card.offset_right = -18
	_onboarding_card.offset_bottom = 290
	_onboarding_card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 12, 14, 10, Color(0.976, 0.949, 0.894, 0.96), 2))
	add_child(_onboarding_card)
	var og_vb := VBoxContainer.new()
	og_vb.add_theme_constant_override("separation", 6)
	_onboarding_card.add_child(og_vb)
	var og_hdr_row := HBoxContainer.new()
	og_hdr_row.add_theme_constant_override("separation", 6)
	og_vb.add_child(og_hdr_row)
	var og_title := Label.new()
	_guide_title_lbl = og_title
	og_title.text = GameConfig.tr_ui("guide_15s_title")
	og_title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	og_title.add_theme_font_size_override("font_size", 14)
	og_title.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	og_hdr_row.add_child(og_title)
	var og_x := Button.new()
	og_x.text = "✕"
	og_x.custom_minimum_size = Vector2(26, 24)
	og_x.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(og_x, "slate", 6, 4, 2)
	og_x.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		_guide_dismissed = true
		_onboarding_card.visible = false
	)
	og_hdr_row.add_child(og_x)

	_guide_step_labels.clear()
	for step_key in ["guide_15s_step1", "guide_15s_step2", "guide_15s_step3"]:
		var sl := Label.new()
		sl.text = GameConfig.tr_ui(step_key)
		sl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		sl.add_theme_font_size_override("font_size", 12)
		sl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		og_vb.add_child(sl)
		_guide_step_labels.append(sl)

	var og_ok := Button.new()
	_guide_ok_btn = og_ok
	og_ok.name = "FirstMatchGuideDismissBtn"
	og_ok.text = GameConfig.tr_ui("guide_15s_ok")
	og_ok.custom_minimum_size = Vector2(0, 30)
	og_ok.add_theme_font_size_override("font_size", 12)
	GhibliUI.apply_button_style(og_ok, "primary_gold", 8, 10, 4)
	og_ok.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -5.0)
		_guide_dismissed = true
		_onboarding_card.visible = false
	)
	og_vb.add_child(og_ok)

	if NetworkManager != null and (NetworkManager.pending_lobby_tab == "lan" or (NetworkManager.is_networked and NetworkManager._is_in_lobby)):
		NetworkManager.pending_lobby_tab = ""
		select_lobby_tab("lan", false)
		if _host_box != null:
			_host_box.visible = (multiplayer.multiplayer_peer == null or multiplayer.is_server())
		if _status_lbl != null and not NetworkManager.last_room_preserved_notice.is_empty():
			_status_lbl.text = NetworkManager.last_room_preserved_notice
		_on_lobby_updated()
	else:
		select_lobby_tab("play", false)
	_apply_core_ui_language()
	_sync_sensitivity_ui_controls()
	_rebuild_wardrobe_presets()


func _on_solo_rival_duel_clicked() -> void:
	AudioManager.play_sfx("ui_click", -4.0)
	GameConfig.player_name = _name_edit.text.strip_edges() if (_name_edit != null and not _name_edit.text.strip_edges().is_empty()) else GameConfig.player_name
	NetworkManager.start_solo_rival_duel()


func _on_leave_lan_room_clicked() -> void:
	AudioManager.play_sfx("ui_click", -5.0)
	_lan_force_start_mode = ""
	_lan_force_start_msec = 0
	NetworkManager.leave_game()
	if _host_box != null:
		_host_box.visible = false
	if _status_lbl != null:
		_status_lbl.text = GameConfig.tr_ui("lan_status_left")
	_on_lobby_updated()


func _try_start_hosted_lan_match(mode: String, bot_total: int, pace_override: String = "") -> bool:
	if not NetworkManager.is_networked or not multiplayer.is_server():
		return false
	if mode == "duel_1v1" and NetworkManager.players.size() != 2:
		AudioManager.play_sfx("ui_click", -5.0)
		if _status_lbl != null:
			_status_lbl.text = GameConfig.tr_ui("lan_status_duel_need2" if NetworkManager.players.size() < 2 else "lan_status_duel_max2")
		return false
	var ver_warn := NetworkManager.get_version_mismatch_text()
	if ver_warn != "":
		AudioManager.play_sfx("ui_click", -5.0)
		if _status_lbl != null:
			_status_lbl.text = ver_warn
		return false
	var launch_key := mode if pace_override.is_empty() else ("%s:%s" % [mode, pace_override])
	if NetworkManager.players.size() >= 2 and not NetworkManager.are_all_players_ready():
		var now_ms := Time.get_ticks_msec()
		if _lan_force_start_mode != launch_key or (now_ms - _lan_force_start_msec) > 6000:
			_lan_force_start_mode = launch_key
			_lan_force_start_msec = now_ms
			var unready_names := NetworkManager.get_unready_player_names()
			AudioManager.play_sfx("ui_click", -4.0)
			if _status_lbl != null:
				_status_lbl.text = GameConfig.tr_ui("lan_status_unready_fmt") % ", ".join(unready_names)
			return false
	_lan_force_start_mode = ""
	_lan_force_start_msec = 0
	if not pace_override.is_empty():
		GameConfig.match_pace = pace_override
	NetworkManager.start_hosted_match(mode, bot_total)
	return true


func _on_copy_lan_ip_clicked() -> void:
	var local_ips := NetworkManager.get_local_lan_ips()
	var best_ip := String(local_ips[0]) if not local_ips.is_empty() else "127.0.0.1"
	DisplayServer.clipboard_set(best_ip)
	AudioManager.play_sfx("ui_click", -5.0)
	if _status_lbl != null and is_instance_valid(_status_lbl):
		_status_lbl.text = GameConfig.tr_ui("lan_copied_ip_fmt") % best_ip


func _on_ready_state_changed(_players_dict: Dictionary) -> void:
	_refresh_lan_ready_and_ping_ui()


func _on_rtt_ping_updated(_rtt_ms: int) -> void:
	_refresh_lan_ping_badge()


func _refresh_lan_ping_badge() -> void:
	if _lan_ping_badge_lbl == null or not is_instance_valid(_lan_ping_badge_lbl):
		return
	var host_fallback := GameConfig.tr_ui("lan_ping_host", "🟢 โฮสต์ (0ms)")
	var qinfo := {"rtt_ms": 0, "tier": "excellent", "label": host_fallback, "label_th": "🟢 โฮสต์ (0ms)"}
	if NetworkManager != null and NetworkManager.has_method("get_connection_quality_info"):
		var raw_q: Variant = NetworkManager.call("get_connection_quality_info")
		if raw_q is Dictionary:
			qinfo = raw_q as Dictionary
	_lan_ping_badge_lbl.text = String(qinfo.get("label", qinfo.get("label_th", host_fallback)))
	var tier := String(qinfo.get("tier", "excellent"))
	var col := Color(0.45, 0.96, 0.68)
	if tier == "good":
		col = GhibliUI.HONEY_GOLD
	elif tier == "poor":
		col = Color(1.0, 0.48, 0.44)
	_lan_ping_badge_lbl.add_theme_color_override("font_color", col)


func _refresh_lan_ready_and_ping_ui() -> void:
	_refresh_lan_ping_badge()
	if _lan_ready_btn != null and is_instance_valid(_lan_ready_btn):
		var is_r := NetworkManager.local_ready if NetworkManager != null else false
		_lan_ready_btn.text = GameConfig.tr_ui("lan_ready_btn_on") if is_r else GameConfig.tr_ui("lan_ready_btn")
		GhibliUI.apply_button_style(_lan_ready_btn, "sage" if is_r else "cerulean", 8, 10, 6)
	if _lan_ready_status_lbl != null and is_instance_valid(_lan_ready_status_lbl):
		if NetworkManager == null or NetworkManager.players.is_empty():
			_lan_ready_status_lbl.text = GameConfig.tr_ui("lan_ready_empty")
			_lan_ready_status_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
		else:
			var pids := NetworkManager.players.keys()
			pids.sort()
			var r_lines: PackedStringArray = PackedStringArray()
			var ready_cnt := 0
			for pid in pids:
				var info_raw: Variant = NetworkManager.players[pid]
				var info: Dictionary = info_raw as Dictionary if (info_raw is Dictionary) else {}
				var p_ready := bool(info.get("ready", false))
				if p_ready:
					ready_cnt += 1
				var mark := "✅" if p_ready else "⏳"
				var role_tag := "Host" if int(pid) == 1 else "Peer"
				var pname := String(info.get("name", "Player %s" % str(pid)))
				var state_str := GameConfig.tr_ui("lan_ready_state_yes") if p_ready else GameConfig.tr_ui("lan_ready_state_no")
				r_lines.append("%s %s (%s) — %s" % [mark, pname, role_tag, state_str])
			var all_ok := NetworkManager.are_all_players_ready() if NetworkManager.has_method("are_all_players_ready") else (ready_cnt == pids.size())
			var hdr := (GameConfig.tr_ui("lan_ready_all_fmt") % [ready_cnt, pids.size()]) if (all_ok and pids.size() >= 2) else (GameConfig.tr_ui("lan_ready_cnt_fmt") % [ready_cnt, pids.size()])
			_lan_ready_status_lbl.text = "%s\n%s" % [hdr, "\n".join(r_lines)]
			_lan_ready_status_lbl.add_theme_color_override("font_color", Color(0.45, 0.96, 0.68) if (all_ok and pids.size() >= 2) else GhibliUI.CREAM_TEXT)


func _on_host_clicked() -> void:
	_stop_lan_discovery_safe()
	GameConfig.player_name = _name_edit.text.strip_edges() if not _name_edit.text.strip_edges().is_empty() else "Host"
	var err := NetworkManager.host_game(GameConfig.DEFAULT_PORT)
	if err != OK:
		_status_lbl.text = GameConfig.tr_ui("lan_status_host_err_fmt") % err
		return
	if _lan_ip_info_lbl != null and is_instance_valid(_lan_ip_info_lbl):
		var ips := ", ".join(NetworkManager.get_local_lan_ips())
		_lan_ip_info_lbl.text = GameConfig.tr_ui("lan_ip_info_fmt") % [ips, GameConfig.DEFAULT_PORT]
	_join_box.visible = false
	_host_box.visible = true
	_status_lbl.text = GameConfig.tr_ui("lan_status_host_ok")
	_on_lobby_updated()


func _on_join_clicked() -> void:
	var ip := _ip_edit.text.strip_edges() if _ip_edit != null else ""
	if ip.is_empty():
		if _status_lbl != null:
			_status_lbl.text = GameConfig.tr_ui("lan_status_ip_empty")
		if not _lan_scanning:
			toggle_lan_discovery(false)
		return
	_stop_lan_discovery_safe()
	GameConfig.player_name = _name_edit.text.strip_edges() if not _name_edit.text.strip_edges().is_empty() else "Partner"
	var err := NetworkManager.join_game(ip, GameConfig.port if GameConfig.port > 0 else GameConfig.DEFAULT_PORT)
	if err != OK:
		_status_lbl.text = GameConfig.tr_ui("lan_status_join_err_fmt") % err
	else:
		_status_lbl.text = GameConfig.tr_ui("lan_status_connecting_fmt") % ip


func _on_connected() -> void:
	_status_lbl.text = GameConfig.tr_ui("lan_status_connected")
	_on_lobby_updated()


func _on_conn_failed(reason: String) -> void:
	_status_lbl.text = reason


func _on_lobby_updated() -> void:
	if _lobby_lbl == null:
		return
	var lines: PackedStringArray = PackedStringArray()
	var sorted_pids := NetworkManager.players.keys()
	sorted_pids.sort()
	for pid in sorted_pids:
		var info: Dictionary = NetworkManager.players[pid]
		var role_tag := "👑 Host" if int(pid) == 1 else "🤝 Peer"
		var ready_tag := "✅" if bool(info.get("ready", false)) else "⏳"
		var g_str := GameConfig.tr_ui("lan_gender_f") if info.get("gender", "female") == "female" else GameConfig.tr_ui("lan_gender_m")
		var c_str := String(GameConfig.CLASSES.get(info.get("class_id", "warrior"), {}).get("title", "Hero"))
		var s_str := String(GameConfig.SKINS.get(info.get("skin_id", "royal_azure"), {}).get("title", "Royal Azure"))
		var m_id := String(info.get("mount_skin", "royal_chestnut"))
		var m_str := String(GameConfig.MOUNT_SKINS.get(m_id, {}).get("title", "Royal Warhorse")).split(" (")[0]
		lines.append("%s %s %s — %s (%s) • %s • 🐎 %s" % [ready_tag, role_tag, info["name"], c_str, g_str, s_str, m_str])
	if _lan_ready_lbl != null:
		if lines.is_empty():
			_lan_ready_lbl.text = GameConfig.tr_ui("lan_not_in_room")
			_lan_ready_lbl.add_theme_color_override("font_color", GhibliUI.HONEY_GOLD)
		elif lines.size() >= 2:
			var all_r := NetworkManager.are_all_players_ready()
			_lan_ready_lbl.text = (GameConfig.tr_ui("lan_badge_all_ready_fmt") % lines.size()) if all_r else (GameConfig.tr_ui("lan_badge_wait_ready_fmt") % lines.size())
			_lan_ready_lbl.add_theme_color_override("font_color", Color(0.45, 0.96, 0.68) if all_r else GhibliUI.HONEY_GOLD)
		else:
			_lan_ready_lbl.text = GameConfig.tr_ui("lan_badge_wait_peer_fmt") % lines.size()
			_lan_ready_lbl.add_theme_color_override("font_color", GhibliUI.HONEY_GOLD)
	var roster_txt: String = (GameConfig.tr_ui("lan_roster_fmt") % [lines.size(), "\n".join(lines)]) if not lines.is_empty() else GameConfig.tr_ui("lan_roster_empty")
	if not lines.is_empty():
		var room_mod_id: String = NetworkManager.synced_lobby_modifier if NetworkManager.is_remote_lan_client() else GameConfig.active_realm_modifier
		if RealmModifierService.is_custom(room_mod_id):
			var is_en_lb := (GameConfig.ui_language == "en")
			roster_txt += "\n✨ %s: %s — %s" % [GameConfig.tr_keyed("Room Rules", "กฎห้อง"), RealmModifierService.get_localized_name(room_mod_id, is_en_lb), RealmModifierService.get_localized_desc(room_mod_id, is_en_lb)]
	var ver_warn := NetworkManager.get_version_mismatch_text()
	if ver_warn != "":
		roster_txt = "%s\n%s" % [ver_warn, roster_txt]
		if _status_lbl != null:
			_status_lbl.text = ver_warn
	elif _status_lbl != null and _status_lbl.text.begins_with("⚠️"):
		_status_lbl.text = ""  # the mismatched player left or updated
	_lobby_lbl.text = roster_txt
	if NetworkManager.is_remote_lan_client():
		_refresh_realm_modifier_ui()
	if _lan_leave_btn != null and is_instance_valid(_lan_leave_btn):
		_lan_leave_btn.disabled = (not NetworkManager.is_networked and NetworkManager.players.is_empty())
	_refresh_lan_ready_and_ping_ui()


func _on_game_starting() -> void:
	_stop_lan_discovery_safe()
	MatchLoader.transition_to_scene(get_tree(), "res://scenes/game_world.tscn", true)


func select_locker_category(cat_id: String, play_sfx: bool = true) -> void:
	if _locker_grid == null:
		return
	_active_locker_cat = cat_id
	if cat_id != "back" and _locker_filter_chip in ["arm_waist", "wings_back"]:
		_locker_filter_chip = "all"
	if cat_id != "hair" and _locker_filter_chip in ["cute", "cool"]:
		_locker_filter_chip = "all"
	if cat_id == "hair" and _locker_filter_chip in ["arm_waist", "wings_back", "ghibli"]:
		_locker_filter_chip = "all"
	_sync_locker_filter_chip_styles()
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	_cancel_or_revert_hover_preview()

	for cid in _locker_cat_buttons.keys():
		var cbtn := _locker_cat_buttons[cid] as Button
		if is_instance_valid(cbtn):
			GhibliUI.apply_button_style(cbtn, "primary_gold" if cid == cat_id else "parchment", 7, 5, 4)
	if _locker_themes_btn != null and is_instance_valid(_locker_themes_btn):
		GhibliUI.apply_button_style(_locker_themes_btn, "primary_gold" if cat_id == "themes" else "cerulean", 8, 10, 5)

	var show_grid := (cat_id in ["outfit", "hair", "back", "head", "chicken", "mount"])
	_locker_grid.visible = show_grid
	if _locker_themes_wrap != null:
		_locker_themes_wrap.visible = (cat_id == "themes")
	if _locker_skin_wrap != null:
		_locker_skin_wrap.visible = (cat_id == "skin")
	if _locker_emote_wrap != null:
		_locker_emote_wrap.visible = (cat_id == "emote")
	var show_search := (show_grid or cat_id == "skin")
	if _locker_search_edit != null and _locker_search_edit.get_parent() != null:
		(_locker_search_edit.get_parent() as Control).visible = show_search
	if _locker_filter_chips_row != null:
		_locker_filter_chips_row.visible = show_grid

	# Smart AAA Camera Auto-Framing per category!
	match cat_id:
		"chicken":
			if _focus_mount:
				toggle_mount_focus()
			if not _focus_chicken:
				toggle_chicken_focus()
			_cam_mode = "chicken"
		"mount":
			if _focus_chicken:
				toggle_chicken_focus()
			if not _focus_mount:
				toggle_mount_focus()
			_cam_mode = "mount_head" if _mount_subtab == "hair" else "mount"
		"head", "hair":
			if _focus_chicken:
				toggle_chicken_focus()
			if _focus_mount:
				toggle_mount_focus()
			_cam_mode = "hero_head"
			_target_pivot_yaw = 0.0
			_has_target_pivot_yaw = true
		"back":
			if _focus_chicken:
				toggle_chicken_focus()
			if _focus_mount:
				toggle_mount_focus()
			_cam_mode = "hero_back"
			_target_pivot_yaw = _get_back_acc_preview_yaw(GameConfig.selected_back_acc)
			_has_target_pivot_yaw = true
		_:
			if _focus_chicken:
				toggle_chicken_focus()
			if _focus_mount:
				toggle_mount_focus()
			_cam_mode = "hero_full"
			_target_pivot_yaw = 0.0
			_has_target_pivot_yaw = true

	_rebuild_locker_context_strip()
	_rebuild_locker_grid()
	_update_locker_inspector_default()


func _set_chicken_subtab(sub_id: String, play_sfx: bool = true) -> void:
	_chicken_subtab = "outfit" if sub_id == "outfit" else "hat"
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	if _active_locker_cat == "chicken":
		_cam_mode = "chicken"
		_target_pivot_yaw = 0.0
		_has_target_pivot_yaw = true
		_rebuild_locker_context_strip()
		_rebuild_locker_grid()
		_update_locker_inspector_default()


func _set_mount_subtab(sub_id: String, play_sfx: bool = true) -> void:
	_mount_subtab = "hair" if sub_id == "hair" else "skin"
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	if _active_locker_cat == "mount":
		_cam_mode = "mount_head" if _mount_subtab == "hair" else "mount"
		_target_pivot_yaw = 0.0
		_has_target_pivot_yaw = true
		_rebuild_locker_context_strip()
		_rebuild_locker_grid()
		_update_locker_inspector_default()


func _rebuild_locker_context_strip() -> void:
	if _locker_context_strip == null:
		return
	# Park _mount_gait_btn safely before clearing container!
	if _mount_gait_btn != null and is_instance_valid(_mount_gait_btn) and _locker_context_strip.is_ancestor_of(_mount_gait_btn):
		_mount_gait_btn.get_parent().remove_child(_mount_gait_btn)
		var compat_node := find_child("LockerCompatOptions", true, false)
		if compat_node != null:
			compat_node.add_child(_mount_gait_btn)
	for ch in _locker_context_strip.get_children():
		_locker_context_strip.remove_child(ch)
		ch.queue_free()
	_locker_gender_buttons.clear()
	_chick_swatch_styles.clear()
	_hair_color_swatch_styles.clear()
	_hair_color_swatch_buttons.clear()
	_skin_tone_swatch_styles.clear()
	_skin_tone_swatch_buttons.clear()
	_chicken_sub_buttons.clear()
	_mount_sub_buttons.clear()
	_chicken_outfit_warn_banner = null
	_chicken_outfit_warn_lbl = null
	_outfit_custom_hair_banner = null
	_outfit_custom_hair_lbl = null
	_hair_color_header_lbl = null
	_skin_tone_header_lbl = null

	if _active_locker_cat == "outfit":
		_locker_context_strip.visible = true
		var gen_row := HBoxContainer.new()
		gen_row.add_theme_constant_override("separation", 6)
		_locker_context_strip.add_child(gen_row)
		for g_pair in [
			["female", GameConfig.tr_keyed("👩 Female (%d Outfits)", "👩 ตัวละครหญิง (%d ชุด)") % GameConfig.OUTFITS["female"].size()],
			["male", GameConfig.tr_keyed("👨 Male (%d Outfits)", "👨 ตัวละครชาย (%d ชุด)") % GameConfig.OUTFITS["male"].size()],
		]:
			var gid := String(g_pair[0])
			var gbtn := Button.new()
			gbtn.name = "LockerGenderBtn_%s" % gid
			gbtn.text = String(g_pair[1])
			gbtn.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			gbtn.custom_minimum_size = Vector2(0, 32)
			gbtn.add_theme_font_size_override("font_size", 12)
			GhibliUI.apply_button_style(gbtn, "primary_gold" if gid == GameConfig.selected_gender else "parchment", 8, 8, 5)
			gbtn.pressed.connect(func():
				AudioManager.play_sfx("ui_click", -6.0)
				GameConfig.selected_gender = gid
				var keep_outfit := false
				for oe in GameConfig.OUTFITS.get(gid, []):
					if String(oe["id"]) == GameConfig.selected_outfit:
						keep_outfit = true
						break
				if not keep_outfit:
					GameConfig.selected_outfit = "class_default"
				_populate_outfits()
				_push_selection_to_net()
				_refresh_class_preview()
				_rebuild_locker_context_strip()
				_rebuild_locker_grid()
			)
			gen_row.add_child(gbtn)
			_locker_gender_buttons[gid] = gbtn
		# Compact Hero Skin Tone Swatch Strip (10 inclusive & Ghibli-curated tones + Classic Default, 100% Free!)
		var st_panel := PanelContainer.new()
		st_panel.name = "HeroSkinToneStripPanel"
		st_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 9, 8, 5, GhibliUI.VELLUM_ALT, 1))
		_locker_context_strip.add_child(st_panel)

		var st_vb := VBoxContainer.new()
		st_vb.add_theme_constant_override("separation", 4)
		st_panel.add_child(st_vb)

		var st_hdr_row := HBoxContainer.new()
		st_hdr_row.add_theme_constant_override("separation", 6)
		st_vb.add_child(st_hdr_row)

		var is_en_st: bool = (GameConfig.ui_language == "en")
		var cur_st_def: Dictionary = GameConfig.get_hero_skin_tone_def(GameConfig.selected_hero_skin_tone)
		var cur_st_lbl_raw: String = String(cur_st_def.get("title_en", cur_st_def.get("title", "Classic Peach"))) if is_en_st else _short_locker_title(String(cur_st_def.get("title", "สีผิวเดิม")))
		_skin_tone_header_lbl = Label.new()
		_skin_tone_header_lbl.name = "HeroSkinToneHeaderLabel"
		_skin_tone_header_lbl.text = ("🎨 Skin Tone: %s" if is_en_st else "🎨 สีผิว: %s") % cur_st_lbl_raw
		_skin_tone_header_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_skin_tone_header_lbl.clip_text = true
		_skin_tone_header_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_skin_tone_header_lbl.add_theme_font_size_override("font_size", 12)
		_skin_tone_header_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		st_hdr_row.add_child(_skin_tone_header_lbl)

		var def_st_def: Dictionary = GameConfig.get_hero_skin_tone_def("outfit_default")
		var def_st_title: String = String(def_st_def.get("title_en", def_st_def.get("title", "Classic Peach"))) if is_en_st else String(def_st_def.get("title", "✨ สีผิวเดิม (Classic Peach)"))
		var is_def_st: bool = (GameConfig.selected_hero_skin_tone == "outfit_default")
		var def_st_btn := Button.new()
		def_st_btn.name = "HeroSkinToneSwatch_outfit_default"
		def_st_btn.text = ("✓ ✨ Default" if is_def_st else "✨ Default") if is_en_st else ("✓ ✨ เดิม" if is_def_st else "✨ เดิม")
		def_st_btn.tooltip_text = ("%s\n(Hover to preview • Click to apply)" if is_en_st else "%s\n(เอาเมาส์ชี้เพื่อลองสีผิวเดิม • คลิกเพื่อใช้งาน)") % def_st_title
		def_st_btn.custom_minimum_size = Vector2(76 if is_en_st else 72, 24)
		def_st_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(def_st_btn, "primary_gold" if is_def_st else "parchment", 12, 8, 2)
		def_st_btn.mouse_entered.connect(func(): _schedule_hover_preview("hero_skin_tone", "outfit_default", def_st_title))
		def_st_btn.mouse_exited.connect(_cancel_or_revert_hover_preview)
		def_st_btn.pressed.connect(func(): _equip_locker_item("hero_skin_tone", "outfit_default"))
		st_hdr_row.add_child(def_st_btn)
		_skin_tone_swatch_buttons["outfit_default"] = def_st_btn

		var st_sw_row := HBoxContainer.new()
		st_sw_row.name = "HeroSkinToneSwatchRow"
		st_sw_row.alignment = BoxContainer.ALIGNMENT_CENTER
		st_sw_row.add_theme_constant_override("separation", 5)
		st_vb.add_child(st_sw_row)

		for st_entry in GameConfig.HERO_SKIN_TONES:
			var stid: String = String(st_entry["id"])
			if stid == "outfit_default":
				continue
			var sttitle: String = String(st_entry.get("title_en", st_entry["title"])) if is_en_st else String(st_entry["title"])
			var stcol: Color = st_entry.get("color", Color(0.99, 0.85, 0.75))
			var is_sel_st: bool = (stid == GameConfig.selected_hero_skin_tone)

			var st_swb := Button.new()
			st_swb.name = "HeroSkinToneSwatch_%s" % stid
			st_swb.text = "✓" if is_sel_st else ""
			st_swb.tooltip_text = ("%s\n(Hover to preview live • Click to apply)" if is_en_st else "%s\n(เอาเมาส์ชี้เพื่อลองสีผิวสดๆ • คลิกเพื่อเปลี่ยนสีผิว)") % sttitle
			st_swb.custom_minimum_size = Vector2(28, 28)
			st_swb.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			st_swb.add_theme_font_size_override("font_size", 15)

			var st_sb := GhibliUI.make_parchment_style(
				GhibliUI.HONEY_GOLD if is_sel_st else GhibliUI.CARVED_WOOD,
				14, 0, 0, stcol, 3 if is_sel_st else 1
			)
			st_sb.shadow_size = 3 if is_sel_st else 1
			st_sb.shadow_offset = Vector2(0, 1)
			var st_hov := st_sb.duplicate() as StyleBoxFlat
			st_hov.bg_color = stcol.lightened(0.08)
			st_hov.border_color = GhibliUI.HONEY_GOLD
			st_hov.set_border_width_all(3)
			st_swb.add_theme_stylebox_override("normal", st_sb)
			st_swb.add_theme_stylebox_override("hover", st_hov)
			st_swb.add_theme_stylebox_override("pressed", st_sb)
			st_swb.add_theme_stylebox_override("focus", st_hov)

			var st_luma: float = stcol.r * 0.299 + stcol.g * 0.587 + stcol.b * 0.114
			var st_fg: Color = GhibliUI.INK_ESPRESSO if st_luma > 0.58 else GhibliUI.CREAM_TEXT
			var st_out: Color = Color(0.98, 0.95, 0.89, 0.90) if st_luma > 0.58 else GhibliUI.OUTLINE_DARK
			st_swb.add_theme_color_override("font_color", st_fg)
			st_swb.add_theme_color_override("font_hover_color", st_fg)
			st_swb.add_theme_color_override("font_pressed_color", st_fg)
			st_swb.add_theme_color_override("font_outline_color", st_out)
			st_swb.add_theme_constant_override("outline_size", 2)

			st_swb.mouse_entered.connect(func(): _schedule_hover_preview("hero_skin_tone", stid, sttitle))
			st_swb.mouse_exited.connect(_cancel_or_revert_hover_preview)
			st_swb.pressed.connect(func(): _equip_locker_item("hero_skin_tone", stid))
			st_sw_row.add_child(st_swb)
			_skin_tone_swatch_styles[stid] = st_sb
			_skin_tone_swatch_buttons[stid] = st_swb
		# Subtle 1-line custom hair notice ONLY when separate hairstyle or hair color is active!
		_outfit_custom_hair_banner = PanelContainer.new()
		_outfit_custom_hair_banner.name = "OutfitCustomHairBanner"
		_outfit_custom_hair_banner.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 8, 8, 4, Color(1.0, 0.95, 0.82, 1.0), 1))
		_locker_context_strip.add_child(_outfit_custom_hair_banner)
		var ch_row := HBoxContainer.new()
		ch_row.add_theme_constant_override("separation", 6)
		_outfit_custom_hair_banner.add_child(ch_row)
		_outfit_custom_hair_lbl = Label.new()
		_outfit_custom_hair_lbl.name = "OutfitCustomHairLabel"
		_outfit_custom_hair_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_outfit_custom_hair_lbl.clip_text = true
		_outfit_custom_hair_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_outfit_custom_hair_lbl.add_theme_font_size_override("font_size", 12)
		_outfit_custom_hair_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		ch_row.add_child(_outfit_custom_hair_lbl)
		var ch_reset_btn := Button.new()
		ch_reset_btn.name = "OutfitResetHairBtn"
		ch_reset_btn.text = GameConfig.tr_keyed("Reset Hair", "รีเซ็ตตามชุด")
		ch_reset_btn.tooltip_text = GameConfig.tr_keyed("Reset hairstyle and hair color back to the outfit default", "รีเซ็ตทรงผมและสีผมกลับไปใช้แบบเดิมประจำชุดปัจจุบัน")
		ch_reset_btn.custom_minimum_size = Vector2(88, 24)
		ch_reset_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(ch_reset_btn, "parchment", 6, 6, 2)
		ch_reset_btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click", -5.0)
			GameConfig.selected_hero_hair = "outfit_default"
			GameConfig.selected_hero_hair_color = "outfit_default"
			_sync_option_by_meta(_hero_hair_opt, "outfit_default")
			_sync_option_by_meta(_hero_hair_color_opt, "outfit_default")
			_refresh_class_preview()
			_push_selection_to_net()
			GameConfig.save_settings()
			_update_outfit_custom_hair_banner()
			_refresh_locker_swatches()
			_update_locker_inspector_default()
		)
		ch_row.add_child(ch_reset_btn)
		_update_outfit_custom_hair_banner()
	elif _active_locker_cat == "hair":
		_locker_context_strip.visible = true
		var hc_panel := PanelContainer.new()
		hc_panel.name = "HeroHairColorStripPanel"
		hc_panel.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 9, 8, 6, GhibliUI.VELLUM_ALT, 1))
		_locker_context_strip.add_child(hc_panel)

		var hc_vb := VBoxContainer.new()
		hc_vb.add_theme_constant_override("separation", 5)
		hc_panel.add_child(hc_vb)

		var hc_hdr_row := HBoxContainer.new()
		hc_hdr_row.add_theme_constant_override("separation", 6)
		hc_vb.add_child(hc_hdr_row)

		var is_en_hc: bool = (GameConfig.ui_language == "en")
		var cur_hc_def: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
		var cur_hc_short: String = _short_locker_title(String(cur_hc_def.get("title", "สีเดิม")), GameConfig.selected_hero_hair_color)
		_hair_color_header_lbl = Label.new()
		_hair_color_header_lbl.name = "HeroHairColorHeaderLabel"
		_hair_color_header_lbl.text = GameConfig.tr_keyed("🎨 Hair Color: %s", "🎨 สีผม: %s") % cur_hc_short
		_hair_color_header_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_hair_color_header_lbl.clip_text = true
		_hair_color_header_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		_hair_color_header_lbl.add_theme_font_size_override("font_size", 12)
		_hair_color_header_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		hc_hdr_row.add_child(_hair_color_header_lbl)

		var def_hc_def: Dictionary = GameConfig.get_hero_hair_color_def("outfit_default")
		var def_hc_title: String = _short_locker_title(String(def_hc_def.get("title", "✨ สีเดิมตามชุด/สกิน (Default)")), "outfit_default") if is_en_hc else String(def_hc_def.get("title", "✨ สีเดิมตามชุด/สกิน (Default)"))
		var is_def_col: bool = (GameConfig.selected_hero_hair_color == "outfit_default")
		var def_btn := Button.new()
		def_btn.name = "HeroHairColorSwatch_outfit_default"
		def_btn.text = GameConfig.tr_keyed("✓ ✨ Default", "✓ ✨ เดิม") if is_def_col else GameConfig.tr_keyed("✨ Default", "✨ เดิม")
		def_btn.tooltip_text = GameConfig.tr_keyed("%s\n(Hover to preview • Click to apply)", "%s\n(เอาเมาส์ชี้เพื่อลองสีเดิม • คลิกเพื่อใช้งาน)") % def_hc_title
		def_btn.custom_minimum_size = Vector2(76 if is_en_hc else 72, 24)
		def_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(def_btn, "primary_gold" if is_def_col else "parchment", 12, 8, 2)
		def_btn.mouse_entered.connect(func(): _schedule_hover_preview("hero_hair_color", "outfit_default", def_hc_title))
		def_btn.mouse_exited.connect(_cancel_or_revert_hover_preview)
		def_btn.pressed.connect(func(): _equip_locker_item("hero_hair_color", "outfit_default"))
		hc_hdr_row.add_child(def_btn)
		_hair_color_swatch_buttons["outfit_default"] = def_btn

		# Compact adorable row of 12 rounded circular Studio Ghibli Hair Color swatches!
		var sw_row := HBoxContainer.new()
		sw_row.name = "HeroHairColorSwatchRow"
		sw_row.alignment = BoxContainer.ALIGNMENT_CENTER
		sw_row.add_theme_constant_override("separation", 4)
		hc_vb.add_child(sw_row)

		for hc_entry in GameConfig.HERO_HAIR_COLORS:
			var hcid: String = String(hc_entry["id"])
			if hcid == "outfit_default":
				continue
			var hctitle: String = _short_locker_title(String(hc_entry["title"]), hcid) if is_en_hc else String(hc_entry["title"])
			var hccol: Color = hc_entry.get("color", Color(0.42, 0.24, 0.14))
			var is_sel_hc: bool = (hcid == GameConfig.selected_hero_hair_color)

			var swb := Button.new()
			swb.name = "HeroHairColorSwatch_%s" % hcid
			swb.text = "✓" if is_sel_hc else ""
			swb.tooltip_text = GameConfig.tr_keyed("%s\n(Hover to preview live • Click to dye hair)", "%s\n(เอาเมาส์ชี้เพื่อลองสีผมสดๆ • คลิกเพื่อย้อมสี)") % hctitle
			swb.custom_minimum_size = Vector2(28, 28)
			swb.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			swb.add_theme_font_size_override("font_size", 12)

			var ssb := GhibliUI.make_parchment_style(
				GhibliUI.HONEY_GOLD if is_sel_hc else GhibliUI.CARVED_WOOD,
				14, 0, 0, hccol, 3 if is_sel_hc else 1
			)
			ssb.shadow_size = 3 if is_sel_hc else 1
			ssb.shadow_offset = Vector2(0, 1)
			var shov := ssb.duplicate() as StyleBoxFlat
			shov.bg_color = hccol.lightened(0.12)
			shov.border_color = GhibliUI.HONEY_GOLD
			shov.set_border_width_all(3)
			swb.add_theme_stylebox_override("normal", ssb)
			swb.add_theme_stylebox_override("hover", shov)
			swb.add_theme_stylebox_override("pressed", ssb)
			swb.add_theme_stylebox_override("focus", shov)

			var luma: float = hccol.r * 0.299 + hccol.g * 0.587 + hccol.b * 0.114
			var chk_fg: Color = GhibliUI.INK_ESPRESSO if luma > 0.62 else GhibliUI.CREAM_TEXT
			var chk_out: Color = Color(0.98, 0.95, 0.89, 0.90) if luma > 0.62 else GhibliUI.OUTLINE_DARK
			swb.add_theme_color_override("font_color", chk_fg)
			swb.add_theme_color_override("font_hover_color", chk_fg)
			swb.add_theme_color_override("font_pressed_color", chk_fg)
			swb.add_theme_color_override("font_outline_color", chk_out)
			swb.add_theme_constant_override("outline_size", 2)

			swb.mouse_entered.connect(func(): _schedule_hover_preview("hero_hair_color", hcid, hctitle))
			swb.mouse_exited.connect(_cancel_or_revert_hover_preview)
			swb.pressed.connect(func(): _equip_locker_item("hero_hair_color", hcid))
			sw_row.add_child(swb)
			_hair_color_swatch_styles[hcid] = ssb
			_hair_color_swatch_buttons[hcid] = swb
	elif _active_locker_cat == "chicken":
		_locker_context_strip.visible = true
		var csub_row := HBoxContainer.new()
		csub_row.add_theme_constant_override("separation", 5)
		_locker_context_strip.add_child(csub_row)
		for cp in [
			["outfit", GameConfig.tr_keyed("👗 Chicken Suits (%d)", "👗 ชุดน้องไก่ (%d)") % GameConfig.CHICKEN_OUTFITS.size()],
			["hat", GameConfig.tr_keyed("🎩 Chicken Hats (%d)", "🎩 หมวกน้องไก่ (%d)") % GameConfig.CHICKEN_HATS.size()],
		]:
			var csub_id := String(cp[0])
			var cb := Button.new()
			cb.name = "ChickenSubBtn_%s" % csub_id
			cb.text = String(cp[1])
			cb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			cb.custom_minimum_size = Vector2(0, 30)
			cb.add_theme_font_size_override("font_size", 12)
			GhibliUI.apply_button_style(cb, "primary_gold" if _chicken_subtab == csub_id else "parchment", 7, 6, 4)
			cb.pressed.connect(func(): _set_chicken_subtab(csub_id, true))
			csub_row.add_child(cb)
			_chicken_sub_buttons[csub_id] = cb
		# Clean inline warning banner whenever a full chicken_outfit (!= "none") is active!
		_chicken_outfit_warn_banner = PanelContainer.new()
		_chicken_outfit_warn_banner.name = "ChickenOutfitHatWarnBanner"
		_chicken_outfit_warn_banner.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD, 8, 8, 5, Color(1.0, 0.94, 0.78, 1.0), 2))
		_locker_context_strip.add_child(_chicken_outfit_warn_banner)
		var warn_h := HBoxContainer.new()
		warn_h.add_theme_constant_override("separation", 6)
		_chicken_outfit_warn_banner.add_child(warn_h)
		_chicken_outfit_warn_lbl = Label.new()
		_chicken_outfit_warn_lbl.name = "ChickenOutfitHatWarnLabel"
		_chicken_outfit_warn_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_chicken_outfit_warn_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_chicken_outfit_warn_lbl.add_theme_font_size_override("font_size", 12)
		_chicken_outfit_warn_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		warn_h.add_child(_chicken_outfit_warn_lbl)
		var warn_clear_btn := Button.new()
		warn_clear_btn.name = "ChickenOutfitClearBtn"
		warn_clear_btn.text = GameConfig.tr_keyed("Unequip", "ถอดชุด")
		warn_clear_btn.custom_minimum_size = Vector2(68 if GameConfig.ui_language == "en" else 62, 24)
		warn_clear_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(warn_clear_btn, "terracotta", 6, 6, 2)
		warn_clear_btn.pressed.connect(func(): _equip_locker_item("chicken_outfit", "none"))
		warn_h.add_child(warn_clear_btn)
		_update_chicken_outfit_warn_banner()
		var sw_hdr := Label.new()
		sw_hdr.text = GameConfig.tr_keyed("🎨 Chicken Feathers (%d) & Suits (%d):", "🎨 สีขนน้องไก่ (%d สี) & ชุด (%d ชุด):") % [GameConfig.CHICKEN_SKINS.size(), GameConfig.CHICKEN_OUTFITS.size() - 1]
		sw_hdr.add_theme_font_size_override("font_size", 12)
		sw_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		_locker_context_strip.add_child(sw_hdr)
		var sw_grid := GridContainer.new()
		sw_grid.columns = 9
		sw_grid.add_theme_constant_override("h_separation", 4)
		sw_grid.add_theme_constant_override("v_separation", 4)
		_locker_context_strip.add_child(sw_grid)
		for cs_key_raw in GameConfig.CHICKEN_SKINS.keys():
			var csid := String(cs_key_raw)
			var cs_info: Dictionary = GameConfig.CHICKEN_SKINS[csid]
			var ccol: Color = cs_info.get("primary", Color(0.26, 0.66, 0.98))
			var cs_disp := _short_locker_title(String(cs_info["title"]), csid) if GameConfig.ui_language == "en" else String(cs_info["title"])
			var swb := Button.new()
			swb.name = "ChickenSwatch_%s" % csid
			swb.text = "✓" if csid == GameConfig.selected_chicken_skin else ""
			swb.tooltip_text = cs_disp
			swb.custom_minimum_size = Vector2(44, 24)
			swb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			swb.add_theme_font_size_override("font_size", 13)
			var is_sel := (csid == GameConfig.selected_chicken_skin)
			var ssb := GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD if is_sel else GhibliUI.CARVED_WOOD, 7, 2, 1, ccol, 3 if is_sel else 1)
			var shov := ssb.duplicate() as StyleBoxFlat
			shov.bg_color = ccol.lightened(0.14)
			shov.border_color = GhibliUI.HONEY_GOLD
			swb.add_theme_stylebox_override("normal", ssb)
			swb.add_theme_stylebox_override("hover", shov)
			swb.add_theme_stylebox_override("pressed", ssb)
			swb.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
			swb.add_theme_color_override("font_outline_color", GhibliUI.OUTLINE_DARK)
			swb.add_theme_constant_override("outline_size", 3)
			swb.mouse_entered.connect(func(): _schedule_hover_preview("chicken_skin", csid, cs_disp))
			swb.mouse_exited.connect(_cancel_or_revert_hover_preview)
			swb.pressed.connect(func(): _equip_locker_item("chicken_skin", csid))
			sw_grid.add_child(swb)
			_chick_swatch_styles[csid] = ssb
	elif _active_locker_cat == "mount":
		_locker_context_strip.visible = true
		var msub_row := HBoxContainer.new()
		msub_row.add_theme_constant_override("separation", 5)
		_locker_context_strip.add_child(msub_row)
		for mp in [
			["skin", GameConfig.tr_keyed("🐎 Mount Skins (%d)", "🐎 สกินม้า (%d)") % GameConfig.MOUNT_SKINS.size()],
			["hair", GameConfig.tr_keyed("🎀 Mount Hair (%d)", "🎀 ทรงผม (%d)") % GameConfig.MOUNT_HAIRSTYLES.size()],
		]:
			var sub_id := String(mp[0])
			var sb := Button.new()
			sb.name = "MountSubBtn_%s" % sub_id
			sb.text = String(mp[1])
			sb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			sb.custom_minimum_size = Vector2(0, 30)
			sb.add_theme_font_size_override("font_size", 12)
			GhibliUI.apply_button_style(sb, "primary_gold" if _mount_subtab == sub_id else "parchment", 7, 6, 4)
			sb.pressed.connect(func(): _set_mount_subtab(sub_id, true))
			msub_row.add_child(sb)
			_mount_sub_buttons[sub_id] = sb
		if _mount_gait_btn != null and is_instance_valid(_mount_gait_btn):
			if _mount_gait_btn.get_parent() != null:
				_mount_gait_btn.get_parent().remove_child(_mount_gait_btn)
			_mount_gait_btn.custom_minimum_size = Vector2(96, 30)
			msub_row.add_child(_mount_gait_btn)
	else:
		_locker_context_strip.visible = false


func _get_locker_thumb(thumb_key: String) -> Texture2D:
	if thumb_key.is_empty():
		return null
	if _thumb_cache.has(thumb_key):
		return _thumb_cache[thumb_key] as Texture2D
	var path := LOCKER_THUMB_DIR + thumb_key + ".png"
	if ResourceLoader.exists(path):
		var tex := ResourceLoader.load(path) as Texture2D
		_thumb_cache[thumb_key] = tex
		return tex
	return null


const EN_LOCKER_TITLE_OVERRIDES := {
	"ชุดประจำคลาส (Auto)": "Class Default",
	"ชุดอัศวินหญิง Valkyrie": "Valkyrie Knight",
	"ชุดแม่มดจอมเวท": "Arcane Sorceress",
	"ชุดราตรีเจ้าหญิงรอยัล": "Royal Princess Gown",
	"ชุดพรานป่าหญิง": "Woodland Ranger",
	"ชุดสตรีทนักฆ่าหญิง": "Street Assassin",
	"ชุดคอมมานโดหญิง": "Vanguard Commando",
	"ชุดเกราะสตาร์ไลท์": "Starlight Armor",
	"ชุดอัศวินเกราะเหล็ก": "Ironclad Paladin",
	"ชุดราชันย์นักรบ": "Warrior King",
	"ชุดนักผจญภัยชาย": "Meadow Adventurer",
	"ชุดนักฆ่าเงา": "Shadow Assassin",
	"ชุดสูทเจ้าชาย": "Royal Prince Suit",
	"ชุดเกราะจู่โจม": "Tactical Vanguard",
	"ทรงผมเดิม": "Outfit Default",
	"สีเดิม": "Default Color",
	"สีผิวเดิม": "Classic Peach"
}


static func _has_thai_chars(txt: String) -> bool:
	for i in range(txt.length()):
		var cp: int = txt.unicode_at(i)
		if cp >= 0x0E00 and cp <= 0x0E7F:
			return true
	return false


func _short_locker_title(raw_title: String, fallback_id: String = "") -> String:
	if GameConfig.ui_language == "en":
		var trimmed: String = raw_title.strip_edges()
		if EN_LOCKER_TITLE_OVERRIDES.has(trimmed):
			return String(EN_LOCKER_TITLE_OVERRIDES[trimmed])
		var open_idx: int = trimmed.rfind(" (")
		var close_idx: int = trimmed.find(")", open_idx) if open_idx >= 0 else -1
		if open_idx >= 0 and close_idx > open_idx + 2:
			var before: String = trimmed.substr(0, open_idx).strip_edges()
			var inside: String = trimmed.substr(open_idx + 2, close_idx - open_idx - 2).strip_edges()
			if not inside.is_empty() and not _has_thai_chars(inside):
				return inside
			if not before.is_empty() and not _has_thai_chars(before):
				return before
		if not trimmed.is_empty() and not _has_thai_chars(trimmed):
			return trimmed
		if not fallback_id.is_empty():
			return fallback_id.replace("_", " ").capitalize()
		return "Style"
	var s := raw_title.split(" (")[0].strip_edges()
	return s


func _get_theme_set_display_name(theme_entry: Dictionary) -> String:
	var raw_name: String = String(theme_entry.get("name", ""))
	if GameConfig.ui_language == "en":
		var en_name: String = String(theme_entry.get("en", "")).strip_edges()
		if not en_name.is_empty():
			var parts := raw_name.split(" ")
			var lead_icon: String = parts[0] if (parts.size() > 0 and not _has_thai_chars(parts[0])) else "🎬"
			return "%s %s" % [lead_icon, en_name]
		return _short_locker_title(raw_name, String(theme_entry.get("id", "")))
	return raw_name


func _get_theme_set_display_desc(theme_entry: Dictionary) -> String:
	if GameConfig.ui_language != "en":
		return String(theme_entry.get("desc", ""))
	var parts: Array[String] = []
	var tgen: String = String(theme_entry.get("gender", "female"))
	var tout: String = String(theme_entry.get("outfit", "class_default"))
	for oe in GameConfig.OUTFITS.get(tgen, []):
		if String(oe["id"]) == tout:
			parts.append(_short_locker_title(String(oe["title"]), tout))
			break
	var thg: String = String(theme_entry.get("headgear", "none"))
	if thg != "none":
		for he in GameConfig.HERO_HEADGEAR:
			if String(he["id"]) == thg:
				parts.append(_short_locker_title(String(he["title"]), thg))
				break
	var tba: String = String(theme_entry.get("back_acc", "none"))
	if tba != "none":
		parts.append(_short_locker_title(String(GameConfig.get_back_accessory_def(tba).get("title", tba)), tba))
	var tco: String = String(theme_entry.get("chicken_outfit", "none"))
	if tco != "none":
		parts.append(_short_locker_title(String(GameConfig.get_chicken_outfit_def(tco).get("title", tco)), tco))
	else:
		var tcs: String = String(theme_entry.get("chicken_skin", "blue_royal"))
		if GameConfig.CHICKEN_SKINS.has(tcs):
			parts.append(_short_locker_title(String(GameConfig.CHICKEN_SKINS[tcs]["title"]), tcs))
	var tms: String = String(theme_entry.get("mount_skin", "royal_chestnut"))
	if GameConfig.MOUNT_SKINS.has(tms):
		parts.append(_short_locker_title(String(GameConfig.MOUNT_SKINS[tms]["title"]), tms))
	return " • ".join(parts) if not parts.is_empty() else String(theme_entry.get("en", "Ghibli Full Set"))


func _rebuild_theme_sets_gallery() -> void:
	if _locker_themes_hdr_lbl != null and is_instance_valid(_locker_themes_hdr_lbl):
		_locker_themes_hdr_lbl.text = GameConfig.tr_keyed(
			"🎬 Curated Ghibli Theme Sets (%d Sets — 100%% Free Forever!)",
			"🎬 เซตธีม Ghibli คัดพิเศษ (%d เซต — ปลดล็อกฟรี 100%% ทุกชิ้น!)"
		) % GameConfig.GHIBLI_THEME_SETS.size()
	if _locker_themes_grid == null or not is_instance_valid(_locker_themes_grid):
		return
	for ch in _locker_themes_grid.get_children():
		_locker_themes_grid.remove_child(ch)
		ch.queue_free()
	for theme_entry in GameConfig.GHIBLI_THEME_SETS:
		var tid: String = String(theme_entry["id"])
		var tname: String = _get_theme_set_display_name(theme_entry)
		var tdesc: String = _get_theme_set_display_desc(theme_entry)
		var tacc: Color = theme_entry.get("accent", GhibliUI.HONEY_GOLD)
		var tgen: String = String(theme_entry.get("gender", "female"))
		var tout: String = String(theme_entry.get("outfit", "class_default"))
		var thumb_key := ("outfit_f_" if tgen == "female" else "outfit_m_") + tout

		var tcard := PanelContainer.new()
		tcard.name = "ThemeSetCard_%s" % tid
		tcard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tcard.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(tacc, 9, 7, 6, GhibliUI.PARCHMENT_CARD, 2))
		_locker_themes_grid.add_child(tcard)

		var tvb := VBoxContainer.new()
		tvb.add_theme_constant_override("separation", 4)
		tcard.add_child(tvb)

		var top_h_t := HBoxContainer.new()
		top_h_t.add_theme_constant_override("separation", 6)
		tvb.add_child(top_h_t)
		var t_thumb := _get_locker_thumb(thumb_key)
		if t_thumb != null:
			var t_tr := TextureRect.new()
			t_tr.custom_minimum_size = Vector2(46, 54)
			t_tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			t_tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
			t_tr.texture = t_thumb
			top_h_t.add_child(t_tr)
		var tinfo_vb := VBoxContainer.new()
		tinfo_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tinfo_vb.add_theme_constant_override("separation", 2)
		top_h_t.add_child(tinfo_vb)
		var tn_lbl := Label.new()
		tn_lbl.text = tname
		tn_lbl.clip_text = true
		tn_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		tn_lbl.add_theme_font_size_override("font_size", 12)
		tn_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		tinfo_vb.add_child(tn_lbl)
		var td_lbl := Label.new()
		td_lbl.text = tdesc
		td_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		td_lbl.custom_minimum_size = Vector2(0, 32)
		td_lbl.add_theme_font_size_override("font_size", 12)
		td_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
		tinfo_vb.add_child(td_lbl)

		var tbtn := Button.new()
		tbtn.name = "ThemeSetBtn_%s" % tid
		tbtn.text = GameConfig.tr_keyed("✨ Equip Full Set (1-Click)", "✨ ใส่เซตนี้ทันที (1-Click)")
		tbtn.custom_minimum_size = Vector2(0, 26)
		tbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(tbtn, "primary_gold", 6, 6, 2)
		tbtn.mouse_entered.connect(func():
			if _locker_inspector_lbl != null:
				_locker_inspector_lbl.text = GameConfig.tr_keyed("🎬 Set %s: %s", "🎬 เซต %s: %s") % [tname, tdesc]
		)
		tbtn.mouse_exited.connect(_update_locker_inspector_default)
		tbtn.pressed.connect(func(): apply_ghibli_theme_set_ui(tid))
		tvb.add_child(tbtn)


func _build_category_items(cat_id: String) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	match cat_id:
		"outfit":
			var fav_cat := "outfit_%s" % ("f" if GameConfig.selected_gender == "female" else "m")
			var pf := "outfit_f_" if GameConfig.selected_gender == "female" else "outfit_m_"
			for entry in GameConfig.OUTFITS.get(GameConfig.selected_gender, []):
				var oid := String(entry["id"])
				out.append({
					"equip_cat": "outfit", "fav_cat": fav_cat, "id": oid,
					"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), oid),
					"thumb": pf + oid, "selected": (oid == GameConfig.selected_outfit),
				})
		"hair":
			for entry in GameConfig.HERO_HAIRSTYLES:
				var hrid: String = String(entry["id"])
				out.append({
					"equip_cat": "hero_hair", "fav_cat": "hero_hair", "id": hrid,
					"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), hrid),
					"style_tag": String(entry.get("style_tag", "default")),
					"thumb": "" if hrid == "outfit_default" else ("hero_hair_" + hrid),
					"selected": (hrid == GameConfig.selected_hero_hair),
				})
		"back":
			for entry in GameConfig.BACK_ACCESSORIES:
				var aid := String(entry["id"])
				out.append({
					"equip_cat": "back", "fav_cat": "back", "id": aid,
					"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), aid),
					"slot": String(entry.get("slot", "back")),
					"slot_label": String(entry.get("slot_label", "")),
					"thumb": "" if aid == "none" else ("back_" + aid), "selected": (aid == GameConfig.selected_back_acc),
				})
		"head":
			for entry in GameConfig.HERO_HEADGEAR:
				var hid := String(entry["id"])
				out.append({
					"equip_cat": "head", "fav_cat": "head", "id": hid,
					"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), hid),
					"thumb": "" if hid == "none" else ("head_" + hid), "selected": (hid == GameConfig.selected_headgear),
				})
		"chicken":
			if _chicken_subtab == "outfit":
				for entry in GameConfig.CHICKEN_OUTFITS:
					var coid := String(entry["id"])
					out.append({
						"equip_cat": "chicken_outfit", "fav_cat": "chick_outfit", "id": coid,
						"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), coid),
						"thumb": "" if coid == "none" else ("chick_outfit_" + coid), "selected": (coid == GameConfig.selected_chicken_outfit),
					})
			else:
				for entry in GameConfig.CHICKEN_HATS:
					var cid := String(entry["id"])
					out.append({
						"equip_cat": "chicken_hat", "fav_cat": "chick_hat", "id": cid,
						"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), cid),
						"thumb": "" if cid == "none" else ("chick_hat_" + cid), "selected": (cid == GameConfig.selected_chicken_hat),
					})
		"mount":
			if _mount_subtab == "hair":
				for entry in GameConfig.MOUNT_HAIRSTYLES:
					var mhid := String(entry["id"])
					out.append({
						"equip_cat": "mount_hair", "fav_cat": "mount_hair", "id": mhid,
						"title": String(entry["title"]), "short": _short_locker_title(String(entry["title"]), mhid),
						"thumb": "mount_hair_" + mhid, "selected": (mhid == GameConfig.selected_mount_hair),
					})
			else:
				for mid_raw in GameConfig.MOUNT_SKINS.keys():
					var mid := String(mid_raw)
					var minfo: Dictionary = GameConfig.MOUNT_SKINS[mid]
					out.append({
						"equip_cat": "mount_skin", "fav_cat": "mount_skin", "id": mid,
						"title": String(minfo["title"]), "short": _short_locker_title(String(minfo["title"]), mid),
						"thumb": "mount_" + mid, "selected": (mid == GameConfig.selected_mount_skin),
					})
	return out


func _rebuild_locker_grid() -> void:
	if _locker_grid == null:
		return
	for ch in _locker_grid.get_children():
		_locker_grid.remove_child(ch)
		ch.queue_free()

	var q := _locker_search_edit.text.strip_edges().to_lower() if _locker_search_edit != null else ""
	if _active_locker_cat == "skin":
		var vis_sk := 0
		for sid in _skin_buttons.keys():
			var sbtn := _skin_buttons[sid] as Button
			if is_instance_valid(sbtn):
				var sk_info: Dictionary = GameConfig.SKINS[sid]
				var hay := ("%s %s %s" % [sid, String(sk_info["title"]), String(sk_info["thai"])]).to_lower()
				var ok := q.is_empty() or (q in hay)
				sbtn.visible = ok
				if ok:
					vis_sk += 1
		if _locker_count_lbl != null:
			_locker_count_lbl.text = GameConfig.tr_keyed("%d Palettes", "%d สี") % vis_sk
		if _locker_empty_card != null:
			_locker_empty_card.visible = (vis_sk == 0)
			if vis_sk == 0 and _locker_empty_lbl != null:
				_locker_empty_lbl.text = GameConfig.tr_keyed("No outfit palettes match \"%s\"", "ไม่พบสีชุดที่ตรงกับ \"%s\"") % _locker_search_edit.text.strip_edges()
		return
	elif _active_locker_cat == "themes":
		if _locker_count_lbl != null:
			_locker_count_lbl.text = GameConfig.tr_keyed("%d Sets", "%d เซต") % GameConfig.GHIBLI_THEME_SETS.size()
		if _locker_empty_card != null:
			_locker_empty_card.visible = false
		return
	elif _active_locker_cat == "emote":
		if _locker_count_lbl != null:
			_locker_count_lbl.text = GameConfig.tr_keyed("5 Emotes • %d Looks", "5 ท่า • %d ลุค") % GameConfig.WARDROBE_PRESET_SLOTS
		if _locker_empty_card != null:
			_locker_empty_card.visible = false
		return

	var items := _build_category_items(_active_locker_cat)
	var fav_items: Array[Dictionary] = []
	var norm_items: Array[Dictionary] = []
	for item in items:
		var is_f := GameConfig.is_locker_favorite(String(item["fav_cat"]), String(item["id"]))
		item["fav"] = is_f
		if _locker_fav_only and not is_f:
			continue
		if _locker_filter_chip == "equipped" and not bool(item.get("selected", false)):
			continue
		elif _locker_filter_chip == "arm_waist":
			var bslot: String = String(item.get("slot", ""))
			if not (bslot in ["forearm_l", "waist_hip"]):
				continue
		elif _locker_filter_chip == "wings_back":
			var wslot: String = String(item.get("slot", ""))
			if not (wslot in ["wings", "back", "halo"]):
				continue
		elif _locker_filter_chip == "ghibli":
			if not _is_ghibli_cosmetic(String(item.get("equip_cat", "")), String(item["id"]), String(item["title"])):
				continue
		elif _locker_filter_chip == "cute":
			if String(item.get("style_tag", "")) != "cute":
				continue
		elif _locker_filter_chip == "cool":
			if String(item.get("style_tag", "")) != "cool":
				continue
		if not q.is_empty():
			var hay := ("%s %s" % [String(item["id"]), String(item["title"])]).to_lower()
			if not (q in hay):
				continue
		if is_f:
			fav_items.append(item)
		else:
			norm_items.append(item)
	var ordered: Array[Dictionary] = []
	ordered.append_array(fav_items)
	ordered.append_array(norm_items)

	if _locker_count_lbl != null:
		_locker_count_lbl.text = (GameConfig.tr_keyed("%d Styles", "%d ทรง") % ordered.size()) if _active_locker_cat == "hair" else (GameConfig.tr_keyed("%d Items", "%d ชิ้น") % ordered.size())
	if _locker_empty_card != null:
		_locker_empty_card.visible = (ordered.size() == 0)
		if ordered.size() == 0 and _locker_empty_lbl != null:
			var raw_q := _locker_search_edit.text.strip_edges() if _locker_search_edit != null else ""
			if _locker_fav_only and not raw_q.is_empty():
				_locker_empty_lbl.text = GameConfig.tr_keyed(
					"Both \"★ Favorites\" and search \"%s\" are active\nso no items match in this category",
					"กำลังเปิดกรอง \"★ ที่ชอบ\" ร่วมกับคำค้นหา \"%s\"\nจึงไม่มีไอเทมที่ตรงเงื่อนไขในหมวดนี้"
				) % raw_q
			elif _locker_fav_only:
				_locker_empty_lbl.text = GameConfig.tr_keyed(
					"Showing \"★ Favorites\" only, but you haven't starred any items in this category yet\n(Click ★ on any card to pin it, or click below to show all)",
					"กำลังเปิดดูเฉพาะรายการ \"★ ที่ชอบ\" อยู่ แต่คุณยังไม่ได้กดติดดาว ★ ในหมวดนี้\n(กด ★ ที่มุมการ์ดเพื่อเพิ่ม หรือกดปุ่มด้านล่างเพื่อแสดงทั้งหมด)"
				)
			elif _locker_filter_chip != "all" and raw_q.is_empty():
				_locker_empty_lbl.text = GameConfig.tr_keyed(
					"No items match this sub-filter — click below to show all",
					"ไม่มีไอเทมที่ตรงกับตัวกรองหมวดย่อยนี้ — กดปุ่มด้านล่างเพื่อแสดงทั้งหมด"
				)
			else:
				_locker_empty_lbl.text = GameConfig.tr_keyed(
					"No items match \"%s\" in this category",
					"ไม่พบไอเทมที่ตรงกับคำค้นหา \"%s\" ในหมวดนี้"
				) % raw_q

	for item in ordered:
		var eq_cat := String(item["equip_cat"])
		var fav_cat := String(item["fav_cat"])
		var iid := String(item["id"])
		var full_t := String(item["title"])
		var short_t := String(item["short"])
		var is_sel := bool(item["selected"])
		var is_fav := bool(item["fav"])

		var card := PanelContainer.new()
		card.name = "LockerCard_%s_%s" % [eq_cat, iid]
		card.custom_minimum_size = Vector2(138, 144)
		card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		var card_bg := Color(0.99, 0.96, 0.89, 1.0) if is_sel else GhibliUI.PARCHMENT_CARD
		var card_bdr := GhibliUI.HONEY_GOLD if is_sel else GhibliUI.CARVED_WOOD
		var card_sb := GhibliUI.make_parchment_style(card_bdr, 9, 4, 4, card_bg, 3 if is_sel else 1)
		card_sb.shadow_size = 4 if is_sel else 2
		card.add_theme_stylebox_override("panel", card_sb)
		_locker_grid.add_child(card)

		var vb := VBoxContainer.new()
		vb.add_theme_constant_override("separation", 3)
		card.add_child(vb)

		var port := Control.new()
		port.custom_minimum_size = Vector2(0, 96)
		port.size_flags_vertical = Control.SIZE_EXPAND_FILL
		vb.add_child(port)

		var tex := _get_locker_thumb(String(item["thumb"]))
		if tex != null:
			var tr := TextureRect.new()
			tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
			tr.texture = tex
			port.add_child(tr)
		elif eq_cat == "hero_hair":
			var stag: String = String(item.get("style_tag", "default"))
			var hair_tile_bg := ColorRect.new()
			hair_tile_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			if iid == "outfit_default":
				hair_tile_bg.color = Color(0.95, 0.90, 0.78, 0.96)
			elif stag == "cute":
				hair_tile_bg.color = Color(0.97, 0.91, 0.89, 0.96)
			else:
				hair_tile_bg.color = Color(0.89, 0.93, 0.96, 0.96)
			port.add_child(hair_tile_bg)
			var htile_vb := VBoxContainer.new()
			htile_vb.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			htile_vb.alignment = BoxContainer.ALIGNMENT_CENTER
			htile_vb.add_theme_constant_override("separation", 3)
			htile_vb.mouse_filter = Control.MOUSE_FILTER_IGNORE
			port.add_child(htile_vb)
			var emoji_tok: String = full_t.split(" ")[0] if " " in full_t else "💇"
			var h_icon := Label.new()
			h_icon.text = emoji_tok
			h_icon.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			h_icon.add_theme_font_size_override("font_size", 28)
			htile_vb.add_child(h_icon)
			var h_tag_lbl := Label.new()
			if iid == "outfit_default":
				h_tag_lbl.text = GameConfig.tr_keyed("Outfit Default", "ตามชุดปัจจุบัน")
				h_tag_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
			elif stag == "cute":
				h_tag_lbl.text = GameConfig.tr_keyed("Cute • Unisex", "น่ารัก • หญิง/ชาย")
				h_tag_lbl.add_theme_color_override("font_color", GhibliUI.TERRACOTTA.darkened(0.15))
			else:
				h_tag_lbl.text = GameConfig.tr_keyed("Cool • Unisex", "เท่ • ยูนิเซ็กส์")
				h_tag_lbl.add_theme_color_override("font_color", GhibliUI.SKY_CERULEAN.darkened(0.22))
			h_tag_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			h_tag_lbl.add_theme_font_size_override("font_size", 12)
			htile_vb.add_child(h_tag_lbl)
		else:
			var none_bg := ColorRect.new()
			none_bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			none_bg.color = Color(0.88, 0.84, 0.75, 0.85)
			port.add_child(none_bg)
			var none_lbl := Label.new()
			none_lbl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
			none_lbl.text = GameConfig.tr_keyed("✨ None", "✨ ไม่มี")
			none_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			none_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			none_lbl.add_theme_font_size_override("font_size", 14)
			none_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
			port.add_child(none_lbl)

		if is_sel:
			var eq_badge := PanelContainer.new()
			eq_badge.set_anchors_preset(Control.PRESET_TOP_RIGHT)
			eq_badge.offset_left = -26
			eq_badge.offset_top = 2
			eq_badge.offset_right = -2
			eq_badge.offset_bottom = 22
			eq_badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
			eq_badge.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SAGE_EMERALD, GhibliUI.HONEY_GOLD, 6, 1, 1, 2, 1))
			port.add_child(eq_badge)
			var eql := Label.new()
			eql.text = "✓"
			eql.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			eql.add_theme_font_size_override("font_size", 12)
			eql.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
			eq_badge.add_child(eql)

		# Clickable overlay button covers the card (placed under Fav star so Fav stays clickable!)
		var click_btn := Button.new()
		click_btn.name = "CardSelect_%s_%s" % [eq_cat, iid]
		click_btn.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		click_btn.flat = true
		var disp_title: String = short_t if GameConfig.ui_language == "en" else full_t
		var raw_slot_lbl := String(item.get("slot_label", ""))
		var slot_lbl := _short_locker_title(raw_slot_lbl) if (GameConfig.ui_language == "en" and not raw_slot_lbl.is_empty()) else raw_slot_lbl
		if eq_cat == "hero_hair":
			var h_tag_txt: String = GameConfig.tr_keyed("Outfit Default", "ตามชุดเดิม") if iid == "outfit_default" else (GameConfig.tr_keyed("Cute • Unisex", "สไตล์น่ารัก • ใส่ได้ทั้งหญิงและชาย") if String(item.get("style_tag", "")) == "cute" else GameConfig.tr_keyed("Cool • Unisex", "สไตล์เท่-ยูนิเซ็กส์ • ใส่ได้ทั้งหญิงและชาย"))
			click_btn.tooltip_text = GameConfig.tr_keyed("%s\n[%s] • (Hover to preview 3D • Click to equip hair)", "%s\n[%s] • (เอาเมาส์ชี้เพื่อลองพรีวิว 3D • คลิกเพื่อใส่ทรงผม)") % [disp_title, h_tag_txt]
		else:
			click_btn.tooltip_text = (GameConfig.tr_keyed("%s\n[%s] • (Hover to preview 3D • Click to equip)", "%s\n[%s] • (เอาเมาส์ชี้เพื่อลองพรีวิว 3D • คลิกเพื่อสวมใส่)") % [disp_title, slot_lbl]) if not slot_lbl.is_empty() else (GameConfig.tr_keyed("%s\n(Hover to preview 3D • Click to equip)", "%s\n(เอาเมาส์ชี้เพื่อลองพรีวิว 3D • คลิกเพื่อสวมใส่)") % disp_title)
		click_btn.mouse_entered.connect(func():
			card_sb.border_color = GhibliUI.SKY_CERULEAN if not is_sel else GhibliUI.HONEY_GOLD
			_schedule_hover_preview(eq_cat, iid, disp_title)
		)
		click_btn.mouse_exited.connect(func():
			card_sb.border_color = GhibliUI.HONEY_GOLD if is_sel else GhibliUI.CARVED_WOOD
			_cancel_or_revert_hover_preview()
		)
		click_btn.pressed.connect(func(): _equip_locker_item(eq_cat, iid))
		port.add_child(click_btn)

		var fav_btn := Button.new()
		fav_btn.name = "CardFav_%s_%s" % [eq_cat, iid]
		fav_btn.text = "★" if is_fav else "☆"
		fav_btn.tooltip_text = GameConfig.tr_keyed("Pin favorite item to top", "ปักหมุดรายการโปรดไว้ด้านบนสุด")
		fav_btn.set_anchors_preset(Control.PRESET_TOP_LEFT)
		fav_btn.offset_left = 2
		fav_btn.offset_top = 2
		fav_btn.offset_right = 26
		fav_btn.offset_bottom = 24
		fav_btn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(fav_btn, "primary_gold" if is_fav else "slate", 6, 2, 1)
		fav_btn.pressed.connect(func():
			AudioManager.play_sfx("ui_click", -5.0)
			GameConfig.toggle_locker_favorite(fav_cat, iid, true)
			_rebuild_locker_grid()
		)
		port.add_child(fav_btn)

		var nm_lbl := Label.new()
		nm_lbl.text = short_t
		nm_lbl.tooltip_text = disp_title
		nm_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		nm_lbl.clip_text = true
		nm_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		nm_lbl.custom_minimum_size = Vector2(0, 20)
		nm_lbl.add_theme_font_size_override("font_size", 12)
		nm_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		vb.add_child(nm_lbl)


func _sync_option_by_meta(opt: OptionButton, val: String) -> void:
	if opt == null:
		return
	for i in range(opt.item_count):
		if String(opt.get_item_metadata(i)) == val:
			opt.select(i)
			return


func _refresh_realm_modifier_ui() -> void:
	var is_en_m := (GameConfig.ui_language == "en")
	if _realm_mod_lbl != null and is_instance_valid(_realm_mod_lbl):
		_realm_mod_lbl.text = GameConfig.tr_keyed("✨ Rules:", "✨ กฎพิเศษ:")
	if _realm_mod_opt != null and is_instance_valid(_realm_mod_opt):
		for mi in range(_realm_mod_opt.item_count):
			var mid_s := String(_realm_mod_opt.get_item_metadata(mi))
			_realm_mod_opt.set_item_text(mi, RealmModifierService.get_localized_name(mid_s, is_en_m))
		_sync_option_by_meta(_realm_mod_opt, GameConfig.active_realm_modifier)
	if _realm_mod_desc_lbl != null and is_instance_valid(_realm_mod_desc_lbl):
		_realm_mod_desc_lbl.text = RealmModifierService.get_localized_desc(GameConfig.active_realm_modifier, is_en_m)
		_realm_mod_desc_lbl.add_theme_color_override(
			"font_color",
			Color(0.56, 0.30, 0.08) if RealmModifierService.is_custom(GameConfig.active_realm_modifier) else GhibliUI.INK_MUTED
		)


## Round 112 (Phase 6 Sprint 5): 1-click "🎲 Surprise Realm" replayability button handler.
func apply_surprise_realm(rng_seed: int = -1, play_sfx: bool = true) -> Dictionary:
	var roll: Dictionary = RealmModifierService.roll_surprise_realm(
		rng_seed,
		GameConfig.selected_class,
		GameConfig.active_realm_modifier
	)
	_surprise_realm_last_roll = roll
	GameConfig.selected_class = String(roll.get("class_id", "warrior"))
	GameConfig.time_of_day = String(roll.get("time_of_day", "morning"))
	GameConfig.set_realm_modifier(String(roll.get("modifier_id", "sky_leap")), false)
	if GameConfig.has_method("set_preferred_drop_zone"):
		GameConfig.set_preferred_drop_zone(String(roll.get("drop_zone", "crown")), false)
	else:
		GameConfig.preferred_drop_zone = String(roll.get("drop_zone", "crown"))
	GameConfig.save_settings()
	_push_selection_to_net()
	_sync_option_by_meta(_tod_opt, GameConfig.time_of_day)
	_sync_drop_zone_ui_controls()
	_refresh_realm_modifier_ui()
	_refresh_class_preview()
	_refresh_match_options_toggle_label()
	if _surprise_realm_banner != null and is_instance_valid(_surprise_realm_banner):
		_surprise_realm_banner.visible = true
	if _surprise_realm_lbl != null and is_instance_valid(_surprise_realm_lbl):
		var is_en_sr := (GameConfig.ui_language == "en")
		_surprise_realm_lbl.text = String(roll.get("summary_en" if is_en_sr else "summary_th", ""))
	if play_sfx:
		AudioManager.play_sfx("modifier_match_activate", -5.0)
	return roll


func _equip_locker_item(cat_id: String, item_id: String) -> void:
	if _hover_preview_timer != null:
		_hover_preview_timer.stop()
	_hover_preview_pending.clear()
	_is_hover_previewing = false

	match cat_id:
		"outfit":
			GameConfig.selected_outfit = item_id
			_sync_option_by_meta(_outfit_opt, item_id)
			AudioManager.play_sfx("ui_click", -5.0)
			_refresh_class_preview()
			_update_outfit_custom_hair_banner()
		"hero_hair":
			GameConfig.selected_hero_hair = item_id
			_sync_option_by_meta(_hero_hair_opt, item_id)
			AudioManager.play_sfx("ui_click", -5.0)
			_refresh_class_preview()
			_update_outfit_custom_hair_banner()
		"hero_hair_color":
			GameConfig.selected_hero_hair_color = item_id
			_sync_option_by_meta(_hero_hair_color_opt, item_id)
			AudioManager.play_sfx("ui_click", -5.0)
			_refresh_class_preview()
			_update_outfit_custom_hair_banner()
		"hero_skin_tone":
			GameConfig.selected_hero_skin_tone = item_id
			_sync_option_by_meta(_hero_skin_tone_opt, item_id)
			AudioManager.play_sfx("ui_click", -5.0)
			_refresh_class_preview()
		"back":
			GameConfig.selected_back_acc = item_id
			_sync_option_by_meta(_back_acc_opt, item_id)
			if _active_locker_cat == "back":
				_target_pivot_yaw = _get_back_acc_preview_yaw(item_id)
				_has_target_pivot_yaw = true
			if item_id in ["kiki_jiji_basket", "soot_lantern_pack"]:
				AudioManager.play_sfx("kitten_purr_chime", -3.0)
			elif item_id == "spirit_paper_wings":
				AudioManager.play_sfx("bathhouse_lantern_chime", -3.5)
			elif item_id == "calcifer_lantern":
				AudioManager.play_sfx("calcifer_crackle_giggle", -3.0)
			elif item_id == "laputa_crystal_wings":
				AudioManager.play_sfx("forest_stag_chime", -3.0)
			elif item_id == "kiki_broom_pack":
				AudioManager.play_sfx("airship_propeller_bell", -3.0)
			else:
				AudioManager.play_sfx("ui_click", -5.0)
			_refresh_class_preview()
		"head":
			GameConfig.selected_headgear = item_id
			_sync_option_by_meta(_headgear_opt, item_id)
			AudioManager.play_sfx("wind_chime_pavilion" if item_id == "sunflower_bonnet" else "ui_click", -5.0)
			_refresh_class_preview()
		"skin":
			GameConfig.selected_skin = item_id
			AudioManager.play_sfx("ui_click", -5.0)
			_refresh_class_preview()
		"chicken_skin":
			GameConfig.selected_chicken_skin = item_id
			_sync_option_by_meta(_chick_skin_opt, item_id)
			_refresh_chicken_preview(true)
			_rebuild_locker_context_strip()
		"chicken_hat":
			GameConfig.selected_chicken_hat = item_id
			_sync_option_by_meta(_chick_hat_opt, item_id)
			_refresh_chicken_preview(true)
		"chicken_outfit":
			GameConfig.selected_chicken_outfit = item_id
			_sync_option_by_meta(_chick_outfit_opt, item_id)
			_refresh_chicken_preview(true)
			_update_chicken_outfit_warn_banner()
		"mount_skin":
			GameConfig.selected_mount_skin = item_id
			_sync_option_by_meta(_mount_opt, item_id)
			_refresh_mount_preview(true)
		"mount_hair":
			GameConfig.selected_mount_hair = item_id
			_sync_option_by_meta(_mount_hair_opt, item_id)
			_refresh_mount_preview(true)

	_push_selection_to_net()
	GameConfig.save_settings()
	if cat_id != "hero_hair_color" and cat_id != "hero_skin_tone":
		_rebuild_locker_grid()
	_refresh_locker_swatches()


func _get_back_acc_preview_yaw(acc_id: String) -> float:
	var slot := GameConfig.get_back_accessory_slot(acc_id)
	if slot == "forearm_l":
		return -PI * 0.36
	if slot == "waist_hip":
		if acc_id == "soot_lantern_pack":
			var is_royal_hero := (GameConfig.selected_gender == "male" and GameConfig.selected_outfit in ["class_default", "royal_hero"])
			return (-PI * 0.72) if is_royal_hero else (PI * 0.72)
		return -PI * 0.72
	return PI * 0.92


func _schedule_hover_preview(cat_id: String, item_id: String, full_title: String) -> void:
	if _locker_inspector_lbl != null:
		var disp_t := _short_locker_title(full_title, item_id) if GameConfig.ui_language == "en" else full_title
		if cat_id == "back" and item_id != "none":
			var raw_slot := GameConfig.get_back_accessory_slot_label(item_id)
			var slot_lbl := _short_locker_title(raw_slot) if GameConfig.ui_language == "en" else raw_slot
			_locker_inspector_lbl.text = GameConfig.tr_keyed("👁️ Preview: %s  [%s]  (Click to equip)", "👁️ พรีวิว: %s  [%s]  (คลิกเพื่อสวมใส่)") % [disp_t, slot_lbl]
		elif cat_id == "hero_hair_color":
			_locker_inspector_lbl.text = GameConfig.tr_keyed("🎨 Preview Hair Color: %s  (Click to dye)", "🎨 พรีวิวสีผม: %s  (คลิกเพื่อย้อมสี)") % disp_t
		elif cat_id == "hero_skin_tone":
			_locker_inspector_lbl.text = GameConfig.tr_keyed("🎨 Preview Skin Tone: %s  (Click to apply)", "🎨 พรีวิวสีผิว: %s  (คลิกเพื่อเปลี่ยนสีผิว)") % disp_t
		elif cat_id == "hero_hair":
			_locker_inspector_lbl.text = GameConfig.tr_keyed("💇 Preview Hair: %s  (Unisex • Click to equip)", "💇 พรีวิวทรงผม: %s  (ใส่ได้ทั้งหญิงและชาย • คลิกเพื่อใส่)") % disp_t
		else:
			_locker_inspector_lbl.text = GameConfig.tr_keyed("👁️ Preview: %s  (Click to equip)", "👁️ พรีวิว: %s  (คลิกเพื่อสวมใส่)") % disp_t
	_hover_preview_pending = {"cat": cat_id, "id": item_id}
	if _hover_preview_timer != null:
		_hover_preview_timer.start()


func _apply_pending_hover_preview() -> void:
	if _hover_preview_pending.is_empty():
		return
	var cat := String(_hover_preview_pending.get("cat", ""))
	var iid := String(_hover_preview_pending.get("id", ""))
	_is_hover_previewing = true
	match cat:
		"outfit":
			_refresh_class_preview({"outfit": iid})
		"hero_hair":
			_refresh_class_preview({"hero_hair": iid})
		"hero_hair_color":
			_refresh_class_preview({"hero_hair_color": iid})
		"hero_skin_tone":
			_refresh_class_preview({"hero_skin_tone": iid})
		"back":
			if _active_locker_cat == "back":
				_target_pivot_yaw = _get_back_acc_preview_yaw(iid)
				_has_target_pivot_yaw = true
			_refresh_class_preview({"back_acc": iid})
		"head":
			_refresh_class_preview({"headgear": iid})
		"skin":
			_refresh_class_preview({"skin": iid})
		"chicken_skin":
			_refresh_chicken_preview(false, {"chicken_skin": iid})
		"chicken_hat":
			_refresh_chicken_preview(false, {"chicken_hat": iid})
		"chicken_outfit":
			_refresh_chicken_preview(false, {"chicken_outfit": iid})
		"mount_skin":
			_refresh_mount_preview(false, {"mount_skin": iid})
		"mount_hair":
			_refresh_mount_preview(false, {"mount_hair": iid})


func _cancel_or_revert_hover_preview() -> void:
	if _hover_preview_timer != null:
		_hover_preview_timer.stop()
	_hover_preview_pending.clear()
	if _is_hover_previewing:
		_is_hover_previewing = false
		if _active_locker_cat == "back":
			_target_pivot_yaw = _get_back_acc_preview_yaw(GameConfig.selected_back_acc)
			_has_target_pivot_yaw = true
		_refresh_class_preview()
		_refresh_chicken_preview(false)
		_refresh_mount_preview(false)
	_update_locker_inspector_default()


func _refresh_locker_swatches() -> void:
	for csid_raw in _chick_swatch_styles.keys():
		var csid: String = String(csid_raw)
		var ssb := _chick_swatch_styles[csid] as StyleBoxFlat
		var btn := _locker_context_strip.find_child("ChickenSwatch_%s" % csid, true, false) as Button if _locker_context_strip != null else null
		if ssb != null:
			var is_sel: bool = (csid == GameConfig.selected_chicken_skin)
			ssb.border_color = GhibliUI.HONEY_GOLD if is_sel else GhibliUI.CARVED_WOOD
			ssb.set_border_width_all(3 if is_sel else 1)
		if btn != null:
			btn.text = "✓" if csid == GameConfig.selected_chicken_skin else ""
	for hcid_raw in _hair_color_swatch_styles.keys():
		var hcid: String = String(hcid_raw)
		var hsb := _hair_color_swatch_styles[hcid] as StyleBoxFlat
		var hbtn := _hair_color_swatch_buttons.get(hcid, null) as Button
		var is_sel_hc: bool = (hcid == GameConfig.selected_hero_hair_color)
		if hsb != null:
			hsb.border_color = GhibliUI.HONEY_GOLD if is_sel_hc else GhibliUI.CARVED_WOOD
			hsb.set_border_width_all(3 if is_sel_hc else 1)
			hsb.shadow_size = 3 if is_sel_hc else 1
		if hbtn != null and is_instance_valid(hbtn):
			hbtn.text = "✓" if is_sel_hc else ""
	var def_hc_btn := _hair_color_swatch_buttons.get("outfit_default", null) as Button
	if def_hc_btn != null and is_instance_valid(def_hc_btn):
		var is_def_hc: bool = (GameConfig.selected_hero_hair_color == "outfit_default")
		def_hc_btn.text = GameConfig.tr_keyed("✓ ✨ Default", "✓ ✨ เดิม") if is_def_hc else GameConfig.tr_keyed("✨ Default", "✨ เดิม")
		GhibliUI.apply_button_style(def_hc_btn, "primary_gold" if is_def_hc else "parchment", 12, 8, 2)
	if _hair_color_header_lbl != null and is_instance_valid(_hair_color_header_lbl):
		var cur_hc_def: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
		_hair_color_header_lbl.text = GameConfig.tr_keyed("🎨 Hair Color: %s", "🎨 สีผม: %s") % _short_locker_title(String(cur_hc_def.get("title", "สีเดิม")), GameConfig.selected_hero_hair_color)
	var is_en_st: bool = (GameConfig.ui_language == "en")
	for stid_raw in _skin_tone_swatch_styles.keys():
		var stid: String = String(stid_raw)
		var stsb := _skin_tone_swatch_styles[stid] as StyleBoxFlat
		var stbtn := _skin_tone_swatch_buttons.get(stid, null) as Button
		var is_sel_st: bool = (stid == GameConfig.selected_hero_skin_tone)
		if stsb != null:
			stsb.border_color = GhibliUI.HONEY_GOLD if is_sel_st else GhibliUI.CARVED_WOOD
			stsb.set_border_width_all(3 if is_sel_st else 1)
			stsb.shadow_size = 3 if is_sel_st else 1
		if stbtn != null and is_instance_valid(stbtn):
			stbtn.text = "✓" if is_sel_st else ""
	var def_st_btn := _skin_tone_swatch_buttons.get("outfit_default", null) as Button
	if def_st_btn != null and is_instance_valid(def_st_btn):
		var is_def_st: bool = (GameConfig.selected_hero_skin_tone == "outfit_default")
		def_st_btn.text = ("✓ ✨ Default" if is_def_st else "✨ Default") if is_en_st else ("✓ ✨ เดิม" if is_def_st else "✨ เดิม")
		GhibliUI.apply_button_style(def_st_btn, "primary_gold" if is_def_st else "parchment", 12, 8, 2)
	if _skin_tone_header_lbl != null and is_instance_valid(_skin_tone_header_lbl):
		var cur_st_def: Dictionary = GameConfig.get_hero_skin_tone_def(GameConfig.selected_hero_skin_tone)
		var cur_st_short: String = String(cur_st_def.get("title_en", cur_st_def.get("title", "Classic Peach"))) if is_en_st else _short_locker_title(String(cur_st_def.get("title", "สีผิวเดิม")))
		_skin_tone_header_lbl.text = ("🎨 Skin Tone: %s" if is_en_st else "🎨 สีผิว: %s") % cur_st_short


func _update_locker_inspector_default() -> void:
	if _locker_inspector_lbl == null:
		return
	var sdef: Dictionary = GameConfig.SKINS.get(GameConfig.selected_skin, GameConfig.SKINS["royal_azure"])
	var cdef: Dictionary = GameConfig.CHICKEN_SKINS.get(GameConfig.selected_chicken_skin, {})
	var c_label := _short_locker_title(String(cdef.get("title", "Blue Royal")), GameConfig.selected_chicken_skin) if GameConfig.ui_language == "en" else String(cdef.get("title", "Blue Royal")).split(" ")[0]
	if GameConfig.selected_chicken_outfit != "none":
		var co_def: Dictionary = GameConfig.get_chicken_outfit_def(GameConfig.selected_chicken_outfit)
		c_label = "%s • %s" % [c_label, _short_locker_title(String(co_def.get("title", "")), GameConfig.selected_chicken_outfit)]
	var mdef: Dictionary = GameConfig.MOUNT_SKINS.get(GameConfig.selected_mount_skin, {})
	var m_title := _short_locker_title(String(mdef.get("title", "Royal Warhorse")), GameConfig.selected_mount_skin)
	if _active_locker_cat == "hair":
		var hdef_cur: Dictionary = GameConfig.get_hero_hair_def(GameConfig.selected_hero_hair)
		var hcdef_cur: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
		_locker_inspector_lbl.text = GameConfig.tr_keyed("💇 %s  |  🎨 %s  |  ✨ %s  •  Drag to orbit head", "💇 %s  |  🎨 %s  |  ✨ %s  •  ลากหมุนดูรอบศีรษะ") % [
			_short_locker_title(String(hdef_cur.get("title", "ทรงผมเดิม")), GameConfig.selected_hero_hair),
			_short_locker_title(String(hcdef_cur.get("title", "สีเดิม")), GameConfig.selected_hero_hair_color),
			String(GameConfig.CLASSES[GameConfig.selected_class]["title"]),
		]
		return
	if _active_locker_cat == "back" and GameConfig.selected_back_acc != "none":
		var bdef: Dictionary = GameConfig.get_back_accessory_def(GameConfig.selected_back_acc)
		var b_title := _short_locker_title(String(bdef.get("title", GameConfig.selected_back_acc)), GameConfig.selected_back_acc)
		var raw_bslot := String(bdef.get("slot_label", ""))
		var b_slot := _short_locker_title(raw_bslot) if GameConfig.ui_language == "en" else raw_bslot
		_locker_inspector_lbl.text = GameConfig.tr_keyed("🎒 %s [%s]  |  ✨ %s • %s  •  Scroll to zoom", "🎒 %s [%s]  |  ✨ %s • %s  •  ล้อเมาส์ซูม") % [
			b_title,
			b_slot,
			String(GameConfig.CLASSES[GameConfig.selected_class]["title"]),
			String(sdef["title"]).split(" ")[0],
		]
		return
	var hair_badge: String = ""
	if GameConfig.selected_hero_hair != "outfit_default":
		var hdef_b: Dictionary = GameConfig.get_hero_hair_def(GameConfig.selected_hero_hair)
		var h_short: String = _short_locker_title(String(hdef_b.get("title", GameConfig.selected_hero_hair)), GameConfig.selected_hero_hair)
		if GameConfig.selected_hero_hair_color != "outfit_default":
			var hcdef_b: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
			hair_badge = "  |  💇 %s (%s)" % [h_short, _short_locker_title(String(hcdef_b.get("title", "")), GameConfig.selected_hero_hair_color)]
		else:
			hair_badge = "  |  💇 %s" % h_short
	elif GameConfig.selected_hero_hair_color != "outfit_default":
		var hcdef_only: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
		hair_badge = GameConfig.tr_keyed("  |  🎨 Hair Color: %s", "  |  🎨 สีผม: %s") % _short_locker_title(String(hcdef_only.get("title", "")), GameConfig.selected_hero_hair_color)
	if not hair_badge.is_empty():
		_locker_inspector_lbl.text = "✨ %s • %s%s  |  🐥 %s  |  🐎 %s" % [
			String(GameConfig.CLASSES[GameConfig.selected_class]["title"]),
			String(sdef["title"]).split(" ")[0],
			hair_badge,
			c_label,
			m_title,
		]
		return
	_locker_inspector_lbl.text = GameConfig.tr_keyed("✨ %s • %s  |  🐥 %s  |  🐎 %s  •  Scroll to zoom", "✨ %s • %s  |  🐥 %s  |  🐎 %s  •  ล้อเมาส์ซูม") % [
		String(GameConfig.CLASSES[GameConfig.selected_class]["title"]),
		String(sdef["title"]).split(" ")[0],
		c_label,
		m_title,
	]


func _sync_header_preset_controls() -> void:
	if _header_preset_opt == null or not is_instance_valid(_header_preset_opt):
		return
	GameConfig._ensure_wardrobe_presets_size()
	var idx: int = clampi(_header_preset_opt.selected, 0, GameConfig.WARDROBE_PRESET_SLOTS - 1)
	var slot_data: Dictionary = GameConfig.wardrobe_presets[idx]
	if _header_preset_load_btn != null and is_instance_valid(_header_preset_load_btn):
		_header_preset_load_btn.disabled = slot_data.is_empty()
	if _header_preset_rename_edit != null and is_instance_valid(_header_preset_rename_edit):
		_header_preset_rename_edit.text = String(slot_data.get("name", "")) if not slot_data.is_empty() else ""


func apply_wardrobe_preset_ui(slot_idx: int) -> bool:
	if not GameConfig.load_wardrobe_preset(slot_idx, true):
		return false
	AudioManager.play_sfx("emote_sparkle", -4.0)
	_populate_outfits()
	_sync_option_by_meta(_hero_hair_opt, GameConfig.selected_hero_hair)
	_sync_option_by_meta(_hero_hair_color_opt, GameConfig.selected_hero_hair_color)
	_sync_option_by_meta(_hero_skin_tone_opt, GameConfig.selected_hero_skin_tone)
	_sync_option_by_meta(_back_acc_opt, GameConfig.selected_back_acc)
	_sync_option_by_meta(_headgear_opt, GameConfig.selected_headgear)
	_sync_option_by_meta(_chick_skin_opt, GameConfig.selected_chicken_skin)
	_sync_option_by_meta(_chick_hat_opt, GameConfig.selected_chicken_hat)
	_sync_option_by_meta(_chick_outfit_opt, GameConfig.selected_chicken_outfit)
	_sync_option_by_meta(_mount_opt, GameConfig.selected_mount_skin)
	_sync_option_by_meta(_mount_hair_opt, GameConfig.selected_mount_hair)
	if _active_locker_cat == "back":
		_target_pivot_yaw = _get_back_acc_preview_yaw(GameConfig.selected_back_acc)
		_has_target_pivot_yaw = true
	_refresh_class_preview()
	_refresh_chicken_preview(true)
	_refresh_mount_preview(true)
	_push_selection_to_net()
	_rebuild_locker_context_strip()
	_rebuild_locker_grid()
	_refresh_locker_swatches()
	_update_outfit_custom_hair_banner()
	_update_locker_inspector_default()
	return true


func apply_ghibli_theme_set_ui(set_id: String) -> Dictionary:
	var theme: Dictionary = GameConfig.apply_ghibli_theme_set(set_id, true)
	if theme.is_empty():
		return {}
	AudioManager.play_sfx("emote_sparkle", -3.0)
	_populate_outfits()
	_sync_option_by_meta(_hero_hair_opt, GameConfig.selected_hero_hair)
	_sync_option_by_meta(_hero_hair_color_opt, GameConfig.selected_hero_hair_color)
	_sync_option_by_meta(_hero_skin_tone_opt, GameConfig.selected_hero_skin_tone)
	_sync_option_by_meta(_back_acc_opt, GameConfig.selected_back_acc)
	_sync_option_by_meta(_headgear_opt, GameConfig.selected_headgear)
	_sync_option_by_meta(_chick_skin_opt, GameConfig.selected_chicken_skin)
	_sync_option_by_meta(_chick_hat_opt, GameConfig.selected_chicken_hat)
	_sync_option_by_meta(_chick_outfit_opt, GameConfig.selected_chicken_outfit)
	_sync_option_by_meta(_mount_opt, GameConfig.selected_mount_skin)
	_sync_option_by_meta(_mount_hair_opt, GameConfig.selected_mount_hair)
	if _focus_chicken:
		toggle_chicken_focus()
	if _focus_mount:
		toggle_mount_focus()
	_cam_mode = "hero_full"
	_target_pivot_yaw = 0.0
	_has_target_pivot_yaw = true
	_refresh_class_preview()
	_refresh_chicken_preview(false)
	_refresh_mount_preview(false)
	_play_stage_cast_vfx(theme.get("accent", GhibliUI.HONEY_GOLD), 0.72)
	_push_selection_to_net()
	_rebuild_locker_context_strip()
	_rebuild_locker_grid()
	_refresh_locker_swatches()
	_update_outfit_custom_hair_banner()
	if _locker_inspector_lbl != null:
		_locker_inspector_lbl.text = GameConfig.tr_keyed(
			"🎬 Equipped %s full set (Hero + Hair + Hat + Back + Chicken + Mount)!",
			"🎬 ใส่เซต %s ครบทั้งฮีโร่ + ทรงผม + หมวก + หลัง + ไก่ + ม้าแล้ว!"
		) % _get_theme_set_display_name(theme)
	return theme


func _sync_locker_filter_chip_styles() -> void:
	var is_hair_cat: bool = (_active_locker_cat == "hair")
	for cid in _locker_filter_chip_buttons.keys():
		var cid_str: String = String(cid)
		var cbtn := _locker_filter_chip_buttons[cid] as Button
		if is_instance_valid(cbtn):
			if cid_str in ["cute", "cool"]:
				cbtn.visible = is_hair_cat
			elif cid_str in ["arm_waist", "wings_back", "ghibli"]:
				cbtn.visible = not is_hair_cat
			else:
				cbtn.visible = true
			if cid_str == "equipped":
				cbtn.text = GameConfig.tr_ui("locker_chip_equipped") if GameConfig.ui_language == "en" else ("ที่ใส่" if is_hair_cat else "สวมอยู่")
			GhibliUI.apply_button_style(cbtn, "primary_gold" if cid_str == _locker_filter_chip else "parchment", 6, 4, 2)


func set_locker_filter_chip(chip_id: String, play_sfx: bool = true) -> void:
	if chip_id in ["arm_waist", "wings_back"] and _active_locker_cat != "back":
		_locker_filter_chip = chip_id
		select_locker_category("back", play_sfx)
		_sync_locker_filter_chip_styles()
		return
	if chip_id in ["cute", "cool"] and _active_locker_cat != "hair":
		_locker_filter_chip = chip_id
		select_locker_category("hair", play_sfx)
		_sync_locker_filter_chip_styles()
		return
	if play_sfx:
		AudioManager.play_sfx("ui_click", -6.0)
	_locker_filter_chip = chip_id
	_sync_locker_filter_chip_styles()
	_rebuild_locker_grid()


func _is_ghibli_cosmetic(_cat_id: String, item_id: String, title: String) -> bool:
	var low := ("%s %s" % [item_id, title]).to_lower()
	if "ghibli" in low or "จิบลิ" in low or "miyazaki" in low:
		return true
	for kw in [
		"kiki", "totoro", "howl", "haku", "chihiro", "nausicaa", "ponyo",
		"arrietty", "kaguya", "marnie", "porco", "fio", "pazu", "laputa",
		"calcifer", "soot", "kodama", "jiji", "teto", "ashitaka", "mononoke",
		"sophie", "baron", "jiro", "sosuke", "sho", "bathhouse", "alpine",
		"desert", "oasis", "meadow", "adriatic", "spirit", "konpeito", "yakul",
		"ohmu", "kushana", "arren", "yuzu", "onsen", "sunflower", "noface",
		"origami", "seaplane", "harbor", "borrower", "clover", "lunar", "marsh", "sky_glider"
	]:
		if kw in low:
			return true
	return false


func _update_chicken_outfit_warn_banner() -> void:
	if _chicken_outfit_warn_banner == null or not is_instance_valid(_chicken_outfit_warn_banner):
		return
	if GameConfig.selected_chicken_outfit == "none":
		_chicken_outfit_warn_banner.visible = false
		return
	var co_def: Dictionary = GameConfig.get_chicken_outfit_def(GameConfig.selected_chicken_outfit)
	var hides_hat: bool = bool(co_def.get("hides_hat", true))
	_chicken_outfit_warn_banner.visible = true
	if _chicken_outfit_warn_lbl != null and is_instance_valid(_chicken_outfit_warn_lbl):
		if hides_hat:
			_chicken_outfit_warn_lbl.text = GameConfig.tr_keyed(
				"💡 This suit covers the head — select 'Classic Bare Feathers' to show chicken hats",
				"💡 ชุดไก่นี้คลุมศีรษะอัตโนมัติ — เลือก 'ไม่ใส่ชุด' หากต้องการโชว์หมวกไก่"
			)
		else:
			_chicken_outfit_warn_lbl.text = GameConfig.tr_keyed(
				"✨ This scarf pairs cleanly with any chicken hat (hat stays visible)",
				"✨ ชุดผ้าพันคอนี้ใส่คู่กับหมวกไก่ได้ทันที (ไม่ซ่อนหมวก)"
			)


func _update_outfit_custom_hair_banner() -> void:
	if _outfit_custom_hair_banner == null or not is_instance_valid(_outfit_custom_hair_banner):
		return
	var has_custom_hair: bool = (GameConfig.selected_hero_hair != "outfit_default")
	var has_custom_col: bool = (GameConfig.selected_hero_hair_color != "outfit_default")
	if not has_custom_hair and not has_custom_col:
		_outfit_custom_hair_banner.visible = false
		return
	_outfit_custom_hair_banner.visible = true
	if _outfit_custom_hair_lbl != null and is_instance_valid(_outfit_custom_hair_lbl):
		if has_custom_hair and has_custom_col:
			var hdef: Dictionary = GameConfig.get_hero_hair_def(GameConfig.selected_hero_hair)
			var hcdef: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
			_outfit_custom_hair_lbl.text = GameConfig.tr_keyed("💇 Custom Hair: %s • %s", "💇 ทรงผมแยก: %s • %s") % [
				_short_locker_title(String(hdef.get("title", GameConfig.selected_hero_hair)), GameConfig.selected_hero_hair),
				_short_locker_title(String(hcdef.get("title", "")), GameConfig.selected_hero_hair_color)
			]
		elif has_custom_hair:
			var hdef_only: Dictionary = GameConfig.get_hero_hair_def(GameConfig.selected_hero_hair)
			_outfit_custom_hair_lbl.text = GameConfig.tr_keyed("💇 Custom Hair: %s", "💇 กำลังใช้ทรงผมแยก: %s") % _short_locker_title(String(hdef_only.get("title", GameConfig.selected_hero_hair)), GameConfig.selected_hero_hair)
		else:
			var hcdef_only: Dictionary = GameConfig.get_hero_hair_color_def(GameConfig.selected_hero_hair_color)
			_outfit_custom_hair_lbl.text = GameConfig.tr_keyed("🎨 Custom Hair Color: %s", "🎨 กำลังใช้สีผมแยก: %s") % _short_locker_title(String(hcdef_only.get("title", "")), GameConfig.selected_hero_hair_color)


func toggle_lan_discovery(play_sfx: bool = true) -> bool:
	if play_sfx:
		AudioManager.play_sfx("ui_click", -5.0)
	if _lan_scanning:
		_stop_lan_discovery_safe()
		return false
	_lan_scanning = true
	_lan_poll_accum = 0.0
	_lan_last_hosts_sig = "__init__"
	if NetworkManager != null and NetworkManager.has_method("start_lan_discovery"):
		NetworkManager.call("start_lan_discovery")
	if _lan_scan_btn != null and is_instance_valid(_lan_scan_btn):
		_lan_scan_btn.text = GameConfig.tr_ui("lan_scan_stop_btn")
		GhibliUI.apply_button_style(_lan_scan_btn, "primary_gold", 8, 10, 6)
	if _lan_scan_lbl != null and is_instance_valid(_lan_scan_lbl):
		_lan_scan_lbl.text = GameConfig.tr_ui("lan_scan_active")
	_refresh_discovered_lan_hosts()
	return true


func _stop_lan_discovery_safe() -> void:
	if _lan_scanning and NetworkManager != null and NetworkManager.has_method("stop_lan_discovery"):
		NetworkManager.call("stop_lan_discovery")
	_lan_scanning = false
	if _lan_scan_btn != null and is_instance_valid(_lan_scan_btn):
		_lan_scan_btn.text = GameConfig.tr_ui("lan_scan_btn")
		GhibliUI.apply_button_style(_lan_scan_btn, "sage", 8, 10, 6)


func _refresh_discovered_lan_hosts() -> void:
	if _lan_hosts_box == null or not is_instance_valid(_lan_hosts_box):
		return
	var hosts: Array = []
	if NetworkManager != null and NetworkManager.has_method("get_discovered_lan_hosts"):
		var raw: Variant = NetworkManager.call("get_discovered_lan_hosts")
		if raw is Array:
			hosts = raw as Array
	var sig_parts: PackedStringArray = PackedStringArray()
	for h_raw in hosts:
		if h_raw is Dictionary:
			var hd: Dictionary = h_raw
			sig_parts.append("%s|%s|%s|%d|%d|%s" % [
				String(hd.get("ip", "")),
				String(hd.get("host_name", "")),
				String(hd.get("mode", "")),
				int(hd.get("players", 1)),
				int(hd.get("port", GameConfig.DEFAULT_PORT)),
				String(hd.get("realm_mod", "classic"))
			])
	var new_sig := ";".join(sig_parts)
	if new_sig == _lan_last_hosts_sig:
		return
	_lan_last_hosts_sig = new_sig
	for ch in _lan_hosts_box.get_children():
		_lan_hosts_box.remove_child(ch)
		ch.queue_free()
	if hosts.is_empty():
		if _lan_scan_lbl != null and is_instance_valid(_lan_scan_lbl):
			_lan_scan_lbl.text = GameConfig.tr_ui("lan_scan_empty_active") if _lan_scanning else GameConfig.tr_ui("lan_scan_empty_idle")
		return
	if _lan_scan_lbl != null and is_instance_valid(_lan_scan_lbl):
		_lan_scan_lbl.text = GameConfig.tr_ui("lan_scan_found_fmt") % hosts.size()
	for h_raw in hosts:
		if not (h_raw is Dictionary):
			continue
		var hd: Dictionary = h_raw
		var h_ip: String = String(hd.get("ip", "127.0.0.1"))
		var h_name: String = String(hd.get("host_name", "Host"))
		var h_mode: String = String(hd.get("mode", "duo_coop"))
		var h_players: int = int(hd.get("players", 1))
		var h_port: int = int(hd.get("port", GameConfig.DEFAULT_PORT))
		var h_mod: String = String(hd.get("realm_mod", "classic"))
		var has_custom_mod: bool = RealmModifierService.is_custom(h_mod)
		var hbtn := Button.new()
		hbtn.name = "LanHostBtn_%s" % h_ip.replace(".", "_")
		if has_custom_mod:
			var is_en_disc: bool = (GameConfig.ui_language == "en")
			hbtn.text = "%s (%s) • %s • %dP\n✨ %s — %s" % [h_name, h_ip, h_mode.to_upper(), h_players, RealmModifierService.get_badge_text(h_mod, is_en_disc), GameConfig.tr_keyed("Click to Join!", "คลิกเข้าร่วม!")]
		else:
			hbtn.text = GameConfig.tr_ui("lan_host_btn_fmt") % [h_name, h_ip, h_port, h_mode.to_upper(), h_players]
		hbtn.custom_minimum_size = Vector2(0, 48 if has_custom_mod else 34)
		hbtn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		hbtn.clip_text = true
		hbtn.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(hbtn, "cerulean", 7, 10, 4)
		hbtn.pressed.connect(func():
			AudioManager.play_sfx("ui_click", -5.0)
			if _host_box != null:
				_host_box.visible = false
			if _join_box != null:
				_join_box.visible = true
			if _ip_edit != null:
				_ip_edit.text = h_ip
			GameConfig.port = h_port
			_on_join_clicked()
		)
		_lan_hosts_box.add_child(hbtn)


func _refresh_career_dashboard() -> void:
	var acc_prog: Dictionary = GameConfig.get_account_level_progress()
	var acc_lv: int = int(acc_prog.get("level", GameConfig.account_level))
	var xp_in: int = int(acc_prog.get("xp_in_level", 0))
	var xp_need: int = int(acc_prog.get("xp_needed", 100))
	var title_def: Dictionary = GameConfig.get_title_def(GameConfig.selected_title_id)
	var is_en_career: bool = (GameConfig.ui_language == "en")
	var title_txt: String = String(title_def.get("en", title_def.get("title", "Adventurer Chick"))) if is_en_career else String(title_def.get("title", "🐥 ลูกเจี๊ยบนักผจญภัย"))
	var title_col: Color = title_def.get("color", Color(1.0, 0.90, 0.56))

	var lobby_emb: Dictionary = GameConfig.get_lobby_emblem_for_player()
	var emb_icon: String = String(lobby_emb.get("icon", "🐥"))
	var emb_lbl: String = String(lobby_emb.get("label", "Lv.%d" % acc_lv))
	var prank: Dictionary = GameConfig.get_prestige_rank_info()
	var prank_icon: String = String(prank.get("icon", "🥉"))
	var prank_title: String = String(prank.get("title_en", "Bronze")) if is_en_career else String(prank.get("title_th", "บรอนซ์"))
	if _lobby_title_lbl != null and is_instance_valid(_lobby_title_lbl):
		_lobby_title_lbl.text = "%s %s" % [emb_icon, title_txt]
		_lobby_title_lbl.add_theme_color_override("font_color", title_col)
	if _career_lbl != null and is_instance_valid(_career_lbl):
		_career_lbl.text = "%s %s • Lv.%d • 🏆 %d/%d • ⚔️ %d" % [prank_icon, prank_title, acc_lv, GameConfig.career_wins, GameConfig.career_matches, GameConfig.career_kills]
	if _career_xp_lvl_lbl != null and is_instance_valid(_career_xp_lvl_lbl):
		_career_xp_lvl_lbl.text = "%s Account Lv.%d (%s) • %s" % [emb_icon, acc_lv, emb_lbl, title_txt]
	if _career_xp_bar != null and is_instance_valid(_career_xp_bar):
		_career_xp_bar.max_value = float(maxi(1, xp_need))
		_career_xp_bar.value = float(xp_in)
	if _career_xp_detail_lbl != null and is_instance_valid(_career_xp_detail_lbl):
		_career_xp_detail_lbl.text = ("%d / %d XP to Lv.%d (%d Total XP) • All %d cosmetics unlocked 100%% free!" % [xp_in, xp_need, acc_lv + 1, int(acc_prog.get("total_xp", 0)), GameConfig.get_total_free_cosmetics_count()]) if is_en_career else ("%d / %d XP สู่ Lv.%d (รวม %d XP) • แฟชั่นทุกชิ้นปลดล็อกฟรี 100%%" % [xp_in, xp_need, acc_lv + 1, int(acc_prog.get("total_xp", 0))])

	# Refresh Round 85 Prestige Rank Tier & Daily/Weekly Rotating Contracts Card
	if _prestige_rank_badge_lbl != null and is_instance_valid(_prestige_rank_badge_lbl):
		var sc_cur: int = int(prank.get("score", 0))
		var sc_nxt: int = int(prank.get("next_score", 600))
		var stamps_n: int = GameConfig.get_explorer_stamp_count()
		if bool(prank.get("is_max", false)):
			_prestige_rank_badge_lbl.text = ("%s %s (MAX • %d Pts) • 📖 Stamps %d/14" % [prank_icon, prank_title, sc_cur, stamps_n]) if is_en_career else ("%s %s (สูงสุด • %d แต้ม) • 📖 ตราประทับ %d/14" % [prank_icon, prank_title, sc_cur, stamps_n])
		else:
			_prestige_rank_badge_lbl.text = ("%s %s (%d / %d Pts) • 📖 Stamps %d/14" % [prank_icon, prank_title, sc_cur, sc_nxt, stamps_n]) if is_en_career else ("%s %s (%d / %d แต้ม) • 📖 ตราประทับ %d/14" % [prank_icon, prank_title, sc_cur, sc_nxt, stamps_n])
	if _prestige_rank_bar != null and is_instance_valid(_prestige_rank_bar):
		_prestige_rank_bar.max_value = 100.0
		_prestige_rank_bar.value = float(prank.get("ratio", 0.0)) * 100.0
	var rot_c: Dictionary = GameConfig.get_rotating_contracts_for_date()
	var d_c: Dictionary = rot_c["daily"]
	var w_c: Dictionary = rot_c["weekly"]
	if _daily_contract_lbl != null and is_instance_valid(_daily_contract_lbl):
		var d_name: String = String(d_c["title_en"]) if is_en_career else String(d_c["title_th"])
		var d_stat: String = GameConfig.tr_ui("contract_claimed") if bool(d_c["done"]) else ("%d / %d" % [int(floorf(float(d_c["progress"]))), int(d_c["target"])])
		_daily_contract_lbl.text = "%s: %s %s (%s • +%d XP)" % [GameConfig.tr_ui("daily_contract_tag"), String(d_c["icon"]), d_name, d_stat, int(d_c["xp"])]
	if _weekly_contract_lbl != null and is_instance_valid(_weekly_contract_lbl):
		var w_name: String = String(w_c["title_en"]) if is_en_career else String(w_c["title_th"])
		var w_stat: String = GameConfig.tr_ui("contract_claimed") if bool(w_c["done"]) else ("%d / %d" % [int(floorf(float(w_c["progress"]))), int(w_c["target"])])
		_weekly_contract_lbl.text = "%s: %s %s (%s • +%d XP)" % [GameConfig.tr_ui("weekly_contract_tag"), String(w_c["icon"]), w_name, w_stat, int(w_c["xp"])]

	if _career_stat_vals.has("wins") and is_instance_valid(_career_stat_vals["wins"]):
		(_career_stat_vals["wins"] as Label).text = "%d / %d" % [GameConfig.career_wins, GameConfig.career_matches]
	if _career_stat_vals.has("kills") and is_instance_valid(_career_stat_vals["kills"]):
		(_career_stat_vals["kills"] as Label).text = "%d" % GameConfig.career_kills
	if _career_stat_vals.has("assists") and is_instance_valid(_career_stat_vals["assists"]):
		(_career_stat_vals["assists"] as Label).text = "%d" % GameConfig.career_assists
	if _career_stat_vals.has("dmg") and is_instance_valid(_career_stat_vals["dmg"]):
		(_career_stat_vals["dmg"] as Label).text = "%d" % GameConfig.career_best_damage

	# Round 62: 5-Boss Elemental Pantheon Trophy Codex
	if _boss_codex_summary_lbl != null and is_instance_valid(_boss_codex_summary_lbl):
		var conquered_n: int = GameConfig.get_unique_bosses_conquered()
		var total_bosses: int = GameConfig.WORLD_BOSS_CODEX.size()
		if conquered_n >= total_bosses and total_bosses > 0:
			_boss_codex_summary_lbl.text = ("Defeated %d / %d Bosses • 👑 All Elements Conquered!" % [conquered_n, total_bosses]) if is_en_career else ("ปราบแล้ว %d / %d บอส • 👑 ครบทุกธาตุ!" % [conquered_n, total_bosses])
			_boss_codex_summary_lbl.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.24))
		else:
			_boss_codex_summary_lbl.text = GameConfig.tr_ui("career_boss_sub_fmt") % [conquered_n]
			_boss_codex_summary_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
	if _boss_codex_grid != null and is_instance_valid(_boss_codex_grid):
		for ch in _boss_codex_grid.get_children():
			_boss_codex_grid.remove_child(ch)
			ch.queue_free()
		for bdef in GameConfig.WORLD_BOSS_CODEX:
			var bid: String = String(bdef["id"])
			var bicon: String = String(bdef["icon"])
			var bthai: String = String(bdef["thai"])
			var bname: String = String(bdef["name"])
			var bbiome: String = String(bdef["biome_thai"])
			var bbless: String = String(bdef["blessing_thai"])
			var bcol: Color = bdef.get("color", GhibliUI.HONEY_GOLD)
			var bkills: int = maxi(0, int(GameConfig.career_boss_kills.get(bid, 0)))
			var is_conq: bool = (bkills >= 1)

			var bcard := PanelContainer.new()
			bcard.name = "BossCodexCard_%s" % bid
			bcard.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			bcard.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.HONEY_GOLD if is_conq else bcol.darkened(0.18), 8, 8, 6, Color(0.996, 0.968, 0.878, 0.99) if is_conq else GhibliUI.PARCHMENT_CARD, 2 if is_conq else 1))
			_boss_codex_grid.add_child(bcard)

			var bh := HBoxContainer.new()
			bh.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			bh.add_theme_constant_override("separation", 7)
			bcard.add_child(bh)

			var ic_pill := PanelContainer.new()
			ic_pill.custom_minimum_size = Vector2(30, 30)
			ic_pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			ic_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.17, 0.14, 0.10, 0.92), GhibliUI.HONEY_GOLD if is_conq else bcol, 7, 1, 1, 2, 2))
			bh.add_child(ic_pill)
			var ic_lbl := Label.new()
			ic_lbl.text = bicon
			ic_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			ic_lbl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			ic_lbl.add_theme_font_size_override("font_size", 15)
			ic_pill.add_child(ic_lbl)

			var info_vb := VBoxContainer.new()
			info_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			info_vb.add_theme_constant_override("separation", 1)
			bh.add_child(info_vb)
			var bn_lbl := Label.new()
			bn_lbl.text = bname if is_en_career else ("%s (%s)" % [bthai, bname])
			bn_lbl.clip_text = true
			bn_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
			bn_lbl.add_theme_font_size_override("font_size", 12)
			bn_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
			info_vb.add_child(bn_lbl)
			var bb_lbl := Label.new()
			if is_en_career:
				var en_boss_sub := {
					"titan": "Crown Forge • +250 Armor • +120 Shards • 1 Perk",
					"forest_stag": "Ancient Spirit Forest • +200 HP • +120 Shards • 1 Perk",
					"magma_colossus": "Calcifer Caldera • Ember Boon • +150 Shards • 1 Perk",
					"frost_wyrm": "Frostpeak Alpine • +250 Max Armor • +150 Shards",
					"sun_sphinx": "Golden Dunes Oasis • +200 Max HP & -10% CD • +150 Shards"
				}
				bb_lbl.text = "📍 %s" % String(en_boss_sub.get(bid, bname))
			else:
				bb_lbl.text = "📍 %s • %s" % [bbiome, bbless]
			bb_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			bb_lbl.add_theme_font_size_override("font_size", 12)
			bb_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
			info_vb.add_child(bb_lbl)

			var cnt_pill := PanelContainer.new()
			cnt_pill.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			cnt_pill.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.24, 0.17, 0.05, 0.95), GhibliUI.HONEY_GOLD, 6, 1, 1, 7, 3) if is_conq else GhibliUI.make_parchment_style(GhibliUI.CARVED_WOOD, 6, 7, 3, GhibliUI.VELLUM_ALT, 1))
			bh.add_child(cnt_pill)
			var cnt_lbl := Label.new()
			cnt_lbl.name = "BossCodexCount_%s" % bid
			if is_en_career:
				cnt_lbl.text = ("👑 Slain %dx" % bkills) if is_conq else "Slain 0x"
			else:
				cnt_lbl.text = ("👑 ปราบแล้ว %d ครั้ง" % bkills) if is_conq else "ปราบแล้ว 0 ครั้ง"
			cnt_lbl.add_theme_font_size_override("font_size", 12)
			cnt_lbl.add_theme_color_override("font_color", Color(1.0, 0.94, 0.56) if is_conq else GhibliUI.INK_MUTED)
			cnt_pill.add_child(cnt_lbl)

	# Populate Prestige Title OptionButton & 1-line unlocked count summary (Round 84: zero 23-button clutter wall!)
	var unlocked_title_cnt: int = 0
	if _career_title_opt != null and is_instance_valid(_career_title_opt):
		_career_title_opt.clear()
		var sel_t_idx: int = 0
		var idx_counter: int = 0
		for t_key_raw in GameConfig.PRESTIGE_TITLES.keys():
			var t_key: String = String(t_key_raw)
			if not GameConfig.is_title_unlocked(t_key):
				continue
			unlocked_title_cnt += 1
			var td: Dictionary = GameConfig.PRESTIGE_TITLES[t_key]
			var td_label: String = String(td.get("en", td["title"])) if is_en_career else String(td["title"])
			_career_title_opt.add_item(td_label)
			_career_title_opt.set_item_metadata(idx_counter, t_key)
			if t_key == GameConfig.selected_title_id:
				sel_t_idx = idx_counter
			idx_counter += 1
		if _career_title_opt.item_count > 0:
			_career_title_opt.select(sel_t_idx)
	if _career_title_summary_lbl != null and is_instance_valid(_career_title_summary_lbl):
		_career_title_summary_lbl.text = GameConfig.tr_ui("career_titles_unlocked_fmt") % [unlocked_title_cnt, GameConfig.PRESTIGE_TITLES.size()]

	# 4-Class Mastery Progress Bars (Lv.1-10) + Round 80 Per-Class Win% / KDA / Avg DMG & Mastery Emblems!
	var per_class_stats: Dictionary = GameConfig.get_per_class_career_stats()
	if _career_mastery_box != null and is_instance_valid(_career_mastery_box):
		for ch in _career_mastery_box.get_children():
			_career_mastery_box.remove_child(ch)
			ch.queue_free()
		for cid in ["warrior", "mage", "hunter", "assassin"]:
			var cdef: Dictionary = GameConfig.CLASSES[cid]
			var mp: Dictionary = GameConfig.get_class_mastery_progress(cid)
			var clv: int = int(mp.get("level", 1))
			var c_col: Color = cdef.get("color", GhibliUI.HONEY_GOLD)
			var c_emb: String = "🔥" if clv >= 10 else ("✦" if clv >= 5 else "•")
			var cstat: Dictionary = per_class_stats.get(cid, {}) as Dictionary
			var cm_cnt: int = int(cstat.get("matches", 0))
			var row_vb := VBoxContainer.new()
			row_vb.name = "ClassMasteryRow_%s" % cid
			row_vb.add_theme_constant_override("separation", 2)
			_career_mastery_box.add_child(row_vb)
			var top_r := HBoxContainer.new()
			row_vb.add_child(top_r)
			var cl_lbl := Label.new()
			cl_lbl.text = "%s %s — Mastery Lv.%d/%d" % [c_emb, String(cdef["title"]), clv, GameConfig.CLASS_MASTERY_MAX_LEVEL]
			cl_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			cl_lbl.add_theme_font_size_override("font_size", 12)
			cl_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
			top_r.add_child(cl_lbl)
			var cxp_lbl := Label.new()
			cxp_lbl.text = "MAX" if bool(mp.get("is_max", false)) else ("%d/%d XP" % [int(mp.get("xp_in_level", 0)), int(mp.get("xp_needed", 80))])
			cxp_lbl.add_theme_font_size_override("font_size", 12)
			cxp_lbl.add_theme_color_override("font_color", c_col.darkened(0.25))
			top_r.add_child(cxp_lbl)
			var cstat_lbl := Label.new()
			cstat_lbl.name = "ClassStatsLbl_%s" % cid
			if cm_cnt > 0:
				var m_unit := "match" if cm_cnt == 1 else "matches"
				if is_en_career:
					cstat_lbl.text = "Win %.0f%% • KDA %.2f • Avg DMG %d (%d %s)" % [float(cstat.get("win_rate", 0.0)), float(cstat.get("kda", 0.0)), int(round(float(cstat.get("avg_damage", 0.0)))), cm_cnt, m_unit]
				else:
					cstat_lbl.text = "Win %.0f%% • KDA %.2f • Avg DMG %d (%d แมตช์)" % [float(cstat.get("win_rate", 0.0)), float(cstat.get("kda", 0.0)), int(round(float(cstat.get("avg_damage", 0.0)))), cm_cnt]
			else:
				cstat_lbl.text = "Win 0% • KDA 0.00 • Avg DMG 0 (No matches yet)" if is_en_career else "Win 0% • KDA 0.00 • Avg DMG 0 (ยังไม่ได้เล่น)"
			cstat_lbl.add_theme_font_size_override("font_size", 12)
			cstat_lbl.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
			row_vb.add_child(cstat_lbl)
			var cbar := GhibliUI.make_storybook_progress_bar(c_col, 240, 8, false)
			cbar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			cbar.max_value = float(maxi(1, int(mp.get("xp_needed", 80))))
			cbar.value = float(int(mp.get("xp_in_level", 0)))
			row_vb.add_child(cbar)

	# Round 80: Dynamic 25-Match Career History Feed
	if _history_box != null and is_instance_valid(_history_box):
		for ch in _history_box.get_children():
			_history_box.remove_child(ch)
			ch.queue_free()
		if GameConfig.career_history.is_empty():
			var empty_h := Label.new()
			empty_h.text = GameConfig.tr_keyed(
				"• No match history yet — play a match to record up to %d recent games!",
				"• ยังไม่มีประวัติ — เริ่มเล่นเพื่อบันทึกสถิติสูงสุด %d แมตช์ล่าสุด!"
			) % GameConfig.CAREER_HISTORY_MAX
			empty_h.add_theme_font_size_override("font_size", 12)
			empty_h.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
			_history_box.add_child(empty_h)
		else:
			for hi in range(mini(GameConfig.CAREER_HISTORY_MAX, GameConfig.career_history.size())):
				var he: Dictionary = GameConfig.career_history[hi]
				var is_w := bool(he.get("win", false))
				var c_key := String(he.get("cls", "warrior"))
				var c_title := String(GameConfig.CLASSES.get(c_key, {}).get("title", c_key.capitalize()))
				var hl := Label.new()
				hl.name = "CareerHistoryRow_%d" % hi
				hl.text = "#%d %s %s • %dK/%dA • %d DMG (%s)" % [hi + 1, "👑 WIN" if is_w else "☠️ LOSS", c_title, int(he.get("kills", 0)), int(he.get("assists", 0)), int(he.get("dmg", 0)), String(he.get("mode", "solo")).to_upper()]
				hl.add_theme_font_size_override("font_size", 12)
				hl.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.22) if is_w else GhibliUI.TERRACOTTA)
				_history_box.add_child(hl)

	# Persistent MVP Badges Trophy Case
	if _career_mvp_box != null and is_instance_valid(_career_mvp_box):
		for ch in _career_mvp_box.get_children():
			_career_mvp_box.remove_child(ch)
			ch.queue_free()
		var mvp_hdr := Label.new()
		mvp_hdr.text = GameConfig.tr_keyed(
			"🎖️ MVP Badges Trophy Case (%d Earned)",
			"🎖️ ตู้ถ้วยรางวัล MVP Badges (%d แบบ)"
		) % GameConfig.career_mvp_badges.size()
		mvp_hdr.add_theme_font_size_override("font_size", 13)
		mvp_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		_career_mvp_box.add_child(mvp_hdr)
		if GameConfig.career_mvp_badges.is_empty():
			var empty_m := Label.new()
			empty_m.text = GameConfig.tr_keyed(
				"• No MVP badges yet — finish matches to earn permanent accolades!",
				"• ยังไม่มีเหรียญ MVP — เล่นจบแมตช์เพื่อสะสมเหรียญเกียรติยศถาวร!"
			)
			empty_m.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			empty_m.add_theme_font_size_override("font_size", 12)
			empty_m.add_theme_color_override("font_color", GhibliUI.INK_MUTED)
			_career_mvp_box.add_child(empty_m)
		else:
			var mgrid := GridContainer.new()
			mgrid.columns = 2
			mgrid.add_theme_constant_override("h_separation", 6)
			mgrid.add_theme_constant_override("v_separation", 5)
			_career_mvp_box.add_child(mgrid)
			for b_name_raw in GameConfig.career_mvp_badges.keys():
				var b_name: String = String(b_name_raw)
				var b_cnt: int = int(GameConfig.career_mvp_badges[b_name_raw])
				var bp := PanelContainer.new()
				bp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				bp.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(GhibliUI.SLATE_HUD, GhibliUI.HONEY_GOLD, 7, 1, 1, 8, 4))
				mgrid.add_child(bp)
				var bl := Label.new()
				bl.text = "%s  ×%d" % [b_name, b_cnt]
				bl.clip_text = true
				bl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
				bl.add_theme_font_size_override("font_size", 12)
				bl.add_theme_color_override("font_color", Color(1.0, 0.92, 0.56))
				bp.add_child(bl)

	# 40 Career & Exploration Milestones
	if _career_milestones_box != null and is_instance_valid(_career_milestones_box):
		for ch in _career_milestones_box.get_children():
			_career_milestones_box.remove_child(ch)
			ch.queue_free()
		var done_count: int = 0
		for ms in GameConfig.CAREER_MILESTONES:
			var mp_c: Dictionary = GameConfig.get_milestone_progress(String(ms["id"]))
			if bool(mp_c.get("done", false)):
				done_count += 1
		var ms_hdr := Label.new()
		ms_hdr.text = GameConfig.tr_keyed(
			"🗺️ Career & Exploration Milestones (%d / %d)",
			"🗺️ ความสำเร็จ & เป้าหมายสำรวจ (%d / %d)"
		) % [done_count, GameConfig.CAREER_MILESTONES.size()]
		ms_hdr.add_theme_font_size_override("font_size", 13)
		ms_hdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		_career_milestones_box.add_child(ms_hdr)
		for ms in GameConfig.CAREER_MILESTONES:
			var ms_id: String = String(ms["id"])
			var ms_loc: Dictionary = GameConfig.get_localized_milestone_text(ms)
			var prog: Dictionary = GameConfig.get_milestone_progress(ms_id)
			var is_done: bool = bool(prog.get("done", false))
			var cur_v: int = int(prog.get("current", 0))
			var tgt_v: int = int(prog.get("target", 1))
			var mrow := VBoxContainer.new()
			mrow.name = "MilestoneRow_%s" % ms_id
			mrow.add_theme_constant_override("separation", 2)
			_career_milestones_box.add_child(mrow)
			var mh := HBoxContainer.new()
			mrow.add_child(mh)
			var ml := Label.new()
			ml.text = "%s %s %s" % ["✅" if is_done else "○", String(ms["icon"]), String(ms_loc["title"])]
			ml.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			ml.clip_text = true
			ml.tooltip_text = "%s (+%d XP)" % [String(ms_loc["desc"]), int(ms.get("xp_bonus", 0))]
			ml.add_theme_font_size_override("font_size", 12)
			ml.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.24) if is_done else GhibliUI.INK_ESPRESSO)
			mh.add_child(ml)
			var mv := Label.new()
			mv.text = "%d/%d" % [cur_v, tgt_v]
			mv.add_theme_font_size_override("font_size", 12)
			mv.add_theme_color_override("font_color", GhibliUI.SAGE_EMERALD.darkened(0.24) if is_done else GhibliUI.INK_MUTED)
			mh.add_child(mv)
			var mbar := GhibliUI.make_storybook_progress_bar(GhibliUI.SAGE_EMERALD if is_done else GhibliUI.SKY_CERULEAN, 220, 6, false)
			mbar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			mbar.max_value = float(maxi(1, tgt_v))
			mbar.value = float(mini(cur_v, tgt_v))
			mrow.add_child(mbar)


func _rebuild_wardrobe_presets() -> void:
	GameConfig._ensure_wardrobe_presets_size()
	if _header_preset_opt != null and is_instance_valid(_header_preset_opt):
		var prev_sel: int = clampi(_header_preset_opt.selected, 0, GameConfig.WARDROBE_PRESET_SLOTS - 1) if _header_preset_opt.item_count > 0 else 0
		_header_preset_opt.clear()
		for pi in range(GameConfig.WARDROBE_PRESET_SLOTS):
			var sd: Dictionary = GameConfig.wardrobe_presets[pi]
			var item_txt: String = ("%d: %s" % [pi + 1, String(sd.get("name", "Custom"))]) if not sd.is_empty() else (GameConfig.tr_keyed("%d: (Empty)", "%d: (ว่าง)") % (pi + 1))
			_header_preset_opt.add_item(item_txt)
			_header_preset_opt.set_item_metadata(pi, pi)
		_header_preset_opt.select(prev_sel)
		_sync_header_preset_controls()

	if _locker_preset_box == null:
		return
	for ch in _locker_preset_box.get_children():
		_locker_preset_box.remove_child(ch)
		ch.queue_free()
	var phdr := Label.new()
	phdr.text = GameConfig.tr_keyed(
		"⭐ Saved Wardrobe Presets (%d Slots):",
		"⭐ ชุดเซตส่วนตัว (Saved Wardrobe Presets — %d ช่อง):"
	) % GameConfig.WARDROBE_PRESET_SLOTS
	phdr.add_theme_font_size_override("font_size", 12)
	phdr.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	_locker_preset_box.add_child(phdr)

	for pi in range(GameConfig.WARDROBE_PRESET_SLOTS):
		var slot_data: Dictionary = GameConfig.wardrobe_presets[pi]
		var card := PanelContainer.new()
		card.name = "WardrobePresetSlot_%d" % pi
		card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 8, 8, 6, GhibliUI.VELLUM_ALT, 1))
		_locker_preset_box.add_child(card)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 6)
		card.add_child(row)
		var slot_lbl := Label.new()
		slot_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		slot_lbl.clip_text = true
		slot_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		slot_lbl.add_theme_font_size_override("font_size", 12)
		slot_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
		if slot_data.is_empty():
			slot_lbl.text = GameConfig.tr_keyed("Slot %d: (Empty — Click Save for current look)", "ช่องที่ %d: (ว่าง — กดบันทึกชุดปัจจุบัน)") % (pi + 1)
		else:
			slot_lbl.text = GameConfig.tr_keyed("⭐ Slot %d: %s", "⭐ ช่อง %d: %s") % [pi + 1, String(slot_data.get("name", "Custom"))]
		row.add_child(slot_lbl)

		var save_b := Button.new()
		save_b.name = "PresetSaveBtn_%d" % pi
		save_b.text = GameConfig.tr_ui("locker_save_btn")
		save_b.custom_minimum_size = Vector2(76, 28)
		save_b.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(save_b, "sage", 6, 6, 3)
		save_b.pressed.connect(func():
			AudioManager.play_sfx("ui_click", -5.0)
			GameConfig.save_wardrobe_preset(pi, "", true)
			_rebuild_wardrobe_presets()
		)
		row.add_child(save_b)

		var load_b := Button.new()
		load_b.name = "PresetLoadBtn_%d" % pi
		load_b.text = GameConfig.tr_ui("locker_equip_btn")
		load_b.disabled = slot_data.is_empty()
		load_b.custom_minimum_size = Vector2(58, 28)
		load_b.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_button_style(load_b, "primary_gold", 6, 6, 3)
		load_b.pressed.connect(func(): apply_wardrobe_preset_ui(pi))
		row.add_child(load_b)


class LobbyCrosshairPreview extends Control:
	func _init() -> void:
		custom_minimum_size = Vector2(72, 72)
		mouse_filter = Control.MOUSE_FILTER_IGNORE

	func _draw() -> void:
		var sz: Vector2 = size
		if sz.x < 8.0 or sz.y < 8.0:
			sz = custom_minimum_size
		var bg_rect := Rect2(Vector2.ZERO, sz)
		draw_rect(bg_rect, Color(0.10, 0.13, 0.15, 0.96), true)
		draw_rect(bg_rect.grow(-1.0), Color(0.788, 0.592, 0.275, 0.85), false, 2.0)
		var c: Vector2 = sz * 0.5
		var grid_col := Color(0.95, 0.92, 0.84, 0.08)
		draw_line(Vector2(c.x, 6.0), Vector2(c.x, sz.y - 6.0), grid_col, 1.0)
		draw_line(Vector2(6.0, c.y), Vector2(sz.x - 6.0, c.y), grid_col, 1.0)

		var style: String = GameConfig.crosshair_style
		var col: Color = GameConfig.get_crosshair_color()
		var outline := Color(0.05, 0.06, 0.06, 0.90)

		match style:
			"dot":
				draw_arc(c, 13.0, 0.0, TAU, 24, Color(col.r, col.g, col.b, 0.35), 1.4, true)
				draw_circle(c, 5.2, outline)
				draw_circle(c, 3.6, col)
			"star":
				var pts := PackedVector2Array([
					c + Vector2(0.0, -15.0),
					c + Vector2(3.8, -3.8),
					c + Vector2(15.0, 0.0),
					c + Vector2(3.8, 3.8),
					c + Vector2(0.0, 15.0),
					c + Vector2(-3.8, 3.8),
					c + Vector2(-15.0, 0.0),
					c + Vector2(-3.8, -3.8)
				])
				draw_colored_polygon(pts, col)
				var loop_pts := PackedVector2Array()
				for p in pts:
					loop_pts.append(p)
				loop_pts.append(pts[0])
				draw_polyline(loop_pts, outline, 1.6, true)
				draw_circle(c, 2.2, Color(1.0, 0.98, 0.90, 0.95))
			"cross":
				var gap := 4.0
				var arm := 14.5
				for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
					draw_line(c + d * gap, c + d * arm, outline, 3.6, true)
					draw_line(c + d * gap, c + d * arm, col, 1.8, true)
			_:
				var gap_c := 7.0
				var arm_c := 15.5
				for d in [Vector2.UP, Vector2.DOWN, Vector2.LEFT, Vector2.RIGHT]:
					draw_line(c + d * gap_c, c + d * arm_c, outline, 4.4, true)
					draw_line(c + d * gap_c, c + d * arm_c, col, 2.4, true)
				draw_circle(c, 3.4, outline)
				draw_circle(c, 2.1, col)
