class_name PortableCampfire
extends Node3D

const MODEL_PATH := "res://assets/models/custom/portable_healing_campfire.glb"
const STEW_MODEL_PATH := "res://assets/models/custom/ghibli_campfire_soup_pot.glb"
const DURATION_SEC: float = 14.0
const HEAL_RADIUS: float = 6.5
const TICK_INTERVAL: float = 0.5
const HP_PER_TICK: float = 22.5
const ARMOR_PER_TICK: float = 12.5
const STEW_BREW_TIME: float = 2.5
const FEAST_DURATION_SEC: float = 40.0

var owner_id: int = 0
var owner_team: int = 1
var world_ref: Node = null
var time_left: float = DURATION_SEC
var is_stoked: bool = false
var heal_rate_mult: float = 1.0
var _tick_accum: float = 0.0
var _stew_charge: Dictionary = {} # entity_id -> float seconds standing inside HEAL_RADIUS
var _aura_ring: MeshInstance3D = null
var _ring_mat: StandardMaterial3D = null
var _ring_shader_mat: ShaderMaterial = null
var _hearth_rune: MeshInstance3D = null
var _light: OmniLight3D = null
var _stew_pot_node: Node3D = null
var _stew_steam_particles: GPUParticles3D = null
var _stew_label: Label3D = null
var _stew_simmer_audio: AudioStreamPlayer3D = null


