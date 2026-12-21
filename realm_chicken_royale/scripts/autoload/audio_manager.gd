extends Node

const SFX_NAMES := [
	"bow_shoot", "fireball_cast", "fireball_explode", "sniper_shot", "axe_swing",
	"hit_marker", "armor_break", "chicken_transform", "chicken_cluck", "chicken_revive",
	"horse_summon", "horse_gallop", "chest_open", "pickup_loot", "disenchant",
	"forge_start", "forge_complete", "potion_drink", "ability_dash", "victory_fanfare",
	"ping_beacon", "ambient_meadow_wind", "ambient_forge_fire",
	"footstep_grass", "footstep_stone", "crit_hit",
	"emote_cheer", "kill_streak", "storm_warn", "duo_callout",
	"match_start", "zone_discover", "wing_flap", "countdown_tick",
	"jump_pad", "chicken_customize", "shrine_blessing", "ui_click",
	"ambient_arcane_hum", "final_circle_tension",
	"rune_shield", "rune_frost", "rune_phoenix",
	"fountain_heal", "overdrive_horn", "duo_ack",
	"bounty_claim", "mythic_upgrade", "ambient_twilight_night",
	"mana_barrel_explode", "wind_boost", "relic_unlock", "weapon_inspect",
	"portal_warp", "quick_craft", "ascended_awaken", "storm_wind_howl", "power_shot",
	"ambient_ocean_waves", "multi_kill_combo",
	"boss_roar", "boss_defeat", "perk_unlock", "loot_ping",
	"meteor_fall", "vault_unlock", "pegasus_wing", "emote_sparkle",
	"bounty_complete", "waterwheel_chime", "heartbeat_low", "trophy_fanfare",
	"campfire_deploy", "campfire_heal_tick", "wishing_fountain_chime", "mvp_badge_unlock",
	"bgm_ghibli_menu", "bgm_ghibli_meadow", "bgm_ghibli_battle", "bgm_ghibli_victory",
	"phantom_ambush_ready", "phantom_ambush_strike", "arcane_flow_stack", "emote_wave_chime",
	"chicken_emote_dance", "chicken_revive_shield", "duo_partner_wave", "firefly_chime_ambient",
	"duel_crystal_spawn", "duel_crystal_claim", "kitten_purr_chime", "podium_dance_fanfare",
	"forge_hammer_clink", "warrior_slam_shield", "hunter_longshot_twang", "bakery_bell_chime",
	"bathhouse_lantern_chime", "bakery_pastry_heal", "storm_warning_chime", "bot_danger_ping",
	"onsen_steam_splash", "onsen_soak_heal", "duo_potion_toss", "calcifer_crackle_giggle",
	"bgm_ghibli_boss", "catbus_express_horn", "forest_stag_chime", "mage_soar_gust", "assassin_shadow_chime",
	"wind_chime_pavilion", "weather_sakura_breeze", "weather_golden_updraft", "duo_harmony_chime", "airship_propeller_bell",
	"herb_greenhouse_harvest", "forge_scroll_craft", "scroll_flame_ignite", "scroll_river_ward", "scroll_gale_rush", "scroll_starlight_burst",
	"overcharge_ready", "overcharge_warrior_slam", "overcharge_mage_barrage", "overcharge_assassin_tempest", "overcharge_hunter_volley", "train_station_bell",
	"train_whistle", "train_chug_arrive", "spirit_ticket_claim", "seaplane_prop_rev", "sky_ace_boost",
	"tidal_chest_washup", "tidal_treasure_open", "harbor_bell_chime", "sea_bubble_pop", "sailor_whistle_cheer",
	"antique_clock_chime", "clockwork_gears_spin", "sunflower_pollen_gust", "garden_harp_sparkle", "borrower_pin_glint",
	"bamboo_flute_chime", "balloon_burner_whoosh", "moon_parcel_drop", "lunar_gravity_float", "baron_cane_chime",
	"marsh_tide_bell", "marsh_mist_cloak", "paper_plane_launch", "paper_plane_relay", "wind_observatory_chime",
	"alpine_chime_shrine", "frost_aegis_activate", "frost_aegis_duo_link", "snow_crunch_step", "alpine_wind_gust",
	"desert_oasis_chime", "mirage_sunburst_activate", "mirage_duo_link", "desert_sand_step", "desert_wind_whisper",
	"warrior_melee_cleave", "chicken_flutter_dash", "level_up_fanfare", "milestone_unlock",
	"volcanic_rumble_ambience", "geyser_thermal_launch", "magma_boss_slam", "weather_wind_shift", "caldera_shrine_chime",
	"laputa_sky_chime", "sky_lift_launch", "frost_barrel_shatter", "ember_barrel_blast", "dummy_wood_thwack",
	"airship_horn_drop", "parachute_crate_land", "bounty_accept_horn", "bounty_complete_fanfare", "class_tactical_f",
	"chicken_peck", "chicken_egg_lay", "chicken_egg_burst", "mount_gallop_spur", "mount_saddle_vault",
	"zipline_latch", "zipline_hum_ride", "zipline_dismount", "vault_key_pickup", "vault_unlock_chime",
	"high_ground_crit", "indoor_wood_step", "balcony_wind_chime", "upstairs_chest_sparkle", "tavern_hearth_ambience",
	"fishing_cast_splash", "fishing_catch_fanfare", "soot_goblin_giggle", "soot_goblin_burst", "rune_spirit_lantern",
	"frost_wyrm_roar", "frost_wyrm_blizzard", "forge_mythic_ascend", "campfire_stew_simmer", "feast_buff_chime",
	"sphinx_sand_roar", "sphinx_solar_flare", "starfall_event_chime", "starfall_crystal_harvest", "sun_sail_launch",
	"duo_synergy_link", "duo_synergy_burst", "clocktower_chime", "koriko_sea_breeze", "starforged_hit_ring",
	"night_market_bell", "festival_dango_heal", "sky_lantern_release", "champion_streak_chime", "festival_taiko_flourish",
	"sky_ring_chime", "sky_course_fanfare", "wishing_well_toss", "wishing_well_blessing", "sky_ambush_strike",
	"armor_break_shatter", "chicken_knockdown_pop", "heavy_landing_thud", "camera_shoulder_whoosh", "duo_auto_rescue_chime",
	"elemental_reaction_burst", "perfect_dodge_chime", "forge_threat_alarm", "forge_stoke_bellows", "ambient_spirit_forest",
	"auto_pickup_chime", "area_disenchant_sweep", "final_showdown_fanfare", "chicken_clutch_heartbeat", "footstep_water",
	"boss_phase2_enrage", "spectator_cheer_chime", "map_ping_clear", "class_mastery_proc", "duo_revive_in_progress",
	"sky_drop_deploy", "sandbox_class_swap", "sandbox_power_refill", "weather_synergy_chime", "duel_match_point_horn",
	"mount_hoof_kick", "mount_road_gallop_chime", "biome_discovery_fanfare", "lan_ready_chime", "mount_vault_empowered",
	"tactical_slide_whoosh", "slide_jump_vault", "build_harmony_activate", "forge_ember_rush", "harmony_leech_chime",
	"storm_forecast_scan", "player_shield_crack", "storm_runner_surge", "forge_quick_hotkey", "forecast_zone_lock",
	"balcony_wind_leap", "upper_chest_jackpot", "high_ground_overwatch_lock", "exterior_stair_ascend", "townhouse_plaza_bell",
	"chicken_clutch_shave_chime", "weapon_inspect_flourish", "sandbox_tool_click", "ally_forge_stoke_sync", "blitz_final_collapse_horn",
	"crouch_cloth_rustle", "empowered_strike_ready", "empowered_strike_impact", "mount_armor_shrug", "balcony_leap_charge_hum",
	"onboarding_step_complete", "ping_wheel_slice_tick", "ping_need_heal_chime", "forge_tab_flip", "map_preset_switch",
	"duel_round_countdown_beep", "duel_round_go_gong", "lan_peer_ready_chime", "bot_smoke_veil_vanish", "spectator_ping_whisper",
	"bgm_ghibli_twilight_forest", "bgm_ghibli_desert_autumn", "ambient_autumn_rustle", "glider_wind_loop", "zipline_pulley_loop",
	"boss_core_weakpoint_crit", "crystal_quake_telegraph_charge", "field_anvil_deploy_clang", "storm_ward_elixir_shimmer", "event_director_phase_fanfare",
	"pantheon_title_fanfare", "mastery_tier_ascend", "contract_slot_complete", "keybind_rebind_confirm", "accessibility_palette_chime",
	"boss_core_shatter_burst", "crouch_cover_ricochet", "scroll_ascension_empower", "rune_overclock_hum", "mount_shield_absorb",
	"lan_anvil_sync_ring", "duel_loadout_swap_click", "duel_round_reset_gong", "duo_squad_regroup_horn", "storm_ward_cap_pulse",
	"river_cascade_stereo", "mill_wheel_oak_creak", "alpine_pine_breeze", "desert_oasis_harp", "cozy_meadow_birds",
	"keybind_conflict_swap", "language_switch_chime", "pause_a11y_open", "buff_tray_expire_tick", "career_dropdown_select",
	"stamp_book_ink_press", "catbus_scenic_gallop", "glider_dive_whoosh", "weekly_contract_seal", "prestige_rank_ascend",
	"glider_flare_whoosh", "headshot_kill_crunch", "duel_match_point_drum", "rematch_ready_chime", "stamp_book_complete_fanfare",
	"bush_rustle_meadow", "snow_holly_crunch", "viaduct_stone_echo", "bridge_plank_step", "relic_vault_chime",
	"gamepad_connected_chime", "gamepad_focus_tick", "gamepad_tab_swoosh", "gamepad_confirm_click", "gamepad_back_whoosh",
	"timeline_highlight_chime", "spectator_cam_toggle", "spectator_target_switch", "chest_royal_creak", "timeline_mvp_fanfare",
	"practice_dps_milestone", "practice_dps_reset", "bell_tower_toll", "birch_leaf_whisper", "autumn_maple_breeze",
	"modifier_select_chime", "modifier_match_activate", "sky_leap_whoosh", "smithy_anvil_hammer", "windmill_sail_creak",
	"nemesis_marked_sting", "nemesis_avenged_chime", "king_slayer_fanfare", "elixir_flask_clink", "relic_coffer_unseal",
	"campfire_warmth_buff", "campfire_stoke_crackle", "waystone_phase_whoosh", "mana_barrel_crystal_burst", "fountain_sanctuary_chime",
	"wind_chain_chime", "gale_chain_max_fanfare", "cursed_vault_unseal_gong", "starfall_core_resonance", "monument_guardian_chime",
	"centennial_mastery_fanfare", "landmark_pilgrimage_chime", "lighthouse_beacon_horn", "clocktower_centennial_toll", "bounty_board_seal_stamp",
	"weapon_flow_warrior_clang", "weapon_flow_mage_chord", "weapon_flow_assassin_ping", "weapon_flow_hunter_twang", "mythic_weapon_unsheathe_ring",
	"boss_core_shatter_break", "chicken_clutch_adrenaline", "chicken_revive_triumph", "trophy_pickup_gleam", "catbus_bell_arrival",
	"forest_stag_bloom_chime", "onsen_steam_soak", "bakery_hearth_chime", "spirit_bathhouse_gong", "harbor_bell_gull_chime",
	"spirit_express_whistle_chime", "seaplane_prop_hum_chime", "antique_clockwork_chime", "greenhouse_herb_rustle", "tidal_pearl_unlock",
	"bamboo_moon_flute_chime", "starlight_balloon_burner", "marsh_house_musicbox", "paper_plane_updraft_chime", "frost_crystal_resonance",
	"magma_colossus_hearth_roar", "caldera_forge_bellows_flare", "basalt_geyser_steam_whoosh", "mirage_oasis_harp_chime", "oasis_desert_oud_breeze",
	"frost_wyrm_aurora_roar", "sun_sphinx_solar_gong", "laputa_citadel_aether_hum", "sky_airship_horn_distant", "sky_glider_ring_chord"
]
const LOOP_STREAMS := [
	"ambient_meadow_wind", "ambient_forge_fire", "ambient_arcane_hum", "final_circle_tension",
	"ambient_twilight_night", "storm_wind_howl", "ambient_ocean_waves",
	"alpine_wind_gust", "desert_wind_whisper", "volcanic_rumble_ambience", "tavern_hearth_ambience",
	"campfire_stew_simmer", "ambient_spirit_forest",
	"ambient_autumn_rustle", "glider_wind_loop", "zipline_pulley_loop",
	"wind_chime_pavilion", "river_cascade_stereo", "mill_wheel_oak_creak",
	"alpine_pine_breeze", "desert_oasis_harp", "cozy_meadow_birds",
	"bgm_ghibli_menu", "bgm_ghibli_meadow", "bgm_ghibli_battle", "bgm_ghibli_victory", "bgm_ghibli_boss",
	"bgm_ghibli_twilight_forest", "bgm_ghibli_desert_autumn"
]

