class_name BotController
extends Combatant

const FORGE_GUARD_RADIUS: float = 14.0
const EXECUTE_CHICKEN_RANGE: float = 28.0


func _norm_bot_diff() -> String:
	var d: String = String(GameConfig.bot_difficulty).to_lower() if "bot_difficulty" in GameConfig else "normal"
	if d == "chill" or d == "easy":
		return "chill"
	if d == "veteran" or d == "hard":
		return "veteran"
	return "normal"


## Round 124 (Phase 9 Sprint 2): Tactical Bot AI 3.4 — Storm-Escape Rune & Glider Reflex.
## Triggers Gale Wind Surge (updraft + glider inward), Phoenix Feather (+320 HP + 4s Haste),
## Shield Ward, or Spirit Lantern Ward while rotating out of an active storm ring.
func pick_storm_escape_rune_action(dist_to_center: float, storm_rad: float) -> String:
	if rune_id.is_empty() or rune_cd > 0.0 or life_state != LifeState.HUMAN:
		return ""
	if storm_rad <= 1.0 or dist_to_center <= storm_rad - 2.0:
		return ""
	var diff_id: String = _norm_bot_diff()
	var hp_ratio: float = hp / maxf(1.0, max_hp)
	match rune_id:
		"gale_wind_surge":
			if dist_to_center > storm_rad + 4.0 and (diff_id != "chill" or hp_ratio < 0.65):
				return "gale_wind_surge"
		"phoenix_feather":
			if hp_ratio < 0.65:
				return "phoenix_feather"
		"shield_ward", "spirit_lantern_ward":
			if hp_ratio < 0.55:
				return rune_id
	return ""


## Round 125 (Phase 9 Sprint 3): Tactical Bot AI 3.5 — Storm-Rotation Emergency Potion Survival Reflex.
## Prevents bots rotating through Phase 3-6 storm rings from dying while holding unused HP potions,
## and lets Veteran/Hard bots pre-pop an Armor potion near the safe-zone rim against gatekeepers.
func pick_storm_survival_potion(dist_to_center: float, storm_rad: float) -> String:
	if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
		return ""
	if potion_channel_left > 0.0 or potion_use_cd > 0.0 or is_gliding or is_ziplining:
		return ""
	if storm_rad <= 1.0 or dist_to_center <= storm_rad - 2.0:
		return ""
	var diff_id: String = _norm_bot_diff()
	var hp_ratio: float = hp / maxf(1.0, max_hp)
	var arm_ratio: float = armor / maxf(1.0, max_armor)
	if hp_potions > 0 and hp < max_hp:
		var hp_thresh: float = 0.40 if diff_id == "chill" else (0.42 if life_state == LifeState.MOUNTED else 0.55)
		if hp_ratio < hp_thresh:
			return "hp"
	if armor_potions > 0 and armor < max_armor and life_state == LifeState.HUMAN and diff_id != "chill":
		if hp_ratio >= 0.65 and arm_ratio < 0.35 and dist_to_center < storm_rad + 14.0:
			return "armor"
	return ""


## Round 126 (Phase 9 Sprint 4): Tactical Bot AI 3.6 — Elemental Tactical Barrel Sniping & Airship Parachute Shootdown.
## Normal/Hard bots intentionally detonate Frost Crystal & Calcifer Magma barrels (and Mana Barrels) beside enemies
## while keeping safe blast clearance (>6.5m / >7.5m), and pop descending Airship Supply Parachutes 3x faster!
func pick_tactical_hazard_aim(target: Combatant) -> Vector3:
	var diff_id: String = _norm_bot_diff()
	if diff_id == "chill" or not is_instance_valid(target) or world_ref == null:
		return Vector3.INF
	if is_target_veiled_by_smoke(target):
		return Vector3.INF
	if world_ref.world_builder != null and "tactical_barrels" in world_ref.world_builder:
		var best_tb: Node3D = null
		var best_tb_d: float = 5.8
		for tb_raw in world_ref.world_builder.tactical_barrels:
			if not (tb_raw is Node3D) or not is_instance_valid(tb_raw):
				continue
			var tb := tb_raw as Node3D
			if ("is_exploded" in tb) and bool(tb.get("is_exploded")):
				continue
			var td: float = tb.global_position.distance_to(target.global_position)
			if td < best_tb_d and global_position.distance_to(tb.global_position) > 6.5:
				best_tb_d = td
				best_tb = tb
		if is_instance_valid(best_tb):
			return best_tb.global_position + Vector3(0.0, 0.85, 0.0)
	if world_ref.has_method("find_intact_barrel_near"):
		var near_b: ManaBarrel = world_ref.call("find_intact_barrel_near", target.global_position, 5.4)
		if is_instance_valid(near_b) and global_position.distance_to(near_b.global_position) > 7.5:
			return near_b.global_position + Vector3(0.0, 0.85, 0.0)
	return Vector3.INF


func find_shootable_airship_parachute(max_range: float = 55.0) -> Node3D:
	var diff_id: String = _norm_bot_diff()
	if diff_id == "chill" or life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN or hp < max_hp * 0.45:
		return null
	if world_ref == null or not ("airship_crates" in world_ref):
		return null
	var crates_arr: Variant = world_ref.get("airship_crates")
	if not (crates_arr is Array):
		return null
	var best_cr: Node3D = null
	var best_d: float = max_range
	for cr_raw in crates_arr:
		if not (cr_raw is Node3D) or not is_instance_valid(cr_raw):
			continue
		var cr := cr_raw as Node3D
		if bool(cr.get_meta("is_landed", false)) or bool(cr.get_meta("is_opened", false)) or bool(cr.get_meta("parachute_popped", false)):
			continue
		if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", cr.global_position)):
			continue
		var d_xz: float = Vector2(cr.global_position.x - global_position.x, cr.global_position.z - global_position.z).length()
		if d_xz <= best_d:
			if not has_clear_los_to(cr.global_position + Vector3(0.0, 3.0, 0.0)):
				continue
			best_d = d_xz
			best_cr = cr
	return best_cr


## Round 127 (Phase 9 Sprint 5 — Phase 9 Finale): Tactical Bot AI 3.7 — Smart Class-Range Overcharge Ultimate Discipline.
## Stops bots from wasting [R] Ultimate on Chickens, smoke-veiled foes, 1-tap targets, or out-of-range Warriors (27m whiffs),
## while empowering Hunters to unleash Gale Volley Barrage up to 32m!
func should_fire_overcharge_ultimate(target: Combatant, horiz_dist: float) -> bool:
	if overcharge < OVERCHARGE_MAX - 0.01 or life_state != LifeState.HUMAN:
		return false
	if not is_instance_valid(target) or target.life_state == LifeState.ELIMINATED or target.life_state == LifeState.CHICKEN:
		return false
	if is_target_veiled_by_smoke(target):
		return false
	var diff_id: String = _norm_bot_diff()
	if diff_id != "chill" and target.hp < 180.0 and target.armor <= 0.0:
		return false
	var max_ult_r: float = 26.0
	match class_id:
		"warrior":
			max_ult_r = 14.0
		"mage":
			max_ult_r = 26.0
		"assassin":
			max_ult_r = 22.0
		"hunter":
			max_ult_r = 32.0
	return horiz_dist <= max_ult_r


## Round 128 (Phase 10 Sprint 1): Tactical Bot AI 3.8 — Smart Class-Matchup Movement-Ability Intelligence.
## Executes fleeing chickens, kites rushing melee Warriors when playing ranged classes (Mage/Hunter/Assassin),
## Heroic-Leaps onto ranged targets as healthy Warriors, and sidesteps when critically low under fire.
func pick_tactical_movement_ability_dir(target: Combatant, horiz_dist: float, under_fire: bool) -> Vector3:
	if move_ab_cd > 0.0 or life_state != LifeState.HUMAN or not is_instance_valid(target):
		return Vector3.ZERO
	var to_t := target.global_position - global_position
	to_t.y = 0.0
	var fwd: Vector3 = to_t.normalized() if to_t.length_squared() > 0.001 else Vector3.FORWARD
	var right := Vector3(-fwd.z, 0.0, fwd.x)
	var diff_id: String = _norm_bot_diff()
	if target.life_state == LifeState.CHICKEN and horiz_dist > 6.5:
		return fwd
	if diff_id != "chill":
		if class_id in ["mage", "hunter", "assassin"] and target.get_weapon_class() == "warrior" and horiz_dist <= 9.5:
			return (-fwd * 0.85 + right * _strafe_sign * 0.52).normalized()
		if class_id == "warrior" and get_weapon_class() == "warrior" and target.get_weapon_class() != "warrior" and horiz_dist >= 11.0 and horiz_dist <= 23.0 and hp >= max_hp * 0.45:
			return fwd
	if hp < max_hp * 0.42 and under_fire:
		return (right * _strafe_sign * 0.85 - fwd * 0.52).normalized()
	return Vector3.ZERO


## Round 123 (Phase 9 Sprint 1): Tactical Bot AI 3.3 — Smart Chicken Clutch Evasion & Duo Rescue Retreat.
## Blends anti-threat fleeing, storm-safe inward steering, Duo teammate cover pull & anti-sniper serpentine juke.
func compute_chicken_escape_dir(threat: Combatant, ally: Combatant, storm_center: Vector2, storm_rad: float) -> Vector3:
	var diff_id: String = _norm_bot_diff()
	var to_safe := Vector3(storm_center.x - global_position.x, 0.0, storm_center.y - global_position.z)
	var dist_center: float = Vector2(to_safe.x, to_safe.z).length()
	var safe_dir: Vector3 = to_safe.normalized() if dist_center > 0.05 else Vector3.FORWARD

	var flee_dir: Vector3 = safe_dir
	var threat_dist: float = 999.0
	if is_instance_valid(threat):
		var away := global_position - threat.global_position
		away.y = 0.0
		threat_dist = away.length()
		if threat_dist > 0.05:
			flee_dir = away / threat_dist

	var steer: Vector3 = flee_dir
	# 1. Never suicide-flee outside the storm ring: strongly bias inward near/outside storm edge!
	if storm_rad > 1.0:
		if dist_center > storm_rad - 2.0:
			steer = (steer * 0.35 + safe_dir * 0.90)
		elif dist_center > storm_rad - 8.0:
			steer = (steer * 0.70 + safe_dir * 0.45)

	# 2. Duo Rescue Pull: retreat toward living non-chicken teammate within 48m inside safe zone!
	if is_instance_valid(ally) and ally != self and ally.life_state != LifeState.CHICKEN and ally.life_state != LifeState.ELIMINATED:
		var to_ally := ally.global_position - global_position
		to_ally.y = 0.0
		var ally_d: float = to_ally.length()
		var ally_c_d: float = Vector2(ally.global_position.x - storm_center.x, ally.global_position.z - storm_center.y).length()
		if ally_d > 2.5 and ally_d <= 48.0 and (storm_rad <= 1.0 or ally_c_d < storm_rad - 4.0):
			var pull_w: float = 0.25 if diff_id == "chill" else 0.55
			steer += (to_ally / ally_d) * pull_w

	# 3. Anti-Sniper Serpentine Weave (Normal/Veteran only) so Veteran chickens dynamically juke pursuit shots!
	if diff_id != "chill" and is_instance_valid(threat) and threat_dist <= 36.0:
		var perp := Vector3(-flee_dir.z, 0.0, flee_dir.x)
		var weave_w: float = 0.48 if diff_id == "veteran" else 0.30
		steer += perp * _strafe_sign * weave_w

	steer.y = 0.0
	return steer.normalized() if steer.length_squared() > 0.001 else safe_dir


## Round 122 (Phase 8 Finale): Tactical Bot AI 3.2 — Dynamic World Event & Supply Drop Contestation Range.
## Scales Soot-Sprite, Konpeito Starfall & Supply Drop race radius by Bot Difficulty + Active Realm Mutator.
func evaluate_world_event_contest_range(event_kind: String) -> float:
	var diff_id: String = _norm_bot_diff()
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	match event_kind:
		"soot_goblin":
			var r_sg: float = 32.0 if diff_id == "chill" else (64.0 if diff_id == "veteran" else 48.0)
			if diff_id != "chill" and mod_id in ["turbo_forge", "golden_chicken"]:
				r_sg += 8.0
			return r_sg
		"starfall":
			var r_sf: float = 24.0 if diff_id == "chill" else (50.0 if diff_id == "veteran" else 36.0)
			if diff_id != "chill" and mod_id in ["turbo_forge", "golden_chicken"]:
				r_sf += 8.0
			return r_sf
		"supply_drop":
			var r_sd: float = 135.0 if diff_id == "chill" else (235.0 if diff_id == "veteran" else 195.0)
			if diff_id != "chill" and mod_id in ["turbo_forge", "headhunter"]:
				r_sd += 20.0
			return r_sd
	return 36.0


## Round 121 (Phase 8 Sprint 4): Tactical Bot AI 3.1 — PvPvE World Boss MVP Contestation Range.
## Expands rally radius when a World Boss is wounded/contested, Phase 2 enraged, or team already holds damage stake.
func evaluate_boss_contest_range(boss: Node3D) -> float:
	if not is_instance_valid(boss):
		return 0.0
	var diff_id: String = _norm_bot_diff()
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	var base_r: float = 30.0 if diff_id == "chill" else (42.0 if diff_id == "veteran" else 36.0)
	var b_hp: float = float(boss.get("hp")) if ("hp" in boss) else 1000.0
	var b_max: float = maxf(1.0, float(boss.get("max_hp")) if ("max_hp" in boss) else 1000.0)
	var hp_ratio: float = b_hp / b_max
	var b_phase: int = int(boss.get("phase")) if ("phase" in boss) else 1
	var has_stake := false
	if "team_damage" in boss:
		var td: Dictionary = boss.get("team_damage") as Dictionary
		has_stake = float(td.get(team_id, 0.0)) > 0.0
	var is_contested: bool = (hp_ratio < 0.70) or (b_phase >= 2) or has_stake
	if is_contested and diff_id != "chill":
		base_r = 64.0 if (diff_id == "veteran" or mod_id in ["headhunter", "turbo_forge"]) else 56.0
		if hp_ratio < 0.45:
			base_r = minf(68.0, base_r + 6.0)
	return base_r


## Round 120 (Phase 8 Sprint 3): 1v1 Duel Overdrive Center Crystal contestation AI.
func get_duel_crystal_target_pos() -> Vector3:
	if world_ref != null and "duel_crystal_node" in world_ref and is_instance_valid(world_ref.duel_crystal_node):
		return (world_ref.duel_crystal_node as Node3D).global_position
	return Vector3(0.0, TerrainMath.get_height(0.0, 0.0), 0.0)


func should_contest_duel_crystal(target: Combatant = null) -> bool:
	if GameConfig.match_mode != "duel_1v1" or world_ref == null:
		return false
	if not ("_duel_crystal_active" in world_ref and bool(world_ref.get("_duel_crystal_active"))):
		return false
	if life_state == LifeState.CHICKEN or life_state == LifeState.ELIMINATED:
		return false
	if is_instance_valid(target) and target.life_state == LifeState.CHICKEN and global_position.distance_to(target.global_position) <= 14.0:
		return false
	var cpos: Vector3 = get_duel_crystal_target_pos()
	var dist_c: float = Vector2(global_position.x - cpos.x, global_position.z - cpos.z).length()
	var diff_id: String = _norm_bot_diff()
	if diff_id == "chill":
		var ehp_ratio: float = (hp + armor) / maxf(1.0, max_hp + max_armor)
		return dist_c <= 14.0 or (dist_c <= 28.0 and ehp_ratio < 0.60)
	return dist_c <= 58.0


## Round 113 (Phase 7 Sprint 1): Mutator-Aware Bot AI tactical profile.
## Pure config-driven tuning (100% vanilla on "classic", adaptive across all 5 custom Realm Mutators).
func resolve_boss_aim_point(boss: Node3D) -> Vector3:
	if not is_instance_valid(boss):
		return Vector3.ZERO
	var base_aim: Vector3 = boss.global_position + Vector3(0.0, 2.2, 0.0)
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	var diff_id: String = _norm_bot_diff()
	var aims_core: bool = (diff_id == "veteran" or mod_id == "headhunter" or class_id in ["assassin", "hunter"])
	if aims_core and boss.has_method("get_boss_core_world_pos"):
		return boss.call("get_boss_core_world_pos") as Vector3
	return base_aim


func pick_bot_forge_recipe(storm_edge_dist: float = 999.0) -> String:
	if weapon_rarity >= 3 and not starforged_weapon and shards >= 110:
		return "starforge_awaken"
	if weapon_rarity < 3 and shards >= 80:
		return "weapon"
	if ability_rarity < 3 and shards >= 55:
		return "ability"
	if active_scroll_id.is_empty() and shards >= 40:
		return get_bot_preferred_scroll_recipe()
	if (hp_potions + armor_potions) < 2 and shards >= 35:
		return "potions"
	# Round 119: Endgame Shard Sinks AI Mastery (Storm Ward near edge/blizzard, Scroll Ascension, Rune Overclock)
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	if (storm_edge_dist < 28.0 or mod_id == "blizzard_hardcore") and storm_ward_timer <= 0.1 and shards >= 55:
		if bool(ForgeStation.can_actor_craft_recipe("storm_ward_elixir", self).get("ok", false)):
			return "storm_ward_elixir"
	if not active_scroll_id.is_empty() and scroll_ascension_level < 3 and shards >= 90:
		if bool(ForgeStation.can_actor_craft_recipe("scroll_ascension", self).get("ok", false)):
			return "scroll_ascension"
	if not rune_id.is_empty() and rune_overclock_stacks < 3 and shards >= 60:
		if bool(ForgeStation.can_actor_craft_recipe("rune_overclock", self).get("ok", false)):
			return "rune_overclock"
	return "potions" if shards >= 35 else ""


func get_realm_mutator_ai_profile() -> Dictionary:
	var mod_id: String = String(GameConfig.active_realm_modifier) if "active_realm_modifier" in GameConfig else "classic"
	match mod_id:
		"sky_leap":
			return {
				"id": "sky_leap",
				"chicken_exec_range": 30.0,
				"forge_seek_dist": 115.0,
				"forge_shard_min": 80,
				"jump_prob": 0.14,
				"headhunter_crouch": false,
				"storm_margin": 12.0,
			}
		"turbo_forge":
			return {
				"id": "turbo_forge",
				"chicken_exec_range": 28.0,
				"forge_seek_dist": 165.0,
				"forge_shard_min": 45,
				"jump_prob": 0.03,
				"headhunter_crouch": false,
				"storm_margin": 12.0,
			}
		"headhunter":
			return {
				"id": "headhunter",
				"chicken_exec_range": 28.0,
				"forge_seek_dist": 115.0,
				"forge_shard_min": 80,
				"jump_prob": 0.05,
				"headhunter_crouch": true,
				"storm_margin": 12.0,
			}
		"golden_chicken":
			return {
				"id": "golden_chicken",
				"chicken_exec_range": 44.0,
				"forge_seek_dist": 115.0,
				"forge_shard_min": 80,
				"jump_prob": 0.04,
				"headhunter_crouch": false,
				"storm_margin": 12.0,
			}
		"blizzard_hardcore":
			return {
				"id": "blizzard_hardcore",
				"chicken_exec_range": 28.0,
				"forge_seek_dist": 115.0,
				"forge_shard_min": 80,
				"jump_prob": 0.03,
				"headhunter_crouch": false,
				"storm_margin": 28.0,
			}
		_:
			return {
				"id": "classic",
				"chicken_exec_range": EXECUTE_CHICKEN_RANGE,
				"forge_seek_dist": 115.0,
				"forge_shard_min": 80,
				"jump_prob": 0.03,
				"headhunter_crouch": false,
				"storm_margin": 12.0,
			}
const DUO_ESCORT_RANGE: float = 28.0
const REGIONAL_SHRINE_DETOUR_MAX: float = 45.0
const STORM_ROAM_CLAMP_RATIO: float = 0.78
const STUCK_CHECK_WINDOW: float = 0.65
const STUCK_MIN_PROGRESS_M: float = 0.35
const UPPER_LOOT_MAX_DY: float = 6.5
const LOOT_TARGET_BLOCK_TIMEOUT: float = 3.0
const LOOT_IGNORE_DURATION: float = 12.0
const BOSS_TELEGRAPH_DODGE_MARGIN: float = 1.2
const BOSS_TELEGRAPH_MIN_TIME_LEFT: float = 0.05
const HIGH_GROUND_HOLD_MIN_DY: float = 3.2
const HIGH_GROUND_HOLD_MAX_RANGE: float = 42.0
const HIGH_GROUND_LEASH_RADIUS: float = 3.8
const HEAL_RETREAT_DURATION: float = 1.4
const DUO_AUTO_RESCUE_HP_RATIO: float = 0.45
const DUO_AUTO_RESCUE_MAX_DIST: float = 34.0
const ARMOR_BREAK_FOCUS_DURATION: float = 4.0
# Opening: under-geared bots loot first and only fight up close or when shot at
const LOOT_PHASE_SEC: float = 95.0
const LOOT_PHASE_SEC_BLITZ: float = 35.0
const LOOT_PHASE_SCAN_RANGE: float = 18.0
const LOOT_PHASE_CHEST_RANGE: float = 120.0
const UNDERGEARED_CHEST_RANGE: float = 60.0
const DEFAULT_CHEST_RANGE: float = 26.0
const LOOT_RETALIATE_SEC: float = 4.0
# Bot-vs-bot aim tightens after the opening so fights finish. Never applied against humans or their living partner's bot.
const BOT_DUEL_SPREAD_MULT: float = 0.38
const BOT_DUEL_CHICKEN_SPREAD_MULT: float = 0.25
const BOT_DUEL_RAMP_START_SEC: float = 60.0
const BOT_DUEL_RAMP_END_SEC: float = 110.0

var ai_state: String = "roam"
var current_combat_target: Combatant = null
var bot_boss_dodges: int = 0
var bot_2f_ascents_started: int = 0
var last_combat_2f_waypoint: Vector3 = Vector3.ZERO
var last_loot_ping_nav_waypoint: Vector3 = Vector3.ZERO
var _last_2f_ascent_key: String = ""
var _perch_2f_blacklist_until: Dictionary = {} # perch_key -> msec
var _climb_2f_stuck_timer: float = 0.0
var _guarded_forge: ForgeStation = null
var _guarded_forge_was_active: bool = false
var _forge_loot_collect_timer: float = 0.0

var _stuck_check_timer: float = 0.0
var _stuck_anchor_pos: Vector3 = Vector3.ZERO
var _stuck_anchor_init: bool = false
var _stuck_recover_timer: float = 0.0
var _stuck_escape_dir: Vector3 = Vector3.ZERO
var _stuck_consecutive_count: int = 0

# Round 150: escaping the storm must make progress. A shortcut that is not reached in time is dropped,
# and a bot pinned against a building walks around it instead of pushing into the wall until it dies.
const ROTATE_WALK_SPEED: float = 4.6
const STORM_PROGRESS_WINDOW: float = 3.0
const STORM_PROGRESS_MIN_M: float = 7.0
const STORM_SHORTCUT_TIMEOUT: float = 7.0
const STORM_SHORTCUT_BAN: float = 40.0
var _storm_check_t: float = -100.0
var _storm_check_dist: float = 0.0
var _storm_last_seen_t: float = -100.0
var _storm_fail_count: int = 0
var _storm_detour_until: float = -100.0
var _storm_detour_dir: Vector3 = Vector3.ZERO
var _storm_side: float = 1.0
var _storm_goal: Vector2 = Vector2.ZERO
var _storm_shortcut: String = ""
var _storm_shortcut_t: float = 0.0
var _storm_shortcut_ban: Dictionary = {}
var _storm_no_shortcut_until: float = -100.0
var _zone_route := PackedVector2Array()
var _zone_route_idx: int = 0
var _zone_route_t: float = -100.0
var _zone_exit_count: int = 0
var _zone_route_goal: Vector2 = Vector2.ZERO
var _zone_following: bool = false
var _doorway_steer_cd: float = 0.0
var _loot_target_key: String = ""
var _loot_target_blocked_time: float = 0.0
var _loot_target_best_dist: float = 999.0
var _ignored_loot_targets: Dictionary = {}

