class_name LootPickup
extends Node3D

var pickup_id: int = 0
var kind: String = "weapon" # "weapon", "potion_hp", "potion_armor", "shards", "ability_upgrade", "chicken_trophy", "rune"
var class_id: String = "warrior"
var rarity: int = 0
var amount: int = 25
## A weapon pickup with this amount is Starforged. Carried in `amount` so the spawn RPC stays unchanged.
const STARFORGED_AMOUNT := 777
var picked_up: bool = false

var _visual_root: Node3D
var _beam_mesh: MeshInstance3D
var _ground_ring: MeshInstance3D
var _bob_phase: float = 0.0


func _ready() -> void:
	_bob_phase = randf_range(0.0, TAU)
	_build_visual()
	if GameConfig.has_signal("gameplay_settings_changed"):
		var cb := Callable(self, "_refresh_colorblind_tint")
		if not GameConfig.is_connected("gameplay_settings_changed", cb):
			GameConfig.connect("gameplay_settings_changed", cb)


func _refresh_colorblind_tint() -> void:
	if not is_inside_tree() or picked_up:
		return
	var col := _get_color()
	if is_instance_valid(_beam_mesh):
		if _beam_mesh.material_override is ShaderMaterial:
			var bmat := _beam_mesh.material_override as ShaderMaterial
			bmat.set_shader_parameter("rune_color", col.lerp(Color(1.0, 0.96, 0.84), 0.25))
			bmat.set_shader_parameter("wash_color", Color(col.r, col.g, col.b, 0.34))
		elif _beam_mesh.mesh is CylinderMesh:
			var smat := (_beam_mesh.mesh as CylinderMesh).material as StandardMaterial3D
			if smat != null:
				smat.albedo_color = Color(col.r, col.g, col.b, 0.36)
				smat.emission = col
	if is_instance_valid(_ground_ring) and _ground_ring.material_override is ShaderMaterial:
		var rmat := _ground_ring.material_override as ShaderMaterial
		rmat.set_shader_parameter("rune_color", Color(col.r, col.g, col.b, 0.88))
		rmat.set_shader_parameter("wash_color", Color(col.r, col.g, col.b, 0.24))


func _build_visual() -> void:
	_visual_root = Node3D.new()
	add_child(_visual_root)

	var col := _get_color()
	var model_path := "res://assets/models/custom/loot_orb.glb"
	var sc := 0.9

	match kind:
		"weapon":
			if GameConfig.CLASSES.has(class_id):
				model_path = GameConfig.CLASSES[class_id]["weapon_model"]
				sc = 0.68
		"potion_hp", "potion_armor":
			model_path = "res://assets/models/props/bottle_A_green.glb"
			sc = 0.85
		"chicken_trophy":
			model_path = "res://assets/models/custom/chicken_trophy.glb"
			sc = 1.15
		"shards", "ability_upgrade":
			model_path = "res://assets/models/custom/loot_orb.glb"
			sc = 0.95
		"rune", "scroll":
			model_path = "res://assets/models/custom/loot_orb.glb"
			sc = 1.08

	if ResourceLoader.exists(model_path):
		var ps: PackedScene = load(model_path)
		if ps != null:
			var m := ps.instantiate() as Node3D
			m.scale = Vector3.ONE * sc
			m.position = Vector3(0.0, 0.45, 0.0)
			if kind == "potion_hp" or kind == "potion_armor" or kind == "rune" or kind == "scroll":
				_tint_node(m, col)
			elif DisplayServer.get_name() != "headless":
				_add_subtle_ghibli_rim(m, col)
			_visual_root.add_child(m)

	# Vertical Ghibli lantern beam + soft ground floral rune halo
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.08
	cyl.bottom_radius = 0.24
	cyl.height = 3.1
	cyl.radial_segments = 16
	cyl.cap_top = false
	cyl.cap_bottom = false
	_beam_mesh = MeshInstance3D.new()
	_beam_mesh.mesh = cyl
	_beam_mesh.position = Vector3(0.0, 1.55, 0.0)
	_beam_mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	if DisplayServer.get_name() != "headless" and ResourceLoader.exists("res://shaders/ghibli_rune_circle.gdshader"):
		var sh := load("res://shaders/ghibli_rune_circle.gdshader") as Shader
		var bmat := ShaderMaterial.new()
		bmat.shader = sh
		bmat.set_shader_parameter("mode", 2)
		bmat.set_shader_parameter("rune_color", col.lerp(Color(1.0, 0.96, 0.84), 0.25))
		bmat.set_shader_parameter("wash_color", Color(col.r, col.g, col.b, 0.34))
		bmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
		bmat.set_shader_parameter("spin_speed", 0.75)
		bmat.set_shader_parameter("emission_boost", 1.35)
		_beam_mesh.material_override = bmat

		var r_plane := PlaneMesh.new()
		r_plane.size = Vector2(1.45, 1.45)
		var rmat := ShaderMaterial.new()
		rmat.shader = sh
		rmat.set_shader_parameter("mode", 0)
		rmat.set_shader_parameter("rune_color", Color(col.r, col.g, col.b, 0.88))
		rmat.set_shader_parameter("wash_color", Color(col.r, col.g, col.b, 0.24))
		rmat.set_shader_parameter("accent_color", Color(1.0, 0.96, 0.84, 1.0))
		rmat.set_shader_parameter("petal_count", 6.0)
		rmat.set_shader_parameter("spin_speed", 0.65)
		rmat.set_shader_parameter("inner_wash", 0.26)
		rmat.set_shader_parameter("emission_boost", 1.25)
		rmat.set_shader_parameter("alpha_fade", 0.82)
		_ground_ring = MeshInstance3D.new()
		_ground_ring.name = "PickupRuneHalo"
		_ground_ring.mesh = r_plane
		_ground_ring.material_override = rmat
		_ground_ring.position = Vector3(0.0, 0.06, 0.0)
		_ground_ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_ground_ring)
	else:
		var mat := StandardMaterial3D.new()
		mat.albedo_color = Color(col.r, col.g, col.b, 0.36)
		mat.emission_enabled = true
		mat.emission = col
		mat.emission_energy_multiplier = 2.0
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		cyl.material = mat
	add_child(_beam_mesh)


