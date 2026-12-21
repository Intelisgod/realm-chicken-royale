extends Node3D

var OUT_DIR: String = OS.get_temp_dir().path_join("rcr_captures/gallery")

const SHOTS := [
	{"file": "01_royal_heroine_azure_axe.png", "gender": "female", "class": "warrior", "outfit": "class_default", "skin": "royal_azure", "rarity": 3, "back_acc": "none"},
	{"file": "02_royal_heroine_sakura_staff.png", "gender": "female", "class": "mage", "outfit": "royal_heroine", "skin": "sakura_empress", "rarity": 2, "back_acc": "seraph_wings"},
	{"file": "03_royal_heroine_crimson_sniper.png", "gender": "female", "class": "assassin", "outfit": "royal_heroine", "skin": "crimson_valkyrie", "rarity": 1, "back_acc": "dragon_wings"},
	{"file": "04_royal_heroine_emerald_bow.png", "gender": "female", "class": "hunter", "outfit": "royal_heroine", "skin": "emerald_elf", "rarity": 3, "back_acc": "none"},
	{"file": "05_royal_hero_azure_axe.png", "gender": "male", "class": "warrior", "outfit": "class_default", "skin": "celestial_gold", "rarity": 3, "back_acc": "seraph_wings"},
	{"file": "06_royal_hero_crimson_sniper.png", "gender": "male", "class": "assassin", "outfit": "royal_hero", "skin": "frost_queen", "rarity": 2, "back_acc": "arcane_halo"}
]


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(OUT_DIR)
	call_deferred("_render_all")


func _render_all() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(640, 640)
	vp.own_world_3d = true
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	vp.msaa_3d = Viewport.MSAA_4X
	add_child(vp)

	var env := Environment.new()
	var sky := Sky.new()
	var smat := ProceduralSkyMaterial.new()
	smat.sky_top_color = Color(0.14, 0.22, 0.38)
	smat.sky_horizon_color = Color(0.45, 0.56, 0.72)
	smat.ground_bottom_color = Color(0.10, 0.14, 0.20)
	sky.sky_material = smat
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.75
	env.glow_enabled = true
	env.glow_intensity = 0.5
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)

	var sun := DirectionalLight3D.new()
	sun.light_energy = 1.45
	sun.light_color = Color(1.0, 0.96, 0.90)
	sun.rotation_degrees = Vector3(-32, 28, 0)
	sun.shadow_enabled = true
	vp.add_child(sun)

	var rim := DirectionalLight3D.new()
	rim.light_energy = 0.9
	rim.light_color = Color(0.65, 0.82, 1.0)
	rim.rotation_degrees = Vector3(-25, -145, 0)
	vp.add_child(rim)

	var cyl := CylinderMesh.new()
	cyl.top_radius = 1.15
	cyl.bottom_radius = 1.25
	cyl.height = 0.16
	var fmat := StandardMaterial3D.new()
	fmat.albedo_color = Color(0.18, 0.24, 0.22)
	fmat.roughness = 0.7
	cyl.material = fmat
	var ped := MeshInstance3D.new()
	ped.mesh = cyl
	ped.position = Vector3(0, -0.08, 0)
	vp.add_child(ped)

	var cam := Camera3D.new()
	cam.fov = 38.0
	cam.position = Vector3(-0.95, 1.48, 3.15)
	cam.look_at_from_position(cam.position, Vector3(0.0, 0.96, 0.0), Vector3.UP)
	vp.add_child(cam)

	var tree := get_tree()
	for shot in SHOTS:
		var built := SkinApplier.build_dressed_hero(shot["gender"], shot["class"], shot["outfit"], shot["skin"], true, String(shot.get("back_acc", "none")))
		var hero: Node3D = built["node"]
		if hero != null:
			SkinApplier.apply_weapon_rarity_glow(hero, int(shot.get("rarity", 0)))
			hero.rotation_degrees = Vector3(0, -18, 0)
			vp.add_child(hero)
			var ap: AnimationPlayer = built["anim"]
			if ap != null:
				var wsuf := "Staff" if shot["class"] == "mage" else ("Rifle" if shot["class"] == "assassin" else ("Bow" if shot["class"] == "hunter" else "Axe"))
				for clip in ["Idle_" + wsuf, "Idle", "HumanArmature|Idle"]:
					if ap.has_animation(clip):
						ap.play(clip)
						ap.advance(0.18)
						break

		await tree.process_frame
		await tree.process_frame
		await tree.process_frame

		var img := vp.get_texture().get_image()
		var out_path := OUT_DIR.path_join(shot["file"])
		img.save_png(out_path)
		print("SAVED GALLERY SHOT: ", out_path)

		if hero != null:
			hero.queue_free()
		await tree.process_frame

	await _render_showcase_shots(vp, ped, cam, tree)

	print("ALL GALLERY SHOTS SAVED!")
	tree.quit(0)