var _ai_timer: float = 0.0
var _strafe_sign: float = 1.0
var _roam_target: Vector3 = Vector3.ZERO
var _desired_dir: Vector3 = Vector3.ZERO
var _want_jump: bool = false
var _last_total_hp: float = 3000.0
var _evade_burst_timer: float = 0.0
var _last_celebrated_kills: int = 0
var _spot_callout_cd: float = 0.0
var _campfire_thanks_cd: float = 0.0
var _campfire_feast_linger_timer: float = 0.0
var _bot_fire_pause: float = 0.0
var _last_target_id: int = -1
var _target_acquire_delay: float = 0.0
var _strafe_hold_timer: float = 0.0
var _evade_react_cd: float = 0.0
var _in_combat_strafe: bool = false
var _smoke_veil_lost_timer: float = 0.0
var _last_dodged_telegraph_sig: String = ""
var _boss_dodge_sig_cd: float = 0.0
var _high_ground_anchor: Vector3 = Vector3.ZERO
var _high_ground_holding: bool = false
var _heal_retreat_timer: float = 0.0
var _heal_retreat_cd: float = 0.0
var _heal_retreat_dir: Vector3 = Vector3.ZERO
var _match_clock: float = 0.0  # own clock: the world's match clock stops when the local player is out
var _retaliate_timer: float = 0.0
var _focus_broken_target_id: int = -1
var _focus_broken_target_timer: float = 0.0
var last_tactical_ping_type: String = ""
var last_tactical_ping_pos: Vector3 = Vector3.ZERO
var _tactical_ping_timer: float = 0.0
var _rng := RandomNumberGenerator.new()
# Round 110 (Phase 6 Sprint 3): Staggered Far-Bot Physics Decimation (60Hz near human / duels, 20Hz at 65-140m, 15Hz >140m)
var _far_phys_accum: float = 0.0
var _far_phys_div: int = 1
var _far_phys_eval_cd: float = 0.0


func _ready() -> void:
	is_bot = true
	super._ready()
	_last_total_hp = hp + armor
	_rng.seed = entity_id * 997 + GameConfig.world_seed
	_strafe_sign = -1.0 if (_rng.randf() < 0.5) else 1.0
	_pick_new_roam_target()


func _update_far_bot_physics_div(delta: float) -> void:
	_far_phys_eval_cd -= delta
	if _far_phys_eval_cd > 0.0:
		return
	_far_phys_eval_cd = 0.25
	if GameConfig.match_mode == "duel_1v1" or life_state == LifeState.CHICKEN or is_gliding or is_ziplining or remount_combat_cd > 0.0 or not is_on_floor():
		_far_phys_div = 1
		return
	var min_dsq: float = INF
	if world_ref != null:
		if "local_player" in world_ref and is_instance_valid(world_ref.local_player):
			min_dsq = minf(min_dsq, global_position.distance_squared_to((world_ref.local_player as Node3D).global_position))
		if NetworkManager.is_networked and "combatants" in world_ref:
			for c_raw in world_ref.combatants.values():
				if c_raw is Combatant and is_instance_valid(c_raw) and not (c_raw as Combatant).is_bot:
					min_dsq = minf(min_dsq, global_position.distance_squared_to((c_raw as Node3D).global_position))
	if min_dsq < 4225.0: # < 65m: full 60Hz combat responsiveness
		_far_phys_div = 1
	elif min_dsq < 14400.0: # 65-120m: 20Hz staggered
		_far_phys_div = 3
	else: # > 120m: 12Hz staggered
		_far_phys_div = 5


func _physics_process(delta: float) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	_update_far_bot_physics_div(delta)
	if _far_phys_div > 1 and ((Engine.get_physics_frames() + maxi(0, entity_id)) % _far_phys_div) != 0:
		_far_phys_accum += delta
		return
	var eff_delta: float = minf(0.085, _far_phys_accum + delta)
	_far_phys_accum = 0.0
	delta = eff_delta
	_match_clock += delta
	if _retaliate_timer > 0.0:
		_retaliate_timer = maxf(0.0, _retaliate_timer - delta)
	if _evade_burst_timer > 0.0:
		_evade_burst_timer = maxf(0.0, _evade_burst_timer - delta)
	if _spot_callout_cd > 0.0:
		_spot_callout_cd = maxf(0.0, _spot_callout_cd - delta)
	if _campfire_thanks_cd > 0.0:
		_campfire_thanks_cd = maxf(0.0, _campfire_thanks_cd - delta)
	if ai_state == "campfire_feast" and camp_feast_timer <= 8.0:
		_campfire_feast_linger_timer += delta
	elif camp_feast_timer > 8.0 or ai_state != "campfire_feast":
		_campfire_feast_linger_timer = 0.0
	if _bot_fire_pause > 0.0:
		_bot_fire_pause = maxf(0.0, _bot_fire_pause - delta)
	if _target_acquire_delay > 0.0:
		_target_acquire_delay = maxf(0.0, _target_acquire_delay - delta)
	if _strafe_hold_timer > 0.0:
		_strafe_hold_timer = maxf(0.0, _strafe_hold_timer - delta)
	if _evade_react_cd > 0.0:
		_evade_react_cd = maxf(0.0, _evade_react_cd - delta)
	if _forge_loot_collect_timer > 0.0:
		_forge_loot_collect_timer = maxf(0.0, _forge_loot_collect_timer - delta)
	if _doorway_steer_cd > 0.0:
		_doorway_steer_cd = maxf(0.0, _doorway_steer_cd - delta)
	if _smoke_veil_lost_timer > 0.0:
		_smoke_veil_lost_timer = maxf(0.0, _smoke_veil_lost_timer - delta)
	if _boss_dodge_sig_cd > 0.0:
		_boss_dodge_sig_cd = maxf(0.0, _boss_dodge_sig_cd - delta)
		if _boss_dodge_sig_cd <= 0.0:
			_last_dodged_telegraph_sig = ""
	if _heal_retreat_timer > 0.0:
		_heal_retreat_timer = maxf(0.0, _heal_retreat_timer - delta)
	if _heal_retreat_cd > 0.0:
		_heal_retreat_cd = maxf(0.0, _heal_retreat_cd - delta)
	if _focus_broken_target_timer > 0.0:
		_focus_broken_target_timer = maxf(0.0, _focus_broken_target_timer - delta)
		if _focus_broken_target_timer <= 0.0:
			_focus_broken_target_id = -1
	if _tactical_ping_timer > 0.0:
		_tactical_ping_timer = maxf(0.0, _tactical_ping_timer - delta)
		if _tactical_ping_timer <= 0.0:
			last_tactical_ping_type = ""
	if not _loot_target_key.is_empty():
		_loot_target_blocked_time += delta
	if not _ignored_loot_targets.is_empty():
		for lk in _ignored_loot_targets.keys():
			var rem_l: float = float(_ignored_loot_targets[lk]) - delta
			if rem_l <= 0.0:
				_ignored_loot_targets.erase(lk)
			else:
				_ignored_loot_targets[lk] = rem_l
	if ai_state == "climb_2f_high_ground" and _stuck_consecutive_count >= 2 and not _last_2f_ascent_key.is_empty():
		_climb_2f_stuck_timer += delta
		if _climb_2f_stuck_timer >= 1.2:
			_perch_2f_blacklist_until[_last_2f_ascent_key] = Time.get_ticks_msec() + 14000
			_climb_2f_stuck_timer = 0.0
	else:
		_climb_2f_stuck_timer = 0.0
	if (not NetworkManager.is_networked) or multiplayer.is_server():
		_think(delta)
	super._physics_process(delta)


func _think(delta: float) -> void:
	_ai_timer -= delta
	_want_jump = false

	if _ai_timer <= 0.0:
		# Shots are only fired from a decision, so a far bot in a fight has to keep deciding at a combat pace
		var slow_think: bool = _far_phys_div >= 3 and not is_instance_valid(current_combat_target)
		_ai_timer = _rng.randf_range(0.80, 1.15) if slow_think else _rng.randf_range(0.28, 0.44)
		_evaluate_decision()
	elif life_state == LifeState.HUMAN and not is_gliding and not is_ziplining:
		var any_boss_tg: bool = (world_ref != null and ((not world_ref.has_method("has_active_boss_telegraphs")) or bool(world_ref.call("has_active_boss_telegraphs"))))
		if any_boss_tg and ai_state != "dodge_boss_aoe" and not _find_threatening_boss_telegraph().is_empty():
			_ai_timer = _rng.randf_range(0.20, 0.30)
			_evaluate_decision()
	if _zone_following and _stuck_recover_timer <= 0.0:
		# Steer along the route every frame: between two decisions a running bot covers 2-3 m, wider than a door
		var step_dir := _follow_zone_route(_zone_route_goal)
		if step_dir != Vector3.ZERO:
			_desired_dir = step_dir
	_update_stuck_recovery(delta)


func set_focus_broken_target(target_id: int, duration: float = ARMOR_BREAK_FOCUS_DURATION) -> void:
	_focus_broken_target_id = target_id
	_focus_broken_target_timer = maxf(0.0, duration)


func _collect_active_boss_telegraphs() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if world_ref == null:
		return result
	if world_ref.has_method("get_all_active_boss_telegraphs"):
		var raw_arr: Variant = world_ref.call("get_all_active_boss_telegraphs")
		if raw_arr is Array:
			for item_raw in raw_arr:
				if item_raw is Dictionary:
					result.append(item_raw as Dictionary)
		return result
	for wb_raw in _get_world_bosses_safe():
		if wb_raw is WorldBoss and is_instance_valid(wb_raw):
			var wb: WorldBoss = wb_raw as WorldBoss
			if wb.is_alive and wb.has_method("get_active_telegraph_info"):
				var info: Dictionary = wb.get_active_telegraph_info()
				if bool(info.get("active", false)):
					result.append(info)
	return result


func _find_threatening_boss_telegraph() -> Dictionary:
	if life_state != LifeState.HUMAN or world_ref == null:
		return {}
	var telegraphs: Array[Dictionary] = _collect_active_boss_telegraphs()
	if telegraphs.is_empty():
		return {}
	var best_tg: Dictionary = {}
	var best_score: float = 1e9
	for tg in telegraphs:
		if not bool(tg.get("active", false)):
			continue
		var time_left: float = float(tg.get("time_left", 0.0))
		if time_left <= BOSS_TELEGRAPH_MIN_TIME_LEFT:
			continue
		var tpos: Vector3 = tg.get("pos", Vector3.ZERO) as Vector3
		if absf(global_position.y - tpos.y) > 14.0:
			continue
		var rad: float = float(tg.get("radius", 0.0))
		if rad <= 0.0:
			continue
		var flat_dist: float = Vector2(global_position.x - tpos.x, global_position.z - tpos.z).length()
		if flat_dist < rad + BOSS_TELEGRAPH_DODGE_MARGIN:
			var urgency: float = time_left * 10.0 + flat_dist
			if urgency < best_score:
				best_score = urgency
				best_tg = tg
	return best_tg


func _try_dodge_boss_telegraph() -> bool:
	if life_state != LifeState.HUMAN:
		return false
	var tg: Dictionary = _find_threatening_boss_telegraph()
	if tg.is_empty():
		return false
	var tpos: Vector3 = tg.get("pos", Vector3.ZERO) as Vector3
	var tleft: float = float(tg.get("time_left", 0.0))
	var tvariant: String = String(tg.get("variant", "boss"))
	var away_xz: Vector3 = Vector3(global_position.x - tpos.x, 0.0, global_position.z - tpos.z)
	var escape_dir: Vector3 = Vector3.ZERO
	if away_xz.length_squared() > 0.0025:
		escape_dir = away_xz.normalized()
	else:
		var fallback_dir: Vector3 = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		escape_dir = fallback_dir.normalized() if fallback_dir.length_squared() > 0.01 else Vector3.FORWARD
	ai_state = "dodge_boss_aoe"
	_in_combat_strafe = false
	_high_ground_holding = false
	_desired_dir = escape_dir
	_visual_yaw = atan2(escape_dir.x, escape_dir.z)
	var sig: String = "%s:%.1f:%.1f" % [tvariant, tpos.x, tpos.z]
	if _last_dodged_telegraph_sig != sig or _boss_dodge_sig_cd <= 0.0:
		_last_dodged_telegraph_sig = sig
		_boss_dodge_sig_cd = maxf(tleft + 0.18, 1.25)
		bot_boss_dodges += 1
		if world_ref != null and "bot_boss_dodges_total" in world_ref:
			world_ref.set("bot_boss_dodges_total", int(world_ref.get("bot_boss_dodges_total")) + 1)
	if move_ab_cd <= 0.0 and not (class_id == "mage" and _soar_timer > 0.0):
		try_movement_ability(atan2(-escape_dir.x, -escape_dir.z), 0.0)
	return true


func _try_duo_auto_rescue() -> bool:
	if life_state != LifeState.HUMAN or not is_bot or world_ref == null:
		return false
	if not ("local_player" in world_ref):
		return false
	var lp_raw: Variant = world_ref.get("local_player")
	if not (lp_raw is Combatant) or not is_instance_valid(lp_raw):
		return false
	var lp: Combatant = lp_raw as Combatant
	if lp == self or lp.team_id != team_id or lp.life_state != LifeState.HUMAN:
		return false
	if lp.hp >= lp.max_hp * DUO_AUTO_RESCUE_HP_RATIO:
		return false
	if duo_resonance_cd > 0.0 or lp.duo_resonance_cd > 0.0:
		return false
	if global_position.distance_to(lp.global_position) > DUO_AUTO_RESCUE_MAX_DIST:
		return false
	if not world_ref.has_method("request_duo_synergy_resonance"):
		return false
	var triggered: bool = bool(world_ref.call("request_duo_synergy_resonance", self))
	if not triggered:
		return false
	if "duo_auto_rescues_total" in world_ref:
		world_ref.set("duo_auto_rescues_total", int(world_ref.get("duo_auto_rescues_total")) + 1)
	AudioManager.play_sfx("duo_auto_rescue_chime", -1.5)
	if "hud" in world_ref:
		var hud_node: Variant = world_ref.get("hud")
		if hud_node != null and is_instance_valid(hud_node):
			if hud_node.has_method("push_combat_popup"):
				hud_node.call("push_combat_popup", GameConfig.tr_keyed("🤝 Partner triggered Emergency Duo Resonance! (+250 HP/Armor)", "🤝 คู่หูเปิดประสานพลังช่วยฉุกเฉิน! (+250 HP/เกราะ)"), Color(1.0, 0.86, 0.52))
			if hud_node.has_method("push_kill_feed"):
				hud_node.call("push_kill_feed", GameConfig.tr_keyed("%s: 🤝 Partner triggered Emergency Duo Resonance! (+250 HP/Armor)", "%s: 🤝 คู่หูเปิดประสานพลังช่วยฉุกเฉิน! (+250 HP/เกราะ)") % display_name, Color(1.0, 0.84, 0.48))
	return true


func _compute_heal_retreat_dir(threat: Combatant) -> Vector3:
	var away_dir: Vector3 = Vector3.ZERO
	if is_instance_valid(threat):
		var away: Vector3 = global_position - threat.global_position
		away.y = 0.0
		if away.length_squared() > 0.01:
			away_dir = away.normalized()
	if away_dir.length_squared() < 0.01:
		var fallback: Vector3 = Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw))
		away_dir = fallback.normalized() if fallback.length_squared() > 0.01 else Vector3.BACK
	var side_dir: Vector3 = Vector3(-away_dir.z, 0.0, away_dir.x) * _strafe_sign
	var retreat_dir: Vector3 = (away_dir * 0.82 + side_dir * 0.57).normalized()
	if world_ref != null and world_ref.has_method("get_storm_center") and world_ref.has_method("get_storm_radius"):
		var sc: Vector2 = world_ref.call("get_storm_center")
		var sr: float = float(world_ref.call("get_storm_radius"))
		var to_sc: Vector2 = sc - Vector2(global_position.x, global_position.z)
		if to_sc.length() > maxf(0.0, sr - 18.0) and to_sc.length_squared() > 0.01:
			var safe_in: Vector3 = Vector3(to_sc.x, 0.0, to_sc.y).normalized()
			retreat_dir = (retreat_dir * 0.45 + safe_in * 0.85).normalized()
	return retreat_dir


func _find_combat_threat_for_retreat(explicit_threat: Combatant = null) -> Combatant:
	if is_instance_valid(explicit_threat) and explicit_threat.life_state != LifeState.ELIMINATED and explicit_threat.team_id != team_id:
		return explicit_threat
	if is_instance_valid(current_combat_target) and current_combat_target.life_state != LifeState.ELIMINATED and current_combat_target.team_id != team_id:
		if current_combat_target.life_state != LifeState.CHICKEN:
			return current_combat_target
	if _last_attacker_id > 0 and world_ref != null and "combatants" in world_ref:
		var cdict: Variant = world_ref.get("combatants")
		if cdict is Dictionary:
			var atk_raw: Variant = (cdict as Dictionary).get(_last_attacker_id, null)
			if atk_raw is Combatant and is_instance_valid(atk_raw):
				var atk_c: Combatant = atk_raw as Combatant
				if atk_c.team_id != team_id and atk_c.life_state != LifeState.ELIMINATED and global_position.distance_to(atk_c.global_position) <= 52.0:
					return atk_c
	if world_ref != null and world_ref.has_method("find_nearest_enemy"):
		var nearest_raw: Variant = world_ref.call("find_nearest_enemy", self, 46.0)
		if nearest_raw is Combatant and is_instance_valid(nearest_raw):
			var nearest_c: Combatant = nearest_raw as Combatant
			if nearest_c.life_state != LifeState.CHICKEN:
				return nearest_c
	return null


func _try_tactical_heal_retreat(threat: Combatant = null) -> bool:
	if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
		_heal_retreat_timer = 0.0
		return false
	if is_gliding or is_ziplining:
		_heal_retreat_timer = 0.0
		return false
	var still_hurt: bool = (hp < max_hp * 0.75) or (armor < max_armor * 0.50)
	if not still_hurt:
		_heal_retreat_timer = 0.0
		return false
	var eff_threat: Combatant = _find_combat_threat_for_retreat(threat)
	var continuing_retreat: bool = (_heal_retreat_timer > 0.0) or (potion_channel_left > 0.0 and is_instance_valid(eff_threat))
	if continuing_retreat:
		if life_state == LifeState.MOUNTED:
			try_toggle_mount(false)
		ai_state = "heal_retreat"
		_in_combat_strafe = false
		_high_ground_holding = false
		if _heal_retreat_dir.length_squared() < 0.01 or is_instance_valid(eff_threat):
			_heal_retreat_dir = _compute_heal_retreat_dir(eff_threat)
		_desired_dir = _heal_retreat_dir
		if potion_channel_left <= 0.0 and potion_use_cd <= 0.0:
			if hp < max_hp * 0.55 and _can_start_potion(true):
				try_use_potion(true)
			elif armor < max_armor * 0.65 and _can_start_potion(false):
				try_use_potion(false)
			elif _can_start_potion(true):
				try_use_potion(true)
		return true

	if _heal_retreat_cd > 0.0 or not is_instance_valid(eff_threat):
		return false
	var critical_state: bool = (hp < max_hp * 0.40) or (armor <= 0.0 and hp < max_hp * 0.55)
	if not critical_state:
		return false
	var has_usable_hp: bool = (hp_potions > 0 and hp < max_hp)
	var has_usable_armor: bool = (armor_potions > 0 and armor < max_armor)
	var can_free_campfire: bool = (hp < max_hp * 0.45 and campfire_charges > 0 and campfire_cooldown <= 0.0)
	if not (has_usable_hp or has_usable_armor or can_free_campfire):
		return false

	if life_state == LifeState.MOUNTED:
		try_toggle_mount(false)
	if can_free_campfire:
		try_deploy_campfire()
	if has_usable_hp and (hp < max_hp * 0.45 or not has_usable_armor) and _can_start_potion(true):
		try_use_potion(true)
	elif has_usable_armor and _can_start_potion(false):
		try_use_potion(false)
	elif has_usable_hp and _can_start_potion(true):
		try_use_potion(true)

	_heal_retreat_dir = _compute_heal_retreat_dir(eff_threat)
	_heal_retreat_timer = HEAL_RETREAT_DURATION
	_heal_retreat_cd = 5.0
	ai_state = "heal_retreat"
	_in_combat_strafe = false
	_high_ground_holding = false
	_desired_dir = _heal_retreat_dir
	return true


func _should_hold_high_ground(target: Combatant) -> bool:
	if life_state != LifeState.HUMAN and life_state != LifeState.MOUNTED:
		return false
	if is_gliding or is_ziplining:
		return false
	if not is_instance_valid(target) or target.life_state == LifeState.ELIMINATED:
		return false
	if (global_position.y - target.global_position.y) < HIGH_GROUND_HOLD_MIN_DY:
		return false
	if global_position.distance_to(target.global_position) > HIGH_GROUND_HOLD_MAX_RANGE:
		return false
	var los_target_pt: Vector3 = target.global_position + Vector3(0.0, 0.55 if target.life_state == LifeState.CHICKEN else 1.20, 0.0)
	return has_clear_los_to(los_target_pt)


func _is_perch_step_safe(step_dir: Vector3, step_dist: float = 1.35) -> bool:
	var flat_dir: Vector3 = Vector3(step_dir.x, 0.0, step_dir.z)
	if flat_dir.length_squared() < 0.001:
		return true
	flat_dir = flat_dir.normalized()
	var cand_pos: Vector3 = global_position + flat_dir * step_dist
	if _high_ground_holding:
		var leash_dist: float = Vector2(cand_pos.x - _high_ground_anchor.x, cand_pos.z - _high_ground_anchor.z).length()
		if leash_dist > HIGH_GROUND_LEASH_RADIUS:
			return false
	var w3d: World3D = get_world_3d() if is_inside_tree() else null
	if w3d != null and w3d.direct_space_state != null:
		var probe_top: Vector3 = cand_pos + Vector3(0.0, 0.90, 0.0)
		var probe_bot: Vector3 = cand_pos + Vector3(0.0, -1.35, 0.0)
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(probe_top, probe_bot, 1)
		q.exclude = [get_rid()]
		q.collide_with_areas = false
		q.collide_with_bodies = true
		var hit: Dictionary = w3d.direct_space_state.intersect_ray(q)
		if not hit.is_empty():
			return true
	var th: float = TerrainMath.get_height(cand_pos.x, cand_pos.z)
	return th >= global_position.y - 1.35


func is_recovering_from_stuck() -> bool:
	return _stuck_recover_timer > 0.0


func is_guarding_forge() -> bool:
	if not is_instance_valid(_guarded_forge):
		return false
	return (_guarded_forge.is_forging and _guarded_forge.active_owner_team == team_id) or _forge_loot_collect_timer > 0.0


func has_clear_los_to(target_pos: Vector3) -> bool:
	var w3d := get_world_3d()
	if w3d == null or w3d.direct_space_state == null:
		return true
	var eye_h := 0.65 if life_state == LifeState.CHICKEN else (1.95 if life_state == LifeState.MOUNTED else 1.45)
	var eye_pos := global_position + Vector3(0.0, eye_h, 0.0)
	if eye_pos.distance_squared_to(target_pos) <= 1.0:
		return true
	var q := PhysicsRayQueryParameters3D.create(eye_pos, target_pos, 1)
	q.exclude = [get_rid()]
	q.collide_with_areas = false
	q.collide_with_bodies = true
	var hit: Dictionary = w3d.direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return true
	var col_obj: Object = hit.get("collider")
	if col_obj is Combatant or col_obj is WorldBoss or col_obj is ManaBarrel:
		return true
	var hit_pt: Vector3 = hit.get("position", eye_pos)
	if hit_pt.distance_squared_to(target_pos) <= 0.85 * 0.85:
		return true
	return false


func _has_low_overhead_ceiling() -> bool:
	var w3d := get_world_3d()
	if w3d == null or w3d.direct_space_state == null:
		return false
	var q := PhysicsRayQueryParameters3D.create(global_position + Vector3(0.0, 1.10, 0.0), global_position + Vector3(0.0, 2.25, 0.0), 1)
	q.exclude = [get_rid()]
	q.collide_with_areas = false
	q.collide_with_bodies = true
	return not w3d.direct_space_state.intersect_ray(q).is_empty()


