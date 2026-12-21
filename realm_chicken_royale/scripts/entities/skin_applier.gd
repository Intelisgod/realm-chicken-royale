class_name SkinApplier
extends RefCounted

const HEAD_NEVER_TINT := ["skin", "eye", "eyebrow", "brow", "mouth", "teeth", "lip", "face"]
const BODY_NEVER_TINT := ["skin", "eye", "eyebrow", "brow", "mouth", "teeth"]
const HAIR_KEYS := ["hair"]
const METAL_KEYS := ["gold", "metal", "acc_gold", "earring", "tie", "buckle"]
const GEM_KEYS := ["acc_gem", "visor", "gem"]
const CAPE_KEYS := ["acc_cape"]
const PRIMARY_KEYS := [
	"purple", "green", "lightgreen", "blue", "pink", "limegreen", "red",
	"armor", "suit", "swat", "lightblue", "lightbrown"
]
const SECONDARY_KEYS := [
	"black", "grey", "gray", "brown", "beige", "white", "boots",
	"dark", "swat_black", "brown2", "brown_02", "darkbrown", "red_dark"
]


static func build_dressed_hero(gender: String, class_id: String, outfit_id: String, skin_id: String, attach_weapon: bool = true, back_acc_id: String = "none", headgear_id: String = "none", hero_hair_id: String = "outfit_default", hero_hair_color_id: String = "outfit_default", hero_skin_tone_id: String = "outfit_default") -> Dictionary:
	var model_path := GameConfig.get_hero_model_path(gender, class_id, outfit_id)
	if not ResourceLoader.exists(model_path):
		return {"node": null, "anim": null}

	var ps: PackedScene = load(model_path)
	if ps == null:
		return {"node": null, "anim": null}

	var hero := ps.instantiate() as Node3D
	hero.set_meta("hero_model_file", model_path.get_file())
	hero.set_meta("hero_hair_id", hero_hair_id)
	hero.set_meta("hero_hair_color_id", hero_hair_color_id)
	hero.set_meta("hero_skin_tone_id", hero_skin_tone_id)
	var sk := _find_skeleton(hero)
	var sk_parent := sk.get_parent() as Node3D if sk != null else null
	var arm_scale: float = absf(sk_parent.scale.x) if sk_parent != null else 1.0
	var is_chibi_rig := sk != null and (sk.find_bone("spine_03") >= 0 or sk.find_bone("WeaponHold.R") >= 0) and arm_scale < 10.0
	var is_big_knight := (not is_chibi_rig) and model_path.ends_with("KnightCharacter.glb")
	var is_royal_heroine := model_path.ends_with("RoyalHeroine.glb")
	var is_royal_hero := model_path.ends_with("RoyalHero.glb")
	var is_royal_custom := is_royal_heroine or is_royal_hero or is_chibi_rig
	var base_scale := 0.34 if is_big_knight else (1.0 if is_chibi_rig else 1.02)
	hero.scale = Vector3.ONE * base_scale
	if is_royal_heroine:
		hero.set_meta("is_royal_heroine", true)
	if is_royal_hero:
		hero.set_meta("is_royal_hero", true)
	if is_royal_custom:
		hero.set_meta("is_royal_custom", true)
	if is_chibi_rig:
		hero.set_meta("is_chibi_rig", true)

	if sk != null:
		# Quaternius GLBs scale Armature by 100x; compensate so 1m accessories and weapons keep 1:1 world scale.
		var comp_scale: float = (1.0 / maxf(0.001, arm_scale)) / base_scale
		# Attach Weapon
		if attach_weapon:
			var w_path: String = GameConfig.CLASSES.get(class_id, GameConfig.CLASSES["warrior"])["weapon_model"]
			_attach_weapon(sk, w_path, class_id, is_big_knight, comp_scale, is_chibi_rig)

		# Attach Crown / Tiara & Cape (skip default tiara when custom headgear is equipped)
		var has_custom_hg := (not headgear_id.is_empty() and headgear_id != "none")
		if not is_royal_custom:
			var file_name := model_path.get_file()
			var legacy_head_bone := "head" if sk.find_bone("head") >= 0 else "Head"
			if not has_custom_hg:
				if gender == "female" and not file_name in ["Witch.glb", "Medieval.glb"]:
					_attach_to_bone(sk, legacy_head_bone, "res://assets/models/custom/acc_tiara_valkyrie.glb", Vector3(0.0, 0.092, -0.016) * comp_scale, Vector3(-12.0, 0.0, 0.0), Vector3.ONE * (0.84 * comp_scale))
				elif gender == "male" and not file_name in ["King.glb", "Swat.glb"] and not is_big_knight:
					_attach_to_bone(sk, legacy_head_bone, "res://assets/models/custom/acc_crown_royal.glb", Vector3(0.0, 0.075, -0.01) * comp_scale, Vector3(-6.0, 0.0, 0.0), Vector3.ONE * (0.94 * comp_scale))

			# Attach Royal Flowing Cape (hide when custom Back Accessory replaces it cleanly)
			if back_acc_id.is_empty() or back_acc_id == "none":
				var cape_bone := "spine_03" if sk.find_bone("spine_03") >= 0 else ("Chest" if sk.find_bone("Chest") >= 0 else "Torso")
				var cape_scale := Vector3(0.80, 0.88, 0.88) if gender == "female" else Vector3(0.95, 0.96, 0.95)
				var cape_y := -0.095 if gender == "female" else -0.045
				_attach_to_bone(sk, cape_bone, "res://assets/models/custom/acc_cape_royal.glb", Vector3(0.0, cape_y, 0.0) * comp_scale, Vector3.ZERO, cape_scale * comp_scale)

		# Attach optional Fantasy Back Accessory (Seraph Wings / Dragon Wings / Arcane Crystal Halo)
		if not back_acc_id.is_empty() and back_acc_id != "none":
			_attach_back_accessory(hero, sk, back_acc_id, gender, is_chibi_rig)

		# Attach optional Standalone Hero Hairstyle (independent of outfit & headgear!)
		if not hero_hair_id.is_empty() and hero_hair_id != "outfit_default":
			_attach_hero_hair(hero, sk, hero_hair_id, gender, is_chibi_rig)

		# Attach optional Fantasy Hero Headgear (Moonlight Elven Crown / Dragon Sovereign Crown)
		if has_custom_hg:
			_attach_headgear(hero, sk, headgear_id, gender, is_chibi_rig)

	_apply_hero_styling_single_pass(hero, skin_id, hero_hair_color_id, hero_skin_tone_id)

	var anim_player := _find_anim_player(hero)
	_configure_loop_anims(anim_player, [
		"Idle", "Running_A", "Jump_Idle", "Sit_Chair_Idle",
		"Idle_Axe", "Run_Axe", "Idle_Staff", "Run_Staff",
		"Idle_Rifle", "Run_Rifle", "Idle_Bow", "Run_Bow",
		"HumanArmature|Idle", "HumanArmature|Run", "HumanArmature|Jump", "HumanArmature|Walking"
	])
	return {"node": hero, "anim": anim_player}


static func _attach_weapon(sk: Skeleton3D, w_path: String, class_id: String, is_big_knight: bool, comp_scale: float, is_chibi: bool = false) -> void:
	if not ResourceLoader.exists(w_path):
		return
	var candidates := ["WeaponHold.L", "hand_l", "MiddleHand.L", "Hand.L", "handslot.l"] if class_id == "hunter" else ["WeaponHold.R", "hand_r", "MiddleHand.R", "Hand.R", "handslot.r"]
	var bone_name := ""
	for cand in candidates:
		if sk.find_bone(cand) >= 0:
			bone_name = cand
			break
	if bone_name.is_empty():
		return

	var pos := Vector3(0.0, 0.02, 0.0) * comp_scale
	var rot_deg := Vector3(138.0, 0.0, -12.0)
	var w_scale := 0.90 * comp_scale
	if bone_name == "WeaponHold.R" or bone_name == "WeaponHold.L" or bone_name == "hand_r" or bone_name == "hand_l":
		# Custom RoyalHeroine & RoyalHero rigs orient WeaponHold.R/L to world Identity (+Z fwd, +Y up, +X right) in Godot!
		rot_deg = Vector3.ZERO
		match class_id:
			"assassin":
				w_scale = (0.76 if is_chibi else 0.80) * comp_scale
				pos = Vector3(0.0, 0.048, -0.015) * comp_scale
			"hunter":
				w_scale = (0.78 if is_chibi else 0.84) * comp_scale
				pos = Vector3(0.0, 0.0, 0.0) * comp_scale
			"mage":
				w_scale = (0.78 if is_chibi else 0.84) * comp_scale
				pos = Vector3(0.0, -0.06, 0.0) * comp_scale
			_:
				w_scale = (0.66 if is_chibi else 0.84) * comp_scale
				pos = Vector3(0.0, -0.17 if is_chibi else -0.22, 0.0) * comp_scale
	elif is_big_knight:
		rot_deg = Vector3(90.0, 0.0, 0.0)
	elif class_id == "assassin":
		rot_deg = Vector3(42.0, 0.0, -8.0)
		w_scale = 0.82 * comp_scale
		pos = Vector3(0.0, 0.045, 0.02) * comp_scale
	elif class_id == "hunter":
		rot_deg = Vector3(-16.0, 12.0, 82.0)
		w_scale = 0.84 * comp_scale
		pos = Vector3(0.02, 0.01, -0.02) * comp_scale

	_attach_to_bone(sk, bone_name, w_path, pos, rot_deg, Vector3.ONE * w_scale, "WeaponAttachment")
	var wa := sk.get_node_or_null("WeaponAttachment") as BoneAttachment3D
	if wa != null:
		var muzzle := Marker3D.new()
		muzzle.name = "MuzzlePoint"
		muzzle.position = _compute_muzzle_offset(class_id, pos, rot_deg, w_scale)
		wa.add_child(muzzle)
		wa.set_meta("w_pos", pos)
		wa.set_meta("w_rot", rot_deg)
		wa.set_meta("w_scale", w_scale)
		if class_id == "hunter":
			_set_bow_arrow_nodes_visible(wa, false)


static func _compute_muzzle_offset(class_id: String, pos: Vector3, rot_deg: Vector3, w_scale: float) -> Vector3:
	var local_tip := Vector3(0.0, 0.80, 0.0)
	match class_id:
		"assassin":
			local_tip = Vector3(0.0, 0.062, 0.98)
		"hunter":
			local_tip = Vector3(0.026, 0.015, 0.48)
		"mage":
			local_tip = Vector3(0.0, 1.24, 0.0)
	var b := Basis.from_euler(Vector3(deg_to_rad(rot_deg.x), deg_to_rad(rot_deg.y), deg_to_rad(rot_deg.z)))
	return pos + (b * (local_tip * w_scale))


const BACK_SOCKET_SPECS := {
	"royal_aegis_shield": {"bone": "lowerarm_l", "slot": "forearm_l", "f_pos": Vector3(-0.005, 0.088, 0.056), "m_pos": Vector3(-0.005, 0.088, 0.056), "rot_deg": Vector3(0.0, -5.0, 0.0), "f_scale": 0.96, "m_scale": 1.00},
	"ghibli_satchel": {"bone": "spine_01", "slot": "waist_hip", "f_pos": Vector3(0.105, 0.025, -0.175), "m_pos": Vector3(0.115, 0.025, -0.185), "rot_deg": Vector3(0.0, -20.0, -4.0), "f_scale": 1.00, "m_scale": 1.00},
	"soot_lantern_pack": {"bone": "spine_01", "slot": "waist_hip", "f_pos": Vector3(-0.100, 0.030, -0.168), "m_pos": Vector3(-0.105, 0.030, -0.178), "rot_deg": Vector3(0.0, 16.0, 0.0), "f_scale": 1.00, "m_scale": 1.00},
	"chicken_backpack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, -0.020, -0.155), "m_pos": Vector3(0.0, -0.020, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.92, "m_scale": 0.98},
	"kiki_jiji_basket": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, -0.025, -0.155), "m_pos": Vector3(0.0, -0.025, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.88, "m_scale": 0.94},
	"dual_katana": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.005, -0.158), "m_pos": Vector3(0.0, 0.005, -0.170), "rot_deg": Vector3.ZERO, "f_scale": 0.92, "m_scale": 0.98},
	"calcifer_lantern": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, -0.035, -0.155), "m_pos": Vector3(0.0, -0.035, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.92, "m_scale": 0.98},
	"kiki_broom_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.015, -0.158), "m_pos": Vector3(0.0, 0.015, -0.170), "rot_deg": Vector3.ZERO, "f_scale": 0.92, "m_scale": 0.98},
	"totoro_umbrella_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.015, -0.158), "m_pos": Vector3(0.0, 0.015, -0.170), "rot_deg": Vector3.ZERO, "f_scale": 0.92, "m_scale": 0.98},
	"ohmu_plush_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, -0.015, -0.155), "m_pos": Vector3(0.0, -0.015, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.88, "m_scale": 0.94},
	"seaplane_prop_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.010, -0.158), "m_pos": Vector3(0.0, 0.010, -0.170), "rot_deg": Vector3.ZERO, "f_scale": 0.88, "m_scale": 0.94},
	"goldfish_bubble_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.005, -0.156), "m_pos": Vector3(0.0, 0.005, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.82, "m_scale": 0.88},
	"borrower_pin_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, -0.005, -0.156), "m_pos": Vector3(0.0, -0.005, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.86, "m_scale": 0.92},
	"paper_plane_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, -0.005, -0.155), "m_pos": Vector3(0.0, -0.005, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.88, "m_scale": 0.94},
	"alpine_ski_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.000, -0.156), "m_pos": Vector3(0.0, 0.000, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.88, "m_scale": 0.94},
	"desert_carpet_pack": {"bone": "spine_03", "slot": "back", "f_pos": Vector3(0.0, 0.000, -0.156), "m_pos": Vector3(0.0, 0.000, -0.168), "rot_deg": Vector3.ZERO, "f_scale": 0.88, "m_scale": 0.94},
	"seraph_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"dragon_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"butterfly_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"aurora_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"phoenix_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"starlight_mantle": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"fairy_leaf_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"laputa_crystal_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.025, -0.160), "m_pos": Vector3(0.0, 0.025, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"sky_glider_pack": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.020, -0.160), "m_pos": Vector3(0.0, 0.020, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"spirit_paper_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.015, -0.160), "m_pos": Vector3(0.0, 0.015, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"sun_carpet_wings": {"bone": "spine_03", "slot": "wings", "f_pos": Vector3(0.0, 0.020, -0.160), "m_pos": Vector3(0.0, 0.020, -0.172), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.96},
	"arcane_halo": {"bone": "spine_03", "slot": "halo", "f_pos": Vector3(0.0, 0.165, -0.200), "m_pos": Vector3(0.0, 0.165, -0.210), "rot_deg": Vector3.ZERO, "f_scale": 0.86, "m_scale": 0.92},
	"moon_cloud_ribbon": {"bone": "spine_03", "slot": "halo", "f_pos": Vector3(0.0, 0.120, -0.190), "m_pos": Vector3(0.0, 0.120, -0.200), "rot_deg": Vector3.ZERO, "f_scale": 0.86, "m_scale": 0.92},
	"festival_taiko_halo": {"bone": "spine_03", "slot": "halo", "f_pos": Vector3(0.0, 0.215, -0.240), "m_pos": Vector3(0.0, 0.220, -0.250), "rot_deg": Vector3.ZERO, "f_scale": 0.90, "m_scale": 0.94},
}

