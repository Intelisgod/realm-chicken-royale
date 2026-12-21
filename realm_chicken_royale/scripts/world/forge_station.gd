class_name ForgeStation
extends Node3D

signal craft_completed(forge_node: ForgeStation, craft_type: String, owner_id: int, owner_team: int)

const BLITZ_CRAFT_TIME_MULT: float = 0.60
const HOT_ZONE_CRAFT_TIME_MULT: float = 0.80
const MIN_CRAFT_SPEED_MULT: float = 0.60
const BELLOWS_STOKE_SHAVE_SEC: float = 2.0
const FIELD_ANVIL_COST_SHARDS: int = 85
const FIELD_ANVIL_TTL: float = 45.0
const STARFORGE_CRYSTAL_PATH := "res://assets/models/custom/ghibli_starforge_anvil_crystal.glb"

const CRAFT_RECIPES := {
	"weapon": {"name": "Legendary Class Weapon", "thai": "หลอมอาวุธระดับตำนาน", "cost": 80, "time": 10.0},
	"ability": {"name": "Legendary Ability Rune", "thai": "อัปเกรดสกิลระดับตำนาน", "cost": 55, "time": 8.0},
	"potions": {"name": "Potion Bundle (2 HP + 2 Armor)", "thai": "หลอมชุดยาฟื้นพลัง & เกราะ", "cost": 30, "time": 6.0},
	"resurrect": {"name": "Resurrect Partner", "thai": "ชุบชีวิตคู่หูกลับมาสู้ต่อ", "cost": 50, "time": 8.0},
	"starforge_awaken": {"name": "Starforged Mythic Awakening", "thai": "ปลุกพลังอาวุธดารา (Starforged)", "cost": 110, "time": 9.0, "requires_mythic": true},
	"rune_overclock": {"name": "Rune Overclock / Reroll", "thai": "โอเวอร์คล็อก / รีโรลรูน", "cost": 60, "time": 4.0, "repeatable_sink": true},
	"storm_ward_elixir": {"name": "Storm-Ward Elixir", "thai": "น้ำยาต้านพายุ & โล่เสริม", "cost": 55, "time": 4.0, "repeatable_sink": true},
	"scroll_ascension": {"name": "Scroll Ascension", "thai": "ยกระดับคัมภีร์ผสานพลัง", "cost": 90, "time": 5.0, "repeatable_sink": true},
	"scroll_flame": {"name": "Calcifer Flame Scroll", "thai": "คัมภีร์เพลิงคัลซิเฟอร์", "cost": 40, "time": 5.0, "scroll_id": "flame_scroll"},
	"scroll_river": {"name": "Haku River Ward Scroll", "thai": "คัมภีร์สายน้ำฮาคุ", "cost": 40, "time": 5.0, "scroll_id": "river_scroll"},
	"scroll_gale": {"name": "Totoro Gale Scroll", "thai": "คัมภีร์สายลมโทโทโร่", "cost": 40, "time": 5.0, "scroll_id": "gale_scroll"},
	"scroll_star": {"name": "Konpeito Starlight Scroll", "thai": "คัมภีร์ลูกกวาดดาว", "cost": 40, "time": 5.0, "scroll_id": "star_scroll"}
}

var forge_id: String = "crown_forge"
var forge_name: String = "Crown Forge"
var is_field_anvil: bool = false
var field_anvil_ttl: float = 0.0
var field_anvil_owner_id: int = 0
var _field_anvil_ring: MeshInstance3D = null
var _field_anvil_lbl: Label3D = null
var is_hot_zone_forge: bool = false:
	set(v):
		is_hot_zone_forge = v
		_refresh_hot_zone_visuals()

var is_forging: bool = false
var active_craft_type: String = ""
var active_owner_id: int = 0
var active_owner_team: int = 1
var craft_elapsed: float = 0.0
var craft_duration: float = 10.0
var bellows_stoked_this_craft: bool = false
var last_craft_was_stoked: bool = false
var _bellows_boost_timer: float = 0.0

var _altar_model: Node3D
var _forge_light: OmniLight3D
var _hearth_rune: MeshInstance3D
var _smoke_beacon: GPUParticles3D
var _idle_embers: GPUParticles3D
var _anvil_sparks: GPUParticles3D
var _forge_progress_ring: MeshInstance3D
var _forge_progress_lbl: Label3D
var _hot_zone_crown_ring: MeshInstance3D
var _hot_zone_lbl: Label3D
var _starforge_crystal: Node3D = null
var _starforge_light: OmniLight3D = null
var _hammer_sfx_accum: float = 0.0
var _fire_audio: AudioStreamPlayer3D
var _last_anvil_lbl_txt: String = ""
var _last_prog_lbl_txt: String = ""
var _label_dirty_skips: int = 0


func _ready() -> void:
	_build_visual()
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_refresh_localized_labels")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)


