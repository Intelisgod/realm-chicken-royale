class_name ContractAndForgeService
extends RefCounted

# Round 85 (Monolith Decomposition Wave 2):
# Dedicated Service for Forges, Field Anvils, Relics/Supply Drops, Loot Pickups,
# 3-Parallel Royal Contracts, and Guild Bounty Hunt Contracts extracted cleanly from game_world.gd.

var world: Node = null
var _peer_contract_slots: Dictionary = {} # actor_id -> Array[Dictionary] (Round 129 LAN Client parallel contract parity)


func _init(w: Node) -> void:
	world = w


func _l(en: String, th: String) -> String:
	return th if GameConfig.ui_language == "th" else en


static func notify_actor_onboarding(world_node: Node, actor: Node, step_id: String) -> void:
	if world_node == null or not is_instance_valid(world_node) or not is_instance_valid(actor):
		return
	var lp: Variant = world_node.get("local_player")
	if actor == lp:
		var hud_nd: Variant = world_node.get("hud")
		if hud_nd != null and hud_nd.has_method("notify_onboarding_event"):
			hud_nd.call("notify_onboarding_event", step_id)
	elif NetworkManager.is_networked and world_node.multiplayer.multiplayer_peer != null and world_node.multiplayer.is_server():
		var is_bot_v: bool = bool(actor.get("is_bot")) if ("is_bot" in actor) else false
		var eid: int = int(actor.get("entity_id")) if ("entity_id" in actor) else 0
		if not is_bot_v and eid > 1 and (eid in world_node.multiplayer.get_peers()) and world_node.has_method("_rpc_notify_onboarding_event"):
			world_node._rpc_notify_onboarding_event.rpc_id(eid, step_id)


# --- SECRET RELICS, SUPPLY DROPS & PICKUPS ---

func start_relic_unlock_local(chest_id: int, actor_name: String) -> void:
	if world.world_builder == null or chest_id < 0 or chest_id >= world.world_builder.chests.size():
		return
	var ch: LootChest = world.world_builder.chests[chest_id]
	if is_instance_valid(ch) and ch.is_secret_relic:
		ch.start_relic_unlock(ch.unlocker_id)
		AudioManager.play_sfx_3d("forge_start", ch.global_position, -2.0)
		world.spawn_aoe_ring(ch.global_position + Vector3(0.0, 0.22, 0.0), Color(0.28, 0.96, 0.70), 5.2)
	if world.hud != null:
		world.hud.push_kill_feed(_l("🏺 %s is unsealing an Ancient Relic Chest (5s) — beacon lit!", "🏺 %s กำลังปลดผนึกหีบสมบัติลับโบราณ (5 วิ) — ลำแสงสว่างขึ้นสู่ฟ้า!") % actor_name, Color(0.32, 0.98, 0.72))
		world.hud.refresh_world_status()


func update_secret_relics(delta: float) -> void:
	if world.world_builder == null:
		return
	for ch_raw in world.world_builder.secret_relics:
		var ch := ch_raw as LootChest
		if not is_instance_valid(ch) or ch.is_opened or not ch.is_unlocking:
			continue
		ch.unlock_time_left -= delta
		if ch.unlock_time_left <= 0.0:
			complete_secret_relic_unlock_authority(ch)


func complete_secret_relic_unlock_authority(ch: LootChest) -> void:
	if not is_instance_valid(ch) or ch.is_opened:
		return
	var actor_id: int = ch.unlocker_id
	var actor: Combatant = world.combatants.get(actor_id) as Combatant
	ch.mark_opened()
	if NetworkManager.is_networked:
		world._rpc_chest_opened.rpc(ch.chest_id)
	else:
		AudioManager.play_sfx_3d("relic_unlock", ch.global_position)
	if is_instance_valid(actor):
		actor.add_overcharge(18.0, "chest")
		notify_actor_onboarding(world, actor, "loot")
	var actor_class: String = actor.class_id if is_instance_valid(actor) else String(world.CLASS_KEYS[randi() % world.CLASS_KEYS.size()])
	var base: Vector3 = ch.global_position
	var rune_keys: Array = GameConfig.RUNES.keys()
	spawn_pickup_authority(base + Vector3(1.6, 0, 0.6), "weapon", actor.get_weapon_class() if is_instance_valid(actor) else actor_class, 2, 0)
	spawn_pickup_authority(base + Vector3(-1.6, 0, 0.6), "ability_upgrade", actor_class, 2, 1)
	spawn_pickup_authority(base + Vector3(0.9, 0, -1.5), "potion_hp", actor_class, 2, 1)
	spawn_pickup_authority(base + Vector3(-0.9, 0, -1.5), "potion_armor", actor_class, 2, 1)
	spawn_pickup_authority(base + Vector3(0.0, 0, 1.8), "shards", actor_class, 2, 55)
	spawn_pickup_authority(base + Vector3(0.0, 0, -2.0), "rune", String(rune_keys[randi() % rune_keys.size()]), 2, 1)
	world.spawn_vfx_burst_all(base + Vector3(0.0, 1.3, 0.0), Color(0.24, 0.96, 0.68), 2.8)
	world.spawn_aoe_ring_all(base + Vector3(0.0, 0.18, 0.0), Color(1.0, 0.84, 0.24), 5.2)
	var aname: String = actor.display_name if is_instance_valid(actor) else "Hero"
	world._push_feed_all(_l("🏺 %s unsealed an Ancient Relic Chest! (+55 Shards & Epic loot)", "🏺 %s ปลดผนึกหีบสมบัติลับโบราณสำเร็จ! (+55 Shards & สมบัติ Epic)") % aname)
	if world.local_player != null and world.local_player.entity_id == actor_id and world.hud != null and world.hud.has_method("push_combat_popup"):
		world.hud.call("push_combat_popup", _l("🏺 Ancient Relic Chest Unsealed! (Epic + 55 Shards)", "🏺 ปลดผนึกหีบสมบัติลับโบราณสำเร็จ! (Epic + 55 Shards)"), Color(0.32, 1.0, 0.72))
		if world.has_method("record_local_timeline_event"):
			world.call("record_local_timeline_event", "chest_gold", "Relic Unsealed", "เปิดหีบสมบัติลับ", 3)
	advance_royal_contract(actor_id, "loot_chests", 1.0)


func spawn_random_supply_drop_authority() -> void:
	if world.storm_zone == null:
		return
	var center2: Vector2 = world.storm_zone.next_center
	var rad: float = maxf(18.0, world.storm_zone.next_radius * 0.55)
	for _attempt in range(12):
		var ang: float = randf_range(0.0, TAU)
		var r: float = sqrt(randf()) * rad
		var x: float = center2.x + cos(ang) * r
		var z: float = center2.y + sin(ang) * r
		var y: float = TerrainMath.get_height(x, z)
		if y > 1.4:
			spawn_supply_drop_authority(Vector3(x, y, z))
			return
	spawn_supply_drop_authority(Vector3(0.0, TerrainMath.get_height(0.0, 0.0), 0.0))


func spawn_supply_drop_authority(ground_pos: Vector3) -> LootChest:
	var cid: int = world.world_builder.chests.size()
	var grounded := Vector3(ground_pos.x, TerrainMath.get_height(ground_pos.x, ground_pos.z), ground_pos.z)
	var ch: LootChest = spawn_supply_drop_local(cid, grounded)
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_spawn_supply_drop.rpc(cid, grounded)
	return ch


func spawn_supply_drop_local(chest_id: int, ground_pos: Vector3) -> LootChest:
	var ch := LootChest.new()
	ch.name = "SupplyDrop_%d" % chest_id
	ch.chest_id = chest_id
	ch.is_gold = true
	ch.is_supply_drop = true
	world.add_child(ch)
	world.world_builder.chests.append(ch)
	world.supply_drops.append(ch)

	if DisplayServer.get_name() == "headless":
		ch.position = ground_pos
	else:
		ch.position = ground_pos + Vector3(0.0, 32.0, 0.0)
		var tw: Tween = world.create_tween()
		tw.tween_property(ch, "position", ground_pos, 3.4).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
		tw.chain().tween_callback(func():
			if is_instance_valid(ch) and is_instance_valid(world):
				world.spawn_aoe_ring(ground_pos + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.80, 0.20), 4.6)
				world.spawn_vfx_burst(ground_pos + Vector3(0.0, 1.0, 0.0), Color(1.0, 0.84, 0.24), 2.2)
				AudioManager.play_sfx_3d("forge_complete", ground_pos)
		)

	AudioManager.play_sfx("ping_beacon", -3.0)
	if world.hud != null:
		world.hud.push_kill_feed(_l("✨ A Legendary Supply Drop has landed! Check the golden star on the map", "✨ หีบ Supply Drop ระดับตำนานตกลงจากฟ้า! ดูดาวสีทองบนแผนที่"))
		world.hud.refresh_world_status()
	return ch


func spawn_pickup_authority(pos: Vector3, kind: String, class_id: String, rarity: int, amount: int, preserve_y: bool = false) -> LootPickup:
	var pid: int = world._next_pickup_id
	world._next_pickup_id += 1
	var th: float = TerrainMath.get_height(pos.x, pos.z)
	var over_water_deck: bool = (th < GameConfig.WATER_LEVEL + 0.1 and pos.y >= GameConfig.WATER_LEVEL + 0.15)
	var final_y: float = pos.y if (preserve_y or over_water_deck or pos.y > th + 1.8) else th
	var grounded := Vector3(pos.x, final_y, pos.z)
	spawn_pickup_local(pid, grounded, kind, class_id, rarity, amount)
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_spawn_pickup.rpc(pid, grounded, kind, class_id, rarity, amount)
	return world.pickups.get(pid) as LootPickup


func spawn_pickup_local(pid: int, pos: Vector3, kind: String, class_id: String, rarity: int, amount: int) -> void:
	var p := LootPickup.new()
	p.pickup_id = pid
	p.kind = kind
	p.class_id = class_id
	p.rarity = rarity
	p.amount = amount
	p.position = pos
	world.add_child(p)
	world.pickups[pid] = p


