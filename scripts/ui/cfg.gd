class_name Cfg
extends RefCounted
## Player settings, saved in user://settings.cfg

const PATH := "user://settings.cfg"
const VER := 2                  # 2: best graphics and 60 frames are the default everywhere
static var v := {"ver": 0, "lang": "", "quality": -1, "fps": 60, "battle": .9, "voices": .9, "music": .5, "ambience": .5, "grade": "none", "army": "ussr", "foe": "germany", "level": 1, "map": "map_04", "edge": true}
static var phone := OS.has_feature("mobile")
static var _loaded := false


static func boot() -> void:
	if _loaded:
		return
	_loaded = true
	var c := ConfigFile.new()
	if c.load(PATH) == OK:
		for k in v:
			v[k] = c.get_value("s", k, v[k])
	if v.ver < VER:
		v.ver = VER
		v.quality = 3
		v.fps = 60
		v.ambience = .5
	if v.lang != "":
		Loc.ru = v.lang == "ru"


static func put(k: String, x: Variant) -> void:
	v[k] = x
	var c := ConfigFile.new()
	for q in v:
		c.set_value("s", q, v[q])
	c.save(PATH)
