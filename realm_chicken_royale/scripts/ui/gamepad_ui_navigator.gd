class_name GamepadUiNavigator
extends RefCounted

## Round 93: Full-Stack Gamepad UI Focus Navigation Helper
## Keeps MainMenu, ForgeUI, Pause Menu & Match Result cleanly navigable by controller
## (LB/RB tab cycling, D-Pad/Stick focus, A confirm, B back/close) with golden Ghibli focus rings.

const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")


static func make_focus_ring_style(radius: int = 10) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(1.0, 0.88, 0.42, 0.14)
	sb.border_color = Color(1.0, 0.86, 0.30, 0.98)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(radius)
	sb.expand_margin_left = 2.0
	sb.expand_margin_right = 2.0
	sb.expand_margin_top = 2.0
	sb.expand_margin_bottom = 2.0
	return sb


static func collect_focusable_controls(root: Control) -> Array[Control]:
	var out: Array[Control] = []
	if root == null or not is_instance_valid(root) or not root.visible:
		return out
	_collect_recursive(root, out)
	return out


static func _collect_recursive(node: Node, out: Array[Control]) -> void:
	for ch in node.get_children():
		if not (ch is Control):
			continue
		var ctrl := ch as Control
		if not ctrl.visible:
			continue
		if _is_interactive_focus_target(ctrl):
			if ctrl.focus_mode == Control.FOCUS_NONE:
				ctrl.focus_mode = Control.FOCUS_ALL
			out.append(ctrl)
			if ctrl is SpinBox:
				continue
		_collect_recursive(ctrl, out)


static func _is_interactive_focus_target(ctrl: Control) -> bool:
	if ctrl is BaseButton:
		return not (ctrl as BaseButton).disabled
	if ctrl is Slider:
		return (ctrl as Slider).editable
	if ctrl is SpinBox:
		return (ctrl as SpinBox).editable
	if ctrl is LineEdit:
		return (ctrl as LineEdit).editable
	return false


static func _scroll_ancestors_to_control(target: Control) -> void:
	if target == null or not is_instance_valid(target):
		return
	var p: Node = target.get_parent()
	while p != null:
		if p is ScrollContainer:
			(p as ScrollContainer).ensure_control_visible(target)
		p = p.get_parent()


static func adjust_focused_widget(ctrl: Control, dir: int) -> bool:
	if ctrl == null or not is_instance_valid(ctrl) or dir == 0:
		return false
	if ctrl is Slider:
		var sl := ctrl as Slider
		if not sl.editable:
			return false
		var span: float = maxf(0.001, sl.max_value - sl.min_value)
		var base_step: float = sl.step if sl.step > 0.0 else (span / 20.0)
		var inc: float = base_step
		if span / maxf(0.0001, base_step) > 25.0:
			inc = maxf(base_step, snappedf(span / 20.0, base_step))
		var next_v: float = clampf(sl.value + float(dir) * inc, sl.min_value, sl.max_value)
		if not is_equal_approx(next_v, sl.value):
			sl.value = next_v
			_play_ui_sfx("gamepad_focus_tick", -8.0)
		return true
	if ctrl is OptionButton:
		var opt := ctrl as OptionButton
		if opt.disabled or opt.item_count <= 0:
			return false
		var cur_i: int = opt.selected if opt.selected >= 0 else 0
		for step_try in range(1, opt.item_count + 1):
			var cand: int = posmod(cur_i + dir * step_try, opt.item_count)
			if not opt.is_item_disabled(cand) and not opt.is_item_separator(cand):
				opt.select(cand)
				opt.item_selected.emit(cand)
				_play_ui_sfx("gamepad_focus_tick", -7.0)
				return true
		return true
	var sp_target: SpinBox = (ctrl as SpinBox) if (ctrl is SpinBox) else ((ctrl.get_parent() as SpinBox) if (ctrl is LineEdit and ctrl.get_parent() is SpinBox) else null)
	if sp_target != null:
		if not sp_target.editable:
			return false
		var inc_s: float = sp_target.step if sp_target.step > 0.0 else 1.0
		var next_sv: float = clampf(sp_target.value + float(dir) * inc_s, sp_target.min_value, sp_target.max_value)
		if not is_equal_approx(next_sv, sp_target.value):
			sp_target.value = next_sv
			_play_ui_sfx("gamepad_focus_tick", -8.0)
		return true
	return false