func handle_pickup_authority(actor_id: int, pid: int, disenchant: bool) -> void:
	var p: LootPickup = world.pickups.get(pid)
	var actor: Combatant = world.combatants.get(actor_id)
	if p == null or not is_instance_valid(p) or p.picked_up or actor == null:
		return
	p.picked_up = true

	if disenchant:
		var val: int = p.get_disenchant_value()
		if val <= 0:
			val = 20
		actor.add_shards(val)
		notify_actor_onboarding(world, actor, "disenchant")
		if NetworkManager.is_networked:
			world._rpc_play_sfx_pos.rpc("disenchant", p.global_position)
		else:
			AudioManager.play_sfx_3d("disenchant", p.global_position)
	else:
		notify_actor_onboarding(world, actor, "loot")
		match p.kind:
			"weapon":
				if p.class_id != actor.get_weapon_class() and GameConfig.CLASSES.has(p.class_id):
					# Weapon swap (any class, any weapon type): drop the held weapon where the new one lay.
					var old_p: LootPickup = world._spawn_pickup_authority(p.global_position, "weapon", actor.get_weapon_class(), actor.weapon_rarity, actor.get_weapon_drop_amount())
					if is_instance_valid(old_p):
						old_p.set_meta("drop_owner_id", actor_id)
						old_p.set_meta("drop_owner_grace_until_ms", Time.get_ticks_msec() + 2500)
					actor.equip_weapon_pickup_authority(p)
					actor.fire_cd = maxf(actor.fire_cd, 0.25)
				elif p.get_weapon_power() > actor.get_weapon_power():
					actor.equip_weapon_pickup_authority(p)
				else:
					actor.add_shards(25)
			"ability_upgrade":
				if p.rarity > actor.ability_rarity:
					actor.ability_rarity = p.rarity
				else:
					actor.add_shards(20)
			"potion_hp":
				actor.hp_potions = mini(5, actor.hp_potions + 1)
			"potion_armor":
				actor.armor_potions = mini(5, actor.armor_potions + 1)
			"shards":
				actor.add_shards(p.amount)
			"chicken_trophy":
				actor.add_shards(p.amount)
				actor.hp = minf(actor.max_hp, actor.hp + 300.0)
				if world != null and "boss_chicken_service" in world and world.boss_chicken_service != null:
					world.boss_chicken_service.record_trophy_gleam()
				AudioManager.play_sfx_3d("trophy_pickup_gleam", p.global_position, -1.5)
			"rune":
				if actor.rune_id == p.class_id:
					actor.shards += 25
				else:
					actor.rune_id = p.class_id
					actor.rune_cd = minf(actor.rune_cd, 2.0)
					actor.refresh_build_harmony_authority(true)
			"scroll":
				if GameConfig.SPIRIT_SCROLLS.has(p.class_id):
					actor.apply_spirit_scroll(p.class_id)
					actor.refresh_build_harmony_authority(true)
		var pk_sfx: String = "townhouse_plaza_bell" if bool(p.get_meta("upper_floor_bonus_pickup", false)) else "pickup_loot"
		if NetworkManager.is_networked:
			world._rpc_play_sfx_pos.rpc(pk_sfx, p.global_position)
		else:
			AudioManager.play_sfx_3d(pk_sfx, p.global_position)

	actor.sync_inventory_now()
	remove_pickup_local(pid)
	if NetworkManager.is_networked:
		world._rpc_remove_pickup.rpc(pid)


func remove_pickup_local(pid: int) -> void:
	var p: LootPickup = world.pickups.get(pid)
	if p != null and is_instance_valid(p):
		p.queue_free()
	world.pickups.erase(pid)


# --- FORGE UI, FIELD ANVIL & CRAFTING ---

func open_forge_ui(forge: ForgeStation) -> void:
	if world.match_ended or world.local_player == null:
		return
	if is_instance_valid(forge) and forge.can_stoke_bellows(world.local_player.entity_id, world.local_player.team_id):
		request_forge_stoke(world.local_player, forge)
		return
	if world.forge_ui == null:
		return
	world.local_player.set_ui_blocked(true)
	world.forge_ui.open_forge(forge, world.local_player, world.has_eliminated_teammate(world.local_player.team_id))


func find_forge_by_id(forge_id: String) -> ForgeStation:
	if world.world_builder != null:
		for f_raw in world.world_builder.forges:
			var f := f_raw as ForgeStation
			if is_instance_valid(f) and f.forge_id == forge_id:
				return f
	for fa_raw in world.active_field_anvils:
		if is_instance_valid(fa_raw) and (fa_raw as ForgeStation).forge_id == forge_id:
			return fa_raw as ForgeStation
	return null


func spawn_field_anvil_authority(owner_id: int, _owner_team: int, deploy_pos: Vector3, owner_name: String = "Hero") -> ForgeStation:
	var gy: float = TerrainMath.get_height(deploy_pos.x, deploy_pos.z)
	var final_y: float = maxf(gy, GameConfig.WATER_LEVEL + 0.35)
	if world.is_inside_tree() and world.get_world_3d() != null:
		var sp_anv: PhysicsDirectSpaceState3D = world.get_world_3d().direct_space_state
		if sp_anv != null:
			var anv_ex: Array[RID] = []
			for cc_ex in world.combatants.values():
				if cc_ex is Combatant and is_instance_valid(cc_ex):
					var crid: RID = (cc_ex as Combatant).get_rid()
					if crid.is_valid():
						anv_ex.append(crid)
			var fq := PhysicsRayQueryParameters3D.create(deploy_pos + Vector3(0.0, 1.35, 0.0), deploy_pos + Vector3(0.0, -3.5, 0.0), 1)
			fq.collide_with_areas = false
			fq.collide_with_bodies = true
			fq.exclude = anv_ex
			var fres: Dictionary = sp_anv.intersect_ray(fq)
			if not fres.is_empty():
				var hit_y: float = float((fres["position"] as Vector3).y)
				if hit_y >= GameConfig.WATER_LEVEL + 0.20:
					final_y = hit_y
	var final_pos := Vector3(deploy_pos.x, final_y, deploy_pos.z)
	var fid := "field_anvil_%d_%d" % [owner_id, Time.get_ticks_msec()]
	var anvil: ForgeStation = spawn_field_anvil_local(fid, owner_id, final_pos, owner_name)
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_spawn_field_anvil.rpc(fid, owner_id, final_pos, owner_name)
	world.spawn_aoe_ring_all(final_pos + Vector3(0.0, 0.25, 0.0), Color(0.36, 0.96, 1.0), 4.2)
	world._push_feed_all(_l("⚒️ %s deployed a portable Field Anvil (45s)!", "⚒️ %s กางทั่งหลอมพกพา (Field Anvil • 45 วิ)!") % owner_name)
	return anvil


func spawn_field_anvil_local(fid: String, owner_id: int, final_pos: Vector3, _owner_name: String = "Hero") -> ForgeStation:
	var anvil := ForgeStation.new()
	anvil.name = "FieldAnvil_%s" % fid
	anvil.forge_id = fid
	anvil.forge_name = "Field Anvil"
	anvil.is_field_anvil = true
	anvil.field_anvil_ttl = ForgeStation.FIELD_ANVIL_TTL
	anvil.field_anvil_owner_id = owner_id
	anvil.position = final_pos
	world.add_child(anvil)
	anvil.craft_completed.connect(world._on_forge_craft_completed)
	world.active_field_anvils.append(anvil)
	AudioManager.play_sfx_3d("field_anvil_deploy_clang", final_pos + Vector3(0.0, 1.0, 0.0), -1.0)
	if world.local_player != null and owner_id == world.local_player.entity_id and world.hud != null and world.hud.has_method("push_combat_popup"):
		world.hud.call("push_combat_popup", _l("⚒️ Field Anvil deployed! Press [E] to craft potions, reroll runes, or ascend scrolls", "⚒️ กางทั่งหลอมพกพาแล้ว! กด [E] เพื่อหลอมน้ำยา/รีโรลรูน/ยกระดับคัมภีร์"), Color(0.46, 0.96, 1.0))
	if world.hud != null:
		world.hud.refresh_world_status()
	return anvil


func request_forge_stoke(actor: Combatant, forge: ForgeStation) -> Dictionary:
	if not is_instance_valid(actor) or not is_instance_valid(forge):
		return {"ok": false}
	if not forge.can_stoke_bellows(actor.entity_id, actor.team_id):
		return {"ok": false, "remaining_sec": maxf(0.0, forge.craft_duration - forge.craft_elapsed)}
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		world._rpc_request_forge_stoke.rpc_id(1, actor.entity_id, forge.forge_id)
		return {"ok": true, "pending": true, "shaved_sec": ForgeStation.BELLOWS_STOKE_SHAVE_SEC}
	var is_ally_stoke: bool = (actor.entity_id != forge.active_owner_id)
	var res: Dictionary = forge.try_stoke_bellows(actor.entity_id, actor.team_id)
	if bool(res.get("ok", false)):
		world.spawn_aoe_ring(forge.global_position + Vector3(0.0, 1.15, 0.0), Color(1.0, 0.72, 0.24), 3.4)
		world._vfx_spawn_petal_motes(forge.global_position + Vector3(0.0, 1.5, 0.0), Color(1.0, 0.80, 0.28), 10, 2.2, 1.6, 0.85)
		if is_ally_stoke:
			AudioManager.play_sfx_3d("ally_forge_stoke_sync", forge.global_position + Vector3(0.0, 1.2, 0.0), -1.5)
		if actor == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
			var stoke_msg := (_l("🤝 Stoked partner's Forge bellows! (-2.0s • %.1fs left)", "🤝 ช่วยเร่งไฟเตาหลอมให้คู่หูสำเร็จ! (-2.0 วิ • เหลือ %.1f วิ)") if is_ally_stoke else _l("🔥 Stoked Forge bellows! (-2.0s • %.1fs left)", "🔥 เร่งไฟเตาหลอมสำเร็จ! (-2.0 วิ • เหลือ %.1f วิ)")) % float(res.get("remaining_sec", 0.0))
			world.hud.call("push_combat_popup", stoke_msg, Color(0.45, 0.94, 0.78) if is_ally_stoke else Color(1.0, 0.82, 0.30))
		if NetworkManager.is_networked and world.multiplayer.is_server():
			world._rpc_forge_stoke_fx.rpc(forge.forge_id, actor.entity_id, forge.craft_elapsed)
	return res