func _tint_node(node: Node, tint: Color) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var src := mi.get_active_material(si)
				if not (src is StandardMaterial3D):
					continue
				var s3d := src as StandardMaterial3D
				var m := s3d.duplicate() as StandardMaterial3D
				var mlow := s3d.resource_name.to_lower()
				if "cork" in mlow or "wood" in mlow or "gold" in mlow or "brass" in mlow or "metal" in mlow:
					m.rim_enabled = true
					m.rim = 0.25
					m.rim_tint = 0.82
				else:
					m.albedo_color = s3d.albedo_color.lerp(tint, 0.56)
					m.rim_enabled = true
					m.rim = 0.45
					m.rim_tint = 0.85
					m.emission_enabled = true
					m.emission = tint
					m.emission_energy_multiplier = maxf(s3d.emission_energy_multiplier, 0.65)
				mi.set_surface_override_material(si, m)
	for ch in node.get_children():
		_tint_node(ch, tint)


func _add_subtle_ghibli_rim(node: Node, tint: Color) -> void:
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		if mi.mesh != null:
			for si in range(mi.mesh.get_surface_count()):
				var src := mi.get_active_material(si)
				if src is StandardMaterial3D:
					var m := (src as StandardMaterial3D).duplicate() as StandardMaterial3D
					m.rim_enabled = true
					m.rim = 0.30
					m.rim_tint = 0.78
					if m.albedo_color.v > 0.6 and m.metallic < 0.3:
						m.albedo_color = m.albedo_color.lerp(tint, 0.08)
					mi.set_surface_override_material(si, m)
	for ch in node.get_children():
		_add_subtle_ghibli_rim(ch, tint)


func _get_color() -> Color:
	match kind:
		"potion_hp":
			return Color(0.22, 0.95, 0.42)
		"potion_armor":
			return Color(0.22, 0.78, 1.0)
		"shards":
			return Color(1.0, 0.78, 0.18)
		"chicken_trophy":
			return Color(1.0, 0.85, 0.20)
		"rune":
			if GameConfig.RUNES.has(class_id):
				return GameConfig.RUNES[class_id]["color"]
			return Color(0.24, 0.90, 1.0)
		"scroll":
			if GameConfig.SPIRIT_SCROLLS.has(class_id):
				return GameConfig.SPIRIT_SCROLLS[class_id]["color"]
			return Color(1.0, 0.56, 0.18)
		_:
			var r := clampi(rarity, 0, GameConfig.RARITY_TIERS.size() - 1)
			return GameConfig.get_rarity_color(r)


func _process(delta: float) -> void:
	if picked_up or _visual_root == null:
		return
	_bob_phase += delta * 2.4
	_visual_root.rotation.y += delta * 1.4
	_visual_root.position.y = sin(_bob_phase) * 0.12


func is_starforged_weapon() -> bool:
	return kind == "weapon" and rarity >= 3 and amount == STARFORGED_AMOUNT


## Rarity, with Starforged one step above Legendary (compare with Combatant.get_weapon_power()).
func get_weapon_power() -> int:
	return rarity + (1 if is_starforged_weapon() else 0)