func _find_open_doorway_escape_dir(pref_dir: Vector3, probe_dist: float = 6.5) -> Vector3:
	var d_flat := Vector3(pref_dir.x, 0.0, pref_dir.z)
	if d_flat.length_squared() < 0.001:
		d_flat = Vector3(1.0, 0.0, 0.0)
	else:
		d_flat = d_flat.normalized()
	var side := Vector3(-d_flat.z, 0.0, d_flat.x) * _strafe_sign
	var fallback := (side * 0.86 + d_flat * 0.34).normalized()
	var w3d := get_world_3d()
	if w3d == null or w3d.direct_space_state == null:
		return fallback
	var space := w3d.direct_space_state
	var origin := global_position + Vector3(0.0, 0.95, 0.0)
	var angles_deg := [30.0, -30.0, 60.0, -60.0, 90.0, -90.0, 120.0, -120.0, 150.0, -150.0, 180.0, 0.0]
	var best_dir := fallback
	var best_score := -1e9
	var found_blocked := false
	for ang_d in angles_deg:
		var cand := d_flat.rotated(Vector3.UP, deg_to_rad(float(ang_d) * _strafe_sign)).normalized()
		var q := PhysicsRayQueryParameters3D.create(origin, origin + cand * probe_dist, 1)
		q.exclude = [get_rid()]
		q.collide_with_areas = false
		q.collide_with_bodies = true
		var hit: Dictionary = space.intersect_ray(q)
		var clearance := probe_dist
		if not hit.is_empty():
			found_blocked = true
			clearance = origin.distance_to(hit["position"] as Vector3)
		var align := cand.dot(d_flat)
		# If repeatedly stuck in an interior alcove, prefer backing straight out the open doorway behind us!
		var align_weight := -1.45 if _stuck_consecutive_count >= 2 else 0.75
		var score := clearance + align * align_weight + (0.25 if cand.dot(side) > 0.0 else 0.0)
		if score > best_score:
			best_score = score
			best_dir = cand
	return best_dir if found_blocked else fallback


func _update_stuck_recovery(delta: float) -> void:
	if life_state == LifeState.ELIMINATED or is_gliding or is_ziplining:
		_stuck_recover_timer = 0.0
		_stuck_check_timer = 0.0
		_stuck_consecutive_count = 0
		_stuck_anchor_pos = global_position
		_stuck_anchor_init = true
		return
	if _stuck_recover_timer > 0.0:
		_stuck_recover_timer = maxf(0.0, _stuck_recover_timer - delta)
		if _stuck_escape_dir.length_squared() > 0.01:
			_desired_dir = _stuck_escape_dir
		if _stuck_recover_timer <= 0.0:
			_stuck_anchor_pos = global_position
			_stuck_anchor_init = true
			_stuck_check_timer = 0.0
		return
	if _desired_dir.length_squared() <= 0.04:
		_stuck_check_timer = 0.0
		_stuck_consecutive_count = 0
		_stuck_anchor_pos = global_position
		_stuck_anchor_init = true
		return
	# Proactive doorway/wall-jamb steering inside Enterable Hero Buildings so bots thread open doorways cleanly!
	if is_on_wall() and _doorway_steer_cd <= 0.0:
		var wn := get_wall_normal()
		var wn_flat := Vector3(wn.x, 0.0, wn.z)
		var d_chk := Vector3(_desired_dir.x, 0.0, _desired_dir.z).normalized()
		if wn_flat.length_squared() > 0.01 and d_chk.dot(wn_flat.normalized()) < -0.32:
			_desired_dir = _find_open_doorway_escape_dir(d_chk, 5.5)
			_doorway_steer_cd = 0.28
	if not _stuck_anchor_init:
		_stuck_anchor_pos = global_position
		_stuck_anchor_init = true
		_stuck_check_timer = 0.0
		return
	_stuck_check_timer += delta
	if _stuck_check_timer >= STUCK_CHECK_WINDOW:
		var moved_h := Vector2(global_position.x - _stuck_anchor_pos.x, global_position.z - _stuck_anchor_pos.z).length()
		if moved_h < STUCK_MIN_PROGRESS_M:
			_stuck_consecutive_count += 1
			_strafe_sign *= -1.0
			var d_flat := Vector3(_desired_dir.x, 0.0, _desired_dir.z).normalized()
			var probe_r := 8.5 if _stuck_consecutive_count >= 2 else 6.5
			_stuck_escape_dir = _find_open_doorway_escape_dir(d_flat, probe_r)
			_desired_dir = _stuck_escape_dir
			if not _has_low_overhead_ceiling():
				_want_jump = true
			_stuck_recover_timer = 0.95 if _stuck_consecutive_count >= 2 else 0.55
			if _stuck_consecutive_count >= 2 and ai_state == "roam":
				var esc_p := global_position + _stuck_escape_dir * 12.0
				_roam_target = Vector3(esc_p.x, TerrainMath.get_height(esc_p.x, esc_p.z), esc_p.z)
		else:
			_stuck_consecutive_count = 0
		_stuck_anchor_pos = global_position
		_stuck_check_timer = 0.0


func get_bot_behavior_profile() -> Dictionary:
	return GameConfig.get_bot_difficulty_preset()


func get_combat_ability_element() -> String:
	match class_id:
		"mage":
			return "ember"
		"hunter", "assassin":
			return "gale"
		"warrior":
			if forge_ember_rush_pyro_ready or active_scroll_id == "flame_scroll":
				return "ember"
			if has_empowered_strike() and not empowered_strike_element.is_empty():
				return empowered_strike_element
			return ""
	return ""


func should_fire_combat_q_for_prime(target_primed: String) -> bool:
	if target_primed.is_empty():
		return true
	var prof: Dictionary = get_bot_behavior_profile()
	if not bool(prof.get("check_element_mismatch", true)):
		return true
	var q_elem: String = get_combat_ability_element()
	if not q_elem.is_empty() and q_elem == target_primed:
		return false
	return true


func try_evaluate_tactical_special(target: Combatant, horiz_dist: float, under_fire: bool, force_roll: bool = false) -> bool:
	if life_state != LifeState.HUMAN or tactical_f_cd > 0.0 or not is_instance_valid(target):
		return false
	var prof: Dictionary = get_bot_behavior_profile()
	if not bool(prof.get("use_tactical_f", false)):
		return false
	var trigger_ok: bool = false
	match class_id:
		"warrior":
			trigger_ok = (horiz_dist <= 5.8) or (under_fire and hp < max_hp * 0.78)
		"mage":
			trigger_ok = (horiz_dist <= 7.8)
		"hunter":
			trigger_ok = is_target_veiled_by_smoke(target) or (horiz_dist >= 16.0 and scout_flare_timer <= 0.0)
		"assassin":
			trigger_ok = under_fire or hp < max_hp * 0.72 or horiz_dist <= 11.5
	if not trigger_ok:
		return false
	var f_chance: float = 1.0 if force_roll else float(prof.get("tactical_f_chance", 0.45))
	if _rng.randf() <= f_chance:
		return try_use_tactical_special()
	return false


func is_target_veiled_by_smoke(target: Combatant) -> bool:
	return is_instance_valid(target) and target.has_method("is_in_smoke_veil") and bool(target.call("is_in_smoke_veil"))


func get_aim_spread_for_target(target: Combatant) -> float:
	if not is_instance_valid(target):
		return 1.5
	var dist := global_position.distance_to(target.global_position)
	var horiz_vel := Vector3(target.velocity.x, 0.0, target.velocity.z)
	var diff_spread := float(GameConfig.get_bot_difficulty_preset().get("spread_mult", 1.0))
	var base_spread := 1.20 if (get_weapon_class() == "assassin" or get_weapon_class() == "hunter") else 1.50
	var dist_spread := clampf(dist * 0.032, 0.0, 1.45)
	var move_spread := 0.48 if horiz_vel.length() > 3.2 else 0.0
	var spread := (base_spread + dist_spread + move_spread) * diff_spread * get_bot_duel_spread_mult(target)
	# Round 55: Assassin [F] Smoke Veil heavily degrades bot accuracy!
	if is_target_veiled_by_smoke(target):
		spread *= 2.65
	return spread


## 0 = normal aim, 1 = full bot-vs-bot aim. Stays 0 against humans, for a living human's partner bot, and in duels.
func get_bot_duel_focus(target: Combatant) -> float:
	if not (target is BotController) or GameConfig.match_mode == "duel_1v1":
		return 0.0
	if _has_human_teammate() or (target as BotController)._has_human_teammate():
		return 0.0
	if target.life_state == LifeState.CHICKEN:
		return 1.0  # a downed bot gets finished at any point of the match
	var pace: float = LOOT_PHASE_SEC_BLITZ / LOOT_PHASE_SEC if GameConfig.match_pace == "blitz" else 1.0
	return clampf(inverse_lerp(BOT_DUEL_RAMP_START_SEC * pace, BOT_DUEL_RAMP_END_SEC * pace, _match_clock), 0.0, 1.0)


func get_bot_duel_spread_mult(target: Combatant) -> float:
	var focus: float = get_bot_duel_focus(target)
	if focus <= 0.0:
		return 1.0
	return lerpf(1.0, BOT_DUEL_CHICKEN_SPREAD_MULT if target.life_state == LifeState.CHICKEN else BOT_DUEL_SPREAD_MULT, focus)


func _find_nearby_enemy_chicken(max_range: float = EXECUTE_CHICKEN_RANGE) -> Combatant:
	if world_ref == null or not ("combatants" in world_ref):
		return null
	var best: Combatant = null
	var best_d2 := max_range * max_range
	for c_raw in world_ref.combatants.values():
		var c := c_raw as Combatant
		if not is_instance_valid(c) or c == self or c.team_id == team_id:
			continue
		if c.life_state != LifeState.CHICKEN:
			continue
		var d2 := global_position.distance_squared_to(c.global_position)
		if d2 <= best_d2:
			best_d2 = d2
			best = c
	return best


func get_preferred_safe_center() -> Vector2:
	if world_ref != null and world_ref.has_method("get_team_storm_forecast"):
		var fc: Dictionary = world_ref.call("get_team_storm_forecast", team_id)
		if bool(fc.get("valid", false)):
			return fc.get("center", Vector2.ZERO) as Vector2
	if world_ref != null and ("storm_zone" in world_ref) and world_ref.storm_zone != null:
		return world_ref.storm_zone.next_center
	return world_ref.call("get_storm_center") if (world_ref != null and world_ref.has_method("get_storm_center")) else Vector2.ZERO


func _evaluate_decision() -> void:
	if world_ref == null:
		return
	if is_movement_locked_by_duel_countdown():
		_desired_dir = Vector3.ZERO
		_want_jump = false
		_in_combat_strafe = false
		current_combat_target = null
		ai_state = "duel_countdown"
		return
	_in_combat_strafe = false
	current_combat_target = null
	_zone_following = false

	if is_ziplining:
		ai_state = "ziplining"
		return

	var storm_center: Vector2 = world_ref.call("get_storm_center") if world_ref.has_method("get_storm_center") else Vector2.ZERO
	var storm_rad: float = float(world_ref.call("get_storm_radius")) if world_ref.has_method("get_storm_radius") else 150.0
	var dist_to_center := Vector2(global_position.x, global_position.z).distance_to(storm_center)

	# Round 80 Modularity Wave 1: 4 focused domain evaluators preserving exact priority ordering!
	if _eval_macro_rotation_decision(storm_center, storm_rad, dist_to_center, true):
		return
	if _eval_duo_support_decision(storm_center, storm_rad, true):
		return
	if _eval_combat_decision(storm_center, storm_rad):
		return
	if _eval_duo_support_decision(storm_center, storm_rad, false):
		return
	if _eval_macro_rotation_decision(storm_center, storm_rad, dist_to_center, false):
		return
	if _eval_loot_forge_decision(storm_center, storm_rad):
		return

	# 7c. Allied Duo Bot Partner (Player Duo OR Enemy Duo Wingman): stay cohesive & escort alive teammate!
	if world_ref.has_method("get_alive_teammate"):
		var ally: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id)
		if is_instance_valid(ally):
			var ally_storm_d := Vector2(ally.global_position.x, ally.global_position.z).distance_to(storm_center)
			var to_ally := ally.global_position - global_position
			var ally_dist := Vector2(to_ally.x, to_ally.z).length()
			var should_shadow_tight := (not ally.is_bot) or (entity_id > ally.entity_id)
			if ally_storm_d < storm_rad - 4.0 and should_shadow_tight:
				var ally_above_2f: bool = (ally.global_position.y - global_position.y) > 1.65
				if ally_dist > 14.0 or ally_above_2f:
					ai_state = "duo_escort"
					var esc_wp_7c: Vector3 = _get_stair_nav_waypoint(ally.global_position)
					var to_wp_7c: Vector3 = esc_wp_7c - global_position
					var h_wp_7c := Vector3(to_wp_7c.x, 0.0, to_wp_7c.z)
					_desired_dir = h_wp_7c.normalized() if h_wp_7c.length_squared() > 0.04 else Vector3(to_ally.x, 0.0, to_ally.z).normalized()
					if not ally_above_2f:
						_try_mount_or_spur_for_travel(ally_dist, 34.0)
					elif life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					return
				elif ally_dist <= 14.0 and (not ally.is_bot):
					ai_state = "duo_escort"
					if life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					_desired_dir = Vector3(-to_ally.z, 0.0, to_ally.x).normalized() * 0.28 if ally_dist > 6.5 else Vector3.ZERO
					return

	# 8. Roam toward Storm-Safe POI / next safe zone
	ai_state = "roam"
	var safe_roam_lim := maxf(0.0, storm_rad * STORM_ROAM_CLAMP_RATIO)
	var roam_storm_d := Vector2(_roam_target.x, _roam_target.z).distance_to(storm_center)
	var to_roam := _roam_target - global_position
	if Vector2(to_roam.x, to_roam.z).length() < 8.0 or roam_storm_d > safe_roam_lim + 2.0:
		_pick_new_roam_target()
		to_roam = _roam_target - global_position

	var roam_dist: float = Vector2(to_roam.x, to_roam.z).length()
	_desired_dir = Vector3(to_roam.x, 0.0, to_roam.z).normalized() if roam_dist > 0.2 else Vector3.ZERO
	if life_state == LifeState.MOUNTED and roam_dist > 25.0 and mount_spur_cd <= 0.0:
		try_mount_gallop_spur()
	elif roam_dist > 48.0 and life_state == LifeState.HUMAN and _rng.randf() < 0.25:
		try_toggle_mount(true)


## True when a bot outside the next circle has just enough time left to walk there before the storm closes.
func _should_rotate_early() -> bool:
	if world_ref == null or not ("storm_zone" in world_ref) or world_ref.storm_zone == null or GameConfig.match_pace == "explore":
		return false
	var sz: Object = world_ref.storm_zone
	var phases: Array = sz.active_phases
	var idx: int = int(sz.phase_idx)
	if idx < 0 or idx >= phases.size():
		return false
	var gap: float = Vector2(global_position.x, global_position.z).distance_to(sz.next_center) - float(sz.next_radius)
	if gap <= 0.0:
		return false
	var left: float = float(sz.timer_left) + (0.0 if bool(sz.is_shrinking) else float(phases[idx]["shrink"]))
	return left < gap / ROTATE_WALK_SPEED + 14.0


func _sim_now() -> float:
	return float(Engine.get_physics_frames()) / float(Engine.physics_ticks_per_second)


func _storm_shortcut_ok(key: String) -> bool:
	return _sim_now() >= maxf(float(_storm_shortcut_ban.get(key, -1.0)), _storm_no_shortcut_until)


## A pad behind the bot sends it back and forth between the pad and its landing spot.
func _is_on_the_way(spot: Vector3, to_safe: Vector3) -> bool:
	var to_spot := Vector3(spot.x - global_position.x, 0.0, spot.z - global_position.z)
	return to_spot.length() < 5.0 or to_spot.normalized().dot(to_safe) > 0.35


func _use_storm_shortcut(key: String) -> void:
	var now := _sim_now()
	if _storm_shortcut != key:
		_storm_shortcut = key
		_storm_shortcut_t = now
	elif now - _storm_shortcut_t > STORM_SHORTCUT_TIMEOUT:
		_storm_shortcut_ban[key] = now + STORM_SHORTCUT_BAN
		_storm_shortcut = ""


## Returns the direction to walk around whatever blocks the way to the zone, or ZERO while the direct way works.
func _get_storm_detour(to_safe: Vector3, goal: Vector2) -> Vector3:
	var now := _sim_now()
	var dist_to_center: float = goal.distance_to(Vector2(global_position.x, global_position.z))
	if now - _storm_last_seen_t > 4.0 or goal.distance_to(_storm_goal) > 1.0:
		_storm_goal = goal
		_storm_check_t = now
		_storm_check_dist = dist_to_center
		_storm_fail_count = 0
		_storm_detour_until = -100.0
		_storm_shortcut = ""
		_zone_route.clear()
		_zone_route_t = -100.0
	_storm_last_seen_t = now
	if now < _storm_detour_until:
		if is_on_wall():
			_storm_detour_dir = _probe_storm_detour(to_safe)
		return _storm_detour_dir
	if _storm_detour_until > _storm_check_t:
		_storm_check_t = now
		_storm_check_dist = dist_to_center
	# The way out of a building may lead away from the zone; allow it a little time
	if _is_leaving_building() and now - _zone_route_t < 9.0:
		_storm_check_t = now
		_storm_check_dist = dist_to_center
		return Vector3.ZERO
	if now - _storm_check_t < STORM_PROGRESS_WINDOW:
		return Vector3.ZERO
	var progressed: bool = _storm_check_dist - dist_to_center >= STORM_PROGRESS_MIN_M
	_storm_check_t = now
	_storm_check_dist = dist_to_center
	if progressed:
		_storm_fail_count = 0
		return Vector3.ZERO
	_storm_fail_count += 1
	if not _storm_shortcut.is_empty():
		_storm_shortcut_ban[_storm_shortcut] = now + STORM_SHORTCUT_BAN
		_storm_shortcut = ""
	_storm_no_shortcut_until = now + 12.0
	_zone_route.clear()
	_zone_route_t = -100.0
	# First answer to being blocked: a fresh route on the walking map. Feeling along the wall is the backup.
	if _storm_fail_count % 2 == 1 and _follow_zone_route(goal) != Vector3.ZERO:
		return Vector3.ZERO
	if _storm_fail_count % 4 == 0:
		_storm_side *= -1.0
	_storm_detour_until = now + minf(1.6 + 0.9 * float(_storm_fail_count), 6.0)
	_storm_detour_dir = _probe_storm_detour(to_safe)
	return _storm_detour_dir


func _is_leaving_building() -> bool:
	return _zone_route_idx < _zone_exit_count and _zone_route_idx < _zone_route.size()


## Direction along the walking-map route to the goal, or ZERO when there is no route.
func _follow_zone_route(goal: Vector2) -> Vector3:
	if world_ref == null or not ("zone_route_grid" in world_ref) or not is_instance_valid(world_ref.zone_route_grid):
		return Vector3.ZERO
	var now := _sim_now()
	var here := Vector2(global_position.x, global_position.z)
	var off_route: bool = _zone_route_idx < _zone_route.size() and here.distance_to(_zone_route[_zone_route_idx]) > 14.0
	if (_zone_route.is_empty() or off_route or _zone_route_idx >= _zone_route.size()) and now - _zone_route_t > 1.5:
		var fresh: Dictionary = world_ref.zone_route_grid.get_route(global_position, goal)
		if not fresh.is_empty():
			_zone_route = fresh["points"]
			_zone_exit_count = int(fresh["exit_count"])
			_zone_route_idx = 0
			_zone_route_t = now
			_zone_route_goal = goal
	while _zone_route_idx < _zone_route.size() and here.distance_to(_zone_route[_zone_route_idx]) < (0.7 if _zone_route_idx < _zone_exit_count else 3.4):
		_zone_route_idx += 1
	if _zone_route_idx >= _zone_route.size():
		return Vector3.ZERO
	_zone_following = true
	var to_pt: Vector2 = _zone_route[_zone_route_idx] - here
	return Vector3(to_pt.x, 0.0, to_pt.y).normalized()


## First open heading on one side of the blocked line; the side stays the same so the bot follows the wall to its end.
func _probe_storm_detour(to_safe: Vector3) -> Vector3:
	var w3d := get_world_3d()
	var best := to_safe.rotated(Vector3.UP, deg_to_rad(90.0) * _storm_side)
	if w3d == null or w3d.direct_space_state == null:
		return best
	var need: float = 12.0
	var best_clear: float = -1.0
	for ang in [45.0, 70.0, 95.0, 120.0, 150.0, 180.0]:
		var cand := to_safe.rotated(Vector3.UP, deg_to_rad(ang) * _storm_side).normalized()
		var clear: float = need
		for hgt in [0.55, 1.5]:
			var from := global_position + Vector3(0.0, hgt, 0.0)
			var q := PhysicsRayQueryParameters3D.create(from, from + cand * need + Vector3(0.0, 1.2, 0.0), 1)
			q.exclude = [get_rid()]
			var hit: Dictionary = w3d.direct_space_state.intersect_ray(q)
			if not hit.is_empty() and (hit["normal"] as Vector3).y < 0.65:
				clear = minf(clear, from.distance_to(hit["position"] as Vector3))
		if clear >= need - 0.1:
			return cand
		if clear > best_clear:
			best_clear = clear
			best = cand
	return best


