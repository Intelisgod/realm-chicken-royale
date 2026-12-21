class_name PlayerController
extends Combatant

signal interaction_prompt_changed(text: String)
signal forge_requested(forge_node: ForgeStation)
signal pause_requested
signal map_toggle_requested

const RECOIL_STIFFNESS: float = 120.0
const RECOIL_DAMPING: float = 21.0
const CAM_WALL_MARGIN: float = 0.24
const CAM_MIN_DIST: float = 1.35
const CAM_CEILING_MIN_DIST: float = 0.45
const CAM_PULL_IN_SPEED: float = 16.0
const CAM_PULL_OUT_SPEED: float = 6.5
const CAM_SHOULDER_OFFSET_X: float = 0.58
const CAM_SHOULDER_OFFSET_Y: float = 0.25
const CAM_SHOULDER_SWAP_SPEED: float = 10.0
const AIM_EYE_HEIGHT: float = 1.42
const FOV_ADS_ASSASSIN: float = 46.0
const FOV_ADS_STANDARD: float = 56.0
const FOV_BASE: float = 72.0
const FOV_FAST_MAX: float = 80.0
const PING_HOLD_WHEEL_THRESHOLD: float = 0.18
const DISENCHANT_HOLD_SWEEP_THRESHOLD: float = 0.25
const SPECTATOR_CHEER_COOLDOWN: float = 10.0

var _cam_pivot: Node3D
var _spring_arm: SpringArm3D
var _camera: Camera3D
var _cam_yaw: float = 0.0
var _cam_pitch: float = -0.22
var _cam_cur_dist: float = 4.3
var _cam_cur_shoulder_x: float = CAM_SHOULDER_OFFSET_X
var _cam_shoulder_side: float = 1.0
var _landing_dip_offset: float = 0.0
var _landing_dip_vel: float = 0.0
var _slide_cam_offset: float = 0.0
var _cam_probe_sphere: SphereShape3D = null
var _is_ads: bool = false
var _ui_blocked: bool = false
var _alt_cursor_active: bool = false
var _shake_amount: float = 0.0
var _recoil_pitch_rad: float = 0.0
var _recoil_yaw_rad: float = 0.0
var _recoil_pitch_vel: float = 0.0
var _recoil_yaw_vel: float = 0.0
var _hitstop_active: bool = false
var _hitstop_end_msec: int = 0
var _hitstop_trigger_count: int = 0
var _ping_cd: float = 0.0
var _ping_key_held: bool = false
var _ping_hold_time: float = 0.0
var _ping_wheel_opened: bool = false
var _disenchant_key_held: bool = false
var _disenchant_hold_time: float = 0.0
var _disenchant_sweep_fired: bool = false
var _gp_interact_held: bool = false
var _gp_interact_hold_time: float = 0.0
var _gp_interact_disenchant_fired: bool = false
var _callout_cd: float = 0.0
var _walk_toggle: bool = false
var _glider_toggle_msec: int = 0

var _nearest_interactable: Node = null
var _nearest_pickup: LootPickup = null
var _spectate_target: Combatant = null
var _spectate_idx: int = 0
var spectate_free_cam: bool = false
var spectate_zoom: float = 4.6
const SPECTATE_ZOOM_MIN: float = 2.6
const SPECTATE_ZOOM_MAX: float = 10.5
const SPECTATE_FREE_SPEED: float = 22.0
var _spectator_cheer_cd: float = 0.0
var spectator_cheers_sent: int = 0
var _b_key_holding: bool = false
var _b_key_hold_time: float = 0.0
var _b_key_anvil_fired: bool = false
const FIELD_ANVIL_HOLD_SEC: float = 0.40
var _cam_h_cur: float = 1.55
var _last_shake_ms: int = -9999


func _ready() -> void:
	is_local_player = true
	super._ready()
	_setup_camera()
	if not GameConfig.is_silent_automated_run():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _setup_camera() -> void:
	_cam_pivot = Node3D.new()
	_cam_pivot.name = "CamPivot"
	_cam_pivot.position = Vector3(0.0, 1.55, 0.0)
	add_child(_cam_pivot)

	_cam_probe_sphere = SphereShape3D.new()
	_cam_probe_sphere.radius = CAM_WALL_MARGIN

	_cam_cur_dist = 4.3
	_cam_cur_shoulder_x = CAM_SHOULDER_OFFSET_X

	_spring_arm = SpringArm3D.new()
	_spring_arm.position = Vector3(CAM_SHOULDER_OFFSET_X, CAM_SHOULDER_OFFSET_Y, 0.0) # Over-the-shoulder right offset
	_spring_arm.spring_length = _cam_cur_dist
	_spring_arm.margin = CAM_WALL_MARGIN
	_spring_arm.collision_mask = 0 # Driven by smooth indoor sphere-sweep boom (fast pull-in / gentle pull-out, min >= 1.35m)
	_spring_arm.add_excluded_object(get_rid())
	_cam_pivot.add_child(_spring_arm)

	_camera = Camera3D.new()
	_camera.fov = GameConfig.base_fov
	_camera.far = 1800.0
	_camera.position = Vector3(0.0, 0.0, _cam_cur_dist)
	_camera.current = true
	_spring_arm.add_child(_camera)


func reset_camera_to_self() -> void:
	_spectate_target = null
	spectate_free_cam = false
	spectate_zoom = 4.6
	_is_ads = false
	_cam_h_cur = 1.05 if life_state == LifeState.CHICKEN else (2.05 if life_state == LifeState.MOUNTED else 1.55)
	is_ads = false
	_shake_amount = 0.0
	_recoil_pitch_rad = 0.0
	_recoil_yaw_rad = 0.0
	_recoil_pitch_vel = 0.0
	_recoil_yaw_vel = 0.0
	_cam_cur_dist = 4.3
	_cam_shoulder_side = 1.0
	_cam_cur_shoulder_x = CAM_SHOULDER_OFFSET_X
	_landing_dip_offset = 0.0
	_landing_dip_vel = 0.0
	_coyote_timer = 0.0
	_jump_buffer_timer = 0.0
	_air_max_fall_speed = 0.0
	_end_hitstop_immediate()
	var cam_h := 1.05 if life_state == LifeState.CHICKEN else (2.05 if life_state == LifeState.MOUNTED else 1.55)
	if _cam_pivot != null:
		_cam_pivot.position = Vector3(0.0, cam_h, 0.0)
		_cam_pivot.rotation = Vector3(_cam_pitch, _cam_yaw, 0.0)
	if _spring_arm != null:
		_spring_arm.position = Vector3(CAM_SHOULDER_OFFSET_X, CAM_SHOULDER_OFFSET_Y, 0.0)
		_spring_arm.spring_length = _cam_cur_dist
	if _camera != null:
		_camera.position = Vector3(0.0, 0.0, _cam_cur_dist)
		_camera.h_offset = 0.0
		_camera.v_offset = 0.0
		_camera.fov = GameConfig.base_fov
		_camera.current = true


func _refresh_state_visuals() -> void:
	super._refresh_state_visuals()
	if life_state != LifeState.ELIMINATED:
		var has_drift := (_cam_pivot != null and Vector2(_cam_pivot.position.x, _cam_pivot.position.z).length_squared() > 0.001)
		if _spectate_target != null or has_drift:
			reset_camera_to_self()


func set_ui_blocked(blocked: bool) -> void:
	_ui_blocked = blocked
	if blocked:
		_alt_cursor_active = false
		_is_ads = false
		is_ads = false
		_ping_key_held = false
		_ping_hold_time = 0.0
		_ping_wheel_opened = false
		_cancel_disenchant_hold_if_needed()
		_end_hitstop_immediate()
	if blocked and world_ref != null and world_ref.hud != null:
		if world_ref.hud.has_method("close_emote_wheel"):
			world_ref.hud.call("close_emote_wheel")
		if world_ref.hud.has_method("close_ping_wheel"):
			world_ref.hud.call("close_ping_wheel")
	if not GameConfig.is_silent_automated_run():
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE if blocked else Input.MOUSE_MODE_CAPTURED)


func add_camera_shake(amount: float) -> void:
	var eff_amt: float = GameConfig.get_effective_screen_shake(amount)
	if eff_amt <= 0.001:
		return
	# Round 131 (AI Council Sprint 3): Gentle rapid-fire shake damping so fast weapons don't jitter crosshair
	var now_ms: int = Time.get_ticks_msec()
	if amount < 0.12 and (now_ms - _last_shake_ms) < 280:
		eff_amt *= 0.35
	_last_shake_ms = now_ms
	_shake_amount = maxf(_shake_amount, eff_amt)
	if eff_amt >= 0.08:
		trigger_gamepad_rumble(clampf(eff_amt * 1.4, 0.15, 0.55), clampf(eff_amt * 1.9, 0.20, 0.78), 0.14)


func add_camera_recoil(pitch_deg: float, yaw_deg: float) -> void:
	var p_rad: float = deg_to_rad(pitch_deg)
	var y_rad: float = deg_to_rad(yaw_deg)
	_recoil_pitch_rad = clampf(_recoil_pitch_rad + p_rad, -0.18, 0.24)
	_recoil_yaw_rad = clampf(_recoil_yaw_rad + y_rad, -0.16, 0.16)
	_recoil_pitch_vel += p_rad * 3.8
	_recoil_yaw_vel += y_rad * 3.2
	trigger_gamepad_rumble(clampf(absf(pitch_deg) * 0.14, 0.10, 0.42), clampf(absf(pitch_deg) * 0.10, 0.06, 0.30), 0.07)


