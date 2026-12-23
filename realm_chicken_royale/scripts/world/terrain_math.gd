class_name TerrainMath
extends RefCounted

const ANCIENT_FOREST_CENTER := Vector2(-248.0, 178.0)
const VOLCANIC_CALDERA_CENTER := Vector2(18.0, -328.0)
const VOLCANIC_HALL_POS := Vector2(70.0, -312.0)
const VOLCANIC_SHRINE_POS := Vector2(-34.0, -310.0)
const FROST_WYRM_ARENA_CENTER := Vector2(-286.0, -206.0)
const FROST_WYRM_ARENA_HEIGHT: float = 13.6
const SUN_SPHINX_ARENA_CENTER := Vector2(304.0, 252.0)
const SUN_SPHINX_ARENA_HEIGHT: float = 11.2
const SUN_SAIL_PAD_CENTERS := [
	Vector2(268.0, 232.0),
	Vector2(268.0, 42.0),
	Vector2(86.0, 258.0),
]
const KIKI_BAKERY_POS := Vector2(-344.0, 158.0)
const BATHHOUSE_ANNEX_POS := Vector2(304.0, 30.0)
const ENTERABLE_CLOCKTOWER_POS := Vector2(262.0, -214.0)
const ENTERABLE_KORIKO_INN_POS := Vector2(-304.0, -18.0)
const ENTERABLE_KODAMA_TREEHOUSE_POS := Vector2(-262.0, 174.0)
const ENTERABLE_DESERT_TEA_INN_POS := Vector2(258.0, 162.0)
const SKY_LANTERN_ALTAR_TERRACES := [
	{"pos": Vector2(156.0, 4.0), "height": 8.4},
	{"pos": Vector2(-142.0, -112.0), "height": 4.2},
	{"pos": Vector2(-256.0, 34.0), "height": 6.8},
]
const WISHING_WELL_TERRACES := [
	{"pos": Vector2(-17.5, 18.0), "height": 6.5},
	{"pos": Vector2(211.0, -92.0), "height": 8.0},
	{"pos": Vector2(-164.0, -203.0), "height": 8.5},
]

# Real Carved Scenic River Network: NW Frostpeak meltwater -> Waterwheel & Bridges -> Central Lagoon -> SE Coast Estuary
# Round 83: Flat Riverbank Terrace specs for WaterwheelMill_0 & WaterwheelMill_1 (r=6.5m flat @ WATER_LEVEL + 1.05)
# Guarantees zero sloped-earth clipping into cottage walls/eaves while keeping the river channel carved cleanly under the +X wheel!
const WATERWHEEL_MILL_SPECS := [
	{"seed": Vector2(-28.0, -98.0), "side": -1.0, "terrace": Vector2(-22.2, -110.8), "height": -0.75, "to_river": Vector2(-0.397112, 0.917770)},
	{"seed": Vector2(85.0, -19.0), "side": -1.0, "terrace": Vector2(96.6, -17.8), "height": -0.75, "to_river": Vector2(-0.994309, -0.106533)},
]
const WATERWHEEL_TERRACE_FLAT_RADIUS: float = 6.5
const WATERWHEEL_TERRACE_BLEND_RADIUS: float = 13.5

# Round 91: Graded walkable bridge approach cuts & flat dry abutment shelves for all 6 river crossings.
# Cuts encroaching canyon walls cleanly down to abutment elevation across a generous walkable ramp while
# leaving the carved underwater river channel (get_river_weight & along <= 7.6m) 100% intact!
const RIVER_BRIDGE_APPROACH_SPECS := [
	{"seed": Vector2(-45.6, -108.0), "deck_y": 1.05, "flat_end": 13.5, "ramp_len": 16.5, "half_w": 4.4},  # StoneArchBridge_0 (Alpine snow gorge)
	{"seed": Vector2(114.0, 162.0),  "deck_y": 1.05, "flat_end": 13.2, "ramp_len": 14.5, "half_w": 4.2},  # StoneArchBridge_1 (SE river outlet)
	{"seed": Vector2(85.5, -44.5),   "deck_y": 1.15, "flat_end": 13.2, "ramp_len": 15.0, "half_w": 4.2},  # StoneArchBridge_2 (Sunstone highway)
	{"seed": Vector2(81.5, 7.5),     "deck_y": 1.10, "flat_end": 13.2, "ramp_len": 15.0, "half_w": 4.2},  # StoneArchBridge_3 (Oasis highway)
	{"seed": Vector2(75.6, 34.8),    "deck_y": 1.15, "flat_end": 13.0, "ramp_len": 14.5, "half_w": 4.0},  # WoodenBridge_0 (Central meadow)
	{"seed": Vector2(115.0, 212.0),  "deck_y": 1.05, "flat_end": 13.0, "ramp_len": 15.0, "half_w": 4.0},  # WoodenBridge_1 (SE estuary)
]

# Round 91: Flat scenic plateau terraces for StarlightObservatory_0/1 & YuzuOnsenHotSpring so slopes never bury floors/columns or tilt the pool!
const LANDMARK_FLAT_TERRACES := [
	{"id": "starlight_observatory_0", "pos": Vector2(-98.4, -153.6), "height": 3.0, "flat_r": 7.4, "blend_r": 16.5},
	{"id": "starlight_observatory_1", "pos": Vector2(129.6, -86.4), "height": 7.2, "flat_r": 10.5, "blend_r": 18.5},
	{"id": "yuzu_onsen_hot_spring", "pos": Vector2(316.8, 9.6), "height": 6.6, "flat_r": 10.2, "blend_r": 18.2},
]

# Round 150: building terraces follow the hills of the current seed. A fixed height left buildings in pits up to 16 m deep.
# "height" is the old fixed height; neighbours that share a slope (observatory_1, onsen) move with it by up to 3 m.
const FITTED_TERRACES := {
	"bakery": {"pos": KIKI_BAKERY_POS, "height": 4.6, "flat_r": 11.0},
	"bath": {"pos": BATHHOUSE_ANNEX_POS, "height": 7.2, "flat_r": 11.0},
	"clocktower": {"pos": ENTERABLE_CLOCKTOWER_POS, "height": 4.8, "flat_r": 11.5},
	"koriko": {"pos": ENTERABLE_KORIKO_INN_POS, "height": 5.8, "flat_r": 11.5},
	"kodama": {"pos": ENTERABLE_KODAMA_TREEHOUSE_POS, "height": 5.8, "flat_r": 10.5},
	"tea_inn": {"pos": ENTERABLE_DESERT_TEA_INN_POS, "height": 6.2, "flat_r": 10.5},
	"greenhouse": {"pos": Vector2(86.0, -138.0), "height": 2.6, "flat_r": 9.8},
	"windmill": {"pos": Vector2(148.0, -102.0), "height": 5.4, "flat_r": 9.8},
}
const FITTED_TERRACE_BLEND: float = 16.0
const FITTED_TERRACE_FOLLOWERS := {"starlight_observatory_1": "windmill", "yuzu_onsen_hot_spring": "bath"}