const MUTE_EPS: float = 0.001
const BUS_BGM: String = "BGM"
const BUS_SFX: String = "SFX"
const BUS_AMBIENT: String = "Ambient"
const MAX_3D_AUDIO_DISTANCE: float = 58.0
const BGM_DUCK_DB: float = -4.5
const BGM_DUCK_HOLD_SEC: float = 0.60
const BGM_DUCK_ATTACK_SEC: float = 0.08
const BGM_DUCK_RELEASE_SEC: float = 0.35

# Round 78 + 79 Soundscape Mastering: Curated climax-only BGM ducking (13 cues <= 15) & high-priority voice budget (29 cues <= 30)
const BGM_DUCK_SFX := [
	"boss_roar", "boss_defeat", "boss_phase2_enrage",
	"victory_fanfare", "overdrive_horn", "final_showdown_fanfare",
	"duel_round_go_gong", "duel_match_point_horn", "blitz_final_collapse_horn",
	"forge_mythic_ascend", "level_up_fanfare", "overcharge_warrior_slam",
	"event_director_phase_fanfare", "pantheon_title_fanfare"
]

const VOICE_PRIORITY_HIGH := [
	"boss_roar", "boss_defeat", "boss_phase2_enrage",
	"overcharge_warrior_slam", "overcharge_mage_barrage", "overcharge_assassin_tempest", "overcharge_hunter_volley",
	"fireball_explode", "armor_break", "armor_break_shatter", "player_shield_crack", "crit_hit",
	"chicken_transform", "chicken_revive", "chicken_knockdown_pop",
	"forge_complete", "forge_threat_alarm",
	"sniper_shot", "bow_shoot", "axe_swing", "fireball_cast",
	"elemental_reaction_burst", "perfect_dodge_chime", "duel_round_go_gong", "final_showdown_fanfare",
	"boss_core_weakpoint_crit", "crystal_quake_telegraph_charge", "field_anvil_deploy_clang", "event_director_phase_fanfare",
	"pantheon_title_fanfare"
]

