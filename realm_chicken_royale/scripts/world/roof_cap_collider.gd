extends RefCounted
## Roof caps: building colliders are boxes (or hand-placed wall/deck boxes for enterable buildings) whose tops sit
## well below the visible pitched roofs, so a player landing on a roof stood on the hidden box top, sunk inside the
## roof mesh up to the hair. This adds a trimesh made from the visible triangles ABOVE the highest box top, so the
## roof you see is the roof you stand on. Shapes are cached per model/scale/top.

const MIN_FOOTPRINT := 3.4
const MIN_HEIGHT := 3.4
const SKIP_WORDS := ["tree", "palm", "pine", "cedar", "arch", "ring", "gate", "portal", "bridge", "pier", "dock",
	"balloon", "airship", "boat", "seaplane", "banner", "statue", "fountain", "well", "geyser"]
## skipped only when the name has no building word ("train" = the express train, but "train_station" is a building)
const SOFT_SKIP_WORDS := ["train", "crystal"]
const KEEP_WORDS := ["station", "lighthouse", "tower", "shrine"]
## lower roofs/eaves under the tallest box: upward-ish, topmost at their spot, this high above the model's base
const EAVE_MIN_ABOVE_BASE := 3.0
const EAVE_CELL := 0.5
static var _cache: Dictionary = {}


static func wants_cap(path: String, box_size: Vector3) -> bool:
	if box_size.y < MIN_HEIGHT or box_size.x < MIN_FOOTPRINT or box_size.z < MIN_FOOTPRINT:
		return false
	return not is_skipped(path)


## whole-word match on the file name ("alpine" must not hit "pine")
static func is_skipped(path: String) -> bool:
	var toks := path.get_file().get_basename().to_lower().split("_")
	var keep := false
	for tok in toks:
		if SKIP_WORDS.has(tok):
			return true
		keep = keep or KEEP_WORDS.has(tok)
	if keep:
		return false
	for tok in toks:
		if SOFT_SKIP_WORDS.has(tok):
			return true
	return false


## Post-pass for buildings placed by custom code: pair each building-sized GLB with the box collider body that
## covers it and add the cap where none exists yet.
static func cap_all(world_root: Node3D) -> int:
	var bodies: Array = []
	var glbs: Array = []
	var stk: Array = [world_root]
	while not stk.is_empty():
		var n: Node = stk.pop_back()
		if n is StaticBody3D:
			var bb := _body_box_aabb(n as StaticBody3D)
			if bb.size != Vector3.ZERO:
				bodies.append([n, bb])
		elif n is Node3D and n != world_root and String(n.scene_file_path).ends_with(".glb"):
			if not is_skipped(n.scene_file_path):
				var ab := _mesh_aabb(n as Node3D)
				if ab.size.y >= MIN_HEIGHT and ab.size.x >= MIN_FOOTPRINT and ab.size.z >= MIN_FOOTPRINT and ab.size.x < 45.0 and ab.size.z < 45.0:
					glbs.append([n, ab])
			continue
		stk.append_array(n.get_children())
	var added := 0
	for g in glbs:
		var gab: AABB = g[1]
		var gvol := gab.get_volume()
		var best: StaticBody3D = null
		var best_iou := 0.0
		for b in bodies:
			var bab: AABB = b[1]
			var bvol := bab.get_volume()
			# only this building's own collider: not a map-wide/neighbour body, and it must end below the roof top
			if bvol > gvol * 2.5 or bab.end.y > gab.end.y - 0.3:
				continue
			var inter := gab.intersection(bab).get_volume()
			var iou := inter / maxf(0.001, gvol + bvol - inter)
			if iou > best_iou:
				best_iou = iou
				best = b[0]
		if best != null and best.has_node("RoofCapCollision"):
			continue
		if best == null or best_iou < 0.02:
			# no collider at all (walk-through pavilion/stop): roof-only body above head height, inside stays open
			best = StaticBody3D.new()
			best.name = "RoofOnlyBody"
			best.add_to_group("roof_only_body")
			(g[0] as Node).get_parent().add_child(best)
			var top_local: float = (_chain(best).affine_inverse() * Vector3(0.0, gab.position.y + 2.6, 0.0)).y
			add_cap(g[0], best, "%s|roofonly|%s" % [g[0].scene_file_path, str(_chain(best).affine_inverse() * _chain(g[0])).md5_text()], top_local)
		else:
			var rel: Transform3D = _chain(best).affine_inverse() * _chain(g[0])
			add_cap(g[0], best, "%s|%s" % [g[0].scene_file_path, str(rel).md5_text()])
		if best.has_node("RoofCapCollision"):
			added += 1
	return added


static func _shape_half_height(cs: CollisionShape3D) -> float:
	if cs.shape is BoxShape3D:
		return (cs.shape as BoxShape3D).size.y * 0.5 * absf(cs.basis.y.y)
	if cs.shape is CylinderShape3D:
		return (cs.shape as CylinderShape3D).height * 0.5
	return 0.0


static func _shape_size(cs: CollisionShape3D) -> Vector3:
	if cs.shape is BoxShape3D:
		return (cs.shape as BoxShape3D).size
	if cs.shape is CylinderShape3D:
		var r := (cs.shape as CylinderShape3D).radius * 2.0
		return Vector3(r, (cs.shape as CylinderShape3D).height, r)
	return Vector3.ZERO


