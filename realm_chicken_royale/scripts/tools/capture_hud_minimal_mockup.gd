extends SceneTree
## Mockup capture: same Cozy Tour scene rendered 3 ways to compare HUD density.
##   A) current full HUD
##   B) minimal HUD: HP/Armor + skill bar (+ultimate) + minimap only
##   C) minimal HUD + contextual interact prompt (what appears only when needed)
## Output: %TEMP%/rcr_captures/hud_minimal_mockup/*.png  (does not modify game code)

var _cfg: Node = null
var _net: Node = null
var _terrain_math: GDScript = null


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var out_dir: String = OS.get_temp_dir().path_join("rcr_captures/hud_minimal_mockup")
	DirAccess.make_dir_recursive_absolute(out_dir)
	_cfg = root.get_node("GameConfig")
	_net = root.get_node("NetworkManager")
	_cfg.set_settings_path("user://settings_hud_mockup_tmp.cfg")
	_terrain_math = load("res://scripts/world/terrain_math.gd") as GDScript

	_cfg.career_matches = 0
	_cfg.match_mode = "solo"
	_cfg.match_pace = "explore"
	_cfg.bot_count = 0
	_cfg.time_of_day = "morning"
	_cfg.world_seed = 20261218
	_cfg.sky_drop_entry_enabled = false
	_cfg.selected_gender = "female"
	_cfg.selected_class = "hunter"
	_cfg.selected_outfit = "royal_heroine"
	_cfg.set_ui_language("th", false)
	_cfg.ui_language = "th"
	_cfg.set_active_input_device("kbm")
	_net.start_solo(0)

	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(12):
		await process_frame
	for _pf in range(3):
		await physics_frame

	var lp: Node3D = gw.get("local_player") as Node3D
	var hud: Control = gw.get("hud") as Control
	if is_instance_valid(lp):
		lp.set_physics_process(false)
		var sx: float = 5.2
		var sz: float = 18.8
		var gy: float = float(_terrain_math.get_height(sx, sz)) if _terrain_math != null else 4.0
		lp.global_position = Vector3(sx, gy + 0.05, sz)
		var yaw: float = deg_to_rad(-18.0)
		lp.set("_cam_yaw", yaw)
		lp.set("_cam_pitch", -0.10)
		var piv: Node3D = lp.get("_cam_pivot") as Node3D
		if piv != null:
			piv.rotation = Vector3(-0.10, yaw, 0.0)
		var cam: Camera3D = lp.get("_camera") as Camera3D
		if cam != null:
			cam.current = true
		if lp.has_method("grant_perk_point"):
			lp.call("grant_perk_point", "Cozy Tour")

	if hud.has_method("set_sandbox_panel_collapsed"):
		hud.call("set_sandbox_panel_collapsed", false)
	if hud.has_method("_apply_core_ui_language"):
		hud.call("_apply_core_ui_language")
	if is_instance_valid(lp) and hud.has_method("refresh_player_stats"):
		hud.call("refresh_player_stats", lp)
	for _f2 in range(10):
		await process_frame

	# A) current
	_save(out_dir.path_join("A_current_full_hud.png"))

	var bounty_lbls: Array[Node] = []
	_collect_label3d(gw, "Bounty", bounty_lbls)
	_collect_label3d(gw, "ค่าหัว", bounty_lbls)

	var keep_core: Array[Control] = []
	for n in ["_hp_bar", "_arm_bar", "_weapon_card_bg", "_weapon_card_bezel", "_weapon_icon", "_skill_bar_panel", "_overcharge_panel", "_minimap"]:
		var c: Control = hud.get(n) as Control
		if c != null:
			keep_core.append(c)
		else:
			print("[HUD_MOCKUP] missing keep node ", n)

	var force_hide: Array[Control] = []
	for n2 in ["_perk_draft_panel", "_prompt_panel", "_sandbox_panel", "_first_match_guide_panel"]:
		var c2: Control = hud.get(n2) as Control
		if c2 != null:
			force_hide.append(c2)
			print("[HUD_MOCKUP] ", n2, " path=", c2.get_path())

	# Freeze HUD logic so its per-frame updates don't re-show panels we hide.
	# (game_world also pushes the interact prompt each frame, so freeze it too.)
	gw.process_mode = Node.PROCESS_MODE_DISABLED

	# B) minimal
	for _i in range(4):
		_apply_whitelist(hud, keep_core)
		for c3 in force_hide:
			c3.visible = false
		for l in bounty_lbls:
			(l as Node3D).visible = false
		await process_frame
	_apply_whitelist(hud, keep_core)
	for c3 in force_hide:
		c3.visible = false
	_save(out_dir.path_join("B_minimal_hud.png"))

	# C) minimal + contextual prompt
	var keep_ctx: Array[Control] = keep_core.duplicate()
	var pp: Control = hud.get("_prompt_panel") as Control
	if pp != null:
		keep_ctx.append(pp)
	for _i in range(4):
		_apply_whitelist(hud, keep_ctx)
		for c3 in force_hide:
			if c3 != pp:
				c3.visible = false
		if pp != null:
			pp.visible = true
		for l in bounty_lbls:
			(l as Node3D).visible = true
		await process_frame
	_apply_whitelist(hud, keep_ctx)
	for c3 in force_hide:
		if c3 != pp:
			c3.visible = false
	if pp != null:
		pp.visible = true
	_save(out_dir.path_join("C_minimal_plus_context.png"))

	# D) minimal + small reminder tray (real collapsed sandbox chip, real help hint,
	#    and a mock "perk ready" chip styled from the sandbox panel)
	var sb_p: Control = hud.get("_sandbox_panel") as Control
	var help_lbl: Control = hud.get("_help_hint_lbl") as Control
	var keep_d: Array[Control] = keep_core.duplicate()
	if sb_p != null:
		hud.call("set_sandbox_panel_collapsed", true)
		keep_d.append(sb_p)
	if help_lbl != null:
		keep_d.append(help_lbl)
	var perk_chip := PanelContainer.new()
	if sb_p != null:
		var sbx: StyleBox = sb_p.get_theme_stylebox("panel")
		if sbx != null:
			perk_chip.add_theme_stylebox_override("panel", sbx)
		var hdr: Label = hud.get("_sandbox_hdr_lbl") as Label
		var lbl: Label = (hdr.duplicate() as Label) if hdr != null else Label.new()
		lbl.text = "✨ Perk พร้อม ×1  กด [3] [4] [5]"
		lbl.add_theme_color_override("font_color", Color(1.0, 0.88, 0.35))
		perk_chip.add_child(lbl)
		sb_p.get_parent().add_child(perk_chip)
		sb_p.get_parent().move_child(perk_chip, sb_p.get_index() + 1)
		keep_d.append(perk_chip)
	for _i in range(5):
		_apply_whitelist(hud, keep_d)
		for c3 in force_hide:
			if c3 != sb_p:
				c3.visible = false
		for c4 in [sb_p, help_lbl, perk_chip]:
			if c4 != null:
				(c4 as Control).visible = true
		for l in bounty_lbls:
			(l as Node3D).visible = false
		await process_frame
	_save(out_dir.path_join("D_minimal_plus_reminder_tray.png"))

	gw.queue_free()
	_net.leave_game()
	var abs_cfg: String = ProjectSettings.globalize_path("user://settings_hud_mockup_tmp.cfg")
	if FileAccess.file_exists(abs_cfg):
		DirAccess.remove_absolute(abs_cfg)
	_cfg.set_settings_path("")
	print("HUD_MOCKUP_DONE ", out_dir)
	quit(0)


func _save(path: String) -> void:
	var img: Image = root.get_texture().get_image()
	img.save_png(path)
	print("[HUD_MOCKUP] Saved ", path, " size=", img.get_size())


func _collect_label3d(n: Node, needle: String, out: Array[Node]) -> void:
	if n is Label3D and String((n as Label3D).text).contains(needle):
		out.append(n)
	for ch in n.get_children():
		_collect_label3d(ch, needle, out)


func _is_keep_or_inside(n: Node, keep: Array[Control]) -> bool:
	for k in keep:
		if n == k or k.is_ancestor_of(n):
			return true
	return false


func _is_ancestor_of_keep(n: Node, keep: Array[Control]) -> bool:
	for k in keep:
		if n.is_ancestor_of(k):
			return true
	return false


func _apply_whitelist(n: Node, keep: Array[Control]) -> void:
	for ch in n.get_children():
		if not (ch is CanvasItem):
			_apply_whitelist(ch, keep)  # e.g. CanvasLayer holding overlay panels
			continue
		if _is_keep_or_inside(ch, keep):
			continue
		if _is_ancestor_of_keep(ch, keep):
			(ch as CanvasItem).visible = true
			_apply_whitelist(ch, keep)
		else:
			(ch as CanvasItem).visible = false
