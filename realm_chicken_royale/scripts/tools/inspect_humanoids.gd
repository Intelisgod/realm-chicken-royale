extends SceneTree

func _init() -> void:
	var paths := [
		"res://assets/models/heroes_female/Medieval.glb",
		"res://assets/models/heroes_female/Witch.glb",
		"res://assets/models/heroes_female/Punk.glb",
		"res://assets/models/heroes_female/Adventurer.glb",
		"res://assets/models/heroes_female/Formal.glb",
		"res://assets/models/heroes_female/Soldier.glb",
		"res://assets/models/heroes_female/SciFi.glb",
		"res://assets/models/heroes_male/King.glb",
		"res://assets/models/heroes_male/Adventurer.glb",
		"res://assets/models/heroes_male/Punk.glb",
		"res://assets/models/heroes_male/Suit.glb",
		"res://assets/models/heroes_male/Swat.glb",
		"res://assets/models/heroes_male/KnightCharacter.glb"
	]
	for p in paths:
		if not ResourceLoader.exists(p):
			print("MISSING: ", p)
			continue
		var ps: PackedScene = load(p)
		if ps == null:
			print("FAILED: ", p)
			continue
		var inst := ps.instantiate()
		var anims := PackedStringArray()
		var mats := PackedStringArray()
		var bones := PackedStringArray()
		var aabb := _inspect(inst, Transform3D.IDENTITY, anims, mats, bones)
		print("=== ", p.get_slice("/", 4), "/", p.get_file(), " ===")
		print("  AABB pos=", aabb.position, " size=", aabb.size)
		print("  Anims (", anims.size(), "): ", ", ".join(anims))
		print("  Bones (", bones.size(), "): ", ", ".join(bones))
		print("  Mats: ", ", ".join(mats))
		inst.free()
	quit(0)


func _inspect(node: Node, xform: Transform3D, anims: PackedStringArray, mats: PackedStringArray, bones: PackedStringArray) -> AABB:
	var cur := xform
	if node is Node3D:
		cur = xform * (node as Node3D).transform
	var total := AABB()
	var has := false

	if node is AnimationPlayer:
		for an in (node as AnimationPlayer).get_animation_list():
			anims.append(an)

	if node is Skeleton3D:
		var sk := node as Skeleton3D
		for i in range(sk.get_bone_count()):
			var bn := sk.get_bone_name(i)
			if "hand" in bn.to_lower() or "head" in bn.to_lower() or "chest" in bn.to_lower() or "torso" in bn.to_lower() or "neck" in bn.to_lower() or "shoulder" in bn.to_lower() or "spine" in bn.to_lower():
				var org := cur * sk.get_bone_global_rest(i).origin
				bones.append("%s@%.2f,%.2f,%.2f" % [bn, org.x, org.y, org.z])

	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			total = cur * mi.mesh.get_aabb()
			has = true
			for si in range(mi.mesh.get_surface_count()):
				var mat := mi.mesh.surface_get_material(si)
				if mat != null:
					var mname := mat.resource_name if not mat.resource_name.is_empty() else ("Surf_%d" % si)
					if not (mname in mats):
						mats.append(mname)

	for ch in node.get_children():
		var ca := _inspect(ch, cur, anims, mats, bones)
		if ca.size != Vector3.ZERO:
			if not has:
				total = ca
				has = true
			else:
				total = total.merge(ca)
	return total
