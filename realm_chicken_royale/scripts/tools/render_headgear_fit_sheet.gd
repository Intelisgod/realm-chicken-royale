extends SceneTree
## Headgear fit QA: renders every HERO_HEADGEAR item on a female + male chibi hero,
## front 3/4 and side profile, into contact sheets, and prints AABB measurements
## (hat vs head/hair) so per-category fit can be tuned from data.
## Output: %TEMP%/rcr_captures/headgear_fit/<tag>_sheet_<n>.png
## Usage: --script res://scripts/tools/render_headgear_fit_sheet.gd [-- --tag=before] [--ids=a,b] [--dump]

const TILE := Vector2i(300, 300)
const PER_SHEET := 8

var _tag: String = "fit"
var _ids_filter: Array[String] = []
var _dump: bool = false
var _solve: bool = false
var _tune: bool = false
var _tune_suffix: String = OS.get_environment("RCR_HG_TUNE_SUFFIX")


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--tag="):
			_tag = a.substr(6)
		elif a.begins_with("--ids="):
			for s in a.substr(6).split(","):
				_ids_filter.append(String(s))
		elif a == "--dump":
			_dump = true
	# Env overrides (the silent runner can't forward "--" user args): RCR_HG_TAG, RCR_HG_IDS, RCR_HG_DUMP=1
	if not OS.get_environment("RCR_HG_TAG").is_empty():
		_tag = OS.get_environment("RCR_HG_TAG")
	if not OS.get_environment("RCR_HG_IDS").is_empty():
		for s in OS.get_environment("RCR_HG_IDS").split(","):
			_ids_filter.append(String(s))
	if OS.get_environment("RCR_HG_DUMP") == "1":
		_dump = true
	if OS.get_environment("RCR_HG_TUNE") == "1":
		_tune = true
	if OS.get_environment("RCR_HG_SOLVE") == "1":
		_solve = true
	call_deferred("_run")


