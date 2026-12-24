class_name TerrainView
extends Node3D
## Ground, city, trees, grass, water, light and sky of one map.

var map: MapData
var prop_nodes := {}            # index in map.props -> Node3D
var sun: DirectionalLight3D
var env: WorldEnvironment
var q := 2                      # 0 phone, 1 medium, 2 high, 3 ultra


func build(m: MapData, quality: int) -> void:
	map = m
	q = quality
	_ground()
	_props()
	_scatter()
	_water()
	_light()


func _ground() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/ground.gdshader")
	for k in ["a", "n", "o"]:
		mat.set_shader_parameter("g" + k, Art.tex("ground_%s.jpg" % k))
	mat.set_shader_parameter("s1", load("res://data/maps/%s_s1.png" % map.info.id))
	mat.set_shader_parameter("s2", load("res://data/maps/%s_s2.png" % map.info.id))
	mat.set_shader_parameter("noise", Art.tex("noise.png"))
	mat.set_shader_parameter("rect", Vector4(map.x0, map.z0, map.w, map.d))
	mat.set_shader_parameter("fine", q > 0)
	# chunks of 20 m, so that decals and culling stay cheap
	var n := 20
	for cz in range(0, map.d, n):
		for cx in range(0, map.w, n):
			_chunk(map.x0 + cx, map.z0 + cz, n, n, 1, mat)
	# rough outskirts, far away and in haze
	for r in [Rect2i(-300, -260, 180, 520), Rect2i(-120, -260, 440, 160), Rect2i(-120, 100, 440, 160)]:
		_chunk(r.position.x, r.position.y, r.size.x, r.size.y, 10, mat)


func _y(x: float, z: float) -> float:
	var b := Vector2(clampf(x, map.x0, map.x0 + map.w), clampf(z, map.z0, map.z0 + map.d))
	var far := Vector2(x, z).distance_to(b)
	return map.height(b.x, b.y) - (minf(far * .03, 1.5) if far > 0 else 0.0) + (sin(x * .05) * cos(z * .06) * minf(far * .03, 1.6) if x < 90 else 0.0)


func _chunk(x0: int, z0: int, w: int, d: int, st: int, mat: Material) -> void:
	var nx := w / st + 1
	var nz := d / st + 1
	var v := PackedVector3Array()
	var nr := PackedVector3Array()
	var ix := PackedInt32Array()
	v.resize(nx * nz)
	nr.resize(nx * nz)
	for j in nz:
		for i in nx:
			var x := x0 + i * st
			var z := z0 + j * st
			v[j * nx + i] = Vector3(x, _y(x, z), z)
			nr[j * nx + i] = Vector3(_y(x - st, z) - _y(x + st, z), 2 * st, _y(x, z - st) - _y(x, z + st)).normalized()
	for j in nz - 1:
		for i in nx - 1:
			var a := j * nx + i
			ix.append_array([a, a + 1, a + nx, a + 1, a + nx + 1, a + nx])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nr
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, mat)
	var o := MeshInstance3D.new()
	o.mesh = m
	o.gi_mode = GeometryInstance3D.GI_MODE_STATIC
	o.layers = 1 | 2                       # layer 2 takes decals
	if st > 1:
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(o)


func _props() -> void:
	for i in map.props.size():
		var p: Dictionary = map.props[i]
		if p.k == "bld":
			continue
		var n := Art.scene("res://assets/models/env/%s.glb" % p.k)
		n.transform = Transform3D(Basis(Vector3.UP, p.yaw).scaled(Vector3.ONE * p.s), Vector3(p.x, _y(p.x, p.z) - .03, p.z))
		if p.k in ["crates", "barrels", "sandbags", "hedgehog", "wire", "tram", "truck", "lamp_post"]:
			var u := map.normal(p.x, p.z)
			if p.k in ["tram", "truck"]:           # long bodies rest on their ends and settle into craters
				var ax := Vector2(cos(p.yaw), -sin(p.yaw))
				var az := Vector2(sin(p.yaw), cos(p.yaw))
				var f: Array = p.rects[0]
				var hx := (float(f[2]) - float(f[0])) * .42
				var hz := (float(f[3]) - float(f[1])) * .42
				var c := [ax * hx + az * hz, ax * hx - az * hz, -ax * hx + az * hz, -ax * hx - az * hz].map(func(v): return map.height(p.x + v.x, p.z + v.y))
				var sx: float = (c[0] + c[1] - c[2] - c[3]) / (4 * hx)
				var sz: float = (c[0] - c[1] + c[2] - c[3]) / (4 * hz)
				u = Vector3(-sx * ax.x - sz * az.x, 1, -sx * ax.y - sz * az.y).normalized()
				n.position.y = (c[0] + c[1] + c[2] + c[3]) / 4 - .12
			var b := n.basis
			b.y = u * p.s
			b.x = b.y.cross(b.z).normalized() * p.s
			b.z = b.x.cross(b.y).normalized() * p.s
			n.basis = b
		var big: bool = map.info.big.has(p.k)
		for o in Art.meshes(n):
			o.gi_mode = GeometryInstance3D.GI_MODE_STATIC if big else GeometryInstance3D.GI_MODE_DISABLED
			if o.name == "Leaves":
				var mt: BaseMaterial3D = o.mesh.surface_get_material(0)
				if mt.transparency != BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR:
					mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
					mt.alpha_scissor_threshold = .35
					mt.cull_mode = BaseMaterial3D.CULL_DISABLED
					mt.backlight_enabled = true
					mt.backlight = Color(.35, .28, .10)
			if q == 0:
				o.lod_bias = .6
				if not big:
					o.visibility_range_end = 130
		add_child(n)
		prop_nodes[i] = n


