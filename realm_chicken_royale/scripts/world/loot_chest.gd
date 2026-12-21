class_name LootChest
extends Node3D

signal chest_opened(chest_node: LootChest, opener_id: int)

var chest_id: int = 0
var is_gold: bool = false
var is_supply_drop: bool = false
var is_secret_relic: bool = false
var is_opened: bool = false
var is_unlocking: bool = false
var unlock_duration: float = 5.0
var unlock_time_left: float = 5.0
var unlocker_id: int = 0

var _model: Node3D
var _glow_light: OmniLight3D
var _sky_beam: MeshInstance3D
var _ground_rune: MeshInstance3D
var _dist_label: Label3D
var _last_dist_label_text: String = ""
var _last_dist_label_vis: bool = true
var _label_dirty_skips: int = 0


func _ready() -> void:
	_build_visual()
	if _dist_label == null:
		set_process(false)


func _load_cached_chest_scene(path: String) -> PackedScene:
	var k := "wb_ps|" + path
	if GameConfig != null and GameConfig.runtime_material_cache.has(k):
		return GameConfig.runtime_material_cache[k] as PackedScene
	var ps: PackedScene = (load(path) as PackedScene) if ResourceLoader.exists(path) else null
	if GameConfig != null:
		GameConfig.runtime_material_cache[k] = ps
	return ps


func _build_visual() -> void:
	var ps: PackedScene = null
	if is_secret_relic:
		ps = _load_cached_chest_scene("res://assets/models/custom/golden_relic_chest.glb")
	elif is_supply_drop:
		ps = _load_cached_chest_scene("res://assets/models/custom/mythic_dragon_chest.glb")
	if ps == null:
		ps = _load_cached_chest_scene("res://assets/models/props/chest_gold.glb" if (is_gold or is_supply_drop) else "res://assets/models/props/chest.glb")
	if ps != null:
		_model = ps.instantiate() as Node3D
		_model.scale = Vector3.ONE * (1.06 if is_secret_relic else (1.18 if is_supply_drop else 0.85))
		_model.position.y = 0.0
		add_child(_model)
		# Round 110 (Phase 6 Sprint 3): Distance-cull regular/gold chests beyond 135m (cuts ~80+ distant chest draw calls!)
		if not is_supply_drop and not is_secret_relic:
			var c_stk: Array[Node] = [_model]
			while not c_stk.is_empty():
				var c_nd: Node = c_stk.pop_back()
				if c_nd is MeshInstance3D:
					var cmi := c_nd as MeshInstance3D
					cmi.visibility_range_end = 135.0
					cmi.visibility_range_end_margin = 15.0
				for c_ch in c_nd.get_children():
					c_stk.append(c_ch)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var is_big_box := (is_supply_drop or is_secret_relic)
	var bkey := "chest_box|1" if is_big_box else "chest_box|0"
	var box: BoxShape3D = null
	if GameConfig != null and GameConfig.runtime_material_cache.has(bkey):
		box = GameConfig.runtime_material_cache[bkey] as BoxShape3D
	if box == null:
		box = BoxShape3D.new()
		box.size = Vector3(1.5, 1.3, 1.3) if is_big_box else Vector3(1.3, 1.1, 1.1)
		if GameConfig != null:
			GameConfig.runtime_material_cache[bkey] = box
	cs.shape = box
	cs.position = Vector3(0.0, 0.55, 0.0)
	sb.add_child(cs)
	add_child(sb)

	_glow_light = OmniLight3D.new()
	_glow_light.position = Vector3(0.0, 1.35, 0.0)
	_glow_light.light_color = Color(0.24, 0.96, 0.68) if is_secret_relic else (Color(1.0, 0.78, 0.16) if (is_gold or is_supply_drop) else Color(0.42, 0.86, 1.0))
	_glow_light.light_energy = 2.8 if is_supply_drop else (2.4 if is_secret_relic else (1.4 if is_gold else 0.75))
	_glow_light.omni_range = 11.0 if is_supply_drop else (9.5 if is_secret_relic else 5.5)
	add_child(_glow_light)

	if is_supply_drop or is_secret_relic:
		_sky_beam = MeshInstance3D.new()
		_sky_beam.name = "RelicSkyBeam" if is_secret_relic else "SupplySkyBeam"
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.26 if is_secret_relic else 0.34
		cyl.bottom_radius = 0.50 if is_secret_relic else 0.64
		cyl.height = 44.0 if is_secret_relic else 48.0
		cyl.radial_segments = 18
		cyl.cap_top = false
		cyl.cap_bottom = false
		var beam_col := Color(0.28, 0.90, 0.64) if is_secret_relic else Color(0.98, 0.78, 0.26)
		if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
			var sh := load("res://shaders/ghibli_rune_circle.gdshader") as Shader
			var bmat := ShaderMaterial.new()
			bmat.shader = sh
			bmat.set_shader_parameter("mode", 2)
			bmat.set_shader_parameter("rune_color", beam_col.lerp(Color(1.0, 0.96, 0.84), 0.28))
			bmat.set_shader_parameter("wash_color", Color(beam_col.r, beam_col.g, beam_col.b, 0.30))
			bmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
			bmat.set_shader_parameter("spin_speed", 0.65)
			bmat.set_shader_parameter("emission_boost", 1.55)
			_sky_beam.material_override = bmat

			var rp := PlaneMesh.new()
			rp.size = Vector2(3.8 if is_secret_relic else 4.6, 3.8 if is_secret_relic else 4.6)
			var rmat := ShaderMaterial.new()
			rmat.shader = sh
			rmat.set_shader_parameter("mode", 0)
			rmat.set_shader_parameter("rune_color", Color(beam_col.r, beam_col.g, beam_col.b, 0.88))
			rmat.set_shader_parameter("wash_color", Color(beam_col.r, beam_col.g, beam_col.b, 0.25))
			rmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
			rmat.set_shader_parameter("petal_count", 8.0)
			rmat.set_shader_parameter("spin_speed", 0.55)
			rmat.set_shader_parameter("emission_boost", 1.35)
			_ground_rune = MeshInstance3D.new()
			_ground_rune.name = "ChestRuneCircle"
			_ground_rune.mesh = rp
			_ground_rune.material_override = rmat
			_ground_rune.position = Vector3(0.0, 0.08, 0.0)
			_ground_rune.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_ground_rune)
		else:
			var bmat := StandardMaterial3D.new()
			bmat.albedo_color = Color(beam_col.r, beam_col.g, beam_col.b, 0.26)
			bmat.emission_enabled = true
			bmat.emission = beam_col
			bmat.emission_energy_multiplier = 2.4
			bmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			cyl.material = bmat
		_sky_beam.mesh = cyl
		_sky_beam.position = Vector3(0.0, 22.0 if is_secret_relic else 24.0, 0.0)
		_sky_beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_sky_beam)

		_dist_label = Label3D.new()
		_dist_label.name = "RelicDistLabel" if is_secret_relic else "SupplyDistLabel"
		_dist_label.text = GameConfig.tr_keyed("🏺 Ancient Relic Chest", "🏺 หีบสมบัติลับโบราณ") if is_secret_relic else "⭐ SUPPLY DROP"
		_dist_label.position = Vector3(0.0, 2.5 if is_secret_relic else 3.1, 0.0)
		_dist_label.font_size = 38 if is_secret_relic else 44
		_dist_label.outline_size = 10
		_dist_label.modulate = Color(0.36, 1.0, 0.74) if is_secret_relic else Color(1.0, 0.88, 0.30)
		_dist_label.outline_modulate = Color(0.04, 0.08, 0.06)
		_dist_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_dist_label.no_depth_test = true
		add_child(_dist_label)


