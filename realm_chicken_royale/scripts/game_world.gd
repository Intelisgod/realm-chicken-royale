extends Node3D

const WorldLabelScaler := preload("res://scripts/world/world_label_scaler.gd")
const ZoneRouteGrid := preload("res://scripts/world/zone_route_grid.gd")
const MatchAssetKeeper := preload("res://scripts/world/match_asset_keeper.gd")

const BOT_NAMES := WorldStaticTables.BOT_NAMES
const CLASS_KEYS := ["warrior", "mage", "assassin", "hunter"]
const ENEMY_SQUAD_TINTS := WorldStaticTables.ENEMY_SQUAD_TINTS

var world_builder: WorldBuilder
var storm_zone: StormZone
var hud: Node = null
var forge_ui: Node = null

var world_boss: WorldBoss = null
var world_boss_2: WorldBoss = null
var world_boss_magma: WorldBoss = null
var world_boss_frost_wyrm: WorldBoss = null
var world_boss_sun_sphinx: WorldBoss = null
var dynamic_phase3_boss: WorldBoss = null
var events_director: WorldEventsDirector = null
var duel_controller: DuelMatchController = null
var contract_forge_service: ContractAndForgeService = null
var practice_sandbox_controller: PracticeSandboxController = null
var sanctuary_service: CampfireAndWaystoneService = CampfireAndWaystoneService.new()
var wind_event_service: WindMomentumAndEventService = WindMomentumAndEventService.new()
var pilgrimage_service: LandmarkPilgrimageService = LandmarkPilgrimageService.new()
var weapon_mastery_service: WeaponMasteryService = WeaponMasteryService.new()
var boss_chicken_service: BossAndChickenTacticsService = BossAndChickenTacticsService.new()
var biome_spirit_service: BiomeSpiritAndHarborService = BiomeSpiritAndHarborService.new()
var spirit_transit_service: SpiritTransitAndTidalService = SpiritTransitAndTidalService.new()
var alpine_moon_service: AlpineAndMoonSanctuaryService = AlpineAndMoonSanctuaryService.new()
var volcanic_oasis_service: VolcanicAndOasisMasteryService = VolcanicAndOasisMasteryService.new()
var celestial_sky_service: CelestialPantheonAndSkyService = CelestialPantheonAndSkyService.new()
var active_field_anvils: Array = []
var combatants: Dictionary = {} # entity_id -> Combatant
var pickups: Dictionary = {}    # pickup_id -> LootPickup
var active_pings: Array[Dictionary] = []
var supply_drops: Array[LootChest] = []
var realm_events: Array[RealmEventNode] = []
var active_campfires: Array = []
var active_chicken_eggs: Array = []
var _supply_drop_timer: float = 42.0
var _realm_event_timer: float = 38.0
var _realm_event_toggle: int = 0
var _next_realm_event_id: int = 1
var _next_pickup_id: int = 1
var local_player: PlayerController = null
var match_ended: bool = false
var duel_round: int = 1
var duel_wins_to_claim: int = 2
var duel_scores: Dictionary = {} # team_id -> round wins
var duel_round_history: Array[Dictionary] = [] # [{round, winner, duration, overdrive}]
var is_duel_overdrive: bool = false
var _duel_round_elapsed: float = 0.0
var _duel_reset_pending: bool = false
var duel_countdown_timer: float = 0.0
var _duel_countdown_last_sec: int = 0
var duel_round_loadout_label: String = "Rare"
var _spectator_ping_cds: Dictionary = {}
var spectator_pings_sent: int = 0
var kill_leader_id: int = -1
var _revive_beacon_node: Node3D = null
var _fountain_heal_accum: Dictionary = {} # entity_id -> float seconds
var _last_poi_id: String = ""
var _match_elapsed: float = 0.0
var match_timeline: MatchTimelineTracker = MatchTimelineTracker.new()
var practice_dps: PracticeDpsTracker = PracticeDpsTracker.new()
var nemesis_service: NemesisRivalService = NemesisRivalService.new()
var _hud_sync_accum: float = 0.0
var active_contract_idx: int = 0
var active_contract_progress: float = 0.0
var completed_contracts_count: int = 0
var active_contract_slots: Array[Dictionary] = [] # Round 80: 3 Parallel Slots (combat / world / mastery)!
var local_contract_xp_earned: int = 0
var local_starforged_crafted: int = 0
var local_elemental_combos: int = 0
var local_perfect_dodges: int = 0
var local_bounties_completed: int = 0
var _explore_progression_saved: bool = false
var vfx_pool: WorldVfxPool = null
var _spatial_trigger_accum: float = 0.0
var _spatial_trigger_ticks: int = 0
var victory_trophy_node: Node3D = null
var _trophy_halo_node: Node3D = null
var duel_crystal_node: Node3D = null
var _duel_crystal_active: bool = false
var _firefly_chime_cd: float = 0.0
var _waterwheel_chime_cd: float = 0.0
var _bakery_bell_cd: float = 0.0
var _bakery_pastry_cd: float = 0.0:
	set(v):
		_bakery_pastry_cd = v
		if v <= 0.0:
			_clear_landmark_cd("bakery")
var _bathhouse_blessing_cd: float = 0.0:
	set(v):
		_bathhouse_blessing_cd = v
		if v <= 0.0:
			_clear_landmark_cd("bathhouse")
var _onsen_heal_accum: Dictionary = {}
var _duo_potion_toss_cds: Dictionary = {} # team_id -> float seconds
var _duo_potion_toss_cd: float = 0.0:
	set(v):
		_duo_potion_toss_cd = maxf(0.0, v)
		if local_player != null:
			_duo_potion_toss_cds[local_player.team_id] = _duo_potion_toss_cd
var _visited_biome_ids: Dictionary = {}
var local_biomes_visited: int = 0
const EXPLORER_BIOME_IDS := ["meadows", "alpine_snow", "sunstone_autumn", "desert_oasis", "ancient_forest", "volcanic_caldera"]
const EXPLORER_BIOME_LABELS := WorldStaticTables.EXPLORER_BIOME_LABELS
const EXTRA_ROYAL_CONTRACTS := WorldStaticTables.EXTRA_ROYAL_CONTRACTS
var visited_biomes: Array[String] = []
var biome_explorer_tier_claimed: int = 0
var _biome_explorer_accum: float = 0.0
var _peer_biome_explorer_tiers: Dictionary = {}
var team_storm_forecast_phases: Dictionary = {} # team_id -> int (storm phase_idx unlocked)
var storm_forecasts_claimed: int = 0
var local_shrines_claimed: int = 0
var local_forges_crafted: int = 0
var local_duo_assists: int = 0
var last_match_progression: Dictionary = {}
var _catbus_cd: float = 0.0:
	set(v): _catbus_cd = _set_lm_cd(v, "catbus")
var _laputa_shrine_cd: float = 0.0:
	set(v): _laputa_shrine_cd = _set_lm_cd(v, "laputa")
var _wind_pavilion_cd: float = 0.0:
	set(v): _wind_pavilion_cd = _set_lm_cd(v, "wind_pavilion")
var _airship_dock_cd: float = 0.0:
	set(v): _airship_dock_cd = _set_lm_cd(v, "airship_dock")
var _herb_greenhouse_cd: float = 0.0:
	set(v): _herb_greenhouse_cd = _set_lm_cd(v, "herb_greenhouse")
var _train_station_cd: float = 0.0:
	set(v): _train_station_cd = _set_lm_cd(v, "train_station")
var _spirit_bridge_cd: float = 0.0:
	set(v): _spirit_bridge_cd = _set_lm_cd(v, "spirit_bridge")
var _express_dock_timer: float = 0.0
var _express_next_dock_cd: float = 28.0
var _express_ticket_claimed: bool = false
var _seaplane_cove_cd: float = 0.0:
	set(v): _seaplane_cove_cd = _set_lm_cd(v, "seaplane_cove")
var spirit_express_tickets_claimed: int = 0
var _boathouse_cd: float = 0.0:
	set(v): _boathouse_cd = _set_lm_cd(v, "boathouse")
var _tidal_drift_timer: float = 0.0
var _tidal_next_drift_cd: float = 34.0
var tidal_treasures_claimed: int = 0
var _antique_shop_cd: float = 0.0:
	set(v): _antique_shop_cd = _set_lm_cd(v, "antique_shop")
var _sunflower_mill_cd: float = 0.0:
	set(v): _sunflower_mill_cd = _set_lm_cd(v, "sunflower_mill")
var clockwork_scout_scans: int = 0
var sunflower_pollen_triggers: int = 0
var _moon_shrine_cd: float = 0.0:
	set(v): _moon_shrine_cd = _set_lm_cd(v, "moon_shrine")
var moon_shrine_blessings: int = 0
var _balloon_drop_cd: float = 26.0
var _moon_parcel_despawn_timer: float = 0.0
var moon_parcels_claimed: int = 0
var _duo_harmony_cd: float = 0.0
var duo_harmony_count: int = 0
const DUO_SYNERGY_MAX_DIST: float = 34.0
var duo_synergies_triggered: int = 0
var bot_boss_dodges_total: int = 0
var armor_breaks_total: int = 0
var duo_auto_rescues_total: int = 0
var bot_elemental_combos_total: int = 0
var _duo_tether_vfx_list: Array[Dictionary] = []
var _clocktower_chime_cd: float = 0.0
var _koriko_breeze_cd: float = 0.0
var forest_stag_defeated_by_local: bool = false
var magma_colossus_defeated_by_local: bool = false
var frost_wyrm_defeated_by_local: bool = false
var sun_sphinx_defeated_by_local: bool = false
# Round 53 + Round 61 + Round 78 Unified Single Ghibli Weather Controller (replaces duplicate active_weather_id!)
const DYNAMIC_WEATHER_CYCLE := ["clear", "golden_gust", "sakura_breeze", "mist_veil", "starlight_petals", "konpeito_starfall"]
const SANDBOX_TOD_CYCLE := ["morning", "sunset", "twilight"]
const SANDBOX_WEATHER_ORDER := ["sakura_breeze", "golden_updraft", "mist_veil", "starlight_shower"]
const DYNAMIC_WEATHER_META := WorldStaticTables.DYNAMIC_WEATHER_META
var current_weather_id: String = "clear"
var weather_timer: float = 75.0
var weather_name_thai: String = "แดดใสสายลมอุ่น"
var _dynamic_weather_idx: int = 0
var _dynamic_weather_vfx_accum: float = 0.0
var _dynamic_weather_comfort_accum: float = 0.0
var local_landmarks_visited: int = 0
var _visited_landmark_ids: Dictionary = {}
var _landmark_entity_cds: Dictionary = {}
var _marsh_house_cd: float = 0.0:
	set(v): _marsh_house_cd = _set_lm_cd(v, "marsh_house")
var _paper_obs_cd: float = 0.0:
	set(v): _paper_obs_cd = _set_lm_cd(v, "paper_obs")
var marsh_mist_triggers: int = 0
var paper_plane_launches: int = 0
var paper_plane_relays: int = 0
var _frost_shrine_cd: float = 0.0:
	set(v):
		_frost_shrine_cd = maxf(0.0, v)
		_regional_shrine_cds["frost_ward"] = _frost_shrine_cd
		if _frost_shrine_cd <= 0.0:
			_clear_landmark_cd("frost_shrine")
var frost_aegis_triggers: int = 0
var _oasis_shrine_cd: float = 0.0:
	set(v):
		_oasis_shrine_cd = maxf(0.0, v)
		_regional_shrine_cds["oasis_sunburst"] = _oasis_shrine_cd
		if _oasis_shrine_cd <= 0.0:
			_clear_landmark_cd("oasis_shrine")
var mirage_oasis_triggers: int = 0
var _caldera_shrine_cd: float = 0.0:
	set(v):
		_caldera_shrine_cd = maxf(0.0, v)
		_regional_shrine_cds["caldera_ember"] = _caldera_shrine_cd
		if _caldera_shrine_cd <= 0.0:
			_clear_landmark_cd("caldera_shrine")
var caldera_ember_triggers: int = 0

# Round 67 Pillar 1: Smart Auto-Pickup, Quick-Sweep Disenchant, Final Showdown & Victory Slow-Mo
const AUTO_PICKUP_RADIUS: float = 2.35
const AREA_DISENCHANT_MAX_ITEMS: int = 5
var _auto_pickup_accum: float = 0.0
var auto_pickups_collected: int = 0
var _pending_auto_pickup_ids: Dictionary = {}
var area_disenchants_completed: int = 0
var final_showdown_active: bool = false
var final_showdown_rival_name: String = ""
var final_showdown_rival_pos: Vector3 = Vector3.ZERO
var final_showdown_sonar_cd: float = 0.0
var final_showdown_sonar_reveal_timer: float = 0.0
var _victory_slowmo_timer: float = 0.0
# Round 68 Pillar 2: Spectator Cheer & Duo Forge Revive Telemetry
var spectator_cheers_total: int = 0
var duo_forge_revives_started: int = 0

# Wave 1 + Round 53: Consolidated 5 Regional Elemental Shrines (1 per biome, [E] 1.5s channel, Global 60s CD, 1-slot Utility Island Blessing, <=65m Duo Link)
const REGIONAL_SHRINE_GLOBAL_CD: float = 60.0
const REGIONAL_SHRINE_CHANNEL_TIME: float = 1.5
const REGIONAL_SHRINE_BLESSING_DUR: float = 22.0
const REGIONAL_SHRINE_DUO_BLESSING_DUR: float = 14.0
const REGIONAL_SHRINE_DUO_RADIUS: float = 65.0
const REGIONAL_SHRINE_CANCEL_MOVE_DIST: float = 5.5

const REGIONAL_SHRINE_SPECS := WorldStaticTables.REGIONAL_SHRINE_SPECS

var _regional_shrine_cds: Dictionary = {
	"meadow_renewal": 0.0,
	"frost_ward": 0.0,
	"autumn_gale": 0.0,
	"oasis_sunburst": 0.0,
	"caldera_ember": 0.0
}
var _active_shrine_channels: Dictionary = {} # actor_id -> {shrine_id, node, start_pos, last_hp, last_armor, last_fire_cd, last_combat_cd}
var _peer_contracts: Dictionary = {} # actor_id -> {idx, progress, completed}
var _biome_amb_accum: float = 0.35
var _last_biome_amb_id: String = ""
var _last_indoor_audio_muffle: bool = false
const FORGE_THREAT_RADIUS: float = 36.0
const FORGE_THREAT_ALERT_COOLDOWN: float = 8.0
var _forge_threat_cd: float = 0.0
var _forge_threat_status: Dictionary = {"under_threat": false, "forge_name": "", "nearest_enemy_dist": 999.0}
const TACTICAL_PING_SPECS := WorldStaticTables.TACTICAL_PING_SPECS
# Wave 3 + Round 53: Watchtower Updraft (5s CD), Volcanic Thermal Geyser (4.5s CD) & Rideable Viaduct Spirit Express tracking
var _watchtower_updraft_cds: Dictionary = {} # entity_id -> float seconds
var watchtower_updraft_launches: int = 0
var _volcanic_geyser_cds: Dictionary = {} # entity_id -> float seconds
var volcanic_geyser_launches: int = 0
# Round 54: Laputa Sky-Lift Towers (5s CD), Perimeter Sky Dive Rings, Tactical Barrels & Cozy Training Arena DPS Meter!
var _sky_lift_cds: Dictionary = {} # entity_id -> float seconds
var sky_lift_launches: int = 0
var _laputa_dive_ring_cds: Dictionary = {} # entity_id -> float seconds
var laputa_dive_boosts: int = 0
var tactical_barrels_detonated: int = 0
var training_dps_history: Array[Dictionary] = [] # [{time, dmg, is_headshot, is_melee}]
var _training_last_hit: Dictionary = {"dmg": 0.0, "is_headshot": false, "is_melee": false}
const TRAINING_DPS_WINDOW_SEC: float = 5.0
# Round 55: Patrolling Sky Airship Parachute Crates, Hot-Zone Golden Forge, Interactive Guild Bounty Contracts & Brass Wind-Ring Launchers!
const AIRSHIP_CRATE_NORMAL_FALL_SPEED: float = 4.8
const AIRSHIP_CRATE_FAST_FALL_SPEED: float = 18.0
const AIRSHIP_DROP_INTERVAL_STANDARD: float = 65.0
const AIRSHIP_DROP_INTERVAL_BLITZ: float = 30.0
const HOT_ZONE_RADIUS: float = 42.0
const HOT_ZONE_SHARD_BONUS_MULT: float = 1.35
const BOUNTY_CONTRACT_DURATION: float = 60.0
const BOUNTY_CONTRACT_COOLDOWN: float = 75.0
const BOUNTY_KILL_REWARD_SHARDS: int = 120
const BOUNTY_KILL_REWARD_OVERCHARGE: float = 25.0
const BOUNTY_SURVIVE_REWARD_SHARDS: int = 75
var airship_crates: Array = []
var _airship_drop_timer: float = 65.0
var _next_airship_crate_id: int = 1
var airship_crates_opened: int = 0
var airship_parachutes_shot: int = 0
var hot_zone_poi_idx: int = 0
var active_bounties: Dictionary = {} # hunter_id -> {target_id, time_left, target_name}
var _bounty_accept_cds: Dictionary = {} # hunter_id -> float seconds
var bounties_accepted: int = 0
var bounties_completed: int = 0
var bounties_survived: int = 0
var _gale_ring_cds: Dictionary = {} # entity_id -> float seconds
var gale_ring_launches: int = 0
var _balcony_leap_cds: Dictionary = {} # entity_id -> float seconds
var balcony_leaps_triggered: int = 0
var upper_floor_bonus_pickups_spawned: int = 0
# Round 57: Sky-Cable Ziplines, Unlockable Ancient Spirit Vaults & Golden Vault Keys!
var vault_key_pickups: Array = []
var vault_keys_collected: int = 0
var spirit_vaults_unlocked: int = 0
var zipline_rides_started: int = 0
var upper_floor_pickups_spawned: int = 0
# Round 59: Interactive Ghibli Fishing Piers, Scurrying Soot-Sprite Gold Carrier & 2 New Tactical Runes!
const SOOT_GOBLIN_SPAWN_INTERVAL_STANDARD: float = 75.0
const SOOT_GOBLIN_SPAWN_INTERVAL_BLITZ: float = 35.0
const SOOT_GOBLIN_LIFETIME: float = 50.0
const SOOT_GOBLIN_BASE_SPEED: float = 8.8
const SOOT_GOBLIN_PANIC_SPEED: float = 11.5
const SOOT_GOBLIN_HIT_RADIUS: float = 1.25
const SPIRIT_LANTERN_WARD_RADIUS: float = 6.5
const SPIRIT_LANTERN_WARD_DURATION: float = 5.0
const SPIRIT_LANTERN_WARD_HPS: float = 90.0
const GALE_WIND_SURGE_RADIUS: float = 6.5

var soot_goblin_node: Node3D = null
var soot_goblin_active: bool = false
var soot_goblin_hp: float = 0.0
var soot_goblin_max_hp: float = 850.0
var soot_goblin_time_left: float = 0.0
var soot_goblin_eliminated_count: int = 0
var _soot_goblin_spawn_timer: float = 75.0
var _soot_goblin_waypoint: Vector3 = Vector3.ZERO
var _soot_goblin_panic_timer: float = 0.0
var _soot_goblin_hop_vel: float = 0.0
var _soot_goblin_hop_y: float = 0.0
var _soot_goblin_coin_accum: float = 0.0
var _soot_goblin_giggle_cd: float = 6.5
var _soot_goblin_sync_accum: float = 0.0
var _soot_goblin_label: Label3D = null
var zone_route_grid: Node = null  # walking map for bots, host only
var _match_assets := MatchAssetKeeper.new()
var _soot_goblin_visual: Node3D = null
var _soot_goblin_aura: Node3D = null
var _soot_goblin_net_pos: Vector3 = Vector3.ZERO
var _soot_goblin_net_yaw: float = 0.0
var _soot_goblin_has_net: bool = false
var active_spirit_lanterns: Array[Dictionary] = []
var total_fishing_catches: int = 0
# Round 61: Dynamic Konpeito Starfall Meteor Shower Event & 3 Interactive Oasis Sun-Sail Launch Pads!
const STARFALL_INTERVAL_STANDARD: float = 82.0
const STARFALL_INTERVAL_BLITZ: float = 38.0
const STARFALL_CRYSTALS_PER_WAVE: int = 4
const STARFALL_HARVEST_RADIUS: float = 4.2
const STARFALL_CRYSTAL_TTL: float = 75.0
var starfall_crystals: Array = []
var starfall_crystals_harvested: int = 0
var _starfall_spawn_timer: float = 82.0
var _next_starfall_crystal_id: int = 1
var _sun_sail_cds: Dictionary = {} # entity_id -> float seconds (4.5s personal CD)
var sun_sail_launches: int = 0
# Round 63: 3 Interactive Spirit Night-Market Ramen/Dango Stalls, 3 Sky Lantern Altars & Killstreak Bounty Champion!
const NIGHT_MARKET_COST_SHARDS: int = 25
const NIGHT_MARKET_STALL_CD: float = 45.0
const NIGHT_MARKET_RADIUS: float = 4.6
const SKY_LANTERN_ALTAR_CD: float = 60.0
const SKY_LANTERN_REVEAL_RADIUS: float = 85.0
const SKY_LANTERN_REVEAL_DURATION: float = 8.0
const SKY_LANTERN_ALTAR_RADIUS: float = 4.8
const SKY_LANTERN_FLOCK_COUNT: int = 7
const SKY_LANTERN_RISE_HEIGHT: float = 35.0
const SKY_LANTERN_RISE_DURATION: float = 9.0
var _night_market_cds: Dictionary = {} # "<entity_id>:<stall_id>" -> float seconds
var night_market_dishes_bought: int = 0
var _sky_lantern_cds: Dictionary = {} # "<altar_id>" -> float seconds
var sky_lanterns_released: int = 0
var sky_lantern_revealed_enemies: Dictionary = {} # entity_id -> float seconds left
var _rising_sky_lanterns: Array[Dictionary] = []
# Round 64: 3 Aerial Sky-Glider Wind-Ring Courses (12 Rings) & 3 Enchanted Ghibli Wishing Wells (4-Tier Omikuji)!
const SKY_RING_TRIGGER_RADIUS: float = 4.2
const SKY_RING_PER_CD: float = 8.0
const SKY_RING_COMBO_WINDOW: float = 9.0
const SKY_RING_BOOST_FWD: float = 10.5
const SKY_RING_BOOST_UP: float = 6.5
const WISHING_WELL_COST_SHARDS: int = 45
const WISHING_WELL_CD: float = 50.0
const WISHING_WELL_RADIUS: float = 4.6
var _sky_ring_cds: Dictionary = {} # "<entity_id>:<ring_id>" -> float seconds
var sky_rings_flown: int = 0
var sky_courses_completed: int = 0
var _wishing_well_cds: Dictionary = {} # "<entity_id>:<well_id>" -> float seconds
var wishing_well_wishes: int = 0


func _clear_landmark_cd(lkey: String) -> void:
	var prefix := lkey + ":"
	for k in _landmark_entity_cds.keys():
		if String(k).begins_with(prefix):
			_landmark_entity_cds.erase(k)


func _is_landmark_on_cd(lkey: String, actor: Combatant) -> bool:
	if not is_instance_valid(actor):
		return true
	return float(_landmark_entity_cds.get("%s:%d" % [lkey, actor.entity_id], 0.0)) > 0.0


func _set_landmark_cd(lkey: String, actor: Combatant, sec: float) -> void:
	if not is_instance_valid(actor):
		return
	_landmark_entity_cds["%s:%d" % [lkey, actor.entity_id]] = maxf(0.0, sec)


func _mark_landmark_visited(lid: String, title_en: String = "", title_th: String = "", notify: bool = false) -> void:
	if not _visited_landmark_ids.has(lid):
		_visited_landmark_ids[lid] = true
		local_landmarks_visited += 1
		var is_en: bool = (GameConfig.ui_language == "en")
		if is_instance_valid(local_player) and pilgrimage_service != null:
			var pres: Dictionary = pilgrimage_service.record_landmark_visit(local_player.entity_id, lid)
			pilgrimage_service.apply_pilgrimage_rewards(local_player, pres, GameConfig.match_pace, is_en, hud, match_timeline, _match_elapsed)
		if notify and hud != null and not title_en.is_empty():
			AudioManager.play_sfx("zone_discover", -6.0)
			if hud.has_method("show_zone_banner"):
				var sub: String = pilgrimage_service.format_banner_subtitle(title_th, _visited_landmark_ids.size(), is_en)
				hud.call("show_zone_banner", title_en, sub)
	elif not notify:
		local_landmarks_visited += 1


func _ready() -> void:
	if GameConfig.match_mode == "duel_1v1" and GameConfig.match_pace == "explore":
		GameConfig.match_pace = "standard"
	var is_std := (GameConfig.match_pace == "standard")
	var is_explore := (GameConfig.match_pace == "explore")
	_supply_drop_timer = 75.0 if (is_std or is_explore) else 22.0
	_airship_drop_timer = AIRSHIP_DROP_INTERVAL_STANDARD if (is_std or is_explore) else AIRSHIP_DROP_INTERVAL_BLITZ
	_soot_goblin_spawn_timer = SOOT_GOBLIN_SPAWN_INTERVAL_STANDARD if (is_std or is_explore) else SOOT_GOBLIN_SPAWN_INTERVAL_BLITZ
	_starfall_spawn_timer = STARFALL_INTERVAL_STANDARD if (is_std or is_explore) else STARFALL_INTERVAL_BLITZ
	_realm_event_timer = 95.0 if (is_std or is_explore) else 26.0
	_express_next_dock_cd = 48.0 if (is_std or is_explore) else 18.0
	_tidal_next_drift_cd = 62.0 if (is_std or is_explore) else 20.0
	_balloon_drop_cd = 52.0 if (is_std or is_explore) else 18.0
	weather_timer = 75.0 if (is_std or is_explore) else 35.0
	current_weather_id = "clear"
	add_child(WorldLabelScaler.new())
	_match_assets.begin()
	_ensure_vfx_pool()
	_init_parallel_contract_slots()
	weather_name_thai = String(DYNAMIC_WEATHER_META["clear"]["thai"])
	_setup_world()
	_setup_ui()
	_spawn_all_combatants()
	_match_assets.finish()
	if is_instance_valid(local_player):
		var start_bid := TerrainMath.get_biome_id(local_player.global_position.x, local_player.global_position.z)
		if not start_bid.is_empty():
			_visited_biome_ids[start_bid] = true
			local_biomes_visited = _visited_biome_ids.size()
	if GameConfig.sky_drop_entry_enabled and GameConfig.match_mode != "duel_1v1" and not GameConfig.is_silent_automated_run() and DisplayServer.get_name() != "headless":
		if is_instance_valid(local_player):
			trigger_sky_drop_entry(local_player, GameConfig.preferred_drop_zone)
	AudioManager.start_world_ambient()
	AudioManager.play_bgm("bgm_ghibli_battle" if GameConfig.match_mode == "duel_1v1" else "bgm_ghibli_meadow", 1.1, -12.5)
	AudioManager.play_sfx("match_start", -4.5)
	if RealmModifierService.is_custom(GameConfig.active_realm_modifier):
		AudioManager.play_sfx("modifier_match_activate", -3.0)
		var mod_w: String = RealmModifierService.get_rule_string(GameConfig.active_realm_modifier, "force_weather", "")
		if not mod_w.is_empty() and has_method("_apply_dynamic_weather_local"):
			call("_apply_dynamic_weather_local", mod_w)
		if hud != null:
			var is_en_m := (GameConfig.ui_language == "en")
			hud.push_kill_feed("%s %s — %s" % [GameConfig.tr_keyed("✨ REALM MODIFIER:", "✨ กฎพิเศษประจำแมตช์:"), RealmModifierService.get_localized_name(GameConfig.active_realm_modifier, is_en_m), RealmModifierService.get_localized_desc(GameConfig.active_realm_modifier, is_en_m)], RealmModifierService.get_accent_color(GameConfig.active_realm_modifier))
	if GameConfig.match_mode == "duel_1v1" and (not NetworkManager.is_networked or multiplayer.is_server()):
		if not _duel().begin_duel_scene_ready_barrier():
			start_duel_round_countdown_authority(3.0)
	elif hud != null and GameConfig.match_pace != "explore":
		var hz_poi := get_hot_zone_poi()
		if not hz_poi.is_empty():
			var hz_msg: String = ("🔥 HOT ZONE GOLDEN FORGE: %s — Chests +35%% Shards • Forge +20%% Faster!" % String(hz_poi.get("name", ""))) if GameConfig.ui_language == "en" else ("🔥 HOT ZONE GOLDEN FORGE: %s (%s) — หีบ +35%% Shards • หลอมไว +20%%!" % [String(hz_poi.get("name", "")), String(hz_poi.get("thai", ""))])
			hud.push_kill_feed(hz_msg, Color(1.0, 0.88, 0.30))
	if NetworkManager.is_networked:
		if not NetworkManager.server_disconnected.is_connected(_on_server_disconnected):
			NetworkManager.server_disconnected.connect(_on_server_disconnected)
		if not NetworkManager.game_starting.is_connected(_on_network_game_starting):
			NetworkManager.game_starting.connect(_on_network_game_starting)
		if not NetworkManager.returned_to_lobby.is_connected(_on_network_returned_to_lobby):
			NetworkManager.returned_to_lobby.connect(_on_network_returned_to_lobby)
		if multiplayer != null and not multiplayer.peer_disconnected.is_connected(_on_peer_disconnected):
			multiplayer.peer_disconnected.connect(_on_peer_disconnected)
		if NetworkManager.is_networked and multiplayer.has_multiplayer_peer() and not multiplayer.is_server():
			NetworkManager.notify_local_scene_ready()


func _exit_tree() -> void:
	if NetworkManager != null:
		if NetworkManager.server_disconnected.is_connected(_on_server_disconnected):
			NetworkManager.server_disconnected.disconnect(_on_server_disconnected)
		if NetworkManager.game_starting.is_connected(_on_network_game_starting):
			NetworkManager.game_starting.disconnect(_on_network_game_starting)
		if NetworkManager.returned_to_lobby.is_connected(_on_network_returned_to_lobby):
			NetworkManager.returned_to_lobby.disconnect(_on_network_returned_to_lobby)
	if multiplayer != null and multiplayer.peer_disconnected.is_connected(_on_peer_disconnected):
		multiplayer.peer_disconnected.disconnect(_on_peer_disconnected)
	_victory_slowmo_timer = 0.0
	Engine.time_scale = 1.0
	AudioManager.stop_world_ambient()
	if AudioManager.has_method("set_biome_ambience"):
		AudioManager.call("set_biome_ambience", "")
	_last_indoor_audio_muffle = false
	if AudioManager.has_method("set_indoor_audio_muffle"):
		AudioManager.call("set_indoor_audio_muffle", false)
	if GameConfig != null and GameConfig.has_method("clear_runtime_material_cache"):
		GameConfig.clear_runtime_material_cache()


func _setup_world() -> void:
	world_builder = WorldBuilder.new()
	world_builder.name = "WorldBuilder"
	add_child(world_builder)
	world_builder.build_world(GameConfig.world_seed, LootChest, ForgeStation, JumpPad, ArcaneShrine)

	for forge in world_builder.forges:
		forge.craft_completed.connect(_on_forge_craft_completed)
	init_hot_zone_for_seed(GameConfig.world_seed)
	for mb in world_builder.mana_barrels:
		if is_instance_valid(mb) and mb is ManaBarrel:
			(mb as ManaBarrel).detonated.connect(_on_mana_barrel_detonated)
	if "tactical_props" in world_builder:
		for tp_raw in world_builder.tactical_props:
			if is_instance_valid(tp_raw) and tp_raw is TacticalProp:
				var tp := tp_raw as TacticalProp
				tp.world_ref = self
				if tp.prop_kind != "training_dummy" and not tp.detonated.is_connected(on_tactical_barrel_detonated):
					tp.detonated.connect(on_tactical_barrel_detonated)

	if world_builder._terrain_height_grid.size() == 321 * 321 and (not NetworkManager.is_networked or multiplayer.is_server()):
		zone_route_grid = ZoneRouteGrid.new()
		zone_route_grid.name = "ZoneRouteGrid"
		add_child(zone_route_grid)
		zone_route_grid.setup(world_builder._terrain_height_grid, world_builder.get_node_or_null("TerrainCollision") as CollisionObject3D)

	storm_zone = StormZone.new()
	storm_zone.name = "StormZone"
	add_child(storm_zone)
	storm_zone.phase_shrinking_started.connect(_on_storm_shrinking_started)
	storm_zone.phase_warning_10s.connect(_on_storm_warning_10s)
	storm_zone.init_storm(GameConfig.world_seed, GameConfig.match_mode == "duel_1v1")

	# Round 79: Single Phase-Driven Event Director (replaces 8 overlapping BR timers!)
	events_director = WorldEventsDirector.new()
	events_director.name = "WorldEventsDirector"
	add_child(events_director)
	events_director.bind_world(self)

	# Round 57: Guaranteed Golden Vault Key pickup atop Laputa Floating Sky Citadel at match start!
	vault_key_pickups.clear()
	_spawn_vault_key_pickup_local(WorldBuilder.LAPUTA_CITADEL_POS + Vector3(0.0, 0.0, 6.2))

	# Guaranteed 2nd-Floor / Balcony Tactical Floor Pickups across ALL 15 Enterable Buildings!
	_spawn_upper_floor_tactical_pickups()


const UPPER_CHEST_EPIC_ODDS: float = 0.40
const UPPER_CHEST_MYTHIC_ODDS: float = 0.08
const UPPER_CHEST_INSTANT_SHARDS: int = 15
const BALCONY_LEAP_INTERACT_RADIUS: float = 1.85
var _balcony_ring_hum_active: bool = false


func _spawn_upper_floor_tactical_pickups() -> void:
	upper_floor_pickups_spawned = 0
	upper_floor_bonus_pickups_spawned = 0
	if world_builder == null or not ("upper_floor_pickup_spots" in world_builder):
		return
	var spots: Array[Dictionary] = world_builder.upper_floor_pickup_spots
	var rune_keys: Array = GameConfig.RUNES.keys()
	var primary_idx: int = 0
	var bonus_idx: int = 0
	for idx in range(spots.size()):
		var spot: Dictionary = spots[idx]
		var spos: Vector3 = spot.get("pos", Vector3.ZERO) as Vector3
		var is_bonus: bool = bool(spot.get("is_bonus", false))
		var slot: int = primary_idx % 3
		var grp: int = int(floorf(float(primary_idx) / 3.0))
		var cls_id: String = String(CLASS_KEYS[posmod(grp + GameConfig.world_seed, CLASS_KEYS.size())])
		var kind: String = "weapon"
		var rarity: int = 1
		var amount: int = 1
		if is_bonus:
			# Round 75 2F Bonus Interior Pickup (Epic Rune or +25 Shards Pouch inside the 2nd-floor Overwatch Hall)
			if bonus_idx % 2 == 0 and not rune_keys.is_empty():
				kind = "rune"
				cls_id = String(rune_keys[posmod(bonus_idx + GameConfig.world_seed, rune_keys.size())])
				rarity = 2
				amount = 1
			else:
				kind = "shards"
				rarity = 1
				amount = 25
			bonus_idx += 1
		else:
			if slot == 0:
				kind = "weapon"
				rarity = 2 if posmod(grp + GameConfig.world_seed, 5) < 2 else 1 # Round 75: Rare guaranteed / 40% Epic!
				amount = 0
			elif slot == 1:
				kind = "potion_armor"
				rarity = 1
				amount = 1
			else:
				kind = "potion_hp"
				rarity = 1
				amount = 1
			primary_idx += 1
		var pid: int = _next_pickup_id
		_next_pickup_id += 1
		_spawn_pickup_local(pid, spos, kind, cls_id, rarity, amount)
		var spawned_pk: LootPickup = pickups.get(pid) as LootPickup
		if is_instance_valid(spawned_pk):
			spawned_pk.set_meta("floor", int(spot.get("floor", 2)))
			if is_bonus:
				spawned_pk.set_meta("upper_floor_bonus_pickup", true)
			else:
				spawned_pk.set_meta("upper_floor_pickup", true)
			spawned_pk.set_meta("building_kind", String(spot.get("kind", "")))
		if is_bonus:
			upper_floor_bonus_pickups_spawned += 1
		else:
			upper_floor_pickups_spawned += 1


func _setup_ui() -> void:
	var ui_layer := CanvasLayer.new()
	ui_layer.name = "UILayer"
	ui_layer.layer = 2
	add_child(ui_layer)

	var hud_script: Script = load("res://scripts/ui/game_hud.gd")
	hud = Control.new()
	hud.set_script(hud_script)
	hud.name = "GameHUD"
	ui_layer.add_child(hud)

	var fui_script: Script = load("res://scripts/ui/forge_ui.gd")
	forge_ui = Control.new()
	forge_ui.set_script(fui_script)
	forge_ui.name = "ForgeUI"
	ui_layer.add_child(forge_ui)
	forge_ui.craft_requested.connect(_on_ui_craft_requested)
	forge_ui.closed.connect(_on_forge_ui_closed)

	hud.return_to_menu_requested.connect(_return_to_main_menu)
	hud.play_again_requested.connect(_restart_match)
	hud.resume_requested.connect(_on_pause_closed)


func _is_safe_drop_ground(x: float, z: float, require_clear: bool) -> bool:
	var max_r := GameConfig.ISLAND_LAND_RADIUS - (12.0 if require_clear else 8.0)
	if Vector2(x, z).length() > max_r:
		return false
	var y := TerrainMath.get_height(x, z)
	if y < GameConfig.WATER_LEVEL + 1.2:
		return false
	if require_clear:
		if TerrainMath.get_river_weight(x, z) >= 0.25:
			return false
		if world_builder != null and world_builder.has_method("is_in_enterable_clearing"):
			if bool(world_builder.call("is_in_enterable_clearing", x, z, 2.5)):
				return false
	return true


func _find_safe_dry_ground_near(pos2: Vector2, prefer_clear: bool = true) -> Vector3:
	var pass_flags: Array[bool] = [true, false]
	if not prefer_clear:
		pass_flags = [false]
	for req_clear in pass_flags:
		if _is_safe_drop_ground(pos2.x, pos2.y, req_clear):
			return Vector3(pos2.x, TerrainMath.get_height(pos2.x, pos2.y) + 0.6, pos2.y)
		for ring_r in [4.0, 8.0, 14.0, 22.0, 32.0, 44.0, 60.0]:
			for ang_i in range(16):
				var ang := (float(ang_i) / 16.0) * TAU
				var tx := pos2.x + cos(ang) * float(ring_r)
				var tz := pos2.y + sin(ang) * float(ring_r)
				if _is_safe_drop_ground(tx, tz, req_clear):
					return Vector3(tx, TerrainMath.get_height(tx, tz) + 0.6, tz)
	var fb_y := maxf(TerrainMath.get_height(0.0, 22.0), GameConfig.WATER_LEVEL + 1.2)
	return Vector3(0.0, fb_y + 0.6, 22.0)


func resolve_drop_zone_spawn(zone_id: String) -> Vector3:
	var clean_zone := zone_id.strip_edges().to_lower()
	if clean_zone.is_empty():
		clean_zone = GameConfig.preferred_drop_zone.strip_edges().to_lower()
	if clean_zone == "random" or GameConfig.match_mode == "duel_1v1":
		if world_builder != null and not world_builder.spawn_points.is_empty():
			return world_builder.spawn_points[0]
		return _find_safe_dry_ground_near(Vector2(0.0, 22.0), true)
	var preset: Dictionary = GameConfig.get_drop_zone_preset(clean_zone)
	if String(preset.get("id", "random")) == "random":
		if world_builder != null and not world_builder.spawn_points.is_empty():
			return world_builder.spawn_points[0]
		return _find_safe_dry_ground_near(Vector2(0.0, 22.0), true)
	var target2: Vector2 = preset.get("pos2", Vector2.ZERO) as Vector2
	return _find_safe_dry_ground_near(target2, true)


func get_team_sky_drop_zone(actor: Combatant, preferred_zone: String = "") -> String:
	var eff := preferred_zone.strip_edges().to_lower()
	if eff.is_empty():
		eff = GameConfig.preferred_drop_zone.strip_edges().to_lower()
	# Round 82: In 2v2 LAN, Team 2 gets an opposite-side drop zone so they never warp onto Team 1!
	if is_instance_valid(actor) and GameConfig.match_mode == "duo_coop" and actor.team_id >= 2 and eff != "random":
		match eff:
			"crown", "alpine":
				return "oasis"
			"sunstone":
				return "highland"
			"highland", "spirit_forest":
				return "sunstone"
			"oasis":
				return "alpine"
			"caldera":
				return "highland"
			_:
				return "oasis"
	return eff


func trigger_sky_drop_entry(actor: Combatant, zone_id: String = "", lateral_offset: Vector3 = Vector3.ZERO, override_ground: Vector3 = Vector3.INF) -> bool:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED or GameConfig.match_mode == "duel_1v1":
		return false
	var eff_zone := get_team_sky_drop_zone(actor, zone_id)
	var preset: Dictionary = GameConfig.get_drop_zone_preset(eff_zone)
	var resolved_id := String(preset.get("id", "random"))
	var zone_title := String(preset.get("title", "เกาะอาณาจักร Ghibli"))
	var target_ground: Vector3
	if override_ground.is_finite():
		target_ground = override_ground
	elif resolved_id != "random":
		target_ground = resolve_drop_zone_spawn(resolved_id)
	else:
		var gx := actor.global_position.x
		var gz := actor.global_position.z
		var gy := maxf(TerrainMath.get_height(gx, gz), GameConfig.WATER_LEVEL + 1.2)
		target_ground = Vector3(gx, gy, gz)
	target_ground.x += lateral_offset.x
	target_ground.z += lateral_offset.z
	var ground_y := maxf(TerrainMath.get_height(target_ground.x, target_ground.z), GameConfig.WATER_LEVEL + 1.2)
	var ground_pos := Vector3(target_ground.x, ground_y, target_ground.z)

	if actor.life_state != Combatant.LifeState.HUMAN:
		actor.life_state = Combatant.LifeState.HUMAN
	actor.cancel_active_channels()
	actor.global_position = Vector3(ground_pos.x, ground_y + 42.0, ground_pos.z)
	actor.velocity = Vector3(0.0, -1.0, 0.0)
	actor._soar_timer = 0.0
	actor._glider_deploy_cd = 0.0
	actor._glider_updraft_grace = 0.65
	if not actor.try_toggle_glider(true):
		actor._apply_glider_state_local(true)
		if NetworkManager.is_networked and multiplayer.is_server():
			actor._rpc_sync_glider_state.rpc(true)
	if actor == local_player or lateral_offset == Vector3.ZERO:
		if world_builder != null and world_builder.has_method("spawn_drop_zone_landing_ring"):
			world_builder.call("spawn_drop_zone_landing_ring", ground_pos)
		AudioManager.play_sfx("sky_drop_deploy", -2.5)
		if hud != null and hud.has_method("show_sky_drop_banner"):
			hud.call("show_sky_drop_banner", zone_title)
	# Round 77: Bring DuoPartner_99 into unified Sky-Drop right beside local_player!
	if actor == local_player and lateral_offset == Vector3.ZERO and combatants.has(99):
		var pbot: Combatant = combatants[99] as Combatant
		if is_instance_valid(pbot) and pbot != actor and pbot.life_state != Combatant.LifeState.ELIMINATED:
			trigger_sky_drop_entry(pbot, eff_zone, Vector3(4.2, 0.0, 2.4), ground_pos)
	return true


func _spawn_all_combatants() -> void:
	var players_dict := NetworkManager.players
	if players_dict.is_empty():
		players_dict = {
			1: {
				"name": GameConfig.player_name,
				"class_id": GameConfig.selected_class,
				"gender": GameConfig.selected_gender,
				"outfit_id": GameConfig.selected_outfit,
				"skin_id": GameConfig.selected_skin,
				"hero_hair_id": GameConfig.selected_hero_hair,
				"hero_hair_color_id": GameConfig.selected_hero_hair_color,
				"hero_skin_tone_id": GameConfig.selected_hero_skin_tone,
				"team_id": 1
			}
		}

	var peer_ids := players_dict.keys()
	peer_ids.sort()
	var my_peer_id := multiplayer.get_unique_id() if NetworkManager.is_networked else 1
	var sp_points := world_builder.spawn_points
	var duo_team_slot_counts: Dictionary = {}

	for idx in range(peer_ids.size()):
		var pid: int = peer_ids[idx]
		var pinfo: Dictionary = players_dict[pid]
		var is_local := (pid == my_peer_id)

		var spawn_pos: Vector3
		if GameConfig.match_mode == "duel_1v1":
			var side := -1.0 if idx == 0 else 1.0
			var sx := side * 34.0
			var sz := side * 12.0
			spawn_pos = Vector3(sx, TerrainMath.get_height(sx, sz) + 0.6, sz)
		elif GameConfig.match_mode == "duo_coop":
			# Round 77: Order duo_coop team spawn BEFORE preferred_drop_zone so teammates NEVER split-spawn!
			var p_team: int = int(pinfo.get("team_id", 1))
			var base_sp: Vector3
			if p_team == 1 and GameConfig.preferred_drop_zone != "random":
				base_sp = resolve_drop_zone_spawn(GameConfig.preferred_drop_zone)
			else:
				base_sp = sp_points[maxi(0, p_team - 1) % sp_points.size()]
			var team_slot: int = int(duo_team_slot_counts.get(p_team, 0))
			duo_team_slot_counts[p_team] = team_slot + 1
			var dx: float = float(team_slot) * 3.8
			var dz: float = float(team_slot % 2) * 2.2
			spawn_pos = _find_safe_dry_ground_near(Vector2(base_sp.x + dx, base_sp.z + dz), false)
			if spawn_pos.distance_to(base_sp) > 12.0:
				spawn_pos = Vector3(base_sp.x + dx, TerrainMath.get_height(base_sp.x + dx, base_sp.z + dz) + 0.6, base_sp.z + dz)
		elif is_local and GameConfig.preferred_drop_zone != "random":
			spawn_pos = resolve_drop_zone_spawn(GameConfig.preferred_drop_zone)
		else:
			spawn_pos = sp_points[idx % sp_points.size()]

		var c: Combatant
		if is_local:
			c = PlayerController.new()
			local_player = c as PlayerController
		else:
			c = Combatant.new()

		c.name = "Player_%d" % pid
		c.entity_id = pid
		c.display_name = String(pinfo.get("name", "Hero"))
		c.class_id = String(pinfo.get("class_id", "warrior"))
		c.gender = String(pinfo.get("gender", GameConfig.selected_gender))
		c.outfit_id = String(pinfo.get("outfit_id", GameConfig.selected_outfit))
		c.skin_id = String(pinfo.get("skin_id", GameConfig.selected_skin))
		c.back_acc_id = String(pinfo.get("back_acc_id", GameConfig.selected_back_acc))
		c.headgear_id = String(pinfo.get("headgear_id", GameConfig.selected_headgear))
		c.hero_hair_id = String(pinfo.get("hero_hair_id", GameConfig.selected_hero_hair))
		c.hero_hair_color_id = String(pinfo.get("hero_hair_color_id", GameConfig.selected_hero_hair_color))
		c.hero_skin_tone_id = String(pinfo.get("hero_skin_tone_id", GameConfig.selected_hero_skin_tone))
		c.chicken_skin = String(pinfo.get("chicken_skin", GameConfig.selected_chicken_skin))
		c.chicken_hat = String(pinfo.get("chicken_hat", GameConfig.selected_chicken_hat))
		c.chicken_outfit = String(pinfo.get("chicken_outfit", GameConfig.selected_chicken_outfit))
		c.mount_skin = String(pinfo.get("mount_skin", GameConfig.selected_mount_skin))
		c.mount_hair = String(pinfo.get("mount_hair", GameConfig.selected_mount_hair))
		c.team_id = int(pinfo.get("team_id", 1))
		c.vault_keys = 0
		c.is_bot = false
		c.is_local_player = is_local
		c.world_ref = self
		c.position = spawn_pos
		add_child(c)
		combatants[pid] = c
		_connect_combatant_signals(c)

		if GameConfig.match_mode == "duel_1v1":
			_apply_duel_round_loadout(c, duel_round)

		if is_local:
			(c as PlayerController).interaction_prompt_changed.connect(hud.set_interaction_prompt)
			(c as PlayerController).forge_requested.connect(_open_forge_ui)
			(c as PlayerController).pause_requested.connect(_toggle_pause_menu)
			(c as PlayerController).map_toggle_requested.connect(_toggle_full_map)
			c.stats_changed.connect(hud.refresh_player_stats)
			c.state_changed.connect(hud.refresh_player_stats)

	# Round 77: Refresh overhead ally/enemy nameplate colors once local_player is bound (fixes 2v2 Team 2)!
	for c_raw in combatants.values():
		if c_raw is Combatant and is_instance_valid(c_raw) and c_raw.has_method("refresh_overhead_team_color"):
			c_raw.call("refresh_overhead_team_color")

	# Round 77: Solo vs Rival Bot Duel — spawn 1 balanced Rival Bot Champion when duel_1v1 runs with 1 human!
	if GameConfig.match_mode == "duel_1v1" and peer_ids.size() == 1 and local_player != null:
		var rival := BotController.new()
		rival.name = "DuelRival_100"
		rival.entity_id = 100
		rival.display_name = "⚔️ Rival Champion"
		var rival_cls_idx: int = (CLASS_KEYS.find(local_player.class_id) + 1) % CLASS_KEYS.size()
		rival.class_id = String(CLASS_KEYS[rival_cls_idx])
		rival.gender = "female" if local_player.gender == "male" else "male"
		rival.outfit_id = "wind_princess" if rival.gender == "female" else "sky_aviator"
		rival.skin_id = "ember_valkyrie" if GameConfig.SKINS.has("ember_valkyrie") else "royal_cobalt"
		rival.back_acc_id = "seraph_wings"
		rival.headgear_id = "elven_crown"
		rival.hero_hair_id = "princess_waves" if rival.gender == "female" else "wind_swept"
		rival.hero_hair_color_id = "outfit_default"
		rival.chicken_skin = "golden_rooster"
		rival.chicken_hat = "crown"
		rival.chicken_outfit = "royal_cape"
		rival.mount_skin = "ember_stallion" if GameConfig.MOUNT_SKINS.has("ember_stallion") else "royal_chestnut"
		rival.mount_hair = "braided_crown"
		rival.team_id = 2
		rival.is_bot = true
		rival.world_ref = self
		var rx: float = 34.0
		var rz: float = 12.0
		rival.position = Vector3(rx, TerrainMath.get_height(rx, rz) + 0.6, rz)
		add_child(rival)
		combatants[100] = rival
		_connect_combatant_signals(rival)
		_apply_duel_round_loadout(rival, duel_round)
		if rival.has_method("refresh_overhead_team_color"):
			rival.call("refresh_overhead_team_color")

	# Optional Solo Duo-Bot Allied Partner (team_id = 1) right beside the player!
	if GameConfig.match_mode == "solo" and GameConfig.solo_duo_partner and local_player != null:
		var pbot := BotController.new()
		pbot.name = "DuoPartner_99"
		pbot.entity_id = 99
		pbot.display_name = "Royal Partner"
		pbot.class_id = "mage" if (local_player.class_id == "warrior" or local_player.class_id == "assassin") else "warrior"
		pbot.gender = "female" if local_player.gender == "male" else "female"
		pbot.outfit_id = "royal_heroine"
		pbot.skin_id = GameConfig.selected_partner_skin if GameConfig.SKINS.has(GameConfig.selected_partner_skin) else "sakura_empress"
		pbot.back_acc_id = "seraph_wings"
		pbot.headgear_id = "elven_crown"
		pbot.hero_hair_id = "princess_waves"
		pbot.hero_hair_color_id = "outfit_default"
		pbot.chicken_skin = "sakura_chick"
		pbot.chicken_hat = "ninja"
		pbot.chicken_outfit = "winter_scarf"
		pbot.mount_skin = GameConfig.selected_partner_mount if GameConfig.MOUNT_SKINS.has(GameConfig.selected_partner_mount) else "silver_unicorn"
		pbot.mount_hair = "twin_pigtails"
		pbot.team_id = local_player.team_id
		pbot.is_bot = true
		pbot.world_ref = self
		var px := local_player.position.x + 3.4
		var pz := local_player.position.z + 2.2
		if GameConfig.preferred_drop_zone != "random":
			pbot.position = _find_safe_dry_ground_near(Vector2(px, pz), true)
		else:
			pbot.position = Vector3(px, TerrainMath.get_height(px, pz) + 0.6, pz)
		add_child(pbot)
		combatants[99] = pbot
		_connect_combatant_signals(pbot)

	# Spawn AI Bots with mix of female & male heroes + skins!
	var rng := RandomNumberGenerator.new()
	rng.seed = GameConfig.world_seed + 313
	var skin_keys := GameConfig.SKINS.keys()
	var cskin_keys := GameConfig.CHICKEN_SKINS.keys()
	var chat_ids: Array[String] = []
	for ch_e in GameConfig.CHICKEN_HATS:
		chat_ids.append(String(ch_e["id"]))
	var coutfit_ids: Array[String] = []
	for co_e in GameConfig.CHICKEN_OUTFITS:
		if String(co_e["id"]) != "none":
			coutfit_ids.append(String(co_e["id"]))
	var hg_ids: Array[String] = []
	for hg_e in GameConfig.HERO_HEADGEAR:
		hg_ids.append(String(hg_e["id"]))
	var back_ids: Array[String] = []
	for ba_e in GameConfig.BACK_ACCESSORIES:
		back_ids.append(String(ba_e["id"]))
	var mskin_keys := GameConfig.MOUNT_SKINS.keys()
	var mhair_ids: Array[String] = []
	for mhe in GameConfig.MOUNT_HAIRSTYLES:
		mhair_ids.append(String(mhe["id"]))
	var hhair_cute_ids: Array[String] = ["outfit_default"]
	var hhair_cool_ids: Array[String] = ["outfit_default"]
	for hhe in GameConfig.HERO_HAIRSTYLES:
		var hhid := String(hhe["id"])
		var hhtag := String(hhe.get("style_tag", ""))
		if hhtag == "cute":
			hhair_cute_ids.append(hhid)
		elif hhtag == "cool":
			hhair_cool_ids.append(hhid)
	var hhcol_ids: Array[String] = []
	for hhce in GameConfig.HERO_HAIR_COLORS:
		hhcol_ids.append(String(hhce["id"]))
	var spawn_bot_cnt: int = 0 if (GameConfig.match_pace == "explore" or GameConfig.match_mode == "duel_1v1") else GameConfig.bot_count
	var is_duo_meta: bool = (GameConfig.match_mode == "duo_coop" or (GameConfig.match_mode == "solo" and GameConfig.solo_duo_partner))
	var duo_squad_anchors: Dictionary = {}
	var total_duo_squads: int = maxi(1, int(ceil(float(spawn_bot_cnt) / 2.0)))
	for b_idx in range(spawn_bot_cnt):
		var bid := 100 + b_idx
		var squad_idx: int = int(b_idx / 2)
		var bx: float = 0.0
		var bz: float = 0.0
		if is_duo_meta:
			# Round 82: Compute shared squad anchor ONCE per squad across full 0..TAU so Enemy Duo pairs NEVER split or clip into structures!
			if not duo_squad_anchors.has(squad_idx):
				var raw_anchor: Vector2
				if (squad_idx % 3) != 0 and GameConfig.match_pace != "explore":
					var ring_ang := (float(squad_idx) / float(total_duo_squads)) * TAU + rng.randf_range(-0.18, 0.18)
					var ring_r := rng.randf_range(120.0, 240.0)
					raw_anchor = Vector2(cos(ring_ang) * ring_r, sin(ring_ang) * ring_r)
				else:
					var sp_sq := sp_points[(squad_idx + 2) % sp_points.size()]
					raw_anchor = Vector2(sp_sq.x, sp_sq.z)
				var dry_sq := _find_safe_dry_ground_near(raw_anchor, true)
				duo_squad_anchors[squad_idx] = Vector2(dry_sq.x, dry_sq.z)
			var anchor_v2: Vector2 = duo_squad_anchors[squad_idx] as Vector2
			var base_ang: float = 0.0 if (b_idx % 2 == 0) else PI
			var cand_m: Vector2 = anchor_v2
			for try_i in range(8):
				var try_ang: float = base_ang + float(try_i) * (TAU / 8.0)
				var test_m := anchor_v2 + Vector2(cos(try_ang) * 2.8, sin(try_ang) * 2.8)
				if _is_safe_drop_ground(test_m.x, test_m.y, true):
					cand_m = test_m
					break
			bx = cand_m.x
			bz = cand_m.y
		else:
			var sp := sp_points[(b_idx + 2) % sp_points.size()]
			var off := Vector3(rng.randf_range(-8.0, 8.0), 0.0, rng.randf_range(-8.0, 8.0))
			bx = sp.x + off.x
			bz = sp.z + off.z
			# Round 79: Cluster ~65% of Solo BR bots in the lively 120-240m mid-ring to eliminate mid-game dead time!
			if (b_idx % 3) != 0 and GameConfig.match_pace != "explore":
				var ring_ang := (float(b_idx) / maxf(1.0, float(spawn_bot_cnt))) * TAU + rng.randf_range(-0.18, 0.18)
				var ring_r := rng.randf_range(120.0, 240.0)
				var dry_mid := _find_safe_dry_ground_near(Vector2(cos(ring_ang) * ring_r, sin(ring_ang) * ring_r), true)
				bx = dry_mid.x
				bz = dry_mid.z
		var bpos := Vector3(bx, TerrainMath.get_height(bx, bz) + 0.6, bz)

		var bot := BotController.new()
		bot.name = "Bot_%d" % bid
		bot.entity_id = bid
		var base_bname: String = String(BOT_NAMES[b_idx % BOT_NAMES.size()])
		bot.display_name = ("[S%d] %s" % [squad_idx + 1, base_bname]) if is_duo_meta else base_bname
		bot.class_id = CLASS_KEYS[b_idx % CLASS_KEYS.size()]
		bot.gender = "female" if (b_idx % 2 == 0) else "male"
		if bot.gender == "female":
			bot.outfit_id = "wind_princess" if (b_idx % 8 == 4) else ("kiki_courier" if (b_idx % 8 == 2) else ("royal_gown" if (b_idx % 8 == 0) else "class_default"))
		else:
			bot.outfit_id = "forest_wanderer" if (b_idx % 8 == 5) else ("sky_aviator" if (b_idx % 8 == 3) else "class_default")
		bot.skin_id = String(skin_keys[b_idx % skin_keys.size()])
		bot.back_acc_id = String(back_ids[b_idx % back_ids.size()])
		bot.headgear_id = String(hg_ids[b_idx % hg_ids.size()])
		var bot_hair_pool: Array[String] = hhair_cute_ids if bot.gender == "female" else hhair_cool_ids
		bot.hero_hair_id = String(bot_hair_pool[(b_idx / 2) % bot_hair_pool.size()])
		bot.hero_hair_color_id = String(hhcol_ids[b_idx % hhcol_ids.size()]) if not hhcol_ids.is_empty() else "outfit_default"
		bot.hero_skin_tone_id = String(GameConfig.HERO_SKIN_TONES[b_idx % maxi(1, GameConfig.HERO_SKIN_TONES.size() - 1)]["id"])
		bot.chicken_skin = String(cskin_keys[b_idx % cskin_keys.size()])
		bot.chicken_hat = String(chat_ids[b_idx % chat_ids.size()])
		bot.chicken_outfit = String(coutfit_ids[(b_idx / 2) % coutfit_ids.size()]) if (not coutfit_ids.is_empty() and (b_idx % 5) < 2) else "none"
		bot.mount_skin = String(mskin_keys[b_idx % mskin_keys.size()])
		bot.mount_hair = String(mhair_ids[b_idx % mhair_ids.size()])
		bot.team_id = (100 + squad_idx) if is_duo_meta else bid
		bot.is_bot = true
		bot.world_ref = self
		bot.position = bpos
		add_child(bot)
		if is_duo_meta:
			var sq_tint: Color = ENEMY_SQUAD_TINTS[squad_idx % ENEMY_SQUAD_TINTS.size()]
			bot.set_meta("squad_tint", sq_tint)
			bot.set_meta("squad_tag", "S%d" % (squad_idx + 1))
			if "_name_label" in bot and bot._name_label != null:
				bot._name_label.modulate = sq_tint
		combatants[bid] = bot
		_connect_combatant_signals(bot)

	if local_player != null:
		hud.bind_world(self, local_player)

	# Spawn Arcane Crystal Titan & Celestial Forest Spirit Stag World Bosses (outside 1v1 Duel)
	if GameConfig.match_mode != "duel_1v1" and world_builder != null and is_instance_valid(world_builder.boss_altar_node):
		world_boss = WorldBoss.new()
		world_boss.name = "ArcaneCrystalTitan"
		world_boss.world_ref = self
		world_boss.position = world_builder.boss_altar_node.position + Vector3(0.0, 0.56, 0.0)
		add_child(world_boss)
	if GameConfig.match_mode != "duel_1v1" and world_builder != null and world_builder.forest_stag_altar_pos != Vector3.ZERO:
		world_boss_2 = WorldBoss.new()
		world_boss_2.name = "CelestialForestStag"
		world_boss_2.boss_variant = "forest_stag"
		world_boss_2.entity_id = WorldBoss.STAG_ENTITY_ID
		world_boss_2.world_ref = self
		world_boss_2.position = world_builder.forest_stag_altar_pos
		add_child(world_boss_2)
	if GameConfig.match_mode != "duel_1v1" and world_builder != null:
		var magma_pos := Vector3(TerrainMath.VOLCANIC_CALDERA_CENTER.x, TerrainMath.get_height(TerrainMath.VOLCANIC_CALDERA_CENTER.x, TerrainMath.VOLCANIC_CALDERA_CENTER.y), TerrainMath.VOLCANIC_CALDERA_CENTER.y)
		if "volcanic_boss_arena_pos" in world_builder and world_builder.volcanic_boss_arena_pos != Vector3.ZERO:
			magma_pos = world_builder.volcanic_boss_arena_pos
		world_boss_magma = WorldBoss.new()
		world_boss_magma.name = "CalciferMagmaColossus"
		world_boss_magma.boss_type = "magma_colossus"
		world_boss_magma.entity_id = WorldBoss.MAGMA_ENTITY_ID
		world_boss_magma.world_ref = self
		world_boss_magma.position = magma_pos
		add_child(world_boss_magma)
	if GameConfig.match_mode != "duel_1v1" and world_builder != null:
		var fwyrm_pos := Vector3(TerrainMath.FROST_WYRM_ARENA_CENTER.x, TerrainMath.get_height(TerrainMath.FROST_WYRM_ARENA_CENTER.x, TerrainMath.FROST_WYRM_ARENA_CENTER.y), TerrainMath.FROST_WYRM_ARENA_CENTER.y)
		if "frost_wyrm_arena_pos" in world_builder and world_builder.frost_wyrm_arena_pos != Vector3.ZERO:
			fwyrm_pos = world_builder.frost_wyrm_arena_pos
		world_boss_frost_wyrm = WorldBoss.new()
		world_boss_frost_wyrm.name = "FrostpeakGlacierWyrm"
		world_boss_frost_wyrm.boss_variant = "frost_wyrm"
		world_boss_frost_wyrm.entity_id = WorldBoss.FROST_WYRM_ENTITY_ID
		world_boss_frost_wyrm.world_ref = self
		world_boss_frost_wyrm.position = fwyrm_pos
		add_child(world_boss_frost_wyrm)
	if GameConfig.match_mode != "duel_1v1" and world_builder != null:
		var sphinx_pos := Vector3(TerrainMath.SUN_SPHINX_ARENA_CENTER.x, TerrainMath.get_height(TerrainMath.SUN_SPHINX_ARENA_CENTER.x, TerrainMath.SUN_SPHINX_ARENA_CENTER.y), TerrainMath.SUN_SPHINX_ARENA_CENTER.y)
		if "sun_sphinx_arena_pos" in world_builder and world_builder.sun_sphinx_arena_pos != Vector3.ZERO:
			sphinx_pos = world_builder.sun_sphinx_arena_pos
		world_boss_sun_sphinx = WorldBoss.new()
		world_boss_sun_sphinx.name = "DuneSphinxGuardian"
		world_boss_sun_sphinx.boss_variant = "sun_sphinx"
		world_boss_sun_sphinx.entity_id = WorldBoss.SUN_SPHINX_ENTITY_ID
		world_boss_sun_sphinx.world_ref = self
		world_boss_sun_sphinx.position = sphinx_pos
		add_child(world_boss_sun_sphinx)


func _ensure_vfx_pool() -> WorldVfxPool:
	if not is_instance_valid(vfx_pool):
		vfx_pool = WorldVfxPool.new()
		add_child(vfx_pool)
		vfx_pool.init_pool()
	return vfx_pool


func _tick_cooldown_dicts_10hz(dt_step: float) -> void:
	var cd_dicts: Array[Dictionary] = [
		_watchtower_updraft_cds, _volcanic_geyser_cds, _sky_lift_cds,
		_laputa_dive_ring_cds, _gale_ring_cds, _balcony_leap_cds,
		_sun_sail_cds, _night_market_cds, _sky_lantern_cds,
		_sky_ring_cds, _wishing_well_cds
	]
	for d_map in cd_dicts:
		if d_map.is_empty():
			continue
		var erase_keys: Array = []
		for k in d_map.keys():
			var rem := maxf(0.0, float(d_map[k]) - dt_step)
			if rem <= 0.0:
				erase_keys.append(k)
			else:
				d_map[k] = rem
		for ek in erase_keys:
			d_map.erase(ek)
	if not sky_lantern_revealed_enemies.is_empty():
		var rev_erase: Array = []
		for rev_eid in sky_lantern_revealed_enemies.keys():
			var rem_rev: float = maxf(0.0, float(sky_lantern_revealed_enemies[rev_eid]) - dt_step)
			var rev_c_raw: Variant = combatants.get(rev_eid, null)
			var rev_alive: bool = (rev_c_raw is Combatant and is_instance_valid(rev_c_raw) and (rev_c_raw as Combatant).life_state != Combatant.LifeState.ELIMINATED)
			if rem_rev <= 0.0 or not rev_alive:
				rev_erase.append(rev_eid)
			else:
				sky_lantern_revealed_enemies[rev_eid] = rem_rev
		for rk in rev_erase:
			sky_lantern_revealed_enemies.erase(rk)


func _tick_spatial_triggers_10hz(is_host: bool) -> void:
	_spatial_trigger_ticks += 1
	# Round 80: Consolidated 10 Hz Spatial Trigger Table (replaces 9 per-frame 60 Hz loops!)
	if is_host:
		var living_humans: Array[Combatant] = []
		for c_raw in combatants.values():
			var c := c_raw as Combatant
			if is_instance_valid(c) and c.life_state == Combatant.LifeState.HUMAN:
				living_humans.append(c)
		if not living_humans.is_empty():
			# 1. Watchtower Updraft Crystals
			if not world_builder.watchtower_updraft_nodes.is_empty():
				for c in living_humans:
					if float(_watchtower_updraft_cds.get(c.entity_id, 0.0)) > 0.0:
						continue
					for unode in world_builder.watchtower_updraft_nodes:
						if not is_instance_valid(unode):
							continue
						var upos := unode.global_position
						if Vector2(c.global_position.x - upos.x, c.global_position.z - upos.z).length() <= 2.35 and absf(c.global_position.y - upos.y) <= 2.2:
							try_trigger_watchtower_updraft(c, unode)
							break
			# 2. Volcanic Thermal Geysers
			if "volcanic_geyser_nodes" in world_builder and not world_builder.volcanic_geyser_nodes.is_empty():
				for c in living_humans:
					if float(_volcanic_geyser_cds.get(c.entity_id, 0.0)) > 0.0:
						continue
					for gnode in world_builder.volcanic_geyser_nodes:
						if not is_instance_valid(gnode):
							continue
						var gpos := gnode.global_position
						if Vector2(c.global_position.x - gpos.x, c.global_position.z - gpos.z).length() <= 2.65 and absf(c.global_position.y - gpos.y) <= 2.4:
							try_trigger_volcanic_geyser(c, gnode)
							break
			# 3. Sky-Lift Towers
			if "sky_lift_nodes" in world_builder and not world_builder.sky_lift_nodes.is_empty():
				for c in living_humans:
					if float(_sky_lift_cds.get(c.entity_id, 0.0)) > 0.0:
						continue
					for snode in world_builder.sky_lift_nodes:
						if not is_instance_valid(snode):
							continue
						var spos := snode.global_position
						if Vector2(c.global_position.x - spos.x, c.global_position.z - spos.z).length() <= 2.55 and absf(c.global_position.y - spos.y) <= 2.4:
							try_trigger_sky_lift(c, snode)
							break
			# 4. Laputa Perimeter Sky Dive Rings
			if "laputa_dive_rings" in world_builder and not world_builder.laputa_dive_rings.is_empty():
				for c in living_humans:
					if float(_laputa_dive_ring_cds.get(c.entity_id, 0.0)) > 0.0:
						continue
					for dnode in world_builder.laputa_dive_rings:
						if is_instance_valid(dnode) and c.global_position.distance_to(dnode.global_position) <= 2.85:
							try_trigger_laputa_dive_ring(c, dnode)
							break
			# 5. Laputa Brass Wind-Ring Launcher Pads
			if "gale_ring_pads" in world_builder and not world_builder.gale_ring_pads.is_empty():
				for c in living_humans:
					if float(_gale_ring_cds.get(c.entity_id, 0.0)) > 0.0:
						continue
					for gpad in world_builder.gale_ring_pads:
						if not is_instance_valid(gpad):
							continue
						var gpos := gpad.global_position
						if Vector2(c.global_position.x - gpos.x, c.global_position.z - gpos.z).length() <= 2.35 and absf(c.global_position.y - gpos.y) <= 2.2:
							try_trigger_gale_ring_pad(c, gpad)
							break
			# 6. Oasis Sun-Sail Launch Pads
			if "sun_sail_pads" in world_builder and not world_builder.sun_sail_pads.is_empty():
				for c in living_humans:
					if float(_sun_sail_cds.get(c.entity_id, 0.0)) > 0.0:
						continue
					for spad_raw in world_builder.sun_sail_pads:
						var spad: Dictionary = spad_raw
						var sppos: Vector3 = spad.get("pos", Vector3.ZERO)
						if Vector2(c.global_position.x - sppos.x, c.global_position.z - sppos.z).length() <= 3.0 and absf(c.global_position.y - sppos.y) <= 2.6:
							try_trigger_sun_sail_pad(c)
							break
			# 7. Aerial Sky-Glider Wind-Ring Boosts
			if "sky_glider_rings" in world_builder and not world_builder.sky_glider_rings.is_empty():
				for c in living_humans:
					for sr_raw in world_builder.sky_glider_rings:
						var sr: Dictionary = sr_raw
						var rid: String = String(sr.get("id", ""))
						if rid.is_empty() or get_sky_ring_cd(c.entity_id, rid) > 0.0:
							continue
						var sr_nd: Node3D = sr.get("node") as Node3D
						var rpos: Vector3 = sr_nd.global_position if is_instance_valid(sr_nd) else (sr.get("pos", Vector3.ZERO) as Vector3)
						if c.global_position.distance_to(rpos) <= SKY_RING_TRIGGER_RADIUS:
							try_trigger_sky_ring(c, rid)
							break
	# 8. Balcony Wind-Leap proximity charge hum
	if is_instance_valid(local_player) and "_balcony_leap_rings" in world_builder:
		var near_br: Node3D = get_nearby_balcony_leap_ring(local_player)
		if is_instance_valid(near_br):
			if not _balcony_ring_hum_active:
				_balcony_ring_hum_active = true
				AudioManager.play_sfx_3d("balcony_leap_charge_hum", near_br.global_position + Vector3(0.0, 0.7, 0.0), -5.0)
		else:
			_balcony_ring_hum_active = false


func _physics_process(delta: float) -> void:
	if match_ended or world_builder == null:
		return
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()

	# Wave 3: Carry any combatant standing atop the moving Spirit Express train smoothly with _train_frame_delta!
	if is_instance_valid(world_builder.spirit_express_train_node):
		var train_delta: Vector3 = world_builder.get_train_frame_delta()
		if train_delta.length_squared() > 0.0000001:
			for c_raw in combatants.values():
				var c := c_raw as Combatant
				if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
					continue
				if "is_gliding" in c and bool(c.get("is_gliding")):
					continue
				if world_builder.is_point_on_train_deck(c.global_position) or world_builder.is_point_on_train_deck(c.global_position + train_delta):
					c.global_position += train_delta

	# Round 80: 10 Hz consolidated cooldown & spatial trigger table (6x lighter per physics tick!)
	_spatial_trigger_accum += delta
	if _spatial_trigger_accum >= 0.10:
		var step_dt: float = _spatial_trigger_accum
		_spatial_trigger_accum = 0.0
		_tick_cooldown_dicts_10hz(step_dt)
		_tick_spatial_triggers_10hz(is_host)

	# Round 57: Walk-over Golden Vault Key auto-pickup within 2.4m (runs every physics tick for instant pickup!)
	if is_host and not vault_key_pickups.is_empty():
		_check_vault_key_walkover_authority()
	_update_forge_threat_monitor(delta)
	for pend_pid in _pending_auto_pickup_ids.keys():
		var rem_pend := float(_pending_auto_pickup_ids[pend_pid]) - delta
		if rem_pend <= 0.0 or not pickups.has(pend_pid):
			_pending_auto_pickup_ids.erase(pend_pid)
		else:
			_pending_auto_pickup_ids[pend_pid] = rem_pend
	_auto_pickup_accum += delta
	if _auto_pickup_accum >= 0.20:
		_auto_pickup_accum = 0.0
		var auto_on: bool = bool(GameConfig.get("auto_pickup_enabled")) if ("auto_pickup_enabled" in GameConfig) else true
		if auto_on and is_instance_valid(local_player) and local_player.life_state != Combatant.LifeState.ELIMINATED and local_player.life_state != Combatant.LifeState.CHICKEN:
			try_auto_pickup_for(local_player)
	_update_final_showdown(delta)
	_biome_explorer_accum += delta
	if _biome_explorer_accum >= 0.6:
		_biome_explorer_accum = 0.0
		if is_instance_valid(local_player) and local_player.life_state != Combatant.LifeState.ELIMINATED:
			record_biome_visit(local_player)


func _process(delta: float) -> void:
	if _victory_slowmo_timer > 0.0:
		var unscaled_dt: float = clampf(delta / maxf(0.05, Engine.time_scale), 0.0, 0.1)
		_victory_slowmo_timer = maxf(0.0, _victory_slowmo_timer - unscaled_dt)
		if _victory_slowmo_timer <= 0.0:
			Engine.time_scale = 1.0
		else:
			var prog: float = 1.0 - (_victory_slowmo_timer / 0.60)
			Engine.time_scale = lerpf(0.38, 1.0, clampf(prog, 0.0, 1.0))
	if is_instance_valid(_trophy_halo_node):
		_trophy_halo_node.rotate_y(delta * 1.35)
	if match_ended:
		return
	_match_elapsed += delta
	_update_active_pings(delta)
	_update_duel_crystal(delta)
	_check_firefly_glade_chime(delta)
	_update_regional_shrines(delta)
	_update_weather_events(delta)
	_update_airship_crates(delta)
	_update_active_bounties(delta)
	_update_chicken_eggs(delta)
	_update_vault_key_pickups(delta)
	_update_fishing_spots(delta)
	_update_soot_gold_goblin(delta)
	_update_active_spirit_lanterns(delta)
	_update_starfall_crystals(delta)
	_update_duo_tether_vfx(delta)
	_update_rising_sky_lanterns(delta)
	if is_instance_valid(local_player) and world_builder != null and world_builder.has_method("set_flora_parting_position"):
		var part_r: float = 2.35 if local_player.life_state == Combatant.LifeState.MOUNTED else (1.35 if local_player.life_state == Combatant.LifeState.CHICKEN else 1.75)
		world_builder.call("set_flora_parting_position", local_player.global_position, part_r)
	_biome_amb_accum += delta
	if _biome_amb_accum >= 0.35 and is_instance_valid(local_player):
		_biome_amb_accum = 0.0
		var bid := TerrainMath.get_biome_id(local_player.global_position.x, local_player.global_position.z)
		if not bid.is_empty() and not _visited_biome_ids.has(bid):
			_visited_biome_ids[bid] = true
			local_biomes_visited = _visited_biome_ids.size()
		var amb_bid := _resolve_audio_biome_id(local_player.global_position, bid)
		if amb_bid != _last_biome_amb_id:
			_last_biome_amb_id = amb_bid
			if AudioManager.has_method("set_biome_ambience"):
				AudioManager.call("set_biome_ambience", amb_bid)
			if bid == "sunstone_autumn":
				AudioManager.play_sfx("autumn_maple_breeze", -9.5)
			elif bid == "highland":
				AudioManager.play_sfx("windmill_sail_creak", -9.5)
			elif bid == "meadows" or bid == "ancient_forest":
				AudioManager.play_sfx("birch_leaf_whisper", -9.5)
		var in_building := false
		if "is_indoor" in local_player and bool(local_player.get("is_indoor")):
			in_building = true
		elif world_builder != null and world_builder.has_method("is_point_indoor") and bool(world_builder.call("is_point_indoor", local_player.global_position)):
			in_building = true
		if in_building != _last_indoor_audio_muffle:
			_last_indoor_audio_muffle = in_building
			if AudioManager.has_method("set_indoor_audio_muffle"):
				AudioManager.call("set_indoor_audio_muffle", in_building)
		# Round 76: Step 5 Onboarding — detect standing inside next Safe Zone during active storm phase
		if GameConfig.career_matches == 0 and GameConfig.match_pace != "explore" and GameConfig.match_mode != "duel_1v1" and hud != null and hud.has_method("notify_onboarding_event") and storm_zone != null and storm_zone.phase_idx >= 1:
			var lp2 := Vector2(local_player.global_position.x, local_player.global_position.z)
			if not is_pos_in_storm(local_player.global_position) and lp2.distance_to(storm_zone.next_center) <= storm_zone.next_radius:
				hud.call("notify_onboarding_event", "safe_zone")
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	# Wave 2: Suppress passive OOC healing for any combatant currently outside the Storm!
	if is_host and storm_zone != null:
		for c_raw in combatants.values():
			var cc := c_raw as Combatant
			if is_instance_valid(cc) and cc.life_state != Combatant.LifeState.ELIMINATED and is_pos_in_storm(cc.global_position):
				cc._out_of_combat_timer = 0.0
	for sp_k in _spectator_ping_cds.keys():
		var rem_sp := float(_spectator_ping_cds[sp_k]) - delta
		if rem_sp <= 0.0:
			_spectator_ping_cds.erase(sp_k)
		else:
			_spectator_ping_cds[sp_k] = rem_sp
	if GameConfig.match_mode == "duel_1v1" and duel_countdown_timer > 0.0:
		duel_countdown_timer = maxf(0.0, duel_countdown_timer - delta)
		var cur_sec := int(ceilf(duel_countdown_timer))
		if cur_sec > 0 and cur_sec != _duel_countdown_last_sec:
			_duel_countdown_last_sec = cur_sec
			AudioManager.play_sfx("duel_round_countdown_beep", -2.5)
		elif duel_countdown_timer <= 0.0 and _duel_countdown_last_sec != 0:
			_duel_countdown_last_sec = 0
			AudioManager.play_sfx("duel_round_go_gong", -2.0)
			if hud != null and hud.has_method("show_duel_banner"):
				hud.call("show_duel_banner", "⚔️ FIGHT! — ROUND %d" % duel_round, GameConfig.tr_keyed("%s Loadout • Movement Unlocked!", "โหลดเอาต์ %s • ปลดล็อกการเคลื่อนที่แล้ว!") % duel_round_loadout_label)
	if is_host and GameConfig.match_mode != "duel_1v1":
		if GameConfig.match_pace != "explore":
			# Round 79: Single Phase-Driven WorldEventsDirector (Phase 2 Airship/Supply, Phase 3 Mid-Circle Boss, Phase 4 Cursed Vault, Phase 5 Crown Core)
			if events_director != null and is_instance_valid(events_director):
				events_director.tick(delta)
		_update_realm_events(delta)
		_update_secret_relics(delta)
	elif is_host and GameConfig.match_mode == "duel_1v1" and not _duel_reset_pending:
		_duel().tick_scene_ready_barrier(delta)
		if not is_duel_countdown_locked():
			_duel_round_elapsed += delta
			# Round 88 P0 Fix: duel_1v1 initializes storm_zone at phase_idx = 3 (storm_zone.gd:71),
			# so gate Overdrive on phase_idx >= 5 (final 6m/0m close) or >= 45s elapsed instead of >= 2!
			if not is_duel_overdrive and (_duel_round_elapsed >= 45.0 or (storm_zone != null and storm_zone.phase_idx >= 5)):
				activate_duel_overdrive_authority()
	_hud_sync_accum += delta
	if _hud_sync_accum >= 0.1 and hud != null:
		_hud_sync_accum = 0.0
		_check_poi_discovery()
		_update_final_circle_tension()
		_update_partner_revive_beacon()
		hud.refresh_world_status()


func _update_final_circle_tension() -> void:
	if storm_zone == null or match_ended:
		AudioManager.set_tension_level(0.0)
		AudioManager.set_storm_wind_level(0.0)
		return
	var lvl := 0.0
	if GameConfig.match_mode == "duel_1v1":
		var ds1: int = int(duel_scores.get(1, 0))
		var ds2: int = int(duel_scores.get(2, 0))
		var mp_t: int = maxi(1, duel_wins_to_claim - 1)
		if ds1 >= mp_t and ds2 >= mp_t:
			lvl = 0.90
		elif ds1 >= mp_t or ds2 >= mp_t:
			lvl = 0.55
	elif storm_zone.phase_idx >= 3 or storm_zone.current_radius <= 115.0:
		lvl = clampf((135.0 - storm_zone.current_radius) / 95.0, 0.25, 1.0)
	AudioManager.set_tension_level(lvl)
	var wind_lvl := 0.0
	if is_instance_valid(local_player):
		var p2 := Vector2(local_player.global_position.x, local_player.global_position.z)
		var dist_to_wall := storm_zone.current_radius - p2.distance_to(storm_zone.center)
		if dist_to_wall <= 0.0:
			wind_lvl = 1.0
		elif dist_to_wall < 28.0:
			wind_lvl = clampf((28.0 - dist_to_wall) / 28.0, 0.0, 0.85)
	AudioManager.set_storm_wind_level(wind_lvl)
	# Dynamic Studio Ghibli BGM transitions: escalate to spirited Boss or Battle theme!
	# Round 83 Cozy Tour Quiet Guard: Unprovoked bosses in explore mode NEVER hijack peaceful music into bgm_ghibli_boss!
	var boss_near := false
	var is_cozy_explore: bool = (GameConfig.match_pace == "explore")
	if is_instance_valid(local_player):
		var boss_audio_specs := [
			[world_boss, 52.0],
			[world_boss_2, 52.0],
			[world_boss_magma, 56.0],
			[world_boss_frost_wyrm, 56.0],
			[world_boss_sun_sphinx, 56.0],
			[dynamic_phase3_boss, 58.0],
		]
		for bspec in boss_audio_specs:
			var bnd: Node3D = bspec[0] as Node3D
			var brad: float = float(bspec[1])
			if is_instance_valid(bnd) and bool(bnd.get("is_alive")):
				if is_cozy_explore and not bool(bnd.get("_explore_provoked")):
					continue
				if local_player.global_position.distance_to(bnd.global_position) <= brad:
					boss_near = true
					break
	var alive_now := 0
	for c_raw in combatants.values():
		var cc := c_raw as Combatant
		if is_instance_valid(cc) and cc.life_state != Combatant.LifeState.ELIMINATED:
			alive_now += 1
	var final_showdown := (combatants.size() >= 4 and alive_now > 0 and alive_now <= 4)
	var desired_bgm := "bgm_ghibli_meadow"
	if boss_near:
		desired_bgm = "bgm_ghibli_boss"
	elif is_duel_overdrive or final_showdown or final_showdown_active or (storm_zone.phase_idx >= 3) or (GameConfig.match_mode == "duel_1v1"):
		desired_bgm = "bgm_ghibli_battle"
	else:
		var cur_bid := TerrainMath.get_biome_id(local_player.global_position.x, local_player.global_position.z) if is_instance_valid(local_player) else "meadow"
		var cur_tod := GameConfig.time_of_day
		if cur_tod == "twilight" or cur_bid == "ancient_forest":
			desired_bgm = "bgm_ghibli_twilight_forest"
		elif cur_bid in ["desert_oasis", "autumn_sunstone", "autumn_ridge"]:
			desired_bgm = "bgm_ghibli_desert_autumn"
	if AudioManager.current_bgm_name != desired_bgm:
		AudioManager.play_bgm(desired_bgm, 1.6, -11.5 if boss_near else (-12.0 if desired_bgm == "bgm_ghibli_battle" else -13.0))


func _set_lm_cd(v: float, key: String) -> float:
	if v <= 0.0:
		_clear_landmark_cd(key)
	return v


func _check_poi_discovery() -> void:
	if not is_instance_valid(local_player) or hud == null:
		return
	var p2 := Vector2(local_player.global_position.x, local_player.global_position.z)
	var current_poi := ""
	for poi in GameConfig.POI_LOCATIONS:
		var c3: Vector3 = poi["pos"]
		var rad := float(poi["radius"]) + 8.0
		if p2.distance_to(Vector2(c3.x, c3.z)) <= rad:
			current_poi = String(poi["id"])
			if current_poi != _last_poi_id:
				_last_poi_id = current_poi
				AudioManager.play_sfx("zone_discover", -5.5)
				if hud.has_method("show_zone_banner"):
					hud.call("show_zone_banner", String(poi["name"]), String(poi["thai"]))
			break
	if current_poi.is_empty():
		_last_poi_id = ""
	if world_builder != null:
		var now_amb_s: float = Time.get_ticks_msec() * 0.001
		if pilgrimage_service != null:
			pilgrimage_service.check_skyline_ambient(local_player, world_builder, now_amb_s)
		tick_ambient_landmarks_authoritative(now_amb_s)
		for spec in WorldStaticTables.LANDMARK_DISCOVERY_SPECS:
			var prop_nm := String(spec[0])
			var lid := String(spec[1])
			if not _visited_landmark_ids.has(lid) and prop_nm in world_builder:
				var lnd: Variant = world_builder.get(prop_nm)
				if lnd is Node3D and is_instance_valid(lnd):
					if local_player.global_position.distance_squared_to((lnd as Node3D).global_position) <= 22.0 * 22.0:
						_mark_landmark_visited(lid, String(spec[2]), String(spec[3]), true)
						break
		# Round 54: Laputa Floating Sky Citadel discovery banner + ethereal laputa_sky_chime SFX!
		if not _visited_landmark_ids.has("laputa_sky_citadel") and "laputa_citadel_node" in world_builder and is_instance_valid(world_builder.laputa_citadel_node):
			var lpos: Vector3 = world_builder.laputa_citadel_node.global_position
			var ld_xz := Vector2(local_player.global_position.x - lpos.x, local_player.global_position.z - lpos.z).length()
			if ld_xz <= 20.0 and local_player.global_position.y >= lpos.y - 4.0:
				_visited_landmark_ids["laputa_sky_citadel"] = true
				local_landmarks_visited += 1
				AudioManager.play_sfx("laputa_sky_chime", -2.5)
				if hud != null and hud.has_method("show_zone_banner"):
					hud.call("show_zone_banner", "🏰 ปราสาทลอยฟ้าลาพิวต้า — Laputa Sky Citadel", "อาณาจักรลอยฟ้าเหนือเกาะ (+44 ม.) • 🌸 สำรวจ Ghibli (%d จุด)" % _visited_landmark_ids.size())
		# Wave 3 + Round 53: Biome #5 Ancient Spirit Forest, Biome #6 Northern Calcifer Caldera & 4 Watchtower Ruins discovery banners!
		if not _visited_landmark_ids.has("ancient_spirit_forest") and TerrainMath.get_ancient_forest_weight(local_player.global_position.x, local_player.global_position.z) > 0.55:
			_mark_landmark_visited("ancient_spirit_forest", "Deep Ancient Spirit Forest", "ป่าวิญญาณโบราณ", true)
		if not _visited_landmark_ids.has("volcanic_caldera") and TerrainMath.get_volcanic_weight(local_player.global_position.x, local_player.global_position.z) > 0.55:
			_mark_landmark_visited("volcanic_caldera", "Northern Calcifer Caldera", "ปล่องภูเขาไฟคัลซิเฟอร์", true)
		for wt_u in world_builder.watchtower_updraft_nodes:
			if is_instance_valid(wt_u):
				var wid := String(wt_u.get_meta("watchtower_id", ""))
				if not wid.is_empty() and not _visited_landmark_ids.has(wid):
					if local_player.global_position.distance_squared_to(wt_u.global_position) <= 18.0 * 18.0:
						_mark_landmark_visited(wid, String(wt_u.get_meta("watchtower_name_en", "Watchtower Ruin")), String(wt_u.get_meta("watchtower_name", "หอคอยสายลม")), true)
						break


func _check_firefly_glade_chime(delta: float) -> void:
	for k in _landmark_entity_cds.keys():
		var rem_cd: float = float(_landmark_entity_cds[k]) - delta
		if rem_cd <= 0.0:
			_landmark_entity_cds.erase(k)
		else:
			_landmark_entity_cds[k] = rem_cd
	if _waterwheel_chime_cd > 0.0:
		_waterwheel_chime_cd = maxf(0.0, _waterwheel_chime_cd - delta)
	elif is_instance_valid(local_player):
		for mw in [Vector2(-26.0, -54.0), Vector2(46.0, 36.0)]:
			var mpos := Vector3(mw.x, TerrainMath.get_height(mw.x, mw.y), mw.y)
			if local_player.global_position.distance_squared_to(mpos) <= 18.0 * 18.0:
				_waterwheel_chime_cd = 16.0
				AudioManager.play_sfx_3d("waterwheel_chime", mpos + Vector3(0.0, 1.8, 0.0), -8.5)
				break
	if _firefly_chime_cd > 0.0:
		_firefly_chime_cd = maxf(0.0, _firefly_chime_cd - delta)
	elif world_builder != null and is_instance_valid(local_player) and not world_builder.firefly_glade_positions.is_empty():
		var ppos := local_player.global_position
		for gp in world_builder.firefly_glade_positions:
			if ppos.distance_squared_to(gp) <= 8.5 * 8.5:
				_firefly_chime_cd = 14.0
				var db := -6.5 if (GameConfig.time_of_day == "twilight" or GameConfig.time_of_day == "sunset") else -11.0
				AudioManager.play_sfx_3d("firefly_chime_ambient", gp, db)
				_vfx_spawn_petal_motes(gp + Vector3(0.0, 0.35, 0.0), Color(0.92, 1.0, 0.48), 6, 1.6, 1.2, 0.95)
				break
	if _bakery_bell_cd > 0.0:
		_bakery_bell_cd = maxf(0.0, _bakery_bell_cd - delta)
	if _clocktower_chime_cd > 0.0:
		_clocktower_chime_cd = maxf(0.0, _clocktower_chime_cd - delta)
	elif world_builder != null and is_instance_valid(local_player) and "enterable_clocktower_node" in world_builder:
		var ct_nd: Variant = world_builder.get("enterable_clocktower_node")
		if ct_nd is Node3D and is_instance_valid(ct_nd):
			var ct_pos: Vector3 = (ct_nd as Node3D).global_position
			if local_player.global_position.distance_squared_to(ct_pos) <= 22.0 * 22.0:
				_clocktower_chime_cd = 24.0
				AudioManager.play_sfx_3d("clocktower_chime", ct_pos + Vector3(0.0, 5.2, 0.0), -6.5)
	if _koriko_breeze_cd > 0.0:
		_koriko_breeze_cd = maxf(0.0, _koriko_breeze_cd - delta)
	elif world_builder != null and is_instance_valid(local_player) and "enterable_koriko_inn_node" in world_builder:
		var ki_nd: Variant = world_builder.get("enterable_koriko_inn_node")
		if ki_nd is Node3D and is_instance_valid(ki_nd):
			var ki_pos: Vector3 = (ki_nd as Node3D).global_position
			if local_player.global_position.distance_squared_to(ki_pos) <= 22.0 * 22.0:
				_koriko_breeze_cd = 24.0
				AudioManager.play_sfx_3d("koriko_sea_breeze", ki_pos + Vector3(0.0, 3.2, 0.0), -6.5)
	if _bakery_pastry_cd > 0.0:
		_bakery_pastry_cd = maxf(0.0, _bakery_pastry_cd - delta)
	if _bathhouse_blessing_cd > 0.0:
		_bathhouse_blessing_cd = maxf(0.0, _bathhouse_blessing_cd - delta)
	for ptid in _duo_potion_toss_cds.keys():
		var rem_pt := maxf(0.0, float(_duo_potion_toss_cds[ptid]) - delta)
		if rem_pt <= 0.0:
			_duo_potion_toss_cds.erase(ptid)
		else:
			_duo_potion_toss_cds[ptid] = rem_pt
	if local_player != null:
		_duo_potion_toss_cd = float(_duo_potion_toss_cds.get(local_player.team_id, 0.0))
	elif _duo_potion_toss_cd > 0.0:
		_duo_potion_toss_cd = maxf(0.0, _duo_potion_toss_cd - delta)
	if _catbus_cd > 0.0:
		_catbus_cd = maxf(0.0, _catbus_cd - delta)
	update_active_catbus_rides(delta)
	if _laputa_shrine_cd > 0.0:
		_laputa_shrine_cd = maxf(0.0, _laputa_shrine_cd - delta)
	if _wind_pavilion_cd > 0.0:
		_wind_pavilion_cd = maxf(0.0, _wind_pavilion_cd - delta)
	if _airship_dock_cd > 0.0:
		_airship_dock_cd = maxf(0.0, _airship_dock_cd - delta)
	if _herb_greenhouse_cd > 0.0:
		_herb_greenhouse_cd = maxf(0.0, _herb_greenhouse_cd - delta)
	if _train_station_cd > 0.0:
		_train_station_cd = maxf(0.0, _train_station_cd - delta)
	if _spirit_bridge_cd > 0.0:
		_spirit_bridge_cd = maxf(0.0, _spirit_bridge_cd - delta)
	if _seaplane_cove_cd > 0.0:
		_seaplane_cove_cd = maxf(0.0, _seaplane_cove_cd - delta)
	if _boathouse_cd > 0.0:
		_boathouse_cd = maxf(0.0, _boathouse_cd - delta)
	if _antique_shop_cd > 0.0:
		_antique_shop_cd = maxf(0.0, _antique_shop_cd - delta)
	if _sunflower_mill_cd > 0.0:
		_sunflower_mill_cd = maxf(0.0, _sunflower_mill_cd - delta)
	if _moon_shrine_cd > 0.0:
		_moon_shrine_cd = maxf(0.0, _moon_shrine_cd - delta)
	if _marsh_house_cd > 0.0:
		_marsh_house_cd = maxf(0.0, _marsh_house_cd - delta)
	if _paper_obs_cd > 0.0:
		_paper_obs_cd = maxf(0.0, _paper_obs_cd - delta)
	# Note: _frost_shrine_cd / _oasis_shrine_cd are ticked once per frame inside _update_regional_shrines(delta).
	if world_builder != null and is_instance_valid(world_builder.moon_parcel_node):
		if world_builder.moon_parcel_active:
			if not world_builder.moon_parcel_falling:
				_moon_parcel_despawn_timer = maxf(0.0, _moon_parcel_despawn_timer - delta)
				if _moon_parcel_despawn_timer <= 0.0:
					world_builder.moon_parcel_active = false
					world_builder.moon_parcel_node.visible = false
					_balloon_drop_cd = 70.0 if (GameConfig.match_pace == "standard") else 46.0
					if hud != null:
						hud.refresh_world_status()
		elif not match_ended and is_cozy_vending_enabled() and is_instance_valid(world_builder.starlight_balloon_node):
			_balloon_drop_cd = maxf(0.0, _balloon_drop_cd - delta)
			if _balloon_drop_cd <= 0.0:
				trigger_balloon_supply_drop_authority()
	if world_builder != null and is_instance_valid(world_builder.tidal_treasure_node):
		if world_builder.tidal_treasure_active:
			_tidal_drift_timer = maxf(0.0, _tidal_drift_timer - delta)
			if _tidal_drift_timer <= 0.0:
				world_builder.tidal_treasure_active = false
				world_builder.tidal_treasure_node.visible = false
				_tidal_next_drift_cd = 72.0 if (GameConfig.match_pace == "standard") else 42.0
				if hud != null:
					hud.refresh_world_status()
		elif not match_ended and is_cozy_vending_enabled():
			_tidal_next_drift_cd = maxf(0.0, _tidal_next_drift_cd - delta)
			if _tidal_next_drift_cd <= 0.0:
				trigger_tidal_treasure_drift_authority()
	if world_builder != null and is_instance_valid(world_builder.spirit_express_train_node):
		if world_builder.spirit_express_docked:
			_express_dock_timer = maxf(0.0, _express_dock_timer - delta)
			if _express_dock_timer <= 0.0:
				world_builder.spirit_express_docked = false
				_express_next_dock_cd = 62.0 if (GameConfig.match_pace == "standard") else 38.0
				AudioManager.play_sfx_3d("train_whistle", world_builder.spirit_express_train_node.global_position, -4.5)
				if hud != null:
					hud.refresh_world_status()
		elif is_cozy_vending_enabled():
			_express_next_dock_cd = maxf(0.0, _express_next_dock_cd - delta)
			var st_ang := atan2(world_builder.clockwork_station_node.position.z, world_builder.clockwork_station_node.position.x) if is_instance_valid(world_builder.clockwork_station_node) else atan2(34.0, -104.0)
			if _express_next_dock_cd <= 0.0 and absf(wrapf(world_builder.spirit_express_angle - st_ang, -PI, PI)) < 0.16:
				trigger_spirit_express_docking_authority()
	if _duo_harmony_cd > 0.0:
		_duo_harmony_cd = maxf(0.0, _duo_harmony_cd - delta)
	# Wave 1: All 17+ passive walk-by stat-buff triggers are removed!
	# Only gentle ambient bakery bell chime remains; all island blessings flow through the 4 Regional Elemental Shrines via [E] 1.5s channel.
	if world_builder != null and is_instance_valid(world_builder.seaside_bakery_node) and is_instance_valid(local_player) and _bakery_bell_cd <= 0.0:
		var bpos := world_builder.seaside_bakery_node.global_position
		if local_player.global_position.distance_squared_to(bpos) <= 10.5 * 10.5:
			_bakery_bell_cd = 28.0
			AudioManager.play_sfx_3d("bakery_bell_chime", bpos + Vector3(0.0, 2.0, 0.0), -5.0)


# --- WAVE 1: CONSOLIDATED 4 REGIONAL ELEMENTAL SHRINES (1 PER BIOME) ---

func get_regional_shrine_spec(shrine_id: String) -> Dictionary:
	for sp in REGIONAL_SHRINE_SPECS:
		if String(sp["id"]) == shrine_id:
			return sp
	return {}


func get_regional_shrine_node(shrine_id: String) -> Node3D:
	if world_builder == null:
		return null
	var sp := get_regional_shrine_spec(shrine_id)
	if sp.is_empty():
		return null
	var prop_nm := String(sp["node_prop"])
	if prop_nm in world_builder:
		var nd: Variant = world_builder.get(prop_nm)
		if nd is Node3D and is_instance_valid(nd):
			return nd as Node3D
	return null


func get_regional_shrine_nodes() -> Array:
	var out: Array = []
	for sp in REGIONAL_SHRINE_SPECS:
		var sid := String(sp["id"])
		var nd := get_regional_shrine_node(sid)
		if is_instance_valid(nd):
			var cd_left := float(_regional_shrine_cds.get(sid, 0.0))
			out.append({
				"id": sid,
				"blessing_id": sid,
				"node": nd,
				"title": String(sp["title"]),
				"title_en": String(sp["title_en"]),
				"desc": String(sp["desc"]),
				"glyph": String(sp["glyph"]),
				"icon": String(sp["icon"]),
				"col": sp["col"],
				"cooldown_left": cd_left,
				"is_ready": cd_left <= 0.0
			})
	return out


func is_regional_shrine_ready(shrine_id: String) -> bool:
	return float(_regional_shrine_cds.get(shrine_id, 0.0)) <= 0.0


func get_regional_shrine_cd(shrine_id: String) -> float:
	return maxf(0.0, float(_regional_shrine_cds.get(shrine_id, 0.0)))


func request_regional_shrine_channel(actor_id: int, shrine_id: String) -> void:
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_regional_shrine_channel.rpc_id(1, actor_id, shrine_id)
		return
	start_regional_shrine_channel_authority(actor_id, shrine_id)


func start_regional_shrine_channel_authority(actor_id: int, shrine_id: String) -> bool:
	var actor: Combatant = combatants.get(actor_id) as Combatant
	var sp := get_regional_shrine_spec(shrine_id)
	var snode := get_regional_shrine_node(shrine_id)
	if not is_instance_valid(actor) or sp.is_empty() or not is_instance_valid(snode):
		return false
	if actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
		return false
	if not is_regional_shrine_ready(shrine_id):
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ %s recharging (%ds left)", "⏳ %s กำลังฟื้นพลัง (เหลือ %d วิ)") % [String(sp["title"]), int(ceil(get_regional_shrine_cd(shrine_id)))], Color(0.84, 0.88, 0.96))
		return false
	if actor.global_position.distance_to(snode.global_position) > 12.5:
		return false
	if _active_shrine_channels.has(actor_id):
		return false
	if actor.life_state == Combatant.LifeState.MOUNTED:
		actor.try_toggle_mount(false)

	var lbl := "%s กำลังรับพร %s..." % [String(sp["icon"]), String(sp["title"])]
	_active_shrine_channels[actor_id] = {
		"shrine_id": shrine_id,
		"node": snode,
		"start_pos": actor.global_position,
		"last_hp": actor.hp,
		"last_armor": actor.armor,
		"last_fire_cd": actor.fire_cd,
		"last_combat_cd": actor.combat_ab_cd
	}
	_apply_shrine_channel_state_local(actor_id, REGIONAL_SHRINE_CHANNEL_TIME, REGIONAL_SHRINE_CHANNEL_TIME, lbl)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_shrine_channel_state.rpc(actor_id, REGIONAL_SHRINE_CHANNEL_TIME, REGIONAL_SHRINE_CHANNEL_TIME, lbl)
	AudioManager.play_sfx_3d(String(sp["sfx"]), snode.global_position + Vector3(0.0, 2.2, 0.0), -4.0)
	return true


func _cancel_regional_shrine_channel_authority(actor_id: int, reason_msg: String = "") -> void:
	if not _active_shrine_channels.has(actor_id):
		return
	_active_shrine_channels.erase(actor_id)
	_apply_shrine_channel_state_local(actor_id, 0.0, REGIONAL_SHRINE_CHANNEL_TIME, "")
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_shrine_channel_state.rpc(actor_id, 0.0, REGIONAL_SHRINE_CHANNEL_TIME, "")
	if not reason_msg.is_empty():
		var actor: Combatant = combatants.get(actor_id) as Combatant
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", reason_msg, Color(1.0, 0.66, 0.42))


func _apply_shrine_channel_state_local(actor_id: int, time_left: float, total_time: float, label: String) -> void:
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if not is_instance_valid(actor):
		return
	if "shrine_channel_left" in actor:
		actor.set("shrine_channel_left", maxf(0.0, time_left))
	if "shrine_channel_total" in actor:
		actor.set("shrine_channel_total", maxf(0.1, total_time))
	if "shrine_channel_label" in actor:
		actor.set("shrine_channel_label", label)


func _update_regional_shrines(delta: float) -> void:
	for sid_raw in _regional_shrine_cds.keys():
		var sid := String(sid_raw)
		var rem := float(_regional_shrine_cds[sid])
		if rem > 0.0:
			rem = maxf(0.0, rem - delta)
			_regional_shrine_cds[sid] = rem
			if sid == "frost_ward":
				_frost_shrine_cd = rem
			elif sid == "oasis_sunburst":
				_oasis_shrine_cd = rem
			elif sid == "caldera_ember":
				_caldera_shrine_cd = rem

	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		# Smooth client-side channel progress countdown for HUD bar
		for c_raw in combatants.values():
			var c := c_raw as Combatant
			if is_instance_valid(c) and "shrine_channel_left" in c:
				var cl := float(c.get("shrine_channel_left"))
				if cl > 0.0:
					c.set("shrine_channel_left", maxf(0.0, cl - delta))
		return

	for actor_id_raw in _active_shrine_channels.keys():
		var actor_id := int(actor_id_raw)
		var entry: Dictionary = _active_shrine_channels.get(actor_id, {})
		if entry.is_empty():
			continue
		var actor: Combatant = combatants.get(actor_id) as Combatant
		var sid := String(entry["shrine_id"])
		var snode: Node3D = entry["node"] as Node3D
		if not is_instance_valid(actor) or not is_instance_valid(snode) or actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
			_cancel_regional_shrine_channel_authority(actor_id)
			continue
		if not is_regional_shrine_ready(sid):
			_cancel_regional_shrine_channel_authority(actor_id, "⚠️ ศาลเจ้าถูกผู้เล่นอื่นยึดครองไปแล้ว!")
			continue
		var start_pos: Vector3 = entry["start_pos"]
		if actor.global_position.distance_to(start_pos) > REGIONAL_SHRINE_CANCEL_MOVE_DIST:
			_cancel_regional_shrine_channel_authority(actor_id, "⚠️ ยกเลิกการรับพร (เดินออกห่างเกิน 5.5 ม.)")
			continue
		if actor.hp < float(entry["last_hp"]) - 0.5 or actor.armor < float(entry["last_armor"]) - 0.5:
			_cancel_regional_shrine_channel_authority(actor_id, "⚠️ ยกเลิกการรับพร (ถูกโจมตี!)")
			continue
		if actor.fire_cd > float(entry["last_fire_cd"]) + 0.05 or actor.combat_ab_cd > float(entry["last_combat_cd"]) + 0.05:
			_cancel_regional_shrine_channel_authority(actor_id, "⚠️ ยกเลิกการรับพร (โจมตี/ใช้สกิล)")
			continue
		entry["last_hp"] = actor.hp
		entry["last_armor"] = actor.armor
		entry["last_fire_cd"] = actor.fire_cd
		entry["last_combat_cd"] = actor.combat_ab_cd

		var cur_left := float(actor.get("shrine_channel_left")) if "shrine_channel_left" in actor else 0.0
		cur_left = maxf(0.0, cur_left - delta)
		if "shrine_channel_left" in actor:
			actor.set("shrine_channel_left", cur_left)
		if cur_left <= 0.0:
			_active_shrine_channels.erase(actor_id)
			_apply_shrine_channel_state_local(actor_id, 0.0, REGIONAL_SHRINE_CHANNEL_TIME, "")
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_shrine_channel_state.rpc(actor_id, 0.0, REGIONAL_SHRINE_CHANNEL_TIME, "")
			try_claim_regional_shrine(actor, sid)


func try_claim_regional_shrine(c: Combatant, shrine_id: String) -> bool:
	var sp := get_regional_shrine_spec(shrine_id)
	var snode := get_regional_shrine_node(shrine_id)
	if not is_instance_valid(c) or sp.is_empty() or not is_instance_valid(snode):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or not is_regional_shrine_ready(shrine_id):
		return false
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		return false

	# Global Contested 60s Cooldown shared across ALL players!
	_regional_shrine_cds[shrine_id] = REGIONAL_SHRINE_GLOBAL_CD
	if shrine_id == "frost_ward":
		_frost_shrine_cd = REGIONAL_SHRINE_GLOBAL_CD
		frost_aegis_triggers += 1
	elif shrine_id == "oasis_sunburst":
		_oasis_shrine_cd = REGIONAL_SHRINE_GLOBAL_CD
		mirage_oasis_triggers += 1
	elif shrine_id == "caldera_ember":
		_caldera_shrine_cd = REGIONAL_SHRINE_GLOBAL_CD
		caldera_ember_triggers += 1

	# Cancel any competing channels on the same shrine
	for aid_raw in _active_shrine_channels.keys():
		var aid := int(aid_raw)
		if String(_active_shrine_channels[aid].get("shrine_id", "")) == shrine_id:
			_cancel_regional_shrine_channel_authority(aid)

	local_landmarks_visited += 1
	# 1-Slot Non-Stacking Utility Island Blessing (ZERO free Shards, ZERO free Overcharge, ZERO combat DR/RoF/Slow stacking!)
	var bless_dur := float(sp.get("blessing_dur", REGIONAL_SHRINE_BLESSING_DUR))
	if c.has_method("apply_island_blessing"):
		c.call("apply_island_blessing", shrine_id, bless_dur)
	else:
		if "island_blessing_id" in c:
			c.set("island_blessing_id", shrine_id)
		if "island_blessing_timer" in c:
			c.set("island_blessing_timer", bless_dur)
	if c.has_method("sync_meta_state_to_clients"):
		c.call("sync_meta_state_to_clients")
	c.emit_signal("stats_changed", c)

	# Duo Link strictly within <= 65.0m (14s utility blessing share)
	var duo_linked_id := 0
	var mate := get_alive_teammate(c.team_id, c.entity_id)
	if is_instance_valid(mate) and mate.global_position.distance_to(c.global_position) <= REGIONAL_SHRINE_DUO_RADIUS:
		if mate.has_method("apply_island_blessing"):
			mate.call("apply_island_blessing", shrine_id, REGIONAL_SHRINE_DUO_BLESSING_DUR)
		else:
			if "island_blessing_id" in mate:
				mate.set("island_blessing_id", shrine_id)
			if "island_blessing_timer" in mate:
				mate.set("island_blessing_timer", REGIONAL_SHRINE_DUO_BLESSING_DUR)
		if mate.has_method("sync_meta_state_to_clients"):
			mate.call("sync_meta_state_to_clients")
		mate.emit_signal("stats_changed", mate)
		duo_linked_id = mate.entity_id

	var spos := snode.global_position
	if NetworkManager.is_networked:
		_rpc_shrine_claimed.rpc(shrine_id, c.entity_id, duo_linked_id, spos)
	else:
		_apply_regional_shrine_claimed_local(shrine_id, c.entity_id, duo_linked_id, spos)
	advance_royal_contract(c.entity_id, "claim_shrine", 1.0)
	return true


func _apply_regional_shrine_claimed_local(shrine_id: String, claimer_id: int, duo_linked_id: int, shrine_pos: Vector3) -> void:
	_regional_shrine_cds[shrine_id] = REGIONAL_SHRINE_GLOBAL_CD
	if shrine_id == "frost_ward":
		_frost_shrine_cd = REGIONAL_SHRINE_GLOBAL_CD
	elif shrine_id == "oasis_sunburst":
		_oasis_shrine_cd = REGIONAL_SHRINE_GLOBAL_CD
	elif shrine_id == "caldera_ember":
		_caldera_shrine_cd = REGIONAL_SHRINE_GLOBAL_CD
	var sp := get_regional_shrine_spec(shrine_id)
	if sp.is_empty():
		return
	var bless_dur_s := int(round(float(sp.get("blessing_dur", REGIONAL_SHRINE_BLESSING_DUR))))
	var col: Color = sp["col"]
	var claimer: Combatant = combatants.get(claimer_id) as Combatant
	var fx_pos := claimer.global_position if is_instance_valid(claimer) else shrine_pos
	spawn_aoe_ring(fx_pos + Vector3(0.0, 0.35, 0.0), col, 8.2)
	_vfx_spawn_petal_motes(fx_pos + Vector3(0.0, 2.0, 0.0), col.lightened(0.25), 20, 3.8, 2.4, 1.25)
	AudioManager.play_sfx_3d(String(sp["sfx"]), shrine_pos + Vector3(0.0, 3.0, 0.0), -1.5)
	if claimer == local_player:
		local_shrines_claimed += 1
		AudioManager.play_sfx("shrine_blessing", -3.0)
	if duo_linked_id > 0:
		var mate: Combatant = combatants.get(duo_linked_id) as Combatant
		if is_instance_valid(mate):
			AudioManager.play_sfx_3d(String(sp["duo_sfx"]), mate.global_position + Vector3(0.0, 1.6, 0.0), -3.0)
			spawn_aoe_ring(mate.global_position + Vector3(0.0, 0.35, 0.0), col, 5.0)
			if hud != null:
				var cname := claimer.display_name if is_instance_valid(claimer) else "Hero"
				var sh_disp_l: String = String(sp.get("title_en", sp["title"])) if GameConfig.ui_language == "en" else String(sp["title"])
				hud.push_kill_feed(GameConfig.tr_keyed("%s Duo Shrine Link! %s shared %s with %s (14s • ≤65m)", "%s Duo Shrine Link! %s เชื่อมพร %s ให้ %s (14 วิ • ระยะ ≤65ม.)") % [String(sp["icon"]), cname, sh_disp_l, mate.display_name], col)
				if mate == local_player and hud.has_method("push_combat_popup"):
					hud.call("push_combat_popup", GameConfig.tr_keyed("%s Partner shared %s! (14s)", "%s รับพร %s จากคู่หู! (%s • 14 วิ)") % ([String(sp["icon"]), sh_disp_l] if GameConfig.ui_language == "en" else [String(sp["icon"]), String(sp["title"]), String(sp["blessing_short"])]), col)
	if claimer == local_player and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("%s %s Blessing! (%ds)", "%s พร%s! (%s • %d วิ)") % ([String(sp["icon"]), String(sp.get("title_en", sp["title"])), bless_dur_s] if GameConfig.ui_language == "en" else [String(sp["icon"]), String(sp["title"]), String(sp["blessing_short"]), bless_dur_s]), col)
	if hud != null:
		var cname2 := claimer.display_name if is_instance_valid(claimer) else "Hero"
		hud.push_kill_feed(GameConfig.tr_keyed("%s %s claimed %s! (60s shared CD)", "%s %s ยึดครอง%sแล้ว! (CD รวม 60 วิ)") % [String(sp["icon"]), cname2, String(sp.get("title_en", sp["title"])) if GameConfig.ui_language == "en" else String(sp["title"])], col)
		hud.refresh_world_status()


func try_claim_meadow_renewal_shrine(c: Combatant) -> bool:
	return try_claim_regional_shrine(c, "meadow_renewal")


func try_claim_sunstone_gale_shrine(c: Combatant) -> bool:
	return try_claim_regional_shrine(c, "autumn_gale")


func try_claim_caldera_shrine(c: Combatant) -> bool:
	return try_claim_regional_shrine(c, "caldera_ember")


# Round 78 + Round 108: Shared Data-Driven Sensory Mini-POI Trigger Table (aliased from WorldStaticTables)
const SENSORY_MINI_POIS := WorldStaticTables.SENSORY_MINI_POIS
var sensory_mini_poi_triggers: int = 0
var _onsen_cozy_chime_cd: Dictionary = {}
const CATBUS_SCENIC_DURATION: float = 2.2
var _active_catbus_rides: Dictionary = {}


func get_sensory_mini_poi_node(poi_id: String, ref_pos: Vector3 = Vector3.ZERO) -> Node3D:
	if world_builder == null or not SENSORY_MINI_POIS.has(poi_id):
		return null
	var prop_name: String = String(SENSORY_MINI_POIS[poi_id].get("wb_prop", ""))
	if prop_name.is_empty() or not (prop_name in world_builder):
		return null
	var raw: Variant = world_builder.get(prop_name)
	if raw is Node3D and is_instance_valid(raw):
		return raw as Node3D
	if raw is Array:
		var best_nd: Node3D = null
		var best_d2 := INF
		for item in (raw as Array):
			if item is Node3D and is_instance_valid(item):
				var nd := item as Node3D
				var d2 := ref_pos.distance_squared_to(nd.global_position)
				if d2 < best_d2:
					best_d2 = d2
					best_nd = nd
		return best_nd
	return null


func trigger_sensory_mini_poi(c: Combatant, poi_id: String) -> Dictionary:
	if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
		return {"ok": false}
	if not SENSORY_MINI_POIS.has(poi_id):
		return {"ok": false}
	var spec: Dictionary = SENSORY_MINI_POIS[poi_id]
	var nd := get_sensory_mini_poi_node(poi_id, c.global_position)
	var pos := nd.global_position if is_instance_valid(nd) else c.global_position
	var sfx_name := String(spec.get("sfx", "shrine_blessing"))
	var vfx_style := String(spec.get("vfx_style", "sparkle"))
	var col: Color = spec.get("color", Color(1.0, 0.92, 0.64))
	AudioManager.play_sfx_3d(sfx_name, pos + Vector3(0.0, 2.0, 0.0), -4.5)
	var mote_cnt := 10 if vfx_style == "petals" else (8 if vfx_style == "steam" else 12)
	var rise_h := 2.4 if vfx_style == "steam" else 1.8
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.5, 0.0), col, mote_cnt, 2.6, rise_h, 1.15)
	sensory_mini_poi_triggers += 1
	if c == local_player:
		_apply_explorer_stamp_local(poi_id, spec, col)
	elif NetworkManager.is_networked and multiplayer.is_server() and c.entity_id > 1 and (c.entity_id in multiplayer.get_peers()):
		_rpc_explorer_stamp_awarded.rpc_id(c.entity_id, c.entity_id, poi_id)
	return {"ok": true, "poi_id": poi_id, "sfx": sfx_name, "vfx_style": vfx_style, "stat_bloat": false}


func _apply_explorer_stamp_local(poi_id: String, spec: Dictionary, col: Color) -> void:
	_cfs().apply_explorer_stamp_local(poi_id, spec, col)


@rpc("authority", "call_remote", "reliable")
func _rpc_explorer_stamp_awarded(actor_id: int, poi_id: String) -> void:
	if local_player == null or local_player.entity_id != actor_id or not SENSORY_MINI_POIS.has(poi_id):
		return
	var spec: Dictionary = SENSORY_MINI_POIS[poi_id]
	_apply_explorer_stamp_local(poi_id, spec, spec.get("color", Color(1.0, 0.92, 0.64)))


@rpc("authority", "call_remote", "reliable")
func _rpc_catbus_scenic_glide_fx(actor_id: int, start_pos: Vector3, end_pos: Vector3, duration: float) -> void:
	var c_raw: Variant = combatants.get(actor_id)
	var actor: Combatant = c_raw as Combatant if (c_raw is Combatant and is_instance_valid(c_raw)) else null
	spawn_aoe_ring(start_pos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.84, 0.32), 3.6)
	AudioManager.play_sfx_3d("catbus_scenic_gallop", start_pos, -2.0)
	_vfx_spawn_petal_motes(start_pos + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.88, 0.42), 14, 2.4, 2.0, 1.0)
	if actor != null:
		actor.catbus_transit_invuln = true
		_active_catbus_rides[actor_id] = {"actor": actor, "start_pos": start_pos, "end_pos": end_pos, "elapsed": 0.0, "duration": maxf(0.2, duration), "trail_cd": 0.0}
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", "🚌 Boarding Catbus Scenic Glide (2.2s)!" if GameConfig.ui_language == "en" else "🚌 รถเมล์แมวป่ากำลังพาเหินชมวิวสู่ป้ายปลายทาง (2.2 วิ)!", Color(1.0, 0.90, 0.44))


func _discover_scenic_mini_poi(c: Combatant, lid: String, title_en: String, title_th: String, sfx_name: String, pos: Vector3) -> bool:
	if SENSORY_MINI_POIS.has(lid):
		return bool(trigger_sensory_mini_poi(c, lid).get("ok", false))
	if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
		return false
	AudioManager.play_sfx_3d(sfx_name, pos + Vector3(0.0, 2.0, 0.0), -4.5)
	if c == local_player:
		_mark_landmark_visited(lid, title_en, title_th, true)
	return true


func try_grant_bakery_pastry_buff(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "seaside_bakery").get("ok", false))


func try_grant_bathhouse_blessing(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "bathhouse_arch").get("ok", false))


func is_in_catbus_scenic_ride(entity_id: int) -> bool:
	return _active_catbus_rides.has(entity_id)


func update_active_catbus_rides(delta: float) -> void:
	if _active_catbus_rides.is_empty():
		return
	var finished_ids: Array = []
	for eid in _active_catbus_rides.keys():
		var ride: Dictionary = _active_catbus_rides[eid]
		var actor: Combatant = ride.get("actor") as Combatant
		if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
			finished_ids.append(eid)
			continue
		var elapsed: float = float(ride["elapsed"]) + delta
		var dur: float = maxf(0.1, float(ride["duration"]))
		var t: float = clampf(elapsed / dur, 0.0, 1.0)
		var smooth_t: float = t * t * (3.0 - 2.0 * t)
		var sp: Vector3 = ride["start_pos"] as Vector3
		var ep: Vector3 = ride["end_pos"] as Vector3
		var cur_p: Vector3 = sp.lerp(ep, smooth_t)
		var arc_h: float = sin(smooth_t * PI) * 8.5
		var terrain_floor: float = TerrainMath.get_height(cur_p.x, cur_p.z) + 1.8
		cur_p.y = maxf(cur_p.y + arc_h, terrain_floor if t < 0.92 else ep.y)
		var to_end: Vector3 = ep - sp
		actor.global_position = cur_p
		actor.velocity = Vector3.ZERO
		actor._visual_yaw = atan2(to_end.x, to_end.z)
		var trail_cd: float = float(ride.get("trail_cd", 0.0)) - delta
		if trail_cd <= 0.0:
			trail_cd = 0.18
			_vfx_spawn_petal_motes(cur_p + Vector3(0.0, 0.8, 0.0), Color(1.0, 0.86, 0.36), 5, 1.4, 1.1, 0.65)
		ride["elapsed"] = elapsed
		ride["trail_cd"] = trail_cd
		if t >= 1.0:
			actor.global_position = ep
			actor.velocity = Vector3.ZERO
			actor.catbus_transit_invuln = false
			spawn_aoe_ring(ep + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.88, 0.36), 4.0)
			AudioManager.play_sfx_3d("catbus_express_horn", ep, -2.5)
			_vfx_spawn_petal_motes(ep + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.86, 0.34), 12, 2.2, 1.8, 1.0)
			actor.emit_signal("stats_changed", actor)
			if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", "🚌 Arrived via Catbus Scenic Express!" if GameConfig.ui_language == "en" else "🚌 รถเมล์แมวป่าพาส่งถึงป้ายปลายทางแล้ว!", Color(1.0, 0.88, 0.42))
			finished_ids.append(eid)
	for fid in finished_ids:
		_active_catbus_rides.erase(fid)


func try_ride_catbus_express(c: Combatant, teleport_across: bool = false, scenic_dash: bool = false) -> bool:
	if world_builder == null or world_builder.catbus_stops.is_empty() or not is_instance_valid(c):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or not teleport_across:
		return false
	if _active_catbus_rides.has(c.entity_id):
		return false
	if _is_landmark_on_cd("catbus", c):
		return false
	var nearest_idx := -1
	var best_d := 64.0
	for si in range(world_builder.catbus_stops.size()):
		var nd: Node3D = world_builder.catbus_stops[si]
		if is_instance_valid(nd):
			var d := c.global_position.distance_to(nd.global_position)
			if d < best_d:
				best_d = d
				nearest_idx = si
	if nearest_idx < 0 or best_d > 7.5:
		return false
	_set_landmark_cd("catbus", c, 16.0)
	if c == local_player:
		_catbus_cd = 16.0
	if world_builder.catbus_stops.size() >= 2:
		var dest_idx := (nearest_idx + 1) % world_builder.catbus_stops.size()
		var dest_stop: Node3D = world_builder.catbus_stops[dest_idx]
		if is_instance_valid(dest_stop):
			var dest_pos: Vector3 = dest_stop.global_position + Vector3(0.0, 0.35, 3.2)
			spawn_aoe_ring(c.global_position + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.84, 0.32), 3.6)
			if scenic_dash:
				c.catbus_transit_invuln = true
				_active_catbus_rides[c.entity_id] = {"actor": c, "start_pos": c.global_position, "end_pos": dest_pos, "elapsed": 0.0, "duration": CATBUS_SCENIC_DURATION, "trail_cd": 0.0}
				AudioManager.play_sfx_3d("catbus_scenic_gallop", c.global_position, -2.0)
				_vfx_spawn_petal_motes(c.global_position + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.88, 0.42), 14, 2.4, 2.0, 1.0)
				if NetworkManager.is_networked and multiplayer.is_server():
					_rpc_catbus_scenic_glide_fx.rpc(c.entity_id, c.global_position, dest_pos, CATBUS_SCENIC_DURATION)
				if c == local_player and hud != null and hud.has_method("push_combat_popup"):
					hud.call("push_combat_popup", "🚌 Boarding Catbus Scenic Glide (2.2s)!" if GameConfig.ui_language == "en" else "🚌 รถเมล์แมวป่ากำลังพาเหินชมวิวสู่ป้ายปลายทาง (2.2 วิ)!", Color(1.0, 0.90, 0.44))
				return true
			c.global_position = dest_pos
			spawn_aoe_ring(c.global_position + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.88, 0.36), 4.0)
	c.emit_signal("stats_changed", c)
	AudioManager.play_sfx_3d("catbus_express_horn", c.global_position, -2.5)
	_vfx_spawn_petal_motes(c.global_position + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.86, 0.34), 12, 2.2, 1.8, 1.0)
	if c == local_player and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", "🚌 Arrived via Catbus Express!" if GameConfig.ui_language == "en" else "🚌 รถเมล์แมวป่าพาส่งถึงป้ายปลายทางแล้ว!", Color(1.0, 0.88, 0.42))
	return true


func try_claim_laputa_shrine(c: Combatant) -> bool:
	return try_claim_regional_shrine(c, "autumn_gale")


func get_weather_speed_mult() -> float:
	var meta: Dictionary = DYNAMIC_WEATHER_META.get(current_weather_id, {})
	return float(meta.get("speed_mult", 1.0))


func get_weather_jump_mult() -> float:
	var meta: Dictionary = DYNAMIC_WEATHER_META.get(current_weather_id, {})
	return float(meta.get("jump_mult", 1.0))


func get_weather_cd_mult() -> float:
	var meta: Dictionary = DYNAMIC_WEATHER_META.get(current_weather_id, {})
	return float(meta.get("cd_mult", 1.0))


func _resolve_weather_synergy_for_id(wid: String) -> Dictionary:
	match wid:
		"sakura_breeze":
			return {"weather_id": wid, "boosted_element": "gale", "mult": 1.15, "label_th": "🌸 ซากุระเสริมธาตุลม +15%"}
		"golden_updraft":
			return {"weather_id": wid, "boosted_element": "ember", "mult": 1.15, "label_th": "☀️ ลมทองเสริมธาตุไฟ +15%"}
		"mist_veil", "alpine_snow_drift":
			return {"weather_id": wid, "boosted_element": "frost", "mult": 1.15, "label_th": "❄️ หมอกเย็นเสริมธาตุน้ำแข็ง +15%"}
		"starlight_shower":
			return {"weather_id": wid, "boosted_element": "starlight", "mult": 1.15, "label_th": "✨ ดาวตกเสริมธาตุดารา +15%"}
		"golden_gust":
			return {"weather_id": wid, "boosted_element": "gale", "mult": 1.15, "label_th": "🌬️ ลมทองคำเสริมธาตุลม +15%"}
		"starlight_petals":
			return {"weather_id": wid, "boosted_element": "starlight", "mult": 1.15, "label_th": "✨ กลีบดาวเสริมธาตุดารา +15%"}
		"konpeito_starfall":
			return {"weather_id": wid, "boosted_element": "starlight", "mult": 1.15, "label_th": "☄️ คอนเปโตะเสริมธาตุดารา +15%"}
	return {}


func get_weather_elemental_synergy() -> Dictionary:
	if not current_weather_id.is_empty() and current_weather_id != "clear":
		var dyn_syn := _resolve_weather_synergy_for_id(current_weather_id)
		if not dyn_syn.is_empty():
			return dyn_syn
	return {"weather_id": "", "boosted_element": "", "mult": 1.0, "label_th": ""}


func _can_use_practice_sandbox() -> bool:
	return _psc().can_use_practice_sandbox()


func sandbox_switch_player_class(new_class_id: String) -> bool:
	return _psc().sandbox_switch_player_class(new_class_id)


func sandbox_cycle_player_weapon_tier() -> Dictionary:
	return _psc().sandbox_cycle_player_weapon_tier()


func sandbox_refill_power() -> bool:
	return _psc().sandbox_refill_power()


func sandbox_cycle_time_of_day() -> String:
	return _psc().sandbox_cycle_time_of_day()


func sandbox_cycle_weather() -> String:
	return _psc().sandbox_cycle_weather()


func sandbox_toggle_sparring_bot() -> Dictionary:
	return _psc().sandbox_toggle_sparring_bot()


func trigger_weather_event_authority(weather_id: String = "") -> String:
	# Round 78: Unified single weather controller — routes cleanly through set_dynamic_weather!
	var chosen := weather_id.strip_edges().to_lower()
	if chosen.is_empty():
		_dynamic_weather_idx = (_dynamic_weather_idx + 1) % DYNAMIC_WEATHER_CYCLE.size()
		chosen = String(DYNAMIC_WEATHER_CYCLE[_dynamic_weather_idx])
	if not DYNAMIC_WEATHER_META.has(chosen):
		chosen = "clear"
	set_dynamic_weather(chosen)
	return current_weather_id


func set_dynamic_weather(weather_id: String) -> void:
	var chosen := weather_id if DYNAMIC_WEATHER_META.has(weather_id) else "clear"
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_weather_state.rpc(chosen, GameConfig.time_of_day)
	else:
		_apply_dynamic_weather_local(chosen)


@rpc("authority", "call_local", "reliable")
func _rpc_sync_weather_state(weather_id: String, tod_id: String = "") -> void:
	if not tod_id.is_empty() and tod_id != GameConfig.time_of_day and world_builder != null and world_builder.has_method("apply_time_of_day_live"):
		GameConfig.time_of_day = tod_id
		world_builder.call("apply_time_of_day_live", tod_id, 2.5)
	_apply_dynamic_weather_local(weather_id)


func _apply_dynamic_weather_local(weather_id: String) -> void:
	var norm_wid: String = "alpine_snow_drift" if weather_id == "snow" else weather_id
	var wid := norm_wid if DYNAMIC_WEATHER_META.has(norm_wid) else "clear"
	var changed := (wid != current_weather_id)
	current_weather_id = wid
	var meta: Dictionary = DYNAMIC_WEATHER_META[wid]
	weather_name_thai = String(meta["thai"])
	weather_timer = 35.0 if GameConfig.match_pace == "blitz" else 75.0
	var idx_f := DYNAMIC_WEATHER_CYCLE.find(wid)
	if idx_f >= 0:
		_dynamic_weather_idx = idx_f
	_dynamic_weather_vfx_accum = 0.0
	_dynamic_weather_comfort_accum = 0.0
	var glider_mult := float(meta["glider_mult"])
	for c_raw in combatants.values():
		var cc := c_raw as Combatant
		if is_instance_valid(cc):
			if cc.has_method("set_weather_glider_mult"):
				cc.call("set_weather_glider_mult", glider_mult)
			elif "weather_glider_mult" in cc:
				cc.set("weather_glider_mult", glider_mult)
	if world_builder != null and world_builder.has_method("apply_weather_atmosphere"):
		world_builder.call("apply_weather_atmosphere", wid, 1.2)
	if changed:
		var sfx_name := "weather_sakura_breeze" if wid == "sakura_breeze" else ("weather_golden_updraft" if wid == "golden_updraft" else "weather_wind_shift")
		AudioManager.play_sfx(sfx_name, -3.5)
		var wcol: Color = meta["col"]
		if is_instance_valid(local_player) and wid != "clear":
			_vfx_spawn_petal_motes(local_player.global_position + Vector3(0.0, 2.4, 0.0), wcol, 14, 5.4, 2.2, 1.35)
		if hud != null:
			if hud.has_method("push_combat_popup"):
				var is_en_w := (GameConfig.ui_language == "en")
				var en_wnames := {"clear": "Clear Skies", "golden_gust": "Golden Gust", "sakura_breeze": "Sakura Breeze", "mist_veil": "Mist Veil", "starlight_petals": "Starlight Petals", "konpeito_starfall": "Konpeito Starfall", "golden_updraft": "Golden Updraft", "alpine_snow_drift": "Alpine Snowfall", "starlight_shower": "Starlight Shower"}
				var w_disp := String(en_wnames.get(wid, wid.capitalize())) if is_en_w else weather_name_thai
				var extra := ""
				match wid:
					"golden_gust":
						extra = " (Glider +20% Speed!)" if is_en_w else " (เครื่องร่อนไว +20%!)"
					"sakura_breeze":
						extra = " (+14% Speed • +12 HP/s)" if is_en_w else " (+14% ไว • ฟื้น +12 HP/วิ)"
					"golden_updraft":
						extra = " (+28% Jump • Faster Move CD)" if is_en_w else " (+28% โดดสูง • รีเฟรชสกิลเคลื่อนที่ไวขึ้น)"
					"mist_veil", "alpine_snow_drift":
						extra = " (Frost Veil • Frost +15%)" if is_en_w else " (หมอกเย็นปกคลุม • ธาตุน้ำแข็ง +15%)"
					"starlight_petals", "starlight_shower":
						extra = " (Soothing Starlight Outside Storm)" if is_en_w else " (ละอองดาวอุ่นใจนอกพายุ)"
					"konpeito_starfall":
						extra = " (Collect Star Crystals for Shards & Mythics!)" if is_en_w else " (เก็บผลึกดาวรับ Shards & อาวุธตำนาน!)"
				hud.call("push_combat_popup", ("%s Weather Shift: %s%s" if is_en_w else "%s สภาพอากาศเปลี่ยน: %s%s") % [String(meta["icon"]), w_disp, extra], wcol)
			hud.refresh_world_status()
		if wid != "clear":
			var is_en_wf := (GameConfig.ui_language == "en")
			var en_wf := {"golden_gust": "Golden Gust", "sakura_breeze": "Sakura Breeze", "mist_veil": "Mist Veil", "starlight_petals": "Starlight Petals", "konpeito_starfall": "Konpeito Starfall", "golden_updraft": "Golden Updraft", "alpine_snow_drift": "Alpine Snowfall", "starlight_shower": "Starlight Shower"}
			_push_feed_all(("%s Weather: %s blankets the island!" % [String(meta["icon"]), String(en_wf.get(wid, wid))]) if is_en_wf else ("%s อากาศเปลี่ยน: %sปกคลุมเกาะ!" % [String(meta["icon"]), weather_name_thai]))
	elif hud != null:
		hud.refresh_world_status()


func _update_weather_events(delta: float) -> void:
	if events_director != null:
		events_director.process_weather_effects(delta)


func try_ring_wind_pavilion(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "wind_pavilion").get("ok", false))


func try_launch_airship_updraft(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "airship_dock").get("ok", false))


static func get_class_recommended_scroll(cls_id: String) -> String:
	match cls_id:
		"warrior":
			return "river_scroll"
		"mage":
			return "star_scroll"
		"hunter":
			return "gale_scroll"
		"assassin":
			return "flame_scroll"
		_:
			return "flame_scroll"


func try_harvest_herb_greenhouse(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "herb_greenhouse").get("ok", false))


func try_ring_train_station(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "train_station").get("ok", false))


func try_cross_spirit_bridge(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "spirit_bridge").get("ok", false))


func trigger_spirit_express_docking_authority() -> bool:
	if world_builder == null or not is_instance_valid(world_builder.spirit_express_train_node):
		return false
	var st_ang := atan2(world_builder.clockwork_station_node.position.z, world_builder.clockwork_station_node.position.x) if is_instance_valid(world_builder.clockwork_station_node) else atan2(34.0, -104.0)
	world_builder.spirit_express_angle = st_ang
	world_builder.update_spirit_express_pose(st_ang)
	world_builder.spirit_express_docked = true
	_express_dock_timer = 18.0
	_express_ticket_claimed = false
	var tpos := world_builder.spirit_express_train_node.global_position
	spawn_aoe_ring(tpos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.86, 0.34), 8.2)
	_vfx_spawn_petal_motes(tpos + Vector3(0.0, 2.2, 0.0), Color(1.0, 0.90, 0.46), 18, 4.2, 2.4, 1.3)
	AudioManager.play_sfx("train_whistle", -3.0)
	AudioManager.play_sfx_3d("train_chug_arrive", tpos + Vector3(0.0, 1.8, 0.0), -2.0)
	_push_feed_all(GameConfig.tr_keyed("🚂 Spirit Express arrived at Clockwork Station! Claim a special ticket in 18s!", "🚂 ขบวนรถไฟวิญญาณเทียบชานชาลาสถานีไขลานแล้ว! รีบรับตั๋วพิเศษใน 18 วิ!"))
	if hud != null:
		hud.refresh_world_status()
	return true


# Round 79: Rule of 3 BR Macro Gating — Cozy vending stalls/gimmicks stay active ONLY in Cozy Tour ("explore")!
func is_cozy_vending_enabled() -> bool:
	return GameConfig.match_pace == "explore"


func get_all_world_bosses() -> Array[WorldBoss]:
	var res: Array[WorldBoss] = []
	for wb_raw in [world_boss, world_boss_2, world_boss_magma, world_boss_frost_wyrm, world_boss_sun_sphinx, dynamic_phase3_boss]:
		if is_instance_valid(wb_raw) and wb_raw is WorldBoss:
			res.append(wb_raw as WorldBoss)
	return res


func try_claim_spirit_express_ticket(c: Combatant) -> bool:
	if not is_cozy_vending_enabled():
		return false
	if world_builder == null or not is_instance_valid(world_builder.spirit_express_train_node) or not is_instance_valid(c):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or not world_builder.spirit_express_docked or _express_ticket_claimed:
		return false
	_express_ticket_claimed = true
	spirit_express_tickets_claimed += 1
	local_landmarks_visited += 1
	var gained_s := c.add_shards(70)
	c.hp = minf(c.max_hp, c.hp + 140.0)
	c.armor = minf(c.max_armor, c.armor + 140.0)
	c.gale_haste_timer = maxf(c.gale_haste_timer, 10.0)
	c.add_overcharge(30.0, "spirit_express")
	c.sync_inventory_now()
	var tpos := world_builder.spirit_express_train_node.global_position
	# Drop 1 Epic/Legendary Express Cargo Orb right beside the station boarding platform!
	_spawn_pickup_authority(tpos + Vector3(3.6, 0.35, -2.4), "weapon", c.get_weapon_class(), 2, 1)
	spawn_aoe_ring(c.global_position + Vector3(0.0, 0.32, 0.0), Color(1.0, 0.88, 0.36), 6.8)
	_vfx_spawn_petal_motes(c.global_position + Vector3(0.0, 1.8, 0.0), Color(1.0, 0.92, 0.48), 18, 3.2, 2.0, 1.2)
	AudioManager.play_sfx_3d("spirit_ticket_claim", tpos + Vector3(0.0, 2.0, 0.0), -1.5)
	# Duo Co-op Express Synergy: share ticket blessing with alive partner anywhere on the island!
	var mate := get_alive_teammate(c.team_id, c.entity_id)
	if is_instance_valid(mate):
		mate.hp = minf(mate.max_hp, mate.hp + 100.0)
		mate.armor = minf(mate.max_armor, mate.armor + 100.0)
		mate.add_overcharge(20.0, "duo_express")
		mate.emit_signal("stats_changed", mate)
		if hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("🎫 Duo Express Synergy! %s shared Express Ticket blessing with %s (+100 HP/Armor & +20%% Overcharge)", "🎫 Duo Express Synergy! %s แบ่งพรตั๋วรถไฟให้ %s (+100 HP/เกราะ & +20%% Overcharge)") % [c.display_name, mate.display_name], Color(1.0, 0.88, 0.38))
	if c == local_player and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🎫 Spirit Express Ticket Claimed! (+%d Shards • +140 HP/Armor • +30%% Overcharge)", "🎫 รับตั๋วรถไฟวิญญาณ Spirit Express! (+%d Shards • +140 HP/เกราะ • +30%% Overcharge)") % gained_s, Color(1.0, 0.90, 0.40))
	if hud != null:
		hud.refresh_world_status()
	return true


func try_visit_seaplane_cove(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "seaplane_cove").get("ok", false))


func trigger_tidal_treasure_drift_authority(spot_idx: int = -1) -> bool:
	if world_builder == null or not is_instance_valid(world_builder.tidal_treasure_node):
		return false
	if world_builder.tidal_treasure_spots.is_empty():
		return false
	var chosen_idx := 0
	if spot_idx >= 0:
		chosen_idx = clampi(spot_idx, 0, world_builder.tidal_treasure_spots.size() - 1)
	else:
		var safe_spots: Array[int] = []
		for si in range(world_builder.tidal_treasure_spots.size()):
			var sp: Vector3 = world_builder.tidal_treasure_spots[si]
			if not is_pos_in_storm(sp):
				safe_spots.append(si)
		if not safe_spots.is_empty():
			chosen_idx = safe_spots[randi() % safe_spots.size()]
		else:
			chosen_idx = randi() % world_builder.tidal_treasure_spots.size()
	var spot: Vector3 = world_builder.tidal_treasure_spots[chosen_idx]
	world_builder.tidal_treasure_node.position = spot
	world_builder._tidal_base_y = spot.y
	world_builder.tidal_treasure_node.visible = true
	world_builder.tidal_treasure_active = true
	_tidal_drift_timer = 26.0
	spawn_aoe_ring(spot + Vector3(0.0, 0.35, 0.0), Color(0.28, 0.96, 1.0), 7.8)
	_vfx_spawn_petal_motes(spot + Vector3(0.0, 1.8, 0.0), Color(0.44, 0.98, 1.0), 18, 3.6, 2.2, 1.25)
	AudioManager.play_sfx("tidal_chest_washup", -2.5)
	AudioManager.play_sfx_3d("harbor_bell_chime", spot + Vector3(0.0, 2.0, 0.0), -2.0)
	_push_feed_all(GameConfig.tr_keyed("💎 Tidal Treasure washed ashore! Open it before the tide recedes in 26s!", "💎 หีบสมบัติลอยทะเลเกยชายฝั่งแล้ว! รีบเปิดรับสมบัติก่อนคลื่นพัดกลับใน 26 วิ!"))
	if hud != null:
		hud.refresh_world_status()
	return true


func try_claim_tidal_treasure(c: Combatant) -> bool:
	if not is_cozy_vending_enabled():
		return false
	if world_builder == null or not is_instance_valid(world_builder.tidal_treasure_node) or not is_instance_valid(c):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or not world_builder.tidal_treasure_active:
		return false
	var cpos := world_builder.tidal_treasure_node.global_position
	world_builder.tidal_treasure_active = false
	world_builder.tidal_treasure_node.visible = false
	_tidal_drift_timer = 0.0
	_tidal_next_drift_cd = 72.0 if (GameConfig.match_pace == "standard") else 44.0
	tidal_treasures_claimed += 1
	local_landmarks_visited += 1
	var gained_s := c.add_shards(85)
	c.hp = minf(c.max_hp, c.hp + 160.0)
	c.armor = minf(c.max_armor, c.armor + 160.0)
	c.gale_haste_timer = maxf(c.gale_haste_timer, 12.0)
	c.add_overcharge(35.0, "tidal_treasure")
	c.sync_inventory_now()
	var drop_rarity := 3 if tidal_treasures_claimed >= 2 else 2
	_spawn_pickup_authority(cpos + Vector3(2.8, 0.45, -2.2), "weapon", c.get_weapon_class(), drop_rarity, 1)
	spawn_aoe_ring(c.global_position + Vector3(0.0, 0.32, 0.0), Color(0.30, 0.96, 1.0), 7.2)
	_vfx_spawn_petal_motes(c.global_position + Vector3(0.0, 1.8, 0.0), Color(1.0, 0.86, 0.40), 20, 3.4, 2.2, 1.2)
	AudioManager.play_sfx_3d("tidal_treasure_open", cpos + Vector3(0.0, 1.6, 0.0), -1.5)
	AudioManager.play_sfx("sea_bubble_pop", -4.5)
	if spirit_transit_service != null:
		spirit_transit_service.record_tidal_pearl_claim(c, GameConfig.ui_language == "en", hud, match_timeline, _match_elapsed)
	# Duo Co-op Tidal Blessing: share coastal treasure vigor with alive partner anywhere on the island!
	var mate := get_alive_teammate(c.team_id, c.entity_id)
	if is_instance_valid(mate):
		mate.hp = minf(mate.max_hp, mate.hp + 100.0)
		mate.armor = minf(mate.max_armor, mate.armor + 100.0)
		mate.add_overcharge(20.0, "duo_tidal")
		mate.emit_signal("stats_changed", mate)
		if hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("💎 Duo Tidal Blessing! %s shared sea treasure with %s (+100 HP/Armor & +20%% Overcharge)", "💎 Duo Tidal Blessing! %s แบ่งสมบัติทะเลให้ %s (+100 HP/เกราะ & +20%% Overcharge)") % [c.display_name, mate.display_name], Color(0.36, 0.96, 1.0))
	if c == local_player and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("💎 Tidal Treasure Opened! (+%d Shards • +160 HP/Armor • +35%% OC • 12s Haste)", "💎 เปิดหีบสมบัติลอยทะเล! (+%d Shards • +160 HP/เกราะ • +35%% Overcharge • วิ่งไว 12 วิ)") % gained_s, Color(0.38, 0.98, 1.0))
	if hud != null:
		hud.refresh_world_status()
	return true


func try_visit_coastal_boathouse(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "boathouse").get("ok", false))


func try_ring_antique_clock(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "antique_shop").get("ok", false))


func try_trigger_sunflower_pollen(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "sunflower_mill").get("ok", false))


func try_invoke_moon_shrine(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "moon_shrine").get("ok", false))


func try_enter_marsh_house_mist(c: Combatant) -> bool:
	return bool(trigger_sensory_mini_poi(c, "marsh_house").get("ok", false))


func try_launch_paper_plane_beacon(c: Combatant) -> bool:
	var disc_ok: bool = bool(trigger_sensory_mini_poi(c, "paper_obs").get("ok", false))
	if is_instance_valid(c) and (not NetworkManager.is_networked or multiplayer.is_server()):
		claim_storm_forecast_authority(c, "หอดูดาวเครื่องบินกระดาษ", false)
	return disc_ok


func try_claim_alpine_frost_shrine(c: Combatant) -> bool:
	return try_claim_regional_shrine(c, "frost_ward")


func try_claim_desert_oasis_shrine(c: Combatant) -> bool:
	return try_claim_regional_shrine(c, "oasis_sunburst")


func trigger_balloon_supply_drop_authority(override_pos: Vector3 = Vector3.INF) -> bool:
	if world_builder == null or not is_instance_valid(world_builder.moon_parcel_node):
		return false
	var drop_xz := Vector2.ZERO
	if override_pos != Vector3.INF:
		drop_xz = Vector2(override_pos.x, override_pos.z)
	elif is_instance_valid(world_builder.starlight_balloon_node):
		drop_xz = Vector2(world_builder.starlight_balloon_node.global_position.x, world_builder.starlight_balloon_node.global_position.z)
	# Clamp parcel drop safely inside current storm circle & dry land
	var sc_c := storm_zone.center if storm_zone != null else Vector2.ZERO
	var sc_r := storm_zone.current_radius if storm_zone != null else 340.0
	var to_c := drop_xz - sc_c
	var max_r := maxf(18.0, sc_r * 0.72)
	if to_c.length() > max_r:
		drop_xz = sc_c + to_c.normalized() * max_r
	var gy := maxf(TerrainMath.get_height(drop_xz.x, drop_xz.y), GameConfig.WATER_LEVEL + 0.85)
	var land_pos := Vector3(drop_xz.x, gy + 0.08, drop_xz.y)
	world_builder.moon_parcel_landing_pos = land_pos
	world_builder.moon_parcel_active = true
	world_builder.moon_parcel_falling = (override_pos == Vector3.INF)
	world_builder.moon_parcel_node.position = land_pos + (Vector3(0.0, 22.0, 0.0) if world_builder.moon_parcel_falling else Vector3.ZERO)
	world_builder.moon_parcel_node.visible = true
	if is_instance_valid(world_builder._moon_parcel_chute):
		world_builder._moon_parcel_chute.visible = world_builder.moon_parcel_falling
	_moon_parcel_despawn_timer = 38.0
	_balloon_drop_cd = 48.0
	AudioManager.play_sfx("balloon_burner_whoosh", -3.0)
	AudioManager.play_sfx_3d("moon_parcel_drop", land_pos + Vector3(0.0, 8.0, 0.0), -1.0)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("🎈 Starlight Balloon dropped a Moon Parcel from the sky! Check the 🎁 icon on the map", "🎈 บอลลูนแสงจันทร์ Ghibli ปล่อยกล่องสมบัติแสงจันทร์ลงจากฟ้า! ดูไอคอน 🎁 บนแผนที่"), Color(1.0, 0.94, 0.56))
		hud.refresh_world_status()
	return true


func try_claim_moon_parcel(c: Combatant) -> bool:
	if not is_cozy_vending_enabled():
		return false
	if world_builder == null or not is_instance_valid(world_builder.moon_parcel_node) or not is_instance_valid(c):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or not world_builder.moon_parcel_active:
		return false
	var ppos := world_builder.moon_parcel_node.global_position
	world_builder.moon_parcel_active = false
	world_builder.moon_parcel_falling = false
	world_builder.moon_parcel_node.visible = false
	_moon_parcel_despawn_timer = 0.0
	_balloon_drop_cd = 46.0
	moon_parcels_claimed += 1
	local_landmarks_visited += 1
	var gained_s := c.add_shards(55)
	c.hp = minf(c.max_hp, c.hp + 130.0)
	c.armor = minf(c.max_armor, c.armor + 130.0)
	c.hp_potions = mini(5, c.hp_potions + 1)
	c.armor_potions = mini(5, c.armor_potions + 1)
	if c.weapon_rarity < 3:
		c.weapon_rarity += 1
		c._refresh_weapon_glow()
	c.lunar_gravity_timer = maxf(c.lunar_gravity_timer, 12.0)
	c.moonbeam_revive_timer = maxf(c.moonbeam_revive_timer, 16.0)
	c.add_overcharge(30.0, "moon_parcel")
	c.sync_inventory_now()
	spawn_aoe_ring(ppos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.92, 0.44), 8.5)
	_vfx_spawn_petal_motes(ppos + Vector3(0.0, 2.2, 0.0), Color(1.0, 0.94, 0.56), 24, 4.0, 2.8, 1.35)
	AudioManager.play_sfx_3d("baron_cane_chime", ppos + Vector3(0.0, 1.6, 0.0), -1.0)
	AudioManager.play_sfx("lunar_gravity_float", -3.5)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("🎁 %s opened the Balloon Moon Parcel! (+%d Shards • Weapon Upgrade • 12s Low-Grav)", "🎁 %s เปิดกล่องสมบัติแสงจันทร์จากบอลลูน! (+%d Shards • อัปเกรดอาวุธ • โดดลอย 12 วิ)") % [c.display_name, gained_s], Color(1.0, 0.94, 0.56))
		if c == local_player and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🎁 Moon Parcel! (+130 HP/Armor • +%d Shards • +1 Pot • Weapon Up • 12s Low-Grav)", "🎁 กล่องสมบัติแสงจันทร์! (+130 HP/เกราะ • +%d Shards • +1 ยา • อัปอาวุธ • โดดลอย 12 วิ)") % gained_s, Color(1.0, 0.94, 0.52))
		hud.refresh_world_status()
	return true


func apply_overcharge_aoe_authority(caster: Combatant, center: Vector3, radius: float, dmg: float, kb_power: float, apply_slow: bool = false) -> int:
	if not is_instance_valid(caster):
		return 0
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state if (is_inside_tree() and get_world_3d() != null) else null
	var aoe_excludes: Array[RID] = _build_aoe_los_excludes()
	var hits := 0
	var hit_chicken := false
	for cid in combatants:
		var other: Variant = combatants[cid]
		if not (other is Combatant) or not is_instance_valid(other):
			continue
		var c := other as Combatant
		if c == caster or c.team_id == caster.team_id or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		var dist := c.global_position.distance_to(center)
		if dist <= radius:
			if space != null and not _has_aoe_line_of_sight(space, center, c, aoe_excludes):
				continue
			var push := c.global_position - center
			push.y = 0.0
			push = (push.normalized() if push.length_squared() > 0.01 else Vector3(1.0, 0.0, 0.0)) * kb_power
			hit_chicken = hit_chicken or (c.life_state == Combatant.LifeState.CHICKEN)
			c.apply_damage_authority(dmg, caster.entity_id, c.global_position + Vector3(0.0, 1.2, 0.0), push, false, true)
			if apply_slow:
				c.frost_slow_timer = maxf(c.frost_slow_timer, 3.5)
			hits += 1
	for wb_raw in get_all_world_bosses():
		if is_instance_valid(wb_raw) and wb_raw.is_alive:
			if wb_raw.global_position.distance_to(center) <= radius + 2.5 and wb_raw.has_method("apply_damage_authority"):
				wb_raw.call("apply_damage_authority", dmg * 1.15, caster.entity_id, wb_raw.global_position + Vector3(0.0, 2.0, 0.0))
				hits += 1
	if hits > 0:
		_send_hit_feedback(caster.entity_id, hit_chicken, true)
	return hits


func on_overcharge_triggered(caster: Combatant) -> void:
	if not is_instance_valid(caster):
		return
	var odef: Dictionary = GameConfig.CLASS_OVERCHARGES.get(caster.class_id, GameConfig.CLASS_OVERCHARGES["warrior"])
	_push_feed_all(GameConfig.tr_keyed("%s %s unleashed %s!", "%s %s ปลดปล่อยท่าไม้ตาย %s!") % [String(odef["icon"]), caster.display_name, String(odef.get("name", odef["thai"])) if GameConfig.ui_language == "en" else String(odef["thai"])])
	for cid in combatants:
		var other: Variant = combatants[cid]
		if other is BotController and is_instance_valid(other):
			var bc := other as BotController
			if bc != caster and bc.team_id != caster.team_id:
				bc.react_to_enemy_overcharge(caster.global_position)


func trigger_duo_harmony_combo(actor: Combatant, ally: Combatant) -> bool:
	if not is_instance_valid(actor) or not is_instance_valid(ally):
		return false
	if actor.team_id != ally.team_id or actor.entity_id == ally.entity_id:
		return false
	if actor.life_state == Combatant.LifeState.ELIMINATED or ally.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if _duo_harmony_cd > 0.0 or actor.global_position.distance_to(ally.global_position) > 28.0:
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_duo_harmony.rpc_id(1, actor.entity_id, ally.entity_id)
		return true
	_duo_harmony_cd = 45.0
	duo_harmony_count += 1
	if local_player != null and (actor == local_player or ally == local_player):
		local_duo_assists += 1
	for c in [actor, ally]:
		c.armor = minf(c.max_armor, c.armor + 100.0)
		c._speed_boost_timer = maxf(c._speed_boost_timer, 10.0)
		c.sync_inventory_now()
		spawn_aoe_ring(c.global_position + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.64, 0.80), 3.6)
		_vfx_spawn_petal_motes(c.global_position + Vector3(0.0, 1.6, 0.0), Color(1.0, 0.82, 0.44), 10, 2.2, 1.6, 1.0)
	AudioManager.play_sfx_3d("duo_harmony_chime", actor.global_position, -2.0)
	if (actor == local_player or ally == local_player) and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 DUO HARMONY COMBO! (+100 Armor & 10s Haste for both!)", "🤝 DUO HARMONY COMBO! (+100 เกราะ & วิ่งไว 10 วิ ทั้งคู่!)"), Color(1.0, 0.72, 0.84))
	_push_feed_all(GameConfig.tr_keyed("🤝 %s & %s synced Emotes! Duo Harmony (+100 Armor & Haste!)", "🤝 %s & %s ประสานท่า Emote! รับบัฟ Duo Harmony (+100 เกราะ & วิ่งไว!)") % [actor.display_name, ally.display_name])
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_duo_harmony_fx.rpc(actor.entity_id, ally.entity_id)
	return true


func get_duo_partner_for(actor: Combatant) -> Combatant:
	if not is_instance_valid(actor):
		return null
	for c_raw in combatants.values():
		if not (c_raw is Combatant) or not is_instance_valid(c_raw):
			continue
		var c: Combatant = c_raw as Combatant
		if c.entity_id != actor.entity_id and c.team_id == actor.team_id and c.life_state != Combatant.LifeState.ELIMINATED:
			return c
	return null


func _resolve_duo_pair_bonus(cls_a: String, cls_b: String) -> Dictionary:
	if cls_a == cls_b:
		return {"type": "tempo", "label": "จังหวะคู่ขนาน (-2 วิ CD)"}
	if cls_a == "warrior" or cls_b == "warrior":
		return {"type": "bastion", "label": "ปราการคู่หู (+150 เกราะ)"}
	return {"type": "precision", "label": "ศรแม่นยำ (+15% ความเร็วกระสุน)"}


func get_duo_synergy_state(actor: Combatant) -> Dictionary:
	var result: Dictionary = {
		"has_partner": false,
		"partner_alive": false,
		"dist": 999.0,
		"in_range": false,
		"ready": false,
		"active_timer": 0.0,
		"cd": 0.0,
		"pair_type": "",
		"pair_label": ""
	}
	if not is_instance_valid(actor):
		return result
	result["active_timer"] = maxf(0.0, actor.duo_resonance_timer)
	result["cd"] = maxf(0.0, actor.duo_resonance_cd)
	var any_partner: Combatant = null
	for c_raw in combatants.values():
		if not (c_raw is Combatant) or not is_instance_valid(c_raw):
			continue
		var c: Combatant = c_raw as Combatant
		if c.entity_id != actor.entity_id and c.team_id == actor.team_id:
			any_partner = c
			break
	if any_partner == null:
		return result
	result["has_partner"] = true
	var living_partner: Combatant = get_duo_partner_for(actor)
	var pair_info: Dictionary = _resolve_duo_pair_bonus(actor.class_id, any_partner.class_id)
	if actor.duo_resonance_timer > 0.0 and not actor.duo_resonance_pair_type.is_empty():
		result["pair_type"] = actor.duo_resonance_pair_type
		result["pair_label"] = actor.duo_resonance_pair_label
	else:
		result["pair_type"] = String(pair_info["type"])
		result["pair_label"] = String(pair_info["label"])
	if is_instance_valid(living_partner):
		result["partner_alive"] = true
		var dist_m: float = actor.global_position.distance_to(living_partner.global_position)
		result["dist"] = dist_m
		var in_rng: bool = dist_m <= DUO_SYNERGY_MAX_DIST
		result["in_range"] = in_rng
		result["ready"] = (
			actor.life_state == Combatant.LifeState.HUMAN
			and living_partner.life_state == Combatant.LifeState.HUMAN
			and in_rng
			and actor.duo_resonance_cd <= 0.0
			and actor.duo_resonance_timer <= 0.0
		)
	return result


func request_duo_synergy_resonance(actor: Combatant) -> bool:
	if not is_instance_valid(actor) or actor.life_state != Combatant.LifeState.HUMAN:
		return false
	var partner: Combatant = get_duo_partner_for(actor)
	if not is_instance_valid(partner):
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 No living partner available!", "🤝 ไม่มีคู่หูที่ยังมีชีวิตอยู่!"), Color(1.0, 0.72, 0.62))
		return false
	if partner.life_state != Combatant.LifeState.HUMAN:
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 Partner must be in Hero form to resonate!", "🤝 คู่หูต้องอยู่ในร่างฮีโร่เพื่อประสานพลัง!"), Color(1.0, 0.80, 0.56))
		return false
	if actor.duo_resonance_cd > 0.0:
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ Duo Resonance on cooldown (%ds)", "⏳ ประสานพลังคู่หูติดคูลดาวน์ (%d วิ)") % int(ceil(actor.duo_resonance_cd)), Color(1.0, 0.82, 0.52))
		return false
	var dist_m: float = actor.global_position.distance_to(partner.global_position)
	if dist_m > DUO_SYNERGY_MAX_DIST:
		if actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 Move closer to your partner! (%dm / 34m)", "🤝 เข้าใกล้คู่หูอีกนิด! (%dm / 34m)") % int(ceil(dist_m)), Color(1.0, 0.84, 0.56))
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_duo_synergy.rpc_id(1, actor.entity_id)
		return true
	return _execute_duo_synergy_authority(actor)


func _execute_duo_synergy_authority(actor: Combatant) -> bool:
	if not is_instance_valid(actor) or actor.life_state != Combatant.LifeState.HUMAN:
		return false
	var partner: Combatant = get_duo_partner_for(actor)
	if not is_instance_valid(partner) or partner.life_state != Combatant.LifeState.HUMAN:
		return false
	if actor.duo_resonance_cd > 0.0:
		return false
	if actor.global_position.distance_to(partner.global_position) > DUO_SYNERGY_MAX_DIST:
		return false
	var pair_info: Dictionary = _resolve_duo_pair_bonus(actor.class_id, partner.class_id)
	var pair_type: String = String(pair_info["type"])
	var pair_label: String = String(pair_info["label"])
	actor.apply_duo_resonance_authority(Combatant.DUO_RESONANCE_DURATION, pair_type, pair_label)
	partner.apply_duo_resonance_authority(Combatant.DUO_RESONANCE_DURATION, pair_type, pair_label)
	duo_synergies_triggered += 1
	if local_player != null and (actor == local_player or partner == local_player):
		local_duo_assists += 1
	_play_duo_synergy_trigger_local(actor.entity_id, partner.entity_id, pair_type, pair_label)
	_push_feed_all(GameConfig.tr_keyed("🤝 %s & %s activated Duo Resonance [%s]! (+250 HP/Armor • +12%% DMG 10s)", "🤝 %s & %s ประสานพลังคู่หู [%s]! (+250 HP/เกราะ • +12%% DMG 10 วิ)") % [actor.display_name, partner.display_name, pair_label])
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_trigger_duo_synergy.rpc(actor.entity_id, partner.entity_id, pair_type, pair_label)
	return true


func _play_duo_synergy_trigger_local(actor_id: int, partner_id: int, _pair_type: String, pair_label: String) -> void:
	var a_raw: Variant = combatants.get(actor_id)
	var b_raw: Variant = combatants.get(partner_id)
	var actor: Combatant = a_raw as Combatant if (a_raw is Combatant and is_instance_valid(a_raw)) else null
	var partner: Combatant = b_raw as Combatant if (b_raw is Combatant and is_instance_valid(b_raw)) else null
	if actor == null or partner == null:
		return
	var mid_pos: Vector3 = (actor.global_position + partner.global_position) * 0.5 + Vector3(0.0, 1.35, 0.0)
	_spawn_duo_tether_vfx(actor, partner, 1.8)
	AudioManager.play_sfx_3d("duo_synergy_link", mid_pos, -1.5)
	AudioManager.play_sfx_3d("duo_synergy_burst", mid_pos, -1.0)
	if local_player != null and (actor == local_player or partner == local_player):
		if hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 Duo Resonance [%s]! (+250 HP/Armor • +20 OC • +12%% DMG 10s)", "🤝 ประสานพลังคู่หู [%s]! (+250 HP/เกราะ • +20 OC • +12%% DMG 10 วิ)") % pair_label, Color(1.0, 0.80, 0.88))
		var bot_mate: Combatant = partner if (partner.is_bot and partner != local_player) else (actor if (actor.is_bot and actor != local_player) else null)
		if is_instance_valid(bot_mate):
			AudioManager.play_sfx("duo_ack", -3.5)
			if hud != null:
				hud.push_kill_feed(GameConfig.tr_keyed("🤝 %s: \"Full Resonance! Let's push together, partner! ✨\"", "🤝 %s: \"ประสานพลังเต็มพิกัด! ลุยไปพร้อมกันเลยคู่หู! ✨\"") % bot_mate.display_name, Color(1.0, 0.84, 0.56))
	if hud != null:
		hud.refresh_world_status()


func _spawn_duo_tether_vfx(actor: Combatant, partner: Combatant, duration: float = 1.8) -> void:
	if not is_instance_valid(actor) or not is_instance_valid(partner):
		return
	for hero in [actor, partner]:
		spawn_aoe_ring(hero.global_position + Vector3(0.0, 0.30, 0.0), Color(1.0, 0.78, 0.86), 4.0)
		_vfx_spawn_petal_motes(hero.global_position + Vector3(0.0, 1.55, 0.0), Color(1.0, 0.86, 0.44), 12, 2.4, 1.8, 1.2)
	var tether_root: Node3D = Node3D.new()
	tether_root.name = "DuoSpiritTetherBeam"
	add_child(tether_root)

	var core_cyl: CylinderMesh = CylinderMesh.new()
	core_cyl.top_radius = 0.09
	core_cyl.bottom_radius = 0.09
	core_cyl.height = 1.0
	core_cyl.radial_segments = 10
	var core_mat: StandardMaterial3D = StandardMaterial3D.new()
	core_mat.albedo_color = Color(1.0, 0.90, 0.46, 0.90)
	core_mat.emission_enabled = true
	core_mat.emission = Color(1.0, 0.84, 0.36)
	core_mat.emission_energy_multiplier = 2.6
	core_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	core_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	core_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	core_cyl.material = core_mat
	var core_mi: MeshInstance3D = MeshInstance3D.new()
	core_mi.name = "TetherCore"
	core_mi.mesh = core_cyl
	core_mi.material_override = core_mat
	core_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	core_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tether_root.add_child(core_mi)

	var halo_cyl: CylinderMesh = CylinderMesh.new()
	halo_cyl.top_radius = 0.22
	halo_cyl.bottom_radius = 0.22
	halo_cyl.height = 1.0
	halo_cyl.radial_segments = 10
	var halo_mat: StandardMaterial3D = StandardMaterial3D.new()
	halo_mat.albedo_color = Color(1.0, 0.64, 0.84, 0.38)
	halo_mat.emission_enabled = true
	halo_mat.emission = Color(1.0, 0.68, 0.88)
	halo_mat.emission_energy_multiplier = 1.9
	halo_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	halo_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	halo_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	halo_cyl.material = halo_mat
	var halo_mi: MeshInstance3D = MeshInstance3D.new()
	halo_mi.name = "TetherSakuraHalo"
	halo_mi.mesh = halo_cyl
	halo_mi.material_override = halo_mat
	halo_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
	halo_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	tether_root.add_child(halo_mi)

	var orb_nodes: Array[MeshInstance3D] = []
	var orb_mats: Array[StandardMaterial3D] = []
	for oi in range(3):
		var orb_sph: SphereMesh = SphereMesh.new()
		orb_sph.radius = 0.16
		orb_sph.height = 0.32
		orb_sph.radial_segments = 10
		orb_sph.rings = 6
		var omat: StandardMaterial3D = StandardMaterial3D.new()
		var is_gold_orb: bool = (oi % 2 == 0)
		omat.albedo_color = Color(1.0, 0.90, 0.48, 0.92) if is_gold_orb else Color(1.0, 0.72, 0.88, 0.92)
		omat.emission_enabled = true
		omat.emission = Color(1.0, 0.86, 0.38) if is_gold_orb else Color(1.0, 0.68, 0.86)
		omat.emission_energy_multiplier = 2.4
		omat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		omat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		orb_sph.material = omat
		var omi: MeshInstance3D = MeshInstance3D.new()
		omi.name = "TetherOrb_%d" % oi
		omi.mesh = orb_sph
		omi.material_override = omat
		omi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tether_root.add_child(omi)
		orb_nodes.append(omi)
		orb_mats.append(omat)

	var entry: Dictionary = {
		"node": tether_root,
		"core_mi": core_mi,
		"halo_mi": halo_mi,
		"core_mat": core_mat,
		"halo_mat": halo_mat,
		"orbs": orb_nodes,
		"orb_mats": orb_mats,
		"actor": actor,
		"partner": partner,
		"last_a": actor.global_position + Vector3(0.0, 1.25, 0.0),
		"last_b": partner.global_position + Vector3(0.0, 1.25, 0.0),
		"time_left": maxf(0.1, duration),
		"duration": maxf(0.1, duration)
	}
	_align_duo_tether_entry(entry, 0.0)
	_duo_tether_vfx_list.append(entry)


func _align_duo_tether_entry(entry: Dictionary, elapsed: float) -> void:
	var root_nd: Node3D = entry.get("node") as Node3D
	if not is_instance_valid(root_nd):
		return
	var a_obj: Variant = entry.get("actor")
	var b_obj: Variant = entry.get("partner")
	var pos_a: Vector3 = entry.get("last_a", Vector3.ZERO) as Vector3
	var pos_b: Vector3 = entry.get("last_b", Vector3.ZERO) as Vector3
	if a_obj is Combatant and is_instance_valid(a_obj):
		pos_a = (a_obj as Combatant).global_position + Vector3(0.0, 1.25, 0.0)
		entry["last_a"] = pos_a
	if b_obj is Combatant and is_instance_valid(b_obj):
		pos_b = (b_obj as Combatant).global_position + Vector3(0.0, 1.25, 0.0)
		entry["last_b"] = pos_b
	var mid: Vector3 = (pos_a + pos_b) * 0.5
	var diff: Vector3 = pos_b - pos_a
	var dist_m: float = maxf(0.15, diff.length())
	root_nd.global_position = mid
	if diff.length_squared() > 0.002:
		var dir_n: Vector3 = diff.normalized()
		var up_v: Vector3 = Vector3.UP if absf(dir_n.dot(Vector3.UP)) < 0.96 else Vector3.RIGHT
		root_nd.look_at(pos_b, up_v)
	var pulse: float = 1.0 + 0.14 * sin(elapsed * 14.0)
	var core_mi: MeshInstance3D = entry.get("core_mi") as MeshInstance3D
	var halo_mi: MeshInstance3D = entry.get("halo_mi") as MeshInstance3D
	if is_instance_valid(core_mi):
		core_mi.scale = Vector3(pulse, dist_m, pulse)
	if is_instance_valid(halo_mi):
		halo_mi.scale = Vector3(pulse * 1.15, dist_m, pulse * 1.15)
	var orbs_arr: Array = entry.get("orbs", []) as Array
	for oi in range(orbs_arr.size()):
		var omi: MeshInstance3D = orbs_arr[oi] as MeshInstance3D
		if is_instance_valid(omi):
			var frac: float = fposmod(float(oi) / 3.0 + elapsed * 0.85, 1.0) - 0.5
			var swirl: float = elapsed * 6.0 + float(oi) * 2.1
			omi.position = Vector3(cos(swirl) * 0.16, sin(swirl) * 0.16, -frac * dist_m)


func _update_duo_tether_vfx(delta: float) -> void:
	if _duo_tether_vfx_list.is_empty():
		return
	var idx: int = _duo_tether_vfx_list.size() - 1
	while idx >= 0:
		var entry: Dictionary = _duo_tether_vfx_list[idx]
		var rem: float = float(entry.get("time_left", 0.0)) - delta
		entry["time_left"] = rem
		var dur: float = maxf(0.1, float(entry.get("duration", 1.8)))
		var root_nd: Node3D = entry.get("node") as Node3D
		if rem <= 0.0 or not is_instance_valid(root_nd):
			if is_instance_valid(root_nd):
				root_nd.queue_free()
			_duo_tether_vfx_list.remove_at(idx)
		else:
			var elapsed: float = dur - rem
			_align_duo_tether_entry(entry, elapsed)
			var fade: float = clampf(rem / 0.45, 0.0, 1.0)
			var core_mat: StandardMaterial3D = entry.get("core_mat") as StandardMaterial3D
			var halo_mat: StandardMaterial3D = entry.get("halo_mat") as StandardMaterial3D
			if core_mat != null:
				core_mat.albedo_color.a = 0.90 * fade
			if halo_mat != null:
				halo_mat.albedo_color.a = 0.38 * fade
			var omats: Array = entry.get("orb_mats", []) as Array
			for om_raw in omats:
				if om_raw is StandardMaterial3D:
					(om_raw as StandardMaterial3D).albedo_color.a = 0.92 * fade
		idx -= 1


func find_escape_catbus_stop(pos: Vector3, storm_center: Vector2, storm_rad: float) -> Node3D:
	if world_builder == null or world_builder.catbus_stops.size() < 2 or _catbus_cd > 0.0:
		return null
	var cur_d := Vector2(pos.x, pos.z).distance_to(storm_center)
	for si in range(world_builder.catbus_stops.size()):
		var cstop: Node3D = world_builder.catbus_stops[si]
		var dest: Node3D = world_builder.catbus_stops[(si + 1) % world_builder.catbus_stops.size()]
		if is_instance_valid(cstop) and is_instance_valid(dest):
			if pos.distance_to(cstop.global_position) <= 26.0:
				var dest_d := Vector2(dest.global_position.x, dest.global_position.z).distance_to(storm_center)
				if dest_d < cur_d - 18.0 and dest_d < storm_rad + 10.0:
					return cstop
	return null


func bot_spot_enemy_callout(bot: Combatant, enemy: Combatant) -> bool:
	if not is_instance_valid(bot) or not is_instance_valid(enemy) or not is_instance_valid(local_player):
		return false
	if bot.team_id != local_player.team_id or bot == local_player:
		return false
	var epos := enemy.global_position
	var dist_m := int(round(local_player.global_position.distance_to(epos)))
	var alert_col := Color(1.0, 0.42, 0.34)
	_spawn_colored_beacon_local(bot.team_id, epos, GameConfig.tr_keyed("⚔️ %s spotted an enemy!", "⚔️ %s พบศัตรู!") % bot.display_name, alert_col)
	AudioManager.play_sfx("bot_danger_ping", -3.0)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("⚔️ %s: Enemy spotted ahead! (%dm)", "⚔️ %s: พบศัตรูข้างหน้า! (%dm)") % [bot.display_name, dist_m], alert_col)
		hud.refresh_world_status()
	return true


func _duel() -> DuelMatchController:
	if duel_controller == null:
		duel_controller = DuelMatchController.new(self)
	return duel_controller


func _cfs() -> ContractAndForgeService:
	if contract_forge_service == null:
		contract_forge_service = ContractAndForgeService.new(self)
	return contract_forge_service


func _psc() -> PracticeSandboxController:
	if practice_sandbox_controller == null:
		practice_sandbox_controller = PracticeSandboxController.new(self)
	return practice_sandbox_controller


func spawn_duel_crystal() -> Node3D:
	return _duel().spawn_duel_crystal()


func clear_duel_crystal_authority() -> void:
	_duel().clear_duel_crystal_authority()


func _update_duel_crystal(delta: float) -> void:
	_duel().update_duel_crystal(delta)


func try_claim_duel_crystal(claimer: Combatant) -> bool:
	return _duel().try_claim_duel_crystal(claimer)


# --- QUERIES FOR BOTS, PLAYERS & HUD ---

func is_pos_in_storm(pos: Vector3) -> bool:
	return storm_zone != null and storm_zone.is_inside_storm(pos)


func get_storm_dps() -> float:
	return storm_zone.dps if storm_zone != null else 25.0


func get_storm_center() -> Vector2:
	return storm_zone.center if storm_zone != null else Vector2.ZERO


func get_storm_radius() -> float:
	return storm_zone.current_radius if storm_zone != null else 180.0


func get_alive_count() -> int:
	var count := 0
	for c in combatants.values():
		if is_instance_valid(c) and c.life_state != Combatant.LifeState.ELIMINATED:
			count += 1
	return count


func get_alive_teammate(my_team: int, exclude_id: int) -> Combatant:
	for c in combatants.values():
		if is_instance_valid(c) and c.entity_id != exclude_id and c.team_id == my_team and c.life_state != Combatant.LifeState.ELIMINATED:
			return c
	return null


func has_eliminated_teammate(my_team: int) -> bool:
	for c in combatants.values():
		if is_instance_valid(c) and c.team_id == my_team and c.life_state == Combatant.LifeState.ELIMINATED:
			return true
	return false


func get_partner_combatant() -> Combatant:
	if local_player == null:
		return null
	for c in combatants.values():
		if is_instance_valid(c) and c.entity_id != local_player.entity_id and c.team_id == local_player.team_id:
			return c
	return null


func _resolve_audio_biome_id(pos: Vector3, terrain_bid: String = "") -> String:
	var bid := terrain_bid if not terrain_bid.is_empty() else TerrainMath.get_biome_id(pos.x, pos.z)
	if bid in ["alpine_snow", "desert_oasis", "volcanic_caldera", "ancient_forest", "autumn_sunstone", "autumn_ridge"]:
		return bid
	if TerrainMath.get_autumn_weight(pos.x, pos.z) > 0.35:
		return "autumn_sunstone"
	var pos2 := Vector2(pos.x, pos.z)
	if TerrainMath.get_ancient_forest_weight(pos.x, pos.z) > 0.30 or pos2.distance_to(TerrainMath.ANCIENT_FOREST_CENTER) <= 72.0:
		return "ancient_forest"
	if bid == "coastal_beach" or pos2.length() > 365.0 or pos2.distance_to(TerrainMath.ENTERABLE_KORIKO_INN_POS) <= 42.0:
		return "coastal_harbor"
	if world_builder != null and is_instance_valid(world_builder.harbor_boat_node) and pos.distance_to(world_builder.harbor_boat_node.global_position) <= 58.0:
		return "coastal_harbor"
	return ""


func _connect_combatant_signals(c: Combatant) -> void:
	if not is_instance_valid(c):
		return
	if c.has_signal("armor_shattered"):
		var cb: Callable = Callable(self, "_on_combatant_armor_shattered")
		if not c.is_connected("armor_shattered", cb):
			c.connect("armor_shattered", cb)
	if c.has_signal("elemental_reaction_triggered"):
		var er_cb: Callable = Callable(self, "_on_combatant_elemental_reaction")
		if not c.is_connected("elemental_reaction_triggered", er_cb):
			c.connect("elemental_reaction_triggered", er_cb)
	if c.has_signal("perfect_dodge_triggered"):
		var pd_cb: Callable = Callable(self, "_on_combatant_perfect_dodge")
		if not c.is_connected("perfect_dodge_triggered", pd_cb):
			c.connect("perfect_dodge_triggered", pd_cb)


func _on_combatant_elemental_reaction(_victim: Combatant, _reaction_id: String, attacker_id: int, _bonus_dmg: float) -> void:
	var atk_raw: Variant = combatants.get(attacker_id, null)
	if atk_raw is BotController and is_instance_valid(atk_raw):
		bot_elemental_combos_total += 1
	elif atk_raw is Combatant and is_instance_valid(atk_raw) and not (atk_raw as Combatant).is_bot:
		advance_royal_contract(attacker_id, "elemental_combo", 1.0)


func _on_combatant_perfect_dodge(actor: Combatant, _threat_type: String) -> void:
	if is_instance_valid(actor) and not actor.is_bot:
		advance_royal_contract(actor.entity_id, "perfect_dodge", 1.0)


func resolve_explorer_biome_id(pos: Vector3) -> String:
	var pos2 := Vector2(pos.x, pos.z)
	if TerrainMath.get_volcanic_weight(pos.x, pos.z) > 0.42:
		return "volcanic_caldera"
	if TerrainMath.get_snow_weight(pos.x, pos.z) > 0.42:
		return "alpine_snow"
	if TerrainMath.get_desert_weight(pos.x, pos.z) > 0.42:
		return "desert_oasis"
	if TerrainMath.get_ancient_forest_weight(pos.x, pos.z) > 0.42:
		return "ancient_forest"
	if TerrainMath.get_autumn_weight(pos.x, pos.z) > 0.42:
		return "sunstone_autumn"
	if pos2.distance_to(TerrainMath.VOLCANIC_CALDERA_CENTER) <= 145.0:
		return "volcanic_caldera"
	if pos2.distance_to(Vector2(-190.0, -210.0)) <= 145.0:
		return "alpine_snow"
	if pos2.distance_to(Vector2(236.0, 214.0)) <= 145.0:
		return "desert_oasis"
	if pos2.distance_to(TerrainMath.ANCIENT_FOREST_CENTER) <= 150.0:
		return "ancient_forest"
	if pos2.distance_to(Vector2(200.0, -105.0)) <= 145.0:
		return "sunstone_autumn"
	return "meadows"


func record_biome_visit(actor: Combatant, biome_id: String = "") -> int:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED or actor.is_bot:
		return visited_biomes.size()
	if local_player != null and actor != local_player:
		return visited_biomes.size()
	var bid := biome_id.strip_edges().to_lower()
	if bid.is_empty():
		bid = resolve_explorer_biome_id(actor.global_position)
	elif bid == "emerald_meadow" or bid == "coastal_beach":
		bid = "meadows"
	elif bid == "autumn_sunstone":
		bid = "sunstone_autumn"
	if not (bid in EXPLORER_BIOME_IDS):
		return visited_biomes.size()
	var newly_added := false
	if not (bid in visited_biomes):
		visited_biomes.append(bid)
		_visited_biome_ids[bid] = true
		local_biomes_visited = maxi(local_biomes_visited, visited_biomes.size())
		newly_added = true
		advance_royal_contract(actor.entity_id, "visit_biomes", 1.0)
	if visited_biomes.size() >= 3 and biome_explorer_tier_claimed < 1:
		biome_explorer_tier_claimed = 1
		# Round 79: Pure exploration reward (0 passive Shards inflation in BR!)
		actor.add_overcharge(15.0, "biome_explorer_3")
		actor.sync_inventory_now()
		if NetworkManager.is_networked and multiplayer.multiplayer_peer != null and not multiplayer.is_server():
			_rpc_claim_biome_explorer_tier.rpc_id(1, 1)
		if AudioManager != null and AudioManager.has_method("play_sfx"):
			AudioManager.play_sfx("biome_discovery_fanfare", -2.5)
		if hud != null:
			if hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🧭 3-Biome Explorer! (+15% OC)", "🧭 นักสำรวจ 3 ดินแดน! (+15% OC)"), Color(0.42, 0.96, 0.72))
			hud.push_kill_feed(GameConfig.tr_keyed("🧭 %s discovered 3 Biomes! (+15%% Overcharge)", "🧭 %s นักสำรวจ 3 ดินแดน! (+15%% Overcharge)") % actor.display_name, Color(0.42, 0.96, 0.72))
	if visited_biomes.size() >= 6 and biome_explorer_tier_claimed < 2:
		biome_explorer_tier_claimed = 2
		actor.max_armor += 200.0
		actor.armor = minf(actor.max_armor, actor.armor + 200.0)
		actor.sync_inventory_now()
		if NetworkManager.is_networked and multiplayer.multiplayer_peer != null and not multiplayer.is_server():
			_rpc_claim_biome_explorer_tier.rpc_id(1, 2)
		if AudioManager != null and AudioManager.has_method("play_sfx"):
			AudioManager.play_sfx("biome_discovery_fanfare", -1.5)
		if hud != null:
			if hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("👑 All 6 Ghibli Biomes Mastered! (+200 Max Armor!)", "👑 พิชิตครบ 6 ดินแดนจิบลิ! (+200 เกราะถาวร!)"), Color(1.0, 0.88, 0.30))
			hud.push_kill_feed(GameConfig.tr_keyed("👑 %s mastered all 6 Ghibli Biomes! (+200 Max Armor!)", "👑 %s พิชิตครบ 6 ดินแดนจิบลิ! (+200 เกราะถาวร!)") % actor.display_name, Color(1.0, 0.88, 0.30))
	if newly_added and hud != null:
		hud.refresh_world_status()
	return visited_biomes.size()


func get_biome_discovery_progress() -> Dictionary:
	return {
		"visited": visited_biomes.duplicate(),
		"count": visited_biomes.size(),
		"total": EXPLORER_BIOME_IDS.size(),
		"tier_claimed": biome_explorer_tier_claimed,
		"labels": EXPLORER_BIOME_LABELS.duplicate()
	}


@rpc("any_peer", "reliable")
func _rpc_claim_biome_explorer_tier(tier: int) -> void:
	if not NetworkManager.is_networked or multiplayer.multiplayer_peer == null or not multiplayer.is_server():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender <= 1:
		return
	var peer_actor := combatants.get(sender) as Combatant
	if not is_instance_valid(peer_actor) or peer_actor.is_bot or peer_actor.life_state == Combatant.LifeState.ELIMINATED:
		return
	var cur_tier := int(_peer_biome_explorer_tiers.get(sender, 0))
	if tier >= 1 and cur_tier < 1:
		_peer_biome_explorer_tiers[sender] = 1
		if GameConfig.match_pace == "explore":
			peer_actor.add_shards(80)
		peer_actor.add_overcharge(15.0, "biome_explorer_3")
		peer_actor.sync_inventory_now()
		cur_tier = 1
	if tier >= 2 and cur_tier < 2:
		_peer_biome_explorer_tiers[sender] = 2
		if GameConfig.match_pace == "explore":
			peer_actor.add_shards(150)
		peer_actor.max_armor += 200.0
		peer_actor.armor = minf(peer_actor.max_armor, peer_actor.armor + 200.0)
		peer_actor.sync_inventory_now()


func _on_combatant_armor_shattered(victim: Combatant, attacker_id: int) -> void:
	armor_breaks_total += 1
	if not is_instance_valid(victim) or victim.life_state == Combatant.LifeState.ELIMINATED:
		return
	var atk_raw: Variant = combatants.get(attacker_id, null)
	var attacker: Combatant = atk_raw as Combatant if (atk_raw is Combatant and is_instance_valid(atk_raw)) else null
	if attacker == null or victim.team_id == attacker.team_id:
		return
	for c_raw in combatants.values():
		if not (c_raw is BotController) or not is_instance_valid(c_raw):
			continue
		var bot: BotController = c_raw as BotController
		if bot.life_state == Combatant.LifeState.ELIMINATED or bot.team_id != attacker.team_id:
			continue
		if bot.has_method("set_focus_broken_target"):
			bot.call("set_focus_broken_target", victim.entity_id, BotController.ARMOR_BREAK_FOCUS_DURATION)
	if is_instance_valid(local_player) and attacker.team_id == local_player.team_id:
		var partner: Combatant = get_partner_combatant()
		if is_instance_valid(partner) and partner.is_bot and partner.life_state == Combatant.LifeState.HUMAN and hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("%s: 🛡️ Enemy shield broken! Focus fire! (%s)", "%s: 🛡️ เกราะศัตรูแตกแล้ว! รุมเก็บเลย! (%s)") % [partner.display_name, victim.display_name], Color(0.32, 0.94, 1.0))
			if hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🛡️ Enemy Shield Broken! Focus fire!", "🛡️ เกราะศัตรูแตกแล้ว! รุมเก็บเลย!"), Color(0.32, 0.94, 1.0))


func get_all_active_boss_telegraphs() -> Array[Dictionary]:
	var active_telegraphs: Array[Dictionary] = []
	for wb_raw in get_all_world_bosses():
		if not is_instance_valid(wb_raw):
			continue
		var wb: WorldBoss = wb_raw as WorldBoss
		if wb == null or not wb.is_alive:
			continue
		if wb.has_method("get_active_telegraph_info"):
			var info: Dictionary = wb.call("get_active_telegraph_info")
			if bool(info.get("active", false)):
				active_telegraphs.append(info)
	return active_telegraphs


func has_active_boss_telegraphs() -> bool:
	for wb_raw in get_all_world_bosses():
		if not is_instance_valid(wb_raw):
			continue
		var wb: WorldBoss = wb_raw as WorldBoss
		if wb != null and wb.is_alive and wb._slam_telegraph_timer > 0.0:
			return true
	return false


func get_live_match_telemetry() -> Dictionary:
	var alive_cnt: int = 0
	var bot_states_summary: Dictionary = {}
	for c_raw in combatants.values():
		if not (c_raw is Combatant) or not is_instance_valid(c_raw):
			continue
		var c: Combatant = c_raw as Combatant
		if c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		alive_cnt += 1
		if c is BotController:
			var st: String = (c as BotController).ai_state
			bot_states_summary[st] = int(bot_states_summary.get(st, 0)) + 1
	var active_boss_cnt: int = 0
	for wb_raw in get_all_world_bosses():
		if is_instance_valid(wb_raw) and (wb_raw as WorldBoss).is_alive:
			active_boss_cnt += 1
	var telegraphs: Array[Dictionary] = get_all_active_boss_telegraphs()
	return {
		"alive_combatants": alive_cnt,
		"active_bosses": active_boss_cnt,
		"active_boss_telegraphs": telegraphs.size(),
		"bot_states_summary": bot_states_summary,
		"armor_breaks_total": armor_breaks_total,
		"duo_auto_rescues_total": duo_auto_rescues_total,
		"bot_boss_dodges_total": bot_boss_dodges_total,
		"bot_elemental_combos_total": bot_elemental_combos_total,
		"auto_pickups_collected": auto_pickups_collected,
		"area_disenchants_completed": area_disenchants_completed,
		"final_showdown_active": final_showdown_active,
		"spectator_cheers_total": spectator_cheers_total,
		"duo_forge_revives_started": duo_forge_revives_started,
		"visited_biomes_count": visited_biomes.size(),
		"biome_explorer_tier": biome_explorer_tier_claimed,
		"slides_performed": local_player.slides_performed if is_instance_valid(local_player) else 0,
		"active_build_harmony": local_player.get_active_build_harmony() if is_instance_valid(local_player) else "",
		"forge_ember_rushes_triggered": local_player.forge_ember_rushes_triggered if is_instance_valid(local_player) else 0,
		"storm_forecasts_claimed": storm_forecasts_claimed,
		"storm_runner_seconds": local_player.storm_runner_seconds if is_instance_valid(local_player) else 0.0,
		"balcony_leaps_triggered": balcony_leaps_triggered
	}


func find_nearest_enemy(seeker: Combatant, max_range: float) -> Combatant:
	var best: Combatant = null
	var best_d := max_range * max_range
	for c in combatants.values():
		if not is_instance_valid(c) or c == seeker:
			continue
		if c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		if c.team_id == seeker.team_id:
			continue
		var d2 := seeker.global_position.distance_squared_to(c.global_position)
		if d2 < best_d:
			best_d = d2
			best = c
	return best


func find_nearest_chest(pos: Vector3, max_range: float) -> LootChest:
	var best: LootChest = null
	var best_d := max_range * max_range
	for ch in world_builder.chests:
		if not is_instance_valid(ch) or ch.is_opened:
			continue
		var d2 := pos.distance_squared_to(ch.global_position)
		if d2 < best_d:
			best_d = d2
			best = ch
	return best


func find_nearest_pickup(pos: Vector3, max_range: float) -> LootPickup:
	var best: LootPickup = null
	var best_d := max_range * max_range
	for p in pickups.values():
		if not is_instance_valid(p) or p.picked_up:
			continue
		var d2 := pos.distance_squared_to(p.global_position)
		if d2 < best_d:
			best_d = d2
			best = p
	return best


func find_nearest_forge(pos: Vector3, max_range: float) -> ForgeStation:
	var best: ForgeStation = null
	var best_d := max_range * max_range
	for f in world_builder.forges:
		if not is_instance_valid(f) or f.is_forging:
			continue
		var d2 := pos.distance_squared_to(f.global_position)
		if d2 < best_d:
			best_d = d2
			best = f
	for fa_raw in active_field_anvils:
		if not is_instance_valid(fa_raw):
			continue
		var fa := fa_raw as ForgeStation
		if fa == null or fa.is_forging:
			continue
		var d2 := pos.distance_squared_to(fa.global_position)
		if d2 < best_d:
			best_d = d2
			best = fa
	return best


func find_nearest_supply_drop(pos: Vector3, max_range: float) -> LootChest:
	var best: LootChest = null
	var best_d := max_range * max_range
	for ch in supply_drops:
		if not is_instance_valid(ch) or ch.is_opened:
			continue
		var d2 := pos.distance_squared_to(ch.global_position)
		if d2 < best_d:
			best_d = d2
			best = ch
	return best


func find_nearest_jump_pad(pos: Vector3, max_range: float) -> JumpPad:
	if world_builder == null:
		return null
	var best: JumpPad = null
	var best_d := max_range * max_range
	for jp in world_builder.jump_pads:
		if not is_instance_valid(jp):
			continue
		var d2 := pos.distance_squared_to(jp.global_position)
		if d2 < best_d:
			best_d = d2
			best = jp
	return best


func try_trigger_jump_pad(c: Combatant) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	for jp in world_builder.jump_pads:
		if not is_instance_valid(jp):
			continue
		var pad := jp as JumpPad
		if pad == null or not pad.can_launch(c.entity_id):
			continue
		var d_xz := Vector2(c.global_position.x - pad.global_position.x, c.global_position.z - pad.global_position.z).length()
		var d_y := absf(c.global_position.y - pad.global_position.y)
		if d_xz <= 2.15 and d_y <= 1.8:
			pad.trigger_launch(c)
			_play_jump_pad_fx(pad.global_position)
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_jump_pad_fx.rpc(pad.global_position)
			return true
	return false


func _play_jump_pad_fx(pos: Vector3) -> void:
	AudioManager.play_sfx_3d("jump_pad", pos, -1.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.35, 0.0), Color(0.24, 0.92, 1.0), 3.8)
	spawn_aoe_ring(pos + Vector3(0.0, 0.95, 0.0), Color(1.0, 0.86, 0.28), 2.5)
	spawn_vfx_burst(pos + Vector3(0.0, 0.9, 0.0), Color(0.28, 0.94, 1.0), 1.65)


func find_intact_barrel_near(pos: Vector3, max_range: float) -> ManaBarrel:
	if world_builder == null:
		return null
	var best: ManaBarrel = null
	var best_d := max_range * max_range
	for mb_raw in world_builder.mana_barrels:
		var mb := mb_raw as ManaBarrel
		if not is_instance_valid(mb) or mb.is_exploded:
			continue
		var d2 := pos.distance_squared_to(mb.global_position)
		if d2 < best_d:
			best_d = d2
			best = mb
	return best


func find_nearest_wind_gate(pos: Vector3, max_range: float) -> WindGate:
	if world_builder == null:
		return null
	var best: WindGate = null
	var best_d := max_range * max_range
	for wg_raw in world_builder.wind_gates:
		var wg := wg_raw as WindGate
		if not is_instance_valid(wg):
			continue
		var d2 := pos.distance_squared_to(wg.global_position)
		if d2 < best_d:
			best_d = d2
			best = wg
	return best


func find_nearest_secret_relic(pos: Vector3, max_range: float) -> LootChest:
	if world_builder == null:
		return null
	var best: LootChest = null
	var best_d := max_range * max_range
	for sr_raw in world_builder.secret_relics:
		var sr := sr_raw as LootChest
		if not is_instance_valid(sr) or sr.is_opened:
			continue
		var d2 := pos.distance_squared_to(sr.global_position)
		if d2 < best_d:
			best_d = d2
			best = sr
	return best


func find_escape_teleporter(eid: int, pos: Vector3, storm_center: Vector2, storm_rad: float) -> TeleporterPad:
	if world_builder == null:
		return null
	var my_dist := Vector2(pos.x, pos.z).distance_to(storm_center)
	var best: TeleporterPad = null
	var best_dest_dist := my_dist - 25.0
	for tp_raw in world_builder.teleporters:
		var tp := tp_raw as TeleporterPad
		if not is_instance_valid(tp) or not is_instance_valid(tp.partner_pad) or not tp.is_ready_for(eid):
			continue
		if pos.distance_to(tp.global_position) > 46.0:
			continue
		var dest_pos := tp.partner_pad.global_position
		var dest_dist := Vector2(dest_pos.x, dest_pos.z).distance_to(storm_center)
		if dest_dist < best_dest_dist and dest_dist < storm_rad + 18.0:
			best_dest_dist = dest_dist
			best = tp
	return best


func try_trigger_teleporter(c: Combatant) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	for tp_raw in world_builder.teleporters:
		var tp := tp_raw as TeleporterPad
		if not is_instance_valid(tp):
			continue
		var depart_pos := tp.global_position
		if tp.try_teleport_combatant(c):
			var arrive_pos := c.global_position
			var ws_res: Dictionary = sanctuary_service.record_waystone_transit(c.entity_id, Time.get_ticks_msec() * 0.001)
			c._speed_boost_timer = maxf(c._speed_boost_timer, float(ws_res.get("stride_dur", CampfireAndWaystoneService.WAYSTONE_STRIDE_DURATION)))
			var ws_oc: float = float(ws_res.get("grant_oc", 0.0))
			if ws_oc > 0.0 and c.has_method("add_overcharge"):
				c.add_overcharge(ws_oc, "waystone_stride")
			AudioManager.play_sfx_3d("waystone_phase_whoosh", arrive_pos, -2.5)
			_play_teleporter_fx(depart_pos, arrive_pos, c.entity_id, tp.destination_label)
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_teleporter_fx.rpc(depart_pos, arrive_pos, c.entity_id, tp.destination_label)
			return true
	return false


func _play_teleporter_fx(depart_pos: Vector3, arrive_pos: Vector3, target_id: int, dest_label: String) -> void:
	spawn_aoe_ring(depart_pos + Vector3(0.0, 0.4, 0.0), Color(0.70, 0.30, 1.0), 3.8)
	spawn_vfx_burst(depart_pos + Vector3(0.0, 1.3, 0.0), Color(0.28, 0.94, 1.0), 1.8)
	spawn_aoe_ring(arrive_pos + Vector3(0.0, 0.3, 0.0), Color(0.28, 0.94, 1.0), 4.4)
	spawn_aoe_ring(arrive_pos + Vector3(0.0, 1.1, 0.0), Color(0.74, 0.34, 1.0), 3.0)
	spawn_vfx_burst(arrive_pos + Vector3(0.0, 1.3, 0.0), Color(0.74, 0.34, 1.0), 2.1)
	if local_player != null and local_player.entity_id == target_id:
		if local_player.has_method("add_camera_shake"):
			local_player.call("add_camera_shake", 0.22)
		if hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🌀 Waystone Phase Stride ➜ %s (+Speed & +12%% OC!)", "🌀 วาร์ปสู่ %s + พุ่งทะยาน Waystone!") % dest_label, Color(0.78, 0.56, 1.0))


func _apply_wind_momentum_authority(c: Combatant, source_key: String, fx_pos: Vector3) -> Dictionary:
	if not is_instance_valid(c):
		return {}
	var res: Dictionary = wind_event_service.record_wind_traversal(c.entity_id, source_key, Time.get_ticks_msec() * 0.001)
	if not bool(res.get("triggered", false)):
		return res
	var oc_g: float = float(res.get("oc_gain", 0.0))
	if oc_g > 0.0 and c.has_method("add_overcharge"):
		c.add_overcharge(oc_g, "wind_momentum")
	var sh_cd: float = float(res.get("cd_shave", 0.0))
	if sh_cd > 0.0 and c.has_method("shave_ability_cooldowns"):
		c.shave_ability_cooldowns(sh_cd)
	var b_sh: int = int(res.get("bonus_shards", 0))
	if b_sh > 0:
		c.add_shards(b_sh)
	var sfx_id: String = String(res.get("sfx", ""))
	if not sfx_id.is_empty():
		AudioManager.play_sfx_3d(sfx_id, fx_pos + Vector3(0.0, 1.4, 0.0), -2.0)
	if bool(res.get("is_max_tier", false)):
		c.gale_haste_timer = maxf(c.gale_haste_timer, 5.5)
		if local_player != null and c.entity_id == local_player.entity_id:
			match_timeline.record_event("wind_mastery", _match_elapsed, "Gale Mastery x3!", "เจ้าแห่งสายลม x3!", 3)
	if local_player != null and c.entity_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed(String(res.get("popup_en", "")), String(res.get("popup_th", ""))), Color(0.36, 1.0, 0.72) if not bool(res.get("is_max_tier", false)) else Color(1.0, 0.88, 0.36))
	c.sync_inventory_now()
	return res


func try_trigger_wind_gate(c: Combatant) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	for wg_raw in world_builder.wind_gates:
		var wg := wg_raw as WindGate
		if not is_instance_valid(wg):
			continue
		if wg.try_trigger_for(c):
			c.apply_wind_boost_authority()
			_apply_wind_momentum_authority(c, "wind_gate_%d" % wg.gate_index, wg.global_position)
			_play_wind_gate_fx(wg.global_position, c.entity_id)
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_wind_gate_fx.rpc(wg.global_position, c.entity_id)
			return true
	return false


func _play_wind_gate_fx(pos: Vector3, target_id: int) -> void:
	spawn_aoe_ring(pos + Vector3(0.0, 0.45, 0.0), Color(0.20, 0.98, 0.62), 4.2)
	spawn_aoe_ring(pos + Vector3(0.0, 1.45, 0.0), Color(0.96, 0.88, 0.34), 2.8)
	spawn_vfx_burst(pos + Vector3(0.0, 1.5, 0.0), Color(0.24, 1.0, 0.68), 1.6)
	if local_player != null and local_player.entity_id == target_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🍃 Wind Gate Boost +45% (5.5s)!", "🍃 สายลมเร่งสปีด +45% (5.5 วิ)!"), Color(0.28, 1.0, 0.68))


func _on_mana_barrel_detonated(barrel: ManaBarrel, attacker_id: int, attacker_team: int, blast_pos: Vector3) -> void:
	_play_mana_barrel_fx(blast_pos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_mana_barrel_fx.rpc(barrel.barrel_index, blast_pos)
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		return
	# Massive 320 DMG Arcane Barrel blast (6.5m radius, knockback + 2.5s arcane shock slow!)
	var hit_any := false
	for c_raw in combatants.values():
		var c := c_raw as Combatant
		if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		var d := c.global_position.distance_to(blast_pos)
		if d <= 6.5:
			var falloff := clampf(1.0 - (d / 7.8) * 0.42, 0.55, 1.0)
			var kb_dir := (c.global_position - blast_pos).normalized()
			kb_dir.y = 0.42
			c.frost_slow_timer = maxf(c.frost_slow_timer, 2.5)
			c.apply_damage_authority(320.0 * falloff, attacker_id, c.global_position + Vector3(0.0, 1.1, 0.0), kb_dir * 14.0, false)
			hit_any = true
		# Round 98: Mana Barrel Overcharge & Cooldown Surge for attacker + nearby team allies!
		if (c.entity_id == attacker_id and d <= 16.0) or (c.team_id == attacker_team and d <= CampfireAndWaystoneService.MANA_BARREL_SURGE_RADIUS):
			var surge_res: Dictionary = sanctuary_service.record_mana_barrel_burst(c.entity_id)
			if c.has_method("add_overcharge"):
				c.add_overcharge(float(surge_res.get("oc_gain", 15.0)), "mana_barrel_surge")
			if c.has_method("shave_ability_cooldowns"):
				c.shave_ability_cooldowns(float(surge_res.get("cd_shave_sec", 2.0)))
	AudioManager.play_sfx_3d("mana_barrel_crystal_burst", blast_pos, -2.5)
	# Chain-detonate any other intact ManaBarrel within 6.8m!
	if world_builder != null:
		for other_raw in world_builder.mana_barrels:
			var other := other_raw as ManaBarrel
			if is_instance_valid(other) and other != barrel and not other.is_exploded:
				if other.global_position.distance_to(blast_pos) <= 6.8:
					other.detonate(attacker_id, attacker_team)
	if local_player != null and local_player.entity_id == attacker_id and hud != null and hud.has_method("push_combat_popup"):
		if hit_any:
			hud.call("push_combat_popup", GameConfig.tr_keyed("💥 Mana Crystal Surge! (320 AoE • +15% OC & -2s CDs)", "💥 ระเบิดผลึกมานา! (320 AoE • +15% OC & ลดคูลดาวน์ 2 วิ)"), Color(0.32, 0.94, 1.0))
		else:
			hud.call("push_combat_popup", GameConfig.tr_keyed("💎 Mana Crystal Surge! (+15% OC & -2s Skill CDs)", "💎 คลื่นพลังผลึกมานา! (+15% OC & ลดคูลดาวน์สกิล 2 วิ)"), Color(0.32, 0.94, 1.0))


func _play_mana_barrel_fx(pos: Vector3) -> void:
	spawn_aoe_ring(pos + Vector3(0.0, 0.12, 0.0), Color(0.22, 0.92, 1.0), 6.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.45, 0.0), Color(0.76, 0.34, 1.0), 4.8)
	spawn_vfx_burst(pos + Vector3(0.0, 0.6, 0.0), Color(0.32, 0.94, 1.0), 2.8)
	if local_player != null and local_player.global_position.distance_to(pos) <= 22.0 and local_player.has_method("add_camera_shake"):
		local_player.call("add_camera_shake", 0.32)


func find_nearest_shrine(pos: Vector3, max_range: float) -> ArcaneShrine:
	if world_builder == null:
		return null
	var best: ArcaneShrine = null
	var best_d := max_range * max_range
	for sh in world_builder.shrines:
		if not is_instance_valid(sh):
			continue
		var shrine := sh as ArcaneShrine
		if shrine == null or not shrine.is_ready:
			continue
		var d2 := pos.distance_squared_to(shrine.global_position)
		if d2 < best_d:
			best_d = d2
			best = shrine
	return best


func try_trigger_shrine(c: Combatant) -> bool:
	if world_builder == null or not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
		return false
	for sh in world_builder.shrines:
		if not is_instance_valid(sh):
			continue
		var shrine := sh as ArcaneShrine
		if shrine == null or not shrine.is_ready:
			continue
		var d_xz := Vector2(c.global_position.x - shrine.global_position.x, c.global_position.z - shrine.global_position.z).length()
		var d_y := absf(c.global_position.y - shrine.global_position.y)
		if d_xz <= 2.65 and d_y <= 2.2:
			shrine.activate_shrine()
			c.apply_shrine_blessing_authority()
			advance_royal_contract(c.entity_id, "claim_shrine", 1.0)
			_play_shrine_fx(shrine.shrine_id, shrine.global_position)
			if c.is_local_player:
				local_shrines_claimed += 1
				if hud != null:
					hud.push_kill_feed(GameConfig.tr_keyed("🌿 Meadow Blessing Granted! (+30 HP/s & +12% Out-of-Combat Speed for 20s)", "🌿 ได้รับพรแห่งทุ่งหญ้า! (ฟื้น +30 HP/วิ & +12% ไวเมื่ออยู่นอกการต่อสู้ 20 วิ)"), Color(0.36, 0.96, 0.62))
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_shrine_fx.rpc(shrine.shrine_id, shrine.global_position)
			return true
	return false


func _play_shrine_fx(shrine_id: int, pos: Vector3) -> void:
	if world_builder != null:
		for sh in world_builder.shrines:
			if is_instance_valid(sh) and (sh as ArcaneShrine).shrine_id == shrine_id:
				(sh as ArcaneShrine).activate_shrine()
	AudioManager.play_sfx_3d("shrine_blessing", pos, -1.0)
	spawn_aoe_ring(pos + Vector3(0.0, 0.35, 0.0), Color(0.18, 0.96, 0.86), 4.6)
	spawn_aoe_ring(pos + Vector3(0.0, 1.35, 0.0), Color(1.0, 0.86, 0.30), 3.0)
	spawn_vfx_burst(pos + Vector3(0.0, 1.85, 0.0), Color(0.24, 0.98, 0.90), 2.1)


func try_trigger_fountain_heal(c: Combatant, delta: float) -> bool:
	if world_builder == null or world_builder.fountain_node == null or not is_instance_valid(c):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or c.life_state == Combatant.LifeState.CHICKEN:
		return false
	if is_pos_in_storm(c.global_position):
		return false
	if c.hp >= c.max_hp - 0.5 and c.armor >= c.max_armor - 0.5:
		return false
	var fpos := world_builder.fountain_node.global_position
	var d_xz := Vector2(c.global_position.x - fpos.x, c.global_position.z - fpos.z).length()
	if d_xz > 4.8 or absf(c.global_position.y - fpos.y) > 2.6:
		return false
	var acc := float(_fountain_heal_accum.get(c.entity_id, 0.0)) + delta
	if acc < 1.0:
		_fountain_heal_accum[c.entity_id] = acc
		return false
	_fountain_heal_accum[c.entity_id] = 0.0
	var is_auth := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_auth:
		return false
	var hp_gain := minf(55.0, c.max_hp - c.hp)
	var arm_gain := minf(35.0, c.max_armor - c.armor)
	if hp_gain < 0.5 and arm_gain < 0.5:
		return false
	c.hp = minf(c.max_hp, c.hp + hp_gain)
	c.armor = minf(c.max_armor, c.armor + arm_gain)
	c.sync_inventory_now()
	if hp_gain >= 1.0:
		show_heal_number_all(c.global_position + Vector3(-0.22, 1.85, 0.0), int(round(hp_gain)), true)
	if arm_gain >= 1.0:
		show_heal_number_all(c.global_position + Vector3(0.22, 1.95, 0.0), int(round(arm_gain)), false)
	spawn_aoe_ring_all(fpos + Vector3(0.0, 0.25, 0.0), Color(0.26, 0.95, 1.0), 3.6)
	if NetworkManager.is_networked:
		_rpc_play_sfx_pos.rpc("fountain_heal", fpos)
	else:
		AudioManager.play_sfx_3d("fountain_heal", fpos, -4.0)
	if sanctuary_service.should_play_fountain_chime(c.entity_id, Time.get_ticks_msec() * 0.001):
		AudioManager.play_sfx_3d("fountain_sanctuary_chime", fpos + Vector3(0.0, 1.0, 0.0), -3.5)
	return true


func try_trigger_onsen_heal(c: Combatant, delta: float) -> bool:
	if world_builder == null or world_builder.onsen_pool_node == null or not is_instance_valid(c):
		return false
	if c.life_state == Combatant.LifeState.ELIMINATED or c.life_state == Combatant.LifeState.CHICKEN:
		return false
	if is_pos_in_storm(c.global_position):
		return false
	var opos := world_builder.onsen_pool_node.global_position
	var d_xz := Vector2(c.global_position.x - opos.x, c.global_position.z - opos.z).length()
	if d_xz > 5.4 or absf(c.global_position.y - opos.y) > 2.6:
		return false
	var prev_acc := float(_onsen_heal_accum.get(c.entity_id, 0.0))
	var acc := prev_acc + delta
	if acc < 1.0:
		_onsen_heal_accum[c.entity_id] = acc
		return false
	_onsen_heal_accum[c.entity_id] = 0.0
	var is_auth := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_auth:
		return false
	var hp_gain := minf(45.0, c.max_hp - c.hp)
	var arm_gain := minf(30.0, c.max_armor - c.armor)
	# Round 78: Cozy Yuzu Onsen allows relaxing even at 100% HP/Armor (soft rising steam + warm chime, no 1s AoE ring spam!)
	if hp_gain < 0.5 and arm_gain < 0.5:
		_vfx_spawn_petal_motes(opos + Vector3(0.0, 0.72, 0.0), Color(0.84, 0.98, 0.96), 5, 2.2, 1.5, 1.25)
		var now_s := Time.get_ticks_msec() * 0.001
		var last_c := float(_onsen_cozy_chime_cd.get(c.entity_id, -10.0))
		if now_s - last_c >= 4.0:
			_onsen_cozy_chime_cd[c.entity_id] = now_s
			AudioManager.play_sfx_3d("onsen_steam_splash", opos, -7.5)
			if c == local_player and hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("♨️ Yuzu Onsen Soak (100% Full Vitality)", "♨️ แช่ออนเซ็นยูซุอุ่นสบาย (พลังเต็ม 100%)"), Color(0.76, 0.98, 0.94))
		return true
	c.hp = minf(c.max_hp, c.hp + hp_gain)
	c.armor = minf(c.max_armor, c.armor + arm_gain)
	c.sync_inventory_now()
	if hp_gain >= 1.0:
		show_heal_number_all(c.global_position + Vector3(-0.22, 1.85, 0.0), int(round(hp_gain)), true)
	if arm_gain >= 1.0:
		show_heal_number_all(c.global_position + Vector3(0.22, 1.95, 0.0), int(round(arm_gain)), false)
	_vfx_spawn_petal_motes(opos + Vector3(0.0, 0.72, 0.0), Color(0.56, 0.96, 0.94), 7, 2.4, 1.6, 1.2)
	AudioManager.play_sfx_3d("onsen_soak_heal", opos, -5.0)
	if c == local_player and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("♨️ Yuzu Onsen Hot Spring (+45 HP / +30 Armor)", "♨️ แช่น้ำพุร้อนยูซุออนเซ็น (+45 HP / +30 เกราะ)"), Color(0.56, 0.98, 0.94))
	return true


func try_toss_duo_potion(thrower: Combatant, receiver: Combatant) -> bool:
	if not is_instance_valid(thrower) or not is_instance_valid(receiver):
		return false
	if thrower == receiver or thrower.team_id != receiver.team_id:
		return false
	if thrower.life_state == Combatant.LifeState.ELIMINATED or receiver.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if float(_duo_potion_toss_cds.get(thrower.team_id, 0.0)) > 0.0:
		return false
	if thrower.global_position.distance_to(receiver.global_position) > 42.0:
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_duo_potion_toss.rpc_id(1, thrower.entity_id, receiver.entity_id)
		return true
	_duo_potion_toss_cds[thrower.team_id] = 24.0
	if local_player != null and thrower.team_id == local_player.team_id:
		_duo_potion_toss_cd = 24.0
	if local_player != null and thrower == local_player:
		local_duo_assists += 1
	var hp_gain := minf(260.0, receiver.max_hp - receiver.hp)
	var arm_gain := minf(160.0, receiver.max_armor - receiver.armor)
	receiver.hp = minf(receiver.max_hp, receiver.hp + 260.0)
	receiver.armor = minf(receiver.max_armor, receiver.armor + 160.0)
	receiver.sync_inventory_now()
	if hp_gain >= 1.0:
		show_heal_number_all(receiver.global_position + Vector3(-0.24, 1.95, 0.0), int(round(hp_gain)), true)
	if arm_gain >= 1.0:
		show_heal_number_all(receiver.global_position + Vector3(0.24, 2.05, 0.0), int(round(arm_gain)), false)
	_spawn_potion_toss_arc(thrower.global_position + Vector3(0.0, 1.35, 0.0), receiver.global_position + Vector3(0.0, 1.15, 0.0))
	if local_player != null and (thrower == local_player or receiver == local_player):
		AudioManager.play_sfx("duo_potion_toss", -2.0)
	else:
		AudioManager.play_sfx_3d("duo_potion_toss", thrower.global_position, -2.0)
	if receiver == local_player and hud != null:
		if hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🧪 %s tossed an Emergency Potion! (+260 HP / +160 Armor)", "🧪 %s โยนขวดยาช่วยชีวิตให้! (+260 HP / +160 เกราะ)") % thrower.display_name, Color(0.40, 0.98, 0.64))
		hud.push_kill_feed(GameConfig.tr_keyed("🧪 %s tossed an Emergency Potion to %s!", "🧪 %s โยนขวดยาฉุกเฉินให้ %s!") % [thrower.display_name, receiver.display_name], Color(0.36, 0.96, 0.62))
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_duo_potion_toss_fx.rpc(thrower.entity_id, receiver.entity_id)
	return true


func _spawn_potion_toss_arc(from_pos: Vector3, to_pos: Vector3) -> void:
	spawn_aoe_ring(to_pos, Color(0.36, 0.98, 0.62), 2.8)
	_vfx_spawn_petal_motes(to_pos + Vector3(0.0, 0.3, 0.0), Color(0.42, 1.0, 0.68), 10, 2.0, 1.6, 0.95)
	if DisplayServer.get_name() == "headless":
		return
	var flask := MeshInstance3D.new()
	var sph := SphereMesh.new()
	sph.radius = 0.20
	sph.height = 0.40
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.32, 0.98, 0.58)
	fmat.emission_enabled = true
	fmat.emission = Color(0.36, 1.0, 0.64)
	fmat.emission_energy_multiplier = 2.6
	sph.material = fmat
	flask.mesh = sph
	flask.position = from_pos
	add_child(flask)
	var mid := (from_pos + to_pos) * 0.5 + Vector3(0.0, 2.8, 0.0)
	var tw := create_tween()
	tw.tween_property(flask, "position", mid, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(flask, "position", to_pos, 0.16).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(flask.queue_free)


func notify_shield_break_all(pos: Vector3, attacker_id: int) -> void:
	_play_shield_break_local(pos, attacker_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_shield_break.rpc(pos, attacker_id)


func _play_shield_break_local(pos: Vector3, attacker_id: int) -> void:
	AudioManager.play_sfx_3d("armor_break", pos, -1.0)
	spawn_aoe_ring(pos, Color(0.24, 0.88, 1.0), 2.8)
	spawn_vfx_burst(pos, Color(0.32, 0.94, 1.0), 1.55)
	if local_player != null and attacker_id == local_player.entity_id:
		AudioManager.play_local_shield_break_confirm()
		if hud != null and hud.has_method("push_combat_popup") and not hud.has_method("on_armor_break_confirm"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🛡️ SHIELD BREAK!", "🛡️ เกราะแตก! (SHIELD BREAK!)"), Color(0.28, 0.92, 1.0))


func find_nearest_interaction(pos: Vector3, max_range: float) -> Dictionary:
	var best_node: Node = null
	var best_pickup: LootPickup = null
	var best_d := max_range * max_range

	for p in pickups.values():
		if not is_instance_valid(p) or p.picked_up:
			continue
		var d2 := pos.distance_squared_to(p.global_position)
		if d2 < best_d:
			best_d = d2
			best_node = p
			best_pickup = p

	for ch in world_builder.chests:
		if not is_instance_valid(ch) or ch.is_opened:
			continue
		var d2 := pos.distance_squared_to(ch.global_position)
		if d2 < best_d:
			best_d = d2
			best_node = ch
			best_pickup = null

	for f in world_builder.forges:
		if not is_instance_valid(f):
			continue
		var d2 := pos.distance_squared_to(f.global_position)
		if d2 < best_d:
			best_d = d2
			best_node = f
			best_pickup = null

	for i in range(active_field_anvils.size() - 1, -1, -1):
		var fa_raw = active_field_anvils[i]
		if not is_instance_valid(fa_raw):
			active_field_anvils.remove_at(i)
			continue
		var fa := fa_raw as ForgeStation
		var d2fa := pos.distance_squared_to(fa.global_position)
		if d2fa < best_d:
			best_d = d2fa
			best_node = fa
			best_pickup = null

	for ev in realm_events:
		if not is_instance_valid(ev) or ev.is_claimed:
			continue
		var d2 := pos.distance_squared_to(ev.global_position)
		if d2 < best_d:
			best_d = d2
			best_node = ev
			best_pickup = null

	if world_builder != null and not world_builder.catbus_stops.is_empty():
		for cstop in world_builder.catbus_stops:
			if is_instance_valid(cstop):
				var d2 := pos.distance_squared_to(cstop.global_position)
				if d2 < best_d:
					best_d = d2
					best_node = cstop
					best_pickup = null

	if is_cozy_vending_enabled():
		if world_builder != null and world_builder.spirit_express_docked and not _express_ticket_claimed and is_instance_valid(world_builder.spirit_express_train_node):
			var d2ex := pos.distance_squared_to(world_builder.spirit_express_train_node.global_position)
			if d2ex < 12.0 * 12.0 and d2ex < best_d + 25.0:
				best_d = d2ex
				best_node = world_builder.spirit_express_train_node
				best_pickup = null

		if world_builder != null and world_builder.tidal_treasure_active and is_instance_valid(world_builder.tidal_treasure_node):
			var d2tt := pos.distance_squared_to(world_builder.tidal_treasure_node.global_position)
			if d2tt < 10.5 * 10.5 and d2tt < best_d + 30.0:
				best_d = d2tt
				best_node = world_builder.tidal_treasure_node
				best_pickup = null

		if world_builder != null and world_builder.moon_parcel_active and not world_builder.moon_parcel_falling and is_instance_valid(world_builder.moon_parcel_node):
			var d2mp := pos.distance_squared_to(world_builder.moon_parcel_node.global_position)
			if d2mp < 9.5 * 9.5 and d2mp < best_d + 30.0:
				best_d = d2mp
				best_node = world_builder.moon_parcel_node
				best_pickup = null

	# Wave 3: Watchtower Updraft Crystals ([E] launch or step-on into Wind Glider flight!)
	if world_builder != null and not world_builder.watchtower_updraft_nodes.is_empty():
		for unode in world_builder.watchtower_updraft_nodes:
			if is_instance_valid(unode):
				var d2u := pos.distance_squared_to(unode.global_position)
				if d2u < 5.0 * 5.0 and d2u < best_d + 12.0:
					best_d = d2u
					best_node = unode
					best_pickup = null

	# Round 53: Volcanic Thermal Geyser Vents ([E] launch or step-on into Wind Glider flight!)
	if world_builder != null and "volcanic_geyser_nodes" in world_builder and not world_builder.volcanic_geyser_nodes.is_empty():
		for gnode in world_builder.volcanic_geyser_nodes:
			if is_instance_valid(gnode):
				var d2g := pos.distance_squared_to(gnode.global_position)
				if d2g < 5.5 * 5.5 and d2g < best_d + 14.0:
					best_d = d2g
					best_node = gnode
					best_pickup = null

	# Round 54: 3 Golden Sky-Lift Mooring Towers ([E] or step-on launch up to Laputa Sky Citadel!)
	if world_builder != null and "sky_lift_nodes" in world_builder and not world_builder.sky_lift_nodes.is_empty():
		for snode in world_builder.sky_lift_nodes:
			if is_instance_valid(snode):
				var d2s := pos.distance_squared_to(snode.global_position)
				if d2s < 5.5 * 5.5 and d2s < best_d + 16.0:
					best_d = d2s
					best_node = snode
					best_pickup = null

	# Round 55: Landed Royal Sky Airship Parachute Crates ([E] open for Epic/Mythic + 85 Shards + 2 Potions!)
	for cr_raw in airship_crates:
		if not (cr_raw is Node3D) or not is_instance_valid(cr_raw):
			continue
		var cr := cr_raw as Node3D
		if not bool(cr.get_meta("is_landed", false)) or bool(cr.get_meta("is_opened", false)):
			continue
		var d2cr := pos.distance_squared_to(cr.global_position)
		if d2cr < 6.0 * 6.0 and d2cr < best_d + 24.0:
			best_d = d2cr
			best_node = cr
			best_pickup = null

	# Round 55: 5 Interactive Guild Bounty Notice Boards ([E] accept 60s Bounty Hunt Contract!)
	if world_builder != null and "bounty_board_nodes" in world_builder and not world_builder.bounty_board_nodes.is_empty():
		for bb_nd in world_builder.bounty_board_nodes:
			if is_instance_valid(bb_nd):
				var d2bb := pos.distance_squared_to(bb_nd.global_position)
				if d2bb < 5.2 * 5.2 and d2bb < best_d + 16.0:
					best_d = d2bb
					best_node = bb_nd
					best_pickup = null

	# Round 55: 3 Laputa Brass Wind-Ring Launcher Pads ([E] or step-on launch into Wind Glider!)
	if world_builder != null and "gale_ring_pads" in world_builder and not world_builder.gale_ring_pads.is_empty():
		for gpad in world_builder.gale_ring_pads:
			if is_instance_valid(gpad):
				var d2gp := pos.distance_squared_to(gpad.global_position)
				if d2gp < 5.2 * 5.2 and d2gp < best_d + 14.0:
					best_d = d2gp
					best_node = gpad
					best_pickup = null

	# Round 61: 3 Interactive Oasis Sun-Sail Launch Pads (step-on or [E] launch!)
	if world_builder != null and "sun_sail_pads" in world_builder and not world_builder.sun_sail_pads.is_empty():
		for spad_raw in world_builder.sun_sail_pads:
			var spad: Dictionary = spad_raw
			var sp_nd: Node3D = spad.get("node") as Node3D
			if is_instance_valid(sp_nd):
				var d2sp := pos.distance_squared_to(sp_nd.global_position)
				if d2sp < 4.8 * 4.8 and d2sp < best_d + 14.0:
					best_d = d2sp
					best_node = sp_nd
					best_pickup = null

	# Round 63/64: Cozy Tour Vending Stalls, Sky Lantern Altars & Wishing Wells (Round 79: active only in Cozy Tour!)
	if is_cozy_vending_enabled():
		if world_builder != null and "night_market_stalls" in world_builder and not world_builder.night_market_stalls.is_empty():
			for nms_raw in world_builder.night_market_stalls:
				var nms: Dictionary = nms_raw
				var nm_nd: Node3D = nms.get("node") as Node3D
				if is_instance_valid(nm_nd):
					var nm_pos: Vector3 = nm_nd.global_position
					var d_xz_nm: float = Vector2(pos.x - nm_pos.x, pos.z - nm_pos.z).length()
					if d_xz_nm <= NIGHT_MARKET_RADIUS and absf(pos.y - nm_pos.y) <= 4.0:
						var d2nm: float = d_xz_nm * d_xz_nm
						if d2nm < best_d + 22.0:
							best_d = d2nm
							best_node = nm_nd
							best_pickup = null

		if world_builder != null and "sky_lantern_altars" in world_builder and not world_builder.sky_lantern_altars.is_empty():
			for sla_raw in world_builder.sky_lantern_altars:
				var sla: Dictionary = sla_raw
				var sl_nd: Node3D = sla.get("node") as Node3D
				if is_instance_valid(sl_nd):
					var sl_pos: Vector3 = sl_nd.global_position
					var d_xz_sl: float = Vector2(pos.x - sl_pos.x, pos.z - sl_pos.z).length()
					if d_xz_sl <= SKY_LANTERN_ALTAR_RADIUS and absf(pos.y - sl_pos.y) <= 4.0:
						var d2sl: float = d_xz_sl * d_xz_sl
						if d2sl < best_d + 24.0:
							best_d = d2sl
							best_node = sl_nd
							best_pickup = null

		if world_builder != null and "wishing_wells" in world_builder and not world_builder.wishing_wells.is_empty():
			for ww_raw in world_builder.wishing_wells:
				var ww: Dictionary = ww_raw
				var ww_nd: Node3D = ww.get("node") as Node3D
				if is_instance_valid(ww_nd):
					var ww_pos: Vector3 = ww_nd.global_position
					var d_xz_ww: float = Vector2(pos.x - ww_pos.x, pos.z - ww_pos.z).length()
					if d_xz_ww <= WISHING_WELL_RADIUS and absf(pos.y - ww_pos.y) <= 4.0:
						var d2ww: float = d_xz_ww * d_xz_ww
						if d2ww < best_d + 24.0:
							best_d = d2ww
							best_node = ww_nd
							best_pickup = null

	# Round 61: Konpeito Starfall Meteor Shower Crystals ([E] harvest within STARFALL_HARVEST_RADIUS = 4.2m!)
	for sc_raw in starfall_crystals:
		var sc: Dictionary = sc_raw
		if bool(sc.get("harvested", false)):
			continue
		var sc_nd: Node3D = sc.get("node") as Node3D
		if not is_instance_valid(sc_nd):
			continue
		var sc_pos: Vector3 = sc.get("pos", sc_nd.global_position)
		var d_xz_sc: float = Vector2(pos.x - sc_pos.x, pos.z - sc_pos.z).length()
		if d_xz_sc <= STARFALL_HARVEST_RADIUS and absf(pos.y - sc_pos.y) <= 4.0:
			var d2sc: float = d_xz_sc * d_xz_sc
			if d2sc < best_d + 28.0:
				best_d = d2sc
				best_node = sc_nd
				best_pickup = null

	# Wave 1 + Round 53: 5 Consolidated Regional Elemental Shrines (1 per biome, [E] 1.5s channel)
	for sh_info in get_regional_shrine_nodes():
		var sh_nd: Node3D = sh_info["node"] as Node3D
		if is_instance_valid(sh_nd):
			var d2sh := pos.distance_squared_to(sh_nd.global_position)
			if d2sh < 10.5 * 10.5 and d2sh < best_d + 40.0:
				best_d = d2sh
				best_node = sh_nd
				best_pickup = null

	# Round 57: Golden Vault Key pickups ([E] or walk-over within 2.4m!)
	for k_raw in vault_key_pickups:
		if not (k_raw is Node3D) or not is_instance_valid(k_raw):
			continue
		var k_nd := k_raw as Node3D
		if bool(k_nd.get_meta("collected", false)):
			continue
		var d2k := pos.distance_squared_to(k_nd.global_position)
		if d2k < 4.4 * 4.4 and d2k < best_d + 20.0:
			best_d = d2k
			best_node = k_nd
			best_pickup = null

	# Round 57: 3 Unlockable Ancient Spirit Vaults ([E] unlock with Golden Vault Key!)
	if world_builder != null and "spirit_vaults" in world_builder:
		for sv_idx in range(world_builder.spirit_vaults.size()):
			var sv: Dictionary = world_builder.spirit_vaults[sv_idx]
			if bool(sv.get("is_unlocked", false)):
				continue
			var sv_nd: Node3D = sv.get("node") as Node3D
			if not is_instance_valid(sv_nd):
				continue
			var sv_door_w: Vector3 = sv_nd.global_transform * Vector3(0.0, 1.0, 1.8)
			var d_xz_sv: float = Vector2(pos.x - sv_door_w.x, pos.z - sv_door_w.z).length()
			if d_xz_sv <= 5.2 and absf(pos.y - sv_nd.global_position.y) <= 4.5:
				var d2sv: float = d_xz_sv * d_xz_sv
				if d2sv < best_d + 24.0:
					best_d = d2sv
					best_node = sv_nd
					best_pickup = null

	# Round 59: 6 Scenic Interactive Ghibli Fishing Piers (Round 79: Cozy Tour only, gated in BR!)
	var fish_prompt_text: String = ""
	if is_cozy_vending_enabled() and world_builder != null and "fishing_spots" in world_builder:
		var fish_info: Dictionary = _find_nearby_fishing_at_pos(pos, local_player)
		if bool(fish_info.get("valid", false)):
			var f_dist: float = float(fish_info.get("dist", Combatant.FISHING_INTERACT_RADIUS))
			var d2f: float = f_dist * f_dist
			if best_pickup == null and (best_node == null or d2f < best_d + 20.0):
				best_d = d2f
				best_node = fish_info.get("node") as Node
				best_pickup = null
				fish_prompt_text = String(fish_info.get("prompt", ""))

	# Round 57: 4 Bi-Directional Studio Ghibli Sky-Cable Ziplines (within 4.8m XZ of tower or mid-air cable!)
	var zip_prompt_text: String = ""
	if world_builder != null and "zipline_routes" in world_builder:
		var zip_info: Dictionary = _find_nearby_zipline_at_pos(pos, local_player)
		if bool(zip_info.get("valid", false)):
			var z_dist: float = float(zip_info.get("dist_to_board", 4.8))
			var d2z: float = z_dist * z_dist
			if best_node == null or d2z < best_d + 18.0:
				best_d = d2z
				best_node = zip_info.get("node") as Node
				best_pickup = null
				zip_prompt_text = String(zip_info.get("prompt", ""))

	# Round 98: Stoke ally PortableCampfire ([E] spend 15 Shards -> +10s & 1.5x Heal)
	if best_node == null and is_instance_valid(local_player):
		for cf_raw in active_campfires:
			if is_instance_valid(cf_raw) and cf_raw is PortableCampfire:
				var cf_nd := cf_raw as PortableCampfire
				if cf_nd.can_stoke_campfire(local_player) and pos.distance_squared_to(cf_nd.global_position) <= 4.2 * 4.2:
					best_node = cf_nd
					break

	# Round 78: 14 Scenic Mini-POIs Shared Data-Driven Sensory Trigger ([E] warm chime & sparkle/steam, 0 stat bloat!)
	var sensory_poi_prompt: String = ""
	if best_node == null and world_builder != null:
		var best_sp_d2 := INF
		var best_sp_nd: Node3D = null
		var best_sp_id := ""
		for sp_id in SENSORY_MINI_POIS.keys():
			var sp_nd := get_sensory_mini_poi_node(String(sp_id), pos)
			if not is_instance_valid(sp_nd):
				continue
			var sp_r: float = float(SENSORY_MINI_POIS[sp_id].get("radius", 6.4))
			var d_xz_sp := Vector2(pos.x - sp_nd.global_position.x, pos.z - sp_nd.global_position.z).length()
			if d_xz_sp <= sp_r and absf(pos.y - sp_nd.global_position.y) <= 5.0:
				var d2_sp := d_xz_sp * d_xz_sp
				if d2_sp < best_sp_d2:
					best_sp_d2 = d2_sp
					best_sp_nd = sp_nd
					best_sp_id = String(sp_id)
		if is_instance_valid(best_sp_nd):
			best_sp_nd.set_meta("sensory_mini_poi_id", best_sp_id)
			best_node = best_sp_nd
			var s_spec: Dictionary = SENSORY_MINI_POIS[best_sp_id]
			sensory_poi_prompt = GameConfig.tr_keyed("%s [{interact}] Experience %s", "%s [{interact}] สัมผัสบรรยากาศ %s") % [String(s_spec.get("icon", "✨")), String(s_spec.get("title_en" if GameConfig.ui_language == "en" else "title_th", best_sp_id))]

	var prompt := ""
	if best_node != null:
		if best_node is ForgeStation and is_instance_valid(local_player) and (best_node as ForgeStation).can_stoke_bellows(local_player.entity_id, local_player.team_id):
			prompt = GameConfig.tr_keyed("[{interact}] Stoke Forge Bellows (-2s!)", "[{interact}] เร่งไฟเตาหลอม (-2 วิ!)")
		elif best_node.has_method("get_prompt_text"):
			prompt = String(best_node.call("get_prompt_text", local_player)) if best_node is LootPickup else String(best_node.call("get_prompt_text"))
		elif best_node.has_meta("regional_shrine_id"):
			var sid := String(best_node.get_meta("regional_shrine_id"))
			var sp := get_regional_shrine_spec(sid)
			if not sp.is_empty():
				var rem_cd := get_regional_shrine_cd(sid)
				var sh_nm := String(sp.get("title_en", sp["title"])) if GameConfig.ui_language == "en" else String(sp["title"])
				if rem_cd > 0.0:
					prompt = GameConfig.tr_keyed("⏳ %s %s recharging (%ds)", "⏳ %s %s กำลังฟื้นพลัง (%d วิ)") % [String(sp["icon"]), sh_nm, int(ceil(rem_cd))]
				else:
					const _SH_EN := {"meadow_renewal": "+30 HP/s & +12% Spd OOC", "frost_ward": "-35% Storm DMG & +15% Mount", "autumn_gale": "+14% Spd & +15% Jump", "oasis_sunburst": "+14% CD & 110m Radar", "caldera_ember": "+25% Forge & +22% Glide"}
					prompt = GameConfig.tr_keyed("[{interact}] Channel %s (1.5s • %s)", "[{interact}] ร่ายรับพร%s (1.5 วิ • %s)") % [sh_nm, String(_SH_EN.get(sid, sp["blessing_short"])) if GameConfig.ui_language == "en" else String(sp["blessing_short"])]
		elif best_node.has_meta("catbus_stop_idx"):
			prompt = GameConfig.tr_keyed("[{interact}] Ride Catbus Express to Destination", "[{interact}] ขึ้นรถเมล์แมวป่าไปป้ายปลายทาง")
		elif best_node.has_meta("spirit_express_train"):
			prompt = GameConfig.tr_keyed("[{interact}] Claim Spirit Express Ticket", "[{interact}] รับตั๋วรถไฟวิญญาณ Spirit Express")
		elif best_node.has_meta("tidal_treasure_chest"):
			prompt = GameConfig.tr_keyed("[{interact}] Open Tidal Treasure Chest", "[{interact}] เปิดหีบสมบัติลอยทะเล")
		elif best_node.has_meta("moon_parcel_drop") or (world_builder != null and best_node == world_builder.moon_parcel_node):
			prompt = GameConfig.tr_keyed("[{interact}] Open Starlight Moon Parcel", "[{interact}] เปิดกล่องสมบัติแสงจันทร์จากบอลลูน")
		elif best_node.has_meta("watchtower_updraft"):
			var rem_ucd := float(_watchtower_updraft_cds.get(local_player.entity_id, 0.0)) if is_instance_valid(local_player) else 0.0
			if rem_ucd > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Watchtower Wind Crystal recharging (%ds)", "⏳ ผลึกลมหอคอยกำลังฟื้นพลัง (%d วิ)") % int(ceil(rem_ucd))
			else:
				prompt = GameConfig.tr_keyed("[{interact}] Launch via Watchtower Crystal (Wind Glider)", "[{interact}] ทะยานขึ้นฟ้าด้วยผลึกลมหอคอย (Wind Glider)")
		elif best_node.has_meta("volcanic_geyser"):
			var rem_gcd := float(_volcanic_geyser_cds.get(local_player.entity_id, 0.0)) if is_instance_valid(local_player) else 0.0
			if rem_gcd > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Volcanic Geyser building steam (%ds)", "⏳ น้ำพุร้อนภูเขาไฟกำลังสะสมไอน้ำ (%d วิ)") % int(ceil(rem_gcd))
			else:
				prompt = GameConfig.tr_keyed("[{interact}] Launch on Volcanic Geyser (Wind Glider)", "[{interact}] พุ่งขึ้นฟ้าด้วยน้ำพุร้อนภูเขาไฟ (Wind Glider)")
		elif best_node.has_meta("sky_lift_tower"):
			var rem_slcd := float(_sky_lift_cds.get(local_player.entity_id, 0.0)) if is_instance_valid(local_player) else 0.0
			if rem_slcd > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Sky-Lift Tower recharging updraft (%ds)", "⏳ หอสายลมกำลังชาร์จกระแสลม (%d วิ)") % int(ceil(rem_slcd))
			else:
				prompt = GameConfig.tr_keyed("[{interact}] Ascend to Laputa Sky-Castle (Sky-Lift +44m)", "[{interact}] ทะยานขึ้นปราสาทลอยฟ้าลาพิวต้า (Sky-Lift +44 ม.)")
		elif best_node.has_meta("airship_parachute_crate"):
			prompt = GameConfig.tr_keyed("[{interact}] Open Airship Supply Crate (Epic/Mythic + %d Shards + 2 Pots)", "[{interact}] เปิดกล่องเสบียงเรือเหาะ (Epic/Mythic + %d Shards + 2 ยา)") % maxi(1, int(round(85.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))
		elif best_node.has_meta("bounty_notice_board"):
			var lp_id := local_player.entity_id if is_instance_valid(local_player) else -1
			var binfo := get_active_bounty_info(lp_id)
			if bool(binfo.get("active", false)):
				prompt = GameConfig.tr_keyed("🎯 Active Bounty: %s (%ds)", "🎯 กำลังล่าค่าหัว: %s (%d วิ)") % [String(binfo.get("target_name", "")), int(ceil(float(binfo.get("time_left", 0.0))))]
			else:
				var rem_bcd := float(_bounty_accept_cds.get(lp_id, 0.0))
				if rem_bcd > 0.0:
					prompt = GameConfig.tr_keyed("⏳ Bounty Board on cooldown (%ds)", "⏳ กระดานล่าค่าหัวพักคูลดาวน์ (%d วิ)") % int(ceil(rem_bcd))
				else:
					prompt = GameConfig.tr_keyed("[{interact}] Accept Guild Bounty (+%d Shards • Full Armor • +25%% OC)", "[{interact}] รับสัญญาค่าหัวกิลด์ (+%d Shards • เกราะเต็ม • +25%% OC)") % maxi(1, int(round(120.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))
		elif best_node.has_meta("gale_ring_pad"):
			var rem_grcd := float(_gale_ring_cds.get(local_player.entity_id, 0.0)) if is_instance_valid(local_player) else 0.0
			if rem_grcd > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Gale Ring Pad gathering wind (%ds)", "⏳ แท่นวงแหวนสายลมกำลังสะสมลม (%d วิ)") % int(ceil(rem_grcd))
			else:
				prompt = GameConfig.tr_keyed("[{interact}] Launch via Gale Ring Pad (Wind Glider)", "[{interact}] ทะยานขึ้นฟ้าด้วยวงแหวนสายลม (Wind Glider)")
		elif best_node.has_meta("sun_sail_pad"):
			var rem_sscd := float(_sun_sail_cds.get(local_player.entity_id, 0.0)) if is_instance_valid(local_player) else 0.0
			if rem_sscd > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Oasis Sun-Sail gathering wind (%ds)", "⏳ แท่นใบเรือลมโอเอซิสกำลังรวมลม (%d วิ)") % int(ceil(rem_sscd))
			else:
				prompt = GameConfig.tr_keyed("⛵ [{interact}] Launch on Sun-Sail Pad (Wind Glider)", "⛵ [{interact}] แท่นใบเรือลมทะยานฟ้า (Wind Glider)")
		elif best_node.has_meta("night_market_stall"):
			var nm_sid: String = String(best_node.get_meta("night_market_stall_id", ""))
			var lp_nm_id: int = local_player.entity_id if is_instance_valid(local_player) else -1
			var rem_nmcd: float = get_night_market_cd(lp_nm_id, nm_sid)
			if rem_nmcd > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Ramen Stall simmering fresh broth (%ds)", "⏳ ร้านราเมงกำลังเคี่ยวน้ำซุปรอบใหม่ (%d วิ)") % int(ceil(rem_nmcd))
			elif GameConfig.match_pace == "explore":
				prompt = GameConfig.tr_keyed("🍜 [{interact}] Free Festival Ramen & Dango! (+350 HP/+250 Armor • 30s Vigor)", "🍜 [{interact}] ชิมราเมงและดังโงะฟรี! (+350 HP/+250 เกราะ • พลังเทศกาล 30 วิ)")
			elif is_instance_valid(local_player) and local_player.shards >= NIGHT_MARKET_COST_SHARDS:
				prompt = GameConfig.tr_keyed("🍜 [{interact}] Buy Ramen & Dango (%d Shards • +350 HP/+250 Armor • +10%% Fire Rate 30s)", "🍜 [{interact}] ซื้อราเมงและดังโงะ (%d Shards • +350 HP/+250 เกราะ • +10%% ยิงไว 30 วิ)") % NIGHT_MARKET_COST_SHARDS
			else:
				var cur_sh: int = local_player.shards if is_instance_valid(local_player) else 0
				prompt = GameConfig.tr_keyed("🍜 Ramen & Dango Stall (Costs %d Shards • Have %d)", "🍜 ร้านราเมงและดังโงะ (ต้องใช้ %d Shards • มี %d)") % [NIGHT_MARKET_COST_SHARDS, cur_sh]
		elif best_node.has_meta("sky_lantern_altar"):
			var sl_aid: String = String(best_node.get_meta("sky_lantern_altar_id", ""))
			var rem_slcd_a: float = get_sky_lantern_altar_cd(sl_aid)
			if rem_slcd_a > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Sky Lantern Altar preparing lanterns (%ds)", "⏳ แท่นปล่อยโคมลอยกำลังเตรียมโคมชุดใหม่ (%d วิ)") % int(ceil(rem_slcd_a))
			else:
				prompt = GameConfig.tr_keyed("🏮 [{interact}] Release Sky Lantern (+30 OC • 85m Radar Scan)", "🏮 [{interact}] ปล่อยโคมลอยขอพร (+30 OC • สแกนศัตรู 85 ม.)")
		elif best_node.has_meta("wishing_well"):
			var ww_id_p: String = String(best_node.get_meta("wishing_well_id", ""))
			var lp_ww_id: int = local_player.entity_id if is_instance_valid(local_player) else -1
			var rem_wwcd_p: float = get_wishing_well_cd(lp_ww_id, ww_id_p)
			if rem_wwcd_p > 0.0:
				prompt = GameConfig.tr_keyed("⏳ Wishing Well recharging (%ds)", "⏳ บ่อน้ำอธิษฐานกำลังฟื้นพลังพร (%d วิ)") % int(ceil(rem_wwcd_p))
			elif GameConfig.match_pace == "explore":
				prompt = GameConfig.tr_keyed("⛲ [{interact}] Toss Free Wish Coin! (4-Tier Omikuji Blessing)", "⛲ [{interact}] โยนเหรียญอธิษฐานฟรี! (สุ่มพรโอมิคุจิ 4 ระดับ)")
			elif is_instance_valid(local_player) and local_player.shards >= WISHING_WELL_COST_SHARDS:
				prompt = GameConfig.tr_keyed("⛲ [{interact}] Wish at Sacred Well (%d Shards • 4-Tier Omikuji)", "⛲ [{interact}] อธิษฐานบ่อน้ำศักดิ์สิทธิ์ (%d Shards • พรโอมิคุจิ 4 ระดับ)") % WISHING_WELL_COST_SHARDS
			else:
				var cur_sh_ww: int = local_player.shards if is_instance_valid(local_player) else 0
				prompt = GameConfig.tr_keyed("⛲ Sacred Wishing Well (Costs %d Shards • Have %d)", "⛲ บ่อน้ำอธิษฐาน (ต้องใช้ %d Shards • มี %d)") % [WISHING_WELL_COST_SHARDS, cur_sh_ww]
		elif best_node.has_meta("starfall_crystal"):
			var is_gold_sc: bool = bool(best_node.get_meta("is_golden", false))
			if is_gold_sc:
				prompt = GameConfig.tr_keyed("☄️ [{interact}] Claim Golden Star Crystal (+95 Shards • Legendary • Key)", "☄️ [{interact}] เก็บผลึกดาวทอง (+95 Shards • อาวุธตำนาน • กุญแจ)")
			else:
				prompt = GameConfig.tr_keyed("☄️ [{interact}] Claim Konpeito Crystal (+95 Shards • +25 OC • Pot)", "☄️ [{interact}] เก็บผลึกดาวคอนเปโตะ (+95 Shards • +25 OC • ยา)")
		elif best_node.has_meta("vault_key_pickup"):
			prompt = GameConfig.tr_keyed("🔑 [{interact}] Pick up Spirit Vault Key", "🔑 [{interact}] เก็บกุญแจห้องนิรภัยวิญญาณ")
		elif best_node.has_meta("spirit_vault_idx"):
			var sv_nm: String = String(best_node.get_meta("spirit_vault_name", GameConfig.tr_keyed("Spirit Vault", "ห้องนิรภัยวิญญาณ")))
			var has_key: bool = is_instance_valid(local_player) and local_player.vault_keys >= 1
			if has_key:
				prompt = GameConfig.tr_keyed("🔑 [{interact}] Unlock %s (Uses 1 Key)", "🔑 [{interact}] ไข%s (ใช้กุญแจ 1 ดอก)") % sv_nm
			else:
				prompt = GameConfig.tr_keyed("🔒 Requires Spirit Vault Key (Boss / Airship Crate / Laputa)", "🔒 ต้องใช้กุญแจวิญญาณ (ล่าบอส / กล่องเรือเหาะ / ลาพิวต้า)")
		elif best_node.has_meta("zipline_tower") or best_node.has_meta("zipline_route_idx"):
			prompt = zip_prompt_text if not zip_prompt_text.is_empty() else GameConfig.tr_keyed("🚠 [{interact}] Ride Sky-Cable Zipline", "🚠 [{interact}] โหนสายเคเบิล")
		elif best_node.has_meta("fishing_spot") or best_node.has_meta("fishing_spot_idx"):
			prompt = fish_prompt_text if not fish_prompt_text.is_empty() else GameConfig.tr_keyed("🎣 [{interact}] Spirit Fishing", "🎣 [{interact}] ตกปลาวิญญาณ")
		elif best_node.has_meta("sensory_mini_poi_id"):
			prompt = sensory_poi_prompt if not sensory_poi_prompt.is_empty() else GameConfig.tr_keyed("✨ [{interact}] Experience Landmark", "✨ [{interact}] สัมผัสบรรยากาศแลนด์มาร์ก")
	return {"interactable": best_node, "pickup": best_pickup, "prompt": prompt}


# --- PROJECTILES & COMBAT ---

func spawn_projectile_for_all(owner_id: int, owner_team: int, origin: Vector3, vel: Vector3, grav: float, dmg: float, splash: float, kb: float, ptype: String, is_power_shot: bool = false) -> Projectile:
	var proj := _spawn_projectile_local(owner_id, owner_team, origin, vel, grav, dmg, splash, kb, ptype, is_power_shot)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_projectile.rpc(owner_id, owner_team, origin, vel, grav, dmg, splash, kb, ptype, is_power_shot)
	return proj


func _spawn_projectile_local(owner_id: int, owner_team: int, origin: Vector3, vel: Vector3, grav: float, dmg: float, splash: float, kb: float, ptype: String, is_power_shot: bool = false) -> Projectile:
	var proj := Projectile.new()
	proj.owner_id = owner_id
	proj.owner_team = owner_team
	var owner_c: Combatant = combatants.get(owner_id) as Combatant
	proj.owner_is_bot = (is_instance_valid(owner_c) and owner_c.is_bot)
	proj.world_ref = self
	proj.is_mythic = (is_instance_valid(owner_c) and owner_c.weapon_rarity >= 3)
	if "is_power_shot" in proj:
		proj.set("is_power_shot", is_power_shot)
	if is_power_shot and "is_crit" in proj:
		proj.set("is_crit", true)
	proj.damage = dmg
	if is_instance_valid(owner_c) and ptype in ["axe", "arcane", "sniper", "arrow"]:
		proj.base_weapon_dmg = float(owner_c.get_weapon_def()["damage"])
	proj.velocity = vel
	proj.gravity_accel = grav
	proj.splash_radius = splash
	proj.knockback_force = kb
	proj.proj_type = ptype
	proj.position = origin
	proj.hit_impact.connect(_on_projectile_impact)
	add_child(proj)

	var sfx_nm := String(AudioManager.call("get_projectile_sfx", ptype)) if AudioManager.has_method("get_projectile_sfx") else ("fireball_cast" if ptype == "fireball" else ("sniper_shot" if ptype == "sniper" else ("axe_swing" if (ptype == "axe" or ptype == "throw_axe") else ("arcane_flow_stack" if ptype == "arcane" else ("assassin_shadow_chime" if ptype == "concussion" else "bow_shoot")))))
	AudioManager.play_sfx_3d(sfx_nm, origin)
	if local_player != null and owner_id == local_player.entity_id and hud != null and hud.has_method("trigger_crosshair_bloom"):
		hud.call("trigger_crosshair_bloom", 1.0)
	return proj


func _on_projectile_impact(proj: Projectile, hit_pos: Vector3, direct_target: Node) -> void:
	var col := proj.get_effect_color()
	spawn_vfx_burst(hit_pos, col, 2.2 if proj.splash_radius > 0.0 else 0.85)
	if proj.splash_radius > 0.0:
		spawn_aoe_ring(hit_pos + Vector3(0.0, 0.14, 0.0), col, proj.splash_radius)
		AudioManager.play_sfx_3d("fireball_explode", hit_pos)

	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		return

	var hit_any := false
	var hit_chicken := false
	var any_crit := false
	var any_headshot := false
	var atk_owner: Combatant = combatants.get(proj.owner_id) as Combatant
	var direct_hit_handled: Combatant = null
	var direct_prop_handled: TacticalProp = null
	var dummy_feedback_sent := false

	# Round 59: Direct projectile hit on Scurrying Soot-Sprite Gold Carrier (Loot Goblin!)
	if is_instance_valid(direct_target) and direct_target.has_meta("soot_gold_goblin"):
		var goblin_dmg: float = proj.damage
		if is_instance_valid(atk_owner) and proj.proj_type in ["axe", "arcane", "sniper", "arrow"]:
			goblin_dmg *= atk_owner.consume_sky_ambush_strike(hit_pos)
		if damage_soot_gold_goblin(goblin_dmg, atk_owner):
			_send_hit_feedback(proj.owner_id, false, proj.is_crit or proj.is_power_shot, false)
		return

	# Round 55: Shootable Airship Parachute Crate hit -> pops ParachuteCanopy & triples fall speed!
	if is_instance_valid(direct_target) and direct_target.has_meta("airship_parachute_crate"):
		if pop_airship_crate_parachute(direct_target as Node3D, proj.owner_id):
			spawn_vfx_burst_all(hit_pos, Color(1.0, 0.72, 0.24), 1.65)
			_send_hit_feedback(proj.owner_id, false, true, false)
		return

	# Round 54: Direct projectile hit on TacticalProp (Frost/Ember Barrels & Turnip-Head Training Dummies!)
	if direct_target is TacticalProp:
		var tp := direct_target as TacticalProp
		if not tp.is_exploded:
			var prop_dmg := proj.damage
			var prop_hs := false
			var prop_crit := false
			if proj.has_method("compute_direct_hit_damage"):
				var dh_tp: Dictionary = proj.call("compute_direct_hit_damage", tp, hit_pos)
				prop_dmg = float(dh_tp.get("damage", proj.damage))
				prop_hs = bool(dh_tp.get("is_headshot", false))
				prop_crit = bool(dh_tp.get("is_crit", false))
			if tp.prop_kind == "training_dummy" and is_instance_valid(atk_owner):
				if proj.proj_type == "sniper" and atk_owner.class_id == "assassin" and atk_owner.global_position.distance_to(hit_pos) >= 26.0:
					prop_dmg *= 1.16
					prop_crit = true
				elif proj.proj_type == "arrow" and atk_owner.class_id == "hunter" and atk_owner._speed_boost_timer > 0.0:
					prop_dmg *= 1.12
					prop_crit = true
			if is_instance_valid(atk_owner) and proj.proj_type in ["axe", "arcane", "sniper", "arrow"]:
				prop_dmg *= atk_owner.consume_sky_ambush_strike(hit_pos)
			if prop_crit:
				any_crit = true
				any_headshot = any_headshot or prop_hs
				spawn_vfx_burst_all(hit_pos, Color(1.0, 0.84, 0.22), 1.35)
			tp.take_prop_damage(prop_dmg, atk_owner, hit_pos, prop_hs, false)
			direct_prop_handled = tp
			if tp.prop_kind == "training_dummy":
				dummy_feedback_sent = true
			hit_any = true

	# Wave 1: Fix dead `throw_axe` direct-hit branch — resolve direct hit FIRST before AoE splash, and skip `direct_target` in splash loop!
	if proj.proj_type == "throw_axe" and direct_target is Combatant:
		var axe_victim := direct_target as Combatant
		if axe_victim.team_id != proj.owner_team and axe_victim.life_state != Combatant.LifeState.ELIMINATED:
			var axe_dmg := proj.damage
			var axe_crit := true
			var axe_hs := false
			if proj.has_method("compute_direct_hit_damage"):
				var dh_axe: Dictionary = proj.call("compute_direct_hit_damage", axe_victim, hit_pos)
				axe_dmg = float(dh_axe.get("damage", proj.damage))
				axe_hs = bool(dh_axe.get("is_headshot", false))
				axe_crit = axe_crit or bool(dh_axe.get("is_crit", false))
			var bot_m_axe: float = 1.0
			if is_instance_valid(atk_owner) and atk_owner.is_bot and not axe_victim.is_bot:
				bot_m_axe = float(GameConfig.get_bot_difficulty_preset().get("dmg_mult", GameConfig.BOT_VS_PLAYER_DAMAGE_MULT))
				axe_dmg *= bot_m_axe
			any_crit = true
			any_headshot = any_headshot or axe_hs
			spawn_vfx_burst_all(hit_pos, Color(1.0, 0.84, 0.22), 1.45)
			if NetworkManager.is_networked:
				_rpc_play_sfx_pos.rpc("crit_hit", hit_pos)
			else:
				AudioManager.play_sfx_3d("crit_hit", hit_pos, -2.0)
			hit_chicken = hit_chicken or (axe_victim.life_state == Combatant.LifeState.CHICKEN)
			var axe_kb: Vector3 = ((axe_victim.global_position - hit_pos).normalized() * proj.knockback_force) if proj.knockback_force > 0.0 else Vector3.ZERO
			axe_victim.apply_damage_authority(axe_dmg, proj.owner_id, hit_pos, axe_kb, false, axe_crit, false, 0.0, 360.0 * bot_m_axe, axe_hs)
			direct_hit_handled = axe_victim
			hit_any = true

	# Round 88 Boss PvPvE Fix: Handle direct WorldBoss hits BEFORE splash falloff (so throw_axe/fireball/blast_arrow direct hits get full damage + BossCore crits!)
	# and capture Empowered Strike element BEFORE consume_sky_ambush_strike() clears it!
	var direct_boss_handled: WorldBoss = null
	if direct_target is WorldBoss:
		var b_direct := direct_target as WorldBoss
		if b_direct.is_alive and proj.owner_team != WorldBoss.BOSS_TEAM_ID:
			var boss_dmg_d: float = proj.damage
			var emp_elem_pre: String = ""
			if is_instance_valid(atk_owner):
				emp_elem_pre = atk_owner.empowered_strike_element
				if proj.proj_type in ["axe", "arcane", "sniper", "arrow"]:
					boss_dmg_d *= atk_owner.consume_sky_ambush_strike(hit_pos)
			if not emp_elem_pre.is_empty() and b_direct.has_method("set_pending_hit_element"):
				b_direct.call("set_pending_hit_element", emp_elem_pre)
			if b_direct.has_method("set_pending_hit_ray_dir"):
				b_direct.call("set_pending_hit_ray_dir", proj.velocity)
			b_direct.apply_damage_authority(boss_dmg_d, proj.owner_id, hit_pos)
			if b_direct.last_hit_was_core_crit:
				any_crit = true
			if is_instance_valid(atk_owner) and atk_owner.starforged_weapon:
				atk_owner.play_starforged_hit_ring(hit_pos)
			direct_boss_handled = b_direct
			hit_any = true

	if proj.splash_radius > 0.0:
		# Round 59: Splash projectiles also damage the Scurrying Soot-Sprite Gold Carrier!
		if soot_goblin_active and is_instance_valid(soot_goblin_node):
			var gd_sp: float = hit_pos.distance_to(soot_goblin_node.global_position + Vector3(0.0, 0.72, 0.0))
			if gd_sp <= proj.splash_radius + SOOT_GOBLIN_HIT_RADIUS:
				var gfall: float = lerpf(1.0, 0.50, clampf(gd_sp / (proj.splash_radius + SOOT_GOBLIN_HIT_RADIUS), 0.0, 1.0))
				if damage_soot_gold_goblin(proj.damage * gfall, atk_owner):
					hit_any = true
		# Round 55: Splash projectiles can also pop descending Airship Parachute Crates in midair!
		for cr_sp_raw in airship_crates:
			if cr_sp_raw is Node3D and is_instance_valid(cr_sp_raw):
				var cr_sp := cr_sp_raw as Node3D
				if not bool(cr_sp.get_meta("is_landed", false)) and not bool(cr_sp.get_meta("parachute_popped", false)):
					if hit_pos.distance_to(cr_sp.global_position + Vector3(0.0, 2.2, 0.0)) <= proj.splash_radius + 2.6:
						if pop_airship_crate_parachute(cr_sp, proj.owner_id):
							hit_any = true
							any_crit = true
		var splash_space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state if (is_inside_tree() and get_world_3d() != null) else null
		for c in combatants.values():
			if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			if c.team_id == proj.owner_team or c == direct_hit_handled:
				continue
			var d := hit_pos.distance_to(c.global_position + Vector3(0.0, 0.9, 0.0))
			if d <= proj.splash_radius:
				if splash_space != null and not proj.has_splash_los(splash_space, hit_pos, c):
					continue
				var falloff := lerpf(1.0, 0.45, clampf(d / proj.splash_radius, 0.0, 1.0))
				var kb_vec: Vector3 = ((c.global_position - hit_pos).normalized() * proj.knockback_force) if proj.knockback_force > 0.0 else Vector3.ZERO
				var splash_dmg := proj.damage * falloff
				if is_instance_valid(atk_owner) and atk_owner.is_bot and not c.is_bot:
					splash_dmg *= float(GameConfig.get_bot_difficulty_preset().get("dmg_mult", GameConfig.BOT_VS_PLAYER_DAMAGE_MULT))
				hit_chicken = hit_chicken or (c.life_state == Combatant.LifeState.CHICKEN)
				c.apply_damage_authority(splash_dmg, proj.owner_id, hit_pos, kb_vec)
				hit_any = true
		for wb_cand in get_all_world_bosses():
			if is_instance_valid(wb_cand) and wb_cand != direct_boss_handled and wb_cand.is_alive and proj.owner_team != WorldBoss.BOSS_TEAM_ID:
				var bd := hit_pos.distance_to(wb_cand.global_position + Vector3(0.0, 2.0, 0.0))
				if bd <= proj.splash_radius + 1.5:
					var bfall := lerpf(1.0, 0.55, clampf(bd / (proj.splash_radius + 1.5), 0.0, 1.0))
					wb_cand.apply_damage_authority(proj.damage * bfall, proj.owner_id, hit_pos)
					if is_instance_valid(atk_owner) and atk_owner.starforged_weapon:
						atk_owner.play_starforged_hit_ring(hit_pos)
					hit_any = true
		if world_builder != null and "tactical_props" in world_builder:
			for tp_raw in world_builder.tactical_props:
				if not is_instance_valid(tp_raw) or not (tp_raw is TacticalProp):
					continue
				var tp_sp := tp_raw as TacticalProp
				if tp_sp == direct_prop_handled or tp_sp.is_exploded:
					continue
				var td := hit_pos.distance_to(tp_sp.global_position + Vector3(0.0, 0.85, 0.0))
				if td <= proj.splash_radius + 0.65:
					var tfall := lerpf(1.0, 0.50, clampf(td / (proj.splash_radius + 0.65), 0.0, 1.0))
					tp_sp.take_prop_damage(proj.damage * tfall, atk_owner, hit_pos, false, false)
					if is_instance_valid(atk_owner) and atk_owner.starforged_weapon:
						atk_owner.play_starforged_hit_ring(hit_pos)
					if tp_sp.prop_kind == "training_dummy":
						dummy_feedback_sent = true
					hit_any = true
	elif direct_target is Combatant:
		var victim := direct_target as Combatant
		if victim.team_id != proj.owner_team and victim.life_state != Combatant.LifeState.ELIMINATED:
			var final_dmg := proj.damage
			var is_crit := false
			var is_headshot := false
			if proj.has_method("compute_direct_hit_damage"):
				var dh: Dictionary = proj.call("compute_direct_hit_damage", victim, hit_pos)
				final_dmg = float(dh.get("damage", proj.damage))
				is_headshot = bool(dh.get("is_headshot", false))
				is_crit = bool(dh.get("is_crit", false))
			else:
				if "is_headshot" in proj and bool(proj.get("is_headshot")):
					is_headshot = true
					is_crit = true
				if "is_crit" in proj and bool(proj.get("is_crit")):
					is_crit = true
			if "is_power_shot" in proj and bool(proj.get("is_power_shot")):
				is_crit = true

			var atk_c: Combatant = combatants.get(proj.owner_id)
			# Assassin Passive (Phantom Stride): +16% precision crit on long-range sniper hits (>=26m)
			if proj.proj_type == "sniper" and atk_c != null and atk_c.class_id == "assassin":
				if atk_c.global_position.distance_to(hit_pos) >= 26.0:
					final_dmg *= 1.16
					is_crit = true
			# Hunter Wild Trail Crit: +12% empowered arrow hit right after Dodge Roll
			elif proj.proj_type == "arrow" and atk_c != null and atk_c.class_id == "hunter" and atk_c._speed_boost_timer > 0.0:
				final_dmg *= 1.12
				is_crit = true
			# Round 75: Empowered Strike (+20% DMG + Elemental Prime, non-stacking) & Hard Outgoing Cap (<=2.15x / <=2.75x HS) execute once inside CombatDamagePipeline (apply_damage_authority)!
			# Wave 1: NEVER auto-crit purely because `final_dmg >= 360.0`! Only explicit headshot / power_shot / class crit triggers is_crit.

			if is_crit:
				any_crit = true
				any_headshot = any_headshot or is_headshot
				spawn_vfx_burst_all(hit_pos, Color(1.0, 0.84, 0.22), 1.45)
				if NetworkManager.is_networked:
					_rpc_play_sfx_pos.rpc("crit_hit", hit_pos)
				else:
					AudioManager.play_sfx_3d("crit_hit", hit_pos, -2.0)
			hit_chicken = (victim.life_state == Combatant.LifeState.CHICKEN)
			var base_w_cap: float = proj.base_weapon_dmg if ("base_weapon_dmg" in proj) else 0.0
			if is_instance_valid(atk_owner) and atk_owner.is_bot and not victim.is_bot:
				var bot_m: float = float(GameConfig.get_bot_difficulty_preset().get("dmg_mult", GameConfig.BOT_VS_PLAYER_DAMAGE_MULT))
				final_dmg *= bot_m
				if base_w_cap > 0.0:
					base_w_cap *= bot_m
			victim.apply_damage_authority(final_dmg, proj.owner_id, hit_pos, Vector3.ZERO, false, is_crit, false, 0.0, base_w_cap, is_headshot)
			hit_any = true

	# Mage Passive (Arcane Surge): landing projectile hits shaves up to 0.45s/sec off ability cooldowns
	if hit_any:
		var atk_m: Combatant = combatants.get(proj.owner_id)
		if atk_m != null and atk_m.class_id == "mage":
			if atk_m.has_method("apply_arcane_cooldown_shave"):
				atk_m.call("apply_arcane_cooldown_shave", 0.45)
			else:
				atk_m.move_ab_cd = maxf(0.0, atk_m.move_ab_cd - 0.45)
				atk_m.combat_ab_cd = maxf(0.0, atk_m.combat_ab_cd - 0.45)

	if hit_any and not dummy_feedback_sent:
		if any_headshot and local_player != null and proj.owner_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
			var hs_m := float(local_player.call("get_headshot_mult")) if local_player.has_method("get_headshot_mult") else 1.35
			hud.call("push_combat_popup", "🎯 HEADSHOT! (%.2fx CRIT)" % hs_m, Color(1.0, 0.88, 0.26))
		_send_hit_feedback(proj.owner_id, hit_chicken, any_crit, any_headshot)


func _send_hit_feedback(attacker_id: int, is_chicken: bool, is_crit: bool = false, is_headshot: bool = false) -> void:
	if local_player != null and attacker_id == local_player.entity_id:
		_notify_local_hit(is_chicken, is_crit, is_headshot)
	elif NetworkManager.is_networked and multiplayer.is_server():
		var attacker: Combatant = combatants.get(attacker_id) as Combatant
		if attacker != null and not attacker.is_bot and attacker_id > 1:
			_rpc_hit_feedback.rpc_id(attacker_id, is_chicken, is_crit, is_headshot)


func _build_aoe_los_excludes() -> Array[RID]:
	var excludes: Array[RID] = []
	for cc_ex in combatants.values():
		if cc_ex is Combatant and is_instance_valid(cc_ex):
			var crid: RID = (cc_ex as Combatant).get_rid()
			if crid.is_valid():
				excludes.append(crid)
	return excludes


func has_aoe_line_of_sight_for_target(center: Vector3, c: Combatant) -> bool:
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state if (is_inside_tree() and get_world_3d() != null) else null
	if space == null:
		return true
	return _has_aoe_line_of_sight(space, center, c, _build_aoe_los_excludes())


func _has_aoe_line_of_sight(space: PhysicsDirectSpaceState3D, center: Vector3, c: Combatant, excludes: Array[RID]) -> bool:
	if space == null or not is_instance_valid(c):
		return true
	var from_pt: Vector3 = center + Vector3(0.0, 0.35, 0.0)
	if from_pt.distance_squared_to(c.global_position + Vector3(0.0, 0.9, 0.0)) <= 1.25 * 1.25:
		return true
	var low_p: bool = c.has_method("is_low_profile") and bool(c.call("is_low_profile"))
	var targets: Array[Vector3] = [c.global_position + Vector3(0.0, 0.72 if low_p else 1.05, 0.0)]
	if not low_p:
		targets.append(c.global_position + Vector3(0.0, 1.48, 0.0))
	for tgt_pt in targets:
		var q := PhysicsRayQueryParameters3D.create(from_pt, tgt_pt, 1)
		q.collide_with_areas = false
		q.collide_with_bodies = true
		q.exclude = excludes
		var res := space.intersect_ray(q)
		if res.is_empty():
			return true
		var col: Object = res.get("collider")
		if col == c:
			return true
	return false


func trigger_aoe_damage(owner_id: int, owner_team: int, center: Vector3, radius: float, dmg: float, kb_force: float, vfx_col: Color) -> void:
	spawn_vfx_burst_all(center, vfx_col, 2.0)
	AudioManager.play_sfx_3d("fireball_explode", center)
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		return
	var atk_owner: Combatant = combatants.get(owner_id) as Combatant
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state if (is_inside_tree() and get_world_3d() != null) else null
	var aoe_excludes: Array[RID] = _build_aoe_los_excludes()
	var hit_any := false
	var hit_chicken := false
	for c in combatants.values():
		if not is_instance_valid(c) or c.team_id == owner_team or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		if center.distance_to(c.global_position) <= radius:
			if space != null and not _has_aoe_line_of_sight(space, center, c, aoe_excludes):
				continue
			var kb: Vector3 = (c.global_position - center).normalized() * kb_force
			var dealt := dmg
			if is_instance_valid(atk_owner) and atk_owner.is_bot and not c.is_bot:
				dealt *= float(GameConfig.get_bot_difficulty_preset().get("dmg_mult", GameConfig.BOT_VS_PLAYER_DAMAGE_MULT))
			hit_chicken = hit_chicken or (c.life_state == Combatant.LifeState.CHICKEN)
			c.apply_damage_authority(dealt, owner_id, c.global_position + Vector3(0, 1.0, 0), kb)
			hit_any = true
	for wb_cand in get_all_world_bosses():
		if is_instance_valid(wb_cand) and wb_cand.is_alive and owner_team != WorldBoss.BOSS_TEAM_ID:
			if center.distance_to(wb_cand.global_position) <= radius + 1.5:
				wb_cand.apply_damage_authority(dmg, owner_id, wb_cand.global_position + Vector3(0.0, 2.2, 0.0))
				hit_any = true
	if world_builder != null and "tactical_props" in world_builder:
		for tp_raw in world_builder.tactical_props:
			if is_instance_valid(tp_raw) and tp_raw is TacticalProp:
				var tp_a := tp_raw as TacticalProp
				if not tp_a.is_exploded and center.distance_to(tp_a.global_position) <= radius + 0.85:
					tp_a.take_prop_damage(dmg, atk_owner, tp_a.global_position + Vector3(0.0, 0.9, 0.0), false, false)
					hit_any = true
	if hit_any:
		_send_hit_feedback(owner_id, hit_chicken, false)


func trigger_frost_nova_authority(owner_id: int, owner_team: int, center: Vector3) -> void:
	spawn_vfx_burst_all(center + Vector3(0.0, 0.9, 0.0), Color(0.56, 0.90, 1.0), 2.5)
	spawn_aoe_ring_all(center + Vector3(0.0, 0.16, 0.0), Color(0.38, 0.84, 1.0), 8.5)
	var fn_caster: Combatant = combatants.get(owner_id) as Combatant
	var ro_mult: float = fn_caster.get_rune_overclock_mult() if (is_instance_valid(fn_caster) and fn_caster.has_method("get_rune_overclock_mult")) else 1.0
	var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state if (is_inside_tree() and get_world_3d() != null) else null
	var aoe_excludes: Array[RID] = _build_aoe_los_excludes()
	var hit_any := false
	var hit_chicken := false
	for c in combatants.values():
		if not is_instance_valid(c) or c.team_id == owner_team or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		if center.distance_to(c.global_position) <= 8.5:
			if space != null and not _has_aoe_line_of_sight(space, center, c, aoe_excludes):
				continue
			c.frost_slow_timer = 4.0 * (1.0 + (ro_mult - 1.0) * 0.5)
			var kb: Vector3 = (c.global_position - center).normalized() * 6.5
			hit_chicken = hit_chicken or (c.life_state == Combatant.LifeState.CHICKEN)
			c.apply_damage_authority(240.0 * ro_mult, owner_id, c.global_position + Vector3(0.0, 1.0, 0.0), kb, false, true)
			spawn_vfx_burst_all(c.global_position + Vector3(0.0, 1.0, 0.0), Color(0.45, 0.88, 1.0), 1.35)
			hit_any = true
	for wb_cand in get_all_world_bosses():
		if is_instance_valid(wb_cand) and wb_cand.is_alive and owner_team != WorldBoss.BOSS_TEAM_ID:
			if center.distance_to(wb_cand.global_position) <= 10.0:
				wb_cand.apply_damage_authority(280.0 * ro_mult, owner_id, wb_cand.global_position + Vector3(0.0, 2.2, 0.0))
				hit_any = true
	if world_builder != null and "tactical_props" in world_builder:
		var fn_atk: Combatant = combatants.get(owner_id) as Combatant
		for tp_raw in world_builder.tactical_props:
			if is_instance_valid(tp_raw) and tp_raw is TacticalProp:
				var tp_f := tp_raw as TacticalProp
				if not tp_f.is_exploded and center.distance_to(tp_f.global_position) <= 9.0:
					tp_f.take_prop_damage(240.0, fn_atk, tp_f.global_position + Vector3(0.0, 0.9, 0.0), false, false)
					hit_any = true
	if soot_goblin_active and is_instance_valid(soot_goblin_node) and center.distance_to(soot_goblin_node.global_position) <= 9.5:
		var fn_gob_atk: Combatant = combatants.get(owner_id) as Combatant
		if damage_soot_gold_goblin(240.0, fn_gob_atk):
			hit_any = true
	if hit_any:
		_send_hit_feedback(owner_id, hit_chicken, true)


func _notify_local_hit(is_chicken: bool, is_crit: bool = false, is_headshot: bool = false) -> void:
	AudioManager.play_local_hit_feedback(is_chicken, is_crit, is_headshot, local_player != null and (local_player.last_hit_was_high_ground or local_player.is_on_high_ground()))
	if hud != null:
		hud.flash_hitmarker(is_chicken, is_crit)
		if is_crit and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", "💥 CRITICAL HIT!", Color(1.0, 0.86, 0.24))
	if local_player != null:
		local_player.add_camera_shake(0.13 if is_crit else 0.08)
		if is_headshot and local_player.has_method("trigger_hitstop"):
			local_player.call("trigger_hitstop", 0.04)


func notify_damage_received(victim_id: int, source_pos: Vector3, amount: float, is_storm: bool, hit_kind: String = "hp") -> void:
	if local_player != null and victim_id == local_player.entity_id:
		_notify_local_damage_taken(source_pos, amount, is_storm, hit_kind)
	elif NetworkManager.is_networked and multiplayer.is_server():
		var victim: Combatant = combatants.get(victim_id)
		if victim != null and not victim.is_bot and victim_id > 1:
			_rpc_damage_taken_feedback.rpc_id(victim_id, source_pos, amount, is_storm, hit_kind)


func _notify_local_damage_taken(source_pos: Vector3, amount: float, is_storm: bool, hit_kind: String = "hp") -> void:
	if hud != null and hud.has_method("flash_damage_taken"):
		hud.call("flash_damage_taken", source_pos, amount, is_storm, hit_kind)
	if not is_storm and hit_kind == "shield_break":
		AudioManager.play_sfx("player_shield_crack", -1.5)
	if local_player != null:
		var shake_val: float = 0.05 if is_storm else clampf(amount / 1200.0, 0.08, 0.22)
		if not is_storm and hit_kind == "shield_break":
			shake_val = maxf(shake_val, 0.20)
		local_player.add_camera_shake(shake_val)


func _on_storm_warning_10s(phase_number: int, secs_left: float) -> void:
	AudioManager.play_sfx("storm_warning_chime", -3.0)
	if hud != null:
		if hud.has_method("trigger_storm_countdown_warning"):
			hud.call("trigger_storm_countdown_warning", phase_number, secs_left)
		hud.push_kill_feed(GameConfig.tr_keyed("⏳ Arcane Storm Phase %d closing in %ds!", "⏳ หมอกเวทมนตร์เฟส %d จะบีบวงใน %d วินาที!") % [phase_number, int(ceil(secs_left))], Color(0.76, 0.56, 1.0))


func _on_storm_shrinking_started(phase_number: int, target_radius: float, dps_val: float) -> void:
	if target_radius <= 0.01:
		AudioManager.play_sfx("blitz_final_collapse_horn", -1.5)
	else:
		AudioManager.play_sfx("storm_warn", -2.5)
		AudioManager.play_sfx("bell_tower_toll", -4.5)
	if hud != null:
		if hud.has_method("show_storm_phase_banner"):
			hud.call("show_storm_phase_banner", phase_number, dps_val)
		hud.push_kill_feed(GameConfig.tr_keyed("⚡ Arcane Storm Phase %d is shrinking! (%d DMG/s)", "⚡ หมอกเวทมนตร์เฟส %d กำลังบีบวง! (DMG %d/วิ)") % [phase_number, int(round(dps_val))], Color(0.86, 0.34, 1.0))


func _spawn_colored_beacon_local(sender_team: int, beacon_pos: Vector3, label_text: String, col: Color) -> void:
	while active_pings.size() >= 2:
		var old: Dictionary = active_pings.pop_front()
		if is_instance_valid(old.get("node")):
			(old["node"] as Node).queue_free()

	var root := Node3D.new()
	root.name = "PingBeacon"
	root.position = beacon_pos
	add_child(root)

	if DisplayServer.get_name() != "headless":
		var beam := MeshInstance3D.new()
		var bcyl := CylinderMesh.new()
		bcyl.top_radius = 0.22
		bcyl.bottom_radius = 0.42
		bcyl.height = 34.0
		bcyl.radial_segments = 16
		bcyl.rings = 1
		bcyl.cap_top = false
		bcyl.cap_bottom = false
		var rshd := _vfx_get_rune_shader()
		if rshd != null:
			var bmat := ShaderMaterial.new()
			bmat.shader = rshd
			bmat.set_shader_parameter("mode", 2)
			bmat.set_shader_parameter("rune_color", Color(col.r, col.g, col.b, 0.90))
			bmat.set_shader_parameter("wash_color", Color(col.r, col.g, col.b, 0.42))
			bmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.82, 1.0))
			bmat.set_shader_parameter("spin_speed", 1.1)
			bmat.set_shader_parameter("emission_boost", 1.55)
			bcyl.material = bmat
		beam.mesh = bcyl
		beam.position = Vector3(0.0, 17.0, 0.0)
		beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(beam)

	var ring := MeshInstance3D.new()
	ring.name = "PingRing"
	var pm := PlaneMesh.new()
	pm.size = Vector2(2.6, 2.6)
	if DisplayServer.get_name() != "headless" and _vfx_get_rune_shader() != null:
		pm.material = _vfx_make_rune_mat(col, Color(col.r, col.g, col.b, 0.35), Color(1.0, 0.96, 0.84), 8.0, 1.2, 0.28, 0, 1.5)
	ring.mesh = pm
	ring.position = Vector3(0.0, 0.14, 0.0)
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(ring)

	var gem := MeshInstance3D.new()
	gem.name = "PingGem"
	var bm := SphereMesh.new()
	bm.radius = 0.34
	bm.height = 0.68
	bm.radial_segments = 12
	bm.rings = 8
	if DisplayServer.get_name() != "headless":
		bm.material = _vfx_make_puff_mat(col.lightened(0.18), Color(1.0, 0.96, 0.84), col.darkened(0.38), 0.96, 0.08, 1.4, 1.5)
	gem.mesh = bm
	gem.position = Vector3(0.0, 2.4, 0.0)
	gem.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(gem)

	var lbl := Label3D.new()
	lbl.name = "PingDistLabel"
	var init_cd := int(round(local_player.global_position.distance_to(beacon_pos))) if is_instance_valid(local_player) else 0
	lbl.text = "%s • %dm" % [label_text, init_cd]
	lbl.position = Vector3(0.0, 3.6, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.no_depth_test = true
	lbl.font_size = 42
	lbl.modulate = col.lightened(0.20)
	lbl.outline_size = 10
	lbl.outline_modulate = Color(0.10, 0.08, 0.06)
	root.add_child(lbl)

	active_pings.append({
		"team_id": sender_team,
		"sender_name": label_text,
		"ping_type": "loot",
		"pos": beacon_pos,
		"color": col,
		"time_left": 9.0,
		"node": root
	})


func request_loot_ping(sender_id: int, sender_team: int, pickup: LootPickup, sender_name: String) -> void:
	if not is_instance_valid(pickup):
		return
	var item_label := "ไอเทม"
	var ridx := clampi(pickup.rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
	var rtier: Dictionary = GameConfig.RARITY_TIERS[ridx]
	match pickup.kind:
		"weapon":
			var cdef: Dictionary = GameConfig.CLASSES.get(pickup.class_id, GameConfig.CLASSES["warrior"])
			var wname := String(cdef.get("mythic_weapon_name", cdef["weapon_name"])) if ridx >= 3 else String(cdef["weapon_name"])
			item_label = "%s (%s)" % [wname, String(rtier["name"])]
		"ability_upgrade":
			item_label = "ตำราอัปสกิล (%s)" % String(rtier["name"])
		"potion_hp":
			item_label = "ยาฟื้นพลัง HP"
		"potion_armor":
			item_label = "ยาเกราะป้องกัน"
		"shards":
			item_label = "Forge Shards x%d" % pickup.amount
		"rune":
			var rdef: Dictionary = GameConfig.RUNES.get(pickup.class_id, {})
			item_label = "รูน %s" % String(rdef.get("thai", pickup.class_id))
		"chicken_trophy":
			item_label = "ถ้วยทอง (+%d Shards)" % pickup.amount
	# Round 76: Route Loot Ping cleanly through the Single [G] Smart Tactical Ping Pipeline!
	request_ping(sender_id, sender_team, pickup.global_position, sender_name, "loot", "💎 ปักหมุด %s" % item_label)


static func get_tactical_ping_spec(ping_type: String) -> Dictionary:
	var key := ping_type.strip_edges().to_lower()
	if TACTICAL_PING_SPECS.has(key):
		return TACTICAL_PING_SPECS[key]
	return TACTICAL_PING_SPECS["move"]


func _notify_team_bots_tactical_ping(sender_team: int, pos: Vector3, ping_type: String) -> void:
	var ptype := String(get_tactical_ping_spec(ping_type)["type"])
	for c_raw in combatants.values():
		if not (c_raw is BotController) or not is_instance_valid(c_raw):
			continue
		var bot := c_raw as BotController
		if bot.team_id == sender_team and bot.life_state != Combatant.LifeState.ELIMINATED and bot.has_method("on_team_tactical_ping"):
			bot.call("on_team_tactical_ping", pos, ptype)


func request_spectator_ping(sender_id: int, ping_kind: String = "danger") -> bool:
	var sender: Combatant = combatants.get(sender_id) as Combatant
	if not is_instance_valid(sender) or sender.life_state != Combatant.LifeState.ELIMINATED:
		return false
	if float(_spectator_ping_cds.get(sender_id, 0.0)) > 0.0:
		return false
	var mate: Combatant = get_alive_teammate(sender.team_id, sender_id)
	if not is_instance_valid(mate):
		return false
	var clean_kind := ping_kind.strip_edges().to_lower()
	var target_pos: Vector3 = mate.global_position + Vector3(0.0, 0.5, 0.0)
	var custom_lbl := "👻 [ผู้ชม] ระวังอันตราย!"
	var ptype := "danger"
	if clean_kind == "forge":
		ptype = "forge"
		var nf: ForgeStation = find_nearest_forge(mate.global_position, 900.0)
		if is_instance_valid(nf):
			target_pos = nf.global_position
			custom_lbl = "👻 [ผู้ชม] ชุบชีวิตที่ %s!" % nf.forge_name
		else:
			custom_lbl = "👻 [ผู้ชม] ไปเตาหลอมชุบชีวิต!"
	else:
		ptype = "danger"
		var nearest_e: Combatant = null
		var best_d: float = 90.0
		for c_raw in combatants.values():
			var c := c_raw as Combatant
			if is_instance_valid(c) and c.life_state != Combatant.LifeState.ELIMINATED and c.team_id != sender.team_id:
				var d := mate.global_position.distance_to(c.global_position)
				if d < best_d:
					best_d = d
					nearest_e = c
		if is_instance_valid(nearest_e):
			target_pos = nearest_e.global_position
			custom_lbl = "👻 [ผู้ชม] ศัตรูใกล้ตัว (%dm)!" % int(round(best_d))
	_spectator_ping_cds[sender_id] = 3.5
	spectator_pings_sent += 1
	AudioManager.play_sfx("spectator_ping_whisper", -2.5)
	request_ping(sender_id, sender.team_id, target_pos, sender.display_name, ptype, custom_lbl)
	return true


func request_ping(sender_id: int, sender_team: int, pos: Vector3, sender_name: String, ping_type: String = "move", custom_label: String = "") -> void:
	var ptype := String(get_tactical_ping_spec(ping_type)["type"])
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_ping.rpc_id(1, sender_id, sender_team, pos, sender_name, ptype, custom_label)
		return
	_spawn_ping_authority(sender_id, sender_team, pos, sender_name, ptype, custom_label)


func _spawn_ping_authority(sender_id: int, sender_team: int, pos: Vector3, sender_name: String, ping_type: String = "move", custom_label: String = "") -> void:
	var ptype := String(get_tactical_ping_spec(ping_type)["type"])
	var ground_y := TerrainMath.get_height(pos.x, pos.z)
	var beacon_pos := Vector3(pos.x, maxf(pos.y, ground_y), pos.z)
	# Round 76+88: "need_heal" only drops surplus supplies when sender's HP is healthy (>=75% HP); wounded players NEVER drop their own potions/shards!
	if ptype == "need_heal":
		var sender_c: Combatant = combatants.get(sender_id) as Combatant
		var partner_c: Combatant = get_alive_teammate(sender_team, sender_id)
		var sender_wounded: bool = is_instance_valid(sender_c) and (sender_c.hp < sender_c.max_hp * 0.75)
		if sender_id > 0 and not sender_wounded:
			_share_supplies_authority(sender_id)
		if is_instance_valid(sender_c) and is_instance_valid(partner_c) and partner_c.is_bot:
			if sender_c.hp < sender_c.max_hp * 0.90 or sender_c.armor < sender_c.max_armor * 0.90:
				try_toss_duo_potion(partner_c, sender_c)
	_spawn_ping_local(sender_team, pos, sender_name, ptype, custom_label)
	_notify_team_bots_tactical_ping(sender_team, beacon_pos, ptype)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_ping.rpc(sender_team, pos, sender_name, ptype, custom_label)


func _spawn_ping_local(sender_team: int, pos: Vector3, sender_name: String, ping_type: String = "move", custom_label: String = "") -> void:
	if local_player != null and local_player.team_id != sender_team:
		return

	var spec: Dictionary = get_tactical_ping_spec(ping_type)
	var ptype: String = String(spec["type"])
	var pcol: Color = spec["color"] as Color
	var plabel: String = custom_label if not custom_label.is_empty() else String(spec["label"])

	var ground_y := TerrainMath.get_height(pos.x, pos.z)
	var beacon_pos := Vector3(pos.x, maxf(pos.y, ground_y), pos.z)

	# Keep at most 2 active pings on screen per team
	while active_pings.size() >= 2:
		var old: Dictionary = active_pings.pop_front()
		if is_instance_valid(old.get("node")):
			(old["node"] as Node).queue_free()

	var root := Node3D.new()
	root.name = "PingBeacon"
	root.position = beacon_pos
	add_child(root)

	# Soft painterly color-coded tactical lantern beam (NULL_MAT=0!)
	var beam := MeshInstance3D.new()
	var bcyl := CylinderMesh.new()
	bcyl.top_radius = 0.22
	bcyl.bottom_radius = 0.42
	bcyl.height = 34.0
	bcyl.radial_segments = 16
	bcyl.rings = 1
	bcyl.cap_top = false
	bcyl.cap_bottom = false
	bcyl.material = _vfx_make_rune_mat(pcol, Color(pcol.r, pcol.g, pcol.b, 0.42), Color(1.0, 0.96, 0.84), 8.0, 1.0, 0.25, 2, 1.55)
	beam.mesh = bcyl
	beam.position = Vector3(0.0, 17.0, 0.0)
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(beam)

	# Ground floral-rune ring
	var ring := MeshInstance3D.new()
	ring.name = "PingRing"
	var pm := PlaneMesh.new()
	pm.size = Vector2(2.6, 2.6)
	pm.material = _vfx_make_rune_mat(pcol, Color(pcol.r, pcol.g, pcol.b, 0.35), Color(1.0, 0.97, 0.86), 8.0, 1.2, 0.30, 0, 1.5)
	ring.mesh = pm
	ring.position = Vector3(0.0, 0.14, 0.0)
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(ring)

	# Floating starlight spirit lantern orb
	var gem := MeshInstance3D.new()
	gem.name = "PingGem"
	var bm := SphereMesh.new()
	bm.radius = 0.34
	bm.height = 0.68
	bm.radial_segments = 12
	bm.rings = 8
	bm.material = _vfx_make_puff_mat(pcol.lightened(0.16), Color(1.0, 0.98, 0.88), pcol.darkened(0.35), 0.96, 0.08, 1.4, 1.55)
	gem.mesh = bm
	gem.position = Vector3(0.0, 2.4, 0.0)
	gem.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.add_child(gem)

	var lbl := Label3D.new()
	lbl.name = "PingDistLabel"
	var init_dist := int(round(local_player.global_position.distance_to(beacon_pos))) if is_instance_valid(local_player) else 0
	lbl.text = "%s • %s • %dm" % [plabel, sender_name, init_dist]
	lbl.position = Vector3(0.0, 3.6, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.no_depth_test = true
	lbl.font_size = 44
	lbl.modulate = pcol.lightened(0.24)
	lbl.outline_size = 10
	lbl.outline_modulate = Color(0.10, 0.08, 0.06)
	root.add_child(lbl)

	active_pings.append({
		"team_id": sender_team,
		"sender_name": sender_name,
		"ping_type": ptype,
		"ping_label": plabel,
		"color": pcol,
		"pos": beacon_pos,
		"time_left": 9.0,
		"node": root
	})

	if ptype == "danger" and AudioManager.get_stream("bot_danger_ping") != null:
		AudioManager.play_sfx("bot_danger_ping", -2.0)
	elif ptype == "need_heal":
		AudioManager.play_sfx("ping_need_heal_chime", -2.0)
	elif ptype == "loot" and not custom_label.is_empty():
		AudioManager.play_sfx("loot_ping", -2.5)
	else:
		AudioManager.play_sfx("ping_beacon", -2.0)
	var dist_m := int(round(local_player.global_position.distance_to(beacon_pos))) if is_instance_valid(local_player) else 0
	if hud != null:
		hud.push_kill_feed("%s %s (%dm)" % [plabel, sender_name, dist_m], pcol)
		if ptype == "loot" and not custom_label.is_empty() and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", "%s" % plabel, pcol)
		hud.refresh_world_status()

	# Duo Partner Interactive Thai Radio Acknowledgment (consolidated into Single [G] Ping Pipeline!)
	var partner: Combatant = get_partner_combatant()
	if partner != null and partner.is_bot and partner.life_state != Combatant.LifeState.ELIMINATED and sender_name != partner.display_name:
		var reply_map := {
			"move": "รับทราบ! กำลังมุ่งหน้าไปสมทบ!",
			"danger": "เห็นเป้าหมายแล้ว! กำลังยิงสนับสนุน!",
			"need_heal": "ได้เลยคู่หู! เดี๋ยวรีบวิ่งไปช่วย!",
			"forge": "มุ่งหน้าเตาหลอม Forge ด้วยกันเลย!",
			"loot": "เยี่ยมเลย! เดี๋ยววิ่งไปเก็บของด้วยกัน!"
		}
		var rtxt := String(reply_map.get(ptype, "รับทราบคู่หู!"))
		AudioManager.play_sfx("duo_ack", -4.5)
		if hud != null:
			hud.push_kill_feed("🤝 %s: \"%s\"" % [partner.display_name, rtxt], Color(0.42, 0.92, 1.0))


func _update_active_pings(delta: float) -> void:
	if active_pings.is_empty():
		return
	var keep: Array[Dictionary] = []
	var t_now := Time.get_ticks_msec() * 0.004
	for entry in active_pings:
		var tl: float = float(entry["time_left"]) - delta
		var nd: Node3D = entry["node"] as Node3D
		if tl <= 0.0 or not is_instance_valid(nd):
			if is_instance_valid(nd):
				nd.queue_free()
			continue
		entry["time_left"] = tl
		var gem := nd.get_node_or_null("PingGem") as Node3D
		if gem != null:
			gem.rotate_y(delta * 2.4)
			gem.position.y = 2.4 + sin(t_now * 1.4) * 0.25
		var ring := nd.get_node_or_null("PingRing") as Node3D
		if ring != null:
			var pulse := 1.0 + 0.25 * sin(t_now * 2.2)
			ring.scale = Vector3(pulse, 1.0, pulse)
		var plbl := nd.get_node_or_null("PingDistLabel") as Label3D
		if plbl != null and is_instance_valid(local_player):
			var d_live := int(round(local_player.global_position.distance_to(nd.global_position)))
			var base_name: String = String(entry.get("sender_name", "Hero"))
			var plabel_str: String = String(entry.get("ping_label", ""))
			if not plabel_str.is_empty():
				plbl.text = "%s • %s • %dm" % [plabel_str, base_name, d_live]
			else:
				plbl.text = ("%s • %dm" % [base_name, d_live]) if ("!" in base_name or ":" in base_name) else ("📍 %s • %dm" % [base_name, d_live])
		keep.append(entry)
	active_pings = keep


func clear_team_pings(target_team_id: int) -> int:
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_clear_team_pings.rpc_id(1, target_team_id)
		return _clear_team_pings_local(target_team_id)
	var cleared: int = _clear_team_pings_local(target_team_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_clear_team_pings.rpc(target_team_id)
	return cleared


func _clear_team_pings_local(target_team_id: int) -> int:
	var keep: Array[Dictionary] = []
	var cleared: int = 0
	for entry in active_pings:
		if int(entry.get("team_id", -1)) == target_team_id:
			var nd: Variant = entry.get("node", null)
			if nd is Node and is_instance_valid(nd):
				(nd as Node).queue_free()
			cleared += 1
		else:
			keep.append(entry)
	active_pings = keep
	# Round 76+82: Always clear BotController tactical ping follow-through even if visual pings expired or for Team 2!
	var bot_cleared: int = 0
	for c_raw in combatants.values():
		if c_raw is BotController and is_instance_valid(c_raw):
			var bc := c_raw as BotController
			if bc.team_id == target_team_id and bc.has_method("clear_tactical_ping"):
				var had_bot_ping: bool = (("_tactical_ping_timer" in bc and float(bc.get("_tactical_ping_timer")) > 0.0) or ("last_tactical_ping_type" in bc and not String(bc.get("last_tactical_ping_type")).is_empty()))
				if had_bot_ping:
					bot_cleared += 1
				bc.call("clear_tactical_ping")
	if cleared > 0 or bot_cleared > 0:
		if local_player == null or local_player.team_id == target_team_id:
			AudioManager.play_sfx("map_ping_clear", -4.0)
		if hud != null and hud.has_method("refresh_world_status"):
			hud.call("refresh_world_status")
	return cleared + bot_cleared


func request_spectator_cheer(sender_id: int, target_id: int) -> bool:
	var target: Combatant = combatants.get(target_id) as Combatant
	if not is_instance_valid(target) or target.life_state == Combatant.LifeState.ELIMINATED:
		return false
	var sender: Combatant = combatants.get(sender_id) as Combatant
	if is_instance_valid(sender) and (sender.team_id != target.team_id or sender.entity_id == target.entity_id):
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_spectator_cheer.rpc_id(1, sender_id, target_id)
		return true
	target.add_overcharge(4.0, "spectator_cheer")
	spectator_cheers_total += 1
	_play_spectator_cheer_fx_local(sender_id, target_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spectator_cheer_fx.rpc(sender_id, target_id)
	return true


func _play_spectator_cheer_fx_local(sender_id: int, target_id: int) -> void:
	var target: Combatant = combatants.get(target_id) as Combatant
	if is_instance_valid(target):
		_spawn_spectator_cheer_vfx(target.global_position)
	if local_player == null or local_player.entity_id == sender_id or (is_instance_valid(target) and local_player.team_id == target.team_id):
		AudioManager.play_sfx("spectator_cheer_chime", -2.5)
		if is_instance_valid(target) and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("💖 Cheered partner! (+4%% OC to %s)", "💖 เชียร์คู่หูสำเร็จ! (+4%% OC ให้ %s)") % target.display_name, Color(1.0, 0.86, 0.42))


func _spawn_spectator_cheer_vfx(target_pos: Vector3) -> void:
	if not is_inside_tree():
		return
	var vfx_root := Node3D.new()
	vfx_root.name = "SpectatorCheerVFX"
	vfx_root.position = target_pos + Vector3(0.0, 2.35, 0.0)
	add_child(vfx_root)

	var heart_mat := StandardMaterial3D.new()
	heart_mat.albedo_color = Color(1.0, 0.72, 0.46, 0.96)
	heart_mat.emission_enabled = true
	heart_mat.emission = Color(1.0, 0.78, 0.32)
	heart_mat.emission_energy_multiplier = 2.4
	heart_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	heart_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	var lobe_mesh := SphereMesh.new()
	lobe_mesh.radius = 0.14
	lobe_mesh.height = 0.28
	lobe_mesh.radial_segments = 10
	lobe_mesh.rings = 6
	lobe_mesh.material = heart_mat
	for sx in [-0.10, 0.10]:
		var lobe := MeshInstance3D.new()
		lobe.mesh = lobe_mesh
		lobe.material_override = heart_mat
		lobe.position = Vector3(sx, 0.08, 0.0)
		lobe.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vfx_root.add_child(lobe)

	var tip_mesh := CylinderMesh.new()
	tip_mesh.top_radius = 0.16
	tip_mesh.bottom_radius = 0.01
	tip_mesh.height = 0.24
	tip_mesh.radial_segments = 10
	tip_mesh.rings = 1
	tip_mesh.material = heart_mat
	var tip := MeshInstance3D.new()
	tip.mesh = tip_mesh
	tip.material_override = heart_mat
	tip.position = Vector3(0.0, -0.05, 0.0)
	tip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vfx_root.add_child(tip)

	var star_mat := StandardMaterial3D.new()
	star_mat.albedo_color = Color(1.0, 0.92, 0.44, 0.95)
	star_mat.emission_enabled = true
	star_mat.emission = Color(1.0, 0.88, 0.36)
	star_mat.emission_energy_multiplier = 2.8
	star_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	star_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	var spark_mesh := SphereMesh.new()
	spark_mesh.radius = 0.065
	spark_mesh.height = 0.13
	spark_mesh.radial_segments = 8
	spark_mesh.rings = 4
	spark_mesh.material = star_mat
	for i in range(6):
		var ang: float = (TAU * float(i)) / 6.0
		var sp := MeshInstance3D.new()
		sp.mesh = spark_mesh
		sp.material_override = star_mat
		sp.position = Vector3(cos(ang) * 0.38, 0.04 + float(i % 2) * 0.14, sin(ang) * 0.38)
		sp.scale = Vector3(1.1, 1.5, 1.1)
		sp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		vfx_root.add_child(sp)

	var tw := vfx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(vfx_root, "position:y", vfx_root.position.y + 1.15, 1.10).set_ease(Tween.EASE_OUT)
	tw.tween_property(vfx_root, "rotation:y", TAU, 1.10)
	tw.tween_property(vfx_root, "scale", Vector3.ONE * 0.25, 0.40).set_delay(0.70)
	tw.tween_property(heart_mat, "albedo_color:a", 0.0, 0.45).set_delay(0.65)
	tw.tween_property(star_mat, "albedo_color:a", 0.0, 0.45).set_delay(0.65)
	tw.chain().tween_callback(vfx_root.queue_free)


func _update_partner_revive_beacon() -> void:
	if not is_instance_valid(local_player) or local_player.life_state == Combatant.LifeState.ELIMINATED:
		if is_instance_valid(_revive_beacon_node):
			_revive_beacon_node.visible = false
		return
	var need_revive := has_eliminated_teammate(local_player.team_id)
	if not need_revive:
		if is_instance_valid(_revive_beacon_node):
			_revive_beacon_node.visible = false
		return
	var fg := find_nearest_forge(local_player.global_position, 260.0)
	if not is_instance_valid(fg):
		return
	if not is_instance_valid(_revive_beacon_node):
		var b_root := Node3D.new()
		b_root.name = "PartnerReviveBeacon"
		if DisplayServer.get_name() != "headless":
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.28
			cyl.bottom_radius = 0.62
			cyl.height = 40.0
			cyl.radial_segments = 16
			cyl.rings = 1
			cyl.cap_top = false
			cyl.cap_bottom = false
			if _vfx_get_rune_shader() != null:
				cyl.material = _vfx_make_rune_mat(Color(1.0, 0.78, 0.36), Color(1.0, 0.58, 0.24, 0.38), Color(1.0, 0.96, 0.80), 8.0, 0.9, 0.25, 2, 1.55)
			var bmi := MeshInstance3D.new()
			bmi.mesh = cyl
			bmi.position = Vector3(0.0, 20.0, 0.0)
			bmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			b_root.add_child(bmi)
		var rlbl := Label3D.new()
		rlbl.name = "ReviveBeaconLabel"
		rlbl.position = Vector3(0.0, 5.2, 0.0)
		rlbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		rlbl.no_depth_test = true
		rlbl.font_size = 42
		rlbl.outline_size = 10
		rlbl.modulate = Color(1.0, 0.82, 0.34)
		rlbl.outline_modulate = Color(0.12, 0.06, 0.03)
		b_root.add_child(rlbl)
		add_child(b_root)
		_revive_beacon_node = b_root
	_revive_beacon_node.visible = true
	_revive_beacon_node.global_position = fg.global_position
	var lbl := _revive_beacon_node.get_node_or_null("ReviveBeaconLabel") as Label3D
	if lbl != null:
		var dm := int(round(local_player.global_position.distance_to(fg.global_position)))
		lbl.text = GameConfig.tr_keyed("🔥 Revive Partner Here! • %dm", "🔥 ชุบชีวิตคู่หูที่นี่! • %dm") % dm


func on_combatant_chickened(victim: Combatant, attacker_id: int) -> void:
	spawn_vfx_burst_all(victim.global_position + Vector3(0, 1.0, 0), Color(0.35, 0.78, 1.0), 1.8)
	spawn_aoe_ring_all(victim.global_position + Vector3(0, 0.14, 0), Color(0.35, 0.78, 1.0), 2.8)
	if NetworkManager.is_networked:
		_rpc_play_sfx_pos.rpc("chicken_transform", victim.global_position)
	else:
		AudioManager.play_sfx_3d("chicken_transform", victim.global_position)
	var atk: Combatant = combatants.get(attacker_id)
	if local_player != null and attacker_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", "🐔 CHICKENED! %s" % victim.display_name, Color(0.32, 0.92, 1.0))
	notify_actor_onboarding(victim, "combat_chicken")
	notify_actor_onboarding(atk, "combat_chicken")
	var msg := GameConfig.tr_keyed("%s turned into a Chicken! (%s)", "%s กลายเป็นไก่! (%s)") % [victim.display_name, atk.display_name if atk != null else "Storm"]
	_push_feed_all(msg)


func on_combatant_revived(victim: Combatant) -> void:
	spawn_vfx_burst_all(victim.global_position + Vector3(0, 1.0, 0), Color(0.35, 1.0, 0.55), 2.0)
	spawn_aoe_ring_all(victim.global_position + Vector3(0, 0.14, 0), Color(0.35, 1.0, 0.55), 3.4)
	if NetworkManager.is_networked:
		_rpc_play_sfx_pos.rpc("chicken_revive", victim.global_position)
	else:
		AudioManager.play_sfx_3d("chicken_revive", victim.global_position)
	notify_actor_onboarding(victim, "combat_chicken")
	_push_feed_all(("%s revived back to human!" if GameConfig.ui_language == "en" else "%s คืนร่างสำเร็จ!") % victim.display_name)


func on_combatant_eliminated(victim: Combatant, killer_id: int) -> void:
	spawn_vfx_burst_all(victim.global_position + Vector3(0, 0.8, 0), Color(1.0, 0.72, 0.15), 2.2)
	sky_lantern_revealed_enemies.erase(victim.entity_id)
	var victim_prev_streak: int = victim.reset_kill_streak_authority()
	var killer: Combatant = combatants.get(killer_id)
	var claimed_king_bounty := false
	if killer != null:
		killer.kills += 1
		if killer.entity_id != victim.entity_id:
			killer.on_kill_streak_increment_authority()
			if victim_prev_streak >= Combatant.STREAK_CHAMPION_THRESHOLD:
				var b_sh: int = killer.add_shards(Combatant.STREAK_BOUNTY_SHARDS)
				killer.hp_potions = mini(5, killer.hp_potions + 1)
				killer.armor_potions = mini(5, killer.armor_potions + 1)
				AudioManager.play_sfx_3d("festival_taiko_flourish", killer.global_position, -1.0)
				spawn_aoe_ring_all(killer.global_position + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.84, 0.24), 4.4)
				_push_feed_all(GameConfig.tr_keyed("🏆 %s slayed Champion %s for +%d Shards!", "🏆 %s โค่นแชมป์ไร้พ่าย %s รับค่าหัว +%d Shards!") % [killer.display_name, victim.display_name, b_sh])
				if local_player != null and killer.entity_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
					hud.call("push_combat_popup", GameConfig.tr_keyed("🏆 Slayed Champion %s! (+%d Shards • +1 HP Pot • +1 Armor Pot)", "🏆 โค่นแชมป์ไร้พ่าย %s! (+%d Shards • +1 ยา HP • +1 ยาเกราะ)") % [victim.display_name, b_sh], Color(1.0, 0.88, 0.30))
			killer.multi_kill_count = (killer.multi_kill_count + 1) if killer.multi_kill_timer > 0.0 else 1
			killer.multi_kill_timer = Combatant.MULTI_KILL_WINDOW
			if killer.multi_kill_count >= 2:
				var mk_sh: int = killer.add_shards(20)
				# Round 34: Multi-Kill Adrenaline Surge (+80 bonus Armor + 2.5s speed surge!)
				if killer.life_state != Combatant.LifeState.ELIMINATED:
					killer.armor = minf(killer.max_armor, killer.armor + 80.0)
					killer._speed_boost_timer = maxf(killer._speed_boost_timer, 2.5)
				spawn_aoe_ring_all(killer.global_position + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.86, 0.22), 3.6)
				AudioManager.play_sfx_3d("multi_kill_combo", killer.global_position, -1.5)
				_push_feed_all(GameConfig.tr_keyed("⚡ RAPID %dx MULTI-KILL! %s (+%d Shards • +80 Armor)", "⚡ RAPID %dx MULTI-KILL! %s (+%d Shards • +80 เกราะ)") % [killer.multi_kill_count, killer.display_name, mk_sh])
				if local_player != null and killer.entity_id == local_player.entity_id and hud != null and hud.has_method("show_multi_kill_banner"):
					hud.call("show_multi_kill_banner", killer.multi_kill_count, killer.display_name)
		if victim.entity_id == kill_leader_id and killer.entity_id != victim.entity_id:
			claimed_king_bounty = true
			killer.add_shards(80)
		var nem_res: Dictionary = nemesis_service.record_elimination(killer.entity_id, victim.entity_id, killer.display_name, victim.display_name, claimed_king_bounty)
		if bool(nem_res.get("avenged", false)):
			var nem_sh: int = killer.add_shards(int(nem_res.get("bonus_shards", 90)))
			killer.add_overcharge(float(nem_res.get("bonus_oc", 20.0)), "nemesis")
			if local_player != null and killer.entity_id == local_player.entity_id:
				AudioManager.play_sfx("nemesis_avenged_chime", -2.5)
				record_local_timeline_event("elim", "Nemesis Avenged!", "ล้างแค้นคู่ปรับสำเร็จ!", 4)
				if hud != null and hud.has_method("push_combat_popup"):
					hud.call("push_combat_popup", GameConfig.tr_keyed("⚔️ NEMESIS AVENGED! (+%d Shards • +20%% OC)", "⚔️ ล้างแค้นคู่ปรับสำเร็จ! (+%d Shards • +20%% OC)") % nem_sh, Color(1.0, 0.72, 0.28))
		if claimed_king_bounty and local_player != null and killer.entity_id == local_player.entity_id:
			AudioManager.play_sfx("king_slayer_fanfare", -2.5)
			record_local_timeline_event("elim", "King-Slayer!", "โค่นราชาแห่งอาณาจักร!", 4)
		if killer.entity_id != victim.entity_id and GameConfig.match_mode != "duel_1v1" and (killer.kills == 1 or killer.kills == 3):
			killer.grant_perk_point(GameConfig.tr_keyed("%d Kills Milestone!", "สังหารครบ %d!") % killer.kills)
		# Warrior Passive (Battle Forged): restore +180 Armor on elimination
		if killer.class_id == "warrior" and killer.life_state != Combatant.LifeState.ELIMINATED and killer.armor < killer.max_armor:
			var prev_a := killer.armor
			killer.armor = minf(killer.max_armor, killer.armor + 180.0)
			var gained := int(round(killer.armor - prev_a))
			if gained > 0:
				spawn_aoe_ring_all(killer.global_position + Vector3(0.0, 0.14, 0.0), Color(0.24, 0.86, 1.0), 2.2)
				show_heal_number_all(killer.global_position + Vector3(0.0, 1.9, 0.0), gained, false)
		killer.sync_inventory_now()
		advance_royal_contract(killer.entity_id, "claim_elim", 1.0)
		if local_player != null and killer.entity_id == local_player.entity_id:
			if local_player.has_method("trigger_hitstop"):
				local_player.call("trigger_hitstop", 0.04)
			if hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", "☠️ ELIMINATED! %s (+%d Shards)" % [victim.display_name, maxi(1, int(round(50.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))], Color(1.0, 0.84, 0.24))
		if killer.kills >= 2:
			if local_player != null and killer.entity_id == local_player.entity_id:
				_notify_local_kill_streak(killer.kills, killer.display_name)
			elif NetworkManager.is_networked and not killer.is_bot and killer.entity_id > 1:
				_rpc_kill_streak.rpc_id(killer.entity_id, killer.kills, killer.display_name)

	# Credit Duo/Team Assists for teammates who damaged victim within last 12 seconds!
	var now_ms := Time.get_ticks_msec()
	var assist_names: PackedStringArray = PackedStringArray()
	if killer != null:
		for aid in victim.recent_damagers.keys():
			var aid_int := int(aid)
			if aid_int == killer_id or aid_int <= 0:
				continue
			if now_ms - int(victim.recent_damagers[aid]) > 12000:
				continue
			var helper: Combatant = combatants.get(aid_int)
			if is_instance_valid(helper) and helper.team_id == killer.team_id and helper.life_state != Combatant.LifeState.ELIMINATED:
				helper.assists += 1
				if local_player != null and helper == local_player:
					local_duo_assists += 1
				helper.add_shards(25)
				helper.armor = minf(helper.max_armor, helper.armor + 150.0)
				helper.sync_inventory_now()
				assist_names.append(helper.display_name)
		# Duo Synergy Takedown Bonus when both teammates combine to eliminate a foe!
		if not assist_names.is_empty():
			var syn_sh: int = killer.add_shards(25)
			killer.armor = minf(killer.max_armor, killer.armor + 150.0)
			killer.sync_inventory_now()
			spawn_aoe_ring_all(killer.global_position + Vector3(0.0, 0.18, 0.0), Color(0.24, 1.0, 0.68), 2.8)
			if local_player != null and local_player.team_id == killer.team_id and hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 DUO SYNERGY! +%d Shards & +150 Armor", "🤝 DUO SYNERGY! +%d Shards & +150 เกราะ") % syn_sh, Color(0.28, 1.0, 0.72))

	# Drop Chicken Trophy + Weapon + Shards
	var pos := victim.global_position
	_spawn_pickup_authority(pos + Vector3(0.8, 0, 0.4), "chicken_trophy", victim.class_id, 3, 50)
	_spawn_pickup_authority(pos + Vector3(-0.8, 0, 0.4), "weapon", victim.get_weapon_class(), maxi(1, victim.weapon_rarity), victim.get_weapon_drop_amount())
	_spawn_pickup_authority(pos + Vector3(0.0, 0, -0.9), "potion_armor", victim.class_id, 1, 1)

	var kname: String = killer.display_name if killer != null else WorldBoss.resolve_killer_display_name(killer_id, dynamic_phase3_boss)
	var assist_tag := (GameConfig.tr_keyed(" (+Assist: %s)", " (+ช่วยยิง: %s)") % ", ".join(assist_names)) if not assist_names.is_empty() else ""
	_push_feed_all(GameConfig.tr_keyed("%s eliminated %s!%s", "%s กำจัด %s!%s") % [kname, victim.display_name, assist_tag])
	if claimed_king_bounty and killer != null:
		_announce_bounty_claimed_all(killer.entity_id, killer.display_name, victim.display_name, victim.global_position)
	_resolve_bounties_on_elimination_authority(victim, killer_id)
	_update_kill_leader_authority()
	_check_match_end_authority()


func on_world_boss_defeated(boss: WorldBoss, killer_id: int) -> void:
	if boss == null:
		return
	var is_stag := (boss.boss_variant == "forest_stag")
	var is_magma := (boss.boss_variant == "magma_colossus")
	var is_frost_wyrm := (boss.boss_variant == "frost_wyrm")
	var is_sun_sphinx := (boss.boss_variant == "sun_sphinx")
	var bpos := boss.global_position
	AudioManager.play_sfx_3d("sphinx_sand_roar" if is_sun_sphinx else ("frost_wyrm_roar" if is_frost_wyrm else ("magma_boss_slam" if is_magma else ("forest_stag_chime" if is_stag else "boss_defeat"))), bpos, -0.5)
	if is_magma or is_frost_wyrm or is_sun_sphinx:
		AudioManager.play_sfx_3d("boss_defeat", bpos, -1.5)
	spawn_aoe_ring_all(bpos + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.84, 0.28) if is_sun_sphinx else (Color(0.38, 0.96, 1.0) if is_frost_wyrm else (Color(1.0, 0.50, 0.12) if is_magma else (Color(0.38, 0.98, 0.78) if is_stag else Color(1.0, 0.86, 0.24)))), 9.4 if is_sun_sphinx else (9.2 if is_frost_wyrm else (9.0 if is_magma else 7.5)))
	spawn_vfx_burst_all(bpos + Vector3(0.0, 2.2, 0.0), Color(1.0, 0.86, 0.34) if is_sun_sphinx else (Color(0.46, 0.94, 1.0) if is_frost_wyrm else (Color(1.0, 0.44, 0.08) if is_magma else (Color(0.96, 0.56, 0.78) if is_stag else Color(0.78, 0.34, 1.0)))), 4.2 if (is_frost_wyrm or is_sun_sphinx) else (4.0 if is_magma else 3.6))
	spawn_victory_fireworks(bpos)

	var killer: Combatant = combatants.get(killer_id) as Combatant
	var kcls := killer.class_id if is_instance_valid(killer) else "warrior"
	var kname := killer.display_name if is_instance_valid(killer) else "Hero"
	# Round 79: Boss MVP damage-leader team ALWAYS claims the permanent Boss Blessing + unified Shard payout (100 direct + 50 dropped = 150 <= 160)!
	var mvp_team_id: int = boss.boss_mvp_team_id if boss.boss_mvp_team_id > 0 else (killer.team_id if is_instance_valid(killer) else -1)
	var direct_boss_shards: int = 100
	var ground_boss_shards: int = 50
	var mvp_members: Array[Combatant] = []
	if mvp_team_id > 0:
		for c_raw in combatants.values():
			if c_raw is Combatant and is_instance_valid(c_raw):
				var cc := c_raw as Combatant
				if cc.team_id == mvp_team_id and cc.life_state != Combatant.LifeState.ELIMINATED:
					mvp_members.append(cc)
	if mvp_members.is_empty() and is_instance_valid(killer):
		mvp_members.append(killer)

	for m_c in mvp_members:
		var boss_sh: int = m_c.add_shards(direct_boss_shards)
		var target_hud_b: Node = hud if (local_player != null and m_c.entity_id == local_player.entity_id) else null
		if is_frost_wyrm:
			m_c.apply_frost_wyrm_blessing_authority()
			if celestial_sky_service != null:
				celestial_sky_service.apply_pantheon_boss_victory(m_c, "frost_wyrm", GameConfig.ui_language == "en", target_hud_b, match_timeline, _match_elapsed)
			if local_player != null and m_c.entity_id == local_player.entity_id:
				frost_wyrm_defeated_by_local = true
		elif is_sun_sphinx:
			m_c.apply_sun_sphinx_blessing_authority()
			if celestial_sky_service != null:
				celestial_sky_service.apply_pantheon_boss_victory(m_c, "sun_sphinx", GameConfig.ui_language == "en", target_hud_b, match_timeline, _match_elapsed)
			if local_player != null and m_c.entity_id == local_player.entity_id:
				sun_sphinx_defeated_by_local = true
		elif is_stag:
			m_c.apply_stag_vitality_blessing_authority()
			if biome_spirit_service != null:
				biome_spirit_service.apply_forest_stag_victory(m_c, GameConfig.ui_language == "en", target_hud_b, match_timeline, _match_elapsed)
			if local_player != null and m_c.entity_id == local_player.entity_id:
				forest_stag_defeated_by_local = true
		elif is_magma:
			# Round 79: Never overwrite active_scroll_id on kill! Magma Colossus drops Flame Scroll on ground as LootPickup instead!
			m_c.armor = minf(m_c.max_armor, m_c.armor + 220.0)
			m_c.hp = minf(m_c.max_hp, m_c.hp + 150.0)
			if volcanic_oasis_service != null:
				volcanic_oasis_service.apply_magma_colossus_victory(m_c, GameConfig.ui_language == "en", target_hud_b, match_timeline, _match_elapsed)
			if local_player != null and m_c.entity_id == local_player.entity_id:
				magma_colossus_defeated_by_local = true
		else:
			m_c.apply_titan_aegis_blessing_authority()
		m_c.grant_perk_point(GameConfig.tr_keyed("Boss MVP: %s!", "MVP พิชิต %s!") % boss.boss_name)
		m_c.sync_inventory_now()
		if NetworkManager.is_networked and multiplayer.multiplayer_peer != null and multiplayer.is_server() and m_c != local_player and not m_c.is_bot and m_c.entity_id > 1 and (m_c.entity_id in multiplayer.get_peers()):
			_rpc_sync_ambient_state.rpc_id(m_c.entity_id, m_c.overcharge, m_c.move_ab_cd, m_c.frost_slow_timer, m_c._speed_boost_timer)
		if local_player != null and m_c.entity_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
			var pmsg := (GameConfig.tr_keyed("☀️ BOSS MVP: SUN SPHINX! Solar Blessing (+200 Max HP • -10%% CD) +%d Shards!", "☀️ BOSS MVP: SUN SPHINX! พรสฟิงซ์สุริยัน (+200 Max HP • -10%% CD) +%d Shards!") if is_sun_sphinx else (GameConfig.tr_keyed("❄️ BOSS MVP: FROST WYRM! Glacier Blessing (+250 Armor • +18/s) +%d Shards!", "❄️ BOSS MVP: FROST WYRM! พรมังกรหิมะ (+250 เกราะ • +18/วิ) +%d Shards!") if is_frost_wyrm else (GameConfig.tr_keyed("🔥 BOSS MVP: MAGMA COLOSSUS! +%d Shards • Flame Scroll dropped on altar!", "🔥 BOSS MVP: MAGMA COLOSSUS! +%d Shards • คัมภีร์เพลิงตกบนพื้นให้เลือกเก็บ!") if is_magma else (GameConfig.tr_keyed("🦌 BOSS MVP: FOREST STAG! Grove Blessing (+150 Max HP • +6%% Speed) +%d Shards!", "🦌 BOSS MVP: FOREST STAG! พรชีวิตพงไพร (+150 Max HP • +6%% สปีด) +%d Shards!") if is_stag else GameConfig.tr_keyed("👑 BOSS MVP: TITAN AEGIS! (+150 Perm Armor • -8%% CD) +%d Shards!", "👑 BOSS MVP: TITAN AEGIS! (+150 เกราะถาวร • -8%% CD) +%d Shards!"))))) % boss_sh
			hud.call("push_combat_popup", pmsg, Color(1.0, 0.88, 0.34) if is_sun_sphinx else (Color(0.52, 0.96, 1.0) if is_frost_wyrm else (Color(1.0, 0.62, 0.18) if is_magma else (Color(0.46, 0.98, 0.80) if is_stag else Color(1.0, 0.86, 0.26)))))

	if is_instance_valid(killer):
		advance_royal_contract(killer.entity_id, "claim_elim", 1.0)
		# Round 62: 5-Boss Elemental Pantheon Trophy Codex persistence hook!
		var local_earns_boss_trophy: bool = false
		if is_instance_valid(local_player):
			if killer.entity_id == local_player.entity_id or local_player.team_id == mvp_team_id:
				local_earns_boss_trophy = true
		if local_earns_boss_trophy and GameConfig.has_method("record_boss_defeat"):
			GameConfig.call("record_boss_defeat", boss.boss_variant)

	var rune_keys := GameConfig.RUNES.keys()
	_spawn_pickup_authority(bpos + Vector3(1.8, 0.0, 0.8), "weapon", killer.get_weapon_class() if is_instance_valid(killer) else kcls, 3, 0)
	_spawn_pickup_authority(bpos + Vector3(-1.8, 0.0, 0.8), "ability_upgrade", kcls, 3, 1)
	_spawn_pickup_authority(bpos + Vector3(0.0, 0.0, 2.2), "shards", kcls, 3, ground_boss_shards)
	_spawn_pickup_authority(bpos + Vector3(0.0, 0.0, -2.2), "rune", String(rune_keys[randi() % rune_keys.size()]), 3, 1)
	if is_magma:
		# Round 79: Safe Flame Scroll ground drop (never silently overwrites player's active scroll!)
		_spawn_pickup_authority(bpos + Vector3(2.2, 0.0, -1.2), "scroll", "flame_scroll", 3, 1)
	_spawn_pickup_authority(bpos + Vector3(1.2, 0.0, -1.6), "potion_hp", kcls, 2, 1)
	_spawn_pickup_authority(bpos + Vector3(-1.2, 0.0, -1.6), "potion_armor", kcls, 2, 1)
	# Round 57+: Every defeated World Boss guarantees a Golden Vault Key drop!
	spawn_vault_key_pickup(bpos + Vector3(0.0, 0.2, 3.0))
	var bicon := "☀️" if is_sun_sphinx else ("❄️" if is_frost_wyrm else ("🔥" if is_magma else ("🦌" if is_stag else "👹")))
	_push_feed_all(GameConfig.tr_keyed("%s %s defeated %s! Legendary loot scattered around the altar!", "%s %s โค่น %s สำเร็จ! สมบัติตำนานตกกระจายรอบแท่น!") % [bicon, kname, boss.boss_name])
	if hud != null:
		hud.refresh_world_status()


func _update_kill_leader_authority() -> void:
	var best_id := -1
	var best_kills := 1 # Must reach >= 2 kills to be crowned King of the Realm!
	for c in combatants.values():
		if is_instance_valid(c) and c.life_state != Combatant.LifeState.ELIMINATED and c.kills > best_kills:
			best_kills = c.kills
			best_id = c.entity_id
	if best_id != kill_leader_id:
		_set_kill_leader_all(best_id, best_kills)


func _set_kill_leader_all(new_leader_id: int, leader_kills: int) -> void:
	_apply_kill_leader_local(new_leader_id, leader_kills)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_kill_leader.rpc(new_leader_id, leader_kills)


func _apply_kill_leader_local(new_leader_id: int, leader_kills: int) -> void:
	kill_leader_id = new_leader_id
	var leader_name := ""
	for c_raw in combatants.values():
		var c: Combatant = c_raw as Combatant
		if is_instance_valid(c):
			var is_king: bool = (c.entity_id == kill_leader_id)
			c.set_kill_leader(is_king)
			if is_king:
				leader_name = c.display_name
	if not leader_name.is_empty() and hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("👑 New Kill Leader: %s (%d Kills) — Claim +%d Shards!", "👑 ราชาแห่งอาณาจักรคนใหม่: %s (%d Kills) — โค่นรับโบนัส +%d Shards!") % [leader_name, leader_kills, maxi(1, int(round(80.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))], Color(1.0, 0.84, 0.24))
		if local_player != null and local_player.entity_id == kill_leader_id and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", "👑 KING OF THE REALM!", Color(1.0, 0.86, 0.22))
		hud.refresh_world_status()


func _announce_bounty_claimed_all(killer_id: int, killer_name: String, victim_name: String, pos: Vector3) -> void:
	_play_bounty_claimed_local(killer_id, killer_name, victim_name, pos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_bounty_claimed.rpc(killer_id, killer_name, victim_name, pos)


func _play_bounty_claimed_local(killer_id: int, killer_name: String, victim_name: String, pos: Vector3) -> void:
	AudioManager.play_sfx("bounty_claim", -1.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.84, 0.20), 4.6)
	spawn_vfx_burst(pos + Vector3(0.0, 1.3, 0.0), Color(1.0, 0.86, 0.24), 2.2)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("👑 %s dethroned King %s! Claimed +%d Shards!", "👑 %s โค่นราชันย์ %s สำเร็จ! รับค่าหัว +%d Shards!") % [killer_name, victim_name, maxi(1, int(round(80.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))], Color(1.0, 0.84, 0.20))
		if local_player != null and local_player.entity_id == killer_id and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", "👑 BOUNTY CLAIMED! +%d SHARDS" % maxi(1, int(round(80.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0)))), Color(1.0, 0.86, 0.22))


func _check_match_end_authority() -> void:
	if match_ended or (GameConfig.match_pace == "explore" and GameConfig.match_mode != "duel_1v1"):
		return
	var alive_teams := {}
	var alive_humans := 0
	for c in combatants.values():
		if is_instance_valid(c) and c.life_state != Combatant.LifeState.ELIMINATED:
			alive_teams[c.team_id] = c.display_name
			if not c.is_bot:
				alive_humans += 1

	if alive_teams.size() <= 1:
		var win_team := int(alive_teams.keys()[0]) if alive_teams.size() == 1 else 0
		var wname := String(alive_teams.get(win_team, "Draw"))
		if GameConfig.match_mode == "duel_1v1":
			if win_team > 0:
				duel_scores[win_team] = int(duel_scores.get(win_team, 0)) + 1
				duel_round_history.append({"round": duel_round, "winner": wname, "duration": roundf(_duel_round_elapsed), "overdrive": is_duel_overdrive})
				if int(duel_scores[win_team]) < duel_wins_to_claim:
					_start_next_duel_round_authority(win_team, wname)
					return
			else:
				_start_next_duel_round_authority(0, "Draw")
				return
		if (GameConfig.match_mode == "duo_coop" or GameConfig.solo_duo_partner) and win_team == 1:
			wname = "Duo Heroes"
		_trigger_match_over_all(win_team, wname)
	elif alive_humans == 0:
		var player_team_alive: bool = (local_player != null and alive_teams.has(local_player.team_id))
		if not player_team_alive:
			_trigger_match_over_all(-1, "Bots")
	elif alive_teams.size() == 2 and not final_showdown_active:
		if GameConfig.match_mode != "duel_1v1" and GameConfig.match_pace != "explore" and combatants.size() >= 4:
			trigger_final_showdown_authority()


func get_duel_scoreboard_info() -> Dictionary:
	return _duel().get_duel_scoreboard_info()


func is_duel_countdown_locked() -> bool:
	return _duel().is_duel_countdown_locked()


func get_duel_round_rarity(round_num: int) -> int:
	return _duel().get_duel_round_rarity(round_num)


func _apply_duel_round_loadout(c: Combatant, round_num: int) -> void:
	_duel().apply_duel_round_loadout(c, round_num)


func start_duel_round_countdown_authority(seconds: float = 3.0) -> void:
	_duel().start_duel_round_countdown_authority(seconds)


func request_duel_between_round_swap(actor: Combatant, new_class_id: String = "", new_rune_id: String = "") -> bool:
	return _duel().request_duel_between_round_swap(actor, new_class_id, new_rune_id)


func _apply_duel_between_round_swap_authority(actor: Combatant, new_class_id: String, new_rune_id: String) -> bool:
	return _duel().apply_duel_between_round_swap_authority(actor, new_class_id, new_rune_id)


func _start_next_duel_round_authority(round_winner_team: int, round_winner_name: String) -> void:
	_duel().start_next_duel_round_authority(round_winner_team, round_winner_name)


func _reset_duel_arena_props_local(storm_seed: int) -> void:
	_duel().reset_duel_arena_props_local(storm_seed)


@rpc("authority", "call_remote", "reliable")
func _rpc_reset_duel_arena(storm_seed: int) -> void:
	_duel().reset_duel_arena_props_local(storm_seed)


func _reset_duel_arena_authority() -> void:
	_duel().reset_duel_arena_authority()


func activate_duel_overdrive_authority() -> void:
	_duel().activate_duel_overdrive_authority()


func _activate_duel_overdrive_local() -> void:
	_duel().activate_duel_overdrive_local()


func _notify_duel_round_local(next_round: int, scores_dict: Dictionary, sub_msg: String) -> void:
	_duel().notify_duel_round_local(next_round, scores_dict, sub_msg)


func _trigger_match_over_all(winning_team: int, winner_name: String) -> void:
	match_ended = true
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_match_over.rpc(winning_team, winner_name, duel_round_history.duplicate(true))
	_show_match_over_local(winning_team, winner_name)


func _show_match_over_local(winning_team: int, winner_name: String, round_hist: Array = []) -> void:
	match_ended = true
	if not round_hist.is_empty():
		_duel().sync_duel_round_history(round_hist)
	AudioManager.set_tension_level(0.0)
	if local_player != null:
		local_player.set_ui_blocked(true)
		var is_victory := (winning_team == local_player.team_id)
		if is_victory:
			AudioManager.play_bgm("bgm_ghibli_victory", 0.5, -10.0)
			AudioManager.play_sfx("victory_fanfare", -2.0)
			AudioManager.play_sfx("trophy_fanfare", -3.0)
			spawn_victory_fireworks(local_player.global_position)
			spawn_victory_trophy_pedestal(local_player.global_position)
			spawn_aoe_ring(local_player.global_position + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.86, 0.24), 6.2)
			local_player._emote_cd = 0.0
			local_player.try_emote()
			if not NetworkManager.is_networked and DisplayServer.get_name() != "headless" and not GameConfig.is_silent_automated_run() and is_inside_tree():
				_victory_slowmo_timer = 0.60
				Engine.time_scale = 0.38
		GameConfig.record_match_stats(is_victory, local_player.kills, local_player.assists, int(round(local_player.damage_dealt)), true, local_player.class_id, GameConfig.match_mode)
		var badges: Array = []
		if is_victory:
			badges.append(["👑 แชมป์อาณาจักร (Crown Victor)", Color(1.0, 0.86, 0.24)])
		if local_player.kills >= 3 or local_player.damage_dealt >= 1200.0:
			badges.append(["🎯 แม่นดั่งเหยี่ยว (Sharpshooter)", Color(1.0, 0.42, 0.34)])
		if local_player.weapon_rarity >= 3:
			badges.append(["🔨 ปรมาจารย์เตาหลอม (Forge Master)", Color(1.0, 0.64, 0.20)])
		if completed_contracts_count >= 1:
			badges.append(["📜 นักล่าภารกิจ (Contract Hunter)", Color(0.32, 0.90, 1.0)])
		if local_player.campfires_deployed >= 1:
			badges.append(["🔥 แพทย์สนาม (Field Medic)", Color(0.30, 0.98, 0.64)])
		if local_player.cluck_count >= 1 and is_victory:
			badges.append(["🍗 ผู้รอดชีวิต (Chicken Survivor)", Color(1.0, 0.72, 0.32)])
		if forest_stag_defeated_by_local:
			badges.append(["🦌 ผู้พิชิตเทพกวาง (Stag Slayer)", Color(0.36, 0.96, 0.78)])
		if duo_harmony_count >= 1:
			badges.append(["🤝 คู่หูใจตรงกัน (Duo Harmony)", Color(1.0, 0.62, 0.80)])
		if biome_explorer_tier_claimed >= 2 or visited_biomes.size() >= EXPLORER_BIOME_IDS.size():
			badges.append(["🗺️ นักสำรวจครบ 6 ดินแดน", Color(1.0, 0.86, 0.34)])
		last_match_progression = {}
		if GameConfig.has_method("record_match_progression"):
			var prog_summary := {
				"won": is_victory,
				"kills": local_player.kills,
				"damage": local_player.damage_dealt,
				"class_id": local_player.class_id,
				"mode": GameConfig.match_mode,
				"biomes_visited": maxi(1, maxi(local_biomes_visited, visited_biomes.size())),
				"shrines_claimed": local_shrines_claimed,
				"forges_crafted": local_forges_crafted,
				"duo_assists": maxi(local_player.assists, local_duo_assists),
				"starforged_crafted": local_starforged_crafted,
				"elemental_combos": local_elemental_combos,
				"perfect_dodges": local_perfect_dodges,
				"bounties_completed": local_bounties_completed,
				"contracts_completed": completed_contracts_count,
				"contract_xp": local_contract_xp_earned,
				"mvp_badges": badges
			}
			var prog_res: Variant = GameConfig.call("record_match_progression", prog_summary)
			if prog_res is Dictionary:
				last_match_progression = prog_res as Dictionary
				if hud == null:
					if int(last_match_progression.get("level_after", 1)) > int(last_match_progression.get("level_before", 1)):
						AudioManager.play_sfx("level_up_fanfare", -2.5)
					var new_ms: Variant = last_match_progression.get("new_milestones", [])
					if new_ms is Array and not (new_ms as Array).is_empty():
						AudioManager.play_sfx("milestone_unlock", -2.5)
		var result_prog: Dictionary = last_match_progression.duplicate(true)
		if local_player.has_method("get_combat_recap_summary"):
			var recap_raw: Variant = local_player.call("get_combat_recap_summary")
			if recap_raw is Dictionary:
				result_prog["combat_recap"] = recap_raw
				last_match_progression["combat_recap"] = recap_raw
		record_local_timeline_event("victory" if is_victory else "eliminated", "Victory Royale!" if is_victory else "Final Stand", "คว้าชัย Victory Royale!" if is_victory else "สิ้นสุดศึกการต่อสู้", 5)
		result_prog["match_timeline"] = match_timeline.get_highlights(5)
		result_prog["rivalry_summary"] = nemesis_service.get_post_match_rivalry_summary(local_player.entity_id, GameConfig.ui_language == "en")
		last_match_progression["match_timeline"] = result_prog["match_timeline"]
		var telem_snap: Dictionary = match_timeline.build_match_telemetry_snapshot(self, _match_elapsed, is_victory)
		result_prog["telemetry_snapshot"] = telem_snap
		last_match_progression["telemetry_snapshot"] = telem_snap
		print(MatchTimelineTracker.format_telemetry_log_line(telem_snap))
		if hud != null:
			hud.show_match_result(is_victory, winner_name, local_player.kills, int(round(local_player.damage_dealt)), _match_elapsed, local_player.weapon_rarity, local_player.assists, duel_round_history, badges, result_prog)


func record_local_timeline_event(kind: String, title_en: String, title_th: String, priority: int = 2) -> void:
	if match_timeline != null:
		match_timeline.record_event(kind, _match_elapsed, title_en, title_th, priority)


func spawn_victory_fireworks(center_pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	var palette := [
		Color(1.0, 0.84, 0.36),
		Color(0.46, 0.88, 0.96),
		Color(1.0, 0.66, 0.76),
		Color(0.48, 0.92, 0.64),
		Color(0.84, 0.72, 0.98),
	]
	for i in range(palette.size()):
		var col: Color = palette[i]
		var ang := (float(i) / float(palette.size())) * TAU + randf_range(-0.3, 0.3)
		var rad := randf_range(5.5, 11.5)
		var launch_pos := center_pos + Vector3(cos(ang) * rad, 1.2, sin(ang) * rad)
		var apex := launch_pos + Vector3(randf_range(-1.5, 1.5), randf_range(14.0, 21.0), randf_range(-1.5, 1.5))
		var delay := float(i) * 0.28

		var rocket := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.28
		sm.height = 0.56
		sm.radial_segments = 10
		sm.rings = 6
		sm.material = _vfx_make_puff_mat(col, Color(1.0, 0.97, 0.84), col.darkened(0.38), 0.96, 0.14, 2.2, 1.6)
		rocket.mesh = sm
		rocket.position = launch_pos
		rocket.visible = false
		rocket.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(rocket)

		var tw := create_tween()
		tw.tween_interval(delay)
		tw.tween_callback(func():
			if is_instance_valid(rocket):
				rocket.visible = true
		)
		tw.tween_property(rocket, "position", apex, randf_range(0.65, 0.88)).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		tw.tween_callback(func():
			if is_instance_valid(rocket):
				rocket.queue_free()
			if is_inside_tree():
				spawn_vfx_burst(apex, col, 2.6)
				spawn_aoe_ring(apex, col, 3.4)
				_vfx_spawn_petal_motes(apex, col, 10, 2.6, 1.8, 0.85)
				AudioManager.play_sfx("fireball_explode", -11.0)
				AudioManager.play_sfx("pickup_loot", -6.0)
		)


# --- INTERACTIONS: CHESTS, PICKUPS, DISENCHANT, FORGE ---

func request_interact(actor_id: int, target_node: Node) -> void:
	if target_node is LootChest:
		var cid := (target_node as LootChest).chest_id
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_open_chest.rpc_id(1, actor_id, cid)
		else:
			_open_chest_authority(actor_id, cid)
	elif target_node is LootPickup:
		var pid := (target_node as LootPickup).pickup_id
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_pickup.rpc_id(1, actor_id, pid, false)
		else:
			_handle_pickup_authority(actor_id, pid, false)
	elif target_node is RealmEventNode:
		var ev_id := (target_node as RealmEventNode).event_id
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_realm_event.rpc_id(1, actor_id, ev_id)
		else:
			_interact_realm_event_authority(actor_id, ev_id)
	elif target_node != null and target_node.has_meta("regional_shrine_id"):
		request_regional_shrine_channel(actor_id, String(target_node.get_meta("regional_shrine_id")))
	elif target_node != null and target_node.has_meta("catbus_stop_idx"):
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_catbus_ride.rpc_id(1, actor_id)
		else:
			var actor: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor):
				_catbus_cd = 0.0
				try_ride_catbus_express(actor, true, true)
	elif target_node != null and target_node.has_meta("spirit_express_train"):
		var actor_ex: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_ex):
			try_claim_spirit_express_ticket(actor_ex)
	elif target_node != null and target_node.has_meta("tidal_treasure_chest"):
		var actor_tt: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_tt):
			try_claim_tidal_treasure(actor_tt)
	elif target_node != null and (target_node.has_meta("moon_parcel_drop") or (world_builder != null and target_node == world_builder.moon_parcel_node)):
		var actor_mp: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_mp):
			try_claim_moon_parcel(actor_mp)
	elif target_node != null and target_node.has_meta("watchtower_updraft"):
		if NetworkManager.is_networked and not multiplayer.is_server():
			var u_idx := world_builder.watchtower_updraft_nodes.find(target_node) if world_builder != null else -1
			if u_idx >= 0:
				_rpc_request_watchtower_updraft.rpc_id(1, actor_id, u_idx)
		else:
			var actor_wt: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_wt):
				try_trigger_watchtower_updraft(actor_wt, target_node as Node3D)
	elif target_node != null and target_node.has_meta("volcanic_geyser"):
		if NetworkManager.is_networked and not multiplayer.is_server():
			var g_idx := world_builder.volcanic_geyser_nodes.find(target_node) if (world_builder != null and "volcanic_geyser_nodes" in world_builder) else -1
			if g_idx >= 0:
				_rpc_request_volcanic_geyser.rpc_id(1, actor_id, g_idx)
		else:
			var actor_vg: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_vg):
				try_trigger_volcanic_geyser(actor_vg, target_node as Node3D)
	elif target_node != null and target_node.has_meta("sky_lift_tower"):
		if NetworkManager.is_networked and not multiplayer.is_server():
			var sl_idx := world_builder.sky_lift_nodes.find(target_node) if (world_builder != null and "sky_lift_nodes" in world_builder) else -1
			if sl_idx >= 0:
				_rpc_request_sky_lift.rpc_id(1, actor_id, sl_idx)
		else:
			var actor_sl: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_sl):
				try_trigger_sky_lift(actor_sl, target_node as Node3D)
	elif target_node != null and target_node.has_meta("airship_parachute_crate"):
		try_open_airship_crate(actor_id, int(target_node.get_meta("crate_id", -1)))
	elif target_node != null and target_node.has_meta("bounty_notice_board"):
		var actor_bb: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_bb):
			try_accept_bounty_contract(actor_bb)
	elif target_node != null and target_node.has_meta("gale_ring_pad"):
		if NetworkManager.is_networked and not multiplayer.is_server():
			var gp_idx := world_builder.gale_ring_pads.find(target_node) if (world_builder != null and "gale_ring_pads" in world_builder) else -1
			if gp_idx >= 0:
				_rpc_request_gale_ring_pad.rpc_id(1, actor_id, gp_idx)
		else:
			var actor_gp: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_gp):
				try_trigger_gale_ring_pad(actor_gp, target_node as Node3D)
	elif target_node != null and target_node.has_meta("sun_sail_pad"):
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_sun_sail_pad.rpc_id(1, actor_id)
		else:
			var actor_ss: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_ss):
				try_trigger_sun_sail_pad(actor_ss)
	elif target_node != null and target_node.has_meta("night_market_stall"):
		var nm_sid: String = String(target_node.get_meta("night_market_stall_id", ""))
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_buy_night_market_dish.rpc_id(1, actor_id, nm_sid)
		else:
			var actor_nm: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_nm):
				try_buy_night_market_dish(actor_nm, nm_sid)
	elif target_node != null and target_node.has_meta("sky_lantern_altar"):
		var sl_aid: String = String(target_node.get_meta("sky_lantern_altar_id", ""))
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_release_sky_lanterns.rpc_id(1, actor_id, sl_aid)
		else:
			var actor_sl_a: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_sl_a):
				try_release_sky_lanterns(actor_sl_a, sl_aid)
	elif target_node != null and target_node.has_meta("wishing_well"):
		var ww_id: String = String(target_node.get_meta("wishing_well_id", ""))
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_wishing_well_wish.rpc_id(1, actor_id, ww_id)
		else:
			var actor_ww: Combatant = combatants.get(actor_id) as Combatant
			if is_instance_valid(actor_ww):
				try_make_wishing_well_wish(actor_ww, ww_id)
	elif target_node != null and target_node.has_meta("starfall_crystal"):
		var sc_id: int = int(target_node.get_meta("starfall_crystal_id", -1))
		var actor_sc: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_sc):
			try_harvest_starfall_crystal(actor_sc, sc_id)
	elif target_node != null and target_node.has_meta("vault_key_pickup"):
		var actor_vk: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_vk):
			try_collect_vault_key(actor_vk, int(target_node.get_meta("key_idx", -1)))
	elif target_node != null and target_node.has_meta("spirit_vault_idx"):
		var actor_sv: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_sv):
			try_unlock_spirit_vault(actor_sv, int(target_node.get_meta("spirit_vault_idx", -1)))
	elif target_node != null and (target_node.has_meta("zipline_tower") or target_node.has_meta("zipline_route_idx")):
		var actor_zp: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_zp):
			try_interact_zipline(actor_zp)
	elif target_node != null and (target_node.has_meta("fishing_spot") or target_node.has_meta("fishing_spot_idx")):
		var actor_fs: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_fs):
			actor_fs.try_start_fishing(int(target_node.get_meta("fishing_spot_idx", -1)))
	elif target_node != null and target_node.has_meta("sensory_mini_poi_id"):
		var actor_sp: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_sp):
			trigger_sensory_mini_poi(actor_sp, String(target_node.get_meta("sensory_mini_poi_id", "")))
	elif target_node is PortableCampfire:
		var actor_cf: Combatant = combatants.get(actor_id) as Combatant
		if is_instance_valid(actor_cf):
			(target_node as PortableCampfire).stoke_campfire(actor_cf)
	elif target_node is ForgeStation:
		var actor_fg: Combatant = combatants.get(actor_id) as Combatant
		var fg_node := target_node as ForgeStation
		if is_instance_valid(actor_fg) and fg_node.can_stoke_bellows(actor_fg.entity_id, actor_fg.team_id):
			request_forge_stoke(actor_fg, fg_node)
		elif is_instance_valid(actor_fg) and actor_fg == local_player:
			_open_forge_ui(fg_node)


func request_pickup(actor_id: int, pickup: LootPickup) -> void:
	if not is_instance_valid(pickup) or pickup.picked_up:
		return
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_pickup.rpc_id(1, actor_id, pickup.pickup_id, false)
	else:
		_handle_pickup_authority(actor_id, pickup.pickup_id, false)


func request_disenchant(actor_id: int, pickup: LootPickup) -> void:
	if not is_instance_valid(pickup):
		return
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_pickup.rpc_id(1, actor_id, pickup.pickup_id, true)
	else:
		_handle_pickup_authority(actor_id, pickup.pickup_id, true)


func is_pickup_auto_eligible(actor: Combatant, p: LootPickup) -> bool:
	if not is_instance_valid(actor) or not is_instance_valid(p) or p.picked_up:
		return false
	if actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
		return false
	match p.kind:
		"shards":
			return actor.shards < 9999
		"chicken_trophy":
			return true
		"potion_hp":
			return actor.hp_potions < 5
		"potion_armor":
			return actor.armor_potions < 5
		"weapon":
			return p.class_id == actor.get_weapon_class() and p.get_weapon_power() > actor.get_weapon_power()
		"ability_upgrade":
			return p.rarity > actor.ability_rarity
		_:
			return false


func _get_pickup_toast_style(actor: Combatant, p: LootPickup) -> Dictionary:
	var r_tiers := GameConfig.RARITY_TIERS
	var r_idx := clampi(p.rarity, 0, r_tiers.size() - 1)
	var r_col: Color = r_tiers[r_idx]["color"]
	match p.kind:
		"shards":
			return {"text": "💎 +%d Shards" % p.amount, "color": Color(1.0, 0.84, 0.28)}
		"chicken_trophy":
			return {"text": "🏆 Golden Chicken Trophy (+%d Shards)" % p.amount, "color": Color(1.0, 0.88, 0.30)}
		"potion_hp":
			return {"text": "🧪 Health Potion (%d/5)" % mini(5, actor.hp_potions + 1), "color": Color(0.32, 0.96, 0.52)}
		"potion_armor":
			return {"text": "🛡️ Armor Potion (%d/5)" % mini(5, actor.armor_potions + 1), "color": Color(0.34, 0.86, 1.0)}
		"weapon":
			return {"text": "⚔️ %s" % p.get_display_name(), "color": r_col}
		"ability_upgrade":
			return {"text": "✨ %s" % p.get_display_name(), "color": r_col}
		_:
			return {"text": p.get_display_name(), "color": Color(1.0, 0.90, 0.44)}


func try_auto_pickup_for(actor: Combatant) -> int:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
		return 0
	var auto_on: bool = bool(GameConfig.get("auto_pickup_enabled")) if ("auto_pickup_enabled" in GameConfig) else true
	if not auto_on:
		return 0
	var candidates: Array[Dictionary] = []
	for p_raw in pickups.values():
		var p: LootPickup = p_raw as LootPickup
		if not is_instance_valid(p) or p.picked_up:
			continue
		if _pending_auto_pickup_ids.has(p.pickup_id):
			continue
		if int(p.get_meta("drop_owner_id", -1)) == actor.entity_id and Time.get_ticks_msec() < int(p.get_meta("drop_owner_grace_until_ms", 0)):
			continue
		var diff: Vector3 = p.global_position - actor.global_position
		var hdist: float = Vector2(diff.x, diff.z).length()
		if hdist > AUTO_PICKUP_RADIUS or absf(diff.y) > 2.2:
			continue
		if not is_pickup_auto_eligible(actor, p):
			continue
		var prio: int = 0
		if p.kind == "weapon" or p.kind == "ability_upgrade":
			prio = 10 + p.rarity
		elif p.kind == "shards" or p.kind == "chicken_trophy":
			prio = 20
		candidates.append({"pickup": p, "prio": prio, "hdist": hdist})
	if candidates.is_empty():
		return 0
	candidates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if int(a["prio"]) != int(b["prio"]):
			return int(a["prio"]) > int(b["prio"])
		return float(a["hdist"]) < float(b["hdist"])
	)
	var picked_cnt: int = 0
	var is_remote_client: bool = NetworkManager.is_networked and not multiplayer.is_server()
	var best_pending_w: int = actor.get_weapon_power()
	var best_pending_a: int = actor.ability_rarity
	for cand in candidates:
		var p: LootPickup = cand["pickup"] as LootPickup
		if not is_instance_valid(p) or p.picked_up:
			continue
		if not is_pickup_auto_eligible(actor, p):
			continue
		if is_remote_client:
			if p.kind == "weapon":
				if p.get_weapon_power() <= best_pending_w:
					continue
				best_pending_w = p.get_weapon_power()
			elif p.kind == "ability_upgrade":
				if p.rarity <= best_pending_a:
					continue
				best_pending_a = p.rarity
			_pending_auto_pickup_ids[p.pickup_id] = 0.85
		var toast_info: Dictionary = _get_pickup_toast_style(actor, p)
		request_pickup(actor.entity_id, p)
		picked_cnt += 1
		auto_pickups_collected += 1
		if actor == local_player and hud != null and hud.has_method("push_loot_pickup_toast"):
			hud.call("push_loot_pickup_toast", String(toast_info["text"]), toast_info["color"] as Color)
	if picked_cnt > 0 and actor == local_player:
		AudioManager.play_sfx("auto_pickup_chime", -4.5)
	return picked_cnt


func is_pickup_safe_to_disenchant(actor: Combatant, p: LootPickup) -> bool:
	if not is_instance_valid(actor) or not is_instance_valid(p) or p.picked_up:
		return false
	match p.kind:
		"weapon":
			return p.get_weapon_power() <= actor.get_weapon_power()  # any class can hold any type, so only weaker/equal is junk
		"ability_upgrade":
			return p.rarity <= actor.ability_rarity
		"potion_hp":
			return actor.hp_potions >= 5
		"potion_armor":
			return actor.armor_potions >= 5
		_:
			return false


func request_area_disenchant(actor_id: int, radius: float = 5.2) -> Dictionary:
	return _cfs().request_area_disenchant(actor_id, radius)


func _play_area_disenchant_fx_local(actor_id: int, center_pos: Vector3, cnt: int, total_sh: int, swept_positions: Array = []) -> void:
	_cfs().play_area_disenchant_fx_local(actor_id, center_pos, cnt, total_sh, swept_positions)


func _spawn_area_disenchant_vfx(center_pos: Vector3, swept_positions: Array) -> void:
	_cfs().spawn_area_disenchant_vfx(center_pos, swept_positions)


func request_share_supplies(actor_id: int) -> void:
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_share_supplies.rpc_id(1, actor_id)
	else:
		_share_supplies_authority(actor_id)


func _share_supplies_authority(actor_id: int) -> bool:
	return _cfs().share_supplies_authority(actor_id)


func _open_chest_authority(actor_id: int, chest_id: int) -> void:
	_cfs().open_chest_authority(actor_id, chest_id)


func _start_relic_unlock_local(chest_id: int, actor_name: String) -> void:
	_cfs().start_relic_unlock_local(chest_id, actor_name)


func _update_secret_relics(delta: float) -> void:
	_cfs().update_secret_relics(delta)


func complete_secret_relic_unlock_authority(ch: LootChest) -> void:
	_cfs().complete_secret_relic_unlock_authority(ch)


func _spawn_random_supply_drop_authority() -> void:
	_cfs().spawn_random_supply_drop_authority()


func spawn_supply_drop_authority(ground_pos: Vector3) -> LootChest:
	return _cfs().spawn_supply_drop_authority(ground_pos)


func _spawn_supply_drop_local(chest_id: int, ground_pos: Vector3) -> LootChest:
	return _cfs().spawn_supply_drop_local(chest_id, ground_pos)


func spawn_footstep_dust(pos: Vector3, is_mounted: bool = false, aura_col: Color = Color(1.0, 0.86, 0.36)) -> void:
	if not is_inside_tree():
		return
	var pool := _ensure_vfx_pool()
	var count := 2 if is_mounted else 1
	var dust_col := Color(0.86, 0.82, 0.72, 0.62)
	for i in range(count):
		var lat := (-0.28 if i == 0 else 0.28) if is_mounted else 0.0
		var dpos := pos + Vector3(lat + randf_range(-0.14, 0.14), 0.14, randf_range(-0.18, 0.18))
		pool.spawn_dust(dpos, dust_col, 0.85 if is_mounted else 0.55, 0.40)
	if is_mounted:
		pool.spawn_hit_flash(pos + Vector3(0.0, 0.22, 0.0), aura_col.lerp(Color(0.96, 0.92, 0.54), 0.45), 0.62, 0.28)


func _spawn_pickup_authority(pos: Vector3, kind: String, class_id: String, rarity: int, amount: int, preserve_y: bool = false) -> LootPickup:
	return _cfs().spawn_pickup_authority(pos, kind, class_id, rarity, amount, preserve_y)


func _spawn_pickup_local(pid: int, pos: Vector3, kind: String, class_id: String, rarity: int, amount: int) -> void:
	_cfs().spawn_pickup_local(pid, pos, kind, class_id, rarity, amount)


func _handle_pickup_authority(actor_id: int, pid: int, disenchant: bool) -> void:
	_cfs().handle_pickup_authority(actor_id, pid, disenchant)


func _remove_pickup_local(pid: int) -> void:
	_cfs().remove_pickup_local(pid)


# --- FORGE UI, FIELD ANVIL, CRAFTING & ROYAL CONTRACTS (delegated to ContractAndForgeService) ---

func _open_forge_ui(forge: ForgeStation) -> void:
	_cfs().open_forge_ui(forge)


func _find_forge_by_id(forge_id: String) -> ForgeStation:
	return _cfs().find_forge_by_id(forge_id)


func spawn_field_anvil_authority(owner_id: int, _owner_team: int, deploy_pos: Vector3, owner_name: String = "Hero") -> ForgeStation:
	return _cfs().spawn_field_anvil_authority(owner_id, _owner_team, deploy_pos, owner_name)


func _spawn_field_anvil_local(fid: String, owner_id: int, final_pos: Vector3, _owner_name: String = "Hero") -> ForgeStation:
	return _cfs().spawn_field_anvil_local(fid, owner_id, final_pos, _owner_name)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_field_anvil(fid: String, owner_id: int, final_pos: Vector3, owner_name: String) -> void:
	_cfs().spawn_field_anvil_local(fid, owner_id, final_pos, owner_name)
	AudioManager.play_sfx_3d("lan_anvil_sync_ring", final_pos + Vector3(0.0, 1.0, 0.0), -3.0)


func request_forge_stoke(actor: Combatant, forge: ForgeStation) -> Dictionary:
	return _cfs().request_forge_stoke(actor, forge)


func _update_forge_threat_monitor(delta: float) -> void:
	_cfs().update_forge_threat_monitor(delta)


func get_forge_threat_status() -> Dictionary:
	return _forge_threat_status.duplicate()


func _on_forge_ui_closed() -> void:
	if local_player != null and not match_ended:
		local_player.set_ui_blocked(false)


func request_forge_craft(forge: ForgeStation, craft_type: String, actor: Combatant = null) -> bool:
	return _cfs().request_forge_craft(forge, craft_type, actor)


func _on_ui_craft_requested(forge: ForgeStation, craft_type: String) -> void:
	request_forge_craft(forge, craft_type, local_player)


func _start_forge_craft_authority(forge_id: String, actor_id: int, craft_type: String) -> void:
	_cfs().start_forge_craft_authority(forge_id, actor_id, craft_type)


func _on_forge_craft_completed(forge: ForgeStation, craft_type: String, owner_id: int, owner_team: int) -> void:
	_cfs().on_forge_craft_completed(forge, craft_type, owner_id, owner_team)


func _get_royal_contract_pool() -> Array:
	return _cfs().get_royal_contract_pool()


func _get_contracts_for_slot(slot_name: String) -> Array:
	return _cfs().get_contracts_for_slot(slot_name)


func _init_parallel_contract_slots() -> void:
	_cfs().init_parallel_contract_slots()


func get_parallel_contract_slots() -> Array[Dictionary]:
	return _cfs().get_parallel_contract_slots()


func get_active_contract_info() -> Dictionary:
	return _cfs().get_active_contract_info()


func _get_peer_contract_state(actor_id: int) -> Dictionary:
	return _cfs().get_peer_contract_state(actor_id)


func advance_royal_contract(actor_id: int, contract_kind: String, delta_val: float = 1.0) -> void:
	_cfs().advance_royal_contract(actor_id, contract_kind, delta_val)


func _apply_local_contract_sync(c_idx: int, c_prog: float, c_done: int, just_completed: bool, rw_shards: int, rw_armor: int, _contract_thai: String) -> void:
	_cfs().apply_local_contract_sync(c_idx, c_prog, c_done, just_completed, rw_shards, rw_armor, _contract_thai)


func spawn_victory_trophy_pedestal(center_pos: Vector3) -> Node3D:
	return _cfs().spawn_victory_trophy_pedestal(center_pos)


# --- VFX & FLOATING DAMAGE NUMBERS ---

func _notify_local_kill_streak(kills_count: int, killer_name: String) -> void:
	AudioManager.play_sfx("kill_streak", -3.0)
	if hud != null and hud.has_method("show_kill_streak_banner"):
		hud.call("show_kill_streak_banner", kills_count, killer_name)


var _vfx_puff_shader: Shader = null
var _vfx_ribbon_shader: Shader = null
var _vfx_rune_shader: Shader = null


func _vfx_get_puff_shader() -> Shader:
	if _vfx_puff_shader == null and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		_vfx_puff_shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
	return _vfx_puff_shader


func _vfx_get_ribbon_shader() -> Shader:
	if _vfx_ribbon_shader == null and ResourceLoader.exists("res://shaders/ghibli_vfx_ribbon.gdshader"):
		_vfx_ribbon_shader = load("res://shaders/ghibli_vfx_ribbon.gdshader") as Shader
	return _vfx_ribbon_shader


func _vfx_get_rune_shader() -> Shader:
	if _vfx_rune_shader == null and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		_vfx_rune_shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
	return _vfx_rune_shader


func _vfx_make_puff_mat(mid_col: Color, hi_col: Color, sh_col: Color, alpha: float = 0.88, disp: float = 0.16, spd: float = 1.4, boost: float = 1.28) -> Material:
	var shd := _vfx_get_puff_shader()
	if shd != null:
		var mat := ShaderMaterial.new()
		mat.shader = shd
		mat.set_shader_parameter("color_highlight", Color(hi_col.r, hi_col.g, hi_col.b, 1.0))
		mat.set_shader_parameter("color_mid", Color(mid_col.r, mid_col.g, mid_col.b, alpha))
		mat.set_shader_parameter("color_shadow", Color(sh_col.r, sh_col.g, sh_col.b, alpha))
		mat.set_shader_parameter("rim_color", Color(hi_col.r, hi_col.g, hi_col.b, 1.0))
		mat.set_shader_parameter("puff_displacement", disp)
		mat.set_shader_parameter("scroll_speed", spd)
		mat.set_shader_parameter("dissolve", 0.08)
		mat.set_shader_parameter("alpha_fade", 1.0)
		mat.set_shader_parameter("emission_boost", boost)
		mat.set_shader_parameter("seed_offset", randf() * 16.0)
		return mat
	var fb := StandardMaterial3D.new()
	fb.albedo_color = Color(mid_col.r, mid_col.g, mid_col.b, alpha)
	fb.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fb.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return fb


func _vfx_make_ribbon_mat(core: Color, edge: Color, accent: Color, spd: float = 2.6, petal: float = 0.28, mythic: bool = false) -> Material:
	var shd := _vfx_get_ribbon_shader()
	if shd != null:
		var mat := ShaderMaterial.new()
		mat.shader = shd
		mat.set_shader_parameter("color_core", Color(core.r, core.g, core.b, 1.0))
		mat.set_shader_parameter("color_edge", Color(edge.r, edge.g, edge.b, 0.92))
		mat.set_shader_parameter("color_accent", Color(accent.r, accent.g, accent.b, 1.0))
		mat.set_shader_parameter("scroll_speed", spd)
		mat.set_shader_parameter("petal_cutout", petal)
		mat.set_shader_parameter("is_mythic", 1.0 if mythic else 0.0)
		mat.set_shader_parameter("emission_boost", 1.72 if mythic else 1.48)
		mat.set_shader_parameter("alpha_fade", 1.0)
		return mat
	var fb := StandardMaterial3D.new()
	fb.albedo_color = edge
	fb.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fb.cull_mode = BaseMaterial3D.CULL_DISABLED
	fb.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return fb


func _vfx_make_rune_mat(rune_col: Color, wash_col: Color, accent_col: Color, petals: float = 8.0, spin: float = 0.9, wash_amt: float = 0.36, mode: int = 0, boost: float = 1.50) -> Material:
	var shd := _vfx_get_rune_shader()
	if shd != null:
		var mat := ShaderMaterial.new()
		mat.shader = shd
		mat.set_shader_parameter("mode", mode)
		mat.set_shader_parameter("rune_color", Color(rune_col.r, rune_col.g, rune_col.b, 0.95))
		mat.set_shader_parameter("wash_color", wash_col)
		mat.set_shader_parameter("accent_color", Color(accent_col.r, accent_col.g, accent_col.b, 1.0))
		mat.set_shader_parameter("petal_count", petals)
		mat.set_shader_parameter("spin_speed", spin)
		mat.set_shader_parameter("inner_wash", wash_amt)
		mat.set_shader_parameter("emission_boost", boost)
		mat.set_shader_parameter("alpha_fade", 1.0)
		return mat
	var fb := StandardMaterial3D.new()
	fb.albedo_color = rune_col
	fb.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fb.cull_mode = BaseMaterial3D.CULL_DISABLED
	fb.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return fb


func _vfx_build_arc_mesh(radius: float, width: float, angle_span: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var segs := 18
	var r_in := maxf(0.1, radius - width * 0.5)
	var r_out := radius + width * 0.5
	for i in range(segs):
		var t0 := float(i) / float(segs)
		var t1 := float(i + 1) / float(segs)
		var a0 := lerpf(-angle_span * 0.5, angle_span * 0.5, t0)
		var a1 := lerpf(-angle_span * 0.5, angle_span * 0.5, t1)
		var p00 := Vector3(sin(a0) * r_in, 0.0, cos(a0) * r_in)
		var p01 := Vector3(sin(a0) * r_out, 0.0, cos(a0) * r_out)
		var p10 := Vector3(sin(a1) * r_in, 0.0, cos(a1) * r_in)
		var p11 := Vector3(sin(a1) * r_out, 0.0, cos(a1) * r_out)
		st.set_uv(Vector2(t0, 0.0)); st.add_vertex(p00)
		st.set_uv(Vector2(t0, 1.0)); st.add_vertex(p01)
		st.set_uv(Vector2(t1, 1.0)); st.add_vertex(p11)
		st.set_uv(Vector2(t0, 0.0)); st.add_vertex(p00)
		st.set_uv(Vector2(t1, 1.0)); st.add_vertex(p11)
		st.set_uv(Vector2(t1, 0.0)); st.add_vertex(p10)
	st.generate_normals()
	return st.commit()


func _vfx_build_spiral_mesh(radius: float, height: float, turns: float, width: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var segs := 28
	for i in range(segs):
		var t0 := float(i) / float(segs)
		var t1 := float(i + 1) / float(segs)
		var a0 := t0 * TAU * turns
		var a1 := t1 * TAU * turns
		var r0 := radius * (1.0 - t0 * 0.18)
		var r1 := radius * (1.0 - t1 * 0.18)
		var y0 := t0 * height
		var y1 := t1 * height
		var p00 := Vector3(cos(a0) * r0, y0 - width * 0.5, sin(a0) * r0)
		var p01 := Vector3(cos(a0) * r0, y0 + width * 0.5, sin(a0) * r0)
		var p10 := Vector3(cos(a1) * r1, y1 - width * 0.5, sin(a1) * r1)
		var p11 := Vector3(cos(a1) * r1, y1 + width * 0.5, sin(a1) * r1)
		st.set_uv(Vector2(t0, 0.0)); st.add_vertex(p00)
		st.set_uv(Vector2(t0, 1.0)); st.add_vertex(p01)
		st.set_uv(Vector2(t1, 1.0)); st.add_vertex(p11)
		st.set_uv(Vector2(t0, 0.0)); st.add_vertex(p00)
		st.set_uv(Vector2(t1, 1.0)); st.add_vertex(p11)
		st.set_uv(Vector2(t1, 0.0)); st.add_vertex(p10)
	st.generate_normals()
	return st.commit()


func _vfx_spawn_petal_motes(pos: Vector3, col: Color, count: int, spread_r: float, rise_h: float, dur: float) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	if is_instance_valid(vfx_pool) and vfx_pool.spawn_petal_motes(pos, col, count, spread_r, rise_h, dur):
		return


func _vfx_spawn_puff_cloud(pos: Vector3, radius: float, mid_col: Color, hi_col: Color, _sh_col: Color, _target_pos: Vector3, end_scale: float, dur: float, alpha: float = 0.82) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	if is_instance_valid(vfx_pool):
		var col := mid_col.lerp(hi_col, 0.35)
		col.a = alpha
		vfx_pool.spawn_dust(pos, col, clampf(radius * maxf(0.85, end_scale * 0.55), 0.35, 2.2), dur)
		return


func spawn_emote_vfx(pos: Vector3, text: String, col: Color) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	spawn_vfx_burst(pos - Vector3(0.0, 0.4, 0.0), col, 1.35)
	var holder := Node3D.new()
	holder.position = pos
	add_child(holder)

	# Painterly Ghibli Celestial Lantern & Blossom Halo!
	var med := Node3D.new()
	med.position = Vector3(0.0, 0.42, 0.0)
	var orb_m := SphereMesh.new()
	orb_m.radius = 0.20
	orb_m.height = 0.40
	orb_m.radial_segments = 12
	orb_m.rings = 8
	orb_m.material = _vfx_make_puff_mat(col.lerp(Color(1.0, 0.88, 0.42), 0.55), Color(1.0, 0.98, 0.86), col.darkened(0.35), 0.95, 0.08, 1.5, 1.55)
	var m1 := MeshInstance3D.new()
	m1.mesh = orb_m
	m1.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	med.add_child(m1)

	var halo_p := PlaneMesh.new()
	halo_p.size = Vector2(0.96, 0.96)
	halo_p.material = _vfx_make_rune_mat(Color(1.0, 0.90, 0.46), Color(col.r, col.g, col.b, 0.30), Color(1.0, 0.98, 0.88), 8.0, 1.4, 0.28, 0, 1.6)
	var m2 := MeshInstance3D.new()
	m2.mesh = halo_p
	m2.rotation_degrees = Vector3(68.0, 0.0, 18.0)
	m2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	med.add_child(m2)
	holder.add_child(med)

	_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.35, 0.0), col.lerp(Color(1.0, 0.86, 0.44), 0.4), 7, 1.25, 1.15, 0.95)

	var lbl := Label3D.new()
	lbl.text = text
	lbl.font_size = 42
	lbl.outline_size = 10
	lbl.modulate = Color(1.0, 0.94, 0.54)
	lbl.outline_modulate = Color(0.14, 0.10, 0.06)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.no_depth_test = true
	holder.add_child(lbl)

	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(holder, "position:y", holder.position.y + 1.35, 1.45).set_ease(Tween.EASE_OUT)
	tw.tween_property(med, "rotation:y", TAU * 1.5, 1.45)
	tw.tween_property(med, "scale", Vector3.ONE * 0.01, 0.45).set_delay(1.0)
	tw.tween_property(lbl, "modulate:a", 0.0, 1.45).set_delay(0.55)
	tw.chain().tween_callback(holder.queue_free)


func spawn_resurrect_beam_all(pos: Vector3) -> void:
	spawn_resurrect_beam(pos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_resurrect_beam.rpc(pos)


func spawn_resurrect_beam(pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	AudioManager.play_sfx_3d("chicken_revive", pos, -1.0)
	spawn_vfx_burst(pos + Vector3(0.0, 1.4, 0.0), Color(0.48, 0.92, 0.96), 2.8)
	spawn_aoe_ring(pos + Vector3(0.0, 0.18, 0.0), Color(1.0, 0.86, 0.42), 5.2)
	spawn_aoe_ring(pos + Vector3(0.0, 0.32, 0.0), Color(0.46, 0.90, 0.96), 3.6)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.8, 0.0), Color(1.0, 0.88, 0.48), 14, 2.8, 3.6, 1.25)

	var beam := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.65
	cyl.bottom_radius = 1.25
	cyl.height = 32.0
	cyl.radial_segments = 20
	cyl.rings = 1
	cyl.cap_top = false
	cyl.cap_bottom = false
	var bmat := _vfx_make_rune_mat(Color(1.0, 0.88, 0.42), Color(0.46, 0.88, 0.96, 0.58), Color(1.0, 0.96, 0.84), 8.0, 1.2, 0.30, 2, 1.65)
	cyl.material = bmat
	beam.mesh = cyl
	beam.position = pos + Vector3(0.0, 16.0, 0.0)
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(beam)

	var spiral_m := _vfx_build_spiral_mesh(1.25, 5.2, 2.0, 0.42)
	var smat := _vfx_make_ribbon_mat(Color(1.0, 0.96, 0.82), Color(0.48, 0.88, 0.96), Color(1.0, 0.82, 0.42), 3.4, 0.32, true)
	var spiral := MeshInstance3D.new()
	spiral.mesh = spiral_m
	spiral.material_override = smat
	spiral.position = pos + Vector3(0.0, 0.2, 0.0)
	spiral.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(spiral)

	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(beam, "scale", Vector3(2.1, 1.0, 2.1), 1.35).set_ease(Tween.EASE_OUT)
	tw.tween_property(spiral, "rotation:y", TAU * 1.4, 1.25)
	tw.tween_property(spiral, "scale", Vector3(1.5, 1.35, 1.5), 1.25)
	if bmat is ShaderMaterial:
		tw.tween_property(bmat, "shader_parameter/alpha_fade", 0.0, 1.35)
	if smat is ShaderMaterial:
		tw.tween_property(smat, "shader_parameter/alpha_fade", 0.0, 1.25)
	tw.chain().tween_callback(func():
		if is_instance_valid(beam):
			beam.queue_free()
		if is_instance_valid(spiral):
			spiral.queue_free()
	)


func spawn_cast_flash(pos: Vector3, col: Color) -> void:
	if not is_inside_tree():
		return
	_ensure_vfx_pool()
	if vfx_pool != null and is_instance_valid(vfx_pool):
		vfx_pool.spawn_hit_flash(pos, col.lerp(Color(1.0, 0.97, 0.84), 0.45), 0.52, 0.20)
		return
	if DisplayServer.get_name() == "headless":
		return
	var hi := col.lerp(Color(1.0, 0.97, 0.84), 0.65)
	var sh := col.darkened(0.35)
	_vfx_spawn_puff_cloud(pos, 0.22, col, hi, sh, pos + Vector3(0.0, 0.14, 0.0), 1.45, 0.18, 0.86)


func spawn_aoe_ring_all(pos: Vector3, col: Color, radius: float) -> void:
	spawn_aoe_ring(pos, col, radius)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_aoe_ring.rpc(pos, col, radius)


func spawn_aoe_ring(pos: Vector3, col: Color, radius: float) -> void:
	if not is_inside_tree():
		return
	# Round 83 Perf: Zero-allocation pooled ring reuse via WorldVfxPool!
	_ensure_vfx_pool()
	if vfx_pool != null and is_instance_valid(vfx_pool):
		vfx_pool.spawn_ring(pos + Vector3(0.0, 0.08, 0.0), col, radius, 0.38)
		return


func spawn_vfx_burst_all(pos: Vector3, col: Color, scale_size: float) -> void:
	spawn_vfx_burst(pos, col, scale_size)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_vfx.rpc(pos, col, scale_size)


func spawn_vfx_burst(pos: Vector3, col: Color, scale_size: float) -> void:
	if not is_inside_tree():
		return
	# Round 83 Perf: Zero-allocation pooled impact burst via WorldVfxPool!
	_ensure_vfx_pool()
	if vfx_pool != null and is_instance_valid(vfx_pool):
		vfx_pool.spawn_burst(pos, col, scale_size)
		return


func spawn_class_ability_vfx_all(class_id: String, kind: String, pos: Vector3, dir_or_dest: Vector3) -> void:
	spawn_class_ability_vfx(class_id, kind, pos, dir_or_dest)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_class_ability_vfx.rpc(class_id, kind, pos, dir_or_dest)


func spawn_class_ability_vfx(class_id: String, kind: String, pos: Vector3, dir_or_dest: Vector3) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	match class_id:
		"warrior":
			var wcol := Color(0.98, 0.68, 0.24)
			if kind == "move" or kind == "leap_land":
				var is_land := (kind == "leap_land")
				var r_ring := 5.2 if is_land else 3.2
				# Carved earth-and-amber rune ripple + outward billowing dust-cloud ring + rising pebble/leaf motes
				_spawn_painterly_rune_disc(pos + Vector3(0.0, 0.10, 0.0), wcol, Color(0.76, 0.58, 0.36, 0.38), Vector3.ZERO, r_ring, 0.48, 8.0)
				var dust_n := 8 if is_land else 5
				for di in range(dust_n):
					var ang := (TAU * float(di)) / float(dust_n) + randf_range(-0.15, 0.15)
					var dir_v := Vector3(cos(ang), 0.0, sin(ang))
					var puff_r := 0.46 if is_land else 0.32
					_vfx_spawn_puff_cloud(
						pos + dir_v * 0.6 + Vector3(0.0, 0.25, 0.0),
						puff_r,
						Color(0.86, 0.78, 0.62),
						Color(1.0, 0.95, 0.80),
						Color(0.52, 0.42, 0.34),
						pos + dir_v * (r_ring * 0.85) + Vector3(0.0, 0.85, 0.0),
						2.1,
						0.44,
						0.78
					)
				_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.35, 0.0), Color(0.98, 0.76, 0.32), 10 if is_land else 6, r_ring * 0.65, 1.8, 0.56)
			else:
				# Primary / Throwing Axe: Golden-amber gouache crescent slash ribbon + warm wind-leaf motes!
				var is_mythic := (kind == "primary_mythic")
				var yaw := atan2(dir_or_dest.x, dir_or_dest.z)
				var arc_rad := 1.45 if kind.begins_with("primary") else 2.25
				var tilt := Vector3(0.22, yaw, 0.28 if kind.begins_with("primary") else -0.32)
				_spawn_crescent_slash_arc(pos, Color(1.0, 0.94, 0.76), wcol, Color(0.98, 0.48, 0.24), arc_rad, 0.62, tilt, 0.30, is_mythic)
				_vfx_spawn_petal_motes(pos, Color(1.0, 0.82, 0.34) if is_mythic else wcol, 5 if is_mythic else 3, 1.4, 0.95, 0.38)
		"mage":
			if kind == "move" or kind == "soar_trail":
				# Arcane Soar: Swirling sky-blue & cream wind-stream spirals + spirit feathers + cloud lift puffs
				var is_trail := (kind == "soar_trail")
				var sky_col := Color(0.46, 0.84, 0.98)
				var cream_col := Color(0.98, 0.96, 0.88)
				_spawn_wind_spiral_vfx(pos, cream_col, sky_col, Color(0.72, 0.88, 1.0), 0.95 if is_trail else 1.45, 1.3 if is_trail else 2.4, 0.34 if is_trail else 0.52)
				_vfx_spawn_puff_cloud(
					pos - Vector3(0.0, 0.25, 0.0),
					0.30 if is_trail else 0.45,
					cream_col,
					Color(1.0, 0.99, 0.95),
					Color(0.54, 0.72, 0.88),
					pos + Vector3(0.0, 0.25, 0.0),
					1.85,
					0.36,
					0.68
				)
				_vfx_spawn_petal_motes(pos, sky_col, 3 if is_trail else 8, 1.35, 1.45, 0.46)
			elif kind.begins_with("primary"):
				# Primary Arcane Spark: cozy amber/sky gouache wisp
				_vfx_spawn_petal_motes(pos, Color(0.54, 0.92, 0.88) if kind == "primary" else Color(1.0, 0.86, 0.46), 3, 0.65, 0.55, 0.28)
			else:
				# Fireball Cast: Calcifer warm amber/tangerine twin rune seal + watercolor heat-smoke puff
				var yaw := atan2(dir_or_dest.x, dir_or_dest.z)
				_spawn_painterly_rune_disc(pos, Color(1.0, 0.64, 0.22), Color(1.0, 0.42, 0.16, 0.34), Vector3(PI * 0.5, yaw, 0.0), 1.65, 0.38, 8.0)
				_vfx_spawn_puff_cloud(pos, 0.36, Color(1.0, 0.60, 0.22), Color(1.0, 0.96, 0.76), Color(0.58, 0.24, 0.20), pos + dir_or_dest * 0.8, 1.75, 0.30, 0.82)
		"assassin":
			var acol := Color(0.58, 0.46, 0.86)
			var ink_sh := Color(0.20, 0.16, 0.34)
			if kind == "move":
				# Shadow Blink: Swirling dusk-lavender & indigo petal/ink-mist vortex at origin & destination!
				for vortex_pos in [pos, dir_or_dest]:
					_spawn_wind_spiral_vfx(vortex_pos - Vector3(0.0, 0.8, 0.0), Color(0.88, 0.82, 0.98), acol, Color(0.32, 0.36, 0.68), 1.15, 2.35, 0.44)
					_vfx_spawn_puff_cloud(
						vortex_pos,
						0.52,
						acol,
						Color(0.90, 0.86, 1.0),
						ink_sh,
						vortex_pos + Vector3(0.0, 0.55, 0.0),
						2.05,
						0.40,
						0.80
					)
					_vfx_spawn_petal_motes(vortex_pos, Color(0.76, 0.64, 0.96), 7, 1.65, 1.65, 0.48)
				_spawn_painterly_rune_disc(dir_or_dest - Vector3(0.0, 0.85, 0.0), acol, Color(0.30, 0.24, 0.52, 0.36), Vector3.ZERO, 3.2, 0.42, 10.0)
			elif kind.begins_with("primary"):
				# Sniper muzzle: delicate ink-violet puff & star-spark blossom
				_vfx_spawn_puff_cloud(pos, 0.20, Color(0.36, 0.54, 0.78), Color(0.88, 0.94, 1.0), ink_sh, pos + dir_or_dest * 0.45, 1.6, 0.20, 0.72)
				_vfx_spawn_petal_motes(pos, Color(0.74, 0.68, 0.98), 4 if kind == "primary_mythic" else 2, 0.75, 0.45, 0.26)
			else:
				# Concussion Bomb cast: billowing lavender-smoke dome + ink shockwave rune
				var yaw := atan2(dir_or_dest.x, dir_or_dest.z)
				_spawn_painterly_rune_disc(pos, acol, Color(0.28, 0.22, 0.48, 0.34), Vector3(PI * 0.5, yaw, 0.0), 1.85, 0.34, 8.0)
				_vfx_spawn_puff_cloud(pos, 0.38, acol, Color(0.92, 0.88, 1.0), ink_sh, pos + Vector3(0.0, 0.35, 0.0), 1.9, 0.32, 0.82)
		"hunter":
			var hcol := Color(0.34, 0.86, 0.56)
			if kind == "move":
				# Wind Dash / Dodge Roll: Crisp swirling clover-mint breeze ribbons + puffy dandelion-cloud dust trail
				var yaw := atan2(dir_or_dest.x, dir_or_dest.z)
				_spawn_wind_spiral_vfx(pos + Vector3(0.0, 0.35, 0.0), Color(0.92, 0.98, 0.86), hcol, Color(0.98, 0.86, 0.38), 1.25, 1.45, 0.42)
				_spawn_crescent_slash_arc(pos + Vector3(0.0, 0.75, 0.0) + dir_or_dest * 0.8, Color(0.94, 1.0, 0.88), hcol, Color(0.96, 0.88, 0.44), 1.4, 0.48, Vector3(PI * 0.45, yaw, 0.0), 0.36, false)
				for di in range(3):
					var d_pos := pos + dir_or_dest * (float(di) * 0.85) + Vector3(randf_range(-0.25, 0.25), 0.22, randf_range(-0.25, 0.25))
					_vfx_spawn_puff_cloud(d_pos, 0.26, Color(0.94, 0.96, 0.90), Color(1.0, 1.0, 0.96), Color(0.62, 0.72, 0.64), d_pos + Vector3(0.0, 0.45, 0.0), 1.9, 0.38, 0.70)
				_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.6, 0.0), hcol, 6, 1.5, 1.1, 0.44)
			elif kind.begins_with("primary"):
				_vfx_spawn_petal_motes(pos, Color(0.52, 0.92, 0.64), 3, 0.65, 0.45, 0.26)
			else:
				# Blast Arrow: Meadow-emerald wind-petal bloom & jade-gold wind arc
				var yaw := atan2(dir_or_dest.x, dir_or_dest.z)
				_spawn_painterly_rune_disc(pos, hcol, Color(0.98, 0.84, 0.36, 0.30), Vector3(PI * 0.5, yaw, 0.0), 1.75, 0.34, 8.0)
				_vfx_spawn_petal_motes(pos, Color(0.46, 0.92, 0.58), 7, 1.45, 0.95, 0.40)
		"rune":
			match kind:
				"shield_ward":
					_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.0, 0.0), Color(0.62, 0.92, 1.0), 10, 1.65, 1.35, 0.58)
				"frost_nova":
					_spawn_painterly_rune_disc(pos + Vector3(0.0, 0.14, 0.0), Color(0.62, 0.92, 1.0), Color(0.46, 0.78, 0.96, 0.42), Vector3.ZERO, 8.5, 0.62, 12.0)
					for fi in range(8):
						var ang := (TAU * float(fi)) / 8.0
						var dir_v := Vector3(cos(ang), 0.0, sin(ang))
						_vfx_spawn_puff_cloud(pos + dir_v * 1.2 + Vector3(0.0, 0.45, 0.0), 0.52, Color(0.82, 0.95, 1.0), Color(1.0, 1.0, 1.0), Color(0.42, 0.66, 0.86), pos + dir_v * 6.8 + Vector3(0.0, 0.75, 0.0), 2.2, 0.54, 0.76)
					_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.8, 0.0), Color(0.84, 0.96, 1.0), 14, 5.5, 1.8, 0.65)
				"phoenix_feather":
					_spawn_wind_spiral_vfx(pos + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.94, 0.78), Color(1.0, 0.62, 0.42), Color(0.98, 0.42, 0.46), 1.45, 2.8, 0.58)
					_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.8, 0.0), Color(1.0, 0.72, 0.46), 12, 2.2, 2.4, 0.68)
				"spirit_lantern_ward":
					_spawn_painterly_rune_disc(pos + Vector3(0.0, 0.16, 0.0), Color(0.46, 0.96, 0.72), Color(0.96, 0.90, 0.42, 0.36), Vector3.ZERO, SPIRIT_LANTERN_WARD_RADIUS, 0.78, 10.0)
					_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.9, 0.0), Color(0.62, 1.0, 0.78), 16, 4.8, 2.2, 0.85)
				"gale_wind_surge":
					_spawn_gale_updraft_rings_vfx(pos)
					_spawn_wind_spiral_vfx(pos + Vector3(0.0, 0.25, 0.0), Color(0.94, 1.0, 0.96), Color(0.54, 0.90, 1.0), Color(0.46, 0.96, 0.72), 2.1, 4.4, 0.72)
					_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.0, 0.0), Color(0.56, 0.96, 1.0), 16, 4.2, 4.4, 0.80)
		"boss":
			if kind == "crystal_quake":
				# Ancient Laputa mossy-gold & sky-rune ground mandala + floating stone/moss puffs
				_spawn_painterly_rune_disc(pos, Color(0.86, 0.88, 0.38), Color(0.28, 0.82, 0.72, 0.44), Vector3.ZERO, 8.6, 0.72, 12.0)
				for qi in range(10):
					var ang := (TAU * float(qi)) / 10.0 + randf_range(-0.15, 0.15)
					var dir_v := Vector3(cos(ang), 0.0, sin(ang))
					_vfx_spawn_puff_cloud(
						pos + dir_v * 1.8 + Vector3(0.0, 0.35, 0.0),
						0.58,
						Color(0.58, 0.74, 0.48),
						Color(0.88, 0.94, 0.68),
						Color(0.32, 0.36, 0.34),
						pos + dir_v * 7.6 + Vector3(0.0, 1.25, 0.0),
						2.1,
						0.62,
						0.80
					)
				_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.6, 0.0), Color(0.46, 0.94, 0.82), 14, 6.2, 2.2, 0.72)
			else:
				var yaw := atan2(dir_or_dest.x, dir_or_dest.z)
				_spawn_painterly_rune_disc(pos, Color(0.36, 0.92, 0.80), Color(0.76, 0.86, 0.38, 0.32), Vector3(PI * 0.5, yaw, 0.0), 1.8, 0.38, 8.0)


func _spawn_painterly_rune_disc(pos: Vector3, rune_col: Color, wash_col: Color, rot_euler: Vector3, target_rad: float, duration: float, petals: float = 8.0) -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(2.0, 2.0)
	var mat := _vfx_make_rune_mat(rune_col, wash_col, rune_col.lerp(Color(1.0, 0.97, 0.84), 0.6), petals, 1.15, 0.40, 0, 1.55)
	pm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	mi.position = pos
	mi.rotation = rot_euler
	mi.scale = Vector3(0.28, 1.0, 0.28)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(target_rad, 1.0, target_rad), duration).set_ease(Tween.EASE_OUT)
	if absf(rot_euler.x) < 0.1:
		tw.tween_property(mi, "rotation:y", rot_euler.y + 0.9, duration)
	else:
		tw.tween_property(mi, "rotation:z", rot_euler.z + 0.9, duration)
	if mat is ShaderMaterial:
		tw.tween_property(mat, "shader_parameter/alpha_fade", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)


func _spawn_crescent_slash_arc(pos: Vector3, core: Color, edge: Color, accent: Color, radius: float, width: float, rot_euler: Vector3, duration: float, is_mythic: bool) -> void:
	var mesh := _vfx_build_arc_mesh(radius, width, PI * 1.15)
	var mat := _vfx_make_ribbon_mat(core, edge, accent, 4.8, 0.35, is_mythic)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = pos
	mi.rotation = Vector3(rot_euler.x, rot_euler.y - 0.65, rot_euler.z)
	mi.scale = Vector3.ONE * 0.72
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3.ONE * 1.24, duration).set_ease(Tween.EASE_OUT)
	tw.tween_property(mi, "rotation:y", rot_euler.y + 0.75, duration)
	if mat is ShaderMaterial:
		tw.tween_property(mat, "shader_parameter/alpha_fade", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)


func _spawn_wind_spiral_vfx(pos: Vector3, core: Color, edge: Color, accent: Color, radius: float, height: float, duration: float) -> void:
	var mesh := _vfx_build_spiral_mesh(radius, height, 1.65, 0.36)
	var mat := _vfx_make_ribbon_mat(core, edge, accent, 4.2, 0.30, false)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	mi.position = pos
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "rotation:y", TAU * 0.85, duration)
	tw.tween_property(mi, "scale", Vector3(1.32, 1.18, 1.32), duration).set_ease(Tween.EASE_OUT)
	if mat is ShaderMaterial:
		tw.tween_property(mat, "shader_parameter/alpha_fade", 0.0, duration)
	tw.chain().tween_callback(mi.queue_free)


func show_damage_number_all(pos: Vector3, amount: int, col: Color, is_crit: bool = false) -> void:
	_spawn_damage_number_local(pos, amount, col, is_crit)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_damage_number.rpc(pos, amount, col, is_crit)


func show_heal_number_all(pos: Vector3, amount: int, is_hp: bool) -> void:
	_spawn_heal_number_local(pos, amount, is_hp)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_heal_number.rpc(pos, amount, is_hp)


func _spawn_heal_number_local(pos: Vector3, amount: int, is_hp: bool) -> void:
	if DisplayServer.get_name() == "headless" or not is_instance_valid(vfx_pool):
		return
	var p := pos + Vector3(randf_range(-0.25, 0.25), 0.2, randf_range(-0.25, 0.25))
	var col := Color(0.28, 1.0, 0.50) if is_hp else Color(0.30, 0.88, 1.0)
	vfx_pool.spawn_floating_label(p, "+%d %s" % [amount, "HP" if is_hp else "ARMOR"], col, Color(0.04, 0.05, 0.08), 44, 10, 1.45, 0.85, false)


func _spawn_damage_number_local(pos: Vector3, amount: int, col: Color, is_crit: bool = false) -> void:
	if DisplayServer.get_name() == "headless" or not is_instance_valid(vfx_pool):
		return
	var dmg_sc: float = clampf(float(GameConfig.get("damage_number_scale")) if ("damage_number_scale" in GameConfig) else 1.0, 0.75, 1.40)
	var p := pos + Vector3(randf_range(-0.35, 0.35), 0.45 if is_crit else 0.3, randf_range(-0.35, 0.35))
	var txt := ("CRIT! %d" % amount) if is_crit else str(amount)
	var fsz := int(round((66.0 if is_crit else 48.0) * dmg_sc))
	var osz := int(round((14.0 if is_crit else 10.0) * dmg_sc))
	var lcol := Color(1.0, 0.86, 0.16) if is_crit else col
	var ocol := Color(0.18, 0.06, 0.02) if is_crit else Color(0.04, 0.05, 0.08)
	vfx_pool.spawn_floating_label(p, txt, lcol, ocol, fsz, osz, 1.75 if is_crit else 1.35, 0.92 if is_crit else 0.72, is_crit)


func _push_feed_all(msg: String) -> void:
	if hud != null:
		hud.push_kill_feed(msg)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_kill_feed.rpc(msg)


# --- PAUSE / MENU FLOW ---

func _toggle_full_map() -> void:
	if match_ended or hud == null or local_player == null:
		return
	if forge_ui != null and forge_ui.visible:
		return
	if hud.is_pause_open():
		return
	var show_map: bool = not hud.is_map_open()
	hud.set_map_open(show_map)
	local_player.set_ui_blocked(show_map)


func _toggle_pause_menu() -> void:
	if match_ended or hud == null or local_player == null:
		return
	if forge_ui != null and forge_ui.visible:
		forge_ui.close_forge()
		return
	if hud.has_method("is_map_open") and hud.is_map_open():
		hud.set_map_open(false)
		local_player.set_ui_blocked(false)
		return
	var show_pause: bool = not hud.is_pause_open()
	hud.set_pause_open(show_pause)
	local_player.set_ui_blocked(show_pause)


func _on_pause_closed() -> void:
	if local_player != null and not match_ended:
		local_player.set_ui_blocked(false)


func _restart_match() -> void:
	_victory_slowmo_timer = 0.0
	Engine.time_scale = 1.0
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			NetworkManager.start_hosted_match(GameConfig.match_mode, GameConfig.bot_count)
			if not NetworkManager.game_starting.is_connected(_on_network_game_starting):
				MatchLoader.transition_to_scene(get_tree(), "res://scenes/game_world.tscn", true)
		else:
			request_lan_rematch_from_client()
	else:
		# Round 88 P0 Fix: Preserve Solo 1v1 Rival Duel mode on Rematch instead of reverting to Solo BR!
		if GameConfig.match_mode == "duel_1v1":
			NetworkManager.start_solo_rival_duel()
		else:
			NetworkManager.start_solo(GameConfig.bot_count)
		MatchLoader.transition_to_scene(get_tree(), "res://scenes/game_world.tscn", true)


var _lan_rematch_req_cds: Dictionary = {}


func request_lan_rematch_from_client() -> void:
	if hud != null and hud.has_method("set_lan_rematch_requested"):
		hud.call("set_lan_rematch_requested", true)
	if NetworkManager.is_networked and multiplayer.multiplayer_peer != null and not multiplayer.is_server():
		if multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED:
			_rpc_request_rematch.rpc_id(1)


@rpc("any_peer", "reliable")
func _rpc_request_rematch() -> void:
	if not NetworkManager.is_networked or multiplayer.multiplayer_peer == null or not multiplayer.is_server():
		return
	var sender: int = multiplayer.get_remote_sender_id()
	if sender <= 1:
		return
	var now_ms: int = Time.get_ticks_msec()
	if now_ms - int(_lan_rematch_req_cds.get(sender, -99999)) < 4000:
		return
	_lan_rematch_req_cds[sender] = now_ms
	var pinfo: Dictionary = NetworkManager.players.get(sender, {}) as Dictionary
	var req_name: String = String(pinfo.get("name", "Player %d" % sender)).strip_edges()
	_rpc_notify_rematch_request.rpc(req_name)


@rpc("authority", "call_local", "reliable")
func _rpc_notify_rematch_request(requester_name: String) -> void:
	if AudioManager != null:
		AudioManager.play_sfx("lan_peer_ready_chime", -3.0)
	if hud != null:
		if hud.has_method("show_lan_rematch_request"):
			hud.call("show_lan_rematch_request", requester_name)
		var is_en_r: bool = (GameConfig.ui_language == "en")
		var msg_r: String = ("🤝 %s requested a Rematch! Press PLAY AGAIN to restart." % requester_name) if is_en_r else ("🤝 %s ขอแก้มือ! กดเล่นใหม่อีกครั้งเพื่อเริ่มรอบใหม่" % requester_name)
		hud.push_kill_feed(msg_r, Color(0.46, 0.98, 0.68))


func tick_ambient_landmarks_authoritative(now_s: float, force_remote_client: bool = false) -> Dictionary:
	# Round 109 (Phase 6 Sprint 2): Server-Authoritative Humans-Only Ambient Sync (0 phantom client stats, 0 bot perf/balance drift!)
	var is_remote_client: bool = force_remote_client or NetworkManager.is_remote_lan_client()
	if is_remote_client or world_builder == null:
		return {"authoritative": false, "humans_checked": 0, "bots_skipped": 0, "synced": 0}
	var humans: Array[Combatant] = []
	var bots_skipped: int = 0
	if is_instance_valid(local_player) and not local_player.is_bot and local_player.life_state != Combatant.LifeState.ELIMINATED:
		humans.append(local_player)
	for c_raw in combatants.values():
		if not (c_raw is Combatant) or not is_instance_valid(c_raw):
			continue
		var c := c_raw as Combatant
		if c.is_bot:
			bots_skipped += 1
			continue
		if c.life_state == Combatant.LifeState.ELIMINATED or humans.has(c):
			continue
		humans.append(c)
	var is_en_a: bool = (GameConfig.ui_language == "en")
	var synced_cnt: int = 0
	for h in humans:
		var prev_hp: float = h.hp
		var prev_arm: float = h.armor
		var prev_sh: int = h.shards
		var prev_oc: float = h.overcharge
		var prev_mcd: float = h.move_ab_cd
		var prev_slow: float = h.frost_slow_timer
		var prev_breeze: float = h._speed_boost_timer
		var target_hud: Node = hud if (h == local_player) else null
		if biome_spirit_service != null:
			biome_spirit_service.check_coastal_and_sanctuary_ambiance(h, world_builder, GameConfig.match_pace, now_s, is_en_a, target_hud)
		if spirit_transit_service != null:
			spirit_transit_service.check_transit_and_cove_ambiance(h, world_builder, GameConfig.match_pace, now_s, is_en_a, target_hud)
		if alpine_moon_service != null:
			alpine_moon_service.check_alpine_and_moon_ambiance(h, world_builder, GameConfig.match_pace, now_s, is_en_a, target_hud)
		if volcanic_oasis_service != null:
			volcanic_oasis_service.check_caldera_and_oasis_ambiance(h, world_builder, GameConfig.match_pace, now_s, is_en_a, target_hud)
		if celestial_sky_service != null:
			celestial_sky_service.check_sky_citadel_and_airship_ambiance(h, world_builder, GameConfig.match_pace, now_s, is_en_a, target_hud)
		var changed: bool = (
			absf(h.hp - prev_hp) > 0.01 or absf(h.armor - prev_arm) > 0.01 or h.shards != prev_sh
			or absf(h.overcharge - prev_oc) > 0.01 or absf(h.move_ab_cd - prev_mcd) > 0.01 or absf(h.frost_slow_timer - prev_slow) > 0.01
			or absf(h._speed_boost_timer - prev_breeze) > 0.01
		)
		if changed:
			synced_cnt += 1
			h.sync_inventory_now()
			if NetworkManager.is_networked and multiplayer.multiplayer_peer != null and multiplayer.is_server() and h != local_player and h.entity_id > 1:
				_rpc_sync_ambient_state.rpc_id(h.entity_id, h.overcharge, h.move_ab_cd, h.frost_slow_timer, h._speed_boost_timer)
	return {"authoritative": true, "humans_checked": humans.size(), "bots_skipped": bots_skipped, "synced": synced_cnt}


@rpc("authority", "reliable")
func _rpc_sync_ambient_state(oc_val: float, mcd_val: float, slow_val: float, breeze_val: float) -> void:
	if not is_instance_valid(local_player):
		return
	local_player.overcharge = clampf(oc_val, 0.0, 100.0)
	local_player.move_ab_cd = maxf(0.0, mcd_val)
	local_player.frost_slow_timer = maxf(0.0, slow_val)
	local_player._speed_boost_timer = maxf(0.0, breeze_val)
	local_player.emit_signal("stats_changed", local_player)


func finalize_explore_session(persist: bool = true) -> Dictionary:
	if GameConfig.match_pace != "explore" or _explore_progression_saved or not is_instance_valid(local_player):
		return last_match_progression
	_explore_progression_saved = true
	var prog_summary := {
		"won": false,
		"kills": local_player.kills,
		"damage": local_player.damage_dealt,
		"class_id": local_player.class_id,
		"mode": "explore",
		"biomes_visited": maxi(1, maxi(local_biomes_visited, visited_biomes.size())),
		"shrines_claimed": local_shrines_claimed,
		"forges_crafted": local_forges_crafted,
		"duo_assists": maxi(local_player.assists, local_duo_assists),
		"starforged_crafted": local_starforged_crafted,
		"elemental_combos": local_elemental_combos,
		"perfect_dodges": local_perfect_dodges,
		"bounties_completed": local_bounties_completed,
		"contracts_completed": completed_contracts_count,
		"contract_xp": local_contract_xp_earned,
		"persist": persist,
		"mvp_badges": []
	}
	var prog_res: Variant = GameConfig.record_match_progression(prog_summary)
	if prog_res is Dictionary:
		last_match_progression = prog_res as Dictionary
	return last_match_progression


func _return_to_main_menu() -> void:
	if GameConfig.match_pace == "explore" and not match_ended:
		finalize_explore_session(true)
	_victory_slowmo_timer = 0.0
	Engine.time_scale = 1.0
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	if NetworkManager.is_networked and (multiplayer.multiplayer_peer == null or multiplayer.is_server()):
		if NetworkManager.return_to_lobby_preserve_room():
			if is_inside_tree() and get_tree().current_scene == self:
				get_tree().change_scene_to_file("res://scenes/main_menu.tscn")
			return
	NetworkManager.leave_game()
	get_tree().change_scene_to_file("res://scenes/main_menu.tscn")


func _on_network_returned_to_lobby() -> void:
	if GameConfig.match_pace == "explore" and not match_ended:
		finalize_explore_session(true)
	_victory_slowmo_timer = 0.0
	Engine.time_scale = 1.0
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	if is_inside_tree() and get_tree().current_scene == self:
		get_tree().change_scene_to_file("res://scenes/main_menu.tscn")


func _on_server_disconnected() -> void:
	GameConfig.pending_disconnect_notice = GameConfig.tr_ui("lan_host_disconnected_notice")
	_return_to_main_menu()


func _on_network_game_starting() -> void:
	_victory_slowmo_timer = 0.0
	Engine.time_scale = 1.0
	if is_inside_tree() and get_tree().current_scene == self:
		MatchLoader.transition_to_scene(get_tree(), "res://scenes/game_world.tscn", true)


func _is_valid_peer_actor(actor_id: int) -> bool:
	if not combatants.has(actor_id) or not is_instance_valid(combatants[actor_id]):
		return false
	if not NetworkManager.is_networked or multiplayer.multiplayer_peer == null:
		return true
	var sender: int = multiplayer.get_remote_sender_id()
	return sender == 0 or sender == 1 or sender == actor_id


func _on_peer_disconnected(peer_id: int) -> void:
	handle_peer_disconnected_authority(peer_id)


func handle_peer_disconnected_authority(peer_id: int) -> bool:
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not combatants.has(peer_id):
		if is_host and GameConfig.match_mode == "duel_1v1":
			_duel().on_peer_disconnected_during_barrier(peer_id)
		return false
	var dc: Combatant = combatants[peer_id] as Combatant
	var dc_team: int = dc.team_id if is_instance_valid(dc) else 1
	var dc_name: String = dc.display_name if is_instance_valid(dc) else ("Player %d" % peer_id)
	var dc_cls: String = dc.class_id if is_instance_valid(dc) else "mage"
	var dc_gear: Dictionary = {}
	if is_instance_valid(dc):
		dc_gear = {
			"weapon_class": dc.get_weapon_class(), "weapon_rarity": dc.weapon_rarity, "ability_rarity": dc.ability_rarity,
			"shards": dc.shards, "hp_potions": dc.hp_potions, "armor_potions": dc.armor_potions,
			"rune_id": dc.rune_id, "active_scroll_id": dc.active_scroll_id, "starforged_weapon": dc.starforged_weapon
		}
	combatants.erase(peer_id)
	if is_instance_valid(dc):
		dc.life_state = Combatant.LifeState.ELIMINATED
		dc.visible = false
		dc.queue_free()
	_push_feed_all(GameConfig.tr_keyed("📡 %s disconnected from the match", "📡 %s หลุดการเชื่อมต่อจากแมตช์") % dc_name)
	# In duo_coop, if a teammate is still alive and server is authoritative, spawn a Duo-Bot replacement!
	if is_host and GameConfig.match_mode == "duo_coop" and not match_ended:
		var mate := get_alive_teammate(dc_team, peer_id)
		if is_instance_valid(mate):
			var rep_id: int = 900 + (peer_id % 90)
			if not combatants.has(rep_id):
				var sp_pos := mate.global_position + Vector3(3.2, 0.0, 2.0)
				sp_pos.y = TerrainMath.get_height(sp_pos.x, sp_pos.z) + 0.6
				var pbot := _spawn_duo_replacement_bot_local(rep_id, peer_id, dc_team, dc_name, dc_cls, sp_pos, dc_gear)
				if NetworkManager.is_networked and multiplayer.is_server():
					_rpc_spawn_duo_replacement_bot.rpc(rep_id, peer_id, dc_team, dc_name, dc_cls, sp_pos, dc_gear)
				_push_feed_all(GameConfig.tr_keyed("🤖 Duo Bot %s stepped in to assist the squad!", "🤖 บอทคู่หู %s เข้ารับช่วงต่อช่วยทีม!") % pbot.display_name)
	if is_host:
		if GameConfig.match_mode == "duel_1v1":
			_duel().on_peer_disconnected_during_barrier(peer_id)
		_check_match_end_authority()
	if hud != null:
		hud.refresh_world_status()
	return true


func _spawn_duo_replacement_bot_local(rep_id: int, peer_id: int, dc_team: int, dc_name: String, dc_cls: String, sp_pos: Vector3, dc_gear: Dictionary = {}) -> BotController:
	if combatants.has(rep_id) and is_instance_valid(combatants[rep_id]):
		return combatants[rep_id] as BotController
	var pbot := BotController.new()
	pbot.name = "DuoReplacement_%d" % peer_id
	pbot.entity_id = rep_id
	pbot.display_name = "🤖 คู่หูแทน (%s)" % dc_name
	pbot.class_id = dc_cls if GameConfig.CLASSES.has(dc_cls) else "mage"
	pbot.gender = "female"
	pbot.outfit_id = "royal_heroine"
	pbot.skin_id = "sakura_empress" if GameConfig.SKINS.has("sakura_empress") else "royal_cobalt"
	pbot.team_id = dc_team
	pbot.is_bot = true
	pbot.world_ref = self
	pbot.position = sp_pos
	add_child(pbot)
	if not dc_gear.is_empty():
		pbot.set_weapon_class(String(dc_gear.get("weapon_class", "")))
		pbot.weapon_rarity = int(dc_gear.get("weapon_rarity", pbot.weapon_rarity))
		pbot.ability_rarity = int(dc_gear.get("ability_rarity", pbot.ability_rarity))
		pbot.shards = int(dc_gear.get("shards", pbot.shards))
		pbot.hp_potions = int(dc_gear.get("hp_potions", pbot.hp_potions))
		pbot.armor_potions = int(dc_gear.get("armor_potions", pbot.armor_potions))
		pbot.rune_id = String(dc_gear.get("rune_id", pbot.rune_id))
		pbot.active_scroll_id = String(dc_gear.get("active_scroll_id", pbot.active_scroll_id))
		pbot.starforged_weapon = bool(dc_gear.get("starforged_weapon", false))
		pbot.sync_inventory_now()
		pbot._sync_r60_buffs_to_clients()
	combatants[rep_id] = pbot
	_connect_combatant_signals(pbot)
	if pbot.has_method("refresh_overhead_team_color"):
		pbot.call("refresh_overhead_team_color")
	AudioManager.play_sfx_3d("duo_squad_regroup_horn", sp_pos + Vector3(0.0, 1.2, 0.0), -2.5)
	return pbot


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_duo_replacement_bot(rep_id: int, peer_id: int, dc_team: int, dc_name: String, dc_cls: String, sp_pos: Vector3, dc_gear: Dictionary = {}) -> void:
	_spawn_duo_replacement_bot_local(rep_id, peer_id, dc_team, dc_name, dc_cls, sp_pos, dc_gear)
	if hud != null:
		hud.refresh_world_status()


func spawn_dynamic_phase3_boss_local(variant: String, spawn_pos: Vector3) -> WorldBoss:
	if is_instance_valid(dynamic_phase3_boss):
		dynamic_phase3_boss.queue_free()
		dynamic_phase3_boss = null
	var boss := WorldBoss.new()
	boss.name = "Phase3DynamicWorldBoss"
	boss.boss_variant = variant
	boss.entity_id = WorldBoss.DYNAMIC_PHASE3_ENTITY_ID
	boss.world_ref = self
	boss.position = spawn_pos + Vector3(0.0, 0.35, 0.0)
	add_child(boss)
	boss.home_pos = boss.global_position
	dynamic_phase3_boss = boss
	if events_director != null and "dynamic_mid_circle_boss" in events_director:
		events_director.dynamic_mid_circle_boss = boss
	if hud != null:
		hud.refresh_world_status()
	return boss


func broadcast_dynamic_phase3_boss_rpc(variant: String, spawn_pos: Vector3) -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_dynamic_phase3_boss.rpc(variant, spawn_pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_dynamic_phase3_boss(variant: String, spawn_pos: Vector3) -> void:
	spawn_dynamic_phase3_boss_local(variant, spawn_pos)


# --- NETWORK RPCs ---

@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_projectile(owner_id: int, owner_team: int, origin: Vector3, vel: Vector3, grav: float, dmg: float, splash: float, kb: float, ptype: String, is_power_shot: bool = false) -> void:
	_spawn_projectile_local(owner_id, owner_team, origin, vel, grav, dmg, splash, kb, ptype, is_power_shot)


@rpc("authority", "call_remote", "unreliable")
func _rpc_spawn_vfx(pos: Vector3, col: Color, scale_size: float) -> void:
	spawn_vfx_burst(pos, col, scale_size)


@rpc("authority", "call_remote", "unreliable")
func _rpc_spawn_aoe_ring(pos: Vector3, col: Color, radius: float) -> void:
	spawn_aoe_ring(pos, col, radius)


@rpc("authority", "call_remote", "unreliable")
func _rpc_damage_number(pos: Vector3, amount: int, col: Color, is_crit: bool = false) -> void:
	_spawn_damage_number_local(pos, amount, col, is_crit)


@rpc("authority", "call_remote", "unreliable")
func _rpc_heal_number(pos: Vector3, amount: int, is_hp: bool) -> void:
	_spawn_heal_number_local(pos, amount, is_hp)


@rpc("authority", "call_local", "unreliable")
func _rpc_play_sfx_pos(sfx_name: String, pos: Vector3) -> void:
	AudioManager.play_sfx_3d(sfx_name, pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_hit_feedback(is_chicken: bool, is_crit: bool = false, is_headshot: bool = false) -> void:
	_notify_local_hit(is_chicken, is_crit, is_headshot)


@rpc("authority", "call_remote", "unreliable")
func _rpc_damage_taken_feedback(source_pos: Vector3, amount: float, is_storm: bool, hit_kind: String = "hp") -> void:
	_notify_local_damage_taken(source_pos, amount, is_storm, hit_kind)


@rpc("any_peer", "reliable")
func _rpc_request_ping(sender_id: int, sender_team: int, pos: Vector3, sender_name: String, ping_type: String = "move", custom_label: String = "") -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(sender_id):
		var sender_c: Combatant = combatants.get(sender_id) as Combatant
		var auth_team: int = sender_c.team_id if is_instance_valid(sender_c) else sender_team
		_spawn_ping_authority(sender_id, auth_team, pos, sender_name, ping_type, custom_label)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_ping(sender_team: int, pos: Vector3, sender_name: String, ping_type: String = "move", custom_label: String = "") -> void:
	_spawn_ping_local(sender_team, pos, sender_name, ping_type, custom_label)


@rpc("any_peer", "reliable")
func _rpc_request_clear_team_pings(target_team_id: int) -> void:
	if not multiplayer.is_server():
		return
	var sid: int = multiplayer.get_remote_sender_id()
	if sid > 1:
		if not _is_valid_peer_actor(sid) or (combatants[sid] as Combatant).team_id != target_team_id:
			return
	clear_team_pings(target_team_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_clear_team_pings(target_team_id: int) -> void:
	_clear_team_pings_local(target_team_id)


@rpc("any_peer", "reliable")
func _rpc_request_spectator_cheer(sender_id: int, target_id: int) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(sender_id):
		request_spectator_cheer(sender_id, target_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_spectator_cheer_fx(sender_id: int, target_id: int) -> void:
	_play_spectator_cheer_fx_local(sender_id, target_id)


@rpc("any_peer", "reliable")
func _rpc_request_open_chest(actor_id: int, chest_id: int) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		_open_chest_authority(actor_id, chest_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_chest_opened(chest_id: int) -> void:
	if chest_id >= 0 and chest_id < world_builder.chests.size():
		var ch: LootChest = world_builder.chests[chest_id]
		ch.mark_opened()
		AudioManager.play_sfx_3d("relic_unlock" if ch.is_secret_relic else "chest_open", ch.global_position)


@rpc("authority", "call_remote", "reliable")
func _rpc_start_relic_unlock(chest_id: int, actor_name: String) -> void:
	_start_relic_unlock_local(chest_id, actor_name)


@rpc("any_peer", "reliable")
func _rpc_request_regional_shrine_channel(actor_id: int, shrine_id: String) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		start_regional_shrine_channel_authority(actor_id, shrine_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_shrine_channel_state(actor_id: int, time_left: float, total_time: float, label: String) -> void:
	_apply_shrine_channel_state_local(actor_id, time_left, total_time, label)


@rpc("authority", "call_local", "reliable")
func _rpc_shrine_claimed(shrine_id: String, claimer_id: int, duo_linked_id: int, shrine_pos: Vector3) -> void:
	_apply_regional_shrine_claimed_local(shrine_id, claimer_id, duo_linked_id, shrine_pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_royal_contract(c_idx: int, c_prog: float, c_done: int, just_completed: bool, rw_shards: int, rw_armor: int, contract_thai: String) -> void:
	_apply_local_contract_sync(c_idx, c_prog, c_done, just_completed, rw_shards, rw_armor, contract_thai)


@rpc("authority", "call_remote", "reliable")
func _rpc_client_contract_progress(kind: String, delta_val: float) -> void:
	_cfs().apply_client_contract_progress_local(kind, delta_val, true)


func apply_client_contract_progress_local(kind: String, delta_val: float = 1.0) -> void:
	_cfs().apply_client_contract_progress_local(kind, delta_val, true)


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_catbus_ride(actor_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_ride_catbus_express(actor, true, true)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_supply_drop(chest_id: int, ground_pos: Vector3) -> void:
	_spawn_supply_drop_local(chest_id, ground_pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_pickup(pid: int, pos: Vector3, kind: String, class_id: String, rarity: int, amount: int) -> void:
	_spawn_pickup_local(pid, pos, kind, class_id, rarity, amount)


@rpc("any_peer", "reliable")
func _rpc_request_pickup(actor_id: int, pid: int, disenchant: bool) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		_handle_pickup_authority(actor_id, pid, disenchant)


@rpc("authority", "call_remote", "reliable")
func _rpc_remove_pickup(pid: int) -> void:
	_remove_pickup_local(pid)


@rpc("any_peer", "reliable")
func _rpc_request_forge_craft(forge_id: String, actor_id: int, craft_type: String) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		_start_forge_craft_authority(forge_id, actor_id, craft_type)


@rpc("any_peer", "reliable")
func _rpc_request_forge_stoke(actor_id: int, forge_id: String) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		var actor: Combatant = combatants.get(actor_id) as Combatant
		var forge: ForgeStation = _find_forge_by_id(forge_id)
		if is_instance_valid(actor) and is_instance_valid(forge):
			request_forge_stoke(actor, forge)


@rpc("authority", "call_remote", "reliable")
func _rpc_forge_stoke_fx(forge_id: String, actor_id: int, synced_elapsed: float) -> void:
	var forge: ForgeStation = _find_forge_by_id(forge_id)
	if not is_instance_valid(forge):
		return
	forge.bellows_stoked_this_craft = true
	forge.craft_elapsed = synced_elapsed
	forge.play_bellows_stoke_fx()
	spawn_aoe_ring(forge.global_position + Vector3(0.0, 1.15, 0.0), Color(1.0, 0.72, 0.24), 3.4)
	if local_player != null and actor_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
		var rem_s: float = maxf(0.0, forge.craft_duration - forge.craft_elapsed)
		hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Bellows Stoked! (-2.0s • %.1fs left)", "🔥 เร่งไฟเตาหลอมสำเร็จ! (-2.0 วิ • เหลือ %.1f วิ)") % rem_s, Color(1.0, 0.82, 0.30))


@rpc("authority", "call_remote", "reliable")
func _rpc_forge_started(forge_id: String, craft_type: String, actor_id: int, actor_team: int) -> void:
	var crafter: Node = combatants.get(actor_id) as Node
	var f: ForgeStation = _find_forge_by_id(forge_id)
	if is_instance_valid(f):
		f.begin_craft(craft_type, actor_id, actor_team, crafter)
		if craft_type == "resurrect":
			duo_forge_revives_started += 1
			if is_instance_valid(local_player) and local_player.life_state == Combatant.LifeState.ELIMINATED and local_player.team_id == actor_team:
				AudioManager.play_sfx("duo_revive_in_progress", -2.0)
				if hud != null and hud.has_method("push_combat_popup"):
					hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Your partner is reviving you at %s!", "🔥 คู่หูกำลังชุบชีวิตคุณที่ %s!") % f.forge_name, Color(1.0, 0.84, 0.32))


@rpc("authority", "call_remote", "reliable")
func _rpc_forge_finished(forge_id: String) -> void:
	var f: ForgeStation = _find_forge_by_id(forge_id)
	if is_instance_valid(f):
		if local_player != null and f.active_owner_id == local_player.entity_id:
			local_forges_crafted += 1
		f.finish_craft_visuals()


@rpc("authority", "call_remote", "reliable")
func _rpc_kill_feed(msg: String) -> void:
	if hud != null:
		hud.push_kill_feed(msg)


@rpc("authority", "call_remote", "reliable")
func _rpc_notify_onboarding_event(step_id: String) -> void:
	if hud != null and hud.has_method("notify_onboarding_event"):
		hud.call("notify_onboarding_event", step_id)


func notify_actor_onboarding(actor: Combatant, step_id: String) -> void:
	ContractAndForgeService.notify_actor_onboarding(self, actor, step_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_match_over(winning_team: int, winner_name: String, round_hist: Array = []) -> void:
	_show_match_over_local(winning_team, winner_name, round_hist)


@rpc("authority", "call_remote", "reliable")
func _rpc_kill_streak(kills_count: int, killer_name: String) -> void:
	_notify_local_kill_streak(kills_count, killer_name)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_resurrect_beam(pos: Vector3) -> void:
	spawn_resurrect_beam(pos)


@rpc("authority", "call_remote", "unreliable")
func _rpc_spawn_class_ability_vfx(class_id: String, kind: String, pos: Vector3, dir_or_dest: Vector3) -> void:
	spawn_class_ability_vfx(class_id, kind, pos, dir_or_dest)


@rpc("any_peer", "reliable")
func _rpc_request_duo_synergy(actor_id: int) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		var actor_node: Variant = combatants.get(actor_id)
		if actor_node is Combatant and is_instance_valid(actor_node):
			_execute_duo_synergy_authority(actor_node as Combatant)


@rpc("authority", "call_remote", "reliable")
func _rpc_trigger_duo_synergy(actor_id: int, partner_id: int, pair_type: String, pair_label: String) -> void:
	_play_duo_synergy_trigger_local(actor_id, partner_id, pair_type, pair_label)


@rpc("any_peer", "reliable")
func _rpc_request_share_supplies(actor_id: int) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		_share_supplies_authority(actor_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_duel_round_update(next_round: int, scores_dict: Dictionary, sub_msg: String, round_hist: Array = []) -> void:
	_duel().notify_duel_round_local(next_round, scores_dict, sub_msg, round_hist)
	var s1 := int(scores_dict.get(1, 0))
	var s2 := int(scores_dict.get(2, 0))
	if s1 >= duel_wins_to_claim - 1 or s2 >= duel_wins_to_claim - 1:
		AudioManager.play_sfx("duel_match_point_horn", -2.0)


@rpc("authority", "call_remote", "unreliable")
func _rpc_jump_pad_fx(pos: Vector3) -> void:
	_play_jump_pad_fx(pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_shrine_fx(shrine_id: int, pos: Vector3) -> void:
	_play_shrine_fx(shrine_id, pos)


@rpc("authority", "call_remote", "unreliable")
func _rpc_shield_break(pos: Vector3, attacker_id: int) -> void:
	_play_shield_break_local(pos, attacker_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_duel_overdrive() -> void:
	_activate_duel_overdrive_local()


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_duel_crystal(active: bool, claimer_id: int) -> void:
	if active:
		if not is_instance_valid(duel_crystal_node):
			spawn_duel_crystal()
	else:
		_duel_crystal_active = false
		if is_instance_valid(duel_crystal_node):
			var cpos := duel_crystal_node.global_position
			duel_crystal_node.queue_free()
			duel_crystal_node = null
			if claimer_id > 0:
				AudioManager.play_sfx_3d("duel_crystal_claim", cpos, -1.5)


@rpc("authority", "call_remote", "reliable")
func _rpc_duel_countdown(seconds: float, round_num: int, rarity_idx: int) -> void:
	duel_round = round_num
	duel_round_loadout_label = String(GameConfig.RARITY_TIERS[clampi(rarity_idx, 0, GameConfig.RARITY_TIERS.size() - 1)]["name"])
	duel_countdown_timer = maxf(0.0, seconds)
	_duel_countdown_last_sec = int(ceilf(duel_countdown_timer))
	var is_mp_cd := (int(duel_scores.get(1, 0)) >= duel_wins_to_claim - 1) or (int(duel_scores.get(2, 0)) >= duel_wins_to_claim - 1)
	AudioManager.play_sfx("duel_match_point_drum" if is_mp_cd else "duel_round_countdown_beep", -2.0 if is_mp_cd else -2.5)
	if hud != null and hud.has_method("show_duel_banner"):
		hud.call("show_duel_banner", "⚔️ 1v1 DUEL — ROUND %d (%s)" % [duel_round, duel_round_loadout_label], GameConfig.tr_keyed("Countdown %.0fs • Swap class/rune before round start!", "นับถอยหลัง %.0f วิ • สลับคลาส/รูนได้ก่อนเริ่มยก!") % ceilf(seconds))


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_duel_swap(actor_id: int, new_class_id: String, new_rune_id: String) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id) or not is_duel_countdown_locked():
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		_apply_duel_between_round_swap_authority(actor, new_class_id, new_rune_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_duel_swap(actor_id: int, new_class_id: String, new_rune_id: String) -> void:
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if not is_instance_valid(actor):
		return
	if not new_class_id.is_empty() and GameConfig.CLASSES.has(new_class_id) and actor.class_id != new_class_id:
		actor.switch_class_live(new_class_id)
	if not new_rune_id.is_empty() and GameConfig.RUNES.has(new_rune_id):
		actor.rune_id = new_rune_id
	if hud != null:
		hud.refresh_world_status()


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_duo_potion_toss(thrower_id: int, receiver_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(thrower_id):
		return
	var t: Combatant = combatants.get(thrower_id) as Combatant
	var r: Combatant = combatants.get(receiver_id) as Combatant
	if is_instance_valid(t) and is_instance_valid(r):
		try_toss_duo_potion(t, r)


@rpc("authority", "call_remote", "reliable")
func _rpc_duo_potion_toss_fx(thrower_id: int, receiver_id: int) -> void:
	var t: Combatant = combatants.get(thrower_id) as Combatant
	var r: Combatant = combatants.get(receiver_id) as Combatant
	if is_instance_valid(t) and is_instance_valid(r):
		_duo_potion_toss_cds[t.team_id] = 24.0
		if local_player != null and t.team_id == local_player.team_id:
			_duo_potion_toss_cd = 24.0
		_spawn_potion_toss_arc(t.global_position + Vector3(0.0, 1.35, 0.0), r.global_position + Vector3(0.0, 1.15, 0.0))
		AudioManager.play_sfx_3d("duo_potion_toss", t.global_position, -2.0)
		if r == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🧪 %s tossed you a Lifesaver Potion! (+260 HP / +160 Armor)", "🧪 %s โยนขวดยาช่วยชีวิตให้! (+260 HP / +160 เกราะ)") % t.display_name, Color(0.40, 0.98, 0.64))


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_duo_harmony(actor_id: int, ally_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var a: Combatant = combatants.get(actor_id) as Combatant
	var b: Combatant = combatants.get(ally_id) as Combatant
	if is_instance_valid(a) and is_instance_valid(b):
		trigger_duo_harmony_combo(a, b)


@rpc("authority", "call_remote", "reliable")
func _rpc_duo_harmony_fx(actor_id: int, ally_id: int) -> void:
	_duo_harmony_cd = 45.0
	var a: Combatant = combatants.get(actor_id) as Combatant
	var b: Combatant = combatants.get(ally_id) as Combatant
	for c in [a, b]:
		if is_instance_valid(c):
			spawn_aoe_ring(c.global_position + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.64, 0.80), 3.6)
			_vfx_spawn_petal_motes(c.global_position + Vector3(0.0, 1.6, 0.0), Color(1.0, 0.82, 0.44), 10, 2.2, 1.6, 1.0)
	if is_instance_valid(a):
		AudioManager.play_sfx_3d("duo_harmony_chime", a.global_position, -2.0)
	if local_player != null and (a == local_player or b == local_player) and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🤝 DUO HARMONY COMBO! (+100 Armor & 10s Haste for both!)", "🤝 DUO HARMONY COMBO! (+100 เกราะ & วิ่งไว 10 วิ ทั้งคู่!)"), Color(1.0, 0.72, 0.84))


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_kill_leader(new_leader_id: int, leader_kills: int) -> void:
	_apply_kill_leader_local(new_leader_id, leader_kills)


@rpc("authority", "call_remote", "reliable")
func _rpc_bounty_claimed(killer_id: int, killer_name: String, victim_name: String, pos: Vector3) -> void:
	_play_bounty_claimed_local(killer_id, killer_name, victim_name, pos)


@rpc("authority", "call_remote", "unreliable")
func _rpc_wind_gate_fx(pos: Vector3, target_id: int) -> void:
	_play_wind_gate_fx(pos, target_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_teleporter_fx(depart_pos: Vector3, arrive_pos: Vector3, target_id: int, dest_label: String) -> void:
	_play_teleporter_fx(depart_pos, arrive_pos, target_id, dest_label)


@rpc("authority", "call_remote", "reliable")
func _rpc_mana_barrel_fx(barrel_idx: int, blast_pos: Vector3) -> void:
	if world_builder != null and barrel_idx >= 0 and barrel_idx < world_builder.mana_barrels.size():
		var mb := world_builder.mana_barrels[barrel_idx] as ManaBarrel
		if is_instance_valid(mb) and not mb.is_exploded:
			mb.is_exploded = true
			mb._respawn_timer = 45.0
			if mb._visual_root != null:
				mb._visual_root.visible = false
			if mb._col != null:
				mb._col.set_deferred("disabled", true)
	_play_mana_barrel_fx(blast_pos)


# --- DYNAMIC MID-MATCH REALM EVENTS (Starfall Meteor Shower & Cursed Golden Vault) ---

func find_nearest_realm_event(pos: Vector3, max_range: float) -> RealmEventNode:
	var best: RealmEventNode = null
	var best_d := max_range * max_range
	for ev in realm_events:
		if not is_instance_valid(ev) or ev.is_claimed:
			continue
		var d2 := pos.distance_squared_to(ev.global_position)
		if d2 < best_d:
			best_d = d2
			best = ev
	return best


func get_active_realm_event() -> RealmEventNode:
	for i in range(realm_events.size() - 1, -1, -1):
		var ev: RealmEventNode = realm_events[i]
		if is_instance_valid(ev) and not ev.is_claimed:
			return ev
	return null


func _pick_safe_event_spot() -> Vector3:
	var center2 := storm_zone.next_center if storm_zone != null else Vector2.ZERO
	var rad := maxf(36.0, (storm_zone.next_radius * 0.52) if storm_zone != null else 180.0)
	for _a in range(14):
		var ang := randf_range(0.0, TAU)
		var r := sqrt(randf()) * rad
		var x := center2.x + cos(ang) * r
		var z := center2.y + sin(ang) * r
		var y := TerrainMath.get_height(x, z)
		if y > 1.8:
			return Vector3(x, y, z)
	return Vector3(24.0, TerrainMath.get_height(24.0, -18.0), -18.0)


func trigger_realm_event_authority(event_type: String = "starfall_meteor", custom_pos: Vector3 = Vector3.INF) -> RealmEventNode:
	var etype := event_type if (event_type == "cursed_vault" or event_type == "starfall_meteor") else "starfall_meteor"
	var spot := custom_pos if custom_pos.is_finite() else _pick_safe_event_spot()
	spot.y = TerrainMath.get_height(spot.x, spot.z)
	var eid := _next_realm_event_id
	_next_realm_event_id += 1
	var ev := _spawn_realm_event_local(eid, etype, spot)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_realm_event.rpc(eid, etype, spot)
	# Meteor impact shockwave damages combatants standing right in the crater!
	if etype == "starfall_meteor":
		for c_raw in combatants.values():
			var c := c_raw as Combatant
			if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			if c.global_position.distance_to(spot) <= 6.2:
				var kb := (c.global_position - spot).normalized() * 11.0
				c.apply_damage_authority(160.0, 0, c.global_position + Vector3(0.0, 1.0, 0.0), kb, false)
	return ev


func _spawn_realm_event_local(eid: int, etype: String, ground_pos: Vector3) -> RealmEventNode:
	var ev := RealmEventNode.new()
	ev.name = "RealmEvent_%s_%d" % [etype, eid]
	ev.event_id = eid
	ev.event_type = etype
	ev.position = ground_pos
	add_child(ev)
	realm_events.append(ev)

	if etype == "starfall_meteor":
		AudioManager.play_sfx("meteor_fall", -1.5)
		_spawn_meteor_comet_vfx(ground_pos)
		spawn_aoe_ring(ground_pos + Vector3(0.0, 0.25, 0.0), Color(0.24, 0.94, 1.0), 7.2)
		spawn_vfx_burst(ground_pos + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.72, 0.20), 2.8)
		if local_player != null and local_player.global_position.distance_to(ground_pos) <= 42.0 and local_player.has_method("add_camera_shake"):
			local_player.call("add_camera_shake", 0.35)
		if hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("🌠 Starfall Meteor Event! Claim the Core for +95 Shards & a Perk Point!", "🌠 อีเวนต์ดาวตกสตาร์ฟอลล์! เก็บแกนดาวตกเพื่อรับ +95 Shards & แต้ม Perk!"), Color(0.32, 0.94, 1.0))
			if hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🌠 STARFALL METEOR SHOWER — Struck the Island!", "🌠 STARFALL METEOR SHOWER — พุ่งตกกลางเกาะ!"), Color(0.32, 0.96, 1.0))
	else:
		AudioManager.play_sfx("boss_roar", -3.0)
		spawn_aoe_ring(ground_pos + Vector3(0.0, 0.25, 0.0), Color(0.82, 0.34, 1.0), 6.2)
		spawn_vfx_burst(ground_pos + Vector3(0.0, 1.4, 0.0), Color(1.0, 0.82, 0.22), 2.5)
		if hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("🗝️ Cursed Golden Vault Appeared! Unseal for 8s to claim 4 Legendaries!", "🗝️ อีเวนต์ห้องนิรภัยต้องสาปปรากฏ! ปลดผนึก 8 วิเพื่อรับ Legendary 4 ชิ้น!"), Color(1.0, 0.84, 0.26))
			if hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🗝️ CURSED GOLDEN VAULT — Unseal for Legendary Loot!", "🗝️ CURSED GOLDEN VAULT — ปลดผนึกรับสมบัติตำนาน!"), Color(1.0, 0.84, 0.28))
	if hud != null:
		hud.refresh_world_status()
	return ev


func _spawn_meteor_comet_vfx(impact_pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	var comet := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.76
	sm.height = 1.52
	sm.radial_segments = 14
	sm.rings = 10
	sm.material = _vfx_make_puff_mat(
		Color(0.56, 0.92, 1.0),
		Color(1.0, 0.96, 0.82),
		Color(0.24, 0.44, 0.76),
		0.96,
		0.14,
		2.6,
		1.65
	)
	comet.mesh = sm
	var start_pos := impact_pos + Vector3(-22.0, 52.0, -18.0)
	comet.position = start_pos
	comet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(comet)

	# Watercolor comet tail ribbon trailing cleanly behind the meteor flight path
	var tail_mat := _vfx_make_ribbon_mat(Color(1.0, 0.96, 0.82), Color(0.42, 0.88, 0.98), Color(1.0, 0.76, 0.32), 5.0, 0.35, true)
	var tail_pivot := Node3D.new()
	comet.add_child(tail_pivot)
	var back_dir := Vector3(-22.0, 51.0, -18.0).normalized()
	tail_pivot.look_at_from_position(Vector3.ZERO, back_dir, Vector3.UP)
	for rot_z in [0.0, 90.0]:
		var tail := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(5.6, 1.45)
		pm.subdivide_width = 6
		pm.material = tail_mat
		tail.mesh = pm
		tail.position = Vector3(0.0, 0.0, -2.4)
		tail.rotation_degrees = Vector3(0.0, 90.0, rot_z)
		tail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		tail_pivot.add_child(tail)

	var tw := create_tween()
	tw.tween_property(comet, "position", impact_pos + Vector3(0.0, 1.0, 0.0), 0.42).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	tw.tween_callback(func():
		if is_instance_valid(comet):
			comet.queue_free()
	)


func _update_realm_events(delta: float) -> void:
	for ev in realm_events:
		if not is_instance_valid(ev) or ev.is_claimed or not ev.is_unlocking:
			continue
		ev.unlock_time_left -= delta
		if ev.unlock_time_left <= 0.0:
			complete_vault_unlock_authority(ev)


func _find_realm_event_by_id(ev_id: int) -> RealmEventNode:
	for ev in realm_events:
		if is_instance_valid(ev) and ev.event_id == ev_id:
			return ev
	return null


func _interact_realm_event_authority(actor_id: int, ev_id: int) -> bool:
	var ev := _find_realm_event_by_id(ev_id)
	var actor: Combatant = combatants.get(actor_id)
	if ev == null or ev.is_claimed or actor == null or not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if ev.event_type == "starfall_meteor":
		var gained_s := actor.add_shards(95)
		actor.armor = minf(actor.max_armor, actor.armor + 200.0)
		actor.grant_perk_point("Starfall Meteor")
		var sf_res: Dictionary = wind_event_service.record_realm_event_claim(actor.entity_id, "starfall_meteor")
		if actor.has_method("add_overcharge"):
			actor.add_overcharge(float(sf_res.get("oc_gain", 20.0)), "starfall_core")
		if actor.has_method("shave_ability_cooldowns"):
			actor.shave_ability_cooldowns(float(sf_res.get("cd_shave", 2.5)))
		if int(sf_res.get("first_claim_bonus", 0)) > 0:
			gained_s += actor.add_shards(int(sf_res["first_claim_bonus"]))
		if local_player != null and actor.entity_id == local_player.entity_id:
			match_timeline.record_event("relic", _match_elapsed, "Starfall Core Claimed!", "เก็บแกนดาวตกสตาร์ฟอลล์!", 4)
		actor.sync_inventory_now()
		# Drop 2 Epic/Legendary loot orbs around meteor!
		for li in range(2):
			var ang := float(li) * PI + 0.5
			var lpos := ev.global_position + Vector3(cos(ang) * 2.2, 0.3, sin(ang) * 2.2)
			var kind := "weapon" if li == 0 else "ability_upgrade"
			_spawn_pickup_authority(lpos, kind, actor.class_id, 2 + li, 1)
		_complete_realm_event_local(ev_id, actor.display_name, "starfall_meteor", gained_s)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_complete_realm_event.rpc(ev_id, actor.display_name, "starfall_meteor", gained_s)
		return true
	elif ev.event_type == "cursed_vault":
		if ev.is_unlocking:
			return false
		ev.start_vault_unlock(actor_id)
		_start_vault_unlock_local(ev_id, actor.display_name)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_start_vault_unlock.rpc(ev_id, actor.display_name)
		return true
	return false


func _start_vault_unlock_local(ev_id: int, actor_name: String) -> void:
	var ev := _find_realm_event_by_id(ev_id)
	if ev != null:
		ev.start_vault_unlock(ev.unlocker_id)
		AudioManager.play_sfx_3d("forge_start", ev.global_position, -1.5)
		spawn_aoe_ring(ev.global_position + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.86, 0.22), 5.4)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("⏳ %s is unsealing the Cursed Golden Vault (8s)!", "⏳ %s กำลังปลดผนึกห้องนิรภัยต้องสาป (8 วิ)!") % actor_name, Color(1.0, 0.84, 0.24))
		hud.refresh_world_status()


func complete_vault_unlock_authority(ev: RealmEventNode) -> void:
	if not is_instance_valid(ev) or ev.is_claimed:
		return
	var actor: Combatant = combatants.get(ev.unlocker_id)
	var winner_nm := "Hero"
	var gained_s := 140
	if is_instance_valid(actor) and actor.life_state != Combatant.LifeState.ELIMINATED:
		winner_nm = actor.display_name
		gained_s = actor.add_shards(140)
		actor.armor = minf(actor.max_armor, actor.armor + 300.0)
		actor.hp_potions = maxi(actor.hp_potions, 3)
		actor.armor_potions = maxi(actor.armor_potions, 3)
		actor.grant_perk_point("Cursed Vault")
		var cv_res: Dictionary = wind_event_service.record_realm_event_claim(actor.entity_id, "cursed_vault")
		if actor.has_method("add_overcharge"):
			actor.add_overcharge(float(cv_res.get("oc_gain", 20.0)), "cursed_vault")
		if actor.has_method("shave_ability_cooldowns"):
			actor.shave_ability_cooldowns(float(cv_res.get("cd_shave", 2.5)))
		if int(cv_res.get("first_claim_bonus", 0)) > 0:
			gained_s += actor.add_shards(int(cv_res["first_claim_bonus"]))
		if local_player != null and actor.entity_id == local_player.entity_id:
			match_timeline.record_event("relic", _match_elapsed, "Cursed Vault Unsealed!", "ปลดผนึกห้องนิรภัยต้องสาป!", 4)
		actor.sync_inventory_now()
		var vault_mate := get_alive_teammate(actor.team_id, actor.entity_id)
		if is_instance_valid(vault_mate):
			var vm_sh: int = vault_mate.add_shards(90)
			vault_mate.armor = minf(vault_mate.max_armor, vault_mate.armor + 180.0)
			vault_mate.hp_potions = mini(5, vault_mate.hp_potions + 1)
			vault_mate.armor_potions = mini(5, vault_mate.armor_potions + 1)
			vault_mate.grant_perk_point("Duo Cursed Vault")
			vault_mate.sync_inventory_now()
			if hud != null:
				hud.push_kill_feed(GameConfig.tr_keyed("🤝 Duo Vault Share! %s shared Vault loot with %s (+%d Shards • +180 Armor • Pots & Perk)", "🤝 Duo Vault Share! %s แบ่งสมบัติ Vault ให้ %s (+%d Shards • +180 เกราะ • ยา & Perk)") % [actor.display_name, vault_mate.display_name, vm_sh], Color(1.0, 0.86, 0.34))
	# Burst 4 Legendary pickups around the opened Cursed Vault!
	var vault_rune_keys := GameConfig.RUNES.keys()
	var vault_rune_id: String = String(vault_rune_keys[randi() % vault_rune_keys.size()]) if not vault_rune_keys.is_empty() else "phoenix_feather"
	var drop_specs := [
		["weapon", actor.get_weapon_class() if is_instance_valid(actor) else "warrior", 3, 1],
		["ability_upgrade", actor.class_id if is_instance_valid(actor) else "warrior", 3, 1],
		["rune", vault_rune_id, 3, 1],
		["shards", "", 3, 75],
	]
	for di in range(drop_specs.size()):
		var ang := (float(di) / float(drop_specs.size())) * TAU + 0.35
		var dpos := ev.global_position + Vector3(cos(ang) * 2.5, 0.3, sin(ang) * 2.5)
		var ds: Array = drop_specs[di]
		_spawn_pickup_authority(dpos, String(ds[0]), String(ds[1]), int(ds[2]), int(ds[3]))
	_complete_realm_event_local(ev.event_id, winner_nm, "cursed_vault", gained_s)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_complete_realm_event.rpc(ev.event_id, winner_nm, "cursed_vault", gained_s)


func _complete_realm_event_local(ev_id: int, actor_name: String, etype: String, shards_awarded: int) -> void:
	var ev := _find_realm_event_by_id(ev_id)
	if ev != null:
		ev.mark_claimed()
		spawn_victory_fireworks(ev.global_position)
		spawn_aoe_ring(ev.global_position + Vector3(0.0, 0.3, 0.0), Color(1.0, 0.88, 0.24), 6.5)
	if etype == "cursed_vault":
		AudioManager.play_sfx("vault_unlock", -1.0)
		AudioManager.play_sfx("cursed_vault_unseal_gong", -2.0)
		if hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("🗝️ %s unsealed the Cursed Golden Vault! (+%d Shards & 4 Legendaries)", "🗝️ %s ปลดผนึกห้องนิรภัยต้องสาปสำเร็จ! (+%d Shards & สมบัติ Legendary 4 ชิ้น)") % [actor_name, shards_awarded], Color(1.0, 0.88, 0.26))
	else:
		AudioManager.play_sfx("perk_unlock", -1.5)
		AudioManager.play_sfx("starfall_core_resonance", -2.0)
		if hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("🌠 %s claimed the Starfall Meteor Core! (+%d Shards, +200 Armor & Perk)", "🌠 %s เก็บแกนดาวตกสตาร์ฟอลล์! (+%d Shards, +200 เกราะ & แต้ม Perk)") % [actor_name, shards_awarded], Color(0.32, 0.96, 1.0))
	if hud != null:
		hud.refresh_world_status()


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_realm_event(eid: int, etype: String, ground_pos: Vector3) -> void:
	_spawn_realm_event_local(eid, etype, ground_pos)


@rpc("any_peer", "reliable")
func _rpc_request_realm_event(actor_id: int, ev_id: int) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		_interact_realm_event_authority(actor_id, ev_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_start_vault_unlock(ev_id: int, actor_name: String) -> void:
	_start_vault_unlock_local(ev_id, actor_name)


@rpc("authority", "call_remote", "reliable")
func _rpc_complete_realm_event(ev_id: int, actor_name: String, etype: String, shards_awarded: int) -> void:
	_complete_realm_event_local(ev_id, actor_name, etype, shards_awarded)


func spawn_portable_campfire_authority(owner_id: int, owner_team: int, ground_pos: Vector3, actor_name: String = "Hero") -> PortableCampfire:
	var cf := _spawn_portable_campfire_local(owner_id, owner_team, ground_pos, actor_name)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_portable_campfire.rpc(owner_id, owner_team, ground_pos, actor_name)
	return cf


func _spawn_portable_campfire_local(owner_id: int, owner_team: int, ground_pos: Vector3, actor_name: String = "Hero") -> PortableCampfire:
	var cf := PortableCampfire.new()
	cf.owner_id = owner_id
	cf.owner_team = owner_team
	cf.world_ref = self
	cf.position = Vector3(ground_pos.x, TerrainMath.get_height(ground_pos.x, ground_pos.z), ground_pos.z)
	add_child(cf)
	active_campfires.append(cf)
	AudioManager.play_sfx_3d("campfire_deploy", cf.position, -2.0)
	spawn_aoe_ring(cf.position + Vector3(0.0, 0.14, 0.0), Color(0.32, 1.0, 0.68), 1.8)
	if hud != null and local_player != null and owner_id == local_player.entity_id:
		if hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Campfire Deployed! (+45 HP/s & +25 Armor/s for 14s)", "🔥 กางกองไฟฟื้นพลัง! (+45 HP/s & +25 Armor/s 14 วิ)"), Color(0.36, 1.0, 0.68))
		hud.refresh_player_stats(local_player)
	elif hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("🔥 %s lit a Team Healing Campfire!", "🔥 %s จุดกองไฟฟื้นฟูทีม!") % actor_name, Color(0.36, 0.96, 0.66))
	return cf


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_portable_campfire(owner_id: int, owner_team: int, ground_pos: Vector3, actor_name: String) -> void:
	_spawn_portable_campfire_local(owner_id, owner_team, ground_pos, actor_name)


# --- WAVE 3: WATCHTOWER UPDRAFT CRYSTAL WIND-GLIDER LAUNCH ---

func try_trigger_watchtower_updraft(c: Combatant, updraft_node: Node3D = null) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_watchtower_updraft_cds.get(c.entity_id, 0.0)) > 0.0:
		return false
	var chosen: Node3D = updraft_node
	if not is_instance_valid(chosen):
		for unode in world_builder.watchtower_updraft_nodes:
			if not is_instance_valid(unode):
				continue
			var d_xz := Vector2(c.global_position.x - unode.global_position.x, c.global_position.z - unode.global_position.z).length()
			var d_y := absf(c.global_position.y - unode.global_position.y)
			if d_xz <= 2.8 and d_y <= 2.6:
				chosen = unode
				break
	if not is_instance_valid(chosen):
		return false
	if c.global_position.distance_to(chosen.global_position) > 6.5:
		return false

	_watchtower_updraft_cds[c.entity_id] = 5.0
	watchtower_updraft_launches += 1
	if c.has_method("launch_glider_updraft"):
		c.call("launch_glider_updraft", 21.0)
	else:
		c.velocity.y = 21.0
		if "is_gliding" in c:
			c.set("is_gliding", true)
	var upos := chosen.global_position
	_apply_wind_momentum_authority(c, "updraft_%s" % chosen.name, upos)
	_play_watchtower_updraft_fx(upos, c.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_watchtower_updraft_fx.rpc(upos, c.entity_id)
	return true


func _play_watchtower_updraft_fx(pos: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("wind_chime_pavilion", pos + Vector3(0.0, 1.4, 0.0), -1.5)
	if wind_event_service.should_play_monument_chime(target_id, Time.get_ticks_msec() * 0.001):
		AudioManager.play_sfx_3d("monument_guardian_chime", pos + Vector3(0.0, 2.0, 0.0), -3.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.35, 0.0), Color(0.32, 0.96, 1.0), 4.8)
	spawn_aoe_ring(pos + Vector3(0.0, 1.65, 0.0), Color(1.0, 0.90, 0.44), 3.4)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.2, 0.0), Color(0.46, 0.98, 1.0), 16, 3.2, 4.6, 1.15)
	if local_player != null and local_player.entity_id == target_id:
		AudioManager.play_sfx("weather_golden_updraft", -3.0)
		if hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🌬️ Wind Crystal Spire Launch! Glider Deployed", "🌬️ ผลึกลมหอคอยส่งทะยานฟ้า! กางเครื่องร่อนอัตโนมัติ"), Color(0.44, 0.96, 1.0))


@rpc("any_peer", "reliable")
func _rpc_request_watchtower_updraft(actor_id: int, updraft_idx: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id) or world_builder == null:
		return
	if updraft_idx < 0 or updraft_idx >= world_builder.watchtower_updraft_nodes.size():
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	var unode: Node3D = world_builder.watchtower_updraft_nodes[updraft_idx]
	if is_instance_valid(actor) and is_instance_valid(unode):
		try_trigger_watchtower_updraft(actor, unode)


@rpc("authority", "call_remote", "unreliable")
func _rpc_watchtower_updraft_fx(pos: Vector3, target_id: int) -> void:
	_play_watchtower_updraft_fx(pos, target_id)


# --- ROUND 53: VOLCANIC THERMAL GEYSER WIND-GLIDER LAUNCH (23.5 m/s, 4.5s CD) ---

func try_trigger_volcanic_geyser(c: Combatant, geyser_node: Node3D = null) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_volcanic_geyser_cds.get(c.entity_id, 0.0)) > 0.0:
		return false
	var chosen: Node3D = geyser_node
	if not is_instance_valid(chosen) and "volcanic_geyser_nodes" in world_builder:
		for gnode in world_builder.volcanic_geyser_nodes:
			if not is_instance_valid(gnode):
				continue
			var d_xz := Vector2(c.global_position.x - gnode.global_position.x, c.global_position.z - gnode.global_position.z).length()
			var d_y := absf(c.global_position.y - gnode.global_position.y)
			if d_xz <= 3.0 and d_y <= 2.8:
				chosen = gnode
				break
	if not is_instance_valid(chosen):
		return false
	if c.global_position.distance_to(chosen.global_position) > 6.8:
		return false

	_volcanic_geyser_cds[c.entity_id] = 4.5
	volcanic_geyser_launches += 1
	if c.has_method("launch_glider_updraft"):
		c.call("launch_glider_updraft", 23.5)
	else:
		c.velocity.y = 23.5
		if "is_gliding" in c:
			c.set("is_gliding", true)
	var gpos := chosen.global_position
	if volcanic_oasis_service != null:
		volcanic_oasis_service.on_volcanic_geyser_launch(c, gpos, Time.get_ticks_msec() * 0.001, GameConfig.ui_language == "en", hud if (local_player != null and c.entity_id == local_player.entity_id) else null)
	_play_volcanic_geyser_fx(gpos, c.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_volcanic_geyser_fx.rpc(gpos, c.entity_id)
	return true


func _play_volcanic_geyser_fx(pos: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("geyser_thermal_launch", pos + Vector3(0.0, 1.4, 0.0), -1.0)
	spawn_aoe_ring(pos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.56, 0.16), 5.2)
	spawn_aoe_ring(pos + Vector3(0.0, 1.85, 0.0), Color(0.56, 0.94, 1.0), 3.8)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.4, 0.0), Color(1.0, 0.68, 0.24), 18, 3.4, 5.4, 1.25)
	if local_player != null and local_player.entity_id == target_id:
		AudioManager.play_sfx("geyser_thermal_launch", -2.5)
		if hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🌋 Volcanic Thermal Geyser Launch! Glider Deployed", "🌋 น้ำพุร้อนภูเขาไฟพุ่งทะยานฟ้า! กางเครื่องร่อนอัตโนมัติ"), Color(1.0, 0.72, 0.28))


@rpc("any_peer", "reliable")
func _rpc_request_volcanic_geyser(actor_id: int, geyser_idx: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id) or world_builder == null or not ("volcanic_geyser_nodes" in world_builder):
		return
	if geyser_idx < 0 or geyser_idx >= world_builder.volcanic_geyser_nodes.size():
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	var gnode: Node3D = world_builder.volcanic_geyser_nodes[geyser_idx]
	if is_instance_valid(actor) and is_instance_valid(gnode):
		try_trigger_volcanic_geyser(actor, gnode)


@rpc("authority", "call_remote", "unreliable")
func _rpc_volcanic_geyser_fx(pos: Vector3, target_id: int) -> void:
	_play_volcanic_geyser_fx(pos, target_id)


# --- ROUND 54: LAPUTA SKY-LIFT TOWERS, PERIMETER DIVE RINGS, TACTICAL BARRELS & COZY TRAINING DPS METER ---

func try_trigger_sky_lift(c: Combatant, sky_lift_node: Node3D = null) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_sky_lift_cds.get(c.entity_id, 0.0)) > 0.0:
		return false
	var chosen: Node3D = sky_lift_node
	if not is_instance_valid(chosen) and "sky_lift_nodes" in world_builder:
		for snode in world_builder.sky_lift_nodes:
			if not is_instance_valid(snode):
				continue
			var d_xz := Vector2(c.global_position.x - snode.global_position.x, c.global_position.z - snode.global_position.z).length()
			var d_y := absf(c.global_position.y - snode.global_position.y)
			if d_xz <= 3.2 and d_y <= 2.8:
				chosen = snode
				break
	if not is_instance_valid(chosen):
		return false
	if c.global_position.distance_to(chosen.global_position) > 7.2:
		return false

	_sky_lift_cds[c.entity_id] = 5.0
	sky_lift_launches += 1
	if c.has_method("launch_sky_lift"):
		c.call("launch_sky_lift", 34.5)
	elif c.has_method("launch_glider_updraft"):
		c.call("launch_glider_updraft", 34.5)
	else:
		c.velocity.y = 34.5
		if "is_gliding" in c:
			c.set("is_gliding", true)
	var spos := chosen.global_position
	_play_sky_lift_fx(spos, c.entity_id)
	if not NetworkManager.is_networked or multiplayer.is_server():
		claim_storm_forecast_authority(c, "หอสายลมลาพิวต้า", true)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sky_lift_fx.rpc(spos, c.entity_id)
	return true


func _play_sky_lift_fx(pos: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("sky_lift_launch", pos + Vector3(0.0, 1.5, 0.0), -0.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.45, 0.0), Color(1.0, 0.88, 0.36), 5.6)
	spawn_aoe_ring(pos + Vector3(0.0, 2.20, 0.0), Color(0.42, 0.96, 1.0), 4.0)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.6, 0.0), Color(1.0, 0.90, 0.44), 20, 3.6, 6.2, 1.35)
	if local_player != null and local_player.entity_id == target_id:
		AudioManager.play_sfx("sky_lift_launch", -2.0)
		if hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🌀 Wind Spire Launch to Laputa Floating Citadel (+44m)!", "🌀 หอสายลมส่งทะยานสู่ปราสาทลอยฟ้าลาพิวต้า (+44 ม.)!"), Color(1.0, 0.92, 0.48))


@rpc("any_peer", "reliable")
func _rpc_request_sky_lift(actor_id: int, lift_idx: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id) or world_builder == null or not ("sky_lift_nodes" in world_builder):
		return
	if lift_idx < 0 or lift_idx >= world_builder.sky_lift_nodes.size():
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	var snode: Node3D = world_builder.sky_lift_nodes[lift_idx]
	if is_instance_valid(actor) and is_instance_valid(snode):
		try_trigger_sky_lift(actor, snode)


@rpc("authority", "call_remote", "unreliable")
func _rpc_sky_lift_fx(pos: Vector3, target_id: int) -> void:
	_play_sky_lift_fx(pos, target_id)


func try_trigger_laputa_dive_ring(c: Combatant, ring_node: Node3D) -> bool:
	if not is_instance_valid(c) or not is_instance_valid(ring_node):
		return false
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_laputa_dive_ring_cds.get(c.entity_id, 0.0)) > 0.0:
		return false
	_laputa_dive_ring_cds[c.entity_id] = 3.5
	laputa_dive_boosts += 1
	var bdir: Vector3 = ring_node.get_meta("dive_boost_dir", Vector3(1.0, 0.16, 0.0)) as Vector3
	var flat_dir := Vector3(bdir.x, 0.0, bdir.z).normalized()
	if flat_dir.length_squared() < 0.01:
		flat_dir = Vector3.RIGHT
	if c.has_method("launch_glider_updraft"):
		c.call("launch_glider_updraft", 13.5)
	c.velocity.x = flat_dir.x * 26.0
	c.velocity.z = flat_dir.z * 26.0
	c.velocity.y = maxf(c.velocity.y, 11.5)
	if "is_gliding" in c:
		c.set("is_gliding", true)
	var rpos := ring_node.global_position
	_play_laputa_dive_ring_fx(rpos, c.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_laputa_dive_ring_fx.rpc(rpos, c.entity_id)
	return true


func _play_laputa_dive_ring_fx(pos: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("wind_boost", pos, -1.0)
	spawn_aoe_ring(pos, Color(0.46, 0.96, 1.0), 4.6)
	spawn_vfx_burst(pos, Color(1.0, 0.90, 0.44), 1.8)
	if local_player != null and local_player.entity_id == target_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🦅 Sky-Dive Boost from Laputa Floating Citadel!", "🦅 พุ่งร่อนเวหาจากปราสาทลอยฟ้าลาพิวต้า!"), Color(0.56, 0.98, 1.0))


@rpc("authority", "call_remote", "unreliable")
func _rpc_laputa_dive_ring_fx(pos: Vector3, target_id: int) -> void:
	_play_laputa_dive_ring_fx(pos, target_id)


func on_tactical_barrel_detonated(barrel: TacticalProp, prop_kind: String, attacker_id: int, attacker_team: int, blast_pos: Vector3) -> void:
	if local_player != null and local_player.global_position.distance_to(blast_pos) <= 22.0 and local_player.has_method("add_camera_shake"):
		local_player.call("add_camera_shake", 0.28)
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if not is_host:
		return

	tactical_barrels_detonated += 1
	var is_frost := (prop_kind == "frost_barrel")
	var blast_dmg: float = TacticalProp.FROST_BARREL_DMG if is_frost else TacticalProp.EMBER_BARREL_DMG
	var blast_rad: float = TacticalProp.BARREL_BLAST_RADIUS

	var hit_any := false
	for c_raw in combatants.values():
		var c := c_raw as Combatant
		if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		var d := c.global_position.distance_to(blast_pos)
		if d <= blast_rad:
			var kb_dir := c.global_position - blast_pos
			kb_dir.y = 0.0
			if kb_dir.length_squared() > 0.001:
				kb_dir = kb_dir.normalized()
			else:
				kb_dir = Vector3.FORWARD
			kb_dir.y = 0.36
			if is_frost:
				if c.has_method("apply_frost_barrel_slow"):
					c.call("apply_frost_barrel_slow", TacticalProp.FROST_BARREL_SLOW_DUR)
				else:
					c.frost_slow_timer = maxf(c.frost_slow_timer, TacticalProp.FROST_BARREL_SLOW_DUR)
			else:
				c._scroll_burn_timer = maxf(c._scroll_burn_timer, TacticalProp.EMBER_BARREL_BURN_DUR)
				c._scroll_burn_tick = 0.0
				c._scroll_burn_attacker = attacker_id
			c.apply_damage_authority(blast_dmg, attacker_id, c.global_position + Vector3(0.0, 1.05, 0.0), kb_dir * 9.5, false)
			hit_any = true

	for wb_cand in get_all_world_bosses():
		if is_instance_valid(wb_cand) and wb_cand.is_alive:
			if wb_cand.global_position.distance_to(blast_pos) <= blast_rad + 1.2:
				wb_cand.apply_damage_authority(blast_dmg, attacker_id, wb_cand.global_position + Vector3(0.0, 2.0, 0.0))
				hit_any = true

	# Chain-detonate any other intact Tactical Barrel or Mana Barrel within 6.8m!
	if world_builder != null:
		if "tactical_barrels" in world_builder:
			for other_raw in world_builder.tactical_barrels:
				if is_instance_valid(other_raw) and other_raw is TacticalProp:
					var other_tp := other_raw as TacticalProp
					if other_tp != barrel and not other_tp.is_exploded and other_tp.global_position.distance_to(blast_pos) <= TacticalProp.BARREL_CHAIN_RADIUS:
						other_tp.detonate(attacker_id, attacker_team)
		for mb_raw in world_builder.mana_barrels:
			var other_mb := mb_raw as ManaBarrel
			if is_instance_valid(other_mb) and not other_mb.is_exploded and other_mb.global_position.distance_to(blast_pos) <= TacticalProp.BARREL_CHAIN_RADIUS:
				other_mb.detonate(attacker_id, attacker_team)

	if hit_any and attacker_id > 0:
		_send_hit_feedback(attacker_id, false, false, false)
	if local_player != null and local_player.entity_id == attacker_id and hud != null and hud.has_method("push_combat_popup"):
		if is_frost:
			hud.call("push_combat_popup", GameConfig.tr_keyed("❄️ Frost Crystal Barrel Detonated! (110 DMG + Slow -30%)", "❄️ ระเบิดถังผลึกน้ำแข็ง! (110 DMG + Slow -30%)"), Color(0.46, 0.95, 1.0))
		else:
			hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Calcifer Magma Barrel Detonated! (140 DMG + Burn)", "🔥 ระเบิดถังแมกมาคัลซิเฟอร์! (140 DMG + เผาไหม้)"), Color(1.0, 0.62, 0.22))


func spawn_training_dummies_at_crown() -> Array:
	if world_builder == null:
		return []
	return world_builder.spawn_training_dummies_at_crown(self)


func _prune_training_dps_history(now_s: float) -> void:
	_psc().prune_training_dps_history(now_s)


func record_training_dummy_hit(dmg: float, is_headshot: bool = false, is_melee: bool = false) -> Dictionary:
	return _psc().record_training_dummy_hit(dmg, is_headshot, is_melee)


func record_practice_damage(dmg: float, is_crit: bool = false, is_melee: bool = false, source: String = "sparring_bot") -> Dictionary:
	return _psc().record_practice_damage(dmg, is_crit, is_melee, source)


func reset_practice_dps(play_sfx: bool = true) -> void:
	_psc().reset_practice_dps(play_sfx)


func get_training_rolling_dps() -> Dictionary:
	return _psc().get_training_rolling_dps()


func on_training_dummy_damaged(attacker: Node, dmg: float, is_headshot: bool = false, is_melee: bool = false) -> void:
	if dmg <= 0.0:
		return
	var is_local_atk := (attacker == null) or (local_player != null and attacker == local_player)
	if is_local_atk:
		var stats := record_training_dummy_hit(dmg, is_headshot, is_melee)
		if hud != null and hud.has_method("show_training_dps_hit"):
			hud.call("show_training_dps_hit", dmg, is_headshot, float(stats.get("dps", dmg)), is_melee)
		if is_headshot and hud != null and hud.has_method("push_combat_popup"):
			var hs_m := float(local_player.call("get_headshot_mult")) if (local_player != null and local_player.has_method("get_headshot_mult")) else 1.35
			hud.call("push_combat_popup", "💀 HEADSHOT! (%.2fx • %.0f DMG)" % [hs_m, dmg], Color(1.0, 0.88, 0.26))
	elif NetworkManager.is_networked and multiplayer.is_server() and attacker is Combatant:
		var atk_c := attacker as Combatant
		if not atk_c.is_bot and atk_c.entity_id > 1:
			_rpc_training_dummy_dps.rpc_id(atk_c.entity_id, dmg, is_headshot, is_melee)

	if is_instance_valid(attacker) and attacker is Combatant:
		_send_hit_feedback((attacker as Combatant).entity_id, false, is_headshot, is_headshot)


func show_training_dummy_number_all(pos: Vector3, amount: int, is_headshot: bool, is_melee: bool) -> void:
	_spawn_training_dummy_number_local(pos, amount, is_headshot, is_melee)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_training_dummy_number.rpc(pos, amount, is_headshot, is_melee)


func _spawn_training_dummy_number_local(pos: Vector3, amount: int, is_headshot: bool, is_melee: bool) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var lbl := Label3D.new()
	lbl.name = "PooledLabel3D_dummy"
	if is_headshot:
		lbl.text = "HEADSHOT! %d" % amount
		lbl.font_size = 66
		lbl.outline_size = 14
		lbl.modulate = Color(1.0, 0.86, 0.18)
		lbl.outline_modulate = Color(0.22, 0.05, 0.02)
	elif is_melee:
		lbl.text = "MELEE %d" % amount
		lbl.font_size = 56
		lbl.outline_size = 12
		lbl.modulate = Color(1.0, 0.72, 0.24)
		lbl.outline_modulate = Color(0.16, 0.06, 0.02)
	else:
		lbl.text = str(amount)
		lbl.font_size = 50
		lbl.outline_size = 10
		lbl.modulate = Color(1.0, 0.96, 0.80)
		lbl.outline_modulate = Color(0.06, 0.06, 0.10)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.no_depth_test = true
	lbl.position = pos + Vector3(randf_range(-0.28, 0.28), 0.48 if is_headshot else 0.34, randf_range(-0.28, 0.28))
	add_child(lbl)

	var tw := create_tween()
	tw.set_parallel(true)
	if is_headshot:
		lbl.scale = Vector3.ONE * 0.58
		tw.tween_property(lbl, "scale", Vector3.ONE * 1.32, 0.14).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
		tw.tween_property(lbl, "scale", Vector3.ONE * 1.0, 0.18).set_delay(0.14)
	tw.tween_property(lbl, "position:y", lbl.position.y + (1.75 if is_headshot else 1.35), 0.92 if is_headshot else 0.74).set_ease(Tween.EASE_OUT)
	tw.tween_property(lbl, "modulate:a", 0.0, 0.70 if is_headshot else 0.74).set_delay(0.22 if is_headshot else 0.0)
	tw.chain().tween_callback(lbl.queue_free)


@rpc("authority", "call_remote", "unreliable")
func _rpc_training_dummy_number(pos: Vector3, amount: int, is_headshot: bool, is_melee: bool) -> void:
	_spawn_training_dummy_number_local(pos, amount, is_headshot, is_melee)


@rpc("authority", "call_remote", "reliable")
func _rpc_training_dummy_dps(dmg: float, is_headshot: bool, is_melee: bool) -> void:
	var stats := record_training_dummy_hit(dmg, is_headshot, is_melee)
	if hud != null and hud.has_method("show_training_dps_hit"):
		hud.call("show_training_dps_hit", dmg, is_headshot, float(stats.get("dps", dmg)), is_melee)


# --- ROUND 55: ROYAL SKY AIRSHIP PARACHUTE CONVOY, HOT-ZONE GOLDEN FORGE, GUILD BOUNTY CONTRACTS & BRASS WIND-RING LAUNCHERS ---

func _find_airship_crate_by_id(crate_id: int) -> Node3D:
	for cr_raw in airship_crates:
		if cr_raw is Node3D and is_instance_valid(cr_raw):
			var cr := cr_raw as Node3D
			if int(cr.get_meta("crate_id", -1)) == crate_id:
				return cr
	return null


func spawn_airship_parachute_crate(drop_xz: Vector2 = Vector2.ZERO) -> Node3D:
	var chosen_xz := drop_xz
	if chosen_xz == Vector2.ZERO:
		if world_builder != null and "sky_airship_node" in world_builder and is_instance_valid(world_builder.sky_airship_node):
			var ap: Vector3 = world_builder.sky_airship_node.global_position
			chosen_xz = Vector2(ap.x, ap.z)
		var sc_c := storm_zone.center if storm_zone != null else Vector2.ZERO
		var sc_r := storm_zone.current_radius if storm_zone != null else 340.0
		var max_r := maxf(24.0, sc_r * 0.72)
		var to_c := chosen_xz - sc_c
		if to_c.length() > max_r:
			chosen_xz = sc_c + (to_c.normalized() * max_r if to_c.length() > 0.01 else Vector2.ZERO)
		# Guarantee dry land drop spot (pull gently toward safe center if airship was passing over ocean/river)
		if TerrainMath.get_height(chosen_xz.x, chosen_xz.y) <= GameConfig.WATER_LEVEL + 1.0:
			for step_i in range(1, 7):
				var cand := chosen_xz.lerp(sc_c, float(step_i) / 6.0)
				if TerrainMath.get_height(cand.x, cand.y) > GameConfig.WATER_LEVEL + 1.0:
					chosen_xz = cand
					break
	var ground_y := maxf(TerrainMath.get_height(chosen_xz.x, chosen_xz.y), GameConfig.WATER_LEVEL + 0.85)
	var start_y := maxf(ground_y + 28.0, 55.5)
	var start_pos := Vector3(chosen_xz.x, start_y, chosen_xz.y)
	var crate_id := _next_airship_crate_id
	_next_airship_crate_id += 1
	var cr := _spawn_airship_crate_local(crate_id, start_pos, ground_y)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_airship_crate.rpc(crate_id, start_pos, ground_y)
	return cr


func _spawn_airship_crate_local(crate_id: int, start_pos: Vector3, ground_y: float) -> Node3D:
	var existing := _find_airship_crate_by_id(crate_id)
	if is_instance_valid(existing):
		return existing

	var holder := Node3D.new()
	holder.name = "AirshipParachuteCrate_%d" % crate_id
	holder.position = start_pos
	holder.set_meta("airship_parachute_crate", true)
	holder.set_meta("crate_id", crate_id)
	holder.set_meta("is_landed", false)
	holder.set_meta("is_opened", false)
	holder.set_meta("parachute_popped", false)
	holder.set_meta("fall_speed", AIRSHIP_CRATE_NORMAL_FALL_SPEED)
	holder.set_meta("target_y", ground_y)
	add_child(holder)

	var crate_path := "res://assets/models/custom/ghibli_sky_parachute_crate.glb"
	var canopy_nd: Node3D = null
	var loaded_glb := false
	if ResourceLoader.exists(crate_path):
		var ps: PackedScene = load(crate_path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			if inst != null:
				holder.add_child(inst)
				loaded_glb = true
				canopy_nd = inst.find_child("ParachuteCanopy", true, false) as Node3D
	if not loaded_glb:
		var box_mat := StandardMaterial3D.new()
		box_mat.albedo_color = Color(0.18, 0.34, 0.68)
		box_mat.roughness = 0.38
		var bm := BoxMesh.new()
		bm.size = Vector3(1.2, 1.0, 1.2)
		bm.material = box_mat
		var bmi := MeshInstance3D.new()
		bmi.name = "CrateBody"
		bmi.mesh = bm
		bmi.position = Vector3(0.0, 0.5, 0.0)
		holder.add_child(bmi)

		var can_mat := StandardMaterial3D.new()
		can_mat.albedo_color = Color(0.88, 0.24, 0.22)
		can_mat.roughness = 0.55
		var cm := SphereMesh.new()
		cm.radius = 1.85
		cm.height = 1.6
		cm.is_hemisphere = true
		cm.material = can_mat
		var cmi := MeshInstance3D.new()
		cmi.name = "ParachuteCanopy"
		cmi.mesh = cm
		cmi.position = Vector3(0.0, 3.4, 0.0)
		holder.add_child(cmi)
		canopy_nd = cmi
	if is_instance_valid(canopy_nd):
		holder.set_meta("canopy_node", canopy_nd)

	# Solid shootable collider covering crate + parachute canopy while descending
	var sb := StaticBody3D.new()
	sb.name = "AirshipCrateCollider"
	sb.set_meta("airship_crate_ref", holder)
	var cs := CollisionShape3D.new()
	cs.name = "CrateShape"
	var bsh := BoxShape3D.new()
	bsh.size = Vector3(1.6, 4.4, 1.6)
	cs.shape = bsh
	cs.position = Vector3(0.0, 2.2, 0.0)
	sb.add_child(cs)
	holder.add_child(sb)

	# Radiant golden descent flare + vertical sky beacon
	var flare_mat := StandardMaterial3D.new()
	flare_mat.albedo_color = Color(1.0, 0.88, 0.32, 0.30)
	flare_mat.emission_enabled = true
	flare_mat.emission = Color(1.0, 0.82, 0.22)
	flare_mat.emission_energy_multiplier = 2.6
	flare_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	flare_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	flare_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var flare_cyl := CylinderMesh.new()
	flare_cyl.top_radius = 0.26
	flare_cyl.bottom_radius = 0.68
	flare_cyl.height = 18.0
	flare_cyl.radial_segments = 12
	flare_cyl.cap_top = false
	flare_cyl.cap_bottom = false
	flare_cyl.material = flare_mat
	var flare_mi := MeshInstance3D.new()
	flare_mi.name = "GoldenFlareBeam"
	flare_mi.mesh = flare_cyl
	flare_mi.position = Vector3(0.0, 9.2, 0.0)
	flare_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(flare_mi)

	var flgt := OmniLight3D.new()
	flgt.name = "CrateFlareLight"
	flgt.position = Vector3(0.0, 1.8, 0.0)
	flgt.light_color = Color(1.0, 0.86, 0.32)
	flgt.light_energy = 4.2
	flgt.omni_range = 20.0
	holder.add_child(flgt)

	var lbl := Label3D.new()
	lbl.name = "CrateLabel"
	lbl.text = GameConfig.tr_keyed("🪂 Airship Supply Crate (Shoot chute to drop fast!)", "🪂 กล่องเสบียงเรือเหาะ (ยิงร่มให้ตกไว!)")
	lbl.position = Vector3(0.0, 4.9, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 42
	lbl.pixel_size = 0.0092
	lbl.outline_size = 12
	lbl.modulate = Color(1.0, 0.95, 0.72)
	lbl.outline_modulate = Color(0.09, 0.06, 0.04, 0.94)
	holder.add_child(lbl)

	airship_crates.append(holder)
	AudioManager.play_sfx("airship_horn_drop", -2.5)
	AudioManager.play_sfx_3d("airship_horn_drop", start_pos, -1.0)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("🚢 Royal Airship dropped a Parachute Supply Crate! Shoot the chute to drop it faster!", "🚢 เรือเหาะหลวงปล่อยกล่องเสบียงร่มชูชีพ! ยิงร่มชูชีพให้ตกเร็วขึ้นได้!"), Color(1.0, 0.90, 0.42))
		hud.refresh_world_status()
	return holder


func pop_airship_crate_parachute(crate_nd: Node3D, shooter_id: int = -1) -> bool:
	if not is_instance_valid(crate_nd) or not crate_nd.has_meta("airship_parachute_crate"):
		return false
	if bool(crate_nd.get_meta("is_landed", false)) or bool(crate_nd.get_meta("is_opened", false)) or bool(crate_nd.get_meta("parachute_popped", false)):
		return false
	var cid := int(crate_nd.get_meta("crate_id", -1))
	_apply_pop_airship_parachute_local(crate_nd, shooter_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_pop_airship_parachute.rpc(cid, shooter_id)
	return true


func _apply_pop_airship_parachute_local(crate_nd: Node3D, shooter_id: int) -> void:
	if not is_instance_valid(crate_nd):
		return
	crate_nd.set_meta("parachute_popped", true)
	crate_nd.set_meta("fall_speed", AIRSHIP_CRATE_FAST_FALL_SPEED)
	var canopy: Node3D = crate_nd.get_meta("canopy_node", null) as Node3D
	if not is_instance_valid(canopy):
		canopy = crate_nd.find_child("ParachuteCanopy", true, false) as Node3D
	if is_instance_valid(canopy):
		canopy.visible = false
	var lbl := crate_nd.get_node_or_null("CrateLabel") as Label3D
	if is_instance_valid(lbl):
		lbl.text = GameConfig.tr_keyed("⚡ Supply Crate Fast-Dropping! (-18 m/s)", "⚡ กล่องเสบียงร่วงด่วน! (-18 ม./วิ)")
		lbl.position.y = 2.6
	airship_parachutes_shot += 1
	var pop_pos := crate_nd.global_position + Vector3(0.0, 3.2, 0.0)
	spawn_vfx_burst(pop_pos, Color(1.0, 0.42, 0.28), 2.0)
	AudioManager.play_sfx_3d("crit_hit", pop_pos, -1.5)
	if local_player != null and shooter_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🎯 Parachute Shot Down! Crate dropping 3x faster!", "🎯 ยิงร่มชูชีพขาด! กล่องเสบียงร่วงเร็วขึ้น 3 เท่า!"), Color(1.0, 0.86, 0.28))


func _update_airship_crates(delta: float) -> void:
	if airship_crates.is_empty():
		return
	var t_now := Time.get_ticks_msec() * 0.001
	var kept: Array = []
	for cr_raw in airship_crates:
		if not (cr_raw is Node3D) or not is_instance_valid(cr_raw):
			continue
		var cr := cr_raw as Node3D
		kept.append(cr)
		if bool(cr.get_meta("is_opened", false)):
			continue
		if bool(cr.get_meta("is_landed", false)):
			continue
		var fspd := float(cr.get_meta("fall_speed", AIRSHIP_CRATE_NORMAL_FALL_SPEED))
		var target_y := float(cr.get_meta("target_y", 0.0))
		var cid := int(cr.get_meta("crate_id", 0))
		cr.position.y -= fspd * delta
		if bool(cr.get_meta("parachute_popped", false)):
			cr.rotation.z = 0.0
			cr.rotation.y += delta * 2.4
		else:
			cr.rotation.z = sin(t_now * 2.2 + float(cid)) * 0.08
		if cr.position.y <= target_y:
			cr.position.y = target_y
			cr.rotation.z = 0.0
			cr.set_meta("is_landed", true)
			var canopy: Node3D = cr.get_meta("canopy_node", null) as Node3D
			if not is_instance_valid(canopy):
				canopy = cr.find_child("ParachuteCanopy", true, false) as Node3D
			if is_instance_valid(canopy):
				canopy.visible = false
			# Shrink collider down to exact 1.2x1.0x1.2 crate body on touchdown
			var cs := cr.get_node_or_null("AirshipCrateCollider/CrateShape") as CollisionShape3D
			if is_instance_valid(cs) and cs.shape is BoxShape3D:
				(cs.shape as BoxShape3D).size = Vector3(1.2, 1.0, 1.2)
				cs.position = Vector3(0.0, 0.5, 0.0)
			var lbl := cr.get_node_or_null("CrateLabel") as Label3D
			if is_instance_valid(lbl):
				lbl.text = GameConfig.tr_keyed("🎁 Airship Supply Crate [E]", "🎁 กล่องเสบียงเรือเหาะ [E]")
				lbl.position.y = 2.5
			spawn_aoe_ring(cr.global_position + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.86, 0.28), 5.2)
			spawn_vfx_burst(cr.global_position + Vector3(0.0, 0.9, 0.0), Color(1.0, 0.88, 0.36), 2.2)
			AudioManager.play_sfx_3d("parachute_crate_land", cr.global_position, -1.0)
			if hud != null:
				hud.refresh_world_status()
	airship_crates = kept


func try_open_airship_crate(actor_id: int, crate_id: int) -> bool:
	if crate_id < 0:
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_open_airship_crate.rpc_id(1, actor_id, crate_id)
		return true
	var cr := _find_airship_crate_by_id(crate_id)
	if not is_instance_valid(cr):
		return false
	if not bool(cr.get_meta("is_landed", false)) or bool(cr.get_meta("is_opened", false)):
		return false
	var actor: Combatant = combatants.get(actor_id) as Combatant
	var aname := actor.display_name if is_instance_valid(actor) else "Hero"
	var actor_class := actor.class_id if is_instance_valid(actor) else String(CLASS_KEYS[randi() % CLASS_KEYS.size()])
	var base := cr.global_position

	_apply_crate_opened_local(crate_id, aname)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_crate_opened.rpc(crate_id, aname)

	# Grant +85 Shards + 2 Potions (1 HP + 1 Armor) + Epic/Mythic weapon pickup!
	var weapon_rar := 3 if ((is_instance_valid(actor) and actor.weapon_rarity >= 2) or randf() < 0.60) else 2
	if is_instance_valid(actor):
		var gained_s := actor.add_shards(85)
		actor.hp_potions = mini(5, actor.hp_potions + 1)
		actor.armor_potions = mini(5, actor.armor_potions + 1)
		actor.add_overcharge(20.0, "airship_crate")
		actor.sync_inventory_now()
		if local_player != null and actor.entity_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🚢 Airship Supply Crate Opened! +%d Shards • +2 Pots • %s Weapon!", "🚢 เปิดกล่องเสบียงเรือเหาะ! +%d Shards • +2 ยา • อาวุธ %s!") % [gained_s, "Mythic" if weapon_rar == 3 else "Epic"], Color(1.0, 0.90, 0.36))
	_spawn_pickup_authority(base + Vector3(1.3, 0.0, 0.6), "weapon", actor.get_weapon_class() if is_instance_valid(actor) else actor_class, weapon_rar, 0)
	_spawn_pickup_authority(base + Vector3(-1.3, 0.0, 0.6), "ability_upgrade", actor_class, weapon_rar, 1)
	# Round 57: Opening an Airship Parachute Crate always drops a Golden Vault Key!
	spawn_vault_key_pickup(base + Vector3(0.0, 0.2, -1.6))
	advance_royal_contract(actor_id, "loot_chests", 1.0)
	return true


func _apply_crate_opened_local(crate_id: int, actor_name: String) -> void:
	var cr := _find_airship_crate_by_id(crate_id)
	if is_instance_valid(cr):
		cr.set_meta("is_opened", true)
		cr.visible = false
		var sb := cr.get_node_or_null("AirshipCrateCollider") as StaticBody3D
		if is_instance_valid(sb):
			sb.collision_layer = 0
			sb.collision_mask = 0
		spawn_aoe_ring(cr.global_position + Vector3(0.0, 0.18, 0.0), Color(1.0, 0.88, 0.32), 5.6)
		spawn_vfx_burst(cr.global_position + Vector3(0.0, 1.1, 0.0), Color(1.0, 0.90, 0.42), 2.5)
		AudioManager.play_sfx_3d("chest_open", cr.global_position, -1.0)
	airship_crates_opened += 1
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("🚢 %s opened a Royal Airship Supply Crate! (Epic/Mythic + %d Shards + 2 Pots)", "🚢 %s เปิดกล่องเสบียงเรือเหาะหลวง! (Epic/Mythic + %d Shards + 2 ยา)") % [actor_name, maxi(1, int(round(85.0 * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))], Color(1.0, 0.90, 0.42))
		hud.refresh_world_status()


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_airship_crate(crate_id: int, start_pos: Vector3, ground_y: float) -> void:
	_spawn_airship_crate_local(crate_id, start_pos, ground_y)


@rpc("authority", "call_remote", "reliable")
func _rpc_pop_airship_parachute(crate_id: int, shooter_id: int) -> void:
	var cr := _find_airship_crate_by_id(crate_id)
	if is_instance_valid(cr):
		_apply_pop_airship_parachute_local(cr, shooter_id)


@rpc("any_peer", "reliable")
func _rpc_request_open_airship_crate(actor_id: int, crate_id: int) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		try_open_airship_crate(actor_id, crate_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_crate_opened(crate_id: int, actor_name: String) -> void:
	_apply_crate_opened_local(crate_id, actor_name)


# --- DYNAMIC HOT-ZONE GOLDEN FORGE ---

func init_hot_zone_for_seed(seed_val: int) -> int:
	var poi_count := GameConfig.POI_LOCATIONS.size()
	if poi_count <= 0:
		hot_zone_poi_idx = 0
		return 0
	# Deterministic uniform 0..4 selection (bijective mod 5 since gcd(7,5)==1)
	var chosen_idx := posmod(absi(int(seed_val) * 7 + 3), poi_count)
	_apply_hot_zone_local(chosen_idx)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_hot_zone.rpc(chosen_idx)
	return hot_zone_poi_idx


func _apply_hot_zone_local(idx: int) -> void:
	var poi_count := GameConfig.POI_LOCATIONS.size()
	hot_zone_poi_idx = clampi(idx, 0, maxi(0, poi_count - 1))
	if world_builder != null and world_builder.has_method("set_hot_zone_poi_visual"):
		world_builder.call("set_hot_zone_poi_visual", hot_zone_poi_idx)
	elif world_builder != null:
		for fi in range(world_builder.forges.size()):
			var fg: ForgeStation = world_builder.forges[fi] as ForgeStation
			if is_instance_valid(fg):
				fg.is_hot_zone_forge = (fi == hot_zone_poi_idx)
	if hud != null:
		hud.refresh_world_status()


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_hot_zone(idx: int) -> void:
	_apply_hot_zone_local(idx)


func get_hot_zone_poi() -> Dictionary:
	if hot_zone_poi_idx < 0 or hot_zone_poi_idx >= GameConfig.POI_LOCATIONS.size():
		return {}
	var out: Dictionary = (GameConfig.POI_LOCATIONS[hot_zone_poi_idx] as Dictionary).duplicate()
	out["idx"] = hot_zone_poi_idx
	return out


func is_pos_in_hot_zone(pos: Vector3) -> bool:
	var hz := get_hot_zone_poi()
	if hz.is_empty():
		return false
	var hpos: Vector3 = hz["pos"]
	return Vector2(pos.x, pos.z).distance_to(Vector2(hpos.x, hpos.z)) <= HOT_ZONE_RADIUS


func get_chest_shard_mult_at(pos: Vector3) -> float:
	return HOT_ZONE_SHARD_BONUS_MULT if is_pos_in_hot_zone(pos) else 1.0


# --- INTERACTIVE GUILD BOUNTY HUNT CONTRACTS (delegated to ContractAndForgeService) ---

func can_accept_bounty_contract(hunter: Combatant) -> bool:
	return _cfs().can_accept_bounty_contract(hunter)


func try_accept_bounty_contract(hunter: Combatant) -> bool:
	return _cfs().try_accept_bounty_contract(hunter)


func _update_active_bounties(delta: float) -> void:
	_cfs().update_active_bounties(delta)


func _resolve_bounties_on_elimination_authority(victim: Combatant, killer_id: int) -> void:
	_cfs().resolve_bounties_on_elimination_authority(victim, killer_id)


func _apply_bounty_sync_local(hunter_id: int, target_id: int, time_left: float, event_kind: String, extra_name: String = "") -> void:
	_cfs().apply_bounty_sync_local(hunter_id, target_id, time_left, event_kind, extra_name)


@rpc("any_peer", "reliable")
func _rpc_request_accept_bounty(hunter_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(hunter_id):
		return
	var hunter: Combatant = combatants.get(hunter_id) as Combatant
	if is_instance_valid(hunter):
		try_accept_bounty_contract(hunter)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_bounty(hunter_id: int, target_id: int, time_left: float, event_kind: String, extra_name: String = "") -> void:
	_cfs().apply_bounty_sync_local(hunter_id, target_id, time_left, event_kind, extra_name)


func get_active_bounty_info(actor_id: int) -> Dictionary:
	return _cfs().get_active_bounty_info(actor_id)


# --- LAPUTA BRASS WIND-RING LAUNCHER PADS & SPIRIT LANTERN TOTEM ---

func try_trigger_gale_ring_pad(c: Combatant, pad_node: Node3D = null) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_gale_ring_cds.get(c.entity_id, 0.0)) > 0.0:
		return false
	var chosen: Node3D = pad_node
	if not is_instance_valid(chosen) and "gale_ring_pads" in world_builder:
		for gpad in world_builder.gale_ring_pads:
			if not is_instance_valid(gpad):
				continue
			var d_xz := Vector2(c.global_position.x - gpad.global_position.x, c.global_position.z - gpad.global_position.z).length()
			var d_y := absf(c.global_position.y - gpad.global_position.y)
			if d_xz <= 3.2 and d_y <= 2.8:
				chosen = gpad
				break
	if not is_instance_valid(chosen):
		return false
	if c.global_position.distance_to(chosen.global_position) > 7.0:
		return false

	_gale_ring_cds[c.entity_id] = 4.5
	gale_ring_launches += 1
	if c.has_method("launch_glider_updraft"):
		c.call("launch_glider_updraft", 24.0)
	else:
		c.velocity.y = 24.0
		if "is_gliding" in c:
			c.set("is_gliding", true)
	var ppos := chosen.global_position
	var gr_src: String = "gr_%d" % (world_builder.gale_ring_pads.find(chosen) if "gale_ring_pads" in world_builder else 0)
	_apply_wind_momentum_authority(c, gr_src, ppos)
	_play_gale_ring_pad_fx(ppos, c.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_gale_ring_pad_fx.rpc(ppos, c.entity_id)
	return true


func _play_gale_ring_pad_fx(pos: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("wind_boost", pos + Vector3(0.0, 1.2, 0.0), -0.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.40, 0.0), Color(0.42, 0.96, 1.0), 5.0)
	spawn_aoe_ring(pos + Vector3(0.0, 1.80, 0.0), Color(1.0, 0.88, 0.38), 3.6)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.4, 0.0), Color(0.56, 0.98, 1.0), 16, 3.2, 5.2, 1.25)
	if local_player != null and local_player.entity_id == target_id and hud != null and hud.has_method("push_combat_popup"):
		var gr_msg: String = "🌪️ Gale-Ring Updraft Launch (Wind Glider)!" if GameConfig.ui_language == "en" else "🌪️ แท่นวงแหวนสายลมส่งทะยานขึ้นฟ้า (Wind Glider)!"
		hud.call("push_combat_popup", gr_msg, Color(0.52, 0.98, 1.0))


@rpc("any_peer", "reliable")
func _rpc_request_gale_ring_pad(actor_id: int, pad_idx: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id) or world_builder == null or not ("gale_ring_pads" in world_builder):
		return
	if pad_idx < 0 or pad_idx >= world_builder.gale_ring_pads.size():
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	var gpad: Node3D = world_builder.gale_ring_pads[pad_idx]
	if is_instance_valid(actor) and is_instance_valid(gpad):
		try_trigger_gale_ring_pad(actor, gpad)


@rpc("authority", "call_remote", "unreliable")
func _rpc_gale_ring_pad_fx(pos: Vector3, target_id: int) -> void:
	_play_gale_ring_pad_fx(pos, target_id)


# --- AAA 2F OVERHAUL: LIVE BALCONY WIND-LEAP UPDRAFT LAUNCHPAD (ALL 20 ENTERABLE BALCONIES!) ---

func get_nearby_balcony_leap_ring(c: Combatant) -> Node3D:
	if world_builder == null or not is_instance_valid(c):
		return null
	if c.life_state != Combatant.LifeState.HUMAN or c.is_gliding:
		return null
	if float(_balcony_leap_cds.get(c.entity_id, 0.0)) > 0.0:
		return null
	if not ("_balcony_leap_rings" in world_builder):
		return null
	for bnode in world_builder._balcony_leap_rings:
		if not is_instance_valid(bnode):
			continue
		var bp: Vector3 = (bnode as Node3D).global_position
		var d_xz := Vector2(c.global_position.x - bp.x, c.global_position.z - bp.z).length()
		var d_y := absf(c.global_position.y - bp.y)
		if d_xz <= BALCONY_LEAP_INTERACT_RADIUS and d_y <= 1.65:
			return bnode as Node3D
	return null


func try_trigger_balcony_wind_leap(c: Combatant, ring_node: Node3D = null, launch_dir_override: Vector3 = Vector3.ZERO) -> bool:
	if world_builder == null or not is_instance_valid(c):
		return false
	if c.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_balcony_leap_cds.get(c.entity_id, 0.0)) > 0.0:
		return false
	var chosen: Node3D = ring_node
	if not is_instance_valid(chosen) and "_balcony_leap_rings" in world_builder:
		for bnode in world_builder._balcony_leap_rings:
			if not is_instance_valid(bnode):
				continue
			var bp: Vector3 = (bnode as Node3D).global_position
			var d_xz := Vector2(c.global_position.x - bp.x, c.global_position.z - bp.z).length()
			var d_y := absf(c.global_position.y - bp.y)
			if d_xz <= 2.4 and d_y <= 2.4:
				chosen = bnode as Node3D
				break
	if not is_instance_valid(chosen):
		return false
	if c.global_position.distance_to(chosen.global_position) > 5.5:
		return false
	# Round 75: Launch in player's intentional look yaw direction (or override) instead of fixed building.basis.z!
	var out_dir := Vector3(launch_dir_override.x, 0.0, launch_dir_override.z)
	if out_dir.length_squared() < 0.01 and c.has_method("get_camera_yaw"):
		var cy: float = float(c.call("get_camera_yaw"))
		out_dir = Vector3(-sin(cy), 0.0, -cos(cy))
	if out_dir.length_squared() < 0.01:
		out_dir = Vector3(sin(c._visual_yaw), 0.0, cos(c._visual_yaw))
	if out_dir.length_squared() < 0.01:
		var pnd := chosen.get_parent() as Node3D
		if is_instance_valid(pnd):
			out_dir = pnd.global_transform.basis.z
			out_dir.y = 0.0
	out_dir = out_dir.normalized()

	_balcony_leap_cds[c.entity_id] = 4.0
	balcony_leaps_triggered += 1
	if c.has_method("launch_balcony_wind_leap"):
		c.call("launch_balcony_wind_leap", out_dir, 21.5, 12.5)
	else:
		c.launch_glider_updraft(21.5)
	var bpos := chosen.global_position
	_play_balcony_wind_leap_fx(bpos, c.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_balcony_wind_leap_fx.rpc(bpos, c.entity_id)
	return true


func _play_balcony_wind_leap_fx(pos: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("balcony_wind_leap", pos + Vector3(0.0, 0.8, 0.0), -0.5)
	AudioManager.play_sfx_3d("balcony_wind_chime", pos + Vector3(0.0, 1.0, 0.0), -3.5)
	AudioManager.play_sfx_3d("slide_jump_vault", pos + Vector3(0.0, 0.6, 0.0), -3.0)
	spawn_aoe_ring(pos + Vector3(0.0, 0.20, 0.0), Color(0.46, 0.98, 1.0), 4.0)
	spawn_aoe_ring(pos + Vector3(0.0, 1.35, 0.0), Color(1.0, 0.90, 0.42), 2.8)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 0.9, 0.0), Color(0.58, 0.98, 1.0), 14, 2.6, 4.6, 1.05)
	if local_player != null and local_player.entity_id == target_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🌀 Balcony Wind-Leap! Glider Launched (+20% Empowered Strike)", "🌀 แท่นลมระเบียงส่งร่อนตามมุมกล้อง! (+20% Empowered Strike)"), Color(0.56, 0.98, 1.0))


@rpc("authority", "call_remote", "unreliable")
func _rpc_balcony_wind_leap_fx(pos: Vector3, target_id: int) -> void:
	_play_balcony_wind_leap_fx(pos, target_id)


func spawn_spirit_lantern_at(pos: Vector3, owner_team: int = 0, aura_radius: float = 1.24) -> Node3D:
	if world_builder != null and world_builder.has_method("spawn_spirit_lantern_at"):
		return world_builder.call("spawn_spirit_lantern_at", pos, owner_team, aura_radius) as Node3D
	return null


# --- ROUND 56: ACTIVE BLUE CHICKEN STAR-EGG BOMBS ---

func spawn_chicken_egg_bomb(owner: Combatant, pos: Vector3) -> Node3D:
	return _build_chicken_egg_bomb_node(owner, pos, false)


func spawn_chicken_egg_bomb_visual_only(owner: Combatant, pos: Vector3) -> Node3D:
	return _build_chicken_egg_bomb_node(owner, pos, true)


func _build_chicken_egg_bomb_node(owner: Combatant, pos: Vector3, visual_only: bool) -> Node3D:
	var egg := Node3D.new()
	egg.name = "ChickenStarEggBomb"
	egg.position = pos
	egg.set_meta("chicken_egg_bomb", true)
	egg.set_meta("owner_id", owner.entity_id if is_instance_valid(owner) else 0)
	egg.set_meta("owner_team", owner.team_id if is_instance_valid(owner) else -1)
	egg.set_meta("fuse_left", Combatant.CHICKEN_EGG_FUSE)
	egg.set_meta("exploded", false)
	egg.set_meta("visual_only", visual_only)

	# Warm cream Ghibli egg body (explicit StandardMaterial3D, NULL_MAT=0!)
	var egg_m := SphereMesh.new()
	egg_m.radius = 0.24
	egg_m.height = 0.54
	egg_m.radial_segments = 16
	egg_m.rings = 10
	var egg_mat := StandardMaterial3D.new()
	egg_mat.albedo_color = Color(1.0, 0.96, 0.84)
	egg_mat.emission_enabled = true
	egg_mat.emission = Color(1.0, 0.88, 0.48)
	egg_mat.emission_energy_multiplier = 0.72
	egg_mat.roughness = 0.32
	egg_mat.metallic = 0.05
	egg_m.material = egg_mat
	var egg_mi := MeshInstance3D.new()
	egg_mi.name = "StarEggBody"
	egg_mi.mesh = egg_m
	egg_mi.material_override = egg_mat
	egg_mi.position = Vector3(0.0, 0.30, 0.0)
	egg_mi.scale = Vector3(1.0, 1.24, 1.0)
	egg_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	egg.add_child(egg_mi)

	# Luminous golden star ring orbiting the Star-Egg
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 0.24
	ring_m.outer_radius = 0.31
	ring_m.rings = 18
	ring_m.ring_segments = 10
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.34)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.84, 0.26)
	ring_mat.emission_energy_multiplier = 2.0
	ring_mat.roughness = 0.24
	ring_mat.metallic = 0.45
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "StarEggGoldRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, 0.32, 0.0)
	ring_mi.rotation_degrees = Vector3(18.0, 0.0, 14.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	egg.add_child(ring_mi)

	# Cute golden star crest finial atop the egg
	var crest_m := BoxMesh.new()
	crest_m.size = Vector3(0.14, 0.14, 0.14)
	var crest_mat := StandardMaterial3D.new()
	crest_mat.albedo_color = Color(1.0, 0.92, 0.44)
	crest_mat.emission_enabled = true
	crest_mat.emission = Color(1.0, 0.86, 0.30)
	crest_mat.emission_energy_multiplier = 2.4
	crest_mat.roughness = 0.20
	crest_m.material = crest_mat
	var crest_mi := MeshInstance3D.new()
	crest_mi.name = "StarEggCrest"
	crest_mi.mesh = crest_m
	crest_mi.material_override = crest_mat
	crest_mi.position = Vector3(0.0, 0.65, 0.0)
	crest_mi.rotation_degrees = Vector3(45.0, 0.0, 45.0)
	crest_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	egg.add_child(crest_mi)

	# Soft pastel ground telegraph ring showing the 4.5m blast zone
	var tele_m := TorusMesh.new()
	tele_m.inner_radius = 0.88
	tele_m.outer_radius = 1.0
	tele_m.rings = 24
	tele_m.ring_segments = 8
	var tele_mat := StandardMaterial3D.new()
	tele_mat.albedo_color = Color(1.0, 0.86, 0.38, 0.58)
	tele_mat.emission_enabled = true
	tele_mat.emission = Color(0.54, 0.92, 1.0)
	tele_mat.emission_energy_multiplier = 1.5
	tele_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tele_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	tele_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tele_m.material = tele_mat
	var tele_mi := MeshInstance3D.new()
	tele_mi.name = "StarEggTelegraphRing"
	tele_mi.mesh = tele_m
	tele_mi.material_override = tele_mat
	tele_mi.position = Vector3(0.0, 0.08, 0.0)
	tele_mi.scale = Vector3(0.85, 0.14, 0.85)
	tele_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	egg.add_child(tele_mi)

	# Pulsing warm golden OmniLight3D
	var light := OmniLight3D.new()
	light.name = "StarEggLight"
	light.position = Vector3(0.0, 0.45, 0.0)
	light.light_color = Color(1.0, 0.90, 0.48)
	light.light_energy = 2.4
	light.omni_range = 5.5
	light.shadow_enabled = false
	egg.add_child(light)

	add_child(egg)
	active_chicken_eggs.append(egg)
	return egg


func _update_chicken_eggs(delta: float) -> void:
	if active_chicken_eggs.is_empty():
		return
	var idx: int = active_chicken_eggs.size() - 1
	while idx >= 0:
		var raw_egg: Variant = active_chicken_eggs[idx]
		if not (raw_egg is Node3D) or not is_instance_valid(raw_egg):
			active_chicken_eggs.remove_at(idx)
			idx -= 1
			continue
		var egg := raw_egg as Node3D
		if bool(egg.get_meta("exploded", false)):
			active_chicken_eggs.remove_at(idx)
			idx -= 1
			continue
		var fuse_left: float = float(egg.get_meta("fuse_left", 0.0)) - delta
		egg.set_meta("fuse_left", maxf(0.0, fuse_left))
		var prog: float = clampf(1.0 - (maxf(0.0, fuse_left) / maxf(0.05, Combatant.CHICKEN_EGG_FUSE)), 0.0, 1.0)
		var pulse_wave: float = sin(prog * PI * 6.0)
		var body_mi := egg.get_node_or_null("StarEggBody") as MeshInstance3D
		if body_mi != null:
			var sc_b: float = 1.0 + prog * 0.24 + pulse_wave * 0.07
			body_mi.scale = Vector3(sc_b, sc_b * 1.24, sc_b)
		var ring_mi := egg.get_node_or_null("StarEggGoldRing") as MeshInstance3D
		if ring_mi != null:
			ring_mi.rotate_y(delta * (5.5 + prog * 8.0))
		var crest_mi := egg.get_node_or_null("StarEggCrest") as MeshInstance3D
		if crest_mi != null:
			crest_mi.rotate_y(delta * 7.5)
		var tele_mi := egg.get_node_or_null("StarEggTelegraphRing") as MeshInstance3D
		if tele_mi != null:
			var r_now: float = lerpf(0.85, Combatant.CHICKEN_EGG_RADIUS, prog)
			tele_mi.scale = Vector3(r_now, 0.14, r_now)
		var light := egg.get_node_or_null("StarEggLight") as OmniLight3D
		if light != null:
			light.light_energy = 2.0 + prog * 2.6 + absf(pulse_wave) * 1.1

		if fuse_left <= 0.0:
			if bool(egg.get_meta("visual_only", false)):
				egg.set_meta("exploded", true)
				active_chicken_eggs.remove_at(idx)
				egg.queue_free()
			else:
				detonate_chicken_egg_bomb(egg)
		idx -= 1


func detonate_chicken_egg_bomb(egg_node: Node3D) -> int:
	if not is_instance_valid(egg_node) or bool(egg_node.get_meta("exploded", false)):
		return 0
	egg_node.set_meta("exploded", true)
	var arr_idx: int = active_chicken_eggs.find(egg_node)
	if arr_idx >= 0:
		active_chicken_eggs.remove_at(arr_idx)

	var pos: Vector3 = egg_node.global_position
	var owner_id: int = int(egg_node.get_meta("owner_id", 0))
	var owner: Combatant = combatants.get(owner_id) as Combatant
	var owner_team: int = owner.team_id if is_instance_valid(owner) else int(egg_node.get_meta("owner_team", -1))

	_play_chicken_egg_detonate_fx_local(pos)
	if NetworkManager.is_networked and multiplayer.is_server() and is_instance_valid(owner):
		owner._rpc_detonate_chicken_egg_fx.rpc(pos)

	var is_host: bool = (not NetworkManager.is_networked) or multiplayer.is_server()
	var hits: int = 0
	if is_host:
		var hit_chicken: bool = false
		for c_raw in combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var target := c_raw as Combatant
			if target == owner or target.team_id == owner_team or not target.is_alive():
				continue
			var to_t: Vector3 = target.global_position - pos
			var dist_h: float = Vector2(to_t.x, to_t.z).length()
			if dist_h > Combatant.CHICKEN_EGG_RADIUS or absf(to_t.y) > 3.2:
				continue
			var push_dir := Vector3(to_t.x, 0.0, to_t.z)
			push_dir = push_dir.normalized() if push_dir.length_squared() > 0.001 else Vector3(1.0, 0.0, 0.0)
			var kb_vec: Vector3 = push_dir * Combatant.CHICKEN_EGG_KNOCKBACK
			hit_chicken = hit_chicken or (target.life_state == Combatant.LifeState.CHICKEN)
			target.apply_damage_authority(Combatant.CHICKEN_EGG_DAMAGE, owner_id, target.global_position + Vector3(0.0, 1.05, 0.0), kb_vec, false, false)
			if target.is_alive():
				target.apply_feather_dazzle(1.8)
			hits += 1

		if hits > 0:
			if owner_id > 0:
				_send_hit_feedback(owner_id, hit_chicken, false)
			if is_instance_valid(owner) and owner.life_state == Combatant.LifeState.CHICKEN and owner._chicken_revive_bonuses_used < Combatant.CHICKEN_MAX_REVIVE_BONUSES:
				var prev_ct: float = owner.chicken_timer
				owner.chicken_timer = minf(owner.chicken_timer, maxf(Combatant.CHICKEN_CLUTCH_SHAVE_FLOOR, owner.chicken_timer - Combatant.CHICKEN_EGG_REVIVE_BONUS))
				owner._chicken_revive_bonuses_used += 1
				var shaved: float = maxf(0.0, prev_ct - owner.chicken_timer)
				if shaved > 0.01:
					AudioManager.play_sfx_3d("chicken_clutch_shave_chime", owner.global_position + Vector3(0.0, 0.7, 0.0), -1.5)
					if owner == local_player and hud != null and hud.has_method("push_combat_popup"):
						hud.call("push_combat_popup", GameConfig.tr_keyed("🥚 Star-Egg Pop! Faster Revive -%.1fs (%d/%d)", "🥚 ไข่ดาวระเบิดขน! ฟื้นร่างไวขึ้น -%.1f วิ (%d/%d)") % [shaved, owner._chicken_revive_bonuses_used, Combatant.CHICKEN_MAX_REVIVE_BONUSES], Color(1.0, 0.90, 0.42))
				if NetworkManager.is_networked and multiplayer.is_server():
					owner._rpc_sync_life_state.rpc(owner.life_state, owner.hp, owner.armor, owner.chicken_hp, owner.chicken_timer, owner.cluck_count)
				owner.emit_signal("stats_changed", owner)

	egg_node.queue_free()
	return hits


func _play_chicken_egg_detonate_fx_local(pos: Vector3) -> void:
	AudioManager.play_sfx_3d("chicken_egg_burst", pos + Vector3(0.0, 0.5, 0.0), -0.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.88, 0.42), Combatant.CHICKEN_EGG_RADIUS)
	spawn_vfx_burst(pos + Vector3(0.0, 0.65, 0.0), Color(0.54, 0.92, 1.0), 1.45)
	if not is_inside_tree():
		return
	var fx_root := Node3D.new()
	fx_root.name = "ChickenEggBurstFX"
	fx_root.position = pos + Vector3(0.0, 0.45, 0.0)

	# Central pastel starburst core (explicit StandardMaterial3D, NULL_MAT=0!)
	var core_m := SphereMesh.new()
	core_m.radius = 0.55
	core_m.height = 1.10
	core_m.radial_segments = 14
	core_m.rings = 8
	var core_mat := StandardMaterial3D.new()
	core_mat.albedo_color = Color(1.0, 0.95, 0.66, 0.92)
	core_mat.emission_enabled = true
	core_mat.emission = Color(1.0, 0.88, 0.36)
	core_mat.emission_energy_multiplier = 2.4
	core_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	core_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	core_m.material = core_mat
	var core_mi := MeshInstance3D.new()
	core_mi.name = "EggStarburstCore"
	core_mi.mesh = core_m
	core_mi.material_override = core_mat
	core_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(core_mi)

	# Expanding pastel sky-gold feather ring torus
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 0.72
	ring_m.outer_radius = 1.0
	ring_m.rings = 20
	ring_m.ring_segments = 10
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(0.54, 0.92, 1.0, 0.88)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(0.62, 0.95, 1.0)
	ring_mat.emission_energy_multiplier = 2.1
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "EggFeatherRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.scale = Vector3(0.6, 0.28, 0.6)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	# 8 pastel sky / cream / gold radial dazzle feathers
	var feather_nodes: Array[MeshInstance3D] = []
	var feather_mats: Array[StandardMaterial3D] = []
	var feather_ends: Array[Vector3] = []
	var palette: Array[Color] = [
		Color(0.48, 0.92, 1.0, 0.95),
		Color(1.0, 0.92, 0.48, 0.95),
		Color(1.0, 0.98, 0.90, 0.95),
		Color(1.0, 0.78, 0.88, 0.95)
	]
	for i in range(8):
		var fcol: Color = palette[i % palette.size()]
		var fm := SphereMesh.new()
		fm.radius = 0.11
		fm.height = 0.22
		fm.radial_segments = 8
		fm.rings = 4
		var fmat := StandardMaterial3D.new()
		fmat.albedo_color = fcol
		fmat.emission_enabled = true
		fmat.emission = fcol
		fmat.emission_energy_multiplier = 1.65
		fmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		fmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		fm.material = fmat
		var fmi := MeshInstance3D.new()
		fmi.name = "EggFeather_%d" % i
		fmi.mesh = fm
		fmi.material_override = fmat
		fmi.scale = Vector3(1.65, 0.45, 0.75)
		fmi.rotation_degrees = Vector3(randf_range(-30.0, 30.0), float(i) * 45.0, randf_range(-40.0, 40.0))
		fmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(fmi)
		var ang: float = (TAU * float(i)) / 8.0
		feather_nodes.append(fmi)
		feather_mats.append(fmat)
		feather_ends.append(Vector3(cos(ang) * Combatant.CHICKEN_EGG_RADIUS * 0.85, randf_range(0.55, 1.65), sin(ang) * Combatant.CHICKEN_EGG_RADIUS * 0.85))

	add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(core_mi, "scale", Vector3.ONE * 3.1, 0.34).set_ease(Tween.EASE_OUT)
	tw.tween_property(core_mat, "albedo_color:a", 0.0, 0.36)
	tw.tween_property(ring_mi, "scale", Vector3(Combatant.CHICKEN_EGG_RADIUS, 0.22, Combatant.CHICKEN_EGG_RADIUS), 0.40).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.42)
	for i in range(feather_nodes.size()):
		tw.tween_property(feather_nodes[i], "position", feather_ends[i], 0.52).set_ease(Tween.EASE_OUT)
		tw.tween_property(feather_nodes[i], "rotation_degrees:y", feather_nodes[i].rotation_degrees.y + 220.0, 0.52)
		tw.tween_property(feather_nodes[i], "scale", Vector3.ONE * 0.16, 0.52)
		tw.tween_property(feather_mats[i], "albedo_color:a", 0.0, 0.52)
	tw.chain().tween_callback(fx_root.queue_free)


# --- ROUND 57: SKY-CABLE ZIPLINES, ANCIENT SPIRIT VAULTS & GOLDEN VAULT KEYS ---

func _find_nearby_zipline_at_pos(pos: Vector3, actor: Combatant = null) -> Dictionary:
	if world_builder == null or not ("zipline_routes" in world_builder):
		return {"valid": false, "prompt": ""}
	if is_instance_valid(actor):
		if actor.is_ziplining or actor.zipline_cd > 0.0:
			return {"valid": false, "prompt": ""}
		if actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
			return {"valid": false, "prompt": ""}

	var routes: Array = world_builder.zipline_routes
	var best_dist: float = Combatant.ZIPLINE_BOARD_RADIUS + 0.01
	var best_info: Dictionary = {"valid": false, "prompt": ""}
	var eye_pos: Vector3 = pos + Vector3(0.0, 1.35, 0.0)

	for r_idx in range(routes.size()):
		var rt: Dictionary = routes[r_idx]
		var start_w: Vector3 = rt.get("start_world", Vector3.ZERO)
		var end_w: Vector3 = rt.get("end_world", Vector3.ZERO)
		var ta_pos: Vector3 = rt.get("tower_a_pos", start_w)
		var tb_pos: Vector3 = rt.get("tower_b_pos", end_w)
		var r_len: float = maxf(1.0, float(rt.get("length", start_w.distance_to(end_w))))
		var dest_a: String = String(rt.get("dest_a", "Tower A"))
		var dest_b: String = String(rt.get("dest_b", "Tower B"))

		# 1. Ground/Platform boarding near Tower A (boards forward toward Tower B!)
		var d_a_xz: float = Vector2(pos.x - ta_pos.x, pos.z - ta_pos.z).length()
		if d_a_xz <= Combatant.ZIPLINE_BOARD_RADIUS and absf(pos.y - ta_pos.y) <= 28.0 and d_a_xz < best_dist:
			best_dist = d_a_xz
			var dist_m: int = int(round(r_len))
			best_info = {
				"valid": true,
				"route_idx": r_idx,
				"forward": true,
				"start_progress": 0.0,
				"dest_name": dest_b,
				"dist_m": dist_m,
				"dist_to_board": d_a_xz,
				"node": rt.get("tower_a_node"),
				"prompt": "🚠 [E] โหนสายเคเบิลไป %s (%dม.)" % [dest_b, dist_m]
			}

		# 2. Ground/Platform boarding near Tower B (boards backward toward Tower A!)
		var d_b_xz: float = Vector2(pos.x - tb_pos.x, pos.z - tb_pos.z).length()
		if d_b_xz <= Combatant.ZIPLINE_BOARD_RADIUS and absf(pos.y - tb_pos.y) <= 28.0 and d_b_xz < best_dist:
			best_dist = d_b_xz
			var dist_m: int = int(round(r_len))
			best_info = {
				"valid": true,
				"route_idx": r_idx,
				"forward": false,
				"start_progress": 1.0,
				"dest_name": dest_a,
				"dist_m": dist_m,
				"dist_to_board": d_b_xz,
				"node": rt.get("tower_b_node"),
				"prompt": "🚠 [E] โหนสายเคเบิลไป %s (%dม.)" % [dest_a, dist_m]
			}

		# 3. Mid-air cable catch anywhere along the span!
		var ab: Vector3 = end_w - start_w
		var ab_len_sq: float = ab.length_squared()
		if ab_len_sq > 1.0:
			var t_seg: float = clampf((eye_pos - start_w).dot(ab) / ab_len_sq, 0.03, 0.97)
			var closest_pt: Vector3 = start_w + ab * t_seg
			var d_cable: float = eye_pos.distance_to(closest_pt)
			if d_cable <= Combatant.ZIPLINE_BOARD_RADIUS and d_cable < best_dist:
				best_dist = d_cable
				var go_fwd: bool = (t_seg < 0.5)
				if is_instance_valid(actor):
					var look_fwd := Vector3(-sin(actor._aim_yaw), 0.0, -cos(actor._aim_yaw)) if actor.is_local_player else Vector3(sin(actor._visual_yaw), 0.0, cos(actor._visual_yaw))
					var ab_flat := Vector3(ab.x, 0.0, ab.z)
					if ab_flat.length_squared() > 0.01 and look_fwd.length_squared() > 0.01:
						go_fwd = (look_fwd.normalized().dot(ab_flat.normalized()) >= 0.0)
				var rem_frac: float = (1.0 - t_seg) if go_fwd else t_seg
				var rem_m: int = maxi(1, int(round(r_len * rem_frac)))
				var dest_nm: String = dest_b if go_fwd else dest_a
				best_info = {
					"valid": true,
					"route_idx": r_idx,
					"forward": go_fwd,
					"start_progress": t_seg,
					"dest_name": dest_nm,
					"dist_m": rem_m,
					"dist_to_board": d_cable,
					"node": rt.get("tower_a_node") if go_fwd else rt.get("tower_b_node"),
					"prompt": "🚠 [E] โหนสายเคเบิลไป %s (%dม.)" % [dest_nm, rem_m]
				}

	return best_info


func get_nearby_zipline_prompt(player: Combatant) -> Dictionary:
	if not is_instance_valid(player):
		return {"valid": false, "prompt": ""}
	return _find_nearby_zipline_at_pos(player.global_position, player)


func try_interact_zipline(player: Combatant) -> bool:
	if not is_instance_valid(player):
		return false
	var info: Dictionary = get_nearby_zipline_prompt(player)
	if not bool(info.get("valid", false)):
		return false
	var ok: bool = player.try_start_zipline(int(info["route_idx"]), bool(info["forward"]), float(info.get("start_progress", -1.0)))
	if ok:
		zipline_rides_started += 1
	return ok


func spawn_vault_key_pickup(pos: Vector3) -> Node3D:
	var th: float = TerrainMath.get_height(pos.x, pos.z)
	var final_y: float = pos.y if (pos.y > th + 2.2) else th
	var grounded := Vector3(pos.x, final_y, pos.z)
	var node: Node3D = _spawn_vault_key_pickup_local(grounded)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_vault_key.rpc(grounded)
	return node


func _spawn_vault_key_pickup_local(pos: Vector3) -> Node3D:
	var key_idx: int = vault_key_pickups.size()
	var th: float = TerrainMath.get_height(pos.x, pos.z)
	var final_y: float = pos.y if (pos.y > th + 2.2) else th
	var grounded := Vector3(pos.x, final_y, pos.z)

	var holder := Node3D.new()
	holder.name = "GoldenVaultKeyPickup_%d" % key_idx
	holder.position = grounded
	holder.set_meta("vault_key_pickup", true)
	holder.set_meta("collected", false)
	holder.set_meta("key_idx", key_idx)
	holder.set_meta("base_y", final_y)

	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.84, 0.24)
	gold_mat.metallic = 0.82
	gold_mat.roughness = 0.20
	gold_mat.emission_enabled = true
	gold_mat.emission = Color(1.0, 0.78, 0.20)
	gold_mat.emission_energy_multiplier = 0.95

	var gem_mat := StandardMaterial3D.new()
	gem_mat.albedo_color = Color(0.28, 0.98, 0.84)
	gem_mat.emission_enabled = true
	gem_mat.emission = Color(0.24, 0.96, 0.82)
	gem_mat.emission_energy_multiplier = 2.4
	gem_mat.roughness = 0.14

	var visual_pivot := Node3D.new()
	visual_pivot.name = "KeyVisualPivot"
	visual_pivot.position = Vector3(0.0, 0.82, 0.0)
	holder.add_child(visual_pivot)

	var key_path := "res://assets/models/custom/ghibli_golden_vault_key.glb"
	var loaded_glb := false
	if ResourceLoader.exists(key_path):
		var kps: PackedScene = load(key_path)
		if kps != null:
			var kinst := kps.instantiate() as Node3D
			if kinst != null:
				visual_pivot.add_child(kinst)
				if world_builder != null and world_builder.has_method("_ensure_mesh_materials"):
					world_builder.call("_ensure_mesh_materials", kinst, gold_mat)
				loaded_glb = true

	if not loaded_glb:
		var bow_m := TorusMesh.new()
		bow_m.inner_radius = 0.14
		bow_m.outer_radius = 0.24
		bow_m.rings = 16
		bow_m.ring_segments = 8
		bow_m.material = gold_mat
		var bow_mi := MeshInstance3D.new()
		bow_mi.mesh = bow_m
		bow_mi.material_override = gold_mat
		bow_mi.position = Vector3(0.0, 0.24, 0.0)
		bow_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
		visual_pivot.add_child(bow_mi)

		var shaft_m := CylinderMesh.new()
		shaft_m.top_radius = 0.055
		shaft_m.bottom_radius = 0.055
		shaft_m.height = 0.56
		shaft_m.radial_segments = 10
		shaft_m.material = gold_mat
		var shaft_mi := MeshInstance3D.new()
		shaft_mi.mesh = shaft_m
		shaft_mi.material_override = gold_mat
		shaft_mi.position = Vector3(0.0, -0.14, 0.0)
		visual_pivot.add_child(shaft_mi)

		var tooth_m := BoxMesh.new()
		tooth_m.size = Vector3(0.22, 0.12, 0.08)
		tooth_m.material = gold_mat
		var tooth_mi := MeshInstance3D.new()
		tooth_mi.mesh = tooth_m
		tooth_mi.material_override = gold_mat
		tooth_mi.position = Vector3(0.12, -0.32, 0.0)
		visual_pivot.add_child(tooth_mi)

		var gem_m := SphereMesh.new()
		gem_m.radius = 0.10
		gem_m.height = 0.20
		gem_m.radial_segments = 10
		gem_m.rings = 6
		gem_m.material = gem_mat
		var gem_mi := MeshInstance3D.new()
		gem_mi.mesh = gem_m
		gem_mi.material_override = gem_mat
		gem_mi.position = Vector3(0.0, 0.24, 0.0)
		visual_pivot.add_child(gem_mi)

	# Golden beacon ring + subtle upward shimmer pillar (explicit StandardMaterial3D, NULL_MAT=0!)
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.32, 0.84)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.84, 0.24)
	ring_mat.emission_energy_multiplier = 2.4
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 0.72
	ring_m.outer_radius = 0.90
	ring_m.rings = 22
	ring_m.ring_segments = 8
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "VaultKeyBeaconRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, 0.10, 0.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(ring_mi)

	var beam_mat := StandardMaterial3D.new()
	beam_mat.albedo_color = Color(1.0, 0.90, 0.40, 0.20)
	beam_mat.emission_enabled = true
	beam_mat.emission = Color(1.0, 0.86, 0.30)
	beam_mat.emission_energy_multiplier = 1.6
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var beam_m := CylinderMesh.new()
	beam_m.top_radius = 0.16
	beam_m.bottom_radius = 0.42
	beam_m.height = 9.0
	beam_m.radial_segments = 12
	beam_m.material = beam_mat
	var beam_mi := MeshInstance3D.new()
	beam_mi.name = "VaultKeySkyBeam"
	beam_mi.mesh = beam_m
	beam_mi.material_override = beam_mat
	beam_mi.position = Vector3(0.0, 4.5, 0.0)
	beam_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(beam_mi)

	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 1.0, 0.0)
	lgt.light_color = Color(1.0, 0.88, 0.36)
	lgt.light_energy = 3.2
	lgt.omni_range = 10.0
	holder.add_child(lgt)

	var lbl := Label3D.new()
	lbl.text = "🔑 กุญแจห้องนิรภัยวิญญาณ"
	lbl.position = Vector3(0.0, 1.95, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 36
	lbl.pixel_size = 0.0080
	lbl.outline_size = 10
	lbl.modulate = Color(1.0, 0.94, 0.46)
	lbl.outline_modulate = Color(0.14, 0.08, 0.04, 0.95)
	holder.add_child(lbl)

	add_child(holder)
	vault_key_pickups.append(holder)
	return holder


func _update_vault_key_pickups(delta: float) -> void:
	if vault_key_pickups.is_empty():
		return
	var t_now: float = Time.get_ticks_msec() * 0.001
	var is_host: bool = (not NetworkManager.is_networked) or multiplayer.is_server()
	for k_idx in range(vault_key_pickups.size()):
		var k_raw: Variant = vault_key_pickups[k_idx]
		if not (k_raw is Node3D) or not is_instance_valid(k_raw):
			continue
		var k_nd := k_raw as Node3D
		if bool(k_nd.get_meta("collected", false)):
			continue
		var kv := k_nd.get_node_or_null("KeyVisualPivot") as Node3D
		if is_instance_valid(kv):
			kv.rotate_y(delta * 1.95)
			kv.position.y = 0.86 + sin(t_now * 2.6 + float(k_idx) * 1.3) * 0.14
		var kr := k_nd.get_node_or_null("VaultKeyBeaconRing") as Node3D
		if is_instance_valid(kr):
			kr.rotate_y(-delta * 1.4)
			var rs: float = 1.0 + 0.06 * sin(t_now * 3.1 + float(k_idx))
			kr.scale = Vector3(rs, 1.0, rs)

		# Walk-over collection within 2.4m on host/offline!
		if is_host:
			var kpos: Vector3 = k_nd.global_position
			for c_raw in combatants.values():
				var c := c_raw as Combatant
				if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
					continue
				var d_xz: float = Vector2(c.global_position.x - kpos.x, c.global_position.z - kpos.z).length()
				if d_xz <= 2.4 and absf(c.global_position.y - kpos.y) <= 2.6:
					_collect_vault_key_authority(k_idx, c.entity_id)
					break


func _check_vault_key_walkover_authority() -> void:
	for k_idx in range(vault_key_pickups.size()):
		var k_raw: Variant = vault_key_pickups[k_idx]
		if not (k_raw is Node3D) or not is_instance_valid(k_raw):
			continue
		var k_nd := k_raw as Node3D
		if bool(k_nd.get_meta("collected", false)):
			continue
		var kpos: Vector3 = k_nd.global_position
		for c_raw in combatants.values():
			var c := c_raw as Combatant
			if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			var d_xz: float = Vector2(c.global_position.x - kpos.x, c.global_position.z - kpos.z).length()
			if d_xz <= 2.4 and absf(c.global_position.y - kpos.y) <= 2.6:
				_collect_vault_key_authority(k_idx, c.entity_id)
				break


func try_collect_vault_key(actor: Combatant, key_idx: int) -> bool:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if key_idx < 0 or key_idx >= vault_key_pickups.size():
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_collect_vault_key.rpc_id(1, key_idx)
		return true
	return _collect_vault_key_authority(key_idx, actor.entity_id)


func _collect_vault_key_authority(key_idx: int, collector_id: int) -> bool:
	if key_idx < 0 or key_idx >= vault_key_pickups.size():
		return false
	var k_nd: Node3D = vault_key_pickups[key_idx] as Node3D
	if not is_instance_valid(k_nd) or bool(k_nd.get_meta("collected", false)):
		return false
	var collector: Combatant = combatants.get(collector_id) as Combatant
	if not is_instance_valid(collector) or collector.life_state == Combatant.LifeState.ELIMINATED:
		return false
	_apply_collect_vault_key_local(key_idx, collector_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_collect_vault_key.rpc(key_idx, collector_id)
	collector.sync_inventory_now()
	return true


func _apply_collect_vault_key_local(key_idx: int, collector_id: int) -> void:
	if key_idx < 0 or key_idx >= vault_key_pickups.size():
		return
	var k_nd: Node3D = vault_key_pickups[key_idx] as Node3D
	if not is_instance_valid(k_nd) or bool(k_nd.get_meta("collected", false)):
		return
	k_nd.set_meta("collected", true)
	k_nd.visible = false
	vault_keys_collected += 1
	var kpos: Vector3 = k_nd.global_position
	AudioManager.play_sfx_3d("vault_key_pickup", kpos + Vector3(0.0, 0.9, 0.0), -1.0)
	spawn_vfx_burst(kpos + Vector3(0.0, 0.9, 0.0), Color(1.0, 0.88, 0.30), 1.65)
	spawn_aoe_ring(kpos + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.86, 0.28), 3.4)

	var collector: Combatant = combatants.get(collector_id) as Combatant
	if is_instance_valid(collector):
		collector.vault_keys += 1
		collector.emit_signal("stats_changed", collector)
		if local_player != null and collector.entity_id == local_player.entity_id:
			AudioManager.play_sfx("vault_key_pickup", -2.5)
			if hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🔑 Spirit Vault Key Acquired! Unlock an Outpost Vault [V]", "🔑 ได้รับกุญแจห้องนิรภัยวิญญาณ! ไปไขที่ป้อมรอบนอก [V]"), Color(1.0, 0.92, 0.36))
			if hud != null:
				hud.push_kill_feed(GameConfig.tr_keyed("🔑 Spirit Vault Key Acquired! Unlock an Outpost Vault [V]", "🔑 ได้รับกุญแจห้องนิรภัยวิญญาณ! ไปไขที่ป้อมรอบนอก [V]"), Color(1.0, 0.90, 0.34))
		elif hud != null:
			hud.push_kill_feed(GameConfig.tr_keyed("🔑 %s collected a Spirit Vault Key!", "🔑 %s เก็บกุญแจห้องนิรภัยวิญญาณ!") % collector.display_name, Color(1.0, 0.88, 0.38))
	if hud != null:
		hud.refresh_world_status()


func try_unlock_spirit_vault(actor: Combatant, vault_idx: int) -> bool:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if world_builder == null or not ("spirit_vaults" in world_builder):
		return false
	if vault_idx < 0 or vault_idx >= world_builder.spirit_vaults.size():
		return false
	var sv: Dictionary = world_builder.spirit_vaults[vault_idx]
	if bool(sv.get("is_unlocked", false)):
		return false
	if actor.vault_keys < 1:
		if local_player != null and actor.entity_id == local_player.entity_id:
			AudioManager.play_sfx("ui_click", -5.0)
			if hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🔒 Requires a Spirit Vault Key (World Boss / Airship Crate / Laputa)", "🔒 ต้องใช้กุญแจวิญญาณ (ล่าบอส / กล่องเรือเหาะ / ลาพิวต้า)"), Color(1.0, 0.78, 0.34))
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_unlock_vault.rpc_id(1, vault_idx)
		return true
	return _unlock_spirit_vault_authority(actor, vault_idx)


func _unlock_spirit_vault_authority(actor: Combatant, vault_idx: int) -> bool:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if world_builder == null or not ("spirit_vaults" in world_builder):
		return false
	if vault_idx < 0 or vault_idx >= world_builder.spirit_vaults.size():
		return false
	var sv: Dictionary = world_builder.spirit_vaults[vault_idx]
	if bool(sv.get("is_unlocked", false)) or actor.vault_keys < 1:
		return false

	actor.vault_keys = maxi(0, actor.vault_keys - 1)
	_apply_vault_unlocked_local(vault_idx, actor.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_vault_unlocked.rpc(vault_idx, actor.entity_id)

	# Spawn Vault Treasure Cache inside the opened vestibule:
	# 1 Mythic Class Weapon Pickup + +180 Shards + 2 Potions (1 HP + 1 Armor) + +35% Overcharge!
	if not bool(sv.get("loot_spawned", false)):
		sv["loot_spawned"] = true
		var v_holder: Node3D = sv.get("node") as Node3D
		var v_in: Vector3 = sv.get("interior_world", v_holder.global_position if is_instance_valid(v_holder) else actor.global_position)
		var right_ax: Vector3 = v_holder.global_transform.basis.x.normalized() if is_instance_valid(v_holder) else Vector3.RIGHT
		var gained_s: int = actor.add_shards(180)
		actor.add_overcharge(35.0, "spirit_vault")
		actor.sync_inventory_now()
		_spawn_pickup_authority(v_in, "weapon", actor.get_weapon_class(), 3, 0)
		_spawn_pickup_authority(v_in - right_ax * 0.95, "potion_hp", actor.class_id, 2, 1)
		_spawn_pickup_authority(v_in + right_ax * 0.95, "potion_armor", actor.class_id, 2, 1)
		if local_player != null and actor.entity_id == local_player.entity_id and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🏛️ Spirit Vault Unsealed! +%d Shards • +35%% OC • Mythic Weapon & 2 Pots inside!", "🏛️ ไขห้องนิรภัยวิญญาณสำเร็จ! +%d Shards • +35%% OC • อาวุธ Mythic & ยา 2 ขวดด้านใน!") % gained_s, Color(0.46, 1.0, 0.78))
	return true


func _apply_vault_unlocked_local(vault_idx: int, unlocker_id: int) -> void:
	if world_builder == null or not ("spirit_vaults" in world_builder):
		return
	if vault_idx < 0 or vault_idx >= world_builder.spirit_vaults.size():
		return
	var sv: Dictionary = world_builder.spirit_vaults[vault_idx]
	if bool(sv.get("is_unlocked", false)):
		return
	sv["is_unlocked"] = true
	sv["open_t"] = 0.0
	spirit_vaults_unlocked += 1

	var door_sb: StaticBody3D = sv.get("door_collider") as StaticBody3D
	if is_instance_valid(door_sb):
		door_sb.collision_layer = 0
		door_sb.collision_mask = 0
		for ch in door_sb.get_children():
			if ch is CollisionShape3D:
				(ch as CollisionShape3D).disabled = true

	var lbl: Label3D = sv.get("label") as Label3D
	if is_instance_valid(lbl):
		lbl.text = GameConfig.tr_keyed("🔓 %s (Opened)", "🔓 %s (เปิดแล้ว)") % String(sv.get("name", "Spirit Vault"))
		lbl.modulate = Color(0.42, 1.0, 0.76)

	var amat: StandardMaterial3D = sv.get("aura_mat") as StandardMaterial3D
	if amat != null:
		amat.albedo_color = Color(0.32, 1.0, 0.74, 0.75)
		amat.emission = Color(0.28, 1.0, 0.72)

	var vpos: Vector3 = sv.get("pos", Vector3.ZERO)
	AudioManager.play_sfx_3d("vault_unlock_chime", vpos + Vector3(0.0, 2.0, 0.0), 0.0)
	AudioManager.play_sfx("vault_unlock_chime", -3.0)
	spawn_aoe_ring(vpos + Vector3(0.0, 0.22, 0.0), Color(0.38, 1.0, 0.78), 7.2)
	spawn_vfx_burst(vpos + Vector3(0.0, 2.2, 0.0), Color(1.0, 0.90, 0.36), 3.0)

	var unlocker: Combatant = combatants.get(unlocker_id) as Combatant
	var uname: String = unlocker.display_name if is_instance_valid(unlocker) else "Hero"
	if is_instance_valid(unlocker) and NetworkManager.is_networked and not multiplayer.is_server():
		unlocker.vault_keys = maxi(0, unlocker.vault_keys - 1)
		unlocker.emit_signal("stats_changed", unlocker)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("🏛️ %s unsealed %s! Legendary treasure awaits inside!", "🏛️ %s ไข%s สำเร็จ! สมบัติระดับตำนานเปิดออกแล้ว!") % [uname, String(sv.get("name", "Spirit Vault"))], Color(0.46, 1.0, 0.78))
		hud.refresh_world_status()


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_vault_key(pos: Vector3) -> void:
	_spawn_vault_key_pickup_local(pos)


@rpc("any_peer", "reliable")
func _rpc_request_collect_vault_key(key_idx: int) -> void:
	if multiplayer.is_server():
		var sender_id: int = multiplayer.get_remote_sender_id()
		if sender_id > 0:
			_collect_vault_key_authority(key_idx, sender_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_collect_vault_key(key_idx: int, collector_id: int) -> void:
	_apply_collect_vault_key_local(key_idx, collector_id)


@rpc("any_peer", "reliable")
func _rpc_request_unlock_vault(vault_idx: int) -> void:
	if not multiplayer.is_server():
		return
	var sender_id: int = multiplayer.get_remote_sender_id()
	var actor: Combatant = combatants.get(sender_id) as Combatant
	if is_instance_valid(actor):
		_unlock_spirit_vault_authority(actor, vault_idx)


@rpc("authority", "call_remote", "reliable")
func _rpc_vault_unlocked(vault_idx: int, unlocker_id: int) -> void:
	_apply_vault_unlocked_local(vault_idx, unlocker_id)


# --- ROUND 59: 6 SCENIC INTERACTIVE GHIBLI FISHING PIERS ---

func _find_nearby_fishing_at_pos(pos: Vector3, actor: Combatant = null) -> Dictionary:
	var best_info: Dictionary = {"valid": false, "spot_idx": -1, "name": "", "charges": 0, "max_charges": 3, "node": null, "dist": 999.0, "prompt": ""}
	if not is_cozy_vending_enabled():
		return best_info
	if world_builder == null or not ("fishing_spots" in world_builder):
		return best_info
	if is_instance_valid(actor) and (actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN or actor.is_ziplining or actor.is_gliding):
		return best_info
	var spots: Array = world_builder.fishing_spots
	var best_d: float = Combatant.FISHING_INTERACT_RADIUS
	for idx in range(spots.size()):
		var fs: Dictionary = spots[idx] as Dictionary
		var fpos: Vector3 = fs.get("pos", Vector3.ZERO) as Vector3
		var d_xz: float = Vector2(pos.x - fpos.x, pos.z - fpos.z).length()
		var dy: float = absf(pos.y - fpos.y)
		if d_xz <= best_d and dy <= 3.5:
			best_d = d_xz
			var sname: String = String(fs.get("name", "ท่าตกปลา"))
			var ch: int = int(fs.get("charges", 0))
			var mch: int = int(fs.get("max_charges", 3))
			var rem: int = int(ceil(float(fs.get("respawn_timer", 0.0))))
			var pr: String = ""
			if is_instance_valid(actor) and actor.is_fishing:
				pr = "🎣 [E] / [SPACE] ยกเลิกการตกปลา"
			elif ch > 0 or GameConfig.match_pace == "explore":
				var shown_ch: int = mch if GameConfig.match_pace == "explore" else ch
				pr = "🎣 [E] ตกปลาวิญญาณที่ %s (%d/%d)" % [sname, shown_ch, mch]
			else:
				pr = "⏳ ฝูงปลาที่ %s กำลังว่ายกลับมา (%d วิ)" % [sname, rem]
			best_info = {
				"valid": true,
				"spot_idx": idx,
				"name": sname,
				"charges": ch,
				"max_charges": mch,
				"node": fs.get("node") as Node3D,
				"dist": d_xz,
				"prompt": pr
			}
	return best_info


func get_nearby_fishing_prompt(player: Combatant) -> Dictionary:
	if not is_instance_valid(player):
		return {"valid": false, "spot_idx": -1, "prompt": ""}
	return _find_nearby_fishing_at_pos(player.global_position, player)


func _update_fishing_spots(delta: float) -> void:
	if world_builder == null or not ("fishing_spots" in world_builder):
		return
	var spots: Array = world_builder.fishing_spots
	for idx in range(spots.size()):
		var fs: Dictionary = spots[idx] as Dictionary
		var ch: int = int(fs.get("charges", 0))
		var mch: int = int(fs.get("max_charges", 3))
		if GameConfig.match_pace == "explore":
			if ch != mch:
				fs["charges"] = mch
				fs["respawn_timer"] = 0.0
				world_builder.refresh_fishing_spot_visual(idx)
			continue
		if ch < mch:
			var rt: float = float(fs.get("respawn_timer", 0.0))
			if rt <= 0.0:
				rt = Combatant.FISHING_SPOT_RESPAWN
			var prev_sec: int = int(ceil(rt))
			rt = maxf(0.0, rt - delta)
			fs["respawn_timer"] = rt
			if rt <= 0.0:
				fs["charges"] = mch
				world_builder.refresh_fishing_spot_visual(idx)
			elif ch <= 0 and int(ceil(rt)) != prev_sec:
				world_builder.refresh_fishing_spot_visual(idx)


func complete_fishing_catch(actor: Combatant, spot_idx: int, forced_roll: float = -1.0) -> Dictionary:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return {}
	if world_builder == null or not ("fishing_spots" in world_builder):
		return {}
	var spots: Array = world_builder.fishing_spots
	if spot_idx < 0 or spot_idx >= spots.size():
		return {}
	var fs: Dictionary = spots[spot_idx] as Dictionary
	var ch: int = int(fs.get("charges", 0))
	var mch: int = int(fs.get("max_charges", 3))
	if ch <= 0 and GameConfig.match_pace != "explore":
		return {}
	if GameConfig.match_pace != "explore":
		ch = maxi(0, ch - 1)
		fs["charges"] = ch
		if float(fs.get("respawn_timer", 0.0)) <= 0.0:
			fs["respawn_timer"] = Combatant.FISHING_SPOT_RESPAWN
	else:
		ch = mch
		fs["charges"] = mch
		fs["respawn_timer"] = 0.0
	world_builder.refresh_fishing_spot_visual(spot_idx)

	var roll: float = clampf(forced_roll, 0.0, 0.9999) if forced_roll >= 0.0 else randf()
	var catch_id: String = "ponyo_goldfish"
	var catch_name: String = "ปลาทองโปเนียว (Ponyo Goldfish)"
	var catch_detail: String = ""
	var pier_pos: Vector3 = fs.get("pos", actor.global_position) as Vector3
	var water_pos: Vector3 = fs.get("water_pos", pier_pos + Vector3(0.0, -0.5, 4.0)) as Vector3

	if roll < 0.30:
		catch_id = "ponyo_goldfish"
		catch_name = "ปลาทองโปเนียว (Ponyo Goldfish)"
		var prev_hp: float = actor.hp
		var prev_arm: float = actor.armor
		actor.hp = minf(actor.max_hp, actor.hp + 350.0)
		actor.armor = minf(actor.max_armor, actor.armor + 250.0)
		# Round 79: Non-legendary fish catches award 0 Shards (pure heal/buff!)
		var hp_g: int = int(round(actor.hp - prev_hp))
		var arm_g: int = int(round(actor.armor - prev_arm))
		if hp_g > 0:
			show_heal_number_all(actor.global_position + Vector3(0.0, 2.0, 0.0), hp_g, true)
		if arm_g > 0:
			show_heal_number_all(actor.global_position + Vector3(0.0, 2.35, 0.0), arm_g, false)
		catch_detail = "+350 HP • +250 เกราะ"
	elif roll < 0.55:
		catch_id = "haku_jade_koi"
		catch_name = "ปลาคาร์ปหยกฮาคุ (Haku Jade Koi)"
		actor.fishing_speed_surge_timer = maxf(actor.fishing_speed_surge_timer, 6.0)
		actor.add_overcharge(30.0, "fishing_koi")
		catch_detail = "+22% วิ่งไว 6 วิ • +30% Overcharge"
	elif roll < 0.75:
		catch_id = "golden_treasure_koi"
		catch_name = "ปลาคาร์ปทองคำสมบัติ (Golden Treasure Koi)"
		var gained_tk: int = actor.add_shards(110)
		actor.hp_potions = mini(5, actor.hp_potions + 1)
		actor.armor_potions = mini(5, actor.armor_potions + 1)
		catch_detail = "+%d Shards • +1 ยา HP • +1 ยาเกราะ" % gained_tk
	elif roll < 0.90:
		catch_id = "sunken_relic_crate"
		catch_name = "หีบอาวุธตำนานจมทะเล (Sunken Relic Crate)"
		var drop_p: Vector3 = pier_pos + Vector3(0.0, 0.35, 0.0)
		_spawn_pickup_authority(drop_p, "weapon", actor.get_weapon_class(), 3, 0, true)
		catch_detail = "อาวุธระดับตำนานตกบนท่าไม้!"
	else:
		catch_id = "star_shell_key"
		catch_name = "เปลือกหอยดาวกุญแจทอง (Star Shell Key)"
		actor.vault_keys += 1
		var gained_sk: int = actor.add_shards(80)
		catch_detail = "+1 กุญแจห้องนิรภัยทอง • +%d Shards" % gained_sk

	actor.fishing_catches_count += 1
	actor.last_fish_catch_name = catch_name
	total_fishing_catches += 1
	actor.sync_inventory_now()
	actor.emit_signal("stats_changed", actor)

	_play_fishing_catch_fx_local(water_pos, pier_pos, actor.entity_id, catch_id, catch_name, spot_idx, ch, catch_detail)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_fishing_catch_fx.rpc(water_pos, pier_pos, actor.entity_id, catch_id, catch_name, spot_idx, ch, catch_detail)

	return {
		"catch_id": catch_id,
		"name": catch_name,
		"detail": catch_detail,
		"spot_idx": spot_idx,
		"roll": roll,
		"charges_left": ch
	}


func _play_fishing_catch_fx_local(water_pos: Vector3, pier_pos: Vector3, actor_id: int, catch_id: String, catch_name: String, spot_idx: int, charges_left: int, catch_detail: String = "") -> void:
	if world_builder != null and "fishing_spots" in world_builder and spot_idx >= 0 and spot_idx < world_builder.fishing_spots.size():
		var fs: Dictionary = world_builder.fishing_spots[spot_idx] as Dictionary
		fs["charges"] = charges_left
		world_builder.refresh_fishing_spot_visual(spot_idx)

	AudioManager.play_sfx_3d("fishing_catch_fanfare", pier_pos + Vector3(0.0, 1.2, 0.0), -0.5)
	if local_player != null and local_player.entity_id == actor_id:
		AudioManager.play_sfx("fishing_catch_fanfare", -2.5)
	spawn_aoe_ring(water_pos + Vector3(0.0, 0.12, 0.0), Color(0.36, 0.96, 1.0), 3.2)
	spawn_vfx_burst(water_pos + Vector3(0.0, 0.45, 0.0), Color(0.64, 0.98, 1.0), 1.65)
	spawn_vfx_burst(pier_pos + Vector3(0.0, 0.95, 0.0), Color(1.0, 0.88, 0.36), 1.45)

	# Leaping Ponyo Spirit Koi arc VFX out of the water onto the pier (NULL_MAT=0!)
	var leap_holder := Node3D.new()
	leap_holder.name = "LeapingKoiVFX"
	leap_holder.position = water_pos
	add_child(leap_holder)

	var koi_mat := StandardMaterial3D.new()
	koi_mat.albedo_color = Color(1.0, 0.46, 0.32) if catch_id != "haku_jade_koi" else Color(0.34, 0.96, 0.82)
	if catch_id == "golden_treasure_koi" or catch_id == "star_shell_key":
		koi_mat.albedo_color = Color(1.0, 0.84, 0.24)
	koi_mat.emission_enabled = true
	koi_mat.emission = koi_mat.albedo_color
	koi_mat.emission_energy_multiplier = 1.4
	koi_mat.roughness = 0.25

	var koi_path := "res://assets/models/custom/ghibli_ponyo_koi_fish.glb"
	var loaded_leap_koi: bool = false
	if ResourceLoader.exists(koi_path):
		var kps: PackedScene = load(koi_path)
		if kps != null:
			var kinst := kps.instantiate() as Node3D
			if kinst != null:
				kinst.scale = Vector3.ONE * 1.15
				leap_holder.add_child(kinst)
				if world_builder != null and world_builder.has_method("_ensure_mesh_materials"):
					world_builder.call("_ensure_mesh_materials", kinst, koi_mat)
				loaded_leap_koi = true
	if not loaded_leap_koi:
		var km := SphereMesh.new()
		km.radius = 0.28
		km.height = 0.92
		km.material = koi_mat
		var kmi := MeshInstance3D.new()
		kmi.mesh = km
		kmi.material_override = koi_mat
		kmi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
		kmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		leap_holder.add_child(kmi)

	var apex: Vector3 = (water_pos + pier_pos) * 0.5 + Vector3(0.0, 3.2, 0.0)
	var tw := create_tween()
	tw.tween_property(leap_holder, "position", apex, 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.parallel().tween_property(leap_holder, "rotation:y", TAU, 0.68)
	tw.tween_property(leap_holder, "position", pier_pos + Vector3(0.0, 0.75, 0.0), 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_property(leap_holder, "scale", Vector3.ONE * 0.05, 0.16)
	tw.tween_callback(leap_holder.queue_free)

	var actor: Combatant = combatants.get(actor_id) as Combatant
	var aname: String = actor.display_name if is_instance_valid(actor) else "Hero"
	if local_player != null and local_player.entity_id == actor_id:
		if hud != null and hud.has_method("push_combat_popup"):
			var msg: String = GameConfig.tr_keyed("🎣 Caught %s! %s", "🎣 ตกได้ %s! %s") % [catch_name, catch_detail]
			hud.call("push_combat_popup", msg, Color(0.42, 0.98, 1.0))
	if hud != null:
		if catch_id == "sunken_relic_crate" or catch_id == "star_shell_key":
			hud.push_kill_feed(GameConfig.tr_keyed("🎣 %s caught %s!", "🎣 %s ตกได้ %s!") % [aname, catch_name], Color(1.0, 0.88, 0.36))
		hud.refresh_world_status()


func request_fishing_rpc(spot_idx: int, cancel_only: bool = false) -> void:
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_fishing.rpc_id(1, spot_idx, cancel_only)


@rpc("any_peer", "reliable")
func _rpc_request_fishing(spot_idx: int, cancel_only: bool = false) -> void:
	if not multiplayer.is_server():
		return
	var sender_id: int = multiplayer.get_remote_sender_id()
	var actor: Combatant = combatants.get(sender_id) as Combatant
	if not is_instance_valid(actor):
		return
	if cancel_only or spot_idx < 0:
		actor.cancel_fishing(true)
	else:
		actor.try_start_fishing(spot_idx)


@rpc("authority", "call_remote", "reliable")
func _rpc_fishing_catch_fx(water_pos: Vector3, pier_pos: Vector3, actor_id: int, catch_id: String, catch_name: String, spot_idx: int, charges_left: int, catch_detail: String = "") -> void:
	_play_fishing_catch_fx_local(water_pos, pier_pos, actor_id, catch_id, catch_name, spot_idx, charges_left, catch_detail)


# --- ROUND 59: SCURRYING SOOT-SPRITE GOLD CARRIER (REALM ROYALE LOOT GOBLIN!) ---

func _pick_soot_goblin_waypoint(flee_from: Vector3 = Vector3.INF) -> Vector3:
	var c2 := Vector2.ZERO
	var max_r: float = 210.0
	if storm_zone != null:
		c2 = storm_zone.center
		max_r = clampf(storm_zone.current_radius * 0.65, 28.0, 240.0)
	var best_pt: Vector3 = Vector3(c2.x, maxf(TerrainMath.get_height(c2.x, c2.y), GameConfig.WATER_LEVEL + 1.0), c2.y)
	var best_score: float = -1e9
	for _attempt in range(20):
		var ang: float = randf_range(0.0, TAU)
		var rad: float = sqrt(randf()) * max_r
		var gx: float = c2.x + cos(ang) * rad
		var gz: float = c2.y + sin(ang) * rad
		if Vector2(gx, gz).length() > GameConfig.ISLAND_LAND_RADIUS - 32.0:
			continue
		var gy: float = TerrainMath.get_height(gx, gz)
		if gy < GameConfig.WATER_LEVEL + 1.0:
			continue
		var score: float = 0.0
		if flee_from.is_finite():
			score = Vector2(gx - flee_from.x, gz - flee_from.z).length()
		else:
			score = randf() * 100.0
		if score > best_score:
			best_score = score
			best_pt = Vector3(gx, gy, gz)
	return best_pt


func spawn_soot_gold_goblin(spawn_pos: Vector3 = Vector3.ZERO) -> Node3D:
	var final_pos: Vector3 = spawn_pos
	if final_pos == Vector3.ZERO:
		final_pos = _pick_soot_goblin_waypoint()
	else:
		var gy: float = TerrainMath.get_height(final_pos.x, final_pos.z)
		if absf(final_pos.y) < 0.01:
			final_pos.y = maxf(gy, GameConfig.WATER_LEVEL + 0.6)
	var node: Node3D = _spawn_soot_gold_goblin_local(final_pos, soot_goblin_max_hp, SOOT_GOBLIN_LIFETIME)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_soot_goblin.rpc(final_pos, soot_goblin_max_hp, SOOT_GOBLIN_LIFETIME)
	return node


func _spawn_soot_gold_goblin_local(pos: Vector3, max_hp_v: float, time_left_v: float) -> Node3D:
	if is_instance_valid(soot_goblin_node):
		soot_goblin_node.queue_free()
	soot_goblin_node = null
	_soot_goblin_label = null
	_soot_goblin_visual = null
	_soot_goblin_aura = null

	var body := CharacterBody3D.new()
	body.name = "SootGoldGoblin"
	body.collision_layer = 1
	body.collision_mask = 0
	body.position = pos
	body.set_meta("soot_gold_goblin", true)
	body.set_meta("hit_radius", SOOT_GOBLIN_HIT_RADIUS)

	var col_shape := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.55
	cap.height = 1.40
	col_shape.shape = cap
	col_shape.position = Vector3(0.0, 0.70, 0.0)
	body.add_child(col_shape)

	var vis_pivot := Node3D.new()
	vis_pivot.name = "GoblinVisualPivot"
	body.add_child(vis_pivot)
	_soot_goblin_visual = vis_pivot

	var soot_mat := StandardMaterial3D.new()
	soot_mat.albedo_color = Color(0.10, 0.09, 0.12)
	soot_mat.roughness = 0.85
	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.84, 0.22)
	gold_mat.metallic = 0.80
	gold_mat.roughness = 0.22
	gold_mat.emission_enabled = true
	gold_mat.emission = Color(1.0, 0.78, 0.18)
	gold_mat.emission_energy_multiplier = 0.85

	var gob_path := "res://assets/models/custom/ghibli_gold_soot_goblin.glb"
	var loaded_gob: bool = false
	if ResourceLoader.exists(gob_path):
		var gps: PackedScene = load(gob_path)
		if gps != null:
			var ginst := gps.instantiate() as Node3D
			if ginst != null:
				vis_pivot.add_child(ginst)
				if world_builder != null and world_builder.has_method("_ensure_mesh_materials"):
					world_builder.call("_ensure_mesh_materials", ginst, soot_mat)
				loaded_gob = true

	if not loaded_gob:
		var b_m := SphereMesh.new()
		b_m.radius = 0.52
		b_m.height = 1.04
		b_m.material = soot_mat
		var b_mi := MeshInstance3D.new()
		b_mi.mesh = b_m
		b_mi.material_override = soot_mat
		b_mi.position = Vector3(0.0, 0.62, 0.0)
		vis_pivot.add_child(b_mi)

		var sack_m := SphereMesh.new()
		sack_m.radius = 0.44
		sack_m.height = 0.92
		sack_m.material = gold_mat
		var sack_mi := MeshInstance3D.new()
		sack_mi.mesh = sack_m
		sack_mi.material_override = gold_mat
		sack_mi.position = Vector3(0.0, 0.86, -0.42)
		vis_pivot.add_child(sack_mi)

		var eye_mat := StandardMaterial3D.new()
		eye_mat.albedo_color = Color(0.98, 0.98, 1.0)
		eye_mat.emission_enabled = true
		eye_mat.emission = Color(0.95, 0.96, 1.0)
		eye_mat.emission_energy_multiplier = 0.6
		for ex in [-0.17, 0.17]:
			var em := SphereMesh.new()
			em.radius = 0.11
			em.height = 0.22
			em.material = eye_mat
			var emi := MeshInstance3D.new()
			emi.mesh = em
			emi.material_override = eye_mat
			emi.position = Vector3(ex, 0.72, 0.44)
			vis_pivot.add_child(emi)

	# Golden sparkle aura ring (explicit StandardMaterial3D, NULL_MAT=0!)
	var aura_mat := StandardMaterial3D.new()
	aura_mat.albedo_color = Color(1.0, 0.86, 0.26, 0.84)
	aura_mat.emission_enabled = true
	aura_mat.emission = Color(1.0, 0.80, 0.20)
	aura_mat.emission_energy_multiplier = 2.4
	aura_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	aura_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var aura_m := TorusMesh.new()
	aura_m.inner_radius = 0.92
	aura_m.outer_radius = 1.12
	aura_m.rings = 24
	aura_m.ring_segments = 8
	aura_m.material = aura_mat
	var aura_mi := MeshInstance3D.new()
	aura_mi.name = "SootGoblinGoldAura"
	aura_mi.mesh = aura_m
	aura_mi.material_override = aura_mat
	aura_mi.position = Vector3(0.0, 0.12, 0.0)
	aura_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	body.add_child(aura_mi)
	_soot_goblin_aura = aura_mi

	var glgt := OmniLight3D.new()
	glgt.position = Vector3(0.0, 1.15, 0.0)
	glgt.light_color = Color(1.0, 0.84, 0.28)
	glgt.light_energy = 3.8
	glgt.omni_range = 16.0
	body.add_child(glgt)

	var glbl := Label3D.new()
	glbl.name = "SootGoblinLabel"
	glbl.text = "💰 ภูตถ่านหินหอบทอง (%d HP)" % int(round(max_hp_v))
	glbl.position = Vector3(0.0, 2.25, 0.0)
	glbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	glbl.font_size = 40
	glbl.pixel_size = 0.0086
	glbl.outline_size = 11
	glbl.modulate = Color(1.0, 0.92, 0.36)
	glbl.outline_modulate = Color(0.18, 0.08, 0.04, 0.96)
	body.add_child(glbl)
	_soot_goblin_label = glbl

	add_child(body)
	soot_goblin_node = body
	soot_goblin_active = true
	soot_goblin_max_hp = max_hp_v
	soot_goblin_hp = max_hp_v
	soot_goblin_time_left = time_left_v
	_soot_goblin_panic_timer = 0.0
	_soot_goblin_hop_vel = 0.0
	_soot_goblin_hop_y = 0.0
	_soot_goblin_coin_accum = 0.0
	_soot_goblin_giggle_cd = 6.5
	_soot_goblin_has_net = false
	_soot_goblin_waypoint = _pick_soot_goblin_waypoint()

	AudioManager.play_sfx_3d("soot_goblin_giggle", pos + Vector3(0.0, 1.0, 0.0), 0.0)
	AudioManager.play_sfx("soot_goblin_giggle", -3.0)
	spawn_aoe_ring(pos + Vector3(0.0, 0.2, 0.0), Color(1.0, 0.86, 0.24), 4.6)
	spawn_vfx_burst(pos + Vector3(0.0, 1.0, 0.0), Color(1.0, 0.88, 0.32), 2.2)

	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("💰 Soot-Sprite Gold Carrier spotted! Hunt it down within %.0fs!", "💰 ภูตถ่านหินหอบทอง (Soot Gold Carrier) ปรากฏตัวบนเกาะ! ไล่ล่าใน %.0f วิ!") % time_left_v, Color(1.0, 0.88, 0.30))
		if hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("💰 Soot-Sprite Gold Carrier spotted! Check 💰 on the map!", "💰 ภูตถ่านหินหอบทองโผล่บนเกาะ! ดูจุด 💰 บนแผนที่!"), Color(1.0, 0.90, 0.34))
		hud.refresh_world_status()
	return body


func _update_soot_gold_goblin(delta: float) -> void:
	var is_host: bool = (not NetworkManager.is_networked) or multiplayer.is_server()
	# Round 79: Automatic timer spawning disabled in BR (single Phase-Driven WorldEventsDirector governs BR macro!)
	if is_host and GameConfig.match_mode != "duel_1v1" and is_cozy_vending_enabled() and not soot_goblin_active:
		_soot_goblin_spawn_timer -= delta
		if _soot_goblin_spawn_timer <= 0.0:
			_soot_goblin_spawn_timer = SOOT_GOBLIN_SPAWN_INTERVAL_STANDARD
			spawn_soot_gold_goblin()
			return

	if not soot_goblin_active or not is_instance_valid(soot_goblin_node):
		soot_goblin_active = false
		return

	soot_goblin_time_left = maxf(0.0, soot_goblin_time_left - delta)
	if is_host and soot_goblin_time_left <= 0.0:
		_despawn_soot_goblin_escape()
		return

	_soot_goblin_panic_timer = maxf(0.0, _soot_goblin_panic_timer - delta)
	var t_now: float = Time.get_ticks_msec() * 0.001

	# Comedic vertical hop physics when shot!
	if _soot_goblin_hop_y > 0.0 or _soot_goblin_hop_vel > 0.0:
		_soot_goblin_hop_vel -= 26.0 * delta
		_soot_goblin_hop_y = maxf(0.0, _soot_goblin_hop_y + _soot_goblin_hop_vel * delta)
		if _soot_goblin_hop_y <= 0.0:
			_soot_goblin_hop_vel = 0.0

	if is_host:
		var gpos: Vector3 = soot_goblin_node.global_position
		var to_wp: Vector3 = _soot_goblin_waypoint - gpos
		to_wp.y = 0.0
		if to_wp.length() <= 4.2 or is_pos_in_storm(_soot_goblin_waypoint):
			_soot_goblin_waypoint = _pick_soot_goblin_waypoint()
			to_wp = _soot_goblin_waypoint - gpos
			to_wp.y = 0.0
		var dir: Vector3 = to_wp.normalized() if to_wp.length_squared() > 0.01 else Vector3(1.0, 0.0, 0.0)
		var spd: float = SOOT_GOBLIN_PANIC_SPEED if _soot_goblin_panic_timer > 0.0 else SOOT_GOBLIN_BASE_SPEED
		var next_x: float = gpos.x + dir.x * spd * delta
		var next_z: float = gpos.z + dir.z * spd * delta
		var next_h: float = TerrainMath.get_height(next_x, next_z)
		if next_h < GameConfig.WATER_LEVEL + 0.55 or Vector2(next_x, next_z).length() > GameConfig.ISLAND_LAND_RADIUS - 20.0:
			_soot_goblin_waypoint = _pick_soot_goblin_waypoint(Vector3(next_x, 0.0, next_z))
			next_x = gpos.x
			next_z = gpos.z
			next_h = maxf(TerrainMath.get_height(next_x, next_z), GameConfig.WATER_LEVEL + 0.6)
		soot_goblin_node.global_position = Vector3(next_x, next_h, next_z)
		var desired_yaw: float = atan2(dir.x, dir.z)
		soot_goblin_node.rotation.y = lerp_angle(soot_goblin_node.rotation.y, desired_yaw, clampf(delta * 8.5, 0.0, 1.0))

		if NetworkManager.is_networked:
			_soot_goblin_sync_accum += delta
			if _soot_goblin_sync_accum >= 0.08:
				_soot_goblin_sync_accum = 0.0
				_rpc_sync_soot_goblin_pose.rpc(soot_goblin_node.global_position, soot_goblin_node.rotation.y, soot_goblin_hp, soot_goblin_time_left, _soot_goblin_hop_y > 0.05)
	elif _soot_goblin_has_net:
		soot_goblin_node.global_position = soot_goblin_node.global_position.lerp(_soot_goblin_net_pos, clampf(delta * 12.0, 0.0, 1.0))
		soot_goblin_node.rotation.y = lerp_angle(soot_goblin_node.rotation.y, _soot_goblin_net_yaw, clampf(delta * 10.0, 0.0, 1.0))

	# Adorable waddle & hop visual animation
	if is_instance_valid(_soot_goblin_visual):
		var waddle_freq: float = 16.0 if _soot_goblin_panic_timer > 0.0 else 11.5
		_soot_goblin_visual.position.y = _soot_goblin_hop_y + absf(sin(t_now * waddle_freq)) * 0.14
		_soot_goblin_visual.rotation.z = sin(t_now * waddle_freq) * 0.13
	if is_instance_valid(_soot_goblin_aura):
		_soot_goblin_aura.rotate_y(delta * 2.8)
		var sc_a: float = 1.0 + 0.09 * sin(t_now * 5.2)
		_soot_goblin_aura.scale = Vector3(sc_a, 1.0, sc_a)
	if is_instance_valid(_soot_goblin_label):
		_soot_goblin_label.text = "💰 ภูตถ่านหินหอบทอง (%d HP)" % int(ceil(soot_goblin_hp))

	# Shimmering gold coin trail particles (NULL_MAT=0!)
	_soot_goblin_coin_accum += delta
	if _soot_goblin_coin_accum >= (0.12 if _soot_goblin_panic_timer > 0.0 else 0.22):
		_soot_goblin_coin_accum = 0.0
		_spawn_gold_coin_trail_vfx(soot_goblin_node.global_position + Vector3(randf_range(-0.4, 0.4), 0.45, randf_range(-0.4, 0.4)))

	# Periodic adorable giggle!
	_soot_goblin_giggle_cd -= delta
	if _soot_goblin_giggle_cd <= 0.0:
		_soot_goblin_giggle_cd = 6.8
		AudioManager.play_sfx_3d("soot_goblin_giggle", soot_goblin_node.global_position + Vector3(0.0, 0.9, 0.0), -2.5)


func damage_soot_gold_goblin(dmg: float, attacker: Combatant) -> bool:
	if not soot_goblin_active or not is_instance_valid(soot_goblin_node) or dmg <= 0.0:
		return false
	var attacker_id: int = attacker.entity_id if is_instance_valid(attacker) else 0
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_damage_soot_goblin.rpc_id(1, dmg, attacker_id)
		return true

	soot_goblin_hp = maxf(0.0, soot_goblin_hp - dmg)
	_soot_goblin_panic_timer = 2.8
	_soot_goblin_hop_vel = 7.4
	if is_instance_valid(attacker):
		_soot_goblin_waypoint = _pick_soot_goblin_waypoint(attacker.global_position)
	var gpos: Vector3 = soot_goblin_node.global_position
	show_damage_number_all(gpos + Vector3(0.0, 1.55, 0.0), int(round(dmg)), Color(1.0, 0.88, 0.28), false)
	spawn_vfx_burst_all(gpos + Vector3(0.0, 0.85, 0.0), Color(1.0, 0.86, 0.24), 1.35)
	_spawn_gold_coin_trail_vfx(gpos + Vector3(0.0, 0.9, 0.0))
	AudioManager.play_sfx_3d("soot_goblin_giggle", gpos + Vector3(0.0, 0.9, 0.0), -1.0)
	if is_instance_valid(_soot_goblin_label):
		_soot_goblin_label.text = "💰 ภูตถ่านหินหอบทอง (%d HP)" % int(ceil(soot_goblin_hp))

	if soot_goblin_hp <= 0.0:
		_defeat_soot_goblin_authority(attacker)
	return true


func _defeat_soot_goblin_authority(attacker: Combatant) -> void:
	if not soot_goblin_active or not is_instance_valid(soot_goblin_node):
		return
	var pop_pos: Vector3 = soot_goblin_node.global_position
	var atk_id: int = attacker.entity_id if is_instance_valid(attacker) else 0
	var atk_name: String = attacker.display_name if is_instance_valid(attacker) else "Hero"
	var atk_cls: String = attacker.class_id if is_instance_valid(attacker) else String(CLASS_KEYS[randi() % CLASS_KEYS.size()])

	soot_goblin_eliminated_count += 1
	soot_goblin_active = false
	soot_goblin_hp = 0.0
	soot_goblin_time_left = 0.0
	soot_goblin_node.queue_free()
	soot_goblin_node = null
	_soot_goblin_label = null
	_soot_goblin_visual = null
	_soot_goblin_aura = null

	if is_instance_valid(attacker) and attacker.life_state != Combatant.LifeState.ELIMINATED:
		attacker.add_shards(150)
		attacker.add_overcharge(25.0, "soot_goblin")
		attacker.vault_keys += 1
		attacker.sync_inventory_now()
		attacker.emit_signal("stats_changed", attacker)

	# Drop 1 Legendary/Mythic Weapon Pickup + 1 HP Potion + 1 Armor Potion at pop location!
	_spawn_pickup_authority(pop_pos + Vector3(1.15, 0.0, 0.45), "weapon", attacker.get_weapon_class() if is_instance_valid(attacker) else atk_cls, 3, 0)
	_spawn_pickup_authority(pop_pos + Vector3(-1.05, 0.0, 0.55), "potion_hp", atk_cls, 2, 1)
	_spawn_pickup_authority(pop_pos + Vector3(0.0, 0.0, -1.15), "potion_armor", atk_cls, 2, 1)

	_play_soot_goblin_defeated_local(pop_pos, atk_id, atk_name)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_soot_goblin_defeated.rpc(pop_pos, atk_id, atk_name)


func _play_soot_goblin_defeated_local(pos: Vector3, killer_id: int, killer_name: String) -> void:
	AudioManager.play_sfx_3d("soot_goblin_burst", pos + Vector3(0.0, 1.0, 0.0), 0.0)
	AudioManager.play_sfx("soot_goblin_burst", -2.5)
	_spawn_konpeito_starburst_vfx(pos + Vector3(0.0, 0.9, 0.0))
	spawn_aoe_ring(pos + Vector3(0.0, 0.18, 0.0), Color(1.0, 0.86, 0.26), 6.2)
	spawn_vfx_burst(pos + Vector3(0.0, 1.0, 0.0), Color(1.0, 0.88, 0.36), 2.8)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("💰 %s caught the Soot-Sprite Gold Carrier! (+150 Shards • +25%% OC • Vault Key & Mythic Loot!)", "💰 %s จับภูตถ่านหินหอบทองสำเร็จ! (+150 Shards • +25%% OC • กุญแจนิรภัย & อาวุธตำนาน!)") % killer_name, Color(1.0, 0.90, 0.32))
		if local_player != null and local_player.entity_id == killer_id and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("💰 Soot-Sprite Gold Carrier Defeated! +150 Shards • +25% OC • +1 Vault Key • Mythic!", "💰 ปราบภูตหอบทองสำเร็จ! +150 Shards • +25% OC • +1 กุญแจทอง • อาวุธ Mythic!"), Color(1.0, 0.92, 0.36))
		hud.refresh_world_status()


func _despawn_soot_goblin_escape() -> void:
	if not soot_goblin_active:
		return
	var pos: Vector3 = soot_goblin_node.global_position if is_instance_valid(soot_goblin_node) else Vector3.ZERO
	soot_goblin_active = false
	soot_goblin_hp = 0.0
	soot_goblin_time_left = 0.0
	if is_instance_valid(soot_goblin_node):
		soot_goblin_node.queue_free()
	soot_goblin_node = null
	_soot_goblin_label = null
	_soot_goblin_visual = null
	_soot_goblin_aura = null
	_play_soot_goblin_escaped_local(pos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_soot_goblin_escaped.rpc(pos)


func _play_soot_goblin_escaped_local(pos: Vector3) -> void:
	AudioManager.play_sfx_3d("soot_goblin_giggle", pos + Vector3(0.0, 0.9, 0.0), -2.0)
	spawn_vfx_burst(pos + Vector3(0.0, 0.9, 0.0), Color(1.0, 0.88, 0.56), 1.8)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("✨ The Soot-Sprite Gold Carrier vanished into the bushes with its gold pouch!", "✨ ภูตถ่านหินหอบทองหนีเข้าพุ่มไม้ไปพร้อมถุงทองแล้ว!"), Color(1.0, 0.84, 0.44))
		hud.refresh_world_status()


func _spawn_gold_coin_trail_vfx(pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var cmat := StandardMaterial3D.new()
	cmat.albedo_color = Color(1.0, 0.86, 0.24)
	cmat.metallic = 0.85
	cmat.roughness = 0.18
	cmat.emission_enabled = true
	cmat.emission = Color(1.0, 0.80, 0.20)
	cmat.emission_energy_multiplier = 1.65
	var cm := CylinderMesh.new()
	cm.top_radius = 0.14
	cm.bottom_radius = 0.14
	cm.height = 0.045
	cm.radial_segments = 10
	cm.material = cmat
	var mi := MeshInstance3D.new()
	mi.name = "GoblinGoldCoinTrail"
	mi.mesh = cm
	mi.material_override = cmat
	mi.position = pos
	mi.rotation_degrees = Vector3(90.0, randf_range(0.0, 360.0), 0.0)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	var tw := create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "position:y", pos.y + 0.55, 0.65).set_ease(Tween.EASE_OUT)
	tw.tween_property(mi, "rotation:y", mi.rotation.y + TAU, 0.65)
	tw.tween_property(mi, "scale", Vector3.ONE * 0.08, 0.65)
	tw.chain().tween_callback(mi.queue_free)


func _spawn_konpeito_starburst_vfx(pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless":
		return
	var palette := [
		Color(1.0, 0.86, 0.24),
		Color(1.0, 0.62, 0.80),
		Color(0.54, 0.94, 1.0),
		Color(0.64, 1.0, 0.68),
		Color(1.0, 0.78, 0.44),
	]
	for si in range(10):
		var col: Color = palette[si % palette.size()]
		var smat := StandardMaterial3D.new()
		smat.albedo_color = col
		smat.emission_enabled = true
		smat.emission = col
		smat.emission_energy_multiplier = 2.2
		smat.roughness = 0.24
		var sm := SphereMesh.new()
		sm.radius = 0.18
		sm.height = 0.36
		sm.radial_segments = 8
		sm.rings = 6
		sm.material = smat
		var mi := MeshInstance3D.new()
		mi.name = "KonpeitoStarVFX"
		mi.mesh = sm
		mi.material_override = smat
		mi.position = pos
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		var ang: float = (TAU * float(si)) / 10.0 + randf_range(-0.2, 0.2)
		var dst: Vector3 = pos + Vector3(cos(ang) * randf_range(2.2, 4.2), randf_range(1.4, 3.2), sin(ang) * randf_range(2.2, 4.2))
		var tw := create_tween()
		tw.set_parallel(true)
		tw.tween_property(mi, "position", dst, 0.62).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(mi, "scale", Vector3.ONE * 0.05, 0.68)
		tw.chain().tween_callback(mi.queue_free)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_soot_goblin(pos: Vector3, max_hp_v: float, time_left_v: float) -> void:
	_spawn_soot_gold_goblin_local(pos, max_hp_v, time_left_v)


@rpc("any_peer", "reliable")
func _rpc_damage_soot_goblin(dmg: float, actor_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var atk: Combatant = combatants.get(actor_id) as Combatant
	damage_soot_gold_goblin(clampf(dmg, 0.0, 900.0), atk)


@rpc("authority", "call_remote", "unreliable")
func _rpc_sync_soot_goblin_pose(pos: Vector3, yaw: float, hp_v: float, time_left_v: float, hopped: bool) -> void:
	if not soot_goblin_active or not is_instance_valid(soot_goblin_node):
		return
	_soot_goblin_net_pos = pos
	_soot_goblin_net_yaw = yaw
	_soot_goblin_has_net = true
	soot_goblin_hp = hp_v
	soot_goblin_time_left = time_left_v
	if hopped and _soot_goblin_hop_y <= 0.02:
		_soot_goblin_hop_vel = 7.0


@rpc("authority", "call_remote", "reliable")
func _rpc_soot_goblin_defeated(pos: Vector3, killer_id: int, killer_name: String) -> void:
	soot_goblin_eliminated_count += 1
	soot_goblin_active = false
	soot_goblin_hp = 0.0
	soot_goblin_time_left = 0.0
	if is_instance_valid(soot_goblin_node):
		soot_goblin_node.queue_free()
	soot_goblin_node = null
	_soot_goblin_label = null
	_soot_goblin_visual = null
	_soot_goblin_aura = null
	_play_soot_goblin_defeated_local(pos, killer_id, killer_name)


@rpc("authority", "call_remote", "reliable")
func _rpc_soot_goblin_escaped(pos: Vector3) -> void:
	soot_goblin_active = false
	soot_goblin_hp = 0.0
	soot_goblin_time_left = 0.0
	if is_instance_valid(soot_goblin_node):
		soot_goblin_node.queue_free()
	soot_goblin_node = null
	_soot_goblin_label = null
	_soot_goblin_visual = null
	_soot_goblin_aura = null
	_play_soot_goblin_escaped_local(pos)


# --- ROUND 59: 2 NEW TACTICAL [C] RUNES (SPIRIT LANTERN WARD & TOTORO GALE WIND SURGE) ---

func trigger_spirit_lantern_ward_authority(owner_id: int, owner_team: int, caster_pos: Vector3, facing_yaw: float = 0.0) -> Node3D:
	var fwd := Vector3(sin(facing_yaw), 0.0, cos(facing_yaw))
	if fwd.length_squared() < 0.01:
		fwd = Vector3(0.0, 0.0, 1.0)
	var spawn_pos: Vector3 = caster_pos + fwd.normalized() * 1.15
	var th: float = TerrainMath.get_height(spawn_pos.x, spawn_pos.z)
	if absf(spawn_pos.y - th) <= 1.6:
		spawn_pos.y = maxf(th, GameConfig.WATER_LEVEL + 0.5)
	var sl_caster: Combatant = combatants.get(owner_id) as Combatant
	var sl_ro_mult: float = sl_caster.get_rune_overclock_mult() if (is_instance_valid(sl_caster) and sl_caster.has_method("get_rune_overclock_mult")) else 1.0
	var lantern_nd: Node3D = spawn_spirit_lantern_at(spawn_pos, owner_team, SPIRIT_LANTERN_WARD_RADIUS)
	active_spirit_lanterns.append({
		"node": lantern_nd,
		"pos": spawn_pos,
		"owner_id": owner_id,
		"team_id": owner_team,
		"time_left": SPIRIT_LANTERN_WARD_DURATION,
		"power_mult": sl_ro_mult,
		"pulse_accum": 0.0,
		"healed_accum": {}
	})
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_spirit_lantern_ward.rpc(spawn_pos, owner_team, SPIRIT_LANTERN_WARD_DURATION)
	if local_player != null and local_player.entity_id == owner_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🏮 Spirit Lantern Ward Placed! (+%d HP/s for 5s • 6.5m radius)", "🏮 วางโคมวิญญาณฟื้นฟู! (+%d HP/วิ นาน 5 วิ รัศมี 6.5m)") % int(round(SPIRIT_LANTERN_WARD_HPS * sl_ro_mult)), Color(0.46, 0.98, 0.72))
	return lantern_nd


func _update_active_spirit_lanterns(delta: float) -> void:
	if active_spirit_lanterns.is_empty():
		return
	var is_host: bool = (not NetworkManager.is_networked) or multiplayer.is_server()
	for idx in range(active_spirit_lanterns.size() - 1, -1, -1):
		var entry: Dictionary = active_spirit_lanterns[idx]
		var rem: float = float(entry.get("time_left", 0.0))
		var step_dt: float = minf(delta, maxf(0.0, rem))
		var lpos: Vector3 = entry.get("pos", Vector3.ZERO) as Vector3
		var lnd: Node3D = entry.get("node") as Node3D
		var team_i: int = int(entry.get("team_id", 0))
		var p_mult: float = float(entry.get("power_mult", 1.0))
		if is_instance_valid(lnd):
			var aura_r := lnd.get_node_or_null("SpiritLanternAuraRing") as Node3D
			if is_instance_valid(aura_r):
				aura_r.rotate_y(delta * 1.15)
		if is_host and step_dt > 0.0:
			var heal_amt: float = SPIRIT_LANTERN_WARD_HPS * p_mult * step_dt
			var pulse_acc: float = float(entry.get("pulse_accum", 0.0)) + step_dt
			var do_popup: bool = false
			if pulse_acc >= 1.0:
				pulse_acc -= 1.0
				do_popup = true
				spawn_aoe_ring_all(lpos + Vector3(0.0, 0.20, 0.0), Color(0.46, 0.98, 0.72), SPIRIT_LANTERN_WARD_RADIUS)
			entry["pulse_accum"] = pulse_acc
			var healed_map: Dictionary = entry.get("healed_accum", {}) as Dictionary
			for c_raw in combatants.values():
				var cc := c_raw as Combatant
				if not is_instance_valid(cc) or cc.life_state == Combatant.LifeState.ELIMINATED or cc.life_state == Combatant.LifeState.CHICKEN:
					continue
				if cc.team_id != team_i:
					continue
				var dist_xz: float = Vector2(cc.global_position.x - lpos.x, cc.global_position.z - lpos.z).length()
				if dist_xz <= SPIRIT_LANTERN_WARD_RADIUS and absf(cc.global_position.y - lpos.y) <= 4.5:
					var prev_h: float = cc.hp
					cc.hp = minf(cc.max_hp, cc.hp + heal_amt)
					var g_h: float = cc.hp - prev_h
					if g_h > 0.0:
						healed_map[cc.entity_id] = float(healed_map.get(cc.entity_id, 0.0)) + g_h
						cc.emit_signal("stats_changed", cc)
			if do_popup:
				for cid_raw in healed_map.keys():
					var cid_i: int = int(cid_raw)
					var acc_v: int = int(round(float(healed_map[cid_raw])))
					var hc: Combatant = combatants.get(cid_i) as Combatant
					if acc_v > 0 and is_instance_valid(hc):
						show_heal_number_all(hc.global_position + Vector3(0.0, 2.0, 0.0), acc_v, true)
						hc.sync_inventory_now()
					healed_map[cid_raw] = 0.0
			entry["healed_accum"] = healed_map

		rem = maxf(0.0, rem - delta)
		entry["time_left"] = rem
		if rem <= 0.0005:
			if is_host:
				var final_map: Dictionary = entry.get("healed_accum", {}) as Dictionary
				for cid_raw in final_map.keys():
					var hc: Combatant = combatants.get(int(cid_raw)) as Combatant
					var acc_v: int = int(round(float(final_map[cid_raw])))
					if acc_v > 0 and is_instance_valid(hc):
						show_heal_number_all(hc.global_position + Vector3(0.0, 2.0, 0.0), acc_v, true)
						hc.sync_inventory_now()
			if is_instance_valid(lnd):
				if world_builder != null and "spirit_lantern_nodes" in world_builder:
					world_builder.spirit_lantern_nodes.erase(lnd)
				lnd.queue_free()
			active_spirit_lanterns.remove_at(idx)


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_spirit_lantern_ward(pos: Vector3, owner_team: int, dur: float) -> void:
	var lantern_nd: Node3D = spawn_spirit_lantern_at(pos, owner_team, SPIRIT_LANTERN_WARD_RADIUS)
	active_spirit_lanterns.append({
		"node": lantern_nd,
		"pos": pos,
		"owner_id": 0,
		"team_id": owner_team,
		"time_left": dur,
		"pulse_accum": 0.0,
		"healed_accum": {}
	})


func trigger_gale_wind_surge_authority(owner_id: int, owner_team: int, center: Vector3) -> int:
	var boosted_allies: int = 0
	for c_raw in combatants.values():
		var cc := c_raw as Combatant
		if not is_instance_valid(cc) or cc.entity_id == owner_id or cc.team_id != owner_team:
			continue
		if cc.life_state == Combatant.LifeState.ELIMINATED:
			continue
		if center.distance_to(cc.global_position) <= GALE_WIND_SURGE_RADIUS:
			cc.gale_rune_surge_timer = maxf(cc.gale_rune_surge_timer, 4.0)
			cc.launch_glider_updraft(14.5)
			cc.sync_inventory_now()
			boosted_allies += 1
			if local_player != null and local_player.entity_id == cc.entity_id and hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🌪️ Partner Gale Wind Surge launched you skyward + +20% Speed (4s)!", "🌪️ คู่หูส่งลมโทโทโร่ให้ทะยานขึ้นฟ้า + วิ่งไว +20% (4 วิ)!"), Color(0.54, 0.94, 1.0))
	if local_player != null and local_player.entity_id == owner_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("🌪️ Gale Wind Surge! Skyward Launch + +20% Speed (4s)", "🌪️ ลมส่งปีกร่อนโทโทโร่! พุ่งขึ้นฟ้า + วิ่งไว +20% (4 วิ)"), Color(0.54, 0.94, 1.0))
	return boosted_allies


func _spawn_gale_updraft_rings_vfx(pos: Vector3) -> void:
	if DisplayServer.get_name() == "headless":
		return
	for ri in range(3):
		var rmat := StandardMaterial3D.new()
		var col: Color = Color(0.54, 0.92, 1.0, 0.84) if (ri % 2 == 0) else Color(0.48, 0.98, 0.74, 0.80)
		rmat.albedo_color = col
		rmat.emission_enabled = true
		rmat.emission = Color(col.r, col.g, col.b)
		rmat.emission_energy_multiplier = 2.1
		rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var tor := TorusMesh.new()
		var rad: float = 1.65 + float(ri) * 0.85
		tor.inner_radius = rad - 0.14
		tor.outer_radius = rad + 0.14
		tor.rings = 26
		tor.ring_segments = 8
		tor.material = rmat
		var mi := MeshInstance3D.new()
		mi.name = "TotoroGaleUpdraftRing_%d" % ri
		mi.mesh = tor
		mi.material_override = rmat
		mi.position = pos + Vector3(0.0, 0.35 + float(ri) * 0.65, 0.0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		var tw := create_tween()
		tw.set_parallel(true)
		tw.tween_property(mi, "position:y", mi.position.y + 4.8 + float(ri) * 1.1, 0.72).set_ease(Tween.EASE_OUT)
		tw.tween_property(mi, "scale", Vector3(2.2, 1.0, 2.2), 0.72).set_ease(Tween.EASE_OUT)
		tw.tween_property(mi, "rotation:y", TAU * (1.0 if ri % 2 == 0 else -1.0), 0.72)
		tw.tween_property(rmat, "albedo_color:a", 0.0, 0.72)
		tw.chain().tween_callback(mi.queue_free)


# --- ROUND 61: KONPEITO STARFALL METEOR SHOWER EVENT & OASIS SUN-SAIL LAUNCH PADS ---

func _is_valid_starfall_spot(x: float, z: float, existing: Array[Vector3], min_spacing: float) -> bool:
	var p2 := Vector2(x, z)
	if p2.length() > GameConfig.ISLAND_LAND_RADIUS - 20.0:
		return false
	if storm_zone != null:
		var safe_r: float = maxf(24.0, storm_zone.current_radius - 10.0)
		if p2.distance_to(storm_zone.center) > safe_r:
			return false
	var y: float = TerrainMath.get_height(x, z)
	if y < GameConfig.WATER_LEVEL + 1.0:
		return false
	if TerrainMath.get_river_weight(x, z) > 0.25:
		return false
	if world_builder != null and world_builder.has_method("is_in_enterable_clearing"):
		if bool(world_builder.call("is_in_enterable_clearing", x, z, 2.5)):
			return false
	for prev in existing:
		if Vector2(prev.x - x, prev.z - z).length() < min_spacing:
			return false
	return true


func _pick_starfall_crystal_spots(count: int, force_center: Vector3) -> Array[Vector3]:
	var spots: Array[Vector3] = []
	var has_force: bool = force_center.is_finite()
	var safe_center: Vector2 = storm_zone.center if storm_zone != null else Vector2.ZERO
	var safe_rad: float = maxf(28.0, (storm_zone.current_radius * 0.72) if storm_zone != null else 220.0)
	var base_center: Vector2 = Vector2(force_center.x, force_center.z) if has_force else safe_center

	for ci in range(count):
		var chosen := Vector3.INF
		var min_sp: float = 8.0 if has_force else 18.0
		if has_force and ci == 0:
			if _is_valid_starfall_spot(base_center.x, base_center.y, spots, min_sp):
				chosen = Vector3(base_center.x, TerrainMath.get_height(base_center.x, base_center.y), base_center.y)
			else:
				for ring_r in [4.0, 8.0, 14.0, 22.0, 32.0]:
					for ang_i in range(12):
						var a: float = (float(ang_i) / 12.0) * TAU
						var tx: float = base_center.x + cos(a) * float(ring_r)
						var tz: float = base_center.y + sin(a) * float(ring_r)
						if _is_valid_starfall_spot(tx, tz, spots, min_sp):
							chosen = Vector3(tx, TerrainMath.get_height(tx, tz), tz)
							break
					if chosen.is_finite():
						break
		if not chosen.is_finite():
			var sample_r: float = 34.0 if has_force else clampf(safe_rad, 36.0, 240.0)
			for _attempt in range(36):
				var ang: float = randf_range(0.0, TAU)
				var rr: float = randf_range(9.0, sample_r) if has_force else sqrt(randf()) * sample_r
				var cx: float = base_center.x + cos(ang) * rr
				var cz: float = base_center.y + sin(ang) * rr
				if _is_valid_starfall_spot(cx, cz, spots, min_sp):
					chosen = Vector3(cx, TerrainMath.get_height(cx, cz), cz)
					break
		if not chosen.is_finite():
			for fb_ring in [12.0, 22.0, 36.0, 52.0]:
				for fb_i in range(16):
					var fba: float = (float(fb_i) / 16.0) * TAU + float(ci) * 0.4
					var fx: float = safe_center.x + cos(fba) * float(fb_ring)
					var fz: float = safe_center.y + sin(fba) * float(fb_ring)
					if _is_valid_starfall_spot(fx, fz, spots, 6.0):
						chosen = Vector3(fx, TerrainMath.get_height(fx, fz), fz)
						break
				if chosen.is_finite():
					break
		if not chosen.is_finite():
			var fx_last: float = safe_center.x + float(ci + 1) * 8.5
			var fz_last: float = safe_center.y - 12.0
			var fy_last: float = maxf(TerrainMath.get_height(fx_last, fz_last), GameConfig.WATER_LEVEL + 1.2)
			chosen = Vector3(fx_last, fy_last, fz_last)
		spots.append(chosen)
	return spots


func spawn_konpeito_starfall_authority(force_center: Vector3 = Vector3.INF) -> int:
	for i in range(starfall_crystals.size() - 1, -1, -1):
		var prev_sc: Dictionary = starfall_crystals[i]
		if bool(prev_sc.get("harvested", false)) or float(prev_sc.get("ttl", 0.0)) <= 0.0:
			var pnd: Node3D = prev_sc.get("node") as Node3D
			if is_instance_valid(pnd):
				pnd.queue_free()
			starfall_crystals.remove_at(i)

	set_dynamic_weather("konpeito_starfall")
	_announce_starfall_event_local()
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_starfall_event_banner.rpc()

	var spots: Array[Vector3] = _pick_starfall_crystal_spots(STARFALL_CRYSTALS_PER_WAVE, force_center)
	var spawned_count: int = 0
	for i in range(spots.size()):
		var cpos: Vector3 = spots[i]
		var is_gold: bool = (i == 0)
		var cid: int = _next_starfall_crystal_id
		_next_starfall_crystal_id += 1
		var nd: Node3D = _spawn_starfall_crystal_local(cid, cpos, is_gold)
		if nd != null:
			spawned_count += 1
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_spawn_starfall_crystal.rpc(cid, cpos, is_gold)
	if hud != null:
		hud.refresh_world_status()
	return spawned_count


func _announce_starfall_event_local() -> void:
	AudioManager.play_sfx("starfall_event_chime", -2.0)
	if is_instance_valid(local_player):
		_vfx_spawn_petal_motes(local_player.global_position + Vector3(0.0, 2.8, 0.0), Color(1.0, 0.78, 0.94), 16, 6.2, 2.2, 1.4)
	if hud != null:
		hud.push_kill_feed(GameConfig.tr_keyed("☄️ Konpeito Starfall! Harvest Star Crystals for Shards & Legendary loot!", "☄️ ฝนดาวตกคอนเปโตะโปรยปราย! รีบเก็บผลึกดาวรับ Shards & อาวุธตำนาน!"), Color(1.0, 0.80, 0.94))
		if hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("☄️ Konpeito Starfall! Harvest Star Crystals for Shards & Legendary loot!", "☄️ ฝนดาวตกคอนเปโตะโปรยปราย! รีบเก็บผลึกดาวรับ Shards & อาวุธตำนาน!"), Color(1.0, 0.80, 0.94))
		hud.refresh_world_status()


func _spawn_starfall_crystal_local(cid: int, pos: Vector3, is_golden: bool) -> Node3D:
	var holder := Node3D.new()
	holder.name = "KonpeitoStarfallCrystal_%d" % cid
	holder.position = pos
	holder.set_meta("starfall_crystal", true)
	holder.set_meta("starfall_crystal_id", cid)
	holder.set_meta("is_golden", is_golden)
	add_child(holder)

	var model_path := "res://assets/models/custom/ghibli_konpeito_meteor_crystal.glb"
	var loaded_glb: bool = false
	if ResourceLoader.exists(model_path):
		var ps: PackedScene = load(model_path) as PackedScene
		if ps != null:
			var inst := ps.instantiate() as Node3D
			if inst != null:
				inst.name = "KonpeitoMeteorModel"
				inst.scale = Vector3.ONE * (1.22 if is_golden else 1.05)
				holder.add_child(inst)
				loaded_glb = true
	if not loaded_glb:
		var crater_mat := StandardMaterial3D.new()
		crater_mat.albedo_color = Color(0.32, 0.28, 0.36)
		crater_mat.roughness = 0.86
		var crater_m := CylinderMesh.new()
		crater_m.top_radius = 1.05
		crater_m.bottom_radius = 1.35
		crater_m.height = 0.36
		crater_m.radial_segments = 12
		crater_m.material = crater_mat
		var crater_mi := MeshInstance3D.new()
		crater_mi.name = "KonpeitoFallbackCrater"
		crater_mi.mesh = crater_m
		crater_mi.material_override = crater_mat
		crater_mi.position = Vector3(0.0, 0.16, 0.0)
		holder.add_child(crater_mi)

		var star_mat := StandardMaterial3D.new()
		var sc_col: Color = Color(1.0, 0.86, 0.30) if is_golden else Color(1.0, 0.72, 0.90)
		star_mat.albedo_color = sc_col
		star_mat.emission_enabled = true
		star_mat.emission = sc_col
		star_mat.emission_energy_multiplier = 2.0
		star_mat.roughness = 0.22
		var star_m := SphereMesh.new()
		star_m.radius = 0.68 if is_golden else 0.56
		star_m.height = 1.48 if is_golden else 1.24
		star_m.radial_segments = 8
		star_m.rings = 6
		star_m.material = star_mat
		var star_mi := MeshInstance3D.new()
		star_mi.name = "KonpeitoFallbackCrystal"
		star_mi.mesh = star_m
		star_mi.material_override = star_mat
		star_mi.position = Vector3(0.0, 0.92, 0.0)
		holder.add_child(star_mi)

	# Glowing base ring (radiant gold for Golden Konpeito, mint-pink pastel for regular, NULL_MAT=0!)
	var ring_mat := StandardMaterial3D.new()
	var ring_col: Color = Color(1.0, 0.86, 0.28, 0.82) if is_golden else Color(0.76, 0.98, 0.90, 0.76)
	ring_mat.albedo_color = ring_col
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(ring_col.r, ring_col.g, ring_col.b)
	ring_mat.emission_energy_multiplier = 2.4
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 1.15
	ring_m.outer_radius = 1.42
	ring_m.rings = 24
	ring_m.ring_segments = 8
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "StarfallBaseRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, 0.14, 0.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(ring_mi)

	# Slender wispy pastel sky-beam rising cleanly above both crystal (Y<=2.0m) & label (Y=2.65m): Y = 3.35..25.95m (NULL_MAT=0!)
	var beam_mat := StandardMaterial3D.new()
	var beam_col: Color = Color(1.0, 0.88, 0.36, 0.20) if is_golden else Color(1.0, 0.74, 0.94, 0.17)
	beam_mat.albedo_color = beam_col
	beam_mat.emission_enabled = true
	beam_mat.emission = Color(beam_col.r, beam_col.g, beam_col.b)
	beam_mat.emission_energy_multiplier = 1.55
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	beam_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var beam_m := CylinderMesh.new()
	beam_m.top_radius = 0.14 if is_golden else 0.11
	beam_m.bottom_radius = 0.18 if is_golden else 0.14
	beam_m.height = 22.6
	beam_m.cap_bottom = false
	beam_m.cap_top = false
	beam_m.radial_segments = 12
	beam_m.material = beam_mat
	var beam_mi := MeshInstance3D.new()
	beam_mi.name = "StarfallSkyBeam"
	beam_mi.mesh = beam_m
	beam_mi.material_override = beam_mat
	beam_mi.position = Vector3(0.0, 14.65, 0.0)
	beam_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(beam_mi)

	var lgt := OmniLight3D.new()
	lgt.name = "StarfallCrystalLight"
	lgt.position = Vector3(0.0, 1.8, 0.0)
	lgt.light_color = Color(1.0, 0.86, 0.34) if is_golden else Color(1.0, 0.76, 0.94)
	lgt.light_energy = 3.2 if is_golden else 2.4
	lgt.omni_range = 15.0
	holder.add_child(lgt)

	var lbl := Label3D.new()
	lbl.name = "StarfallCrystalLabel"
	lbl.text = "☄️ ผลึกดาวทอง [E]" if is_golden else "☄️ ผลึกดาวคอนเปโตะ [E]"
	lbl.position = Vector3(0.0, 2.65, 0.0)
	lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	lbl.font_size = 38
	lbl.pixel_size = 0.0084
	lbl.outline_size = 10
	lbl.modulate = Color(1.0, 0.92, 0.42) if is_golden else Color(1.0, 0.82, 0.96)
	lbl.outline_modulate = Color(0.18, 0.10, 0.04, 0.95) if is_golden else Color(0.18, 0.06, 0.16, 0.95)
	holder.add_child(lbl)

	# Landing impact ripple & sparkle motes
	spawn_aoe_ring(pos + Vector3(0.0, 0.18, 0.0), Color(1.0, 0.86, 0.32) if is_golden else Color(1.0, 0.74, 0.94), 4.6)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.0, 0.0), Color(1.0, 0.88, 0.38) if is_golden else Color(1.0, 0.78, 0.94), 10, 2.8, 3.0, 1.1)

	starfall_crystals.append({
		"id": cid,
		"pos": pos,
		"node": holder,
		"is_golden": is_golden,
		"harvested": false,
		"ttl": STARFALL_CRYSTAL_TTL
	})
	return holder


func try_harvest_starfall_crystal(actor: Combatant, crystal_id: int = -1) -> Dictionary:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return {"ok": false}
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_harvest_starfall_crystal.rpc_id(1, actor.entity_id, crystal_id)
		return {"ok": true, "pending": true}

	var chosen_idx: int = -1
	var best_d: float = STARFALL_HARVEST_RADIUS + 0.01
	for idx in range(starfall_crystals.size()):
		var sc: Dictionary = starfall_crystals[idx]
		if bool(sc.get("harvested", false)):
			continue
		var sc_id: int = int(sc.get("id", -1))
		if crystal_id >= 0 and sc_id != crystal_id:
			continue
		var cpos: Vector3 = sc.get("pos", Vector3.ZERO)
		var d_xz: float = Vector2(actor.global_position.x - cpos.x, actor.global_position.z - cpos.z).length()
		var d_y: float = absf(actor.global_position.y - cpos.y)
		if d_xz <= STARFALL_HARVEST_RADIUS and d_y <= 4.2 and d_xz < best_d:
			best_d = d_xz
			chosen_idx = idx
	if chosen_idx < 0:
		return {"ok": false}

	var entry: Dictionary = starfall_crystals[chosen_idx]
	var cid: int = int(entry.get("id", -1))
	var cpos: Vector3 = entry.get("pos", Vector3.ZERO)
	var is_gold: bool = bool(entry.get("is_golden", false))

	entry["harvested"] = true
	starfall_crystals[chosen_idx] = entry
	starfall_crystals_harvested += 1

	var gained_shards: int = actor.add_shards(95)
	actor.add_overcharge(25.0, "starfall_crystal")
	actor.hp_potions = mini(5, actor.hp_potions + 1)
	actor.armor_potions = mini(5, actor.armor_potions + 1)
	var spawned_weapon_drop: bool = false
	if is_gold:
		_spawn_pickup_authority(cpos + Vector3(1.1, 0.0, 0.55), "weapon", actor.get_weapon_class(), 3, 0)
		actor.vault_keys += 1
		spawned_weapon_drop = true
	actor.sync_inventory_now()
	actor.emit_signal("stats_changed", actor)

	_apply_starfall_crystal_harvested_local(cid, cpos, is_gold, actor.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_harvest_starfall_crystal.rpc(cid, cpos, is_gold, actor.entity_id)

	return {
		"ok": true,
		"id": cid,
		"is_golden": is_gold,
		"shards": gained_shards,
		"overcharge": actor.overcharge,
		"hp_potions": actor.hp_potions,
		"armor_potions": actor.armor_potions,
		"vault_keys": actor.vault_keys,
		"spawned_weapon": spawned_weapon_drop,
		"pos": cpos
	}


func _apply_starfall_crystal_harvested_local(cid: int, cpos: Vector3, is_golden: bool, harvester_id: int) -> void:
	for idx in range(starfall_crystals.size()):
		var sc: Dictionary = starfall_crystals[idx]
		if int(sc.get("id", -1)) == cid:
			sc["harvested"] = true
			var nd: Node3D = sc.get("node") as Node3D
			if is_instance_valid(nd):
				nd.queue_free()
			sc["node"] = null
			starfall_crystals[idx] = sc
			break

	AudioManager.play_sfx_3d("starfall_crystal_harvest", cpos + Vector3(0.0, 1.0, 0.0), -0.5)
	_spawn_konpeito_starburst_vfx(cpos + Vector3(0.0, 0.95, 0.0))
	spawn_aoe_ring(cpos + Vector3(0.0, 0.20, 0.0), Color(1.0, 0.88, 0.30) if is_golden else Color(1.0, 0.74, 0.94), 5.6 if is_golden else 4.5)
	_vfx_spawn_petal_motes(cpos + Vector3(0.0, 1.1, 0.0), Color(1.0, 0.88, 0.34) if is_golden else Color(1.0, 0.78, 0.94), 18, 3.8, 3.6, 1.25)

	if local_player != null and local_player.entity_id == harvester_id and hud != null and hud.has_method("push_combat_popup"):
		if is_golden:
			hud.call("push_combat_popup", GameConfig.tr_keyed("☄️ Golden Star Crystal! +95 Shards • +25% OC • Full Potions • Mythic & Vault Key!", "☄️ เก็บผลึกดาวทองสำเร็จ! +95 Shards • +25% OC • ยาเต็ม • อาวุธตำนาน & กุญแจทอง!"), Color(1.0, 0.88, 0.34))
		else:
			hud.call("push_combat_popup", GameConfig.tr_keyed("☄️ Konpeito Star Crystal! +95 Shards • +25% OC • +1 HP & +1 Armor Potion", "☄️ เก็บผลึกดาวคอนเปโตะ! +95 Shards • +25% OC • +1 ยา HP • +1 ยาเกราะ"), Color(1.0, 0.80, 0.94))
	if is_golden and hud != null:
		var h_c: Combatant = combatants.get(harvester_id) as Combatant
		var h_name: String = h_c.display_name if is_instance_valid(h_c) else "Hero"
		hud.push_kill_feed(GameConfig.tr_keyed("☄️ %s harvested a Golden Konpeito Crystal (Mythic Weapon & Vault Key)!", "☄️ %s เก็บผลึกดาวทองคอนเปโตะ รับอาวุธตำนาน & กุญแจห้องนิรภัย!") % h_name, Color(1.0, 0.88, 0.36))
	if hud != null:
		hud.refresh_world_status()


func _update_starfall_crystals(delta: float) -> void:
	# Round 79: Automatic independent starfall timer disabled in BR (single Phase-Driven WorldEventsDirector governs BR macro!)
	for i in range(starfall_crystals.size() - 1, -1, -1):
		var sc: Dictionary = starfall_crystals[i]
		var ttl: float = float(sc.get("ttl", 0.0)) - delta
		sc["ttl"] = ttl
		var nd: Node3D = sc.get("node") as Node3D
		if not bool(sc.get("harvested", false)) and is_instance_valid(nd):
			var model_nd: Node3D = nd.get_node_or_null("KonpeitoMeteorModel") as Node3D
			if is_instance_valid(model_nd):
				model_nd.rotate_y(delta * 0.95)
			var ring_nd: Node3D = nd.get_node_or_null("StarfallBaseRing") as Node3D
			if is_instance_valid(ring_nd):
				ring_nd.rotate_y(-delta * 1.6)
		if ttl <= 0.0:
			if is_instance_valid(nd):
				nd.queue_free()
			starfall_crystals.remove_at(i)
		else:
			starfall_crystals[i] = sc


@rpc("authority", "call_remote", "reliable")
func _rpc_starfall_event_banner() -> void:
	_announce_starfall_event_local()


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_starfall_crystal(cid: int, pos: Vector3, is_golden: bool) -> void:
	_spawn_starfall_crystal_local(cid, pos, is_golden)
	if hud != null:
		hud.refresh_world_status()


@rpc("any_peer", "reliable")
func _rpc_request_harvest_starfall_crystal(actor_id: int, crystal_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_harvest_starfall_crystal(actor, crystal_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_harvest_starfall_crystal(cid: int, cpos: Vector3, is_golden: bool, harvester_id: int) -> void:
	_apply_starfall_crystal_harvested_local(cid, cpos, is_golden, harvester_id)


func try_trigger_sun_sail_pad(actor: Combatant) -> bool:
	if world_builder == null or not is_instance_valid(actor):
		return false
	if actor.life_state != Combatant.LifeState.HUMAN:
		return false
	if float(_sun_sail_cds.get(actor.entity_id, 0.0)) > 0.0:
		return false
	if not ("sun_sail_pads" in world_builder) or world_builder.sun_sail_pads.is_empty():
		return false

	var chosen_pad: Dictionary = {}
	var best_d: float = 3.01
	for spad_raw in world_builder.sun_sail_pads:
		var spad: Dictionary = spad_raw
		var ppos: Vector3 = spad.get("pos", Vector3.ZERO)
		var d_xz: float = Vector2(actor.global_position.x - ppos.x, actor.global_position.z - ppos.z).length()
		var d_y: float = absf(actor.global_position.y - ppos.y)
		if d_xz <= 3.0 and d_y <= 3.2 and d_xz < best_d:
			best_d = d_xz
			chosen_pad = spad
	if chosen_pad.is_empty():
		return false

	_sun_sail_cds[actor.entity_id] = 4.5
	sun_sail_launches += 1
	var raw_dir: Vector3 = chosen_pad.get("dir", Vector3.FORWARD)
	var launch_dir: Vector3 = Vector3(raw_dir.x, 0.0, raw_dir.z).normalized()
	if launch_dir.length_squared() < 0.01:
		launch_dir = Vector3.FORWARD
	var horiz_boost: Vector3 = launch_dir * 11.5
	if actor.has_method("launch_sun_sail_pad"):
		actor.call("launch_sun_sail_pad", 20.5, horiz_boost)
	else:
		actor.velocity = Vector3(horiz_boost.x, 20.5, horiz_boost.z)
		if "is_gliding" in actor:
			actor.set("is_gliding", true)
	var pad_pos: Vector3 = chosen_pad.get("pos", actor.global_position)
	_play_sun_sail_pad_fx(pad_pos, launch_dir, actor.entity_id)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sun_sail_pad_fx.rpc(pad_pos, launch_dir, actor.entity_id)
	return true


func _play_sun_sail_pad_fx(pos: Vector3, _launch_dir: Vector3, target_id: int) -> void:
	AudioManager.play_sfx_3d("sun_sail_launch", pos + Vector3(0.0, 1.3, 0.0), -0.5)
	spawn_aoe_ring(pos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.86, 0.34), 5.2)
	spawn_aoe_ring(pos + Vector3(0.0, 1.55, 0.0), Color(0.28, 0.94, 0.88), 3.6)
	_vfx_spawn_petal_motes(pos + Vector3(0.0, 1.4, 0.0), Color(1.0, 0.88, 0.42), 16, 3.2, 4.8, 1.2)
	if local_player != null and local_player.entity_id == target_id and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", GameConfig.tr_keyed("⛵ Oasis Sun-Sail Launch! Wind Glider Deployed", "⛵ แท่นใบเรือลมโอเอซิสส่งทะยานสู่ฟ้า (Wind Glider)!"), Color(1.0, 0.90, 0.44))


@rpc("any_peer", "reliable")
func _rpc_request_sun_sail_pad(actor_id: int) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_trigger_sun_sail_pad(actor)


@rpc("authority", "call_remote", "unreliable")
func _rpc_sun_sail_pad_fx(pos: Vector3, launch_dir: Vector3, target_id: int) -> void:
	_play_sun_sail_pad_fx(pos, launch_dir, target_id)


# --- ROUND 63: SPIRIT NIGHT-MARKET STALLS & MOON-FESTIVAL SKY LANTERN ALTARS ---

func get_night_market_cd(actor_id: int, stall_id: String) -> float:
	if actor_id < 0 or stall_id.is_empty():
		return 0.0
	var cd_key: String = "%d:%s" % [actor_id, stall_id]
	return maxf(0.0, float(_night_market_cds.get(cd_key, 0.0)))


func get_sky_lantern_altar_cd(altar_id: String) -> float:
	if altar_id.is_empty():
		return 0.0
	return maxf(0.0, float(_sky_lantern_cds.get(altar_id, 0.0)))


func try_buy_night_market_dish(actor: Combatant, stall_id: String = "") -> Dictionary:
	var fail: Dictionary = {"ok": false, "reason": "invalid", "stall_id": stall_id, "cost": 0, "duo_shared": false, "cd_left": 0.0}
	if not is_cozy_vending_enabled():
		fail["reason"] = "disabled_in_br"
		return fail
	if world_builder == null or not is_instance_valid(actor):
		return fail
	if actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
		fail["reason"] = "invalid_state"
		return fail
	if not ("night_market_stalls" in world_builder) or world_builder.night_market_stalls.is_empty():
		fail["reason"] = "no_stalls"
		return fail

	var chosen: Dictionary = {}
	var best_d: float = NIGHT_MARKET_RADIUS + 0.05
	for st_raw in world_builder.night_market_stalls:
		var st: Dictionary = st_raw
		var sid_c: String = String(st.get("id", ""))
		if not stall_id.is_empty() and sid_c != stall_id:
			continue
		var st_nd: Node3D = st.get("node") as Node3D
		var st_pos: Vector3 = st_nd.global_position if is_instance_valid(st_nd) else (st.get("pos", Vector3.ZERO) as Vector3)
		var d_xz: float = Vector2(actor.global_position.x - st_pos.x, actor.global_position.z - st_pos.z).length()
		var d_y: float = absf(actor.global_position.y - st_pos.y)
		if d_xz <= NIGHT_MARKET_RADIUS and d_y <= 4.0 and d_xz < best_d:
			best_d = d_xz
			chosen = st
	if chosen.is_empty():
		fail["reason"] = "out_of_range"
		return fail

	var sid: String = String(chosen.get("id", ""))
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_buy_night_market_dish.rpc_id(1, actor.entity_id, sid)
		return {"ok": true, "pending_rpc": true, "stall_id": sid, "cost": 0, "duo_shared": false, "cd_left": 0.0}

	var rem_cd: float = get_night_market_cd(actor.entity_id, sid)
	if rem_cd > 0.0:
		if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ Ramen stall simmering fresh broth (%ds)", "⏳ ร้านราเมงกำลังเคี่ยวน้ำซุปรอบใหม่ (%d วิ)") % int(ceil(rem_cd)), Color(1.0, 0.80, 0.48))
		return {"ok": false, "reason": "cooldown", "stall_id": sid, "cost": 0, "duo_shared": false, "cd_left": rem_cd}

	var is_free_tour: bool = (GameConfig.match_pace == "explore")
	var cost: int = 0 if is_free_tour else NIGHT_MARKET_COST_SHARDS
	if actor.shards < cost:
		if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🍜 Needs %d Shards for Ramen & Dango (Have %d)", "🍜 ต้องใช้ %d Shards เพื่อซื้อราเมงและดังโงะ (มี %d)") % [cost, actor.shards], Color(1.0, 0.72, 0.44))
		return {"ok": false, "reason": "insufficient_shards", "stall_id": sid, "cost": cost, "duo_shared": false, "cd_left": 0.0}

	if cost > 0:
		actor.shards -= cost
	var cd_key: String = "%d:%s" % [actor.entity_id, sid]
	_night_market_cds[cd_key] = NIGHT_MARKET_STALL_CD
	night_market_dishes_bought += 1
	actor.apply_festival_vigor_authority(Combatant.FESTIVAL_VIGOR_DURATION)

	var duo_shared: bool = false
	var partner_id: int = -1
	var partner: Combatant = get_duo_partner_for(actor)
	if is_instance_valid(partner) and partner.global_position.distance_to(actor.global_position) <= 20.0:
		duo_shared = true
		partner_id = partner.entity_id
		var p_prev_hp: float = partner.hp
		var p_prev_arm: float = partner.armor
		partner.hp = minf(partner.max_hp, partner.hp + 175.0)
		partner.armor = minf(partner.max_armor, partner.armor + 125.0)
		var p_ghp: int = int(round(partner.hp - p_prev_hp))
		var p_garm: int = int(round(partner.armor - p_prev_arm))
		if p_ghp > 0:
			show_heal_number_all(partner.global_position + Vector3(-0.24, 2.0, 0.0), p_ghp, true)
		if p_garm > 0:
			show_heal_number_all(partner.global_position + Vector3(0.24, 1.85, 0.0), p_garm, false)
		partner.sync_inventory_now()
		partner.emit_signal("stats_changed", partner)

	var stall_nd: Node3D = chosen.get("node") as Node3D
	var stall_pos: Vector3 = stall_nd.global_position if is_instance_valid(stall_nd) else (chosen.get("pos", actor.global_position) as Vector3)
	_play_night_market_purchase_local(actor.entity_id, sid, stall_pos, partner_id, is_free_tour)
	var share_note: String = GameConfig.tr_keyed(" (+Shared with Partner!)", " (+แบ่งครึ่งชามให้คู่หู!)") if duo_shared else ""
	_push_feed_all(GameConfig.tr_keyed("🍜 %s enjoyed Night Market Ramen & Dango! (+350 HP/+250 Armor • 30s Festival Vigor)%s", "🍜 %s อุดหนุนราเมงและดังโงะตลาดค่ำ! (+350 HP/+250 เกราะ • พลังเทศกาล 30 วิ)%s") % [actor.display_name, share_note])
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_buy_night_market_dish.rpc(actor.entity_id, sid, stall_pos, partner_id, is_free_tour)
	return {"ok": true, "reason": "", "stall_id": sid, "cost": cost, "duo_shared": duo_shared, "cd_left": NIGHT_MARKET_STALL_CD}


func _spawn_festival_golden_sparkles(origin: Vector3) -> void:
	if not is_inside_tree():
		return
	var spark_root := Node3D.new()
	spark_root.name = "NightMarketGoldenSparkles"
	spark_root.position = origin
	add_child(spark_root)

	var spark_mat := StandardMaterial3D.new()
	spark_mat.albedo_color = Color(1.0, 0.90, 0.46, 0.94)
	spark_mat.emission_enabled = true
	spark_mat.emission = Color(1.0, 0.72, 0.24)
	spark_mat.emission_energy_multiplier = 2.6
	spark_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	spark_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	for i in range(10):
		var ang: float = (float(i) / 10.0) * TAU + randf_range(-0.2, 0.2)
		var rad: float = randf_range(0.45, 1.55)
		var sm := SphereMesh.new()
		sm.radius = 0.08
		sm.height = 0.16
		sm.radial_segments = 8
		sm.rings = 5
		sm.material = spark_mat
		var smi := MeshInstance3D.new()
		smi.name = "FestivalSpark_%d" % i
		smi.mesh = sm
		smi.material_override = spark_mat
		smi.position = Vector3(cos(ang) * 0.35, 0.2, sin(ang) * 0.35)
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		spark_root.add_child(smi)
		var tw := create_tween()
		tw.set_parallel(true)
		tw.tween_property(smi, "position", Vector3(cos(ang) * rad, randf_range(1.6, 2.8), sin(ang) * rad), 0.95).set_ease(Tween.EASE_OUT)
		tw.tween_property(smi, "scale", Vector3.ONE * 0.05, 0.95).set_ease(Tween.EASE_IN)
	var cleanup_tw := create_tween()
	cleanup_tw.tween_interval(1.05)
	cleanup_tw.tween_callback(spark_root.queue_free)


func _play_night_market_purchase_local(actor_id: int, stall_id: String, stall_pos: Vector3, partner_id: int, is_free_tour: bool) -> void:
	var act_raw: Variant = combatants.get(actor_id, null)
	var actor: Combatant = act_raw as Combatant if (act_raw is Combatant and is_instance_valid(act_raw)) else null
	var act_pos: Vector3 = actor.global_position if is_instance_valid(actor) else stall_pos
	AudioManager.play_sfx_3d("night_market_bell", stall_pos + Vector3(0.0, 1.8, 0.0), -1.0)
	AudioManager.play_sfx_3d("festival_dango_heal", act_pos + Vector3(0.0, 1.3, 0.0), -1.5)
	spawn_aoe_ring(act_pos + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.78, 0.34), 3.6)
	_spawn_festival_golden_sparkles(stall_pos + Vector3(0.0, 1.3, 0.0))
	_vfx_spawn_petal_motes(act_pos + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.84, 0.38), 14, 2.2, 2.6, 1.15)
	if partner_id > 0:
		var p_raw: Variant = combatants.get(partner_id, null)
		if p_raw is Combatant and is_instance_valid(p_raw):
			var partner: Combatant = p_raw as Combatant
			spawn_aoe_ring(partner.global_position + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.82, 0.44), 2.8)
			_vfx_spawn_petal_motes(partner.global_position + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.86, 0.50), 10, 1.8, 2.2, 1.0)
			if local_player != null and partner == local_player and hud != null and hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🍡 Partner shared warm Dango! (+175 HP • +125 Armor)", "🍡 คู่หูแบ่งดังโงะอุ่นๆ ให้! (+175 HP • +125 เกราะ)"), Color(1.0, 0.88, 0.52))
	if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
		var free_tag: String = GameConfig.tr_keyed("Free ", "ฟรี! ") if is_free_tour else ""
		hud.call("push_combat_popup", GameConfig.tr_keyed("🍜 Warm %sRamen & Dango! (+350 HP • +250 Armor • +10%% Fire Rate • +8%% Speed 30s)", "🍜 อิ่มอุ่น%sราเมงและดังโงะ! (+350 HP • +250 เกราะ • +10%% ยิงไว • +8%% วิ่งไว 30 วิ)") % free_tag, Color(1.0, 0.88, 0.46))
	if NetworkManager.is_networked and not multiplayer.is_server() and not stall_id.is_empty():
		_night_market_cds["%d:%s" % [actor_id, stall_id]] = NIGHT_MARKET_STALL_CD


@rpc("any_peer", "reliable")
func _rpc_request_buy_night_market_dish(actor_id: int, stall_id: String) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_buy_night_market_dish(actor, stall_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_buy_night_market_dish(actor_id: int, stall_id: String, stall_pos: Vector3, partner_id: int, is_free_tour: bool) -> void:
	night_market_dishes_bought += 1
	_play_night_market_purchase_local(actor_id, stall_id, stall_pos, partner_id, is_free_tour)


func try_release_sky_lanterns(actor: Combatant, altar_id: String = "") -> Dictionary:
	var fail: Dictionary = {"ok": false, "reason": "invalid", "altar_id": altar_id, "revealed_count": 0, "revealed_ids": [], "lantern_count": 0, "duo_shared": false, "cd_left": 0.0}
	if not is_cozy_vending_enabled():
		fail["reason"] = "disabled_in_br"
		return fail
	if world_builder == null or not is_instance_valid(actor):
		return fail
	if actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
		fail["reason"] = "invalid_state"
		return fail
	if not ("sky_lantern_altars" in world_builder) or world_builder.sky_lantern_altars.is_empty():
		fail["reason"] = "no_altars"
		return fail

	var chosen: Dictionary = {}
	var best_d: float = SKY_LANTERN_ALTAR_RADIUS + 0.05
	for alt_raw in world_builder.sky_lantern_altars:
		var alt: Dictionary = alt_raw
		var aid_c: String = String(alt.get("id", ""))
		if not altar_id.is_empty() and aid_c != altar_id:
			continue
		var alt_nd: Node3D = alt.get("node") as Node3D
		var alt_pos: Vector3 = alt_nd.global_position if is_instance_valid(alt_nd) else (alt.get("pos", Vector3.ZERO) as Vector3)
		var d_xz: float = Vector2(actor.global_position.x - alt_pos.x, actor.global_position.z - alt_pos.z).length()
		var d_y: float = absf(actor.global_position.y - alt_pos.y)
		if d_xz <= SKY_LANTERN_ALTAR_RADIUS and d_y <= 4.0 and d_xz < best_d:
			best_d = d_xz
			chosen = alt
	if chosen.is_empty():
		fail["reason"] = "out_of_range"
		return fail

	var aid: String = String(chosen.get("id", ""))
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_release_sky_lanterns.rpc_id(1, actor.entity_id, aid)
		return {"ok": true, "pending_rpc": true, "altar_id": aid, "revealed_count": 0, "revealed_ids": [], "lantern_count": SKY_LANTERN_FLOCK_COUNT, "duo_shared": false, "cd_left": 0.0}

	var rem_cd: float = get_sky_lantern_altar_cd(aid)
	if rem_cd > 0.0:
		if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ Sky Lantern Altar preparing fresh lanterns (%ds)", "⏳ แท่นปล่อยโคมลอยกำลังเตรียมโคมชุดใหม่ (%d วิ)") % int(ceil(rem_cd)), Color(1.0, 0.80, 0.48))
		return {"ok": false, "reason": "cooldown", "altar_id": aid, "revealed_count": 0, "revealed_ids": [], "lantern_count": 0, "duo_shared": false, "cd_left": rem_cd}

	_sky_lantern_cds[aid] = SKY_LANTERN_ALTAR_CD
	sky_lanterns_released += 1

	var alt_nd_c: Node3D = chosen.get("node") as Node3D
	var altar_pos: Vector3 = alt_nd_c.global_position if is_instance_valid(alt_nd_c) else (chosen.get("pos", actor.global_position) as Vector3)
	var altar_name: String = String(chosen.get("name", "แท่นปล่อยโคมลอย"))

	# Round 79: Pure recon + Overcharge reward (0 passive Shards!)
	actor.add_overcharge(30.0, "sky_lantern_altar")
	actor.sync_inventory_now()
	var duo_shared: bool = false
	var partner: Combatant = get_duo_partner_for(actor)
	if is_instance_valid(partner):
		duo_shared = true
		partner.add_overcharge(30.0, "sky_lantern_altar")
		partner.sync_inventory_now()
		if local_player != null and partner == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("🏮 Partner released Sky Lanterns! (+30 OC • 85m Radar Scan!)", "🏮 คู่หูปล่อยโคมลอยขอพร! รับ +30 OC • สแกนศัตรู 85 ม.!"), Color(1.0, 0.88, 0.44))

	# Reveal all living enemies within 85.0m for 8.0s!
	var revealed_ids: Array[int] = []
	for c_raw in combatants.values():
		if not (c_raw is Combatant) or not is_instance_valid(c_raw):
			continue
		var other: Combatant = c_raw as Combatant
		if other.entity_id == actor.entity_id or other.team_id == actor.team_id or other.life_state == Combatant.LifeState.ELIMINATED:
			continue
		var d_xz_e: float = Vector2(other.global_position.x - altar_pos.x, other.global_position.z - altar_pos.z).length()
		if d_xz_e <= SKY_LANTERN_REVEAL_RADIUS:
			revealed_ids.append(other.entity_id)

	var spawned_flock: Array[Node3D] = _play_sky_lantern_release_local(actor.entity_id, actor.team_id, aid, altar_pos, revealed_ids)
	var rev_msg: String = (GameConfig.tr_keyed("%d enemies revealed within 85m!", "ตรวจพบศัตรู %d คนในระยะ 85 ม.!") % revealed_ids.size()) if not revealed_ids.is_empty() else GameConfig.tr_keyed("85m area clear!", "รอบบริเวณ 85 ม. ปลอดโปร่ง!")
	_push_feed_all(GameConfig.tr_keyed("🏮 %s released %d Sky Lanterns at %s! (+30 OC • %s)", "🏮 %s ปล่อยโคมลอยขอพรทั้ง %d ดวงที่%s! (+30 OC • %s)") % [actor.display_name, spawned_flock.size(), altar_name, rev_msg])
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_release_sky_lanterns.rpc(actor.entity_id, actor.team_id, aid, altar_pos, revealed_ids)
	return {
		"ok": true,
		"reason": "",
		"altar_id": aid,
		"revealed_count": revealed_ids.size(),
		"revealed_ids": revealed_ids,
		"lantern_count": spawned_flock.size(),
		"duo_shared": duo_shared,
		"cd_left": SKY_LANTERN_ALTAR_CD
	}


func _ensure_vfx_materials_recursive(node: Node, fallback_mat: StandardMaterial3D) -> void:
	if node == null or fallback_mat == null:
		return
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.material_override == null:
			for si in range(mi.mesh.get_surface_count()):
				if mi.get_active_material(si) == null:
					mi.set_surface_override_material(si, fallback_mat)
	for ch in node.get_children():
		_ensure_vfx_materials_recursive(ch, fallback_mat)


func _spawn_sky_lantern_flock(origin: Vector3) -> Array[Node3D]:
	var spawned: Array[Node3D] = []
	if not is_inside_tree():
		return spawned

	var lan_path: String = "res://assets/models/custom/ghibli_floating_sky_lantern.glb"
	var lan_ps: PackedScene = load(lan_path) if ResourceLoader.exists(lan_path) else null

	var paper_mat := StandardMaterial3D.new()
	paper_mat.albedo_color = Color(1.0, 0.88, 0.46)
	paper_mat.emission_enabled = true
	paper_mat.emission = Color(1.0, 0.68, 0.20)
	paper_mat.emission_energy_multiplier = 2.8
	paper_mat.roughness = 0.55

	var rim_mat := StandardMaterial3D.new()
	rim_mat.albedo_color = Color(0.56, 0.24, 0.12)
	rim_mat.roughness = 0.72

	for i in range(SKY_LANTERN_FLOCK_COUNT):
		var ang: float = (float(i) / float(SKY_LANTERN_FLOCK_COUNT)) * TAU
		var start_r: float = 0.45 if i == 0 else (1.15 + float(i % 2) * 0.55)
		var start_pos := origin + Vector3(cos(ang) * start_r, 2.0 + float(i) * 0.28, sin(ang) * start_r)

		var holder := Node3D.new()
		holder.name = "ReleasedSkyLantern_%d_%d" % [sky_lanterns_released, i]
		holder.position = start_pos
		holder.rotation_degrees = Vector3(0.0, float(i) * 51.0, 0.0)
		add_child(holder)

		var added_glb: bool = false
		if lan_ps != null:
			var inst := lan_ps.instantiate() as Node3D
			if inst != null:
				inst.scale = Vector3.ONE * (0.95 + float(i % 3) * 0.14)
				holder.add_child(inst)
				_ensure_vfx_materials_recursive(inst, paper_mat)
				added_glb = true
		if not added_glb:
			var body_m := CylinderMesh.new()
			body_m.top_radius = 0.34
			body_m.bottom_radius = 0.24
			body_m.height = 0.64
			body_m.radial_segments = 12
			body_m.material = paper_mat
			var body_mi := MeshInstance3D.new()
			body_mi.name = "SkyLanternPaperBody"
			body_mi.mesh = body_m
			body_mi.material_override = paper_mat
			body_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(body_mi)

			var cap_m := CylinderMesh.new()
			cap_m.top_radius = 0.26
			cap_m.bottom_radius = 0.28
			cap_m.height = 0.06
			cap_m.radial_segments = 12
			cap_m.material = rim_mat
			var cap_mi := MeshInstance3D.new()
			cap_mi.name = "SkyLanternWoodRim"
			cap_mi.mesh = cap_m
			cap_mi.material_override = rim_mat
			cap_mi.position = Vector3(0.0, -0.32, 0.0)
			cap_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			holder.add_child(cap_mi)

		_rising_sky_lanterns.append({
			"node": holder,
			"start": start_pos,
			"elapsed": 0.0,
			"duration": SKY_LANTERN_RISE_DURATION,
			"rise_h": SKY_LANTERN_RISE_HEIGHT + float(i % 3) * 2.2,
			"sway_phase": float(i) * 0.95,
			"sway_amp": 1.15 + float(i % 3) * 0.45,
			"drift_dir": Vector2(cos(ang + 0.4), sin(ang + 0.4))
		})
		spawned.append(holder)
	return spawned


func _update_rising_sky_lanterns(delta: float) -> void:
	for i in range(_rising_sky_lanterns.size() - 1, -1, -1):
		var item: Dictionary = _rising_sky_lanterns[i]
		var nd: Node3D = item.get("node") as Node3D
		var elapsed: float = float(item.get("elapsed", 0.0)) + delta
		var dur: float = maxf(0.1, float(item.get("duration", SKY_LANTERN_RISE_DURATION)))
		if not is_instance_valid(nd) or elapsed >= dur:
			if is_instance_valid(nd):
				nd.queue_free()
			_rising_sky_lanterns.remove_at(i)
			continue
		item["elapsed"] = elapsed
		var t: float = clampf(elapsed / dur, 0.0, 1.0)
		var ease_y: float = t * (1.25 - 0.25 * t)
		var start_p: Vector3 = item.get("start", Vector3.ZERO) as Vector3
		var rise_h: float = float(item.get("rise_h", SKY_LANTERN_RISE_HEIGHT))
		var phase: float = float(item.get("sway_phase", 0.0))
		var amp: float = float(item.get("sway_amp", 1.2))
		var ddir: Vector2 = item.get("drift_dir", Vector2.RIGHT) as Vector2
		var sway_x: float = sin(elapsed * 1.45 + phase) * amp + ddir.x * (t * 4.5)
		var sway_z: float = cos(elapsed * 1.20 + phase) * amp + ddir.y * (t * 4.5)
		nd.position = Vector3(start_p.x + sway_x, start_p.y + rise_h * ease_y, start_p.z + sway_z)
		nd.rotate_y(delta * 0.45)
		if t > 0.85:
			var fade_sc: float = maxf(0.05, 1.0 - (t - 0.85) / 0.15)
			nd.scale = Vector3.ONE * fade_sc
		_rising_sky_lanterns[i] = item


func _play_sky_lantern_release_local(actor_id: int, actor_team: int, altar_id: String, altar_pos: Vector3, revealed_ids: Array) -> Array[Node3D]:
	var flock: Array[Node3D] = _spawn_sky_lantern_flock(altar_pos)
	AudioManager.play_sfx_3d("sky_lantern_release", altar_pos + Vector3(0.0, 2.2, 0.0), -0.5)
	AudioManager.play_sfx_3d("festival_taiko_flourish", altar_pos + Vector3(0.0, 1.5, 0.0), -2.0)
	spawn_aoe_ring(altar_pos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.82, 0.30), 6.4)
	spawn_aoe_ring(altar_pos + Vector3(0.0, 1.85, 0.0), Color(1.0, 0.62, 0.78), 4.2)
	_vfx_spawn_petal_motes(altar_pos + Vector3(0.0, 2.0, 0.0), Color(1.0, 0.76, 0.84), 20, 3.6, 4.8, 1.45)

	if local_player == null or actor_team == local_player.team_id:
		for eid_raw in revealed_ids:
			var eid: int = int(eid_raw)
			sky_lantern_revealed_enemies[eid] = maxf(float(sky_lantern_revealed_enemies.get(eid, 0.0)), SKY_LANTERN_REVEAL_DURATION)
	if NetworkManager.is_networked and not multiplayer.is_server() and not altar_id.is_empty():
		_sky_lantern_cds[altar_id] = SKY_LANTERN_ALTAR_CD
	if local_player != null and local_player.entity_id == actor_id and hud != null and hud.has_method("push_combat_popup"):
		var rev_txt: String = (GameConfig.tr_keyed("%d enemies revealed on map for 8s!", "พบศัตรู %d คนบนแผนที่ 8 วิ!") % revealed_ids.size()) if not revealed_ids.is_empty() else GameConfig.tr_keyed("85m radius clear!", "รอบ 85 ม. ปลอดศัตรู!")
		hud.call("push_combat_popup", GameConfig.tr_keyed("🏮 Released 7 Sky Lanterns! (+30 OC • %s)", "🏮 ปล่อยโคมลอย 7 ดวงสำเร็จ! (+30 OC • %s)") % rev_txt, Color(1.0, 0.90, 0.44))
	if hud != null:
		hud.refresh_world_status()
	return flock


@rpc("any_peer", "reliable")
func _rpc_request_release_sky_lanterns(actor_id: int, altar_id: String) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_release_sky_lanterns(actor, altar_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_release_sky_lanterns(actor_id: int, actor_team: int, altar_id: String, altar_pos: Vector3, revealed_ids: Array) -> void:
	sky_lanterns_released += 1
	_play_sky_lantern_release_local(actor_id, actor_team, altar_id, altar_pos, revealed_ids)


# --- ROUND 64: 3 AERIAL SKY-GLIDER WIND-RING COURSES & 3 ENCHANTED GHIBLI WISHING WELLS ---

func get_sky_ring_cd(actor_id: int, ring_id: String) -> float:
	if actor_id < 0 or ring_id.is_empty():
		return 0.0
	var cd_key: String = "%d:%s" % [actor_id, ring_id]
	return maxf(0.0, float(_sky_ring_cds.get(cd_key, 0.0)))


func try_trigger_sky_ring(actor: Combatant, ring_id: String = "") -> Dictionary:
	var fail: Dictionary = {"ok": false, "reason": "invalid", "ring_id": ring_id, "course_id": "", "combo": 0, "sky_ace": false, "shards_gained": 0, "cd_left": 0.0}
	if world_builder == null or not is_instance_valid(actor):
		return fail
	if actor.life_state != Combatant.LifeState.HUMAN:
		fail["reason"] = "invalid_state"
		return fail
	if not ("sky_glider_rings" in world_builder) or world_builder.sky_glider_rings.is_empty():
		fail["reason"] = "no_rings"
		return fail

	var chosen: Dictionary = {}
	var best_d: float = SKY_RING_TRIGGER_RADIUS + 0.05
	for sr_raw in world_builder.sky_glider_rings:
		var sr: Dictionary = sr_raw
		var rid_c: String = String(sr.get("id", ""))
		if not ring_id.is_empty() and rid_c != ring_id:
			continue
		var sr_nd: Node3D = sr.get("node") as Node3D
		var rpos: Vector3 = sr_nd.global_position if is_instance_valid(sr_nd) else (sr.get("pos", Vector3.ZERO) as Vector3)
		var d_ring: float = actor.global_position.distance_to(rpos)
		if d_ring <= SKY_RING_TRIGGER_RADIUS and d_ring < best_d:
			best_d = d_ring
			chosen = sr
	if chosen.is_empty():
		fail["reason"] = "out_of_range"
		return fail

	var rid: String = String(chosen.get("id", ""))
	var cid: String = String(chosen.get("course_id", ""))
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_sky_ring_boost.rpc_id(1, actor.entity_id, rid)
		return {"ok": true, "pending_rpc": true, "ring_id": rid, "course_id": cid, "combo": actor.sky_ring_combo, "sky_ace": false, "shards_gained": 0, "cd_left": 0.0}

	var rem_cd: float = get_sky_ring_cd(actor.entity_id, rid)
	if rem_cd > 0.0:
		return {"ok": false, "reason": "cooldown", "ring_id": rid, "course_id": cid, "combo": actor.sky_ring_combo, "sky_ace": false, "shards_gained": 0, "cd_left": rem_cd}

	var cd_key: String = "%d:%s" % [actor.entity_id, rid]
	_sky_ring_cds[cd_key] = SKY_RING_PER_CD
	sky_rings_flown += 1

	var raw_dir: Vector3 = chosen.get("dir", Vector3.FORWARD) as Vector3
	var forward_dir: Vector3 = Vector3(raw_dir.x, 0.0, raw_dir.z)
	forward_dir = forward_dir.normalized() if forward_dir.length_squared() > 0.001 else Vector3.FORWARD

	if actor.has_method("boost_through_sky_ring"):
		actor.boost_through_sky_ring(forward_dir, SKY_RING_BOOST_FWD, SKY_RING_BOOST_UP)
	else:
		actor.velocity = Vector3(forward_dir.x * SKY_RING_BOOST_FWD, maxf(actor.velocity.y, SKY_RING_BOOST_UP), forward_dir.z * SKY_RING_BOOST_FWD)
		if "is_gliding" in actor:
			actor.set("is_gliding", true)

	# Round 79: Sky-Rings give pure speed & Overcharge momentum (0 passive Shards in BR!)
	var gained_sh: int = actor.add_shards(20) if GameConfig.match_pace == "explore" else 0
	actor.add_overcharge(10.0, "sky_ring")
	actor.sky_ring_combo += 1
	actor.sky_ring_combo_timer = SKY_RING_COMBO_WINDOW

	var sky_ace: bool = false
	if actor.sky_ring_combo >= 3:
		sky_ace = true
		sky_courses_completed += 1
		actor.sky_ring_combo = 0
		actor.sky_ring_combo_timer = 0.0
		if GameConfig.match_pace == "explore":
			gained_sh += actor.add_shards(60)
		var prev_arm: float = actor.armor
		actor.armor = minf(actor.max_armor, actor.armor + 150.0)
		var arm_gained: int = int(round(actor.armor - prev_arm))
		if arm_gained > 0:
			show_heal_number_all(actor.global_position + Vector3(0.24, 1.9, 0.0), arm_gained, false)

	actor._sync_r64_sky_to_clients()
	actor.sync_inventory_now()
	actor.emit_signal("stats_changed", actor)

	var sr_nd_c: Node3D = chosen.get("node") as Node3D
	var ring_pos: Vector3 = sr_nd_c.global_position if is_instance_valid(sr_nd_c) else (chosen.get("pos", actor.global_position) as Vector3)
	_play_sky_ring_boost_local(actor.entity_id, rid, ring_pos, forward_dir, actor.sky_ring_combo, sky_ace)
	if sky_ace:
		if celestial_sky_service != null:
			celestial_sky_service.on_sky_ring_ace_chain(actor, ring_pos, Time.get_ticks_msec() * 0.001, GameConfig.ui_language == "en", hud if (local_player != null and actor.entity_id == local_player.entity_id) else null)
		if GameConfig.match_pace == "explore":
			_push_feed_all(GameConfig.tr_keyed("🌬️ %s cleared a 3-Ring Sky Course! (+60 Shards • +150 Armor)", "🌬️ %s บินทะยานลอดวงแหวนเวหา 3 ห่วงรวด! (+60 Shards • +150 เกราะ)") % actor.display_name)
		else:
			_push_feed_all(GameConfig.tr_keyed("🌬️ %s cleared a 3-Ring Sky Course! (+150 Armor • Aerial Boost)", "🌬️ %s บินทะยานลอดวงแหวนเวหา 3 ห่วงรวด! (+150 เกราะ • เร่งสปีดเวหา)") % actor.display_name)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sky_ring_boost.rpc(actor.entity_id, rid, ring_pos, forward_dir, actor.sky_ring_combo, sky_ace)
	return {
		"ok": true,
		"reason": "",
		"ring_id": rid,
		"course_id": cid,
		"combo": actor.sky_ring_combo,
		"sky_ace": sky_ace,
		"shards_gained": gained_sh,
		"cd_left": SKY_RING_PER_CD
	}


func _play_sky_ring_boost_local(actor_id: int, ring_id: String, ring_pos: Vector3, _forward_dir: Vector3, combo_after: int, sky_ace: bool) -> void:
	var act_raw: Variant = combatants.get(actor_id, null)
	var actor: Combatant = act_raw as Combatant if (act_raw is Combatant and is_instance_valid(act_raw)) else null
	var act_pos: Vector3 = actor.global_position if is_instance_valid(actor) else ring_pos
	AudioManager.play_sfx_3d("sky_ring_chime", ring_pos, -0.5)
	spawn_aoe_ring(ring_pos, Color(0.32, 0.96, 1.0), 4.6)
	spawn_vfx_burst(ring_pos, Color(0.44, 0.98, 1.0), 1.65)
	_vfx_spawn_petal_motes(ring_pos, Color(0.42, 0.96, 1.0), 14, 3.0, 3.2, 1.1)
	if sky_ace:
		AudioManager.play_sfx_3d("sky_course_fanfare", act_pos + Vector3(0.0, 1.2, 0.0), -0.5)
		spawn_aoe_ring(act_pos + Vector3(0.0, 0.6, 0.0), Color(1.0, 0.88, 0.34), 5.2)
		_vfx_spawn_petal_motes(act_pos + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.90, 0.44), 16, 3.2, 3.6, 1.2)
	if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
		if sky_ace:
			var ace_msg: String = GameConfig.tr_keyed("🌬️ Sky Ace! 3-Ring Chain Cleared! (+60 Shards • +150 Armor)", "🌬️ จ้าวเวหา! บินลอดวงแหวน 3 ห่วงรวด! (+60 Shards • +150 เกราะ)") if GameConfig.match_pace == "explore" else GameConfig.tr_keyed("🌬️ Sky Ace! 3-Ring Chain Cleared! (+150 Armor • Aerial Boost)", "🌬️ จ้าวเวหา! บินลอดวงแหวน 3 ห่วงรวด! (+150 เกราะ • เร่งสปีดเวหา)")
			hud.call("push_combat_popup", ace_msg, Color(0.48, 0.98, 1.0))
		else:
			var ring_msg: String = (GameConfig.tr_keyed("🌬️ Sky Ring %d/3! (+20 Shards • +10%% OC)", "🌬️ ลอดวงแหวนสายลม %d/3! (+20 Shards • +10%% OC)") % combo_after) if GameConfig.match_pace == "explore" else (GameConfig.tr_keyed("🌬️ Sky Ring %d/3! (+10%% OC • Speed Boost)", "🌬️ ลอดวงแหวนสายลม %d/3! (+10%% OC • เร่งสปีด)") % combo_after)
			hud.call("push_combat_popup", ring_msg, Color(0.56, 0.96, 1.0))
	if NetworkManager.is_networked and not multiplayer.is_server() and not ring_id.is_empty():
		_sky_ring_cds["%d:%s" % [actor_id, ring_id]] = SKY_RING_PER_CD


@rpc("any_peer", "reliable")
func _rpc_request_sky_ring_boost(actor_id: int, ring_id: String) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_trigger_sky_ring(actor, ring_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_sky_ring_boost(actor_id: int, ring_id: String, ring_pos: Vector3, forward_dir: Vector3, combo_after: int, sky_ace: bool) -> void:
	sky_rings_flown += 1
	if sky_ace:
		sky_courses_completed += 1
	_play_sky_ring_boost_local(actor_id, ring_id, ring_pos, forward_dir, combo_after, sky_ace)


func get_wishing_well_cd(actor_id: int, well_id: String) -> float:
	if actor_id < 0 or well_id.is_empty():
		return 0.0
	var cd_key: String = "%d:%s" % [actor_id, well_id]
	return maxf(0.0, float(_wishing_well_cds.get(cd_key, 0.0)))


func try_make_wishing_well_wish(actor: Combatant, well_id: String = "", force_tier: int = -1) -> Dictionary:
	var fail: Dictionary = {"ok": false, "reason": "invalid", "well_id": well_id, "cost": 0, "tier": -1, "fortune_id": "", "fortune_title": "", "cd_left": 0.0}
	if not is_cozy_vending_enabled():
		fail["reason"] = "disabled_in_br"
		return fail
	if world_builder == null or not is_instance_valid(actor):
		return fail
	if actor.life_state == Combatant.LifeState.ELIMINATED or actor.life_state == Combatant.LifeState.CHICKEN:
		fail["reason"] = "invalid_state"
		return fail
	if not ("wishing_wells" in world_builder) or world_builder.wishing_wells.is_empty():
		fail["reason"] = "no_wells"
		return fail

	var chosen: Dictionary = {}
	var best_d: float = WISHING_WELL_RADIUS + 0.05
	for ww_raw in world_builder.wishing_wells:
		var ww: Dictionary = ww_raw
		var wid_c: String = String(ww.get("id", ""))
		if not well_id.is_empty() and wid_c != well_id:
			continue
		var ww_nd: Node3D = ww.get("node") as Node3D
		var ww_pos: Vector3 = ww_nd.global_position if is_instance_valid(ww_nd) else (ww.get("pos", Vector3.ZERO) as Vector3)
		var d_xz: float = Vector2(actor.global_position.x - ww_pos.x, actor.global_position.z - ww_pos.z).length()
		var d_y: float = absf(actor.global_position.y - ww_pos.y)
		if d_xz <= WISHING_WELL_RADIUS and d_y <= 4.0 and d_xz < best_d:
			best_d = d_xz
			chosen = ww
	if chosen.is_empty():
		fail["reason"] = "out_of_range"
		return fail

	var wid: String = String(chosen.get("id", ""))
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_wishing_well_wish.rpc_id(1, actor.entity_id, wid)
		return {"ok": true, "pending_rpc": true, "well_id": wid, "cost": 0, "tier": -1, "fortune_id": "", "fortune_title": "", "cd_left": 0.0}

	var rem_cd: float = get_wishing_well_cd(actor.entity_id, wid)
	if rem_cd > 0.0:
		if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ Wishing Well recharging blessing (%ds)", "⏳ บ่อน้ำอธิษฐานกำลังฟื้นพลังพร (%d วิ)") % int(ceil(rem_cd)), Color(0.64, 0.96, 1.0))
		return {"ok": false, "reason": "cooldown", "well_id": wid, "cost": 0, "tier": -1, "fortune_id": "", "fortune_title": "", "cd_left": rem_cd}

	var is_free_tour: bool = (GameConfig.match_pace == "explore")
	var cost: int = 0 if is_free_tour else WISHING_WELL_COST_SHARDS
	if actor.shards < cost:
		if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
			hud.call("push_combat_popup", GameConfig.tr_keyed("⛲ Needs %d Shards to make a wish (Have %d)", "⛲ ต้องใช้ %d Shards เพื่อโยนเหรียญอธิษฐาน (มี %d)") % [cost, actor.shards], Color(1.0, 0.78, 0.44))
		return {"ok": false, "reason": "insufficient_shards", "well_id": wid, "cost": cost, "tier": -1, "fortune_id": "", "fortune_title": "", "cd_left": 0.0}

	if cost > 0:
		actor.shards -= cost
	var cd_key: String = "%d:%s" % [actor.entity_id, wid]
	_wishing_well_cds[cd_key] = WISHING_WELL_CD
	wishing_well_wishes += 1

	var ww_nd_c: Node3D = chosen.get("node") as Node3D
	var well_pos: Vector3 = ww_nd_c.global_position if is_instance_valid(ww_nd_c) else (chosen.get("pos", actor.global_position) as Vector3)

	var tier: int = force_tier
	if tier < 0 or tier > 3:
		var roll: float = randf()
		if roll < 0.18:
			tier = 0
		elif roll < 0.48:
			tier = 1
		elif roll < 0.76:
			tier = 2
		else:
			tier = 3

	var fortune_id: String = "great_fortune"
	var fortune_title: String = "🌟 มหาโชค (Great Fortune)"
	match tier:
		0:
			fortune_id = "great_fortune"
			fortune_title = "🌟 มหาโชค (Great Fortune)"
			var to_act: Vector3 = Vector3(actor.global_position.x - well_pos.x, 0.0, actor.global_position.z - well_pos.z)
			var out_dir: Vector3 = to_act.normalized() if to_act.length_squared() > 0.04 else Vector3.BACK
			_spawn_pickup_authority(well_pos + out_dir * 2.1, "weapon", actor.get_weapon_class(), 3, 0)
			actor.vault_keys += 1
		1:
			fortune_id = "guardian_fortune"
			fortune_title = "🛡️ โชคคุ้มครอง (Guardian Fortune)"
			var prev_arm_w: float = actor.armor
			actor.armor = minf(actor.max_armor, actor.armor + 350.0)
			actor.hp_potions = mini(5, actor.hp_potions + 2)
			actor.armor_potions = mini(5, actor.armor_potions + 2)
			var gained_arm_w: int = int(round(actor.armor - prev_arm_w))
			if gained_arm_w > 0:
				show_heal_number_all(actor.global_position + Vector3(0.24, 1.9, 0.0), gained_arm_w, false)
		2:
			fortune_id = "spirit_fortune"
			fortune_title = "⚡ โชคสายฟ้า (Spirit Fortune)"
			actor.add_overcharge(65.0, "wishing_well")
			actor.combat_ab_cd = 0.0
			actor.move_ab_cd = 0.0
			actor.tactical_f_cd = 0.0
			actor.rune_cd = 0.0
		3:
			fortune_id = "jackpot_fortune"
			fortune_title = "💰 โชคคืนทุน & ฟื้นพลัง (Lucky Refund)"
			# Round 79: Wishing Well Tier 3 refund strictly < 50 Shard cost (35 Shards) to prevent infinite Shard farming!
			actor.add_shards(35)
			var prev_hp_w: float = actor.hp
			actor.hp = minf(actor.max_hp, actor.hp + 200.0)
			actor.armor = minf(actor.max_armor, actor.armor + 120.0)
			var gained_hp_w: int = int(round(actor.hp - prev_hp_w))
			if gained_hp_w > 0:
				show_heal_number_all(actor.global_position + Vector3(-0.24, 2.0, 0.0), gained_hp_w, true)

	actor.sync_inventory_now()
	actor.emit_signal("stats_changed", actor)
	_play_wishing_well_wish_local(actor.entity_id, wid, well_pos, tier, fortune_id, fortune_title, is_free_tour)
	_push_feed_all(GameConfig.tr_keyed("⛲ %s made a wish at the Sacred Well and received %s!", "⛲ %s อธิษฐานที่บ่อน้ำศักดิ์สิทธิ์ได้ %s!") % [actor.display_name, fortune_title])
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_wishing_well_wish.rpc(actor.entity_id, wid, well_pos, tier, fortune_id, fortune_title, is_free_tour)
	return {
		"ok": true,
		"reason": "",
		"well_id": wid,
		"cost": cost,
		"tier": tier,
		"fortune_id": fortune_id,
		"fortune_title": fortune_title,
		"cd_left": WISHING_WELL_CD
	}


func _spawn_wishing_well_sparkles(origin: Vector3) -> void:
	if not is_inside_tree():
		return
	var spark_root := Node3D.new()
	spark_root.name = "WishingWellSparkles"
	spark_root.position = origin
	add_child(spark_root)

	var turq_mat := StandardMaterial3D.new()
	turq_mat.albedo_color = Color(0.42, 0.98, 0.94, 0.94)
	turq_mat.emission_enabled = true
	turq_mat.emission = Color(0.28, 0.94, 0.96)
	turq_mat.emission_energy_multiplier = 2.6
	turq_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	turq_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.90, 0.42, 0.94)
	gold_mat.emission_enabled = true
	gold_mat.emission = Color(1.0, 0.76, 0.24)
	gold_mat.emission_energy_multiplier = 2.6
	gold_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gold_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	for i in range(12):
		var ang: float = (float(i) / 12.0) * TAU + randf_range(-0.18, 0.18)
		var rad: float = randf_range(0.45, 1.65)
		var use_mat: StandardMaterial3D = turq_mat if (i % 2 == 0) else gold_mat
		var sm := SphereMesh.new()
		sm.radius = 0.08
		sm.height = 0.16
		sm.radial_segments = 8
		sm.rings = 5
		sm.material = use_mat
		var smi := MeshInstance3D.new()
		smi.name = "WishingWellSpark_%d" % i
		smi.mesh = sm
		smi.material_override = use_mat
		smi.position = Vector3(cos(ang) * 0.32, 0.25, sin(ang) * 0.32)
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		spark_root.add_child(smi)
		var tw := create_tween()
		tw.set_parallel(true)
		tw.tween_property(smi, "position", Vector3(cos(ang) * rad, randf_range(1.7, 3.0), sin(ang) * rad), 0.95).set_ease(Tween.EASE_OUT)
		tw.tween_property(smi, "scale", Vector3.ONE * 0.05, 0.95).set_ease(Tween.EASE_IN)
	var cleanup_tw := create_tween()
	cleanup_tw.tween_interval(1.05)
	cleanup_tw.tween_callback(spark_root.queue_free)


func _play_wishing_well_wish_local(actor_id: int, well_id: String, well_pos: Vector3, tier: int, _fortune_id: String, fortune_title: String, _is_free_tour: bool) -> void:
	var act_raw: Variant = combatants.get(actor_id, null)
	var actor: Combatant = act_raw as Combatant if (act_raw is Combatant and is_instance_valid(act_raw)) else null
	AudioManager.play_sfx_3d("wishing_well_toss", well_pos + Vector3(0.0, 1.35, 0.0), -0.5)
	AudioManager.play_sfx_3d("wishing_well_blessing", well_pos + Vector3(0.0, 1.65, 0.0), -0.5)
	spawn_aoe_ring(well_pos + Vector3(0.0, 0.28, 0.0), Color(0.32, 0.96, 0.92), 4.0)
	spawn_aoe_ring(well_pos + Vector3(0.0, 1.05, 0.0), Color(1.0, 0.86, 0.36), 3.0)
	_spawn_wishing_well_sparkles(well_pos + Vector3(0.0, 1.15, 0.0))
	_vfx_spawn_petal_motes(well_pos + Vector3(0.0, 1.25, 0.0), Color(0.42, 0.96, 0.94), 14, 2.2, 2.8, 1.15)
	if NetworkManager.is_networked and not multiplayer.is_server():
		if not well_id.is_empty():
			_wishing_well_cds["%d:%s" % [actor_id, well_id]] = WISHING_WELL_CD
		if tier == 2 and is_instance_valid(actor) and actor._is_locally_controlled():
			actor.combat_ab_cd = 0.0
			actor.move_ab_cd = 0.0
			actor.tactical_f_cd = 0.0
			actor.rune_cd = 0.0
			actor.emit_signal("stats_changed", actor)
	if local_player != null and actor == local_player and hud != null and hud.has_method("push_combat_popup"):
		hud.call("push_combat_popup", "⛲ %s!" % fortune_title, Color(0.56, 0.98, 0.96))


@rpc("any_peer", "reliable")
func _rpc_request_wishing_well_wish(actor_id: int, well_id: String) -> void:
	if not multiplayer.is_server() or not _is_valid_peer_actor(actor_id):
		return
	var actor: Combatant = combatants.get(actor_id) as Combatant
	if is_instance_valid(actor):
		try_make_wishing_well_wish(actor, well_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_wishing_well_wish(actor_id: int, well_id: String, well_pos: Vector3, tier: int, fortune_id: String, fortune_title: String, is_free_tour: bool) -> void:
	wishing_well_wishes += 1
	_play_wishing_well_wish_local(actor_id, well_id, well_pos, tier, fortune_id, fortune_title, is_free_tour)


# --- ROUND 67: FINAL SHOWDOWN CLIMAX & QUICK-SWEEP LAN SYNC ---

func _fuzz_showdown_pos(pos: Vector3) -> Vector3:
	var ang: float = randf_range(0.0, TAU)
	var r: float = randf_range(0.0, 5.5)
	return pos + Vector3(cos(ang) * r, 0.0, sin(ang) * r)


func _find_final_showdown_rival() -> Combatant:
	var ref_team: int = local_player.team_id if is_instance_valid(local_player) else 1
	var ref_pos: Vector3 = local_player.global_position if is_instance_valid(local_player) else Vector3.ZERO
	var best: Combatant = null
	var best_d2: float = 1e14
	for c_raw in combatants.values():
		if not (c_raw is Combatant) or not is_instance_valid(c_raw):
			continue
		var c: Combatant = c_raw as Combatant
		if c.life_state == Combatant.LifeState.ELIMINATED or c.team_id == ref_team:
			continue
		var d2: float = ref_pos.distance_squared_to(c.global_position)
		if d2 < best_d2:
			best_d2 = d2
			best = c
	if best == null:
		var first_team: int = -99999
		for c_raw in combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var c: Combatant = c_raw as Combatant
			if c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			if first_team == -99999:
				first_team = c.team_id
			elif c.team_id != first_team:
				best = c
				break
	return best


func _update_final_showdown(delta: float) -> void:
	if match_ended or GameConfig.match_mode == "duel_1v1" or GameConfig.match_pace == "explore" or combatants.size() < 4:
		return
	var is_host: bool = (not NetworkManager.is_networked) or multiplayer.is_server()
	if is_host and not final_showdown_active:
		var alive_teams: Dictionary = {}
		for c_raw in combatants.values():
			if c_raw is Combatant and is_instance_valid(c_raw):
				var c: Combatant = c_raw as Combatant
				if c.life_state != Combatant.LifeState.ELIMINATED:
					alive_teams[c.team_id] = true
		if alive_teams.size() == 2:
			trigger_final_showdown_authority()
			return
	if final_showdown_active:
		final_showdown_sonar_reveal_timer = maxf(0.0, final_showdown_sonar_reveal_timer - delta)
		final_showdown_sonar_cd -= delta
		if final_showdown_sonar_cd <= 0.0:
			final_showdown_sonar_cd = 22.0
			final_showdown_sonar_reveal_timer = 4.0
			var rival := _find_final_showdown_rival()
			if is_instance_valid(rival):
				final_showdown_rival_name = rival.display_name
				final_showdown_rival_pos = _fuzz_showdown_pos(rival.global_position)


func trigger_final_showdown_authority() -> void:
	if final_showdown_active or match_ended:
		return
	var rival := _find_final_showdown_rival()
	var r_name: String = rival.display_name if is_instance_valid(rival) else "Rival Champion"
	var r_pos: Vector3 = _fuzz_showdown_pos(rival.global_position) if is_instance_valid(rival) else Vector3.ZERO
	_apply_final_showdown_local(r_name, r_pos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_final_showdown_triggered.rpc(r_name, r_pos)


func _apply_final_showdown_local(rival_name: String, rival_pos: Vector3) -> void:
	if final_showdown_active:
		return
	final_showdown_active = true
	final_showdown_rival_name = rival_name
	final_showdown_rival_pos = rival_pos
	final_showdown_sonar_reveal_timer = 4.0
	final_showdown_sonar_cd = 22.0
	AudioManager.play_sfx("final_showdown_fanfare", -2.0)
	if hud != null:
		if hud.has_method("show_final_showdown_banner"):
			hud.call("show_final_showdown_banner", final_showdown_rival_name)
		hud.push_kill_feed(GameConfig.tr_keyed("⚔️ FINAL SHOWDOWN! Last 2 Squads Standing — vs %s!", "⚔️ ศึกตัดสินแชมป์เปี้ยน! เหลือ 2 ทีมสุดท้าย — vs %s!") % final_showdown_rival_name, Color(1.0, 0.84, 0.28))
		hud.refresh_world_status()


func get_final_showdown_info() -> Dictionary:
	return {
		"active": final_showdown_active,
		"rival_name": final_showdown_rival_name,
		"rival_pos": final_showdown_rival_pos,
		"sonar_reveal_timer": final_showdown_sonar_reveal_timer
	}


@rpc("authority", "call_remote", "reliable")
func _rpc_final_showdown_triggered(rival_name: String, rival_pos: Vector3) -> void:
	_apply_final_showdown_local(rival_name, rival_pos)


@rpc("any_peer", "reliable")
func _rpc_request_area_disenchant(actor_id: int, radius: float) -> void:
	if multiplayer.is_server() and _is_valid_peer_actor(actor_id):
		request_area_disenchant(actor_id, radius)


@rpc("authority", "call_remote", "reliable")
func _rpc_area_disenchant_fx(actor_id: int, center_pos: Vector3, cnt: int, total_sh: int, swept_positions: Array) -> void:
	area_disenchants_completed += 1
	_play_area_disenchant_fx_local(actor_id, center_pos, cnt, total_sh, swept_positions)


# --- ROUND 72: STORM FORECAST BEACON (+2 FUTURE SAFE-ZONE PREDICTION) ---

func has_team_storm_forecast(team_id_val: int) -> bool:
	if storm_zone == null or GameConfig.match_pace == "explore":
		return false
	if int(team_storm_forecast_phases.get(team_id_val, -1)) != storm_zone.phase_idx:
		return false
	var fc: Dictionary = storm_zone.get_storm_forecast(1)
	return bool(fc.get("valid", false))


func get_team_storm_forecast(team_id_val: int) -> Dictionary:
	if not has_team_storm_forecast(team_id_val):
		return {"valid": false}
	return storm_zone.get_storm_forecast(1)


func claim_storm_forecast_authority(actor: Combatant, source_label: String = "หอสายลมลาพิวต้า", award_shards: bool = true) -> Dictionary:
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return {"claimed": false}
	if storm_zone == null or GameConfig.match_pace == "explore":
		return {"claimed": false}
	var fc: Dictionary = storm_zone.get_storm_forecast(1)
	if not bool(fc.get("valid", false)):
		return {"claimed": false}
	if int(team_storm_forecast_phases.get(actor.team_id, -1)) == storm_zone.phase_idx:
		return {"claimed": false, "already_claimed": true, "forecast": fc}
	team_storm_forecast_phases[actor.team_id] = storm_zone.phase_idx
	storm_forecasts_claimed += 1
	var shards_awarded: int = 0
	var oc_awarded: float = 0.0
	if award_shards:
		# Round 79: Storm Forecast gives pure macro intel + +12% Overcharge (0 passive Shards!)
		oc_awarded = 12.0
		actor.add_overcharge(oc_awarded, "storm_forecast")
		actor.sync_inventory_now()
		actor.emit_signal("stats_changed", actor)
	var bpos: Vector3 = actor.global_position
	_on_storm_forecast_unlocked_local(actor.team_id, storm_zone.phase_idx, source_label, bpos, fc, shards_awarded)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_storm_forecast_unlocked.rpc(actor.team_id, storm_zone.phase_idx, source_label, bpos)
	return {
		"claimed": true,
		"forecast": fc,
		"shards_awarded": shards_awarded,
		"overcharge_awarded": oc_awarded
	}


func _on_storm_forecast_unlocked_local(team_id_val: int, phase_idx_val: int, source_label: String, pos: Vector3, fc: Dictionary = {}, shards_awarded: int = 0) -> void:
	team_storm_forecast_phases[team_id_val] = phase_idx_val
	_spawn_storm_forecast_beacon_vfx(pos)
	var resolved_fc: Dictionary = fc
	if resolved_fc.is_empty() and storm_zone != null:
		resolved_fc = storm_zone.get_storm_forecast(1)
	if local_player != null and local_player.team_id == team_id_val:
		AudioManager.play_sfx("storm_forecast_scan", -2.5)
		AudioManager.play_sfx("forecast_zone_lock", -3.0)
		var pnum: int = int(resolved_fc.get("phase_number", phase_idx_val + 2))
		var bthai: String = GameConfig.get_biome_display_name(String(resolved_fc.get("biome_id", "meadow"))) if GameConfig.ui_language == "en" else String(resolved_fc.get("biome_thai", "🌿 ทุ่งหญ้ามรกต"))
		var bonus_txt: String = " (+%d Shards • +12%% OC)" % shards_awarded if shards_awarded > 0 else ""
		if hud != null:
			if hud.has_method("push_combat_popup"):
				hud.call("push_combat_popup", GameConfig.tr_keyed("🔮 Phase %d Safe Zone Forecast: %s%s", "🔮 พยากรณ์วงเฟส %d: %s%s") % [pnum, bthai, bonus_txt], Color(1.0, 0.88, 0.34))
			hud.push_kill_feed(GameConfig.tr_keyed("🔮 %s revealed Phase %d Safe Zone (%s) — Check the golden dashed ring on [M] Map!", "🔮 %s เปิดเผยวงปลอดภัยล่วงหน้า เฟส %d (%s) — ดูเส้นประสีทองบนแผนที่ [M]!") % [source_label, pnum, bthai], Color(1.0, 0.88, 0.38))
			hud.refresh_world_status()
	else:
		AudioManager.play_sfx_3d("storm_forecast_scan", pos, -5.0)


func _spawn_storm_forecast_beacon_vfx(pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var fx_root := Node3D.new()
	fx_root.name = "StormForecastBeaconFX"
	fx_root.position = pos + Vector3(0.0, 0.25, 0.0)
	var beam_m := CylinderMesh.new()
	beam_m.top_radius = 0.22
	beam_m.bottom_radius = 0.65
	beam_m.height = 18.0
	beam_m.radial_segments = 16
	var beam_mat := StandardMaterial3D.new()
	beam_mat.albedo_color = Color(1.0, 0.86, 0.30, 0.72)
	beam_mat.emission_enabled = true
	beam_mat.emission = Color(1.0, 0.88, 0.36)
	beam_mat.emission_energy_multiplier = 2.4
	beam_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	beam_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	beam_m.material = beam_mat
	var beam_mi := MeshInstance3D.new()
	beam_mi.mesh = beam_m
	beam_mi.material_override = beam_mat
	beam_mi.position = Vector3(0.0, 9.0, 0.0)
	beam_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(beam_mi)

	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 1.05
	ring_m.outer_radius = 1.28
	ring_m.rings = 24
	ring_m.ring_segments = 10
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(0.56, 0.96, 1.0, 0.90)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(0.62, 0.98, 1.0)
	ring_mat.emission_energy_multiplier = 2.1
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, 1.0, 0.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3(4.2, 0.7, 4.2), 0.75).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.75)
	tw.tween_property(beam_mi, "scale", Vector3(1.6, 1.25, 1.6), 0.85).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(beam_mat, "albedo_color:a", 0.0, 0.85)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


@rpc("authority", "call_remote", "reliable")
func _rpc_storm_forecast_unlocked(team_id_val: int, phase_idx_val: int, source_label: String, pos: Vector3) -> void:
	_on_storm_forecast_unlocked_local(team_id_val, phase_idx_val, source_label, pos)