func _refresh_localized_labels() -> void:
	if is_instance_valid(_hot_zone_lbl):
		_hot_zone_lbl.text = GameConfig.tr_keyed("🔥 HOT ZONE GOLDEN FORGE (+20% Forge Speed • +35% Chest Shards)", "🔥 HOT ZONE GOLDEN FORGE (หลอมไว +20% • หีบ +35% Shards)")
	_last_prog_lbl_txt = ""
	_last_anvil_lbl_txt = ""


func _build_visual() -> void:
	var altar_path := "res://assets/models/custom/forge_anvil_altar.glb"
	if ResourceLoader.exists(altar_path):
		var ps: PackedScene = load(altar_path)
		if ps != null:
			_altar_model = ps.instantiate() as Node3D
			_altar_model.scale = Vector3.ONE * (0.68 if is_field_anvil else 0.85)
			add_child(_altar_model)

	if is_field_anvil:
		var fa_ring_m := TorusMesh.new()
		fa_ring_m.inner_radius = 1.15
		fa_ring_m.outer_radius = 1.32
		fa_ring_m.rings = 24
		fa_ring_m.ring_segments = 10
		var fa_ring_mat := StandardMaterial3D.new()
		fa_ring_mat.albedo_color = Color(0.36, 0.96, 1.0, 0.88)
		fa_ring_mat.emission_enabled = true
		fa_ring_mat.emission = Color(0.28, 0.90, 1.0)
		fa_ring_mat.emission_energy_multiplier = 2.4
		fa_ring_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		fa_ring_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		fa_ring_m.material = fa_ring_mat
		_field_anvil_ring = MeshInstance3D.new()
		_field_anvil_ring.name = "FieldAnvilGlowRing"
		_field_anvil_ring.mesh = fa_ring_m
		_field_anvil_ring.material_override = fa_ring_mat
		_field_anvil_ring.position = Vector3(0.0, 0.14, 0.0)
		_field_anvil_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_field_anvil_ring)

		_field_anvil_lbl = Label3D.new()
		_field_anvil_lbl.name = "FieldAnvilLabel"
		_field_anvil_lbl.text = "⚒️ Field Anvil (%ds)" % int(ceil(maxf(1.0, field_anvil_ttl)))
		_field_anvil_lbl.position = Vector3(0.0, 2.05, 0.0)
		_field_anvil_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_field_anvil_lbl.font_size = 24
		_field_anvil_lbl.pixel_size = 0.0052
		_field_anvil_lbl.outline_size = 8
		_field_anvil_lbl.modulate = Color(0.76, 0.98, 1.0)
		_field_anvil_lbl.outline_modulate = Color(0.06, 0.10, 0.14, 0.94)
		add_child(_field_anvil_lbl)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 1.6
	cyl.height = 1.8
	cs.shape = cyl
	cs.position = Vector3(0.0, 0.9, 0.0)
	sb.add_child(cs)
	add_child(sb)

	_forge_light = OmniLight3D.new()
	_forge_light.position = Vector3(0.0, 2.2, 0.0)
	_forge_light.light_color = Color(1.0, 0.48, 0.12)
	_forge_light.light_energy = 1.6
	_forge_light.omni_range = 12.0
	add_child(_forge_light)

	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var hp := PlaneMesh.new()
		hp.size = Vector2(5.4, 5.4)
		var rmat := ShaderMaterial.new()
		rmat.shader = load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		rmat.set_shader_parameter("mode", 0)
		rmat.set_shader_parameter("rune_color", Color(0.98, 0.68, 0.24, 0.78))
		rmat.set_shader_parameter("wash_color", Color(0.96, 0.46, 0.18, 0.22))
		rmat.set_shader_parameter("accent_color", Color(1.0, 0.94, 0.76, 1.0))
		rmat.set_shader_parameter("petal_count", 8.0)
		rmat.set_shader_parameter("spin_speed", 0.35)
		rmat.set_shader_parameter("alpha_fade", 0.62)
		rmat.set_shader_parameter("emission_boost", 1.35)
		_hearth_rune = MeshInstance3D.new()
		_hearth_rune.name = "ForgeHearthRune"
		_hearth_rune.mesh = hp
		_hearth_rune.material_override = rmat
		_hearth_rune.position = Vector3(0.0, 0.08, 0.0)
		_hearth_rune.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_hearth_rune)

	# Idle embers
	_idle_embers = _create_beacon_particles(false)
	add_child(_idle_embers)

	# Active 80m towering sky smoke beacon
	_smoke_beacon = _create_beacon_particles(true)
	_smoke_beacon.emitting = false
	add_child(_smoke_beacon)

	# Round 36: Active Forging Anvil Spark Shower, Rotating Golden Progress Halo & Floating 3D Progress Label!
	_anvil_sparks = GPUParticles3D.new()
	_anvil_sparks.name = "ForgeAnvilSparks"
	_anvil_sparks.position = Vector3(0.0, 1.38, 0.0)
	_anvil_sparks.amount = 28
	_anvil_sparks.lifetime = 0.72
	_anvil_sparks.emitting = false
	var sp_pmat := ParticleProcessMaterial.new()
	sp_pmat.direction = Vector3(0.0, 1.0, 0.0)
	sp_pmat.spread = 68.0
	sp_pmat.gravity = Vector3(0.0, -7.8, 0.0)
	sp_pmat.initial_velocity_min = 2.6
	sp_pmat.initial_velocity_max = 5.4
	sp_pmat.scale_min = 0.55
	sp_pmat.scale_max = 1.15
	_anvil_sparks.process_material = sp_pmat
	var sp_mesh := SphereMesh.new()
	sp_mesh.radius = 0.055
	sp_mesh.height = 0.11
	sp_mesh.radial_segments = 8
	sp_mesh.rings = 4
	var sp_mat := StandardMaterial3D.new()
	sp_mat.albedo_color = Color(1.0, 0.92, 0.45)
	sp_mat.emission_enabled = true
	sp_mat.emission = Color(1.0, 0.76, 0.24)
	sp_mat.emission_energy_multiplier = 3.4
	sp_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sp_mesh.material = sp_mat
	_anvil_sparks.draw_pass_1 = sp_mesh
	_anvil_sparks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_anvil_sparks)

	_forge_progress_ring = MeshInstance3D.new()
	_forge_progress_ring.name = "ForgeProgressRing"
	var pr_tor := TorusMesh.new()
	pr_tor.inner_radius = 1.28
	pr_tor.outer_radius = 1.44
	var pr_mat := StandardMaterial3D.new()
	pr_mat.albedo_color = Color(1.0, 0.86, 0.30, 0.88)
	pr_mat.emission_enabled = true
	pr_mat.emission = Color(1.0, 0.78, 0.22)
	pr_mat.emission_energy_multiplier = 2.6
	pr_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pr_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	pr_tor.material = pr_mat
	_forge_progress_ring.mesh = pr_tor
	_forge_progress_ring.position = Vector3(0.0, 1.15, 0.0)
	_forge_progress_ring.visible = false
	_forge_progress_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_forge_progress_ring)

	_forge_progress_lbl = Label3D.new()
	_forge_progress_lbl.name = "ForgeProgressLabel"
	_forge_progress_lbl.position = Vector3(0.0, 3.05, 0.0)
	_forge_progress_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_forge_progress_lbl.font_size = 38
	_forge_progress_lbl.outline_size = 10
	_forge_progress_lbl.modulate = Color(1.0, 0.92, 0.56)
	_forge_progress_lbl.outline_modulate = Color(0.14, 0.10, 0.06, 0.95)
	_forge_progress_lbl.visible = false
	add_child(_forge_progress_lbl)

	# Round 55: Hot-Zone Golden Forge floating halo crown & banner (shown only on the match's selected Hot-Zone Forge!)
	_hot_zone_crown_ring = MeshInstance3D.new()
	_hot_zone_crown_ring.name = "HotZoneForgeCrownRing"
	var hz_tor := TorusMesh.new()
	hz_tor.inner_radius = 1.62
	hz_tor.outer_radius = 1.84
	hz_tor.rings = 24
	hz_tor.ring_segments = 10
	var hz_mat := StandardMaterial3D.new()
	hz_mat.albedo_color = Color(1.0, 0.88, 0.28, 0.90)
	hz_mat.emission_enabled = true
	hz_mat.emission = Color(1.0, 0.80, 0.18)
	hz_mat.emission_energy_multiplier = 3.0
	hz_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	hz_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	hz_tor.material = hz_mat
	_hot_zone_crown_ring.mesh = hz_tor
	_hot_zone_crown_ring.position = Vector3(0.0, 2.55, 0.0)
	_hot_zone_crown_ring.visible = is_hot_zone_forge
	_hot_zone_crown_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_hot_zone_crown_ring)

	_hot_zone_lbl = Label3D.new()
	_hot_zone_lbl.name = "HotZoneForgeLabel"
	_hot_zone_lbl.text = GameConfig.tr_keyed("🔥 HOT ZONE GOLDEN FORGE (+20% Forge Speed • +35% Chest Shards)", "🔥 HOT ZONE GOLDEN FORGE (หลอมไว +20% • หีบ +35% Shards)")
	_hot_zone_lbl.position = Vector3(0.0, 4.15, 0.0)
	_hot_zone_lbl.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_hot_zone_lbl.font_size = 38
	_hot_zone_lbl.pixel_size = 0.0085
	_hot_zone_lbl.outline_size = 12
	_hot_zone_lbl.modulate = Color(1.0, 0.95, 0.72)
	_hot_zone_lbl.outline_modulate = Color(0.09, 0.06, 0.04, 0.94)
	_hot_zone_lbl.visible = is_hot_zone_forge
	add_child(_hot_zone_lbl)
	_refresh_hot_zone_visuals()

	# Round 60: Floating Starforged Mythic Ascension Crystal above anvil (hidden until "starforge_awaken" is forging!)
	_starforge_crystal = Node3D.new()
	_starforge_crystal.name = "StarforgeAnvilCrystal"
	_starforge_crystal.position = Vector3(0.0, 2.45, 0.0)
	_starforge_crystal.visible = false
	var loaded_sf_crystal: bool = false
	if ResourceLoader.exists(STARFORGE_CRYSTAL_PATH):
		var sf_ps: PackedScene = load(STARFORGE_CRYSTAL_PATH)
		if sf_ps != null:
			var sf_inst := sf_ps.instantiate() as Node3D
			if sf_inst != null:
				_starforge_crystal.add_child(sf_inst)
				loaded_sf_crystal = true
	if not loaded_sf_crystal:
		var sf_core_m := PrismMesh.new()
		sf_core_m.size = Vector3(0.54, 1.05, 0.54)
		var sf_core_mat := StandardMaterial3D.new()
		sf_core_mat.albedo_color = Color(0.54, 0.92, 1.0)
		sf_core_mat.emission_enabled = true
		sf_core_mat.emission = Color(0.46, 0.88, 1.0)
		sf_core_mat.emission_energy_multiplier = 2.6
		sf_core_mat.roughness = 0.16
		sf_core_m.material = sf_core_mat
		var sf_core_mi := MeshInstance3D.new()
		sf_core_mi.mesh = sf_core_m
		sf_core_mi.material_override = sf_core_mat
		sf_core_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_starforge_crystal.add_child(sf_core_mi)

		var sf_ring_m := TorusMesh.new()
		sf_ring_m.inner_radius = 0.62
		sf_ring_m.outer_radius = 0.72
		sf_ring_m.rings = 20
		sf_ring_m.ring_segments = 10
		var sf_ring_mat := StandardMaterial3D.new()
		sf_ring_mat.albedo_color = Color(1.0, 0.88, 0.36)
		sf_ring_mat.emission_enabled = true
		sf_ring_mat.emission = Color(1.0, 0.82, 0.28)
		sf_ring_mat.emission_energy_multiplier = 2.4
		sf_ring_mat.roughness = 0.24
		sf_ring_m.material = sf_ring_mat
		var sf_ring_mi := MeshInstance3D.new()
		sf_ring_mi.mesh = sf_ring_m
		sf_ring_mi.material_override = sf_ring_mat
		sf_ring_mi.rotation_degrees = Vector3(32.0, 0.0, 18.0)
		sf_ring_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_starforge_crystal.add_child(sf_ring_mi)
	add_child(_starforge_crystal)

	_starforge_light = OmniLight3D.new()
	_starforge_light.name = "StarforgeAwakenLight"
	_starforge_light.position = Vector3(0.0, 2.45, 0.0)
	_starforge_light.light_color = Color(0.66, 0.90, 1.0)
	_starforge_light.light_energy = 4.2
	_starforge_light.omni_range = 18.0
	_starforge_light.visible = false
	add_child(_starforge_light)

	# Spatial looping hearth fire crackle around the Forge altar
	_fire_audio = AudioStreamPlayer3D.new()
	_fire_audio.name = "ForgeFireAudio"
	_fire_audio.bus = "Ambient" if AudioServer.get_bus_index("Ambient") >= 0 else "Master"
	_fire_audio.position = Vector3(0.0, 1.5, 0.0)
	_fire_audio.max_distance = 28.0
	_fire_audio.unit_size = 4.2
	_fire_audio.volume_db = -12.0
	_fire_audio.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	var fire_stream := AudioManager.get_stream("ambient_forge_fire")
	if fire_stream != null:
		_fire_audio.stream = fire_stream
	add_child(_fire_audio)
	if DisplayServer.get_name() != "headless" and _fire_audio.stream != null:
		_fire_audio.play()