func update_forge_threat_monitor(delta: float) -> void:
	if world._forge_threat_cd > 0.0:
		world._forge_threat_cd = maxf(0.0, world._forge_threat_cd - delta)
	var clear_status := {"under_threat": false, "forge_name": "", "nearest_enemy_dist": 999.0}
	if world.match_ended or world.world_builder == null or not is_instance_valid(world.local_player):
		world._forge_threat_status = clear_status
		return
	var best_forge: ForgeStation = null
	var best_dist: float = world.FORGE_THREAT_RADIUS + 0.01
	for f_raw in world.world_builder.forges:
		var f := f_raw as ForgeStation
		if not is_instance_valid(f) or not f.is_forging:
			continue
		if f.active_owner_id != world.local_player.entity_id and f.active_owner_team != world.local_player.team_id:
			continue
		for c_raw in world.combatants.values():
			var c := c_raw as Combatant
			if not is_instance_valid(c) or c.life_state == Combatant.LifeState.ELIMINATED:
				continue
			if c.team_id == world.local_player.team_id:
				continue
			var d: float = c.global_position.distance_to(f.global_position)
			if d <= world.FORGE_THREAT_RADIUS and d < best_dist:
				best_dist = d
				best_forge = f
	if is_instance_valid(best_forge):
		world._forge_threat_status = {
			"under_threat": true,
			"forge_name": best_forge.forge_name,
			"nearest_enemy_dist": snappedf(best_dist, 0.1)
		}
		if world._forge_threat_cd <= 0.0:
			world._forge_threat_cd = world.FORGE_THREAT_ALERT_COOLDOWN
			AudioManager.play_sfx("forge_threat_alarm", -2.5)
			if world.hud != null and world.hud.has_method("show_forge_threat_alert"):
				world.hud.call("show_forge_threat_alert", best_forge.forge_name, best_dist)
	else:
		world._forge_threat_status = clear_status


func request_forge_craft(forge: ForgeStation, craft_type: String, actor: Combatant = null) -> bool:
	var target_actor: Combatant = actor if is_instance_valid(actor) else world.local_player
	if not is_instance_valid(target_actor) or not is_instance_valid(forge) or forge.is_forging:
		return false
	if not ForgeStation.CRAFT_RECIPES.has(craft_type):
		return false
	var check: Dictionary = ForgeStation.can_actor_craft_recipe(craft_type, target_actor)
	if not bool(check.get("ok", false)):
		if target_actor == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", "⚠️ %s" % String(check.get("reason", _l("Cannot craft this recipe", "ไม่สามารถหลอมสูตรนี้ได้"))), Color(1.0, 0.56, 0.34))
		return false
	var cost: int = int(ForgeStation.CRAFT_RECIPES[craft_type]["cost"])
	if target_actor.shards < cost:
		if target_actor == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", _l("⚠️ Not enough Shards! Need %d Shards", "⚠️ Shards ไม่พอ! ต้องการ %d Shards") % cost, Color(1.0, 0.56, 0.34))
		return false
	if craft_type == "resurrect" and not world.has_eliminated_teammate(target_actor.team_id):
		return false
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		world._rpc_request_forge_craft.rpc_id(1, forge.forge_id, target_actor.entity_id, craft_type)
		return true
	start_forge_craft_authority(forge.forge_id, target_actor.entity_id, craft_type)
	return forge.is_forging and forge.active_craft_type == craft_type and forge.active_owner_id == target_actor.entity_id


func start_forge_craft_authority(forge_id: String, actor_id: int, craft_type: String) -> void:
	var forge: ForgeStation = find_forge_by_id(forge_id)
	var actor: Combatant = world.combatants.get(actor_id)
	if forge == null or actor == null or forge.is_forging:
		return
	if not ForgeStation.CRAFT_RECIPES.has(craft_type):
		return
	var check: Dictionary = ForgeStation.can_actor_craft_recipe(craft_type, actor)
	if not bool(check.get("ok", false)):
		if actor == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", "⚠️ %s" % String(check.get("reason", _l("Cannot craft this recipe", "ไม่สามารถหลอมสูตรนี้ได้"))), Color(1.0, 0.56, 0.34))
		return
	var cost: int = int(ForgeStation.CRAFT_RECIPES[craft_type]["cost"])
	if actor.shards < cost:
		return
	if craft_type == "resurrect" and not world.has_eliminated_teammate(actor.team_id):
		return

	actor.shards -= cost
	actor.sync_inventory_now()
	forge.begin_craft(craft_type, actor_id, actor.team_id, actor)
	notify_actor_onboarding(world, actor, "forge")
	if craft_type == "resurrect":
		world.duo_forge_revives_started += 1
		if is_instance_valid(world.local_player) and world.local_player.life_state == Combatant.LifeState.ELIMINATED and world.local_player.team_id == actor.team_id:
			AudioManager.play_sfx("duo_revive_in_progress", -2.0)
			if world.hud != null and world.hud.has_method("push_combat_popup"):
				world.hud.call("push_combat_popup", _l("🔥 Your partner is resurrecting you at %s!", "🔥 คู่หูกำลังชุบชีวิตคุณที่ %s!") % forge.forge_name, Color(1.0, 0.84, 0.32))
	if NetworkManager.is_networked:
		world._rpc_forge_started.rpc(forge_id, craft_type, actor_id, actor.team_id)


func on_forge_craft_completed(forge: ForgeStation, craft_type: String, owner_id: int, owner_team: int) -> void:
	if NetworkManager.is_networked:
		world._rpc_forge_finished.rpc(forge.forge_id)
	var actor: Combatant = world.combatants.get(owner_id)
	var cls: String = actor.class_id if actor != null else "warrior"
	var drop_pos: Vector3 = forge.global_position + Vector3(2.4, 0.0, 2.4)

	match craft_type:
		"weapon":
			spawn_pickup_authority(drop_pos, "weapon", actor.get_weapon_class() if is_instance_valid(actor) else cls, 3, 0)
		"ability":
			spawn_pickup_authority(drop_pos, "ability_upgrade", cls, 3, 1)
		"potions":
			var hp_overflow := 2
			var arm_overflow := 2
			var hp_pocketed := 0
			var arm_pocketed := 0
			if is_instance_valid(actor) and actor.life_state != Combatant.LifeState.ELIMINATED:
				hp_pocketed = mini(2, maxi(0, 5 - actor.hp_potions))
				arm_pocketed = mini(2, maxi(0, 5 - actor.armor_potions))
				actor.hp_potions = mini(5, actor.hp_potions + hp_pocketed)
				actor.armor_potions = mini(5, actor.armor_potions + arm_pocketed)
				actor.sync_inventory_now()
				hp_overflow = 2 - hp_pocketed
				arm_overflow = 2 - arm_pocketed
			var hp_offs := [Vector3(0.8, 0, 0), Vector3(0.0, 0, 0.8)]
			for hi in range(hp_overflow):
				spawn_pickup_authority(drop_pos + hp_offs[hi], "potion_hp", cls, 1, 1)
			var arm_offs := [Vector3(-0.8, 0, 0.6), Vector3(0.0, 0, -0.8)]
			for ai in range(arm_overflow):
				spawn_pickup_authority(drop_pos + arm_offs[ai], "potion_armor", cls, 1, 1)
			if actor == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
				if hp_overflow == 0 and arm_overflow == 0:
					world.hud.call("push_combat_popup", _l("🧪 Potions forged! Auto-stashed (+%d HP / +%d Armor)", "🧪 หลอมยาเสร็จแล้ว! เก็บเข้ากระเป๋าอัตโนมัติ (+%d HP / +%d เกราะ)") % [hp_pocketed, arm_pocketed], Color(0.42, 0.98, 0.68))
				else:
					world.hud.call("push_combat_popup", _l("🧪 Potions forged! Stashed (+%d/+%d) • Overflow dropped by Forge", "🧪 หลอมยาเสร็จแล้ว! เก็บเข้ากระเป๋า (+%d/+%d) • ส่วนเกินตกข้างเตาหลอม") % [hp_pocketed, arm_pocketed], Color(1.0, 0.90, 0.42))
		"resurrect":
			for c in world.combatants.values():
				if is_instance_valid(c) and c.team_id == owner_team and c.life_state == Combatant.LifeState.ELIMINATED:
					c.resurrect_at_forge_authority(forge.global_position)
					world.spawn_resurrect_beam_all(forge.global_position)
					world._push_feed_all(_l("✨ %s was resurrected at %s!", "✨ %s คืนชีพที่ %s แล้ว!") % [c.display_name, forge.forge_name])
					break
		"starforge_awaken":
			if is_instance_valid(actor) and actor.apply_starforged_weapon_authority():
				actor.add_overcharge(35.0, "starforge")
				advance_royal_contract(actor.entity_id, "starforged_craft", 1.0)
				AudioManager.play_sfx_3d("forge_mythic_ascend", forge.global_position + Vector3(0.0, 1.8, 0.0), -1.0)
				world.spawn_aoe_ring_all(forge.global_position + Vector3(0.0, 0.45, 0.0), Color(1.0, 0.88, 0.34), 6.2)
				world.spawn_aoe_ring_all(forge.global_position + Vector3(0.0, 0.65, 0.0), Color(0.42, 0.92, 1.0), 4.6)
				world._vfx_spawn_petal_motes(actor.global_position + Vector3(0.0, 1.7, 0.0), Color(1.0, 0.90, 0.42), 18, 3.2, 2.2, 1.3)
				world._vfx_spawn_petal_motes(actor.global_position + Vector3(0.0, 1.5, 0.0), Color(0.46, 0.92, 1.0), 14, 2.8, 2.0, 1.2)
				world._push_feed_all(_l("✨ %s awakened a ★ STARFORGED weapon!", "✨ %s ปลุกพลังอาวุธระดับ ★ STARFORGED สำเร็จ!") % actor.display_name)
				if actor == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
					world.hud.call("push_combat_popup", _l("✨ Weapon Awakened ★ STARFORGED! (+6% DMG • -6% Fire CD • +35% Overcharge)", "✨ อาวุธปลุกพลัง ★ STARFORGED! (+6% DMG • -6% Fire CD • +35% Overcharge)"), Color(1.0, 0.90, 0.36))
		"scroll_flame", "scroll_river", "scroll_gale", "scroll_star":
			var sc_id: String = String(ForgeStation.CRAFT_RECIPES[craft_type].get("scroll_id", "flame_scroll"))
			if is_instance_valid(actor):
				actor.apply_spirit_scroll(sc_id)
				var sdef: Dictionary = GameConfig.SPIRIT_SCROLLS.get(sc_id, {})
				world.spawn_aoe_ring(forge.global_position + Vector3(0.0, 0.55, 0.0), sdef.get("color", Color(1.0, 0.84, 0.34)), 4.8)
				world._vfx_spawn_petal_motes(actor.global_position + Vector3(0.0, 1.6, 0.0), sdef.get("color", Color(1.0, 0.84, 0.34)), 14, 2.6, 1.8, 1.1)
			AudioManager.play_sfx_3d("forge_scroll_craft", forge.global_position + Vector3(0.0, 1.6, 0.0), -2.0)
		"rune_overclock":
			if is_instance_valid(actor):
				actor.apply_rune_overclock_authority()
				world.spawn_aoe_ring_all(actor.global_position + Vector3(0.0, 0.55, 0.0), Color(0.54, 0.78, 1.0), 4.8)
				world._vfx_spawn_petal_motes(actor.global_position + Vector3(0.0, 1.5, 0.0), Color(0.62, 0.88, 1.0), 14, 2.6, 1.8, 1.1)
		"storm_ward_elixir":
			if is_instance_valid(actor):
				actor.apply_storm_ward_elixir_authority(Combatant.STORM_WARD_DURATION, Combatant.STORM_WARD_OVERSHIELD)
				world.spawn_aoe_ring_all(actor.global_position + Vector3(0.0, 0.55, 0.0), Color(0.32, 0.96, 1.0), 5.2)
				world._vfx_spawn_petal_motes(actor.global_position + Vector3(0.0, 1.5, 0.0), Color(0.56, 0.98, 1.0), 18, 2.8, 2.2, 1.2)
		"scroll_ascension":
			if is_instance_valid(actor):
				actor.apply_scroll_ascension_authority()
				world.spawn_aoe_ring_all(actor.global_position + Vector3(0.0, 0.60, 0.0), Color(1.0, 0.86, 0.32), 5.4)
				world._vfx_spawn_petal_motes(actor.global_position + Vector3(0.0, 1.6, 0.0), Color(1.0, 0.92, 0.44), 16, 2.8, 2.2, 1.2)
			AudioManager.play_sfx_3d("forge_scroll_craft", forge.global_position + Vector3(0.0, 1.6, 0.0), -1.5)

	if craft_type != "starforge_awaken":
		world._push_feed_all(_l("%s finished forging %s!", "%s หลอม %s เสร็จแล้ว!") % [forge.forge_name, String(ForgeStation.CRAFT_RECIPES[craft_type]["thai"]) if GameConfig.ui_language == "th" else GameConfig.tr_ui("forge_rec_%s_title" % craft_type, craft_type.capitalize())])
	if is_instance_valid(actor):
		if craft_type != "starforge_awaken":
			actor.add_overcharge(24.0, "forge")
		if actor == world.local_player:
			world.local_forges_crafted += 1
			if craft_type == "resurrect":
				world.local_duo_assists += 1
		if forge.last_craft_was_stoked:
			actor.apply_forge_ember_rush_authority(forge.forge_name)
	if actor == world.local_player and craft_type in ["weapon", "ability"] and world.hud != null and world.hud.has_method("push_combat_popup"):
		world.hud.call("push_combat_popup", _l("🔥 Forging complete! Press [E] to pick up loot by the Forge", "🔥 หลอมสำเร็จ! กด [E] เก็บไอเทมข้างเตาหลอม"), Color(1.0, 0.90, 0.42))
	if is_instance_valid(actor) and not actor.first_forge_perk_done:
		actor.first_forge_perk_done = true
		actor.grant_perk_point(_l("Forge craft complete!", "หลอม Forge สำเร็จ!"))
	advance_royal_contract(owner_id, "forge_item", 1.0)


