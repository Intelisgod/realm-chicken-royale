extends SceneTree
## Renders closed vs opened loot chests (all 4 models) side by side. Output %TEMP%/rcr_captures/chest_lid_<tag>.png
func _initialize() -> void:
	call_deferred("_run")

func _run() -> void:
	await process_frame
	create_timer(60.0).timeout.connect(func(): printerr("CL watchdog"); quit(2))
	var LC: GDScript = load("res://scripts/world/loot_chest.gd")
	var w := Node3D.new()
	root.add_child(w)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.55, 0.72, 0.85)
	env.environment.ambient_light_color = Color(0.8, 0.8, 0.8)
	env.environment.ambient_light_energy = 0.6
	w.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, 30, 0)
	sun.shadow_enabled = true
	w.add_child(sun)
	var floor_mi := MeshInstance3D.new()
	var pm := PlaneMesh.new(); pm.size = Vector2(30, 30)
	floor_mi.mesh = pm
	var fm := StandardMaterial3D.new(); fm.albedo_color = Color(0.9, 0.45, 0.4)
	floor_mi.material_override = fm
	w.add_child(floor_mi)
	var kinds := [["regular", {}], ["gold", {"is_gold": true}], ["relic", {"is_secret_relic": true}], ["dragon", {"is_supply_drop": true}]]
	var x := -6.6
	var chests := []
	for k in kinds:
		for opened in [false, true]:
			var c: Node3D = LC.new()
			for prop in k[1]:
				c.set(prop, k[1][prop])
			c.position = Vector3(x, 0.72 if (k[0] == "relic" or k[0] == "dragon") else 0.0, 0.0)
			w.add_child(c)
			chests.append([c, opened])
			x += 1.9
	for _f in range(5):
		await process_frame
	for e in chests:
		if e[1]:
			e[0].mark_opened()
	await create_timer(1.0).timeout
	var cam := Camera3D.new()
	w.add_child(cam)
	var side := OS.get_environment("RCR_CL_SIDE") == "1"
	cam.fov = 38.0
	if side:
		cam.look_at_from_position(Vector3(9.5, 3.2, 6.5), Vector3(0.0, 0.9, 0.0), Vector3.UP)
	else:
		cam.look_at_from_position(Vector3(0.0, 4.2, 9.0), Vector3(0.0, 0.8, 0.0), Vector3.UP)
	cam.current = true
	for _f in range(8):
		await process_frame
	var out := OS.get_temp_dir().path_join("rcr_captures")
	DirAccess.make_dir_recursive_absolute(out)
	var p := out.path_join("chest_lid_%s.png" % (OS.get_environment("RCR_CL_TAG") if OS.has_environment("RCR_CL_TAG") else "x"))
	root.get_texture().get_image().save_png(p)
	print("CL_DONE " + p)
	quit(0)