func _run() -> void:
	await process_frame
	create_timer(540.0).timeout.connect(func(): printerr("HG_FIT watchdog timeout"); quit(2))
	# Loaded at runtime (not as a class identifier) so GameConfig autoload exists before it compiles.
	var skin_applier: GDScript = load("res://scripts/entities/skin_applier.gd") as GDScript
	var out_dir: String = OS.get_temp_dir().path_join("rcr_captures/headgear_fit")
	DirAccess.make_dir_recursive_absolute(out_dir)
	var cfg: Node = root.get_node("GameConfig")
	var ids: Array[String] = []
	for e in cfg.HERO_HEADGEAR:
		var hid := String(e["id"])
		if hid == "none":
			continue
		if _ids_filter.is_empty() or hid in _ids_filter:
			ids.append(hid)

	var vp := SubViewport.new()
	vp.size = TILE
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X
	vp.transparent_bg = false
	root.add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.80, 0.86, 0.80)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(1, 1, 1)
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.3
	sun.rotation_degrees = Vector3(-35, 25, 0)
	vp.add_child(sun)
	var cam := Camera3D.new()
	cam.fov = 26.0
	vp.add_child(cam)

	# RCR_HG_F_OUTFIT / RCR_HG_M_OUTFIT pick other outfits; RCR_HG_HAIR puts a standalone hairstyle on both.
	var f_outfit := OS.get_environment("RCR_HG_F_OUTFIT")
	var m_outfit := OS.get_environment("RCR_HG_M_OUTFIT")
	var hair_env := OS.get_environment("RCR_HG_HAIR")
	var variants := [
		{"g": "female", "cls": "hunter", "outfit": f_outfit if not f_outfit.is_empty() else "royal_heroine"},
		{"g": "male", "cls": "mage", "outfit": m_outfit if not m_outfit.is_empty() else "royal_hero"},
	]
	var hair_arg := hair_env if not hair_env.is_empty() else "outfit_default"
	var sheet_idx := 0
	var i0 := 0
	while i0 < ids.size():
		var chunk := ids.slice(i0, mini(i0 + PER_SHEET, ids.size()))
		var sheet := Image.create(TILE.x * 4, (TILE.y + 0) * chunk.size(), false, Image.FORMAT_RGBA8)
		sheet.fill(Color(0.1, 0.1, 0.1))
		for r in range(chunk.size()):
			var hid: String = chunk[r]
			for vi in range(variants.size()):
				var v: Dictionary = variants[vi]
				var built: Dictionary = skin_applier.build_dressed_hero(String(v["g"]), String(v["cls"]), String(v["outfit"]), "royal_azure", false, "none", hid, hair_arg)
				var hero: Node3D = built["node"]
				if hero == null:
					continue
				vp.add_child(hero)
				var ap: AnimationPlayer = built["anim"]
				if ap != null:
					for clip in ["Idle", "HumanArmature|Idle"]:
						if ap.has_animation(clip):
							ap.play(clip)
							ap.seek(0.0, true)
							break
				await process_frame
				await process_frame
				var head_box := _aabb_of(hero, func(n: Node) -> bool: return _is_head_part(n))
				var hat_node: Node = hero.find_child("HeadgearVisual", true, false)
				var hat_box := _aabb_of(hat_node, func(_n: Node) -> bool: return true) if hat_node != null else AABB()
				var c: Vector3 = head_box.get_center() if head_box.size != Vector3.ZERO else Vector3(0, 1.3, 0)
				if _tune and hat_node != null and TUNE.has(hid + _tune_suffix):
					_apply_tune(hid + _tune_suffix, hat_node as Node3D, String(v["g"]))
					await process_frame
				if _solve and hat_node != null:
					_solve_fit(hid, String(v["g"]), hero, hat_node)
					hero.queue_free()
					await process_frame
					continue
				if _dump:
					print("FIT %s %s head=%s hat=%s" % [hid, v["g"], _fmt(head_box), _fmt(hat_box)])
					if r == 0:
						_dump_mesh_names(hero, 0)
					print("PROF %s %s HEAD %s" % [hid, v["g"], _profile(hero, func(n: Node) -> bool: return _is_head_part(n))])
					if hat_node != null:
						print("PROF %s %s HAT %s" % [hid, v["g"], _profile(hat_node, func(_n: Node) -> bool: return true)])
				for view in range(2):
					var tgt := Vector3(0.0, hat_box.get_center().y - 0.10 if hat_box.size != Vector3.ZERO else c.y, c.z)
					var dist := 2.0
					if not OS.get_environment("RCR_HG_DIST").is_empty():
						dist = float(OS.get_environment("RCR_HG_DIST"))
					var dir := Vector3(0.45, 0.10, 1.0).normalized() if view == 0 else Vector3(1.0, 0.06, 0.0).normalized()
					if OS.get_environment("RCR_HG_ALT") == "1":
						# close-up inspection angles: front-left 3/4 from slightly above, and back-right 3/4
						dir = Vector3(-0.55, 0.25, 1.0).normalized() if view == 0 else Vector3(0.8, 0.30, -0.7).normalized()
					cam.look_at_from_position(tgt + dir * dist, tgt, Vector3.UP)
					await process_frame
					await process_frame
					var img := vp.get_texture().get_image()
					img.convert(Image.FORMAT_RGBA8)
					sheet.blit_rect(img, Rect2i(Vector2i.ZERO, TILE), Vector2i((vi * 2 + view) * TILE.x, r * TILE.y))
				hero.queue_free()
				await process_frame
		var path := out_dir.path_join("%s_sheet_%d.png" % [_tag, sheet_idx])
		sheet.save_png(path)
		print("[HG_FIT] Saved ", path, " ids=", chunk)
		sheet_idx += 1
		i0 += PER_SHEET
	print("HG_FIT_DONE")
	quit(0)


func _is_head_part(n: Node) -> bool:
	var nm := String(n.name).to_lower()
	if n.find_parent("HeadgearAttachment") != null or nm.contains("headgear"):
		return false
	return nm.contains("head") or nm.contains("hair") or nm.contains("braid")


func _aabb_of(node: Node, pred: Callable) -> AABB:
	var out := AABB()
	var first := true
	if node == null:
		return out
	var stack: Array[Node] = [node]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for ch in n.get_children():
			stack.append(ch)
		if n is MeshInstance3D and (n as MeshInstance3D).visible and (n as MeshInstance3D).is_visible_in_tree() and pred.call(n):
			var mi := n as MeshInstance3D
			if mi.mesh == null:
				continue
			var b: AABB = mi.global_transform * mi.get_aabb()
			if first:
				out = b
				first = false
			else:
				out = out.merge(b)
	return out


func _fmt(b: AABB) -> String:
	return "[y %.3f..%.3f | w %.3f d %.3f | cx %.3f cz %.3f]" % [b.position.y, b.end.y, b.size.x, b.size.z, b.get_center().x, b.get_center().z]


func _dump_mesh_names(n: Node, depth: int) -> void:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		var b: AABB = mi.global_transform * mi.get_aabb()
		print("MESH %s vis=%s %s" % [n.name, str(mi.is_visible_in_tree()), _fmt(b)])
	for ch in n.get_children():
		_dump_mesh_names(ch, depth + 1)