func trigger_gamepad_rumble(weak: float, strong: float, duration: float = 0.10) -> void:
	if not is_local_player or not GameConfig.gamepad_vibration or not GameConfig.is_gamepad_active():
		return
	if GameConfig.is_silent_automated_run() or Input.get_connected_joypads().is_empty():
		return
	Input.start_joy_vibration(GameConfig.last_joy_device_id, clampf(weak, 0.0, 1.0), clampf(strong, 0.0, 1.0), clampf(duration, 0.03, 0.45))


static func compute_gamepad_look_vector(raw_stick: Vector2, deadzone: float = 0.16) -> Vector2:
	var dz: float = clampf(deadzone, 0.05, 0.45)
	var mag: float = raw_stick.length()
	if mag <= dz:
		return Vector2.ZERO
	var norm: float = clampf((mag - dz) / maxf(0.05, 1.0 - dz), 0.0, 1.0)
	# R143b: the +42% outer boost used to ramp in over the last 16% of travel, so on short-throw sticks (Switch Pro /
	# Joy-Con) turn speed doubled almost instantly near the rim and felt jerky. Ease it in over the outer 40% instead.
	var outer_boost: float = 0.42 * smoothstep(0.60, 1.0, norm)
	var curved: float = pow(norm, 1.95) * (1.0 + outer_boost)
	return (raw_stick / mag) * curved


func _has_gamepad_aim_friction_target() -> bool:
	if world_ref == null or _camera == null or life_state != LifeState.HUMAN:
		return false
	if not ("combatants" in world_ref):
		return false
	var cam_o: Vector3 = _camera.global_position
	var cam_fwd: Vector3 = -_camera.global_transform.basis.z.normalized()
	var my_team: int = get_team_id()
	for c_raw in world_ref.combatants.values():
		if c_raw is Combatant and is_instance_valid(c_raw):
			var c: Combatant = c_raw as Combatant
			if c == self or c.team_id == my_team or c.life_state == LifeState.ELIMINATED:
				continue
			var to_c: Vector3 = (c.global_position + Vector3(0.0, 1.15, 0.0)) - cam_o
			var dist: float = to_c.length()
			if dist < 2.0 or dist > 42.0:
				continue
			if cam_fwd.dot(to_c / dist) >= 0.9985: # ~3.1 deg subtle soft-friction cone (zero auto-snap!)
				return true
	return false


func apply_gamepad_look(raw_stick: Vector2, delta: float, is_ads_active: bool = false) -> Vector2:
	var curved: Vector2 = compute_gamepad_look_vector(raw_stick, GameConfig.gamepad_deadzone)
	if curved.length_squared() <= 0.000001:
		return Vector2.ZERO
	var sens: float = clampf(GameConfig.gamepad_sensitivity, GameConfig.MIN_GAMEPAD_SENSITIVITY, GameConfig.MAX_GAMEPAD_SENSITIVITY)
	var ads_mult: float = 0.56 if is_ads_active else 1.0
	var friction_mult: float = 0.60 if _has_gamepad_aim_friction_target() else 1.0
	var y_sign: float = -1.0 if (GameConfig.gamepad_invert_y or GameConfig.invert_y) else 1.0
	var dt: float = clampf(delta, 0.0, 0.05)
	var dyaw: float = -curved.x * 2.55 * sens * ads_mult * friction_mult * dt
	var dpitch: float = -curved.y * 1.75 * sens * ads_mult * friction_mult * y_sign * dt
	_cam_yaw += dyaw
	_cam_pitch = clampf(_cam_pitch + dpitch, -1.15, 0.85)
	return Vector2(dyaw, dpitch)


func _poll_gamepad_look(delta: float) -> void:
	if _ui_blocked or is_photo_mode_active() or Input.get_connected_joypads().is_empty():
		return
	# R143b: read the right stick of EVERY connected pad and use the strongest. Only reading last_joy_device_id made the
	# camera stutter when one controller shows up as two devices (Joy-Con L+R pair, Steam Input virtual pad + the real
	# Switch Pro): moving the left stick flipped the "last device" to the one without a right stick -> look input 0.
	var raw := Vector2.ZERO
	for dev in Input.get_connected_joypads():
		var v := Vector2(Input.get_joy_axis(dev, JOY_AXIS_RIGHT_X), Input.get_joy_axis(dev, JOY_AXIS_RIGHT_Y))
		if v.length_squared() > raw.length_squared():
			raw = v
	if raw.length() > GameConfig.gamepad_deadzone:
		apply_gamepad_look(raw, delta, _is_ads)


func trigger_hitstop(duration: float = 0.04) -> void:
	if not is_local_player or duration <= 0.0:
		return
	_hitstop_trigger_count += 1
	# Round 82: Never mutate Engine.time_scale in LAN multiplayer (prevents host/client clock drift!)
	if GameConfig.is_silent_automated_run() or NetworkManager.is_networked:
		return
	var dur_ms: int = int(round(clampf(duration, 0.01, 0.12) * 1000.0))
	var target_end: int = Time.get_ticks_msec() + dur_ms
	_hitstop_end_msec = maxi(_hitstop_end_msec, target_end)
	_hitstop_active = true
	Engine.time_scale = 0.25


func _end_hitstop_immediate() -> void:
	if _hitstop_active or not is_equal_approx(Engine.time_scale, 1.0):
		_hitstop_active = false
		_hitstop_end_msec = 0
		Engine.time_scale = 1.0


func _exit_tree() -> void:
	_end_hitstop_immediate()
	super._exit_tree()


func _update_camera_recoil(delta: float) -> void:
	if absf(_recoil_pitch_rad) < 0.0003 and absf(_recoil_pitch_vel) < 0.0008 and absf(_recoil_yaw_rad) < 0.0003 and absf(_recoil_yaw_vel) < 0.0008:
		_recoil_pitch_rad = 0.0
		_recoil_pitch_vel = 0.0
		_recoil_yaw_rad = 0.0
		_recoil_yaw_vel = 0.0
		return
	var dt: float = minf(delta, 0.05)
	var p_acc: float = -RECOIL_STIFFNESS * _recoil_pitch_rad - RECOIL_DAMPING * _recoil_pitch_vel
	_recoil_pitch_vel += p_acc * dt
	_recoil_pitch_rad = clampf(_recoil_pitch_rad + _recoil_pitch_vel * dt, -0.20, 0.26)
	var y_acc: float = -RECOIL_STIFFNESS * _recoil_yaw_rad - RECOIL_DAMPING * _recoil_yaw_vel
	_recoil_yaw_vel += y_acc * dt
	_recoil_yaw_rad = clampf(_recoil_yaw_rad + _recoil_yaw_vel * dt, -0.18, 0.18)


func get_camera_yaw() -> float:
	return _cam_yaw


func apply_look_delta(relative: Vector2) -> void:
	var sens := clampf(GameConfig.mouse_sensitivity, GameConfig.MIN_MOUSE_SENSITIVITY, GameConfig.MAX_MOUSE_SENSITIVITY)
	if _is_ads and _camera != null:
		var base_f := maxf(35.0, GameConfig.base_fov)
		var cur_f := clampf(_camera.fov, 20.0, base_f)
		sens *= clampf(tan(deg_to_rad(cur_f * 0.5)) / tan(deg_to_rad(base_f * 0.5)), 0.38, 1.0)
	var y_sign: float = -1.0 if GameConfig.invert_y else 1.0
	_cam_yaw -= relative.x * sens
	_cam_pitch = clampf(_cam_pitch - relative.y * sens * y_sign, -1.15, 0.85)


