extends SceneTree
## godot --headless --main-pack build/win/Rubezh45.pck -s tools/check_pack.gd (run from an empty folder, absolute path)
## A packed game must hold the same unit data as the project.
func _initialize() -> void:
	var bad := 0
	for d in ["units", "buildings"]:
		for f in DirAccess.get_files_at("res://data/" + d):
			var r = load("res://data/%s/%s" % [d, f.trim_suffix(".remap")])
			if r == null or not ResourceLoader.exists(r.model) or d == "units" and r.kind == "inf" and r.weapons.is_empty():
				bad += 1
				printerr("BAD ", f)
	for f in ["data/weapons.json", "data/text.json", "data/maps/map_04.json", "data/maps/map_04_h.bin"]:
		if not FileAccess.file_exists("res://" + f):
			bad += 1
			printerr("BAD ", f)
	print("pack bad: ", bad)
	quit(bad)