const RIVER_WAYPOINTS := [
	Vector2(-150.0, -135.0),
	Vector2(-104.0, -136.0),
	Vector2(-62.0, -121.0),
	Vector2(-45.6, -108.0),
	Vector2(-4.0, -90.0),
	Vector2(38.0, -92.0),
	Vector2(88.0, -50.0),
	Vector2(82.0, 6.0),
	Vector2(75.6, 34.8),
	Vector2(78.0, 56.0),
	Vector2(91.2, 67.2),
	Vector2(102.0, 92.0),
	Vector2(114.0, 165.0),
	Vector2(118.0, 275.0),
	Vector2(110.0, 395.0),
]

# Scenic Sandstone Highway polyline from Crown Forge -> Oasis Bazaar Forge (skirts smoothly east of Central Lagoon!)
const OASIS_ROAD_WAYPOINTS := [
	Vector2(0.0, 0.0),
	Vector2(138.0, 12.0),
	Vector2(186.0, 108.0),
	Vector2(232.0, 198.0),
]

# Round 78: 6-Biome Road Extension into Ancient Spirit Forest & Calcifer Volcanic Caldera!
const SPIRIT_FOREST_ROAD_WAYPOINTS := [
	Vector2(-101.0, 230.0),
	Vector2(-158.0, 212.0),
	Vector2(-212.0, 194.0),
	Vector2(-248.0, 178.0),
]
const CALDERA_ROAD_WAYPOINTS := [
	Vector2(0.0, 0.0),
	Vector2(-14.0, -96.0),
	Vector2(4.0, -196.0),
	Vector2(16.0, -278.0),
	Vector2(18.0, -312.0),
]

static var _noise_main: FastNoiseLite
static var _noise_detail: FastNoiseLite
static var _initialized_seed: int = -1
static var _bridge_approach_cache: Array[Dictionary] = []
static var _fitted_level: Dictionary = {}
static var _fitting_terraces: bool = false


static func _get_river_axis_at(pos2: Vector2) -> Dictionary:
	var pts: Array = RIVER_WAYPOINTS
	var best_d: float = 1e9
	var best_pt: Vector2 = pts[0] as Vector2
	var best_i: int = 0
	var best_t: float = 0.0
	for i in range(pts.size() - 1):
		var a: Vector2 = pts[i] as Vector2
		var b: Vector2 = pts[i + 1] as Vector2
		var ab: Vector2 = b - a
		var lsq: float = ab.length_squared()
		if lsq < 0.0001:
			continue
		var t: float = clampf((pos2 - a).dot(ab) / lsq, 0.0, 1.0)
		var c: Vector2 = a + ab * t
		var d: float = pos2.distance_to(c)
		if d < best_d:
			best_d = d
			best_pt = c
			best_i = i
			best_t = t

	# Smooth chord tangent across bend vertices so bridges at river bends span cleanly perpendicular to the channel!
	var seg_dir: Vector2 = ((pts[best_i + 1] as Vector2) - (pts[best_i] as Vector2)).normalized()
	var tangent: Vector2 = seg_dir
	if best_t < 0.22 and best_i > 0:
		var prev_dir: Vector2 = ((pts[best_i] as Vector2) - (pts[best_i - 1] as Vector2)).normalized()
		var w: float = 0.5 * (1.0 - best_t / 0.22)
		tangent = seg_dir.lerp(prev_dir, w).normalized()
	elif best_t > 0.78 and best_i + 2 < pts.size():
		var next_dir: Vector2 = ((pts[best_i + 2] as Vector2) - (pts[best_i + 1] as Vector2)).normalized()
		var w: float = 0.5 * ((best_t - 0.78) / 0.22)
		tangent = seg_dir.lerp(next_dir, w).normalized()

	var normal: Vector2 = Vector2(-tangent.y, tangent.x).normalized()
	return {"center": best_pt, "tangent": tangent, "normal": normal, "dist": best_d}


static func _ensure_bridge_approach_cache() -> void:
	if not _bridge_approach_cache.is_empty():
		return
	for bspec in RIVER_BRIDGE_APPROACH_SPECS:
		var ax: Dictionary = _get_river_axis_at(bspec["seed"] as Vector2)
		_bridge_approach_cache.append({
			"center": ax["center"],
			"normal": ax["normal"],
			"tangent": ax["tangent"],
			"deck_y": float(bspec["deck_y"]),
			"flat_end": float(bspec["flat_end"]),
			"ramp_len": float(bspec["ramp_len"]),
			"half_w": float(bspec["half_w"]),
		})


static func init_seed(seed_val: int) -> void:
	if _initialized_seed == seed_val and _noise_main != null:
		return
	_initialized_seed = seed_val
	_noise_main = FastNoiseLite.new()
	_noise_main.seed = seed_val
	_noise_main.noise_type = FastNoiseLite.TYPE_SIMPLEX
	_noise_main.frequency = 0.0052
	_noise_main.fractal_octaves = 4

	_noise_detail = FastNoiseLite.new()
	_noise_detail.seed = seed_val + 7919
	_noise_detail.noise_type = FastNoiseLite.TYPE_SIMPLEX
	_noise_detail.frequency = 0.018
	_noise_detail.fractal_octaves = 2
	_fit_building_terraces()


## Sets each building terrace to the average height of the slope around it (read-only afterwards, so threads can sample).
static func _fit_building_terraces() -> void:
	_fitting_terraces = true
	var levels := {}
	for key in FITTED_TERRACES:
		var spec: Dictionary = FITTED_TERRACES[key]
		var c: Vector2 = spec["pos"]
		var sum := 0.0
		for ring in 3:
			for a in 24:
				var p := c + Vector2.from_angle(TAU * float(a) / 24.0) * (float(spec["flat_r"]) + 3.0 + float(ring) * 6.0)
				sum += get_height(p.x, p.y)
		levels[key] = maxf(sum / 72.0, GameConfig.WATER_LEVEL + 4.4)
	_fitted_level = levels
	_fitting_terraces = false