func _unhandled_input(event: InputEvent) -> void:
	if not is_local_player:
		return

	if event.is_action_pressed("pause"):
		emit_signal("pause_requested")
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("toggle_map"):
		emit_signal("map_toggle_requested")
		get_viewport().set_input_as_handled()
		return

	if _ui_blocked:
		return

	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		var mm := event as InputEventMouseMotion
		apply_look_delta(mm.relative)

	if event is InputEventKey:
		var alt_ev := event as InputEventKey
		if alt_ev.keycode == KEY_ALT or alt_ev.physical_keycode == KEY_ALT:
			if alt_ev.pressed and not alt_ev.echo and can_use_alt_cursor():
				_alt_cursor_active = true
				if not GameConfig.is_silent_automated_run():
					Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
			elif not alt_ev.pressed and _alt_cursor_active:
				_alt_cursor_active = false
				var em_open: bool = world_ref != null and world_ref.hud != null and world_ref.hud.has_method("is_emote_wheel_open") and bool(world_ref.hud.call("is_emote_wheel_open"))
				var pg_open: bool = world_ref != null and world_ref.hud != null and world_ref.hud.has_method("is_ping_wheel_open") and bool(world_ref.hud.call("is_ping_wheel_open"))
				if not GameConfig.is_silent_automated_run() and not _ui_blocked and not em_open and not pg_open:
					Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

	if life_state == LifeState.ELIMINATED:
		if event.is_action_pressed("jump") and not event.is_echo():
			toggle_spectate_free_cam()
		elif event.is_action_pressed("fire"):
			spectate_free_cam = false
			cycle_spectate_target(1)
			AudioManager.play_sfx("spectator_target_switch", -6.0)
		elif event.is_action_pressed("aim"):
			spectate_free_cam = false
			cycle_spectate_target(-1)
			AudioManager.play_sfx("spectator_target_switch", -6.0)
		elif event is InputEventMouseButton and (event as InputEventMouseButton).pressed:
			var mb_s := event as InputEventMouseButton
			if mb_s.button_index == MOUSE_BUTTON_WHEEL_UP:
				step_spectate_zoom(-0.85)
			elif mb_s.button_index == MOUSE_BUTTON_WHEEL_DOWN:
				step_spectate_zoom(0.85)
		elif event.is_action_pressed("interact") and not event.is_echo():
			try_spectator_cheer()
		elif event is InputEventKey and event.pressed and not event.echo:
			var sk: int = (event as InputEventKey).keycode
			if sk == KEY_G or sk == KEY_Q:
				try_spectator_ping("danger")
			elif sk == KEY_F:
				try_spectator_ping("forge")
		return

	if is_movement_locked_by_duel_countdown():
		return

	# Round 132 (AI Council Sprint 4): Contextual Gamepad Perk Pick (D-Left/Up/Right when perk_points > 0)
	# & HOLD X (Xbox X / PS Square / Switch Y = JOY_BUTTON_X) Disenchant gate matching game_config.gd glyph table.
	if event is InputEventJoypadButton and not _ui_blocked:
		var jb_ctx := event as InputEventJoypadButton
		if perk_points > 0 and not perk_choices.is_empty() and jb_ctx.pressed and not jb_ctx.is_echo():
			var gp_p_idx := -1
			if jb_ctx.button_index == JOY_BUTTON_DPAD_LEFT:
				gp_p_idx = 0
			elif jb_ctx.button_index == JOY_BUTTON_DPAD_UP:
				gp_p_idx = 1
			elif jb_ctx.button_index == JOY_BUTTON_DPAD_RIGHT:
				gp_p_idx = 2
			if gp_p_idx >= 0 and gp_p_idx < perk_choices.size():
				select_match_perk(perk_choices[gp_p_idx])
				AudioManager.play_sfx("gamepad_confirm_click", -5.0)
				if _alt_cursor_active and perk_points <= 0:
					_alt_cursor_active = false
					if not GameConfig.is_silent_automated_run() and not _ui_blocked:
						Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
				get_viewport().set_input_as_handled()
				return
		if jb_ctx.button_index == JOY_BUTTON_X and event.is_action("interact"):
			if jb_ctx.pressed and not jb_ctx.is_echo():
				_gp_interact_held = true
				_gp_interact_hold_time = 0.0
				_gp_interact_disenchant_fired = false
				return
			elif not jb_ctx.pressed and _gp_interact_held:
				var gp_did_dis: bool = _gp_interact_disenchant_fired
				_gp_interact_held = false
				_gp_interact_hold_time = 0.0
				_gp_interact_disenchant_fired = false
				if not gp_did_dis:
					_trigger_interact()
				return

	if event.is_action_pressed("fire") and not _alt_cursor_active:
		if life_state == LifeState.CHICKEN:
			var cam_fwd_p := Vector3(-sin(_cam_yaw), 0.0, -cos(_cam_yaw))
			if cam_fwd_p.length_squared() > 0.001:
				_visual_yaw = atan2(cam_fwd_p.x, cam_fwd_p.z)
			try_chicken_peck()
			return
		elif life_state == LifeState.MOUNTED:
			try_mount_hoof_kick(_cam_yaw)
			return

	if event.is_action_pressed("mount"):
		try_toggle_mount(life_state != LifeState.MOUNTED)
	elif event.is_action_pressed("jump") and not event.is_echo():
		_handle_jump_press()
	elif event.is_action_pressed("tactical_slide") and not event.is_echo():
		if life_state == LifeState.HUMAN and not _ui_blocked:
			var h_spd_ctrl: float = Vector2(velocity.x, velocity.z).length()
			var wish_ctrl: Vector3 = _get_wish_move_dir()
			var is_moving_fast: bool = (h_spd_ctrl >= 4.0 or Vector2(wish_ctrl.x, wish_ctrl.z).length_squared() > 0.25)
			if is_moving_fast and (not is_crouching) and tactical_slide_cd <= 0.0 and try_tactical_slide(_cam_yaw):
				pass
			else:
				try_toggle_crouch()
	elif event.is_action_pressed("ability_movement"):
		if life_state == LifeState.MOUNTED:
			try_mount_gallop_spur()
		else:
			try_movement_ability(_cam_yaw, _cam_pitch)
	elif event.is_action_pressed("ability_combat"):
		if life_state == LifeState.CHICKEN:
			try_chicken_egg_bomb()
		elif life_state == LifeState.MOUNTED:
			var cam_fwd_v := Vector3(-sin(_cam_yaw), 0.0, -cos(_cam_yaw))
			if cam_fwd_v.length_squared() > 0.001:
				_visual_yaw = atan2(cam_fwd_v.x, cam_fwd_v.z)
			try_mount_dismount_vault()
		else:
			try_combat_ability(_get_crosshair_aim_point())
	elif event.is_action_pressed("tactical_special"):
		if life_state == LifeState.HUMAN:
			try_use_tactical_special()
	elif event.is_action_pressed("ability_rune"):
		try_rune_ability()
	elif event.is_action_pressed("ability_overcharge"):
		try_overcharge_ultimate(_get_crosshair_aim_point())
	elif event.is_action_pressed("potion_hp"):
		try_use_potion(true)
	elif event.is_action_pressed("potion_armor"):
		try_use_potion(false)
	elif event.is_action_pressed("interact"):
		_trigger_interact()
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("disenchant") and not event.is_echo():
		if not _is_gameplay_hotkey_blocked(true):
			_disenchant_key_held = true
			_disenchant_hold_time = 0.0
			_disenchant_sweep_fired = false
	elif event.is_action_released("disenchant"):
		if _disenchant_key_held:
			var did_sweep: bool = _disenchant_sweep_fired
			_disenchant_key_held = false
			_disenchant_hold_time = 0.0
			_disenchant_sweep_fired = false
			if not did_sweep and not _is_gameplay_hotkey_blocked(true):
				if _nearest_pickup != null and is_instance_valid(_nearest_pickup):
					_trigger_disenchant()
	elif event.is_action_pressed("duo_synergy") and not event.is_echo():
		_try_trigger_duo_synergy_input()
	elif event.is_action_pressed("ping") and not event.is_echo():
		if not _is_gameplay_hotkey_blocked(true):
			_ping_key_held = true
			_ping_hold_time = 0.0
			_ping_wheel_opened = false
	elif event.is_action_released("ping"):
		if _ping_key_held:
			var was_wheel_open: bool = _ping_wheel_opened
			_ping_key_held = false
			_ping_hold_time = 0.0
			_ping_wheel_opened = false
			if was_wheel_open:
				var ptype: String = "move"
				if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("confirm_ping_wheel"):
					ptype = String(world_ref.hud.call("confirm_ping_wheel"))
				if not GameConfig.is_silent_automated_run() and not _ui_blocked:
					var em_open_p: bool = world_ref != null and world_ref.hud != null and world_ref.hud.has_method("is_emote_wheel_open") and bool(world_ref.hud.call("is_emote_wheel_open"))
					if not em_open_p and not _alt_cursor_active:
						Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
				_trigger_ping(ptype)
			else:
				_trigger_ping("")
	elif event.is_action_pressed("emote"):
		if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("open_emote_wheel"):
			world_ref.hud.call("open_emote_wheel")
			if DisplayServer.get_name() != "headless":
				Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			try_emote()
	elif event.is_action_released("emote"):
		if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("is_emote_wheel_open") and bool(world_ref.hud.call("is_emote_wheel_open")):
			var chosen_emote: String = String(world_ref.hud.call("confirm_emote_wheel"))
			if not GameConfig.is_silent_automated_run() and not _ui_blocked:
				Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
			if chosen_emote == "__inspect_weapon__":
				try_inspect_weapon()
			elif chosen_emote == "__walk_toggle__":
				_walk_toggle = not _walk_toggle
				if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
					world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🚶 Scenic Walk: ON", "🚶 โหมดเดินช้าชมวิว: เปิด") if _walk_toggle else GameConfig.tr_keyed("🏃 Scenic Walk: OFF", "🏃 โหมดเดินช้าชมวิว: ปิด"), Color(0.76, 0.96, 0.84))
			else:
				try_emote(chosen_emote)
	elif event.is_action_pressed("share_supplies"):
		trigger_share_supplies()
	elif event.is_action_pressed("inspect_weapon"):
		try_inspect_weapon()
	elif event.is_action_pressed("deploy_campfire"):
		_b_key_holding = true
		_b_key_hold_time = 0.0
		_b_key_anvil_fired = false
	elif event.is_action_released("deploy_campfire"):
		if _b_key_holding and not _b_key_anvil_fired:
			_b_key_holding = false
			_b_key_hold_time = 0.0
			try_deploy_campfire()
		else:
			_b_key_holding = false
			_b_key_hold_time = 0.0
			_b_key_anvil_fired = false
	elif event.is_action_pressed("quick_help"):
		if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("toggle_quick_help"):
			world_ref.hud.call("toggle_quick_help")
	elif event.is_action_pressed("walk_toggle"):
		_walk_toggle = not _walk_toggle
		if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			var walk_msg := GameConfig.tr_keyed("🚶 Scenic Walk: ON", "🚶 โหมดเดินช้าชมวิว: เปิด") if _walk_toggle else GameConfig.tr_keyed("🏃 Scenic Walk: OFF", "🏃 โหมดเดินช้าชมวิว: ปิด")
			world_ref.hud.call("push_combat_popup", walk_msg, Color(0.76, 0.96, 0.84))
	elif event.is_action_pressed("photo_mode"):
		if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("toggle_photo_mode_hud"):
			world_ref.hud.call("toggle_photo_mode_hud")
	elif event.is_action_pressed("camera_shoulder"):
		if not _is_gameplay_hotkey_blocked(false):
			toggle_camera_shoulder()
	elif perk_points > 0 and (event.is_action_pressed("perk_pick_1") or event.is_action_pressed("perk_pick_2") or event.is_action_pressed("perk_pick_3")):
		var p_idx := 0 if event.is_action_pressed("perk_pick_1") else (1 if event.is_action_pressed("perk_pick_2") else 2)
		if p_idx < perk_choices.size():
			select_match_perk(perk_choices[p_idx])
			if _alt_cursor_active and perk_points <= 0:
				_alt_cursor_active = false
				if not GameConfig.is_silent_automated_run() and not _ui_blocked:
					Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	elif event is InputEventKey:
		var kev := event as InputEventKey
		if kev.pressed and not kev.echo and perk_points > 0:
			var p_idx := -1
			if kev.keycode == KEY_F5:
				p_idx = 0
			elif kev.keycode == KEY_F6:
				p_idx = 1
			elif kev.keycode == KEY_F7:
				p_idx = 2
			if p_idx >= 0 and p_idx < perk_choices.size():
				select_match_perk(perk_choices[p_idx])
				if _alt_cursor_active and perk_points <= 0:
					_alt_cursor_active = false
					if not GameConfig.is_silent_automated_run() and not _ui_blocked:
						Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _physics_process(delta: float) -> void:
	# Round 88: Removed duplicate physics-tick jump dispatch here — jump is handled once cleanly in _unhandled_input!
	super._physics_process(delta)