func _ready() -> void:
	var gy := TerrainMath.get_height(global_position.x, global_position.z)
	global_position.y = gy - 0.04

	# Subtle mossy earth plinth underneath hearth stones so slopes never leave floating gaps
	var plinth_m := CylinderMesh.new()
	plinth_m.top_radius = 0.58
	plinth_m.bottom_radius = 0.64
	plinth_m.height = 0.44
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(0.28, 0.24, 0.18)
	pmat.roughness = 0.92
	plinth_m.material = pmat
	var plinth_mi := MeshInstance3D.new()
	plinth_mi.mesh = plinth_m
	plinth_mi.position = Vector3(0.0, -0.20, 0.0)
	add_child(plinth_mi)

	if ResourceLoader.exists(MODEL_PATH):
		var ps := load(MODEL_PATH) as PackedScene
		if ps != null:
			var model_holder := Node3D.new()
			model_holder.scale = Vector3.ONE * 0.78
			var sl_nrm := Vector3.UP.slerp(TerrainMath.get_normal(global_position.x, global_position.z).normalized(), 0.55).normalized()
			var right_ax := sl_nrm.cross(Vector3.FORWARD).normalized()
			if right_ax.length_squared() < 0.01:
				right_ax = Vector3.RIGHT
			var fwd_ax := right_ax.cross(sl_nrm).normalized()
			model_holder.basis = Basis(right_ax, sl_nrm, fwd_ax).orthonormalized() * Basis.IDENTITY.scaled(Vector3.ONE * 0.78)
			var inst := ps.instantiate() as Node3D
			model_holder.add_child(inst)
			add_child(model_holder)

	# Terrain-conforming 64-segment Ghibli healing breeze ribbon (hugs hills cleanly)
	_aura_ring = MeshInstance3D.new()
	_aura_ring.mesh = _build_terrain_ring(HEAL_RADIUS - 0.34, HEAL_RADIUS, 64)
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_ribbon.gdshader"):
		_ring_shader_mat = ShaderMaterial.new()
		_ring_shader_mat.shader = load("res://shaders/ghibli_vfx_ribbon.gdshader") as Shader
		_ring_shader_mat.set_shader_parameter("color_core", Color(0.92, 1.0, 0.88, 1.0))
		_ring_shader_mat.set_shader_parameter("color_edge", Color(0.30, 0.90, 0.62, 0.82))
		_ring_shader_mat.set_shader_parameter("color_accent", Color(0.98, 0.88, 0.48, 1.0))
		_ring_shader_mat.set_shader_parameter("scroll_speed", 0.85)
		_ring_shader_mat.set_shader_parameter("brush_freq", 10.0)
		_ring_shader_mat.set_shader_parameter("taper_head", 0.01)
		_ring_shader_mat.set_shader_parameter("taper_tail", 0.01)
		_ring_shader_mat.set_shader_parameter("petal_cutout", 0.35)
		_ring_shader_mat.set_shader_parameter("emission_boost", 1.35)
		_aura_ring.material_override = _ring_shader_mat

		if ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
			var hp := PlaneMesh.new()
			hp.size = Vector2(3.1, 3.1)
			var hmat := ShaderMaterial.new()
			hmat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
			hmat.set_shader_parameter("mode", 0)
			hmat.set_shader_parameter("rune_color", Color(0.36, 0.92, 0.66, 0.85))
			hmat.set_shader_parameter("wash_color", Color(0.96, 0.78, 0.36, 0.25))
			hmat.set_shader_parameter("accent_color", Color(1.0, 0.95, 0.82, 1.0))
			hmat.set_shader_parameter("petal_count", 6.0)
			hmat.set_shader_parameter("spin_speed", 0.45)
			hmat.set_shader_parameter("emission_boost", 1.25)
			_hearth_rune = MeshInstance3D.new()
			_hearth_rune.name = "CampfireHearthRune"
			_hearth_rune.mesh = hp
			_hearth_rune.material_override = hmat
			_hearth_rune.position = Vector3(0.0, 0.10, 0.0)
			_hearth_rune.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_hearth_rune)
	else:
		_ring_mat = StandardMaterial3D.new()
		_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		_ring_mat.albedo_color = Color(0.32, 1.0, 0.68, 0.44)
		_ring_mat.emission_enabled = true
		_ring_mat.emission = Color(0.26, 0.96, 0.62)
		_ring_mat.emission_energy_multiplier = 1.35
		_aura_ring.material_override = _ring_mat
	_aura_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_aura_ring)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 0.95, 0.0)
	_light.light_color = Color(1.0, 0.72, 0.34)
	_light.light_energy = 2.6
	_light.omni_range = 9.5
	add_child(_light)

	# Round 60: Cozy Ghibli Campfire Stew Cauldron suspended over hearth + gentle steam + simmering 3D audio + Label3D!
	_stew_pot_node = Node3D.new()
	_stew_pot_node.name = "GhibliCampfireStewPot"
	_stew_pot_node.position = Vector3(0.0, 0.02, 0.0)
	var loaded_stew_glb: bool = false
	if ResourceLoader.exists(STEW_MODEL_PATH):
		var stew_ps := load(STEW_MODEL_PATH) as PackedScene
		if stew_ps != null:
			var stew_inst := stew_ps.instantiate() as Node3D
			if stew_inst != null:
				_stew_pot_node.add_child(stew_inst)
				var fallback_pot_mat := StandardMaterial3D.new()
				fallback_pot_mat.albedo_color = Color(0.26, 0.24, 0.24)
				fallback_pot_mat.roughness = 0.72
				_ensure_campfire_mesh_mats(stew_inst, fallback_pot_mat)
				loaded_stew_glb = true
	if not loaded_stew_glb:
		var pot_mat := StandardMaterial3D.new()
		pot_mat.albedo_color = Color(0.22, 0.20, 0.22)
		pot_mat.roughness = 0.68
		pot_mat.metallic = 0.32
		var pot_m := SphereMesh.new()
		pot_m.radius = 0.26
		pot_m.height = 0.38
		pot_m.material = pot_mat
		var pot_mi := MeshInstance3D.new()
		pot_mi.mesh = pot_m
		pot_mi.material_override = pot_mat
		pot_mi.position = Vector3(0.0, 0.62, 0.0)
		_stew_pot_node.add_child(pot_mi)

		var broth_mat := StandardMaterial3D.new()
		broth_mat.albedo_color = Color(0.96, 0.68, 0.24)
		broth_mat.emission_enabled = true
		broth_mat.emission = Color(0.92, 0.56, 0.16)
		broth_mat.emission_energy_multiplier = 0.65
		broth_mat.roughness = 0.24
		var broth_m := CylinderMesh.new()
		broth_m.top_radius = 0.21
		broth_m.bottom_radius = 0.20
		broth_m.height = 0.04
		broth_m.material = broth_mat
		var broth_mi := MeshInstance3D.new()
		broth_mi.mesh = broth_m
		broth_mi.material_override = broth_mat
		broth_mi.position = Vector3(0.0, 0.77, 0.0)
		_stew_pot_node.add_child(broth_mi)
	add_child(_stew_pot_node)

	# Gentle rising stew steam motes (explicit StandardMaterial3D, NULL_MAT=0!)
	_stew_steam_particles = GPUParticles3D.new()
	_stew_steam_particles.name = "CampfireStewSteam"
	_stew_steam_particles.position = Vector3(0.0, 0.88, 0.0)
	_stew_steam_particles.amount = 14
	_stew_steam_particles.lifetime = 1.9
	var steam_pmat := ParticleProcessMaterial.new()
	steam_pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	steam_pmat.emission_sphere_radius = 0.18
	steam_pmat.direction = Vector3(0.0, 1.0, 0.0)
	steam_pmat.spread = 18.0
	steam_pmat.gravity = Vector3(0.0, 0.35, 0.0)
	steam_pmat.initial_velocity_min = 0.35
	steam_pmat.initial_velocity_max = 0.72
	steam_pmat.scale_min = 0.55
	steam_pmat.scale_max = 1.25
	_stew_steam_particles.process_material = steam_pmat
	var steam_mesh := SphereMesh.new()
	steam_mesh.radius = 0.085
	steam_mesh.height = 0.17
	steam_mesh.radial_segments = 8
	steam_mesh.rings = 5
	var steam_mat := StandardMaterial3D.new()
	steam_mat.albedo_color = Color(0.98, 0.96, 0.90, 0.46)
	steam_mat.emission_enabled = true
	steam_mat.emission = Color(1.0, 0.94, 0.82)
	steam_mat.emission_energy_multiplier = 0.55
	steam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	steam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	steam_mesh.material = steam_mat
	_stew_steam_particles.draw_pass_1 = steam_mesh
	_stew_steam_particles.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_stew_steam_particles)

	# Compact overhead Ghibli Stew Label3D
	_stew_label = Label3D.new()
	_stew_label.name = "CampfireStewLabel"
	_stew_label.text = GameConfig.tr_keyed("🍲 Warm Ghibli Stew", "🍲 สตูว์จิบลิอุ่นใจ")
	_stew_label.position = Vector3(0.0, 1.95, 0.0)
	_stew_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_stew_label.font_size = 34
	_stew_label.pixel_size = 0.0072
	_stew_label.outline_size = 9
	_stew_label.modulate = Color(1.0, 0.92, 0.66)
	_stew_label.outline_modulate = Color(0.16, 0.10, 0.06, 0.95)
	add_child(_stew_label)
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_refresh_stew_label")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)

	# Warm simmering stew 3D loop audio
	_stew_simmer_audio = AudioStreamPlayer3D.new()
	_stew_simmer_audio.name = "CampfireStewSimmerAudio"
	_stew_simmer_audio.bus = "Ambient" if AudioServer.get_bus_index("Ambient") >= 0 else "Master"
	_stew_simmer_audio.position = Vector3(0.0, 0.85, 0.0)
	_stew_simmer_audio.max_distance = 16.0
	_stew_simmer_audio.unit_size = 3.2
	_stew_simmer_audio.volume_db = -10.0
	_stew_simmer_audio.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	var simmer_stream := AudioManager.get_stream("campfire_stew_simmer")
	if simmer_stream != null:
		_stew_simmer_audio.stream = simmer_stream
	add_child(_stew_simmer_audio)
	if DisplayServer.get_name() != "headless" and _stew_simmer_audio.stream != null:
		_stew_simmer_audio.play()


