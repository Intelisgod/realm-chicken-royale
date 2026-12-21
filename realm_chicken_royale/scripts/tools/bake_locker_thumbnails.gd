extends SceneTree

const OUT_REL := "res://assets/ui/locker_thumbs"

var _cfg: Node = null
var _skin_applier: GDScript = null
var _vp: SubViewport = null
var _cam: Camera3D = null
var _stage: Node3D = null
var _out_abs: String = ""


func _initialize() -> void:
	_out_abs = ProjectSettings.globalize_path(OUT_REL)
	DirAccess.make_dir_recursive_absolute(_out_abs)
	call_deferred("_run")


func _run() -> void:
	await process_frame
	_cfg = root.get_node_or_null("GameConfig")
	if _cfg == null:
		printerr("[BAKE_THUMBS] GameConfig autoload missing!")
		quit(1)
		return
	_skin_applier = load("res://scripts/entities/skin_applier.gd") as GDScript
	_setup_studio()
	await process_frame

	var baked := 0
	var only_missing: bool = (OS.get_environment("RCR_BAKE_MISSING_ONLY") == "1")

	# 1. Female Outfits (crisp full-body 3/4 portrait with clean boot & head margin)
	for entry in _cfg.OUTFITS["female"]:
		var oid := String(entry["id"])
		var fname := "outfit_f_%s.png" % oid
		if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
			continue
		var built: Dictionary = _skin_applier.build_dressed_hero("female", "warrior", oid, "royal_azure", false, "none", "none")
		var hnode := built.get("node", null) as Node3D
		if hnode != null:
			hnode.rotation_degrees = Vector3(0.0, 18.0, 0.0)
			_stage.add_child(hnode)
			_play_clip(hnode, ["Idle", "HumanArmature|Idle"], 0.12)
			_cam.fov = 33.0
			_cam.look_at_from_position(Vector3(0.0, 1.04, 3.24), Vector3(0.0, 0.88, 0.0), Vector3.UP)
			await _save_thumb(fname)
			baked += 1

	# 2. Male Outfits (crisp full-body 3/4 portrait)
	for entry in _cfg.OUTFITS["male"]:
		var oid := String(entry["id"])
		var fname := "outfit_m_%s.png" % oid
		if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
			continue
		var built: Dictionary = _skin_applier.build_dressed_hero("male", "warrior", oid, "royal_azure", false, "none", "none")
		var hnode := built.get("node", null) as Node3D
		if hnode != null:
			hnode.rotation_degrees = Vector3(0.0, 18.0, 0.0)
			_stage.add_child(hnode)
			_play_clip(hnode, ["Idle", "HumanArmature|Idle"], 0.12)
			_cam.fov = 33.0
			_cam.look_at_from_position(Vector3(0.0, 1.04, 3.24), Vector3(0.0, 0.88, 0.0), Vector3.UP)
			await _save_thumb(fname)
			baked += 1

	# 2b. Standalone Hero Hairstyles (crisp head/bust portrait showing full hairstyle & ribbons!)
	for entry in _cfg.HERO_HAIRSTYLES:
		var hid: String = String(entry["id"])
		if hid == "outfit_default":
			continue
		var fname := "hero_hair_%s.png" % hid
		if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
			continue
		var style_tag: String = String(entry.get("style_tag", "cute"))
		var hair_gender: String = "female" if style_tag == "cute" else "male"
		var built: Dictionary = _skin_applier.build_dressed_hero(hair_gender, "warrior", "class_default", "royal_azure", false, "none", "none", hid, "outfit_default")
		var hnode := built.get("node", null) as Node3D
		if hnode != null:
			hnode.rotation_degrees = Vector3(0.0, 18.0, 0.0)
			_stage.add_child(hnode)
			_play_clip(hnode, ["Idle", "HumanArmature|Idle"], 0.12)
			_cam.fov = 28.0
			_cam.look_at_from_position(Vector3(0.0, 1.38, 1.66), Vector3(0.0, 1.32, 0.0), Vector3.UP)
			await _save_thumb(fname)
			baked += 1

	# 3. Back Accessories (wings & packs tightly auto-framed to fill ~74% of square card)
	for entry in _cfg.BACK_ACCESSORIES:
		var aid := String(entry["id"])
		if aid == "none":
			continue
		var fname := "back_%s.png" % aid
		if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
			continue
		var mpath := String(entry.get("model", ""))
		if mpath.is_empty() or not ResourceLoader.exists(mpath):
			continue
		var ps := load(mpath) as PackedScene
		if ps == null:
			continue
		var anode := ps.instantiate() as Node3D
		var holder := Node3D.new()
		holder.add_child(anode)
		_stage.add_child(holder)
		await process_frame
		var thumb_rot := Vector3(8.0, -24.0, 0.0) if String(entry.get("slot", "")) == "forearm_l" else Vector3(-10.0, 156.0, 0.0)
		_frame_aabb_center(holder, thumb_rot, 0.94, 34.0)
		await _save_thumb(fname)
		baked += 1

	# 4. Hero Headgear (crowns, masks, flight caps tightly auto-framed!)
	for entry in _cfg.HERO_HEADGEAR:
		var hid := String(entry["id"])
		if hid == "none":
			continue
		var fname := "head_%s.png" % hid
		if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
			continue
		var mpath := String(entry.get("model", ""))
		if mpath.is_empty() or not ResourceLoader.exists(mpath):
			continue
		var ps := load(mpath) as PackedScene
		if ps == null:
			continue
		var hnode := ps.instantiate() as Node3D
		var holder := Node3D.new()
		holder.add_child(hnode)
		_stage.add_child(holder)
		await process_frame
		_frame_aabb_center(holder, Vector3(14.0, -24.0, 0.0), 0.92, 33.0)
		await _save_thumb(fname)
		baked += 1

	# 5. Chicken Hats (full adorable Blue Royal Chicken + hat with generous top headroom!)
	var chick_ps: PackedScene = load("res://assets/models/custom/chicken_royal.glb")
	if chick_ps != null:
		for entry in _cfg.CHICKEN_HATS:
			var cid := String(entry["id"])
			if cid == "none":
				continue
			var fname := "chick_hat_%s.png" % cid
			if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
				continue
			var cnode := chick_ps.instantiate() as Node3D
			cnode.rotation_degrees = Vector3(0.0, -16.0, 0.0)
			_skin_applier.apply_chicken_style(cnode, "blue_royal", cid)
			_stage.add_child(cnode)
			_play_clip(cnode, ["Idle"], 0.14)
			_cam.fov = 34.0
			_cam.look_at_from_position(Vector3(0.04, 0.96, 2.74), Vector3(0.02, 0.66, 0.0), Vector3.UP)
			await _save_thumb(fname)
			baked += 1

		# 5b. Chicken Outfits (Festive & Chiikawa cozy suits framed front-3/4 with clean headroom!)
		for entry in _cfg.CHICKEN_OUTFITS:
			var coid := String(entry["id"])
			if coid == "none":
				continue
			var fname := "chick_outfit_%s.png" % coid
			if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
				continue
			var onode := chick_ps.instantiate() as Node3D
			onode.rotation_degrees = Vector3(0.0, -16.0, 0.0)
			_skin_applier.apply_chicken_style(onode, "blue_royal", "none", coid)
			_stage.add_child(onode)
			_play_clip(onode, ["Idle"], 0.14)
			_cam.fov = 34.0
			_cam.look_at_from_position(Vector3(0.05, 1.02, 2.98), Vector3(0.02, 0.72, 0.0), Vector3.UP)
			await _save_thumb(fname)
			baked += 1

	# 6. Mount Skins (full dwarf pony auto-framed via AABB so zero wing/horn/hoof crop!)
	for mid_raw in _cfg.MOUNT_SKINS.keys():
		var mid := String(mid_raw)
		var fname := "mount_%s.png" % mid
		if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
			continue
		var mdef: Dictionary = _cfg.MOUNT_SKINS[mid]
		var mpath := String(mdef.get("horse_model", "res://assets/models/mounts/Horse.glb"))
		if not ResourceLoader.exists(mpath):
			continue
		var mps := load(mpath) as PackedScene
		if mps == null:
			continue
		var mnode := mps.instantiate() as Node3D
		mnode.scale = Vector3.ONE * 0.44
		_skin_applier.equip_warhorse_armor(mnode, "royal_azure", mid, String(mdef.get("default_hair", "mushroom_braid")))
		var holder := Node3D.new()
		holder.add_child(mnode)
		_stage.add_child(holder)
		_play_clip(mnode, ["AnimalArmature|Idle"], 0.12)
		await process_frame
		_frame_aabb_center(holder, Vector3(0.0, -48.0, 0.0), 0.96, 34.0)
		await _save_thumb(fname)
		baked += 1

	# 7. Mount Hairstyles (dwarf pony head & bangs close-up anchored to actual visual AABB top-front!)
	var mh_ps := load("res://assets/models/mounts/Horse_White.glb") as PackedScene
	if mh_ps != null:
		for entry in _cfg.MOUNT_HAIRSTYLES:
			var mhid := String(entry["id"])
			var fname := "mount_hair_%s.png" % mhid
			if only_missing and FileAccess.file_exists(_out_abs.path_join(fname)):
				continue
			var use_ps := mh_ps
			var use_mskin := "sakura_steed"
			if mhid == "carnival_feather_bob" and ResourceLoader.exists("res://assets/models/mounts/Horse.glb"):
				use_ps = load("res://assets/models/mounts/Horse.glb") as PackedScene
				use_mskin = "royal_chestnut"
			var mnode := use_ps.instantiate() as Node3D
			mnode.scale = Vector3.ONE * 0.44
			mnode.rotation_degrees = Vector3(0.0, -32.0, 0.0)
			_skin_applier.equip_warhorse_armor(mnode, "sakura_empress", use_mskin, mhid)
			_stage.add_child(mnode)
			_play_clip(mnode, ["AnimalArmature|Idle"], 0.10)
			await process_frame
			var box := _compute_visual_aabb(mnode)
			# Focus cleanly on head/mane upper-front quadrant of the dwarf pony bounding box
			var head_target := box.get_center() + Vector3(-box.size.x * 0.20, box.size.y * 0.18, box.size.z * 0.24)
			var cam_dist := maxf(1.45, box.size.y * 1.18)
			_cam.fov = 33.0
			_cam.look_at_from_position(head_target + Vector3(-cam_dist * 0.34, cam_dist * 0.20, cam_dist * 0.92), head_target, Vector3.UP)
			await _save_thumb(fname)
			baked += 1

	print("[BAKE_THUMBS] Successfully baked %d 3D Locker thumbnails to %s" % [baked, _out_abs])
	quit(0)