static func _apply_fitted_terrace(h: float, pos2: Vector2, key: String) -> float:
	var spec: Dictionary = FITTED_TERRACES[key]
	var d: float = pos2.distance_to(spec["pos"] as Vector2) - float(spec["flat_r"])
	if d >= FITTED_TERRACE_BLEND:
		return h
	return lerpf(h, float(_fitted_level[key]), _smoothstep01(1.0 - d / FITTED_TERRACE_BLEND))


static func _ensure_init() -> void:
	if _noise_main == null:
		init_seed(GameConfig.world_seed)


static func prepare_for_parallel_read(seed_val: int) -> void:
	init_seed(seed_val)
	_ensure_bridge_approach_cache()


static func _smoothstep01(t: float) -> float:
	var c := clampf(t, 0.0, 1.0)
	return c * c * (3.0 - 2.0 * c)


static func _dist_to_polyline(p: Vector2, pts: Array) -> float:
	var best_sq := 1e12
	for i in range(pts.size() - 1):
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[i + 1]
		var ab := b - a
		var len_sq := ab.length_squared()
		if len_sq < 0.0001:
			continue
		var proj := clampf((p - a).dot(ab) / len_sq, 0.0, 1.0)
		var c := a + ab * proj
		var d_sq := p.distance_squared_to(c)
		if d_sq < best_sq:
			best_sq = d_sq
	return sqrt(best_sq)


static func _get_poi_river_mask(pos2: Vector2) -> float:
	# Strictly guarantee the river NEVER cuts through any of the 5 Forge plateaus!
	var mask := 1.0
	for poi in GameConfig.POI_LOCATIONS:
		var p3: Vector3 = poi["pos"]
		var pr: float = float(poi["radius"])
		var pd := pos2.distance_to(Vector2(p3.x, p3.z))
		if pd < pr + 26.0:
			var m := _smoothstep01((pd - (pr + 6.0)) / 20.0)
			mask = minf(mask, m)
	return mask


static func _get_snow_raw(x: float, z: float) -> float:
	var alpine_center := Vector2(-190.0, -210.0)
	var jitter := _noise_main.get_noise_2d(x * 1.35 + 410.0, z * 1.35 - 290.0) * 34.0
	var d := Vector2(x, z).distance_to(alpine_center) + jitter
	return _smoothstep01(1.0 - (d - 130.0) / 105.0)


static func _get_desert_raw(x: float, z: float) -> float:
	var desert_center := Vector2(236.0, 214.0)
	var jitter := _noise_main.get_noise_2d(x * 1.35 - 310.0, z * 1.35 + 470.0) * 32.0
	var d := Vector2(x, z).distance_to(desert_center) + jitter
	return _smoothstep01(1.0 - (d - 128.0) / 102.0)


static func _get_ancient_forest_raw(x: float, z: float) -> float:
	var jitter := _noise_main.get_noise_2d(x * 1.40 + 210.0, z * 1.40 + 340.0) * 24.0
	var d := Vector2(x, z).distance_to(ANCIENT_FOREST_CENTER) + jitter
	return _smoothstep01(1.0 - (d - 78.0) / 56.0)


static func _get_volcanic_raw(x: float, z: float) -> float:
	var jitter := _noise_main.get_noise_2d(x * 1.45 - 520.0, z * 1.45 + 610.0) * 18.0
	var d := Vector2(x, z).distance_to(VOLCANIC_CALDERA_CENTER) + jitter
	return _smoothstep01(1.0 - (d - 78.0) / 48.0)


static func get_river_weight(x: float, z: float) -> float:
	_ensure_init()
	var pos2 := Vector2(x, z)
	var d := _dist_to_polyline(pos2, RIVER_WAYPOINTS)
	# Subtle natural meander & gentle widening near the southern ocean estuary
	var meander := _noise_detail.get_noise_2d(x * 0.45 + 115.0, z * 0.45 - 82.0) * 1.8
	var estuary_extra := _smoothstep01((z - 285.0) / 110.0) * 4.5
	var core_half_w := 5.6 + estuary_extra
	var edge_w := 6.8 + estuary_extra * 0.65
	var w := _smoothstep01(1.0 - (d + meander - core_half_w) / edge_w)
	return w * _get_poi_river_mask(pos2)


static func get_river_bank_weight(x: float, z: float) -> float:
	_ensure_init()
	var pos2 := Vector2(x, z)
	var d := _dist_to_polyline(pos2, RIVER_WAYPOINTS)
	var estuary_extra := _smoothstep01((z - 285.0) / 110.0) * 4.5
	var rw := _smoothstep01(1.0 - (d - (7.8 + estuary_extra)) / 10.5) * _get_poi_river_mask(pos2)
	# Also include damp mossy shoreline halo around Central Lagoon (102, 92)
	var pond_d := pos2.distance_to(Vector2(102.0, 92.0))
	var pond_bank := _smoothstep01(1.0 - (pond_d - 34.0) / 22.0)
	return maxf(rw, pond_bank)