# Per-category fit (R141): crowns/tiaras seated on the crown of the head, brimmed hats & caps sunk so the
# hat band wraps the hair line, hoods/wraps hugging the skull. Tuned visually with tools/render_headgear_fit_sheet.gd.
const HEADGEAR_SOCKET_SPECS := {
	"elven_crown": {"pos": Vector3(0.002, 0.368, -0.048), "rot_deg": Vector3.ZERO, "f_scale": 1.102, "m_scale": 1.113, "skip_male_lift": true, "male_offset": Vector3(-0.001, 0.014, 0.004)},
	"dragon_crown": {"pos": Vector3(0.000, 0.364, -0.044), "rot_deg": Vector3.ZERO, "f_scale": 1.092, "m_scale": 1.113, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.014, 0.004)},
	"frost_diadem": {"pos": Vector3(0.000, 0.384, -0.057), "rot_deg": Vector3.ZERO, "f_scale": 1.210, "m_scale": 1.232, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.016, 0.004)},
	"phoenix_crown": {"pos": Vector3(0.000, 0.370, -0.047), "rot_deg": Vector3.ZERO, "f_scale": 1.113, "m_scale": 1.134, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.016, 0.004)},
	"valkyrie_circlet": {"pos": Vector3(0.000, 0.372, -0.047), "rot_deg": Vector3.ZERO, "f_scale": 1.113, "m_scale": 1.134, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.016, 0.004)},
	"royal_cat_ears": {"pos": Vector3(0.001, 0.373, -0.050), "rot_deg": Vector3.ZERO, "f_scale": 1.040, "m_scale": 1.060, "skip_male_lift": true, "male_offset": Vector3(-0.001, 0.018, 0.000)},
	"sakura_tiara": {"pos": Vector3(0.000, 0.383, -0.056), "rot_deg": Vector3.ZERO, "f_scale": 1.176, "m_scale": 1.187, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.014, 0.003)},
	"royal_crystal_diadem": {"pos": Vector3(0.001, 0.383, -0.051), "rot_deg": Vector3.ZERO, "f_scale": 1.166, "m_scale": 1.188, "skip_male_lift": true, "male_offset": Vector3(-0.001, 0.016, 0.004)},
	"celestial_helm": {"pos": Vector3(0.000, 0.362, -0.049), "rot_deg": Vector3.ZERO, "f_scale": 1.102, "m_scale": 1.124, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.017, 0.004)},
	"ranger_hood": {"pos": Vector3(-0.001, 0.301, -0.022), "rot_deg": Vector3.ZERO, "f_scale": 1.071, "m_scale": 1.113, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"witch_hat": {"pos": Vector3(0.000, 0.288, -0.048), "rot_deg": Vector3(-5.0, 0.0, 0.0), "f_scale": 1.215, "m_scale": 1.122, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.018, 0.007)},
	"meadow_straw_hat": {"pos": Vector3(0.000, 0.314, -0.040), "rot_deg": Vector3(-4.0, 0.0, 0.0), "f_scale": 1.104, "m_scale": 1.150, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.021, 0.006)},
	"kiki_red_bow": {"pos": Vector3(0.000, 0.375, -0.025), "rot_deg": Vector3.ZERO, "f_scale": 0.980, "m_scale": 1.000, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"aviator_goggles": {"pos": Vector3(0.0, 0.378, 0.006), "rot_deg": Vector3(-10.0, 0.0, 0.0), "f_scale": 1.04, "m_scale": 1.08},
	"cloud_halo_beret": {"pos": Vector3(-0.003, 0.315, -0.053), "rot_deg": Vector3(-4.0, 0.0, -4.0), "f_scale": 1.075, "m_scale": 1.120, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"totoro_leaf_hood": {"pos": Vector3(0.000, 0.323, -0.036), "rot_deg": Vector3.ZERO, "f_scale": 1.092, "m_scale": 1.134, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"bathhouse_mask": {"pos": Vector3(0.0, 0.376, -0.002), "rot_deg": Vector3.ZERO, "f_scale": 1.02, "m_scale": 1.05},
	"sky_captain_cap": {"pos": Vector3(0.000, 0.335, -0.058), "rot_deg": Vector3.ZERO, "f_scale": 1.372, "m_scale": 1.265, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.012, 0.009)},
	"sunflower_bonnet": {"pos": Vector3(0.000, 0.302, -0.052), "rot_deg": Vector3(-3.0, 0.0, 0.0), "f_scale": 1.340, "m_scale": 1.300, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.015, 0.006)},
	"haku_dragon_circlet": {"pos": Vector3(0.000, 0.378, -0.028), "rot_deg": Vector3.ZERO, "f_scale": 1.071, "m_scale": 1.102, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.021, 0.006)},
	"mononoke_clay_mask": {"pos": Vector3(0.0, 0.384, -0.004), "rot_deg": Vector3.ZERO, "f_scale": 1.02, "m_scale": 1.05},
	"adriatic_flight_cap": {"pos": Vector3(0.0, 0.384, -0.008), "rot_deg": Vector3.ZERO, "f_scale": 1.06, "m_scale": 1.10},
	"harbor_sailor_cap": {"pos": Vector3(0.000, 0.332, -0.038), "rot_deg": Vector3.ZERO, "f_scale": 1.078, "m_scale": 1.040, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.014, 0.003)},
	"arrietty_clip_bow": {"pos": Vector3(0.000, 0.390, -0.031), "rot_deg": Vector3(4.0, 0.0, -8.0), "f_scale": 0.960, "m_scale": 1.000, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"baron_tophat": {"pos": Vector3(0.000, 0.287, -0.061), "rot_deg": Vector3(-3.0, 0.0, 0.0), "f_scale": 1.386, "m_scale": 1.380, "skip_male_lift": true, "male_offset": Vector3(-0.001, 0.020, 0.007)},
	"marnie_ribbon_hat": {"pos": Vector3(0.000, 0.296, -0.051), "rot_deg": Vector3(-4.0, 0.0, 0.0), "f_scale": 1.200, "m_scale": 1.250, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"frost_ushanka_crown": {"pos": Vector3(0.000, 0.338, -0.024), "rot_deg": Vector3.ZERO, "f_scale": 1.092, "m_scale": 1.134, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"desert_veil_turban": {"pos": Vector3(0.000, 0.335, -0.031), "rot_deg": Vector3.ZERO, "f_scale": 1.145, "m_scale": 1.188, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.020, 0.006)},
	"calcifer_ember_crown": {"pos": Vector3(0.000, 0.369, -0.043), "rot_deg": Vector3.ZERO, "f_scale": 1.040, "m_scale": 1.070, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.016, 0.004)},
	"tavern_chef_beret": {"pos": Vector3(0.000, 0.304, -0.060), "rot_deg": Vector3(-3.0, 0.0, 0.0), "f_scale": 1.263, "m_scale": 1.188, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.014, 0.006)},
	"ponyo_bubble_crown": {"pos": Vector3(0.000, 0.367, -0.044), "rot_deg": Vector3.ZERO, "f_scale": 1.040, "m_scale": 1.060, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.016, 0.004)},
	"clockwork_tophat": {"pos": Vector3(-0.001, 0.304, -0.060), "rot_deg": Vector3(-3.0, 0.0, 0.0), "f_scale": 1.346, "m_scale": 1.339, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.019, 0.006)},
	"starlight_witch_hat": {"pos": Vector3(-0.000, 0.289, -0.047), "rot_deg": Vector3(-5.0, 0.0, 0.0), "f_scale": 1.240, "m_scale": 1.144, "skip_male_lift": true, "male_offset": Vector3(0.000, 0.016, 0.006)},
}

# R142: per-model headgear pad for outfits whose built-in HeroHair shape differs from the baseline
# (RoyalHeroine.glb now has the taller/fuller seamless "flowing locks" shell). Crown-type pieces sit ON the
# hair surface, so they need more lift than hats, which wrap the head and just compress the hair.
const HEADGEAR_CROWN_IDS := ["elven_crown", "dragon_crown", "frost_diadem", "phoenix_crown", "valkyrie_circlet", "sakura_tiara", "royal_crystal_diadem", "haku_dragon_circlet", "calcifer_ember_crown", "ponyo_bubble_crown", "royal_cat_ears", "kiki_red_bow", "arrietty_clip_bow"]
# R143 shared hair kit: every hero outfit and standalone hairstyle now uses the same kit shell (scripts/blender/
# hair_flow_shell.py), so one fit per gender replaces the old per-model tweaks. HERO_MODEL_HEADGEAR_FIT stays as an
# optional per-model override on top of it.
const HERO_KIT_HEADGEAR_FIT := {
	"female": {"crown": {"y_lift": 0.012, "z_off": -0.004, "scale_mult": 1.05}, "hat": {"y_lift": 0.006, "z_off": 0.0, "scale_mult": 1.02}},
	"male": {"crown": {"y_lift": 0.0, "z_off": 0.0, "scale_mult": 1.0}, "hat": {"y_lift": 0.0, "z_off": 0.0, "scale_mult": 1.0}},
}
const HERO_MODEL_HEADGEAR_FIT := {}

# Adaptive vertical lift & subtle scale pad for taller/voluminous standalone hairstyles (measured against dome_y=0.460 baseline)
# Extra lift for standalone styles that keep something on top of the kit shell (buns, topknot, flame spikes).
const HERO_HAIR_HEADGEAR_FIT := {
	"space_buns": {"y_lift": 0.008, "scale_mult": 1.01},
	"calcifer_spiky": {"y_lift": 0.024, "scale_mult": 1.04},
	"warrior_topknot": {"y_lift": 0.012, "scale_mult": 1.01},
	"festival_odango_buns": {"y_lift": 0.022, "scale_mult": 1.03},
}


static func _resolve_socket_bone(sk: Skeleton3D, preferred_bone: String, slot: String) -> String:
	if not preferred_bone.is_empty() and sk.find_bone(preferred_bone) >= 0:
		return preferred_bone
	var fallbacks: Array = []
	match slot:
		"forearm_l":
			fallbacks = ["lowerarm_l", "LeftForeArm", "upperarm_l", "hand_l"]
		"forearm_r":
			fallbacks = ["lowerarm_r", "RightForeArm", "upperarm_r", "hand_r"]
		"waist_hip":
			fallbacks = ["spine_01", "pelvis", "spine_02", "Hips"]
		"head":
			fallbacks = ["head", "Head", "HEAD"]
		_:
			fallbacks = ["spine_03", "Chest", "Torso", "spine_02"]
	for cand in fallbacks:
		if sk.find_bone(String(cand)) >= 0:
			return String(cand)
	return ""