func _mask(img: Image, x: float, z: float) -> Color:
	return img.get_pixel(clampi(int((x - map.x0) / map.w * img.get_width()), 0, img.get_width() - 1), clampi(int((z - map.z0) / map.d * img.get_height()), 0, img.get_height() - 1))


func _scatter() -> void:
	var img: Image = load("res://data/maps/%s_s1.png" % map.info.id).get_image()
	var r := RandomNumberGenerator.new()
	r.seed = 9
	# grass tufts in chunks
	var quad := _tuft()
	var gm := ShaderMaterial.new()
	gm.shader = load("res://shaders/grass.gdshader")
	gm.set_shader_parameter("tex", Art.tex("grass_card.png"))
	quad.surface_set_material(0, gm)
	var want: int = [5000, 14000, 26000, 34000][q]
	var cells := {}
	for i in want * 3:
		var x := r.randf_range(map.x0 + 2, 104)
		var z := r.randf_range(map.z0 + 2, map.z0 + map.d - 2)
		var g := _mask(img, x, z).b
		if r.randf() > g * .9 or map.solid[map.idx(x, z)] > 0:
			continue
		var k := Vector2i(floori(x / 40), floori(z / 40))
		if not cells.has(k):
			cells[k] = []
		var s := r.randf_range(.45, 1.05) * (.6 + .5 * g)
		var tint := r.randf_range(.75, 1.15)
		cells[k].append([Transform3D(Basis(Vector3.UP, r.randf() * TAU).scaled(Vector3(s * 1.2, s, s * 1.2)), Vector3(x, map.height(x, z) - .04, z)), Color(tint, tint * r.randf_range(.92, 1.05), tint * .9)])
	for k in cells:
		_multi(quad, cells[k], 75.0 if q == 0 else 130.0, false)
	# loose bricks and stones
	var brick := BoxMesh.new()
	brick.size = Vector3(.26, .085, .125)
	var bm := StandardMaterial3D.new()
	bm.vertex_color_use_as_albedo = true
	bm.roughness = .95
	brick.material = bm
	cells.clear()
	for i in [3000, 9000, 16000, 20000][q]:
		var x := r.randf_range(map.x0 + 2, 96)
		var z := r.randf_range(map.z0 + 2, map.z0 + map.d - 2)
		if r.randf() > pow(_mask(img, x, z).g, 1.6) * .95 or map.solid[map.idx(x, z)] == 2:
			continue
		var k := Vector2i(floori(x / 40), floori(z / 40))
		if not cells.has(k):
			cells[k] = []
		var c := Color(.30, .125, .075) if r.randf() < .55 else Color(.33, .31, .28)
		c = c.lerp(Color(.34, .29, .24), r.randf() * .6) * r.randf_range(.65, 1.1)
		var s := pow(r.randf(), 3) * 1.6 + .5
		cells[k].append([Transform3D(Basis.from_euler(Vector3(r.randfn(0, .35), r.randf() * TAU, r.randfn(0, .35))).scaled(Vector3(s * r.randf_range(.5, 1.1), s, s)), Vector3(x, map.height(x, z) + .02, z)), c])
	for k in cells:
		_multi(brick, cells[k], 60.0 if q == 0 else 110.0, false)


func _multi(mesh: Mesh, list: Array, dist: float, shadow: bool) -> void:
	var c := Vector3.ZERO
	for e in list:
		c += e[0].origin
	c /= list.size()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = list.size()
	for i in list.size():
		var t: Transform3D = list[i][0]
		t.origin -= c
		mm.set_instance_transform(i, t)
		mm.set_instance_color(i, list[i][1])
	var o := MultiMeshInstance3D.new()
	o.multimesh = mm
	o.position = c
	o.visibility_range_end = dist
	o.visibility_range_end_margin = 12
	o.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(o)