static func get_height(x: float, z: float) -> float:
	_ensure_init()
	var pos2 := Vector2(x, z)
	var dist := pos2.length()

	# Grand rolling Miyazaki countryside valleys & ridges (~1 km island!)
	var n1 := _noise_main.get_noise_2d(x, z)
	var n2 := _noise_detail.get_noise_2d(x, z)
	var h := 5.4 + n1 * 11.0 + n2 * 2.4

	# Island coastal falloff mask (used to keep outer mountain peaks & dune ridges cleanly inland)
	var coast_t := _smoothstep01((dist - 372.0) / 118.0)
	var inland_mask := 1.0 - _smoothstep01((dist - 338.0) / 72.0)

	# Wave 3 Macro-Relief #1: Dramatic Frostpeak Alpine Mountain Peaks (+14..26m around outer NW alpine arc!)
	var snow_raw := _get_snow_raw(x, z)
	if snow_raw > 0.02:
		var timber_p := Vector2(GameConfig.POI_LOCATIONS[1]["pos"].x, GameConfig.POI_LOCATIONS[1]["pos"].z)
		var d_timber := pos2.distance_to(timber_p)
		# Keep Timber Forge plateau, inner viaduct ring (r=215) & Frost Shrine comfortable while framing NW skyline with lofty +14..26m peaks
		var outer_alpine := _smoothstep01((dist - 245.0) / 58.0) * _smoothstep01((d_timber - 44.0) / 36.0)
		var ridge := 1.0 - absf(_noise_main.get_noise_2d(x * 1.45 - 120.0, z * 1.45 + 180.0))
		ridge = ridge * ridge
		var peak_boost := (13.5 + ridge * 13.5) * snow_raw * outer_alpine * inland_mask
		# Also add gentle foothill crag lift inside mid-alpine slopes
		var foothill := (2.2 + ridge * 3.8) * snow_raw * _smoothstep01((d_timber - 38.0) / 30.0) * inland_mask
		h += peak_boost + foothill

	# Wave 3 Macro-Relief #2: Sculpted Undulating Golden Dune Ridges in SE Desert
	var desert_raw := _get_desert_raw(x, z)
	if desert_raw > 0.02:
		var dune_wave := 0.5 + 0.5 * sin(x * 0.052 + z * 0.036 + n1 * 2.6)
		var dune_crest := pow(dune_wave, 1.55) * 6.4 + cos(x * 0.028 - z * 0.048) * 2.4
		h += dune_crest * desert_raw * inland_mask

	# Wave 3 Macro-Relief #3: Lush Ancient Spirit Forest mossy glade knolls (SW / Far-West)
	var af_raw := _get_ancient_forest_raw(x, z)
	if af_raw > 0.02:
		var af_knoll := (0.5 + 0.5 * _noise_main.get_noise_2d(x * 1.6 + 620.0, z * 1.6 - 410.0)) * 3.2
		h += af_knoll * af_raw * inland_mask

	# Island falloff toward scenic beaches & ocean coast (~442m dry land)
	h = lerpf(h, -6.5, coast_t)

	# Seed-invariant dry riverbank levee + Scenic Walkable River Valley Grading (strictly before lagoon & river carve)
	# 1. Guarantees all 6 river bridges & 2 waterwheel mills always anchor on dry banks across 100% of random world_seeds.
	# 2. Smoothly eases tall alpine/highland cliffs down into a rolling 36m Ghibli river valley (<= 38 deg walkable slopes)
	#    so ZERO classes, horses, or chickens ever get trapped in a steep river canyon trench!
	var rd_riv := _dist_to_polyline(pos2, RIVER_WAYPOINTS)
	if dist < 330.0 and z < 285.0 and rd_riv < 36.0:
		var levee_t := _smoothstep01(1.0 - (rd_riv - 16.0) / 20.0) * (1.0 - _smoothstep01((z - 245.0) / 40.0))
		h = lerpf(h, maxf(h, GameConfig.WATER_LEVEL + 2.85), levee_t)
	if rd_riv < 52.0:
		var poi_mask_v := _get_poi_river_mask(pos2)
		if poi_mask_v > 0.001:
			var valley_t := _smoothstep01(1.0 - (rd_riv - 15.0) / 37.0) * poi_mask_v
			var valley_ceil := GameConfig.WATER_LEVEL + 3.25
			if h > valley_ceil:
				h = lerpf(h, valley_ceil, valley_t)

	# Smooth central lagoon basin well clear of Crown Forge
	var pond_dist := pos2.distance_to(Vector2(102.0, 92.0))
	if pond_dist < 52.0:
		var pt := _smoothstep01(1.0 - pond_dist / 52.0)
		h = lerpf(h, -3.4, pt * 0.92)

	# Wave 3 + Walkable Shore Carve: Scenic River Channel dipping to -2.85m with gentle ~33-36 deg walkable banks!
	if rd_riv < 25.5:
		var meander_c := _noise_detail.get_noise_2d(x * 0.45 + 115.0, z * 0.45 - 82.0) * 1.8
		var estuary_c := _smoothstep01((z - 285.0) / 110.0) * 4.5
		var core_half_c := 5.2 + estuary_c
		var edge_w_c := 9.6 + estuary_c * 0.65
		var river_carve_w := _smoothstep01(1.0 - (rd_riv + meander_c - core_half_c) / edge_w_c) * _get_poi_river_mask(pos2)
		if river_carve_w > 0.001:
			var river_bed := -2.85
			h = lerpf(h, minf(h, river_bed), river_carve_w)

	# Round 91: Walkable bridge approach cuts & level abutment shelves along all 6 river crossings!
	# Lowers sheer snow/canyon cliffs down to abutment elevation across the bridge span & 14..16.5m graded approaches,
	# while masking bank elevation lift strictly outside along > 7.6m so the underwater river channel stays 100% open!
	_ensure_bridge_approach_cache()
	for ba in _bridge_approach_cache:
		var bc: Vector2 = ba["center"] as Vector2
		var rel_b := pos2 - bc
		if rel_b.length_squared() > 1681.0:
			continue
		var along_b: float = absf(rel_b.dot(ba["normal"] as Vector2))
		var flat_end: float = float(ba["flat_end"])
		var ramp_len: float = float(ba["ramp_len"])
		if along_b >= flat_end + ramp_len:
			continue
		var lat_b: float = absf(rel_b.dot(ba["tangent"] as Vector2))
		var half_w: float = float(ba["half_w"])
		if lat_b >= half_w + 8.5:
			continue
		var ramp_out: float = 1.0 - _smoothstep01((along_b - flat_end) / ramp_len)
		var lat_w: float = 1.0 - _smoothstep01((lat_b - half_w) / 8.5)
		var cut_w: float = ramp_out * lat_w
		if cut_w > 0.001:
			var abut_y: float = float(ba["deck_y"])
			if h > abut_y:
				h = lerpf(h, abut_y, cut_w)
			else:
				var bank_in: float = _smoothstep01((along_b - 6.0) / 4.0)
				h = lerpf(h, abut_y, cut_w * bank_in)

	# Round 83 + Millrace Fix: Carve Flat Riverbank Terraces (r=6.5m @ WATER_LEVEL + 1.05 = -0.75m) for WaterwheelMill_0 & WaterwheelMill_1!
	# Masked strictly outside the wheel channel (rd_m >= 8.8m) so all 4 cottage corners (rd_m >= 10.46m) stay 100% level at -0.75m,
	# while carving a dedicated deep millrace wheel-pit cove (x_local >= 1.75m) directly under the +X oak waterwheel (x_local = 3.24m)!
	for msp in WATERWHEEL_MILL_SPECS:
		var mt_c: Vector2 = msp["terrace"] as Vector2
		var md := pos2.distance_to(mt_c)
		if md < WATERWHEEL_TERRACE_BLEND_RADIUS:
			var shore_guard := _smoothstep01((rd_riv - 8.8) / 1.3)
			var mt_t := _smoothstep01(1.0 - (md - WATERWHEEL_TERRACE_FLAT_RADIUS) / (WATERWHEEL_TERRACE_BLEND_RADIUS - WATERWHEEL_TERRACE_FLAT_RADIUS)) * shore_guard
			h = lerpf(h, float(msp["height"]), mt_t)
			var to_riv: Vector2 = msp["to_river"] as Vector2
			var rel := pos2 - mt_c
			var x_loc := rel.dot(to_riv)
			if x_loc > 1.75 and x_loc < 7.8:
				var z_loc := absf(-rel.x * to_riv.y + rel.y * to_riv.x)
				if z_loc < 4.6:
					var pit_in := _smoothstep01((x_loc - 1.75) / 1.15)
					var pit_out := 1.0 - _smoothstep01((x_loc - 5.2) / 2.6)
					var pit_z := 1.0 - _smoothstep01((z_loc - 2.6) / 2.0)
					h = lerpf(h, minf(h, -3.15), pit_in * pit_out * pit_z)

	# Flatten all 5 POI village plateaus cleanly (strictly after river & relief so Forges + AAA Grand 2F Estates + East Staircases are 100% flat across all seeds!)
	for poi in GameConfig.POI_LOCATIONS:
		var p3: Vector3 = poi["pos"]
		var pr: float = maxf(float(poi["radius"]), 42.0)
		var ph: float = float(poi["height"])
		var pd := pos2.distance_to(Vector2(p3.x, p3.z))
		var blend_outer := pr + 20.0
		if pd < blend_outer:
			var t := _smoothstep01(1.0 - (pd - pr) / 20.0)
			h = lerpf(h, ph, t)

	# Gentle elevated Emerald Mirage Oasis terrace around (242, 224) matching Oasis Bazaar Forge (5.4m)
	var oasis_d := pos2.distance_to(Vector2(242.0, 224.0))
	if oasis_d < 54.0:
		var ot := _smoothstep01(1.0 - (oasis_d - 18.0) / 36.0)
		h = lerpf(h, 5.4, ot)

	# Keep NW Frost Crystal Shrine (-242, -268) & Paper Observatory (-96, -315) on scenic flat ledges
	var fshrine_d := pos2.distance_to(Vector2(-242.0, -268.0))
	if fshrine_d < 34.0:
		var ft := _smoothstep01(1.0 - (fshrine_d - 12.0) / 22.0)
		h = lerpf(h, 11.8, ft)

	# Round 60 World Boss #4: Scenic flat snowy Frostpeak Glacier Wyrm Arena plateau (r = 16.5m, smooth outer blend r = 26.0m)
	var fwyrm_d := pos2.distance_to(FROST_WYRM_ARENA_CENTER)
	if fwyrm_d < 26.0:
		var fwt := _smoothstep01(1.0 - (fwyrm_d - 16.5) / 9.5)
		var fwyrm_target_h := maxf(FROST_WYRM_ARENA_HEIGHT, GameConfig.WATER_LEVEL + 4.5)
		h = lerpf(h, fwyrm_target_h, fwt)

	# Round 61 World Boss #5: Scenic flat golden-sandstone Dune Sphinx Sun-Guardian Arena plateau (r = 16.5m, smooth outer blend r = 26.0m)
	var sphinx_d := pos2.distance_to(SUN_SPHINX_ARENA_CENTER)
	if sphinx_d < 26.0:
		var spt := _smoothstep01(1.0 - (sphinx_d - 16.5) / 9.5)
		var sphinx_target_h := maxf(SUN_SPHINX_ARENA_HEIGHT, GameConfig.WATER_LEVEL + 5.0)
		h = lerpf(h, sphinx_target_h, spt)

	# Round 61: Guarantee dry scenic knoll foundations under the 3 Oasis Sun-Sail Launch Pads across all seeds!
	for sp_c in SUN_SAIL_PAD_CENTERS:
		var sp_d := pos2.distance_to(sp_c)
		if sp_d < 16.0:
			var sp_t := _smoothstep01(1.0 - (sp_d - 6.0) / 10.0)
			var sp_min_h := GameConfig.WATER_LEVEL + 3.6
			h = lerpf(h, maxf(h, sp_min_h), sp_t)

	var pobs_d := pos2.distance_to(Vector2(-96.0, -315.0))
	if pobs_d < 30.0:
		var pot := _smoothstep01(1.0 - (pobs_d - 11.0) / 19.0)
		h = lerpf(h, 12.2, pot)

	# Round 53 Biome #6: Northern Calcifer Volcanic Caldera Rim & Arena at (18, -328)!
	# Flat dark-obsidian battle basin (r <= 34m, h = 6.2m) ringed by dramatic caldera peaks (r = 40..84m, +12..22m)
	# with a natural southern canyon pass facing Crown Forge (0, 0) so heroes walk/ride or glide right in!
	var cal_off := pos2 - VOLCANIC_CALDERA_CENTER
	var cal_d := cal_off.length()
	if cal_d < 118.0:
		var cal_coast_fade := 1.0 - _smoothstep01((dist - 422.0) / 30.0)
		var pass_dir := Vector2(-18.0, 328.0).normalized()
		var pass_cut := 0.0
		if cal_d > 0.1:
			var ang_cos := (cal_off / cal_d).dot(pass_dir)
			pass_cut = _smoothstep01((ang_cos - 0.78) / 0.16)
		var rim_rise := _smoothstep01((cal_d - 34.0) / 18.0)
		var rim_fall := 1.0 - _smoothstep01((cal_d - 68.0) / 38.0)
		var rim_env := rim_rise * rim_fall
		var v_ridge := 1.0 - absf(_noise_main.get_noise_2d(x * 1.55 + 310.0, z * 1.55 - 420.0))
		v_ridge = v_ridge * v_ridge
		var v_crag := clampf(0.5 + 0.5 * sin(atan2(cal_off.y, cal_off.x) * 5.0 + 0.7) * 0.55 + 0.45 * _noise_detail.get_noise_2d(x * 0.85, z * 0.85), 0.0, 1.0)
		var rim_peak_add := (13.0 + (v_ridge * 0.65 + v_crag * 0.35) * 9.5) * rim_env * (1.0 - pass_cut * 0.94) * cal_coast_fade
		var cal_base_blend := _smoothstep01(1.0 - (cal_d - 78.0) / 38.0) * cal_coast_fade
		h = lerpf(h, 6.2 + rim_peak_add, cal_base_blend)

		# Level Eastern Rim overlook terrace for Enterable Calcifer Obsidian Hall (70, -312) — clear of r <= 34m basin!
		var hall_d := pos2.distance_to(VOLCANIC_HALL_POS)
		if hall_d < 20.0:
			var ht := _smoothstep01(1.0 - (hall_d - 10.5) / 9.5)
			h = lerpf(h, 11.4, ht)

		# Level Western Caldera Rim ledge for Regional Shrine #5 (-34, -310) — clear of r <= 34m basin!
		var vsh_d := pos2.distance_to(VOLCANIC_SHRINE_POS)
		if vsh_d < 19.5:
			var vst := _smoothstep01(1.0 - (vsh_d - 8.5) / 11.0)
			h = lerpf(h, 10.2, vst)

		# Strictly flat dark-obsidian battle basin (r <= 34.0m -> h == 6.2m exact!)
		if cal_d < 39.0:
			var basin_t := _smoothstep01(1.0 - (cal_d - 34.0) / 5.0)
			h = lerpf(h, 6.2, basin_t)

	if _fitting_terraces:
		return h

	# Level ground for the enterable buildings: bakery, bathhouse annex, clocktower, Koriko inn, treehouse, tea inn.
	for fit_key in ["bakery", "bath", "clocktower", "koriko", "kodama", "tea_inn"]:
		h = _apply_fitted_terrace(h, pos2, fit_key)

	# Round 63: Dry flat scenic hilltop terraces (r=8.0m flat, 16.0m smooth blend) for the 3 Moon-Festival Sky Lantern Release Altars!
	for sl_raw in SKY_LANTERN_ALTAR_TERRACES:
		var sl_cfg: Dictionary = sl_raw
		var sl_pos: Vector2 = sl_cfg["pos"]
		var sl_d: float = pos2.distance_to(sl_pos)
		if sl_d < 16.0:
			var sl_t: float = _smoothstep01(1.0 - (sl_d - 8.0) / 8.0)
			var sl_h: float = maxf(float(sl_cfg["height"]), GameConfig.WATER_LEVEL + 5.0)
			h = lerpf(h, sl_h, sl_t)

	# Round 64: Small dry flat plaza terrace guard (r=5.5m flat, 9.5m smooth blend) for the 3 Enchanted Ghibli Wishing Wells!
	for ww_raw in WISHING_WELL_TERRACES:
		var ww_cfg: Dictionary = ww_raw
		var ww_pos: Vector2 = ww_cfg["pos"]
		var ww_d: float = pos2.distance_to(ww_pos)
		if ww_d < 9.5:
			var ww_t: float = _smoothstep01(1.0 - (ww_d - 5.5) / 4.0)
			var ww_h: float = maxf(float(ww_cfg["height"]), GameConfig.WATER_LEVEL + 3.5)
			h = lerpf(h, ww_h, ww_t)

	h = _apply_fitted_terrace(h, pos2, "greenhouse")
	h = _apply_fitted_terrace(h, pos2, "windmill")

	# Round 91: Flat scenic plateau terraces for StarlightObservatory_0/1 & YuzuOnsenHotSpring!
	# River guard keeps the adjacent NW river channel 100% open & wet while keeping observatory floors/columns & onsen pool dead-flat.
	for lt_raw in LANDMARK_FLAT_TERRACES:
		var lt: Dictionary = lt_raw
		var lt_pos: Vector2 = lt["pos"] as Vector2
		var lt_blend: float = float(lt["blend_r"])
		var lt_d: float = pos2.distance_to(lt_pos)
		if lt_d < lt_blend:
			var lt_flat: float = float(lt["flat_r"])
			var lt_t: float = _smoothstep01(1.0 - (lt_d - lt_flat) / maxf(1.0, lt_blend - lt_flat))
			var riv_guard: float = _smoothstep01((rd_riv - 5.4) / 5.0)
			var lt_h: float = maxf(float(lt["height"]), GameConfig.WATER_LEVEL + 3.2)
			if FITTED_TERRACE_FOLLOWERS.has(lt["id"]):
				var lead: String = FITTED_TERRACE_FOLLOWERS[lt["id"]]
				var lead_shift: float = float(_fitted_level[lead]) - float(FITTED_TERRACES[lead]["height"])
				lt_h = maxf(lt_h + clampf(lead_shift, -3.0, 3.0), GameConfig.WATER_LEVEL + 3.2)
			h = lerpf(h, lt_h, lt_t * riv_guard)

	return h