func _create_beacon_particles(is_tall_beacon: bool) -> GPUParticles3D:
	var gp := GPUParticles3D.new()
	gp.position = Vector3(0.0, 1.8, 0.0)
	gp.amount = 64 if is_tall_beacon else 18
	gp.lifetime = 5.5 if is_tall_beacon else 1.8
	gp.visibility_aabb = AABB(Vector3(-12, -2, -12), Vector3(24, 95, 24))

	var pmat := ParticleProcessMaterial.new()
	pmat.direction = Vector3(0, 1, 0)
	pmat.spread = 8.0 if is_tall_beacon else 22.0
	pmat.gravity = Vector3(0, 0.8, 0) if is_tall_beacon else Vector3(0, 1.4, 0)
	pmat.initial_velocity_min = 12.0 if is_tall_beacon else 1.8
	pmat.initial_velocity_max = 17.0 if is_tall_beacon else 3.2
	pmat.scale_min = 1.4 if is_tall_beacon else 0.16
	pmat.scale_max = 3.2 if is_tall_beacon else 0.34
	gp.process_material = pmat

	var mesh := SphereMesh.new()
	mesh.radius = 0.54 if is_tall_beacon else 0.15
	mesh.height = 1.08 if is_tall_beacon else 0.30
	mesh.radial_segments = 12
	mesh.rings = 8
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_vfx_puff.gdshader"):
		var smat := ShaderMaterial.new()
		smat.shader = load("res://shaders/ghibli_vfx_puff.gdshader") as Shader
		if is_tall_beacon:
			smat.set_shader_parameter("color_highlight", Color(1.0, 0.90, 0.62, 1.0))
			smat.set_shader_parameter("color_mid", Color(0.98, 0.56, 0.24, 0.86))
			smat.set_shader_parameter("color_shadow", Color(0.56, 0.34, 0.36, 0.86))
			smat.set_shader_parameter("rim_color", Color(1.0, 0.84, 0.46, 1.0))
			smat.set_shader_parameter("puff_displacement", 0.24)
			smat.set_shader_parameter("emission_boost", 1.30)
			smat.set_shader_parameter("dissolve", 0.14)
		else:
			smat.set_shader_parameter("color_highlight", Color(1.0, 0.96, 0.72, 1.0))
			smat.set_shader_parameter("color_mid", Color(1.0, 0.64, 0.22, 0.94))
			smat.set_shader_parameter("color_shadow", Color(0.84, 0.36, 0.16, 0.92))
			smat.set_shader_parameter("rim_color", Color(1.0, 0.90, 0.52, 1.0))
			smat.set_shader_parameter("puff_displacement", 0.16)
			smat.set_shader_parameter("emission_boost", 1.65)
			smat.set_shader_parameter("dissolve", 0.08)
		mesh.material = smat
	else:
		var smat := StandardMaterial3D.new()
		if is_tall_beacon:
			smat.albedo_color = Color(1.0, 0.46, 0.12, 0.72)
			smat.emission_enabled = true
			smat.emission = Color(1.0, 0.42, 0.08)
			smat.emission_energy_multiplier = 2.6
			smat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		else:
			smat.albedo_color = Color(1.0, 0.65, 0.18)
			smat.emission_enabled = true
			smat.emission = Color(1.0, 0.55, 0.12)
			smat.emission_energy_multiplier = 3.0
		smat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mesh.material = smat
	gp.draw_pass_1 = mesh
	gp.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return gp