func _tuft() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for a in 3:
		var d := Vector3(cos(a * PI / 3), 0, sin(a * PI / 3)) * .36
		var up := Vector3(0, .5, 0)
		var pts := [[-d, Vector2(0, 1)], [d, Vector2(1, 1)], [d + up, Vector2(1, 0)], [-d + up, Vector2(0, 0)]]
		for i: int in [0, 2, 1, 0, 3, 2]:
			st.set_color(Color.WHITE)
			st.set_normal(Vector3.UP)
			st.set_uv(pts[i][1])
			st.add_vertex(pts[i][0])
	return st.commit()


func _water() -> void:
	var p := PlaneMesh.new()
	p.size = Vector2(420, 620)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/water.gdshader")
	m.set_shader_parameter("noise", Art.tex("noise.png"))
	p.material = m
	var o := MeshInstance3D.new()
	o.mesh = p
	o.position = Vector3(312, -6.3, 0)
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(o)


func _light() -> void:
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-24, -68, 0)       # low in the west-south-west
	sun.light_color = Color(1.0, .84, .67)
	sun.light_energy = 3.0
	sun.light_angular_distance = .9
	sun.shadow_enabled = true
	sun.shadow_blur = 1.2
	sun.shadow_bias = .06
	sun.shadow_normal_bias = 2.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if q == 0 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_max_distance = 75.0 if q == 0 else 190.0
	sun.directional_shadow_split_1 = .3 if q == 0 else .10
	sun.directional_shadow_split_2 = .24
	sun.directional_shadow_split_3 = .5
	sun.directional_shadow_blend_splits = q > 1
	sun.light_volumetric_fog_energy = .55
	add_child(sun)
	var e := Environment.new()
	var sky := Sky.new()
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/sky_evening.gdshader")
	sm.set_shader_parameter("noise", Art.tex("noise.png"))
	sky.sky_material = sm
	sky.radiance_size = Sky.RADIANCE_SIZE_128 if q == 0 else Sky.RADIANCE_SIZE_256
	sky.process_mode = Sky.PROCESS_MODE_INCREMENTAL if q > 0 else Sky.PROCESS_MODE_QUALITY
	e.background_mode = Environment.BG_SKY
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_color = Color(.55, .64, .80)
	e.ambient_light_sky_contribution = .35
	e.ambient_light_energy = 1.35 if q > 0 else 1.5
	e.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.5
	e.tonemap_white = 6.0
	e.glow_enabled = true
	e.glow_intensity = .55
	e.glow_bloom = .04
	e.glow_hdr_threshold = 1.15
	e.glow_blend_mode = Environment.GLOW_BLEND_MODE_SOFTLIGHT if q == 0 else Environment.GLOW_BLEND_MODE_SCREEN
	e.fog_enabled = true
	e.fog_light_color = Color(.50, .42, .36)
	e.fog_light_energy = .75
	e.fog_sun_scatter = .10
	e.fog_density = .0042 if q == 0 else .0030
	e.fog_aerial_perspective = .25
	e.fog_sky_affect = .25
	e.fog_height = -3.0
	e.fog_height_density = .02
	if q > 0:
		e.ssao_enabled = true
		e.ssao_radius = 1.6
		e.ssao_intensity = 2.4
	if q > 1:
		e.volumetric_fog_enabled = true
		e.volumetric_fog_density = .0022
		e.volumetric_fog_albedo = Color(.80, .78, .76)
		e.volumetric_fog_anisotropy = .55
		e.volumetric_fog_length = 150
		e.volumetric_fog_ambient_inject = .35
		e.ssr_enabled = true
		e.ssr_max_steps = 32
	if q > 2:
		e.sdfgi_enabled = true
		e.sdfgi_cascades = 4
		e.sdfgi_min_cell_size = .4
		e.sdfgi_use_occlusion = true
		e.sdfgi_energy = 1.0
		e.ssil_enabled = true
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.14
	e.adjustment_saturation = 1.08
	e.adjustment_color_correction = _lut()
	env = WorldEnvironment.new()
	env.environment = e
	add_child(env)


## Cool shadows, warm lights. One small gradient per map.
func _lut() -> GradientTexture1D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0, .22, .55, 1])
	g.colors = PackedColorArray([Color(.010, .014, .022), Color(.205, .218, .232), Color(.565, .545, .522), Color(1.0, .975, .925)])
	var t := GradientTexture1D.new()
	t.gradient = g
	return t
