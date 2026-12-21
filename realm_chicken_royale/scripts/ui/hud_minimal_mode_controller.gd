class_name HudMinimalModeController
extends Node
## Minimal HUD mode (GameConfig.hud_minimal).
## Always on screen: HP/Armor bars (+weapon icon), skill bar + ultimate, minimap, crosshair.
## Contextual: interact prompts, banners, boss/chicken/storm UI keep their own logic.
## Flash-on-change (FLASH_SEC): kills/mode pill, weapon name rows, shards/potion belt, campfire.
## Always hidden: compass, weather status, Clean View button.
## Reminder tray (one line each): collapsed Sandbox header "(Alt+click) [+]",
## a "Perk ready" chip replacing the full perk-draft panel (Alt+click to expand), and the [G]/[H] help hint.
## Runs after GameHUD._process (process_priority) so it has the last word each frame.

const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")
const FLASH_SEC := 4.0

var hud: Control
var perk_chip: Button
var pause_check: CheckButton
var perk_expanded: bool = false

var _active: bool = false
var _flash: Dictionary = {}       # group -> seconds left
var _last_sig: Dictionary = {}    # group -> last text signature
var _groups: Dictionary = {}      # group -> Array[CanvasItem]
var _always_hidden: Array[CanvasItem] = []
var _bot_left_offset_top: float = -184.0


func _init(hud_node: Control) -> void:
	hud = hud_node
	name = "HudMinimalModeController"
	process_priority = 100
	process_mode = Node.PROCESS_MODE_ALWAYS


func setup() -> void:
	if hud._bot_left_panel != null:
		_bot_left_offset_top = hud._bot_left_panel.offset_top
	# Kills/crown + mode pill row (top-left, first row of the dock)
	_groups["stats"] = _child_of_containing(hud._top_left_dock, hud._alive_lbl)
	# Weapon name / rarity / passive rows (everything in the card header except the vitals bars)
	var info_rows: Array[CanvasItem] = []
	if hud._hp_bar != null and hud._hp_bar.get_parent() != null:
		for ch in hud._hp_bar.get_parent().get_children():
			if ch is CanvasItem and ch != hud._hp_bar and ch != hud._arm_bar and not (ch as Node).is_ancestor_of(hud._hp_bar) and not (ch as Node).is_ancestor_of(hud._arm_bar):
				info_rows.append(ch)
	_groups["weapon"] = info_rows
	# Shards + potion belt (bottom-left lower row) and campfire tile (bottom-right)
	var belt_root: Node = hud._bot_left_panel.get_child(0) if hud._bot_left_panel != null and hud._bot_left_panel.get_child_count() > 0 else null
	_groups["belt"] = _child_of_containing(belt_root, hud._shards_lbl)
	_groups["campfire"] = [hud._campfire_pill.get_parent()] if hud._campfire_pill != null else []
	for nd in [hud._compass, hud._weather_status_wrap, hud._cozy_clean_hud_btn]:
		if nd != null:
			_always_hidden.append(nd)

	perk_chip = Button.new()
	perk_chip.name = "MinimalPerkChip"
	perk_chip.focus_mode = Control.FOCUS_NONE
	perk_chip.alignment = HORIZONTAL_ALIGNMENT_LEFT
	perk_chip.custom_minimum_size = Vector2(0, 26)
	perk_chip.add_theme_font_size_override("font_size", 13)
	GhibliUI.apply_button_style(perk_chip, "slate", 7, 10, 3)
	perk_chip.add_theme_color_override("font_color", GhibliUI.HONEY_GOLD)
	perk_chip.add_theme_color_override("font_hover_color", GhibliUI.HONEY_GOLD.lightened(0.2))
	perk_chip.visible = false
	perk_chip.pressed.connect(func():
		AudioManager.play_sfx("ui_click", -6.0)
		perk_expanded = not perk_expanded
	)
	if hud._top_left_dock != null:
		hud._top_left_dock.add_child(perk_chip)
		if hud._sandbox_panel != null:
			hud._top_left_dock.move_child(perk_chip, hud._sandbox_panel.get_index() + 1)

	# Pause-menu (Esc) toggle, placed in the roomy crosshair row (keeps the pause modal <= 640px tall).
	var perf_chk: Control = hud._pause_xhair_color_btn
	if perf_chk != null and perf_chk.get_parent() != null:
		pause_check = CheckButton.new()
		pause_check.name = "PauseHudMinimalCheck"
		pause_check.text = "🌿 " + GameConfig.tr_ui("settings_hud_minimal")
		pause_check.button_pressed = bool(GameConfig.hud_minimal)
		pause_check.focus_mode = Control.FOCUS_NONE
		pause_check.add_theme_font_size_override("font_size", 12)
		GhibliUI.apply_check_style(pause_check, false)
		pause_check.toggled.connect(func(on: bool):
			AudioManager.play_sfx("ui_click", -6.0)
			GameConfig.set_hud_minimal(on, true)
		)
		perf_chk.get_parent().add_child(pause_check)
		perf_chk.get_parent().move_child(pause_check, perf_chk.get_index() + 1)


