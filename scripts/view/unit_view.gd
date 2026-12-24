class_name UnitView
extends RefCounted
## Pictures of single units. BattleView creates and drives them.


class Soldier:
	extends Node3D
	static var lib: AnimationLibrary
	const LOOPS := ["idle", "walk", "run", "run_low", "aim", "kneel", "kneel_aim", "prone_aim", "crawl", "dig", "cower", "fire_auto", "kneel_auto", "prone_auto"]
	var ap: AnimationPlayer
	var man: Sim.Man
	var now := ""
	var hold := 0.0              # a shot is playing until then
	var auto_t := 0.0
	var gun: Node3D
	var tool: Node3D
	var muzzle: Node3D
	var stand: Node3D            # weapon that stands on the ground when its crew stops
	var stand_t := 0.0
	var medic := false
	const CARRY := {"mortar82": "tube", "mortar80": "tube", "mortar60": "tube", "m1919": "m1919_hand"}
	const WOMEN := ["ussr_inf_04", "ussr_inf_08"]
	var step_d := 0.0
	var foot := 1.0
	var tilt := Vector3.UP
	var speed := 0.0

	func setup(m: Sim.Man, def: UnitDef) -> void:
		man = m
		var body := Art.scene(def.model)
		add_child(body)
		var sk: Skeleton3D = body.find_child("Skeleton3D", true, false)
		if sk == null:
			return
		if lib == null:
			var a := Art.scene("res://assets/models/soldiers/anims.glb")
			var p: AnimationPlayer = a.find_child("AnimationPlayer", true, false)
			lib = AnimationLibrary.new()
			for n in p.get_animation_list():
				var an: Animation = p.get_animation(n).duplicate()
				an.loop_mode = Animation.LOOP_LINEAR if n in LOOPS else Animation.LOOP_NONE
				lib.add_animation(n, an)
			a.free()
		ap = AnimationPlayer.new()
		body.add_child(ap)
		ap.root_node = NodePath("..")
		ap.add_animation_library("", lib)
		ap.playback_default_blend_time = .22
		var heads := Art.scene("res://assets/models/soldiers/heads.glb")
		medic = def.role == "medic"
		var face := "Head%d" % (6 + m.look % 2 if def.id in WOMEN else m.look % 6)
		_attach(sk, "head", heads.get_node_or_null(face))
		heads.free()
		var held: String = CARRY.get(m.weapon, m.weapon)
		gun = _attach(sk, "weapon", weapon(held), true)
		if def.engineer:
			tool = _attach(sk, "weapon", weapon("shovel"), true)
		if gun:
			muzzle = gun.get_node_or_null("Muzzle_" + held)
		if CARRY.has(m.weapon):
			stand = weapon(m.weapon)
			if stand:
				stand.visible = false
				stand.top_level = true
				add_child(stand)
		if tool:
			tool.visible = false
		var s := 1.0 + ((m.look / 7) % 7 - 3) * .012
		body.scale = Vector3(s, s, s)
		play("idle")
		ap.seek(randf() * 2.0)

	## A weapon model from one of the two sets, free of its scene.
	static func weapon(k: String) -> Node3D:
		for f in ["weapons", "weapons2"]:
			var ws := Art.scene("res://assets/models/soldiers/%s.glb" % f)
			var n: Node3D = ws.get_node_or_null(k)
			if n:
				ws.remove_child(n)
				n.owner = null
			ws.free()
			if n:
				return n
		return null

	## Barrel end of the weapon in use.
	func barrel() -> Node3D:
		if stand and stand.visible:
			var z := stand.get_node_or_null("Muzzle_" + man.weapon)
			return z if z else stand
		return muzzle

	func _attach(sk: Skeleton3D, bone: String, n: Node, at_bone := false) -> Node3D:
		if n == null:
			return null
		var i := sk.find_bone(bone)
		if i < 0:
			return null
		var ba := BoneAttachment3D.new()
		sk.add_child(ba)
		ba.bone_idx = i
		if n.get_parent():
			n.get_parent().remove_child(n)
		n.owner = null
		ba.add_child(n)
		var rest := sk.get_bone_global_rest(i)
		if at_bone:
			n.transform = Transform3D(rest.basis.inverse(), Vector3.ZERO)
		else:
			n.transform = rest.affine_inverse()
		return n

	func play(a: String, sp := 1.0, blend := .22) -> void:
		if ap == null:
			return
		if now != a:
			now = a
			ap.play(a, blend, sp)
			if tool:
				tool.visible = a == "dig"
				if gun:
					gun.visible = a != "dig"
		else:
			ap.speed_scale = 1.0
			if absf(ap.get_playing_speed() - sp) > .08 and a in LOOPS:
				ap.play(a, -1, sp)

	func shot(burst: bool) -> void:
		if ap == null or man.moving:
			return
		var pre: String = ["", "kneel_", "prone_"][man.stance]
		if burst:
			auto_t = .28
			if not now.ends_with("auto"):
				play("fire_auto" if pre == "" else pre + "auto", 1.0, .06)
		else:
			now = ""
			play("fire" if pre == "" else pre + "fire", 1.0, .05)
			hold = .8

	func update(dt: float, alpha: float, map: MapData, on_screen: bool) -> void:
		var p := man.prev.lerp(man.pos, alpha)
		var y := map.height(p.x, p.y)
		position = Vector3(p.x, y, p.y)
		rotation.y = lerp_angle(rotation.y, man.yaw, minf(1, dt * 12))
		if ap == null:
			return
		ap.active = on_screen
		if man.anim.begins_with("prone") or man.anim == "crawl":
			tilt = tilt.lerp(map.normal(p.x, p.y, .8), minf(1, dt * 5)).normalized()
		else:
			tilt = tilt.lerp(Vector3.UP, minf(1, dt * 5)).normalized()
		var b := Basis(Vector3.UP, rotation.y)
		var fw := (-b.z).slide(tilt).normalized()
		basis = Basis(fw.cross(tilt).normalized(), tilt.normalized(), -fw)
		if stand:
			_place_stand(dt, map)
		hold -= dt
		auto_t -= dt
		var v := man.prev.distance_to(man.pos) / Battle.STEP
		speed = lerpf(speed, v, minf(1, dt * 8))
		if man.busy > 0:
			play("throw")
		elif man.moving:
			hold = 0
			match man.anim:
				"crawl":
					play("crawl", clampf(speed / .75, .4, 1.6))
				"run_low":
					play("run_low", clampf(speed / 3.2, .5, 1.5))
				_:
					play("run" if speed > 2.4 else "walk", clampf(speed / (3.86 if speed > 2.4 else 1.48), .5, 1.6))
		elif hold > 0 or auto_t > 0:
			pass
		elif (stand and stand.visible and man.w.has("mortar") or medic) and not man.anim.begins_with("prone") and man.anim != "cower":
			play("kneel")
		else:
			play(man.anim)

	func _place_stand(dt: float, map: MapData) -> void:
		stand_t = 0.0 if man.moving or man.hp <= 0 else stand_t + dt
		var on := stand_t > .7
		if on and not stand.visible:
			var f := Battle.fwd(man.yaw)
			var at := man.pos + f * (.75 if man.w.has("mortar") else .62)
			stand.global_transform = Transform3D(Basis(Vector3.UP, man.yaw), Vector3(at.x, map.height(at.x, at.y), at.y))
		elif on:
			stand.global_rotation.y = lerp_angle(stand.global_rotation.y, man.yaw, minf(1, dt * 4))
		stand.visible = on
		if gun:
			gun.visible = not on