# --- 3-PARALLEL ROYAL CONTRACTS ---

func get_royal_contract_pool() -> Array:
	var pool: Array = []
	var seen_ids: Dictionary = {}
	for c_raw in GameConfig.ROYAL_CONTRACTS:
		var cid := String((c_raw as Dictionary).get("id", ""))
		if not seen_ids.has(cid):
			seen_ids[cid] = true
			pool.append(c_raw)
	for ex_raw in world.EXTRA_ROYAL_CONTRACTS:
		var cid := String((ex_raw as Dictionary).get("id", ""))
		if not seen_ids.has(cid):
			seen_ids[cid] = true
			pool.append(ex_raw)
	return pool


func get_contracts_for_slot(slot_name: String) -> Array:
	var out: Array = []
	for c_raw in get_royal_contract_pool():
		var cd: Dictionary = c_raw as Dictionary
		if String(cd.get("slot", "world")) == slot_name:
			out.append(cd)
	if out.is_empty():
		out = get_royal_contract_pool()
	return out


func _build_parallel_slots_array() -> Array[Dictionary]:
	var slots: Array[Dictionary] = []
	for slot_name in GameConfig.ROYAL_CONTRACT_SLOTS:
		var sp: Array = get_contracts_for_slot(String(slot_name))
		if sp.is_empty():
			continue
		var cdef: Dictionary = sp[0] as Dictionary
		slots.append({
			"slot": String(slot_name),
			"slot_idx": 0,
			"id": String(cdef["id"]),
			"icon": String(cdef["icon"]),
			"thai": String(cdef["thai"]),
			"en": String(cdef.get("en", cdef["thai"])),
			"progress": 0.0,
			"target": int(cdef["target"]),
			"shards": int(cdef.get("shards", 75)),
			"armor": float(cdef.get("armor", 150.0)),
			"career_xp": int(cdef.get("career_xp", 40)),
			"perk": bool(cdef.get("perk", false)),
			"completed": 0
		})
	return slots


func init_parallel_contract_slots() -> void:
	world.active_contract_slots = _build_parallel_slots_array()
	_peer_contract_slots.clear()


func get_peer_parallel_slots(actor_id: int) -> Array[Dictionary]:
	if world.local_player != null and actor_id == world.local_player.entity_id:
		if world.active_contract_slots.is_empty():
			world.active_contract_slots = _build_parallel_slots_array()
		return world.active_contract_slots
	if not _peer_contract_slots.has(actor_id):
		_peer_contract_slots[actor_id] = _build_parallel_slots_array()
	return _peer_contract_slots[actor_id] as Array[Dictionary]


func get_parallel_contract_slots() -> Array[Dictionary]:
	if GameConfig.match_mode == "duel_1v1":
		return []
	if world.active_contract_slots.is_empty():
		init_parallel_contract_slots()
	return world.active_contract_slots


func get_active_contract_info() -> Dictionary:
	var pool := get_royal_contract_pool()
	if GameConfig.match_mode == "duel_1v1" or pool.is_empty():
		return {}
	if world.active_contract_slots.is_empty():
		init_parallel_contract_slots()
	var cdef: Dictionary = pool[world.active_contract_idx % pool.size()]
	return {
		"id": String(cdef["id"]),
		"icon": String(cdef["icon"]),
		"thai": String(cdef["thai"]),
		"en": String(cdef.get("en", cdef["thai"])),
		"progress": world.active_contract_progress,
		"target": int(cdef["target"]),
		"completed_count": world.completed_contracts_count,
		"parallel_slots": world.active_contract_slots
	}


func get_peer_contract_state(actor_id: int) -> Dictionary:
	if not world._peer_contracts.has(actor_id):
		if world.local_player != null and actor_id == world.local_player.entity_id:
			world._peer_contracts[actor_id] = {"idx": world.active_contract_idx, "progress": world.active_contract_progress, "completed": world.completed_contracts_count}
		else:
			world._peer_contracts[actor_id] = {"idx": 0, "progress": 0.0, "completed": 0}
	return world._peer_contracts[actor_id]


