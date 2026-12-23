class_name WorldBuilder
extends Node3D

var forges: Array = []
var chests: Array = []
var jump_pads: Array = []
var shrines: Array = []
var spawn_points: Array[Vector3] = []
var grass_count: int = 0
var flower_count: int = 0
var firefly_emitters: Array = []
var starfall_emitter: GPUParticles3D = null
var road_landmark_count: int = 0
var archway_count: int = 0
var banner_count: int = 0
var wildlife_count: int = 0
var butterfly_count: int = 0
var sunshaft_count: int = 0
var fountain_node: Node3D = null
var crown_monument_node: Node3D = null
var wind_spire_node: Node3D = null
var signpost_count: int = 0
var cloud_count: int = 0
var outpost_count: int = 0
var bridge_count: int = 0
var tent_count: int = 0
var windmill_count: int = 0
var lighthouse_node: Node3D = null
var _lighthouse_beacon: Node3D = null
var harbor_pier_node: Node3D = null
var harbor_boat_node: Node3D = null
var seaside_bakery_node: Node3D = null
var bathhouse_arch_node: Node3D = null
var onsen_pool_node: Node3D = null
var forest_stag_altar_pos: Vector3 = Vector3.ZERO
var catbus_stops: Array[Node3D] = []
var laputa_shrine_node: Node3D = null
var wind_pavilion_node: Node3D = null
var airship_dock_node: Node3D = null
var herb_greenhouse_node: Node3D = null
var scroll_desk_count: int = 0
var clockwork_station_node: Node3D = null
var spirit_bridge_nodes: Array[Node3D] = []
var _station_clock_hand: Node3D = null
var spirit_express_train_node: Node3D = null
var spirit_express_angle: float = 2.68
var spirit_express_orbit_radius: float = 215.0
var spirit_express_docked: bool = false
var seaplane_cove_node: Node3D = null
var _seaplane_prop: Node3D = null
var _seaplane_base_y: float = 0.0
var coastal_boathouse_node: Node3D = null
var tidal_treasure_node: Node3D = null
var tidal_treasure_active: bool = false
var tidal_treasure_spots: Array[Vector3] = []
var _tidal_base_y: float = 0.0
var whisper_shop_node: Node3D = null
var _antique_clock_hand: Node3D = null
var sunflower_windmill_node: Node3D = null
var _sunflower_wheel: Node3D = null
var bamboo_moon_shrine_node: Node3D = null
var _moon_altar_orb: Node3D = null
var _moon_altar_base_y: float = 2.88
var starlight_balloon_node: Node3D = null
var _balloon_burner_flame: Node3D = null
var starlight_balloon_angle: float = -2.25
var starlight_balloon_orbit_rx: float = 188.0
var starlight_balloon_orbit_rz: float = 152.0
var marsh_house_node: Node3D = null
var paper_observatory_node: Node3D = null
var _wind_vane_spinner: Node3D = null
var alpine_frost_shrine_node: Node3D = null
var _frost_crystal_core: Node3D = null
var _frost_crystal_base_y: float = 2.95
var frost_wyrm_arena_pos: Vector3 = Vector3.ZERO
var frost_wyrm_arena_node: Node3D = null
var alpine_snowfall_emitter: GPUParticles3D = null
var alpine_chalet_count: int = 0
var alpine_snow_pine_count: int = 0
var desert_oasis_shrine_node: Node3D = null
var _mirage_sun_core: Node3D = null
var _mirage_sun_base_y: float = 2.88
var sun_sphinx_arena_pos: Vector3 = Vector3.ZERO
var sun_sphinx_arena_node: Node3D = null
var desert_sand_motes_emitter: GPUParticles3D = null
var desert_pavilion_count: int = 0
var desert_palm_count: int = 0
# Wave 3 + Round 53: Biome Architecture 2.0, Enterable Interiors (8 Total), Watchtower Ruins, Biome #5 Ancient Spirit Forest, Biome #6 Volcanic Caldera, Viaduct Train & Visible Catbus!
var biome_splatmap_a_tex: ImageTexture = null
var biome_splatmap_b_tex: ImageTexture = null
var biome_splatmap_c_tex: ImageTexture = null
var enterable_building_count: int = 0
var grand_two_story_count: int = 0
var upper_floor_chest_count: int = 0
var upper_floor_pickup_spots: Array[Dictionary] = []
var enterable_stair_entries: Array[Dictionary] = []
var built_world_seed: int = 0
var last_build_stage_ms: Dictionary = {}
var _last_terrain_mesh_ms: int = 0
var _last_terrain_collider_ms: int = 0
var _last_terrain_cache_hit: bool = false
var _last_flora_cache_hit: bool = false
var _last_riverbank_cache_hit: bool = false
var _terrain_height_grid: PackedFloat32Array = PackedFloat32Array()

static var _cached_terrain_uvs: PackedVector2Array = PackedVector2Array()
static var _cached_terrain_indices: PackedInt32Array = PackedInt32Array()
const RoofCap := preload("res://scripts/world/roof_cap_collider.gd")
var roof_cap_count: int = 0
const TERRAIN_SEED_CACHE_MAX: int = 2


static func clear_terrain_cache() -> void:
	if Engine.get_main_loop() is SceneTree:
		var gc_nd := (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameConfig")
		if gc_nd != null and gc_nd.has_method("clear_runtime_terrain_cache"):
			gc_nd.call("clear_runtime_terrain_cache")


static func clear_flora_cache() -> void:
	if Engine.get_main_loop() is SceneTree:
		var gc_nd := (Engine.get_main_loop() as SceneTree).root.get_node_or_null("GameConfig")
		if gc_nd != null and gc_nd.has_method("clear_runtime_flora_cache"):
			gc_nd.call("clear_runtime_flora_cache")
var _balcony_leap_rings: Array[Node3D] = []
var _enterable_clearings: Array[Vector3] = []
var volcanic_boss_arena_pos: Vector3 = Vector3.ZERO
var caldera_shrine_node: Node3D = null
var _caldera_ember_core: Node3D = null
var _caldera_ember_base_y: float = 2.95
var volcanic_hall_node: Node3D = null
var bathhouse_annex_node: Node3D = null
var volcanic_geyser_nodes: Array[Node3D] = []
var volcanic_tree_count: int = 0
var caldera_ember_emitter: GPUParticles3D = null
var watchtower_ruin_count: int = 0
var watchtower_updraft_nodes: Array[Node3D] = []
# Round 54: Laputa Floating Sky Citadel, 3 Sky-Lift Towers, Enterable #9-#11, Tactical Barrels & Cozy Training Arena!
const LAPUTA_CITADEL_POS := Vector3(64.0, 44.0, -26.0)
const WINDMILL_HOUSE_POS := Vector2(148.0, -102.0)
const SKY_LIFT_TOWER_SPECS := [
	{"id": "sky_lift_nw", "pos": Vector2(26.0, -54.0), "name": "หอสายลมเหนือปราสาท", "name_en": "North Sky-Lift Tower"},
	{"id": "sky_lift_ne", "pos": Vector2(108.0, -42.0), "name": "หอสายลมตะวันออก", "name_en": "East Sky-Lift Tower"},
	{"id": "sky_lift_s", "pos": Vector2(62.0, 18.0), "name": "หอสายลมใต้ปราสาท", "name_en": "South Sky-Lift Tower"},
]
var laputa_citadel_node: Node3D = null
var laputa_sky_chest: Node3D = null
var laputa_dive_rings: Array[Node3D] = []
var _laputa_crystal: Node3D = null
var _laputa_crystal_base_y: float = -4.2
var sky_lift_nodes: Array[Node3D] = []
var _sky_lift_vanes: Array[Node3D] = []
var enterable_windmill_node: Node3D = null
var _enterable_windmill_rotor: Node3D = null
var enterable_boathouse_node: Node3D = null
var _enterable_boathouse_pos2: Vector2 = Vector2(-95.0, 373.0)
var tactical_props: Array = []
var tactical_barrels: Array = []
var training_dummies: Array = []
var _tactical_props_root: Node3D = null
var _training_dummies_root: Node3D = null
# Round 55: Patrolling Royal Sky Airship, Hot-Zone Golden Forge Ring, 5 Guild Bounty Notice Boards, 3 Gale Ring Launchers & Enterable Phase 4 (#12-#13)!
const SKY_AIRSHIP_ALTITUDE: float = 58.0
const SKY_AIRSHIP_ORBIT_RX: float = 245.0
const SKY_AIRSHIP_ORBIT_RZ: float = 210.0
const ENTERABLE_GREENHOUSE_POS := Vector2(86.0, -138.0)
const GALE_RING_PAD_SPECS := [
	{"id": "gale_ring_sw", "pos": Vector2(-195.0, 295.0), "name": "วงแหวนลมชายฝั่งใต้", "name_en": "SW Coastal Wind-Ring"},
	{"id": "gale_ring_nw", "pos": Vector2(-248.0, -132.0), "name": "วงแหวนลมสันเขาหิมะ", "name_en": "NW Alpine Wind-Ring"},
	{"id": "gale_ring_se", "pos": Vector2(296.0, 88.0), "name": "วงแหวนลมหน้าผาตะวันออก", "name_en": "SE Cliff Wind-Ring"},
]
var sky_airship_node: Node3D = null
var sky_airship_heading: float = 0.0
var sky_airship_angle: float = 0.35
var _airship_prop_l: Node3D = null
var _airship_prop_r: Node3D = null
var hot_zone_ring_node: Node3D = null
var bounty_board_nodes: Array[Node3D] = []
var gale_ring_pads: Array[Node3D] = []
# Round 61: 3 Interactive Oasis Sun-Sail Launch Pads (SE Desert / Sunstone Canyon / Highland South)!
const SUN_SAIL_PAD_SPECS := [
	{
		"id": "oasis_dunes_sail",
		"name": "แท่นใบเรือลมเนินทรายโอเอซิส",
		"name_en": "Oasis Dunes Sun-Sail Pad",
		"pos": Vector2(268.0, 232.0),
		"dir": Vector3(-0.756, 0.0, -0.654)
	},
	{
		"id": "sunstone_canyon_sail",
		"name": "แท่นใบเรือลมหุบเขาซันสโตน",
		"name_en": "Sunstone Canyon Sun-Sail Pad",
		"pos": Vector2(268.0, 42.0),
		"dir": Vector3(-0.988, 0.0, -0.155)
	},
	{
		"id": "highland_south_sail",
		"name": "แท่นใบเรือลมทุ่งเนินใต้",
		"name_en": "Highland South Sun-Sail Pad",
		"pos": Vector2(86.0, 258.0),
		"dir": Vector3(-0.316, 0.0, -0.949)
	}
]
var sun_sail_pads: Array[Dictionary] = []
var enterable_lighthouse_node: Node3D = null
var _enterable_lighthouse_beam: Node3D = null
var _enterable_lighthouse_pos2: Vector2 = Vector2(-259.0, 268.0)
var enterable_greenhouse_node: Node3D = null
# Round 57: 4 Bi-Directional Studio Ghibli Sky-Cable Ziplines, 3 Unlockable Ancient Spirit Vaults & Enterable Phase 5 (#14-#15)!
const ZIPLINE_PULLEY_LOCAL := Vector3(0.0, 5.35, 0.95)
const ZIPLINE_ROUTE_SPECS := [
	{
		"id": "crown_sunstone",
		"name": "Crown <-> Sunstone",
		"dest_a": "ป้อมปราการกลาง (Crown)",
		"dest_b": "หมู่บ้านใบไม้ร่วง (Sunstone)",
		"pos_a": Vector2(36.0, -8.0),
		"pos_b": Vector2(182.0, -82.0)
	},
	{
		"id": "crown_timberwood",
		"name": "Crown <-> Timberwood",
		"dest_a": "ป้อมปราการกลาง (Crown)",
		"dest_b": "หมู่บ้านหิมะอัลไพน์ (Timberwood)",
		"pos_a": Vector2(-54.0, -14.0),
		"pos_b": Vector2(-160.0, -188.0)
	},
	{
		"id": "crown_highland",
		"name": "Crown <-> Highland",
		"dest_a": "ป้อมปราการกลาง (Crown)",
		"dest_b": "หอคอยฝั่งใต้ (Highland)",
		"pos_a": Vector2(0.0, 54.0),
		"pos_b": Vector2(-88.0, 182.0)
	},
	{
		"id": "sunstone_oasis",
		"name": "Sunstone <-> Oasis Bazaar",
		"dest_a": "หมู่บ้านใบไม้ร่วง (Sunstone)",
		"dest_b": "ตลาดโอเอซิส (Oasis Bazaar)",
		"pos_a": Vector2(256.0, -84.0),
		"pos_b": Vector2(252.0, 138.0)
	},
	{
		"id": "highland_spirit_forest",
		"name": "Highland <-> Ancient Spirit Forest",
		"dest_a": "หอคอยฝั่งใต้ (Highland)",
		"dest_b": "ป่าวิญญาณโบราณ (Spirit Forest)",
		"pos_a": Vector2(-128.0, 214.0),
		"pos_b": Vector2(-228.0, 172.0)
	},
	{
		"id": "timber_caldera",
		"name": "Timberwood <-> Calcifer Caldera",
		"dest_a": "หมู่บ้านหิมะอัลไพน์ (Timberwood)",
		"dest_b": "ปล่องภูเขาไฟคัลซิเฟอร์ (Caldera)",
		"pos_a": Vector2(-124.0, -224.0),
		"pos_b": Vector2(-12.0, -284.0)
	}
]
const SPIRIT_VAULT_DOOR_SLIDE: float = 1.35
const SPIRIT_VAULT_INTERIOR_LOCAL := Vector3(0.0, 0.34, -0.58)
const SPIRIT_VAULT_SPECS := [
	{
		"id": "timberwood_vault",
		"name": "ห้องนิรภัยวิญญาณทิมเบอร์วูด",
		"name_en": "Timberwood Alpine Vault",
		"pos": Vector2(-220.0, -234.0),
		"rot_y": 54.0,
		"accent": Color(0.56, 0.92, 1.0)
	},
	{
		"id": "sunstone_vault",
		"name": "ห้องนิรภัยวิญญาณซันสโตน",
		"name_en": "Sunstone Autumn Vault",
		"pos": Vector2(256.0, -124.0),
		"rot_y": -75.0,
		"accent": Color(1.0, 0.80, 0.34)
	},
	{
		"id": "caldera_vault",
		"name": "ห้องนิรภัยวิญญาณภูเขาไฟคัลซิเฟอร์",
		"name_en": "Calcifer Caldera Vault",
		"pos": Vector2(18.0, -356.0),
		"rot_y": 0.0,
		"accent": Color(1.0, 0.54, 0.18)
	}
]
const ENTERABLE_KODAMA_TREEHOUSE_POS := Vector2(-262.0, 174.0)
const ENTERABLE_DESERT_TEA_INN_POS := Vector2(258.0, 162.0)
# Round 62: Enterable Buildings Phase 6 (#16 Sunstone Clocktower & #17 Koriko Seaside Inn)!
const ENTERABLE_CLOCKTOWER_POS := Vector2(262.0, -214.0)
const ENTERABLE_KORIKO_INN_POS := Vector2(-304.0, -18.0)
# Round 63: 3 Interactive Spirit Night-Market Ramen & Dango Stalls & 3 Moon-Festival Sky Lantern Release Altars!
const NIGHT_MARKET_STALL_SPECS := [
	{
		"id": "crown_night_market",
		"name": "ร้านราเมงและดังโงะป้อมปราการกลาง",
		"name_en": "Crown Plaza Night-Market Stall",
		"pos": Vector2(-7.0, -25.0),
		"face": Vector2(0.0, 0.0)
	},
	{
		"id": "highland_night_market",
		"name": "ร้านราเมงและดังโงะหอคอยฝั่งใต้",
		"name_en": "Highland Plaza Night-Market Stall",
		"pos": Vector2(-94.0, 251.0),
		"face": Vector2(-101.0, 230.0)
	},
	{
		"id": "oasis_night_market",
		"name": "ร้านราเมงและดังโงะตลาดโอเอซิส",
		"name_en": "Oasis Bazaar Night-Market Stall",
		"pos": Vector2(204.0, 202.0),
		"face": Vector2(232.0, 198.0)
	}
]
const SKY_LANTERN_ALTAR_SPECS := [
	{
		"id": "sakura_hill_altar",
		"name": "แท่นปล่อยโคมลอยเนินซากุระ",
		"name_en": "Sakura Hill Sky Lantern Altar",
		"pos": Vector2(156.0, 4.0)
	},
	{
		"id": "alpine_vista_altar",
		"name": "แท่นปล่อยโคมลอยสันเขาอัลไพน์",
		"name_en": "Alpine Vista Sky Lantern Altar",
		"pos": Vector2(-142.0, -112.0)
	},
	{
		"id": "coastal_bluff_altar",
		"name": "แท่นปล่อยโคมลอยหน้าผาชายฝั่ง",
		"name_en": "Coastal Bluff Sky Lantern Altar",
		"pos": Vector2(-256.0, 34.0)
	}
]
var night_market_stalls: Array[Dictionary] = []
var sky_lantern_altars: Array[Dictionary] = []
# Round 64: 3 Aerial Sky-Glider Wind-Ring Boost Courses (12 Rings) & 3 Enchanted Ghibli Wishing Wells!
const SKY_RING_COURSE_SPECS := [
	{
		"id": "laputa_crown_course",
		"name": "เส้นทางลมลาพิวต้า -> ป้อมกลาง",
		"name_en": "Laputa -> Crown Sky Course",
		"rings": [
			{"id": "laputa_crown_0", "pos": Vector2(44.0, -22.0), "alt_off": 28.0},
			{"id": "laputa_crown_1", "pos": Vector2(31.5, -2.0), "alt_off": 24.5},
			{"id": "laputa_crown_2", "pos": Vector2(19.0, 18.0), "alt_off": 21.5},
			{"id": "laputa_crown_3", "pos": Vector2(6.0, 38.0), "alt_off": 18.0}
		]
	},
	{
		"id": "frostpeak_valley_course",
		"name": "เส้นทางลมหิมะฟรอสต์พีค",
		"name_en": "Frostpeak Valley Sky Course",
		"rings": [
			{"id": "frostpeak_valley_0", "pos": Vector2(-215.0, -165.0), "alt_off": 24.0},
			{"id": "frostpeak_valley_1", "pos": Vector2(-188.0, -136.0), "alt_off": 21.5},
			{"id": "frostpeak_valley_2", "pos": Vector2(-154.0, -112.0), "alt_off": 19.0},
			{"id": "frostpeak_valley_3", "pos": Vector2(-118.0, -92.0), "alt_off": 16.5}
		]
	},
	{
		"id": "sunstone_oasis_course",
		"name": "เส้นทางลมซันสโตน -> โอเอซิส",
		"name_en": "Sunstone -> Oasis Sky Course",
		"rings": [
			{"id": "sunstone_oasis_0", "pos": Vector2(240.0, -56.0), "alt_off": 24.0},
			{"id": "sunstone_oasis_1", "pos": Vector2(256.0, 4.0), "alt_off": 21.5},
			{"id": "sunstone_oasis_2", "pos": Vector2(258.0, 66.0), "alt_off": 19.0},
			{"id": "sunstone_oasis_3", "pos": Vector2(248.0, 128.0), "alt_off": 16.5}
		]
	}
]
const WISHING_WELL_SPECS := [
	{
		"id": "crown_wishing_well",
		"name": "บ่อน้ำอธิษฐานป้อมกลาง",
		"name_en": "Crown Plaza Wishing Well",
		"pos": Vector2(-17.5, 18.0)
	},
	{
		"id": "sunstone_wishing_well",
		"name": "บ่อน้ำอธิษฐานซันสโตน",
		"name_en": "Sunstone Garden Wishing Well",
		"pos": Vector2(211.0, -92.0)
	},
	{
		"id": "timber_wishing_well",
		"name": "บ่อน้ำอธิษฐานทิมเบอร์วูด",
		"name_en": "Timberwood Alpine Wishing Well",
		"pos": Vector2(-164.0, -203.0)
	}
]
var sky_glider_rings: Array[Dictionary] = []
var _sky_ring_anims: Array[Dictionary] = []
var wishing_wells: Array[Dictionary] = []
var zipline_routes: Array[Dictionary] = []
var _zipline_pulley_wheels: Array[Node3D] = []
var spirit_vaults: Array[Dictionary] = []
var enterable_kodama_treehouse_node: Node3D = null
var enterable_desert_tea_inn_node: Node3D = null
var enterable_clocktower_node: Node3D = null
var enterable_koriko_inn_node: Node3D = null
var spirit_lantern_nodes: Array[Node3D] = []
# Round 59: 6 Scenic Interactive Ghibli Fishing Piers (riverbanks, Oasis spring lagoon, tranquil coastal coves)!
const FISHING_PIER_DECK_Y: float = 0.32
const FISHING_PIER_DECK_SIZE := Vector3(3.24, 0.32, 4.70)
const FISHING_PIER_DECK_CENTER_Z: float = 0.23
const FISHING_PIER_WATER_OFFSET_Z: float = 4.65
const FISHING_PIER_SPECS := [
	{
		"id": "meadow_river_pier",
		"name": "ท่าตกปลาริมธารทุ่งหญ้า",
		"name_en": "Whispering Riverbank Pier",
		"mode": "probe_dir",
		"start": Vector2(18.0, -56.0),
		"dir": Vector2(0.0, -1.0),
		"max_dist": 42.0
	},
	{
		"id": "central_lagoon_pier",
		"name": "ท่าตกปลาทะเลสาบกลางเกาะ",
		"name_en": "Emerald Lagoon Pier",
		"mode": "probe_dir",
		"start": Vector2(58.0, 154.0),
		"dir": Vector2(0.574, -0.819),
		"max_dist": 78.0
	},
	{
		"id": "oasis_spring_pier",
		"name": "ท่าตกปลาสายน้ำโอเอซิส",
		"name_en": "Oasis Spring Lagoon Pier",
		"mode": "probe_dir",
		"start": Vector2(164.0, 300.0),
		"dir": Vector2(-1.0, 0.0),
		"max_dist": 56.0
	},
	{
		"id": "ponyo_cove_pier",
		"name": "ท่าตกปลาอ่าวโปเนียว",
		"name_en": "Ponyo Sunlit Cove Pier",
		"mode": "coast_angle",
		"angle": 0.94
	},
	{
		"id": "sunstone_cove_pier",
		"name": "ท่าตกปลาอ่าวใบไม้ร่วง",
		"name_en": "Sunstone Autumn Cove Pier",
		"mode": "coast_angle",
		"angle": -0.16
	},
	{
		"id": "moonlight_cove_pier",
		"name": "ท่าตกปลาอ่าวจันทราตะวันตก",
		"name_en": "West Moonlight Cove Pier",
		"mode": "coast_angle",
		"angle": -2.86
	}
]
var fishing_spots: Array[Dictionary] = []
var _fishing_spot_placements: Array[Dictionary] = []
var viaduct_arch_count: int = 0
var ancient_forest_tree_count: int = 0
var ancient_forest_motes_emitter: GPUParticles3D = null
var visible_catbus_node: Node3D = null
var _catbus_travel_t: float = 0.0
var _catbus_pause_timer: float = 0.0
var _catbus_last_stop_idx: int = -1
var _catbus_legs: Array[Node3D] = []
var _catbus_tail: Node3D = null
var _train_prev_pos: Vector3 = Vector3.ZERO
var _train_frame_delta: Vector3 = Vector3.ZERO
var _train_has_pose: bool = false
var _viaduct_deck_heights: PackedFloat32Array = PackedFloat32Array()
var _watchtower_crystals: Array[Node3D] = []
var _interior_chest_spots: Array[Dictionary] = []
const VIADUCT_RING_SAMPLES: int = 96
const VIADUCT_DECK_LOCAL_Y: float = 6.2
var moon_parcel_node: Node3D = null
var moon_parcel_active: bool = false
var moon_parcel_falling: bool = false
var moon_parcel_landing_pos: Vector3 = Vector3.ZERO
var _moon_parcel_chute: Node3D = null
var _moon_parcel_beam: Node3D = null
var _floating_sky_lanterns: Array[Dictionary] = []
var floating_lantern_count: int = 0
var _harbor_boat_base_y: float = -1.70
var dragon_statue_count: int = 0
var clock_tower_node: Node3D = null
var _clock_hand: Node3D = null
var market_stall_count: int = 0
var boss_altar_node: Node3D = null
var observatory_count: int = 0
var _astrolabe_rings: Array[Node3D] = []
var waterwheel_mill_count: int = 0
var stone_bridge_count: int = 0
var bounty_board_count: int = 0
var wishing_fountain_count: int = 0
var wishing_fountain_node: Node3D = null
var sakura_arch_count: int = 0
var aurora_ribbon_count: int = 0
var moon_flower_count: int = 0
var village_lantern_count: int = 0
var twilight_firefly_count: int = 0
var shore_foam_count: int = 0
var firefly_glade_positions: Array[Vector3] = []
var ocean_material: ShaderMaterial = null
var terrain_shader_mat: ShaderMaterial = null
var grass_shader_mat: ShaderMaterial = null
var wildflower_shader_mat: ShaderMaterial = null
var banner_shader_mats: Array[ShaderMaterial] = []
var grass_chunk_nodes: Array[MultiMeshInstance3D] = []
var wildflower_chunk_nodes: Array[MultiMeshInstance3D] = []
var _village_lantern_lights: Array[OmniLight3D] = []
var _moon_flower_lights: Array[OmniLight3D] = []
var _village_lantern_globe_mat: StandardMaterial3D = null
var _moon_flower_petal_mats: Array[StandardMaterial3D] = []
var _active_weather_id: String = "clear"
var _landmark_ambient_emitters: Array[AudioStreamPlayer3D] = []
var _hearth_ambient_emitters: Array[AudioStreamPlayer3D] = []
var sky_label3d_total_before_ma: int = 0
var sky_label3d_visible_after_ma: int = 0
var _tod_tween: Tween = null
var _weather_cloud_speed_mult: float = 1.0
var _shore_foam_nodes: Array[Node3D] = []
var _waterwheel_blades: Array[Node3D] = []
var _bounty_crests: Array[Node3D] = []
var _wishing_lotuses: Array[Node3D] = []
var mana_barrels: Array = []
var wind_gates: Array = []
var secret_relics: Array = []
var teleporters: Array = []
var autumn_leaves_emitter: GPUParticles3D = null
var sakura_petals_emitter: GPUParticles3D = null
var highland_snow_emitter: GPUParticles3D = null
var dandelion_fluff_emitter: GPUParticles3D = null
var _world_env_node: WorldEnvironment = null
var _sun_light_node: DirectionalLight3D = null
var _world_env: WorldEnvironment = null
var _sun_light: DirectionalLight3D = null
var _sky_fill_light: DirectionalLight3D = null
var _sky_mat: ProceduralSkyMaterial = null
var _cloud_shader_mat: ShaderMaterial = null
var _cloud_fallback_mat: StandardMaterial3D = null
var _ambient_fireflies_root: Node3D = null
var _firefly_glades_root: Node3D = null
var _firefly_glade_mat: StandardMaterial3D = null
var _aurora_root: Node3D = null
var _aurora_entries: Array[Dictionary] = []
var _sun_shaft_entries: Array[Dictionary] = []
var _drop_zone_landing_rings: Array[Dictionary] = []
var current_live_tod: String = "morning"

var _wildlife_critters: Array[Dictionary] = []
var _sky_clouds: Array[Dictionary] = []
var _windmill_sails: Array[Node3D] = []
var _culled_mesh_count: int = 0
var omni_fade_configured_count: int = 0
var _regional_particle_emitters: Array[Dictionary] = []
var _particle_cull_accum: float = 0.35
var _culled_omni_lights: Array[Dictionary] = []
var _cached_gale_ring_halos: Array[Node3D] = []
var _cached_dive_ring_tori: Array[Node3D] = []
var tree_multimesh_count: int = 0
var tree_collision_chunk_count: int = 0
var bush_multimesh_count: int = 0
var rock_multimesh_count: int = 0
var placed_tree_records: Array[Dictionary] = []
var placed_bush_records: Array[Dictionary] = []
var placed_rock_records: Array[Dictionary] = []
var viaduct_multimesh_count: int = 0
var viaduct_collider_body_count: int = 0
var anim_culled_nodes_last_frame: int = 0
const PROP_ANIM_CULL_RADIUS: float = 95.0
var _glb_mesh_cache: Dictionary = {}
const MAX_ACTIVE_OMNI_LIGHTS: int = 16
const OMNI_LIGHT_CULL_RADIUS: float = 45.0
var _enterable_building_bounds: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()
var flora_water_builder: WorldFloraAndWaterBuilder = null


func _fwb() -> WorldFloraAndWaterBuilder:
	if flora_water_builder == null:
		flora_water_builder = WorldFloraAndWaterBuilder.new(self)
	return flora_water_builder


func build_world(seed_val: int, chest_script: Script, forge_script: Script, jump_pad_script: Script = null, shrine_script: Script = null) -> void:
	built_world_seed = seed_val
	TerrainMath.init_seed(seed_val)
	_rng.seed = seed_val
	_culled_mesh_count = 0
	_regional_particle_emitters.clear()
	_particle_cull_accum = 0.35
	_enterable_building_bounds.clear()
	_world_env = null
	_sun_light = null
	_sky_fill_light = null
	_sky_mat = null
	_cloud_shader_mat = null
	_cloud_fallback_mat = null
	_ambient_fireflies_root = null
	_firefly_glades_root = null
	_firefly_glade_mat = null
	_aurora_root = null
	_aurora_entries.clear()
	_sun_shaft_entries.clear()
	_drop_zone_landing_rings.clear()
	current_live_tod = _normalize_tod_id(GameConfig.time_of_day)
	_enterable_boathouse_pos2 = _compute_seaside_boathouse_pos2()
	_enterable_lighthouse_pos2 = _compute_enterable_lighthouse_pos2()
	_compute_fishing_pier_placements()
	grand_two_story_count = 0
	upper_floor_chest_count = 0
	upper_floor_pickup_spots.clear()
	enterable_stair_entries.clear()
	_balcony_leap_rings.clear()
	_enterable_clearings.clear()
	# Round 60: Register Frostpeak Glacier Wyrm Arena clearing EARLY before trees, rocks, chests & spawns build!
	var fwyrm_clear := TerrainMath.FROST_WYRM_ARENA_CENTER
	_enterable_clearings.append(Vector3(fwyrm_clear.x, fwyrm_clear.y, 21.0))
	# Round 61: Register Dune Sphinx Sun-Guardian Arena clearing & 3 Oasis Sun-Sail Launch Pads EARLY!
	var sphinx_clear := TerrainMath.SUN_SPHINX_ARENA_CENTER
	_enterable_clearings.append(Vector3(sphinx_clear.x, sphinx_clear.y, 21.0))
	for ssp_raw in SUN_SAIL_PAD_SPECS:
		var ssp: Dictionary = ssp_raw
		var sp2: Vector2 = ssp["pos"]
		_enterable_clearings.append(Vector3(sp2.x, sp2.y, 6.5))
	# Round 62: Register Enterable #16 Sunstone Clocktower & #17 Koriko Seaside Inn clearings EARLY (r=24.0m)!
	_enterable_clearings.append(Vector3(ENTERABLE_CLOCKTOWER_POS.x, ENTERABLE_CLOCKTOWER_POS.y, 24.0))
	_enterable_clearings.append(Vector3(ENTERABLE_KORIKO_INN_POS.x, ENTERABLE_KORIKO_INN_POS.y, 24.0))
	# Round 63: Register 3 Spirit Night-Market Ramen/Dango Stalls (r=5.5m) & 3 Sky Lantern Release Altars (r=7.5m) EARLY!
	for nms_raw in NIGHT_MARKET_STALL_SPECS:
		var nms: Dictionary = nms_raw
		var nmp2: Vector2 = nms["pos"]
		_enterable_clearings.append(Vector3(nmp2.x, nmp2.y, 5.5))
	for sla_raw in SKY_LANTERN_ALTAR_SPECS:
		var sla: Dictionary = sla_raw
		var slap2: Vector2 = sla["pos"]
		_enterable_clearings.append(Vector3(slap2.x, slap2.y, 7.5))
	# Round 64: Register 3 Enchanted Wishing Wells early (r=5.5m) before trees, rocks, chests & spawns build!
	for ww_raw in WISHING_WELL_SPECS:
		var ww: Dictionary = ww_raw
		var wwp2: Vector2 = ww["pos"]
		_enterable_clearings.append(Vector3(wwp2.x, wwp2.y, 5.5))

	var _t_bw0: int = Time.get_ticks_msec()
	_build_lighting_and_sky()
	var _t_bw1: int = Time.get_ticks_msec()
	_build_terrain_mesh()
	var _t_bw2: int = Time.get_ticks_msec()
	_build_water_plane()
	var _t_bw3: int = Time.get_ticks_msec()
	_build_pois_and_forges(forge_script)
	var _t_bw4: int = Time.get_ticks_msec()
	_build_road_landmarks()
	_build_stone_archways()
	_build_royal_banners()
	_build_nature_and_rocks()
	var _t_bw4b: int = Time.get_ticks_msec()
	_build_meadow_flora()
	var _t_bw5: int = Time.get_ticks_msec()
	_build_ambient_fireflies()
	_build_twilight_starfall()
	_build_sky_wildlife()
	_build_crystal_fountain()
	_build_poi_monuments()
	_build_poi_signposts()
	_build_campfire_outposts()
	_build_adventurer_tents()
	_build_windmill_towers()
	_build_coastal_lighthouse()
	_build_coastal_harbor()
	_build_seaside_bakery()
	_build_spirit_bathhouse_arch()
	_build_onsen_hot_spring()
	_build_bathhouse_annex()
	_build_forest_stag_clearing()
	_build_catbus_meadow_stops()
	_build_laputa_guardian_shrine()
	_build_floating_sky_lanterns()
	_build_sakura_wind_chime_pavilion()
	_build_sky_airship_dock()
	_build_witch_herb_greenhouse()
	_build_clockwork_train_station()
	_build_spirit_bridge_shrines()
	_build_spirit_express_viaduct()
	_build_spirit_express_train()
	_build_visible_catbus_shuttle()
	_build_adriatic_seaplane_cove()
	_build_coastal_boathouse()
	_build_tidal_treasure_chest()
	_build_whisper_antique_shop()
	_build_sunflower_windmill()
	_build_bamboo_moon_shrine()
	_build_starlight_balloon_and_parcel()
	_build_marsh_house_mansion()
	_build_paper_plane_observatory()
	_build_alpine_snow_region()
	_build_desert_oasis_region()
	_build_ancient_spirit_forest_region()
	_build_volcanic_caldera_region()
	_build_vertical_watchtower_ruins()
	_build_laputa_floating_citadel()
	_build_sky_lift_towers()
	var _t_bw6: int = Time.get_ticks_msec()
	_build_enterable_windmill_house()
	_build_enterable_seaside_boathouse()
	_build_enterable_harbor_lighthouse()
	_build_enterable_spirit_greenhouse()
	_build_enterable_kodama_treehouse()
	_build_enterable_desert_tea_inn()
	_build_enterable_sunstone_clocktower()
	_build_enterable_koriko_seaside_inn()
	var _t_bw7: int = Time.get_ticks_msec()
	_build_royal_sky_airship()
	_build_guild_bounty_notice_boards()
	_build_gale_ring_launcher_pads()
	_build_sun_sail_launch_pads()
	_build_night_market_stalls()
	_build_sky_lantern_altars()
	_build_sky_glider_rings()
	_build_wishing_wells()
	_build_sky_cable_ziplines()
	_build_ancient_spirit_vaults()
	_build_fishing_piers()
	_build_dragon_guardians()
	_build_clock_belltower()
	_build_market_stalls()
	_build_boss_altar()
	_build_observatory_gazebos()
	_build_waterwheel_mills()
	_build_stone_arch_bridges()
	_build_royal_bounty_boards()
	_build_wishing_fountains()
	_build_sakura_garden_arches()
	_build_sky_aurora_ribbons()
	_build_wooden_bridges()
	_fwb().build_riverbank_dressing()
	_build_mana_barrels()
	_build_tactical_barrels()
	if GameConfig.match_pace == "explore":
		spawn_training_dummies_at_crown()
	_build_wind_gates()
	_build_teleporters()
	_build_sky_clouds()
	_build_autumn_leaves()
	_build_poi_weather_effects()
	_build_poi_sunshafts()
	_build_moon_flowers_and_village_lanterns()
	_build_twilight_fireflies_and_shore_foam()
	_build_chests(chest_script)
	if jump_pad_script != null:
		_build_jump_pads(jump_pad_script)
	if shrine_script != null:
		_build_shrines(shrine_script)
	_build_spatial_soundscape_emitters()
	_apply_ma_declutter_pass()
	roof_cap_count = RoofCap.cap_all(self)  # custom-placed buildings: stand ON the visible roof, not inside it
	_finalize_world_culling_registries()
	_compute_spawn_points()
	var _t_bw8: int = Time.get_ticks_msec()
	last_build_stage_ms = {
		"sky_lighting_ms": _t_bw1 - _t_bw0,
		"terrain_total_ms": _t_bw2 - _t_bw1,
		"terrain_mesh_ms": _last_terrain_mesh_ms,
		"terrain_collider_ms": _last_terrain_collider_ms,
		"terrain_cache_hit": _last_terrain_cache_hit,
		"water_ms": _t_bw3 - _t_bw2,
		"pois_forges_ms": _t_bw4 - _t_bw3,
		"nature_flora_ms": _t_bw5 - _t_bw4,
		"nature_rocks_ms": _t_bw4b - _t_bw4,
		"meadow_flora_ms": _t_bw5 - _t_bw4b,
		"flora_cache_hit": _last_flora_cache_hit,
		"riverbank_cache_hit": _last_riverbank_cache_hit,
		"landmarks_biomes_ms": _t_bw6 - _t_bw5,
		"enterables_ms": _t_bw7 - _t_bw6,
		"props_chests_finalize_ms": _t_bw8 - _t_bw7,
		"total_build_ms": _t_bw8 - _t_bw0
	}


func _physics_process(delta: float) -> void:
	if is_instance_valid(spirit_express_train_node):
		if not spirit_express_docked:
			spirit_express_angle = wrapf(spirit_express_angle + delta * 0.085, -PI, PI)
			update_spirit_express_pose(spirit_express_angle)
		else:
			_train_frame_delta = Vector3.ZERO


func get_train_frame_delta() -> Vector3:
	return _train_frame_delta


func is_point_on_train_deck(pos: Vector3) -> bool:
	if not is_instance_valid(spirit_express_train_node):
		return false
	var lp := spirit_express_train_node.to_local(pos)
	# Main railcar flat walkable roof deck (y ~ 3.55..4.15m)
	if absf(lp.x) <= 1.85 and lp.z >= -4.15 and lp.z <= 4.15 and lp.y >= 2.75 and lp.y <= 5.25:
		return true
	# Coupled rear open-air passenger flatbed viewing deck (z ~ -3.8..-8.9m, y ~ 0.85m)
	if absf(lp.x) <= 1.95 and lp.z >= -9.15 and lp.z <= -3.45 and lp.y >= 0.35 and lp.y <= 3.05:
		return true
	return false


func _within_prop_anim_range(nd: Node3D, has_cam: bool, cam_pos: Vector3, cull_sq: float) -> bool:
	if not is_instance_valid(nd):
		return false
	if not has_cam:
		return true
	if nd.global_position.distance_squared_to(cam_pos) <= cull_sq:
		return true
	anim_culled_nodes_last_frame += 1
	return false


func _process(delta: float) -> void:
	var vp_p := get_viewport() if is_inside_tree() else null
	var cam_p := vp_p.get_camera_3d() if vp_p != null else null
	var has_cam := (cam_p != null)
	var cam_pos := cam_p.global_position if has_cam else Vector3.ZERO
	var cull_sq := PROP_ANIM_CULL_RADIUS * PROP_ANIM_CULL_RADIUS
	anim_culled_nodes_last_frame = 0
	_particle_cull_accum += delta
	if _particle_cull_accum >= 0.35:
		_particle_cull_accum = 0.0
		_update_regional_particle_culling()
		if has_cam:
			update_omni_light_culling(cam_pos)
	if _within_prop_anim_range(_lighthouse_beacon, has_cam, cam_pos, cull_sq):
		_lighthouse_beacon.rotate_y(delta * 0.65)
	if _within_prop_anim_range(_clock_hand, has_cam, cam_pos, cull_sq):
		_clock_hand.rotate_z(-delta * 0.45)
	if _within_prop_anim_range(_station_clock_hand, has_cam, cam_pos, cull_sq):
		_station_clock_hand.rotate_z(-delta * 0.65)
	_update_visible_catbus(delta)
	var t_wt := Time.get_ticks_msec() * 0.001
	for wt_c in _watchtower_crystals:
		if _within_prop_anim_range(wt_c, has_cam, cam_pos, cull_sq):
			wt_c.rotate_y(delta * 1.65)
			if wt_c.has_meta("base_y"):
				wt_c.position.y = float(wt_c.get_meta("base_y")) + sin(t_wt * 2.6 + float(wt_c.get_meta("phase", 0.0))) * 0.14
	if _within_prop_anim_range(seaplane_cove_node, has_cam, cam_pos, cull_sq):
		seaplane_cove_node.position.y = _seaplane_base_y + sin(t_wt * 1.35) * 0.11
		seaplane_cove_node.rotation.z = sin(t_wt * 1.05) * 0.032
		if is_instance_valid(_seaplane_prop):
			_seaplane_prop.rotate_z(delta * 10.5)
	if tidal_treasure_active and _within_prop_anim_range(tidal_treasure_node, has_cam, cam_pos, cull_sq):
		tidal_treasure_node.position.y = _tidal_base_y + sin(t_wt * 2.1) * 0.14
		tidal_treasure_node.rotate_y(delta * 0.72)
	if _within_prop_anim_range(_antique_clock_hand, has_cam, cam_pos, cull_sq):
		_antique_clock_hand.rotate_z(-delta * 0.52)
	if _within_prop_anim_range(_sunflower_wheel, has_cam, cam_pos, cull_sq):
		_sunflower_wheel.rotate_z(-delta * 0.95)
	var st_r46 := t_wt
	if _within_prop_anim_range(_moon_altar_orb, has_cam, cam_pos, cull_sq):
		_moon_altar_orb.rotate_y(delta * 0.92)
		_moon_altar_orb.position.y = _moon_altar_base_y + sin(st_r46 * 2.2) * 0.14
	if is_instance_valid(starlight_balloon_node):
		starlight_balloon_angle = wrapf(starlight_balloon_angle + delta * 0.042, -PI, PI)
		update_starlight_balloon_pose(starlight_balloon_angle, st_r46)
	if _within_prop_anim_range(_wind_vane_spinner, has_cam, cam_pos, cull_sq):
		_wind_vane_spinner.rotate_y(delta * 2.15)
	if _within_prop_anim_range(_frost_crystal_core, has_cam, cam_pos, cull_sq):
		_frost_crystal_core.rotate_y(delta * 1.45)
		_frost_crystal_core.position.y = _frost_crystal_base_y + sin(st_r46 * 2.2) * 0.14
	if _within_prop_anim_range(_mirage_sun_core, has_cam, cam_pos, cull_sq):
		_mirage_sun_core.rotate_y(delta * 1.35)
		_mirage_sun_core.position.y = _mirage_sun_base_y + sin(st_r46 * 2.0 + 1.1) * 0.15
	if _within_prop_anim_range(_caldera_ember_core, has_cam, cam_pos, cull_sq):
		_caldera_ember_core.rotate_y(delta * 1.55)
		_caldera_ember_core.position.y = _caldera_ember_base_y + sin(st_r46 * 2.4 + 0.6) * 0.14
	if is_instance_valid(_laputa_crystal):
		_laputa_crystal.rotate_y(delta * 1.15)
		_laputa_crystal.position.y = _laputa_crystal_base_y + sin(st_r46 * 1.85) * 0.22
	for sl_vane in _sky_lift_vanes:
		if _within_prop_anim_range(sl_vane, has_cam, cam_pos, cull_sq):
			sl_vane.rotate_y(delta * 2.35)
	if is_instance_valid(_enterable_windmill_rotor):
		_enterable_windmill_rotor.rotate_z(-delta * 0.88)
	if is_instance_valid(sky_airship_node):
		sky_airship_angle = wrapf(sky_airship_angle + delta * 0.055, -PI, PI)
		update_sky_airship_pose(sky_airship_angle, st_r46)
		if is_instance_valid(_airship_prop_l):
			_airship_prop_l.rotate_z(delta * 12.0)
		if is_instance_valid(_airship_prop_r):
			_airship_prop_r.rotate_z(-delta * 12.0)
	if is_instance_valid(_enterable_lighthouse_beam):
		_enterable_lighthouse_beam.rotate_y(delta * 0.95)
	if _within_prop_anim_range(hot_zone_ring_node, has_cam, cam_pos, cull_sq):
		hot_zone_ring_node.rotate_y(delta * 0.22)
	_update_drop_zone_landing_rings(delta)
	for gp_idx in range(_cached_gale_ring_halos.size()):
		var gr_ring: Node3D = _cached_gale_ring_halos[gp_idx]
		if _within_prop_anim_range(gr_ring, has_cam, cam_pos, cull_sq):
			gr_ring.rotate_y(delta * 1.45)
			gr_ring.position.y = 0.44 + sin(st_r46 * 2.6 + float(gp_idx) * 1.4) * 0.06
	for pw in _zipline_pulley_wheels:
		if _within_prop_anim_range(pw, has_cam, cam_pos, cull_sq):
			pw.rotate_x(delta * 2.35)
	for br_idx in range(_balcony_leap_rings.size()):
		var br_nd: Node3D = _balcony_leap_rings[br_idx]
		if _within_prop_anim_range(br_nd, has_cam, cam_pos, cull_sq):
			br_nd.rotate_y(delta * 0.95)
			if br_nd.has_meta("base_y"):
				br_nd.position.y = float(br_nd.get_meta("base_y")) + sin(st_r46 * 2.2 + float(br_idx) * 0.9) * 0.06
	for sv_idx in range(spirit_vaults.size()):
		var sv: Dictionary = spirit_vaults[sv_idx]
		if bool(sv.get("is_unlocked", false)):
			var ot: float = float(sv.get("open_t", 0.0))
			if ot < 1.0:
				ot = minf(1.0, ot + delta / 1.4)
				sv["open_t"] = ot
				var ease_t: float = ot * ot * (3.0 - 2.0 * ot)
				var slide_d: float = float(sv.get("door_slide_dist", SPIRIT_VAULT_DOOR_SLIDE))
				var dl: Node3D = sv.get("door_l") as Node3D
				var dr: Node3D = sv.get("door_r") as Node3D
				if is_instance_valid(dl):
					dl.position.x = float(sv.get("door_l_base_x", 0.0)) - slide_d * ease_t
				if is_instance_valid(dr):
					dr.position.x = float(sv.get("door_r_base_x", 0.0)) + slide_d * ease_t
	for dr_idx in range(_cached_dive_ring_tori.size()):
		var dr_ring: Node3D = _cached_dive_ring_tori[dr_idx]
		if _within_prop_anim_range(dr_ring, has_cam, cam_pos, cull_sq):
			var dr_s := 1.0 + 0.045 * sin(st_r46 * 2.8 + float(dr_idx) * 1.6)
			dr_ring.scale = Vector3(dr_s, dr_s, dr_s)
	for sr_idx in range(_sky_ring_anims.size()):
		var sr_anim: Dictionary = _sky_ring_anims[sr_idx]
		var spin_nd: Node3D = sr_anim.get("spin") as Node3D
		if _within_prop_anim_range(spin_nd, has_cam, cam_pos, cull_sq):
			spin_nd.rotate_z(delta * 0.42)
			var halo_nd: Node3D = sr_anim.get("halo") as Node3D
			if is_instance_valid(halo_nd):
				var hs: float = 1.0 + 0.045 * sin(st_r46 * 2.6 + float(sr_idx) * 0.85)
				halo_nd.scale = Vector3(hs, hs, hs)
	for fs_idx in range(fishing_spots.size()):
		var fs: Dictionary = fishing_spots[fs_idx]
		var r_nd: Node3D = fs.get("ripple_ring") as Node3D
		if _within_prop_anim_range(r_nd, has_cam, cam_pos, cull_sq):
			var has_ch: bool = (int(fs.get("charges", 0)) > 0) or (GameConfig.match_pace == "explore")
			var ph_f: float = float(fs_idx) * 1.15
			var r_out: Node3D = fs.get("ripple_outer") as Node3D
			if is_instance_valid(r_out):
				var pulse_o: float = 0.92 + 0.18 * (0.5 + 0.5 * sin(st_r46 * 2.2 + ph_f))
				r_out.scale = Vector3(pulse_o, 1.0, pulse_o)
				r_out.rotate_y(delta * (0.65 if has_ch else 0.20))
			var r_in: Node3D = fs.get("ripple_inner") as Node3D
			if is_instance_valid(r_in):
				var pulse_i: float = 0.86 + 0.22 * (0.5 + 0.5 * cos(st_r46 * 2.7 + ph_f))
				r_in.scale = Vector3(pulse_i, 1.0, pulse_i)
				r_in.rotate_y(-delta * (0.90 if has_ch else 0.25))
			var koi_piv: Node3D = fs.get("koi_node") as Node3D
			if is_instance_valid(koi_piv):
				koi_piv.visible = has_ch
				if has_ch:
					var swim_a: float = st_r46 * 1.15 + ph_f
					koi_piv.position = Vector3(cos(swim_a) * 0.68, -0.06 + sin(st_r46 * 2.8 + ph_f) * 0.09, sin(swim_a) * 0.68)
					koi_piv.rotation = Vector3(sin(st_r46 * 2.8 + ph_f) * 0.14, -swim_a, sin(st_r46 * 4.6 + ph_f) * 0.10)
	if is_instance_valid(moon_parcel_node) and moon_parcel_active:
		if moon_parcel_falling:
			moon_parcel_node.position.y = maxf(moon_parcel_landing_pos.y, moon_parcel_node.position.y - delta * 11.0)
			moon_parcel_node.rotation.y += delta * 0.65
			if moon_parcel_node.position.y <= moon_parcel_landing_pos.y + 0.05:
				moon_parcel_node.position = moon_parcel_landing_pos
				moon_parcel_falling = false
				if is_instance_valid(_moon_parcel_chute):
					_moon_parcel_chute.visible = false
		elif _within_prop_anim_range(moon_parcel_node, has_cam, cam_pos, cull_sq):
			moon_parcel_node.position.y = moon_parcel_landing_pos.y + sin(st_r46 * 2.4) * 0.10
			moon_parcel_node.rotate_y(delta * 0.85)
	for ar in _astrolabe_rings:
		if _within_prop_anim_range(ar, has_cam, cam_pos, cull_sq):
			ar.rotate_y(delta * 0.75)
			ar.rotate_x(delta * 0.25)
	var t_r29 := t_wt
	for wb in _waterwheel_blades:
		if _within_prop_anim_range(wb, has_cam, cam_pos, cull_sq):
			wb.rotate_x(delta * 1.05)
	for bc in _bounty_crests:
		if _within_prop_anim_range(bc, has_cam, cam_pos, cull_sq):
			bc.rotate_y(delta * 1.45)
			if bc.has_meta("base_y"):
				bc.position.y = float(bc.get_meta("base_y")) + sin(t_r29 * 2.4) * 0.07
	for wl in _wishing_lotuses:
		if _within_prop_anim_range(wl, has_cam, cam_pos, cull_sq):
			wl.rotate_y(-delta * 1.15)
			if wl.has_meta("base_y"):
				wl.position.y = float(wl.get_meta("base_y")) + sin(t_r29 * 2.0) * 0.06
	for fi in range(_shore_foam_nodes.size()):
		var fn: Node3D = _shore_foam_nodes[fi]
		if _within_prop_anim_range(fn, has_cam, cam_pos, cull_sq):
			var wv := 1.0 + 0.14 * sin(t_r29 * 1.55 + float(fi) * 0.65)
			fn.scale = Vector3(wv, 1.0, wv)
	for sl in _floating_sky_lanterns:
		var ln := sl["node"] as Node3D
		if _within_prop_anim_range(ln, has_cam, cam_pos, cull_sq):
			var base_p: Vector3 = sl["base"]
			var ph: float = float(sl["phase"])
			ln.position.y = base_p.y + sin(t_r29 * 0.85 + ph) * 0.65
			ln.position.x = base_p.x + cos(t_r29 * 0.35 + ph) * 1.4
			ln.rotate_y(delta * 0.25)
	if _within_prop_anim_range(harbor_boat_node, has_cam, cam_pos, cull_sq):
		harbor_boat_node.position.y = _harbor_boat_base_y + sin(t_r29 * 1.45) * 0.14
		harbor_boat_node.rotation.z = sin(t_r29 * 1.10) * 0.045
		harbor_boat_node.rotation.x = cos(t_r29 * 0.92) * 0.028
	if not _windmill_sails.is_empty():
		for sail in _windmill_sails:
			if _within_prop_anim_range(sail, has_cam, cam_pos, cull_sq):
				sail.rotate_z(delta * 0.72)
	if not _sky_clouds.is_empty():
		for cl in _sky_clouds:
			var cnode := cl["node"] as Node3D
			if is_instance_valid(cnode):
				if cl.has("orbit_radius"):
					var oa: float = float(cl["orbit_angle"]) + float(cl["orbit_speed"]) * _weather_cloud_speed_mult * delta
					cl["orbit_angle"] = oa
					var orad: float = float(cl["orbit_radius"])
					cnode.position.x = cos(oa) * orad
					cnode.position.z = sin(oa) * orad
					cnode.rotation.y = -oa + PI * 0.5
				else:
					cnode.position.x += float(cl["speed"]) * _weather_cloud_speed_mult * delta
					if cnode.position.x > 640.0:
						cnode.position.x = -640.0
	if _wildlife_critters.is_empty():
		return
	var t := t_wt
	for c in _wildlife_critters:
		var root := c["node"] as Node3D
		if not _within_prop_anim_range(root, has_cam, cam_pos, cull_sq):
			continue
		var ang: float = float(c["angle"]) + float(c["speed"]) * delta
		c["angle"] = ang
		var ctr: Vector3 = c["center"]
		var rad: float = float(c["radius"])
		var bob: float = sin(t * float(c["bob_freq"]) + float(c["phase"])) * float(c["bob_amp"])
		var nx := ctr.x + cos(ang) * rad
		var nz := ctr.z + sin(ang) * rad
		var ny := ctr.y + bob
		root.position = Vector3(nx, ny, nz)
		root.rotation.y = -ang + (PI * 0.5 if float(c["speed"]) >= 0.0 else -PI * 0.5)
		var flap := sin(t * float(c["flap_freq"]) + float(c["phase"])) * float(c["flap_amp"])
		var wl := c["wing_l"] as Node3D
		var wr := c["wing_r"] as Node3D
		if is_instance_valid(wl):
			wl.rotation.z = flap
		if is_instance_valid(wr):
			wr.rotation.z = -flap


func _normalize_tod_id(tod_id: String) -> String:
	var clean_tod := tod_id.strip_edges().to_lower()
	return clean_tod if clean_tod in ["morning", "sunset", "twilight"] else "morning"


func _get_tod_lighting_spec(tod: String) -> Dictionary:
	match tod:
		"sunset":
			return {
				"sky_top": Color(0.18, 0.24, 0.56),
				"sky_horizon": Color(0.96, 0.58, 0.36),
				"ground_bottom": Color(0.16, 0.14, 0.18),
				"ground_horizon": Color(0.84, 0.52, 0.36),
				"ambient_energy": 0.44,
				"fog_color": Color(0.92, 0.62, 0.44),
				"fog_density": 0.00072,
				"glow_intensity": 0.25,
				"sun_col": Color(1.0, 0.74, 0.42),
				"sun_energy": 1.48,
				"sun_rot": Vector3(-19.0, 56.0, 0.0),
				"fill_col": Color(0.56, 0.48, 0.88),
				"fill_energy": 0.38
			}
		"twilight":
			return {
				"sky_top": Color(0.05, 0.07, 0.20),
				"sky_horizon": Color(0.24, 0.18, 0.46),
				"ground_bottom": Color(0.06, 0.07, 0.12),
				"ground_horizon": Color(0.18, 0.16, 0.34),
				"ambient_energy": 0.38,
				"fog_color": Color(0.22, 0.20, 0.42),
				"fog_density": 0.00086,
				"glow_intensity": 0.28,
				"sun_col": Color(0.68, 0.80, 1.0),
				"sun_energy": 0.88,
				"sun_rot": Vector3(-32.0, -28.0, 0.0),
				"fill_col": Color(0.42, 0.28, 0.78),
				"fill_energy": 0.36
			}
		_:
			return {
				"sky_top": Color(0.11, 0.34, 0.78),
				"sky_horizon": Color(0.48, 0.72, 0.93),
				"ground_bottom": Color(0.15, 0.22, 0.28),
				"ground_horizon": Color(0.44, 0.64, 0.80),
				"ambient_energy": 0.42,
				"fog_color": Color(0.54, 0.74, 0.92),
				"fog_density": 0.00048,
				"glow_intensity": 0.22,
				"sun_col": Color(1.0, 0.95, 0.84),
				"sun_energy": 1.28,
				"sun_rot": Vector3(-42.0, 38.0, 0.0),
				"fill_col": Color(0.46, 0.66, 0.98),
				"fill_energy": 0.30
			}


func _get_tod_sun_dir(tod: String) -> Vector3:
	match tod:
		"sunset":
			return Vector3(-0.35, 0.24, -0.90).normalized()
		"twilight":
			return Vector3(0.38, 0.54, -0.75).normalized()
		_:
			return Vector3(-0.42, 0.72, -0.55).normalized()


func _get_tod_grass_rim(tod: String) -> Dictionary:
	match tod:
		"sunset":
			return {"tint": Color(1.0, 0.68, 0.36), "strength": 0.44}
		"twilight":
			return {"tint": Color(0.48, 0.66, 1.0), "strength": 0.38}
		_:
			return {"tint": Color(1.0, 0.95, 0.78), "strength": 0.24}


func _get_weather_atmosphere_spec(weather_id: String, tod: String) -> Dictionary:
	var tod_spec := _get_tod_lighting_spec(tod)
	var base_fog_d: float = float(tod_spec["fog_density"])
	var base_fog_c: Color = tod_spec["fog_color"]
	match weather_id:
		"mist_veil", "alpine_snow_drift":
			return {
				"fog_density": maxf(base_fog_d * 4.5, 0.0042),
				"fog_color": base_fog_c.lerp(Color(0.76, 0.87, 0.95), 0.58),
				"grass_wind_str": 0.19,
				"grass_wind_spd": 2.25,
				"banner_wind_amp": 0.18,
				"banner_wind_spd": 3.1,
				"cloud_speed_mult": 1.35
			}
		"golden_gust", "golden_updraft":
			return {
				"fog_density": base_fog_d * 0.92,
				"fog_color": base_fog_c.lerp(Color(1.0, 0.88, 0.56), 0.32),
				"grass_wind_str": 0.29,
				"grass_wind_spd": 3.35,
				"banner_wind_amp": 0.28,
				"banner_wind_spd": 4.7,
				"cloud_speed_mult": 2.25
			}
		"sakura_breeze":
			return {
				"fog_density": base_fog_d * 1.18,
				"fog_color": base_fog_c.lerp(Color(1.0, 0.80, 0.88), 0.30),
				"grass_wind_str": 0.23,
				"grass_wind_spd": 2.70,
				"banner_wind_amp": 0.22,
				"banner_wind_spd": 3.7,
				"cloud_speed_mult": 1.60
			}
		"starlight_petals", "konpeito_starfall", "starlight_shower":
			return {
				"fog_density": base_fog_d * 1.28,
				"fog_color": base_fog_c.lerp(Color(0.72, 0.68, 0.95), 0.32),
				"grass_wind_str": 0.17,
				"grass_wind_spd": 2.15,
				"banner_wind_amp": 0.17,
				"banner_wind_spd": 2.9,
				"cloud_speed_mult": 1.25
			}
		_:
			return {
				"fog_density": base_fog_d,
				"fog_color": base_fog_c,
				"grass_wind_str": 0.15,
				"grass_wind_spd": 1.95,
				"banner_wind_amp": 0.14,
				"banner_wind_spd": 2.6,
				"cloud_speed_mult": 1.0
			}


func _sync_tod_shader_uniforms(tod: String) -> void:
	var sdir := _get_tod_sun_dir(tod)
	if terrain_shader_mat != null:
		terrain_shader_mat.set_shader_parameter("sun_dir", sdir)
	var grim := _get_tod_grass_rim(tod)
	if grass_shader_mat != null:
		grass_shader_mat.set_shader_parameter("rim_tint", grim["tint"])
		grass_shader_mat.set_shader_parameter("rim_strength", float(grim["strength"]))
	if wildflower_shader_mat != null:
		wildflower_shader_mat.set_shader_parameter("rim_tint", grim["tint"])
		wildflower_shader_mat.set_shader_parameter("rim_strength", float(grim["strength"]))


func set_flora_parting_position(world_pos: Vector3, radius: float = 1.75) -> void:
	var r := clampf(radius, 0.6, 4.2)
	if grass_shader_mat != null:
		grass_shader_mat.set_shader_parameter("player_world_pos", world_pos)
		grass_shader_mat.set_shader_parameter("player_part_radius", r)
	if wildflower_shader_mat != null:
		wildflower_shader_mat.set_shader_parameter("player_world_pos", world_pos)
		wildflower_shader_mat.set_shader_parameter("player_part_radius", r)


func apply_weather_atmosphere(weather_id: String, smooth_sec: float = 1.2) -> void:
	var clean_w := weather_id.strip_edges().to_lower()
	if clean_w.is_empty():
		clean_w = "clear"
	_active_weather_id = clean_w
	var wspec := _get_weather_atmosphere_spec(clean_w, current_live_tod)
	_weather_cloud_speed_mult = float(wspec["cloud_speed_mult"])
	var g_str := float(wspec["grass_wind_str"])
	var g_spd := float(wspec["grass_wind_spd"])
	if grass_shader_mat != null:
		grass_shader_mat.set_shader_parameter("wind_strength", g_str)
		grass_shader_mat.set_shader_parameter("wind_speed", g_spd)
	if wildflower_shader_mat != null:
		wildflower_shader_mat.set_shader_parameter("wind_strength", g_str)
		wildflower_shader_mat.set_shader_parameter("wind_speed", g_spd)
	var b_amp := float(wspec["banner_wind_amp"])
	var b_spd := float(wspec["banner_wind_spd"])
	for bmat in banner_shader_mats:
		if bmat != null:
			bmat.set_shader_parameter("wind_amp", b_amp)
			bmat.set_shader_parameter("wind_speed", b_spd)
	if is_instance_valid(_world_env) and _world_env.environment != null:
		var env := _world_env.environment
		var target_fd := float(wspec["fog_density"])
		var target_fc: Color = wspec["fog_color"]
		var instant := (smooth_sec <= 0.05 or not is_inside_tree() or DisplayServer.get_name() == "headless" or GameConfig.is_silent_automated_run())
		if instant:
			env.fog_density = target_fd
			env.fog_light_color = target_fc
		else:
			var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
			tw.tween_property(env, "fog_density", target_fd, smooth_sec)
			tw.tween_property(env, "fog_light_color", target_fc, smooth_sec)


func _apply_tod_lanterns_and_flowers(tod: String, tw: Tween = null, dur: float = 0.0) -> void:
	var is_dusk := (tod == "sunset" or tod == "twilight")
	var target_le: float = 2.6 if tod == "twilight" else (1.55 if tod == "sunset" else 0.0)
	var target_fe: float = 1.45 if tod == "twilight" else (0.85 if tod == "sunset" else 0.0)
	var target_globe_em: float = 3.2 if tod == "twilight" else (2.2 if tod == "sunset" else 0.95)
	var target_flower_em: float = 2.4 if tod == "twilight" else (1.55 if tod == "sunset" else 0.72)
	if tw != null and dur > 0.05:
		if _village_lantern_globe_mat != null:
			tw.tween_property(_village_lantern_globe_mat, "emission_energy_multiplier", target_globe_em, dur)
		for pmat in _moon_flower_petal_mats:
			if pmat != null:
				tw.tween_property(pmat, "emission_energy_multiplier", target_flower_em, dur)
		for ll in _village_lantern_lights:
			if is_instance_valid(ll):
				if is_dusk:
					ll.visible = true
				tw.tween_property(ll, "light_energy", target_le, dur)
		for ml in _moon_flower_lights:
			if is_instance_valid(ml):
				if is_dusk:
					ml.visible = true
				tw.tween_property(ml, "light_energy", target_fe, dur)
		if not is_dusk:
			tw.chain().tween_callback(func():
				if current_live_tod == "morning":
					for ll2 in _village_lantern_lights:
						if is_instance_valid(ll2):
							ll2.visible = false
					for ml2 in _moon_flower_lights:
						if is_instance_valid(ml2):
							ml2.visible = false
			)
	else:
		if _village_lantern_globe_mat != null:
			_village_lantern_globe_mat.emission_energy_multiplier = target_globe_em
		for pmat in _moon_flower_petal_mats:
			if pmat != null:
				pmat.emission_energy_multiplier = target_flower_em
		for ll in _village_lantern_lights:
			if is_instance_valid(ll):
				ll.light_energy = target_le
				ll.visible = is_dusk
		for ml in _moon_flower_lights:
			if is_instance_valid(ml):
				ml.light_energy = target_fe
				ml.visible = is_dusk


func _apply_tod_lighting(tod: String, smooth_sec: float = 0.0) -> void:
	var spec := _get_tod_lighting_spec(tod)
	var wspec := _get_weather_atmosphere_spec(_active_weather_id, tod)
	var target_fog_col: Color = wspec["fog_color"]
	var target_fog_den: float = float(wspec["fog_density"])
	if _tod_tween != null and _tod_tween.is_valid():
		_tod_tween.kill()
		_tod_tween = null
	if smooth_sec > 0.05 and is_inside_tree():
		var tw := create_tween().set_parallel(true).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		_tod_tween = tw
		if _sky_mat != null:
			tw.tween_property(_sky_mat, "sky_top_color", spec["sky_top"], smooth_sec)
			tw.tween_property(_sky_mat, "sky_horizon_color", spec["sky_horizon"], smooth_sec)
			tw.tween_property(_sky_mat, "ground_bottom_color", spec["ground_bottom"], smooth_sec)
			tw.tween_property(_sky_mat, "ground_horizon_color", spec["ground_horizon"], smooth_sec)
		if is_instance_valid(_world_env) and _world_env.environment != null:
			var env := _world_env.environment
			tw.tween_property(env, "ambient_light_energy", float(spec["ambient_energy"]), smooth_sec)
			tw.tween_property(env, "fog_light_color", target_fog_col, smooth_sec)
			tw.tween_property(env, "fog_density", target_fog_den, smooth_sec)
			tw.tween_property(env, "glow_intensity", float(spec["glow_intensity"]), smooth_sec)
		if is_instance_valid(_sun_light):
			tw.tween_property(_sun_light, "light_color", spec["sun_col"], smooth_sec)
			tw.tween_property(_sun_light, "light_energy", float(spec["sun_energy"]), smooth_sec)
			tw.tween_property(_sun_light, "rotation_degrees", spec["sun_rot"], smooth_sec)
		if is_instance_valid(_sky_fill_light):
			tw.tween_property(_sky_fill_light, "light_color", spec["fill_col"], smooth_sec)
			tw.tween_property(_sky_fill_light, "light_energy", float(spec["fill_energy"]), smooth_sec)
		var target_sdir := _get_tod_sun_dir(tod)
		var start_sdir: Vector3 = terrain_shader_mat.get_shader_parameter("sun_dir") if terrain_shader_mat != null else target_sdir
		var grim := _get_tod_grass_rim(tod)
		var target_rim: Color = grim["tint"]
		var target_rim_str: float = float(grim["strength"])
		var start_rim: Color = grass_shader_mat.get_shader_parameter("rim_tint") if grass_shader_mat != null else target_rim
		var start_rim_str: float = float(grass_shader_mat.get_shader_parameter("rim_strength")) if grass_shader_mat != null else target_rim_str
		tw.tween_method(func(t_val: float):
			if terrain_shader_mat != null:
				terrain_shader_mat.set_shader_parameter("sun_dir", start_sdir.lerp(target_sdir, t_val).normalized())
			var cur_rim := start_rim.lerp(target_rim, t_val)
			var cur_rs := lerpf(start_rim_str, target_rim_str, t_val)
			if grass_shader_mat != null:
				grass_shader_mat.set_shader_parameter("rim_tint", cur_rim)
				grass_shader_mat.set_shader_parameter("rim_strength", cur_rs)
			if wildflower_shader_mat != null:
				wildflower_shader_mat.set_shader_parameter("rim_tint", cur_rim)
				wildflower_shader_mat.set_shader_parameter("rim_strength", cur_rs)
		, 0.0, 1.0, smooth_sec)
		_apply_tod_lanterns_and_flowers(tod, tw, smooth_sec)
	else:
		if _sky_mat != null:
			_sky_mat.sky_top_color = spec["sky_top"]
			_sky_mat.sky_horizon_color = spec["sky_horizon"]
			_sky_mat.ground_bottom_color = spec["ground_bottom"]
			_sky_mat.ground_horizon_color = spec["ground_horizon"]
		if is_instance_valid(_world_env) and _world_env.environment != null:
			var env := _world_env.environment
			env.ambient_light_energy = float(spec["ambient_energy"])
			env.fog_light_color = target_fog_col
			env.fog_density = target_fog_den
			env.glow_intensity = float(spec["glow_intensity"])
		if is_instance_valid(_sun_light):
			_sun_light.light_color = spec["sun_col"]
			_sun_light.light_energy = float(spec["sun_energy"])
			_sun_light.rotation_degrees = spec["sun_rot"]
		if is_instance_valid(_sky_fill_light):
			_sky_fill_light.light_color = spec["fill_col"]
			_sky_fill_light.light_energy = float(spec["fill_energy"])
		_sync_tod_shader_uniforms(tod)
		_apply_tod_lanterns_and_flowers(tod, null, 0.0)


func _build_lighting_and_sky() -> void:
	var tod := _normalize_tod_id(GameConfig.time_of_day)
	current_live_tod = tod
	var env := Environment.new()
	var sky := Sky.new()
	var sky_mat := ProceduralSkyMaterial.new()
	_sky_mat = sky_mat

	sky_mat.sky_curve = 0.22
	sky_mat.sun_angle_max = 35.0
	sky.sky_material = sky_mat

	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ssao_enabled = true
	env.ssao_radius = 1.6
	env.ssao_intensity = 1.15
	env.glow_enabled = true
	env.glow_bloom = 0.0
	env.glow_hdr_threshold = 1.65
	env.fog_enabled = true

	var we := WorldEnvironment.new()
	we.name = "WorldEnvironment"
	we.environment = env
	add_child(we)
	_world_env_node = we
	_world_env = we

	var sun := DirectionalLight3D.new()
	sun.name = "SunLight"
	sun.shadow_enabled = true
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1 = 0.26
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_max_distance = 135.0
	sun.directional_shadow_fade_start = 0.80
	sun.shadow_bias = 0.03
	add_child(sun)
	_sun_light_node = sun
	_sun_light = sun

	var fill := DirectionalLight3D.new()
	fill.name = "SkyFillLight"
	fill.rotation_degrees = Vector3(-35.0, -142.0, 0.0)
	fill.shadow_enabled = false
	add_child(fill)
	_sky_fill_light = fill

	_apply_tod_lighting(tod)
	apply_graphics_settings()


func apply_time_of_day_live(tod_id: String, smooth_sec: float = 2.5, allow_automated_tween: bool = false) -> bool:
	var clean_tod := tod_id.strip_edges().to_lower()
	if not (clean_tod in ["morning", "sunset", "twilight"]):
		return false
	current_live_tod = clean_tod
	GameConfig.time_of_day = clean_tod
	var effective_smooth := smooth_sec
	if not allow_automated_tween and (DisplayServer.get_name() == "headless" or GameConfig.is_silent_automated_run()):
		effective_smooth = 0.0
	_apply_tod_lighting(clean_tod, effective_smooth)
	_apply_tod_clouds(clean_tod)
	_apply_tod_water(clean_tod)
	_apply_tod_sunshafts(clean_tod)
	_apply_tod_aurora(clean_tod)
	_apply_tod_fireflies_and_starfall(clean_tod)
	if AudioManager != null and AudioManager.has_method("refresh_world_ambient_for_tod"):
		AudioManager.call("refresh_world_ambient_for_tod", 1.2)
	apply_graphics_settings()
	return true


func spawn_drop_zone_landing_ring(ground_pos: Vector3, duration: float = 12.0) -> Node3D:
	var ring_root := Node3D.new()
	ring_root.name = "DropZoneLandingRing"
	ring_root.position = ground_pos + Vector3(0.0, 0.25, 0.0)
	add_child(ring_root)

	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.86, 0.30, 0.85)
	gold_mat.emission_enabled = true
	gold_mat.emission = Color(1.0, 0.76, 0.20)
	gold_mat.emission_energy_multiplier = 1.85
	gold_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gold_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gold_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	var turq_mat := StandardMaterial3D.new()
	turq_mat.albedo_color = Color(0.24, 0.94, 0.90, 0.86)
	turq_mat.emission_enabled = true
	turq_mat.emission = Color(0.20, 0.92, 0.86)
	turq_mat.emission_energy_multiplier = 1.95
	turq_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	turq_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	turq_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	var outer_torus := TorusMesh.new()
	outer_torus.inner_radius = 2.70
	outer_torus.outer_radius = 3.15
	outer_torus.rings = 32
	outer_torus.ring_segments = 12
	outer_torus.material = gold_mat
	var outer_mi := MeshInstance3D.new()
	outer_mi.name = "LandingRingOuterTorus"
	outer_mi.mesh = outer_torus
	outer_mi.material_override = gold_mat
	outer_mi.scale = Vector3(1.0, 0.35, 1.0)
	outer_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ring_root.add_child(outer_mi)

	var inner_torus := TorusMesh.new()
	inner_torus.inner_radius = 1.65
	inner_torus.outer_radius = 1.98
	inner_torus.rings = 28
	inner_torus.ring_segments = 10
	inner_torus.material = turq_mat
	var inner_mi := MeshInstance3D.new()
	inner_mi.name = "LandingRingInnerTorus"
	inner_mi.mesh = inner_torus
	inner_mi.material_override = turq_mat
	inner_mi.position = Vector3(0.0, 0.14, 0.0)
	inner_mi.scale = Vector3(1.0, 0.35, 1.0)
	inner_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ring_root.add_child(inner_mi)

	var beam_mat := StandardMaterial3D.new()
	beam_mat.albedo_color = Color(0.54, 0.96, 0.84, 0.16)
	beam_mat.emission_enabled = true
	beam_mat.emission = Color(0.86, 0.92, 0.42)
	beam_mat.emission_energy_multiplier = 1.35
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	beam_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	beam_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	var beam_cyl := CylinderMesh.new()
	beam_cyl.top_radius = 0.85
	beam_cyl.bottom_radius = 2.35
	beam_cyl.height = 36.0
	beam_cyl.radial_segments = 20
	beam_cyl.cap_top = false
	beam_cyl.cap_bottom = false
	beam_cyl.material = beam_mat
	var beam_mi := MeshInstance3D.new()
	beam_mi.name = "LandingRingLightBeam"
	beam_mi.mesh = beam_cyl
	beam_mi.material_override = beam_mat
	beam_mi.position = Vector3(0.0, 18.0, 0.0)
	beam_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ring_root.add_child(beam_mi)

	_drop_zone_landing_rings.append({
		"node": ring_root,
		"outer": outer_mi,
		"inner": inner_mi,
		"mats": [gold_mat, turq_mat, beam_mat],
		"base_alphas": [0.85, 0.86, 0.16],
		"age": 0.0,
		"duration": maxf(0.1, duration)
	})
	return ring_root


func _update_drop_zone_landing_rings(delta: float) -> void:
	for idx in range(_drop_zone_landing_rings.size() - 1, -1, -1):
		var entry: Dictionary = _drop_zone_landing_rings[idx]
		var raw_nd: Variant = entry.get("node")
		if not is_instance_valid(raw_nd) or not (raw_nd is Node3D):
			_drop_zone_landing_rings.remove_at(idx)
			continue
		var nd := raw_nd as Node3D
		var age: float = float(entry.get("age", 0.0)) + delta
		var dur: float = float(entry.get("duration", 12.0))
		entry["age"] = age
		if age >= dur:
			nd.queue_free()
			_drop_zone_landing_rings.remove_at(idx)
			continue
		nd.rotate_y(delta * 0.85)
		var raw_outer: Variant = entry.get("outer")
		var raw_inner: Variant = entry.get("inner")
		var pulse_o := 1.0 + 0.07 * sin(age * 4.2)
		var pulse_i := 1.0 + 0.09 * cos(age * 5.0)
		if is_instance_valid(raw_outer) and raw_outer is Node3D:
			var outer_mi := raw_outer as Node3D
			outer_mi.scale = Vector3(pulse_o, 0.35, pulse_o)
		if is_instance_valid(raw_inner) and raw_inner is Node3D:
			var inner_mi := raw_inner as Node3D
			inner_mi.rotate_y(-delta * 1.35)
			inner_mi.scale = Vector3(pulse_i, 0.35, pulse_i)
		var fade := clampf((dur - age) / minf(1.2, dur * 0.25), 0.0, 1.0)
		var mats: Array = entry.get("mats", [])
		var base_alphas: Array = entry.get("base_alphas", [])
		for mi in range(mini(mats.size(), base_alphas.size())):
			var sm: StandardMaterial3D = mats[mi] as StandardMaterial3D
			if sm != null:
				sm.albedo_color.a = float(base_alphas[mi]) * fade


func apply_graphics_settings() -> void:
	if _world_env_node != null and _world_env_node.environment != null:
		_world_env_node.environment.glow_enabled = GameConfig.bloom_enabled
	if _sun_light_node != null:
		match GameConfig.shadow_quality:
			"low":
				_sun_light_node.shadow_enabled = false
			"medium":
				_sun_light_node.shadow_enabled = true
				_sun_light_node.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
				_sun_light_node.directional_shadow_max_distance = 95.0
				_sun_light_node.directional_shadow_fade_start = 0.78
			_:
				_sun_light_node.shadow_enabled = true
				_sun_light_node.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
				_sun_light_node.directional_shadow_split_1 = 0.26
				_sun_light_node.directional_shadow_blend_splits = true
				_sun_light_node.directional_shadow_max_distance = 135.0
				_sun_light_node.directional_shadow_fade_start = 0.80


static func _ensure_static_terrain_topology(grid: int) -> void:
	var stride := grid + 1
	if _cached_terrain_uvs.size() == stride * stride and _cached_terrain_indices.size() == grid * grid * 6:
		return
	var uvs := PackedVector2Array()
	uvs.resize(stride * stride)
	var inv_g := 1.0 / float(grid)
	for gz in range(stride):
		var vz := float(gz) * inv_g
		var row := gz * stride
		for gx in range(stride):
			uvs[row + gx] = Vector2(float(gx) * inv_g, vz)
	var indices := PackedInt32Array()
	indices.resize(grid * grid * 6)
	var k := 0
	for gz in range(grid):
		var r0 := gz * stride
		var r1 := r0 + stride
		for gx in range(grid):
			var i0 := r0 + gx
			var i1 := i0 + 1
			var i2 := r1 + gx
			var i3 := i2 + 1
			indices[k] = i0
			indices[k + 1] = i1
			indices[k + 2] = i2
			indices[k + 3] = i1
			indices[k + 4] = i3
			indices[k + 5] = i2
			k += 6
	_cached_terrain_uvs = uvs
	_cached_terrain_indices = indices


func _build_terrain_mesh() -> void:
	var _t_tm0: int = Time.get_ticks_msec()
	const HALF_SIZE := 576.0
	const GRID := 320
	const SPLAT_SIZE := 256
	var mesh: ArrayMesh = null
	var shape: ConcavePolygonShape3D = null

	var t_cache: Dictionary = GameConfig.runtime_terrain_cache if GameConfig != null else {}
	var t_order: Array[int] = GameConfig.runtime_terrain_cache_order if GameConfig != null else []
	if t_cache.has(built_world_seed):
		_last_terrain_cache_hit = true
		var cached: Dictionary = t_cache[built_world_seed] as Dictionary
		mesh = cached["mesh"] as ArrayMesh
		shape = cached["shape"] as ConcavePolygonShape3D
		biome_splatmap_a_tex = cached["splat_a"] as ImageTexture
		biome_splatmap_b_tex = cached["splat_b"] as ImageTexture
		biome_splatmap_c_tex = cached["splat_c"] as ImageTexture
		_terrain_height_grid = cached.get("heights", PackedFloat32Array()) as PackedFloat32Array
	else:
		_last_terrain_cache_hit = false
		_ensure_static_terrain_topology(GRID)
		TerrainMath.prepare_for_parallel_read(built_world_seed)
		var step := (HALF_SIZE * 2.0) / float(GRID)
		var stride := GRID + 1

		# Round 134: Parallel thread-safe per-row height evaluation across all CPU cores (0 shared COW mutation!)
		var row_heights: Array = []
		row_heights.resize(stride)
		var h_task_id: int = WorkerThreadPool.add_group_task(func(gz: int) -> void:
			var z := -HALF_SIZE + float(gz) * step
			var r_arr := PackedFloat32Array()
			r_arr.resize(stride)
			for gx in range(stride):
				r_arr[gx] = TerrainMath.get_height(-HALF_SIZE + float(gx) * step, z)
			row_heights[gz] = r_arr
		, stride, 8, true)
		WorkerThreadPool.wait_for_group_task_completion(h_task_id)

		# Parallel per-row vertex + normal assembly (drops 206K dead get_vertex_weights height calls!)
		var row_verts: Array = []
		var row_norms: Array = []
		row_verts.resize(stride)
		row_norms.resize(stride)
		var two_step := 2.0 * step
		var vn_task_id: int = WorkerThreadPool.add_group_task(func(gz: int) -> void:
			var z := -HALF_SIZE + float(gz) * step
			var r_cur: PackedFloat32Array = row_heights[gz]
			var r_dn: PackedFloat32Array = row_heights[maxi(0, gz - 1)]
			var r_up: PackedFloat32Array = row_heights[mini(GRID, gz + 1)]
			var rv := PackedVector3Array()
			var rn := PackedVector3Array()
			rv.resize(stride)
			rn.resize(stride)
			for gx in range(stride):
				var x := -HALF_SIZE + float(gx) * step
				var gx_l := maxi(0, gx - 1)
				var gx_r := mini(GRID, gx + 1)
				rv[gx] = Vector3(x, r_cur[gx], z)
				rn[gx] = Vector3(r_cur[gx_l] - r_cur[gx_r], two_step, r_dn[gx] - r_up[gx]).normalized()
			row_verts[gz] = rv
			row_norms[gz] = rn
		, stride, 8, true)
		WorkerThreadPool.wait_for_group_task_completion(vn_task_id)

		var verts := PackedVector3Array()
		var norms := PackedVector3Array()
		var h_flat := PackedFloat32Array()
		for gz in range(stride):
			h_flat.append_array(row_heights[gz] as PackedFloat32Array)
			verts.append_array(row_verts[gz] as PackedVector3Array)
			norms.append_array(row_norms[gz] as PackedVector3Array)
		_terrain_height_grid = h_flat

		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = norms
		arrays[Mesh.ARRAY_TEX_UV] = _cached_terrain_uvs
		arrays[Mesh.ARRAY_INDEX] = _cached_terrain_indices

		mesh = ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)

		# Parallel 256x256 RGBA8 Triple Biome Splatmaps using bilinear sampling from already-computed 321x321 row_heights!
		var splat_step := (HALF_SIZE * 2.0) / float(SPLAT_SIZE)
		var inv_step := 1.0 / step
		var splat_rows_a: Array = []
		var splat_rows_b: Array = []
		var splat_rows_c: Array = []
		splat_rows_a.resize(SPLAT_SIZE)
		splat_rows_b.resize(SPLAT_SIZE)
		splat_rows_c.resize(SPLAT_SIZE)
		var sp_task_id: int = WorkerThreadPool.add_group_task(func(py: int) -> void:
			var wz := -HALF_SIZE + (float(py) + 0.5) * splat_step
			var fz := clampf((wz + HALF_SIZE) * inv_step, 0.0, float(GRID) - 0.0001)
			var gz0 := int(fz)
			var gz1 := mini(GRID, gz0 + 1)
			var tz := fz - float(gz0)
			var r0: PackedFloat32Array = row_heights[gz0]
			var r1: PackedFloat32Array = row_heights[gz1]
			var r_dn: PackedFloat32Array = row_heights[maxi(0, gz0 - 1)]
			var r_up: PackedFloat32Array = row_heights[mini(GRID, gz0 + 1)]
			var ba := PackedByteArray()
			var bb := PackedByteArray()
			var bc := PackedByteArray()
			ba.resize(SPLAT_SIZE * 4)
			bb.resize(SPLAT_SIZE * 4)
			bc.resize(SPLAT_SIZE * 4)
			for px in range(SPLAT_SIZE):
				var wx := -HALF_SIZE + (float(px) + 0.5) * splat_step
				var fx := clampf((wx + HALF_SIZE) * inv_step, 0.0, float(GRID) - 0.0001)
				var gx0 := int(fx)
				var gx1 := mini(GRID, gx0 + 1)
				var tx := fx - float(gx0)
				var h00 := r0[gx0]
				var h10 := r0[gx1]
				var h01 := r1[gx0]
				var h11 := r1[gx1]
				var h_c := lerpf(lerpf(h00, h10, tx), lerpf(h01, h11, tx), tz)
				var dh_x := r0[maxi(0, gx0 - 1)] - r0[mini(GRID, gx0 + 1)]
				var dh_z := r_dn[gx0] - r_up[gx0]
				var ny := Vector3(dh_x, two_step, dh_z).normalized().y
				var sp := TerrainMath.sample_splatmaps_fast(wx, wz, h_c, ny)
				var ca: Color = sp[0]
				var cb: Color = sp[1]
				var cc: Color = sp[2] if sp.size() >= 3 else Color(0.0, 0.0, 0.0, 0.0)
				var bi := px * 4
				ba[bi] = clampi(int(round(ca.r * 255.0)), 0, 255)
				ba[bi + 1] = clampi(int(round(ca.g * 255.0)), 0, 255)
				ba[bi + 2] = clampi(int(round(ca.b * 255.0)), 0, 255)
				ba[bi + 3] = clampi(int(round(ca.a * 255.0)), 0, 255)
				bb[bi] = clampi(int(round(cb.r * 255.0)), 0, 255)
				bb[bi + 1] = clampi(int(round(cb.g * 255.0)), 0, 255)
				bb[bi + 2] = clampi(int(round(cb.b * 255.0)), 0, 255)
				bb[bi + 3] = clampi(int(round(cb.a * 255.0)), 0, 255)
				bc[bi] = clampi(int(round(cc.r * 255.0)), 0, 255)
				bc[bi + 1] = clampi(int(round(cc.g * 255.0)), 0, 255)
				bc[bi + 2] = clampi(int(round(cc.b * 255.0)), 0, 255)
				bc[bi + 3] = clampi(int(round(cc.a * 255.0)), 0, 255)
			splat_rows_a[py] = ba
			splat_rows_b[py] = bb
			splat_rows_c[py] = bc
		, SPLAT_SIZE, 8, true)
		WorkerThreadPool.wait_for_group_task_completion(sp_task_id)

		var bytes_a := PackedByteArray()
		var bytes_b := PackedByteArray()
		var bytes_c := PackedByteArray()
		for py in range(SPLAT_SIZE):
			bytes_a.append_array(splat_rows_a[py] as PackedByteArray)
			bytes_b.append_array(splat_rows_b[py] as PackedByteArray)
			bytes_c.append_array(splat_rows_c[py] as PackedByteArray)

		var img_a := Image.create_from_data(SPLAT_SIZE, SPLAT_SIZE, false, Image.FORMAT_RGBA8, bytes_a)
		var img_b := Image.create_from_data(SPLAT_SIZE, SPLAT_SIZE, false, Image.FORMAT_RGBA8, bytes_b)
		var img_c := Image.create_from_data(SPLAT_SIZE, SPLAT_SIZE, false, Image.FORMAT_RGBA8, bytes_c)
		biome_splatmap_a_tex = ImageTexture.create_from_image(img_a)
		biome_splatmap_b_tex = ImageTexture.create_from_image(img_b)
		biome_splatmap_c_tex = ImageTexture.create_from_image(img_c)

	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/stylized_terrain.gdshader")
	mat.set_shader_parameter("biome_splatmap_a", biome_splatmap_a_tex)
	mat.set_shader_parameter("biome_splatmap_b", biome_splatmap_b_tex)
	mat.set_shader_parameter("biome_splatmap_c", biome_splatmap_c_tex)
	mat.set_shader_parameter("has_splatmaps", 1.0)
	mat.set_shader_parameter("terrain_half_size", HALF_SIZE)
	mat.set_shader_parameter("sun_dir", _get_tod_sun_dir(current_live_tod))
	terrain_shader_mat = mat

	var mi := MeshInstance3D.new()
	mi.name = "IslandTerrain"
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	add_child(mi)
	var _t_tc0: int = Time.get_ticks_msec()
	_last_terrain_mesh_ms = _t_tc0 - _t_tm0

	var sb := StaticBody3D.new()
	sb.name = "TerrainCollision"
	var cs := CollisionShape3D.new()
	if shape == null:
		shape = ConcavePolygonShape3D.new()
		shape.set_faces(mesh.get_faces())
		if GameConfig != null:
			t_cache[built_world_seed] = {
				"mesh": mesh,
				"shape": shape,
				"splat_a": biome_splatmap_a_tex,
				"splat_b": biome_splatmap_b_tex,
				"splat_c": biome_splatmap_c_tex,
				"heights": _terrain_height_grid
			}
			t_order.append(built_world_seed)
			while t_order.size() > TERRAIN_SEED_CACHE_MAX:
				var evict_s: int = t_order.pop_front()
				t_cache.erase(evict_s)
	cs.shape = shape
	sb.add_child(cs)
	add_child(sb)
	_last_terrain_collider_ms = Time.get_ticks_msec() - _t_tc0


func _apply_tod_water(tod: String) -> void:
	if ocean_material == null:
		return
	match tod:
		"sunset":
			ocean_material.set_shader_parameter("shallow_color", Color(0.16, 0.68, 0.78, 0.86))
			ocean_material.set_shader_parameter("mid_color", Color(0.10, 0.36, 0.60, 0.92))
			ocean_material.set_shader_parameter("deep_color", Color(0.06, 0.14, 0.38, 0.96))
			ocean_material.set_shader_parameter("sun_dir", Vector3(-0.35, 0.24, -0.90).normalized())
			ocean_material.set_shader_parameter("glint_color", Color(1.0, 0.72, 0.34))
			ocean_material.set_shader_parameter("sky_reflect_color", Color(0.98, 0.62, 0.44))
			ocean_material.set_shader_parameter("foam_boost", 1.15)
		"twilight":
			ocean_material.set_shader_parameter("shallow_color", Color(0.08, 0.46, 0.72, 0.88))
			ocean_material.set_shader_parameter("mid_color", Color(0.04, 0.24, 0.50, 0.93))
			ocean_material.set_shader_parameter("deep_color", Color(0.02, 0.09, 0.28, 0.97))
			ocean_material.set_shader_parameter("sun_dir", Vector3(0.45, 0.38, -0.80).normalized())
			ocean_material.set_shader_parameter("glint_color", Color(0.76, 0.90, 1.0))
			ocean_material.set_shader_parameter("sky_reflect_color", Color(0.32, 0.48, 0.92))
			ocean_material.set_shader_parameter("foam_boost", 1.20)
		_:
			ocean_material.set_shader_parameter("shallow_color", Color(0.09, 0.54, 0.58, 0.72))
			ocean_material.set_shader_parameter("mid_color", Color(0.03, 0.30, 0.48, 0.86))
			ocean_material.set_shader_parameter("deep_color", Color(0.015, 0.13, 0.32, 0.94))
			ocean_material.set_shader_parameter("sun_dir", Vector3(-0.42, 0.55, -0.72).normalized())
			ocean_material.set_shader_parameter("glint_color", Color(1.0, 0.95, 0.78))
			ocean_material.set_shader_parameter("sky_reflect_color", Color(0.46, 0.72, 0.94))
			ocean_material.set_shader_parameter("foam_boost", 1.0)


func _build_water_plane() -> void:
	_fwb().build_water_plane()


func _apply_visibility_range_recursive(node: Node, end_dist: float, margin: float = 25.0) -> void:
	if node == null or not is_instance_valid(node):
		return
	if node is GeometryInstance3D and not (node is GPUParticles3D) and not (node is Label3D):
		var gi := node as GeometryInstance3D
		gi.visibility_range_end = end_dist
		gi.visibility_range_end_margin = margin
		gi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
		_culled_mesh_count += 1
	for ch in node.get_children():
		_apply_visibility_range_recursive(ch, end_dist, margin)


func _register_regional_particle_emitter(emitter: GPUParticles3D, radius_m: float = 175.0) -> void:
	if emitter == null or not is_instance_valid(emitter):
		return
	var wpos: Vector3 = emitter.global_position if emitter.is_inside_tree() else emitter.position
	_regional_particle_emitters.append({
		"node": emitter,
		"pos": wpos,
		"radius": radius_m
	})


func _update_regional_particle_culling() -> void:
	var vp := get_viewport() if is_inside_tree() else null
	var cam := vp.get_camera_3d() if vp != null else null
	var cam_pos := cam.global_position if cam != null else Vector3.ZERO
	if not _regional_particle_emitters.is_empty() and cam != null:
		var kept_emitters: Array[Dictionary] = []
		for entry in _regional_particle_emitters:
			var raw_nd: Variant = entry.get("node")
			if not is_instance_valid(raw_nd):
				continue
			kept_emitters.append(entry)
			var nd: GPUParticles3D = raw_nd as GPUParticles3D
			var epos: Vector3 = nd.global_position if nd.is_inside_tree() else (entry.get("pos", Vector3.ZERO) as Vector3)
			var rad: float = float(entry.get("radius", 175.0))
			var should_emit: bool = nd.is_visible_in_tree() and (cam_pos.distance_to(epos) <= rad)
			if nd.emitting != should_emit:
				nd.emitting = should_emit
		if kept_emitters.size() != _regional_particle_emitters.size():
			_regional_particle_emitters = kept_emitters


func _collect_glb_meshes_recursive(node: Node, acc_xform: Transform3D, out_entries: Array[Dictionary]) -> void:
	var next_xf: Transform3D = acc_xform
	if node is Node3D:
		next_xf = acc_xform * (node as Node3D).transform
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			out_entries.append({"mesh": mi.mesh, "xform": next_xf})
	for ch in node.get_children():
		_collect_glb_meshes_recursive(ch, next_xf, out_entries)


func _load_cached_scene(path: String) -> PackedScene:
	var k := "wb_ps|" + path
	if GameConfig != null and GameConfig.runtime_material_cache.has(k):
		return GameConfig.runtime_material_cache[k] as PackedScene
	var ps: PackedScene = (load(path) as PackedScene) if ResourceLoader.exists(path) else null
	if GameConfig != null:
		GameConfig.runtime_material_cache[k] = ps
	return ps


func _extract_glb_mesh_entries(path: String) -> Array[Dictionary]:
	if _glb_mesh_cache.has(path):
		return _glb_mesh_cache[path] as Array[Dictionary]
	var entries: Array[Dictionary] = []
	var ps: PackedScene = _load_cached_scene(path)
	if ps == null:
		_glb_mesh_cache[path] = entries
		return entries
	var proto := ps.instantiate() as Node3D
	if proto != null:
		for ch in proto.get_children():
			_collect_glb_meshes_recursive(ch, Transform3D.IDENTITY, entries)
		if proto is MeshInstance3D and (proto as MeshInstance3D).mesh != null:
			entries.append({"mesh": (proto as MeshInstance3D).mesh, "xform": Transform3D.IDENTITY})
		proto.free()
	_glb_mesh_cache[path] = entries
	return entries


func _finalize_world_culling_registries() -> void:
	# 1. Cache animated child node refs so _process() has ZERO per-frame get_node_or_null() calls!
	_cached_gale_ring_halos.clear()
	for gpad in gale_ring_pads:
		if is_instance_valid(gpad):
			var halo := gpad.get_node_or_null("GaleRingHalo") as Node3D
			if halo != null:
				_cached_gale_ring_halos.append(halo)
	_cached_dive_ring_tori.clear()
	for dr_node in laputa_dive_rings:
		if is_instance_valid(dr_node):
			var tor := dr_node.get_node_or_null("DiveRingTorus") as Node3D
			if tor != null:
				_cached_dive_ring_tori.append(tor)
	for fs in fishing_spots:
		var r_nd: Node3D = fs.get("ripple_ring") as Node3D
		if is_instance_valid(r_nd):
			fs["ripple_outer"] = r_nd.get_node_or_null("FishingRippleOuter") as Node3D
			fs["ripple_inner"] = r_nd.get_node_or_null("FishingRippleInner") as Node3D

	# 2. Round 136 Single-Pass World Finalize Sweep: Ma Label3D declutter + OmniLight3D distance-fade & culling + GPUParticles3D registration in ONE DFS!
	var reg_particles: Dictionary = {}
	for entry in _regional_particle_emitters:
		var raw_nd: Variant = entry.get("node")
		if is_instance_valid(raw_nd):
			reg_particles[(raw_nd as GPUParticles3D).get_instance_id()] = true
	_culled_omni_lights.clear()
	sky_label3d_total_before_ma = 0
	sky_label3d_visible_after_ma = 0
	omni_fade_configured_count = 0
	var stack_nodes: Array[Node] = [self]
	var stack_skip_ma: Array[bool] = [false]
	while not stack_nodes.is_empty():
		var cur: Node = stack_nodes.pop_back()
		var skip_ma: bool = stack_skip_ma.pop_back()
		if cur is GPUParticles3D:
			var gp := cur as GPUParticles3D
			if not reg_particles.has(gp.get_instance_id()):
				_register_regional_particle_emitter(gp, 165.0)
				reg_particles[gp.get_instance_id()] = true
		elif cur is OmniLight3D:
			var ol := cur as OmniLight3D
			if not ol.distance_fade_enabled:
				ol.distance_fade_enabled = true
				ol.distance_fade_begin = 68.0
				ol.distance_fade_length = 24.0
				ol.distance_fade_shadow = 48.0
			omni_fade_configured_count += 1
			var nm := ol.name
			var is_int := ("Interior" in nm or "Floor" in nm)
			var is_lan := ("Lantern" in nm or "Torch" in nm or (ol.get_parent() != null and "Lantern" in ol.get_parent().name))
			_culled_omni_lights.append({
				"light": ol,
				"base_energy": maxf(0.8, ol.light_energy),
				"is_interior": is_int,
				"is_lantern": is_lan
			})
		elif (not skip_ma) and (cur is Label3D):
			var l3 := cur as Label3D
			sky_label3d_total_before_ma += 1
			var parent_node := l3.get_parent()
			var keep_beacon := false
			if parent_node != null:
				if parent_node.has_meta("spirit_vault_idx") or parent_node.has_meta("bounty_notice_board") or parent_node.has_meta("sky_lift_tower"):
					keep_beacon = true
			if keep_beacon:
				l3.visibility_range_begin = 0.0
				l3.visibility_range_end = 32.0
				l3.visibility_range_end_margin = 6.0
				l3.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				sky_label3d_visible_after_ma += 1
			else:
				l3.visible = false
				l3.set_meta("ma_decluttered", true)
		for ch in cur.get_children():
			var ch_skip: bool = skip_ma or (ch is ForgeStation or ch is LootChest or ch is RealmEventNode or ch is PortableCampfire)
			stack_nodes.append(ch)
			stack_skip_ma.append(ch_skip)
	update_omni_light_culling(Vector3.ZERO)
	_fwb().apply_r92_drawcall_culling_sweep()


func update_omni_light_culling(focus_pos: Vector3) -> int:
	if _culled_omni_lights.is_empty():
		return 0
	var tod := _normalize_tod_id(GameConfig.time_of_day)
	var is_daytime := (tod == "morning")
	var rad_sq := OMNI_LIGHT_CULL_RADIUS * OMNI_LIGHT_CULL_RADIUS
	var candidates: Array[Dictionary] = []
	for entry in _culled_omni_lights:
		var raw_ol: Variant = entry.get("light")
		if not is_instance_valid(raw_ol):
			continue
		var ol: OmniLight3D = raw_ol as OmniLight3D
		var is_int: bool = bool(entry.get("is_interior", false))
		var is_lan: bool = bool(entry.get("is_lantern", false))
		# Turn off decorative outdoor lanterns in bright morning daytime to save Forward+ light cluster slots!
		if is_daytime and is_lan and not is_int:
			ol.visible = false
			continue
		var lpos: Vector3 = ol.global_position if ol.is_inside_tree() else ol.position
		var d_sq: float = lpos.distance_squared_to(focus_pos)
		if d_sq > rad_sq:
			ol.visible = false
			continue
		candidates.append({"light": ol, "d_sq": d_sq})
	candidates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["d_sq"]) < float(b["d_sq"]))
	var active_cnt: int = 0
	for i in range(candidates.size()):
		var ol: OmniLight3D = candidates[i]["light"] as OmniLight3D
		if i < MAX_ACTIVE_OMNI_LIGHTS:
			ol.visible = true
			active_cnt += 1
		else:
			ol.visible = false
	return active_cnt


func get_active_omni_light_count() -> int:
	var n: int = 0
	for entry in _culled_omni_lights:
		var raw_ol: Variant = entry.get("light")
		if is_instance_valid(raw_ol) and (raw_ol as OmniLight3D).visible:
			n += 1
	return n


func get_world_perf_stats() -> Dictionary:
	var active_n: int = 0
	var valid_n: int = 0
	for entry in _regional_particle_emitters:
		var raw_nd: Variant = entry.get("node")
		if is_instance_valid(raw_nd):
			valid_n += 1
			if (raw_nd as GPUParticles3D).emitting:
				active_n += 1
	return {
		"culled_mesh_count": _culled_mesh_count,
		"active_particle_emitters": active_n,
		"total_particle_emitters": valid_n,
		"active_omni_lights": get_active_omni_light_count(),
		"total_omni_lights": _culled_omni_lights.size(),
		"tree_multimesh_count": tree_multimesh_count,
		"bush_multimesh_count": bush_multimesh_count,
		"rock_multimesh_count": rock_multimesh_count,
		"viaduct_multimesh_count": viaduct_multimesh_count,
		"viaduct_collider_bodies": viaduct_collider_body_count,
		"anim_culled_nodes_last_frame": anim_culled_nodes_last_frame,
		"cached_anim_nodes_ok": (not _cached_gale_ring_halos.is_empty() or not _cached_dive_ring_tori.is_empty() or not fishing_spots.is_empty()),
		"visibility_tier_flora_m": 135.0,
		"visibility_tier_props_m": 210.0
	}


func is_point_indoor(pos: Vector3) -> bool:
	for eb in _enterable_building_bounds:
		var nd: Node3D = eb.get("node") as Node3D
		if not is_instance_valid(nd):
			continue
		var lp: Vector3 = nd.to_local(pos)
		var hx: float = float(eb.get("half_x", 4.0))
		var hz: float = float(eb.get("half_z", 4.0))
		var my: float = float(eb.get("max_y", 3.65))
		if absf(lp.x) <= hx and absf(lp.z) <= hz and lp.y >= -0.25 and lp.y <= my:
			if lp.y <= 3.65:
				return true
			var w3d := get_world_3d() if is_inside_tree() else null
			if w3d != null and w3d.direct_space_state != null:
				var q := PhysicsRayQueryParameters3D.create(pos + Vector3(0.0, 1.35, 0.0), pos + Vector3(0.0, 5.2, 0.0), 1)
				q.collide_with_areas = false
				q.collide_with_bodies = true
				if not w3d.direct_space_state.intersect_ray(q).is_empty():
					return true
			else:
				return true
	return false


func _place_glb(path: String, parent: Node3D, pos: Vector3, rot_y_deg: float, uniform_scale: float, collider_box: Vector3 = Vector3.ZERO) -> Node3D:
	var scene: PackedScene = _load_cached_scene(path)
	if scene == null:
		return null
	var inst := scene.instantiate() as Node3D
	inst.position = pos
	inst.rotation_degrees = Vector3(0.0, rot_y_deg, 0.0)
	inst.scale = Vector3.ONE * uniform_scale
	parent.add_child(inst)

	if collider_box != Vector3.ZERO:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = collider_box
		cs.shape = box
		cs.position = Vector3(0.0, collider_box.y * 0.5, 0.0)
		sb.position = pos
		sb.rotation_degrees = Vector3(0.0, rot_y_deg, 0.0)
		sb.add_child(cs)
		parent.add_child(sb)
		if RoofCap.wants_cap(path, collider_box):
			RoofCap.add_cap(inst, sb, "%s|%.3f" % [path, uniform_scale])

	return inst


func _add_box_collider(sb: StaticBody3D, local_pos: Vector3, box_size: Vector3, rot_deg: Vector3 = Vector3.ZERO) -> void:
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = box_size
	cs.shape = bx
	cs.position = local_pos
	cs.rotation_degrees = rot_deg
	sb.add_child(cs)


func _add_ramp_collider(sb: StaticBody3D, start_pt: Vector3, end_pt: Vector3, width: float, thickness: float = 0.28) -> void:
	var diff := end_pt - start_pt
	var ramp_len := diff.length()
	if ramp_len < 0.05:
		return
	var mid := (start_pt + end_pt) * 0.5
	var dir_n := diff / ramp_len
	# Build orthonormal basis where +Z runs up the ramp, +Y is ramp surface normal, +X is ramp width
	var right_v := Vector3.UP.cross(dir_n)
	if right_v.length_squared() < 0.0001:
		right_v = Vector3.RIGHT
	else:
		right_v = right_v.normalized()
	var up_v := dir_n.cross(right_v).normalized()
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = Vector3(width, thickness, ramp_len + 0.18)
	cs.shape = bx
	cs.transform = Transform3D(Basis(right_v, up_v, dir_n), mid - up_v * (thickness * 0.5))
	sb.add_child(cs)


# Wave 3 Enterable Hero Building hollow multi-wall + floor + climbable stair ramp + balcony/rooftop collider specs
# Millimeter-exact Godot Y-up local coordinates matching w3-blender-arch GLB exports (#84) — ZERO blocked doorways!
const ENTERABLE_BUILDING_SPECS := {
	"inn": {
		"path": "res://assets/models/custom/ghibli_enterable_inn.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.80, 0.90, 8.00),
		# Open front doorway (+Z: 2.6x2.9m) & open side doorway (+X: 2.2x2.7m) — ZERO blocking box!
		"wall_boxes": [
			{"pos": Vector3(-2.75, 1.95, 3.62), "size": Vector3(2.90, 3.20, 0.36)},    # front_L
			{"pos": Vector3(2.75, 1.95, 3.62), "size": Vector3(2.90, 3.20, 0.36)},     # front_R
			{"pos": Vector3(4.02, 1.95, 2.45), "size": Vector3(0.36, 3.20, 2.70)},     # side_+X_F
			{"pos": Vector3(4.02, 1.95, -2.45), "size": Vector3(0.36, 3.20, 2.70)},    # side_+X_B
			{"pos": Vector3(0.0, 1.95, -3.62), "size": Vector3(8.40, 3.20, 0.36)},     # back_-Z
			{"pos": Vector3(-4.02, 1.95, 0.0), "size": Vector3(0.36, 3.20, 7.60)},     # left_-X
			{"pos": Vector3(0.0, 5.025, -0.775), "size": Vector3(8.00, 2.35, 5.85)}    # upper_story
		],
		"deck_boxes": [
			{"pos": Vector3(-0.65, 3.70, 3.65), "size": Vector3(10.00, 0.30, 3.00)},   # 2nd-floor balcony (deck_y=3.85)
			{"pos": Vector3(-4.925, 3.70, 1.875), "size": Vector3(1.45, 0.30, 0.55)},  # stair_top landing
			{"pos": Vector3(0.015, 3.70, -0.875), "size": Vector3(8.67, 0.30, 6.05)},  # ceiling slab
			{"pos": Vector3(-4.925, -0.10, -4.025), "size": Vector3(1.45, 0.90, 0.85)} # stair bottom pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.75), "end": Vector3(0.0, 0.35, 3.95), "width": 2.55},      # front door threshold ramp
			{"start": Vector3(5.15, 0.0, 0.0), "end": Vector3(4.35, 0.35, 0.0), "width": 2.15},      # side door threshold ramp
			{"start": Vector3(-4.90, 0.0, -5.05), "end": Vector3(-4.90, 0.35, -4.40), "width": 1.42},# stair foot approach ramp
			{"start": Vector3(-4.90, 0.35, -3.60), "end": Vector3(-4.90, 3.85, 1.60), "width": 1.40} # exterior -X staircase (33.9 deg)
		],
		"chest_local": Vector3(0.45, 0.36, -0.25),
		"upper_chest_local": Vector3(2.35, 3.87, 3.45),
		"upper_pickup_local": Vector3(-1.35, 3.87, 3.55),
		"balcony_leap_local": Vector3(0.45, 3.87, 4.70),
		"light_local": Vector3(0.0, 2.65, 0.0),
		"upper_light_local": Vector3(0.0, 5.50, 3.65),
		"light_col": Color(1.0, 0.84, 0.48)
	},
	"chalet": {
		"path": "res://assets/models/custom/ghibli_enterable_chalet.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.50, 0.90, 7.70),
		# Open front (+Z: 2.5x2.8m) & rear (-Z: 2.5x2.8m) timber archways — clean walk-through snow lodge!
		"wall_boxes": [
			{"pos": Vector3(-2.625, 1.885, 3.42), "size": Vector3(2.75, 3.07, 0.36)},  # front_L
			{"pos": Vector3(2.625, 1.885, 3.42), "size": Vector3(2.75, 3.07, 0.36)},   # front_R
			{"pos": Vector3(-2.625, 1.885, -3.42), "size": Vector3(2.75, 3.07, 0.36)}, # rear_L
			{"pos": Vector3(2.625, 1.885, -3.42), "size": Vector3(2.75, 3.07, 0.36)},  # rear_R
			{"pos": Vector3(-3.82, 1.885, 0.0), "size": Vector3(0.36, 3.07, 7.20)},    # left_-X
			{"pos": Vector3(3.82, 1.885, 0.0), "size": Vector3(0.36, 3.07, 7.20)},     # right_+X
			{"pos": Vector3(0.0, 4.625, -0.70), "size": Vector3(7.60, 1.85, 5.50)}     # upper_loft
		],
		"deck_boxes": [
			{"pos": Vector3(0.60, 3.56, 3.525), "size": Vector3(9.70, 0.28, 2.95)},    # snow-view loft deck (deck_y=3.70)
			{"pos": Vector3(4.725, 3.56, 2.325), "size": Vector3(1.45, 0.28, 0.55)},   # stair_top landing
			{"pos": Vector3(0.0, 3.56, -0.85), "size": Vector3(8.32, 0.28, 5.80)},     # ceiling slab
			{"pos": Vector3(4.725, -0.10, -2.925), "size": Vector3(1.45, 0.90, 1.05)}  # stair bottom pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.60), "end": Vector3(0.0, 0.35, 3.80), "width": 2.45},      # front door threshold ramp
			{"start": Vector3(0.0, 0.0, -4.60), "end": Vector3(0.0, 0.35, -3.80), "width": 2.45},    # rear door threshold ramp
			{"start": Vector3(4.70, 0.0, -4.05), "end": Vector3(4.70, 0.35, -3.40), "width": 1.42},  # stair foot approach ramp
			{"start": Vector3(4.70, 0.35, -2.40), "end": Vector3(4.70, 3.70, 2.60), "width": 1.40}   # exterior +X staircase (33.8 deg)
		],
		"chest_local": Vector3(0.40, 0.36, 0.0),
		"upper_chest_local": Vector3(-2.15, 3.72, 3.45),
		"upper_pickup_local": Vector3(1.25, 3.72, 3.55),
		"balcony_leap_local": Vector3(-0.35, 3.72, 4.55),
		"light_local": Vector3(0.0, 2.55, 0.0),
		"upper_light_local": Vector3(0.0, 5.35, 3.55),
		"light_col": Color(1.0, 0.78, 0.42)
	},
	"adobe_bazaar": {
		"path": "res://assets/models/custom/ghibli_enterable_adobe_bazaar.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(9.40, 0.90, 8.60),
		# Wide open sunlit desert archways on 3 sides (+Z 3.0x2.95m, -X 2.6x2.85m, +X 2.6x2.85m) + rooftop lookout (y=3.95)!
		"wall_boxes": [
			{"pos": Vector3(-2.95, 2.0, 3.80), "size": Vector3(2.90, 3.30, 0.40)},     # front_L
			{"pos": Vector3(2.95, 2.0, 3.80), "size": Vector3(2.90, 3.30, 0.40)},      # front_R
			{"pos": Vector3(-4.20, 2.0, 2.65), "size": Vector3(0.40, 3.30, 2.70)},     # left_F
			{"pos": Vector3(-4.20, 2.0, -2.65), "size": Vector3(0.40, 3.30, 2.70)},    # left_B
			{"pos": Vector3(4.20, 2.0, 2.65), "size": Vector3(0.40, 3.30, 2.70)},      # right_F
			{"pos": Vector3(4.20, 2.0, -2.65), "size": Vector3(0.40, 3.30, 2.70)},     # right_B
			{"pos": Vector3(0.0, 2.0, -3.80), "size": Vector3(8.80, 3.30, 0.40)}       # back_-Z
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.80, 0.0), "size": Vector3(9.04, 0.30, 8.24)},       # rooftop parapet deck (deck_y=3.95)
			{"pos": Vector3(3.60, 3.80, -4.725), "size": Vector3(1.80, 0.30, 1.45)},   # stair_top landing
			{"pos": Vector3(-3.30, -0.10, -4.725), "size": Vector3(1.20, 0.90, 1.45)}  # stair bottom pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 5.05), "end": Vector3(0.0, 0.35, 4.25), "width": 2.95},      # front archway threshold ramp
			{"start": Vector3(-5.45, 0.0, 0.0), "end": Vector3(-4.65, 0.35, 0.0), "width": 2.55},    # left archway threshold ramp
			{"start": Vector3(5.45, 0.0, 0.0), "end": Vector3(4.65, 0.35, 0.0), "width": 2.55},      # right archway threshold ramp
			{"start": Vector3(-4.55, 0.0, -4.725), "end": Vector3(-3.85, 0.35, -4.725), "width": 1.45}, # stair foot approach
			{"start": Vector3(-2.70, 0.35, -4.725), "end": Vector3(2.70, 3.95, -4.725), "width": 1.45}  # rear sandstone stair (33.7 deg)
		],
		"chest_local": Vector3(0.0, 0.36, 0.0),
		"upper_chest_local": Vector3(-1.85, 3.97, -0.65),
		"upper_pickup_local": Vector3(1.85, 3.97, 1.35),
		"balcony_leap_local": Vector3(0.0, 3.97, 3.45),
		"light_local": Vector3(0.0, 2.75, 0.0),
		"upper_light_local": Vector3(0.0, 5.75, 0.0),
		"light_col": Color(1.0, 0.86, 0.44)
	},
	# Round 53 Enterable Mini-POIs Phase 2 & Calcifer Obsidian Hall (millimeter-exact #104 Godot Y-up specs from r53-blender-caldera!)
	"caldera_forge": {
		"path": "res://assets/models/custom/ghibli_volcanic_caldera_forge.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.15, 0.0),
		"floor_size": Vector3(9.20, 1.00, 8.40),
		# Open arches: Front +Z (2.80x2.90m) & Side -X (2.40x2.80m); rooftop lookout deck_y=4.00!
		"wall_boxes": [
			{"pos": Vector3(-2.85, 2.025, 3.69), "size": Vector3(2.90, 3.35, 0.42)},     # front_L
			{"pos": Vector3(2.85, 2.025, 3.69), "size": Vector3(2.90, 3.35, 0.42)},      # front_R
			{"pos": Vector3(-4.09, 2.025, 2.55), "size": Vector3(0.42, 3.35, 2.70)},     # side_-X_F
			{"pos": Vector3(-4.09, 2.025, -2.55), "size": Vector3(0.42, 3.35, 2.70)},    # side_-X_B
			{"pos": Vector3(0.0, 2.025, -3.69), "size": Vector3(8.60, 3.35, 0.42)},      # back_-Z
			{"pos": Vector3(4.09, 2.025, 0.0), "size": Vector3(0.42, 3.35, 7.80)},       # right_+X
			{"pos": Vector3(0.0, 5.225, -3.32), "size": Vector3(1.84, 2.45, 1.12)}       # chimney
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.85, 0.0), "size": Vector3(8.90, 0.30, 8.10)},         # lookout (deck_y=4.00)
			{"pos": Vector3(5.025, 3.85, 3.10), "size": Vector3(1.45, 0.30, 1.90)},      # top_landing
			{"pos": Vector3(5.025, -0.15, -3.875), "size": Vector3(1.45, 1.00, 1.05)}    # bot_pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.95), "end": Vector3(0.0, 0.35, 4.15), "width": 2.75},       # front arch ramp
			{"start": Vector3(-5.35, 0.0, 0.0), "end": Vector3(-4.55, 0.35, 0.0), "width": 2.35},     # side arch ramp
			{"start": Vector3(5.025, 0.0, -5.10), "end": Vector3(5.025, 0.35, -4.35), "width": 1.45}, # stair foot ramp
			{"start": Vector3(5.025, 0.35, -3.35), "end": Vector3(5.025, 4.00, 2.15), "width": 1.45}  # ext stair (33.6 deg)
		],
		"chest_local": Vector3(0.0, 0.36, 0.25),
		"upper_chest_local": Vector3(-2.10, 4.02, -0.85),
		"upper_pickup_local": Vector3(1.65, 4.02, 1.25),
		"balcony_leap_local": Vector3(-0.65, 4.02, 3.25),
		"light_local": Vector3(0.0, 2.55, -0.55),
		"upper_light_local": Vector3(0.0, 5.85, 0.25),
		"light_col": Color(1.0, 0.56, 0.18)
	},
	"kiki_bakery": {
		"path": "res://assets/models/custom/ghibli_enterable_kiki_bakery.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.30, 0.90, 7.30),
		# Open doors: Front +Z (2.50x2.80m) & Side +X (2.20x2.60m); balcony deck_y=3.65!
		"wall_boxes": [
			{"pos": Vector3(-2.575, 1.85, 3.22), "size": Vector3(2.65, 3.00, 0.36)},     # front_L
			{"pos": Vector3(2.575, 1.85, 3.22), "size": Vector3(2.65, 3.00, 0.36)},      # front_R
			{"pos": Vector3(3.72, 1.85, 2.25), "size": Vector3(0.36, 3.00, 2.30)},       # side_+X_F
			{"pos": Vector3(3.72, 1.85, -2.25), "size": Vector3(0.36, 3.00, 2.30)},      # side_+X_B
			{"pos": Vector3(0.0, 1.85, -3.22), "size": Vector3(7.80, 3.00, 0.36)},       # back_-Z
			{"pos": Vector3(-3.72, 1.85, 0.0), "size": Vector3(0.36, 3.00, 6.80)},       # left_-X
			{"pos": Vector3(0.0, 4.70, -0.65), "size": Vector3(7.40, 2.10, 5.20)}        # upper_loft
		],
		"deck_boxes": [
			{"pos": Vector3(-0.65, 3.50, 3.40), "size": Vector3(9.40, 0.30, 2.90)},      # balcony (deck_y=3.65)
			{"pos": Vector3(-4.625, 3.50, 2.71), "size": Vector3(1.45, 0.30, 1.62)},     # top_landing
			{"pos": Vector3(0.0, 3.50, -0.785), "size": Vector3(8.04, 0.30, 5.47)},      # ceiling
			{"pos": Vector3(-4.625, -0.10, -3.525), "size": Vector3(1.45, 0.90, 0.85)}   # bot_pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.40), "end": Vector3(0.0, 0.35, 3.60), "width": 2.45},       # front door ramp
			{"start": Vector3(4.90, 0.0, 0.0), "end": Vector3(4.10, 0.35, 0.0), "width": 2.15},       # side door ramp
			{"start": Vector3(-4.60, 0.0, -4.65), "end": Vector3(-4.60, 0.35, -3.90), "width": 1.40}, # stair foot ramp
			{"start": Vector3(-4.60, 0.35, -3.10), "end": Vector3(-4.60, 3.65, 1.90), "width": 1.40}  # ext stair (33.4 deg)
		],
		"chest_local": Vector3(0.45, 0.36, 0.15),
		"upper_chest_local": Vector3(2.15, 3.67, 3.30),
		"upper_pickup_local": Vector3(-1.45, 3.67, 3.40),
		"balcony_leap_local": Vector3(0.35, 3.67, 4.40),
		"light_local": Vector3(0.20, 2.55, 0.15),
		"upper_light_local": Vector3(0.20, 5.35, 3.40),
		"light_col": Color(1.0, 0.84, 0.48)
	},
	"bathhouse_pavilion": {
		"path": "res://assets/models/custom/ghibli_enterable_bathhouse_pavilion.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.90, 0.90, 8.10),
		# Open arches: Front +Z & Rear -Z (2.60x2.85m); veranda deck_y=3.75!
		"wall_boxes": [
			{"pos": Vector3(-2.70, 1.90, 3.52), "size": Vector3(2.80, 3.10, 0.36)},      # front_L
			{"pos": Vector3(2.70, 1.90, 3.52), "size": Vector3(2.80, 3.10, 0.36)},       # front_R
			{"pos": Vector3(-2.70, 1.90, -3.52), "size": Vector3(2.80, 3.10, 0.36)},     # rear_L
			{"pos": Vector3(2.70, 1.90, -3.52), "size": Vector3(2.80, 3.10, 0.36)},      # rear_R
			{"pos": Vector3(-3.92, 1.90, 0.0), "size": Vector3(0.36, 3.10, 7.40)},       # left_-X
			{"pos": Vector3(3.92, 1.90, 0.0), "size": Vector3(0.36, 3.10, 7.40)},        # right_+X
			{"pos": Vector3(0.0, 4.80, -0.575), "size": Vector3(7.30, 2.10, 5.55)}       # upper_gallery
		],
		"deck_boxes": [
			{"pos": Vector3(0.60, 3.60, 3.625), "size": Vector3(9.90, 0.30, 2.85)},      # veranda (deck_y=3.75)
			{"pos": Vector3(4.825, 3.60, 3.135), "size": Vector3(1.45, 0.30, 1.37)},     # top_landing
			{"pos": Vector3(0.0, 3.60, -0.81), "size": Vector3(8.52, 0.30, 6.02)},       # ceiling
			{"pos": Vector3(4.825, -0.10, -3.15), "size": Vector3(1.45, 0.90, 1.00)}     # bot_pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.80), "end": Vector3(0.0, 0.35, 4.00), "width": 2.55},       # front arch ramp
			{"start": Vector3(0.0, 0.0, -4.80), "end": Vector3(0.0, 0.35, -4.00), "width": 2.55},     # rear arch ramp
			{"start": Vector3(4.80, 0.0, -4.35), "end": Vector3(4.80, 0.35, -3.60), "width": 1.40},   # stair foot ramp
			{"start": Vector3(4.80, 0.35, -2.65), "end": Vector3(4.80, 3.75, 2.45), "width": 1.40}    # ext stair (33.7 deg)
		],
		"chest_local": Vector3(0.85, 0.36, 0.0),
		"upper_chest_local": Vector3(-2.25, 3.77, 3.55),
		"upper_pickup_local": Vector3(1.55, 3.77, 3.60),
		"balcony_leap_local": Vector3(-0.35, 3.77, 4.60),
		"light_local": Vector3(0.0, 2.60, 0.0),
		"upper_light_local": Vector3(0.0, 5.45, 3.60),
		"light_col": Color(1.0, 0.78, 0.42)
	},
	# Round 54 Enterable Buildings Phase 3 (#10 Sunflower Windmill Cottage & #11 Seaside Ghibli Boathouse — millimeter-exact #120 Godot Y-up specs from r54-blender-sky!)
	"windmill_house": {
		"path": "res://assets/models/custom/ghibli_enterable_windmill_house.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.50, 0.90, 7.50),
		# Open doors: Front +Z (2.50x2.80m) & Side +X (2.20x2.60m); front balcony deck_y=3.70!
		"wall_boxes": [
			{"pos": Vector3(-2.625, 1.875, 3.32), "size": Vector3(2.75, 3.05, 0.36)},     # front_L
			{"pos": Vector3(2.625, 1.875, 3.32), "size": Vector3(2.75, 3.05, 0.36)},      # front_R
			{"pos": Vector3(3.82, 1.875, 2.30), "size": Vector3(0.36, 3.05, 2.40)},       # side_+X_F
			{"pos": Vector3(3.82, 1.875, -2.30), "size": Vector3(0.36, 3.05, 2.40)},      # side_+X_B
			{"pos": Vector3(0.0, 1.875, -3.32), "size": Vector3(8.00, 3.05, 0.36)},       # back_-Z
			{"pos": Vector3(-3.82, 1.875, 0.0), "size": Vector3(0.36, 3.05, 7.00)},       # left_-X
			{"pos": Vector3(-0.525, 4.725, -0.65), "size": Vector3(6.65, 2.05, 5.40)},    # upper_attic
			{"pos": Vector3(4.965, 4.175, -2.95), "size": Vector3(2.83, 9.45, 2.90)}      # windmill_drum
		],
		"deck_boxes": [
			{"pos": Vector3(-0.65, 3.55, 3.50), "size": Vector3(9.60, 0.30, 2.90)},       # front_balcony (deck_y=3.70)
			{"pos": Vector3(-4.725, 3.55, 2.76), "size": Vector3(1.45, 0.30, 1.72)},      # top_landing
			{"pos": Vector3(0.0, 3.55, -0.785), "size": Vector3(8.24, 0.30, 5.67)},       # ceiling
			{"pos": Vector3(-4.725, -0.10, -3.55), "size": Vector3(1.45, 0.90, 0.90)}     # bot_pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.50), "end": Vector3(0.0, 0.35, 3.70), "width": 2.45},       # front door ramp
			{"start": Vector3(5.00, 0.0, 0.0), "end": Vector3(4.20, 0.35, 0.0), "width": 2.15},       # side door ramp
			{"start": Vector3(-4.725, 0.0, -4.70), "end": Vector3(-4.725, 0.35, -3.95), "width": 1.45}, # stair foot ramp
			{"start": Vector3(-4.725, 0.35, -3.10), "end": Vector3(-4.725, 3.70, 1.90), "width": 1.45}  # ext stair (33.8 deg)
		],
		"chest_local": Vector3(0.45, 0.36, 0.15),
		"upper_chest_local": Vector3(2.25, 3.72, 3.40),
		"upper_pickup_local": Vector3(-1.35, 3.72, 3.50),
		"balcony_leap_local": Vector3(0.45, 3.72, 4.50),
		"light_local": Vector3(0.25, 2.60, 0.15),
		"upper_light_local": Vector3(0.25, 5.45, 3.50),
		"light_col": Color(1.0, 0.88, 0.46)
	},
	"seaside_boathouse": {
		"path": "res://assets/models/custom/ghibli_enterable_boathouse.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.425, 0.0),
		"floor_size": Vector3(8.96, 1.55, 8.16),
		# Open archways: Front +Z & Rear -Z (2.60x2.85m); front lookout deck_y=3.65!
		"wall_boxes": [
			{"pos": Vector3(-2.70, 1.85, 3.42), "size": Vector3(2.80, 3.00, 0.36)},       # front_L
			{"pos": Vector3(2.70, 1.85, 3.42), "size": Vector3(2.80, 3.00, 0.36)},        # front_R
			{"pos": Vector3(-2.70, 1.85, -3.42), "size": Vector3(2.80, 3.00, 0.36)},      # rear_L
			{"pos": Vector3(2.70, 1.85, -3.42), "size": Vector3(2.80, 3.00, 0.36)},       # rear_R
			{"pos": Vector3(-3.92, 1.85, 0.0), "size": Vector3(0.36, 3.00, 7.20)},        # left_-X
			{"pos": Vector3(3.92, 1.85, 0.0), "size": Vector3(0.36, 3.00, 7.20)},         # right_+X
			{"pos": Vector3(0.0, 4.685, -0.65), "size": Vector3(7.44, 2.07, 5.40)}        # upper_loft
		],
		"deck_boxes": [
			{"pos": Vector3(0.60, 3.50, 3.50), "size": Vector3(9.90, 0.30, 2.90)},        # front_lookout (deck_y=3.65)
			{"pos": Vector3(4.825, 3.50, 3.035), "size": Vector3(1.45, 0.30, 1.37)},      # top_landing
			{"pos": Vector3(0.0, 3.50, -0.835), "size": Vector3(8.52, 0.30, 5.77)},       # ceiling
			{"pos": Vector3(4.825, -0.425, -3.15), "size": Vector3(1.45, 1.55, 1.00)}     # bot_pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.80), "end": Vector3(0.0, 0.35, 4.05), "width": 2.55},         # front arch ramp
			{"start": Vector3(0.0, 0.0, -4.80), "end": Vector3(0.0, 0.35, -4.05), "width": 2.55},       # rear arch ramp
			{"start": Vector3(4.825, 0.0, -4.35), "end": Vector3(4.825, 0.35, -3.60), "width": 1.45},   # stair foot ramp
			{"start": Vector3(4.825, 0.35, -2.65), "end": Vector3(4.825, 3.65, 2.35), "width": 1.45}    # ext stair (33.4 deg)
		],
		"chest_local": Vector3(0.65, 0.36, 0.0),
		"upper_chest_local": Vector3(-2.25, 3.67, 3.45),
		"upper_pickup_local": Vector3(1.55, 3.67, 3.50),
		"balcony_leap_local": Vector3(-0.35, 3.67, 4.50),
		"light_local": Vector3(0.0, 2.55, 0.0),
		"upper_light_local": Vector3(0.0, 5.35, 3.50),
		"light_col": Color(0.74, 0.94, 1.0)
	},
	# Round 55 Enterable Buildings Phase 4 (#12 Coastal Sapphire Lighthouse & #13 Botanical Glass Conservatory — millimeter-exact #133 Godot Y-up specs from r55-blender-armada!)
	"harbor_lighthouse": {
		"path": "res://assets/models/custom/ghibli_enterable_harbor_lighthouse.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.275, 0.0),
		"floor_size": Vector3(6.64, 1.25, 6.64),
		# Open Front +Z stone arch (2.30x2.80m), 3-flight wrap-around coastal stair <=29.5 deg to +7.40m ocean gallery!
		"wall_boxes": [
			{"pos": Vector3(-1.85, 2.025, 2.80), "size": Vector3(1.40, 3.35, 0.50)},     # front_L
			{"pos": Vector3(1.85, 2.025, 2.80), "size": Vector3(1.40, 3.35, 0.50)},      # front_R
			{"pos": Vector3(-2.80, 2.025, 0.0), "size": Vector3(0.50, 3.35, 5.10)},      # left_-X
			{"pos": Vector3(2.80, 2.025, 0.0), "size": Vector3(0.50, 3.35, 5.10)},       # right_+X
			{"pos": Vector3(0.0, 2.025, -2.80), "size": Vector3(5.10, 3.35, 0.50)},      # rear_-Z
			{"pos": Vector3(0.0, 5.45, 0.0), "size": Vector3(4.64, 3.50, 4.64)},         # upper_shaft
			{"pos": Vector3(0.0, 8.80, 0.0), "size": Vector3(2.92, 2.80, 2.92)}          # lantern_drum
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.585, 0.0), "size": Vector3(5.70, 0.27, 5.70)},        # ground_ceiling
			{"pos": Vector3(3.70, -0.275, 2.825), "size": Vector3(1.30, 1.25, 1.15)},    # stair_foot_pad
			{"pos": Vector3(3.70, 2.52, -3.025), "size": Vector3(1.30, 0.36, 1.35)},     # landing_1_ne
			{"pos": Vector3(-3.00, 5.07, -3.025), "size": Vector3(1.30, 0.36, 1.35)},    # landing_2_nw
			{"pos": Vector3(-3.00, 7.22, 1.85), "size": Vector3(1.36, 0.36, 0.90)},      # stair_top_apron
			{"pos": Vector3(0.0, 7.22, 0.0), "size": Vector3(7.10, 0.36, 7.10)}          # gallery_deck_main (deck_y=7.40)
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.15), "end": Vector3(0.0, 0.35, 3.30), "width": 2.30},         # front_door_step
			{"start": Vector3(3.70, 0.0, 4.10), "end": Vector3(3.70, 0.35, 3.35), "width": 1.30},       # stair_foot_step
			{"start": Vector3(3.70, 0.35, 2.25), "end": Vector3(3.70, 2.70, -2.35), "width": 1.30},     # flight_1_east
			{"start": Vector3(3.05, 2.70, -3.025), "end": Vector3(-2.35, 5.25, -3.025), "width": 1.30}, # flight_2_rear
			{"start": Vector3(-3.00, 5.25, -2.35), "end": Vector3(-3.00, 7.40, 1.45), "width": 1.30}    # flight_3_west
		],
		"chest_local": Vector3(0.0, 0.36, -0.35),
		"upper_chest_local": Vector3(2.45, 7.42, -0.45),
		"upper_pickup_local": Vector3(0.65, 7.42, 2.45),
		"balcony_leap_local": Vector3(-0.25, 7.42, 3.15),
		"light_local": Vector3(0.0, 2.65, 0.0),
		"upper_light_local": Vector3(2.45, 8.95, 2.45),
		"light_col": Color(1.0, 0.88, 0.50)
	},
	"spirit_greenhouse": {
		"path": "res://assets/models/custom/ghibli_enterable_spirit_greenhouse.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.70, 0.90, 7.70),
		# Open Front +Z & Rear -Z wrought-iron glass arches (2.60x2.85m), 2-flight East garden stairs to y=3.75m rooftop deck!
		"wall_boxes": [
			{"pos": Vector3(-2.70, 1.90, 3.42), "size": Vector3(2.80, 3.10, 0.36)},      # front_L
			{"pos": Vector3(2.70, 1.90, 3.42), "size": Vector3(2.80, 3.10, 0.36)},       # front_R
			{"pos": Vector3(-2.70, 1.90, -3.42), "size": Vector3(2.80, 3.10, 0.36)},     # rear_L
			{"pos": Vector3(2.70, 1.90, -3.42), "size": Vector3(2.80, 3.10, 0.36)},      # rear_R
			{"pos": Vector3(-3.92, 1.90, 0.0), "size": Vector3(0.36, 3.10, 7.20)},       # left_-X
			{"pos": Vector3(3.92, 1.90, 0.0), "size": Vector3(0.36, 3.10, 7.20)},        # right_+X
			{"pos": Vector3(0.0, 5.00, -1.485), "size": Vector3(7.76, 2.50, 4.27)}       # upper_skylight_vault
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.60, 2.575), "size": Vector3(8.64, 0.30, 3.85)},       # rooftop_lookout_deck (deck_y=3.75)
			{"pos": Vector3(0.0, 3.60, -1.55), "size": Vector3(8.64, 0.30, 4.40)},       # interior_ceiling
			{"pos": Vector3(4.80, -0.10, -3.675), "size": Vector3(1.40, 0.90, 0.95)},    # stair_foot_pad
			{"pos": Vector3(5.10, 1.885, 0.15), "size": Vector3(1.40, 0.33, 1.10)},      # stair_mid_landing
			{"pos": Vector3(4.80, 3.60, 4.00), "size": Vector3(1.40, 0.30, 1.00)}        # stair_top_landing
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.60), "end": Vector3(0.0, 0.35, 3.80), "width": 2.55},         # front_door_step
			{"start": Vector3(0.0, 0.0, -4.60), "end": Vector3(0.0, 0.35, -3.80), "width": 2.55},       # rear_door_step
			{"start": Vector3(4.80, 0.0, -4.85), "end": Vector3(4.80, 0.35, -4.10), "width": 1.40},     # stair_foot_step
			{"start": Vector3(4.80, 0.35, -3.20), "end": Vector3(5.10, 2.05, -0.40), "width": 1.40},    # garden_stair_1
			{"start": Vector3(5.10, 2.05, 0.70), "end": Vector3(4.80, 3.75, 3.50), "width": 1.40}       # garden_stair_2
		],
		"chest_local": Vector3(0.55, 0.36, 0.0),
		"upper_chest_local": Vector3(-2.15, 3.77, 2.45),
		"upper_pickup_local": Vector3(1.65, 3.77, 2.65),
		"balcony_leap_local": Vector3(-0.25, 3.77, 4.05),
		"light_local": Vector3(0.0, 2.60, 0.0),
		"upper_light_local": Vector3(0.0, 5.55, 2.60),
		"light_col": Color(0.86, 1.0, 0.82)
	},
	# Round 57 Enterable Buildings Phase 5 (#14 Kodama Cedar Treehouse & #15 Oasis Desert Tea Inn — millimeter-exact #166 Godot Y-up specs from r57-blender-world!)
	"kodama_treehouse": {
		"path": "res://assets/models/custom/ghibli_enterable_kodama_treehouse.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.125, 0.0),
		"floor_size": Vector3(7.10, 0.95, 7.00),
		# Open Front +Z cedar arch (2.50x2.85m), wrap-around balcony (deck_y=3.65m), East timber stair (29.6 deg)!
		"wall_boxes": [
			{"pos": Vector3(-2.15, 1.90, 2.825), "size": Vector3(1.80, 3.10, 0.45)},    # front_L
			{"pos": Vector3(2.15, 1.90, 2.825), "size": Vector3(1.80, 3.10, 0.45)},     # front_R
			{"pos": Vector3(-2.825, 1.90, 0.0), "size": Vector3(0.45, 3.10, 6.10)},     # left_-X
			{"pos": Vector3(2.825, 1.90, 0.0), "size": Vector3(0.45, 3.10, 6.10)},      # right_+X
			{"pos": Vector3(0.0, 1.90, -2.825), "size": Vector3(6.10, 3.10, 0.45)},     # rear_-Z
			{"pos": Vector3(0.0, 4.925, 0.0), "size": Vector3(4.44, 2.55, 4.28)}        # upper_loft_cabin
		],
		"deck_boxes": [
			{"pos": Vector3(-0.565, 3.50, 0.05), "size": Vector3(7.37, 0.30, 8.30)},    # balcony_wrap_main (deck_y=3.65)
			{"pos": Vector3(3.75, 3.50, 3.75), "size": Vector3(1.40, 0.30, 0.90)},      # balcony_east_arrival
			{"pos": Vector3(3.775, -0.125, -2.90), "size": Vector3(1.35, 0.95, 0.90)}   # stair_foot_pad
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.25), "end": Vector3(0.0, 0.35, 3.45), "width": 2.50},       # front_door_step
			{"start": Vector3(3.775, 0.0, -4.10), "end": Vector3(3.775, 0.35, -3.30), "width": 1.35}, # stair_foot_step
			{"start": Vector3(3.775, 0.35, -2.45), "end": Vector3(3.775, 3.65, 3.35), "width": 1.35}  # east_timber_stair (29.6 deg)
		],
		"chest_local": Vector3(0.0, 0.36, -0.45),
		"upper_chest_local": Vector3(-2.35, 3.67, 3.15),
		"upper_pickup_local": Vector3(1.15, 3.67, 3.20),
		"balcony_leap_local": Vector3(-0.55, 3.67, 3.85),
		"light_local": Vector3(0.0, 2.55, 0.0),
		"upper_light_local": Vector3(-0.50, 5.35, 3.15),
		"light_col": Color(1.0, 0.88, 0.56)
	},
	"desert_tea_inn": {
		"path": "res://assets/models/custom/ghibli_enterable_desert_tea_inn.glb",
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.10, 0.0),
		"floor_size": Vector3(8.30, 0.90, 7.44),
		# Open Front +Z & Rear -Z horseshoe arches (2.60x2.85m), East sandstone stair (30.3 deg) to deck_y=3.85m terrace!
		"wall_boxes": [
			{"pos": Vector3(-2.625, 1.95, 3.30), "size": Vector3(2.65, 3.20, 0.40)},    # front_L
			{"pos": Vector3(2.625, 1.95, 3.30), "size": Vector3(2.65, 3.20, 0.40)},     # front_R
			{"pos": Vector3(-2.625, 1.95, -3.30), "size": Vector3(2.65, 3.20, 0.40)},   # rear_L
			{"pos": Vector3(2.625, 1.95, -3.30), "size": Vector3(2.65, 3.20, 0.40)},    # rear_R
			{"pos": Vector3(-3.75, 1.95, 0.0), "size": Vector3(0.40, 3.20, 7.00)},      # left_-X
			{"pos": Vector3(3.75, 1.95, 0.0), "size": Vector3(0.40, 3.20, 7.00)}        # right_+X
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.70, 0.0), "size": Vector3(8.30, 0.30, 7.60)},        # rooftop_terrace_main (deck_y=3.85)
			{"pos": Vector3(4.625, -0.10, -3.20), "size": Vector3(1.35, 0.90, 0.90)},   # stair_foot_pad
			{"pos": Vector3(4.625, 3.675, 3.50), "size": Vector3(1.35, 0.35, 0.60)}     # stair_top_landing
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 4.35), "end": Vector3(0.0, 0.35, 3.68), "width": 2.60},       # front_door_step
			{"start": Vector3(0.0, 0.0, -4.35), "end": Vector3(0.0, 0.35, -3.68), "width": 2.60},     # rear_door_step
			{"start": Vector3(4.625, 0.0, -4.30), "end": Vector3(4.625, 0.35, -3.60), "width": 1.35}, # stair_foot_step
			{"start": Vector3(4.625, 0.35, -2.75), "end": Vector3(4.625, 3.85, 3.25), "width": 1.35}  # east_sandstone_stair (30.3 deg)
		],
		"chest_local": Vector3(0.45, 0.36, 0.0),
		"upper_chest_local": Vector3(-1.95, 3.87, -0.95),
		"upper_pickup_local": Vector3(1.65, 3.87, 1.15),
		"balcony_leap_local": Vector3(-0.20, 3.87, 3.25),
		"light_local": Vector3(0.0, 2.60, 0.0),
		"upper_light_local": Vector3(0.0, 5.65, 0.0),
		"light_col": Color(1.0, 0.84, 0.48)
	},
	# Round 62 Enterable Buildings Phase 6 (#16 Sunstone Autumn Clocktower & #17 Koriko Seaside Inn — millimeter-exact #238 Godot Y-up specs from r62-blender-clockwork!)
	"sunstone_clocktower": {
		"path": "res://assets/models/custom/ghibli_enterable_sunstone_clocktower.glb",
		"clearing_radius": 14.0,
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.1, 0.0),
		"floor_size": Vector3(9.6, 0.9, 8.8),
		# Open Front +Z & Rear -Z arches (2.80m W x 3.05m H), East stair (1.55m W, 29.09 deg) to deck_y=4.05m belfry lookout!
		"wall_boxes": [
			{"pos": Vector3(-2.975, 2.125, 3.94), "size": Vector3(3.15, 3.55, 0.42)},    # front_L
			{"pos": Vector3(2.975, 2.125, 3.94), "size": Vector3(3.15, 3.55, 0.42)},     # front_R
			{"pos": Vector3(0.0, 3.65, 3.94), "size": Vector3(2.8, 0.5, 0.42)},          # front_lintel
			{"pos": Vector3(-2.975, 2.125, -3.94), "size": Vector3(3.15, 3.55, 0.42)},   # rear_L
			{"pos": Vector3(2.975, 2.125, -3.94), "size": Vector3(3.15, 3.55, 0.42)},    # rear_R
			{"pos": Vector3(0.0, 3.65, -3.94), "size": Vector3(2.8, 0.5, 0.42)},         # rear_lintel
			{"pos": Vector3(-4.34, 2.125, 0.0), "size": Vector3(0.42, 3.55, 7.46)},      # west_-X
			{"pos": Vector3(4.34, 2.125, 0.0), "size": Vector3(0.42, 3.55, 7.46)},       # east_+X
			{"pos": Vector3(-4.54, 1.635, 4.88), "size": Vector3(0.48, 4.37, 0.48)},     # portico_pier_L
			{"pos": Vector3(4.54, 1.635, 4.88), "size": Vector3(0.48, 4.37, 0.48)},      # portico_pier_R
			{"pos": Vector3(0.0, 7.325, -1.7), "size": Vector3(6.8, 6.55, 4.9)}          # upper_belfry_tower
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.925, 0.4), "size": Vector3(9.6, 0.25, 9.6)},          # balcony_lookout_and_ceil (deck_y=4.05)
			{"pos": Vector3(5.325, -0.1, -3.85), "size": Vector3(1.55, 0.9, 1.0)},       # stair_foot_pad
			{"pos": Vector3(5.325, 3.925, 4.075), "size": Vector3(1.55, 0.25, 1.55)}     # stair_top_landing
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 5.15), "end": Vector3(0.0, 0.35, 4.35), "width": 2.75},       # front_door_step
			{"start": Vector3(0.0, 0.0, -5.15), "end": Vector3(0.0, 0.35, -4.35), "width": 2.75},     # rear_door_step
			{"start": Vector3(5.325, 0.0, -5.1), "end": Vector3(5.325, 0.35, -4.3), "width": 1.55},   # stair_foot_step
			{"start": Vector3(5.325, 0.35, -3.35), "end": Vector3(5.325, 4.05, 3.3), "width": 1.55}   # east_clock_stair (29.09 deg)
		],
		"chest_local": Vector3(-2.35, 0.36, -1.65),
		"upper_chest_local": Vector3(-2.85, 4.07, 2.75),
		"upper_pickup_local": Vector3(2.55, 4.07, 2.85),
		"balcony_leap_local": Vector3(0.0, 4.07, 4.55),
		"light_local": Vector3(0.0, 2.85, 0.0),
		"upper_light_local": Vector3(0.0, 6.2, 2.6),
		"light_col": Color(1.0, 0.85, 0.48)
	},
	"koriko_seaside_inn": {
		"path": "res://assets/models/custom/ghibli_enterable_koriko_seaside_inn.glb",
		"clearing_radius": 14.0,
		"floor_y": 0.35,
		"floor_pos": Vector3(0.0, -0.1, 0.0),
		"floor_size": Vector3(10.2, 0.9, 8.8),
		# Open Front +Z & Rear -Z arches (2.90m W x 3.05m H), East stair (1.55m W, 29.09 deg) to deck_y=4.05m seaside terrace!
		"wall_boxes": [
			{"pos": Vector3(-3.15, 2.125, 3.94), "size": Vector3(3.4, 3.55, 0.42)},      # front_L
			{"pos": Vector3(3.15, 2.125, 3.94), "size": Vector3(3.4, 3.55, 0.42)},       # front_R
			{"pos": Vector3(0.0, 3.65, 3.94), "size": Vector3(2.9, 0.5, 0.42)},          # front_lintel
			{"pos": Vector3(-3.15, 2.125, -3.94), "size": Vector3(3.4, 3.55, 0.42)},     # rear_L
			{"pos": Vector3(3.15, 2.125, -3.94), "size": Vector3(3.4, 3.55, 0.42)},      # rear_R
			{"pos": Vector3(0.0, 3.65, -3.94), "size": Vector3(2.9, 0.5, 0.42)},         # rear_lintel
			{"pos": Vector3(-4.64, 2.125, 0.0), "size": Vector3(0.42, 3.55, 7.46)},      # west_-X
			{"pos": Vector3(4.64, 2.125, 0.0), "size": Vector3(0.42, 3.55, 7.46)},       # east_+X
			{"pos": Vector3(-4.84, 1.635, 4.92), "size": Vector3(0.48, 4.37, 0.48)},     # portico_pier_L
			{"pos": Vector3(4.84, 1.635, 4.92), "size": Vector3(0.48, 4.37, 0.48)},      # portico_pier_R
			{"pos": Vector3(0.0, 6.425, -1.75), "size": Vector3(9.0, 4.75, 4.8)}         # upper_guest_wing
		],
		"deck_boxes": [
			{"pos": Vector3(0.0, 3.925, 0.425), "size": Vector3(10.2, 0.25, 9.65)},      # seaside_terrace_and_ceil (deck_y=4.05)
			{"pos": Vector3(5.625, -0.1, -3.85), "size": Vector3(1.55, 0.9, 1.0)},       # stair_foot_pad
			{"pos": Vector3(5.625, 3.925, 4.075), "size": Vector3(1.55, 0.25, 1.55)}     # stair_top_landing
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 5.15), "end": Vector3(0.0, 0.35, 4.35), "width": 2.85},       # front_door_step
			{"start": Vector3(0.0, 0.0, -5.15), "end": Vector3(0.0, 0.35, -4.35), "width": 2.85},     # rear_door_step
			{"start": Vector3(5.625, 0.0, -5.1), "end": Vector3(5.625, 0.35, -4.3), "width": 1.55},   # stair_foot_step
			{"start": Vector3(5.625, 0.35, -3.35), "end": Vector3(5.625, 4.05, 3.3), "width": 1.55}   # east_coastal_stair (29.09 deg)
		],
		"chest_local": Vector3(-2.55, 0.36, -1.65),
		"upper_chest_local": Vector3(-2.65, 4.07, 2.65),
		"upper_pickup_local": Vector3(2.85, 4.07, 2.75),
		"balcony_leap_local": Vector3(0.0, 4.07, 4.6),
		"light_local": Vector3(0.0, 2.85, 0.0),
		"upper_light_local": Vector3(0.0, 5.9, 2.75),
		"light_col": Color(1.0, 0.88, 0.56)
	},
	# Flagship AAA Grand 2-Story Studio Ghibli Buildings (18.4x15.2m Estates + 15.6x12.6m Townhouse, 2 Ways Up, 5 Firing Windows, Multi-Room Cover!)
	"grand_tavern_2f": {
		"path": "res://assets/models/custom/ghibli_grand_tavern_2f.glb",
		"is_grand_2f": true,
		"clearing_radius": 17.5,
		"floor_y": 0.35,
		"floor2_y": 4.55,
		"floor_pos": Vector3(0.0, -0.375, -0.0),
		"floor_size": Vector3(19.16, 1.45, 15.96),
		"wall_boxes": [
			{"pos": Vector3(-5.425, 2.3, 7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_front_L
			{"pos": Vector3(5.425, 2.3, 7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_front_R
			{"pos": Vector3(0.0, 3.925, 7.37), "size": Vector3(3.3, 0.65, 0.46)}, # f1_front_lintel
			{"pos": Vector3(-5.425, 2.3, -7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_rear_L
			{"pos": Vector3(5.425, 2.3, -7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_rear_R
			{"pos": Vector3(0.0, 3.925, -7.37), "size": Vector3(3.3, 0.65, 0.46)}, # f1_rear_lintel
			{"pos": Vector3(-8.97, 2.3, -0.0), "size": Vector3(0.46, 3.9, 14.28)}, # f1_west
			{"pos": Vector3(8.97, 2.3, -0.0), "size": Vector3(0.46, 3.9, 14.28)}, # f1_east
			{"pos": Vector3(11.0, 2.125, 10.92), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-10_9
			{"pos": Vector3(11.0, 2.125, 7.45), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-7_4
			{"pos": Vector3(11.0, 2.125, 1.12), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-1_1
			{"pos": Vector3(-7.32, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-7_3
			{"pos": Vector3(-2.55, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-2_5
			{"pos": Vector3(2.55, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+2_5
			{"pos": Vector3(7.32, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+7_3
			{"pos": Vector3(-6.35, 5.01, -0.875), "size": Vector3(0.18, 0.92, 9.03)}, # f2_stairwell_guard_long
			{"pos": Vector3(-7.5, 5.01, -5.3), "size": Vector3(2.48, 0.92, 0.18)}, # f2_stairwell_guard_rear
			{"pos": Vector3(11.07, 4.94, 6.05), "size": Vector3(0.24, 0.78, 10.3)}, # east_terrace_rail_outer
			{"pos": Vector3(-3.6, 6.6, -0.73), "size": Vector3(4.0, 4.1, 0.36)}, # f2_partition_L
			{"pos": Vector3(5.47, 6.6, -0.73), "size": Vector3(6.54, 4.1, 0.36)}, # f2_partition_R
			{"pos": Vector3(0.3, 8.2, -0.73), "size": Vector3(3.8, 0.9, 0.36)}, # f2_partition_lintel
			{"pos": Vector3(4.2, 5.08, 2.725), "size": Vector3(2.0, 1.06, 0.95)}, # f2_tactical_cover_front
			{"pos": Vector3(-1.275, 5.09, -3.6), "size": Vector3(1.85, 1.08, 0.9)}, # f2_tactical_cover_rear
			{"pos": Vector3(-7.85, 6.6, 7.37), "size": Vector3(2.7, 4.1, 0.46)}, # f2_front_pier_LL
			{"pos": Vector3(-5.2, 5.04, 7.37), "size": Vector3(2.6, 0.98, 0.46)}, # f2_front_sill_L
			{"pos": Vector3(-5.2, 8.115, 7.37), "size": Vector3(2.6, 1.07, 0.46)}, # f2_front_head_L
			{"pos": Vector3(-2.75, 6.6, 7.37), "size": Vector3(2.3, 4.1, 0.46)}, # f2_front_pier_ML
			{"pos": Vector3(0.0, 8.175, 7.37), "size": Vector3(3.2, 0.95, 0.46)}, # f2_front_arch_head
			{"pos": Vector3(2.75, 6.6, 7.37), "size": Vector3(2.3, 4.1, 0.46)}, # f2_front_pier_MR
			{"pos": Vector3(5.2, 5.04, 7.37), "size": Vector3(2.6, 0.98, 0.46)}, # f2_front_sill_R
			{"pos": Vector3(5.2, 8.115, 7.37), "size": Vector3(2.6, 1.07, 0.46)}, # f2_front_head_R
			{"pos": Vector3(7.85, 6.6, 7.37), "size": Vector3(2.7, 4.1, 0.46)}, # f2_front_pier_RR
			{"pos": Vector3(8.97, 6.6, 5.47), "size": Vector3(0.46, 4.1, 3.34)}, # f2_east_pier_FF
			{"pos": Vector3(8.97, 8.125, 2.5), "size": Vector3(0.46, 1.05, 2.6)}, # f2_east_door_head
			{"pos": Vector3(8.97, 6.6, -0.1), "size": Vector3(0.46, 4.1, 2.6)}, # f2_east_pier_MID
			{"pos": Vector3(8.97, 5.04, -2.6), "size": Vector3(0.46, 0.98, 2.4)}, # f2_east_sill
			{"pos": Vector3(8.97, 8.115, -2.6), "size": Vector3(0.46, 1.07, 2.4)}, # f2_east_head
			{"pos": Vector3(8.97, 6.6, -5.47), "size": Vector3(0.46, 4.1, 3.34)}, # f2_east_pier_BB
			{"pos": Vector3(-6.4, 6.6, -7.37), "size": Vector3(5.6, 4.1, 0.46)}, # f2_rear_pier_LL
			{"pos": Vector3(-2.4, 5.04, -7.37), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_L
			{"pos": Vector3(-2.4, 8.115, -7.37), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_L
			{"pos": Vector3(0.2, 6.6, -7.37), "size": Vector3(2.8, 4.1, 0.46)}, # f2_rear_pier_MID
			{"pos": Vector3(2.8, 5.04, -7.37), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_R
			{"pos": Vector3(2.8, 8.115, -7.37), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_R
			{"pos": Vector3(6.6, 6.6, -7.37), "size": Vector3(5.2, 4.1, 0.46)}, # f2_rear_pier_RR
			{"pos": Vector3(-8.97, 6.6, -0.0), "size": Vector3(0.46, 4.1, 14.28)}, # f2_west_wall
			{"pos": Vector3(1.795, 4.94, 11.08), "size": Vector3(18.79, 0.78, 0.24)}, # balc_rail_front
			{"pos": Vector3(-7.48, 4.94, 9.4), "size": Vector3(0.24, 0.78, 3.6)}, # balc_rail_left
			{"pos": Vector3(-9.725, 2.25, -3.65), "size": Vector3(1.05, 4.5, 1.8)}, # exterior_chimney
			{"pos": Vector3(5.15, 0.895, -0.0), "size": Vector3(1.26, 1.09, 4.9)} # f1_tavern_bar_cover
		],
		"deck_boxes": [
			{"pos": Vector3(1.385, 4.4, -0.0), "size": Vector3(15.63, 0.3, 15.2)}, # f2_main_hall_slab
			{"pos": Vector3(-7.815, 4.4, 5.65), "size": Vector3(2.77, 0.3, 3.9)}, # f2_stair_arrival_slab
			{"pos": Vector3(-7.815, 4.4, -6.425), "size": Vector3(2.77, 0.3, 2.35)}, # f2_rear_left_slab
			{"pos": Vector3(0.0, 4.4, 9.4), "size": Vector3(15.2, 0.3, 3.6)}, # f2_front_sniper_balcony
			{"pos": Vector3(9.395, 4.4, 9.4), "size": Vector3(3.59, 0.3, 3.6)}, # f2_east_side_terrace
			{"pos": Vector3(10.195, 4.4, 4.25), "size": Vector3(1.99, 0.3, 6.7)}, # f2_east_stair_landing
			{"pos": Vector3(10.215, -0.375, -7.075), "size": Vector3(2.19, 1.45, 1.25)}, # ext_east_stair_pad
			{"pos": Vector3(0.0, 8.925, -0.0), "size": Vector3(18.4, 0.45, 15.2)} # f2_roof_ceiling_cap
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 9.02), "end": Vector3(0.0, 0.35, 7.92), "width": 3.2, "name": "front_door_step"},
			{"start": Vector3(0.0, 0.0, -9.02), "end": Vector3(0.0, 0.35, -7.92), "width": 3.2, "name": "rear_door_step"},
			{"start": Vector3(-7.615, 0.35, -5.1), "end": Vector3(-7.615, 4.55, 3.7), "width": 2.25, "name": "interior_2f_staircase"},
			{"start": Vector3(10.215, 0.0, -7.8), "end": Vector3(10.215, 0.35, -6.65), "width": 1.95, "name": "exterior_east_stair_approach"},
			{"start": Vector3(10.215, 0.35, -6.55), "end": Vector3(10.215, 4.55, 0.9), "width": 1.95, "name": "exterior_east_2f_staircase"}
		],
		"chest_local": Vector3(1.1, 0.36, -0.25),
		"upper_chest_local": Vector3(3.4, 4.57, -3.6),
		"upper_pickup_local": Vector3(0.0, 4.57, 9.4),
		"upper_pickup_bonus_local": Vector3(-1.4, 4.57, 1.6),
		"balcony_leap_local": Vector3(0.0, 4.57, 10.55),
		"light_local": Vector3(0.6, 3.35, -0.0),
		"upper_light_local": Vector3(0.85, 7.5, 0.5),
		"light_col": Color(1.0, 0.86, 0.5)
	},
	"grand_alpine_lodge_2f": {
		"path": "res://assets/models/custom/ghibli_grand_alpine_lodge_2f.glb",
		"is_grand_2f": true,
		"clearing_radius": 17.5,
		"floor_y": 0.35,
		"floor2_y": 4.55,
		"floor_pos": Vector3(0.0, -0.375, -0.0),
		"floor_size": Vector3(18.76, 1.45, 15.56),
		"wall_boxes": [
			{"pos": Vector3(-5.325, 2.3, 7.17), "size": Vector3(7.35, 3.9, 0.46)}, # f1_front_L
			{"pos": Vector3(5.325, 2.3, 7.17), "size": Vector3(7.35, 3.9, 0.46)}, # f1_front_R
			{"pos": Vector3(0.0, 3.925, 7.17), "size": Vector3(3.3, 0.65, 0.46)}, # f1_front_lintel
			{"pos": Vector3(-5.325, 2.3, -7.17), "size": Vector3(7.35, 3.9, 0.46)}, # f1_rear_L
			{"pos": Vector3(5.325, 2.3, -7.17), "size": Vector3(7.35, 3.9, 0.46)}, # f1_rear_R
			{"pos": Vector3(0.0, 3.925, -7.17), "size": Vector3(3.3, 0.65, 0.46)}, # f1_rear_lintel
			{"pos": Vector3(-8.77, 2.3, -0.0), "size": Vector3(0.46, 3.9, 13.88)}, # f1_west
			{"pos": Vector3(8.77, 2.3, -0.0), "size": Vector3(0.46, 3.9, 13.88)}, # f1_east
			{"pos": Vector3(10.8, 2.125, 10.72), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-10_7
			{"pos": Vector3(10.8, 2.125, 7.25), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-7_2
			{"pos": Vector3(10.8, 2.125, 1.12), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-1_1
			{"pos": Vector3(-7.12, 2.125, 10.72), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-7_1
			{"pos": Vector3(-2.55, 2.125, 10.72), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-2_5
			{"pos": Vector3(2.55, 2.125, 10.72), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+2_5
			{"pos": Vector3(7.12, 2.125, 10.72), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+7_1
			{"pos": Vector3(-6.15, 5.01, -0.775), "size": Vector3(0.18, 0.92, 8.83)}, # f2_stairwell_guard_long
			{"pos": Vector3(-7.3, 5.01, -5.1), "size": Vector3(2.48, 0.92, 0.18)}, # f2_stairwell_guard_rear
			{"pos": Vector3(10.87, 4.94, 5.95), "size": Vector3(0.24, 0.78, 10.1)}, # east_terrace_rail_outer
			{"pos": Vector3(-3.5, 6.6, -0.73), "size": Vector3(3.8, 4.1, 0.36)}, # f2_partition_L
			{"pos": Vector3(5.37, 6.6, -0.73), "size": Vector3(6.34, 4.1, 0.36)}, # f2_partition_R
			{"pos": Vector3(0.3, 8.2, -0.73), "size": Vector3(3.8, 0.9, 0.36)}, # f2_partition_lintel
			{"pos": Vector3(4.2, 5.08, 2.725), "size": Vector3(2.0, 1.06, 0.95)}, # f2_tactical_cover_front
			{"pos": Vector3(-1.275, 5.09, -3.6), "size": Vector3(1.85, 1.08, 0.9)}, # f2_tactical_cover_rear
			{"pos": Vector3(-7.65, 6.6, 7.17), "size": Vector3(2.7, 4.1, 0.46)}, # f2_front_pier_LL
			{"pos": Vector3(-5.0, 5.04, 7.17), "size": Vector3(2.6, 0.98, 0.46)}, # f2_front_sill_L
			{"pos": Vector3(-5.0, 8.115, 7.17), "size": Vector3(2.6, 1.07, 0.46)}, # f2_front_head_L
			{"pos": Vector3(-2.65, 6.6, 7.17), "size": Vector3(2.1, 4.1, 0.46)}, # f2_front_pier_ML
			{"pos": Vector3(0.0, 8.175, 7.17), "size": Vector3(3.2, 0.95, 0.46)}, # f2_front_arch_head
			{"pos": Vector3(2.65, 6.6, 7.17), "size": Vector3(2.1, 4.1, 0.46)}, # f2_front_pier_MR
			{"pos": Vector3(5.0, 5.04, 7.17), "size": Vector3(2.6, 0.98, 0.46)}, # f2_front_sill_R
			{"pos": Vector3(5.0, 8.115, 7.17), "size": Vector3(2.6, 1.07, 0.46)}, # f2_front_head_R
			{"pos": Vector3(7.65, 6.6, 7.17), "size": Vector3(2.7, 4.1, 0.46)}, # f2_front_pier_RR
			{"pos": Vector3(8.77, 6.6, 5.37), "size": Vector3(0.46, 4.1, 3.14)}, # f2_east_pier_FF
			{"pos": Vector3(8.77, 8.125, 2.5), "size": Vector3(0.46, 1.05, 2.6)}, # f2_east_door_head
			{"pos": Vector3(8.77, 6.6, -0.1), "size": Vector3(0.46, 4.1, 2.6)}, # f2_east_pier_MID
			{"pos": Vector3(8.77, 5.04, -2.6), "size": Vector3(0.46, 0.98, 2.4)}, # f2_east_sill
			{"pos": Vector3(8.77, 8.115, -2.6), "size": Vector3(0.46, 1.07, 2.4)}, # f2_east_head
			{"pos": Vector3(8.77, 6.6, -5.37), "size": Vector3(0.46, 4.1, 3.14)}, # f2_east_pier_BB
			{"pos": Vector3(-6.3, 6.6, -7.17), "size": Vector3(5.4, 4.1, 0.46)}, # f2_rear_pier_LL
			{"pos": Vector3(-2.4, 5.04, -7.17), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_L
			{"pos": Vector3(-2.4, 8.115, -7.17), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_L
			{"pos": Vector3(0.2, 6.6, -7.17), "size": Vector3(2.8, 4.1, 0.46)}, # f2_rear_pier_MID
			{"pos": Vector3(2.8, 5.04, -7.17), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_R
			{"pos": Vector3(2.8, 8.115, -7.17), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_R
			{"pos": Vector3(6.5, 6.6, -7.17), "size": Vector3(5.0, 4.1, 0.46)}, # f2_rear_pier_RR
			{"pos": Vector3(-8.77, 6.6, -0.0), "size": Vector3(0.46, 4.1, 13.88)}, # f2_west_wall
			{"pos": Vector3(1.795, 4.94, 10.88), "size": Vector3(18.39, 0.78, 0.24)}, # balc_rail_front
			{"pos": Vector3(-7.28, 4.94, 9.2), "size": Vector3(0.24, 0.78, 3.6)}, # balc_rail_left
			{"pos": Vector3(-9.51, 2.25, -3.55), "size": Vector3(1.02, 4.5, 1.8)}, # exterior_alpine_chimney
			{"pos": Vector3(5.025, 0.855, -0.0), "size": Vector3(1.35, 1.01, 4.2)} # f1_alpine_wartable_cover
		],
		"deck_boxes": [
			{"pos": Vector3(1.385, 4.4, -0.0), "size": Vector3(15.23, 0.3, 14.8)}, # f2_main_hall_slab
			{"pos": Vector3(-7.615, 4.4, 5.55), "size": Vector3(2.77, 0.3, 3.7)}, # f2_stair_arrival_slab
			{"pos": Vector3(-7.615, 4.4, -6.225), "size": Vector3(2.77, 0.3, 2.35)}, # f2_rear_left_slab
			{"pos": Vector3(0.0, 4.4, 9.2), "size": Vector3(14.8, 0.3, 3.6)}, # f2_front_sniper_balcony
			{"pos": Vector3(9.195, 4.4, 9.2), "size": Vector3(3.59, 0.3, 3.6)}, # f2_east_side_terrace
			{"pos": Vector3(9.995, 4.4, 4.15), "size": Vector3(1.99, 0.3, 6.5)}, # f2_east_stair_landing
			{"pos": Vector3(10.015, -0.375, -7.075), "size": Vector3(2.19, 1.45, 1.25)}, # ext_east_stair_pad
			{"pos": Vector3(0.0, 8.925, -0.0), "size": Vector3(18.0, 0.45, 14.8)} # f2_roof_ceiling_cap
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 8.82), "end": Vector3(0.0, 0.35, 7.72), "width": 3.2, "name": "front_door_step"},
			{"start": Vector3(0.0, 0.0, -8.82), "end": Vector3(0.0, 0.35, -7.72), "width": 3.2, "name": "rear_door_step"},
			{"start": Vector3(-7.415, 0.35, -4.9), "end": Vector3(-7.415, 4.55, 3.7), "width": 2.25, "name": "interior_2f_staircase"},
			{"start": Vector3(10.015, 0.0, -7.8), "end": Vector3(10.015, 0.35, -6.65), "width": 1.95, "name": "exterior_east_stair_approach"},
			{"start": Vector3(10.015, 0.35, -6.55), "end": Vector3(10.015, 4.55, 0.9), "width": 1.95, "name": "exterior_east_2f_staircase"}
		],
		"chest_local": Vector3(1.1, 0.36, -0.25),
		"upper_chest_local": Vector3(3.2, 4.57, -3.5),
		"upper_pickup_local": Vector3(0.0, 4.57, 9.2),
		"upper_pickup_bonus_local": Vector3(-1.4, 4.57, 1.6),
		"balcony_leap_local": Vector3(0.0, 4.57, 10.35),
		"light_local": Vector3(0.55, 3.35, -0.0),
		"upper_light_local": Vector3(0.8, 7.5, 0.5),
		"light_col": Color(1.0, 0.84, 0.46)
	},
	"grand_bazaar_villa_2f": {
		"path": "res://assets/models/custom/ghibli_grand_bazaar_villa_2f.glb",
		"is_grand_2f": true,
		"clearing_radius": 17.5,
		"floor_y": 0.35,
		"floor2_y": 4.55,
		"floor_pos": Vector3(0.0, -0.375, -0.0),
		"floor_size": Vector3(19.16, 1.45, 15.96),
		"wall_boxes": [
			{"pos": Vector3(-5.425, 2.3, 7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_front_L
			{"pos": Vector3(5.425, 2.3, 7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_front_R
			{"pos": Vector3(0.0, 3.925, 7.37), "size": Vector3(3.3, 0.65, 0.46)}, # f1_front_lintel
			{"pos": Vector3(-5.425, 2.3, -7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_rear_L
			{"pos": Vector3(5.425, 2.3, -7.37), "size": Vector3(7.55, 3.9, 0.46)}, # f1_rear_R
			{"pos": Vector3(0.0, 3.925, -7.37), "size": Vector3(3.3, 0.65, 0.46)}, # f1_rear_lintel
			{"pos": Vector3(-8.97, 2.3, -0.0), "size": Vector3(0.46, 3.9, 14.28)}, # f1_west
			{"pos": Vector3(8.97, 2.3, -0.0), "size": Vector3(0.46, 3.9, 14.28)}, # f1_east
			{"pos": Vector3(11.0, 2.125, 10.92), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-10_9
			{"pos": Vector3(11.0, 2.125, 7.45), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-7_4
			{"pos": Vector3(11.0, 2.125, 1.12), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-1_1
			{"pos": Vector3(-7.32, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-7_3
			{"pos": Vector3(-2.55, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-2_5
			{"pos": Vector3(2.55, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+2_5
			{"pos": Vector3(7.32, 2.125, 10.92), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+7_3
			{"pos": Vector3(-6.35, 5.01, -0.875), "size": Vector3(0.18, 0.92, 9.03)}, # f2_stairwell_guard_long
			{"pos": Vector3(-7.5, 5.01, -5.3), "size": Vector3(2.48, 0.92, 0.18)}, # f2_stairwell_guard_rear
			{"pos": Vector3(11.07, 4.94, 6.05), "size": Vector3(0.24, 0.78, 10.3)}, # east_terrace_rail_outer
			{"pos": Vector3(-3.6, 6.6, -0.73), "size": Vector3(4.0, 4.1, 0.36)}, # f2_partition_L
			{"pos": Vector3(5.47, 6.6, -0.73), "size": Vector3(6.54, 4.1, 0.36)}, # f2_partition_R
			{"pos": Vector3(0.3, 8.2, -0.73), "size": Vector3(3.8, 0.9, 0.36)}, # f2_partition_lintel
			{"pos": Vector3(4.2, 5.08, 2.725), "size": Vector3(2.0, 1.06, 0.95)}, # f2_tactical_cover_front
			{"pos": Vector3(-1.275, 5.09, -3.6), "size": Vector3(1.85, 1.08, 0.9)}, # f2_tactical_cover_rear
			{"pos": Vector3(-7.85, 6.6, 7.37), "size": Vector3(2.7, 4.1, 0.46)}, # f2_front_pier_LL
			{"pos": Vector3(-5.2, 5.04, 7.37), "size": Vector3(2.6, 0.98, 0.46)}, # f2_front_sill_L
			{"pos": Vector3(-5.2, 8.115, 7.37), "size": Vector3(2.6, 1.07, 0.46)}, # f2_front_head_L
			{"pos": Vector3(-2.75, 6.6, 7.37), "size": Vector3(2.3, 4.1, 0.46)}, # f2_front_pier_ML
			{"pos": Vector3(0.0, 8.175, 7.37), "size": Vector3(3.2, 0.95, 0.46)}, # f2_front_arch_head
			{"pos": Vector3(2.75, 6.6, 7.37), "size": Vector3(2.3, 4.1, 0.46)}, # f2_front_pier_MR
			{"pos": Vector3(5.2, 5.04, 7.37), "size": Vector3(2.6, 0.98, 0.46)}, # f2_front_sill_R
			{"pos": Vector3(5.2, 8.115, 7.37), "size": Vector3(2.6, 1.07, 0.46)}, # f2_front_head_R
			{"pos": Vector3(7.85, 6.6, 7.37), "size": Vector3(2.7, 4.1, 0.46)}, # f2_front_pier_RR
			{"pos": Vector3(8.97, 6.6, 5.47), "size": Vector3(0.46, 4.1, 3.34)}, # f2_east_pier_FF
			{"pos": Vector3(8.97, 8.125, 2.5), "size": Vector3(0.46, 1.05, 2.6)}, # f2_east_door_head
			{"pos": Vector3(8.97, 6.6, -0.1), "size": Vector3(0.46, 4.1, 2.6)}, # f2_east_pier_MID
			{"pos": Vector3(8.97, 5.04, -2.6), "size": Vector3(0.46, 0.98, 2.4)}, # f2_east_sill
			{"pos": Vector3(8.97, 8.115, -2.6), "size": Vector3(0.46, 1.07, 2.4)}, # f2_east_head
			{"pos": Vector3(8.97, 6.6, -5.47), "size": Vector3(0.46, 4.1, 3.34)}, # f2_east_pier_BB
			{"pos": Vector3(-6.4, 6.6, -7.37), "size": Vector3(5.6, 4.1, 0.46)}, # f2_rear_pier_LL
			{"pos": Vector3(-2.4, 5.04, -7.37), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_L
			{"pos": Vector3(-2.4, 8.115, -7.37), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_L
			{"pos": Vector3(0.2, 6.6, -7.37), "size": Vector3(2.8, 4.1, 0.46)}, # f2_rear_pier_MID
			{"pos": Vector3(2.8, 5.04, -7.37), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_R
			{"pos": Vector3(2.8, 8.115, -7.37), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_R
			{"pos": Vector3(6.6, 6.6, -7.37), "size": Vector3(5.2, 4.1, 0.46)}, # f2_rear_pier_RR
			{"pos": Vector3(-8.97, 6.6, -0.0), "size": Vector3(0.46, 4.1, 14.28)}, # f2_west_wall
			{"pos": Vector3(1.795, 4.94, 11.08), "size": Vector3(18.79, 0.78, 0.24)}, # balc_rail_front
			{"pos": Vector3(-7.48, 4.94, 9.4), "size": Vector3(0.24, 0.78, 3.6)}, # balc_rail_left
			{"pos": Vector3(5.15, 0.875, -0.0), "size": Vector3(1.2, 1.05, 4.8)} # f1_bazaar_counter_cover
		],
		"deck_boxes": [
			{"pos": Vector3(1.385, 4.4, -0.0), "size": Vector3(15.63, 0.3, 15.2)}, # f2_main_hall_slab
			{"pos": Vector3(-7.815, 4.4, 5.65), "size": Vector3(2.77, 0.3, 3.9)}, # f2_stair_arrival_slab
			{"pos": Vector3(-7.815, 4.4, -6.425), "size": Vector3(2.77, 0.3, 2.35)}, # f2_rear_left_slab
			{"pos": Vector3(0.0, 4.4, 9.4), "size": Vector3(15.2, 0.3, 3.6)}, # f2_front_sniper_balcony
			{"pos": Vector3(9.395, 4.4, 9.4), "size": Vector3(3.59, 0.3, 3.6)}, # f2_east_side_terrace
			{"pos": Vector3(10.195, 4.4, 4.25), "size": Vector3(1.99, 0.3, 6.7)}, # f2_east_stair_landing
			{"pos": Vector3(10.215, -0.375, -7.075), "size": Vector3(2.19, 1.45, 1.25)}, # ext_east_stair_pad
			{"pos": Vector3(0.0, 8.925, -0.0), "size": Vector3(18.4, 0.45, 15.2)} # f2_roof_ceiling_cap
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 9.02), "end": Vector3(0.0, 0.35, 7.92), "width": 3.2, "name": "front_door_step"},
			{"start": Vector3(0.0, 0.0, -9.02), "end": Vector3(0.0, 0.35, -7.92), "width": 3.2, "name": "rear_door_step"},
			{"start": Vector3(-7.615, 0.35, -5.1), "end": Vector3(-7.615, 4.55, 3.7), "width": 2.25, "name": "interior_2f_staircase"},
			{"start": Vector3(10.215, 0.0, -7.8), "end": Vector3(10.215, 0.35, -6.65), "width": 1.95, "name": "exterior_east_stair_approach"},
			{"start": Vector3(10.215, 0.35, -6.55), "end": Vector3(10.215, 4.55, 0.9), "width": 1.95, "name": "exterior_east_2f_staircase"}
		],
		"chest_local": Vector3(1.1, 0.36, -0.25),
		"upper_chest_local": Vector3(3.4, 4.57, -3.6),
		"upper_pickup_local": Vector3(0.0, 4.57, 9.4),
		"upper_pickup_bonus_local": Vector3(-1.4, 4.57, 1.6),
		"balcony_leap_local": Vector3(0.0, 4.57, 10.55),
		"light_local": Vector3(0.6, 3.35, -0.0),
		"upper_light_local": Vector3(0.85, 7.5, 0.5),
		"light_col": Color(1.0, 0.85, 0.48)
	},
	"aaa_townhouse_2f": {
		"path": "res://assets/models/custom/ghibli_aaa_townhouse_2f.glb",
		"is_grand_2f": true,
		"clearing_radius": 14.5,
		"floor_y": 0.35,
		"floor2_y": 4.55,
		"floor_pos": Vector3(0.0, -0.375, -0.0),
		"floor_size": Vector3(16.36, 1.45, 13.36),
		"wall_boxes": [
			{"pos": Vector3(-4.725, 2.3, 6.07), "size": Vector3(6.15, 3.9, 0.46)}, # f1_front_L
			{"pos": Vector3(4.725, 2.3, 6.07), "size": Vector3(6.15, 3.9, 0.46)}, # f1_front_R
			{"pos": Vector3(0.0, 3.925, 6.07), "size": Vector3(3.3, 0.65, 0.46)}, # f1_front_lintel
			{"pos": Vector3(-4.725, 2.3, -6.07), "size": Vector3(6.15, 3.9, 0.46)}, # f1_rear_L
			{"pos": Vector3(4.725, 2.3, -6.07), "size": Vector3(6.15, 3.9, 0.46)}, # f1_rear_R
			{"pos": Vector3(0.0, 3.925, -6.07), "size": Vector3(3.3, 0.65, 0.46)}, # f1_rear_lintel
			{"pos": Vector3(-7.57, 2.3, -0.0), "size": Vector3(0.46, 3.9, 11.68)}, # f1_west
			{"pos": Vector3(7.57, 2.3, -0.0), "size": Vector3(0.46, 3.9, 11.68)}, # f1_east
			{"pos": Vector3(9.6, 2.125, 9.22), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-9_2
			{"pos": Vector3(9.6, 2.125, 6.15), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-6_1
			{"pos": Vector3(9.6, 2.125, 1.12), "size": Vector3(0.38, 4.25, 0.4)}, # east_terrace_col_-1_1
			{"pos": Vector3(-5.92, 2.125, 9.22), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-5_9
			{"pos": Vector3(-2.55, 2.125, 9.22), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_-2_5
			{"pos": Vector3(2.55, 2.125, 9.22), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+2_5
			{"pos": Vector3(5.92, 2.125, 9.22), "size": Vector3(0.44, 4.25, 0.44)}, # portico_col_+5_9
			{"pos": Vector3(-5.05, 5.01, -0.575), "size": Vector3(0.18, 0.92, 8.23)}, # f2_stairwell_guard_long
			{"pos": Vector3(-6.15, 5.01, -4.6), "size": Vector3(2.38, 0.92, 0.18)}, # f2_stairwell_guard_rear
			{"pos": Vector3(9.67, 4.94, 5.2), "size": Vector3(0.24, 0.78, 8.6)}, # east_terrace_rail_outer
			{"pos": Vector3(-2.95, 6.6, -0.73), "size": Vector3(2.7, 4.1, 0.36)}, # f2_partition_L
			{"pos": Vector3(4.77, 6.6, -0.73), "size": Vector3(5.14, 4.1, 0.36)}, # f2_partition_R
			{"pos": Vector3(0.3, 8.2, -0.73), "size": Vector3(3.8, 0.9, 0.36)}, # f2_partition_lintel
			{"pos": Vector3(4.2, 5.08, 2.725), "size": Vector3(2.0, 1.06, 0.95)}, # f2_tactical_cover_front
			{"pos": Vector3(-1.275, 5.09, -3.6), "size": Vector3(1.85, 1.08, 0.9)}, # f2_tactical_cover_rear
			{"pos": Vector3(-6.6, 6.6, 6.07), "size": Vector3(2.4, 4.1, 0.46)}, # f2_front_pier_LL
			{"pos": Vector3(-4.2, 5.04, 6.07), "size": Vector3(2.4, 0.98, 0.46)}, # f2_front_sill_L
			{"pos": Vector3(-4.2, 8.115, 6.07), "size": Vector3(2.4, 1.07, 0.46)}, # f2_front_head_L
			{"pos": Vector3(-2.3, 6.6, 6.07), "size": Vector3(1.4, 4.1, 0.46)}, # f2_front_pier_ML
			{"pos": Vector3(0.0, 8.175, 6.07), "size": Vector3(3.2, 0.95, 0.46)}, # f2_front_arch_head
			{"pos": Vector3(2.3, 6.6, 6.07), "size": Vector3(1.4, 4.1, 0.46)}, # f2_front_pier_MR
			{"pos": Vector3(4.2, 5.04, 6.07), "size": Vector3(2.4, 0.98, 0.46)}, # f2_front_sill_R
			{"pos": Vector3(4.2, 8.115, 6.07), "size": Vector3(2.4, 1.07, 0.46)}, # f2_front_head_R
			{"pos": Vector3(6.6, 6.6, 6.07), "size": Vector3(2.4, 4.1, 0.46)}, # f2_front_pier_RR
			{"pos": Vector3(7.57, 6.6, 4.82), "size": Vector3(0.46, 4.1, 2.04)}, # f2_east_pier_FF
			{"pos": Vector3(7.57, 8.125, 2.5), "size": Vector3(0.46, 1.05, 2.6)}, # f2_east_door_head
			{"pos": Vector3(7.57, 6.6, -0.1), "size": Vector3(0.46, 4.1, 2.6)}, # f2_east_pier_MID
			{"pos": Vector3(7.57, 5.04, -2.6), "size": Vector3(0.46, 0.98, 2.4)}, # f2_east_sill
			{"pos": Vector3(7.57, 8.115, -2.6), "size": Vector3(0.46, 1.07, 2.4)}, # f2_east_head
			{"pos": Vector3(7.57, 6.6, -4.82), "size": Vector3(0.46, 4.1, 2.04)}, # f2_east_pier_BB
			{"pos": Vector3(-5.7, 6.6, -6.07), "size": Vector3(4.2, 4.1, 0.46)}, # f2_rear_pier_LL
			{"pos": Vector3(-2.4, 5.04, -6.07), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_L
			{"pos": Vector3(-2.4, 8.115, -6.07), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_L
			{"pos": Vector3(0.2, 6.6, -6.07), "size": Vector3(2.8, 4.1, 0.46)}, # f2_rear_pier_MID
			{"pos": Vector3(2.8, 5.04, -6.07), "size": Vector3(2.4, 0.98, 0.46)}, # f2_rear_sill_R
			{"pos": Vector3(2.8, 8.115, -6.07), "size": Vector3(2.4, 1.07, 0.46)}, # f2_rear_head_R
			{"pos": Vector3(5.9, 6.6, -6.07), "size": Vector3(3.8, 4.1, 0.46)}, # f2_rear_pier_RR
			{"pos": Vector3(-7.57, 6.6, -0.0), "size": Vector3(0.46, 4.1, 11.68)}, # f2_west_wall
			{"pos": Vector3(1.795, 4.94, 9.38), "size": Vector3(15.99, 0.78, 0.24)}, # balc_rail_front
			{"pos": Vector3(-6.08, 4.94, 7.9), "size": Vector3(0.24, 0.78, 3.2)}, # balc_rail_left
			{"pos": Vector3(4.35, 0.865, -0.0), "size": Vector3(1.26, 1.03, 4.0)} # f1_townhouse_counter_cover
		],
		"deck_boxes": [
			{"pos": Vector3(1.335, 4.4, -0.0), "size": Vector3(12.93, 0.3, 12.6)}, # f2_main_hall_slab
			{"pos": Vector3(-6.465, 4.4, 4.95), "size": Vector3(2.67, 0.3, 2.7)}, # f2_stair_arrival_slab
			{"pos": Vector3(-6.465, 4.4, -5.425), "size": Vector3(2.67, 0.3, 1.75)}, # f2_rear_left_slab
			{"pos": Vector3(0.0, 4.4, 7.9), "size": Vector3(12.4, 0.3, 3.2)}, # f2_front_sniper_balcony
			{"pos": Vector3(7.995, 4.4, 7.9), "size": Vector3(3.59, 0.3, 3.2)}, # f2_east_side_terrace
			{"pos": Vector3(8.795, 4.4, 3.6), "size": Vector3(1.99, 0.3, 5.4)}, # f2_east_stair_landing
			{"pos": Vector3(8.815, -0.375, -6.275), "size": Vector3(2.19, 1.45, 1.25)}, # ext_east_stair_pad
			{"pos": Vector3(0.0, 8.925, -0.0), "size": Vector3(15.6, 0.45, 12.6)} # f2_roof_ceiling_cap
		],
		"stair_ramps": [
			{"start": Vector3(0.0, 0.0, 7.72), "end": Vector3(0.0, 0.35, 6.62), "width": 3.2, "name": "front_door_step"},
			{"start": Vector3(0.0, 0.0, -7.72), "end": Vector3(0.0, 0.35, -6.62), "width": 3.2, "name": "rear_door_step"},
			{"start": Vector3(-6.265, 0.35, -4.4), "end": Vector3(-6.265, 4.55, 3.6), "width": 2.15, "name": "interior_2f_staircase"},
			{"start": Vector3(8.815, 0.0, -7.0), "end": Vector3(8.815, 0.35, -5.85), "width": 1.95, "name": "exterior_east_stair_approach"},
			{"start": Vector3(8.815, 0.35, -5.75), "end": Vector3(8.815, 4.55, 0.9), "width": 1.95, "name": "exterior_east_2f_staircase"}
		],
		"chest_local": Vector3(0.95, 0.36, -0.25),
		"upper_chest_local": Vector3(2.8, 4.57, -3.1),
		"upper_pickup_local": Vector3(0.0, 4.57, 7.85),
		"upper_pickup_bonus_local": Vector3(-1.2, 4.57, 1.5),
		"balcony_leap_local": Vector3(0.0, 4.57, 8.85),
		"light_local": Vector3(0.5, 3.35, -0.0),
		"upper_light_local": Vector3(0.75, 7.5, 0.4),
		"light_col": Color(1.0, 0.87, 0.52)
	}
}

func _spawn_balcony_wind_ring(parent: Node3D, local_pos: Vector3) -> Node3D:
	var ring_holder := Node3D.new()
	ring_holder.name = "BalconyWindLeapRing"
	var base_y: float = local_pos.y + 0.24
	ring_holder.position = Vector3(local_pos.x, base_y, local_pos.z)
	ring_holder.set_meta("base_y", base_y)
	ring_holder.set_meta("balcony_wind_ring", true)

	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.92, 0.48, 0.74)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(0.44, 0.96, 1.0)
	ring_mat.emission_energy_multiplier = 2.1
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.roughness = 0.22

	var torus := TorusMesh.new()
	torus.inner_radius = 0.54
	torus.outer_radius = 0.68
	torus.rings = 20
	torus.ring_segments = 8
	torus.material = ring_mat

	var mi := MeshInstance3D.new()
	mi.name = "BalconyLeapHaloMesh"
	mi.mesh = torus
	mi.material_override = ring_mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ring_holder.add_child(mi)

	var core_mat := StandardMaterial3D.new()
	core_mat.albedo_color = Color(0.56, 0.98, 1.0, 0.84)
	core_mat.emission_enabled = true
	core_mat.emission = Color(1.0, 0.90, 0.42)
	core_mat.emission_energy_multiplier = 2.4
	core_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	core_mat.roughness = 0.18

	var mote := SphereMesh.new()
	mote.radius = 0.11
	mote.height = 0.22
	mote.radial_segments = 10
	mote.rings = 6
	mote.material = core_mat

	var cmi := MeshInstance3D.new()
	cmi.name = "BalconyLeapMoteMesh"
	cmi.mesh = mote
	cmi.material_override = core_mat
	cmi.position = Vector3(0.0, 0.16, 0.0)
	cmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ring_holder.add_child(cmi)

	parent.add_child(ring_holder)
	_balcony_leap_rings.append(ring_holder)
	return ring_holder


func _is_in_enterable_clearing(x: float, z: float, extra_pad: float = 0.0) -> bool:
	var p := Vector2(x, z)
	for ex in _enterable_clearings:
		if p.distance_to(Vector2(ex.x, ex.y)) < ex.z + extra_pad:
			return true
	return false


func is_in_enterable_clearing(x: float, z: float, extra_pad: float = 0.0) -> bool:
	return _is_in_enterable_clearing(x, z, extra_pad)


func _place_enterable_hero_building(kind: String, parent: Node3D, pos: Vector3, rot_y_deg: float, uniform_scale: float = 1.0, chest_gold: bool = true) -> Node3D:
	if not ENTERABLE_BUILDING_SPECS.has(kind):
		return null
	var spec: Dictionary = ENTERABLE_BUILDING_SPECS[kind]
	var path: String = String(spec["path"])
	var scene: PackedScene = _load_cached_scene(path)
	if scene == null:
		return null

	var holder := Node3D.new()
	holder.name = "EnterableHeroBuilding_%s_%d" % [kind, enterable_building_count]
	holder.position = pos
	holder.rotation_degrees = Vector3(0.0, rot_y_deg, 0.0)
	# Keep holder & StaticBody3D strictly unscaled (Vector3.ONE) to avoid scaled physics collider warnings!
	holder.scale = Vector3.ONE
	holder.set_meta("enterable_hero_building", kind)
	holder.set_meta("enterable_scale", uniform_scale)
	var is_grand_2f: bool = bool(spec.get("is_grand_2f", false))
	if is_grand_2f:
		holder.set_meta("grand_two_story_building", true)
	parent.add_child(holder)

	var inst := scene.instantiate() as Node3D
	inst.scale = Vector3.ONE * uniform_scale
	holder.add_child(inst)

	# Hollow multi-wall + floor + climbable stair ramp + balcony/rooftop StaticBody3D (ZERO doorway/window-blocking boxes!)
	var sb := StaticBody3D.new()
	sb.name = "EnterableInteriorCollision"
	sb.scale = Vector3.ONE
	var floor_pos: Vector3 = (spec["floor_pos"] as Vector3) * uniform_scale
	var floor_sz: Vector3 = (spec["floor_size"] as Vector3) * uniform_scale
	_add_box_collider(sb, floor_pos, floor_sz)
	for wb in spec["wall_boxes"]:
		var wb_rot: Vector3 = wb.get("rot_deg", Vector3.ZERO) as Vector3
		_add_box_collider(sb, (wb["pos"] as Vector3) * uniform_scale, (wb["size"] as Vector3) * uniform_scale, wb_rot)
	for db in spec["deck_boxes"]:
		var db_rot: Vector3 = db.get("rot_deg", Vector3.ZERO) as Vector3
		_add_box_collider(sb, (db["pos"] as Vector3) * uniform_scale, (db["size"] as Vector3) * uniform_scale, db_rot)
	var main_stair_rise: float = 0.0
	var main_stair_start: Vector3 = Vector3.ZERO
	var main_stair_end: Vector3 = Vector3.ZERO
	var has_alt_stair: bool = false
	var alt_stair_start: Vector3 = Vector3.ZERO
	var alt_stair_end: Vector3 = Vector3.ZERO
	for sr in spec["stair_ramps"]:
		var sr_start: Vector3 = (sr["start"] as Vector3) * uniform_scale
		var sr_end: Vector3 = (sr["end"] as Vector3) * uniform_scale
		var sr_w: float = float(sr["width"]) * uniform_scale
		var sr_name: String = String(sr.get("name", ""))
		_add_ramp_collider(sb, sr_start, sr_end, sr_w)
		var rise: float = sr_end.y - sr_start.y
		if sr_name == "exterior_east_2f_staircase" and rise >= 1.5:
			has_alt_stair = true
			alt_stair_start = sr_start
			alt_stair_end = sr_end
		elif rise > main_stair_rise:
			main_stair_rise = rise
			main_stair_start = sr_start
			main_stair_end = sr_end
	holder.add_child(sb)
	RoofCap.add_cap(inst, sb, "%s|%.3f" % [path, uniform_scale])

	# Cozy Floor 1 interior lantern glow
	var lgt := OmniLight3D.new()
	lgt.name = "Floor1InteriorLight"
	lgt.position = (spec["light_local"] as Vector3) * uniform_scale
	lgt.light_color = spec["light_col"]
	lgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.45
	lgt.omni_range = 13.5 * maxf(1.0, uniform_scale)
	holder.add_child(lgt)

	# Cozy Floor 2 / Balcony warm lantern glow
	if spec.has("upper_light_local"):
		var ulgt := OmniLight3D.new()
		ulgt.name = "Floor2InteriorLight"
		ulgt.position = (spec["upper_light_local"] as Vector3) * uniform_scale
		ulgt.light_color = spec.get("upper_light_col", spec["light_col"])
		ulgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.55
		ulgt.omni_range = 15.0 * maxf(1.0, uniform_scale)
		holder.add_child(ulgt)

	# Register guaranteed Floor 1 interior loot chest inside the open ground-floor room!
	var chest_world: Vector3 = holder.transform * ((spec["chest_local"] as Vector3) * uniform_scale)
	_interior_chest_spots.append({"pos": chest_world, "gold": chest_gold, "rot": rot_y_deg, "floor": 1, "kind": kind})

	# Register GUARANTEED Floor 2 / Balcony Gold Loot Chest!
	if spec.has("upper_chest_local"):
		var upper_chest_world: Vector3 = holder.transform * ((spec["upper_chest_local"] as Vector3) * uniform_scale)
		_interior_chest_spots.append({"pos": upper_chest_world, "gold": true, "rot": rot_y_deg, "floor": 2, "kind": kind})
		upper_floor_chest_count += 1

	# Register GUARANTEED Floor 2 / Balcony Tactical Floor Pickup Spot!
	if spec.has("upper_pickup_local"):
		var upper_pickup_world: Vector3 = holder.transform * ((spec["upper_pickup_local"] as Vector3) * uniform_scale)
		upper_floor_pickup_spots.append({"pos": upper_pickup_world, "kind": kind, "floor": 2, "rot": rot_y_deg, "is_bonus": false})

	# Register AAA Grand 2F Bonus Interior Overwatch Pickup Spot (Epic Rune or +45 Shards Pouch)!
	if spec.has("upper_pickup_bonus_local"):
		var upper_bonus_world: Vector3 = holder.transform * ((spec["upper_pickup_bonus_local"] as Vector3) * uniform_scale)
		upper_floor_pickup_spots.append({"pos": upper_bonus_world, "kind": kind, "floor": 2, "rot": rot_y_deg, "is_bonus": true})

	# Spawn live glowing golden-cyan Balcony Wind-Leap Updraft Ring (NULL_MAT=0!)
	if spec.has("balcony_leap_local"):
		_spawn_balcony_wind_ring(holder, (spec["balcony_leap_local"] as Vector3) * uniform_scale)
	elif spec.has("upper_pickup_local"):
		var up_loc: Vector3 = (spec["upper_pickup_local"] as Vector3) * uniform_scale
		_spawn_balcony_wind_ring(holder, up_loc + Vector3(0.0, 0.0, 0.85))

	# Register dual stair entry hints (West Interior + East Exterior) for smart Bot AI 2nd-floor looting!
	if main_stair_rise >= 1.5:
		var stair_entry: Dictionary = {
			"kind": kind,
			"building_pos": holder.position,
			"stair_foot": holder.transform * main_stair_start,
			"stair_top": holder.transform * main_stair_end,
			"door_front": holder.transform * (Vector3(0.0, 0.35, 9.2 if is_grand_2f else 4.6) * uniform_scale),
			"is_interior_stair": is_grand_2f,
			"radius": (18.0 if is_grand_2f else 10.5 * uniform_scale)
		}
		if has_alt_stair:
			stair_entry["alt_stair_foot"] = holder.transform * alt_stair_start
			stair_entry["alt_stair_top"] = holder.transform * alt_stair_end
		enterable_stair_entries.append(stair_entry)

	# Record dynamic clearing radius so trees, bushes, rocks & grass NEVER poke into Grand 2F or upscaled interiors!
	var clear_r: float = float(spec.get("clearing_radius", 17.5 if is_grand_2f else 10.5)) * uniform_scale
	_enterable_clearings.append(Vector3(pos.x, pos.z, clear_r))
	_enterable_building_bounds.append({
		"node": holder,
		"half_x": floor_sz.x * 0.46,
		"half_z": floor_sz.z * 0.46,
		"max_y": 8.85 if is_grand_2f else (9.6 if kind == "harbor_lighthouse" else 3.65),
		"is_grand_2f": is_grand_2f,
		"kind": kind
	})

	if is_grand_2f:
		# Deep stone foundation skirt strictly below GLB plinth y=-1.10 so outer town plateau corners NEVER float or z-fight on any seed!
		var min_f_gy: float = _sample_min_footprint_ground_y(holder, floor_sz.x * 0.50 + 4.2, floor_sz.z * 0.50 + 4.2)
		var fsk_top_y: float = -1.12
		var fsk_bot_y: float = minf(fsk_top_y - 2.60, (min_f_gy - holder.position.y) - 2.25)
		var fsk_h: float = maxf(2.20, fsk_top_y - fsk_bot_y)
		var fsk_m := BoxMesh.new()
		fsk_m.size = Vector3(floor_sz.x - 0.16, fsk_h, floor_sz.z - 0.16)
		var fsk_mat := StandardMaterial3D.new()
		if kind == "grand_alpine_lodge_2f":
			fsk_mat.albedo_color = Color(0.56, 0.59, 0.64)
		elif kind == "grand_bazaar_villa_2f":
			fsk_mat.albedo_color = Color(0.78, 0.62, 0.42)
		elif kind == "aaa_townhouse_2f":
			fsk_mat.albedo_color = Color(0.64, 0.62, 0.56)
		else:
			fsk_mat.albedo_color = Color(0.50, 0.48, 0.44)
		fsk_mat.roughness = 0.88
		fsk_m.material = fsk_mat
		var fsk_mi := MeshInstance3D.new()
		fsk_mi.name = "Grand2FFoundationSkirt"
		fsk_mi.mesh = fsk_m
		fsk_mi.material_override = fsk_mat
		fsk_mi.position = Vector3(0.0, fsk_top_y - fsk_h * 0.5, 0.0)
		holder.add_child(fsk_mi)
		grand_two_story_count += 1
	_add_ambient_emitter_3d(holder, "HearthAmbienceAudio", "tavern_hearth_ambience", Vector3(0.0, 1.4, 0.0), -16.5, 18.0, 3.6, true)
	enterable_building_count += 1
	return holder


func _sample_min_footprint_ground_y(holder: Node3D, half_x: float, half_z: float) -> float:
	var min_gy: float = TerrainMath.get_height(holder.position.x, holder.position.z)
	var xf: Transform3D = holder.transform
	var sample_pts := [
		Vector3(-half_x, 0.0, -half_z),
		Vector3(half_x, 0.0, -half_z),
		Vector3(-half_x, 0.0, half_z),
		Vector3(half_x, 0.0, half_z),
		Vector3(0.0, 0.0, -half_z),
		Vector3(0.0, 0.0, half_z),
		Vector3(-half_x, 0.0, 0.0),
		Vector3(half_x, 0.0, 0.0),
	]
	for sp in sample_pts:
		var wp: Vector3 = xf * sp
		min_gy = minf(min_gy, TerrainMath.get_height(wp.x, wp.z))
	return min_gy


func _add_grounded_skirt(holder: Node3D, half_x: float, half_z: float, top_local_y: float, color: Color, cylindrical: bool = false, segments: int = 12, min_height: float = 1.4, extra_depth: float = 1.05) -> MeshInstance3D:
	var min_gy: float = _sample_min_footprint_ground_y(holder, half_x * 1.04, half_z * 1.04)
	var bot_local_y: float = minf(top_local_y - min_height, (min_gy - holder.position.y) - extra_depth)
	var h: float = maxf(min_height, top_local_y - bot_local_y)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.roughness = 0.88
	var mi := MeshInstance3D.new()
	mi.name = "GroundedFoundationSkirt"
	if cylindrical:
		var cm := CylinderMesh.new()
		var r_top := maxf(half_x, half_z)
		cm.top_radius = r_top
		cm.bottom_radius = r_top + clampf(h * 0.09, 0.18, 0.85)
		cm.height = h
		cm.radial_segments = segments
		cm.material = mat
		mi.mesh = cm
	else:
		var bm := BoxMesh.new()
		bm.size = Vector3(half_x * 2.0, h, half_z * 2.0)
		bm.material = mat
		mi.mesh = bm
	mi.material_override = mat
	mi.position = Vector3(0.0, top_local_y - h * 0.5, 0.0)
	holder.add_child(mi)
	return mi


func _build_pois_and_forges(forge_script: Script) -> void:
	var towns_root := Node3D.new()
	towns_root.name = "POITowns"
	add_child(towns_root)
	enterable_building_count = 0
	_interior_chest_spots.clear()

	for idx in range(GameConfig.POI_LOCATIONS.size()):
		var poi: Dictionary = GameConfig.POI_LOCATIONS[idx]
		var center: Vector3 = poi["pos"]
		var h: float = poi["height"]
		var theme: String = poi["theme"]

		# Central Forge Altar + Blacksmith
		var altar_pos := Vector3(center.x, h, center.z)
		var forge_node := Node3D.new()
		forge_node.set_script(forge_script)
		forge_node.name = "Forge_%s" % poi["id"]
		forge_node.position = altar_pos
		forge_node.set("forge_id", poi["id"])
		forge_node.set("forge_name", poi["name"])
		towns_root.add_child(forge_node)
		forges.append(forge_node)

		# Round 83 Biome Prop Cohesion: Use biome-native flanking structures instead of generic medieval Blacksmith/Cart in Oasis & Alpine!
		if theme == "oasis":
			if ResourceLoader.exists("res://assets/models/custom/ghibli_desert_adobe_pavilion.glb"):
				var oas_pav := _place_glb("res://assets/models/custom/ghibli_desert_adobe_pavilion.glb", towns_root, Vector3(center.x - 11.0, h - 0.10, center.z - 9.0), 38.0, 1.24, Vector3(5.4, 4.4, 5.0))
				if oas_pav != null:
					oas_pav.set_meta("biome_native_prop", "oasis")
					desert_pavilion_count += 1
			else:
				_place_glb("res://assets/models/village/Blacksmith.glb", towns_root, Vector3(center.x - 10.5, h, center.z - 8.5), 35.0, 2.5, Vector3(8.5, 6.5, 7.5))
			_place_glb("res://assets/models/village/Bonfire_Lit.glb", towns_root, Vector3(center.x + 6.5, h, center.z + 5.5), 0.0, 2.2, Vector3(1.6, 1.5, 1.6))
		elif theme == "timber":
			var alp_chalet_p := "res://assets/models/custom/ghibli_alpine_snow_chalet.glb"
			if ResourceLoader.exists(alp_chalet_p):
				var alp_ch := _place_glb(alp_chalet_p, towns_root, Vector3(center.x - 11.2, h - 0.06, center.z - 9.2), 38.0, 1.22, Vector3(6.4, 7.2, 6.0))
				if alp_ch != null:
					alp_ch.set_meta("biome_native_prop", "alpine")
					alpine_chalet_count += 1
			else:
				_place_glb("res://assets/models/village/Blacksmith.glb", towns_root, Vector3(center.x - 10.5, h, center.z - 8.5), 35.0, 2.5, Vector3(8.5, 6.5, 7.5))
			_place_glb("res://assets/models/village/Bonfire_Lit.glb", towns_root, Vector3(center.x + 6.5, h, center.z + 5.5), 0.0, 2.2, Vector3(1.6, 1.5, 1.6))
		else:
			_place_glb("res://assets/models/village/Blacksmith.glb", towns_root, Vector3(center.x - 10.5, h, center.z - 8.5), 35.0, 2.5, Vector3(8.5, 6.5, 7.5))
			_place_glb("res://assets/models/village/Bonfire_Lit.glb", towns_root, Vector3(center.x + 6.5, h, center.z + 5.5), 0.0, 2.2, Vector3(1.6, 1.5, 1.6))

		# Theme-specific landmarks + Flagship AAA Grand 2-Story Enterable Town Centerpieces & Companion 2F Townhouses!
		match theme:
			"castle":
				if _place_enterable_hero_building("grand_tavern_2f", towns_root, Vector3(center.x + 23.5, h, center.z - 22.0), -48.0, 1.0, true) == null:
					if _place_enterable_hero_building("inn", towns_root, Vector3(center.x + 14.5, h, center.z - 12.0), -50.0, 1.0, true) == null:
						_place_glb("res://assets/models/village/Inn.glb", towns_root, Vector3(center.x + 13.0, h, center.z - 11.0), -40.0, 2.4, Vector3(8.5, 7.0, 8.5))
				_place_glb("res://assets/models/village/Bell_Tower.glb", towns_root, Vector3(center.x - 14.0, h, center.z + 11.0), 25.0, 2.6, Vector3(5.3, 10.5, 5.3))
				if _place_enterable_hero_building("aaa_townhouse_2f", towns_root, Vector3(center.x + 22.5, h, center.z + 20.0), -132.0, 1.0, true) == null:
					_place_glb("res://assets/models/village/House_1.glb", towns_root, Vector3(center.x + 14.0, h, center.z + 12.0), 140.0, 2.3, Vector3(4.8, 6.5, 5.8))
				_place_glb("res://assets/models/village/Well.glb", towns_root, Vector3(center.x - 5.5, h, center.z + 8.5), 0.0, 2.0, Vector3(2.4, 2.5, 2.4))
				_place_glb("res://assets/models/props/banner_blue.glb", towns_root, Vector3(center.x - 4.0, h, center.z - 4.0), 0.0, 1.4)
				_place_glb("res://assets/models/props/banner_red.glb", towns_root, Vector3(center.x + 4.0, h, center.z - 4.0), 0.0, 1.4)
			"timber":
				# Round 83: Replace summer Mill.glb on Alpine Snow with snow-capped Alpine Pine grove + Frost Crystal Landmark!
				var alpine_pine_p := "res://assets/models/custom/ghibli_alpine_snow_pine.glb"
				if ResourceLoader.exists(alpine_pine_p):
					var ap_a := _place_glb(alpine_pine_p, towns_root, Vector3(center.x + 13.8, h - 0.10, center.z - 11.2), -25.0, 1.45, Vector3(1.2, 5.5, 1.2))
					var ap_b := _place_glb(alpine_pine_p, towns_root, Vector3(center.x - 15.2, h - 0.10, center.z + 7.5), 42.0, 1.32, Vector3(1.2, 5.5, 1.2))
					if ap_a != null:
						ap_a.set_meta("biome_native_prop", "alpine")
					if ap_b != null:
						ap_b.set_meta("biome_native_prop", "alpine")
				else:
					_place_glb("res://assets/models/village/Mill.glb", towns_root, Vector3(center.x + 12.0, h, center.z - 10.0), -25.0, 2.4, Vector3(7.4, 9.5, 6.0))
				var placed_enterable_chalet := (_place_enterable_hero_building("grand_alpine_lodge_2f", towns_root, Vector3(center.x - 23.5, h, center.z + 20.0), 130.0, 1.0, true) != null)
				if not placed_enterable_chalet:
					placed_enterable_chalet = (_place_enterable_hero_building("chalet", towns_root, Vector3(center.x - 13.5, h, center.z + 12.0), 132.0, 1.0, true) != null)
				if placed_enterable_chalet:
					alpine_chalet_count += 1
				var chalet_path := "res://assets/models/custom/ghibli_alpine_snow_chalet.glb"
				if ResourceLoader.exists(chalet_path):
					var ch_list := [
						{"off": Vector3(13.5, 0.0, 12.5), "rot": -132.0},
						{"off": Vector3(12.0, 0.0, -15.5), "rot": -42.0}
					]
					if not placed_enterable_chalet:
						ch_list.push_front({"off": Vector3(-12.5, 0.0, 11.5), "rot": 48.0})
					for ch_cfg in ch_list:
						var co: Vector3 = ch_cfg["off"]
						if _place_glb(chalet_path, towns_root, Vector3(center.x + co.x, h - 0.06, center.z + co.z), float(ch_cfg["rot"]), 1.22, Vector3(6.4, 7.2, 6.0)) != null:
							alpine_chalet_count += 1
				elif not placed_enterable_chalet:
					_place_glb("res://assets/models/village/House_2.glb", towns_root, Vector3(center.x - 12.0, h, center.z + 11.0), 50.0, 2.3, Vector3(5.0, 6.5, 5.5))
					_place_glb("res://assets/models/village/Stable.glb", towns_root, Vector3(center.x + 12.0, h, center.z + 11.0), -125.0, 2.2, Vector3(6.5, 5.0, 5.2))
			"autumn":
				if _place_enterable_hero_building("grand_bazaar_villa_2f", towns_root, Vector3(center.x + 23.0, h, center.z + 20.0), -132.0, 1.0, true) == null:
					if _place_enterable_hero_building("inn", towns_root, Vector3(center.x + 13.5, h, center.z + 11.5), -130.0, 1.0, true) == null:
						_place_glb("res://assets/models/village/Inn.glb", towns_root, Vector3(center.x + 11.5, h, center.z + 10.5), -135.0, 2.3, Vector3(8.5, 7.0, 8.5))
				if _place_enterable_hero_building("aaa_townhouse_2f", towns_root, Vector3(center.x + 15.5, h, center.z - 22.5), -35.0, 1.0, true) == null:
					_place_glb("res://assets/models/village/House_3.glb", towns_root, Vector3(center.x - 13.0, h, center.z + 10.0), 40.0, 2.3, Vector3(5.0, 6.5, 5.5))
				_place_glb("res://assets/models/village/MarketStand_1.glb", towns_root, Vector3(center.x + 9.0, h, center.z - 6.0), -45.0, 2.2, Vector3(3.4, 3.0, 2.4))
			"highland":
				if _place_enterable_hero_building("grand_tavern_2f", towns_root, Vector3(center.x - 24.0, h, center.z + 21.5), 130.0, 1.0, true) == null:
					if _place_enterable_hero_building("inn", towns_root, Vector3(center.x - 14.5, h, center.z + 13.0), 132.0, 1.0, true) == null:
						_place_glb("res://assets/models/village/House_1.glb", towns_root, Vector3(center.x - 12.0, h, center.z + 10.5), 65.0, 2.3, Vector3(4.8, 6.5, 5.8))
				_place_glb("res://assets/models/village/Bell_Tower.glb", towns_root, Vector3(center.x + 11.0, h, center.z - 10.5), -35.0, 2.7, Vector3(5.3, 10.5, 5.3))
				if _place_enterable_hero_building("aaa_townhouse_2f", towns_root, Vector3(center.x + 22.5, h, center.z + 18.5), -130.0, 1.0, true) == null:
					_place_glb("res://assets/models/village/House_2.glb", towns_root, Vector3(center.x + 12.0, h, center.z + 10.0), -110.0, 2.3, Vector3(5.0, 6.5, 5.5))
			"oasis":
				# Wave 3 + Round 83 POI #5: Oasis Bazaar Forge — Flagship AAA Grand 2-Story Bazaar Villa + 100% Biome-Native Desert Props!
				if _place_enterable_hero_building("grand_bazaar_villa_2f", towns_root, Vector3(center.x + 22.0, h, center.z - 16.5), -47.0, 1.0, true) == null:
					if _place_enterable_hero_building("adobe_bazaar", towns_root, Vector3(center.x + 14.5, h, center.z - 13.5), -47.0, 1.0, true) == null:
						_place_glb("res://assets/models/custom/ghibli_desert_adobe_pavilion.glb", towns_root, Vector3(center.x + 14.5, h - 0.12, center.z - 13.5), -38.0, 1.24, Vector3(5.4, 4.4, 5.0))
				var bazaar_stall_p := "res://assets/models/custom/fantasy_market_stall.glb"
				if ResourceLoader.exists(bazaar_stall_p):
					var bs_nd := _place_glb(bazaar_stall_p, towns_root, Vector3(center.x - 13.0, h, center.z + 8.0), 55.0, 1.18, Vector3(3.4, 3.0, 2.4))
					if bs_nd != null:
						bs_nd.set_meta("biome_native_prop", "oasis")
				else:
					_place_glb("res://assets/models/village/MarketStand_1.glb", towns_root, Vector3(center.x - 13.0, h, center.z + 8.0), 55.0, 2.2, Vector3(3.4, 3.0, 2.4))
				var oasis_well_p := "res://assets/models/custom/ghibli_wishing_well_fountain.glb"
				if ResourceLoader.exists(oasis_well_p):
					var ow_nd := _place_glb(oasis_well_p, towns_root, Vector3(center.x + 12.5, h, center.z + 4.5), 0.0, 1.08, Vector3(2.4, 2.5, 2.4))
					if ow_nd != null:
						ow_nd.set_meta("biome_native_prop", "oasis")
						_fwb().apply_wishing_well_biome_tint(ow_nd, "desert_oasis")
				else:
					_place_glb("res://assets/models/village/Well.glb", towns_root, Vector3(center.x + 12.5, h, center.z + 4.5), 0.0, 2.0, Vector3(2.4, 2.5, 2.4))
				var palm_p := "res://assets/models/custom/ghibli_oasis_date_palm.glb"
				if ResourceLoader.exists(palm_p):
					var op1 := _place_glb(palm_p, towns_root, Vector3(center.x - 8.8, h - 0.08, center.z + 11.2), 24.0, 1.32, Vector3(1.1, 5.5, 1.1))
					var op2 := _place_glb(palm_p, towns_root, Vector3(center.x + 11.8, h - 0.08, center.z + 10.6), -48.0, 1.24, Vector3(1.1, 5.5, 1.1))
					if op1 != null:
						op1.set_meta("biome_native_prop", "oasis")
					if op2 != null:
						op2.set_meta("biome_native_prop", "oasis")
				_place_glb("res://assets/models/props/banner_blue.glb", towns_root, Vector3(center.x - 4.5, h, center.z - 4.5), 0.0, 1.4)
				_place_glb("res://assets/models/props/banner_red.glb", towns_root, Vector3(center.x + 4.5, h, center.z - 4.5), 0.0, 1.4)

		# Biome-native town micro-props (Oasis Lanterns & Mana Vessels / Alpine Frost Barrels & Lantern Signposts / Meadow Cart & Barrels)
		if theme == "oasis":
			var oas_l1 := _place_glb("res://assets/models/custom/poi_signpost_lantern.glb", towns_root, Vector3(center.x + 4.6, h, center.z + 2.8), -20.0, 1.05)
			var oas_l2 := _place_glb("res://assets/models/custom/poi_signpost_lantern.glb", towns_root, Vector3(center.x - 4.6, h, center.z + 2.8), 20.0, 1.05)
			var oas_b1 := _place_glb("res://assets/models/custom/mana_crystal_barrel.glb", towns_root, Vector3(center.x - 6.4, h, center.z - 5.8), 15.0, 1.05, Vector3(1.1, 1.3, 1.1))
			for op_n in [oas_l1, oas_l2, oas_b1]:
				if op_n != null:
					op_n.set_meta("biome_native_prop", "oasis")
					_apply_visibility_range_recursive(op_n, 210.0, 32.0)
		elif theme == "timber":
			var alp_l1 := _place_glb("res://assets/models/custom/poi_signpost_lantern.glb", towns_root, Vector3(center.x + 4.6, h, center.z + 2.8), -18.0, 1.05)
			var alp_l2 := _place_glb("res://assets/models/custom/poi_signpost_lantern.glb", towns_root, Vector3(center.x - 4.6, h, center.z + 2.8), 18.0, 1.05)
			var alp_fb := _place_glb("res://assets/models/custom/ghibli_frost_crystal_barrel.glb", towns_root, Vector3(center.x - 6.4, h, center.z - 5.8), 12.0, 1.05, Vector3(1.1, 1.3, 1.1))
			for ap_n in [alp_l1, alp_l2, alp_fb]:
				if ap_n != null:
					ap_n.set_meta("biome_native_prop", "alpine")
					_apply_visibility_range_recursive(ap_n, 210.0, 32.0)
		else:
			var v_cart := _place_glb("res://assets/models/village/Cart.glb", towns_root, Vector3(center.x + 5.0, h, center.z - 9.0), 25.0, 2.0, Vector3(2.8, 2.0, 4.0))
			_apply_visibility_range_recursive(v_cart, 210.0, 32.0)
			var v_barrel := _place_glb("res://assets/models/village/Barrel.glb", towns_root, Vector3(center.x - 6.5, h, center.z - 6.0), 0.0, 1.8, Vector3(1.2, 1.5, 1.2))
			_apply_visibility_range_recursive(v_barrel, 210.0, 32.0)
			var v_crate := _place_glb("res://assets/models/village/Crate.glb", towns_root, Vector3(center.x - 5.2, h, center.z - 6.4), 15.0, 1.8, Vector3(1.2, 1.4, 1.2))
			_apply_visibility_range_recursive(v_crate, 210.0, 32.0)
			var v_torch_r := _place_glb("res://assets/models/props/torch_lit.glb", towns_root, Vector3(center.x + 4.5, h, center.z + 2.5), 0.0, 1.3)
			_apply_visibility_range_recursive(v_torch_r, 210.0, 32.0)
			var v_torch_l := _place_glb("res://assets/models/props/torch_lit.glb", towns_root, Vector3(center.x - 4.5, h, center.z + 2.5), 0.0, 1.3)
			_apply_visibility_range_recursive(v_torch_l, 210.0, 32.0)


func _build_road_landmarks() -> void:
	var road_root := Node3D.new()
	road_root.name = "RoadLandmarks"
	add_child(road_root)

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.52, 0.50, 0.45)
	stone_mat.roughness = 0.86

	var wood_mat := StandardMaterial3D.new()
	wood_mat.albedo_color = Color(0.42, 0.27, 0.15)
	wood_mat.roughness = 0.78

	var iron_mat := StandardMaterial3D.new()
	iron_mat.albedo_color = Color(0.24, 0.26, 0.30)
	iron_mat.metallic = 0.48
	iron_mat.roughness = 0.46

	var glow_mat := StandardMaterial3D.new()
	glow_mat.albedo_color = Color(1.0, 0.88, 0.52)
	glow_mat.emission_enabled = true
	glow_mat.emission = Color(1.0, 0.74, 0.26)
	glow_mat.emission_energy_multiplier = 2.2 if GameConfig.time_of_day == "twilight" else (1.65 if GameConfig.time_of_day == "sunset" else 1.15)

	var lantern_halo_mat: ShaderMaterial = null
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		lantern_halo_mat = ShaderMaterial.new()
		lantern_halo_mat.shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
		lantern_halo_mat.set_shader_parameter("color_highlight", Color(1.0, 0.96, 0.76, 1.0))
		lantern_halo_mat.set_shader_parameter("color_mid", Color(1.0, 0.78, 0.34, 0.48))
		lantern_halo_mat.set_shader_parameter("color_shadow", Color(0.92, 0.54, 0.24, 0.42))
		lantern_halo_mat.set_shader_parameter("rim_color", Color(1.0, 0.92, 0.62, 1.0))
		lantern_halo_mat.set_shader_parameter("puff_displacement", 0.06)
		lantern_halo_mat.set_shader_parameter("emission_boost", 1.35)
		lantern_halo_mat.set_shader_parameter("dissolve", 0.18)

	var c_poi := Vector2(GameConfig.POI_LOCATIONS[0]["pos"].x, GameConfig.POI_LOCATIONS[0]["pos"].z)
	var sign_glb_ps: PackedScene = load("res://assets/models/custom/poi_signpost_lantern.glb") if ResourceLoader.exists("res://assets/models/custom/poi_signpost_lantern.glb") else null

	# 1. Storybook roadside lanterns instancing poi_signpost_lantern.glb along cobblestone & sandstone avenues
	for i in range(1, GameConfig.POI_LOCATIONS.size()):
		var road_pts: Array[Vector2] = []
		if i == 4:
			for wp in TerrainMath.OASIS_ROAD_WAYPOINTS:
				road_pts.append(wp as Vector2)
		else:
			road_pts.append(c_poi)
			road_pts.append(Vector2(GameConfig.POI_LOCATIONS[i]["pos"].x, GameConfig.POI_LOCATIONS[i]["pos"].z))
		var steps_per_seg := 4 if i == 4 else 8
		var lane_idx := 0
		for seg_i in range(road_pts.size() - 1):
			var a_pt: Vector2 = road_pts[seg_i]
			var b_pt: Vector2 = road_pts[seg_i + 1]
			var seg := b_pt - a_pt
			var seg_len := seg.length()
			if seg_len < 1.0:
				continue
			var dir := seg / seg_len
			var perp := Vector2(-dir.y, dir.x)
			for s in range(1, steps_per_seg):
				lane_idx += 1
				var dist_along := (float(s) / float(steps_per_seg)) * seg_len
				var side := 1.0 if (lane_idx % 2 == 0) else -1.0
				var pt := a_pt + dir * dist_along + perp * (4.8 * side)
				if TerrainMath.is_poi_clearing(pt.x, pt.y, 2.0):
					continue
				if TerrainMath.get_river_weight(pt.x, pt.y) > 0.25:
					continue
				var y := TerrainMath.get_height(pt.x, pt.y)
				if y < 0.6:
					continue

				var post := Node3D.new()
				post.name = "RoadLantern_%d_%d" % [i, lane_idx]
				post.position = Vector3(pt.x, y - 0.04, pt.y)
				road_root.add_child(post)

				if sign_glb_ps != null:
					var glb_lantern := sign_glb_ps.instantiate() as Node3D
					glb_lantern.scale = Vector3.ONE * 0.92
					post.add_child(glb_lantern)

					if lantern_halo_mat != null:
						var h_mi := MeshInstance3D.new()
						var hsph := SphereMesh.new()
						hsph.radius = 0.28
						hsph.height = 0.56
						hsph.radial_segments = 10
						hsph.rings = 6
						h_mi.mesh = hsph
						h_mi.material_override = lantern_halo_mat
						h_mi.position = Vector3(0.38, 1.92, 0.0)
						h_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
						post.add_child(h_mi)
				else:
					var pole_mi := MeshInstance3D.new()
					var pcyl := CylinderMesh.new()
					pcyl.top_radius = 0.08
					pcyl.bottom_radius = 0.12
					pcyl.height = 3.05
					pcyl.radial_segments = 10
					pcyl.material = wood_mat
					pole_mi.mesh = pcyl
					pole_mi.position = Vector3(0.0, 1.52, 0.0)
					post.add_child(pole_mi)

				# Orient lantern arm inward toward the road
				var inward := -perp * side
				post.rotation.y = atan2(-inward.y, inward.x)
				_apply_visibility_range_recursive(post, 210.0, 32.0)
				road_landmark_count += 1

	# 2. Ghibli POI Entrance Signposts using poi_signpost_lantern.glb with English + Thai Labels
	for idx in range(GameConfig.POI_LOCATIONS.size()):
		var poi: Dictionary = GameConfig.POI_LOCATIONS[idx]
		var p3: Vector3 = poi["pos"]
		var pr: float = poi["radius"]
		var dir2: Vector2
		if idx == 0:
			dir2 = Vector2(0.0, -1.0)
		else:
			dir2 = (c_poi - Vector2(p3.x, p3.z)).normalized()
		var perp2 := Vector2(-dir2.y, dir2.x)
		var sp2 := Vector2(p3.x, p3.z) + dir2 * (pr - 1.5) + perp2 * 4.2
		var sy := TerrainMath.get_height(sp2.x, sp2.y)

		var sign_node := Node3D.new()
		sign_node.name = "Signpost_%s" % String(poi["id"])
		sign_node.position = Vector3(sp2.x, sy - 0.04, sp2.y)
		sign_node.rotation.y = atan2(dir2.x, dir2.y)
		road_root.add_child(sign_node)

		if sign_glb_ps != null:
			var s_inst := sign_glb_ps.instantiate() as Node3D
			sign_node.add_child(s_inst)
		else:
			var post_mi := MeshInstance3D.new()
			var pmesh := CylinderMesh.new()
			pmesh.top_radius = 0.09
			pmesh.bottom_radius = 0.12
			pmesh.height = 2.6
			pmesh.material = wood_mat
			post_mi.mesh = pmesh
			post_mi.position = Vector3(0.0, 1.3, 0.0)
			sign_node.add_child(post_mi)

		var lbl := Label3D.new()
		lbl.text = "%s\n%s" % [String(poi["name"]), String(poi["thai"])]
		lbl.position = Vector3(0.0, 3.55, 0.0)
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.font_size = 42
		lbl.modulate = Color(1.0, 0.92, 0.56)
		lbl.outline_size = 10
		lbl.outline_modulate = Color(0.08, 0.06, 0.04)
		sign_node.add_child(lbl)

		road_landmark_count += 1


func _build_stone_archways() -> void:
	var arch_path := "res://assets/models/custom/fantasy_stone_arch.glb"
	if not ResourceLoader.exists(arch_path):
		return
	var arch_ps: PackedScene = load(arch_path)
	if arch_ps == null:
		return

	var arch_root := Node3D.new()
	arch_root.name = "RoyalStoneArchways"
	add_child(arch_root)

	var c_poi := Vector2(GameConfig.POI_LOCATIONS[0]["pos"].x, GameConfig.POI_LOCATIONS[0]["pos"].z)
	var specs: Array[Array] = [
		[1, 0.34], # Crown Forge -> Timber Mill avenue
		[2, 0.52], # Crown Forge -> Sunstone Keep avenue (clean dry road east of Sunstone River Bridge!)
		[3, 0.34], # Crown Forge -> Highland Abbey avenue
		[2, 0.72], # Sunstone Keep outer gate approach
		[4, 0.50]  # Crown Forge -> Oasis Bazaar Forge Sandstone Highway gate
	]
	var is_dark := (GameConfig.time_of_day == "twilight" or GameConfig.time_of_day == "sunset")

	for idx in range(specs.size()):
		var poi_i: int = int(specs[idx][0])
		var frac: float = float(specs[idx][1])
		var pt2: Vector2
		var dir2: Vector2
		if poi_i == 4:
			# Place cleanly along middle dry segment of curved Sandstone Highway (138, 12) -> (186, 108)
			var sa: Vector2 = TerrainMath.OASIS_ROAD_WAYPOINTS[1]
			var sb_pt: Vector2 = TerrainMath.OASIS_ROAD_WAYPOINTS[2]
			pt2 = sa.lerp(sb_pt, frac)
			dir2 = (sb_pt - sa).normalized()
		else:
			var target_v3: Vector3 = GameConfig.POI_LOCATIONS[poi_i]["pos"]
			var target_2 := Vector2(target_v3.x, target_v3.z)
			pt2 = c_poi.lerp(target_2, frac)
			dir2 = (target_2 - c_poi).normalized()
		var py := TerrainMath.get_height(pt2.x, pt2.y)
		if py < GameConfig.WATER_LEVEL + 0.85 or TerrainMath.get_river_weight(pt2.x, pt2.y) >= 0.15:
			for shift_m in [8.0, -8.0, 16.0, -16.0, 24.0, -24.0]:
				var cand_a := pt2 + dir2 * float(shift_m)
				var ch_a := TerrainMath.get_height(cand_a.x, cand_a.y)
				if ch_a >= GameConfig.WATER_LEVEL + 0.85 and TerrainMath.get_river_weight(cand_a.x, cand_a.y) < 0.15:
					pt2 = cand_a
					py = ch_a
					break

		var arch_wrap := Node3D.new()
		arch_wrap.name = "RoyalStoneArch_%d" % idx
		arch_wrap.position = Vector3(pt2.x, py - 0.18, pt2.y)
		arch_wrap.rotation.y = atan2(dir2.x, dir2.y)
		arch_root.add_child(arch_wrap)

		var inst := arch_ps.instantiate() as Node3D
		arch_wrap.add_child(inst)

		# Grounded mossy stone pillar foundation plinths descending below slope terrain (ZERO floating arch pillars!)
		var pillar_min_gy: float = _sample_min_footprint_ground_y(arch_wrap, 4.35, 1.15)
		var ped_top_y: float = 0.08
		var ped_bot_y: float = minf(-1.25, (pillar_min_gy - arch_wrap.position.y) - 0.95)
		var ped_h: float = maxf(1.35, ped_top_y - ped_bot_y)
		var ped_mat := StandardMaterial3D.new()
		ped_mat.albedo_color = Color(0.50, 0.50, 0.46)
		ped_mat.roughness = 0.88
		for side: float in [-1.0, 1.0]:
			var ped_m := BoxMesh.new()
			ped_m.size = Vector3(1.85, ped_h, 1.85)
			ped_m.material = ped_mat
			var ped_mi := MeshInstance3D.new()
			ped_mi.name = "ArchPillarPlinth_%d" % (0 if side < 0.0 else 1)
			ped_mi.mesh = ped_m
			ped_mi.material_override = ped_mat
			ped_mi.position = Vector3(side * 3.25, ped_top_y - ped_h * 0.5, 0.0)
			arch_wrap.add_child(ped_mi)

		# Twin pillar colliders leaving the entire 5.4m x 4.6m center arch wide open for mounted heroes!
		var sb := StaticBody3D.new()
		sb.name = "ArchPillarCollision"
		for side: float in [-1.0, 1.0]:
			var cs := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(1.55, 3.6, 1.55)
			cs.shape = bx
			cs.position = Vector3(side * 3.25, 1.8, 0.0)
			sb.add_child(cs)
		arch_wrap.add_child(sb)

		# Warm golden hanging lantern glow lighting the road beneath the arch
		var l_glow := OmniLight3D.new()
		l_glow.name = "ArchLanternLight"
		l_glow.position = Vector3(0.0, 2.75, 0.0)
		l_glow.light_color = Color(1.0, 0.80, 0.42)
		l_glow.light_energy = 2.6 if is_dark else 1.25
		l_glow.omni_range = 12.5
		arch_wrap.add_child(l_glow)

		archway_count += 1


func _build_royal_banners() -> void:
	var b_root := Node3D.new()
	b_root.name = "RoyalBanners"
	add_child(b_root)

	var pole_mat := StandardMaterial3D.new()
	pole_mat.albedo_color = Color(0.32, 0.20, 0.11)
	pole_mat.roughness = 0.78

	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(0.96, 0.76, 0.22)
	gold_mat.metallic = 0.88
	gold_mat.roughness = 0.24

	var banner_shader: Shader = load("res://shaders/sway_banner.gdshader")
	banner_shader_mats.clear()
	var theme_cols := {
		"castle": Color(0.12, 0.36, 0.88),
		"timber": Color(0.14, 0.62, 0.34),
		"autumn": Color(0.84, 0.20, 0.22),
		"highland": Color(0.50, 0.22, 0.82),
		"oasis": Color(0.14, 0.74, 0.68)
	}

	# Subdivided vertical pennant cloth mesh pinned along top edge (UV.y = 0)
	var cloth_mesh := PlaneMesh.new()
	cloth_mesh.orientation = PlaneMesh.FACE_Z
	cloth_mesh.size = Vector2(0.95, 2.25)
	cloth_mesh.subdivide_width = 4
	cloth_mesh.subdivide_depth = 10

	for poi in GameConfig.POI_LOCATIONS:
		var c: Vector3 = poi["pos"]
		var h: float = poi["height"]
		var theme: String = String(poi["theme"])
		var b_col: Color = theme_cols.get(theme, Color(0.12, 0.36, 0.88))

		var smat := ShaderMaterial.new()
		smat.shader = banner_shader
		smat.set_shader_parameter("banner_color", b_col)
		smat.set_shader_parameter("trim_color", Color(0.96, 0.78, 0.24))
		banner_shader_mats.append(smat)

		for side: float in [-1.0, 1.0]:
			var bx: float = c.x + side * 5.2
			var bz: float = c.z + 6.4
			var by: float = TerrainMath.get_height(bx, bz)
			var flag_node := Node3D.new()
			flag_node.name = "Banner_%s_%s" % [String(poi["id"]), "L" if side < 0.0 else "R"]
			flag_node.position = Vector3(bx, by, bz)
			b_root.add_child(flag_node)

			# Tall vertical pole + golden finial sphere + crossbar
			var pole := MeshInstance3D.new()
			var pcyl := CylinderMesh.new()
			pcyl.top_radius = 0.075
			pcyl.bottom_radius = 0.10
			pcyl.height = 4.6
			pcyl.material = pole_mat
			pole.mesh = pcyl
			pole.position = Vector3(0.0, 2.3, 0.0)
			flag_node.add_child(pole)

			var bar := MeshInstance3D.new()
			var bcyl := CylinderMesh.new()
			bcyl.top_radius = 0.045
			bcyl.bottom_radius = 0.045
			bcyl.height = 1.25
			bcyl.material = gold_mat
			bar.mesh = bcyl
			bar.rotation_degrees = Vector3(0.0, 0.0, 90.0)
			bar.position = Vector3(0.0, 4.32, 0.10)
			flag_node.add_child(bar)

			var finial := MeshInstance3D.new()
			var fsph := SphereMesh.new()
			fsph.radius = 0.13
			fsph.height = 0.26
			fsph.material = gold_mat
			finial.mesh = fsph
			finial.position = Vector3(0.0, 4.68, 0.0)
			flag_node.add_child(finial)

			# Wind-swaying silk pennant hanging beneath crossbar
			var cloth := MeshInstance3D.new()
			cloth.name = "BannerCloth"
			cloth.mesh = cloth_mesh
			cloth.material_override = smat
			cloth.position = Vector3(0.0, 3.16, 0.14)
			cloth.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			flag_node.add_child(cloth)

			banner_count += 1


func _build_nature_and_rocks() -> void:
	_fwb().build_nature_and_rocks()


func _make_grass_tuft_mesh() -> ArrayMesh:
	return _fwb().make_grass_tuft_mesh()


func _make_wildflower_mesh() -> ArrayMesh:
	return _fwb().make_wildflower_mesh()


func _build_meadow_flora() -> void:
	_fwb().build_meadow_flora()


func _build_ambient_fireflies() -> void:
	_fwb().build_ambient_fireflies()


func _ensure_twilight_starfall() -> GPUParticles3D:
	return _fwb().ensure_twilight_starfall()


func _build_twilight_starfall() -> void:
	_fwb().build_twilight_starfall()


func _apply_tod_fireflies_and_starfall(tod: String) -> void:
	_fwb().apply_tod_fireflies_and_starfall(tod)


func _get_max_footprint_height(cx: float, cz: float, radius: float) -> float:
	var max_y: float = TerrainMath.get_height(cx, cz)
	if radius <= 0.05:
		return max_y
	for si in range(8):
		var a: float = (float(si) / 8.0) * TAU
		var ry: float = TerrainMath.get_height(cx + cos(a) * radius, cz + sin(a) * radius)
		if ry > max_y:
			max_y = ry
	return max_y


func _build_jump_pads(jump_pad_script: Script) -> void:
	var pad_root := Node3D.new()
	pad_root.name = "ArcaneJumpPads"
	add_child(pad_root)
	jump_pads.clear()

	# 6 tactical Arcane Jump Pads linking Crown Forge ridges & outer POIs!
	var specs := [
		{"pos": Vector2(18.0, 18.0), "dir": Vector3(-0.7, 0.0, -0.7)},
		{"pos": Vector2(-24.0, -18.0), "dir": Vector3(-0.65, 0.0, -0.75)},
		{"pos": Vector2(26.0, -16.0), "dir": Vector3(0.88, 0.0, -0.46)},
		{"pos": Vector2(-56.0, -64.0), "dir": Vector3(0.68, 0.0, 0.72)},
		{"pos": Vector2(68.0, -34.0), "dir": Vector3(-0.88, 0.0, 0.45)},
		{"pos": Vector2(-30.0, 70.0), "dir": Vector3(0.42, 0.0, -0.90)},
	]
	for i in range(specs.size()):
		var p2: Vector2 = specs[i]["pos"] * GameConfig.WORLD_SCALE
		var py := _get_max_footprint_height(p2.x, p2.y, 1.85)
		var pad := Node3D.new()
		pad.set_script(jump_pad_script)
		pad.name = "ArcaneJumpPad_%d" % i
		pad.position = Vector3(p2.x, py, p2.y)
		pad.set("pad_id", i)
		pad.set("launch_dir", specs[i]["dir"])
		pad_root.add_child(pad)
		_add_grounded_skirt(pad, 2.04, 2.04, 0.04, Color(0.50, 0.52, 0.56), true, 16, 1.35, 0.95)
		jump_pads.append(pad)


func _build_shrines(shrine_script: Script) -> void:
	var sh_root := Node3D.new()
	sh_root.name = "ArcaneShrines"
	add_child(sh_root)
	shrines.clear()

	# 4 scenic Arcane Blessing Shrines placed around mid-island crossroads!
	var spots := [
		{"pos": Vector2(28.0, 6.0), "name": "Eastern Sanctuary"},
		{"pos": Vector2(-34.0, 26.0), "name": "Emerald Wellspring"},
		{"pos": Vector2(44.0, -42.0), "name": "Sunstone Altar"},
		{"pos": Vector2(-42.0, -44.0), "name": "Timberwood Shrine"}
	]
	for i in range(spots.size()):
		var p2: Vector2 = spots[i]["pos"] * GameConfig.WORLD_SCALE
		var py := _get_max_footprint_height(p2.x, p2.y, 1.25)
		var sh := Node3D.new()
		sh.set_script(shrine_script)
		sh.name = "ArcaneShrine_%d" % i
		sh.position = Vector3(p2.x, py, p2.y)
		sh.set("shrine_id", i)
		sh.set("shrine_name", String(spots[i]["name"]))
		sh_root.add_child(sh)
		_add_grounded_skirt(sh, 2.35, 2.35, 0.04, Color(0.56, 0.58, 0.62), true, 16, 1.55, 0.95)
		shrines.append(sh)


func _build_sky_wildlife() -> void:
	var wild_root := Node3D.new()
	wild_root.name = "SkyWildlife"
	add_child(wild_root)
	_wildlife_critters.clear()
	wildlife_count = 0

	var wing_mesh := QuadMesh.new()
	wing_mesh.size = Vector2(0.46, 0.24)
	var bfly_mesh := QuadMesh.new()
	bfly_mesh.size = Vector2(0.24, 0.22)

	for poi in GameConfig.POI_LOCATIONS:
		var c: Vector3 = poi["pos"]
		var h: float = float(poi["height"])
		var theme: String = String(poi["theme"])
		var bird_col := Color(0.96, 0.94, 0.88) if theme == "castle" else (Color(0.95, 0.72, 0.28) if theme == "autumn" else (Color(1.0, 0.82, 0.34) if theme == "oasis" else (Color(0.42, 0.92, 0.62) if theme == "timber" else Color(0.76, 0.58, 1.0))))

		var bmat := StandardMaterial3D.new()
		bmat.albedo_color = bird_col
		bmat.roughness = 0.55
		bmat.cull_mode = BaseMaterial3D.CULL_DISABLED

		# 3 soaring fantasy birds high above each POI + 3 colorful butterflies fluttering near Forge!
		for i in range(6):
			var is_bird := i < 3
			var critter := Node3D.new()
			critter.name = "%s_%s_%d" % ["Bird" if is_bird else "Butterfly", String(poi["id"]), i]
			var wm := wing_mesh if is_bird else bfly_mesh
			var mat_use := bmat
			if not is_bird:
				mat_use = StandardMaterial3D.new()
				mat_use.albedo_color = bird_col.lightened(0.22)
				mat_use.emission_enabled = true
				mat_use.emission = bird_col
				mat_use.emission_energy_multiplier = 0.55
				mat_use.cull_mode = BaseMaterial3D.CULL_DISABLED

			var wl_piv := Node3D.new()
			var wl := MeshInstance3D.new()
			wl.mesh = wm
			wl.material_override = mat_use
			wl.rotation_degrees = Vector3(90.0, 0.0, 0.0)
			wl.position = Vector3(-wm.size.x * 0.48, 0.0, 0.0)
			wl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			wl_piv.add_child(wl)
			critter.add_child(wl_piv)

			var wr_piv := Node3D.new()
			var wr := MeshInstance3D.new()
			wr.mesh = wm
			wr.material_override = mat_use
			wr.rotation_degrees = Vector3(90.0, 0.0, 0.0)
			wr.position = Vector3(wm.size.x * 0.48, 0.0, 0.0)
			wr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			wr_piv.add_child(wr)
			critter.add_child(wr_piv)

			wild_root.add_child(critter)
			_wildlife_critters.append({
				"node": critter,
				"wing_l": wl_piv,
				"wing_r": wr_piv,
				"center": Vector3(c.x, h + (_rng.randf_range(13.5, 22.0) if is_bird else _rng.randf_range(1.6, 3.6)), c.z),
				"radius": _rng.randf_range(14.0, 26.0) if is_bird else _rng.randf_range(4.5, 11.5),
				"angle": _rng.randf_range(0.0, TAU),
				"speed": (_rng.randf_range(0.28, 0.46) if is_bird else _rng.randf_range(0.65, 1.15)) * (1.0 if (i % 2 == 0) else -1.0),
				"phase": _rng.randf_range(0.0, TAU),
				"bob_freq": 1.4 if is_bird else 3.4,
				"bob_amp": 0.9 if is_bird else 0.45,
				"flap_freq": 7.5 if is_bird else 15.0,
				"flap_amp": 0.55 if is_bird else 0.85,
			})
			wildlife_count += 1
			if not is_bird:
				butterfly_count += 1

	# Extra bright meadow butterflies orbiting Highland Abbey & Crown Forge in Morning/Sunset!
	if GameConfig.time_of_day != "twilight":
		var extra_cols := [Color(0.28, 0.94, 1.0), Color(1.0, 0.82, 0.24), Color(1.0, 0.56, 0.84), Color(0.56, 1.0, 0.62)]
		for bi in range(8):
			var poi_src: Dictionary = GameConfig.POI_LOCATIONS[0 if bi < 4 else 3]
			var pc: Vector3 = poi_src["pos"]
			var ph: float = float(poi_src["height"])
			var bcol: Color = extra_cols[bi % extra_cols.size()]
			var bmat_m := StandardMaterial3D.new()
			bmat_m.albedo_color = bcol
			bmat_m.emission_enabled = true
			bmat_m.emission = bcol
			bmat_m.emission_energy_multiplier = 0.72
			bmat_m.cull_mode = BaseMaterial3D.CULL_DISABLED

			var bf := Node3D.new()
			bf.name = "MeadowButterfly_%d" % bi
			var wl_p := Node3D.new()
			var wlm := MeshInstance3D.new()
			wlm.mesh = bfly_mesh
			wlm.material_override = bmat_m
			wlm.rotation_degrees = Vector3(90.0, 0.0, 0.0)
			wlm.position = Vector3(-bfly_mesh.size.x * 0.48, 0.0, 0.0)
			wlm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			wl_p.add_child(wlm)
			bf.add_child(wl_p)
			var wr_p := Node3D.new()
			var wrm := MeshInstance3D.new()
			wrm.mesh = bfly_mesh
			wrm.material_override = bmat_m
			wrm.rotation_degrees = Vector3(90.0, 0.0, 0.0)
			wrm.position = Vector3(bfly_mesh.size.x * 0.48, 0.0, 0.0)
			wrm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			wr_p.add_child(wrm)
			bf.add_child(wr_p)
			wild_root.add_child(bf)
			_wildlife_critters.append({
				"node": bf,
				"wing_l": wl_p,
				"wing_r": wr_p,
				"center": Vector3(pc.x + (-10.0 if bi >= 4 else 0.0), ph + _rng.randf_range(1.4, 3.2), pc.z + (-6.0 if bi >= 4 else 0.0)),
				"radius": _rng.randf_range(4.2, 9.8),
				"angle": _rng.randf_range(0.0, TAU),
				"speed": _rng.randf_range(0.75, 1.35) * (1.0 if (bi % 2 == 0) else -1.0),
				"phase": _rng.randf_range(0.0, TAU),
				"bob_freq": 3.8,
				"bob_amp": 0.48,
				"flap_freq": 16.5,
				"flap_amp": 0.92,
			})
			butterfly_count += 1


func _build_crystal_fountain() -> void:
	var f_path := "res://assets/models/custom/crystal_fountain.glb"
	if not ResourceLoader.exists(f_path):
		return
	var f_ps: PackedScene = load(f_path)
	if f_ps == null:
		return

	var highland: Vector3 = GameConfig.POI_LOCATIONS[3]["pos"]
	var fx := highland.x + 0.0
	var fz := highland.z + 12.5
	var fy := _get_max_footprint_height(fx, fz, 2.20)

	fountain_node = Node3D.new()
	fountain_node.name = "HighlandCrystalFountain"
	fountain_node.position = Vector3(fx, fy, fz)
	add_child(fountain_node)
	_add_grounded_skirt(fountain_node, 2.52, 2.52, 0.04, Color(0.56, 0.57, 0.54), true, 12, 1.45, 0.95)

	var inst := f_ps.instantiate() as Node3D
	fountain_node.add_child(inst)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 2.35
	cyl.height = 1.6
	cs.shape = cyl
	cs.position = Vector3(0.0, 0.8, 0.0)
	sb.add_child(cs)
	fountain_node.add_child(sb)

	var light := OmniLight3D.new()
	light.position = Vector3(0.0, 2.8, 0.0)
	light.light_color = Color(0.24, 0.92, 1.0)
	light.light_energy = 2.4 if GameConfig.time_of_day == "twilight" else 1.5
	light.omni_range = 12.0
	fountain_node.add_child(light)

	var hum_st := AudioManager.get_stream("ambient_arcane_hum")
	if hum_st != null:
		var hum := AudioStreamPlayer3D.new()
		hum.name = "FountainHumAudio"
		hum.bus = AudioManager.BUS_AMBIENT
		hum.stream = hum_st
		hum.max_distance = 26.0
		hum.unit_size = 5.0
		hum.volume_db = -14.0
		hum.position = Vector3(0.0, 1.8, 0.0)
		fountain_node.add_child(hum)
		if DisplayServer.get_name() != "headless":
			hum.play()

	# Soft rising crystal spring water mist
	var mist := GPUParticles3D.new()
	mist.name = "FountainSpringMist"
	mist.position = Vector3(0.0, 1.5, 0.0)
	mist.amount = 28
	mist.lifetime = 2.6
	mist.preprocess = 1.0
	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pmat.emission_ring_radius = 1.35
	pmat.emission_ring_inner_radius = 0.25
	pmat.emission_ring_height = 0.35
	pmat.emission_ring_axis = Vector3.UP
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 32.0
	pmat.gravity = Vector3(0.0, -0.35, 0.0)
	pmat.initial_velocity_min = 0.8
	pmat.initial_velocity_max = 1.6
	pmat.scale_min = 0.5
	pmat.scale_max = 1.15
	mist.process_material = pmat

	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	grad.colors = PackedColorArray([Color(1, 1, 1, 0.9), Color(0.32, 0.94, 1.0, 0.55), Color(0.32, 0.94, 1.0, 0.0)])
	var rtex := GradientTexture2D.new()
	rtex.width = 24
	rtex.height = 24
	rtex.fill = GradientTexture2D.FILL_RADIAL
	rtex.fill_from = Vector2(0.5, 0.5)
	rtex.fill_to = Vector2(0.5, 0.0)
	rtex.gradient = grad
	var qm := QuadMesh.new()
	qm.size = Vector2(0.18, 0.18)
	var mmat := StandardMaterial3D.new()
	mmat.albedo_color = Color(0.45, 0.96, 1.0)
	mmat.albedo_texture = rtex
	mmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	qm.material = mmat
	mist.draw_pass_1 = qm
	mist.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fountain_node.add_child(mist)


func _build_poi_monuments() -> void:
	# 1. Crown Forge Royal Chicken Sovereign Monument (South Courtyard Plaza)
	var mon_path := "res://assets/models/custom/mythic_statue_hero.glb"
	if ResourceLoader.exists(mon_path):
		var m_ps: PackedScene = load(mon_path)
		if m_ps != null:
			var crown: Vector3 = GameConfig.POI_LOCATIONS[0]["pos"]
			var mx := crown.x
			var mz := crown.z + 13.5
			var my := TerrainMath.get_height(mx, mz)
			crown_monument_node = Node3D.new()
			crown_monument_node.name = "CrownRoyalMonument"
			crown_monument_node.position = Vector3(mx, my - 0.04, mz)
			add_child(crown_monument_node)

			var inst := m_ps.instantiate() as Node3D
			crown_monument_node.add_child(inst)

			var sb := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var cyl := CylinderShape3D.new()
			cyl.radius = 1.90
			cyl.height = 3.2
			cs.shape = cyl
			cs.position = Vector3(0.0, 1.6, 0.0)
			sb.add_child(cs)
			crown_monument_node.add_child(sb)

			var light := OmniLight3D.new()
			light.position = Vector3(0.0, 3.2, 0.0)
			light.light_color = Color(0.95, 0.88, 0.45)
			light.light_energy = 2.6 if GameConfig.time_of_day == "twilight" else 1.4
			light.omni_range = 14.0
			crown_monument_node.add_child(light)

	# 2. Timber Forge Wind Crystal Spire (South Plaza)
	var sp_path := "res://assets/models/custom/wind_crystal_spire.glb"
	if ResourceLoader.exists(sp_path):
		var sp_ps: PackedScene = load(sp_path)
		if sp_ps != null:
			var timber: Vector3 = GameConfig.POI_LOCATIONS[1]["pos"]
			var sx := timber.x
			var sz := timber.z + 12.5
			var sy := TerrainMath.get_height(sx, sz)
			wind_spire_node = Node3D.new()
			wind_spire_node.name = "TimberWindSpire"
			wind_spire_node.position = Vector3(sx, sy - 0.04, sz)
			add_child(wind_spire_node)

			var sp_inst := sp_ps.instantiate() as Node3D
			wind_spire_node.add_child(sp_inst)

			var s_sb := StaticBody3D.new()
			var s_cs := CollisionShape3D.new()
			var s_cyl := CylinderShape3D.new()
			s_cyl.radius = 1.50
			s_cyl.height = 3.6
			s_cs.shape = s_cyl
			s_cs.position = Vector3(0.0, 1.8, 0.0)
			s_sb.add_child(s_cs)
			wind_spire_node.add_child(s_sb)

			var s_light := OmniLight3D.new()
			s_light.position = Vector3(0.0, 2.7, 0.0)
			s_light.light_color = Color(0.20, 0.96, 0.72)
			s_light.light_energy = 2.5 if GameConfig.time_of_day == "twilight" else 1.3
			s_light.omni_range = 13.0
			wind_spire_node.add_child(s_light)


func _build_poi_signposts() -> void:
	var sp_path := "res://assets/models/custom/poi_signpost_lantern.glb"
	if not ResourceLoader.exists(sp_path):
		return
	var ps: PackedScene = load(sp_path)
	if ps == null:
		return

	var sign_root := Node3D.new()
	sign_root.name = "POISignposts"
	add_child(sign_root)
	signpost_count = 0

	var specs := [
		{"pos": Vector3(14.5, 0.0, -28.0), "rot": 22.0, "txt": "⬆ Timber  •  Sunstone ➡"},
		{"pos": Vector3(-34.0, 0.0, -46.0), "rot": -40.0, "txt": "⬆ Timber Mill  •  Crown ⬇"},
		{"pos": Vector3(44.0, 0.0, -28.0), "rot": 62.0, "txt": "➡ Sunstone Keep  •  Crown ⬅"},
		{"pos": Vector3(-25.0, 0.0, 48.0), "rot": 155.0, "txt": "⬇ Highland Abbey  •  ป่าวิญญาณ 🌲"},
		{"pos": Vector3(68.0, 0.0, 22.0), "rot": -58.0, "txt": "⬇ Oasis Bazaar Forge  •  ตลาดโอเอซิส ☀️"},
	]
	var is_dark := (GameConfig.time_of_day == "twilight" or GameConfig.time_of_day == "sunset")
	for idx in range(specs.size()):
		var spec: Dictionary = specs[idx]
		var p: Vector3 = spec["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.z)
		var holder := Node3D.new()
		holder.name = "POISignpost_%d" % idx
		holder.position = Vector3(p.x, gy - 0.04, p.z)
		holder.rotation_degrees = Vector3(0.0, float(spec["rot"]), 0.0)
		sign_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = 0.36
		cyl.height = 2.6
		cs.shape = cyl
		cs.position = Vector3(0.0, 1.3, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(0.66, 2.24, 0.0)
		lgt.light_color = Color(1.0, 0.78, 0.32)
		lgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else (1.9 if is_dark else 0.85)
		lgt.omni_range = 13.5
		holder.add_child(lgt)

		var lbl := Label3D.new()
		lbl.text = String(spec["txt"])
		lbl.font_size = 26
		lbl.outline_size = 6
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.position = Vector3(0.0, 3.45, 0.0)
		lbl.modulate = Color(1.0, 0.92, 0.62)
		holder.add_child(lbl)
		signpost_count += 1


func _build_campfire_outposts() -> void:
	var cp_path := "res://assets/models/custom/fantasy_campfire_outpost.glb"
	if not ResourceLoader.exists(cp_path):
		return
	var ps: PackedScene = load(cp_path)
	if ps == null:
		return

	var out_root := Node3D.new()
	out_root.name = "CampfireOutposts"
	add_child(out_root)
	outpost_count = 0

	var locs := [
		{"pos": Vector3(22.0, 0.0, 20.0), "rot": -28.0},
		{"pos": Vector3(-48.0, 0.0, -12.0), "rot": 42.0},
		{"pos": Vector3(24.0, 0.0, 62.0), "rot": 125.0},
	]
	var fire_st := AudioManager.get_stream("ambient_forge_fire")
	for idx in range(locs.size()):
		var p: Vector3 = locs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.z)
		var holder := Node3D.new()
		holder.name = "CampfireOutpost_%d" % idx
		holder.position = Vector3(p.x, gy - 0.04, p.z)
		holder.rotation_degrees = Vector3(0.0, float(locs[idx]["rot"]), 0.0)
		out_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)
		_add_grounded_skirt(holder, 2.05, 1.45, 0.02, Color(0.48, 0.49, 0.41), true, 10, 0.95, 0.85)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = 1.05
		cyl.height = 1.6
		cs.shape = cyl
		cs.position = Vector3(0.0, 0.8, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var flgt := OmniLight3D.new()
		flgt.position = Vector3(0.0, 1.35, 0.0)
		flgt.light_color = Color(1.0, 0.56, 0.18)
		flgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else (2.2 if GameConfig.time_of_day == "sunset" else 1.2)
		flgt.omni_range = 14.0
		holder.add_child(flgt)

		# Cozy rising warm campfire sparks
		var sparks := GPUParticles3D.new()
		sparks.position = Vector3(0.0, 0.55, 0.0)
		sparks.amount = 18
		sparks.lifetime = 2.0
		sparks.preprocess = 0.8
		var pmat := ParticleProcessMaterial.new()
		pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
		pmat.emission_sphere_radius = 0.32
		pmat.direction = Vector3(0.0, 1.0, 0.0)
		pmat.spread = 22.0
		pmat.gravity = Vector3(0.0, 0.35, 0.0)
		pmat.initial_velocity_min = 0.8
		pmat.initial_velocity_max = 1.6
		pmat.scale_min = 0.45
		pmat.scale_max = 0.95
		sparks.process_material = pmat
		var sm := SphereMesh.new()
		sm.radius = 0.055
		sm.height = 0.11
		var emat := StandardMaterial3D.new()
		emat.albedo_color = Color(1.0, 0.68, 0.22)
		emat.emission_enabled = true
		emat.emission = Color(1.0, 0.52, 0.12)
		emat.emission_energy_multiplier = 3.6
		emat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = emat
		sparks.draw_pass_1 = sm
		sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(sparks)

		if fire_st != null:
			var a3 := AudioStreamPlayer3D.new()
			a3.name = "CampfireCrackleAudio"
			a3.bus = AudioManager.BUS_AMBIENT
			a3.stream = fire_st
			a3.max_distance = 18.0
			a3.unit_size = 3.5
			a3.volume_db = -16.0
			a3.position = Vector3(0.0, 0.8, 0.0)
			holder.add_child(a3)
			if DisplayServer.get_name() != "headless":
				a3.play()

		_apply_visibility_range_recursive(holder, 210.0, 32.0)
		outpost_count += 1


func _build_adventurer_tents() -> void:
	var tn_path := "res://assets/models/custom/fantasy_adventurer_tent.glb"
	if not ResourceLoader.exists(tn_path):
		return
	var ps: PackedScene = load(tn_path)
	if ps == null:
		return

	var tn_root := Node3D.new()
	tn_root.name = "RoyalAdventurerTents"
	add_child(tn_root)
	tent_count = 0

	# Paired neatly beside our 3 Campfire Outposts to form living fantasy roadside camps!
	var spots := [
		{"pos": Vector2(25.2, 22.8), "rot": -138.0},
		{"pos": Vector2(-52.5, -15.5), "rot": 48.0},
		{"pos": Vector2(28.5, 65.0), "rot": -145.0},
	]
	for idx in range(spots.size()):
		var p: Vector2 = spots[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "AdventurerTent_%d" % idx
		holder.position = Vector3(p.x, gy - 0.04, p.y)
		holder.rotation_degrees = Vector3(0.0, float(spots[idx]["rot"]), 0.0)
		tn_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)

		# Deep mossy-stone ground skirt dynamically descending below hillside slope so tents NEVER float!
		_add_grounded_skirt(holder, 2.15, 2.15, 0.03, Color(0.48, 0.50, 0.41), true, 8, 1.15, 0.95)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = 1.95
		cyl.height = 2.8
		cs.shape = cyl
		cs.position = Vector3(0.0, 1.4, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		_apply_visibility_range_recursive(holder, 210.0, 32.0)
		tent_count += 1


func _build_windmill_towers() -> void:
	var wm_path := "res://assets/models/custom/fantasy_windmill_tower.glb"
	if not ResourceLoader.exists(wm_path):
		return
	var ps: PackedScene = load(wm_path)
	if ps == null:
		return

	var wm_root := Node3D.new()
	wm_root.name = "FantasyWindmillTowers"
	add_child(wm_root)
	_windmill_sails.clear()
	windmill_count = 0

	# 2 scenic animated Windmill Towers overlooking Timber Ridge & Eastern Camp Valley!
	var specs := [
		{"pos": Vector2(46.0, 13.5), "rot": -35.0},
		{"pos": Vector2(-62.0, -104.0), "rot": 24.0},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "WindmillTower_%d" % idx
		holder.position = Vector3(p.x, gy - 0.08, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		wm_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)
		var sails := inst.find_child("WindmillSails", true, false) as Node3D
		if sails != null:
			_windmill_sails.append(sails)

		# Deep warm-stone foundation skirt dynamically reaching below steep alpine hillside!
		_add_grounded_skirt(holder, 2.45, 2.45, 0.05, Color(0.54, 0.51, 0.44), true, 12, 1.75, 1.10)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = 2.35
		cyl.height = 7.6
		cs.shape = cyl
		cs.position = Vector3(0.0, 3.8, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(0.0, 4.4, 2.5)
		lgt.light_color = Color(1.0, 0.80, 0.34)
		lgt.light_energy = 2.2 if GameConfig.time_of_day == "twilight" else 1.1
		lgt.omni_range = 14.0
		holder.add_child(lgt)

		windmill_count += 1


func _build_coastal_lighthouse() -> void:
	var lh_path := "res://assets/models/custom/crystal_lighthouse_tower.glb"
	if not ResourceLoader.exists(lh_path):
		return
	var ps: PackedScene = load(lh_path)
	if ps == null:
		return

	# Dramatic southwestern coastal cliff overlooking the ocean near Highland Forge!
	var lh_dir := Vector2(-134.0, 74.0).normalized()
	var lh_shore_r := 412.0
	for step_i in range(65):
		var cand_r := 350.0 + float(step_i) * 2.0
		var cand_p := lh_dir * cand_r
		if TerrainMath.get_height(cand_p.x, cand_p.y) <= GameConfig.WATER_LEVEL + 0.62:
			lh_shore_r = cand_r - 1.5
			break
	var lx := lh_dir.x * (lh_shore_r - 40.0)
	var lz := lh_dir.y * (lh_shore_r - 40.0)
	var ly := maxf(TerrainMath.get_height(lx, lz), GameConfig.WATER_LEVEL + 2.2)

	lighthouse_node = Node3D.new()
	lighthouse_node.name = "CoastalCrystalLighthouse"
	lighthouse_node.position = Vector3(lx, ly - 0.12, lz)
	lighthouse_node.rotation_degrees = Vector3(0.0, 28.0, 0.0)
	add_child(lighthouse_node)

	var inst := ps.instantiate() as Node3D
	lighthouse_node.add_child(inst)
	_lighthouse_beacon = inst.find_child("LighthouseBeacon", true, false) as Node3D

	# Rotating twin Ghibli painterly sea-sky beacon light cones sweeping gracefully across the coastal waves!
	if _lighthouse_beacon != null:
		var is_night := (GameConfig.time_of_day == "twilight")
		var beam_shader_mat: ShaderMaterial = null
		var beam_std_mat: StandardMaterial3D = null
		if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_ribbon.gdshader"):
			beam_shader_mat = ShaderMaterial.new()
			beam_shader_mat.shader = load("res://shaders/ghibli_vfx_ribbon.gdshader") as Shader
			beam_shader_mat.set_shader_parameter("color_core", Color(0.92, 0.98, 1.0, 1.0))
			beam_shader_mat.set_shader_parameter("color_edge", Color(0.32, 0.88, 0.98, 0.34 if is_night else 0.22))
			beam_shader_mat.set_shader_parameter("color_accent", Color(0.72, 0.96, 0.88, 1.0))
			beam_shader_mat.set_shader_parameter("scroll_speed", 0.75)
			beam_shader_mat.set_shader_parameter("brush_freq", 4.0)
			beam_shader_mat.set_shader_parameter("erosion", 0.14)
			beam_shader_mat.set_shader_parameter("taper_head", 0.05)
			beam_shader_mat.set_shader_parameter("taper_tail", 0.38)
			beam_shader_mat.set_shader_parameter("emission_boost", 1.35 if is_night else 0.95)
		else:
			beam_std_mat = StandardMaterial3D.new()
			beam_std_mat.albedo_color = Color(0.22, 0.90, 1.0, 0.10 if is_night else 0.055)
			beam_std_mat.emission_enabled = true
			beam_std_mat.emission = Color(0.20, 0.90, 1.0)
			beam_std_mat.emission_energy_multiplier = 1.15 if is_night else 0.55
			beam_std_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			beam_std_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
			beam_std_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			beam_std_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		for sgn in [-1.0, 1.0]:
			var cone := CylinderMesh.new()
			cone.top_radius = 0.20
			cone.bottom_radius = 1.20
			cone.height = 13.0
			cone.radial_segments = 16
			cone.cap_top = false
			cone.cap_bottom = false
			if beam_std_mat != null:
				cone.material = beam_std_mat
			var bmi := MeshInstance3D.new()
			bmi.name = "BeaconBeam_%d" % (0 if sgn < 0.0 else 1)
			bmi.mesh = cone
			if beam_shader_mat != null:
				bmi.material_override = beam_shader_mat
			bmi.position = Vector3(sgn * 6.7, -0.45, 0.0)
			bmi.rotation_degrees = Vector3(0.0, 0.0, sgn * 86.0)
			bmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_lighthouse_beacon.add_child(bmi)

	# Deep mossy cliffstone foundation cylinder so tower stands rock-solid above coastal slope/waves
	var cliff_mat := StandardMaterial3D.new()
	cliff_mat.albedo_color = Color(0.45, 0.48, 0.44)
	cliff_mat.roughness = 0.88
	var cm := CylinderMesh.new()
	cm.top_radius = 3.35
	cm.bottom_radius = 4.35
	cm.height = 5.2
	cm.radial_segments = 12
	cm.material = cliff_mat
	var cmi := MeshInstance3D.new()
	cmi.mesh = cm
	cmi.position = Vector3(0.0, -2.55, 0.0)
	lighthouse_node.add_child(cmi)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 2.95
	cyl.height = 12.0
	cs.shape = cyl
	cs.position = Vector3(0.0, 6.0, 0.0)
	sb.add_child(cs)
	lighthouse_node.add_child(sb)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 9.7, 0.0)
	lgt.light_color = Color(0.28, 0.94, 1.0)
	lgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
	lgt.omni_range = 28.0
	lighthouse_node.add_child(lgt)


func _build_coastal_harbor() -> void:
	var pier_path := "res://assets/models/custom/harbor_wooden_pier.glb"
	var boat_path := "res://assets/models/custom/fantasy_harbor_sailboat.glb"
	if not ResourceLoader.exists(pier_path) or not ResourceLoader.exists(boat_path):
		return
	var pier_ps: PackedScene = load(pier_path)
	var boat_ps: PackedScene = load(boat_path)
	if pier_ps == null or boat_ps == null:
		return

	# Find the exact western-south cove shoreline directly seaward of Coastal Crystal Lighthouse (-134, 74)!
	var out_dir := Vector2(-134.0, 74.0).normalized()
	var right_dir := Vector2(-out_dir.y, out_dir.x)
	var shore_r := 412.0
	for step_i in range(70):
		var cand_r := 355.0 + float(step_i) * 2.0
		var cand_p := out_dir * cand_r
		if TerrainMath.get_height(cand_p.x, cand_p.y) <= GameConfig.WATER_LEVEL + 0.62:
			shore_r = cand_r - 1.5
			break

	var pier_2d := out_dir * shore_r
	var pier_y := GameConfig.WATER_LEVEL + 0.68
	var yaw_sea := atan2(-out_dir.x, -out_dir.y)

	harbor_pier_node = Node3D.new()
	harbor_pier_node.name = "CoastalHarborPier"
	harbor_pier_node.position = Vector3(pier_2d.x, pier_y, pier_2d.y)
	harbor_pier_node.rotation = Vector3(0.0, yaw_sea, 0.0)
	add_child(harbor_pier_node)

	var pier_inst := pier_ps.instantiate() as Node3D
	harbor_pier_node.add_child(pier_inst)

	# Walkable solid wooden dock deck collider extending along local -Z (0 .. -11.5m)
	var psb := StaticBody3D.new()
	var pcs := CollisionShape3D.new()
	var pbox := BoxShape3D.new()
	pbox.size = Vector3(3.45, 0.45, 11.5)
	pcs.shape = pbox
	pcs.position = Vector3(0.0, -0.18, -5.75)
	psb.add_child(pcs)
	harbor_pier_node.add_child(psb)

	var pier_lgt := OmniLight3D.new()
	pier_lgt.position = Vector3(-0.65, 3.05, -10.95)
	pier_lgt.light_color = Color(1.0, 0.76, 0.28)
	pier_lgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.5
	pier_lgt.omni_range = 16.0
	harbor_pier_node.add_child(pier_lgt)

	# Spatial gentle coastal ocean waves ambient audio along the harbor pier!
	var wave_st := AudioManager.get_stream("ambient_ocean_waves")
	if wave_st != null:
		var wa3 := AudioStreamPlayer3D.new()
		wa3.name = "OceanWavesAudio"
		wa3.bus = AudioManager.BUS_AMBIENT
		wa3.stream = wave_st
		wa3.max_distance = 58.0
		wa3.unit_size = 11.0
		wa3.volume_db = -11.5
		wa3.position = Vector3(0.0, 1.2, -7.5)
		harbor_pier_node.add_child(wa3)
		if DisplayServer.get_name() != "headless":
			wa3.play()

	# Moored Royal Fantasy Harbor Sailboat bobbing gracefully beside the open boarding bay!
	var boat_2d := pier_2d + out_dir * 8.6 + right_dir * 4.2
	_harbor_boat_base_y = GameConfig.WATER_LEVEL + 0.14
	harbor_boat_node = Node3D.new()
	harbor_boat_node.name = "RoyalHarborSailboat"
	harbor_boat_node.position = Vector3(boat_2d.x, _harbor_boat_base_y, boat_2d.y)
	harbor_boat_node.rotation = Vector3(0.0, yaw_sea + 0.24, 0.0)
	add_child(harbor_boat_node)

	var boat_inst := boat_ps.instantiate() as Node3D
	harbor_boat_node.add_child(boat_inst)

	var bsb := StaticBody3D.new()
	var bcs := CollisionShape3D.new()
	var bbox := BoxShape3D.new()
	bbox.size = Vector3(2.8, 2.2, 6.8)
	bcs.shape = bbox
	bcs.position = Vector3(0.0, 1.0, 0.0)
	bsb.add_child(bcs)
	harbor_boat_node.add_child(bsb)

	var blgt := OmniLight3D.new()
	blgt.position = Vector3(0.0, 2.85, 3.2)
	blgt.light_color = Color(1.0, 0.78, 0.30)
	blgt.light_energy = 2.6 if GameConfig.time_of_day == "twilight" else 1.2
	blgt.omni_range = 14.0
	harbor_boat_node.add_child(blgt)


func _build_seaside_bakery() -> void:
	# Round 53 Enterable Mini-POIs Phase 2: Kiki's Seaside Bakery upgraded to a full Enterable Building (>=12m clear of Lighthouse & Harbor!)
	var bx := TerrainMath.KIKI_BAKERY_POS.x
	var bz := TerrainMath.KIKI_BAKERY_POS.y
	var by := maxf(TerrainMath.get_height(bx, bz), GameConfig.WATER_LEVEL + 2.0)

	var ent_bakery := _place_enterable_hero_building("kiki_bakery", self, Vector3(bx, by, bz), 56.0, 1.28, true)
	if ent_bakery != null:
		seaside_bakery_node = ent_bakery
		seaside_bakery_node.set_meta("seaside_bakery", true)
		# Deep stone foundation skirt strictly below scaled GLB AABB y=-0.704 so doorways, stairs & sculpted plinth never z-fight
		var skirt_m := BoxMesh.new()
		skirt_m.size = Vector3(8.2 * 1.28, 2.2, 7.2 * 1.28)
		var skirt_mat := StandardMaterial3D.new()
		skirt_mat.albedo_color = Color(0.56, 0.53, 0.48)
		skirt_mat.roughness = 0.88
		skirt_m.material = skirt_mat
		var sk_mi := MeshInstance3D.new()
		sk_mi.mesh = skirt_m
		sk_mi.material_override = skirt_mat
		sk_mi.position = Vector3(0.0, -1.82, 0.0)
		seaside_bakery_node.add_child(sk_mi)
	else:
		var bk_path := "res://assets/models/custom/ghibli_seaside_bakery.glb"
		if not ResourceLoader.exists(bk_path):
			return
		var ps: PackedScene = load(bk_path)
		if ps == null:
			return
		seaside_bakery_node = Node3D.new()
		seaside_bakery_node.name = "KikiSeasideBakery"
		seaside_bakery_node.position = Vector3(bx, by - 0.12, bz)
		seaside_bakery_node.rotation_degrees = Vector3(0.0, 56.0, 0.0)
		add_child(seaside_bakery_node)

		var inst := ps.instantiate() as Node3D
		inst.scale = Vector3.ONE * 1.15
		seaside_bakery_node.add_child(inst)

		var skirt_m2 := BoxMesh.new()
		skirt_m2.size = Vector3(7.4, 2.2, 5.9)
		var skirt_mat2 := StandardMaterial3D.new()
		skirt_mat2.albedo_color = Color(0.56, 0.53, 0.48)
		skirt_mat2.roughness = 0.88
		skirt_m2.material = skirt_mat2
		var sk_mi2 := MeshInstance3D.new()
		sk_mi2.mesh = skirt_m2
		sk_mi2.position = Vector3(0.0, -0.95, 0.0)
		seaside_bakery_node.add_child(sk_mi2)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bshape := BoxShape3D.new()
		bshape.size = Vector3(6.9, 5.4, 5.4)
		cs.shape = bshape
		cs.position = Vector3(0.0, 2.6, 0.0)
		sb.add_child(cs)
		seaside_bakery_node.add_child(sb)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(-0.6, 2.4, 3.6)
		lgt.light_color = Color(1.0, 0.84, 0.46)
		lgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.5
		lgt.omni_range = 16.0
		seaside_bakery_node.add_child(lgt)

	# Cozy white Ghibli chimney smoke puffs drifting upward from the brick oven!
	var smk := GPUParticles3D.new()
	smk.name = "BakeryChimneySmoke"
	smk.position = Vector3(2.15 * 1.28, 7.15 * 1.28, -0.95 * 1.28)
	smk.amount = 16
	smk.lifetime = 3.8
	smk.preprocess = 1.4
	var spm := ParticleProcessMaterial.new()
	spm.direction = Vector3(0.25, 1.0, -0.15)
	spm.spread = 16.0
	spm.gravity = Vector3(0.15, 0.25, 0.0)
	spm.initial_velocity_min = 0.85
	spm.initial_velocity_max = 1.45
	spm.scale_min = 0.65
	spm.scale_max = 1.45
	smk.process_material = spm
	var s_mesh := SphereMesh.new()
	s_mesh.radius = 0.34
	s_mesh.height = 0.68
	s_mesh.radial_segments = 10
	s_mesh.rings = 6
	var s_mat := StandardMaterial3D.new()
	s_mat.albedo_color = Color(0.98, 0.96, 0.92, 0.56)
	s_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s_mat.roughness = 0.92
	s_mesh.material = s_mat
	smk.draw_pass_1 = s_mesh
	smk.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	seaside_bakery_node.add_child(smk)


func _build_spirit_bathhouse_arch() -> void:
	# Round 37: Grand Spirit Bathhouse Crimson Lantern Arch overlooking the Eastern-Southeast Meadow!
	var arch_path := "res://assets/models/custom/ghibli_spirit_bathhouse_arch.glb"
	if not ResourceLoader.exists(arch_path):
		return
	var ps: PackedScene = load(arch_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var ax := 126.0 * ws
	var az := 22.0 * ws
	var ay := TerrainMath.get_height(ax, az)
	if ay < GameConfig.WATER_LEVEL + 0.85 or TerrainMath.get_river_weight(ax, az) >= 0.15:
		var found_dry := false
		for rad_m in [12.0, 22.0, 34.0, 48.0]:
			for step_i in range(12):
				var ang: float = TAU * float(step_i) / 12.0
				var cx: float = ax + cos(ang) * float(rad_m)
				var cz: float = az + sin(ang) * float(rad_m)
				var cy: float = TerrainMath.get_height(cx, cz)
				if cy >= GameConfig.WATER_LEVEL + 0.85 and TerrainMath.get_river_weight(cx, cz) < 0.15:
					ax = cx
					az = cz
					ay = cy
					found_dry = true
					break
			if found_dry:
				break
	bathhouse_arch_node = Node3D.new()
	bathhouse_arch_node.name = "SpiritBathhouseArch"
	bathhouse_arch_node.position = Vector3(ax, ay - 0.10, az)
	bathhouse_arch_node.rotation_degrees = Vector3(0.0, -68.0, 0.0)
	add_child(bathhouse_arch_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.15
	bathhouse_arch_node.add_child(inst)

	# Deep carved stone pillar foundation pedestals so the hillside bathhouse arch NEVER floats!
	var bh_min_gy: float = _sample_min_footprint_ground_y(bathhouse_arch_node, 4.95, 1.65)
	var bh_ped_top: float = 0.12
	var bh_ped_bot: float = minf(-1.45, (bh_min_gy - bathhouse_arch_node.position.y) - 1.05)
	var bh_ped_h: float = maxf(1.60, bh_ped_top - bh_ped_bot)
	var bh_ped_mat := StandardMaterial3D.new()
	bh_ped_mat.albedo_color = Color(0.46, 0.44, 0.42)
	bh_ped_mat.roughness = 0.88
	for sgn_p in [-1.0, 1.0]:
		var bp_m := BoxMesh.new()
		bp_m.size = Vector3(2.15, bh_ped_h, 2.15)
		bp_m.material = bh_ped_mat
		var bp_mi := MeshInstance3D.new()
		bp_mi.name = "BathhouseArchPedestal_%d" % (0 if sgn_p < 0.0 else 1)
		bp_mi.mesh = bp_m
		bp_mi.material_override = bh_ped_mat
		bp_mi.position = Vector3(sgn_p * 3.05, bh_ped_top - bh_ped_h * 0.5, 0.0)
		bathhouse_arch_node.add_child(bp_mi)

	# Side pillar collisions ONLY (center 4.6m archway stays wide open so heroes & mounted knights ride right through!)
	for sgn in [-1.0, 1.0]:
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bshape := BoxShape3D.new()
		bshape.size = Vector3(1.55, 4.8, 1.55)
		cs.shape = bshape
		cs.position = Vector3(sgn * 2.95, 2.3, 0.0)
		sb.add_child(cs)
		bathhouse_arch_node.add_child(sb)

		# Twin warm golden bathhouse lantern OmniLight3Ds glowing under the crimson eaves!
		var lgt := OmniLight3D.new()
		lgt.position = Vector3(sgn * 4.05, 3.65, 0.0)
		lgt.light_color = Color(1.0, 0.74, 0.34)
		lgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 1.8
		lgt.omni_range = 17.0
		bathhouse_arch_node.add_child(lgt)

	# Drifting golden-cream Ghibli Spirit Paper Embers swirling gently beneath the bathhouse arch!
	var sp := GPUParticles3D.new()
	sp.name = "BathhouseSpiritParticles"
	sp.position = Vector3(0.0, 2.4, 0.0)
	sp.amount = 22
	sp.lifetime = 3.6
	sp.preprocess = 1.2
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(3.4, 1.8, 1.4)
	pm.direction = Vector3(0.0, 1.0, 0.0)
	pm.spread = 38.0
	pm.gravity = Vector3(0.0, 0.18, 0.0)
	pm.initial_velocity_min = 0.25
	pm.initial_velocity_max = 0.72
	pm.scale_min = 0.7
	pm.scale_max = 1.35
	sp.process_material = pm
	var pm_mesh := BoxMesh.new()
	pm_mesh.size = Vector3(0.14, 0.02, 0.18)
	var pm_mat := StandardMaterial3D.new()
	pm_mat.albedo_color = Color(1.0, 0.96, 0.84, 0.90)
	pm_mat.emission_enabled = true
	pm_mat.emission = Color(1.0, 0.84, 0.44)
	pm_mat.emission_energy_multiplier = 2.0
	pm_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pm_mesh.material = pm_mat
	sp.draw_pass_1 = pm_mesh
	sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bathhouse_arch_node.add_child(sp)


func _build_onsen_hot_spring() -> void:
	# Round 38: Cozy Mossy Boulder Yuzu Onsen Hot Spring Pool tucked peacefully beside the Spirit Bathhouse Arch!
	var onsen_path := "res://assets/models/custom/ghibli_onsen_hot_spring.glb"
	if not ResourceLoader.exists(onsen_path):
		return
	var ps: PackedScene = load(onsen_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var ox := 132.0 * ws
	var oz := 4.0 * ws
	var oy := TerrainMath.get_height(ox, oz)
	onsen_pool_node = Node3D.new()
	onsen_pool_node.name = "YuzuOnsenHotSpring"
	onsen_pool_node.position = Vector3(ox, oy - 0.18, oz)
	onsen_pool_node.rotation_degrees = Vector3(0.0, -52.0, 0.0)
	add_child(onsen_pool_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.15
	onsen_pool_node.add_child(inst)

	# Grounded stone apron beneath the pool so boulders never float on eastern hillside slopes
	var base_m := CylinderMesh.new()
	base_m.top_radius = 4.35
	base_m.bottom_radius = 4.85
	base_m.height = 1.6
	base_m.radial_segments = 24
	var base_mat := StandardMaterial3D.new()
	base_mat.albedo_color = Color(0.42, 0.44, 0.40)
	base_mat.roughness = 0.90
	base_m.material = base_mat
	var bmi := MeshInstance3D.new()
	bmi.mesh = base_m
	bmi.position = Vector3(0.0, -0.68, 0.0)
	onsen_pool_node.add_child(bmi)

	# Warm turquoise glowing hot-spring mineral water reflection light
	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 1.35, 0.0)
	lgt.light_color = Color(0.40, 0.92, 0.95)
	lgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.25
	lgt.omni_range = 14.0
	onsen_pool_node.add_child(lgt)

	# Billowing soft white Ghibli Onsen Steam Clouds drifting upward from the warm Yuzu mineral water!
	var stm := GPUParticles3D.new()
	stm.name = "OnsenSteamParticles"
	stm.position = Vector3(0.0, 0.65, 0.0)
	stm.amount = 24
	stm.lifetime = 3.8
	stm.preprocess = 1.4
	var spm := ParticleProcessMaterial.new()
	spm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	spm.emission_ring_radius = 2.45
	spm.emission_ring_inner_radius = 0.35
	spm.emission_ring_height = 0.25
	spm.emission_ring_axis = Vector3.UP
	spm.direction = Vector3(0.0, 1.0, 0.0)
	spm.spread = 22.0
	spm.gravity = Vector3(0.05, 0.22, 0.0)
	spm.initial_velocity_min = 0.45
	spm.initial_velocity_max = 0.95
	spm.scale_min = 0.70
	spm.scale_max = 1.45
	stm.process_material = spm
	stm.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD
	var s_mesh := QuadMesh.new()
	s_mesh.size = Vector2(0.92, 0.92)
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		var s_smat := ShaderMaterial.new()
		s_smat.shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
		s_smat.set_shader_parameter("color_highlight", Color(1.0, 1.0, 1.0, 1.0))
		s_smat.set_shader_parameter("color_mid", Color(0.92, 0.97, 1.0, 0.30))
		s_smat.set_shader_parameter("color_shadow", Color(0.76, 0.88, 0.96, 0.24))
		s_smat.set_shader_parameter("rim_color", Color(1.0, 1.0, 1.0, 0.72))
		s_smat.set_shader_parameter("dissolve", 0.46)
		s_smat.set_shader_parameter("alpha_fade", 0.68)
		s_smat.set_shader_parameter("puff_displacement", 0.04)
		s_smat.set_shader_parameter("noise_scale", 3.1)
		s_smat.set_shader_parameter("scroll_speed", 0.85)
		s_smat.set_shader_parameter("edge_softness", 0.08)
		s_smat.set_shader_parameter("emission_boost", 1.05)
		s_mesh.material = s_smat
	else:
		var s_mat := StandardMaterial3D.new()
		s_mat.albedo_color = Color(0.96, 0.99, 1.0, 0.34)
		s_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		s_mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
		s_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		s_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		s_mesh.material = s_mat
	stm.draw_pass_1 = s_mesh
	stm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	onsen_pool_node.add_child(stm)


func _build_bathhouse_annex() -> void:
	# Round 53 Enterable Mini-POIs Phase 2: Spirit Onsen Bathhouse Annex (>=22m clear of Bathhouse Arch & Onsen Pool!)
	var ax := TerrainMath.BATHHOUSE_ANNEX_POS.x
	var az := TerrainMath.BATHHOUSE_ANNEX_POS.y
	var ay := maxf(TerrainMath.get_height(ax, az), GameConfig.WATER_LEVEL + 2.0)
	var ent_bath := _place_enterable_hero_building("bathhouse_pavilion", self, Vector3(ax, ay, az), -62.0, 1.28, true)
	if ent_bath == null:
		return
	bathhouse_annex_node = ent_bath
	bathhouse_annex_node.set_meta("bathhouse_annex", true)

	# Grounded masonry plinth strictly below scaled GLB AABB y=-0.704 so doorways & sculpted foundation stay 100% crisp
	var skirt_m := BoxMesh.new()
	skirt_m.size = Vector3(8.7 * 1.28, 2.2, 7.9 * 1.28)
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.46, 0.42, 0.39)
	skirt_mat.roughness = 0.88
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -1.82, 0.0)
	bathhouse_annex_node.add_child(sk_mi)

	# Gentle rising crimson-gold lantern steam wisp above bathhouse eaves
	var st_gp := GPUParticles3D.new()
	st_gp.name = "BathhouseAnnexSteam"
	st_gp.position = Vector3(0.0, 5.2 * 1.28, -1.2 * 1.28)
	st_gp.amount = 14
	st_gp.lifetime = 3.4
	st_gp.preprocess = 1.0
	var spm := ParticleProcessMaterial.new()
	spm.direction = Vector3(0.0, 1.0, 0.0)
	spm.spread = 20.0
	spm.gravity = Vector3(0.0, 0.25, 0.0)
	spm.initial_velocity_min = 0.55
	spm.initial_velocity_max = 1.15
	spm.scale_min = 0.60
	spm.scale_max = 1.35
	st_gp.process_material = spm
	var s_mesh := SphereMesh.new()
	s_mesh.radius = 0.32
	s_mesh.height = 0.64
	s_mesh.radial_segments = 10
	s_mesh.rings = 6
	var s_mat := StandardMaterial3D.new()
	s_mat.albedo_color = Color(0.98, 0.96, 0.92, 0.42)
	s_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s_mat.roughness = 0.92
	s_mesh.material = s_mat
	st_gp.draw_pass_1 = s_mesh
	st_gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bathhouse_annex_node.add_child(st_gp)


func _build_forest_stag_clearing() -> void:
	# Round 39: Sacred Mossy Blossom Ring Clearing for World Boss #2 (Celestial Forest Spirit Stag)
	var ws := GameConfig.WORLD_SCALE
	var sx := -72.0 * ws
	var sz := -32.0 * ws
	var sy := TerrainMath.get_height(sx, sz)
	forest_stag_altar_pos = Vector3(sx, sy + 0.10, sz)
	var clr := Node3D.new()
	clr.name = "ForestStagClearing"
	clr.position = Vector3(sx, sy - 0.05, sz)
	add_child(clr)

	var dais_m := CylinderMesh.new()
	dais_m.top_radius = 4.6
	dais_m.bottom_radius = 5.2
	dais_m.height = 0.75
	dais_m.radial_segments = 16
	var d_mat := StandardMaterial3D.new()
	d_mat.albedo_color = Color(0.30, 0.46, 0.34)
	d_mat.roughness = 0.86
	dais_m.material = d_mat
	var dmi := MeshInstance3D.new()
	dmi.mesh = dais_m
	dmi.position = Vector3(0.0, -0.22, 0.0)
	clr.add_child(dmi)

	var r_mat := StandardMaterial3D.new()
	r_mat.albedo_color = Color(0.36, 0.96, 0.80, 0.82)
	r_mat.emission_enabled = true
	r_mat.emission = Color(0.36, 0.96, 0.80)
	r_mat.emission_energy_multiplier = 2.0
	r_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 4.25
	ring_m.outer_radius = 4.48
	ring_m.rings = 28
	ring_m.ring_segments = 8
	ring_m.material = r_mat
	var rmi := MeshInstance3D.new()
	rmi.mesh = ring_m
	rmi.position = Vector3(0.0, 0.18, 0.0)
	clr.add_child(rmi)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 3.2, 0.0)
	lgt.light_color = Color(0.42, 0.96, 0.78)
	lgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.4
	lgt.omni_range = 18.0
	clr.add_child(lgt)


func _build_catbus_meadow_stops() -> void:
	# Round 39: 2 Cozy Catbus Express Woodland Bus Stops connecting North Timber <-> South Harbor Cove!
	catbus_stops.clear()
	var stop_path := "res://assets/models/custom/ghibli_catbus_meadow_stop.glb"
	if not ResourceLoader.exists(stop_path):
		return
	var ps: PackedScene = load(stop_path)
	if ps == null:
		return
	var root := Node3D.new()
	root.name = "CatbusMeadowStops"
	add_child(root)

	var specs := [
		{"pos": Vector2(-32.0, -118.0), "rot": 18.0, "label": "🚌 ป้ายรถเมล์แมวป่า (เหนือ)"},
		{"pos": Vector2(-76.0, 64.0), "rot": -38.0, "label": "🚌 ป้ายรถเมล์แมวป่า (ใต้)"},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "CatbusStop_%d" % idx
		holder.position = Vector3(p.x, gy - 0.08, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		holder.set_meta("catbus_stop_idx", idx)
		root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		inst.scale = Vector3.ONE * 1.12
		holder.add_child(inst)

		_add_grounded_skirt(holder, 3.05, 1.95, 0.08, Color(0.48, 0.46, 0.42), false, 8, 1.55, 1.15)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(-1.35, 2.35, -0.78)
		lgt.light_color = Color(1.0, 0.82, 0.44)
		lgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.25
		lgt.omni_range = 12.0
		holder.add_child(lgt)

		var lbl := Label3D.new()
		lbl.text = String(specs[idx]["label"])
		lbl.position = Vector3(0.0, 4.35, 0.0)
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.font_size = 34
		lbl.outline_size = 8
		lbl.modulate = Color(1.0, 0.92, 0.62)
		lbl.outline_modulate = Color(0.10, 0.08, 0.06)
		holder.add_child(lbl)
		catbus_stops.append(holder)


func _build_laputa_guardian_shrine() -> void:
	# Round 39: Ancient Laputa Volucite Guardian Shrine in the quiet North-East Meadow!
	var sh_path := "res://assets/models/custom/ghibli_laputa_guardian_shrine.glb"
	if not ResourceLoader.exists(sh_path):
		return
	var ps: PackedScene = load(sh_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var sx := 52.0 * ws
	var sz := -92.0 * ws
	var sy := TerrainMath.get_height(sx, sz)
	laputa_shrine_node = Node3D.new()
	laputa_shrine_node.name = "LaputaGuardianShrine"
	laputa_shrine_node.position = Vector3(sx, sy - 0.10, sz)
	laputa_shrine_node.rotation_degrees = Vector3(0.0, -32.0, 0.0)
	laputa_shrine_node.set_meta("regional_shrine_id", "autumn_gale")
	add_child(laputa_shrine_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.15
	laputa_shrine_node.add_child(inst)

	var base_m := CylinderMesh.new()
	base_m.top_radius = 4.0
	base_m.bottom_radius = 4.5
	base_m.height = 1.6
	base_m.radial_segments = 20
	var bmat := StandardMaterial3D.new()
	bmat.albedo_color = Color(0.42, 0.45, 0.46)
	bmat.roughness = 0.88
	base_m.material = bmat
	var bmi := MeshInstance3D.new()
	bmi.mesh = base_m
	bmi.position = Vector3(0.0, -0.72, 0.0)
	laputa_shrine_node.add_child(bmi)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 3.2, 0.0)
	lgt.light_color = Color(0.28, 0.90, 1.0)
	lgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.5
	lgt.omni_range = 16.0
	laputa_shrine_node.add_child(lgt)

	var cp := GPUParticles3D.new()
	cp.name = "LaputaCrystalParticles"
	cp.position = Vector3(0.0, 3.1, 0.0)
	cp.amount = 18
	cp.lifetime = 3.0
	cp.preprocess = 1.0
	var cpm := ParticleProcessMaterial.new()
	cpm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	cpm.emission_sphere_radius = 1.8
	cpm.direction = Vector3(0.0, 1.0, 0.0)
	cpm.spread = 40.0
	cpm.gravity = Vector3(0.0, 0.25, 0.0)
	cpm.initial_velocity_min = 0.35
	cpm.initial_velocity_max = 0.85
	cpm.scale_min = 0.7
	cpm.scale_max = 1.3
	cp.process_material = cpm
	var cm_mesh := SphereMesh.new()
	cm_mesh.radius = 0.11
	cm_mesh.height = 0.22
	var cm_mat := StandardMaterial3D.new()
	cm_mat.albedo_color = Color(0.38, 0.94, 1.0, 0.90)
	cm_mat.emission_enabled = true
	cm_mat.emission = Color(0.28, 0.90, 1.0)
	cm_mat.emission_energy_multiplier = 2.6
	cm_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cm_mesh.material = cm_mat
	cp.draw_pass_1 = cm_mesh
	cp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	laputa_shrine_node.add_child(cp)

	var llbl := Label3D.new()
	llbl.text = "🍂 ศาลเจ้าสายลมซันสโตน [E]"
	llbl.position = Vector3(0.0, 7.6, 0.0)
	llbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	llbl.font_size = 40
	llbl.pixel_size = 0.0085
	llbl.outline_size = 10
	llbl.modulate = Color(1.0, 0.80, 0.42)
	llbl.outline_modulate = Color(0.14, 0.10, 0.06)
	laputa_shrine_node.add_child(llbl)


func _build_floating_sky_lanterns() -> void:
	# Round 39: 14 Floating Warm Sky-Lanterns Drifting Serene Above Crown Forge & Sunset/Twilight Ridges!
	_floating_sky_lanterns.clear()
	floating_lantern_count = 0
	var lan_path := "res://assets/models/custom/ghibli_floating_sky_lantern.glb"
	if not ResourceLoader.exists(lan_path):
		return
	var ps: PackedScene = load(lan_path)
	if ps == null:
		return
	var root := Node3D.new()
	root.name = "FloatingSkyLanterns"
	add_child(root)

	for i in range(14):
		var ang := (float(i) / 14.0) * TAU + 0.22
		var rad := 68.0 + float(i % 4) * 62.0
		var lx := cos(ang) * rad
		var lz := sin(ang) * rad
		var ly := TerrainMath.get_height(lx, lz) + 14.5 + float(i % 3) * 4.2
		var holder := Node3D.new()
		holder.name = "SkyLantern_%d" % i
		holder.position = Vector3(lx, ly, lz)
		holder.rotation_degrees = Vector3(0.0, float(i) * 26.0, 0.0)
		root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		inst.scale = Vector3.ONE * (1.25 + float(i % 3) * 0.22)
		holder.add_child(inst)
		_floating_sky_lanterns.append({"node": holder, "base": Vector3(lx, ly, lz), "phase": float(i) * 0.85})
		floating_lantern_count += 1


func _build_sakura_wind_chime_pavilion() -> void:
	# Round 40: Cozy Ghibli Sakura Wind-Chime Shrine Pavilion overlooking Center-North Meadow!
	var pav_path := "res://assets/models/custom/ghibli_sakura_wind_chime_pavilion.glb"
	if not ResourceLoader.exists(pav_path):
		return
	var ps: PackedScene = load(pav_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var px := 9.0 * ws
	var pz := -61.0 * ws
	var py := TerrainMath.get_height(px, pz)
	wind_pavilion_node = Node3D.new()
	wind_pavilion_node.name = "SakuraWindChimePavilion"
	wind_pavilion_node.position = Vector3(px, py + 0.12, pz)
	wind_pavilion_node.rotation_degrees = Vector3(0.0, 22.0, 0.0)
	wind_pavilion_node.set_meta("sakura_wind_pavilion", true)
	add_child(wind_pavilion_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.08
	wind_pavilion_node.add_child(inst)

	# Grounded stone foundation skirt dynamically reaching below hillside slope
	_add_grounded_skirt(wind_pavilion_node, 3.90, 3.90, 0.06, Color(0.50, 0.48, 0.44), true, 8, 1.75, 1.05)

	# Warm tea-lantern light glowing under the teal eaves
	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 2.1, 0.0)
	lgt.light_color = Color(1.0, 0.80, 0.62)
	lgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.45
	lgt.omni_range = 16.0
	wind_pavilion_node.add_child(lgt)

	# Drifting pink sakura petals spiraling softly around the glass Furin chimes!
	var sp := GPUParticles3D.new()
	sp.name = "WindPavilionSakuraParticles"
	sp.position = Vector3(0.0, 2.8, 0.0)
	sp.amount = 22
	sp.lifetime = 3.4
	sp.preprocess = 1.2
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = 3.1
	pm.direction = Vector3(0.6, -0.35, 0.25)
	pm.spread = 48.0
	pm.gravity = Vector3(0.18, -0.25, 0.08)
	pm.initial_velocity_min = 0.35
	pm.initial_velocity_max = 0.95
	pm.scale_min = 0.7
	pm.scale_max = 1.35
	sp.process_material = pm
	var pmesh := BoxMesh.new()
	pmesh.size = Vector3(0.14, 0.025, 0.10)
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(1.0, 0.68, 0.82, 0.92)
	pmat.emission_enabled = true
	pmat.emission = Color(1.0, 0.56, 0.76)
	pmat.emission_energy_multiplier = 1.2
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmesh.material = pmat
	sp.draw_pass_1 = pmesh
	sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wind_pavilion_node.add_child(sp)

	var lbl := Label3D.new()
	lbl.text = "🎐 ศาลาลมกระดิ่งซากุระ"
	lbl.position = Vector3(0.0, 5.95, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 34
	lbl.outline_size = 8
	lbl.modulate = Color(1.0, 0.84, 0.92)
	lbl.outline_modulate = Color(0.12, 0.08, 0.10)
	wind_pavilion_node.add_child(lbl)


func _build_sky_airship_dock() -> void:
	# Round 40: Coastal Sky-Skiff Airship Mooring Dock on the scenic Southeast Ocean Bluff!
	var dock_path := "res://assets/models/custom/ghibli_sky_airship_dock.glb"
	if not ResourceLoader.exists(dock_path):
		return
	var ps: PackedScene = load(dock_path)
	if ps == null:
		return
	var air_dir := Vector2(80.0, 114.0).normalized()
	var air_r := 365.0
	for step_i in range(65):
		var cand_r := 350.0 + float(step_i) * 2.0
		var cand_p := air_dir * cand_r
		if TerrainMath.get_height(cand_p.x, cand_p.y) <= GameConfig.WATER_LEVEL + 1.8:
			air_r = cand_r - 12.0
			break
	var dx := air_dir.x * air_r
	var dz := air_dir.y * air_r
	var dy := maxf(TerrainMath.get_height(dx, dz), GameConfig.WATER_LEVEL + 1.8)
	airship_dock_node = Node3D.new()
	airship_dock_node.name = "CoastalSkyAirshipDock"
	airship_dock_node.position = Vector3(dx, dy + 0.08, dz)
	airship_dock_node.rotation_degrees = Vector3(0.0, -48.0, 0.0)
	airship_dock_node.set_meta("sky_airship_dock", true)
	add_child(airship_dock_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.15
	airship_dock_node.add_child(inst)

	# Grounded stone-timber retaining plinth so coastal mooring deck never floats
	var plinth_m := BoxMesh.new()
	plinth_m.size = Vector3(5.6, 2.2, 4.4)
	var plinth_mat := StandardMaterial3D.new()
	plinth_mat.albedo_color = Color(0.44, 0.42, 0.38)
	plinth_mat.roughness = 0.88
	plinth_m.material = plinth_mat
	var plinth_mi := MeshInstance3D.new()
	plinth_mi.mesh = plinth_m
	plinth_mi.position = Vector3(0.0, -0.82, 0.0)
	airship_dock_node.add_child(plinth_mi)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bshape := BoxShape3D.new()
	bshape.size = Vector3(1.1, 4.2, 1.1)
	cs.shape = bshape
	cs.position = Vector3(2.1, 2.1, 0.0)
	sb.add_child(cs)
	airship_dock_node.add_child(sb)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(2.1, 5.1, 0.0)
	lgt.light_color = Color(1.0, 0.86, 0.46)
	lgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.55
	lgt.omni_range = 18.0
	airship_dock_node.add_child(lgt)

	var lbl := Label3D.new()
	lbl.text = "🎈 ท่าเรือเหาะคลาวด์กัล"
	lbl.position = Vector3(0.0, 7.2, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 34
	lbl.outline_size = 8
	lbl.modulate = Color(0.76, 0.98, 0.92)
	lbl.outline_modulate = Color(0.08, 0.12, 0.10)
	airship_dock_node.add_child(lbl)


func _build_witch_herb_greenhouse() -> void:
	# Round 41: Enchanting Witch's Botanical Herb Greenhouse on the scenic flat Northeast Hilltop (114, -82) + Spirit Scroll Desks!
	var gh_path := "res://assets/models/custom/ghibli_herb_greenhouse.glb"
	if ResourceLoader.exists(gh_path):
		var ps: PackedScene = load(gh_path)
		if ps != null:
			var ws := GameConfig.WORLD_SCALE
			var gx := 114.0 * ws
			var gz := -82.0 * ws
			var gy := TerrainMath.get_height(gx, gz)
			herb_greenhouse_node = Node3D.new()
			herb_greenhouse_node.name = "WitchHerbGreenhouse"
			herb_greenhouse_node.position = Vector3(gx, gy - 0.14, gz)
			herb_greenhouse_node.rotation_degrees = Vector3(0.0, -138.0, 0.0)
			herb_greenhouse_node.set_meta("witch_herb_greenhouse", true)
			add_child(herb_greenhouse_node)

			var inst := ps.instantiate() as Node3D
			inst.scale = Vector3.ONE * 1.12
			herb_greenhouse_node.add_child(inst)

			# Grounded mossy stone terrace plinth nestled cleanly into hilltop!
			var plinth_m := BoxMesh.new()
			plinth_m.size = Vector3(6.6, 1.8, 5.4)
			var plinth_mat := StandardMaterial3D.new()
			plinth_mat.albedo_color = Color(0.46, 0.48, 0.40)
			plinth_mat.roughness = 0.88
			plinth_m.material = plinth_mat
			var plinth_mi := MeshInstance3D.new()
			plinth_mi.mesh = plinth_m
			plinth_mi.position = Vector3(0.0, -0.84, 0.0)
			herb_greenhouse_node.add_child(plinth_mi)

			# Warm botanical emerald-gold lantern glow inside the conservatory
			var lgt := OmniLight3D.new()
			lgt.position = Vector3(0.0, 2.4, 0.0)
			lgt.light_color = Color(0.66, 1.0, 0.80)
			lgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.65
			lgt.omni_range = 18.0
			herb_greenhouse_node.add_child(lgt)

			# Drifting glowing herb-dew & lavender motes rising gently from the conservatory!
			var gp := GPUParticles3D.new()
			gp.name = "HerbGreenhouseDewParticles"
			gp.position = Vector3(0.0, 2.2, 0.0)
			gp.amount = 24
			gp.lifetime = 3.2
			gp.preprocess = 1.0
			var pm := ParticleProcessMaterial.new()
			pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
			pm.emission_box_extents = Vector3(3.2, 1.2, 2.5)
			pm.direction = Vector3(0.0, 1.0, 0.0)
			pm.spread = 32.0
			pm.gravity = Vector3(0.0, 0.16, 0.0)
			pm.initial_velocity_min = 0.25
			pm.initial_velocity_max = 0.72
			pm.scale_min = 0.65
			pm.scale_max = 1.25
			gp.process_material = pm
			var pmesh := SphereMesh.new()
			pmesh.radius = 0.068
			pmesh.height = 0.136
			pmesh.radial_segments = 8
			pmesh.rings = 4
			var pmat := StandardMaterial3D.new()
			pmat.albedo_color = Color(0.56, 1.0, 0.78, 0.92)
			pmat.emission_enabled = true
			pmat.emission = Color(0.46, 0.98, 0.72)
			pmat.emission_energy_multiplier = 2.0
			pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			pmesh.material = pmat
			gp.draw_pass_1 = pmesh
			gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			herb_greenhouse_node.add_child(gp)

			var glbl := Label3D.new()
			glbl.text = "🌿 เรือนกระจกสมุนไพรแม่มด"
			glbl.position = Vector3(0.0, 7.35, 0.0)
			glbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			glbl.font_size = 34
			glbl.outline_size = 8
			glbl.modulate = Color(0.76, 1.0, 0.84)
			glbl.outline_modulate = Color(0.08, 0.14, 0.10)
			herb_greenhouse_node.add_child(glbl)

	# Place glowing Spirit Scroll Calligraphy Desks cleanly beside each Realm Forge & the Herb Greenhouse!
	scroll_desk_count = 0
	var desk_path := "res://assets/models/custom/ghibli_scroll_shrine_desk.glb"
	if ResourceLoader.exists(desk_path):
		var dps: PackedScene = load(desk_path)
		if dps != null:
			var desk_root := Node3D.new()
			desk_root.name = "SpiritScrollCalligraphyDesks"
			add_child(desk_root)
			for fi in range(forges.size()):
				var fg: ForgeStation = forges[fi]
				if not is_instance_valid(fg):
					continue
				var fpos := fg.global_position
				var dx := fpos.x + 3.6
				var dz := fpos.z - 2.6
				var dy := TerrainMath.get_height(dx, dz)
				var dnode := dps.instantiate() as Node3D
				dnode.name = "ForgeScrollDesk_%d" % fi
				dnode.position = Vector3(dx, dy + 0.02, dz)
				dnode.rotation_degrees = Vector3(0.0, -35.0, 0.0)
				dnode.scale = Vector3.ONE * 1.05
				desk_root.add_child(dnode)
				scroll_desk_count += 1
			if is_instance_valid(herb_greenhouse_node):
				var gdesk := dps.instantiate() as Node3D
				gdesk.name = "GreenhouseScrollDesk"
				gdesk.position = Vector3(4.2, 0.04, -2.5)
				gdesk.rotation_degrees = Vector3(0.0, 26.0, 0.0)
				gdesk.scale = Vector3.ONE * 1.05
				herb_greenhouse_node.add_child(gdesk)
				scroll_desk_count += 1


func _build_clockwork_train_station() -> void:
	# Round 42: Miyazaki countryside Clockwork Train Station on the scenic West Meadow (-104, 34)!
	var st_path := "res://assets/models/custom/ghibli_clockwork_train_station.glb"
	if not ResourceLoader.exists(st_path):
		return
	var ps: PackedScene = load(st_path)
	if ps == null:
		return
	var st_dir := Vector2(-104.0, 34.0).normalized()
	var sx := st_dir.x * (spirit_express_orbit_radius + 8.0)
	var sz := st_dir.y * (spirit_express_orbit_radius + 8.0)
	var sy := TerrainMath.get_height(sx, sz)
	clockwork_station_node = Node3D.new()
	clockwork_station_node.name = "ClockworkTrainStation"
	clockwork_station_node.position = Vector3(sx, sy - 0.14, sz)
	clockwork_station_node.rotation_degrees = Vector3(0.0, 62.0, 0.0)
	clockwork_station_node.set_meta("clockwork_train_station", true)
	add_child(clockwork_station_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.08
	clockwork_station_node.add_child(inst)

	# Grounded cobblestone station plinth nestled cleanly into West Meadow
	var plinth_m := BoxMesh.new()
	plinth_m.size = Vector3(7.6, 2.0, 5.6)
	var plinth_mat := StandardMaterial3D.new()
	plinth_mat.albedo_color = Color(0.48, 0.46, 0.42)
	plinth_mat.roughness = 0.88
	plinth_m.material = plinth_mat
	var plinth_mi := MeshInstance3D.new()
	plinth_mi.mesh = plinth_m
	plinth_mi.position = Vector3(0.0, -0.94, 0.0)
	clockwork_station_node.add_child(plinth_mi)

	var st_sb := StaticBody3D.new()
	st_sb.name = "StationCollision"
	_add_box_collider(st_sb, Vector3(0.0, -0.09, 0.735), Vector3(7.43, 1.82, 7.52))  # stone platform
	_add_box_collider(st_sb, Vector3(0.0, 2.54, -0.70), Vector3(6.90, 3.46, 4.40))  # ticket hall
	for post_x in [-3.08, 3.08]:
		_add_box_collider(st_sb, Vector3(post_x, 2.20, 4.02), Vector3(0.32, 2.80, 0.32))
	clockwork_station_node.add_child(st_sb)

	# Animated golden clockwork hand mounted cleanly on station clock turret face!
	var hand_piv := Node3D.new()
	hand_piv.name = "StationClockHandPivot"
	hand_piv.position = Vector3(0.0, 5.20, 1.44)
	var hm := BoxMesh.new()
	hm.size = Vector3(0.07, 0.44, 0.04)
	var hmat := StandardMaterial3D.new()
	hmat.albedo_color = Color(0.96, 0.78, 0.24)
	hmat.metallic = 0.75
	hmat.roughness = 0.25
	hm.material = hmat
	var hmi := MeshInstance3D.new()
	hmi.mesh = hm
	hmi.position = Vector3(0.0, 0.16, 0.0)
	hand_piv.add_child(hmi)
	clockwork_station_node.add_child(hand_piv)
	_station_clock_hand = hand_piv

	var slgt := OmniLight3D.new()
	slgt.position = Vector3(0.0, 3.2, 2.2)
	slgt.light_color = Color(1.0, 0.86, 0.50)
	slgt.light_energy = 3.6 if GameConfig.time_of_day == "twilight" else 1.75
	slgt.omni_range = 19.0
	clockwork_station_node.add_child(slgt)

	var sgp := GPUParticles3D.new()
	sgp.name = "StationExpressSteamMotes"
	sgp.position = Vector3(0.0, 2.6, 2.0)
	sgp.amount = 20
	sgp.lifetime = 3.0
	sgp.preprocess = 1.0
	var spm := ParticleProcessMaterial.new()
	spm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	spm.emission_box_extents = Vector3(3.4, 1.2, 2.2)
	spm.direction = Vector3(0.0, 1.0, 0.0)
	spm.spread = 36.0
	spm.gravity = Vector3(0.0, 0.14, 0.0)
	spm.initial_velocity_min = 0.22
	spm.initial_velocity_max = 0.65
	spm.scale_min = 0.65
	spm.scale_max = 1.20
	sgp.process_material = spm
	var smesh := SphereMesh.new()
	smesh.radius = 0.068
	smesh.height = 0.136
	smesh.radial_segments = 8
	smesh.rings = 4
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(1.0, 0.90, 0.58, 0.90)
	smat.emission_enabled = true
	smat.emission = Color(1.0, 0.84, 0.40)
	smat.emission_energy_multiplier = 2.0
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smesh.material = smat
	sgp.draw_pass_1 = smesh
	sgp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	clockwork_station_node.add_child(sgp)

	var slbl := Label3D.new()
	slbl.text = "🚂 สถานีรถไฟไขลาน Ghibli"
	slbl.position = Vector3(0.0, 7.25, 0.0)
	slbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	slbl.font_size = 38
	slbl.outline_size = 9
	slbl.modulate = Color(1.0, 0.92, 0.62)
	slbl.outline_modulate = Color(0.10, 0.14, 0.12)
	clockwork_station_node.add_child(slbl)


func _build_spirit_bridge_shrines() -> void:
	# Round 42: 3 Vermilion Spirit Bridge Shrine Gates across scenic island meadow crossings!
	spirit_bridge_nodes.clear()
	var br_path := "res://assets/models/custom/ghibli_spirit_bridge_shrine.glb"
	if not ResourceLoader.exists(br_path):
		return
	var ps: PackedScene = load(br_path)
	if ps == null:
		return
	var br_root := Node3D.new()
	br_root.name = "SpiritBridgeShrines"
	add_child(br_root)
	var spots := [
		{"pos": Vector2(-24.0, 44.0), "rot": 24.0},
		{"pos": Vector2(58.0, -6.0), "rot": -52.0},
		{"pos": Vector2(-54.0, -34.0), "rot": 128.0},
	]
	for bi in range(spots.size()):
		var p2: Vector2 = spots[bi]["pos"] * GameConfig.WORLD_SCALE
		var by := TerrainMath.get_height(p2.x, p2.y)
		var bnode := Node3D.new()
		bnode.name = "SpiritBridgeShrine_%d" % bi
		bnode.position = Vector3(p2.x, by - 0.10, p2.y)
		bnode.rotation_degrees = Vector3(0.0, float(spots[bi]["rot"]), 0.0)
		bnode.set_meta("spirit_bridge_idx", bi)
		br_root.add_child(bnode)
		var inst := ps.instantiate() as Node3D
		inst.scale = Vector3.ONE * 1.12
		bnode.add_child(inst)
		_add_grounded_skirt(bnode, 1.95, 1.62, 0.05, Color(0.48, 0.50, 0.43), false, 8, 1.15, 0.85)
		var blgt := OmniLight3D.new()
		blgt.position = Vector3(0.0, 2.8, 0.0)
		blgt.light_color = Color(1.0, 0.78, 0.42)
		blgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.25
		blgt.omni_range = 12.0
		bnode.add_child(blgt)
		spirit_bridge_nodes.append(bnode)


func get_viaduct_deck_y(angle_rad: float) -> float:
	if _viaduct_deck_heights.size() != VIADUCT_RING_SAMPLES:
		var tx := cos(angle_rad) * spirit_express_orbit_radius
		var tz := sin(angle_rad) * spirit_express_orbit_radius
		return maxf(TerrainMath.get_height(tx, tz), GameConfig.WATER_LEVEL + 0.5) + VIADUCT_DECK_LOCAL_Y
	var norm_a := fposmod(angle_rad, TAU) / TAU
	var fidx := norm_a * float(VIADUCT_RING_SAMPLES)
	var i0 := int(floorf(fidx)) % VIADUCT_RING_SAMPLES
	var i1 := (i0 + 1) % VIADUCT_RING_SAMPLES
	var frac: float = fidx - floorf(fidx)
	return lerpf(_viaduct_deck_heights[i0], _viaduct_deck_heights[i1], frac)


func get_river_bridge_kind_at(pos: Vector3, extra_pad: float = 0.8) -> String:
	return _fwb().get_river_bridge_kind_at(pos, extra_pad)


func get_bush_biome_at(pos: Vector3, radius: float = 1.35) -> String:
	return _fwb().get_bush_biome_at(pos, radius)


func is_on_viaduct_deck(pos: Vector3) -> bool:
	return _fwb().is_on_viaduct_deck(pos)


func _build_spirit_express_viaduct() -> void:
	_fwb().build_spirit_express_viaduct()


func update_spirit_express_pose(angle_rad: float) -> void:
	if not is_instance_valid(spirit_express_train_node):
		return
	var r := spirit_express_orbit_radius
	var tx := cos(angle_rad) * r
	var tz := sin(angle_rad) * r
	var deck_y := get_viaduct_deck_y(angle_rad)
	var d_ang := 0.018
	var p_fwd := Vector3(cos(angle_rad + d_ang) * r, get_viaduct_deck_y(angle_rad + d_ang), sin(angle_rad + d_ang) * r)
	var p_back := Vector3(cos(angle_rad - d_ang) * r, get_viaduct_deck_y(angle_rad - d_ang), sin(angle_rad - d_ang) * r)
	var tang_3d := (p_fwd - p_back).normalized()
	var right_3d := Vector3.UP.cross(tang_3d).normalized()
	var up_3d := tang_3d.cross(right_3d).normalized()

	# Place Spirit Express train wheels flush atop the viaduct steel rails (rail_top_y = deck_y + 0.20 = 6.40!)
	var new_pos := Vector3(tx, deck_y + 0.20, tz)
	if _train_has_pose:
		_train_frame_delta = new_pos - _train_prev_pos
	else:
		_train_frame_delta = Vector3.ZERO
		_train_has_pose = true
	_train_prev_pos = new_pos
	spirit_express_train_node.transform = Transform3D(Basis(right_3d, up_3d, tang_3d), new_pos)


func _build_spirit_express_train() -> void:
	# Wave 3: Rideable Viaduct Spirit Express Railcar + Coupled Open-Air Observation Flatbed Car!
	var tr_path := "res://assets/models/custom/ghibli_spirit_express_train.glb"
	if not ResourceLoader.exists(tr_path):
		return
	var ps: PackedScene = load(tr_path)
	if ps == null:
		return
	_train_has_pose = false
	_train_frame_delta = Vector3.ZERO
	spirit_express_train_node = Node3D.new()
	spirit_express_train_node.name = "SpiritExpressTrain"
	spirit_express_train_node.set_meta("spirit_express_train", true)
	add_child(spirit_express_train_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.06
	spirit_express_train_node.add_child(inst)

	# Coupled Rear Open-Air Timber & Brass Observation Platform Car (z = -3.7 .. -8.7m, easy jump-on riding & dueling deck!)
	var deck_wood := StandardMaterial3D.new()
	deck_wood.albedo_color = Color(0.56, 0.36, 0.20)
	deck_wood.roughness = 0.72
	var brass_mat := StandardMaterial3D.new()
	brass_mat.albedo_color = Color(0.92, 0.74, 0.28)
	brass_mat.metallic = 0.78
	brass_mat.roughness = 0.28
	var iron_mat := StandardMaterial3D.new()
	iron_mat.albedo_color = Color(0.22, 0.19, 0.18)
	iron_mat.roughness = 0.65

	var flatbed := MeshInstance3D.new()
	flatbed.name = "TrainFlatbedDeck"
	var fb_m := BoxMesh.new()
	fb_m.size = Vector3(2.85, 0.42, 5.1)
	fb_m.material = deck_wood
	flatbed.mesh = fb_m
	flatbed.position = Vector3(0.0, 0.66, -6.25)
	spirit_express_train_node.add_child(flatbed)

	# Coupler bar + low brass safety rails along sides of open flatbed car (wide open boarding gaps!)
	var cpl := MeshInstance3D.new()
	var cpl_m := BoxMesh.new()
	cpl_m.size = Vector3(0.55, 0.22, 1.2)
	cpl_m.material = iron_mat
	cpl.mesh = cpl_m
	cpl.position = Vector3(0.0, 0.56, -3.55)
	spirit_express_train_node.add_child(cpl)

	for sgn in [-1.0, 1.0]:
		var rail := MeshInstance3D.new()
		var rm := BoxMesh.new()
		rm.size = Vector3(0.10, 0.12, 4.9)
		rm.material = brass_mat
		rail.mesh = rm
		rail.position = Vector3(sgn * 1.36, 1.26, -6.25)
		spirit_express_train_node.add_child(rail)
		for rz in [-8.4, -6.25, -4.1]:
			var post := MeshInstance3D.new()
			var pm := BoxMesh.new()
			pm.size = Vector3(0.10, 0.48, 0.10)
			pm.material = brass_mat
			post.mesh = pm
			post.position = Vector3(sgn * 1.36, 1.05, rz)
			spirit_express_train_node.add_child(post)
		for wz in [-7.8, -4.7]:
			var wh := MeshInstance3D.new()
			var wm := CylinderMesh.new()
			wm.top_radius = 0.34
			wm.bottom_radius = 0.34
			wm.height = 0.16
			wm.material = iron_mat
			wh.mesh = wm
			wh.rotation_degrees = Vector3(0.0, 0.0, 90.0)
			wh.position = Vector3(sgn * 1.18, 0.34, wz)
			spirit_express_train_node.add_child(wh)

	# Flat walkable train-car roof & open observation flatbed colliders + gentle ladder/ramp from flatbed up to roof!
	var tsb := StaticBody3D.new()
	tsb.name = "SpiritExpressDeckCollision"
	# Main railcar body + flat roof deck (top surface at y = 3.56m)
	_add_box_collider(tsb, Vector3(0.0, 1.78, 0.0), Vector3(2.76, 3.56, 7.25))
	# Rear open-air flatbed floor (top surface at y = 0.87m)
	_add_box_collider(tsb, Vector3(0.0, 0.44, -6.25), Vector3(2.90, 0.86, 5.15))
	# Walkable slope ramp from rear flatbed up onto main railcar roof so duelists can climb seamlessly!
	_add_ramp_collider(tsb, Vector3(0.0, 0.87, -5.6), Vector3(0.0, 3.56, -3.55), 1.35, 0.24)
	spirit_express_train_node.add_child(tsb)

	var hlgt := OmniLight3D.new()
	hlgt.position = Vector3(0.0, 3.2, 4.2)
	hlgt.light_color = Color(1.0, 0.90, 0.56)
	hlgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
	hlgt.omni_range = 18.0
	spirit_express_train_node.add_child(hlgt)

	var tlbl := Label3D.new()
	tlbl.text = "🚂 รถไฟวิญญาณ Spirit Express (ขึ้นขี่ได้!)"
	tlbl.position = Vector3(0.0, 5.4, 0.0)
	tlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	tlbl.font_size = 46
	tlbl.pixel_size = 0.0085
	tlbl.outline_size = 12
	tlbl.modulate = Color(1.0, 0.92, 0.56)
	tlbl.outline_modulate = Color(0.08, 0.12, 0.10)
	spirit_express_train_node.add_child(tlbl)

	spirit_express_docked = false
	spirit_express_angle = 2.68
	update_spirit_express_pose(spirit_express_angle)


# Wave 3: Unified Visible Animated Ghibli Catbus Transit Shuttle gliding smoothly along the Catbus stop ring!
const CATBUS_ROUTE_POINTS := [
	Vector2(-76.8, -283.2), # Catbus Stop 0 (North)
	Vector2(-124.0, -162.0),
	Vector2(-142.0, -24.0),
	Vector2(-182.4, 153.6), # Catbus Stop 1 (South / Ancient Spirit Forest edge)
	Vector2(-104.0, 74.0),
	Vector2(-88.0, -68.0),
]


func _sample_catbus_route(t01: float) -> Vector2:
	var n := CATBUS_ROUTE_POINTS.size()
	var ft := fposmod(t01, 1.0) * float(n)
	var i1 := int(floorf(ft)) % n
	var i0 := (i1 + n - 1) % n
	var i2 := (i1 + 1) % n
	var i3 := (i1 + 2) % n
	var u: float = ft - floorf(ft)
	var u2: float = u * u
	var u3: float = u2 * u
	var p0: Vector2 = CATBUS_ROUTE_POINTS[i0]
	var p1: Vector2 = CATBUS_ROUTE_POINTS[i1]
	var p2: Vector2 = CATBUS_ROUTE_POINTS[i2]
	var p3: Vector2 = CATBUS_ROUTE_POINTS[i3]
	# Catmull-Rom spline for silky organic Ghibli curves between stops
	return 0.5 * ((2.0 * p1) + (-p0 + p2) * u + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * u2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * u3)


func _build_visible_catbus_shuttle() -> void:
	_catbus_legs.clear()
	_catbus_tail = null
	_catbus_travel_t = 0.08
	_catbus_pause_timer = 0.0
	_catbus_last_stop_idx = -1

	visible_catbus_node = Node3D.new()
	visible_catbus_node.name = "VisibleCatbusShuttle"
	visible_catbus_node.set_meta("visible_catbus", true)
	add_child(visible_catbus_node)

	var fur_gold := StandardMaterial3D.new()
	fur_gold.albedo_color = Color(0.86, 0.56, 0.24)
	fur_gold.roughness = 0.74
	var fur_cream := StandardMaterial3D.new()
	fur_cream.albedo_color = Color(0.96, 0.88, 0.70)
	fur_cream.roughness = 0.78
	var stripe_brown := StandardMaterial3D.new()
	stripe_brown.albedo_color = Color(0.38, 0.22, 0.10)
	stripe_brown.roughness = 0.80
	var eye_glow := StandardMaterial3D.new()
	eye_glow.albedo_color = Color(1.0, 0.96, 0.62)
	eye_glow.emission_enabled = true
	eye_glow.emission = Color(1.0, 0.88, 0.36)
	eye_glow.emission_energy_multiplier = 3.2
	var win_glow := StandardMaterial3D.new()
	win_glow.albedo_color = Color(1.0, 0.90, 0.54)
	win_glow.emission_enabled = true
	win_glow.emission = Color(1.0, 0.78, 0.32)
	win_glow.emission_energy_multiplier = 2.0

	# Rounded tabby Ghibli Catbus body (nose along +Z!)
	var body_mi := MeshInstance3D.new()
	var body_m := CapsuleMesh.new()
	body_m.radius = 1.48
	body_m.height = 6.8
	body_m.material = fur_gold
	body_mi.mesh = body_m
	body_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	body_mi.position = Vector3(0.0, 2.05, 0.0)
	body_mi.scale = Vector3(1.0, 1.0, 0.92)
	visible_catbus_node.add_child(body_mi)

	# Soft cream belly trim + 4 dark tabby roof stripes
	var belly_mi := MeshInstance3D.new()
	var belly_m := BoxMesh.new()
	belly_m.size = Vector3(2.35, 0.65, 4.9)
	belly_m.material = fur_cream
	belly_mi.mesh = belly_m
	belly_mi.position = Vector3(0.0, 1.18, -0.1)
	visible_catbus_node.add_child(belly_mi)

	for si in range(4):
		var st_mi := MeshInstance3D.new()
		var st_m := BoxMesh.new()
		st_m.size = Vector3(2.65, 0.24, 0.42)
		st_m.material = stripe_brown
		st_mi.mesh = st_m
		st_mi.position = Vector3(0.0, 3.28, -1.8 + float(si) * 1.15)
		visible_catbus_node.add_child(st_mi)

	# Glowing brow destination sign + cute pointed cat ears
	var sign_mi := MeshInstance3D.new()
	var sign_m := BoxMesh.new()
	sign_m.size = Vector3(1.35, 0.42, 0.36)
	sign_m.material = win_glow
	sign_mi.mesh = sign_m
	sign_mi.position = Vector3(0.0, 3.45, 2.15)
	visible_catbus_node.add_child(sign_mi)

	for sgn in [-1.0, 1.0]:
		var ear_mi := MeshInstance3D.new()
		var ear_m := CylinderMesh.new()
		ear_m.top_radius = 0.04
		ear_m.bottom_radius = 0.42
		ear_m.height = 0.92
		ear_m.radial_segments = 6
		ear_m.material = stripe_brown
		ear_mi.mesh = ear_m
		ear_mi.position = Vector3(sgn * 0.88, 3.55, 2.05)
		ear_mi.rotation_degrees = Vector3(14.0, 0.0, -sgn * 18.0)
		visible_catbus_node.add_child(ear_mi)

		# Glowing golden Catbus lantern eyes on the front face!
		var eye_mi := MeshInstance3D.new()
		var eye_m := SphereMesh.new()
		eye_m.radius = 0.32
		eye_m.height = 0.56
		eye_m.material = eye_glow
		eye_mi.mesh = eye_m
		eye_mi.position = Vector3(sgn * 0.68, 2.48, 3.12)
		visible_catbus_node.add_child(eye_mi)

		# 3 warm glowing arched passenger windows along each side
		for wi in range(3):
			var w_mi := MeshInstance3D.new()
			var w_m := BoxMesh.new()
			w_m.size = Vector3(0.14, 0.72, 0.95)
			w_m.material = win_glow
			w_mi.mesh = w_m
			w_mi.position = Vector3(sgn * 1.44, 2.25, -1.45 + float(wi) * 1.40)
			visible_catbus_node.add_child(w_mi)

	# Cheerful wide cream cat grin
	var grin_mi := MeshInstance3D.new()
	var grin_m := BoxMesh.new()
	grin_m.size = Vector3(1.55, 0.28, 0.16)
	grin_m.material = fur_cream
	grin_mi.mesh = grin_m
	grin_mi.position = Vector3(0.0, 1.72, 3.30)
	visible_catbus_node.add_child(grin_mi)

	# 6 pairs of animated multi-legged scurrying Ghibli cat legs!
	for li in range(6):
		var lz := -2.1 + float(li) * 0.86
		for sgn in [-1.0, 1.0]:
			var leg_piv := Node3D.new()
			leg_piv.position = Vector3(sgn * 1.18, 1.15, lz)
			leg_piv.set_meta("phase", float(li) * 0.95 + (0.0 if sgn < 0.0 else PI))
			var leg_mi := MeshInstance3D.new()
			var lm := CapsuleMesh.new()
			lm.radius = 0.20
			lm.height = 1.05
			lm.material = fur_gold if (li % 2 == 0) else stripe_brown
			leg_mi.mesh = lm
			leg_mi.position = Vector3(0.0, -0.45, 0.0)
			leg_piv.add_child(leg_mi)
			visible_catbus_node.add_child(leg_piv)
			_catbus_legs.append(leg_piv)

	# Fluffy swishing tabby tail at the rear (-Z)
	_catbus_tail = Node3D.new()
	_catbus_tail.position = Vector3(0.0, 2.15, -3.25)
	var tail_mi := MeshInstance3D.new()
	var tail_m := CapsuleMesh.new()
	tail_m.radius = 0.28
	tail_m.height = 2.6
	tail_m.material = stripe_brown
	tail_mi.mesh = tail_m
	tail_mi.rotation_degrees = Vector3(-52.0, 0.0, 0.0)
	tail_mi.position = Vector3(0.0, 0.72, -0.95)
	_catbus_tail.add_child(tail_mi)
	visible_catbus_node.add_child(_catbus_tail)

	var clgt := OmniLight3D.new()
	clgt.position = Vector3(0.0, 2.6, 3.8)
	clgt.light_color = Color(1.0, 0.90, 0.48)
	clgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
	clgt.omni_range = 18.0
	visible_catbus_node.add_child(clgt)

	var clbl := Label3D.new()
	clbl.text = "🚌 รถเมล์แมวป่า Catbus"
	clbl.position = Vector3(0.0, 4.9, 0.0)
	clbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	clbl.font_size = 42
	clbl.pixel_size = 0.0085
	clbl.outline_size = 11
	clbl.modulate = Color(1.0, 0.92, 0.54)
	clbl.outline_modulate = Color(0.14, 0.08, 0.04)
	visible_catbus_node.add_child(clbl)

	_update_visible_catbus(0.0)


func _update_visible_catbus(delta: float) -> void:
	if not is_instance_valid(visible_catbus_node):
		return
	var is_moving := true
	if _catbus_pause_timer > 0.0:
		_catbus_pause_timer = maxf(0.0, _catbus_pause_timer - delta)
		is_moving = false
	else:
		# Complete full Catbus transit loop (~950m) in ~36 seconds (~26 m/s spirited gallop!)
		_catbus_travel_t = fposmod(_catbus_travel_t + delta * 0.027, 1.0)
		# Brief scenic pickup stop at North Stop (t~0.0) and South Stop (t~0.5)
		var stop_idx := 0 if (_catbus_travel_t < 0.015 or _catbus_travel_t > 0.985) else (1 if absf(_catbus_travel_t - 0.5) < 0.015 else -1)
		if stop_idx >= 0 and stop_idx != _catbus_last_stop_idx:
			_catbus_last_stop_idx = stop_idx
			_catbus_pause_timer = 2.2
		elif stop_idx < 0:
			_catbus_last_stop_idx = -1

	var p_now := _sample_catbus_route(_catbus_travel_t)
	var p_fwd := _sample_catbus_route(_catbus_travel_t + 0.006)
	var y_now := maxf(TerrainMath.get_height(p_now.x, p_now.y), GameConfig.WATER_LEVEL + 0.5)
	var y_fwd := maxf(TerrainMath.get_height(p_fwd.x, p_fwd.y), GameConfig.WATER_LEVEL + 0.5)
	var pos3 := Vector3(p_now.x, y_now + 0.14, p_now.y)
	var fwd3 := Vector3(p_fwd.x, y_fwd + 0.14, p_fwd.y) - pos3
	if fwd3.length_squared() > 0.0001:
		var dir_n := fwd3.normalized()
		var right_n := Vector3.UP.cross(dir_n).normalized()
		var up_n := dir_n.cross(right_n).normalized()
		visible_catbus_node.transform = Transform3D(Basis(right_n, up_n, dir_n), pos3)
	else:
		visible_catbus_node.position = pos3

	var t_cb := Time.get_ticks_msec() * 0.001
	var stride_amp := 0.58 if is_moving else 0.08
	var stride_freq := 14.0 if is_moving else 3.0
	for leg in _catbus_legs:
		if is_instance_valid(leg):
			var ph := float(leg.get_meta("phase", 0.0))
			leg.rotation.x = sin(t_cb * stride_freq + ph) * stride_amp
	if is_instance_valid(_catbus_tail):
		_catbus_tail.rotation.y = sin(t_cb * 4.2) * 0.42


func _build_adriatic_seaplane_cove() -> void:
	# Round 43: Iconic crimson Adriatic Biplane Seaplane floating on the sunny SE turquoise cove!
	var sp_path := "res://assets/models/custom/ghibli_adriatic_seaplane.glb"
	if not ResourceLoader.exists(sp_path):
		return
	var ps: PackedScene = load(sp_path)
	if ps == null:
		return
	# Probe SE cove angle (0.52 rad) outward to hug the exact sunlit shoreline on 2.4x island!
	var ang := 0.52
	var shore_r := 406.0
	for probe in range(34):
		var pr := 350.0 + float(probe) * 4.0
		if TerrainMath.get_height(cos(ang) * pr, sin(ang) * pr) <= GameConfig.WATER_LEVEL + 0.15:
			shore_r = pr + 3.5
			break
	var sx := cos(ang) * shore_r
	var sz := sin(ang) * shore_r
	_seaplane_base_y = GameConfig.WATER_LEVEL + 0.04

	seaplane_cove_node = Node3D.new()
	seaplane_cove_node.name = "AdriaticSeaplaneCove"
	seaplane_cove_node.position = Vector3(sx, _seaplane_base_y, sz)
	seaplane_cove_node.rotation_degrees = Vector3(0.0, -124.0, 0.0)
	seaplane_cove_node.set_meta("adriatic_seaplane_cove", true)
	add_child(seaplane_cove_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.24
	seaplane_cove_node.add_child(inst)
	_seaplane_prop = inst.find_child("SeaplanePropeller", true, false) as Node3D

	var plgt := OmniLight3D.new()
	plgt.position = Vector3(0.0, 3.2, 0.0)
	plgt.light_color = Color(1.0, 0.72, 0.44)
	plgt.light_energy = 3.0 if GameConfig.time_of_day == "twilight" else 1.4
	plgt.omni_range = 16.0
	seaplane_cove_node.add_child(plgt)

	var plbl := Label3D.new()
	plbl.text = "✈️ อ่าวเครื่องบินทะเล Adriatic"
	plbl.position = Vector3(0.0, 4.9, 0.0)
	plbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	plbl.font_size = 34
	plbl.outline_size = 8
	plbl.modulate = Color(1.0, 0.86, 0.64)
	plbl.outline_modulate = Color(0.10, 0.14, 0.12)
	seaplane_cove_node.add_child(plbl)


func _build_coastal_boathouse() -> void:
	# Round 44: Studio Ghibli Ponyo Cliffside Coastal Boathouse nestled on the open NE turquoise bay!
	var bh_path := "res://assets/models/custom/ghibli_coastal_boathouse.glb"
	if not ResourceLoader.exists(bh_path):
		return
	var ps: PackedScene = load(bh_path)
	if ps == null:
		return
	var ang := -0.64
	var shore_r := 396.0
	for probe in range(34):
		var pr := 350.0 + float(probe) * 4.0
		if TerrainMath.get_height(cos(ang) * pr, sin(ang) * pr) <= GameConfig.WATER_LEVEL + 0.35:
			shore_r = pr - 1.5
			break
	var bx := cos(ang) * shore_r
	var bz := sin(ang) * shore_r
	var by := maxf(TerrainMath.get_height(bx, bz), GameConfig.WATER_LEVEL + 0.12)

	coastal_boathouse_node = Node3D.new()
	coastal_boathouse_node.name = "GhibliCoastalBoathouse"
	coastal_boathouse_node.position = Vector3(bx, by - 0.08, bz)
	coastal_boathouse_node.rotation_degrees = Vector3(0.0, -52.0, 0.0)
	coastal_boathouse_node.set_meta("coastal_boathouse", true)
	add_child(coastal_boathouse_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.22
	coastal_boathouse_node.add_child(inst)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(4.6, 3.6, 4.2)
	cs.shape = box
	cs.position = Vector3(0.0, 1.8, -0.4)
	sb.add_child(cs)
	coastal_boathouse_node.add_child(sb)

	var blgt := OmniLight3D.new()
	blgt.position = Vector3(0.0, 3.4, 2.2)
	blgt.light_color = Color(1.0, 0.84, 0.46)
	blgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.55
	blgt.omni_range = 17.0
	coastal_boathouse_node.add_child(blgt)

	var blbl := Label3D.new()
	blbl.text = "🏠 อู่เรือชายฝั่ง Ghibli"
	blbl.position = Vector3(0.0, 5.6, 0.0)
	blbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	blbl.font_size = 38
	blbl.pixel_size = 0.0080
	blbl.outline_size = 10
	blbl.modulate = Color(1.0, 0.90, 0.56)
	blbl.outline_modulate = Color(0.08, 0.14, 0.16)
	coastal_boathouse_node.add_child(blbl)


func _build_tidal_treasure_chest() -> void:
	# Round 44: Glowing Coastal Tidal Treasure Chest that washes onto sunlit bays during Tidal Drift events!
	tidal_treasure_spots.clear()
	var bay_angles := [-0.54, 0.62, 2.40]
	for ang_raw in bay_angles:
		var ang: float = float(ang_raw)
		var sr := 396.0
		for probe in range(34):
			var pr := 350.0 + float(probe) * 4.0
			if TerrainMath.get_height(cos(ang) * pr, sin(ang) * pr) <= GameConfig.WATER_LEVEL + 0.20:
				sr = pr + 0.8
				break
		var tx := cos(ang) * sr
		var tz := sin(ang) * sr
		var ty := maxf(TerrainMath.get_height(tx, tz), GameConfig.WATER_LEVEL + 0.10)
		tidal_treasure_spots.append(Vector3(tx, ty, tz))

	var tc_path := "res://assets/models/custom/ghibli_tidal_treasure_chest.glb"
	if not ResourceLoader.exists(tc_path):
		return
	var ps: PackedScene = load(tc_path)
	if ps == null:
		return
	var start_pos: Vector3 = tidal_treasure_spots[0] if not tidal_treasure_spots.is_empty() else Vector3(336.0, GameConfig.WATER_LEVEL + 0.12, -206.0)
	_tidal_base_y = start_pos.y

	tidal_treasure_node = Node3D.new()
	tidal_treasure_node.name = "GhibliTidalTreasureChest"
	tidal_treasure_node.position = start_pos
	tidal_treasure_node.visible = false
	tidal_treasure_node.set_meta("tidal_treasure_chest", true)
	add_child(tidal_treasure_node)
	tidal_treasure_active = false

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.32
	tidal_treasure_node.add_child(inst)

	var tlgt := OmniLight3D.new()
	tlgt.position = Vector3(0.0, 2.0, 0.0)
	tlgt.light_color = Color(0.28, 0.96, 1.0)
	tlgt.light_energy = 4.0 if GameConfig.time_of_day == "twilight" else 2.2
	tlgt.omni_range = 16.0
	tidal_treasure_node.add_child(tlgt)

	var tlbl := Label3D.new()
	tlbl.text = "💎 หีบสมบัติลอยทะเล"
	tlbl.position = Vector3(0.0, 3.6, 0.0)
	tlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	tlbl.font_size = 42
	tlbl.pixel_size = 0.0085
	tlbl.outline_size = 11
	tlbl.modulate = Color(0.46, 0.98, 1.0)
	tlbl.outline_modulate = Color(0.06, 0.16, 0.22)
	tidal_treasure_node.add_child(tlbl)


func _build_whisper_antique_shop() -> void:
	# Round 45: Whisper of the Heart Cliffside Clockwork Antique Shop on the scenic NW hillside!
	var sh_path := "res://assets/models/custom/ghibli_whisper_antique_shop.glb"
	if not ResourceLoader.exists(sh_path):
		return
	var ps: PackedScene = load(sh_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var sx := -112.0 * ws
	var sz := -66.0 * ws
	var sy := maxf(TerrainMath.get_height(sx, sz), GameConfig.WATER_LEVEL + 1.2)

	whisper_shop_node = Node3D.new()
	whisper_shop_node.name = "GhibliWhisperAntiqueShop"
	whisper_shop_node.position = Vector3(sx, sy - 0.14, sz)
	whisper_shop_node.rotation_degrees = Vector3(0.0, 42.0, 0.0)
	whisper_shop_node.set_meta("whisper_antique_shop", true)
	add_child(whisper_shop_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.24
	whisper_shop_node.add_child(inst)
	_antique_clock_hand = inst.find_child("AntiqueClockHand", true, false) as Node3D
	_add_grounded_skirt(whisper_shop_node, 3.45, 3.25, 0.06, Color(0.50, 0.48, 0.44), false, 8, 2.20, 1.25)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(5.6, 5.2, 4.4)
	cs.shape = box
	cs.position = Vector3(0.0, 2.6, 0.0)
	sb.add_child(cs)
	whisper_shop_node.add_child(sb)

	var slgt := OmniLight3D.new()
	slgt.position = Vector3(0.0, 3.6, 3.2)
	slgt.light_color = Color(1.0, 0.86, 0.48)
	slgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 1.75
	slgt.omni_range = 18.0
	whisper_shop_node.add_child(slgt)

	var slbl := Label3D.new()
	slbl.text = "🕰️ ร้านของเก่านาฬิกาไขลาน"
	slbl.position = Vector3(0.0, 8.4, 0.0)
	slbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	slbl.font_size = 40
	slbl.pixel_size = 0.0085
	slbl.outline_size = 11
	slbl.modulate = Color(1.0, 0.90, 0.56)
	slbl.outline_modulate = Color(0.12, 0.10, 0.08)
	whisper_shop_node.add_child(slbl)


func _build_sunflower_windmill() -> void:
	# Round 45: Giant Sunlit Studio Ghibli Sunflower Windmill Gazebo on the open SE-S sunlit ridge!
	var sw_path := "res://assets/models/custom/ghibli_sunflower_windmill.glb"
	if not ResourceLoader.exists(sw_path):
		return
	var ps: PackedScene = load(sw_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var wx := 84.0 * ws
	var wz := 96.0 * ws
	var wy := maxf(TerrainMath.get_height(wx, wz), GameConfig.WATER_LEVEL + 1.2)

	sunflower_windmill_node = Node3D.new()
	sunflower_windmill_node.name = "GhibliSunflowerWindmill"
	sunflower_windmill_node.position = Vector3(wx, wy - 0.14, wz)
	sunflower_windmill_node.rotation_degrees = Vector3(0.0, -142.0, 0.0)
	sunflower_windmill_node.set_meta("sunflower_windmill", true)
	add_child(sunflower_windmill_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.22
	sunflower_windmill_node.add_child(inst)
	_sunflower_wheel = inst.find_child("SunflowerWheel", true, false) as Node3D
	_add_grounded_skirt(sunflower_windmill_node, 3.35, 3.35, 0.06, Color(0.54, 0.50, 0.42), true, 10, 1.60, 1.05)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 2.65
	cyl.height = 6.2
	cs.shape = cyl
	cs.position = Vector3(0.0, 3.1, 0.0)
	sb.add_child(cs)
	sunflower_windmill_node.add_child(sb)

	var wlgt := OmniLight3D.new()
	wlgt.position = Vector3(0.0, 5.4, 2.8)
	wlgt.light_color = Color(1.0, 0.90, 0.38)
	wlgt.light_energy = 3.6 if GameConfig.time_of_day == "twilight" else 1.65
	wlgt.omni_range = 19.0
	sunflower_windmill_node.add_child(wlgt)

	var wlbl := Label3D.new()
	wlbl.text = "🌻 กังหันดอกทานตะวัน Ghibli"
	wlbl.position = Vector3(0.0, 9.5, 0.0)
	wlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	wlbl.font_size = 40
	wlbl.pixel_size = 0.0085
	wlbl.outline_size = 11
	wlbl.modulate = Color(1.0, 0.94, 0.44)
	wlbl.outline_modulate = Color(0.14, 0.12, 0.06)
	sunflower_windmill_node.add_child(wlbl)


func _build_bamboo_moon_shrine() -> void:
	# Round 46: Princess Kaguya Bamboo Moon-Shrine Pavilion on the wide-open Eastern sunlit hillside!
	var sh_path := "res://assets/models/custom/ghibli_bamboo_moon_shrine.glb"
	if not ResourceLoader.exists(sh_path):
		return
	var ps: PackedScene = load(sh_path)
	if ps == null:
		return
	var ws := GameConfig.WORLD_SCALE
	var sx := 112.0 * ws
	var sz := 4.0 * ws
	var sy := maxf(TerrainMath.get_height(sx, sz), GameConfig.WATER_LEVEL + 1.4)

	bamboo_moon_shrine_node = Node3D.new()
	bamboo_moon_shrine_node.name = "GhibliBambooMoonShrine"
	bamboo_moon_shrine_node.position = Vector3(sx, sy - 0.14, sz)
	bamboo_moon_shrine_node.rotation_degrees = Vector3(0.0, -90.0, 0.0)
	bamboo_moon_shrine_node.set_meta("bamboo_moon_shrine", true)
	add_child(bamboo_moon_shrine_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.22
	bamboo_moon_shrine_node.add_child(inst)
	_moon_altar_orb = inst.find_child("MoonAltarOrb", true, false) as Node3D
	if is_instance_valid(_moon_altar_orb):
		_moon_altar_base_y = _moon_altar_orb.position.y
	_add_grounded_skirt(bamboo_moon_shrine_node, 5.20, 5.20, 0.06, Color(0.46, 0.50, 0.44), true, 12, 2.00, 1.15)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 4.2
	cyl.height = 0.95
	cs.shape = cyl
	cs.position = Vector3(0.0, 0.45, 0.0)
	sb.add_child(cs)
	bamboo_moon_shrine_node.add_child(sb)

	var mlgt := OmniLight3D.new()
	mlgt.position = Vector3(0.0, 4.2, 0.0)
	mlgt.light_color = Color(1.0, 0.94, 0.62)
	mlgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 1.85
	mlgt.omni_range = 22.0
	bamboo_moon_shrine_node.add_child(mlgt)

	var mlbl := Label3D.new()
	mlbl.text = "🎋 ศาลเจ้าไผ่จันทราคางุยะ"
	mlbl.position = Vector3(0.0, 9.9, 0.0)
	mlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	mlbl.font_size = 40
	mlbl.pixel_size = 0.0085
	mlbl.outline_size = 11
	mlbl.modulate = Color(0.82, 1.0, 0.88)
	mlbl.outline_modulate = Color(0.08, 0.14, 0.10)
	bamboo_moon_shrine_node.add_child(mlbl)


func update_starlight_balloon_pose(angle_rad: float, t_sec: float = 0.0) -> void:
	if not is_instance_valid(starlight_balloon_node):
		return
	var bx := cos(angle_rad) * starlight_balloon_orbit_rx
	var bz := sin(angle_rad) * starlight_balloon_orbit_rz
	var ground_y := maxf(TerrainMath.get_height(bx, bz), GameConfig.WATER_LEVEL + 1.0)
	var by := ground_y + 24.5 + sin(t_sec * 1.15) * 1.35
	starlight_balloon_node.position = Vector3(bx, by, bz)
	starlight_balloon_node.rotation.y = -angle_rad
	starlight_balloon_node.rotation.z = sin(t_sec * 0.85) * 0.045
	if is_instance_valid(_balloon_burner_flame):
		var pulse := 0.88 + 0.24 * sin(t_sec * 9.5)
		_balloon_burner_flame.scale = Vector3(pulse, 0.85 + 0.30 * absf(sin(t_sec * 7.2)), pulse)


func _build_starlight_balloon_and_parcel() -> void:
	# Round 46: Cruising Ghibli Starlight Hot-Air Balloon + Parachuting Starlight Moon Parcel Drop!
	var b_path := "res://assets/models/custom/ghibli_starlight_balloon.glb"
	if ResourceLoader.exists(b_path):
		var ps: PackedScene = load(b_path)
		if ps != null:
			starlight_balloon_node = Node3D.new()
			starlight_balloon_node.name = "GhibliStarlightBalloon"
			starlight_balloon_node.set_meta("starlight_balloon", true)
			add_child(starlight_balloon_node)

			var binst := ps.instantiate() as Node3D
			binst.scale = Vector3.ONE * 1.48
			starlight_balloon_node.add_child(binst)
			_balloon_burner_flame = binst.find_child("BalloonBurnerFlame", true, false) as Node3D

			var blgt := OmniLight3D.new()
			blgt.position = Vector3(0.0, 4.2, 0.0)
			blgt.light_color = Color(1.0, 0.80, 0.36)
			blgt.light_energy = 4.6 if GameConfig.time_of_day == "twilight" else 2.2
			blgt.omni_range = 28.0
			starlight_balloon_node.add_child(blgt)

			var blbl := Label3D.new()
			blbl.text = "🎈 บอลลูนแสงจันทร์ Ghibli"
			blbl.position = Vector3(0.0, 14.5, 0.0)
			blbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			blbl.font_size = 44
			blbl.pixel_size = 0.011
			blbl.outline_size = 12
			blbl.modulate = Color(1.0, 0.94, 0.56)
			blbl.outline_modulate = Color(0.12, 0.10, 0.20)
			starlight_balloon_node.add_child(blbl)
			update_starlight_balloon_pose(starlight_balloon_angle, 0.0)

	# Build reusable Starlight Moon Parcel node (dropped from balloon by GameWorld!)
	moon_parcel_node = Node3D.new()
	moon_parcel_node.name = "StarlightMoonParcel"
	moon_parcel_node.visible = false
	moon_parcel_active = false
	moon_parcel_falling = false
	add_child(moon_parcel_node)

	var chest_mat := StandardMaterial3D.new()
	chest_mat.albedo_color = Color(0.20, 0.30, 0.62)
	chest_mat.roughness = 0.34
	chest_mat.metallic = 0.25
	var trim_mat := StandardMaterial3D.new()
	trim_mat.albedo_color = Color(1.0, 0.84, 0.30)
	trim_mat.roughness = 0.22
	trim_mat.metallic = 0.82
	trim_mat.emission_enabled = true
	trim_mat.emission = Color(1.0, 0.86, 0.36)
	trim_mat.emission_energy_multiplier = 1.6

	var cbox := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(1.18, 0.86, 0.96)
	cbox.mesh = bm
	cbox.material_override = chest_mat
	cbox.position = Vector3(0.0, 0.52, 0.0)
	moon_parcel_node.add_child(cbox)

	var band := MeshInstance3D.new()
	var band_m := BoxMesh.new()
	band_m.size = Vector3(1.24, 0.20, 1.02)
	band.mesh = band_m
	band.material_override = trim_mat
	band.position = Vector3(0.0, 0.58, 0.0)
	moon_parcel_node.add_child(band)

	var orb := MeshInstance3D.new()
	var om := SphereMesh.new()
	om.radius = 0.26
	om.height = 0.52
	orb.mesh = om
	orb.material_override = trim_mat
	orb.position = Vector3(0.0, 1.20, 0.0)
	moon_parcel_node.add_child(orb)

	# Soft cream-gold descent parachute (visible only while floating down from balloon!)
	_moon_parcel_chute = Node3D.new()
	_moon_parcel_chute.name = "MoonParcelChute"
	var canopy_mat := StandardMaterial3D.new()
	canopy_mat.albedo_color = Color(0.98, 0.94, 0.82)
	canopy_mat.roughness = 0.52
	var canopy := MeshInstance3D.new()
	var cm := SphereMesh.new()
	cm.radius = 1.65
	cm.height = 1.65
	cm.is_hemisphere = true
	canopy.mesh = cm
	canopy.material_override = canopy_mat
	canopy.position = Vector3(0.0, 3.15, 0.0)
	_moon_parcel_chute.add_child(canopy)
	moon_parcel_node.add_child(_moon_parcel_chute)

	# Luminous translucent vertical starlight sky beacon so players spot the parcel across hills!
	var beam_mat := StandardMaterial3D.new()
	beam_mat.albedo_color = Color(1.0, 0.92, 0.48, 0.24)
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	beam_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var beam := MeshInstance3D.new()
	var beam_m := CylinderMesh.new()
	beam_m.top_radius = 0.36
	beam_m.bottom_radius = 0.72
	beam_m.height = 24.0
	beam.mesh = beam_m
	beam.material_override = beam_mat
	beam.position = Vector3(0.0, 12.2, 0.0)
	moon_parcel_node.add_child(beam)
	_moon_parcel_beam = beam

	var plgt := OmniLight3D.new()
	plgt.position = Vector3(0.0, 1.8, 0.0)
	plgt.light_color = Color(1.0, 0.92, 0.50)
	plgt.light_energy = 3.6
	plgt.omni_range = 16.0
	moon_parcel_node.add_child(plgt)

	var plbl := Label3D.new()
	plbl.text = "🎁 กล่องสมบัติแสงจันทร์!"
	plbl.position = Vector3(0.0, 2.8, 0.0)
	plbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	plbl.font_size = 38
	plbl.pixel_size = 0.0085
	plbl.outline_size = 10
	plbl.modulate = Color(1.0, 0.94, 0.56)
	plbl.outline_modulate = Color(0.12, 0.10, 0.22)
	moon_parcel_node.add_child(plbl)


func _build_dragon_guardians() -> void:
	var dg_path := "res://assets/models/custom/stone_dragon_guardian.glb"
	if not ResourceLoader.exists(dg_path):
		return
	var ps: PackedScene = load(dg_path)
	if ps == null:
		return

	var dg_root := Node3D.new()
	dg_root.name = "StoneDragonGuardians"
	add_child(dg_root)
	dragon_statue_count = 0

	# Twin Ancient Stone Dragon Statues flanking Crown Forge's South Courtyard entrance!
	var crown: Vector3 = GameConfig.POI_LOCATIONS[0]["pos"]
	var specs := [
		{"pos": Vector2(crown.x - 6.8, crown.z + 19.2), "rot": 22.0},
		{"pos": Vector2(crown.x + 6.8, crown.z + 19.2), "rot": -22.0},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "StoneDragonGuardian_%d" % idx
		holder.position = Vector3(p.x, gy - 0.04, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		dg_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)

		# Solid carved mossy-stone foundation skirt beneath pedestal
		var smat := StandardMaterial3D.new()
		smat.albedo_color = Color(0.50, 0.52, 0.46)
		smat.roughness = 0.85
		var bm := CylinderMesh.new()
		bm.top_radius = 1.15
		bm.bottom_radius = 1.32
		bm.height = 0.90
		bm.radial_segments = 10
		bm.material = smat
		var bmi := MeshInstance3D.new()
		bmi.mesh = bm
		bmi.position = Vector3(0.0, -0.42, 0.0)
		holder.add_child(bmi)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bshape := BoxShape3D.new()
		bshape.size = Vector3(1.85, 2.8, 2.05)
		cs.shape = bshape
		cs.position = Vector3(0.0, 1.4, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var elgt := OmniLight3D.new()
		elgt.position = Vector3(0.0, 2.25, 0.65)
		elgt.light_color = Color(0.24, 0.98, 0.68)
		elgt.light_energy = 1.6 if GameConfig.time_of_day == "twilight" else 0.7
		elgt.omni_range = 6.5
		holder.add_child(elgt)

		dragon_statue_count += 1


func _build_clock_belltower() -> void:
	var ct_path := "res://assets/models/custom/fantasy_clock_belltower.glb"
	if not ResourceLoader.exists(ct_path):
		return
	var ps: PackedScene = load(ct_path)
	if ps == null:
		return

	var crown: Vector3 = GameConfig.POI_LOCATIONS[0]["pos"]
	var cx := crown.x
	var cz := crown.z - 16.5
	var cy := TerrainMath.get_height(cx, cz)

	clock_tower_node = Node3D.new()
	clock_tower_node.name = "RoyalClockBelltower"
	clock_tower_node.position = Vector3(cx, cy - 0.06, cz)
	add_child(clock_tower_node)

	var inst := ps.instantiate() as Node3D
	clock_tower_node.add_child(inst)
	_clock_hand = inst.find_child("ClockHand", true, false) as Node3D

	var hand_mat := StandardMaterial3D.new()
	hand_mat.albedo_color = Color(0.10, 0.14, 0.24)
	hand_mat.metallic = 0.72
	hand_mat.roughness = 0.24
	hand_mat.emission_enabled = false
	for mi in inst.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m == null:
			continue
		var surf_cnt := m.mesh.get_surface_count() if m.mesh != null else m.get_surface_override_material_count()
		var is_hand := (m == _clock_hand) or (m.name == "ClockHand") or (_clock_hand != null and _clock_hand.is_ancestor_of(m))
		for s in range(surf_cnt):
			if is_hand:
				m.set_surface_override_material(s, hand_mat)
			else:
				var src_mat := m.get_surface_override_material(s)
				if src_mat == null and m.mesh != null:
					src_mat = m.mesh.surface_get_material(s)
				if src_mat is StandardMaterial3D:
					var sm := src_mat as StandardMaterial3D
					var mname := sm.resource_name.to_lower()
					if ("face" in mname) or ("dial" in mname) or (sm.emission_enabled and sm.albedo_color.r > 0.85 and sm.albedo_color.g > 0.82 and sm.albedo_color.b > 0.75):
						var dmat := sm.duplicate() as StandardMaterial3D
						dmat.emission_energy_multiplier = 0.22
						dmat.albedo_color = Color(0.95, 0.92, 0.84)
						m.set_surface_override_material(s, dmat)

	# Warm carved sandstone plinth beneath base
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(0.56, 0.53, 0.46)
	smat.roughness = 0.85
	var bm := CylinderMesh.new()
	bm.top_radius = 2.30
	bm.bottom_radius = 2.55
	bm.height = 1.0
	bm.radial_segments = 12
	bm.material = smat
	var bmi := MeshInstance3D.new()
	bmi.mesh = bm
	bmi.position = Vector3(0.0, -0.45, 0.0)
	clock_tower_node.add_child(bmi)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var bshape := BoxShape3D.new()
	bshape.size = Vector3(3.8, 10.5, 3.8)
	cs.shape = bshape
	cs.position = Vector3(0.0, 5.25, 0.0)
	sb.add_child(cs)
	clock_tower_node.add_child(sb)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 6.5, 2.6)
	lgt.light_color = Color(1.0, 0.88, 0.56)
	lgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.2
	lgt.omni_range = 16.0
	clock_tower_node.add_child(lgt)


func _build_market_stalls() -> void:
	var st_path := "res://assets/models/custom/fantasy_market_stall.glb"
	if not ResourceLoader.exists(st_path):
		return
	var ps: PackedScene = load(st_path)
	if ps == null:
		return

	var st_root := Node3D.new()
	st_root.name = "FantasyMarketStalls"
	add_child(st_root)
	market_stall_count = 0

	var specs := [
		{"poi_idx": 0, "off": Vector2(8.5, -0.5), "rot": -90.0},
		{"poi_idx": 1, "off": Vector2(-9.5, 2.0), "rot": 90.0},
		{"poi_idx": 2, "off": Vector2(-8.0, -4.0), "rot": 35.0},
		{"poi_idx": 3, "off": Vector2(-9.5, -3.5), "rot": 78.0},
		{"poi_idx": 4, "off": Vector2(-11.5, 6.5), "rot": 65.0},
	]
	for idx in range(specs.size()):
		var p_base: Vector3 = GameConfig.POI_LOCATIONS[int(specs[idx]["poi_idx"])]["pos"]
		var p_off: Vector2 = specs[idx]["off"]
		var p := Vector2(p_base.x + p_off.x, p_base.z + p_off.y)
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "MarketStall_%d" % idx
		holder.position = Vector3(p.x, gy - 0.02, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		st_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bshape := BoxShape3D.new()
		bshape.size = Vector3(3.6, 2.7, 2.3)
		cs.shape = bshape
		cs.position = Vector3(0.0, 1.35, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var mlgt := OmniLight3D.new()
		mlgt.position = Vector3(1.5, 2.1, 1.2)
		mlgt.light_color = Color(1.0, 0.80, 0.36)
		mlgt.light_energy = 2.0 if GameConfig.time_of_day == "twilight" else 0.9
		mlgt.omni_range = 10.0
		holder.add_child(mlgt)

		market_stall_count += 1


func _build_boss_altar() -> void:
	var ba_path := "res://assets/models/custom/boss_arcane_altar.glb"
	if not ResourceLoader.exists(ba_path):
		return
	var ps: PackedScene = load(ba_path)
	if ps == null:
		return

	var ws := GameConfig.WORLD_SCALE
	var ax := 62.0 * ws
	var az := 56.0 * ws
	var ay := TerrainMath.get_height(ax, az)

	boss_altar_node = Node3D.new()
	boss_altar_node.name = "ArcaneTitanBossAltar"
	boss_altar_node.position = Vector3(ax, ay - 0.05, az)
	add_child(boss_altar_node)

	var inst := ps.instantiate() as Node3D
	boss_altar_node.add_child(inst)

	# Deep octagonal mossy ruin-stone plinth beneath altar dais so pylons stay flush on hills
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(0.34, 0.36, 0.34)
	smat.roughness = 0.84
	var cm := CylinderMesh.new()
	cm.top_radius = 4.88
	cm.bottom_radius = 5.45
	cm.height = 1.6
	cm.radial_segments = 8
	cm.material = smat
	var cmi := MeshInstance3D.new()
	cmi.mesh = cm
	cmi.position = Vector3(0.0, -0.78, 0.0)
	boss_altar_node.add_child(cmi)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 3.6, 0.0)
	lgt.light_color = Color(0.76, 0.34, 1.0)
	lgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 2.0
	lgt.omni_range = 24.0
	boss_altar_node.add_child(lgt)


func _build_observatory_gazebos() -> void:
	var obs_path := "res://assets/models/custom/fantasy_observatory_gazebo.glb"
	if not ResourceLoader.exists(obs_path):
		return
	var ps: PackedScene = load(obs_path)
	if ps == null:
		return

	var obs_root := Node3D.new()
	obs_root.name = "StarlightObservatories"
	add_child(obs_root)
	observatory_count = 0
	_astrolabe_rings.clear()

	# 2 Royal Starlight Observatory Gazebos perched on scenic dry hills well clear of the Viaduct Ring!
	var specs := [
		{"pos": Vector2(-41.0, -64.0), "rot": 28.0},
		{"pos": Vector2(54.0, -36.0), "rot": -42.0},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "StarlightObservatory_%d" % idx
		holder.position = Vector3(p.x, gy - 0.08, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		obs_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)
		var ar := inst.find_child("AstrolabeRing", true, false) as Node3D
		if ar != null:
			_astrolabe_rings.append(ar)

		# Solid carved-stone foundation cylinder dynamically reaching hillside ground!
		_add_grounded_skirt(holder, 3.85, 3.85, 0.06, Color(0.46, 0.48, 0.50), true, 12, 1.85, 1.05)

		# Walkable terrace floor collider + central astrolabe pedestal collider
		var sb := StaticBody3D.new()
		var cs_fl := CollisionShape3D.new()
		var fl_sh := CylinderShape3D.new()
		fl_sh.radius = 3.55
		fl_sh.height = 0.50
		cs_fl.shape = fl_sh
		cs_fl.position = Vector3(0.0, 0.25, 0.0)
		sb.add_child(cs_fl)
		var cs_ped := CollisionShape3D.new()
		var ped_sh := CylinderShape3D.new()
		ped_sh.radius = 0.62
		ped_sh.height = 2.4
		cs_ped.shape = ped_sh
		cs_ped.position = Vector3(0.0, 1.4, 0.0)
		sb.add_child(cs_ped)
		holder.add_child(sb)

		var olgt := OmniLight3D.new()
		olgt.position = Vector3(0.0, 2.8, 0.0)
		olgt.light_color = Color(0.34, 0.90, 1.0)
		olgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.4
		olgt.omni_range = 18.0
		holder.add_child(olgt)

		observatory_count += 1


func _build_waterwheel_mills() -> void:
	var mill_path := "res://assets/models/custom/fantasy_waterwheel_mill.glb"
	if not ResourceLoader.exists(mill_path):
		return
	var ps: PackedScene = load(mill_path)
	if ps == null:
		return

	var mill_root := Node3D.new()
	mill_root.name = "FantasyWaterwheelMills"
	add_child(mill_root)
	waterwheel_mill_count = 0
	_waterwheel_blades.clear()

	# Round 83: Anchor both Waterwheel Mills directly on TerrainMath.WATERWHEEL_MILL_SPECS flat terraces (r=6.5m @ WATER_LEVEL + 1.05)!
	# Cottage sits 100% level (0 sloped-earth clipping!) while the +X oak waterwheel extends cleanly into the real river channel!
	for idx in range(TerrainMath.WATERWHEEL_MILL_SPECS.size()):
		var spec: Dictionary = TerrainMath.WATERWHEEL_MILL_SPECS[idx]
		var info := TerrainMath.get_river_crossing_info(spec["seed"] as Vector2)
		var r_normal: Vector2 = info["normal"]
		var side_sgn: float = float(spec["side"])
		var bank_pos: Vector2 = spec["terrace"] as Vector2
		var to_river: Vector2 = (-r_normal * side_sgn).normalized()
		# Place cottage flush on flat terrace (WATER_LEVEL + 1.05 = -0.75m) so walls never clip hills & wheel (-1.27m) dips into river!
		var mill_y: float = float(spec["height"])

		var holder := Node3D.new()
		holder.name = "WaterwheelMill_%d" % idx
		holder.position = Vector3(bank_pos.x, mill_y, bank_pos.y)
		# Local +X points directly into river (to_river); local ±Z runs strictly parallel to river flow!
		holder.rotation = Vector3(0.0, atan2(-to_river.y, to_river.x), 0.0)
		holder.set_meta("waterwheel_mill", true)
		holder.set_meta("river_tangent", info["tangent"])
		mill_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)
		var wb := inst.find_child("WaterwheelBlade", true, false) as Node3D
		if wb != null:
			_waterwheel_blades.append(wb)
		_fwb().dress_waterwheel_mill(holder, idx)

		# Solid cottage + outer wheel pier collision matching upgraded human-scale mill GLB!
		var sb := StaticBody3D.new()
		_add_box_collider(sb, Vector3(-0.35, 2.75, 0.0), Vector3(5.95, 5.5, 6.95))
		_add_box_collider(sb, Vector3(3.35, 1.05, 0.0), Vector3(1.85, 3.6, 4.15))
		holder.add_child(sb)

		var mlgt := OmniLight3D.new()
		mlgt.position = Vector3(-0.35, 3.3, 4.2)
		mlgt.light_color = Color(1.0, 0.78, 0.36)
		mlgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.2
		mlgt.omni_range = 18.0
		holder.add_child(mlgt)
		waterwheel_mill_count += 1


func _build_stone_arch_bridges() -> void:
	var br_path := "res://assets/models/custom/fantasy_stone_arch_bridge.glb"
	if not ResourceLoader.exists(br_path):
		return
	var ps: PackedScene = load(br_path)
	if ps == null:
		return

	var br_root := Node3D.new()
	br_root.name = "FantasyStoneArchBridges"
	add_child(br_root)
	stone_bridge_count = 0

	# 4 True 1:1 Human-Scale Ghibli Stone Arch River Bridges mathematically aligned 90° perpendicular
	# to TerrainMath.RIVER_WAYPOINTS, spanning cleanly from dry riverbank to dry riverbank!
	var crossing_seeds: Array[Vector2] = [
		Vector2(-45.6, -108.0),  # NW Meltwater River Crossing
		Vector2(114.0, 162.0),   # SE River Outlet Crossing (well clear of Lagoon basin; dry banks on all seeds!)
		Vector2(85.5, -44.5),    # Sunstone Highway River Bridge
		Vector2(81.5, 7.5),      # Oasis Sandstone Highway River Bridge
	]
	for idx in range(crossing_seeds.size()):
		var info := TerrainMath.get_river_crossing_info(crossing_seeds[idx])
		var mid: Vector2 = info["mid"]
		var normal: Vector2 = info["normal"]
		var left_y: float = float(info["left_y"])
		var right_y: float = float(info["right_y"])
		var span_w: float = clampf(float(info["span_width"]) + 1.2, 18.5, 34.0)
		var half_span: float = span_w * 0.5
		var span_scale_x: float = span_w / 22.0
		# Seat bridge cleanly on graded dry abutment terraces so entrance aprons & lanterns sit strictly ABOVE surrounding terrain!
		var end_l_pt: Vector2 = mid - normal * half_span
		var end_r_pt: Vector2 = mid + normal * half_span
		var end_l_y: float = TerrainMath.get_height(end_l_pt.x, end_l_pt.y)
		var end_r_y: float = TerrainMath.get_height(end_r_pt.x, end_r_pt.y)
		var bank_ref_y: float = maxf(minf(left_y, right_y), maxf(end_l_y, end_r_y))
		var bridge_y: float = clampf(bank_ref_y + 0.08, GameConfig.WATER_LEVEL + 0.65, GameConfig.WATER_LEVEL + 4.20)

		var holder := Node3D.new()
		holder.name = "StoneArchBridge_%d" % idx
		holder.position = Vector3(mid.x, bridge_y, mid.y)
		# Local +X spans strictly along river normal (100% perpendicular to river flow!)
		holder.rotation = Vector3(0.0, atan2(-normal.y, normal.x), 0.0)
		holder.scale = Vector3.ONE
		holder.set_meta("river_bridge", true)
		holder.set_meta("bridge_span_len", span_w)
		holder.set_meta("bridge_span_axis", "X")
		br_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		# Scale ONLY length along span X so parapet height (0.86m), deck width (4.2m) & lanterns stay 1:1 human scale!
		inst.scale = Vector3(span_scale_x, 1.0, 1.0)
		holder.add_child(inst)

		# Smooth walkable 6-segment arched deck collider + dry-bank approach ramps + low parapet guards (unscaled StaticBody3D!)
		var sb := StaticBody3D.new()
		sb.name = "StoneBridgeCollision"
		var n_seg: int = 6
		for si in range(n_seg):
			var u0: float = float(si) / float(n_seg)
			var u1: float = float(si + 1) / float(n_seg)
			var x0: float = -half_span + u0 * span_w
			var x1: float = -half_span + u1 * span_w
			var y0: float = 1.35 * pow(sin(u0 * PI), 1.15)
			var y1: float = 1.35 * pow(sin(u1 * PI), 1.15)
			_add_ramp_collider(sb, Vector3(x0, y0, 0.0), Vector3(x1, y1, 0.0), 3.92)
		# Smooth dry-bank approach ramps at both ends connecting deck Z=0.0 right down to exact bank terrain!
		var end_l_w: Vector3 = holder.transform * Vector3(-(half_span + 2.4), 0.0, 0.0)
		var end_r_w: Vector3 = holder.transform * Vector3((half_span + 2.4), 0.0, 0.0)
		var local_yl: float = clampf(TerrainMath.get_height(end_l_w.x, end_l_w.z) - bridge_y, -1.6, 1.4)
		var local_yr: float = clampf(TerrainMath.get_height(end_r_w.x, end_r_w.z) - bridge_y, -1.6, 1.4)
		_add_ramp_collider(sb, Vector3(-(half_span + 2.4), local_yl, 0.0), Vector3(-half_span + 0.2, 0.04, 0.0), 4.05)
		_add_ramp_collider(sb, Vector3(half_span - 0.2, 0.04, 0.0), Vector3(half_span + 2.4, local_yr, 0.0), 4.05)
		# Slim side parapet guard colliders along Z = ±2.02 (center 3.75m carriageway completely open!)
		for sz in [-2.02, 2.02]:
			_add_box_collider(sb, Vector3(0.0, 1.15, sz), Vector3(span_w - 0.8, 1.45, 0.30))
		# Stone abutments under both ends of the deck
		for side_x in [-1.0, 1.0]:
			_add_box_collider(sb, Vector3(side_x * 10.02 * span_scale_x, -2.43, 0.0), Vector3(1.95 * span_scale_x, 4.35, 4.72))
		holder.add_child(sb)

		var blgt := OmniLight3D.new()
		blgt.position = Vector3(0.0, 3.2, 0.0)
		blgt.light_color = Color(0.52, 0.92, 1.0)
		blgt.light_energy = 2.6 if GameConfig.time_of_day == "twilight" else 1.1
		blgt.omni_range = 18.0
		holder.add_child(blgt)
		stone_bridge_count += 1


func _build_royal_bounty_boards() -> void:
	var bb_path := "res://assets/models/custom/royal_bounty_board.glb"
	if not ResourceLoader.exists(bb_path):
		return
	var ps: PackedScene = load(bb_path)
	if ps == null:
		return

	var bb_root := Node3D.new()
	bb_root.name = "RoyalBountyBoards"
	add_child(bb_root)
	bounty_board_count = 0
	_bounty_crests.clear()

	var specs := [
		{"poi_idx": 0, "off": Vector2(-10.5, 11.5), "rot": 35.0},
		{"poi_idx": 1, "off": Vector2(10.0, 10.0), "rot": -22.0},
	]
	for idx in range(specs.size()):
		var p_base: Vector3 = GameConfig.POI_LOCATIONS[int(specs[idx]["poi_idx"])]["pos"]
		var p_off: Vector2 = specs[idx]["off"]
		var p := Vector2(p_base.x + p_off.x, p_base.z + p_off.y)
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "RoyalBountyBoard_%d" % idx
		holder.position = Vector3(p.x, gy - 0.04, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		bb_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)
		var crest := inst.find_child("BountyCrest", true, false) as Node3D
		if crest != null:
			crest.set_meta("base_y", crest.position.y)
			_bounty_crests.append(crest)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var bsh := BoxShape3D.new()
		bsh.size = Vector3(2.2, 2.4, 0.7)
		cs.shape = bsh
		cs.position = Vector3(0.0, 1.2, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var gl := OmniLight3D.new()
		gl.position = Vector3(0.0, 2.9, 0.0)
		gl.light_color = Color(1.0, 0.84, 0.28)
		gl.light_energy = 2.4 if GameConfig.time_of_day == "twilight" else 1.2
		gl.omni_range = 10.0
		holder.add_child(gl)
		bounty_board_count += 1


func _build_wishing_fountains() -> void:
	var f_path := "res://assets/models/custom/fountain_wishing_shrine.glb"
	if not ResourceLoader.exists(f_path):
		return
	var ps: PackedScene = load(f_path)
	if ps == null:
		return

	var root_n := Node3D.new()
	root_n.name = "RoyalWishingFountains"
	add_child(root_n)
	wishing_fountain_count = 0
	_wishing_lotuses.clear()

	var specs := [
		{"pos": Vector2(28.0, -38.0), "rot": 24.0},
		{"pos": Vector2(-56.0, 26.0), "rot": -32.0},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "WishingFountain_%d" % idx
		holder.position = Vector3(p.x, gy - 0.12, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		root_n.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)
		var wl := inst.find_child("WishingLotus", true, false) as Node3D
		if wl != null:
			wl.set_meta("base_y", wl.position.y)
			_wishing_lotuses.append(wl)

		# Marble plinth skirting + cylindrical basin collision
		var pmat := StandardMaterial3D.new()
		pmat.albedo_color = Color(0.86, 0.88, 0.92)
		pmat.roughness = 0.50
		var pm := CylinderMesh.new()
		pm.top_radius = 2.42
		pm.bottom_radius = 2.55
		pm.height = 1.4
		pm.material = pmat
		var pmi := MeshInstance3D.new()
		pmi.mesh = pm
		pmi.position = Vector3(0.0, -0.65, 0.0)
		holder.add_child(pmi)

		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = 2.15
		cyl.height = 2.4
		cs.shape = cyl
		cs.position = Vector3(0.0, 1.2, 0.0)
		sb.add_child(cs)
		holder.add_child(sb)

		var flgt := OmniLight3D.new()
		flgt.position = Vector3(0.0, 2.75, 0.0)
		flgt.light_color = Color(0.32, 0.92, 1.0)
		flgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.35
		flgt.omni_range = 14.0
		holder.add_child(flgt)
		if idx == 1:
			wishing_fountain_node = holder
			holder.set_meta("regional_shrine_id", "meadow_renewal")
			holder.set_meta("wishing_fountain_shrine", true)
			var mlbl := Label3D.new()
			mlbl.text = "🌿 ศาลเจ้าน้ำพุแห่งทุ่งหญ้า [E]"
			mlbl.position = Vector3(0.0, 6.2, 0.0)
			mlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			mlbl.font_size = 40
			mlbl.pixel_size = 0.0085
			mlbl.outline_size = 10
			mlbl.modulate = Color(0.46, 0.98, 0.68)
			mlbl.outline_modulate = Color(0.06, 0.14, 0.08)
			holder.add_child(mlbl)
		wishing_fountain_count += 1


func _build_sakura_garden_arches() -> void:
	var a_path := "res://assets/models/custom/sakura_gazebo_arch.glb"
	if not ResourceLoader.exists(a_path):
		return
	var ps: PackedScene = load(a_path)
	if ps == null:
		return

	var root_n := Node3D.new()
	root_n.name = "SakuraGardenArches"
	add_child(root_n)
	sakura_arch_count = 0

	var specs := [
		{"pos": Vector2(-14.0, -24.0), "rot": 32.0},
		{"pos": Vector2(54.0, -48.0), "rot": -44.0},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var holder := Node3D.new()
		holder.name = "SakuraGardenArch_%d" % idx
		holder.position = Vector3(p.x, gy - 0.14, p.y)
		holder.rotation_degrees = Vector3(0.0, float(specs[idx]["rot"]), 0.0)
		root_n.add_child(holder)

		var inst := ps.instantiate() as Node3D
		holder.add_child(inst)

		# Side pillar plinths & pillar-only colliders (walk/ride cleanly through center archway!)
		var smat := StandardMaterial3D.new()
		smat.albedo_color = Color(0.50, 0.52, 0.56)
		smat.roughness = 0.78
		for sx in [-2.25, 2.25]:
			var pm := CylinderMesh.new()
			pm.top_radius = 0.50
			pm.bottom_radius = 0.58
			pm.height = 1.4
			pm.material = smat
			var pmi := MeshInstance3D.new()
			pmi.mesh = pm
			pmi.position = Vector3(sx, -0.65, 0.0)
			holder.add_child(pmi)

			var sb := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var cyl := CylinderShape3D.new()
			cyl.radius = 0.45
			cyl.height = 3.8
			cs.shape = cyl
			cs.position = Vector3(sx, 1.9, 0.0)
			sb.add_child(cs)
			holder.add_child(sb)

		var algt := OmniLight3D.new()
		algt.position = Vector3(0.0, 2.8, 0.0)
		algt.light_color = Color(1.0, 0.80, 0.46)
		algt.light_energy = 2.5 if GameConfig.time_of_day == "twilight" else 1.2
		algt.omni_range = 13.0
		holder.add_child(algt)
		sakura_arch_count += 1


func _ensure_sky_aurora_ribbons(tod: String) -> void:
	if is_instance_valid(_aurora_root):
		return
	var shader_path := "res://shaders/aurora_ribbon.gdshader"
	if not ResourceLoader.exists(shader_path):
		return
	var sh: Shader = load(shader_path)
	if sh == null:
		return

	var aur_root := Node3D.new()
	aur_root.name = "SkyAuroraRibbons"
	add_child(aur_root)
	_aurora_root = aur_root
	_aurora_entries.clear()

	# 3 wide arched luminous aurora curtain ribbons high across the horizon!
	var ws := GameConfig.WORLD_SCALE
	var ribbon_specs := [
		{"pos": Vector3(-18.0 * ws, 82.0, -145.0 * ws), "rot": Vector3(12.0, 14.0, 0.0), "w": 440.0, "h": 42.0, "c1": Color(0.16, 0.98, 0.72), "c2": Color(0.42, 0.34, 1.0)},
		{"pos": Vector3(58.0 * ws, 92.0, -125.0 * ws), "rot": Vector3(15.0, -28.0, 0.0), "w": 390.0, "h": 38.0, "c1": Color(0.24, 0.88, 1.0), "c2": Color(0.86, 0.34, 0.98)},
		{"pos": Vector3(-78.0 * ws, 86.0, 95.0 * ws), "rot": Vector3(14.0, 142.0, 0.0), "w": 370.0, "h": 38.0, "c1": Color(0.20, 0.96, 0.64), "c2": Color(0.32, 0.56, 1.0)},
	]
	for idx in range(ribbon_specs.size()):
		var spec: Dictionary = ribbon_specs[idx]
		var pm := PlaneMesh.new()
		pm.size = Vector2(float(spec["w"]), float(spec["h"]))
		pm.subdivide_width = 36
		pm.subdivide_depth = 6
		pm.orientation = PlaneMesh.FACE_Z

		var smat := ShaderMaterial.new()
		smat.shader = sh
		smat.set_shader_parameter("wave_speed", 0.28 + float(idx) * 0.07)

		var mi := MeshInstance3D.new()
		mi.name = "AuroraRibbon_%d" % idx
		mi.mesh = pm
		mi.material_override = smat
		mi.position = spec["pos"]
		mi.rotation_degrees = spec["rot"]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		aur_root.add_child(mi)
		_aurora_entries.append({"mat": smat, "c1": spec["c1"], "c2": spec["c2"]})
		aurora_ribbon_count += 1
	_apply_tod_aurora(tod)


func _apply_tod_aurora(tod: String) -> void:
	var show_aur := (tod == "twilight" or tod == "sunset")
	if show_aur and not is_instance_valid(_aurora_root):
		_ensure_sky_aurora_ribbons(tod)
		return
	if not is_instance_valid(_aurora_root):
		return
	_aurora_root.visible = show_aur
	if not show_aur:
		return
	for entry in _aurora_entries:
		var smat: ShaderMaterial = entry.get("mat") as ShaderMaterial
		if smat == null:
			continue
		if tod == "sunset":
			smat.set_shader_parameter("color_primary", Color(1.0, 0.62, 0.42))
			smat.set_shader_parameter("color_secondary", Color(0.76, 0.42, 0.96))
			smat.set_shader_parameter("intensity", 0.28)
		else:
			smat.set_shader_parameter("color_primary", entry["c1"])
			smat.set_shader_parameter("color_secondary", entry["c2"])
			smat.set_shader_parameter("intensity", 0.72)


func _build_sky_aurora_ribbons() -> void:
	aurora_ribbon_count = 0
	_aurora_root = null
	_aurora_entries.clear()
	var tod := _normalize_tod_id(GameConfig.time_of_day)
	if tod != "twilight" and tod != "sunset":
		return
	_ensure_sky_aurora_ribbons(tod)


func _build_wooden_bridges() -> void:
	var br_path := "res://assets/models/custom/fantasy_wooden_bridge.glb"
	if not ResourceLoader.exists(br_path):
		return
	var ps: PackedScene = load(br_path)
	if ps == null:
		return

	var br_root := Node3D.new()
	br_root.name = "FantasyWoodenBridges"
	add_child(br_root)
	bridge_count = 0

	# 2 True 1:1 Human-Scale Studio Ghibli Arched Cedar Footbridges spanning cleanly 90° perpendicular across real rivers!
	var crossing_seeds: Array[Vector2] = [
		Vector2(75.6, 34.8),    # Central Meadow River Crossing
		Vector2(115.0, 212.0),  # SE Oasis-Estuary River Crossing
	]
	for idx in range(crossing_seeds.size()):
		var info := TerrainMath.get_river_crossing_info(crossing_seeds[idx])
		var mid: Vector2 = info["mid"]
		var normal: Vector2 = info["normal"]
		var left_y: float = float(info["left_y"])
		var right_y: float = float(info["right_y"])
		var span_w: float = clampf(float(info["span_width"]) + 1.2, 17.0, 34.0)
		var half_span: float = span_w * 0.5
		var span_scale_z: float = span_w / 20.0
		var end_l_pt: Vector2 = mid - normal * half_span
		var end_r_pt: Vector2 = mid + normal * half_span
		var end_l_y: float = TerrainMath.get_height(end_l_pt.x, end_l_pt.y)
		var end_r_y: float = TerrainMath.get_height(end_r_pt.x, end_r_pt.y)
		var bank_ref_y: float = maxf(minf(left_y, right_y), maxf(end_l_y, end_r_y))
		var bridge_y: float = clampf(bank_ref_y + 0.06, GameConfig.WATER_LEVEL + 0.60, GameConfig.WATER_LEVEL + 4.10)

		var holder := Node3D.new()
		holder.name = "WoodenBridge_%d" % idx
		holder.position = Vector3(mid.x, bridge_y, mid.y)
		# Local +Z spans strictly along river normal (100% perpendicular to river flow!)
		holder.rotation = Vector3(0.0, atan2(normal.x, normal.y), 0.0)
		holder.scale = Vector3.ONE
		holder.set_meta("river_bridge", true)
		holder.set_meta("bridge_span_len", span_w)
		holder.set_meta("bridge_span_axis", "Z")
		br_root.add_child(holder)

		var inst := ps.instantiate() as Node3D
		# Scale ONLY length along span Z so railing height (0.88m) & deck width (3.8m) stay 1:1 human scale!
		inst.scale = Vector3(1.0, 1.0, span_scale_z)
		holder.add_child(inst)

		# Smooth walkable 6-segment arched cedar deck collider + dry-bank entry ramps + slim side railings!
		var sb := StaticBody3D.new()
		sb.name = "WoodenBridgeCollision"
		var n_seg: int = 6
		for si in range(n_seg):
			var u0: float = float(si) / float(n_seg)
			var u1: float = float(si + 1) / float(n_seg)
			var z0: float = -half_span + u0 * span_w
			var z1: float = -half_span + u1 * span_w
			var y0: float = 1.18 * pow(sin(u0 * PI), 1.12)
			var y1: float = 1.18 * pow(sin(u1 * PI), 1.12)
			_add_ramp_collider(sb, Vector3(0.0, y0, z0), Vector3(0.0, y1, z1), 3.68)
		var end_l_w: Vector3 = holder.transform * Vector3(0.0, 0.0, -(half_span + 2.4))
		var end_r_w: Vector3 = holder.transform * Vector3(0.0, 0.0, (half_span + 2.4))
		var local_yl: float = clampf(TerrainMath.get_height(end_l_w.x, end_l_w.z) - bridge_y, -1.5, 1.3)
		var local_yr: float = clampf(TerrainMath.get_height(end_r_w.x, end_r_w.z) - bridge_y, -1.5, 1.3)
		_add_ramp_collider(sb, Vector3(0.0, local_yl, -(half_span + 2.4)), Vector3(0.0, 0.04, -half_span + 0.2), 3.80)
		_add_ramp_collider(sb, Vector3(0.0, 0.04, half_span - 0.2), Vector3(0.0, local_yr, half_span + 2.4), 3.80)
		for sx in [-1.88, 1.88]:
			_add_box_collider(sb, Vector3(sx, 1.05, 0.0), Vector3(0.26, 1.35, span_w - 0.8))
		holder.add_child(sb)
		# Stone abutments under both deck ends: the real terrain mesh drops toward the river ~2 m before
		# TerrainMath says, so the bare deck end floated ~0.9 m over the bank. The block is sunk deep into the ground.
		var ab_mat := StandardMaterial3D.new()
		ab_mat.albedo_color = Color(0.55, 0.51, 0.45)
		ab_mat.roughness = 0.9
		for e_ab in [-1.0, 1.0]:
			var ab_mi := MeshInstance3D.new()
			ab_mi.name = "BridgeAbutment"
			var ab_box := BoxMesh.new()
			ab_box.size = Vector3(4.3, 2.8, 3.6)
			ab_mi.mesh = ab_box
			ab_mi.material_override = ab_mat
			ab_mi.position = Vector3(0.0, -0.08 - 1.4, e_ab * (half_span + 0.8))
			holder.add_child(ab_mi)

		var blgt := OmniLight3D.new()
		blgt.position = Vector3(0.0, 2.8, 0.0)
		blgt.light_color = Color(1.0, 0.82, 0.38)
		blgt.light_energy = 2.4 if GameConfig.time_of_day == "twilight" else 1.1
		blgt.omni_range = 16.0
		holder.add_child(blgt)

		bridge_count += 1


func _build_mana_barrels() -> void:
	var b_root := Node3D.new()
	b_root.name = "VolatileManaBarrels"
	add_child(b_root)
	mana_barrels.clear()

	# 10 tactical volatile arcane mana barrels anchored cleanly near Forges, Bridges & Campfires
	var ws := GameConfig.WORLD_SCALE
	var poi_t: Vector3 = GameConfig.POI_LOCATIONS[1]["pos"]
	var poi_s: Vector3 = GameConfig.POI_LOCATIONS[2]["pos"]
	var poi_h: Vector3 = GameConfig.POI_LOCATIONS[3]["pos"]
	var barrel_coords := [
		Vector2(9.5, -13.5),
		Vector2(-12.0, 11.5),
		Vector2(18.5, 8.0),
		Vector2(34.5, 19.0) * ws,
		Vector2(poi_t.x + 12.0, poi_t.z + 12.0),
		Vector2(poi_t.x - 7.0, poi_t.z + 14.0),
		Vector2(poi_s.x - 14.0, poi_s.z + 10.0),
		Vector2(poi_s.x + 4.0, poi_s.z - 12.0),
		Vector2(poi_h.x + 10.0, poi_h.z - 6.0),
		Vector2(poi_h.x - 10.0, poi_h.z + 2.0),
	]
	if GameConfig.POI_LOCATIONS.size() >= 5:
		var poi_o: Vector3 = GameConfig.POI_LOCATIONS[4]["pos"]
		barrel_coords.append(Vector2(poi_o.x + 9.0, poi_o.z - 7.0))
		barrel_coords.append(Vector2(poi_o.x - 8.5, poi_o.z + 9.5))
	for idx in range(barrel_coords.size()):
		var c: Vector2 = barrel_coords[idx]
		var gy := maxf(TerrainMath.get_height(c.x, c.y), GameConfig.WATER_LEVEL + 0.6)
		var mb := ManaBarrel.new()
		mb.name = "ManaBarrel_%d" % idx
		mb.barrel_index = idx
		mb.position = Vector3(c.x, gy - 0.02, c.y)
		b_root.add_child(mb)
		_apply_visibility_range_recursive(mb, 210.0, 32.0)
		mana_barrels.append(mb)


func _build_wind_gates() -> void:
	var wg_root := Node3D.new()
	wg_root.name = "EmeraldWindGates"
	add_child(wg_root)
	wind_gates.clear()

	# 4 Emerald Gale Wind-Boost Gates spanning the main fantasy highways connecting POIs
	var gate_specs := [
		{"pos": Vector2(-36.0, -40.0), "rot": 42.0},
		{"pos": Vector2(46.0, -24.0), "rot": -62.0},
		{"pos": Vector2(-21.0, 48.0), "rot": 24.0},
		{"pos": Vector2(28.0, 26.0), "rot": -42.0},
	]
	for idx in range(gate_specs.size()):
		var spec: Dictionary = gate_specs[idx]
		var p: Vector2 = spec["pos"] * GameConfig.WORLD_SCALE
		var gy := TerrainMath.get_height(p.x, p.y)
		var wg := WindGate.new()
		wg.name = "WindGate_%d" % idx
		wg.gate_index = idx
		wg.position = Vector3(p.x, gy - 0.05, p.y)
		wg.rotation_degrees = Vector3(0.0, float(spec["rot"]), 0.0)
		wg_root.add_child(wg)
		wind_gates.append(wg)


func _build_teleporters() -> void:
	var tp_root := Node3D.new()
	tp_root.name = "ArcaneTeleporters"
	add_child(tp_root)
	teleporters.clear()

	# Paired Ancient Waystones linking North Timber Ridge <-> South Highland Vista!
	var specs := [
		{"pos": Vector2(-52.0, -32.0), "dest": "Highland South"},
		{"pos": Vector2(36.0, 56.0), "dest": "Timber North"},
	]
	for idx in range(specs.size()):
		var p: Vector2 = specs[idx]["pos"] * GameConfig.WORLD_SCALE
		var gy := _get_max_footprint_height(p.x, p.y, 1.95)
		var tp := TeleporterPad.new()
		tp.name = "TeleporterPad_%d" % idx
		tp.pad_index = idx
		tp.destination_label = String(specs[idx]["dest"])
		tp.position = Vector3(p.x, gy, p.y)
		tp_root.add_child(tp)
		teleporters.append(tp)
	if teleporters.size() == 2:
		(teleporters[0] as TeleporterPad).partner_pad = teleporters[1] as TeleporterPad
		(teleporters[1] as TeleporterPad).partner_pad = teleporters[0] as TeleporterPad


func _get_tod_cloud_spec(tod: String) -> Dictionary:
	match tod:
		"sunset":
			return {
				"crown": Color(1.0, 0.91, 0.78),
				"mid": Color(0.98, 0.72, 0.58),
				"belly": Color(0.52, 0.40, 0.64),
				"rim": Color(1.0, 0.84, 0.52),
				"haze": Color(0.94, 0.60, 0.42),
				"sun_dir": Vector3(-0.35, 0.24, -0.90).normalized()
			}
		"twilight":
			return {
				"crown": Color(0.70, 0.78, 0.96),
				"mid": Color(0.44, 0.46, 0.74),
				"belly": Color(0.20, 0.22, 0.44),
				"rim": Color(0.72, 0.86, 1.0),
				"haze": Color(0.22, 0.20, 0.44),
				"sun_dir": Vector3(0.38, 0.54, -0.75).normalized()
			}
		_:
			return {
				"crown": Color(1.0, 0.985, 0.93),
				"mid": Color(0.90, 0.94, 0.99),
				"belly": Color(0.52, 0.65, 0.88),
				"rim": Color(1.0, 0.96, 0.84),
				"haze": Color(0.50, 0.73, 0.94),
				"sun_dir": Vector3(-0.42, 0.72, -0.55).normalized()
			}


func _apply_tod_clouds(tod: String) -> void:
	var cspec := _get_tod_cloud_spec(tod)
	if _cloud_shader_mat != null:
		_cloud_shader_mat.set_shader_parameter("color_crown", cspec["crown"])
		_cloud_shader_mat.set_shader_parameter("color_mid", cspec["mid"])
		_cloud_shader_mat.set_shader_parameter("color_belly", cspec["belly"])
		_cloud_shader_mat.set_shader_parameter("color_rim", cspec["rim"])
		_cloud_shader_mat.set_shader_parameter("horizon_haze_color", cspec["haze"])
		_cloud_shader_mat.set_shader_parameter("sun_dir", cspec["sun_dir"])
	if _cloud_fallback_mat != null:
		_cloud_fallback_mat.albedo_color = cspec["mid"]


func _build_sky_clouds() -> void:
	_fwb().build_sky_clouds()


func _build_autumn_leaves() -> void:
	_fwb().build_autumn_leaves()


func _build_poi_weather_effects() -> void:
	_fwb().build_poi_weather_effects()


func _apply_tod_sunshafts(tod: String) -> void:
	_fwb().apply_tod_sunshafts(tod)


func _build_poi_sunshafts() -> void:
	_fwb().build_poi_sunshafts()


func _build_moon_flowers_and_village_lanterns() -> void:
	_fwb().build_moon_flowers_and_village_lanterns()


func _build_twilight_fireflies_and_shore_foam() -> void:
	_fwb().build_twilight_fireflies_and_shore_foam()


func _build_chests(chest_script: Script) -> void:
	var chest_root := Node3D.new()
	chest_root.name = "LootChests"
	add_child(chest_root)

	var chest_spots: Array[Dictionary] = []
	# 6 chests per POI (2 gold/legendary-chance, 4 normal)
	for poi in GameConfig.POI_LOCATIONS:
		var c: Vector3 = poi["pos"]
		var offsets := [
			{"off": Vector3(6.5, 0.0, -4.5), "gold": true},
			{"off": Vector3(-7.0, 0.0, 5.5), "gold": true},
			{"off": Vector3(12.5, 0.0, 4.0), "gold": false},
			{"off": Vector3(-13.5, 0.0, -3.5), "gold": false},
			{"off": Vector3(1.5, 0.0, 13.5), "gold": false},
			{"off": Vector3(-2.5, 0.0, -14.5), "gold": false}
		]
		for entry in offsets:
			var wp := Vector3(c.x + entry["off"].x, 0.0, c.z + entry["off"].z)
			wp.y = TerrainMath.get_height(wp.x, wp.z)
			chest_spots.append({"pos": wp, "gold": entry["gold"]})

	# 36 roadside & valley chests spread across the 1 km island (skipping carved river water, bridges, viaduct ring, steep cliffs & enterable footprints!)
	for i in range(36):
		var ang := (float(i) / 36.0) * TAU + 0.25
		var rad := 115.0 + (float(i % 4) * 78.0)
		var x := cos(ang) * rad
		var z := sin(ang) * rad
		var y := TerrainMath.get_height(x, z)
		if y < 0.8 or TerrainMath.get_river_weight(x, z) > 0.22 or TerrainMath.get_normal(x, z).y < 0.80 or _is_in_enterable_clearing(x, z, 1.8):
			continue
		if _fwb().is_near_viaduct_ring(x, z, 10.5) or _fwb().is_near_river_bridge(x, z, 4.0, 3.5):
			continue
		chest_spots.append({"pos": Vector3(x, _get_max_footprint_height(x, z, 0.52), z), "gold": (i % 4 == 0)})

	# 4 Guaranteed Golden Dunes Oasis Bazaar Loot Chests (rewards SE biome exploration & guarantees 60+ chests on every seed)
	for dspot in [
		{"xz": Vector2(248.5, 217.5), "gold": true},
		{"xz": Vector2(203.0, 173.0), "gold": false},
		{"xz": Vector2(272.0, 189.5), "gold": true},
		{"xz": Vector2(218.0, 263.5), "gold": false},
	]:
		var dxz: Vector2 = dspot["xz"]
		var dy := maxf(TerrainMath.get_height(dxz.x, dxz.y), GameConfig.WATER_LEVEL + 0.8)
		chest_spots.append({"pos": Vector3(dxz.x, dy, dxz.y), "gold": dspot["gold"]})

	# Wave 3 + Round 54: Guaranteed Interior Hero Building, Watchtower Ruin & Laputa Sky Relic Loot Chests!
	laputa_sky_chest = null
	for ic_spot in _interior_chest_spots:
		chest_spots.append({
			"pos": ic_spot["pos"],
			"gold": bool(ic_spot.get("gold", true)),
			"is_laputa_sky_chest": bool(ic_spot.get("is_laputa_sky_chest", false)),
			"floor": int(ic_spot.get("floor", 1))
		})

	for idx in range(chest_spots.size()):
		var spot := chest_spots[idx]
		var ch := Node3D.new()
		ch.set_script(chest_script)
		var is_laputa_ch := bool(spot.get("is_laputa_sky_chest", false))
		ch.name = "LaputaSkyRelicChest" if is_laputa_ch else ("Chest_%d" % idx)
		ch.position = spot["pos"]
		ch.rotation_degrees = Vector3(0.0, 0.0 if is_laputa_ch else _rng.randf_range(0.0, 360.0), 0.0)
		ch.set("is_gold", true if is_laputa_ch else spot["gold"])
		ch.set("chest_id", idx)
		var ch_floor: int = int(spot.get("floor", 1))
		if ch_floor >= 2:
			ch.set_meta("floor", ch_floor)
		if is_laputa_ch:
			ch.set_meta("laputa_sky_chest", true)
		chest_root.add_child(ch)
		if is_laputa_ch:
			laputa_sky_chest = ch
			var slbl := Label3D.new()
			slbl.text = "👑 หีบสมบัติศักดิ์สิทธิ์ลาพิวต้า [E]"
			slbl.position = Vector3(0.0, 2.35, 0.0)
			slbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			slbl.font_size = 42
			slbl.pixel_size = 0.0082
			slbl.outline_size = 11
			slbl.modulate = Color(1.0, 0.92, 0.44)
			slbl.outline_modulate = Color(0.10, 0.08, 0.04)
			ch.add_child(slbl)
		chests.append(ch)

	# 6 Hidden Ancient Golden Relic Vaults in dry scenic secret nooks across the 1 km island!
	secret_relics.clear()
	var ws_rel := GameConfig.WORLD_SCALE
	var relic_spots := [
		{"pos": Vector2(-52.0 * ws_rel, -46.0 * ws_rel), "rot": 35.0},
		{"pos": Vector2(66.0 * ws_rel, -24.0 * ws_rel), "rot": -55.0},
		{"pos": Vector2(-12.0 * ws_rel, 72.0 * ws_rel), "rot": 155.0},
		{"pos": Vector2(178.0, 196.0), "rot": -135.0},
		{"pos": Vector2(215.0, -238.0), "rot": 42.0},
		{"pos": Vector2(-264.0, 108.0), "rot": -68.0},
	]
	for ridx in range(relic_spots.size()):
		var rp: Vector2 = relic_spots[ridx]["pos"]
		var ry: float = TerrainMath.get_height(rp.x, rp.y)
		if ry < GameConfig.WATER_LEVEL + 1.0 or TerrainMath.get_river_weight(rp.x, rp.y) > 0.22 or _fwb().is_near_viaduct_ring(rp.x, rp.y, 10.0):
			for try_r in [6.0, 12.0, 18.0, 24.0]:
				var found_dry := false
				for ti in range(12):
					var ta: float = (float(ti) / 12.0) * TAU
					var cand := rp + Vector2(cos(ta) * try_r, sin(ta) * try_r)
					var cy: float = TerrainMath.get_height(cand.x, cand.y)
					if cy >= GameConfig.WATER_LEVEL + 1.2 and TerrainMath.get_river_weight(cand.x, cand.y) <= 0.18 and not _fwb().is_near_viaduct_ring(cand.x, cand.y, 10.0):
						rp = cand
						ry = cy
						found_dry = true
						break
				if found_dry:
					break
		var rch := Node3D.new()
		rch.set_script(chest_script)
		rch.name = "SecretRelic_%d" % ridx
		rch.position = Vector3(rp.x, _get_max_footprint_height(rp.x, rp.y, 0.72), rp.y)
		rch.rotation_degrees = Vector3(0.0, float(relic_spots[ridx]["rot"]), 0.0)
		rch.set("is_gold", true)
		rch.set("is_secret_relic", true)
		rch.set("chest_id", chests.size())
		chest_root.add_child(rch)
		chests.append(rch)
		secret_relics.append(rch)


func _add_ambient_emitter_3d(parent: Node3D, node_name: String, sfx_name: String, local_pos: Vector3, vol_db: float, max_dist: float, unit_sz: float = 5.0, is_hearth: bool = false) -> AudioStreamPlayer3D:
	if parent == null:
		return null
	var st := AudioManager.get_stream(sfx_name)
	if st == null:
		return null
	var p3 := AudioStreamPlayer3D.new()
	p3.name = node_name
	p3.bus = AudioManager.BUS_AMBIENT
	p3.stream = st
	p3.position = local_pos
	p3.volume_db = vol_db
	p3.max_distance = max_dist
	p3.unit_size = unit_sz
	p3.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	parent.add_child(p3)
	if DisplayServer.get_name() != "headless":
		p3.play()
	if is_hearth:
		_hearth_ambient_emitters.append(p3)
	else:
		_landmark_ambient_emitters.append(p3)
	return p3


func _build_spatial_soundscape_emitters() -> void:
	_fwb().build_spatial_soundscape_emitters()


func _apply_ma_declutter_pass() -> void:
	# Round 83/136 Aerial Perf Rescue: Apply clean visibility_range culling to distant micro-props (Label3D Ma & OmniLight3D fade merged into _finalize_world_culling_registries single-pass DFS!)
	for cull_spec in [["RoyalBanners", 195.0, 28.0], ["SkyWildlife", 195.0, 28.0], ["GhibliFishingPiers", 185.0, 26.0]]:
		var c_nd: Node = get_node_or_null(String(cull_spec[0]))
		if c_nd != null:
			_apply_visibility_range_recursive(c_nd, float(cull_spec[1]), float(cull_spec[2]))
	for ch_nd in chests:
		if is_instance_valid(ch_nd) and not bool(ch_nd.get("is_supply_drop")) and not bool(ch_nd.get("is_secret_relic")):
			_apply_visibility_range_recursive(ch_nd, 155.0, 24.0)


func _apply_omni_distance_fade_recursive(node: Node, begin_dist: float = 68.0, fade_len: float = 24.0, shadow_dist: float = 48.0) -> void:
	if node == null or not is_instance_valid(node):
		return
	if node is OmniLight3D:
		var ol := node as OmniLight3D
		if not ol.distance_fade_enabled:
			ol.distance_fade_enabled = true
			ol.distance_fade_begin = begin_dist
			ol.distance_fade_length = fade_len
			ol.distance_fade_shadow = shadow_dist
		omni_fade_configured_count += 1
	for ch in node.get_children():
		_apply_omni_distance_fade_recursive(ch, begin_dist, fade_len, shadow_dist)


func _compute_spawn_points() -> void:
	spawn_points.clear()
	# 26 Battle Royale drop spawns ringing outer valleys & POI approaches (guaranteed dry land clear of carved river!)
	for i in range(26):
		var ang := (float(i) / 26.0) * TAU
		var rad := 185.0 + (float(i % 3) * 72.0)
		var x := cos(ang) * rad
		var z := sin(ang) * rad
		var y := TerrainMath.get_height(x, z)
		for _nudge in range(5):
			if y >= 1.5 and TerrainMath.get_river_weight(x, z) < 0.22 and not _is_in_enterable_clearing(x, z, 1.5):
				break
			rad = maxf(95.0, rad - 24.0)
			ang += 0.08
			x = cos(ang) * rad
			z = sin(ang) * rad
			y = TerrainMath.get_height(x, z)
		spawn_points.append(Vector3(x, maxf(y, 1.5) + 0.5, z))


func _build_marsh_house_mansion() -> void:
	# Round 47: When Marnie Was There Tidal Marsh-House Manor nestled along scenic SW tide cove!
	var mh_path := "res://assets/models/custom/ghibli_marsh_house_mansion.glb"
	if not ResourceLoader.exists(mh_path):
		return
	var ps: PackedScene = load(mh_path)
	if ps == null:
		return
	var ang := 2.18
	var shore_r := 406.0
	for probe in range(36):
		var pr := 350.0 + float(probe) * 4.0
		if TerrainMath.get_height(cos(ang) * pr, sin(ang) * pr) <= GameConfig.WATER_LEVEL + 0.12:
			shore_r = pr - 2.0
			break
	var mx := cos(ang) * shore_r
	var mz := sin(ang) * shore_r
	var my := GameConfig.WATER_LEVEL + 0.10
	var inland_dir := Vector2(-cos(ang), -sin(ang))

	marsh_house_node = Node3D.new()
	marsh_house_node.name = "GhibliMarshHouseMansion"
	marsh_house_node.position = Vector3(mx, my, mz)
	marsh_house_node.rotation.y = atan2(inland_dir.x, inland_dir.y)
	marsh_house_node.set_meta("marsh_house_mansion", true)
	add_child(marsh_house_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.22
	marsh_house_node.add_child(inst)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6.8, 5.2, 5.6)
	cs.shape = box
	cs.position = Vector3(0.0, 2.5, 0.0)
	sb.add_child(cs)
	marsh_house_node.add_child(sb)

	var wlgt := OmniLight3D.new()
	wlgt.position = Vector3(0.0, 4.2, 2.6)
	wlgt.light_color = Color(0.56, 0.88, 1.0)
	wlgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 1.85
	wlgt.omni_range = 20.0
	marsh_house_node.add_child(wlgt)

	var mlbl := Label3D.new()
	mlbl.text = "🏡 คฤหาสน์หนองน้ำมาร์นี"
	mlbl.position = Vector3(0.0, 7.6, 0.0)
	mlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	mlbl.font_size = 42
	mlbl.pixel_size = 0.0085
	mlbl.outline_size = 11
	mlbl.modulate = Color(0.70, 0.94, 1.0)
	mlbl.outline_modulate = Color(0.06, 0.14, 0.20)
	marsh_house_node.add_child(mlbl)


func _build_paper_plane_observatory() -> void:
	# Round 47: The Wind Rises Paper-Plane Wind Observatory perched on open NW windy hilltop!
	var po_path := "res://assets/models/custom/ghibli_paper_plane_observatory.glb"
	if not ResourceLoader.exists(po_path):
		return
	var ps: PackedScene = load(po_path)
	if ps == null:
		return
	var ox := -96.0
	var oz := -315.0
	var oy := maxf(TerrainMath.get_height(ox, oz), GameConfig.WATER_LEVEL + 2.0)

	paper_observatory_node = Node3D.new()
	paper_observatory_node.name = "GhibliPaperPlaneObservatory"
	paper_observatory_node.position = Vector3(ox, oy - 0.12, oz)
	paper_observatory_node.rotation_degrees = Vector3(0.0, 32.0, 0.0)
	paper_observatory_node.set_meta("paper_plane_observatory", true)
	add_child(paper_observatory_node)

	var inst := ps.instantiate() as Node3D
	inst.scale = Vector3.ONE * 1.22
	paper_observatory_node.add_child(inst)
	_wind_vane_spinner = inst.find_child("WindVaneSpinner", true, false) as Node3D

	var plinth_m := CylinderMesh.new()
	plinth_m.top_radius = 4.6
	plinth_m.bottom_radius = 5.2
	plinth_m.height = 1.6
	plinth_m.radial_segments = 24
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(0.54, 0.53, 0.48)
	pmat.roughness = 0.85
	plinth_m.material = pmat
	var pmi := MeshInstance3D.new()
	pmi.mesh = plinth_m
	pmi.position = Vector3(0.0, -0.75, 0.0)
	paper_observatory_node.add_child(pmi)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 4.2
	cyl.height = 1.25
	cs.shape = cyl
	cs.position = Vector3(0.0, 0.55, 0.0)
	sb.add_child(cs)
	paper_observatory_node.add_child(sb)

	var blgt := OmniLight3D.new()
	blgt.position = Vector3(0.0, 3.4, 1.4)
	blgt.light_color = Color(1.0, 0.90, 0.48)
	blgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 1.85
	blgt.omni_range = 20.0
	paper_observatory_node.add_child(blgt)

	var plbl := Label3D.new()
	plbl.text = "✈️ หอเครื่องบินกระดาษ Jiro"
	plbl.position = Vector3(0.0, 8.8, 0.0)
	plbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	plbl.font_size = 42
	plbl.pixel_size = 0.0085
	plbl.outline_size = 11
	plbl.modulate = Color(1.0, 0.94, 0.62)
	plbl.outline_modulate = Color(0.10, 0.14, 0.16)
	paper_observatory_node.add_child(plbl)


func _build_alpine_snow_region() -> void:
	# Round 48: Northern Snowy Alpine Region — Frost Crystal Shrine landmark + wide snowfall canopy!
	var fs_path := "res://assets/models/custom/ghibli_frost_crystal_shrine.glb"
	if ResourceLoader.exists(fs_path):
		var ps: PackedScene = load(fs_path)
		if ps != null:
			var fx := -242.0
			var fz := -268.0
			var fy := maxf(TerrainMath.get_height(fx, fz), GameConfig.WATER_LEVEL + 2.0)

			alpine_frost_shrine_node = Node3D.new()
			alpine_frost_shrine_node.name = "GhibliFrostCrystalShrine"
			alpine_frost_shrine_node.position = Vector3(fx, fy - 0.12, fz)
			alpine_frost_shrine_node.rotation_degrees = Vector3(0.0, 38.0, 0.0)
			alpine_frost_shrine_node.set_meta("alpine_frost_shrine", true)
			alpine_frost_shrine_node.set_meta("regional_shrine_id", "frost_ward")
			add_child(alpine_frost_shrine_node)

			var inst := ps.instantiate() as Node3D
			inst.scale = Vector3.ONE * 1.22
			alpine_frost_shrine_node.add_child(inst)
			_frost_crystal_core = inst.find_child("FrostCrystalCore", true, false) as Node3D
			if _frost_crystal_core != null:
				_frost_crystal_base_y = _frost_crystal_core.position.y

			var plinth_m := CylinderMesh.new()
			plinth_m.top_radius = 5.0
			plinth_m.bottom_radius = 5.8
			plinth_m.height = 1.6
			plinth_m.radial_segments = 16
			var pmat := StandardMaterial3D.new()
			pmat.albedo_color = Color(0.74, 0.80, 0.88)
			pmat.roughness = 0.78
			plinth_m.material = pmat
			var pmi := MeshInstance3D.new()
			pmi.mesh = plinth_m
			pmi.position = Vector3(0.0, -0.78, 0.0)
			alpine_frost_shrine_node.add_child(pmi)

			var sb := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var cyl := CylinderShape3D.new()
			cyl.radius = 4.6
			cyl.height = 1.15
			cs.shape = cyl
			cs.position = Vector3(0.0, 0.55, 0.0)
			sb.add_child(cs)
			alpine_frost_shrine_node.add_child(sb)

			var flgt := OmniLight3D.new()
			flgt.position = Vector3(0.0, 4.0, 0.0)
			flgt.light_color = Color(0.48, 0.92, 1.0)
			flgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.1
			flgt.omni_range = 24.0
			alpine_frost_shrine_node.add_child(flgt)

			var flbl := Label3D.new()
			flbl.text = "❄️ ศาลเจ้าคริสตัลหิมะ [E]"
			flbl.position = Vector3(0.0, 8.6, 0.0)
			flbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			flbl.font_size = 42
			flbl.pixel_size = 0.0085
			flbl.outline_size = 11
			flbl.modulate = Color(0.68, 0.96, 1.0)
			flbl.outline_modulate = Color(0.08, 0.14, 0.22)
			alpine_frost_shrine_node.add_child(flbl)

	# Wide gentle snowfall particles blanketing NW Frostpeak Alpine plateau
	var alp_h := TerrainMath.get_height(-190.0, -210.0)
	alpine_snowfall_emitter = GPUParticles3D.new()
	alpine_snowfall_emitter.name = "AlpineRegionalSnowfall"
	alpine_snowfall_emitter.position = Vector3(-190.0, alp_h + 19.0, -210.0)
	alpine_snowfall_emitter.amount = 140
	alpine_snowfall_emitter.lifetime = 6.8
	alpine_snowfall_emitter.preprocess = 2.0
	var spmat := ParticleProcessMaterial.new()
	spmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	spmat.emission_box_extents = Vector3(115.0, 6.0, 115.0)
	spmat.direction = Vector3(0.18, -1.0, 0.14)
	spmat.spread = 24.0
	spmat.gravity = Vector3(0.08, -0.95, 0.06)
	spmat.initial_velocity_min = 0.8
	spmat.initial_velocity_max = 1.8
	spmat.scale_min = 0.75
	spmat.scale_max = 1.45
	var sgrad := Gradient.new()
	sgrad.offsets = PackedFloat32Array([0.0, 0.2, 0.85, 1.0])
	sgrad.colors = PackedColorArray([Color(0.95, 0.98, 1.0, 0.0), Color(0.95, 0.98, 1.0, 0.90), Color(0.74, 0.92, 1.0, 0.84), Color(0.74, 0.92, 1.0, 0.0)])
	var stex := GradientTexture1D.new()
	stex.gradient = sgrad
	spmat.color_ramp = stex
	alpine_snowfall_emitter.process_material = spmat

	var smesh := QuadMesh.new()
	smesh.size = Vector2(0.26, 0.26)
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(0.96, 0.99, 1.0)
	smat.emission_enabled = true
	smat.emission = Color(0.76, 0.94, 1.0)
	smat.emission_energy_multiplier = 0.65
	smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	smat.cull_mode = BaseMaterial3D.CULL_DISABLED
	smat.vertex_color_use_as_albedo = true
	smat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	smesh.material = smat
	alpine_snowfall_emitter.draw_pass_1 = smesh
	alpine_snowfall_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(alpine_snowfall_emitter)
	_register_regional_particle_emitter(alpine_snowfall_emitter, 175.0)

	# Round 60 World Boss #4: Scenic Frostpeak Glacier Wyrm Arena at TerrainMath.FROST_WYRM_ARENA_CENTER!
	var fwc := TerrainMath.FROST_WYRM_ARENA_CENTER
	var fwy := TerrainMath.get_height(fwc.x, fwc.y)
	frost_wyrm_arena_pos = Vector3(fwc.x, fwy, fwc.y)

	frost_wyrm_arena_node = Node3D.new()
	frost_wyrm_arena_node.name = "FrostpeakGlacierArena"
	frost_wyrm_arena_node.position = frost_wyrm_arena_pos
	frost_wyrm_arena_node.set_meta("frost_wyrm_arena", true)
	add_child(frost_wyrm_arena_node)

	# Flush ground-level icy aurora rune circle (ghibli_rune_circle.gdshader + explicit StandardMaterial3D fallback, NULL_MAT=0!)
	var arena_plane := PlaneMesh.new()
	arena_plane.size = Vector2(28.0, 28.0)
	var rune_fallback_mat := StandardMaterial3D.new()
	rune_fallback_mat.albedo_color = Color(0.42, 0.90, 1.0, 0.34)
	rune_fallback_mat.emission_enabled = true
	rune_fallback_mat.emission = Color(0.32, 0.88, 1.0)
	rune_fallback_mat.emission_energy_multiplier = 1.65
	rune_fallback_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rune_fallback_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	arena_plane.material = rune_fallback_mat
	var rune_mi := MeshInstance3D.new()
	rune_mi.name = "FrostWyrmAuroraRuneCircle"
	rune_mi.mesh = arena_plane
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var ar_mat := ShaderMaterial.new()
		ar_mat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		ar_mat.set_shader_parameter("mode", 0)
		ar_mat.set_shader_parameter("rune_color", Color(0.44, 0.94, 1.0, 0.88))
		ar_mat.set_shader_parameter("wash_color", Color(0.24, 0.78, 0.98, 0.24))
		ar_mat.set_shader_parameter("accent_color", Color(0.92, 0.99, 1.0, 1.0))
		ar_mat.set_shader_parameter("petal_count", 6.0)
		ar_mat.set_shader_parameter("spin_speed", 0.28)
		ar_mat.set_shader_parameter("alpha_fade", 0.78)
		ar_mat.set_shader_parameter("emission_boost", 1.45)
		rune_mi.material_override = ar_mat
	else:
		rune_mi.material_override = rune_fallback_mat
	rune_mi.position = Vector3(0.0, 0.08, 0.0)
	rune_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	frost_wyrm_arena_node.add_child(rune_mi)

	# Glowing icy-blue perimeter rim ring framing the 6 obelisks (r = 14.5m, NULL_MAT=0!)
	var rim_tor := TorusMesh.new()
	rim_tor.inner_radius = 14.2
	rim_tor.outer_radius = 14.8
	rim_tor.rings = 32
	rim_tor.ring_segments = 10
	var rim_mat := StandardMaterial3D.new()
	rim_mat.albedo_color = Color(0.44, 0.92, 1.0, 0.68)
	rim_mat.emission_enabled = true
	rim_mat.emission = Color(0.30, 0.88, 1.0)
	rim_mat.emission_energy_multiplier = 2.2
	rim_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rim_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rim_tor.material = rim_mat
	var rim_mi := MeshInstance3D.new()
	rim_mi.name = "FrostWyrmArenaRimRing"
	rim_mi.mesh = rim_tor
	rim_mi.material_override = rim_mat
	rim_mi.position = Vector3(0.0, 0.09, 0.0)
	rim_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	frost_wyrm_arena_node.add_child(rim_mi)

	# 6 Glowing Icy-Blue Perimeter Obelisk Crystals framing the circular arena (r = 14.5m)
	var obelisk_stone_mat := StandardMaterial3D.new()
	obelisk_stone_mat.albedo_color = Color(0.68, 0.78, 0.88)
	obelisk_stone_mat.roughness = 0.76
	var obelisk_crystal_mat := StandardMaterial3D.new()
	obelisk_crystal_mat.albedo_color = Color(0.48, 0.92, 1.0)
	obelisk_crystal_mat.emission_enabled = true
	obelisk_crystal_mat.emission = Color(0.28, 0.86, 1.0)
	obelisk_crystal_mat.emission_energy_multiplier = 1.65
	obelisk_crystal_mat.roughness = 0.18
	obelisk_crystal_mat.metallic = 0.12
	var obelisk_accent_mat := StandardMaterial3D.new()
	obelisk_accent_mat.albedo_color = Color(0.74, 0.96, 1.0)
	obelisk_accent_mat.emission_enabled = true
	obelisk_accent_mat.emission = Color(0.44, 0.94, 1.0)
	obelisk_accent_mat.emission_energy_multiplier = 2.1
	obelisk_accent_mat.roughness = 0.14

	for oi in range(6):
		var oang := (float(oi) / 6.0) * TAU + 0.26
		var orad := 14.5
		var ox := cos(oang) * orad
		var oz := sin(oang) * orad
		var ob_holder := Node3D.new()
		ob_holder.name = "GlacierObelisk_%d" % oi
		ob_holder.position = Vector3(ox, 0.0, oz)
		ob_holder.rotation.y = -oang + PI * 0.5
		frost_wyrm_arena_node.add_child(ob_holder)

		var base_m := CylinderMesh.new()
		base_m.top_radius = 0.92
		base_m.bottom_radius = 1.18
		base_m.height = 0.75
		base_m.radial_segments = 6
		base_m.material = obelisk_stone_mat
		var base_mi := MeshInstance3D.new()
		base_mi.mesh = base_m
		base_mi.material_override = obelisk_stone_mat
		base_mi.position = Vector3(0.0, 0.18, 0.0)
		ob_holder.add_child(base_mi)

		var spire_m := CylinderMesh.new()
		spire_m.top_radius = 0.06
		spire_m.bottom_radius = 0.62
		spire_m.height = 3.9
		spire_m.radial_segments = 6
		spire_m.material = obelisk_crystal_mat
		var spire_mi := MeshInstance3D.new()
		spire_mi.mesh = spire_m
		spire_mi.material_override = obelisk_crystal_mat
		spire_mi.position = Vector3(0.0, 2.25, 0.0)
		ob_holder.add_child(spire_mi)

		var shard_m := CylinderMesh.new()
		shard_m.top_radius = 0.04
		shard_m.bottom_radius = 0.30
		shard_m.height = 1.85
		shard_m.radial_segments = 6
		shard_m.material = obelisk_accent_mat
		var shard_l := MeshInstance3D.new()
		shard_l.mesh = shard_m
		shard_l.material_override = obelisk_accent_mat
		shard_l.position = Vector3(-0.46, 1.15, 0.14)
		shard_l.rotation_degrees = Vector3(6.0, 12.0, 20.0)
		ob_holder.add_child(shard_l)

		var shard_r := MeshInstance3D.new()
		shard_r.mesh = shard_m
		shard_r.material_override = obelisk_accent_mat
		shard_r.position = Vector3(0.46, 1.05, -0.14)
		shard_r.rotation_degrees = Vector3(-6.0, -14.0, -22.0)
		ob_holder.add_child(shard_r)

		var osb := StaticBody3D.new()
		var ocs := CollisionShape3D.new()
		var ocyl := CylinderShape3D.new()
		ocyl.radius = 0.72
		ocyl.height = 3.8
		ocs.shape = ocyl
		ocs.position = Vector3(0.0, 1.9, 0.0)
		osb.add_child(ocs)
		ob_holder.add_child(osb)

	# Subtle frost OmniLight illuminating the Glacier Arena
	var arena_flgt := OmniLight3D.new()
	arena_flgt.name = "FrostWyrmArenaLight"
	arena_flgt.position = Vector3(0.0, 4.8, 0.0)
	arena_flgt.light_color = Color(0.42, 0.92, 1.0)
	arena_flgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
	arena_flgt.omni_range = 34.0
	frost_wyrm_arena_node.add_child(arena_flgt)

	# Elevated dark-outlined 3D sign welcoming heroes to the Frostpeak Glacier Arena
	var arena_lbl := Label3D.new()
	arena_lbl.name = "FrostWyrmArenaSign"
	arena_lbl.text = "❄️ ลานมังกรหิมะฟรอสต์พีค"
	arena_lbl.position = Vector3(0.0, 8.8, 0.0)
	arena_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	arena_lbl.font_size = 44
	arena_lbl.pixel_size = 0.0088
	arena_lbl.outline_size = 12
	arena_lbl.modulate = Color(0.76, 0.97, 1.0)
	arena_lbl.outline_modulate = Color(0.06, 0.12, 0.20, 0.96)
	frost_wyrm_arena_node.add_child(arena_lbl)


func _build_desert_oasis_region() -> void:
	# Round 49: Multi-Biome #2 — Southeastern Golden Dunes & Emerald Mirage Oasis!
	var oasis_root := Node3D.new()
	oasis_root.name = "DesertOasisRegion"
	add_child(oasis_root)

	# 1. Interactive Landmark #21: Emerald Mirage Oasis Shrine at (242, 224)
	var os_path := "res://assets/models/custom/ghibli_mirage_oasis_shrine.glb"
	if ResourceLoader.exists(os_path):
		var ps: PackedScene = load(os_path)
		if ps != null:
			var ox := 242.0
			var oz := 224.0
			var oy := maxf(TerrainMath.get_height(ox, oz), GameConfig.WATER_LEVEL + 1.8)

			desert_oasis_shrine_node = Node3D.new()
			desert_oasis_shrine_node.name = "GhibliMirageOasisShrine"
			desert_oasis_shrine_node.position = Vector3(ox, oy - 0.14, oz)
			desert_oasis_shrine_node.rotation_degrees = Vector3(0.0, -32.0, 0.0)
			desert_oasis_shrine_node.set_meta("desert_oasis_shrine", true)
			desert_oasis_shrine_node.set_meta("regional_shrine_id", "oasis_sunburst")
			add_child(desert_oasis_shrine_node)

			var inst := ps.instantiate() as Node3D
			inst.scale = Vector3.ONE * 1.24
			desert_oasis_shrine_node.add_child(inst)
			_mirage_sun_core = inst.find_child("MirageSunCrystal", true, false) as Node3D
			if _mirage_sun_core != null:
				_mirage_sun_base_y = _mirage_sun_core.position.y

			var plinth_m := CylinderMesh.new()
			plinth_m.top_radius = 5.3
			plinth_m.bottom_radius = 6.2
			plinth_m.height = 1.8
			plinth_m.radial_segments = 16
			var pmat := StandardMaterial3D.new()
			pmat.albedo_color = Color(0.84, 0.68, 0.44)
			pmat.roughness = 0.80
			plinth_m.material = pmat
			var pmi := MeshInstance3D.new()
			pmi.mesh = plinth_m
			pmi.position = Vector3(0.0, -0.88, 0.0)
			desert_oasis_shrine_node.add_child(pmi)

			var sb := StaticBody3D.new()
			var cs := CollisionShape3D.new()
			var cyl := CylinderShape3D.new()
			cyl.radius = 4.9
			cyl.height = 1.20
			cs.shape = cyl
			cs.position = Vector3(0.0, 0.58, 0.0)
			sb.add_child(cs)
			desert_oasis_shrine_node.add_child(sb)

			var olgt := OmniLight3D.new()
			olgt.position = Vector3(0.0, 4.2, 0.0)
			olgt.light_color = Color(1.0, 0.86, 0.36)
			olgt.light_energy = 4.5 if GameConfig.time_of_day == "twilight" else 2.2
			olgt.omni_range = 26.0
			desert_oasis_shrine_node.add_child(olgt)

			var olbl := Label3D.new()
			olbl.text = "☀️ วิหารโอเอซิสสุริยัน [E]"
			olbl.position = Vector3(0.0, 10.65, 0.0)
			olbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			olbl.font_size = 42
			olbl.pixel_size = 0.0085
			olbl.outline_size = 11
			olbl.modulate = Color(1.0, 0.90, 0.46)
			olbl.outline_modulate = Color(0.18, 0.10, 0.04)
			desert_oasis_shrine_node.add_child(olbl)

	# 2. Ring of 6 Scenic Studio Ghibli Oasis Date Palms framing the Emerald Mirage Spring!
	var palm_path := "res://assets/models/custom/ghibli_oasis_date_palm.glb"
	if ResourceLoader.exists(palm_path):
		for pi in range(6):
			var pang := (float(pi) / 6.0) * TAU + 0.35
			var prad := 11.8 + float(pi % 2) * 3.4
			var px := 242.0 + cos(pang) * prad
			var pz := 224.0 + sin(pang) * prad
			var py := maxf(TerrainMath.get_height(px, pz), GameConfig.WATER_LEVEL + 0.6)
			var pnode := _place_glb(palm_path, oasis_root, Vector3(px, py - 0.18, pz), rad_to_deg(pang) + 90.0, 1.32 + float(pi % 3) * 0.14)
			if pnode != null:
				desert_palm_count += 1
				var psb := StaticBody3D.new()
				var pcs := CollisionShape3D.new()
				var pcyl := CylinderShape3D.new()
				pcyl.radius = 0.55
				pcyl.height = 5.5
				pcs.shape = pcyl
				pcs.position = Vector3(0.0, 2.75, 0.0)
				psb.position = Vector3(px, py, pz)
				psb.add_child(pcs)
				oasis_root.add_child(psb)

	# 3. 3 Sunstone Adobe Wind-Catcher Bazaar Pavilions creating a distinct SE Desert Oasis Village!
	var pav_path := "res://assets/models/custom/ghibli_desert_adobe_pavilion.glb"
	if ResourceLoader.exists(pav_path):
		var pav_specs := [
			{"pos": Vector2(206.0, 178.0), "rot": -32.0, "sc": 1.18},
			{"pos": Vector2(276.0, 186.0), "rot": 48.0, "sc": 1.22},
			{"pos": Vector2(214.0, 268.0), "rot": 148.0, "sc": 1.16},
		]
		for pspec in pav_specs:
			var pv: Vector2 = pspec["pos"]
			var py := maxf(TerrainMath.get_height(pv.x, pv.y), GameConfig.WATER_LEVEL + 1.2)
			var bldg := _place_glb(pav_path, oasis_root, Vector3(pv.x, py - 0.18, pv.y), float(pspec["rot"]), float(pspec["sc"]), Vector3(5.4, 4.4, 5.0))
			if bldg != null:
				desert_pavilion_count += 1
				var pav_sc: float = float(pspec["sc"])
				var pav_min_gy: float = py
				for ox in [-4.5, 4.5]:
					for oz in [-4.5, 4.5]:
						pav_min_gy = minf(pav_min_gy, TerrainMath.get_height(pv.x + ox, pv.y + oz))
				var pav_h_world: float = maxf(2.2, (py - 0.16) - (pav_min_gy - 1.35))
				var pav_h_loc: float = pav_h_world / maxf(0.25, pav_sc)
				var bpl := CylinderMesh.new()
				bpl.top_radius = 4.5 / maxf(0.25, pav_sc)
				bpl.bottom_radius = (5.4 + clampf(pav_h_world * 0.10, 0.1, 0.7)) / maxf(0.25, pav_sc)
				bpl.height = pav_h_loc
				bpl.radial_segments = 12
				var bpm := StandardMaterial3D.new()
				bpm.albedo_color = Color(0.84, 0.68, 0.44)
				bpm.roughness = 0.84
				bpl.material = bpm
				var bmi := MeshInstance3D.new()
				bmi.name = "DesertPavilionPlinth"
				bmi.mesh = bpl
				bmi.material_override = bpm
				bmi.position = Vector3(0.0, 0.02 - pav_h_loc * 0.5, 0.0)
				bldg.add_child(bmi)

	# 4. Shimmering Golden Sun-Sand Drift Motes across the SE Golden Dunes biome
	var des_h := TerrainMath.get_height(236.0, 214.0)
	desert_sand_motes_emitter = GPUParticles3D.new()
	desert_sand_motes_emitter.name = "DesertGoldenSandMotes"
	desert_sand_motes_emitter.position = Vector3(236.0, des_h + 7.5, 214.0)
	desert_sand_motes_emitter.amount = 110
	desert_sand_motes_emitter.lifetime = 5.4
	desert_sand_motes_emitter.preprocess = 1.6
	var dpmat := ParticleProcessMaterial.new()
	dpmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	dpmat.emission_box_extents = Vector3(105.0, 5.0, 105.0)
	dpmat.direction = Vector3(0.85, 0.12, -0.45)
	dpmat.spread = 22.0
	dpmat.gravity = Vector3(0.35, -0.18, -0.20)
	dpmat.initial_velocity_min = 1.4
	dpmat.initial_velocity_max = 3.0
	dpmat.scale_min = 0.65
	dpmat.scale_max = 1.35
	var dgrad := Gradient.new()
	dgrad.offsets = PackedFloat32Array([0.0, 0.2, 0.85, 1.0])
	dgrad.colors = PackedColorArray([Color(1.0, 0.86, 0.48, 0.0), Color(1.0, 0.86, 0.48, 0.78), Color(0.96, 0.72, 0.34, 0.68), Color(0.96, 0.72, 0.34, 0.0)])
	var dtex := GradientTexture1D.new()
	dtex.gradient = dgrad
	dpmat.color_ramp = dtex
	desert_sand_motes_emitter.process_material = dpmat

	var dmesh := QuadMesh.new()
	dmesh.size = Vector2(0.24, 0.24)
	var dmat := StandardMaterial3D.new()
	dmat.albedo_color = Color(1.0, 0.88, 0.52)
	dmat.emission_enabled = true
	dmat.emission = Color(1.0, 0.82, 0.36)
	dmat.emission_energy_multiplier = 0.75
	dmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dmat.cull_mode = BaseMaterial3D.CULL_DISABLED
	dmat.vertex_color_use_as_albedo = true
	dmat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	dmesh.material = dmat
	desert_sand_motes_emitter.draw_pass_1 = dmesh
	desert_sand_motes_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(desert_sand_motes_emitter)
	_register_regional_particle_emitter(desert_sand_motes_emitter, 175.0)

	# 5. Round 61 World Boss #5: Scenic Sunstone Sphinx Arena at TerrainMath.SUN_SPHINX_ARENA_CENTER!
	var sxc := TerrainMath.SUN_SPHINX_ARENA_CENTER
	var sxy := TerrainMath.get_height(sxc.x, sxc.y)
	sun_sphinx_arena_pos = Vector3(sxc.x, sxy, sxc.y)

	sun_sphinx_arena_node = Node3D.new()
	sun_sphinx_arena_node.name = "SunstoneSphinxArena"
	sun_sphinx_arena_node.position = sun_sphinx_arena_pos
	sun_sphinx_arena_node.set_meta("sun_sphinx_arena", true)
	add_child(sun_sphinx_arena_node)

	# Flush ground-level golden-turquoise sun-disc rune circle (ghibli_rune_circle.gdshader + StandardMaterial3D fallback, NULL_MAT=0!)
	var sx_plane := PlaneMesh.new()
	sx_plane.size = Vector2(28.0, 28.0)
	var sx_rune_fallback_mat := StandardMaterial3D.new()
	sx_rune_fallback_mat.albedo_color = Color(1.0, 0.84, 0.30, 0.36)
	sx_rune_fallback_mat.emission_enabled = true
	sx_rune_fallback_mat.emission = Color(1.0, 0.78, 0.22)
	sx_rune_fallback_mat.emission_energy_multiplier = 1.65
	sx_rune_fallback_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sx_rune_fallback_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sx_plane.material = sx_rune_fallback_mat
	var sx_rune_mi := MeshInstance3D.new()
	sx_rune_mi.name = "SunSphinxRuneCircle"
	sx_rune_mi.mesh = sx_plane
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var sx_sh_mat := ShaderMaterial.new()
		sx_sh_mat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		sx_sh_mat.set_shader_parameter("mode", 0)
		sx_sh_mat.set_shader_parameter("rune_color", Color(1.0, 0.84, 0.28, 0.90))
		sx_sh_mat.set_shader_parameter("wash_color", Color(0.18, 0.84, 0.80, 0.26))
		sx_sh_mat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.72, 1.0))
		sx_sh_mat.set_shader_parameter("petal_count", 8.0)
		sx_sh_mat.set_shader_parameter("spin_speed", 0.26)
		sx_sh_mat.set_shader_parameter("alpha_fade", 0.80)
		sx_sh_mat.set_shader_parameter("emission_boost", 1.50)
		sx_rune_mi.material_override = sx_sh_mat
	else:
		sx_rune_mi.material_override = sx_rune_fallback_mat
	sx_rune_mi.position = Vector3(0.0, 0.08, 0.0)
	sx_rune_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sun_sphinx_arena_node.add_child(sx_rune_mi)

	# Subtle golden perimeter rim ring framing the 6 solar obelisks (r = 14.5m, NULL_MAT=0!)
	var sx_rim_tor := TorusMesh.new()
	sx_rim_tor.inner_radius = 14.2
	sx_rim_tor.outer_radius = 14.8
	sx_rim_tor.rings = 32
	sx_rim_tor.ring_segments = 10
	var sx_rim_mat := StandardMaterial3D.new()
	sx_rim_mat.albedo_color = Color(1.0, 0.84, 0.32, 0.70)
	sx_rim_mat.emission_enabled = true
	sx_rim_mat.emission = Color(1.0, 0.76, 0.20)
	sx_rim_mat.emission_energy_multiplier = 2.1
	sx_rim_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sx_rim_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sx_rim_tor.material = sx_rim_mat
	var sx_rim_mi := MeshInstance3D.new()
	sx_rim_mi.name = "SunSphinxArenaRimRing"
	sx_rim_mi.mesh = sx_rim_tor
	sx_rim_mi.material_override = sx_rim_mat
	sx_rim_mi.position = Vector3(0.0, 0.09, 0.0)
	sx_rim_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sun_sphinx_arena_node.add_child(sx_rim_mi)

	# 6 Sandstone-Gold Solar Obelisks framing the circular arena (SphinxObelisk_0..5 at r = 14.5m, NULL_MAT=0!)
	var sx_sandstone_mat := StandardMaterial3D.new()
	sx_sandstone_mat.albedo_color = Color(0.88, 0.72, 0.44)
	sx_sandstone_mat.roughness = 0.78
	var sx_gold_mat := StandardMaterial3D.new()
	sx_gold_mat.albedo_color = Color(1.0, 0.82, 0.28)
	sx_gold_mat.emission_enabled = true
	sx_gold_mat.emission = Color(0.98, 0.74, 0.18)
	sx_gold_mat.emission_energy_multiplier = 1.45
	sx_gold_mat.metallic = 0.48
	sx_gold_mat.roughness = 0.26
	var sx_turquoise_mat := StandardMaterial3D.new()
	sx_turquoise_mat.albedo_color = Color(0.18, 0.82, 0.82)
	sx_turquoise_mat.emission_enabled = true
	sx_turquoise_mat.emission = Color(0.16, 0.86, 0.84)
	sx_turquoise_mat.emission_energy_multiplier = 1.85
	sx_turquoise_mat.roughness = 0.20

	for soi in range(6):
		var soang := (float(soi) / 6.0) * TAU + 0.26
		var sorad := 14.5
		var sox := cos(soang) * sorad
		var soz := sin(soang) * sorad
		var sob_holder := Node3D.new()
		sob_holder.name = "SphinxObelisk_%d" % soi
		sob_holder.position = Vector3(sox, 0.0, soz)
		sob_holder.rotation.y = -soang + PI * 0.5
		sun_sphinx_arena_node.add_child(sob_holder)

		var sbase_m := CylinderMesh.new()
		sbase_m.top_radius = 0.96
		sbase_m.bottom_radius = 1.24
		sbase_m.height = 0.82
		sbase_m.radial_segments = 4
		sbase_m.material = sx_sandstone_mat
		var sbase_mi := MeshInstance3D.new()
		sbase_mi.mesh = sbase_m
		sbase_mi.material_override = sx_sandstone_mat
		sbase_mi.position = Vector3(0.0, 0.24, 0.0)
		sob_holder.add_child(sbase_mi)

		var sshaft_m := CylinderMesh.new()
		sshaft_m.top_radius = 0.40
		sshaft_m.bottom_radius = 0.72
		sshaft_m.height = 3.25
		sshaft_m.radial_segments = 4
		sshaft_m.material = sx_sandstone_mat
		var sshaft_mi := MeshInstance3D.new()
		sshaft_mi.mesh = sshaft_m
		sshaft_mi.material_override = sx_sandstone_mat
		sshaft_mi.position = Vector3(0.0, 2.22, 0.0)
		sob_holder.add_child(sshaft_mi)

		var sband_m := CylinderMesh.new()
		sband_m.top_radius = 0.52
		sband_m.bottom_radius = 0.56
		sband_m.height = 0.34
		sband_m.radial_segments = 4
		sband_m.material = sx_turquoise_mat
		var sband_mi := MeshInstance3D.new()
		sband_mi.mesh = sband_m
		sband_mi.material_override = sx_turquoise_mat
		sband_mi.position = Vector3(0.0, 3.15, 0.0)
		sob_holder.add_child(sband_mi)

		var scap_m := CylinderMesh.new()
		scap_m.top_radius = 0.04
		scap_m.bottom_radius = 0.44
		scap_m.height = 0.95
		scap_m.radial_segments = 4
		scap_m.material = sx_gold_mat
		var scap_mi := MeshInstance3D.new()
		scap_mi.mesh = scap_m
		scap_mi.material_override = sx_gold_mat
		scap_mi.position = Vector3(0.0, 4.30, 0.0)
		sob_holder.add_child(scap_mi)

		var sdisc_m := SphereMesh.new()
		sdisc_m.radius = 0.26
		sdisc_m.height = 0.52
		sdisc_m.radial_segments = 12
		sdisc_m.rings = 8
		sdisc_m.material = sx_gold_mat
		var sdisc_mi := MeshInstance3D.new()
		sdisc_mi.mesh = sdisc_m
		sdisc_mi.material_override = sx_gold_mat
		sdisc_mi.position = Vector3(0.0, 5.10, 0.0)
		sob_holder.add_child(sdisc_mi)

		var sosb := StaticBody3D.new()
		var socs := CollisionShape3D.new()
		var socyl := CylinderShape3D.new()
		socyl.radius = 0.74
		socyl.height = 4.2
		socs.shape = socyl
		socs.position = Vector3(0.0, 2.1, 0.0)
		sosb.add_child(socs)
		sob_holder.add_child(sosb)

	# Warm solar OmniLight illuminating SunstoneSphinxArena
	var sx_lgt := OmniLight3D.new()
	sx_lgt.name = "SunSphinxArenaLight"
	sx_lgt.position = Vector3(0.0, 5.0, 0.0)
	sx_lgt.light_color = Color(1.0, 0.84, 0.40)
	sx_lgt.light_energy = 4.4 if GameConfig.time_of_day == "twilight" else 2.4
	sx_lgt.omni_range = 34.0
	sun_sphinx_arena_node.add_child(sx_lgt)

	# Elevated dark-outlined 3D sign welcoming heroes to the Sunstone Sphinx Arena
	var sx_lbl := Label3D.new()
	sx_lbl.name = "SunSphinxArenaSign"
	sx_lbl.text = "☀️ ลานสฟิงซ์สุริยันโอเอซิส"
	sx_lbl.position = Vector3(0.0, 8.8, 0.0)
	sx_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sx_lbl.font_size = 44
	sx_lbl.pixel_size = 0.0088
	sx_lbl.outline_size = 12
	sx_lbl.modulate = Color(1.0, 0.92, 0.54)
	sx_lbl.outline_modulate = Color(0.18, 0.10, 0.04, 0.96)
	sun_sphinx_arena_node.add_child(sx_lbl)


func _build_ancient_spirit_forest_region() -> void:
	# Wave 3: Biome #5 — Deep Ancient Spirit Forest centered at (-248, 178) with 16 colossal canopy trees & glowing teal spirit motes!
	ancient_forest_tree_count = 0
	var forest_root := Node3D.new()
	forest_root.name = "AncientSpiritForestRegion"
	add_child(forest_root)

	var center2 := TerrainMath.ANCIENT_FOREST_CENTER
	var wt_sw := Vector2(-232.0, 194.0)
	var canopy_path := "res://assets/models/custom/ghibli_ancient_spirit_canopy_tree.glb"
	var canopy_ps: PackedScene = load(canopy_path) if ResourceLoader.exists(canopy_path) else null
	var fallback_ps: PackedScene = load("res://assets/models/nature/CommonTree_1.glb") if (canopy_ps == null and ResourceLoader.exists("res://assets/models/nature/CommonTree_1.glb")) else null

	# 16 deterministic colossal Miyazaki canopy trees framing the sacred mossy glade (inner ring 6 + outer grove 10)
	var tree_offsets := [
		Vector2(-24.0, -14.0), Vector2(20.0, -24.0), Vector2(-34.0, 18.0), Vector2(6.0, 38.0),
		Vector2(-14.0, -40.0), Vector2(36.0, 4.0),
		Vector2(-52.0, -28.0), Vector2(-48.0, 42.0), Vector2(-18.0, 56.0), Vector2(24.0, 58.0),
		Vector2(48.0, -34.0), Vector2(46.0, 32.0), Vector2(-62.0, 6.0), Vector2(12.0, -56.0),
		Vector2(-38.0, -56.0), Vector2(58.0, -4.0),
	]
	for ti in range(tree_offsets.size()):
		var tp: Vector2 = center2 + tree_offsets[ti]
		if tp.distance_to(wt_sw) < 15.0:
			tp += (tp - wt_sw).normalized() * 15.0
		if tp.distance_to(ENTERABLE_KODAMA_TREEHOUSE_POS) < 21.0:
			var push_k: Vector2 = tp - ENTERABLE_KODAMA_TREEHOUSE_POS
			tp = ENTERABLE_KODAMA_TREEHOUSE_POS + (push_k.normalized() if push_k.length_squared() > 0.01 else Vector2(-1.0, 0.0)) * 21.0
		var ty := TerrainMath.get_height(tp.x, tp.y)
		if ty < GameConfig.WATER_LEVEL + 0.75:
			continue
		var holder := Node3D.new()
		holder.name = "AncientSpiritCanopyTree_%d" % ti
		holder.position = Vector3(tp.x, ty - 0.14, tp.y)
		var rot_y := float(ti) * 47.0 + 18.0
		var sc := 1.05 + float(ti % 4) * 0.12
		holder.rotation_degrees = Vector3(0.0, rot_y, 0.0)
		holder.scale = Vector3.ONE * sc
		forest_root.add_child(holder)

		if canopy_ps != null:
			var tinst := canopy_ps.instantiate() as Node3D
			holder.add_child(tinst)
		elif fallback_ps != null:
			var finst := fallback_ps.instantiate() as Node3D
			finst.scale = Vector3.ONE * 4.4
			holder.add_child(finst)

		# Solid trunk (r 1.3) flaring out into the roots, as the model has it
		var sb := StaticBody3D.new()
		sb.name = "SpiritTreeRootCollision"
		var root_pts := PackedVector3Array()
		for ri in range(12):
			var root_dir := Vector3(cos(TAU * ri / 12.0), 0.0, sin(TAU * ri / 12.0))
			root_pts.append(root_dir * 2.35 + Vector3(0.0, -0.9, 0.0))
			root_pts.append(root_dir * 2.35)
			root_pts.append(root_dir * 1.3 + Vector3(0.0, 1.6, 0.0))
		var root_shape := ConvexPolygonShape3D.new()
		root_shape.points = root_pts
		var root_cs := CollisionShape3D.new()
		root_cs.shape = root_shape
		sb.add_child(root_cs)
		var trunk_cs := CollisionShape3D.new()
		var trunk_cyl := CylinderShape3D.new()
		trunk_cyl.radius = 1.28
		trunk_cyl.height = 7.90
		trunk_cs.shape = trunk_cyl
		trunk_cs.position = Vector3(0.0, 3.95, 0.0)
		sb.add_child(trunk_cs)
		holder.add_child(sb)

		if ti % 4 == 0:
			var tlgt := OmniLight3D.new()
			tlgt.position = Vector3(0.0, 4.2, 0.0)
			tlgt.light_color = Color(0.24, 0.96, 0.78)
			tlgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.55
			tlgt.omni_range = 18.0
			holder.add_child(tlgt)
		ancient_forest_tree_count += 1

	# Glowing Bioluminescent Teal Spirit Motes (AncientForestSpiritMotes) floating beneath the ancient canopy!
	var af_h := TerrainMath.get_height(center2.x, center2.y)
	var grad := Gradient.new()
	grad.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	grad.colors = PackedColorArray([Color(0.68, 1.0, 0.94, 1.0), Color(0.20, 0.96, 0.78, 0.60), Color(0.10, 0.72, 0.64, 0.0)])
	var rtex := GradientTexture2D.new()
	rtex.width = 32
	rtex.height = 32
	rtex.fill = GradientTexture2D.FILL_RADIAL
	rtex.fill_from = Vector2(0.5, 0.5)
	rtex.fill_to = Vector2(0.5, 0.0)
	rtex.gradient = grad

	ancient_forest_motes_emitter = GPUParticles3D.new()
	ancient_forest_motes_emitter.name = "AncientForestSpiritMotes"
	ancient_forest_motes_emitter.position = Vector3(center2.x, af_h + 6.5, center2.y)
	ancient_forest_motes_emitter.amount = 135
	ancient_forest_motes_emitter.lifetime = 6.2
	ancient_forest_motes_emitter.preprocess = 2.0
	ancient_forest_motes_emitter.visibility_aabb = AABB(Vector3(-90, -10, -90), Vector3(180, 26, 180))

	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(78.0, 5.5, 78.0)
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 110.0
	pmat.gravity = Vector3(0.0, 0.14, 0.0)
	pmat.initial_velocity_min = 0.25
	pmat.initial_velocity_max = 0.85
	pmat.turbulence_enabled = true
	pmat.turbulence_noise_strength = 0.75
	pmat.turbulence_noise_scale = 2.6
	pmat.scale_min = 0.65
	pmat.scale_max = 1.45
	ancient_forest_motes_emitter.process_material = pmat

	var qm := QuadMesh.new()
	qm.size = Vector2(0.28, 0.28)
	var mmat := StandardMaterial3D.new()
	mmat.albedo_color = Color(0.32, 1.0, 0.84)
	mmat.albedo_texture = rtex
	mmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mmat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mmat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mmat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	qm.material = mmat
	ancient_forest_motes_emitter.draw_pass_1 = qm
	ancient_forest_motes_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	forest_root.add_child(ancient_forest_motes_emitter)
	_register_regional_particle_emitter(ancient_forest_motes_emitter, 175.0)

	# Scenic Ancient Spirit Forest Grove Marker Label
	var flbl := Label3D.new()
	flbl.text = "🌲 ป่าวิญญาณโบราณ • Ancient Spirit Forest"
	flbl.position = Vector3(center2.x, af_h + 11.5, center2.y)
	flbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	flbl.font_size = 44
	flbl.pixel_size = 0.009
	flbl.outline_size = 11
	flbl.modulate = Color(0.46, 1.0, 0.86)
	flbl.outline_modulate = Color(0.04, 0.14, 0.12)
	forest_root.add_child(flbl)


func _build_volcanic_caldera_region() -> void:
	# Round 53 Biome #6: Northern Calcifer Volcanic Caldera centered at (18, -328)!
	volcanic_tree_count = 0
	volcanic_geyser_nodes.clear()
	var volc_root := Node3D.new()
	volc_root.name = "VolcanicCalderaRegion"
	add_child(volc_root)

	var center2 := TerrainMath.VOLCANIC_CALDERA_CENTER
	var arena_y := TerrainMath.get_height(center2.x, center2.y)
	volcanic_boss_arena_pos = Vector3(center2.x, arena_y, center2.y)

	# Glowing molten-obsidian rim markers framing the Calcifer Magma Colossus Boss Arena
	var arena_ring := TorusMesh.new()
	arena_ring.inner_radius = 14.5
	arena_ring.outer_radius = 15.2
	arena_ring.rings = 32
	arena_ring.ring_segments = 10
	var arena_ring_mat := StandardMaterial3D.new()
	arena_ring_mat.albedo_color = Color(1.0, 0.46, 0.10, 0.62)
	arena_ring_mat.emission_enabled = true
	arena_ring_mat.emission = Color(1.0, 0.40, 0.08)
	arena_ring_mat.emission_energy_multiplier = 2.4
	arena_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	arena_ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	arena_ring.material = arena_ring_mat
	var arena_mi := MeshInstance3D.new()
	arena_mi.name = "CalderaArenaLavaRing"
	arena_mi.mesh = arena_ring
	arena_mi.position = Vector3(center2.x, arena_y + 0.08, center2.y)
	arena_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	volc_root.add_child(arena_mi)

	var arena_lgt := OmniLight3D.new()
	arena_lgt.position = Vector3(center2.x, arena_y + 4.8, center2.y)
	arena_lgt.light_color = Color(1.0, 0.50, 0.16)
	arena_lgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
	arena_lgt.omni_range = 34.0
	volc_root.add_child(arena_lgt)

	# 1. Enterable Calcifer Obsidian Hall on the Eastern Caldera Rim Overlook (70, -312)
	var hall2 := TerrainMath.VOLCANIC_HALL_POS
	var hall_y := TerrainMath.get_height(hall2.x, hall2.y)
	var ent_hall := _place_enterable_hero_building("caldera_forge", volc_root, Vector3(hall2.x, hall_y, hall2.y), -72.0, 1.28, true)
	if ent_hall != null:
		volcanic_hall_node = ent_hall
		volcanic_hall_node.set_meta("volcanic_caldera_hall", true)
		var h_skirt := BoxMesh.new()
		h_skirt.size = Vector3(9.0 * 1.28, 2.2, 8.2 * 1.28)
		var h_smat := StandardMaterial3D.new()
		h_smat.albedo_color = Color(0.16, 0.14, 0.16)
		h_smat.roughness = 0.86
		h_skirt.material = h_smat
		var h_smi := MeshInstance3D.new()
		h_smi.mesh = h_skirt
		h_smi.material_override = h_smat
		h_smi.position = Vector3(0.0, -1.96, 0.0)
		volcanic_hall_node.add_child(h_smi)

	# 2. Regional Shrine #5: Calcifer Caldera Lantern Shrine at (-34, -310) with spinning CalderaEmberCore (pivot y=2.15)!
	var sh2 := TerrainMath.VOLCANIC_SHRINE_POS
	var sh_y := maxf(TerrainMath.get_height(sh2.x, sh2.y), GameConfig.WATER_LEVEL + 2.0)
	caldera_shrine_node = Node3D.new()
	caldera_shrine_node.name = "GhibliCalderaLanternShrine"
	caldera_shrine_node.position = Vector3(sh2.x, sh_y - 0.04, sh2.y)
	caldera_shrine_node.rotation_degrees = Vector3(0.0, 42.0, 0.0)
	caldera_shrine_node.set_meta("caldera_shrine", true)
	caldera_shrine_node.set_meta("regional_shrine_id", "caldera_ember")
	volc_root.add_child(caldera_shrine_node)

	var sh_path := "res://assets/models/custom/ghibli_caldera_lantern_shrine.glb"
	if ResourceLoader.exists(sh_path):
		var sh_ps: PackedScene = load(sh_path)
		if sh_ps != null:
			var sh_inst := sh_ps.instantiate() as Node3D
			caldera_shrine_node.add_child(sh_inst)
			_caldera_ember_core = sh_inst.find_child("CalderaEmberCore", true, false) as Node3D
			if _caldera_ember_core != null:
				_caldera_ember_base_y = _caldera_ember_core.position.y

	if not is_instance_valid(_caldera_ember_core):
		var core_m := PrismMesh.new()
		core_m.size = Vector3(0.78, 1.32, 0.78)
		var core_mat := StandardMaterial3D.new()
		core_mat.albedo_color = Color(1.0, 0.62, 0.18)
		core_mat.emission_enabled = true
		core_mat.emission = Color(1.0, 0.48, 0.10)
		core_mat.emission_energy_multiplier = 3.2
		core_mat.roughness = 0.20
		core_m.material = core_mat
		var core_mi := MeshInstance3D.new()
		core_mi.name = "CalderaEmberCore"
		core_mi.mesh = core_m
		core_mi.position = Vector3(0.0, 2.15, 0.0)
		caldera_shrine_node.add_child(core_mi)
		_caldera_ember_core = core_mi
		_caldera_ember_base_y = 2.15

	var sh_plinth := CylinderMesh.new()
	sh_plinth.top_radius = 3.45
	sh_plinth.bottom_radius = 4.35
	sh_plinth.height = 1.6
	sh_plinth.radial_segments = 16
	var sh_pmat := StandardMaterial3D.new()
	sh_pmat.albedo_color = Color(0.18, 0.16, 0.18)
	sh_pmat.roughness = 0.84
	sh_plinth.material = sh_pmat
	var sh_pmi := MeshInstance3D.new()
	sh_pmi.mesh = sh_plinth
	sh_pmi.position = Vector3(0.0, -1.35, 0.0)
	caldera_shrine_node.add_child(sh_pmi)

	var sh_sb := StaticBody3D.new()
	var sh_cs := CollisionShape3D.new()
	var sh_cyl := CylinderShape3D.new()
	sh_cyl.radius = 3.35
	sh_cyl.height = 0.65
	sh_cs.shape = sh_cyl
	sh_cs.position = Vector3(0.0, 0.325, 0.0)
	sh_sb.add_child(sh_cs)
	caldera_shrine_node.add_child(sh_sb)

	var sh_lgt := OmniLight3D.new()
	sh_lgt.position = Vector3(0.0, 3.2, 0.0)
	sh_lgt.light_color = Color(1.0, 0.56, 0.18)
	sh_lgt.light_energy = 4.4 if GameConfig.time_of_day == "twilight" else 2.2
	sh_lgt.omni_range = 24.0
	caldera_shrine_node.add_child(sh_lgt)

	var sh_lbl := Label3D.new()
	sh_lbl.text = "🔥 ศาลเจ้าเตาไฟคัลซิเฟอร์ [E]"
	sh_lbl.position = Vector3(0.0, 6.4, 0.0)
	sh_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sh_lbl.font_size = 42
	sh_lbl.pixel_size = 0.0085
	sh_lbl.outline_size = 11
	sh_lbl.modulate = Color(1.0, 0.78, 0.40)
	sh_lbl.outline_modulate = Color(0.18, 0.07, 0.04)
	caldera_shrine_node.add_child(sh_lbl)

	# 3. 4 Volcanic Thermal Geyser Vents around the Caldera Rim & Southern Pass (launch_glider_updraft(23.5)!)
	var geyser_path := "res://assets/models/custom/ghibli_basalt_geyser_spire.glb"
	var geyser_ps: PackedScene = load(geyser_path) if ResourceLoader.exists(geyser_path) else null
	var geyser_specs := [
		{"id": "geyser_sw_pass", "pos": Vector2(2.0, -286.0), "rot": 18.0},
		{"id": "geyser_se_pass", "pos": Vector2(40.0, -288.0), "rot": -28.0},
		{"id": "geyser_nw_rim", "pos": Vector2(-18.0, -354.0), "rot": 135.0},
		{"id": "geyser_ne_rim", "pos": Vector2(54.0, -354.0), "rot": -135.0},
	]
	var g_ring_mat := StandardMaterial3D.new()
	g_ring_mat.albedo_color = Color(1.0, 0.62, 0.22, 0.85)
	g_ring_mat.emission_enabled = true
	g_ring_mat.emission = Color(1.0, 0.50, 0.12)
	g_ring_mat.emission_energy_multiplier = 2.6
	g_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var g_steam_mat := StandardMaterial3D.new()
	g_steam_mat.albedo_color = Color(0.92, 0.96, 1.0, 0.64)
	g_steam_mat.emission_enabled = true
	g_steam_mat.emission = Color(1.0, 0.72, 0.34)
	g_steam_mat.emission_energy_multiplier = 1.15
	g_steam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	g_steam_mat.roughness = 0.85
	var g_rock_mat := StandardMaterial3D.new()
	g_rock_mat.albedo_color = Color(0.18, 0.16, 0.18)
	g_rock_mat.roughness = 0.86

	for gi in range(geyser_specs.size()):
		var gs: Dictionary = geyser_specs[gi]
		var gp2: Vector2 = gs["pos"]
		var gy := maxf(TerrainMath.get_height(gp2.x, gp2.y), GameConfig.WATER_LEVEL + 1.2)

		var gnode := Node3D.new()
		gnode.name = "VolcanicThermalGeyser_%d" % gi
		gnode.position = Vector3(gp2.x, gy - 0.08, gp2.y)
		gnode.rotation_degrees = Vector3(0.0, float(gs["rot"]), 0.0)
		gnode.set_meta("volcanic_geyser", true)
		gnode.set_meta("geyser_id", String(gs["id"]))
		volc_root.add_child(gnode)

		if geyser_ps != null:
			var ginst := geyser_ps.instantiate() as Node3D
			gnode.add_child(ginst)
		else:
			var gcm := CylinderMesh.new()
			gcm.top_radius = 1.35
			gcm.bottom_radius = 2.05
			gcm.height = 1.1
			gcm.radial_segments = 10
			gcm.material = g_rock_mat
			var gcmi := MeshInstance3D.new()
			gcmi.mesh = gcm
			gcmi.position = Vector3(0.0, 0.55, 0.0)
			gnode.add_child(gcmi)

		# Deep cylindrical basalt plinth grounding every geyser cleanly into steep canyon/rim slopes (zero floating!)
		var g_plinth := CylinderMesh.new()
		g_plinth.top_radius = 2.15
		g_plinth.bottom_radius = 2.90
		g_plinth.height = 2.9
		g_plinth.radial_segments = 12
		g_plinth.material = g_rock_mat
		var g_pmi := MeshInstance3D.new()
		g_pmi.name = "GeyserBasaltPlinth"
		g_pmi.mesh = g_plinth
		g_pmi.position = Vector3(0.0, -1.35, 0.0)
		gnode.add_child(g_pmi)

		# Rear curved basalt spire collider (#104 spec) leaving center vent (0, 0.45, 0) r=1.35m 100% open & walkable!
		var g_sb := StaticBody3D.new()
		g_sb.name = "GeyserSpireCollision"
		_add_box_collider(g_sb, Vector3(0.0, 1.99, -1.95), Vector3(1.80, 5.18, 1.60))
		gnode.add_child(g_sb)

		var gring_m := TorusMesh.new()
		gring_m.inner_radius = 1.30
		gring_m.outer_radius = 1.60
		gring_m.material = g_ring_mat
		var gring_mi := MeshInstance3D.new()
		gring_mi.mesh = gring_m
		gring_mi.position = Vector3(0.0, 0.45, 0.0)
		gnode.add_child(gring_mi)

		var glgt := OmniLight3D.new()
		glgt.position = Vector3(0.0, 1.8, 0.0)
		glgt.light_color = Color(1.0, 0.62, 0.24)
		glgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.8
		glgt.omni_range = 16.0
		gnode.add_child(glgt)

		var gplume := GPUParticles3D.new()
		gplume.name = "GeyserSteamPlume"
		gplume.position = Vector3(0.0, 0.45, 0.0)
		gplume.amount = 28
		gplume.lifetime = 2.1
		gplume.preprocess = 0.8
		var gpm := ParticleProcessMaterial.new()
		gpm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		gpm.emission_ring_radius = 1.15
		gpm.emission_ring_inner_radius = 0.20
		gpm.emission_ring_height = 0.25
		gpm.emission_ring_axis = Vector3.UP
		gpm.direction = Vector3(0.0, 1.0, 0.0)
		gpm.spread = 12.0
		gpm.gravity = Vector3(0.0, 2.8, 0.0)
		gpm.initial_velocity_min = 4.2
		gpm.initial_velocity_max = 7.4
		gpm.scale_min = 0.65
		gpm.scale_max = 1.55
		gplume.process_material = gpm
		var gp_mesh := SphereMesh.new()
		gp_mesh.radius = 0.26
		gp_mesh.height = 0.52
		gp_mesh.radial_segments = 8
		gp_mesh.rings = 4
		gp_mesh.material = g_steam_mat
		gplume.draw_pass_1 = gp_mesh
		gplume.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		gnode.add_child(gplume)

		var glbl := Label3D.new()
		glbl.text = "🌋 น้ำพุร้อนภูเขาไฟ • พุ่งร่อนเวหา [E]"
		glbl.position = Vector3(0.0, 3.35, 0.0)
		glbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		glbl.font_size = 38
		glbl.pixel_size = 0.0085
		glbl.outline_size = 10
		glbl.modulate = Color(1.0, 0.82, 0.44)
		glbl.outline_modulate = Color(0.18, 0.08, 0.04)
		gnode.add_child(glbl)

		volcanic_geyser_nodes.append(gnode)

	# 4. 14+ Volcanic Golden-Ember Cedar Trees framing the Caldera Rim & Outer Ash Slopes!
	var cedar_path := "res://assets/models/custom/ghibli_volcanic_ember_cedar.glb"
	var cedar_ps: PackedScene = load(cedar_path) if ResourceLoader.exists(cedar_path) else null
	var fallback_cedar_ps: PackedScene = load("res://assets/models/nature/CommonTree_Autumn_1.glb") if (cedar_ps == null and ResourceLoader.exists("res://assets/models/nature/CommonTree_Autumn_1.glb")) else null
	var cedar_offsets: Array[Vector2] = [
		Vector2(-68.0, 12.0), Vector2(-62.0, -34.0), Vector2(-42.0, -64.0), Vector2(-12.0, -76.0),
		Vector2(22.0, -74.0), Vector2(54.0, -62.0), Vector2(74.0, -32.0), Vector2(82.0, 22.0),
		Vector2(56.0, 56.0), Vector2(32.0, 74.0), Vector2(-36.0, 68.0), Vector2(-62.0, 48.0),
		Vector2(-82.0, -8.0), Vector2(-28.0, -84.0), Vector2(40.0, -80.0), Vector2(78.0, -6.0),
	]
	for ci in range(cedar_offsets.size()):
		var tp: Vector2 = center2 + cedar_offsets[ci]
		if tp.distance_to(hall2) < 19.5 or tp.distance_to(sh2) < 14.0:
			continue
		var near_geyser := false
		for gs2 in geyser_specs:
			if tp.distance_to(gs2["pos"] as Vector2) < 12.0:
				near_geyser = true
				break
		if near_geyser:
			continue
		var ty := TerrainMath.get_height(tp.x, tp.y)
		if ty < GameConfig.WATER_LEVEL + 0.85:
			continue
		var holder := Node3D.new()
		holder.name = "VolcanicEmberCedar_%d" % ci
		holder.position = Vector3(tp.x, ty - 0.16, tp.y)
		holder.rotation_degrees = Vector3(0.0, float(ci) * 43.0 + 15.0, 0.0)
		var sc := 1.08 + float(ci % 4) * 0.12
		holder.scale = Vector3.ONE * sc
		volc_root.add_child(holder)

		if cedar_ps != null:
			var tinst := cedar_ps.instantiate() as Node3D
			holder.add_child(tinst)
		elif fallback_cedar_ps != null:
			var finst := fallback_cedar_ps.instantiate() as Node3D
			finst.scale = Vector3.ONE * 3.2
			holder.add_child(finst)

		var tsb := StaticBody3D.new()
		var tcs := CollisionShape3D.new()
		var tcyl := CylinderShape3D.new()
		tcyl.radius = 0.48
		tcyl.height = 4.2
		tcs.shape = tcyl
		tcs.position = Vector3(0.0, 2.1, 0.0)
		tsb.add_child(tcs)
		holder.add_child(tsb)
		volcanic_tree_count += 1

	# 5. Rising Calcifer Volcanic Ember Particles (GPUParticles3D with explicit non-null material!)
	var egrad := Gradient.new()
	egrad.offsets = PackedFloat32Array([0.0, 0.35, 1.0])
	egrad.colors = PackedColorArray([Color(1.0, 0.94, 0.62, 1.0), Color(1.0, 0.52, 0.14, 0.72), Color(0.86, 0.22, 0.06, 0.0)])
	var ertex := GradientTexture2D.new()
	ertex.width = 32
	ertex.height = 32
	ertex.fill = GradientTexture2D.FILL_RADIAL
	ertex.fill_from = Vector2(0.5, 0.5)
	ertex.fill_to = Vector2(0.5, 0.0)
	ertex.gradient = egrad

	caldera_ember_emitter = GPUParticles3D.new()
	caldera_ember_emitter.name = "CalderaEmberParticles"
	caldera_ember_emitter.position = Vector3(center2.x, arena_y + 5.5, center2.y)
	caldera_ember_emitter.amount = 140
	caldera_ember_emitter.lifetime = 6.0
	caldera_ember_emitter.preprocess = 2.0
	caldera_ember_emitter.visibility_aabb = AABB(Vector3(-95, -10, -95), Vector3(190, 42, 190))

	var epm := ParticleProcessMaterial.new()
	epm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	epm.emission_box_extents = Vector3(76.0, 5.0, 76.0)
	epm.direction = Vector3(0.0, 1.0, 0.0)
	epm.spread = 36.0
	epm.gravity = Vector3(0.0, 0.65, 0.0)
	epm.initial_velocity_min = 0.85
	epm.initial_velocity_max = 2.15
	epm.turbulence_enabled = true
	epm.turbulence_noise_strength = 0.85
	epm.turbulence_noise_scale = 2.4
	epm.scale_min = 0.60
	epm.scale_max = 1.45
	caldera_ember_emitter.process_material = epm

	var eqm := QuadMesh.new()
	eqm.size = Vector2(0.28, 0.28)
	var emat := StandardMaterial3D.new()
	emat.albedo_color = Color(1.0, 0.66, 0.22)
	emat.albedo_texture = ertex
	emat.emission_enabled = true
	emat.emission = Color(1.0, 0.48, 0.10)
	emat.emission_energy_multiplier = 2.4
	emat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	emat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	emat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	emat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	emat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	eqm.material = emat
	caldera_ember_emitter.draw_pass_1 = eqm
	caldera_ember_emitter.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	volc_root.add_child(caldera_ember_emitter)
	_register_regional_particle_emitter(caldera_ember_emitter, 175.0)

	# Scenic Caldera Region Marker Label
	var vlbl := Label3D.new()
	vlbl.text = "🌋 ปล่องภูเขาไฟคัลซิเฟอร์ • Calcifer Volcanic Caldera"
	vlbl.position = Vector3(center2.x, arena_y + 13.5, center2.y)
	vlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	vlbl.font_size = 46
	vlbl.pixel_size = 0.009
	vlbl.outline_size = 11
	vlbl.modulate = Color(1.0, 0.78, 0.40)
	vlbl.outline_modulate = Color(0.20, 0.06, 0.03)
	volc_root.add_child(vlbl)


# Wave 3: 4 Vertical Combat Watchtower Ruins (1 per biome quadrant) + Exact #84 Wrap-Around Climbable Ramps + Wind Updraft Crystals!
const WATCHTOWER_COLLIDER_SPEC := {
	"path": "res://assets/models/custom/ghibli_vertical_watchtower_ruin.glb",
	"floor_pos": Vector3(0.0, -0.15, 0.0),
	"floor_size": Vector3(6.70, 1.00, 6.70),
	"deck_y": 7.60,
	"deck_pos": Vector3(0.0, 7.41, 0.0),
	"deck_size": Vector3(6.52, 0.38, 6.52),
	"updraft_local": Vector3(0.0, 8.05, 0.0),
	# Open lower doorways: +Z (2.3x2.8m) & -X (2.3x2.8m) WIDE OPEN!
	"wall_boxes": [
		{"pos": Vector3(-1.80, 1.925, 2.725), "size": Vector3(1.30, 3.15, 0.55)},  # low_FL
		{"pos": Vector3(1.80, 1.925, 2.725), "size": Vector3(1.30, 3.15, 0.55)},   # low_FR
		{"pos": Vector3(-2.725, 1.925, 1.80), "size": Vector3(0.55, 3.15, 1.30)},  # low_LF
		{"pos": Vector3(-2.725, 1.925, -1.80), "size": Vector3(0.55, 3.15, 1.30)}, # low_LB
		{"pos": Vector3(2.725, 1.925, 0.0), "size": Vector3(0.55, 3.15, 4.90)},    # low_R
		{"pos": Vector3(0.0, 1.925, -2.725), "size": Vector3(4.90, 3.15, 0.55)},   # low_B
		{"pos": Vector3(0.0, 5.55, 0.0), "size": Vector3(6.00, 4.10, 6.00)}        # upper_core
	],
	# Exact #84 4-flight wrap-around stairs (16.8 deg, w=1.40m) rising smoothly from y=0.35 -> y=7.60 overlook deck!
	"ramps": [
		{"start": Vector3(3.70, 0.0, 4.05), "end": Vector3(3.70, 0.35, 3.00), "width": 1.45},       # ground approach
		{"start": Vector3(3.70, 0.35, 3.00), "end": Vector3(3.70, 2.163, -3.00), "width": 1.45},    # F1
		{"start": Vector3(3.00, 2.163, -3.70), "end": Vector3(-3.00, 3.975, -3.70), "width": 1.45}, # F2
		{"start": Vector3(-3.70, 3.975, -3.00), "end": Vector3(-3.70, 5.787, 3.00), "width": 1.45}, # F3
		{"start": Vector3(-3.00, 5.787, 3.70), "end": Vector3(3.00, 7.60, 3.70), "width": 1.45},    # F4
		{"start": Vector3(0.0, 0.0, 4.05), "end": Vector3(0.0, 0.35, 3.30), "width": 2.25},         # lower +Z door ramp
		{"start": Vector3(-4.05, 0.0, 0.0), "end": Vector3(-3.30, 0.35, 0.0), "width": 2.25}        # lower -X door ramp
	],
	"landings": [
		{"pos": Vector3(3.70, 1.96, -3.70), "size": Vector3(1.45, 0.40, 1.45)},     # L1
		{"pos": Vector3(-3.70, 3.78, -3.70), "size": Vector3(1.45, 0.40, 1.45)},    # L2
		{"pos": Vector3(-3.70, 5.59, 3.70), "size": Vector3(1.45, 0.40, 1.45)},     # L3
		{"pos": Vector3(3.025, 7.36, 3.025), "size": Vector3(2.75, 0.48, 2.75)}     # L4_top deck entry
	]
}


func _build_vertical_watchtower_ruins() -> void:
	watchtower_ruin_count = 0
	watchtower_updraft_nodes.clear()
	_watchtower_crystals.clear()

	var wt_root := Node3D.new()
	wt_root.name = "VerticalWatchtowerRuins"
	add_child(wt_root)

	var wt_path: String = String(WATCHTOWER_COLLIDER_SPEC["path"])
	var wt_ps: PackedScene = load(wt_path) if ResourceLoader.exists(wt_path) else null

	var tower_specs := [
		{"id": "watchtower_nw", "pos": Vector2(-156.0, -285.0), "rot": 24.0, "name": "หอคอยสายลมฟรอสต์พีค", "name_en": "Frostpeak Watchtower"},
		{"id": "watchtower_ne", "pos": Vector2(178.0, -226.0), "rot": -48.0, "name": "หอคอยสายลมซันสโตน", "name_en": "Sunstone Ridge Watchtower"},
		{"id": "watchtower_se", "pos": Vector2(292.0, 148.0), "rot": -124.0, "name": "หอคอยสายลมทะเลทราย", "name_en": "Golden Dunes Watchtower"},
		{"id": "watchtower_sw", "pos": Vector2(-232.0, 194.0), "rot": 58.0, "name": "หอคอยสายลมป่าวิญญาณ", "name_en": "Ancient Forest Watchtower"},
	]

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.50, 0.53, 0.48)
	stone_mat.roughness = 0.86
	var crystal_mat := StandardMaterial3D.new()
	crystal_mat.albedo_color = Color(0.42, 0.96, 1.0)
	crystal_mat.emission_enabled = true
	crystal_mat.emission = Color(0.28, 0.92, 1.0)
	crystal_mat.emission_energy_multiplier = 2.8
	crystal_mat.roughness = 0.15
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.44, 0.85)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.84, 0.34)
	ring_mat.emission_energy_multiplier = 2.2
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA

	var deck_y: float = float(WATCHTOWER_COLLIDER_SPEC["deck_y"])
	var updraft_local: Vector3 = WATCHTOWER_COLLIDER_SPEC["updraft_local"]

	for idx in range(tower_specs.size()):
		var spec: Dictionary = tower_specs[idx]
		var p2: Vector2 = spec["pos"]
		var gy := maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 1.8)

		var holder := Node3D.new()
		holder.name = "WatchtowerRuin_%s" % String(spec["id"])
		holder.position = Vector3(p2.x, gy - 0.12, p2.y)
		holder.rotation_degrees = Vector3(0.0, float(spec["rot"]), 0.0)
		holder.set_meta("watchtower_ruin_id", String(spec["id"]))
		wt_root.add_child(holder)
		# Round 82 Pass 2: Register Watchtower Ruin footprint in clearings so players & Duo bots NEVER spawn inside watchtower stairs!
		_enterable_clearings.append(Vector3(p2.x, p2.y, 9.5))

		var glb_crys: Node3D = null
		if wt_ps != null:
			var inst := wt_ps.instantiate() as Node3D
			holder.add_child(inst)
			glb_crys = inst.find_child("WatchtowerUpdraftCrystal", true, false) as Node3D
			if is_instance_valid(glb_crys):
				glb_crys.set_meta("base_y", glb_crys.position.y)
				glb_crys.set_meta("phase", float(idx) * 1.4)
				_watchtower_crystals.append(glb_crys)
		else:
			var cm := CylinderMesh.new()
			cm.top_radius = 3.4
			cm.bottom_radius = 3.95
			cm.height = deck_y
			cm.radial_segments = 8
			cm.material = stone_mat
			var cmi := MeshInstance3D.new()
			cmi.mesh = cm
			cmi.position = Vector3(0.0, deck_y * 0.5, 0.0)
			holder.add_child(cmi)

		# Deep mossy foundation plinth dynamically descending below hillside overlooks (ZERO floating watchtower corners!)
		_add_grounded_skirt(holder, 6.25, 6.25, 0.12, Color(0.50, 0.53, 0.48), true, 8, 2.85, 2.65)

		# Exact #84 hollow lower walls, 4 wrap-around stair flights, corner landings & walkable +7.60m stone overlook deck!
		var sb := StaticBody3D.new()
		sb.name = "WatchtowerClimbCollision"
		_add_box_collider(sb, WATCHTOWER_COLLIDER_SPEC["floor_pos"], WATCHTOWER_COLLIDER_SPEC["floor_size"])
		for wb in WATCHTOWER_COLLIDER_SPEC["wall_boxes"]:
			_add_box_collider(sb, wb["pos"], wb["size"])
		_add_box_collider(sb, WATCHTOWER_COLLIDER_SPEC["deck_pos"], WATCHTOWER_COLLIDER_SPEC["deck_size"])
		for rp in WATCHTOWER_COLLIDER_SPEC["ramps"]:
			_add_ramp_collider(sb, rp["start"], rp["end"], float(rp["width"]), 0.30)
		for ld in WATCHTOWER_COLLIDER_SPEC["landings"]:
			_add_box_collider(sb, ld["pos"], ld["size"])
		holder.add_child(sb)

		# Glowing Cyan-Gold Wind Updraft Crystal trigger node at center of +7.60m top deck (y=8.05)!
		var updraft_node := Node3D.new()
		updraft_node.name = "WatchtowerUpdraftCrystalTrigger_%d" % idx
		updraft_node.position = updraft_local
		updraft_node.set_meta("watchtower_updraft", true)
		updraft_node.set_meta("watchtower_id", String(spec["id"]))
		updraft_node.set_meta("watchtower_name", String(spec["name"]))
		updraft_node.set_meta("watchtower_name_en", String(spec["name_en"]))
		holder.add_child(updraft_node)

		if not is_instance_valid(glb_crys):
			var crys_mi := MeshInstance3D.new()
			var crys_m := PrismMesh.new()
			crys_m.size = Vector3(0.85, 1.45, 0.85)
			crys_m.material = crystal_mat
			crys_mi.mesh = crys_m
			crys_mi.position = Vector3(0.0, 1.05, 0.0)
			crys_mi.set_meta("base_y", 1.05)
			crys_mi.set_meta("phase", float(idx) * 1.4)
			updraft_node.add_child(crys_mi)
			_watchtower_crystals.append(crys_mi)

		var ring_mi := MeshInstance3D.new()
		var ring_m := TorusMesh.new()
		ring_m.inner_radius = 1.45
		ring_m.outer_radius = 1.72
		ring_m.material = ring_mat
		ring_mi.mesh = ring_m
		ring_mi.position = Vector3(0.0, -0.35, 0.0)
		updraft_node.add_child(ring_mi)

		var ulgt := OmniLight3D.new()
		ulgt.position = Vector3(0.0, 1.35, 0.0)
		ulgt.light_color = Color(0.36, 0.96, 1.0)
		ulgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
		ulgt.omni_range = 20.0
		updraft_node.add_child(ulgt)

		# Rising wind updraft spiral particles on top of the watchtower!
		var up_gp := GPUParticles3D.new()
		up_gp.name = "UpdraftWindParticles"
		up_gp.position = Vector3(0.0, -0.25, 0.0)
		up_gp.amount = 24
		up_gp.lifetime = 2.0
		up_gp.preprocess = 0.8
		var upm := ParticleProcessMaterial.new()
		upm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		upm.emission_ring_radius = 1.65
		upm.emission_ring_inner_radius = 0.45
		upm.emission_ring_height = 0.25
		upm.emission_ring_axis = Vector3.UP
		upm.direction = Vector3(0.0, 1.0, 0.0)
		upm.spread = 14.0
		upm.gravity = Vector3(0.0, 2.2, 0.0)
		upm.initial_velocity_min = 2.8
		upm.initial_velocity_max = 5.4
		upm.scale_min = 0.55
		upm.scale_max = 1.15
		up_gp.process_material = upm
		var up_mesh := SphereMesh.new()
		up_mesh.radius = 0.075
		up_mesh.height = 0.15
		up_mesh.radial_segments = 8
		up_mesh.rings = 4
		up_mesh.material = crystal_mat
		up_gp.draw_pass_1 = up_mesh
		up_gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		updraft_node.add_child(up_gp)

		var wlbl := Label3D.new()
		wlbl.text = "🌬️ %s • ผลึกลมร่อนเวหา [E]" % String(spec["name"])
		wlbl.position = Vector3(0.0, 2.75, 0.0)
		wlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		wlbl.font_size = 40
		wlbl.pixel_size = 0.0085
		wlbl.outline_size = 10
		wlbl.modulate = Color(0.54, 0.98, 1.0)
		wlbl.outline_modulate = Color(0.06, 0.14, 0.20)
		updraft_node.add_child(wlbl)

		watchtower_updraft_nodes.append(updraft_node)
		# Guaranteed Gold Loot Chest on the watchtower's upper overlook corner (clear of Updraft Crystal & stair entry!)
		_interior_chest_spots.append({"pos": holder.transform * Vector3(-2.15, deck_y + 0.04, -2.15), "gold": true, "rot": float(spec["rot"])})
		watchtower_ruin_count += 1


# --- ROUND 54: LAPUTA FLOATING SKY CITADEL, 3 SKY-LIFT TOWERS, ENTERABLE #9-#11, 12 TACTICAL BARRELS & COZY TRAINING ARENA ---

# Millimeter-exact #120 Godot Y-up specs from r54-blender-sky!
const LAPUTA_CITADEL_SPEC := {
	"path": "res://assets/models/custom/ghibli_laputa_floating_citadel.glb",
	"deck_radius": 12.0,
	"deck_y": 0.0,
	"deck_thickness": 1.0,
	"deck_pos": Vector3(0.0, -0.5, 0.0),
	# 8 Open Cardinal Sanctuary Fluted Pillars + Roof Canopy (4 wide-open 3.50x3.65m / 3.20x3.65m archways, ZERO blocked paths!)
	"pillar_boxes": [
		{"pos": Vector3(-2.30, 2.01, 4.00), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(2.30, 2.01, 4.00), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(-2.30, 2.01, -4.00), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(2.30, 2.01, -4.00), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(-4.40, 2.01, 2.15), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(-4.40, 2.01, -2.15), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(4.40, 2.01, 2.15), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(4.40, 2.01, -2.15), "size": Vector3(0.92, 4.02, 0.92)},
		{"pos": Vector3(0.0, 4.375, 0.0), "size": Vector3(9.70, 1.15, 8.90)}, # Roof Canopy (bottom=3.80m, clear of 3.65m archways!)
	],
	"chest_local": Vector3(0.0, 0.0, 0.0),
	"light_local": Vector3(0.0, 3.20, 0.0),
	"dive_rings": [
		{"pos": Vector3(-11.4, 1.85, 0.0), "dir": Vector3(-1.0, 0.16, 0.0), "rot_y": 90.0},
		{"pos": Vector3(11.4, 1.85, 0.0), "dir": Vector3(1.0, 0.16, 0.0), "rot_y": -90.0},
	]
}

const SKY_LIFT_TOWER_SPEC := {
	"path": "res://assets/models/custom/ghibli_sky_lift_mooring_tower.glb",
	"pad_radius": 2.25,
	"pad_height": 1.10,
	"pad_pos": Vector3(0.0, -0.10, 0.0),
	"pillar_boxes": [
		{"pos": Vector3(-2.15, 2.05, 0.0), "size": Vector3(0.90, 5.40, 0.96)},   # Left pylon
		{"pos": Vector3(2.15, 2.05, 0.0), "size": Vector3(0.90, 5.40, 0.96)},    # Right pylon
		{"pos": Vector3(0.0, 1.925, -2.25), "size": Vector3(1.10, 5.15, 1.06)},  # Rear mast
	],
	"updraft_local": Vector3(0.0, 0.45, 0.0)
}


func _build_laputa_floating_citadel() -> void:
	laputa_dive_rings.clear()
	_laputa_crystal = null

	laputa_citadel_node = Node3D.new()
	laputa_citadel_node.name = "LaputaFloatingSkyCitadel"
	laputa_citadel_node.position = LAPUTA_CITADEL_POS
	laputa_citadel_node.set_meta("laputa_sky_citadel", true)
	laputa_citadel_node.set_meta("enterable_hero_building", "laputa_sanctuary")
	add_child(laputa_citadel_node)

	var c_path: String = String(LAPUTA_CITADEL_SPEC["path"])
	var deck_r: float = float(LAPUTA_CITADEL_SPEC["deck_radius"])
	var deck_y: float = float(LAPUTA_CITADEL_SPEC["deck_y"])
	var deck_th: float = float(LAPUTA_CITADEL_SPEC["deck_thickness"])

	var loaded_glb := false
	if ResourceLoader.exists(c_path):
		var ps: PackedScene = load(c_path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			if inst != null:
				laputa_citadel_node.add_child(inst)
				loaded_glb = true
				_laputa_crystal = inst.find_child("LaputaLevitationCrystal", true, false) as Node3D
				if is_instance_valid(_laputa_crystal):
					_laputa_crystal_base_y = _laputa_crystal.position.y

	if not loaded_glb:
		var stone_mat := StandardMaterial3D.new()
		stone_mat.albedo_color = Color(0.76, 0.78, 0.72)
		stone_mat.roughness = 0.80
		var grass_mat := StandardMaterial3D.new()
		grass_mat.albedo_color = Color(0.36, 0.74, 0.42)
		grass_mat.roughness = 0.85
		var d_mesh := CylinderMesh.new()
		d_mesh.top_radius = deck_r
		d_mesh.bottom_radius = deck_r * 0.45
		d_mesh.height = 6.2
		d_mesh.radial_segments = 24
		d_mesh.material = stone_mat
		var d_mi := MeshInstance3D.new()
		d_mi.mesh = d_mesh
		d_mi.position = Vector3(0.0, deck_y - 3.1, 0.0)
		laputa_citadel_node.add_child(d_mi)

		var g_mesh := CylinderMesh.new()
		g_mesh.top_radius = deck_r - 0.35
		g_mesh.bottom_radius = deck_r - 0.25
		g_mesh.height = 0.26
		g_mesh.radial_segments = 24
		g_mesh.material = grass_mat
		var g_mi := MeshInstance3D.new()
		g_mi.mesh = g_mesh
		g_mi.position = Vector3(0.0, deck_y - 0.13, 0.0)
		laputa_citadel_node.add_child(g_mi)

		for pb in LAPUTA_CITADEL_SPEC["pillar_boxes"]:
			var pm := BoxMesh.new()
			pm.size = pb["size"]
			pm.material = stone_mat
			var pmi := MeshInstance3D.new()
			pmi.mesh = pm
			pmi.position = pb["pos"]
			laputa_citadel_node.add_child(pmi)

	if not is_instance_valid(_laputa_crystal):
		var crys_mat := StandardMaterial3D.new()
		crys_mat.albedo_color = Color(0.42, 0.94, 1.0)
		crys_mat.emission_enabled = true
		crys_mat.emission = Color(0.28, 0.88, 1.0)
		crys_mat.emission_energy_multiplier = 3.2
		crys_mat.roughness = 0.14
		var cm := PrismMesh.new()
		cm.size = Vector3(2.8, 4.4, 2.8)
		cm.material = crys_mat
		var cmi := MeshInstance3D.new()
		cmi.name = "LaputaLevitationCrystal"
		cmi.mesh = cm
		cmi.position = Vector3(0.0, -5.2, 0.0)
		laputa_citadel_node.add_child(cmi)
		_laputa_crystal = cmi
		_laputa_crystal_base_y = cmi.position.y

	# Walkable circular floating deck + open 4-way sanctuary colonnade pillars & roof canopy (ZERO blocked archways!)
	var sb := StaticBody3D.new()
	sb.name = "LaputaCitadelCollision"
	var deck_cs := CollisionShape3D.new()
	var deck_cyl := CylinderShape3D.new()
	deck_cyl.radius = deck_r
	deck_cyl.height = deck_th
	deck_cs.shape = deck_cyl
	deck_cs.position = LAPUTA_CITADEL_SPEC["deck_pos"]
	sb.add_child(deck_cs)
	for pb in LAPUTA_CITADEL_SPEC["pillar_boxes"]:
		_add_box_collider(sb, pb["pos"], pb["size"])
	laputa_citadel_node.add_child(sb)

	# Warm Sky Sanctuary illumination + levitation crystal glow underneath
	var sanct_lgt := OmniLight3D.new()
	sanct_lgt.position = LAPUTA_CITADEL_SPEC["light_local"]
	sanct_lgt.light_color = Color(1.0, 0.90, 0.54)
	sanct_lgt.light_energy = 4.2 if GameConfig.time_of_day == "twilight" else 2.2
	sanct_lgt.omni_range = 28.0
	laputa_citadel_node.add_child(sanct_lgt)

	var crys_lgt := OmniLight3D.new()
	crys_lgt.position = Vector3(0.0, _laputa_crystal_base_y, 0.0)
	crys_lgt.light_color = Color(0.36, 0.94, 1.0)
	crys_lgt.light_energy = 5.0 if GameConfig.time_of_day == "twilight" else 2.8
	crys_lgt.omni_range = 34.0
	laputa_citadel_node.add_child(crys_lgt)

	# Subtle drifting golden-cyan Laputa sky motes around the floating island
	var sky_gp := GPUParticles3D.new()
	sky_gp.name = "LaputaSkyMotes"
	sky_gp.position = Vector3(0.0, deck_y + 1.5, 0.0)
	sky_gp.amount = 32
	sky_gp.lifetime = 4.2
	sky_gp.preprocess = 1.6
	sky_gp.visibility_aabb = AABB(Vector3(-22, -12, -22), Vector3(44, 28, 44))
	var spm := ParticleProcessMaterial.new()
	spm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	spm.emission_ring_radius = deck_r + 1.2
	spm.emission_ring_inner_radius = 2.5
	spm.emission_ring_height = 4.5
	spm.emission_ring_axis = Vector3.UP
	spm.direction = Vector3(0.0, 1.0, 0.0)
	spm.spread = 32.0
	spm.gravity = Vector3(0.0, 0.35, 0.0)
	spm.initial_velocity_min = 0.45
	spm.initial_velocity_max = 1.25
	spm.scale_min = 0.65
	spm.scale_max = 1.35
	sky_gp.process_material = spm
	var mote_mesh := SphereMesh.new()
	mote_mesh.radius = 0.10
	mote_mesh.height = 0.20
	mote_mesh.radial_segments = 8
	mote_mesh.rings = 4
	var mote_mat := StandardMaterial3D.new()
	mote_mat.albedo_color = Color(0.76, 0.98, 1.0, 0.85)
	mote_mat.emission_enabled = true
	mote_mat.emission = Color(0.46, 0.94, 1.0)
	mote_mat.emission_energy_multiplier = 2.6
	mote_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mote_mesh.material = mote_mat
	sky_gp.draw_pass_1 = mote_mesh
	sky_gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	laputa_citadel_node.add_child(sky_gp)

	# 2 Perimeter Sky Dive Boost Rings (gliding launch rings ringing the floating edge!)
	var dr_mat := StandardMaterial3D.new()
	dr_mat.albedo_color = Color(1.0, 0.90, 0.42, 0.92)
	dr_mat.emission_enabled = true
	dr_mat.emission = Color(0.44, 0.96, 1.0)
	dr_mat.emission_energy_multiplier = 2.8
	dr_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var dive_specs: Array = LAPUTA_CITADEL_SPEC["dive_rings"]
	for di in range(dive_specs.size()):
		var dspec: Dictionary = dive_specs[di]
		var dr_holder := Node3D.new()
		dr_holder.name = "LaputaDiveBoostRing_%d" % di
		dr_holder.position = dspec["pos"]
		dr_holder.rotation_degrees = Vector3(0.0, float(dspec["rot_y"]), 0.0)
		dr_holder.set_meta("laputa_dive_ring", true)
		dr_holder.set_meta("dive_ring_idx", di)
		dr_holder.set_meta("dive_boost_dir", dspec["dir"])
		laputa_citadel_node.add_child(dr_holder)

		var t_mesh := TorusMesh.new()
		t_mesh.inner_radius = 1.65
		t_mesh.outer_radius = 1.98
		t_mesh.rings = 24
		t_mesh.ring_segments = 10
		t_mesh.material = dr_mat
		var t_mi := MeshInstance3D.new()
		t_mi.name = "DiveRingTorus"
		t_mi.mesh = t_mesh
		t_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
		t_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		dr_holder.add_child(t_mi)

		var dlgt := OmniLight3D.new()
		dlgt.light_color = Color(0.48, 0.96, 1.0)
		dlgt.light_energy = 2.6
		dlgt.omni_range = 12.0
		dr_holder.add_child(dlgt)

		var dlbl := Label3D.new()
		dlbl.text = "🦅 วงแหวนพุ่งร่อนเวหา"
		dlbl.position = Vector3(0.0, 2.55, 0.0)
		dlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		dlbl.font_size = 36
		dlbl.pixel_size = 0.0080
		dlbl.outline_size = 9
		dlbl.modulate = Color(1.0, 0.94, 0.56)
		dlbl.outline_modulate = Color(0.06, 0.14, 0.20)
		dr_holder.add_child(dlbl)

		laputa_dive_rings.append(dr_holder)

	var clbl := Label3D.new()
	clbl.text = "🏰 ปราสาทลอยฟ้าลาพิวต้า — Laputa Sky Citadel"
	clbl.position = Vector3(0.0, deck_y + 7.4, 0.0)
	clbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	clbl.font_size = 48
	clbl.pixel_size = 0.0095
	clbl.outline_size = 12
	clbl.modulate = Color(1.0, 0.94, 0.58)
	clbl.outline_modulate = Color(0.08, 0.14, 0.22)
	laputa_citadel_node.add_child(clbl)

	# Register Enterable Building #9 (Laputa Sky Sanctuary Hall) + Central Sky-Forged Mythic Relic Chest & Elevated Deck Pickup!
	var chest_world := laputa_citadel_node.transform * (LAPUTA_CITADEL_SPEC["chest_local"] as Vector3)
	_interior_chest_spots.append({
		"pos": chest_world,
		"gold": true,
		"rot": 0.0,
		"floor": 2,
		"is_laputa_sky_chest": true
	})
	upper_floor_chest_count += 1
	var laputa_pickup_world: Vector3 = laputa_citadel_node.transform * Vector3(0.0, deck_y + 0.04, -5.6)
	upper_floor_pickup_spots.append({
		"pos": laputa_pickup_world,
		"kind": "laputa_sanctuary",
		"floor": 2,
		"rot": 0.0
	})
	_add_ambient_emitter_3d(laputa_citadel_node, "HearthAmbienceAudio", "tavern_hearth_ambience", Vector3(0.0, deck_y + 1.4, 0.0), -17.0, 20.0, 4.0, true)
	enterable_building_count += 1
	_enterable_building_bounds.append({
		"node": laputa_citadel_node,
		"half_x": 4.4,
		"half_z": 4.0,
		"max_y": 3.85,
		"is_grand_2f": false,
		"kind": "laputa_sanctuary"
	})


func _build_sky_lift_towers() -> void:
	sky_lift_nodes.clear()
	_sky_lift_vanes.clear()

	var sl_root := Node3D.new()
	sl_root.name = "LaputaSkyLiftTowers"
	add_child(sl_root)

	var sl_path: String = String(SKY_LIFT_TOWER_SPEC["path"])
	var sl_ps: PackedScene = load(sl_path) if ResourceLoader.exists(sl_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.62, 0.60, 0.54)
	stone_mat.roughness = 0.84
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.36, 0.90)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.82, 0.26)
	ring_mat.emission_energy_multiplier = 2.6
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var beam_mat := StandardMaterial3D.new()
	beam_mat.albedo_color = Color(0.48, 0.96, 1.0, 0.24)
	beam_mat.emission_enabled = true
	beam_mat.emission = Color(0.42, 0.94, 1.0)
	beam_mat.emission_energy_multiplier = 2.2
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var mote_mat := StandardMaterial3D.new()
	mote_mat.albedo_color = Color(1.0, 0.92, 0.54, 0.90)
	mote_mat.emission_enabled = true
	mote_mat.emission = Color(1.0, 0.86, 0.36)
	mote_mat.emission_energy_multiplier = 2.4
	mote_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA

	for idx in range(SKY_LIFT_TOWER_SPECS.size()):
		var spec: Dictionary = SKY_LIFT_TOWER_SPECS[idx]
		var p2: Vector2 = spec["pos"]
		var gy := maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 1.5)
		var to_laputa := Vector2(LAPUTA_CITADEL_POS.x - p2.x, LAPUTA_CITADEL_POS.z - p2.y)
		var yaw_rad := atan2(to_laputa.x, to_laputa.y)

		var holder := Node3D.new()
		holder.name = "SkyLiftMooringTower_%d" % idx
		holder.position = Vector3(p2.x, gy - 0.08, p2.y)
		holder.rotation = Vector3(0.0, yaw_rad, 0.0)
		holder.set_meta("sky_lift_tower", true)
		holder.set_meta("sky_lift_id", String(spec["id"]))
		holder.set_meta("sky_lift_idx", idx)
		holder.set_meta("sky_lift_name", String(spec["name"]))
		holder.set_meta("sky_lift_name_en", String(spec["name_en"]))
		sl_root.add_child(holder)

		var vane: Node3D = null
		if sl_ps != null:
			var inst := sl_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				vane = inst.find_child("SkyLiftWindVane", true, false) as Node3D
				if is_instance_valid(vane):
					_sky_lift_vanes.append(vane)
		else:
			var pad_m := CylinderMesh.new()
			pad_m.top_radius = float(SKY_LIFT_TOWER_SPEC["pad_radius"])
			pad_m.bottom_radius = float(SKY_LIFT_TOWER_SPEC["pad_radius"]) + 0.45
			pad_m.height = float(SKY_LIFT_TOWER_SPEC["pad_height"])
			pad_m.radial_segments = 16
			pad_m.material = stone_mat
			var pad_mi := MeshInstance3D.new()
			pad_mi.mesh = pad_m
			pad_mi.position = Vector3(0.0, float(SKY_LIFT_TOWER_SPEC["pad_height"]) * 0.5, 0.0)
			holder.add_child(pad_mi)

		# Deep grounded stone foundation skirt strictly below GLB base y=-0.65 so Sky-Lift never floats or z-fights
		var plinth_m := CylinderMesh.new()
		plinth_m.top_radius = 2.38
		plinth_m.bottom_radius = 3.15
		plinth_m.height = 2.2
		plinth_m.radial_segments = 12
		plinth_m.material = stone_mat
		var plinth_mi := MeshInstance3D.new()
		plinth_mi.mesh = plinth_m
		plinth_mi.position = Vector3(0.0, -1.78, 0.0)
		holder.add_child(plinth_mi)

		# Open walkable Sky-Lift Updraft Pad + twin pylons & rear mast (center updraft shaft 100% open!)
		var sb := StaticBody3D.new()
		sb.name = "SkyLiftTowerCollision"
		var pad_cs := CollisionShape3D.new()
		var pad_cyl := CylinderShape3D.new()
		pad_cyl.radius = float(SKY_LIFT_TOWER_SPEC["pad_radius"])
		pad_cyl.height = float(SKY_LIFT_TOWER_SPEC["pad_height"])
		pad_cs.shape = pad_cyl
		pad_cs.position = SKY_LIFT_TOWER_SPEC["pad_pos"]
		sb.add_child(pad_cs)
		_add_ramp_collider(sb, Vector3(0.0, 0.0, 3.05), Vector3(0.0, 0.45, 2.10), 2.40, 0.24)
		for pb in SKY_LIFT_TOWER_SPEC["pillar_boxes"]:
			_add_box_collider(sb, pb["pos"], pb["size"])
		holder.add_child(sb)

		var updraft_pos: Vector3 = SKY_LIFT_TOWER_SPEC["updraft_local"]
		var ring_m := TorusMesh.new()
		ring_m.inner_radius = 1.38
		ring_m.outer_radius = 1.66
		ring_m.rings = 24
		ring_m.ring_segments = 10
		ring_m.material = ring_mat
		var ring_mi := MeshInstance3D.new()
		ring_mi.mesh = ring_m
		ring_mi.position = updraft_pos + Vector3(0.0, 0.04, 0.0)
		ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(ring_mi)

		# Translucent sky-lift wind column beacon guiding players' eyes up to Laputa!
		var b_cyl := CylinderMesh.new()
		b_cyl.top_radius = 0.95
		b_cyl.bottom_radius = 1.65
		b_cyl.height = 18.0
		b_cyl.radial_segments = 14
		b_cyl.cap_top = false
		b_cyl.cap_bottom = false
		b_cyl.material = beam_mat
		var b_mi := MeshInstance3D.new()
		b_mi.mesh = b_cyl
		b_mi.position = updraft_pos + Vector3(0.0, 9.0, 0.0)
		b_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(b_mi)

		var sl_lgt := OmniLight3D.new()
		sl_lgt.position = updraft_pos + Vector3(0.0, 2.2, 0.0)
		sl_lgt.light_color = Color(1.0, 0.88, 0.42)
		sl_lgt.light_energy = 4.4 if GameConfig.time_of_day == "twilight" else 2.4
		sl_lgt.omni_range = 22.0
		holder.add_child(sl_lgt)

		var sl_gp := GPUParticles3D.new()
		sl_gp.name = "SkyLiftUpdraftParticles"
		sl_gp.position = updraft_pos
		sl_gp.amount = 28
		sl_gp.lifetime = 2.2
		sl_gp.preprocess = 0.8
		var upm := ParticleProcessMaterial.new()
		upm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		upm.emission_ring_radius = 1.85
		upm.emission_ring_inner_radius = 0.45
		upm.emission_ring_height = 0.30
		upm.emission_ring_axis = Vector3.UP
		upm.direction = Vector3(0.0, 1.0, 0.0)
		upm.spread = 10.0
		upm.gravity = Vector3(0.0, 3.8, 0.0)
		upm.initial_velocity_min = 4.5
		upm.initial_velocity_max = 8.2
		upm.scale_min = 0.55
		upm.scale_max = 1.25
		sl_gp.process_material = upm
		var up_mesh := SphereMesh.new()
		up_mesh.radius = 0.085
		up_mesh.height = 0.17
		up_mesh.radial_segments = 8
		up_mesh.rings = 4
		up_mesh.material = mote_mat
		sl_gp.draw_pass_1 = up_mesh
		sl_gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(sl_gp)

		var sllbl := Label3D.new()
		sllbl.text = "🌀 %s • ขึ้นปราสาทลอยฟ้า [E]" % String(spec["name"])
		sllbl.position = Vector3(0.0, 5.2, 0.0)
		sllbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		sllbl.font_size = 40
		sllbl.pixel_size = 0.0085
		sllbl.outline_size = 10
		sllbl.modulate = Color(1.0, 0.92, 0.48)
		sllbl.outline_modulate = Color(0.08, 0.12, 0.18)
		holder.add_child(sllbl)

		sky_lift_nodes.append(holder)


func _build_enterable_windmill_house() -> void:
	# Round 54 Enterable Building #10: Sunflower Windmill Cottage in scenic Sunstone/Meadow countryside (>=22m clear of all neighbors!)
	_enterable_windmill_rotor = null
	var wx := WINDMILL_HOUSE_POS.x
	var wz := WINDMILL_HOUSE_POS.y
	var wy := maxf(TerrainMath.get_height(wx, wz), GameConfig.WATER_LEVEL + 2.0)

	var ent_wm := _place_enterable_hero_building("windmill_house", self, Vector3(wx, wy, wz), -38.0, 1.28, true)
	if ent_wm == null:
		return
	enterable_windmill_node = ent_wm
	enterable_windmill_node.set_meta("enterable_windmill_house", true)
	_enterable_windmill_rotor = enterable_windmill_node.find_child("WindmillRotorBlades", true, false) as Node3D

	# Deep stone foundation skirt strictly below scaled GLB base y=-0.704 so doorways & sculpted plinth never z-fight or float
	var skirt_m := BoxMesh.new()
	skirt_m.size = Vector3(8.3 * 1.28, 2.2, 7.3 * 1.28)
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.56, 0.52, 0.44)
	skirt_mat.roughness = 0.88
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -1.84, 0.0)
	enterable_windmill_node.add_child(sk_mi)

	var wlbl := Label3D.new()
	wlbl.text = "🌻 กระท่อมกังหันลมทุ่งทานตะวัน"
	wlbl.position = Vector3(0.0, 8.8 * 1.28, 0.0)
	wlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	wlbl.font_size = 38
	wlbl.pixel_size = 0.0082
	wlbl.outline_size = 10
	wlbl.modulate = Color(1.0, 0.94, 0.52)
	wlbl.outline_modulate = Color(0.12, 0.10, 0.06)
	enterable_windmill_node.add_child(wlbl)


func _compute_seaside_boathouse_pos2() -> Vector2:
	var ang := 1.82
	var shore_r := 386.0
	for probe in range(42):
		var pr := 340.0 + float(probe) * 3.0
		if TerrainMath.get_height(cos(ang) * pr, sin(ang) * pr) <= GameConfig.WATER_LEVEL + 1.35:
			shore_r = maxf(345.0, pr - 5.5)
			break
	return Vector2(cos(ang) * shore_r, sin(ang) * shore_r)


func _build_enterable_seaside_boathouse() -> void:
	# Round 54 Enterable Building #11: Seaside Ghibli Boathouse on the scenic South-West/South coastal shore!
	var ang := 1.82
	_enterable_boathouse_pos2 = _compute_seaside_boathouse_pos2()
	_enterable_lighthouse_pos2 = _compute_enterable_lighthouse_pos2()
	_compute_fishing_pier_placements()
	var bx := _enterable_boathouse_pos2.x
	var bz := _enterable_boathouse_pos2.y
	var by := maxf(TerrainMath.get_height(bx, bz), GameConfig.WATER_LEVEL + 1.25)

	var inland_dir := Vector2(-cos(ang), -sin(ang))
	var rot_deg := rad_to_deg(atan2(inland_dir.x, inland_dir.y))
	var ent_bh := _place_enterable_hero_building("seaside_boathouse", self, Vector3(bx, by, bz), rot_deg, 1.28, true)
	if ent_bh == null:
		return
	enterable_boathouse_node = ent_bh
	enterable_boathouse_node.set_meta("enterable_seaside_boathouse", true)

	# Sturdy weathered timber & stone coastal piling skirt strictly below scaled GLB stilts y=-1.536 so it never floats or z-fights
	var skirt_m := BoxMesh.new()
	skirt_m.size = Vector3(8.6 * 1.28, 2.4, 7.8 * 1.28)
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.42, 0.34, 0.26)
	skirt_mat.roughness = 0.90
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -2.76, 0.0)
	enterable_boathouse_node.add_child(sk_mi)

	var blbl := Label3D.new()
	blbl.text = "⛵ เรือนอู่เรือชายทะเล Ghibli"
	blbl.position = Vector3(0.0, 6.8 * 1.28, 0.0)
	blbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	blbl.font_size = 38
	blbl.pixel_size = 0.0082
	blbl.outline_size = 10
	blbl.modulate = Color(0.76, 0.96, 1.0)
	blbl.outline_modulate = Color(0.06, 0.14, 0.20)
	enterable_boathouse_node.add_child(blbl)


func _build_tactical_barrels() -> void:
	tactical_props.clear()
	tactical_barrels.clear()
	training_dummies.clear()

	_tactical_props_root = Node3D.new()
	_tactical_props_root.name = "TacticalProps"
	add_child(_tactical_props_root)

	var deck_y: float = float(LAPUTA_CITADEL_SPEC["deck_y"])
	# 12 Tactical Explosive Barrels: 6 Frost Crystal Kegs + 6 Ember Magma Kegs outside Enterable Buildings, Watchtowers & Laputa Deck!
	var specs := [
		{"kind": "frost_barrel", "pos": Vector3(22.5, 0.0, -3.5), "use_terrain": true},
		{"kind": "ember_barrel", "pos": Vector3(-6.5, 0.0, -13.5), "use_terrain": true},
		{"kind": "frost_barrel", "pos": Vector3(-191.5, 0.0, -191.5), "use_terrain": true},
		{"kind": "ember_barrel", "pos": Vector3(224.5, 0.0, -94.0), "use_terrain": true},
		{"kind": "frost_barrel", "pos": Vector3(-108.5, 0.0, 238.5), "use_terrain": true},
		{"kind": "ember_barrel", "pos": Vector3(240.0, 0.0, 178.5), "use_terrain": true},
		{"kind": "ember_barrel", "pos": Vector3(64.5, 0.0, -306.0), "use_terrain": true},
		{"kind": "frost_barrel", "pos": Vector3(-337.5, 0.0, 162.5), "use_terrain": true},
		{"kind": "ember_barrel", "pos": Vector3(-150.5, 0.0, -280.0), "use_terrain": true},
		{"kind": "frost_barrel", "pos": Vector3(172.5, 0.0, -220.5), "use_terrain": true},
		{"kind": "frost_barrel", "pos": LAPUTA_CITADEL_POS + Vector3(-7.4, deck_y, 4.6), "use_terrain": false},
		{"kind": "ember_barrel", "pos": LAPUTA_CITADEL_POS + Vector3(7.4, deck_y, -4.6), "use_terrain": false},
	]
	for idx in range(specs.size()):
		var sp: Dictionary = specs[idx]
		var p3: Vector3 = sp["pos"]
		if bool(sp["use_terrain"]):
			p3.y = maxf(TerrainMath.get_height(p3.x, p3.z), GameConfig.WATER_LEVEL + 0.6) - 0.02
		var tp := TacticalProp.new()
		tp.name = "TacticalBarrel_%d" % idx
		tp.prop_id = idx
		tp.prop_kind = String(sp["kind"])
		tp.position = p3
		_tactical_props_root.add_child(tp)
		_apply_visibility_range_recursive(tp, 210.0, 32.0)
		tactical_barrels.append(tp)
		tactical_props.append(tp)


func spawn_training_dummies_at_crown(world_ref_arg: Node = null) -> Array:
	var valid_existing: Array = []
	for d_raw in training_dummies:
		if is_instance_valid(d_raw):
			if world_ref_arg != null:
				d_raw.set("world_ref", world_ref_arg)
			valid_existing.append(d_raw)
	if valid_existing.size() == 3:
		training_dummies = valid_existing
		return training_dummies

	if is_instance_valid(_training_dummies_root):
		_training_dummies_root.queue_free()
	training_dummies.clear()

	_training_dummies_root = Node3D.new()
	_training_dummies_root.name = "CrownTrainingArena"
	add_child(_training_dummies_root)

	# 3 Cute Turnip-Head Training Dummies lined up at 10m / 18m / 28m on Crown Forge's sunlit West training range!
	var crown: Vector3 = GameConfig.POI_LOCATIONS[0]["pos"]
	var dummy_specs := [
		{"off": Vector2(-9.8, -1.8), "label": "10m"},
		{"off": Vector2(-17.9, 1.6), "label": "18m"},
		{"off": Vector2(-27.6, 4.7), "label": "28m"},
	]
	for idx in range(dummy_specs.size()):
		var dsp: Dictionary = dummy_specs[idx]
		var off: Vector2 = dsp["off"]
		var dx := crown.x + off.x
		var dz := crown.z + off.y
		var dy := TerrainMath.get_height(dx, dz)
		var tp := TacticalProp.new()
		tp.name = "TrainingDummy_%d" % idx
		tp.prop_id = 100 + idx
		tp.prop_kind = "training_dummy"
		tp.range_label = String(dsp["label"])
		tp.world_ref = world_ref_arg
		tp.position = Vector3(dx, dy, dz)
		tp.rotation = Vector3(0.0, atan2(-off.x, -off.y), 0.0)
		_training_dummies_root.add_child(tp)
		training_dummies.append(tp)
		if not tactical_props.has(tp):
			tactical_props.append(tp)

	# Sunlit wooden range signboard facing Crown Forge plaza (non-blocking)
	var sign_lbl := Label3D.new()
	sign_lbl.name = "TrainingRangeHeader"
	sign_lbl.text = GameConfig.tr_keyed("🎯 Cozy Tour Training Range (10m • 18m • 28m)", "🎯 สนามซ้อมยิง Cozy Tour (10m • 18m • 28m)")
	sign_lbl.position = Vector3(crown.x - 14.5, TerrainMath.get_height(crown.x - 14.5, crown.z + 1.0) + 3.6, crown.z + 1.0)
	sign_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	sign_lbl.font_size = 42
	sign_lbl.pixel_size = 0.0085
	sign_lbl.outline_size = 11
	sign_lbl.modulate = Color(1.0, 0.94, 0.56)
	sign_lbl.outline_modulate = Color(0.10, 0.08, 0.04)
	_training_dummies_root.add_child(sign_lbl)

	return training_dummies


# --- ROUND 55: ROYAL SKY AIRSHIP CONVOY, 5 GUILD BOUNTY NOTICE BOARDS, HOT-ZONE AURA, 3 GALE RING LAUNCHERS, SPIRIT LANTERN & ENTERABLE PHASE 4 ---

func _compute_enterable_lighthouse_pos2() -> Vector2:
	# Scenic SW coastal headland at ang=2.34 rad (>=38m clear of Tidal Bay, Marsh House, Ancient Forest & Crystal Lighthouse!)
	var ang := 2.34
	var shore_r := 396.0
	for probe in range(44):
		var pr := 340.0 + float(probe) * 3.0
		if TerrainMath.get_height(cos(ang) * pr, sin(ang) * pr) <= GameConfig.WATER_LEVEL + 0.90:
			shore_r = maxf(350.0, pr - 22.0)
			break
	return Vector2(cos(ang) * shore_r, sin(ang) * shore_r)


func update_sky_airship_pose(angle_rad: float, t_sec: float = 0.0) -> void:
	if not is_instance_valid(sky_airship_node):
		return
	var ax := sin(angle_rad) * SKY_AIRSHIP_ORBIT_RX
	var az := sin(2.0 * angle_rad) * (SKY_AIRSHIP_ORBIT_RZ * 0.72)
	var ay := SKY_AIRSHIP_ALTITUDE + sin(t_sec * 0.85) * 1.10
	var dx := cos(angle_rad) * SKY_AIRSHIP_ORBIT_RX
	var dz := 2.0 * cos(2.0 * angle_rad) * (SKY_AIRSHIP_ORBIT_RZ * 0.72)
	sky_airship_heading = atan2(dx, dz)
	sky_airship_node.position = Vector3(ax, ay, az)
	sky_airship_node.rotation = Vector3(0.0, sky_airship_heading, sin(t_sec * 0.65) * 0.032)


func _build_royal_sky_airship() -> void:
	_airship_prop_l = null
	_airship_prop_r = null
	sky_airship_node = Node3D.new()
	sky_airship_node.name = "RoyalSkyAirship"
	sky_airship_node.set_meta("royal_sky_airship", true)
	add_child(sky_airship_node)

	var air_path := "res://assets/models/custom/ghibli_royal_sky_airship.glb"
	var loaded_glb := false
	if ResourceLoader.exists(air_path):
		var ps: PackedScene = load(air_path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			if inst != null:
				sky_airship_node.add_child(inst)
				loaded_glb = true
				_airship_prop_l = inst.find_child("AirshipPropellerL", true, false) as Node3D
				_airship_prop_r = inst.find_child("AirshipPropellerR", true, false) as Node3D

	if not loaded_glb:
		var hull_mat := StandardMaterial3D.new()
		hull_mat.albedo_color = Color(0.95, 0.90, 0.78)
		hull_mat.roughness = 0.55
		var trim_mat := StandardMaterial3D.new()
		trim_mat.albedo_color = Color(0.76, 0.22, 0.20)
		trim_mat.roughness = 0.45
		var hull_m := CapsuleMesh.new()
		hull_m.radius = 2.8
		hull_m.height = 14.5
		hull_m.material = hull_mat
		var hull_mi := MeshInstance3D.new()
		hull_mi.name = "AirshipHull"
		hull_mi.mesh = hull_m
		hull_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
		hull_mi.position = Vector3(0.0, 2.8, 0.0)
		sky_airship_node.add_child(hull_mi)

		var gond_m := BoxMesh.new()
		gond_m.size = Vector3(2.2, 1.8, 6.2)
		gond_m.material = trim_mat
		var gond_mi := MeshInstance3D.new()
		gond_mi.name = "AirshipGondola"
		gond_mi.mesh = gond_m
		gond_mi.position = Vector3(0.0, -0.4, 0.0)
		sky_airship_node.add_child(gond_mi)

		var prop_mat := StandardMaterial3D.new()
		prop_mat.albedo_color = Color(0.92, 0.74, 0.28)
		prop_mat.metallic = 0.65
		prop_mat.roughness = 0.30
		for side_x in [-2.6, 2.6]:
			var pm := BoxMesh.new()
			pm.size = Vector3(1.8, 0.28, 0.14)
			pm.material = prop_mat
			var pmi := MeshInstance3D.new()
			pmi.name = "AirshipPropellerL" if side_x < 0.0 else "AirshipPropellerR"
			pmi.mesh = pm
			pmi.position = Vector3(side_x, 0.2, -1.8)
			sky_airship_node.add_child(pmi)
			if side_x < 0.0:
				_airship_prop_l = pmi
			else:
				_airship_prop_r = pmi

	var algt := OmniLight3D.new()
	algt.position = Vector3(0.0, -1.6, 0.0)
	algt.light_color = Color(1.0, 0.86, 0.42)
	algt.light_energy = 5.0 if GameConfig.time_of_day == "twilight" else 2.6
	algt.omni_range = 36.0
	sky_airship_node.add_child(algt)

	var albl := Label3D.new()
	albl.text = "🚢 เรือเหาะหลวงส่งเสบียง — Royal Sky Airship"
	albl.position = Vector3(0.0, 8.6, 0.0)
	albl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	albl.font_size = 50
	albl.pixel_size = 0.012
	albl.outline_size = 12
	albl.modulate = Color(1.0, 0.95, 0.72)
	albl.outline_modulate = Color(0.09, 0.06, 0.04, 0.94)
	sky_airship_node.add_child(albl)

	update_sky_airship_pose(sky_airship_angle, 0.0)


func set_hot_zone_poi_visual(poi_idx: int) -> void:
	for fi in range(forges.size()):
		var fg: ForgeStation = forges[fi] as ForgeStation
		if is_instance_valid(fg):
			fg.is_hot_zone_forge = (fi == poi_idx)

	if is_instance_valid(hot_zone_ring_node):
		hot_zone_ring_node.queue_free()
		hot_zone_ring_node = null

	if poi_idx < 0 or poi_idx >= GameConfig.POI_LOCATIONS.size():
		return
	var poi: Dictionary = GameConfig.POI_LOCATIONS[poi_idx]
	var center: Vector3 = poi["pos"]
	var hy: float = float(poi["height"])

	hot_zone_ring_node = Node3D.new()
	hot_zone_ring_node.name = "HotZoneGoldenForgeAura"
	hot_zone_ring_node.position = Vector3(center.x, hy, center.z)
	hot_zone_ring_node.set_meta("hot_zone_poi_idx", poi_idx)
	add_child(hot_zone_ring_node)

	# Crisp, non-intrusive Studio Ghibli Golden Temple Sky-Beacon (zero foreground yellow haze or waist-high torus clipping!)
	var ground_ring_mat := StandardMaterial3D.new()
	ground_ring_mat.albedo_color = Color(1.0, 0.88, 0.34, 0.44)
	ground_ring_mat.emission_enabled = true
	ground_ring_mat.emission = Color(1.0, 0.80, 0.22)
	ground_ring_mat.emission_energy_multiplier = 1.35
	ground_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ground_ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	var spire_ring_mat := StandardMaterial3D.new()
	spire_ring_mat.albedo_color = Color(1.0, 0.88, 0.32, 0.50)
	spire_ring_mat.emission_enabled = true
	spire_ring_mat.emission = Color(1.0, 0.80, 0.22)
	spire_ring_mat.emission_energy_multiplier = 1.45
	spire_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	spire_ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	# Flat flush plaza perimeter rim + slender elevated crown halo rings around the upper sky-spire!
	var ring_specs := [
		{"y": 0.08, "r_in": 21.85, "r_out": 22.05, "scale_y": 0.20, "mat": ground_ring_mat},
		{"y": 22.0, "r_in": 4.40, "r_out": 4.72, "scale_y": 1.0, "mat": spire_ring_mat},
		{"y": 33.0, "r_in": 3.00, "r_out": 3.28, "scale_y": 1.0, "mat": spire_ring_mat},
	]
	for ri in range(ring_specs.size()):
		var rs: Dictionary = ring_specs[ri]
		var tm := TorusMesh.new()
		tm.inner_radius = float(rs["r_in"])
		tm.outer_radius = float(rs["r_out"])
		tm.rings = 32
		tm.ring_segments = 10
		tm.material = rs["mat"] as Material
		var tmi := MeshInstance3D.new()
		tmi.name = "HotZoneHaloRing_%d" % ri
		tmi.mesh = tm
		tmi.position = Vector3(0.0, float(rs["y"]), 0.0)
		tmi.scale = Vector3(1.0, float(rs["scale_y"]), 1.0)
		tmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		hot_zone_ring_node.add_child(tmi)

	# Slender sky-spire starting above the Forge rooftop (y = 10..52m) so ground plaza & buildings stay 100% clear!
	var beam_mat := StandardMaterial3D.new()
	beam_mat.albedo_color = Color(1.0, 0.88, 0.36, 0.09)
	beam_mat.emission_enabled = true
	beam_mat.emission = Color(1.0, 0.82, 0.26)
	beam_mat.emission_energy_multiplier = 1.25
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	beam_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var bm := CylinderMesh.new()
	bm.top_radius = 0.90
	bm.bottom_radius = 2.60
	bm.height = 42.0
	bm.radial_segments = 18
	bm.cap_top = false
	bm.cap_bottom = false
	bm.material = beam_mat
	var bmi := MeshInstance3D.new()
	bmi.name = "HotZoneSkyPillar"
	bmi.mesh = bm
	bmi.position = Vector3(0.0, 31.0, 0.0)
	bmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hot_zone_ring_node.add_child(bmi)

	var gp := GPUParticles3D.new()
	gp.name = "HotZoneGoldenMotes"
	gp.position = Vector3(0.0, 1.5, 0.0)
	gp.amount = 28
	gp.lifetime = 4.2
	gp.preprocess = 1.2
	gp.visibility_aabb = AABB(Vector3(-26, -2, -26), Vector3(52, 54, 52))
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	pm.emission_ring_radius = 16.0
	pm.emission_ring_inner_radius = 4.0
	pm.emission_ring_height = 2.0
	pm.emission_ring_axis = Vector3.UP
	pm.direction = Vector3(0.0, 1.0, 0.0)
	pm.spread = 14.0
	pm.gravity = Vector3(0.0, 0.85, 0.0)
	pm.initial_velocity_min = 2.2
	pm.initial_velocity_max = 4.4
	pm.scale_min = 0.65
	pm.scale_max = 1.30
	gp.process_material = pm
	var mote_mesh := SphereMesh.new()
	mote_mesh.radius = 0.11
	mote_mesh.height = 0.22
	mote_mesh.radial_segments = 8
	mote_mesh.rings = 4
	mote_mesh.material = spire_ring_mat
	gp.draw_pass_1 = mote_mesh
	gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	hot_zone_ring_node.add_child(gp)
	_register_regional_particle_emitter(gp, 175.0)


func _build_guild_bounty_notice_boards() -> void:
	bounty_board_nodes.clear()
	var bb_root := Node3D.new()
	bb_root.name = "GuildBountyNoticeBoards"
	add_child(bb_root)

	var bb_path := "res://assets/models/custom/ghibli_bounty_notice_board.glb"
	var bb_ps: PackedScene = load(bb_path) if ResourceLoader.exists(bb_path) else null

	# 1 Interactive Ghibli Bounty Notice Board in each of the 5 Forge Towns (>= 17m clear of Forges & >= 26m clear of enterable doorways!)
	var board_specs := [
		{"poi_idx": 0, "off": Vector2(7.2, 16.0)},
		{"poi_idx": 1, "off": Vector2(17.5, -1.0)},
		{"poi_idx": 2, "off": Vector2(4.0, -16.5)},
		{"poi_idx": 3, "off": Vector2(17.0, -0.5)},
		{"poi_idx": 4, "off": Vector2(-6.0, 17.5)},
	]
	for idx in range(board_specs.size()):
		var sp: Dictionary = board_specs[idx]
		var pidx: int = int(sp["poi_idx"])
		if pidx >= GameConfig.POI_LOCATIONS.size():
			continue
		var poi: Dictionary = GameConfig.POI_LOCATIONS[pidx]
		var center: Vector3 = poi["pos"]
		var off: Vector2 = sp["off"]
		var bx := center.x + off.x
		var bz := center.z + off.y
		var by := TerrainMath.get_height(bx, bz)
		var rot_y := rad_to_deg(atan2(-off.x, -off.y))

		var holder := Node3D.new()
		holder.name = "GuildBountyBoard_%d" % idx
		holder.position = Vector3(bx, by - 0.02, bz)
		holder.rotation_degrees = Vector3(0.0, rot_y, 0.0)
		holder.set_meta("bounty_notice_board", true)
		holder.set_meta("bounty_board_idx", idx)
		holder.set_meta("poi_idx", pidx)
		holder.set_meta("poi_name", String(poi["name"]))
		bb_root.add_child(holder)

		if bb_ps != null:
			var inst := bb_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
		else:
			var wood_mat := StandardMaterial3D.new()
			wood_mat.albedo_color = Color(0.46, 0.30, 0.18)
			wood_mat.roughness = 0.82
			var board_m := BoxMesh.new()
			board_m.size = Vector3(1.65, 2.25, 0.24)
			board_m.material = wood_mat
			var board_mi := MeshInstance3D.new()
			board_mi.mesh = board_m
			board_mi.position = Vector3(0.0, 1.15, 0.0)
			holder.add_child(board_mi)

		var sb := StaticBody3D.new()
		sb.name = "BountyBoardCollision"
		_add_box_collider(sb, Vector3(0.0, 1.075, 0.0), Vector3(2.10, 2.65, 0.70))
		holder.add_child(sb)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(0.0, 2.45, 0.45)
		lgt.light_color = Color(1.0, 0.84, 0.34)
		lgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.35
		lgt.omni_range = 11.0
		holder.add_child(lgt)

		var lbl := Label3D.new()
		lbl.text = GameConfig.tr_keyed("🎯 Guild Bounty Board [{interact}]", "🎯 กระดานล่าค่าหัวกิลด์ [{interact}]")
		lbl.position = Vector3(0.0, 3.15, 0.0)
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.font_size = 38
		lbl.pixel_size = 0.0082
		lbl.outline_size = 10
		lbl.modulate = Color(1.0, 0.90, 0.42)
		lbl.outline_modulate = Color(0.14, 0.08, 0.04, 0.95)
		holder.add_child(lbl)

		bounty_board_nodes.append(holder)


func _build_gale_ring_launcher_pads() -> void:
	gale_ring_pads.clear()
	var gr_root := Node3D.new()
	gr_root.name = "LaputaGaleRingLaunchers"
	add_child(gr_root)

	var pad_path := "res://assets/models/custom/ghibli_gale_jump_geyser_pad.glb"
	var pad_ps: PackedScene = load(pad_path) if ResourceLoader.exists(pad_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.58, 0.56, 0.50)
	stone_mat.roughness = 0.86
	var halo_mat := StandardMaterial3D.new()
	halo_mat.albedo_color = Color(0.42, 0.96, 1.0, 0.88)
	halo_mat.emission_enabled = true
	halo_mat.emission = Color(0.32, 0.92, 1.0)
	halo_mat.emission_energy_multiplier = 2.8
	halo_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	halo_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	for idx in range(GALE_RING_PAD_SPECS.size()):
		var spec: Dictionary = GALE_RING_PAD_SPECS[idx]
		var p2: Vector2 = spec["pos"]
		var gy := maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 1.5)
		var yaw_rad := atan2(-p2.x, -p2.y)

		var holder := Node3D.new()
		holder.name = "GaleRingLauncherPad_%d" % idx
		holder.position = Vector3(p2.x, gy - 0.06, p2.y)
		holder.rotation = Vector3(0.0, yaw_rad, 0.0)
		holder.set_meta("gale_ring_pad", true)
		holder.set_meta("gale_ring_idx", idx)
		holder.set_meta("gale_ring_id", String(spec["id"]))
		holder.set_meta("gale_ring_name", String(spec["name"]))
		holder.set_meta("gale_ring_name_en", String(spec["name_en"]))
		gr_root.add_child(holder)

		if pad_ps != null:
			var inst := pad_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
		else:
			var dais_m := CylinderMesh.new()
			dais_m.top_radius = 1.70
			dais_m.bottom_radius = 1.95
			dais_m.height = 0.80
			dais_m.radial_segments = 16
			dais_m.material = stone_mat
			var dais_mi := MeshInstance3D.new()
			dais_mi.mesh = dais_m
			dais_mi.position = Vector3(0.0, -0.05, 0.0)
			holder.add_child(dais_mi)
		_add_grounded_skirt(holder, 1.98, 1.98, 0.02, Color(0.56, 0.57, 0.56), true, 16, 1.45, 0.90)

		# Low flat walkable ring pad collider (0 overhead blocking polys!)
		var sb := StaticBody3D.new()
		sb.name = "GaleRingPadCollision"
		var pad_cs := CollisionShape3D.new()
		var pad_cyl := CylinderShape3D.new()
		pad_cyl.radius = 1.70
		pad_cyl.height = 0.80
		pad_cs.shape = pad_cyl
		pad_cs.position = Vector3(0.0, -0.05, 0.0)
		sb.add_child(pad_cs)
		holder.add_child(sb)

		var ring_m := TorusMesh.new()
		ring_m.inner_radius = 1.18
		ring_m.outer_radius = 1.42
		ring_m.rings = 24
		ring_m.ring_segments = 10
		ring_m.material = halo_mat
		var ring_mi := MeshInstance3D.new()
		ring_mi.name = "GaleRingHalo"
		ring_mi.mesh = ring_m
		ring_mi.position = Vector3(0.0, 0.44, 0.0)
		ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(ring_mi)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(0.0, 1.5, 0.0)
		lgt.light_color = Color(0.42, 0.96, 1.0)
		lgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 2.0
		lgt.omni_range = 18.0
		holder.add_child(lgt)

		var gp := GPUParticles3D.new()
		gp.name = "GaleRingUpdraftMotes"
		gp.position = Vector3(0.0, 0.42, 0.0)
		gp.amount = 22
		gp.lifetime = 1.8
		gp.preprocess = 0.6
		var pm := ParticleProcessMaterial.new()
		pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
		pm.emission_ring_radius = 1.45
		pm.emission_ring_inner_radius = 0.35
		pm.emission_ring_height = 0.20
		pm.emission_ring_axis = Vector3.UP
		pm.direction = Vector3(0.0, 1.0, 0.0)
		pm.spread = 12.0
		pm.gravity = Vector3(0.0, 2.8, 0.0)
		pm.initial_velocity_min = 3.8
		pm.initial_velocity_max = 6.8
		pm.scale_min = 0.50
		pm.scale_max = 1.15
		gp.process_material = pm
		var pmesh := SphereMesh.new()
		pmesh.radius = 0.08
		pmesh.height = 0.16
		pmesh.radial_segments = 8
		pmesh.rings = 4
		pmesh.material = halo_mat
		gp.draw_pass_1 = pmesh
		gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(gp)

		var lbl := Label3D.new()
		lbl.text = "🌪️ %s • วงแหวนลมร่อน [E]" % String(spec["name"])
		lbl.position = Vector3(0.0, 3.05, 0.0)
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.font_size = 38
		lbl.pixel_size = 0.0082
		lbl.outline_size = 10
		lbl.modulate = Color(0.56, 0.98, 1.0)
		lbl.outline_modulate = Color(0.06, 0.14, 0.20, 0.95)
		holder.add_child(lbl)

		gale_ring_pads.append(holder)


func _build_sun_sail_launch_pads() -> void:
	# Round 61: 3 Interactive Oasis Sun-Sail Launch Pads across SE Desert / Sunstone Canyon / Highland South!
	sun_sail_pads.clear()
	var ss_root := Node3D.new()
	ss_root.name = "OasisSunSailLaunchPads"
	add_child(ss_root)

	var sail_path := "res://assets/models/custom/ghibli_desert_sun_sail_pad.glb"
	var sail_ps: PackedScene = load(sail_path) if ResourceLoader.exists(sail_path) else null

	var sandstone_mat := StandardMaterial3D.new()
	sandstone_mat.albedo_color = Color(0.86, 0.70, 0.44)
	sandstone_mat.roughness = 0.82
	var cloth_mat := StandardMaterial3D.new()
	cloth_mat.albedo_color = Color(0.86, 0.24, 0.20)
	cloth_mat.roughness = 0.65
	var gold_trim_mat := StandardMaterial3D.new()
	gold_trim_mat.albedo_color = Color(1.0, 0.82, 0.28)
	gold_trim_mat.metallic = 0.42
	gold_trim_mat.roughness = 0.30
	var wind_ring_mat := StandardMaterial3D.new()
	wind_ring_mat.albedo_color = Color(0.28, 0.94, 0.88, 0.82)
	wind_ring_mat.emission_enabled = true
	wind_ring_mat.emission = Color(0.45, 0.92, 0.78)
	wind_ring_mat.emission_energy_multiplier = 2.4
	wind_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wind_ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	for idx in range(SUN_SAIL_PAD_SPECS.size()):
		var spec: Dictionary = SUN_SAIL_PAD_SPECS[idx]
		var sid: String = String(spec["id"])
		var sname: String = String(spec["name"])
		var sname_en: String = String(spec["name_en"])
		var p2: Vector2 = spec["pos"]
		var raw_dir: Vector3 = spec["dir"]
		var launch_dir: Vector3 = Vector3(raw_dir.x, 0.0, raw_dir.z).normalized()
		if launch_dir.length_squared() < 0.01:
			launch_dir = Vector3(-p2.x, 0.0, -p2.y).normalized()
		var gy: float = maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 1.5)
		var pad_world_pos := Vector3(p2.x, gy, p2.y)
		var yaw_rad: float = atan2(launch_dir.x, launch_dir.z)

		var holder := Node3D.new()
		holder.name = "OasisSunSailPad_%d_%s" % [idx, sid]
		holder.position = Vector3(p2.x, gy - 0.04, p2.y)
		holder.rotation = Vector3(0.0, yaw_rad, 0.0)
		holder.set_meta("sun_sail_pad", true)
		holder.set_meta("sun_sail_idx", idx)
		holder.set_meta("sun_sail_id", sid)
		holder.set_meta("sun_sail_name", sname)
		holder.set_meta("sun_sail_name_en", sname_en)
		ss_root.add_child(holder)

		if sail_ps != null:
			var inst := sail_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
		else:
			var dais_m := CylinderMesh.new()
			dais_m.top_radius = 1.48
			dais_m.bottom_radius = 1.72
			dais_m.height = 0.42
			dais_m.radial_segments = 16
			dais_m.material = sandstone_mat
			var dais_mi := MeshInstance3D.new()
			dais_mi.name = "SunSailFallbackDais"
			dais_mi.mesh = dais_m
			dais_mi.material_override = sandstone_mat
			dais_mi.position = Vector3(0.0, 0.21, 0.0)
			holder.add_child(dais_mi)

			var mast_m := CylinderMesh.new()
			mast_m.top_radius = 0.07
			mast_m.bottom_radius = 0.10
			mast_m.height = 3.2
			mast_m.radial_segments = 10
			mast_m.material = gold_trim_mat
			var mast_mi := MeshInstance3D.new()
			mast_mi.name = "SunSailFallbackMast"
			mast_mi.mesh = mast_m
			mast_mi.material_override = gold_trim_mat
			mast_mi.position = Vector3(0.0, 1.8, -1.10)
			holder.add_child(mast_mi)

			var sail_m := BoxMesh.new()
			sail_m.size = Vector3(1.85, 1.95, 0.12)
			sail_m.material = cloth_mat
			var sail_mi := MeshInstance3D.new()
			sail_mi.name = "SunSailFallbackCanvas"
			sail_mi.mesh = sail_m
			sail_mi.material_override = cloth_mat
			sail_mi.position = Vector3(0.0, 2.20, -1.02)
			holder.add_child(sail_mi)

		# Deep sandstone skirt so pad never floats on sloping dunes or hilltops (NULL_MAT=0!)
		var skirt_m := CylinderMesh.new()
		skirt_m.top_radius = 1.56
		skirt_m.bottom_radius = 2.15
		skirt_m.height = 1.85
		skirt_m.radial_segments = 14
		skirt_m.material = sandstone_mat
		var skirt_mi := MeshInstance3D.new()
		skirt_mi.name = "SunSailFoundationSkirt"
		skirt_mi.mesh = skirt_m
		skirt_mi.material_override = sandstone_mat
		skirt_mi.position = Vector3(0.0, -0.96, 0.0)
		holder.add_child(skirt_mi)

		# Walkable circular pedestal collider (zero overhead blocking collision!)
		var sb := StaticBody3D.new()
		sb.name = "SunSailPadCollision"
		var pad_cs := CollisionShape3D.new()
		var pad_cyl := CylinderShape3D.new()
		pad_cyl.radius = 1.55
		pad_cyl.height = 0.36
		pad_cs.shape = pad_cyl
		pad_cs.position = Vector3(0.0, 0.14, 0.0)
		sb.add_child(pad_cs)
		holder.add_child(sb)

		# Glowing turquoise-gold ground wind-ring (NULL_MAT=0!)
		var ring_m := TorusMesh.new()
		ring_m.inner_radius = 1.46
		ring_m.outer_radius = 1.72
		ring_m.rings = 24
		ring_m.ring_segments = 10
		ring_m.material = wind_ring_mat
		var ring_mi := MeshInstance3D.new()
		ring_mi.name = "SunSailWindRing"
		ring_mi.mesh = ring_m
		ring_mi.material_override = wind_ring_mat
		ring_mi.position = Vector3(0.0, 0.24, 0.0)
		ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(ring_mi)

		var slgt := OmniLight3D.new()
		slgt.name = "SunSailPadLight"
		slgt.position = Vector3(0.0, 1.9, 0.0)
		slgt.light_color = Color(1.0, 0.86, 0.42)
		slgt.light_energy = 3.6 if GameConfig.time_of_day == "twilight" else 1.8
		slgt.omni_range = 16.0
		holder.add_child(slgt)

		var slbl := Label3D.new()
		slbl.name = "SunSailPadLabel"
		slbl.text = "⛵ แท่นใบเรือลม"
		slbl.position = Vector3(0.0, 4.25, 0.0)
		slbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		slbl.font_size = 40
		slbl.pixel_size = 0.0084
		slbl.outline_size = 10
		slbl.modulate = Color(1.0, 0.92, 0.56)
		slbl.outline_modulate = Color(0.14, 0.08, 0.03, 0.95)
		holder.add_child(slbl)

		sun_sail_pads.append({
			"id": sid,
			"name": sname,
			"name_en": sname_en,
			"pos": pad_world_pos,
			"dir": launch_dir,
			"node": holder
		})


func _build_night_market_stalls() -> void:
	# Round 63: 3 Interactive Ghibli Spirit Night-Market Ramen & Dango Stalls at Crown, Highland & Oasis plazas!
	night_market_stalls.clear()
	var nm_root := Node3D.new()
	nm_root.name = "SpiritNightMarketStalls"
	add_child(nm_root)

	var stall_path: String = "res://assets/models/custom/ghibli_night_market_food_stall.glb"
	var stall_ps: PackedScene = load(stall_path) if ResourceLoader.exists(stall_path) else null

	var cedar_mat := StandardMaterial3D.new()
	cedar_mat.albedo_color = Color(0.46, 0.25, 0.14)
	cedar_mat.roughness = 0.78
	var lacquer_mat := StandardMaterial3D.new()
	lacquer_mat.albedo_color = Color(0.76, 0.14, 0.12)
	lacquer_mat.roughness = 0.48
	var slate_roof_mat := StandardMaterial3D.new()
	slate_roof_mat.albedo_color = Color(0.20, 0.22, 0.28)
	slate_roof_mat.roughness = 0.72
	var noren_mat := StandardMaterial3D.new()
	noren_mat.albedo_color = Color(0.16, 0.24, 0.48)
	noren_mat.roughness = 0.85
	var lantern_mat := StandardMaterial3D.new()
	lantern_mat.albedo_color = Color(1.0, 0.82, 0.46)
	lantern_mat.emission_enabled = true
	lantern_mat.emission = Color(1.0, 0.46, 0.18)
	lantern_mat.emission_energy_multiplier = 2.4
	var bowl_mat := StandardMaterial3D.new()
	bowl_mat.albedo_color = Color(0.96, 0.90, 0.78)
	bowl_mat.roughness = 0.36
	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.46, 0.45, 0.42)
	stone_mat.roughness = 0.88

	for idx in range(NIGHT_MARKET_STALL_SPECS.size()):
		var spec: Dictionary = NIGHT_MARKET_STALL_SPECS[idx]
		var sid: String = String(spec["id"])
		var sname: String = String(spec["name"])
		var sname_en: String = String(spec["name_en"])
		var p2: Vector2 = spec["pos"]
		var face2: Vector2 = spec.get("face", Vector2.ZERO)
		var to_face: Vector2 = face2 - p2
		var yaw_rad: float = atan2(to_face.x, to_face.y) if to_face.length_squared() > 0.01 else 0.0
		var gy: float = maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 1.5)
		var stall_world_pos := Vector3(p2.x, gy, p2.y)

		var holder := Node3D.new()
		holder.name = "NightMarketStall_%d_%s" % [idx, sid]
		holder.position = stall_world_pos
		holder.rotation = Vector3(0.0, yaw_rad, 0.0)
		holder.set_meta("night_market_stall", true)
		holder.set_meta("night_market_stall_idx", idx)
		holder.set_meta("night_market_stall_id", sid)
		holder.set_meta("night_market_stall_name", sname)
		holder.set_meta("night_market_stall_name_en", sname_en)
		nm_root.add_child(holder)

		var loaded_glb: bool = false
		if stall_ps != null:
			var inst := stall_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				_ensure_mesh_materials(inst, cedar_mat)
				loaded_glb = true

		if not loaded_glb:
			# Rich procedural Ghibli yatai Ramen & Dango food stall fallback (NULL_MAT=0!)
			var base_m := BoxMesh.new()
			base_m.size = Vector3(3.15, 0.92, 1.85)
			base_m.material = cedar_mat
			var base_mi := MeshInstance3D.new()
			base_mi.name = "StallFallbackCounter"
			base_mi.mesh = base_m
			base_mi.material_override = cedar_mat
			base_mi.position = Vector3(0.0, 0.46, -0.10)
			holder.add_child(base_mi)

			var top_m := BoxMesh.new()
			top_m.size = Vector3(3.30, 0.14, 2.05)
			top_m.material = lacquer_mat
			var top_mi := MeshInstance3D.new()
			top_mi.name = "StallFallbackCounterTop"
			top_mi.mesh = top_m
			top_mi.material_override = lacquer_mat
			top_mi.position = Vector3(0.0, 0.98, -0.04)
			holder.add_child(top_mi)

			for px: float in [-1.42, 1.42]:
				for pz: float in [-0.90, 0.80]:
					var post_m := CylinderMesh.new()
					post_m.top_radius = 0.075
					post_m.bottom_radius = 0.085
					post_m.height = 2.45
					post_m.radial_segments = 8
					post_m.material = lacquer_mat
					var post_mi := MeshInstance3D.new()
					post_mi.mesh = post_m
					post_mi.material_override = lacquer_mat
					post_mi.position = Vector3(px, 1.24, pz)
					holder.add_child(post_mi)

			var roof_m := BoxMesh.new()
			roof_m.size = Vector3(3.65, 0.24, 2.55)
			roof_m.material = slate_roof_mat
			var roof_mi := MeshInstance3D.new()
			roof_mi.name = "StallFallbackRoof"
			roof_mi.mesh = roof_m
			roof_mi.material_override = slate_roof_mat
			roof_mi.position = Vector3(0.0, 2.56, -0.04)
			holder.add_child(roof_mi)

			for n_i in range(4):
				var cur_m := BoxMesh.new()
				cur_m.size = Vector3(0.68, 0.56, 0.06)
				cur_m.material = noren_mat
				var cur_mi := MeshInstance3D.new()
				cur_mi.mesh = cur_m
				cur_mi.material_override = noren_mat
				cur_mi.position = Vector3(-1.08 + float(n_i) * 0.72, 2.15, 0.90)
				holder.add_child(cur_mi)

			for lx: float in [-1.32, -0.45, 0.45, 1.32]:
				var lan_m := SphereMesh.new()
				lan_m.radius = 0.16
				lan_m.height = 0.36
				lan_m.radial_segments = 10
				lan_m.rings = 6
				lan_m.material = lantern_mat
				var lan_mi := MeshInstance3D.new()
				lan_mi.mesh = lan_m
				lan_mi.material_override = lantern_mat
				lan_mi.position = Vector3(lx, 2.24, 1.12)
				lan_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				holder.add_child(lan_mi)

			for bx: float in [-0.65, 0.55]:
				var bwl_m := CylinderMesh.new()
				bwl_m.top_radius = 0.19
				bwl_m.bottom_radius = 0.11
				bwl_m.height = 0.16
				bwl_m.radial_segments = 10
				bwl_m.material = bowl_mat
				var bwl_mi := MeshInstance3D.new()
				bwl_mi.mesh = bwl_m
				bwl_mi.material_override = bowl_mat
				bwl_mi.position = Vector3(bx, 1.13, 0.42)
				holder.add_child(bwl_mi)

			var sk_m := BoxMesh.new()
			sk_m.size = Vector3(3.30, 0.30, 2.05)
			sk_m.material = stone_mat
			var sk_mi := MeshInstance3D.new()
			sk_mi.mesh = sk_m
			sk_mi.material_override = stone_mat
			sk_mi.position = Vector3(0.0, -0.15, -0.08)
			holder.add_child(sk_mi)

		# Compact counter collider leaving clear open approach space around the front counter
		var sb := StaticBody3D.new()
		sb.name = "NightMarketStallCollision"
		var stall_cs := CollisionShape3D.new()
		var stall_box := BoxShape3D.new()
		stall_box.size = Vector3(3.10, 2.35, 1.95)
		stall_cs.shape = stall_box
		stall_cs.position = Vector3(0.0, 1.18, -0.12)
		sb.add_child(stall_cs)
		holder.add_child(sb)

		# Warm red-gold lantern glow inviting heroes to stop for ramen & dango!
		var nmlgt := OmniLight3D.new()
		nmlgt.name = "NightMarketStallLight"
		nmlgt.position = Vector3(0.0, 2.25, 0.95)
		nmlgt.light_color = Color(1.0, 0.72, 0.34)
		nmlgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.75
		nmlgt.omni_range = 14.0
		holder.add_child(nmlgt)

		var nmlbl := Label3D.new()
		nmlbl.name = "NightMarketStallLabel"
		nmlbl.text = "🍜 ร้านราเมงและดังโงะ [E] (25 Shards)"
		nmlbl.position = Vector3(0.0, 3.65, 0.0)
		nmlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		nmlbl.font_size = 38
		nmlbl.pixel_size = 0.0082
		nmlbl.outline_size = 11
		nmlbl.modulate = Color(1.0, 0.92, 0.54)
		nmlbl.outline_modulate = Color(0.14, 0.06, 0.04, 0.96)
		holder.add_child(nmlbl)

		night_market_stalls.append({
			"id": sid,
			"name": sname,
			"name_en": sname_en,
			"pos": stall_world_pos,
			"node": holder
		})


func _build_sky_lantern_altars() -> void:
	# Round 63: 3 Interactive Moon-Festival Sky Lantern Release Altars perched on scenic dry hilltop terraces!
	sky_lantern_altars.clear()
	var sl_root := Node3D.new()
	sl_root.name = "MoonFestivalSkyLanternAltars"
	add_child(sl_root)

	var altar_path: String = "res://assets/models/custom/ghibli_sky_lantern_shrine.glb"
	var altar_ps: PackedScene = load(altar_path) if ResourceLoader.exists(altar_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.52, 0.54, 0.49)
	stone_mat.roughness = 0.86
	var vermilion_mat := StandardMaterial3D.new()
	vermilion_mat.albedo_color = Color(0.82, 0.18, 0.14)
	vermilion_mat.roughness = 0.52
	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.84, 0.34)
	gold_mat.metallic = 0.58
	gold_mat.roughness = 0.28
	var lantern_glow_mat := StandardMaterial3D.new()
	lantern_glow_mat.albedo_color = Color(1.0, 0.90, 0.54)
	lantern_glow_mat.emission_enabled = true
	lantern_glow_mat.emission = Color(1.0, 0.72, 0.22)
	lantern_glow_mat.emission_energy_multiplier = 2.8

	for idx in range(SKY_LANTERN_ALTAR_SPECS.size()):
		var spec: Dictionary = SKY_LANTERN_ALTAR_SPECS[idx]
		var aid: String = String(spec["id"])
		var aname: String = String(spec["name"])
		var aname_en: String = String(spec["name_en"])
		var p2: Vector2 = spec["pos"]
		var gy: float = maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 2.5)
		var altar_world_pos := Vector3(p2.x, gy, p2.y)
		var yaw_rad: float = atan2(-p2.x, -p2.y)

		var holder := Node3D.new()
		holder.name = "SkyLanternAltar_%d_%s" % [idx, aid]
		holder.position = altar_world_pos
		holder.rotation = Vector3(0.0, yaw_rad, 0.0)
		holder.set_meta("sky_lantern_altar", true)
		holder.set_meta("sky_lantern_altar_idx", idx)
		holder.set_meta("sky_lantern_altar_id", aid)
		holder.set_meta("sky_lantern_altar_name", aname)
		holder.set_meta("sky_lantern_altar_name_en", aname_en)
		sl_root.add_child(holder)

		var loaded_glb: bool = false
		if altar_ps != null:
			var inst := altar_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				_ensure_mesh_materials(inst, stone_mat)
				loaded_glb = true

		if not loaded_glb:
			# Scenic octagonal mossy stone dais + vermilion-gold arch + glowing lantern basket fallback (NULL_MAT=0!)
			var dais_m := CylinderMesh.new()
			dais_m.top_radius = 1.28
			dais_m.bottom_radius = 1.52
			dais_m.height = 0.56
			dais_m.radial_segments = 8
			dais_m.material = stone_mat
			var dais_mi := MeshInstance3D.new()
			dais_mi.name = "AltarFallbackDais"
			dais_mi.mesh = dais_m
			dais_mi.material_override = stone_mat
			dais_mi.position = Vector3(0.0, 0.28, 0.0)
			holder.add_child(dais_mi)

			for side: float in [-0.92, 0.92]:
				var pil_m := CylinderMesh.new()
				pil_m.top_radius = 0.085
				pil_m.bottom_radius = 0.105
				pil_m.height = 2.45
				pil_m.radial_segments = 10
				pil_m.material = vermilion_mat
				var pil_mi := MeshInstance3D.new()
				pil_mi.mesh = pil_m
				pil_mi.material_override = vermilion_mat
				pil_mi.position = Vector3(side, 1.72, 0.0)
				holder.add_child(pil_mi)

			var beam_m := BoxMesh.new()
			beam_m.size = Vector3(2.45, 0.20, 0.28)
			beam_m.material = vermilion_mat
			var beam_mi := MeshInstance3D.new()
			beam_mi.name = "AltarFallbackArchBeam"
			beam_mi.mesh = beam_m
			beam_mi.material_override = vermilion_mat
			beam_mi.position = Vector3(0.0, 2.92, 0.0)
			holder.add_child(beam_mi)

			var crest_m := SphereMesh.new()
			crest_m.radius = 0.18
			crest_m.height = 0.36
			crest_m.radial_segments = 10
			crest_m.rings = 6
			crest_m.material = gold_mat
			var crest_mi := MeshInstance3D.new()
			crest_mi.mesh = crest_m
			crest_mi.material_override = gold_mat
			crest_mi.position = Vector3(0.0, 3.16, 0.0)
			holder.add_child(crest_mi)

			for li in range(3):
				var la: float = float(li) * (TAU / 3.0)
				var lm := CylinderMesh.new()
				lm.top_radius = 0.18
				lm.bottom_radius = 0.13
				lm.height = 0.36
				lm.radial_segments = 10
				lm.material = lantern_glow_mat
				var lmi := MeshInstance3D.new()
				lmi.mesh = lm
				lmi.material_override = lantern_glow_mat
				lmi.position = Vector3(cos(la) * 0.34, 0.88 + float(li) * 0.06, sin(la) * 0.34)
				lmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				holder.add_child(lmi)

		# Deep octagonal stone foundation skirt strictly below y=0 so altar never floats!
		var skirt_m := CylinderMesh.new()
		skirt_m.top_radius = 1.38
		skirt_m.bottom_radius = 1.78
		skirt_m.height = 1.15
		skirt_m.radial_segments = 8
		skirt_m.material = stone_mat
		var skirt_mi := MeshInstance3D.new()
		skirt_mi.name = "SkyLanternAltarSkirt"
		skirt_mi.mesh = skirt_m
		skirt_mi.material_override = stone_mat
		skirt_mi.position = Vector3(0.0, -0.58, 0.0)
		holder.add_child(skirt_mi)

		# Pedestal collider
		var sb := StaticBody3D.new()
		sb.name = "SkyLanternAltarCollision"
		var ped_cs := CollisionShape3D.new()
		var ped_cyl := CylinderShape3D.new()
		ped_cyl.radius = 1.25
		ped_cyl.height = 1.15
		ped_cs.shape = ped_cyl
		ped_cs.position = Vector3(0.0, 0.58, 0.0)
		sb.add_child(ped_cs)
		holder.add_child(sb)

		# Warm amber altar beacon light
		var slgt := OmniLight3D.new()
		slgt.name = "SkyLanternAltarLight"
		slgt.position = Vector3(0.0, 2.35, 0.0)
		slgt.light_color = Color(1.0, 0.78, 0.34)
		slgt.light_energy = 3.8 if GameConfig.time_of_day == "twilight" else 2.0
		slgt.omni_range = 16.5
		holder.add_child(slgt)

		var slbl := Label3D.new()
		slbl.name = "SkyLanternAltarLabel"
		slbl.text = "🏮 ปล่อยโคมลอยขอพร [E]"
		slbl.position = Vector3(0.0, 3.85, 0.0)
		slbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		slbl.font_size = 40
		slbl.pixel_size = 0.0084
		slbl.outline_size = 11
		slbl.modulate = Color(1.0, 0.90, 0.46)
		slbl.outline_modulate = Color(0.14, 0.07, 0.03, 0.96)
		holder.add_child(slbl)

		sky_lantern_altars.append({
			"id": aid,
			"name": aname,
			"name_en": aname_en,
			"pos": altar_world_pos,
			"node": holder
		})


func _build_sky_glider_rings() -> void:
	# Round 64: 3 Scenic Aerial Sky-Glider Wind-Ring Boost Courses (4 rings each = 12 floating rings total!)
	sky_glider_rings.clear()
	_sky_ring_anims.clear()
	var sr_root := Node3D.new()
	sr_root.name = "SkyGliderWindRingCourses"
	add_child(sr_root)

	var ring_path: String = "res://assets/models/custom/ghibli_sky_glider_ring.glb"
	var ring_ps: PackedScene = load(ring_path) if ResourceLoader.exists(ring_path) else null

	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(0.98, 0.80, 0.30)
	gold_mat.metallic = 0.65
	gold_mat.roughness = 0.25
	gold_mat.emission_enabled = true
	gold_mat.emission = Color(1.0, 0.78, 0.26)
	gold_mat.emission_energy_multiplier = 0.85

	var halo_mat := StandardMaterial3D.new()
	halo_mat.albedo_color = Color(0.36, 0.96, 1.0, 0.68)
	halo_mat.emission_enabled = true
	halo_mat.emission = Color(0.28, 0.92, 1.0)
	halo_mat.emission_energy_multiplier = 2.4
	halo_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	halo_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	for c_raw in SKY_RING_COURSE_SPECS:
		var c_spec: Dictionary = c_raw
		var cid: String = String(c_spec["id"])
		var cname: String = String(c_spec["name"])
		var r_specs: Array = c_spec["rings"] as Array
		var ring_pts: Array[Vector3] = []
		for r_raw in r_specs:
			var rs: Dictionary = r_raw
			var p2: Vector2 = rs["pos"] as Vector2
			var base_y: float = maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL)
			ring_pts.append(Vector3(p2.x, base_y + float(rs["alt_off"]), p2.y))

		for ri in range(r_specs.size()):
			var rs_i: Dictionary = r_specs[ri]
			var rid: String = String(rs_i["id"])
			var pos: Vector3 = ring_pts[ri]
			var dir: Vector3 = Vector3.FORWARD
			if ring_pts.size() >= 2:
				if ri == 0:
					dir = (ring_pts[1] - ring_pts[0]).normalized()
				elif ri == ring_pts.size() - 1:
					dir = (ring_pts[ri] - ring_pts[ri - 1]).normalized()
				else:
					dir = (ring_pts[ri + 1] - ring_pts[ri - 1]).normalized()
			if dir.length_squared() < 0.001:
				dir = Vector3.FORWARD

			var holder := Node3D.new()
			holder.name = "SkyGliderRing_%s_%d" % [cid, ri]
			holder.position = pos
			var up_ax: Vector3 = Vector3.UP if absf(dir.dot(Vector3.UP)) < 0.98 else Vector3.FORWARD
			holder.basis = Basis.looking_at(dir, up_ax)
			holder.set_meta("sky_glider_ring", true)
			holder.set_meta("sky_ring_id", rid)
			holder.set_meta("sky_ring_course_id", cid)
			holder.set_meta("sky_ring_course_name", cname)
			holder.set_meta("sky_ring_idx", ri)
			holder.set_meta("sky_ring_dir", dir)
			sr_root.add_child(holder)

			var spin_pivot := Node3D.new()
			spin_pivot.name = "SkyRingSpinPivot"
			holder.add_child(spin_pivot)

			var loaded_glb: bool = false
			if ring_ps != null:
				var inst := ring_ps.instantiate() as Node3D
				if inst != null:
					spin_pivot.add_child(inst)
					_ensure_mesh_materials(inst, gold_mat)
					loaded_glb = true

			if not loaded_glb:
				var tor_m := TorusMesh.new()
				tor_m.inner_radius = 2.15
				tor_m.outer_radius = 2.60
				tor_m.rings = 28
				tor_m.ring_segments = 12
				tor_m.material = gold_mat
				var tor_mi := MeshInstance3D.new()
				tor_mi.name = "SkyRingFallbackGoldTorus"
				tor_mi.mesh = tor_m
				tor_mi.material_override = gold_mat
				tor_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
				tor_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				spin_pivot.add_child(tor_mi)

				for vi in range(4):
					var vang: float = float(vi) * (PI * 0.5)
					var vane_m := BoxMesh.new()
					vane_m.size = Vector3(0.32, 0.92, 0.14)
					vane_m.material = gold_mat
					var vane_mi := MeshInstance3D.new()
					vane_mi.name = "SkyRingFallbackVane_%d" % vi
					vane_mi.mesh = vane_m
					vane_mi.material_override = gold_mat
					vane_mi.position = Vector3(cos(vang) * 2.75, sin(vang) * 2.75, 0.0)
					vane_mi.rotation_degrees = Vector3(0.0, 0.0, rad_to_deg(vang) - 90.0)
					vane_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					spin_pivot.add_child(vane_mi)

			# Subtle glowing turquoise inner breeze halo (open 4.2m flight tunnel, NULL_MAT=0!)
			var halo_m := TorusMesh.new()
			halo_m.inner_radius = 1.92
			halo_m.outer_radius = 2.10
			halo_m.rings = 28
			halo_m.ring_segments = 10
			halo_m.material = halo_mat
			var halo_mi := MeshInstance3D.new()
			halo_mi.name = "SkyRingInnerBreezeHalo"
			halo_mi.mesh = halo_m
			halo_mi.material_override = halo_mat
			halo_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
			halo_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			spin_pivot.add_child(halo_mi)

			var rlgt := OmniLight3D.new()
			rlgt.name = "SkyRingBeaconLight"
			rlgt.light_color = Color(0.42, 0.96, 1.0)
			rlgt.light_energy = 2.8 if GameConfig.time_of_day == "twilight" else 1.7
			rlgt.omni_range = 14.0
			holder.add_child(rlgt)

			_sky_ring_anims.append({"spin": spin_pivot, "halo": halo_mi})
			sky_glider_rings.append({
				"id": rid,
				"course_id": cid,
				"course_name": cname,
				"ring_idx": ri,
				"pos": pos,
				"dir": dir,
				"node": holder
			})


func _build_wishing_wells() -> void:
	# Round 64: 3 Enchanted Ghibli Wishing Wells in Crown, Sunstone & Timberwood open plazas!
	wishing_wells.clear()
	var ww_root := Node3D.new()
	ww_root.name = "EnchantedWishingWells"
	add_child(ww_root)

	var well_path: String = "res://assets/models/custom/ghibli_wishing_well_fountain.glb"
	var well_ps: PackedScene = load(well_path) if ResourceLoader.exists(well_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.54, 0.56, 0.52)
	stone_mat.roughness = 0.86
	var moss_mat := StandardMaterial3D.new()
	moss_mat.albedo_color = Color(0.32, 0.64, 0.36)
	moss_mat.roughness = 0.84
	var wood_mat := StandardMaterial3D.new()
	wood_mat.albedo_color = Color(0.44, 0.27, 0.16)
	wood_mat.roughness = 0.78
	var water_mat := StandardMaterial3D.new()
	water_mat.albedo_color = Color(0.32, 0.92, 0.90)
	water_mat.emission_enabled = true
	water_mat.emission = Color(0.24, 0.88, 0.94)
	water_mat.emission_energy_multiplier = 2.0
	water_mat.roughness = 0.16
	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.84, 0.32)
	gold_mat.metallic = 0.56
	gold_mat.roughness = 0.26

	for idx in range(WISHING_WELL_SPECS.size()):
		var spec: Dictionary = WISHING_WELL_SPECS[idx]
		var wid: String = String(spec["id"])
		var wname: String = String(spec["name"])
		var wname_en: String = String(spec["name_en"])
		var p2: Vector2 = spec["pos"] as Vector2
		var gy: float = maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 2.0)
		var well_world_pos := Vector3(p2.x, gy, p2.y)
		var yaw_rad: float = atan2(-p2.x, -p2.y)

		var holder := Node3D.new()
		holder.name = "WishingWell_%d_%s" % [idx, wid]
		holder.position = well_world_pos
		holder.rotation = Vector3(0.0, yaw_rad, 0.0)
		holder.set_meta("wishing_well", true)
		holder.set_meta("wishing_well_idx", idx)
		holder.set_meta("wishing_well_id", wid)
		holder.set_meta("wishing_well_name", wname)
		holder.set_meta("wishing_well_name_en", wname_en)
		ww_root.add_child(holder)

		var loaded_glb: bool = false
		if well_ps != null:
			var inst := well_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				_ensure_mesh_materials(inst, stone_mat)
				_fwb().apply_wishing_well_biome_tint(inst, TerrainMath.get_biome_id(p2.x, p2.y))
				loaded_glb = true

		if not loaded_glb:
			# Rich procedural Totoro mossy stone wishing well + glowing turquoise pool + cedar roof fallback (NULL_MAT=0!)
			var wall_m := CylinderMesh.new()
			wall_m.top_radius = 1.24
			wall_m.bottom_radius = 1.32
			wall_m.height = 0.96
			wall_m.radial_segments = 16
			wall_m.material = stone_mat
			var wall_mi := MeshInstance3D.new()
			wall_mi.name = "WellFallbackStoneCurb"
			wall_mi.mesh = wall_m
			wall_mi.material_override = stone_mat
			wall_mi.position = Vector3(0.0, 0.48, 0.0)
			holder.add_child(wall_mi)

			var rim_m := TorusMesh.new()
			rim_m.inner_radius = 0.94
			rim_m.outer_radius = 1.28
			rim_m.rings = 20
			rim_m.ring_segments = 8
			rim_m.material = moss_mat
			var rim_mi := MeshInstance3D.new()
			rim_mi.name = "WellFallbackMossRim"
			rim_mi.mesh = rim_m
			rim_mi.material_override = moss_mat
			rim_mi.position = Vector3(0.0, 0.96, 0.0)
			holder.add_child(rim_mi)

			var pool_m := CylinderMesh.new()
			pool_m.top_radius = 0.98
			pool_m.bottom_radius = 0.98
			pool_m.height = 0.14
			pool_m.radial_segments = 16
			pool_m.material = water_mat
			var pool_mi := MeshInstance3D.new()
			pool_mi.name = "WellFallbackWaterPool"
			pool_mi.mesh = pool_m
			pool_mi.material_override = water_mat
			pool_mi.position = Vector3(0.0, 0.80, 0.0)
			pool_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(pool_mi)

			for sx: float in [-1.06, 1.06]:
				var post_m := CylinderMesh.new()
				post_m.top_radius = 0.08
				post_m.bottom_radius = 0.095
				post_m.height = 2.05
				post_m.radial_segments = 10
				post_m.material = wood_mat
				var post_mi := MeshInstance3D.new()
				post_mi.mesh = post_m
				post_mi.material_override = wood_mat
				post_mi.position = Vector3(sx, 1.85, 0.0)
				holder.add_child(post_mi)

			var roof_m := PrismMesh.new()
			roof_m.size = Vector3(2.85, 0.82, 2.05)
			roof_m.material = wood_mat
			var roof_mi := MeshInstance3D.new()
			roof_mi.name = "WellFallbackCedarRoof"
			roof_mi.mesh = roof_m
			roof_mi.material_override = wood_mat
			roof_mi.position = Vector3(0.0, 3.12, 0.0)
			holder.add_child(roof_mi)

			var bucket_m := CylinderMesh.new()
			bucket_m.top_radius = 0.17
			bucket_m.bottom_radius = 0.13
			bucket_m.height = 0.28
			bucket_m.radial_segments = 10
			bucket_m.material = gold_mat
			var bucket_mi := MeshInstance3D.new()
			bucket_mi.name = "WellFallbackGoldBucket"
			bucket_mi.mesh = bucket_m
			bucket_mi.material_override = gold_mat
			bucket_mi.position = Vector3(0.0, 1.72, 0.0)
			holder.add_child(bucket_mi)

		# Deep mossy stone foundation skirt strictly below y=0 so well never floats!
		var skirt_m := CylinderMesh.new()
		skirt_m.top_radius = 1.32
		skirt_m.bottom_radius = 1.62
		skirt_m.height = 1.10
		skirt_m.radial_segments = 14
		skirt_m.material = stone_mat
		var skirt_mi := MeshInstance3D.new()
		skirt_mi.name = "WishingWellStoneSkirt"
		skirt_mi.mesh = skirt_m
		skirt_mi.material_override = stone_mat
		skirt_mi.position = Vector3(0.0, -0.55, 0.0)
		holder.add_child(skirt_mi)

		# Compact circular basin collider leaving smooth open approach all around!
		var sb := StaticBody3D.new()
		sb.name = "WishingWellCollision"
		var well_cs := CollisionShape3D.new()
		var well_cyl := CylinderShape3D.new()
		well_cyl.radius = 1.35
		well_cyl.height = 1.35
		well_cs.shape = well_cyl
		well_cs.position = Vector3(0.0, 0.675, 0.0)
		sb.add_child(well_cs)
		holder.add_child(sb)

		# Soft turquoise water glow inside the well basin
		var wlgt := OmniLight3D.new()
		wlgt.name = "WishingWellWaterLight"
		wlgt.position = Vector3(0.0, 1.55, 0.0)
		wlgt.light_color = Color(0.32, 0.94, 0.92)
		wlgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.85
		wlgt.omni_range = 14.0
		holder.add_child(wlgt)

		var wlbl := Label3D.new()
		wlbl.name = "WishingWellLabel"
		wlbl.text = "⛲ บ่อน้ำอธิษฐาน [E] (45 Shards)"
		wlbl.position = Vector3(0.0, 3.95, 0.0)
		wlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		wlbl.font_size = 38
		wlbl.pixel_size = 0.0082
		wlbl.outline_size = 11
		wlbl.modulate = Color(0.64, 0.98, 0.96)
		wlbl.outline_modulate = Color(0.04, 0.14, 0.16, 0.96)
		holder.add_child(wlbl)

		wishing_wells.append({
			"id": wid,
			"name": wname,
			"name_en": wname_en,
			"pos": well_world_pos,
			"node": holder
		})


func spawn_spirit_lantern_at(pos: Vector3, owner_team: int = 0, aura_radius: float = 1.24) -> Node3D:
	var lpos := pos
	if absf(lpos.y) < 0.01:
		lpos.y = maxf(TerrainMath.get_height(lpos.x, lpos.z), GameConfig.WATER_LEVEL + 0.5)

	var holder := Node3D.new()
	holder.name = "SpiritLanternTotem_%d" % spirit_lantern_nodes.size()
	holder.position = lpos
	holder.set_meta("spirit_lantern_totem", true)
	holder.set_meta("owner_team", owner_team)
	add_child(holder)

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.52, 0.56, 0.50)
	stone_mat.roughness = 0.85

	var l_path := "res://assets/models/custom/ghibli_heal_totem_lantern.glb"
	var loaded_glb := false
	if ResourceLoader.exists(l_path):
		var ps: PackedScene = load(l_path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				_ensure_mesh_materials(inst, stone_mat)
				loaded_glb = true

	if not loaded_glb:
		var ped_m := CylinderMesh.new()
		ped_m.top_radius = 0.28
		ped_m.bottom_radius = 0.38
		ped_m.height = 1.05
		ped_m.radial_segments = 10
		ped_m.material = stone_mat
		var ped_mi := MeshInstance3D.new()
		ped_mi.mesh = ped_m
		ped_mi.material_override = stone_mat
		ped_mi.position = Vector3(0.0, 0.52, 0.0)
		holder.add_child(ped_mi)

		var glow_mat := StandardMaterial3D.new()
		glow_mat.albedo_color = Color(0.46, 0.98, 0.82)
		glow_mat.emission_enabled = true
		glow_mat.emission = Color(0.32, 0.96, 0.78)
		glow_mat.emission_energy_multiplier = 2.6
		var orb_m := SphereMesh.new()
		orb_m.radius = 0.26
		orb_m.height = 0.52
		orb_m.material = glow_mat
		var orb_mi := MeshInstance3D.new()
		orb_mi.mesh = orb_m
		orb_mi.material_override = glow_mat
		orb_mi.position = Vector3(0.0, 1.32, 0.0)
		holder.add_child(orb_mi)

	var is_wide_ward: bool = aura_radius > 2.0
	var aura_mat := StandardMaterial3D.new()
	aura_mat.albedo_color = Color(0.96, 0.90, 0.36, 0.72) if is_wide_ward else Color(0.38, 0.98, 0.80, 0.65)
	aura_mat.emission_enabled = true
	aura_mat.emission = Color(0.64, 0.98, 0.56) if is_wide_ward else Color(0.28, 0.96, 0.76)
	aura_mat.emission_energy_multiplier = 2.4 if is_wide_ward else 2.2
	aura_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	aura_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var aura_m := TorusMesh.new()
	aura_m.inner_radius = maxf(0.4, aura_radius - 0.14)
	aura_m.outer_radius = aura_radius + 0.08
	aura_m.rings = 36 if is_wide_ward else 20
	aura_m.ring_segments = 8
	aura_m.material = aura_mat
	var aura_mi := MeshInstance3D.new()
	aura_mi.name = "SpiritLanternAuraRing"
	aura_mi.mesh = aura_m
	aura_mi.material_override = aura_mat
	aura_mi.position = Vector3(0.0, 0.12, 0.0)
	aura_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(aura_mi)

	if is_wide_ward:
		var inner_mat := StandardMaterial3D.new()
		inner_mat.albedo_color = Color(0.42, 0.98, 0.72, 0.24)
		inner_mat.emission_enabled = true
		inner_mat.emission = Color(0.46, 0.98, 0.72)
		inner_mat.emission_energy_multiplier = 1.6
		inner_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		inner_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		inner_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var disc_m := CylinderMesh.new()
		disc_m.top_radius = aura_radius
		disc_m.bottom_radius = aura_radius
		disc_m.height = 0.05
		disc_m.radial_segments = 32
		disc_m.material = inner_mat
		var disc_mi := MeshInstance3D.new()
		disc_mi.name = "SpiritLanternHealFloorDisc"
		disc_mi.mesh = disc_m
		disc_mi.material_override = inner_mat
		disc_mi.position = Vector3(0.0, 0.06, 0.0)
		disc_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(disc_mi)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 1.35, 0.0)
	lgt.light_color = Color(0.62, 0.98, 0.68) if is_wide_ward else Color(0.42, 0.98, 0.82)
	lgt.light_energy = 3.2 if GameConfig.time_of_day == "twilight" else 1.8
	lgt.omni_range = 14.0 if is_wide_ward else 12.0
	holder.add_child(lgt)

	var sb := StaticBody3D.new()
	sb.name = "SpiritLanternCollision"
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 0.36 if is_wide_ward else 0.44
	cyl.height = 1.65
	cs.shape = cyl
	cs.position = Vector3(0.0, 0.825, 0.0)
	sb.add_child(cs)
	holder.add_child(sb)

	spirit_lantern_nodes.append(holder)
	return holder


func _build_enterable_harbor_lighthouse() -> void:
	# Round 55 Enterable Building #12: Coastal Sapphire Lighthouse on scenic SW coastal headland (spinning LighthouseLampBeam + +7.40m ocean gallery!)
	_enterable_lighthouse_beam = null
	var ang := 2.34
	_enterable_lighthouse_pos2 = _compute_enterable_lighthouse_pos2()
	var lx := _enterable_lighthouse_pos2.x
	var lz := _enterable_lighthouse_pos2.y
	var ly := maxf(TerrainMath.get_height(lx, lz), GameConfig.WATER_LEVEL + 1.85)

	var inland_dir := Vector2(-cos(ang), -sin(ang))
	var rot_deg := rad_to_deg(atan2(inland_dir.x, inland_dir.y))
	var ent_lh := _place_enterable_hero_building("harbor_lighthouse", self, Vector3(lx, ly, lz), rot_deg, 1.18, true)
	if ent_lh == null:
		return
	enterable_lighthouse_node = ent_lh
	enterable_lighthouse_node.set_meta("enterable_harbor_lighthouse", true)
	_enterable_lighthouse_beam = enterable_lighthouse_node.find_child("LighthouseLampBeam", true, false) as Node3D

	# Deep mossy stone headland foundation skirt strictly below scaled GLB plinth y=-1.062 so it never floats or z-fights on coastal slope!
	var skirt_m := CylinderMesh.new()
	skirt_m.top_radius = 3.65 * 1.18
	skirt_m.bottom_radius = 4.65 * 1.18
	skirt_m.height = 2.80
	skirt_m.radial_segments = 16
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.46, 0.50, 0.46)
	skirt_mat.roughness = 0.88
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -2.50, 0.0)
	enterable_lighthouse_node.add_child(sk_mi)

	# Sapphire-gold rotating beacon OmniLight3D inside upper lantern cupola!
	var top_lgt := OmniLight3D.new()
	top_lgt.position = Vector3(0.0, 9.05 * 1.18, 0.0)
	top_lgt.light_color = Color(0.56, 0.94, 1.0)
	top_lgt.light_energy = 4.8 if GameConfig.time_of_day == "twilight" else 2.6
	top_lgt.omni_range = 34.0
	enterable_lighthouse_node.add_child(top_lgt)

	var llbl := Label3D.new()
	llbl.text = "🗼 ประภาคารคริสตัลซัฟไฟร์ (เข้าได้ • หอชมทะเล +8.7 ม.)"
	llbl.position = Vector3(0.0, 13.4 * 1.18, 0.0)
	llbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	llbl.font_size = 40
	llbl.pixel_size = 0.0085
	llbl.outline_size = 10
	llbl.modulate = Color(0.72, 0.96, 1.0)
	llbl.outline_modulate = Color(0.06, 0.14, 0.22, 0.95)
	enterable_lighthouse_node.add_child(llbl)


func _build_enterable_spirit_greenhouse() -> void:
	# Round 55 Enterable Building #13: Botanical Glass Conservatory in scenic Central/NE Meadow clearing (open Front/Rear arches + rooftop garden!)
	var gx := ENTERABLE_GREENHOUSE_POS.x
	var gz := ENTERABLE_GREENHOUSE_POS.y
	var gy := maxf(TerrainMath.get_height(gx, gz), GameConfig.WATER_LEVEL + 1.8)

	var ent_gh := _place_enterable_hero_building("spirit_greenhouse", self, Vector3(gx, gy, gz), -32.0, 1.28, true)
	if ent_gh == null:
		return
	enterable_greenhouse_node = ent_gh
	enterable_greenhouse_node.set_meta("enterable_spirit_greenhouse", true)

	# Deep stone masonry plinth skirt strictly below scaled GLB foundation y=-0.704 so doorways & stairs never z-fight or float!
	var gh_min_gy: float = _sample_min_footprint_ground_y(enterable_greenhouse_node, 4.4 * 1.28, 3.9 * 1.28)
	var gh_top_y: float = -0.74
	var gh_bot_y: float = minf(gh_top_y - 2.20, (gh_min_gy - enterable_greenhouse_node.position.y) - 1.05)
	var gh_h: float = maxf(2.20, gh_top_y - gh_bot_y)
	var skirt_m := BoxMesh.new()
	skirt_m.size = Vector3(8.50 * 1.28, gh_h, 7.50 * 1.28)
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.54, 0.52, 0.46)
	skirt_mat.roughness = 0.88
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, gh_top_y - gh_h * 0.5, 0.0)
	enterable_greenhouse_node.add_child(sk_mi)

	# Scenic peaceful Kodama Spirit Lantern Totem welcoming visitors just beside the conservatory garden path!
	var lan_w := enterable_greenhouse_node.transform * Vector3(-5.8 * 1.28, 0.0, 4.4 * 1.28)
	lan_w.y = TerrainMath.get_height(lan_w.x, lan_w.z)
	spawn_spirit_lantern_at(lan_w, 0)

	var glbl := Label3D.new()
	glbl.text = "🌿 เรือนกระจกพฤกษาวิญญาณ (เข้าได้ • ดาดฟ้าสวนดอกไม้)"
	glbl.position = Vector3(0.0, 7.6 * 1.28, 0.0)
	glbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	glbl.font_size = 38
	glbl.pixel_size = 0.0082
	glbl.outline_size = 10
	glbl.modulate = Color(0.76, 1.0, 0.84)
	glbl.outline_modulate = Color(0.08, 0.14, 0.10, 0.95)
	enterable_greenhouse_node.add_child(glbl)


func _is_in_r57_clearing(x: float, z: float, extra_pad: float = 0.0) -> bool:
	var p := Vector2(x, z)
	if p.distance_to(ENTERABLE_KODAMA_TREEHOUSE_POS) < 19.5 + extra_pad:
		return true
	if p.distance_to(ENTERABLE_DESERT_TEA_INN_POS) < 19.5 + extra_pad:
		return true
	if p.distance_to(ENTERABLE_CLOCKTOWER_POS) < 24.0 + extra_pad:
		return true
	if p.distance_to(ENTERABLE_KORIKO_INN_POS) < 24.0 + extra_pad:
		return true
	for zr in ZIPLINE_ROUTE_SPECS:
		var pa: Vector2 = zr["pos_a"]
		var pb: Vector2 = zr["pos_b"]
		if p.distance_to(pa) < 10.5 + extra_pad or p.distance_to(pb) < 10.5 + extra_pad:
			return true
	for sv in SPIRIT_VAULT_SPECS:
		var sp: Vector2 = sv["pos"]
		if p.distance_to(sp) < 12.5 + extra_pad:
			return true
	for fp in _fishing_spot_placements:
		var fpos: Vector3 = fp["pos"]
		if p.distance_to(Vector2(fpos.x, fpos.z)) < 14.5 + extra_pad:
			return true
	return false


func _ensure_mesh_materials(node: Node, fallback_mat: StandardMaterial3D) -> void:
	if node == null or fallback_mat == null:
		return
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.material_override == null:
			for si in range(mi.mesh.get_surface_count()):
				if mi.get_active_material(si) == null:
					mi.set_surface_override_material(si, fallback_mat)
	for ch in node.get_children():
		_ensure_mesh_materials(ch, fallback_mat)


func _build_sky_cable_ziplines() -> void:
	# Round 57: 4 Scenic Bi-Directional Studio Ghibli Sky-Cable Ziplines spanning valleys & ridges!
	zipline_routes.clear()
	_zipline_pulley_wheels.clear()

	var zip_root := Node3D.new()
	zip_root.name = "SkyCableZiplineNetwork"
	add_child(zip_root)

	var tower_path := "res://assets/models/custom/ghibli_zipline_anchor_tower.glb"
	var tower_ps: PackedScene = load(tower_path) if ResourceLoader.exists(tower_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.50, 0.52, 0.48)
	stone_mat.roughness = 0.88
	var timber_mat := StandardMaterial3D.new()
	timber_mat.albedo_color = Color(0.46, 0.30, 0.17)
	timber_mat.roughness = 0.78
	var roof_mat := StandardMaterial3D.new()
	roof_mat.albedo_color = Color(0.76, 0.28, 0.22)
	roof_mat.roughness = 0.62
	var brass_mat := StandardMaterial3D.new()
	brass_mat.albedo_color = Color(0.90, 0.74, 0.30)
	brass_mat.metallic = 0.76
	brass_mat.roughness = 0.28
	var cable_mat := StandardMaterial3D.new()
	cable_mat.albedo_color = Color(0.88, 0.72, 0.30)
	cable_mat.metallic = 0.80
	cable_mat.roughness = 0.26
	cable_mat.emission_enabled = true
	cable_mat.emission = Color(0.96, 0.80, 0.34)
	cable_mat.emission_energy_multiplier = 0.38
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.36, 0.78)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.84, 0.28)
	ring_mat.emission_energy_multiplier = 2.0
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	for r_idx in range(ZIPLINE_ROUTE_SPECS.size()):
		var spec: Dictionary = ZIPLINE_ROUTE_SPECS[r_idx]
		var a2: Vector2 = spec["pos_a"]
		var b2: Vector2 = spec["pos_b"]
		var ha: float = maxf(TerrainMath.get_height(a2.x, a2.y), GameConfig.WATER_LEVEL + 1.2)
		var hb: float = maxf(TerrainMath.get_height(b2.x, b2.y), GameConfig.WATER_LEVEL + 1.2)

		# Guarantee generous rider clearance (>= 3.30m above terrain & >= 3.40m above viaduct+train) along actual inward pulley endpoints across any seed!
		var dir_ab: Vector2 = (b2 - a2).normalized()
		var pa2: Vector2 = a2 + dir_ab * ZIPLINE_PULLEY_LOCAL.z
		var pb2: Vector2 = b2 - dir_ab * ZIPLINE_PULLEY_LOCAL.z
		var lift_a: float = 0.0
		var lift_b: float = 0.0
		for _iter in range(3):
			var base_sa := Vector3(pa2.x, ha + lift_a + ZIPLINE_PULLEY_LOCAL.y, pa2.y)
			var base_sb := Vector3(pb2.x, hb + lift_b + ZIPLINE_PULLEY_LOCAL.y, pb2.y)
			var add_a: float = 0.0
			var add_b: float = 0.0
			for si in range(0, 97):
				var st: float = float(si) / 96.0
				var sp: Vector3 = base_sa.lerp(base_sb, st)
				var th: float = maxf(TerrainMath.get_height(sp.x, sp.z), GameConfig.WATER_LEVEL)
				var req_y: float = th + 5.50
				var rad_o: float = Vector2(sp.x, sp.z).length()
				if absf(rad_o - spirit_express_orbit_radius) < 6.5:
					var vd_y: float = get_viaduct_deck_y(atan2(sp.z, sp.x))
					req_y = maxf(req_y, vd_y + 6.85)
				if req_y > sp.y:
					var deficit: float = req_y - sp.y
					if st <= 0.35:
						add_a = maxf(add_a, deficit / maxf(0.5, 1.0 - st))
					elif st >= 0.65:
						add_b = maxf(add_b, deficit / maxf(0.5, st))
					else:
						add_a = maxf(add_a, deficit)
						add_b = maxf(add_b, deficit)
			lift_a = clampf(lift_a + add_a, 0.0, 24.0)
			lift_b = clampf(lift_b + add_b, 0.0, 24.0)
			if add_a < 0.01 and add_b < 0.01:
				break

		var yaw_a: float = atan2(b2.x - a2.x, b2.y - a2.y)
		var yaw_b: float = atan2(a2.x - b2.x, a2.y - b2.y)
		var dest_a: String = String(spec["dest_a"])
		var dest_b: String = String(spec["dest_b"])

		var holder_a := _spawn_zipline_anchor_tower(zip_root, tower_ps, r_idx, false, a2, ha, lift_a, yaw_a, dest_b, stone_mat, timber_mat, roof_mat, brass_mat, ring_mat)
		var holder_b := _spawn_zipline_anchor_tower(zip_root, tower_ps, r_idx, true, b2, hb, lift_b, yaw_b, dest_a, stone_mat, timber_mat, roof_mat, brass_mat, ring_mat)

		var pulley_a := holder_a.find_child("ZiplinePulleyWheel", true, false) as Node3D
		var pulley_b := holder_b.find_child("ZiplinePulleyWheel", true, false) as Node3D
		var start_world: Vector3 = pulley_a.global_position if is_instance_valid(pulley_a) else (holder_a.global_transform * ZIPLINE_PULLEY_LOCAL)
		var end_world: Vector3 = pulley_b.global_position if is_instance_valid(pulley_b) else (holder_b.global_transform * ZIPLINE_PULLEY_LOCAL)
		var span_vec: Vector3 = end_world - start_world
		var span_len: float = maxf(1.0, span_vec.length())

		# Taut braided brass-gold sky-cable CylinderMesh connecting both pulleys (explicit StandardMaterial3D, NULL_MAT=0!)
		var cable_m := CylinderMesh.new()
		cable_m.top_radius = 0.055
		cable_m.bottom_radius = 0.055
		cable_m.height = span_len
		cable_m.radial_segments = 8
		cable_m.material = cable_mat
		var cable_mi := MeshInstance3D.new()
		cable_mi.name = "ZiplineCable_%s" % String(spec["id"])
		cable_mi.mesh = cable_m
		cable_mi.material_override = cable_mat
		cable_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var c_dir: Vector3 = span_vec / span_len
		var up_ref: Vector3 = Vector3.UP if absf(c_dir.dot(Vector3.UP)) < 0.98 else Vector3.RIGHT
		var x_ax: Vector3 = up_ref.cross(c_dir).normalized()
		var z_ax: Vector3 = x_ax.cross(c_dir).normalized()
		cable_mi.transform = Transform3D(Basis(x_ax, c_dir, z_ax), (start_world + end_world) * 0.5)
		zip_root.add_child(cable_mi)

		zipline_routes.append({
			"id": String(spec["id"]),
			"name": String(spec["name"]),
			"dest_a": dest_a,
			"dest_b": dest_b,
			"start_world": start_world,
			"end_world": end_world,
			"tower_a_pos": Vector3(a2.x, ha, a2.y),
			"tower_b_pos": Vector3(b2.x, hb, b2.y),
			"tower_a_node": holder_a,
			"tower_b_node": holder_b,
			"length": span_len
		})


func _spawn_zipline_anchor_tower(
	parent: Node3D,
	tower_ps: PackedScene,
	route_idx: int,
	is_end_b: bool,
	pos2: Vector2,
	ground_y: float,
	lift_y: float,
	yaw_rad: float,
	dest_name: String,
	stone_mat: StandardMaterial3D,
	timber_mat: StandardMaterial3D,
	roof_mat: StandardMaterial3D,
	brass_mat: StandardMaterial3D,
	ring_mat: StandardMaterial3D
) -> Node3D:
	var holder := Node3D.new()
	holder.name = "ZiplineAnchorTower_%d_%s" % [route_idx, "B" if is_end_b else "A"]
	holder.position = Vector3(pos2.x, ground_y + lift_y, pos2.y)
	holder.rotation = Vector3(0.0, yaw_rad, 0.0)
	holder.set_meta("zipline_tower", true)
	holder.set_meta("zipline_route_idx", route_idx)
	holder.set_meta("zipline_is_end_b", is_end_b)
	holder.set_meta("zipline_dest_name", dest_name)
	holder.set_meta("ground_y", ground_y)
	parent.add_child(holder)

	var loaded_glb := false
	if tower_ps != null:
		var inst := tower_ps.instantiate() as Node3D
		if inst != null:
			holder.add_child(inst)
			_ensure_mesh_materials(inst, timber_mat)
			loaded_glb = true
			var pw := inst.find_child("ZiplinePulleyWheel", true, false) as Node3D
			if is_instance_valid(pw):
				_zipline_pulley_wheels.append(pw)

	if not loaded_glb:
		var post_m := BoxMesh.new()
		post_m.size = Vector3(1.10, 5.80, 1.10)
		post_m.material = timber_mat
		var post_mi := MeshInstance3D.new()
		post_mi.name = "ZiplinePylonFallback"
		post_mi.mesh = post_m
		post_mi.material_override = timber_mat
		post_mi.position = Vector3(0.0, 2.90, 0.0)
		holder.add_child(post_mi)

		var cap_m := BoxMesh.new()
		cap_m.size = Vector3(2.40, 0.45, 2.40)
		cap_m.material = roof_mat
		var cap_mi := MeshInstance3D.new()
		cap_mi.mesh = cap_m
		cap_mi.material_override = roof_mat
		cap_mi.position = Vector3(0.0, 6.05, 0.0)
		holder.add_child(cap_mi)

		var wheel_pivot := Node3D.new()
		wheel_pivot.name = "ZiplinePulleyWheel"
		wheel_pivot.position = ZIPLINE_PULLEY_LOCAL
		holder.add_child(wheel_pivot)
		var wm := CylinderMesh.new()
		wm.top_radius = 0.42
		wm.bottom_radius = 0.42
		wm.height = 0.16
		wm.radial_segments = 16
		wm.material = brass_mat
		var wmi := MeshInstance3D.new()
		wmi.mesh = wm
		wmi.material_override = brass_mat
		wmi.rotation_degrees = Vector3(0.0, 0.0, 90.0)
		wheel_pivot.add_child(wmi)
		_zipline_pulley_wheels.append(wheel_pivot)

	# Round 83 Studio Ghibli Timber-and-Stone Zipline Pylon Base (replaces bare grey cylinder with warm cedar timber struts, octagonal moss-stone plinth & brass collar — NULL_MAT=0!)
	var pier_h: float = maxf(2.4, lift_y + 2.4)
	var warm_stone_mat := StandardMaterial3D.new()
	warm_stone_mat.albedo_color = Color(0.64, 0.60, 0.52)
	warm_stone_mat.roughness = 0.88
	var ghibli_timber_mat := StandardMaterial3D.new()
	ghibli_timber_mat.albedo_color = Color(0.46, 0.29, 0.16)
	ghibli_timber_mat.roughness = 0.78
	var pier_top_r: float = 1.42
	var pier_bot_r: float = 1.92
	var pier_m := CylinderMesh.new()
	pier_m.top_radius = pier_top_r
	pier_m.bottom_radius = pier_bot_r
	pier_m.height = pier_h
	pier_m.radial_segments = 8
	pier_m.material = warm_stone_mat
	var pier_mi := MeshInstance3D.new()
	pier_mi.name = "ZiplineStonePier"
	pier_mi.mesh = pier_m
	pier_mi.material_override = warm_stone_mat
	pier_mi.position = Vector3(0.0, -0.42 - pier_h * 0.5, -0.25)
	pier_mi.set_meta("ghibli_timber_pylon", true)
	holder.add_child(pier_mi)
	# Round 91: 4 Warm Cedar Exterior Corner Struts dynamically computed from pier_top_r -> pier_bot_r (ZERO swallowed struts on tall 24m pylons!)
	var y_st_top: float = -0.38
	var y_st_bot: float = -0.46 - pier_h
	var r_st_top: float = pier_top_r + 0.08
	var r_st_bot: float = pier_bot_r + 0.08
	var strut_len: float = Vector2(r_st_bot - r_st_top, y_st_top - y_st_bot).length()
	var strut_m := BoxMesh.new()
	strut_m.size = Vector3(0.36, strut_len, 0.36)
	strut_m.material = ghibli_timber_mat
	var s_dirs: Array[Vector2] = [Vector2(-1.0, -1.0), Vector2(1.0, -1.0), Vector2(-1.0, 1.0), Vector2(1.0, 1.0)]
	for s_idx in range(s_dirs.size()):
		var d2: Vector2 = s_dirs[s_idx].normalized()
		var p_top := Vector3(d2.x * r_st_top, y_st_top, -0.25 + d2.y * r_st_top)
		var p_bot := Vector3(d2.x * r_st_bot, y_st_bot, -0.25 + d2.y * r_st_bot)
		var up_v: Vector3 = (p_top - p_bot).normalized()
		var tan_v: Vector3 = up_v.cross(Vector3(d2.x, 0.0, d2.y)).normalized()
		var out_v: Vector3 = tan_v.cross(up_v).normalized()
		var st_mi := MeshInstance3D.new()
		st_mi.name = "ZiplineTimberStrut" if s_idx == 0 else ("ZiplineTimberStrut_%d" % s_idx)
		st_mi.mesh = strut_m
		st_mi.material_override = ghibli_timber_mat
		st_mi.transform = Transform3D(Basis(out_v, up_v, tan_v), (p_bot + p_top) * 0.5)
		holder.add_child(st_mi)
	var collar_m := CylinderMesh.new()
	collar_m.top_radius = pier_top_r + 0.22
	collar_m.bottom_radius = pier_top_r + 0.28
	collar_m.height = 0.28
	collar_m.radial_segments = 8
	collar_m.material = brass_mat
	var collar_mi := MeshInstance3D.new()
	collar_mi.name = "ZiplineTimberCollar"
	collar_mi.mesh = collar_m
	collar_mi.material_override = brass_mat
	collar_mi.position = Vector3(0.0, -0.54, -0.25)
	holder.add_child(collar_mi)
	# Horizontal cedar collar bands + exterior timber cross-braces every ~5m on tall (lift_y > 6m) pylons!
	var tier_fracs: Array[float] = []
	if lift_y > 6.0:
		var n_tiers: int = maxi(1, int(floorf(pier_h / 5.0)))
		for ti in range(1, n_tiers + 1):
			tier_fracs.append(float(ti) / float(n_tiers + 1))
	elif pier_h >= 4.2:
		tier_fracs.append(0.42)
	for u_tier in tier_fracs:
		var r_here: float = lerpf(pier_top_r, pier_bot_r, u_tier)
		var y_here: float = -0.42 - pier_h * u_tier
		var mid_band_m := CylinderMesh.new()
		mid_band_m.top_radius = r_here + 0.18
		mid_band_m.bottom_radius = r_here + 0.24
		mid_band_m.height = 0.34
		mid_band_m.radial_segments = 8
		mid_band_m.material = ghibli_timber_mat
		var mid_band_mi := MeshInstance3D.new()
		mid_band_mi.name = "ZiplineTimberMidBand"
		mid_band_mi.mesh = mid_band_m
		mid_band_mi.material_override = ghibli_timber_mat
		mid_band_mi.position = Vector3(0.0, y_here, -0.25)
		holder.add_child(mid_band_mi)
		if pier_h >= 4.2:
			var brace_span: float = (r_here + 0.24) * 2.0
			var brace_m := BoxMesh.new()
			brace_m.size = Vector3(brace_span, 0.24, 0.28)
			brace_m.material = ghibli_timber_mat
			for b_idx in range(2):
				var br_mi := MeshInstance3D.new()
				br_mi.name = "ZiplineTimberCrossBrace_%d" % b_idx
				br_mi.mesh = brace_m
				br_mi.material_override = ghibli_timber_mat
				br_mi.position = Vector3(0.0, y_here, -0.25)
				br_mi.rotation = Vector3(0.0, float(b_idx) * PI * 0.5, 0.0)
				holder.add_child(br_mi)

	# Exact #166 Zipline Tower collider box (boarding zone z > 0.70 completely clear!) + pier collider when elevated
	var sb := StaticBody3D.new()
	sb.name = "ZiplineTowerCollision"
	_add_box_collider(sb, Vector3(0.0, 2.675, -0.25), Vector3(2.30, 6.15, 1.86))
	if lift_y > 0.1:
		var pier_cs := CollisionShape3D.new()
		var pier_cyl := CylinderShape3D.new()
		pier_cyl.radius = 1.65
		pier_cyl.height = lift_y + 0.5
		pier_cs.shape = pier_cyl
		pier_cs.position = Vector3(0.0, -0.40 - lift_y * 0.5, -0.25)
		sb.add_child(pier_cs)
	holder.add_child(sb)

	# Ground-level golden boarding ring + lantern light + crisp readable Label3D at player eye level!
	var ground_local_y: float = -lift_y
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 1.85
	ring_m.outer_radius = 2.08
	ring_m.rings = 24
	ring_m.ring_segments = 8
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "ZiplineBoardRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, ground_local_y + 0.12, 0.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(ring_mi)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, ZIPLINE_PULLEY_LOCAL.y - 0.5, 0.65)
	lgt.light_color = Color(1.0, 0.86, 0.42)
	lgt.light_energy = 3.6 if GameConfig.time_of_day == "twilight" else 1.8
	lgt.omni_range = 16.0
	holder.add_child(lgt)

	var lbl := Label3D.new()
	lbl.name = "ZiplineLabel"
	lbl.text = "🚠 โหนสายเคเบิลไป %s [E]" % dest_name
	lbl.position = Vector3(0.0, ground_local_y + 3.25, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 38
	lbl.pixel_size = 0.0085
	lbl.outline_size = 10
	lbl.modulate = Color(1.0, 0.94, 0.56)
	lbl.outline_modulate = Color(0.10, 0.08, 0.04, 0.95)
	holder.add_child(lbl)

	return holder


func _build_ancient_spirit_vaults() -> void:
	# Round 57: 3 Unlockable Ancient Spirit Vaults guarding Mythic Vault Treasure Caches!
	spirit_vaults.clear()
	var vault_root := Node3D.new()
	vault_root.name = "AncientSpiritVaults"
	add_child(vault_root)

	var vault_path := "res://assets/models/custom/ghibli_spirit_vault_gate.glb"
	var vault_ps: PackedScene = load(vault_path) if ResourceLoader.exists(vault_path) else null

	var stone_mat := StandardMaterial3D.new()
	stone_mat.albedo_color = Color(0.48, 0.52, 0.47)
	stone_mat.roughness = 0.86
	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(0.92, 0.76, 0.30)
	gold_mat.metallic = 0.75
	gold_mat.roughness = 0.28

	for v_idx in range(SPIRIT_VAULT_SPECS.size()):
		var spec: Dictionary = SPIRIT_VAULT_SPECS[v_idx]
		var p2: Vector2 = spec["pos"]
		var gy: float = maxf(TerrainMath.get_height(p2.x, p2.y), GameConfig.WATER_LEVEL + 1.5)
		var accent_col: Color = spec["accent"]

		var holder := Node3D.new()
		holder.name = "AncientSpiritVault_%s" % String(spec["id"])
		holder.position = Vector3(p2.x, gy - 0.04, p2.y)
		holder.rotation_degrees = Vector3(0.0, float(spec["rot_y"]), 0.0)
		holder.set_meta("spirit_vault", true)
		holder.set_meta("spirit_vault_idx", v_idx)
		holder.set_meta("spirit_vault_id", String(spec["id"]))
		holder.set_meta("spirit_vault_name", String(spec["name"]))
		vault_root.add_child(holder)

		var door_l: Node3D = null
		var door_r: Node3D = null
		var loaded_glb := false
		if vault_ps != null:
			var inst := vault_ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				_ensure_mesh_materials(inst, stone_mat)
				door_l = inst.find_child("VaultDoorL", true, false) as Node3D
				door_r = inst.find_child("VaultDoorR", true, false) as Node3D
				loaded_glb = true

		if not loaded_glb:
			# Hollow stone temple vestibule fallback with sliding VaultDoorL & VaultDoorR (NULL_MAT=0!)
			var fl_m := BoxMesh.new()
			fl_m.size = Vector3(5.20, 0.60, 3.40)
			fl_m.material = stone_mat
			var fl_mi := MeshInstance3D.new()
			fl_mi.mesh = fl_m
			fl_mi.material_override = stone_mat
			fl_mi.position = Vector3(0.0, 0.05, 0.0)
			holder.add_child(fl_mi)

			for side_s in [-1.0, 1.0]:
				var sw_m := BoxMesh.new()
				sw_m.size = Vector3(0.55, 4.20, 3.40)
				sw_m.material = stone_mat
				var sw_mi := MeshInstance3D.new()
				sw_mi.mesh = sw_m
				sw_mi.material_override = stone_mat
				sw_mi.position = Vector3(side_s * 2.32, 2.35, 0.0)
				holder.add_child(sw_mi)

			var bw_m := BoxMesh.new()
			bw_m.size = Vector3(5.20, 4.20, 0.55)
			bw_m.material = stone_mat
			var bw_mi := MeshInstance3D.new()
			bw_mi.mesh = bw_m
			bw_mi.material_override = stone_mat
			bw_mi.position = Vector3(0.0, 2.35, -1.42)
			holder.add_child(bw_mi)

			var rf_m := BoxMesh.new()
			rf_m.size = Vector3(5.60, 0.70, 3.80)
			rf_m.material = stone_mat
			var rf_mi := MeshInstance3D.new()
			rf_mi.mesh = rf_m
			rf_mi.material_override = stone_mat
			rf_mi.position = Vector3(0.0, 4.35, 0.0)
			holder.add_child(rf_mi)

			var dl_node := Node3D.new()
			dl_node.name = "VaultDoorL"
			dl_node.position = Vector3(-0.68, 1.85, 1.35)
			holder.add_child(dl_node)
			var dr_node := Node3D.new()
			dr_node.name = "VaultDoorR"
			dr_node.position = Vector3(0.68, 1.85, 1.35)
			holder.add_child(dr_node)
			for dn in [dl_node, dr_node]:
				var dm := BoxMesh.new()
				dm.size = Vector3(1.34, 3.05, 0.34)
				dm.material = gold_mat
				var dmi := MeshInstance3D.new()
				dmi.mesh = dm
				dmi.material_override = gold_mat
				dn.add_child(dmi)
			door_l = dl_node
			door_r = dr_node

		# Deep stone foundation plinth strictly below GLB root y=-0.30 so vault never floats on hillside!
		var skirt_m := BoxMesh.new()
		skirt_m.size = Vector3(5.20, 2.20, 3.16)
		skirt_m.material = stone_mat
		var skirt_mi := MeshInstance3D.new()
		skirt_mi.name = "VaultFoundationSkirt"
		skirt_mi.mesh = skirt_m
		skirt_mi.material_override = stone_mat
		skirt_mi.position = Vector3(0.0, -1.42, 0.0)
		holder.add_child(skirt_mi)

		# Exact #166 hollow perimeter shell StaticBody3D (floor_y=0.20, open 2.60x3.00m doorway + hollow interior treasure room!)
		var shell_sb := StaticBody3D.new()
		shell_sb.name = "VaultShellCollision"
		_add_box_collider(shell_sb, Vector3(0.0, -0.05, 0.0), Vector3(5.24, 0.50, 3.20))        # floor (top y=0.20)
		_add_ramp_collider(shell_sb, Vector3(0.0, 0.0, 2.00), Vector3(0.0, 0.20, 1.55), 2.60)   # entry ramp
		_add_box_collider(shell_sb, Vector3(-1.95, 1.925, 1.21), Vector3(1.30, 3.45, 0.78))     # front_pier_left
		_add_box_collider(shell_sb, Vector3(1.95, 1.925, 1.21), Vector3(1.30, 3.45, 0.78))      # front_pier_right
		_add_box_collider(shell_sb, Vector3(-2.37, 1.925, -0.39), Vector3(0.46, 3.45, 2.42))    # side_wall_left
		_add_box_collider(shell_sb, Vector3(2.37, 1.925, -0.39), Vector3(0.46, 3.45, 2.42))     # side_wall_right
		_add_box_collider(shell_sb, Vector3(0.0, 1.925, -1.36), Vector3(5.20, 3.45, 0.48))      # rear_wall
		_add_box_collider(shell_sb, Vector3(0.0, 3.90, 0.02), Vector3(5.48, 1.40, 3.52))        # roof_lintel
		holder.add_child(shell_sb)

		# Exact #166 toggleable center door_collider box (disabled cleanly on unlock so hero walks straight inside!)
		var door_sb := StaticBody3D.new()
		door_sb.name = "VaultDoorCollider"
		var door_cs := CollisionShape3D.new()
		door_cs.name = "DoorShape"
		var door_box := BoxShape3D.new()
		door_box.size = Vector3(2.60, 3.00, 0.30)
		door_cs.shape = door_box
		door_cs.position = Vector3(0.0, 1.70, 1.21)
		door_sb.add_child(door_cs)
		holder.add_child(door_sb)

		# Glowing golden vault threshold aura ring (explicit StandardMaterial3D, NULL_MAT=0!)
		var aura_mat := StandardMaterial3D.new()
		aura_mat.albedo_color = Color(1.0, 0.86, 0.34, 0.72)
		aura_mat.emission_enabled = true
		aura_mat.emission = accent_col
		aura_mat.emission_energy_multiplier = 2.2
		aura_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		aura_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var aura_m := TorusMesh.new()
		aura_m.inner_radius = 1.65
		aura_m.outer_radius = 1.92
		aura_m.rings = 24
		aura_m.ring_segments = 8
		aura_m.material = aura_mat
		var aura_mi := MeshInstance3D.new()
		aura_mi.name = "VaultThresholdAura"
		aura_mi.mesh = aura_m
		aura_mi.material_override = aura_mat
		aura_mi.position = Vector3(0.0, 0.14, 2.40)
		aura_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		holder.add_child(aura_mi)

		var lgt := OmniLight3D.new()
		lgt.position = Vector3(0.0, 2.60, 0.0)
		lgt.light_color = accent_col
		lgt.light_energy = 4.4 if GameConfig.time_of_day == "twilight" else 2.2
		lgt.omni_range = 20.0
		holder.add_child(lgt)

		var lbl := Label3D.new()
		lbl.name = "VaultLabel"
		lbl.text = "🔒 %s [E]" % String(spec["name"])
		lbl.position = Vector3(0.0, 5.45, 0.55)
		lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		lbl.font_size = 40
		lbl.pixel_size = 0.0088
		lbl.outline_size = 11
		lbl.modulate = Color(1.0, 0.90, 0.42)
		lbl.outline_modulate = Color(0.14, 0.08, 0.04, 0.95)
		holder.add_child(lbl)

		spirit_vaults.append({
			"id": String(spec["id"]),
			"name": String(spec["name"]),
			"name_en": String(spec["name_en"]),
			"node": holder,
			"pos": holder.global_position,
			"door_l": door_l,
			"door_r": door_r,
			"door_l_base_x": door_l.position.x if is_instance_valid(door_l) else -0.65,
			"door_r_base_x": door_r.position.x if is_instance_valid(door_r) else 0.65,
			"door_slide_dist": SPIRIT_VAULT_DOOR_SLIDE,
			"door_collider": door_sb,
			"label": lbl,
			"aura_mat": aura_mat,
			"is_unlocked": false,
			"open_t": 0.0,
			"loot_spawned": false,
			"interior_world": holder.global_transform * SPIRIT_VAULT_INTERIOR_LOCAL
		})


func _build_enterable_kodama_treehouse() -> void:
	# Round 57 Enterable Building #14: Ancient Kodama Cedar Treehouse in Ancient Spirit Forest clearing!
	var kx := ENTERABLE_KODAMA_TREEHOUSE_POS.x
	var kz := ENTERABLE_KODAMA_TREEHOUSE_POS.y
	var ky := maxf(TerrainMath.get_height(kx, kz), GameConfig.WATER_LEVEL + 1.5)

	var ent_kt := _place_enterable_hero_building("kodama_treehouse", self, Vector3(kx, ky, kz), 42.0, 1.28, true)
	if ent_kt == null:
		return
	enterable_kodama_treehouse_node = ent_kt
	enterable_kodama_treehouse_node.set_meta("enterable_kodama_treehouse", true)

	# Deep mossy cedar-root & stone plinth skirt strictly below scaled GLB foundation y=-0.77 so doorways never z-fight or float!
	var skirt_m := CylinderMesh.new()
	skirt_m.top_radius = 3.45 * 1.28
	skirt_m.bottom_radius = 4.25 * 1.28
	skirt_m.height = 2.40
	skirt_m.radial_segments = 16
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.36, 0.42, 0.34)
	skirt_mat.roughness = 0.88
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -2.00, 0.0)
	enterable_kodama_treehouse_node.add_child(sk_mi)

	var klbl := Label3D.new()
	klbl.text = "🌳 บ้านต้นไม้โคดามะโบราณ (เข้าได้ • ระเบียงชมป่า)"
	klbl.position = Vector3(0.0, 8.8 * 1.28, 0.0)
	klbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	klbl.font_size = 38
	klbl.pixel_size = 0.0082
	klbl.outline_size = 10
	klbl.modulate = Color(0.72, 1.0, 0.86)
	klbl.outline_modulate = Color(0.06, 0.14, 0.10, 0.95)
	enterable_kodama_treehouse_node.add_child(klbl)


func _build_enterable_desert_tea_inn() -> void:
	# Round 57 Enterable Building #15: Oasis Starlight Desert Tea Inn in Oasis Bazaar clearing!
	var dx := ENTERABLE_DESERT_TEA_INN_POS.x
	var dz := ENTERABLE_DESERT_TEA_INN_POS.y
	var dy := maxf(TerrainMath.get_height(dx, dz), GameConfig.WATER_LEVEL + 1.5)

	var ent_dt := _place_enterable_hero_building("desert_tea_inn", self, Vector3(dx, dy, dz), -24.0, 1.28, true)
	if ent_dt == null:
		return
	enterable_desert_tea_inn_node = ent_dt
	enterable_desert_tea_inn_node.set_meta("enterable_desert_tea_inn", true)

	# Deep warm sandstone masonry plinth skirt strictly below scaled GLB foundation y=-0.704 so doorways never z-fight or float!
	var skirt_m := BoxMesh.new()
	skirt_m.size = Vector3(8.10 * 1.28, 2.40, 7.24 * 1.28)
	var skirt_mat := StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.82, 0.66, 0.44)
	skirt_mat.roughness = 0.86
	skirt_m.material = skirt_mat
	var sk_mi := MeshInstance3D.new()
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -1.94, 0.0)
	enterable_desert_tea_inn_node.add_child(sk_mi)

	var dlbl := Label3D.new()
	dlbl.text = "🫖 โรงน้ำชาทะเลทรายดารา (เข้าได้ • ดาดฟ้าชมดาว)"
	dlbl.position = Vector3(0.0, 7.6 * 1.28, 0.0)
	dlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	dlbl.font_size = 38
	dlbl.pixel_size = 0.0082
	dlbl.outline_size = 10
	dlbl.modulate = Color(1.0, 0.90, 0.56)
	dlbl.outline_modulate = Color(0.18, 0.10, 0.04, 0.95)
	enterable_desert_tea_inn_node.add_child(dlbl)


func _compute_enterable_grounded_y(pos2: Vector2, rot_deg: float, half_x: float, half_z: float, stair_x: float) -> float:
	var r: float = deg_to_rad(rot_deg)
	var cr: float = cos(r)
	var sr: float = sin(r)
	var max_h: float = TerrainMath.get_height(pos2.x, pos2.y)
	for sx in [-half_x, 0.0, half_x]:
		for sz in [-half_z, 0.0, half_z]:
			var wx: float = pos2.x + sx * cr + sz * sr
			var wz: float = pos2.y - sx * sr + sz * cr
			max_h = maxf(max_h, TerrainMath.get_height(wx, wz))
	# Also clear stair foot landing so the exterior staircase entry never sinks into uphill terrain!
	var st_wx: float = pos2.x + stair_x * cr + (-half_z) * sr
	var st_wz: float = pos2.y - stair_x * sr + (-half_z) * cr
	max_h = maxf(max_h, TerrainMath.get_height(st_wx, st_wz))
	return maxf(max_h - 0.04, GameConfig.WATER_LEVEL + 2.0)


func _add_enterable_approach_ramp(holder: Node3D, step_local_xz: Vector2, out_dir_local: Vector2, width: float, mat: StandardMaterial3D, ramp_name: String) -> void:
	var step_world: Vector3 = holder.global_transform * Vector3(step_local_xz.x, 0.0, step_local_xz.y)
	var ground_h: float = TerrainMath.get_height(step_world.x, step_world.z)
	var drop: float = holder.position.y - ground_h
	if drop <= 0.12:
		return
	var run_len: float = clampf(drop * 2.15, 1.1, 5.2)
	var dir2: Vector2 = out_dir_local.normalized()
	var end_xz: Vector2 = step_local_xz + dir2 * run_len
	var end_world_probe: Vector3 = holder.global_transform * Vector3(end_xz.x, 0.0, end_xz.y)
	var end_ground_h: float = TerrainMath.get_height(end_world_probe.x, end_world_probe.z)
	var start_y_loc: float = minf(-0.18, (end_ground_h - holder.position.y) - 0.16)
	var start_loc: Vector3 = Vector3(end_xz.x, start_y_loc, end_xz.y)
	var top_loc: Vector3 = Vector3(step_local_xz.x, 0.02, step_local_xz.y)

	var sb: StaticBody3D = holder.get_node_or_null("EnterableInteriorCollision") as StaticBody3D
	if sb != null:
		_add_ramp_collider(sb, start_loc, top_loc, width)

	# Visual stone approach ramp matching the exact collider slope (NULL_MAT=0!)
	var delta_v: Vector3 = top_loc - start_loc
	var len_v: float = maxf(0.4, delta_v.length())
	var bm: BoxMesh = BoxMesh.new()
	bm.size = Vector3(width, 0.42, len_v)
	bm.material = mat
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = ramp_name
	mi.mesh = bm
	mi.material_override = mat
	var mid_v: Vector3 = (start_loc + top_loc) * 0.5
	var horiz_len: float = maxf(0.01, Vector2(delta_v.x, delta_v.z).length())
	var pitch_rad: float = atan2(delta_v.y, horiz_len)
	var yaw_rad: float = atan2(delta_v.x, delta_v.z)
	var basis_r: Basis = Basis(Vector3.UP, yaw_rad) * Basis(Vector3.RIGHT, -pitch_rad)
	mi.transform = Transform3D(basis_r, mid_v - basis_r.y * 0.21)
	holder.add_child(mi)


func _build_enterable_sunstone_clocktower() -> void:
	# Round 62 Enterable Building #16: Sunstone Autumn Clocktower Belfry (AAA Roomy 2-Story Hollow Landmark)!
	var cx: float = ENTERABLE_CLOCKTOWER_POS.x
	var cz: float = ENTERABLE_CLOCKTOWER_POS.y
	var rot_deg: float = 105.0
	var cy: float = _compute_enterable_grounded_y(ENTERABLE_CLOCKTOWER_POS, rot_deg, 4.3, 3.8, 5.325)

	var ent_ct: Node3D = _place_enterable_hero_building("sunstone_clocktower", self, Vector3(cx, cy, cz), rot_deg, 1.0, true)
	if ent_ct == null:
		return
	enterable_clocktower_node = ent_ct
	enterable_clocktower_node.set_meta("enterable_sunstone_clocktower", true)

	# Deep autumn stone masonry plinth skirt strictly below GLB foundation y=-0.55 so hillside slopes never float!
	var skirt_m: BoxMesh = BoxMesh.new()
	skirt_m.size = Vector3(9.44, 4.80, 8.64)
	var skirt_mat: StandardMaterial3D = StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.54, 0.46, 0.39)
	skirt_mat.roughness = 0.88
	skirt_m.material = skirt_mat
	var sk_mi: MeshInstance3D = MeshInstance3D.new()
	sk_mi.name = "ClocktowerFoundationSkirt"
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -2.97, 0.0)
	enterable_clocktower_node.add_child(sk_mi)

	var st_skirt_m: BoxMesh = BoxMesh.new()
	st_skirt_m.size = Vector3(1.48, 4.80, 0.94)
	st_skirt_m.material = skirt_mat
	var st_sk_mi: MeshInstance3D = MeshInstance3D.new()
	st_sk_mi.name = "ClocktowerStairFootSkirt"
	st_sk_mi.mesh = st_skirt_m
	st_sk_mi.material_override = skirt_mat
	st_sk_mi.position = Vector3(5.325, -2.97, -3.85)
	enterable_clocktower_node.add_child(st_sk_mi)

	# Grounded stone approach ramps connecting front/rear doorways & east stair foot cleanly to sloped hillside!
	_add_enterable_approach_ramp(enterable_clocktower_node, Vector2(0.0, 5.15), Vector2(0.0, 1.0), 2.75, skirt_mat, "ClocktowerFrontApproachRamp")
	_add_enterable_approach_ramp(enterable_clocktower_node, Vector2(0.0, -5.15), Vector2(0.0, -1.0), 2.75, skirt_mat, "ClocktowerRearApproachRamp")
	_add_enterable_approach_ramp(enterable_clocktower_node, Vector2(5.325, -5.10), Vector2(0.0, -1.0), 1.55, skirt_mat, "ClocktowerStairApproachRamp")

	var clbl: Label3D = Label3D.new()
	clbl.text = "🕰️ หอนาฬิกาฤดูใบไม้ร่วงซันสโตน (เข้าได้ • ระเบียงชมวิว)"
	clbl.position = Vector3(0.0, 13.55, 0.0)
	clbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	clbl.font_size = 38
	clbl.pixel_size = 0.0082
	clbl.outline_size = 10
	clbl.modulate = Color(1.0, 0.88, 0.56)
	clbl.outline_modulate = Color(0.18, 0.10, 0.05, 0.95)
	enterable_clocktower_node.add_child(clbl)


func _build_enterable_koriko_seaside_inn() -> void:
	# Round 62 Enterable Building #17: Koriko Seaside Cliffside Inn (Kiki Mediterranean 2-Story Hollow Landmark)!
	var kx: float = ENTERABLE_KORIKO_INN_POS.x
	var kz: float = ENTERABLE_KORIKO_INN_POS.y
	var rot_deg: float = 45.0
	var ky: float = _compute_enterable_grounded_y(ENTERABLE_KORIKO_INN_POS, rot_deg, 4.6, 3.8, 5.625)

	var ent_ki: Node3D = _place_enterable_hero_building("koriko_seaside_inn", self, Vector3(kx, ky, kz), rot_deg, 1.0, true)
	if ent_ki == null:
		return
	enterable_koriko_inn_node = ent_ki
	enterable_koriko_inn_node.set_meta("enterable_koriko_seaside_inn", true)

	# Deep Mediterranean coastal limestone plinth skirt strictly below GLB foundation y=-0.55 so cliffside slopes never float!
	var skirt_m: BoxMesh = BoxMesh.new()
	skirt_m.size = Vector3(10.04, 4.80, 8.64)
	var skirt_mat: StandardMaterial3D = StandardMaterial3D.new()
	skirt_mat.albedo_color = Color(0.76, 0.72, 0.64)
	skirt_mat.roughness = 0.86
	skirt_m.material = skirt_mat
	var sk_mi: MeshInstance3D = MeshInstance3D.new()
	sk_mi.name = "KorikoInnFoundationSkirt"
	sk_mi.mesh = skirt_m
	sk_mi.material_override = skirt_mat
	sk_mi.position = Vector3(0.0, -2.97, 0.0)
	enterable_koriko_inn_node.add_child(sk_mi)

	var st_skirt_m: BoxMesh = BoxMesh.new()
	st_skirt_m.size = Vector3(1.48, 4.80, 0.94)
	st_skirt_m.material = skirt_mat
	var st_sk_mi: MeshInstance3D = MeshInstance3D.new()
	st_sk_mi.name = "KorikoInnStairFootSkirt"
	st_sk_mi.mesh = st_skirt_m
	st_sk_mi.material_override = skirt_mat
	st_sk_mi.position = Vector3(5.625, -2.97, -3.85)
	enterable_koriko_inn_node.add_child(st_sk_mi)

	# Grounded coastal limestone approach ramps connecting front/rear doorways & east stair foot cleanly to terrain!
	_add_enterable_approach_ramp(enterable_koriko_inn_node, Vector2(0.0, 5.15), Vector2(0.0, 1.0), 2.85, skirt_mat, "KorikoInnFrontApproachRamp")
	_add_enterable_approach_ramp(enterable_koriko_inn_node, Vector2(0.0, -5.15), Vector2(0.0, -1.0), 2.85, skirt_mat, "KorikoInnRearApproachRamp")
	_add_enterable_approach_ramp(enterable_koriko_inn_node, Vector2(5.625, -5.10), Vector2(0.0, -1.0), 1.55, skirt_mat, "KorikoInnStairApproachRamp")

	var klbl: Label3D = Label3D.new()
	klbl.text = "🏡 โรงเตี๊ยมชายฝั่งโคริโกะ (เข้าได้ • ระเบียงชมทะเล)"
	klbl.position = Vector3(0.0, 12.15, 0.0)
	klbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	klbl.font_size = 38
	klbl.pixel_size = 0.0082
	klbl.outline_size = 10
	klbl.modulate = Color(1.0, 0.92, 0.72)
	klbl.outline_modulate = Color(0.16, 0.10, 0.06, 0.95)
	enterable_koriko_inn_node.add_child(klbl)


func _compute_fishing_pier_placements() -> void:
	_fishing_spot_placements.clear()
	var water_y: float = GameConfig.WATER_LEVEL
	for spec_raw in FISHING_PIER_SPECS:
		var spec: Dictionary = spec_raw as Dictionary
		var mode: String = String(spec.get("mode", "coast_angle"))
		var angle_offsets: Array[float] = [0.0]
		if mode != "probe_dir":
			angle_offsets = [0.0, 0.04, -0.04, 0.08, -0.08, 0.12, -0.12]
		var chosen_shore_2d: Vector2 = Vector2.ZERO
		var chosen_water_dir: Vector2 = Vector2(0.0, 1.0)
		var solved: bool = false

		for ang_off in angle_offsets:
			var start_p: Vector2 = Vector2.ZERO
			var water_dir: Vector2 = Vector2(0.0, 1.0)
			var max_d: float = 42.0
			if mode == "probe_dir":
				start_p = spec["start"] as Vector2
				water_dir = (spec["dir"] as Vector2).normalized()
				max_d = float(spec.get("max_dist", 42.0))
			else:
				var ang: float = float(spec.get("angle", 0.0)) + ang_off
				water_dir = Vector2(cos(ang), sin(ang)).normalized()
				# Start well inland (r=250m) so deep coastal bays on any seed still cross dry land -> ocean cleanly!
				start_p = water_dir * 250.0
				max_d = 250.0

			var steps: int = int(ceil(max_d / 0.5))
			var shore_2d: Vector2 = start_p + water_dir * (max_d * 0.5)
			var found_strict: bool = false
			var best_strict_score: float = 1e9
			var found_fallback: bool = false
			var best_fb_score: float = 1e9

			for si in range(steps + 1):
				var cand: Vector2 = start_p + water_dir * (float(si) * 0.5)
				var pier_c: Vector2 = cand + water_dir * 1.45
				var back_lip_c: Vector2 = pier_c - water_dir * 2.12
				var back_c: Vector2 = pier_c - water_dir * 3.50
				var ahead_c: Vector2 = pier_c + water_dir * FISHING_PIER_WATER_OFFSET_Z
				var h_cand: float = TerrainMath.get_height(cand.x, cand.y)
				var h_pier: float = TerrainMath.get_height(pier_c.x, pier_c.y)
				var h_back_lip: float = TerrainMath.get_height(back_lip_c.x, back_lip_c.y)
				var h_shore: float = TerrainMath.get_height(back_c.x, back_c.y)
				var h_water: float = TerrainMath.get_height(ahead_c.x, ahead_c.y)

				# Strict scenic shoreline: dry beach at shore approach lip (z=-2.12) & bank (z=-3.5), deep open water ahead!
				if h_water <= water_y - 0.40 and h_shore >= water_y + 0.12 and h_back_lip >= water_y - 0.08 and h_cand <= water_y + 0.55:
					if mode == "coast_angle":
						# Outermost dry-to-ocean beach crossing on coastal coves (never trapped behind outer sandbars!)
						shore_2d = cand
						found_strict = true
					else:
						var sc: float = absf(h_cand - (water_y + 0.12)) + maxf(0.0, h_shore - (water_y + 1.6)) * 0.8 + absf(h_pier - (water_y - 0.25)) * 0.35
						if (not found_strict) or sc < best_strict_score:
							best_strict_score = sc
							shore_2d = cand
							found_strict = true
				elif (not found_strict) and h_water <= water_y - 0.32 and h_shore >= water_y - 0.12:
					if mode == "coast_angle":
						shore_2d = cand
						found_fallback = true
					else:
						var fb_sc: float = absf(h_cand - (water_y + 0.20)) + absf(h_pier - water_y) * 0.5
						if (not found_fallback) or fb_sc < best_fb_score:
							best_fb_score = fb_sc
							shore_2d = cand
							found_fallback = true

			if found_strict or found_fallback:
				chosen_shore_2d = shore_2d
				chosen_water_dir = water_dir
				solved = true
				if found_strict:
					break

		if not solved:
			chosen_water_dir = (spec["dir"] as Vector2).normalized() if mode == "probe_dir" else Vector2(cos(float(spec.get("angle", 0.0))), sin(float(spec.get("angle", 0.0)))).normalized()
			chosen_shore_2d = ((spec["start"] as Vector2) + chosen_water_dir * (float(spec.get("max_dist", 42.0)) * 0.5)) if mode == "probe_dir" else (chosen_water_dir * 405.0)

		# Seat pier so landward back rests cleanly on dry bank while +Z juts gracefully over shimmering water!
		var pier_2d: Vector2 = chosen_shore_2d + chosen_water_dir * 1.45
		var pier_y: float = water_y + 0.36
		var yaw_w: float = atan2(chosen_water_dir.x, chosen_water_dir.y)
		var stand_pos: Vector3 = Vector3(pier_2d.x, pier_y + FISHING_PIER_DECK_Y, pier_2d.y)
		var water_2d: Vector2 = pier_2d + chosen_water_dir * FISHING_PIER_WATER_OFFSET_Z
		var water_pos: Vector3 = Vector3(water_2d.x, water_y + 0.05, water_2d.y)
		_fishing_spot_placements.append({
			"id": String(spec["id"]),
			"name": String(spec["name"]),
			"name_en": String(spec["name_en"]),
			"pier_pos": Vector3(pier_2d.x, pier_y, pier_2d.y),
			"pos": stand_pos,
			"water_pos": water_pos,
			"water_dir": chosen_water_dir,
			"yaw": yaw_w,
		})


func _build_fishing_piers() -> void:
	# Round 59: 6 Scenic Interactive Studio Ghibli Fishing Piers along riverbanks, Oasis spring lagoon & coastal coves!
	fishing_spots.clear()
	if _fishing_spot_placements.is_empty():
		_compute_fishing_pier_placements()

	var fishing_root := Node3D.new()
	fishing_root.name = "GhibliFishingPiers"
	add_child(fishing_root)

	var pier_path := "res://assets/models/custom/ghibli_fishing_pier_dock.glb"
	var pier_ps: PackedScene = load(pier_path) if ResourceLoader.exists(pier_path) else null
	var koi_path := "res://assets/models/custom/ghibli_ponyo_koi_fish.glb"
	var koi_ps: PackedScene = load(koi_path) if ResourceLoader.exists(koi_path) else null

	var cedar_mat := StandardMaterial3D.new()
	cedar_mat.albedo_color = Color(0.54, 0.38, 0.24)
	cedar_mat.roughness = 0.82
	var post_mat := StandardMaterial3D.new()
	post_mat.albedo_color = Color(0.38, 0.30, 0.22)
	post_mat.roughness = 0.88
	var lantern_mat := StandardMaterial3D.new()
	lantern_mat.albedo_color = Color(0.98, 0.36, 0.22)
	lantern_mat.emission_enabled = true
	lantern_mat.emission = Color(1.0, 0.48, 0.20)
	lantern_mat.emission_energy_multiplier = 2.0
	var koi_fallback_mat := StandardMaterial3D.new()
	koi_fallback_mat.albedo_color = Color(1.0, 0.44, 0.32)
	koi_fallback_mat.emission_enabled = true
	koi_fallback_mat.emission = Color(1.0, 0.62, 0.34)
	koi_fallback_mat.emission_energy_multiplier = 1.15
	koi_fallback_mat.roughness = 0.28

	for idx in range(_fishing_spot_placements.size()):
		var pl: Dictionary = _fishing_spot_placements[idx]
		var sid: String = String(pl["id"])
		var sname: String = String(pl["name"])
		var sname_en: String = String(pl["name_en"])
		var pier_pos: Vector3 = pl["pier_pos"] as Vector3
		var stand_pos: Vector3 = pl["pos"] as Vector3
		var water_pos: Vector3 = pl["water_pos"] as Vector3
		var yaw_w: float = float(pl["yaw"])

		var holder := Node3D.new()
		holder.name = "GhibliFishingPier_%s" % sid
		holder.position = pier_pos
		holder.rotation = Vector3(0.0, yaw_w, 0.0)
		holder.set_meta("fishing_spot", true)
		holder.set_meta("fishing_spot_idx", idx)
		holder.set_meta("fishing_spot_id", sid)
		holder.set_meta("fishing_spot_name", sname)
		fishing_root.add_child(holder)

		var loaded_pier: bool = false
		if pier_ps != null:
			var pinst := pier_ps.instantiate() as Node3D
			if pinst != null:
				holder.add_child(pinst)
				_ensure_mesh_materials(pinst, cedar_mat)
				loaded_pier = true

		if not loaded_pier:
			var deck_m := BoxMesh.new()
			deck_m.size = Vector3(FISHING_PIER_DECK_SIZE.x, 0.24, FISHING_PIER_DECK_SIZE.z)
			deck_m.material = cedar_mat
			var deck_mi := MeshInstance3D.new()
			deck_mi.mesh = deck_m
			deck_mi.material_override = cedar_mat
			deck_mi.position = Vector3(0.0, FISHING_PIER_DECK_Y - 0.12, FISHING_PIER_DECK_CENTER_Z)
			holder.add_child(deck_mi)

			for px in [-1.55, 1.55]:
				for pz in [-2.15, 0.0, 2.15]:
					var pil_m := CylinderMesh.new()
					pil_m.top_radius = 0.16
					pil_m.bottom_radius = 0.18
					pil_m.height = 3.20
					pil_m.radial_segments = 10
					pil_m.material = post_mat
					var pil_mi := MeshInstance3D.new()
					pil_mi.mesh = pil_m
					pil_mi.material_override = post_mat
					pil_mi.position = Vector3(px, -0.95, pz + FISHING_PIER_DECK_CENTER_Z)
					holder.add_child(pil_mi)

			var lan_m := SphereMesh.new()
			lan_m.radius = 0.24
			lan_m.height = 0.48
			lan_m.material = lantern_mat
			var lan_mi := MeshInstance3D.new()
			lan_mi.mesh = lan_m
			lan_mi.material_override = lantern_mat
			lan_mi.position = Vector3(1.45, 2.15, 1.85 + FISHING_PIER_DECK_CENTER_Z)
			holder.add_child(lan_mi)

		# Walkable solid pier deck + smooth shore approach ramp collider!
		var sb := StaticBody3D.new()
		sb.name = "FishingPierDeckCollision"
		var deck_top: float = FISHING_PIER_DECK_Y
		var deck_h: float = FISHING_PIER_DECK_SIZE.y
		_add_box_collider(
			sb,
			Vector3(0.0, deck_top - deck_h * 0.5, FISHING_PIER_DECK_CENTER_Z),
			Vector3(FISHING_PIER_DECK_SIZE.x, deck_h, FISHING_PIER_DECK_SIZE.z)
		)
		var back_z: float = FISHING_PIER_DECK_CENTER_Z - FISHING_PIER_DECK_SIZE.z * 0.5
		var shore_probe_w: Vector3 = holder.global_transform * Vector3(0.0, 0.0, back_z - 1.45)
		var shore_local_y: float = clampf(TerrainMath.get_height(shore_probe_w.x, shore_probe_w.z) - pier_pos.y, -0.65, 1.15)
		_add_ramp_collider(sb, Vector3(0.0, shore_local_y, back_z - 1.45), Vector3(0.0, deck_top, back_z + 0.08), 3.10)
		holder.add_child(sb)

		var plgt := OmniLight3D.new()
		plgt.position = Vector3(1.06, 2.06, 2.33)
		plgt.light_color = Color(1.0, 0.68, 0.30)
		plgt.light_energy = 3.4 if GameConfig.time_of_day == "twilight" else 1.55
		plgt.omni_range = 16.0
		holder.add_child(plgt)

		var plbl := Label3D.new()
		plbl.name = "FishingPierLabel"
		plbl.text = "🎣 %s (3/3)" % sname
		plbl.position = Vector3(0.0, 3.25, FISHING_PIER_DECK_CENTER_Z)
		plbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		plbl.font_size = 36
		plbl.pixel_size = 0.0082
		plbl.outline_size = 10
		plbl.modulate = Color(0.68, 0.98, 1.0)
		plbl.outline_modulate = Color(0.06, 0.16, 0.22, 0.95)
		holder.add_child(plbl)

		# Animated rippling cyan-gold water ring + bobbing Ponyo Spirit Koi silhouette ahead of pier (NULL_MAT=0!)
		var ripple_root := Node3D.new()
		ripple_root.name = "FishingWaterRipple_%s" % sid
		ripple_root.position = water_pos
		fishing_root.add_child(ripple_root)

		var ripple_mat := StandardMaterial3D.new()
		ripple_mat.albedo_color = Color(0.32, 0.96, 1.0, 0.78)
		ripple_mat.emission_enabled = true
		ripple_mat.emission = Color(0.36, 0.92, 0.98)
		ripple_mat.emission_energy_multiplier = 1.95
		ripple_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ripple_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

		var gold_ripple_mat := StandardMaterial3D.new()
		gold_ripple_mat.albedo_color = Color(1.0, 0.88, 0.42, 0.72)
		gold_ripple_mat.emission_enabled = true
		gold_ripple_mat.emission = Color(1.0, 0.84, 0.36)
		gold_ripple_mat.emission_energy_multiplier = 1.80
		gold_ripple_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		gold_ripple_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

		var outer_m := TorusMesh.new()
		outer_m.inner_radius = 1.25
		outer_m.outer_radius = 1.44
		outer_m.rings = 26
		outer_m.ring_segments = 8
		outer_m.material = ripple_mat
		var outer_mi := MeshInstance3D.new()
		outer_mi.name = "FishingRippleOuter"
		outer_mi.mesh = outer_m
		outer_mi.material_override = ripple_mat
		outer_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ripple_root.add_child(outer_mi)

		var inner_m := TorusMesh.new()
		inner_m.inner_radius = 0.68
		inner_m.outer_radius = 0.82
		inner_m.rings = 22
		inner_m.ring_segments = 8
		inner_m.material = gold_ripple_mat
		var inner_mi := MeshInstance3D.new()
		inner_mi.name = "FishingRippleInner"
		inner_mi.mesh = inner_m
		inner_mi.material_override = gold_ripple_mat
		inner_mi.position = Vector3(0.0, 0.02, 0.0)
		inner_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ripple_root.add_child(inner_mi)

		var koi_pivot := Node3D.new()
		koi_pivot.name = "KoiSilhouette"
		koi_pivot.position = Vector3(0.68, -0.06, 0.0)
		ripple_root.add_child(koi_pivot)

		var loaded_koi: bool = false
		if koi_ps != null:
			var kinst := koi_ps.instantiate() as Node3D
			if kinst != null:
				kinst.scale = Vector3.ONE * 0.92
				koi_pivot.add_child(kinst)
				_ensure_mesh_materials(kinst, koi_fallback_mat)
				loaded_koi = true

		if not loaded_koi:
			var kbody_m := SphereMesh.new()
			kbody_m.radius = 0.24
			kbody_m.height = 0.82
			kbody_m.radial_segments = 12
			kbody_m.rings = 8
			kbody_m.material = koi_fallback_mat
			var kbody_mi := MeshInstance3D.new()
			kbody_mi.mesh = kbody_m
			kbody_mi.material_override = koi_fallback_mat
			kbody_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
			kbody_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			koi_pivot.add_child(kbody_mi)

		fishing_spots.append({
			"id": sid,
			"name": sname,
			"name_en": sname_en,
			"node": holder,
			"pos": stand_pos,
			"water_pos": water_pos,
			"charges": 3,
			"max_charges": 3,
			"respawn_timer": 0.0,
			"ripple_ring": ripple_root,
			"koi_node": koi_pivot,
			"ripple_mat": ripple_mat,
			"label": plbl,
		})


func refresh_fishing_spot_visual(spot_idx: int) -> void:
	if spot_idx < 0 or spot_idx >= fishing_spots.size():
		return
	var fs: Dictionary = fishing_spots[spot_idx]
	var ch: int = int(fs.get("charges", 0))
	var mch: int = int(fs.get("max_charges", 3))
	var is_ready: bool = (ch > 0) or (GameConfig.match_pace == "explore")
	var sname: String = String(fs.get("name", "ท่าตกปลา"))
	var lbl: Label3D = fs.get("label") as Label3D
	if is_instance_valid(lbl):
		if GameConfig.match_pace == "explore":
			lbl.text = "🎣 %s (3/3 ∞)" % sname
			lbl.modulate = Color(0.68, 0.98, 1.0)
		elif ch > 0:
			lbl.text = "🎣 %s (%d/%d)" % [sname, ch, mch]
			lbl.modulate = Color(0.68, 0.98, 1.0)
		else:
			var rem: int = int(ceil(float(fs.get("respawn_timer", 0.0))))
			lbl.text = "⏳ %s (รอปลา %d วิ)" % [sname, rem]
			lbl.modulate = Color(0.76, 0.80, 0.84)
	var rmat: StandardMaterial3D = fs.get("ripple_mat") as StandardMaterial3D
	if rmat != null:
		if is_ready:
			rmat.albedo_color = Color(0.32, 0.96, 1.0, 0.78)
			rmat.emission = Color(0.36, 0.92, 0.98)
		else:
			rmat.albedo_color = Color(0.55, 0.62, 0.66, 0.34)
			rmat.emission = Color(0.32, 0.38, 0.42)
	var koi_piv: Node3D = fs.get("koi_node") as Node3D
	if is_instance_valid(koi_piv):
		koi_piv.visible = is_ready
