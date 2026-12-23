extends Node
## Round 150: a coarse walking map of the island that bots use to reach the safe zone around walls and cliffs.
## It is scanned a little per physics frame early in the match, so it costs no loading time and no visible stutter.

const CELL: float = 2.4
const REACH: float = 400.0
const START_DELAY: float = 12.0
const BUDGET_USEC: int = 700
const MAX_RISE: float = 1.2        # height / distance; steeper ground is treated as a wall
const EXIT_CELL: float = 0.8       # finer steps for finding the door of a building
const EXIT_SPAN: int = 21          # cells to each side, about 17 m
const HGRID: int = 320             # same grid as WorldBuilder._build_terrain_mesh()
const HHALF: float = 576.0

var ready_to_use: bool = false
var blocked_cells: int = 0
var last_route_usec: int = 0
var _astar := AStarGrid2D.new()
var _heights: PackedFloat32Array
var _n: int = 0
var _cursor: int = 0
var _age: float = 0.0
var _query := PhysicsShapeQueryParameters3D.new()
var _last_route_frame: int = -1
var _open := PackedByteArray()     # 1 = connected to the island at large, 0 = blocked or a sealed pocket such as a room
var _flood: PackedInt32Array = []
var _exit_query := PhysicsShapeQueryParameters3D.new()


func setup(heights: PackedFloat32Array, terrain_body: CollisionObject3D) -> void:
	_heights = heights
	_n = int(ceil(REACH * 2.0 / CELL))
	_astar.region = Rect2i(0, 0, _n, _n)
	_astar.cell_size = Vector2(CELL, CELL)
	_astar.offset = Vector2(-REACH + CELL * 0.5, -REACH + CELL * 0.5)
	_astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_astar.update()
	var box := BoxShape3D.new()
	box.size = Vector3(CELL - 0.1, 0.7, CELL - 0.1)
	_query.shape = box
	_query.collision_mask = 1
	if terrain_body != null:
		_query.exclude = [terrain_body.get_rid()]
	var body := BoxShape3D.new()
	body.size = Vector3(0.95, 0.8, 0.95)
	_exit_query.shape = body
	_exit_query.collision_mask = 1
	_exit_query.exclude = _query.exclude
	_open.resize(_n * _n)


func _ground(x: float, z: float) -> float:
	var step: float = HHALF * 2.0 / float(HGRID)
	var fx: float = clampf((x + HHALF) / step, 0.0, float(HGRID) - 0.001)
	var fz: float = clampf((z + HHALF) / step, 0.0, float(HGRID) - 0.001)
	var ix: int = int(fx)
	var iz: int = int(fz)
	var i0: int = iz * (HGRID + 1) + ix
	var i1: int = i0 + HGRID + 1
	var tx: float = fx - float(ix)
	return lerpf(lerpf(_heights[i0], _heights[i0 + 1], tx), lerpf(_heights[i1], _heights[i1 + 1], tx), fz - float(iz))


func _physics_process(delta: float) -> void:
	_age += delta
	if _age < START_DELAY:
		return
	scan_step(BUDGET_USEC)


func scan_step(budget_usec: int) -> void:
	var space := get_viewport().world_3d.direct_space_state
	var t0: int = Time.get_ticks_usec()
	while _cursor < _n * _n:
		for k in 16:
			if _cursor >= _n * _n:
				break
			_scan_cell(space, _cursor % _n, _cursor / _n)
			_cursor += 1
		if Time.get_ticks_usec() - t0 >= budget_usec:
			return
	if _flood.is_empty() and _open.count(1) == 0:
		_start_flood()
	while not _flood.is_empty():
		for k in 24:
			if _flood.is_empty():
				break
			var i: int = _flood[_flood.size() - 1]
			_flood.resize(_flood.size() - 1)
			var cx: int = i % _n
			var cz: int = i / _n
			if cx > 0: _flood_visit(cx - 1, cz)
			if cx < _n - 1: _flood_visit(cx + 1, cz)
			if cz > 0: _flood_visit(cx, cz - 1)
			if cz < _n - 1: _flood_visit(cx, cz + 1)
		if Time.get_ticks_usec() - t0 >= budget_usec:
			return
	ready_to_use = true
	set_physics_process(false)


func _flood_visit(cx: int, cz: int) -> void:
	var i: int = cz * _n + cx
	if _open[i] == 0 and not _astar.is_point_solid(Vector2i(cx, cz)):
		_open[i] = 1
		_flood.append(i)


## Starts from a spot in open country: the first free cell with free ground all around it.
func _start_flood() -> void:
	for i in range(_n * (_n / 2) + _n / 4, _n * _n):
		var c := Vector2i(i % _n, i / _n)
		var clear := true
		for dx in range(-5, 6):
			for dz in range(-5, 6):
				var o := c + Vector2i(dx, dz)
				if not _astar.is_in_boundsv(o) or _astar.is_point_solid(o):
					clear = false
					break
			if not clear:
				break
		if clear:
			_flood_visit(c.x, c.y)
			return
	_open.fill(1)


func _cell_of(p: Vector2) -> Vector2i:
	return Vector2i(int((p.x + REACH) / CELL), int((p.y + REACH) / CELL))


