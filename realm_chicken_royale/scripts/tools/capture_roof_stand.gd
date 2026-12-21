extends SceneTree
## Drops the local player (real physics) onto several building roofs and reports where they come to rest vs the
## visible roof surface; saves the gameplay-camera view.  Output: %TEMP%/rcr_captures/roof_stand/<tag>_<n>.png
## Env: RCR_RF_TAG

const TARGETS := ["GhibliWhisperAntiqueShop", "WitchHerbGreenhouse", "EnterableHeroBuilding_aaa_townhouse_2f", "EnterableHeroBuilding_grand_tavern_2f"]

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(300.0).timeout.connect(func(): printerr("RF watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_roofstand_tmp.cfg")
	cfg.match_mode = "solo"
	cfg.match_pace = "explore"
	cfg.time_of_day = "morning"
	cfg.sky_drop_entry_enabled = false
	net.start_solo(0)
	cfg.world_seed = 20261221
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(20):
		await process_frame
	var lp = gw.local_player
	var wb: Node3D = gw.world_builder
	if gw.hud != null and not bool(gw.hud.get("_photo_mode_hud")):
		gw.hud.toggle_photo_mode_hud()
	var out_dir := OS.get_temp_dir().path_join("rcr_captures/roof_stand")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var tag := OS.get_environment("RCR_RF_TAG")
	var space: PhysicsDirectSpaceState3D = wb.get_world_3d().direct_space_state
	var i := 0
	for nm in TARGETS:
		var holder: Node3D = null
		for c in wb.find_children(nm + "*", "", true, false):
			holder = c
			break
		if holder == null:
			print("RF %s not found" % nm)
			continue
		var ab := _mesh_aabb(holder)
		# a point on the roof slope: 30% in from the centre toward one side
		var p := ab.get_center() + Vector3(ab.size.x * 0.12, 0.0, ab.size.z * 0.12)
		# visible roof height there (temporary trimesh of the visuals on layer 20)
		var vis := StaticBody3D.new()
		vis.collision_layer = 1 << 19
		root.add_child(vis)
		for m in holder.find_children("*", "MeshInstance3D", true, false):
			if (m as MeshInstance3D).mesh != null:
				var cs := CollisionShape3D.new()
				cs.shape = (m as MeshInstance3D).mesh.create_trimesh_shape()
				cs.transform = (m as MeshInstance3D).global_transform
				vis.add_child(cs)
		await physics_frame
		var hv := space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, ab.end.y + 4, p.z), Vector3(p.x, ab.position.y - 1, p.z), 1 << 19))
		vis.queue_free()
		var roof_y: float = (hv["position"] as Vector3).y if not hv.is_empty() else -1.0
		lp.velocity = Vector3.ZERO
		lp.global_position = Vector3(p.x, ab.end.y + 2.5, p.z)
		for _f in range(150):
			await physics_frame
		var feet_y: float = lp.global_position.y
		print("RF %s roof_y=%.2f feet_y=%.2f diff=%.2f on_floor=%s" % [nm, roof_y, feet_y, feet_y - roof_y, str(lp.is_on_floor())])
		var img: Image = root.get_texture().get_image()
		if img != null:
			img.save_png(out_dir.path_join("%s_%d_%s.png" % [tag, i, nm]))
		i += 1
	print("RF_DONE")
	quit(0)


func _mesh_aabb(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	for m in n.find_children("*", "MeshInstance3D", true, false):
		if (m as MeshInstance3D).mesh == null:
			continue
		var a: AABB = (m as MeshInstance3D).global_transform * (m as MeshInstance3D).get_aabb()
		out = a if first else out.merge(a)
		first = false
	return out