func advance_royal_contract(actor_id: int, contract_kind: String, delta_val: float = 1.0) -> void:
	var pool := get_royal_contract_pool()
	if GameConfig.match_mode == "duel_1v1" or world.match_ended or pool.is_empty():
		return
	var is_host: bool = (not NetworkManager.is_networked) or world.multiplayer.is_server()
	if not is_host:
		return
	var actor: Combatant = world.combatants.get(actor_id) as Combatant
	if not is_instance_valid(actor) or actor.is_bot:
		return
	if world.local_player != null and actor_id == world.local_player.entity_id:
		if contract_kind == "elemental_combo":
			world.local_elemental_combos += int(maxf(1.0, delta_val))
		elif contract_kind == "perfect_dodge":
			world.local_perfect_dodges += int(maxf(1.0, delta_val))
		elif contract_kind == "bounty_complete":
			world.local_bounties_completed += int(maxf(1.0, delta_val))
		elif contract_kind == "starforged_craft":
			world.local_starforged_crafted += int(maxf(1.0, delta_val))
		if world.has_method("record_local_timeline_event"):
			match contract_kind:
				"claim_elim":
					if actor.kills >= 3:
						world.call("record_local_timeline_event", "multi_kill", "%d-Kill Streak!" % actor.kills, "สังหารต่อเนื่อง %d!" % actor.kills, 4)
					else:
						world.call("record_local_timeline_event", "elim", "Elimination #%d" % maxi(1, actor.kills), "สังหารศัตรู #%d" % maxi(1, actor.kills), 2)
				"forge_item":
					world.call("record_local_timeline_event", "forge_craft", "Forged Gear", "หลอมอาวุธ/ไอเท็ม", 2)
				"starforged_craft":
					world.call("record_local_timeline_event", "starforge", "Starforged!", "ปลุกพลัง Starforged!", 4)
				"claim_shrine":
					world.call("record_local_timeline_event", "shrine_claim", "Shrine Blessing", "รับพรศาลเจ้า", 2)
				"slay_boss":
					world.call("record_local_timeline_event", "boss_slay", "World Boss Slain!", "โค่นบอสโลก!", 5)
		# Round 85: Also advance Daily & Weekly Deterministic Rotating Contracts for local player!
		if GameConfig.has_method("advance_rotating_contracts"):
			var rot_done: Array = GameConfig.call("advance_rotating_contracts", contract_kind, delta_val, false) as Array
			for r_entry in rot_done:
				var rd: Dictionary = r_entry as Dictionary
				if world.hud != null and world.hud.has_method("push_combat_popup"):
					var r_tag: String = "WEEKLY" if String(rd.get("slot", "daily")) == "weekly" else "DAILY"
					var r_title: String = String(rd.get("title_en", rd.get("title_th", ""))) if GameConfig.ui_language == "en" else String(rd.get("title_th", ""))
					world.hud.call("push_combat_popup", "🏅 [%s] %s (+%d Career XP!)" % [r_tag, r_title, int(rd.get("xp", 120))], Color(1.0, 0.90, 0.36))

	var is_local_actor: bool = (world.local_player != null and actor_id == world.local_player.entity_id)
	var peer_slots: Array[Dictionary] = get_peer_parallel_slots(actor_id)
	for slot_d in peer_slots:
		if String(slot_d.get("id", "")) != contract_kind:
			continue
		var s_prog: float = float(slot_d.get("progress", 0.0)) + delta_val
		var s_tgt: float = float(slot_d.get("target", 1))
		if s_prog >= s_tgt:
			var s_xp: int = int(slot_d.get("career_xp", 40))
			var s_rw_sh: int = int(slot_d.get("shards", 75))
			var s_rw_ar: float = float(slot_d.get("armor", 150.0))
			var s_rw_perk: bool = bool(slot_d.get("perk", false))
			var done_title: String = String(slot_d.get("thai", "")) if GameConfig.ui_language == "th" else String(slot_d.get("en", slot_d.get("thai", "")))
			var done_slot_tag: String = String(slot_d.get("slot", "world")).to_upper()
			if is_local_actor:
				world.local_contract_xp_earned += s_xp
			slot_d["completed"] = int(slot_d.get("completed", 0)) + 1
			var slot_pool: Array = get_contracts_for_slot(String(slot_d.get("slot", "world")))
			var next_si: int = (int(slot_d.get("slot_idx", 0)) + 1) % maxi(1, slot_pool.size())
			var next_def: Dictionary = slot_pool[next_si] as Dictionary
			slot_d["slot_idx"] = next_si
			slot_d["id"] = String(next_def["id"])
			slot_d["icon"] = String(next_def["icon"])
			slot_d["thai"] = String(next_def["thai"])
			slot_d["en"] = String(next_def.get("en", next_def["thai"]))
			slot_d["progress"] = 0.0
			slot_d["target"] = int(next_def["target"])
			slot_d["shards"] = int(next_def.get("shards", 75))
			slot_d["armor"] = float(next_def.get("armor", 150.0))
			slot_d["career_xp"] = int(next_def.get("career_xp", 40))
			slot_d["perk"] = bool(next_def.get("perk", false))
			var st_chk := get_peer_contract_state(actor_id)
			var primary_id := String((pool[int(st_chk["idx"]) % pool.size()] as Dictionary)["id"])
			if primary_id != contract_kind:
				st_chk["completed"] = int(st_chk.get("completed", 0)) + 1
				if is_local_actor:
					world.completed_contracts_count += 1
				actor.add_shards(s_rw_sh)
				actor.armor = minf(actor.max_armor, actor.armor + s_rw_ar)
				if s_rw_perk and actor.has_method("grant_perk_point"):
					actor.call("grant_perk_point")
				actor.sync_inventory_now()
				if is_local_actor:
					AudioManager.play_sfx("contract_slot_complete", -2.5)
				world._push_feed_all(_l("📜 %s completed [%s] contract \"%s\" (+%d Shards, +%d XP)", "📜 %s พิชิตสัญญา [%s] \"%s\" (+%d Shards, +%d XP)") % [actor.display_name, done_slot_tag, done_title, s_rw_sh, s_xp])
				if is_local_actor and world.hud != null:
					world.hud.refresh_world_status()
					world.hud.refresh_player_stats(actor)
		else:
			slot_d["progress"] = s_prog
	if (not is_local_actor) and NetworkManager.is_networked and world.multiplayer.is_server() and actor_id > 1:
		if actor_id in world.multiplayer.get_peers():
			world._rpc_client_contract_progress.rpc_id(actor_id, contract_kind, delta_val)

	var st := get_peer_contract_state(actor_id)
	if world.local_player != null and actor_id == world.local_player.entity_id:
		st["idx"] = world.active_contract_idx
		st["progress"] = world.active_contract_progress
		st["completed"] = world.completed_contracts_count
	var c_idx: int = int(st["idx"]) % pool.size()
	var cdef: Dictionary = pool[c_idx]
	if String(cdef["id"]) != contract_kind:
		if world.hud != null and world.local_player != null and actor_id == world.local_player.entity_id:
			world.hud.refresh_world_status()
		return
	var prog: float = float(st["progress"]) + delta_val
	var target_val: float = float(cdef["target"])
	var just_completed := false
	var rw_shards := 0
	var rw_armor := 0.0
	var contract_thai := String(cdef["thai"])
	if prog >= target_val:
		just_completed = true
		st["completed"] = int(st["completed"]) + 1
		rw_shards = int(cdef.get("shards", 75))
		rw_armor = float(cdef.get("armor", 150.0))
		actor.add_shards(rw_shards)
		actor.armor = minf(actor.max_armor, actor.armor + rw_armor)
		if bool(cdef.get("perk", false)):
			actor.grant_perk_point(_l("Royal Contract completed!", "ภารกิจ Royal Contract สำเร็จ!"))
		actor.sync_inventory_now()
		world.spawn_vfx_burst_all(actor.global_position + Vector3(0.0, 1.3, 0.0), Color(1.0, 0.86, 0.24), 2.0)
		world.spawn_aoe_ring_all(actor.global_position + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.84, 0.22), 3.6)
		st["idx"] = (c_idx + 1) % pool.size()
		st["progress"] = 0.0
		world._push_feed_all(_l("📜 %s completed contract \"%s\" (+%d Shards)", "📜 %s พิชิตภารกิจ \"%s\" (+%d Shards)") % [actor.display_name, contract_thai if GameConfig.ui_language == "th" else String(cdef.get("en", contract_thai)), rw_shards])
	else:
		st["progress"] = prog

	var new_idx: int = int(st["idx"])
	var new_prog: float = float(st["progress"])
	var new_done: int = int(st["completed"])
	if world.local_player != null and actor_id == world.local_player.entity_id:
		apply_local_contract_sync(new_idx, new_prog, new_done, just_completed, rw_shards, int(round(rw_armor)), contract_thai)
	elif NetworkManager.is_networked and actor_id > 1:
		if actor_id in world.multiplayer.get_peers():
			world._rpc_sync_royal_contract.rpc_id(actor_id, new_idx, new_prog, new_done, just_completed, rw_shards, int(round(rw_armor)), contract_thai)


func apply_client_contract_progress_local(contract_kind: String, delta_val: float = 1.0, persist_rot: bool = true) -> void:
	if GameConfig.match_mode == "duel_1v1" or world.match_ended or delta_val <= 0.0 or contract_kind.is_empty():
		return
	if contract_kind == "elemental_combo":
		world.local_elemental_combos += int(maxf(1.0, delta_val))
	elif contract_kind == "perfect_dodge":
		world.local_perfect_dodges += int(maxf(1.0, delta_val))
	elif contract_kind == "bounty_complete":
		world.local_bounties_completed += int(maxf(1.0, delta_val))
	elif contract_kind == "starforged_craft":
		world.local_starforged_crafted += int(maxf(1.0, delta_val))
	if GameConfig.has_method("advance_rotating_contracts"):
		var rot_done: Array = GameConfig.call("advance_rotating_contracts", contract_kind, delta_val, persist_rot) as Array
		for r_entry in rot_done:
			var rd: Dictionary = r_entry as Dictionary
			if world.hud != null and world.hud.has_method("push_combat_popup"):
				var r_tag: String = "WEEKLY" if String(rd.get("slot", "daily")) == "weekly" else "DAILY"
				var r_title: String = String(rd.get("title_en", rd.get("title_th", ""))) if GameConfig.ui_language == "en" else String(rd.get("title_th", ""))
				world.hud.call("push_combat_popup", "🏅 [%s] %s (+%d Career XP!)" % [r_tag, r_title, int(rd.get("xp", 120))], Color(1.0, 0.90, 0.36))
	if world.active_contract_slots.is_empty():
		init_parallel_contract_slots()
	for slot_d in world.active_contract_slots:
		if String(slot_d.get("id", "")) != contract_kind:
			continue
		var s_prog: float = float(slot_d.get("progress", 0.0)) + delta_val
		var s_tgt: float = float(slot_d.get("target", 1))
		if s_prog >= s_tgt:
			var s_xp: int = int(slot_d.get("career_xp", 40))
			var done_title: String = String(slot_d.get("thai", "")) if GameConfig.ui_language == "th" else String(slot_d.get("en", slot_d.get("thai", "")))
			var done_slot_tag: String = String(slot_d.get("slot", "world")).to_upper()
			world.local_contract_xp_earned += s_xp
			world.completed_contracts_count += 1
			slot_d["completed"] = int(slot_d.get("completed", 0)) + 1
			var slot_pool: Array = get_contracts_for_slot(String(slot_d.get("slot", "world")))
			var next_si: int = (int(slot_d.get("slot_idx", 0)) + 1) % maxi(1, slot_pool.size())
			var next_def: Dictionary = slot_pool[next_si] as Dictionary
			slot_d["slot_idx"] = next_si
			slot_d["id"] = String(next_def["id"])
			slot_d["icon"] = String(next_def["icon"])
			slot_d["thai"] = String(next_def["thai"])
			slot_d["en"] = String(next_def.get("en", next_def["thai"]))
			slot_d["progress"] = 0.0
			slot_d["target"] = int(next_def["target"])
			slot_d["shards"] = int(next_def.get("shards", 75))
			slot_d["armor"] = float(next_def.get("armor", 150.0))
			slot_d["career_xp"] = int(next_def.get("career_xp", 40))
			slot_d["perk"] = bool(next_def.get("perk", false))
			AudioManager.play_sfx("contract_slot_complete", -2.5)
			if world.hud != null and world.hud.has_method("push_combat_popup"):
				world.hud.call("push_combat_popup", _l("📜 [%s] Contract \"%s\" Complete! (+%d XP)", "📜 พิชิตสัญญา [%s] \"%s\"! (+%d XP)") % [done_slot_tag, done_title, s_xp], Color(1.0, 0.88, 0.28))
		else:
			slot_d["progress"] = s_prog
	if world.hud != null:
		world.hud.refresh_world_status()


func apply_local_contract_sync(c_idx: int, c_prog: float, c_done: int, just_completed: bool, rw_shards: int, rw_armor: int, _contract_thai: String) -> void:
	world.active_contract_idx = c_idx
	world.active_contract_progress = c_prog
	world.completed_contracts_count = maxi(world.completed_contracts_count, c_done)
	if just_completed:
		AudioManager.play_sfx("contract_slot_complete", -2.0)
		if world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", _l("📜 Contract Complete! +%d Shards & +%d Armor", "📜 ภารกิจสำเร็จ! +%d Shards & +%d เกราะ") % [rw_shards, rw_armor], Color(1.0, 0.88, 0.28))
	if world.hud != null:
		world.hud.refresh_world_status()
		if world.local_player != null:
			world.hud.refresh_player_stats(world.local_player)


# --- INTERACTIVE GUILD BOUNTY HUNT CONTRACTS ---

