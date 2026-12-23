class_name Combatant
extends CharacterBody3D

signal state_changed(combatant: Combatant)
signal stats_changed(combatant: Combatant)
signal armor_shattered(victim: Combatant, attacker_id: int)
signal elemental_reaction_triggered(victim: Combatant, reaction_id: String, attacker_id: int, bonus_dmg: float)
signal perfect_dodge_triggered(actor: Combatant, threat_type: String)
signal build_harmony_changed(combatant: Combatant, harmony_id: String)

enum LifeState { HUMAN, MOUNTED, CHICKEN, ELIMINATED }

const GRAVITY: float = 24.0
const JUMP_SPEED: float = 9.8
const COYOTE_TIME: float = 0.14
const JUMP_BUFFER_TIME: float = 0.14
const HEAVY_LANDING_SPEED_THRESHOLD: float = 9.5
const CHICKEN_MAX_HP: float = 600.0
const CHICKEN_REVIVE_TIME: float = 12.0
const CHICKEN_MIN_REVIVE_TIME: float = 6.5
const CHICKEN_CLUTCH_SHAVE_FLOOR: float = 1.5
const CHICKEN_DASH_COOLDOWN: float = 3.5
const CHICKEN_PECK_COOLDOWN: float = 0.65
const CHICKEN_PECK_DAMAGE: float = 65.0
const CHICKEN_PECK_RANGE: float = 2.8
const CHICKEN_PECK_REVIVE_BONUS: float = 0.5
const CHICKEN_MAX_REVIVE_BONUSES: int = 2
const CHICKEN_EGG_COOLDOWN: float = 6.0
const CHICKEN_EGG_FUSE: float = 0.70
const CHICKEN_EGG_RADIUS: float = 4.5
const CHICKEN_EGG_DAMAGE: float = 55.0
const CHICKEN_EGG_KNOCKBACK: float = 6.5
const CHICKEN_EGG_REVIVE_BONUS: float = 1.0
const CHICKEN_EGG_SLOW_MULT: float = 0.82
const CHICKEN_CLUTCH_THRESHOLD: float = 3.0
const CHICKEN_CLUTCH_SPEED_MULT: float = 1.18
const MOUNT_SPUR_COOLDOWN: float = 5.5
const MOUNT_SPUR_DURATION: float = 1.8
const MOUNT_SPUR_SPEED_MULT: float = 1.28
const MOUNT_VAULT_COOLDOWN: float = 4.0
const MOUNT_VAULT_UP_VEL: float = 8.5
const MOUNT_VAULT_FWD_VEL: float = 7.2
const MOUNT_ROAD_SPEED_MULT: float = 1.12
const MOUNT_ROAD_WEIGHT_THRESHOLD: float = 0.35
const MOUNT_HOOF_KICK_COOLDOWN: float = 3.2
const MOUNT_HOOF_KICK_RANGE: float = 3.6
const MOUNT_HOOF_KICK_DAMAGE: float = 95.0
const MOUNT_HOOF_KICK_KNOCKBACK: float = 12.5
const MOUNT_VAULT_EMPOWER_DURATION: float = 3.0
const MOUNT_VAULT_EMPOWER_MULT: float = 1.20
const MAX_CLUCKS: int = 3
const WARRIOR_BASE_MAX_HP: float = 1750.0
const WARRIOR_MELEE_CLEAVE_RANGE: float = 4.2
const WARRIOR_MELEE_CLEAVE_DOT: float = 0.35
## Any class can hold any weapon, so the axe has to win up close: 573 DPS vs 369-426 for the ranged weapons.
const WARRIOR_MELEE_CLEAVE_MULT: float = 1.45
const HUNTER_BASE_FIRE_COOLDOWN: float = 0.62
const HUNTER_DODGE_SPEED_MULT: float = 1.28
const ARCANE_SHAVE_CAP_PER_SEC: float = 0.45
const TEMPO_STRIDE_SHAVE_ICD: float = 0.75
const MOVE_CD_SHAVE_WINDOW_SEC: float = 4.0
const MOVE_CD_SHAVE_WINDOW_CAP: float = 3.0
const MAX_DAMAGE_REDUCTION: float = 0.35
const MIN_DAMAGE_TAKEN_MULT: float = 0.65
const GLIDER_MIN_HEIGHT: float = 2.2
const GLIDER_SINK_SPEED: float = 2.55
const GLIDER_AIR_SPEED: float = 13.8
const TACTICAL_F_COOLDOWN := 12.0
const ZIPLINE_RIDE_SPEED: float = 24.0
const ZIPLINE_BOARD_RADIUS: float = 4.8
const ZIPLINE_DISMOUNT_JUMP_VY: float = 7.6
const ZIPLINE_COOLDOWN: float = 1.2
const HIGH_GROUND_MIN_DELTA: float = 3.2
const HIGH_GROUND_DAMAGE_MULT: float = 1.10
const HIGH_GROUND_TERRAIN_CLEARANCE: float = 3.0
const FISHING_CHANNEL_TIME: float = 2.2
const FISHING_INTERACT_RADIUS: float = 4.4
const FISHING_SPOT_RESPAWN: float = 45.0
const FISHING_CANCEL_MOVE_DIST: float = 2.0
const STARFORGED_DMG_MULT: float = 1.06
const STARFORGED_FIRE_CD_MULT: float = 0.94
const MYTHIC_ASCENDED_DMG_MULT: float = 1.05
const OUTGOING_MULT_CAP_PRE_HS: float = 2.15
const OUTGOING_MULT_CAP_WITH_HS: float = 2.75
const HEADSHOT_MULT_CAP: float = 2.00
const EMPOWERED_STRIKE_DURATION: float = 3.0
const EMPOWERED_STRIKE_DMG_MULT: float = 1.20
const BLOODFORGE_KB_IMMUNE_ICD: float = 5.0
const CROUCH_CAPSULE_HEIGHT: float = 1.15
const STAND_CAPSULE_HEIGHT: float = 1.85
const CROUCH_SPEED_MULT: float = 0.58
const MOUNT_COMBAT_ABSORB_MAX: float = 360.0
const MOUNT_HOOF_KICK_ABSORB_WINDOW: float = 0.80
const FROST_WYRM_MAX_ARMOR_BONUS: float = 250.0
const FROST_WYRM_ARMOR_REGEN_PER_SEC: float = 18.0
const CAMP_FEAST_ARMOR_BONUS: float = 150.0
const CAMP_FEAST_HP_REGEN_PER_SEC: float = 15.0
const CAMP_FEAST_ARMOR_REGEN_PER_SEC: float = 12.0
const CAMP_FEAST_SPEED_MULT: float = 1.08
const SUN_SPHINX_CD_MULT: float = 0.90
const SUN_SPHINX_OC_MULT: float = 1.12
const SUN_SPHINX_MAX_HP_BONUS: float = 200.0
const DUO_RESONANCE_DURATION: float = 10.0
const DUO_RESONANCE_COOLDOWN: float = 45.0
const DUO_RESONANCE_DMG_MULT: float = 1.12
const DUO_RESONANCE_SPEED_MULT: float = 1.12
const DUO_RESONANCE_PROJ_SPEED_MULT: float = 1.15
const FESTIVAL_VIGOR_DURATION: float = 30.0
const FESTIVAL_VIGOR_FIRE_CD_MULT: float = 0.90
const FESTIVAL_VIGOR_SPEED_MULT: float = 1.08
const STREAK_CHAMPION_THRESHOLD: int = 3
const STREAK_ARMOR_BONUS: float = 100.0
const STREAK_OC_MULT: float = 1.10
const STREAK_BOUNTY_SHARDS: int = 120
const SKY_AMBUSH_DURATION: float = 3.0
const SKY_AMBUSH_DMG_MULT: float = 1.20
const ELEMENTAL_PRIME_ELEMENTS := ["frost", "ember", "gale", "starlight"]
const ELEMENTAL_REACTION_COOLDOWN: float = 3.5
const ELEMENTAL_PRIME_DEFAULT_DURATION: float = 4.5
const PERFECT_DODGE_COOLDOWN: float = 3.0
const PERFECT_DODGE_COUNTER_WINDOW: float = 3.0
const PERFECT_DODGE_SPEED_DURATION: float = 1.2
const PERFECT_DODGE_SPEED_MULT: float = 1.22
const DAMAGE_RECAP_WINDOW_SEC: float = 15.0
const DAMAGE_RECAP_MAX_ENTRIES: int = 4
const TACTICAL_SLIDE_COOLDOWN: float = 3.4
const TACTICAL_SLIDE_DURATION: float = 0.68
const TACTICAL_SLIDE_SPEED_MULT: float = 1.48
const TACTICAL_SLIDE_DOWNHILL_MAX_BONUS: float = 0.28
const TACTICAL_SLIDE_DR_MULT: float = 0.85
const SLIDE_JUMP_VAULT_HORIZ_MULT: float = 1.24
const SLIDE_JUMP_VAULT_VY_MULT: float = 1.12
const FORGE_EMBER_RUSH_DURATION: float = 12.0
const FORGE_EMBER_RUSH_ARMOR_BONUS: float = 100.0
const FORGE_EMBER_RUSH_SPEED_MULT: float = 1.10
const STORM_RUNNER_SPEED_MULT: float = 1.10
const STORM_RUNNER_ALIGN_DOT: float = 0.45
const STORM_RUNNER_SFX_COOLDOWN: float = 8.0

var entity_id: int = 1
var display_name: String = "Hero"
var class_id: String = "warrior":
	set(v):
		if class_id != v:
			knockback_immune_timer = 0.0
			_bloodforge_kb_icd = 0.0
			_windseeker_shot_timer = 0.0
			_shadow_exec_shot_timer = 0.0
			weapon_class = ""
		class_id = v
## Weapon type held (a CLASSES key; "" = the class's own). Any class can carry any weapon type picked up with E.
var weapon_class: String = ""
var gender: String = "female"
var outfit_id: String = "class_default"
var skin_id: String = "royal_azure"
var back_acc_id: String = "none"
var headgear_id: String = "none"
var hero_hair_id: String = "outfit_default"
var hero_hair_color_id: String = "outfit_default"
var hero_skin_tone_id: String = "outfit_default"
var chicken_skin: String = "blue_royal"
var chicken_hat: String = "crown"
var chicken_outfit: String = "none"
var mount_skin: String = "royal_chestnut"
var mount_hair: String = "mushroom_braid"
var _mount_gait_phase: float = 0.0
var _mount_turn_lean: float = 0.0
var _mount_gait_clip: String = "AnimalArmature|Idle"
var team_id: int = 1
var is_bot: bool = false
var is_local_player: bool = false
var world_ref: Node = null

var life_state: int = LifeState.HUMAN
var hp: float = 1500.0
var max_hp: float = 1500.0
var armor: float = 1500.0
var max_armor: float = 1500.0
var chicken_hp: float = CHICKEN_MAX_HP
var chicken_timer: float = 0.0
var cluck_count: int = 0
var kills: int = 0
var assists: int = 0
var damage_dealt: float = 0.0
var armor_breaks_inflicted: int = 0
var high_ground_hits: int = 0
var last_hit_was_high_ground: bool = false
var _hg_eval_victim_id: int = 0
var _hg_eval_was_hg: bool = false
var _hg_eval_pframe: int = -1
var _hg_eval_phframe: int = -1
var _hg_eval_hit_pos: Vector3 = Vector3.ZERO
var _pending_splash_spawn_y: float = 0.0
var _pending_splash_msec: int = -1
var recent_damagers: Dictionary = {} # attacker_id -> timestamp_msec
static var _shared_hit_flash_mat: StandardMaterial3D = null
var _hit_flash_timer: float = 0.0
var _hit_flash_meshes: Array[MeshInstance3D] = []

var weapon_rarity: int = 0 # 0..3
var ability_rarity: int = 0 # 0..3
var shards: int = 30
var hp_potions: int = 1
var armor_potions: int = 1
var vault_keys: int = 0

var fire_cd: float = 0.0
var move_ab_cd: float = 0.0
var combat_ab_cd: float = 0.0
var telemetry_combat_sec: float = 0.0
var telemetry_move_cd_busy_sec: float = 0.0
var telemetry_move_cd_shave_sec: float = 0.0
var telemetry_move_cd_shave_capped_sec: float = 0.0
var telemetry_move_cd_shave_count: int = 0
var telemetry_move_ab_casts: int = 0
var _tempo_stride_shave_icd: float = 0.0
var _move_shave_budget: float = MOVE_CD_SHAVE_WINDOW_CAP
var rune_id: String = ""
var rune_cd: float = 0.0
var tactical_f_cd: float = 0.0
var shield_bash_timer: float = 0.0
var scout_flare_timer: float = 0.0
var smoke_veil_timer: float = 0.0
var smoke_veil_center: Vector3 = Vector3.ZERO
var _shield_bash_mesh: MeshInstance3D = null
var shield_ward_timer: float = 0.0
var storm_ward_timer: float = 0.0
var overshield_hp: float = 0.0
var max_overshield_hp: float = 200.0
var rune_overclock_stacks: int = 0
var scroll_ascension_level: int = 0
var field_anvil_cooldown: float = 0.0
var field_anvils_deployed: int = 0
var _storm_ward_aura: MeshInstance3D = null
var _shadow_caster_meshes: Array[MeshInstance3D] = []
var _bot_shadows_enabled: bool = true
var _bot_lod_far: bool = false
var _bot_lod_ultradist: bool = false
var _bot_lod_accum: float = 0.0
var _pegasus_wing_l: Node3D = null
var _pegasus_wing_r: Node3D = null
const STORM_WARD_DURATION: float = 12.0
const STORM_WARD_STORM_MULT: float = 0.60
const STORM_WARD_OVERSHIELD: float = 200.0
const FIELD_ANVIL_COST: int = 85
const FIELD_ANVIL_COOLDOWN: float = 55.0
const TEMPO_STRIDE_FIRE_CD_MULT: float = 0.90
const TEMPO_STRIDE_MOVE_CD_SHAVE_FRAC: float = 0.15
var frost_slow_timer: float = 0.0
var frost_barrel_slow_timer: float = 0.0
var custom_slow_timer: float = 0.0
var custom_slow_mult: float = 1.0
var _shield_dome_mesh: MeshInstance3D = null
var is_kill_leader: bool = false
var _bounty_crown_node: Node3D = null
const POWER_CHARGE_MAX: int = 3
const POWER_CHARGE_MAX_BY_CLASS := {
	"mage": 6,
	"warrior": 4,
	"hunter": 4,
	"assassin": 3
}
const MULTI_KILL_WINDOW: float = 14.0
const OVERCHARGE_MAX: float = 100.0
var is_mythic_ascended: bool = false
var power_charge: int = 0
var overcharge: float = 0.0
var overcharge_buff_timer: float = 0.0
var overcharge_casts: int = 0
var multi_kill_count: int = 0
var multi_kill_timer: float = 0.0
var active_perks: Array[String] = []
var perk_points: int = 0
var perk_choices: Array[String] = []
var first_forge_perk_done: bool = false
var active_scroll_id: String = ""
var _scroll_burn_timer: float = 0.0
var _scroll_burn_tick: float = 0.0
var _scroll_burn_attacker: int = 0
var _scroll_regen_sync: float = 0.0
var _ascended_ring_mesh: MeshInstance3D = null
var _soar_timer: float = 0.0
var _soar_vfx_accum: float = 0.0
var is_gliding: bool = false
var _glider_deploy_cd: float = 0.0
var _glider_updraft_grace: float = 0.0
var _glider_visual_node: Node3D = null
var _glider_trail_l: GPUParticles3D = null
var _glider_trail_r: GPUParticles3D = null
var _glider_bank_roll: float = 0.0
var _glider_unfurl_t: float = 0.0
var _glider_trail_vfx_cd: float = 0.0
var _glider_sfx_cd: float = 0.0
var weather_glider_mult: float = 1.0
var glider_dive_speed_bonus: float = 0.0
var _glider_dive_sfx_cd: float = 0.0
var glider_flare_count: int = 0
var headshot_finishers: int = 0
var is_ziplining: bool = false
var zipline_route_idx: int = -1
var zipline_progress: float = 0.0
var zipline_dir: int = 1
var zipline_cd: float = 0.0
var zipline_current_speed: float = ZIPLINE_RIDE_SPEED
var catbus_transit_invuln: bool = false
var _zipline_trolley_node: Node3D = null
var _zipline_spark_cd: float = 0.0
var _zipline_hum_cd: float = 0.0
var is_fishing: bool = false
var fishing_spot_idx: int = -1
var fishing_elapsed: float = 0.0
var fishing_catches_count: int = 0
var last_fish_catch_name: String = ""
var _fishing_rod_node: Node3D = null
var _fishing_start_pos: Vector3 = Vector3.ZERO
var _fishing_bobber_ring: Node3D = null
var fishing_speed_surge_timer: float = 0.0
var gale_rune_surge_timer: float = 0.0
var starforged_weapon: bool = false
var frost_wyrm_blessing: bool = false
var sun_sphinx_blessing: bool = false
var titan_aegis_blessing: bool = false
var stag_vitality_blessing: bool = false
const TITAN_AEGIS_MAX_ARMOR: float = 150.0
const STAG_VITALITY_MAX_HP: float = 150.0
var camp_feast_timer: float = 0.0
var _camp_feast_armor_bonus: float = 0.0
var _r60_regen_sync: float = 0.0
var _starforged_weapon_shimmer: Node3D = null
var duo_resonance_timer: float = 0.0
var duo_resonance_cd: float = 0.0
var duo_resonance_pair_type: String = ""
var duo_resonance_pair_label: String = ""
var _starforged_hit_ring_cd: float = 0.0
var festival_vigor_timer: float = 0.0
var kill_streak: int = 0
var _streak_armor_bonus_applied: bool = false
var _streak_aura_node: Node3D = null
var sky_ambush_timer: float = 0.0:
	set(v):
		sky_ambush_timer = v
		if v <= 0.0 and empowered_strike_source == "sky_ambush":
			empowered_strike_timer = 0.0
			empowered_strike_source = ""
			empowered_strike_element = ""
var sky_ring_combo: int = 0
var sky_ring_combo_timer: float = 0.0
var primed_element: String = ""
var primed_element_timer: float = 0.0
var _elemental_reaction_cd: float = 0.0
var elemental_reactions_triggered: int = 0
var weather_synergy_reactions: int = 0
var _in_elemental_reaction: bool = false
var _primed_aura_mesh: MeshInstance3D = null
var _primed_aura_mat: StandardMaterial3D = null
var perfect_dodges_count: int = 0
var empowered_counter_timer: float = 0.0:
	set(v):
		empowered_counter_timer = v
		if v <= 0.0 and empowered_strike_source == "perfect_dodge":
			empowered_strike_timer = 0.0
			empowered_strike_source = ""
			empowered_strike_element = ""
var _perfect_dodge_cd: float = 0.0
var _perfect_dodge_speed_timer: float = 0.0
var recent_damage_log: Array[Dictionary] = []
var headshots_landed: int = 0
var longest_hit_m: float = 0.0
var class_mastery_procs: int = 0
var knockback_immune_timer: float = 0.0
var _bloodforge_kb_icd: float = 0.0
var empowered_strike_timer: float = 0.0
var empowered_strike_element: String = ""
var empowered_strike_source: String = ""
var is_crouching: bool = false
var mount_absorb_pool: float = 0.0
var mount_absorb_timer: float = 0.0
var _star_scroll_elim_rewarded: bool = false
var _windseeker_shot_timer: float = 0.0
var _shadow_exec_shot_timer: float = 0.0
var _pending_proj_element: String = ""
var _pending_damage_source: String = ""
var _last_damage_source_override: String = ""
var _last_sky_ambush_hit_msec: int = -1
var _last_ambush_strike_msec: int = -1
var _last_seen_frost_slow_timer: float = 0.0
var _last_seen_frost_barrel_timer: float = 0.0
var _last_seen_scroll_burn_timer: float = 0.0
static var _elemental_chain_depth: int = 0
var _was_gliding_prev: bool = false
var _air_time: float = 0.0
var _coyote_timer: float = 0.0
var _jump_buffer_timer: float = 0.0
var _was_on_floor_prev: bool = false
var _air_max_fall_speed: float = 0.0
var _heavy_landing_count: int = 0
var _speed_boost_timer: float = 0.0
var gale_haste_timer: float = 0.0
var blessing_timer: float = 0.0
var pollen_aura_timer: float = 0.0
var clockwork_scout_timer: float = 0.0
var lunar_gravity_timer: float = 0.0
var moonbeam_revive_timer: float = 0.0
var marsh_mist_timer: float = 0.0
var paper_plane_sight_timer: float = 0.0
var frost_aegis_timer: float = 0.0
var mirage_haste_timer: float = 0.0
var island_blessing_id: String = ""
var island_blessing_timer: float = 0.0
var _blessing_regen_sync: float = 0.0
var potion_channel_left: float = 0.0
var potion_channel_total: float = 1.15
var potion_channel_kind: String = ""
var potion_use_cd: float = 0.0
var mount_channel_left: float = 0.0
var mount_channel_total: float = 0.75
var remount_combat_cd: float = 0.0
var shrine_channel_left: float = 0.0
var shrine_channel_total: float = 1.5
var shrine_channel_label: String = ""
var chicken_iframe_timer: float = 0.0
var chicken_dash_cd: float = 0.0
var _chicken_dash_timer: float = 0.0
var _chicken_dash_dir: Vector3 = Vector3.ZERO
var chicken_peck_cd: float = 0.0
var chicken_egg_cd: float = 0.0
var _chicken_revive_bonuses_used: int = 0
var feather_dazzle_timer: float = 0.0
var mount_spur_cd: float = 0.0
var mount_spur_timer: float = 0.0
var mount_vault_cd: float = 0.0
var _mount_spur_vfx_cd: float = 0.0
var is_mount_on_road: bool = false
var _mount_road_chime_cd: float = 0.0
var _mount_road_dust_cd: float = 0.0
var mount_distance_traveled_m: float = 0.0
var _mount_contract_accum_m: float = 0.0
var mount_hoof_kick_cd: float = 0.0
var mount_hoof_kicks_landed: int = 0
var mount_vault_empowered_timer: float = 0.0:
	set(v):
		mount_vault_empowered_timer = v
		if v <= 0.0 and empowered_strike_source == "saddle_vault":
			empowered_strike_timer = 0.0
			empowered_strike_source = ""
			empowered_strike_element = ""
var tactical_slide_cd: float = 0.0
var tactical_slide_timer: float = 0.0
var is_sliding_downhill: bool = false
var _slide_dir: Vector3 = Vector3.ZERO
var _slide_trail_cd: float = 0.0
var _slide_lean_rad: float = 0.0
var slides_performed: int = 0
var slide_vaults_performed: int = 0
var active_build_harmony: String = ""
var build_harmony_procs: int = 0
var forge_ember_rush_timer: float = 0.0
var forge_ember_rush_pyro_ready: bool = false
var forge_ember_rushes_triggered: int = 0
var is_storm_runner_active: bool = false
var storm_runner_seconds: float = 0.0
var _storm_runner_sfx_cd: float = 0.0
var _storm_runner_vfx_cd: float = 0.0
var balcony_leaps_used: int = 0
var is_ads: bool = false
var last_primary_was_melee_cleave: bool = false
var _snow_step_cd: float = 0.0
var _bush_rustle_cd: float = 0.0
var _leap_slam_pending: bool = false
var _last_glow_rarity: int = -1
var _cluck_sfx_timer: float = 0.0
var _cluck_prev_vy: float = 0.0
var _cluck_count: int = 0
var _gallop_sfx_timer: float = 0.0
var _footstep_dust_cd: float = 0.0
var _out_of_combat_timer: float = 0.0
var _warrior_regen_sync: float = 0.0
var arcane_flow_stacks: int = 0
var _arcane_flow_timer: float = 0.0
var _arcane_shave_budget: float = ARCANE_SHAVE_CAP_PER_SEC
var ambush_primed: bool = false
var _attack_anim_timer: float = 0.0
var _combat_aim_timer: float = 0.0
var _weapon_recoil: float = 0.0
var _emote_timer: float = 0.0
var _active_emote_clip: String = ""
var _emote_cd: float = 0.0
var _inspect_cd: float = 0.0
var campfire_cooldown: float = 0.0
var campfire_charges: int = 1
var campfires_deployed: int = 0
var _last_chicken_tick_sec: int = 4
var is_chicken_swimming: bool = false
var is_wading: bool = false
var is_swimming: bool = false
var _water_hop_grace: float = 0.0
var is_chicken_clutch: bool = false
var _chicken_clutch_aura: MeshInstance3D = null
var _swim_bubble_cd: float = 0.0
var _chicken_bruise_seed: int = 0
var _chicken_prev_bruise_zones: Array[int] = []
var _chicken_extra_hits: int = 0
var _chicken_dizzy_node: Node3D = null
var _back_acc_visual: Node3D = null
var _back_prop_node: Node3D = null
var _back_sway_pitch: float = 0.0
var _back_sway_roll: float = 0.0
var _back_sway_bob: float = 0.0
var _prev_back_yaw: float = 0.0
var _human_skeleton: Skeleton3D = null
var _b_spine2: int = -1
var _b_spine3: int = -1
var _b_uarm_r: int = -1
var _b_larm_r: int = -1
var _b_uarm_l: int = -1
var _b_larm_l: int = -1
var _b_head: int = -1
var _bone_overlay_applied: Dictionary = {}
var _bone_pose_after_overlay: Dictionary = {}
var _is_upper_body_blending: bool = false
var _upper_body_blend_weight: float = 0.0
# Swim pose (GTA-style): front-crawl when moving (body near-horizontal, alternating arm strokes, run clip = flutter
# kick), treading water when still. Driven from position so remote players show it too.
const SWIM_BODY_PITCH := 1.38  # rad the body tips forward while crawling
var _swim_w: float = 0.0
var _swim_move_w: float = 0.0
var _swim_phase: float = 0.0
var _upper_body_recoil_kick: float = 0.0
var _upper_body_swing_phase: float = 0.0
var _ultimate_pose_timer: float = 0.0
var _ultimate_pose_dur: float = 0.72
var _ultimate_pose_class: String = ""
var _storm_tick_accum: float = 0.0
var _pose_sync_accum: float = 0.0
var _visual_yaw: float = 0.0
var _aim_yaw: float = 0.0
var _aim_pitch: float = 0.0
var _last_attacker_id: int = 0

var _col_shape: CollisionShape3D
var _capsule: CapsuleShape3D
var _visual_pivot: Node3D
var _human_node: Node3D
var _human_anim: AnimationPlayer
var _horse_node: Node3D
var _horse_anim: AnimationPlayer
var _chicken_node: Node3D
var _chicken_anim: AnimationPlayer
var _muzzle_marker: Marker3D

var _overhead_root: Node3D
var _name_label: Label3D
var _hp_bar_fill: MeshInstance3D
var _armor_bar_fill: MeshInstance3D

# Remote interpolation targets
var _net_target_pos: Vector3 = Vector3.ZERO
var _net_has_target: bool = false
var _net_moving: bool = false
var _net_grounded: bool = true


func _ready() -> void:
	process_priority = 10
	_setup_collision()
	_setup_visuals()
	_setup_overhead_ui()
	_apply_class_stats()
	_refresh_weapon_glow()
	_refresh_state_visuals()


func _setup_collision() -> void:
	floor_max_angle = deg_to_rad(52.0)
	floor_snap_length = 0.35
	floor_block_on_wall = false
	_col_shape = CollisionShape3D.new()
	_capsule = CapsuleShape3D.new()
	_capsule.radius = 0.46
	_capsule.height = 1.85
	_col_shape.shape = _capsule
	_col_shape.position = Vector3(0.0, 0.925, 0.0)
	add_child(_col_shape)


func _setup_visuals() -> void:
	_visual_pivot = Node3D.new()
	_visual_pivot.name = "VisualPivot"
	add_child(_visual_pivot)

	var built := SkinApplier.build_dressed_hero(gender, class_id, outfit_id, skin_id, true, back_acc_id, headgear_id, hero_hair_id, hero_hair_color_id, hero_skin_tone_id)
	if built["node"] != null:
		_human_node = built["node"]
		_human_anim = built["anim"]
		_back_acc_visual = _human_node.find_child("BackAccVisual", true, false) as Node3D
		_back_prop_node = _find_propeller_child(_back_acc_visual) if _back_acc_visual != null else null
		_human_skeleton = _find_skeleton(_human_node)
		_cache_upper_body_bones()
		_visual_pivot.add_child(_human_node)

	# Round 110 (Phase 6 Sprint 3): Lazy Bot Horse & Chicken Rigs — humans build eagerly (0ms mount/chicken hitch),
	# bots instantiate Mount/Chicken rigs on first state transition (saves ~1,650 unused MeshInstances & ~1.7M verts at match start!).
	if not is_bot:
		_ensure_horse_visual_built()
		_ensure_chicken_visual_built()

	_muzzle_marker = Marker3D.new()
	_muzzle_marker.position = Vector3(-0.32, 1.42, 0.75) # +Z is visual front inside _visual_pivot (clears 1.05m 2F sills cleanly)
	_visual_pivot.add_child(_muzzle_marker)
	_refresh_visual_shadow_cache()


func _ensure_horse_visual_built() -> void:
	if _horse_node != null and is_instance_valid(_horse_node):
		return
	if _visual_pivot == null or not is_instance_valid(_visual_pivot):
		return
	var mdef: Dictionary = GameConfig.MOUNT_SKINS.get(mount_skin, GameConfig.MOUNT_SKINS["royal_chestnut"])
	var horse_path := String(mdef.get("horse_model", "res://assets/models/mounts/Horse.glb"))
	if not ResourceLoader.exists(horse_path):
		return
	var hps: PackedScene = load(horse_path)
	if hps == null:
		return
	_horse_node = hps.instantiate() as Node3D
	_horse_node.scale = Vector3.ONE * 0.48
	_horse_node.visible = (life_state == LifeState.MOUNTED)
	SkinApplier.equip_warhorse_armor(_horse_node, skin_id, mount_skin, mount_hair)
	_visual_pivot.add_child(_horse_node)
	_horse_anim = _find_anim_player(_horse_node)
	_configure_loop_anims(_horse_anim, ["AnimalArmature|Idle", "AnimalArmature|Walk", "AnimalArmature|Trot", "AnimalArmature|Gallop"])
	if life_state != LifeState.MOUNTED and _horse_anim != null:
		_horse_anim.stop()
	_attach_mount_trail_vfx(_horse_node, mdef.get("trail_color", Color(1.0, 0.84, 0.36)))
	_pegasus_wing_l = _horse_node.find_child("PegasusWingL", true, false) as Node3D
	_pegasus_wing_r = _horse_node.find_child("PegasusWingR", true, false) as Node3D


func _ensure_chicken_visual_built() -> void:
	if _chicken_node != null and is_instance_valid(_chicken_node):
		return
	if _visual_pivot == null or not is_instance_valid(_visual_pivot):
		return
	var c_path := "res://assets/models/custom/chicken_royal.glb"
	if not ResourceLoader.exists(c_path):
		return
	var cps: PackedScene = load(c_path)
	if cps == null:
		return
	_chicken_node = cps.instantiate() as Node3D
	_chicken_node.scale = Vector3.ONE * 1.05
	_chicken_node.visible = (life_state == LifeState.CHICKEN)
	SkinApplier.apply_chicken_style(_chicken_node, chicken_skin, chicken_hat, chicken_outfit)
	_visual_pivot.add_child(_chicken_node)
	_chicken_anim = _find_anim_player(_chicken_node)
	_configure_loop_anims(_chicken_anim, ["Idle", "Run", "Jump"])
	if life_state != LifeState.CHICKEN and _chicken_anim != null:
		_chicken_anim.stop()


func _refresh_visual_shadow_cache() -> void:
	_shadow_caster_meshes.clear()
	_pegasus_wing_l = _horse_node.find_child("PegasusWingL", true, false) as Node3D if is_instance_valid(_horse_node) else null
	_pegasus_wing_r = _horse_node.find_child("PegasusWingR", true, false) as Node3D if is_instance_valid(_horse_node) else null
	if _visual_pivot == null or not is_instance_valid(_visual_pivot):
		return
	const TINY_NO_SHADOW_TOKENS := [
		"eye", "pupil", "blush", "cheek", "brow", "mouth", "lash",
		"ribbon", "pin", "gem", "button", "outline", "rim", "glow",
		"aura", "star", "petal", "spark", "collar", "buckle", "trail", "muzzle", "whisker"
	]
	var stk: Array[Node] = [_visual_pivot]
	while not stk.is_empty():
		var cur: Node = stk.pop_back()
		if cur is MeshInstance3D:
			var mi := cur as MeshInstance3D
			if mi.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:
				var nlow := mi.name.to_lower()
				var strip_sh := false
				for tok in TINY_NO_SHADOW_TOKENS:
					if tok in nlow:
						strip_sh = true
						break
				if strip_sh:
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				else:
					_shadow_caster_meshes.append(mi)
		for ch in cur.get_children():
			stk.append(ch)
	_bot_shadows_enabled = true
	_bot_lod_far = false
	_bot_lod_accum = float(entity_id % 6) * 0.04


func _update_bot_distance_lod(delta: float) -> void:
	if not is_bot:
		return
	_bot_lod_accum += delta
	if _bot_lod_accum < 0.25:
		return
	_bot_lod_accum = 0.0
	var vp := get_viewport() if is_inside_tree() else null
	var cam := vp.get_camera_3d() if vp != null else null
	if cam == null:
		return
	var dist_sq: float = global_position.distance_squared_to(cam.global_position)
	_bot_lod_far = (dist_sq > 3025.0) # 55m cosmetic sway / procedural twist LOD
	var was_ultra: bool = _bot_lod_ultradist
	if (not _bot_lod_ultradist) and dist_sq > 8100.0: # > 90m pause distant bot skeletal skinning
		_bot_lod_ultradist = true
	elif _bot_lod_ultradist and dist_sq < 7225.0: # < 85m resume hysteresis
		_bot_lod_ultradist = false
	if _bot_lod_ultradist != was_ultra:
		if _bot_lod_ultradist:
			if _human_anim != null and _human_anim.is_playing():
				_human_anim.pause()
			if _horse_anim != null and _horse_anim.is_playing():
				_horse_anim.pause()
		else:
			if life_state == LifeState.MOUNTED and _horse_node == null:
				_ensure_horse_visual_built()
			if life_state == LifeState.CHICKEN and _chicken_node == null:
				_ensure_chicken_visual_built()
			# Nothing to resume on a rig that was never played: the pose update starts its first clip
			if _human_anim != null and _human_anim.assigned_animation != "" and (life_state == LifeState.HUMAN or life_state == LifeState.MOUNTED):
				_human_anim.play()
			if _horse_anim != null and _horse_anim.assigned_animation != "" and life_state == LifeState.MOUNTED:
				_horse_anim.play()
	if _visual_pivot != null and is_instance_valid(_visual_pivot):
		if _visual_pivot.visible and dist_sq > 24025.0: # > 155m cull sub-6px bot mesh
			_visual_pivot.visible = false
		elif (not _visual_pivot.visible) and dist_sq < 21025.0: # < 145m hysteresis restore
			_visual_pivot.visible = true
	if _bot_shadows_enabled and dist_sq > 1296.0: # > 36m disable shadow casting
		_bot_shadows_enabled = false
		for smi in _shadow_caster_meshes:
			if is_instance_valid(smi):
				smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	elif (not _bot_shadows_enabled) and dist_sq < 1024.0: # < 32m hysteresis re-enable
		_bot_shadows_enabled = true
		for smi in _shadow_caster_meshes:
			if is_instance_valid(smi):
				smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON


func _attach_mount_trail_vfx(horse_root: Node3D, col: Color) -> void:
	if horse_root == null:
		return
	var tr := GPUParticles3D.new()
	tr.name = "MountTrailFX"
	tr.position = Vector3(0.0, 0.35, -1.65)
	tr.emitting = false
	tr.amount = 24
	tr.lifetime = 0.72
	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pmat.emission_box_extents = Vector3(0.46, 0.16, 0.38)
	pmat.direction = Vector3(0.0, 0.55, -1.0)
	pmat.spread = 34.0
	pmat.gravity = Vector3(0.0, 0.50, 0.0)
	pmat.initial_velocity_min = 0.7
	pmat.initial_velocity_max = 1.6
	pmat.scale_min = 0.65
	pmat.scale_max = 1.35
	tr.process_material = pmat

	var qm := SphereMesh.new()
	qm.radius = 0.11
	qm.height = 0.22
	qm.radial_segments = 10
	qm.rings = 6
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		var shd := load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
		var smat := ShaderMaterial.new()
		smat.shader = shd
		var warm_hi := col.lerp(Color(1.0, 0.96, 0.82), 0.55)
		var cool_sh := col.lerp(Color(0.32, 0.42, 0.38), 0.55)
		smat.set_shader_parameter("color_highlight", Color(warm_hi.r, warm_hi.g, warm_hi.b, 1.0))
		smat.set_shader_parameter("color_mid", Color(col.r, col.g, col.b, 0.85))
		smat.set_shader_parameter("color_shadow", Color(cool_sh.r, cool_sh.g, cool_sh.b, 0.85))
		smat.set_shader_parameter("rim_color", Color(1.0, 0.96, 0.78, 1.0))
		smat.set_shader_parameter("puff_displacement", 0.16)
		smat.set_shader_parameter("emission_boost", 1.35)
		smat.set_shader_parameter("dissolve", 0.15)
		qm.material = smat
	else:
		var smat := StandardMaterial3D.new()
		smat.albedo_color = col
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		qm.material = smat
	tr.draw_pass_1 = qm
	tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	horse_root.add_child(tr)


func _attach_weapon_to_hand(human_root: Node3D, weapon_path: String) -> void:
	if not ResourceLoader.exists(weapon_path):
		return
	var sk := _find_skeleton(human_root)
	if sk == null:
		return
	var bone_idx := sk.find_bone("handslot.r")
	if bone_idx < 0:
		return
	var ba := BoneAttachment3D.new()
	ba.bone_name = "handslot.r"
	sk.add_child(ba)
	var wps: PackedScene = load(weapon_path)
	if wps != null:
		var w := wps.instantiate() as Node3D
		w.scale = Vector3.ONE * 1.1
		if get_weapon_class() == "assassin":
			w.rotation_degrees = Vector3(0.0, 0.0, 0.0)
			w.position = Vector3(0.0, 0.05, 0.15)
		elif get_weapon_class() == "hunter":
			w.rotation_degrees = Vector3(0.0, 180.0, 0.0)
		ba.add_child(w)


func _find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for ch in n.get_children():
		var found := _find_skeleton(ch)
		if found != null:
			return found
	return null


func _find_anim_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n as AnimationPlayer
	for ch in n.get_children():
		var found := _find_anim_player(ch)
		if found != null:
			return found
	return null


func _configure_loop_anims(ap: AnimationPlayer, loop_names: Array) -> void:
	if ap == null:
		return
	for an in loop_names:
		if ap.has_animation(an):
			var anim := ap.get_animation(an)
			if anim != null:
				anim.loop_mode = Animation.LOOP_LINEAR


func _setup_overhead_ui() -> void:
	_overhead_root = Node3D.new()
	_overhead_root.position = Vector3(0.0, 2.45, 0.0)
	add_child(_overhead_root)

	if is_local_player:
		_overhead_root.visible = false
		return

	_name_label = Label3D.new()
	_name_label.text = display_name
	_name_label.font_size = 38
	_name_label.outline_size = 8
	_name_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	var is_ally := _compute_is_ally_for_local()
	_name_label.no_depth_test = is_ally
	_name_label.position = Vector3(0.0, 0.28, 0.0)
	_name_label.modulate = Color(0.45, 0.88, 1.0) if is_ally else Color(1.0, 0.42, 0.38)
	_overhead_root.add_child(_name_label)

	var bg := _make_bar_quad(Vector2(1.24, 0.18), Color(0.08, 0.09, 0.12, 0.85))
	_overhead_root.add_child(bg)

	_hp_bar_fill = _make_bar_quad(Vector2(1.16, 0.08), Color(0.22, 0.90, 0.36))
	_hp_bar_fill.position = Vector3(0.0, -0.03, 0.01)
	_overhead_root.add_child(_hp_bar_fill)

	_armor_bar_fill = _make_bar_quad(Vector2(1.16, 0.06), Color(0.22, 0.78, 1.0))
	_armor_bar_fill.position = Vector3(0.0, 0.05, 0.01)
	_overhead_root.add_child(_armor_bar_fill)


func _compute_is_ally_for_local() -> bool:
	if GameConfig.match_mode == "duel_1v1":
		return false
	var local_team: int = 1
	if world_ref != null and "local_player" in world_ref and is_instance_valid(world_ref.local_player):
		local_team = world_ref.local_player.team_id
	elif NetworkManager.is_networked and multiplayer.multiplayer_peer != null:
		var my_id: int = multiplayer.get_unique_id()
		if NetworkManager.players.has(my_id) and NetworkManager.players[my_id] is Dictionary:
			local_team = int((NetworkManager.players[my_id] as Dictionary).get("team_id", 1))
	return team_id == local_team


func refresh_overhead_team_color() -> void:
	if _name_label == null or not is_instance_valid(_name_label) or is_local_player:
		return
	var is_ally := _compute_is_ally_for_local()
	_name_label.no_depth_test = is_ally
	_name_label.modulate = Color(0.45, 0.88, 1.0) if is_ally else Color(1.0, 0.42, 0.38)


func _get_shared_bar_mat(col: Color) -> StandardMaterial3D:
	var cache: Dictionary = GameConfig.runtime_material_cache if GameConfig != null else {}
	var mkey := "bar_mat|%08x" % col.to_rgba32()
	if GameConfig != null and cache.has(mkey):
		var hm: StandardMaterial3D = cache[mkey] as StandardMaterial3D
		if hm != null:
			return hm
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if GameConfig != null:
		cache[mkey] = mat
	return mat


func _make_bar_quad(sz: Vector2, col: Color) -> MeshInstance3D:
	var cache: Dictionary = GameConfig.runtime_material_cache if GameConfig != null else {}
	var mat := _get_shared_bar_mat(col)
	var qkey := "bar_qm|%d|%d|%08x" % [int(round(sz.x * 100.0)), int(round(sz.y * 100.0)), col.to_rgba32()]
	var qm: QuadMesh = null
	if GameConfig != null and cache.has(qkey):
		qm = cache[qkey] as QuadMesh
	if qm == null:
		qm = QuadMesh.new()
		qm.size = sz
		qm.material = mat
		if GameConfig != null:
			cache[qkey] = qm
	var mi := MeshInstance3D.new()
	mi.mesh = qm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mi


func _apply_class_stats() -> void:
	var cdef: Dictionary = GameConfig.CLASSES.get(class_id, GameConfig.CLASSES["warrior"])
	sun_sphinx_blessing = false
	duo_resonance_timer = 0.0
	duo_resonance_cd = 0.0
	duo_resonance_pair_type = ""
	duo_resonance_pair_label = ""
	festival_vigor_timer = 0.0
	kill_streak = 0
	_streak_armor_bonus_applied = false
	if is_instance_valid(_streak_aura_node):
		_streak_aura_node.visible = false
	sky_ambush_timer = 0.0
	sky_ring_combo = 0
	sky_ring_combo_timer = 0.0
	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = 0.0
	empowered_counter_timer = 0.0
	empowered_strike_timer = 0.0
	empowered_strike_element = ""
	empowered_strike_source = ""
	_perfect_dodge_cd = 0.0
	_perfect_dodge_speed_timer = 0.0
	knockback_immune_timer = 0.0
	_bloodforge_kb_icd = 0.0
	is_crouching = false
	mount_absorb_pool = 0.0
	mount_absorb_timer = 0.0
	_star_scroll_elim_rewarded = false
	_windseeker_shot_timer = 0.0
	_shadow_exec_shot_timer = 0.0
	is_mount_on_road = false
	_mount_road_chime_cd = 0.0
	_mount_road_dust_cd = 0.0
	mount_distance_traveled_m = 0.0
	_mount_contract_accum_m = 0.0
	mount_hoof_kick_cd = 0.0
	is_storm_runner_active = false
	_storm_runner_sfx_cd = 0.0
	_storm_runner_vfx_cd = 0.0
	mount_hoof_kicks_landed = 0
	mount_vault_empowered_timer = 0.0
	_refresh_primed_element_visual()
	_was_gliding_prev = false
	glider_dive_speed_bonus = 0.0
	max_hp = maxf(WARRIOR_BASE_MAX_HP, float(cdef["max_hp"])) if class_id == "warrior" else float(cdef["max_hp"])
	max_armor = float(cdef["max_armor"])
	hp = max_hp
	armor = minf(max_armor, max_armor * 0.5 + GameConfig.get_realm_modifier_float("start_armor_bonus", 0.0)) # Drop in with half armor (+ modifier bonus if any)


func get_headshot_mult() -> float:
	return minf(HEADSHOT_MULT_CAP, (1.50 if get_weapon_class() == "assassin" else 1.35) + GameConfig.get_realm_modifier_float("headshot_mult_bonus", 0.0))


func get_base_fire_cooldown() -> float:
	if get_weapon_class() == "hunter":
		return HUNTER_BASE_FIRE_COOLDOWN
	return float(get_weapon_def()["fire_cooldown"])


func get_class_mastery_bonus_desc() -> String:
	match class_id:
		"warrior":
			return GameConfig.tr_keyed(
				"Bloodforge Guard: Power Shot restores +110 Armor & 1.2s KB Immune",
				"Bloodforge Guard: Power Shot ฟื้นเกราะ +110 & กันกระเด็น 1.2 วิ (KB Immune)"
			)
		"mage":
			return GameConfig.tr_keyed(
				"Arcane Echo: Power Shot shaves Q/Shift CD -1.2s & +8% Overcharge",
				"Arcane Echo: Power Shot ลดคูลดาวน์ Q/Shift -1.2 วิ & +8% Overcharge"
			)
		"hunter":
			return GameConfig.tr_keyed(
				"Windseeker Pierce: Power Shot arrows +22% speed & +15% long/headshot DMG",
				"Windseeker Pierce: Power Shot ลูกธนูเร็ว +22% & ยิงไกล >=24m หรือหัวแรง +15%"
			)
		"assassin":
			return GameConfig.tr_keyed(
				"Shadow Execution: Power Shot marks Starlight & +18% execute vs <45% HP",
				"Shadow Execution: Power Shot ประทับ Starlight & ซ้ำศัตรู <45% HP แรงขึ้น +18%"
			)
	return GameConfig.tr_keyed(
		"Power Shot Mastery: Class bonus on empowered Power Shot",
		"Power Shot Mastery: เสริมพลังเฉพาะคลาสเมื่อยิง Power Shot"
	)


func get_power_charge_max() -> int:
	return int(POWER_CHARGE_MAX_BY_CLASS.get(class_id, POWER_CHARGE_MAX))


static func apply_outgoing_damage_cap(raw_dmg: float, base_dmg: float, is_headshot: bool = false) -> float:
	if base_dmg <= 0.0:
		return raw_dmg
	var cap_mult: float = OUTGOING_MULT_CAP_PRE_HS
	if is_headshot:
		var hs_bonus: float = clampf(GameConfig.get_realm_modifier_float("headshot_mult_bonus", 0.0), 0.0, 0.50)
		cap_mult = OUTGOING_MULT_CAP_WITH_HS + hs_bonus
	return minf(raw_dmg, base_dmg * cap_mult)


func has_empowered_strike() -> bool:
	if life_state != LifeState.HUMAN:
		return false
	return (
		empowered_strike_timer > 0.0
		or sky_ambush_timer > 0.0
		or mount_vault_empowered_timer > 0.0
		or empowered_counter_timer > 0.0
	)


func grant_empowered_strike(elem: String = "gale", src: String = "", duration: float = EMPOWERED_STRIKE_DURATION) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var was_active: bool = (empowered_strike_timer > 0.0)
	empowered_strike_timer = maxf(empowered_strike_timer, duration)
	if not elem.is_empty():
		empowered_strike_element = elem
	elif empowered_strike_element.is_empty():
		empowered_strike_element = "gale"
	if not src.is_empty():
		empowered_strike_source = src
	if not was_active and is_local_player:
		AudioManager.play_sfx("empowered_strike_ready", -4.5)
	emit_signal("stats_changed", self)


func clear_empowered_strike() -> void:
	empowered_strike_timer = 0.0
	empowered_strike_element = ""
	empowered_strike_source = ""
	sky_ambush_timer = 0.0
	mount_vault_empowered_timer = 0.0
	empowered_counter_timer = 0.0
	forge_ember_rush_pyro_ready = false


func consume_empowered_strike(hit_pos: Vector3) -> Dictionary:
	if not has_empowered_strike():
		return {"consumed": false, "mult": 1.0, "element": ""}
	var elem: String = empowered_strike_element
	if elem.is_empty():
		if ambush_primed or empowered_strike_source == "phantom_ambush":
			elem = "starlight"
		elif forge_ember_rush_pyro_ready or empowered_strike_source == "ember_rush":
			elem = "ember"
		else:
			elem = "gale"
	var was_sky: bool = (sky_ambush_timer > 0.0 or empowered_strike_source == "sky_ambush")
	clear_empowered_strike()
	if was_sky:
		_last_sky_ambush_hit_msec = Time.get_ticks_msec()
		_sync_r64_sky_to_clients()
	AudioManager.play_sfx_3d("empowered_strike_impact", hit_pos, -2.5)
	if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
		var col := Color(1.0, 0.56, 0.22) if elem == "ember" else (Color(0.84, 0.56, 1.0) if elem == "starlight" else Color(0.44, 0.96, 1.0))
		world_ref.call("spawn_vfx_burst", hit_pos, col, 1.35)
	emit_signal("stats_changed", self)
	return {"consumed": true, "mult": EMPOWERED_STRIKE_DMG_MULT, "element": elem}


func is_low_profile() -> bool:
	return life_state == LifeState.HUMAN and (is_crouching or tactical_slide_timer > 0.0)


func get_active_capsule_height() -> float:
	match life_state:
		LifeState.CHICKEN:
			return 1.05
		LifeState.MOUNTED:
			return 2.25
		_:
			return CROUCH_CAPSULE_HEIGHT if is_low_profile() else STAND_CAPSULE_HEIGHT


func _update_human_capsule_profile() -> void:
	if _capsule == null or _col_shape == null or life_state != LifeState.HUMAN:
		return
	var target_h: float = CROUCH_CAPSULE_HEIGHT if is_low_profile() else STAND_CAPSULE_HEIGHT
	if not is_equal_approx(_capsule.height, target_h):
		_capsule.radius = 0.46
		_capsule.height = target_h
		_col_shape.position.y = target_h * 0.5


func _apply_crouching_local(active: bool) -> void:
	if is_crouching == active:
		_update_human_capsule_profile()
		return
	is_crouching = active
	_update_human_capsule_profile()
	AudioManager.play_sfx_3d("crouch_cloth_rustle", global_position + Vector3(0.0, 0.7, 0.0), -4.5)
	emit_signal("stats_changed", self)


func set_crouching(active: bool) -> bool:
	if active and (life_state != LifeState.HUMAN or is_gliding or is_ziplining or is_fishing or _soar_timer > 0.0):
		return false
	var changed: bool = (is_crouching != active)
	_apply_crouching_local(active)
	if changed and NetworkManager.is_networked and multiplayer.multiplayer_peer != null:
		if multiplayer.is_server():
			_rpc_sync_crouching.rpc(active)
		else:
			_rpc_request_set_crouching.rpc_id(1, active)
	return true


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_set_crouching(active: bool) -> void:
	if not multiplayer.is_server() or not _is_valid_rpc_sender():
		return
	set_crouching(active)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_crouching(active: bool) -> void:
	_apply_crouching_local(active)


func try_toggle_crouch() -> bool:
	return set_crouching(not is_crouching)


func get_fire_spread_deg() -> float:
	var hip_deg: float = 1.25
	match class_id:
		"assassin":
			hip_deg = 1.65
		"mage":
			hip_deg = 1.45
		"hunter":
			hip_deg = 1.20
		"warrior":
			hip_deg = 0.95
	var sp: float = hip_deg * 0.20 if is_ads else hip_deg
	if is_on_high_ground():
		sp *= 0.78
	if is_crouching and life_state == LifeState.HUMAN:
		sp *= 0.82
	return sp


func _get_rarity_mult(tier_idx: int) -> float:
	var idx := clampi(tier_idx, 0, 3)
	if "RARITY_MULTS" in GameConfig:
		var rm: Variant = GameConfig.get("RARITY_MULTS")
		if rm is Array and idx < rm.size():
			return float(rm[idx])
	if idx < GameConfig.RARITY_TIERS.size():
		return float(GameConfig.RARITY_TIERS[idx].get("mult", 1.0))
	return 1.0


func trigger_hitstop(_duration: float = 0.04) -> void:
	pass


func apply_arcane_cooldown_shave(requested_shave: float = 0.45) -> float:
	if class_id != "mage" or requested_shave <= 0.0:
		return 0.0
	var allowed: float = minf(requested_shave, maxf(0.0, _arcane_shave_budget))
	if allowed <= 0.0001:
		return 0.0
	_arcane_shave_budget = maxf(0.0, _arcane_shave_budget - allowed)
	var prev_move_cd: float = move_ab_cd
	move_ab_cd = maxf(0.0, move_ab_cd - allowed)
	record_move_cd_shave(prev_move_cd - move_ab_cd)
	combat_ab_cd = maxf(0.0, combat_ab_cd - allowed)
	tactical_f_cd = maxf(0.0, tactical_f_cd - allowed)
	return allowed


func shave_ability_cooldowns(shave_sec: float) -> void:
	if shave_sec <= 0.0:
		return
	var prev_move_cd: float = move_ab_cd
	var is_comp: bool = (GameConfig == null or GameConfig.match_pace != "explore")
	var allowed_move: float = minf(shave_sec, maxf(0.0, _move_shave_budget)) if is_comp else shave_sec
	if is_comp:
		var capped_delta: float = maxf(0.0, shave_sec - allowed_move)
		if capped_delta > 0.0001 and prev_move_cd > allowed_move:
			telemetry_move_cd_shave_capped_sec += minf(capped_delta, prev_move_cd - allowed_move)
		_move_shave_budget = maxf(0.0, _move_shave_budget - allowed_move)
	move_ab_cd = maxf(0.0, move_ab_cd - allowed_move)
	record_move_cd_shave(prev_move_cd - move_ab_cd)
	combat_ab_cd = maxf(0.0, combat_ab_cd - shave_sec)
	tactical_f_cd = maxf(0.0, tactical_f_cd - shave_sec)
	emit_signal("stats_changed", self)


func reset_move_shave_budget() -> void:
	_move_shave_budget = MOVE_CD_SHAVE_WINDOW_CAP
	_tempo_stride_shave_icd = 0.0


func apply_tempo_stride_hit_shave() -> float:
	if not has_perk("tempo_stride") or move_ab_cd <= 0.0 or _tempo_stride_shave_icd > 0.0:
		return 0.0
	var prev_ts_cd: float = move_ab_cd
	var req_ts_shave: float = maxf(0.35, prev_ts_cd * TEMPO_STRIDE_MOVE_CD_SHAVE_FRAC)
	var allow_ts: float = minf(req_ts_shave, maxf(0.0, _move_shave_budget))
	if req_ts_shave - allow_ts > 0.0001 and prev_ts_cd > allow_ts:
		telemetry_move_cd_shave_capped_sec += minf(req_ts_shave - allow_ts, prev_ts_cd - allow_ts)
	_move_shave_budget = maxf(0.0, _move_shave_budget - allow_ts)
	_tempo_stride_shave_icd = TEMPO_STRIDE_SHAVE_ICD
	move_ab_cd = maxf(0.0, prev_ts_cd - allow_ts)
	var actual: float = prev_ts_cd - move_ab_cd
	record_move_cd_shave(actual)
	return actual


func record_move_cd_shave(shaved_sec: float) -> void:
	if shaved_sec > 0.0001:
		telemetry_move_cd_shave_sec += shaved_sec
		telemetry_move_cd_shave_count += 1


func get_move_cd_telemetry() -> Dictionary:
	var uptime: float = (telemetry_move_cd_busy_sec / telemetry_combat_sec) if telemetry_combat_sec > 0.05 else 0.0
	return {
		"class_id": class_id,
		"combat_sec": snappedf(telemetry_combat_sec, 0.01),
		"move_cd_busy_sec": snappedf(telemetry_move_cd_busy_sec, 0.01),
		"move_cd_uptime_ratio": snappedf(clampf(uptime, 0.0, 1.0), 0.001),
		"move_cd_shave_sec": snappedf(telemetry_move_cd_shave_sec, 0.01),
		"move_cd_shave_capped_sec": snappedf(telemetry_move_cd_shave_capped_sec, 0.01),
		"move_cd_shave_count": telemetry_move_cd_shave_count,
		"move_ab_casts": telemetry_move_ab_casts
	}


func is_campfire_warmth_active() -> bool:
	if world_ref == null or not ("sanctuary_service" in world_ref):
		return false
	var svc: Variant = world_ref.get("sanctuary_service")
	if svc == null or not svc.has_method("is_warmth_active"):
		return false
	return bool(svc.call("is_warmth_active", entity_id, Time.get_ticks_msec() * 0.001))


func is_in_smoke_veil() -> bool:
	return life_state != LifeState.ELIMINATED and smoke_veil_timer > 0.0 and global_position.distance_to(smoke_veil_center) <= 6.8


func get_damage_taken_mult(bypass_armor: bool = false, extra_dr_mult: float = 1.0) -> float:
	if life_state == LifeState.CHICKEN or bypass_armor:
		return 1.0
	var total_mult: float = maxf(0.01, extra_dr_mult)
	if shield_ward_timer > 0.0:
		total_mult *= 0.70
	if frost_aegis_timer > 0.0:
		total_mult *= 0.85
	if overcharge_buff_timer > 0.0 and class_id == "warrior":
		total_mult *= 0.90
	if shield_bash_timer > 0.0:
		total_mult *= 0.65
	if tactical_slide_timer > 0.0 and life_state == LifeState.HUMAN:
		total_mult *= TACTICAL_SLIDE_DR_MULT
	return maxf(total_mult, MIN_DAMAGE_TAKEN_MULT)


func is_upper_body_blending() -> bool:
	return _is_upper_body_blending


func get_upper_body_blend_weight() -> float:
	return _upper_body_blend_weight


func get_team_id() -> int:
	return team_id


func is_alive() -> bool:
	return life_state != LifeState.ELIMINATED


static func has_high_ground_advantage(attacker_y: float, target_y: float) -> bool:
	return (attacker_y - target_y) >= (HIGH_GROUND_MIN_DELTA - 0.0001)


func is_on_high_ground(target_node: Node3D = null) -> bool:
	if not is_alive() or life_state != LifeState.HUMAN:
		return false
	if not is_on_floor() or is_ziplining or is_gliding:
		return false
	if is_instance_valid(target_node):
		return has_high_ground_advantage(global_position.y, target_node.global_position.y)
	# Round 75: Target-aware elevation check:
	#   1) Active close-quarters enemy (<=16m, e.g. same-building 2F vs 2F) on same/higher floor suppresses fake High Ground!
	#   2) Any enemy within 65m strictly >=3.2m below grants High Ground (e.g. Alpine ridge over valley)!
	#   3) Otherwise fall back to architectural clearance >=3.0m above terrain (e.g. 2F Balcony Overwatch).
	if world_ref != null and "combatants" in world_ref:
		var has_lower_enemy := false
		var nearest_close_d2: float = 16.0 * 16.0
		var nearest_close_enemy: Combatant = null
		for c_raw in world_ref.combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var oc := c_raw as Combatant
			if oc == self or oc.team_id == team_id or not oc.is_alive():
				continue
			var d2: float = global_position.distance_squared_to(oc.global_position)
			if d2 <= 65.0 * 65.0 and has_high_ground_advantage(global_position.y, oc.global_position.y):
				has_lower_enemy = true
			if d2 < nearest_close_d2:
				nearest_close_d2 = d2
				nearest_close_enemy = oc
		if nearest_close_enemy != null and not has_high_ground_advantage(global_position.y, nearest_close_enemy.global_position.y):
			return false
		if has_lower_enemy:
			return true
	var ground_y: float = maxf(TerrainMath.get_height(global_position.x, global_position.z), GameConfig.WATER_LEVEL)
	return (global_position.y - ground_y) >= (HIGH_GROUND_TERRAIN_CLEARANCE - 0.0001)


func _compute_sill_safe_muzzle_origin(aim_dir: Vector3, forward_step: float = 0.56) -> Vector3:
	var low_p: bool = is_low_profile()
	var eye_origin: Vector3 = global_position + Vector3(0.0, 1.09 if low_p else 1.42, 0.0)
	var step_dir: Vector3 = Vector3(aim_dir.x, clampf(aim_dir.y, -0.04, 0.65), aim_dir.z)
	if step_dir.length_squared() < 0.0001:
		step_dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	step_dir = step_dir.normalized()
	var cand_origin: Vector3 = eye_origin + step_dir * forward_step
	cand_origin.y = maxf(cand_origin.y, global_position.y + (1.09 if low_p else 1.40))
	if is_inside_tree() and get_world_3d() != null:
		var space: PhysicsDirectSpaceState3D = get_world_3d().direct_space_state
		if space != null:
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(eye_origin, cand_origin, 1)
			q.collide_with_areas = false
			q.collide_with_bodies = true
			q.exclude = [get_rid()]
			var hit: Dictionary = space.intersect_ray(q)
			if not hit.is_empty():
				var hp: Vector3 = hit["position"] as Vector3
				var dist_hit: float = eye_origin.distance_to(hp)
				if dist_hit > 0.14:
					cand_origin = eye_origin + (hp - eye_origin).normalized() * maxf(0.10, dist_hit - 0.08)
				else:
					cand_origin = eye_origin
	return cand_origin


func get_class_def() -> Dictionary:
	return GameConfig.CLASSES.get(class_id, GameConfig.CLASSES["warrior"])


func get_weapon_class() -> String:
	return weapon_class if GameConfig.CLASSES.has(weapon_class) else class_id


func get_weapon_def() -> Dictionary:
	return GameConfig.CLASSES.get(get_weapon_class(), GameConfig.CLASSES["warrior"])


## Body-shot damage per second of a weapon without buffs. [param melee]: within cleave reach (only the axe differs).
static func weapon_dps(wc: String, rarity: int, starforged: bool, melee: bool) -> float:
	var d: Dictionary = GameConfig.CLASSES.get(wc, GameConfig.CLASSES["warrior"])
	var dps: float = float(d["damage"]) * float(GameConfig.RARITY_TIERS[clampi(rarity, 0, 3)]["mult"]) / float(d["fire_cooldown"])
	if starforged and rarity >= 3:
		dps *= STARFORGED_DMG_MULT / STARFORGED_FIRE_CD_MULT
	return dps * (WARRIOR_MELEE_CLEAVE_MULT if melee and wc == "warrior" else 1.0)


func get_weapon_power() -> int:
	return weapon_rarity + (1 if starforged_weapon and weapon_rarity >= 3 else 0)


## `amount` for a pickup made from the held weapon: Starforged belongs to the weapon, so it drops with it.
func get_weapon_drop_amount() -> int:
	return LootPickup.STARFORGED_AMOUNT if starforged_weapon and weapon_rarity >= 3 else 0


## Takes a ground weapon in hand: type, rarity and Starforged all come from the pickup.
func equip_weapon_pickup_authority(p: LootPickup) -> void:
	var prev_sf := starforged_weapon
	weapon_rarity = p.rarity
	starforged_weapon = p.is_starforged_weapon()
	set_weapon_class(p.class_id)
	if prev_sf != starforged_weapon:
		_refresh_starforged_weapon_aura()
		_sync_r60_buffs_to_clients()


## Swaps the held weapon type (authority + clients via inventory sync) and refits the hand model.
func set_weapon_class(new_wc: String) -> void:
	var clean := "" if new_wc == class_id else new_wc
	if clean == weapon_class:
		return
	weapon_class = clean
	_refit_weapon_model()


func get_move_speed() -> float:
	var base := float(get_class_def()["move_speed"])
	var perk_spd := 1.15 if has_perk("swift_wind") else 1.0
	var sc_m_spd := get_scroll_ascension_mult()
	var scroll_spd := (1.0 + 0.14 * sc_m_spd) if active_scroll_id == "gale_scroll" else 1.0
	if stag_vitality_blessing:
		scroll_spd *= 1.06
	var weather_spd := 1.0
	if world_ref != null and world_ref.has_method("get_weather_speed_mult"):
		weather_spd = float(world_ref.call("get_weather_speed_mult"))
	var pot_slow := 0.68 if potion_channel_left > 0.0 else 1.0
	match life_state:
		LifeState.MOUNTED:
			var base_mount_spd: float = base * 2.12
			var pace_mult := 0.30 if _wants_mount_walk() else 1.0
			var frost_ward_mount := 1.15 if (island_blessing_id == "frost_ward" and island_blessing_timer > 0.0) else 1.0
			var wind_gate_bonus := (2.48 / 2.12) if gale_haste_timer > 0.0 else 1.0
			var spur_mult := MOUNT_SPUR_SPEED_MULT if mount_spur_timer > 0.0 else 1.0
			var road_mult := MOUNT_ROAD_SPEED_MULT if is_mount_on_road else 1.0
			var storm_runner_m := STORM_RUNNER_SPEED_MULT if is_storm_runner_active else 1.0
			# Hard cap mounted speed buffs <= 1.55x relative to base mount speed!
			var mount_mult := minf(wind_gate_bonus * perk_spd * scroll_spd * weather_spd * frost_ward_mount * spur_mult * road_mult * storm_runner_m, 1.55)
			if feather_dazzle_timer > 0.0:
				mount_mult *= CHICKEN_EGG_SLOW_MULT
			if custom_slow_timer > 0.0:
				mount_mult *= custom_slow_mult
			return base_mount_spd * mount_mult * pace_mult * pot_slow
		LifeState.CHICKEN:
			var swim_mult := 1.32 if is_chicken_swimming else 1.0
			var clutch_mult := CHICKEN_CLUTCH_SPEED_MULT if is_chicken_clutch else 1.0
			var dazzle_c := CHICKEN_EGG_SLOW_MULT if feather_dazzle_timer > 0.0 else 1.0
			var slow_c := custom_slow_mult if custom_slow_timer > 0.0 else 1.0
			var dodge_c := PERFECT_DODGE_SPEED_MULT if _perfect_dodge_speed_timer > 0.0 else 1.0
			var pos_c := minf((1.52 if gale_haste_timer > 0.0 else 1.32) * perk_spd * scroll_spd * weather_spd * swim_mult * clutch_mult * dodge_c, 1.75)
			return base * pos_c * dazzle_c * slow_c
		_:
			var mult := perk_spd * scroll_spd * weather_spd
			# Hunter Passive (Wild Trail): +12% movement speed off-road in meadows
			if class_id == "hunter" and TerrainMath.get_road_weight(global_position.x, global_position.z) < 0.25:
				mult *= 1.12
			if _speed_boost_timer > 0.0:
				mult *= HUNTER_DODGE_SPEED_MULT if class_id == "hunter" else 1.22
			if _perfect_dodge_speed_timer > 0.0:
				mult *= PERFECT_DODGE_SPEED_MULT
			if fishing_speed_surge_timer > 0.0:
				mult *= 1.22
			if gale_rune_surge_timer > 0.0:
				mult *= 1.20
			if camp_feast_timer > 0.0:
				mult *= CAMP_FEAST_SPEED_MULT
			elif is_campfire_warmth_active() and life_state == LifeState.HUMAN:
				mult *= CampfireAndWaystoneService.CAMPFIRE_WARMTH_SPEED_MULT
			if duo_resonance_timer > 0.0 and life_state == LifeState.HUMAN:
				mult *= DUO_RESONANCE_SPEED_MULT
			if festival_vigor_timer > 0.0 and life_state == LifeState.HUMAN:
				mult *= FESTIVAL_VIGOR_SPEED_MULT
			if forge_ember_rush_timer > 0.0 and life_state == LifeState.HUMAN:
				mult *= FORGE_EMBER_RUSH_SPEED_MULT
			if is_storm_runner_active and life_state == LifeState.HUMAN:
				mult *= STORM_RUNNER_SPEED_MULT
			if gale_haste_timer > 0.0:
				mult *= 1.35
			if is_mythic_ascended:
				mult *= 1.12
			if overcharge_buff_timer > 0.0 and (class_id == "warrior" or class_id == "assassin"):
				mult *= 1.22
			if island_blessing_timer > 0.0:
				if island_blessing_id == "meadow_renewal" and _out_of_combat_timer >= 3.0:
					mult *= 1.12
				elif island_blessing_id == "autumn_gale":
					mult *= 1.14
			if is_in_smoke_veil():
				mult *= 1.18
			# Hard cap total on-foot speed multiplier <= 1.55 (no speed stacking bloat)
			mult = minf(mult, 1.55)
			if is_ads:
				mult *= 0.82
			if is_crouching and life_state == LifeState.HUMAN and tactical_slide_timer <= 0.0:
				mult *= CROUCH_SPEED_MULT
			if frost_slow_timer > 0.0:
				mult *= 0.55
			if frost_barrel_slow_timer > 0.0:
				mult *= 0.70
			if custom_slow_timer > 0.0:
				mult *= custom_slow_mult
			if feather_dazzle_timer > 0.0:
				mult *= CHICKEN_EGG_SLOW_MULT
			mult *= pot_slow
			mult = maxf(mult, 0.42)
			var walk_mult := 0.36 if _wants_mount_walk() else 1.0
			return base * mult * walk_mult


func _clear_legacy_shrine_timers() -> void:
	blessing_timer = 0.0
	gale_haste_timer = 0.0
	pollen_aura_timer = 0.0
	clockwork_scout_timer = 0.0
	lunar_gravity_timer = 0.0
	moonbeam_revive_timer = 0.0
	marsh_mist_timer = 0.0
	paper_plane_sight_timer = 0.0
	frost_aegis_timer = 0.0
	mirage_haste_timer = 0.0


func apply_island_blessing(blessing_id: String, duration: float = 20.0) -> void:
	# 1-slot non-stacking Utility Blessing (meadow_renewal / frost_ward / autumn_gale / oasis_sunburst / caldera_ember)
	# Replaces any prior blessing cleanly with zero combat DR / fire-rate / DMG stacking.
	_clear_legacy_shrine_timers()
	if life_state == LifeState.ELIMINATED or blessing_id.is_empty() or duration <= 0.0:
		island_blessing_id = ""
		island_blessing_timer = 0.0
	else:
		island_blessing_id = blessing_id
		island_blessing_timer = duration
		if island_blessing_id == "frost_ward":
			if is_local_player:
				AudioManager.play_sfx("frost_aegis_activate", -3.5)
			else:
				AudioManager.play_sfx_3d("frost_aegis_activate", global_position, -4.0)
		elif island_blessing_id == "oasis_sunburst":
			clockwork_scout_timer = maxf(clockwork_scout_timer, 0.2)
			if is_local_player:
				AudioManager.play_sfx("mirage_sunburst_activate", -3.5)
			else:
				AudioManager.play_sfx_3d("mirage_sunburst_activate", global_position, -4.0)
	sync_meta_state_to_clients()
	emit_signal("stats_changed", self)


const STORM_DMG_MULT_FLOOR: float = 0.50


func get_storm_damage_mult() -> float:
	var m := 1.0
	if island_blessing_id == "frost_ward" and island_blessing_timer > 0.0:
		m *= 0.65
	if storm_ward_timer > 0.0:
		m *= STORM_WARD_STORM_MULT
	return maxf(STORM_DMG_MULT_FLOOR, m)


func has_oasis_radar() -> bool:
	return island_blessing_id == "oasis_sunburst" and island_blessing_timer > 0.0


func get_forge_speed_mult() -> float:
	if island_blessing_id == "caldera_ember" and island_blessing_timer > 0.0:
		return 0.75
	return 1.0


func set_weather_glider_mult(mult: float) -> void:
	var clamped := clampf(mult, 0.8, 1.4)
	if not is_equal_approx(weather_glider_mult, clamped):
		weather_glider_mult = clamped
		emit_signal("stats_changed", self)
	else:
		weather_glider_mult = clamped


func get_effective_glider_speed() -> float:
	var caldera_mult := 1.22 if (island_blessing_id == "caldera_ember" and island_blessing_timer > 0.0) else 1.0
	var harm_glider_mult := (1.0 + 0.12 * get_scroll_ascension_mult()) if get_active_build_harmony() == "meadow_tempest" else 1.0
	var dive_mult := 1.0 + clampf(glider_dive_speed_bonus, -0.14, 0.35)
	var mod_glider_mult: float = GameConfig.get_realm_modifier_float("glider_speed_mult", 1.0)
	return GLIDER_AIR_SPEED * caldera_mult * harm_glider_mult * clampf(weather_glider_mult, 0.8, 1.4) * dive_mult * mod_glider_mult


func get_effective_chicken_revive_time() -> float:
	var t: float = (CHICKEN_REVIVE_TIME * 0.60) if rune_id == "phoenix_feather" else CHICKEN_REVIVE_TIME
	if has_perk("phoenix_heart"):
		t *= 0.70
	t *= GameConfig.get_realm_modifier_float("chicken_revive_mult", 1.0)
	return maxf(CHICKEN_MIN_REVIVE_TIME, t)


func cancel_active_channels() -> void:
	var changed := (potion_channel_left > 0.0 or mount_channel_left > 0.0 or shrine_channel_left > 0.0 or is_fishing)
	potion_channel_left = 0.0
	potion_channel_kind = ""
	mount_channel_left = 0.0
	shrine_channel_left = 0.0
	shrine_channel_label = ""
	if is_fishing:
		cancel_fishing(true)
	if changed:
		emit_signal("stats_changed", self)


func get_active_channel_info() -> Dictionary:
	if potion_channel_left > 0.0 and potion_channel_total > 0.001:
		var is_hp_pot := (potion_channel_kind == "hp")
		var prog := clampf(1.0 - (potion_channel_left / potion_channel_total), 0.0, 1.0)
		return {
			"active": true,
			"kind": "potion",
			"label": GameConfig.tr_keyed("🧪 Drinking Health Potion...", "🧪 กำลังดื่มยาฟื้นเลือด...") if is_hp_pot else GameConfig.tr_keyed("🛡️ Drinking Armor Potion...", "🛡️ กำลังดื่มยาเกราะ..."),
			"progress": prog,
			"time_left": potion_channel_left,
			"color": Color(0.24, 0.96, 0.46) if is_hp_pot else Color(0.24, 0.86, 1.0)
		}
	if mount_channel_left > 0.0 and mount_channel_total > 0.001:
		var mprog := clampf(1.0 - (mount_channel_left / mount_channel_total), 0.0, 1.0)
		return {
			"active": true,
			"kind": "mount",
			"label": GameConfig.tr_keyed("🐴 Summoning Mount...", "🐴 กำลังเรียกม้าศึก..."),
			"progress": mprog,
			"time_left": mount_channel_left,
			"color": Color(1.0, 0.84, 0.36)
		}
	if shrine_channel_left > 0.0 and shrine_channel_total > 0.001:
		var sprog := clampf(1.0 - (shrine_channel_left / shrine_channel_total), 0.0, 1.0)
		return {
			"active": true,
			"kind": "shrine",
			"label": shrine_channel_label if not shrine_channel_label.is_empty() else GameConfig.tr_keyed("⛩️ Claiming Shrine Blessing...", "⛩️ กำลังรับพรศาลเจ้า..."),
			"progress": sprog,
			"time_left": shrine_channel_left,
			"color": Color(0.58, 0.94, 0.88)
		}
	return {"active": false, "kind": "", "label": "", "progress": 0.0, "time_left": 0.0, "color": Color.WHITE}


func _exit_tree() -> void:
	if is_local_player and AudioManager != null and AudioManager.has_method("set_chicken_loop") and AudioManager.is_chicken_loop_active:
		AudioManager.call("set_chicken_loop", false)


func _physics_process(delta: float) -> void:
	if life_state == LifeState.ELIMINATED:
		if is_local_player and AudioManager.is_chicken_loop_active:
			AudioManager.set_chicken_loop(false)
		return

	var duel_od_cd := 1.30 if (world_ref != null and "is_duel_overdrive" in world_ref and world_ref.is_duel_overdrive) else 1.0
	var cd_mult := duel_od_cd * (1.15 if is_mythic_ascended else 1.0)
	var move_weather_cd := 1.0
	if world_ref != null and world_ref.has_method("get_weather_cd_mult"):
		move_weather_cd = float(world_ref.call("get_weather_cd_mult"))
	_arcane_shave_budget = minf(ARCANE_SHAVE_CAP_PER_SEC, _arcane_shave_budget + ARCANE_SHAVE_CAP_PER_SEC * delta)
	_move_shave_budget = minf(MOVE_CD_SHAVE_WINDOW_CAP, _move_shave_budget + (MOVE_CD_SHAVE_WINDOW_CAP / MOVE_CD_SHAVE_WINDOW_SEC) * delta)
	_tempo_stride_shave_icd = maxf(0.0, _tempo_stride_shave_icd - delta)
	var arcane_flow_extra := 0.0
	if class_id == "mage" and arcane_flow_stacks > 0:
		_arcane_flow_timer = maxf(0.0, _arcane_flow_timer - delta)
		if _arcane_flow_timer <= 0.0:
			arcane_flow_stacks = 0
			emit_signal("stats_changed", self)
		elif move_ab_cd > 0.0 or combat_ab_cd > 0.0 or rune_cd > 0.0 or tactical_f_cd > 0.0:
			var desired_extra := delta * 0.06 * float(arcane_flow_stacks)
			arcane_flow_extra = minf(desired_extra, _arcane_shave_budget)
			_arcane_shave_budget = maxf(0.0, _arcane_shave_budget - arcane_flow_extra)
	var oasis_skill_cd := 1.14 if (island_blessing_id == "oasis_sunburst" and island_blessing_timer > 0.0) else 1.0
	# Round 75: Mythic Ascended +15% CD speed applies to abilities only (not fire_cd) to compress endgame DPS cliff <= +30% over Epic
	if remount_combat_cd > 0.0 or combat_ab_cd > 0.0 or fire_cd > 0.0:
		telemetry_combat_sec += delta
		if move_ab_cd > 0.0:
			telemetry_move_cd_busy_sec += delta
	fire_cd = maxf(0.0, fire_cd - delta * duel_od_cd)
	move_ab_cd = maxf(0.0, move_ab_cd - delta * cd_mult * oasis_skill_cd * move_weather_cd - arcane_flow_extra)
	combat_ab_cd = maxf(0.0, combat_ab_cd - delta * cd_mult * oasis_skill_cd - arcane_flow_extra)
	rune_cd = maxf(0.0, rune_cd - delta * cd_mult * oasis_skill_cd - arcane_flow_extra)
	tactical_f_cd = maxf(0.0, tactical_f_cd - delta * cd_mult * oasis_skill_cd - arcane_flow_extra)
	potion_use_cd = maxf(0.0, potion_use_cd - delta)
	remount_combat_cd = maxf(0.0, remount_combat_cd - delta)
	_bloodforge_kb_icd = maxf(0.0, _bloodforge_kb_icd - delta)
	if empowered_strike_timer > 0.0:
		empowered_strike_timer = maxf(0.0, empowered_strike_timer - delta)
		if empowered_strike_timer <= 0.0:
			empowered_strike_element = ""
			empowered_strike_source = ""
			emit_signal("stats_changed", self)
	if mount_absorb_timer > 0.0:
		mount_absorb_timer = maxf(0.0, mount_absorb_timer - delta)
		if mount_absorb_timer <= 0.0 or life_state != LifeState.MOUNTED:
			mount_absorb_timer = 0.0
			mount_absorb_pool = 0.0
	elif life_state != LifeState.MOUNTED:
		mount_absorb_pool = 0.0
	chicken_iframe_timer = maxf(0.0, chicken_iframe_timer - delta)
	chicken_dash_cd = maxf(0.0, chicken_dash_cd - delta)
	chicken_peck_cd = maxf(0.0, chicken_peck_cd - delta)
	chicken_egg_cd = maxf(0.0, chicken_egg_cd - delta)
	feather_dazzle_timer = maxf(0.0, feather_dazzle_timer - delta)
	mount_spur_cd = maxf(0.0, mount_spur_cd - delta)
	mount_vault_cd = maxf(0.0, mount_vault_cd - delta)
	mount_hoof_kick_cd = maxf(0.0, mount_hoof_kick_cd - delta)
	_mount_road_chime_cd = maxf(0.0, _mount_road_chime_cd - delta)
	if mount_vault_empowered_timer > 0.0:
		mount_vault_empowered_timer = maxf(0.0, mount_vault_empowered_timer - delta)
		if mount_vault_empowered_timer <= 0.0:
			emit_signal("stats_changed", self)
	tactical_slide_cd = maxf(0.0, tactical_slide_cd - delta)
	if forge_ember_rush_timer > 0.0:
		forge_ember_rush_timer = maxf(0.0, forge_ember_rush_timer - delta)
		if forge_ember_rush_timer <= 0.0:
			forge_ember_rush_pyro_ready = false
			emit_signal("stats_changed", self)
	if life_state != LifeState.HUMAN:
		tactical_slide_timer = 0.0
		is_sliding_downhill = false
	update_storm_runner_momentum(delta)
	var _prev_mount_on_road: bool = is_mount_on_road
	if life_state == LifeState.MOUNTED:
		is_mount_on_road = TerrainMath.get_road_weight(global_position.x, global_position.z) >= MOUNT_ROAD_WEIGHT_THRESHOLD
		if mount_spur_timer > 0.0:
			mount_spur_timer = maxf(0.0, mount_spur_timer - delta)
			_mount_spur_vfx_cd -= delta
			if _mount_spur_vfx_cd <= 0.0:
				_mount_spur_vfx_cd = 0.14
				_spawn_mount_spur_sparks_local(global_position, 4)
		else:
			_mount_spur_vfx_cd = 0.0
	else:
		mount_spur_timer = 0.0
		_mount_spur_vfx_cd = 0.0
		is_mount_on_road = false
		_mount_road_dust_cd = 0.0
	if life_state == LifeState.CHICKEN:
		_chicken_dash_timer = maxf(0.0, _chicken_dash_timer - delta)
		if is_local_player and not AudioManager.is_chicken_loop_active:
			AudioManager.set_chicken_loop(true)
	else:
		_chicken_dash_timer = 0.0
		if is_local_player and AudioManager.is_chicken_loop_active:
			AudioManager.set_chicken_loop(false)
	shield_ward_timer = maxf(0.0, shield_ward_timer - delta)
	field_anvil_cooldown = maxf(0.0, field_anvil_cooldown - delta)
	if storm_ward_timer > 0.0:
		storm_ward_timer = maxf(0.0, storm_ward_timer - delta)
		if storm_ward_timer <= 0.0:
			overshield_hp = 0.0
			emit_signal("stats_changed", self)
	if is_instance_valid(_storm_ward_aura):
		var show_sw: bool = (storm_ward_timer > 0.0 and life_state != LifeState.ELIMINATED and life_state != LifeState.CHICKEN)
		_storm_ward_aura.visible = show_sw
		if show_sw:
			_storm_ward_aura.rotate_y(delta * 1.45)
			var sw_pulse: float = 1.0 + sin(Time.get_ticks_msec() * 0.006) * 0.035
			_storm_ward_aura.scale = Vector3(sw_pulse, 1.0, sw_pulse)
	shield_bash_timer = maxf(0.0, shield_bash_timer - delta)
	scout_flare_timer = maxf(0.0, scout_flare_timer - delta)
	smoke_veil_timer = maxf(0.0, smoke_veil_timer - delta)
	frost_slow_timer = maxf(0.0, frost_slow_timer - delta)
	frost_barrel_slow_timer = maxf(0.0, frost_barrel_slow_timer - delta)
	if custom_slow_timer > 0.0:
		custom_slow_timer = maxf(0.0, custom_slow_timer - delta)
		if custom_slow_timer <= 0.0:
			custom_slow_mult = 1.0
	if camp_feast_timer > 0.0:
		camp_feast_timer = maxf(0.0, camp_feast_timer - delta)
		if camp_feast_timer <= 0.0:
			_clear_campfire_feast_bonus()
	if _hit_flash_timer > 0.0:
		_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
		if _hit_flash_timer <= 0.0:
			_clear_victim_hit_flash()
	if is_instance_valid(_starforged_weapon_shimmer) and _starforged_weapon_shimmer.visible:
		_starforged_weapon_shimmer.rotate_y(delta * 2.4)
	if duo_resonance_timer > 0.0:
		duo_resonance_timer = maxf(0.0, duo_resonance_timer - delta)
		if duo_resonance_timer <= 0.0:
			duo_resonance_pair_type = ""
			duo_resonance_pair_label = ""
			emit_signal("stats_changed", self)
	if duo_resonance_cd > 0.0:
		duo_resonance_cd = maxf(0.0, duo_resonance_cd - delta)
	if festival_vigor_timer > 0.0:
		festival_vigor_timer = maxf(0.0, festival_vigor_timer - delta)
		if festival_vigor_timer <= 0.0:
			emit_signal("stats_changed", self)
	if sky_ambush_timer > 0.0:
		sky_ambush_timer = maxf(0.0, sky_ambush_timer - delta)
		if sky_ambush_timer <= 0.0:
			emit_signal("stats_changed", self)
	if sky_ring_combo_timer > 0.0:
		sky_ring_combo_timer = maxf(0.0, sky_ring_combo_timer - delta)
		if sky_ring_combo_timer <= 0.0 and sky_ring_combo > 0:
			sky_ring_combo = 0
			emit_signal("stats_changed", self)
	if _starforged_hit_ring_cd > 0.0:
		_starforged_hit_ring_cd = maxf(0.0, _starforged_hit_ring_cd - delta)
	if primed_element_timer > 0.0:
		primed_element_timer = maxf(0.0, primed_element_timer - delta)
		if primed_element_timer <= 0.0 and not primed_element.is_empty():
			primed_element = ""
			_refresh_primed_element_visual()
			emit_signal("stats_changed", self)
	if _elemental_reaction_cd > 0.0:
		_elemental_reaction_cd = maxf(0.0, _elemental_reaction_cd - delta)
	if empowered_counter_timer > 0.0:
		empowered_counter_timer = maxf(0.0, empowered_counter_timer - delta)
	if _perfect_dodge_cd > 0.0:
		_perfect_dodge_cd = maxf(0.0, _perfect_dodge_cd - delta)
	if _perfect_dodge_speed_timer > 0.0:
		_perfect_dodge_speed_timer = maxf(0.0, _perfect_dodge_speed_timer - delta)
	knockback_immune_timer = maxf(0.0, knockback_immune_timer - delta)
	_windseeker_shot_timer = maxf(0.0, _windseeker_shot_timer - delta)
	_shadow_exec_shot_timer = maxf(0.0, _shadow_exec_shot_timer - delta)
	var is_host_or_solo_check := (not NetworkManager.is_networked) or multiplayer.is_server()
	if is_host_or_solo_check:
		if frost_slow_timer > _last_seen_frost_slow_timer + 0.20 and not _in_elemental_reaction and life_state != LifeState.CHICKEN:
			apply_elemental_prime("frost", _last_attacker_id if _last_attacker_id > 0 else -1, ELEMENTAL_PRIME_DEFAULT_DURATION)
	_last_seen_frost_slow_timer = frost_slow_timer
	_last_seen_frost_barrel_timer = frost_barrel_slow_timer
	_last_seen_scroll_burn_timer = _scroll_burn_timer
	_speed_boost_timer = maxf(0.0, _speed_boost_timer - delta)
	fishing_speed_surge_timer = maxf(0.0, fishing_speed_surge_timer - delta)
	gale_rune_surge_timer = maxf(0.0, gale_rune_surge_timer - delta)
	gale_haste_timer = maxf(0.0, gale_haste_timer - delta)
	blessing_timer = maxf(0.0, blessing_timer - delta)
	overcharge_buff_timer = maxf(0.0, overcharge_buff_timer - delta)
	pollen_aura_timer = maxf(0.0, pollen_aura_timer - delta)
	clockwork_scout_timer = maxf(0.0, clockwork_scout_timer - delta)
	lunar_gravity_timer = maxf(0.0, lunar_gravity_timer - delta)
	moonbeam_revive_timer = maxf(0.0, moonbeam_revive_timer - delta)
	marsh_mist_timer = maxf(0.0, marsh_mist_timer - delta)
	paper_plane_sight_timer = maxf(0.0, paper_plane_sight_timer - delta)
	frost_aegis_timer = maxf(0.0, frost_aegis_timer - delta)
	mirage_haste_timer = maxf(0.0, mirage_haste_timer - delta)
	if island_blessing_timer > 0.0:
		island_blessing_timer = maxf(0.0, island_blessing_timer - delta)
		if island_blessing_id == "oasis_sunburst" and island_blessing_timer > 0.0:
			clockwork_scout_timer = maxf(clockwork_scout_timer, 0.2)
		if island_blessing_timer <= 0.0:
			island_blessing_id = ""
			emit_signal("stats_changed", self)
	if potion_channel_left > 0.0:
		if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
			potion_channel_left = 0.0
			potion_channel_kind = ""
		else:
			potion_channel_left = maxf(0.0, potion_channel_left - delta)
			if potion_channel_left <= 0.0:
				var finished_is_hp := (potion_channel_kind == "hp")
				potion_channel_kind = ""
				if _is_locally_controlled():
					if NetworkManager.is_networked and not multiplayer.is_server():
						potion_use_cd = 3.0
						_rpc_request_potion.rpc_id(1, finished_is_hp)
					else:
						_complete_potion_channel_authority(finished_is_hp)
	if mount_channel_left > 0.0:
		if life_state != LifeState.HUMAN or remount_combat_cd > 0.0:
			mount_channel_left = 0.0
		else:
			mount_channel_left = maxf(0.0, mount_channel_left - delta)
			if mount_channel_left <= 0.0 and _is_locally_controlled():
				if NetworkManager.is_networked and not multiplayer.is_server():
					_rpc_request_mount.rpc_id(1, true)
				else:
					_set_mount_authority(true)
	_snow_step_cd = maxf(0.0, _snow_step_cd - delta)
	_glider_deploy_cd = maxf(0.0, _glider_deploy_cd - delta)
	_glider_updraft_grace = maxf(0.0, _glider_updraft_grace - delta)
	zipline_cd = maxf(0.0, zipline_cd - delta)
	if is_ziplining and life_state != LifeState.HUMAN:
		exit_zipline(false)
	if is_gliding and life_state != LifeState.HUMAN:
		_apply_glider_state_local(false)
	if _was_gliding_prev and not is_gliding:
		if life_state == LifeState.HUMAN:
			trigger_sky_ambush_window()
	_was_gliding_prev = is_gliding
	_process_fishing_channel(delta)
	if is_on_floor():
		_air_time = 0.0
	else:
		_air_time += delta
	_attack_anim_timer = maxf(0.0, _attack_anim_timer - delta)
	_combat_aim_timer = maxf(0.0, _combat_aim_timer - delta)
	_weapon_recoil = maxf(0.0, _weapon_recoil - delta * 6.5)
	_upper_body_recoil_kick = maxf(0.0, _upper_body_recoil_kick - delta * 5.2)
	_upper_body_swing_phase = maxf(0.0, _upper_body_swing_phase - delta * 3.8)
	if _ultimate_pose_timer > 0.0:
		_ultimate_pose_timer = maxf(0.0, _ultimate_pose_timer - delta)
		if _ultimate_pose_timer <= 0.0:
			_ultimate_pose_class = ""
	_emote_cd = maxf(0.0, _emote_cd - delta)
	_inspect_cd = maxf(0.0, _inspect_cd - delta)
	campfire_cooldown = maxf(0.0, campfire_cooldown - delta)
	if _emote_timer > 0.0:
		_emote_timer = maxf(0.0, _emote_timer - delta)
		if life_state == LifeState.CHICKEN:
			_visual_yaw = wrapf(_visual_yaw + delta * (TAU * 1.45), -PI, PI)
		if _emote_timer <= 0.0:
			_active_emote_clip = ""

	var is_owner := _is_locally_controlled()
	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()

	if is_host:
		_process_host_timers(delta)
	elif life_state == LifeState.CHICKEN:
		is_chicken_swimming = (global_position.y <= GameConfig.WATER_LEVEL + 0.55)
		var client_rev_rate := 1.0 + (0.15 if is_chicken_swimming else 0.0)
		chicken_timer = maxf(0.0, chicken_timer - delta * client_rev_rate)
		is_chicken_clutch = (chicken_timer > 0.0 and chicken_timer <= CHICKEN_CLUTCH_THRESHOLD)
		if is_local_player and chicken_timer > 0.0 and chicken_timer <= 3.05:
			var sec_left_c := int(ceil(chicken_timer))
			if sec_left_c < _last_chicken_tick_sec and sec_left_c >= 1:
				_last_chicken_tick_sec = sec_left_c
				AudioManager.play_sfx("countdown_tick", -3.5, 0.0)
				AudioManager.play_sfx("chicken_clutch_heartbeat", -3.0, 0.0)
	else:
		is_chicken_swimming = false
		is_chicken_clutch = false

	var _pre_mount_xz := Vector2(global_position.x, global_position.z)
	var _pre_mount_hspd: float = Vector2(velocity.x, velocity.z).length()

	if is_owner:
		_process_controlled_movement(delta)
		if NetworkManager.is_networked:
			_pose_sync_accum += delta
			if _pose_sync_accum >= 0.05:
				_pose_sync_accum = 0.0
				var moving_now := Vector2(velocity.x, velocity.z).length() > 0.6
				var grounded_now := is_on_floor()
				if multiplayer.is_server():
					_rpc_sync_pose.rpc(global_position, _visual_yaw, velocity, moving_now, grounded_now)
				else:
					_rpc_sync_pose.rpc_id(1, global_position, _visual_yaw, velocity, moving_now, grounded_now)
	else:
		if _net_has_target:
			if global_position.distance_squared_to(_net_target_pos) > 144.0:
				global_position = _net_target_pos
			else:
				global_position = global_position.lerp(_net_target_pos, clampf(delta * 14.0, 0.0, 1.0))
		var net_spd := Vector2(velocity.x, velocity.z).length() if _net_moving else 0.0
		var is_air: bool = (not _net_grounded) or is_gliding
		_update_animations(_net_moving, is_air, net_spd, delta)
		var prev_net_yaw := _visual_pivot.rotation.y
		_visual_pivot.rotation.y = lerp_angle(prev_net_yaw, _visual_yaw, clampf(delta * 12.0, 0.0, 1.0))
		if is_gliding and life_state == LifeState.HUMAN:
			var net_yd := wrapf(_visual_pivot.rotation.y - prev_net_yaw, -PI, PI)
			_glider_bank_roll = lerpf(_glider_bank_roll, clampf(net_yd * 7.5, -0.38, 0.38), clampf(delta * 8.5, 0.0, 1.0))
			_visual_pivot.rotation.z = lerpf(_visual_pivot.rotation.z, _glider_bank_roll * 0.55, clampf(delta * 8.5, 0.0, 1.0))
		else:
			_visual_pivot.rotation.z = lerpf(_visual_pivot.rotation.z, 0.0, clampf(delta * 10.0, 0.0, 1.0))

	if life_state == LifeState.MOUNTED:
		var _post_mount_xz := Vector2(global_position.x, global_position.z)
		var _horiz_delta: float = _post_mount_xz.distance_to(_pre_mount_xz)
		if _horiz_delta > 0.0001 and _horiz_delta < 25.0:
			mount_distance_traveled_m += _horiz_delta
			if not is_bot and ((not NetworkManager.is_networked) or multiplayer.is_server()):
				_mount_contract_accum_m += _horiz_delta
				if _mount_contract_accum_m >= 25.0:
					var chunk_m: float = floor(_mount_contract_accum_m)
					_mount_contract_accum_m -= chunk_m
					if world_ref != null and world_ref.has_method("advance_royal_contract"):
						world_ref.call("advance_royal_contract", entity_id, "travel_mount", chunk_m)
		var now_on_road: bool = TerrainMath.get_road_weight(global_position.x, global_position.z) >= MOUNT_ROAD_WEIGHT_THRESHOLD
		is_mount_on_road = now_on_road
		var _post_mount_hspd: float = Vector2(velocity.x, velocity.z).length()
		var _mount_hspd: float = maxf(_post_mount_hspd, _pre_mount_hspd) if delta > 0.12 else _post_mount_hspd
		if (not _prev_mount_on_road) and now_on_road and _mount_hspd > 2.5 and _mount_road_chime_cd <= 0.0 and is_local_player:
			_mount_road_chime_cd = 6.0
			AudioManager.play_sfx("mount_road_gallop_chime", -5.0)
		if now_on_road and _mount_hspd > 2.5 and (is_on_floor() or global_position.y <= TerrainMath.get_height(global_position.x, global_position.z) + 0.45):
			_mount_road_dust_cd -= delta
			if _mount_road_dust_cd <= 0.0:
				_mount_road_dust_cd = 0.24
				_spawn_mount_road_dust_local(global_position)
		else:
			_mount_road_dust_cd = 0.0
	else:
		is_mount_on_road = false
		_mount_road_dust_cd = 0.0

	if is_bot and _bot_lod_far:
		if _overhead_root != null and _overhead_root.visible:
			_overhead_root.visible = false
	else:
		_update_overhead_bars()
	if life_state == LifeState.HUMAN:
		if is_gliding or is_ziplining or is_fishing or _soar_timer > 0.0:
			is_crouching = false
		_update_human_capsule_profile()
	elif is_crouching:
		is_crouching = false
	if not (is_bot and _bot_lod_far):
		if _visual_pivot != null:
			var is_sliding_now: bool = (tactical_slide_timer > 0.0 and life_state == LifeState.HUMAN)
			var is_crouching_now: bool = (is_crouching and life_state == LifeState.HUMAN and not is_sliding_now)
			var target_lean: float = -0.34 if is_sliding_now else (0.14 if is_crouching_now else 0.0)
			var target_py: float = -0.24 if is_sliding_now else (-0.26 if is_crouching_now else 0.0)
			var target_sy: float = 0.86 if is_sliding_now else (0.78 if is_crouching_now else 1.0)
			_slide_lean_rad = lerpf(_slide_lean_rad, target_lean, clampf(delta * 14.0, 0.0, 1.0))
			_visual_pivot.rotation.x = _slide_lean_rad
			_visual_pivot.position.y = lerpf(_visual_pivot.position.y, target_py, clampf(delta * 14.0, 0.0, 1.0))
			_visual_pivot.scale.y = lerpf(_visual_pivot.scale.y, target_sy, clampf(delta * 14.0, 0.0, 1.0))
		_animate_glider_visual(delta)
		_animate_back_accessory(delta)
		_update_procedural_weapon_pose()
	if shield_ward_timer > 0.0:
		if _shield_dome_mesh == null:
			_shield_dome_mesh = MeshInstance3D.new()
			_shield_dome_mesh.name = "ShieldWardDome"
			var dm := SphereMesh.new()
			dm.radius = 1.20
			dm.height = 2.40
			dm.radial_segments = 24
			dm.rings = 14
			if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
				var dshd := load("res://shaders/ghibli_rune_circle.gdshader") as Shader
				var dmat := ShaderMaterial.new()
				dmat.shader = dshd
				dmat.set_shader_parameter("mode", 1)
				dmat.set_shader_parameter("rune_color", Color(0.66, 0.94, 1.0, 0.95))
				dmat.set_shader_parameter("wash_color", Color(0.42, 0.84, 0.96, 0.44))
				dmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
				dmat.set_shader_parameter("spin_speed", 0.72)
				dmat.set_shader_parameter("emission_boost", 1.48)
				dm.material = dmat
			else:
				var dmat := StandardMaterial3D.new()
				dmat.albedo_color = Color(0.48, 0.88, 1.0, 0.16)
				dmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				dmat.cull_mode = BaseMaterial3D.CULL_DISABLED
				dmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				dm.material = dmat
			_shield_dome_mesh.mesh = dm
			_shield_dome_mesh.position = Vector3(0.0, 1.05, 0.0)
			_shield_dome_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_shield_dome_mesh)
		_shield_dome_mesh.visible = true
		_shield_dome_mesh.rotate_y(delta * 1.15)
		var pulse_s := 1.0 + 0.03 * sin(Time.get_ticks_msec() * 0.005)
		_shield_dome_mesh.scale = Vector3.ONE * pulse_s
	elif _shield_dome_mesh != null:
		_shield_dome_mesh.visible = false
	if shield_bash_timer > 0.0 and life_state == LifeState.HUMAN:
		if _shield_bash_mesh == null:
			_shield_bash_mesh = MeshInstance3D.new()
			_shield_bash_mesh.name = "ShieldBashAura"
			var bsm := SphereMesh.new()
			bsm.radius = 1.28
			bsm.height = 2.56
			bsm.radial_segments = 20
			bsm.rings = 10
			var bmat := StandardMaterial3D.new()
			bmat.albedo_color = Color(1.0, 0.84, 0.28, 0.26)
			bmat.emission_enabled = true
			bmat.emission = Color(1.0, 0.80, 0.22)
			bmat.emission_energy_multiplier = 1.65
			bmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			bmat.cull_mode = BaseMaterial3D.CULL_DISABLED
			bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
			bsm.material = bmat
			_shield_bash_mesh.mesh = bsm
			_shield_bash_mesh.material_override = bmat
			_shield_bash_mesh.position = Vector3(0.0, 1.05, 0.0)
			_shield_bash_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_shield_bash_mesh)
		_shield_bash_mesh.visible = true
		_shield_bash_mesh.rotate_y(delta * 2.6)
		var b_sc := 1.0 + 0.05 * sin(Time.get_ticks_msec() * 0.014)
		_shield_bash_mesh.scale = Vector3.ONE * b_sc
	elif _shield_bash_mesh != null:
		_shield_bash_mesh.visible = false
	if _bounty_crown_node != null and is_instance_valid(_bounty_crown_node):
		_bounty_crown_node.visible = is_kill_leader and life_state != LifeState.ELIMINATED
		if _bounty_crown_node.visible:
			var base_cy := 1.62 if life_state == LifeState.CHICKEN else (3.35 if life_state == LifeState.MOUNTED else 2.58)
			_bounty_crown_node.position.y = base_cy + sin(Time.get_ticks_msec() * 0.004) * 0.08
			_bounty_crown_node.rotate_y(delta * 1.4)
	if _ascended_ring_mesh != null and is_instance_valid(_ascended_ring_mesh):
		_ascended_ring_mesh.visible = is_mythic_ascended and life_state == LifeState.HUMAN
		if _ascended_ring_mesh.visible:
			_ascended_ring_mesh.rotate_y(delta * 2.1)
			var sc_a := 1.0 + 0.05 * sin(Time.get_ticks_msec() * 0.005)
			_ascended_ring_mesh.scale = Vector3(sc_a, 1.0, sc_a)
	if _streak_aura_node != null and is_instance_valid(_streak_aura_node):
		_streak_aura_node.visible = (kill_streak >= STREAK_CHAMPION_THRESHOLD and life_state != LifeState.ELIMINATED)
		if _streak_aura_node.visible:
			var base_sy: float = 0.72 if life_state == LifeState.CHICKEN else (2.42 if life_state == LifeState.MOUNTED else 1.88)
			_streak_aura_node.position.y = base_sy + sin(Time.get_ticks_msec() * 0.005) * 0.06
			_streak_aura_node.rotate_y(delta * 1.85)
	if _primed_aura_mesh != null and is_instance_valid(_primed_aura_mesh):
		var show_prime: bool = (not primed_element.is_empty()) and primed_element_timer > 0.0 and life_state != LifeState.ELIMINATED and life_state != LifeState.CHICKEN
		_primed_aura_mesh.visible = show_prime
		if show_prime:
			var base_py: float = 1.65 if life_state == LifeState.MOUNTED else 1.05
			_primed_aura_mesh.position.y = base_py + sin(Time.get_ticks_msec() * 0.007) * 0.06
			_primed_aura_mesh.rotate_y(delta * 2.4)
			var pulse_p: float = 1.0 + 0.06 * sin(Time.get_ticks_msec() * 0.009)
			_primed_aura_mesh.scale = Vector3(pulse_p, 1.0, pulse_p)
	_refresh_chicken_clutch_aura()
	if _chicken_clutch_aura != null and is_instance_valid(_chicken_clutch_aura) and _chicken_clutch_aura.visible:
		_chicken_clutch_aura.rotate_y(delta * 3.2)
		var pulse_c: float = 1.0 + 0.12 * sin(Time.get_ticks_msec() * 0.014)
		_chicken_clutch_aura.scale = Vector3(pulse_c, 1.0, pulse_c)


func _process(delta: float) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	if is_bot:
		_update_bot_distance_lod(delta)
		if _bot_lod_far:
			return
	_apply_upper_body_procedural_pose(delta)


func _find_propeller_child(n: Node) -> Node3D:
	if n == null:
		return null
	for ch in n.get_children():
		var nlow := ch.name.to_lower()
		if ch is Node3D and ("propeller" in nlow or "rotor" in nlow or "blade" in nlow):
			return ch as Node3D
		var nested := _find_propeller_child(ch)
		if nested != null:
			return nested
	return null


func _animate_back_accessory(delta: float = 0.016) -> void:
	var t_s := Time.get_ticks_msec() * 0.001
	var hspd := Vector2(velocity.x, velocity.z).length()
	var in_air := (not is_on_floor()) or (_soar_timer > 0.0)
	var cur_yaw := _visual_pivot.rotation.y if _visual_pivot != null else _visual_yaw
	var dt := maxf(delta, 0.008)
	var yaw_rate := clampf(wrapf(cur_yaw - _prev_back_yaw, -PI, PI) / dt, -8.0, 8.0)
	_prev_back_yaw = cur_yaw

	# Velocity-driven spring sway & jump/fall inertia for Ghibli back packs!
	var spd_norm := clampf(hspd / 9.0, 0.0, 1.35)
	var target_pitch := clampf(-spd_norm * 0.11 + clampf(-velocity.y * 0.012, -0.14, 0.14), -0.22, 0.20)
	var target_roll := clampf(-yaw_rate * 0.028, -0.18, 0.18)
	var target_bob := clampf(-velocity.y * 0.0045, -0.04, 0.045)
	var spring_k := clampf(delta * 9.5, 0.0, 1.0)
	_back_sway_pitch = lerpf(_back_sway_pitch, target_pitch, spring_k)
	_back_sway_roll = lerpf(_back_sway_roll, target_roll, spring_k)
	_back_sway_bob = lerpf(_back_sway_bob, target_bob, spring_k)

	if _back_acc_visual != null and is_instance_valid(_back_acc_visual) and _back_acc_visual.has_meta("base_transform"):
		var base_xf: Transform3D = _back_acc_visual.get_meta("base_transform")
		var acc_id: String = String(_back_acc_visual.get_meta("acc_id", ""))
		var acc_slot: String = String(_back_acc_visual.get_meta("acc_slot", "back"))
		if _glider_unfurl_t > 0.02 and _uses_cosmetic_wing_glider():
			var uf := clampf(_glider_unfurl_t, 0.0, 1.0)
			var flap_s := sin(t_s * 5.8) * 0.045 * uf
			var span_x := lerpf(1.0, 1.46, uf) + flap_s
			var span_y := lerpf(1.0, 1.16, uf)
			var span_z := lerpf(1.0, 1.24, uf)
			var g_pitch := 0.20 * uf + _back_sway_pitch * 0.35
			var g_roll := _glider_bank_roll * 0.90 * uf
			var g_basis := Basis.from_euler(Vector3(g_pitch, 0.0, g_roll)).scaled(Vector3(span_x, span_y, span_z))
			_back_acc_visual.transform = base_xf * Transform3D(g_basis, Vector3(0.0, 0.06 * uf + _back_sway_bob * 0.35, -0.05 * uf))
		elif acc_id == "arcane_halo":
			var spin_spd := 1.45 if in_air else (0.95 if hspd > 1.2 else 0.55)
			var hover := sin(t_s * 2.4) * 0.035 + _back_sway_bob * 0.5
			var halo_b := Basis.from_euler(Vector3(_back_sway_pitch * 0.55, 0.0, t_s * spin_spd))
			_back_acc_visual.transform = base_xf * Transform3D(halo_b, Vector3(0.0, hover, 0.0))
		elif acc_id == "moon_cloud_ribbon":
			var drift_y := sin(t_s * 2.1) * 0.048 + _back_sway_bob * 0.75
			var drift_x := cos(t_s * 1.45) * 0.024
			var ribbon_roll := sin(t_s * 1.85) * 0.070 + _back_sway_roll * 0.85
			var ribbon_yaw := sin(t_s * 1.25) * 0.045
			var ribbon_pitch := _back_sway_pitch * 0.75 + cos(t_s * 1.6) * 0.025
			_back_acc_visual.transform = base_xf * Transform3D(Basis.from_euler(Vector3(ribbon_pitch, ribbon_yaw, ribbon_roll)), Vector3(drift_x, drift_y, 0.0))
		elif acc_id == "seaplane_prop_pack":
			if _back_prop_node != null and is_instance_valid(_back_prop_node):
				var prop_spin := 24.0 if in_air else (16.0 + hspd * 1.8)
				_back_prop_node.rotate_z(delta * prop_spin)
			var aero_pitch := _back_sway_pitch * 1.35 + (sin(t_s * 5.2) * 0.045 if in_air else sin(t_s * 2.8) * 0.018)
			var vib_roll := _back_sway_roll * 1.1 + sin(t_s * 30.0) * (0.014 if in_air or hspd > 1.2 else 0.006)
			var lift_y := _back_sway_bob + (sin(t_s * 4.4) * 0.024 if in_air else absf(sin(t_s * 7.6)) * 0.014 * spd_norm)
			_back_acc_visual.transform = base_xf * Transform3D(Basis.from_euler(Vector3(aero_pitch, 0.0, vib_roll)), Vector3(0.0, lift_y, 0.0))
		elif acc_id == "calcifer_lantern" or acc_id == "soot_lantern_pack":
			var l_freq := 7.2 if hspd > 1.2 else 2.9
			var l_bob := absf(sin(t_s * l_freq)) * (0.024 if hspd > 1.2 else 0.012) + _back_sway_bob
			var l_pitch := _back_sway_pitch * 1.25 + cos(t_s * 2.7) * 0.042
			var l_roll := _back_sway_roll * 1.45 + sin(t_s * 3.2) * (0.075 if hspd > 1.2 else 0.045)
			_back_acc_visual.transform = base_xf * Transform3D(Basis.from_euler(Vector3(l_pitch, 0.0, l_roll)), Vector3(0.0, l_bob, 0.0))
		elif "wings" in acc_id or acc_id in ["starlight_mantle", "sky_glider_pack"]:
			var freq := 8.5 if in_air else (4.8 if hspd > 1.2 else 2.6)
			var amp := 0.14 if in_air else (0.08 if hspd > 1.2 else 0.04)
			var s := sin(t_s * freq)
			var spread := 1.0 + s * (amp * 0.65)
			_back_acc_visual.transform = base_xf * Transform3D(Basis(Vector3.RIGHT, s * amp + _back_sway_pitch * 0.45).scaled(Vector3(spread, 1.0, spread)), Vector3(0.0, _back_sway_bob * 0.4, 0.0))
		elif acc_id in ["chicken_backpack", "kiki_jiji_basket", "ohmu_plush_pack", "goldfish_bubble_pack"]:
			var bob_freq := 8.8 if hspd > 1.2 else 3.2
			var bob_amp := 0.024 if hspd > 1.2 else 0.009
			var wag := sin(t_s * bob_freq)
			var p_roll := wag * 0.055 + _back_sway_roll * 1.1
			_back_acc_visual.transform = base_xf * Transform3D(Basis.from_euler(Vector3(_back_sway_pitch * 0.9, 0.0, p_roll)), Vector3(0.0, absf(wag) * bob_amp + _back_sway_bob, 0.0))
		elif acc_slot != "forearm_l":
			# Velocity-driven spring sway/bob on backpacks (desert_carpet_pack, totoro_umbrella_pack, kiki_broom_pack, alpine_ski_pack, ghibli_satchel, paper_plane_pack, etc.)
			var is_breezy := (acc_id in ["kiki_broom_pack", "paper_plane_pack", "totoro_umbrella_pack"])
			var stride_freq := 9.2 if hspd > 1.2 else 2.6
			var stride_amp := (0.022 if is_breezy else 0.016) if hspd > 1.2 else 0.006
			var stride_s := sin(t_s * stride_freq)
			var pack_pitch := _back_sway_pitch * (1.20 if is_breezy else 1.0) + stride_s * 0.022 * spd_norm
			var pack_roll := _back_sway_roll * (1.25 if is_breezy else 1.0) + stride_s * 0.032 * spd_norm
			var pack_y := absf(stride_s) * stride_amp + _back_sway_bob
			_back_acc_visual.transform = base_xf * Transform3D(Basis.from_euler(Vector3(pack_pitch, 0.0, pack_roll)), Vector3(0.0, pack_y, 0.0))

	# Animate winged Pegasus mount feathers smoothly while mounted! (Round 92: cached refs, 0 per-frame find_child)
	if life_state == LifeState.MOUNTED and is_instance_valid(_pegasus_wing_l) and is_instance_valid(_pegasus_wing_r):
		var p_freq := 9.4 if in_air else (7.4 if hspd >= 11.2 else (5.2 if hspd >= 6.0 else (3.6 if hspd > 0.6 else 2.4)))
		var p_amp := 0.34 if in_air else (0.24 if hspd >= 11.2 else (0.17 if hspd >= 6.0 else (0.12 if hspd > 0.6 else 0.08)))
		var flap := sin(t_s * p_freq) * p_amp
		_pegasus_wing_l.rotation.z = flap
		_pegasus_wing_r.rotation.z = -flap

	# Animate dizzy cartoon stars above repeatedly bruised chicken!
	if life_state == LifeState.CHICKEN and _chicken_dizzy_node != null and is_instance_valid(_chicken_dizzy_node):
		_chicken_dizzy_node.rotation.y = wrapf(t_s * (2.6 + float(cluck_count) * 0.9), 0.0, TAU)
		_chicken_dizzy_node.position.y = sin(t_s * 5.2) * 0.025


func has_wing_back_accessory() -> bool:
	var id_low := back_acc_id.to_lower()
	return ("wings" in id_low) or ("glider" in id_low) or ("paper_plane" in id_low) or ("mantle" in id_low)


func _uses_cosmetic_wing_glider() -> bool:
	return has_wing_back_accessory() and _back_acc_visual != null and is_instance_valid(_back_acc_visual)


func can_deploy_glider() -> bool:
	if life_state != LifeState.HUMAN:
		return false
	if is_ziplining or _soar_timer > 0.0 or is_on_floor() or _glider_deploy_cd > 0.0:
		return false
	var ground_y := maxf(TerrainMath.get_height(global_position.x, global_position.z), GameConfig.WATER_LEVEL)
	return (global_position.y - ground_y) >= GLIDER_MIN_HEIGHT


func _get_zipline_route(route_idx: int) -> Dictionary:
	if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
		return {}
	if not ("zipline_routes" in world_ref.world_builder):
		return {}
	var routes: Array = world_ref.world_builder.zipline_routes
	if route_idx < 0 or route_idx >= routes.size():
		return {}
	var entry: Variant = routes[route_idx]
	return (entry as Dictionary) if (entry is Dictionary) else {}


func _ensure_node_non_null_materials(node: Node, fallback_mat: StandardMaterial3D) -> void:
	if node == null or fallback_mat == null:
		return
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null and mi.material_override == null:
			var scount: int = mi.mesh.get_surface_count()
			for si in range(scount):
				if mi.get_active_material(si) == null:
					mi.set_surface_override_material(si, fallback_mat)
	for ch in node.get_children():
		_ensure_node_non_null_materials(ch, fallback_mat)


func _ensure_zipline_trolley_visual() -> void:
	if _zipline_trolley_node != null and is_instance_valid(_zipline_trolley_node):
		return
	if _visual_pivot == null:
		return
	var holder := Node3D.new()
	holder.name = "ZiplineTrolleyVisual"
	# Exact #166 spec: cable_groove_local_y = 0.68 -> 1.27 + 0.68 = 1.95m sits directly on the sky-cable!
	holder.position = Vector3(0.0, 1.27, 0.0)
	holder.visible = false
	_visual_pivot.add_child(holder)

	var brass_mat := StandardMaterial3D.new()
	brass_mat.albedo_color = Color(0.92, 0.74, 0.30)
	brass_mat.metallic = 0.72
	brass_mat.roughness = 0.28
	var cyan_mat := StandardMaterial3D.new()
	cyan_mat.albedo_color = Color(0.46, 0.96, 1.0)
	cyan_mat.emission_enabled = true
	cyan_mat.emission = Color(0.32, 0.92, 1.0)
	cyan_mat.emission_energy_multiplier = 2.4
	cyan_mat.roughness = 0.16

	var trolley_path := "res://assets/models/custom/ghibli_zipline_trolley.glb"
	var loaded_glb := false
	if ResourceLoader.exists(trolley_path):
		var tps: PackedScene = load(trolley_path)
		if tps != null:
			var tinst := tps.instantiate() as Node3D
			if tinst != null:
				holder.add_child(tinst)
				_ensure_node_non_null_materials(tinst, brass_mat)
				loaded_glb = true

	if not loaded_glb:
		var wheel_m := CylinderMesh.new()
		wheel_m.top_radius = 0.14
		wheel_m.bottom_radius = 0.14
		wheel_m.height = 0.08
		wheel_m.radial_segments = 14
		wheel_m.material = brass_mat
		var wheel_mi := MeshInstance3D.new()
		wheel_mi.name = "TrolleyWheelFallback"
		wheel_mi.mesh = wheel_m
		wheel_mi.material_override = brass_mat
		wheel_mi.position = Vector3(0.0, 0.68, 0.0)
		wheel_mi.rotation_degrees = Vector3(0.0, 0.0, 90.0)
		holder.add_child(wheel_mi)

		var bar_m := CylinderMesh.new()
		bar_m.top_radius = 0.032
		bar_m.bottom_radius = 0.032
		bar_m.height = 0.72
		bar_m.radial_segments = 10
		bar_m.material = brass_mat
		var bar_mi := MeshInstance3D.new()
		bar_mi.name = "TrolleyHandlebarFallback"
		bar_mi.mesh = bar_m
		bar_mi.material_override = brass_mat
		bar_mi.position = Vector3(0.0, 0.056, 0.0)
		bar_mi.rotation_degrees = Vector3(0.0, 0.0, 90.0)
		holder.add_child(bar_mi)

		var gem_m := SphereMesh.new()
		gem_m.radius = 0.08
		gem_m.height = 0.16
		gem_m.radial_segments = 10
		gem_m.rings = 6
		gem_m.material = cyan_mat
		var gem_mi := MeshInstance3D.new()
		gem_mi.name = "TrolleyCrystalFallback"
		gem_mi.mesh = gem_m
		gem_mi.material_override = cyan_mat
		gem_mi.position = Vector3(0.0, 0.42, 0.0)
		holder.add_child(gem_mi)

	_zipline_trolley_node = holder


func try_start_zipline(route_idx: int, forward: bool, start_progress: float = -1.0) -> bool:
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN:
		return false
	if is_ziplining or zipline_cd > 0.0:
		return false
	var route := _get_zipline_route(route_idx)
	if route.is_empty():
		return false
	var start_w: Vector3 = route.get("start_world", Vector3.ZERO)
	var end_w: Vector3 = route.get("end_world", Vector3.ZERO)
	if start_w.distance_to(end_w) < 1.0:
		return false

	# Auto-dismount cleanly if currently MOUNTED!
	if life_state == LifeState.MOUNTED:
		if NetworkManager.is_networked and not multiplayer.is_server():
			life_state = LifeState.HUMAN
			mount_channel_left = 0.0
			mount_spur_timer = 0.0
			_mount_spur_vfx_cd = 0.0
			_refresh_state_visuals()
		else:
			_set_mount_authority(false)
	if life_state != LifeState.HUMAN:
		return false

	if is_gliding:
		try_toggle_glider(false)
	cancel_active_channels()
	is_ads = false
	_soar_timer = 0.0
	_leap_slam_pending = false

	var init_t: float = clampf(start_progress, 0.02, 0.98) if start_progress >= 0.0 else (0.0 if forward else 1.0)
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_apply_zipline_state_local(true, route_idx, forward, init_t)
			_rpc_zipline_state.rpc(true, route_idx, forward)
		else:
			_apply_zipline_state_local(true, route_idx, forward, init_t)
			_rpc_request_zipline.rpc_id(1, route_idx, forward)
	else:
		_apply_zipline_state_local(true, route_idx, forward, init_t)
	return true


func _apply_zipline_state_local(active: bool, route_idx: int, forward: bool, start_progress: float = -1.0) -> void:
	if active:
		if life_state == LifeState.MOUNTED:
			life_state = LifeState.HUMAN
			mount_channel_left = 0.0
			mount_spur_timer = 0.0
			_mount_spur_vfx_cd = 0.0
			_refresh_state_visuals()
		if life_state != LifeState.HUMAN:
			return
		var route := _get_zipline_route(route_idx)
		if route.is_empty():
			return
		var start_w: Vector3 = route.get("start_world", Vector3.ZERO)
		var end_w: Vector3 = route.get("end_world", Vector3.ZERO)
		is_ziplining = true
		zipline_route_idx = route_idx
		zipline_dir = 1 if forward else -1
		zipline_progress = clampf(start_progress, 0.0, 1.0) if start_progress >= 0.0 else (0.0 if forward else 1.0)
		zipline_current_speed = ZIPLINE_RIDE_SPEED
		_zipline_spark_cd = 0.04
		_zipline_hum_cd = 0.28
		is_ads = false
		_soar_timer = 0.0
		_leap_slam_pending = false
		var cable_pt: Vector3 = start_w.lerp(end_w, zipline_progress)
		var travel_vec: Vector3 = (end_w - start_w) * float(zipline_dir)
		var travel_dir: Vector3 = travel_vec.normalized() if travel_vec.length_squared() > 0.001 else Vector3.FORWARD
		global_position = cable_pt - Vector3(0.0, 1.95, 0.0)
		velocity = travel_dir * ZIPLINE_RIDE_SPEED
		_visual_yaw = atan2(travel_dir.x, travel_dir.z)
		if _visual_pivot != null:
			_visual_pivot.rotation.y = _visual_yaw
		_ensure_zipline_trolley_visual()
		if _zipline_trolley_node != null and is_instance_valid(_zipline_trolley_node):
			_zipline_trolley_node.visible = true
		AudioManager.play_sfx_3d("zipline_latch", cable_pt, -1.5)
		if is_local_player and AudioManager.has_method("set_zipline_pulley_loop"):
			AudioManager.call("set_zipline_pulley_loop", true, 1.0)
		if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", cable_pt, Color(1.0, 0.88, 0.36), 1.1)
		emit_signal("stats_changed", self)
	else:
		var was_riding := is_ziplining
		is_ziplining = false
		zipline_route_idx = -1
		zipline_current_speed = ZIPLINE_RIDE_SPEED
		zipline_cd = maxf(zipline_cd, ZIPLINE_COOLDOWN)
		_zipline_spark_cd = 0.0
		_zipline_hum_cd = 0.0
		if is_local_player and AudioManager.has_method("set_zipline_pulley_loop"):
			AudioManager.call("set_zipline_pulley_loop", false, 1.0)
		if _zipline_trolley_node != null and is_instance_valid(_zipline_trolley_node):
			_zipline_trolley_node.visible = false
		if was_riding:
			AudioManager.play_sfx_3d("zipline_dismount", global_position + Vector3(0.0, 1.85, 0.0), -2.0)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.85, 0.0), Color(0.56, 0.96, 1.0), 0.95)
			emit_signal("stats_changed", self)


func exit_zipline(jump_boost: bool = false) -> bool:
	if not is_ziplining:
		return false
	var route := _get_zipline_route(zipline_route_idx)
	var travel_dir := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
	if not route.is_empty():
		var start_w: Vector3 = route.get("start_world", Vector3.ZERO)
		var end_w: Vector3 = route.get("end_world", Vector3.ZERO)
		var tv := (end_w - start_w) * float(zipline_dir)
		var tv_flat := Vector3(tv.x, 0.0, tv.z)
		if tv_flat.length_squared() > 0.001:
			travel_dir = tv_flat.normalized()

	_apply_zipline_state_local(false, -1, true)
	if jump_boost:
		velocity = Vector3(travel_dir.x * 11.5, ZIPLINE_DISMOUNT_JUMP_VY, travel_dir.z * 11.5)
		_air_time = maxf(_air_time, 0.25)
		_glider_deploy_cd = 0.0
	else:
		velocity = Vector3(travel_dir.x * 6.5, 2.2, travel_dir.z * 6.5)

	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_rpc_zipline_state.rpc(false, -1, true)
		else:
			_rpc_request_zipline.rpc_id(1, -1, false)
	return true


func try_toggle_glider(enable: bool = true) -> bool:
	if enable:
		if is_gliding:
			return true
		if not can_deploy_glider():
			return false
		cancel_active_channels()
		is_ads = false
		_leap_slam_pending = false
		_glider_deploy_cd = 0.25
		_glider_sfx_cd = 0.45
		_glider_trail_vfx_cd = 0.0
		velocity.y = maxf(velocity.y, -GLIDER_SINK_SPEED)
		if NetworkManager.is_networked:
			if multiplayer.is_server():
				_rpc_sync_glider_state.rpc(true)
			else:
				_apply_glider_state_local(true)
				_rpc_request_glider_state.rpc_id(1, true)
		else:
			_apply_glider_state_local(true)
		var deploy_sfx := "wing_flap" if _uses_cosmetic_wing_glider() else "paper_plane_launch"
		AudioManager.play_sfx_3d(deploy_sfx, global_position + Vector3(0.0, 1.35, 0.0), -4.5)
		if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.25, 0.0), Color(1.0, 0.92, 0.62), 0.95)
		return true
	else:
		if not is_gliding:
			return false
		_glider_deploy_cd = 0.25
		_glider_updraft_grace = 0.0
		if NetworkManager.is_networked:
			if multiplayer.is_server():
				_rpc_sync_glider_state.rpc(false)
			else:
				_apply_glider_state_local(false)
				_rpc_request_glider_state.rpc_id(1, false)
		else:
			_apply_glider_state_local(false)
		return true


func _apply_glider_state_local(active: bool) -> void:
	var want_active := active and (life_state == LifeState.HUMAN)
	if is_gliding == want_active:
		if want_active and not _uses_cosmetic_wing_glider():
			_ensure_glider_visual()
			if _glider_visual_node != null and is_instance_valid(_glider_visual_node):
				_glider_visual_node.visible = true
		return
	var was_gliding_now: bool = is_gliding
	is_gliding = want_active
	# Round 88 Fix: Always clear carried aerodynamic dive energy on glider deploy/stow so leftover +35% speed never persists across glides!
	glider_dive_speed_bonus = 0.0
	if is_gliding:
		is_ads = false
		_leap_slam_pending = false
		_was_gliding_prev = true
		if is_local_player and AudioManager.has_method("set_glider_wind_loop"):
			AudioManager.call("set_glider_wind_loop", true, 1.0)
		if not _uses_cosmetic_wing_glider():
			_ensure_glider_visual()
			if _glider_visual_node != null and is_instance_valid(_glider_visual_node):
				_glider_visual_node.visible = true
	else:
		_glider_trail_vfx_cd = 0.0
		_glider_sfx_cd = 0.0
		if is_local_player and AudioManager.has_method("set_glider_wind_loop"):
			AudioManager.call("set_glider_wind_loop", false, 1.0)
		if _glider_trail_l != null and is_instance_valid(_glider_trail_l):
			_glider_trail_l.emitting = false
		if _glider_trail_r != null and is_instance_valid(_glider_trail_r):
			_glider_trail_r.emitting = false
		_was_gliding_prev = false
		if was_gliding_now and life_state == LifeState.HUMAN:
			trigger_sky_ambush_window()
	emit_signal("stats_changed", self)


func _stow_glider_authority() -> void:
	if not is_gliding:
		return
	_glider_deploy_cd = 0.25
	_glider_updraft_grace = 0.0
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_glider_state.rpc(false)
	else:
		_apply_glider_state_local(false)


func launch_glider_updraft(up_vel: float = 21.0) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	cancel_active_channels()
	_soar_timer = 0.0
	_leap_slam_pending = false
	is_ads = false
	if life_state == LifeState.MOUNTED:
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_mount.rpc_id(1, false)
		else:
			_set_mount_authority(false)
	if life_state == LifeState.CHICKEN:
		velocity.y = up_vel * 0.85
	else:
		if is_on_floor():
			global_position.y += 0.25
		velocity.y = up_vel
		_glider_updraft_grace = 0.30
		_glider_deploy_cd = 0.25
		_glider_sfx_cd = 0.40
		_glider_trail_vfx_cd = 0.0
		if NetworkManager.is_networked:
			if multiplayer.is_server():
				_rpc_sync_glider_state.rpc(true)
				if not _is_locally_controlled():
					_rpc_glider_updraft_launch.rpc(up_vel)
			else:
				_apply_glider_state_local(true)
				_rpc_request_glider_state.rpc_id(1, true)
		else:
			_apply_glider_state_local(true)
	AudioManager.play_sfx_3d("weather_golden_updraft", global_position, -2.0)
	AudioManager.play_sfx_3d("wind_chime_pavilion", global_position + Vector3(0.0, 1.2, 0.0), -3.5)
	if world_ref != null:
		if world_ref.has_method("spawn_aoe_ring_all"):
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.35, 0.0), Color(0.45, 0.94, 1.0), 3.8)
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 1.20, 0.0), Color(1.0, 0.90, 0.44), 2.6)
		elif world_ref.has_method("spawn_aoe_ring"):
			world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.35, 0.0), Color(0.45, 0.94, 1.0), 3.8)
		if world_ref.has_method("spawn_vfx_burst_all"):
			world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 1.0, 0.0), Color(0.62, 0.96, 1.0), 1.65)
		elif world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.0, 0.0), Color(0.62, 0.96, 1.0), 1.65)
	emit_signal("stats_changed", self)


func launch_balcony_wind_leap(fwd_dir: Vector3, up_vel: float = 21.5, horiz_boost: float = 12.5) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	var flat_dir := Vector3(fwd_dir.x, 0.0, fwd_dir.z)
	if flat_dir.length_squared() < 0.001:
		flat_dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	flat_dir = flat_dir.normalized()
	launch_glider_updraft(up_vel)
	velocity.x = flat_dir.x * horiz_boost
	velocity.z = flat_dir.z * horiz_boost
	balcony_leaps_used += 1
	sky_ambush_timer = maxf(sky_ambush_timer, EMPOWERED_STRIKE_DURATION)
	grant_empowered_strike("gale", "sky_ambush", EMPOWERED_STRIKE_DURATION)
	if NetworkManager.is_networked and not multiplayer.is_server() and is_inside_tree():
		_rpc_request_balcony_wind_leap.rpc_id(1, flat_dir, up_vel, horiz_boost)
	emit_signal("stats_changed", self)


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_balcony_wind_leap(fwd_dir: Vector3, up_vel: float, horiz_boost: float) -> void:
	if not multiplayer.is_server() or not _is_valid_rpc_sender() or life_state == LifeState.ELIMINATED:
		return
	var flat_dir := Vector3(fwd_dir.x, 0.0, fwd_dir.z)
	if flat_dir.length_squared() < 0.001:
		flat_dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	flat_dir = flat_dir.normalized()
	var safe_up: float = clampf(up_vel, 8.0, 28.0)
	var safe_horiz: float = clampf(horiz_boost, 4.0, 18.0)
	velocity = Vector3(flat_dir.x * safe_horiz, safe_up, flat_dir.z * safe_horiz)
	_glider_updraft_grace = 0.45
	_apply_glider_state_local(true)
	balcony_leaps_used += 1
	sky_ambush_timer = maxf(sky_ambush_timer, EMPOWERED_STRIKE_DURATION)
	grant_empowered_strike("gale", "sky_ambush", EMPOWERED_STRIKE_DURATION)
	if NetworkManager.is_networked:
		_rpc_sync_glider_state.rpc(true)
	emit_signal("stats_changed", self)


func launch_sun_sail_pad(up_vel: float = 20.5, horiz_boost: Vector3 = Vector3.ZERO) -> void:
	if life_state != LifeState.HUMAN:
		return
	cancel_active_channels()
	_soar_timer = 0.0
	_leap_slam_pending = false
	is_ads = false
	if is_on_floor():
		global_position.y += 0.25
	velocity = Vector3(horiz_boost.x, up_vel, horiz_boost.z)
	if Vector2(horiz_boost.x, horiz_boost.z).length_squared() > 0.01:
		_visual_yaw = atan2(horiz_boost.x, horiz_boost.z)
	_glider_updraft_grace = 0.45
	_glider_deploy_cd = 0.25
	_glider_sfx_cd = 0.40
	_glider_trail_vfx_cd = 0.0
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_rpc_sync_glider_state.rpc(true)
			if not _is_locally_controlled():
				_rpc_sun_sail_launch.rpc(up_vel, horiz_boost)
		else:
			_apply_glider_state_local(true)
			_rpc_request_glider_state.rpc_id(1, true)
	else:
		_apply_glider_state_local(true)
	emit_signal("stats_changed", self)


func launch_sky_lift(up_vel: float = 34.5) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	cancel_active_channels()
	_soar_timer = 0.0
	_leap_slam_pending = false
	is_ads = false
	if life_state == LifeState.MOUNTED:
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_mount.rpc_id(1, false)
		else:
			_set_mount_authority(false)
	if life_state == LifeState.CHICKEN:
		velocity.y = up_vel * 0.88
	else:
		if is_on_floor():
			global_position.y += 0.30
		velocity.y = up_vel
		_glider_updraft_grace = 0.85
		_glider_deploy_cd = 0.25
		_glider_sfx_cd = 0.55
		_glider_trail_vfx_cd = 0.0
		if NetworkManager.is_networked:
			if multiplayer.is_server():
				_rpc_sync_glider_state.rpc(true)
				if not _is_locally_controlled():
					_rpc_glider_updraft_launch.rpc(up_vel)
			else:
				_apply_glider_state_local(true)
				_rpc_request_glider_state.rpc_id(1, true)
		else:
			_apply_glider_state_local(true)
	AudioManager.play_sfx_3d("sky_lift_launch", global_position, -1.5)
	if world_ref != null:
		if world_ref.has_method("spawn_aoe_ring_all"):
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.88, 0.38), 4.2)
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 1.35, 0.0), Color(0.42, 0.96, 1.0), 3.4)
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 2.35, 0.0), Color(1.0, 0.94, 0.58), 2.5)
		elif world_ref.has_method("spawn_aoe_ring"):
			world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.88, 0.38), 4.2)
			world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 1.35, 0.0), Color(0.42, 0.96, 1.0), 3.4)
		if world_ref.has_method("spawn_vfx_burst_all"):
			world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 1.15, 0.0), Color(1.0, 0.92, 0.48), 1.85)
		elif world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.15, 0.0), Color(1.0, 0.92, 0.48), 1.85)
	emit_signal("stats_changed", self)


func apply_frost_barrel_slow(duration: float = 2.5) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var clamped_dur := clampf(duration, 0.0, 6.0)
	frost_barrel_slow_timer = maxf(frost_barrel_slow_timer, clamped_dur)
	_last_seen_frost_barrel_timer = frost_barrel_slow_timer
	if not _in_elemental_reaction and ((not NetworkManager.is_networked) or multiplayer.is_server()):
		apply_elemental_prime("frost", _last_attacker_id if _last_attacker_id > 0 else -1, maxf(ELEMENTAL_PRIME_DEFAULT_DURATION, clamped_dur + 1.5))
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_apply_frost_barrel_slow.rpc(clamped_dur)
	emit_signal("stats_changed", self)


func apply_slow(speed_mult: float = 0.60, duration: float = 3.0) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var clamped_mult := clampf(speed_mult, 0.45, 0.95)
	var clamped_dur := clampf(duration, 0.0, 8.0)
	if custom_slow_timer <= 0.0:
		custom_slow_mult = clamped_mult
	else:
		custom_slow_mult = minf(custom_slow_mult, clamped_mult)
	custom_slow_timer = maxf(custom_slow_timer, clamped_dur)
	if not _in_elemental_reaction and ((not NetworkManager.is_networked) or multiplayer.is_server()):
		apply_elemental_prime("frost", _last_attacker_id if _last_attacker_id > 0 else -1, maxf(ELEMENTAL_PRIME_DEFAULT_DURATION, clamped_dur))
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_apply_slow.rpc(custom_slow_mult, custom_slow_timer)
	emit_signal("stats_changed", self)


func apply_starforged_weapon_authority() -> bool:
	if life_state == LifeState.ELIMINATED or weapon_rarity < 3 or starforged_weapon:
		return false
	starforged_weapon = true
	_refresh_weapon_glow()
	_sync_r60_buffs_to_clients()
	emit_signal("stats_changed", self)
	return true


func apply_frost_wyrm_blessing_authority() -> bool:
	if life_state == LifeState.ELIMINATED:
		return false
	var newly_granted: bool = not frost_wyrm_blessing
	if newly_granted:
		frost_wyrm_blessing = true
		max_armor += FROST_WYRM_MAX_ARMOR_BONUS
	armor = minf(max_armor, armor + FROST_WYRM_MAX_ARMOR_BONUS)
	_sync_r60_buffs_to_clients()
	sync_inventory_now()
	if newly_granted and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("❄️ Frostpeak Wyrm Blessing! (+250 Max Armor • +18 Armor/s Regen)", "❄️ รับพรมังกรหิมะฟรอสต์พีค! (+250 เกราะถาวร • ฟื้นเกราะ +18/วิ)"), Color(0.56, 0.95, 1.0))
	emit_signal("stats_changed", self)
	return newly_granted


func apply_campfire_feast_authority(duration: float = 40.0) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var newly_applied: bool = (_camp_feast_armor_bonus <= 0.0)
	camp_feast_timer = maxf(camp_feast_timer, duration)
	if newly_applied:
		_camp_feast_armor_bonus = CAMP_FEAST_ARMOR_BONUS
		max_armor += _camp_feast_armor_bonus
		armor = minf(max_armor, armor + _camp_feast_armor_bonus)
	_sync_r60_buffs_to_clients()
	sync_inventory_now()
	if newly_applied and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🍲 Warm Ghibli Stew! (+150 Armor • HP/Armor Regen • +8% Speed 40s)", "🍲 สตูว์จิบลิอุ่นใจ! (+150 เกราะ • ฟื้น HP/เกราะ • +8% ความเร็ว 40 วิ)"), Color(1.0, 0.88, 0.44))
	emit_signal("stats_changed", self)


func _clear_campfire_feast_bonus() -> void:
	var had_feast: bool = (camp_feast_timer > 0.0 or _camp_feast_armor_bonus > 0.0)
	camp_feast_timer = 0.0
	if _camp_feast_armor_bonus > 0.0:
		max_armor = maxf(100.0, max_armor - _camp_feast_armor_bonus)
		_camp_feast_armor_bonus = 0.0
		armor = minf(armor, max_armor)
	if had_feast:
		_sync_r60_buffs_to_clients()
		emit_signal("stats_changed", self)


func _sync_r60_buffs_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_r60_buffs.rpc(starforged_weapon, frost_wyrm_blessing, camp_feast_timer, scroll_ascension_level, rune_overclock_stacks)


func apply_titan_aegis_blessing_authority() -> bool:
	if life_state == LifeState.ELIMINATED:
		return false
	var newly_granted: bool = not titan_aegis_blessing
	if newly_granted:
		titan_aegis_blessing = true
		max_armor += TITAN_AEGIS_MAX_ARMOR
	armor = minf(max_armor, armor + TITAN_AEGIS_MAX_ARMOR)
	sync_inventory_now()
	if newly_granted and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("👑 Titan Aegis Blessing! (+150 Max Armor • -8% Skill CD)", "👑 รับพรไททันอาร์เคน (Titan Aegis)! (+150 เกราะถาวร • -8% คูลดาวน์สกิล)"), Color(0.92, 0.70, 1.0))
	emit_signal("stats_changed", self)
	return newly_granted


func apply_stag_vitality_blessing_authority() -> bool:
	if life_state == LifeState.ELIMINATED:
		return false
	var newly_granted: bool = not stag_vitality_blessing
	if newly_granted:
		stag_vitality_blessing = true
		max_hp += STAG_VITALITY_MAX_HP
	hp = minf(max_hp, hp + STAG_VITALITY_MAX_HP)
	gale_haste_timer = maxf(gale_haste_timer, 12.0)
	sync_inventory_now()
	if newly_granted and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🦌 Stag Vitality Blessing! (+150 Max HP • +6% Move Speed)", "🦌 รับพรกวางวิญญาณป่า (Stag Vitality)! (+150 Max HP • +6% ความเร็วถาวร)"), Color(0.46, 0.98, 0.80))
	emit_signal("stats_changed", self)
	return newly_granted


func apply_sun_sphinx_blessing_authority() -> bool:
	if life_state == LifeState.ELIMINATED:
		return false
	var newly_granted: bool = not sun_sphinx_blessing
	if newly_granted:
		sun_sphinx_blessing = true
		max_hp += SUN_SPHINX_MAX_HP_BONUS
	hp = minf(max_hp, hp + SUN_SPHINX_MAX_HP_BONUS)
	_sync_r61_buffs_to_clients()
	sync_inventory_now()
	if newly_granted and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("☀️ Sun Sphinx Blessing! (+200 Max HP • -10% Skill CD • +12% Overcharge)", "☀️ รับพรสฟิงซ์สุริยัน! (+200 Max HP • -10% คูลดาวน์สกิล • +12% Overcharge)"), Color(1.0, 0.88, 0.36))
	emit_signal("stats_changed", self)
	return newly_granted


func clear_sun_sphinx_blessing_authority() -> void:
	if not sun_sphinx_blessing:
		return
	sun_sphinx_blessing = false
	max_hp = maxf(500.0, max_hp - SUN_SPHINX_MAX_HP_BONUS)
	hp = minf(hp, max_hp)
	_sync_r61_buffs_to_clients()
	emit_signal("stats_changed", self)


func _sync_r61_buffs_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_r61_buffs.rpc(sun_sphinx_blessing)


func get_duo_resonance_dmg_mult() -> float:
	return DUO_RESONANCE_DMG_MULT if (duo_resonance_timer > 0.0 and life_state == LifeState.HUMAN) else 1.0


func apply_duo_resonance_authority(duration: float, pair_type: String, pair_label: String) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	var eff_dur: float = maxf(0.0, duration)
	duo_resonance_timer = maxf(duo_resonance_timer, eff_dur)
	duo_resonance_cd = DUO_RESONANCE_COOLDOWN
	duo_resonance_pair_type = pair_type
	duo_resonance_pair_label = pair_label
	hp = minf(max_hp, hp + 250.0)
	armor = minf(max_armor, armor + 250.0)
	add_overcharge(20.0, "duo_resonance")
	if pair_type == "bastion":
		armor = minf(max_armor, armor + 150.0)
	elif pair_type == "tempo":
		combat_ab_cd = maxf(0.0, combat_ab_cd - 2.0)
		move_ab_cd = maxf(0.0, move_ab_cd - 2.0)
		tactical_f_cd = maxf(0.0, tactical_f_cd - 2.0)
	_sync_r62_duo_resonance_to_clients()
	sync_inventory_now()
	emit_signal("stats_changed", self)


func clear_duo_resonance_authority(clear_cd: bool = false) -> void:
	var had_any: bool = (duo_resonance_timer > 0.0 or not duo_resonance_pair_type.is_empty() or (clear_cd and duo_resonance_cd > 0.0))
	duo_resonance_timer = 0.0
	duo_resonance_pair_type = ""
	duo_resonance_pair_label = ""
	if clear_cd:
		duo_resonance_cd = 0.0
	if had_any:
		_sync_r62_duo_resonance_to_clients()
		emit_signal("stats_changed", self)


func _sync_r62_duo_resonance_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_r62_duo_resonance.rpc(duo_resonance_timer, duo_resonance_cd, duo_resonance_pair_type, duo_resonance_pair_label)


func play_starforged_hit_ring(hit_pos: Vector3) -> void:
	if not starforged_weapon or _starforged_hit_ring_cd > 0.0:
		return
	_starforged_hit_ring_cd = 0.12
	AudioManager.play_sfx_3d("starforged_hit_ring", hit_pos, -4.5)


func apply_festival_vigor_authority(duration: float = FESTIVAL_VIGOR_DURATION) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var prev_hp: float = hp
	var prev_arm: float = armor
	hp = minf(max_hp, hp + 350.0)
	armor = minf(max_armor, armor + 250.0)
	festival_vigor_timer = maxf(festival_vigor_timer, duration)
	var gained_hp: int = int(round(hp - prev_hp))
	var gained_arm: int = int(round(armor - prev_arm))
	if world_ref != null and world_ref.has_method("show_heal_number_all"):
		if gained_hp > 0:
			world_ref.call("show_heal_number_all", global_position + Vector3(-0.28, 2.05, 0.0), gained_hp, true)
		if gained_arm > 0:
			world_ref.call("show_heal_number_all", global_position + Vector3(0.28, 1.88, 0.0), gained_arm, false)
	_sync_r63_festival_to_clients()
	sync_inventory_now()
	emit_signal("stats_changed", self)


func clear_festival_vigor_authority() -> void:
	var had_vigor: bool = (festival_vigor_timer > 0.0)
	festival_vigor_timer = 0.0
	if had_vigor:
		_sync_r63_festival_to_clients()
		emit_signal("stats_changed", self)


func on_kill_streak_increment_authority() -> bool:
	if life_state == LifeState.ELIMINATED:
		return false
	kill_streak += 1
	var is_champion: bool = (kill_streak >= STREAK_CHAMPION_THRESHOLD)
	if is_champion:
		if not _streak_armor_bonus_applied:
			_streak_armor_bonus_applied = true
			max_armor += STREAK_ARMOR_BONUS
			armor = minf(max_armor, armor + STREAK_ARMOR_BONUS)
		_refresh_champion_streak_aura()
		AudioManager.play_sfx_3d("champion_streak_chime", global_position, -1.0)
		if world_ref != null and world_ref.has_method("_push_feed_all"):
			world_ref.call("_push_feed_all", GameConfig.tr_keyed("🏮 %s is on fire! (%d-Kill Streak — +120 Shards Bounty!)", "🏮 %s กำลังร้อนแรง! (%d Kills ติดต่อกัน — ค่าหัว +120 Shards!)") % [display_name, kill_streak])
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Unstoppable %d-Kill Streak! (+100 Max Armor • +10%% OC • 120 Shards Bounty)", "🔥 แชมป์ไร้พ่าย %d Kills! (+100 เกราะถาวร • +10%% OC • ค่าหัว 120 Shards)") % kill_streak, Color(1.0, 0.84, 0.34))
	_sync_r63_festival_to_clients()
	sync_inventory_now()
	emit_signal("stats_changed", self)
	return is_champion


func reset_kill_streak_authority() -> int:
	var prev_streak: int = kill_streak
	var had_any: bool = (kill_streak > 0 or _streak_armor_bonus_applied)
	kill_streak = 0
	if _streak_armor_bonus_applied:
		_streak_armor_bonus_applied = false
		max_armor = maxf(100.0, max_armor - STREAK_ARMOR_BONUS)
		armor = minf(armor, max_armor)
	if is_instance_valid(_streak_aura_node):
		_streak_aura_node.visible = false
	if had_any:
		_sync_r63_festival_to_clients()
		emit_signal("stats_changed", self)
	return prev_streak


func _refresh_champion_streak_aura() -> void:
	var should_show: bool = (kill_streak >= STREAK_CHAMPION_THRESHOLD and life_state != LifeState.ELIMINATED)
	if should_show and (_streak_aura_node == null or not is_instance_valid(_streak_aura_node)):
		var aura_root := Node3D.new()
		aura_root.name = "ChampionStreakAura"
		# small halo floating ABOVE the head: the old 1.4 m ring at head height sat right in the
		# third-person camera's line of sight for the champion's own view
		aura_root.position = Vector3(0.0, 2.02, 0.0)
		add_child(aura_root)

		var ring_mat := StandardMaterial3D.new()
		ring_mat.albedo_color = Color(1.0, 0.86, 0.42, 0.90)
		ring_mat.emission_enabled = true
		ring_mat.emission = Color(1.0, 0.72, 0.30)
		ring_mat.emission_energy_multiplier = 2.6
		ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

		var ring_m := TorusMesh.new()
		ring_m.inner_radius = 0.25
		ring_m.outer_radius = 0.31
		ring_m.rings = 24
		ring_m.ring_segments = 10
		ring_m.material = ring_mat
		var ring_mi := MeshInstance3D.new()
		ring_mi.name = "ChampionHaloRing"
		ring_mi.mesh = ring_m
		ring_mi.material_override = ring_mat
		ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		aura_root.add_child(ring_mi)

		var petal_mat := StandardMaterial3D.new()
		petal_mat.albedo_color = Color(1.0, 0.66, 0.82, 0.92)
		petal_mat.emission_enabled = true
		petal_mat.emission = Color(1.0, 0.50, 0.74)
		petal_mat.emission_energy_multiplier = 2.4
		petal_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		petal_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

		for pi in range(4):
			var pang: float = float(pi) * (PI * 0.5)
			var p_m := SphereMesh.new()
			p_m.radius = 0.055
			p_m.height = 0.11
			p_m.radial_segments = 8
			p_m.rings = 5
			p_m.material = petal_mat
			var p_mi := MeshInstance3D.new()
			p_mi.name = "ChampionSakuraOrb_%d" % pi
			p_mi.mesh = p_m
			p_mi.material_override = petal_mat
			p_mi.position = Vector3(cos(pang) * 0.28, 0.03, sin(pang) * 0.28)
			p_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			aura_root.add_child(p_mi)

		_streak_aura_node = aura_root
	if is_instance_valid(_streak_aura_node):
		_streak_aura_node.visible = should_show


func _sync_r63_festival_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_r63_festival.rpc(festival_vigor_timer, kill_streak, _streak_armor_bonus_applied)


func trigger_sky_ambush_window(duration: float = EMPOWERED_STRIKE_DURATION) -> void:
	if life_state != LifeState.HUMAN or duration <= 0.0:
		return
	sky_ambush_timer = maxf(sky_ambush_timer, duration)
	grant_empowered_strike("gale", "sky_ambush", duration)
	_sync_r64_sky_to_clients()
	emit_signal("stats_changed", self)


func consume_sky_ambush_strike(hit_pos: Vector3) -> float:
	if not has_empowered_strike():
		return 1.0
	var res := consume_empowered_strike(hit_pos)
	if bool(res.get("consumed", false)):
		_play_sky_ambush_fx_local(hit_pos)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_play_sky_ambush_fx.rpc(hit_pos)
		return float(res.get("mult", EMPOWERED_STRIKE_DMG_MULT))
	return 1.0


func _play_sky_ambush_fx_local(hit_pos: Vector3) -> void:
	AudioManager.play_sfx_3d("sky_ambush_strike", hit_pos, -1.5)
	if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
		world_ref.call("spawn_vfx_burst", hit_pos, Color(0.44, 0.96, 1.0), 1.35)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", "⚡ EMPOWERED STRIKE! (+20% DMG)", Color(0.48, 0.98, 1.0))


func boost_through_sky_ring(forward_dir: Vector3, fwd_speed: float, up_speed: float) -> void:
	if life_state != LifeState.HUMAN:
		return
	var hdir := Vector3(forward_dir.x, 0.0, forward_dir.z)
	hdir = hdir.normalized() if hdir.length_squared() > 0.001 else Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
	cancel_active_channels()
	_soar_timer = 0.0
	_leap_slam_pending = false
	is_ads = false
	if is_on_floor():
		global_position.y += 0.25
	velocity = Vector3(hdir.x * fwd_speed, maxf(velocity.y, up_speed), hdir.z * fwd_speed)
	_visual_yaw = atan2(hdir.x, hdir.z)
	_glider_updraft_grace = maxf(_glider_updraft_grace, 0.45)
	_glider_deploy_cd = 0.20
	_glider_sfx_cd = 0.45
	_glider_trail_vfx_cd = 0.0
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_rpc_sync_glider_state.rpc(true)
			if not _is_locally_controlled():
				_rpc_sky_ring_glider_boost.rpc(velocity)
		else:
			_apply_glider_state_local(true)
			_rpc_request_glider_state.rpc_id(1, true)
	else:
		_apply_glider_state_local(true)


func _sync_r64_sky_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_r64_sky.rpc(sky_ambush_timer, sky_ring_combo, sky_ring_combo_timer)


func apply_feather_dazzle(duration: float = 1.8) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var clamped_dur := clampf(duration, 0.0, 4.0)
	feather_dazzle_timer = maxf(feather_dazzle_timer, clamped_dur)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_apply_feather_dazzle.rpc(clamped_dur)
	emit_signal("stats_changed", self)


func _make_glider_part(part_name: String, mesh_res: Mesh, mat: Material, pos: Vector3, rot_deg: Vector3 = Vector3.ZERO, sc: Vector3 = Vector3.ONE) -> MeshInstance3D:
	if mesh_res is PrimitiveMesh:
		(mesh_res as PrimitiveMesh).material = mat
	var mi := MeshInstance3D.new()
	mi.name = part_name
	mi.mesh = mesh_res
	mi.material_override = mat
	mi.position = pos
	mi.rotation_degrees = rot_deg
	mi.scale = sc
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	return mi


func _make_glider_wing_trail(trail_name: String, pos: Vector3) -> GPUParticles3D:
	var tr := GPUParticles3D.new()
	tr.name = trail_name
	tr.position = pos
	tr.emitting = false
	tr.amount = 16
	tr.lifetime = 0.55
	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pmat.emission_sphere_radius = 0.06
	pmat.direction = Vector3(0.0, 0.05, -1.0)
	pmat.spread = 14.0
	pmat.gravity = Vector3(0.0, 0.15, 0.0)
	pmat.initial_velocity_min = 0.9
	pmat.initial_velocity_max = 1.8
	pmat.scale_min = 0.45
	pmat.scale_max = 1.05
	tr.process_material = pmat
	var sm := SphereMesh.new()
	sm.radius = 0.055
	sm.height = 0.11
	sm.radial_segments = 8
	sm.rings = 4
	var wmat := StandardMaterial3D.new()
	wmat.albedo_color = Color(1.0, 0.94, 0.68, 0.72)
	wmat.emission_enabled = true
	wmat.emission = Color(1.0, 0.88, 0.46)
	wmat.emission_energy_multiplier = 1.45
	wmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.material = wmat
	tr.draw_pass_1 = sm
	tr.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return tr


func _ensure_glider_visual() -> void:
	if _glider_visual_node != null and is_instance_valid(_glider_visual_node):
		return
	if _visual_pivot == null or not is_instance_valid(_visual_pivot):
		return
	var root := Node3D.new()
	root.name = "NausicaaWindGlider"
	root.position = Vector3(0.0, 1.68, -0.16)
	root.visible = false

	# Studio Ghibli Nausicaa Mehve palette: cream-white sailcloth, burnished brass-gold spars, valley cobalt trim & warm wind-jet core
	var sail_mat := StandardMaterial3D.new()
	sail_mat.albedo_color = Color(0.972, 0.945, 0.868)
	sail_mat.roughness = 0.54
	sail_mat.metallic = 0.04
	sail_mat.rim_enabled = true
	sail_mat.rim = 0.24
	sail_mat.rim_tint = 0.40
	sail_mat.cull_mode = BaseMaterial3D.CULL_DISABLED

	var brass_mat := StandardMaterial3D.new()
	brass_mat.albedo_color = Color(0.885, 0.686, 0.282)
	brass_mat.metallic = 0.78
	brass_mat.roughness = 0.28

	var trim_mat := StandardMaterial3D.new()
	trim_mat.albedo_color = Color(0.204, 0.448, 0.710)
	trim_mat.metallic = 0.14
	trim_mat.roughness = 0.42

	var core_mat := StandardMaterial3D.new()
	core_mat.albedo_color = Color(1.0, 0.92, 0.62)
	core_mat.emission_enabled = true
	core_mat.emission = Color(1.0, 0.84, 0.36)
	core_mat.emission_energy_multiplier = 1.75
	core_mat.roughness = 0.22

	# Central sleek Mehve fuselage spine + nose cone + wind-jet engine nozzle
	var hull_m := BoxMesh.new()
	hull_m.size = Vector3(0.28, 0.13, 0.92)
	root.add_child(_make_glider_part("MehveHull", hull_m, sail_mat, Vector3(0.0, 0.0, -0.02)))

	var nose_m := SphereMesh.new()
	nose_m.radius = 0.14
	nose_m.height = 0.36
	nose_m.radial_segments = 12
	nose_m.rings = 6
	root.add_child(_make_glider_part("MehveNose", nose_m, sail_mat, Vector3(0.0, 0.0, 0.44), Vector3(90.0, 0.0, 0.0), Vector3(0.92, 1.35, 0.56)))

	var ridge_m := BoxMesh.new()
	ridge_m.size = Vector3(0.075, 0.055, 0.88)
	root.add_child(_make_glider_part("BrassDorsalRidge", ridge_m, brass_mat, Vector3(0.0, 0.072, -0.02)))

	var noz_m := CylinderMesh.new()
	noz_m.top_radius = 0.085
	noz_m.bottom_radius = 0.115
	noz_m.height = 0.22
	noz_m.radial_segments = 12
	root.add_child(_make_glider_part("WindJetNozzle", noz_m, brass_mat, Vector3(0.0, -0.01, -0.52), Vector3(90.0, 0.0, 0.0)))

	var glow_m := SphereMesh.new()
	glow_m.radius = 0.075
	glow_m.height = 0.15
	glow_m.radial_segments = 10
	glow_m.rings = 6
	root.add_child(_make_glider_part("WindJetCore", glow_m, core_mat, Vector3(0.0, -0.01, -0.60), Vector3.ZERO, Vector3(1.0, 0.85, 0.65)))

	# Twin gull-wing swept cream-white airfoils + brass leading-edge spars + cobalt wingtip stripes
	for side_i in [-1, 1]:
		var s := float(side_i)
		var tag := "L" if side_i < 0 else "R"

		var in_wing_m := BoxMesh.new()
		in_wing_m.size = Vector3(0.86, 0.042, 0.58)
		root.add_child(_make_glider_part("GullWingInner_" + tag, in_wing_m, sail_mat, Vector3(s * 0.48, 0.09, -0.08), Vector3(0.0, -s * 14.0, s * 11.0)))

		var in_spar_m := CylinderMesh.new()
		in_spar_m.top_radius = 0.022
		in_spar_m.bottom_radius = 0.026
		in_spar_m.height = 0.88
		in_spar_m.radial_segments = 8
		root.add_child(_make_glider_part("LeadingSparInner_" + tag, in_spar_m, brass_mat, Vector3(s * 0.48, 0.10, 0.20), Vector3(0.0, -s * 14.0, s * (90.0 - 11.0))))

		var out_wing_m := BoxMesh.new()
		out_wing_m.size = Vector3(0.94, 0.036, 0.42)
		root.add_child(_make_glider_part("GullWingOuter_" + tag, out_wing_m, sail_mat, Vector3(s * 1.24, 0.13, -0.28), Vector3(0.0, -s * 24.0, -s * 5.0)))

		var stripe_m := BoxMesh.new()
		stripe_m.size = Vector3(0.32, 0.042, 0.43)
		root.add_child(_make_glider_part("WingTrimStripe_" + tag, stripe_m, trim_mat, Vector3(s * 1.46, 0.115, -0.37), Vector3(0.0, -s * 24.0, -s * 5.0)))

		var tip_m := SphereMesh.new()
		tip_m.radius = 0.034
		tip_m.height = 0.22
		tip_m.radial_segments = 8
		tip_m.rings = 4
		root.add_child(_make_glider_part("WingTipFinial_" + tag, tip_m, brass_mat, Vector3(s * 1.66, 0.095, -0.46), Vector3(90.0, -s * 24.0, 0.0)))

		# Slim brass harness strut anchoring glider cleanly to hero's upper back / shoulders
		var strut_m := CylinderMesh.new()
		strut_m.top_radius = 0.016
		strut_m.bottom_radius = 0.018
		strut_m.height = 0.42
		strut_m.radial_segments = 8
		root.add_child(_make_glider_part("HarnessStrut_" + tag, strut_m, brass_mat, Vector3(s * 0.16, -0.19, 0.03), Vector3(-14.0, 0.0, -s * 12.0)))

	# Upper-back brass cross-brace & handgrip bar
	var grip_m := CylinderMesh.new()
	grip_m.top_radius = 0.018
	grip_m.bottom_radius = 0.018
	grip_m.height = 0.54
	grip_m.radial_segments = 8
	root.add_child(_make_glider_part("GliderGripBar", grip_m, brass_mat, Vector3(0.0, -0.18, 0.18), Vector3(0.0, 0.0, 90.0)))

	var back_plate_m := BoxMesh.new()
	back_plate_m.size = Vector3(0.28, 0.16, 0.055)
	root.add_child(_make_glider_part("UpperBackHarnessPlate", back_plate_m, brass_mat, Vector3(0.0, -0.36, 0.06)))

	# Subtle golden wind trails at both wingtips
	_glider_trail_l = _make_glider_wing_trail("GliderWindTrailL", Vector3(-1.62, 0.09, -0.48))
	_glider_trail_r = _make_glider_wing_trail("GliderWindTrailR", Vector3(1.62, 0.09, -0.48))
	root.add_child(_glider_trail_l)
	root.add_child(_glider_trail_r)

	_visual_pivot.add_child(root)
	_glider_visual_node = root


func _animate_glider_visual(delta: float) -> void:
	var t_s := Time.get_ticks_msec() * 0.001
	var target_uf := 1.0 if (is_gliding and life_state == LifeState.HUMAN) else 0.0
	_glider_unfurl_t = lerpf(_glider_unfurl_t, target_uf, clampf(delta * 10.5, 0.0, 1.0))
	if not is_gliding:
		_glider_bank_roll = lerpf(_glider_bank_roll, 0.0, clampf(delta * 9.0, 0.0, 1.0))
	if _glider_visual_node != null and is_instance_valid(_glider_visual_node):
		if _uses_cosmetic_wing_glider() or life_state != LifeState.HUMAN or (not is_gliding and _glider_unfurl_t <= 0.02):
			_glider_visual_node.visible = false
		else:
			_glider_visual_node.visible = true
			var uf := clampf(_glider_unfurl_t, 0.0, 1.0)
			_glider_visual_node.scale = Vector3(lerpf(0.18, 1.0, uf), lerpf(0.45, 1.0, uf), lerpf(0.30, 1.0, uf))
			var glide_pitch := lerpf(0.08, -0.16, clampf((velocity.y + GLIDER_SINK_SPEED) / 14.0, 0.0, 1.0))
			_glider_visual_node.rotation = Vector3(glide_pitch, 0.0, _glider_bank_roll)
			_glider_visual_node.position = Vector3(0.0, 1.68 + sin(t_s * 5.4) * 0.024 * uf, -0.16)
		var emit_trails := is_gliding and _glider_visual_node.visible
		if _glider_trail_l != null and is_instance_valid(_glider_trail_l):
			_glider_trail_l.emitting = emit_trails
		if _glider_trail_r != null and is_instance_valid(_glider_trail_r):
			_glider_trail_r.emitting = emit_trails


func _is_locally_controlled() -> bool:
	if is_bot:
		return (not NetworkManager.is_networked) or multiplayer.is_server()
	return is_local_player


func _process_host_timers(delta: float) -> void:
	_out_of_combat_timer += delta
	if multi_kill_timer > 0.0:
		multi_kill_timer = maxf(0.0, multi_kill_timer - delta)
		if multi_kill_timer <= 0.0:
			multi_kill_count = 0
	# Warrior Passive (Battle Forged): gentle out-of-combat armor regeneration
	if class_id == "warrior" and life_state == LifeState.HUMAN and _out_of_combat_timer >= 3.0 and armor < max_armor:
		armor = minf(max_armor, armor + 18.0 * delta)
		_warrior_regen_sync += delta
		if _warrior_regen_sync >= 0.5:
			_warrior_regen_sync = 0.0
			emit_signal("stats_changed", self)
	# Round 41+81 Spirit Scroll (Haku River Ward): +14/s * Scroll Ascension out-of-combat jade armor regeneration
	if active_scroll_id == "river_scroll" and life_state == LifeState.HUMAN and _out_of_combat_timer >= 3.0 and armor < max_armor:
		armor = minf(max_armor, armor + 14.0 * get_scroll_ascension_mult() * delta)
		_scroll_regen_sync += delta
		if _scroll_regen_sync >= 0.5:
			_scroll_regen_sync = 0.0
			emit_signal("stats_changed", self)
	# Wave 1 Island Blessing (Meadow Renewal): +30/s out-of-combat HP regeneration
	if island_blessing_id == "meadow_renewal" and island_blessing_timer > 0.0 and (life_state == LifeState.HUMAN or life_state == LifeState.MOUNTED) and _out_of_combat_timer >= 3.0 and hp < max_hp:
		hp = minf(max_hp, hp + 30.0 * delta)
		_blessing_regen_sync += delta
		if _blessing_regen_sync >= 0.5:
			_blessing_regen_sync = 0.0
			emit_signal("stats_changed", self)
	# Round 60: Frostpeak Glacier Wyrm Blessing (+18 Armor/s out-of-combat >= 2.0s) & Campfire Stew Feast (+15 HP/s & +12 Armor/s while HUMAN!)
	var r60_regen_changed: bool = false
	if frost_wyrm_blessing and (life_state == LifeState.HUMAN or life_state == LifeState.MOUNTED) and _out_of_combat_timer >= 2.0 and armor < max_armor:
		armor = minf(max_armor, armor + FROST_WYRM_ARMOR_REGEN_PER_SEC * delta)
		r60_regen_changed = true
	if camp_feast_timer > 0.0 and life_state == LifeState.HUMAN:
		if hp < max_hp:
			hp = minf(max_hp, hp + CAMP_FEAST_HP_REGEN_PER_SEC * delta)
			r60_regen_changed = true
		if armor < max_armor:
			armor = minf(max_armor, armor + CAMP_FEAST_ARMOR_REGEN_PER_SEC * delta)
			r60_regen_changed = true
	if is_campfire_warmth_active() and (life_state == LifeState.HUMAN or life_state == LifeState.MOUNTED) and _out_of_combat_timer >= 3.0 and armor < max_armor:
		armor = minf(max_armor, armor + CampfireAndWaystoneService.CAMPFIRE_WARMTH_OOC_ARMOR_REGEN * delta)
		r60_regen_changed = true
	if r60_regen_changed:
		_r60_regen_sync += delta
		if _r60_regen_sync >= 0.5:
			_r60_regen_sync = 0.0
			emit_signal("stats_changed", self)
	# Round 41+81 Spirit Scroll (Calcifer Flame Burn): 12 DMG/s * Scroll Ascension burn ticks over 3s
	if _scroll_burn_timer > 0.0 and life_state != LifeState.ELIMINATED:
		_scroll_burn_timer = maxf(0.0, _scroll_burn_timer - delta)
		_scroll_burn_tick += delta
		if _scroll_burn_tick >= 1.0:
			_scroll_burn_tick -= 1.0
			var burn_mult: float = 1.0
			if _scroll_burn_attacker > 0 and world_ref != null and "combatants" in world_ref:
				var batk_raw: Variant = world_ref.combatants.get(_scroll_burn_attacker)
				if batk_raw is Combatant and is_instance_valid(batk_raw):
					burn_mult = (batk_raw as Combatant).get_scroll_ascension_mult()
			_last_damage_source_override = "Flame Burn"
			apply_damage_authority(12.0 * burn_mult, _scroll_burn_attacker, global_position + Vector3(0.0, 1.35, 0.0), Vector3.ZERO, true)
			_last_damage_source_override = ""
			if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 1.3, 0.0), Color(1.0, 0.46, 0.16), 0.65)
	# Assassin Passive (Phantom Ambush): primes lethal opening strike after 3.5s out of combat!
	if class_id == "assassin" and life_state == LifeState.HUMAN and not ambush_primed and _out_of_combat_timer >= 3.5:
		ambush_primed = true
		if is_local_player:
			AudioManager.play_sfx("phantom_ambush_ready", -4.0)
		emit_signal("stats_changed", self)

	# Storm damage tick
	if world_ref != null and world_ref.has_method("is_pos_in_storm"):
		if world_ref.call("is_pos_in_storm", global_position):
			_storm_tick_accum += delta
			if _storm_tick_accum >= 0.5:
				_storm_tick_accum = 0.0
				var sdps: float = float(world_ref.call("get_storm_dps")) * get_storm_damage_mult()
				apply_damage_authority(sdps * 0.5, 0, global_position + Vector3(0, 1.0, 0), Vector3.ZERO, true)

	# Chicken countdown & revive! (Round 44 Chicken Swim-Dash: shallow bays accelerate swim speed +32% & revive -15%!)
	if life_state == LifeState.CHICKEN:
		is_chicken_swimming = (global_position.y <= GameConfig.WATER_LEVEL + 0.55)
		var revive_rate := 1.0 + (0.15 if is_chicken_swimming else 0.0)
		chicken_timer -= delta * revive_rate
		is_chicken_clutch = (chicken_timer > 0.0 and chicken_timer <= CHICKEN_CLUTCH_THRESHOLD)
		if is_chicken_clutch and world_ref != null and "boss_chicken_service" in world_ref and world_ref.boss_chicken_service != null:
			var cres: Dictionary = world_ref.boss_chicken_service.evaluate_chicken_clutch(entity_id, chicken_timer)
			if bool(cres.get("triggered", false)):
				chicken_dash_cd = 0.0
				chicken_iframe_timer = maxf(chicken_iframe_timer, float(cres.get("grace_iframes", 0.45)))
				AudioManager.play_sfx_3d(String(cres.get("sfx", "chicken_clutch_adrenaline")), global_position, -1.5)
				if is_local_player and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
					world_ref.hud.call("push_combat_popup", String(cres.get("popup_en" if GameConfig.ui_language == "en" else "popup_th", "")), Color(1.0, 0.86, 0.32))
		if is_chicken_swimming:
			_swim_bubble_cd -= delta
			if _swim_bubble_cd <= 0.0:
				_swim_bubble_cd = 0.48
				AudioManager.play_sfx_3d("sea_bubble_pop", global_position, -8.5)
				if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 0.25, 0.0), Color(0.32, 0.94, 1.0), 0.52)
		if is_local_player and chicken_timer > 0.0 and chicken_timer <= 3.05:
			var sec_left := int(ceil(chicken_timer))
			if sec_left < _last_chicken_tick_sec and sec_left >= 1:
				_last_chicken_tick_sec = sec_left
				AudioManager.play_sfx("countdown_tick", -3.5, 0.0)
				AudioManager.play_sfx("chicken_clutch_heartbeat", -3.0, 0.0)
		# R143b: chickens cluck nonstop. Moving = rapid "buk" every ~0.5s with a full "ba-GAWK" every few
		# (your noise gives you away); standing still = slower clucks; a hop always clucks.
		var planar_speed: float = Vector2(velocity.x, velocity.z).length()
		var hopped: bool = velocity.y > 2.5 and _cluck_prev_vy <= 2.5
		_cluck_prev_vy = velocity.y
		_cluck_sfx_timer -= delta
		if _cluck_sfx_timer <= 0.0 or hopped:
			var moving: bool = planar_speed > 1.2
			var full: bool = hopped or _cluck_count % (3 if moving else 2) == 0
			_cluck_count += 1
			_cluck_sfx_timer = randf_range(0.42, 0.62) if moving else randf_range(1.3, 2.1)
			if full:
				_cluck_sfx_timer += 0.2
			var cluck_id: int = 0 if full else 1
			if NetworkManager.is_networked:
				_rpc_play_cluck.rpc(global_position, cluck_id)
			else:
				_rpc_play_cluck(global_position, cluck_id)
		if chicken_timer <= 0.0:
			_revive_from_chicken_authority()
	else:
		is_chicken_swimming = false
		is_chicken_clutch = false


func _process_controlled_movement(delta: float) -> void:
	var wish_dir := _get_wish_move_dir()

	if is_ziplining and life_state == LifeState.HUMAN:
		_coyote_timer = 0.0
		_jump_buffer_timer = 0.0
		_air_max_fall_speed = 0.0
		_was_on_floor_prev = false
		var route := _get_zipline_route(zipline_route_idx)
		if route.is_empty():
			exit_zipline(false)
			return
		var start_w: Vector3 = route.get("start_world", Vector3.ZERO)
		var end_w: Vector3 = route.get("end_world", Vector3.ZERO)
		var route_len: float = maxf(1.0, float(route.get("length", start_w.distance_to(end_w))))
		var travel_vec: Vector3 = (end_w - start_w) * float(zipline_dir)
		var travel_dir: Vector3 = travel_vec.normalized() if travel_vec.length_squared() > 0.001 else Vector3.FORWARD
		# Round 85 Zipline Slope Aerodynamics: downhill cables accelerate smoothly up to +34% while uphill maintains crisp 24 m/s pull!
		var slope_down: float = clampf(-travel_vec.y / maxf(10.0, route_len), 0.0, 0.45)
		var slope_mult: float = 1.0 + slope_down * 0.75
		var target_zip_spd: float = ZIPLINE_RIDE_SPEED * slope_mult
		zipline_current_speed = lerpf(zipline_current_speed, target_zip_spd, clampf(delta * 4.5, 0.0, 1.0))
		var step_t: float = (zipline_current_speed / route_len) * delta * float(zipline_dir)
		zipline_progress = clampf(zipline_progress + step_t, 0.0, 1.0)
		var cable_pos: Vector3 = start_w.lerp(end_w, zipline_progress)
		global_position = cable_pos - Vector3(0.0, 1.95, 0.0)
		velocity = travel_dir * zipline_current_speed
		_visual_yaw = atan2(travel_dir.x, travel_dir.z)
		if _visual_pivot != null:
			_visual_pivot.rotation.y = lerp_angle(_visual_pivot.rotation.y, _visual_yaw, clampf(delta * 16.0, 0.0, 1.0))
			_visual_pivot.rotation.z = lerpf(_visual_pivot.rotation.z, sin(Time.get_ticks_msec() * 0.008) * 0.045, clampf(delta * 8.0, 0.0, 1.0))
		_update_animations(false, true, zipline_current_speed, delta)

		_zipline_spark_cd -= delta
		if _zipline_spark_cd <= 0.0:
			_zipline_spark_cd = 0.14
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", cable_pos, Color(1.0, 0.88, 0.34), 0.45)
		if is_local_player and AudioManager.has_method("set_zipline_pulley_loop"):
			AudioManager.call("set_zipline_pulley_loop", true, clampf(zipline_current_speed / 26.0, 0.75, 1.42))
		else:
			_zipline_hum_cd -= delta
			if _zipline_hum_cd <= 0.0:
				_zipline_hum_cd = 0.92
				AudioManager.play_sfx_3d("zipline_hum_ride", cable_pos, -8.0)

		if (zipline_dir > 0 and zipline_progress >= 1.0) or (zipline_dir < 0 and zipline_progress <= 0.0):
			exit_zipline(false)
		return

	if _soar_timer > 0.0 and life_state == LifeState.HUMAN:
		_coyote_timer = 0.0
		if is_gliding:
			try_toggle_glider(false)
		_soar_timer -= delta
		var forward := Vector3(-sin(_aim_yaw) * cos(_aim_pitch), sin(_aim_pitch), -cos(_aim_yaw) * cos(_aim_pitch)).normalized()
		velocity = forward * 19.0
		if not is_on_floor() and velocity.y < 0.0:
			_air_max_fall_speed = maxf(_air_max_fall_speed, -velocity.y)
		_visual_yaw = atan2(forward.x, forward.z)
		_soar_vfx_accum += delta
		if _soar_vfx_accum >= 0.09:
			_soar_vfx_accum = 0.0
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx"):
				world_ref.call("spawn_class_ability_vfx", "mage", "soar_trail", global_position + Vector3(0.0, 0.85, 0.0), forward)
			elif world_ref != null and world_ref.has_method("spawn_cast_flash"):
				world_ref.call("spawn_cast_flash", global_position + Vector3(0.0, 0.9, 0.0), Color(0.46, 0.84, 0.98))
	elif _chicken_dash_timer > 0.0 and life_state == LifeState.CHICKEN:
		_coyote_timer = 0.0
		velocity.x = _chicken_dash_dir.x * 21.5
		velocity.z = _chicken_dash_dir.z * 21.5
		_visual_yaw = atan2(_chicken_dash_dir.x, _chicken_dash_dir.z)
		if not is_on_floor():
			velocity.y -= GRAVITY * GameConfig.get_realm_modifier_float("gravity_mult", 1.0) * delta
			if velocity.y < 0.0:
				_air_max_fall_speed = maxf(_air_max_fall_speed, -velocity.y)
	elif tactical_slide_timer > 0.0 and life_state == LifeState.HUMAN:
		var slide_wish := Vector3(wish_dir.x, 0.0, wish_dir.z)
		if slide_wish.length_squared() > 0.01:
			_slide_dir = _slide_dir.lerp(slide_wish.normalized(), clampf(delta * 2.2, 0.0, 1.0)).normalized()
		if _slide_dir.length_squared() < 0.01:
			_slide_dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
		var h_here: float = TerrainMath.get_height(global_position.x, global_position.z)
		var h_ahead: float = TerrainMath.get_height(global_position.x + _slide_dir.x * 1.25, global_position.z + _slide_dir.z * 1.25)
		var slope_ahead: float = (h_ahead - h_here) / 1.25
		is_sliding_downhill = (slope_ahead < -0.10)
		var downhill_bonus: float = clampf((-slope_ahead - 0.10) * 0.90, 0.0, TACTICAL_SLIDE_DOWNHILL_MAX_BONUS) if is_sliding_downhill else 0.0
		var decay_rate: float = 0.65 if is_sliding_downhill else 1.0
		tactical_slide_timer = maxf(0.0, tactical_slide_timer - delta * decay_rate)
		var slide_prog: float = 1.0 - clampf(tactical_slide_timer / TACTICAL_SLIDE_DURATION, 0.0, 1.0)
		var harm_spd: float = 1.12 if get_active_build_harmony() == "meadow_tempest" else 1.0
		var slide_spd: float = get_move_speed() * TACTICAL_SLIDE_SPEED_MULT * (1.0 + downhill_bonus) * harm_spd * lerpf(1.0, 0.62, slide_prog)
		velocity.x = _slide_dir.x * slide_spd
		velocity.z = _slide_dir.z * slide_spd
		if not (_combat_aim_timer > 0.0 or is_ads):
			_visual_yaw = atan2(_slide_dir.x, _slide_dir.z)
		else:
			_visual_yaw = wrapf(_aim_yaw + PI, -PI, PI)
		_slide_trail_cd -= delta
		if _slide_trail_cd <= 0.0:
			_slide_trail_cd = 0.13
			_spawn_wind_slide_trail_local(global_position, _slide_dir, is_sliding_downhill)
		var grounded_s: bool = is_on_floor()
		if grounded_s and velocity.y <= 2.0:
			_coyote_timer = COYOTE_TIME
			_air_max_fall_speed = 0.0
		elif not grounded_s:
			_coyote_timer = maxf(0.0, _coyote_timer - delta)
			if velocity.y < 0.0:
				_air_max_fall_speed = maxf(_air_max_fall_speed, -velocity.y)
		var want_j_slide: bool = _wants_jump()
		var has_j_slide: bool = (_jump_buffer_timer > 0.0) or want_j_slide
		if _jump_buffer_timer > 0.0:
			_jump_buffer_timer = maxf(0.0, _jump_buffer_timer - delta)
		if (_coyote_timer > 0.0 or grounded_s) and has_j_slide and _is_jump_allowed():
			tactical_slide_timer = 0.0
			is_sliding_downhill = false
			_execute_grounded_jump()
			velocity.y *= SLIDE_JUMP_VAULT_VY_MULT
			var launch_spd: float = minf(slide_spd * SLIDE_JUMP_VAULT_HORIZ_MULT, 21.0)
			velocity.x = _slide_dir.x * launch_spd
			velocity.z = _slide_dir.z * launch_spd
			slide_vaults_performed += 1
			AudioManager.play_sfx_3d("slide_jump_vault", global_position, -2.0)
			_spawn_slide_vault_ring_local(global_position + Vector3(0.0, 0.25, 0.0))
			if world_ref != null and "biome_spirit_service" in world_ref and world_ref.biome_spirit_service != null and "world_builder" in world_ref and world_ref.world_builder != null:
				var wb_cf: Node = world_ref.world_builder
				var near_harbor := false
				for hp_nm in ["harbor_pier_node", "airship_dock_node"]:
					if hp_nm in wb_cf:
						var hnd: Variant = wb_cf.get(hp_nm)
						if hnd is Node3D and is_instance_valid(hnd) and global_position.distance_squared_to((hnd as Node3D).global_position) <= 26.0 * 26.0:
							near_harbor = true
							break
				if near_harbor:
					var cf_res: Dictionary = world_ref.biome_spirit_service.evaluate_coastal_flank(entity_id, true, float(Time.get_ticks_msec()) * 0.001)
					if bool(cf_res.get("triggered", false)):
						move_ab_cd = maxf(0.0, move_ab_cd - float(cf_res.get("move_cd_shave", 1.5)))
						_speed_boost_timer = maxf(_speed_boost_timer, float(cf_res.get("breeze_sec", 1.6)))
						AudioManager.play_sfx_3d(String(cf_res.get("sfx", "harbor_bell_gull_chime")), global_position, -2.0)
						if is_local_player and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
							world_ref.hud.call("push_combat_popup", String(cf_res.get("popup_en" if GameConfig.ui_language == "en" else "popup_th", "")), Color(0.42, 0.92, 1.0))
			emit_signal("stats_changed", self)
		elif (not grounded_s) or velocity.y > 2.0:
			velocity.y -= GRAVITY * GameConfig.get_realm_modifier_float("gravity_mult", 1.0) * delta
		if tactical_slide_timer <= 0.0:
			is_sliding_downhill = false
			emit_signal("stats_changed", self)
	elif is_gliding and life_state == LifeState.HUMAN:
		_coyote_timer = 0.0
		_jump_buffer_timer = 0.0
		_air_max_fall_speed = 0.0
		var glide_dir := Vector3(wish_dir.x, 0.0, wish_dir.z)
		if glide_dir.length_squared() > 0.01:
			glide_dir = glide_dir.normalized()
		elif is_local_player:
			glide_dir = Vector3(-sin(_aim_yaw), 0.0, -cos(_aim_yaw)).normalized()
		else:
			var cur_h := Vector3(velocity.x, 0.0, velocity.z)
			glide_dir = cur_h.normalized() if cur_h.length_squared() > 0.05 else Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
		# Round 85 Glider Pitch-Dive & Flare Aerodynamics: pitching down builds +35% dive airspeed; pitching up flares speed into soft lift!
		if _glider_dive_sfx_cd > 0.0:
			_glider_dive_sfx_cd = maxf(0.0, _glider_dive_sfx_cd - delta)
		var sink_cap_mult: float = 1.0
		if _aim_pitch < -0.18:
			var dive_ratio: float = clampf((-_aim_pitch - 0.18) / 0.55, 0.0, 1.0)
			var target_dive: float = dive_ratio * 0.35
			glider_dive_speed_bonus = lerpf(glider_dive_speed_bonus, target_dive, clampf(delta * 3.8, 0.0, 1.0))
			sink_cap_mult = lerpf(1.0, 1.48, dive_ratio)
			if dive_ratio >= 0.45 and _glider_dive_sfx_cd <= 0.0:
				_glider_dive_sfx_cd = 1.65
				AudioManager.play_sfx_3d("glider_dive_whoosh", global_position, -5.0)
		elif _aim_pitch > 0.14:
			var flare_ratio: float = clampf((_aim_pitch - 0.14) / 0.48, 0.0, 1.0)
			var flare_energy: float = maxf(0.0, glider_dive_speed_bonus)
			glider_dive_speed_bonus = lerpf(glider_dive_speed_bonus, -0.12 * flare_ratio, clampf(delta * 2.8, 0.0, 1.0))
			sink_cap_mult = lerpf(1.0, 0.58, flare_ratio)
			if flare_energy > 0.08:
				velocity.y = minf(velocity.y + flare_energy * 8.5 * flare_ratio * delta, 2.2)
				if flare_ratio >= 0.35 and _glider_dive_sfx_cd <= 0.0:
					_glider_dive_sfx_cd = 1.45
					glider_flare_count += 1
					AudioManager.play_sfx_3d("glider_flare_whoosh", global_position, -4.5)
		else:
			glider_dive_speed_bonus = lerpf(glider_dive_speed_bonus, 0.0, clampf(delta * 1.9, 0.0, 1.0))
		var glide_speed := get_effective_glider_speed()
		var steer_k := clampf(delta * 5.8, 0.0, 1.0)
		velocity.x = lerpf(velocity.x, glide_dir.x * glide_speed, steer_k)
		velocity.z = lerpf(velocity.z, glide_dir.z * glide_speed, steer_k)
		_visual_yaw = atan2(glide_dir.x, glide_dir.z)
		if velocity.y > 0.0:
			velocity.y -= GRAVITY * 0.72 * delta
		else:
			velocity.y -= GRAVITY * 0.35 * sink_cap_mult * delta
		velocity.y = maxf(velocity.y, -GLIDER_SINK_SPEED * sink_cap_mult)
		if is_local_player and AudioManager.has_method("set_glider_wind_loop"):
			AudioManager.call("set_glider_wind_loop", true, clampf(glide_speed / 16.0, 0.75, 1.55))
		else:
			_glider_sfx_cd -= delta
			if _glider_sfx_cd <= 0.0:
				_glider_sfx_cd = 1.45
				AudioManager.play_sfx_3d("mage_soar_gust", global_position, -14.0)
		_glider_trail_vfx_cd -= delta
		if _glider_trail_vfx_cd <= 0.0:
			_glider_trail_vfx_cd = 0.20
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.45, 0.0) - glide_dir * 0.65, Color(1.0, 0.93, 0.64), 0.42)
	else:
		var spd := get_move_speed()
		var grounded_now := is_on_floor()
		var h_spd_cur := Vector2(velocity.x, velocity.z).length()
		var preserve_air_mom := (not grounded_now) and (life_state == LifeState.HUMAN) and (h_spd_cur > spd * 1.15)
		var accel_rate := 2.5 if preserve_air_mom else (5.2 if life_state == LifeState.MOUNTED else 12.0)
		var decel_rate := 2.5 if preserve_air_mom else (6.8 if life_state == LifeState.MOUNTED else 14.0)
		if wish_dir.length_squared() > 0.01:
			velocity.x = lerpf(velocity.x, wish_dir.x * spd, clampf(delta * accel_rate, 0.0, 1.0))
			velocity.z = lerpf(velocity.z, wish_dir.z * spd, clampf(delta * accel_rate, 0.0, 1.0))
			if (_combat_aim_timer > 0.0 or is_ads) and life_state == LifeState.HUMAN:
				_visual_yaw = wrapf(_aim_yaw + PI, -PI, PI)
			else:
				_visual_yaw = atan2(wish_dir.x, wish_dir.z)
		else:
			velocity.x = lerpf(velocity.x, 0.0, clampf(delta * decel_rate, 0.0, 1.0))
			velocity.z = lerpf(velocity.z, 0.0, clampf(delta * decel_rate, 0.0, 1.0))
			if (_combat_aim_timer > 0.0 or is_ads) and life_state == LifeState.HUMAN:
				_visual_yaw = wrapf(_aim_yaw + PI, -PI, PI)

		var grounded_before_move: bool = is_on_floor()
		if grounded_before_move and velocity.y <= 2.0:
			_coyote_timer = COYOTE_TIME
			_air_max_fall_speed = 0.0
		elif not grounded_before_move:
			_coyote_timer = maxf(0.0, _coyote_timer - delta)
			if velocity.y < 0.0:
				_air_max_fall_speed = maxf(_air_max_fall_speed, -velocity.y)
		var want_jump_now: bool = _wants_jump()
		var has_jump_intent: bool = (_jump_buffer_timer > 0.0) or want_jump_now
		if _jump_buffer_timer > 0.0:
			_jump_buffer_timer = maxf(0.0, _jump_buffer_timer - delta)
		if _coyote_timer > 0.0 and has_jump_intent and _is_jump_allowed():
			_execute_grounded_jump()
		elif (not grounded_before_move) or velocity.y > 2.0:
			velocity.y -= GRAVITY * GameConfig.get_realm_modifier_float("gravity_mult", 1.0) * delta

	# Round 78 + Walkable River Exit: Smooth Wading/Swimming Buoyancy + Intentional [SPACE] Water-Exit Bank Hop!
	if _water_hop_grace > 0.0:
		_water_hop_grace = maxf(0.0, _water_hop_grace - delta)
	var water_depth: float = GameConfig.WATER_LEVEL - global_position.y
	var touched_water := (water_depth > -0.15)
	is_wading = false
	is_swimming = false
	if water_depth > -0.35:
		if water_depth >= 0.48:
			is_swimming = true
			var want_water_hop: bool = (_jump_buffer_timer > 0.0 or _wants_jump()) and _is_jump_allowed()
			if want_water_hop and _water_hop_grace <= 0.0:
				velocity.y = 7.6
				_water_hop_grace = 0.26
				_jump_buffer_timer = 0.0
				AudioManager.play_sfx_3d("footstep_water", global_position, -7.0)
			elif velocity.y > 4.5 and _water_hop_grace <= 0.0:
				_water_hop_grace = 0.26
			elif _water_hop_grace <= 0.0 and velocity.y <= 2.5:
				var target_swim_y: float = GameConfig.WATER_LEVEL - 0.52
				var depth_err: float = target_swim_y - global_position.y
				velocity.y = lerpf(velocity.y, clampf(depth_err * 4.5, -2.2, 2.2), clampf(delta * 8.0, 0.0, 1.0))
			var swim_drag: float = clampf(delta * 1.6, 0.0, 0.22)
			velocity.x *= (1.0 - swim_drag)
			velocity.z *= (1.0 - swim_drag)
		else:
			is_wading = true
			var wade_drag: float = clampf(delta * 0.9, 0.0, 0.14)
			velocity.x *= (1.0 - wade_drag)
			velocity.z *= (1.0 - wade_drag)

	# Distant bots skip physics frames and pass the summed time in delta, but move_and_slide() always moves for one
	# frame. Without this they crossed the map at 1/3 or 1/5 of their speed and died in the storm.
	var frame_dt: float = get_physics_process_delta_time()
	var time_ratio: float = clampf(delta / frame_dt, 1.0, 6.0) if frame_dt > 0.0 else 1.0
	if time_ratio > 1.01:
		velocity *= time_ratio
		move_and_slide()
		velocity /= time_ratio
	else:
		move_and_slide()

	var landed_now: bool = (not _was_on_floor_prev) and is_on_floor()
	if landed_now:
		if _air_max_fall_speed > HEAVY_LANDING_SPEED_THRESHOLD and not is_gliding and life_state != LifeState.ELIMINATED:
			_on_heavy_landing(_air_max_fall_speed)
		_air_max_fall_speed = 0.0
		if velocity.y <= 2.0:
			_coyote_timer = COYOTE_TIME
		if _jump_buffer_timer > 0.0 and _is_jump_allowed():
			_execute_grounded_jump()
	elif is_on_floor() and velocity.y <= 2.0:
		_air_max_fall_speed = 0.0
	_was_on_floor_prev = is_on_floor()

	# Auto-stow Wind Glider cleanly on floor landing or water touch!
	if is_gliding and _glider_updraft_grace <= 0.0:
		if (is_on_floor() and velocity.y <= 0.1) or touched_water or (global_position.y <= GameConfig.WATER_LEVEL + 0.35):
			try_toggle_glider(false)

	# Check Arcane Jump Pads, Blessing Shrines & Highland Crystal Fountain across the island!
	if world_ref != null and world_ref.has_method("try_trigger_jump_pad"):
		world_ref.call("try_trigger_jump_pad", self)
	if world_ref != null and world_ref.has_method("try_trigger_shrine"):
		world_ref.call("try_trigger_shrine", self)
	if world_ref != null and world_ref.has_method("try_trigger_fountain_heal"):
		world_ref.call("try_trigger_fountain_heal", self, delta)
	if world_ref != null and world_ref.has_method("try_trigger_onsen_heal"):
		world_ref.call("try_trigger_onsen_heal", self, delta)
	if world_ref != null and world_ref.has_method("try_trigger_wind_gate"):
		world_ref.call("try_trigger_wind_gate", self)
	if world_ref != null and world_ref.has_method("try_trigger_teleporter"):
		world_ref.call("try_trigger_teleporter", self)

	# Heroic Leap Slam on Landing
	if _leap_slam_pending and is_on_floor():
		_leap_slam_pending = false
		_on_heroic_leap_landed()

	# Speed-adaptive Mount hoofbeat audio (slow clip-clop -> brisk trot -> fast gallop) & footstep dust puffs
	# Round 78: When MOUNTED, play ONLY surface-modulated horse_gallop — ZERO overlapping human snow/sand/water footsteps!
	var horiz_speed := Vector2(velocity.x, velocity.z).length()
	if life_state == LifeState.MOUNTED and is_on_floor() and horiz_speed > 0.75:
		_gallop_sfx_timer -= delta
		if _gallop_sfx_timer <= 0.0:
			var m_surf := get_footstep_surface_sfx()
			var surf_db_off := -1.5 if m_surf in ["snow_crunch_step", "desert_sand_step"] else (0.5 if m_surf == "footstep_water" else 0.0)
			if horiz_speed < 6.2:
				_gallop_sfx_timer = clampf(1.85 / maxf(horiz_speed, 2.2), 0.36, 0.56)
				AudioManager.play_sfx_3d("horse_gallop", global_position, -14.5 + surf_db_off)
			elif horiz_speed < 11.2:
				_gallop_sfx_timer = clampf(2.45 / maxf(horiz_speed, 5.5), 0.25, 0.36)
				AudioManager.play_sfx_3d("horse_gallop", global_position, -11.5 + surf_db_off)
			else:
				_gallop_sfx_timer = clampf(3.05 / maxf(horiz_speed, 10.0), 0.17, 0.26)
				AudioManager.play_sfx_3d("horse_gallop", global_position, -9.5 + surf_db_off)
	var played_step_sfx := false
	if _bush_rustle_cd > 0.0:
		_bush_rustle_cd = maxf(0.0, _bush_rustle_cd - delta)
	if is_on_floor() and horiz_speed > 1.4 and _bush_rustle_cd <= 0.0:
		var br_sfx := check_bush_rustle_sfx_at(global_position)
		if not br_sfx.is_empty():
			AudioManager.play_sfx_3d(br_sfx, global_position + Vector3(0.0, 0.7, 0.0), -8.5 if br_sfx == "snow_holly_crunch" else -9.5)
			_bush_rustle_cd = 0.85
	if is_on_floor() and horiz_speed > 3.2:
		_footstep_dust_cd -= delta
		if _footstep_dust_cd <= 0.0:
			_footstep_dust_cd = (0.15 if horiz_speed >= 11.2 else 0.26) if life_state == LifeState.MOUNTED else 0.28
			if world_ref != null and world_ref.has_method("spawn_footstep_dust"):
				var mdef_t: Dictionary = GameConfig.MOUNT_SKINS.get(mount_skin, GameConfig.MOUNT_SKINS["royal_chestnut"])
				var mount_col: Color = mdef_t.get("trail_color", Color(1.0, 0.84, 0.36))
				world_ref.call("spawn_footstep_dust", global_position, life_state == LifeState.MOUNTED, mount_col)
			if life_state == LifeState.HUMAN:
				var surf_sfx := get_footstep_surface_sfx()
				var step_db: float = -10.5 if surf_sfx in ["snow_crunch_step", "desert_sand_step", "footstep_water"] else (-12.5 if surf_sfx == "indoor_wood_step" else -15.0)
				AudioManager.play_sfx_3d(surf_sfx, global_position, step_db)
				if surf_sfx != "indoor_wood_step" and velocity.y > 0.25 and (global_position.y - TerrainMath.get_height(global_position.x, global_position.z)) >= 1.2:
					AudioManager.play_sfx_3d("exterior_stair_ascend", global_position, -10.5)
				played_step_sfx = true
				_snow_step_cd = 0.34
	elif life_state != LifeState.MOUNTED and is_on_floor() and horiz_speed > 1.8 and _snow_step_cd <= 0.0:
		var slow_sfx := get_footstep_surface_sfx()
		if slow_sfx == "footstep_water":
			_snow_step_cd = 0.38
			AudioManager.play_sfx_3d("footstep_water", global_position, -9.5)
			played_step_sfx = true
		elif slow_sfx == "snow_crunch_step":
			_snow_step_cd = 0.38
			AudioManager.play_sfx_3d("snow_crunch_step", global_position, -9.5)
			played_step_sfx = true
		elif slow_sfx == "desert_sand_step":
			_snow_step_cd = 0.40
			AudioManager.play_sfx_3d("desert_sand_step", global_position, -10.0)
			played_step_sfx = true
		elif slow_sfx == "indoor_wood_step" and life_state == LifeState.HUMAN:
			_snow_step_cd = 0.40
			AudioManager.play_sfx_3d("indoor_wood_step", global_position, -12.5)
			played_step_sfx = true

	var prev_yaw := _visual_pivot.rotation.y
	_visual_pivot.rotation.y = lerp_angle(prev_yaw, _visual_yaw, clampf(delta * (10.0 if life_state == LifeState.MOUNTED else (8.5 if is_gliding else 15.0)), 0.0, 1.0))
	var yaw_delta := wrapf(_visual_pivot.rotation.y - prev_yaw, -PI, PI)
	if life_state == LifeState.MOUNTED:
		var target_lean := clampf(yaw_delta * 2.2 * clampf(horiz_speed / 10.0, 0.0, 1.2), -0.14, 0.14)
		_mount_turn_lean = lerpf(_mount_turn_lean, target_lean, clampf(delta * 8.0, 0.0, 1.0))
		_visual_pivot.rotation.z = lerpf(_visual_pivot.rotation.z, 0.0, clampf(delta * 10.0, 0.0, 1.0))
	elif is_gliding and life_state == LifeState.HUMAN:
		_mount_turn_lean = lerpf(_mount_turn_lean, 0.0, clampf(delta * 10.0, 0.0, 1.0))
		var target_bank := clampf(yaw_delta * 7.5, -0.38, 0.38)
		_glider_bank_roll = lerpf(_glider_bank_roll, target_bank, clampf(delta * 8.5, 0.0, 1.0))
		_visual_pivot.rotation.z = lerpf(_visual_pivot.rotation.z, _glider_bank_roll * 0.55, clampf(delta * 8.5, 0.0, 1.0))
	else:
		_mount_turn_lean = lerpf(_mount_turn_lean, 0.0, clampf(delta * 10.0, 0.0, 1.0))
		_visual_pivot.rotation.z = lerpf(_visual_pivot.rotation.z, 0.0, clampf(delta * 10.0, 0.0, 1.0))
	if _horse_node != null and is_instance_valid(_horse_node):
		var mtrail_live := _horse_node.get_node_or_null("MountTrailFX") as GPUParticles3D
		if mtrail_live != null:
			mtrail_live.emitting = (life_state == LifeState.MOUNTED and horiz_speed > 0.85)
	_update_animations(horiz_speed > 0.45, not is_on_floor(), horiz_speed, delta)


func _get_wish_move_dir() -> Vector3:
	return Vector3.ZERO


func _wants_jump() -> bool:
	return false


func _is_jump_allowed() -> bool:
	return (not is_gliding) and (not is_ziplining) and (not is_fishing) and (life_state != LifeState.ELIMINATED)


func get_active_locomotion_step_sfx() -> String:
	return "horse_gallop" if life_state == LifeState.MOUNTED else get_footstep_surface_sfx()


func check_bush_rustle_sfx_at(pos: Vector3) -> String:
	if world_ref != null and "world_builder" in world_ref and world_ref.world_builder != null:
		var wb_b: Object = world_ref.world_builder
		if wb_b.has_method("get_bush_biome_at"):
			var b_bio: String = String(wb_b.call("get_bush_biome_at", pos, 1.35))
			if b_bio == "snow":
				return "snow_holly_crunch"
			elif not b_bio.is_empty():
				return "bush_rustle_meadow"
	return ""


func get_footstep_surface_sfx() -> String:
	if global_position.y <= GameConfig.WATER_LEVEL + 0.45:
		return "footstep_water"
	if world_ref != null and "world_builder" in world_ref and world_ref.world_builder != null:
		var wb: Object = world_ref.world_builder
		if "onsen_pool_node" in wb and is_instance_valid(wb.get("onsen_pool_node")):
			var opos: Vector3 = (wb.get("onsen_pool_node") as Node3D).global_position
			if Vector2(global_position.x - opos.x, global_position.z - opos.z).length() <= 3.6 and absf(global_position.y - opos.y) <= 1.6:
				return "footstep_water"
		if wb.has_method("is_on_viaduct_deck") and bool(wb.call("is_on_viaduct_deck", global_position)):
			return "viaduct_stone_echo"
		if wb.has_method("is_point_indoor") and bool(wb.call("is_point_indoor", global_position + Vector3(0.0, 0.35, 0.0))):
			return "indoor_wood_step"
		if wb.has_method("get_river_bridge_kind_at"):
			var bkind: String = String(wb.call("get_river_bridge_kind_at", global_position, 0.4))
			if bkind == "wood":
				return "bridge_plank_step"
			elif bkind == "stone":
				return "footstep_stone"
		elif wb.has_method("_fwb"):
			var fwb_ref: Object = wb.call("_fwb")
			if fwb_ref != null and fwb_ref.has_method("is_near_river_bridge") and bool(fwb_ref.call("is_near_river_bridge", global_position.x, global_position.z, 0.4, 0.0)):
				return "bridge_plank_step"
	if TerrainMath.get_snow_weight(global_position.x, global_position.z) > 0.55:
		return "snow_crunch_step"
	if TerrainMath.get_desert_weight(global_position.x, global_position.z) > 0.55:
		return "desert_sand_step"
	if TerrainMath.get_road_weight(global_position.x, global_position.z) > 0.35:
		return "footstep_stone"
	return "footstep_grass"


func _refresh_chicken_clutch_aura() -> void:
	var active_now: bool = (life_state == LifeState.CHICKEN and is_chicken_clutch)
	if not active_now:
		if _chicken_clutch_aura != null and is_instance_valid(_chicken_clutch_aura):
			_chicken_clutch_aura.visible = false
		return
	if not is_inside_tree():
		return
	if _chicken_clutch_aura == null or not is_instance_valid(_chicken_clutch_aura):
		_chicken_clutch_aura = MeshInstance3D.new()
		_chicken_clutch_aura.name = "ChickenClutchAura"
		var tm := TorusMesh.new()
		tm.inner_radius = 0.56
		tm.outer_radius = 0.72
		tm.rings = 22
		tm.ring_segments = 8
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(1.0, 0.78, 0.22, 0.88)
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.68, 0.14)
		mat.emission_energy_multiplier = 2.6
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = mat
		_chicken_clutch_aura.mesh = tm
		_chicken_clutch_aura.material_override = mat
		_chicken_clutch_aura.position = Vector3(0.0, 0.08, 0.0)
		_chicken_clutch_aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_chicken_clutch_aura)
	_chicken_clutch_aura.visible = true


func _execute_grounded_jump() -> void:
	var weather_jmp: float = 1.0
	if world_ref != null and world_ref.has_method("get_weather_jump_mult"):
		weather_jmp = float(world_ref.call("get_weather_jump_mult"))
	var autumn_jmp: float = 1.15 if (island_blessing_id == "autumn_gale" and island_blessing_timer > 0.0) else 1.0
	var mod_jmp: float = GameConfig.get_realm_modifier_float("jump_mult", 1.0)
	velocity.y = JUMP_SPEED * (1.12 if life_state == LifeState.MOUNTED else 1.0) * weather_jmp * autumn_jmp * mod_jmp
	if mod_jmp > 1.05:
		AudioManager.play_sfx_3d("sky_leap_whoosh", global_position, -4.5)
	_coyote_timer = 0.0
	_jump_buffer_timer = 0.0
	_air_max_fall_speed = 0.0
	if life_state == LifeState.HUMAN and ("wings" in back_acc_id or back_acc_id == "starlight_mantle"):
		AudioManager.play_sfx_3d("wing_flap", global_position, -7.0)
	elif life_state == LifeState.MOUNTED:
		var mdef_j: Dictionary = GameConfig.MOUNT_SKINS.get(mount_skin, {})
		if bool(mdef_j.get("use_wings", false)):
			AudioManager.play_sfx_3d("pegasus_wing", global_position, -4.5)


func _on_heavy_landing(fall_speed: float) -> void:
	_heavy_landing_count += 1
	var intensity: float = clampf((fall_speed - HEAVY_LANDING_SPEED_THRESHOLD) / 12.0, 0.0, 1.0)
	AudioManager.play_sfx_3d("heavy_landing_thud", global_position, lerpf(-4.5, -1.5, intensity))
	_spawn_landing_dust_vfx(global_position, intensity)


func _spawn_landing_dust_vfx(pos: Vector3, intensity: float = 0.5) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root: Node3D = Node3D.new()
	fx_root.name = "HeavyLandingDustFX"
	fx_root.position = pos + Vector3(0.0, 0.14, 0.0)
	var dust_nodes: Array[MeshInstance3D] = []
	var dust_mats: Array[StandardMaterial3D] = []
	var dust_ends: Array[Vector3] = []
	var mote_count: int = 6
	var base_rad: float = lerpf(0.11, 0.17, clampf(intensity, 0.0, 1.0))
	for i in range(mote_count):
		var ang: float = (TAU * float(i)) / float(mote_count) + randf_range(-0.18, 0.18)
		var sm: SphereMesh = SphereMesh.new()
		sm.radius = base_rad
		sm.height = base_rad * 2.0
		sm.radial_segments = 8
		sm.rings = 5
		var mat: StandardMaterial3D = StandardMaterial3D.new()
		mat.albedo_color = Color(0.92, 0.88, 0.76, 0.74)
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = mat
		var mi: MeshInstance3D = MeshInstance3D.new()
		mi.name = "LandingDustMote_%d" % i
		mi.mesh = sm
		mi.material_override = mat
		mi.position = Vector3(cos(ang) * 0.28, 0.02, sin(ang) * 0.28)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		var spread: float = lerpf(0.75, 1.35, clampf(intensity, 0.0, 1.0))
		dust_nodes.append(mi)
		dust_mats.append(mat)
		dust_ends.append(Vector3(cos(ang) * spread, randf_range(0.22, 0.48), sin(ang) * spread))
	host_parent.add_child(fx_root)
	var tw: Tween = fx_root.create_tween()
	tw.set_parallel(true)
	for i in range(dust_nodes.size()):
		tw.tween_property(dust_nodes[i], "position", dust_ends[i], 0.40).set_ease(Tween.EASE_OUT)
		tw.tween_property(dust_nodes[i], "scale", Vector3.ONE * 1.65, 0.40).set_ease(Tween.EASE_OUT)
		tw.tween_property(dust_mats[i], "albedo_color:a", 0.0, 0.40)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func _wants_mount_walk() -> bool:
	return false


func _on_heroic_leap_landed() -> void:
	var pos := global_position
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_notify_leap_slam.rpc_id(1, pos)
	else:
		_execute_leap_slam_authority(pos)


func _execute_leap_slam_authority(pos: Vector3) -> void:
	_pending_damage_source = "Heroic Leap"
	if world_ref != null and world_ref.has_method("trigger_aoe_damage"):
		world_ref.call("trigger_aoe_damage", entity_id, team_id, pos, 5.5, 185.0 * get_duo_resonance_dmg_mult(), 12.0, Color(0.96, 0.64, 0.24))
	_pending_damage_source = ""
	# Round 36 Warrior Frontline Surge & Round 66 Gale Prime: Heroic Leap landing restores Armor & primes Gale!
	var slammed_foes := 0
	if world_ref != null and "combatants" in world_ref:
		for other in world_ref.combatants.values():
			if is_instance_valid(other) and other != self and other.team_id != team_id and other.life_state != LifeState.ELIMINATED:
				var d_leap: float = other.global_position.distance_to(pos)
				if d_leap <= 5.5 and not _in_elemental_reaction:
					other.apply_elemental_prime("gale", entity_id, ELEMENTAL_PRIME_DEFAULT_DURATION)
				if d_leap <= 6.0:
					slammed_foes += 1
	if class_id == "warrior" and slammed_foes > 0 and life_state != LifeState.ELIMINATED:
		var gain_a := minf(270.0, float(slammed_foes) * 90.0)
		var prev_a := armor
		armor = minf(max_armor, armor + gain_a)
		var actual_gain := int(round(armor - prev_a))
		if actual_gain > 0:
			AudioManager.play_sfx_3d("warrior_slam_shield", pos, -2.5)
			if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
				world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🛡️ Heroic Slam restored +%d Armor!", "🛡️ พุ่งกระแทกฟื้นเกราะ +%d!") % actual_gain, Color(0.42, 0.90, 1.0))
			emit_signal("stats_changed", self)
	if world_ref != null and world_ref.has_method("spawn_aoe_ring_all"):
		world_ref.call("spawn_aoe_ring_all", pos + Vector3(0.0, 0.12, 0.0), Color(0.96, 0.64, 0.24), 5.5)
	if world_ref != null and world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", "warrior", "leap_land", pos, Vector3.UP)


func apply_shrine_blessing_authority() -> void:
	if life_state == LifeState.ELIMINATED:
		return
	apply_island_blessing("meadow_renewal", 20.0)
	sync_inventory_now()


func apply_wind_boost_authority() -> void:
	if life_state == LifeState.ELIMINATED:
		return
	gale_haste_timer = maxf(gale_haste_timer, 5.5)


func _play_human_clip(candidates: Array, blend: float = 0.12) -> void:
	if _human_anim == null:
		return
	for clip in candidates:
		if _human_anim.has_animation(clip):
			if _human_anim.current_animation != clip:
				_human_anim.play(clip, blend)
			return


func _get_weapon_anim_suffix() -> String:
	match get_weapon_class():
		"mage":
			return "Staff"
		"assassin":
			return "Rifle"
		"hunter":
			return "Bow"
		_:
			return "Axe"


func _update_procedural_weapon_pose() -> void:
	if life_state != LifeState.HUMAN or _human_node == null or not is_instance_valid(_human_node):
		return
	var wa := _human_node.find_child("WeaponAttachment", true, false) as BoneAttachment3D
	if wa == null or wa.get_child_count() == 0:
		return
	var w_nd := wa.get_child(0) as Node3D
	if w_nd == null or w_nd.name in ["RarityAuraOrb", "RarityAuraLight", "MuzzlePoint"]:
		return
	if wa.has_meta("w_pos") and wa.has_meta("w_rot"):
		var base_p: Vector3 = wa.get_meta("w_pos")
		var base_r: Vector3 = wa.get_meta("w_rot")
		if _weapon_recoil > 0.005:
			var r := _weapon_recoil
			match get_weapon_class():
				"assassin":
					w_nd.position = base_p + Vector3(0.0, 0.014 * r, -0.065 * r)
					w_nd.rotation_degrees = base_r + Vector3(-6.5 * r, 0.0, 0.0)
				"warrior":
					var sw := sin(r * PI)
					w_nd.position = base_p + Vector3(-0.015 * sw, -0.025 * sw, 0.048 * sw)
					w_nd.rotation_degrees = base_r + Vector3(18.0 * sw, 6.0 * sw, -9.0 * sw)
				"hunter":
					w_nd.position = base_p + Vector3(0.0, 0.008 * r, -0.036 * r)
					w_nd.rotation_degrees = base_r + Vector3(-4.0 * r, 0.0, 0.0)
				_:
					# Mage staff surge kick
					w_nd.position = base_p + Vector3(0.0, 0.026 * r, -0.024 * r)
					w_nd.rotation_degrees = base_r + Vector3(-6.0 * r, 0.0, 2.5 * r)
		else:
			w_nd.position = base_p
			w_nd.rotation_degrees = base_r
	if get_weapon_class() == "hunter":
		SkinApplier.set_bow_arrow_visible(_human_node, _attack_anim_timer > 0.08 or is_ads)


func _find_first_bone(sk: Skeleton3D, names: Array) -> int:
	for nm in names:
		var idx := sk.find_bone(String(nm))
		if idx >= 0:
			return idx
	return -1


func _cache_upper_body_bones() -> void:
	_b_spine2 = -1
	_b_spine3 = -1
	_b_uarm_r = -1
	_b_larm_r = -1
	_b_uarm_l = -1
	_b_larm_l = -1
	_b_head = -1
	_bone_overlay_applied.clear()
	_bone_pose_after_overlay.clear()
	if _human_skeleton == null or not is_instance_valid(_human_skeleton):
		return
	_b_spine2 = _find_first_bone(_human_skeleton, ["spine_02", "Spine2", "Spine1", "Torso"])
	_b_spine3 = _find_first_bone(_human_skeleton, ["spine_03", "Chest", "Spine2"])
	_b_uarm_r = _find_first_bone(_human_skeleton, ["upperarm_r", "UpperArm.R", "RightArm"])
	_b_larm_r = _find_first_bone(_human_skeleton, ["lowerarm_r", "LowerArm.R", "RightForeArm"])
	_b_uarm_l = _find_first_bone(_human_skeleton, ["upperarm_l", "UpperArm.L", "LeftArm"])
	_b_larm_l = _find_first_bone(_human_skeleton, ["lowerarm_l", "LowerArm.L", "LeftForeArm"])
	_b_head = _find_first_bone(_human_skeleton, ["head", "Head", "HEAD"])


func _apply_bone_overlay_safe(bidx: int, overlay_euler: Vector3, weight: float) -> void:
	if bidx < 0 or _human_skeleton == null or not is_instance_valid(_human_skeleton):
		return
	var cur_q: Quaternion = _human_skeleton.get_bone_pose_rotation(bidx)
	var base_q: Quaternion = cur_q
	if _bone_pose_after_overlay.has(bidx) and _bone_overlay_applied.has(bidx):
		var prev_after: Quaternion = _bone_pose_after_overlay[bidx]
		if cur_q.is_equal_approx(prev_after):
			var prev_ov: Quaternion = _bone_overlay_applied[bidx]
			base_q = (cur_q * prev_ov.inverse()).normalized()
	var target_ov: Quaternion = Quaternion.IDENTITY
	if weight > 0.001 and overlay_euler.length_squared() > 0.000001:
		target_ov = Quaternion.from_euler(overlay_euler * weight).normalized()
	var final_q: Quaternion = (base_q * target_ov).normalized()
	_human_skeleton.set_bone_pose_rotation(bidx, final_q)
	if target_ov.is_equal_approx(Quaternion.IDENTITY):
		_bone_overlay_applied.erase(bidx)
		_bone_pose_after_overlay.erase(bidx)
	else:
		_bone_overlay_applied[bidx] = target_ov
		_bone_pose_after_overlay[bidx] = final_q


func is_swim_visual() -> bool:
	return life_state == LifeState.HUMAN and not is_gliding and not is_ziplining and (GameConfig.WATER_LEVEL - global_position.y) >= 0.40


func _update_swim_body(delta: float) -> void:
	var swim_on := is_swim_visual() and _ultimate_pose_timer <= 0.0
	_swim_w = move_toward(_swim_w, 1.0 if swim_on else 0.0, delta * 4.0)
	var moving := Vector2(velocity.x, velocity.z).length() > 0.8
	_swim_move_w = move_toward(_swim_move_w, 1.0 if moving else 0.0, delta * 3.0)
	if _swim_w <= 0.0:
		if _human_node != null and is_instance_valid(_human_node) and absf(_human_node.rotation.x) > 0.0001:
			_human_node.rotation.x = 0.0
			_human_node.position.z = 0.0
		return
	_swim_phase = fmod(_swim_phase + delta * lerpf(TAU * 0.55, TAU * 0.85, _swim_move_w), TAU * 64.0)
	if _human_node != null and is_instance_valid(_human_node) and life_state == LifeState.HUMAN:
		var mw := _swim_move_w * _swim_w
		_human_node.rotation.x = SWIM_BODY_PITCH * mw
		# lift + pull back so the tipped body floats at the surface instead of diving head-first
		# treading: sink to shoulder depth; crawling: lift + pull back so the flat body lies at the surface
		_human_node.position.y = (lerpf(-0.68, 0.20, _swim_move_w) + 0.05 * sin(_swim_phase * 2.0) * (1.0 - _swim_move_w)) * _swim_w
		_human_node.position.z = -0.85 * mw


func _apply_upper_body_procedural_pose(delta: float) -> void:
	if _human_skeleton == null or not is_instance_valid(_human_skeleton):
		return
	_update_swim_body(delta)
	var want_ult := (life_state == LifeState.HUMAN and _ultimate_pose_timer > 0.0)
	var want_blend := (life_state == LifeState.HUMAN and (_is_upper_body_blending or is_ads or want_ult))
	var target_w := 1.0 if want_blend else 0.0
	_upper_body_blend_weight = lerpf(_upper_body_blend_weight, target_w, clampf(delta * 14.0, 0.0, 1.0))

	var sp2_e := Vector3.ZERO
	var sp3_e := Vector3.ZERO
	var uar_e := Vector3.ZERO
	var lar_e := Vector3.ZERO
	var ual_e := Vector3.ZERO
	var lal_e := Vector3.ZERO
	var head_e := Vector3.ZERO

	if want_ult:
		var u_t := 1.0 - clampf(_ultimate_pose_timer / maxf(0.05, _ultimate_pose_dur), 0.0, 1.0)
		var u_env := sin(u_t * PI)
		match _ultimate_pose_class:
			"warrior":
				# Earthshatter Slam: overhead wind-up (0..0.35) -> heavy downward slam (0.35..1.0)
				if u_t < 0.35:
					var w_up := sin((u_t / 0.35) * PI * 0.5)
					sp2_e = Vector3(-0.22 * w_up, 0.0, 0.0)
					sp3_e = Vector3(-0.28 * w_up, 0.16 * w_up, 0.0)
					uar_e = Vector3(-1.35 * w_up, 0.18 * w_up, -0.35 * w_up)
					ual_e = Vector3(-1.20 * w_up, -0.18 * w_up, 0.35 * w_up)
				else:
					var slam_t := clampf((u_t - 0.35) / 0.65, 0.0, 1.0)
					var slam_e := sin(slam_t * PI)
					sp2_e = Vector3(0.30 * slam_e, 0.0, 0.0)
					sp3_e = Vector3(0.42 * slam_e, -0.22 * slam_e, 0.0)
					uar_e = Vector3(0.75 * slam_e, -0.25 * slam_e, 0.25 * slam_e)
					lar_e = Vector3(-0.28 * slam_e, 0.0, 0.0)
					ual_e = Vector3(0.62 * slam_e, 0.20 * slam_e, -0.20 * slam_e)
			"mage":
				# Arcane Levitation Nova: serene hover, arms spread wide skyward
				if _human_node != null and is_instance_valid(_human_node):
					_human_node.position.y = 0.44 * u_env
				sp2_e = Vector3(-0.16 * u_env, 0.0, 0.0)
				sp3_e = Vector3(-0.22 * u_env, sin(u_t * TAU) * 0.14, 0.0)
				uar_e = Vector3(-0.85 * u_env, -0.45 * u_env, -0.78 * u_env)
				lar_e = Vector3(-0.25 * u_env, 0.0, -0.20 * u_env)
				ual_e = Vector3(-0.85 * u_env, 0.45 * u_env, 0.78 * u_env)
				lal_e = Vector3(-0.25 * u_env, 0.0, 0.20 * u_env)
				head_e = Vector3(-0.20 * u_env, 0.0, 0.0)
			"hunter":
				# Skyward Volley: archer leans back firing high-arc crescent storm
				sp2_e = Vector3(-0.24 * u_env, -0.18 * u_env, 0.0)
				sp3_e = Vector3(-0.32 * u_env, -0.26 * u_env, 0.0)
				ual_e = Vector3(-0.78 * u_env, 0.24 * u_env, 0.16 * u_env)
				uar_e = Vector3(-0.62 * u_env, -0.42 * u_env, -0.24 * u_env)
				lar_e = Vector3(-0.58 * u_env, 0.0, 0.0)
				head_e = Vector3(-0.22 * u_env, 0.18 * u_env, 0.0)
			"assassin":
				# Shadow Flurry: low predator crouch with rapid twin-slash torso spin
				var flurry := sin(u_t * TAU * 2.0) * u_env
				sp2_e = Vector3(0.24 * u_env, flurry * 0.34, 0.0)
				sp3_e = Vector3(0.32 * u_env, flurry * 0.52, flurry * 0.12)
				uar_e = Vector3(-0.48 * u_env, flurry * 0.65, -0.52 * u_env)
				lar_e = Vector3(-0.45 * u_env, 0.0, 0.0)
				ual_e = Vector3(-0.44 * u_env, -flurry * 0.65, 0.52 * u_env)
				lal_e = Vector3(-0.45 * u_env, 0.0, 0.0)
	else:
		if _swim_w <= 0.0 and life_state == LifeState.HUMAN and _human_node != null and is_instance_valid(_human_node) and absf(_human_node.position.y) > 0.001:
			_human_node.position.y = lerpf(_human_node.position.y, 0.0, clampf(delta * 12.0, 0.0, 1.0))
		if _swim_w > 0.01:
			var ph := _swim_phase
			var mv := _swim_move_w
			# front crawl: each arm reaches overhead, pulls under the chest to the hip, recovers out to the side
			var cr := Vector3(-1.3 - 1.5 * cos(ph), 0.0, -0.55 * maxf(0.0, sin(ph)))
			var cl := Vector3(-1.3 - 1.5 * cos(ph + PI), 0.0, 0.55 * maxf(0.0, sin(ph + PI)))
			# treading water: arms out to the sides, sculling back and forth
			var tr := Vector3(-0.55, 0.25 * sin(ph * 2.0), -0.75)
			var tl := Vector3(-0.55, -0.25 * sin(ph * 2.0), 0.75)
			uar_e = tr.lerp(cr, mv)
			ual_e = tl.lerp(cl, mv)
			lar_e = Vector3(-0.55, 0.0, 0.0).lerp(Vector3(-0.85 * maxf(0.0, sin(ph)), 0.0, 0.0), mv)
			lal_e = Vector3(-0.55, 0.0, 0.0).lerp(Vector3(-0.85 * maxf(0.0, sin(ph + PI)), 0.0, 0.0), mv)
			sp2_e = Vector3(0.0, 0.22 * sin(ph) * mv, 0.0)
			sp3_e = Vector3(0.0, 0.28 * sin(ph) * mv, 0.0)
			# swimmer keeps the face forward/up out of the water; breathing turn every stroke
			head_e = Vector3(-0.55 * mv - 0.12 * (1.0 - mv), 0.30 * sin(ph) * mv, 0.0)
		elif life_state == LifeState.HUMAN and is_gliding and _glider_unfurl_t > 0.05:
			var gf := clampf(_glider_unfurl_t, 0.0, 1.0)
			if _uses_cosmetic_wing_glider():
				sp2_e = Vector3(0.18 * gf, 0.0, _glider_bank_roll * 0.25)
				sp3_e = Vector3(0.22 * gf, 0.0, _glider_bank_roll * 0.35)
				uar_e = Vector3(-0.35 * gf, -0.25 * gf, -0.82 * gf)
				ual_e = Vector3(-0.35 * gf, 0.25 * gf, 0.82 * gf)
				head_e = Vector3(-0.18 * gf, 0.0, 0.0)
			else:
				sp2_e = Vector3(0.12 * gf, 0.0, _glider_bank_roll * 0.22)
				sp3_e = Vector3(0.16 * gf, 0.0, _glider_bank_roll * 0.28)
				uar_e = Vector3(-1.32 * gf, 0.12 * gf, -0.24 * gf)
				lar_e = Vector3(-0.26 * gf, 0.0, 0.0)
				ual_e = Vector3(-1.32 * gf, -0.12 * gf, 0.24 * gf)
				lal_e = Vector3(-0.26 * gf, 0.0, 0.0)
				head_e = Vector3(-0.16 * gf, 0.0, 0.0)
		elif _upper_body_blend_weight > 0.005:
			var aim_p := clampf(_aim_pitch, -0.42, 0.42)
			var vis_y := _visual_pivot.rotation.y if _visual_pivot != null else _visual_yaw
			var aim_twist := clampf(wrapf((_aim_yaw + PI) - vis_y, -PI, PI), -0.52, 0.52)
			var kick := _upper_body_recoil_kick
			var swing := sin(clampf(_upper_body_swing_phase, 0.0, 1.0) * PI)
			sp2_e = Vector3(-aim_p * 0.24, aim_twist * 0.42, 0.0)
			sp3_e = Vector3(-aim_p * 0.36 - kick * 0.12, aim_twist * 0.58, 0.0)
			head_e = Vector3(-aim_p * 0.26, aim_twist * 0.22, 0.0)
			match get_weapon_class():
				"warrior":
					sp3_e.y += 0.38 * swing
					uar_e = Vector3(-0.78 * swing - 0.18 * kick, 0.46 * swing, -0.34 * swing)
					lar_e = Vector3(-0.42 * swing, 0.0, -0.18 * swing)
				"assassin":
					var ads_brace := -0.24 if is_ads else -0.12
					uar_e = Vector3(ads_brace - 0.34 * kick, -0.16, 0.08 * kick)
					lar_e = Vector3(-0.24 - 0.26 * kick, 0.0, 0.0)
					ual_e = Vector3(-0.18 - 0.16 * kick, 0.22, 0.0)
				"hunter":
					var bow_raise := -0.24 if is_ads else -0.14
					ual_e = Vector3(bow_raise - 0.18 * kick, 0.20, 0.0)
					uar_e = Vector3(-0.34 * swing - 0.22 * kick, -0.30 * swing, 0.18 * kick)
					lar_e = Vector3(-0.44 * swing, 0.0, 0.0)
				_:
					# Mage staff forward thrust + arcane recoil pulse
					uar_e = Vector3(-0.44 * swing - 0.20 * kick, 0.14 * swing, 0.10 * kick)
					lar_e = Vector3(-0.32 * swing, 0.0, 0.0)

	var eff_w := 1.0 if want_ult else _swim_w if _swim_w > 0.01 else (clampf(_glider_unfurl_t, 0.0, 1.0) if (life_state == LifeState.HUMAN and is_gliding and _glider_unfurl_t > 0.05) else _upper_body_blend_weight)
	_apply_bone_overlay_safe(_b_spine2, sp2_e, eff_w)
	_apply_bone_overlay_safe(_b_spine3, sp3_e, eff_w)
	_apply_bone_overlay_safe(_b_uarm_r, uar_e, eff_w)
	_apply_bone_overlay_safe(_b_larm_r, lar_e, eff_w)
	_apply_bone_overlay_safe(_b_uarm_l, ual_e, eff_w)
	_apply_bone_overlay_safe(_b_larm_l, lal_e, eff_w)
	_apply_bone_overlay_safe(_b_head, head_e, eff_w)


func update_mount_gait_for_speed(horiz_speed: float, is_air: bool, delta: float = 0.016) -> String:
	var hclip := "AnimalArmature|Idle"
	var spd_scale := 1.0
	var blend_t := 0.18
	var bob_amp := 0.0
	var bob_freq := 0.0

	if is_air:
		hclip = "AnimalArmature|Gallop_Jump"
		spd_scale = 1.0
		blend_t = 0.12
	elif horiz_speed < 0.35:
		hclip = "AnimalArmature|Idle"
		spd_scale = 1.0
		blend_t = 0.22
	elif horiz_speed < 6.2:
		# Smooth slow-to-brisk 4-beat pony Walk!
		hclip = "AnimalArmature|Walk"
		spd_scale = clampf(horiz_speed / 3.8, 0.58, 1.48)
		blend_t = 0.18
		bob_amp = 0.018
		bob_freq = TAU * (spd_scale / 1.33) * 2.0
	elif horiz_speed < 11.2:
		# Lively 2-beat diagonal pony Trot!
		hclip = "AnimalArmature|Trot"
		if _horse_anim != null and not _horse_anim.has_animation(hclip):
			hclip = "AnimalArmature|Walk"
		spd_scale = clampf(horiz_speed / 8.2, 0.82, 1.38)
		blend_t = 0.16
		bob_amp = 0.032
		bob_freq = TAU * (spd_scale / 0.92) * 2.0
	else:
		# Full energetic 3-beat rotary Gallop!
		hclip = "AnimalArmature|Gallop"
		spd_scale = clampf(horiz_speed / 13.5, 0.92, 1.65)
		blend_t = 0.15
		bob_amp = 0.044
		bob_freq = TAU * (spd_scale / 0.67)

	var spur_gait_mult: float = 1.38 if (life_state == LifeState.MOUNTED and mount_spur_timer > 0.0) else 1.0
	_mount_gait_clip = hclip
	if _horse_anim != null:
		if _horse_anim.has_animation(hclip):
			if _horse_anim.current_animation != hclip:
				_horse_anim.play(hclip, blend_t)
			_horse_anim.speed_scale = spd_scale * spur_gait_mult
	if _horse_node != null and is_instance_valid(_horse_node):
		_horse_node.rotation.z = _mount_turn_lean
	if _human_node != null and is_instance_valid(_human_node) and life_state == LifeState.MOUNTED:
		if bob_amp > 0.001:
			_mount_gait_phase = fmod(_mount_gait_phase + delta * bob_freq * spur_gait_mult, TAU)
			_human_node.position.y = 0.70 + absf(sin(_mount_gait_phase)) * bob_amp
		else:
			_human_node.position.y = lerpf(_human_node.position.y, 0.70, clampf(delta * 10.0, 0.0, 1.0))
	return hclip


func _update_animations(is_moving: bool, is_air: bool, horiz_speed: float = 0.0, delta: float = 0.016) -> void:
	var w_suf := _get_weapon_anim_suffix()
	match life_state:
		LifeState.HUMAN:
			if _human_anim == null:
				return
			if _emote_timer > 0.0 or _ultimate_pose_timer > 0.0:
				_is_upper_body_blending = false
				return
			var moving_shoot := (horiz_speed > 0.4 or is_moving) and (_attack_anim_timer > 0.0 or is_ads)
			if moving_shoot:
				# Eliminate running-while-shooting ice-skating: keep lower-body Run clip playing while procedural upper-body skeleton pose overlays aim/recoil!
				_is_upper_body_blending = true
				if is_air:
					_play_human_clip(["Jump_Idle", "HumanArmature|Jump"], 0.10)
				else:
					_play_human_clip(["Run_" + w_suf, "Running_A", "HumanArmature|Run"], 0.10)
				return
			_is_upper_body_blending = false
			if _attack_anim_timer > 0.0:
				return
			if is_swim_visual():
				# legs: run clip reads as a flutter kick once the body is tipped horizontal
				_play_human_clip(["Running_A", "Run_" + w_suf, "HumanArmature|Run"] if is_moving else ["Idle", "Idle_" + w_suf, "HumanArmature|Idle"], 0.18)
			elif is_air:
				_play_human_clip(["Jump_Idle", "HumanArmature|Jump"], 0.12)
			elif is_moving:
				_play_human_clip(["Run_" + w_suf, "Running_A", "HumanArmature|Run"], 0.10)
			else:
				_play_human_clip(["Idle_" + w_suf, "Idle", "HumanArmature|Idle"], 0.12)
		LifeState.MOUNTED:
			_is_upper_body_blending = false
			_play_human_clip(["Sit_Chair_Idle", "HumanArmature|Idle"], 0.12)
			var eff_spd := horiz_speed if horiz_speed > 0.01 else (12.0 if is_moving else 0.0)
			update_mount_gait_for_speed(eff_spd, is_air, delta)
		LifeState.CHICKEN:
			_is_upper_body_blending = false
			if _chicken_anim == null:
				return
			if _emote_timer > 0.0:
				return
			var cclip := "Jump" if (is_air or _chicken_dash_timer > 0.0) else ("Run" if is_moving else "Idle")
			if _chicken_anim.has_animation(cclip) and _chicken_anim.current_animation != cclip:
				_chicken_anim.play(cclip, 0.10)


func _refresh_state_visuals() -> void:
	visible = life_state != LifeState.ELIMINATED
	var defer_far_rig: bool = is_bot and (_bot_lod_ultradist or (world_ref != null and "local_player" in world_ref and is_instance_valid(world_ref.local_player) and global_position.distance_squared_to((world_ref.local_player as Node3D).global_position) > 8100.0))
	if life_state == LifeState.MOUNTED and _horse_node == null and not defer_far_rig:
		_ensure_horse_visual_built()
	if life_state == LifeState.CHICKEN and _chicken_node == null and not defer_far_rig:
		_ensure_chicken_visual_built()
	if _col_shape != null:
		_col_shape.disabled = (life_state == LifeState.ELIMINATED)
	if _human_node != null:
		_human_node.visible = (life_state == LifeState.HUMAN or life_state == LifeState.MOUNTED)
		_human_node.position = Vector3(0.0, 0.70, -0.02) if life_state == LifeState.MOUNTED else Vector3.ZERO
	if _human_anim != null and not (life_state == LifeState.HUMAN or life_state == LifeState.MOUNTED):
		_human_anim.stop()
	if _horse_node != null:
		_horse_node.visible = (life_state == LifeState.MOUNTED)
		var mtrail := _horse_node.get_node_or_null("MountTrailFX") as GPUParticles3D
		if mtrail != null:
			mtrail.emitting = (life_state == LifeState.MOUNTED and Vector2(velocity.x, velocity.z).length() > 0.85)
	if _horse_anim != null and life_state != LifeState.MOUNTED:
		_horse_anim.stop()
	if _chicken_node != null:
		_chicken_node.visible = (life_state == LifeState.CHICKEN)
	if _chicken_anim != null and life_state != LifeState.CHICKEN:
		_chicken_anim.stop()
	if life_state != LifeState.CHICKEN:
		is_chicken_clutch = false
	if is_local_player and AudioManager != null and AudioManager.has_method("set_chicken_loop"):
		AudioManager.call("set_chicken_loop", life_state == LifeState.CHICKEN)
	_refresh_chicken_clutch_aura()
	if life_state != LifeState.MOUNTED:
		mount_spur_timer = 0.0
		_mount_spur_vfx_cd = 0.0
		is_mount_on_road = false
		_mount_road_dust_cd = 0.0
	if life_state != LifeState.HUMAN and is_gliding:
		is_gliding = false
		_glider_updraft_grace = 0.0
	if life_state != LifeState.HUMAN and is_fishing:
		cancel_fishing(true)
	if life_state != LifeState.HUMAN and is_ziplining:
		is_ziplining = false
		zipline_route_idx = -1
		if _zipline_trolley_node != null and is_instance_valid(_zipline_trolley_node):
			_zipline_trolley_node.visible = false
	if _glider_visual_node != null and is_instance_valid(_glider_visual_node) and life_state != LifeState.HUMAN:
		_glider_visual_node.visible = false

	if _capsule != null and _col_shape != null:
		match life_state:
			LifeState.CHICKEN:
				_capsule.radius = 0.38
				_capsule.height = 1.05
			LifeState.MOUNTED:
				_capsule.radius = 0.56
				_capsule.height = 2.25
			_:
				_capsule.radius = 0.46
				_capsule.height = CROUCH_CAPSULE_HEIGHT if is_low_profile() else STAND_CAPSULE_HEIGHT
		_col_shape.position.y = _capsule.height * 0.5

	if _overhead_root != null:
		_overhead_root.position.y = 1.45 if life_state == LifeState.CHICKEN else (3.15 if life_state == LifeState.MOUNTED else 2.45)

	emit_signal("state_changed", self)
	emit_signal("stats_changed", self)


func _refresh_chicken_bruise_visuals(bruise_level: int, seed_val: int, extra_hits: int) -> void:
	if _chicken_node == null or not is_instance_valid(_chicken_node):
		return
	var new_zones := SkinApplier.apply_chicken_bruises(_chicken_node, chicken_skin, bruise_level, seed_val, _chicken_prev_bruise_zones, extra_hits)
	if bruise_level <= 0:
		_chicken_dizzy_node = null
		return
	if not new_zones.is_empty():
		_chicken_prev_bruise_zones = new_zones
	_chicken_dizzy_node = _chicken_node.find_child("DizzyOrbit", true, false) as Node3D


func _update_overhead_bars() -> void:
	if is_local_player or _overhead_root == null:
		return
	var hp_ratio := clampf((chicken_hp / CHICKEN_MAX_HP) if life_state == LifeState.CHICKEN else (hp / max_hp), 0.0, 1.0)
	var arm_ratio := 0.0 if life_state == LifeState.CHICKEN else clampf(armor / max_armor, 0.0, 1.0)
	if _hp_bar_fill != null:
		_hp_bar_fill.scale.x = maxf(0.001, hp_ratio)
		_hp_bar_fill.material_override = _get_shared_bar_mat(Color(1.0, 0.65, 0.12) if life_state == LifeState.CHICKEN else Color(0.22, 0.90, 0.36))
	if _armor_bar_fill != null:
		_armor_bar_fill.visible = (life_state != LifeState.CHICKEN)
		_armor_bar_fill.scale.x = maxf(0.001, arm_ratio)
	if _name_label != null:
		var base_txt := "%s (CHICKEN %.0fs)" % [display_name, maxf(0.0, chicken_timer)] if life_state == LifeState.CHICKEN else display_name
		if world_ref != null and "local_player" in world_ref and is_instance_valid(world_ref.local_player):
			var lp: Combatant = world_ref.local_player
			if lp != self and lp.team_id == team_id:
				var d_m := int(round(global_position.distance_to(lp.global_position)))
				base_txt = "%s • %dm" % [base_txt, d_m]
		_name_label.text = base_txt


# --- ACTIONS (called locally by player/bot, routed via Host when networked) ---

func _apply_weapon_spread(dir: Vector3) -> Vector3:
	var spread_deg := get_fire_spread_deg()
	if spread_deg <= 0.001:
		return dir
	var max_rad := deg_to_rad(spread_deg)
	var up_ref := Vector3.UP if absf(dir.dot(Vector3.UP)) < 0.96 else Vector3.RIGHT
	var right_v := dir.cross(up_ref).normalized()
	var up_v := right_v.cross(dir).normalized()
	var theta := randf_range(0.0, TAU)
	var r := sqrt(randf()) * max_rad
	return (dir + right_v * (cos(theta) * r) + up_v * (sin(theta) * r)).normalized()


func _trigger_local_camera_recoil(scale_mult: float = 1.0) -> void:
	if not is_local_player or not has_method("add_camera_recoil"):
		return
	var ads_scale := 0.72 if is_ads else 1.0
	var p_deg := 1.2
	var y_deg := 0.0
	match get_weapon_class():
		"assassin":
			p_deg = 2.65
			y_deg = randf_range(-0.55, 0.55)
		"warrior":
			p_deg = 1.55
			y_deg = randf_range(-0.90, 0.90)
		"hunter":
			p_deg = 1.20
			y_deg = randf_range(-0.42, 0.42)
		_:
			p_deg = 0.80
			y_deg = randf_range(-0.36, 0.36)
	call("add_camera_recoil", p_deg * ads_scale * scale_mult, y_deg * ads_scale * scale_mult)


func _play_attack_or_upper_blend(clips: Array, hold_sec: float = 0.36) -> void:
	_upper_body_recoil_kick = 1.0
	_upper_body_swing_phase = 1.0
	var horiz_spd := Vector2(velocity.x, velocity.z).length()
	if life_state == LifeState.HUMAN and horiz_spd > 0.4 and _ultimate_pose_timer <= 0.0 and _emote_timer <= 0.0:
		_attack_anim_timer = hold_sec
		_is_upper_body_blending = true
		var w_suf := _get_weapon_anim_suffix()
		if is_on_floor() or absf(velocity.y) < 0.25:
			_play_human_clip(["Run_" + w_suf, "Running_A", "HumanArmature|Run"], 0.10)
		else:
			_play_human_clip(["Jump_Idle", "HumanArmature|Jump"], 0.10)
		return
	_play_attack_anim(clips, hold_sec)


func _get_world_bosses_safe() -> Array:
	if world_ref == null:
		return []
	if world_ref.has_method("get_all_world_bosses"):
		var raw: Variant = world_ref.call("get_all_world_bosses")
		if raw is Array:
			return raw as Array
	var out: Array = []
	for wb_prop in ["world_boss", "world_boss_2", "world_boss_magma", "world_boss_frost_wyrm", "world_boss_sun_sphinx", "dynamic_phase3_boss"]:
		if wb_prop in world_ref:
			out.append(world_ref.get(wb_prop))
	return out


func find_melee_cleave_targets(fwd_dir: Vector3, max_range: float = WARRIOR_MELEE_CLEAVE_RANGE, min_dot: float = WARRIOR_MELEE_CLEAVE_DOT) -> Array:
	var targets: Array = []
	if world_ref == null:
		return targets
	var fwd_flat := Vector3(fwd_dir.x, 0.0, fwd_dir.z)
	if fwd_flat.length_squared() < 0.0001:
		fwd_flat = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	fwd_flat = fwd_flat.normalized()

	if "combatants" in world_ref:
		for c_raw in world_ref.combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var other := c_raw as Combatant
			if other == self or other.team_id == team_id or other.life_state == LifeState.ELIMINATED:
				continue
			var to_e := other.global_position - global_position
			var dist_h := Vector2(to_e.x, to_e.z).length()
			if dist_h > max_range or absf(to_e.y) > 2.8:
				continue
			var dot_v := 1.0 if dist_h < 0.85 else Vector3(to_e.x, 0.0, to_e.z).normalized().dot(fwd_flat)
			if dot_v >= min_dot:
				targets.append(other)

	# Round 88 Fix: Query world_ref.get_all_world_bosses() so Warrior melee cleave hits dynamic_phase3_boss too!
	var boss_list: Array = _get_world_bosses_safe()
	for wb_raw in boss_list:
		if wb_raw is WorldBoss and is_instance_valid(wb_raw):
			var wb := wb_raw as WorldBoss
			if not wb.is_alive or team_id == WorldBoss.BOSS_TEAM_ID:
				continue
			var to_b := wb.global_position - global_position
			var dist_bh := Vector2(to_b.x, to_b.z).length()
			if dist_bh > max_range + 1.2 or absf(to_b.y) > 3.6:
				continue
			var dot_b := 1.0 if dist_bh < 1.35 else Vector3(to_b.x, 0.0, to_b.z).normalized().dot(fwd_flat)
			if dot_b >= min_dot:
				targets.append(wb)

	if "world_builder" in world_ref and world_ref.world_builder != null:
		var wb_obj: Object = world_ref.world_builder
		var prop_lists: Array = []
		if "tactical_barrels" in wb_obj:
			var barrels_v: Variant = wb_obj.get("tactical_barrels")
			if barrels_v is Array:
				prop_lists.append(barrels_v)
		if "training_dummies" in wb_obj:
			var dummies_v: Variant = wb_obj.get("training_dummies")
			if dummies_v is Array:
				prop_lists.append(dummies_v)
		if "tactical_props" in wb_obj:
			var tprops_v: Variant = wb_obj.get("tactical_props")
			if tprops_v is Array:
				prop_lists.append(tprops_v)
		for plist in prop_lists:
			for prop_raw in (plist as Array):
				if not (prop_raw is Node3D) or not is_instance_valid(prop_raw):
					continue
				var prop_nd := prop_raw as Node3D
				if not prop_nd.has_method("take_prop_damage") or not prop_nd.visible:
					continue
				if "is_exploded" in prop_nd and bool(prop_nd.get("is_exploded")):
					continue
				if "is_detonated" in prop_nd and bool(prop_nd.get("is_detonated")):
					continue
				if "is_destroyed" in prop_nd and bool(prop_nd.get("is_destroyed")):
					continue
				if prop_nd in targets:
					continue
				var to_p := prop_nd.global_position - global_position
				var dist_ph := Vector2(to_p.x, to_p.z).length()
				if dist_ph > max_range or absf(to_p.y) > 2.8:
					continue
				var dot_p := 1.0 if dist_ph < 0.85 else Vector3(to_p.x, 0.0, to_p.z).normalized().dot(fwd_flat)
				if dot_p >= min_dot:
					targets.append(prop_nd)
	if "soot_goblin_active" in world_ref and bool(world_ref.get("soot_goblin_active")) and "soot_goblin_node" in world_ref:
		var gob_raw: Variant = world_ref.get("soot_goblin_node")
		if gob_raw is Node3D and is_instance_valid(gob_raw):
			var gob_nd := gob_raw as Node3D
			var to_g := gob_nd.global_position - global_position
			var dist_gh := Vector2(to_g.x, to_g.z).length()
			if dist_gh <= max_range + 1.25 and absf(to_g.y) <= 3.0:
				var dot_g := 1.0 if dist_gh < 1.25 else Vector3(to_g.x, 0.0, to_g.z).normalized().dot(fwd_flat)
				if dot_g >= min_dot:
					targets.append(gob_nd)
	return targets


func _play_melee_cleave_fx(origin: Vector3, fwd_dir: Vector3) -> void:
	var cleave_sfx := "warrior_melee_cleave" if AudioManager.get_stream("warrior_melee_cleave") != null else "axe_swing"
	AudioManager.play_sfx_3d(cleave_sfx, origin, -1.0)
	if world_ref != null:
		if world_ref.has_method("spawn_class_ability_vfx"):
			world_ref.call("spawn_class_ability_vfx", "warrior", "combat", origin, fwd_dir)
		if world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", origin + fwd_dir * 1.9, Color(1.0, 0.80, 0.24), 1.25)
	_spawn_melee_cleave_arc_local(origin, fwd_dir)


func _spawn_melee_cleave_arc_local(origin: Vector3, fwd_dir: Vector3) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var segs := 18
	var span := deg_to_rad(124.0)
	var r_in := 1.45
	var r_out := 4.05
	for i in range(segs):
		var t0 := float(i) / float(segs)
		var t1 := float(i + 1) / float(segs)
		var a0 := lerpf(-span * 0.5, span * 0.5, t0)
		var a1 := lerpf(-span * 0.5, span * 0.5, t1)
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
	var arc_mesh := st.commit()
	var mat: Material = null
	if ResourceLoader.exists("res://shaders/ghibli_vfx_ribbon.gdshader"):
		var shd := load("res://shaders/ghibli_vfx_ribbon.gdshader") as Shader
		if shd != null:
			var smat := ShaderMaterial.new()
			smat.shader = shd
			smat.set_shader_parameter("color_core", Color(1.0, 0.96, 0.78, 1.0))
			smat.set_shader_parameter("color_edge", Color(1.0, 0.72, 0.20, 0.94))
			smat.set_shader_parameter("color_accent", Color(0.98, 0.44, 0.18, 1.0))
			smat.set_shader_parameter("scroll_speed", 5.5)
			smat.set_shader_parameter("petal_cutout", 0.30)
			smat.set_shader_parameter("is_mythic", 1.0 if weapon_rarity >= 3 else 0.0)
			smat.set_shader_parameter("emission_boost", 1.75)
			smat.set_shader_parameter("alpha_fade", 1.0)
			mat = smat
	if mat == null:
		var fmat := StandardMaterial3D.new()
		fmat.albedo_color = Color(1.0, 0.80, 0.24, 0.85)
		fmat.emission_enabled = true
		fmat.emission = Color(1.0, 0.76, 0.22)
		fmat.emission_energy_multiplier = 2.0
		fmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		fmat.cull_mode = BaseMaterial3D.CULL_DISABLED
		fmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat = fmat
	var mi := MeshInstance3D.new()
	mi.mesh = arc_mesh
	mi.material_override = mat
	mi.position = Vector3(origin.x, global_position.y + 1.15, origin.z)
	var yaw := atan2(fwd_dir.x, fwd_dir.z)
	mi.rotation = Vector3(0.14, yaw - 0.52, -0.18)
	mi.scale = Vector3.ONE * 0.78
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	host_parent.add_child(mi)
	var tw := mi.create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3.ONE * 1.12, 0.24).set_ease(Tween.EASE_OUT)
	tw.tween_property(mi, "rotation:y", yaw + 0.58, 0.24)
	if mat is ShaderMaterial:
		tw.tween_property(mat, "shader_parameter/alpha_fade", 0.0, 0.26)
	elif mat is StandardMaterial3D:
		tw.tween_property(mat, "albedo_color:a", 0.0, 0.26)
	tw.chain().tween_callback(mi.queue_free)


func _execute_melee_cleave_authority(origin: Vector3, fwd_dir: Vector3, cleave_dmg: float, is_power: bool) -> int:
	_play_melee_cleave_fx(origin, fwd_dir)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_melee_cleave_fx.rpc(origin, fwd_dir)
	var targets := find_melee_cleave_targets(fwd_dir, WARRIOR_MELEE_CLEAVE_RANGE, WARRIOR_MELEE_CLEAVE_DOT)
	var hits := 0
	var hit_chicken := false
	var had_emp: bool = has_empowered_strike()
	var emp_elem_saved: String = empowered_strike_element if not empowered_strike_element.is_empty() else ("ember" if forge_ember_rush_pyro_ready else "gale")
	var emp_mult: float = EMPOWERED_STRIKE_DMG_MULT if had_emp else 1.0
	var sv_emp_timer: float = empowered_strike_timer
	var sv_sky_timer: float = sky_ambush_timer
	var sv_vault_timer: float = mount_vault_empowered_timer
	var sv_ctr_timer: float = empowered_counter_timer
	var sv_pyro_rdy: bool = forge_ember_rush_pyro_ready
	if had_emp:
		# Temporarily clear before damage loop so vc.apply_damage_authority does not double-multiply Empowered Strike!
		clear_empowered_strike()
	var eff_cleave_dmg: float = cleave_dmg * emp_mult
	var first_hit_pos: Vector3 = origin
	var cdef_mc := get_weapon_def()
	# cap from the cleave base, otherwise the melee bonus itself eats the room for power shots and Starforged
	var base_w_mc: float = float(cdef_mc["damage"]) * WARRIOR_MELEE_CLEAVE_MULT
	_pending_damage_source = String(cdef_mc.get("mythic_weapon_name", cdef_mc["weapon_name"])) if weapon_rarity >= 3 else String(cdef_mc["weapon_name"])
	var cleave_hit_victims: Array[Combatant] = []
	for tgt in targets:
		if tgt is Combatant and is_instance_valid(tgt):
			var vc := tgt as Combatant
			if vc.life_state == LifeState.ELIMINATED or vc.team_id == team_id:
				continue
			var dealt := eff_cleave_dmg
			if is_bot and not vc.is_bot:
				dealt *= float(GameConfig.get_bot_difficulty_preset().get("dmg_mult", GameConfig.BOT_VS_PLAYER_DAMAGE_MULT))
			var hit_p := vc.global_position + Vector3(0.0, 1.15, 0.0)
			var push_dir := Vector3(vc.global_position.x - global_position.x, 0.0, vc.global_position.z - global_position.z)
			push_dir = push_dir.normalized() if push_dir.length_squared() > 0.01 else fwd_dir
			hit_chicken = hit_chicken or (vc.life_state == LifeState.CHICKEN)
			vc.apply_damage_authority(dealt, entity_id, hit_p, push_dir * 4.8, false, is_power, false, 0.0, base_w_mc, false)
			cleave_hit_victims.append(vc)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", hit_p, Color(1.0, 0.84, 0.26), 1.05)
			if hits == 0:
				first_hit_pos = hit_p
			hits += 1
		elif tgt is WorldBoss and is_instance_valid(tgt):
			var wb := tgt as WorldBoss
			if not wb.is_alive:
				continue
			var bhit_p := wb.global_position + Vector3(0.0, 2.0, 0.0)
			wb.apply_damage_authority(eff_cleave_dmg, entity_id, bhit_p)
			play_starforged_hit_ring(bhit_p)
			if overcharge_buff_timer <= 0.0:
				add_overcharge(eff_cleave_dmg * 0.045, "damage")
			if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", bhit_p, Color(1.0, 0.84, 0.26), 1.2)
			if hits == 0:
				first_hit_pos = bhit_p
			hits += 1
		elif tgt is Node3D and is_instance_valid(tgt) and tgt.has_method("take_prop_damage"):
			var prop_nd := tgt as Node3D
			if not prop_nd.visible:
				continue
			if "is_exploded" in prop_nd and bool(prop_nd.get("is_exploded")):
				continue
			if "is_detonated" in prop_nd and bool(prop_nd.get("is_detonated")):
				continue
			if "is_destroyed" in prop_nd and bool(prop_nd.get("is_destroyed")):
				continue
			var phit_p := prop_nd.global_position + Vector3(0.0, 1.05, 0.0)
			prop_nd.call("take_prop_damage", eff_cleave_dmg, self, phit_p, false, true)
			play_starforged_hit_ring(phit_p)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", phit_p, Color(1.0, 0.84, 0.26), 1.0)
			if hits == 0:
				first_hit_pos = phit_p
			hits += 1
		elif tgt is Node3D and is_instance_valid(tgt) and tgt.has_meta("soot_gold_goblin"):
			if world_ref != null and world_ref.has_method("damage_soot_gold_goblin"):
				if bool(world_ref.call("damage_soot_gold_goblin", eff_cleave_dmg, self)):
					if hits == 0:
						first_hit_pos = (tgt as Node3D).global_position + Vector3(0.0, 0.72, 0.0)
					hits += 1
	_pending_damage_source = ""
	if hits > 0:
		if had_emp:
			AudioManager.play_sfx_3d("empowered_strike_impact", first_hit_pos, -2.5)
			for cv in cleave_hit_victims:
				if is_instance_valid(cv) and not _in_elemental_reaction:
					cv.apply_elemental_prime(emp_elem_saved, entity_id, ELEMENTAL_PRIME_DEFAULT_DURATION)
			emit_signal("stats_changed", self)
		if world_ref != null and world_ref.has_method("_send_hit_feedback"):
			world_ref.call("_send_hit_feedback", entity_id, hit_chicken, is_power)
		if is_local_player:
			trigger_hitstop(0.03)
	elif had_emp:
		empowered_strike_timer = sv_emp_timer
		sky_ambush_timer = sv_sky_timer
		mount_vault_empowered_timer = sv_vault_timer
		empowered_counter_timer = sv_ctr_timer
		forge_ember_rush_pyro_ready = sv_pyro_rdy
	return hits


func is_movement_locked_by_duel_countdown() -> bool:
	return world_ref != null and world_ref.has_method("is_duel_countdown_locked") and bool(world_ref.call("is_duel_countdown_locked"))


func try_primary_fire(aim_target: Vector3) -> void:
	if life_state == LifeState.CHICKEN or life_state == LifeState.ELIMINATED or is_movement_locked_by_duel_countdown():
		return
	if fire_cd > 0.0:
		return
	cancel_active_channels()
	if is_gliding:
		try_toggle_glider(false)
	if life_state == LifeState.MOUNTED:
		try_toggle_mount(false)

	var cdef := get_weapon_def()
	var raw_base_cd: float = get_base_fire_cooldown()
	var base_cd: float = raw_base_cd
	if starforged_weapon:
		base_cd *= STARFORGED_FIRE_CD_MULT
	if festival_vigor_timer > 0.0 and life_state == LifeState.HUMAN:
		base_cd *= FESTIVAL_VIGOR_FIRE_CD_MULT
	if has_perk("tempo_stride"):
		base_cd *= TEMPO_STRIDE_FIRE_CD_MULT
	# Hunter Passive (Wild Trail): +25% faster bow cadence after Dodge Roll; Overcharge Gale Volley: -35% fire CD!
	if class_id == "hunter" and _speed_boost_timer > 0.0:
		base_cd *= 0.75
	if class_id == "hunter" and overcharge_buff_timer > 0.0:
		base_cd *= 0.65
	fire_cd = maxf(base_cd, raw_base_cd * 0.50)
	var tier_mult := _get_rarity_mult(weapon_rarity)
	var od_mult := 1.35 if (world_ref != null and "is_duel_overdrive" in world_ref and world_ref.is_duel_overdrive) else 1.0
	var asc_mult := MYTHIC_ASCENDED_DMG_MULT if is_mythic_ascended else 1.0
	var perk_dmg_mult := 1.14 if has_perk("crit_mastery") else 1.0
	var is_power_shot := (power_charge >= get_power_charge_max())
	var pwr_mult := 1.35 if is_power_shot else 1.0
	if is_power_shot:
		power_charge = 0
		AudioManager.play_sfx_3d("power_shot", global_position, -1.5)
		AudioManager.play_sfx_3d("class_mastery_proc", global_position, -3.5)
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", "⚡ POWER SHOT! (+35% DMG)", Color(1.0, 0.90, 0.28))
		if NetworkManager.is_networked and not multiplayer.is_server():
			_apply_class_mastery_power_shot_local()
		else:
			_apply_class_mastery_power_shot_authority()
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			var mastery_pop := _get_class_mastery_popup_info()
			if not String(mastery_pop["text"]).is_empty():
				world_ref.hud.call("push_combat_popup", String(mastery_pop["text"]), mastery_pop["col"] as Color)
		if NetworkManager.is_networked and multiplayer.is_server():
			sync_inventory_now()
		else:
			emit_signal("stats_changed", self)
	else:
		if class_id == "hunter":
			_windseeker_shot_timer = 0.0
		elif class_id == "assassin":
			_shadow_exec_shot_timer = 0.0
	# Round 75: Assassin Phantom Ambush feeds the unified non-stacking Empowered Strike (+20% DMG + Starlight prime) slot!
	var is_ambush := (class_id == "assassin" and ambush_primed)
	if is_ambush:
		ambush_primed = false
		grant_empowered_strike("starlight", "phantom_ambush", EMPOWERED_STRIKE_DURATION)
		_last_ambush_strike_msec = Time.get_ticks_msec()
		_out_of_combat_timer = 0.0
		AudioManager.play_sfx_3d("phantom_ambush_strike", global_position, -2.0)
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", "🗡️ EMPOWERED STRIKE! (+20% DMG)", Color(0.84, 0.56, 1.0))
		emit_signal("stats_changed", self)
	var sf_dmg_mult: float = STARFORGED_DMG_MULT if starforged_weapon else 1.0
	var duo_res_mult: float = get_duo_resonance_dmg_mult()
	var dmg: float = float(cdef["damage"]) * tier_mult * od_mult * asc_mult * pwr_mult * perk_dmg_mult * sf_dmg_mult * duo_res_mult
	if active_scroll_id == "flame_scroll":
		dmg *= 1.10
	elif active_scroll_id == "star_scroll" and class_id == "mage":
		dmg *= 1.10
	var origin := global_position + Vector3(0.0, 1.42, 0.0)
	var to_target := (aim_target - origin)
	# Round 36 Hunter Longshot Precision: +12% Elven Longbow bonus on shots aimed >= 22m away!
	if get_weapon_class() == "hunter" and to_target.length() >= 22.0:
		dmg *= 1.12
		if is_local_player:
			AudioManager.play_sfx_3d("hunter_longshot_twang", origin, -4.5)
	if to_target.length_squared() < 0.05:
		to_target = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	var dir := to_target.normalized()
	_visual_yaw = atan2(dir.x, dir.z)
	_combat_aim_timer = 1.65
	_weapon_recoil = 1.0
	var w_suf := _get_weapon_anim_suffix()

	# Wave 2 Warrior True Melee Cleave (<= 4.2m frontal cone): instant wide golden arc slash with WARRIOR_MELEE_CLEAVE_MULT DMG!
	if get_weapon_class() == "warrior":
		var fwd_flat := Vector3(dir.x, 0.0, dir.z)
		if fwd_flat.length_squared() < 0.0001:
			fwd_flat = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		fwd_flat = fwd_flat.normalized()
		if not find_melee_cleave_targets(fwd_flat, WARRIOR_MELEE_CLEAVE_RANGE, WARRIOR_MELEE_CLEAVE_DOT).is_empty():
			last_primary_was_melee_cleave = true
			var cleave_dmg := dmg * WARRIOR_MELEE_CLEAVE_MULT
			var cleave_origin := origin + fwd_flat * 0.75
			_play_attack_or_upper_blend(["Attack_" + w_suf, "Attack", "1H_Melee_Attack_Chop", "HumanArmature|Run_swordAttack"], 0.36)
			_trigger_local_camera_recoil(1.05)
			if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("trigger_crosshair_bloom"):
				world_ref.hud.call("trigger_crosshair_bloom", 1.15)
			if NetworkManager.is_networked and not multiplayer.is_server():
				_play_melee_cleave_fx(cleave_origin, fwd_flat)
				_rpc_request_melee_cleave.rpc_id(1, cleave_origin, fwd_flat, cleave_dmg, is_power_shot)
			else:
				_execute_melee_cleave_authority(cleave_origin, fwd_flat, cleave_dmg, is_power_shot)
			return

	last_primary_was_melee_cleave = false
	origin = _compute_sill_safe_muzzle_origin(dir, 0.56)
	var re_to_target: Vector3 = aim_target - origin
	var aim_dir_from_muzzle: Vector3 = re_to_target.normalized() if re_to_target.length_squared() >= 2.25 else dir
	var spread_dir := _apply_weapon_spread(aim_dir_from_muzzle)

	var muzzle := _human_node.find_child("MuzzlePoint", true, false) as Node3D if is_instance_valid(_human_node) else null
	var flash_pos := origin
	if muzzle != null and is_inside_tree():
		var mp := muzzle.global_position
		if mp.distance_to(global_position + Vector3(0.0, 1.35, 0.0)) <= 2.4:
			flash_pos = mp

	var p_spd: float = float(cdef["proj_speed"])
	if duo_resonance_timer > 0.0 and life_state == LifeState.HUMAN and duo_resonance_pair_type == "precision":
		p_spd *= DUO_RESONANCE_PROJ_SPEED_MULT
	if is_power_shot and class_id == "hunter":
		p_spd *= 1.22
	var vel := spread_dir * p_spd
	var grav := float(cdef["proj_gravity"])
	if grav > 0.0:
		var comp_dist := minf(origin.distance_to(aim_target), GameConfig.PROJECTILE_GRAV_COMP_MAX_DIST)
		var flight_t := minf(comp_dist / maxf(10.0, p_spd), 0.45)
		vel.y += 0.5 * grav * flight_t

	_play_attack_or_upper_blend(["Attack_" + w_suf, "Attack", "HumanArmature|Run_swordAttack", "1H_Melee_Attack_Chop", "Spellcast_Shoot", "2H_Ranged_Shoot"], 0.34)
	_trigger_local_camera_recoil(1.0)
	if world_ref != null and world_ref.has_method("spawn_cast_flash"):
		world_ref.call("spawn_cast_flash", flash_pos, Color(1.0, 0.90, 0.42) if is_power_shot else cdef["color"])
		if world_ref.has_method("spawn_class_ability_vfx_all"):
			var p_kind := "primary_mythic" if weapon_rarity >= 3 else "primary"
			world_ref.call("spawn_class_ability_vfx_all", get_weapon_class(), p_kind, flash_pos, spread_dir)
		if is_power_shot and world_ref.has_method("spawn_vfx_burst_all"):
			world_ref.call("spawn_vfx_burst_all", flash_pos, Color(1.0, 0.88, 0.34), 1.45)

	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_projectile.rpc_id(1, origin, vel, grav, dmg, float(cdef["proj_splash"]), 0.0, String(cdef["proj_type"]), is_power_shot)
	else:
		_spawn_projectile_authority(origin, vel, grav, dmg, float(cdef["proj_splash"]), 0.0, String(cdef["proj_type"]), is_power_shot)


func try_combat_ability(aim_target: Vector3) -> void:
	if life_state == LifeState.ELIMINATED or is_movement_locked_by_duel_countdown():
		return
	if life_state == LifeState.CHICKEN:
		try_chicken_egg_bomb()
		return
	if life_state == LifeState.MOUNTED:
		try_mount_dismount_vault()
		return
	if combat_ab_cd > 0.0:
		return
	cancel_active_channels()
	if is_gliding:
		try_toggle_glider(false)

	var cdef := get_class_def()
	var perk_ab_dmg: float = 1.14 if has_perk("crit_mastery") else 1.0
	var ab_mult: float = _get_rarity_mult(ability_rarity) * perk_ab_dmg * get_duo_resonance_dmg_mult()
	var gale_cd_m := maxf(0.72, 1.0 - 0.18 * get_scroll_ascension_mult()) if active_scroll_id == "gale_scroll" else 1.0
	var perk_cd_mult := (0.80 if has_perk("arcane_haste") else 1.0) * gale_cd_m * (SUN_SPHINX_CD_MULT if sun_sphinx_blessing else 1.0) * (0.92 if titan_aegis_blessing else 1.0)
	combat_ab_cd = float(cdef["combat_ability"]["cooldown"]) * (1.0 - 0.07 * float(ability_rarity)) * perk_cd_mult
	var origin := global_position + Vector3(0.0, 1.42, 0.0)
	var dir := (aim_target - origin).normalized()
	if dir.length_squared() < 0.05:
		dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	_visual_yaw = atan2(dir.x, dir.z)
	_combat_aim_timer = 1.65
	_weapon_recoil = 1.0
	origin = _compute_sill_safe_muzzle_origin(dir, 0.58)
	var ab_re_to: Vector3 = aim_target - origin
	if ab_re_to.length_squared() >= 2.25:
		dir = ab_re_to.normalized()

	var ptype := "fireball"
	var dmg := 380.0 * ab_mult
	var spd := 44.0
	var grav := 1.0
	var splash := 5.6
	var kb := 8.0

	match class_id:
		"warrior":
			ptype = "throw_axe"
			dmg = 360.0 * ab_mult
			spd = 82.0
			grav = 2.4
			splash = 2.6
			kb = 6.0
		"mage":
			ptype = "fireball"
			dmg = 390.0 * ab_mult
			spd = 72.0
			grav = 0.4
			splash = 5.8
			kb = 9.0
			arcane_flow_stacks = mini(3, arcane_flow_stacks + 1)
			_arcane_flow_timer = 8.0
			if is_local_player:
				AudioManager.play_sfx_3d("arcane_flow_stack", global_position, -4.5)
			emit_signal("stats_changed", self)
		"assassin":
			ptype = "concussion"
			dmg = 270.0 * ab_mult
			spd = 62.0
			grav = 4.6
			splash = 6.4
			kb = 18.0
			_speed_boost_timer = maxf(_speed_boost_timer, 2.0)
		"hunter":
			ptype = "blast_arrow"
			dmg = 350.0 * ab_mult
			spd = 118.0
			grav = 0.9
			splash = 5.0
			kb = 10.0

	var w_suf_ab := _get_weapon_anim_suffix()
	_play_attack_or_upper_blend(["Attack_" + w_suf_ab, "Attack", "HumanArmature|Run_swordAttack", "Spellcast_Shoot"], 0.36)
	_trigger_local_camera_recoil(1.25)
	if world_ref != null and world_ref.has_method("spawn_cast_flash"):
		world_ref.call("spawn_cast_flash", origin, cdef["color"])
	if world_ref != null and world_ref.has_method("spawn_class_ability_vfx_all"):
		world_ref.call("spawn_class_ability_vfx_all", class_id, "combat", origin, dir)
	var eff_spd := spd
	var ab_comp_dist := minf(origin.distance_to(aim_target), GameConfig.PROJECTILE_GRAV_COMP_MAX_DIST)
	var ab_flight_t := minf(ab_comp_dist / maxf(10.0, eff_spd), 0.48)
	var vel := dir * eff_spd + Vector3(0.0, 0.5 * grav * ab_flight_t, 0.0)

	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_projectile.rpc_id(1, origin, vel, grav, dmg, splash, kb, ptype, false)
	else:
		_spawn_projectile_authority(origin, vel, grav, dmg, splash, kb, ptype, false)
		if world_ref != null and world_ref.has_method("advance_royal_contract"):
			world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)


func cancel_soar() -> void:
	if _soar_timer <= 0.0:
		return
	_soar_timer = 0.0
	_soar_vfx_accum = 0.0
	velocity.x *= 0.62
	velocity.z *= 0.62
	velocity.y = clampf(velocity.y * 0.45, -4.0, 5.5)
	if is_local_player:
		AudioManager.play_sfx("wing_flap", -6.5, 0.06)
	emit_signal("stats_changed", self)


func try_chicken_peck() -> bool:
	if life_state != LifeState.CHICKEN or chicken_peck_cd > 0.0:
		return false
	chicken_peck_cd = CHICKEN_PECK_COOLDOWN
	var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	if fwd.length_squared() < 0.001:
		fwd = Vector3(0.0, 0.0, 1.0)
	fwd = fwd.normalized()
	var cur_h := Vector3(velocity.x, 0.0, velocity.z)
	var lunge_h := cur_h * 0.35 + fwd * 8.5
	velocity.x = lunge_h.x
	velocity.z = lunge_h.z
	velocity.y = maxf(velocity.y, 3.2)
	if _chicken_anim != null and _chicken_anim.has_animation("Jump"):
		_chicken_anim.play("Jump", 0.05)
	if NetworkManager.is_networked and not multiplayer.is_server():
		_play_chicken_peck_fx_local(global_position, fwd)
		_rpc_request_chicken_peck.rpc_id(1)
		emit_signal("stats_changed", self)
		return true
	_execute_chicken_peck_authority(fwd)
	return true


func _execute_chicken_peck_authority(fwd: Vector3) -> bool:
	if life_state != LifeState.CHICKEN:
		return false
	var origin: Vector3 = global_position
	_play_chicken_peck_fx_local(origin, fwd)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_chicken_peck_fx.rpc(origin, fwd)

	var nearest_enemy: Combatant = null
	var nearest_dist: float = CHICKEN_PECK_RANGE + 0.001
	if world_ref != null and "combatants" in world_ref:
		for c_raw in world_ref.combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var other := c_raw as Combatant
			if other == self or other.team_id == team_id or not other.is_alive():
				continue
			var to_e: Vector3 = other.global_position - origin
			var dist_h: float = Vector2(to_e.x, to_e.z).length()
			if dist_h > CHICKEN_PECK_RANGE or absf(to_e.y) > 2.2:
				continue
			var dot_v: float = 1.0 if dist_h <= 1.35 else Vector3(to_e.x, 0.0, to_e.z).normalized().dot(fwd)
			if dot_v >= 0.15 and dist_h < nearest_dist:
				nearest_dist = dist_h
				nearest_enemy = other

	if nearest_enemy != null:
		var hit_p: Vector3 = nearest_enemy.global_position + Vector3(0.0, 1.05, 0.0)
		var hit_was_chicken: bool = (nearest_enemy.life_state == LifeState.CHICKEN)
		_pending_damage_source = "Chicken Peck"
		nearest_enemy.apply_damage_authority(CHICKEN_PECK_DAMAGE, entity_id, hit_p, Vector3.ZERO, false, false)
		_pending_damage_source = ""
		if world_ref != null:
			if world_ref.has_method("_send_hit_feedback"):
				world_ref.call("_send_hit_feedback", entity_id, hit_was_chicken, false)
			if world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", hit_p, Color(1.0, 0.90, 0.42), 0.92)
		if _chicken_revive_bonuses_used < CHICKEN_MAX_REVIVE_BONUSES:
			var prev_ct: float = chicken_timer
			chicken_timer = minf(chicken_timer, maxf(CHICKEN_CLUTCH_SHAVE_FLOOR, chicken_timer - CHICKEN_PECK_REVIVE_BONUS))
			_chicken_revive_bonuses_used += 1
			var shaved: float = maxf(0.0, prev_ct - chicken_timer)
			if shaved > 0.01:
				AudioManager.play_sfx_3d("chicken_clutch_shave_chime", global_position + Vector3(0.0, 0.7, 0.0), -1.5)
				if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
					world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🐥 Peck Hit! Revive timer -%.1fs (%d/%d)", "🐥 จิกโดน! ฟื้นร่างไวขึ้น -%.1f วิ (%d/%d)") % [shaved, _chicken_revive_bonuses_used, CHICKEN_MAX_REVIVE_BONUSES], Color(0.45, 0.94, 1.0))
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_sync_life_state.rpc(life_state, hp, armor, chicken_hp, chicken_timer, cluck_count)
	emit_signal("stats_changed", self)
	return true


func _play_chicken_peck_fx_local(origin: Vector3, fwd: Vector3) -> void:
	AudioManager.play_sfx_3d("chicken_peck", origin + Vector3(0.0, 0.55, 0.0), -1.0)
	if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
		world_ref.call("spawn_vfx_burst", origin + fwd * 0.95 + Vector3(0.0, 0.55, 0.0), Color(0.48, 0.94, 1.0), 0.85)
	_spawn_chicken_peck_vfx_local(origin, fwd)


func _spawn_chicken_peck_vfx_local(origin: Vector3, fwd: Vector3) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var fx_root := Node3D.new()
	fx_root.name = "ChickenPeckFX"
	fx_root.position = origin + fwd * 0.85 + Vector3(0.0, 0.52, 0.0)

	# Crisp comic beak-impact starburst sphere + 6 pastel sky/cream feather poofs (NULL_MAT=0!)
	var star_m := SphereMesh.new()
	star_m.radius = 0.22
	star_m.height = 0.44
	star_m.radial_segments = 12
	star_m.rings = 6
	var star_mat := StandardMaterial3D.new()
	star_mat.albedo_color = Color(1.0, 0.94, 0.52, 0.92)
	star_mat.emission_enabled = true
	star_mat.emission = Color(1.0, 0.88, 0.36)
	star_mat.emission_energy_multiplier = 2.0
	star_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	star_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	star_m.material = star_mat
	var star_mi := MeshInstance3D.new()
	star_mi.name = "PeckStarCore"
	star_mi.mesh = star_m
	star_mi.material_override = star_mat
	star_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(star_mi)

	var feather_mats: Array[StandardMaterial3D] = []
	var feather_nodes: Array[MeshInstance3D] = []
	var feather_targets: Array[Vector3] = []
	for i in range(6):
		var is_sky: bool = (i % 2 == 0)
		var fcol: Color = Color(0.42, 0.92, 1.0, 0.95) if is_sky else Color(1.0, 0.98, 0.90, 0.95)
		var fm := SphereMesh.new()
		fm.radius = 0.08
		fm.height = 0.16
		fm.radial_segments = 8
		fm.rings = 4
		var fmat := StandardMaterial3D.new()
		fmat.albedo_color = fcol
		fmat.emission_enabled = true
		fmat.emission = fcol
		fmat.emission_energy_multiplier = 1.45
		fmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		fmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		fm.material = fmat
		var fmi := MeshInstance3D.new()
		fmi.name = "PeckFeather_%d" % i
		fmi.mesh = fm
		fmi.material_override = fmat
		fmi.scale = Vector3(1.5, 0.42, 0.68)
		fmi.rotation_degrees = Vector3(randf_range(-35.0, 35.0), float(i) * 60.0, randf_range(-40.0, 40.0))
		fmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(fmi)
		var ang: float = (TAU * float(i)) / 6.0
		feather_mats.append(fmat)
		feather_nodes.append(fmi)
		feather_targets.append(Vector3(cos(ang) * 0.95, randf_range(0.28, 0.72), sin(ang) * 0.95) + fwd * 0.45)

	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(star_mi, "scale", Vector3.ONE * 1.9, 0.24).set_ease(Tween.EASE_OUT)
	tw.tween_property(star_mat, "albedo_color:a", 0.0, 0.26)
	for i in range(feather_nodes.size()):
		tw.tween_property(feather_nodes[i], "position", feather_targets[i], 0.34).set_ease(Tween.EASE_OUT)
		tw.tween_property(feather_nodes[i], "scale", Vector3.ONE * 0.14, 0.34)
		tw.tween_property(feather_mats[i], "albedo_color:a", 0.0, 0.34)
	tw.chain().tween_callback(fx_root.queue_free)


func try_chicken_egg_bomb() -> bool:
	if life_state != LifeState.CHICKEN or chicken_egg_cd > 0.0:
		return false
	chicken_egg_cd = CHICKEN_EGG_COOLDOWN
	velocity.y = maxf(velocity.y, 2.8)
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_chicken_egg.rpc_id(1)
		emit_signal("stats_changed", self)
		return true
	return _execute_chicken_egg_authority()


func _execute_chicken_egg_authority() -> bool:
	if life_state != LifeState.CHICKEN:
		return false
	var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	if fwd.length_squared() < 0.001:
		fwd = Vector3(0.0, 0.0, 1.0)
	fwd = fwd.normalized()
	var spawn_pos: Vector3 = global_position - fwd * 0.65
	var ground_y: float = TerrainMath.get_height(spawn_pos.x, spawn_pos.z)
	if absf(global_position.y - ground_y) < 1.2:
		spawn_pos.y = ground_y + 0.08
	else:
		spawn_pos.y = maxf(ground_y + 0.08, global_position.y + 0.08)
	AudioManager.play_sfx_3d("chicken_egg_lay", spawn_pos + Vector3(0.0, 0.35, 0.0), -1.0)
	if world_ref != null and world_ref.has_method("spawn_chicken_egg_bomb"):
		world_ref.call("spawn_chicken_egg_bomb", self, spawn_pos)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_spawn_chicken_egg_fx.rpc(spawn_pos)
	emit_signal("stats_changed", self)
	return true


func try_mount_gallop_spur() -> bool:
	if life_state != LifeState.MOUNTED or mount_spur_cd > 0.0:
		return false
	mount_spur_timer = MOUNT_SPUR_DURATION
	mount_spur_cd = MOUNT_SPUR_COOLDOWN
	mount_absorb_pool = MOUNT_COMBAT_ABSORB_MAX
	mount_absorb_timer = maxf(mount_absorb_timer, MOUNT_SPUR_DURATION)
	_mount_spur_vfx_cd = 0.14
	_play_mount_spur_fx_local()
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_rpc_mount_spur_fx.rpc()
		else:
			_rpc_request_mount_spur.rpc_id(1)
	emit_signal("stats_changed", self)
	return true


func _play_mount_spur_fx_local() -> void:
	AudioManager.play_sfx_3d("mount_gallop_spur", global_position + Vector3(0.0, 0.95, 0.0), -1.0)
	if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
		world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 0.65, 0.0), Color(1.0, 0.88, 0.36), 1.15)
	_spawn_mount_spur_sparks_local(global_position, 8)


func _spawn_mount_spur_sparks_local(pos: Vector3, burst_count: int = 8) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var fx_root := Node3D.new()
	fx_root.name = "MountGallopSpurFX"
	fx_root.position = pos + Vector3(0.0, 0.28, 0.0)
	var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	if fwd.length_squared() < 0.001:
		fwd = Vector3(0.0, 0.0, 1.0)
	fwd = fwd.normalized()

	var spark_nodes: Array[MeshInstance3D] = []
	var spark_mats: Array[StandardMaterial3D] = []
	var spark_ends: Array[Vector3] = []
	for i in range(burst_count):
		var is_gold: bool = (i % 2 == 0)
		var scol: Color = Color(1.0, 0.86, 0.30, 0.94) if is_gold else Color(1.0, 0.96, 0.72, 0.90)
		var sm := SphereMesh.new()
		sm.radius = 0.09 if is_gold else 0.075
		sm.height = sm.radius * 2.0
		sm.radial_segments = 8
		sm.rings = 4
		var smat := StandardMaterial3D.new()
		smat.albedo_color = scol
		smat.emission_enabled = true
		smat.emission = scol
		smat.emission_energy_multiplier = 2.1
		smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = smat
		var smi := MeshInstance3D.new()
		smi.name = "HoofSpark_%d" % i
		smi.mesh = sm
		smi.material_override = smat
		smi.scale = Vector3(0.75, 0.75, 1.85)
		smi.position = Vector3(randf_range(-0.42, 0.42), randf_range(0.0, 0.32), randf_range(-0.42, 0.42))
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(smi)
		var side_ang: float = (TAU * float(i)) / float(maxi(1, burst_count))
		var end_v: Vector3 = smi.position - fwd * randf_range(1.25, 2.25) + Vector3(cos(side_ang) * 0.72, randf_range(0.35, 0.95), sin(side_ang) * 0.72)
		spark_nodes.append(smi)
		spark_mats.append(smat)
		spark_ends.append(end_v)

	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	for i in range(spark_nodes.size()):
		tw.tween_property(spark_nodes[i], "position", spark_ends[i], 0.38).set_ease(Tween.EASE_OUT)
		tw.tween_property(spark_nodes[i], "scale", Vector3.ONE * 0.12, 0.38)
		tw.tween_property(spark_mats[i], "albedo_color:a", 0.0, 0.38)
	tw.chain().tween_callback(fx_root.queue_free)


func _spawn_mount_road_dust_local(pos: Vector3) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var fx_root := Node3D.new()
	fx_root.name = "MountRoadDustFX"
	fx_root.position = pos + Vector3(0.0, 0.14, 0.0)
	var puff_nodes: Array[MeshInstance3D] = []
	var puff_mats: Array[StandardMaterial3D] = []
	var puff_ends: Array[Vector3] = []
	for i in range(3):
		var is_gold := (i == 1)
		var dcol: Color = Color(0.96, 0.88, 0.68, 0.78) if is_gold else Color(0.86, 0.78, 0.64, 0.80)
		var pm := SphereMesh.new()
		pm.radius = 0.14 if is_gold else 0.17
		pm.height = pm.radius * 2.0
		pm.radial_segments = 8
		pm.rings = 5
		var pmat := StandardMaterial3D.new()
		pmat.albedo_color = dcol
		pmat.emission_enabled = true
		pmat.emission = Color(0.92, 0.82, 0.56) if is_gold else Color(0.76, 0.68, 0.54)
		pmat.emission_energy_multiplier = 0.65
		pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		pm.material = pmat
		var pmi := MeshInstance3D.new()
		pmi.name = "RoadDustPuff_%d" % i
		pmi.mesh = pm
		pmi.material_override = pmat
		var side_x: float = (-0.28 + float(i) * 0.28) + randf_range(-0.08, 0.08)
		pmi.position = Vector3(side_x, 0.04, randf_range(-0.18, 0.18))
		pmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(pmi)
		puff_nodes.append(pmi)
		puff_mats.append(pmat)
		puff_ends.append(pmi.position + Vector3(side_x * 0.45, randf_range(0.28, 0.48), randf_range(-0.25, 0.25)))
	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	for i in range(puff_nodes.size()):
		tw.tween_property(puff_nodes[i], "position", puff_ends[i], 0.36).set_ease(Tween.EASE_OUT)
		tw.tween_property(puff_nodes[i], "scale", Vector3.ONE * 1.9, 0.36).set_ease(Tween.EASE_OUT)
		tw.tween_property(puff_mats[i], "albedo_color:a", 0.0, 0.36)
	tw.chain().tween_callback(fx_root.queue_free)


func try_mount_hoof_kick(cam_yaw: float = NAN) -> bool:
	if life_state != LifeState.MOUNTED or mount_hoof_kick_cd > 0.0:
		return false
	var fwd: Vector3
	if is_nan(cam_yaw):
		fwd = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	else:
		fwd = Vector3(-sin(cam_yaw), 0.0, -cos(cam_yaw))
	if fwd.length_squared() < 0.001:
		fwd = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	if fwd.length_squared() < 0.001:
		fwd = Vector3(0.0, 0.0, -1.0)
	fwd = fwd.normalized()
	_visual_yaw = atan2(fwd.x, fwd.z)
	mount_hoof_kick_cd = MOUNT_HOOF_KICK_COOLDOWN
	mount_absorb_pool = MOUNT_COMBAT_ABSORB_MAX
	mount_absorb_timer = maxf(mount_absorb_timer, MOUNT_HOOF_KICK_ABSORB_WINDOW)
	var origin: Vector3 = global_position
	if is_local_player:
		_trigger_local_camera_recoil(0.75)
	if NetworkManager.is_networked and not multiplayer.is_server():
		_play_mount_hoof_kick_fx_local(origin, fwd)
		_rpc_request_mount_hoof_kick.rpc_id(1, fwd)
		emit_signal("stats_changed", self)
		return true
	_execute_mount_hoof_kick_authority(origin, fwd)
	return true


func _execute_mount_hoof_kick_authority(origin: Vector3, fwd: Vector3) -> bool:
	if life_state != LifeState.MOUNTED:
		return false
	var fwd_flat := Vector3(fwd.x, 0.0, fwd.z)
	if fwd_flat.length_squared() < 0.001:
		fwd_flat = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	if fwd_flat.length_squared() < 0.001:
		fwd_flat = Vector3(0.0, 0.0, -1.0)
	fwd_flat = fwd_flat.normalized()
	_play_mount_hoof_kick_fx_local(origin, fwd_flat)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_mount_hoof_kick_fx.rpc(origin, fwd_flat)

	var hits := 0
	var hit_chicken := false
	_pending_damage_source = "Mount Hoof-Kick"
	if world_ref != null and "combatants" in world_ref:
		for c_raw in world_ref.combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var other := c_raw as Combatant
			if other == self or other.team_id == team_id or not other.is_alive():
				continue
			var to_e: Vector3 = other.global_position - origin
			var dist_h: float = Vector2(to_e.x, to_e.z).length()
			if dist_h > MOUNT_HOOF_KICK_RANGE or absf(to_e.y) > 2.8:
				continue
			var dot_v: float = 1.0 if dist_h < 0.85 else Vector3(to_e.x, 0.0, to_e.z).normalized().dot(fwd_flat)
			if dot_v < 0.25:
				continue
			var hit_p: Vector3 = other.global_position + Vector3(0.0, 1.05, 0.0)
			var push_dir := Vector3(to_e.x, 0.0, to_e.z)
			push_dir = push_dir.normalized() if push_dir.length_squared() > 0.001 else fwd_flat
			var kb_vec: Vector3 = Vector3.ZERO if (other.class_id == "warrior" and other.knockback_immune_timer > 0.0) else (push_dir * MOUNT_HOOF_KICK_KNOCKBACK)
			hit_chicken = hit_chicken or (other.life_state == LifeState.CHICKEN)
			other.apply_damage_authority(MOUNT_HOOF_KICK_DAMAGE, entity_id, hit_p, kb_vec, false, false)
			if is_instance_valid(other) and other.is_alive() and other.life_state != LifeState.CHICKEN:
				other.apply_elemental_prime("gale", entity_id)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
				world_ref.call("spawn_vfx_burst_all", hit_p, Color(0.56, 0.96, 0.72), 1.15)
			hits += 1

	if world_ref != null:
		var boss_list: Array = _get_world_bosses_safe()
		for wb_raw in boss_list:
			if wb_raw is WorldBoss and is_instance_valid(wb_raw):
				var wb := wb_raw as WorldBoss
				if not wb.is_alive or team_id == WorldBoss.BOSS_TEAM_ID:
					continue
				var to_b := wb.global_position - origin
				var dist_bh := Vector2(to_b.x, to_b.z).length()
				if dist_bh > MOUNT_HOOF_KICK_RANGE + 1.2 or absf(to_b.y) > 3.6:
					continue
				var dot_b := 1.0 if dist_bh < 1.35 else Vector3(to_b.x, 0.0, to_b.z).normalized().dot(fwd_flat)
				if dot_b < 0.25:
					continue
				var bhit_p := wb.global_position + Vector3(0.0, 2.0, 0.0)
				wb.apply_damage_authority(MOUNT_HOOF_KICK_DAMAGE, entity_id, bhit_p)
				if world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", bhit_p, Color(1.0, 0.88, 0.34), 1.2)
				hits += 1
	_pending_damage_source = ""

	if hits > 0:
		mount_hoof_kicks_landed += 1
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_sync_mount_hoof_kicks.rpc(mount_hoof_kicks_landed)
		if world_ref != null and world_ref.has_method("_send_hit_feedback"):
			world_ref.call("_send_hit_feedback", entity_id, hit_chicken, false)
		if is_local_player:
			trigger_hitstop(0.03)
	emit_signal("stats_changed", self)
	return true


func _play_mount_hoof_kick_fx_local(pos: Vector3, fwd: Vector3) -> void:
	AudioManager.play_sfx_3d("mount_hoof_kick", pos, -2.0)
	if world_ref != null:
		if world_ref.has_method("spawn_aoe_ring"):
			world_ref.call("spawn_aoe_ring", pos + fwd * 1.4 + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.86, 0.34), MOUNT_HOOF_KICK_RANGE * 0.78)
		if world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", pos + fwd * 1.5 + Vector3(0.0, 0.75, 0.0), Color(1.0, 0.90, 0.44), 1.25)
	_spawn_mount_hoof_kick_vfx_local(pos, fwd)


func _spawn_mount_hoof_kick_vfx_local(pos: Vector3, fwd: Vector3) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var fx_root := Node3D.new()
	fx_root.name = "MountHoofKickFX"
	fx_root.position = pos + fwd * 1.25 + Vector3(0.0, 0.45, 0.0)
	var yaw: float = atan2(fwd.x, fwd.z)
	fx_root.rotation.y = yaw

	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 0.62
	ring_m.outer_radius = 0.90
	ring_m.rings = 18
	ring_m.ring_segments = 8
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.86, 0.32, 0.92)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.80, 0.24)
	ring_mat.emission_energy_multiplier = 2.3
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "HoofShockwaveRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.scale = Vector3(0.55, 0.35, 0.55)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	var spark_nodes: Array[MeshInstance3D] = []
	var spark_mats: Array[StandardMaterial3D] = []
	var spark_ends: Array[Vector3] = []
	for i in range(6):
		var is_wind: bool = (i % 2 == 1)
		var scol: Color = Color(0.56, 0.98, 0.74, 0.90) if is_wind else Color(1.0, 0.88, 0.34, 0.94)
		var sm := SphereMesh.new()
		sm.radius = 0.11 if is_wind else 0.13
		sm.height = sm.radius * 2.0
		sm.radial_segments = 8
		sm.rings = 4
		var smat := StandardMaterial3D.new()
		smat.albedo_color = scol
		smat.emission_enabled = true
		smat.emission = scol
		smat.emission_energy_multiplier = 2.1
		smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = smat
		var smi := MeshInstance3D.new()
		smi.name = "HoofShockSpark_%d" % i
		smi.mesh = sm
		smi.material_override = smat
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(smi)
		var fan_ang: float = lerpf(-0.95, 0.95, float(i) / 5.0)
		spark_nodes.append(smi)
		spark_mats.append(smat)
		spark_ends.append(Vector3(sin(fan_ang) * 1.95, randf_range(0.15, 0.75), cos(fan_ang) * 2.15))

	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3(2.45, 0.25, 2.45), 0.32).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.34)
	for i in range(spark_nodes.size()):
		tw.tween_property(spark_nodes[i], "position", spark_ends[i], 0.34).set_ease(Tween.EASE_OUT)
		tw.tween_property(spark_nodes[i], "scale", Vector3.ONE * 0.14, 0.34)
		tw.tween_property(spark_mats[i], "albedo_color:a", 0.0, 0.34)
	tw.chain().tween_callback(fx_root.queue_free)


func try_mount_dismount_vault() -> bool:
	if life_state != LifeState.MOUNTED or mount_vault_cd > 0.0:
		return false
	var origin: Vector3 = global_position
	var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	if fwd.length_squared() < 0.001:
		fwd = Vector3(0.0, 0.0, 1.0)
	fwd = fwd.normalized()

	mount_vault_cd = MOUNT_VAULT_COOLDOWN
	mount_spur_timer = 0.0
	mount_absorb_pool = 0.0
	mount_absorb_timer = 0.0
	_mount_spur_vfx_cd = 0.0
	is_mount_on_road = false
	_mount_road_dust_cd = 0.0
	mount_vault_empowered_timer = EMPOWERED_STRIKE_DURATION
	grant_empowered_strike("gale", "saddle_vault", EMPOWERED_STRIKE_DURATION)
	cancel_active_channels()
	remount_combat_cd = maxf(remount_combat_cd, 0.8)

	# Clean dismount without damage-stun penalty
	if NetworkManager.is_networked and not multiplayer.is_server():
		life_state = LifeState.HUMAN
		mount_channel_left = 0.0
		_refresh_state_visuals()
		_rpc_request_mount_vault.rpc_id(1)
	else:
		_set_mount_authority(false)
		if NetworkManager.is_networked and multiplayer.is_server():
			_rpc_mount_vault_fx.rpc(origin, fwd)

	# Lift cleanly above saddle pommel (+0.95m outdoors) so player sails over fences/walls and reaches Sky-Glider deploy height!
	var lift_y: float = 0.95
	var w3d := get_world_3d() if is_inside_tree() else null
	if w3d != null and w3d.direct_space_state != null:
		var rq := PhysicsRayQueryParameters3D.create(global_position + Vector3(0.0, 1.20, 0.0), global_position + Vector3(0.0, 2.95, 0.0), 1)
		rq.exclude = [get_rid()]
		rq.collide_with_areas = false
		rq.collide_with_bodies = true
		if not w3d.direct_space_state.intersect_ray(rq).is_empty():
			lift_y = 0.12
	global_position.y += lift_y
	velocity = fwd * MOUNT_VAULT_FWD_VEL + Vector3(0.0, MOUNT_VAULT_UP_VEL, 0.0)
	_play_attack_anim(["Jump_Idle", "HumanArmature|Jump"], 0.34)
	_play_mount_vault_fx_local(origin, fwd)
	AudioManager.play_sfx_3d("mount_vault_empowered", global_position, -3.0)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		var sv_msg := "🐴 Saddle Vault! Empowered Strike +20% (3.0s)" if GameConfig.ui_language == "en" else "🐴 พุ่งลงหลังม้า! นัดถัดไปแรงขึ้น +20% (3.0 วิ)"
		world_ref.hud.call("push_combat_popup", sv_msg, Color(1.0, 0.90, 0.42))
	emit_signal("stats_changed", self)
	return true


func try_mount_saddle_vault() -> bool:
	return try_mount_dismount_vault()


func _play_mount_vault_fx_local(pos: Vector3, fwd: Vector3) -> void:
	AudioManager.play_sfx_3d("mount_saddle_vault", pos + Vector3(0.0, 1.2, 0.0), -0.8)
	if world_ref != null:
		if world_ref.has_method("spawn_aoe_ring"):
			world_ref.call("spawn_aoe_ring", pos + Vector3(0.0, 0.35, 0.0), Color(1.0, 0.86, 0.34), 2.8)
		if world_ref.has_method("spawn_vfx_burst"):
			world_ref.call("spawn_vfx_burst", pos + Vector3(0.0, 1.05, 0.0), Color(1.0, 0.92, 0.56), 1.05)
	_spawn_mount_vault_vfx_local(pos, fwd)


func _spawn_mount_vault_vfx_local(pos: Vector3, fwd: Vector3) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var fx_root := Node3D.new()
	fx_root.name = "MountSaddleVaultFX"
	fx_root.position = pos + Vector3(0.0, 0.95, 0.0)

	# Golden saddle-launch torus ring (explicit StandardMaterial3D, NULL_MAT=0!)
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 0.64
	ring_m.outer_radius = 0.88
	ring_m.rings = 18
	ring_m.ring_segments = 10
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.36, 0.92)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.82, 0.26)
	ring_mat.emission_energy_multiplier = 2.2
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_m.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "SaddleVaultRing"
	ring_mi.mesh = ring_m
	ring_mi.material_override = ring_mat
	ring_mi.scale = Vector3(0.55, 0.35, 0.55)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	# Breezy upward golden-cream wind arcs
	var puff_nodes: Array[MeshInstance3D] = []
	var puff_mats: Array[StandardMaterial3D] = []
	var puff_ends: Array[Vector3] = []
	for i in range(6):
		var pm := SphereMesh.new()
		pm.radius = 0.12
		pm.height = 0.24
		pm.radial_segments = 8
		pm.rings = 4
		var pmat := StandardMaterial3D.new()
		pmat.albedo_color = Color(1.0, 0.95, 0.72, 0.88)
		pmat.emission_enabled = true
		pmat.emission = Color(1.0, 0.88, 0.42)
		pmat.emission_energy_multiplier = 1.55
		pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		pm.material = pmat
		var pmi := MeshInstance3D.new()
		pmi.name = "VaultWindPuff_%d" % i
		pmi.mesh = pm
		pmi.material_override = pmat
		pmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(pmi)
		var ang: float = (TAU * float(i)) / 6.0
		puff_nodes.append(pmi)
		puff_mats.append(pmat)
		puff_ends.append(Vector3(cos(ang) * 1.45, randf_range(0.65, 1.45), sin(ang) * 1.45) + fwd * 0.65)

	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3(2.45, 0.22, 2.45), 0.38).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mi, "position:y", 0.45, 0.38).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.40)
	for i in range(puff_nodes.size()):
		tw.tween_property(puff_nodes[i], "position", puff_ends[i], 0.42).set_ease(Tween.EASE_OUT)
		tw.tween_property(puff_nodes[i], "scale", Vector3.ONE * 0.16, 0.42)
		tw.tween_property(puff_mats[i], "albedo_color:a", 0.0, 0.42)
	tw.chain().tween_callback(fx_root.queue_free)


func try_chicken_flutter_dash(cam_yaw: float) -> bool:
	if life_state != LifeState.CHICKEN or chicken_dash_cd > 0.0:
		return false
	var fwd := Vector3(-sin(cam_yaw), 0.0, -cos(cam_yaw)).normalized()
	if fwd.length_squared() < 0.01:
		fwd = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
	chicken_dash_cd = CHICKEN_DASH_COOLDOWN
	try_check_perfect_dodge("projectile")
	_chicken_dash_dir = fwd
	_chicken_dash_timer = 0.28
	velocity.x = fwd.x * 21.5
	velocity.z = fwd.z * 21.5
	velocity.y = 5.4
	_visual_yaw = atan2(fwd.x, fwd.z)
	if _chicken_anim != null and _chicken_anim.has_animation("Jump"):
		_chicken_anim.play("Jump", 0.06)
	_play_chicken_flutter_dash_fx(global_position, fwd)
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_rpc_chicken_dash_fx.rpc(global_position, fwd)
		else:
			_rpc_notify_chicken_dash.rpc_id(1, global_position, fwd)
	emit_signal("stats_changed", self)
	return true


func _play_chicken_flutter_dash_fx(pos: Vector3, fwd_dir: Vector3) -> void:
	var dash_sfx := "chicken_flutter_dash" if AudioManager.get_stream("chicken_flutter_dash") != null else "chicken_buk"
	AudioManager.play_sfx_3d(dash_sfx, pos, -1.5)
	if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
		world_ref.call("spawn_vfx_burst", pos + Vector3(0.0, 0.55, 0.0), Color(0.42, 0.94, 1.0), 1.05)
		world_ref.call("spawn_vfx_burst", pos + Vector3(0.0, 0.45, 0.0), Color(0.96, 0.99, 1.0), 0.78)
	_spawn_chicken_feather_burst_local(pos, fwd_dir)


func _spawn_chicken_feather_burst_local(pos: Vector3, fwd_dir: Vector3) -> void:
	if DisplayServer.get_name() == "headless" or not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	for i in range(9):
		var is_cyan := (i % 2 == 0)
		var col := Color(0.42, 0.94, 1.0, 0.95) if is_cyan else Color(0.98, 0.99, 1.0, 0.95)
		var sm := SphereMesh.new()
		sm.radius = 0.09
		sm.height = 0.18
		sm.radial_segments = 8
		sm.rings = 5
		var mat := StandardMaterial3D.new()
		mat.albedo_color = col
		mat.emission_enabled = true
		mat.emission = col
		mat.emission_energy_multiplier = 1.65
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = sm
		mi.scale = Vector3(1.55, 0.45, 0.70)
		mi.position = pos + Vector3(randf_range(-0.28, 0.28), randf_range(0.32, 0.72), randf_range(-0.28, 0.28))
		mi.rotation_degrees = Vector3(randf_range(-40.0, 40.0), randf_range(0.0, 360.0), randf_range(-50.0, 50.0))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		host_parent.add_child(mi)
		var ang := (TAU * float(i)) / 9.0 + randf_range(-0.25, 0.25)
		var end_p := mi.position + Vector3(cos(ang) * 1.45, randf_range(0.45, 1.25), sin(ang) * 1.45) - fwd_dir * 0.95
		var tw := mi.create_tween()
		tw.set_parallel(true)
		tw.tween_property(mi, "position", end_p, 0.48).set_ease(Tween.EASE_OUT)
		tw.tween_property(mi, "rotation_degrees:y", mi.rotation_degrees.y + randf_range(-240.0, 240.0), 0.48)
		tw.tween_property(mi, "scale", Vector3.ONE * 0.15, 0.48)
		tw.tween_property(mat, "albedo_color:a", 0.0, 0.48)
		tw.chain().tween_callback(mi.queue_free)


func _compute_move_ability_cooldown() -> float:
	var cdef := get_class_def()
	var harm_move_cd := 0.85 if get_active_build_harmony() == "meadow_tempest" else 1.0
	return float(cdef["move_ability"]["cooldown"]) * (1.0 - 0.06 * float(ability_rarity)) * (0.80 if has_perk("arcane_haste") else 1.0) * (0.82 if active_scroll_id == "gale_scroll" else 1.0) * (SUN_SPHINX_CD_MULT if sun_sphinx_blessing else 1.0) * (0.92 if titan_aegis_blessing else 1.0) * harm_move_cd


func _apply_movement_ability_passive_authority(cls_id: String = "") -> void:
	var eff_cls: String = class_id if cls_id.is_empty() else cls_id
	match eff_cls:
		"mage":
			arcane_flow_stacks = mini(3, arcane_flow_stacks + 1)
			_arcane_flow_timer = 8.0
			armor = minf(max_armor, armor + 65.0)
		"assassin":
			_speed_boost_timer = maxf(_speed_boost_timer, 2.4)
			fire_cd *= 0.75
			ambush_primed = true
		"hunter":
			_speed_boost_timer = maxf(_speed_boost_timer, 1.8)


@rpc("any_peer", "reliable")
func _rpc_request_movement_ability() -> void:
	if multiplayer != null and multiplayer.is_server() and _is_valid_rpc_sender() and life_state == LifeState.HUMAN and move_ab_cd <= 0.0:
		move_ab_cd = _compute_move_ability_cooldown()
		telemetry_move_ab_casts += 1
		_apply_movement_ability_passive_authority(class_id)
		if world_ref != null and world_ref.has_method("advance_royal_contract"):
			world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)
		sync_inventory_now()
		sync_meta_state_to_clients()


func try_movement_ability(cam_yaw: float, cam_pitch: float) -> void:
	if life_state == LifeState.ELIMINATED or is_movement_locked_by_duel_countdown():
		return
	if life_state == LifeState.CHICKEN:
		try_chicken_flutter_dash(cam_yaw)
		return
	if life_state == LifeState.MOUNTED:
		try_mount_gallop_spur()
		return
	# Wave 2 Mage: pressing [Shift] again mid-Soar cancels Soar cleanly with smooth air control!
	if life_state == LifeState.HUMAN and class_id == "mage" and _soar_timer > 0.0:
		cancel_soar()
		return
	if move_ab_cd > 0.0:
		return
	cancel_active_channels()
	if is_gliding:
		try_toggle_glider(false)

	move_ab_cd = _compute_move_ability_cooldown()
	telemetry_move_ab_casts += 1
	try_check_perfect_dodge("projectile")
	_aim_yaw = cam_yaw
	_aim_pitch = cam_pitch
	var fwd := Vector3(-sin(cam_yaw), 0.0, -cos(cam_yaw)).normalized()
	AudioManager.play_sfx_3d("ability_dash", global_position)

	match class_id:
		"warrior": # Heroic Leap — pitch-scaled arc (look up -> high roof/hill jump, look flat -> brisk forward lunge!)
			var pitch_t: float = clampf((cam_pitch + 0.25) / 1.05, 0.0, 1.0)
			var leap_fwd_spd: float = lerpf(21.5, 13.5, pitch_t)
			var leap_up_spd: float = lerpf(10.5, 19.2, pitch_t)
			velocity = fwd * leap_fwd_spd + Vector3(0.0, leap_up_spd, 0.0)
			_leap_slam_pending = true
			_play_attack_anim(["Jump_Idle", "HumanArmature|Jump"])
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx_all"):
				world_ref.call("spawn_class_ability_vfx_all", "warrior", "move", global_position, fwd)
		"mage": # Soar (+ Arcane Flow stack + Thermal-Draft Shield!)
			_soar_timer = 2.0
			_soar_vfx_accum = 0.0
			_apply_movement_ability_passive_authority("mage")
			AudioManager.play_sfx_3d("mage_soar_gust", global_position, -3.5)
			if is_local_player:
				AudioManager.play_sfx_3d("arcane_flow_stack", global_position, -4.5)
			emit_signal("stats_changed", self)
			_play_attack_anim(["Jump_Idle", "HumanArmature|Jump"])
			AudioManager.play_sfx_3d("wing_flap", global_position, -4.0)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx_all"):
				world_ref.call("spawn_class_ability_vfx_all", "mage", "move", global_position, fwd)
		"assassin": # Blink (+ Shadow Swiftness, faster fire recovery & primed Phantom Ambush strike; collision-safe raycast!)
			var start_pos := global_position + Vector3(0, 1.0, 0)
			var dest := start_pos + fwd * 14.5
			var space_b := get_world_3d().direct_space_state if is_inside_tree() else null
			if space_b != null:
				var rq := PhysicsRayQueryParameters3D.create(start_pos, dest, 1)
				rq.collide_with_areas = false
				rq.collide_with_bodies = true
				rq.exclude = [get_rid()]
				var bhit := space_b.intersect_ray(rq)
				if not bhit.is_empty():
					var hit_p: Vector3 = bhit["position"]
					var safe_dist := maxf(0.0, start_pos.distance_to(hit_p) - 0.55)
					dest = start_pos + fwd * safe_dist
			var th := TerrainMath.get_height(dest.x, dest.z)
			global_position = Vector3(dest.x, maxf(dest.y - 1.0, th + 0.1), dest.z)
			var was_primed := ambush_primed
			_apply_movement_ability_passive_authority("assassin")
			AudioManager.play_sfx_3d("assassin_shadow_chime", global_position, -3.5)
			if not was_primed and is_local_player:
				AudioManager.play_sfx("phantom_ambush_ready", -4.0)
			emit_signal("stats_changed", self)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx_all"):
				world_ref.call("spawn_class_ability_vfx_all", "assassin", "move", start_pos, global_position + Vector3(0, 1.0, 0))
		"hunter": # Dodge Roll
			velocity = fwd * 21.0 + Vector3(0.0, 3.5, 0.0)
			_apply_movement_ability_passive_authority("hunter")
			_play_attack_anim(["Dodge_Forward", "HumanArmature|Roll"])
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx_all"):
				world_ref.call("spawn_class_ability_vfx_all", "hunter", "move", global_position, fwd)
	if world_ref != null:
		if NetworkManager.is_networked and not multiplayer.is_server():
			if is_local_player and world_ref.has_method("apply_client_contract_progress_local"):
				world_ref.call("apply_client_contract_progress_local", "use_abilities", 1.0)
		elif world_ref.has_method("advance_royal_contract"):
			world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_movement_ability.rpc_id(1)
	elif NetworkManager.is_networked and multiplayer.is_server():
		sync_inventory_now()
		sync_meta_state_to_clients()


func try_toggle_mount(want_mount: bool = true, instant: bool = false) -> void:
	if life_state == LifeState.CHICKEN or life_state == LifeState.ELIMINATED:
		return
	if not want_mount:
		if mount_channel_left > 0.0:
			mount_channel_left = 0.0
			emit_signal("stats_changed", self)
		if life_state != LifeState.MOUNTED:
			return
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_mount.rpc_id(1, false)
		else:
			_set_mount_authority(false)
		return
	if life_state == LifeState.MOUNTED:
		return
	if is_ziplining:
		return
	if remount_combat_cd > 0.0:
		if is_local_player:
			AudioManager.play_sfx("ui_click", -7.5, 0.0)
		return
	if mount_channel_left > 0.0:
		return
	if is_gliding:
		try_toggle_glider(false)
	potion_channel_left = 0.0
	potion_channel_kind = ""
	shrine_channel_left = 0.0
	shrine_channel_label = ""
	var do_instant := instant or (GameConfig.match_pace == "explore")
	if do_instant:
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_mount.rpc_id(1, true)
		else:
			_set_mount_authority(true)
		return
	mount_channel_total = 0.75
	mount_channel_left = mount_channel_total
	if is_local_player:
		AudioManager.play_sfx("horse_gallop", -9.0, 0.05, 1.15)
	emit_signal("stats_changed", self)


func _can_start_potion(is_hp: bool) -> bool:
	if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
		return false
	if potion_use_cd > 0.0 or potion_channel_left > 0.0:
		return false
	if is_hp:
		return hp_potions > 0 and hp < max_hp
	return armor_potions > 0 and armor < max_armor


func try_use_potion(kind: Variant, instant: bool = false) -> void:
	if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
		return
	var is_hp := false
	if kind is bool:
		is_hp = bool(kind)
	else:
		var kstr := String(kind).to_lower()
		is_hp = (kstr == "hp" or kstr == "health" or kstr == "true")
	if not _can_start_potion(is_hp):
		if is_local_player and potion_use_cd > 0.0 and ((is_hp and hp_potions > 0 and hp < max_hp) or ((not is_hp) and armor_potions > 0 and armor < max_armor)):
			AudioManager.play_sfx("ui_click", -8.5, 0.0)
		return
	if instant:
		potion_channel_left = 0.0
		potion_channel_kind = ""
		if NetworkManager.is_networked and not multiplayer.is_server():
			potion_use_cd = 3.0
			_rpc_request_potion.rpc_id(1, is_hp)
		else:
			_complete_potion_channel_authority(is_hp)
		return
	mount_channel_left = 0.0
	shrine_channel_left = 0.0
	shrine_channel_label = ""
	potion_channel_total = 1.15
	potion_channel_left = potion_channel_total
	potion_channel_kind = "hp" if is_hp else "armor"
	if is_local_player:
		AudioManager.play_sfx("elixir_flask_clink", -5.0, 0.04)
	emit_signal("stats_changed", self)


func try_emote(emote_id: String = "cheer") -> void:
	if life_state == LifeState.ELIMINATED or _emote_cd > 0.0:
		return
	_emote_cd = 2.6
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_emote.rpc_id(1, emote_id)
	else:
		_play_emote_authority(emote_id)


func _play_emote_authority(emote_id: String = "cheer") -> void:
	if NetworkManager.is_networked:
		_rpc_play_emote.rpc(life_state == LifeState.CHICKEN, emote_id)
	else:
		_execute_emote_local(life_state == LifeState.CHICKEN, emote_id)


func get_passive_live_status() -> Dictionary:
	match class_id:
		"warrior":
			var regen_on := (life_state == LifeState.HUMAN and _out_of_combat_timer >= 3.0 and armor < max_armor)
			return {
				"active": regen_on,
				"badge": GameConfig.tr_keyed("🛡️ Armor Regen +18/s", "🛡️ ฟื้นเกราะ +18/วิ") if regen_on else GameConfig.tr_keyed("Battle Forged", "เกราะพร้อมรบ"),
				"color": Color(0.45, 0.94, 0.72) if regen_on else Color(1.0, 0.90, 0.54)
			}
		"mage":
			var has_flow := (arcane_flow_stacks > 0)
			return {
				"active": has_flow,
				"badge": (GameConfig.tr_keyed("✨ Cast Haste +%d%% (x%d)", "✨ ร่ายไว +%d%% (x%d)") % [arcane_flow_stacks * 6, arcane_flow_stacks]) if has_flow else GameConfig.tr_keyed("Potion +30% / Arcane Flow", "ยา +30% / ร่ายเวทสะสมไว"),
				"color": Color(0.56, 0.92, 1.0) if has_flow else Color(1.0, 0.90, 0.54)
			}
		"assassin":
			return {
				"active": ambush_primed,
				"badge": GameConfig.tr_keyed("🗡️ Ambush Primed +25%!", "🗡️ ลอบโจมตีพร้อม +25%!") if ambush_primed else (GameConfig.tr_keyed("💨 Phantom Haste", "💨 เคลื่อนที่ไว") if _speed_boost_timer > 0.0 else GameConfig.tr_keyed("Charging Ambush", "ชาร์จลอบสังหาร")),
				"color": Color(0.88, 0.62, 1.0) if ambush_primed else Color(1.0, 0.90, 0.54)
			}
		"hunter":
			var fast_bow := (_speed_boost_timer > 0.0)
			var off_road := (TerrainMath.get_road_weight(global_position.x, global_position.z) < 0.25)
			return {
				"active": fast_bow or off_road,
				"badge": GameConfig.tr_keyed("🏹 Rapid Bow +25%!", "🏹 ยิงธนูไว +25%!") if fast_bow else (GameConfig.tr_keyed("🌿 Wild Trail +12%", "🌿 วิ่งป่า +10%") if off_road else GameConfig.tr_keyed("Wild Trail", "เส้นทางพราน")),
				"color": Color(0.48, 0.96, 0.62) if (fast_bow or off_road) else Color(1.0, 0.90, 0.54)
			}
	return {"active": false, "badge": "", "color": Color(1.0, 0.90, 0.54)}


func _execute_emote_local(is_chicken: bool, emote_id: String = "cheer") -> void:
	if is_chicken:
		_emote_timer = 1.35
		var c_clips: Array = ["Emote_HappySpin", "Emote_Dance", "Jump"]
		if emote_id in ["taunt", "dance", "thanks", "love", "wave"]:
			c_clips = ["Emote_Dance", "Emote_HappySpin", "Jump"]
		_active_emote_clip = String(c_clips[0])
		if is_on_floor():
			velocity.y = maxf(velocity.y, 4.4)
		if _chicken_anim != null:
			for ccl in c_clips:
				if _chicken_anim.has_animation(ccl):
					_active_emote_clip = String(ccl)
					_chicken_anim.play(ccl, 0.08)
					break
		if emote_id == "cluck":
			var em_cluck := "chicken_buk" if AudioManager.get_stream("chicken_buk") != null else "chicken_cluck"  # chicken_cluck is the 14.5 s song loop
			AudioManager.play_sfx_3d(em_cluck, global_position)
		else:
			AudioManager.play_sfx_3d("chicken_emote_dance", global_position, -2.0)
	else:
		var clip_order: Array = ["Emote_Cheer", "Attack", "Jump_Idle"]
		_emote_timer = 1.15
		match emote_id:
			"thanks", "love", "wave":
				clip_order = ["Emote_Wave", "Emote_Cheer", "Idle"]
				_emote_timer = 1.25
			"taunt", "dance":
				clip_order = ["Emote_Dance", "Emote_Cheer", "Attack"]
				_emote_timer = 1.35
			_:
				clip_order = ["Emote_Cheer", "Jump_Idle", "Attack"]
				if is_on_floor():
					velocity.y = maxf(velocity.y, 3.6)
		_active_emote_clip = String(clip_order[0])
		_play_attack_anim(clip_order, _emote_timer)
		match emote_id:
			"cluck":
				AudioManager.play_sfx_3d("chicken_buk", global_position, -2.0)
			"taunt":
				AudioManager.play_sfx_3d("axe_swing", global_position, -2.0)
			"thanks", "wave":
				AudioManager.play_sfx_3d("emote_wave_chime", global_position, -2.5)
			"love", "flex":
				AudioManager.play_sfx_3d("emote_sparkle", global_position, -2.0)
			"dance":
				AudioManager.play_sfx_3d("sailor_whistle_cheer", global_position, -2.5)
			_:
				AudioManager.play_sfx_3d("emote_cheer", global_position, -3.0)
		if not is_bot and world_ref != null and world_ref.has_method("get_alive_teammate"):
			var mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id)
			if is_instance_valid(mate):
				var replied := false
				if mate.is_bot and mate.has_method("react_to_ally_emote"):
					replied = bool(mate.call("react_to_ally_emote", global_position))
				elif global_position.distance_to(mate.global_position) <= 28.0:
					replied = true
				if replied and world_ref.has_method("trigger_duo_harmony_combo"):
					world_ref.call("trigger_duo_harmony_combo", self, mate)
	if world_ref != null and world_ref.has_method("spawn_emote_vfx"):
		var col: Color = Color(0.35, 0.88, 1.0) if is_chicken else get_class_def()["color"]
		var banner := "🐔 CLUCK ROYALE!" if is_chicken else "👑 ROYAL EMOTE!"
		if not is_chicken:
			for ch in GameConfig.EMOTE_CHOICES:
				if String(ch["id"]) == emote_id:
					banner = String(ch["banner"])
					break
		world_ref.call("spawn_emote_vfx", global_position + Vector3(0.0, 1.35 if is_chicken else 2.25, 0.0), banner, col)


func try_inspect_weapon() -> bool:
	if life_state != LifeState.HUMAN or _inspect_cd > 0.0:
		return false
	_inspect_cd = 2.2
	_play_attack_anim(["Attack", "Idle", "HumanArmature|Idle"])
	AudioManager.play_sfx_3d("weapon_inspect_flourish" if weapon_rarity >= 3 else "weapon_inspect", global_position + Vector3(0.0, 1.3, 0.0), -2.5)
	var cdef := get_weapon_def()
	var ridx := clampi(weapon_rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
	var rtier: Dictionary = GameConfig.RARITY_TIERS[ridx]
	var rcol: Color = rtier["color"]
	var w_title := String(cdef.get("mythic_weapon_name", cdef["weapon_name"])) if ridx >= 3 else String(cdef["weapon_name"])
	var dmg_val := int(round(float(cdef["damage"]) * float(rtier["mult"])))
	var stars := "★".repeat(ridx + 1)
	if world_ref != null:
		if world_ref.has_method("spawn_cast_flash"):
			world_ref.call("spawn_cast_flash", global_position + Vector3(0.0, 1.45, 0.0), rcol)
		if is_local_player and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", "⚔️ %s (%s %s) • %d DMG" % [w_title, String(rtier["name"]), stars, dmg_val], rcol)
	return true


func try_deploy_campfire() -> bool:
	if (life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED) or campfire_cooldown > 0.0:
		return false
	if campfire_charges <= 0 and shards < 35:
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 Field Campfire requires 35 Shards!", "🔥 กองไฟสนามต้องใช้ 35 Shards!"), Color(1.0, 0.56, 0.28))
		return false
	var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
	if fwd.length_squared() < 0.01:
		fwd = Vector3.FORWARD
	var target_pos := global_position + fwd * 2.3
	if NetworkManager.is_networked and not multiplayer.is_server():
		campfire_cooldown = 42.0
		_rpc_request_campfire.rpc_id(1, target_pos)
		return true
	return _deploy_campfire_authority(target_pos)


func _deploy_campfire_authority(deploy_pos: Vector3) -> bool:
	if (life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED) or campfire_cooldown > 0.0:
		return false
	if campfire_charges > 0:
		campfire_charges -= 1
	elif shards >= 35:
		shards -= 35
	else:
		return false
	campfire_cooldown = 42.0
	campfires_deployed += 1
	if world_ref != null and world_ref.has_method("spawn_portable_campfire_authority"):
		world_ref.call("spawn_portable_campfire_authority", entity_id, team_id, deploy_pos, display_name)
	sync_inventory_now()
	return true


func try_deploy_field_anvil() -> bool:
	if (life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED) or field_anvil_cooldown > 0.0:
		if is_local_player and field_anvil_cooldown > 0.0 and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ Field Anvil on cooldown (%ds)", "⏳ ทั่งหลอมพกพากำลังคูลดาวน์ (%d วิ)") % int(ceil(field_anvil_cooldown)), Color(0.68, 0.90, 1.0))
		return false
	if shards < FIELD_ANVIL_COST:
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("⚒️ Field Anvil requires %d Shards! (Have %d)", "⚒️ ทั่งหลอมพกพา (Field Anvil) ต้องใช้ %d Shards! (มี %d)") % [FIELD_ANVIL_COST, shards], Color(1.0, 0.72, 0.34))
		return false
	var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
	if fwd.length_squared() < 0.01:
		fwd = Vector3.FORWARD
	var target_pos := global_position + fwd * 2.5
	if NetworkManager.is_networked and not multiplayer.is_server():
		field_anvil_cooldown = FIELD_ANVIL_COOLDOWN
		_rpc_request_field_anvil.rpc_id(1, target_pos)
		return true
	return _deploy_field_anvil_authority(target_pos)


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_field_anvil(deploy_pos: Vector3) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_deploy_field_anvil_authority(deploy_pos)


func _deploy_field_anvil_authority(deploy_pos: Vector3) -> bool:
	if (life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED) or field_anvil_cooldown > 0.0:
		return false
	if shards < FIELD_ANVIL_COST:
		return false
	shards -= FIELD_ANVIL_COST
	field_anvil_cooldown = FIELD_ANVIL_COOLDOWN
	field_anvils_deployed += 1
	if world_ref != null and world_ref.has_method("spawn_field_anvil_authority"):
		world_ref.call("spawn_field_anvil_authority", entity_id, team_id, deploy_pos, display_name)
	sync_inventory_now()
	emit_signal("stats_changed", self)
	return true


func _ensure_storm_ward_aura() -> void:
	if is_instance_valid(_storm_ward_aura):
		return
	var mesh := SphereMesh.new()
	mesh.radius = 0.92
	mesh.height = 1.92
	mesh.radial_segments = 24
	mesh.rings = 14
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.38, 0.96, 1.0, 0.11)
	mat.emission_enabled = true
	mat.emission = Color(0.42, 0.94, 1.0)
	mat.emission_energy_multiplier = 0.95
	mat.rim_enabled = true
	mat.rim = 0.85
	mat.rim_tint = 0.92
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_BACK
	mat.roughness = 0.18
	mesh.material = mat
	_storm_ward_aura = MeshInstance3D.new()
	_storm_ward_aura.name = "StormWardOvershieldAura"
	_storm_ward_aura.mesh = mesh
	_storm_ward_aura.material_override = mat
	_storm_ward_aura.position = Vector3(0.0, 1.0, 0.0)
	_storm_ward_aura.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_storm_ward_aura.visible = false

	# Pass 2: Crisp rotating golden-cyan ward rings around waist & base so hero's face stays 100% clear!
	var ring_m := TorusMesh.new()
	ring_m.inner_radius = 0.82
	ring_m.outer_radius = 0.89
	ring_m.rings = 28
	ring_m.ring_segments = 10
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(0.44, 0.98, 1.0, 0.88)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(0.36, 0.96, 1.0)
	ring_mat.emission_energy_multiplier = 2.4
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_m.material = ring_mat
	var ring_eq := MeshInstance3D.new()
	ring_eq.name = "StormWardEquatorialRing"
	ring_eq.mesh = ring_m
	ring_eq.material_override = ring_mat
	ring_eq.rotation_degrees = Vector3(14.0, 0.0, 12.0)
	ring_eq.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_storm_ward_aura.add_child(ring_eq)

	var gold_m := TorusMesh.new()
	gold_m.inner_radius = 0.72
	gold_m.outer_radius = 0.78
	gold_m.rings = 24
	gold_m.ring_segments = 8
	var gold_mat := StandardMaterial3D.new()
	gold_mat.albedo_color = Color(1.0, 0.90, 0.42, 0.86)
	gold_mat.emission_enabled = true
	gold_mat.emission = Color(1.0, 0.84, 0.30)
	gold_mat.emission_energy_multiplier = 2.2
	gold_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	gold_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	gold_m.material = gold_mat
	var ring_base := MeshInstance3D.new()
	ring_base.name = "StormWardGoldHalo"
	ring_base.mesh = gold_m
	ring_base.material_override = gold_mat
	ring_base.position = Vector3(0.0, -0.78, 0.0)
	ring_base.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_storm_ward_aura.add_child(ring_base)

	add_child(_storm_ward_aura)


func apply_storm_ward_elixir_authority(dur: float = STORM_WARD_DURATION, shield_amt: float = STORM_WARD_OVERSHIELD) -> void:
	var has_frost_stack: bool = (island_blessing_id == "frost_ward" and island_blessing_timer > 0.0)
	_apply_storm_ward_local(dur, shield_amt, maxf(max_overshield_hp, shield_amt))
	if has_frost_stack:
		AudioManager.play_sfx_3d("storm_ward_cap_pulse", global_position + Vector3(0.0, 1.2, 0.0), -2.5)
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_storm_ward.rpc(storm_ward_timer, overshield_hp, max_overshield_hp)


func _apply_storm_ward_local(dur: float, cur_os: float, max_os: float) -> void:
	storm_ward_timer = maxf(storm_ward_timer, dur)
	max_overshield_hp = maxf(max_overshield_hp, max_os)
	overshield_hp = maxf(overshield_hp, cur_os)
	_ensure_storm_ward_aura()
	if is_instance_valid(_storm_ward_aura):
		_storm_ward_aura.visible = storm_ward_timer > 0.0
	AudioManager.play_sfx_3d("storm_ward_elixir_shimmer", global_position + Vector3(0.0, 1.2, 0.0), -1.0)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🛡️ Storm Ward Active! (-40%% Storm DMG 12s • +%d Overshield)", "🛡️ น้ำยาต้านพายุเปิดใช้งาน! (-40%% ดาเมจพายุ 12 วิ • +%d โล่เสริม Overshield)") % int(round(cur_os)), Color(0.42, 0.98, 1.0))
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_storm_ward(dur: float, cur_os: float, max_os: float) -> void:
	_apply_storm_ward_local(dur, cur_os, max_os)


func apply_rune_overclock_authority() -> String:
	var pool: Array[String] = []
	for rk in GameConfig.RUNES.keys():
		var rs := String(rk)
		if rs != rune_id:
			pool.append(rs)
	if not pool.is_empty():
		rune_id = pool[randi() % pool.size()]
	elif rune_id.is_empty() and not GameConfig.RUNES.is_empty():
		rune_id = String(GameConfig.RUNES.keys()[0])
	rune_cd = 0.0
	rune_overclock_stacks += 1
	AudioManager.play_sfx_3d("rune_overclock_hum", global_position + Vector3(0.0, 1.2, 0.0), -1.5)
	refresh_build_harmony_authority(true)
	sync_inventory_now()
	_sync_r60_buffs_to_clients()
	var rdef: Dictionary = GameConfig.RUNES.get(rune_id, {})
	var rname: String = String(rdef.get("name", rune_id)) if GameConfig.ui_language == "en" else String(rdef.get("thai", rune_id))
	var ro_pct: int = int(round((get_rune_overclock_mult() - 1.0) * 100.0))
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("💠 Rune Overclock x%d (+%d%% Power)! New Rune: %s (Ready!)", "💠 โอเวอร์คล็อกรูน x%d (+%d%% พลังรูน)! ได้รูน %s (CD พร้อมใช้!)") % [rune_overclock_stacks, ro_pct, rname], Color(0.62, 0.86, 1.0))
	emit_signal("stats_changed", self)
	return rune_id


func get_rune_overclock_mult() -> float:
	return 1.0 + 0.20 * float(mini(maxi(rune_overclock_stacks, 0), 3))


func apply_scroll_ascension_authority() -> int:
	if active_scroll_id.is_empty():
		match class_id:
			"warrior":
				apply_spirit_scroll("river_scroll")
			"mage":
				apply_spirit_scroll("star_scroll")
			"hunter":
				apply_spirit_scroll("gale_scroll")
			_:
				apply_spirit_scroll("flame_scroll")
	scroll_ascension_level = mini(3, scroll_ascension_level + 1)
	add_overcharge(20.0, "scroll_ascension")
	AudioManager.play_sfx_3d("scroll_ascension_empower", global_position + Vector3(0.0, 1.2, 0.0), -1.5)
	refresh_build_harmony_authority(true)
	sync_inventory_now()
	_sync_r60_buffs_to_clients()
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("✨ Scroll Ascended Lv.%d ★! (+%d%% Scroll & Harmony)", "✨ ยกระดับคัมภีร์ Lv.%d ★! (+%d%% พลังคัมภีร์ & Harmony)") % [scroll_ascension_level, scroll_ascension_level * 10], Color(1.0, 0.90, 0.36))
	emit_signal("stats_changed", self)
	return scroll_ascension_level


func get_scroll_ascension_mult() -> float:
	return 1.0 + 0.10 * float(clampi(scroll_ascension_level, 0, 3))


func try_use_tactical_special() -> bool:
	if life_state != LifeState.HUMAN or tactical_f_cd > 0.0 or is_movement_locked_by_duel_countdown():
		return false
	cancel_active_channels()
	if is_gliding:
		try_toggle_glider(false)
	if NetworkManager.is_networked and not multiplayer.is_server():
		tactical_f_cd = TACTICAL_F_COOLDOWN * (SUN_SPHINX_CD_MULT if sun_sphinx_blessing else 1.0)
		_rpc_request_tactical_special.rpc_id(1)
		emit_signal("stats_changed", self)
		return true
	return _execute_tactical_special_authority()


func _execute_tactical_special_authority() -> bool:
	if life_state != LifeState.HUMAN or tactical_f_cd > 0.0:
		return false
	cancel_active_channels()
	if is_gliding:
		_stow_glider_authority()
	tactical_f_cd = TACTICAL_F_COOLDOWN * (SUN_SPHINX_CD_MULT if sun_sphinx_blessing else 1.0)
	var origin := global_position
	var fwd_fallback := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
	if fwd_fallback.length_squared() < 0.01:
		fwd_fallback = Vector3.FORWARD
	var hits := 0
	var hit_chicken := false

	var tac_dmg_mult: float = get_duo_resonance_dmg_mult()
	match class_id:
		"warrior":
			shield_bash_timer = 1.0
			var bash_dmg: float = 95.0 * tac_dmg_mult
			if world_ref != null and "combatants" in world_ref:
				for c_raw in world_ref.combatants.values():
					if not (c_raw is Combatant) or not is_instance_valid(c_raw):
						continue
					var other := c_raw as Combatant
					if other == self or other.team_id == team_id or other.life_state == LifeState.ELIMINATED:
						continue
					if other.global_position.distance_to(origin) <= 4.0:
						var push_dir := Vector3(other.global_position.x - origin.x, 0.0, other.global_position.z - origin.z)
						push_dir = push_dir.normalized() if push_dir.length_squared() > 0.01 else fwd_fallback
						hit_chicken = hit_chicken or (other.life_state == LifeState.CHICKEN)
						_pending_damage_source = "Shield Bash"
						other.apply_damage_authority(bash_dmg, entity_id, other.global_position + Vector3(0.0, 1.15, 0.0), push_dir * 11.0, false, false)
						_pending_damage_source = ""
						hits += 1
			if world_ref != null:
				for wb_raw in _get_world_bosses_safe():
					if wb_raw is WorldBoss and is_instance_valid(wb_raw) and (wb_raw as WorldBoss).is_alive:
						var wb := wb_raw as WorldBoss
						if wb.global_position.distance_to(origin) <= 5.2:
							wb.apply_damage_authority(bash_dmg, entity_id, wb.global_position + Vector3(0.0, 1.8, 0.0))
							hits += 1
				if "world_builder" in world_ref and world_ref.world_builder != null and "training_dummies" in world_ref.world_builder:
					var d_list: Variant = world_ref.world_builder.get("training_dummies")
					if d_list is Array:
						for d_raw in (d_list as Array):
							if d_raw is Node3D and is_instance_valid(d_raw) and (d_raw as Node3D).has_method("take_prop_damage"):
								var d_nd := d_raw as Node3D
								if d_nd.visible and d_nd.global_position.distance_to(origin) <= 4.0:
									d_nd.call("take_prop_damage", bash_dmg, self, d_nd.global_position + Vector3(0.0, 1.05, 0.0), false, true)
									hits += 1
			if hits > 0 and world_ref != null and world_ref.has_method("_send_hit_feedback"):
				world_ref.call("_send_hit_feedback", entity_id, hit_chicken, false)
		"mage":
			var pulse_dmg: float = 75.0 * tac_dmg_mult
			var space_p := get_world_3d().direct_space_state if is_inside_tree() else null
			if world_ref != null and "combatants" in world_ref:
				for c_raw in world_ref.combatants.values():
					if not (c_raw is Combatant) or not is_instance_valid(c_raw):
						continue
					var other := c_raw as Combatant
					if other == self or other.team_id == team_id or other.life_state == LifeState.ELIMINATED:
						continue
					if other.global_position.distance_to(origin) <= 7.0:
						var push_dir := Vector3(other.global_position.x - origin.x, 0.0, other.global_position.z - origin.z)
						push_dir = push_dir.normalized() if push_dir.length_squared() > 0.01 else fwd_fallback
						hit_chicken = hit_chicken or (other.life_state == LifeState.CHICKEN)
						_pending_damage_source = "Arcane Pulse"
						other.apply_damage_authority(pulse_dmg, entity_id, other.global_position + Vector3(0.0, 1.15, 0.0), push_dir * 9.5, false, false)
						_pending_damage_source = ""
						if other.life_state != LifeState.ELIMINATED and not (other.class_id == "warrior" and other.knockback_immune_timer > 0.0):
							var e_start := other.global_position + Vector3(0.0, 1.0, 0.0)
							var e_dest := e_start + push_dir * 6.0
							if space_p != null:
								var rq := PhysicsRayQueryParameters3D.create(e_start, e_dest, 1)
								rq.collide_with_areas = false
								rq.collide_with_bodies = true
								rq.exclude = [get_rid(), other.get_rid()]
								var bhit := space_p.intersect_ray(rq)
								if not bhit.is_empty():
									var safe_d := maxf(0.0, e_start.distance_to(bhit["position"]) - 0.6)
									e_dest = e_start + push_dir * safe_d
							var d_xz := Vector2(e_dest.x, e_dest.z)
							if d_xz.length() > GameConfig.MAP_RADIUS - 4.0:
								d_xz = d_xz.normalized() * (GameConfig.MAP_RADIUS - 4.0)
								e_dest.x = d_xz.x
								e_dest.z = d_xz.y
							var th := TerrainMath.get_height(e_dest.x, e_dest.z)
							other.global_position = Vector3(e_dest.x, maxf(other.global_position.y, th + 0.1), e_dest.z)
							if NetworkManager.is_networked and multiplayer.is_server():
								other._rpc_resurrect_teleport.rpc(other.global_position, true)
						hits += 1
			if world_ref != null:
				for wb_raw in _get_world_bosses_safe():
					if wb_raw is WorldBoss and is_instance_valid(wb_raw) and (wb_raw as WorldBoss).is_alive:
						var wb := wb_raw as WorldBoss
						if wb.global_position.distance_to(origin) <= 8.2:
							wb.apply_damage_authority(pulse_dmg, entity_id, wb.global_position + Vector3(0.0, 1.8, 0.0))
							hits += 1
				if "world_builder" in world_ref and world_ref.world_builder != null and "training_dummies" in world_ref.world_builder:
					var d_list: Variant = world_ref.world_builder.get("training_dummies")
					if d_list is Array:
						for d_raw in (d_list as Array):
							if d_raw is Node3D and is_instance_valid(d_raw) and (d_raw as Node3D).has_method("take_prop_damage"):
								var d_nd := d_raw as Node3D
								if d_nd.visible and d_nd.global_position.distance_to(origin) <= 7.0:
									d_nd.call("take_prop_damage", pulse_dmg, self, d_nd.global_position + Vector3(0.0, 1.05, 0.0), false, false)
									hits += 1
			if hits > 0:
				add_overcharge(12.0, "arcane_pulse")
				if world_ref != null and world_ref.has_method("_send_hit_feedback"):
					world_ref.call("_send_hit_feedback", entity_id, hit_chicken, false)
		"hunter":
			scout_flare_timer = 6.0
			_share_scout_flare_to_teammates(6.0)
		"assassin":
			smoke_veil_timer = 3.5
			smoke_veil_center = origin
			AudioManager.play_sfx_3d("marsh_mist_cloak", origin, -3.5)

	if NetworkManager.is_networked:
		_rpc_tactical_special_fx.rpc(class_id, origin)
	else:
		_play_tactical_special_fx_local(class_id, origin)

	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		var tdef: Dictionary = GameConfig.CLASS_TACTICAL_SPECIAL.get(class_id, {})
		var t_col: Color = tdef.get("color", Color(1.0, 0.90, 0.44))
		var pop_txt := "%s %s!" % [String(tdef.get("icon", "✨")), String(tdef.get("en", tdef.get("name", "Tactical"))) if GameConfig.ui_language == "en" else String(tdef.get("name", "Tactical"))]
		match class_id:
			"warrior":
				pop_txt = GameConfig.tr_keyed("🛡️ Shield Bash! (-35%% DMG 1s%s)", "🛡️ โล่กระแทก! (-35%% DMG 1 วิ%s)") % ((GameConfig.tr_keyed(" • Hit %d!", " • โดน %d!") % hits) if hits > 0 else "")
			"mage":
				pop_txt = (GameConfig.tr_keyed("🌀 Arcane Pulse! (+12%% Overcharge • Hit %d!)", "🌀 คลื่นผลักเวท! (+12%% Overcharge • โดน %d!)") % hits) if hits > 0 else GameConfig.tr_keyed("🌀 Arcane Pulse! (7m)", "🌀 คลื่นผลักเวท! (7 ม.)")
			"hunter":
				pop_txt = GameConfig.tr_keyed("🏹 Scout Flare! (Reveals foes 55m • 6s)", "🏹 ศรพลุสอดแนม! (เผยศัตรู 55 ม. • 6 วิ)")
			"assassin":
				pop_txt = GameConfig.tr_keyed("💨 Smoke Veil! (+18%% Speed • 3.5s)", "💨 ม่านควันลวงตา! (+18%% ไว • 3.5 วิ)")
		world_ref.hud.call("push_combat_popup", pop_txt, t_col)
	sync_meta_state_to_clients()
	refresh_build_harmony_authority(true)
	if world_ref != null and world_ref.has_method("advance_royal_contract"):
		world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)
	emit_signal("stats_changed", self)
	return true


func _share_scout_flare_to_teammates(duration: float) -> void:
	if world_ref == null or duration <= 0.0:
		return
	var shared: Array[Combatant] = []
	if world_ref.has_method("get_alive_teammate"):
		var mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id) as Combatant
		if is_instance_valid(mate) and mate != self and mate.life_state != LifeState.ELIMINATED:
			mate.scout_flare_timer = maxf(mate.scout_flare_timer, duration)
			mate.emit_signal("stats_changed", mate)
			shared.append(mate)
	if "combatants" in world_ref:
		for c_raw in world_ref.combatants.values():
			if c_raw is Combatant and is_instance_valid(c_raw):
				var ally := c_raw as Combatant
				if ally != self and ally.team_id == team_id and ally.life_state != LifeState.ELIMINATED and not (ally in shared):
					ally.scout_flare_timer = maxf(ally.scout_flare_timer, duration)
					ally.emit_signal("stats_changed", ally)
					shared.append(ally)


func _play_tactical_special_fx_local(cls_id: String, origin: Vector3) -> void:
	AudioManager.play_sfx_3d("class_tactical_f", origin + Vector3(0.0, 1.2, 0.0), -1.5)
	_play_attack_or_upper_blend(["Attack_" + _get_weapon_anim_suffix(), "Attack", "Spellcast_Shoot"], 0.34)
	match cls_id:
		"warrior":
			shield_bash_timer = maxf(shield_bash_timer, 1.0)
			if world_ref != null:
				if world_ref.has_method("spawn_aoe_ring"):
					world_ref.call("spawn_aoe_ring", origin + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.84, 0.28), 4.0)
				if world_ref.has_method("spawn_vfx_burst"):
					world_ref.call("spawn_vfx_burst", origin + Vector3(0.0, 1.15, 0.0), Color(1.0, 0.88, 0.34), 1.65)
			_spawn_tactical_ring_vfx_local(origin + Vector3(0.0, 1.0, 0.0), Color(1.0, 0.84, 0.26), 0.7, 4.0, 0.36)
		"mage":
			if world_ref != null:
				if world_ref.has_method("spawn_aoe_ring"):
					world_ref.call("spawn_aoe_ring", origin + Vector3(0.0, 0.24, 0.0), Color(0.32, 0.94, 0.98), 7.0)
				if world_ref.has_method("spawn_vfx_burst"):
					world_ref.call("spawn_vfx_burst", origin + Vector3(0.0, 1.15, 0.0), Color(0.68, 0.38, 1.0), 2.15)
			_spawn_tactical_ring_vfx_local(origin + Vector3(0.0, 1.05, 0.0), Color(0.34, 0.94, 1.0), 0.85, 7.0, 0.44)
			_spawn_tactical_ring_vfx_local(origin + Vector3(0.0, 1.18, 0.0), Color(0.70, 0.38, 1.0), 0.55, 5.4, 0.38)
		"hunter":
			scout_flare_timer = maxf(scout_flare_timer, 6.0)
			_share_scout_flare_to_teammates(6.0)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", origin + Vector3(0.0, 1.8, 0.0), Color(1.0, 0.90, 0.36), 1.55)
			_spawn_scout_flare_sky_vfx_local(origin)
		"assassin":
			smoke_veil_timer = maxf(smoke_veil_timer, 3.5)
			smoke_veil_center = origin
			if is_bot:
				AudioManager.play_sfx_3d("bot_smoke_veil_vanish", origin + Vector3(0.0, 1.1, 0.0), -1.8)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", origin + Vector3(0.0, 0.95, 0.0), Color(0.34, 0.26, 0.56), 1.85)
			_spawn_smoke_veil_vfx_local(origin, 6.5, 3.5)
	emit_signal("stats_changed", self)


func _spawn_tactical_ring_vfx_local(center: Vector3, col: Color, start_r: float, end_r: float, dur: float) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var tm := TorusMesh.new()
	tm.inner_radius = 0.76
	tm.outer_radius = 1.0
	tm.rings = 18
	tm.ring_segments = 10
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(col.r, col.g, col.b, 0.86)
	mat.emission_enabled = true
	mat.emission = col
	mat.emission_energy_multiplier = 2.2
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = tm
	mi.material_override = mat
	mi.position = center
	mi.scale = Vector3(start_r, 0.35, start_r)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	host_parent.add_child(mi)
	var tw := mi.create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(end_r, 0.25, end_r), dur).set_ease(Tween.EASE_OUT)
	tw.tween_property(mat, "albedo_color:a", 0.0, dur)
	tw.chain().tween_callback(mi.queue_free)


func _spawn_scout_flare_sky_vfx_local(origin: Vector3) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var flare_root := Node3D.new()
	flare_root.name = "HunterScoutFlareFX"
	flare_root.position = origin + Vector3(0.0, 1.7, 0.0)

	var orb_m := SphereMesh.new()
	orb_m.radius = 0.42
	orb_m.height = 0.84
	orb_m.radial_segments = 14
	orb_m.rings = 8
	var orb_mat := StandardMaterial3D.new()
	orb_mat.albedo_color = Color(1.0, 0.94, 0.52, 0.96)
	orb_mat.emission_enabled = true
	orb_mat.emission = Color(1.0, 0.86, 0.28)
	orb_mat.emission_energy_multiplier = 3.2
	orb_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	orb_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	orb_m.material = orb_mat
	var orb_mi := MeshInstance3D.new()
	orb_mi.mesh = orb_m
	orb_mi.material_override = orb_mat
	orb_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flare_root.add_child(orb_mi)

	var halo_m := TorusMesh.new()
	halo_m.inner_radius = 0.62
	halo_m.outer_radius = 0.88
	halo_m.rings = 16
	halo_m.ring_segments = 8
	var halo_mat := StandardMaterial3D.new()
	halo_mat.albedo_color = Color(1.0, 0.86, 0.30, 0.85)
	halo_mat.emission_enabled = true
	halo_mat.emission = Color(1.0, 0.84, 0.26)
	halo_mat.emission_energy_multiplier = 2.4
	halo_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	halo_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	halo_m.material = halo_mat
	var halo_mi := MeshInstance3D.new()
	halo_mi.mesh = halo_m
	halo_mi.material_override = halo_mat
	halo_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	flare_root.add_child(halo_mi)

	host_parent.add_child(flare_root)
	var tw := flare_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(flare_root, "position:y", origin.y + 28.0, 1.35).set_ease(Tween.EASE_OUT)
	tw.tween_property(halo_mi, "scale", Vector3(4.5, 1.0, 4.5), 1.35).set_ease(Tween.EASE_OUT)
	tw.chain().tween_property(orb_mat, "albedo_color:a", 0.0, 0.55)
	tw.parallel().tween_property(halo_mat, "albedo_color:a", 0.0, 0.55)
	tw.chain().tween_callback(flare_root.queue_free)


func _spawn_smoke_veil_vfx_local(origin: Vector3, radius: float = 6.5, dur: float = 3.5) -> void:
	if not is_inside_tree():
		return
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return
	var veil_root := Node3D.new()
	veil_root.name = "AssassinSmokeVeilFX"
	veil_root.position = origin + Vector3(0.0, 0.15, 0.0)

	# Translucent swirling Ghibli ink-mist dome (explicit non-null StandardMaterial3D)
	var dome_m := SphereMesh.new()
	dome_m.radius = radius
	dome_m.height = radius * 1.15
	dome_m.radial_segments = 22
	dome_m.rings = 12
	var dome_mat := StandardMaterial3D.new()
	dome_mat.albedo_color = Color(0.14, 0.12, 0.24, 0.44)
	dome_mat.emission_enabled = true
	dome_mat.emission = Color(0.28, 0.20, 0.48)
	dome_mat.emission_energy_multiplier = 0.65
	dome_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	dome_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	dome_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dome_m.material = dome_mat
	var dome_mi := MeshInstance3D.new()
	dome_mi.name = "SmokeVeilDome"
	dome_mi.mesh = dome_m
	dome_mi.material_override = dome_mat
	dome_mi.position = Vector3(0.0, radius * 0.28, 0.0)
	dome_mi.scale = Vector3(0.25, 0.25, 0.25)
	dome_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	veil_root.add_child(dome_mi)

	# Swirling mist particle cloud (explicit non-null ParticleProcessMaterial + SphereMesh material)
	var mist_p := GPUParticles3D.new()
	mist_p.name = "SmokeVeilParticles"
	mist_p.position = Vector3(0.0, 1.35, 0.0)
	mist_p.amount = 28
	mist_p.lifetime = 1.65
	mist_p.emitting = true
	var pmat := ParticleProcessMaterial.new()
	pmat.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pmat.emission_sphere_radius = radius * 0.62
	pmat.direction = Vector3(0.0, 1.0, 0.0)
	pmat.spread = 125.0
	pmat.gravity = Vector3(0.0, 0.35, 0.0)
	pmat.initial_velocity_min = 0.6
	pmat.initial_velocity_max = 1.8
	pmat.scale_min = 0.85
	pmat.scale_max = 1.85
	mist_p.process_material = pmat
	var puff_m := SphereMesh.new()
	puff_m.radius = 0.55
	puff_m.height = 1.10
	puff_m.radial_segments = 10
	puff_m.rings = 6
	var puff_mat := StandardMaterial3D.new()
	puff_mat.albedo_color = Color(0.20, 0.16, 0.32, 0.52)
	puff_mat.emission_enabled = true
	puff_mat.emission = Color(0.36, 0.26, 0.58)
	puff_mat.emission_energy_multiplier = 0.55
	puff_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	puff_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	puff_m.material = puff_mat
	mist_p.draw_pass_1 = puff_m
	mist_p.material_override = puff_mat
	mist_p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	veil_root.add_child(mist_p)

	host_parent.add_child(veil_root)
	var rot_tw := veil_root.create_tween()
	rot_tw.tween_property(dome_mi, "rotation:y", TAU * 0.85, dur)
	var hold_t := maxf(0.15, dur - 0.86)
	var tw := veil_root.create_tween()
	tw.tween_property(dome_mi, "scale", Vector3.ONE, 0.26).set_ease(Tween.EASE_OUT)
	tw.tween_interval(hold_t)
	tw.tween_callback(func():
		if is_instance_valid(mist_p):
			mist_p.emitting = false
	)
	tw.tween_property(dome_mat, "albedo_color:a", 0.0, 0.60)
	tw.parallel().tween_property(puff_mat, "albedo_color:a", 0.0, 0.60)
	tw.tween_callback(veil_root.queue_free)


func try_rune_ability() -> void:
	if rune_id.is_empty() or rune_cd > 0.0 or life_state != LifeState.HUMAN:
		return
	cancel_active_channels()
	if is_gliding:
		try_toggle_glider(false)
	if NetworkManager.is_networked and not multiplayer.is_server():
		_rpc_request_rune.rpc_id(1)
	else:
		_execute_rune_authority()


func _execute_rune_authority() -> void:
	if rune_id.is_empty() or rune_cd > 0.0 or life_state != LifeState.HUMAN:
		return
	var rdef: Dictionary = GameConfig.RUNES.get(rune_id, {})
	if rdef.is_empty():
		return
	var ro_m: float = get_rune_overclock_mult()
	var ro_cd_m: float = maxf(0.70, 1.0 - 0.08 * float(mini(maxi(rune_overclock_stacks, 0), 3)))
	var gale_rcd_m: float = maxf(0.72, 1.0 - 0.18 * get_scroll_ascension_mult()) if active_scroll_id == "gale_scroll" else 1.0
	rune_cd = float(rdef.get("cooldown", 24.0)) * (0.80 if has_perk("arcane_haste") else 1.0) * gale_rcd_m * (SUN_SPHINX_CD_MULT if sun_sphinx_blessing else 1.0) * ro_cd_m
	match rune_id:
		"shield_ward":
			var ward_arm: float = roundf(450.0 * ro_m)
			armor = minf(max_armor, armor + ward_arm)
			shield_ward_timer = 4.5 * (1.0 + 0.10 * float(mini(maxi(rune_overclock_stacks, 0), 3)))
			if world_ref != null and world_ref.has_method("show_heal_number_all"):
				world_ref.call("show_heal_number_all", global_position + Vector3(0.0, 1.9, 0.0), int(ward_arm), false)
		"frost_nova":
			if world_ref != null and world_ref.has_method("trigger_frost_nova_authority"):
				world_ref.call("trigger_frost_nova_authority", entity_id, team_id, global_position)
		"phoenix_feather":
			var prev_hp := hp
			hp = minf(max_hp, hp + roundf(320.0 * ro_m))
			_speed_boost_timer = maxf(_speed_boost_timer, 4.0 * (1.0 + 0.08 * float(mini(maxi(rune_overclock_stacks, 0), 3))))
			var gained := int(round(hp - prev_hp))
			if gained > 0 and world_ref != null and world_ref.has_method("show_heal_number_all"):
				world_ref.call("show_heal_number_all", global_position + Vector3(0.0, 1.9, 0.0), gained, true)
		"spirit_lantern_ward":
			if world_ref != null and world_ref.has_method("trigger_spirit_lantern_ward_authority"):
				world_ref.call("trigger_spirit_lantern_ward_authority", entity_id, team_id, global_position, _visual_yaw)
		"gale_wind_surge":
			gale_rune_surge_timer = maxf(gale_rune_surge_timer, 4.0 * ro_m)
			launch_glider_updraft(14.5 * (1.0 + 0.06 * float(mini(maxi(rune_overclock_stacks, 0), 3))))
			if world_ref != null and world_ref.has_method("trigger_gale_wind_surge_authority"):
				world_ref.call("trigger_gale_wind_surge_authority", entity_id, team_id, global_position)

	if get_active_build_harmony() == "river_blossom":
		var prev_rb_a := armor
		armor = minf(max_armor, armor + roundf(120.0 * get_scroll_ascension_mult()))
		var gained_rb := int(round(armor - prev_rb_a))
		build_harmony_procs += 1
		if gained_rb > 0 and world_ref != null and world_ref.has_method("show_heal_number_all"):
			world_ref.call("show_heal_number_all", global_position + Vector3(0.32, 2.05, 0.0), gained_rb, false)
		AudioManager.play_sfx_3d("harmony_leech_chime", global_position, -4.0)
	if NetworkManager.is_networked:
		_rpc_rune_fx.rpc(rune_id, shield_ward_timer)
	else:
		_play_rune_fx_local(rune_id, shield_ward_timer)
	if world_ref != null and world_ref.has_method("advance_royal_contract"):
		world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)
	sync_inventory_now()


func _play_rune_fx_local(used_rune: String, ward_t: float) -> void:
	shield_ward_timer = maxf(shield_ward_timer, ward_t)
	match used_rune:
		"shield_ward":
			AudioManager.play_sfx_3d("rune_shield", global_position, -2.0)
			if world_ref != null and world_ref.has_method("spawn_aoe_ring"):
				world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.22, 0.0), Color(0.56, 0.90, 1.0), 3.0)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx"):
				world_ref.call("spawn_class_ability_vfx", "rune", "shield_ward", global_position, Vector3.UP)
		"frost_nova":
			AudioManager.play_sfx_3d("rune_frost", global_position, -1.5)
			if world_ref != null and world_ref.has_method("spawn_aoe_ring"):
				world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.20, 0.0), Color(0.58, 0.90, 1.0), 8.5)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.0, 0.0), Color(0.76, 0.95, 1.0), 2.5)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx"):
				world_ref.call("spawn_class_ability_vfx", "rune", "frost_nova", global_position, Vector3.UP)
		"phoenix_feather":
			AudioManager.play_sfx_3d("rune_phoenix", global_position, -1.5)
			if world_ref != null and world_ref.has_method("spawn_aoe_ring"):
				world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.22, 0.0), Color(1.0, 0.66, 0.44), 3.4)
			if world_ref != null and world_ref.has_method("spawn_vfx_burst"):
				world_ref.call("spawn_vfx_burst", global_position + Vector3(0.0, 1.2, 0.0), Color(1.0, 0.78, 0.42), 2.2)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx"):
				world_ref.call("spawn_class_ability_vfx", "rune", "phoenix_feather", global_position, Vector3.UP)
		"spirit_lantern_ward":
			AudioManager.play_sfx_3d("rune_spirit_lantern", global_position, -1.0)
			if is_local_player:
				AudioManager.play_sfx("rune_spirit_lantern", -3.5)
			if world_ref != null and world_ref.has_method("spawn_aoe_ring"):
				world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.22, 0.0), Color(0.46, 0.96, 0.72), 6.5)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx"):
				world_ref.call("spawn_class_ability_vfx", "rune", "spirit_lantern_ward", global_position, Vector3.UP)
		"gale_wind_surge":
			gale_rune_surge_timer = maxf(gale_rune_surge_timer, 4.0)
			AudioManager.play_sfx_3d("wind_boost", global_position, -1.0)
			if world_ref != null and world_ref.has_method("spawn_class_ability_vfx"):
				world_ref.call("spawn_class_ability_vfx", "rune", "gale_wind_surge", global_position, Vector3.UP)


func _play_attack_anim(clips: Array, hold_sec: float = 0.36) -> void:
	if _human_anim == null:
		return
	for clip_name in clips:
		if _human_anim.has_animation(clip_name):
			_human_anim.play(clip_name, 0.08)
			_attack_anim_timer = hold_sec
			return


# --- AUTHORITY GAMEPLAY LOGIC (Host / Solo) ---

func _spawn_projectile_authority(origin: Vector3, vel: Vector3, grav: float, dmg: float, splash: float, kb: float, ptype: String, is_power: bool = false) -> void:
	if world_ref != null and world_ref.has_method("spawn_projectile_for_all"):
		world_ref.call("spawn_projectile_for_all", entity_id, team_id, origin, vel, grav, dmg, splash, kb, ptype, is_power)


func _set_mount_authority(mounted: bool) -> void:
	if life_state == LifeState.CHICKEN or life_state == LifeState.ELIMINATED:
		return
	if mounted and remount_combat_cd > 0.0:
		return
	if mounted and is_gliding:
		_stow_glider_authority()
	if mounted and is_ziplining:
		exit_zipline(false)
	mount_channel_left = 0.0
	if not mounted:
		mount_spur_timer = 0.0
		_mount_spur_vfx_cd = 0.0
		is_mount_on_road = false
		_mount_road_dust_cd = 0.0
	life_state = LifeState.MOUNTED if mounted else LifeState.HUMAN
	if NetworkManager.is_networked:
		_rpc_sync_life_state.rpc(life_state, hp, armor, chicken_hp, chicken_timer, cluck_count)
	if mounted:
		var mdef_s: Dictionary = GameConfig.MOUNT_SKINS.get(mount_skin, {})
		if bool(mdef_s.get("use_wings", false)):
			AudioManager.play_sfx_3d("pegasus_wing", global_position, -2.5)
		else:
			AudioManager.play_sfx_3d("horse_summon", global_position)
	_refresh_state_visuals()


func _use_potion_authority(is_hp: bool) -> void:
	_complete_potion_channel_authority(is_hp)


func _complete_potion_channel_authority(is_hp: bool) -> void:
	if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
		return
	if potion_use_cd > 0.15:
		return
	# Mage Passive (Arcane Surge): +30% potion healing efficiency (+585 vs +450)
	var potion_power := 585.0 if class_id == "mage" else 450.0
	if get_active_build_harmony() == "river_blossom":
		potion_power *= (1.0 + 0.18 * get_scroll_ascension_mult())
		build_harmony_procs += 1
		AudioManager.play_sfx_3d("harmony_leech_chime", global_position, -5.0)
	var healed := 0.0
	if is_hp and hp_potions > 0 and hp < max_hp:
		hp_potions -= 1
		var prev := hp
		hp = minf(max_hp, hp + potion_power)
		healed = hp - prev
	elif (not is_hp) and armor_potions > 0 and armor < max_armor:
		armor_potions -= 1
		var prev_a := armor
		armor = minf(max_armor, armor + potion_power)
		healed = armor - prev_a
	else:
		return
	potion_channel_left = 0.0
	potion_channel_kind = ""
	potion_use_cd = 3.0
	if healed >= 1.0 and class_id == "mage":
		arcane_flow_stacks = mini(3, arcane_flow_stacks + 1)
		_arcane_flow_timer = 8.0
		if is_local_player:
			AudioManager.play_sfx_3d("arcane_flow_stack", global_position, -4.5)
	if NetworkManager.is_networked:
		_rpc_sync_inventory.rpc(weapon_rarity, ability_rarity, shards, hp_potions, armor_potions, hp, armor, kills, damage_dealt, rune_id, vault_keys, power_charge, assists, rune_cd, get_weapon_class())
	AudioManager.play_sfx_3d("potion_drink", global_position)
	AudioManager.play_sfx_3d("elixir_flask_clink", global_position, -5.0)
	if world_ref != null:
		var heal_col := Color(0.24, 0.96, 0.46) if is_hp else Color(0.24, 0.86, 1.0)
		if world_ref.has_method("spawn_vfx_burst_all"):
			world_ref.call("spawn_vfx_burst_all", global_position + Vector3(0.0, 1.0, 0.0), heal_col, 1.35)
		if world_ref.has_method("spawn_aoe_ring_all"):
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.14, 0.0), heal_col, 2.2)
		if healed >= 1.0 and world_ref.has_method("show_heal_number_all"):
			world_ref.call("show_heal_number_all", global_position + Vector3(0.0, 1.85, 0.0), int(round(healed)), is_hp)
	emit_signal("stats_changed", self)


func has_perk(pid: String) -> bool:
	return pid in active_perks


func add_shards(base_amount: int) -> int:
	if base_amount <= 0:
		return 0
	var eff_shards: int = maxi(1, int(round(float(base_amount) * GameConfig.get_realm_modifier_float("shard_gain_mult", 1.0))))
	shards += eff_shards
	return eff_shards


func grant_perk_point(reason: String = "") -> void:
	if life_state == LifeState.ELIMINATED or (active_perks.size() + perk_points) >= 3:
		return
	var pool: Array[String] = []
	for pid in GameConfig.MATCH_PERKS.keys():
		if not has_perk(String(pid)):
			pool.append(String(pid))
	if pool.is_empty():
		return
	pool.shuffle()
	perk_points += 1
	if perk_choices.is_empty():
		for i in range(mini(3, pool.size())):
			perk_choices.append(pool[i])
	if is_bot:
		if not perk_choices.is_empty():
			select_match_perk(perk_choices[0])
		return
	if is_local_player and world_ref != null and world_ref.hud != null:
		AudioManager.play_sfx("mastery_tier_ascend", -3.0)
		if world_ref.hud.has_method("push_combat_popup"):
			var rtxt := (" — %s" % reason) if not reason.is_empty() else ""
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("✨ Perk Point Ready! Press [{perk_1}] [{perk_2}] [{perk_3}] to pick%s", "✨ แต้มพรสวรรค์พร้อม! กด [{perk_1}] [{perk_2}] [{perk_3}] เพื่อเลือก%s") % rtxt, Color(1.0, 0.90, 0.30))
		if world_ref.hud.has_method("refresh_world_status"):
			world_ref.hud.call("refresh_world_status")
	sync_perks_to_clients()
	emit_signal("stats_changed", self)


func sync_perks_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server() and is_inside_tree():
		var choices_arr: Array = []
		for c_id in perk_choices:
			choices_arr.append(String(c_id))
		var active_arr: Array = []
		for a_id in active_perks:
			active_arr.append(String(a_id))
		_rpc_sync_perks.rpc(perk_points, choices_arr, active_arr, max_hp, max_armor, hp, armor, shards)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_perks(pts: int, choices: Array, active: Array, m_hp: float, m_arm: float, cur_hp: float, cur_arm: float, cur_shards: int) -> void:
	var prev_pts: int = perk_points
	var prev_active_count: int = active_perks.size()
	perk_points = maxi(0, pts)
	perk_choices.clear()
	for c_raw in choices:
		var cs := String(c_raw)
		if GameConfig.MATCH_PERKS.has(cs):
			perk_choices.append(cs)
	active_perks.clear()
	for a_raw in active:
		var as_id := String(a_raw)
		if GameConfig.MATCH_PERKS.has(as_id):
			active_perks.append(as_id)
	max_hp = maxf(100.0, m_hp)
	max_armor = maxf(100.0, m_arm)
	hp = clampf(cur_hp, 0.0, max_hp)
	armor = clampf(cur_arm, 0.0, max_armor)
	shards = maxi(0, cur_shards)
	if is_local_player and world_ref != null and world_ref.hud != null:
		if perk_points > prev_pts and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("✨ Perk Point Ready! Press [{perk_1}] [{perk_2}] [{perk_3}] to pick", "✨ แต้มพรสวรรค์พร้อม! กด [{perk_1}] [{perk_2}] [{perk_3}] เพื่อเลือก"), Color(1.0, 0.90, 0.30))
		elif active_perks.size() > prev_active_count and world_ref.hud.has_method("push_combat_popup"):
			var newest_pid: String = active_perks[active_perks.size() - 1]
			var pdef: Dictionary = GameConfig.MATCH_PERKS.get(newest_pid, {})
			if not pdef.is_empty():
				var pname: String = String(pdef.get("name", newest_pid)) if GameConfig.ui_language == "en" else String(pdef.get("thai", newest_pid))
				world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("%s Perk Picked: %s!", "%s เลือก Perk: %s!") % [String(pdef.get("icon", "🌟")), pname], pdef.get("color", Color(1.0, 0.86, 0.28)))
		if world_ref.hud.has_method("refresh_world_status"):
			world_ref.hud.call("refresh_world_status")
	emit_signal("stats_changed", self)


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_select_perk(pid: String) -> void:
	if not multiplayer.is_server() or not _is_valid_rpc_sender():
		return
	select_match_perk(pid)


func select_match_perk(pid: String) -> bool:
	if perk_points <= 0 or has_perk(pid) or not GameConfig.MATCH_PERKS.has(pid):
		return false
	if NetworkManager.is_networked and not multiplayer.is_server():
		if is_inside_tree():
			_rpc_request_select_perk.rpc_id(1, pid)
		return true
	perk_points -= 1
	active_perks.append(pid)
	perk_choices.clear()
	match pid:
		"titan_plating":
			max_armor += 350.0
			armor = minf(max_armor, armor + 350.0)
			if world_ref != null and world_ref.has_method("show_heal_number_all"):
				world_ref.call("show_heal_number_all", global_position + Vector3(0.0, 2.0, 0.0), 350, false)
		"tempo_stride":
			move_ab_cd = 0.0
		"phoenix_heart":
			max_hp += 300.0
			hp = minf(max_hp, hp + 300.0)
			if world_ref != null and world_ref.has_method("show_heal_number_all"):
				world_ref.call("show_heal_number_all", global_position + Vector3(0.0, 2.0, 0.0), 300, true)

	if perk_points > 0 and active_perks.size() < 3:
		var next_pool: Array[String] = []
		for k in GameConfig.MATCH_PERKS.keys():
			if not has_perk(String(k)):
				next_pool.append(String(k))
		next_pool.shuffle()
		for i in range(mini(3, next_pool.size())):
			perk_choices.append(next_pool[i])

	AudioManager.play_sfx_3d("perk_unlock", global_position, -1.5)
	if world_ref != null:
		var pdef: Dictionary = GameConfig.MATCH_PERKS[pid]
		var pcol: Color = pdef.get("color", Color(1.0, 0.86, 0.28))
		if world_ref.has_method("spawn_aoe_ring_all"):
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.22, 0.0), pcol, 3.2)
		if is_local_player and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			var pname_s: String = String(pdef.get("name", pid)) if GameConfig.ui_language == "en" else String(pdef["thai"])
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("%s Perk Picked: %s!", "%s เลือก Perk: %s!") % [String(pdef["icon"]), pname_s], pcol)
		if world_ref.hud != null and world_ref.hud.has_method("refresh_world_status"):
			world_ref.hud.call("refresh_world_status")
	sync_meta_state_to_clients()
	sync_perks_to_clients()
	refresh_build_harmony_authority(true)
	emit_signal("stats_changed", self)
	return true


func add_power_charge(amount: int = 1) -> void:
	if life_state == LifeState.ELIMINATED or amount <= 0:
		return
	var prev := power_charge
	var pmax := get_power_charge_max()
	power_charge = mini(pmax, power_charge + amount)
	if power_charge != prev:
		if power_charge >= pmax and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("⚡ POWER SHOT READY! (+35% DMG)", "⚡ POWER SHOT พร้อมยิง! (+35% DMG)"), Color(0.45, 0.96, 1.0))
		if NetworkManager.is_networked and multiplayer.is_server():
			sync_inventory_now()
		else:
			emit_signal("stats_changed", self)


func add_overcharge(amount: float, _reason: String = "") -> float:
	if life_state == LifeState.ELIMINATED or amount <= 0.0:
		return overcharge
	var prev_oc := overcharge
	var was_full := (overcharge >= OVERCHARGE_MAX - 0.01)
	var streak_oc_mult: float = STREAK_OC_MULT if kill_streak >= STREAK_CHAMPION_THRESHOLD else 1.0
	var harm_oc_mult: float = (1.0 + 0.20 * get_scroll_ascension_mult()) if get_active_build_harmony() == "astral_konpeito" else 1.0
	var effective_oc_gain: float = amount * (SUN_SPHINX_OC_MULT if sun_sphinx_blessing else 1.0) * streak_oc_mult * harm_oc_mult * GameConfig.get_realm_modifier_float("overcharge_gain_mult", 1.0)
	overcharge = clampf(overcharge + effective_oc_gain, 0.0, OVERCHARGE_MAX)
	if not was_full and overcharge >= OVERCHARGE_MAX - 0.01:
		if is_local_player:
			AudioManager.play_sfx("overcharge_ready", -2.5)
			if world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
				var odef: Dictionary = GameConfig.CLASS_OVERCHARGES.get(class_id, GameConfig.CLASS_OVERCHARGES["warrior"])
				var oname: String = String(odef.get("name", "Overcharge")) if GameConfig.ui_language == "en" else String(odef["thai"])
				world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("%s OVERCHARGE 100%%! Press [{ult}] %s!", "%s OVERCHARGE 100%%! กด [{ult}] %s!") % [String(odef["icon"]), oname], odef["color"])
	if absf(overcharge - prev_oc) > 0.001:
		sync_meta_state_to_clients()
	emit_signal("stats_changed", self)
	return overcharge


func try_overcharge_ultimate(aim_target: Vector3) -> bool:
	if life_state == LifeState.CHICKEN or life_state == LifeState.ELIMINATED:
		return false
	if overcharge < OVERCHARGE_MAX - 0.01:
		return false
	cancel_active_channels()
	if is_gliding:
		try_toggle_glider(false)
	if life_state == LifeState.MOUNTED:
		try_toggle_mount(false)
	if NetworkManager.is_networked and not multiplayer.is_server():
		overcharge = 0.0
		var c_odef: Dictionary = GameConfig.CLASS_OVERCHARGES.get(class_id, GameConfig.CLASS_OVERCHARGES["warrior"])
		var c_origin := global_position + Vector3(0.0, 1.42, 0.0)
		var c_to_t := aim_target - c_origin
		if c_to_t.length_squared() < 0.05:
			c_to_t = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		var c_flat := Vector3(c_to_t.x, 0.0, c_to_t.z)
		c_flat = c_flat.normalized() if c_flat.length_squared() >= 0.01 else Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
		_visual_yaw = atan2(c_flat.x, c_flat.z)
		_combat_aim_timer = 1.85
		_weapon_recoil = 1.0
		_ultimate_pose_class = class_id
		AudioManager.play_sfx_3d(String(c_odef.get("sfx", "overcharge_ready")), global_position, -1.5)
		if is_local_player and has_method("add_camera_shake"):
			call("add_camera_shake", 0.24)
		match class_id:
			"warrior":
				_ultimate_pose_dur = 0.72
				_ultimate_pose_timer = _ultimate_pose_dur
				_play_attack_anim(["Attack_Axe", "1H_Melee_Attack_Chop", "Attack"], _ultimate_pose_dur)
				if is_on_floor():
					velocity.y = maxf(velocity.y, 4.8)
			"mage":
				_ultimate_pose_dur = 0.85
				_ultimate_pose_timer = _ultimate_pose_dur
				_play_attack_anim(["Jump_Idle", "Attack_Staff", "Spellcast_Shoot"], _ultimate_pose_dur)
				velocity.y = maxf(velocity.y, 5.2)
				combat_ab_cd = 0.0
			"assassin":
				_ultimate_pose_dur = 0.70
				_ultimate_pose_timer = _ultimate_pose_dur
				_play_attack_anim(["Dodge_Forward", "Attack_Rifle", "Attack"], _ultimate_pose_dur)
				velocity += c_flat * 6.5
				_speed_boost_timer = maxf(_speed_boost_timer, 4.5)
				move_ab_cd = 0.0
				ambush_primed = true
			"hunter":
				_ultimate_pose_dur = 0.68
				_ultimate_pose_timer = _ultimate_pose_dur
				_play_attack_anim(["Attack_Bow", "2H_Ranged_Shoot", "Attack"], _ultimate_pose_dur)
				velocity += (-c_flat) * 4.5 + Vector3(0.0, 3.0, 0.0)
		_rpc_request_overcharge_ultimate.rpc_id(1, aim_target)
		if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			world_ref.hud.call("push_combat_popup", "%s %s!" % [String(c_odef["icon"]), String(c_odef["thai"])], c_odef["color"])
		emit_signal("stats_changed", self)
		return true

	overcharge = 0.0
	overcharge_casts += 1
	var odef: Dictionary = GameConfig.CLASS_OVERCHARGES.get(class_id, GameConfig.CLASS_OVERCHARGES["warrior"])
	var ocol: Color = odef["color"]
	var origin := global_position + Vector3(0.0, 1.42, 0.0)
	var to_t := aim_target - origin
	if to_t.length_squared() < 0.05:
		to_t = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	var dir := to_t.normalized()
	_visual_yaw = atan2(dir.x, dir.z)
	_combat_aim_timer = 1.85
	_weapon_recoil = 1.0
	_ultimate_pose_class = class_id
	AudioManager.play_sfx_3d(String(odef.get("sfx", "overcharge_ready")), global_position, -1.5)
	if is_local_player and has_method("add_camera_shake"):
		call("add_camera_shake", 0.24)
	if world_ref != null:
		if world_ref.has_method("spawn_aoe_ring_all"):
			world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.32, 0.0), ocol, 10.5 if class_id == "warrior" else 8.5)
		elif world_ref.has_method("spawn_aoe_ring"):
			world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.32, 0.0), ocol, 10.5 if class_id == "warrior" else 8.5)
		if world_ref.has_method("spawn_vfx_burst_all"):
			world_ref.call("spawn_vfx_burst_all", origin, ocol, 2.2)

	var flat_dir := Vector3(dir.x, 0.0, dir.z).normalized()
	if flat_dir.length_squared() < 0.01:
		flat_dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()

	var ult_dmg_mult: float = get_duo_resonance_dmg_mult()
	match class_id:
		"warrior": # Titan Earthshaker — Earthshatter Slam pose + double golden shockwave!
			_ultimate_pose_dur = 0.72
			_ultimate_pose_timer = _ultimate_pose_dur
			_play_attack_anim(["Attack_Axe", "1H_Melee_Attack_Chop", "Attack"], _ultimate_pose_dur)
			if is_on_floor():
				velocity.y = maxf(velocity.y, 4.8)
			if is_local_player and has_method("add_camera_recoil"):
				call("add_camera_recoil", 3.2, 0.0)
			armor = minf(max_armor, armor + 420.0)
			overcharge_buff_timer = 5.0
			if world_ref != null:
				if world_ref.has_method("spawn_class_ability_vfx_all"):
					world_ref.call("spawn_class_ability_vfx_all", "warrior", "leap_land", global_position, Vector3.UP)
				if world_ref.has_method("spawn_aoe_ring_all"):
					world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.56, 0.16), 6.4)
				if world_ref.has_method("apply_overcharge_aoe_authority"):
					world_ref.call("apply_overcharge_aoe_authority", self, global_position, 10.5, 420.0 * ult_dmg_mult, 16.0, false)
		"mage": # Starfall Meteor Barrage — Arcane Levitation Nova pose + celestial updraft rings!
			_ultimate_pose_dur = 0.85
			_ultimate_pose_timer = _ultimate_pose_dur
			_play_attack_anim(["Jump_Idle", "Attack_Staff", "Spellcast_Shoot"], _ultimate_pose_dur)
			velocity.y = maxf(velocity.y, 5.2)
			if is_local_player and has_method("add_camera_recoil"):
				call("add_camera_recoil", 2.2, 0.0)
			hp = minf(max_hp, hp + 220.0)
			combat_ab_cd = 0.0
			overcharge_buff_timer = 1.5
			if world_ref != null:
				if world_ref.has_method("spawn_class_ability_vfx_all"):
					world_ref.call("spawn_class_ability_vfx_all", "mage", "move", global_position, Vector3.UP)
				if world_ref.has_method("spawn_aoe_ring_all"):
					world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 1.35, 0.0), Color(0.56, 0.86, 1.0), 5.4)
				if world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", origin + Vector3(0.0, 1.35, 0.0), Color(0.68, 0.90, 1.0), 2.4)
			for deg in [-11.0, 0.0, 11.0]:
				var sdir := dir.rotated(Vector3.UP, deg_to_rad(deg))
				var sorig := origin + sdir * 1.05
				var svel := sdir * 54.0 + Vector3(0.0, 1.4, 0.0)
				if NetworkManager.is_networked and not multiplayer.is_server():
					_rpc_request_projectile.rpc_id(1, sorig, svel, 1.2, 280.0 * ult_dmg_mult, 5.0, 10.0, "fireball", false)
				else:
					_spawn_projectile_authority(sorig, svel, 1.2, 280.0 * ult_dmg_mult, 5.0, 10.0, "fireball", false)
		"assassin": # Phantom Tempest — Shadow Flurry spin pose + twin dusk-violet vortexes!
			_ultimate_pose_dur = 0.70
			_ultimate_pose_timer = _ultimate_pose_dur
			_play_attack_anim(["Dodge_Forward", "Attack_Rifle", "Attack"], _ultimate_pose_dur)
			velocity += flat_dir * 6.5
			if is_local_player and has_method("add_camera_recoil"):
				call("add_camera_recoil", 2.0, randf_range(-1.4, 1.4))
			armor = minf(max_armor, armor + 240.0)
			overcharge_buff_timer = 4.5
			_speed_boost_timer = maxf(_speed_boost_timer, 4.5)
			move_ab_cd = 0.0
			ambush_primed = true
			if world_ref != null:
				if world_ref.has_method("spawn_class_ability_vfx_all"):
					world_ref.call("spawn_class_ability_vfx_all", "assassin", "move", global_position + Vector3(0.0, 1.0, 0.0), global_position + flat_dir * 2.6 + Vector3(0.0, 1.0, 0.0))
				if world_ref.has_method("spawn_aoe_ring_all"):
					world_ref.call("spawn_aoe_ring_all", global_position + Vector3(0.0, 0.9, 0.0), Color(0.58, 0.34, 0.96), 5.0)
				if world_ref.has_method("apply_overcharge_aoe_authority"):
					world_ref.call("apply_overcharge_aoe_authority", self, global_position, 8.5, 260.0 * ult_dmg_mult, 8.0, true)
		"hunter": # Gale Volley Barrage — Skyward Volley pose + emerald wind-fan burst!
			_ultimate_pose_dur = 0.68
			_ultimate_pose_timer = _ultimate_pose_dur
			_play_attack_anim(["Attack_Bow", "2H_Ranged_Shoot", "Attack"], _ultimate_pose_dur)
			velocity += (-flat_dir) * 4.5 + Vector3(0.0, 3.0, 0.0)
			if is_local_player and has_method("add_camera_recoil"):
				call("add_camera_recoil", 2.4, 0.0)
			armor = minf(max_armor, armor + 200.0)
			overcharge_buff_timer = 5.0
			if world_ref != null:
				if world_ref.has_method("spawn_class_ability_vfx_all"):
					world_ref.call("spawn_class_ability_vfx_all", "hunter", "combat", origin + Vector3(0.0, 0.45, 0.0), dir)
				if world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", origin + flat_dir * 1.4 + Vector3(0.0, 0.65, 0.0), Color(0.36, 0.98, 0.58), 1.85)
			for deg in [-14.0, -7.0, 0.0, 7.0, 14.0]:
				var adir := dir.rotated(Vector3.UP, deg_to_rad(deg))
				var aorig := origin + adir * 1.0
				var avel := adir * 78.0 + Vector3(0.0, 1.2, 0.0)
				if NetworkManager.is_networked and not multiplayer.is_server():
					_rpc_request_projectile.rpc_id(1, aorig, avel, 1.8, 240.0 * ult_dmg_mult, 2.2, 6.0, "blast_arrow", false)
				else:
					_spawn_projectile_authority(aorig, avel, 1.8, 240.0 * ult_dmg_mult, 2.2, 6.0, "blast_arrow", false)

	if world_ref != null and world_ref.has_method("on_overcharge_triggered"):
		world_ref.call("on_overcharge_triggered", self)
	if world_ref != null and world_ref.has_method("advance_royal_contract"):
		world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", "%s %s!" % [String(odef["icon"]), String(odef["thai"])], ocol)
	sync_inventory_now()
	sync_meta_state_to_clients()
	refresh_build_harmony_authority(true)
	emit_signal("stats_changed", self)
	return true


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_overcharge_ultimate(aim_target: Vector3) -> void:
	if not multiplayer.is_server() or not _is_valid_rpc_sender():
		return
	if overcharge < OVERCHARGE_MAX - 0.01:
		return
	try_overcharge_ultimate(aim_target)


func apply_damage_authority(amount: float, attacker_id: int, hit_pos: Vector3, knockback: Vector3 = Vector3.ZERO, bypass_armor: bool = false, is_crit: bool = false, high_ground_applied: bool = false, armor_pierce_fraction: float = 0.0, base_weapon_dmg_override: float = 0.0, is_headshot_hit: bool = false) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	if catbus_transit_invuln:
		return
	if life_state == LifeState.CHICKEN and chicken_iframe_timer > 0.0:
		return
	_out_of_combat_timer = 0.0
	var src_pos := hit_pos

	var atk_c_ref: Combatant = null
	var hit_prime_elem: String = ""
	var emp_prime_elem: String = ""
	var shadow_exec_prime_starlight: bool = false
	var barrel_or_nova_frost_raised: bool = (frost_slow_timer > _last_seen_frost_slow_timer + 0.10)
	var barrel_frost_raised: bool = (frost_barrel_slow_timer > _last_seen_frost_barrel_timer + 0.10)
	var barrel_ember_raised: bool = (_scroll_burn_timer > _last_seen_scroll_burn_timer + 0.10)
	var eff_headshot_hit: bool = is_headshot_hit
	if attacker_id > 0:
		_last_attacker_id = attacker_id
		recent_damagers[attacker_id] = Time.get_ticks_msec()
		if world_ref != null and "combatants" in world_ref:
			var atk_node: Variant = world_ref.combatants.get(attacker_id)
			if atk_node is Combatant and atk_node != self:
				var atk_c := atk_node as Combatant
				atk_c_ref = atk_c
				if "Headshot" in atk_c._pending_damage_source:
					eff_headshot_hit = true
				var is_non_primary_src: bool = (
					not _last_damage_source_override.is_empty()
					or atk_c._pending_damage_source in ["Heroic Leap", "Chicken Peck", "Mount Hoof-Kick", "Shield Bash", "Arcane Pulse", "Fireball", "Throwing Axe", "Concussion Bomb", "Blast Arrow"]
				)
				# --- CombatDamagePipeline Stage 1: Outgoing attacker modifiers (before hard cap, target DR, telemetry, OC & lifesteal) ---
				if not bypass_armor and not _in_elemental_reaction and not is_non_primary_src and atk_c.team_id != team_id and atk_c.life_state != LifeState.CHICKEN:
					if atk_c.class_id == "hunter" and atk_c._windseeker_shot_timer > 0.0:
						var ws_dist_m: float = atk_c.global_position.distance_to(hit_pos)
						var ws_is_hs: bool = (
							eff_headshot_hit
							or (life_state == LifeState.HUMAN and hit_pos.y >= global_position.y + Projectile.HEADSHOT_Y_OFFSET)
						)
						atk_c._windseeker_shot_timer = 0.0
						if ws_dist_m >= 24.0 or ws_is_hs:
							amount *= 1.15
					elif atk_c.class_id == "assassin" and atk_c._shadow_exec_shot_timer > 0.0:
						atk_c._shadow_exec_shot_timer = 0.0
						var target_low_hp: bool = (chicken_hp < CHICKEN_MAX_HP * 0.45) if (life_state == LifeState.CHICKEN) else (hp < max_hp * 0.45)
						if target_low_hp:
							amount *= 1.18
						shadow_exec_prime_starlight = true
				if not bypass_armor and not _in_elemental_reaction and atk_c.team_id != team_id:
					# Round 79 + Round 111: Tempo Stride perk shaves -15% movement skill CD on direct weapon hits (0.75s ICD normalizes 0.34s Mage bolts vs 0.84s Sniper + shares rolling 3s/4s cap!)
					if not is_non_primary_src:
						atk_c.apply_tempo_stride_hit_shave()
					# Round 75 Unified Single Empowered Strike Slot (+20% DMG + Elemental Prime, non-stacking!)
					if not is_non_primary_src and atk_c.has_empowered_strike():
						var emp_res: Dictionary = atk_c.consume_empowered_strike(hit_pos)
						if bool(emp_res.get("consumed", false)):
							amount *= float(emp_res.get("mult", EMPOWERED_STRIKE_DMG_MULT))
							emp_prime_elem = String(emp_res.get("element", ""))
					var hit_dist_m: float = atk_c.global_position.distance_to(hit_pos)
					atk_c.longest_hit_m = maxf(atk_c.longest_hit_m, hit_dist_m)
				var hg_triggered: bool = false
				var same_eval: bool = (
					atk_c._hg_eval_victim_id == entity_id
					and atk_c._hg_eval_pframe == Engine.get_process_frames()
					and atk_c._hg_eval_phframe == Engine.get_physics_frames()
					and atk_c._hg_eval_hit_pos.distance_squared_to(hit_pos) < 0.001
				)
				if same_eval:
					atk_c._hg_eval_victim_id = 0
					hg_triggered = atk_c._hg_eval_was_hg
				elif high_ground_applied:
					hg_triggered = true
				elif not bypass_armor and atk_c.team_id != team_id:
					var now_ms_hg: int = Time.get_ticks_msec()
					if atk_c._pending_splash_msec >= 0 and (now_ms_hg - atk_c._pending_splash_msec) <= 50:
						if Combatant.has_high_ground_advantage(atk_c._pending_splash_spawn_y, global_position.y):
							amount *= HIGH_GROUND_DAMAGE_MULT
							hg_triggered = true
					elif life_state != LifeState.CHICKEN and Combatant.has_high_ground_advantage(atk_c.global_position.y, global_position.y):
						amount *= HIGH_GROUND_DAMAGE_MULT
						hg_triggered = true
				if not bypass_armor and not _in_elemental_reaction and atk_c.team_id != team_id:
					# Round 75+81: Move star_scroll & astral_konpeito BEFORE hard outgoing cap and wire Scroll Ascension (+10%/Lv)!
					var atk_sc_m: float = atk_c.get_scroll_ascension_mult()
					if is_crit and atk_c.active_scroll_id == "star_scroll":
						amount *= (1.0 + 0.16 * atk_sc_m)
					if is_crit and atk_c.get_active_build_harmony() == "astral_konpeito":
						amount *= (1.0 + 0.10 * atk_sc_m)
						atk_c.build_harmony_procs += 1
				# --- CombatDamagePipeline Stage 2: Hard Outgoing Damage Multiplier Cap (<=2.15x pre-HS / <=2.75x with HS) ---
				if not bypass_armor and not _in_elemental_reaction and base_weapon_dmg_override > 0.0:
					amount = Combatant.apply_outgoing_damage_cap(amount, base_weapon_dmg_override, eff_headshot_hit)
				# --- CombatDamagePipeline Stage 3: Target Damage Reduction Cap (max 35% DR, mult >= 0.65) ---
				amount *= get_damage_taken_mult(bypass_armor)
				if not bypass_armor and atk_c.team_id != team_id:
					atk_c.last_hit_was_high_ground = hg_triggered
					if hg_triggered:
						atk_c.high_ground_hits += 1
						if atk_c.is_local_player and world_ref != null and "hud" in world_ref and world_ref.hud != null:
							if world_ref.hud.has_method("show_high_ground_hit_cue"):
								world_ref.hud.call("show_high_ground_hit_cue")
							elif world_ref.hud.has_method("push_combat_popup"):
								world_ref.hud.call("push_combat_popup", "⬆️ HIGH GROUND +10%", Color(1.0, 0.92, 0.38))
				# --- CombatDamagePipeline Stage 4: Telemetry, Overcharge, Lifesteal & Elemental Prime ---
				atk_c.damage_dealt += amount
				if atk_c.team_id != team_id and not atk_c.is_bot and world_ref != null and world_ref.has_method("notify_actor_onboarding"):
					world_ref.call("notify_actor_onboarding", atk_c, "combat_chicken")
				if atk_c.team_id != team_id and world_ref != null and ("nemesis_service" in world_ref) and world_ref.nemesis_service != null:
					var nres: Dictionary = world_ref.nemesis_service.record_damage(atk_c.entity_id, entity_id, amount, atk_c.display_name)
					if is_local_player and bool(nres.get("newly_marked", false)):
						AudioManager.play_sfx("nemesis_marked_sting", -3.5)
						if world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
							world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("⚔️ NEMESIS MARKED: %s!", "⚔️ คู่ปรับตัวฉกาจ: %s!") % String(nres.get("nemesis_name", atk_c.display_name)), Color(1.0, 0.44, 0.36))
				if entity_id == 888 and atk_c.is_local_player and world_ref != null and world_ref.has_method("record_practice_damage"):
					world_ref.call("record_practice_damage", amount, is_crit or eff_headshot_hit, false, "sparring_bot")
				if world_ref != null and world_ref.has_method("advance_royal_contract"):
					world_ref.call("advance_royal_contract", atk_c.entity_id, "deal_damage", amount)
				if not bypass_armor:
					atk_c.play_starforged_hit_ring(hit_pos)
					if not _in_elemental_reaction:
						atk_c.add_power_charge(1)
						if atk_c.overcharge_buff_timer <= 0.0:
							atk_c.add_overcharge(amount * 0.045, "damage")
							if amount >= 25.0 and atk_c.team_id != team_id and world_ref != null and ("weapon_mastery_service" in world_ref) and world_ref.weapon_mastery_service != null:
								var wm_dist: float = atk_c.global_position.distance_to(global_position)
								var wm_mythic: bool = (atk_c.weapon_rarity >= 3 or atk_c.starforged_weapon)
								var wm_res: Dictionary = world_ref.weapon_mastery_service.record_weapon_hit(atk_c.entity_id, atk_c.get_weapon_class(), Time.get_ticks_msec() * 0.001, wm_mythic, wm_dist, is_crit or eff_headshot_hit)
								if bool(wm_res.get("triggered", false)):
									world_ref.weapon_mastery_service.apply_weapon_flow(atk_c, wm_res, GameConfig.ui_language == "en", world_ref.hud, world_ref.match_timeline, world_ref._match_elapsed)
						if atk_c.has_perk("vampiric_edge") and atk_c.life_state != LifeState.ELIMINATED:
							var prev_lifesteal := atk_c.hp
							atk_c.hp = minf(atk_c.max_hp, atk_c.hp + amount * 0.12)
							var ls_gained := int(round(atk_c.hp - prev_lifesteal))
							if ls_gained > 0 and world_ref != null and world_ref.has_method("show_heal_number_all"):
								world_ref.call("show_heal_number_all", atk_c.global_position + Vector3(0.0, 1.9, 0.0), ls_gained, true)
						if atk_c.has_perk("frost_rounds") and life_state != LifeState.ELIMINATED:
							frost_slow_timer = maxf(frost_slow_timer, 1.8)
							if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
								world_ref.call("spawn_vfx_burst_all", hit_pos, Color(0.38, 0.90, 1.0), 0.72)
						if atk_c.active_scroll_id == "flame_scroll" and life_state != LifeState.ELIMINATED:
							_scroll_burn_timer = 3.0
							_scroll_burn_tick = 0.0
							_scroll_burn_attacker = attacker_id
							if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
								world_ref.call("spawn_vfx_burst_all", hit_pos, Color(1.0, 0.48, 0.18), 0.78)
						var ember_rush_prime := false
						if atk_c.forge_ember_rush_timer > 0.0 and atk_c.forge_ember_rush_pyro_ready and atk_c.team_id != team_id:
							atk_c.forge_ember_rush_pyro_ready = false
							ember_rush_prime = true
						if atk_c.team_id != team_id:
							var now_ms_el: int = Time.get_ticks_msec()
							if barrel_or_nova_frost_raised:
								hit_prime_elem = "frost"
							elif barrel_ember_raised or ember_rush_prime:
								hit_prime_elem = "ember"
							elif barrel_frost_raised:
								hit_prime_elem = ""
							elif not emp_prime_elem.is_empty():
								hit_prime_elem = emp_prime_elem
							elif not atk_c._pending_proj_element.is_empty():
								hit_prime_elem = atk_c._pending_proj_element
							elif atk_c._last_sky_ambush_hit_msec >= 0 and (now_ms_el - atk_c._last_sky_ambush_hit_msec) <= 50:
								hit_prime_elem = "gale"
								atk_c._last_sky_ambush_hit_msec = -1
							elif atk_c._last_ambush_strike_msec >= 0 and (now_ms_el - atk_c._last_ambush_strike_msec) <= 2000:
								hit_prime_elem = "starlight"
								atk_c._last_ambush_strike_msec = -1
							elif shadow_exec_prime_starlight:
								hit_prime_elem = "starlight"
							elif atk_c.has_perk("frost_rounds"):
								hit_prime_elem = "frost"
							elif atk_c.starforged_weapon and atk_c.weapon_rarity >= 3:
								hit_prime_elem = "starlight"
							elif atk_c.active_scroll_id == "flame_scroll":
								hit_prime_elem = "ember"
							elif atk_c.active_scroll_id == "river_scroll":
								hit_prime_elem = "frost"
							elif atk_c.active_scroll_id == "gale_scroll":
								hit_prime_elem = "gale"
							elif atk_c.active_scroll_id == "star_scroll":
								hit_prime_elem = "starlight"
				src_pos = atk_c.global_position
			else:
				amount *= get_damage_taken_mult(bypass_armor)
		else:
			amount *= get_damage_taken_mult(bypass_armor)
	else:
		amount *= get_damage_taken_mult(bypass_armor)
		if not bypass_armor and not _in_elemental_reaction:
			if barrel_or_nova_frost_raised:
				hit_prime_elem = "frost"
			elif barrel_ember_raised:
				hit_prime_elem = "ember"
			elif attacker_id == -997:
				hit_prime_elem = "ember"
			elif attacker_id == -996:
				hit_prime_elem = "frost"

	_last_seen_frost_slow_timer = frost_slow_timer
	_last_seen_frost_barrel_timer = frost_barrel_slow_timer
	_last_seen_scroll_burn_timer = _scroll_burn_timer
	_record_recent_damage(amount, attacker_id, atk_c_ref, bypass_armor)

	if knockback.length_squared() > 0.01 and not (class_id == "warrior" and knockback_immune_timer > 0.0):
		velocity += knockback + Vector3(0.0, 4.0, 0.0)

	# Auto-dismount & auto-stow Wind Glider when hit! Combatant hit while mounted triggers 2.75s Combat Remount CD & cancels mount/shrine channels!
	if not bypass_armor and attacker_id > 0:
		if is_fishing:
			cancel_fishing(false)
		if is_gliding:
			_stow_glider_authority()
		if shrine_channel_left > 0.0:
			shrine_channel_left = 0.0
			shrine_channel_label = ""
		if life_state == LifeState.MOUNTED:
			# Round 75+81: Pony Combat Absorb Window (340 DMG during Gallop Spur & 0.8s after Hoof-Kick absorbs Common hits without 1-shot dismount!)
			if mount_absorb_timer > 0.0 and mount_absorb_pool >= amount:
				mount_absorb_pool = maxf(0.0, mount_absorb_pool - amount)
				amount *= 0.50
				AudioManager.play_sfx_3d("mount_armor_shrug", global_position + Vector3(0.0, 1.1, 0.0), -2.0)
				AudioManager.play_sfx_3d("mount_shield_absorb", global_position + Vector3(0.0, 1.1, 0.0), -2.5)
				if world_ref != null and world_ref.has_method("spawn_vfx_burst_all"):
					world_ref.call("spawn_vfx_burst_all", hit_pos, Color(1.0, 0.88, 0.40), 0.95)
			else:
				mount_absorb_pool = 0.0
				mount_absorb_timer = 0.0
				life_state = LifeState.HUMAN
				remount_combat_cd = 2.75
				mount_channel_left = 0.0
				mount_spur_timer = 0.0
				_mount_spur_vfx_cd = 0.0
				is_mount_on_road = false
				_mount_road_dust_cd = 0.0
				if NetworkManager.is_networked:
					_rpc_notify_remount_cd.rpc(remount_combat_cd)
				_refresh_state_visuals()
		elif mount_channel_left > 0.0:
			mount_channel_left = 0.0
			if NetworkManager.is_networked:
				_rpc_notify_remount_cd.rpc(0.0)
	elif not bypass_armor:
		if is_gliding:
			_stow_glider_authority()
		if life_state == LifeState.MOUNTED:
			life_state = LifeState.HUMAN
			mount_channel_left = 0.0
			mount_spur_timer = 0.0
			_mount_spur_vfx_cd = 0.0
			is_mount_on_road = false
			_mount_road_dust_cd = 0.0
			_refresh_state_visuals()

	var prev_armor: float = armor
	var prev_life_state: int = life_state
	var armor_dmg := 0.0
	var hp_dmg := 0.0
	var broke_shield := false
	if life_state == LifeState.CHICKEN:
		chicken_hp -= amount
		var chk_hit_kind: String = "boss" if (not bypass_armor and attacker_id < 0) else "hp"
		if world_ref != null and world_ref.has_method("notify_damage_received"):
			world_ref.call("notify_damage_received", entity_id, src_pos, amount, bypass_armor, chk_hit_kind)
		if world_ref != null and world_ref.has_method("show_damage_number_all"):
			world_ref.call("show_damage_number_all", hit_pos, int(round(amount)), Color(1.0, 0.50, 0.14), is_crit)
		if chicken_hp <= 0.0:
			chicken_hp = 0.0
			if eff_headshot_hit and is_instance_valid(atk_c_ref) and atk_c_ref != self:
				atk_c_ref.headshot_finishers += 1
				AudioManager.play_sfx_3d("headshot_kill_crunch", hit_pos, -1.8)
			_trigger_attacker_star_scroll(attacker_id)
			_eliminate_authority(_last_attacker_id)
			_notify_attacker_target_preview(atk_c_ref, attacker_id, amount, false)
			return
		if _chicken_extra_hits < 2:
			_chicken_extra_hits += 1
			_refresh_chicken_bruise_visuals(cluck_count, _chicken_bruise_seed, _chicken_extra_hits)
			if NetworkManager.is_networked:
				_rpc_sync_chicken_bruises.rpc(cluck_count, _chicken_bruise_seed, _chicken_extra_hits)
	else:
		var pierce_frac := clampf(armor_pierce_fraction, 0.0, 1.0)
		var rem := amount
		var overshield_dmg := 0.0
		if not bypass_armor and overshield_hp > 0.0:
			overshield_dmg = minf(overshield_hp, rem)
			overshield_hp -= overshield_dmg
			rem = maxf(0.0, rem - overshield_dmg)
		if not bypass_armor and armor > 0.0 and rem > 0.0:
			var shieldable_dmg := rem * (1.0 - pierce_frac)
			armor_dmg = minf(armor, shieldable_dmg)
			armor -= armor_dmg
			rem = (shieldable_dmg - armor_dmg) + (rem * pierce_frac)
			if armor <= 0.0:
				armor = 0.0
				broke_shield = true
		armor_dmg += overshield_dmg
		if rem > 0.0:
			hp_dmg = rem
			hp -= rem
		var hit_kind: String = "hp"
		if broke_shield:
			hit_kind = "shield_break"
		elif not bypass_armor and attacker_id < 0:
			hit_kind = "boss"
		elif armor_dmg >= 1.0 and hp_dmg < 1.0:
			hit_kind = "armor"
		if world_ref != null and world_ref.has_method("notify_damage_received"):
			world_ref.call("notify_damage_received", entity_id, src_pos, amount, bypass_armor, hit_kind)
		if not bypass_armor and amount >= 1.0:
			trigger_victim_hit_flash(0.065)
		if world_ref != null and world_ref.has_method("show_damage_number_all"):
			if armor_dmg >= 1.0 and hp_dmg >= 1.0:
				world_ref.call("show_damage_number_all", hit_pos + Vector3(-0.32, 0.16, 0.0), int(round(armor_dmg)), Color(0.24, 0.86, 1.0), false)
				world_ref.call("show_damage_number_all", hit_pos + Vector3(0.32, 0.0, 0.0), int(round(hp_dmg)), Color(0.98, 0.98, 1.0), is_crit)
			elif armor_dmg >= 1.0:
				world_ref.call("show_damage_number_all", hit_pos, int(round(armor_dmg)), Color(0.24, 0.86, 1.0), is_crit)
			else:
				world_ref.call("show_damage_number_all", hit_pos, int(round(amount)), Color(0.98, 0.98, 1.0), is_crit)
		if broke_shield:
			if is_instance_valid(atk_c_ref) and atk_c_ref != self:
				atk_c_ref.armor_breaks_inflicted += 1
				atk_c_ref.emit_signal("stats_changed", atk_c_ref)
			emit_signal("armor_shattered", self, attacker_id)
			_play_armor_shatter_fx_local(attacker_id, false)
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_armor_shatter_fx.rpc(attacker_id)
			if world_ref != null and world_ref.has_method("notify_shield_break_all"):
				world_ref.call("notify_shield_break_all", global_position + Vector3(0.0, 1.25, 0.0), attacker_id)
			else:
				AudioManager.play_sfx_3d("armor_break", global_position)
		if hp <= 0.0:
			hp = 0.0
			if eff_headshot_hit and is_instance_valid(atk_c_ref) and atk_c_ref != self:
				atk_c_ref.headshot_finishers += 1
				AudioManager.play_sfx_3d("headshot_kill_crunch", hit_pos, -1.8)
			cluck_count += 1
			if cluck_count > MAX_CLUCKS:
				_trigger_attacker_star_scroll(attacker_id)
				_eliminate_authority(_last_attacker_id)
				_notify_attacker_target_preview(atk_c_ref, attacker_id, amount, prev_armor > 0.0 and armor <= 0.0)
				return
			life_state = LifeState.CHICKEN
			if world_ref != null and "boss_chicken_service" in world_ref and world_ref.boss_chicken_service != null:
				world_ref.boss_chicken_service.reset_chicken_down_state(entity_id)
			chicken_hp = CHICKEN_MAX_HP
			chicken_iframe_timer = 0.45
			chicken_dash_cd = 0.0
			_chicken_dash_timer = 0.0
			chicken_peck_cd = 0.0
			chicken_egg_cd = 0.0
			_chicken_revive_bonuses_used = 0
			mount_spur_timer = 0.0
			_mount_spur_vfx_cd = 0.0
			is_mount_on_road = false
			_mount_road_dust_cd = 0.0
			mount_vault_empowered_timer = 0.0
			is_ads = false
			if is_ziplining:
				exit_zipline(false)
			_stow_glider_authority()
			sky_ambush_timer = 0.0
			sky_ring_combo = 0
			sky_ring_combo_timer = 0.0
			_was_gliding_prev = false
			cancel_active_channels()
			chicken_timer = get_effective_chicken_revive_time()
			_last_chicken_tick_sec = 4
			_chicken_extra_hits = 0
			_chicken_bruise_seed = int(Time.get_ticks_usec() ^ (entity_id * 48271) ^ (cluck_count * 7919) ^ randi())
			_refresh_chicken_bruise_visuals(cluck_count, _chicken_bruise_seed, 0)
			if NetworkManager.is_networked:
				_rpc_sync_chicken_bruises.rpc(cluck_count, _chicken_bruise_seed, 0)
			_refresh_state_visuals()
			if world_ref != null and world_ref.has_method("on_combatant_chickened"):
				world_ref.call("on_combatant_chickened", self, attacker_id)
			if prev_life_state != LifeState.CHICKEN and prev_life_state != LifeState.ELIMINATED:
				_play_chicken_knockdown_fx_local(attacker_id)
				if NetworkManager.is_networked and multiplayer.is_server():
					_rpc_chicken_knockdown_fx.rpc(attacker_id)

	if NetworkManager.is_networked:
		_rpc_sync_life_state.rpc(life_state, hp, armor, chicken_hp, chicken_timer, cluck_count)
	emit_signal("stats_changed", self)
	_notify_attacker_target_preview(atk_c_ref, attacker_id, amount, prev_armor > 0.0 and armor <= 0.0)
	if not hit_prime_elem.is_empty() and not _in_elemental_reaction and life_state != LifeState.ELIMINATED and life_state != LifeState.CHICKEN:
		apply_elemental_prime(hit_prime_elem, attacker_id, ELEMENTAL_PRIME_DEFAULT_DURATION)


func _get_local_player_combatant() -> Combatant:
	if is_local_player:
		return self
	if world_ref == null:
		return null
	if "local_player" in world_ref:
		var lp_raw: Variant = world_ref.get("local_player")
		if lp_raw is Combatant and is_instance_valid(lp_raw):
			return lp_raw as Combatant
	if "combatants" in world_ref:
		var cmap: Variant = world_ref.get("combatants")
		if cmap is Dictionary:
			for c_raw in (cmap as Dictionary).values():
				if c_raw is Combatant and is_instance_valid(c_raw):
					var cc: Combatant = c_raw as Combatant
					if cc.is_local_player:
						return cc
	return null


func _spawn_armor_shatter_vfx(pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root: Node3D = Node3D.new()
	fx_root.name = "ArmorBreakShatterFX"
	fx_root.position = pos

	var ring_mesh: TorusMesh = TorusMesh.new()
	ring_mesh.inner_radius = 0.56
	ring_mesh.outer_radius = 0.78
	ring_mesh.rings = 16
	ring_mesh.ring_segments = 8
	var ring_mat: StandardMaterial3D = StandardMaterial3D.new()
	ring_mat.albedo_color = Color(0.36, 0.96, 1.0, 0.92)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(0.36, 0.96, 1.0)
	ring_mat.emission_energy_multiplier = 2.4
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_mesh.material = ring_mat
	var ring_mi: MeshInstance3D = MeshInstance3D.new()
	ring_mi.name = "ArmorShatterRing"
	ring_mi.mesh = ring_mesh
	ring_mi.material_override = ring_mat
	ring_mi.scale = Vector3.ONE * 0.65
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	var shard_nodes: Array[MeshInstance3D] = []
	var shard_mats: Array[StandardMaterial3D] = []
	var shard_ends: Array[Vector3] = []
	var shard_rots: Array[Vector3] = []
	var shard_count: int = 8
	for i in range(shard_count):
		var is_ice: bool = (i % 2 == 0)
		var scol: Color = Color(0.92, 0.99, 1.0, 0.96) if is_ice else Color(0.28, 0.92, 1.0, 0.96)
		var cm: CylinderMesh = CylinderMesh.new()
		cm.top_radius = 0.0
		cm.bottom_radius = 0.095
		cm.height = 0.30
		cm.radial_segments = 4
		cm.rings = 1
		var smat: StandardMaterial3D = StandardMaterial3D.new()
		smat.albedo_color = scol
		smat.emission_enabled = true
		smat.emission = scol
		smat.emission_energy_multiplier = 2.4
		smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smat.cull_mode = BaseMaterial3D.CULL_DISABLED
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		cm.material = smat
		var smi: MeshInstance3D = MeshInstance3D.new()
		smi.name = "ArmorShard_%d" % i
		smi.mesh = cm
		smi.material_override = smat
		var ang: float = (TAU * float(i)) / float(shard_count)
		smi.position = Vector3(cos(ang) * 0.45, randf_range(-0.18, 0.25), sin(ang) * 0.45)
		smi.rotation_degrees = Vector3(randf_range(-35.0, 35.0), rad_to_deg(-ang), randf_range(-35.0, 35.0))
		smi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(smi)
		shard_nodes.append(smi)
		shard_mats.append(smat)
		shard_ends.append(Vector3(cos(ang) * randf_range(1.45, 2.15), randf_range(0.15, 0.95), sin(ang) * randf_range(1.45, 2.15)))
		shard_rots.append(smi.rotation_degrees + Vector3(randf_range(140.0, 260.0), randf_range(-180.0, 180.0), randf_range(120.0, 240.0)))

	host_parent.add_child(fx_root)
	var tw: Tween = fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3.ONE * 2.25, 0.36).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.36)
	for i in range(shard_nodes.size()):
		tw.tween_property(shard_nodes[i], "position", shard_ends[i], 0.42).set_ease(Tween.EASE_OUT)
		tw.tween_property(shard_nodes[i], "rotation_degrees", shard_rots[i], 0.42)
		tw.tween_property(shard_nodes[i], "scale", Vector3.ONE * 0.12, 0.42)
		tw.tween_property(shard_mats[i], "albedo_color:a", 0.0, 0.42)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func _play_armor_shatter_fx_local(attacker_id: int, emit_client_signal: bool = false) -> void:
	AudioManager.play_sfx_3d("armor_break_shatter", global_position + Vector3(0.0, 1.25, 0.0), -0.5)
	_spawn_armor_shatter_vfx(global_position + Vector3(0.0, 1.15, 0.0))
	if emit_client_signal:
		if attacker_id > 0 and world_ref != null and "combatants" in world_ref:
			var atk_raw: Variant = world_ref.combatants.get(attacker_id)
			if atk_raw is Combatant and is_instance_valid(atk_raw) and atk_raw != self:
				var atk_c: Combatant = atk_raw as Combatant
				atk_c.armor_breaks_inflicted += 1
				atk_c.emit_signal("stats_changed", atk_c)
		emit_signal("armor_shattered", self, attacker_id)
	var lp: Combatant = _get_local_player_combatant()
	if is_instance_valid(lp) and attacker_id == lp.entity_id and lp != self:
		lp.trigger_hitstop(0.03)
		if lp.has_method("add_camera_shake"):
			lp.call("add_camera_shake", 0.14)
		if world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("on_armor_break_confirm"):
			world_ref.hud.call("on_armor_break_confirm", self)


func _play_chicken_knockdown_fx_local(attacker_id: int) -> void:
	AudioManager.play_sfx_3d("chicken_knockdown_pop", global_position + Vector3(0.0, 1.0, 0.0), -0.5)
	var lp: Combatant = _get_local_player_combatant()
	if is_instance_valid(lp) and attacker_id == lp.entity_id and lp != self:
		lp.trigger_hitstop(0.045)
		if lp.has_method("add_camera_shake"):
			lp.call("add_camera_shake", 0.17)
		if world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("on_chicken_knockdown_confirm"):
			world_ref.hud.call("on_chicken_knockdown_confirm", self)


func _notify_attacker_target_preview(atk_c: Combatant, attacker_id: int, dmg_amount: float, broke_armor_now: bool) -> void:
	if not is_instance_valid(atk_c) or atk_c == self or atk_c.team_id == team_id or attacker_id <= 0:
		return
	if atk_c.is_local_player:
		if world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("show_target_health_preview"):
			world_ref.hud.call("show_target_health_preview", self, dmg_amount, broke_armor_now)
	elif NetworkManager.is_networked and multiplayer.is_server() and (not atk_c.is_bot) and attacker_id > 1:
		_rpc_target_health_preview.rpc_id(attacker_id, dmg_amount, broke_armor_now, hp, armor, chicken_hp, life_state)


func _revive_from_chicken_authority() -> void:
	if life_state != LifeState.CHICKEN:
		return
	life_state = LifeState.HUMAN
	hp = max_hp * 0.55
	# Round 34 + Round 102: Chicken Survivor Triumphant Revive (+150 Comeback Armor, -2.0s Move CD & 2.2s speed burst!)
	var r102_arm: float = 150.0
	var r102_mv_shave: float = 2.0
	var r102_rev_res: Dictionary = {}
	if world_ref != null and "boss_chicken_service" in world_ref and world_ref.boss_chicken_service != null:
		r102_rev_res = world_ref.boss_chicken_service.record_chicken_revive_triumph(entity_id)
		r102_arm = float(r102_rev_res.get("armor_restore", 150.0))
		r102_mv_shave = float(r102_rev_res.get("move_cd_shave", 2.0))
	armor = minf(max_armor, armor + r102_arm)
	move_ab_cd = maxf(0.0, move_ab_cd - r102_mv_shave)
	_speed_boost_timer = maxf(_speed_boost_timer, 2.2)
	if is_local_player and world_ref != null and world_ref.has_method("record_local_timeline_event"):
		world_ref.call("record_local_timeline_event", "chicken_clutch", "Chicken Clutch!", "รอดตายร่างไก่!", 4)
	chicken_hp = CHICKEN_MAX_HP
	chicken_iframe_timer = 0.0
	chicken_dash_cd = 0.0
	_chicken_dash_timer = 0.0
	chicken_peck_cd = 0.0
	chicken_egg_cd = 0.0
	_chicken_revive_bonuses_used = 0
	_chicken_extra_hits = 0
	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = 0.0
	_refresh_primed_element_visual()
	_refresh_chicken_bruise_visuals(0, 0, 0)
	if NetworkManager.is_networked:
		_rpc_sync_chicken_bruises.rpc(0, 0, 0)
		_rpc_sync_life_state.rpc(life_state, hp, armor, chicken_hp, chicken_timer, cluck_count)
	_refresh_state_visuals()
	AudioManager.play_sfx_3d("chicken_revive_shield", global_position, -2.0)
	AudioManager.play_sfx_3d("chicken_revive_triumph", global_position, -1.5)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		var rev_msg: String = String(r102_rev_res.get("popup_en" if GameConfig.ui_language == "en" else "popup_th", ""))
		if rev_msg.is_empty():
			rev_msg = "🔥 CLUTCH SURVIVOR! (+150 Comeback Armor • -2s Movement CD!)" if GameConfig.ui_language == "en" else "🔥 รอดตายคืนร่างสุดปาฏิหาริย์! (+150 เกราะคืนชีพ • -2 วิ CD เคลื่อนที่!)"
		world_ref.hud.call("push_combat_popup", rev_msg, Color(0.45, 0.96, 0.72))
	if world_ref != null and world_ref.has_method("on_combatant_revived"):
		world_ref.call("on_combatant_revived", self)
	emit_signal("stats_changed", self)


func resurrect_at_forge_authority(forge_pos: Vector3) -> void:
	if life_state != LifeState.ELIMINATED:
		return
	var sx := forge_pos.x + 2.8
	var sz := forge_pos.z + 2.8
	var sy := maxf(forge_pos.y, TerrainMath.get_height(sx, sz)) + 0.35
	global_position = Vector3(sx, sy, sz)
	velocity = Vector3.ZERO
	_soar_timer = 0.0
	_stow_glider_authority()
	_leap_slam_pending = false
	_scroll_burn_timer = 0.0
	frost_slow_timer = 0.0
	frost_barrel_slow_timer = 0.0
	custom_slow_timer = 0.0
	custom_slow_mult = 1.0
	_clear_campfire_feast_bonus()
	duo_resonance_timer = 0.0
	duo_resonance_cd = 0.0
	duo_resonance_pair_type = ""
	duo_resonance_pair_label = ""
	festival_vigor_timer = 0.0
	reset_kill_streak_authority()
	sky_ambush_timer = 0.0
	sky_ring_combo = 0
	sky_ring_combo_timer = 0.0
	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = 0.0
	empowered_counter_timer = 0.0
	empowered_strike_timer = 0.0
	empowered_strike_element = ""
	empowered_strike_source = ""
	_perfect_dodge_cd = 0.0
	_perfect_dodge_speed_timer = 0.0
	knockback_immune_timer = 0.0
	_bloodforge_kb_icd = 0.0
	is_crouching = false
	mount_absorb_pool = 0.0
	mount_absorb_timer = 0.0
	_star_scroll_elim_rewarded = false
	_windseeker_shot_timer = 0.0
	_shadow_exec_shot_timer = 0.0
	recent_damage_log.clear()
	_refresh_primed_element_visual()
	_was_gliding_prev = false
	_coyote_timer = 0.0
	_jump_buffer_timer = 0.0
	_air_max_fall_speed = 0.0
	_was_on_floor_prev = false
	feather_dazzle_timer = 0.0
	_combat_aim_timer = 0.0
	chicken_iframe_timer = 0.0
	chicken_dash_cd = 0.0
	_chicken_dash_timer = 0.0
	chicken_peck_cd = 0.0
	chicken_egg_cd = 0.0
	_chicken_revive_bonuses_used = 0
	mount_spur_cd = 0.0
	mount_spur_timer = 0.0
	mount_vault_cd = 0.0
	_mount_spur_vfx_cd = 0.0
	is_mount_on_road = false
	_mount_road_chime_cd = 0.0
	_mount_road_dust_cd = 0.0
	mount_hoof_kick_cd = 0.0
	mount_vault_empowered_timer = 0.0
	_arcane_shave_budget = ARCANE_SHAVE_CAP_PER_SEC
	_ultimate_pose_timer = 0.0
	_ultimate_pose_class = ""
	is_ads = false
	remount_combat_cd = 0.0
	potion_use_cd = 0.0
	tactical_f_cd = 0.0
	shield_bash_timer = 0.0
	scout_flare_timer = 0.0
	smoke_veil_timer = 0.0
	cancel_active_channels()
	life_state = LifeState.HUMAN
	hp = max_hp * 0.75
	armor = max_armor * 0.5
	chicken_hp = CHICKEN_MAX_HP
	cluck_count = 0
	_chicken_extra_hits = 0
	_chicken_prev_bruise_zones.clear()
	_refresh_chicken_bruise_visuals(0, 0, 0)
	if NetworkManager.is_networked:
		_rpc_sync_chicken_bruises.rpc(0, 0, 0)
		_rpc_resurrect_teleport.rpc(global_position)
		_rpc_sync_pose.rpc(global_position, _visual_yaw, Vector3.ZERO, false)
		_rpc_sync_life_state.rpc(life_state, hp, armor, chicken_hp, chicken_timer, cluck_count)
		_sync_r60_buffs_to_clients()
		_sync_r62_duo_resonance_to_clients()
		_sync_r63_festival_to_clients()
	_refresh_state_visuals()
	if has_method("reset_camera_to_self"):
		call("reset_camera_to_self")
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("✨ Revived at the Realm Forge! Back in the fight!", "✨ คืนชีพที่เตาหลอม Forge สำเร็จ! กลับเข้าสู่สนามรบ!"), Color(0.45, 0.96, 0.72))
	if world_ref != null and world_ref.has_method("on_combatant_revived"):
		world_ref.call("on_combatant_revived", self)
	emit_signal("stats_changed", self)


func _eliminate_authority(killer_id: int) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	life_state = LifeState.ELIMINATED
	chicken_iframe_timer = 0.0
	shield_bash_timer = 0.0
	smoke_veil_timer = 0.0
	feather_dazzle_timer = 0.0
	custom_slow_timer = 0.0
	custom_slow_mult = 1.0
	_clear_campfire_feast_bonus()
	clear_duo_resonance_authority(false)
	festival_vigor_timer = 0.0
	sky_ambush_timer = 0.0
	sky_ring_combo = 0
	sky_ring_combo_timer = 0.0
	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = 0.0
	empowered_counter_timer = 0.0
	empowered_strike_timer = 0.0
	empowered_strike_element = ""
	empowered_strike_source = ""
	_perfect_dodge_cd = 0.0
	_perfect_dodge_speed_timer = 0.0
	knockback_immune_timer = 0.0
	_bloodforge_kb_icd = 0.0
	is_crouching = false
	mount_absorb_pool = 0.0
	mount_absorb_timer = 0.0
	_star_scroll_elim_rewarded = false
	_windseeker_shot_timer = 0.0
	_shadow_exec_shot_timer = 0.0
	is_mount_on_road = false
	_mount_road_chime_cd = 0.0
	_mount_road_dust_cd = 0.0
	mount_distance_traveled_m = 0.0
	_mount_contract_accum_m = 0.0
	mount_hoof_kick_cd = 0.0
	is_storm_runner_active = false
	_storm_runner_sfx_cd = 0.0
	_storm_runner_vfx_cd = 0.0
	mount_hoof_kicks_landed = 0
	mount_vault_empowered_timer = 0.0
	_refresh_primed_element_visual()
	_was_gliding_prev = false
	_coyote_timer = 0.0
	_jump_buffer_timer = 0.0
	_air_max_fall_speed = 0.0
	_was_on_floor_prev = false
	mount_spur_timer = 0.0
	_mount_spur_vfx_cd = 0.0
	is_mount_on_road = false
	_mount_road_dust_cd = 0.0
	mount_vault_empowered_timer = 0.0
	if is_ziplining:
		exit_zipline(false)
	_stow_glider_authority()
	cancel_active_channels()
	if NetworkManager.is_networked:
		_rpc_sync_life_state.rpc(life_state, 0.0, 0.0, 0.0, 0.0, cluck_count)
	_refresh_state_visuals()
	if world_ref != null and world_ref.has_method("on_combatant_eliminated"):
		world_ref.call("on_combatant_eliminated", self, killer_id)
	if kill_streak > 0 or _streak_armor_bonus_applied:
		reset_kill_streak_authority()
	_sync_r63_festival_to_clients()


func apply_spirit_scroll(scroll_id: String) -> bool:
	if not GameConfig.SPIRIT_SCROLLS.has(scroll_id):
		return false
	if active_scroll_id == "river_scroll" and scroll_id != "river_scroll":
		max_armor = maxf(1500.0, max_armor - 180.0)
		armor = minf(armor, max_armor)
	var was_river := (active_scroll_id == "river_scroll")
	active_scroll_id = scroll_id
	var sdef: Dictionary = GameConfig.SPIRIT_SCROLLS[scroll_id]
	if scroll_id == "river_scroll":
		if not was_river:
			max_armor += 180.0
		armor = minf(max_armor, armor + 180.0)
	AudioManager.play_sfx_3d(String(sdef.get("sfx", "forge_scroll_craft")), global_position, -2.5)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		world_ref.hud.call("push_combat_popup", ("%s Inscribed %s!" % [String(sdef["icon"]), String(sdef.get("name", sdef["thai"]))]) if GameConfig.ui_language == "en" else ("%s ประทับตรา %s! (%s)" % [String(sdef["icon"]), String(sdef["thai"]), String(sdef["short"])]), sdef["color"])
	sync_meta_state_to_clients()
	refresh_build_harmony_authority(true)
	emit_signal("stats_changed", self)
	return true


func _trigger_attacker_star_scroll(attacker_id: int) -> void:
	if attacker_id <= 0 or world_ref == null or not ("combatants" in world_ref):
		return
	var atk_node: Variant = world_ref.combatants.get(attacker_id)
	if not (atk_node is Combatant) or atk_node == self:
		return
	var atk_c := atk_node as Combatant
	if atk_c.life_state != LifeState.ELIMINATED:
		atk_c.add_overcharge(30.0, "takedown")
	if atk_c.active_scroll_id != "star_scroll" or atk_c.life_state == LifeState.ELIMINATED:
		return
	var p_hp := atk_c.hp
	var p_ar := atk_c.armor
	atk_c.hp = minf(atk_c.max_hp, atk_c.hp + 180.0)
	atk_c.armor = minf(atk_c.max_armor, atk_c.armor + 120.0)
	var g_hp := int(round(atk_c.hp - p_hp))
	var g_ar := int(round(atk_c.armor - p_ar))
	if g_hp > 0 and world_ref.has_method("show_heal_number_all"):
		world_ref.call("show_heal_number_all", atk_c.global_position + Vector3(0.0, 2.0, 0.0), g_hp, true)
	if g_ar > 0 and world_ref.has_method("show_heal_number_all"):
		world_ref.call("show_heal_number_all", atk_c.global_position + Vector3(0.35, 1.8, 0.0), g_ar, false)
	if world_ref.has_method("spawn_vfx_burst_all"):
		world_ref.call("spawn_vfx_burst_all", atk_c.global_position + Vector3(0.0, 1.4, 0.0), Color(0.88, 0.66, 1.0), 1.05)
	AudioManager.play_sfx_3d("scroll_starlight_burst", atk_c.global_position, -2.5)
	atk_c.emit_signal("stats_changed", atk_c)


func set_kill_leader(active: bool) -> void:
	is_kill_leader = active
	if active and _bounty_crown_node == null:
		var c_path := "res://assets/models/custom/king_bounty_crown.glb"
		if ResourceLoader.exists(c_path):
			var ps: PackedScene = load(c_path)
			if ps != null:
				_bounty_crown_node = ps.instantiate() as Node3D
				_bounty_crown_node.name = "KingBountyCrown"
				_bounty_crown_node.scale = Vector3.ONE * 1.15
				_bounty_crown_node.position = Vector3(0.0, 2.58, 0.0)
				add_child(_bounty_crown_node)
	if _bounty_crown_node != null and is_instance_valid(_bounty_crown_node):
		_bounty_crown_node.visible = active and life_state != LifeState.ELIMINATED


func _refresh_weapon_rarity_visuals() -> void:
	_refresh_weapon_glow()


func _refresh_weapon_glow() -> void:
	_refresh_ascended_synergy()
	if _last_glow_rarity != weapon_rarity:
		var prev_r := _last_glow_rarity
		_last_glow_rarity = weapon_rarity
		if is_instance_valid(_human_node):
			SkinApplier._retain_node_materials(_human_node.find_child("WeaponAttachment", true, false))
		var swapped := SkinApplier.swap_weapon_model_tier(_human_node, get_weapon_class(), weapon_rarity)
		SkinApplier.apply_weapon_rarity_glow(_human_node, weapon_rarity)
		if swapped and weapon_rarity >= 3 and prev_r >= 0 and is_local_player:
			AudioManager.play_sfx("mythic_upgrade", -2.5)
			if world_ref != null and ("weapon_mastery_service" in world_ref) and world_ref.weapon_mastery_service != null:
				if world_ref.weapon_mastery_service.should_play_mythic_unsheathe(entity_id, Time.get_ticks_msec() * 0.001):
					AudioManager.play_sfx("mythic_weapon_unsheathe_ring", -2.0)
	_refresh_starforged_weapon_aura()


func _refit_weapon_model() -> void:
	if _human_node != null and is_instance_valid(_human_node):
		var wa := _human_node.find_child("WeaponAttachment", true, false) as BoneAttachment3D
		if wa != null:
			if _human_skeleton != null and is_instance_valid(_human_skeleton):
				var candidates := ["WeaponHold.L", "hand_l", "MiddleHand.L", "Hand.L", "handslot.l"] if get_weapon_class() == "hunter" else ["WeaponHold.R", "hand_r", "MiddleHand.R", "Hand.R", "handslot.r"]
				for cand in candidates:
					if _human_skeleton.find_bone(cand) >= 0:
						wa.bone_name = cand
						break
			SkinApplier._retain_node_materials(wa)
			SkinApplier.swap_weapon_model_tier(_human_node, get_weapon_class(), weapon_rarity)
			if bool(_human_node.get_meta("is_chibi_rig", false)) and (wa.bone_name in ["WeaponHold.R", "WeaponHold.L", "hand_r", "hand_l"]):
				var grip_pos := Vector3(0.0, -0.17, 0.0)
				var grip_sc: float = 0.66
				var muzzle_tip := Vector3(0.0, 0.80, 0.0)
				match get_weapon_class():
					"assassin":
						grip_pos = Vector3(0.0, 0.048, -0.015)
						grip_sc = 0.76
						muzzle_tip = Vector3(0.0, 0.062, 0.98)
					"hunter":
						grip_pos = Vector3.ZERO
						grip_sc = 0.78
						muzzle_tip = Vector3(0.026, 0.015, 0.48)
					"mage":
						grip_pos = Vector3(0.0, -0.06, 0.0)
						grip_sc = 0.78
						muzzle_tip = Vector3(0.0, 1.24, 0.0)
				for ch in wa.get_children():
					if ch is Node3D and not (ch.name in ["RarityAuraOrb", "RarityAuraLight", "MuzzlePoint", "StarforgedWeaponShimmer"]):
						var w_nd := ch as Node3D
						w_nd.position = grip_pos
						w_nd.rotation_degrees = Vector3.ZERO
						w_nd.scale = Vector3.ONE * grip_sc
						break
				wa.set_meta("w_pos", grip_pos)
				wa.set_meta("w_rot", Vector3.ZERO)
				var muzzle_nd := wa.get_node_or_null("MuzzlePoint") as Node3D
				if muzzle_nd != null:
					muzzle_nd.position = grip_pos + muzzle_tip * grip_sc
			SkinApplier.apply_weapon_rarity_glow(_human_node, weapon_rarity)
			SkinApplier.set_bow_arrow_visible(_human_node, get_weapon_class() != "hunter")
	_last_glow_rarity = weapon_rarity
	_refresh_ascended_synergy()
	_refresh_starforged_weapon_aura()


func switch_class_live(new_class_id: String) -> bool:
	var clean_cls := new_class_id.strip_edges().to_lower()
	if not GameConfig.CLASSES.has(clean_cls) or life_state == LifeState.ELIMINATED:
		return false
	var prev_rarity := weapon_rarity
	var prev_ab_rarity := ability_rarity
	var prev_sf := starforged_weapon
	var prev_shards := shards
	var prev_hp_pot := hp_potions
	var prev_ar_pot := armor_potions
	var prev_kills := kills
	var prev_oc := overcharge

	class_id = clean_cls
	_apply_class_stats()

	weapon_rarity = prev_rarity
	ability_rarity = prev_ab_rarity
	starforged_weapon = prev_sf
	shards = prev_shards
	hp_potions = prev_hp_pot
	armor_potions = prev_ar_pot
	kills = prev_kills
	overcharge = prev_oc
	if GameConfig.match_pace == "explore":
		hp = max_hp
		armor = max_armor

	fire_cd = 0.0
	move_ab_cd = 0.0
	combat_ab_cd = 0.0
	tactical_f_cd = 0.0
	rune_cd = 0.0

	_refit_weapon_model()
	_last_glow_rarity = weapon_rarity
	_refresh_ascended_synergy()
	_refresh_starforged_weapon_aura()
	AudioManager.play_sfx("sandbox_class_swap", -3.0)
	emit_signal("stats_changed", self)
	return true


func sandbox_cycle_weapon_tier() -> Dictionary:
	if weapon_rarity <= 0:
		weapon_rarity = 1
		starforged_weapon = false
	elif weapon_rarity == 1:
		weapon_rarity = 2
		starforged_weapon = false
	elif weapon_rarity == 2:
		weapon_rarity = 3
		starforged_weapon = false
	elif weapon_rarity >= 3 and not starforged_weapon:
		weapon_rarity = 3
		starforged_weapon = true
	else:
		weapon_rarity = 0
		starforged_weapon = false
	_refresh_weapon_rarity_visuals()
	_refresh_starforged_weapon_aura()
	var tier_label := "★ STARFORGED" if starforged_weapon else String(GameConfig.RARITY_TIERS[clampi(weapon_rarity, 0, GameConfig.RARITY_TIERS.size() - 1)].get("name", "Common"))
	emit_signal("stats_changed", self)
	return {"weapon_rarity": weapon_rarity, "starforged": starforged_weapon, "label": tier_label}


func _refresh_starforged_weapon_aura() -> void:
	if _human_node == null or not is_instance_valid(_human_node):
		return
	var wa := _human_node.find_child("WeaponAttachment", true, false) as Node3D
	if wa == null:
		return
	var existing := wa.get_node_or_null("StarforgedWeaponShimmer") as Node3D
	var show_sf: bool = (starforged_weapon and weapon_rarity >= 3)
	if not show_sf:
		if is_instance_valid(existing):
			existing.visible = false
		_starforged_weapon_shimmer = existing
		return
	var weapon_root := wa.get_child(0) as Node3D if (wa.get_child_count() > 0 and wa.get_child(0) is Node3D) else null
	var host_xf: Transform3D = weapon_root.transform if weapon_root != null else Transform3D.IDENTITY
	var host_scale: float = absf(weapon_root.scale.x) if weapon_root != null else 1.0
	if not is_instance_valid(existing):
		existing = Node3D.new()
		existing.name = "StarforgedWeaponShimmer"
		var ring_m := TorusMesh.new()
		ring_m.inner_radius = 0.14
		ring_m.outer_radius = 0.19
		ring_m.rings = 16
		ring_m.ring_segments = 8
		var ring_mat := StandardMaterial3D.new()
		ring_mat.albedo_color = Color(1.0, 0.90, 0.42, 0.82)
		ring_mat.emission_enabled = true
		ring_mat.emission = Color(0.68, 0.94, 1.0)
		ring_mat.emission_energy_multiplier = 2.6
		ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		ring_m.material = ring_mat
		var ring_mi := MeshInstance3D.new()
		ring_mi.mesh = ring_m
		ring_mi.material_override = ring_mat
		ring_mi.rotation_degrees = Vector3(28.0, 0.0, 16.0)
		ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		existing.add_child(ring_mi)

		var star_m := SphereMesh.new()
		star_m.radius = 0.09
		star_m.height = 0.18
		star_m.radial_segments = 10
		star_m.rings = 6
		var star_mat := StandardMaterial3D.new()
		star_mat.albedo_color = Color(1.0, 0.96, 0.72, 0.42)
		star_mat.emission_enabled = true
		star_mat.emission = Color(1.0, 0.88, 0.36)
		star_mat.emission_energy_multiplier = 2.8
		star_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		star_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		star_m.material = star_mat
		var star_mi := MeshInstance3D.new()
		star_mi.mesh = star_m
		star_mi.material_override = star_mat
		star_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		existing.add_child(star_mi)

		var sf_lgt := OmniLight3D.new()
		sf_lgt.name = "StarforgedWeaponLight"
		sf_lgt.light_color = Color(0.76, 0.94, 1.0)
		sf_lgt.light_energy = 1.5
		sf_lgt.omni_range = 3.8
		existing.add_child(sf_lgt)
		wa.add_child(existing)
	existing.position = host_xf.origin
	existing.scale = Vector3.ONE * host_scale
	existing.visible = true
	_starforged_weapon_shimmer = existing


func _refresh_ascended_synergy() -> void:
	var now_asc := (weapon_rarity >= 3 and ability_rarity >= 3)
	if now_asc and not is_mythic_ascended:
		is_mythic_ascended = true
		if _ascended_ring_mesh == null:
			var pm := PlaneMesh.new()
			pm.size = Vector2(2.05, 2.05)
			var ccol: Color = get_class_def().get("color", Color(1.0, 0.84, 0.34))
			var acol := ccol.lerp(Color(1.0, 0.86, 0.38), 0.62)
			if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
				var rshd := load("res://shaders/ghibli_rune_circle.gdshader") as Shader
				var amat := ShaderMaterial.new()
				amat.shader = rshd
				amat.set_shader_parameter("mode", 0)
				amat.set_shader_parameter("rune_color", Color(acol.r, acol.g, acol.b, 0.95))
				amat.set_shader_parameter("wash_color", Color(1.0, 0.90, 0.56, 0.24))
				amat.set_shader_parameter("accent_color", Color(1.0, 0.97, 0.84, 1.0))
				amat.set_shader_parameter("petal_count", 10.0)
				amat.set_shader_parameter("spin_speed", 1.15)
				amat.set_shader_parameter("inner_wash", 0.26)
				amat.set_shader_parameter("emission_boost", 1.60)
				pm.material = amat
			else:
				var amat := StandardMaterial3D.new()
				amat.albedo_color = Color(acol.r, acol.g, acol.b, 0.78)
				amat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				amat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				pm.material = amat
			_ascended_ring_mesh = MeshInstance3D.new()
			_ascended_ring_mesh.name = "MythicAscendedAuraRing"
			_ascended_ring_mesh.mesh = pm
			_ascended_ring_mesh.position = Vector3(0.0, 0.08, 0.0)
			_ascended_ring_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(_ascended_ring_mesh)
		if is_local_player:
			AudioManager.play_sfx("ascended_awaken", -2.0)
			if world_ref != null:
				if world_ref.has_method("spawn_aoe_ring"):
					world_ref.call("spawn_aoe_ring", global_position + Vector3(0.0, 0.20, 0.0), Color(1.0, 0.86, 0.24), 4.2)
				if world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
					world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🌟 MYTHIC ASCENDED AWAKENED! (+5% DMG & +15% CD)", "🌟 พลังตำนานตื่นขึ้น! (MYTHIC ASCENDED +5% DMG & +15% CD)"), Color(1.0, 0.88, 0.28))
	elif not now_asc and is_mythic_ascended:
		is_mythic_ascended = false
	if _ascended_ring_mesh != null and is_instance_valid(_ascended_ring_mesh):
		_ascended_ring_mesh.visible = is_mythic_ascended and life_state == LifeState.HUMAN


func sync_meta_state_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		var perks_arr: Array = []
		for p in active_perks:
			perks_arr.append(p)
		_rpc_sync_meta_state.rpc(perks_arr, active_scroll_id, overcharge, island_blessing_id, island_blessing_timer)
		_sync_r60_buffs_to_clients()


func sync_inventory_now() -> void:
	_refresh_weapon_glow()
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_sync_inventory.rpc(weapon_rarity, ability_rarity, shards, hp_potions, armor_potions, hp, armor, kills, damage_dealt, rune_id, vault_keys, power_charge, assists, rune_cd, get_weapon_class())
		sync_meta_state_to_clients()
	emit_signal("stats_changed", self)


# --- RPCs ---

@rpc("any_peer", "unreliable_ordered")
func _rpc_sync_pose(pos: Vector3, yaw: float, vel: Vector3, moving: bool, grounded: bool = true) -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		if not _is_valid_rpc_sender():
			return
		# Relay from non-host peer to other clients
		var sender := multiplayer.get_remote_sender_id()
		if sender != 0 and sender != 1:
			_rpc_sync_pose.rpc(pos, yaw, vel, moving, grounded)
	elif NetworkManager.is_networked:
		var sender := multiplayer.get_remote_sender_id()
		if sender != 0 and sender != 1:
			return
	if not _is_locally_controlled():
		_net_target_pos = pos
		_net_has_target = true
		_visual_yaw = yaw
		velocity = vel
		_net_moving = moving
		_net_grounded = grounded


func _is_valid_rpc_sender() -> bool:
	if not NetworkManager.is_networked or multiplayer.multiplayer_peer == null:
		return true
	var sid: int = multiplayer.get_remote_sender_id()
	if sid == 0:
		return true # Local direct call (host/test)
	return sid == entity_id


func compute_server_clamped_attack_damage(requested_dmg: float, ptype: String, is_power: bool = false) -> float:
	var cdef: Dictionary = get_weapon_def()
	var base_w: float = float(cdef.get("damage", 240.0))
	var max_legit: float = base_w * _get_rarity_mult(weapon_rarity) * OUTGOING_MULT_CAP_PRE_HS
	if ptype in ["fireball", "blast_arrow", "concussion"]:
		max_legit = maxf(max_legit, 480.0 * _get_rarity_mult(ability_rarity) * 1.45)
	elif ptype == "throw_axe":
		max_legit = maxf(max_legit, 360.0 * _get_rarity_mult(ability_rarity) * 1.45)
	elif ptype == "melee_cleave":
		max_legit = maxf(max_legit, base_w * _get_rarity_mult(weapon_rarity) * 1.65)
	if is_power:
		max_legit *= 1.25
	if overcharge_buff_timer > 0.0:
		max_legit *= 1.35
	if starforged_weapon:
		max_legit *= STARFORGED_DMG_MULT
	return clampf(requested_dmg, 0.0, max_legit)


@rpc("any_peer", "reliable")
func _rpc_request_projectile(origin: Vector3, vel: Vector3, grav: float, dmg: float, splash: float, kb: float, ptype: String, is_power: bool = false) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		var safe_power: bool = false
		if is_power and power_charge >= get_power_charge_max():
			safe_power = true
			power_charge = 0
			_apply_class_mastery_power_shot_authority()
			sync_inventory_now()
		var is_combat_ab_proj: bool = ptype in ["throw_axe", "fireball", "concussion", "blast_arrow"]
		if not is_combat_ab_proj and class_id == "assassin" and ambush_primed:
			ambush_primed = false
			grant_empowered_strike("starlight", "phantom_ambush", EMPOWERED_STRIKE_DURATION)
			_last_ambush_strike_msec = Time.get_ticks_msec()
			_out_of_combat_timer = 0.0
		var anchor: Vector3 = global_position + Vector3(0.0, 1.3, 0.0)
		var safe_origin: Vector3 = origin
		if safe_origin.distance_to(anchor) > 6.0:
			safe_origin = anchor + (safe_origin - anchor).normalized() * 6.0
		var safe_dmg: float = compute_server_clamped_attack_damage(dmg, ptype, safe_power)
		_spawn_projectile_authority(safe_origin, vel, grav, safe_dmg, clampf(splash, 0.0, 9.0), clampf(kb, 0.0, 22.0), ptype, safe_power)
		if ptype in ["throw_axe", "fireball", "concussion", "blast_arrow"] and world_ref != null and world_ref.has_method("advance_royal_contract"):
			world_ref.call("advance_royal_contract", entity_id, "use_abilities", 1.0)


@rpc("authority", "call_local", "reliable")
func _rpc_sync_meta_state(perks: Array, scroll_id: String, oc_pct: float, bless_id: String, bless_t: float) -> void:
	active_perks.clear()
	for p in perks:
		active_perks.append(String(p))
	active_scroll_id = scroll_id
	overcharge = clampf(oc_pct, 0.0, OVERCHARGE_MAX)
	island_blessing_id = bless_id
	island_blessing_timer = maxf(0.0, bless_t)
	if island_blessing_id == "oasis_sunburst" and island_blessing_timer > 0.0:
		clockwork_scout_timer = maxf(clockwork_scout_timer, 0.2)
	elif island_blessing_timer <= 0.0:
		island_blessing_id = ""
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_notify_remount_cd(cd: float) -> void:
	remount_combat_cd = maxf(remount_combat_cd, cd)
	mount_channel_left = 0.0
	shrine_channel_left = 0.0
	shrine_channel_label = ""
	emit_signal("stats_changed", self)


@rpc("any_peer", "reliable")
func _rpc_request_mount(mounted: bool) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_set_mount_authority(mounted)


@rpc("any_peer", "reliable")
func _rpc_request_potion(is_hp: bool) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_use_potion_authority(is_hp)


@rpc("any_peer", "reliable")
func _rpc_notify_leap_slam(pos: Vector3) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_execute_leap_slam_authority(pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_resurrect_teleport(spawn_pos: Vector3, preserve_combat_state: bool = false) -> void:
	global_position = spawn_pos
	_net_target_pos = spawn_pos
	_net_has_target = true
	if preserve_combat_state:
		return
	velocity = Vector3.ZERO
	_soar_timer = 0.0
	_apply_glider_state_local(false)
	_apply_zipline_state_local(false, -1, true)
	_glider_updraft_grace = 0.0
	_leap_slam_pending = false
	_scroll_burn_timer = 0.0
	frost_slow_timer = 0.0
	frost_barrel_slow_timer = 0.0
	custom_slow_timer = 0.0
	custom_slow_mult = 1.0
	fire_cd = 0.0
	move_ab_cd = 0.0
	combat_ab_cd = 0.0
	rune_cd = 0.0
	tactical_f_cd = 0.0
	tactical_slide_cd = 0.0
	tactical_slide_timer = 0.0
	is_sliding_downhill = false
	forge_ember_rush_timer = 0.0
	forge_ember_rush_pyro_ready = false
	empowered_strike_timer = 0.0
	empowered_strike_element = ""
	empowered_strike_source = ""
	empowered_counter_timer = 0.0
	mount_vault_empowered_timer = 0.0
	power_charge = 0
	_clear_campfire_feast_bonus()
	duo_resonance_timer = 0.0
	duo_resonance_cd = 0.0
	duo_resonance_pair_type = ""
	duo_resonance_pair_label = ""
	festival_vigor_timer = 0.0
	kill_streak = 0
	if _streak_armor_bonus_applied:
		_streak_armor_bonus_applied = false
		max_armor = maxf(100.0, max_armor - STREAK_ARMOR_BONUS)
		armor = minf(armor, max_armor)
	if is_instance_valid(_streak_aura_node):
		_streak_aura_node.visible = false
	sky_ambush_timer = 0.0
	sky_ring_combo = 0
	sky_ring_combo_timer = 0.0
	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = 0.0
	empowered_counter_timer = 0.0
	empowered_strike_timer = 0.0
	empowered_strike_element = ""
	empowered_strike_source = ""
	_perfect_dodge_cd = 0.0
	_perfect_dodge_speed_timer = 0.0
	knockback_immune_timer = 0.0
	_bloodforge_kb_icd = 0.0
	is_crouching = false
	mount_absorb_pool = 0.0
	mount_absorb_timer = 0.0
	_star_scroll_elim_rewarded = false
	_windseeker_shot_timer = 0.0
	_shadow_exec_shot_timer = 0.0
	recent_damage_log.clear()
	_refresh_primed_element_visual()
	_was_gliding_prev = false
	_coyote_timer = 0.0
	_jump_buffer_timer = 0.0
	_air_max_fall_speed = 0.0
	_was_on_floor_prev = false
	feather_dazzle_timer = 0.0
	_combat_aim_timer = 0.0
	chicken_dash_cd = 0.0
	_chicken_dash_timer = 0.0
	chicken_peck_cd = 0.0
	chicken_egg_cd = 0.0
	_chicken_revive_bonuses_used = 0
	mount_spur_cd = 0.0
	mount_spur_timer = 0.0
	mount_vault_cd = 0.0
	_mount_spur_vfx_cd = 0.0
	is_mount_on_road = false
	_mount_road_chime_cd = 0.0
	_mount_road_dust_cd = 0.0
	mount_hoof_kick_cd = 0.0
	mount_vault_empowered_timer = 0.0
	_ultimate_pose_timer = 0.0
	_ultimate_pose_class = ""
	is_ads = false
	tactical_f_cd = 0.0
	shield_bash_timer = 0.0
	scout_flare_timer = 0.0
	smoke_veil_timer = 0.0
	if has_method("reset_camera_to_self"):
		call("reset_camera_to_self")


static func _get_shared_hit_flash_mat() -> StandardMaterial3D:
	if _shared_hit_flash_mat == null:
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(1.0, 0.94, 0.78, 0.42)
		m.emission_enabled = true
		m.emission = Color(1.0, 0.96, 0.84)
		m.emission_energy_multiplier = 1.65
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.no_depth_test = false
		_shared_hit_flash_mat = m
	return _shared_hit_flash_mat


func trigger_victim_hit_flash(duration: float = 0.065) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var root_vis: Node3D = _chicken_node if life_state == LifeState.CHICKEN else _human_node
	if not is_instance_valid(root_vis):
		return
	var fmat := _get_shared_hit_flash_mat()
	_clear_victim_hit_flash()
	var stack: Array[Node] = [root_vis]
	while not stack.is_empty():
		var cur: Node = stack.pop_back()
		if cur is MeshInstance3D:
			var mi := cur as MeshInstance3D
			if mi.visible and mi.mesh != null and (mi.material_overlay == null or mi.material_overlay == fmat):
				mi.material_overlay = fmat
				_hit_flash_meshes.append(mi)
		for ch in cur.get_children():
			stack.append(ch)
	_hit_flash_timer = maxf(_hit_flash_timer, duration)


func _clear_victim_hit_flash() -> void:
	var fmat := _shared_hit_flash_mat
	for mi in _hit_flash_meshes:
		if is_instance_valid(mi) and (fmat == null or mi.material_overlay == fmat):
			mi.material_overlay = null
	_hit_flash_meshes.clear()
	_hit_flash_timer = 0.0


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_life_state(new_state: int, new_hp: float, new_armor: float, new_chp: float, new_ctimer: float, new_clucks: int) -> void:
	var prev_state := life_state
	var prev_hp := hp
	var prev_armor := armor
	var prev_chp := chicken_hp
	life_state = new_state
	hp = new_hp
	armor = new_armor
	chicken_hp = new_chp
	chicken_timer = new_ctimer
	cluck_count = new_clucks
	if prev_state != life_state:
		_clear_victim_hit_flash()
		if life_state != LifeState.MOUNTED:
			mount_spur_timer = 0.0
			_mount_spur_vfx_cd = 0.0
			is_mount_on_road = false
			_mount_road_dust_cd = 0.0
		if life_state == LifeState.CHICKEN:
			chicken_iframe_timer = 0.45
			chicken_dash_cd = 0.0
			_chicken_dash_timer = 0.0
			chicken_peck_cd = 0.0
			chicken_egg_cd = 0.0
			_chicken_revive_bonuses_used = 0
			_last_chicken_tick_sec = 4
			is_chicken_clutch = (chicken_timer > 0.0 and chicken_timer <= CHICKEN_CLUTCH_THRESHOLD)
			is_ads = false
			mount_vault_empowered_timer = 0.0
			cancel_active_channels()
		else:
			is_chicken_clutch = false
			chicken_iframe_timer = 0.0
			_chicken_dash_timer = 0.0
			if life_state == LifeState.ELIMINATED:
				is_ads = false
				mount_vault_empowered_timer = 0.0
				custom_slow_timer = 0.0
				custom_slow_mult = 1.0
				_clear_campfire_feast_bonus()
				festival_vigor_timer = 0.0
				kill_streak = 0
				if _streak_armor_bonus_applied:
					_streak_armor_bonus_applied = false
					max_armor = maxf(100.0, max_armor - STREAK_ARMOR_BONUS)
					armor = minf(armor, max_armor)
				if is_instance_valid(_streak_aura_node):
					_streak_aura_node.visible = false
				sky_ambush_timer = 0.0
				sky_ring_combo = 0
				sky_ring_combo_timer = 0.0
				_was_gliding_prev = false
				cancel_active_channels()
		_refresh_state_visuals()
	elif (new_hp < prev_hp - 0.5) or (new_armor < prev_armor - 0.5) or (new_chp < prev_chp - 0.5):
		trigger_victim_hit_flash(0.065)
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_inventory(w_rar: int, ab_rar: int, sh: int, h_pot: int, a_pot: int, cur_hp: float, cur_arm: float, cur_kills: int, cur_dmg: float, cur_rune: String = "", cur_vault_keys: int = -1, cur_pwr: int = -1, cur_assists: int = -1, cur_rune_cd: float = -1.0, cur_wc: String = "") -> void:
	if not cur_wc.is_empty():
		set_weapon_class(cur_wc)
	weapon_rarity = w_rar
	ability_rarity = ab_rar
	shards = sh
	hp_potions = h_pot
	armor_potions = a_pot
	hp = cur_hp
	armor = cur_arm
	kills = cur_kills
	damage_dealt = cur_dmg
	if not cur_rune.is_empty():
		rune_id = cur_rune
	if cur_vault_keys >= 0:
		vault_keys = cur_vault_keys
	if cur_pwr >= 0:
		power_charge = clampi(cur_pwr, 0, get_power_charge_max())
	if cur_assists >= 0:
		assists = cur_assists
	if cur_rune_cd >= 0.0:
		rune_cd = cur_rune_cd
	_refresh_weapon_glow()
	emit_signal("stats_changed", self)


@rpc("authority", "call_local", "unreliable")
func _rpc_play_cluck(pos: Vector3, cluck_id: int = 0) -> void:
	# Local player plays chicken_cluck continuously via AudioManager.set_chicken_loop(true) while in chicken form.
	if is_local_player:
		return
	var sfx := "chicken_buk" if AudioManager.get_stream("chicken_buk") != null else ("chicken_cluck" if cluck_id == 0 else "chicken_cluck")
	AudioManager.play_sfx_3d(sfx, pos, _cluck_volume_db() + (2.5 if sfx == "chicken_buk" else 0.0), 0.12)


# R143b: your own chicken sits ~4.8 m from the camera and was easy to miss under music/ambience; lift it a little.
func _cluck_volume_db() -> float:
	return 1.0 if is_local_player else -2.0


@rpc("any_peer", "reliable")
func _rpc_request_emote(emote_id: String = "cheer") -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_play_emote_authority(emote_id)


@rpc("authority", "call_local", "reliable")
func _rpc_play_emote(is_chicken: bool, emote_id: String = "cheer") -> void:
	_execute_emote_local(is_chicken, emote_id)


@rpc("any_peer", "reliable")
func _rpc_request_rune() -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_execute_rune_authority()


@rpc("authority", "call_local", "reliable")
func _rpc_rune_fx(used_rune: String, ward_t: float) -> void:
	_play_rune_fx_local(used_rune, ward_t)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_chicken_bruises(bruise_lvl: int, bruise_seed_val: int, extra_hits_val: int) -> void:
	_chicken_bruise_seed = bruise_seed_val
	_chicken_extra_hits = extra_hits_val
	_refresh_chicken_bruise_visuals(bruise_lvl, bruise_seed_val, extra_hits_val)


@rpc("any_peer", "reliable")
func _rpc_request_campfire(deploy_pos: Vector3) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_deploy_campfire_authority(deploy_pos)


@rpc("any_peer", "reliable")
func _rpc_request_melee_cleave(origin: Vector3, fwd_dir: Vector3, cleave_dmg: float, is_power: bool = false) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		var safe_power: bool = false
		if is_power and power_charge >= get_power_charge_max():
			safe_power = true
			power_charge = 0
			_apply_class_mastery_power_shot_authority()
			sync_inventory_now()
		if class_id == "assassin" and ambush_primed:
			ambush_primed = false
			grant_empowered_strike("starlight", "phantom_ambush", EMPOWERED_STRIKE_DURATION)
			_last_ambush_strike_msec = Time.get_ticks_msec()
			_out_of_combat_timer = 0.0
		var anchor: Vector3 = global_position + Vector3(0.0, 1.3, 0.0)
		var safe_origin: Vector3 = origin
		if safe_origin.distance_to(anchor) > 6.0:
			safe_origin = anchor + (safe_origin - anchor).normalized() * 6.0
		var safe_cleave: float = compute_server_clamped_attack_damage(cleave_dmg, "melee_cleave", safe_power)
		_execute_melee_cleave_authority(safe_origin, fwd_dir, safe_cleave, safe_power)


@rpc("authority", "call_remote", "unreliable")
func _rpc_melee_cleave_fx(origin: Vector3, fwd_dir: Vector3) -> void:
	if not _is_locally_controlled():
		_play_melee_cleave_fx(origin, fwd_dir)


@rpc("any_peer", "reliable")
func _rpc_notify_chicken_dash(pos: Vector3, fwd_dir: Vector3) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		_play_chicken_flutter_dash_fx(pos, fwd_dir)
		_rpc_chicken_dash_fx.rpc(pos, fwd_dir)


@rpc("authority", "call_remote", "unreliable")
func _rpc_chicken_dash_fx(pos: Vector3, fwd_dir: Vector3) -> void:
	if not _is_locally_controlled():
		_play_chicken_flutter_dash_fx(pos, fwd_dir)


@rpc("any_peer", "reliable")
func _rpc_request_glider_state(active: bool) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		var allow := active and (life_state == LifeState.HUMAN) and (_soar_timer <= 0.0)
		_rpc_sync_glider_state.rpc(allow)


@rpc("authority", "call_local", "reliable")
func _rpc_sync_glider_state(active: bool) -> void:
	_apply_glider_state_local(active)


@rpc("authority", "call_remote", "reliable")
func _rpc_glider_updraft_launch(up_vel: float) -> void:
	if _is_locally_controlled() and life_state == LifeState.HUMAN:
		if is_on_floor():
			global_position.y += 0.30 if up_vel >= 28.0 else 0.25
		velocity.y = up_vel
		_glider_updraft_grace = 0.85 if up_vel >= 28.0 else 0.30
		_glider_deploy_cd = 0.25
		_apply_glider_state_local(true)


@rpc("authority", "call_remote", "reliable")
func _rpc_sun_sail_launch(up_vel: float, horiz_boost: Vector3) -> void:
	if _is_locally_controlled() and life_state == LifeState.HUMAN:
		if is_on_floor():
			global_position.y += 0.25
		velocity = Vector3(horiz_boost.x, up_vel, horiz_boost.z)
		if Vector2(horiz_boost.x, horiz_boost.z).length_squared() > 0.01:
			_visual_yaw = atan2(horiz_boost.x, horiz_boost.z)
		_glider_updraft_grace = 0.45
		_glider_deploy_cd = 0.25
		_apply_glider_state_local(true)


@rpc("authority", "call_remote", "reliable")
func _rpc_apply_frost_barrel_slow(duration: float) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	frost_barrel_slow_timer = maxf(frost_barrel_slow_timer, clampf(duration, 0.0, 6.0))
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_apply_slow(speed_mult: float, duration: float) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	var clamped_mult := clampf(speed_mult, 0.45, 0.95)
	var clamped_dur := clampf(duration, 0.0, 8.0)
	if custom_slow_timer <= 0.0:
		custom_slow_mult = clamped_mult
	else:
		custom_slow_mult = minf(custom_slow_mult, clamped_mult)
	custom_slow_timer = maxf(custom_slow_timer, clamped_dur)
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_r60_buffs(is_starforged: bool, has_frost_wyrm: bool, feast_time: float, sc_asc: int = -1, ro_stacks: int = -1) -> void:
	var prev_sf: bool = starforged_weapon
	var prev_sc_asc: int = scroll_ascension_level
	var prev_ro_stacks: int = rune_overclock_stacks
	starforged_weapon = is_starforged
	if has_frost_wyrm and not frost_wyrm_blessing:
		frost_wyrm_blessing = true
		max_armor += FROST_WYRM_MAX_ARMOR_BONUS
	elif not has_frost_wyrm and frost_wyrm_blessing:
		frost_wyrm_blessing = false
		max_armor = maxf(100.0, max_armor - FROST_WYRM_MAX_ARMOR_BONUS)
		armor = minf(armor, max_armor)
	if feast_time > 0.0:
		camp_feast_timer = feast_time
		if _camp_feast_armor_bonus <= 0.0:
			_camp_feast_armor_bonus = CAMP_FEAST_ARMOR_BONUS
			max_armor += _camp_feast_armor_bonus
	else:
		camp_feast_timer = 0.0
		if _camp_feast_armor_bonus > 0.0:
			max_armor = maxf(100.0, max_armor - _camp_feast_armor_bonus)
			_camp_feast_armor_bonus = 0.0
			armor = minf(armor, max_armor)
	if sc_asc >= 0:
		scroll_ascension_level = clampi(sc_asc, 0, 3)
		if scroll_ascension_level > prev_sc_asc and is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			var sc_msg: String = ("✨ Scroll Ascended Lv.%d ★! (+%d%% Scroll & Harmony)" % [scroll_ascension_level, scroll_ascension_level * 10]) if GameConfig.ui_language == "en" else ("✨ ยกระดับคัมภีร์ Lv.%d ★! (+%d%% พลังคัมภีร์ & Harmony)" % [scroll_ascension_level, scroll_ascension_level * 10])
			world_ref.hud.call("push_combat_popup", sc_msg, Color(1.0, 0.90, 0.36))
	if ro_stacks >= 0:
		rune_overclock_stacks = maxi(0, ro_stacks)
		if rune_overclock_stacks > prev_ro_stacks:
			rune_cd = 0.0
			if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
				var rname: String = String(GameConfig.RUNES.get(rune_id, {}).get("name" if GameConfig.ui_language == "en" else "thai", rune_id))
				var ro_pct: int = int(round((get_rune_overclock_mult() - 1.0) * 100.0))
				var ro_msg: String = ("💠 Rune Overclock x%d (+%d%% Power)! New Rune: %s (Ready!)" % [rune_overclock_stacks, ro_pct, rname]) if GameConfig.ui_language == "en" else ("💠 โอเวอร์คล็อกรูน x%d (+%d%% พลังรูน)! ได้รูน %s (CD พร้อมใช้!)" % [rune_overclock_stacks, ro_pct, rname])
				world_ref.hud.call("push_combat_popup", ro_msg, Color(0.62, 0.86, 1.0))
	if prev_sf != starforged_weapon:
		_refresh_weapon_glow()
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_r61_buffs(has_sun_sphinx: bool) -> void:
	if has_sun_sphinx and not sun_sphinx_blessing:
		sun_sphinx_blessing = true
		max_hp += SUN_SPHINX_MAX_HP_BONUS
		hp = minf(max_hp, hp + SUN_SPHINX_MAX_HP_BONUS)
	elif not has_sun_sphinx and sun_sphinx_blessing:
		sun_sphinx_blessing = false
		max_hp = maxf(500.0, max_hp - SUN_SPHINX_MAX_HP_BONUS)
		hp = minf(hp, max_hp)
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_r62_duo_resonance(timer: float, cd: float, pair_type: String, pair_label: String) -> void:
	var newly_started: bool = (duo_resonance_timer <= 0.0 and timer > 0.0)
	duo_resonance_timer = maxf(0.0, timer)
	duo_resonance_cd = maxf(0.0, cd)
	duo_resonance_pair_type = pair_type if duo_resonance_timer > 0.0 else ""
	duo_resonance_pair_label = pair_label if duo_resonance_timer > 0.0 else ""
	if newly_started and duo_resonance_pair_type == "tempo":
		combat_ab_cd = maxf(0.0, combat_ab_cd - 2.0)
		move_ab_cd = maxf(0.0, move_ab_cd - 2.0)
		tactical_f_cd = maxf(0.0, tactical_f_cd - 2.0)
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_r63_festival(vigor_timer: float, streak_count: int, streak_bonus_applied: bool) -> void:
	festival_vigor_timer = maxf(0.0, vigor_timer)
	kill_streak = maxi(0, streak_count)
	if streak_bonus_applied and not _streak_armor_bonus_applied:
		_streak_armor_bonus_applied = true
		max_armor += STREAK_ARMOR_BONUS
		armor = minf(max_armor, armor + STREAK_ARMOR_BONUS)
	elif not streak_bonus_applied and _streak_armor_bonus_applied:
		_streak_armor_bonus_applied = false
		max_armor = maxf(100.0, max_armor - STREAK_ARMOR_BONUS)
		armor = minf(armor, max_armor)
	_refresh_champion_streak_aura()
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_r64_sky(ambush_t: float, ring_combo: int, ring_combo_t: float) -> void:
	sky_ambush_timer = maxf(0.0, ambush_t)
	sky_ring_combo = maxi(0, ring_combo)
	sky_ring_combo_timer = maxf(0.0, ring_combo_t)
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "unreliable")
func _rpc_play_sky_ambush_fx(hit_pos: Vector3) -> void:
	_play_sky_ambush_fx_local(hit_pos)


@rpc("authority", "call_remote", "unreliable")
func _rpc_armor_shatter_fx(attacker_id: int) -> void:
	_play_armor_shatter_fx_local(attacker_id, true)


@rpc("authority", "call_remote", "unreliable")
func _rpc_chicken_knockdown_fx(attacker_id: int) -> void:
	_play_chicken_knockdown_fx_local(attacker_id)


@rpc("authority", "call_remote", "reliable")
func _rpc_target_health_preview(dmg_amount: float, broke_armor_now: bool, new_hp: float, new_armor: float, new_chp: float, new_state: int) -> void:
	hp = new_hp
	armor = new_armor
	chicken_hp = new_chp
	life_state = new_state
	var lp: Combatant = _get_local_player_combatant()
	if is_instance_valid(lp) and world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("show_target_health_preview"):
		world_ref.hud.call("show_target_health_preview", self, dmg_amount, broke_armor_now)


@rpc("authority", "call_remote", "reliable")
func _rpc_sky_ring_glider_boost(fwd_vel: Vector3) -> void:
	if _is_locally_controlled() and life_state == LifeState.HUMAN:
		if is_on_floor():
			global_position.y += 0.25
		velocity = fwd_vel
		if Vector2(fwd_vel.x, fwd_vel.z).length_squared() > 0.01:
			_visual_yaw = atan2(fwd_vel.x, fwd_vel.z)
		_glider_updraft_grace = maxf(_glider_updraft_grace, 0.45)
		_glider_deploy_cd = 0.20
		_apply_glider_state_local(true)


@rpc("any_peer", "call_local", "reliable")
func _rpc_request_tactical_special() -> void:
	if ((not NetworkManager.is_networked) or multiplayer.is_server()) and _is_valid_rpc_sender():
		_execute_tactical_special_authority()


@rpc("authority", "call_local", "reliable")
func _rpc_tactical_special_fx(cls_id: String, origin: Vector3) -> void:
	_play_tactical_special_fx_local(cls_id, origin)


@rpc("any_peer", "reliable")
func _rpc_request_chicken_peck() -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		if life_state != LifeState.CHICKEN or chicken_peck_cd > 0.0:
			return
		chicken_peck_cd = CHICKEN_PECK_COOLDOWN
		var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		if fwd.length_squared() < 0.001:
			fwd = Vector3(0.0, 0.0, 1.0)
		_execute_chicken_peck_authority(fwd.normalized())


@rpc("authority", "call_remote", "unreliable")
func _rpc_chicken_peck_fx(origin: Vector3, fwd: Vector3) -> void:
	if not _is_locally_controlled():
		_play_chicken_peck_fx_local(origin, fwd)


@rpc("any_peer", "reliable")
func _rpc_request_chicken_egg() -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		if life_state != LifeState.CHICKEN or chicken_egg_cd > 0.0:
			return
		chicken_egg_cd = CHICKEN_EGG_COOLDOWN
		_execute_chicken_egg_authority()


@rpc("authority", "call_remote", "reliable")
func _rpc_spawn_chicken_egg_fx(pos: Vector3) -> void:
	AudioManager.play_sfx_3d("chicken_egg_lay", pos + Vector3(0.0, 0.35, 0.0), -1.0)
	if world_ref != null and world_ref.has_method("spawn_chicken_egg_bomb_visual_only"):
		world_ref.call("spawn_chicken_egg_bomb_visual_only", self, pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_detonate_chicken_egg_fx(pos: Vector3) -> void:
	if world_ref != null and world_ref.has_method("_play_chicken_egg_detonate_fx_local"):
		world_ref.call("_play_chicken_egg_detonate_fx_local", pos)


@rpc("authority", "call_remote", "reliable")
func _rpc_apply_feather_dazzle(duration: float) -> void:
	if life_state == LifeState.ELIMINATED or duration <= 0.0:
		return
	feather_dazzle_timer = maxf(feather_dazzle_timer, clampf(duration, 0.0, 4.0))
	emit_signal("stats_changed", self)


@rpc("any_peer", "reliable")
func _rpc_request_mount_spur() -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		if life_state != LifeState.MOUNTED or mount_spur_cd > 0.0:
			return
		mount_spur_timer = MOUNT_SPUR_DURATION
		mount_spur_cd = MOUNT_SPUR_COOLDOWN
		mount_absorb_pool = MOUNT_COMBAT_ABSORB_MAX
		mount_absorb_timer = maxf(mount_absorb_timer, MOUNT_SPUR_DURATION)
		_mount_spur_vfx_cd = 0.14
		_play_mount_spur_fx_local()
		_rpc_mount_spur_fx.rpc()
		emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "unreliable")
func _rpc_mount_spur_fx() -> void:
	if not _is_locally_controlled():
		mount_spur_timer = MOUNT_SPUR_DURATION
		_play_mount_spur_fx_local()


@rpc("any_peer", "reliable")
func _rpc_request_mount_vault() -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		if life_state != LifeState.MOUNTED or mount_vault_cd > 0.0:
			return
		var origin: Vector3 = global_position
		var fwd := Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		if fwd.length_squared() < 0.001:
			fwd = Vector3(0.0, 0.0, 1.0)
		fwd = fwd.normalized()
		mount_vault_cd = MOUNT_VAULT_COOLDOWN
		mount_spur_timer = 0.0
		_mount_spur_vfx_cd = 0.0
		is_mount_on_road = false
		_mount_road_dust_cd = 0.0
		mount_vault_empowered_timer = MOUNT_VAULT_EMPOWER_DURATION
		remount_combat_cd = maxf(remount_combat_cd, 0.8)
		_set_mount_authority(false)
		_play_mount_vault_fx_local(origin, fwd)
		AudioManager.play_sfx_3d("mount_vault_empowered", origin, -3.0)
		_rpc_mount_vault_fx.rpc(origin, fwd)
		emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "unreliable")
func _rpc_mount_vault_fx(pos: Vector3, fwd: Vector3) -> void:
	if not _is_locally_controlled():
		_play_mount_vault_fx_local(pos, fwd)
		AudioManager.play_sfx_3d("mount_vault_empowered", pos, -3.0)


@rpc("any_peer", "reliable")
func _rpc_request_mount_hoof_kick(fwd: Vector3 = Vector3.ZERO) -> void:
	if multiplayer.is_server() and _is_valid_rpc_sender():
		if life_state != LifeState.MOUNTED or mount_hoof_kick_cd > 0.0:
			return
		mount_hoof_kick_cd = MOUNT_HOOF_KICK_COOLDOWN
		mount_absorb_pool = MOUNT_COMBAT_ABSORB_MAX
		mount_absorb_timer = maxf(mount_absorb_timer, MOUNT_HOOF_KICK_ABSORB_WINDOW)
		var kick_fwd := Vector3(fwd.x, 0.0, fwd.z)
		if kick_fwd.length_squared() < 0.001:
			kick_fwd = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		if kick_fwd.length_squared() < 0.001:
			kick_fwd = Vector3(0.0, 0.0, -1.0)
		kick_fwd = kick_fwd.normalized()
		_visual_yaw = atan2(kick_fwd.x, kick_fwd.z)
		_execute_mount_hoof_kick_authority(global_position, kick_fwd)


@rpc("authority", "call_remote", "unreliable")
func _rpc_mount_hoof_kick_fx(pos: Vector3, fwd: Vector3) -> void:
	if not _is_locally_controlled():
		_play_mount_hoof_kick_fx_local(pos, fwd)


@rpc("authority", "call_remote", "reliable")
func _rpc_sync_mount_hoof_kicks(landed_count: int) -> void:
	mount_hoof_kicks_landed = maxi(mount_hoof_kicks_landed, landed_count)
	emit_signal("stats_changed", self)


@rpc("any_peer", "reliable")
func _rpc_request_zipline(route_idx: int, forward: bool) -> void:
	if not multiplayer.is_server() or not _is_valid_rpc_sender():
		return
	if route_idx < 0:
		if is_ziplining:
			_apply_zipline_state_local(false, -1, true)
			_rpc_zipline_state.rpc(false, -1, true)
		return
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN:
		return
	if is_ziplining or zipline_cd > 0.0:
		return
	var route := _get_zipline_route(route_idx)
	if route.is_empty():
		return
	if life_state == LifeState.MOUNTED:
		_set_mount_authority(false)
	if is_gliding:
		_stow_glider_authority()
	_apply_zipline_state_local(true, route_idx, forward)
	_rpc_zipline_state.rpc(true, route_idx, forward)


@rpc("authority", "call_remote", "reliable")
func _rpc_zipline_state(active: bool, route_idx: int, forward: bool) -> void:
	if not _is_locally_controlled():
		_apply_zipline_state_local(active, route_idx, forward)


# --- ROUND 59: INTERACTIVE GHIBLI FISHING PIERS ---

func _get_fishing_spot_dict(spot_idx: int) -> Dictionary:
	if world_ref == null or not ("world_builder" in world_ref) or world_ref.world_builder == null:
		return {}
	var wb: Object = world_ref.world_builder
	if not ("fishing_spots" in wb):
		return {}
	var spots_v: Variant = wb.get("fishing_spots")
	if not (spots_v is Array):
		return {}
	var spots: Array = spots_v as Array
	if spot_idx < 0 or spot_idx >= spots.size():
		return {}
	return spots[spot_idx] as Dictionary


func try_start_fishing(spot_idx: int) -> bool:
	# Round 79: Rule of 3 — Cozy fishing piers active only in Cozy Tour ("explore")!
	if GameConfig.match_pace != "explore":
		return false
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN:
		return false
	if is_ziplining or is_gliding:
		return false
	if is_fishing:
		cancel_fishing(false)
		return false
	var spot: Dictionary = _get_fishing_spot_dict(spot_idx)
	if spot.is_empty():
		return false
	var charges: int = int(spot.get("charges", 0))
	if charges <= 0 and GameConfig.match_pace != "explore":
		if is_local_player and world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
			var rem: int = int(ceil(float(spot.get("respawn_timer", 0.0))))
			world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("⏳ Fish are returning to this dock (%ds)", "⏳ ฝูงปลากำลังว่ายกลับมาที่ท่า (%d วิ)") % rem, Color(0.76, 0.90, 0.96))
		return false
	var spot_pos: Vector3 = spot.get("pos", global_position) as Vector3
	var dist_xz: float = Vector2(global_position.x - spot_pos.x, global_position.z - spot_pos.z).length()
	if dist_xz > FISHING_INTERACT_RADIUS + 1.4:
		return false

	cancel_active_channels()
	if life_state == LifeState.MOUNTED:
		if NetworkManager.is_networked and not multiplayer.is_server():
			_rpc_request_mount.rpc_id(1, false)
			life_state = LifeState.HUMAN
			_refresh_state_visuals()
		else:
			_set_mount_authority(false)

	var water_pos: Vector3 = spot.get("water_pos", spot_pos + Vector3(0.0, 0.0, 4.0)) as Vector3
	var to_water: Vector3 = water_pos - global_position
	to_water.y = 0.0
	if to_water.length_squared() > 0.01:
		_visual_yaw = atan2(to_water.x, to_water.z)

	is_fishing = true
	fishing_spot_idx = spot_idx
	fishing_elapsed = 0.0
	_fishing_start_pos = global_position
	_attach_fishing_rod_visual(water_pos)
	AudioManager.play_sfx_3d("fishing_cast_splash", water_pos, -1.0)
	if is_local_player:
		AudioManager.play_sfx("fishing_cast_splash", -3.0)
	if world_ref != null and world_ref.has_method("spawn_aoe_ring"):
		world_ref.call("spawn_aoe_ring", water_pos + Vector3(0.0, 0.08, 0.0), Color(0.36, 0.96, 1.0), 1.8)
	if NetworkManager.is_networked and not multiplayer.is_server():
		if world_ref != null and world_ref.has_method("request_fishing_rpc"):
			world_ref.call("request_fishing_rpc", spot_idx, false)
	emit_signal("stats_changed", self)
	return true


func cancel_fishing(silent: bool = false) -> void:
	var was_fishing: bool = is_fishing
	is_fishing = false
	fishing_spot_idx = -1
	fishing_elapsed = 0.0
	_detach_fishing_rod_visual()
	if was_fishing:
		if not silent and NetworkManager.is_networked and not multiplayer.is_server():
			if world_ref != null and world_ref.has_method("request_fishing_rpc"):
				world_ref.call("request_fishing_rpc", -1, true)
		emit_signal("stats_changed", self)


func _attach_fishing_rod_visual(water_pos: Vector3) -> void:
	_detach_fishing_rod_visual()
	if _human_node == null or not is_instance_valid(_human_node):
		return
	var wa := _human_node.find_child("WeaponAttachment", true, false) as Node3D
	if is_instance_valid(wa):
		wa.visible = false

	var rod_holder := Node3D.new()
	rod_holder.name = "FishingRodVisual"
	var sk := _find_skeleton(_human_node)
	var attached_bone: bool = false
	if sk != null:
		var bone_nm: String = ""
		for cand in ["WeaponHold.R", "hand_r", "MiddleHand.R", "Hand.R", "handslot.r"]:
			if sk.find_bone(cand) >= 0:
				bone_nm = cand
				break
		if not bone_nm.is_empty():
			var ba := BoneAttachment3D.new()
			ba.name = "FishingRodAttachment"
			ba.bone_name = bone_nm
			sk.add_child(ba)
			var arm_parent := sk.get_parent() as Node3D
			var comp_s: float = 1.0
			if arm_parent != null and absf(arm_parent.scale.x) > 0.001:
				comp_s = 1.0 / absf(arm_parent.scale.x)
			rod_holder.scale = Vector3.ONE * comp_s
			rod_holder.rotation_degrees = Vector3(-6.0, 0.0, 0.0)
			ba.add_child(rod_holder)
			_fishing_rod_node = ba
			attached_bone = true

	if not attached_bone:
		rod_holder.position = Vector3(0.28, 1.06, 0.24)
		rod_holder.rotation_degrees = Vector3(-6.0, 0.0, 0.0)
		_human_node.add_child(rod_holder)
		_fishing_rod_node = rod_holder

	var bamboo_mat := StandardMaterial3D.new()
	bamboo_mat.albedo_color = Color(0.84, 0.66, 0.32)
	bamboo_mat.roughness = 0.56
	var bobber_mat := StandardMaterial3D.new()
	bobber_mat.albedo_color = Color(0.96, 0.28, 0.24)
	bobber_mat.emission_enabled = true
	bobber_mat.emission = Color(1.0, 0.42, 0.28)
	bobber_mat.emission_energy_multiplier = 0.85
	bobber_mat.roughness = 0.30

	var rod_path := "res://assets/models/custom/ghibli_fishing_rod_bobber.glb"
	var loaded_rod: bool = false
	if ResourceLoader.exists(rod_path):
		var rps: PackedScene = load(rod_path)
		if rps != null:
			var rinst := rps.instantiate() as Node3D
			if rinst != null:
				rod_holder.add_child(rinst)
				if world_ref != null and "world_builder" in world_ref and world_ref.world_builder != null and world_ref.world_builder.has_method("_ensure_mesh_materials"):
					world_ref.world_builder.call("_ensure_mesh_materials", rinst, bamboo_mat)
				loaded_rod = true

	if not loaded_rod:
		var pole_m := CylinderMesh.new()
		pole_m.top_radius = 0.014
		pole_m.bottom_radius = 0.028
		pole_m.height = 1.65
		pole_m.radial_segments = 8
		pole_m.material = bamboo_mat
		var pole_mi := MeshInstance3D.new()
		pole_mi.mesh = pole_m
		pole_mi.material_override = bamboo_mat
		pole_mi.position = Vector3(0.0, 0.0, 0.82)
		pole_mi.rotation_degrees = Vector3(90.0, 0.0, 0.0)
		rod_holder.add_child(pole_mi)

		var bob_m := SphereMesh.new()
		bob_m.radius = 0.075
		bob_m.height = 0.15
		bob_m.material = bobber_mat
		var bob_mi := MeshInstance3D.new()
		bob_mi.mesh = bob_m
		bob_mi.material_override = bobber_mat
		bob_mi.position = Vector3(0.0, -0.32, 1.68)
		rod_holder.add_child(bob_mi)

	# Bobber ripple ring in the water while actively channeling (explicit StandardMaterial3D, NULL_MAT=0!)
	if world_ref != null and world_ref.is_inside_tree():
		var ring_holder := Node3D.new()
		ring_holder.name = "FishingBobberRing_%d" % entity_id
		ring_holder.position = water_pos + Vector3(0.0, 0.04, 0.0)
		var ring_mat := StandardMaterial3D.new()
		ring_mat.albedo_color = Color(1.0, 0.88, 0.36, 0.84)
		ring_mat.emission_enabled = true
		ring_mat.emission = Color(1.0, 0.82, 0.30)
		ring_mat.emission_energy_multiplier = 2.1
		ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		var tor := TorusMesh.new()
		tor.inner_radius = 0.30
		tor.outer_radius = 0.44
		tor.rings = 20
		tor.ring_segments = 8
		tor.material = ring_mat
		var tor_mi := MeshInstance3D.new()
		tor_mi.mesh = tor
		tor_mi.material_override = ring_mat
		tor_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ring_holder.add_child(tor_mi)

		var float_m := SphereMesh.new()
		float_m.radius = 0.12
		float_m.height = 0.24
		float_m.material = bobber_mat
		var float_mi := MeshInstance3D.new()
		float_mi.mesh = float_m
		float_mi.material_override = bobber_mat
		float_mi.position = Vector3(0.0, 0.08, 0.0)
		float_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ring_holder.add_child(float_mi)
		world_ref.add_child(ring_holder)
		_fishing_bobber_ring = ring_holder


func _detach_fishing_rod_visual() -> void:
	if _fishing_rod_node != null and is_instance_valid(_fishing_rod_node):
		_fishing_rod_node.queue_free()
	_fishing_rod_node = null
	if _fishing_bobber_ring != null and is_instance_valid(_fishing_bobber_ring):
		_fishing_bobber_ring.queue_free()
	_fishing_bobber_ring = null
	if _human_node != null and is_instance_valid(_human_node):
		var wa := _human_node.find_child("WeaponAttachment", true, false) as Node3D
		if is_instance_valid(wa):
			wa.visible = true


func _notification(what: int) -> void:
	if what == NOTIFICATION_EXIT_TREE:
		if _fishing_bobber_ring != null and is_instance_valid(_fishing_bobber_ring):
			_fishing_bobber_ring.queue_free()
		_fishing_bobber_ring = null


func _process_fishing_channel(delta: float) -> void:
	if not is_fishing:
		return
	if life_state != LifeState.HUMAN or is_gliding or is_ziplining:
		cancel_fishing(false)
		return
	var moved_xz: float = Vector2(global_position.x - _fishing_start_pos.x, global_position.z - _fishing_start_pos.z).length()
	if moved_xz > FISHING_CANCEL_MOVE_DIST:
		cancel_fishing(false)
		return
	fishing_elapsed += delta
	if is_instance_valid(_fishing_bobber_ring):
		var bt: float = Time.get_ticks_msec() * 0.008
		var bs: float = 0.90 + 0.24 * (0.5 + 0.5 * sin(bt))
		_fishing_bobber_ring.scale = Vector3(bs, 1.0, bs)
		_fishing_bobber_ring.position.y += sin(bt * 1.4) * 0.002
	if fishing_elapsed >= FISHING_CHANNEL_TIME:
		var done_spot: int = fishing_spot_idx
		is_fishing = false
		fishing_spot_idx = -1
		fishing_elapsed = 0.0
		_detach_fishing_rod_visual()
		var is_host: bool = (not NetworkManager.is_networked) or multiplayer.is_server()
		if is_host and world_ref != null and world_ref.has_method("complete_fishing_catch"):
			world_ref.call("complete_fishing_catch", self, done_spot)
		emit_signal("stats_changed", self)


# --- ROUND 66: GHIBLI ELEMENTAL COMBAT REACTIONS, PERFECT DODGE REFLEX & COMBAT RECAP ---

func get_primed_element() -> String:
	return primed_element


func _resolve_elemental_reaction_pair(a: String, b: String) -> String:
	if (a == "frost" and b == "ember") or (a == "ember" and b == "frost"):
		return "steam_burst"
	if (a == "ember" and b == "gale") or (a == "gale" and b == "ember"):
		return "blazing_cyclone"
	if (a == "frost" and b == "starlight") or (a == "starlight" and b == "frost"):
		return "glacial_shatter"
	if (a == "gale" and b == "starlight") or (a == "starlight" and b == "gale"):
		return "astral_tempest"
	return ""


func _get_element_color(elem: String) -> Color:
	match elem:
		"frost":
			return Color(0.36, 0.90, 1.0)
		"ember":
			return Color(1.0, 0.48, 0.16)
		"gale":
			return Color(0.42, 0.96, 0.64)
		"starlight":
			return Color(0.84, 0.62, 1.0)
		_:
			return Color(1.0, 1.0, 1.0)


func _refresh_primed_element_visual() -> void:
	var active_now: bool = (not primed_element.is_empty()) and primed_element_timer > 0.0 and life_state != LifeState.ELIMINATED and life_state != LifeState.CHICKEN
	if not active_now:
		if _primed_aura_mesh != null and is_instance_valid(_primed_aura_mesh):
			_primed_aura_mesh.visible = false
		return
	if not is_inside_tree():
		return
	var col: Color = _get_element_color(primed_element)
	if _primed_aura_mesh == null or not is_instance_valid(_primed_aura_mesh):
		_primed_aura_mesh = MeshInstance3D.new()
		_primed_aura_mesh.name = "PrimedElementAura"
		var tm := TorusMesh.new()
		tm.inner_radius = 0.68
		tm.outer_radius = 0.80
		tm.rings = 18
		tm.ring_segments = 8
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(col.r, col.g, col.b, 0.78)
		mat.emission_enabled = true
		mat.emission = col
		mat.emission_energy_multiplier = 2.1
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = mat
		_primed_aura_mesh.mesh = tm
		_primed_aura_mesh.material_override = mat
		_primed_aura_mesh.position = Vector3(0.0, 1.05, 0.0)
		_primed_aura_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_primed_aura_mat = mat
		add_child(_primed_aura_mesh)
	if _primed_aura_mat != null:
		_primed_aura_mat.albedo_color = Color(col.r, col.g, col.b, 0.78)
		_primed_aura_mat.emission = col
	_primed_aura_mesh.visible = true


func _sync_elemental_prime_to_clients() -> void:
	if NetworkManager.is_networked and multiplayer.is_server() and is_inside_tree():
		_rpc_sync_elemental_prime.rpc(primed_element, primed_element_timer)


func apply_elemental_prime(element: String, attacker_id: int = -1, duration: float = ELEMENTAL_PRIME_DEFAULT_DURATION) -> String:
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN:
		return ""
	if _in_elemental_reaction:
		return ""
	var elem: String = element.strip_edges().to_lower()
	if not (elem in ELEMENTAL_PRIME_ELEMENTS):
		return ""
	var eff_dur: float = maxf(0.5, duration)

	if primed_element.is_empty() or primed_element == elem or _elemental_reaction_cd > 0.0:
		primed_element = elem
		primed_element_timer = maxf(primed_element_timer, eff_dur)
		_refresh_primed_element_visual()
		_sync_elemental_prime_to_clients()
		emit_signal("stats_changed", self)
		return ""

	var first_elem: String = primed_element
	var second_elem: String = elem
	var reaction_id: String = _resolve_elemental_reaction_pair(primed_element, elem)
	if reaction_id.is_empty():
		primed_element = elem
		primed_element_timer = maxf(primed_element_timer, eff_dur)
		_refresh_primed_element_visual()
		_sync_elemental_prime_to_clients()
		emit_signal("stats_changed", self)
		return ""

	var bonus_dmg: float = 0.0
	var armor_pierce: float = 0.0
	match reaction_id:
		"steam_burst":
			bonus_dmg = 145.0
		"blazing_cyclone":
			bonus_dmg = 135.0
		"glacial_shatter":
			bonus_dmg = 175.0
			armor_pierce = 0.40
		"astral_tempest":
			bonus_dmg = 130.0

	var weather_synergy_active := false
	if world_ref != null and world_ref.has_method("get_weather_elemental_synergy"):
		var syn_raw: Variant = world_ref.call("get_weather_elemental_synergy")
		if syn_raw is Dictionary:
			var syn: Dictionary = syn_raw as Dictionary
			var boosted_elem: String = String(syn.get("boosted_element", "")).strip_edges().to_lower()
			var syn_mult: float = float(syn.get("mult", 1.0))
			if not boosted_elem.is_empty() and syn_mult > 1.0 and (first_elem == boosted_elem or second_elem == boosted_elem):
				bonus_dmg *= syn_mult
				weather_synergy_active = true
				weather_synergy_reactions += 1
				AudioManager.play_sfx_3d("weather_synergy_chime", global_position, -3.5)

	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = ELEMENTAL_REACTION_COOLDOWN
	_refresh_primed_element_visual()
	_sync_elemental_prime_to_clients()

	var atk_c: Combatant = null
	if attacker_id > 0 and world_ref != null and "combatants" in world_ref:
		var atk_raw: Variant = world_ref.combatants.get(attacker_id)
		if atk_raw is Combatant and is_instance_valid(atk_raw):
			atk_c = atk_raw as Combatant
			atk_c.elemental_reactions_triggered += 1
			if weather_synergy_active and atk_c != self:
				atk_c.weather_synergy_reactions += 1
			if atk_c.get_active_build_harmony() == "sunfire_hearth":
				var sf_sc_m: float = atk_c.get_scroll_ascension_mult()
				bonus_dmg *= (1.0 + 0.12 * sf_sc_m)
				var prev_sf_hp := atk_c.hp
				atk_c.hp = minf(atk_c.max_hp, atk_c.hp + 45.0 * sf_sc_m)
				atk_c.build_harmony_procs += 1
				var sf_healed := int(round(atk_c.hp - prev_sf_hp))
				if sf_healed > 0 and world_ref.has_method("show_heal_number_all"):
					world_ref.call("show_heal_number_all", atk_c.global_position + Vector3(0.0, 2.0, 0.0), sf_healed, true)
				AudioManager.play_sfx_3d("harmony_leech_chime", atk_c.global_position, -4.0)
			atk_c.emit_signal("stats_changed", atk_c)

	emit_signal("elemental_reaction_triggered", self, reaction_id, attacker_id, bonus_dmg)
	_play_elemental_reaction_fx_local(reaction_id, attacker_id, bonus_dmg, display_name)
	if NetworkManager.is_networked and multiplayer.is_server() and is_inside_tree():
		_rpc_elemental_reaction_fx.rpc(reaction_id, attacker_id, bonus_dmg, display_name)

	_in_elemental_reaction = true
	_elemental_chain_depth += 1
	_last_damage_source_override = "Elemental Reaction"
	var react_hit_pos: Vector3 = global_position + Vector3(0.0, 1.15, 0.0)
	apply_damage_authority(bonus_dmg, attacker_id, react_hit_pos, Vector3.ZERO, false, true, false, armor_pierce)
	_last_damage_source_override = ""

	match reaction_id:
		"steam_burst":
			if world_ref != null and "combatants" in world_ref:
				for c_raw in world_ref.combatants.values():
					if not (c_raw is Combatant) or not is_instance_valid(c_raw):
						continue
					var other := c_raw as Combatant
					if other == atk_c or other.life_state == LifeState.ELIMINATED:
						continue
					if atk_c != null and other.team_id == atk_c.team_id:
						continue
					if other == self and atk_c == null:
						continue
					if other.global_position.distance_to(global_position) <= 4.8 and not (other.class_id == "warrior" and other.knockback_immune_timer > 0.0):
						var push := Vector3(other.global_position.x - global_position.x, 0.0, other.global_position.z - global_position.z)
						push = push.normalized() if push.length_squared() > 0.001 else Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
						other.velocity += push * 2.8
		"blazing_cyclone":
			if not (class_id == "warrior" and knockback_immune_timer > 0.0):
				velocity.y = maxf(velocity.y, 4.2)
			if _elemental_chain_depth < 2 and world_ref != null and "combatants" in world_ref:
				for c_raw in world_ref.combatants.values():
					if not (c_raw is Combatant) or not is_instance_valid(c_raw):
						continue
					var other := c_raw as Combatant
					if other == self or other == atk_c or other.life_state == LifeState.ELIMINATED or other.life_state == LifeState.CHICKEN:
						continue
					if atk_c != null and other.team_id == atk_c.team_id:
						continue
					if other.global_position.distance_to(global_position) <= 5.5:
						other.apply_elemental_prime("ember", attacker_id, 4.0)
		"glacial_shatter":
			if life_state != LifeState.ELIMINATED:
				apply_slow(0.68, 1.6)
		"astral_tempest":
			if is_instance_valid(atk_c):
				atk_c.move_ab_cd = maxf(0.0, atk_c.move_ab_cd - 1.5)
				atk_c.combat_ab_cd = maxf(0.0, atk_c.combat_ab_cd - 1.5)
				atk_c.emit_signal("stats_changed", atk_c)

	_elemental_chain_depth = maxi(0, _elemental_chain_depth - 1)
	_in_elemental_reaction = false
	emit_signal("stats_changed", self)
	return reaction_id


func _play_elemental_reaction_fx_local(reaction_id: String, attacker_id: int, bonus_dmg: float, target_display: String) -> void:
	var burst_pos: Vector3 = global_position + Vector3(0.0, 1.05, 0.0)
	AudioManager.play_sfx_3d("elemental_reaction_burst", burst_pos, -1.0)
	_spawn_elemental_reaction_vfx(reaction_id, burst_pos)
	var lp: Combatant = _get_local_player_combatant()
	var local_involved: bool = is_local_player or (is_instance_valid(lp) and (lp == self or (attacker_id > 0 and lp.entity_id == attacker_id)))
	if local_involved and world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("on_elemental_reaction_confirm"):
		world_ref.hud.call("on_elemental_reaction_confirm", reaction_id, target_display, bonus_dmg)


func _spawn_elemental_reaction_vfx(reaction_id: String, pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null

	var fx_root := Node3D.new()
	fx_root.name = "ElementalReactionFX_%s" % reaction_id
	fx_root.position = pos

	var primary_col := Color(0.84, 0.96, 1.0)
	var secondary_col := Color(1.0, 0.72, 0.44)
	var max_rad: float = 4.8
	var puff_count: int = 6
	var is_crystal: bool = false
	match reaction_id:
		"steam_burst":
			primary_col = Color(0.88, 0.97, 1.0)
			secondary_col = Color(1.0, 0.80, 0.54)
			max_rad = 4.8
			puff_count = 7
		"blazing_cyclone":
			primary_col = Color(1.0, 0.50, 0.14)
			secondary_col = Color(0.46, 0.96, 0.68)
			max_rad = 5.5
			puff_count = 8
		"glacial_shatter":
			primary_col = Color(0.42, 0.92, 1.0)
			secondary_col = Color(0.84, 0.66, 1.0)
			max_rad = 4.4
			puff_count = 8
			is_crystal = true
		"astral_tempest":
			primary_col = Color(0.82, 0.62, 1.0)
			secondary_col = Color(0.44, 0.96, 0.76)
			max_rad = 5.0
			puff_count = 8

	var ring_mesh := TorusMesh.new()
	ring_mesh.inner_radius = 0.72
	ring_mesh.outer_radius = 0.96
	ring_mesh.rings = 20
	ring_mesh.ring_segments = 8
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(primary_col.r, primary_col.g, primary_col.b, 0.88)
	ring_mat.emission_enabled = true
	ring_mat.emission = primary_col
	ring_mat.emission_energy_multiplier = 2.4
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_mesh.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "ReactionRing"
	ring_mi.mesh = ring_mesh
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, -0.55, 0.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	var orb_nodes: Array[MeshInstance3D] = []
	var orb_mats: Array[StandardMaterial3D] = []
	var orb_ends: Array[Vector3] = []
	for i in range(puff_count):
		var col: Color = primary_col if (i % 2 == 0) else secondary_col
		var m_res: Mesh = null
		var std_mat := StandardMaterial3D.new()
		std_mat.albedo_color = Color(col.r, col.g, col.b, 0.90)
		std_mat.emission_enabled = true
		std_mat.emission = col
		std_mat.emission_energy_multiplier = 2.1
		std_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		std_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		std_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		if is_crystal:
			var cm := CylinderMesh.new()
			cm.top_radius = 0.0
			cm.bottom_radius = 0.14
			cm.height = 0.48
			cm.radial_segments = 4
			cm.rings = 1
			cm.material = std_mat
			m_res = cm
		else:
			var sm := SphereMesh.new()
			sm.radius = 0.36 if reaction_id == "steam_burst" else 0.24
			sm.height = sm.radius * 2.0
			sm.radial_segments = 10
			sm.rings = 6
			sm.material = std_mat
			m_res = sm
		var mi := MeshInstance3D.new()
		mi.name = "ReactionNode_%d" % i
		mi.mesh = m_res
		mi.material_override = std_mat
		var ang: float = (TAU * float(i)) / float(puff_count)
		mi.position = Vector3(cos(ang) * 0.45, randf_range(-0.2, 0.35), sin(ang) * 0.45)
		if is_crystal:
			mi.rotation_degrees = Vector3(randf_range(-35.0, 35.0), rad_to_deg(-ang), randf_range(-35.0, 35.0))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		orb_nodes.append(mi)
		orb_mats.append(std_mat)
		var out_r: float = max_rad * randf_range(0.55, 0.92)
		var lift_y: float = 2.2 if reaction_id == "blazing_cyclone" else (1.45 if reaction_id == "steam_burst" else 1.25)
		orb_ends.append(Vector3(cos(ang) * out_r, randf_range(0.25, lift_y), sin(ang) * out_r))

	host_parent.add_child(fx_root)
	var ring_scale_target: float = maxf(2.0, max_rad * 0.95)
	var tw: Tween = fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3(ring_scale_target, 1.0, ring_scale_target), 0.44).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mi, "rotation:y", TAU * 0.85, 0.44)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.44)
	for i in range(orb_nodes.size()):
		tw.tween_property(orb_nodes[i], "position", orb_ends[i], 0.48).set_ease(Tween.EASE_OUT)
		tw.tween_property(orb_nodes[i], "scale", Vector3.ONE * (1.85 if reaction_id == "steam_burst" else 0.25), 0.48)
		tw.tween_property(orb_mats[i], "albedo_color:a", 0.0, 0.48)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func try_check_perfect_dodge(threat_type: String = "projectile") -> bool:
	if life_state == LifeState.ELIMINATED or _perfect_dodge_cd > 0.0:
		return false
	var detected_threat: String = ""
	if threat_type == "forced_test":
		detected_threat = "forced_test"
	else:
		var proj_candidates: Array[Projectile] = []
		if is_inside_tree() and get_tree() != null:
			for n in get_tree().get_nodes_in_group("projectiles"):
				if n is Projectile and is_instance_valid(n):
					proj_candidates.append(n as Projectile)
		if world_ref != null:
			for ch in world_ref.get_children():
				if ch is Projectile and is_instance_valid(ch) and not (ch in proj_candidates):
					proj_candidates.append(ch as Projectile)
		var body_center: Vector3 = global_position + Vector3(0.0, 1.0, 0.0)
		for p in proj_candidates:
			if p._has_hit or p.owner_id == entity_id or p.owner_team == team_id:
				continue
			var d_min: float = minf(p.global_position.distance_to(global_position), p.global_position.distance_to(body_center))
			if d_min <= 2.4:
				detected_threat = threat_type if not threat_type.is_empty() else "projectile"
				break
		if detected_threat.is_empty() and world_ref != null and world_ref.has_method("get_all_active_boss_telegraphs"):
			var telegraphs: Variant = world_ref.call("get_all_active_boss_telegraphs")
			if telegraphs is Array:
				for tg_raw in (telegraphs as Array):
					if tg_raw is Dictionary:
						var tg := tg_raw as Dictionary
						if not bool(tg.get("active", false)):
							continue
						var tpos: Vector3 = tg.get("pos", Vector3.ZERO)
						var rad: float = float(tg.get("radius", 0.0))
						if rad > 0.0 and Vector2(global_position.x - tpos.x, global_position.z - tpos.z).length() <= (rad + 1.2):
							detected_threat = "boss_telegraph"
							break

	if detected_threat.is_empty():
		return false

	_perfect_dodge_cd = PERFECT_DODGE_COOLDOWN
	perfect_dodges_count += 1
	empowered_counter_timer = EMPOWERED_STRIKE_DURATION
	grant_empowered_strike("gale", "perfect_dodge", EMPOWERED_STRIKE_DURATION)
	_perfect_dodge_speed_timer = PERFECT_DODGE_SPEED_DURATION
	overcharge = minf(OVERCHARGE_MAX, overcharge + 15.0)
	trigger_hitstop(0.035)
	_spawn_perfect_dodge_vfx_local(global_position + Vector3(0.0, 0.28, 0.0))
	if is_local_player:
		AudioManager.play_sfx("perfect_dodge_chime", -3.0)
	else:
		AudioManager.play_sfx_3d("perfect_dodge_chime", global_position, -4.0)
	emit_signal("perfect_dodge_triggered", self, detected_threat)
	if is_local_player and world_ref != null and "hud" in world_ref and world_ref.hud != null and world_ref.hud.has_method("on_perfect_dodge_confirm"):
		world_ref.hud.call("on_perfect_dodge_confirm", detected_threat)
	if NetworkManager.is_networked and is_inside_tree():
		_rpc_perfect_dodge_fx.rpc(global_position + Vector3(0.0, 0.28, 0.0), detected_threat)
	emit_signal("stats_changed", self)
	return true


func _spawn_perfect_dodge_vfx_local(pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "PerfectDodgeWindStepFX"
	fx_root.position = pos

	var ring_mesh := TorusMesh.new()
	ring_mesh.inner_radius = 0.78
	ring_mesh.outer_radius = 0.96
	ring_mesh.rings = 20
	ring_mesh.ring_segments = 8
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(0.46, 0.98, 0.74, 0.90)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.88, 0.36)
	ring_mat.emission_energy_multiplier = 2.5
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_mesh.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "WindStepRing"
	ring_mi.mesh = ring_mesh
	ring_mi.material_override = ring_mat
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	var mote_nodes: Array[MeshInstance3D] = []
	var mote_mats: Array[StandardMaterial3D] = []
	var mote_ends: Array[Vector3] = []
	for i in range(6):
		var col: Color = Color(1.0, 0.88, 0.36) if (i % 2 == 0) else Color(0.42, 0.98, 0.76)
		var sm := SphereMesh.new()
		sm.radius = 0.11
		sm.height = 0.22
		sm.radial_segments = 8
		sm.rings = 5
		var smat := StandardMaterial3D.new()
		smat.albedo_color = Color(col.r, col.g, col.b, 0.94)
		smat.emission_enabled = true
		smat.emission = col
		smat.emission_energy_multiplier = 2.2
		smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = smat
		var mi := MeshInstance3D.new()
		mi.name = "WindStepMote_%d" % i
		mi.mesh = sm
		mi.material_override = smat
		var ang: float = (TAU * float(i)) / 6.0
		mi.position = Vector3(cos(ang) * 0.55, 0.15, sin(ang) * 0.55)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		mote_nodes.append(mi)
		mote_mats.append(smat)
		mote_ends.append(Vector3(cos(ang + 0.65) * 1.95, 1.35, sin(ang + 0.65) * 1.95))

	host_parent.add_child(fx_root)
	var tw: Tween = fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3(2.35, 1.0, 2.35), 0.36).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mi, "rotation:y", TAU * 0.75, 0.36)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.36)
	for i in range(mote_nodes.size()):
		tw.tween_property(mote_nodes[i], "position", mote_ends[i], 0.38).set_ease(Tween.EASE_OUT)
		tw.tween_property(mote_nodes[i], "scale", Vector3.ONE * 0.20, 0.38)
		tw.tween_property(mote_mats[i], "albedo_color:a", 0.0, 0.38)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func _prune_recent_damage_log(now_sec: float = -1.0) -> void:
	if now_sec < 0.0:
		now_sec = Time.get_ticks_msec() * 0.001
	var kept: Array[Dictionary] = []
	for entry in recent_damage_log:
		if (now_sec - float(entry.get("time_sec", 0.0))) <= DAMAGE_RECAP_WINDOW_SEC:
			kept.append(entry)
	recent_damage_log = kept


func _record_recent_damage(amount: float, attacker_id: int, atk_c: Combatant, bypass_armor: bool) -> void:
	if amount <= 0.0:
		return
	var now_sec: float = Time.get_ticks_msec() * 0.001
	_prune_recent_damage_log(now_sec)

	var atk_name: String = "Attack"
	var atk_class: String = "unknown"
	var src_label: String = "Attack"

	if not _last_damage_source_override.is_empty():
		src_label = _last_damage_source_override
		if is_instance_valid(atk_c):
			atk_name = atk_c.display_name
			atk_class = atk_c.class_id
		elif attacker_id <= -995 and attacker_id >= -999:
			atk_name = "World Boss"
			atk_class = "boss"
		else:
			atk_name = src_label
			atk_class = "elemental"
	elif attacker_id == 0 and bypass_armor:
		atk_name = "Storm"
		atk_class = "storm"
		src_label = "Storm"
	elif attacker_id < 0:
		atk_name = "World Boss"
		atk_class = "boss"
		src_label = "World Boss"
		if world_ref != null:
			for wb_raw in _get_world_bosses_safe():
				if wb_raw is WorldBoss and is_instance_valid(wb_raw) and (wb_raw as WorldBoss).entity_id == attacker_id:
					atk_name = (wb_raw as WorldBoss).boss_name
					break
	elif is_instance_valid(atk_c):
		atk_name = atk_c.display_name
		atk_class = atk_c.class_id
		if not atk_c._pending_damage_source.is_empty():
			src_label = atk_c._pending_damage_source
		else:
			var cdef: Dictionary = atk_c.get_weapon_def()
			src_label = String(cdef.get("mythic_weapon_name", cdef.get("weapon_name", "Attack"))) if atk_c.weapon_rarity >= 3 else String(cdef.get("weapon_name", "Attack"))
	else:
		atk_name = "Enemy #%d" % attacker_id if attacker_id > 0 else "Hazard"
		atk_class = "unknown"
		src_label = "Attack"

	var merged: bool = false
	for i in range(recent_damage_log.size()):
		var entry: Dictionary = recent_damage_log[i]
		if int(entry.get("attacker_id", -99999)) == attacker_id and String(entry.get("source", "")) == src_label:
			entry["damage"] = float(entry.get("damage", 0.0)) + amount
			entry["hits"] = int(entry.get("hits", 0)) + 1
			entry["time_sec"] = now_sec
			entry["attacker_name"] = atk_name
			entry["attacker_class"] = atk_class
			recent_damage_log[i] = entry
			merged = true
			break

	if not merged:
		recent_damage_log.append({
			"attacker_id": attacker_id,
			"attacker_name": atk_name,
			"attacker_class": atk_class,
			"source": src_label,
			"damage": amount,
			"hits": 1,
			"time_sec": now_sec
		})

	recent_damage_log.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var da: float = float(a.get("damage", 0.0))
		var db: float = float(b.get("damage", 0.0))
		if not is_equal_approx(da, db):
			return da > db
		return float(a.get("time_sec", 0.0)) > float(b.get("time_sec", 0.0))
	)
	if recent_damage_log.size() > DAMAGE_RECAP_MAX_ENTRIES:
		var trimmed_log: Array[Dictionary] = []
		for idx in range(DAMAGE_RECAP_MAX_ENTRIES):
			trimmed_log.append(recent_damage_log[idx])
		recent_damage_log = trimmed_log


func get_mount_status_info() -> Dictionary:
	return {
		"mounted": (life_state == LifeState.MOUNTED),
		"on_road": is_mount_on_road,
		"hoof_kick_cd": mount_hoof_kick_cd,
		"spur_cd": mount_spur_cd,
		"vault_cd": mount_vault_cd,
		"vault_empowered": (mount_vault_empowered_timer > 0.0),
		"distance_m": snappedf(mount_distance_traveled_m, 0.1),
		"hoof_kicks_landed": mount_hoof_kicks_landed
	}


func get_combat_recap_summary() -> Dictionary:
	if life_state != LifeState.ELIMINATED:
		_prune_recent_damage_log()
	return {
		"recent_damage": recent_damage_log.duplicate(true),
		"elemental_reactions": elemental_reactions_triggered,
		"perfect_dodges": perfect_dodges_count,
		"armor_breaks": armor_breaks_inflicted,
		"headshots": headshots_landed,
		"longest_hit_m": snappedf(longest_hit_m, 0.1),
		"class_mastery_procs": class_mastery_procs,
		"mount_distance_m": snappedf(mount_distance_traveled_m, 0.1)
	}


func _get_class_mastery_popup_info() -> Dictionary:
	match class_id:
		"warrior":
			return {"text": GameConfig.tr_keyed("🛡️ Bloodforge Guard! (+110 Armor & 1.2s KB Immune)", "🛡️ Bloodforge Guard! (+110 เกราะ & กันกระเด็น 1.2 วิ)"), "col": Color(1.0, 0.84, 0.30)}
		"mage":
			return {"text": GameConfig.tr_keyed("✨ Arcane Echo! (-1.2s Skill CD & +8% OC)", "✨ Arcane Echo! (-1.2 วิ CD สกิล & +8% OC)"), "col": Color(0.42, 0.90, 1.0)}
		"hunter":
			return {"text": GameConfig.tr_keyed("🏹 Windseeker Pierce! (+22% Arrow Speed & +15% Long/HS DMG)", "🏹 Windseeker Pierce! (+22% ความเร็วธนู & ไกล/หัวแรง +15%)"), "col": Color(0.45, 0.98, 0.62)}
		"assassin":
			return {"text": GameConfig.tr_keyed("🗡️ Shadow Execution! (Starlight Mark & +18% vs <45% HP)", "🗡️ Shadow Execution! (ประทับดาว & ซ้ำเป้าหมาย <45% HP +18%)"), "col": Color(0.86, 0.62, 1.0)}
	return {"text": "", "col": Color.WHITE}


func _apply_class_mastery_power_shot_local() -> void:
	class_mastery_procs += 1
	match class_id:
		"warrior":
			if _bloodforge_kb_icd <= 0.0:
				knockback_immune_timer = 1.2
				_bloodforge_kb_icd = BLOODFORGE_KB_IMMUNE_ICD
			_spawn_bloodforge_guard_vfx(global_position + Vector3(0.0, 1.0, 0.0))
		"mage":
			combat_ab_cd = maxf(0.0, combat_ab_cd - 1.2)
			move_ab_cd = maxf(0.0, move_ab_cd - 1.2)
		"hunter":
			_windseeker_shot_timer = 4.0
		"assassin":
			_shadow_exec_shot_timer = 4.0


func _apply_class_mastery_power_shot_authority() -> void:
	class_mastery_procs += 1
	match class_id:
		"warrior":
			armor = minf(max_armor, armor + 110.0)
			if _bloodforge_kb_icd <= 0.0:
				knockback_immune_timer = 1.2
				_bloodforge_kb_icd = BLOODFORGE_KB_IMMUNE_ICD
			_spawn_bloodforge_guard_vfx(global_position + Vector3(0.0, 1.0, 0.0))
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_class_mastery_fx.rpc("warrior")
			sync_inventory_now()
		"mage":
			combat_ab_cd = maxf(0.0, combat_ab_cd - 1.2)
			move_ab_cd = maxf(0.0, move_ab_cd - 1.2)
			add_overcharge(8.0, "class_mastery")
		"hunter":
			_windseeker_shot_timer = 4.0
		"assassin":
			_shadow_exec_shot_timer = 4.0


func _spawn_bloodforge_guard_vfx(pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "BloodforgeGuardFX"
	fx_root.position = pos

	var puff_mesh := SphereMesh.new()
	puff_mesh.radius = 0.85
	puff_mesh.height = 1.70
	puff_mesh.radial_segments = 14
	puff_mesh.rings = 8
	var puff_mat := StandardMaterial3D.new()
	puff_mat.albedo_color = Color(1.0, 0.82, 0.24, 0.44)
	puff_mat.emission_enabled = true
	puff_mat.emission = Color(1.0, 0.78, 0.20)
	puff_mat.emission_energy_multiplier = 2.4
	puff_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	puff_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	puff_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	puff_mesh.material = puff_mat
	var puff_mi := MeshInstance3D.new()
	puff_mi.name = "BloodforgeAuraPuff"
	puff_mi.mesh = puff_mesh
	puff_mi.material_override = puff_mat
	puff_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(puff_mi)

	var ring_mesh := TorusMesh.new()
	ring_mesh.inner_radius = 0.78
	ring_mesh.outer_radius = 0.98
	ring_mesh.rings = 20
	ring_mesh.ring_segments = 8
	var ring_mat := StandardMaterial3D.new()
	ring_mat.albedo_color = Color(1.0, 0.88, 0.34, 0.90)
	ring_mat.emission_enabled = true
	ring_mat.emission = Color(1.0, 0.82, 0.24)
	ring_mat.emission_energy_multiplier = 2.6
	ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	ring_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring_mesh.material = ring_mat
	var ring_mi := MeshInstance3D.new()
	ring_mi.name = "BloodforgeGuardRing"
	ring_mi.mesh = ring_mesh
	ring_mi.material_override = ring_mat
	ring_mi.position = Vector3(0.0, -0.55, 0.0)
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)

	var spark_nodes: Array[MeshInstance3D] = []
	var spark_mats: Array[StandardMaterial3D] = []
	var spark_ends: Array[Vector3] = []
	for i in range(4):
		var sm := SphereMesh.new()
		sm.radius = 0.10
		sm.height = 0.20
		sm.radial_segments = 8
		sm.rings = 5
		var smat := StandardMaterial3D.new()
		smat.albedo_color = Color(1.0, 0.86, 0.28, 0.94)
		smat.emission_enabled = true
		smat.emission = Color(1.0, 0.78, 0.22)
		smat.emission_energy_multiplier = 2.6
		smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = smat
		var mi := MeshInstance3D.new()
		mi.name = "WarSpark_%d" % i
		mi.mesh = sm
		mi.material_override = smat
		var ang: float = (TAU * float(i)) / 4.0
		mi.position = Vector3(cos(ang) * 0.65, -0.25, sin(ang) * 0.65)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		spark_nodes.append(mi)
		spark_mats.append(smat)
		spark_ends.append(Vector3(cos(ang + 0.45) * 1.45, 1.05, sin(ang + 0.45) * 1.45))

	host_parent.add_child(fx_root)
	var tw: Tween = fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(puff_mi, "scale", Vector3.ONE * 1.42, 0.42).set_ease(Tween.EASE_OUT)
	tw.tween_property(puff_mat, "albedo_color:a", 0.0, 0.42)
	tw.tween_property(ring_mi, "scale", Vector3(1.95, 1.0, 1.95), 0.40).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mi, "rotation:y", TAU * 0.5, 0.40)
	tw.tween_property(ring_mat, "albedo_color:a", 0.0, 0.40)
	for i in range(spark_nodes.size()):
		tw.tween_property(spark_nodes[i], "position", spark_ends[i], 0.40).set_ease(Tween.EASE_OUT)
		tw.tween_property(spark_nodes[i], "scale", Vector3.ONE * 0.25, 0.40)
		tw.tween_property(spark_mats[i], "albedo_color:a", 0.0, 0.40)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


@rpc("authority", "call_remote", "unreliable")
func _rpc_class_mastery_fx(cls_id: String) -> void:
	if cls_id == "warrior" and not _is_locally_controlled():
		_spawn_bloodforge_guard_vfx(global_position + Vector3(0.0, 1.0, 0.0))


@rpc("authority", "call_remote", "unreliable")
func _rpc_sync_elemental_prime(elem: String, timer_val: float) -> void:
	primed_element = elem
	primed_element_timer = maxf(0.0, timer_val)
	_refresh_primed_element_visual()
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "reliable")
func _rpc_elemental_reaction_fx(reaction_id: String, attacker_id: int, bonus_dmg: float, target_display: String) -> void:
	primed_element = ""
	primed_element_timer = 0.0
	_elemental_reaction_cd = ELEMENTAL_REACTION_COOLDOWN
	_refresh_primed_element_visual()
	if attacker_id > 0 and world_ref != null and "combatants" in world_ref:
		var atk_raw: Variant = world_ref.combatants.get(attacker_id)
		if atk_raw is Combatant and is_instance_valid(atk_raw):
			(atk_raw as Combatant).elemental_reactions_triggered += 1
	emit_signal("elemental_reaction_triggered", self, reaction_id, attacker_id, bonus_dmg)
	_play_elemental_reaction_fx_local(reaction_id, attacker_id, bonus_dmg, target_display)


@rpc("any_peer", "call_remote", "reliable")
func _rpc_perfect_dodge_fx(pos: Vector3, threat_type: String) -> void:
	if NetworkManager.is_networked and multiplayer.is_server():
		if not _is_valid_rpc_sender():
			return
		if life_state != LifeState.ELIMINATED and _perfect_dodge_cd <= 0.05:
			_perfect_dodge_cd = PERFECT_DODGE_COOLDOWN
			perfect_dodges_count += 1
			empowered_counter_timer = EMPOWERED_STRIKE_DURATION
			grant_empowered_strike("gale", "perfect_dodge", EMPOWERED_STRIKE_DURATION)
			_perfect_dodge_speed_timer = PERFECT_DODGE_SPEED_DURATION
			add_overcharge(15.0, "perfect_dodge")
			sync_meta_state_to_clients()
			emit_signal("stats_changed", self)
	if not _is_locally_controlled():
		_spawn_perfect_dodge_vfx_local(pos)
		AudioManager.play_sfx_3d("perfect_dodge_chime", pos, -4.0)
		emit_signal("perfect_dodge_triggered", self, threat_type)


# ---------------------------------------------------------------------------
# ROUND 71: TACTICAL WIND-SLIDE, 4-WAY GHIBLI BUILD HARMONY & FORGE EMBER-RUSH
# ---------------------------------------------------------------------------
func try_tactical_slide(cam_yaw: float = 0.0, wish_dir_override: Vector3 = Vector3.ZERO) -> bool:
	if life_state != LifeState.HUMAN or tactical_slide_cd > 0.0 or tactical_slide_timer > 0.0:
		return false
	if is_gliding or is_ziplining or is_fishing or _soar_timer > 0.0:
		return false
	if not is_on_floor() and _coyote_timer <= 0.0:
		return false
	cancel_active_channels()
	var dir: Vector3 = Vector3(wish_dir_override.x, 0.0, wish_dir_override.z)
	if dir.length_squared() < 0.01:
		var w := _get_wish_move_dir()
		dir = Vector3(w.x, 0.0, w.z)
	if dir.length_squared() < 0.01:
		if is_local_player:
			dir = Vector3(-sin(cam_yaw), 0.0, -cos(cam_yaw))
		else:
			dir = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	dir = dir.normalized()
	_slide_dir = dir
	var harm_cd := 0.85 if get_active_build_harmony() == "meadow_tempest" else 1.0
	tactical_slide_cd = TACTICAL_SLIDE_COOLDOWN * harm_cd
	tactical_slide_timer = TACTICAL_SLIDE_DURATION
	is_crouching = false
	_update_human_capsule_profile()
	_slide_trail_cd = 0.0
	slides_performed += 1
	var h_here: float = TerrainMath.get_height(global_position.x, global_position.z)
	var h_ahead: float = TerrainMath.get_height(global_position.x + dir.x * 1.25, global_position.z + dir.z * 1.25)
	is_sliding_downhill = ((h_ahead - h_here) / 1.25) < -0.10
	try_check_perfect_dodge("projectile")
	var harm_spd := 1.12 if get_active_build_harmony() == "meadow_tempest" else 1.0
	var init_spd: float = get_move_speed() * TACTICAL_SLIDE_SPEED_MULT * harm_spd * (1.18 if is_sliding_downhill else 1.0)
	velocity.x = dir.x * init_spd
	velocity.z = dir.z * init_spd
	_visual_yaw = atan2(dir.x, dir.z)
	AudioManager.play_sfx_3d("tactical_slide_whoosh", global_position, -2.5)
	_spawn_wind_slide_trail_local(global_position, dir, is_sliding_downhill)
	if NetworkManager.is_networked:
		if multiplayer.is_server():
			_rpc_tactical_slide_fx.rpc(global_position, dir, is_sliding_downhill)
		else:
			_rpc_request_tactical_slide.rpc_id(1, global_position, dir, is_sliding_downhill)
	emit_signal("stats_changed", self)
	return true


func _get_slide_biome_color() -> Color:
	if global_position.y <= GameConfig.WATER_LEVEL + 0.65:
		return Color(0.38, 0.90, 1.0, 0.88)
	var bid: String = TerrainMath.get_biome_id(global_position.x, global_position.z)
	match bid:
		"frostpeak_alpine":
			return Color(0.84, 0.96, 1.0, 0.90)
		"desert_oasis":
			return Color(0.98, 0.84, 0.48, 0.86)
		"volcanic_caldera":
			return Color(1.0, 0.46, 0.18, 0.92)
		"autumn_ridge":
			return Color(0.98, 0.56, 0.24, 0.88)
		"spirit_forest":
			return Color(0.46, 0.96, 0.72, 0.88)
		_:
			return Color(0.58, 0.96, 0.56, 0.86)


func _spawn_wind_slide_trail_local(pos: Vector3, dir: Vector3, downhill: bool) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "WindSlideTrailFX"
	fx_root.position = pos + Vector3(0.0, 0.22, 0.0)
	var col := _get_slide_biome_color()
	var side := Vector3(-dir.z, 0.0, dir.x).normalized()
	var motes: Array[MeshInstance3D] = []
	var mats: Array[StandardMaterial3D] = []
	var ends: Array[Vector3] = []
	var cnt := 6 if downhill else 4
	for i in range(cnt):
		var sm := SphereMesh.new()
		sm.radius = 0.11 if downhill else 0.09
		sm.height = sm.radius * 2.0
		sm.radial_segments = 8
		sm.rings = 5
		var mat := StandardMaterial3D.new()
		mat.albedo_color = col
		mat.emission_enabled = true
		mat.emission = Color(col.r, col.g, col.b)
		mat.emission_energy_multiplier = 1.25 if downhill else 0.75
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = sm
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var sgn := -1.0 if (i % 2 == 0) else 1.0
		mi.position = side * sgn * randf_range(0.18, 0.42) - dir * randf_range(0.15, 0.45)
		fx_root.add_child(mi)
		motes.append(mi)
		mats.append(mat)
		ends.append(mi.position - dir * randf_range(0.75, 1.35) + side * sgn * randf_range(0.25, 0.65) + Vector3(0.0, randf_range(0.28, 0.68), 0.0))
	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	for i in range(motes.size()):
		tw.tween_property(motes[i], "position", ends[i], 0.34).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(motes[i], "scale", Vector3.ONE * 0.25, 0.34)
		tw.tween_property(mats[i], "albedo_color:a", 0.0, 0.34)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func _spawn_slide_vault_ring_local(pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "SlideVaultRingFX"
	fx_root.position = pos
	var tm := TorusMesh.new()
	tm.inner_radius = 0.55
	tm.outer_radius = 0.72
	tm.rings = 16
	tm.ring_segments = 8
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.62, 0.98, 0.86, 0.88)
	mat.emission_enabled = true
	mat.emission = Color(0.54, 0.96, 0.82)
	mat.emission_energy_multiplier = 1.65
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = tm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(mi)
	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(mi, "scale", Vector3(2.3, 0.6, 2.3), 0.32).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(mat, "albedo_color:a", 0.0, 0.32)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func get_slide_status_info() -> Dictionary:
	return {
		"sliding": tactical_slide_timer > 0.0,
		"downhill": is_sliding_downhill,
		"cd": tactical_slide_cd,
		"slides_performed": slides_performed,
		"slide_vaults_performed": slide_vaults_performed,
		"ember_rush_timer": forge_ember_rush_timer,
		"ember_rush_pyro_ready": forge_ember_rush_pyro_ready,
		"ember_rushes_triggered": forge_ember_rushes_triggered,
		"harmony_id": get_active_build_harmony(),
		"harmony_procs": build_harmony_procs
	}


func get_active_build_harmony() -> String:
	var resolved: String = GameConfig.resolve_build_harmony(class_id, rune_id, active_scroll_id)
	active_build_harmony = resolved
	return resolved


func refresh_build_harmony_authority(announce: bool = true) -> String:
	var prev_h: String = active_build_harmony
	var new_h: String = GameConfig.resolve_build_harmony(class_id, rune_id, active_scroll_id)
	active_build_harmony = new_h
	if new_h != prev_h:
		emit_signal("build_harmony_changed", self, new_h)
		if not new_h.is_empty() and announce:
			var hdef: Dictionary = GameConfig.BUILD_HARMONIES.get(new_h, {})
			var hcol: Color = hdef.get("color", Color(1.0, 0.88, 0.44))
			AudioManager.play_sfx_3d("build_harmony_activate", global_position, -2.0)
			_spawn_build_harmony_vfx(global_position + Vector3(0.0, 1.1, 0.0), hcol)
			if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
				var h_en_short := {
					"sunfire_hearth": "+12% Elem DMG & +45 HP Leech",
					"river_blossom": "+18% Healing & +120 Rune Armor",
					"meadow_tempest": "+12% Slide/Glider & -15% CD",
					"astral_konpeito": "+20% Ult Charge & +10% Crit/Power"
				}
				var h_name: String = String(hdef.get("name", "")) if GameConfig.ui_language == "en" else String(hdef.get("thai", ""))
				var h_short: String = String(h_en_short.get(new_h, h_name)) if GameConfig.ui_language == "en" else String(hdef.get("short", ""))
				world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("✨ Build Harmony %s %s! (%s)", "✨ ผสานพลัง %s %s! (%s)") % [String(hdef.get("icon", "✨")), h_name, h_short], hcol)
			if NetworkManager.is_networked and multiplayer.is_server():
				_rpc_build_harmony_fx.rpc(new_h)
		emit_signal("stats_changed", self)
	return new_h


func _spawn_build_harmony_vfx(pos: Vector3, col: Color) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "BuildHarmonyFX"
	fx_root.position = pos
	var tm := TorusMesh.new()
	tm.inner_radius = 0.72
	tm.outer_radius = 0.88
	tm.rings = 20
	tm.ring_segments = 8
	var rmat := StandardMaterial3D.new()
	rmat.albedo_color = Color(col.r, col.g, col.b, 0.90)
	rmat.emission_enabled = true
	rmat.emission = col
	rmat.emission_energy_multiplier = 2.0
	rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tm.material = rmat
	var ring_mi := MeshInstance3D.new()
	ring_mi.mesh = tm
	ring_mi.material_override = rmat
	ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	fx_root.add_child(ring_mi)
	var motes: Array[MeshInstance3D] = []
	var mmats: Array[StandardMaterial3D] = []
	var ends: Array[Vector3] = []
	for i in range(8):
		var ang := (TAU * float(i)) / 8.0
		var sm := SphereMesh.new()
		sm.radius = 0.09
		sm.height = 0.18
		sm.radial_segments = 8
		sm.rings = 5
		var m := StandardMaterial3D.new()
		m.albedo_color = Color(col.r, col.g, col.b, 0.95)
		m.emission_enabled = true
		m.emission = col
		m.emission_energy_multiplier = 2.2
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = m
		var mi := MeshInstance3D.new()
		mi.mesh = sm
		mi.material_override = m
		mi.position = Vector3(cos(ang) * 0.72, -0.25, sin(ang) * 0.72)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		motes.append(mi)
		mmats.append(m)
		ends.append(Vector3(cos(ang + 0.75) * 1.45, 1.35, sin(ang + 0.75) * 1.45))
	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	tw.tween_property(ring_mi, "scale", Vector3(2.4, 2.4, 2.4), 0.52).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(ring_mi, "position:y", 0.95, 0.52)
	tw.tween_property(rmat, "albedo_color:a", 0.0, 0.52)
	for i in range(motes.size()):
		tw.tween_property(motes[i], "position", ends[i], 0.52).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(mmats[i], "albedo_color:a", 0.0, 0.52)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


func apply_forge_ember_rush_authority(source_label: String = "") -> bool:
	if life_state == LifeState.ELIMINATED:
		return false
	forge_ember_rush_timer = FORGE_EMBER_RUSH_DURATION
	forge_ember_rush_pyro_ready = true
	forge_ember_rushes_triggered += 1
	grant_empowered_strike("ember", "ember_rush", EMPOWERED_STRIKE_DURATION)
	var prev_a := armor
	armor = minf(max_armor, armor + FORGE_EMBER_RUSH_ARMOR_BONUS)
	var gained_a := int(round(armor - prev_a))
	AudioManager.play_sfx_3d("forge_ember_rush", global_position, -2.0)
	_spawn_forge_ember_rush_vfx(global_position + Vector3(0.0, 1.0, 0.0))
	if gained_a > 0 and world_ref != null and world_ref.has_method("show_heal_number_all"):
		world_ref.call("show_heal_number_all", global_position + Vector3(0.0, 2.0, 0.0), gained_a, false)
	if is_local_player and world_ref != null and world_ref.hud != null and world_ref.hud.has_method("push_combat_popup"):
		var tag := (" (%s)" % source_label) if not source_label.is_empty() else ""
		world_ref.hud.call("push_combat_popup", GameConfig.tr_keyed("🔥 FORGE EMBER-RUSH%s! +100 Armor • +10%% Speed • Flaming Shot!", "🔥 FORGE EMBER-RUSH%s! +100 เกราะ • วิ่งไว +10%% • นัดหน้าติดไฟ!") % tag, Color(1.0, 0.58, 0.22))
	if NetworkManager.is_networked and multiplayer.is_server():
		_rpc_forge_ember_rush_fx.rpc(forge_ember_rush_timer)
	emit_signal("stats_changed", self)
	return true


func _spawn_forge_ember_rush_vfx(pos: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "ForgeEmberRushFX"
	fx_root.position = pos
	var motes: Array[MeshInstance3D] = []
	var mmats: Array[StandardMaterial3D] = []
	var ends: Array[Vector3] = []
	for i in range(10):
		var ang := (TAU * float(i)) / 10.0
		var sm := SphereMesh.new()
		sm.radius = 0.09
		sm.height = 0.18
		sm.radial_segments = 8
		sm.rings = 5
		var m := StandardMaterial3D.new()
		var col := Color(1.0, 0.56, 0.16, 0.95) if (i % 2 == 0) else Color(1.0, 0.88, 0.34, 0.95)
		m.albedo_color = col
		m.emission_enabled = true
		m.emission = Color(col.r, col.g, col.b)
		m.emission_energy_multiplier = 2.4
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = m
		var mi := MeshInstance3D.new()
		mi.mesh = sm
		mi.material_override = m
		mi.position = Vector3(cos(ang) * 0.55, -0.35, sin(ang) * 0.55)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		motes.append(mi)
		mmats.append(m)
		ends.append(Vector3(cos(ang) * 1.40, 1.65, sin(ang) * 1.40))
	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	for i in range(motes.size()):
		tw.tween_property(motes[i], "position", ends[i], 0.48).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(mmats[i], "albedo_color:a", 0.0, 0.48)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root


@rpc("any_peer", "call_remote", "reliable")
func _rpc_request_tactical_slide(pos: Vector3, dir: Vector3, downhill: bool) -> void:
	if not multiplayer.is_server() or not _is_valid_rpc_sender() or life_state != LifeState.HUMAN:
		return
	var sdir := Vector3(dir.x, 0.0, dir.z)
	if sdir.length_squared() > 0.001:
		_slide_dir = sdir.normalized()
	var harm_cd := 0.85 if get_active_build_harmony() == "meadow_tempest" else 1.0
	tactical_slide_cd = TACTICAL_SLIDE_COOLDOWN * harm_cd
	tactical_slide_timer = TACTICAL_SLIDE_DURATION
	is_sliding_downhill = downhill
	is_crouching = false
	_update_human_capsule_profile()
	slides_performed += 1
	_rpc_tactical_slide_fx.rpc(pos, dir, downhill)
	emit_signal("stats_changed", self)


@rpc("authority", "call_remote", "unreliable")
func _rpc_tactical_slide_fx(pos: Vector3, dir: Vector3, downhill: bool) -> void:
	if not _is_locally_controlled():
		AudioManager.play_sfx_3d("tactical_slide_whoosh", pos, -3.5)
		_spawn_wind_slide_trail_local(pos, dir, downhill)


@rpc("authority", "call_remote", "reliable")
func _rpc_build_harmony_fx(harmony_id: String) -> void:
	active_build_harmony = harmony_id
	emit_signal("build_harmony_changed", self, harmony_id)
	var hdef: Dictionary = GameConfig.BUILD_HARMONIES.get(harmony_id, {})
	if not hdef.is_empty():
		var hcol: Color = hdef.get("color", Color(1.0, 0.88, 0.44))
		AudioManager.play_sfx_3d("build_harmony_activate", global_position, -2.5)
		_spawn_build_harmony_vfx(global_position + Vector3(0.0, 1.1, 0.0), hcol)


@rpc("authority", "call_remote", "reliable")
func _rpc_forge_ember_rush_fx(duration: float) -> void:
	forge_ember_rush_timer = maxf(forge_ember_rush_timer, duration)
	forge_ember_rush_pyro_ready = true
	AudioManager.play_sfx_3d("forge_ember_rush", global_position, -2.5)
	_spawn_forge_ember_rush_vfx(global_position + Vector3(0.0, 1.0, 0.0))
	emit_signal("stats_changed", self)


# --- ROUND 72: STORM-RUNNER MOMENTUM (+10% Sprint Surge running from Storm into Safe Zone!) ---

func update_storm_runner_momentum(delta: float) -> void:
	_storm_runner_sfx_cd = maxf(0.0, _storm_runner_sfx_cd - delta)
	_storm_runner_vfx_cd = maxf(0.0, _storm_runner_vfx_cd - delta)
	if life_state == LifeState.ELIMINATED or is_gliding or is_ziplining or GameConfig.match_pace == "explore":
		is_storm_runner_active = false
		return
	if world_ref == null or not world_ref.has_method("is_pos_in_storm"):
		is_storm_runner_active = false
		return
	if not bool(world_ref.call("is_pos_in_storm", global_position)):
		is_storm_runner_active = false
		return
	var safe_c: Vector2 = Vector2.ZERO
	if ("storm_zone" in world_ref) and world_ref.storm_zone != null:
		safe_c = world_ref.storm_zone.next_center
	elif world_ref.has_method("get_storm_center"):
		safe_c = world_ref.call("get_storm_center") as Vector2
	var to_safe: Vector2 = Vector2(safe_c.x - global_position.x, safe_c.y - global_position.z)
	var move_xz: Vector2 = Vector2(velocity.x, velocity.z)
	var should_active: bool = false
	if to_safe.length_squared() > 1.0 and move_xz.length() > 1.5:
		var align_dot: float = move_xz.normalized().dot(to_safe.normalized())
		should_active = (align_dot >= STORM_RUNNER_ALIGN_DOT)
	if should_active:
		if not is_storm_runner_active and _storm_runner_sfx_cd <= 0.0:
			_storm_runner_sfx_cd = STORM_RUNNER_SFX_COOLDOWN
			if is_local_player:
				AudioManager.play_sfx("storm_runner_surge", -3.0)
		is_storm_runner_active = true
		storm_runner_seconds += delta
		if _storm_runner_vfx_cd <= 0.0:
			_storm_runner_vfx_cd = 0.26
			_spawn_storm_runner_vfx_local(global_position, Vector3(move_xz.x, 0.0, move_xz.y).normalized())
	else:
		is_storm_runner_active = false


func _spawn_storm_runner_vfx_local(pos: Vector3, move_dir: Vector3) -> Node3D:
	if not is_inside_tree():
		return null
	var host_parent: Node = world_ref if (world_ref != null and world_ref.is_inside_tree()) else get_parent()
	if host_parent == null:
		return null
	var fx_root := Node3D.new()
	fx_root.name = "StormRunnerFX"
	fx_root.position = pos + Vector3(0.0, 0.72, 0.0)
	var fwd := Vector3(move_dir.x, 0.0, move_dir.z)
	if fwd.length_squared() < 0.001:
		fwd = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
	fwd = fwd.normalized()
	var right := Vector3(-fwd.z, 0.0, fwd.x)
	var streaks: Array[MeshInstance3D] = []
	var mats: Array[StandardMaterial3D] = []
	var ends: Array[Vector3] = []
	for i in range(4):
		var side_f: float = (-1.0 if (i % 2 == 0) else 1.0) * (0.44 + 0.16 * float(i / 2))
		var h_off: float = -0.22 + 0.24 * float(i)
		var is_gold: bool = (i % 2 == 1)
		var col: Color = Color(1.0, 0.88, 0.42, 0.92) if is_gold else Color(0.84, 0.62, 1.0, 0.90)
		var sm := BoxMesh.new()
		sm.size = Vector3(0.07, 0.07, 0.72)
		var m := StandardMaterial3D.new()
		m.albedo_color = col
		m.emission_enabled = true
		m.emission = Color(col.r, col.g, col.b)
		m.emission_energy_multiplier = 2.1
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = m
		var mi := MeshInstance3D.new()
		mi.mesh = sm
		mi.material_override = m
		mi.position = right * side_f + Vector3(0.0, h_off, 0.0) - fwd * 0.25
		mi.rotation.y = atan2(fwd.x, fwd.z)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		fx_root.add_child(mi)
		streaks.append(mi)
		mats.append(m)
		ends.append(mi.position - fwd * 1.45 + Vector3(0.0, 0.28, 0.0))
	host_parent.add_child(fx_root)
	var tw := fx_root.create_tween()
	tw.set_parallel(true)
	for i in range(streaks.size()):
		tw.tween_property(streaks[i], "position", ends[i], 0.36).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		tw.tween_property(mats[i], "albedo_color:a", 0.0, 0.36)
	tw.chain().tween_callback(fx_root.queue_free)
	return fx_root