func is_photo_mode_active() -> bool:
	return world_ref != null and world_ref.hud != null and "_photo_mode_hud" in world_ref.hud and bool(world_ref.hud.get("_photo_mode_hud"))


func _is_jump_allowed() -> bool:
	return (not _ui_blocked) and (not is_photo_mode_active()) and (not is_movement_locked_by_duel_countdown()) and super._is_jump_allowed()


func _handle_jump_press() -> void:
	if _ui_blocked or life_state == LifeState.ELIMINATED or is_movement_locked_by_duel_countdown():
		return
	if is_fishing:
		cancel_fishing(false)
		return
	if is_ziplining:
		if exit_zipline(true):
			_glider_toggle_msec = Time.get_ticks_msec()
		return
	if is_photo_mode_active():
		return
	if is_crouching:
		set_crouching(false)
	# Round 75: Intentional [SPACE] Balcony Wind-Leap launching along player's look yaw!
	if life_state == LifeState.HUMAN and not is_gliding and world_ref != null and world_ref.has_method("get_nearby_balcony_leap_ring"):
		var b_ring: Node3D = world_ref.call("get_nearby_balcony_leap_ring", self) as Node3D
		if is_instance_valid(b_ring) and world_ref.has_method("try_trigger_balcony_wind_leap"):
			var look_fwd := Vector3(-sin(_cam_yaw), 0.0, -cos(_cam_yaw)).normalized()
			if bool(world_ref.call("try_trigger_balcony_wind_leap", self, b_ring, look_fwd)):
				_glider_toggle_msec = Time.get_ticks_msec()
				return
	if life_state == LifeState.HUMAN and (not is_swimming) and (not is_wading) and (is_gliding or (not is_on_floor() and _coyote_timer <= 0.0)):
		if _try_handle_air_jump_glider():
			return
		if (Time.get_ticks_msec() - _glider_toggle_msec) < 120:
			return
	if _is_jump_allowed() and (Time.get_ticks_msec() - _glider_toggle_msec) >= 120:
		_jump_buffer_timer = JUMP_BUFFER_TIME


func _on_heavy_landing(fall_speed: float) -> void:
	super._on_heavy_landing(fall_speed)
	var heaviness: float = clampf((fall_speed - HEAVY_LANDING_SPEED_THRESHOLD) / 12.0, 0.0, 1.0)
	var target_dip: float = lerpf(-0.08, -0.165, heaviness)
	_landing_dip_offset = minf(_landing_dip_offset, target_dip)
	_landing_dip_vel = minf(_landing_dip_vel, -0.25 - heaviness * 0.25)


func _update_landing_dip(delta: float) -> void:
	if absf(_landing_dip_offset) < 0.0004 and absf(_landing_dip_vel) < 0.002:
		_landing_dip_offset = 0.0
		_landing_dip_vel = 0.0
		return
	var dt: float = minf(delta, 0.05)
	var acc: float = -110.0 * _landing_dip_offset - 21.0 * _landing_dip_vel
	_landing_dip_vel += acc * dt
	_landing_dip_offset = clampf(_landing_dip_offset + _landing_dip_vel * dt, -0.18, 0.03)


func toggle_camera_shoulder() -> float:
	_cam_shoulder_side = -1.0 if _cam_shoulder_side >= 0.0 else 1.0
	AudioManager.play_sfx("camera_shoulder_whoosh", -5.5, 0.04)
	return _cam_shoulder_side


func get_speed_intensity() -> float:
	if life_state == LifeState.ELIMINATED or _is_ads:
		return 0.0
	if is_ziplining or mount_spur_timer > 0.0 or (is_gliding and sky_ring_combo_timer > 0.0):
		return 1.0
	var hspd: float = Vector2(velocity.x, velocity.z).length()
	if hspd <= 12.5:
		return 0.0
	return clampf((hspd - 12.5) / 11.5, 0.0, 1.0)


func get_aerodynamic_fov_bonuses() -> Dictionary:
	var dive_b: float = clampf(glider_dive_speed_bonus / 0.35, 0.0, 1.0) * 6.5 if is_gliding else 0.0
	var zip_b: float = 0.0
	if is_ziplining:
		var z_ratio: float = clampf((zipline_current_speed - ZIPLINE_RIDE_SPEED) / 8.0, 0.0, 1.0)
		zip_b = lerpf(0.0, 7.5, z_ratio)
	var cat_b: float = 5.5 if catbus_transit_invuln else 0.0
	return {"glider_dive": dive_b, "zipline": zip_b, "catbus": cat_b, "total": maxf(maxf(dive_b, zip_b), cat_b)}


func _update_dynamic_fov(delta: float) -> void:
	if _camera == null:
		return
	var base_f: float = GameConfig.base_fov
	var fast_max_f: float = minf(96.0, base_f + 8.0)
	var std_ads_f: float = maxf(38.0, base_f - 16.0)
	var asn_ads_f: float = maxf(34.0, base_f - 26.0)
	var target_fov: float = base_f
	if _is_ads:
		target_fov = asn_ads_f if get_weapon_class() == "assassin" else std_ads_f
	else:
		target_fov = lerpf(base_f, fast_max_f, get_speed_intensity())
		var aero_b: Dictionary = get_aerodynamic_fov_bonuses()
		target_fov = minf(100.0, target_fov + float(aero_b["total"]))
		if tactical_slide_timer > 0.0 and life_state == LifeState.HUMAN:
			target_fov = minf(100.0, target_fov + (7.5 if is_sliding_downhill else 5.5))
	_camera.fov = lerpf(_camera.fov, target_fov, clampf(delta * 10.0, 0.0, 1.0))


func get_movement_feel_debug() -> Dictionary:
	var aero_b: Dictionary = get_aerodynamic_fov_bonuses()
	return {
		"coyote_timer": _coyote_timer,
		"coyote_time_max": COYOTE_TIME,
		"jump_buffer_timer": _jump_buffer_timer,
		"jump_buffer_max": JUMP_BUFFER_TIME,
		"is_on_floor": is_on_floor(),
		"was_on_floor_prev": _was_on_floor_prev,
		"air_max_fall_speed": _air_max_fall_speed,
		"landing_dip_offset": _landing_dip_offset,
		"landing_dip_vel": _landing_dip_vel,
		"heavy_landing_count": _heavy_landing_count,
		"shoulder_side": _cam_shoulder_side,
		"shoulder_offset_x": _cam_cur_shoulder_x,
		"camera_fov": _camera.fov if _camera != null else GameConfig.base_fov,
		"speed_intensity": get_speed_intensity(),
		"glider_dive_fov_bonus": float(aero_b["glider_dive"]),
		"zipline_fov_bonus": float(aero_b["zipline"]),
		"catbus_fov_bonus": float(aero_b["catbus"]),
	}


func _try_handle_air_jump_glider() -> bool:
	var now_ms := Time.get_ticks_msec()
	if now_ms - _glider_toggle_msec < 120:
		return false
	if is_gliding:
		if try_toggle_glider(false):
			_glider_toggle_msec = now_ms
			return true
		return false
	if (velocity.y < 4.5 or _air_time >= 0.22) and can_deploy_glider():
		if try_toggle_glider(true):
			_glider_toggle_msec = now_ms
			return true
	return false