func can_accept_bounty_contract(hunter: Combatant) -> bool:
	if not is_instance_valid(hunter) or hunter.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if world.active_bounties.has(hunter.entity_id):
		return false
	if float(world._bounty_accept_cds.get(hunter.entity_id, 0.0)) > 0.0:
		return false
	for c_raw in world.combatants.values():
		var c := c_raw as Combatant
		if is_instance_valid(c) and c.team_id != hunter.team_id and c.life_state != Combatant.LifeState.ELIMINATED:
			return true
	return false


func try_accept_bounty_contract(hunter: Combatant) -> bool:
	if not is_instance_valid(hunter) or hunter.life_state == Combatant.LifeState.ELIMINATED:
		return false
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		if not can_accept_bounty_contract(hunter):
			return false
		world._rpc_request_accept_bounty.rpc_id(1, hunter.entity_id)
		return true
	if not can_accept_bounty_contract(hunter):
		if GameConfig.match_pace == "explore" and hunter == world.local_player and world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", _l("🎯 No bounty target in Cozy Tour — spawn a Sparring Bot in the Sandbox panel to hunt!", "🎯 ยังไม่มีเป้าหมายล่าในโหมดเดินเล่น — กดเสกบอทซ้อมที่แผง Sandbox ด้านซ้ายเพื่อเริ่มล่าค่าหัว!"), Color(1.0, 0.86, 0.42))
			AudioManager.play_sfx("ui_click", -6.0)
		return false

	var targeted_ids: Dictionary = {}
	for b_raw in world.active_bounties.values():
		if b_raw is Dictionary:
			targeted_ids[int((b_raw as Dictionary).get("target_id", -1))] = true
	var best_target: Combatant = null
	var best_score := 1e9
	for c_raw in world.combatants.values():
		var c := c_raw as Combatant
		if not is_instance_valid(c) or c.team_id == hunter.team_id or c.life_state == Combatant.LifeState.ELIMINATED:
			continue
		var d: float = hunter.global_position.distance_to(c.global_position)
		var score: float = d + (120.0 if targeted_ids.has(c.entity_id) else 0.0)
		if score < best_score:
			best_score = score
			best_target = c
	if not is_instance_valid(best_target):
		return false

	world._bounty_accept_cds[hunter.entity_id] = world.BOUNTY_CONTRACT_COOLDOWN
	world.bounties_accepted += 1
	if "pilgrimage_service" in world and world.pilgrimage_service != null:
		world.pilgrimage_service.record_bounty_accepted(hunter.entity_id)
	AudioManager.play_sfx_3d("bounty_board_seal_stamp", hunter.global_position + Vector3(0.0, 1.5, 0.0), -1.5)
	apply_bounty_sync_local(hunter.entity_id, best_target.entity_id, world.BOUNTY_CONTRACT_DURATION, "accept", best_target.display_name)
	if NetworkManager.is_networked and world.multiplayer.is_server():
		world._rpc_sync_bounty.rpc(hunter.entity_id, best_target.entity_id, world.BOUNTY_CONTRACT_DURATION, "accept", best_target.display_name)
	return true


func update_active_bounties(delta: float) -> void:
	for hid_key in world._bounty_accept_cds.keys():
		var rem: float = maxf(0.0, float(world._bounty_accept_cds[hid_key]) - delta)
		if rem <= 0.0:
			world._bounty_accept_cds.erase(hid_key)
		else:
			world._bounty_accept_cds[hid_key] = rem

	if world.active_bounties.is_empty():
		return
	var is_host: bool = (not NetworkManager.is_networked) or world.multiplayer.is_server()
	for hid_raw in world.active_bounties.keys():
		var hid: int = int(hid_raw)
		var entry: Dictionary = world.active_bounties[hid]
		entry["time_left"] = maxf(0.0, float(entry.get("time_left", 0.0)) - delta)
		if not is_host:
			continue
		var hunter: Combatant = world.combatants.get(hid) as Combatant
		var tid: int = int(entry.get("target_id", -1))
		var target: Combatant = world.combatants.get(tid) as Combatant
		if not is_instance_valid(hunter) or hunter.life_state == Combatant.LifeState.ELIMINATED:
			apply_bounty_sync_local(hid, tid, 0.0, "cancel", String(entry.get("target_name", "")))
			if NetworkManager.is_networked and world.multiplayer.is_server():
				world._rpc_sync_bounty.rpc(hid, tid, 0.0, "cancel", String(entry.get("target_name", "")))
			continue
		if not is_instance_valid(target) or target.life_state == Combatant.LifeState.ELIMINATED:
			apply_bounty_sync_local(hid, tid, 0.0, "cancel", String(entry.get("target_name", "")))
			if NetworkManager.is_networked and world.multiplayer.is_server():
				world._rpc_sync_bounty.rpc(hid, tid, 0.0, "cancel", String(entry.get("target_name", "")))
			continue
		if float(entry["time_left"]) <= 0.0:
			var tname: String = target.display_name
			target.add_shards(world.BOUNTY_SURVIVE_REWARD_SHARDS)
			target.sync_inventory_now()
			world.bounties_survived += 1
			apply_bounty_sync_local(hid, tid, 0.0, "survived", tname)
			if NetworkManager.is_networked and world.multiplayer.is_server():
				world._rpc_sync_bounty.rpc(hid, tid, 0.0, "survived", tname)


func resolve_bounties_on_elimination_authority(victim: Combatant, killer_id: int) -> void:
	if not is_instance_valid(victim) or world.active_bounties.is_empty():
		return
	var killer: Combatant = world.combatants.get(killer_id) as Combatant
	for hid_raw in world.active_bounties.keys():
		var hid: int = int(hid_raw)
		var entry: Dictionary = world.active_bounties[hid]
		if int(entry.get("target_id", -1)) != victim.entity_id:
			continue
		var hunter: Combatant = world.combatants.get(hid) as Combatant
		var hunter_claimed := false
		if is_instance_valid(killer):
			if killer.entity_id == hid or (is_instance_valid(hunter) and killer.team_id == hunter.team_id):
				hunter_claimed = true
		if hunter_claimed:
			var recipient: Combatant = hunter if (is_instance_valid(hunter) and hunter.life_state != Combatant.LifeState.ELIMINATED) else killer
			if is_instance_valid(recipient):
				recipient.add_shards(world.BOUNTY_KILL_REWARD_SHARDS)
				recipient.armor = recipient.max_armor
				recipient.add_overcharge(world.BOUNTY_KILL_REWARD_OVERCHARGE, "bounty_complete")
				recipient.sync_inventory_now()
			world.bounties_completed += 1
			advance_royal_contract(hid, "bounty_complete", 1.0)
			apply_bounty_sync_local(hid, victim.entity_id, 0.0, "complete", victim.display_name)
			if NetworkManager.is_networked and world.multiplayer.is_server():
				world._rpc_sync_bounty.rpc(hid, victim.entity_id, 0.0, "complete", victim.display_name)
		else:
			apply_bounty_sync_local(hid, victim.entity_id, 0.0, "cancel", victim.display_name)
			if NetworkManager.is_networked and world.multiplayer.is_server():
				world._rpc_sync_bounty.rpc(hid, victim.entity_id, 0.0, "cancel", victim.display_name)


func apply_bounty_sync_local(hunter_id: int, target_id: int, time_left: float, event_kind: String, extra_name: String = "") -> void:
	var hunter: Combatant = world.combatants.get(hunter_id) as Combatant
	var target: Combatant = world.combatants.get(target_id) as Combatant
	var hname: String = hunter.display_name if is_instance_valid(hunter) else "Hunter"
	var tname: String = target.display_name if is_instance_valid(target) else extra_name
	match event_kind:
		"accept":
			world.active_bounties[hunter_id] = {
				"target_id": target_id,
				"time_left": time_left,
				"target_name": tname
			}
			world._bounty_accept_cds[hunter_id] = world.BOUNTY_CONTRACT_COOLDOWN
			if is_instance_valid(hunter):
				AudioManager.play_sfx_3d("bounty_accept_horn", hunter.global_position, -1.0)
				world.spawn_aoe_ring(hunter.global_position + Vector3(0.0, 0.2, 0.0), Color(1.0, 0.42, 0.24), 4.2)
			if world.local_player != null and world.local_player.entity_id == hunter_id:
				AudioManager.play_sfx("bounty_accept_horn", -2.0)
				if world.hud != null and world.hud.has_method("push_combat_popup"):
					world.hud.call("push_combat_popup", _l("🎯 Bounty Contract: Eliminate %s within 60s (+120 Shards • Full Armor • +25%% OC)", "🎯 สัญญาค่าหัว: กำจัด %s ภายใน 60 วิ (+120 Shards • เกราะเต็ม • +25%% OC)") % tname, Color(1.0, 0.84, 0.28))
			elif world.local_player != null and world.local_player.entity_id == target_id:
				AudioManager.play_sfx("bounty_accept_horn", -2.5)
				if world.hud != null and world.hud.has_method("push_combat_popup"):
					world.hud.call("push_combat_popup", _l("⚠️ You are hunted by %s! Survive 60s for +75 Shards!", "⚠️ คุณตกเป็นเป้าล่าค่าหัวของ %s! เอาชีวิตรอด 60 วิ รับ +75 Shards!") % hname, Color(1.0, 0.36, 0.28))
			if world.hud != null:
				world.hud.push_kill_feed(_l("🎯 %s accepted a Guild Bounty on %s (60s)!", "🎯 %s รับสัญญาค่าหัวกิลด์ล่า %s (60 วิ)!") % [hname, tname], Color(1.0, 0.78, 0.30))
				world.hud.refresh_world_status()
		"complete":
			world.active_bounties.erase(hunter_id)
			if is_instance_valid(hunter):
				world.spawn_aoe_ring(hunter.global_position + Vector3(0.0, 0.25, 0.0), Color(1.0, 0.86, 0.24), 5.6)
				world.spawn_vfx_burst(hunter.global_position + Vector3(0.0, 1.4, 0.0), Color(1.0, 0.88, 0.32), 2.4)
			AudioManager.play_sfx("bounty_complete_fanfare", -1.5)
			if world.hud != null:
				world.hud.push_kill_feed(_l("🎯 Bounty Claimed! %s eliminated %s (+120 Shards • Full Armor • +25%% OC)", "🎯 สำเร็จภารกิจล่าค่าหัว! %s กำจัด %s (+120 Shards • เกราะเต็ม • +25%% OC)") % [hname, tname], Color(1.0, 0.86, 0.24))
				if world.local_player != null and world.local_player.entity_id == hunter_id and world.hud.has_method("push_combat_popup"):
					world.hud.call("push_combat_popup", _l("🏆 Bounty Claimed! +120 Shards • Full Armor • +25%% Overcharge!", "🏆 ปิดสัญญาค่าหัวสำเร็จ! +120 Shards • เกราะเต็ม • +25%% Overcharge!"), Color(1.0, 0.90, 0.30))
				world.hud.refresh_world_status()
		"survived":
			world.active_bounties.erase(hunter_id)
			if is_instance_valid(target):
				world.spawn_aoe_ring(target.global_position + Vector3(0.0, 0.22, 0.0), Color(0.32, 0.96, 0.72), 4.8)
			AudioManager.play_sfx("bounty_complete_fanfare", -3.0)
			if world.hud != null:
				world.hud.push_kill_feed(_l("🛡️ %s survived the Guild Bounty! (+75 Shards)", "🛡️ %s รอดพ้นการล่าค่าหัว! (+75 Shards)") % tname, Color(0.36, 0.96, 0.74))
				if world.local_player != null and world.local_player.entity_id == target_id and world.hud.has_method("push_combat_popup"):
					world.hud.call("push_combat_popup", _l("🛡️ Survived the Bounty! (+75 Shards)", "🛡️ รอดพ้นการล่าค่าหัว! (+75 Shards)"), Color(0.36, 0.98, 0.74))
				world.hud.refresh_world_status()
		_:
			world.active_bounties.erase(hunter_id)
			if world.hud != null:
				world.hud.refresh_world_status()