func _eval_macro_rotation_decision(storm_center: Vector2, storm_rad: float, dist_to_center: float, survival_pass: bool = true) -> bool:
	if world_ref == null:
		return false
	if survival_pass:
		# 1. If chickened, evade smartly (storm-safe, Duo ally rescue pull, serpentine juke & clutch dash)!
		if life_state == LifeState.CHICKEN:
			ai_state = "flee_chicken"
			if _strafe_hold_timer <= 0.0:
				_strafe_sign *= -1.0
				_strafe_hold_timer = _rng.randf_range(0.65, 1.25)
			var threat: Combatant = world_ref.call("find_nearest_enemy", self, 50.0)
			var ally_chk: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id) if world_ref.has_method("get_alive_teammate") else null
			var threat_dist: float = global_position.distance_to(threat.global_position) if is_instance_valid(threat) else 999.0
			_desired_dir = compute_chicken_escape_dir(threat, ally_chk, storm_center, storm_rad)
			if is_instance_valid(threat):
				if threat_dist <= 4.2 and chicken_egg_cd <= 0.0:
					try_chicken_egg_bomb()
				if threat_dist < 2.2 and chicken_peck_cd <= 0.0 and _rng.randf() < 0.50:
					var to_th := threat.global_position - global_position
					to_th.y = 0.0
					if to_th.length_squared() > 0.001:
						_visual_yaw = atan2(to_th.x, to_th.z)
					try_chicken_peck()
				elif (threat_dist <= 18.0 or chicken_timer <= 2.0) and chicken_dash_cd <= 0.0:
					try_movement_ability(atan2(-_desired_dir.x, -_desired_dir.z), 0.0)
				elif _rng.randf() < 0.25:
					_want_jump = true
			elif _rng.randf() < 0.25:
				_want_jump = true
			return true

		# 1b. Wave 3 Wind Glider Handling: gracefully steer if launched by Watchtower Updraft & stow cleanly for combat/landing!
		var ground_y_bot := maxf(TerrainMath.get_height(global_position.x, global_position.z), GameConfig.WATER_LEVEL)
		var height_above_g := global_position.y - ground_y_bot
		if is_gliding:
			if life_state != LifeState.HUMAN:
				try_toggle_glider(false)
			elif dist_to_center > maxf(0.0, storm_rad - 12.0):
				ai_state = "storm_escape"
				var pref_c_g: Vector2 = get_preferred_safe_center()
				var to_safe_g := Vector3(pref_c_g.x - global_position.x, 0.0, pref_c_g.y - global_position.z)
				_desired_dir = to_safe_g.normalized() if to_safe_g.length_squared() > 0.001 else Vector3.FORWARD
				return true
			else:
				var low_foe: Combatant = world_ref.call("find_nearest_enemy", self, 24.0)
				if is_instance_valid(low_foe) and height_above_g < 6.8:
					try_toggle_glider(false)
				elif height_above_g <= 2.3 and velocity.y <= 0.0 and _glider_updraft_grace <= 0.0:
					try_toggle_glider(false)
				else:
					ai_state = "gliding"
					var g_dest := _roam_target
					if world_ref.has_method("get_alive_teammate"):
						var g_mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id)
						if is_instance_valid(g_mate) and global_position.distance_to(g_mate.global_position) > 24.0:
							g_dest = g_mate.global_position
					var to_gd := g_dest - global_position
					var to_gd_flat := Vector3(to_gd.x, 0.0, to_gd.z)
					if to_gd_flat.length_squared() < 16.0:
						_pick_new_roam_target()
						to_gd_flat = Vector3(_roam_target.x - global_position.x, 0.0, _roam_target.z - global_position.z)
					_desired_dir = to_gd_flat.normalized() if to_gd_flat.length_squared() > 0.04 else Vector3(sin(_visual_yaw), 0.0, cos(_visual_yaw)).normalized()
					return true
		elif life_state == LifeState.HUMAN and velocity.y < -7.5 and can_deploy_glider():
			if try_toggle_glider(true):
				ai_state = "gliding"
				var to_sf := Vector3(storm_center.x - global_position.x, 0.0, storm_center.y - global_position.z)
				_desired_dir = to_sf.normalized() if to_sf.length_squared() > 0.01 else Vector3.FORWARD
				return true

		# 1c. Boss Telegraph Dodge Reflex (highest HUMAN survival priority — escape glowing Molten Slam / Frost Nova / Solar Flare rings immediately!)
		if _try_dodge_boss_telegraph():
			return true

		# 2. If outside safe zone, check Sky-Cable Zipline, paired Arcane Waystone warp shortcut, Jump Pad or Wind Gate, mount horse & sprint in!
		var storm_margin_ai: float = float(get_realm_mutator_ai_profile().get("storm_margin", 12.0))
		if dist_to_center > maxf(0.0, storm_rad - storm_margin_ai):
			ai_state = "storm_escape"
			var pref_c: Vector2 = get_preferred_safe_center()
			var to_safe := Vector3(pref_c.x - global_position.x, 0.0, pref_c.y - global_position.z)
			to_safe = to_safe.normalized() if to_safe.length_squared() > 0.001 else Vector3.FORWARD
			var storm_rune_act: String = pick_storm_escape_rune_action(dist_to_center, storm_rad)
			if not storm_rune_act.is_empty():
				_visual_yaw = atan2(to_safe.x, to_safe.z)
				try_rune_ability()
				if storm_rune_act == "gale_wind_surge":
					_desired_dir = to_safe
					return true
			var storm_pot_act: String = pick_storm_survival_potion(dist_to_center, storm_rad)
			if storm_pot_act == "hp":
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				try_use_potion(true)
			elif storm_pot_act == "armor":
				try_use_potion(false)
			var detour := _get_storm_detour(to_safe, pref_c)
			var grid: Node = world_ref.zone_route_grid if "zone_route_grid" in world_ref else null
			if detour == Vector3.ZERO and is_instance_valid(grid) and grid.ready_to_use and not grid.is_open(Vector2(global_position.x, global_position.z)):
				# Indoors: find the door first, on foot, before any shortcut
				var exit_dir := _follow_zone_route(pref_c)
				if exit_dir != Vector3.ZERO:
					_desired_dir = exit_dir
					if life_state == LifeState.MOUNTED and _is_leaving_building():
						try_toggle_mount(false)
					return true
			if detour != Vector3.ZERO:
				_desired_dir = detour
				if _storm_fail_count >= 2 and _storm_fail_count % 3 == 2 and life_state == LifeState.HUMAN and move_ab_cd <= 0.0:
					try_movement_ability(atan2(-detour.x, -detour.z), 0.35)
				return true
			if zipline_cd <= 0.0 and _storm_shortcut_ok("zip") and world_ref.world_builder != null and "zipline_routes" in world_ref.world_builder:
				var best_zip_idx: int = -1
				var best_zip_fwd: bool = true
				var best_zip_target: Vector3 = Vector3.ZERO
				var best_zip_d: float = 34.0
				for zi in range(world_ref.world_builder.zipline_routes.size()):
					var zrt: Dictionary = world_ref.world_builder.zipline_routes[zi]
					var ta: Vector3 = zrt.get("tower_a_pos", Vector3.ZERO)
					var tb: Vector3 = zrt.get("tower_b_pos", Vector3.ZERO)
					var d_ta: float = Vector2(global_position.x - ta.x, global_position.z - ta.z).length()
					var d_tb: float = Vector2(global_position.x - tb.x, global_position.z - tb.z).length()
					var tb_to_c: float = Vector2(tb.x, tb.z).distance_to(storm_center)
					var ta_to_c: float = Vector2(ta.x, ta.z).distance_to(storm_center)
					if d_ta < best_zip_d and tb_to_c < dist_to_center - 30.0:
						best_zip_d = d_ta
						best_zip_idx = zi
						best_zip_fwd = true
						best_zip_target = ta
					if d_tb < best_zip_d and ta_to_c < dist_to_center - 30.0:
						best_zip_d = d_tb
						best_zip_idx = zi
						best_zip_fwd = false
						best_zip_target = tb
				if best_zip_idx >= 0:
					if best_zip_d <= ZIPLINE_BOARD_RADIUS:
						if try_start_zipline(best_zip_idx, best_zip_fwd):
							ai_state = "ziplining"
							return true
					else:
						var to_z := best_zip_target - global_position
						_desired_dir = Vector3(to_z.x, 0.0, to_z.z).normalized()
						_use_storm_shortcut("zip")
						return true
			if _storm_shortcut_ok("bus") and world_ref.has_method("find_escape_catbus_stop"):
				var esc_bus: Node3D = world_ref.call("find_escape_catbus_stop", global_position, storm_center, storm_rad) as Node3D
				if is_instance_valid(esc_bus):
					_use_storm_shortcut("bus")
					var to_bus: Vector3 = esc_bus.global_position - global_position
					if Vector2(to_bus.x, to_bus.z).length() <= 6.2 and world_ref.has_method("try_ride_catbus_express"):
						world_ref.call("try_ride_catbus_express", self, true)
					else:
						_desired_dir = Vector3(to_bus.x, 0.0, to_bus.z).normalized()
					return true
			if _storm_shortcut_ok("tp") and world_ref.has_method("find_escape_teleporter"):
				var esc_tp: TeleporterPad = world_ref.call("find_escape_teleporter", entity_id, global_position, storm_center, storm_rad)
				if is_instance_valid(esc_tp):
					_use_storm_shortcut("tp")
					var to_tp := esc_tp.global_position - global_position
					_desired_dir = Vector3(to_tp.x, 0.0, to_tp.z).normalized()
					return true
			if _storm_shortcut_ok("pad") and world_ref.has_method("find_nearest_jump_pad"):
				var pad: JumpPad = world_ref.call("find_nearest_jump_pad", global_position, 42.0)
				if is_instance_valid(pad) and pad.launch_dir.normalized().dot(to_safe) > 0.35 and _is_on_the_way(pad.global_position, to_safe):
					_use_storm_shortcut("pad")
					var to_pad := pad.global_position - global_position
					_desired_dir = Vector3(to_pad.x, 0.0, to_pad.z).normalized()
					return true
			if _storm_shortcut_ok("sail") and world_ref.world_builder != null and "sun_sail_pads" in world_ref.world_builder and not world_ref.world_builder.sun_sail_pads.is_empty():
				var sail_cd: float = float(world_ref._sun_sail_cds.get(entity_id, 0.0)) if ("_sun_sail_cds" in world_ref) else 0.0
				if sail_cd <= 0.0:
					var best_sail_pos: Vector3 = Vector3.ZERO
					var best_sail_d: float = 46.0
					for spad_raw in world_ref.world_builder.sun_sail_pads:
						var spad: Dictionary = spad_raw
						var sp_pos: Vector3 = spad.get("pos", Vector3.ZERO)
						var sp_dir: Vector3 = spad.get("dir", Vector3.FORWARD)
						var d_sp: float = Vector2(sp_pos.x - global_position.x, sp_pos.z - global_position.z).length()
						if d_sp < best_sail_d and Vector3(sp_dir.x, 0.0, sp_dir.z).normalized().dot(to_safe) > 0.30:
							best_sail_d = d_sp
							best_sail_pos = sp_pos
					if best_sail_d < 46.0:
						_use_storm_shortcut("sail")
						if best_sail_d <= 7.0 and life_state == LifeState.MOUNTED:
							try_toggle_mount(false)
						var to_sp := best_sail_pos - global_position
						_desired_dir = Vector3(to_sp.x, 0.0, to_sp.z).normalized()
						return true
			if gale_haste_timer <= 0.0 and _storm_shortcut_ok("gate") and world_ref.has_method("find_nearest_wind_gate"):
				var wg: WindGate = world_ref.call("find_nearest_wind_gate", global_position, 48.0)
				if is_instance_valid(wg):
					var to_wg := wg.global_position - global_position
					if Vector3(to_wg.x, 0.0, to_wg.z).normalized().dot(to_safe) > 0.60:
						_use_storm_shortcut("gate")
						_desired_dir = Vector3(to_wg.x, 0.0, to_wg.z).normalized()
						return true
			var route_dir := _follow_zone_route(pref_c)
			_desired_dir = route_dir if route_dir != Vector3.ZERO else to_safe
			if life_state == LifeState.MOUNTED and mount_spur_cd <= 0.0:
				try_mount_gallop_spur()
			elif move_ab_cd <= 0.0 and dist_to_center > storm_rad + 6.0 and life_state == LifeState.HUMAN:
				try_movement_ability(atan2(-to_safe.x, -to_safe.z), 0.15)
			elif dist_to_center > storm_rad + 12.0 and life_state == LifeState.HUMAN:
				try_toggle_mount(true)
			return true
		return false

	if _should_rotate_early():
		ai_state = "zone_rotate"
		var goal_c: Vector2 = get_preferred_safe_center()
		var to_goal := Vector3(goal_c.x - global_position.x, 0.0, goal_c.y - global_position.z).normalized()
		var detour_r := _get_storm_detour(to_goal, goal_c)
		var route_r := _follow_zone_route(goal_c) if detour_r == Vector3.ZERO else detour_r
		_desired_dir = route_r if route_r != Vector3.ZERO else to_goal
		_try_mount_or_spur_for_travel(goal_c.distance_to(Vector2(global_position.x, global_position.z)), 60.0)
		return true

	# Macro World Objectives Pass: Spirit Express, Tidal Treasure, Moon-Parcel, Regional Shrines, World Bosses, Goblin, Starfall, Realm Events!
	if should_intercept_spirit_express():
		var tr_nd: Node3D = world_ref.world_builder.spirit_express_train_node as Node3D
		var to_tr := tr_nd.global_position - global_position
		var tr_dist := Vector2(to_tr.x, to_tr.z).length()
		if tr_dist <= 7.5 and world_ref.has_method("try_claim_spirit_express_ticket"):
			world_ref.call("try_claim_spirit_express_ticket", self)
		else:
			_desired_dir = Vector3(to_tr.x, 0.0, to_tr.z).normalized()
			_try_mount_or_spur_for_travel(tr_dist, 26.0)
			return true

	if should_hunt_tidal_treasure():
		var tt_nd: Node3D = world_ref.world_builder.tidal_treasure_node as Node3D
		var to_tt := tt_nd.global_position - global_position
		var tt_dist := Vector2(to_tt.x, to_tt.z).length()
		if tt_dist <= 6.5 and world_ref.has_method("try_claim_tidal_treasure"):
			world_ref.call("try_claim_tidal_treasure", self)
		else:
			_desired_dir = Vector3(to_tt.x, 0.0, to_tt.z).normalized()
			_try_mount_or_spur_for_travel(tt_dist, 26.0)
			return true

	if should_claim_moon_parcel():
		var mp_nd: Node3D = world_ref.world_builder.moon_parcel_node as Node3D
		var to_mp := mp_nd.global_position - global_position
		var mp_dist := Vector2(to_mp.x, to_mp.z).length()
		if mp_dist <= 6.2 and world_ref.has_method("try_claim_moon_parcel"):
			world_ref.call("try_claim_moon_parcel", self)
		else:
			_desired_dir = Vector3(to_mp.x, 0.0, to_mp.z).normalized()
			_try_mount_or_spur_for_travel(mp_dist, 22.0)
			return true
	if world_ref.has_method("get_regional_shrine_nodes") and island_blessing_timer <= 0.0:
		var best_sh_id := ""
		var best_sh_nd: Node3D = null
		var best_sh_d := REGIONAL_SHRINE_DETOUR_MAX
		for sh_info in world_ref.call("get_regional_shrine_nodes"):
			var sid := String(sh_info.get("id", ""))
			if not should_visit_regional_shrine(sid):
				continue
			var sh_nd: Node3D = sh_info.get("node") as Node3D
			if is_instance_valid(sh_nd):
				var sd := global_position.distance_to(sh_nd.global_position)
				if sd <= best_sh_d:
					best_sh_d = sd
					best_sh_id = sid
					best_sh_nd = sh_nd
		if is_instance_valid(best_sh_nd) and not best_sh_id.is_empty():
			var to_sh := best_sh_nd.global_position - global_position
			var sh_dist := Vector2(to_sh.x, to_sh.z).length()
			if sh_dist <= 9.5 and world_ref.has_method("try_claim_regional_shrine"):
				world_ref.call("try_claim_regional_shrine", self, best_sh_id)
			else:
				_desired_dir = Vector3(to_sh.x, 0.0, to_sh.z).normalized()
				_try_mount_or_spur_for_travel(sh_dist, 28.0)
				return true

	# Out-of-combat joyful Ghibli victory cheer right after earning a fresh elimination!
	if kills > _last_celebrated_kills:
		_last_celebrated_kills = kills
		if life_state == LifeState.HUMAN and _emote_cd <= 0.0:
			try_emote()

	# 4a-boss. Challenge nearest alive World Boss when no rival player is closer
	var boss_cands: Array = []
	for wb_raw in _get_world_bosses_safe():
		if wb_raw is Node3D and is_instance_valid(wb_raw) and bool(wb_raw.get("is_alive")) and may_challenge_boss(wb_raw as Node3D):
			boss_cands.append(wb_raw)
	var chosen_wb: Node3D = null
	var best_wb_d: float = 999.0
	var best_wb_score: float = -1e9
	for wb_raw in boss_cands:
		var wb_c: Node3D = wb_raw as Node3D
		var wb_center_dist: float = Vector2(wb_c.global_position.x, wb_c.global_position.z).distance_to(storm_center)
		var wb_d: float = global_position.distance_to(wb_c.global_position)
		var max_r: float = evaluate_boss_contest_range(wb_c)
		if wb_center_dist < storm_rad - 10.0 and wb_d <= max_r:
			var hp_r: float = float(wb_c.get("hp")) / maxf(1.0, float(wb_c.get("max_hp"))) if ("hp" in wb_c and "max_hp" in wb_c) else 1.0
			var sc_wb: float = (1.0 - hp_r) * 28.0 - wb_d * 0.55
			if sc_wb > best_wb_score:
				best_wb_score = sc_wb
				best_wb_d = wb_d
				chosen_wb = wb_c
	if is_instance_valid(chosen_wb):
		var c_hp_r: float = float(chosen_wb.get("hp")) / maxf(1.0, float(chosen_wb.get("max_hp"))) if ("hp" in chosen_wb and "max_hp" in chosen_wb) else 1.0
		var c_ph: int = int(chosen_wb.get("phase")) if ("phase" in chosen_wb) else 1
		ai_state = "contest_boss_mvp" if (c_hp_r < 0.70 or c_ph >= 2) else "boss_fight"
		var to_wb: Vector3 = chosen_wb.global_position - global_position
		var wb_fwd: Vector3 = Vector3(to_wb.x, 0.0, to_wb.z).normalized() if Vector2(to_wb.x, to_wb.z).length_squared() > 0.01 else Vector3.FORWARD
		var wb_right: Vector3 = Vector3(-wb_fwd.z, 0.0, wb_fwd.x)
		if best_wb_d > 26.0:
			_desired_dir = wb_fwd
			_try_mount_or_spur_for_travel(best_wb_d, 26.0)
			return true
		if life_state == LifeState.MOUNTED:
			try_toggle_mount(false)
		_desired_dir = (wb_right * _strafe_sign * 0.82 - wb_fwd * (0.45 if best_wb_d < 10.0 else -0.35)).normalized()
		var wb_aim: Vector3 = resolve_boss_aim_point(chosen_wb)
		if has_clear_los_to(wb_aim):
			if potion_channel_left <= 0.0:
				if overcharge >= OVERCHARGE_MAX - 0.01 and life_state == LifeState.HUMAN:
					try_overcharge_ultimate(wb_aim)
				elif combat_ab_cd <= 0.0 and _rng.randf() < 0.35:
					try_combat_ability(wb_aim)
				elif fire_cd <= 0.0:
					try_primary_fire(wb_aim)
		else:
			_desired_dir = (wb_fwd * 0.65 + wb_right * _strafe_sign * 0.75).normalized()
		return true

	# 4a-goblin. Chase & shoot active Scurrying Soot-Sprite Gold Carrier when nearby and safe!
	if "soot_goblin_active" in world_ref and bool(world_ref.get("soot_goblin_active")) and "soot_goblin_node" in world_ref:
		var gob_nd: Node3D = world_ref.get("soot_goblin_node") as Node3D
		if is_instance_valid(gob_nd):
			var gob_p: Vector3 = gob_nd.global_position
			var gob_storm_d: float = Vector2(gob_p.x, gob_p.z).distance_to(storm_center)
			var gob_d: float = global_position.distance_to(gob_p)
			if gob_storm_d < storm_rad - 8.0 and gob_d <= evaluate_world_event_contest_range("soot_goblin"):
				ai_state = "hunt_goblin"
				var to_gob: Vector3 = gob_p - global_position
				var gob_fwd: Vector3 = Vector3(to_gob.x, 0.0, to_gob.z).normalized() if Vector2(to_gob.x, to_gob.z).length_squared() > 0.01 else Vector3.FORWARD
				_desired_dir = gob_fwd
				if gob_d > 24.0:
					_try_mount_or_spur_for_travel(gob_d, 24.0)
				else:
					if life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					var gob_aim: Vector3 = gob_p + Vector3(0.0, 0.72, 0.0)
					if has_clear_los_to(gob_aim):
						if potion_channel_left <= 0.0:
							if combat_ab_cd <= 0.0 and _rng.randf() < 0.30:
								try_combat_ability(gob_aim)
							elif fire_cd <= 0.0:
								try_primary_fire(gob_aim)
				return true

	# 4a-starfall. Approach & harvest nearby unharvested Konpeito Starfall Crystals when safe!
	if "starfall_crystals" in world_ref and not world_ref.starfall_crystals.is_empty():
		var best_sc_id: int = -1
		var best_sc_pos: Vector3 = Vector3.ZERO
		var best_sc_d: float = evaluate_world_event_contest_range("starfall") + 0.01
		for sc_raw in world_ref.starfall_crystals:
			var sc: Dictionary = sc_raw
			if bool(sc.get("harvested", false)):
				continue
			var sc_pos: Vector3 = sc.get("pos", Vector3.ZERO)
			var sc_storm_d: float = Vector2(sc_pos.x, sc_pos.z).distance_to(storm_center)
			if sc_storm_d >= storm_rad - 6.0:
				continue
			var d_sc: float = Vector2(sc_pos.x - global_position.x, sc_pos.z - global_position.z).length()
			if d_sc < best_sc_d:
				best_sc_d = d_sc
				best_sc_id = int(sc.get("id", -1))
				best_sc_pos = sc_pos
		if best_sc_id >= 0:
			ai_state = "harvest_starfall"
			if best_sc_d <= 3.8:
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				if world_ref.has_method("try_harvest_starfall_crystal"):
					world_ref.call("try_harvest_starfall_crystal", self, best_sc_id)
				return true
			else:
				var to_sc := best_sc_pos - global_position
				_desired_dir = Vector3(to_sc.x, 0.0, to_sc.z).normalized()
				_try_mount_or_spur_for_travel(best_sc_d, 22.0)
				return true

	# 4a-event. Contest active Dynamic Realm Events (Starfall Meteor Cores & Cursed Golden Vaults) in safe zone
	if world_ref.has_method("find_nearest_realm_event"):
		var rev: RealmEventNode = world_ref.call("find_nearest_realm_event", global_position, 85.0)
		if is_instance_valid(rev) and not rev.is_claimed:
			var rev_center_dist := Vector2(rev.global_position.x, rev.global_position.z).distance_to(storm_center)
			if rev_center_dist < storm_rad - 8.0:
				var to_rev := rev.global_position - global_position
				var rev_dist := Vector2(to_rev.x, to_rev.z).length()
				if rev_dist <= 3.8:
					if life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					if not rev.is_unlocking and world_ref.has_method("request_interact"):
						world_ref.call("request_interact", entity_id, rev)
					else:
						var r_fwd := Vector3(to_rev.x, 0.0, to_rev.z).normalized() if rev_dist > 0.2 else Vector3.FORWARD
						_desired_dir = Vector3(-r_fwd.z, 0.0, r_fwd.x) * _strafe_sign
					return true
				else:
					_desired_dir = Vector3(to_rev.x, 0.0, to_rev.z).normalized()
					_try_mount_or_spur_for_travel(rev_dist, 28.0)
					return true
	return false