const VOICE_PRIORITY_LOW := [
	"footstep_grass", "footstep_stone", "snow_crunch_step", "desert_sand_step", "indoor_wood_step", "footstep_water",
	"horse_gallop", "wing_flap", "sea_bubble_pop",
	"waterwheel_chime", "firefly_chime_ambient", "forge_hammer_clink",
	"bush_rustle_meadow", "snow_holly_crunch", "bridge_plank_step"
]

signal audio_settings_changed

var master_volume: float = 1.0
var sfx_volume: float = 1.0
var music_volume: float = 0.85
var output_device: String = "Default"
var _has_unsaved_audio: bool = false
var current_bgm_name: String = ""

# Round 78 Audio Mastering: Clean 0.0 dB headroom (removed +6.0..+7.5 dB limiter-slamming makeup gain)
const BGM_MAKEUP_DB: float = 0.0
const SFX_MAKEUP_DB: float = 0.0
const AMBIENT_MAKEUP_DB: float = 0.0
const INDOOR_AMBIENT_DIP_DB: float = -3.5
const INDOOR_LPF_OUTDOOR_HZ: float = 20500.0
const INDOOR_LPF_INDOOR_HZ: float = 1150.0
const SFX_DEDUP_COOLDOWN_MS: int = 45
const BIOME_WORLD_AMBIENT_CROSSFADE_DB: float = -12.0

var is_indoor_muffled: bool = false
var _indoor_muffle_tween: Tween = null
var _ambient_lpf: AudioEffectLowPassFilter = null
var _sfx_last_played_ms: Dictionary = {}
var _glider_loop_player: AudioStreamPlayer = null
var _zipline_loop_player: AudioStreamPlayer = null
var _chicken_loop_player: AudioStreamPlayer = null
var _chicken_loop_stream: AudioStream = null
var is_glider_loop_active: bool = false
var is_zipline_loop_active: bool = false
var is_chicken_loop_active: bool = false
var _streams: Dictionary = {}
var _pool_2d: Array[AudioStreamPlayer] = []
var _pool_2d_prio: Array[int] = []
var _pool_2d_start_ms: Array[int] = []
var _pool_3d: Array[AudioStreamPlayer3D] = []
var _pool_3d_prio: Array[int] = []
var _pool_3d_start_ms: Array[int] = []
var _ambient_player: AudioStreamPlayer
var _ambient_base_db: float = -18.0
var is_world_ambient_active: bool = false
var _tension_player: AudioStreamPlayer
var tension_level: float = 0.0
var _storm_wind_player: AudioStreamPlayer
var storm_wind_level: float = 0.0
var _biome_amb_player: AudioStreamPlayer
var _biome_amb_base_db: float = -19.0
var _biome_amb_tween: Tween = null
var current_biome_ambience: String = ""
var _active_biome_track: String = ""
var _bgm_players: Array[AudioStreamPlayer] = []
var _music_player: AudioStreamPlayer = null
var _bgm_active_idx: int = 0
var _bgm_base_db: float = -11.5
var _bgm_fade_tween: Tween = null
var _bgm_duck_db: float = 0.0
var _bgm_duck_target: float = 0.0
var _bgm_duck_timer: float = 0.0
var _idx_2d: int = 0
var _idx_3d: int = 0


func _ensure_audio_buses() -> void:
	for bus_name in [BUS_BGM, BUS_SFX, BUS_AMBIENT]:
		var bidx := AudioServer.get_bus_index(bus_name)
		if bidx < 0:
			AudioServer.add_bus()
			bidx = AudioServer.bus_count - 1
			AudioServer.set_bus_name(bidx, bus_name)
		AudioServer.set_bus_send(bidx, "Master")
	# Round 78: Install LowPassFilter on BUS_AMBIENT for warm indoor acoustic muffling!
	var amb_idx := AudioServer.get_bus_index(BUS_AMBIENT)
	if amb_idx >= 0:
		_ambient_lpf = null
		for ei in range(AudioServer.get_bus_effect_count(amb_idx)):
			var eff := AudioServer.get_bus_effect(amb_idx, ei)
			if eff is AudioEffectLowPassFilter:
				_ambient_lpf = eff as AudioEffectLowPassFilter
				break
		if _ambient_lpf == null:
			_ambient_lpf = AudioEffectLowPassFilter.new()
			_ambient_lpf.cutoff_hz = INDOOR_LPF_OUTDOOR_HZ
			_ambient_lpf.resonance = 0.55
			AudioServer.add_bus_effect(amb_idx, _ambient_lpf)
		else:
			_ambient_lpf.cutoff_hz = INDOOR_LPF_OUTDOOR_HZ


func _apply_bgm_bus_volume() -> void:
	var bidx := AudioServer.get_bus_index(BUS_BGM)
	if bidx < 0:
		return
	var is_muted := (music_volume <= MUTE_EPS)
	var chicken_bgm_dip := -16.0 if is_chicken_loop_active else 0.0
	AudioServer.set_bus_mute(bidx, is_muted)
	AudioServer.set_bus_volume_db(bidx, -80.0 if is_muted else (linear_to_db(music_volume) + _bgm_duck_db + chicken_bgm_dip))


func _apply_sfx_and_ambient_bus_volumes() -> void:
	var is_muted := (sfx_volume <= MUTE_EPS)
	var vol_db := -80.0 if is_muted else linear_to_db(sfx_volume)
	for bus_name in [BUS_SFX, BUS_AMBIENT]:
		var bidx := AudioServer.get_bus_index(bus_name)
		if bidx >= 0:
			AudioServer.set_bus_mute(bidx, is_muted)
			AudioServer.set_bus_volume_db(bidx, vol_db)


