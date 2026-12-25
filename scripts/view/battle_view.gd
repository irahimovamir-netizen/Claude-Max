class_name BattleView
extends Node3D
## Listens to Battle events and shows them. Contains no rules.

var b: Battle
var fx: Fx
var land: TerrainView
var me := 0                     # whose eyes; -1 sees everything
var men := {}                   # Sim.Man -> Soldier
var tanks := {}                 # uid -> TankV
var blds := {}                  # uid -> BuildingV
var bodies: Array = []          # [node, time]
var q := 2
var cam: Camera3D
var tracks: MultiMesh
var steps: MultiMesh
var _ti := 0
var _si := 0
var _mats: Array[ShaderMaterial] = []
var time := 0.0
var alpha := 0.0
var engines := {}
var flags: Array = []
var _shot_n := 0
var daze := 0.0
var paint := {}                 # camouflage of the player's tanks
var _surf: Image
var _todo: Array = []
var _todo_done := false


func setup(battle: Battle, quality: int, side: int) -> void:
	b = battle
	q = quality
	me = side
	land = TerrainView.new()
	add_child(land)
	land.build(b.map, q)
	fx = Fx.new()
	add_child(fx)
	fx.setup(b.map, q)
	Fx.DUST = Color(.50, .42, .33) if land.th.is_empty() else Art.dust.lerp(Color(.5, .47, .43), .45)
	tracks = _marks("track.png", 2600 if q else 1200, 80.0, Vector2(.52, .62))
	steps = _marks("", 1600 if q else 500, 60.0, Vector2(.13, .30))
	b.ev.connect(_on)
	for u in b.units:
		_on("building" if u is Sim.Building else "spawn", {"u": u})
	for f in b.map.info.fires:
		var y := f[1] as float + b.map.height(f[0], f[2])
		var far: bool = absf(f[2]) > 88
		fx.add_fire(Vector3(f[0], y, f[2]), 1.5 if not far else 2.6, -1, 1.5 if not far else 2.0, not far)
	for p in b.points:
		_flag(p)


func _marks(tex: String, n: int, life: float, size: Vector2) -> MultiMesh:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	var p := PlaneMesh.new()
	p.size = size
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/marks.gdshader")
	m.set_shader_parameter("life", life)
	if tex != "":
		m.set_shader_parameter("tex", Art.tex(tex))
	else:
		var g := GradientTexture2D.new()
		g.fill = GradientTexture2D.FILL_RADIAL
		g.fill_from = Vector2(.5, .5)
		g.fill_to = Vector2(.5, 0)
		g.width = 32
		g.height = 64
		var gr := Gradient.new()
		gr.offsets = PackedFloat32Array([0, .7, 1])
		gr.colors = PackedColorArray([Color(.16, .13, .10, .55), Color(.16, .13, .10, .4), Color(.16, .13, .10, 0)])
		g.gradient = gr
		m.set_shader_parameter("tex", g)
	p.material = m
	_mats.append(m)
	mm.mesh = p
	mm.instance_count = n
	for i in n:
		mm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * .001), Vector3(0, -50, 0)))
		mm.set_instance_custom_data(i, Color(-1000, 0, 0, 0))
	var o := MultiMeshInstance3D.new()
	o.multimesh = mm
	o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	o.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	o.custom_aabb = AABB(Vector3(-150, -20, -120), Vector3(300, 60, 240))
	add_child(o)
	return mm


func _print(mm: MultiMesh, i: int, p: Vector2, yaw: float, k: float) -> void:
	var u := b.map.normal(p.x, p.y, .5)
	var f := Vector3(-sin(yaw), 0, -cos(yaw)).slide(u).normalized()
	mm.set_instance_transform(i, Transform3D(Basis(f.cross(u).normalized(), u, -f), Vector3(p.x, b.map.height(p.x, p.y) + .035, p.y)))
	mm.set_instance_custom_data(i, Color(time, k, 0, 0))


