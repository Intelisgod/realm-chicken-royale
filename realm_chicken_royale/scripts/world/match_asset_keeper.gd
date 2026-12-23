extends RefCounted
## Round 151: keeps the models that are built in the middle of a match in memory (mounts, chickens, weapons, pickups, chests).
## Nothing else held on to these scenes, so Godot read the files from disk again for every bot that mounted
## (9-26 ms each), turned into a chicken (3-20 ms) or dropped an item (2 ms), which showed as stutter.
## The files load on a worker thread while the world is being built. GameWorld owns the instance, so it is freed with the match.

const MODELS := {
	"res://assets/models/custom": "^(mount_|chicken_|weapon_|loot_orb|ghibli_zipline_trolley|ghibli_fishing_rod)|_chest\\.glb$",
	"res://assets/models/mounts": "\\.glb$",
	"res://assets/models/props": "^bottle_A_green\\.glb$",
}
const EXTRA: Array[String] = ["res://shaders/chicken_bruise.gdshader"]

var kept: Array[Resource] = []
var _pending: PackedStringArray = []


func begin() -> void:
	var paths: Array[String] = EXTRA.duplicate()
	for dir: String in MODELS:
		var pattern := RegEx.create_from_string(MODELS[dir])
		for f in ResourceLoader.list_directory(dir):
			if f.ends_with(".glb") and pattern.search(f) != null:
				paths.append(dir.path_join(f))
	for p in paths:
		if ResourceLoader.exists(p) and ResourceLoader.load_threaded_request(p) == OK:
			_pending.append(p)


func finish() -> void:
	for p in _pending:
		var res := ResourceLoader.load_threaded_get(p)
		if res != null:
			kept.append(res)
	_pending.clear()
