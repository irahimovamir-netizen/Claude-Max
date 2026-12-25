class_name Fx
extends Node3D
## All particles of the battle in five systems. Effects are recipes of emit_particle() calls,
## so nothing is created or freed while the battle runs.

const FLAGS := GPUParticles3D.EMIT_FLAG_POSITION | GPUParticles3D.EMIT_FLAG_VELOCITY | GPUParticles3D.EMIT_FLAG_COLOR | GPUParticles3D.EMIT_FLAG_CUSTOM
static var DUST := Color(.50, .42, .33)       # set by the map
const EARTH := Color(.20, .155, .115)

var q := 2
var dens := 1.0
var map: MapData
var smoke: GPUParticles3D
var fire: GPUParticles3D
var glow: GPUParticles3D
var star: GPUParticles3D
var clod: GPUParticles3D
var streak: GPUParticles3D
var lights: Array = []
var decals: Array = []
var _li := 0
var _di := 0
var later: Array = []           # [time, Callable]
var fires: Array = []           # {p: Callable or Vector3, s, t, light, end, smoke}
var r := RandomNumberGenerator.new()
var time := 0.0


func setup(m: MapData, quality: int) -> void:
	map = m
	q = quality
	dens = [.45, .8, 1.0, 1.2][q]
	smoke = _sys("fx_smoke", "smoke.png", int(1500 * dens), 1.3, false)
	fire = _sys("fx_fire", "fire.png", int(500 * dens), 1.2, false)
	glow = _sys("fx_glow", "glow.png", 300, .5, false)
	star = _sys("fx_glow", "flash.png", 300, .5, false)
	clod = _sys("fx_clod", "clods.png", int(700 * dens), .25, false)
	streak = _sys("fx_streak", "", 900, .1, true)
	smoke.draw_order = GPUParticles3D.DRAW_ORDER_VIEW_DEPTH
	for i in [3, 6, 10, 12][q]:
		var l := OmniLight3D.new()
		l.light_color = Color(1, .62, .3)
		l.shadow_enabled = false
		l.light_specular = .4
		l.visible = false
		l.omni_attenuation = 1.4
		add_child(l)
		lights.append({"n": l, "t": 0.0, "k": 0.0, "d": .1})
	for i in [14, 30, 48, 60][q]:
		var d := Decal.new()
		d.texture_albedo = Art.tex("scorch.png")
		d.texture_normal = Art.tex("scorch_n.png")
		d.cull_mask = 2
		d.visible = false
		d.upper_fade = .2
		d.lower_fade = .2
		d.distance_fade_enabled = true
		d.distance_fade_begin = 90
		add_child(d)
		decals.append({"n": d, "t": 0.0})


func _sys(sh: String, tex: String, n: int, drag: float, st: bool) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	var pm := ShaderMaterial.new()
	pm.shader = load("res://shaders/fx_process.gdshader")
	pm.set_shader_parameter("drag", drag)
	pm.set_shader_parameter("streak", st)
	pm.set_shader_parameter("turb", .5 if sh == "fx_smoke" else 0.0)
	p.process_material = pm
	var qm := QuadMesh.new()
	qm.size = Vector2.ONE
	var dm := ShaderMaterial.new()
	dm.shader = load("res://shaders/%s.gdshader" % sh)
	if tex != "":
		dm.set_shader_parameter("tex", Art.tex(tex))
	if sh in ["fx_smoke", "fx_fire"]:
		dm.set_shader_parameter("soft", q > 0)
	if sh == "fx_fire":
		dm.render_priority = 1
	qm.material = dm
	p.draw_pass_1 = qm
	p.amount = n
	p.lifetime = 30.0
	p.explosiveness = 0
	p.fixed_fps = 0
	p.interpolate = false
	p.local_coords = false
	p.emitting = false
	p.visibility_aabb = AABB(Vector3(-400, -50, -400), Vector3(800, 300, 800))
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(p)
	return p