func _refresh_hot_zone_visuals() -> void:
	if is_instance_valid(_hot_zone_crown_ring):
		_hot_zone_crown_ring.visible = is_hot_zone_forge
	if is_instance_valid(_hot_zone_lbl):
		_hot_zone_lbl.visible = is_hot_zone_forge
	if is_instance_valid(_forge_light):
		_forge_light.light_color = Color(1.0, 0.80, 0.22) if is_hot_zone_forge else Color(1.0, 0.48, 0.12)
		_forge_light.omni_range = 16.0 if is_hot_zone_forge else 12.0


static func can_actor_craft_recipe(craft_type: String, actor: Node) -> Dictionary:
	if not CRAFT_RECIPES.has(craft_type):
		return {"ok": false, "reason": GameConfig.tr_keyed("Recipe not found", "ไม่พบสูตรหลอมนี้")}
	if not is_instance_valid(actor):
		return {"ok": false, "reason": GameConfig.tr_keyed("Player not found", "ไม่พบผู้เล่น")}
	if craft_type == "weapon":
		var w_rar_chk: int = int(actor.get("weapon_rarity")) if ("weapon_rarity" in actor) else 0
		if w_rar_chk >= 3:
			return {"ok": false, "reason": GameConfig.tr_keyed("Weapon is already Legendary Tier 4!", "อาวุธถึงระดับตำนาน Tier 4 สูงสุดแล้ว!")}
	elif craft_type == "ability":
		var a_rar_chk: int = int(actor.get("ability_rarity")) if ("ability_rarity" in actor) else 0
		if a_rar_chk >= 3:
			return {"ok": false, "reason": GameConfig.tr_keyed("Abilities are already Legendary Tier 4!", "สกิลถึงระดับตำนาน Tier 4 สูงสุดแล้ว!")}
	elif craft_type == "starforge_awaken":
		var w_rar: int = int(actor.get("weapon_rarity")) if ("weapon_rarity" in actor) else 0
		if w_rar < 3:
			return {"ok": false, "reason": GameConfig.tr_keyed("Requires a Legendary Tier 4 weapon to awaken ★ Starforged!", "ต้องถืออาวุธตำนาน Tier 4 ก่อนปลุกพลัง ★ Starforged!")}
		var already_sf: bool = bool(actor.get("starforged_weapon")) if ("starforged_weapon" in actor) else false
		if already_sf:
			return {"ok": false, "reason": GameConfig.tr_keyed("Weapon is already ★ STARFORGED!", "อาวุธของคุณปลุกพลังระดับ ★ STARFORGED แล้ว!")}
	elif craft_type == "scroll_ascension":
		var sc_lv: int = int(actor.get("scroll_ascension_level")) if ("scroll_ascension_level" in actor) else 0
		if sc_lv >= 3:
			return {"ok": false, "reason": GameConfig.tr_keyed("Spirit Scroll is already max level (Lv.3 ★)!", "คัมภีร์วิญญาณยกระดับสูงสุดแล้ว (Lv.3 ★)!")}
	return {"ok": true, "reason": ""}


