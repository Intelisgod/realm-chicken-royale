extends SceneTree

const ARTIFACT_SHOWCASE_DIR := "C:/Users/intel/.gemini/antigravity/brain/4a64dd5f-1241-4ba4-96d2-4caf085701eb/ghibli_showcase"

var _cfg: Node = null
var _net: Node = null


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ARTIFACT_SHOWCASE_DIR)
	call_deferred("_run")


func _spawn_clean_world(tod: String, fog_density: float) -> Dictionary:
	_cfg.time_of_day = tod
	_cfg.match_pace = "standard"
	_net.start_solo(0)
	var gw := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(6):
		await process_frame
	if gw.hud != null:
		gw.hud.visible = false
	if gw.storm_zone != null:
		gw.storm_zone.visible = false
	if gw.world_builder != null and gw.world_builder._world_env_node != null and gw.world_builder._world_env_node.environment != null:
		gw.world_builder._world_env_node.environment.fog_density = fog_density
	var cam := Camera3D.new()
	cam.name = "AerialOverviewCamera"
	cam.far = 2600.0
	gw.add_child(cam)
	cam.make_current()
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	return {"gw": gw, "cam": cam}


func _save_shot(filename: String) -> void:
	for _f in range(5):
		await process_frame
	var out_path := ARTIFACT_SHOWCASE_DIR.path_join(filename)
	root.get_texture().get_image().save_png(out_path)
	print("[AERIAL] Saved ", out_path)


func _run() -> void:
	await process_frame
	_cfg = root.get_node("GameConfig")
	_net = root.get_node("NetworkManager")

	# Shot 1 & 2: Morning Top-Down Orthographic & SW-to-NE Oblique Panorama
	var ctx1: Dictionary = await _spawn_clean_world("morning", 0.00010)
	var gw1: Node = ctx1["gw"]
	var cam1: Camera3D = ctx1["cam"]

	var clouds1: Node3D = gw1.world_builder.get_node_or_null("DriftingSkyClouds") as Node3D if gw1.world_builder != null else null
	if clouds1 != null:
		clouds1.visible = false
	cam1.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam1.size = 1040.0
	cam1.look_at_from_position(Vector3(0.0, 900.0, 0.0), Vector3.ZERO, Vector3(0.0, 0.0, -1.0))
	await _save_shot("45_map_overview_topdown.png")

	if clouds1 != null:
		clouds1.visible = true
	cam1.projection = Camera3D.PROJECTION_PERSPECTIVE
	cam1.fov = 54.0
	cam1.look_at_from_position(Vector3(-420.0, 320.0, 440.0), Vector3(0.0, 6.0, -10.0), Vector3.UP)
	await _save_shot("46_map_overview_oblique_morning.png")

	gw1.queue_free()
	await process_frame

	# Shot 3: Sunset SE-to-NW Oblique Panorama (Autumn Valley & Lagoon)
	var ctx2: Dictionary = await _spawn_clean_world("sunset", 0.00018)
	var gw2: Node = ctx2["gw"]
	var cam2: Camera3D = ctx2["cam"]
	cam2.projection = Camera3D.PROJECTION_PERSPECTIVE
	cam2.fov = 54.0
	cam2.look_at_from_position(Vector3(440.0, 275.0, 330.0), Vector3(-20.0, 8.0, -20.0), Vector3.UP)
	await _save_shot("47_map_overview_oblique_east_sunset.png")

	gw2.queue_free()
	_cfg.time_of_day = "morning"
	await process_frame
	print("[AERIAL] ALL 3 AERIAL OVERVIEW CAPTURES COMPLETE!")
	quit(0)