static func _get_outfit_back_pad(model_file: String, slot: String, gender: String) -> float:
	if slot in ["forearm_l", "forearm_r", "head"]:
		return 0.0
	if slot == "waist_hip":
		if model_file == "KaguyaMoonPrincess.glb":
			return -0.065
		if model_file == "ArriettyBorrower.glb":
			return -0.055
		if model_file in ["HowlAlpineCoat.glb", "BaronCatGentleman.glb", "ShoGardenScholar.glb", "JiroSkyDesigner.glb"]:
			return -0.045
		if model_file in ["NausicaaWinterCloak.glb", "PonyoBubbleMage.glb", "MarnieMarshDress.glb", "KushanaDesertNomad.glb", "ArrenOasisWanderer.glb", "SanFrostEmissary.glb", "HowlAnniversaryPrince.glb", "NausicaaOasisDancer.glb", "AshitakaDuneNomad.glb", "SophieClockworkScribe.glb", "BaronClockworkGent.glb", "ChihiroFestivalYukata.glb", "HakuFestivalHakama.glb", "KikiSkyStarWitch.glb", "PazuSkyNavigator.glb"]:
			return -0.038
		if model_file in ["ForestWanderer.glb", "AshitakaEmishi.glb", "HakuRiverGuardian.glb", "PazuSkyEngineer.glb", "HowlStarlightWizard.glb", "ChihiroBathhouse.glb"]:
			return -0.016
		return 0.0
	# Upper back / wings / halo (spine_03)
	if slot == "halo" and model_file == "KaguyaMoonPrincess.glb":
		return -0.105
	if model_file == "SpiritWolfPrincess.glb":
		return -0.088
	if model_file == "ForestWanderer.glb":
		return -0.052
	if model_file in ["NausicaaWinterCloak.glb", "FioSeaMechanic.glb", "NausicaaGlider.glb", "PazuSkyEngineer.glb", "SanFrostEmissary.glb"]:
		return -0.022
	if model_file in ["ChihiroBathhouse.glb", "KaguyaMoonPrincess.glb", "PonyoBubbleMage.glb", "ArriettyBorrower.glb", "MarnieMarshDress.glb", "Medieval.glb", "KushanaDesertNomad.glb", "ArrenOasisWanderer.glb", "HowlAnniversaryPrince.glb", "NausicaaOasisDancer.glb", "AshitakaDuneNomad.glb", "SophieClockworkScribe.glb", "BaronClockworkGent.glb", "ChihiroFestivalYukata.glb", "HakuFestivalHakama.glb", "KikiSkyStarWitch.glb", "PazuSkyNavigator.glb"]:
		return -0.015
	if gender == "female" and model_file in ["Adventurer.glb", "Punk.glb", "Soldier.glb", "SciFi.glb"]:
		return -0.012
	if model_file in ["HowlAlpineCoat.glb", "SkyAviator.glb", "PorcoAcePilot.glb", "SosukeHarborCaptain.glb", "BaronCatGentleman.glb"]:
		return -0.007
	return 0.0


static func _attach_back_accessory(hero_root: Node3D, sk: Skeleton3D, acc_id: String, gender: String, is_chibi: bool) -> void:
	var acc_path := GameConfig.get_back_accessory_model_path(acc_id)
	if acc_path.is_empty() or not ResourceLoader.exists(acc_path):
		return
	var spec: Dictionary = BACK_SOCKET_SPECS.get(acc_id, {
		"bone": "spine_03",
		"slot": "back",
		"f_pos": Vector3(0.0, 0.010, -0.155),
		"m_pos": Vector3(0.0, 0.010, -0.168),
		"rot_deg": Vector3.ZERO,
		"f_scale": 0.90,
		"m_scale": 0.96,
	})
	var slot := String(spec.get("slot", "back"))
	var bone_name := _resolve_socket_bone(sk, String(spec.get("bone", "spine_03")), slot)
	if bone_name.is_empty():
		return
	# Preserve HeroCape for forearm-mounted shields; hide it for upper-back, wing, halo, and waist-hip packs to avoid clipping.
	if is_chibi and slot in ["back", "wings", "halo", "waist_hip"]:
		_hide_named_nodes(hero_root, ["HeroCape", "CapeBorder"])

	var model_file := String(hero_root.get_meta("hero_model_file", ""))
	var is_male := (gender == "male")
	var pos: Vector3 = spec["m_pos"] if is_male else spec["f_pos"]
	var rot_deg: Vector3 = spec.get("rot_deg", Vector3.ZERO)
	var sc_val: float = float(spec["m_scale"] if is_male else spec["f_scale"])
	if acc_id == "soot_lantern_pack" and model_file == "RoyalHero.glb":
		# Mirror off RoyalHero's right-hip PrinceHipPouch onto rear-left hip cleanly.
		pos = Vector3(0.105, 0.030, -0.175)
		rot_deg = Vector3(0.0, -16.0, 0.0)
	pos.z += _get_outfit_back_pad(model_file, slot, gender)

	var rot_rad := Vector3(deg_to_rad(rot_deg.x), deg_to_rad(rot_deg.y), deg_to_rad(rot_deg.z))
	var acc_basis := Basis.from_euler(rot_rad).scaled(Vector3.ONE * sc_val)
	var local_xf := Transform3D(acc_basis, pos)
	if not is_chibi:
		var bidx := sk.find_bone(bone_name)
		var hero_to_sk := Transform3D.IDENTITY
		var cur: Node = sk
		while cur != null and cur != hero_root:
			if cur is Node3D:
				hero_to_sk = (cur as Node3D).transform * hero_to_sk
			cur = cur.get_parent()
		var rest_in_hero := hero_to_sk * sk.get_bone_global_rest(bidx)
		var desired_in_hero := Transform3D(acc_basis, rest_in_hero.origin + pos)
		local_xf = rest_in_hero.affine_inverse() * desired_in_hero

	var inst := _attach_to_bone(sk, bone_name, acc_path, Vector3.ZERO, Vector3.ZERO, Vector3.ONE, "BackAccessoryAttachment", local_xf)
	if inst != null:
		if slot in ["back", "waist_hip"]:
			_snap_back_acc_to_body(hero_root, sk, bone_name, inst, "%s|%s|%s|%s" % [model_file, acc_id, gender, slot])
		inst.name = "BackAccVisual"
		inst.set_meta("acc_id", acc_id)
		inst.set_meta("acc_slot", slot)
		inst.set_meta("base_transform", inst.transform)


# R143b: back / hip packs are offset from a bone by a fixed amount, so every outfit with a different body width
# left them floating (or sunk) and needed another hand-tuned pad. Measure the real rest-pose gap between the
# pack's inner face and the body under it, then slide the pack along its outward direction until it just touches.
static var _back_snap_cache := {}
const BACK_SNAP_EMBED := 0.004      # sink this far into the cloth so no light leaks between pack and body
const BACK_SNAP_MAX_SHIFT := 0.09
const BACK_SNAP_CELL := 0.02


static func _xf_to_ancestor(node: Node, ancestor: Node) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var cur: Node = node
	while cur != null and cur != ancestor:
		if cur is Node3D:
			xf = (cur as Node3D).transform * xf
		cur = cur.get_parent()
	return xf


static func _visible_up_to(node: Node, top: Node) -> bool:
	var cur: Node = node
	while cur != null and cur != top:
		if cur is Node3D and not (cur as Node3D).visible:
			return false
		cur = cur.get_parent()
	return true


static func _mesh_points(mi: MeshInstance3D, xf: Transform3D, max_pts: int) -> PackedVector3Array:
	var out := PackedVector3Array()
	if mi.mesh == null:
		return out
	var total := 0
	for si in range(mi.mesh.get_surface_count()):
		total += (mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX] as PackedVector3Array).size()
	var stride := maxi(1, total / maxi(1, max_pts))
	for si in range(mi.mesh.get_surface_count()):
		var verts: PackedVector3Array = mi.mesh.surface_get_arrays(si)[Mesh.ARRAY_VERTEX]
		var i := 0
		while i < verts.size():
			out.append(xf * verts[i])
			i += stride
	return out


static func _snap_cell_gaps(pts: PackedVector3Array, acc_min: Dictionary, o: Vector3, d: Vector3, side: Vector3, lo_p: float, hi_p: float, lo_y: float, hi_y: float) -> Array[float]:
	var cell_max := {}
	for q in pts:
		var pp := (q - o).dot(side)
		if pp < lo_p or pp > hi_p or q.y < lo_y or q.y > hi_y:
			continue
		var key := Vector2i(int(floor(pp / BACK_SNAP_CELL)), int(floor(q.y / BACK_SNAP_CELL)))
		if not acc_min.has(key):
			continue
		var dd := (q - o).dot(d)
		if not cell_max.has(key) or dd > float(cell_max[key]):
			cell_max[key] = dd
	var gaps: Array[float] = []
	for key in cell_max:
		var g := float(acc_min[key]) - float(cell_max[key])
		if g > -0.06:   # ignore straps/hooks that wrap around the body
			gaps.append(g)
	gaps.sort()
	return gaps


static func _snap_back_acc_to_body(hero_root: Node3D, sk: Skeleton3D, bone_name: String, inst: Node3D, cache_key: String) -> void:
	var bidx := sk.find_bone(bone_name)
	if bidx < 0:
		return
	var bone_rest := sk.get_bone_global_rest(bidx)
	var shift: Vector3
	if _back_snap_cache.has(cache_key):
		shift = _back_snap_cache[cache_key]
	else:
		var t0 := Time.get_ticks_usec()
		shift = Vector3.ZERO
		# pack points, skeleton space (rest pose)
		var acc_xf := bone_rest * inst.transform
		var acc_pts := PackedVector3Array()
		for n in inst.find_children("*", "MeshInstance3D", true, false):
			acc_pts.append_array(_mesh_points(n as MeshInstance3D, acc_xf * _xf_to_ancestor(n, inst), 1500))
		# body points: the outfit's own visible meshes incl. its hair (a pack sits over a ponytail), no attachments
		var sk_from_hero := _xf_to_ancestor(sk, hero_root).affine_inverse()
		var body_pts := PackedVector3Array()
		var hair_pts := PackedVector3Array()
		for n in hero_root.find_children("*", "MeshInstance3D", true, false):
			var mi := n as MeshInstance3D
			var skip := false
			var cur: Node = mi
			while cur != null and cur != hero_root:
				if cur is BoneAttachment3D:
					skip = true
					break
				cur = cur.get_parent()
			if skip or not _visible_up_to(mi, hero_root):
				continue
			var pts := _mesh_points(mi, sk_from_hero * _xf_to_ancestor(mi, hero_root), 6000)
			if String(mi.name).begins_with("HeroHair") or String(mi.name).begins_with("HeroBraids"):
				hair_pts.append_array(pts)
			else:
				body_pts.append_array(pts)
		if acc_pts.size() > 8 and body_pts.size() > 8:
			var o := bone_rest.origin
			var c := Vector3.ZERO
			for q in acc_pts:
				c += q
			c /= float(acc_pts.size())
			var d := Vector3(c.x - o.x, 0.0, c.z - o.z)
			if d.length() > 0.02:
				d = d.normalized()
				var side := Vector3.UP.cross(d).normalized()
				var acc_min := {}
				var lo_p := INF
				var hi_p := -INF
				var lo_y := INF
				var hi_y := -INF
				for q in acc_pts:
					var pp := (q - o).dot(side)
					lo_p = minf(lo_p, pp)
					hi_p = maxf(hi_p, pp)
					lo_y = minf(lo_y, q.y)
					hi_y = maxf(hi_y, q.y)
					var key := Vector2i(int(floor(pp / BACK_SNAP_CELL)), int(floor(q.y / BACK_SNAP_CELL)))
					var dd := (q - o).dot(d)
					if not acc_min.has(key) or dd < float(acc_min[key]):
						acc_min[key] = dd
				var gaps := _snap_cell_gaps(body_pts, acc_min, o, d, side, lo_p, hi_p, lo_y, hi_y)
				var hair_gaps := _snap_cell_gaps(hair_pts, acc_min, o, d, side, lo_p, hi_p, lo_y, hi_y)
				if gaps.size() >= 3:
					# torso: a low percentile, so a hanging arm or a stray vertex can't hold the pack off the back;
					# the outfit's own hair (ponytail / braids over the back) must always be cleared
					var gap := gaps[int(gaps.size() * 0.15)]
					if not hair_gaps.is_empty():
						gap = minf(gap, hair_gaps[0])
					var move := clampf(gap + BACK_SNAP_EMBED, -BACK_SNAP_MAX_SHIFT, BACK_SNAP_MAX_SHIFT)
					shift = -d * move
		_back_snap_cache[cache_key] = shift
		if OS.has_environment("RCR_BA_DEBUG"):
			print("[BACK_SNAP] %s shift=%s len=%.3f acc_pts=%d body_pts=%d ms=%.1f" % [cache_key, str(shift), shift.length(), acc_pts.size(), body_pts.size(), (Time.get_ticks_usec() - t0) / 1000.0])
	if shift.length() > 0.0005:
		var t := inst.transform
		t.origin += bone_rest.basis.inverse() * shift
		inst.transform = t