static func get_river_crossing_info(pos2: Vector2) -> Dictionary:
	_ensure_init()
	var ax: Dictionary = _get_river_axis_at(pos2)
	var best_pt: Vector2 = ax["center"] as Vector2
	var tangent: Vector2 = ax["tangent"] as Vector2
	var normal: Vector2 = ax["normal"] as Vector2
	var best_d: float = float(ax["dist"])
	var dry_thresh: float = GameConfig.WATER_LEVEL + 0.36
	var left_d: float = 10.5
	var right_d: float = 10.5
	for step_i in range(4, 52):
		var dist_m: float = float(step_i) * 0.5
		var cand: Vector2 = best_pt - normal * dist_m
		if get_height(cand.x, cand.y) >= dry_thresh:
			left_d = dist_m + 1.5
			break
	for step_i in range(4, 52):
		var dist_m: float = float(step_i) * 0.5
		var cand: Vector2 = best_pt + normal * dist_m
		if get_height(cand.x, cand.y) >= dry_thresh:
			right_d = dist_m + 1.5
			break

	var left_bank: Vector2 = best_pt - normal * left_d
	var right_bank: Vector2 = best_pt + normal * right_d
	var left_y: float = get_height(left_bank.x, left_bank.y)
	var right_y: float = get_height(right_bank.x, right_bank.y)
	var mid_pt: Vector2 = (left_bank + right_bank) * 0.5
	var span_w: float = left_bank.distance_to(right_bank)
	return {
		"center": best_pt,
		"mid": mid_pt,
		"tangent": tangent,
		"normal": normal,
		"left_bank": left_bank,
		"right_bank": right_bank,
		"left_y": left_y,
		"right_y": right_y,
		"left_dist": left_d,
		"right_dist": right_d,
		"span_width": span_w,
		"dist": best_d,
	}