class TankV:
	extends Node3D
	var t: Sim.Tank
	var hull: Node3D
	var turret: Node3D
	var gun: Node3D
	var muzzle: Node3D
	var mats: Array[ShaderMaterial] = []
	var roll := [[], []]        # left, right materials that scroll
	var sc := [0.0, 0.0]
	var recoil := 0.0
	var rock := Vector2.ZERO    # pitch, roll spring
	var rock_v := Vector2.ZERO
	var up := Vector3.UP
	var acc := 0.0
	var last_v := 0.0
	var half_track := 1.2
	var burn := 0.0
	var model: Node3D
	var base_gun := Vector3.ZERO
	var sinking := 0.0
	var print_d := 0.0
	var hull_shot := false

	func setup(u: Sim.Tank) -> void:
		t = u
		model = Art.scene(u.def.model)
		add_child(model)
		var j := Art.meta(u.def.model.trim_suffix(".glb") + ".json")
		hull = model.find_child("Hull", true, false)
		turret = model.find_child("Turret", true, false)
		gun = model.find_child("Gun", true, false)
		muzzle = model.find_child("Muzzle", true, false)
		if j.has("muzzle2"):                # M3 Lee: the 75 mm gun sits in the hull, not in the turret
			muzzle = Node3D.new()
			muzzle.position = Vector3(j.muzzle2[0], j.muzzle2[1], j.muzzle2[2])
			add_child(muzzle)
			hull_shot = true
		if gun:
			base_gun = gun.position
		for m in Art.meshes(model):
			var mode := 0
			if m.name.begins_with("Track"):
				mode = 1
			elif m.name.begins_with("Wheels"):
				mode = 2
			var s := Art.solid(m.mesh.surface_get_material(0) if m.mesh.get_surface_count() else null, mode)
			if mode and not j.is_empty():
				feed(s, j, m.name)
				roll[0 if m.name.ends_with("L") else 1].append(s)
				if mode == 1:
					half_track = maxf(absf(m.mesh.get_aabb().get_center().x), .9)
			m.material_override = s
			m.extra_cull_margin = .5
			mats.append(s)

	## Tells the shader where the wheels are and how the track loop runs.
	static func feed(s: ShaderMaterial, j: Dictionary, _n: String) -> void:
		var p := PackedVector2Array()
		for q in j.path:
			p.append(Vector2(q[0], q[1]))
		var w := PackedVector3Array()
		for q in j.wheels:
			w.append(Vector3(q[0], q[1], q[2]))
		w.resize(24)
		s.set_shader_parameter("path", p)
		s.set_shader_parameter("wheels", w)
		s.set_shader_parameter("track_len", j.track_length)

	func node(n: String) -> Node3D:
		var x: Node3D = model.find_child(n, true, false)
		return x if x else self

	func fire() -> void:
		recoil = 0.0 if hull_shot else 1.0
		var a := t.turret if not hull_shot else 0.0
		rock_v += Vector2(cos(a), sin(a)) * (.55 if not t.def.heavy else .38)

	func hit(from: Vector2, k := 1.0) -> void:
		var a := angle_difference(t.yaw, Battle.yaw_of(from - t.pos))
		rock_v += Vector2(cos(a), sin(a)) * .35 * k

	func update(dt: float, alpha: float, map: MapData) -> void:
		var p := t.prev.lerp(t.pos, alpha)
		var yaw := lerp_angle(t.prev_yaw, t.yaw, alpha)
		var f := Vector2(-sin(yaw), -cos(yaw))
		var r := Vector2(-f.y, f.x)
		var ph := map.height(p.x + f.x * 2, p.y + f.y * 2)
		var pb := map.height(p.x - f.x * 2, p.y - f.y * 2)
		var pl := map.height(p.x - r.x * 1.2, p.y - r.y * 1.2)
		var pr := map.height(p.x + r.x * 1.2, p.y + r.y * 1.2)
		var n := Vector3(r.x * 2.4, pr - pl, r.y * 2.4).cross(Vector3(f.x * 4, ph - pb, f.y * 4)).normalized()
		up = up.lerp(n, minf(1, dt * 7)).normalized()
		var a := (t.vel - last_v) / maxf(dt, .001)
		last_v = t.vel
		acc = lerpf(acc, clampf(a, -9, 9), minf(1, dt * 5))
		var left := dt                  # small steps: a spring explodes on long frames
		while left > 0:
			var h := minf(left, .02)
			rock_v += (-rock * 62 - rock_v * 6.5) * h
			rock += rock_v * h
			left -= h
		var fw := Vector3(f.x, 0, f.y).slide(up).normalized()
		var b := Basis(fw.cross(up).normalized(), up, -fw)
		b = b * Basis(Vector3.RIGHT, rock.x * .5 + acc * .0045) * Basis(Vector3.BACK, -rock.y * .4)
		transform = Transform3D(b, Vector3(p.x, (ph + pb + pl + pr) * .25 - sinking, p.y))
		if turret:
			turret.rotation.y = lerp_angle(t.prev_turret, t.turret, alpha)
		recoil = move_toward(recoil, 0, dt * (9.0 if recoil > .75 else .95))
		if gun:
			gun.position = base_gun + Vector3(0, 0, .42 * smoothstep(0, .75, recoil))
		if t.alive:
			var v := [t.vel + t.turning * half_track * 1.0, t.vel - t.turning * half_track * 1.0]
			# yaw grows to the left: the right track runs faster
			for i in 2:
				sc[i] += v[1 - i] * dt
				for m: ShaderMaterial in roll[i]:
					m.set_shader_parameter("scroll", fposmod(sc[i], 3000.0))
		else:
			burn = minf(1, burn + dt * .22)
			for m in mats:
				m.set_shader_parameter("burn", burn)