func _set_dist_label_dirty(txt: String, vis: bool, col: Color = Color(-1.0, -1.0, -1.0)) -> void:
	if _dist_label == null:
		return
	if _last_dist_label_vis != vis:
		_last_dist_label_vis = vis
		_dist_label.visible = vis
	if not vis:
		_label_dirty_skips += 1
		return
	if col.r >= 0.0:
		_dist_label.modulate = col
	if _last_dist_label_text != txt:
		_last_dist_label_text = txt
		_dist_label.text = txt
	else:
		_label_dirty_skips += 1


func _process(delta: float) -> void:
	if _dist_label == null or is_opened:
		return
	var cam := get_viewport().get_camera_3d() if get_viewport() != null else null
	if is_secret_relic and is_unlocking:
		if NetworkManager.is_networked and not multiplayer.is_server():
			unlock_time_left = maxf(0.0, unlock_time_left - delta)
		_set_dist_label_dirty(GameConfig.tr_keyed("⏳ Unlocking Relic %.1fs...", "⏳ ปลดผนึกหีบสมบัติลับ %.1fs...") % maxf(0.0, unlock_time_left), true, Color(1.0, 0.90, 0.36))
		return
	if cam != null:
		var d_m := int(round(global_position.distance_to(cam.global_position)))
		if is_secret_relic:
			_set_dist_label_dirty(GameConfig.tr_keyed("🏺 Ancient Relic • %dm", "🏺 หีบสมบัติลับโบราณ • %dm") % d_m, d_m <= 115)
		else:
			_set_dist_label_dirty("⭐ SUPPLY DROP • %dm" % d_m, true)


