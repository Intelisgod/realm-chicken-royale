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
var _model_path: String = ""
var _lid_pivot: Node3D
var _open_parts: Array[Node3D] = []

# Opened chests keep their lid open so players can tell at a glance which chests are already looted.
# The chest GLBs are one mesh each, so the lid is split off at runtime (triangles above the seam height)
# and hinged on the back edge (-z; the clasp is on +z). Split meshes are cached per model.
const LID_SEAM_Y := {
	"res://assets/models/props/chest.glb": 0.70,
	"res://assets/models/props/chest_gold.glb": 0.70,
	"res://assets/models/custom/golden_relic_chest.glb": 0.88,
	"res://assets/models/custom/mythic_dragon_chest.glb": 0.76,
}
const LID_OPEN_DEG := -108.0
static var _lid_split_cache: Dictionary = {}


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
		_model_path = ps.resource_path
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
	_open_lid(true)


## Split [param mesh] into {body, lid, seam, hinge_z} by triangle centroid height (cached per model path).
static func _split_lid_mesh(path: String, mesh: Mesh) -> Dictionary:
	if _lid_split_cache.has(path):
		return _lid_split_cache[path]
	var seam: float = LID_SEAM_Y.get(path, 0.0)
	var out := {}
	if seam > 0.0 and mesh != null:
		var body := ArrayMesh.new()
		var lid := ArrayMesh.new()
		var hinge_z := 99.0
		for si in mesh.get_surface_count():
			var arr := mesh.surface_get_arrays(si)
			var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var idx: PackedInt32Array = arr[Mesh.ARRAY_INDEX] if arr[Mesh.ARRAY_INDEX] != null else PackedInt32Array()
			if idx.is_empty():
				idx.resize(verts.size())
				for i in verts.size():
					idx[i] = i
			var body_idx := PackedInt32Array()
			var lid_idx := PackedInt32Array()
			for t in range(0, idx.size() - 2, 3):
				var tri := [idx[t], idx[t + 1], idx[t + 2]]
				var ups := 0
				for vi in tri:
					if verts[vi].y > seam:
						ups += 1
				if ups == 3:
					lid_idx.append_array(PackedInt32Array(tri))
				elif ups == 0:
					body_idx.append_array(PackedInt32Array(tri))
				else:
					_clip_triangle_at_seam(arr, tri, seam, body_idx, lid_idx)
					verts = arr[Mesh.ARRAY_VERTEX]
			arr[Mesh.ARRAY_INDEX] = idx
			for part in [[body, body_idx], [lid, lid_idx]]:
				if (part[1] as PackedInt32Array).is_empty():
					continue
				var a2 := arr.duplicate()
				a2[Mesh.ARRAY_INDEX] = part[1]
				(part[0] as ArrayMesh).add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a2)
				(part[0] as ArrayMesh).surface_set_material((part[0] as ArrayMesh).get_surface_count() - 1, mesh.surface_get_material(si))
			for j in lid_idx:
				hinge_z = minf(hinge_z, verts[j].z)
		if lid.get_surface_count() > 0 and body.get_surface_count() > 0:
			out = {"body": body, "lid": lid, "seam": seam, "hinge_z": hinge_z}
	_lid_split_cache[path] = out
	return out


## Cut one triangle at y = [param seam]; new interpolated vertices are appended to every per-vertex array of
## [param arr]. Winding order is kept so faces stay front-facing.
static func _clip_triangle_at_seam(arr: Array, tri: Array, seam: float, below: PackedInt32Array, above: PackedInt32Array) -> void:
	var poly_hi: Array = []
	var poly_lo: Array = []
	for k in 3:
		var i: int = tri[k]
		var j: int = tri[(k + 1) % 3]
		var yi: float = (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)[i].y
		var yj: float = (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array)[j].y
		if yi > seam:
			poly_hi.append(i)
		else:
			poly_lo.append(i)
		if (yi > seam) != (yj > seam):
			var n := _append_lerp_vertex(arr, i, j, (seam - yi) / (yj - yi))
			poly_hi.append(n)
			poly_lo.append(n)
	for pair in [[poly_hi, above], [poly_lo, below]]:
		var poly: Array = pair[0]
		for f in range(1, poly.size() - 1):
			(pair[1] as PackedInt32Array).append_array(PackedInt32Array([poly[0], poly[f], poly[f + 1]]))


static func _append_lerp_vertex(arr: Array, i: int, j: int, t: float) -> int:
	var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var n := v.size()
	for slot in arr.size():
		var a = arr[slot]
		if a == null or slot == Mesh.ARRAY_INDEX:
			continue
		if a is PackedVector3Array:
			var r: Vector3 = a[i].lerp(a[j], t)
			a.append(r.normalized() if slot == Mesh.ARRAY_NORMAL else r)
		elif a is PackedVector2Array:
			a.append(a[i].lerp(a[j], t))
		elif a is PackedColorArray:
			a.append(a[i].lerp(a[j], t))
		elif a is PackedFloat32Array:
			var stride: int = a.size() / n
			for c in stride:
				a.append(lerpf(a[i * stride + c], a[j * stride + c], t))
		elif a is PackedInt32Array or a is PackedByteArray:
			var stride2: int = a.size() / n
			for c in stride2:
				a.append(a[i * stride2 + c])
		arr[slot] = a
	return n


## Show the chest with its lid hinged open ([param animate] swings it) or restore the closed model.
func _open_lid(animate: bool) -> void:
	if _model == null:
		return
	var src: MeshInstance3D = null
	for c in _model.get_children():
		if c is MeshInstance3D:
			src = c
			break
	var split := _split_lid_mesh(_model_path, src.mesh if src != null else null)
	if split.is_empty():
		var tw0 := create_tween()  # unknown model: old squash fallback
		tw0.tween_property(_model, "scale", _model.scale * Vector3(1.0, 0.65, 1.0), 0.16)
		return
	if _lid_pivot == null:
		var body := MeshInstance3D.new()
		body.name = "OpenedBody"
		body.mesh = split["body"]
		body.transform = src.transform
		_lid_pivot = Node3D.new()
		_lid_pivot.name = "LidHinge"
		_lid_pivot.position = src.transform * Vector3(0.0, split["seam"], split["hinge_z"])
		var lid := MeshInstance3D.new()
		lid.name = "OpenedLid"
		lid.mesh = split["lid"]
		lid.transform = Transform3D(src.transform.basis, src.transform.origin - _lid_pivot.position)
		for mi in [body, lid]:
			mi.visibility_range_end = src.visibility_range_end
			mi.visibility_range_end_margin = src.visibility_range_end_margin
			mi.cast_shadow = src.cast_shadow
		_lid_pivot.add_child(lid)
		_model.add_child(body)
		_model.add_child(_lid_pivot)
		_open_parts = [body, _lid_pivot]
	src.visible = false
	for n in _open_parts:
		n.visible = true
	if animate:
		_lid_pivot.rotation_degrees.x = 0.0
		var tw := create_tween()
		tw.tween_property(_lid_pivot, "rotation_degrees:x", LID_OPEN_DEG, 0.45).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	else:
		_lid_pivot.rotation_degrees.x = LID_OPEN_DEG


func _close_lid() -> void:
	for n in _open_parts:
		if is_instance_valid(n):
			n.visible = false
	if _model != null:
		for c in _model.get_children():
			if c is MeshInstance3D and not _open_parts.has(c):
				c.visible = true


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
	_close_lid()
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