static func get_effective_craft_duration(base_time: float, crafter: Node = null, hot_zone: bool = false) -> float:
	var dur := (base_time * BLITZ_CRAFT_TIME_MULT) if GameConfig.match_pace == "blitz" else GameConfig.get_forge_craft_time(base_time)
	var speed_mult := 1.0
	if is_instance_valid(crafter) and crafter.has_method("get_forge_speed_mult"):
		speed_mult *= clampf(float(crafter.call("get_forge_speed_mult")), 0.4, 2.0)
	if hot_zone:
		speed_mult *= HOT_ZONE_CRAFT_TIME_MULT
	speed_mult = maxf(MIN_CRAFT_SPEED_MULT, speed_mult)
	return dur * speed_mult * GameConfig.get_realm_modifier_float("forge_time_mult", 1.0)


func get_craft_duration_for(base_time: float, crafter: Node = null) -> float:
	return get_effective_craft_duration(base_time, crafter, is_hot_zone_forge)


func _resolve_crafter(owner_id: int, crafter: Node = null) -> Node:
	if is_instance_valid(crafter):
		return crafter
	var cur: Node = get_parent()
	while cur != null:
		if "combatants" in cur:
			var c_dict: Variant = cur.get("combatants")
			if c_dict is Dictionary and c_dict.has(owner_id):
				var found: Variant = c_dict[owner_id]
				if found is Node and is_instance_valid(found):
					return found as Node
		cur = cur.get_parent()
	return null


