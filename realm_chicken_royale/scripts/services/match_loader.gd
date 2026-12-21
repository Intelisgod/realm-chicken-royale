class_name MatchLoader
extends CanvasLayer

## Round 133 (Phase 10 Finale — AI Council Polish Sprint 5):
## Studio Ghibli Sky & Parchment Loading Overlay + Threaded Scene Preload (`ResourceLoader.load_threaded_request`).
## Eliminates the 8-10s "frozen lobby" UX gap on match launch while keeping synchronous `build_world()`
## 100% intact for zero LAN RPC desync. Zero RPC annotations!

const GhibliUI := preload("res://scripts/ui/ghibli_ui_theme.gd")
const APP_ICON_PATH := "res://assets/ui/app_icon.png"

static var last_load_timings: Dictionary = {}
static var _active_loader: MatchLoader = null

const LOADING_TIPS_EN: Array[String] = [
	"Tip: Hold [X] (or Hold West button on Gamepad) to sweep-disenchant nearby floor loot into Shards!",
	"Tip: Pair your active Rune with a matching Spirit Scroll at any Forge to awaken a ✨ Build Harmony!",
	"Tip: Crouch [Ctrl] behind 2F balconies & tables to guard against headshots and gain High-Ground spread!",
	"Tip: If knocked into a Chicken, dive into rivers or use Flap Dash [Shift] to survive and revive!",
	"Tip: Break glowing World Boss weakpoint cores to stagger the boss and cancel its AoE slam!",
	"Tip: Press [B] to drop a healing Campfire, or Hold [B] to deploy a portable Field Anvil anywhere!"
]

const LOADING_TIPS_TH: Array[String] = [
	"เคล็ดลับ: กด [X] ค้าง (หรือกดปุ่ม X ค้างบนจอย) เพื่อกวาดย่อยไอเทมบนพื้นเป็น Shards รอบตัวทันที!",
	"เคล็ดลับ: จับคู่รูนกับ Spirit Scroll ที่เข้าชุดที่เตาหลอมเพื่อปลดล็อกโบนัส ✨ Build Harmony!",
	"เคล็ดลับ: กด [Ctrl] หมอบหลังเคาน์เตอร์/หน้าต่างชั้น 2 เพื่อหลบเฮดช็อตและได้โบนัสความแม่นบนที่สูง!",
	"เคล็ดลับ: หากกลายเป็นไก่ รีบวิ่งลงน้ำหรือกดกระพือปีก [Shift] หนีเอาชีวิตรอดเพื่อคืนร่าง!",
	"เคล็ดลับ: เล็งยิงแกนคริสตัลของ World Boss เพื่อทำให้บอสชะงักและหยุดท่าทุบพื้นทันที!",
	"เคล็ดลับ: แตะ [B] กางกองไฟฟื้นพลัง หรือกด [B] ค้างเพื่อกางทั่งหลอมพกพา Field Anvil กลางสนาม!"
]


class _GhibliCompassSpinner extends Control:
	var angle: float = 0.0

	func _process(delta: float) -> void:
		angle = wrapf(angle + delta * 1.85, 0.0, TAU)
		queue_redraw()

	func _draw() -> void:
		var c := size * 0.5
		var r := minf(size.x, size.y) * 0.46
		draw_arc(c, r, 0.0, TAU, 48, Color(0.84, 0.66, 0.24, 0.35), 3.0, true)
		draw_arc(c, r, angle, angle + PI * 0.62, 24, Color(1.0, 0.88, 0.38, 0.96), 4.0, true)
		draw_arc(c, r, angle + PI, angle + PI * 1.48, 24, Color(0.42, 0.84, 0.96, 0.86), 3.2, true)
		for k in range(4):
			var a := angle * 0.5 + float(k) * (PI * 0.5)
			var p_in := c + Vector2(cos(a), sin(a)) * (r - 6.0)
			var p_out := c + Vector2(cos(a), sin(a)) * (r + 4.0)
			draw_line(p_in, p_out, Color(1.0, 0.92, 0.54, 0.90), 2.2, true)


var _root_panel: Control = null
var _mode_lbl: Label = null
var _stage_lbl: Label = null
var _pct_lbl: Label = null
var _tip_lbl: Label = null
var _bar: ProgressBar = null
var _spinner: _GhibliCompassSpinner = null