static func _attach_headgear(hero_root: Node3D, sk: Skeleton3D, headgear_id: String, gender: String, is_chibi: bool) -> void:
	var hg_path := GameConfig.get_headgear_model_path(headgear_id)
	if hg_path.is_empty() or not ResourceLoader.exists(hg_path):
		return
	var bone_name := _resolve_socket_bone(sk, "head", "head")
	if bone_name.is_empty():
		return
	# Hide built-in royal tiara headband so custom crowns replace it cleanly without clipping
	if is_chibi:
		_hide_named_nodes(hero_root, ["HeroTiara", "TiaraGem"])

	var spec: Dictionary = HEADGEAR_SOCKET_SPECS.get(headgear_id, {
		"pos": Vector3(0.0, 0.392, -0.008),
		"rot_deg": Vector3.ZERO,
		"f_scale": 1.00,
		"m_scale": 1.04,
	})
	var is_male := (gender == "male")
	var pos: Vector3 = spec.get("pos", Vector3(0.0, 0.392, -0.008))
	var rot_deg: Vector3 = spec.get("rot_deg", Vector3.ZERO)
	var sc_val: float = float(spec["m_scale"] if is_male else spec["f_scale"])
	var model_file := String(hero_root.get_meta("hero_model_file", ""))
	var hero_hair_id := String(hero_root.get_meta("hero_hair_id", "outfit_default"))
	var has_standalone_hair := (not hero_hair_id.is_empty() and hero_hair_id != "outfit_default")
	if is_male and not has_standalone_hair:
		if spec.has("male_offset"):
			pos += spec["male_offset"] as Vector3
		elif not bool(spec.get("skip_male_lift", false)):
			pos += Vector3(0.0, 0.020, 0.006)
	var kit_cat := "crown" if headgear_id in HEADGEAR_CROWN_IDS else "hat"
	# standalone hairstyles are the female-height kit shell on either head
	var kit_fit: Dictionary = HERO_KIT_HEADGEAR_FIT["female" if (has_standalone_hair or not is_male) else "male"][kit_cat]
	pos.y += float(kit_fit.get("y_lift", 0.0))
	pos.z += float(kit_fit.get("z_off", 0.0))
	sc_val *= float(kit_fit.get("scale_mult", 1.0))
	if not has_standalone_hair and HERO_MODEL_HEADGEAR_FIT.has(model_file):
		var mfit: Dictionary = HERO_MODEL_HEADGEAR_FIT[model_file]["crown" if headgear_id in HEADGEAR_CROWN_IDS else "hat"]
		pos.y += float(mfit.get("y_lift", 0.0))
		pos.z += float(mfit.get("z_off", 0.0))
		sc_val *= float(mfit.get("scale_mult", 1.0))
	if not has_standalone_hair:
		if model_file == "Formal.glb":
			pos += Vector3(0.0, 0.025, 0.0)
		elif model_file == "PazuSkyEngineer.glb":
			pos += Vector3(0.0, 0.018, 0.0)
	elif HERO_HAIR_HEADGEAR_FIT.has(hero_hair_id):
		var hfit: Dictionary = HERO_HAIR_HEADGEAR_FIT[hero_hair_id]
		pos.y += float(hfit.get("y_lift", 0.0))
		sc_val *= float(hfit.get("scale_mult", 1.0))

	var rot_rad := Vector3(deg_to_rad(rot_deg.x), deg_to_rad(rot_deg.y), deg_to_rad(rot_deg.z))
	var hg_basis := Basis.from_euler(rot_rad).scaled(Vector3.ONE * sc_val)
	var local_xf := Transform3D(hg_basis, pos)
	if not is_chibi:
		var bidx := sk.find_bone(bone_name)
		var hero_to_sk := Transform3D.IDENTITY
		var cur: Node = sk
		while cur != null and cur != hero_root:
			if cur is Node3D:
				hero_to_sk = (cur as Node3D).transform * hero_to_sk
			cur = cur.get_parent()
		var rest_in_hero := hero_to_sk * sk.get_bone_global_rest(bidx)
		var desired_in_hero := Transform3D(hg_basis, rest_in_hero.origin + pos)
		local_xf = rest_in_hero.affine_inverse() * desired_in_hero

	var inst := _attach_to_bone(sk, bone_name, hg_path, Vector3.ZERO, Vector3.ZERO, Vector3.ONE, "HeadgearAttachment", local_xf)
	if inst != null:
		inst.name = "HeadgearVisual"
		inst.set_meta("headgear_id", headgear_id)
		_enhance_baked_ao(inst)


static func _attach_hero_hair(hero_root: Node3D, sk: Skeleton3D, hero_hair_id: String, _gender: String, is_chibi: bool) -> void:
	var hair_path := GameConfig.get_hero_hair_model_path(hero_hair_id)
	if hair_path.is_empty() or not ResourceLoader.exists(hair_path):
		return
	var bone_name := _resolve_socket_bone(sk, "head", "head")
	if bone_name.is_empty():
		return
	var old_ha := sk.get_node_or_null("HeroHairAttachment")
	if old_ha != null:
		_retain_node_materials(old_ha)
		sk.remove_child(old_ha)
		old_ha.queue_free()
	# Hide built-in outfit hair/braids/tiara BEFORE attaching standalone hair so zero old hair clips through
	_hide_named_nodes(hero_root, ["HeroHair", "HeroBraids", "HeroTiara", "TiaraGem"])

	var local_xf := Transform3D.IDENTITY
	if not is_chibi:
		var bidx := sk.find_bone(bone_name)
		var hero_to_sk := Transform3D.IDENTITY
		var cur: Node = sk
		while cur != null and cur != hero_root:
			if cur is Node3D:
				hero_to_sk = (cur as Node3D).transform * hero_to_sk
			cur = cur.get_parent()
		var rest_in_hero := hero_to_sk * sk.get_bone_global_rest(bidx)
		var desired_in_hero := Transform3D(Basis.IDENTITY, rest_in_hero.origin)
		local_xf = rest_in_hero.affine_inverse() * desired_in_hero

	var inst := _attach_to_bone(sk, bone_name, hair_path, Vector3.ZERO, Vector3.ZERO, Vector3.ONE, "HeroHairAttachment", local_xf)
	if inst != null:
		inst.name = "HeroHairVisual"
		inst.set_meta("hero_hair_id", hero_hair_id)
		_enhance_baked_ao(inst)


static func _hide_named_nodes(node: Node, substrs: Array) -> void:
	if node is Node3D:
		for s in substrs:
			if String(s) in node.name:
				(node as Node3D).visible = false
				break
	for ch in node.get_children():
		_hide_named_nodes(ch, substrs)


static func _attach_to_bone(sk: Skeleton3D, bone_name: String, glb_path: String, pos: Vector3, rot_deg: Vector3, sc: Vector3, attach_name: String = "", custom_xform: Variant = null) -> Node3D:
	if sk.find_bone(bone_name) < 0 or not ResourceLoader.exists(glb_path):
		return null
	var ps: PackedScene = load(glb_path)
	if ps == null:
		return null
	var ba := BoneAttachment3D.new()
	if not attach_name.is_empty():
		ba.name = attach_name
	ba.bone_name = bone_name
	sk.add_child(ba)
	var inst := ps.instantiate() as Node3D
	if custom_xform is Transform3D:
		inst.transform = custom_xform as Transform3D
	else:
		inst.position = pos
		inst.rotation_degrees = rot_deg
		inst.scale = sc
	ba.add_child(inst)
	if attach_name == "WeaponAttachment":
		ba.set_meta("weapon_path", glb_path)
		ba.set_meta("is_mythic_weapon", false)
		ba.set_meta("has_rarity_tint", false)
	return inst


static func swap_weapon_model_tier(hero_node: Node, class_id: String, rarity: int) -> bool:
	if hero_node == null or not is_instance_valid(hero_node):
		return false
	var wa := hero_node.find_child("WeaponAttachment", true, false) as BoneAttachment3D
	if wa == null:
		return false
	var cdef: Dictionary = GameConfig.CLASSES.get(class_id, GameConfig.CLASSES["warrior"])
	var use_mythic := (rarity >= 3)
	var desired_path := String(cdef.get("mythic_weapon_model", cdef["weapon_model"])) if use_mythic else String(cdef["weapon_model"])
	if desired_path.is_empty() or not ResourceLoader.exists(desired_path):
		return false
	if String(wa.get_meta("weapon_path", "")) == desired_path:
		return false

	# Preserve exact grip transform from existing attached weapon root
	var old_w: Node3D = null
	for ch in wa.get_children():
		if ch is Node3D and ch.name != "RarityAuraOrb" and ch.name != "RarityAuraLight" and ch.name != "MuzzlePoint":
			old_w = ch as Node3D
			break
	var saved_pos := old_w.position if old_w != null else Vector3.ZERO
	var saved_rot := old_w.rotation_degrees if old_w != null else Vector3.ZERO
	var saved_sc := old_w.scale if old_w != null else Vector3.ONE
	if old_w != null:
		wa.remove_child(old_w)
		old_w.queue_free()

	var ps: PackedScene = load(desired_path)
	if ps == null:
		return false
	var new_w := ps.instantiate() as Node3D
	new_w.position = saved_pos
	new_w.rotation_degrees = saved_rot
	new_w.scale = saved_sc
	wa.add_child(new_w)
	wa.move_child(new_w, 0)
	wa.set_meta("weapon_path", desired_path)
	wa.set_meta("is_mythic_weapon", use_mythic)
	_enhance_baked_ao(new_w)
	if class_id == "hunter":
		_set_bow_arrow_nodes_visible(wa, false)
	return true


static func set_bow_arrow_visible(hero_node: Node, show_arrow: bool) -> void:
	if hero_node == null or not is_instance_valid(hero_node):
		return
	var wa := hero_node.find_child("WeaponAttachment", true, false)
	if wa != null:
		_set_bow_arrow_nodes_visible(wa, show_arrow)


static func _set_bow_arrow_nodes_visible(node: Node, show_arrow: bool) -> void:
	if node is Node3D:
		var nlow := node.name.to_lower()
		if ("arrow" in nlow or "mbowarr" in nlow) and not ("guard" in nlow):
			(node as Node3D).visible = show_arrow
	for ch in node.get_children():
		_set_bow_arrow_nodes_visible(ch, show_arrow)


