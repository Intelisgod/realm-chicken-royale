extends Node
## Round 150: keeps floating world labels readable without letting them fill the screen when the camera is close.
## Far away a label keeps its normal world size; near the camera its size on screen stops growing.

const MAX_LINE_H: float = 0.032   # one line of text, as a share of the screen height
const MAX_TEXT_W: float = 0.24    # whole text, as a share of the screen width
const NEAR_RANGE: float = 45.0
const RESCAN_FRAMES: int = 10

var _labels: Array[Label3D] = []
var _near: Array[Label3D] = []
var _frame: int = 0


func _enter_tree() -> void:
	get_tree().node_added.connect(_on_node_added)


func _exit_tree() -> void:
	get_tree().node_added.disconnect(_on_node_added)


func _on_node_added(n: Node) -> void:
	# The damage number pool animates its own scale and calls near_factor() itself
	if n is Label3D and not n.has_meta("label_base_scale") and not n.name.begins_with("PooledLabel3D"):
		n.set_meta("label_base_scale", Vector3.ZERO)
		_labels.append(n as Label3D)


## 1.0 while the text fits the limits, smaller when it would look bigger than them.
static func near_factor(cam: Camera3D, pos: Vector3, line_h: float, text_w: float, max_line_h: float = MAX_LINE_H, max_text_w: float = MAX_TEXT_W) -> float:
	var depth: float = maxf(0.05, -(cam.global_transform.affine_inverse() * pos).z)
	var view_h: float = 2.0 * depth * tan(deg_to_rad(cam.fov) * 0.5)
	var vp: Vector2 = cam.get_viewport().get_visible_rect().size
	var view_w: float = view_h * vp.x / maxf(1.0, vp.y)
	var k: float = 1.0
	if line_h > 0.0001:
		k = minf(k, max_line_h * view_h / line_h)
	if text_w > 0.0001:
		k = minf(k, max_text_w * view_w / text_w)
	return k


func _process(_delta: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	_frame += 1
	if _frame % RESCAN_FRAMES == 1:
		_rescan(cam.global_position)
	for lbl in _near:
		if is_instance_valid(lbl) and lbl.is_inside_tree():
			_fit(cam, lbl)


func _rescan(cam_pos: Vector3) -> void:
	_near.clear()
	for i in range(_labels.size() - 1, -1, -1):
		if not is_instance_valid(_labels[i]):
			_labels.remove_at(i)
			continue
		var lbl: Label3D = _labels[i]
		if lbl.is_inside_tree() and lbl.billboard == BaseMaterial3D.BILLBOARD_ENABLED and not lbl.fixed_size \
				and lbl.is_visible_in_tree() and lbl.global_position.distance_squared_to(cam_pos) < NEAR_RANGE * NEAR_RANGE:
			_near.append(lbl)


func _fit(cam: Camera3D, lbl: Label3D) -> void:
	var base: Vector3 = lbl.get_meta("label_base_scale")
	if base == Vector3.ZERO:
		base = lbl.scale
		lbl.set_meta("label_base_scale", base)
	var parent_scale: float = 1.0
	var par := lbl.get_parent() as Node3D
	if par != null and not lbl.top_level:
		parent_scale = par.global_basis.get_scale().y
	var ws: float = base.y * parent_scale
	var line_h: float = float(lbl.font_size) * lbl.pixel_size * ws
	var k: float = near_factor(cam, lbl.global_position, line_h, lbl.get_aabb().size.x * ws)
	var want: Vector3 = base * k
	if not lbl.scale.is_equal_approx(want):
		lbl.scale = want