static func is_loading() -> bool:
	return _active_loader != null and is_instance_valid(_active_loader)


static func _get_localized_mode_title(is_en: bool) -> String:
	var ml := Engine.get_main_loop() as SceneTree
	var gc: Node = ml.root.get_node_or_null("GameConfig") if (ml != null and ml.root != null) else null
	if gc == null:
		return "Entering Realm..." if is_en else "กำลังเข้าสู่อาณาจักร..."
	var mm: String = String(gc.get("match_mode"))
	var pace: String = String(gc.get("match_pace"))
	var solo_duo: bool = bool(gc.get("solo_duo_partner"))
	var base := ""
	if pace == "explore":
		base = "🌿 Cozy Tour • Peaceful Island Exploration" if is_en else "🌿 Cozy Tour • เดินเที่ยวชมเกาะอย่างสงบ"
	elif mm == "duel_1v1":
		base = "🏆 1v1 Rival Duel • Best of 3 Arena" if is_en else "🏆 1v1 Rival Duel • อารีน่าชิงชัย 2 ใน 3 ยก"
	elif mm == "duo_coop" or solo_duo:
		base = "🤝 Duo Squad Royale • 25 Combatants" if is_en else "🤝 โหมดคู่หู Duo Royale • 25 นักรบ"
	else:
		base = "⚔️ Solo Battle Royale • 25 Combatants" if is_en else "⚔️ โหมดเดี่ยว Solo Royale • 25 นักรบ"
	var mod_id: String = String(gc.get("active_realm_modifier")) if ("active_realm_modifier" in gc) else "classic"
	if RealmModifierService.is_custom(mod_id):
		base += "  •  " + RealmModifierService.get_badge_text(mod_id, is_en)
	return base