func _flag(p: Sim.Point) -> void:
	var n := Node3D.new()
	var at := p.pos + Vector2(3.4, 3.4)
	n.position = b.map.on_ground(at)
	var pole := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = .035
	c.bottom_radius = .06
	c.height = 7.5
	pole.mesh = c
	pole.material_override = Art.box_mat(Color(.33, .31, .28), .7)
	pole.position.y = 3.6
	n.add_child(pole)
	var cloth := MeshInstance3D.new()
	var pl := PlaneMesh.new()
	pl.size = Vector2(2.1, 1.3)
	pl.orientation = PlaneMesh.FACE_Z
	pl.subdivide_width = 14
	pl.subdivide_depth = 3
	cloth.mesh = pl
	var m := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode cull_disabled, diffuse_lambert_wrap; uniform vec3 col : source_color = vec3(.5); void vertex(){ float k = UV.x; VERTEX.z += sin(TIME*5.0 - k*7.0)*.16*k; VERTEX.y += -.22*k*k + sin(TIME*3.7 - k*4.0)*.05*k; } uniform int who = -1; float star(vec2 p){ float a = atan(p.x, p.y); float k = 6.28318/5.0; float s = abs(fract(a/k + .5) - .5)*k; return length(p)*(cos(s) + sin(s)*3.08); } void fragment(){ vec3 c = col; vec2 p = (UV - .5)*vec2(2.1, 1.3); if (!FRONT_FACING) p.x = -p.x; if (who == 0) { c = mix(vec3(.72,.50,.10), c, smoothstep(.26,.275, star(p + vec2(.55,.22)))); } if (who == 2) { c = mix(vec3(.74,.72,.66), c, smoothstep(.46,.475, star(p))); } if (who == 1) { vec2 q = abs(p); float o = min(max(q.x-.40, q.y-.135), max(q.x-.135, q.y-.40)); float i = min(max(q.x-.40, q.y-.085), max(q.x-.085, q.y-.40)); c = mix(vec3(.80), c, smoothstep(-.004,.004,o)); c = mix(vec3(.02), c, smoothstep(-.004,.004,i)); } ALBEDO = c*(.86+.14*sin(UV.x*22.0 - TIME*5.0)); ROUGHNESS=.9; BACKLIGHT = c*.5; }"
	m.shader = sh
	cloth.material_override = m
	cloth.position = Vector3(1.08, 0, 0)
	var h := Node3D.new()
	h.position.y = 1.2
	h.rotation.y = .5
	h.add_child(cloth)
	n.add_child(h)
	add_child(n)
	flags.append({"p": p, "h": h, "m": m})


func gpos(p: Vector2, up := 0.0) -> Vector3:
	return Vector3(p.x, b.map.height(p.x, p.y) + up, p.y)


func shown(u: Sim.Unit) -> bool:
	return me < 0 or u.side == me or u.seen or not u.alive


# ---------------------------------------------------------------- events