func begin_craft(craft_type: String, owner_id: int, owner_team: int, crafter: Node = null) -> void:
	if is_forging or not CRAFT_RECIPES.has(craft_type):
		return
	var rec: Dictionary = CRAFT_RECIPES[craft_type]
	var resolved_crafter := _resolve_crafter(owner_id, crafter)
	is_forging = true
	active_craft_type = craft_type
	active_owner_id = owner_id
	active_owner_team = owner_team
	craft_elapsed = 0.0
	bellows_stoked_this_craft = false
	last_craft_was_stoked = false
	_bellows_boost_timer = 0.0
	craft_duration = get_effective_craft_duration(float(rec["time"]), resolved_crafter, is_hot_zone_forge)
	AudioManager.play_sfx_3d("smithy_anvil_hammer", global_position + Vector3(0.0, 1.2, 0.0), -4.5)
	_hammer_sfx_accum = 0.45
	var is_starforge := (craft_type == "starforge_awaken")
	if _smoke_beacon != null:
		_smoke_beacon.position.y = 4.65 if is_starforge else 1.8
		_smoke_beacon.emitting = true
	if _anvil_sparks != null:
		_anvil_sparks.speed_scale = 1.0
		_anvil_sparks.emitting = true
	if _forge_progress_ring != null:
		_forge_progress_ring.visible = true
		_forge_progress_ring.position.y = 1.05
	if _forge_progress_lbl != null:
		_forge_progress_lbl.position.y = 3.65 if is_starforge else 3.05
		_forge_progress_lbl.visible = true
		_forge_progress_lbl.text = GameConfig.tr_keyed("✨ Awakening Starforged... 0%", "✨ ปลุกพลังอาวุธดารา... 0%") if is_starforge else GameConfig.tr_keyed("🔥 Forging... 0%", "🔥 กำลังหลอม... 0%")
	if is_instance_valid(_starforge_crystal):
		_starforge_crystal.visible = is_starforge
		_starforge_crystal.position.y = 2.45
	if is_instance_valid(_starforge_light):
		_starforge_light.visible = is_starforge
	if _hearth_rune != null and _hearth_rune.material_override is ShaderMaterial:
		var rmat := _hearth_rune.material_override as ShaderMaterial
		if is_starforge:
			rmat.set_shader_parameter("rune_color", Color(0.52, 0.92, 1.0, 0.96))
			rmat.set_shader_parameter("wash_color", Color(1.0, 0.86, 0.34, 0.34))
		else:
			rmat.set_shader_parameter("rune_color", Color(0.98, 0.68, 0.24, 0.78))
			rmat.set_shader_parameter("wash_color", Color(0.96, 0.46, 0.18, 0.22))
		rmat.set_shader_parameter("alpha_fade", 0.96)
		rmat.set_shader_parameter("spin_speed", 1.35 if is_starforge else 1.15)
		rmat.set_shader_parameter("emission_boost", 2.15 if is_starforge else 1.85)
	if _fire_audio != null:
		_fire_audio.volume_db = -5.0
		_fire_audio.pitch_scale = 1.18
	AudioManager.play_sfx_3d("forge_start", global_position)