func e(s: GPUParticles3D, p: Vector3, v: Vector3, c: Color, a: float, b: float, life: float, g := 0.0) -> void:
	s.emit_particle(Transform3D(Basis.IDENTITY, p), v, c, Color(a, b, life, g), FLAGS)


func ball(k := 1.0) -> Vector3:
	return Vector3(r.randfn(0, k), r.randfn(0, k), r.randfn(0, k))


func n(c: float) -> int:
	var f := c * dens
	return int(f) + (1 if r.randf() < f - int(f) else 0)


func after(t: float, c: Callable) -> void:
	later.append([time + t, c])


func light(p: Vector3, k: float, rng: float, dur: float, col := Color(1, .62, .3)) -> void:
	var l: Dictionary = lights[_li]
	_li = (_li + 1) % lights.size()
	l.n.position = p
	l.n.light_color = col
	l.n.omni_range = rng
	l.n.visible = true
	l.k = k
	l.t = dur
	l.d = dur


func crater(p: Vector3, size: float) -> void:
	var d: Dictionary = decals[_di]
	_di = (_di + 1) % decals.size()
	d.n.position = p
	d.n.size = Vector3(size, 3, size)
	d.n.rotation.y = r.randf() * TAU
	d.n.visible = true
	d.n.modulate = Color(1, 1, 1, .95)
	d.n.albedo_mix = .92
	d.t = 170.0


func update(dt: float) -> void:
	time += dt
	if not later.is_empty():
		var rest := []
		for x in later:
			if x[0] <= time:
				x[1].call()
			else:
				rest.append(x)
		later = rest
	for l in lights:
		if l.t > 0:
			l.t -= dt
			l.n.light_energy = l.k * maxf(0, l.t / l.d)
			if l.t <= 0:
				l.n.visible = false
	for d in decals:
		if d.t > 0:
			d.t -= dt
			if d.t < 20:
				d.n.modulate.a = d.t / 20 * .95
			if d.t <= 0:
				d.n.visible = false
	for i in range(fires.size() - 1, -1, -1):
		var f: Dictionary = fires[i]
		if f.end > 0 and time > f.end:
			if f.has("light") and f.light:
				f.light.queue_free()
			fires.remove_at(i)
			continue
		_burn(f, dt)


# ---------------------------------------------------------------- long fires

func add_fire(p: Variant, size: float, dur := -1.0, column := 1.0, with_light := true) -> Dictionary:
	var f := {"p": p, "s": size, "a": 0.0, "b": 0.0, "c": 0.0, "end": time + dur if dur > 0 else -1.0, "col": column, "light": null, "k": 1.0}
	if with_light and q > 0:
		var l := OmniLight3D.new()
		l.light_color = Color(1, .52, .2)
		l.omni_range = 7.0 + size * 4
		l.shadow_enabled = false
		l.light_specular = .25
		l.distance_fade_enabled = true
		l.distance_fade_begin = 110
		add_child(l)
		f.light = l
	fires.append(f)
	return f


func _burn(f: Dictionary, dt: float) -> void:
	var p: Vector3 = f.p.call() if f.p is Callable else f.p
	var s: float = f.s
	if f.light:
		f.light.position = p + Vector3(0, .8 + s * .5, 0)
		f.light.light_energy = (2.2 + sin(time * 17 + p.x) * .5 + sin(time * 29.3 + p.z) * .4 + r.randf() * .3) * minf(s, 2.0)
	f.a -= dt * dens
	while f.a <= 0:
		f.a += .085
		var o := Vector3(r.randfn(0, .28), 0, r.randfn(0, .28)) * s
		var h := r.randf_range(.8, 1.5) * s
		e(fire, p + o + Vector3(0, h * .36, 0), Vector3(0, .8 + s * .5, 0), Color(2.2, 1.7, 1.3, .8), h, h * 1.25, r.randf_range(.45, .8), -.03)
	f.b -= dt * dens
	while f.b <= 0:
		f.b += .19
		var g := r.randf_range(.06, .14)
		e(smoke, p + Vector3(r.randfn(0, .3) * s, s * 1.2, r.randfn(0, .3) * s), Vector3(r.randfn(0, .3), r.randf_range(2.0, 3.0) + s * .5, r.randfn(0, .3)), Color(g, g * .95, g * .9, .55 * minf(1, f.col)), 1.0 * s, (3.6 + 1.6 * f.col) * s, r.randf_range(4.5, 7.5) * (.6 + .4 * f.col), -.045 * f.col)
	f.c -= dt
	if f.c <= 0:
		f.c = r.randf_range(.10, .4)
		e(streak, p + Vector3(r.randfn(0, .4) * s, .5 * s, r.randfn(0, .4) * s), Vector3(r.randfn(0, .7), r.randf_range(1.5, 4), r.randfn(0, .7)), Color(3, 1.3, .4, .9), .035, .02, r.randf_range(.7, 1.8), -.02)


