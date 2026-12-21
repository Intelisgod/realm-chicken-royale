class_name RealmEventNode
extends Node3D

var event_id: int = 0
var event_type: String = "starfall_meteor" # "starfall_meteor" or "cursed_vault"
var is_claimed: bool = false
var is_unlocking: bool = false
var unlock_duration: float = 8.0
var unlock_time_left: float = 8.0
var unlocker_id: int = 0

var _spin_node: Node3D = null
var _beam_mesh: MeshInstance3D = null
var _ring_mesh: MeshInstance3D = null
var _label_3d: Label3D = null
var _light: OmniLight3D = null


func _ready() -> void:
	var is_vault := (event_type == "cursed_vault")
	var glb_path := "res://assets/models/custom/cursed_golden_vault.glb" if is_vault else "res://assets/models/custom/starfall_meteor_core.glb"
	if ResourceLoader.exists(glb_path):
		var ps: PackedScene = load(glb_path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			add_child(inst)
			_spin_node = inst.find_child("VaultSeal" if is_vault else "StarRing", true, false) as Node3D

	# Solid carved-stone plinth skirt below ground so event props stay flush on hills
	var skirt := MeshInstance3D.new()
	var scyl := CylinderMesh.new()
	scyl.top_radius = 1.68 if is_vault else 1.25
	scyl.bottom_radius = 2.05 if is_vault else 1.55
	scyl.height = 1.1
	scyl.radial_segments = 12
	var smat := StandardMaterial3D.new()
	smat.albedo_color = Color(0.34, 0.31, 0.36) if is_vault else Color(0.32, 0.36, 0.40)
	smat.roughness = 0.84
	scyl.material = smat
	skirt.mesh = scyl
	skirt.position = Vector3(0.0, -0.52, 0.0)
	add_child(skirt)

	var sb := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var csh := CylinderShape3D.new()
	csh.radius = 1.35 if is_vault else 1.05
	csh.height = 2.4
	cs.shape = csh
	cs.position = Vector3(0.0, 1.2, 0.0)
	sb.add_child(cs)
	add_child(sb)

	var main_col := Color(0.98, 0.78, 0.28) if is_vault else Color(0.34, 0.88, 0.98)
	# Tall Ghibli starlight lantern sky beacon visible across the island!
	_beam_mesh = MeshInstance3D.new()
	_beam_mesh.name = "EventSkyBeam"
	var bm := CylinderMesh.new()
	bm.top_radius = 0.28
	bm.bottom_radius = 0.56
	bm.height = 58.0
	bm.radial_segments = 18
	bm.cap_top = false
	bm.cap_bottom = false
	_beam_mesh.mesh = bm
	_beam_mesh.position = Vector3(0.0, 29.0, 0.0)
	_beam_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Ground painterly Ghibli floral event seal
	_ring_mesh = MeshInstance3D.new()
	_ring_mesh.name = "EventGroundRing"
	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var sh := load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		var bmat := ShaderMaterial.new()
		bmat.shader = sh
		bmat.set_shader_parameter("mode", 2)
		bmat.set_shader_parameter("rune_color", main_col.lerp(Color(1.0, 0.96, 0.84), 0.25))
		bmat.set_shader_parameter("wash_color", Color(main_col.r, main_col.g, main_col.b, 0.30))
		bmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
		bmat.set_shader_parameter("spin_speed", 0.70)
		bmat.set_shader_parameter("emission_boost", 1.65)
		_beam_mesh.material_override = bmat

		var pl := PlaneMesh.new()
		pl.size = Vector2(5.6 if is_vault else 4.7, 5.6 if is_vault else 4.7)
		var rmat := ShaderMaterial.new()
		rmat.shader = sh
		rmat.set_shader_parameter("mode", 0)
		rmat.set_shader_parameter("rune_color", Color(main_col.r, main_col.g, main_col.b, 0.94))
		rmat.set_shader_parameter("wash_color", Color(main_col.r, main_col.g, main_col.b, 0.32))
		rmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
		rmat.set_shader_parameter("petal_count", 10.0 if is_vault else 8.0)
		rmat.set_shader_parameter("spin_speed", 0.65)
		rmat.set_shader_parameter("emission_boost", 1.55)
		_ring_mesh.mesh = pl
		_ring_mesh.material_override = rmat
	else:
		var bmat := StandardMaterial3D.new()
		bmat.albedo_color = Color(main_col.r, main_col.g, main_col.b, 0.24)
		bmat.emission_enabled = true
		bmat.emission = main_col
		bmat.emission_energy_multiplier = 2.8
		bmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		bmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		bm.material = bmat
		var tm := TorusMesh.new()
		tm.inner_radius = 2.35 if is_vault else 1.90
		tm.outer_radius = 2.68 if is_vault else 2.22
		var rmat := StandardMaterial3D.new()
		rmat.albedo_color = Color(main_col.r, main_col.g, main_col.b, 0.80)
		rmat.emission_enabled = true
		rmat.emission = main_col
		rmat.emission_energy_multiplier = 3.0
		rmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		rmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		tm.material = rmat
		_ring_mesh.mesh = tm
	add_child(_beam_mesh)
	_ring_mesh.position = Vector3(0.0, 0.22, 0.0)
	_ring_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ring_mesh)

	_label_3d = Label3D.new()
	_label_3d.name = "EventLabel3D"
	_label_3d.text = GameConfig.tr_keyed("🗝️ Cursed Golden Vault [{interact}]", "🗝️ ห้องนิรภัยต้องสาป [{interact}]") if is_vault else GameConfig.tr_keyed("🌠 Starfall Meteor Core [{interact}]", "🌠 แกนดาวตกสตาร์ฟอลล์ [{interact}]")
	_label_3d.position = Vector3(0.0, 3.35 if is_vault else 3.05, 0.0)
	_label_3d.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_label_3d.no_depth_test = true
	_label_3d.font_size = 42
	_label_3d.outline_size = 10
	_label_3d.modulate = main_col.lightened(0.25)
	_label_3d.outline_modulate = Color(0.05, 0.06, 0.12)
	add_child(_label_3d)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 2.2, 0.0)
	_light.light_color = main_col
	_light.light_energy = 3.4
	_light.omni_range = 16.0
	add_child(_light)
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_refresh_event_label_text")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)