func _on(n: String, d: Dictionary) -> void:
	match n:
		"spawn":
			var u: Sim.Unit = d.u
			if u is Sim.Tank:
				var v := UnitView.TankV.new()
				add_child(v)
				v.setup(u)
				tanks[u.uid] = v
				if u.side == me and paint:
					Art.camo(v.mats, paint)
				if Sfx.on:
					var a := AudioStreamPlayer3D.new()
					var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % engine_of(u.def))
					s.loop = true
					a.stream = s
					a.bus = "Battle"
					a.unit_size = 9
					a.max_distance = 160
					a.volume_db = -14
					v.add_child(a)
					a.play(randf() * 3)
					var t := AudioStreamPlayer3D.new()
					var ts: AudioStreamOggVorbis = load("res://assets/audio/tracks.ogg")
					ts.loop = true
					t.stream = ts
					t.bus = "Battle"
					t.unit_size = 8
					t.max_distance = 110
					t.volume_db = -60
					v.add_child(t)
					t.play(randf() * 3)
					engines[u.uid] = [a, t]
			else:
				for m in u.men:
					_man(m, u.def)
		"man_gone":
			_remove(d.m)
		"saved":
			for m in d.u.men:
				_remove(m)
		"trained":
			Sfx.play("engine_start" if d.u is Sim.Tank else "gear", gpos(d.u.pos, 1))
		"refill":
			_man(d.m, d.u.def)
		"building":
			var v := UnitView.BuildingV.new()
			add_child(v)
			v.setup(d.u, b.map.height(d.u.pos.x, d.u.pos.y) - .05)
			blds[d.u.uid] = v
			if d.u.ready:
				_chimney(v)
		"built":
			var v: UnitView.BuildingV = blds[d.u.uid]
			v.grow()
			_chimney(v)
			Sfx.play("hammer", v.position)
			for i in 10:
				fx.e(fx.smoke, v.position + Vector3(randf_range(-4, 4), .3, randf_range(-3, 3)), Vector3(0, .8, 0), Color(Fx.DUST, .3), .8, 3, 1.6)
		"shot":
			_shot(d)
		"cannon":
			_cannon(d)
		"rocket":
			_rocket(d)
		"mortar":
			_mortar(d)
		"recon":
			_plane(d)
		"strike":
			for i in int(d.planes):
				_plane(d, d.at.y + (i - (d.planes - 1) * .5) * 13.0, i * .22)
		"pen":
			var v: UnitView.TankV = tanks.get(d.t.uid)
			if v:
				var o := _hit_node(v, d.from)
				v.hit(d.from, 1.6)
				fx.pen(o, _dir(d.t.pos, d.from), v.node("Hatch").global_position)
				Sfx.play("armor", o, 3)
				Sfx.play("explosion", o, -6)
		"bounce":
			var v: UnitView.TankV = tanks.get(d.t.uid)
			if v:
				var o := _hit_node(v, d.from)
				v.hit(d.from)
				fx.bounce(o, (_dir(d.t.pos, d.from) + Vector3(randf_range(-.8, .8), .8, randf_range(-.8, .8))).normalized())
				Sfx.play("armor", o)
				Sfx.play("ricochet", o, 5)
		"blast":
			var p := gpos(d.at, .1)
			fx.blast(p, d.r, "small" if d.r < 1.0 else d.kind)
			if d.r < 1.0:
				Sfx.play("dirt", p, 6)
				return
			Sfx.play("grenade" if d.kind == "grenade" or d.r < 2 else "explosion", p, {"grenade": 0.0, "shell": -1.0, "mortar": -1.0, "arty": 2.0, "big": 5.0}.get(d.kind, 0.0) - (6.0 if d.r < 2 else 0.0))
			if cam:
				_near(p, 20 + d.r * 2, .6)
				if cam.global_position.distance_to(p) < 24 + d.r:
					Sfx.daze()
					daze = 1.0
		"lob":
			_lob(d)
		"smoke":
			fx.smoke_screen(gpos(d.at), d.t)
		"man_died":
			_death(d)
		"died":
			_died(d.u)
		"crush":
			var i: int = b.map.props.find(d.p)
			if land.prop_nodes.has(i):
				var o: Node3D = land.prop_nodes[i]
				var away := Vector3(d.p.x - d.from.x, 0, d.p.z - d.from.y).normalized()
				var ax := Vector3.UP.cross(away).normalized()
				var tw := create_tween()
				if d.p.k in ["pole", "lamp_post", "birch_1", "birch_2", "birch_3", "snag_1", "snag_2"] or d.p.k.get_slice("_", 0) in ["spruce", "pine", "palm", "willow", "oak", "apple", "poplar"]:
					var from := o.basis
					tw.tween_method(func(a: float): o.basis = Basis(ax, a) * from, 0.0, 1.5, .9).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
				else:
					tw.tween_property(o, "scale", o.scale * Vector3(1.15, .22, 1.15), .25)
				fx.dirt(o.position, true)
				Sfx.play("hammer", o.position, 4)
		"wreck_gone":
			var v: UnitView.TankV = tanks.get(d.u.uid)
			if v:
				tanks.erase(d.u.uid)
				var tw := create_tween()
				tw.tween_property(v, "sinking", 3.0, 7.0)
				tw.parallel().tween_property(v, "position:y", v.position.y - 3.0, 7.0)
				tw.tween_callback(v.queue_free)


func _dir(a: Vector2, z: Vector2) -> Vector3:
	var v := (z - a).normalized()
	return Vector3(v.x, .25, v.y).normalized()


func _hit_node(v: UnitView.TankV, from: Vector2) -> Vector3:
	var best := v.global_position + Vector3(0, 1.3, 0)
	var bd := 1e9
	for i in 4:
		var n := v.node("Hit%d" % i)
		var dd := Vector2(n.global_position.x, n.global_position.z).distance_to(from)
		if n != v and dd < bd:
			bd = dd
			best = n.global_position
	return best


func _near(p: Vector3, rng: float, k: float) -> void:
	var d := cam.global_position.distance_to(p)
	if cam.has_method("shake"):
		cam.shake(k * clampf(1.4 - d / rng, 0, 1))


func _man(m: Sim.Man, def: UnitDef) -> void:
	var s := UnitView.Soldier.new()
	add_child(s)
	s.setup(m, def)
	men[m] = s
	if q == 0:
		for o in Art.meshes(s):
			o.lod_bias = .5
	s.position = gpos(m.pos)