## Horizontal half-extents (|x|max, |z-cz|max) of vertices in 12 horizontal bands, world space.
func _profile(node: Node, pred: Callable) -> String:
	var pts: PackedVector3Array = PackedVector3Array()
	var stack: Array[Node] = [node]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for ch in n.get_children():
			stack.append(ch)
		if n is MeshInstance3D and (n as MeshInstance3D).is_visible_in_tree() and pred.call(n):
			var mi := n as MeshInstance3D
			if mi.mesh == null:
				continue
			for si in range(mi.mesh.get_surface_count()):
				var arr: Array = mi.mesh.surface_get_arrays(si)
				var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
				for vtx in verts:
					pts.append(mi.global_transform * vtx)
	if pts.is_empty():
		return "-"
	var y0 := INF
	var y1 := -INF
	var cz := 0.0
	for pt in pts:
		y0 = minf(y0, pt.y)
		y1 = maxf(y1, pt.y)
		cz += pt.z
	cz /= float(pts.size())
	var bands := 12
	var hx: Array = []
	var hz: Array = []
	for _b in range(bands):
		hx.append(0.0)
		hz.append(0.0)
	for pt in pts:
		var bi: int = clampi(int((pt.y - y0) / maxf(1e-4, y1 - y0) * bands), 0, bands - 1)
		hx[bi] = maxf(float(hx[bi]), absf(pt.x))
		hz[bi] = maxf(float(hz[bi]), absf(pt.z - cz))
	var parts: Array[String] = []
	for b in range(bands):
		parts.append("%.2f:%.3f/%.3f" % [y0 + (y1 - y0) * (float(b) + 0.5) / bands, float(hx[b]), float(hz[b])])
	return "y0=%.3f y1=%.3f cz=%.3f | %s" % [y0, y1, cz, " ".join(parts)]


# ---------------------------------------------------------------------------
# Fit solver: per category, seat the hat's head-opening ("body band") on the
# head at a target depth below the hair top, centered on the head, scaled so the
# opening wraps the head. Prints new bone-local pos/scale for HEADGEAR_SOCKET_SPECS.
# ---------------------------------------------------------------------------
const FIT_CATEGORY := {
	"ring": ["elven_crown", "dragon_crown", "frost_diadem", "phoenix_crown", "valkyrie_circlet", "sakura_tiara", "royal_crystal_diadem", "haku_dragon_circlet", "calcifer_ember_crown", "ponyo_bubble_crown"],
	"brim": ["witch_hat", "starlight_witch_hat", "meadow_straw_hat", "baron_tophat", "clockwork_tophat", "marnie_ribbon_hat", "sunflower_bonnet"],
	"cap": ["sky_captain_cap", "harbor_sailor_cap", "cloud_halo_beret", "tavern_chef_beret"],
	"small": ["royal_cat_ears", "kiki_red_bow", "arrietty_clip_bow"],
}
# sink below hair top (m), opening/head width ratio
const FIT_RULES := {
	"ring": {"sink": 0.070, "ratio": 1.03},
	"brim": {"sink": 0.140, "ratio": 1.05},
	"cap": {"sink": 0.115, "ratio": 1.05},
	"small": {"sink": 0.030, "ratio": 0.0},
}


func _cat_of(hid: String) -> String:
	for k in FIT_CATEGORY.keys():
		if hid in FIT_CATEGORY[k]:
			return String(k)
	return ""


func _world_verts(node: Node, pred: Callable) -> PackedVector3Array:
	var pts := PackedVector3Array()
	var stack: Array[Node] = [node]
	while not stack.is_empty():
		var n: Node = stack.pop_back()
		for ch in n.get_children():
			stack.append(ch)
		if n is MeshInstance3D and (n as MeshInstance3D).is_visible_in_tree() and pred.call(n) and (n as MeshInstance3D).mesh != null:
			var mi := n as MeshInstance3D
			for si in range(mi.mesh.get_surface_count()):
				var verts: PackedVector3Array = mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
				for vtx in verts:
					pts.append(mi.global_transform * vtx)
	return pts


func _band(pts: PackedVector3Array, ylo: float, yhi: float) -> Dictionary:
	var xmin := INF
	var xmax := -INF
	var zmin := INF
	var zmax := -INF
	var n := 0
	for pt in pts:
		if pt.y >= ylo and pt.y <= yhi:
			xmin = minf(xmin, pt.x)
			xmax = maxf(xmax, pt.x)
			zmin = minf(zmin, pt.z)
			zmax = maxf(zmax, pt.z)
			n += 1
	if n == 0:
		return {}
	return {"hx": (xmax - xmin) * 0.5, "hz": (zmax - zmin) * 0.5, "cx": (xmax + xmin) * 0.5, "cz": (zmax + zmin) * 0.5, "n": n}