func _eval_duo_support_decision(storm_center: Vector2, storm_rad: float, pre_combat_pass: bool = true) -> bool:
	if world_ref == null:
		return false
	if not pre_combat_pass:
		# 4a-duo. Bot AI 2.0 Duo Escort Priority: stay within <= 28m of living teammate (tightened to 16m during Duo Resonance!) ABOVE regional shrine & landmark detours!
		if world_ref.has_method("get_alive_teammate"):
			var escort_ally: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id)
			if is_instance_valid(escort_ally):
				var ally_storm_d := Vector2(escort_ally.global_position.x, escort_ally.global_position.z).distance_to(storm_center)
				var to_esc := escort_ally.global_position - global_position
				var esc_dist := Vector2(to_esc.x, to_esc.z).length()
				var max_escort_r: float = 16.0 if (duo_resonance_timer > 0.0 and not escort_ally.is_bot) else DUO_ESCORT_RANGE
				var esc_above_2f: bool = (escort_ally.global_position.y - global_position.y) > 1.65
				if ally_storm_d < storm_rad - 4.0 and (esc_dist > max_escort_r or esc_above_2f):
					ai_state = "duo_escort"
					var esc_wp_4a: Vector3 = _get_stair_nav_waypoint(escort_ally.global_position)
					var to_wp_4a: Vector3 = esc_wp_4a - global_position
					var h_wp_4a := Vector3(to_wp_4a.x, 0.0, to_wp_4a.z)
					_desired_dir = h_wp_4a.normalized() if h_wp_4a.length_squared() > 0.04 else Vector3(to_esc.x, 0.0, to_esc.z).normalized()
					if not esc_above_2f:
						_try_mount_or_spur_for_travel(esc_dist, 34.0)
					elif life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					return true
		return false

	# 2c. Proactive Duo-Bot Partner Auto-Rescue Resonance when player drops below 45% HP within 34m!
	_try_duo_auto_rescue()

	# 2d. Smart In-Combat Cover-Retreat & Campfire Healing instead of facetanking while drinking potions!
	if _try_tactical_heal_retreat():
		return true

	# 3. Drink potion if hurt and safe, rally to nearby ally Campfire, deploy tactical campfire, or seek Arcane Blessing Shrine!
	if hp < max_hp * 0.5 and hp_potions > 0:
		try_use_potion(true)
	elif armor < max_armor * 0.4 and armor_potions > 0:
		try_use_potion(false)
	elif (hp < max_hp * 0.78 or armor < max_armor * 0.60) and "active_campfires" in world_ref:
		var best_cf: Node3D = null
		var best_cf_d := 34.0
		for cf in world_ref.active_campfires:
			if is_instance_valid(cf) and "owner_team" in cf and int(cf.owner_team) == team_id:
				var cfd := global_position.distance_to(cf.global_position)
				var cf_storm := Vector2(cf.global_position.x, cf.global_position.z).distance_to(storm_center)
				if cfd < best_cf_d and cf_storm < storm_rad - 6.0:
					best_cf_d = cfd
					best_cf = cf
		if is_instance_valid(best_cf):
			if best_cf_d > 4.6:
				var to_cf := best_cf.global_position - global_position
				_desired_dir = Vector3(to_cf.x, 0.0, to_cf.z).normalized()
				return true
			elif _campfire_thanks_cd <= 0.0 and life_state == LifeState.HUMAN:
				_campfire_thanks_cd = 18.0
				try_emote("thanks")
			if camp_feast_timer <= 8.0 and _campfire_feast_linger_timer < 2.8 and best_cf_d <= 4.6:
				var cf_threat: Combatant = world_ref.call("find_nearest_enemy", self, 22.0)
				if not is_instance_valid(cf_threat):
					ai_state = "campfire_feast"
					if life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					_desired_dir = Vector3.ZERO
					return true
	var cf_ally_hurt := false
	if world_ref.has_method("get_alive_teammate"):
		var cf_mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id) as Combatant
		if is_instance_valid(cf_mate) and cf_mate.life_state == LifeState.HUMAN and cf_mate.hp < cf_mate.max_hp * 0.55 and global_position.distance_to(cf_mate.global_position) <= 9.0:
			cf_ally_hurt = true
	if (hp < max_hp * 0.62 or cf_ally_hurt) and Vector2(global_position.x - storm_center.x, global_position.z - storm_center.y).length() < maxf(4.0, storm_rad - 6.0) and campfire_cooldown <= 0.0 and (campfire_charges > 0 or shards >= 35):
		try_deploy_campfire()
	elif hp < max_hp * 0.68 and world_ref.has_method("find_nearest_shrine"):
		var sh: ArcaneShrine = world_ref.call("find_nearest_shrine", global_position, 36.0)
		if is_instance_valid(sh):
			var to_sh := sh.global_position - global_position
			_desired_dir = Vector3(to_sh.x, 0.0, to_sh.z).normalized()
			return true
	elif hp < max_hp * 0.72 and world_ref.world_builder != null and is_instance_valid(world_ref.world_builder.onsen_pool_node):
		var onsen_nd: Node3D = world_ref.world_builder.onsen_pool_node as Node3D
		var op_pos: Vector3 = onsen_nd.global_position
		var op_d: float = global_position.distance_to(op_pos)
		var op_storm: float = Vector2(op_pos.x, op_pos.z).distance_to(storm_center)
		if op_d < 38.0 and op_d > 3.6 and op_storm < storm_rad - 6.0:
			var to_op: Vector3 = op_pos - global_position
			_desired_dir = Vector3(to_op.x, 0.0, to_op.z).normalized()
			return true

	# 3a. Heroic Duo Partner Bot: auto-toss emergency healing potion when alive teammate drops below 50% HP!
	if world_ref.has_method("get_alive_teammate") and world_ref.has_method("try_toss_duo_potion"):
		var wounded_ally: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id)
		if is_instance_valid(wounded_ally) and wounded_ally.life_state == LifeState.HUMAN and wounded_ally.hp < wounded_ally.max_hp * 0.50:
			if global_position.distance_to(wounded_ally.global_position) <= 34.0:
				world_ref.call("try_toss_duo_potion", self, wounded_ally)

	# 3b. Heroic Duo Bot Partner (Player Duo OR Enemy Duo Squad!): prioritize Forge Phoenix Revive if teammate was eliminated!
	var active_rev_fg := _find_active_team_revive_forge()
	if not (is_instance_valid(_guarded_forge) and _guarded_forge.is_forging and _guarded_forge.active_owner_team == team_id):
		if is_instance_valid(active_rev_fg) and Vector2(active_rev_fg.global_position.x, active_rev_fg.global_position.z).distance_to(storm_center) < storm_rad - 4.0:
			_guarded_forge = active_rev_fg
			_guarded_forge_was_active = true
			_forge_loot_collect_timer = 0.0
	var guarding_active_team_forge: bool = is_instance_valid(_guarded_forge) and _guarded_forge.is_forging and _guarded_forge.active_owner_team == team_id
	if not guarding_active_team_forge and not is_instance_valid(active_rev_fg) and world_ref.has_method("has_eliminated_teammate") and bool(world_ref.call("has_eliminated_teammate", team_id)) and shards >= 50 and world_ref.has_method("find_nearest_forge"):
		var rforge: ForgeStation = world_ref.call("find_nearest_forge", global_position, 260.0)
		if is_instance_valid(rforge):
			var rf_dist_center := Vector2(rforge.global_position.x, rforge.global_position.z).distance_to(storm_center)
			if rf_dist_center < storm_rad - 6.0:
				ai_state = "revive_ally"
				var to_rf := rforge.global_position - global_position
				var rf_dist := Vector2(to_rf.x, to_rf.z).length()
				if rf_dist < 4.0:
					if life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					if world_ref.has_method("_start_forge_craft_authority"):
						world_ref.call("_start_forge_craft_authority", rforge.forge_id, entity_id, "resurrect")
						if rforge.is_forging and rforge.active_owner_team == team_id:
							_guarded_forge = rforge
							_guarded_forge_was_active = true
							_forge_loot_collect_timer = 0.0
					return true
				else:
					_desired_dir = Vector3(to_rf.x, 0.0, to_rf.z).normalized()
					_try_mount_or_spur_for_travel(rf_dist, 28.0)
					return true

	# 3b-guard. Bot AI 2.0: Guard active Forge within 14m until craft finishes and loot is collected!
	if is_instance_valid(_guarded_forge):
		var gf_storm_d := Vector2(_guarded_forge.global_position.x, _guarded_forge.global_position.z).distance_to(storm_center)
		if gf_storm_d > storm_rad - 4.0:
			_guarded_forge = null
			_guarded_forge_was_active = false
			_forge_loot_collect_timer = 0.0
		elif _guarded_forge.is_forging and _guarded_forge.active_owner_team == team_id:
			_guarded_forge_was_active = true
			ai_state = "guarding_forge"
			var to_gf_stoke := _guarded_forge.global_position - global_position
			var gf_stoke_dist := Vector2(to_gf_stoke.x, to_gf_stoke.z).length()
			if _guarded_forge.has_method("can_stoke_bellows") and bool(_guarded_forge.call("can_stoke_bellows", entity_id, team_id)) and gf_stoke_dist <= 5.2 and world_ref.has_method("request_forge_stoke"):
				world_ref.call("request_forge_stoke", self, _guarded_forge)
			var cur_total_g := hp + armor
			var under_fire_g := cur_total_g < _last_total_hp - 35.0
			_last_total_hp = cur_total_g
			if under_fire_g and _evade_react_cd <= 0.0:
				_evade_burst_timer = 0.85
				_evade_react_cd = 4.5
				_strafe_sign *= -1.0
				_strafe_hold_timer = _rng.randf_range(1.1, 1.8)
			var g_chicken := _find_nearby_enemy_chicken(minf(EXECUTE_CHICKEN_RANGE, FORGE_GUARD_RADIUS + 8.0))
			var g_target: Combatant = g_chicken if is_instance_valid(g_chicken) else world_ref.call("find_nearest_enemy", self, 38.0)
			if is_instance_valid(g_target):
				_evaluate_combat_engagement(g_target, is_instance_valid(g_chicken), under_fire_g, _guarded_forge.global_position, FORGE_GUARD_RADIUS)
				return true
			var to_gf := _guarded_forge.global_position - global_position
			var gf_dist := Vector2(to_gf.x, to_gf.z).length()
			if gf_dist > FORGE_GUARD_RADIUS - 2.0:
				_desired_dir = Vector3(to_gf.x, 0.0, to_gf.z).normalized()
			elif gf_dist < 4.0:
				_desired_dir = -Vector3(to_gf.x, 0.0, to_gf.z).normalized() if gf_dist > 0.25 else Vector3(1.0, 0.0, 0.0)
			else:
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				var gf_fwd := Vector3(to_gf.x, 0.0, to_gf.z).normalized()
				_desired_dir = Vector3(-gf_fwd.z, 0.0, gf_fwd.x) * _strafe_sign
			return true
		else:
			if _guarded_forge_was_active:
				_guarded_forge_was_active = false
				_forge_loot_collect_timer = 4.5
			if _forge_loot_collect_timer > 0.0:
				ai_state = "guarding_forge"
				if world_ref.has_method("find_nearest_pickup"):
					var fp: LootPickup = world_ref.call("find_nearest_pickup", _guarded_forge.global_position, FORGE_GUARD_RADIUS)
					if is_instance_valid(fp):
						var want_f := _should_pickup_or_disenchant(fp)
						if want_f > 0:
							var to_fp := fp.global_position - global_position
							if Vector2(to_fp.x, to_fp.z).length() < 3.4:
								if want_f == 1 and world_ref.has_method("request_interact"):
									world_ref.call("request_interact", entity_id, fp)
								elif want_f == 2 and world_ref.has_method("request_disenchant"):
									world_ref.call("request_disenchant", entity_id, fp)
							else:
								_desired_dir = Vector3(to_fp.x, 0.0, to_fp.z).normalized()
							return true
				_guarded_forge = null
				_forge_loot_collect_timer = 0.0
			else:
				_guarded_forge = null
	else:
		_guarded_forge = null
		_guarded_forge_was_active = false
		_forge_loot_collect_timer = 0.0

	# 3b-shards. Duo-Bot Revive Shard Farming: when teammate is eliminated and bot has < 50 Shards, salvage nearby drops or seek shards/loot/chests <= 65m!
	if _try_farm_revive_shards(storm_center, storm_rad):
		return true
	return false


## True while this bot should gear up before looking for fights. Never for a human's partner bot or in duels.
func is_in_loot_phase() -> bool:
	if weapon_rarity >= 2 or GameConfig.match_mode == "duel_1v1" or GameConfig.match_pace == "explore":
		return false
	if _match_clock >= (LOOT_PHASE_SEC_BLITZ if GameConfig.match_pace == "blitz" else LOOT_PHASE_SEC):
		return false
	return not _has_human_teammate()


## Bots leave the World Bosses alone during the opening, so a player has time to reach one: they used to solo
## the starting bosses within seconds. Once a human has damaged a boss it is open to everyone.
func may_challenge_boss(boss: Node3D) -> bool:
	if _match_clock >= (LOOT_PHASE_SEC_BLITZ if GameConfig.match_pace == "blitz" else LOOT_PHASE_SEC):
		return true
	if GameConfig.match_pace == "explore" or _has_human_teammate():
		return true
	if world_ref == null or not ("combatants" in world_ref) or not ("team_damage" in boss):
		return false
	var dmg_by_team: Dictionary = boss.get("team_damage") as Dictionary
	for c_raw in world_ref.combatants.values():
		if is_instance_valid(c_raw) and not (c_raw as Combatant).is_bot and float(dmg_by_team.get((c_raw as Combatant).team_id, 0.0)) > 0.0:
			return true
	return false


func _has_human_teammate() -> bool:
	if world_ref == null or not world_ref.has_method("get_alive_teammate"):
		return false
	var mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id) as Combatant
	return is_instance_valid(mate) and not mate.is_bot


## How far to look for a chest: across the area early on, further than usual while under-geared, close by once geared.
func get_chest_search_range() -> float:
	if _has_human_teammate():
		return DEFAULT_CHEST_RANGE
	if shards >= int(get_realm_mutator_ai_profile().get("forge_shard_min", 80)) and weapon_rarity < 3:
		return DEFAULT_CHEST_RANGE  # rich enough to craft: head for a forge instead
	if is_in_loot_phase():
		return LOOT_PHASE_CHEST_RANGE
	return UNDERGEARED_CHEST_RANGE if weapon_rarity < 2 else DEFAULT_CHEST_RANGE


func _eval_combat_decision(storm_center: Vector2, storm_rad: float) -> bool:
	if world_ref == null:
		return false
	var dist_to_center := Vector2(global_position.x, global_position.z).distance_to(storm_center)
	# Detect sudden incoming damage to trigger calm reactive sidestep (no bunny-hop spam)
	var cur_total := hp + armor
	var under_fire := cur_total < _last_total_hp - 35.0
	_last_total_hp = cur_total
	if under_fire:
		_retaliate_timer = LOOT_RETALIATE_SEC
	if under_fire and _evade_react_cd <= 0.0:
		_evade_burst_timer = 0.85
		_evade_react_cd = 4.5
		_strafe_sign *= -1.0
		_strafe_hold_timer = _rng.randf_range(1.1, 1.8)

	# 4. Combat & Bot AI 2.0 execute_chicken Priority + Armor-Break Focus + Duo Target Sharing!
	var mut_ai_c: Dictionary = get_realm_mutator_ai_profile()
	var eff_exec_ch_range: float = float(mut_ai_c.get("chicken_exec_range", EXECUTE_CHICKEN_RANGE))
	var chicken_target := _find_nearby_enemy_chicken(eff_exec_ch_range)
	var is_exec_chicken := is_instance_valid(chicken_target)
	var target: Combatant = chicken_target
	if _focus_broken_target_id > 0 and _focus_broken_target_timer > 0.0 and "combatants" in world_ref:
		var f_raw: Variant = world_ref.combatants.get(_focus_broken_target_id, null)
		if f_raw is Combatant and is_instance_valid(f_raw):
			var f_tgt: Combatant = f_raw as Combatant
			if f_tgt.team_id != team_id and f_tgt.life_state != LifeState.ELIMINATED and global_position.distance_to(f_tgt.global_position) <= 56.0:
				if not (is_target_veiled_by_smoke(f_tgt) and global_position.distance_to(f_tgt.global_position) > 12.0):
					target = f_tgt
					is_exec_chicken = (f_tgt.life_state == LifeState.CHICKEN and global_position.distance_to(f_tgt.global_position) <= EXECUTE_CHICKEN_RANGE)
		else:
			_focus_broken_target_id = -1
			_focus_broken_target_timer = 0.0
	if not is_instance_valid(target):
		var enemy_scan_rad := 52.0
		var prof_scan: Dictionary = get_bot_behavior_profile()
		var aggro_m: float = float(prof_scan.get("aggro_range_mult", 1.0))
		if GameConfig.match_mode == "duel_1v1":
			enemy_scan_rad = maxf(enemy_scan_rad, 96.0)
		else:
			enemy_scan_rad = clampf(enemy_scan_rad * aggro_m, 34.0, 92.0)
			if _retaliate_timer <= 0.0 and is_in_loot_phase():
				enemy_scan_rad = LOOT_PHASE_SCAN_RANGE
		target = world_ref.call("find_nearest_enemy", self, enemy_scan_rad)
	if not is_instance_valid(target) and last_tactical_ping_type == "danger" and _tactical_ping_timer > 0.0 and "combatants" in world_ref:
		var best_ping_foe: Combatant = null
		var best_ping_d: float = 36.0
		for c_raw in world_ref.combatants.values():
			if not (c_raw is Combatant) or not is_instance_valid(c_raw):
				continue
			var c_foe: Combatant = c_raw as Combatant
			if c_foe == self or c_foe.team_id == team_id or c_foe.life_state == LifeState.ELIMINATED:
				continue
			var d_to_ping: float = c_foe.global_position.distance_to(last_tactical_ping_pos)
			if d_to_ping <= best_ping_d and global_position.distance_to(c_foe.global_position) <= 85.0:
				best_ping_d = d_to_ping
				best_ping_foe = c_foe
		if is_instance_valid(best_ping_foe):
			target = best_ping_foe
			is_exec_chicken = (target.life_state == LifeState.CHICKEN and global_position.distance_to(target.global_position) <= EXECUTE_CHICKEN_RANGE)
	if world_ref.has_method("get_alive_teammate"):
		var mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id)
		if is_instance_valid(mate):
			if mate.life_state == LifeState.CHICKEN and global_position.distance_to(mate.global_position) <= 58.0:
				var threat_on_mate: Combatant = world_ref.call("find_nearest_enemy", mate, 38.0)
				if is_instance_valid(threat_on_mate):
					target = threat_on_mate
					is_exec_chicken = (target.life_state == LifeState.CHICKEN and global_position.distance_to(target.global_position) <= EXECUTE_CHICKEN_RANGE)
			elif duo_resonance_timer > 0.0 and (not mate.is_bot) and global_position.distance_to(mate.global_position) <= 44.0:
				var sync_foe: Combatant = null
				if mate._last_attacker_id > 0 and "combatants" in world_ref:
					var latk: Variant = world_ref.combatants.get(mate._last_attacker_id)
					if latk is Combatant and is_instance_valid(latk):
						var lc: Combatant = latk as Combatant
						if lc.team_id != team_id and lc.life_state != LifeState.ELIMINATED and lc.global_position.distance_to(mate.global_position) <= 42.0:
							sync_foe = lc
				if not is_instance_valid(sync_foe):
					sync_foe = world_ref.call("find_nearest_enemy", mate, 42.0)
				if is_instance_valid(sync_foe):
					target = sync_foe
					is_exec_chicken = (target.life_state == LifeState.CHICKEN and global_position.distance_to(target.global_position) <= EXECUTE_CHICKEN_RANGE)
			elif not is_instance_valid(target) and global_position.distance_to(mate.global_position) <= 48.0:
				if mate is BotController and is_instance_valid((mate as BotController).current_combat_target):
					var shared_t: Combatant = (mate as BotController).current_combat_target
					if shared_t.life_state != LifeState.ELIMINATED and shared_t.team_id != team_id:
						target = shared_t
						is_exec_chicken = (target.life_state == LifeState.CHICKEN and global_position.distance_to(target.global_position) <= EXECUTE_CHICKEN_RANGE)
				else:
					var mate_foe: Combatant = world_ref.call("find_nearest_enemy", mate, 28.0)
					if is_instance_valid(mate_foe):
						target = mate_foe
						is_exec_chicken = (target.life_state == LifeState.CHICKEN and global_position.distance_to(target.global_position) <= EXECUTE_CHICKEN_RANGE)

	if is_instance_valid(target):
		if is_target_veiled_by_smoke(target) and global_position.distance_to(target.global_position) > 12.0:
			current_combat_target = null
			_last_target_id = -1
			_target_acquire_delay = maxf(_target_acquire_delay, 0.85)
			_smoke_veil_lost_timer = maxf(_smoke_veil_lost_timer, 1.25)
			target = null
		else:
			ai_state = "execute_chicken" if is_exec_chicken else "combat"
			_evaluate_combat_engagement(target, is_exec_chicken, under_fire)
			return true
	_last_target_id = -1

	# Hold steady on pier while channeling fishing unless threatened!
	if is_fishing:
		if under_fire or dist_to_center > storm_rad - 6.0:
			cancel_fishing(false)
		else:
			ai_state = "fishing"
			_desired_dir = Vector3.ZERO
			return true

	# Round 120: 1v1 Duel Overdrive — proactively push toward Center Convergence Crystal if no rival in sight!
	if should_contest_duel_crystal(null):
		var cpos_free: Vector3 = get_duel_crystal_target_pos()
		var to_cf: Vector3 = Vector3(cpos_free.x - global_position.x, 0.0, cpos_free.z - global_position.z)
		if to_cf.length_squared() > 0.25:
			ai_state = "contest_duel_crystal"
			_desired_dir = to_cf.normalized()
			return true

	# Respond smartly to 4-Type Tactical Pings ("danger", "move", "forge", "loot")!
	if _try_handle_tactical_ping_reaction(storm_center, storm_rad):
		return true
	return false


