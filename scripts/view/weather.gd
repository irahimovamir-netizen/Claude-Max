class_name Weather
extends Node3D
## Snow, rain, blown sand, dust, ash and drifting fog. A box of particles follows the camera; nothing here touches the rules.

const KINDS := {
	"snow": {"n": 2600, "life": 6.0, "v": Vector3(-2.6, -2.2, .8), "spread": .5, "size": Vector2(.055, .055), "col": Color(.92, .95, 1, .85), "tex": true},
	"rain": {"n": 2600, "life": .9, "v": Vector3(-3.5, -21, 1), "spread": .8, "size": Vector2(.012, .75), "col": Color(.75, .82, .9, .30), "tex": false},
	"ash": {"n": 420, "life": 9.0, "v": Vector3(-1.1, -.5, .5), "spread": .6, "size": Vector2(.06, .06), "col": Color(.12, .11, .10, .85), "tex": true},
	"dust": {"n": 500, "life": 9.0, "v": Vector3(-1.0, .05, .3), "spread": .5, "size": Vector2(.035, .035), "col": Color(.95, .85, .66, .5), "tex": true},
	"sand": {"n": 1300, "life": 3.2, "v": Vector3(-8.0, -.2, 1.6), "spread": 1.2, "size": Vector2(.05, .05), "col": Color(.86, .62, .46, .5), "tex": true},
	"fog": {"n": 0, "life": 1.0, "v": Vector3.ZERO, "spread": 0.0, "size": Vector2.ONE, "col": Color.WHITE, "tex": true}}
var box: GPUParticles3D
var puffs: GPUParticles3D


func setup(kind: String, amount: float, q: int) -> void:
	var k: Dictionary = KINDS.get(kind, KINDS.fog)
	if k.n > 0:
		box = _make(int(k.n * amount * [.45, .7, 1.0, 1.2][q]), k.life, k.v, k.spread, Vector3(34, 14, 26), k.size, k.col, k.tex, kind == "rain")
		add_child(box)
	# low veils of fog, sand or blown snow over the ground
	if kind in ["fog", "sand", "snow"]:
		var c: Color = {"fog": Color(.80, .87, .84, .10), "sand": Color(.80, .56, .44, .09), "snow": Color(.86, .90, .97, .09)}[kind]
		puffs = _make(int([14, 24, 34, 40][q] * amount), 11.0, Vector3(-1.2 if kind == "fog" else -4.0, 0, .5), .5, Vector3(60, 1.2, 45), Vector2(17, 7), c, true, false)
		puffs.position.y = 1.5
		add_child(puffs)


func _make(n: int, life: float, v: Vector3, spread: float, ext: Vector3, size: Vector2, col: Color, soft: bool, streak: bool) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = maxi(n, 1)
	p.lifetime = life
	p.preprocess = life
	p.local_coords = false
	p.visibility_aabb = AABB(-ext * 2.2, ext * 4.4)
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = ext
	m.gravity = Vector3.ZERO
	m.direction = v.normalized()
	m.spread = 6.0
	m.initial_velocity_min = v.length() * (1 - .25)
	m.initial_velocity_max = v.length() * (1 + .25)
	m.scale_min = .6
	m.scale_max = 1.4
	if not streak:
		m.turbulence_enabled = size.x < 1
		m.turbulence_noise_strength = spread
		m.turbulence_noise_scale = 3.0
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0, .15, .8, 1])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)])
	var gt := GradientTexture1D.new()
	gt.gradient = g
	m.color_ramp = gt
	p.process_material = m
	var qm := QuadMesh.new()
	qm.size = size
	var s := StandardMaterial3D.new()
	s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	s.vertex_color_use_as_albedo = true
	s.albedo_color = col
	s.billboard_mode = BaseMaterial3D.BILLBOARD_FIXED_Y if streak or size.x > 1 else BaseMaterial3D.BILLBOARD_ENABLED
	s.billboard_keep_scale = true
	s.no_depth_test = false
	if soft:
		s.albedo_texture = Art.tex("glow.png")
	if size.x > 1:
		s.proximity_fade_enabled = true
		s.proximity_fade_distance = 2.5
	qm.material = s
	p.draw_pass_1 = qm
	return p


func _process(_d: float) -> void:
	var c := get_viewport().get_camera_3d()
	if c == null:
		return
	# ahead of the camera, at the height where it looks
	var f := -c.global_basis.z
	f.y = 0
	var at := c.global_position + f.normalized() * 24
	if box:
		box.global_position = Vector3(at.x, maxf(c.global_position.y - 6, 9), at.z)
	if puffs:
		puffs.global_position = Vector3(at.x, 1.4, at.z)
