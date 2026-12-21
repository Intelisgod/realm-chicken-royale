extends SceneTree
## (back-acc mode: RCR_HA_SET=backacc, RCR_HA_ACC=<acc ids>, RCR_HA_OUTFITS=g:outfit,...)
## Hair audit: renders every outfit's built-in hair (female + male) and every standalone
## HERO_HAIRSTYLES entry (on royal_heroine / royal_hero) from front-3/4 and back-3/4,
## in a uniform hair colour so shapes are comparable.
## Output: %TEMP%/rcr_captures/hair_audit/<set>_<n>.png  (each tile is labelled in the log)
## Env: RCR_HA_SET=outfits|styles|all (default all); RCR_HA_OUTFITS=id1,id2 limits the outfit set

const TILE := Vector2i(260, 260)
const COLS := 6   # 3 characters x 2 views per row


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(580.0).timeout.connect(func(): printerr("HAIR_AUDIT watchdog timeout"); quit(2))
	var skin_applier: GDScript = load("res://scripts/entities/skin_applier.gd") as GDScript
	var cfg: Node = root.get_node("GameConfig")
	var out_dir: String = OS.get_temp_dir().path_join("rcr_captures/hair_audit")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var which := OS.get_environment("RCR_HA_SET")
	if which.is_empty():
		which = "all"

	var jobs: Array = []   # {label, g, outfit, hair}
	if which in ["all", "outfits"]:
		for g in ["female", "male"]:
			for e in cfg.OUTFITS[g]:
				var oid := String(e["id"])
				if oid == "class_default":
					continue
				var only := OS.get_environment("RCR_HA_OUTFITS")
				if not only.is_empty() and not (oid in only.split(",")):
					continue
				jobs.append({"label": "%s:%s" % [g.substr(0, 1), oid], "g": g, "outfit": oid, "hair": "outfit_default", "set": "outfits"})
	if which == "backacc":
		for acc in OS.get_environment("RCR_HA_ACC").split(","):
			for go in OS.get_environment("RCR_HA_OUTFITS").split(","):
				var gp: PackedStringArray = go.split(":")
				var gg := "female" if gp[0] == "f" else "male"
				var clips := OS.get_environment("RCR_HA_CLIPS")
				for cl in (clips.split(",") if not clips.is_empty() else PackedStringArray(["Idle"])):
					var cp: PackedStringArray = cl.split("@")
					jobs.append({"label": "%s/%s/%s" % [acc, go, cl], "g": gg, "outfit": gp[1], "hair": (gp[2] if gp.size() > 2 else "outfit_default"), "set": "backacc", "acc": acc, "clip": cp[0], "t": float(cp[1]) if cp.size() > 1 else 0.0})
	if which in ["all", "styles"]:
		for e in cfg.HERO_HAIRSTYLES:
			var hid := String(e["id"])
			if hid == "outfit_default":
				continue
			jobs.append({"label": "f:" + hid, "g": "female", "outfit": "royal_heroine", "hair": hid, "set": "styles"})
			jobs.append({"label": "m:" + hid, "g": "male", "outfit": "royal_hero", "hair": hid, "set": "styles"})

	var vp := SubViewport.new()
	vp.size = TILE
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X
	root.add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.86, 0.89, 0.87)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.3
	sun.rotation_degrees = Vector3(-35, 25, 0)
	vp.add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 30.0
	vp.add_child(cam)

	var per_sheet := 15   # 5 rows x 3 characters
	var sheet_i := 0
	var set_prev := ""
	var idx := 0
	while idx < jobs.size():
		var chunk: Array = []
		var set_name: String = jobs[idx]["set"]
		while idx < jobs.size() and chunk.size() < per_sheet and jobs[idx]["set"] == set_name:
			chunk.append(jobs[idx])
			idx += 1
		if set_name != set_prev:
			sheet_i = 0
			set_prev = set_name
		var rows := int(ceil(chunk.size() / 3.0))
		var sheet := Image.create(TILE.x * COLS, TILE.y * rows, false, Image.FORMAT_RGBA8)
		sheet.fill(Color(0.1, 0.1, 0.1))
		var labels: Array = []
		for k in range(chunk.size()):
			var j: Dictionary = chunk[k]
			labels.append(j["label"])
			var built: Dictionary = skin_applier.build_dressed_hero(String(j["g"]), "hunter", String(j["outfit"]), "royal_azure", false, String(j.get("acc", "none")), "none", String(j["hair"]), "sky_cerulean")
			var hero: Node3D = built["node"]
			if hero == null:
				continue
			vp.add_child(hero)
			var ap: AnimationPlayer = built["anim"]
			if ap != null:
				var want := String(j.get("clip", "Idle"))
				for clip in [want, "Idle", "HumanArmature|Idle"]:
					if ap.has_animation(clip):
						ap.play(clip)
						ap.seek(float(j.get("t", 0.0)), true)
						break
			await process_frame
			await process_frame
			var head_y := 1.36
			var sk := hero.find_child("*", true, false)
			for n in hero.find_children("*", "Skeleton3D", true, false):
				var s3 := n as Skeleton3D
				var bi := s3.find_bone("head")
				if bi >= 0:
					head_y = (s3.global_transform * s3.get_bone_global_pose(bi)).origin.y + 0.12
				break
			var tgt := Vector3(0.0, head_y - 0.06, 0.0)
			if j.has("acc"):
				tgt = Vector3(0.0, head_y - 0.55, 0.0)
			for view in range(2):
				var dir := Vector3(0.5, 0.12, 1.0).normalized() if view == 0 else Vector3(-0.55, 0.25, -1.0).normalized()
				if j.has("acc"):
					dir = Vector3(-1.0, 0.1, -0.15).normalized() if view == 0 else Vector3(0.4, 0.2, -1.0).normalized()
				cam.look_at_from_position(tgt + dir * (3.4 if j.has("acc") else 2.1), tgt, Vector3.UP)
				await process_frame
				await process_frame
				var img := vp.get_texture().get_image()
				img.convert(Image.FORMAT_RGBA8)
				var col := (k % 3) * 2 + view
				var row := k / 3
				sheet.blit_rect(img, Rect2i(Vector2i.ZERO, TILE), Vector2i(col * TILE.x, row * TILE.y))
			hero.queue_free()
			await process_frame
		var path := out_dir.path_join("%s_%d.png" % [set_name, sheet_i])
		sheet.save_png(path)
		print("[HAIR_AUDIT] %s labels=%s" % [path, str(labels)])
		sheet_i += 1
	print("HAIR_AUDIT_DONE")
	quit(0)
