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
	sh.code = "shader_type spatial; render_mode cull_disabled, diffuse_lambert_wrap; uniform vec3 col : source_color = vec3(.5); void vertex(){ float k = UV.x; VERTEX.z += sin(TIME*5.0 - k*7.0)*.16*k; VERTEX.y += -.22*k*k + sin(TIME*3.7 - k*4.0)*.05*k; } uniform int who = -1; float star(vec2 p){ float a = atan(p.x, p.y); float k = 6.28318/5.0; float s = abs(fract(a/k + .5) - .5)*k; return length(p)*(cos(s) + sin(s)*.95); } void fragment(){ vec3 c = col; vec2 p = (UV - .5)*vec2(2.1, 1.3); if (!FRONT_FACING) p.x = -p.x; if (who == 0) { c = mix(vec3(.72,.50,.10), c, smoothstep(.20,.215, star(p + vec2(.55,.22)))); } if (who == 1) { vec2 q = abs(p); float o = min(max(q.x-.40, q.y-.135), max(q.x-.135, q.y-.40)); float i = min(max(q.x-.40, q.y-.085), max(q.x-.085, q.y-.40)); c = mix(vec3(.80), c, smoothstep(-.004,.004,o)); c = mix(vec3(.02), c, smoothstep(-.004,.004,i)); } ALBEDO = c*(.86+.14*sin(UV.x*22.0 - TIME*5.0)); ROUGHNESS=.9; BACKLIGHT = c*.5; }"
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
				if Sfx.on:
					var a := AudioStreamPlayer3D.new()
					var s: AudioStreamOggVorbis = load("res://assets/audio/%s.ogg" % ("engine_diesel" if u.side == 0 else "engine_petrol"))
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
			for i in 10:
				fx.e(fx.smoke, v.position + Vector3(randf_range(-4, 4), .3, randf_range(-3, 3)), Vector3(0, .8, 0), Color(Fx.DUST, .3), .8, 3, 1.6)
		"shot":
			_shot(d)
		"cannon":
			var v: UnitView.TankV = tanks.get(d.u.uid)
			if v == null:
				return
			v.fire()
			var mz := v.muzzle.global_position if v.muzzle else v.global_position + Vector3(0, 2, 0)
			var dr := Vector3(-sin(d.u.yaw + d.u.turret), 0, -cos(d.u.yaw + d.u.turret))
			fx.cannon(mz, dr, gpos(Vector2(mz.x, mz.z)), d.u.def.heavy)
			fx.shell_trail(mz, gpos(d.at, .4 if d.target is Sim.Squad or not d.hit else 1.5), d.u.side == 1)
			Sfx.play("tank_heavy" if d.u.def.heavy else "tank", mz)
			fx.after(1.2, func(): Sfx.play("reload", mz))
			if cam:
				_near(mz, 26, .25)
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
			fx.blast(p, d.r, d.kind)
			Sfx.play("explosion", p, {"grenade": -5.0, "shell": -1.0, "arty": 2.0, "big": 5.0}.get(d.kind, 0.0))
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
				if d.p.k in ["pole", "lamp_post", "birch_1", "birch_2", "birch_3", "snag_1", "snag_2"]:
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
	if s is Array and v.b.bdef.kind == "hq":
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
		from = s.muzzle.global_position if s.muzzle and s.ap.active else s.position + Vector3(0, 1.2 if d.m.stance == 0 else .85 if d.m.stance == 1 else .35, 0) + dir * .7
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
	if d.w.burst == 1 and randf() < .3:
		fx.after(.7, func(): Sfx.play("bolt", from))
	var to := gpos(d.at)
	if d.hit:
		to.y += .9 if d.t is Sim.Squad else 1.5
	else:
		to += Vector3(randfn(0, 1.0), 0, randfn(0, 1.0)) + dir * randf_range(-.5, 3)
		to.y = b.map.height(to.x, to.z) + .05
	var by_german: bool = d.by.side == 1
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


func _lob(d: Dictionary) -> void:
	var ws := Art.scene("res://assets/models/soldiers/weapons.glb")
	var g: Node3D = ws.get_node_or_null("stick")
	if g == null:
		ws.free()
		return
	ws.remove_child(g)
	g.owner = null
	ws.free()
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
			s.gun.visible = true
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
						Sfx.play("step", s.position)
						if s.speed > 2.5 and randf() < .22 * fx.dens:
							fx.e(fx.smoke, s.position + Vector3(0, .08, 0), Vector3(0, .35, 0), Color(Fx.DUST, .16), .15, .8, .8)
				elif m.anim == "dig" and on and randf() < dt * 1.1:
					Sfx.play("hammer", s.position)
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
			v.update(dt)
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
		var c := Color(.55, .06, .04) if who == 0 else Color(.34, .37, .40)
		if absf(p.prog) < .05:
			c = Color(.62, .60, .55)
		f.m.set_shader_parameter("col", c)
		f.m.set_shader_parameter("who", who if absf(p.prog) >= .05 else -1)
	fx.update(dt)