func _eval_loot_forge_decision(storm_center: Vector2, storm_rad: float) -> bool:
	if world_ref == null:
		return false
	# 4b. Priority Contest Landed Airship Parachute Crates, Ancient Spirit Vaults, Golden Vault Keys, Sky Supply Drops & Relic Vaults in safe zone
	if vault_keys >= 1 and world_ref.world_builder != null and "spirit_vaults" in world_ref.world_builder:
		var best_sv_idx: int = -1
		var best_sv_pos: Vector3 = Vector3.ZERO
		var best_sv_d: float = 60.0
		for svi in range(world_ref.world_builder.spirit_vaults.size()):
			var sv: Dictionary = world_ref.world_builder.spirit_vaults[svi]
			if bool(sv.get("is_unlocked", false)):
				continue
			var sv_nd: Node3D = sv.get("node") as Node3D
			if not is_instance_valid(sv_nd):
				continue
			var sv_p: Vector3 = sv_nd.global_transform * Vector3(0.0, 0.5, 2.0)
			if Vector2(sv_p.x, sv_p.z).distance_to(storm_center) >= storm_rad - 8.0:
				continue
			var d_sv: float = Vector2(sv_p.x - global_position.x, sv_p.z - global_position.z).length()
			if d_sv < best_sv_d:
				best_sv_d = d_sv
				best_sv_idx = svi
				best_sv_pos = sv_p
		if best_sv_idx >= 0:
			if best_sv_d <= 4.6 and world_ref.has_method("try_unlock_spirit_vault"):
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				world_ref.call("try_unlock_spirit_vault", self, best_sv_idx)
				return true
			else:
				ai_state = "unlock_vault"
				var to_sv := best_sv_pos - global_position
				_desired_dir = Vector3(to_sv.x, 0.0, to_sv.z).normalized()
				_try_mount_or_spur_for_travel(best_sv_d, 26.0)
				return true
	if "vault_key_pickups" in world_ref and not world_ref.vault_key_pickups.is_empty():
		var best_key_pos: Vector3 = Vector3.ZERO
		var best_key_d: float = 28.0
		var found_key: bool = false
		for k_raw in world_ref.vault_key_pickups:
			if not (k_raw is Node3D) or not is_instance_valid(k_raw):
				continue
			var k_nd := k_raw as Node3D
			if bool(k_nd.get_meta("collected", false)):
				continue
			var kp: Vector3 = k_nd.global_position
			if absf(kp.y - global_position.y) > 8.0:
				continue
			if Vector2(kp.x, kp.z).distance_to(storm_center) >= storm_rad - 8.0:
				continue
			var d_k: float = Vector2(kp.x - global_position.x, kp.z - global_position.z).length()
			if d_k < best_key_d:
				best_key_d = d_k
				best_key_pos = kp
				found_key = true
		if found_key:
			ai_state = "collect_vault_key"
			var to_k := best_key_pos - global_position
			_desired_dir = Vector3(to_k.x, 0.0, to_k.z).normalized()
			return true

	var chute_crate: Node3D = find_shootable_airship_parachute(55.0)
	if is_instance_valid(chute_crate) and fire_cd <= 0.0 and potion_channel_left <= 0.0 and has_clear_los_to(chute_crate.global_position + Vector3(0.0, 3.0, 0.0)):
		if life_state == LifeState.MOUNTED:
			try_toggle_mount(false)
		var chute_pt: Vector3 = chute_crate.global_position + Vector3(0.0, 3.0, 0.0)
		var to_ch := Vector3(chute_pt.x - global_position.x, 0.0, chute_pt.z - global_position.z)
		if to_ch.length_squared() > 0.01:
			_visual_yaw = atan2(to_ch.x, to_ch.z)
			_desired_dir = to_ch.normalized()
		try_primary_fire(chute_pt)
		if world_ref.has_method("pop_airship_crate_parachute"):
			world_ref.call("pop_airship_crate_parachute", chute_crate, entity_id)
		return true

	var air_crate: Node3D = should_pursue_airship_crate()
	if is_instance_valid(air_crate):
		var to_ac := air_crate.global_position - global_position
		var ac_dist := Vector2(to_ac.x, to_ac.z).length()
		if ac_dist <= 3.8:
			if life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			if world_ref.has_method("request_interact"):
				world_ref.call("request_interact", entity_id, air_crate)
			return true
		else:
			ai_state = "pursue_crate"
			_desired_dir = Vector3(to_ac.x, 0.0, to_ac.z).normalized()
			_try_mount_or_spur_for_travel(ac_dist, 28.0)
			return true

	var priority_chest: LootChest = null
	if world_ref.has_method("find_nearest_supply_drop"):
		priority_chest = world_ref.call("find_nearest_supply_drop", global_position, evaluate_world_event_contest_range("supply_drop"))
	if priority_chest == null and world_ref.has_method("find_nearest_secret_relic"):
		priority_chest = world_ref.call("find_nearest_secret_relic", global_position, 92.0)
	if is_instance_valid(priority_chest):
		var sdrop: LootChest = priority_chest
		var sd_center_dist := Vector2(sdrop.global_position.x, sdrop.global_position.z).distance_to(storm_center)
		if sd_center_dist < storm_rad - 8.0:
			var to_sd := sdrop.global_position - global_position
			var sd_dist := Vector2(to_sd.x, to_sd.z).length()
			if sd_dist <= 3.6:
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				if world_ref.has_method("request_interact"):
					world_ref.call("request_interact", entity_id, sdrop)
				return true
			else:
				_desired_dir = Vector3(to_sd.x, 0.0, to_sd.z).normalized()
				_try_mount_or_spur_for_travel(sd_dist, 32.0)
				return true

	# 4c-starforge. Prioritize Starforged Awakening when near free storm-safe Forge with Mythic weapon & >= 110 Shards
	if weapon_rarity >= 3 and not starforged_weapon and shards >= 110 and world_ref.has_method("find_nearest_forge"):
		var sf_forge: ForgeStation = world_ref.call("find_nearest_forge", global_position, 14.0)
		if is_instance_valid(sf_forge) and not sf_forge.is_forging:
			var sf_storm_d: float = Vector2(sf_forge.global_position.x, sf_forge.global_position.z).distance_to(storm_center)
			if sf_storm_d < storm_rad - 12.0:
				var to_sff := sf_forge.global_position - global_position
				if Vector2(to_sff.x, to_sff.z).length() < 4.2:
					if life_state == LifeState.MOUNTED:
						try_toggle_mount(false)
					if world_ref.has_method("_start_forge_craft_authority"):
						world_ref.call("_start_forge_craft_authority", sf_forge.forge_id, entity_id, "starforge_awaken")
						if sf_forge.is_forging and sf_forge.active_owner_team == team_id:
							_guarded_forge = sf_forge
							_guarded_forge_was_active = true
							_forge_loot_collect_timer = 0.0
							ai_state = "guarding_forge"
							return true
				else:
					_desired_dir = Vector3(to_sff.x, 0.0, to_sff.z).normalized()
					return true

	# 5. Pick up nearby dropped loot (same-floor OR accessible 2nd-floor/balcony via stairs, ignoring blocked >3s!)
	var pickup: LootPickup = _find_accessible_pickup(22.0)
	if is_instance_valid(pickup):
		var want_use := _should_pickup_or_disenchant(pickup)
		var to_p := pickup.global_position - global_position
		var p_hdist: float = Vector2(to_p.x, to_p.z).length()
		var p_key: String = "pickup:%d" % pickup.pickup_id
		if p_hdist < 3.4 and absf(to_p.y) <= 2.2:
			_loot_target_key = ""
			_loot_target_blocked_time = 0.0
			if want_use == 1 and world_ref.has_method("request_interact"):
				world_ref.call("request_interact", entity_id, pickup)
			elif want_use == 2 and world_ref.has_method("request_disenchant"):
				world_ref.call("request_disenchant", entity_id, pickup)
		elif want_use > 0 and not _check_loot_target_blocked(p_key, pickup.global_position):
			if to_p.y > 1.65 and life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			var nav_p: Vector3 = _get_stair_nav_waypoint(pickup.global_position)
			var to_nav_p := nav_p - global_position
			if Vector2(to_nav_p.x, to_nav_p.z).length_squared() > 0.01:
				_desired_dir = Vector3(to_nav_p.x, 0.0, to_nav_p.z).normalized()
			ai_state = "seek_pickup"
			return true

	# 5a-nightmarket. Cozy Tour only — gated out of BR Rule of 3!
	var _cozy_vending_ok: bool = (world_ref.has_method("is_cozy_vending_enabled") and bool(world_ref.call("is_cozy_vending_enabled")))
	if _cozy_vending_ok and (hp < max_hp * 0.78 or armor < max_armor * 0.65) and (shards >= 25 or GameConfig.match_pace == "explore") and world_ref.world_builder != null and "night_market_stalls" in world_ref.world_builder:
		var nm_stalls: Array = world_ref.world_builder.night_market_stalls
		var best_nm_id: String = ""
		var best_nm_pos: Vector3 = Vector3.ZERO
		var best_nm_d: float = 24.01
		for nms_raw in nm_stalls:
			var nms: Dictionary = nms_raw
			var sid: String = String(nms.get("id", ""))
			if sid.is_empty():
				continue
			var cd_rem: float = float(world_ref.call("get_night_market_cd", entity_id, sid)) if world_ref.has_method("get_night_market_cd") else 0.0
			if cd_rem > 0.0:
				continue
			var nmp: Vector3 = nms.get("pos", Vector3.ZERO) as Vector3
			if Vector2(nmp.x, nmp.z).distance_to(storm_center) >= storm_rad - 8.0:
				continue
			var d_nm: float = Vector2(nmp.x - global_position.x, nmp.z - global_position.z).length()
			if d_nm < best_nm_d:
				best_nm_d = d_nm
				best_nm_id = sid
				best_nm_pos = nmp
		if not best_nm_id.is_empty():
			if best_nm_d <= 4.2 and world_ref.has_method("try_buy_night_market_dish"):
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				_desired_dir = Vector3.ZERO
				world_ref.call("try_buy_night_market_dish", self, best_nm_id)
				return true
			else:
				ai_state = "seek_night_market"
				var to_nm: Vector3 = best_nm_pos - global_position
				_desired_dir = Vector3(to_nm.x, 0.0, to_nm.z).normalized()
				return true

	# 5b. Seek Highland Crystal Fountain when injured and safely inside storm
	if (hp < max_hp * 0.72 or armor < max_armor * 0.55) and world_ref.world_builder != null and is_instance_valid(world_ref.world_builder.fountain_node):
		var fpos: Vector3 = world_ref.world_builder.fountain_node.global_position
		var f_storm_d := Vector2(fpos.x, fpos.z).distance_to(storm_center)
		var to_fnt := fpos - global_position
		var f_dist := Vector2(to_fnt.x, to_fnt.z).length()
		if f_storm_d < storm_rad - 10.0 and f_dist < 68.0:
			if f_dist > 3.2:
				_desired_dir = Vector3(to_fnt.x, 0.0, to_fnt.z).normalized()
				_try_mount_or_spur_for_travel(f_dist, 28.0)
			else:
				_desired_dir = Vector3.ZERO
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
			return true

	# 5b-feast. Linger ~2.6s near safe allied PortableCampfire to claim Cozy Ghibli Stew Feast buff!
	if camp_feast_timer <= 8.0 and _campfire_feast_linger_timer < 2.8 and "active_campfires" in world_ref:
		var feast_cf: Node3D = null
		var feast_cf_d: float = 16.0
		for cf_raw in world_ref.active_campfires:
			if is_instance_valid(cf_raw) and "owner_team" in cf_raw and int(cf_raw.owner_team) == team_id:
				var cf_left: float = float(cf_raw.get("time_left")) if ("time_left" in cf_raw) else 0.0
				if cf_left < 2.6:
					continue
				var cfd2: float = Vector2(global_position.x - cf_raw.global_position.x, global_position.z - cf_raw.global_position.z).length()
				var cf_sdist: float = Vector2(cf_raw.global_position.x, cf_raw.global_position.z).distance_to(storm_center)
				if cfd2 < feast_cf_d and cf_sdist < storm_rad - 8.0:
					feast_cf_d = cfd2
					feast_cf = cf_raw as Node3D
		if is_instance_valid(feast_cf):
			ai_state = "campfire_feast"
			if feast_cf_d <= 4.6:
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				_desired_dir = Vector3.ZERO
			else:
				var to_fcf := feast_cf.global_position - global_position
				_desired_dir = Vector3(to_fcf.x, 0.0, to_fcf.z).normalized()
			return true

	# 5c. Cozy Tour fishing spots
	if _cozy_vending_ok and (hp < max_hp * 0.72 or shards < 80) and world_ref.world_builder != null and "fishing_spots" in world_ref.world_builder:
		var fspots: Array = world_ref.world_builder.fishing_spots
		var best_fs_idx: int = -1
		var best_fs_pos: Vector3 = Vector3.ZERO
		var best_fs_d: float = 28.0
		for fsi in range(fspots.size()):
			var fs: Dictionary = fspots[fsi] as Dictionary
			var ch_fs: int = int(fs.get("charges", 0))
			if ch_fs <= 0 and GameConfig.match_pace != "explore":
				continue
			var fsp: Vector3 = fs.get("pos", Vector3.ZERO) as Vector3
			if Vector2(fsp.x, fsp.z).distance_to(storm_center) >= storm_rad - 12.0:
				continue
			var d_fs: float = Vector2(fsp.x - global_position.x, fsp.z - global_position.z).length()
			if d_fs < best_fs_d:
				best_fs_d = d_fs
				best_fs_idx = fsi
				best_fs_pos = fsp
		if best_fs_idx >= 0:
			if best_fs_d <= Combatant.FISHING_INTERACT_RADIUS - 0.4:
				_desired_dir = Vector3.ZERO
				if try_start_fishing(best_fs_idx):
					ai_state = "fishing"
					return true
			else:
				ai_state = "seek_fishing"
				var to_fs: Vector3 = best_fs_pos - global_position
				_desired_dir = Vector3(to_fs.x, 0.0, to_fs.z).normalized()
				return true

	# 5d-wishingwell. Cozy Tour wishing wells
	if _cozy_vending_ok and shards >= 90 and world_ref.world_builder != null and "wishing_wells" in world_ref.world_builder:
		var w_wells: Array = world_ref.world_builder.wishing_wells
		var best_ww_id: String = ""
		var best_ww_pos: Vector3 = Vector3.ZERO
		var best_ww_d: float = 22.01
		for ww_raw in w_wells:
			var ww: Dictionary = ww_raw
			var wid: String = String(ww.get("id", ""))
			if wid.is_empty():
				continue
			var cd_ww: float = float(world_ref.call("get_wishing_well_cd", entity_id, wid)) if world_ref.has_method("get_wishing_well_cd") else 0.0
			if cd_ww > 0.0:
				continue
			var wwp: Vector3 = ww.get("pos", Vector3.ZERO) as Vector3
			if Vector2(wwp.x, wwp.z).distance_to(storm_center) >= storm_rad - 8.0:
				continue
			var d_ww: float = Vector2(wwp.x - global_position.x, wwp.z - global_position.z).length()
			if d_ww < best_ww_d:
				best_ww_d = d_ww
				best_ww_id = wid
				best_ww_pos = wwp
		if not best_ww_id.is_empty():
			if best_ww_d <= 4.3 and world_ref.has_method("try_make_wishing_well_wish"):
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				_desired_dir = Vector3.ZERO
				world_ref.call("try_make_wishing_well_wish", self, best_ww_id)
				return true
			else:
				ai_state = "seek_wishing_well"
				var to_ww: Vector3 = best_ww_pos - global_position
				_desired_dir = Vector3(to_ww.x, 0.0, to_ww.z).normalized()
				return true

	# 6. Loot nearby unopened chest (same-floor OR accessible 2nd-floor/balcony Gold Chest via stairs!)
	var chest: LootChest = _find_accessible_chest(get_chest_search_range(), storm_center, storm_rad)
	if is_instance_valid(chest):
		var to_c := chest.global_position - global_position
		var c_hdist: float = Vector2(to_c.x, to_c.z).length()
		var c_key: String = "chest:%d" % chest.chest_id
		if c_hdist < 3.4 and absf(to_c.y) <= 2.2:
			_loot_target_key = ""
			_loot_target_blocked_time = 0.0
			if life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			if world_ref.has_method("request_interact"):
				world_ref.call("request_interact", entity_id, chest)
		elif not _check_loot_target_blocked(c_key, chest.global_position):
			if to_c.y > 1.65 and c_hdist < 20.0 and life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			var nav_c: Vector3 = _get_stair_nav_waypoint(chest.global_position)
			var to_nav_c := nav_c - global_position
			if Vector2(to_nav_c.x, to_nav_c.z).length_squared() > 0.01:
				_desired_dir = Vector3(to_nav_c.x, 0.0, to_nav_c.z).normalized()
			ai_state = "seek_chest"
			if c_hdist >= 20.0:
				_try_mount_or_spur_for_travel(c_hdist, 40.0)
			return true

	# 6b. Cozy Tour sky lantern altars
	if _cozy_vending_ok and world_ref.world_builder != null and "sky_lantern_altars" in world_ref.world_builder:
		var sl_altars: Array = world_ref.world_builder.sky_lantern_altars
		var best_sl_id: String = ""
		var best_sl_pos: Vector3 = Vector3.ZERO
		var best_sl_d: float = 16.01
		for sla_raw in sl_altars:
			var sla: Dictionary = sla_raw
			var aid: String = String(sla.get("id", ""))
			if aid.is_empty():
				continue
			var cd_sl: float = float(world_ref.call("get_sky_lantern_altar_cd", aid)) if world_ref.has_method("get_sky_lantern_altar_cd") else 0.0
			if cd_sl > 0.0:
				continue
			var slap: Vector3 = sla.get("pos", Vector3.ZERO) as Vector3
			if Vector2(slap.x, slap.z).distance_to(storm_center) >= storm_rad - 8.0:
				continue
			var d_sl: float = Vector2(slap.x - global_position.x, slap.z - global_position.z).length()
			if d_sl < best_sl_d:
				best_sl_d = d_sl
				best_sl_id = aid
				best_sl_pos = slap
		if not best_sl_id.is_empty():
			if best_sl_d <= 4.4 and world_ref.has_method("try_release_sky_lanterns"):
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				_desired_dir = Vector3.ZERO
				world_ref.call("try_release_sky_lanterns", self, best_sl_id)
				return true
			else:
				ai_state = "release_sky_lanterns"
				var to_sl: Vector3 = best_sl_pos - global_position
				_desired_dir = Vector3(to_sl.x, 0.0, to_sl.z).normalized()
				return true

	# 7. Seek safe Forge to craft Starforged Awakening, Legendary upgrades or Class Spirit Scrolls when rich in Shards
	var mut_ai_f: Dictionary = get_realm_mutator_ai_profile()
	var forge_shard_min_ai: int = int(mut_ai_f.get("forge_shard_min", 80))
	var forge_seek_dist_ai: float = float(mut_ai_f.get("forge_seek_dist", 115.0))
	var wants_starforge: bool = (weapon_rarity >= 3 and not starforged_weapon and shards >= 110)
	var bot_storm_edge_d: float = maxf(0.0, storm_rad - Vector2(global_position.x, global_position.z).distance_to(storm_center))
	var wants_endgame_sink: bool = (
		weapon_rarity >= 3 and ability_rarity >= 3
		and (
			((bot_storm_edge_d < 28.0 or GameConfig.active_realm_modifier == "blizzard_hardcore") and storm_ward_timer <= 0.1 and shards >= 55)
			or (not active_scroll_id.is_empty() and scroll_ascension_level < 3 and shards >= 90)
			or (not rune_id.is_empty() and rune_overclock_stacks < 3 and shards >= 60)
		)
	)
	if (wants_starforge or wants_endgame_sink or (shards >= forge_shard_min_ai and (weapon_rarity < 3 or ability_rarity < 3 or (hp_potions + armor_potions) < 2)) or (shards >= 40 and active_scroll_id.is_empty())) and world_ref.has_method("find_nearest_forge"):
		var forge: ForgeStation = world_ref.call("find_nearest_forge", global_position, forge_seek_dist_ai)
		if is_instance_valid(forge):
			var f_dist_center := Vector2(forge.global_position.x, forge.global_position.z).distance_to(storm_center)
			if f_dist_center < storm_rad - 12.0:
				var to_f := forge.global_position - global_position
				if Vector2(to_f.x, to_f.z).length() < 3.8:
					var craft_type: String = pick_bot_forge_recipe(bot_storm_edge_d)
					if not craft_type.is_empty() and world_ref.has_method("_start_forge_craft_authority"):
						world_ref.call("_start_forge_craft_authority", forge.forge_id, entity_id, craft_type)
						if forge.is_forging and forge.active_owner_team == team_id:
							_guarded_forge = forge
							_guarded_forge_was_active = true
							_forge_loot_collect_timer = 0.0
							ai_state = "guarding_forge"
							return true
				else:
					_desired_dir = Vector3(to_f.x, 0.0, to_f.z).normalized()
					return true

	# 7a. Interactive Guild Bounty Notice Board AI: healthy bots pick up nearby Bounty Contracts!
	var bboard: Node3D = should_interact_bounty()
	if is_instance_valid(bboard):
		var to_bb := bboard.global_position - global_position
		var bb_dist := Vector2(to_bb.x, to_bb.z).length()
		if bb_dist <= 4.2:
			if life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			if world_ref.has_method("try_accept_bounty_contract"):
				world_ref.call("try_accept_bounty_contract", self)
		else:
			_desired_dir = Vector3(to_bb.x, 0.0, to_bb.z).normalized()
			return true
	return false


func _try_mount_or_spur_for_travel(dist_m: float, mount_threshold: float = 28.0) -> void:
	if life_state == LifeState.MOUNTED:
		if dist_m > 25.0 and mount_spur_cd <= 0.0:
			try_mount_gallop_spur()
	elif life_state == LifeState.HUMAN and dist_m > mount_threshold:
		try_toggle_mount(true)


