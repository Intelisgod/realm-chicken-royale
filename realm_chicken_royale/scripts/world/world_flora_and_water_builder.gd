class_name WorldFloraAndWaterBuilder
extends RefCounted

# Round 85 Wave 2 Monolith Decomposition:
# Extracted Chunked Flora/Trees/Bushes/Rocks MultiMesh, Ocean Water Plane, Viaduct Ring MultiMesh,
# Drifting Cumulus Clouds, POI Weather/Fireflies/Starfall/Lanterns/Sunshafts & Spatial Soundscape Emitters from world_builder.gd.

var wb: WorldBuilder = null
var _river_bridge_boxes: Array[Dictionary] = []


const RIVER_BRIDGE_CROSSING_SEEDS: Array[Vector2] = [
	Vector2(-45.6, -108.0),  # StoneArchBridge_0: NW Meltwater River Crossing
	Vector2(114.0, 162.0),   # StoneArchBridge_1: SE River Outlet Crossing
	Vector2(85.5, -44.5),    # StoneArchBridge_2: Sunstone Highway River Bridge
	Vector2(81.5, 7.5),      # StoneArchBridge_3: Oasis Sandstone Highway River Bridge
	Vector2(75.6, 34.8),     # WoodenBridge_0: Central Meadow River Crossing
	Vector2(115.0, 212.0),   # WoodenBridge_1: SE Oasis-Estuary River Crossing
]


func _ensure_river_bridge_boxes() -> void:
	if not _river_bridge_boxes.is_empty():
		return
	for idx in range(RIVER_BRIDGE_CROSSING_SEEDS.size()):
		var info := TerrainMath.get_river_crossing_info(RIVER_BRIDGE_CROSSING_SEEDS[idx])
		var mid: Vector2 = info["mid"]
		var nrm: Vector2 = (info["normal"] as Vector2).normalized()
		var tan2: Vector2 = Vector2(-nrm.y, nrm.x)
		var min_span: float = 18.5 if idx < 4 else 17.0
		var span_w: float = clampf(float(info["span_width"]) + 1.2, min_span, 34.0)
		_river_bridge_boxes.append({
			"mid": mid,
			"normal": nrm,
			"tangent": tan2,
			"half_span": span_w * 0.5,
			"half_width": 2.35 if idx < 4 else 2.15,
			"kind": "stone" if idx < 4 else "wood",
		})


func is_near_river_bridge(x: float, z: float, span_pad: float = 4.5, width_pad: float = 3.5) -> bool:
	_ensure_river_bridge_boxes()
	var p := Vector2(x, z)
	for bb in _river_bridge_boxes:
		var d: Vector2 = p - (bb["mid"] as Vector2)
		var along_span: float = absf(d.dot(bb["normal"] as Vector2))
		var along_river: float = absf(d.dot(bb["tangent"] as Vector2))
		if along_span <= float(bb["half_span"]) + span_pad and along_river <= float(bb["half_width"]) + width_pad:
			return true
	return false


func is_near_viaduct_ring(x: float, z: float, pad: float = 12.5) -> bool:
	var vr: float = float(wb.spirit_express_orbit_radius) if wb != null else 215.0
	return absf(Vector2(x, z).length() - vr) < pad


func get_river_bridge_kind_at(pos: Vector3, extra_pad: float = 0.8) -> String:
	if pos.y < GameConfig.WATER_LEVEL + 0.15:
		return ""
	_ensure_river_bridge_boxes()
	var p := Vector2(pos.x, pos.z)
	var w_pad: float = minf(extra_pad, 0.6)
	for bb in _river_bridge_boxes:
		var d: Vector2 = p - (bb["mid"] as Vector2)
		var along_span: float = absf(d.dot(bb["normal"] as Vector2))
		var along_river: float = absf(d.dot(bb["tangent"] as Vector2))
		if along_span <= float(bb["half_span"]) + extra_pad and along_river <= float(bb["half_width"]) + w_pad:
			return String(bb.get("kind", "stone"))
	return ""


func get_bush_biome_at(pos: Vector3, radius: float = 1.35) -> String:
	if wb == null or wb.placed_bush_records.is_empty():
		return ""
	var r_sq: float = radius * radius
	for brec in wb.placed_bush_records:
		var bp: Vector3 = brec["pos"]
		var dx: float = pos.x - bp.x
		if absf(dx) > radius:
			continue
		var dz: float = pos.z - bp.z
		if absf(dz) > radius:
			continue
		if dx * dx + dz * dz <= r_sq and absf(pos.y - bp.y) <= 2.2:
			if bool(brec.get("is_snow", false)) or ("snow_holly" in String(brec.get("path", ""))):
				return "snow"
			return "meadow"
	return ""


func is_on_viaduct_deck(pos: Vector3) -> bool:
	if wb == null:
		return false
	var r: float = float(wb.spirit_express_orbit_radius)
	var radial_d: float = Vector2(pos.x, pos.z).length()
	if absf(radial_d - r) > 2.65:
		return false
	var deck_y: float = wb.get_viaduct_deck_y(atan2(pos.z, pos.x))
	return absf(pos.y - deck_y) <= 2.4


func apply_wishing_well_biome_tint(inst: Node3D, biome_id: String) -> void:
	if inst == null:
		return
	var overrides: Dictionary = {}
	if biome_id == "alpine_snow":
		overrides = {
			"WishingWell_StoneSkirt": {"col": Color(0.56, 0.63, 0.72), "rough": 0.86},
			"WishingWell_CobbleMid": {"col": Color(0.62, 0.69, 0.78), "rough": 0.84},
			"WishingWell_CobbleLight": {"col": Color(0.76, 0.82, 0.89), "rough": 0.80},
			"WishingWell_MortarDark": {"col": Color(0.32, 0.38, 0.46), "rough": 0.90},
			"WishingWell_VelvetMoss": {"col": Color(0.90, 0.95, 1.00), "rough": 0.68},
			"WishingWell_BlossomPink": {"col": Color(0.76, 0.90, 1.00), "rough": 0.42},
			"WishingWell_CedarShingle": {"col": Color(0.74, 0.82, 0.90), "rough": 0.72},
		}
	elif biome_id == "desert_oasis":
		overrides = {
			"WishingWell_StoneSkirt": {"col": Color(0.78, 0.64, 0.44), "rough": 0.88},
			"WishingWell_CobbleMid": {"col": Color(0.84, 0.70, 0.48), "rough": 0.86},
			"WishingWell_CobbleLight": {"col": Color(0.92, 0.82, 0.62), "rough": 0.82},
			"WishingWell_MortarDark": {"col": Color(0.54, 0.39, 0.24), "rough": 0.90},
			"WishingWell_VelvetMoss": {"col": Color(0.78, 0.40, 0.24), "rough": 0.80},
			"WishingWell_BlossomPink": {"col": Color(0.96, 0.72, 0.44), "rough": 0.44},
			"WishingWell_CedarShingle": {"col": Color(0.76, 0.36, 0.22), "rough": 0.72},
		}
	elif biome_id == "autumn_sunstone":
		overrides = {
			"WishingWell_CobbleLight": {"col": Color(0.74, 0.69, 0.58), "rough": 0.84},
			"WishingWell_VelvetMoss": {"col": Color(0.56, 0.58, 0.24), "rough": 0.80},
		}
	if overrides.is_empty():
		return
	var stk: Array[Node] = [inst]
	while not stk.is_empty():
		var nd: Node = stk.pop_back()
		if nd is MeshInstance3D and (nd as MeshInstance3D).mesh != null:
			var mi := nd as MeshInstance3D
			for si in range(mi.mesh.get_surface_count()):
				var orig_m: Material = mi.get_active_material(si)
				if orig_m == null:
					continue
				var mname: String = orig_m.resource_name
				if overrides.has(mname) and orig_m is StandardMaterial3D:
					var dup_m := (orig_m as StandardMaterial3D).duplicate() as StandardMaterial3D
					var cfg: Dictionary = overrides[mname]
					dup_m.albedo_color = cfg["col"] as Color
					dup_m.roughness = float(cfg["rough"])
					mi.set_surface_override_material(si, dup_m)
		for ch in nd.get_children():
			stk.append(ch)


func _is_blocked_by_exclusion_list(x: float, z: float, exclusions: Array, extra_pad: float = 0.0) -> bool:
	var p := Vector2(x, z)
	for ex in exclusions:
		var exv: Vector3 = ex
		if p.distance_to(Vector2(exv.x, exv.y)) < (exv.z + extra_pad):
			return true
	return false


func _init(p_wb: WorldBuilder = null) -> void:
	wb = p_wb