func _chimney(v: UnitView.BuildingV) -> void:
	var s = v.info.get("smoke")
	if s is Array and v.b.bdef.kind in ["hq", "barracks", "hospital"]:
		var g := v.global_transform * Vector3(s[0], s[1], s[2])
		var bld := v.b
		var f := func(self_fn: Callable) -> void:
			if bld.alive:
				fx.e(fx.smoke, g, Vector3(0, .9, 0), Color(.45, .43, .41, .3), .25, 1.9, 3.5, -.02)
				fx.after(.45, self_fn.bind(self_fn))
		f.call(f)


func _shot(d: Dictionary) -> void:
	_shot_n += 1
	var from: Vector3
	var dir := Vector3(d.at.x - d.from.x, 0, d.at.y - d.from.y).normalized()
	if d.m:
		var s: UnitView.Soldier = men.get(d.m)
		if s == null:
			return
		s.shot(d.w.burst > 1)
		var bar := s.barrel()
		from = bar.global_position if bar and s.ap.active else s.position + Vector3(0, 1.2 if d.m.stance == 0 else .85 if d.m.stance == 1 else .35, 0) + dir * .7
	elif d.by is Sim.Tank and tanks.has(d.by.uid):
		var v: UnitView.TankV = tanks[d.by.uid]
		from = (v.muzzle.global_position - v.global_position) * .55 + v.global_position + Vector3(0, .25, 0) if v.muzzle else v.global_position + Vector3(0, 2, 0)
	elif blds.has(d.by.uid):
		var v: UnitView.BuildingV = blds[d.by.uid]
		var g = v.info.get("gun")
		from = v.global_transform * Vector3(g[0], g[1], g[2]) if g else v.position + Vector3(0, 1.4, 0) + dir * 3
	else:
		return
	var seen := cam == null or cam.global_position.distance_to(from) < 150
	if seen:
		fx.rifle(from, dir, d.w.burst > 6)
	Sfx.play(d.w.snd, from)
	if d.w.snd in ["rifle", "sniper"]:
		fx.after(.75, func(): Sfx.play("bolt", from))
	elif d.w.snd == "garand" and randf() < .125:
		fx.after(.06, func(): Sfx.play("ping", from))          # the empty clip flies out
	var to := gpos(d.at)
	if d.hit:
		to.y += .9 if d.t is Sim.Squad else 1.5
	else:
		to += Vector3(randfn(0, 1.0), 0, randfn(0, 1.0)) + dir * randf_range(-.5, 3)
		to.y = b.map.height(to.x, to.z) + .05
	var by_german: bool = b.names[d.by.side] != "ussr"
	if d.w.burst > 1 and _shot_n % (3 if d.w.burst > 6 else 5) == 0 or d.w.burst == 1 and randf() < .12:
		fx.tracer(from, to, by_german)
	if not seen:
		return
	var t := from.distance_to(to) / 500.0
	if d.t.is_tank:
		if d.hit:
			fx.after(t, func(): fx.sparks(to, -dir + Vector3.UP * .5, 4, .6))
			if randf() < .25:
				Sfx.play("ricochet", to)
	elif d.t.is_building:
		fx.after(t, func(): fx.dirt(to, true))
	elif d.hit:
		fx.after(t, func(): fx.blood_free_hit(to))
	else:
		fx.after(t, func(): fx.dirt(to))
		if randf() < .2:
			Sfx.play("dirt", to)
		if randf() < .025:
			Sfx.play("ricochet", to)


func _remove(m: Sim.Man) -> void:
	if men.has(m):
		men[m].queue_free()
		men.erase(m)


## Engine by army and weight: Soviet diesels, German petrol V12, American radials and V8.
static func engine_of(d: UnitDef) -> String:
	if d.limit <= 7:
		return "engine_light"
	return {"ussr": "engine_diesel", "usa": "engine_radial", "germany": "engine_petrol"}[d.side]


## Steps sound different on paving, rubble and earth.
func _ground_snd(p: Vector3) -> String:
	if _surf == null:
		_surf = load("res://data/maps/%s_s1.png" % b.map.info.id).get_image()
		if _surf.is_compressed():
			_surf.decompress()
	var m := b.map
	var c := _surf.get_pixel(clampi(int((p.x - m.x0) / m.w * _surf.get_width()), 0, _surf.get_width() - 1), clampi(int((p.z - m.z0) / m.d * _surf.get_height()), 0, _surf.get_height() - 1))
	return "step_rubble" if c.g > .45 else "step_stone" if c.r > .45 else "step"