# ---------------------------------------------------------------- shots

func rifle(p: Vector3, d: Vector3, big := false) -> void:
	e(star, p + d * .16, d * .5, Color(3.2, 2.1, 1.1, .95), .34 if big else .26, .5 if big else .36, .06)
	e(glow, p + d * .1, Vector3.ZERO, Color(1.6, .8, .35, .5), .6, .9, .07)
	if r.randf() < .5 * dens or not big:
		e(smoke, p + d * .3, d * 1.4 + ball(.15), Color(.60, .57, .53, .20), .16, .8, r.randf_range(.5, .9), -.02)


func tracer(a: Vector3, b: Vector3, german: bool) -> void:
	var v := b - a
	var l := v.length()
	if l > 4:
		e(streak, a + v / l * 1.5, v / l * 190.0, Color(3.4, 2.0, .7, 1) if german else Color(1.5, 3.0, 1.0, 1), .05, .05, l / 190.0)


func dirt(p: Vector3, wall := false) -> void:
	e(smoke, p, Vector3(r.randfn(0, .3), r.randf_range(.9, 2.0), r.randfn(0, .3)), Color(DUST, .42) if not wall else Color(.62, .55, .48, .5), .12, r.randf_range(.5, .9), r.randf_range(.5, .9), .06)
	if r.randf() < .6 * dens:
		e(clod, p, Vector3(r.randfn(0, .6), r.randf_range(1.6, 3), r.randfn(0, .6)), EARTH, .16, .22, .45, 1.0)


func sparks(p: Vector3, d: Vector3, c := 14, k := 1.0) -> void:
	for i in n(c):
		e(streak, p, (d + ball(.55)).normalized() * r.randf_range(4, 14) * k, Color(4, 2.3, .8, 1), .035, .02, r.randf_range(.15, .5), .8)
	e(glow, p, Vector3.ZERO, Color(2.5, 1.5, .7, .9), .8 * k, 1.5 * k, .10)


func cannon(p: Vector3, d: Vector3, ground: Vector3, heavy: bool) -> void:
	var k := 1.35 if heavy else 1.0
	e(star, p + d * .7 * k, d * 2, Color(4, 2.7, 1.4, 1), 1.9 * k, 3.4 * k, .10)
	e(glow, p + d * .6, Vector3.ZERO, Color(2.4, 1.2, .5, .8), 4.5 * k, 6 * k, .13)
	light(p + d, 9 * k, 17 * k, .15)
	for i in n(4):
		e(fire, p + d * (.4 + i * .5), d * r.randf_range(5, 9), Color(2.5, 1.8, 1.2, .9), .5 * k, 1.3 * k, .16)
	for i in n(11):
		var t := i / 11.0
		e(smoke, p + d * (.2 + t * 2.4 * k), d * r.randf_range(2, 9) * (1 - t * .3) + ball(.5), Color(.58, .54, .49, r.randf_range(.25, .5)), .35 * k, r.randf_range(1.8, 3.4) * k, r.randf_range(1.2, 2.3), -.015)
	# ring of dust under the barrel
	for i in n(15):
		var a := i / 15.0 * TAU + r.randf() * .4
		var o := Vector3(cos(a), 0, sin(a))
		e(smoke, ground + o * .6 + Vector3(0, .15, 0), o * r.randf_range(2.5, 6.0) * k + Vector3(0, .5, 0) + d * 1.2, Color(DUST, r.randf_range(.22, .45)), .5, r.randf_range(1.6, 2.9) * k, r.randf_range(.9, 1.9), .0)


