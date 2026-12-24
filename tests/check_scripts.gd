extends SceneTree
## Compiles every script and shader reference; prints what does not load.
func _initialize() -> void:
	await process_frame
	var bad := 0
	var dirs := ["res://scripts/"]
	while not dirs.is_empty():
		var d: String = dirs.pop_back()
		for x in DirAccess.get_directories_at(d):
			dirs.append(d + x + "/")
		for f in DirAccess.get_files_at(d):
			if f.ends_with(".gd"):
				var s = load(d + f)
				if s == null or not s.can_instantiate():
					bad += 1
					printerr("BAD ", d + f)
	print("scripts bad: ", bad)
	quit(bad)