## Loads what will be needed soon in the background: units in the queues first, then the rest of both armies.
func _warm() -> void:
	if _todo.is_empty() and not _todo_done:
		_todo_done = true
		for n in b.names:
			for d in Defs.by_side[n]:
				if d.kind == "inf":
					_todo.append(d.model)
			for d in Defs.buildings.values():
				if d.side == n:
					_todo.append(d.model)
	if not _todo.is_empty():
		Art.warm(_todo.pop_front())
	for u in b.units:
		if u is Sim.Building and u.alive and not u.queue.is_empty():
			Art.warm(u.queue[0].model)


func _cannon(d: Dictionary) -> void:
	var at: Vector2 = d.u.pos
	var df: Resource
	var yaw: float = d.u.yaw + d.u.turret
	var mz: Vector3
	if d.u is Sim.Tank:
		var v: UnitView.TankV = tanks.get(d.u.uid)
		if v == null:
			return
		df = d.u.def
		v.fire()
		mz = v.muzzle.global_position if v.muzzle else v.global_position + Vector3(0, 2, 0)
		if df.hull_gun:
			yaw = Battle.yaw_of(d.at - at)
	else:
		var v: UnitView.BuildingV = blds.get(d.u.uid)
		if v == null:
			return
		df = d.u.bdef
		v.fire()
		mz = v.muzzle.global_position if v.muzzle else gpos(at, 1.5)
	var dr := Vector3(-sin(yaw), 0, -cos(yaw))
	var small: bool = df.damage < 100
	var big: bool = df.damage >= 230
	var to := gpos(d.at, .4 if d.target is Sim.Squad or not d.hit else 1.5)
	if small:
		fx.rifle(mz, dr, true)
		fx.rifle(mz + dr * .5, dr, true)
		fx.e(fx.star, mz + dr * .4, dr * 2, Color(4, 2.7, 1.4, 1), .9, 1.6, .08)
	else:
		fx.cannon(mz, dr, gpos(Vector2(mz.x, mz.z)), big)
	fx.shell_trail(mz, to, b.names[d.u.side] != "ussr")
	Sfx.cannon(df, mz)
	if df.reload > 2:
		fx.after(minf(1.2, df.reload * .4), func(): Sfx.play("reload", mz))
	if cam and not small:
		_near(mz, 26, .25)


## Bazooka, Panzerschreck, Panzerfaust and the anti-tank rifle.
func _rocket(d: Dictionary) -> void:
	var s: UnitView.Soldier = men.get(d.m)
	if s == null:
		return
	s.shot(false)
	var bar := s.barrel()
	var from := bar.global_position if bar and s.ap and s.ap.active else s.position + Vector3(0, 1.1, 0)
	var to := gpos(d.at, 1.2 if d.hit else .2)
	var dir := (to - from).normalized()
	Sfx.play(d.w.snd, from)
	if d.w.v > 200:
		fx.rifle(from, dir, true)
		fx.e(fx.star, from + dir * .4, dir, Color(4, 2.7, 1.4, 1), .7, 1.4, .08)
		fx.tracer(from, to, false)
		return
	# flash in front, long tongue of smoke behind the shoulder
	fx.e(fx.star, from + dir * .3, dir, Color(4, 2.6, 1.2, 1), .8, 1.5, .1)
	fx.light(from, 5, 10, .15)
	for i in fx.n(12):
		var k := i / 12.0
		fx.e(fx.smoke, from - dir * (1.4 + k * 1.6), -dir * randf_range(3, 11) + fx.ball(.6), Color(.66, .63, .58, randf_range(.3, .5)), .3, randf_range(1.4, 2.8), randf_range(.8, 1.8), -.01)
	var g := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = .02
	c.bottom_radius = .045
	c.height = .5
	g.mesh = c
	g.material_override = Art.box_mat(Color(.16, .17, .11), .6)
	add_child(g)
	g.quaternion = Quaternion(Vector3.UP, dir)
	var tw := create_tween()
	var last := [0.0]
	tw.tween_method(func(t: float):
		g.position = from.lerp(to, t) + Vector3(0, .8 * t * (1 - t), 0)
		if t - last[0] > .06:
			last[0] = t
			fx.e(fx.fire, g.position - dir * .4, -dir * 2, Color(2.6, 1.8, 1.0, .9), .22, .45, .10)
			fx.e(fx.smoke, g.position - dir * .5, fx.ball(.25), Color(.62, .60, .56, .32), .16, .8, 1.1, -.01), 0.0, 1.0, maxf(.08, d.t))
	tw.tween_callback(g.queue_free)