func _process(delta: float) -> void:
	if _spectator_cheer_cd > 0.0:
		_spectator_cheer_cd = maxf(0.0, _spectator_cheer_cd - delta)
	if _hitstop_active and Time.get_ticks_msec() >= _hitstop_end_msec:
		_end_hitstop_immediate()

	if _cam_pivot == null or _camera == null:
		super._process(delta)
		return

	if life_state == LifeState.ELIMINATED:
		_cancel_ping_hold_if_needed()
		_cancel_disenchant_hold_if_needed()
		_is_ads = false
		is_ads = false
		_poll_gamepad_look(delta)
		_process_spectator_camera(delta)
		super._process(delta)
		return

	_spectate_target = null
	_poll_gamepad_look(delta)
	_update_camera_recoil(delta)
	_update_landing_dip(delta)
	var target_cam_h := 1.05 if life_state == LifeState.CHICKEN else (2.05 if life_state == LifeState.MOUNTED else 1.55)
	_cam_h_cur = lerpf(_cam_h_cur, target_cam_h, clampf(delta * 14.0, 0.0, 1.0))
	var target_slide_drop: float = -0.46 if is_low_profile() else 0.0
	_slide_cam_offset = lerpf(_slide_cam_offset, target_slide_drop, clampf(delta * 14.0, 0.0, 1.0))
	_cam_pivot.position = Vector3(0.0, _ceiling_capped_cam_h(_cam_h_cur + _landing_dip_offset + _slide_cam_offset, delta), 0.0)
	var eff_pitch: float = clampf(_cam_pitch + _recoil_pitch_rad, -1.20, 0.90)
	var eff_yaw: float = _cam_yaw + _recoil_yaw_rad
	_cam_pivot.rotation = Vector3(eff_pitch, eff_yaw, 0.0)
	_aim_yaw = eff_yaw
	_aim_pitch = eff_pitch

	_is_ads = (not _ui_blocked) and Input.is_action_pressed("aim") and (life_state == LifeState.HUMAN) and (not is_gliding) and (not is_ziplining)
	is_ads = _is_ads
	if _is_ads:
		_combat_aim_timer = maxf(_combat_aim_timer, 0.25)
	_update_dynamic_fov(delta)

	var target_len := 5.8 if catbus_transit_invuln else (3.2 if _is_ads else (5.4 if life_state == LifeState.MOUNTED else (5.0 if is_ziplining else (5.2 if is_gliding else 4.3))))
	_update_indoor_camera_boom(delta, target_len)

	if _shake_amount > 0.001:
		_camera.h_offset = randf_range(-_shake_amount, _shake_amount)
		_camera.v_offset = randf_range(-_shake_amount, _shake_amount)
		_shake_amount = lerpf(_shake_amount, 0.0, clampf(delta * 12.0, 0.0, 1.0))
	else:
		_camera.h_offset = 0.0
		_camera.v_offset = 0.0

	if _ping_cd > 0.0:
		_ping_cd = maxf(0.0, _ping_cd - delta)
	if _b_key_holding:
		if _ui_blocked or life_state == LifeState.ELIMINATED:
			_b_key_holding = false
			_b_key_hold_time = 0.0
		else:
			_b_key_hold_time += delta
			if _b_key_hold_time >= FIELD_ANVIL_HOLD_SEC and not _b_key_anvil_fired:
				_b_key_anvil_fired = true
				_b_key_holding = false
				_b_key_hold_time = 0.0
				try_deploy_field_anvil()
	if _callout_cd > 0.0:
		_callout_cd = maxf(0.0, _callout_cd - delta)

	if _ping_key_held:
		if _is_gameplay_hotkey_blocked(true):
			_cancel_ping_hold_if_needed()
		else:
			_ping_hold_time += delta
			if not _ping_wheel_opened and _ping_hold_time >= PING_HOLD_WHEEL_THRESHOLD:
				_ping_wheel_opened = true
				if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("open_ping_wheel"):
					world_ref.hud.call("open_ping_wheel")
					if DisplayServer.get_name() != "headless" and not GameConfig.is_silent_automated_run():
						Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)

	if _disenchant_key_held:
		if _is_gameplay_hotkey_blocked(true):
			_cancel_disenchant_hold_if_needed()
		elif not _disenchant_sweep_fired:
			_disenchant_hold_time += delta
			if _disenchant_hold_time >= DISENCHANT_HOLD_SWEEP_THRESHOLD:
				_disenchant_sweep_fired = true
				if world_ref != null and world_ref.has_method("request_area_disenchant"):
					world_ref.call("request_area_disenchant", entity_id, 5.2)

	if _gp_interact_held:
		if _is_gameplay_hotkey_blocked(true):
			_cancel_disenchant_hold_if_needed()
		elif not _gp_interact_disenchant_fired:
			_gp_interact_hold_time += delta
			if _gp_interact_hold_time >= DISENCHANT_HOLD_SWEEP_THRESHOLD:
				_gp_interact_disenchant_fired = true
				var swept_gp: bool = false
				if world_ref != null and world_ref.has_method("request_area_disenchant"):
					var gp_res: Variant = world_ref.call("request_area_disenchant", entity_id, 5.2)
					if gp_res is Dictionary and bool((gp_res as Dictionary).get("ok", false)):
						swept_gp = true
				if not swept_gp and _nearest_pickup != null and is_instance_valid(_nearest_pickup):
					_trigger_disenchant()

	if _alt_cursor_active and ((not can_use_alt_cursor()) or _ui_blocked):
		_alt_cursor_active = false
		if not GameConfig.is_silent_automated_run() and not _ui_blocked:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

	if not _ui_blocked:
		if not _alt_cursor_active and Input.is_action_pressed("fire"):
			if life_state == LifeState.CHICKEN:
				var cam_fwd_c := Vector3(-sin(_cam_yaw), 0.0, -cos(_cam_yaw))
				if cam_fwd_c.length_squared() > 0.001:
					_visual_yaw = atan2(cam_fwd_c.x, cam_fwd_c.z)
				try_chicken_peck()
			elif life_state == LifeState.MOUNTED:
				try_mount_hoof_kick(_cam_yaw)
			else:
				try_primary_fire(_get_crosshair_aim_point())
		_update_interaction_scanner()

	super._process(delta)


func cycle_spectate_target(step: int = 1) -> Combatant:
	if world_ref == null or not ("combatants" in world_ref):
		_spectate_target = null
		return null
	var alive_list: Array[Combatant] = []
	var teammate: Combatant = null
	if world_ref.has_method("get_alive_teammate"):
		teammate = world_ref.call("get_alive_teammate", team_id, entity_id) as Combatant
	if is_instance_valid(teammate) and teammate.life_state != LifeState.ELIMINATED:
		alive_list.append(teammate)
	var other_ids: Array = world_ref.combatants.keys()
	other_ids.sort()
	for cid in other_ids:
		var c: Variant = world_ref.combatants[cid]
		if c is Combatant and is_instance_valid(c):
			var cc := c as Combatant
			if cc != self and cc != teammate and cc.life_state != LifeState.ELIMINATED:
				alive_list.append(cc)
	if alive_list.is_empty():
		_spectate_target = null
		return null
	var cur_idx := alive_list.find(_spectate_target)
	if cur_idx < 0:
		_spectate_idx = 0
	else:
		_spectate_idx = posmod(cur_idx + step, alive_list.size())
	_spectate_target = alive_list[_spectate_idx]
	return _spectate_target


func toggle_spectate_free_cam(force_state: int = -1) -> bool:
	if life_state != LifeState.ELIMINATED:
		spectate_free_cam = false
		return false
	var target_on: bool = (not spectate_free_cam) if force_state < 0 else (force_state > 0)
	spectate_free_cam = target_on
	if spectate_free_cam and _cam_pivot != null:
		var base_pos := _cam_pivot.global_position
		if is_instance_valid(_spectate_target):
			base_pos = _spectate_target.global_position + Vector3(0.0, 4.2, 0.0)
		var g_min: float = maxf(GameConfig.WATER_LEVEL + 1.8, TerrainMath.get_height(base_pos.x, base_pos.z) + 1.6)
		_cam_pivot.global_position = Vector3(base_pos.x, maxf(base_pos.y, g_min), base_pos.z)
	AudioManager.play_sfx("spectator_cam_toggle", -5.5)
	if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("_update_spectator_hud_panel"):
		world_ref.hud.call("_update_spectator_hud_panel")
	return spectate_free_cam


func step_spectate_zoom(delta_dist: float) -> float:
	spectate_zoom = clampf(spectate_zoom + delta_dist, SPECTATE_ZOOM_MIN, SPECTATE_ZOOM_MAX)
	return spectate_zoom