func _process(delta: float) -> void:
	var vp_f := get_viewport() if is_inside_tree() else null
	var cam_f := vp_f.get_camera_3d() if vp_f != null else null
	var within_anim_range: bool = (cam_f == null) or (global_position.distance_squared_to(cam_f.global_position) <= 95.0 * 95.0)
	if is_field_anvil:
		if within_anim_range and is_instance_valid(_field_anvil_ring):
			_field_anvil_ring.rotate_y(delta * 1.2)
		if not is_forging:
			field_anvil_ttl = maxf(0.0, field_anvil_ttl - delta)
			if is_instance_valid(_field_anvil_lbl):
				var next_fa_txt := "⚒️ Field Anvil (%ds)" % int(ceil(field_anvil_ttl))
				if next_fa_txt != _last_anvil_lbl_txt:
					_last_anvil_lbl_txt = next_fa_txt
					_field_anvil_lbl.text = next_fa_txt
				else:
					_label_dirty_skips += 1
			if field_anvil_ttl <= 0.0:
				queue_free()
				return
		elif is_instance_valid(_field_anvil_lbl):
			var next_fa_busy := GameConfig.tr_keyed("⚒️ Field Anvil (Forging...)", "⚒️ Field Anvil (กำลังหลอม...)")
			if next_fa_busy != _last_anvil_lbl_txt:
				_last_anvil_lbl_txt = next_fa_busy
				_field_anvil_lbl.text = next_fa_busy
			else:
				_label_dirty_skips += 1
	if within_anim_range and is_hot_zone_forge and is_instance_valid(_hot_zone_crown_ring) and _hot_zone_crown_ring.visible:
		_hot_zone_crown_ring.rotate_y(delta * 1.45)
		_hot_zone_crown_ring.position.y = 2.55 + sin(Time.get_ticks_msec() * 0.0035) * 0.14
	if not is_forging:
		if is_instance_valid(_starforge_crystal) and _starforge_crystal.visible:
			_starforge_crystal.visible = false
		if is_instance_valid(_starforge_light) and _starforge_light.visible:
			_starforge_light.visible = false
		if within_anim_range and _forge_light != null and _forge_light.visible:
			var base_e := 2.2 if is_hot_zone_forge else 1.4
			_forge_light.light_energy = base_e + sin(Time.get_ticks_msec() * 0.004) * 0.25
		return

	craft_elapsed += delta
	if _bellows_boost_timer > 0.0:
		_bellows_boost_timer = maxf(0.0, _bellows_boost_timer - delta)
		if _bellows_boost_timer <= 0.0 and _anvil_sparks != null:
			_anvil_sparks.speed_scale = 1.0
	var prog := get_progress()
	var is_starforge_now := (active_craft_type == "starforge_awaken")
	if is_instance_valid(_starforge_crystal):
		_starforge_crystal.visible = is_starforge_now
		if is_starforge_now:
			_starforge_crystal.rotate_y(delta * 2.1)
			_starforge_crystal.position.y = 2.45 + sin(Time.get_ticks_msec() * 0.0045) * 0.16
	if is_instance_valid(_starforge_light):
		_starforge_light.visible = is_starforge_now
		if is_starforge_now:
			var sf_t := 0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.006)
			_starforge_light.light_color = Color(1.0, 0.88, 0.38).lerp(Color(0.42, 0.90, 1.0), sf_t)
			_starforge_light.light_energy = 3.8 + 1.4 * sf_t
	if _forge_light != null:
		var stoke_boost := 3.2 * (_bellows_boost_timer / 0.90) if _bellows_boost_timer > 0.0 else 0.0
		_forge_light.light_energy = 4.2 + sin(Time.get_ticks_msec() * 0.015) * 1.4 + stoke_boost
	if _forge_progress_ring != null and _forge_progress_ring.visible:
		_forge_progress_ring.rotate_y(delta * (1.8 + prog * 2.4))
		_forge_progress_ring.position.y = lerpf(1.05, 2.35, prog)
		var ring_sc := lerpf(0.85, 1.18, prog)
		_forge_progress_ring.scale = Vector3(ring_sc, 1.0, ring_sc)
	if _forge_progress_lbl != null and _forge_progress_lbl.visible:
		var icon_p := "✨" if is_starforge_now else "🔥"
		var rec_p: Dictionary = CRAFT_RECIPES.get(active_craft_type, {})
		var rec_p_nm: String = GameConfig.tr_keyed(String(rec_p.get("name", "Forging")), String(rec_p.get("thai", "กำลังหลอม")))
		var next_pr_txt := "%s %s • %d%%" % [icon_p, rec_p_nm, int(round(prog * 100.0))]
		if next_pr_txt != _last_prog_lbl_txt:
			_last_prog_lbl_txt = next_pr_txt
			_forge_progress_lbl.text = next_pr_txt
		else:
			_label_dirty_skips += 1
	_hammer_sfx_accum -= delta
	if _hammer_sfx_accum <= 0.0:
		_hammer_sfx_accum = 1.15
		AudioManager.play_sfx_3d("forge_hammer_clink", global_position + Vector3(0.0, 1.3, 0.0), -4.5)

	var is_host := (not NetworkManager.is_networked) or multiplayer.is_server()
	if is_host and craft_elapsed >= craft_duration:
		var finished_type := active_craft_type
		var owner_id := active_owner_id
		var owner_team := active_owner_team
		last_craft_was_stoked = bellows_stoked_this_craft
		finish_craft_visuals()
		emit_signal("craft_completed", self, finished_type, owner_id, owner_team)


