extends SceneTree

func _init() -> void:
	var models := [
		"res://assets/models/characters/Knight.glb",
		"res://assets/models/characters/Mage.glb",
		"res://assets/models/characters/Rogue_Hooded.glb",
		"res://assets/models/characters/Barbarian.glb",
		"res://assets/models/mounts/Horse.glb",
		"res://assets/models/mounts/Horse_White.glb",
		"res://assets/models/custom/chicken_royal.glb",
		"res://assets/models/custom/forge_anvil_altar.glb",
		"res://assets/models/custom/weapon_axe.glb",
		"res://assets/models/custom/weapon_staff.glb",
		"res://assets/models/custom/weapon_sniper.glb",
		"res://assets/models/custom/weapon_bow.glb",
		"res://assets/models/custom/loot_orb.glb",
		"res://assets/models/custom/chicken_trophy.glb",
		"res://assets/models/props/chest.glb",
		"res://assets/models/props/chest_gold.glb",
		"res://assets/models/village/Blacksmith.glb",
		"res://assets/models/village/House_1.glb",
		"res://assets/models/village/Inn.glb",
		"res://assets/models/village/Mill.glb",
		"res://assets/models/village/Bell_Tower.glb",
		"res://assets/models/nature/CommonTree_1.glb"
	]

	for path in models:
		if not ResourceLoader.exists(path):
			print("MISSING: ", path)
			continue
		var ps: PackedScene = load(path)
		if ps == null:
			print("FAILED LOAD: ", path)
			continue
		var inst := ps.instantiate()
		var anims: PackedStringArray = PackedStringArray()
		var skeletons: PackedStringArray = PackedStringArray()
		var bones_sample: PackedStringArray = PackedStringArray()
		var aabb := _collect_info(inst, Transform3D.IDENTITY, anims, skeletons, bones_sample)
		print("=== ", path.get_file(), " ===")
		print("  AABB pos=", aabb.position, " size=", aabb.size)
		if anims.size() > 0:
			print("  Anims (", anims.size(), "): ", ", ".join(anims))
		if skeletons.size() > 0:
			print("  Skeletons: ", ", ".join(skeletons), " | Hand/Head/Root bones sample: ", ", ".join(bones_sample))
		inst.free()
	quit(0)


func _collect_info(node: Node, xform: Transform3D, anims: PackedStringArray, skeletons: PackedStringArray, bones_sample: PackedStringArray) -> AABB:
	var cur_xform := xform
	if node is Node3D:
		cur_xform = xform * (node as Node3D).transform

	var total_aabb := AABB()
	var has_aabb := false

	if node is AnimationPlayer:
		var ap := node as AnimationPlayer
		for an in ap.get_animation_list():
			anims.append(an)

	if node is Skeleton3D:
		var sk := node as Skeleton3D
		skeletons.append(sk.name)
		for i in range(sk.get_bone_count()):
			var bname := sk.get_bone_name(i)
			if "hand" in bname.to_lower() or "head" in bname.to_lower() or "root" in bname.to_lower() or "spine" in bname.to_lower() or "wing" in bname.to_lower():
				bones_sample.append(bname)

	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var ma := cur_xform * mi.mesh.get_aabb()
			total_aabb = ma
			has_aabb = true

	for ch in node.get_children():
		var child_aabb := _collect_info(ch, cur_xform, anims, skeletons, bones_sample)
		if child_aabb.size != Vector3.ZERO:
			if not has_aabb:
				total_aabb = child_aabb
				has_aabb = true
			else:
				total_aabb = total_aabb.merge(child_aabb)

	return total_aabb
