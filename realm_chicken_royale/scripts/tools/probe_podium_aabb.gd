extends SceneTree
func _initialize() -> void:
	var pod: Node3D = (load("res://assets/models/custom/victory_podium_3d.glb") as PackedScene).instantiate()
	root.add_child(pod)
	for m in pod.find_children("*", "MeshInstance3D", true, false):
		var mi := m as MeshInstance3D
		var hist := {}
		for si in range(mi.mesh.get_surface_count()):
			var verts: PackedVector3Array = mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
			for v in verts:
				var w: Vector3 = mi.global_transform * v
				var r := Vector2(w.x, w.z).length()
				var rb := int(r / 0.2)
				hist[rb] = maxf(float(hist.get(rb, -9.0)), w.y)
		var keys := hist.keys(); keys.sort()
		for k in keys:
			print("POD r=%.1f-%.1f maxy=%.3f" % [k * 0.2, k * 0.2 + 0.2, hist[k]])
	quit(0)