func _ready() -> void:
	_ensure_audio_buses()
	for sfx in SFX_NAMES:
		var path := "res://assets/audio/%s.wav" % sfx
		if ResourceLoader.exists(path):
			var st: AudioStream = load(path)
			if sfx in LOOP_STREAMS and st is AudioStreamWAV:
				var wav := (st as AudioStreamWAV).duplicate() as AudioStreamWAV
				wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
				wav.loop_begin = 0
				wav.loop_end = int(round(wav.get_length() * float(wav.mix_rate)))
				st = wav
			_streams[sfx] = st
	# R143b: rapid moving-chicken "buk-buk" = first 0.19s of chicken_cluck (buk, buk | ba-GAWK), cut at runtime so
	# the 415-WAV milestone stays intact. chicken_cluck.wav is imported as plain PCM so its samples can be sliced.
	_streams["chicken_buk"] = _make_wav_head(_streams.get("chicken_cluck"), 0.19)
	# Continuous looping copy of chicken_cluck.wav used while the local player is in chicken form
	# (kept separate from LOOP_STREAMS so the 29/29 stereo world-loop milestone stays intact).
	var cluck_src := _streams.get("chicken_cluck") as AudioStreamWAV
	if cluck_src != null:
		var cluck_loop := cluck_src.duplicate() as AudioStreamWAV
		cluck_loop.loop_mode = AudioStreamWAV.LOOP_FORWARD
		cluck_loop.loop_begin = 0
		cluck_loop.loop_end = int(round(cluck_loop.get_length() * float(cluck_loop.mix_rate)))
		_chicken_loop_stream = cluck_loop
	for i in range(12):
		var p2 := AudioStreamPlayer.new()
		p2.bus = BUS_SFX
		add_child(p2)
		_pool_2d.append(p2)
		_pool_2d_prio.append(0)
		_pool_2d_start_ms.append(0)
	for i in range(16):
		var p3 := AudioStreamPlayer3D.new()
		p3.bus = BUS_SFX
		p3.max_distance = MAX_3D_AUDIO_DISTANCE
		p3.unit_size = 14.0
		p3.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
		add_child(p3)
		_pool_3d.append(p3)
		_pool_3d_prio.append(0)
		_pool_3d_start_ms.append(0)
	_ambient_player = AudioStreamPlayer.new()
	_ambient_player.name = "WorldAmbientPlayer"
	_ambient_player.bus = BUS_AMBIENT
	add_child(_ambient_player)

	_tension_player = AudioStreamPlayer.new()
	_tension_player.name = "FinalCircleTensionPlayer"
	_tension_player.bus = BUS_AMBIENT
	add_child(_tension_player)

	_storm_wind_player = AudioStreamPlayer.new()
	_storm_wind_player.name = "StormWindHowlPlayer"
	_storm_wind_player.bus = BUS_AMBIENT
	add_child(_storm_wind_player)

	_biome_amb_player = AudioStreamPlayer.new()
	_biome_amb_player.name = "BiomeAmbiencePlayer"
	_biome_amb_player.bus = BUS_AMBIENT
	_biome_amb_player.volume_db = -80.0
	add_child(_biome_amb_player)

	_glider_loop_player = AudioStreamPlayer.new()
	_glider_loop_player.name = "GliderWindLoopPlayer"
	_glider_loop_player.bus = BUS_AMBIENT
	_glider_loop_player.volume_db = -80.0
	add_child(_glider_loop_player)

	_zipline_loop_player = AudioStreamPlayer.new()
	_zipline_loop_player.name = "ZiplinePulleyLoopPlayer"
	_zipline_loop_player.bus = BUS_AMBIENT
	_zipline_loop_player.volume_db = -80.0
	add_child(_zipline_loop_player)

	_chicken_loop_player = AudioStreamPlayer.new()
	_chicken_loop_player.name = "ChickenFormLoopPlayer"
	_chicken_loop_player.bus = BUS_SFX
	_chicken_loop_player.volume_db = -2.0
	add_child(_chicken_loop_player)

	for bi in range(2):
		var bp := AudioStreamPlayer.new()
		bp.name = "GhibliBGMDeck_%d" % bi
		bp.bus = BUS_BGM
		bp.volume_db = -80.0
		add_child(bp)
		_bgm_players.append(bp)
	_music_player = _bgm_players[0]

	# Install soft brickwall limiter on Master Bus so full AAA loudness never clips in big fights
	if AudioServer.bus_count > 0:
		var has_lim := false
		for ei in range(AudioServer.get_bus_effect_count(0)):
			if AudioServer.get_bus_effect(0, ei) is AudioEffectLimiter:
				has_lim = true
				break
		if not has_lim:
			var lim := AudioEffectLimiter.new()
			lim.ceiling_db = -0.5
			lim.threshold_db = -2.5
			AudioServer.add_bus_effect(0, lim)

	var saved := GameConfig.load_settings()
	set_output_device(String(saved.get("output_device", "Default")), false)
	set_master_volume(float(saved.get("master_volume", 1.0)), false)
	set_sfx_volume(float(saved.get("sfx_volume", 1.0)), false)
	set_music_volume(float(saved.get("music_volume", 0.85)), false)


func _process(delta: float) -> void:
	if _bgm_duck_timer > 0.0:
		_bgm_duck_timer = maxf(0.0, _bgm_duck_timer - delta)
		var atk_rate := absf(BGM_DUCK_DB) / maxf(0.01, BGM_DUCK_ATTACK_SEC)
		_bgm_duck_db = move_toward(_bgm_duck_db, _bgm_duck_target, atk_rate * delta)
		_apply_bgm_bus_volume()
	elif _bgm_duck_db < -0.005:
		_bgm_duck_target = 0.0
		var rel_rate := absf(BGM_DUCK_DB) / maxf(0.01, BGM_DUCK_RELEASE_SEC)
		_bgm_duck_db = move_toward(_bgm_duck_db, 0.0, rel_rate * delta)
		if _bgm_duck_db > -0.005:
			_bgm_duck_db = 0.0
		_apply_bgm_bus_volume()


func trigger_bgm_duck(dip_db: float = BGM_DUCK_DB, hold_sec: float = BGM_DUCK_HOLD_SEC) -> void:
	_bgm_duck_target = minf(_bgm_duck_target, dip_db)
	_bgm_duck_timer = maxf(_bgm_duck_timer, hold_sec)
	if _bgm_duck_db > _bgm_duck_target:
		_bgm_duck_db = maxf(_bgm_duck_target, _bgm_duck_db - absf(dip_db) * 0.60)
	_apply_bgm_bus_volume()


func get_bgm_duck_db() -> float:
	return _bgm_duck_db


func is_bgm_ducked() -> bool:
	return _bgm_duck_db < -0.25 or _bgm_duck_timer > 0.0


func _make_wav_head(src: AudioStream, seconds: float) -> AudioStream:
	var w := src as AudioStreamWAV
	if w == null or w.format != AudioStreamWAV.FORMAT_16_BITS or w.data.is_empty():
		return src
	var ch := 2 if w.stereo else 1
	var frames := mini(int(seconds * w.mix_rate), w.data.size() / (2 * ch))
	var data := w.data.slice(0, frames * 2 * ch)
	var fade := mini(frames, int(0.012 * w.mix_rate))  # 12 ms fade-out to avoid a click
	for f in range(frames - fade, frames):
		var g := float(frames - f) / float(fade)
		for c in range(ch):
			var o := (f * ch + c) * 2
			data.encode_s16(o, int(data.decode_s16(o) * g))
	var out := AudioStreamWAV.new()
	out.format = AudioStreamWAV.FORMAT_16_BITS
	out.mix_rate = w.mix_rate
	out.stereo = w.stereo
	out.data = data
	return out


func get_sfx_priority(sfx_name: String) -> int:
	if sfx_name in VOICE_PRIORITY_HIGH:
		return 3
	if sfx_name in VOICE_PRIORITY_LOW:
		return 1
	return 2


func get_listener_position() -> Vector3:
	var vp := get_viewport()
	if vp != null:
		var cam := vp.get_camera_3d()
		if cam != null and is_instance_valid(cam):
			return cam.global_position
	return Vector3.INF


func should_cull_3d_sfx(world_pos: Vector3, listener_pos: Vector3 = Vector3.INF) -> bool:
	var lpos := listener_pos
	if not lpos.is_finite():
		lpos = get_listener_position()
	if not lpos.is_finite():
		return false
	return world_pos.distance_squared_to(lpos) > MAX_3D_AUDIO_DISTANCE * MAX_3D_AUDIO_DISTANCE


