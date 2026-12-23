extends RefCounted
## Round 150: places the names on the minimap so that they stay inside its frame and do not cover each other.

const RIVAL_TEXT := "⚔️ RIVAL"
const TOP_STRIP: float = 24.0      # biome name
const BOTTOM_STRIP: float = 24.0   # zone status and map key hint


## anchor is the centre of the text baseline. An empty rect means there is no free spot.
static func fit(map_size: Vector2, used: Array[Rect2], text_w: float, anchor: Vector2, fsz: int, must_draw: bool) -> Rect2:
	var rect_sz := Vector2(text_w, float(fsz) + 2.0)
	if rect_sz.x > map_size.x - 12.0:
		return Rect2()
	var first := Rect2()
	for dy in [0.0, 24.0, -12.0, 36.0]:
		var pos := Vector2(clampf(anchor.x - text_w * 0.5, 6.0, map_size.x - 6.0 - text_w), clampf(anchor.y - float(fsz) + dy, TOP_STRIP, map_size.y - BOTTOM_STRIP - rect_sz.y))
		var r := Rect2(pos, rect_sz)
		if first.size.x <= 0.0:
			first = r
		var free := true
		for u in used:
			if u.grow(1.0).intersects(r):
				free = false
				break
		if free:
			return r
	return first if must_draw else Rect2()


## Draws a name fully inside the frame, or not at all when it is optional and would cover another one.
static func draw_name(map: Control, used: Array[Rect2], font: Font, text: String, anchor: Vector2, fsz: int, col: Color, outline: int, outline_col: Color, must_draw: bool) -> void:
	var spot := fit(map.size, used, font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz).x, anchor, fsz, must_draw)
	if spot.size.x <= 0.0:
		return
	used.append(spot)
	_draw_text(map, font, Vector2(spot.position.x, spot.end.y - 2.0), text, fsz, col, outline, outline_col)


## Keeps names off the RIVAL mark of the final showdown.
static func reserve_rival(map: Control, used: Array[Rect2], world_ref: Node, font: Font, origin_px: Vector2, scale_px: float) -> void:
	if font == null or world_ref == null or not world_ref.has_method("get_final_showdown_info"):
		return
	var fs: Variant = world_ref.call("get_final_showdown_info")
	if not (fs is Dictionary) or not bool(fs.get("active", false)) or float(fs.get("sonar_reveal_timer", 0.0)) <= 0.0 or not (fs.get("rival_pos") is Vector3):
		return
	var rp: Vector3 = fs["rival_pos"]
	var pt := origin_px + Vector2(rp.x, rp.z) * scale_px
	pt = Vector2(clampf(pt.x, 12.0, map.size.x - 12.0), clampf(pt.y, 26.0, map.size.y - 26.0))
	used.append(Rect2(pt - Vector2(9.0, 9.0), Vector2(18.0, 18.0)))
	var w := _rival_width(font)
	var at := _rival_spot(map, w, pt)
	used.append(Rect2(at.x, at.y - 9.0, w, 11.0))


static func draw_rival(map: Control, font: Font, mark: Vector2) -> void:
	_draw_text(map, font, _rival_spot(map, _rival_width(font), mark), RIVAL_TEXT, 9, Color(1.0, 0.90, 0.42, 0.98), 2, Color(0.055, 0.082, 0.075, 0.95))


static func _rival_width(font: Font) -> float:
	return font.get_string_size(RIVAL_TEXT, HORIZONTAL_ALIGNMENT_LEFT, -1, 9).x


static func _rival_spot(map: Control, w: float, mark: Vector2) -> Vector2:
	return Vector2(clampf(mark.x - w * 0.5, 6.0, map.size.x - 6.0 - w), maxf(mark.y - 11.0, 33.0))


static func _draw_text(map: Control, font: Font, pos: Vector2, text: String, fsz: int, col: Color, outline: int, outline_col: Color) -> void:
	map.draw_string_outline(font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, outline, outline_col)
	map.draw_string(font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, col)