func build_water_plane() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(1800.0, 1800.0)
	plane.subdivide_width = 80
	plane.subdivide_depth = 80

	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/stylized_water.gdshader")
	wb.ocean_material = mat
	wb._apply_tod_water(wb._normalize_tod_id(GameConfig.time_of_day))
	plane.material = mat

	var mi := MeshInstance3D.new()
	mi.name = "OceanWater"
	mi.mesh = plane
	mi.position = Vector3(0.0, GameConfig.WATER_LEVEL, 0.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wb.add_child(mi)


func _sample_grid_h_ny(h_grid: PackedFloat32Array, x: float, z: float) -> Vector2:
	if h_grid.size() != 103041:
		return Vector2(TerrainMath.get_height(x, z), TerrainMath.get_normal(x, z).y)
	const HALF_SIZE := 576.0
	const GRID := 320
	const STRIDE := 321
	const INV_STEP := 320.0 / 1152.0
	const TWO_STEP := 7.2
	var fx := clampf((x + HALF_SIZE) * INV_STEP, 0.0, 319.999)
	var fz := clampf((z + HALF_SIZE) * INV_STEP, 0.0, 319.999)
	var gx0 := int(fx)
	var gz0 := int(fz)
	var tx := fx - float(gx0)
	var tz := fz - float(gz0)
	var r0 := gz0 * STRIDE
	var r1 := (gz0 + 1) * STRIDE
	var h00 := h_grid[r0 + gx0]
	var h10 := h_grid[r0 + gx0 + 1]
	var h01 := h_grid[r1 + gx0]
	var h11 := h_grid[r1 + gx0 + 1]
	var h_c := lerpf(lerpf(h00, h10, tx), lerpf(h01, h11, tx), tz)
	var gx_l := maxi(0, gx0 - 1)
	var gx_r := mini(GRID, gx0 + 1)
	var gz_d := maxi(0, gz0 - 1)
	var gz_u := mini(GRID, gz0 + 1)
	var dh_x := h_grid[r0 + gx_l] - h_grid[r0 + gx_r]
	var dh_z := h_grid[gz_d * STRIDE + gx0] - h_grid[gz_u * STRIDE + gx0]
	var ny := Vector3(dh_x, TWO_STEP, dh_z).normalized().y
	return Vector2(h_c, ny)


func build_nature_and_rocks() -> void:
	var h_grid: PackedFloat32Array = wb._terrain_height_grid if wb != null else PackedFloat32Array()
	var entries_cache: Dictionary = {}
	var nature_root := Node3D.new()
	nature_root.name = "NatureProps"
	wb.add_child(nature_root)

	var green_trees := [
		"res://assets/models/nature/CommonTree_1.glb",
		"res://assets/models/nature/CommonTree_2.glb",
		"res://assets/models/nature/CommonTree_3.glb",
		"res://assets/models/nature/BirchTree_1.glb",
		"res://assets/models/nature/BirchTree_2.glb"
	]
	var autumn_trees := [
		"res://assets/models/nature/CommonTree_Autumn_1.glb",
		"res://assets/models/nature/CommonTree_Autumn_2.glb"
	]
	var bushes := [
		"res://assets/models/nature/Bush_1.glb",
		"res://assets/models/nature/BushBerries_1.glb"
	]
	var snow_bush_path := "res://assets/models/custom/ghibli_snow_holly_bush.glb"
	var has_snow_bush := ResourceLoader.exists(snow_bush_path)
	var desert_bush_path := "res://assets/models/custom/ghibli_desert_sage_bush.glb"
	var has_desert_bush := ResourceLoader.exists(desert_bush_path)
	var autumn_bush_path := "res://assets/models/custom/ghibli_autumn_shrub.glb"
	var has_autumn_bush := ResourceLoader.exists(autumn_bush_path)
	var rocks := [
		"res://assets/models/village/Rock_1.glb",
		"res://assets/models/village/Rock_2.glb",
		"res://assets/models/village/Rock_3.glb"
	]

	var east_pos := Vector2(GameConfig.POI_LOCATIONS[2]["pos"].x, GameConfig.POI_LOCATIONS[2]["pos"].z)

	var ws := GameConfig.WORLD_SCALE
	_river_bridge_boxes.clear()
	_ensure_river_bridge_boxes()
	wb.placed_tree_records.clear()
	wb.placed_bush_records.clear()
	wb.placed_rock_records.clear()
	var tree_exclusions := [
		Vector3(-41.0 * ws, -64.0 * ws, 13.5), Vector3(68.0 * ws, -28.0 * ws, 13.5), Vector3(62.0 * ws, 56.0 * ws, 13.5),
		Vector3(-26.0 * ws, -54.0 * ws, 14.5), Vector3(46.0 * ws, 36.0 * ws, 14.5), Vector3(-19.0 * ws, -45.0 * ws, 13.5),
		Vector3(38.0 * ws, 28.0 * ws, 13.5), Vector3(-10.5 * ws, 11.5 * ws, 11.5), Vector3(-68.0 * ws, -78.0 * ws, 11.5),
		Vector3(28.0 * ws, -38.0 * ws, 13.5), Vector3(-56.0 * ws, 26.0 * ws, 13.5), Vector3(-14.0 * ws, -24.0 * ws, 13.5),
		Vector3(54.0 * ws, -48.0 * ws, 13.5), Vector3(9.0 * ws, -61.0 * ws, 15.0), Vector3(80.0 * ws, 114.0 * ws, 15.5),
		Vector3(114.0 * ws, -82.0 * ws, 17.0), Vector3(-72.0 * ws, -32.0 * ws, 13.5), Vector3(52.0 * ws, -92.0 * ws, 13.5),
		Vector3(-32.0 * ws, -118.0 * ws, 13.5), Vector3(-104.0 * ws, 34.0 * ws, 16.5), Vector3(-24.0 * ws, 44.0 * ws, 12.5),
		Vector3(58.0 * ws, -6.0 * ws, 12.5), Vector3(-54.0 * ws, -34.0 * ws, 12.5),
		Vector3(-96.0, -315.0, 20.0), Vector3(-232.0, 326.0, 26.0), Vector3(-242.0, -268.0, 20.0),
		Vector3(242.0, 224.0, 16.0), Vector3(206.0, 178.0, 12.0), Vector3(276.0, 186.0, 12.0), Vector3(214.0, 268.0, 12.0),
		Vector3(-248.0, 178.0, 68.0), Vector3(-156.0, -285.0, 18.0), Vector3(178.0, -226.0, 18.0), Vector3(292.0, 148.0, 18.0), Vector3(-232.0, 194.0, 18.0),
		Vector3(18.0, -328.0, 94.0), Vector3(-344.0, 158.0, 22.5), Vector3(304.0, 30.0, 22.5),
		Vector3(26.0, -54.0, 14.0), Vector3(108.0, -42.0, 14.0), Vector3(62.0, 18.0, 14.0),
		Vector3(148.0, -102.0, 22.5), Vector3(wb._enterable_boathouse_pos2.x, wb._enterable_boathouse_pos2.y, 25.0),
		Vector3(wb._enterable_lighthouse_pos2.x, wb._enterable_lighthouse_pos2.y, 26.0), Vector3(wb.ENTERABLE_GREENHOUSE_POS.x, wb.ENTERABLE_GREENHOUSE_POS.y, 22.5),
		Vector3(-195.0, 295.0, 12.0), Vector3(-248.0, -132.0, 12.0), Vector3(296.0, 88.0, 12.0),
		Vector3(wb.ENTERABLE_KODAMA_TREEHOUSE_POS.x, wb.ENTERABLE_KODAMA_TREEHOUSE_POS.y, 23.0),
		Vector3(wb.ENTERABLE_DESERT_TEA_INN_POS.x, wb.ENTERABLE_DESERT_TEA_INN_POS.y, 23.0),
		Vector3(wb.ENTERABLE_CLOCKTOWER_POS.x, wb.ENTERABLE_CLOCKTOWER_POS.y, 24.0),
		Vector3(wb.ENTERABLE_KORIKO_INN_POS.x, wb.ENTERABLE_KORIKO_INN_POS.y, 24.0),
	]
	for zr_ex in wb.ZIPLINE_ROUTE_SPECS:
		var za_ex: Vector2 = zr_ex["pos_a"]
		var zb_ex: Vector2 = zr_ex["pos_b"]
		tree_exclusions.append(Vector3(za_ex.x, za_ex.y, 14.0))
		tree_exclusions.append(Vector3(zb_ex.x, zb_ex.y, 14.0))
	for sv_ex in wb.SPIRIT_VAULT_SPECS:
		var svp_ex: Vector2 = sv_ex["pos"]
		tree_exclusions.append(Vector3(svp_ex.x, svp_ex.y, 16.0))
	for fp_ex in wb._fishing_spot_placements:
		var fpp_ex: Vector3 = fp_ex["pos"]
		tree_exclusions.append(Vector3(fpp_ex.x, fpp_ex.z, 16.0))
	for nm_ex in wb.NIGHT_MARKET_STALL_SPECS:
		var nmp_ex: Vector2 = nm_ex["pos"]
		tree_exclusions.append(Vector3(nmp_ex.x, nmp_ex.y, 5.5))
	for sl_ex in wb.SKY_LANTERN_ALTAR_SPECS:
		var slp_ex: Vector2 = sl_ex["pos"]
		tree_exclusions.append(Vector3(slp_ex.x, slp_ex.y, 7.5))
	for ww_ex in wb.WISHING_WELL_SPECS:
		var wwp_ex: Vector2 = ww_ex["pos"]
		tree_exclusions.append(Vector3(wwp_ex.x, wwp_ex.y, 5.5))
	for wm_ex in TerrainMath.WATERWHEEL_MILL_SPECS:
		var wmp_ex: Vector2 = wm_ex["terrace"] as Vector2
		tree_exclusions.append(Vector3(wmp_ex.x, wmp_ex.y, 11.5))
	var snow_pine_path := "res://assets/models/custom/ghibli_alpine_snow_pine.glb"
	var has_snow_pine := ResourceLoader.exists(snow_pine_path)
	var desert_palm_path := "res://assets/models/custom/ghibli_oasis_date_palm.glb"
	var has_desert_palm := ResourceLoader.exists(desert_palm_path)
	var placed_trees := 0
	var attempts := 0
	wb.tree_multimesh_count = 0
	wb.tree_collision_chunk_count = 0
	var tree_buckets: Dictionary = {}
	var tree_col_root := Node3D.new()
	tree_col_root.name = "TreeCollisionChunks"
	wb.add_child(tree_col_root)
	var tree_col_chunks: Dictionary = {}
	var shared_tree_cyl := CylinderShape3D.new()
	shared_tree_cyl.radius = 0.55
	shared_tree_cyl.height = 5.5
	const TREE_CHUNK_SIZE: float = 150.0
	while placed_trees < 540 and attempts < 4200:
		attempts += 1
		var ang := wb._rng.randf_range(0.0, TAU)
		var rad := sqrt(wb._rng.randf()) * 415.0
		var x := cos(ang) * rad
		var z := sin(ang) * rad
		if TerrainMath.is_poi_clearing(x, z, 8.0) or wb._is_in_enterable_clearing(x, z, 2.5):
			continue
		if is_near_viaduct_ring(x, z, 14.5) or is_near_river_bridge(x, z, 6.5, 5.5):
			continue
		if TerrainMath.get_river_weight(x, z) > 0.22:
			continue
		if _is_blocked_by_exclusion_list(x, z, tree_exclusions, 0.0):
			continue
		if TerrainMath.get_road_weight(x, z) > 0.22:
			continue
		var h_ny := _sample_grid_h_ny(h_grid, x, z)
		if h_ny.x < 0.8 or h_ny.y < 0.78:
			continue
		var y: float = h_ny.x

		var bw := TerrainMath.sample_biome_weights_for_height(x, z, y)
		var is_snow := bw.x > 0.26 and has_snow_pine
		var is_desert := (not is_snow) and bw.y > 0.38 and has_desert_palm
		var is_autumn := (not is_snow) and (not is_desert) and Vector2(x, z).distance_to(east_pos) < 150.0
		var t_list: Array = autumn_trees if is_autumn else green_trees
		var t_path: String = snow_pine_path if is_snow else (desert_palm_path if is_desert else t_list[wb._rng.randi() % t_list.size()])
		var sc := wb._rng.randf_range(1.25, 1.75) if is_snow else (wb._rng.randf_range(1.18, 1.65) if is_desert else wb._rng.randf_range(2.6, 3.8))
		var rot_y := wb._rng.randf_range(0.0, 360.0)
		var entries: Array
		if entries_cache.has(t_path):
			entries = entries_cache[t_path] as Array
		else:
			entries = wb._extract_glb_mesh_entries(t_path)
			entries_cache[t_path] = entries
		if not entries.is_empty():
			if is_snow:
				wb.alpine_snow_pine_count += 1
			elif is_desert:
				wb.desert_palm_count += 1
			var cx: int = 0 if x < 0.0 else 1
			var cz: int = 0 if z < 0.0 else 1
			var bkey := "%d_%d|%s" % [cx, cz, t_path]
			if not tree_buckets.has(bkey):
				tree_buckets[bkey] = {"path": t_path, "cx": cx, "cz": cz, "xforms": [] as Array[Transform3D]}
			var tree_xf := Transform3D(Basis.from_euler(Vector3(0.0, deg_to_rad(rot_y), 0.0)).scaled(Vector3.ONE * sc), Vector3(x, y - 0.15, z))
			(tree_buckets[bkey]["xforms"] as Array).append(tree_xf)
			wb.placed_tree_records.append({"pos": Vector3(x, y, z), "path": t_path, "is_snow": is_snow})
			# Round 92: Spatial Tree Chunking (6x6 150m grid cells, 1 shared CylinderShape3D -> ~28 StaticBody3Ds instead of 540!)
			var tgx: int = int(floor(x / TREE_CHUNK_SIZE))
			var tgz: int = int(floor(z / TREE_CHUNK_SIZE))
			var tckey: String = "%d_%d" % [tgx, tgz]
			var chunk_sb: StaticBody3D = tree_col_chunks.get(tckey, null) as StaticBody3D
			if chunk_sb == null:
				chunk_sb = StaticBody3D.new()
				chunk_sb.name = "TreeCollisionChunk_%d_%d" % [tgx, tgz]
				tree_col_root.add_child(chunk_sb)
				tree_col_chunks[tckey] = chunk_sb
			var cs := CollisionShape3D.new()
			cs.shape = shared_tree_cyl
			cs.position = Vector3(x, y + 2.75, z)
			chunk_sb.add_child(cs)
			placed_trees += 1
	wb.tree_collision_chunk_count = tree_col_chunks.size()

	var tree_mm_root := Node3D.new()
	tree_mm_root.name = "TreeMultiMeshGrid"
	wb.add_child(tree_mm_root)
	var tree_fallback_mat := StandardMaterial3D.new()
	tree_fallback_mat.albedo_color = Color(0.32, 0.58, 0.28)
	tree_fallback_mat.roughness = 0.84
	for bkey in tree_buckets.keys():
		var bucket: Dictionary = tree_buckets[bkey]
		var t_path: String = String(bucket["path"])
		var xforms: Array = bucket["xforms"] as Array
		if xforms.is_empty():
			continue
		var entries: Array = entries_cache[t_path] as Array if entries_cache.has(t_path) else wb._extract_glb_mesh_entries(t_path)
		var sum_pos := Vector3.ZERO
		for xf_raw in xforms:
			sum_pos += (xf_raw as Transform3D).origin
		var chunk_origin := sum_pos / float(xforms.size())
		var inv_origin := Transform3D(Basis.IDENTITY, -chunk_origin)
		for ei in range(entries.size()):
			var entry: Dictionary = entries[ei]
			var msh: Mesh = entry["mesh"] as Mesh
			var loc_xf: Transform3D = entry["xform"] as Transform3D
			if msh == null:
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = msh
			mm.instance_count = xforms.size()
			for ii in range(xforms.size()):
				var world_xf: Transform3D = (xforms[ii] as Transform3D) * loc_xf
				mm.set_instance_transform(ii, inv_origin * world_xf)
			var mmi := MultiMeshInstance3D.new()
			mmi.name = "TreeMM_%d_%d_%d" % [int(bucket["cx"]), int(bucket["cz"]), wb.tree_multimesh_count]
			mmi.multimesh = mm
			mmi.position = chunk_origin
			mmi.visibility_range_end = 440.0
			mmi.visibility_range_end_margin = 55.0
			mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			mmi.lod_bias = 128.0
			var needs_fb := false
			for si in range(msh.get_surface_count()):
				if msh.surface_get_material(si) == null:
					needs_fb = true
					break
			if needs_fb:
				mmi.material_override = tree_fallback_mat
			tree_mm_root.add_child(mmi)
			wb.tree_multimesh_count += 1
			wb._culled_mesh_count += 1

	wb.bush_multimesh_count = 0
	var bush_buckets: Dictionary = {}
	for i in range(440):
		var ang := wb._rng.randf_range(0.0, TAU)
		var rad := sqrt(wb._rng.randf()) * 412.0
		var x := cos(ang) * rad
		var z := sin(ang) * rad
		if TerrainMath.is_poi_clearing(x, z, 4.5) or TerrainMath.get_road_weight(x, z) > 0.22:
			continue
		if is_near_viaduct_ring(x, z, 11.5) or is_near_river_bridge(x, z, 4.5, 4.0):
			continue
		if TerrainMath.get_river_weight(x, z) > 0.22:
			continue
		var bh_ny := _sample_grid_h_ny(h_grid, x, z)
		if bh_ny.x < 0.7 or bh_ny.y < 0.78:
			continue
		var y: float = bh_ny.x
		var bw_b := TerrainMath.sample_biome_weights_for_height(x, z, y)
		if bw_b.z > 0.35:
			continue
		if _is_blocked_by_exclusion_list(x, z, tree_exclusions, -2.5):
			continue
		if wb._is_in_r57_clearing(x, z, 2.5) or wb._is_in_enterable_clearing(x, z, 2.0):
			continue
		if _is_near_waterwheel_mill(x, z, 10.5):
			continue
		var is_snow_b := bw_b.x > 0.26
		var is_desert_b := (not is_snow_b) and bw_b.y > 0.36
		var is_autumn_b := (not is_snow_b) and (not is_desert_b) and Vector2(x, z).distance_to(east_pos) < 150.0
		var b_path: String
		if is_snow_b:
			if not has_snow_bush:
				continue
			b_path = snow_bush_path
		elif is_desert_b:
			if not has_desert_bush:
				continue
			b_path = desert_bush_path
		elif is_autumn_b and has_autumn_bush and wb._rng.randf() < 0.75:
			b_path = autumn_bush_path
		else:
			b_path = bushes[wb._rng.randi() % bushes.size()]
		var b_entries: Array
		if entries_cache.has(b_path):
			b_entries = entries_cache[b_path] as Array
		else:
			b_entries = wb._extract_glb_mesh_entries(b_path)
			entries_cache[b_path] = b_entries
		if b_entries.is_empty():
			continue
		var bx: int = 0 if x < 0.0 else 1
		var bz: int = 0 if z < 0.0 else 1
		var b_key := "%d_%d|%s" % [bx, bz, b_path]
		if not bush_buckets.has(b_key):
			bush_buckets[b_key] = {"path": b_path, "cx": bx, "cz": bz, "xforms": [] as Array[Transform3D]}
		# Human-friendly Ghibli shrub scale (0.92..1.38x) tucked cleanly into slopes!
		var b_sc := wb._rng.randf_range(0.92, 1.38)
		var b_xf := Transform3D(Basis.from_euler(Vector3(0.0, deg_to_rad(wb._rng.randf_range(0.0, 360.0)), 0.0)).scaled(Vector3.ONE * b_sc), Vector3(x, y - 0.08, z))
		(bush_buckets[b_key]["xforms"] as Array).append(b_xf)
		wb.placed_bush_records.append({"pos": Vector3(x, y, z), "path": b_path, "is_snow": is_snow_b})

	var bush_mm_root := Node3D.new()
	bush_mm_root.name = "BushMultiMeshGrid"
	wb.add_child(bush_mm_root)
	var bush_fallback_mat := StandardMaterial3D.new()
	bush_fallback_mat.albedo_color = Color(0.28, 0.56, 0.24)
	bush_fallback_mat.roughness = 0.86
	for b_key in bush_buckets.keys():
		var b_bkt: Dictionary = bush_buckets[b_key]
		var b_path: String = String(b_bkt["path"])
		var b_xfs: Array = b_bkt["xforms"] as Array
		if b_xfs.is_empty():
			continue
		var b_entries: Array = entries_cache[b_path] as Array if entries_cache.has(b_path) else wb._extract_glb_mesh_entries(b_path)
		var b_sum := Vector3.ZERO
		for bxf_r in b_xfs:
			b_sum += (bxf_r as Transform3D).origin
		var b_orig := b_sum / float(b_xfs.size())
		var b_inv := Transform3D(Basis.IDENTITY, -b_orig)
		for bei in range(b_entries.size()):
			var b_ent: Dictionary = b_entries[bei]
			var bmsh: Mesh = b_ent["mesh"] as Mesh
			var bloc_xf: Transform3D = b_ent["xform"] as Transform3D
			if bmsh == null:
				continue
			var bmm := MultiMesh.new()
			bmm.transform_format = MultiMesh.TRANSFORM_3D
			bmm.mesh = bmsh
			bmm.instance_count = b_xfs.size()
			for bii in range(b_xfs.size()):
				bmm.set_instance_transform(bii, b_inv * ((b_xfs[bii] as Transform3D) * bloc_xf))
			var bmmi := MultiMeshInstance3D.new()
			bmmi.name = "BushMM_%d_%d_%d" % [int(b_bkt["cx"]), int(b_bkt["cz"]), wb.bush_multimesh_count]
			bmmi.multimesh = bmm
			bmmi.position = b_orig
			bmmi.visibility_range_end = 260.0
			bmmi.visibility_range_end_margin = 36.0
			bmmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			bmmi.lod_bias = 128.0
			bmmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var b_needs_fb := false
			for bsi in range(bmsh.get_surface_count()):
				if bmsh.surface_get_material(bsi) == null:
					b_needs_fb = true
					break
			if b_needs_fb:
				bmmi.material_override = bush_fallback_mat
			bush_mm_root.add_child(bmmi)
			wb.bush_multimesh_count += 1
			wb._culled_mesh_count += 1

	wb.rock_multimesh_count = 0
	var rock_buckets: Dictionary = {}
	var rock_col_body := StaticBody3D.new()
	rock_col_body.name = "CoverRocksCollision"
	nature_root.add_child(rock_col_body)
	for i in range(300):
		var ang := wb._rng.randf_range(0.0, TAU)
		var rad := sqrt(wb._rng.randf()) * 415.0
		var x := cos(ang) * rad
		var z := sin(ang) * rad
		if TerrainMath.is_poi_clearing(x, z, 4.5) or TerrainMath.get_road_weight(x, z) > 0.25:
			continue
		if is_near_viaduct_ring(x, z, 11.5) or is_near_river_bridge(x, z, 4.5, 4.0):
			continue
		if TerrainMath.get_river_weight(x, z) > 0.22:
			continue
		if _is_blocked_by_exclusion_list(x, z, tree_exclusions, -2.5):
			continue
		if wb._is_in_r57_clearing(x, z, 2.5) or wb._is_in_enterable_clearing(x, z, 2.0):
			continue
		if _is_near_waterwheel_mill(x, z, 10.5):
			continue
		var y: float = _sample_grid_h_ny(h_grid, x, z).x
		if y < 0.5:
			continue
		var bw_r := TerrainMath.sample_biome_weights_for_height(x, z, y)
		if bw_r.z > 0.35:
			continue
		var r_path: String = rocks[wb._rng.randi() % rocks.size()]
		var r_entries: Array
		if entries_cache.has(r_path):
			r_entries = entries_cache[r_path] as Array
		else:
			r_entries = wb._extract_glb_mesh_entries(r_path)
			entries_cache[r_path] = r_entries
		if r_entries.is_empty():
			continue
		var sc := wb._rng.randf_range(1.6, 3.1)
		var rot_r := wb._rng.randf_range(0.0, 360.0)
		var rx: int = 0 if x < 0.0 else 1
		var rz: int = 0 if z < 0.0 else 1
		var rock_biome: String = "meadow"
		if bw_r.x > 0.26:
			rock_biome = "alpine"
		elif bw_r.y > 0.34:
			rock_biome = "oasis"
		elif bw_r.z > 0.14 or Vector2(x, z).distance_to(TerrainMath.VOLCANIC_CALDERA_CENTER) < 118.0:
			rock_biome = "caldera"
		var r_key := "%d_%d|%s|%s" % [rx, rz, rock_biome, r_path]
		if not rock_buckets.has(r_key):
			rock_buckets[r_key] = {"path": r_path, "cx": rx, "cz": rz, "biome": rock_biome, "xforms": [] as Array[Transform3D]}
		var r_xf := Transform3D(Basis.from_euler(Vector3(0.0, deg_to_rad(rot_r), 0.0)).scaled(Vector3.ONE * sc), Vector3(x, y - 0.24, z))
		(rock_buckets[r_key]["xforms"] as Array).append(r_xf)
		wb.placed_rock_records.append({"pos": Vector3(x, y, z), "path": r_path, "biome": rock_biome})
		var rcs := CollisionShape3D.new()
		var rbox := BoxShape3D.new()
		rbox.size = Vector3(1.5 * sc * 0.5, 1.3 * sc * 0.5, 1.5 * sc * 0.5)
		rcs.shape = rbox
		rcs.position = Vector3(x, y - 0.2 + rbox.size.y * 0.5, z)
		rcs.rotation.y = deg_to_rad(rot_r)
		rock_col_body.add_child(rcs)

	var rock_mm_root := Node3D.new()
	rock_mm_root.name = "RockMultiMeshGrid"
	wb.add_child(rock_mm_root)
	var rock_fallback_mat := StandardMaterial3D.new()
	rock_fallback_mat.albedo_color = Color(0.56, 0.55, 0.52)
	rock_fallback_mat.roughness = 0.88
	var rock_biome_mats: Dictionary = {}
	for rb_id in ["alpine", "oasis", "caldera"]:
		var st_m := StandardMaterial3D.new()
		var cap_m := StandardMaterial3D.new()
		if rb_id == "alpine":
			st_m.albedo_color = Color(0.52, 0.58, 0.66)
			st_m.roughness = 0.86
			cap_m.albedo_color = Color(0.90, 0.95, 1.00)
			cap_m.roughness = 0.70
		elif rb_id == "oasis":
			st_m.albedo_color = Color(0.82, 0.66, 0.44)
			st_m.roughness = 0.88
			cap_m.albedo_color = Color(0.88, 0.76, 0.54)
			cap_m.roughness = 0.90
		else:
			st_m.albedo_color = Color(0.22, 0.21, 0.24)
			st_m.roughness = 0.90
			cap_m.albedo_color = Color(0.32, 0.29, 0.30)
			cap_m.roughness = 0.92
		rock_biome_mats[rb_id] = [st_m, cap_m]
	var tinted_rock_meshes: Dictionary = {}
	for r_key in rock_buckets.keys():
		var r_bkt: Dictionary = rock_buckets[r_key]
		var r_path: String = String(r_bkt["path"])
		var r_biome: String = String(r_bkt.get("biome", "meadow"))
		var r_xfs: Array = r_bkt["xforms"] as Array
		if r_xfs.is_empty():
			continue
		var r_entries: Array = entries_cache[r_path] as Array if entries_cache.has(r_path) else wb._extract_glb_mesh_entries(r_path)
		var r_sum := Vector3.ZERO
		for rxf_r in r_xfs:
			r_sum += (rxf_r as Transform3D).origin
		var r_orig := r_sum / float(r_xfs.size())
		var r_inv := Transform3D(Basis.IDENTITY, -r_orig)
		for rei in range(r_entries.size()):
			var r_ent: Dictionary = r_entries[rei]
			var rmsh: Mesh = r_ent["mesh"] as Mesh
			var rloc_xf: Transform3D = r_ent["xform"] as Transform3D
			if rmsh == null:
				continue
			var use_rmsh: Mesh = rmsh
			if rock_biome_mats.has(r_biome):
				var tm_key: String = "%s|%s|%d" % [r_biome, r_path, rei]
				if not tinted_rock_meshes.has(tm_key):
					var dup_rm: Mesh = rmsh.duplicate() as Mesh
					var bm_pair: Array = rock_biome_mats[r_biome] as Array
					var surf_n: int = dup_rm.get_surface_count()
					for rsi in range(surf_n):
						dup_rm.surface_set_material(rsi, bm_pair[0] if rsi == 0 else bm_pair[1])
					tinted_rock_meshes[tm_key] = dup_rm
				use_rmsh = tinted_rock_meshes[tm_key] as Mesh
			var rmm := MultiMesh.new()
			rmm.transform_format = MultiMesh.TRANSFORM_3D
			rmm.mesh = use_rmsh
			rmm.instance_count = r_xfs.size()
			for rii in range(r_xfs.size()):
				rmm.set_instance_transform(rii, r_inv * ((r_xfs[rii] as Transform3D) * rloc_xf))
			var rmmi := MultiMeshInstance3D.new()
			rmmi.name = "RockMM_%d_%d_%s_%d" % [int(r_bkt["cx"]), int(r_bkt["cz"]), r_biome, wb.rock_multimesh_count]
			rmmi.multimesh = rmm
			rmmi.position = r_orig
			rmmi.visibility_range_end = 280.0
			rmmi.visibility_range_end_margin = 38.0
			rmmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
			rmmi.lod_bias = 128.0
			var r_needs_fb := false
			for rsi in range(use_rmsh.get_surface_count()):
				if use_rmsh.surface_get_material(rsi) == null:
					r_needs_fb = true
					break
			if r_needs_fb:
				rmmi.material_override = rock_fallback_mat
			rock_mm_root.add_child(rmmi)
			wb.rock_multimesh_count += 1
			wb._culled_mesh_count += 1


func make_grass_tuft_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var up := Vector3.UP
	# Fuller 7-blade curved organic grass clump for lush ground coverage
	for b in range(7):
		var ang := (float(b) / 7.0) * TAU + 0.24
		var dir := Vector3(cos(ang), 0.0, sin(ang))
		var perp := Vector3(-sin(ang), 0.0, cos(ang))
		var is_outer := (b >= 3)
		var is_tall := (b == 1 or b == 4)
		var base_off := perp * (0.24 if is_outer else 0.07)
		var tilt := perp * (0.30 if is_outer else 0.14)
		var w_half := 0.16 if is_outer else 0.20
		var h_mid := 0.28 if is_tall else (0.20 if is_outer else 0.25)
		var h_tip := 0.68 if is_tall else (0.44 if is_outer else 0.56)
		var p_bl := base_off - dir * w_half
		var p_br := base_off + dir * w_half
		var p_ml := base_off - dir * (w_half * 0.64) + Vector3(0.0, h_mid, 0.0) + tilt * 0.44
		var p_mr := base_off + dir * (w_half * 0.64) + Vector3(0.0, h_mid, 0.0) + tilt * 0.44
		var p_tip := base_off + Vector3(0.0, h_tip, 0.0) + tilt

		st.set_normal(up); st.set_uv(Vector2(0.0, 1.0)); st.add_vertex(p_bl)
		st.set_normal(up); st.set_uv(Vector2(1.0, 1.0)); st.add_vertex(p_br)
		st.set_normal(up); st.set_uv(Vector2(0.85, 0.5)); st.add_vertex(p_mr)

		st.set_normal(up); st.set_uv(Vector2(0.0, 1.0)); st.add_vertex(p_bl)
		st.set_normal(up); st.set_uv(Vector2(0.85, 0.5)); st.add_vertex(p_mr)
		st.set_normal(up); st.set_uv(Vector2(0.15, 0.5)); st.add_vertex(p_ml)

		st.set_normal(up); st.set_uv(Vector2(0.15, 0.5)); st.add_vertex(p_ml)
		st.set_normal(up); st.set_uv(Vector2(0.85, 0.5)); st.add_vertex(p_mr)
		st.set_normal(up); st.set_uv(Vector2(0.5, 0.0)); st.add_vertex(p_tip)

	return st.commit()


func make_wildflower_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var center := Vector3(0.0, 0.24, 0.0)
	var n_petals := 5
	for i in range(n_petals):
		var a0 := (float(i) / float(n_petals)) * TAU
		var a1 := a0 + 0.44
		var a2 := a0 - 0.44
		var tip := Vector3(cos(a0) * 0.16, 0.28, sin(a0) * 0.16)
		var lpt := Vector3(cos(a1) * 0.075, 0.25, sin(a1) * 0.075)
		var rpt := Vector3(cos(a2) * 0.075, 0.25, sin(a2) * 0.075)
		st.set_normal(Vector3.UP); st.add_vertex(center)
		st.set_normal(Vector3.UP); st.add_vertex(lpt)
		st.set_normal(Vector3.UP); st.add_vertex(tip)
		st.set_normal(Vector3.UP); st.add_vertex(center)
		st.set_normal(Vector3.UP); st.add_vertex(tip)
		st.set_normal(Vector3.UP); st.add_vertex(rpt)
	return st.commit()


func build_meadow_flora() -> void:
	var flora_root := Node3D.new()
	flora_root.name = "MeadowFlora"
	wb.add_child(flora_root)

	wb.grass_chunk_nodes.clear()
	wb.wildflower_chunk_nodes.clear()
	const GRID_N := 6
	const NUM_CELLS := 36
	const GRID_MIN := -440.0
	const GRID_CELL := 880.0 / 6.0

	var f_cache: Dictionary = GameConfig.runtime_flora_cache if GameConfig != null else {}
	var f_order: Array[int] = GameConfig.runtime_flora_cache_order if GameConfig != null else []
	var seed_key: int = wb.built_world_seed
	var grass_mms: Array = []
	var flower_mms: Array = []

	# Consume one deterministic seed draw even on cache hit so downstream wb._rng stays seed-consistent
	var flora_base_seed: int = wb._rng.randi()

	if f_cache.has(seed_key):
		wb._last_flora_cache_hit = true
		var cached_f: Dictionary = f_cache[seed_key] as Dictionary
		wb.grass_count = int(cached_f["grass_count"])
		wb.flower_count = int(cached_f["flower_count"])
		grass_mms = cached_f["grass_mms"] as Array
		flower_mms = cached_f["flower_mms"] as Array
	else:
		wb._last_flora_cache_hit = false
		TerrainMath.prepare_for_parallel_read(seed_key)
		_ensure_river_bridge_boxes()

		# Snapshot all circular exclusions into one flat PackedVector3Array (cx, cz, radius_sq) for thread-safe O(1) checks
		var ex_circles := PackedVector3Array()
		for poi in GameConfig.POI_LOCATIONS:
			var p3: Vector3 = poi["pos"]
			var pr: float = float(poi["radius"]) + 3.5
			ex_circles.append(Vector3(p3.x, p3.z, pr * pr))
		for msp in TerrainMath.WATERWHEEL_MILL_SPECS:
			var mc: Vector2 = msp["terrace"] as Vector2
			ex_circles.append(Vector3(mc.x, mc.y, 6.4 * 6.4))
		for pair in [
			[TerrainMath.KIKI_BAKERY_POS, 18.5],
			[TerrainMath.BATHHOUSE_ANNEX_POS, 18.5],
			[wb.WINDMILL_HOUSE_POS, 18.5],
			[wb._enterable_boathouse_pos2, 21.0],
			[wb._enterable_lighthouse_pos2, 21.5],
			[wb.ENTERABLE_GREENHOUSE_POS, 19.5],
			[Vector2(-195.0, 295.0), 9.0],
			[Vector2(-248.0, -132.0), 9.0],
			[Vector2(296.0, 88.0), 9.0],
			[wb.ENTERABLE_KODAMA_TREEHOUSE_POS, 19.5],
			[wb.ENTERABLE_DESERT_TEA_INN_POS, 19.5],
			[wb.ENTERABLE_CLOCKTOWER_POS, 24.0],
			[wb.ENTERABLE_KORIKO_INN_POS, 24.0],
		]:
			var ep2: Vector2 = pair[0] as Vector2
			var er: float = float(pair[1])
			ex_circles.append(Vector3(ep2.x, ep2.y, er * er))
		for zr in wb.ZIPLINE_ROUTE_SPECS:
			var za: Vector2 = zr["pos_a"]
			var zb: Vector2 = zr["pos_b"]
			ex_circles.append(Vector3(za.x, za.y, 10.5 * 10.5))
			ex_circles.append(Vector3(zb.x, zb.y, 10.5 * 10.5))
		for sv in wb.SPIRIT_VAULT_SPECS:
			var svp: Vector2 = sv["pos"]
			ex_circles.append(Vector3(svp.x, svp.y, 12.5 * 12.5))
		for fp in wb._fishing_spot_placements:
			var fpp: Vector3 = fp["pos"]
			ex_circles.append(Vector3(fpp.x, fpp.z, 14.5 * 14.5))
		for ec in wb._enterable_clearings:
			var ecr: float = ec.z + 0.5
			ex_circles.append(Vector3(ec.x, ec.y, ecr * ecr))

		var bridge_ro: Array = _river_bridge_boxes.duplicate()
		var h_grid: PackedFloat32Array = wb._terrain_height_grid
		var has_h_grid: bool = (h_grid.size() == 103041)
		var viaduct_r: float = float(wb.spirit_express_orbit_radius)
		var flower_palette: Array[Color] = [
			Color(1.00, 0.86, 0.26),
			Color(0.38, 0.74, 1.00),
			Color(1.00, 0.60, 0.80),
			Color(0.98, 0.96, 0.88),
			Color(0.76, 0.52, 1.00)
		]

		# Round 135: Parallel 16-slice WorkerThreadPool flora generation using O(1) height-grid lookup (0 shared COW writes!)
		const N_SLICES := 16
		const TARGET_G_SLICE := 2000
		const MAX_ATT_SLICE := 5200
		const TARGET_F_SLICE := 282
		var slice_out: Array = []
		slice_out.resize(N_SLICES)
		var fl_task_id: int = WorkerThreadPool.add_group_task(func(si: int) -> void:
			var rng := RandomNumberGenerator.new()
			rng.seed = int(flora_base_seed) + (si + 1) * 2654435761
			var g_b_xf: Array = []
			var g_b_col: Array = []
			var f_b_xf: Array = []
			var f_b_col: Array = []
			g_b_xf.resize(NUM_CELLS)
			g_b_col.resize(NUM_CELLS)
			f_b_xf.resize(NUM_CELLS)
			f_b_col.resize(NUM_CELLS)
			for ci in range(NUM_CELLS):
				g_b_xf[ci] = []
				g_b_col[ci] = []
				f_b_xf[ci] = []
				f_b_col[ci] = []
			var g_cnt := 0
			var f_cnt := 0
			var att := 0
			var clump_rem := 0
			var clump_x := 0.0
			var clump_z := 0.0
			var ex_n := ex_circles.size()
			var br_n := bridge_ro.size()
			while g_cnt < TARGET_G_SLICE and att < MAX_ATT_SLICE:
				att += 1
				var x: float
				var z: float
				if clump_rem > 0:
					clump_rem -= 1
					var c_ang := rng.randf_range(0.0, TAU)
					var c_rad := rng.randf_range(0.45, 3.8)
					x = clump_x + cos(c_ang) * c_rad
					z = clump_z + sin(c_ang) * c_rad
				else:
					var ang := rng.randf_range(0.0, TAU)
					var rad := sqrt(rng.randf()) * 415.0
					x = cos(ang) * rad
					z = sin(ang) * rad
				# Fastest O(1) height & slope rejections first
				var y: float
				var ny: float
				if has_h_grid:
					var fx_g := clampf((x + 576.0) * (320.0 / 1152.0), 0.0, 319.999)
					var fz_g := clampf((z + 576.0) * (320.0 / 1152.0), 0.0, 319.999)
					var gx0 := int(fx_g)
					var gz0 := int(fz_g)
					var tx := fx_g - float(gx0)
					var tz := fz_g - float(gz0)
					var r0 := gz0 * 321
					var r1 := r0 + 321
					y = lerpf(lerpf(h_grid[r0 + gx0], h_grid[r0 + gx0 + 1], tx), lerpf(h_grid[r1 + gx0], h_grid[r1 + gx0 + 1], tx), tz)
					if y < 0.75:
						continue
					var dh_x := h_grid[r0 + maxi(0, gx0 - 1)] - h_grid[r0 + mini(320, gx0 + 1)]
					var dh_z := h_grid[maxi(0, gz0 - 1) * 321 + gx0] - h_grid[mini(320, gz0 + 1) * 321 + gx0]
					ny = Vector3(dh_x, 7.2, dh_z).normalized().y
					if ny < 0.80:
						continue
				else:
					y = TerrainMath.get_height(x, z)
					if y < 0.75 or TerrainMath.get_normal(x, z).y < 0.80:
						continue
				# Viaduct ring check
				if absf(sqrt(x * x + z * z) - viaduct_r) < 8.5:
					continue
				# Biome exclusions using already-known height y (0 extra get_height calls!)
				var bw := TerrainMath.sample_biome_weights_for_height(x, z, y)
				if bw.x > 0.34 or bw.z > 0.35:
					continue
				if bw.y > 0.48 and bw.w < 0.35:
					continue
				# Flat exclusion circles (no sqrt!)
				var blocked := false
				for ei in range(ex_n):
					var ev: Vector3 = ex_circles[ei]
					var dx := x - ev.x
					var dz := z - ev.y
					if dx * dx + dz * dz < ev.z:
						blocked = true
						break
				if blocked:
					continue
				# River bridge boxes
				for bi in range(br_n):
					var bb: Dictionary = bridge_ro[bi]
					var bm: Vector2 = bb["mid"]
					var bn: Vector2 = bb["normal"]
					var bt: Vector2 = bb["tangent"]
					var ddx := x - bm.x
					var ddz := z - bm.y
					if absf(ddx * bn.x + ddz * bn.y) <= float(bb["half_span"]) + 3.2 and absf(ddx * bt.x + ddz * bt.y) <= float(bb["half_width"]) + 2.8:
						blocked = true
						break
				if blocked:
					continue
				# Exact road & river polyline checks only for surviving meadow/autumn/forest/oasis candidates
				if TerrainMath.get_road_weight(x, z) > 0.12:
					continue
				if TerrainMath.get_river_weight(x, z) > 0.22:
					continue

				if clump_rem == 0 and rng.randf() < 0.44:
					clump_x = x
					clump_z = z
					clump_rem = rng.randi_range(5, 11)

				var rot_y := rng.randf_range(0.0, TAU)
				var sc_xz := rng.randf_range(1.05, 1.88)
				var sc_y := rng.randf_range(0.84, 1.56)
				var basis := Basis(Vector3.UP, rot_y).scaled(Vector3(sc_xz, sc_y, sc_xz))
				var cx_i := clampi(int(floorf((x - GRID_MIN) / GRID_CELL)), 0, GRID_N - 1)
				var cz_i := clampi(int(floorf((z - GRID_MIN) / GRID_CELL)), 0, GRID_N - 1)
				var b_idx := cz_i * GRID_N + cx_i
				(g_b_xf[b_idx] as Array).append(Transform3D(basis, Vector3(x, y - 0.05, z)))
				var vl := rng.randf_range(0.86, 1.14)
				var vr := rng.randf_range(0.95, 1.05)
				var vb := rng.randf_range(0.93, 1.05)
				(g_b_col[b_idx] as Array).append(Color(vl * vr, vl, vl * vb))
				g_cnt += 1

				if f_cnt < TARGET_F_SLICE and rng.randf() < 0.22:
					var fx := x + rng.randf_range(-0.30, 0.30)
					var fz := z + rng.randf_range(-0.30, 0.30)
					if not TerrainMath.is_poi_clearing(fx, fz, 4.0) and TerrainMath.get_road_weight(fx, fz) <= 0.10:
						var fy: float = y
						if has_h_grid:
							var ffx := clampf((fx + 576.0) * (320.0 / 1152.0), 0.0, 319.999)
							var ffz := clampf((fz + 576.0) * (320.0 / 1152.0), 0.0, 319.999)
							var fgx := int(ffx)
							var fgz := int(ffz)
							var ftx := ffx - float(fgx)
							var ftz := ffz - float(fgz)
							var fr0 := fgz * 321
							var fr1 := fr0 + 321
							fy = lerpf(lerpf(h_grid[fr0 + fgx], h_grid[fr0 + fgx + 1], ftx), lerpf(h_grid[fr1 + fgx], h_grid[fr1 + fgx + 1], ftx), ftz)
						else:
							fy = TerrainMath.get_height(fx, fz)
						var fsc := rng.randf_range(0.75, 1.28)
						var fbasis := Basis(Vector3.UP, rng.randf_range(0.0, TAU)).scaled(Vector3.ONE * fsc)
						var fcx := clampi(int(floorf((fx - GRID_MIN) / GRID_CELL)), 0, GRID_N - 1)
						var fcz := clampi(int(floorf((fz - GRID_MIN) / GRID_CELL)), 0, GRID_N - 1)
						var fb_idx := fcz * GRID_N + fcx
						(f_b_xf[fb_idx] as Array).append(Transform3D(fbasis, Vector3(fx, fy + 0.02, fz)))
						(f_b_col[fb_idx] as Array).append(flower_palette[rng.randi() % 5])
						f_cnt += 1
			slice_out[si] = {"g_xf": g_b_xf, "g_col": g_b_col, "f_xf": f_b_xf, "f_col": f_b_col, "g_cnt": g_cnt, "f_cnt": f_cnt}
		, N_SLICES, 1, true)
		WorkerThreadPool.wait_for_group_task_completion(fl_task_id)

		var total_g := 0
		var total_f := 0
		for si in range(N_SLICES):
			var sd: Dictionary = slice_out[si] as Dictionary
			total_g += int(sd["g_cnt"])
			total_f += int(sd["f_cnt"])
		wb.grass_count = total_g
		wb.flower_count = total_f

		var g_mesh := make_grass_tuft_mesh()
		var f_mesh := make_wildflower_mesh()
		grass_mms.resize(NUM_CELLS)
		flower_mms.resize(NUM_CELLS)
		for cz_i in range(GRID_N):
			for cx_i in range(GRID_N):
				var b_idx := cz_i * GRID_N + cx_i
				var cell_center := Vector3(GRID_MIN + (float(cx_i) + 0.5) * GRID_CELL, 0.0, GRID_MIN + (float(cz_i) + 0.5) * GRID_CELL)
				var g_cell_n := 0
				var f_cell_n := 0
				for si in range(N_SLICES):
					var sd: Dictionary = slice_out[si] as Dictionary
					g_cell_n += (sd["g_xf"][b_idx] as Array).size()
					f_cell_n += (sd["f_xf"][b_idx] as Array).size()
				var g_mm := MultiMesh.new()
				g_mm.transform_format = MultiMesh.TRANSFORM_3D
				g_mm.use_colors = true
				g_mm.mesh = g_mesh
				g_mm.instance_count = g_cell_n
				var gk := 0
				for si in range(N_SLICES):
					var sd: Dictionary = slice_out[si] as Dictionary
					var xfs: Array = sd["g_xf"][b_idx] as Array
					var cols: Array = sd["g_col"][b_idx] as Array
					for k in range(xfs.size()):
						var xf_w: Transform3D = xfs[k]
						g_mm.set_instance_transform(gk, Transform3D(xf_w.basis, xf_w.origin - cell_center))
						g_mm.set_instance_color(gk, cols[k])
						gk += 1
				grass_mms[b_idx] = g_mm

				var f_mm := MultiMesh.new()
				f_mm.transform_format = MultiMesh.TRANSFORM_3D
				f_mm.use_colors = true
				f_mm.mesh = f_mesh
				f_mm.instance_count = f_cell_n
				var fk := 0
				for si in range(N_SLICES):
					var sd: Dictionary = slice_out[si] as Dictionary
					var fxfs: Array = sd["f_xf"][b_idx] as Array
					var fcols: Array = sd["f_col"][b_idx] as Array
					for k in range(fxfs.size()):
						var fxf_w: Transform3D = fxfs[k]
						f_mm.set_instance_transform(fk, Transform3D(fxf_w.basis, fxf_w.origin - cell_center))
						f_mm.set_instance_color(fk, fcols[k])
						fk += 1
				flower_mms[b_idx] = f_mm

		if GameConfig != null:
			f_cache[seed_key] = {
				"grass_count": wb.grass_count,
				"flower_count": wb.flower_count,
				"grass_mms": grass_mms,
				"flower_mms": flower_mms
			}
			f_order.append(seed_key)
			while f_order.size() > WorldBuilder.TERRAIN_SEED_CACHE_MAX:
				var evict_f: int = f_order.pop_front()
				f_cache.erase(evict_f)

	if wb.grass_count > 0:
		var g_mat := ShaderMaterial.new()
		g_mat.shader = load("res://shaders/stylized_grass.gdshader")
		g_mat.set_shader_parameter("is_wildflower", false)
		g_mat.set_shader_parameter("fade_start", 112.0)
		g_mat.set_shader_parameter("fade_end", 172.0)
		g_mat.set_shader_parameter("terrain_half_size", 576.0)
		if wb.biome_splatmap_a_tex != null and wb.biome_splatmap_b_tex != null:
			g_mat.set_shader_parameter("biome_splatmap_a", wb.biome_splatmap_a_tex)
			g_mat.set_shader_parameter("biome_splatmap_b", wb.biome_splatmap_b_tex)
			g_mat.set_shader_parameter("has_splatmaps", 1.0)
		if GameConfig.time_of_day == "sunset":
			g_mat.set_shader_parameter("rim_tint", Color(1.0, 0.72, 0.36))
			g_mat.set_shader_parameter("rim_strength", 0.38)
			g_mat.set_shader_parameter("wind_strength", 0.17)
		elif GameConfig.time_of_day == "twilight":
			g_mat.set_shader_parameter("rim_tint", Color(0.46, 0.74, 1.0))
			g_mat.set_shader_parameter("rim_strength", 0.34)
			g_mat.set_shader_parameter("wind_strength", 0.14)
		else:
			g_mat.set_shader_parameter("rim_tint", Color(1.0, 0.95, 0.78))
			g_mat.set_shader_parameter("rim_strength", 0.24)
			g_mat.set_shader_parameter("wind_strength", 0.15)
		wb.grass_shader_mat = g_mat

		var g_parent := Node3D.new()
		g_parent.name = "MeadowGrass"
		flora_root.add_child(g_parent)
		for cz_i in range(GRID_N):
			for cx_i in range(GRID_N):
				var b_idx := cz_i * GRID_N + cx_i
				var cell_center := Vector3(GRID_MIN + (float(cx_i) + 0.5) * GRID_CELL, 0.0, GRID_MIN + (float(cz_i) + 0.5) * GRID_CELL)
				var g_mmi := MultiMeshInstance3D.new()
				g_mmi.name = "MeadowGrassChunk_%d_%d" % [cx_i, cz_i]
				g_mmi.position = cell_center
				g_mmi.multimesh = grass_mms[b_idx] as MultiMesh
				g_mmi.material_override = g_mat
				g_mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				g_parent.add_child(g_mmi)
				wb._apply_visibility_range_recursive(g_mmi, 175.0, 26.0)
				g_mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				wb.grass_chunk_nodes.append(g_mmi)

	if wb.flower_count > 0:
		var f_mat := ShaderMaterial.new()
		f_mat.shader = load("res://shaders/stylized_grass.gdshader")
		f_mat.set_shader_parameter("is_wildflower", true)
		f_mat.set_shader_parameter("fade_start", 112.0)
		f_mat.set_shader_parameter("fade_end", 172.0)
		f_mat.set_shader_parameter("rim_tint", Color(1.0, 0.94, 0.72) if GameConfig.time_of_day != "twilight" else Color(0.58, 0.80, 1.0))
		f_mat.set_shader_parameter("rim_strength", 0.36)
		f_mat.set_shader_parameter("wind_strength", 0.14)
		f_mat.set_shader_parameter("wind_speed", 1.95)
		wb.wildflower_shader_mat = f_mat

		var f_parent := Node3D.new()
		f_parent.name = "Wildflowers"
		flora_root.add_child(f_parent)
		for cz_i in range(GRID_N):
			for cx_i in range(GRID_N):
				var b_idx := cz_i * GRID_N + cx_i
				var cell_center := Vector3(GRID_MIN + (float(cx_i) + 0.5) * GRID_CELL, 0.0, GRID_MIN + (float(cz_i) + 0.5) * GRID_CELL)
				var f_mmi := MultiMeshInstance3D.new()
				f_mmi.name = "WildflowersChunk_%d_%d" % [cx_i, cz_i]
				f_mmi.position = cell_center
				f_mmi.multimesh = flower_mms[b_idx] as MultiMesh
				f_mmi.material_override = f_mat
				f_mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				f_parent.add_child(f_mmi)
				wb._apply_visibility_range_recursive(f_mmi, 175.0, 26.0)
				f_mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				wb.wildflower_chunk_nodes.append(f_mmi)


func build_ambient_fireflies() -> void:
	var ff_root := Node3D.new()
	ff_root.name = "AmbientFireflies"
	wb.add_child(ff_root)
	wb._ambient_fireflies_root = ff_root

	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.4, 1.0])
	grad.colors = PackedColorArray([
		Color(1.0, 1.0, 1.0, 1.0),
		Color(1.0, 1.0, 1.0, 0.45),
		Color(1.0, 1.0, 1.0, 0.0)
	])
	var radial_tex := GradientTexture2D.new()
	radial_tex.width = 32
	radial_tex.height = 32
	radial_tex.fill = GradientTexture2D.FILL_RADIAL
	radial_tex.fill_from = Vector2(0.5, 0.5)
	radial_tex.fill_to = Vector2(0.5, 0.0)
	radial_tex.gradient = grad

	for poi in GameConfig.POI_LOCATIONS:
		var c: Vector3 = poi["pos"]
		var h: float = poi["height"]
		var theme: String = String(poi["theme"])
		var glow_col := Color(1.0, 0.86, 0.36) if theme in ["castle", "autumn", "oasis"] else Color(0.45, 0.96, 0.88)

		var gp := GPUParticles3D.new()
		gp.name = "Fireflies_%s" % String(poi["id"])
		gp.position = Vector3(c.x, h + 2.4, c.z)
		gp.amount = 48 if GameConfig.time_of_day == "twilight" else 28
		gp.lifetime = 5.4
		gp.preprocess = 1.5
		gp.visibility_aabb = AABB(Vector3(-28, -4, -28), Vector3(56, 12, 56))

		var pmat := ParticleProcessMaterial.new()
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pmat.emission_box_extents = Vector3(24.0, 2.8, 24.0)
		pmat.direction = Vector3(0.0, 1.0, 0.0)
		pmat.spread = 180.0
		pmat.gravity = Vector3(0.0, 0.08, 0.0)
		pmat.initial_velocity_min = 0.25
		pmat.initial_velocity_max = 0.75
		pmat.scale_min = 0.55
		pmat.scale_max = 1.25
		gp.process_material = pmat

		var qm := QuadMesh.new()
		qm.size = Vector2(0.16, 0.16)
		var mat := StandardMaterial3D.new()
		mat.albedo_color = glow_col
		mat.albedo_texture = radial_tex
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		mat.emission_enabled = false
		qm.material = mat
		gp.draw_pass_1 = qm
		gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

		ff_root.add_child(gp)
		wb.firefly_emitters.append(gp)
		wb._register_regional_particle_emitter(gp, 175.0)