static func ensure_focus_in_container(root: Control, preferred: Control = null) -> Control:
	if root == null or not is_instance_valid(root) or not root.visible:
		return null
	var vp := root.get_viewport()
	if vp != null:
		var cur := vp.gui_get_focus_owner()
		if cur != null and is_instance_valid(cur) and root.is_ancestor_of(cur) and cur.is_visible_in_tree():
			if _is_interactive_focus_target(cur):
				return cur
	if preferred != null and is_instance_valid(preferred) and preferred.is_visible_in_tree() and _is_interactive_focus_target(preferred):
		if preferred.focus_mode == Control.FOCUS_NONE:
			preferred.focus_mode = Control.FOCUS_ALL
		preferred.grab_focus()
		_scroll_ancestors_to_control(preferred)
		return preferred
	var list := collect_focusable_controls(root)
	if list.is_empty():
		return null
	list[0].grab_focus()
	_scroll_ancestors_to_control(list[0])
	return list[0]


static func step_focus_in_container(root: Control, delta_idx: int) -> Control:
	var list := collect_focusable_controls(root)
	if list.is_empty():
		return null
	var vp := root.get_viewport()
	var cur: Control = vp.gui_get_focus_owner() if vp != null else null
	var idx := list.find(cur)
	var next_idx := 0 if idx < 0 else posmod(idx + delta_idx, list.size())
	var target := list[next_idx]
	target.grab_focus()
	_scroll_ancestors_to_control(target)
	_play_ui_sfx("gamepad_focus_tick", -8.0)
	return target


static func handle_ui_gamepad_input(
	event: InputEvent,
	root: Control,
	on_tab_step: Callable = Callable(),
	on_back: Callable = Callable()
) -> bool:
	if root == null or not is_instance_valid(root) or not root.visible:
		return false
	if not (event is InputEventJoypadButton):
		return false
	var jb := event as InputEventJoypadButton
	if not jb.pressed:
		return false
	match jb.button_index:
		JOY_BUTTON_LEFT_SHOULDER:
			if on_tab_step.is_valid():
				_play_ui_sfx("gamepad_tab_swoosh", -6.0)
				on_tab_step.call(-1)
				return true
		JOY_BUTTON_RIGHT_SHOULDER:
			if on_tab_step.is_valid():
				_play_ui_sfx("gamepad_tab_swoosh", -6.0)
				on_tab_step.call(1)
				return true
		JOY_BUTTON_B:
			if on_back.is_valid():
				_play_ui_sfx("gamepad_back_whoosh", -6.0)
				on_back.call()
				return true
		JOY_BUTTON_DPAD_RIGHT:
			var cur_r := ensure_focus_in_container(root)
			if adjust_focused_widget(cur_r, 1):
				return true
			var stepped_r := step_focus_in_container(root, 1)
			return stepped_r != null
		JOY_BUTTON_DPAD_LEFT:
			var cur_l := ensure_focus_in_container(root)
			if adjust_focused_widget(cur_l, -1):
				return true
			var stepped_l := step_focus_in_container(root, -1)
			return stepped_l != null
		JOY_BUTTON_DPAD_DOWN:
			var stepped := step_focus_in_container(root, 1)
			return stepped != null
		JOY_BUTTON_DPAD_UP:
			var stepped_b := step_focus_in_container(root, -1)
			return stepped_b != null
		JOY_BUTTON_A:
			var cur := ensure_focus_in_container(root)
			if cur is OptionButton:
				return adjust_focused_widget(cur, 1)
			if cur is BaseButton and not (cur as BaseButton).disabled:
				_play_ui_sfx("gamepad_confirm_click", -6.0)
				var btn := cur as BaseButton
				if btn.toggle_mode:
					btn.button_pressed = not btn.button_pressed
				btn.pressed.emit()
				return true
	return false


static func _play_ui_sfx(sfx_name: String, vol_db: float = -6.0) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return
	var am := tree.root.get_node_or_null("AudioManager")
	if am != null and am.has_method("play_sfx"):
		am.call("play_sfx", sfx_name, vol_db)