func _render_showcase_shots(vp: SubViewport, ped: MeshInstance3D, cam: Camera3D, tree: SceneTree) -> void:
	vp.size = Vector2i(1024, 680)
	var stage := Node3D.new()
	stage.name = "ShowcaseStage"
	vp.add_child(stage)

	# 07: 4 Studio Class Weapons Quartet (natural PBR metal/wood/crystals)
	ped.visible = false
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.38, 4.85), Vector3(0.0, 0.86, 0.0), Vector3.UP)
	var w_specs := [
		{"path": "res://assets/models/custom/weapon_axe.glb", "pos": Vector3(-1.75, 0.46, 0.0), "rot": Vector3(6.0, 24.0, -14.0), "sc": 1.12},
		{"path": "res://assets/models/custom/weapon_staff.glb", "pos": Vector3(-0.58, 0.42, 0.0), "rot": Vector3(0.0, 20.0, 0.0), "sc": 1.00},
		{"path": "res://assets/models/custom/weapon_sniper.glb", "pos": Vector3(0.58, 0.88, 0.0), "rot": Vector3(54.0, 62.0, 0.0), "sc": 1.28},
		{"path": "res://assets/models/custom/weapon_bow.glb", "pos": Vector3(1.75, 0.90, 0.0), "rot": Vector3(0.0, 96.0, 0.0), "sc": 1.12},
	]
	for ws in w_specs:
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.36
		cyl.bottom_radius = 0.40
		cyl.height = 0.12
		var pmat := StandardMaterial3D.new()
		pmat.albedo_color = Color(0.18, 0.22, 0.30)
		pmat.roughness = 0.45
		pmat.metallic = 0.35
		cyl.material = pmat
		var base_ped := MeshInstance3D.new()
		base_ped.mesh = cyl
		base_ped.position = Vector3(ws["pos"].x, 0.06, 0.0)
		stage.add_child(base_ped)

		var w_inst := (load(ws["path"]) as PackedScene).instantiate() as Node3D
		w_inst.position = ws["pos"]
		w_inst.rotation_degrees = ws["rot"]
		w_inst.scale = Vector3.ONE * float(ws["sc"])
		stage.add_child(w_inst)

	for _f1 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("07_weapons_quartet.png"))
	print("SAVED GALLERY SHOT: 07_weapons_quartet.png")
	_clear_children(stage)
	await tree.process_frame

	# 08: Royal Chicken Sextet Showcase (Wizard + Crown + Knight + Shinobi + Pirate + Royal Chef!)
	ped.visible = true
	ped.scale = Vector3(4.15, 1.0, 1.50)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.28, 7.55), Vector3(0.0, 0.74, 0.0), Vector3.UP)
	var chicken_ps := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	for cspec in [
		{"x": -2.55, "rot": 26.0, "skin": "sakura_chick", "hat": "wizard", "adv": 0.10},
		{"x": -1.53, "rot": 15.0, "skin": "blue_royal", "hat": "crown", "adv": 0.18},
		{"x": -0.51, "rot": 5.0, "skin": "golden_chick", "hat": "knight", "adv": 0.26},
		{"x": 0.51, "rot": -5.0, "skin": "arcane_chick", "hat": "ninja", "adv": 0.34},
		{"x": 1.53, "rot": -15.0, "skin": "blue_royal", "hat": "pirate", "adv": 0.42},
		{"x": 2.55, "rot": -26.0, "skin": "golden_chick", "hat": "chef", "adv": 0.50},
	]:
		var ch_i := chicken_ps.instantiate() as Node3D
		ch_i.position = Vector3(float(cspec["x"]), 0.0, 0.0)
		ch_i.rotation_degrees = Vector3(0.0, float(cspec["rot"]), 0.0)
		SkinApplier.apply_chicken_style(ch_i, String(cspec["skin"]), String(cspec["hat"]))
		stage.add_child(ch_i)
		_play_clip(ch_i, ["Idle", "ChickenArmature|Idle"], float(cspec["adv"]))
	for _f2 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("08_royal_chicken_studio.png"))
	print("SAVED GALLERY SHOT: 08_royal_chicken_studio.png")
	_clear_children(stage)
	await tree.process_frame

	# 09: Heroine + Hero + Blue Chicken Squad Lineup (un-tinted natural weapon materials)
	ped.scale = Vector3(2.2, 1.0, 1.6)
	cam.fov = 36.0
	cam.look_at_from_position(Vector3(0.0, 1.48, 4.45), Vector3(0.0, 0.96, 0.0), Vector3.UP)
	var b_f := SkinApplier.build_dressed_hero("female", "warrior", "royal_heroine", "celestial_gold", true, "seraph_wings", "elven_crown")
	var b_m := SkinApplier.build_dressed_hero("male", "assassin", "royal_hero", "frost_queen", true, "arcane_halo", "dragon_crown")
	var hf := b_f["node"] as Node3D
	var hm := b_m["node"] as Node3D
	hf.position = Vector3(-0.85, 0.0, 0.10)
	hf.rotation_degrees = Vector3(0, 12, 0)
	hm.position = Vector3(0.85, 0.0, 0.0)
	hm.rotation_degrees = Vector3(0, -14, 0)
	stage.add_child(hf)
	stage.add_child(hm)
	_play_clip(hf, ["Idle", "HumanArmature|Idle"], 0.18)
	_play_clip(hm, ["Idle", "HumanArmature|Idle"], 0.35)
	var ch_sq := chicken_ps.instantiate() as Node3D
	ch_sq.position = Vector3(0.0, 0.0, 0.48)
	stage.add_child(ch_sq)
	_play_clip(ch_sq, ["Idle", "ChickenArmature|Idle"], 0.10)
	for _f3 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("09_heroes_duo_natural.png"))
	print("SAVED GALLERY SHOT: 09_heroes_duo_natural.png")
	_clear_children(stage)
	await tree.process_frame

	# 10: Interactive World Props Showcase (Forge Altar + Gold Chest + Horse + Loot Orb + Trophy)
	ped.scale = Vector3(4.8, 1.0, 3.2)
	cam.fov = 38.0
	cam.look_at_from_position(Vector3(0.0, 2.85, 11.40), Vector3(0.0, 1.35, 0.0), Vector3.UP)
	var forge_inst := (load("res://assets/models/custom/forge_anvil_altar.glb") as PackedScene).instantiate() as Node3D
	forge_inst.position = Vector3(-2.20, 0.0, 0.0)
	forge_inst.rotation_degrees = Vector3(0, 26, 0)
	stage.add_child(forge_inst)
	var chest_inst := (load("res://assets/models/props/chest_gold.glb") as PackedScene).instantiate() as Node3D
	chest_inst.position = Vector3(0.0, 0.0, -0.20)
	chest_inst.scale = Vector3.ONE * 1.25
	stage.add_child(chest_inst)
	var orb_inst := (load("res://assets/models/custom/loot_orb.glb") as PackedScene).instantiate() as Node3D
	orb_inst.position = Vector3(-0.75, 0.35, 0.85)
	orb_inst.scale = Vector3.ONE * 1.25
	stage.add_child(orb_inst)
	var trop_inst := (load("res://assets/models/custom/chicken_trophy.glb") as PackedScene).instantiate() as Node3D
	trop_inst.position = Vector3(0.75, 0.0, 0.85)
	trop_inst.scale = Vector3.ONE * 1.35
	stage.add_child(trop_inst)
	var horse_inst := (load("res://assets/models/mounts/Horse_White.glb") as PackedScene).instantiate() as Node3D
	horse_inst.position = Vector3(2.20, 0.0, 0.12)
	horse_inst.rotation_degrees = Vector3(0, -40, 0)
	SkinApplier.equip_warhorse_armor(horse_inst, "royal_azure")
	stage.add_child(horse_inst)
	_play_clip(horse_inst, ["Idle", "Horse_Idle"], 0.2)
	for _f4 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("10_props_forge_horse.png"))
	print("SAVED GALLERY SHOT: 10_props_forge_horse.png")

	# 23: Studio Quartet of All 4 Fantasy Armored Mount Skins (Warhorse, Unicorn, Nightmare, Solar Sovereign)
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 680)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 2.05, 8.2), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var m_specs := [
		{"id": "royal_chestnut", "skin": "royal_azure", "x": -2.75},
		{"id": "silver_unicorn", "skin": "royal_azure", "x": -0.92},
		{"id": "shadow_nightmare", "skin": "crimson_valkyrie", "x": 0.92},
		{"id": "golden_pegasus", "skin": "celestial_gold", "x": 2.75},
	]
	for ms in m_specs:
		var mdef: Dictionary = GameConfig.MOUNT_SKINS[ms["id"]]
		var h_ps: PackedScene = load(String(mdef["horse_model"])) as PackedScene
		if h_ps != null:
			var h_inst := h_ps.instantiate() as Node3D
			h_inst.position = Vector3(float(ms["x"]), 0.0, 0.0)
			h_inst.rotation_degrees = Vector3(0.0, 34.0, 0.0)
			h_inst.scale = Vector3.ONE * 0.44
			SkinApplier.equip_warhorse_armor(h_inst, String(ms["skin"]), String(ms["id"]))
			stage.add_child(h_inst)
			_play_clip(h_inst, ["AnimalArmature|Idle"], 0.1)
	for _f23 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("23_warhorse_mounts_studio.png"))
	print("SAVED GALLERY SHOT: 23_warhorse_mounts_studio.png")

	# 24: Studio Showcase of All 4 Tier-4 Mythic Legendary Class Weapons + King Bounty Crown + Glowing Signpost
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 680)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.48, 7.5), Vector3(0.0, 1.02, 0.0), Vector3.UP)
	var myth_specs := [
		{"path": "res://assets/models/custom/weapon_mythic_axe.glb", "pos": Vector3(-2.85, 0.48, 0.0), "rot": Vector3(0.0, 18.0, 0.0), "sc": 1.12},
		{"path": "res://assets/models/custom/weapon_mythic_staff.glb", "pos": Vector3(-1.80, 0.42, 0.0), "rot": Vector3(0.0, 16.0, 0.0), "sc": 1.06},
		{"path": "res://assets/models/custom/weapon_mythic_sniper.glb", "pos": Vector3(-0.62, 1.02, 0.0), "rot": Vector3(26.0, 76.0, 0.0), "sc": 1.08},
		{"path": "res://assets/models/custom/weapon_mythic_bow.glb", "pos": Vector3(0.62, 1.04, 0.0), "rot": Vector3(0.0, 86.0, 0.0), "sc": 1.02},
		{"path": "res://assets/models/custom/king_bounty_crown.glb", "pos": Vector3(1.68, 0.88, 0.10), "rot": Vector3(16.0, 22.0, 0.0), "sc": 1.38},
		{"path": "res://assets/models/custom/poi_signpost_lantern.glb", "pos": Vector3(2.80, 0.0, -0.15), "rot": Vector3(0.0, -24.0, 0.0), "sc": 0.66},
	]
	for ms24 in myth_specs:
		var mps24: PackedScene = load(String(ms24["path"])) as PackedScene
		if mps24 != null:
			var mi24 := mps24.instantiate() as Node3D
			mi24.position = ms24["pos"]
			mi24.rotation_degrees = ms24["rot"]
			mi24.scale = Vector3.ONE * float(ms24["sc"])
			stage.add_child(mi24)
	for _f24 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("24_mythic_weapons_crown_studio.png"))
	print("SAVED GALLERY SHOT: 24_mythic_weapons_crown_studio.png")

	# 28: Studio Showcase of Round 21 New Fashion Headgears (Starlight Witch Hat & Celestial Valkyrie Helm) + 2 New Skins + Mana Barrel
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.48, 5.2), Vector3(0.0, 1.08, 0.0), Vector3.UP)
	var b_witch := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "midnight_witch", true, "arcane_halo", "witch_hat")
	if b_witch["node"] != null:
		var hw := b_witch["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hw, "mage", 3)
		hw.position = Vector3(-1.55, 0.0, 0.15)
		hw.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		stage.add_child(hw)
		_play_clip(hw, ["Idle", "HumanArmature|Idle"], 0.15)
	var b_pal := SkinApplier.build_dressed_hero("male", "warrior", "royal_hero", "solar_paladin", true, "seraph_wings", "celestial_helm")
	if b_pal["node"] != null:
		var hp := b_pal["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hp, "warrior", 3)
		hp.position = Vector3(0.28, 0.0, 0.05)
		hp.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		stage.add_child(hp)
		_play_clip(hp, ["Idle", "HumanArmature|Idle"], 0.25)
	var mb_ps := load("res://assets/models/custom/mana_crystal_barrel.glb") as PackedScene
	if mb_ps != null:
		var mb_st := mb_ps.instantiate() as Node3D
		mb_st.position = Vector3(1.68, 0.0, 0.35)
		mb_st.rotation_degrees = Vector3(0.0, 28.0, 0.0)
		stage.add_child(mb_st)
	for _f28 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("28_headgear_quartet_studio.png"))
	print("SAVED GALLERY SHOT: 28_headgear_quartet_studio.png")

	# 30: Studio Showcase of Round 22 Cute Chicken Hats #7 & #8 (Flower Crown & Cherub Angel Halo) + Emerald Chick + Aegis Back-Shield + Golden Relic Vault
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.38, 5.4), Vector3(0.0, 0.92, 0.0), Vector3.UP)
	var ch_ps30 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps30 != null:
		var c_fl := ch_ps30.instantiate() as Node3D
		c_fl.position = Vector3(-1.85, 0.0, 0.45)
		c_fl.rotation_degrees = Vector3(0.0, 22.0, 0.0)
		c_fl.scale = Vector3.ONE * 0.98
		SkinApplier.apply_chicken_style(c_fl, "emerald_chick", "flower_crown")
		stage.add_child(c_fl)
		_play_clip(c_fl, ["Idle"], 0.1)

		var c_an := ch_ps30.instantiate() as Node3D
		c_an.position = Vector3(-0.78, 0.0, 0.50)
		c_an.rotation_degrees = Vector3(0.0, 12.0, 0.0)
		c_an.scale = Vector3.ONE * 0.98
		SkinApplier.apply_chicken_style(c_an, "blue_royal", "angel_halo")
		stage.add_child(c_an)
		_play_clip(c_an, ["Idle"], 0.25)

	# Heroine turned slightly back-three-quarter to proudly showcase the Aegis Royal Paladin Back-Shield!
	var b_aegis := SkinApplier.build_dressed_hero("female", "warrior", "royal_heroine", "royal_azure", true, "royal_aegis_shield", "celestial_helm")
	if b_aegis["node"] != null:
		var ha := b_aegis["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(ha, "warrior", 3)
		ha.position = Vector3(0.55, 0.0, 0.05)
		ha.rotation_degrees = Vector3(0.0, 148.0, 0.0)
		stage.add_child(ha)
		_play_clip(ha, ["Idle", "HumanArmature|Idle"], 0.1)

	var rel_ps := load("res://assets/models/custom/golden_relic_chest.glb") as PackedScene
	if rel_ps != null:
		var rel_st := rel_ps.instantiate() as Node3D
		rel_st.position = Vector3(1.88, 0.0, 0.28)
		rel_st.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		stage.add_child(rel_st)
	for _f30 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("30_chicken_octet_shield_studio.png"))
	print("SAVED GALLERY SHOT: 30_chicken_octet_shield_studio.png")

	# 32: Studio Showcase of Round 23 Prism Crystal Butterfly Wings + Emerald Ranger Hood + Mini Viking Chicken Helm + Arcane Waystone Portal
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.55, 6.2), Vector3(0.0, 1.15, 0.0), Vector3.UP)
	# Heroine turned slightly back-left to showcase Prism Butterfly Wings!
	var b_bf := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "sakura_empress", true, "butterfly_wings", "elven_crown")
	if b_bf["node"] != null:
		var hbf := b_bf["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hbf, "mage", 3)
		hbf.position = Vector3(-1.95, 0.0, 0.25)
		hbf.rotation_degrees = Vector3(0.0, 142.0, 0.0)
		stage.add_child(hbf)
		_play_clip(hbf, ["Idle", "HumanArmature|Idle"], 0.1)
	# Male Hunter facing camera wearing Emerald Ranger Hood + Celestial Phoenix Bow!
	var b_rg := SkinApplier.build_dressed_hero("male", "hunter", "royal_hero", "emerald_elf", true, "none", "ranger_hood")
	if b_rg["node"] != null:
		var hrg := b_rg["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hrg, "hunter", 3)
		hrg.position = Vector3(-0.45, 0.0, 0.35)
		hrg.rotation_degrees = Vector3(0.0, -14.0, 0.0)
		stage.add_child(hrg)
		_play_clip(hrg, ["Idle", "HumanArmature|Idle"], 0.2)
	# Cute Blue Chicken wearing Viking Horned Helm!
	var ch_ps32 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps32 != null:
		var c_vk := ch_ps32.instantiate() as Node3D
		c_vk.position = Vector3(0.75, 0.0, 0.65)
		c_vk.rotation_degrees = Vector3(0.0, -18.0, 0.0)
		c_vk.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_vk, "blue_royal", "viking")
		stage.add_child(c_vk)
		_play_clip(c_vk, ["Idle"], 0.15)
	# Runic Arcane Teleport Waystone scaled cleanly on right!
	var tp_ps := load("res://assets/models/custom/arcane_waystone_portal.glb") as PackedScene
	if tp_ps != null:
		var tp_st := tp_ps.instantiate() as Node3D
		tp_st.position = Vector3(2.25, 0.0, -0.35)
		tp_st.scale = Vector3.ONE * 0.56
		stage.add_child(tp_st)
	for _f32 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("32_butterfly_ranger_viking_studio.png"))
	print("SAVED GALLERY SHOT: 32_butterfly_ranger_viking_studio.png")

	# 34: Studio Showcase of Round 24 Pastel Bunny Ears Chicken (10th Hat!) + Frost Monarch Diadem Heroine + Glacier Stallion & Sakura Steed Mounts
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.50, 6.4), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var ch_ps34 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps34 != null:
		var c_bn := ch_ps34.instantiate() as Node3D
		c_bn.position = Vector3(-2.15, 0.0, 0.55)
		c_bn.rotation_degrees = Vector3(0.0, 22.0, 0.0)
		c_bn.scale = Vector3.ONE * 0.98
		SkinApplier.apply_chicken_style(c_bn, "sakura_chick", "bunny_ears")
		stage.add_child(c_bn)
		_play_clip(c_bn, ["Idle"], 0.1)
	var b_fr := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "frost_queen", true, "seraph_wings", "frost_diadem")
	if b_fr["node"] != null:
		var hfr := b_fr["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hfr, "mage", 3)
		hfr.position = Vector3(-0.78, 0.0, 0.25)
		hfr.rotation_degrees = Vector3(0.0, 14.0, 0.0)
		stage.add_child(hfr)
		_play_clip(hfr, ["Idle", "HumanArmature|Idle"], 0.15)
	var hw_ps34 := load("res://assets/models/mounts/Horse_White.glb") as PackedScene
	if hw_ps34 != null:
		var m_frost := hw_ps34.instantiate() as Node3D
		m_frost.position = Vector3(0.78, 0.0, -0.15)
		m_frost.rotation_degrees = Vector3(0.0, -34.0, 0.0)
		m_frost.scale = Vector3.ONE * 0.44
		SkinApplier.equip_warhorse_armor(m_frost, "frost_queen", "frost_stallion")
		stage.add_child(m_frost)
		_play_clip(m_frost, ["AnimalArmature|Idle"], 0.1)
		var m_sak := hw_ps34.instantiate() as Node3D
		m_sak.position = Vector3(2.25, 0.0, 0.12)
		m_sak.rotation_degrees = Vector3(0.0, -40.0, 0.0)
		m_sak.scale = Vector3.ONE * 0.44
		SkinApplier.equip_warhorse_armor(m_sak, "sakura_empress", "sakura_steed")
		stage.add_child(m_sak)
		_play_clip(m_sak, ["AnimalArmature|Idle"], 0.2)
	for _f34 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("34_bunny_diadem_mounts_studio.png"))
	print("SAVED GALLERY SHOT: 34_bunny_diadem_mounts_studio.png")

	# 36: Studio Showcase of Round 25 Mini Blue Chicken Plush Backpack (7th Back Acc!), Phoenix Flame Crown (8th Headgear!) & Stone Dragon Guardian Statue
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.38, 5.5), Vector3(0.0, 1.02, 0.0), Vector3.UP)
	var b_pk := SkinApplier.build_dressed_hero("female", "hunter", "royal_heroine", "royal_azure", true, "chicken_backpack", "phoenix_crown")
	if b_pk["node"] != null:
		var hpk := b_pk["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hpk, "hunter", 3)
		hpk.position = Vector3(-1.45, 0.0, 0.20)
		hpk.rotation_degrees = Vector3(0.0, 152.0, 0.0) # Back-3/4 view showing cute peeking Blue Chicken Plush Backpack!
		stage.add_child(hpk)
		_play_clip(hpk, ["Idle", "HumanArmature|Idle"], 0.1)
	var b_ph := SkinApplier.build_dressed_hero("male", "warrior", "royal_hero", "solar_paladin", true, "none", "phoenix_crown")
	if b_ph["node"] != null:
		var hph := b_ph["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hph, "warrior", 3)
		hph.position = Vector3(-0.08, 0.0, 0.25)
		hph.rotation_degrees = Vector3(0.0, 12.0, 0.0)
		stage.add_child(hph)
		_play_clip(hph, ["Idle", "HumanArmature|Idle"], 0.15)
	var dg_ps := load("res://assets/models/custom/stone_dragon_guardian.glb") as PackedScene
	if dg_ps != null:
		var dg_inst := dg_ps.instantiate() as Node3D
		dg_inst.position = Vector3(1.42, 0.0, -0.05)
		dg_inst.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		dg_inst.scale = Vector3.ONE * 0.62
		stage.add_child(dg_inst)
	for _f36 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("36_plush_pack_phoenix_dragon_studio.png"))
	print("SAVED GALLERY SHOT: 36_plush_pack_phoenix_dragon_studio.png")

	# 39: Studio Showcase of Round 26 Shogun Samurai Kabuto Chicken (11th Hat!), Crossed Dual-Katana Pack (8th Back Acc!) & Royal Harbor Sailboat
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.48, 6.0), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var ch_ps39 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps39 != null:
		var c_sam := ch_ps39.instantiate() as Node3D
		c_sam.position = Vector3(-1.85, 0.0, 0.55)
		c_sam.rotation_degrees = Vector3(0.0, 26.0, 0.0)
		c_sam.scale = Vector3.ONE * 0.98
		SkinApplier.apply_chicken_style(c_sam, "blue_royal", "samurai_kabuto")
		stage.add_child(c_sam)
		_play_clip(c_sam, ["Idle"], 0.1)
	var b_kat := SkinApplier.build_dressed_hero("female", "assassin", "royal_heroine", "crimson_valkyrie", true, "dual_katana", "phoenix_crown")
	if b_kat["node"] != null:
		var hkat := b_kat["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hkat, "assassin", 3)
		hkat.position = Vector3(-0.35, 0.0, 0.22)
		hkat.rotation_degrees = Vector3(0.0, 156.0, 0.0) # Back-3/4 view showing crossed obsidian-gold Dual-Katana Pack!
		stage.add_child(hkat)
		_play_clip(hkat, ["Idle", "HumanArmature|Idle"], 0.12)
	var boat_ps39 := load("res://assets/models/custom/fantasy_harbor_sailboat.glb") as PackedScene
	if boat_ps39 != null:
		var boat_i := boat_ps39.instantiate() as Node3D
		boat_i.position = Vector3(1.55, 0.15, -0.20)
		boat_i.rotation_degrees = Vector3(0.0, 148.0, 0.0) # Front-3/4 showing prow & sapphire-gold crest on billowing sail!
		boat_i.scale = Vector3.ONE * 0.34
		stage.add_child(boat_i)
	for _f39 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("39_samurai_chick_katana_boat_studio.png"))
	print("SAVED GALLERY SHOT: 39_samurai_chick_katana_boat_studio.png")

	# 41: Round 27 Studio Showcase — Admiral Captain & Frost Wizard Chickens (12th & 13th Hats!), Aurora Seraph Wings + Sun-Valkyrie Circlet Heroine, and Merchant Market Stall
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.50, 7.6), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var ch_ps41 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps41 != null:
		var c_adm := ch_ps41.instantiate() as Node3D
		c_adm.position = Vector3(-2.70, 0.0, 0.65)
		c_adm.rotation_degrees = Vector3(0.0, 26.0, 0.0)
		c_adm.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_adm, "blue_royal", "admiral_hat")
		stage.add_child(c_adm)
		_play_clip(c_adm, ["Idle"], 0.1)
		var c_fw := ch_ps41.instantiate() as Node3D
		c_fw.position = Vector3(-1.75, 0.0, 0.72)
		c_fw.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		c_fw.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_fw, "emerald_chick", "frost_wizard")
		stage.add_child(c_fw)
		_play_clip(c_fw, ["Idle"], 0.25)
	var b_aur := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "arcane_amethyst", true, "aurora_wings", "valkyrie_circlet")
	if b_aur["node"] != null:
		var haur := b_aur["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(haur, "mage", 3)
		haur.position = Vector3(-0.55, 0.0, 0.18)
		haur.rotation_degrees = Vector3(0.0, 148.0, 0.0) # 3/4 Back-side view displaying Aurora Wings!
		stage.add_child(haur)
		_play_clip(haur, ["Idle", "HumanArmature|Idle"], 0.15)
	var b_valk := SkinApplier.build_dressed_hero("female", "warrior", "royal_heroine", "royal_azure", true, "none", "valkyrie_circlet")
	if b_valk["node"] != null:
		var hvalk := b_valk["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hvalk, "warrior", 3)
		hvalk.position = Vector3(0.70, 0.0, 0.45)
		hvalk.rotation_degrees = Vector3(0.0, -14.0, 0.0) # Front-3/4 view clearly showcasing golden Sun-Valkyrie Circlet!
		stage.add_child(hvalk)
		_play_clip(hvalk, ["Idle", "HumanArmature|Idle"], 0.2)
	var stall_ps := load("res://assets/models/custom/fantasy_market_stall.glb") as PackedScene
	if stall_ps != null:
		var stall_i := stall_ps.instantiate() as Node3D
		stall_i.position = Vector3(2.35, 0.0, -0.25)
		stall_i.rotation_degrees = Vector3(0.0, -24.0, 0.0)
		stall_i.scale = Vector3.ONE * 0.58
		stage.add_child(stall_i)
	for _f41 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("41_r27_cosmetics_market_studio.png"))
	print("SAVED GALLERY SHOT: 41_r27_cosmetics_market_studio.png")

	# 44: Round 28 Studio Showcase — Dragon Plush & Starlight Beret Chickens (14th & 15th Hats!), Celestial Phoenix Wings + Royal Cat-Ears Heroines & Winged Astral Pegasus Mount!
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.52, 7.9), Vector3(0.0, 1.08, 0.0), Vector3.UP)
	var ch_ps44 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps44 != null:
		var c_dr := ch_ps44.instantiate() as Node3D
		c_dr.position = Vector3(-2.90, 0.0, 0.72)
		c_dr.rotation_degrees = Vector3(0.0, 26.0, 0.0)
		c_dr.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_dr, "snow_angel", "dragon_hood")
		stage.add_child(c_dr)
		_play_clip(c_dr, ["Idle"], 0.1)
		var c_sb := ch_ps44.instantiate() as Node3D
		c_sb.position = Vector3(-1.92, 0.0, 0.78)
		c_sb.rotation_degrees = Vector3(0.0, 18.0, 0.0)
		c_sb.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_sb, "crimson_phoenix", "star_beret")
		stage.add_child(c_sb)
		_play_clip(c_sb, ["Idle"], 0.25)
	var b_phx := SkinApplier.build_dressed_hero("female", "warrior", "royal_heroine", "autumn_monarch", true, "phoenix_wings", "phoenix_crown")
	if b_phx["node"] != null:
		var hphx := b_phx["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hphx, "warrior", 3)
		hphx.position = Vector3(-0.68, 0.0, 0.22)
		hphx.rotation_degrees = Vector3(0.0, 146.0, 0.0) # Back-3/4 view showcasing Celestial Phoenix Flame Wings!
		stage.add_child(hphx)
		_play_clip(hphx, ["Idle", "HumanArmature|Idle"], 0.15)
	var b_cat := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "starlight_valkyrie", true, "none", "royal_cat_ears")
	if b_cat["node"] != null:
		var hcat := b_cat["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hcat, "mage", 3)
		hcat.position = Vector3(0.58, 0.0, 0.50)
		hcat.rotation_degrees = Vector3(0.0, -14.0, 0.0) # Front-3/4 view clearly showing cute Royal Starlight Cat-Ears!
		stage.add_child(hcat)
		_play_clip(hcat, ["Idle", "HumanArmature|Idle"], 0.20)
	var peg_ps := load("res://assets/models/mounts/Horse_White.glb") as PackedScene
	if peg_ps != null:
		var peg_i := peg_ps.instantiate() as Node3D
		peg_i.position = Vector3(2.35, 0.0, -0.25)
		peg_i.rotation_degrees = Vector3(0.0, -34.0, 0.0)
		peg_i.scale = Vector3.ONE * 0.44
		stage.add_child(peg_i)
		SkinApplier.equip_warhorse_armor(peg_i, "starlight_valkyrie", "celestial_pegasus")
		_play_clip(peg_i, ["AnimalArmature|Idle"], 0.2)
	for _f44 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("44_r28_phoenix_catears_chickens_studio.png"))
	print("SAVED GALLERY SHOT: 44_r28_phoenix_catears_chickens_studio.png")

	# 47: AAA Weapon Holding Overhaul Studio Audit — 4 Classes + Male Sniper Aiming!
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.38, 7.2), Vector3(0.0, 1.02, 0.0), Vector3.UP)
	var w_lineup := [
		{"gender": "female", "cls": "warrior", "skin": "royal_azure", "clip": "Idle_Axe", "x": -2.40, "rot": -24.0, "adv": 0.15},
		{"gender": "female", "cls": "mage", "skin": "sakura_empress", "clip": "Idle_Staff", "x": -1.20, "rot": -16.0, "adv": 0.15},
		{"gender": "female", "cls": "assassin", "skin": "crimson_valkyrie", "clip": "Idle_Rifle", "x": 0.00, "rot": -36.0, "adv": 0.15},
		{"gender": "female", "cls": "hunter", "skin": "emerald_elf", "clip": "Attack_Bow", "x": 1.25, "rot": -38.0, "adv": 0.34},
		{"gender": "male", "cls": "assassin", "skin": "frost_queen", "clip": "Attack_Rifle", "x": 2.45, "rot": -22.0, "adv": 0.14},
	]
	for wl in w_lineup:
		var bw := SkinApplier.build_dressed_hero(String(wl["gender"]), String(wl["cls"]), "class_default", String(wl["skin"]), true, "none", "none")
		if bw["node"] != null:
			var hw := bw["node"] as Node3D
			hw.position = Vector3(float(wl["x"]), 0.0, 0.0)
			hw.rotation_degrees = Vector3(0.0, float(wl["rot"]), 0.0)
			stage.add_child(hw)
			_play_clip(hw, [String(wl["clip"]), "Idle"], float(wl["adv"]))
	for _f47 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("47_aaa_weapons_4class_stance_studio.png"))
	print("SAVED GALLERY SHOT: 47_aaa_weapons_4class_stance_studio.png")

	# 48: Round 29 Studio Showcase — Starlight Mantle, Sakura Blossom Tiara, Kitsune/Dragon-Helm Chickens, Moonlight Pegasus & Golden Trophy Pedestal!
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.48, 7.6), Vector3(0.0, 1.05, 0.0), Vector3.UP)
	var ch_ps48 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps48 != null:
		var c_kit := ch_ps48.instantiate() as Node3D
		c_kit.position = Vector3(-2.85, 0.0, 0.65)
		c_kit.rotation_degrees = Vector3(0.0, 26.0, 0.0)
		c_kit.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_kit, "starlight_indigo", "kitsune_ears")
		stage.add_child(c_kit)
		_play_clip(c_kit, ["Idle"], 0.12)
		var c_dh := ch_ps48.instantiate() as Node3D
		c_dh.position = Vector3(-1.85, 0.0, 0.85)
		c_dh.rotation_degrees = Vector3(0.0, 16.0, 0.0)
		c_dh.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_dh, "mint_cloud", "dragon_helm")
		stage.add_child(c_dh)
		_play_clip(c_dh, ["Idle"], 0.24)
	var b_sm := SkinApplier.build_dressed_hero("female", "warrior", "royal_heroine", "moonlight_paladin", true, "starlight_mantle", "none")
	if b_sm["node"] != null:
		var hsm := b_sm["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hsm, "warrior", 3)
		hsm.position = Vector3(-0.62, 0.0, 0.16)
		hsm.rotation_degrees = Vector3(0.0, 148.0, 0.0) # Back-3/4 view showcasing Starlight Celestial Mantle & Ribbons!
		stage.add_child(hsm)
		_play_clip(hsm, ["Idle_Axe", "Idle"], 0.15)
	var b_sk := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "kitsune_shrine", true, "none", "sakura_tiara")
	if b_sk["node"] != null:
		var hsk := b_sk["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hsk, "mage", 3)
		hsk.position = Vector3(0.55, 0.0, 0.48)
		hsk.rotation_degrees = Vector3(0.0, -14.0, 0.0) # Front-3/4 view showing Sakura Blossom Tiara & Staff!
		stage.add_child(hsk)
		_play_clip(hsk, ["Idle_Staff", "Idle"], 0.18)
	var tr_ps := load("res://assets/models/custom/victory_trophy_pedestal.glb") as PackedScene
	if tr_ps != null:
		var tr_i := tr_ps.instantiate() as Node3D
		tr_i.position = Vector3(1.55, 0.0, 0.65)
		tr_i.scale = Vector3.ONE * 0.72
		stage.add_child(tr_i)
	var mpeg_ps := load("res://assets/models/mounts/Horse_White.glb") as PackedScene
	if mpeg_ps != null:
		var mpeg := mpeg_ps.instantiate() as Node3D
		mpeg.position = Vector3(2.65, 0.0, -0.35)
		mpeg.rotation_degrees = Vector3(0.0, -34.0, 0.0)
		mpeg.scale = Vector3.ONE * 0.44
		stage.add_child(mpeg)
		SkinApplier.equip_warhorse_armor(mpeg, "moonlight_paladin", "moonlight_pegasus")
		_play_clip(mpeg, ["AnimalArmature|Idle"], 0.20)
	for _f48 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("48_r29_mantle_sakura_kitsune_trophy_studio.png"))
	print("SAVED GALLERY SHOT: 48_r29_mantle_sakura_kitsune_trophy_studio.png")

	# 51: Cartoon Chicken Bruise Escalation Studio (Healthy 0 vs Knockdown #1 vs Knockdown #2 vs Knockdown #3!)
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 30.0
	cam.look_at_from_position(Vector3(0.0, 1.05, 5.2), Vector3(0.0, 0.72, 0.0), Vector3.UP)
	var ch_ps51 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps51 != null:
		var prev_z: Array[int] = []
		var specs51 := [
			{"lvl": 0, "seed": 0, "x": -1.45, "rot": 18.0},
			{"lvl": 1, "seed": 1101, "x": -0.48, "rot": 12.0},
			{"lvl": 2, "seed": 2202, "x": 0.48, "rot": -12.0},
			{"lvl": 3, "seed": 3303, "x": 1.45, "rot": -20.0},
		]
		for sp in specs51:
			var ch := ch_ps51.instantiate() as Node3D
			ch.position = Vector3(float(sp["x"]), 0.0, 0.15)
			ch.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
			ch.scale = Vector3.ONE * 1.04
			SkinApplier.apply_chicken_style(ch, "blue_royal", "crown")
			prev_z = SkinApplier.apply_chicken_bruises(ch, "blue_royal", int(sp["lvl"]), int(sp["seed"]), prev_z)
			stage.add_child(ch)
			_play_clip(ch, ["Idle"], float(sp["lvl"]) * 0.22)
	for _f51 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("51_chicken_bruise_escalation_studio.png"))
	print("SAVED GALLERY SHOT: 51_chicken_bruise_escalation_studio.png")

	# 52: Multi-Skin & Multi-Hat Non-Repeating Random Chicken Bruise Showcase!
	_clear_children(stage)
	await tree.process_frame
	var ch_ps52 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps52 != null:
		var specs52 := [
			{"skin": "sakura_chick", "hat": "kitsune_ears", "lvl": 2, "seed": 5011, "x": -1.45, "rot": 18.0},
			{"skin": "golden_chick", "hat": "wizard", "lvl": 3, "seed": 6022, "x": -0.48, "rot": 10.0},
			{"skin": "mint_cloud", "hat": "dragon_helm", "lvl": 2, "seed": 7033, "x": 0.48, "rot": -10.0},
			{"skin": "crimson_phoenix", "hat": "star_beret", "lvl": 3, "seed": 8044, "x": 1.45, "rot": -18.0},
		]
		for sp in specs52:
			var ch2 := ch_ps52.instantiate() as Node3D
			ch2.position = Vector3(float(sp["x"]), 0.0, 0.15)
			ch2.rotation_degrees = Vector3(0.0, float(sp["rot"]), 0.0)
			ch2.scale = Vector3.ONE * 1.04
			SkinApplier.apply_chicken_style(ch2, String(sp["skin"]), String(sp["hat"]))
			SkinApplier.apply_chicken_bruises(ch2, String(sp["skin"]), int(sp["lvl"]), int(sp["seed"]), [])
			stage.add_child(ch2)
			_play_clip(ch2, ["Idle"], 0.15)
	for _f52 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("52_chicken_bruise_random_variety_studio.png"))
	print("SAVED GALLERY SHOT: 52_chicken_bruise_random_variety_studio.png")

	# 53: Round 30 Fairy Grove Studio — Sylvan Fae Fairy Wings, Ocean Sovereign Crystal Diadem, Frog Hood & Rose Beret Chickens, Portable Campfire & Sylvan Pegasus!
	_clear_children(stage)
	await tree.process_frame
	vp.size = Vector2i(1280, 720)
	cam.fov = 34.0
	cam.look_at_from_position(Vector3(0.0, 1.48, 7.6), Vector3(0.0, 1.02, 0.0), Vector3.UP)
	var ch_ps53 := load("res://assets/models/custom/chicken_royal.glb") as PackedScene
	if ch_ps53 != null:
		var c_frog := ch_ps53.instantiate() as Node3D
		c_frog.position = Vector3(-2.70, 0.0, 0.72)
		c_frog.rotation_degrees = Vector3(0.0, 22.0, 0.0)
		c_frog.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_frog, "mint_cloud", "frog_hood")
		SkinApplier.apply_chicken_bruises(c_frog, "mint_cloud", 1, 9011, [])
		stage.add_child(c_frog)
		_play_clip(c_frog, ["Idle"], 0.10)
		var c_rose := ch_ps53.instantiate() as Node3D
		c_rose.position = Vector3(-1.72, 0.0, 0.86)
		c_rose.rotation_degrees = Vector3(0.0, 12.0, 0.0)
		c_rose.scale = Vector3.ONE * 0.96
		SkinApplier.apply_chicken_style(c_rose, "peach_blossom", "rose_beret")
		stage.add_child(c_rose)
		_play_clip(c_rose, ["Idle"], 0.24)
	var b_fae := SkinApplier.build_dressed_hero("female", "hunter", "royal_heroine", "sylvan_fae", true, "fairy_leaf_wings", "none")
	if b_fae["node"] != null:
		var hfae := b_fae["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hfae, "hunter", 3)
		hfae.position = Vector3(-0.56, 0.0, 0.14)
		hfae.rotation_degrees = Vector3(0.0, 146.0, 0.0) # Back-3/4 view highlighting Sylvan Fairy Leaf Wings!
		stage.add_child(hfae)
		_play_clip(hfae, ["Idle_Bow", "Idle"], 0.14)
	var b_oc := SkinApplier.build_dressed_hero("female", "mage", "royal_heroine", "ocean_sovereign", true, "none", "royal_crystal_diadem")
	if b_oc["node"] != null:
		var hoc := b_oc["node"] as Node3D
		SkinApplier.swap_weapon_model_tier(hoc, "mage", 3)
		hoc.position = Vector3(0.54, 0.0, 0.44)
		hoc.rotation_degrees = Vector3(0.0, -14.0, 0.0) # Front-3/4 view showcasing Royal Crystal Diadem!
		stage.add_child(hoc)
		_play_clip(hoc, ["Idle_Staff", "Idle"], 0.20)
	var cf_ps53 := load("res://assets/models/custom/portable_healing_campfire.glb") as PackedScene
	if cf_ps53 != null:
		var cf53 := cf_ps53.instantiate() as Node3D
		cf53.position = Vector3(1.52, 0.0, 0.72)
		cf53.scale = Vector3.ONE * 0.92
		stage.add_child(cf53)
	var mpeg53_ps := load("res://assets/models/mounts/Horse_White.glb") as PackedScene
	if mpeg53_ps != null:
		var mp53 := mpeg53_ps.instantiate() as Node3D
		mp53.position = Vector3(2.60, 0.0, -0.32)
		mp53.rotation_degrees = Vector3(0.0, -34.0, 0.0)
		mp53.scale = Vector3.ONE * 0.44
		stage.add_child(mp53)
		SkinApplier.equip_warhorse_armor(mp53, "sylvan_fae", "sylvan_pegasus")
		_play_clip(mp53, ["AnimalArmature|Idle"], 0.20)
	for _f53 in range(4):
		await tree.process_frame
	vp.get_texture().get_image().save_png(OUT_DIR.path_join("53_r30_fairy_frog_rose_diadem_studio.png"))
	print("SAVED GALLERY SHOT: 53_r30_fairy_frog_rose_diadem_studio.png")

	_clear_children(stage)
	stage.queue_free()

	# 11: Live Main Menu Scene Capture (1280x720)
	DisplayServer.window_set_size(Vector2i(1280, 720))
	await tree.process_frame
	var mm := (load("res://scenes/main_menu.tscn") as PackedScene).instantiate()
	tree.root.add_child(mm)
	for _f5 in range(6):
		await tree.process_frame
	mm.trigger_preview_attack()
	for _f6 in range(4):
		await tree.process_frame
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("11_main_menu_live.png"))
	print("SAVED GALLERY SHOT: 11_main_menu_live.png")
	mm.select_lobby_tab("locker", false)
	for _f6b in range(5):
		await tree.process_frame
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("16_main_menu_locker.png"))
	print("SAVED GALLERY SHOT: 16_main_menu_locker.png")
	mm.select_lobby_tab("career", false)
	for _f6c in range(4):
		await tree.process_frame
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("25_main_menu_career_codex.png"))
	print("SAVED GALLERY SHOT: 25_main_menu_career_codex.png")
	mm.queue_free()
	await tree.process_frame

	# 12: Live Fantasy World + POI Forge + Supply Drop + Top Compass & RPG HUD (1280x720)
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "warrior"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "royal_azure"
	GameConfig.selected_back_acc = "seraph_wings"
	GameConfig.bot_count = 6
	var gw := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw)
	for _f7 in range(6):
		await tree.process_frame
	var lp: PlayerController = gw.local_player as PlayerController
	if lp != null:
		var rx := 18.0
		var rz := 26.0
		lp.global_position = Vector3(rx, TerrainMath.get_height(rx, rz) + 0.25, rz)
		lp._cam_yaw = 0.62
		lp._cam_pitch = -0.16
		lp._visual_yaw = 0.62 + PI
		lp.hp = 1500.0
		lp.armor = 1200.0
		lp.shards = 165
		lp.weapon_rarity = 2
		lp.move_ab_cd = 1.6
		lp.sync_inventory_now()
		gw.hud.refresh_player_stats(lp)
		lp.hp = 1180.0
		lp.armor = 840.0
		lp.blessing_timer = 13.4
		lp.sync_inventory_now()
		gw.spawn_supply_drop_authority(Vector3(5.0, TerrainMath.get_height(5.0, 8.0), 8.0))
		gw.request_ping(lp.entity_id, lp.team_id, Vector3(-6.0, TerrainMath.get_height(-6.0, -8.0), -8.0), lp.display_name)
		gw.hud.refresh_world_status()
	for _f8 in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("12_world_poi_gameplay.png"))
	print("SAVED GALLERY SHOT: 12_world_poi_gameplay.png")
	# 17: Close-up of Arcane Healing Shrine + Glowing Turquoise Aura + Active Blessing HUD Pill
	if lp != null and not gw.world_builder.shrines.is_empty():
		var sh0: Node3D = gw.world_builder.shrines[0] as Node3D
		var spos := sh0.global_position + Vector3(-5.0, 0.0, 3.8)
		spos.y = TerrainMath.get_height(spos.x, spos.z) + 0.25
		lp.global_position = spos
		lp._cam_yaw = -0.62
		lp._cam_pitch = -0.14
		lp._visual_yaw = -0.62 + PI
		lp.blessing_timer = 12.6
		gw.hud.refresh_world_status()
		for _f8b in range(8):
			await tree.process_frame
		Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("17_arcane_shrine_blessing.png"))
		print("SAVED GALLERY SHOT: 17_arcane_shrine_blessing.png")
	gw.queue_free()
	await tree.process_frame

	# 13: Golden Sunset Atmosphere + Crimson Dragon Monarch Wings + Crown Forge Sun Shafts!
	GameConfig.time_of_day = "sunset"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "assassin"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "crimson_valkyrie"
	GameConfig.selected_back_acc = "dragon_wings"
	GameConfig.bot_count = 6
	var gw_sun := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_sun)
	for _f9 in range(6):
		await tree.process_frame
	var lp_s: PlayerController = gw_sun.local_player as PlayerController
	if lp_s != null:
		var rx2 := 18.0
		var rz2 := 26.0
		lp_s.global_position = Vector3(rx2, TerrainMath.get_height(rx2, rz2) + 0.25, rz2)
		lp_s._cam_yaw = 0.62
		lp_s._cam_pitch = -0.15
		lp_s._visual_yaw = 0.62 + PI
		gw_sun.hud.flash_hitmarker(false, true)
		gw_sun.hud.push_combat_popup("💥 CRITICAL HIT! • 312 DMG", Color(1.0, 0.86, 0.24))
		gw_sun.hud.refresh_world_status()
	for _f10 in range(8):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("13_world_sunset_dragon_wings.png"))
	print("SAVED GALLERY SHOT: 13_world_sunset_dragon_wings.png")
	gw_sun.queue_free()
	await tree.process_frame

	# 14: Twilight Arcane Night Sky + Starfall + Glowing Arcane Jump Pad + Frost Monarch Arcane Halo!
	GameConfig.time_of_day = "twilight"
	GameConfig.selected_gender = "male"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_hero"
	GameConfig.selected_skin = "frost_queen"
	GameConfig.selected_back_acc = "arcane_halo"
	GameConfig.bot_count = 6
	var gw_twi := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_twi)
	for _f11 in range(6):
		await tree.process_frame
	var lp_t: PlayerController = gw_twi.local_player as PlayerController
	if lp_t != null:
		# Stand right behind ArcaneJumpPad_0 at (18, 18) looking across the glowing pad toward Crown Forge!
		var rx3 := 21.5
		var rz3 := 21.5
		lp_t.global_position = Vector3(rx3, TerrainMath.get_height(rx3, rz3) + 0.25, rz3)
		lp_t._cam_yaw = 0.78
		lp_t._cam_pitch = -0.18
		lp_t._visual_yaw = 0.78 + PI
		lp_t.weapon_rarity = 3
		lp_t.shards = 240
		lp_t.combat_ab_cd = 2.4
		lp_t.sync_inventory_now()
		gw_twi.hud.refresh_world_status()
	for _f12 in range(8):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("14_world_twilight_jumppad.png"))
	print("SAVED GALLERY SHOT: 14_world_twilight_jumppad.png")

	# 15: Ornate AAA 2x2 Fantasy Forge Item Cards showcase
	if lp_t != null and not gw_twi.world_builder.forges.is_empty():
		gw_twi.forge_ui.open_forge(gw_twi.world_builder.forges[0], lp_t, false)
	for _f13 in range(4):
		await tree.process_frame
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("15_forge_ui_cards.png"))
	print("SAVED GALLERY SHOT: 15_forge_ui_cards.png")

	# 18: Grand Royal Stone Archway + Allied Solo Duo-Bot Partner + Mage Arcane Crosshair
	gw_twi.forge_ui.visible = false
	gw_twi.queue_free()
	await tree.process_frame
	GameConfig.time_of_day = "morning"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "royal_azure"
	GameConfig.selected_back_acc = "seraph_wings"
	GameConfig.selected_headgear = "elven_crown"
	GameConfig.solo_duo_partner = true
	GameConfig.bot_count = 4
	var gw_arch := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_arch)
	for _f14 in range(6):
		await tree.process_frame
	var lp_a: PlayerController = gw_arch.local_player as PlayerController
	var arch_node := gw_arch.world_builder.find_child("RoyalStoneArch_2", true, false) as Node3D
	if lp_a != null and arch_node != null:
		var fwd_a := arch_node.global_transform.basis.z.normalized()
		var stand := arch_node.global_position - fwd_a * 11.5
		stand.y = TerrainMath.get_height(stand.x, stand.z) + 0.25
		lp_a.global_position = stand
		var look_yaw := atan2(-fwd_a.x, -fwd_a.z)
		lp_a._cam_yaw = look_yaw
		lp_a._cam_pitch = -0.06
		lp_a._visual_yaw = look_yaw + PI
		var partner_a: Combatant = gw_arch.get_partner_combatant()
		if is_instance_valid(partner_a):
			var pstand := stand + arch_node.global_transform.basis.x * 2.2 + fwd_a * 3.2
			pstand.y = TerrainMath.get_height(pstand.x, pstand.z) + 0.25
			partner_a.global_position = pstand
			partner_a._visual_yaw = look_yaw + PI
		lp_a.rune_id = "shield_ward"
		lp_a.shield_ward_timer = 3.8
		lp_a.sync_inventory_now()
		if not gw_arch.world_builder.forges.is_empty():
			var fg0: ForgeStation = gw_arch.world_builder.forges[0] as ForgeStation
			fg0.begin_craft("weapon", lp_a.entity_id, lp_a.team_id)
		gw_arch.hud.refresh_world_status()
	for _f15 in range(8):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("18_stone_archway_duo_partner.png"))
	print("SAVED GALLERY SHOT: 18_stone_archway_duo_partner.png")

	# 19: AAA Ornate Victory Royale Match Summary Card WITH Live 3D Victory Podium
	if lp_a != null:
		lp_a.shield_ward_timer = 0.0
		lp_a.weapon_rarity = 3
		gw_arch.hud.show_match_result(true, "Hero", 7, 2480, 194.0, 3, 2)
	for _f16 in range(6):
		await tree.process_frame
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("19_aaa_victory_card.png"))
	print("SAVED GALLERY SHOT: 19_aaa_victory_card.png")

	# 20: Highland Crystal Fountain + Mythic Dragon Supply Chest + Open Quick Emote Wheel [T]
	gw_arch.hud._result_overlay.visible = false
	if lp_a != null and gw_arch.world_builder.fountain_node != null:
		var fpos: Vector3 = gw_arch.world_builder.fountain_node.global_position
		var stand_f: Vector3 = fpos + Vector3(-3.2, 0.0, 6.2)
		stand_f.y = TerrainMath.get_height(stand_f.x, stand_f.z) + 0.25
		lp_a.global_position = stand_f
		var target_f: Vector3 = fpos + Vector3(1.1, 0.0, 0.5)
		var to_f: Vector3 = target_f - stand_f
		lp_a._cam_yaw = atan2(-to_f.x, -to_f.z)
		lp_a._cam_pitch = -0.10
		lp_a._visual_yaw = lp_a._cam_yaw + PI * 0.82
		lp_a.rune_id = "frost_nova"
		lp_a.shards = 245
		lp_a.sync_inventory_now()
		var sdrop_f: LootChest = gw_arch.spawn_supply_drop_authority(fpos + Vector3(3.4, 0.0, 1.2))
		if sdrop_f != null:
			sdrop_f.position.y = TerrainMath.get_height(sdrop_f.position.x, sdrop_f.position.z)
		gw_arch.hud.open_emote_wheel()
		gw_arch.hud.refresh_world_status()
	for _f17 in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("20_highland_fountain_frost_nova.png"))
	print("SAVED GALLERY SHOT: 20_highland_fountain_frost_nova.png")

	# 21: Crown Forge Royal Monument + Hero Mounted on Moonlight Unicorn (Live Daylight World!)
	gw_arch.hud.close_emote_wheel()
	if lp_a != null and gw_arch.world_builder.crown_monument_node != null:
		var mpos: Vector3 = gw_arch.world_builder.crown_monument_node.global_position
		# Swap lp_a's mount to Moonlight Unicorn with full 5-piece armor/horn/crupper
		lp_a.mount_skin = "silver_unicorn"
		if lp_a._horse_node != null:
			lp_a._horse_node.queue_free()
		var u_ps: PackedScene = load("res://assets/models/mounts/Horse_White.glb")
		if u_ps != null:
			lp_a._horse_node = u_ps.instantiate() as Node3D
			lp_a._horse_node.scale = Vector3.ONE * 0.48
			SkinApplier.equip_warhorse_armor(lp_a._horse_node, lp_a.skin_id, "silver_unicorn")
			lp_a._visual_pivot.add_child(lp_a._horse_node)
		lp_a.life_state = Combatant.LifeState.MOUNTED
		lp_a._refresh_state_visuals()
		var stand_m: Vector3 = mpos + Vector3(-3.8, 0.0, 5.4)
		stand_m.y = TerrainMath.get_height(stand_m.x, stand_m.z) + 0.25
		lp_a.global_position = stand_m
		var to_m: Vector3 = (mpos + Vector3(0.8, 1.5, 0.0)) - stand_m
		lp_a._cam_yaw = atan2(-to_m.x, -to_m.z)
		lp_a._cam_pitch = -0.06
		lp_a._visual_yaw = lp_a._cam_yaw + PI * 0.65
		gw_arch.hud.refresh_world_status()
	for _f21 in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("21_crown_monument_unicorn_mount.png"))
	print("SAVED GALLERY SHOT: 21_crown_monument_unicorn_mount.png")

	# 22: Full Tactical Map [M] Overlay with Highland Crystal Fountain, Supply Drop Countdown & Legend Footer
	gw_arch.hud.set_map_open(true)
	gw_arch.hud.refresh_world_status()
	for _f22 in range(6):
		await tree.process_frame
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("22_tactical_map_legend_overlay.png"))
	print("SAVED GALLERY SHOT: 22_tactical_map_legend_overlay.png")
	gw_arch.hud.set_map_open(false)

	gw_arch.queue_free()
	GameConfig.selected_headgear = "none"
	GameConfig.solo_duo_partner = false

	# 26: Twilight Crossroads Glowing POI Wayfinder Signpost + King Bounty Crown + Tier-4 Mythic Astral Staff
	GameConfig.time_of_day = "twilight"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "arcane_amethyst"
	GameConfig.selected_back_acc = "arcane_halo"
	GameConfig.selected_headgear = "elven_crown"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_king := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_king)
	for _f26a in range(6):
		await tree.process_frame
	var lp_k: PlayerController = gw_king.local_player as PlayerController
	var sp0 := gw_king.world_builder.find_child("POISignpost_0", true, false) as Node3D
	if lp_k != null and sp0 != null:
		lp_k.weapon_rarity = 3
		lp_k.kills = 5
		lp_k.shards = 320
		lp_k.rune_id = "phoenix_feather"
		lp_k.sync_inventory_now()
		gw_king._update_kill_leader_authority()
		var stand_k: Vector3 = sp0.global_position + Vector3(-2.8, 0.0, 3.8)
		stand_k.y = TerrainMath.get_height(stand_k.x, stand_k.z) + 0.25
		lp_k.global_position = stand_k
		var to_k: Vector3 = (sp0.global_position + Vector3(0.5, 1.5, 0.0)) - stand_k
		lp_k._cam_yaw = atan2(-to_k.x, -to_k.z)
		lp_k._cam_pitch = -0.05
		lp_k._visual_yaw = lp_k._cam_yaw + PI * 0.72
		gw_king.hud.refresh_player_stats(lp_k)
		gw_king.hud.refresh_world_status()
	for _f26b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("26_king_bounty_signpost_twilight.png"))
	print("SAVED GALLERY SHOT: 26_king_bounty_signpost_twilight.png")
	gw_king.queue_free()

	# 27: Golden Sunset Roadside Campfire Outpost + Arched Wooden Bridge + Drifting Sky Clouds + Mythic Greataxe
	GameConfig.time_of_day = "sunset"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "warrior"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "crimson_valkyrie"
	GameConfig.selected_back_acc = "dragon_wings"
	GameConfig.selected_headgear = "dragon_crown"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_camp := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_camp)
	for _f27a in range(6):
		await tree.process_frame
	var lp_c: PlayerController = gw_camp.local_player as PlayerController
	var camp0 := gw_camp.world_builder.find_child("CampfireOutpost_0", true, false) as Node3D
	var br0 := gw_camp.world_builder.find_child("WoodenBridge_0", true, false) as Node3D
	if lp_c != null and camp0 != null:
		lp_c.weapon_rarity = 3
		lp_c.rune_id = "shield_ward"
		lp_c.shards = 260
		lp_c.sync_inventory_now()
		var stand_c: Vector3 = camp0.global_position + Vector3(-3.8, 0.0, 4.8)
		stand_c.y = TerrainMath.get_height(stand_c.x, stand_c.z) + 0.25
		lp_c.global_position = stand_c
		var target_c: Vector3 = camp0.global_position + Vector3(1.2, 1.1, -1.6)
		var to_c: Vector3 = target_c - stand_c
		lp_c._cam_yaw = atan2(-to_c.x, -to_c.z)
		lp_c._cam_pitch = 0.02
		lp_c._visual_yaw = lp_c._cam_yaw + PI * 0.72
		# Showcase blazing Mythic Molten Axe projectile hovering beside campfire!
		gw_camp._spawn_projectile_local(lp_c.entity_id, lp_c.team_id, camp0.global_position + Vector3(1.8, 2.1, -0.6), Vector3(0.2, 0.0, -0.2), 0.0, 420.0, 0.0, 0.0, "axe")
		gw_camp.hud.refresh_player_stats(lp_c)
		gw_camp.hud.refresh_world_status()
	for _f27b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("27_campfire_outpost_clouds_mythic.png"))
	print("SAVED GALLERY SHOT: 27_campfire_outpost_clouds_mythic.png")
	gw_camp.queue_free()

	# 29: Live Interactive Emerald Wind-Boost Gate + Volatile Mana Barrel Blast + Starlight Witch Hat Heroine
	GameConfig.time_of_day = "morning"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "midnight_witch"
	GameConfig.selected_back_acc = "arcane_halo"
	GameConfig.selected_headgear = "witch_hat"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r21 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r21)
	for _f29a in range(6):
		await tree.process_frame
	var lp_r21: PlayerController = gw_r21.local_player as PlayerController
	var wg_demo: WindGate = gw_r21.world_builder.wind_gates[3] as WindGate if gw_r21.world_builder.wind_gates.size() > 3 else null
	if lp_r21 != null and wg_demo != null:
		lp_r21.weapon_rarity = 3
		lp_r21.rune_id = "frost_nova"
		lp_r21.shards = 290
		lp_r21.gale_haste_timer = 4.8
		lp_r21.sync_inventory_now()
		# Place an intact glowing Volatile Mana Barrel right beside the Wind Gate road & fire an arcane blast nearby!
		var mb_demo: ManaBarrel = gw_r21.world_builder.mana_barrels[3] as ManaBarrel if gw_r21.world_builder.mana_barrels.size() > 3 else null
		if mb_demo != null:
			var bpos_w := wg_demo.global_position + Vector3(3.1, 0.0, 1.6)
			bpos_w.y = TerrainMath.get_height(bpos_w.x, bpos_w.z) - 0.02
			mb_demo.global_position = bpos_w
			gw_r21.spawn_aoe_ring(bpos_w + Vector3(0.0, 0.35, 0.0), Color(0.24, 0.94, 1.0), 4.6)
			gw_r21.spawn_vfx_burst(bpos_w + Vector3(0.0, 1.2, 0.0), Color(0.76, 0.34, 1.0), 2.1)
		var stand_w: Vector3 = wg_demo.global_position + Vector3(-2.6, 0.0, 6.2)
		stand_w.y = TerrainMath.get_height(stand_w.x, stand_w.z) + 0.25
		lp_r21.global_position = stand_w
		var target_w: Vector3 = wg_demo.global_position + Vector3(1.2, 2.0, -0.5)
		var to_w: Vector3 = target_w - stand_w
		lp_r21._cam_yaw = atan2(-to_w.x, -to_w.z)
		lp_r21._cam_pitch = 0.02
		lp_r21._visual_yaw = lp_r21._cam_yaw + PI * 0.78
		gw_r21.hud.push_combat_popup("🍃 สายลมเร่งสปีด +45% (5.5 วิ)!", Color(0.28, 1.0, 0.68))
		gw_r21.hud.refresh_player_stats(lp_r21)
		gw_r21.hud.refresh_world_status()
	for _f29b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("29_mana_barrel_wind_gate_action.png"))
	print("SAVED GALLERY SHOT: 29_mana_barrel_wind_gate_action.png")
	gw_r21.queue_free()

	# 31: Live Hidden Ancient Golden Relic Vault + Aegis Back-Shield + Live 3D Distance-Meter Quick Ping + [V] Weapon Inspect
	GameConfig.time_of_day = "sunset"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "warrior"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "solar_paladin"
	GameConfig.selected_back_acc = "royal_aegis_shield"
	GameConfig.selected_headgear = "celestial_helm"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r22 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r22)
	for _f31a in range(6):
		await tree.process_frame
	var lp_r22: PlayerController = gw_r22.local_player as PlayerController
	var rel0: LootChest = gw_r22.world_builder.secret_relics[1] as LootChest if gw_r22.world_builder.secret_relics.size() > 1 else null
	if lp_r22 != null and rel0 != null:
		lp_r22.weapon_rarity = 3
		lp_r22.rune_id = "shield_ward"
		lp_r22.shards = 340
		lp_r22.sync_inventory_now()
		var stand_r: Vector3 = rel0.global_position + Vector3(-4.2, 0.0, 4.4)
		stand_r.y = TerrainMath.get_height(stand_r.x, stand_r.z) + 0.25
		lp_r22.global_position = stand_r
		var target_r: Vector3 = rel0.global_position + Vector3(0.4, 0.9, -0.4)
		var to_r: Vector3 = target_r - stand_r
		lp_r22._cam_yaw = atan2(-to_r.x, -to_r.z)
		lp_r22._cam_pitch = -0.08
		lp_r22._visual_yaw = lp_r22._cam_yaw + PI * 0.88
		gw_r22._spawn_ping_local(lp_r22.team_id, rel0.global_position + Vector3(5.2, 0.0, -4.6), "Hero")
		gw_r22._update_active_pings(0.05)
		lp_r22.try_inspect_weapon()
		gw_r22.hud.refresh_player_stats(lp_r22)
		gw_r22.hud.refresh_world_status()
	for _f31b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("31_secret_relic_ping_inspect.png"))
	print("SAVED GALLERY SHOT: 31_secret_relic_ping_inspect.png")
	gw_r22.queue_free()

	# 33: Live Runic Arcane Teleport Waystone + Fluttering Sakura Petals + Prism Crystal Butterfly Wings Heroine
	GameConfig.time_of_day = "twilight"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "sakura_empress"
	GameConfig.selected_back_acc = "butterfly_wings"
	GameConfig.selected_headgear = "elven_crown"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r23 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r23)
	for _f33a in range(6):
		await tree.process_frame
	var lp_r23: PlayerController = gw_r23.local_player as PlayerController
	var tp_demo: TeleporterPad = gw_r23.world_builder.teleporters[0] as TeleporterPad if not gw_r23.world_builder.teleporters.is_empty() else null
	if lp_r23 != null and tp_demo != null:
		lp_r23.weapon_rarity = 3
		lp_r23.rune_id = "frost_nova"
		lp_r23.shards = 360
		lp_r23.sync_inventory_now()
		var stand_tp: Vector3 = tp_demo.global_position + Vector3(-4.3, 0.0, 5.2)
		stand_tp.y = TerrainMath.get_height(stand_tp.x, stand_tp.z) + 0.25
		lp_r23.global_position = stand_tp
		var target_tp: Vector3 = tp_demo.global_position + Vector3(0.6, 1.7, -0.3)
		var to_tp: Vector3 = target_tp - stand_tp
		lp_r23._cam_yaw = atan2(-to_tp.x, -to_tp.z)
		lp_r23._cam_pitch = 0.01
		lp_r23._visual_yaw = lp_r23._cam_yaw + PI * 0.84
		gw_r23.spawn_aoe_ring(tp_demo.global_position + Vector3(0.0, 0.45, 0.0), Color(0.74, 0.34, 1.0), 4.2)
		gw_r23.spawn_vfx_burst(tp_demo.global_position + Vector3(0.0, 1.5, 0.0), Color(0.28, 0.94, 1.0), 1.8)
		gw_r23.hud.push_combat_popup("🌀 แท่นศิลาวาร์ปโบราณพร้อมใช้งาน ➜ Highland South!", Color(0.78, 0.56, 1.0))
		gw_r23.hud.refresh_player_stats(lp_r23)
		gw_r23.hud.refresh_world_status()
	for _f33b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("33_teleporter_sakura_forge_action.png"))
	print("SAVED GALLERY SHOT: 33_teleporter_sakura_forge_action.png")
	gw_r23.queue_free()

	# 35: Live Animated Fantasy Windmill Tower + Royal Adventurer Tent + Mythic Ascended Aura + Top-3 Live Kill Leaderboard HUD
	GameConfig.time_of_day = "morning"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "frost_queen"
	GameConfig.selected_back_acc = "butterfly_wings"
	GameConfig.selected_headgear = "frost_diadem"
	GameConfig.bot_count = 5
	NetworkManager.start_solo(5)
	var gw_r24 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r24)
	for _f35a in range(6):
		await tree.process_frame
	var lp_r24: PlayerController = gw_r24.local_player as PlayerController
	var tent0 := gw_r24.world_builder.find_child("AdventurerTent_0", true, false) as Node3D
	var mill0 := gw_r24.world_builder.find_child("WindmillTower_0", true, false) as Node3D
	if lp_r24 != null and tent0 != null and mill0 != null:
		lp_r24.weapon_rarity = 3
		lp_r24.ability_rarity = 3
		lp_r24.rune_id = "shield_ward"
		lp_r24.shards = 410
		lp_r24.kills = 5
		if gw_r24.combatants.has(100):
			(gw_r24.combatants[100] as Combatant).kills = 3
		if gw_r24.combatants.has(101):
			(gw_r24.combatants[101] as Combatant).kills = 2
		lp_r24.sync_inventory_now()
		var stand_m24: Vector3 = tent0.global_position + Vector3(-5.8, 0.0, 5.2)
		stand_m24.y = TerrainMath.get_height(stand_m24.x, stand_m24.z) + 0.25
		lp_r24.global_position = stand_m24
		var target_m24: Vector3 = (tent0.global_position + mill0.global_position) * 0.5 + Vector3(0.0, 2.8, 0.0)
		var to_m24: Vector3 = target_m24 - stand_m24
		lp_r24._cam_yaw = atan2(-to_m24.x, -to_m24.z)
		lp_r24._cam_pitch = 0.04
		lp_r24._visual_yaw = lp_r24._cam_yaw + PI * 0.85
		gw_r24.hud.refresh_player_stats(lp_r24)
		gw_r24.hud.refresh_world_status()
	for _f35b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("35_windmill_tent_ascended_leaderboard.png"))
	print("SAVED GALLERY SHOT: 35_windmill_tent_ascended_leaderboard.png")
	gw_r24.queue_free()

	# 37: Live Golden Sunset Coastal Sapphire Crystal Lighthouse (Rotating Beacon Beams!) + Mini Chicken Plush Pack + Power Surge Ready HUD
	GameConfig.time_of_day = "sunset"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "hunter"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "royal_azure"
	GameConfig.selected_back_acc = "chicken_backpack"
	GameConfig.selected_headgear = "phoenix_crown"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r25 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r25)
	for _f37a in range(6):
		await tree.process_frame
	var lp_r25: PlayerController = gw_r25.local_player as PlayerController
	var lh_node: Node3D = gw_r25.world_builder.lighthouse_node
	if lp_r25 != null and lh_node != null:
		lp_r25.weapon_rarity = 3
		lp_r25.rune_id = "phoenix_feather"
		lp_r25.shards = 320
		lp_r25.power_charge = Combatant.POWER_CHARGE_MAX
		lp_r25.sync_inventory_now()
		var stand_lh: Vector3 = lh_node.global_position + Vector3(12.5, 0.0, -10.5)
		stand_lh.y = TerrainMath.get_height(stand_lh.x, stand_lh.z) + 0.02
		lp_r25.global_position = stand_lh
		lp_r25.velocity = Vector3.ZERO
		if gw_r25.world_builder._lighthouse_beacon != null:
			gw_r25.world_builder._lighthouse_beacon.rotation_degrees.y = -72.0
		var target_lh: Vector3 = lh_node.global_position + Vector3(0.0, 5.4, 0.0)
		var to_lh: Vector3 = target_lh - stand_lh
		lp_r25._cam_yaw = atan2(-to_lh.x, -to_lh.z)
		lp_r25._cam_pitch = 0.08
		lp_r25._visual_yaw = lp_r25._cam_yaw + PI
		gw_r25.hud.push_combat_popup("⚡ POWER SHOT พร้อมยิง! (+35% DMG)", Color(1.0, 0.90, 0.28))
		gw_r25.hud.refresh_player_stats(lp_r25)
		gw_r25.hud.refresh_world_status()
	for _f37b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("37_coastal_lighthouse_sunset_power_shot.png"))
	print("SAVED GALLERY SHOT: 37_coastal_lighthouse_sunset_power_shot.png")

	# 38: Live Crown Forge Twin Ancient Stone Dragon Guardians Entrance + Phoenix Crown Heroine
	if lp_r25 != null:
		var stand_dg := Vector3(0.0, TerrainMath.get_height(0.0, 29.5) + 0.02, 29.5)
		lp_r25.global_position = stand_dg
		lp_r25.velocity = Vector3.ZERO
		var target_dg := Vector3(0.0, TerrainMath.get_height(0.0, 18.0) + 2.0, 18.0)
		var to_dg := target_dg - stand_dg
		lp_r25._cam_yaw = atan2(-to_dg.x, -to_dg.z)
		lp_r25._cam_pitch = 0.02
		lp_r25._visual_yaw = lp_r25._cam_yaw + PI
		gw_r25.hud.refresh_world_status()
	for _f38 in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("38_crown_dragon_guardians_plaza.png"))
	print("SAVED GALLERY SHOT: 38_crown_dragon_guardians_plaza.png")
	gw_r25.queue_free()

	# 40: Live Morning Coastal Wooden Harbor Pier + Bobbing Royal Sailboat + Dual-Katana Heroine + Rapid Double Kill Combo Banner & Upgraded Compass/Minimap
	GameConfig.time_of_day = "morning"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "assassin"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "crimson_valkyrie"
	GameConfig.selected_back_acc = "dual_katana"
	GameConfig.selected_headgear = "phoenix_crown"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r26 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r26)
	for _f40a in range(6):
		await tree.process_frame
	var lp_r26: PlayerController = gw_r26.local_player as PlayerController
	var pier_nd: Node3D = gw_r26.world_builder.harbor_pier_node
	var boat_nd: Node3D = gw_r26.world_builder.harbor_boat_node
	if lp_r26 != null and pier_nd != null and boat_nd != null:
		lp_r26.weapon_rarity = 3
		lp_r26.rune_id = "shield_ward"
		lp_r26.shards = 440
		lp_r26.kills = 2
		lp_r26.sync_inventory_now()
		# Stand hero gracefully right on the wooden harbor pier facing the bobbing sailboat & sparkling sea!
		var pier_fwd := -pier_nd.global_transform.basis.z
		var stand_p40: Vector3 = pier_nd.global_position + pier_fwd * 2.2 + Vector3(0.0, 0.10, 0.0)
		lp_r26.global_position = stand_p40
		lp_r26.velocity = Vector3.ZERO
		var target_p40: Vector3 = boat_nd.global_position + Vector3(0.0, 2.2, 0.0)
		var to_p40: Vector3 = target_p40 - stand_p40
		lp_r26._cam_yaw = atan2(-to_p40.x, -to_p40.z)
		lp_r26._cam_pitch = 0.02
		lp_r26._visual_yaw = lp_r26._cam_yaw + PI
		gw_r26.hud.show_multi_kill_banner(2, lp_r26.display_name)
		gw_r26.hud.refresh_player_stats(lp_r26)
		gw_r26.hud.refresh_world_status()
	for _f40b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("40_coastal_harbor_pier_boat_combo.png"))
	print("SAVED GALLERY SHOT: 40_coastal_harbor_pier_boat_combo.png")
	gw_r26.queue_free()

	# 42: Live Twilight World Boss Showdown at Ancient Titan Altar + World Boss Health Bar & 3-Card Perk Draft HUD
	GameConfig.time_of_day = "twilight"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "warrior"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "royal_azure"
	GameConfig.selected_back_acc = "aurora_wings"
	GameConfig.selected_headgear = "valkyrie_circlet"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r27 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r27)
	for _f42a in range(6):
		await tree.process_frame
	var lp_r27: PlayerController = gw_r27.local_player as PlayerController
	var wb_nd: WorldBoss = gw_r27.world_boss
	if lp_r27 != null and wb_nd != null:
		lp_r27.weapon_rarity = 3
		lp_r27.rune_id = "shield_ward"
		lp_r27.shards = 380
		lp_r27.perk_points = 1
		lp_r27.perk_choices = ["vampiric_edge", "swift_wind", "crit_mastery"]
		lp_r27.sync_inventory_now()
		var stand_wb: Vector3 = wb_nd.global_position + Vector3(-7.4, 0.0, 9.6)
		stand_wb.y = TerrainMath.get_height(stand_wb.x, stand_wb.z) + 0.02
		lp_r27.global_position = stand_wb
		lp_r27.velocity = Vector3.ZERO
		var target_wb: Vector3 = wb_nd.global_position + Vector3(-1.4, 2.7, 0.0)
		var to_wb: Vector3 = target_wb - stand_wb
		lp_r27._cam_yaw = atan2(-to_wb.x, -to_wb.z)
		lp_r27._cam_pitch = 0.05
		lp_r27._visual_yaw = lp_r27._cam_yaw + PI * 0.78
		wb_nd.hp = 3150.0
		gw_r27.hud.show_boss_bar_forced = true
		gw_r27.spawn_aoe_ring(wb_nd.global_position + Vector3(0.0, 0.3, 0.0), Color(0.76, 0.30, 1.0), 5.6)
		gw_r27.hud.refresh_player_stats(lp_r27)
		gw_r27.hud.refresh_world_status()
	for _f42b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("42_world_boss_titan_battle_hud.png"))
	print("SAVED GALLERY SHOT: 42_world_boss_titan_battle_hud.png")
	gw_r27.queue_free()

	# 43: Live Morning Crown Forge Grand Royal Clock & Bell Tower + Medieval Market Stall + Aurora Wings Heroine with Active Perks
	GameConfig.time_of_day = "morning"
	NetworkManager.start_solo(4)
	var gw_r27m := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r27m)
	for _f43a in range(6):
		await tree.process_frame
	var lp_r27m: PlayerController = gw_r27m.local_player as PlayerController
	var ct_nd: Node3D = gw_r27m.world_builder.clock_tower_node
	var mk_nd := gw_r27m.world_builder.find_child("MarketStall_0", true, false) as Node3D
	if lp_r27m != null and ct_nd != null and mk_nd != null:
		lp_r27m.weapon_rarity = 3
		lp_r27m.ability_rarity = 3
		lp_r27m.rune_id = "phoenix_feather"
		lp_r27m.shards = 510
		lp_r27m.active_perks = ["vampiric_edge", "swift_wind", "arcane_haste"]
		lp_r27m.sync_inventory_now()
		var stand_ct := Vector3(1.5, TerrainMath.get_height(1.5, 4.5) + 0.02, 4.5)
		lp_r27m.global_position = stand_ct
		lp_r27m.velocity = Vector3.ZERO
		var target_ct: Vector3 = (ct_nd.global_position + mk_nd.global_position) * 0.5 + Vector3(0.0, 3.6, 0.0)
		var to_ct: Vector3 = target_ct - stand_ct
		lp_r27m._cam_yaw = atan2(-to_ct.x, -to_ct.z)
		lp_r27m._cam_pitch = 0.06
		lp_r27m._visual_yaw = lp_r27m._cam_yaw + PI * 0.86
		gw_r27m.hud.refresh_player_stats(lp_r27m)
		gw_r27m.hud.refresh_world_status()
	for _f43b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("43_clock_tower_market_perks.png"))
	print("SAVED GALLERY SHOT: 43_clock_tower_market_perks.png")
	gw_r27m.queue_free()
	await tree.process_frame

	# 45: Live Twilight Starlight Observatory Gazebo + Crashing Starfall Meteor Event + Aurora Storm Wall + 6-Slice Emote Wheel
	GameConfig.time_of_day = "twilight"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "starlight_valkyrie"
	GameConfig.selected_back_acc = "phoenix_wings"
	GameConfig.selected_headgear = "royal_cat_ears"
	GameConfig.selected_mount_skin = "celestial_pegasus"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r28 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r28)
	for _f45a in range(6):
		await tree.process_frame
	var lp_r28: PlayerController = gw_r28.local_player as PlayerController
	var obs_nd := gw_r28.world_builder.find_child("StarlightObservatory_0", true, false) as Node3D
	if lp_r28 != null and obs_nd != null:
		lp_r28.weapon_rarity = 3
		lp_r28.rune_id = "frost_nova"
		lp_r28.shards = 420
		lp_r28.active_perks = ["phoenix_heart", "frost_rounds"]
		lp_r28.sync_inventory_now()
		var met_pos := obs_nd.global_position + Vector3(8.5, 0.0, 2.5)
		var met_nd: RealmEventNode = gw_r28.trigger_realm_event_authority("starfall_meteor", met_pos)
		var stand_45 := obs_nd.global_position + Vector3(-1.5, 0.0, 14.5)
		stand_45.y = TerrainMath.get_height(stand_45.x, stand_45.z) + 0.02
		lp_r28.global_position = stand_45
		lp_r28.velocity = Vector3.ZERO
		var mid_45 := (obs_nd.global_position + met_nd.global_position) * 0.5 + Vector3(0.0, 2.5, 0.0)
		var to_45 := mid_45 - stand_45
		lp_r28._cam_yaw = atan2(-to_45.x, -to_45.z)
		lp_r28._cam_pitch = 0.05
		lp_r28._visual_yaw = lp_r28._cam_yaw + PI * 0.85
		gw_r28.hud.open_emote_wheel()
		gw_r28.hud._emote_wheel.selected_index = 4
		gw_r28.hud._combat_popups.clear()
		gw_r28.hud.refresh_player_stats(lp_r28)
		gw_r28.hud.refresh_world_status()
	for _f45b in range(18):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("45_starfall_meteor_event_observatory.png"))
	print("SAVED GALLERY SHOT: 45_starfall_meteor_event_observatory.png")
	gw_r28.queue_free()
	await tree.process_frame

	# 46: Live Golden Sunset Winged Solar Pegasus Mount approaching Unlocking Cursed Golden Vault + Active Event Countdown HUD
	GameConfig.time_of_day = "sunset"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "warrior"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "autumn_monarch"
	GameConfig.selected_back_acc = "phoenix_wings"
	GameConfig.selected_headgear = "royal_cat_ears"
	GameConfig.selected_mount_skin = "golden_pegasus"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r28b := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r28b)
	for _f46a in range(6):
		await tree.process_frame
	var lp_r28b: PlayerController = gw_r28b.local_player as PlayerController
	if lp_r28b != null:
		lp_r28b.weapon_rarity = 3
		lp_r28b.rune_id = "phoenix_feather"
		lp_r28b.shards = 560
		lp_r28b.active_perks = ["phoenix_heart", "frost_rounds", "swift_wind"]
		lp_r28b.sync_inventory_now()
		lp_r28b.try_toggle_mount(true)
		var v_pos := Vector3(-34.0, TerrainMath.get_height(-34.0, 22.0), 22.0)
		var v_nd: RealmEventNode = gw_r28b.trigger_realm_event_authority("cursed_vault", v_pos)
		v_nd.start_vault_unlock(lp_r28b.entity_id)
		v_nd.unlock_time_left = 4.6
		var stand_46 := v_pos + Vector3(-5.8, 0.0, 7.6)
		stand_46.y = TerrainMath.get_height(stand_46.x, stand_46.z) + 0.02
		lp_r28b.global_position = stand_46
		lp_r28b.velocity = Vector3.ZERO
		var target_46 := v_pos + Vector3(-2.1, 1.55, 0.0)
		var to_46 := target_46 - stand_46
		lp_r28b._cam_yaw = atan2(-to_46.x, -to_46.z)
		lp_r28b._cam_pitch = 0.02
		lp_r28b._visual_yaw = lp_r28b._cam_yaw + PI * 0.72
		gw_r28b.hud._combat_popups.clear()
		gw_r28b.hud.refresh_player_stats(lp_r28b)
		gw_r28b.hud.refresh_world_status()
	for _f46b in range(22):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("46_cursed_vault_pegasus_sunset.png"))
	print("SAVED GALLERY SHOT: 46_cursed_vault_pegasus_sunset.png")
	gw_r28b.queue_free()
	GameConfig.selected_back_acc = "none"
	GameConfig.selected_headgear = "none"
	GameConfig.selected_mount_skin = "royal_chestnut"
	GameConfig.time_of_day = "morning"
	await tree.process_frame

	# 49: Live Twilight Dynamic Sky Aurora Ribbons + Fairytale Waterwheel Mill + Stone Arch Bridge + Active Royal Contract Pill!
	GameConfig.time_of_day = "twilight"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "moonlight_paladin"
	GameConfig.selected_back_acc = "starlight_mantle"
	GameConfig.selected_headgear = "sakura_tiara"
	GameConfig.selected_mount_skin = "moonlight_pegasus"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r29a := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r29a)
	for _f49a in range(6):
		await tree.process_frame
	var lp_r29a: PlayerController = gw_r29a.local_player as PlayerController
	if lp_r29a != null:
		lp_r29a.weapon_rarity = 3
		lp_r29a.shards = 420
		lp_r29a.sync_inventory_now()
		gw_r29a.advance_royal_contract(lp_r29a.entity_id, "loot_chests", 1.0)
		var stand_49 := Vector3(-13.5, TerrainMath.get_height(-13.5, -34.0) + 0.02, -34.0)
		lp_r29a.global_position = stand_49
		lp_r29a.velocity = Vector3.ZERO
		# Aim northwest across Stone Arch Bridge (-19,-45) toward Waterwheel Mill (-26,-54) and Twilight Aurora Sky Ribbons!
		var look_49 := Vector3(-23.0, TerrainMath.get_height(-26.0, -54.0) + 5.8, -51.0)
		var to_49 := look_49 - stand_49
		lp_r29a._cam_yaw = atan2(-to_49.x, -to_49.z)
		lp_r29a._cam_pitch = 0.12
		lp_r29a._visual_yaw = lp_r29a._cam_yaw + PI * 0.85
		gw_r29a.hud._combat_popups.clear()
		gw_r29a.hud.refresh_player_stats(lp_r29a)
		gw_r29a.hud.refresh_world_status()
	for _f49b in range(18):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("49_twilight_aurora_watermill_bridge_bounty.png"))
	print("SAVED GALLERY SHOT: 49_twilight_aurora_watermill_bridge_bounty.png")
	gw_r29a.queue_free()
	await tree.process_frame

	# 50: Live Morning Plaza Royal Bounty Contract Board + 3D Victory Trophy Pedestal + Directional Hit-Arc & Low-HP Combat Vignette!
	GameConfig.time_of_day = "morning"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "assassin"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "kitsune_shrine"
	GameConfig.selected_back_acc = "none"
	GameConfig.selected_headgear = "sakura_tiara"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r29b := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r29b)
	for _f50a in range(6):
		await tree.process_frame
	var lp_r29b: PlayerController = gw_r29b.local_player as PlayerController
	if lp_r29b != null:
		lp_r29b.weapon_rarity = 3
		lp_r29b.hp = 360.0
		lp_r29b.armor = 180.0
		lp_r29b.shards = 510
		lp_r29b.sync_inventory_now()
		var bb_pos := Vector3(-10.5, TerrainMath.get_height(-10.5, 11.5), 11.5)
		var stand_50 := bb_pos + Vector3(2.8, 0.0, 5.2)
		stand_50.y = TerrainMath.get_height(stand_50.x, stand_50.z) + 0.02
		lp_r29b.global_position = stand_50
		lp_r29b.velocity = Vector3.ZERO
		gw_r29b.spawn_victory_trophy_pedestal(bb_pos + Vector3(0.6, 0.0, 0.8))
		var look_50 := bb_pos + Vector3(0.5, 1.5, 0.0)
		var to_50 := look_50 - stand_50
		lp_r29b._cam_yaw = atan2(-to_50.x, -to_50.z)
		lp_r29b._cam_pitch = 0.03
		lp_r29b._visual_yaw = lp_r29b._cam_yaw + PI
		gw_r29b.advance_royal_contract(lp_r29b.entity_id, "loot_chests", 2.0)
		gw_r29b.hud.refresh_player_stats(lp_r29b)
		gw_r29b.hud.refresh_world_status()
	for _f50b in range(32):
		await tree.process_frame
	if lp_r29b != null:
		var sp50 := lp_r29b.global_position
		gw_r29b.hud.flash_damage_taken(sp50 + Vector3(12.0, 0.0, -4.0), 260.0, false)
		gw_r29b.hud.flash_damage_taken(sp50 + Vector3(-10.0, 0.0, -8.0), 190.0, false)
	for _f50c in range(4):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("50_r29_bounty_board_hit_arc_victory_trophy.png"))
	print("SAVED GALLERY SHOT: 50_r29_bounty_board_hit_arc_victory_trophy.png")
	gw_r29b.queue_free()
	await tree.process_frame

	# 54: Live Sunset Wishing Fountain, Sakura Garden Arch view, Ocean Specular Shimmer & Portable Sanctuary Campfire!
	GameConfig.time_of_day = "sunset"
	GameConfig.selected_gender = "female"
	GameConfig.selected_class = "mage"
	GameConfig.selected_outfit = "royal_heroine"
	GameConfig.selected_skin = "ocean_sovereign"
	GameConfig.selected_back_acc = "fairy_leaf_wings"
	GameConfig.selected_headgear = "royal_crystal_diadem"
	GameConfig.bot_count = 4
	NetworkManager.start_solo(4)
	var gw_r30 := (load("res://scenes/game_world.tscn") as PackedScene).instantiate()
	tree.root.add_child(gw_r30)
	for _f54a in range(6):
		await tree.process_frame
	var lp_r30: PlayerController = gw_r30.local_player as PlayerController
	if lp_r30 != null:
		lp_r30.weapon_rarity = 3
		lp_r30.shards = 280
		lp_r30.campfire_charges = 1
		lp_r30.campfire_cooldown = 0.0
		lp_r30.sync_inventory_now()
		var stand_54 := Vector3(-47.5, TerrainMath.get_height(-47.5, 29.0) + 0.02, 29.0)
		lp_r30.global_position = stand_54
		lp_r30.velocity = Vector3.ZERO
		var wf_pos := Vector3(-56.0, TerrainMath.get_height(-56.0, 26.0) + 1.5, 26.0)
		var to_wf := wf_pos - stand_54
		lp_r30._visual_yaw = atan2(to_wf.x, to_wf.z) - 0.42
		lp_r30.try_deploy_campfire()
		lp_r30._cam_yaw = atan2(-to_wf.x, -to_wf.z)
		lp_r30._cam_pitch = 0.05
		gw_r30.hud.refresh_player_stats(lp_r30)
		gw_r30.hud.refresh_world_status()
	for _f54b in range(10):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("54_r30_ocean_wishing_sakura_sunset.png"))
	print("SAVED GALLERY SHOT: 54_r30_ocean_wishing_sakura_sunset.png")

	# 55: End-of-Match Victory Card with Round 30 MVP Stat Badges & Trophy Pedestal!
	if lp_r30 != null:
		lp_r30.kills = 5
		lp_r30.assists = 2
		lp_r30.damage_dealt = 1940.0
		lp_r30.weapon_rarity = 3
		lp_r30.campfires_deployed = 1
		gw_r30.completed_contracts_count = 1
		gw_r30._show_match_over_local(lp_r30.team_id, lp_r30.display_name)
	for _f55 in range(6):
		await tree.process_frame
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
	tree.root.get_texture().get_image().save_png(OUT_DIR.path_join("55_r30_mvp_badges_victory_card.png"))
	print("SAVED GALLERY SHOT: 55_r30_mvp_badges_victory_card.png")
	gw_r30.queue_free()

	GameConfig.selected_back_acc = "none"
	GameConfig.selected_headgear = "none"
	GameConfig.selected_mount_skin = "royal_chestnut"
	GameConfig.time_of_day = "morning"
	await tree.process_frame


func _clear_children(n: Node) -> void:
	for ch in n.get_children():
		ch.queue_free()


func _play_clip(node: Node, names: Array, adv: float) -> void:
	var ap := node.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap == null:
		return
	for nm in names:
		if ap.has_animation(nm):
			ap.play(nm)
			ap.advance(adv)
			return