static func get_normal(x: float, z: float) -> Vector3:
	const EPS := 0.8
	var hL := get_height(x - EPS, z)
	var hR := get_height(x + EPS, z)
	var hD := get_height(x, z - EPS)
	var hU := get_height(x, z + EPS)
	return Vector3(hL - hR, 2.0 * EPS, hD - hU).normalized()


static func get_road_weight(x: float, z: float) -> float:
	var p := Vector2(x, z)
	var max_w := 0.0

	# Cobblestone / Sandstone plazas inside each of the 5 POIs
	for poi in GameConfig.POI_LOCATIONS:
		var p3: Vector3 = poi["pos"]
		var pr: float = float(poi["radius"])
		var d := p.distance_to(Vector2(p3.x, p3.z))
		var w := 1.0 - clampf((d - (pr - 5.0)) / 9.0, 0.0, 1.0)
		max_w = maxf(max_w, w)

	# Scenic cobblestone highways connecting Crown Forge to Timber, Sunstone & Highland (indices 1..3)
	var center := Vector2(GameConfig.POI_LOCATIONS[0]["pos"].x, GameConfig.POI_LOCATIONS[0]["pos"].z)
	for i in range(1, mini(4, GameConfig.POI_LOCATIONS.size())):
		var target := Vector2(GameConfig.POI_LOCATIONS[i]["pos"].x, GameConfig.POI_LOCATIONS[i]["pos"].z)
		var seg := target - center
		var seg_len_sq := seg.length_squared()
		if seg_len_sq > 0.001:
			var proj := clampf((p - center).dot(seg) / seg_len_sq, 0.0, 1.0)
			var closest := center + seg * proj
			var d_road := p.distance_to(closest)
			var rw := 1.0 - clampf((d_road - 4.4) / 3.8, 0.0, 1.0)
			max_w = maxf(max_w, rw * 0.92)

	# Wave 3: Curved Sandstone Highway from Crown Forge -> Oasis Bazaar Forge #5 (skirts east of Central Lagoon!)
	if GameConfig.POI_LOCATIONS.size() >= 5:
		var d_oasis_road := _dist_to_polyline(p, OASIS_ROAD_WAYPOINTS)
		var orw := 1.0 - clampf((d_oasis_road - 4.6) / 3.8, 0.0, 1.0)
		max_w = maxf(max_w, orw * 0.94)

	# Round 78: Mossy Forest Path (Highland -> Ancient Spirit Forest) & Basalt Canyon Trail (Crown -> Calcifer Caldera)
	var d_spirit_road := _dist_to_polyline(p, SPIRIT_FOREST_ROAD_WAYPOINTS)
	var sfrw := 1.0 - clampf((d_spirit_road - 4.4) / 3.8, 0.0, 1.0)
	max_w = maxf(max_w, sfrw * 0.90)

	var d_caldera_road := _dist_to_polyline(p, CALDERA_ROAD_WAYPOINTS)
	var crw := 1.0 - clampf((d_caldera_road - 4.4) / 3.8, 0.0, 1.0)
	max_w = maxf(max_w, crw * 0.90)

	return max_w


