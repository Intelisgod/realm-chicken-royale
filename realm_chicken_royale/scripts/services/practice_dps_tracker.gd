class_name PracticeDpsTracker
extends RefCounted

## Round 95: Live Practice Range DPS & Combo Telemetry Tracker (pure RefCounted, zero network calls).
## Tracks sliding 5s DPS, Peak DPS, 1s Burst Peak, Total Damage, Hit Count, Crit/Headshot %,
## Last Target Source ("dummy" / "sparring_bot"), DPS Milestones (500 / 1000 / 2000), and auto-idle reset.

const WINDOW_SEC: float = 5.0
const BURST_WINDOW_SEC: float = 1.0
const IDLE_RESET_SEC: float = 6.5
const MILESTONES: Array[float] = [500.0, 1000.0, 2000.0]

var _samples: Array[Dictionary] = []
var total_damage: float = 0.0
var hit_count: int = 0
var crit_count: int = 0
var melee_count: int = 0
var peak_dps: float = 0.0
var peak_1s_burst: float = 0.0
var last_hit_dmg: float = 0.0
var last_is_crit: bool = false
var last_is_melee: bool = false
var last_source: String = "dummy"
var last_hit_time: float = -999.0
var highest_milestone: float = 0.0
var milestone_just_crossed: float = 0.0


func reset() -> void:
	_samples.clear()
	total_damage = 0.0
	hit_count = 0
	crit_count = 0
	melee_count = 0
	peak_dps = 0.0
	peak_1s_burst = 0.0
	last_hit_dmg = 0.0
	last_is_crit = false
	last_is_melee = false
	last_source = "dummy"
	last_hit_time = -999.0
	highest_milestone = 0.0
	milestone_just_crossed = 0.0


func _prune(now_sec: float) -> void:
	var cutoff: float = now_sec - WINDOW_SEC
	var kept: Array[Dictionary] = []
	for s in _samples:
		if float(s.get("t", -999.0)) >= cutoff:
			kept.append(s)
	_samples = kept


func tick(now_sec: float) -> bool:
	if hit_count <= 0:
		return false
	if (now_sec - last_hit_time) >= IDLE_RESET_SEC:
		reset()
		return true
	_prune(now_sec)
	return false


func record_hit(dmg: float, now_sec: float, is_crit: bool = false, is_melee: bool = false, source: String = "dummy") -> Dictionary:
	milestone_just_crossed = 0.0
	if dmg <= 0.0:
		return get_snapshot(now_sec)
	if hit_count > 0 and (now_sec - last_hit_time) >= IDLE_RESET_SEC:
		reset()
	_prune(now_sec)
	var clean_src: String = source if not source.is_empty() else "dummy"
	_samples.append({
		"t": now_sec,
		"dmg": dmg,
		"is_crit": is_crit,
		"is_melee": is_melee,
		"source": clean_src,
	})
	total_damage += dmg
	hit_count += 1
	if is_crit:
		crit_count += 1
	if is_melee:
		melee_count += 1
	last_hit_dmg = dmg
	last_is_crit = is_crit
	last_is_melee = is_melee
	last_source = clean_src
	last_hit_time = now_sec

	var snap: Dictionary = _compute_metrics(now_sec)
	var live_dps: float = float(snap.get("live_dps", 0.0))
	var burst_1s: float = float(snap.get("burst_1s", 0.0))
	if live_dps > peak_dps:
		peak_dps = live_dps
	if burst_1s > peak_1s_burst:
		peak_1s_burst = burst_1s
	for m: float in MILESTONES:
		if live_dps >= m and m > highest_milestone:
			highest_milestone = m
			milestone_just_crossed = m
	return get_snapshot(now_sec)


func _compute_metrics(now_sec: float) -> Dictionary:
	_prune(now_sec)
	if _samples.is_empty():
		return {"live_dps": 0.0, "burst_1s": 0.0}
	var win_sum: float = 0.0
	var burst_sum: float = 0.0
	var earliest_t: float = now_sec
	var burst_cutoff: float = now_sec - BURST_WINDOW_SEC
	for s in _samples:
		var t_val: float = float(s.get("t", now_sec))
		var d_val: float = float(s.get("dmg", 0.0))
		win_sum += d_val
		if t_val < earliest_t:
			earliest_t = t_val
		if t_val >= burst_cutoff:
			burst_sum += d_val
	var span: float = clampf(now_sec - earliest_t, 1.0, WINDOW_SEC)
	return {
		"live_dps": win_sum / span,
		"burst_1s": burst_sum,
	}


func get_snapshot(now_sec: float) -> Dictionary:
	var m: Dictionary = _compute_metrics(now_sec)
	var live_dps: float = float(m.get("live_dps", 0.0))
	var crit_pct: float = (100.0 * float(crit_count) / float(hit_count)) if hit_count > 0 else 0.0
	return {
		"active": hit_count > 0,
		"live_dps": live_dps,
		"dps": live_dps,
		"peak_dps": peak_dps,
		"peak_1s_burst": peak_1s_burst,
		"burst_1s": float(m.get("burst_1s", 0.0)),
		"total_damage": total_damage,
		"hit_count": hit_count,
		"hits": hit_count,
		"crit_count": crit_count,
		"melee_count": melee_count,
		"crit_pct": crit_pct,
		"last_hit_dmg": last_hit_dmg,
		"last_dmg": last_hit_dmg,
		"is_headshot": last_is_crit,
		"is_crit": last_is_crit,
		"is_melee": last_is_melee,
		"last_source": last_source,
		"highest_milestone": highest_milestone,
		"milestone_crossed": milestone_just_crossed,
	}