func _process_spectator_camera(delta: float) -> void:
	if _cam_pivot == null:
		return
	var dt := clampf(delta, 0.0, 0.05)
	if spectate_free_cam:
		_cam_pivot.rotation = Vector3(_cam_pitch, _cam_yaw, 0.0)
		var iv := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
		var basis := _cam_pivot.global_transform.basis
		var move_v := (-basis.z * (-iv.y) + basis.x * iv.x)
		var vert := 0.0
		if Input.is_action_pressed("interact") or Input.is_action_pressed("ability_combat"):
			vert += 1.0
		if Input.is_action_pressed("tactical_slide") or Input.is_action_pressed("ability_rune"):
			vert -= 1.0
		move_v.y += vert
		if move_v.length_squared() > 0.001:
			var spd := SPECTATE_FREE_SPEED * (2.1 if Input.is_action_pressed("ability_movement") else 1.0)
			var next_p := _cam_pivot.global_position + move_v.normalized() * spd * dt
			var max_r := GameConfig.MAP_RADIUS - 12.0
			var xz := Vector2(next_p.x, next_p.z)
			if xz.length() > max_r:
				xz = xz.normalized() * max_r
				next_p.x = xz.x
				next_p.z = xz.y
			var floor_y := maxf(GameConfig.WATER_LEVEL + 1.6, TerrainMath.get_height(next_p.x, next_p.z) + 1.4)
			next_p.y = clampf(next_p.y, floor_y, 145.0)
			_cam_pivot.global_position = next_p
		if _spring_arm != null:
			_spring_arm.spring_length = lerpf(_spring_arm.spring_length, 0.4, clampf(dt * 12.0, 0.0, 1.0))
			if _camera != null:
				_camera.position = Vector3(0.0, 0.0, _spring_arm.spring_length)
		return
	if not is_instance_valid(_spectate_target) or _spectate_target.life_state == LifeState.ELIMINATED:
		cycle_spectate_target(0)
	if is_instance_valid(_spectate_target) and _spectate_target.life_state != LifeState.ELIMINATED:
		_cam_pivot.global_position = _cam_pivot.global_position.lerp(_spectate_target.global_position + Vector3(0, 1.8, 0), clampf(dt * 8.0, 0.0, 1.0))
		_cam_pivot.rotation = Vector3(_cam_pitch, _cam_yaw, 0.0)
		if _spring_arm != null:
			_spring_arm.spring_length = lerpf(_spring_arm.spring_length, spectate_zoom, clampf(dt * 10.0, 0.0, 1.0))
			if _camera != null:
				_camera.position = Vector3(0.0, 0.0, _spring_arm.spring_length)


func get_spectate_info() -> Dictionary:
	if life_state != LifeState.ELIMINATED or not is_instance_valid(_spectate_target) or _spectate_target.life_state == LifeState.ELIMINATED:
		return {
			"active": false,
			"target_id": -1,
			"target_name": "",
			"target_class": "",
			"target_team": -1,
			"is_teammate": false,
			"hp": 0,
			"max_hp": 0,
			"armor": 0,
			"max_armor": 0,
			"kills": 0,
			"shards": 0,
			"can_forge_revive": false,
			"forge_revive_in_progress": false,
			"forge_revive_progress": 0.0,
			"nearest_forge_name": "",
			"nearest_forge_dist_m": 0,
			"cheer_cd": _spectator_cheer_cd,
			"free_cam": spectate_free_cam,
			"zoom": spectate_zoom
		}

	var is_mate: bool = (_spectate_target.team_id == team_id)
	var nf_name: String = ""
	var nf_dist: int = 0
	var rev_active: bool = false
	var rev_prog: float = 0.0
	var rev_forge: ForgeStation = null
	if world_ref != null:
		var forge_list: Array = []
		if "world_builder" in world_ref and world_ref.world_builder != null and "forges" in world_ref.world_builder:
			forge_list = world_ref.world_builder.forges
		elif "forges" in world_ref and world_ref.forges is Array:
			forge_list = world_ref.forges
		for f_raw in forge_list:
			var fg := f_raw as ForgeStation
			if is_instance_valid(fg) and fg.is_forging and fg.active_craft_type == "resurrect" and fg.active_owner_team == team_id:
				rev_active = true
				rev_prog = clampf(fg.get_progress(), 0.0, 1.0) if fg.has_method("get_progress") else (clampf(fg.craft_elapsed / fg.craft_duration, 0.0, 1.0) if fg.craft_duration > 0.01 else 0.0)
				rev_forge = fg
				break
		if world_ref.has_method("find_nearest_forge"):
			var nf: ForgeStation = world_ref.call("find_nearest_forge", _spectate_target.global_position, 900.0) as ForgeStation
			if is_instance_valid(nf):
				nf_name = nf.forge_name
				nf_dist = int(round(_spectate_target.global_position.distance_to(nf.global_position)))
		if nf_name.is_empty() and is_instance_valid(rev_forge):
			nf_name = rev_forge.forge_name
			nf_dist = int(round(_spectate_target.global_position.distance_to(rev_forge.global_position)))

	return {
		"active": true,
		"target_id": _spectate_target.entity_id,
		"target_name": _spectate_target.display_name,
		"target_class": _spectate_target.class_id,
		"target_team": _spectate_target.team_id,
		"is_teammate": is_mate,
		"hp": int(round(_spectate_target.hp)),
		"max_hp": int(round(_spectate_target.max_hp)),
		"armor": int(round(_spectate_target.armor)),
		"max_armor": int(round(_spectate_target.max_armor)),
		"kills": _spectate_target.kills,
		"shards": _spectate_target.shards,
		"can_forge_revive": (is_mate and _spectate_target.shards >= 50),
		"forge_revive_in_progress": rev_active,
		"forge_revive_progress": rev_prog,
		"nearest_forge_name": nf_name,
		"nearest_forge_dist_m": nf_dist,
		"cheer_cd": _spectator_cheer_cd,
		"free_cam": spectate_free_cam,
		"zoom": spectate_zoom
	}


func try_spectator_cheer() -> bool:
	if life_state != LifeState.ELIMINATED:
		return false
	if not is_instance_valid(_spectate_target) or _spectate_target.life_state == LifeState.ELIMINATED:
		return false
	if _spectate_target.team_id != team_id or _spectator_cheer_cd > 0.0:
		return false
	if world_ref != null and world_ref.has_method("request_spectator_cheer"):
		if not bool(world_ref.call("request_spectator_cheer", entity_id, _spectate_target.entity_id)):
			return false
	_spectator_cheer_cd = SPECTATOR_CHEER_COOLDOWN
	spectator_cheers_sent += 1
	return true


func try_spectator_ping(ping_kind: String = "danger") -> bool:
	if life_state != LifeState.ELIMINATED:
		return false
	if world_ref == null or not world_ref.has_method("request_spectator_ping"):
		return false
	return bool(world_ref.call("request_spectator_ping", entity_id, ping_kind))


func _get_wish_move_dir() -> Vector3:
	if _ui_blocked or is_photo_mode_active() or is_movement_locked_by_duel_countdown():
		return Vector3.ZERO
	var iv := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	if iv.length_squared() < 0.01:
		return Vector3.ZERO
	var fwd := Vector3(-sin(_cam_yaw), 0.0, -cos(_cam_yaw))
	var right := Vector3(cos(_cam_yaw), 0.0, -sin(_cam_yaw))
	return (right * iv.x + fwd * (-iv.y)).normalized()


func _wants_jump() -> bool:
	return (not _ui_blocked) and (not is_gliding) and (not is_ziplining) and (not is_fishing) and ((_jump_buffer_timer > 0.0) or Input.is_action_just_pressed("jump"))


func _wants_mount_walk() -> bool:
	if tactical_slide_timer > 0.0:
		return false
	return (not _ui_blocked) and (_walk_toggle or (life_state == LifeState.MOUNTED and Input.is_action_pressed("mount_walk")))


func get_camera_distance() -> float:
	return _cam_cur_dist


func get_aim_origin() -> Vector3:
	var low_p: bool = is_low_profile()
	return global_position + Vector3(0.0, 1.08 if low_p else AIM_EYE_HEIGHT, 0.0)


func _collect_camera_probe_excludes() -> Array[RID]:
	var excludes: Array[RID] = [get_rid()]
	if world_ref != null and "combatants" in world_ref:
		var cmap: Variant = world_ref.get("combatants")
		if cmap is Dictionary:
			for c_raw in (cmap as Dictionary).values():
				if c_raw is Combatant and is_instance_valid(c_raw):
					var c_rid: RID = (c_raw as Combatant).get_rid()
					if c_rid.is_valid() and not excludes.has(c_rid):
						excludes.append(c_rid)
	return excludes


# Jumping indoors lifted the camera pivot (head + 1.55m) and the shoulder boom through the 1F ceiling slab, so the
# boom probe started above it and the player saw the 2F room. Keep pivot + boom origin under any ceiling overhead.
var _cam_ceiling_h: float = INF


func _ceiling_capped_cam_h(want_h: float, delta: float) -> float:
	if not is_inside_tree() or get_world_3d() == null:
		return want_h
	var space := get_world_3d().direct_space_state
	if space == null:
		return want_h
	var base := global_position + Vector3(0.0, 0.9, 0.0)
	var need := want_h + CAM_SHOULDER_OFFSET_Y + CAM_WALL_MARGIN + 0.12
	var q := PhysicsRayQueryParameters3D.create(base, global_position + Vector3(0.0, need, 0.0), 1)
	q.collide_with_areas = false
	q.collide_with_bodies = true
	q.exclude = _collect_camera_probe_excludes()
	var res := space.intersect_ray(q)
	var cap := INF
	if not res.is_empty():
		cap = (res["position"] as Vector3).y - global_position.y - CAM_SHOULDER_OFFSET_Y - CAM_WALL_MARGIN - 0.12
		cap = maxf(cap, 0.95)
	# drop to the cap instantly (never show the floor above), ease back up when the ceiling is gone
	var tgt := cap if is_finite(cap) else want_h + 0.5
	if tgt < _cam_ceiling_h:
		_cam_ceiling_h = tgt
	else:
		_cam_ceiling_h = lerpf(_cam_ceiling_h, tgt, clampf(delta * 6.0, 0.0, 1.0))
	return minf(want_h, _cam_ceiling_h)


