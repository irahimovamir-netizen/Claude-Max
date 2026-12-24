class_name Defs
extends RefCounted
## Loads every .tres in data/units and data/buildings once.

static var units := {}
static var buildings := {}
static var weapons := {}
static var by_side := {"ussr": [], "usa": [], "germany": []}


static func boot() -> void:
	if not units.is_empty():
		return
	for f in _files("res://data/units/"):
		var d: UnitDef = load(f)
		units[d.id] = d
		by_side[d.side].append(d)
	for f in _files("res://data/buildings/"):
		var b: BuildingDef = load(f)
		buildings[b.id] = b
	weapons = JSON.parse_string(FileAccess.get_file_as_string("res://data/weapons.json"))


static func building(side: String, kind: String) -> BuildingDef:
	for b in buildings.values():
		if b.side == side and b.kind == kind:
			return b
	return null


static func _files(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		f = f.trim_suffix(".remap")
		if f.ends_with(".tres"):
			out.append(dir + f)
	out.sort()
	return out
