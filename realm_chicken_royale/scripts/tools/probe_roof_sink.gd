extends SceneTree
## Roof sink audit: for every building-sized GLB in the world, raycasts a grid over its footprint against
## (a) the real collision (layer 1) and (b) a temporary trimesh of the visible mesh (layer 20). A point where the
## visible roof is > 0.45 m above the standable collision = the player would stand sunk inside the roof.
## Prints per-building worst sink + totals.   Env: RCR_RS_TAG

func _initialize() -> void:
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(400.0).timeout.connect(func(): printerr("RS watchdog"); quit(2))
	var cfg: Node = root.get_node("GameConfig")
	var net: Node = root.get_node("NetworkManager")
	cfg.set_settings_path("user://settings_roof_tmp.cfg")
	cfg.match_mode = "solo"
	cfg.match_pace = "explore"
	cfg.sky_drop_entry_enabled = false
	net.start_solo(0)
	cfg.world_seed = 20261221
	var gw: Node = (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	root.add_child(gw)
	for _f in range(20):
		await process_frame
	var wb: Node3D = gw.world_builder
	# collect building-like scene instances
	var cands: Array = []
	var stk: Array = [wb]
	while not stk.is_empty():
		var n: Node = stk.pop_back()
		if n is Node3D and n != wb and String(n.scene_file_path).ends_with(".glb"):
			var ab := _world_aabb(n as Node3D)
			if ab.size.y >= 3.5 and ab.size.x >= 3.0 and ab.size.z >= 3.0 and ab.size.x < 40.0 and ab.size.z < 40.0:
				cands.append([n, ab])
				continue
		stk.append_array(n.get_children())
	var space: PhysicsDirectSpaceState3D = (wb as Node3D).get_world_3d().direct_space_state
	var bad_total := 0
	var pts_total := 0
	var bad_bld := 0
	var per_path := {}
	for c in cands:
		var n: Node3D = c[0]
		var ab: AABB = c[1]
		# temporary visual collider
		var vis_sb := StaticBody3D.new()
		vis_sb.collision_layer = 1 << 19
		vis_sb.collision_mask = 0
		root.add_child(vis_sb)
		var ms: Array = [n]
		while not ms.is_empty():
			var m: Node = ms.pop_back()
			if m is MeshInstance3D and (m as MeshInstance3D).mesh != null and (m as MeshInstance3D).is_visible_in_tree():
				var cs := CollisionShape3D.new()
				cs.shape = (m as MeshInstance3D).mesh.create_trimesh_shape()
				cs.transform = (m as MeshInstance3D).global_transform
				vis_sb.add_child(cs)
			ms.append_array(m.get_children())
		await physics_frame
		var worst := 0.0
		var bad := 0
		var n_pts := 0
		var steps := 9
		for ix in steps:
			for iz in steps:
				var px := ab.position.x + ab.size.x * (0.08 + 0.84 * float(ix) / float(steps - 1))
				var pz := ab.position.z + ab.size.z * (0.08 + 0.84 * float(iz) / float(steps - 1))
				var from := Vector3(px, ab.end.y + 3.0, pz)
				var to := Vector3(px, ab.position.y - 1.0, pz)
				var qv := PhysicsRayQueryParameters3D.create(from, to, 1 << 19)
				var hv := space.intersect_ray(qv)
				if hv.is_empty():
					continue
				var vy: float = (hv["position"] as Vector3).y
				if vy < ab.position.y + 2.5:
					continue  # not roof (yard, porch floor)
				var qp := PhysicsRayQueryParameters3D.create(from, to, 1)
				var hp := space.intersect_ray(qp)
				var py: float = (hp["position"] as Vector3).y if not hp.is_empty() else ab.position.y
				n_pts += 1
				var sink := vy - py
				if sink > 0.45:
					bad += 1
					worst = maxf(worst, sink)
		vis_sb.queue_free()
		pts_total += n_pts
		bad_total += bad
		var key := String(n.scene_file_path).get_file()
		if bad > 0:
			bad_bld += 1
		var e: Array = per_path.get(key, [0, 0, 0.0, 0])
		per_path[key] = [e[0] + 1, e[1] + (1 if bad > 0 else 0), maxf(e[2], worst), e[3] + bad]
	var keys := per_path.keys()
	keys.sort()
	for k in keys:
		var e: Array = per_path[k]
		print("RS %-48s n=%d sunk_bld=%d worst=%.2fm bad_pts=%d" % [k, e[0], e[1], e[2], e[3]])
	print("RS_TOTAL [%s] post_caps=%d buildings=%d with_sink=%d roof_pts=%d sunk_pts=%d" % [OS.get_environment("RCR_RS_TAG"), int(wb.get("roof_cap_count")), cands.size(), bad_bld, pts_total, bad_total])
	quit(0)


func _world_aabb(n: Node3D) -> AABB:
	var out := AABB()
	var first := true
	var st: Array = [n]
	while not st.is_empty():
		var m: Node = st.pop_back()
		if m is MeshInstance3D and (m as MeshInstance3D).mesh != null:
			var a: AABB = (m as MeshInstance3D).global_transform * (m as MeshInstance3D).get_aabb()
			out = a if first else out.merge(a)
			first = false
		st.append_array(m.get_children())
	return out