func _evaluate_combat_engagement(target: Combatant, is_exec_chicken: bool, under_fire: bool, leash_center: Vector3 = Vector3.INF, leash_radius: float = 0.0) -> void:
	current_combat_target = target
	_in_combat_strafe = true
	if target.entity_id != _last_target_id:
		_last_target_id = target.entity_id
		_target_acquire_delay = _rng.randf_range(0.14, 0.26) if is_exec_chicken else _rng.randf_range(0.32, 0.58)
	if _spot_callout_cd <= 0.0 and global_position.distance_to(target.global_position) <= 32.0 and world_ref.has_method("bot_spot_enemy_callout"):
		if bool(world_ref.call("bot_spot_enemy_callout", self, target)):
			_spot_callout_cd = 16.0
	var prof: Dictionary = get_bot_behavior_profile()
	var to_t := target.global_position - global_position
	var horiz_dist := Vector2(to_t.x, to_t.z).length()
	var fwd := Vector3(to_t.x, 0.0, to_t.z).normalized() if horiz_dist > 0.05 else Vector3.FORWARD
	var right := Vector3(-fwd.z, 0.0, fwd.x)
	var pref := float(get_weapon_def()["range_pref"])

	# Round 77: Mounted Combat — Pony Hoof-Kick in melee or Saddle-Vault engage (Normal/Veteran)!
	if life_state == LifeState.MOUNTED:
		if bool(prof.get("use_mount_combat", false)):
			if horiz_dist <= 4.8 and mount_hoof_kick_cd <= 0.0:
				try_mount_hoof_kick(atan2(-fwd.x, -fwd.z))
			elif horiz_dist <= 15.0:
				_visual_yaw = atan2(fwd.x, fwd.z)
				try_mount_dismount_vault()
			else:
				try_toggle_mount(false)
		else:
			try_toggle_mount(false)

	if _strafe_hold_timer <= 0.0:
		_strafe_sign *= -1.0
		_strafe_hold_timer = _rng.randf_range(1.25, 2.35)

	var hold_high_ground: bool = _should_hold_high_ground(target)
	if hold_high_ground:
		if not _high_ground_holding or global_position.distance_to(_high_ground_anchor) > 8.0 or absf(global_position.y - _high_ground_anchor.y) > 2.2:
			_high_ground_anchor = global_position
			_high_ground_holding = true
		if not is_exec_chicken:
			ai_state = "hold_high_ground"
	else:
		_high_ground_holding = false

	# Round 85: Bot 2F Combat Verticality — Normal/Veteran bots climb nearby 2F staircases via _get_stair_nav_waypoint for High-Ground Advantage!
	var climb_2f_plan: Dictionary = {}
	if not hold_high_ground and not is_exec_chicken and leash_radius <= 0.5:
		climb_2f_plan = find_nearby_2f_combat_perch(target)

	if is_exec_chicken and not hold_high_ground:
		# Aggressively pursue downed chicken before it revives!
		if horiz_dist > 4.5:
			_desired_dir = (fwd * 0.92 + right * _strafe_sign * 0.25).normalized()
		else:
			_desired_dir = (fwd * 0.45 + right * _strafe_sign * 0.78).normalized()
	elif should_contest_duel_crystal(target):
		# Round 120: Contest the 1v1 Overdrive Center Power Crystal while continuing to trade shots!
		var cpos_duel: Vector3 = get_duel_crystal_target_pos()
		var to_cd := Vector3(cpos_duel.x - global_position.x, 0.0, cpos_duel.z - global_position.z)
		ai_state = "contest_duel_crystal"
		if to_cd.length_squared() > 0.25:
			_desired_dir = (to_cd.normalized() * 0.85 + right * _strafe_sign * 0.35).normalized()
		else:
			_desired_dir = right * _strafe_sign
	elif hold_high_ground:
		# Hold elevated 2nd-floor / balcony / ridge high ground safely within perch leash without stepping off the ledge!
		# Round 77: 2F Cover Peek (Normal/Veteran) — crouch behind desk/parapet between shots under fire, stand to fire!
		if bool(prof.get("use_2f_cover_peek", false)) and life_state == LifeState.HUMAN:
			var want_cover_crouch: bool = under_fire and (fire_cd > 0.14 or _bot_fire_pause > 0.12)
			if want_cover_crouch != is_crouching:
				set_crouching(want_cover_crouch)
		var hg_strafe: Vector3 = right * _strafe_sign
		if _is_perch_step_safe(hg_strafe):
			_desired_dir = hg_strafe * 0.55
		elif _is_perch_step_safe(-hg_strafe):
			_strafe_sign *= -1.0
			_desired_dir = (right * _strafe_sign) * 0.55
		else:
			var back_to_anchor: Vector3 = Vector3(_high_ground_anchor.x - global_position.x, 0.0, _high_ground_anchor.z - global_position.z)
			if back_to_anchor.length_squared() > 0.35 and _is_perch_step_safe(back_to_anchor.normalized(), 0.9):
				_desired_dir = back_to_anchor.normalized() * 0.45
			else:
				_desired_dir = Vector3.ZERO
	elif bool(climb_2f_plan.get("valid", false)):
		var wp_2f: Vector3 = climb_2f_plan["waypoint"] as Vector3
		var to_wp: Vector3 = wp_2f - global_position
		var wp_h := Vector3(to_wp.x, 0.0, to_wp.z)
		if wp_h.length_squared() > 0.04:
			_desired_dir = wp_h.normalized()
		else:
			_desired_dir = fwd * 0.65
		ai_state = "climb_2f_high_ground"
		last_combat_2f_waypoint = wp_2f
		var ascent_key: String = String(climb_2f_plan.get("key", ""))
		if ascent_key != _last_2f_ascent_key:
			_last_2f_ascent_key = ascent_key
			bot_2f_ascents_started += 1
	elif bool(prof.get("ember_rush_aggro", false)) and forge_ember_rush_timer > 0.0 and horiz_dist > 5.5:
		# Round 77: Ember-Rush Aggression — press forward aggressively to cash in guaranteed Pyro Empowered Strike!
		_desired_dir = (fwd * 0.88 + right * _strafe_sign * 0.36).normalized()
	elif _evade_burst_timer > 0.0:
		_desired_dir = (right * _strafe_sign * 0.90 - fwd * 0.35).normalized()
	elif horiz_dist > pref + 4.0:
		_desired_dir = (fwd * 0.75 + right * _strafe_sign * 0.55).normalized()
	elif horiz_dist < pref * 0.55:
		_desired_dir = (-fwd * 0.6 + right * _strafe_sign * 0.8).normalized()
	else:
		_desired_dir = right * _strafe_sign

	# Keep tethered within Forge guard radius when guarding an active Forge!
	if leash_radius > 0.5 and leash_center.is_finite():
		var to_leash := leash_center - global_position
		var leash_dist := Vector2(to_leash.x, to_leash.z).length()
		if leash_dist > leash_radius - 1.5:
			_desired_dir = Vector3(to_leash.x, 0.0, to_leash.z).normalized()

	var mut_ai_duel: Dictionary = get_realm_mutator_ai_profile()
	if not hold_high_ground and _rng.randf() < float(mut_ai_duel.get("jump_prob", 0.03)):
		_want_jump = true
	if bool(mut_ai_duel.get("headhunter_crouch", false)) and not hold_high_ground and life_state == LifeState.HUMAN and horiz_dist >= 14.0:
		var want_hh_crouch: bool = under_fire and (fire_cd > 0.16)
		if want_hh_crouch != is_crouching:
			set_crouching(want_hh_crouch)

	# Round 77: Veteran Balcony Wind-Leap escape (low HP) or aerial dive ambush (enemy low/chicken)!
	if bool(prof.get("use_balcony_leap", false)) and life_state == LifeState.HUMAN and not is_gliding and world_ref != null and world_ref.has_method("get_nearby_balcony_leap_ring"):
		var near_br: Node3D = world_ref.call("get_nearby_balcony_leap_ring", self) as Node3D
		if is_instance_valid(near_br) and world_ref.has_method("try_trigger_balcony_wind_leap"):
			if hp < max_hp * 0.42:
				world_ref.call("try_trigger_balcony_wind_leap", self, near_br, -fwd)
				return
			elif (is_exec_chicken or target.hp < target.max_hp * 0.40) and horiz_dist <= 30.0:
				world_ref.call("try_trigger_balcony_wind_leap", self, near_br, fwd)
				return

	# Round 71/77: Smart Tactical Wind-Slide evasion & downhill Slide-Jump Vault (Normal/Veteran)!
	if bool(prof.get("use_slide_vault", false)) and life_state == LifeState.HUMAN and not hold_high_ground and is_on_floor():
		if tactical_slide_timer > 0.15 and is_sliding_downhill:
			_want_jump = true
		elif tactical_slide_cd <= 0.0 and tactical_slide_timer <= 0.0 and _desired_dir.length_squared() > 0.25:
			var h_cur_b: float = TerrainMath.get_height(global_position.x, global_position.z)
			var d_norm_b: Vector3 = _desired_dir.normalized()
			var h_nxt_b: float = TerrainMath.get_height(global_position.x + d_norm_b.x * 1.6, global_position.z + d_norm_b.z * 1.6)
			var downhill_b: bool = (h_nxt_b - h_cur_b) < -0.22
			if (under_fire and _rng.randf() < 0.26) or (downhill_b and horiz_dist > 10.0 and _rng.randf() < 0.34):
				try_tactical_slide(0.0, d_norm_b)

	# Round 77: [F] Tactical Specials (Shield Bash, Arcane Pulse, Scout Flare, Smoke Veil — Normal/Veteran)!
	try_evaluate_tactical_special(target, horiz_dist, under_fire)

	# Mid-fight tactical retreat & healing if critically low while still dueling
	if _try_tactical_heal_retreat(target):
		return

	# Tactical movement abilities in combat (aggressive gap-close on execute_chicken, measured evasion otherwise!)
	if move_ab_cd <= 0.0 and life_state == LifeState.HUMAN and not hold_high_ground:
		var leash_ok := true
		if leash_radius > 0.5 and leash_center.is_finite():
			leash_ok = Vector2(global_position.x - leash_center.x, global_position.z - leash_center.z).length() < leash_radius * 0.65
		var tac_mv_dir: Vector3 = pick_tactical_movement_ability_dir(target, horiz_dist, under_fire) if leash_ok else Vector3.ZERO
		if tac_mv_dir.length_squared() > 0.01:
			var mv_pitch: float = (0.12 if is_exec_chicken else 0.30) if class_id == "mage" else 0.0
			try_movement_ability(atan2(-tac_mv_dir.x, -tac_mv_dir.z), mv_pitch)
		elif under_fire and _evade_react_cd >= 4.0 and _rng.randf() < 0.30 and (class_id == "hunter" or class_id == "assassin" or class_id == "mage") and leash_ok:
			var dodge_dir := (right * _strafe_sign - fwd * 0.35).normalized()
			try_movement_ability(atan2(-dodge_dir.x, -dodge_dir.z), 0.28 if class_id == "mage" else 0.0)
		elif class_id == "warrior" and get_weapon_class() == "warrior" and horiz_dist > 13.0 and horiz_dist < 25.0 and _rng.randf() < 0.22 and leash_ok:
			try_movement_ability(atan2(-fwd.x, -fwd.z), 0.0)
		elif (class_id == "assassin" or class_id == "hunter") and (hp < max_hp * 0.45 or horiz_dist < 8.5) and _rng.randf() < 0.25 and leash_ok:
			var evade := (right * _strafe_sign - fwd * 0.4).normalized()
			try_movement_ability(atan2(-evade.x, -evade.z), 0.0)
		elif class_id == "mage" and horiz_dist < 7.5 and _rng.randf() < 0.22 and leash_ok:
			var away := (-fwd + right * _strafe_sign * 0.5).normalized()
			try_movement_ability(atan2(-away.x, -away.z), 0.35)

	# Tactical Rune usage in combat
	var target_primed: String = ""
	if target.has_method("get_primed_element"):
		target_primed = String(target.call("get_primed_element"))
	if world_ref != null and target.has_signal("elemental_reaction_triggered") and world_ref.has_method("_on_combatant_elemental_reaction"):
		var er_cb: Callable = Callable(world_ref, "_on_combatant_elemental_reaction")
		if not target.is_connected("elemental_reaction_triggered", er_cb):
			target.connect("elemental_reaction_triggered", er_cb)

	if not rune_id.is_empty() and rune_cd <= 0.0 and life_state == LifeState.HUMAN:
		if rune_id == "shield_ward" and (under_fire or armor < max_armor * 0.55):
			try_rune_ability()
		elif rune_id == "frost_nova" and (horiz_dist <= 8.2 or (not target_primed.is_empty() and target_primed != "frost" and horiz_dist <= 8.6)):
			try_rune_ability()
		elif rune_id == "phoenix_feather" and hp < max_hp * 0.60:
			try_rune_ability()
		elif rune_id == "spirit_lantern_ward":
			var need_lantern_heal: bool = (hp < max_hp * 0.72)
			if not need_lantern_heal and world_ref.has_method("get_alive_teammate"):
				var l_mate: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id) as Combatant
				if is_instance_valid(l_mate) and l_mate.hp < l_mate.max_hp * 0.72 and global_position.distance_to(l_mate.global_position) <= 6.5:
					need_lantern_heal = true
			if need_lantern_heal:
				try_rune_ability()
		elif rune_id == "gale_wind_surge" and (under_fire or hp < max_hp * 0.50 or horiz_dist < 7.5):
			try_rune_ability()

	# Predictive velocity-led aim with humanized miss cone & Mask-1 Line-of-Sight check!
	var aim_pt := compute_predictive_aim_point(target)
	var hazard_pt: Vector3 = pick_tactical_hazard_aim(target)
	if hazard_pt.is_finite() and _rng.randf() < 0.68:
		aim_pt = hazard_pt

	var los_target_pt := target.global_position + Vector3(0.0, 0.55 if target.life_state == LifeState.CHICKEN else 1.20, 0.0)
	if not has_clear_los_to(los_target_pt):
		# Round 88 Fix: Never overwrite _desired_dir with lateral flank while actively climbing 2F interior stairs!
		if ai_state != "climb_2f_high_ground" and not (leash_radius > 0.5 and leash_center.is_finite() and Vector2(global_position.x - leash_center.x, global_position.z - leash_center.z).length() > leash_radius - 2.0):
			var flank_dir: Vector3 = (fwd * 0.62 + right * _strafe_sign * 0.78).normalized()
			if (global_position.y - target.global_position.y) >= HIGH_GROUND_HOLD_MIN_DY and horiz_dist <= HIGH_GROUND_HOLD_MAX_RANGE:
				if _is_perch_step_safe(flank_dir):
					_desired_dir = flank_dir
				elif _is_perch_step_safe(right * _strafe_sign):
					_desired_dir = right * _strafe_sign * 0.55
				elif _is_perch_step_safe(-right * _strafe_sign):
					_strafe_sign *= -1.0
					_desired_dir = (right * _strafe_sign) * 0.55
				else:
					_desired_dir = Vector3.ZERO
			else:
				_desired_dir = flank_dir
		return

	if potion_channel_left > 0.0:
		return

	var target_veiled_pre := is_target_veiled_by_smoke(target)
	var q_elem_ok: bool = should_fire_combat_q_for_prime(target_primed)
	var q_elem_bot: String = get_combat_ability_element()
	var can_detonate_prime: bool = (not target_primed.is_empty()) and (not target_veiled_pre) and q_elem_ok and (not q_elem_bot.is_empty()) and (q_elem_bot != target_primed)
	if can_detonate_prime and _target_acquire_delay <= 0.0:
		_bot_fire_pause = minf(_bot_fire_pause, 0.04)

	if _target_acquire_delay <= 0.0 and _bot_fire_pause <= 0.0:
		var target_veiled := target_veiled_pre
		var res_focus_scale: float = 0.78 if duo_resonance_timer > 0.0 else 1.0
		var ember_pace_scale: float = 0.78 if (bool(prof.get("ember_rush_aggro", false)) and forge_ember_rush_timer > 0.0) else 1.0
		var p_mult := float(prof.get("pause_mult", 1.0)) * (1.85 if target_veiled else 1.0) * res_focus_scale * ember_pace_scale
		var exec_scale := 0.60 if is_exec_chicken else 1.0
		var ab_fire_chance: float = 1.0 if can_detonate_prime else (0.38 if (is_exec_chicken or duo_resonance_timer > 0.0) else 0.18)
		if should_fire_overcharge_ultimate(target, horiz_dist):
			try_overcharge_ultimate(aim_pt)
			_bot_fire_pause = _rng.randf_range(0.32, 0.56) * p_mult * exec_scale
		elif not target_veiled and q_elem_ok and combat_ab_cd <= 0.0 and horiz_dist < 38.0 and _rng.randf() < ab_fire_chance:
			try_combat_ability(aim_pt)
			_bot_fire_pause = _rng.randf_range(0.28, 0.52) * p_mult * exec_scale
		elif fire_cd <= 0.0:
			if target_veiled and _rng.randf() < 0.45:
				_bot_fire_pause = _rng.randf_range(0.35, 0.65)
			else:
				if is_crouching and hold_high_ground:
					set_crouching(false)
				try_primary_fire(aim_pt)
				_bot_fire_pause = _rng.randf_range(0.26, 0.54) * p_mult * exec_scale


func compute_predictive_aim_point(target: Combatant, include_jitter: bool = true) -> Vector3:
	if not is_instance_valid(target):
		return global_position + Vector3.FORWARD * 8.0
	var target_veiled := is_target_veiled_by_smoke(target)
	var proj_speed := float(get_weapon_def().get("proj_speed", 80.0))
	var dist := global_position.distance_to(target.global_position)
	var flight_t := clampf(dist / maxf(10.0, proj_speed), 0.05, 0.50)
	var horiz_vel := Vector3(target.velocity.x, 0.0, target.velocity.z)
	# Round 55: Inside Smoke Veil, bots lose velocity tracking lead and suffer wide aim scatter!
	var lead_offset := Vector3.ZERO if target_veiled else (horiz_vel * (flight_t * 0.42))
	var target_h := 0.55 if target.life_state == LifeState.CHICKEN else (1.85 if target.life_state == LifeState.MOUNTED else 1.18)
	var jitter := Vector3.ZERO
	if include_jitter:
		var spread := get_aim_spread_for_target(target)
		var v_jit := 0.95 if target_veiled else 0.45
		jitter = Vector3(_rng.randf_range(-spread, spread), _rng.randf_range(-v_jit, v_jit), _rng.randf_range(-spread, spread))
	return target.global_position + lead_offset + Vector3(0.0, target_h, 0.0) + jitter


func _should_pickup_or_disenchant(p: LootPickup) -> int:
	# Returns 0 = ignore, 1 = equip/collect, 2 = disenchant for shards
	match p.kind:
		"shards", "chicken_trophy":
			return 1
		"potion_hp":
			return 1 if hp_potions < 4 else 2
		"potion_armor":
			return 1 if armor_potions < 4 else 2
		"weapon":
			return 1 if p.get_weapon_power() > get_weapon_power() else 2
		"ability_upgrade":
			return 1 if p.rarity > ability_rarity else 2
		"rune":
			if rune_id.is_empty():
				return 1
			if rune_id == p.class_id:
				return 2
			# Round 77: Upgrade into Build Harmony-matching Rune when Normal/Veteran!
			if bool(get_bot_behavior_profile().get("harmony_build_iq", false)):
				var pref_r: String = get_bot_preferred_rune_for_harmony()
				if p.class_id == pref_r and rune_id != pref_r:
					return 1
			return 0
	return 0


func _is_loot_target_ignored(key: String) -> bool:
	return float(_ignored_loot_targets.get(key, 0.0)) > 0.0


func _ignore_loot_target(key: String, duration: float = LOOT_IGNORE_DURATION) -> void:
	_ignored_loot_targets[key] = duration
	if _loot_target_key == key:
		_loot_target_key = ""
		_loot_target_blocked_time = 0.0


func _check_loot_target_blocked(key: String, target_pos: Vector3) -> bool:
	var cur_d: float = global_position.distance_to(target_pos)
	if key != _loot_target_key:
		_loot_target_key = key
		_loot_target_best_dist = cur_d
		_loot_target_blocked_time = 0.0
		return false
	if cur_d < _loot_target_best_dist - 0.65:
		_loot_target_best_dist = cur_d
		_loot_target_blocked_time = 0.0
		return false
	var dy: float = absf(target_pos.y - global_position.y)
	if _loot_target_blocked_time > LOOT_TARGET_BLOCK_TIMEOUT or (_stuck_consecutive_count >= 2 and dy > 1.8):
		_ignore_loot_target(key, LOOT_IGNORE_DURATION)
		return true
	return false


func _find_accessible_pickup(max_range: float) -> LootPickup:
	if world_ref == null:
		return null
	if not ("pickups" in world_ref):
		if world_ref.has_method("find_nearest_pickup"):
			var fp_fb: LootPickup = world_ref.call("find_nearest_pickup", global_position, max_range) as LootPickup
			if is_instance_valid(fp_fb) and absf(fp_fb.global_position.y - global_position.y) <= UPPER_LOOT_MAX_DY:
				return fp_fb
		return null
	var best: LootPickup = null
	var best_score: float = max_range + 12.0
	for p_raw in world_ref.pickups.values():
		var p: LootPickup = p_raw as LootPickup
		if not is_instance_valid(p) or p.picked_up:
			continue
		if _should_pickup_or_disenchant(p) <= 0:
			continue
		if _is_loot_target_ignored("pickup:%d" % p.pickup_id):
			continue
		var diff: Vector3 = p.global_position - global_position
		var dy: float = absf(diff.y)
		if dy > UPPER_LOOT_MAX_DY:
			continue
		var hdist: float = Vector2(diff.x, diff.z).length()
		if hdist > max_range:
			continue
		var score: float = hdist + dy * 0.85
		if score < best_score:
			best_score = score
			best = p
	return best


func _find_accessible_chest(max_range: float, storm_center: Vector2 = Vector2.ZERO, storm_rad: float = INF) -> LootChest:
	if world_ref == null:
		return null
	if world_ref.world_builder == null or not ("chests" in world_ref.world_builder):
		if world_ref.has_method("find_nearest_chest"):
			var fc_fb: LootChest = world_ref.call("find_nearest_chest", global_position, max_range) as LootChest
			if is_instance_valid(fc_fb) and absf(fc_fb.global_position.y - global_position.y) <= UPPER_LOOT_MAX_DY:
				return fc_fb
		return null
	var best: LootChest = null
	var best_score: float = max_range + 12.0
	for ch_raw in world_ref.world_builder.chests:
		var ch: LootChest = ch_raw as LootChest
		if not is_instance_valid(ch) or ch.is_opened:
			continue
		if _is_loot_target_ignored("chest:%d" % ch.chest_id):
			continue
		var diff: Vector3 = ch.global_position - global_position
		var dy: float = absf(diff.y)
		if dy > UPPER_LOOT_MAX_DY:
			# A chest standing on a hill is walkable; only height above its own ground needs climbing
			var ch_ground: float = maxf(TerrainMath.get_height(ch.global_position.x, ch.global_position.z), GameConfig.WATER_LEVEL)
			dy = absf(ch.global_position.y - ch_ground)
			if dy > UPPER_LOOT_MAX_DY:
				continue
		var hdist: float = Vector2(diff.x, diff.z).length()
		if hdist > max_range:
			continue
		if Vector2(ch.global_position.x, ch.global_position.z).distance_to(storm_center) > storm_rad - 16.0:
			continue
		var score: float = hdist + dy * 0.85 - (2.5 if ch.is_gold else 0.0)
		if score < best_score:
			best_score = score
			best = ch
	return best


func _score_revive_farm_candidate(pos: Vector3, key: String, storm_center: Vector2, storm_rad: float, bias: float) -> float:
	if _is_loot_target_ignored(key):
		return INF
	if Vector2(pos.x, pos.z).distance_to(storm_center) >= storm_rad - 6.0:
		return INF
	var diff := pos - global_position
	var dy := absf(diff.y)
	if dy > UPPER_LOOT_MAX_DY:
		return INF
	var hdist := Vector2(diff.x, diff.z).length()
	if hdist > 65.0:
		return INF
	return hdist + dy * 0.85 - bias


func _find_active_team_revive_forge() -> ForgeStation:
	if world_ref == null:
		return null
	var forge_list: Array = []
	if "world_builder" in world_ref and world_ref.world_builder != null and "forges" in world_ref.world_builder:
		forge_list = world_ref.world_builder.forges
	elif "forges" in world_ref and world_ref.forges is Array:
		forge_list = world_ref.forges
	for f_raw in forge_list:
		var fg := f_raw as ForgeStation
		if is_instance_valid(fg) and fg.is_forging and fg.active_craft_type == "resurrect" and fg.active_owner_team == team_id:
			return fg
	return null


func _try_farm_revive_shards(storm_center: Vector2, storm_rad: float) -> bool:
	if world_ref == null or shards >= 50:
		return false
	if is_instance_valid(_guarded_forge) and _guarded_forge.is_forging and _guarded_forge.active_owner_team == team_id:
		return false
	if is_instance_valid(_find_active_team_revive_forge()):
		return false
	if not world_ref.has_method("has_eliminated_teammate") or not bool(world_ref.call("has_eliminated_teammate", team_id)):
		return false

	var did_area_disenchant: bool = false
	if "pickups" in world_ref and world_ref.has_method("is_pickup_safe_to_disenchant") and world_ref.has_method("request_area_disenchant"):
		for p_raw in world_ref.pickups.values():
			var p := p_raw as LootPickup
			if not is_instance_valid(p) or p.picked_up:
				continue
			if global_position.distance_squared_to(p.global_position) <= 5.2 * 5.2 and bool(world_ref.call("is_pickup_safe_to_disenchant", self, p)):
				ai_state = "farm_revive_shards"
				world_ref.call("request_area_disenchant", entity_id, 5.2)
				did_area_disenchant = true
				break
	if shards >= 50:
		_desired_dir = Vector3.ZERO
		return true

	var target_pos: Vector3 = Vector3.ZERO
	var target_pickup: LootPickup = null
	var target_chest: LootChest = null
	var target_key: String = ""
	var best_score: float = 80.0

	if "pickups" in world_ref:
		for p_raw in world_ref.pickups.values():
			var p := p_raw as LootPickup
			if not is_instance_valid(p) or p.picked_up:
				continue
			var safe_salv: bool = world_ref.has_method("is_pickup_safe_to_disenchant") and bool(world_ref.call("is_pickup_safe_to_disenchant", self, p))
			if _should_pickup_or_disenchant(p) <= 0 and not safe_salv and p.kind != "shards" and p.kind != "chicken_trophy":
				continue
			var pk_key := "pickup:%d" % p.pickup_id
			var bias := 3.0 if (p.kind == "shards" or p.kind == "chicken_trophy") else 0.0
			var sc := _score_revive_farm_candidate(p.global_position, pk_key, storm_center, storm_rad, bias)
			if sc < best_score:
				best_score = sc
				target_pos = p.global_position
				target_pickup = p
				target_chest = null
				target_key = pk_key
	elif world_ref.has_method("find_nearest_pickup"):
		var fp := world_ref.call("find_nearest_pickup", global_position, 65.0) as LootPickup
		if is_instance_valid(fp):
			var pk_key := "pickup:%d" % fp.pickup_id
			var sc := _score_revive_farm_candidate(fp.global_position, pk_key, storm_center, storm_rad, 0.0)
			if sc < best_score:
				best_score = sc
				target_pos = fp.global_position
				target_pickup = fp
				target_key = pk_key

	if world_ref.world_builder != null and "chests" in world_ref.world_builder:
		for ch_raw in world_ref.world_builder.chests:
			var ch := ch_raw as LootChest
			if not is_instance_valid(ch) or ch.is_opened:
				continue
			var ch_key := "chest:%d" % ch.chest_id
			var sc := _score_revive_farm_candidate(ch.global_position, ch_key, storm_center, storm_rad, 2.0 if ch.is_gold else 0.0)
			if sc < best_score:
				best_score = sc
				target_pos = ch.global_position
				target_pickup = null
				target_chest = ch
				target_key = ch_key
	elif world_ref.has_method("find_nearest_chest"):
		var fc := world_ref.call("find_nearest_chest", global_position, 65.0) as LootChest
		if is_instance_valid(fc):
			var ch_key := "chest:%d" % fc.chest_id
			var sc := _score_revive_farm_candidate(fc.global_position, ch_key, storm_center, storm_rad, 0.0)
			if sc < best_score:
				best_score = sc
				target_pos = fc.global_position
				target_pickup = null
				target_chest = fc
				target_key = ch_key

	if not is_instance_valid(target_pickup) and not is_instance_valid(target_chest):
		if did_area_disenchant:
			_desired_dir = Vector3.ZERO
			return true
		return false

	var to_farm := target_pos - global_position
	var farm_hdist := Vector2(to_farm.x, to_farm.z).length()
	if farm_hdist < 3.4 and absf(to_farm.y) <= 2.2:
		_loot_target_key = ""
		_loot_target_blocked_time = 0.0
		ai_state = "farm_revive_shards"
		if is_instance_valid(target_pickup):
			var is_safe_salv: bool = world_ref.has_method("is_pickup_safe_to_disenchant") and bool(world_ref.call("is_pickup_safe_to_disenchant", self, target_pickup))
			if is_safe_salv or _should_pickup_or_disenchant(target_pickup) == 2:
				if world_ref.has_method("request_disenchant"):
					world_ref.call("request_disenchant", entity_id, target_pickup)
			elif world_ref.has_method("request_interact"):
				world_ref.call("request_interact", entity_id, target_pickup)
		elif is_instance_valid(target_chest):
			if life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			if world_ref.has_method("request_interact"):
				world_ref.call("request_interact", entity_id, target_chest)
		return true

	if _check_loot_target_blocked(target_key, target_pos):
		if did_area_disenchant:
			_desired_dir = Vector3.ZERO
			return true
		return false

	ai_state = "farm_revive_shards"
	if to_farm.y > 1.65 and life_state == LifeState.MOUNTED:
		try_toggle_mount(false)
	var nav_farm: Vector3 = _get_stair_nav_waypoint(target_pos)
	var to_nav_farm := nav_farm - global_position
	if Vector2(to_nav_farm.x, to_nav_farm.z).length_squared() > 0.01:
		_desired_dir = Vector3(to_nav_farm.x, 0.0, to_nav_farm.z).normalized()
		if to_farm.y <= 1.65:
			_try_mount_or_spur_for_travel(farm_hdist, 28.0)
	return true


func find_nearby_2f_combat_perch(target: Combatant) -> Dictionary:
	var empty := {"valid": false, "perch_pos": Vector3.ZERO, "waypoint": Vector3.ZERO, "key": ""}
	if not is_instance_valid(target) or duo_resonance_timer > 0.0 or world_ref == null or world_ref.world_builder == null:
		return empty
	if not ("enterable_stair_entries" in world_ref.world_builder):
		return empty
	var prof: Dictionary = get_bot_behavior_profile()
	var is_skilled: bool = bool(prof.get("use_2f_cover_peek", false)) or GameConfig.bot_difficulty in ["normal", "veteran"]
	if not is_skilled:
		return empty
	var enemy_elevated: bool = (target.global_position.y - global_position.y) > 1.65
	var enemy_h_dist: float = Vector2(target.global_position.x - global_position.x, target.global_position.z - global_position.z).length()
	# Round 88: Melee Warriors in close-range brawl (<= 12m) on level ground keep fighting instead of hiking 24m for stairs!
	if get_weapon_class() == "warrior" and not enemy_elevated and enemy_h_dist <= 12.0:
		return empty
	var storm_c_2f := Vector2.ZERO
	var storm_r_2f := 650.0
	if world_ref.has_method("get_storm_center"):
		storm_c_2f = world_ref.call("get_storm_center") as Vector2
	if world_ref.has_method("get_storm_radius"):
		storm_r_2f = float(world_ref.call("get_storm_radius"))
	var now_ms_2f: int = Time.get_ticks_msec()
	var max_scan: float = 34.0 if (GameConfig.bot_difficulty == "veteran" or enemy_elevated) else 24.0
	var best_entry: Dictionary = {}
	var best_score: float = 1e9
	for idx in range(world_ref.world_builder.enterable_stair_entries.size()):
		var se_raw: Variant = world_ref.world_builder.enterable_stair_entries[idx]
		if not (se_raw is Dictionary):
			continue
		var se: Dictionary = se_raw as Dictionary
		var bpos: Vector3 = se.get("building_pos", Vector3.ZERO) as Vector3
		var stop: Vector3 = se.get("stair_top", Vector3.ZERO) as Vector3
		var p_key: String = "%.1f_%.1f" % [stop.x, stop.z]
		if _perch_2f_blacklist_until.has(p_key) and now_ms_2f < int(_perch_2f_blacklist_until[p_key]):
			continue
		if Vector2(stop.x, stop.z).distance_to(storm_c_2f) >= storm_r_2f - 6.0:
			continue
		var dy_top: float = stop.y - global_position.y
		if dy_top < 1.85 or dy_top > UPPER_LOOT_MAX_DY:
			continue
		var dist_bot: float = Vector2(bpos.x - global_position.x, bpos.z - global_position.z).length()
		if dist_bot > max_scan:
			continue
		var dist_enemy: float = Vector2(stop.x - target.global_position.x, stop.z - target.global_position.z).length()
		if dist_enemy > 48.0:
			continue
		var score: float = dist_bot + dist_enemy * 0.25
		if enemy_elevated and dist_enemy <= float(se.get("radius", 14.0)):
			score -= 18.0
		if score < best_score:
			best_score = score
			best_entry = se
	if best_entry.is_empty():
		return empty
	var perch_pos: Vector3 = best_entry.get("stair_top", Vector3.ZERO) as Vector3
	var nav_wp: Vector3 = _get_stair_nav_waypoint(perch_pos)
	return {
		"valid": true,
		"perch_pos": perch_pos,
		"waypoint": nav_wp,
		"key": "%.1f_%.1f" % [perch_pos.x, perch_pos.z]
	}