func get_active_bounty_info(actor_id: int) -> Dictionary:
	var empty := {
		"active": false,
		"target_id": -1,
		"target_name": "",
		"target_pos": Vector3.ZERO,
		"time_left": 0.0,
		"distance": 0.0
	}
	if not world.active_bounties.has(actor_id):
		return empty
	var entry: Dictionary = world.active_bounties[actor_id]
	var tid: int = int(entry.get("target_id", -1))
	var target: Combatant = world.combatants.get(tid) as Combatant
	if not is_instance_valid(target) or target.life_state == Combatant.LifeState.ELIMINATED:
		return empty
	var hunter: Combatant = world.combatants.get(actor_id) as Combatant
	var tpos: Vector3 = target.global_position
	var dist: float = hunter.global_position.distance_to(tpos) if is_instance_valid(hunter) else 0.0
	return {
		"active": true,
		"target_id": tid,
		"target_name": target.display_name,
		"target_pos": tpos,
		"time_left": maxf(0.0, float(entry.get("time_left", 0.0))),
		"distance": dist
	}


# --- CHEST LOOT AUTHORITY (Wave 2 Monolith Decomposition) ---

func open_chest_authority(actor_id: int, chest_id: int) -> void:
	if chest_id < 0 or chest_id >= world.world_builder.chests.size():
		return
	var ch: LootChest = world.world_builder.chests[chest_id]
	if ch.is_opened:
		return
	var actor: Combatant = world.combatants.get(actor_id)
	if ch.is_secret_relic:
		if ch.is_unlocking:
			return
		var aname := actor.display_name if is_instance_valid(actor) else "Hero"
		ch.start_relic_unlock(actor_id)
		start_relic_unlock_local(chest_id, aname)
		if NetworkManager.is_networked and world.multiplayer.is_server():
			world._rpc_start_relic_unlock.rpc(chest_id, aname)
		return

	ch.mark_opened()
	if NetworkManager.is_networked:
		world._rpc_chest_opened.rpc(chest_id)
	else:
		AudioManager.play_sfx_3d("chest_open", ch.global_position)

	if is_instance_valid(actor):
		actor.add_overcharge(18.0, "chest")
		notify_actor_onboarding(world, actor, "loot")
	var actor_class: String = actor.class_id if actor != null else String(world.CLASS_KEYS[randi() % world.CLASS_KEYS.size()])
	var weapon_type: String = actor.get_weapon_class() if is_instance_valid(actor) else actor_class
	var base: Vector3 = ch.global_position
	var in_hot_zone: bool = bool(world.is_pos_in_hot_zone(base))
	var hz_shard_mult: float = float(world.get_chest_shard_mult_at(base))

	var rune_keys := GameConfig.RUNES.keys()
	if ch.is_supply_drop or ch.has_meta("laputa_sky_chest"):
		var is_laputa_relic := ch.has_meta("laputa_sky_chest")
		var sd_shards := int(round(float(65 if is_laputa_relic else 60) * hz_shard_mult))
		spawn_pickup_authority(base + Vector3(1.6, 0, 0.6), "weapon", weapon_type, 3, 0)
		spawn_pickup_authority(base + Vector3(-1.6, 0, 0.6), "ability_upgrade", actor_class, 3, 1)
		spawn_pickup_authority(base + Vector3(0.8, 0, -1.5), "potion_hp", actor_class, 2, 2)
		spawn_pickup_authority(base + Vector3(-0.8, 0, -1.5), "potion_armor", actor_class, 2, 2)
		spawn_pickup_authority(base + Vector3(0.0, 0, 1.8), "shards", actor_class, 3, sd_shards)
		spawn_pickup_authority(base + Vector3(0.0, 0, -2.0), "rune", String(rune_keys[randi() % rune_keys.size()]), 3, 1)
		world.spawn_vfx_burst_all(base + Vector3(0.0, 1.2, 0.0), Color(0.46, 0.96, 1.0) if is_laputa_relic else Color(1.0, 0.82, 0.22), 2.6)
		world.spawn_aoe_ring_all(base + Vector3(0.0, 0.16, 0.0), Color(1.0, 0.86, 0.30), 4.8)
		if is_laputa_relic:
			if NetworkManager.is_networked:
				world._rpc_play_sfx_pos.rpc("laputa_sky_chime", base)
			else:
				AudioManager.play_sfx_3d("laputa_sky_chime", base, -1.5)
			var aname_l := actor.display_name if is_instance_valid(actor) else "Hero"
			world._push_feed_all(_l("🏰 %s opened the Sacred Chest atop Laputa Citadel! (Sky-Forged Mythic Relic)", "🏰 %s เปิดหีบสมบัติศักดิ์สิทธิ์บนปราสาทลอยฟ้าลาพิวต้า! (Sky-Forged Mythic Relic)") % aname_l)
		advance_royal_contract(actor_id, "loot_chests", 1.0)
		return

	advance_royal_contract(actor_id, "loot_chests", 1.0)
	var in_poi_town := TerrainMath.is_poi_clearing(base.x, base.z, 10.0)
	var is_upper_floor_chest: bool = int(ch.get_meta("floor", 1)) >= 2
	var silver_rare_odds: float = 0.68 if in_poi_town else 0.48
	var gold_mythic_odds: float = float(world.UPPER_CHEST_MYTHIC_ODDS) if is_upper_floor_chest else (0.10 if in_poi_town else 0.06)
	var rar := 0
	if is_upper_floor_chest:
		var r_u: float = randf()
		if ch.is_gold and r_u < float(world.UPPER_CHEST_MYTHIC_ODDS):
			rar = 3
		elif r_u < (float(world.UPPER_CHEST_MYTHIC_ODDS) + float(world.UPPER_CHEST_EPIC_ODDS)):
			rar = 2
		else:
			rar = 1
	elif ch.is_gold:
		rar = 3 if randf() < gold_mythic_odds else 2
	else:
		rar = 1 if randf() < silver_rare_odds else 0
	var w_class: String = weapon_type if randf() < (0.85 if is_upper_floor_chest else 0.72) else String(world.CLASS_KEYS[randi() % world.CLASS_KEYS.size()])

	spawn_pickup_authority(base + Vector3(1.5, 0, 0.8), "weapon", w_class, rar, 0)
	spawn_pickup_authority(base + Vector3(-1.4, 0, 0.9), "potion_armor" if (is_upper_floor_chest or randf() < 0.55) else "potion_hp", actor_class, 2 if is_upper_floor_chest else 1, 1)
	if ch.is_gold or is_upper_floor_chest or randf() < 0.55:
		spawn_pickup_authority(base + Vector3(0.1, 0, 1.7), "ability_upgrade", actor_class, rar, 1)
	else:
		var normal_shards := int(round(25.0 * hz_shard_mult))
		spawn_pickup_authority(base + Vector3(0.1, 0, 1.7), "shards", actor_class, 0, normal_shards)
	if is_upper_floor_chest or randf() < (0.55 if ch.is_gold else 0.25):
		spawn_pickup_authority(base + Vector3(0.0, 0, -1.6), "rune", String(rune_keys[randi() % rune_keys.size()]), maxi(1, rar), 1)
	if is_upper_floor_chest and is_instance_valid(actor):
		var up_sh_gain: int = actor.add_shards(int(world.UPPER_CHEST_INSTANT_SHARDS))
		actor.sync_inventory_now()
		AudioManager.play_sfx_3d("upper_chest_jackpot", base + Vector3(0.0, 0.8, 0.0), -1.0)
		AudioManager.play_sfx_3d("upstairs_chest_sparkle", base + Vector3(0.0, 0.8, 0.0), -2.5)
		world.spawn_aoe_ring_all(base + Vector3(0.0, 0.18, 0.0), Color(0.98, 0.90, 0.42), 3.4)
		if world.local_player != null and actor.entity_id == world.local_player.entity_id and world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", _l("🏰 2F Golden Chest (+%d Shards & Guaranteed Rare+ / 40%% Epic chance)!", "🏰 หีบทองชั้น 2 (+%d Shards & การันตี Rare+ / โอกาส Epic 40%%)!") % up_sh_gain, Color(1.0, 0.92, 0.44))
	if ch.is_gold and randf() < 0.25:
		world.spawn_vault_key_pickup(base + Vector3(0.0, 0.2, -2.0))
	if in_hot_zone and is_instance_valid(actor):
		var hz_bonus: int = int(round((40.0 if ch.is_gold else 25.0) * (float(world.HOT_ZONE_SHARD_BONUS_MULT) - 1.0)))
		var hz_gained: int = actor.add_shards(hz_bonus)
		actor.sync_inventory_now()
		world.spawn_aoe_ring_all(base + Vector3(0.0, 0.18, 0.0), Color(1.0, 0.86, 0.24), 3.6)
		if world.local_player != null and actor.entity_id == world.local_player.entity_id and world.hud != null and world.hud.has_method("push_combat_popup"):
			world.hud.call("push_combat_popup", _l("🔥 HOT-ZONE CHEST! +%d Bonus Shards (+35%%)", "🔥 HOT-ZONE CHEST! +%d โบนัส Shards (+35%%)") % hz_gained, Color(1.0, 0.88, 0.28))