func is_active() -> bool:
	return _active


func _child_of_containing(parent: Node, target: Node) -> Array[CanvasItem]:
	var out: Array[CanvasItem] = []
	if parent == null or target == null:
		return out
	for ch in parent.get_children():
		if ch is CanvasItem and (ch == target or (ch as Node).is_ancestor_of(target)):
			out.append(ch)
	return out


func _group_sig(group: String) -> String:
	match group:
		"stats":
			return hud._alive_lbl.text if hud._alive_lbl != null else ""
		"weapon":
			return hud._weapon_lbl.text if hud._weapon_lbl != null else ""
		"belt":
			var a: String = hud._shards_lbl.text if hud._shards_lbl != null else ""
			var b: String = hud._hp_pot_lbl.text if hud._hp_pot_lbl != null else ""
			var c: String = hud._arm_pot_lbl.text if hud._arm_pot_lbl != null else ""
			return a + "|" + b + "|" + c
		"campfire":
			return hud._campfire_lbl.text if hud._campfire_lbl != null else ""
	return ""


func flash(group: String = "") -> void:
	if group.is_empty():
		for g in _groups.keys():
			_flash[g] = FLASH_SEC
	else:
		_flash[group] = FLASH_SEC


func _process(delta: float) -> void:
	if pause_check != null and pause_check.is_visible_in_tree():
		pause_check.set_pressed_no_signal(bool(GameConfig.hud_minimal))
		pause_check.text = "🌿 " + GameConfig.tr_ui("settings_hud_minimal")
	var want: bool = bool(GameConfig.hud_minimal) and not hud._photo_mode_hud
	if want != _active:
		_set_active(want)
	if not _active:
		return
	for g in _groups.keys():
		var sig: String = _group_sig(g)
		if not _last_sig.has(g) or String(_last_sig[g]) != sig:
			_last_sig[g] = sig
			_flash[g] = FLASH_SEC
		var t: float = maxf(0.0, float(_flash.get(g, 0.0)) - delta)
		_flash[g] = t
		for nd in _groups[g]:
			if is_instance_valid(nd):
				(nd as CanvasItem).visible = t > 0.0
	for nd in _always_hidden:
		if is_instance_valid(nd):
			nd.visible = false
	_update_perk_chip()
	_fit_bot_left()


func _update_perk_chip() -> void:
	var pp: Control = hud._perk_draft_panel
	var has_perk: bool = pp != null and pp.visible  # GameHUD shows it only when a perk point is pending
	if not has_perk:
		perk_expanded = false
	if perk_chip != null:
		perk_chip.visible = has_perk
		if has_perk and is_instance_valid(hud._player):
			var keys: String = "[%s] [%s] [%s]" % [GameConfig.get_action_key_label("perk_pick_1"), GameConfig.get_action_key_label("perk_pick_2"), GameConfig.get_action_key_label("perk_pick_3")]
			var n: int = int(hud._player.perk_points)
			var arrow: String = "▴" if perk_expanded else "▾"
			perk_chip.text = GameConfig.tr_keyed("✨ Perk ready ×%d • %s • Alt+Click %s", "✨ Perk พร้อม ×%d • กด %s • Alt+คลิก %s") % [n, keys, arrow]
	if pp != null and has_perk and not perk_expanded:
		pp.visible = false


func _fit_bot_left() -> void:
	var bl: Control = hud._bot_left_panel
	if bl == null:
		return
	# Shrink the hero card to its content while rows are tucked away (no empty slate box).
	var min_h: float = bl.get_combined_minimum_size().y
	if min_h > 1.0:
		bl.offset_top = bl.offset_bottom - min_h


func _set_active(on: bool) -> void:
	_active = on
	if on:
		flash()  # show everything briefly when the mode starts, then tuck away
		if hud.has_method("set_sandbox_panel_collapsed"):
			hud.set_sandbox_panel_collapsed(true)
		return
	# Restore what this controller owns; GameHUD re-drives its dynamic panels itself.
	perk_expanded = false
	if perk_chip != null:
		perk_chip.visible = false
	for g in _groups.keys():
		for nd in _groups[g]:
			if is_instance_valid(nd):
				(nd as CanvasItem).visible = true
	if not hud._photo_mode_hud:
		for nd in _always_hidden:
			if is_instance_valid(nd) and nd != hud._cozy_clean_hud_btn:
				nd.visible = true
		if hud._cozy_clean_hud_btn != null:
			hud._cozy_clean_hud_btn.visible = (GameConfig.match_pace == "explore")
	if hud._bot_left_panel != null:
		hud._bot_left_panel.offset_top = _bot_left_offset_top