func _refresh_stew_label() -> void:
	if is_instance_valid(_stew_label):
		if is_stoked:
			_stew_label.text = GameConfig.tr_keyed("🔥 Stoked Ghibli Hearth (1.5x)", "🔥 กองไฟเติมฟืนอุ่นแรง (x1.5)")
		else:
			_stew_label.text = GameConfig.tr_keyed("🍲 Warm Ghibli Stew", "🍲 สตูว์จิบลิอุ่นใจ")


func can_stoke_campfire(actor: Node) -> bool:
	if is_stoked or time_left <= 0.5 or not (actor is Combatant) or not is_instance_valid(actor):
		return false
	var c := actor as Combatant
	if c.team_id != owner_team or c.life_state == Combatant.LifeState.ELIMINATED or c.life_state == Combatant.LifeState.CHICKEN:
		return false
	return c.shards >= CampfireAndWaystoneService.CAMPFIRE_STOKE_COST


func get_prompt_text() -> String:
	if is_stoked:
		return ""
	return GameConfig.tr_keyed("[{interact}] Stoke Campfire (%d Shards • +10s & 1.5x Heal)", "[{interact}] เติมฟืนกองไฟ (%d Shards • +10 วิ & ฟื้น x1.5)") % CampfireAndWaystoneService.CAMPFIRE_STOKE_COST