func _acquire_pool_2d_slot(incoming_prio: int) -> int:
	var pool_n := _pool_2d.size()
	if pool_n <= 0:
		return -1
	for step in range(pool_n):
		var idx := (_idx_2d + step) % pool_n
		if not _pool_2d[idx].playing:
			_idx_2d = (idx + 1) % pool_n
			return idx
	# All 12 2D voices busy: steal lowest-priority (<= incoming_prio), oldest playing slot!
	var best_idx := -1
	var best_prio := 999
	var oldest_ms := 999999999999
	for i in range(pool_n):
		var sp := _pool_2d_prio[i] if i < _pool_2d_prio.size() else 0
		if sp > incoming_prio:
			continue
		var st_ms := _pool_2d_start_ms[i] if i < _pool_2d_start_ms.size() else 0
		if sp < best_prio or (sp == best_prio and st_ms < oldest_ms):
			best_prio = sp
			oldest_ms = st_ms
			best_idx = i
	if best_idx >= 0:
		_idx_2d = (best_idx + 1) % pool_n
	return best_idx


func _acquire_pool_3d_slot(incoming_prio: int, world_pos: Vector3, listener_pos: Vector3) -> int:
	var pool_n := _pool_3d.size()
	if pool_n <= 0:
		return -1
	# 1. Prefer any idle voice (round-robin scan for even usage)
	for step in range(pool_n):
		var idx := (_idx_3d + step) % pool_n
		if not _pool_3d[idx].playing:
			_idx_3d = (idx + 1) % pool_n
			return idx
	# 2. All voices busy: steal lowest-priority (<= incoming_prio) voice, tie-breaking by farthest / oldest!
	var best_idx := -1
	var best_prio := 999
	var best_score := -1.0
	var now_ms := Time.get_ticks_msec()
	var has_listener := listener_pos.is_finite()
	var incoming_dist := world_pos.distance_to(listener_pos) if has_listener else 0.0
	for i in range(pool_n):
		var slot_prio := _pool_3d_prio[i]
		if slot_prio > incoming_prio:
			continue
		var dist_score := _pool_3d[i].global_position.distance_to(listener_pos) if has_listener else 0.0
		var age_score := float(maxi(0, now_ms - _pool_3d_start_ms[i])) * 0.015
		if slot_prio == incoming_prio and has_listener and dist_score + 6.0 < incoming_dist and age_score < 2.5:
			continue
		var steal_score := dist_score + age_score
		if slot_prio < best_prio or (slot_prio == best_prio and steal_score > best_score):
			best_prio = slot_prio
			best_score = steal_score
			best_idx = i
	if best_idx >= 0:
		_idx_3d = (best_idx + 1) % pool_n
	return best_idx


func get_available_output_devices() -> PackedStringArray:
	var devs := AudioServer.get_output_device_list()
	if devs.is_empty():
		return PackedStringArray(["Default"])
	return devs


func set_output_device(dev_name: String, persist: bool = true) -> void:
	var target := dev_name if not dev_name.is_empty() else "Default"
	var devs := get_available_output_devices()
	if not (target in devs):
		target = "Default"
	output_device = target
	if DisplayServer.get_name() != "headless" and AudioServer.get_driver_name() != "Dummy":
		if AudioServer.output_device != target:
			AudioServer.output_device = target
	if persist:
		_has_unsaved_audio = false
		GameConfig.save_settings(master_volume, sfx_volume, music_volume, output_device)
	audio_settings_changed.emit()


func play_test_sound() -> void:
	if master_volume <= 0.01:
		set_master_volume(0.65, true)
	if sfx_volume <= 0.01:
		set_sfx_volume(0.65, true)
	play_sfx("victory_fanfare", 0.0, 0.0)
	if not current_bgm_name.is_empty() and music_volume > MUTE_EPS:
		play_bgm(current_bgm_name, 0.25, _bgm_base_db)


func get_stream(sfx_name: String) -> AudioStream:
	return _streams.get(sfx_name) as AudioStream


func set_master_volume(val: float, persist: bool = true) -> void:
	var prev_muted := (master_volume <= MUTE_EPS)
	master_volume = clampf(val, 0.0, 1.0)
	var is_muted := (master_volume <= MUTE_EPS)
	if AudioServer.bus_count > 0:
		AudioServer.set_bus_mute(0, is_muted)
		AudioServer.set_bus_volume_db(0, -80.0 if is_muted else linear_to_db(master_volume))
	if is_muted:
		_stop_active_sfx_players()
		if _ambient_player != null and _ambient_player.playing:
			_ambient_player.stop()
		if _tension_player != null and _tension_player.playing:
			_tension_player.stop()
		if _storm_wind_player != null and _storm_wind_player.playing:
			_storm_wind_player.stop()
		if _biome_amb_tween != null and _biome_amb_tween.is_valid():
			_biome_amb_tween.kill()
		if _biome_amb_player != null and _biome_amb_player.playing:
			_biome_amb_player.stop()
		if _glider_loop_player != null and _glider_loop_player.playing:
			_glider_loop_player.stop()
		if _zipline_loop_player != null and _zipline_loop_player.playing:
			_zipline_loop_player.stop()
		if _chicken_loop_player != null and _chicken_loop_player.playing:
			_chicken_loop_player.stop()
	elif prev_muted:
		if is_world_ambient_active and sfx_volume > MUTE_EPS:
			start_world_ambient(_ambient_base_db)
		if sfx_volume > MUTE_EPS:
			set_tension_level(tension_level)
			set_storm_wind_level(storm_wind_level)
			if is_chicken_loop_active:
				set_chicken_loop(true)
		if not _active_biome_track.is_empty() and sfx_volume > MUTE_EPS:
			_refresh_biome_ambience_volume(true)
	if persist:
		_has_unsaved_audio = false
		GameConfig.save_settings(master_volume, sfx_volume, music_volume, output_device)
	audio_settings_changed.emit()


func _stop_active_sfx_players() -> void:
	for p2 in _pool_2d:
		if p2 != null and p2.playing:
			p2.stop()
	for p3 in _pool_3d:
		if p3 != null and p3.playing:
			p3.stop()


func set_sfx_volume(val: float, persist: bool = true) -> void:
	sfx_volume = clampf(val, 0.0, 1.0)
	_apply_sfx_and_ambient_bus_volumes()
	var sfx_muted := (sfx_volume <= MUTE_EPS)
	if sfx_muted:
		_stop_active_sfx_players()
		if _ambient_player != null and _ambient_player.playing:
			_ambient_player.stop()
		if _tension_player != null and _tension_player.playing:
			_tension_player.stop()
		if _storm_wind_player != null and _storm_wind_player.playing:
			_storm_wind_player.stop()
		if _biome_amb_tween != null and _biome_amb_tween.is_valid():
			_biome_amb_tween.kill()
		if _biome_amb_player != null and _biome_amb_player.playing:
			_biome_amb_player.stop()
		if _glider_loop_player != null and _glider_loop_player.playing:
			_glider_loop_player.stop()
		if _zipline_loop_player != null and _zipline_loop_player.playing:
			_zipline_loop_player.stop()
		if _chicken_loop_player != null and _chicken_loop_player.playing:
			_chicken_loop_player.stop()
	else:
		if _ambient_player != null:
			_ambient_player.volume_db = _ambient_base_db + AMBIENT_MAKEUP_DB + _indoor_dip_db()
			if is_world_ambient_active and not _ambient_player.playing and DisplayServer.get_name() != "headless" and master_volume > MUTE_EPS:
				start_world_ambient(_ambient_base_db)
		set_tension_level(tension_level)
		set_storm_wind_level(storm_wind_level)
		_refresh_biome_ambience_volume(true)
		if is_chicken_loop_active and master_volume > MUTE_EPS:
			set_chicken_loop(true)
	if persist:
		_has_unsaved_audio = false
		GameConfig.save_settings(master_volume, sfx_volume, music_volume, output_device)
	audio_settings_changed.emit()