func shell_trail(a: Vector3, b: Vector3, german: bool) -> void:
	var v := b - a
	var l := v.length()
	e(streak, a, v / l * Battle.SHELL_V, Color(5, 3, 1.4, 1) if german else Color(4, 3.6, 2.2, 1), .11, .11, l / Battle.SHELL_V)


## kind: grenade, shell, arty, big
func blast(p: Vector3, rad: float, kind: String) -> void:
	var k := rad / 4.0
	if kind == "big":
		k = 2.3
	light(p + Vector3(0, 1.2, 0), 14 * k, 13 * k + 6, .32)
	e(glow, p + Vector3(0, .6, 0), Vector3.ZERO, Color(3.4, 2.0, .9, 1), 5 * k, 8 * k, .14)
	e(star, p + Vector3(0, .8 * k, 0), Vector3(0, 2, 0), Color(4, 2.6, 1.2, 1), 2.2 * k, 4.2 * k, .12)
	for i in n(9 if kind != "grenade" else 5):
		e(fire, p + ball(.35 * k) + Vector3(0, .5 * k, 0), Vector3(r.randfn(0, 1.6), r.randf_range(1.5, 4.5), r.randfn(0, 1.6)) * k, Color(2.6, 1.7, 1.0, .95), 1.0 * k, r.randf_range(2.0, 3.0) * k, r.randf_range(.25, .5))
	# earth fountain
	for i in n(16):
		var o := Vector3(r.randfn(0, .32), 1, r.randfn(0, .32)).normalized()
		e(clod, p, o * r.randf_range(4, 13) * sqrt(k), EARTH * r.randf_range(.8, 1.3), .5 * k, r.randf_range(.6, 1.0) * k, r.randf_range(.9, 1.7), 1.0)
	for i in n(12):
		var o := Vector3(r.randfn(0, .42), 1, r.randfn(0, .42)).normalized()
		var g := r.randf_range(.10, .24)
		e(smoke, p + o * .5, o * r.randf_range(3, 11) * sqrt(k), Color(g * 1.15, g, g * .85, .85), .8 * k, r.randf_range(2.4, 4.0) * k, r.randf_range(1.4, 3.2), .10)
	# dark cloud that stays and drifts
	for i in n(8):
		var g := r.randf_range(.10, .20)
		e(smoke, p + ball(.5 * k) + Vector3(0, 1.2 * k, 0), Vector3(r.randfn(0, .6), r.randf_range(.7, 1.8), r.randfn(0, .6)), Color(g, g * .94, g * .88, .6), 1.6 * k, r.randf_range(4, 6) * k, r.randf_range(3.5, 6.5), -.02)
	# shock ring of dust
	for i in n(18):
		var a := i / 18.0 * TAU + r.randf() * .3
		var o := Vector3(cos(a), .08, sin(a))
		e(smoke, p + o * .5, o * r.randf_range(6, 11) * sqrt(k), Color(DUST, .42), .7 * k, r.randf_range(2.0, 3.2) * k, r.randf_range(1.0, 2.0), .0)
	sparks(p + Vector3(0, .3, 0), Vector3.UP, 16, 1.2)
	if kind != "small":
		crater(p, rad * (1.0 if kind == "grenade" else 1.35))
	if kind == "big":
		for i in 14:
			var t := r.randf_range(.15, 3.8)
			var o := p + ball(3) * Vector3(1, .15, 1)
			after(t, func(): spark_pop(o))


