extends SceneTree
## Renders the match-result victory podium (same layout as hud_match_result_controller.populate_victory_podium)
## at the result card's tall podium aspect, with the camera set up exactly like the controller does.
## Output: %TEMP%/rcr_captures/podium_framing_<tag>.png   Env: RCR_PF_TAG

const SIZES := [Vector2i(268, 560), Vector2i(400, 880), Vector2i(330, 560)]


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(120.0).timeout.connect(func(): printerr("PODIUM_FRAMING watchdog"); quit(2))
	var ctl: GDScript = load("res://scripts/ui/hud_match_result_controller.gd")
	var sa: GDScript = load("res://scripts/entities/skin_applier.gd")
	var out_dir := OS.get_temp_dir().path_join("rcr_captures")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var tag := OS.get_environment("RCR_PF_TAG")
	var tiles: Array[Image] = []
	for sz in SIZES:
		for cls in ["warrior", "mage"]:
			var vp := SubViewport.new()
			vp.size = sz
			vp.own_world_3d = true
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			root.add_child(vp)
			var env := Environment.new()
			env.background_mode = Environment.BG_COLOR
			env.background_color = Color(0.85, 0.88, 0.80)
			env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
			env.ambient_light_color = Color(1, 1, 1)
			env.ambient_light_energy = 0.7
			var we := WorldEnvironment.new()
			we.environment = env
			vp.add_child(we)
			var sun := DirectionalLight3D.new()
			sun.rotation_degrees = Vector3(-34, 28, 0)
			vp.add_child(sun)
			var cam := Camera3D.new()
			vp.add_child(cam)
			if OS.has_environment("RCR_PF_OLD"):
				cam.fov = 40.0
				cam.look_at_from_position(Vector3(0.06, 1.70, 4.75), Vector3(0.06, 0.92, 0.0), Vector3.UP)
			else:
				ctl.setup_podium_camera(cam)
			var piv := Node3D.new()
			piv.position = Vector3(0.0, 0.16, 0.0)
			vp.add_child(piv)
			var pod: Node3D = (load("res://assets/models/custom/victory_podium_3d.glb") as PackedScene).instantiate()
			pod.scale = Vector3.ONE * 0.85
			piv.add_child(pod)
			var b: Dictionary = sa.build_dressed_hero("female", cls, "royal_heroine", "royal_azure", true, "none", "elven_crown")
			var hero: Node3D = b["node"]
			hero.position = Vector3(ctl.PODIUM_HERO_X, ctl.PODIUM_TOP_Y + (0.14 if cls == "mage" else 0.0), 0.02)
			hero.rotation_degrees = Vector3(0, 14.0 if cls == "warrior" else 6.0, 0)
			piv.add_child(hero)
			var ap: AnimationPlayer = b["anim"]
			if ap != null:
				var clip := "Emote_Cheer" if cls == "warrior" else "Emote_Wave"
				if ap.has_animation(clip):
					ap.play(clip)
					ap.seek(0.6, true)
			var ch: Node3D = (load("res://assets/models/custom/chicken_royal.glb") as PackedScene).instantiate()
			ch.position = Vector3(ctl.PODIUM_CHICKEN_X, ctl.PODIUM_TOP_Y, 0.30)
			ch.scale = Vector3.ONE * 0.85
			ch.rotation_degrees = Vector3(0, -18, 0)
			piv.add_child(ch)
			for _f in range(6):
				await process_frame
			var img := vp.get_texture().get_image()
			img.convert(Image.FORMAT_RGBA8)
			img.resize(int(sz.x * 560.0 / sz.y), 560)
			tiles.append(img)
			vp.queue_free()
			await process_frame
	var w := 0
	for t in tiles:
		w += t.get_width() + 8
	var sheet := Image.create(w, 560, false, Image.FORMAT_RGBA8)
	sheet.fill(Color(0.1, 0.1, 0.1))
	var x := 0
	for t in tiles:
		sheet.blit_rect(t, Rect2i(Vector2i.ZERO, t.get_size()), Vector2i(x, 0))
		x += t.get_width() + 8
	var p := out_dir.path_join("podium_framing_%s.png" % tag)
	sheet.save_png(p)
	print("PODIUM_FRAMING ", p)
	quit(0)