func ensure_twilight_starfall() -> GPUParticles3D:
	if is_instance_valid(wb.starfall_emitter):
		return wb.starfall_emitter
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	grad.colors = PackedColorArray([Color(1.0, 1.0, 1.0, 1.0), Color(0.75, 0.90, 1.0, 0.45), Color(0.5, 0.7, 1.0, 0.0)])
	var rtex := GradientTexture2D.new()
	rtex.width = 32
	rtex.height = 32
	rtex.fill = GradientTexture2D.FILL_RADIAL
	rtex.fill_from = Vector2(0.5, 0.5)
	rtex.fill_to = Vector2(0.5, 0.0)
	rtex.gradient = grad

	var sp := GPUParticles3D.new()
	sp.name = "TwilightStarfall"
	sp.position = Vector3(0.0, 52.0, 0.0)
	sp.amount = 65
	sp.lifetime = 6.5
	sp.preprocess = 2.0
	sp.visibility_aabb = AABB(Vector3(-440, -55, -440), Vector3(880, 90, 880))

	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(410.0, 14.0, 410.0)
	pmat.direction = Vector3(0.35, -1.0, 0.25)
	pmat.spread = 16.0
	pmat.gravity = Vector3(0.0, -0.45, 0.0)
	pmat.initial_velocity_min = 2.2
	pmat.initial_velocity_max = 5.4
	pmat.scale_min = 0.65
	pmat.scale_max = 1.45
	sp.process_material = pmat

	var qm := QuadMesh.new()
	qm.size = Vector2(0.32, 0.32)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.62, 0.88, 1.0)
	mat.albedo_texture = rtex
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	qm.material = mat
	sp.draw_pass_1 = qm
	sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wb.add_child(sp)
	wb.starfall_emitter = sp
	wb._register_regional_particle_emitter(sp, 640.0)
	return wb.starfall_emitter