func spark_pop(p: Vector3) -> void:
	light(p + Vector3(0, 1, 0), 7, 10, .12)
	e(star, p + Vector3(0, .6, 0), Vector3.ZERO, Color(4, 2.6, 1.2, 1), 1.4, 2.6, .1)
	sparks(p, Vector3.UP, 20, 1.6)
	e(smoke, p, Vector3(0, 2.4, 0), Color(.3, .27, .24, .6), .8, 3, 1.6)


func bounce(p: Vector3, d: Vector3) -> void:
	sparks(p, d, 24, 1.2)
	light(p, 4, 8, .1)
	e(smoke, p, d * 1.5, Color(.45, .42, .38, .5), .3, 1.4, .9)


func pen(p: Vector3, d: Vector3, hatch: Vector3) -> void:
	sparks(p, d, 34, 1.5)
	light(p, 9, 12, .16)
	e(star, p, Vector3.ZERO, Color(4, 2.5, 1.2, 1), 1.4, 2.4, .1)
	for i in n(6):
		e(fire, p, d * 3 + ball(1), Color(2.4, 1.6, 1.0, .9), .5, 1.3, .25)
	for i in n(6):
		after(.12 + i * .13, func(): e(smoke, hatch, Vector3(0, 2.2, 0) + ball(.3), Color(.16, .15, .14, .65), .45, 2.2, 1.9, -.02))


func collapse(p: Vector3, hx: float, hz: float) -> void:
	for w in 8:
		after(w * .5, func():
			for i in n(7 - w * .6):
				var o := Vector3(r.randf_range(-hx, hx), r.randf_range(0, 2.5), r.randf_range(-hz, hz))
				e(smoke, p + o, Vector3(o.x * .5, r.randf_range(.4, 1.6), o.z * .5), Color(.55, .50, .45, .6), 1.8, r.randf_range(4.5, 7.5), r.randf_range(4, 8), -.004))
	for i in n(24):
		var o := Vector3(r.randf_range(-hx, hx), r.randf_range(.5, 2.5), r.randf_range(-hz, hz))
		e(clod, p + o, Vector3(o.x * .8, r.randf_range(2, 6), o.z * .8), EARTH * 1.4, .5, .9, 1.4, 1.0)


func smoke_screen(p: Vector3, dur: float) -> void:
	var steps := int(dur * 5)
	for i in steps:
		after(i * .2 * .82, func():
			if dens < .6 and i % 2:
				return
			var o := Vector3(r.randfn(0, 1.9), .4, r.randfn(0, 1.9))
			e(smoke, p + o, Vector3(o.x * .18, r.randf_range(.25, .6), o.z * .18), Color(.74, .72, .70, .85), 1.6, r.randf_range(5.0, 7.0), r.randf_range(4, 6.5), 0))


func track_dust(p: Vector3, back: Vector3, k: float) -> void:
	e(smoke, p + Vector3(0, .15, 0), back * r.randf_range(.5, 1.6) + Vector3(r.randfn(0, .3), r.randf_range(.4, 1.1), r.randfn(0, .3)), Color(DUST, .30 * k), .5, r.randf_range(2.2, 3.8), r.randf_range(1.4, 2.6), .0)


func exhaust(p: Vector3, k: float) -> void:
	var g := lerpf(.30, .06, k)
	e(smoke, p, Vector3(r.randfn(0, .2), .8 + k, r.randfn(0, .2) + .3), Color(g, g, g, .16 + .45 * k), .15, .8 + 1.1 * k, .8 + k * .8, -.02)


func blood_free_hit(p: Vector3) -> void:
	e(smoke, p, ball(.4) + Vector3(0, .5, 0), Color(.40, .33, .27, .45), .15, .7, .5)


func body_fall(p: Vector3) -> void:
	for i in n(3):
		e(smoke, p + ball(.2) * Vector3(1, 0, 1), Vector3(r.randfn(0, .5), .4, r.randfn(0, .5)), Color(DUST, .25), .3, 1.1, .9)