func _mortar(d: Dictionary) -> void:
	var s: UnitView.Soldier = men.get(d.m)
	if s == null:
		return
	var bar := s.barrel()
	var from := bar.global_position if bar and s.ap and s.ap.active else s.position + Vector3(0, 1.0, 0)
	var dir := (Vector3(d.at.x - d.m.pos.x, 0, d.at.y - d.m.pos.y).normalized() + Vector3.UP * 1.7).normalized()
	fx.e(fx.star, from + dir * .2, dir, Color(3.6, 2.4, 1.2, 1), .5, 1.0, .08)
	for i in fx.n(8):
		fx.e(fx.smoke, from + dir * .2, dir * randf_range(1.5, 6) + fx.ball(.4), Color(.62, .59, .55, randf_range(.25, .45)), .2, randf_range(1.0, 1.9), randf_range(.8, 1.6), -.02)
	Sfx.play("mortar", from)
	var at := gpos(d.at, 1)
	if d.t > 1.5:
		fx.after(d.t - 1.1, func(): Sfx.play("whistle", at))


## A light aeroplane crosses the field; flak bursts follow it when the enemy has a gun.
func _plane(d: Dictionary, line := NAN, late := 0.0) -> void:
	var kind := "plane" if is_nan(line) else "bomber" if d.planes > 2 else "attacker"
	var p := Art.scene("res://assets/models/buildings/%s.glb" % kind)
	add_child(p)
	for m in Art.meshes(p):
		m.material_override = Art.solid(m.mesh.surface_get_material(0) if m.mesh.get_surface_count() else null, 0)
	var x := 150.0 if d.side == 0 else -150.0
	var z := randf_range(-25, 25) if is_nan(line) else line
	p.position = Vector3(x * 1.3, 30, z)
	p.rotation.y = b.side_yaw(d.side)
	var snd: AudioStreamPlayer3D
	if Sfx.on:
		snd = AudioStreamPlayer3D.new()
		var s: AudioStreamOggVorbis = load("res://assets/audio/plane.ogg")
		s.loop = true
		snd.stream = s
		snd.bus = "Battle"
		snd.unit_size = 34
		snd.max_distance = 500
		snd.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_IDLE_STEP
		p.add_child(snd)
		snd.play()
	var prop := p.find_child("Gun", true, false) as Node3D
	var last := [0.0]
	var fly := func(t: float) -> void:
		var k := t * 1.0
		var turn := smoothstep(.42, .72, t) if d.shot else 0.0
		p.position = Vector3(x - signf(x) * 300 * (k if not d.shot else minf(k, .42 + (k - .42) * .5)), 27 + sin(t * 9) * .8, z + turn * 90)
		p.rotation = Vector3(0, b.side_yaw(d.side) + turn * 1.5 * signf(x) * -1, sin(t * 11) * .05 - turn * (1 - turn) * 2.4)
		if prop:
			prop.rotation.z = t * 900
		if d.shot and t > .22 and t - last[0] > .018 and t < .8:
			last[0] = t
			var o := p.position + fx.ball(5) + Vector3(0, randf_range(-2, 2), 0)
			fx.e(fx.star, o, Vector3.ZERO, Color(4, 2.6, 1.2, 1), 1.2, 2.2, .1)
			for i in 4:
				fx.e(fx.smoke, o + fx.ball(.4), fx.ball(.6), Color(.12, .11, .10, .75), .7, 2.4, 2.6, -.004)
			Sfx.play("grenade", o, -4)
	var tw := create_tween()
	if late > 0:
		tw.tween_interval(late)
	tw.tween_method(fly, 0.0, 1.0, d.get("fly", 14.0))
	tw.tween_callback(p.queue_free)


func _lob(d: Dictionary) -> void:
	var g := UnitView.Soldier.weapon({"ussr": "rgd33", "usa": "mk2", "germany": "stick"}[b.names[d.side]] if d.kind == "grenade" else "stick")
	if g == null:
		return
	add_child(g)
	var a := gpos(d.from, 1.7)
	var z := gpos(d.at, .1)
	var h := 1.6 + a.distance_to(z) * .16
	var tw := create_tween()
	tw.tween_method(func(t: float):
		g.position = a.lerp(z, t) + Vector3(0, 4 * h * t * (1 - t), 0)
		g.rotation = Vector3(t * 17, 1, t * 5), 0.0, 1.0, maxf(.2, d.fl))
	tw.tween_callback(g.queue_free)


