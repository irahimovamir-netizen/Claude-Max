class_name Art
extends RefCounted
## Loads models and shares materials. A missing file gives a grey box instead of a crash.

static var _scenes := {}
static var _json := {}
static var _mats := {}
static var noise: Texture2D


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
	return _mats[key].duplicate()


static func box_mat(c: Color, rough := .9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	return m


static func clear_cache() -> void:
	_scenes.clear()
	_mats.clear()
	noise = null