func _build_overlay_ui(mode_override: String = "", stage_override: String = "", init_pct: float = 0.08) -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS
	name = "GhibliMatchLoaderLayer"

	var gc := get_tree().root.get_node_or_null("GameConfig") if get_tree() != null else null
	var is_en: bool = (gc != null and String(gc.get("ui_language")) == "en")

	var bg := Control.new()
	bg.name = "MatchLoaderRoot"
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_STOP
	GhibliUI.apply_global_theme(bg)
	add_child(bg)
	_root_panel = bg

	var sky_rect := ColorRect.new()
	sky_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sky_rect.color = Color(0.095, 0.145, 0.195, 0.96)
	bg.add_child(sky_rect)

	var horizon_glow := ColorRect.new()
	horizon_glow.anchor_left = 0.0
	horizon_glow.anchor_right = 1.0
	horizon_glow.anchor_top = 0.56
	horizon_glow.anchor_bottom = 1.0
	horizon_glow.color = Color(0.95, 0.78, 0.46, 0.10)
	bg.add_child(horizon_glow)

	var cc := CenterContainer.new()
	cc.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.add_child(cc)

	var card := PanelContainer.new()
	card.name = "MatchLoaderCard"
	card.custom_minimum_size = Vector2(680, 296)
	card.add_theme_stylebox_override("panel", GhibliUI.make_parchment_style(GhibliUI.BRASS, 16, 26, 22, GhibliUI.PARCHMENT_BG, 3))
	cc.add_child(card)

	var vb := VBoxContainer.new()
	vb.add_theme_constant_override("separation", 14)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	card.add_child(vb)

	var hdr := HBoxContainer.new()
	hdr.add_theme_constant_override("separation", 16)
	hdr.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(hdr)

	var emb_wrap := Control.new()
	emb_wrap.custom_minimum_size = Vector2(82, 82)
	hdr.add_child(emb_wrap)

	_spinner = _GhibliCompassSpinner.new()
	_spinner.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	emb_wrap.add_child(_spinner)

	var icon_tr := TextureRect.new()
	icon_tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	icon_tr.offset_left = 10
	icon_tr.offset_top = 10
	icon_tr.offset_right = -10
	icon_tr.offset_bottom = -10
	icon_tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon_tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	if ResourceLoader.exists(APP_ICON_PATH):
		icon_tr.texture = load(APP_ICON_PATH) as Texture2D
	emb_wrap.add_child(icon_tr)

	var title_vb := VBoxContainer.new()
	title_vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title_vb.alignment = BoxContainer.ALIGNMENT_CENTER
	title_vb.add_theme_constant_override("separation", 4)
	hdr.add_child(title_vb)

	var title_lbl := Label.new()
	title_lbl.name = "MatchLoaderTitleLabel"
	title_lbl.text = "REALM CHICKEN ROYALE"
	title_lbl.add_theme_font_size_override("font_size", 24)
	title_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	title_vb.add_child(title_lbl)

	_mode_lbl = Label.new()
	_mode_lbl.name = "MatchLoaderModeLabel"
	_mode_lbl.text = mode_override if not mode_override.is_empty() else _get_localized_mode_title(is_en)
	_mode_lbl.add_theme_font_size_override("font_size", 14)
	_mode_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	title_vb.add_child(_mode_lbl)

	var bar_hdr := HBoxContainer.new()
	vb.add_child(bar_hdr)

	_stage_lbl = Label.new()
	_stage_lbl.name = "MatchLoaderStageLabel"
	_stage_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_stage_lbl.text = stage_override if not stage_override.is_empty() else ("✨ Loading World Assets..." if is_en else "✨ กำลังโหลดทรัพยากรโลกแฟนตาซี...")
	_stage_lbl.add_theme_font_size_override("font_size", 14)
	_stage_lbl.add_theme_color_override("font_color", GhibliUI.INK_ESPRESSO)
	bar_hdr.add_child(_stage_lbl)

	_pct_lbl = Label.new()
	_pct_lbl.name = "MatchLoaderPctLabel"
	_pct_lbl.text = "%d%%" % int(round(init_pct * 100.0))
	_pct_lbl.add_theme_font_size_override("font_size", 14)
	_pct_lbl.add_theme_color_override("font_color", GhibliUI.CARVED_WOOD)
	bar_hdr.add_child(_pct_lbl)

	_bar = ProgressBar.new()
	_bar.name = "MatchLoaderProgressBar"
	_bar.min_value = 0.0
	_bar.max_value = 100.0
	_bar.value = clampf(init_pct * 100.0, 0.0, 100.0)
	_bar.show_percentage = false
	_bar.custom_minimum_size = Vector2(0, 20)
	var bg_sb := StyleBoxFlat.new()
	bg_sb.bg_color = GhibliUI.TIMBER_DARK
	bg_sb.border_color = GhibliUI.BRASS
	bg_sb.set_border_width_all(2)
	bg_sb.set_corner_radius_all(8)
	var fill_sb := StyleBoxFlat.new()
	fill_sb.bg_color = GhibliUI.HONEY_GOLD
	fill_sb.set_corner_radius_all(6)
	_bar.add_theme_stylebox_override("background", bg_sb)
	_bar.add_theme_stylebox_override("fill", fill_sb)
	vb.add_child(_bar)

	var tip_panel := PanelContainer.new()
	tip_panel.add_theme_stylebox_override("panel", GhibliUI.make_slate_style(Color(0.145, 0.175, 0.165, 0.92), GhibliUI.BRASS, 9, 1, 1, 14, 8))
	vb.add_child(tip_panel)

	var tips := LOADING_TIPS_EN if is_en else LOADING_TIPS_TH
	var tip_idx := int(Time.get_ticks_msec() / 1000) % tips.size()
	_tip_lbl = Label.new()
	_tip_lbl.name = "MatchLoaderTipLabel"
	_tip_lbl.text = tips[tip_idx]
	_tip_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tip_lbl.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_tip_lbl.add_theme_font_size_override("font_size", 13)
	_tip_lbl.add_theme_color_override("font_color", GhibliUI.CREAM_TEXT)
	tip_panel.add_child(_tip_lbl)


func set_progress(pct_01: float, stage_text: String = "") -> void:
	var clamped := clampf(pct_01, 0.0, 1.0)
	if _bar != null:
		_bar.value = clamped * 100.0
	if _pct_lbl != null:
		_pct_lbl.text = "%d%%" % int(round(clamped * 100.0))
	if not stage_text.is_empty() and _stage_lbl != null:
		_stage_lbl.text = stage_text