func _death(d: Dictionary) -> void:
	var s: UnitView.Soldier = men.get(d.m)
	if s == null:
		return
	men.erase(d.m)
	if s.ap:
		s.ap.active = true
		var a: String = "die_prone" if d.m.stance == 2 and not d.m.moving else ["die_back", "die_front", "die_side"][randi() % 3]
		s.ap.speed_scale = 1.0
		s.ap.play(a, .08)
		if s.tool:
			s.tool.visible = false
		if s.gun:
			s.gun.visible = true
		if s.stand:
			s.stand.queue_free()
			s.stand = null
	# ids, not nodes: a lambda that holds a freed node prints an error
	var sid := s.get_instance_id()
	fx.after(.7, func(): if is_instance_id_valid(sid): fx.body_fall(instance_from_id(sid).position))
	if d.blast:
		var v := Vector3(d.m.pos.x - d.from.x, 0, d.m.pos.y - d.from.y).normalized() * randf_range(.6, 2.0)
		var p := s.position
		var tw := create_tween()
		tw.tween_method(func(t: float): if is_instance_id_valid(sid): instance_from_id(sid).position = p + v * t + Vector3(0, 2.2 * t * (1 - t), 0), 0.0, 1.0, .5)
	bodies.append([s, time + 45.0])
	while bodies.size() > (14 if q == 0 else 36):
		bodies.pop_front()[0].queue_free()


func _died(u: Sim.Unit) -> void:
	if u is Sim.Tank:
		var v: UnitView.TankV = tanks.get(u.uid)
		if v == null:
			return
		var p := v.global_position
		fx.blast(p + Vector3(0, 1, 0), 5, "small")
		Sfx.play("explosion", p, 4)
		_near(p, 40, .7) if cam else null
		var f := v.node("Fire")
		var fid := f.get_instance_id()
		fx.add_fire(func(): return instance_from_id(fid).global_position if is_instance_id_valid(fid) else p, 1.7, 48, 1.7)
		var h := v.node("Hatch").get_instance_id()
		for i in 12:
			fx.after(i * .16, func(): if is_instance_id_valid(h): fx.e(fx.fire, instance_from_id(h).global_position + Vector3(0, .5, 0), Vector3(0, 7, 0), Color(2.6, 1.9, 1.2, .95), .7, 2.3, .4))
		if engines.has(u.uid):
			for a in engines[u.uid]:
				a.queue_free()
			engines.erase(u.uid)
	elif u is Sim.Building:
		var v: UnitView.BuildingV = blds.get(u.uid)
		if v == null:
			return
		if v.scaffold:
			v.scaffold.queue_free()
			v.scaffold = null
		fx.collapse(v.position, u.bdef.half.x, u.bdef.half.y)
		Sfx.play("collapse", v.position)
		Sfx.play("explosion", v.position)
		_near(v.position, 50, .8) if cam else null
		if u.ready:
			fx.add_fire(v.position + Vector3(0, .6, 0), 1.6, 55, 1.4)
		if u.bdef.kind == "fuel" and u.ready:
			for i in 4:
				fx.add_fire(v.position + Vector3(randf_range(-2.4, 2.4), .4, randf_range(-2.2, 2.2)), 1.9, 50, 1.8, i == 0)


# ---------------------------------------------------------------- every frame