func build_twilight_starfall() -> void:
	wb.starfall_emitter = null
	if GameConfig.time_of_day != "twilight":
		return
	ensure_twilight_starfall()


func apply_tod_fireflies_and_starfall(tod: String) -> void:
	var is_twilight := (tod == "twilight")
	var is_dusk := (tod == "twilight" or tod == "sunset")
	if is_twilight:
		var sp := ensure_twilight_starfall()
		if is_instance_valid(sp):
			sp.visible = true
			sp.emitting = true
	elif is_instance_valid(wb.starfall_emitter):
		wb.starfall_emitter.visible = false
		wb.starfall_emitter.emitting = false

	if is_instance_valid(wb._ambient_fireflies_root):
		wb._ambient_fireflies_root.visible = is_dusk
	for gp_raw in wb.firefly_emitters:
		if is_instance_valid(gp_raw) and gp_raw is GPUParticles3D:
			var gp := gp_raw as GPUParticles3D
			gp.visible = is_dusk
			gp.emitting = is_dusk
			gp.amount = 48 if is_twilight else 28

	if wb._firefly_glade_mat != null:
		wb._firefly_glade_mat.albedo_color = Color(0.98, 0.96, 0.56) if is_dusk else Color(1.0, 0.95, 0.72)
		wb._firefly_glade_mat.emission = Color(0.86, 1.0, 0.44) if is_twilight else Color(1.0, 0.88, 0.42)
		wb._firefly_glade_mat.emission_energy_multiplier = 3.8 if is_twilight else (2.4 if tod == "sunset" else 1.2)
	if is_instance_valid(wb._firefly_glades_root):
		wb._firefly_glades_root.visible = is_dusk
		for ch in wb._firefly_glades_root.get_children():
			var em := ch as GPUParticles3D
			if is_instance_valid(em):
				em.visible = is_dusk
				em.emitting = is_dusk
				em.amount = 24 if is_twilight else (18 if tod == "sunset" else 12)
	wb._update_regional_particle_culling()


const VIADUCT_PIER_X: float = 6.15
const VIADUCT_PIER_W: float = 2.06
## Underside of the arch model, from the pier inwards, as [outer point, inner point] in segment space (x, y).
const VIADUCT_ARCH_SPANS: Array = [
	[Vector2(5.12, 1.80), Vector2(4.24, 3.50)],
	[Vector2(4.24, 3.50), Vector2(3.03, 4.50)],
	[Vector2(3.03, 4.50), Vector2(1.90, 5.00)],
]


