class_name ManaBarrel
extends StaticBody3D

signal detonated(barrel: ManaBarrel, attacker_id: int, attacker_team: int, blast_pos: Vector3)

var barrel_index: int = 0
var is_exploded: bool = false
var _respawn_timer: float = 0.0
var _pulse_time: float = 0.0
var _visual_root: Node3D = null
var _col: CollisionShape3D = null
var _light: OmniLight3D = null


func _ready() -> void:
	_build_visual()


func _build_visual() -> void:
	_visual_root = Node3D.new()
	_visual_root.name = "ManaBarrelVisual"
	add_child(_visual_root)

	var path := "res://assets/models/custom/mana_crystal_barrel.glb"
	if ResourceLoader.exists(path):
		var ps: PackedScene = load(path)
		if ps != null:
			var inst := ps.instantiate() as Node3D
			_visual_root.add_child(inst)

	_col = CollisionShape3D.new()
	var cyl := CylinderShape3D.new()
	cyl.radius = 0.54
	cyl.height = 1.42
	_col.shape = cyl
	_col.position = Vector3(0.0, 0.71, 0.0)
	add_child(_col)

	_light = OmniLight3D.new()
	_light.position = Vector3(0.0, 1.32, 0.0)
	_light.light_color = Color(0.28, 0.90, 1.0)
	_light.light_energy = 1.65
	_light.omni_range = 7.5
	_visual_root.add_child(_light)


func _process(delta: float) -> void:
	if is_exploded:
		_respawn_timer -= delta
		if _respawn_timer <= 0.0:
			reset_barrel()
		return
	_pulse_time += delta * 3.4
	var p := 0.5 + 0.5 * sin(_pulse_time + float(barrel_index))
	if _light != null:
		_light.light_energy = 1.35 + 0.75 * p
	if _visual_root != null:
		var sc := 1.0 + 0.018 * p
		_visual_root.scale = Vector3(sc, 1.0 + 0.025 * p, sc)


func detonate(attacker_id: int, attacker_team: int) -> void:
	if is_exploded:
		return
	is_exploded = true
	_respawn_timer = 45.0
	if _visual_root != null:
		_visual_root.visible = false
	if _col != null:
		_col.set_deferred("disabled", true)
	var bpos := global_position + Vector3(0.0, 0.78, 0.0)
	AudioManager.play_sfx_3d("mana_barrel_explode", bpos, -1.0)
	detonated.emit(self, attacker_id, attacker_team, bpos)


func reset_barrel() -> void:
	is_exploded = false
	_respawn_timer = 0.0
	if _visual_root != null:
		_visual_root.visible = true
		_visual_root.scale = Vector3.ONE
	if _col != null:
		_col.set_deferred("disabled", false)