func start_relic_unlock(actor_id: int) -> void:
	if is_opened or is_unlocking or not is_secret_relic:
		return
	is_unlocking = true
	unlocker_id = actor_id
	unlock_time_left = unlock_duration
	if is_instance_valid(_sky_beam):
		_sky_beam.visible = true
		if _sky_beam.material_override is ShaderMaterial:
			var smat := _sky_beam.material_override as ShaderMaterial
			smat.set_shader_parameter("rune_color", Color(1.0, 0.90, 0.38, 1.0))
			smat.set_shader_parameter("wash_color", Color(0.36, 1.0, 0.72, 0.45))
			smat.set_shader_parameter("spin_speed", 1.65)
			smat.set_shader_parameter("emission_boost", 2.35)
		elif _sky_beam.mesh is CylinderMesh:
			var mat := (_sky_beam.mesh as CylinderMesh).material as StandardMaterial3D
			if mat != null:
				mat.albedo_color = Color(1.0, 0.88, 0.32, 0.46)
				mat.emission = Color(1.0, 0.86, 0.28)
				mat.emission_energy_multiplier = 4.2
	if is_instance_valid(_glow_light):
		_glow_light.light_energy = 5.0
		_glow_light.omni_range = 20.0
	if is_instance_valid(_dist_label):
		_dist_label.visible = true
		_dist_label.text = GameConfig.tr_keyed("⏳ Unlocking Relic %.1fs...", "⏳ ปลดผนึกหีบสมบัติลับ %.1fs...") % unlock_time_left


func mark_opened() -> void:
	if is_opened:
		return
	is_opened = true
	is_unlocking = false
	if is_secret_relic:
		AudioManager.play_sfx_3d("relic_vault_chime", global_position, -2.0)
		AudioManager.play_sfx_3d("relic_coffer_unseal", global_position, -3.5)
	elif is_gold:
		AudioManager.play_sfx_3d("chest_royal_creak", global_position, -4.5)
		AudioManager.play_sfx_3d("relic_coffer_unseal", global_position, -5.0)
	else:
		AudioManager.play_sfx_3d("chest_royal_creak", global_position, -4.5)
	if _glow_light != null:
		_glow_light.light_energy = 0.0
		_glow_light.visible = false
	if _sky_beam != null:
		_sky_beam.visible = false
	if _ground_rune != null:
		_ground_rune.visible = false
	if _dist_label != null:
		_dist_label.visible = false
		_last_dist_label_vis = false
	set_process(false)
	if _model != null:
		var tw := create_tween()
		tw.tween_property(_model, "scale", Vector3(1.05, 0.65, 1.05), 0.16).set_trans(Tween.TRANS_BACK)
		tw.tween_property(_model, "scale", Vector3(0.85, 0.55, 0.85), 0.14)


func reset_chest() -> void:
	is_opened = false
	is_unlocking = false
	unlock_time_left = unlock_duration
	unlocker_id = 0
	if is_instance_valid(_glow_light):
		_glow_light.visible = true
		_glow_light.light_energy = 2.8 if is_supply_drop else (2.4 if is_secret_relic else (1.4 if is_gold else 0.75))
		_glow_light.omni_range = 11.0 if is_supply_drop else (9.5 if is_secret_relic else 5.5)
	if is_instance_valid(_sky_beam):
		_sky_beam.visible = true
	if is_instance_valid(_ground_rune):
		_ground_rune.visible = true
	if is_instance_valid(_dist_label):
		_dist_label.visible = true
		_last_dist_label_vis = true
		_last_dist_label_text = ""
	if is_instance_valid(_model):
		_model.scale = Vector3.ONE * (1.06 if is_secret_relic else (1.18 if is_supply_drop else 0.85))


func get_prompt_text() -> String:
	if is_opened:
		return ""
	if is_secret_relic:
		if is_unlocking:
			return GameConfig.tr_keyed("⏳ Unlocking Ancient Relic Chest (%.1fs)...", "⏳ กำลังปลดผนึกหีบสมบัติลับโบราณ (%.1f วิ)...") % maxf(0.0, unlock_time_left)
		return GameConfig.tr_keyed("[{interact}] Unlock Ancient Relic Chest (5s — Epic + 55 Shards)", "[{interact}] ปลดผนึกหีบสมบัติลับโบราณ (5 วิ — Epic + 55 Shards)")
	if is_supply_drop:
		return GameConfig.tr_keyed("[{interact}] Open Legendary Supply Drop!", "[{interact}] เปิดหีบ Supply Drop ระดับตำนาน!")
	return GameConfig.tr_keyed("[{interact}] Open Golden Chest", "[{interact}] เปิดหีบสมบัติทองคำ") if is_gold else GameConfig.tr_keyed("[{interact}] Open Treasure Chest", "[{interact}] เปิดหีบสมบัติ")