func _setup_studio() -> void:
	_vp = SubViewport.new()
	_vp.size = Vector2i(160, 160)
	_vp.own_world_3d = true
	_vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_vp.msaa_3d = Viewport.MSAA_4X
	root.add_child(_vp)

	# Rich Storybook Soft-Sage Studio Sky — balanced contrast so whites, gold & silver shine crisply!
	var env := Environment.new()
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.38, 0.62, 0.84)
	smat.sky_horizon_color = Color(0.84, 0.86, 0.78)
	smat.ground_bottom_color = Color(0.56, 0.65, 0.50)
	smat.ground_horizon_color = Color(0.80, 0.82, 0.72)
	sky.sky_material = smat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_color = Color(0.96, 0.94, 0.88)
	env.ambient_light_energy = 0.48
	env.glow_enabled = true
	env.glow_intensity = 0.24
	env.glow_hdr_threshold = 1.5
	var we := WorldEnvironment.new()
	we.environment = env
	_vp.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.12
	sun.light_color = Color(1.0, 0.95, 0.86)
	sun.rotation_degrees = Vector3(-32.0, 34.0, 0.0)
	_vp.add_child(sun)

	var fill := DirectionalLight3D.new()
	fill.light_energy = 0.52
	fill.light_color = Color(0.76, 0.88, 1.0)
	fill.rotation_degrees = Vector3(-20.0, -54.0, 0.0)
	_vp.add_child(fill)

	var rim := DirectionalLight3D.new()
	rim.light_energy = 0.48
	rim.light_color = Color(1.0, 0.88, 0.68)
	rim.rotation_degrees = Vector3(-18.0, -148.0, 0.0)
	_vp.add_child(rim)

	_cam = Camera3D.new()
	_cam.fov = 34.0
	_vp.add_child(_cam)

	_stage = Node3D.new()
	_vp.add_child(_stage)


