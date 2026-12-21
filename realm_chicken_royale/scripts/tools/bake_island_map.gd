extends SceneTree

const OUT_MAP_RES := "res://assets/ui/island_map_topdown.png"


func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	var cfg := root.get_node("GameConfig")
	var net := root.get_node("NetworkManager")
	cfg.time_of_day = "morning"
	cfg.match_pace = "standard"
	net.start_solo(0)

	var gw := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(6):
		await process_frame

	if gw.hud != null:
		gw.hud.visible = false
	if gw.storm_zone != null:
		gw.storm_zone.visible = false
	if gw.local_player != null:
		gw.local_player.visible = false
	if gw.world_builder != null:
		var clouds := gw.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D
		if clouds != null:
			clouds.visible = false
		var chests := gw.world_builder.get_node_or_null("LootChests") as Node3D
		if chests != null:
			chests.visible = false
		for lbl in gw.world_builder.find_children("*", "Label3D", true, false):
			if lbl is Node3D:
				(lbl as Node3D).visible = false
		if gw.world_builder._world_env_node != null and gw.world_builder._world_env_node.environment != null:
			gw.world_builder._world_env_node.environment.fog_density = 0.0
		if gw.world_builder._sun_light_node != null:
			gw.world_builder._sun_light_node.directional_shadow_max_distance = 720.0

	var subvp := SubViewport.new()
	subvp.name = "TopDownMapBakerVP"
	subvp.size = Vector2i(1536, 1536)
	subvp.msaa_3d = Viewport.MSAA_4X
	subvp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	subvp.world_3d = root.world_3d
	root.add_child(subvp)

	var cam := Camera3D.new()
	cam.name = "TopDownOrthoCam"
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = float(cfg.MAP_RADIUS) * 2.0
	cam.far = 2600.0
	subvp.add_child(cam)
	cam.make_current()
	cam.look_at_from_position(Vector3(0.0, 900.0, 0.0), Vector3.ZERO, Vector3(0.0, 0.0, -1.0))

	for _f in range(8):
		await process_frame

	var img := subvp.get_texture().get_image()
	var out_abs := ProjectSettings.globalize_path(OUT_MAP_RES)
	DirAccess.make_dir_recursive_absolute(out_abs.get_base_dir())
	img.save_png(out_abs)
	print("[MAP_BAKE] Saved ", out_abs, " size=", img.get_size())

	subvp.queue_free()
	gw.queue_free()
	await process_frame
	quit(0)