func is_open(p: Vector2) -> bool:
	var c := _cell_of(p)
	return _astar.is_in_boundsv(c) and _open[c.y * _n + c.x] == 1


func _scan_cell(space: PhysicsDirectSpaceState3D, cx: int, cz: int) -> void:
	var id := Vector2i(cx, cz)
	var x: float = -REACH + (float(cx) + 0.5) * CELL
	var z: float = -REACH + (float(cz) + 0.5) * CELL
	if x * x + z * z > REACH * REACH:
		_astar.set_point_solid(id)
		return
	var h: float = _ground(x, z)
	var half: float = CELL * 0.5
	var rise: float = Vector2(_ground(x + half, z) - _ground(x - half, z), _ground(x, z + half) - _ground(x, z - half)).length() / CELL
	if rise > MAX_RISE:
		_astar.set_point_solid(id)
		blocked_cells += 1
		return
	_query.transform = Transform3D(Basis.IDENTITY, Vector3(x, h + 0.95 + rise * half, z))
	for hit in space.intersect_shape(_query, 4):
		var col: Object = hit["collider"]
		if col is StaticBody3D and not (col is AnimatableBody3D):
			_astar.set_point_solid(id)
			blocked_cells += 1
			return
	_astar.set_point_weight_scale(id, 1.0 + rise * 0.8 + (0.7 if h < GameConfig.WATER_LEVEL - 0.4 else 0.0))


func _free_cell_near(p: Vector2, max_ring: int) -> Vector2i:
	var c := _cell_of(p)
	for r in range(0, max_ring + 1):
		var best := Vector2i(-1, -1)
		var best_d: float = 1e9
		for dx in range(-r, r + 1):
			for dz in range(-r, r + 1):
				if maxi(absi(dx), absi(dz)) != r:
					continue
				var id := c + Vector2i(dx, dz)
				if not _astar.is_in_boundsv(id) or _open[id.y * _n + id.x] == 0:
					continue
				var d: float = _astar.get_point_position(id).distance_squared_to(p)
				if d < best_d:
					best_d = d
					best = id
		if best.x >= 0:
			return best
	return Vector2i(-1, -1)


## Walking route between two points: {"points": PackedVector2Array, "exit_count": how many of them lead out of a building}.
## Empty while the map is still being scanned, when another bot already asked in this frame, or when there is no way through.
func get_route(from: Vector3, to: Vector2) -> Dictionary:
	var fr: int = Engine.get_physics_frames()
	if not ready_to_use or fr == _last_route_frame:
		return {}
	_last_route_frame = fr
	var t0: int = Time.get_ticks_usec()
	var start := Vector2(from.x, from.z)
	var points := PackedVector2Array()
	if not is_open(start):
		points = _find_exit(from)
		if not points.is_empty():
			start = points[points.size() - 1]
	var exit_count: int = points.size()
	var a := _free_cell_near(start, 3)
	var b := _free_cell_near(to, 12)
	if a.x >= 0 and b.x >= 0:
		points.append_array(_astar.get_point_path(a, b))
	last_route_usec = Time.get_ticks_usec() - t0
	return {"points": points, "exit_count": exit_count} if points.size() > exit_count else {}


## Breadth-first search at the height the bot stands on, through doors and openings, to the nearest open ground.
func _find_exit(from: Vector3) -> PackedVector2Array:
	var space := get_viewport().world_3d.direct_space_state
	var w: int = EXIT_SPAN * 2 + 1
	var came := PackedInt32Array()
	came.resize(w * w)
	came.fill(-2)
	var first: int = EXIT_SPAN * w + EXIT_SPAN
	came[first] = -1
	var queue := PackedInt32Array([first])
	var head: int = 0
	while head < queue.size():
		var i: int = queue[head]
		head += 1
		var cx: int = i % w
		var cz: int = i / w
		var p := Vector2(from.x + float(cx - EXIT_SPAN) * EXIT_CELL, from.z + float(cz - EXIT_SPAN) * EXIT_CELL)
		if i != first and is_open(p):
			var out := PackedVector2Array()
			while i >= 0:
				out.append(Vector2(from.x + float(i % w - EXIT_SPAN) * EXIT_CELL, from.z + float(i / w - EXIT_SPAN) * EXIT_CELL))
				i = came[i]
			out.reverse()
			return out
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nx: int = cx + d.x
			var nz: int = cz + d.y
			if nx < 0 or nz < 0 or nx >= w or nz >= w or came[nz * w + nx] != -2:
				continue
			came[nz * w + nx] = -3
			_exit_query.transform = Transform3D(Basis.IDENTITY, Vector3(from.x + float(nx - EXIT_SPAN) * EXIT_CELL, from.y + 1.1, from.z + float(nz - EXIT_SPAN) * EXIT_CELL))
			var wall := false
			for hit in space.intersect_shape(_exit_query, 4):
				if hit["collider"] is StaticBody3D:
					wall = true
					break
			if not wall:
				came[nz * w + nx] = i
				queue.append(nz * w + nx)
	return PackedVector2Array()