func set_music_volume(val: float, persist: bool = true) -> void:
	music_volume = clampf(val, 0.0, 1.0)
	_apply_bgm_bus_volume()
	if _bgm_players.size() == 2:
		var active := _bgm_players[_bgm_active_idx]
		if active != null and active.playing:
			active.volume_db = _bgm_base_db + BGM_MAKEUP_DB
			if music_volume <= MUTE_EPS:
				active.stop()
		elif not current_bgm_name.is_empty() and music_volume > MUTE_EPS and DisplayServer.get_name() != "headless":
			play_bgm(current_bgm_name, 0.6)
	if persist:
		_has_unsaved_audio = false
		GameConfig.save_settings(master_volume, sfx_volume, music_volume, output_device)
	audio_settings_changed.emit()


func flush_audio_settings() -> void:
	if _has_unsaved_audio and is_instance_valid(GameConfig):
		_has_unsaved_audio = false
		GameConfig.save_settings(master_volume, sfx_volume, music_volume, output_device)


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST or what == NOTIFICATION_EXIT_TREE:
		flush_audio_settings()


func _music_db_offset() -> float:
	if music_volume <= MUTE_EPS:
		return -80.0
	return linear_to_db(music_volume)


func play_bgm(track_name: String, fade_sec: float = 1.1, base_db: float = -11.5) -> void:
	if track_name.is_empty():
		stop_bgm(fade_sec)
		return
	var stream := get_stream(track_name)
	if stream == null:
		return
	var already_same := (current_bgm_name == track_name)
	current_bgm_name = track_name
	_bgm_base_db = base_db
	if DisplayServer.get_name() == "headless" or music_volume <= MUTE_EPS or _bgm_players.size() < 2:
		return
	var cur_p := _bgm_players[_bgm_active_idx]
	if already_same and cur_p.playing:
		cur_p.volume_db = _bgm_base_db + BGM_MAKEUP_DB
		_music_player = cur_p
		return
	var next_idx := 1 - _bgm_active_idx
	var next_p := _bgm_players[next_idx]
	next_p.stream = stream
	var target_db := _bgm_base_db + BGM_MAKEUP_DB
	if _bgm_fade_tween != null and _bgm_fade_tween.is_valid():
		_bgm_fade_tween.kill()
	if fade_sec <= 0.05 or not is_inside_tree():
		if cur_p.playing:
			cur_p.stop()
		next_p.volume_db = target_db
		next_p.play()
	else:
		next_p.volume_db = -42.0
		next_p.play()
		_bgm_fade_tween = create_tween()
		_bgm_fade_tween.set_parallel(true)
		_bgm_fade_tween.tween_property(next_p, "volume_db", target_db, fade_sec)
		if cur_p.playing:
			_bgm_fade_tween.tween_property(cur_p, "volume_db", -46.0, fade_sec)
			_bgm_fade_tween.chain().tween_callback(func():
				if is_instance_valid(cur_p):
					cur_p.stop()
			)
	_bgm_active_idx = next_idx
	_music_player = next_p


func stop_bgm(fade_sec: float = 0.6) -> void:
	current_bgm_name = ""
	if _bgm_fade_tween != null and _bgm_fade_tween.is_valid():
		_bgm_fade_tween.kill()
	for bp in _bgm_players:
		if bp != null and bp.playing:
			if fade_sec <= 0.05 or not is_inside_tree() or DisplayServer.get_name() == "headless":
				bp.stop()
			else:
				var tw := create_tween()
				tw.tween_property(bp, "volume_db", -48.0, fade_sec)
				tw.tween_callback(func():
					if is_instance_valid(bp):
						bp.stop()
				)


func _sfx_db_offset() -> float:
	if sfx_volume <= MUTE_EPS:
		return -80.0
	return linear_to_db(sfx_volume)


func get_projectile_sfx(proj_type: String) -> String:
	match proj_type:
		"fireball":
			return "fireball_cast"
		"arcane":
			return "arcane_flow_stack"
		"sniper":
			return "sniper_shot"
		"concussion":
			return "assassin_shadow_chime"
		"axe", "throw_axe":
			return "axe_swing"
		"arrow", "blast_arrow":
			return "bow_shoot"
		_:
			return "fireball_cast"


func _indoor_dip_db() -> float:
	return INDOOR_AMBIENT_DIP_DB if is_indoor_muffled else 0.0


func get_indoor_lpf_cutoff_hz() -> float:
	return _ambient_lpf.cutoff_hz if _ambient_lpf != null else INDOOR_LPF_OUTDOOR_HZ


func _world_ambient_biome_dip_db() -> float:
	return BIOME_WORLD_AMBIENT_CROSSFADE_DB if not _active_biome_track.is_empty() else 0.0


func set_indoor_audio_muffle(is_indoor: bool) -> void:
	if is_indoor_muffled == is_indoor:
		return
	is_indoor_muffled = is_indoor
	var dip := _indoor_dip_db()
	var amb_target := _ambient_base_db + AMBIENT_MAKEUP_DB + dip + _world_ambient_biome_dip_db()
	var biome_target := _biome_amb_base_db + AMBIENT_MAKEUP_DB + dip
	var storm_target := lerpf(-30.0, -10.5, storm_wind_level) + dip
	var lpf_target := INDOOR_LPF_INDOOR_HZ if is_indoor else INDOOR_LPF_OUTDOOR_HZ
	if _indoor_muffle_tween != null and _indoor_muffle_tween.is_valid():
		_indoor_muffle_tween.kill()
	var use_tween := (DisplayServer.get_name() != "headless" and not GameConfig.is_silent_automated_run() and is_inside_tree())
	if not use_tween:
		if _ambient_lpf != null:
			_ambient_lpf.cutoff_hz = lpf_target
		if _ambient_player != null:
			_ambient_player.volume_db = amb_target
		if _biome_amb_player != null and not _active_biome_track.is_empty():
			_biome_amb_player.volume_db = biome_target
		if _storm_wind_player != null and storm_wind_level > 0.01:
			_storm_wind_player.volume_db = storm_target
		return
	_indoor_muffle_tween = create_tween()
	_indoor_muffle_tween.set_parallel(true)
	var has_any_tw := false
	if _ambient_lpf != null:
		_indoor_muffle_tween.tween_property(_ambient_lpf, "cutoff_hz", lpf_target, 0.30)
		has_any_tw = true
	if _ambient_player != null and is_world_ambient_active and _ambient_player.playing:
		_indoor_muffle_tween.tween_property(_ambient_player, "volume_db", amb_target, 0.28)
		has_any_tw = true
	if _biome_amb_player != null and _biome_amb_player.playing and not _active_biome_track.is_empty() and not (_biome_amb_tween != null and _biome_amb_tween.is_valid()):
		_indoor_muffle_tween.tween_property(_biome_amb_player, "volume_db", biome_target, 0.28)
		has_any_tw = true
	if _storm_wind_player != null and _storm_wind_player.playing and storm_wind_level > 0.01:
		_indoor_muffle_tween.tween_property(_storm_wind_player, "volume_db", storm_target, 0.28)
		has_any_tw = true
	if not has_any_tw:
		_indoor_muffle_tween.kill()