func _frame_aabb_center(holder: Node3D, rot_deg: Vector3, pad: float, fov_deg: float) -> void:
	holder.rotation_degrees = rot_deg
	var aabb := _compute_visual_aabb(holder)
	if aabb.size.length_squared() < 0.0001:
		aabb = AABB(Vector3(-0.3, -0.3, -0.3), Vector3(0.6, 0.6, 0.6))
	var center := aabb.get_center()
	var radius := maxf(0.18, aabb.size.length() * 0.5)
	var dist := (radius / sin(deg_to_rad(fov_deg * 0.5))) * pad
	_cam.fov = fov_deg
	_cam.look_at_from_position(center + Vector3(0.0, radius * 0.14, dist), center, Vector3.UP)


func _compute_visual_aabb(node: Node) -> AABB:
	var has_box := false
	var combined := AABB()
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.visible and mi.mesh != null:
			var local_b := mi.get_aabb()
			var gx := mi.global_transform
			for ci in range(8):
				var pt := gx * local_b.get_endpoint(ci)
				if not has_box:
					combined = AABB(pt, Vector3.ZERO)
					has_box = true
				else:
					combined = combined.expand(pt)
	for ch in node.get_children():
		var sub := _compute_visual_aabb(ch)
		if sub.size.length_squared() > 0.0 or (ch is MeshInstance3D and (ch as MeshInstance3D).mesh != null):
			if not has_box:
				combined = sub
				has_box = true
			else:
				combined = combined.merge(sub)
	return combined


func _play_clip(node: Node, names: Array, adv: float) -> void:
	var ap := _skin_applier._find_anim_player(node) as AnimationPlayer
	if ap == null:
		return
	for nm in names:
		if ap.has_animation(String(nm)):
			ap.play(String(nm))
			ap.advance(adv)
			return


func _save_thumb(filename: String) -> void:
	await process_frame
	await process_frame
	_vp.get_texture().get_image().save_png(_out_abs.path_join(filename))
	for ch in _stage.get_children():
		_skin_applier._retain_node_materials(ch)
		_stage.remove_child(ch)
		ch.queue_free()
	await process_frame