static func apply_weapon_rarity_glow(hero_node: Node, rarity: int) -> void:
	if hero_node == null or not is_instance_valid(hero_node):
		return
	var wa := hero_node.find_child("WeaponAttachment", true, false)
	if wa == null:
		return

	var clamped := clampi(rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
	var col: Color = GameConfig.RARITY_TIERS[clamped]["color"]

	# Keep RarityAuraOrb/Light direct children of WeaponAttachment for existing lookups while compensating Armature scale via the weapon root transform.
	var weapon_root := wa.get_child(0) as Node3D if (wa.get_child_count() > 0 and wa.get_child(0) is Node3D) else null
	var host_xf: Transform3D = weapon_root.transform if weapon_root != null else Transform3D.IDENTITY
	var host_scale: float = absf(weapon_root.scale.x) if weapon_root != null else 1.0
	var aura_orb := wa.get_node_or_null("RarityAuraOrb") as MeshInstance3D
	var aura_light := wa.get_node_or_null("RarityAuraLight") as OmniLight3D

	if clamped <= 0:
		if bool(wa.get_meta("has_rarity_tint", false)):
			_restore_weapon_mats(wa)
			wa.set_meta("has_rarity_tint", false)
		if aura_orb != null:
			aura_orb.visible = false
		if aura_light != null:
			aura_light.visible = false
		return

	if not bool(wa.get_meta("is_mythic_weapon", false)):
		_tint_weapon_mats(wa, col, clamped)
		wa.set_meta("has_rarity_tint", true)

	if aura_orb == null:
		var sm := SphereMesh.new()
		sm.radius = 0.08
		sm.height = 0.16
		var amat := StandardMaterial3D.new()
		amat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		amat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.material = amat
		aura_orb = MeshInstance3D.new()
		aura_orb.name = "RarityAuraOrb"
		aura_orb.mesh = sm
		aura_orb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		wa.add_child(aura_orb)

	aura_orb.position = host_xf.origin
	var omat := (aura_orb.mesh as SphereMesh).material as StandardMaterial3D
	omat.albedo_color = Color(col.r, col.g, col.b, 0.14)
	omat.emission_enabled = true
	omat.emission = col
	omat.emission_energy_multiplier = 0.8 + 0.3 * float(clamped)
	aura_orb.scale = Vector3.ONE * ((0.18 + 0.04 * float(clamped)) * host_scale)
	aura_orb.visible = true

	if clamped >= 2:
		if aura_light == null:
			aura_light = OmniLight3D.new()
			aura_light.name = "RarityAuraLight"
			aura_light.omni_range = 2.6
			wa.add_child(aura_light)
		aura_light.position = host_xf.origin
		aura_light.scale = Vector3.ONE * host_scale
		aura_light.light_color = col
		aura_light.light_energy = 0.35 * float(clamped)
		aura_light.visible = true
	elif aura_light != null:
		aura_light.visible = false


static var _retired_mats: Array[Material] = []


static func _set_surface_override_safe(mi: MeshInstance3D, si: int, mat: Material) -> void:
	if mi == null or mi.mesh == null or mat == null:
		return
	var prev := mi.get_surface_override_material(si)
	if prev != null and prev != mat:
		_retired_mats.append(prev)
		if _retired_mats.size() > 1536:
			_retired_mats.pop_front()
	mi.set_surface_override_material(si, mat)


static func _retain_node_materials(node: Node) -> void:
	if node == null:
		return
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var ov := mi.get_surface_override_material(si)
				if ov != null:
					_retired_mats.append(ov)
					if _retired_mats.size() > 1536:
						_retired_mats.pop_front()
	for ch in node.get_children():
		_retain_node_materials(ch)


static func _clear_surface_override_safe(mi: MeshInstance3D, si: int) -> void:
	if mi == null or mi.mesh == null:
		return
	if mi.get_surface_override_material(si) == null:
		return
	var orig := mi.mesh.surface_get_material(si)
	if orig != null:
		_set_surface_override_safe(mi, si, orig)


static func _restore_weapon_mats(node: Node) -> void:
	if node is MeshInstance3D and node.name != "RarityAuraOrb":
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				_clear_surface_override_safe(mi, si)
	for ch in node.get_children():
		_restore_weapon_mats(ch)


static func _tint_weapon_mats(node: Node, col: Color, rarity: int) -> void:
	if node is MeshInstance3D and node.name != "RarityAuraOrb":
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			if not mi.has_meta("orig_mats"):
				var orig: Array = []
				for si in range(mi.mesh.get_surface_count()):
					orig.append(mi.get_active_material(si))
				mi.set_meta("orig_mats", orig)
			var orig_mats: Array = mi.get_meta("orig_mats")
			for si in range(mi.mesh.get_surface_count()):
				var src: Material = orig_mats[si] if si < orig_mats.size() else null
				var m: StandardMaterial3D
				var was_emissive := false
				if src is StandardMaterial3D:
					var s3d := src as StandardMaterial3D
					was_emissive = s3d.emission_enabled
					m = s3d.duplicate() as StandardMaterial3D
				else:
					m = StandardMaterial3D.new()
				if was_emissive:
					# Blaze runes, crystals, optic lenses, venom vial, and energy bowstring in rarity tier glow!
					m.emission_enabled = true
					m.emission = m.emission.lerp(col, 0.58)
					m.emission_energy_multiplier = maxf(m.emission_energy_multiplier, 2.0) + 0.65 * float(rarity)
				else:
					# Preserve crisp multi-material steel, wood, leather & gold PBR contrast with subtle rim prestige
					m.emission_enabled = false
					if m.metallic >= 0.45:
						m.albedo_color = m.albedo_color.lerp(col, 0.08 * float(rarity))
						m.roughness = maxf(0.10, m.roughness - 0.025 * float(rarity))
					m.rim_enabled = true
					m.rim = (0.28 + 0.16 * float(rarity)) if m.metallic >= 0.45 else (0.14 * float(rarity))
					m.rim_tint = 0.72
				_set_surface_override_safe(mi, si, m)
	for ch in node.get_children():
		_tint_weapon_mats(ch, col, rarity)


static func apply_skin(root_node: Node, skin_id: String) -> void:
	if root_node != null and (root_node.has_meta("is_royal_custom") or root_node.has_meta("is_royal_heroine")) and skin_id == "royal_azure":
		return
	var skin: Dictionary = GameConfig.SKINS.get(skin_id, GameConfig.SKINS["royal_azure"])
	_apply_recursive(root_node, skin)


static func apply_hero_hair_color(root_node: Node, hair_color_id: String) -> void:
	if root_node == null or not is_instance_valid(root_node):
		return
	if hair_color_id.is_empty() or hair_color_id == "outfit_default":
		return
	var cdef: Dictionary = GameConfig.get_hero_hair_color_def(hair_color_id)
	if bool(cdef.get("is_default", false)) or not cdef.has("color"):
		return
	var col: Color = cdef["color"]
	_apply_hero_hair_color_rec(root_node, col, false)


static func _apply_hero_hair_color_rec(node: Node, col: Color, in_hair_subtree: bool) -> void:
	if node == null:
		return
	if node.name in ["WeaponAttachment", "HeadgearAttachment", "BackAccessoryAttachment", "BackAccAttachment", "HeadgearVisual", "BackAccVisual"]:
		return
	var is_hair_node := in_hair_subtree or (node.name in ["HeroHairVisual", "HeroHairAttachment", "HeroHair", "HeroBraids"])
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var orig_mat: Material = mi.mesh.surface_get_material(si)
				var active_mat: Material = mi.get_active_material(si)
				var src: Material = orig_mat if (orig_mat is BaseMaterial3D) else active_mat
				if not (src is BaseMaterial3D):
					continue
				var mname := src.resource_name.to_lower()
				if mname.is_empty() and active_mat != null:
					mname = active_mat.resource_name.to_lower()
				if mname.begins_with("hairacc_") or mname.begins_with("hairribbon_") or "hairband" in mname:
					continue
				var blocked := false
				for blk in ["skin", "eye", "brow", "lip", "mouth"]:
					if blk in mname:
						blocked = true
						break
				if blocked:
					continue
				var should_recolor := (mname == "hero_hair") or (is_hair_node and ("hair" in mname))
				if should_recolor:
					var hm := _dup_mat(src as BaseMaterial3D, col, 0.05, 0.40, Color.BLACK, 0.0, true)
					_set_surface_override_safe(mi, si, hm)
	for ch in node.get_children():
		_apply_hero_hair_color_rec(ch, col, is_hair_node)


static func apply_hero_skin_tone(root_node: Node, skin_tone_id: String) -> void:
	if root_node == null or not is_instance_valid(root_node):
		return
	if skin_tone_id.is_empty() or skin_tone_id == "outfit_default":
		return
	var tdef: Dictionary = GameConfig.get_hero_skin_tone_def(skin_tone_id)
	if bool(tdef.get("is_default", false)) or not tdef.has("color"):
		return
	var skin_col: Color = tdef["color"]
	var blush_col: Color = tdef.get("blush", Color(0.98, 0.56, 0.59))
	_apply_hero_skin_tone_rec(root_node, skin_col, blush_col)


static func _apply_hero_skin_tone_rec(node: Node, skin_col: Color, blush_col: Color) -> void:
	if node == null:
		return
	if node.name in ["WeaponAttachment", "HeadgearAttachment", "BackAccessoryAttachment", "BackAccAttachment", "HeadgearVisual", "BackAccVisual", "HeroHairVisual", "HeroHairAttachment"]:
		return
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var orig_mat: Material = mi.mesh.surface_get_material(si)
				var active_mat: Material = mi.get_active_material(si)
				var src: Material = orig_mat if (orig_mat is BaseMaterial3D) else active_mat
				if not (src is BaseMaterial3D):
					continue
				var mname := src.resource_name.to_lower()
				if mname.is_empty() and active_mat != null:
					mname = active_mat.resource_name.to_lower()
				if mname == "hero_skin" or (mname == "skin") or (mname.ends_with("_skin") and not ("chicken" in mname or "mount" in mname)):
					var sm := _dup_mat(src as BaseMaterial3D, skin_col, 0.0, 0.54, Color.BLACK, 0.0, true)
					_set_surface_override_safe(mi, si, sm)
				elif mname == "hero_lips" or mname == "hero_lips_smile":
					var bm := _dup_mat(src as BaseMaterial3D, blush_col, 0.0, 0.64, Color.BLACK, 0.0, true)
					_set_surface_override_safe(mi, si, bm)
	for ch in node.get_children():
		_apply_hero_skin_tone_rec(ch, skin_col, blush_col)


static func _apply_recursive(node: Node, skin: Dictionary) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var is_head := "head" in mi.name.to_lower()
			var is_weapon_mesh := false
			var p := mi.get_parent()
			while p != null:
				if "weapon" in p.name.to_lower():
					is_weapon_mesh = true
					break
				p = p.get_parent()
			if not is_weapon_mesh:
				for si in range(mi.mesh.get_surface_count()):
					var base_mat := mi.get_active_material(si)
					if base_mat is BaseMaterial3D:
						var new_mat := _recolor_material(base_mat as BaseMaterial3D, skin, is_head)
						if new_mat != null:
							_set_surface_override_safe(mi, si, new_mat)

	for ch in node.get_children():
		_apply_recursive(ch, skin)


static func _recolor_material(src: BaseMaterial3D, skin: Dictionary, is_head: bool) -> StandardMaterial3D:
	var mname := src.resource_name.to_lower()
	if mname.is_empty():
		return null
	if mname.begins_with("pack_") or mname.begins_with("hairacc_") or mname.begins_with("hairacc_aurora") or mname.begins_with("hairacc_desert") or mname.begins_with("hairacc_clockwork") or mname.begins_with("hairacc_festival") or mname.begins_with("hairacc_sky") or mname.begins_with("hairribbon_") or mname.begins_with("penguinparka_") or mname.begins_with("camelplush_") or mname.begins_with("owlclock_") or mname.begins_with("taiyakifest_") or mname.begins_with("taikohalo_") or mname.begins_with("clockhat_") or mname.begins_with("starwitchhat_") or mname.begins_with("cloudsheep_") or mname.begins_with("suncarpet_") or mname.begins_with("starmane_") or mname.begins_with("autumnmane_") or mname.begins_with("festivalmane_") or mname.begins_with("cloudmane_") or mname.begins_with("phoenix_") or mname.begins_with("katana_") or mname.begins_with("aurora_") or mname.begins_with("valk_") or mname.begins_with("catear_") or mname.begins_with("starmantle_") or mname.begins_with("sakuratiara_") or mname.begins_with("fairyleaf_") or mname.begins_with("crystaldiadem_") or mname.begins_with("strawhat_") or mname.begins_with("kikibow_") or mname.begins_with("rucksack_") or mname.begins_with("glider_") or mname.begins_with("gogglehead_") or mname.begins_with("jiji_") or mname.begins_with("sootpack_") or mname.begins_with("cloudberet_") or mname.begins_with("totorohead_") or mname.begins_with("spiritrib_") or mname.begins_with("spiritmask_") or mname.begins_with("calcifer_") or mname.begins_with("laputawing_") or mname.begins_with("skycap_") or mname.begins_with("kikibroom_") or mname.begins_with("sunbonnet_") or mname.begins_with("seapack_") or mname.begins_with("flightcap_") or mname.begins_with("fishpack_") or mname.begins_with("sailcap_") or mname.begins_with("borrowpack_") or mname.begins_with("arriettyclip_") or mname.begins_with("mooncloud_") or mname.begins_with("baronhat_") or mname.begins_with("paperpack_") or mname.begins_with("marniehat_") or mname.begins_with("alpski_") or mname.begins_with("frosthat_") or mname.begins_with("desertpack_") or mname.begins_with("desertturban_") or mname.begins_with("kodamawreath_") or mname.begins_with("chefberet_") or mname.begins_with("bubblecrown_"):
		return null

	# RoyalHeroine dedicated material naming rules
	if mname.begins_with("hero_"):
		if mname in ["hero_skin", "hero_eyes", "hero_eyes_iris", "hero_eyes_white", "hero_eyelash", "hero_eyelash_mouth", "hero_eyebrow", "hero_lips", "hero_lips_smile"]:
			return null
		if mname == "hero_hair":
			return _dup_mat(src, skin["hair"], 0.05, 0.40, Color.BLACK, 0.0, true)
		if mname == "hero_primary_blue" or mname == "hero_hairband":
			return _dup_mat(src, skin["primary"], float(skin["metallic"]), float(skin["roughness"]))
		if mname == "hero_primary_light":
			return _dup_mat(src, skin["primary"].lightened(0.22), 0.18, 0.32)
		if mname == "hero_cape":
			return _dup_mat(src, skin["cape"], 0.04, 0.58)
		if mname == "hero_trim_bronze":
			return _dup_mat(src, skin["trim_metal"], 0.84, 0.26)
		if mname == "hero_gem_sapphire":
			return _dup_mat(src, skin["gem_glow"], 0.10, 0.08, skin["gem_glow"], 1.2)
		if mname == "hero_secondary_leather":
			return _dup_mat(src, skin["secondary"], 0.05, 0.50)
		return null

	# Special head rules: preserve skin, eyes, brows, lips, and treat Medieval_Head's "White" as hair & "DarkBrown" as hood!
	if is_head:
		for k in HAIR_KEYS:
			if k in mname:
				return _dup_mat(src, skin["hair"], 0.05, 0.56)
		if mname == "white":
			return _dup_mat(src, skin["hair"], 0.05, 0.56)
		if mname == "darkbrown":
			return _dup_mat(src, skin["primary"], float(skin["metallic"]), float(skin["roughness"]))
		if mname == "purple":
			return _dup_mat(src, skin["primary"], float(skin["metallic"]), float(skin["roughness"]))
		if mname == "pink":
			return _dup_mat(src, skin["primary"], 0.05, 0.55)
		if mname == "blue":
			return _dup_mat(src, skin["gem_glow"], 0.2, 0.25, skin["gem_glow"], 1.8)
		for k in METAL_KEYS:
			if k in mname:
				return _dup_mat(src, skin["trim_metal"], 0.88, 0.24)
		for k in GEM_KEYS:
			if k in mname:
				return _dup_mat(src, skin["gem_glow"], 0.15, 0.15, skin["gem_glow"], 3.0)
		return null # Keep skin, eyes, brows, mouth untouched!

	# Body / Legs / Feet / Accessories
	for k in BODY_NEVER_TINT:
		if k in mname:
			return null
	for k in HAIR_KEYS:
		if k in mname:
			return _dup_mat(src, skin["hair"], 0.05, 0.56)
	for k in GEM_KEYS:
		if k in mname:
			return _dup_mat(src, skin["gem_glow"], 0.15, 0.15, skin["gem_glow"], 3.2)
	if "dragon" in mname or "membrane" in mname:
		var dc: Color = (skin["primary"] as Color).darkened(0.22)
		return _dup_mat(src, dc, 0.22, 0.36)
	if "wing" in mname or "feather" in mname:
		var wc: Color = (skin["primary"] as Color).lerp(Color(0.96, 0.98, 1.0), 0.58)
		return _dup_mat(src, wc, 0.14, 0.34)
	for k in CAPE_KEYS:
		if k in mname:
			return _dup_mat(src, skin["cape"], 0.06, 0.72)
	for k in METAL_KEYS:
		if k in mname:
			return _dup_mat(src, skin["trim_metal"], 0.88, 0.24)
	# Match exact secondary keys first so compound names like "swat_black" or "darkbrown" keep two-tone contrast.
	if mname in SECONDARY_KEYS:
		return _dup_mat(src, skin["secondary"], 0.08, 0.65)
	for k in PRIMARY_KEYS:
		if k in mname:
			return _dup_mat(src, skin["primary"], float(skin["metallic"]), float(skin["roughness"]))
	for k in SECONDARY_KEYS:
		if k in mname:
			return _dup_mat(src, skin["secondary"], 0.08, 0.65)
	return null


static func _dup_mat(src: BaseMaterial3D, albedo: Color, metal: float, rough: float, em_col: Color = Color.BLACK, em_energy: float = 0.0, clear_tex: bool = false) -> StandardMaterial3D:
	var cache: Dictionary = GameConfig.runtime_material_cache if GameConfig != null else {}
	var key := ""
	if GameConfig != null:
		var src_id: int = src.get_instance_id() if src != null else 0
		key = "dm|%d|%08x|%d|%d|%08x|%d|%d" % [
			src_id, albedo.to_rgba32(), int(round(metal * 1000.0)), int(round(rough * 1000.0)),
			em_col.to_rgba32(), int(round(em_energy * 100.0)), 1 if clear_tex else 0
		]
		if cache.has(key):
			var hit_m: StandardMaterial3D = cache[key] as StandardMaterial3D
			if hit_m != null:
				return hit_m
	var m: StandardMaterial3D
	if src is StandardMaterial3D:
		m = (src as StandardMaterial3D).duplicate() as StandardMaterial3D
	else:
		m = StandardMaterial3D.new()
	m.albedo_color = albedo
	m.metallic = metal
	m.roughness = rough
	if clear_tex:
		m.albedo_texture = null
	if src != null and not src.resource_name.is_empty():
		m.resource_name = src.resource_name
	if em_energy > 0.0:
		m.emission_enabled = true
		m.emission = em_col
		m.emission_energy_multiplier = em_energy
	if m.ao_enabled:
		m.ao_light_affect = maxf(m.ao_light_affect, 0.58)
	if GameConfig != null and not key.is_empty():
		cache[key] = m
	return m


static func _get_enhanced_ao_mat(mat: StandardMaterial3D) -> StandardMaterial3D:
	if mat == null or not mat.ao_enabled or mat.ao_light_affect >= 0.579:
		return null
	var cache: Dictionary = GameConfig.runtime_material_cache if GameConfig != null else {}
	var key := "ao|%d" % mat.get_instance_id()
	if GameConfig != null and cache.has(key):
		var hit_ao: StandardMaterial3D = cache[key] as StandardMaterial3D
		if hit_ao != null:
			return hit_ao
	var m := mat.duplicate() as StandardMaterial3D
	m.ao_light_affect = maxf(m.ao_light_affect, 0.58)
	if GameConfig != null:
		cache[key] = m
	return m


static func _enhance_baked_ao(node: Node) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var mat := mi.get_active_material(si)
				if mat is StandardMaterial3D:
					var enh := _get_enhanced_ao_mat(mat as StandardMaterial3D)
					if enh != null:
						_set_surface_override_safe(mi, si, enh)
	for ch in node.get_children():
		_enhance_baked_ao(ch)


static func _apply_hero_styling_single_pass(root_node: Node, skin_id: String, hair_color_id: String, skin_tone_id: String) -> void:
	if root_node == null or not is_instance_valid(root_node):
		return
	var do_skin: bool = not ((root_node.has_meta("is_royal_custom") or root_node.has_meta("is_royal_heroine")) and skin_id == "royal_azure")
	var skin: Dictionary = GameConfig.SKINS.get(skin_id, GameConfig.SKINS["royal_azure"]) if do_skin else {}

	var do_hair := false
	var hair_col := Color.WHITE
	if not hair_color_id.is_empty() and hair_color_id != "outfit_default":
		var cdef: Dictionary = GameConfig.get_hero_hair_color_def(hair_color_id)
		if not bool(cdef.get("is_default", false)) and cdef.has("color"):
			do_hair = true
			hair_col = cdef["color"]

	var do_tone := false
	var tone_skin_col := Color.WHITE
	var tone_blush_col := Color(0.98, 0.56, 0.59)
	if not skin_tone_id.is_empty() and skin_tone_id != "outfit_default":
		var tdef: Dictionary = GameConfig.get_hero_skin_tone_def(skin_tone_id)
		if not bool(tdef.get("is_default", false)) and tdef.has("color"):
			do_tone = true
			tone_skin_col = tdef["color"]
			tone_blush_col = tdef.get("blush", Color(0.98, 0.56, 0.59))

	_style_hero_node_rec(root_node, do_skin, skin, do_hair, hair_col, do_tone, tone_skin_col, tone_blush_col, false, false, false)


static func _style_hero_node_rec(node: Node, do_skin: bool, skin: Dictionary, do_hair: bool, hair_col: Color, do_tone: bool, tone_skin_col: Color, tone_blush_col: Color, in_weapon: bool, in_non_hair_att: bool, in_hair_subtree: bool) -> void:
	var nm := node.name
	var next_weapon := in_weapon or ("weapon" in nm.to_lower())
	var next_non_hair_att := in_non_hair_att or (nm in ["WeaponAttachment", "HeadgearAttachment", "BackAccessoryAttachment", "BackAccAttachment", "HeadgearVisual", "BackAccVisual"])
	var is_hair_att := (nm in ["HeroHairVisual", "HeroHairAttachment"])
	var next_hair_sub := in_hair_subtree or is_hair_att or (nm in ["HeroHair", "HeroBraids"])

	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var is_head := "head" in nm.to_lower()
			var allow_skin_on_mi := do_skin and not in_weapon
			var allow_hair_on_mi := do_hair and not next_non_hair_att
			var allow_tone_on_mi := do_tone and not next_non_hair_att and not is_hair_att and not in_hair_subtree
			for si in range(mi.mesh.get_surface_count()):
				var orig_mat: Material = mi.mesh.surface_get_material(si)
				var active_mat: Material = mi.get_active_material(si)
				var chosen: Material = null

				# 1. Base skin dye pass
				if allow_skin_on_mi and active_mat is BaseMaterial3D:
					var rm := _recolor_material(active_mat as BaseMaterial3D, skin, is_head)
					if rm != null:
						chosen = rm

				# 2. Standalone hero hair color override
				if allow_hair_on_mi:
					var h_src: Material = orig_mat if (orig_mat is BaseMaterial3D) else (chosen if chosen != null else active_mat)
					if h_src is BaseMaterial3D:
						var hname := h_src.resource_name.to_lower()
						if hname.is_empty() and active_mat != null:
							hname = active_mat.resource_name.to_lower()
						if not (hname.begins_with("hairacc_") or hname.begins_with("hairribbon_") or "hairband" in hname):
							var h_blk := ("skin" in hname or "eye" in hname or "brow" in hname or "lip" in hname or "mouth" in hname)
							if not h_blk and ((hname == "hero_hair") or (next_hair_sub and ("hair" in hname))):
								chosen = _dup_mat(h_src as BaseMaterial3D, hair_col, 0.05, 0.40, Color.BLACK, 0.0, true)

				# 3. Standalone hero skin tone override
				if allow_tone_on_mi:
					var t_src: Material = orig_mat if (orig_mat is BaseMaterial3D) else (chosen if chosen != null else active_mat)
					if t_src is BaseMaterial3D:
						var tname := t_src.resource_name.to_lower()
						if tname.is_empty() and active_mat != null:
							tname = active_mat.resource_name.to_lower()
						if tname == "hero_skin" or (tname == "skin") or (tname.ends_with("_skin") and not ("chicken" in tname or "mount" in tname)):
							chosen = _dup_mat(t_src as BaseMaterial3D, tone_skin_col, 0.0, 0.54, Color.BLACK, 0.0, true)
						elif tname == "hero_lips" or tname == "hero_lips_smile":
							chosen = _dup_mat(t_src as BaseMaterial3D, tone_blush_col, 0.0, 0.64, Color.BLACK, 0.0, true)

				# 4. Baked AO boost (skipped automatically if _dup_mat already raised ao_light_affect >= 0.58)
				var final_check: Material = chosen if chosen != null else active_mat
				if final_check is StandardMaterial3D:
					var enh := _get_enhanced_ao_mat(final_check as StandardMaterial3D)
					if enh != null:
						chosen = enh

				if chosen != null:
					_set_surface_override_safe(mi, si, chosen)

	for ch in node.get_children():
		_style_hero_node_rec(ch, do_skin, skin, do_hair, hair_col, do_tone, tone_skin_col, tone_blush_col, next_weapon, next_non_hair_att, next_hair_sub)


static func equip_warhorse_armor(horse_root: Node3D, skin_id: String = "royal_azure", mount_skin_id: String = "royal_chestnut", mount_hair_id: String = "mushroom_braid") -> int:
	if horse_root == null:
		return 0
	var sk := _find_skeleton(horse_root)
	if sk == null:
		return 0
	# Clean up any previous mount attachments before re-applying
	for ch in sk.get_children():
		if ch.name.begins_with("MountArmor_"):
			_retain_node_materials(ch)
			sk.remove_child(ch)
			ch.queue_free()

	var mdef: Dictionary = GameConfig.MOUNT_SKINS.get(mount_skin_id, GameConfig.MOUNT_SKINS["royal_chestnut"])
	_tint_horse_coat(horse_root, mount_skin_id, mdef)

	var base_skin: Dictionary = GameConfig.SKINS.get(skin_id, GameConfig.SKINS["royal_azure"])
	var armor_ov: Dictionary = mdef.get("armor_override", {})
	var eff_skin: Dictionary = base_skin if armor_ov.is_empty() else armor_ov

	var horse_to_sk := Transform3D.IDENTITY
	var cur: Node = sk
	while cur != null and cur != horse_root:
		if cur is Node3D:
			horse_to_sk = (cur as Node3D).transform * horse_to_sk
		cur = cur.get_parent()

	var saddle_glb := String(mdef.get("custom_saddle_glb", "res://assets/models/custom/mount_saddle.glb"))
	var head_glb := String(mdef.get("custom_head_glb", "res://assets/models/custom/mount_chamfron.glb"))
	var pieces := [
		["Torso2", saddle_glb, "Torso2"],
	]
	if bool(mdef.get("use_peytral", true)):
		pieces.append(["Torso3", "res://assets/models/custom/mount_peytral.glb", "Torso3"])
	if not head_glb.is_empty():
		pieces.append(["Head", head_glb, "Head"])
	if bool(mdef.get("use_crupper", true)):
		pieces.append(["Torso", "res://assets/models/custom/mount_crupper_banner.glb", "Torso"])
	if bool(mdef.get("use_unicorn", false)):
		pieces.append(["Head", "res://assets/models/custom/mount_unicorn_horn.glb", "HeadUnicorn"])
	if bool(mdef.get("use_wings", false)):
		pieces.append(["Torso2", "res://assets/models/custom/mount_wings_pegasus.glb", "Torso2Wings"])

	var attached := 0
	for entry in pieces:
		var bname: String = entry[0]
		var glb_path: String = entry[1]
		var tag_nm: String = entry[2]
		var bidx := sk.find_bone(bname)
		if bidx < 0 or not ResourceLoader.exists(glb_path):
			continue
		var ps: PackedScene = load(glb_path)
		if ps == null:
			continue
		var ba := BoneAttachment3D.new()
		ba.name = "MountArmor_%s" % tag_nm
		ba.bone_name = bname
		sk.add_child(ba)
		var inst := ps.instantiate() as Node3D
		var rest_in_horse := horse_to_sk * sk.get_bone_global_rest(bidx)
		if tag_nm == "Head" and mount_hair_id == "none" and head_glb == "res://assets/models/custom/mount_chamfron.glb":
			# Seat brow tiara cleanly onto smooth bald cranium when hairstyle is removed!
			inst.transform = rest_in_horse.affine_inverse() * Transform3D(Basis.IDENTITY, Vector3(0.0, -0.075, 0.0))
		else:
			inst.transform = rest_in_horse.affine_inverse()
		_tint_mount_armor(inst, eff_skin, tag_nm == "Torso2Wings")
		_enhance_baked_ao(inst)
		ba.add_child(inst)
		attached += 1

	# Attach modular customizable Pony Hairstyle (or skip completely for "none" = sleek bald pony!)
	var hair_path := GameConfig.get_mount_hair_model_path(mount_hair_id)
	var head_idx := sk.find_bone("Head")
	if not hair_path.is_empty() and head_idx >= 0 and ResourceLoader.exists(hair_path):
		var hps: PackedScene = load(hair_path)
		if hps != null:
			var hba := BoneAttachment3D.new()
			hba.name = "MountArmor_Hair"
			hba.bone_name = "Head"
			sk.add_child(hba)
			var hinst := hps.instantiate() as Node3D
			var hrest := horse_to_sk * sk.get_bone_global_rest(head_idx)
			hinst.transform = hrest.affine_inverse()
			_tint_mount_hair(hinst, mount_skin_id, mdef, eff_skin)
			_enhance_baked_ao(hinst)
			hba.add_child(hinst)
	return attached


static func _tint_mount_hair(node: Node, mount_skin_id: String, mdef: Dictionary, eff_skin: Dictionary) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var mane_c: Color = Color(0.28, 0.17, 0.12) if mount_skin_id == "royal_chestnut" else mdef.get("mane_tint", Color(0.94, 0.89, 0.80))
			var glow_mane: bool = bool(mdef.get("glow_mane", false))
			var accent_c: Color = eff_skin.get("cape", eff_skin.get("primary", Color(0.95, 0.44, 0.62)))
			for si in range(mi.mesh.get_surface_count()):
				var src := mi.mesh.surface_get_material(si)
				if src == null:
					continue
				var mlow := src.resource_name.to_lower()
				if mlow.begins_with("carnivalplume_") or mlow.begins_with("starmane_") or mlow.begins_with("autumnmane_") or mlow.begins_with("festivalmane_") or mlow.begins_with("cloudmane_") or mlow.begins_with("hairacc_sky") or "gold" in mlow or "star" in mlow or "pearl" in mlow:
					_clear_surface_override_safe(mi, si)
				elif "accent" in mlow or "ribbon" in mlow:
					_set_surface_override_safe(mi, si, _dup_mat(src, accent_c.lightened(0.16), 0.08, 0.44))
				elif "hair" in mlow:
					if glow_mane:
						_set_surface_override_safe(mi, si, _dup_mat(src, mane_c, 0.12, 0.56, mane_c, 0.42))
					else:
						_set_surface_override_safe(mi, si, _dup_mat(src, mane_c, 0.05, 0.62))
	for ch in node.get_children():
		_tint_mount_hair(ch, mount_skin_id, mdef, eff_skin)


static func _tint_horse_coat(node: Node, mount_skin_id: String, mdef: Dictionary) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			var coat_c: Color = mdef.get("coat_tint", Color.WHITE)
			var mane_c: Color = mdef.get("mane_tint", Color.WHITE)
			var glow_mane: bool = bool(mdef.get("glow_mane", false))
			for si in range(mi.mesh.get_surface_count()):
				var src := mi.mesh.surface_get_material(si)
				if src == null:
					continue
				if mount_skin_id == "royal_chestnut" or bool(mdef.get("preserve_native_coat", false)):
					_clear_surface_override_safe(mi, si)
					continue
				var mlow := src.resource_name.to_lower()
				if "eye" in mlow or "blush" in mlow or "star" in mlow:
					_clear_surface_override_safe(mi, si)
				elif "muzzle" in mlow:
					var mcol := Color(0.98, 0.81, 0.83)
					if coat_c.get_luminance() < 0.35:
						mcol = coat_c.lerp(Color(0.62, 0.44, 0.48), 0.55)
					_set_surface_override_safe(mi, si, _dup_mat(src, mcol, 0.04, 0.58))
				elif "hair" in mlow:
					if glow_mane:
						_set_surface_override_safe(mi, si, _dup_mat(src, mane_c, 0.12, 0.56, mane_c, 0.42))
					else:
						_set_surface_override_safe(mi, si, _dup_mat(src, mane_c, 0.06, 0.62))
				elif "main_light" in mlow:
					var cloud_c := coat_c.lerp(Color(0.99, 0.98, 0.96), 0.72)
					_set_surface_override_safe(mi, si, _dup_mat(src, cloud_c, 0.04, 0.70))
				elif "main" in mlow:
					var mul_c := coat_c if ("dark" not in mlow) else coat_c.darkened(0.14)
					var rep := _dup_mat(src, mul_c, 0.08 if glow_mane else 0.04, 0.58)
					_set_surface_override_safe(mi, si, rep)
				elif "hooves" in mlow and glow_mane:
					_set_surface_override_safe(mi, si, _dup_mat(src, Color(0.28, 0.24, 0.34), 0.16, 0.44, mane_c, 0.32))
	for ch in node.get_children():
		_tint_horse_coat(ch, mount_skin_id, mdef)


static func _tint_mount_armor(node: Node, skin: Dictionary, is_wings: bool = false) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var src := mi.get_active_material(si)
				if src == null:
					continue
				var mlow := src.resource_name.to_lower()
				if mlow.begins_with("carnival_"):
					continue
				var rep: StandardMaterial3D = null
				if "gem" in mlow:
					var gc: Color = skin["gem_glow"]
					rep = _dup_mat(src, gc.lerp(Color(1.0, 0.98, 1.0), 0.25), 0.10, 0.16, gc, 1.05)
				elif "gold" in mlow or "trim" in mlow:
					rep = _dup_mat(src, skin["trim_metal"], 0.65, 0.28)
				elif "cloth" in mlow:
					if is_wings:
						var wcol: Color = (skin["cape"] as Color).lerp(Color(0.98, 0.99, 1.0), 0.72)
						rep = _dup_mat(src, wcol, 0.08, 0.42, wcol, 0.25)
					else:
						rep = _dup_mat(src, skin["cape"], 0.04, 0.64)
				elif "armor" in mlow or "plate" in mlow:
					var pc: Color = (skin["primary"] as Color).lerp(Color(0.92, 0.90, 0.94), 0.12)
					rep = _dup_mat(src, pc, minf(0.42, float(skin["metallic"])), 0.38)
				if rep != null:
					_set_surface_override_safe(mi, si, rep)
	for ch in node.get_children():
		_tint_mount_armor(ch, skin, is_wings)


static var _hidden_surface_mat: StandardMaterial3D = null


static func _get_hidden_surface_mat() -> StandardMaterial3D:
	if _hidden_surface_mat == null:
		_hidden_surface_mat = StandardMaterial3D.new()
		_hidden_surface_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		_hidden_surface_mat.alpha_scissor_threshold = 0.5
		_hidden_surface_mat.albedo_color = Color(0.0, 0.0, 0.0, 0.0)
		_hidden_surface_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return _hidden_surface_mat


static func apply_chicken_style(chicken_root: Node3D, chicken_skin_id: String = "blue_royal", chicken_hat_id: String = "crown", chicken_outfit_id: String = "none") -> void:
	if chicken_root == null or not is_instance_valid(chicken_root):
		return
	var cskin: Dictionary = GameConfig.CHICKEN_SKINS.get(chicken_skin_id, GameConfig.CHICKEN_SKINS["blue_royal"])
	var odef: Dictionary = GameConfig.get_chicken_outfit_def(chicken_outfit_id)
	var eff_outfit_id := String(odef.get("id", "none"))
	var hides_hat := bool(odef.get("hides_hat", false))
	var hides_comb := bool(odef.get("hides_comb", false)) or ((not hides_hat) and GameConfig.chicken_hat_hides_comb(chicken_hat_id))
	chicken_root.set_meta("chicken_hat_id", chicken_hat_id)
	chicken_root.set_meta("chicken_outfit_id", eff_outfit_id)
	var show_builtin_crown: bool = (not hides_hat) and (chicken_hat_id == "crown" or chicken_hat_id.is_empty())
	_tint_chicken_feathers(chicken_root, chicken_skin_id, cskin, show_builtin_crown, hides_comb)

	var sk := _find_skeleton(chicken_root)
	if sk == null:
		return
	# Clear any existing custom chicken outfit & hat before attaching the newly chosen ones
	var old_outfit := sk.get_node_or_null("ChickenOutfitAttachment")
	if old_outfit != null:
		_retain_node_materials(old_outfit)
		sk.remove_child(old_outfit)
		old_outfit.queue_free()
	var old_hat := sk.get_node_or_null("ChickenHatAttachment")
	if old_hat != null:
		_retain_node_materials(old_hat)
		sk.remove_child(old_hat)
		old_hat.queue_free()

	var chick_to_sk := Transform3D.IDENTITY
	var cur: Node = sk
	while cur != null and cur != chicken_root:
		if cur is Node3D:
			chick_to_sk = (cur as Node3D).transform * chick_to_sk
		cur = cur.get_parent()

	var outfit_path := String(odef.get("model", ""))
	if not outfit_path.is_empty() and ResourceLoader.exists(outfit_path):
		var b_body_idx := sk.find_bone("Body")
		var ops: PackedScene = load(outfit_path)
		if b_body_idx >= 0 and ops != null:
			var oba := BoneAttachment3D.new()
			oba.name = "ChickenOutfitAttachment"
			oba.bone_name = "Body"
			sk.add_child(oba)
			var o_inst := ops.instantiate() as Node3D
			var rest_body := chick_to_sk * sk.get_bone_global_rest(b_body_idx)
			o_inst.transform = rest_body.affine_inverse()
			_enhance_baked_ao(o_inst)
			oba.add_child(o_inst)

	if hides_hat:
		return
	var hat_path := GameConfig.get_chicken_hat_model_path(chicken_hat_id)
	if hat_path.is_empty() or not ResourceLoader.exists(hat_path):
		return
	var bidx := sk.find_bone("Head")
	if bidx < 0:
		return
	var ps: PackedScene = load(hat_path)
	if ps == null:
		return

	var ba := BoneAttachment3D.new()
	ba.name = "ChickenHatAttachment"
	ba.bone_name = "Head"
	sk.add_child(ba)
	var hat_inst := ps.instantiate() as Node3D
	var rest_in_chick := chick_to_sk * sk.get_bone_global_rest(bidx)
	hat_inst.transform = rest_in_chick.affine_inverse()
	_enhance_baked_ao(hat_inst)
	ba.add_child(hat_inst)


static func _tint_chicken_feathers(node: Node, skin_id: String, cskin: Dictionary, show_builtin_crown: bool = true, hide_comb: bool = false) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var orig := mi.mesh.surface_get_material(si)
				if orig == null:
					continue
				var mlow := orig.resource_name.to_lower()
				if "crown" in mlow:
					if show_builtin_crown:
						_clear_surface_override_safe(mi, si)
					else:
						_set_surface_override_safe(mi, si, _get_hidden_surface_mat())
					continue
				if "comb" in mlow:
					if hide_comb:
						_set_surface_override_safe(mi, si, _get_hidden_surface_mat())
					else:
						_clear_surface_override_safe(mi, si)
					continue
				if not ("chicken_blue" in mlow):
					continue
				if skin_id == "blue_royal" or not cskin.has("primary"):
					_clear_surface_override_safe(mi, si)
					continue
				var rep: StandardMaterial3D
				if orig is StandardMaterial3D:
					rep = (orig as StandardMaterial3D).duplicate() as StandardMaterial3D
				else:
					rep = StandardMaterial3D.new()
				rep.albedo_texture = null
				if "light" in mlow:
					rep.albedo_color = cskin["light"]
				elif "mid" in mlow:
					rep.albedo_color = cskin["mid"]
				else:
					rep.albedo_color = cskin["primary"]
				if rep.ao_enabled:
					rep.ao_light_affect = maxf(rep.ao_light_affect, 0.52)
				_set_surface_override_safe(mi, si, rep)
	for ch in node.get_children():
		_tint_chicken_feathers(ch, skin_id, cskin, show_builtin_crown, hide_comb)


const CHICKEN_BRUISE_ZONES := [
	{"id": "forehead_left", "ang_deg": 242.0, "t": 0.78, "rad": 0.32, "allow_bump": true},
	{"id": "forehead_right", "ang_deg": 298.0, "t": 0.78, "rad": 0.32, "allow_bump": true},
	{"id": "cheek_left", "ang_deg": 233.0, "t": 0.55, "rad": 0.35, "allow_bump": false},
	{"id": "cheek_right", "ang_deg": 307.0, "t": 0.55, "rad": 0.35, "allow_bump": false},
	{"id": "belly_left", "ang_deg": 236.0, "t": 0.29, "rad": 0.38, "allow_bump": false},
	{"id": "belly_right", "ang_deg": 304.0, "t": 0.29, "rad": 0.38, "allow_bump": false},
	{"id": "tummy_lower", "ang_deg": 270.0, "t": 0.21, "rad": 0.36, "allow_bump": false},
	{"id": "flank_left", "ang_deg": 205.0, "t": 0.45, "rad": 0.40, "allow_bump": false},
	{"id": "flank_right", "ang_deg": 335.0, "t": 0.45, "rad": 0.40, "allow_bump": false},
	{"id": "back_upper", "ang_deg": 90.0, "t": 0.62, "rad": 0.42, "allow_bump": false},
]

const CHICKEN_INJURY_PROPS := {
	"cross_bandaid": "res://assets/models/custom/chicken_prop_cross_bandaid.glb",
	"single_bandaid": "res://assets/models/custom/chicken_prop_single_bandaid.glb",
	"cartoon_bump": "res://assets/models/custom/chicken_prop_cartoon_bump.glb",
	"gauze_patch": "res://assets/models/custom/chicken_prop_gauze_patch.glb",
}


static func _eval_chicken_egg_point_normal(ang_deg: float, t_val: float) -> Dictionary:
	# Matches create_egg_body_mesh() in build_custom_assets.py converted to Godot (+Y up, +Z front = -Y Blender)
	var eval_pt := func(ang_r: float, tv: float) -> Vector3:
		var sp := clampf(2.0 * tv - 1.0, -1.0, 1.0)
		var cp := sqrt(maxf(0.0001, 1.0 - sp * sp))
		var egg_taper := 1.06 - 0.20 * tv - 0.12 * (tv * tv)
		var rx := 0.415 * cp * egg_taper
		var ry := 0.395 * cp * egg_taper
		var bz := 0.14 + tv * 0.99
		var y_shift := -0.025 * sin(tv * PI)
		var bx := cos(ang_r) * rx
		var sin_a := sin(ang_r)
		var by := sin_a * ry + y_shift
		if sin_a < 0.0:
			by += sin_a * 0.035 * sin(tv * PI)
		return Vector3(bx, bz, -by)

	var a0 := deg_to_rad(ang_deg)
	var p := eval_pt.call(a0, t_val) as Vector3
	var dp_da := ((eval_pt.call(a0 + 0.02, t_val) as Vector3) - (eval_pt.call(a0 - 0.02, t_val) as Vector3))
	var dp_dt := ((eval_pt.call(a0, clampf(t_val + 0.015, 0.01, 0.99)) as Vector3) - (eval_pt.call(a0, clampf(t_val - 0.015, 0.01, 0.99)) as Vector3))
	var nrm := dp_dt.cross(dp_da)
	var outward_test := Vector3(p.x, p.y - 0.62, p.z)
	if nrm.dot(outward_test) < 0.0:
		nrm = -nrm
	nrm = nrm.normalized()

	var sp_u := clampf(2.0 * t_val - 1.0, -1.0, 1.0)
	var cp_u := sqrt(maxf(0.0, 1.0 - sp_u * sp_u))
	var rest_dir := Vector3(cos(a0) * cp_u, sp_u, -sin(a0) * cp_u).normalized()
	return {"pos": p, "normal": nrm, "rest_dir": rest_dir}


static func _surface_basis_from_normal(out_nrm: Vector3, roll_deg: float) -> Basis:
	var n := out_nrm.normalized()
	var up_ref := Vector3.UP if absf(n.dot(Vector3.UP)) < 0.92 else Vector3.RIGHT
	var x_axis := up_ref.cross(n).normalized()
	var z_axis := x_axis.cross(n).normalized()
	var base_b := Basis(x_axis, n, z_axis).orthonormalized()
	return base_b * Basis(Vector3.UP, deg_to_rad(roll_deg))


static func _apply_chicken_bruise_shader(node: Node, chicken_skin_id: String, bruise_spots: Array[Vector4], bruise_seed: int) -> void:
	var sh_path := "res://shaders/chicken_bruise.gdshader"
	if not ResourceLoader.exists(sh_path):
		return
	var cskin: Dictionary = GameConfig.CHICKEN_SKINS.get(chicken_skin_id, GameConfig.CHICKEN_SKINS["blue_royal"])
	var use_tex := (chicken_skin_id == "blue_royal" or not cskin.has("primary"))
	_apply_chicken_bruise_shader_rec(node, load(sh_path) as Shader, use_tex, cskin, bruise_spots, bruise_seed)


static func _apply_chicken_bruise_shader_rec(node: Node, sh: Shader, use_tex: bool, cskin: Dictionary, spots: Array[Vector4], seed_val: int) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var orig := mi.mesh.surface_get_material(si)
				if orig == null or not ("chicken_bluegrad" in orig.resource_name.to_lower()):
					continue
				var smat := ShaderMaterial.new()
				smat.shader = sh
				smat.set_shader_parameter("use_base_tex", use_tex)
				if orig is BaseMaterial3D:
					var bm := orig as BaseMaterial3D
					if bm.albedo_texture != null:
						smat.set_shader_parameter("base_tex", bm.albedo_texture)
					smat.set_shader_parameter("use_ao_tex", bm.ao_texture != null)
					if bm.ao_texture != null:
						smat.set_shader_parameter("ao_tex", bm.ao_texture)
				else:
					smat.set_shader_parameter("use_ao_tex", false)
				smat.set_shader_parameter("skin_primary", cskin.get("primary", Color(0.10, 0.52, 0.91)))
				smat.set_shader_parameter("skin_light", cskin.get("light", Color(0.26, 0.76, 0.98)))
				smat.set_shader_parameter("skin_mid", cskin.get("mid", Color(0.04, 0.17, 0.56)))
				var padded: Array[Vector4] = []
				for i in range(6):
					padded.append(spots[i] if i < spots.size() else Vector4(0.0, 1.0, 0.0, 0.1))
				smat.set_shader_parameter("bruise_count", mini(6, spots.size()))
				smat.set_shader_parameter("bruise_seed", float(seed_val % 997))
				smat.set_shader_parameter("bruise_spots", padded)
				_set_surface_override_safe(mi, si, smat)
	for ch in node.get_children():
		_apply_chicken_bruise_shader_rec(ch, sh, use_tex, cskin, spots, seed_val)


static func apply_chicken_bruises(chicken_root: Node3D, chicken_skin_id: String, bruise_level: int, bruise_seed: int, prev_zone_ids: Array[int] = [], extra_hit_spots: int = 0) -> Array[int]:
	var chosen_zones: Array[int] = []
	if chicken_root == null or not is_instance_valid(chicken_root):
		return chosen_zones

	var sk := _find_skeleton(chicken_root)
	if sk != null:
		for old_name in ["ChickenBruiseProps", "ChickenDizzyAttachment"]:
			var old_n := sk.get_node_or_null(old_name)
			if old_n != null:
				_retain_node_materials(old_n)
				sk.remove_child(old_n)
				old_n.queue_free()

	if bruise_level <= 0:
		var cskin: Dictionary = GameConfig.CHICKEN_SKINS.get(chicken_skin_id, GameConfig.CHICKEN_SKINS["blue_royal"])
		var h_id := String(chicken_root.get_meta("chicken_hat_id", "crown"))
		_tint_chicken_feathers(chicken_root, chicken_skin_id, cskin, (h_id == "crown" or h_id.is_empty()))
		return chosen_zones

	var rng := RandomNumberGenerator.new()
	rng.seed = int(abs(bruise_seed)) + 1337
	var fresh_pool: Array[int] = []
	var repeat_pool: Array[int] = []
	for zi in range(CHICKEN_BRUISE_ZONES.size()):
		if zi in prev_zone_ids:
			repeat_pool.append(zi)
		else:
			fresh_pool.append(zi)
	for pool in [fresh_pool, repeat_pool]:
		for i in range(pool.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var tmp: int = pool[i]
			pool[i] = pool[j]
			pool[j] = tmp

	var ordered_zones: Array[int] = []
	ordered_zones.append_array(fresh_pool)
	ordered_zones.append_array(repeat_pool)

	var shader_cnt := clampi((2 if bruise_level == 1 else (4 if bruise_level == 2 else 6)) + extra_hit_spots, 1, 6)
	var prop_cnt := clampi((2 if bruise_level == 1 else (3 if bruise_level == 2 else 4)) + (1 if extra_hit_spots > 0 else 0), 1, 4)

	var spots: Array[Vector4] = []
	for i in range(mini(shader_cnt, ordered_zones.size())):
		var zid: int = ordered_zones[i]
		chosen_zones.append(zid)
		var zdef: Dictionary = CHICKEN_BRUISE_ZONES[zid]
		var jitter_ang := float(zdef["ang_deg"]) + rng.randf_range(-10.0, 10.0)
		var jitter_t := clampf(float(zdef["t"]) + rng.randf_range(-0.045, 0.045), 0.22, 0.83)
		var ev := _eval_chicken_egg_point_normal(jitter_ang, jitter_t)
		var rd: Vector3 = ev["rest_dir"]
		var rad := float(zdef["rad"]) * rng.randf_range(0.88, 1.15)
		spots.append(Vector4(rd.x, rd.y, rd.z, rad))

	_apply_chicken_bruise_shader(chicken_root, chicken_skin_id, spots, bruise_seed)

	if sk != null:
		var chick_to_sk := Transform3D.IDENTITY
		var cur: Node = sk
		while cur != null and cur != chicken_root:
			if cur is Node3D:
				chick_to_sk = (cur as Node3D).transform * chick_to_sk
			cur = cur.get_parent()

		var body_bidx := sk.find_bone("Body")
		if body_bidx >= 0:
			var ba := BoneAttachment3D.new()
			ba.name = "ChickenBruiseProps"
			ba.bone_name = "Body"
			sk.add_child(ba)
			var props_holder := Node3D.new()
			props_holder.name = "EggRestHolder"
			var rest_body := chick_to_sk * sk.get_bone_global_rest(body_bidx)
			props_holder.transform = rest_body.affine_inverse()
			ba.add_child(props_holder)

			var has_bump := false
			var plaster_cycle := ["cross_bandaid", "single_bandaid", "gauze_patch"]
			for pi in range(mini(prop_cnt, chosen_zones.size())):
				var p_zid: int = chosen_zones[pi]
				var zinfo: Dictionary = CHICKEN_BRUISE_ZONES[p_zid]
				var p_kind := String(plaster_cycle[(pi + abs(bruise_seed)) % plaster_cycle.size()])
				if bruise_level >= 2 and not has_bump and bool(zinfo.get("allow_bump", false)):
					p_kind = "cartoon_bump"
					has_bump = true
				var m_path := String(CHICKEN_INJURY_PROPS.get(p_kind, ""))
				if m_path.is_empty() or not ResourceLoader.exists(m_path):
					continue
				var ps: PackedScene = load(m_path)
				if ps == null:
					continue
				var p_ang := float(zinfo["ang_deg"]) + rng.randf_range(-7.0, 7.0)
				var p_t := clampf(float(zinfo["t"]) + rng.randf_range(-0.03, 0.03), 0.24, 0.80)
				var pev := _eval_chicken_egg_point_normal(p_ang, p_t)
				var pos: Vector3 = pev["pos"]
				var nrm: Vector3 = pev["normal"]
				var p_inst := ps.instantiate() as Node3D
				var roll := rng.randf_range(-34.0, 34.0)
				var sink := -0.008 if p_kind == "cartoon_bump" else -0.002
				var pscale := Vector3.ONE * rng.randf_range(0.92, 1.08)
				p_inst.transform = Transform3D(_surface_basis_from_normal(nrm, roll).scaled(pscale), pos + nrm * sink)
				_enhance_baked_ao(p_inst)
				props_holder.add_child(p_inst)

		# Orbiting Golden Dizzy Stars on 2nd+ knockdown!
		var dizzy_path := "res://assets/models/custom/chicken_prop_dizzy_stars.glb"
		if bruise_level >= 2 and ResourceLoader.exists(dizzy_path):
			var head_bidx := sk.find_bone("Head")
			if head_bidx >= 0:
				var hba := BoneAttachment3D.new()
				hba.name = "ChickenDizzyAttachment"
				hba.bone_name = "Head"
				sk.add_child(hba)
				var dps: PackedScene = load(dizzy_path)
				if dps != null:
					var d_inst := dps.instantiate() as Node3D
					d_inst.name = "DizzyOrbitHolder"
					var h_id := String(chicken_root.get_meta("chicken_hat_id", "crown"))
					var dizzy_y := 1.38
					if h_id in ["wizard", "frost_wizard", "chef"]:
						dizzy_y = 1.66
					elif h_id in ["bunny_ears", "kitsune_ears", "dragon_helm", "dragon_hood", "viking", "samurai", "samurai_kabuto", "pirate", "admiral", "admiral_hat", "frog_hood"]:
						dizzy_y = 1.56
					var rest_head := chick_to_sk * sk.get_bone_global_rest(head_bidx)
					var d_sc := 0.86 if bruise_level == 2 else 0.98
					var d_basis := Basis.from_euler(Vector3(deg_to_rad(8.0), 0.0, deg_to_rad(-6.0))).scaled(Vector3.ONE * d_sc)
					var desired := Transform3D(d_basis, Vector3(0.0, dizzy_y, -0.02))
					d_inst.transform = rest_head.affine_inverse() * desired
					d_inst.set_meta("base_y", d_inst.position.y)
					hba.add_child(d_inst)

	return chosen_zones


static func _find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n as Skeleton3D
	for ch in n.get_children():
		var found := _find_skeleton(ch)
		if found != null:
			return found
	return null


static func _find_anim_player(n: Node) -> AnimationPlayer:
	if n is AnimationPlayer:
		return n as AnimationPlayer
	for ch in n.get_children():
		var found := _find_anim_player(ch)
		if found != null:
			return found
	return null


static func _configure_loop_anims(ap: AnimationPlayer, loop_names: Array) -> void:
	if ap == null:
		return
	for an in loop_names:
		if ap.has_animation(an):
			var anim := ap.get_animation(an)
			if anim != null:
				anim.loop_mode = Animation.LOOP_LINEAR