func _solve_fit(hid: String, g: String, hero: Node3D, hat_node: Node) -> void:
	var cat := _cat_of(hid)
	if cat.is_empty():
		print("SPEC %s %s SKIP (manual category)" % [hid, g])
		return
	var rule: Dictionary = FIT_RULES[cat]
	var head_pts := _world_verts(hero, func(n: Node) -> bool:
		var nm := String(n.name).to_lower()
		return n.find_parent("HeadgearAttachment") == null and (nm.contains("hair") or nm.contains("headface")) and not nm.contains("braid"))
	var hat_pts := _world_verts(hat_node, func(_n: Node) -> bool: return true)
	var top := -INF
	for pt in head_pts:
		top = maxf(top, pt.y)
	var y0 := INF
	var y1 := -INF
	for pt in hat_pts:
		y0 = minf(y0, pt.y)
		y1 = maxf(y1, pt.y)
	var hh := y1 - y0
	# Body band: skip a brim (bottom bands much wider than what follows)
	var nb := 20
	var widths: Array[float] = []
	for b in range(nb):
		var bd := _band(hat_pts, y0 + hh * b / nb, y0 + hh * (b + 1) / nb)
		widths.append(float(bd.get("hx", 0.0)) if not bd.is_empty() else 0.0)
	var body_lo := 0
	if cat in ["brim", "cap"]:
		var wmax := 0.0
		for b in range(nb / 2):
			wmax = maxf(wmax, widths[b])
		var b2 := 0
		while b2 < nb / 2 and widths[b2] >= 0.80 * wmax:
			b2 += 1
		if b2 > 0 and b2 < nb / 2:
			body_lo = b2
	var body_y := y0 + hh * body_lo / nb
	var body := _band(hat_pts, body_y, body_y + hh * 0.12)
	if body.is_empty():
		print("SPEC %s %s FAIL empty body" % [hid, g])
		return
	var seat_y: float = top - float(rule["sink"])
	var head := _band(head_pts, seat_y - 0.025, seat_y + 0.025)
	if head.is_empty():
		print("SPEC %s %s FAIL empty head band" % [hid, g])
		return
	var k := 1.0
	if float(rule["ratio"]) > 0.0:
		k = clampf(float(rule["ratio"]) * float(head["hx"]) / maxf(0.01, float(body["hx"])), 0.80, 1.80)
	var q := Vector3(float(body["cx"]), body_y, float(body["cz"]))
	var target := Vector3(float(head["cx"]), seat_y, float(head["cz"]))
	var inst := hat_node as Node3D
	var o := inst.global_transform.origin
	var o_new := target + (o - q) * k
	var parent_xf: Transform3D = (inst.get_parent() as Node3D).global_transform
	var p_local_new: Vector3 = parent_xf.affine_inverse() * o_new
	var s_cur: float = inst.transform.basis.get_scale().x
	print("SPEC %s %s cat=%s k=%.3f pos=Vector3(%.3f, %.3f, %.3f) scale=%.3f | cur_pos=%s cur_scale=%.3f top=%.3f seat=%.3f head_hx=%.3f body_hx=%.3f brim_bands=%d" % [hid, g, cat, k, p_local_new.x, p_local_new.y, p_local_new.z, s_cur * k, str(inst.transform.origin), s_cur, top, seat_y, float(head["hx"]), float(body["hx"]), body_lo])