class BuildingV:
	extends Node3D
	var b: Sim.Building
	var mats: Array[ShaderMaterial] = []
	var model: Node3D
	var info: Dictionary
	var scaffold: Node3D
	var fall := 0.0
	var ruined := false
	var gun: Node3D
	var barrel: Node3D
	var muzzle: Node3D
	var recoil := 0.0
	var rest := Vector3.ZERO

	func setup(u: Sim.Building, y: float) -> void:
		b = u
		position = Vector3(u.pos.x, y, u.pos.y)
		rotation.y = u.yaw
		model = Art.scene(u.bdef.model)
		add_child(model)
		info = Art.meta(u.bdef.model.trim_suffix(".glb") + ".json")
		var h: float = info.get("height", 3.0)
		for m in Art.meshes(model):
			var s := Art.solid(m.mesh.surface_get_material(0) if m.mesh.get_surface_count() else null, 3)
			s.set_shader_parameter("top", minf(h, 5.5))
			s.set_shader_parameter("dust", .25)
			m.material_override = s
			m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
			mats.append(s)
		gun = model.find_child("Gun", true, false)
		barrel = model.find_child("Barrel", true, false)
		muzzle = model.find_child("Muzzle", true, false)
		if barrel:
			rest = barrel.position
		if not u.ready:
			_scaffold()
		grow()

	func fire() -> void:
		recoil = 1.0

	func _scaffold() -> void:
		scaffold = Node3D.new()
		add_child(scaffold)
		var wood := Art.box_mat(Color(.30, .21, .13))
		var hx := b.bdef.half.x + .5
		var hz := b.bdef.half.y + .5
		var pole := func(a: Vector3, c: Vector3, w: float):
			var m := MeshInstance3D.new()
			var bx := BoxMesh.new()
			bx.size = Vector3(w, a.distance_to(c), w)
			m.mesh = bx
			m.material_override = wood
			var d := (c - a).normalized()
			var q := Quaternion(Vector3.UP, d) if absf(d.y) < .999 else Quaternion.IDENTITY
			m.transform = Transform3D(Basis(q), (a + c) * .5)
			scaffold.add_child(m)
		for sx in [-1, 1]:
			for i in 4:
				var z := lerpf(-hz, hz, i / 3.0)
				pole.call(Vector3(sx * hx, -.2, z), Vector3(sx * hx, 2.7, z), .10)
			for y in [1.1, 2.3]:
				pole.call(Vector3(sx * hx, y, -hz), Vector3(sx * hx, y, hz), .07)
			pole.call(Vector3(sx * hx, .1, -hz), Vector3(sx * hx, 2.3, hz), .06)
		for y in [1.1, 2.3]:
			pole.call(Vector3(-hx, y, -hz), Vector3(hx, y, -hz), .07)

	func grow() -> void:
		var g: float = b.progress
		for m in mats:
			m.set_shader_parameter("grow", 1.0 if b.ready else .06 + g * .94)
		if b.ready and scaffold:
			scaffold.queue_free()
			scaffold = null

	func update(dt: float, alpha := 1.0) -> void:
		if gun and b.alive:
			gun.rotation.y = lerp_angle(b.prev_turret, b.turret, alpha)
			recoil = move_toward(recoil, 0, dt * (9.0 if recoil > .75 else 1.3 if b.bdef.clip == 0 else 6.0))
			barrel.position = rest + Vector3(0, 0, (.5 if b.bdef.clip == 0 else .16) * smoothstep(0, .75, recoil))
		if b.alive:
			if not b.ready or scaffold:
				grow()
			var k := clampf((.62 - b.hp / b.max_hp) * 1.1, 0, .6) if b.ready else 0.0
			for m in mats:
				m.set_shader_parameter("burn", k)
		elif not ruined:
			fall += dt
			for m in mats:
				m.set_shader_parameter("burn", minf(1, .6 + fall * .3))
			# caves in: sinks and flattens, rubble stays
			var k := smoothstep(0, 1.6, fall)
			model.scale.y = lerpf(1, .30, k)
			model.position.y = -.15 * k
			model.rotation.z = sin(b.uid) * .05 * k
			if fall > 2:
				ruined = true