func spawn_victory_trophy_pedestal(center_pos: Vector3) -> Node3D:
	if not world.is_inside_tree():
		return null
	if is_instance_valid(world.victory_trophy_node):
		world.victory_trophy_node.queue_free()
	var t_path := "res://assets/models/custom/victory_trophy_pedestal.glb"
	if not ResourceLoader.exists(t_path):
		return null
	var ps: PackedScene = load(t_path)
	if ps == null:
		return null
	var holder := Node3D.new()
	holder.name = "VictoryTrophyPedestal"
	var tpos := center_pos + Vector3(2.2, 0.0, -1.4)
	tpos.y = TerrainMath.get_height(tpos.x, tpos.z) - 0.04
	holder.position = tpos
	world.add_child(holder)
	var inst := ps.instantiate() as Node3D
	holder.add_child(inst)
	world._trophy_halo_node = inst.find_child("TrophyHalo", true, false) as Node3D
	var lgt := OmniLight3D.new()
	lgt.position = Vector3(0.0, 2.3, 0.0)
	lgt.light_color = Color(1.0, 0.88, 0.34)
	lgt.light_energy = 3.2
	lgt.omni_range = 10.0
	holder.add_child(lgt)
	world.victory_trophy_node = holder
	return holder


func apply_explorer_stamp_local(poi_id: String, spec: Dictionary, col: Color) -> void:
	world._mark_landmark_visited(poi_id, String(spec.get("title_en", poi_id)), String(spec.get("title_th", poi_id)), true)
	var stamp_res: Dictionary = GameConfig.stamp_explorer_poi(poi_id, true)
	if world.hud != null and world.hud.has_method("refresh_stamp_book"):
		world.hud.call("refresh_stamp_book")
	if bool(stamp_res.get("completed_all", false)):
		AudioManager.play_sfx("stamp_book_complete_fanfare", -1.5)
	if world.hud != null and world.hud.has_method("push_combat_popup"):
		if bool(stamp_res.get("is_new", false)):
			var scnt: int = int(stamp_res.get("count", 1))
			var sxp: int = int(stamp_res.get("xp_awarded", 35))
			if bool(stamp_res.get("completed_all", false)):
				world.hud.call("push_combat_popup", ("📖 Explorer Stamp Book COMPLETE (14/14)! +%d XP & Cartographer Title!" % sxp) if GameConfig.ui_language == "en" else ("📖 สมุดตราประทับครบ 14/14 แห่ง! +%d XP & ปลดล็อกฉายานักวาดแผนที่!" % sxp), Color(1.0, 0.88, 0.34))
			else:
				world.hud.call("push_combat_popup", ("📖 New Stamp (%d/14): %s (+%d XP)" % [scnt, String(spec.get("title_en", poi_id)), sxp]) if GameConfig.ui_language == "en" else ("📖 ประทับตราใหม่ (%d/14): %s (+%d XP)" % [scnt, String(spec.get("title_th", poi_id)), sxp]), Color(1.0, 0.90, 0.42))
		else:
			world.hud.call("push_combat_popup", String(spec.get("title_en", poi_id)) if GameConfig.ui_language == "en" else String(spec.get("toast_th", "")), col)


func share_supplies_authority(actor_id: int) -> bool:
	var actor: Combatant = world.combatants.get(actor_id)
	if actor == null or not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return false
	var fwd := Vector3(sin(actor._visual_yaw), 0.0, cos(actor._visual_yaw)).normalized()
	var drop_pos := actor.global_position + fwd * 2.1
	var shared_label := ""
	var dropped_p: LootPickup = null
	var is_en_sh: bool = (GameConfig.ui_language == "en")
	if actor.hp_potions > 0:
		actor.hp_potions -= 1
		dropped_p = world._spawn_pickup_authority(drop_pos, "potion_hp", actor.class_id, 1, 1)
		shared_label = I18nWorldStrings.share_supply_label("potion_hp", is_en_sh)
	elif actor.armor_potions > 0:
		actor.armor_potions -= 1
		dropped_p = world._spawn_pickup_authority(drop_pos, "potion_armor", actor.class_id, 1, 1)
		shared_label = I18nWorldStrings.share_supply_label("potion_armor", is_en_sh)
	elif actor.shards >= 30:
		actor.shards -= 30
		dropped_p = world._spawn_pickup_authority(drop_pos, "shards", actor.class_id, 2, 30)
		shared_label = I18nWorldStrings.share_supply_label("shards", is_en_sh)
	else:
		return false
	if is_instance_valid(dropped_p):
		dropped_p.set_meta("drop_owner_id", actor_id)
		dropped_p.set_meta("drop_owner_grace_until_ms", Time.get_ticks_msec() + 2500)
	actor.sync_inventory_now()
	world.spawn_vfx_burst_all(drop_pos + Vector3(0.0, 0.7, 0.0), Color(0.28, 0.96, 0.62), 1.15)
	if NetworkManager.is_networked:
		world._rpc_play_sfx_pos.rpc("pickup_loot", drop_pos)
	else:
		AudioManager.play_sfx_3d("pickup_loot", drop_pos)
	world._push_feed_all(I18nWorldStrings.share_supply_feed(actor.display_name, shared_label, is_en_sh))
	var partner: Combatant = world.get_partner_combatant()
	if partner != null and partner.is_bot and partner.life_state != Combatant.LifeState.ELIMINATED and actor.entity_id != partner.entity_id:
		AudioManager.play_sfx("duo_ack", -4.0)
		if world.hud != null:
			world.hud.push_kill_feed(I18nWorldStrings.share_supply_partner_ack(partner.display_name, shared_label, is_en_sh), Color(0.36, 0.94, 0.72))
	return true


func request_area_disenchant(actor_id: int, radius: float = 5.2) -> Dictionary:
	var actor: Combatant = world.combatants.get(actor_id) as Combatant
	if not is_instance_valid(actor) or actor.life_state == Combatant.LifeState.ELIMINATED:
		return {"ok": false, "count": 0, "shards_gained": 0}
	if NetworkManager.is_networked and not world.multiplayer.is_server():
		world._rpc_request_area_disenchant.rpc_id(1, actor_id, radius)
		return {"ok": true, "pending": true, "count": 0, "shards_gained": 0}
	var safe_rad: float = clampf(radius, 1.0, 12.0)
	var candidates: Array[Dictionary] = []
	for p_raw in world.pickups.values():
		var p: LootPickup = p_raw as LootPickup
		if not is_instance_valid(p) or p.picked_up:
			continue
		var d_sq: float = actor.global_position.distance_squared_to(p.global_position)
		if d_sq > safe_rad * safe_rad:
			continue
		if not world.is_pickup_safe_to_disenchant(actor, p):
			continue
		candidates.append({"pickup": p, "d_sq": d_sq})
	if candidates.is_empty():
		return {"ok": false, "count": 0, "shards_gained": 0}
	candidates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a["d_sq"]) < float(b["d_sq"])
	)
	var cnt: int = 0
	var total_sh: int = 0
	var swept_positions: Array = []
	var limit: int = mini(world.AREA_DISENCHANT_MAX_ITEMS, candidates.size())
	for i in range(limit):
		var p: LootPickup = candidates[i]["pickup"] as LootPickup
		if not is_instance_valid(p) or p.picked_up:
			continue
		var p_pos: Vector3 = p.global_position
		var before_sh: int = actor.shards
		handle_pickup_authority(actor_id, p.pickup_id, true)
		var gained: int = actor.shards - before_sh
		if gained > 0:
			cnt += 1
			total_sh += gained
			swept_positions.append(p_pos)
	if cnt > 0:
		world.area_disenchants_completed += 1
		play_area_disenchant_fx_local(actor_id, actor.global_position, cnt, total_sh, swept_positions)
		if NetworkManager.is_networked and world.multiplayer.is_server():
			world._rpc_area_disenchant_fx.rpc(actor_id, actor.global_position, cnt, total_sh, swept_positions)
	return {"ok": cnt > 0, "count": cnt, "shards_gained": total_sh}


func play_area_disenchant_fx_local(actor_id: int, center_pos: Vector3, cnt: int, total_sh: int, swept_positions: Array = []) -> void:
	AudioManager.play_sfx_3d("area_disenchant_sweep", center_pos, -2.5)
	spawn_area_disenchant_vfx(center_pos, swept_positions)
	if world.local_player != null and world.local_player.entity_id == actor_id and world.hud != null and world.hud.has_method("push_loot_pickup_toast"):
		world.hud.call("push_loot_pickup_toast", I18nWorldStrings.area_disenchant_toast(cnt, total_sh, GameConfig.ui_language == "en"), Color(1.0, 0.86, 0.34))


func spawn_area_disenchant_vfx(center_pos: Vector3, swept_positions: Array) -> void:
	if DisplayServer.get_name() == "headless" or not world.is_inside_tree():
		return
	var target_pos: Vector3 = center_pos + Vector3(0.0, 1.05, 0.0)
	world.spawn_aoe_ring(center_pos + Vector3(0.0, 0.14, 0.0), Color(1.0, 0.86, 0.32), 4.8)
	world._vfx_spawn_petal_motes(target_pos, Color(1.0, 0.88, 0.38), 10, 2.1, 1.5, 0.65)
	for spos_raw in swept_positions:
		if not (spos_raw is Vector3):
			continue
		var spos: Vector3 = spos_raw as Vector3
		var orb_m := SphereMesh.new()
		orb_m.radius = 0.16
		orb_m.height = 0.32
		orb_m.radial_segments = 10
		orb_m.rings = 6
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(1.0, 0.88, 0.34, 0.94)
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.78, 0.22)
		mat.emission_energy_multiplier = 2.6
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		orb_m.material = mat
		var mi := MeshInstance3D.new()
		mi.mesh = orb_m
		mi.material_override = mat
		mi.position = spos + Vector3(0.0, 0.38, 0.0)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		world.add_child(mi)
		var mid_arc: Vector3 = mi.position.lerp(target_pos, 0.5) + Vector3(0.0, 1.35, 0.0)
		var tw := world.create_tween()
		tw.tween_property(mi, "position", mid_arc, 0.18).set_ease(Tween.EASE_OUT)
		tw.tween_property(mi, "position", target_pos, 0.20).set_ease(Tween.EASE_IN)
		tw.parallel().tween_property(mi, "scale", Vector3.ONE * 0.22, 0.20)
		tw.parallel().tween_property(mat, "albedo_color:a", 0.0, 0.20)
		tw.chain().tween_callback(mi.queue_free)