func _refresh_biome_ambience_volume(allow_resume: bool = false) -> void:
	if _biome_amb_player == null:
		return
	if _active_biome_track.is_empty() or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS or DisplayServer.get_name() == "headless":
		if _biome_amb_player.playing:
			_biome_amb_player.stop()
		return
	var target_db := _biome_amb_base_db + AMBIENT_MAKEUP_DB + _indoor_dip_db()
	if _biome_amb_player.playing:
		_biome_amb_player.volume_db = target_db
	elif allow_resume:
		var st := get_stream(_active_biome_track)
		if st != null:
			_biome_amb_player.stream = st
			_biome_amb_player.volume_db = target_db
			_biome_amb_player.play()


func set_biome_ambience(biome_id: String) -> void:
	var target_track := ""
	match biome_id:
		"alpine_snow":
			target_track = "alpine_wind_gust"
		"desert_oasis":
			target_track = "desert_wind_whisper"
		"volcanic_caldera":
			target_track = "volcanic_rumble_ambience"
		"ancient_forest":
			target_track = "ambient_spirit_forest"
		"autumn_sunstone", "autumn_ridge":
			target_track = "ambient_autumn_rustle"
		"coastal_harbor":
			target_track = "ambient_ocean_waves"
		_:
			target_track = ""
	current_biome_ambience = biome_id
	if target_track == _active_biome_track:
		if not target_track.is_empty() and _biome_amb_player != null and not _biome_amb_player.playing and DisplayServer.get_name() != "headless" and sfx_volume > MUTE_EPS and master_volume > MUTE_EPS:
			_refresh_biome_ambience_volume(true)
		return
	_active_biome_track = target_track
	# Round 78: Crossfade WorldAmbientPlayer down when entering a dedicated biome ambience!
	if _ambient_player != null and is_world_ambient_active:
		var wa_target := _ambient_base_db + AMBIENT_MAKEUP_DB + _indoor_dip_db() + _world_ambient_biome_dip_db()
		if DisplayServer.get_name() != "headless" and is_inside_tree() and _ambient_player.playing:
			var tw_wa := create_tween()
			tw_wa.tween_property(_ambient_player, "volume_db", wa_target, 0.75)
		else:
			_ambient_player.volume_db = wa_target
	if _biome_amb_tween != null and _biome_amb_tween.is_valid():
		_biome_amb_tween.kill()
	if _biome_amb_player == null or DisplayServer.get_name() == "headless":
		return
	if target_track.is_empty() or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS:
		if _biome_amb_player.playing:
			if sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS or not is_inside_tree():
				_biome_amb_player.stop()
			else:
				_biome_amb_tween = create_tween()
				_biome_amb_tween.tween_property(_biome_amb_player, "volume_db", -48.0, 0.85)
				_biome_amb_tween.tween_callback(func():
					if is_instance_valid(_biome_amb_player) and _active_biome_track.is_empty():
						_biome_amb_player.stop()
				)
		return
	var stream := get_stream(target_track)
	if stream == null:
		return
	var target_db := _biome_amb_base_db + AMBIENT_MAKEUP_DB + _indoor_dip_db()
	if not is_inside_tree():
		_biome_amb_player.stream = stream
		_biome_amb_player.volume_db = target_db
		_biome_amb_player.play()
		return
	if _biome_amb_player.playing and _biome_amb_player.stream != stream:
		_biome_amb_tween = create_tween()
		_biome_amb_tween.tween_property(_biome_amb_player, "volume_db", -46.0, 0.45)
		_biome_amb_tween.tween_callback(func():
			if is_instance_valid(_biome_amb_player) and _active_biome_track == target_track and sfx_volume > MUTE_EPS and master_volume > MUTE_EPS:
				_biome_amb_player.stream = stream
				_biome_amb_player.volume_db = -44.0
				_biome_amb_player.play()
		)
		_biome_amb_tween.tween_property(_biome_amb_player, "volume_db", target_db, 0.65)
	else:
		_biome_amb_player.stream = stream
		if not _biome_amb_player.playing:
			_biome_amb_player.volume_db = -44.0
			_biome_amb_player.play()
		_biome_amb_tween = create_tween()
		_biome_amb_tween.tween_property(_biome_amb_player, "volume_db", target_db, 0.75)


func start_world_ambient(volume_db: float = -18.0) -> void:
	is_world_ambient_active = true
	_ambient_base_db = volume_db
	if DisplayServer.get_name() == "headless" or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS:
		return
	var amb_key := "ambient_twilight_night" if GameConfig.time_of_day == "twilight" else "ambient_meadow_wind"
	var stream := get_stream(amb_key)
	if stream == null:
		stream = get_stream("ambient_meadow_wind")
	if stream == null or _ambient_player == null:
		return
	if _ambient_player.stream != stream:
		_ambient_player.stream = stream
	_ambient_player.volume_db = _ambient_base_db + AMBIENT_MAKEUP_DB + _indoor_dip_db() + _world_ambient_biome_dip_db()
	if not _ambient_player.playing:
		_ambient_player.play()


func refresh_world_ambient_for_tod(fade_sec: float = 1.1) -> void:
	if not is_world_ambient_active or _ambient_player == null:
		return
	var amb_key := "ambient_twilight_night" if GameConfig.time_of_day == "twilight" else "ambient_meadow_wind"
	var stream := get_stream(amb_key)
	if stream == null:
		return
	var target_db := _ambient_base_db + AMBIENT_MAKEUP_DB + _indoor_dip_db() + _world_ambient_biome_dip_db()
	if _ambient_player.stream == stream:
		_ambient_player.volume_db = target_db
		return
	if DisplayServer.get_name() == "headless" or GameConfig.is_silent_automated_run() or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS or fade_sec <= 0.05 or not is_inside_tree():
		_ambient_player.stream = stream
		_ambient_player.volume_db = target_db
		if DisplayServer.get_name() != "headless" and sfx_volume > MUTE_EPS and master_volume > MUTE_EPS:
			_ambient_player.play()
		return
	var tw := create_tween()
	tw.tween_property(_ambient_player, "volume_db", -46.0, fade_sec * 0.45)
	tw.tween_callback(func():
		if is_instance_valid(_ambient_player) and is_world_ambient_active:
			_ambient_player.stream = stream
			_ambient_player.play()
	)
	tw.tween_property(_ambient_player, "volume_db", target_db, fade_sec * 0.55)


func set_glider_wind_loop(active: bool, speed_ratio: float = 1.0) -> void:
	is_glider_loop_active = active
	if _glider_loop_player == null:
		return
	if not active or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS or DisplayServer.get_name() == "headless":
		if _glider_loop_player.playing:
			_glider_loop_player.stop()
		return
	var st := get_stream("glider_wind_loop")
	if st == null:
		return
	if _glider_loop_player.stream != st:
		_glider_loop_player.stream = st
	var r := clampf(speed_ratio, 0.5, 1.6)
	_glider_loop_player.volume_db = lerpf(-17.0, -9.5, clampf((r - 0.5) / 1.1, 0.0, 1.0)) + _indoor_dip_db()
	_glider_loop_player.pitch_scale = lerpf(0.88, 1.18, clampf((r - 0.5) / 1.1, 0.0, 1.0))
	if not _glider_loop_player.playing:
		_glider_loop_player.play()