static func create_preview_overlay(tree: SceneTree, mode_title: String = "", stage_text: String = "", progress_val: float = 0.72) -> MatchLoader:
	var loader := MatchLoader.new()
	tree.root.add_child(loader)
	loader._build_overlay_ui(mode_title, stage_text, progress_val)
	return loader


static func transition_to_scene(tree: SceneTree, scene_path: String, is_match_load: bool = true) -> MatchLoader:
	if tree == null or tree.root == null:
		return null
	if _active_loader != null and is_instance_valid(_active_loader):
		return _active_loader
	var loader := MatchLoader.new()
	_active_loader = loader
	tree.root.add_child(loader)
	loader._build_overlay_ui()
	loader.call_deferred("_run_transition", scene_path, is_match_load)
	return loader


func _run_transition(scene_path: String, is_match_load: bool) -> void:
	var tree := get_tree()
	if tree == null:
		_cleanup_self()
		return
	var gc := tree.root.get_node_or_null("GameConfig")
	var is_en: bool = (gc != null and String(gc.get("ui_language")) == "en")
	var t0_ms: int = Time.get_ticks_msec()

	# Yield 2 frames so the Ghibli Loading Overlay paints immediately before any synchronous work!
	set_progress(0.10, "✨ Loading World Assets..." if is_en else "✨ กำลังโหลดทรัพยากรโลกแฟนตาซี...")
	await tree.process_frame
	await tree.process_frame

	var t_req_ms: int = Time.get_ticks_msec()
	var req_err := ResourceLoader.load_threaded_request(scene_path, "PackedScene", true)
	var packed: PackedScene = null
	if req_err == OK:
		var prog_arr: Array = [0.0]
		var poll_guard := 0
		while poll_guard < 3600:
			poll_guard += 1
			var st := ResourceLoader.load_threaded_get_status(scene_path, prog_arr)
			var p_val: float = float(prog_arr[0]) if not prog_arr.is_empty() else 0.0
			set_progress(0.12 + p_val * 0.62)
			if st == ResourceLoader.THREAD_LOAD_LOADED:
				packed = ResourceLoader.load_threaded_get(scene_path) as PackedScene
				break
			if st == ResourceLoader.THREAD_LOAD_FAILED or st == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
				break
			await tree.process_frame
	var threaded_load_ms: int = Time.get_ticks_msec() - t_req_ms
	if packed == null:
		packed = load(scene_path) as PackedScene

	set_progress(0.84, "🏝️ Building Ghibli Island & Biomes..." if (is_match_load and is_en) else ("🏝️ กำลังสร้างเกาะและไบโอม Ghibli..." if is_match_load else ("🏡 Returning to Lobby..." if is_en else "🏡 กำลังกลับหน้าล็อบบี้...")))
	await tree.process_frame

	var t_sw_ms: int = Time.get_ticks_msec()
	if packed != null:
		tree.change_scene_to_packed(packed)
	else:
		tree.change_scene_to_file(scene_path)
	await tree.process_frame
	await tree.process_frame
	var scene_change_ms: int = Time.get_ticks_msec() - t_sw_ms

	var build_stages: Dictionary = {}
	var cur_sc := tree.current_scene
	if cur_sc != null and ("world_builder" in cur_sc) and cur_sc.get("world_builder") != null:
		var wb = cur_sc.get("world_builder")
		if "last_build_stage_ms" in wb:
			build_stages = (wb.get("last_build_stage_ms") as Dictionary).duplicate()

	set_progress(1.0, "🎉 Ready!" if is_en else "🎉 พร้อมออกผจญภัย!")
	var total_ms: int = Time.get_ticks_msec() - t0_ms
	last_load_timings = {
		"scene_path": scene_path,
		"threaded_load_ms": threaded_load_ms,
		"scene_change_ms": scene_change_ms,
		"total_ms": total_ms,
		"build_stages": build_stages
	}

	if _root_panel != null and is_instance_valid(_root_panel):
		var tw := create_tween()
		tw.tween_property(_root_panel, "modulate:a", 0.0, 0.24)
		await tw.finished
	_cleanup_self()


func _cleanup_self() -> void:
	if _active_loader == self:
		_active_loader = null
	queue_free()