func _refresh_event_label_text() -> void:
	if not is_instance_valid(_label_3d):
		return
	if is_claimed:
		_label_3d.text = GameConfig.tr_keyed("✨ Claimed!", "✨ เก็บสมบัติแล้ว!")
	elif is_unlocking:
		_label_3d.text = GameConfig.tr_keyed("⏳ Unlocking %.1fs...", "⏳ กำลังปลดผนึก %.1fs...") % maxf(0.0, unlock_time_left)
	else:
		var is_vault := (event_type == "cursed_vault")
		_label_3d.text = GameConfig.tr_keyed("🗝️ Cursed Golden Vault [{interact}]", "🗝️ ห้องนิรภัยต้องสาป [{interact}]") if is_vault else GameConfig.tr_keyed("🌠 Starfall Meteor Core [{interact}]", "🌠 แกนดาวตกสตาร์ฟอลล์ [{interact}]")


func _process(delta: float) -> void:
	if is_claimed:
		return
	var t := Time.get_ticks_msec() * 0.001
	if is_instance_valid(_spin_node):
		var spd := 3.6 if is_unlocking else 1.35
		_spin_node.rotate_y(delta * spd)
		if event_type == "starfall_meteor":
			_spin_node.rotate_x(delta * 0.65)
	if is_instance_valid(_ring_mesh):
		var pulse := 1.0 + (0.16 if is_unlocking else 0.08) * sin(t * (7.5 if is_unlocking else 3.2))
		_ring_mesh.scale = Vector3(pulse, 1.0, pulse)
	if is_unlocking and is_instance_valid(_label_3d):
		_label_3d.text = GameConfig.tr_keyed("⏳ Unlocking %.1fs...", "⏳ กำลังปลดผนึก %.1fs...") % maxf(0.0, unlock_time_left)


func get_prompt_text() -> String:
	if is_claimed:
		return ""
	if event_type == "cursed_vault":
		if is_unlocking:
			return GameConfig.tr_keyed("⏳ Unlocking Cursed Vault (%.1fs)...", "⏳ กำลังปลดผนึกห้องนิรภัย (%.1f วิ)...") % maxf(0.0, unlock_time_left)
		return GameConfig.tr_keyed("Press [{interact}] to Unlock Cursed Vault (8s — 4 Legendary Drops)", "กด [{interact}] ปลดผนึกห้องนิรภัยต้องสาป (8 วิ — ดรอป Legendary 4 ชิ้น)")
	return GameConfig.tr_keyed("Press [{interact}] to Claim Starfall Core (+95 Shards, +200 Armor & Perk)", "กด [{interact}] เก็บแกนดาวตกสตาร์ฟอลล์ (+95 Shards, +200 เกราะ & Perk)")


func get_event_title() -> String:
	if event_type == "cursed_vault":
		return GameConfig.tr_keyed("🗝️ Cursed Golden Vault", "🗝️ ห้องนิรภัยต้องสาป")
	return GameConfig.tr_keyed("🌠 Starfall Meteor", "🌠 ดาวตกสตาร์ฟอลล์")


func start_vault_unlock(actor_id: int) -> void:
	if is_claimed or is_unlocking or event_type != "cursed_vault":
		return
	is_unlocking = true
	unlocker_id = actor_id
	unlock_time_left = unlock_duration
	if is_instance_valid(_beam_mesh):
		if _beam_mesh.material_override is ShaderMaterial:
			var smat := _beam_mesh.material_override as ShaderMaterial
			smat.set_shader_parameter("rune_color", Color(1.0, 0.90, 0.40, 1.0))
			smat.set_shader_parameter("wash_color", Color(1.0, 0.84, 0.26, 0.45))
			smat.set_shader_parameter("spin_speed", 1.45)
			smat.set_shader_parameter("emission_boost", 2.15)
		elif _beam_mesh.mesh is CylinderMesh:
			var mat := (_beam_mesh.mesh as CylinderMesh).material as StandardMaterial3D
			if mat != null:
				mat.albedo_color = Color(1.0, 0.88, 0.24, 0.42)
				mat.emission = Color(1.0, 0.86, 0.20)
				mat.emission_energy_multiplier = 4.2
	if is_instance_valid(_light):
		_light.light_energy = 5.4
		_light.omni_range = 24.0


func mark_claimed() -> void:
	if is_claimed:
		return
	is_claimed = true
	is_unlocking = false
	if is_instance_valid(_beam_mesh):
		_beam_mesh.visible = false
	if is_instance_valid(_ring_mesh):
		_ring_mesh.visible = false
	if is_instance_valid(_spin_node):
		_spin_node.visible = false
	if is_instance_valid(_light):
		_light.light_energy = 0.6
	if is_instance_valid(_label_3d):
		_label_3d.text = GameConfig.tr_keyed("✨ Claimed!", "✨ เก็บสมบัติแล้ว!")
		_label_3d.modulate = Color(0.65, 0.96, 0.72)