# ---------------------------------------------------------------------------
# Visual tuning table (world-space, relative to the CURRENT spec placement):
#   dy = vertical move (neg = sink onto head), dz = fore/aft (neg = toward back),
#   k  = uniform scale about the hat's base center.
# With RCR_HG_TUNE=1 the sheet shows the tuned fit and prints baked bone-local
# BAKE lines (pos/scale) to paste into SkinApplier.HEADGEAR_SOCKET_SPECS.
# ---------------------------------------------------------------------------
const TUNE := {
	# Crowns / tiaras / circlets: sit ON the crown of the head (centered, lightly seated), not floating/forward
	"elven_crown": {"dy": -0.020, "dz": -0.050, "k": 1.05},
	"dragon_crown": {"dy": -0.020, "dz": -0.045, "k": 1.05},
	"frost_diadem": {"dy": -0.020, "dz": -0.060, "k": 1.10},
	"phoenix_crown": {"dy": -0.020, "dz": -0.050, "k": 1.05},
	"valkyrie_circlet": {"dy": -0.020, "dz": -0.050, "k": 1.05},
	"sakura_tiara": {"dy": -0.012, "dz": -0.050, "k": 1.12},
	"royal_crystal_diadem": {"dy": -0.012, "dz": -0.050, "k": 1.10},
	"haku_dragon_circlet": {"dy": -0.020, "dz": -0.030, "k": 1.05},
	"calcifer_ember_crown": {"dy": -0.020, "dz": -0.045, "k": 1.00},
	"ponyo_bubble_crown": {"dy": -0.020, "dz": -0.050, "k": 1.00},
	# Brimmed hats: crown of the hat wraps the head, brim rests at the bangs
	"witch_hat": {"dy": -0.100, "dz": -0.050, "k_f": 1.24, "k_m": 1.10},
	"starlight_witch_hat": {"dy": -0.100, "dz": -0.050, "k_f": 1.24, "k_m": 1.10},
	"meadow_straw_hat": {"dy": -0.080, "dz": -0.040, "k": 1.15},
	"sunflower_bonnet": {"dy": -0.100, "dz": -0.050, "k_f": 1.34, "k_m": 1.25},
	"marnie_ribbon_hat": {"dy": -0.100, "dz": -0.050, "k": 1.25},
	"baron_tophat": {"dy": -0.095, "dz": -0.060, "k_f": 1.40, "k_m": 1.34},
	"clockwork_tophat": {"dy": -0.090, "dz": -0.060, "k_f": 1.36, "k_m": 1.30},
	# Caps / berets
	"sky_captain_cap": {"dy": -0.080, "dz": -0.050, "k_f": 1.40, "k_m": 1.24},
	"harbor_sailor_cap": {"dy": -0.060, "dz": -0.040, "k_f": 1.10, "k_m": 1.02},
	"cloud_halo_beret": {"dy": -0.090, "dz": -0.050, "k": 1.12},
	"tavern_chef_beret": {"dy": -0.070, "dz": -0.050, "k_f": 1.18, "k_m": 1.12},
	# R141b delta on top of the baked spec (female bangs poked through the band)
	"tavern_chef_beret_fix": {"dy": 0.014, "dz": -0.006, "k_f": 1.07, "k_m": 1.02},
	# Hoods / helms / wraps
	"ranger_hood": {"dy": -0.040, "dz": -0.020, "k": 1.05},
	"totoro_leaf_hood": {"dy": -0.060, "dz": -0.030, "k": 1.05},
	"celestial_helm": {"dy": -0.030, "dz": -0.050, "k": 1.05},
	"frost_ushanka_crown": {"dy": -0.050, "dz": -0.020, "k": 1.05},
	"desert_veil_turban": {"dy": -0.060, "dz": -0.030, "k": 1.08},
	# Small top pieces
	"royal_cat_ears": {"dy": -0.020, "dz": -0.050, "k": 1.00},
	"kiki_red_bow": {"dy": -0.010, "dz": -0.030, "k": 1.00},
	"arrietty_clip_bow": {"dy": -0.025, "dz": -0.030, "k": 1.00},
}


func _apply_tune(hid: String, inst: Node3D, g: String) -> void:
	var t: Dictionary = TUNE[hid]
	var pts := _world_verts(inst, func(_n: Node) -> bool: return true)
	var xmin := INF
	var xmax := -INF
	var zmin := INF
	var zmax := -INF
	var ymin := INF
	for pt in pts:
		xmin = minf(xmin, pt.x)
		xmax = maxf(xmax, pt.x)
		zmin = minf(zmin, pt.z)
		zmax = maxf(zmax, pt.z)
		ymin = minf(ymin, pt.y)
	var q := Vector3((xmin + xmax) * 0.5, ymin, (zmin + zmax) * 0.5)
	var k: float = float(t.get("k", 1.0))
	var gk := "k_" + g.substr(0, 1)
	if t.has(gk):
		k = float(t[gk])
	var d := Vector3(0.0, float(t.get("dy", 0.0)), float(t.get("dz", 0.0)))
	var gxf := inst.global_transform
	var o_new := q + (gxf.origin - q) * k + d
	inst.global_transform = Transform3D(gxf.basis.scaled_local(Vector3.ONE * k), o_new)
	var lx := inst.transform
	print("BAKE %s %s pos=Vector3(%.3f, %.3f, %.3f) scale=%.3f" % [hid, g, lx.origin.x, lx.origin.y, lx.origin.z, lx.basis.get_scale().x])