func _update_indoor_camera_boom(delta: float, target_len: float) -> void:
	if _cam_pivot == null or _spring_arm == null or _camera == null:
		return
	var max_dist: float = maxf(CAM_MIN_DIST, target_len)
	var desired_dist: float = max_dist
	var boom_blocked := false
	var side_sign: float = -1.0 if _cam_shoulder_side < 0.0 else 1.0
	var desired_shoulder_mag: float = CAM_SHOULDER_OFFSET_X
	var dt: float = clampf(delta, 0.0, 0.1)

	var space: PhysicsDirectSpaceState3D = null
	var excludes: Array[RID] = []
	var pivot_pos: Vector3 = _cam_pivot.global_position
	var cam_basis: Basis = _cam_pivot.global_transform.basis
	var cam_right: Vector3 = cam_basis.x.normalized()
	var cam_up: Vector3 = cam_basis.y.normalized()
	var cam_back: Vector3 = cam_basis.z.normalized()
	var side_axis: Vector3 = cam_right * side_sign

	if is_inside_tree() and get_world_3d() != null:
		space = get_world_3d().direct_space_state
		if space != null:
			excludes = _collect_camera_probe_excludes()
			# 1. Lateral over-the-shoulder clearance probe (mirrored cleanly for left/right shoulder!)
			var ideal_shoulder_end: Vector3 = pivot_pos + side_axis * (CAM_SHOULDER_OFFSET_X + CAM_WALL_MARGIN) + cam_up * CAM_SHOULDER_OFFSET_Y
			var lat_q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pivot_pos, ideal_shoulder_end, 1)
			lat_q.collide_with_areas = false
			lat_q.collide_with_bodies = true
			lat_q.exclude = excludes
			var lat_res: Dictionary = space.intersect_ray(lat_q)
			if not lat_res.is_empty():
				var lat_hit: Vector3 = lat_res["position"] as Vector3
				var safe_lat: float = (lat_hit - pivot_pos).dot(side_axis) - CAM_WALL_MARGIN
				desired_shoulder_mag = clampf(safe_lat, 0.16, CAM_SHOULDER_OFFSET_X)

	var desired_shoulder_x: float = desired_shoulder_mag * side_sign
	var same_shoulder_side: bool = (desired_shoulder_x * _cam_cur_shoulder_x) >= 0.0
	var sh_rate: float = CAM_PULL_IN_SPEED if (same_shoulder_side and desired_shoulder_mag < absf(_cam_cur_shoulder_x)) else CAM_SHOULDER_SWAP_SPEED
	var sh_alpha: float = 1.0 - exp(-sh_rate * dt)
	_cam_cur_shoulder_x = lerpf(_cam_cur_shoulder_x, desired_shoulder_x, sh_alpha)
	_spring_arm.position = Vector3(_cam_cur_shoulder_x, CAM_SHOULDER_OFFSET_Y, 0.0)

	if space != null:
		# 2. Swept-sphere boom probe (0.24m wall/ceiling clearance margin)
		var arm_origin: Vector3 = _spring_arm.global_position
		if _cam_probe_sphere == null:
			_cam_probe_sphere = SphereShape3D.new()
			_cam_probe_sphere.radius = CAM_WALL_MARGIN
		var sp := PhysicsShapeQueryParameters3D.new()
		sp.shape = _cam_probe_sphere
		sp.transform = Transform3D(Basis.IDENTITY, arm_origin)
		sp.motion = cam_back * max_dist
		sp.collision_mask = 1
		sp.collide_with_areas = false
		sp.collide_with_bodies = true
		sp.exclude = excludes
		var cast_res: PackedFloat32Array = space.cast_motion(sp)
		if cast_res.size() >= 2:
			var safe_frac: float = float(cast_res[0])
			var unsafe_frac: float = float(cast_res[1])
			if safe_frac < 0.999 and unsafe_frac > 0.001:
				desired_dist = max_dist * safe_frac
				boom_blocked = true
			elif safe_frac <= 0.001 and unsafe_frac <= 0.001:
				# Tight corner where shoulder origin touches geometry: raycast from safe head pivot
				var fb_end: Vector3 = arm_origin + cam_back * (max_dist + CAM_WALL_MARGIN)
				var fb_q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pivot_pos, fb_end, 1)
				fb_q.collide_with_areas = false
				fb_q.collide_with_bodies = true
				fb_q.exclude = excludes
				var fb_res: Dictionary = space.intersect_ray(fb_q)
				if not fb_res.is_empty():
					var fb_hit: Vector3 = fb_res["position"] as Vector3
					desired_dist = maxf(0.0, (fb_hit - arm_origin).dot(cam_back) - CAM_WALL_MARGIN)
					boom_blocked = true
				else:
					desired_dist = CAM_MIN_DIST

	# 3. Clamp >= 1.35m min shoulder distance so camera NEVER clips inside hero head mesh, then asymmetric smooth lerp
	# R143b: except when the boom rises into a CEILING (looking down indoors, esp. mid-jump): there the 1.35m floor and
	# the eased pull-in pushed the camera through the slab into the room above. Snap in and allow it closer.
	var ceiling_block: bool = boom_blocked and cam_back.y > 0.25
	var min_d: float = CAM_CEILING_MIN_DIST if ceiling_block else CAM_MIN_DIST
	var clamped_desired: float = clampf(desired_dist, min_d, max_dist)
	var pull_rate: float = CAM_PULL_IN_SPEED if clamped_desired < _cam_cur_dist else CAM_PULL_OUT_SPEED
	var alpha: float = 1.0 - exp(-pull_rate * dt)
	if ceiling_block and clamped_desired < _cam_cur_dist:
		_cam_cur_dist = clamped_desired
	else:
		_cam_cur_dist = clampf(lerpf(_cam_cur_dist, clamped_desired, alpha), min_d, max_dist)
	_spring_arm.spring_length = _cam_cur_dist
	_camera.position = Vector3(0.0, 0.0, _cam_cur_dist)


func _get_crosshair_aim_point() -> Vector3:
	if _camera == null:
		return global_position + Vector3(-sin(_cam_yaw), 0.0, -cos(_cam_yaw)) * 50.0
	var ray_orig: Vector3 = _camera.global_position
	var ray_dir: Vector3 = -_camera.global_transform.basis.z
	var far_pt: Vector3 = ray_orig + ray_dir * 160.0
	var eye_pos: Vector3 = get_aim_origin() # y = 1.42m -> clears 1.05m 2F window sills by +0.37m!
	var eye_plane_t: float = maxf(0.25, (eye_pos - ray_orig).dot(ray_dir) + 0.12)
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(ray_orig + ray_dir * eye_plane_t, far_pt)
	q.collide_with_areas = false
	q.collide_with_bodies = true
	q.exclude = [get_rid()]
	var res: Dictionary = space.intersect_ray(q)
	if not res.is_empty():
		var hit_pos: Vector3 = res["position"] as Vector3
		var hit_col: Object = res.get("collider")
		# Window-sill clearance: if parallax grazes a waist-high sill/balustrade below eye height (<1.30m) right in front of us, verify eye-height LoS over the sill!
		if (not (hit_col is Combatant)) and (not (hit_col is WorldBoss)) and hit_pos.distance_to(eye_pos) <= 2.4 and hit_pos.y <= (eye_pos.y - 0.12):
			var eye_far: Vector3 = eye_pos + ray_dir * 160.0
			var sill_q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye_pos, eye_far)
			sill_q.collide_with_areas = false
			sill_q.collide_with_bodies = true
			sill_q.exclude = [get_rid()]
			var sill_res: Dictionary = space.intersect_ray(sill_q)
			if sill_res.is_empty():
				return eye_far
			var sill_hit: Vector3 = sill_res["position"] as Vector3
			if eye_pos.distance_to(sill_hit) > eye_pos.distance_to(hit_pos) + 1.2:
				return sill_hit
		return hit_pos
	return far_pt


func _update_interaction_scanner() -> void:
	if world_ref == null or not world_ref.has_method("find_nearest_interaction"):
		return
	if is_ziplining or is_fishing:
		_nearest_interactable = null
		_nearest_pickup = null
		emit_signal("interaction_prompt_changed", "")
		return
	var info: Dictionary = world_ref.call("find_nearest_interaction", global_position, 4.4)
	_nearest_interactable = info.get("interactable")
	_nearest_pickup = info.get("pickup")
	var prompt: String = String(info.get("prompt", ""))
	if _nearest_interactable == null and world_ref.has_method("get_nearby_fishing_prompt"):
		var fp: Dictionary = world_ref.call("get_nearby_fishing_prompt", self)
		if bool(fp.get("valid", false)):
			_nearest_interactable = fp.get("node")
			prompt = String(fp.get("prompt", ""))
	if _nearest_interactable == null and world_ref.has_method("get_nearby_zipline_prompt"):
		var zp: Dictionary = world_ref.call("get_nearby_zipline_prompt", self)
		if bool(zp.get("valid", false)):
			_nearest_interactable = zp.get("node")
			prompt = String(zp.get("prompt", ""))
	emit_signal("interaction_prompt_changed", prompt)