func stoke_campfire(actor: Node) -> bool:
	if not can_stoke_campfire(actor):
		return false
	var c := actor as Combatant
	var cost: int = CampfireAndWaystoneService.CAMPFIRE_STOKE_COST
	c.shards = maxi(0, c.shards - cost)
	is_stoked = true
	time_left += CampfireAndWaystoneService.CAMPFIRE_STOKE_EXTEND_SEC
	heal_rate_mult = CampfireAndWaystoneService.CAMPFIRE_STOKE_HEAL_MULT
	var now_s: float = Time.get_ticks_msec() * 0.001
	if world_ref != null and "sanctuary_service" in world_ref and world_ref.sanctuary_service != null:
		world_ref.sanctuary_service.record_campfire_stoke(c.entity_id, now_s)
	_refresh_stew_label()
	if is_instance_valid(_light):
		_light.light_color = Color(1.0, 0.78, 0.30)
		_light.omni_range = 11.5
	AudioManager.play_sfx_3d("campfire_stoke_crackle", global_position + Vector3(0.0, 0.85, 0.0), -1.5)
	if world_ref != null and world_ref.has_method("spawn_aoe_ring"):
		world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.72, 0.24), HEAL_RADIUS * 0.85)
	if c.is_local_player and world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Campfire Stoked! (+10s • 1.5x Heal & Hearth Warmth)", "🔥 เติมฟืนกองไฟสำเร็จ! (+10 วิ • ฟื้นพลัง x1.5 & ไออุ่นกองไฟ)"), Color(1.0, 0.82, 0.34))
	c.sync_inventory_now()
	return true


func _ensure_campfire_mesh_mats(node: Node, fallback_mat: StandardMaterial3D) -> void:
	if node == null or fallback_mat == null:
		return
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.material_override == null:
			for si in range(mi.mesh.get_surface_count()):
				if mi.get_active_material(si) == null:
					mi.set_surface_override_material(si, fallback_mat)
	for ch in node.get_children():
		_ensure_campfire_mesh_mats(ch, fallback_mat)