static func get_autumn_weight(x: float, z: float) -> float:
	var east_pos := Vector2(GameConfig.POI_LOCATIONS[2]["pos"].x, GameConfig.POI_LOCATIONS[2]["pos"].z)
	return _smoothstep01(1.0 - (Vector2(x, z).distance_to(east_pos) - 85.0) / 115.0)


static func get_snow_weight(x: float, z: float) -> float:
	_ensure_init()
	var snow := _get_snow_raw(x, z)
	var shore_fade := clampf((get_height(x, z) - (GameConfig.WATER_LEVEL + 0.5)) / 1.8, 0.0, 1.0)
	return snow * shore_fade


static func get_desert_weight(x: float, z: float) -> float:
	_ensure_init()
	var desert := _get_desert_raw(x, z)
	var shore_fade := clampf((get_height(x, z) - (GameConfig.WATER_LEVEL + 0.35)) / 1.6, 0.0, 1.0)
	return desert * shore_fade


static func get_oasis_green_weight(x: float, z: float) -> float:
	var oasis_center := Vector2(242.0, 224.0)
	var d := Vector2(x, z).distance_to(oasis_center)
	return _smoothstep01(1.0 - (d - 16.0) / 18.0)


static func get_ancient_forest_weight(x: float, z: float) -> float:
	_ensure_init()
	var raw := _get_ancient_forest_raw(x, z)
	if raw <= 0.001:
		return 0.0
	var h := get_height(x, z)
	var shore_fade := clampf((h - (GameConfig.WATER_LEVEL + 0.45)) / 1.6, 0.0, 1.0)
	var snow_m := 1.0 - _get_snow_raw(x, z)
	var desert_m := 1.0 - _get_desert_raw(x, z)
	return raw * shore_fade * snow_m * desert_m


static func get_mountain_rock_weight(x: float, z: float) -> float:
	_ensure_init()
	var h := get_height(x, z)
	var ny := get_normal(x, z).y
	var slope_w := _smoothstep01((0.86 - ny) / 0.24)
	var alpine_crag := _smoothstep01((h - 15.5) / 8.5) * _get_snow_raw(x, z) * 0.72
	var volc_crag := _smoothstep01((h - 13.5) / 7.5) * _get_volcanic_raw(x, z) * 0.78
	return clampf(maxf(slope_w, maxf(alpine_crag, volc_crag)), 0.0, 1.0)


static func get_volcanic_weight(x: float, z: float) -> float:
	_ensure_init()
	var raw := _get_volcanic_raw(x, z)
	if raw <= 0.001:
		return 0.0
	var shore_fade := clampf((get_height(x, z) - (GameConfig.WATER_LEVEL + 0.35)) / 1.6, 0.0, 1.0)
	return raw * shore_fade


static func get_caldera_lava_vein_weight(x: float, z: float) -> float:
	_ensure_init()
	var vw := _get_volcanic_raw(x, z)
	if vw <= 0.05:
		return 0.0
	var pos2 := Vector2(x, z)
	var cal_d := pos2.distance_to(VOLCANIC_CALDERA_CENTER)
	# Glowing magma veins along inner caldera wall (r=30..58m) & obsidian arena perimeter fissures (r=22..35m)
	var inner_rim := _smoothstep01((cal_d - 24.0) / 10.0) * (1.0 - _smoothstep01((cal_d - 52.0) / 22.0))
	var fissure := 1.0 - absf(_noise_detail.get_noise_2d(x * 0.65 + 140.0, z * 0.65 - 230.0))
	var hall_clear := _smoothstep01((pos2.distance_to(VOLCANIC_HALL_POS) - 10.0) / 6.0)
	var shrine_clear := _smoothstep01((pos2.distance_to(VOLCANIC_SHRINE_POS) - 8.5) / 5.5)
	return clampf(vw * inner_rim * pow(clampf(fissure, 0.0, 1.0), 1.6) * hall_clear * shrine_clear, 0.0, 1.0)