func _get_stair_nav_waypoint(target_pos: Vector3) -> Vector3:
	var dy: float = target_pos.y - global_position.y
	if dy <= 1.65 or dy > UPPER_LOOT_MAX_DY:
		return target_pos
	if world_ref == null or world_ref.world_builder == null or not ("enterable_stair_entries" in world_ref.world_builder):
		return target_pos
	var best_entry: Dictionary = {}
	var best_d: float = 999.0
	for se_raw in world_ref.world_builder.enterable_stair_entries:
		if not (se_raw is Dictionary):
			continue
		var se: Dictionary = se_raw as Dictionary
		var bpos: Vector3 = se.get("building_pos", Vector3.ZERO) as Vector3
		var brad: float = float(se.get("radius", 14.0))
		var td: float = Vector2(target_pos.x - bpos.x, target_pos.z - bpos.z).length()
		if td <= brad and td < best_d:
			best_d = td
			best_entry = se
	if best_entry.is_empty():
		return target_pos
	var stair_foot: Vector3 = best_entry.get("stair_foot", target_pos) as Vector3
	var stair_top: Vector3 = best_entry.get("stair_top", target_pos) as Vector3
	var door_front: Vector3 = best_entry.get("door_front", stair_foot) as Vector3
	var bcenter: Vector3 = best_entry.get("building_pos", target_pos) as Vector3
	var is_interior: bool = bool(best_entry.get("is_interior_stair", false))
	# AAA 2F Overhaul: Pick the closer staircase between Interior West & Exterior East (2 Ways Up!)
	if best_entry.has("alt_stair_foot") and best_entry.has("alt_stair_top"):
		var alt_foot: Vector3 = best_entry["alt_stair_foot"] as Vector3
		var alt_top: Vector3 = best_entry["alt_stair_top"] as Vector3
		var d_main_f: float = Vector2(stair_foot.x - global_position.x, stair_foot.z - global_position.z).length()
		var d_alt_f: float = Vector2(alt_foot.x - global_position.x, alt_foot.z - global_position.z).length()
		if d_alt_f + 1.2 < d_main_f:
			stair_foot = alt_foot
			stair_top = alt_top
			is_interior = false
	var d_foot: float = Vector2(stair_foot.x - global_position.x, stair_foot.z - global_position.z).length()
	if global_position.y >= stair_top.y - 1.1:
		return target_pos
	# Round 88 Fix: Gate the elevated-y clause by horizontal proximity (d_foot <= 3.5m) so bots approaching from uphill terrain never bypass door_front/stair_foot into exterior walls!
	if d_foot <= 2.3 or (global_position.y >= stair_foot.y + 0.65 and d_foot <= 3.5):
		return stair_top
	if is_interior:
		var d_center: float = Vector2(bcenter.x - global_position.x, bcenter.z - global_position.z).length()
		var d_door: float = Vector2(door_front.x - global_position.x, door_front.z - global_position.z).length()
		if d_center > 7.8 and d_door > 2.2 and not has_clear_los_to(stair_foot + Vector3(0.0, 1.0, 0.0)):
			return door_front
	return stair_foot


func _pick_new_roam_target() -> void:
	var storm_center := Vector2.ZERO
	var storm_rad := 340.0
	if world_ref != null:
		if world_ref.has_method("get_storm_center"):
			storm_center = world_ref.call("get_storm_center")
		if world_ref.has_method("get_storm_radius"):
			storm_rad = float(world_ref.call("get_storm_radius"))
	var safe_max_r := maxf(0.0, storm_rad * STORM_ROAM_CLAMP_RATIO)
	# Wave 3: Dynamically sample across ALL storm-safe GameConfig.POI_LOCATIONS (including #5 Oasis Bazaar Forge!)
	var safe_pois: Array[Dictionary] = []
	for p_raw in GameConfig.POI_LOCATIONS:
		if p_raw is Dictionary:
			var p_item: Dictionary = p_raw as Dictionary
			var pp3: Vector3 = p_item["pos"]
			if Vector2(pp3.x, pp3.z).distance_to(storm_center) <= safe_max_r + 18.0:
				safe_pois.append(p_item)
	var wx := storm_center.x
	var wz := storm_center.y
	var hunting_bounty := false
	if world_ref != null and world_ref.has_method("get_active_bounty_info"):
		var binfo: Dictionary = world_ref.call("get_active_bounty_info", entity_id)
		if bool(binfo.get("active", false)):
			var tpos: Vector3 = binfo.get("target_pos", Vector3.ZERO)
			if Vector2(tpos.x, tpos.z).distance_to(storm_center) <= safe_max_r + 12.0:
				wx = tpos.x + _rng.randf_range(-8.0, 8.0)
				wz = tpos.z + _rng.randf_range(-8.0, 8.0)
				hunting_bounty = true
	if not hunting_bounty and not safe_pois.is_empty() and _rng.randf() < 0.72:
		var poi: Dictionary = safe_pois[_rng.randi() % safe_pois.size()]
		var base: Vector3 = poi["pos"]
		var off := Vector3(_rng.randf_range(-32.0, 32.0), 0.0, _rng.randf_range(-32.0, 32.0))
		wx = base.x + off.x
		wz = base.z + off.z
	elif not hunting_bounty:
		var ang := _rng.randf_range(0.0, TAU)
		var r := sqrt(_rng.randf()) * safe_max_r
		wx = storm_center.x + cos(ang) * r
		wz = storm_center.y + sin(ang) * r
	var pt2 := Vector2(wx, wz)
	var delta_s := pt2 - storm_center
	if delta_s.length() > safe_max_r:
		pt2 = storm_center + (delta_s.normalized() * safe_max_r if safe_max_r > 0.001 else Vector2.ZERO)
	if pt2.length() > GameConfig.ISLAND_LAND_RADIUS - 20.0:
		pt2 = pt2.normalized() * (GameConfig.ISLAND_LAND_RADIUS - 20.0)
	_roam_target = Vector3(pt2.x, TerrainMath.get_height(pt2.x, pt2.y), pt2.y)


func _get_wish_move_dir() -> Vector3:
	if is_movement_locked_by_duel_countdown():
		return Vector3.ZERO
	if is_gliding:
		return _desired_dir
	if _in_combat_strafe:
		return _desired_dir * 0.82
	return _desired_dir


func _wants_jump() -> bool:
	if is_movement_locked_by_duel_countdown():
		return false
	return _want_jump


func clear_tactical_ping() -> void:
	_tactical_ping_timer = 0.0
	last_tactical_ping_type = ""


func on_team_tactical_ping(pos: Vector3, ping_type: String) -> void:
	if life_state == LifeState.ELIMINATED:
		return
	var ptype: String = ping_type.strip_edges().to_lower()
	if not (ptype in ["danger", "move", "forge", "loot", "need_heal"]):
		ptype = "move"
	var resolved_pos: Vector3 = pos
	if ptype == "forge" and world_ref != null and world_ref.has_method("find_nearest_forge"):
		var nf: ForgeStation = world_ref.call("find_nearest_forge", pos, 95.0) as ForgeStation
		if not is_instance_valid(nf):
			nf = world_ref.call("find_nearest_forge", global_position, 220.0) as ForgeStation
		if is_instance_valid(nf):
			resolved_pos = nf.global_position
	last_tactical_ping_type = ptype
	last_tactical_ping_pos = resolved_pos
	_tactical_ping_timer = 12.0
	_roam_target = resolved_pos
	_ai_timer = minf(_ai_timer, 0.05)
	if world_ref != null and ("local_player" in world_ref):
		var lp_raw: Variant = world_ref.get("local_player")
		if lp_raw is Combatant and is_instance_valid(lp_raw) and (lp_raw as Combatant).team_id == team_id:
			if life_state == LifeState.HUMAN and _emote_cd <= 0.0:
				try_emote("thanks")
				AudioManager.play_sfx_3d("duo_partner_wave", global_position, -3.5)


func _try_handle_tactical_ping_reaction(storm_center: Vector2, storm_rad: float) -> bool:
	if _tactical_ping_timer <= 0.0 or last_tactical_ping_type.is_empty():
		return false
	if Vector2(last_tactical_ping_pos.x, last_tactical_ping_pos.z).distance_to(storm_center) >= storm_rad - 6.0:
		return false
	var ping_above_2f: bool = (last_tactical_ping_pos.y - global_position.y) > 1.65
	var ping_nav_wp: Vector3 = _get_stair_nav_waypoint(last_tactical_ping_pos) if ping_above_2f else last_tactical_ping_pos
	var to_p: Vector3 = ping_nav_wp - global_position
	var h_dist: float = Vector2(last_tactical_ping_pos.x - global_position.x, last_tactical_ping_pos.z - global_position.z).length()
	var wp_h_dist: float = Vector2(to_p.x, to_p.z).length()
	var move_dir: Vector3 = Vector3(to_p.x, 0.0, to_p.z).normalized() if wp_h_dist > 0.05 else Vector3.FORWARD

	match last_tactical_ping_type:
		"danger":
			ai_state = "tactical_ping_danger"
			_visual_yaw = atan2(move_dir.x, move_dir.z)
			if (h_dist < 24.0 or ping_above_2f) and life_state == LifeState.MOUNTED:
				try_toggle_mount(false)
			elif h_dist > 48.0 and not ping_above_2f:
				_try_mount_or_spur_for_travel(h_dist, 44.0)
			if h_dist > 6.5 or ping_above_2f:
				_desired_dir = move_dir * 0.88
			else:
				_desired_dir = Vector3(-move_dir.z, 0.0, move_dir.x) * _strafe_sign * 0.55
			return true
		"move", "need_heal":
			if last_tactical_ping_type == "need_heal" and world_ref.has_method("get_alive_teammate") and world_ref.has_method("try_toss_duo_potion"):
				var ally_h: Combatant = world_ref.call("get_alive_teammate", team_id, entity_id) as Combatant
				if is_instance_valid(ally_h) and global_position.distance_to(ally_h.global_position) <= 18.0:
					world_ref.call("try_toss_duo_potion", self, ally_h)
					_tactical_ping_timer = 0.0
					last_tactical_ping_type = ""
					return false
			if h_dist > 5.0 or ping_above_2f:
				ai_state = "tactical_ping_move"
				_desired_dir = move_dir
				if not ping_above_2f:
					_try_mount_or_spur_for_travel(h_dist, 30.0)
				elif life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				return true
			_tactical_ping_timer = 0.0
			last_tactical_ping_type = ""
			return false
		"forge":
			var nf: ForgeStation = null
			if world_ref.has_method("find_nearest_forge"):
				nf = world_ref.call("find_nearest_forge", last_tactical_ping_pos, 95.0) as ForgeStation
				if not is_instance_valid(nf):
					nf = world_ref.call("find_nearest_forge", global_position, 220.0) as ForgeStation
			var fg_pos: Vector3 = nf.global_position if is_instance_valid(nf) else last_tactical_ping_pos
			if Vector2(fg_pos.x, fg_pos.z).distance_to(storm_center) >= storm_rad - 6.0:
				return false
			if is_instance_valid(nf) and nf.is_forging and nf.active_owner_team == team_id:
				_guarded_forge = nf
				_guarded_forge_was_active = true
				return false
			if is_instance_valid(nf) and ("combatants" in world_ref):
				for c_raw in world_ref.combatants.values():
					if c_raw is Combatant and is_instance_valid(c_raw):
						var ce: Combatant = c_raw as Combatant
						if ce != self and ce.team_id != team_id and ce.life_state != LifeState.ELIMINATED and ce.global_position.distance_to(fg_pos) <= 32.0:
							ai_state = "combat"
							_evaluate_combat_engagement(ce, ce.life_state == LifeState.CHICKEN, false, fg_pos, FORGE_GUARD_RADIUS)
							return true
			ai_state = "tactical_ping_forge"
			var to_fg: Vector3 = fg_pos - global_position
			var fg_d: float = Vector2(to_fg.x, to_fg.z).length()
			if fg_d > 7.5:
				_desired_dir = Vector3(to_fg.x, 0.0, to_fg.z).normalized()
				_try_mount_or_spur_for_travel(fg_d, 28.0)
			else:
				if life_state == LifeState.MOUNTED:
					try_toggle_mount(false)
				var fg_fwd: Vector3 = Vector3(to_fg.x, 0.0, to_fg.z).normalized() if fg_d > 0.2 else Vector3.FORWARD
				_desired_dir = Vector3(-fg_fwd.z, 0.0, fg_fwd.x) * _strafe_sign * 0.65
			return true
		"loot":
			ai_state = "tactical_ping_loot"
			if "pickups" in world_ref:
				var best_p: LootPickup = null
				var best_pd: float = 18.0
				for p_raw in world_ref.pickups.values():
					var p: LootPickup = p_raw as LootPickup
					if not is_instance_valid(p) or p.picked_up or _should_pickup_or_disenchant(p) <= 0:
						continue
					if absf(p.global_position.y - last_tactical_ping_pos.y) > 1.6:
						continue
					var pd: float = p.global_position.distance_to(last_tactical_ping_pos)
					if pd < best_pd:
						best_pd = pd
						best_p = p
				if is_instance_valid(best_p):
					var to_lp: Vector3 = best_p.global_position - global_position
					var lp_hd: float = Vector2(to_lp.x, to_lp.z).length()
					if lp_hd < 3.4 and absf(to_lp.y) <= 1.6:
						var want_l: int = _should_pickup_or_disenchant(best_p)
						if want_l == 1 and world_ref.has_method("request_interact"):
							world_ref.call("request_interact", entity_id, best_p)
						elif want_l == 2 and world_ref.has_method("request_disenchant"):
							world_ref.call("request_disenchant", entity_id, best_p)
						_tactical_ping_timer = 0.0
						last_tactical_ping_type = ""
					else:
						var lp_nav: Vector3 = _get_stair_nav_waypoint(best_p.global_position)
						last_loot_ping_nav_waypoint = lp_nav
						var to_lp_nav: Vector3 = lp_nav - global_position
						_desired_dir = Vector3(to_lp_nav.x, 0.0, to_lp_nav.z).normalized()
						if lp_nav.distance_to(best_p.global_position) < 0.25:
							_try_mount_or_spur_for_travel(lp_hd, 30.0)
					return true
			if world_ref.world_builder != null and "chests" in world_ref.world_builder:
				var best_ch: LootChest = null
				var best_cd: float = 18.0
				for ch_raw in world_ref.world_builder.chests:
					var ch: LootChest = ch_raw as LootChest
					if not is_instance_valid(ch) or ch.is_opened:
						continue
					if absf(ch.global_position.y - last_tactical_ping_pos.y) > 1.6:
						continue
					var cd: float = ch.global_position.distance_to(last_tactical_ping_pos)
					if cd < best_cd:
						best_cd = cd
						best_ch = ch
				if is_instance_valid(best_ch):
					var to_lc: Vector3 = best_ch.global_position - global_position
					var lc_hd: float = Vector2(to_lc.x, to_lc.z).length()
					if lc_hd < 3.4 and absf(to_lc.y) <= 1.6:
						if life_state == LifeState.MOUNTED:
							try_toggle_mount(false)
						if world_ref.has_method("request_interact"):
							world_ref.call("request_interact", entity_id, best_ch)
						_tactical_ping_timer = 0.0
						last_tactical_ping_type = ""
					else:
						var lc_nav: Vector3 = _get_stair_nav_waypoint(best_ch.global_position)
						last_loot_ping_nav_waypoint = lc_nav
						var to_lc_nav: Vector3 = lc_nav - global_position
						_desired_dir = Vector3(to_lc_nav.x, 0.0, to_lc_nav.z).normalized()
						if lc_nav.distance_to(best_ch.global_position) < 0.25:
							_try_mount_or_spur_for_travel(lc_hd, 30.0)
					return true
			if h_dist > 4.5 or (last_tactical_ping_pos.y - global_position.y) > 1.65:
				var ping_nav: Vector3 = _get_stair_nav_waypoint(last_tactical_ping_pos)
				last_loot_ping_nav_waypoint = ping_nav
				var to_pnav: Vector3 = ping_nav - global_position
				_desired_dir = Vector3(to_pnav.x, 0.0, to_pnav.z).normalized()
				if ping_nav.distance_to(last_tactical_ping_pos) < 0.25:
					_try_mount_or_spur_for_travel(h_dist, 30.0)
				return true
			_tactical_ping_timer = 0.0
			last_tactical_ping_type = ""
			return false
	return false


func react_to_ally_emote(ally_pos: Vector3) -> bool:
	if life_state != LifeState.HUMAN or _emote_cd > 0.0:
		return false
	if global_position.distance_to(ally_pos) > 28.0:
		return false
	try_emote("thanks")
	AudioManager.play_sfx_3d("duo_partner_wave", global_position, -2.5)
	return true


func get_bot_preferred_rune_for_harmony() -> String:
	match class_id:
		"warrior":
			return "shield_ward"
		"mage":
			return "phoenix_feather"
		"hunter":
			return "gale_wind_surge"
		"assassin":
			return "gale_wind_surge"
		_:
			return "shield_ward"


func get_bot_preferred_scroll_recipe() -> String:
	# Round 77: Guarantee BUILD_HARMONIES pairing for every class (fixing Assassin scroll_flame mismatch!)
	if rune_id == "gale_wind_surge" and class_id in ["hunter", "assassin"]:
		return "scroll_gale"
	if rune_id == "phoenix_feather" and class_id in ["warrior", "mage"]:
		return "scroll_flame"
	match class_id:
		"warrior":
			return "scroll_river"
		"mage":
			return "scroll_star"
		"hunter":
			return "scroll_gale"
		"assassin":
			return "scroll_star"
		_:
			return "scroll_star"


func react_to_enemy_overcharge(caster_pos: Vector3) -> bool:
	if life_state != LifeState.HUMAN:
		return false
	var dist := global_position.distance_to(caster_pos)
	if dist > 16.5:
		return false
	_evade_burst_timer = maxf(_evade_burst_timer, 2.2)
	if (rune_id == "shield_ward" or rune_id == "gale_wind_surge") and rune_cd <= 0.0:
		try_rune_ability()
		return true
	if move_ab_cd <= 0.0:
		var away := global_position - caster_pos
		away.y = 0.0
		if away.length_squared() < 0.05:
			away = Vector3(1.0, 0.0, 0.0)
		away = away.normalized()
		try_movement_ability(atan2(-away.x, -away.z), 0.30 if class_id == "mage" else 0.0)
		return true
	return true


func should_intercept_spirit_express() -> bool:
	if GameConfig.match_pace != "explore":
		return false
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN or hp < max_hp * 0.45:
		return false
	if world_ref == null or world_ref.world_builder == null:
		return false
	if not ("spirit_express_docked" in world_ref.world_builder) or not world_ref.world_builder.spirit_express_docked:
		return false
	if "_express_ticket_claimed" in world_ref and world_ref._express_ticket_claimed:
		return false
	var tr_nd: Node3D = world_ref.world_builder.spirit_express_train_node as Node3D
	if not is_instance_valid(tr_nd):
		return false
	if global_position.distance_to(tr_nd.global_position) > 125.0:
		return false
	if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", tr_nd.global_position)):
		return false
	return true


func should_hunt_tidal_treasure() -> bool:
	if GameConfig.match_pace != "explore":
		return false
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN or hp < max_hp * 0.45:
		return false
	if world_ref == null or world_ref.world_builder == null:
		return false
	if not ("tidal_treasure_active" in world_ref.world_builder) or not world_ref.world_builder.tidal_treasure_active:
		return false
	var tt_nd: Node3D = world_ref.world_builder.tidal_treasure_node as Node3D
	if not is_instance_valid(tt_nd):
		return false
	if global_position.distance_to(tt_nd.global_position) > 125.0:
		return false
	if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", tt_nd.global_position)):
		return false
	return true


func should_visit_sunflower_windmill() -> bool:
	return false


func should_ring_antique_clock() -> bool:
	return false


func should_claim_moon_parcel() -> bool:
	if GameConfig.match_pace != "explore":
		return false
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN:
		return false
	if world_ref == null or world_ref.world_builder == null:
		return false
	if not bool(world_ref.world_builder.moon_parcel_active) or bool(world_ref.world_builder.moon_parcel_falling):
		return false
	var mp_nd: Node3D = world_ref.world_builder.moon_parcel_node as Node3D
	if not is_instance_valid(mp_nd):
		return false
	if global_position.distance_to(mp_nd.global_position) > 125.0:
		return false
	if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", mp_nd.global_position)):
		return false
	return true


func should_visit_moon_shrine() -> bool:
	return false


func should_visit_paper_observatory() -> bool:
	return false


func should_visit_marsh_house() -> bool:
	return false


func should_visit_regional_shrine(shrine_id: String) -> bool:
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN:
		return false
	if island_blessing_timer > 0.0:
		return false
	if world_ref == null or world_ref.world_builder == null:
		return false
	if world_ref.has_method("is_regional_shrine_ready") and not bool(world_ref.call("is_regional_shrine_ready", shrine_id)):
		return false
	var sh_nd: Node3D = world_ref.call("get_regional_shrine_node", shrine_id) as Node3D if world_ref.has_method("get_regional_shrine_node") else null
	if not is_instance_valid(sh_nd):
		return false
	if global_position.distance_to(sh_nd.global_position) > REGIONAL_SHRINE_DETOUR_MAX:
		return false
	if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", sh_nd.global_position)):
		return false
	return true


func should_visit_frost_shrine() -> bool:
	return should_visit_regional_shrine("frost_ward")


func should_visit_oasis_shrine() -> bool:
	return should_visit_regional_shrine("oasis_sunburst")


func should_visit_caldera_shrine() -> bool:
	return should_visit_regional_shrine("caldera_ember")


func should_pursue_airship_crate() -> Node3D:
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN or hp < max_hp * 0.40:
		return null
	if world_ref == null or not ("airship_crates" in world_ref):
		return null
	var crates_arr: Variant = world_ref.get("airship_crates")
	if not (crates_arr is Array):
		return null
	var best_cr: Node3D = null
	var best_d := 145.0
	for cr_raw in crates_arr:
		if not (cr_raw is Node3D) or not is_instance_valid(cr_raw):
			continue
		var cr := cr_raw as Node3D
		if not bool(cr.get_meta("is_landed", false)) or bool(cr.get_meta("is_opened", false)):
			continue
		if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", cr.global_position)):
			continue
		var d := global_position.distance_to(cr.global_position)
		if d < best_d:
			best_d = d
			best_cr = cr
	return best_cr


func should_interact_bounty() -> Node3D:
	if life_state == LifeState.ELIMINATED or life_state == LifeState.CHICKEN or hp < max_hp * 0.65:
		return null
	if world_ref == null or world_ref.world_builder == null:
		return null
	if world_ref.has_method("can_accept_bounty_contract") and not bool(world_ref.call("can_accept_bounty_contract", self)):
		return null
	if not ("bounty_board_nodes" in world_ref.world_builder):
		return null
	var boards: Variant = world_ref.world_builder.get("bounty_board_nodes")
	if not (boards is Array):
		return null
	var best_bb: Node3D = null
	var best_d := 42.0
	for bb_raw in boards:
		if not (bb_raw is Node3D) or not is_instance_valid(bb_raw):
			continue
		var bb := bb_raw as Node3D
		if world_ref.has_method("is_pos_in_storm") and bool(world_ref.call("is_pos_in_storm", bb.global_position)):
			continue
		var d := global_position.distance_to(bb.global_position)
		if d < best_d:
			best_d = d
			best_bb = bb
	return best_bb