func build_spirit_express_viaduct() -> void:
	wb.viaduct_arch_count = 0
	var samples := wb.VIADUCT_RING_SAMPLES
	var deck_local_y := wb.VIADUCT_DECK_LOCAL_Y
	wb._viaduct_deck_heights.resize(samples)
	var r := wb.spirit_express_orbit_radius
	for i in range(samples):
		var ang := (float(i) / float(samples)) * TAU
		var vx := cos(ang) * r
		var vz := sin(ang) * r
		var gy := maxf(TerrainMath.get_height(vx, vz), GameConfig.WATER_LEVEL + 0.4)
		wb._viaduct_deck_heights[i] = gy + deck_local_y

	for _pass in range(6):
		var tmp := PackedFloat32Array()
		tmp.resize(samples)
		for i in range(samples):
			var prev_h := wb._viaduct_deck_heights[(i + samples - 1) % samples]
			var cur_h := wb._viaduct_deck_heights[i]
			var next_h := wb._viaduct_deck_heights[(i + 1) % samples]
			tmp[i] = prev_h * 0.25 + cur_h * 0.50 + next_h * 0.25
		wb._viaduct_deck_heights = tmp

	for i in range(samples):
		var ang := (float(i) / float(samples)) * TAU
		var vx := cos(ang) * r
		var vz := sin(ang) * r
		var gy := TerrainMath.get_height(vx, vz)
		wb._viaduct_deck_heights[i] = maxf(wb._viaduct_deck_heights[i], maxf(gy + 4.4, GameConfig.WATER_LEVEL + 6.2))

	var viaduct_root := Node3D.new()
	viaduct_root.name = "SpiritExpressViaductRing"
	wb.add_child(viaduct_root)

	var arch_path := "res://assets/models/custom/ghibli_viaduct_arch_segment.glb"
	var arch_ps: PackedScene = load(arch_path) if ResourceLoader.exists(arch_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.62, 0.59, 0.52)
	stone_mat.roughness = 0.86
	var timber_mat := StandardMaterial3D.new()
	timber_mat.albedo_color = Color(0.42, 0.28, 0.16)
	timber_mat.roughness = 0.78

	var chord_len := 2.0 * r * sin(PI / float(samples))
	var scale_x := maxf(1.015, (chord_len + 0.24) / 14.0)

	var fb_deck_mesh: BoxMesh = null
	var fb_pier_mesh: BoxMesh = null
	if arch_ps == null:
		fb_deck_mesh = BoxMesh.new()
		fb_deck_mesh.size = Vector3(14.0, 0.9, 4.2)
		fb_deck_mesh.material = stone_mat
		fb_pier_mesh = BoxMesh.new()
		fb_pier_mesh.size = Vector3(2.4, 9.7, 3.8)
		fb_pier_mesh.material = stone_mat

	var arch_entries := wb._extract_glb_mesh_entries(arch_path)
	wb.viaduct_multimesh_count = 0
	var viaduct_octants: Array = []
	for _oi in range(8):
		viaduct_octants.append([] as Array[Transform3D])

	var ring_sb := StaticBody3D.new()
	ring_sb.name = "ViaductRingCollision"
	viaduct_root.add_child(ring_sb)
	wb.viaduct_collider_body_count = 1
	var shared_deck_box := BoxShape3D.new()
	shared_deck_box.size = Vector3(14.28, 0.55, 4.20)
	# Every arch ends in half a pier on both sides (x 5.12..7.18), and the arch curves in from y 1.8 to the deck
	var arch_shapes: Array[ConvexPolygonShape3D] = []
	for side_x in [-1.0, 1.0]:
		for span in VIADUCT_ARCH_SPANS:
			var pts := PackedVector3Array()
			for z in [-2.10, 2.10]:
				pts.append(Vector3(side_x * span[0].x, span[0].y, z))
				pts.append(Vector3(side_x * span[1].x, span[1].y, z))
				pts.append(Vector3(side_x * span[0].x, 5.70, z))
				pts.append(Vector3(side_x * span[1].x, 5.70, z))
			var arch_shape := ConvexPolygonShape3D.new()
			arch_shape.points = pts
			arch_shapes.append(arch_shape)

	for i in range(samples):
		var ang := (float(i) / float(samples)) * TAU
		var ang_prev := (float((i + samples - 1) % samples) / float(samples)) * TAU
		var ang_next := (float((i + 1) % samples) / float(samples)) * TAU
		var deck_y := wb._viaduct_deck_heights[i]
		var base_y := deck_y - deck_local_y
		var pos_cur := Vector3(cos(ang) * r, base_y, sin(ang) * r)
		var pos_prev := Vector3(cos(ang_prev) * r, wb._viaduct_deck_heights[(i + samples - 1) % samples] - deck_local_y, sin(ang_prev) * r)
		var pos_next := Vector3(cos(ang_next) * r, wb._viaduct_deck_heights[(i + 1) % samples] - deck_local_y, sin(ang_next) * r)

		var tang_3d := (pos_next - pos_prev).normalized()
		var side_3d := tang_3d.cross(Vector3.UP).normalized()
		var up_3d := side_3d.cross(tang_3d).normalized()
		var seg_xf := Transform3D(Basis(tang_3d, up_3d, side_3d), pos_cur)

		if not arch_entries.is_empty():
			var oct_i: int = clampi(int(floorf((float(i) / float(samples)) * 8.0)), 0, 7)
			(viaduct_octants[oct_i] as Array).append(seg_xf)
		else:
			var seg_node := Node3D.new()
			seg_node.name = "ViaductArch_%d" % i
			seg_node.transform = seg_xf
			viaduct_root.add_child(seg_node)
			var dmi := MeshInstance3D.new()
			dmi.mesh = fb_deck_mesh
			dmi.position = Vector3(0.0, deck_local_y - 0.45, 0.0)
			dmi.scale = Vector3(scale_x, 1.0, 1.0)
			seg_node.add_child(dmi)
			var pmi := MeshInstance3D.new()
			pmi.mesh = fb_pier_mesh
			pmi.position = Vector3(-5.97, 1.15, 0.0)
			seg_node.add_child(pmi)

		var deck_cs := CollisionShape3D.new()
		deck_cs.shape = shared_deck_box
		deck_cs.transform = seg_xf * Transform3D(Basis.IDENTITY, Vector3(0.0, 5.925, 0.0))
		ring_sb.add_child(deck_cs)
		for arch_shape in arch_shapes:
			var arch_cs := CollisionShape3D.new()
			arch_cs.shape = arch_shape
			arch_cs.transform = seg_xf
			ring_sb.add_child(arch_cs)
		for side_x in [-1.0, 1.0]:
			# The model's pier stops at y -3.5: over deep ground carry both the stone and its collider down to the bed
			var foot: Vector3 = seg_xf * Vector3(VIADUCT_PIER_X * side_x, -3.4, 0.0)
			var ext_h: float = maxf(0.0, foot.y + 0.2 - TerrainMath.get_height(foot.x, foot.z)) + 1.6
			var pier_bottom := -3.5
			if ext_h > 1.6:
				pier_bottom = -3.4 - ext_h
				if not arch_entries.is_empty():
					var ext_m := BoxMesh.new()
					ext_m.size = Vector3(VIADUCT_PIER_W, ext_h, 4.10)
					ext_m.material = stone_mat
					var ext_mi := MeshInstance3D.new()
					ext_mi.mesh = ext_m
					ext_mi.transform = seg_xf * Transform3D(Basis.IDENTITY, Vector3(VIADUCT_PIER_X * side_x, -3.4 - ext_h * 0.5, 0.0))
					viaduct_root.add_child(ext_mi)
			var pier_box := BoxShape3D.new()
			pier_box.size = Vector3(VIADUCT_PIER_W, 5.8 - pier_bottom, 4.20)
			var pier_cs := CollisionShape3D.new()
			pier_cs.shape = pier_box
			pier_cs.transform = seg_xf * Transform3D(Basis.IDENTITY, Vector3(VIADUCT_PIER_X * side_x, (5.8 + pier_bottom) * 0.5, 0.0))
			ring_sb.add_child(pier_cs)
		wb.viaduct_arch_count += 1

	if not arch_entries.is_empty():
		var vmm_root := Node3D.new()
		vmm_root.name = "ViaductMultiMeshChunks"
		viaduct_root.add_child(vmm_root)
		for oct_i in range(8):
			var oct_xfs: Array = viaduct_octants[oct_i] as Array
			if oct_xfs.is_empty():
				continue
			var c_sum := Vector3.ZERO
			for xf_o in oct_xfs:
				c_sum += (xf_o as Transform3D).origin
			var oct_origin := c_sum / float(oct_xfs.size())
			var inv_oct := Transform3D(Basis.IDENTITY, -oct_origin)
			for ei in range(arch_entries.size()):
				var entry: Dictionary = arch_entries[ei]
				var msh: Mesh = entry["mesh"] as Mesh
				var loc_xf: Transform3D = entry["xform"] as Transform3D
				if msh == null:
					continue
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = msh
				mm.instance_count = oct_xfs.size()
				for ii in range(oct_xfs.size()):
					mm.set_instance_transform(ii, inv_oct * ((oct_xfs[ii] as Transform3D) * loc_xf))
				var mmi := MultiMeshInstance3D.new()
				mmi.name = "ViaductOctantMM_%d_%d" % [oct_i, ei]
				mmi.multimesh = mm
				mmi.position = oct_origin
				mmi.visibility_range_end = 390.0
				mmi.visibility_range_end_margin = 45.0
				var needs_fb := false
				for si in range(msh.get_surface_count()):
					if msh.surface_get_material(si) == null:
						needs_fb = true
						break
				if needs_fb:
					mmi.material_override = stone_mat
				vmm_root.add_child(mmi)
				wb.viaduct_multimesh_count += 1
				wb._culled_mesh_count += 1

	var st_ang := atan2(wb.clockwork_station_node.position.z, wb.clockwork_station_node.position.x) if is_instance_valid(wb.clockwork_station_node) else atan2(34.0, -104.0)
	var ramp_angles := [st_ang - 0.05, -1.52, 0.12, 1.56]  # beside the station, not through it
	for ri in range(ramp_angles.size()):
		var ra: float = float(ramp_angles[ri])
		var out_n := Vector3(cos(ra), 0.0, sin(ra))
		var tang_n := Vector3(-sin(ra), 0.0, cos(ra))
		var deck_y := wb.get_viaduct_deck_y(ra)
		var top_pt := out_n * (r + 2.35) + Vector3(0.0, deck_y, 0.0)
		var foot_2d := Vector2(top_pt.x, top_pt.z) + Vector2(out_n.x, out_n.z) * 14.5
		var foot_y := TerrainMath.get_height(foot_2d.x, foot_2d.y)
		if foot_y < GameConfig.WATER_LEVEL + 0.5:
			foot_2d = Vector2(top_pt.x, top_pt.z) - Vector2(out_n.x, out_n.z) * 14.5
			foot_y = maxf(TerrainMath.get_height(foot_2d.x, foot_2d.y), GameConfig.WATER_LEVEL + 0.5)
		var bot_pt := Vector3(foot_2d.x, foot_y, foot_2d.y)

		var ramp_holder := Node3D.new()
		ramp_holder.name = "ViaductBoardingRamp_%d" % ri
		viaduct_root.add_child(ramp_holder)
		var rsb := StaticBody3D.new()
		wb._add_ramp_collider(rsb, bot_pt, top_pt, 3.2, 0.42)
		# Landing between the ramp and the deck: it starts where the ramp ends, or its edge is a step in the ramp
		wb._add_box_collider(rsb, Vector3(top_pt.x - out_n.x * 1.7, deck_y - 0.22, top_pt.z - out_n.z * 1.7), Vector3(3.4, 0.44, 3.2), Vector3(0.0, -rad_to_deg(ra), 0.0))
		ramp_holder.add_child(rsb)

		var rdiff := top_pt - bot_pt
		var rlen := rdiff.length()
		var rdir := rdiff / maxf(0.1, rlen)
		var rright := Vector3.UP.cross(rdir).normalized()
		var rup := rdir.cross(rright).normalized()
		var vis_m := BoxMesh.new()
		vis_m.size = Vector3(3.1, 0.42, rlen + 0.35)
		vis_m.material = timber_mat
		var vis_mi := MeshInstance3D.new()
		vis_mi.mesh = vis_m
		vis_mi.transform = Transform3D(Basis(rright, rup, rdir), (bot_pt + top_pt) * 0.5 - rup * 0.22)
		ramp_holder.add_child(vis_mi)

		var sup_h := maxf(1.0, deck_y - TerrainMath.get_height(top_pt.x, top_pt.z) + 1.0)
		var sup_m := BoxMesh.new()
		sup_m.size = Vector3(2.8, sup_h, 2.2)
		sup_m.material = stone_mat
		var sup_mi := MeshInstance3D.new()
		sup_mi.mesh = sup_m
		sup_mi.position = Vector3(top_pt.x, deck_y - sup_h * 0.5 - 0.2, top_pt.z)
		sup_mi.rotation.y = atan2(tang_n.x, tang_n.z)
		ramp_holder.add_child(sup_mi)
		# Its collider stays below the sloping ramp, so nobody trips over it on the way up
		var sup_col_h := sup_h - 0.95
		if sup_col_h > 0.4:
			wb._add_box_collider(rsb, Vector3(top_pt.x, deck_y - 1.15 - sup_col_h * 0.5, top_pt.z), Vector3(2.8, sup_col_h, 2.2), Vector3(0.0, rad_to_deg(sup_mi.rotation.y), 0.0))