func finish_craft_visuals() -> void:
	is_forging = false
	active_craft_type = ""
	craft_elapsed = 0.0
	bellows_stoked_this_craft = false
	_bellows_boost_timer = 0.0
	if _smoke_beacon != null:
		_smoke_beacon.emitting = false
		_smoke_beacon.position.y = 1.8
	if _anvil_sparks != null:
		_anvil_sparks.speed_scale = 1.0
		_anvil_sparks.emitting = false
	if _forge_progress_ring != null:
		_forge_progress_ring.visible = false
	if _forge_progress_lbl != null:
		_forge_progress_lbl.visible = false
		_forge_progress_lbl.position.y = 3.05
	if is_instance_valid(_starforge_crystal):
		_starforge_crystal.visible = false
		_starforge_crystal.position.y = 2.45
	if is_instance_valid(_starforge_light):
		_starforge_light.visible = false
	if _hearth_rune != null and _hearth_rune.material_override is ShaderMaterial:
		var rmat := _hearth_rune.material_override as ShaderMaterial
		rmat.set_shader_parameter("rune_color", Color(0.98, 0.68, 0.24, 0.78))
		rmat.set_shader_parameter("wash_color", Color(0.96, 0.46, 0.18, 0.22))
		rmat.set_shader_parameter("alpha_fade", 0.62)
		rmat.set_shader_parameter("spin_speed", 0.35)
		rmat.set_shader_parameter("emission_boost", 1.35)
	if _fire_audio != null:
		_fire_audio.volume_db = -12.0
		_fire_audio.pitch_scale = 1.0
	AudioManager.play_sfx_3d("forge_complete", global_position)


func can_stoke_bellows(actor_id: int, actor_team: int = -1) -> bool:
	if not is_forging or bellows_stoked_this_craft:
		return false
	var is_owner := (active_owner_id == actor_id or actor_id == -1)
	var is_same_team := (actor_team >= 0 and active_owner_team >= 0 and active_owner_team == actor_team)
	if not is_owner and not is_same_team:
		return false
	return (craft_duration - craft_elapsed) > 0.6


func play_bellows_stoke_fx() -> void:
	_bellows_boost_timer = 0.90
	if _anvil_sparks != null:
		_anvil_sparks.speed_scale = 2.35
		_anvil_sparks.emitting = true
	if _forge_light != null:
		_forge_light.light_energy = 7.4
	AudioManager.play_sfx_3d("forge_stoke_bellows", global_position, -2.0)


func try_stoke_bellows(actor_id: int, actor_team: int = -1) -> Dictionary:
	if not can_stoke_bellows(actor_id, actor_team):
		return {
			"ok": false,
			"shaved_sec": 0.0,
			"remaining_sec": maxf(0.0, craft_duration - craft_elapsed)
		}
	bellows_stoked_this_craft = true
	craft_elapsed = minf(craft_duration - 0.15, craft_elapsed + BELLOWS_STOKE_SHAVE_SEC)
	play_bellows_stoke_fx()
	return {
		"ok": true,
		"shaved_sec": BELLOWS_STOKE_SHAVE_SEC,
		"remaining_sec": maxf(0.0, craft_duration - craft_elapsed)
	}


func get_progress() -> float:
	if not is_forging or craft_duration <= 0.01:
		return 0.0
	return clampf(craft_elapsed / craft_duration, 0.0, 1.0)


func get_prompt_text() -> String:
	if is_forging:
		var pct := int(get_progress() * 100.0)
		var rec_d: Dictionary = CRAFT_RECIPES.get(active_craft_type, {})
		var rec_nm: String = GameConfig.tr_keyed(String(rec_d.get("name", "")), String(rec_d.get("thai", "")))
		return GameConfig.tr_keyed("Forging %s... (%d%%)", "กำลังหลอม %s... (%d%%)") % [rec_nm, pct]
	if is_field_anvil:
		return GameConfig.tr_keyed("[{interact}] Use Field Anvil ⚒️ %s (%ds)", "[{interact}] ใช้ทั่งหลอมพกพา ⚒️ %s (%ds)") % [forge_name, int(ceil(maxf(1.0, field_anvil_ttl)))]
	if is_hot_zone_forge:
		return GameConfig.tr_keyed("[{interact}] Use Golden Forge 🔥 %s (+20%% Faster)", "[{interact}] ใช้เตาหลอมทองคำ 🔥 %s (หลอมไว +20%%)") % forge_name
	return GameConfig.tr_keyed("[{interact}] Use Forge %s", "[{interact}] ใช้เตาหลอม %s") % forge_name
