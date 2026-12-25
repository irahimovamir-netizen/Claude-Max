class_name Art
extends RefCounted
## Loads models and shares materials. A missing file gives a grey box instead of a crash.

static var _scenes := {}
static var _json := {}
static var _mats := {}
static var noise: Texture2D
static var dust := Color(.42, .36, .29)     # what settles on vehicles on this map


static func tex(n: String) -> Texture2D:
	return load("res://assets/textures/" + n)


static func scene(path: String) -> Node3D:
	if not _scenes.has(path):
		if ResourceLoader.load_threaded_get_status(path) in [ResourceLoader.THREAD_LOAD_IN_PROGRESS, ResourceLoader.THREAD_LOAD_LOADED]:
			_scenes[path] = ResourceLoader.load_threaded_get(path)
		else:
			_scenes[path] = load(path) if ResourceLoader.exists(path) else null
		if _scenes[path] == null:
			push_warning("no model %s, using a placeholder" % path)
	if _scenes[path] == null:
		var n := Node3D.new()
		var m := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(1, 1.7, 1)
		m.mesh = b
		m.position.y = .85
		n.add_child(m)
		return n
	return _scenes[path].instantiate()


## Loads a model in the background, so that nothing jerks when it appears.
static func warm(path: String) -> void:
	if not _scenes.has(path) and ResourceLoader.exists(path) and ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE:
		ResourceLoader.load_threaded_request(path)


static func meta(path: String) -> Dictionary:
	if not _json.has(path):
		var v = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else null
		_json[path] = v if v is Dictionary else {}
	return _json[path]


static func meshes(n: Node, out: Array[MeshInstance3D] = []) -> Array[MeshInstance3D]:
	if n is MeshInstance3D:
		out.append(n)
	for c in n.get_children():
		meshes(c, out)
	return out


## Our shader with the textures of an imported material. Fresh copy each call: every vehicle has its own state.
static func solid(src: Material, mode := 0) -> ShaderMaterial:
	if noise == null:
		noise = tex("noise.png")
	var key := "%d:%d" % [src.get_instance_id() if src else 0, mode]
	if not _mats.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/solid.gdshader")
		m.set_shader_parameter("mode", mode)
		m.set_shader_parameter("noise", noise)
		if src is BaseMaterial3D:
			m.set_shader_parameter("tex_a", src.albedo_texture)
			m.set_shader_parameter("tex_n", src.normal_texture)
			m.set_shader_parameter("tex_o", src.roughness_texture)
		_mats[key] = m
	var c: ShaderMaterial = _mats[key].duplicate()
	c.set_shader_parameter("dust_col", dust)
	return c


## Paints a vehicle. c is a camouflage record from data/shop.json, empty = factory paint.
static func camo(mats: Array, c: Dictionary) -> void:
	for m: ShaderMaterial in mats:
		m.set_shader_parameter("camo", 0.0 if c.is_empty() else 1.0)
		if c:
			m.set_shader_parameter("camo_a", Vector3(c.a[0], c.a[1], c.a[2]))
			m.set_shader_parameter("camo_b", Vector3(c.b[0], c.b[1], c.b[2]))
			m.set_shader_parameter("camo_scale", c.scale)
			m.set_shader_parameter("camo_kind", int(c.kind))


## The same textures with snow on everything that looks up.
static func snowy(src: Material, k: float, leaves: bool) -> Material:
	if not src is BaseMaterial3D:
		return src
	var key := "s%d" % src.get_instance_id()
	if not _mats.has(key):
		var m := ShaderMaterial.new()
		m.shader = load("res://shaders/snow_leaves.gdshader" if leaves else "res://shaders/snow.gdshader")
		m.set_shader_parameter("noise", tex("noise.png"))
		m.set_shader_parameter("tex_a", src.albedo_texture)
		m.set_shader_parameter("snow", k)
		if not leaves:
			m.set_shader_parameter("tex_n", src.normal_texture)
			m.set_shader_parameter("tex_o", src.roughness_texture)
		_mats[key] = m
	return _mats[key]


static func box_mat(c: Color, rough := .9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	return m


static func clear_cache() -> void:
	_scenes.clear()
	_mats.clear()
	noise = null