func frame(dt: float, al: float) -> void:
	alpha = al
	time += dt
	daze = maxf(0, daze - dt * .7)
	for m in _mats:
		m.set_shader_parameter("now", time)
	var fr := Engine.get_process_frames()
	for u in b.units:
		if u is Sim.Squad:
			var vis := shown(u)
			for m in u.men:
				var s: UnitView.Soldier = men.get(m)
				if s == null:
					continue
				s.visible = vis
				if not vis:
					s.position = gpos(m.pos)
					continue
				var on := cam == null or cam.is_position_in_frustum(s.position + Vector3(0, 1, 0)) or fr < 5
				s.update(dt, al, b.map, on)
				if m.moving and on:
					s.step_d += s.speed * dt
					if s.step_d > 1.15:
						s.step_d = 0
						s.foot = -s.foot
						var sd := Battle.fwd(m.yaw).orthogonal() * .11 * s.foot
						_print(steps, _si, Vector2(s.position.x, s.position.z) + sd, m.yaw, 1)
						_si = (_si + 1) % steps.instance_count
						Sfx.play(_ground_snd(s.position), s.position, 3.0 if s.speed > 2.5 else 0.0)
						if randf() < .12:
							Sfx.play("gear", s.position)
						if s.speed > 2.5 and randf() < .22 * fx.dens:
							fx.e(fx.smoke, s.position + Vector3(0, .08, 0), Vector3(0, .35, 0), Color(Fx.DUST, .16), .15, .8, .8)
				elif m.anim == "dig" and u.def.engineer and on and randf() < dt * 1.1:
					Sfx.play("dig" if randf() < .6 else "hammer", s.position)
					fx.dirt(s.position + Vector3(-sin(m.yaw), .1, -cos(m.yaw)) * .9)
	for id in tanks:
		var v: UnitView.TankV = tanks[id]
		var t := v.t
		v.visible = shown(t)
		v.update(dt, al, b.map)
		if not t.alive or not v.visible:
			if engines.has(id):
				for a in engines[id]:
					a.volume_db = -60
			continue
		var sp := absf(t.vel) + absf(t.turning) * 1.2
		if engines.has(id):
			var k := clampf(sp / t.def.speed, 0, 1)
			engines[id][0].pitch_scale = lerpf(engines[id][0].pitch_scale, .8 + .75 * k, minf(1, dt * 3))
			engines[id][0].volume_db = lerpf(-15, -7, k)
			engines[id][1].volume_db = lerpf(-50, -7, clampf(sp / 3, 0, 1))
			engines[id][1].pitch_scale = .7 + .5 * k
		v.print_d += sp * dt
		var f := Battle.fwd(t.yaw)
		var rt := Vector2(-f.y, f.x)
		if v.print_d > .6:
			v.print_d = 0
			for s in [-1, 1]:
				var p: Vector2 = Vector2(v.position.x, v.position.z) + rt * v.half_track * s - f * 2.2 * signf(t.vel + .01)
				_print(tracks, _ti, p, t.yaw, 1)
				_ti = (_ti + 1) % tracks.instance_count
			if absf(t.vel) > 2:
				var kk := clampf(absf(t.vel) / 9, .3, 1)
				for s in [-1, 1]:
					if randf() < fx.dens:
						fx.track_dust(gpos(Vector2(v.position.x, v.position.z) + rt * v.half_track * s - f * 2.6 * signf(t.vel)), Vector3(-f.x, 0, -f.y) * signf(t.vel), kk)
		var load := clampf(v.acc / 4.0, 0, 1)
		if randf() < dt * (3 + 16 * load) * fx.dens:
			for i in 2:
				var n := v.node("Exhaust%d" % i)
				if n != v:
					fx.exhaust(n.global_position, load)
		if t.hp < t.max_hp * .45 and randf() < dt * 7:
			fx.e(fx.smoke, v.node("Fire").global_position, Vector3(0, 1.8, 0), Color(.12, .11, .11, .5), .5, 2.8, 2.4, -.03)
	for id in blds:
		var v: UnitView.BuildingV = blds[id]
		if v.b.alive or not v.ruined:
			v.visible = me < 0 or v.b.side == me or v.b.seen or not v.b.alive
			v.update(dt, al)
	if fr % 40 == 0:
		_warm()
	for i in range(bodies.size() - 1, -1, -1):
		if time > bodies[i][1]:
			var s: Node3D = bodies[i][0]
			s.position.y -= dt * .12
			if time > bodies[i][1] + 5:
				s.queue_free()
				bodies.remove_at(i)
	for f in flags:
		var p: Sim.Point = f.p
		f.h.position.y = lerpf(f.h.position.y, 1.2 + 5.4 * absf(p.prog), minf(1, dt * 2))
		var who := 0 if p.prog < 0 else 1
		var c: Color = {"ussr": Color(.55, .06, .04), "usa": Color(.05, .085, .16), "germany": Color(.34, .37, .40)}[b.names[who]]
		if absf(p.prog) < .05:
			c = Color(.62, .60, .55)
		f.m.set_shader_parameter("col", c)
		f.m.set_shader_parameter("who", ["ussr", "germany", "usa"].find(b.names[who]) if absf(p.prog) >= .05 else -1)
	fx.update(dt)