func _spawn_cloud_cluster(parent: Node3D, cl_name: String, pos: Vector3, rot_y: float, sph: SphereMesh, c_shader_mat: ShaderMaterial, puff_xfs: Array[Transform3D]) -> Node3D:
	var cl := Node3D.new()
	cl.name = cl_name
	cl.position = pos
	cl.rotation.y = rot_y
	parent.add_child(cl)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = sph
	mm.instance_count = puff_xfs.size()
	for i in range(puff_xfs.size()):
		mm.set_instance_transform(i, puff_xfs[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.name = cl_name + "_Puffs"
	mmi.multimesh = mm
	if c_shader_mat != null:
		mmi.material_override = c_shader_mat
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = 0.0
	cl.add_child(mmi)
	return cl


func build_sky_clouds() -> void:
	var cloud_root := Node3D.new()
	cloud_root.name = "DriftingSkyClouds"
	wb.add_child(cloud_root)
	wb._sky_clouds.clear()
	wb.cloud_count = 0

	var tod := wb._normalize_tod_id(GameConfig.time_of_day)
	var sph := SphereMesh.new()
	sph.radial_segments = 24
	sph.rings = 14
	sph.radius = 1.0
	sph.height = 2.0

	var c_shader_mat: ShaderMaterial = null
	wb._cloud_shader_mat = null
	wb._cloud_fallback_mat = null
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_sky_cloud.gdshader"):
		c_shader_mat = ShaderMaterial.new()
		c_shader_mat.shader = load("res://shaders/ghibli_sky_cloud.gdshader") as Shader
		c_shader_mat.set_shader_parameter("billow_amp", 0.030)
		c_shader_mat.set_shader_parameter("billow_speed", 0.18)
		c_shader_mat.set_shader_parameter("rim_strength", 0.40)
		wb._cloud_shader_mat = c_shader_mat
	else:
		var cmat := StandardMaterial3D.new()
		cmat.roughness = 1.0
		cmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sph.material = cmat
		wb._cloud_fallback_mat = cmat
	wb._apply_tod_clouds(tod)

	# Layer 1: Grand horizon ring of 22 towering billowing Ghibli cumulus banks (always visible from every ground vista!)
	var ring_count := 22
	for i in range(ring_count):
		var base_ang := (float(i) / float(ring_count)) * TAU + wb._rng.randf_range(-0.11, 0.11)
		var orad := wb._rng.randf_range(565.0, 725.0)
		var cy := wb._rng.randf_range(64.0, 102.0)
		var pos := Vector3(cos(base_ang) * orad, cy, sin(base_ang) * orad)
		var puff_xfs: Array[Transform3D] = []
		var base_puffs := wb._rng.randi_range(5, 7)
		for p in range(base_puffs):
			var frac := (float(p) - float(base_puffs - 1) * 0.5)
			var px := frac * wb._rng.randf_range(28.0, 42.0)
			var py := wb._rng.randf_range(-6.0, 10.0)
			var pz := wb._rng.randf_range(-18.0, 18.0)
			var rx := wb._rng.randf_range(40.0, 68.0)
			var ry := wb._rng.randf_range(22.0, 36.0)
			var rz := rx * wb._rng.randf_range(0.68, 0.96)
			puff_xfs.append(Transform3D(Basis.IDENTITY.scaled(Vector3(rx, ry, rz)), Vector3(px, py, pz)))
		var mid_puffs := wb._rng.randi_range(3, 5)
		for mp in range(mid_puffs):
			var frac_m := (float(mp) - float(mid_puffs - 1) * 0.5)
			var m_rad := wb._rng.randf_range(34.0, 56.0)
			var m_pos := Vector3(frac_m * wb._rng.randf_range(20.0, 34.0), wb._rng.randf_range(18.0, 38.0), wb._rng.randf_range(-14.0, 14.0))
			puff_xfs.append(Transform3D(Basis.IDENTITY.scaled(Vector3(m_rad, wb._rng.randf_range(28.0, 46.0), m_rad * 0.85)), m_pos))
		var crown_puffs := wb._rng.randi_range(2, 3)
		for cp in range(crown_puffs):
			var c_rad := wb._rng.randf_range(26.0, 44.0)
			var c_pos := Vector3(wb._rng.randf_range(-34.0, 34.0), wb._rng.randf_range(42.0, 72.0), wb._rng.randf_range(-12.0, 12.0))
			puff_xfs.append(Transform3D(Basis.IDENTITY.scaled(Vector3(c_rad, wb._rng.randf_range(26.0, 44.0), c_rad * 0.86)), c_pos))
		var cl := _spawn_cloud_cluster(cloud_root, "SkyCloud_%d" % wb.cloud_count, pos, -base_ang + PI * 0.5, sph, c_shader_mat, puff_xfs)
		wb._sky_clouds.append({
			"node": cl,
			"speed": 1.0,
			"orbit_radius": orad,
			"orbit_angle": base_ang,
			"orbit_speed": wb._rng.randf_range(0.0016, 0.0032),
		})
		wb.cloud_count += 1

	# Layer 2: 28 soft drifting mid-sky cumulus clouds cruising overhead
	for _j in range(28):
		var cx := wb._rng.randf_range(-520.0, 520.0)
		var cz := wb._rng.randf_range(-500.0, 500.0)
		var cy := wb._rng.randf_range(88.0, 142.0)
		var puff_xfs: Array[Transform3D] = []
		var base_puffs := wb._rng.randi_range(4, 6)
		for p in range(base_puffs):
			var frac := (float(p) - float(base_puffs - 1) * 0.5)
			var rx := wb._rng.randf_range(16.0, 28.0)
			var p_pos := Vector3(frac * wb._rng.randf_range(12.0, 18.0), wb._rng.randf_range(-2.5, 4.5), wb._rng.randf_range(-8.0, 8.0))
			puff_xfs.append(Transform3D(Basis.IDENTITY.scaled(Vector3(rx, wb._rng.randf_range(8.5, 14.5), rx * wb._rng.randf_range(0.76, 1.04))), p_pos))
		var crown_puffs := wb._rng.randi_range(2, 3)
		for _cp in range(crown_puffs):
			var c_rad := wb._rng.randf_range(13.0, 22.0)
			var c_pos := Vector3(wb._rng.randf_range(-14.0, 14.0), wb._rng.randf_range(7.0, 16.0), wb._rng.randf_range(-6.0, 6.0))
			puff_xfs.append(Transform3D(Basis.IDENTITY.scaled(Vector3(c_rad, wb._rng.randf_range(10.5, 18.0), c_rad * 0.88)), c_pos))
		var cl := _spawn_cloud_cluster(cloud_root, "SkyCloud_%d" % wb.cloud_count, Vector3(cx, cy, cz), wb._rng.randf_range(0.0, TAU), sph, c_shader_mat, puff_xfs)
		wb._sky_clouds.append({"node": cl, "speed": wb._rng.randf_range(1.4, 3.2)})
		wb.cloud_count += 1


func build_autumn_leaves() -> void:
	var sunstone: Vector3 = GameConfig.POI_LOCATIONS[2]["pos"]
	var sun_h := TerrainMath.get_height(sunstone.x, sunstone.z)
	wb.autumn_leaves_emitter = GPUParticles3D.new()
	wb.autumn_leaves_emitter.name = "SunstoneAutumnLeaves"
	wb.autumn_leaves_emitter.position = Vector3(sunstone.x, sun_h + 10.5, sunstone.z)
	wb.autumn_leaves_emitter.amount = 64
	wb.autumn_leaves_emitter.lifetime = 6.2
	wb.autumn_leaves_emitter.preprocess = 2.0
	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(26.0, 1.5, 26.0)
	pmat.direction = Vector3(0.45, -1.0, 0.25)
	pmat.spread = 28.0
	pmat.gravity = Vector3(0.18, -0.85, 0.10)
	pmat.initial_velocity_min = 0.65
	pmat.initial_velocity_max = 1.45
	pmat.angular_velocity_min = -48.0
	pmat.angular_velocity_max = 48.0
	pmat.scale_min = 0.7
	pmat.scale_max = 1.35
	var cgrad := Gradient.new()
	cgrad.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	cgrad.colors = PackedColorArray([Color(1.0, 0.72, 0.18, 0.95), Color(0.95, 0.36, 0.14, 0.92), Color(0.95, 0.36, 0.14, 0.0)])
	var ctex := GradientTexture1D.new()
	ctex.gradient = cgrad
	pmat.color_ramp = ctex
	wb.autumn_leaves_emitter.process_material = pmat

	var lmesh := QuadMesh.new()
	lmesh.size = Vector2(0.24, 0.14)
	var lmat := StandardMaterial3D.new()
	lmat.albedo_color = Color(1.0, 0.62, 0.18)
	lmat.roughness = 0.65
	lmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	lmat.vertex_color_use_as_albedo = true
	lmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	lmesh.material = lmat
	wb.autumn_leaves_emitter.draw_pass_1 = lmesh
	wb.autumn_leaves_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wb.add_child(wb.autumn_leaves_emitter)
	wb._register_regional_particle_emitter(wb.autumn_leaves_emitter, 175.0)


func build_poi_weather_effects() -> void:
	var highland: Vector3 = GameConfig.POI_LOCATIONS[3]["pos"]
	var high_h := TerrainMath.get_height(highland.x, highland.z)
	wb.sakura_petals_emitter = GPUParticles3D.new()
	wb.sakura_petals_emitter.name = "HighlandSakuraPetals"
	wb.sakura_petals_emitter.position = Vector3(highland.x, high_h + 11.5, highland.z)
	wb.sakura_petals_emitter.amount = 60
	wb.sakura_petals_emitter.lifetime = 6.5
	wb.sakura_petals_emitter.preprocess = 2.0
	var spmat := ParticleProcessMaterial.new()
	spmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	spmat.emission_box_extents = Vector3(28.0, 1.5, 28.0)
	spmat.direction = Vector3(0.42, -1.0, 0.30)
	spmat.spread = 32.0
	spmat.gravity = Vector3(0.14, -0.58, 0.12)
	spmat.initial_velocity_min = 0.55
	spmat.initial_velocity_max = 1.25
	spmat.angular_velocity_min = -55.0
	spmat.angular_velocity_max = 55.0
	spmat.scale_min = 0.7
	spmat.scale_max = 1.3
	var sgrad := Gradient.new()
	sgrad.offsets = PackedFloat32Array([0.0, 0.6, 1.0])
	sgrad.colors = PackedColorArray([Color(1.0, 0.74, 0.88, 0.96), Color(1.0, 0.88, 0.95, 0.90), Color(1.0, 0.78, 0.90, 0.0)])
	var stex := GradientTexture1D.new()
	stex.gradient = sgrad
	spmat.color_ramp = stex
	wb.sakura_petals_emitter.process_material = spmat
	var smesh := QuadMesh.new()
	smesh.size = Vector2(0.22, 0.14)
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(1.0, 0.76, 0.88)
	smat.emission_enabled = true
	smat.emission = Color(1.0, 0.68, 0.84)
	smat.emission_energy_multiplier = 0.55
	smat.cull_mode = BaseMaterial3D.CULL_DISABLED
	smat.vertex_color_use_as_albedo = true
	smat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	smesh.material = smat
	wb.sakura_petals_emitter.draw_pass_1 = smesh
	wb.sakura_petals_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wb.add_child(wb.sakura_petals_emitter)
	wb._register_regional_particle_emitter(wb.sakura_petals_emitter, 175.0)

	var timber: Vector3 = GameConfig.POI_LOCATIONS[1]["pos"]
	var tim_h := TerrainMath.get_height(timber.x, timber.z)
	wb.highland_snow_emitter = GPUParticles3D.new()
	wb.highland_snow_emitter.name = "TimberAlpineSnow"
	wb.highland_snow_emitter.position = Vector3(timber.x, tim_h + 12.5, timber.z)
	wb.highland_snow_emitter.amount = 64
	wb.highland_snow_emitter.lifetime = 6.8
	wb.highland_snow_emitter.preprocess = 2.0
	var snmat := ParticleProcessMaterial.new()
	snmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	snmat.emission_box_extents = Vector3(28.0, 1.5, 28.0)
	snmat.direction = Vector3(-0.22, -1.0, 0.25)
	snmat.spread = 26.0
	snmat.gravity = Vector3(-0.08, -0.52, 0.08)
	snmat.initial_velocity_min = 0.45
	snmat.initial_velocity_max = 1.1
	snmat.scale_min = 0.65
	snmat.scale_max = 1.25
	wb.highland_snow_emitter.process_material = snmat
	var snmesh := SphereMesh.new()
	snmesh.radius = 0.075
	snmesh.height = 0.15
	var snm := StandardMaterial3D.new()
	snm.albedo_color = Color(0.84, 0.96, 1.0)
	snm.emission_enabled = true
	snm.emission = Color(0.62, 0.92, 1.0)
	snm.emission_energy_multiplier = 1.6
	snm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	snmesh.material = snm
	wb.highland_snow_emitter.draw_pass_1 = snmesh
	wb.highland_snow_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wb.add_child(wb.highland_snow_emitter)
	wb._register_regional_particle_emitter(wb.highland_snow_emitter, 175.0)

	var crown: Vector3 = GameConfig.POI_LOCATIONS[0]["pos"]
	var crown_h := TerrainMath.get_height(crown.x, crown.z)
	wb.dandelion_fluff_emitter = GPUParticles3D.new()
	wb.dandelion_fluff_emitter.name = "GhibliMeadowDandelionFluff"
	wb.dandelion_fluff_emitter.position = Vector3(crown.x, crown_h + 5.2, crown.z)
	wb.dandelion_fluff_emitter.amount = 54
	wb.dandelion_fluff_emitter.lifetime = 8.5
	wb.dandelion_fluff_emitter.preprocess = 2.5
	var dfmat := ParticleProcessMaterial.new()
	dfmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	dfmat.emission_box_extents = Vector3(54.0, 3.6, 54.0)
	dfmat.direction = Vector3(0.85, 0.14, 0.36)
	dfmat.spread = 36.0
	dfmat.gravity = Vector3(0.16, 0.03, 0.08)
	dfmat.initial_velocity_min = 0.45
	dfmat.initial_velocity_max = 1.15
	dfmat.turbulence_enabled = true
	dfmat.turbulence_noise_strength = 0.65
	dfmat.turbulence_noise_scale = 2.4
	dfmat.scale_min = 0.65
	dfmat.scale_max = 1.25
	var dgrad := Gradient.new()
	dgrad.offsets = PackedFloat32Array([0.0, 0.25, 0.80, 1.0])
	var fluff_col := Color(0.76, 0.96, 1.0, 0.85) if GameConfig.time_of_day == "twilight" else Color(1.0, 0.98, 0.88, 0.86)
	dgrad.colors = PackedColorArray([
		Color(fluff_col.r, fluff_col.g, fluff_col.b, 0.0),
		fluff_col,
		fluff_col,
		Color(fluff_col.r, fluff_col.g, fluff_col.b, 0.0),
	])
	var dtex := GradientTexture1D.new()
	dtex.gradient = dgrad
	dfmat.color_ramp = dtex
	wb.dandelion_fluff_emitter.process_material = dfmat
	var dfmesh := SphereMesh.new()
	dfmesh.radius = 0.048
	dfmesh.height = 0.096
	dfmesh.radial_segments = 8
	dfmesh.rings = 4
	var dfm := StandardMaterial3D.new()
	dfm.albedo_color = fluff_col
	dfm.emission_enabled = true
	dfm.emission = Color(1.0, 0.94, 0.72) if GameConfig.time_of_day != "twilight" else Color(0.62, 0.92, 1.0)
	dfm.emission_energy_multiplier = 0.95 if GameConfig.time_of_day != "twilight" else 1.45
	dfm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dfm.vertex_color_use_as_albedo = true
	dfm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dfmesh.material = dfm
	wb.dandelion_fluff_emitter.draw_pass_1 = dfmesh
	wb.dandelion_fluff_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wb.add_child(wb.dandelion_fluff_emitter)
	wb._register_regional_particle_emitter(wb.dandelion_fluff_emitter, 175.0)


func apply_tod_sunshafts(tod: String) -> void:
	for entry in wb._sun_shaft_entries:
		var mat: ShaderMaterial = entry.get("mat") as ShaderMaterial
		if mat == null:
			continue
		var is_crown: bool = bool(entry.get("is_crown", false))
		var col := Color(1.0, 0.92, 0.58) if is_crown else Color(0.96, 0.90, 0.66)
		if tod == "sunset":
			col = Color(1.0, 0.70, 0.34)
		elif tod == "twilight":
			col = Color(0.58, 0.74, 1.0)
		mat.set_shader_parameter("ray_color", col)


func build_poi_sunshafts() -> void:
	var shaft_root := Node3D.new()
	shaft_root.name = "POISunShafts"
	wb.add_child(shaft_root)
	wb.sunshaft_count = 0
	wb._sun_shaft_entries.clear()

	var shader := load("res://shaders/sun_shaft.gdshader") as Shader
	if shader == null:
		return

	var cyl := CylinderMesh.new()
	cyl.top_radius = 1.6
	cyl.bottom_radius = 5.4
	cyl.height = 36.0
	cyl.radial_segments = 24
	cyl.rings = 2
	cyl.cap_top = false
	cyl.cap_bottom = false

	for idx in range(GameConfig.POI_LOCATIONS.size()):
		var poi: Dictionary = GameConfig.POI_LOCATIONS[idx]
		var c: Vector3 = poi["pos"]
		var h: float = float(poi["height"])
		var is_crown := (idx == 0)
		var count := 3 if is_crown else 1
		for k in range(count):
			var mat := ShaderMaterial.new()
			mat.shader = shader
			mat.set_shader_parameter("ray_intensity", 0.095 if is_crown else 0.070)
			wb._sun_shaft_entries.append({"mat": mat, "is_crown": is_crown})

			var mi := MeshInstance3D.new()
			mi.name = "SunShaft_%s_%d" % [String(poi["id"]), k]
			mi.mesh = cyl
			mi.material_override = mat
			var off_x := (float(k) - 1.0) * 5.8 if is_crown else 0.0
			var off_z := (float(k % 2) - 0.5) * 4.5 if is_crown else 0.0
			mi.position = Vector3(c.x + off_x, h + 16.5, c.z + off_z)
			mi.rotation_degrees = Vector3(-22.0, 32.0, 12.0)
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			shaft_root.add_child(mi)
			wb.sunshaft_count += 1
	apply_tod_sunshafts(wb._normalize_tod_id(GameConfig.time_of_day))


func build_moon_flowers_and_village_lanterns() -> void:
	var mf_root := Node3D.new()
	mf_root.name = "GhibliMoonFlowersAndLanterns"
	wb.add_child(mf_root)
	wb.moon_flower_count = 0
	wb.village_lantern_count = 0
	wb._village_lantern_lights.clear()
	wb._moon_flower_lights.clear()
	wb._moon_flower_petal_mats.clear()

	var tod := GameConfig.time_of_day
	var is_dusk := (tod == "sunset" or tod == "twilight")
	var flower_em := 2.4 if tod == "twilight" else (1.55 if tod == "sunset" else 0.72)

	var stem_mat := StandardMaterial3D.new()
	stem_mat.albedo_color = Color(0.24, 0.54, 0.30)
	stem_mat.roughness = 0.78

	var palette := [
		Color(0.56, 0.94, 0.98),
		Color(1.0, 0.84, 0.46),
		Color(1.0, 0.68, 0.84),
	]
	var petal_mats: Array[StandardMaterial3D] = []
	for col in palette:
		var pm := StandardMaterial3D.new()
		pm.albedo_color = col
		pm.roughness = 0.42
		pm.emission_enabled = true
		pm.emission = col
		pm.emission_energy_multiplier = flower_em
		petal_mats.append(pm)
		wb._moon_flower_petal_mats.append(pm)

	var stem_mesh := CylinderMesh.new()
	stem_mesh.top_radius = 0.025
	stem_mesh.bottom_radius = 0.04
	stem_mesh.height = 0.42
	stem_mesh.radial_segments = 6
	stem_mesh.material = stem_mat

	var blossom_mesh := SphereMesh.new()
	blossom_mesh.radius = 0.13
	blossom_mesh.height = 0.18
	blossom_mesh.radial_segments = 10
	blossom_mesh.rings = 6

	var flower_anchors := [
		Vector2(30.0, 22.0), Vector2(-36.0, 6.0), Vector2(18.0, 32.0), Vector2(-16.0, -33.0),
		Vector2(25.0, -35.0), Vector2(31.0, -41.0), Vector2(-53.0, 23.0), Vector2(-59.0, 29.0),
		Vector2(-11.0, -21.0), Vector2(-17.0, -27.0), Vector2(51.0, -45.0), Vector2(57.0, -51.0),
		Vector2(-68.0, -68.0), Vector2(-78.0, -78.0), Vector2(78.0, -42.0), Vector2(92.0, -54.0),
		Vector2(-34.0, 78.0), Vector2(-46.0, 92.0),
	]
	var planter_stone_mat := StandardMaterial3D.new()
	planter_stone_mat.albedo_color = Color(0.56, 0.53, 0.47)
	planter_stone_mat.roughness = 0.86
	var planter_soil_mat := StandardMaterial3D.new()
	planter_soil_mat.albedo_color = Color(0.24, 0.16, 0.10)
	planter_soil_mat.roughness = 0.94
	var planter_rim_mesh := CylinderMesh.new()
	planter_rim_mesh.top_radius = 0.48
	planter_rim_mesh.bottom_radius = 0.54
	planter_rim_mesh.height = 0.24
	planter_rim_mesh.radial_segments = 10
	planter_rim_mesh.material = planter_stone_mat
	var planter_soil_mesh := CylinderMesh.new()
	planter_soil_mesh.top_radius = 0.42
	planter_soil_mesh.bottom_radius = 0.42
	planter_soil_mesh.height = 0.06
	planter_soil_mesh.radial_segments = 10
	planter_soil_mesh.material = planter_soil_mat
	for idx in range(flower_anchors.size()):
		var p: Vector2 = flower_anchors[idx] if idx < 4 else flower_anchors[idx] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var cluster := Node3D.new()
		cluster.name = "MoonFlowerCluster_%d" % idx
		cluster.position = Vector3(p.x, gy - 0.02, p.y)
		mf_root.add_child(cluster)
		var on_cobble := (TerrainMath.get_road_weight(p.x, p.y) > 0.12 or TerrainMath.is_poi_clearing(p.x, p.y, 1.5))
		var stem_lift := 0.20 if on_cobble else 0.0
		if on_cobble:
			var pr := MeshInstance3D.new()
			pr.mesh = planter_rim_mesh
			pr.position = Vector3(0.0, 0.12, 0.0)
			cluster.add_child(pr)
			var ps := MeshInstance3D.new()
			ps.mesh = planter_soil_mesh
			ps.position = Vector3(0.0, 0.22, 0.0)
			cluster.add_child(ps)
		var pmat: StandardMaterial3D = petal_mats[idx % petal_mats.size()]
		for k in range(3):
			var ang := float(k) * (TAU / 3.0) + float(idx) * 0.4
			var off := Vector3(cos(ang) * 0.22, stem_lift, sin(ang) * 0.22)
			var st := MeshInstance3D.new()
			st.mesh = stem_mesh
			st.position = off + Vector3(0.0, 0.20, 0.0)
			st.rotation_degrees = Vector3(sin(ang) * 8.0, 0.0, -cos(ang) * 8.0)
			st.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			cluster.add_child(st)
			var bl := MeshInstance3D.new()
			bl.mesh = blossom_mesh
			bl.material_override = pmat
			bl.position = off + Vector3(0.0, 0.42 + float(k % 2) * 0.06, 0.0)
			bl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			cluster.add_child(bl)
		if idx % 3 == 0:
			var mlight := OmniLight3D.new()
			mlight.name = "MoonFlowerLight_%d" % idx
			mlight.position = Vector3(0.0, 0.65, 0.0)
			mlight.light_color = palette[idx % palette.size()]
			mlight.light_energy = 1.45 if tod == "twilight" else (0.85 if tod == "sunset" else 0.0)
			mlight.omni_range = 6.5
			mlight.visible = is_dusk
			cluster.add_child(mlight)
			wb._moon_flower_lights.append(mlight)
		wb._apply_visibility_range_recursive(cluster, 210.0, 32.0)
		wb.moon_flower_count += 1

	var post_mat := StandardMaterial3D.new()
	post_mat.albedo_color = Color(0.36, 0.23, 0.14)
	post_mat.roughness = 0.78
	var cap_mat := StandardMaterial3D.new()
	cap_mat.albedo_color = Color(0.76, 0.36, 0.24)
	cap_mat.roughness = 0.68
	var globe_mat := StandardMaterial3D.new()
	globe_mat.albedo_color = Color(1.0, 0.88, 0.56)
	globe_mat.emission_enabled = true
	globe_mat.emission = Color(1.0, 0.78, 0.34)
	globe_mat.emission_energy_multiplier = 3.2 if tod == "twilight" else (2.2 if tod == "sunset" else 0.95)
	wb._village_lantern_globe_mat = globe_mat

	var post_mesh := CylinderMesh.new()
	post_mesh.top_radius = 0.075
	post_mesh.bottom_radius = 0.105
	post_mesh.height = 2.65
	post_mesh.radial_segments = 8
	post_mesh.material = post_mat
	var arm_mesh := BoxMesh.new()
	arm_mesh.size = Vector3(0.68, 0.09, 0.09)
	arm_mesh.material = post_mat
	var globe_mesh := SphereMesh.new()
	globe_mesh.radius = 0.19
	globe_mesh.height = 0.42
	globe_mesh.radial_segments = 10
	globe_mesh.rings = 6
	globe_mesh.material = globe_mat
	var cap_mesh := CylinderMesh.new()
	cap_mesh.top_radius = 0.04
	cap_mesh.bottom_radius = 0.28
	cap_mesh.height = 0.20
	cap_mesh.radial_segments = 8
	cap_mesh.material = cap_mat

	for poi in GameConfig.POI_LOCATIONS:
		var c: Vector3 = poi["pos"]
		for li in range(3):
			var a := float(li) * (TAU / 3.0) + 0.52
			var rad := 14.5 if String(poi["id"]) == "crown_forge" else 11.5
			var lx := c.x + cos(a) * rad
			var lz := c.z + sin(a) * rad
			var ly := TerrainMath.get_height(lx, lz)
			var lp_node := Node3D.new()
			lp_node.name = "VillageLantern_%s_%d" % [String(poi["id"]), li]
			lp_node.position = Vector3(lx, ly - 0.04, lz)
			lp_node.rotation.y = -a
			mf_root.add_child(lp_node)

			var pmi := MeshInstance3D.new()
			pmi.mesh = post_mesh
			pmi.position = Vector3(0.0, 1.32, 0.0)
			lp_node.add_child(pmi)
			var ami := MeshInstance3D.new()
			ami.mesh = arm_mesh
			ami.position = Vector3(0.28, 2.52, 0.0)
			lp_node.add_child(ami)
			var gmi := MeshInstance3D.new()
			gmi.mesh = globe_mesh
			gmi.position = Vector3(0.54, 2.24, 0.0)
			gmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			lp_node.add_child(gmi)
			var cmi := MeshInstance3D.new()
			cmi.mesh = cap_mesh
			cmi.position = Vector3(0.54, 2.48, 0.0)
			lp_node.add_child(cmi)
			var ll := OmniLight3D.new()
			ll.name = "VillageLanternLight_%s_%d" % [String(poi["id"]), li]
			ll.position = Vector3(0.54, 2.15, 0.0)
			ll.light_color = Color(1.0, 0.78, 0.36)
			ll.light_energy = 2.6 if tod == "twilight" else (1.55 if tod == "sunset" else 0.0)
			ll.omni_range = 13.0
			ll.visible = is_dusk
			lp_node.add_child(ll)
			wb._village_lantern_lights.append(ll)
			wb._apply_visibility_range_recursive(lp_node, 210.0, 32.0)
			wb.village_lantern_count += 1


func build_twilight_fireflies_and_shore_foam() -> void:
	wb.twilight_firefly_count = 0
	wb.shore_foam_count = 0
	wb._shore_foam_nodes.clear()
	wb.firefly_glade_positions.clear()

	var tod := GameConfig.time_of_day
	var is_dusk := (tod == "twilight" or tod == "sunset")
	var ff_root := Node3D.new()
	ff_root.name = "GhibliFireflyGlades"
	wb.add_child(ff_root)
	wb._firefly_glades_root = ff_root

	var glade_spots := [
		Vector2(0.0, 0.0),
		Vector2(28.0, -38.0),
		Vector2(-56.0, 26.0),
		Vector2(-14.0, -24.0),
		Vector2(54.0, -48.0),
		Vector2(-34.0, 74.0),
	]
	var ff_mat := StandardMaterial3D.new()
	ff_mat.albedo_color = Color(0.98, 0.96, 0.56) if is_dusk else Color(1.0, 0.95, 0.72)
	ff_mat.emission_enabled = true
	ff_mat.emission = Color(0.86, 1.0, 0.44) if tod == "twilight" else Color(1.0, 0.88, 0.42)
	ff_mat.emission_energy_multiplier = 3.8 if tod == "twilight" else (2.4 if tod == "sunset" else 1.2)
	ff_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wb._firefly_glade_mat = ff_mat
	var ff_mesh := SphereMesh.new()
	ff_mesh.radius = 0.042 if is_dusk else 0.028
	ff_mesh.height = 0.084 if is_dusk else 0.056
	ff_mesh.radial_segments = 8
	ff_mesh.rings = 4
	ff_mesh.material = ff_mat

	for gi in range(glade_spots.size()):
		var p: Vector2 = glade_spots[gi] if gi == 0 else glade_spots[gi] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var em := GPUParticles3D.new()
		em.name = "GhibliFireflyGlade_%d" % gi
		em.position = Vector3(p.x, gy + 1.35, p.y)
		em.amount = 22 if is_dusk else 12
		em.lifetime = 4.6
		em.preprocess = 1.6
		var pm := ParticleProcessMaterial.new()
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		pm.emission_box_extents = Vector3(7.5, 1.6, 7.5)
		pm.direction = Vector3(0.0, 1.0, 0.0)
		pm.spread = 85.0
		pm.gravity = Vector3(0.0, 0.08, 0.0)
		pm.initial_velocity_min = 0.14
		pm.initial_velocity_max = 0.44
		pm.scale_min = 0.65
		pm.scale_max = 1.25
		em.process_material = pm
		em.draw_pass_1 = ff_mesh
		em.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ff_root.add_child(em)
		wb._register_regional_particle_emitter(em, 175.0)
		wb.firefly_glade_positions.append(Vector3(p.x, gy + 1.0, p.y))
		wb.twilight_firefly_count += 1

	wb.shore_foam_count = 0
	wb._shore_foam_nodes.clear()


func build_spatial_soundscape_emitters() -> void:
	wb._landmark_ambient_emitters.clear()
	var amb_root := Node3D.new()
	amb_root.name = "SpatialSoundscapeEmitters"
	wb.add_child(amb_root)

	var mill0_xz: Vector2 = TerrainMath.WATERWHEEL_MILL_SPECS[0]["terrace"] as Vector2
	var mill1_xz: Vector2 = TerrainMath.WATERWHEEL_MILL_SPECS[1]["terrace"] as Vector2
	var spots: Array[Dictionary] = [
		{"name": "LagoonWaterAmb_N", "sfx": "river_cascade_stereo", "xz": Vector2(96.0, 74.0), "y_off": 1.2, "db": -16.5, "dist": 36.0},
		{"name": "LagoonWaterAmb_S", "sfx": "river_cascade_stereo", "xz": Vector2(108.0, 108.0), "y_off": 1.2, "db": -16.5, "dist": 36.0},
		{"name": "RiverCrossingAmb_W", "sfx": "river_cascade_stereo", "xz": Vector2(-45.6, -108.0), "y_off": 1.2, "db": -16.8, "dist": 34.0},
		{"name": "RiverCrossingAmb_E", "sfx": "river_cascade_stereo", "xz": Vector2(81.5, 7.5), "y_off": 1.2, "db": -16.8, "dist": 34.0},
		{"name": "WaterwheelAmb_1", "sfx": "mill_wheel_oak_creak", "xz": mill0_xz, "y_off": 1.6, "db": -15.0, "dist": 32.0},
		{"name": "WaterwheelAmb_2", "sfx": "mill_wheel_oak_creak", "xz": mill1_xz, "y_off": 1.6, "db": -15.0, "dist": 32.0},
		{"name": "OnsenSpringAmb", "sfx": "ambient_ocean_waves", "xz": Vector2(-42.0, -92.0), "y_off": 1.2, "db": -16.0, "dist": 28.0},
		{"name": "NightMarketAmb_Crown", "sfx": "tavern_hearth_ambience", "xz": Vector2(-7.0, -25.0), "y_off": 1.5, "db": -16.5, "dist": 26.0},
		{"name": "NightMarketAmb_Highland", "sfx": "tavern_hearth_ambience", "xz": Vector2(-94.0, 251.0), "y_off": 1.5, "db": -16.5, "dist": 26.0},
		{"name": "NightMarketAmb_Oasis", "sfx": "tavern_hearth_ambience", "xz": Vector2(204.0, 202.0), "y_off": 1.5, "db": -16.5, "dist": 26.0},
		{"name": "WindChimeAmb_Pavilion", "sfx": "wind_chime_pavilion", "xz": Vector2(72.0, -82.0), "y_off": 2.4, "db": -18.5, "dist": 28.0},
		{"name": "WindChimeAmb_Sakura", "sfx": "cozy_meadow_birds", "xz": Vector2(156.0, 4.0), "y_off": 2.4, "db": -17.5, "dist": 34.0},
		{"name": "CalderaRimAmb_N", "sfx": "volcanic_rumble_ambience", "xz": Vector2(18.0, -328.0), "y_off": 2.5, "db": -14.5, "dist": 44.0},
		{"name": "CalderaRimAmb_S", "sfx": "volcanic_rumble_ambience", "xz": Vector2(28.0, -276.0), "y_off": 2.5, "db": -15.5, "dist": 40.0},
		{"name": "SpiritForestAmb_Core", "sfx": "ambient_spirit_forest", "xz": Vector2(-248.0, 176.0), "y_off": 2.4, "db": -15.0, "dist": 42.0},
		{"name": "SpiritForestAmb_Edge", "sfx": "ambient_spirit_forest", "xz": Vector2(-196.0, 152.0), "y_off": 2.4, "db": -16.0, "dist": 38.0},
		{"name": "AlpinePassAmb_W", "sfx": "alpine_wind_gust", "xz": Vector2(-218.0, -172.0), "y_off": 2.6, "db": -15.5, "dist": 42.0},
		{"name": "AlpinePassAmb_E", "sfx": "alpine_pine_breeze", "xz": Vector2(-156.0, -142.0), "y_off": 2.6, "db": -15.5, "dist": 40.0},
		{"name": "AutumnRustleAmb", "sfx": "ambient_autumn_rustle", "xz": Vector2(228.0, -112.0), "y_off": 2.2, "db": -15.5, "dist": 40.0},
		{"name": "OasisBreezeAmb", "sfx": "desert_oasis_harp", "xz": Vector2(236.0, 214.0), "y_off": 2.2, "db": -15.5, "dist": 40.0},
	]
	var mill0_nd := wb.find_child("WaterwheelMill_0", true, false) as Node3D
	var mill1_nd := wb.find_child("WaterwheelMill_1", true, false) as Node3D
	for sp in spots:
		var xz: Vector2 = sp["xz"]
		if String(sp["name"]) == "WaterwheelAmb_1" and is_instance_valid(mill0_nd):
			xz = Vector2(mill0_nd.global_position.x, mill0_nd.global_position.z)
		elif String(sp["name"]) == "WaterwheelAmb_2" and is_instance_valid(mill1_nd):
			xz = Vector2(mill1_nd.global_position.x, mill1_nd.global_position.z)
		elif String(sp["name"]) == "OnsenSpringAmb" and is_instance_valid(wb.onsen_pool_node):
			xz = Vector2(wb.onsen_pool_node.global_position.x, wb.onsen_pool_node.global_position.z)
		elif String(sp["name"]) == "WindChimeAmb_Pavilion" and is_instance_valid(wb.wind_pavilion_node):
			xz = Vector2(wb.wind_pavilion_node.global_position.x, wb.wind_pavilion_node.global_position.z)
		var gy := maxf(TerrainMath.get_height(xz.x, xz.y), GameConfig.WATER_LEVEL)
		var anchor := Node3D.new()
		anchor.name = String(sp["name"]) + "Anchor"
		anchor.position = Vector3(xz.x, gy + float(sp["y_off"]), xz.y)
		amb_root.add_child(anchor)
		wb._add_ambient_emitter_3d(anchor, String(sp["name"]), String(sp["sfx"]), Vector3.ZERO, float(sp["db"]), float(sp["dist"]), 6.0, false)


func _is_near_waterwheel_mill(x: float, z: float, radius: float) -> bool:
	var p := Vector2(x, z)
	for msp in TerrainMath.WATERWHEEL_MILL_SPECS:
		var mc: Vector2 = msp["terrace"] as Vector2
		if p.distance_to(mc) < radius:
			return true
	return false


func dress_waterwheel_mill(holder: Node3D, idx: int) -> void:
	# Dresses the outer axle box with a warm timber & dressed-stone pier and frames the carved wheel-pit with a stone retaining wall.
	var dress := Node3D.new()
	dress.name = "MillPierDressing_%d" % idx
	holder.add_child(dress)

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.48, 0.46, 0.40)
	stone_mat.roughness = 0.88
	var mossy_stone_mat := StandardMaterial3D.new()
	mossy_stone_mat.albedo_color = Color(0.32, 0.36, 0.28)
	mossy_stone_mat.roughness = 0.90
	var cap_stone_mat := StandardMaterial3D.new()
	cap_stone_mat.albedo_color = Color(0.58, 0.54, 0.46)
	cap_stone_mat.roughness = 0.82
	var oak_mat := StandardMaterial3D.new()
	oak_mat.albedo_color = Color(0.34, 0.21, 0.12)
	oak_mat.roughness = 0.78
	var iron_mat := StandardMaterial3D.new()
	iron_mat.albedo_color = Color(0.18, 0.19, 0.21)
	iron_mat.metallic = 0.72
	iron_mat.roughness = 0.42

	var add_box := func(sz: Vector3, pos: Vector3, mat: Material, rot_deg: Vector3 = Vector3.ZERO) -> void:
		var bm := BoxMesh.new()
		bm.size = sz
		bm.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = bm
		mi.position = pos
		mi.rotation_degrees = rot_deg
		dress.add_child(mi)

	# 1. Outer Axle Pier (wraps plain grey axle box at local x ~= 4.18, z = 0)
	add_box.call(Vector3(1.52, 1.50, 1.62), Vector3(4.18, -1.72, 0.0), mossy_stone_mat)
	add_box.call(Vector3(1.22, 2.02, 1.28), Vector3(4.18, -0.06, 0.0), stone_mat)
	add_box.call(Vector3(1.42, 0.24, 1.48), Vector3(4.18, 1.04, 0.0), cap_stone_mat)
	# Warm oak corner timber posts & axle cradle beams
	for sx_raw in [-0.56, 0.56]:
		var sx: float = float(sx_raw)
		for sz_raw in [-0.58, 0.58]:
			var sz: float = float(sz_raw)
			add_box.call(Vector3(0.18, 2.18, 0.18), Vector3(4.18 + sx, 0.02, sz), oak_mat)
	for sz_raw in [-0.60, 0.60]:
		var sz: float = float(sz_raw)
		add_box.call(Vector3(1.32, 0.20, 0.18), Vector3(4.18, 0.68, sz), oak_mat)
		add_box.call(Vector3(0.18, 1.18, 0.18), Vector3(4.18, -0.35, sz * 1.18), oak_mat, Vector3(24.0 * signf(sz), 0.0, 0.0))
	add_box.call(Vector3(0.42, 0.16, 0.92), Vector3(4.18, 1.18, 0.0), oak_mat)
	add_box.call(Vector3(0.48, 0.20, 0.52), Vector3(3.98, 0.90, 0.0), iron_mat)

	# 2. Dressed-stone embankment retaining wall separating flat cottage terrace from carved wheel-pit water
	add_box.call(Vector3(0.72, 2.65, 7.6), Vector3(2.26, -1.36, 0.0), mossy_stone_mat)
	add_box.call(Vector3(0.76, 0.92, 7.7), Vector3(2.24, -0.44, 0.0), stone_mat)
	add_box.call(Vector3(0.92, 0.22, 8.0), Vector3(2.24, 0.06, 0.0), cap_stone_mat)
	for sz_raw in [-3.75, 3.75]:
		var sz: float = float(sz_raw)
		add_box.call(Vector3(1.22, 2.55, 0.72), Vector3(2.42, -1.28, sz), stone_mat)
		add_box.call(Vector3(1.38, 0.22, 0.88), Vector3(2.42, 0.06, sz), cap_stone_mat)

	# Vertical oak bumper pilings framing the wheel-pit (well clear of wheel sweep z = -2.06..2.06)
	var pile_mesh := CylinderMesh.new()
	pile_mesh.top_radius = 0.13
	pile_mesh.bottom_radius = 0.16
	pile_mesh.height = 2.65
	pile_mesh.radial_segments = 8
	pile_mesh.material = oak_mat
	for pz_raw in [-3.35, -2.55, 2.55, 3.35]:
		var pz: float = float(pz_raw)
		var pmi := MeshInstance3D.new()
		pmi.mesh = pile_mesh
		pmi.position = Vector3(2.74, -1.05, pz)
		dress.add_child(pmi)

	# 3. Soft whitewater churn foam collar where the waterwheel dips into WATER_LEVEL (-1.05 local)
	var foam_mat := StandardMaterial3D.new()
	foam_mat.albedo_color = Color(0.92, 0.98, 1.0, 0.56)
	foam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	foam_mat.roughness = 0.72
	foam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX
	var foam_mesh := CylinderMesh.new()
	foam_mesh.top_radius = 1.0
	foam_mesh.bottom_radius = 1.0
	foam_mesh.height = 0.04
	foam_mesh.radial_segments = 16
	foam_mesh.material = foam_mat
	var fmi := MeshInstance3D.new()
	fmi.name = "WheelSplashFoam"
	fmi.mesh = foam_mesh
	fmi.position = Vector3(3.26, -1.03, 0.0)
	fmi.scale = Vector3(0.78, 1.0, 1.65)
	fmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	dress.add_child(fmi)


func _make_reed_cluster_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var up := Vector3.UP
	for b in range(5):
		var ang := (float(b) / 5.0) * TAU + 0.35
		var dir := Vector3(cos(ang), 0.0, sin(ang))
		var perp := Vector3(-sin(ang), 0.0, cos(ang))
		var base_off := perp * (0.14 if b >= 2 else 0.05)
		var tilt := perp * (0.28 if b >= 3 else 0.14)
		var w := 0.065
		var h_mid := 0.62 if b % 2 == 0 else 0.50
		var h_tip := 1.48 if b % 2 == 0 else 1.18
		var p_bl := base_off - dir * w
		var p_br := base_off + dir * w
		var p_ml := base_off - dir * (w * 0.65) + Vector3(0.0, h_mid, 0.0) + tilt * 0.4
		var p_mr := base_off + dir * (w * 0.65) + Vector3(0.0, h_mid, 0.0) + tilt * 0.4
		var p_tip := base_off + Vector3(0.0, h_tip, 0.0) + tilt
		st.set_normal(up); st.set_uv(Vector2(0.0, 1.0)); st.add_vertex(p_bl)
		st.set_normal(up); st.set_uv(Vector2(1.0, 1.0)); st.add_vertex(p_br)
		st.set_normal(up); st.set_uv(Vector2(0.85, 0.5)); st.add_vertex(p_mr)
		st.set_normal(up); st.set_uv(Vector2(0.0, 1.0)); st.add_vertex(p_bl)
		st.set_normal(up); st.set_uv(Vector2(0.85, 0.5)); st.add_vertex(p_mr)
		st.set_normal(up); st.set_uv(Vector2(0.15, 0.5)); st.add_vertex(p_ml)
		st.set_normal(up); st.set_uv(Vector2(0.15, 0.5)); st.add_vertex(p_ml)
		st.set_normal(up); st.set_uv(Vector2(0.85, 0.5)); st.add_vertex(p_mr)
		st.set_normal(up); st.set_uv(Vector2(0.5, 0.0)); st.add_vertex(p_tip)
	return st.commit()


func _is_blocked_by_mill_for_bank(wx: float, wz: float) -> bool:
	var p := Vector2(wx, wz)
	for msp in TerrainMath.WATERWHEEL_MILL_SPECS:
		var mc: Vector2 = msp["terrace"] as Vector2
		if p.distance_to(mc) < 6.8:
			return true
		var to_riv: Vector2 = msp["to_river"] as Vector2
		var rel := p - mc
		var xl := rel.dot(to_riv)
		var zl := absf(-rel.x * to_riv.y + rel.y * to_riv.x)
		if xl > 1.0 and xl < 5.2 and zl < 3.1:
			return true
	return false


func build_riverbank_dressing() -> void:
	# Batched MultiMesh reeds, cattails, mossy boulders & wet pebbles along the entire river & Central Lagoon
	var bank_root := Node3D.new()
	bank_root.name = "RiverbankDressing"
	wb.add_child(bank_root)

	# Consume one deterministic seed draw even on cache hit so downstream wb._rng stays seed-consistent
	var bank_rng_seed: int = wb._rng.randi()
	var f_cache: Dictionary = GameConfig.runtime_flora_cache if GameConfig != null else {}
	var seed_key: int = wb.built_world_seed
	var cached_bank: Dictionary = {}
	if f_cache.has(seed_key):
		var c_entry: Dictionary = f_cache[seed_key] as Dictionary
		if c_entry.has("riverbank_mms"):
			cached_bank = c_entry["riverbank_mms"] as Dictionary

	if not cached_bank.is_empty():
		wb._last_riverbank_cache_hit = true
		var r_mat_hit := ShaderMaterial.new()
		r_mat_hit.shader = load("res://shaders/stylized_grass.gdshader")
		r_mat_hit.set_shader_parameter("is_wildflower", true)
		r_mat_hit.set_shader_parameter("wind_strength", 0.12)
		r_mat_hit.set_shader_parameter("wind_speed", 1.75)
		r_mat_hit.set_shader_parameter("fade_start", 125.0)
		r_mat_hit.set_shader_parameter("fade_end", 190.0)
		for spec in [
			["reeds", "RiverbankReedsMM", false, 195.0, r_mat_hit],
			["cattails", "RiverbankCattailsMM", false, 165.0, null],
			["boulders", "RiverbankMossyBouldersMM", true, 210.0, null],
			["pebbles", "RiverbankPebblesMM", false, 115.0, null],
		]:
			var mm_c: MultiMesh = cached_bank.get(spec[0], null) as MultiMesh
			if mm_c != null:
				_mount_bank_multimesh(bank_root, String(spec[1]), mm_c, bool(spec[2]), float(spec[3]), spec[4] as Material)
		return

	wb._last_riverbank_cache_hit = false
	var brng := RandomNumberGenerator.new()
	brng.seed = bank_rng_seed
	var h_grid: PackedFloat32Array = wb._terrain_height_grid if wb != null else PackedFloat32Array()
	var has_grid: bool = (h_grid.size() == 103041)

	var reed_xfs: Array[Transform3D] = []
	var reed_cols: Array[Color] = []
	var cat_xfs: Array[Transform3D] = []
	var boulder_xfs: Array[Transform3D] = []
	var boulder_cols: Array[Color] = []
	var pebble_xfs: Array[Transform3D] = []
	var pebble_cols: Array[Color] = []
	var wl: float = GameConfig.WATER_LEVEL

	var sample_points: Array[Vector3] = []
	var pts: Array = TerrainMath.RIVER_WAYPOINTS
	for i in range(pts.size() - 1):
		var a: Vector2 = pts[i] as Vector2
		var b: Vector2 = pts[i + 1] as Vector2
		var seg := b - a
		var slen := seg.length()
		if slen < 0.5:
			continue
		var tang := seg / slen
		var nrm := Vector2(-tang.y, tang.x)
		var steps := maxi(1, int(slen / 2.6))
		for s in range(steps):
			var base_p := a + seg * (float(s) / float(steps))
			for side_raw in [-1.0, 1.0]:
				var side: float = float(side_raw)
				var dir: Vector2 = nrm * side
				var found := false
				for k in range(8, 36):
					var cand: Vector2 = base_p + dir * (float(k) * 0.5)
					var ch: float = _sample_grid_h_ny(h_grid, cand.x, cand.y).x if has_grid else TerrainMath.get_height(cand.x, cand.y)
					if ch >= wl - 0.12 and ch <= wl + 0.55:
						sample_points.append(Vector3(cand.x, ch, cand.y))
						found = true
						break
					if ch > wl + 1.2:
						break
				if not found:
					var fb: Vector2 = base_p + dir * 7.8
					var fh: float = _sample_grid_h_ny(h_grid, fb.x, fb.y).x if has_grid else TerrainMath.get_height(fb.x, fb.y)
					if fh >= wl - 0.35 and fh <= wl + 1.1:
						sample_points.append(Vector3(fb.x, fh, fb.y))

	# Central Lagoon shoreline ring
	var lag_c := Vector2(102.0, 92.0)
	for li in range(64):
		var la := (float(li) / 64.0) * TAU
		var ldir := Vector2(cos(la), sin(la))
		for k in range(44, 96):
			var cand := lag_c + ldir * (float(k) * 0.5)
			var ch: float = _sample_grid_h_ny(h_grid, cand.x, cand.y).x if has_grid else TerrainMath.get_height(cand.x, cand.y)
			if ch >= wl - 0.12 and ch <= wl + 0.55:
				sample_points.append(Vector3(cand.x, ch, cand.y))
				break

	# Hero flank anchors around both Waterwheel Mills
	for msp in TerrainMath.WATERWHEEL_MILL_SPECS:
		var mc: Vector2 = msp["terrace"] as Vector2
		var to_riv: Vector2 = msp["to_river"] as Vector2
		var tan2 := Vector2(-to_riv.y, to_riv.x)
		for sz_raw in [-1.0, 1.0]:
			var sz: float = float(sz_raw)
			for off_z_raw in [4.2, 5.4, 6.8, 8.2, 9.8]:
				var off_z: float = float(off_z_raw)
				var cp: Vector2 = mc + to_riv * brng.randf_range(2.6, 5.0) + tan2 * (sz * off_z)
				var ch: float = _sample_grid_h_ny(h_grid, cp.x, cp.y).x if has_grid else TerrainMath.get_height(cp.x, cp.y)
				if ch >= wl - 0.45 and ch <= wl + 0.95:
					sample_points.append(Vector3(cp.x, ch, cp.y))

	for sp in sample_points:
		if TerrainMath.get_road_weight(sp.x, sp.z) > 0.30:
			continue
		if TerrainMath.is_poi_clearing(sp.x, sp.z, 2.0):
			continue
		if _is_blocked_by_mill_for_bank(sp.x, sp.z):
			continue
		if is_near_river_bridge(sp.x, sp.z, 3.8, 3.2) or is_near_viaduct_ring(sp.x, sp.z, 7.5):
			continue
		var near_fp := false
		for fp_ex in wb._fishing_spot_placements:
			var fpp: Vector3 = fp_ex["pos"]
			if Vector2(sp.x, sp.z).distance_to(Vector2(fpp.x, fpp.z)) < 5.5:
				near_fp = true
				break
		if near_fp:
			continue

		var r_roll := brng.randf()
		if r_roll < 0.72:
			var jx := sp.x + brng.randf_range(-0.65, 0.65)
			var jz := sp.z + brng.randf_range(-0.65, 0.65)
			var jy: float = _sample_grid_h_ny(h_grid, jx, jz).x if has_grid else TerrainMath.get_height(jx, jz)
			if jy >= wl - 0.35 and jy <= wl + 0.75:
				var sc_xz := brng.randf_range(0.85, 1.55)
				var sc_y := brng.randf_range(0.78, 1.48)
				var rot := brng.randf_range(0.0, TAU)
				reed_xfs.append(Transform3D(Basis(Vector3.UP, rot).scaled(Vector3(sc_xz, sc_y, sc_xz)), Vector3(jx, jy - 0.08, jz)))
				reed_cols.append(Color(0.20, 0.36, 0.14).lerp(Color(0.36, 0.44, 0.16), brng.randf()))
				if brng.randf() < 0.36:
					cat_xfs.append(Transform3D(Basis(Vector3.UP, rot), Vector3(jx, jy + 1.05 * sc_y, jz)))
		if brng.randf() < 0.32:
			var bx := sp.x + brng.randf_range(-0.8, 0.8)
			var bz := sp.z + brng.randf_range(-0.8, 0.8)
			var by: float = _sample_grid_h_ny(h_grid, bx, bz).x if has_grid else TerrainMath.get_height(bx, bz)
			var bs := Vector3(brng.randf_range(0.45, 1.25), brng.randf_range(0.28, 0.68), brng.randf_range(0.42, 1.15))
			var brot := Basis.from_euler(Vector3(brng.randf_range(-0.22, 0.22), brng.randf_range(0.0, TAU), brng.randf_range(-0.22, 0.22))).scaled(bs)
			boulder_xfs.append(Transform3D(brot, Vector3(bx, by + bs.y * 0.22 - 0.12, bz)))
			boulder_cols.append(Color(0.38, 0.40, 0.36).lerp(Color(0.28, 0.36, 0.24), brng.randf()))
		for _pi in range(2):
			if brng.randf() < 0.55:
				var px := sp.x + brng.randf_range(-1.1, 1.1)
				var pz := sp.z + brng.randf_range(-1.1, 1.1)
				var py: float = _sample_grid_h_ny(h_grid, px, pz).x if has_grid else TerrainMath.get_height(px, pz)
				if py >= wl - 0.25 and py <= wl + 0.65:
					var ps := Vector3(brng.randf_range(0.14, 0.34), brng.randf_range(0.06, 0.14), brng.randf_range(0.12, 0.30))
					pebble_xfs.append(Transform3D(Basis(Vector3.UP, brng.randf_range(0.0, TAU)).scaled(ps), Vector3(px, py + ps.y * 0.15 - 0.03, pz)))
					pebble_cols.append(Color(0.42, 0.40, 0.36).lerp(Color(0.56, 0.52, 0.44), brng.randf()))

	var built_bank: Dictionary = {}
	if not reed_xfs.is_empty():
		var r_mesh := _make_reed_cluster_mesh()
		var r_mat := ShaderMaterial.new()
		r_mat.shader = load("res://shaders/stylized_grass.gdshader")
		r_mat.set_shader_parameter("is_wildflower", true)
		r_mat.set_shader_parameter("wind_strength", 0.12)
		r_mat.set_shader_parameter("wind_speed", 1.75)
		r_mat.set_shader_parameter("fade_start", 125.0)
		r_mat.set_shader_parameter("fade_end", 190.0)
		built_bank["reeds"] = _add_bank_multimesh(bank_root, "RiverbankReedsMM", r_mesh, reed_xfs, reed_cols, false, 195.0, r_mat)

	if not cat_xfs.is_empty():
		var c_mesh := CylinderMesh.new()
		c_mesh.top_radius = 0.045
		c_mesh.bottom_radius = 0.048
		c_mesh.height = 0.28
		c_mesh.radial_segments = 6
		var c_mat := StandardMaterial3D.new()
		c_mat.albedo_color = Color(0.28, 0.14, 0.07)
		c_mat.roughness = 0.92
		c_mesh.material = c_mat
		built_bank["cattails"] = _add_bank_multimesh(bank_root, "RiverbankCattailsMM", c_mesh, cat_xfs, [], false, 165.0)

	if not boulder_xfs.is_empty():
		var b_mesh := SphereMesh.new()
		b_mesh.radial_segments = 14
		b_mesh.rings = 9
		b_mesh.radius = 1.0
		b_mesh.height = 2.0
		var b_mat := StandardMaterial3D.new()
		b_mat.vertex_color_use_as_albedo = true
		b_mat.roughness = 0.88
		b_mesh.material = b_mat
		built_bank["boulders"] = _add_bank_multimesh(bank_root, "RiverbankMossyBouldersMM", b_mesh, boulder_xfs, boulder_cols, true, 210.0)

	if not pebble_xfs.is_empty():
		var p_mesh := SphereMesh.new()
		p_mesh.radial_segments = 6
		p_mesh.rings = 4
		p_mesh.radius = 1.0
		p_mesh.height = 2.0
		var p_mat := StandardMaterial3D.new()
		p_mat.vertex_color_use_as_albedo = true
		p_mat.roughness = 0.62
		p_mesh.material = p_mat
		built_bank["pebbles"] = _add_bank_multimesh(bank_root, "RiverbankPebblesMM", p_mesh, pebble_xfs, pebble_cols, false, 115.0)

	if f_cache.has(seed_key) and not built_bank.is_empty():
		(f_cache[seed_key] as Dictionary)["riverbank_mms"] = built_bank


func _mount_bank_multimesh(parent: Node3D, node_name: String, mm: MultiMesh, cast_shadows: bool, end_dist: float, mat_override: Material = null) -> void:
	var mmi := MultiMeshInstance3D.new()
	mmi.name = node_name
	mmi.multimesh = mm
	if mat_override != null:
		mmi.material_override = mat_override
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = end_dist
	mmi.visibility_range_end_margin = 24.0
	mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	parent.add_child(mmi)


func _add_bank_multimesh(parent: Node3D, node_name: String, mesh: Mesh, xfs: Array[Transform3D], cols: Array[Color], cast_shadows: bool, end_dist: float, mat_override: Material = null) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = not cols.is_empty()
	mm.mesh = mesh
	mm.instance_count = xfs.size()
	for i in range(xfs.size()):
		mm.set_instance_transform(i, xfs[i])
		if mm.use_colors:
			mm.set_instance_color(i, cols[i])
	_mount_bank_multimesh(parent, node_name, mm, cast_shadows, end_dist, mat_override)
	return mm


func apply_r92_drawcall_culling_sweep() -> void:
	# Protect Forges + 8 Major Landmarks so R66-5 (visibility_range_end == 0.0) is 100% preserved!
	var protected_ids: Dictionary = {}
	var protect_roots: Array[Node] = []
	for fg in wb.forges:
		if is_instance_valid(fg):
			protect_roots.append(fg as Node)
	for lm_prop in [
		"laputa_citadel_node", "enterable_clocktower_node", "enterable_koriko_inn_node",
		"enterable_windmill_node", "enterable_lighthouse_node", "enterable_greenhouse_node",
		"volcanic_hall_node", "clockwork_station_node"
	]:
		var lm_v: Variant = wb.get(lm_prop)
		if lm_v is Node and is_instance_valid(lm_v):
			protect_roots.append(lm_v as Node)
	var pstk: Array[Node] = protect_roots.duplicate()
	while not pstk.is_empty():
		var pn: Node = pstk.pop_back()
		protected_ids[pn.get_instance_id()] = true
		for pch in pn.get_children():
			pstk.append(pch)

	# Helper closure to apply visibility_range_end and optional shadow disable on a named WorldBuilder child
	var sweep_group := func(group_name: String, end_dist: float, margin: float, disable_shadows: bool, shadow_filter_tokens: PackedStringArray = PackedStringArray()) -> void:
		var grp: Node = wb.get_node_or_null(group_name)
		if grp == null:
			return
		var stk: Array[Node] = [grp]
		while not stk.is_empty():
			var cur: Node = stk.pop_back()
			if protected_ids.has(cur.get_instance_id()):
				continue
			if cur is GeometryInstance3D and not (cur is GPUParticles3D) and not (cur is Label3D):
				var gi := cur as GeometryInstance3D
				if end_dist > 0.0 and is_equal_approx(gi.visibility_range_end, 0.0):
					gi.visibility_range_end = end_dist
					gi.visibility_range_end_margin = margin
					gi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
					wb._culled_mesh_count += 1
				if disable_shadows:
					var apply_sh := shadow_filter_tokens.is_empty()
					if not apply_sh:
						var nlow := cur.name.to_lower()
						for tok in shadow_filter_tokens:
							if tok in nlow:
								apply_sh = true
								break
					if apply_sh:
						gi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for ch in cur.get_children():
				stk.append(ch)

	# 1. Tiny loot chests & lanterns/rings never need 240m 4-cascade shadows!
	sweep_group.call("LootChests", 155.0, 22.0, true)
	sweep_group.call("SkyCableZiplineNetwork", 285.0, 32.0, true, PackedStringArray(["cable", "wire", "collar", "brace", "strut", "rope", "lantern", "glow"]))
	sweep_group.call("SkyGliderWindRingCourses", 310.0, 35.0, true)
	sweep_group.call("FloatingSkyLanterns", 230.0, 28.0, true)
	sweep_group.call("GhibliMoonFlowersAndLanterns", 175.0, 24.0, true)
	# 2. Previously unculled secondary world subtrees (all non-Forge, non-8-Major-Landmark)
	sweep_group.call("FantasyWaterwheelMills", 265.0, 30.0, false)
	sweep_group.call("EnchantedWishingWells", 215.0, 24.0, false)
	sweep_group.call("SpiritNightMarketStalls", 225.0, 24.0, false)
	sweep_group.call("GuildBountyNoticeBoards", 215.0, 24.0, false)
	sweep_group.call("MoonFestivalSkyLanternAltars", 225.0, 24.0, false)
	sweep_group.call("AncientSpiritVaults", 240.0, 26.0, false)
	sweep_group.call("TacticalProps", 200.0, 24.0, true)
	sweep_group.call("GhibliFishingPiers", 230.0, 26.0, false)
	sweep_group.call("RoadLandmarks", 245.0, 28.0, false)
	sweep_group.call("POITowns", 315.0, 36.0, false)
	sweep_group.call("VolcanicCalderaRegion", 320.0, 36.0, false)
	sweep_group.call("AncientSpiritForestRegion", 320.0, 36.0, false)
	sweep_group.call("DesertOasisRegion", 320.0, 36.0, false)
