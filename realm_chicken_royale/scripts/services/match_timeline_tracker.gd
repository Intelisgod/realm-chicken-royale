class_name MatchTimelineTracker
extends RefCounted

## Round 94: Live Match Combat Timeline & Highlight Reel Tracker (Pure RefCounted Service — zero network RPCs)
## Captures timestamped pivotal moments throughout a match for the Post-Match Highlight Strip.

const MAX_RAW_EVENTS: int = 32

const KIND_META := {
	"first_blood": {"icon": "🩸", "color": Color(1.0, 0.42, 0.36)},
	"elim": {"icon": "⚔️", "color": Color(1.0, 0.72, 0.32)},
	"multi_kill": {"icon": "🔥", "color": Color(1.0, 0.54, 0.18)},
	"chicken_clutch": {"icon": "🐥", "color": Color(0.42, 0.96, 0.64)},
	"forge_craft": {"icon": "⚒️", "color": Color(1.0, 0.82, 0.30)},
	"starforge": {"icon": "✨", "color": Color(0.84, 0.66, 1.0)},
	"boss_slay": {"icon": "🐉", "color": Color(1.0, 0.86, 0.24)},
	"shrine_claim": {"icon": "⛩️", "color": Color(0.42, 0.86, 1.0)},
	"duo_revive": {"icon": "💫", "color": Color(0.48, 0.96, 0.82)},
	"duo_synergy": {"icon": "🤝", "color": Color(0.56, 0.90, 1.0)},
	"chest_gold": {"icon": "👑", "color": Color(1.0, 0.84, 0.34)},
	"victory": {"icon": "🏆", "color": Color(1.0, 0.90, 0.34)},
	"eliminated": {"icon": "💀", "color": Color(0.95, 0.46, 0.42)}
}

var _events: Array[Dictionary] = []
var _first_blood_recorded: bool = false


func reset() -> void:
	_events.clear()
	_first_blood_recorded = false


static func format_mmss(sec: float) -> String:
	var s := maxi(0, int(floor(sec)))
	return "%02d:%02d" % [int(s / 60), s % 60]


func record_event(kind: String, elapsed_sec: float, title_en: String, title_th: String, priority: int = 2) -> Dictionary:
	var k := kind.strip_edges().to_lower()
	if k == "elim" and not _first_blood_recorded:
		_first_blood_recorded = true
		k = "first_blood"
		priority = maxi(priority, 3)
	var meta: Dictionary = KIND_META.get(k, {"icon": "✦", "color": Color(0.96, 0.88, 0.64)}) as Dictionary
	var entry := {
		"kind": k,
		"time_sec": maxf(0.0, elapsed_sec),
		"time_str": format_mmss(elapsed_sec),
		"icon": String(meta.get("icon", "✦")),
		"color": meta.get("color", Color(0.96, 0.88, 0.64)),
		"en": title_en,
		"th": title_th,
		"priority": clampi(priority, 1, 5)
	}
	# Avoid exact duplicate events within 1.5 seconds of same kind
	if not _events.is_empty():
		var prev: Dictionary = _events[_events.size() - 1]
		if String(prev.get("kind", "")) == k and absf(float(prev.get("time_sec", -99.0)) - entry["time_sec"]) < 1.5 and k != "elim":
			_events[_events.size() - 1] = entry
			return entry
	_events.append(entry)
	if _events.size() > MAX_RAW_EVENTS:
		# Drop lowest-priority oldest entry when full
		var drop_idx := 0
		var min_prio := 99
		for i in range(_events.size()):
			var pr := int(_events[i].get("priority", 2))
			if pr < min_prio:
				min_prio = pr
				drop_idx = i
		_events.remove_at(drop_idx)
	return entry


func get_event_count() -> int:
	return _events.size()


func get_highlights(max_items: int = 5) -> Array[Dictionary]:
	if _events.is_empty() or max_items <= 0:
		return []
	var ranked: Array[Dictionary] = []
	for i in range(_events.size()):
		var cp: Dictionary = _events[i].duplicate()
		cp["_seq"] = i
		ranked.append(cp)
	ranked.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var pa := int(a.get("priority", 2))
		var pb := int(b.get("priority", 2))
		if pa != pb:
			return pa > pb
		return int(a.get("_seq", 0)) > int(b.get("_seq", 0))
	)
	var picked: Array[Dictionary] = []
	for j in range(mini(max_items, ranked.size())):
		picked.append(ranked[j])
	picked.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ta := float(a.get("time_sec", 0.0))
		var tb := float(b.get("time_sec", 0.0))
		if not is_equal_approx(ta, tb):
			return ta < tb
		return int(a.get("_seq", 0)) < int(b.get("_seq", 0))
	)
	for p in picked:
		p.erase("_seq")
	return picked


func get_peak_highlight_label(is_en: bool = false) -> String:
	var hs := get_highlights(1)
	if hs.is_empty():
		return ""
	var top: Dictionary = hs[0]
	var txt := String(top.get("en" if is_en else "th", top.get("en", "")))
	return "%s %s %s" % [String(top.get("time_str", "00:00")), String(top.get("icon", "✦")), txt]


const TELEMETRY_SERVICE_PROPS := [
	"sanctuary_service",
	"pilgrimage_service",
	"wind_event_service",
	"boss_chicken_service",
	"weapon_mastery_service",
	"biome_spirit_service",
	"spirit_transit_service",
	"alpine_moon_service",
	"volcanic_oasis_service",
	"celestial_sky_service"
]


func build_match_telemetry_snapshot(world: Node, elapsed_sec: float, is_victory: bool) -> Dictionary:
	var snap := {
		"mode": GameConfig.match_mode if GameConfig != null else "solo",
		"pace": GameConfig.match_pace if GameConfig != null else "standard",
		"elapsed_sec": snappedf(maxf(0.0, elapsed_sec), 0.1),
		"won": is_victory,
		"timeline_events": _events.size(),
		"move_cd": {},
		"services": {}
	}
	if world != null:
		var lp: Variant = world.get("local_player") if ("local_player" in world) else null
		if lp != null and is_instance_valid(lp) and lp.has_method("get_move_cd_telemetry"):
			snap["move_cd"] = lp.call("get_move_cd_telemetry")
		var svc_map: Dictionary = {}
		for prop_name: String in TELEMETRY_SERVICE_PROPS:
			if prop_name in world:
				var svc: Variant = world.get(prop_name)
				if svc != null and svc.has_method("get_telemetry_summary"):
					svc_map[prop_name] = svc.call("get_telemetry_summary")
		snap["services"] = svc_map
	return snap


static func format_telemetry_log_line(snap: Dictionary) -> String:
	var mcd: Dictionary = snap.get("move_cd", {}) as Dictionary
	var svcs: Dictionary = snap.get("services", {}) as Dictionary
	return "[TELEMETRY] mode=%s pace=%s dur=%.1fs won=%s | cls=%s move_casts=%d combat=%.1fs move_cd_uptime=%.1f%% shaved=%.2fs(%dx) | services=%d" % [
		String(snap.get("mode", "")),
		String(snap.get("pace", "")),
		float(snap.get("elapsed_sec", 0.0)),
		str(bool(snap.get("won", false))),
		String(mcd.get("class_id", "none")),
		int(mcd.get("move_ab_casts", 0)),
		float(mcd.get("combat_sec", 0.0)),
		float(mcd.get("move_cd_uptime_ratio", 0.0)) * 100.0,
		float(mcd.get("move_cd_shave_sec", 0.0)),
		int(mcd.get("move_cd_shave_count", 0)),
		svcs.size()
	]