func get_display_name() -> String:
	match kind:
		"weapon":
			var r_name: String = GameConfig.RARITY_TIERS[clampi(rarity, 0, 3)]["name"]
			var w_name: String = GameConfig.CLASSES.get(class_id, GameConfig.CLASSES["warrior"])["weapon_name"]
			return "%s%s %s" % ["★ Starforged " if is_starforged_weapon() else "", r_name, w_name]
		"potion_hp":
			return "Health Potion (+450 HP)"
		"potion_armor":
			return "Armor Potion (+450 Armor)"
		"shards":
			return "%d Forge Shards" % amount
		"ability_upgrade":
			var r_name: String = GameConfig.RARITY_TIERS[clampi(rarity, 0, 3)]["name"]
			return "%s Ability Rune" % r_name
		"chicken_trophy":
			return "Golden Chicken Trophy (+50 Shards)"
		"rune":
			if GameConfig.RUNES.has(class_id):
				var rdef: Dictionary = GameConfig.RUNES[class_id]
				return GameConfig.tr_keyed("Rune: %s", "รูน %s (%s)") % ([String(rdef["name"])] if GameConfig.ui_language == "en" else [String(rdef["thai"]), String(rdef["name"])])
			return "Tactical Rune"
		"scroll":
			if GameConfig.SPIRIT_SCROLLS.has(class_id):
				var sdef: Dictionary = GameConfig.SPIRIT_SCROLLS[class_id]
				return GameConfig.tr_keyed("Scroll: %s", "คัมภีร์ %s (%s)") % ([String(sdef["name"])] if GameConfig.ui_language == "en" else [String(sdef["thai"]), String(sdef["name"])])
			return "Spirit Scroll"
	return "Loot"


func get_disenchant_value() -> int:
	if kind == "shards" or kind == "chicken_trophy":
		return 0
	if kind == "potion_hp" or kind == "potion_armor":
		return 15
	if kind == "rune":
		return 35
	if kind == "scroll":
		return 30
	return int(GameConfig.RARITY_TIERS[clampi(rarity, 0, 3)]["shards"])


## Ground weapon vs the one [param c] holds, e.g. "▲ 12% stronger than yours". The axe hits much harder up close, so a
## comparison with an axe on one side shows melee and ranged separately. "" for anything that is not a weapon.
func get_compare_text(c: Combatant) -> String:
	if kind != "weapon" or c == null or not GameConfig.CLASSES.has(class_id):
		return ""
	var pct: Array[int] = []
	for melee in [true, false]:
		var mine := Combatant.weapon_dps(c.get_weapon_class(), c.weapon_rarity, c.starforged_weapon, melee)
		pct.append(roundi((Combatant.weapon_dps(class_id, rarity, is_starforged_weapon(), melee) / mine - 1.0) * 100.0))
	if pct[0] != pct[1]:
		return GameConfig.tr_keyed("Melee %s  •  Ranged %s", "ประชิด %s  •  ระยะไกล %s") % [_pct_arrow(pct[0]), _pct_arrow(pct[1])]
	if absi(pct[0]) < 3:
		return GameConfig.tr_keyed("= About as strong as yours", "= แรงพอๆ กับที่ถืออยู่")
	if pct[0] > 0:
		return GameConfig.tr_keyed("▲ %d%% stronger than yours", "▲ แรงกว่าที่ถืออยู่ %d%%") % pct[0]
	return GameConfig.tr_keyed("▼ %d%% weaker than yours", "▼ อ่อนกว่าที่ถืออยู่ %d%%") % -pct[0]


static func _pct_arrow(v: int) -> String:
	return "=" if absi(v) < 3 else "%s %d%%" % ["▲" if v > 0 else "▼", absi(v)]


func get_prompt_text(viewer: Node = null) -> String:
	var cmp := get_compare_text(viewer as Combatant)
	return _get_action_text(viewer) + ("\n" + cmp if cmp != "" else "")  # the HUD colors the second line


func _get_action_text(viewer: Node) -> String:
	var dis := get_disenchant_value()
	if kind == "weapon" and viewer != null and viewer.has_method("get_weapon_class") and String(viewer.call("get_weapon_class")) != class_id:
		return GameConfig.tr_keyed("[{interact}] Swap to %s   |   [{disenchant}] Disenchant +%d Shards", "[{interact}] สลับเป็น %s   |   [{disenchant}] ย่อยเป็น +%d Shards") % [get_display_name(), dis]
	if dis > 0:
		return GameConfig.tr_keyed("[{interact}] Pick up %s   |   [{disenchant}] Disenchant +%d Shards", "[{interact}] เก็บ %s   |   [{disenchant}] ย่อยเป็น +%d Shards") % [get_display_name(), dis]
	return GameConfig.tr_keyed("[{interact}] Pick up %s", "[{interact}] เก็บ %s") % get_display_name()