func _trigger_interact() -> void:
	if is_ziplining:
		return
	if is_fishing:
		cancel_fishing(false)
		return
	if _nearest_interactable != null and _nearest_interactable.has_meta("fishing_spot_idx"):
		if try_start_fishing(int(_nearest_interactable.get_meta("fishing_spot_idx", -1))):
			return
	if _nearest_interactable != null and (_nearest_interactable.has_meta("zipline_tower") or _nearest_interactable.has_meta("zipline_route_idx")):
		if world_ref != null and world_ref.has_method("try_interact_zipline"):
			if bool(world_ref.call("try_interact_zipline", self)):
				return
	if _nearest_interactable == null:
		if world_ref != null and world_ref.has_method("get_nearby_fishing_prompt"):
			var fp_now: Dictionary = world_ref.call("get_nearby_fishing_prompt", self)
			if bool(fp_now.get("valid", false)) and try_start_fishing(int(fp_now.get("spot_idx", -1))):
				return
		if world_ref != null and world_ref.has_method("try_interact_zipline"):
			world_ref.call("try_interact_zipline", self)
		return
	if _nearest_interactable is ForgeStation:
		var fg := _nearest_interactable as ForgeStation
		if fg.has_method("can_stoke_bellows") and bool(fg.call("can_stoke_bellows", entity_id, team_id)) and world_ref != null and world_ref.has_method("request_forge_stoke"):
			world_ref.call("request_forge_stoke", self, fg)
			return
		emit_signal("forge_requested", fg)
		return
	if world_ref != null and world_ref.has_method("request_interact"):
		world_ref.call("request_interact", entity_id, _nearest_interactable)


func can_use_alt_cursor() -> bool:
	return perk_points > 0 or GameConfig.match_pace == "explore" or is_movement_locked_by_duel_countdown()


func _trigger_disenchant() -> void:
	var target_pk: LootPickup = _nearest_pickup if is_instance_valid(_nearest_pickup) else null
	if target_pk == null and world_ref != null and world_ref.has_method("find_nearest_pickup"):
		target_pk = world_ref.call("find_nearest_pickup", global_position, 4.2) as LootPickup
	if target_pk == null or not is_instance_valid(target_pk):
		return
	if world_ref != null and world_ref.has_method("request_disenchant"):
		world_ref.call("request_disenchant", entity_id, target_pk)


func _is_gameplay_hotkey_blocked(check_emote_wheel: bool = true) -> bool:
	if _ui_blocked:
		return true
	var focus_owner: Control = get_viewport().gui_get_focus_owner() if get_viewport() != null else null
	if (focus_owner is LineEdit) or (focus_owner is TextEdit):
		return true
	if world_ref != null and world_ref.hud != null:
		if "_photo_mode_hud" in world_ref.hud and bool(world_ref.hud.get("_photo_mode_hud")):
			return true
		if check_emote_wheel and world_ref.hud.has_method("is_emote_wheel_open") and bool(world_ref.hud.call("is_emote_wheel_open")):
			return true
		if check_emote_wheel and world_ref.hud.has_method("is_ping_wheel_open") and bool(world_ref.hud.call("is_ping_wheel_open")):
			return true
	return false


func _cancel_disenchant_hold_if_needed() -> void:
	_disenchant_key_held = false
	_disenchant_hold_time = 0.0
	_disenchant_sweep_fired = false
	_gp_interact_held = false
	_gp_interact_hold_time = 0.0
	_gp_interact_disenchant_fired = false


func _cancel_ping_hold_if_needed() -> void:
	var was_open: bool = _ping_wheel_opened
	_ping_key_held = false
	_ping_hold_time = 0.0
	_ping_wheel_opened = false
	if was_open:
		if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("close_ping_wheel"):
			world_ref.hud.call("close_ping_wheel")
		if not GameConfig.is_silent_automated_run() and not _ui_blocked and not _alt_cursor_active:
			var em_open: bool = world_ref != null and world_ref.hud != null and world_ref.hud.has_method("is_emote_wheel_open") and bool(world_ref.hud.call("is_emote_wheel_open"))
			if not em_open:
				Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)


func _raycast_crosshair_context() -> Dictionary:
	if _camera == null or not is_inside_tree() or get_world_3d() == null:
		return {"point": _get_crosshair_aim_point(), "collider": null}
	var ray_orig: Vector3 = _camera.global_position
	var ray_dir: Vector3 = -_camera.global_transform.basis.z
	var far_pt: Vector3 = ray_orig + ray_dir * 160.0
	var eye_pos: Vector3 = get_aim_origin()
	var eye_plane_t: float = maxf(0.25, (eye_pos - ray_orig).dot(ray_dir) + 0.12)
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
	if space == null:
		return {"point": far_pt, "collider": null}
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(ray_orig + ray_dir * eye_plane_t, far_pt)
	q.collide_with_areas = false
	q.collide_with_bodies = true
	q.exclude = [get_rid()]
	var res: Dictionary = space.intersect_ray(q)
	if not res.is_empty():
		return {"point": res["position"] as Vector3, "collider": res.get("collider")}
	return {"point": far_pt, "collider": null}


func _try_trigger_duo_synergy_input() -> void:
	if not _is_gameplay_hotkey_blocked(true):
		if world_ref != null and world_ref.has_method("request_duo_synergy_resonance"):
			world_ref.call("request_duo_synergy_resonance", self)


func _trigger_ping(ping_type: String = "") -> void:
	if _ping_cd > 0.0 or world_ref == null or not world_ref.has_method("request_ping"):
		return
	var ctx: Dictionary = _raycast_crosshair_context()
	var aim_pt: Vector3 = ctx.get("point", _get_crosshair_aim_point())
	var hit_col: Object = ctx.get("collider")
	var resolved_ping_type: String = ping_type.strip_edges().to_lower()
	var target_pos: Vector3 = aim_pt

	# Round 76: Unified [G] Smart Ping "need_heal" slot directly triggers supply share + duo heal request!
	if resolved_ping_type == "need_heal":
		_ping_cd = 1.0
		AudioManager.play_sfx("duo_callout", -4.5)
		world_ref.call("request_ping", entity_id, get_team_id(), global_position, display_name, "need_heal")
		return

	if (resolved_ping_type.is_empty() or resolved_ping_type == "loot") and world_ref.has_method("find_nearest_pickup") and world_ref.has_method("request_loot_ping"):
		var near_p: LootPickup = world_ref.call("find_nearest_pickup", aim_pt, 5.5) as LootPickup
		if near_p == null:
			near_p = world_ref.call("find_nearest_pickup", global_position, 4.0) as LootPickup
		if is_instance_valid(near_p):
			_ping_cd = 1.0
			world_ref.call("request_loot_ping", entity_id, get_team_id(), near_p, display_name)
			return

	if resolved_ping_type.is_empty():
		var my_team: int = get_team_id()
		if hit_col is Combatant:
			var hc: Combatant = hit_col as Combatant
			if hc.team_id != my_team and hc.life_state != LifeState.ELIMINATED:
				resolved_ping_type = "danger"
				target_pos = hc.global_position
		elif hit_col is WorldBoss and (hit_col as WorldBoss).is_alive:
			resolved_ping_type = "danger"
			target_pos = (hit_col as WorldBoss).global_position

		if resolved_ping_type.is_empty() and "combatants" in world_ref:
			var best_enemy_d2: float = 3.2 * 3.2
			for c_raw in world_ref.combatants.values():
				if c_raw is Combatant and is_instance_valid(c_raw):
					var c: Combatant = c_raw as Combatant
					if c.team_id != my_team and c.life_state != LifeState.ELIMINATED:
						var d2: float = aim_pt.distance_squared_to(c.global_position + Vector3(0.0, 1.0, 0.0))
						if d2 <= best_enemy_d2:
							best_enemy_d2 = d2
							resolved_ping_type = "danger"
							target_pos = c.global_position

		if resolved_ping_type.is_empty():
			var hit_forge: ForgeStation = null
			if hit_col is ForgeStation:
				hit_forge = hit_col as ForgeStation
			elif hit_col is Node and (hit_col as Node).get_parent() is ForgeStation:
				hit_forge = (hit_col as Node).get_parent() as ForgeStation
			elif world_ref.has_method("find_nearest_forge"):
				hit_forge = world_ref.call("find_nearest_forge", aim_pt, 6.5) as ForgeStation
			if is_instance_valid(hit_forge):
				resolved_ping_type = "forge"
				target_pos = hit_forge.global_position

		if resolved_ping_type.is_empty():
			resolved_ping_type = "move"

	var d_xz := Vector2(target_pos.x, target_pos.z)
	if d_xz.length() > GameConfig.MAP_RADIUS:
		d_xz = d_xz.normalized() * (GameConfig.MAP_RADIUS - 4.0)
		target_pos.x = d_xz.x
		target_pos.z = d_xz.y
	var ground_y := TerrainMath.get_height(target_pos.x, target_pos.z)
	if target_pos.y > ground_y + 24.0 or target_pos.y < ground_y - 2.0:
		target_pos.y = ground_y
	_ping_cd = 1.0
	world_ref.call("request_ping", entity_id, get_team_id(), target_pos, display_name, resolved_ping_type)


func trigger_share_supplies() -> void:
	if life_state == LifeState.ELIMINATED or world_ref == null or not world_ref.has_method("request_share_supplies"):
		return
	AudioManager.play_sfx("duo_callout", -5.0)
	world_ref.call("request_share_supplies", entity_id)