static func get_biome_id(x: float, z: float) -> String:
	if get_volcanic_weight(x, z) > 0.42:
		return "volcanic_caldera"
	if get_snow_weight(x, z) > 0.45:
		return "alpine_snow"
	if get_desert_weight(x, z) > 0.45:
		return "desert_oasis"
	if get_ancient_forest_weight(x, z) > 0.42:
		return "ancient_forest"
	if get_autumn_weight(x, z) > 0.45:
		return "autumn_sunstone"
	if get_height(x, z) < GameConfig.WATER_LEVEL + 1.8:
		return "coastal_beach"
	return "emerald_meadow"


static func get_biome_name_at(x: float, z: float) -> String:
	return get_biome_id(x, z)


static func sample_biome_weights_for_height(x: float, z: float, h: float) -> Vector4:
	_ensure_init()
	var snow_w: float = _get_snow_raw(x, z) * clampf((h - (GameConfig.WATER_LEVEL + 0.5)) / 1.8, 0.0, 1.0)
	var desert_w: float = _get_desert_raw(x, z) * clampf((h - (GameConfig.WATER_LEVEL + 0.35)) / 1.6, 0.0, 1.0)
	var volc_raw: float = _get_volcanic_raw(x, z)
	var volc_w: float = (volc_raw * clampf((h - (GameConfig.WATER_LEVEL + 0.35)) / 1.6, 0.0, 1.0)) if volc_raw > 0.001 else 0.0
	var oasis_g: float = get_oasis_green_weight(x, z)
	return Vector4(snow_w, desert_w, volc_w, oasis_g)


static func sample_splatmaps_fast(x: float, z: float, h: float, normal_y: float) -> Array[Color]:
	_ensure_init()
	var road := get_road_weight(x, z)
	var autumn := get_autumn_weight(x, z)
	var snow_raw := _get_snow_raw(x, z)
	var snow := snow_raw * clampf((h - (GameConfig.WATER_LEVEL + 0.5)) / 1.8, 0.0, 1.0)
	var desert_raw := _get_desert_raw(x, z)
	var desert := desert_raw * clampf((h - (GameConfig.WATER_LEVEL + 0.35)) / 1.6, 0.0, 1.0) * (1.0 - snow)

	var oasis_g := get_oasis_green_weight(x, z)
	var af_raw := _get_ancient_forest_raw(x, z)
	var af := af_raw * clampf((h - (GameConfig.WATER_LEVEL + 0.45)) / 1.6, 0.0, 1.0) * (1.0 - snow_raw) * (1.0 - desert_raw)
	var river_bank := get_river_bank_weight(x, z)
	var slope_w := _smoothstep01((0.86 - normal_y) / 0.24)
	var alpine_crag := _smoothstep01((h - 15.5) / 8.5) * snow_raw * 0.72
	var volc_raw := _get_volcanic_raw(x, z)
	var volc_crag := _smoothstep01((h - 13.5) / 7.5) * volc_raw * 0.78
	var m_rock := clampf(maxf(slope_w, maxf(alpine_crag, volc_crag)), 0.0, 1.0)

	var volc_w := volc_raw * clampf((h - (GameConfig.WATER_LEVEL + 0.35)) / 1.6, 0.0, 1.0)
	var lava_vein := 0.0
	var volc_ash := 0.0
	var volc_basin := 0.0
	if volc_w > 0.005:
		var pos2 := Vector2(x, z)
		var cal_d := pos2.distance_to(VOLCANIC_CALDERA_CENTER)
		volc_basin = volc_w * (1.0 - _smoothstep01((cal_d - 32.0) / 10.0))
		volc_ash = volc_w * _smoothstep01((cal_d - 38.0) / 28.0)
		var inner_rim := _smoothstep01((cal_d - 24.0) / 10.0) * (1.0 - _smoothstep01((cal_d - 52.0) / 22.0))
		var fissure := 1.0 - absf(_noise_detail.get_noise_2d(x * 0.65 + 140.0, z * 0.65 - 230.0))
		var hall_clear := _smoothstep01((pos2.distance_to(VOLCANIC_HALL_POS) - 10.0) / 6.0)
		var shrine_clear := _smoothstep01((pos2.distance_to(VOLCANIC_SHRINE_POS) - 8.5) / 5.5)
		lava_vein = clampf(volc_w * inner_rim * pow(clampf(fissure, 0.0, 1.0), 1.6) * hall_clear * shrine_clear, 0.0, 1.0)

	# biome_splatmap_a: R=road, G=autumn, B=snow, A=desert
	# biome_splatmap_b: R=oasis_green, G=ancient_forest, B=river_bank, A=mountain_rock
	# biome_splatmap_c: R=volcanic_caldera, G=lava_vein, B=volcanic_ash, A=obsidian_basin
	return [
		Color(clampf(road, 0.0, 1.0), clampf(autumn, 0.0, 1.0), clampf(snow, 0.0, 1.0), clampf(desert, 0.0, 1.0)),
		Color(clampf(oasis_g, 0.0, 1.0), clampf(af, 0.0, 1.0), clampf(river_bank, 0.0, 1.0), clampf(m_rock, 0.0, 1.0)),
		Color(clampf(volc_w, 0.0, 1.0), clampf(lava_vein, 0.0, 1.0), clampf(volc_ash, 0.0, 1.0), clampf(volc_basin, 0.0, 1.0))
	]


static func get_vertex_weights(x: float, z: float) -> Color:
	var road := get_road_weight(x, z)
	var autumn := get_autumn_weight(x, z)
	var sand := 1.0 - clampf((get_height(x, z) - (GameConfig.WATER_LEVEL + 0.6)) / 2.2, 0.0, 1.0)
	var snow := get_snow_weight(x, z)
	return Color(road, autumn, sand, snow)


static func is_poi_clearing(x: float, z: float, margin: float = 4.0) -> bool:
	var p := Vector2(x, z)
	for poi in GameConfig.POI_LOCATIONS:
		var p3: Vector3 = poi["pos"]
		if p.distance_to(Vector2(p3.x, p3.z)) < float(poi["radius"]) + margin:
			return true
	return false