static func _body_box_aabb(sb: StaticBody3D) -> AABB:
	var out := AABB()
	var any := false
	for c in sb.get_children():
		if c is CollisionShape3D and _shape_size(c as CollisionShape3D) != Vector3.ZERO and (c as Node).name != "RoofCapCollision":
			var sz: Vector3 = _shape_size(c as CollisionShape3D)
			var a: AABB = _chain(c) * AABB(-sz * 0.5, sz)
			out = a if not any else out.merge(a)
			any = true
	return out


static func _mesh_aabb(n: Node3D) -> AABB:
	var out := AABB()
	var any := false
	var st: Array = [n]
	while not st.is_empty():
		var m: Node = st.pop_back()
		if m is MeshInstance3D and (m as MeshInstance3D).mesh != null:
			var a: AABB = _chain(m) * (m as MeshInstance3D).get_aabb()
			out = a if not any else out.merge(a)
			any = true
		st.append_array(m.get_children())
	return out


## [param model] and [param sb] must share an ancestor (in or out of the scene tree).
static func add_cap(model: Node3D, sb: StaticBody3D, key: String, top_override: float = -INF) -> void:
	if model == null or sb == null:
		return
	var top := top_override
	for c in sb.get_children():
		if c is CollisionShape3D:
			var h := _shape_half_height(c as CollisionShape3D)
			if h > 0.0:
				top = maxf(top, (c as CollisionShape3D).position.y + h)
	if top == -INF:
		return
	var ck := "%s|%.2f" % [key, top]
	var shape: ConcavePolygonShape3D = _cache.get(ck)
	if shape == null and not _cache.has(ck):
		shape = _build(model, sb, top, _body_local_boxes(sb))
		_cache[ck] = shape
	if shape == null:
		return
	var cs2 := CollisionShape3D.new()
	cs2.name = "RoofCapCollision"
	cs2.shape = shape
	sb.add_child(cs2)


static func _build(model: Node3D, sb: StaticBody3D, top: float, boxes: Array) -> ConcavePolygonShape3D:
	var to_sb: Transform3D = _chain(sb).affine_inverse()
	var all := PackedVector3Array()
	var stk: Array = [model]
	while not stk.is_empty():
		var n: Node = stk.pop_back()
		stk.append_array(n.get_children())
		if not (n is MeshInstance3D) or (n as MeshInstance3D).mesh == null or not (n as MeshInstance3D).visible:
			continue
		var mi := n as MeshInstance3D
		var xf: Transform3D = to_sb * _chain(mi)
		var tri: PackedVector3Array = mi.mesh.get_faces()
		for t in range(0, tri.size() - 2, 3):
			all.append(xf * tri[t])
			all.append(xf * tri[t + 1])
			all.append(xf * tri[t + 2])
	if all.size() < 9:
		return null
	var base := INF
	var cell_top: Dictionary = {}
	for t in range(0, all.size(), 3):
		base = minf(base, minf(all[t].y, minf(all[t + 1].y, all[t + 2].y)))
		var cen: Vector3 = (all[t] + all[t + 1] + all[t + 2]) / 3.0
		var ck := Vector2i(floori(cen.x / EAVE_CELL), floori(cen.z / EAVE_CELL))
		cell_top[ck] = maxf(float(cell_top.get(ck, -INF)), cen.y)
	var faces := PackedVector3Array()
	for t in range(0, all.size(), 3):
		var a: Vector3 = all[t]
		var b: Vector3 = all[t + 1]
		var c: Vector3 = all[t + 2]
		var take := maxf(a.y, maxf(b.y, c.y)) > top + 0.05
		if not take:
			var cen: Vector3 = (a + b + c) / 3.0
			var nrm: Vector3 = (b - a).cross(c - a)
			if cen.y > base + EAVE_MIN_ABOVE_BASE and nrm.length_squared() > 1e-8 and absf(nrm.normalized().y) > 0.35:
				var ck := Vector2i(floori(cen.x / EAVE_CELL), floori(cen.z / EAVE_CELL))
				if cen.y >= float(cell_top.get(ck, cen.y)) - 0.5 and cen.y > _box_top_at(boxes, cen.x, cen.z) + 0.3:
					take = true
		if take:
			faces.append(a)
			faces.append(b)
			faces.append(c)
	if faces.size() < 9:
		return null
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	return shape


## the sb's own box/cylinder shapes as AABBs in sb space
static func _body_local_boxes(sb: StaticBody3D) -> Array:
	var out: Array = []
	for c in sb.get_children():
		if c is CollisionShape3D and (c as Node).name != "RoofCapCollision":
			var sz := _shape_size(c as CollisionShape3D)
			if sz != Vector3.ZERO:
				out.append((c as CollisionShape3D).transform * AABB(-sz * 0.5, sz))
	return out


static func _box_top_at(boxes: Array, x: float, z: float) -> float:
	var top := -INF
	for bb in boxes:
		var ab: AABB = bb
		if x >= ab.position.x and x <= ab.end.x and z >= ab.position.z and z <= ab.end.z:
			top = maxf(top, ab.end.y)
	return top


static func _chain(n: Node) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur: Node = n
	while cur != null:
		if cur is Node3D:
			xf = (cur as Node3D).transform * xf
		cur = cur.get_parent()
	return xf