func _build_terrain_ring(radius_in: float, radius_out: float, segs: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var verts_in: Array[Vector3] = []
	var verts_out: Array[Vector3] = []
	for i in range(segs + 1):
		var a := TAU * float(i) / float(segs)
		var ca := cos(a)
		var sa := sin(a)
		var xi := ca * radius_in
		var zi := sa * radius_in
		var xo := ca * radius_out
		var zo := sa * radius_out
		var yi := TerrainMath.get_height(global_position.x + xi, global_position.z + zi) - global_position.y + 0.09
		var yo := TerrainMath.get_height(global_position.x + xo, global_position.z + zo) - global_position.y + 0.09
		verts_in.append(Vector3(xi, yi, zi))
		verts_out.append(Vector3(xo, yo, zo))
	for i in range(segs):
		var u0 := float(i) / float(segs)
		var u1 := float(i + 1) / float(segs)
		var i0 := verts_in[i]
		var o0 := verts_out[i]
		var i1 := verts_in[i + 1]
		var o1 := verts_out[i + 1]
		st.set_normal(Vector3.UP); st.set_uv(Vector2(u0, 0.0)); st.add_vertex(i0)
		st.set_normal(Vector3.UP); st.set_uv(Vector2(u0, 1.0)); st.add_vertex(o0)
		st.set_normal(Vector3.UP); st.set_uv(Vector2(u1, 1.0)); st.add_vertex(o1)
		st.set_normal(Vector3.UP); st.set_uv(Vector2(u0, 0.0)); st.add_vertex(i0)
		st.set_normal(Vector3.UP); st.set_uv(Vector2(u1, 1.0)); st.add_vertex(o1)
		st.set_normal(Vector3.UP); st.set_uv(Vector2(u1, 0.0)); st.add_vertex(i1)
	return st.commit()


func _process(delta: float) -> void:
	time_left -= delta
	if time_left <= 0.0:
		queue_free()
		return

	var t := Time.get_ticks_msec() * 0.001
	var fade_mul := clampf(time_left * 0.5, 0.05, 1.0) if time_left < 2.0 else 1.0
	if _ring_shader_mat != null:
		_ring_shader_mat.set_shader_parameter("alpha_fade", (0.76 + 0.18 * sin(t * 3.6)) * fade_mul)
	if _hearth_rune != null and _hearth_rune.material_override is ShaderMaterial:
		(_hearth_rune.material_override as ShaderMaterial).set_shader_parameter("alpha_fade", 0.82 * fade_mul)
	if _ring_mat != null:
		var pulse_a := 0.36 + 0.12 * sin(t * 3.6)
		pulse_a *= fade_mul
		_ring_mat.albedo_color.a = pulse_a
	if is_instance_valid(_light):
		_light.light_energy = 2.35 + 0.40 * sin(t * 9.5)
	if DisplayServer.get_name() != "headless" and is_instance_valid(_stew_simmer_audio) and _stew_simmer_audio.stream != null and time_left > 1.0 and not _stew_simmer_audio.playing:
		_stew_simmer_audio.play()

	if not world_ref or (NetworkManager.is_networked and not multiplayer.is_server()):
		return

	_tick_accum += delta
	if _tick_accum >= TICK_INTERVAL:
		_tick_accum = 0.0
		_heal_nearby_allies_authority()


func _heal_nearby_allies_authority() -> void:
	if world_ref == null or not world_ref.has_method("get"):
		return
	var healed_any := false
	var present_ids: Dictionary = {}
	var allies_in_ring: Array = []
	for c in world_ref.combatants.values():
		if not is_instance_valid(c):
			continue
		if c.team_id != owner_team:
			continue
		if c.life_state == Combatant.LifeState.ELIMINATED or c.life_state == Combatant.LifeState.CHICKEN:
			continue
		var d2 := Vector2(c.global_position.x - global_position.x, c.global_position.z - global_position.z).length()
		if d2 > HEAL_RADIUS:
			continue
		allies_in_ring.append(c)

	var duo_mult: float = CampfireAndWaystoneService.CAMPFIRE_DUO_HEAL_MULT if allies_in_ring.size() >= 2 else 1.0
	var eff_mult: float = heal_rate_mult * duo_mult
	var now_s: float = Time.get_ticks_msec() * 0.001
	var sanc_svc: Variant = world_ref.get("sanctuary_service") if ("sanctuary_service" in world_ref) else null

	for c_raw in allies_in_ring:
		var c := c_raw as Combatant
		var changed := false
		if c.hp < c.max_hp:
			c.hp = minf(c.max_hp, c.hp + HP_PER_TICK * eff_mult)
			changed = true
		if c.armor < c.max_armor:
			c.armor = minf(c.max_armor, c.armor + ARMOR_PER_TICK * eff_mult)
			changed = true
		if changed:
			c.sync_inventory_now()
			healed_any = true

		# Round 60: Cozy Ghibli Campfire Stew Feast — 2.5s standing inside HEAL_RADIUS grants 40s Hearty Stew Feast!
		var cid: int = c.entity_id
		present_ids[cid] = true
		var next_charge: float = float(_stew_charge.get(cid, 0.0)) + TICK_INTERVAL
		_stew_charge[cid] = next_charge
		if next_charge >= STEW_BREW_TIME:
			var cur_feast: float = float(c.get("camp_feast_timer")) if ("camp_feast_timer" in c) else 0.0
			if cur_feast <= 32.0 and c.has_method("apply_campfire_feast_authority"):
				c.call("apply_campfire_feast_authority", FEAST_DURATION_SEC)
				AudioManager.play_sfx_3d("feast_buff_chime", global_position + Vector3(0.0, 1.1, 0.0), -2.5)
				_stew_charge[cid] = 0.0

		# Round 98: Hearth Warmth dwell bonus (2.2s -> 25s +6% Speed & OOC Armor Regen)
		if sanc_svc != null and sanc_svc.has_method("accumulate_campfire_dwell"):
			var w_res: Dictionary = sanc_svc.call("accumulate_campfire_dwell", cid, TICK_INTERVAL, now_s)
			if bool(w_res.get("granted_warmth", false)):
				AudioManager.play_sfx_3d("campfire_warmth_buff", global_position + Vector3(0.0, 1.05, 0.0), -2.5)
				if c.is_local_player and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
					world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Hearth Warmth! (+6% Speed & OOC Armor Regen 25s)", "🔥 ไออุ่นกองไฟ! (+6% ความเร็ว & ฟื้นเกราะนอกการต่อสู้ 25 วิ)"), Color(1.0, 0.84, 0.38))
	for tracked_id in _stew_charge.keys():
		if not present_ids.has(tracked_id):
			_stew_charge.erase(tracked_id)
			if sanc_svc != null and sanc_svc.has_method("clear_campfire_dwell"):
				sanc_svc.call("clear_campfire_dwell", int(tracked_id))
	if healed_any:
		AudioManager.play_sfx_3d("campfire_heal_tick", global_position, -10.0)