func set_zipline_pulley_loop(active: bool, speed_ratio: float = 1.0) -> void:
	is_zipline_loop_active = active
	if _zipline_loop_player == null:
		return
	if not active or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS or DisplayServer.get_name() == "headless":
		if _zipline_loop_player.playing:
			_zipline_loop_player.stop()
		return
	var st := get_stream("zipline_pulley_loop")
	if st == null:
		return
	if _zipline_loop_player.stream != st:
		_zipline_loop_player.stream = st
	var r := clampf(speed_ratio, 0.6, 1.5)
	_zipline_loop_player.volume_db = lerpf(-15.5, -8.5, clampf((r - 0.6) / 0.9, 0.0, 1.0)) + _indoor_dip_db()
	_zipline_loop_player.pitch_scale = lerpf(0.92, 1.22, clampf((r - 0.6) / 0.9, 0.0, 1.0))
	if not _zipline_loop_player.playing:
		_zipline_loop_player.play()


func set_chicken_loop(active: bool) -> void:
	var changed := (is_chicken_loop_active != active)
	is_chicken_loop_active = active
	if changed:
		_apply_bgm_bus_volume()
	if _chicken_loop_player == null:
		return
	if not active or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS or DisplayServer.get_name() == "headless":
		if _chicken_loop_player.playing:
			_chicken_loop_player.stop()
		return
	var st: AudioStream = _chicken_loop_stream if _chicken_loop_stream != null else get_stream("chicken_cluck")
	if st == null:
		return
	if _chicken_loop_player.stream != st:
		_chicken_loop_player.stream = st
	_chicken_loop_player.volume_db = -2.0 + SFX_MAKEUP_DB
	_chicken_loop_player.pitch_scale = 1.0
	if not _chicken_loop_player.playing:
		_chicken_loop_player.play()


func stop_world_ambient() -> void:
	is_world_ambient_active = false
	is_indoor_muffled = false
	if _ambient_lpf != null:
		_ambient_lpf.cutoff_hz = INDOOR_LPF_OUTDOOR_HZ
	if _indoor_muffle_tween != null and _indoor_muffle_tween.is_valid():
		_indoor_muffle_tween.kill()
	if _ambient_player != null and _ambient_player.playing:
		_ambient_player.stop()
	set_biome_ambience("")
	if _biome_amb_player != null and _biome_amb_player.playing:
		_biome_amb_player.stop()
	set_glider_wind_loop(false)
	set_zipline_pulley_loop(false)
	set_chicken_loop(false)
	set_tension_level(0.0)
	set_storm_wind_level(0.0)


func set_tension_level(level: float) -> void:
	tension_level = clampf(level, 0.0, 1.0)
	if _tension_player == null:
		return
	if tension_level <= 0.01 or DisplayServer.get_name() == "headless" or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS:
		if _tension_player.playing:
			_tension_player.stop()
		return
	var stream := get_stream("final_circle_tension")
	if stream == null:
		return
	if _tension_player.stream != stream:
		_tension_player.stream = stream
	_tension_player.volume_db = lerpf(-28.0, -11.0, tension_level)
	if not _tension_player.playing:
		_tension_player.play()


func set_storm_wind_level(level: float) -> void:
	storm_wind_level = clampf(level, 0.0, 1.0)
	if _storm_wind_player == null:
		return
	if storm_wind_level <= 0.01 or DisplayServer.get_name() == "headless" or sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS:
		if _storm_wind_player.playing:
			_storm_wind_player.stop()
		return
	var stream := get_stream("storm_wind_howl")
	if stream == null:
		return
	if _storm_wind_player.stream != stream:
		_storm_wind_player.stream = stream
	_storm_wind_player.volume_db = lerpf(-30.0, -10.5, storm_wind_level) + _indoor_dip_db()
	if not _storm_wind_player.playing:
		_storm_wind_player.play()


func _passes_sfx_dedup(sfx_name: String, is_3d: bool = false) -> bool:
	var now_ms := Time.get_ticks_msec()
	var bucket_key := ("3d:" if is_3d else "2d:") + sfx_name
	var prev_ms := int(_sfx_last_played_ms.get(bucket_key, -9999))
	if (now_ms - prev_ms) < SFX_DEDUP_COOLDOWN_MS:
		return false
	_sfx_last_played_ms[bucket_key] = now_ms
	return true


func play_sfx(sfx_name: String, volume_db: float = -4.0, pitch_jitter: float = 0.06, pitch_scale: float = 1.0) -> void:
	if sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS:
		return
	var stream: AudioStream = _streams.get(sfx_name)
	if stream == null:
		return
	if sfx_name in BGM_DUCK_SFX:
		trigger_bgm_duck()
	if not _passes_sfx_dedup(sfx_name, false):
		return
	if DisplayServer.get_name() == "headless":
		return
	var prio := get_sfx_priority(sfx_name)
	var slot := _acquire_pool_2d_slot(prio)
	if slot < 0:
		return
	var p := _pool_2d[slot]
	if slot < _pool_2d_prio.size():
		_pool_2d_prio[slot] = prio
		_pool_2d_start_ms[slot] = Time.get_ticks_msec()
	p.stream = stream
	p.volume_db = volume_db + SFX_MAKEUP_DB
	p.pitch_scale = clampf(pitch_scale + randf_range(-pitch_jitter, pitch_jitter), 0.5, 2.0)
	p.play()


## Round 130 (AI Council Polish Sprint 2): Local-shooter-only 2D confirmation audio layer.
## Ensures long-range (>58m) crits, headshots, high-ground hits & chicken knockdowns ring crisply
## on the shooter's machine with ZERO LAN Host bleed (invoked only on the local attacker's endpoint).
func play_local_hit_feedback(is_chicken: bool, is_crit: bool = false, is_headshot: bool = false, is_high_ground: bool = false) -> void:
	var base_pitch: float = 1.14 if is_headshot else (1.08 if is_crit else 1.0)
	play_sfx("hit_marker", -3.0, 0.04, base_pitch)
	if is_headshot:
		play_sfx("headshot_kill_crunch", -3.5, 0.03, 1.02)
	elif is_crit:
		play_sfx("crit_hit", -4.5, 0.04, 1.02)
	if is_high_ground and (is_crit or is_headshot):
		play_sfx("high_ground_crit", -4.5, 0.03, 1.0)
	if is_chicken:
		play_sfx("chicken_knockdown_pop", -6.5, 0.05, 1.08)


func play_local_shield_break_confirm() -> void:
	play_sfx("armor_break_shatter", -3.0, 0.03, 1.0)


func play_sfx_3d(sfx_name: String, world_pos: Vector3, volume_db: float = -2.0, pitch_jitter: float = 0.08) -> void:
	if sfx_volume <= MUTE_EPS or master_volume <= MUTE_EPS:
		return
	var stream: AudioStream = _streams.get(sfx_name)
	if stream == null:
		return
	var lpos := get_listener_position()
	if should_cull_3d_sfx(world_pos, lpos):
		return
	if sfx_name in BGM_DUCK_SFX:
		trigger_bgm_duck()
	if not _passes_sfx_dedup(sfx_name, true):
		return
	if DisplayServer.get_name() == "headless":
		return
	var prio := get_sfx_priority(sfx_name)
	var slot := _acquire_pool_3d_slot(prio, world_pos, lpos)
	if slot < 0:
		return
	var p := _pool_3d[slot]
	_pool_3d_prio[slot] = prio
	_pool_3d_start_ms[slot] = Time.get_ticks_msec()
	p.global_position = world_pos
	p.stream = stream
	p.volume_db = volume_db + SFX_MAKEUP_DB
	p.pitch_scale = randf_range(1.0 - pitch_jitter, 1.0 + pitch_jitter)
	p.play()
