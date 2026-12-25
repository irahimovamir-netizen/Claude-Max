class_name Game
extends Node3D
## One battle on the screen: runs the rules, draws them, turns mouse and fingers into orders.

signal finished(what: String)       # menu, again, next, campaign, shop

var b: Battle
var view: BattleView
var rig: Rig
var hud: Hud
var over: Overlay
var ui: CanvasLayer
var bots: Array = []
var me := 0
var sel: Array = []
var mode := ""
var place_def: BuildingDef
var place_yaw := 0.0
var cursor := Vector2.INF
var hover: Sim.Unit
var pings: Array = []
var box_on := false
var box_mode := false
var box_a := Vector2.ZERO
var box_b := Vector2.ZERO
var ui_scale := 1.0
var hud_on := true
var speed := 1.0
var running := true
var post: ColorRect
var _acc := 0.0
var _down := false
var _mid := false
var _turnd := false
var _last_r := -1000
var _last_l := -1000
var _fingers := {}
var _tap := false
var _pinch := 0.0
var _pang := 0.0
var _run := false
var _hudt := 0.0
var pause: Control
var ended := false
var groups := {}
var mission := {}
var lvl := 1


## opt: {map: id, mission: record, rules: what Battle takes as `extra`}
func setup(side: int, level: int, quality: int, with_hud := true, armies := ["ussr", "germany"], opt := {}) -> void:
	me = side
	hud_on = with_hud
	lvl = level
	mission = opt.get("mission", {})
	b = Battle.new(MapData.new(opt.get("map", "map_04")), 0, armies, opt.get("rules", {}))
	Look.armies(armies)
	for i in 2:
		if i != side:
			bots.append(Bot.new(b, i, level if side >= 0 else 1))
	view = BattleView.new()
	add_child(view)
	view.paint = opt.get("camo", {})
	view.setup(b, quality, side)
	rig = Rig.new()
	rig.map = b.map
	add_child(rig)
	rig.current = true
	view.cam = rig
	if side == 1:
		rig.jump(Vector2(-62, 0), 44, -PI / 2 + PI)
	else:
		rig.jump(Vector2(58, 0), 44, PI / 2)
	ui = CanvasLayer.new()
	add_child(ui)
	ui_scale = 1.15 if Cfg.phone else 1.0
	post = ColorRect.new()
	post.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	post.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var pm := ShaderMaterial.new()
	pm.shader = load("res://shaders/post.gdshader")
	pm.set_shader_parameter("grain", .03 if quality > 0 else 0.0)
	post.material = pm
	post.visible = quality > 0
	ui.add_child(post)
	if with_hud:
		over = Overlay.new()
		over.g = self
		ui.add_child(over)
		hud = Hud.new()
		ui.add_child(hud)
		hud.setup(self)
		b.ev.connect(_event)
		if side >= 0:
			hud.show_hint()


func _physics_process(_d: float) -> void:
	pass


func _process(dt: float) -> void:
	if b == null:
		return
	dt = minf(dt, .1)
	if running:
		_acc += dt * speed
		var n := 0
		while _acc >= Battle.STEP and n < 6:
			_acc -= Battle.STEP
			n += 1
			for q in bots:
				q.step(Battle.STEP)
			b.step()
		if n == 6:
			_acc = 0
		view.frame(dt * speed, clampf(_acc / Battle.STEP, 0, 1))
	_camera(dt)
	rig.update(dt)
	Sfx.ear = rig.global_position.lerp(Vector3(rig.at.x, 2, rig.at.y), .45)
	if post.visible:
		post.material.set_shader_parameter("daze", view.daze)
	for i in range(pings.size() - 1, -1, -1):
		pings[i][2] -= dt * 1.1
		if pings[i][2] <= 0:
			pings.remove_at(i)
	sel = sel.filter(func(u): return u.alive)
	if hud:
		if not Cfg.phone:
			cursor = rig.ground(get_viewport().get_mouse_position())
			hover = unit_at(get_viewport().get_mouse_position()) if Engine.get_process_frames() % 4 == 0 else hover
		_hudt -= dt
		if _hudt <= 0:
			_hudt = .12
			hud.refresh()


# ---------------------------------------------------------------- camera

func _camera(dt: float) -> void:
	if hud == null or not running:
		return
	var v := Vector2.ZERO
	if Input.is_physical_key_pressed(KEY_A) or Input.is_physical_key_pressed(KEY_LEFT):
		v.x -= 1
	if Input.is_physical_key_pressed(KEY_D) or Input.is_physical_key_pressed(KEY_RIGHT):
		v.x += 1
	if Input.is_physical_key_pressed(KEY_W) or Input.is_physical_key_pressed(KEY_UP):
		v.y -= 1
	if Input.is_physical_key_pressed(KEY_S) or Input.is_physical_key_pressed(KEY_DOWN):
		v.y += 1
	if Cfg.v.edge and not Cfg.phone and get_window().has_focus() and v == Vector2.ZERO and not _mid:
		var m := get_viewport().get_mouse_position()
		var s := get_viewport().get_visible_rect().size
		if Rect2(Vector2.ZERO, s).has_point(m):
			if m.x < 4: v.x -= 1
			if m.x > s.x - 5: v.x += 1
			if m.y < 4: v.y -= 1
			if m.y > s.y - 5: v.y += 1
	if v != Vector2.ZERO:
		rig.pan(v.normalized() * dt * (10 + rig.want_dist * .9))
	if Input.is_physical_key_pressed(KEY_Q):
		rig.want_yaw += dt * 1.7
	if Input.is_physical_key_pressed(KEY_E):
		rig.want_yaw -= dt * 1.7


# ---------------------------------------------------------------- input

func _unhandled_input(e: InputEvent) -> void:
	if hud == null or ended:
		return
	if e is InputEventScreenTouch or e is InputEventScreenDrag:
		_touch(e)
		return
	if e is InputEventMouse and e.device == InputEvent.DEVICE_ID_EMULATION:
		return
	if e is InputEventKey and e.pressed and not e.echo:
		_key(e)
	elif e is InputEventMouseButton:
		_mouse(e)
	elif e is InputEventMouseMotion:
		if _mid:
			rig.want_yaw -= e.relative.x * .006
			_turnd = true
		elif _down and me >= 0:
			box_b = e.position
			if not box_on and box_a.distance_to(box_b) > 8 and mode == "":
				box_on = true


func _mouse(e: InputEventMouseButton) -> void:
	match e.button_index:
		MOUSE_BUTTON_WHEEL_UP:
			if e.pressed: rig.zoom(.87, rig.ground(e.position))
		MOUSE_BUTTON_WHEEL_DOWN:
			if e.pressed: rig.zoom(1.15)
		MOUSE_BUTTON_MIDDLE:
			_mid = e.pressed
		MOUSE_BUTTON_LEFT:
			if e.pressed:
				_down = true
				box_a = e.position
				box_b = e.position
			elif _down:
				_down = false
				if box_on:
					box_on = false
					_box_pick(e.shift_pressed)
				elif mode != "":
					act(rig.ground(e.position), unit_at(e.position), e.shift_pressed)
				else:
					var dbl := Time.get_ticks_msec() - _last_l < 320
					_last_l = Time.get_ticks_msec()
					click(unit_at(e.position), e.shift_pressed, dbl)
		MOUSE_BUTTON_RIGHT:
			if e.pressed:
				if mode != "":
					set_mode("")
					return
				var u := unit_at(e.position)
				if u and u.side != me:
					order_target(u)
				elif u and u is Sim.Building and not u.ready:
					_help_build(u)
				else:
					var dbl := Time.get_ticks_msec() - _last_r < 340
					_last_r = Time.get_ticks_msec()
					order_ground(rig.ground(e.position), dbl or _run)


func _touch(e: InputEvent) -> void:
	if e is InputEventScreenTouch:
		if e.pressed:
			_fingers[e.index] = e.position
			_tap = _fingers.size() == 1
			if _fingers.size() == 1:
				box_a = e.position
				box_b = e.position
				if mode in ["place", "arty", "screen", "skill"]:
					cursor = rig.ground(e.position)
			elif _fingers.size() == 2:
				box_on = false
				var k := _fingers.values()
				_pinch = k[0].distance_to(k[1])
				_pang = (k[1] - k[0]).angle()
		else:
			_fingers.erase(e.index)
			if box_on:
				box_on = false
				box_mode = false
				_box_pick(false)
			elif _tap and _fingers.is_empty():
				_tap = false
				var p := rig.ground(e.position)
				var u := unit_at(e.position, 46)
				if mode == "place":
					# first tap moves the ghost, second one on it confirms
					var was: Vector2 = get_meta("ghost", Vector2.INF)
					set_meta("ghost", p)
					cursor = p
					if was != Vector2.INF and was.distance_to(p) < 6:
						cursor = was
						act(was, null, false)
				elif mode != "":
					act(p, u, false)
				elif u and u.side == me:
					click(u, false, false)
				elif u:
					order_target(u)
				elif not sel.is_empty():
					var dbl := Time.get_ticks_msec() - _last_r < 380
					_last_r = Time.get_ticks_msec()
					order_ground(p, dbl or _run)
	else:
		if not _fingers.has(e.index):
			return
		_fingers[e.index] = e.position
		if _fingers.size() == 1:
			if box_a.distance_to(e.position) > 14:
				_tap = false
			if _tap:
				return
			if box_mode:
				box_on = true
				box_b = e.position
			else:
				rig.pan(-e.relative * rig.want_dist * .00125)
				rig.at = rig.want_at
		elif _fingers.size() == 2:
			var k := _fingers.values()
			var d: float = k[0].distance_to(k[1])
			var a: float = (k[1] - k[0]).angle()
			if _pinch > 10:
				rig.zoom(clampf(_pinch / maxf(d, 10), .8, 1.25))
			rig.want_yaw += angle_difference(_pang, a)
			rig.pan(-e.relative * rig.want_dist * .0006)
			_pinch = d
			_pang = a


func _key(e: InputEventKey) -> void:
	var k := e.physical_keycode
	if k == KEY_ESCAPE:
		if mode != "":
			set_mode("")
		else:
			toggle_pause()
		return
	if k == KEY_SPACE:
		freeze()
		return
	if me < 0:
		return
	if k >= KEY_0 and k <= KEY_9:
		var n := wrapi(k - KEY_1, 0, 10)
		if e.ctrl_pressed:
			groups[n] = sel.duplicate()
		elif e.shift_pressed:
			pick(groups.get(n, []).filter(func(u): return u.alive))
		elif hud.tab != "build" and n < menu_list(hud.tab).size():
			recruit(menu_list(hud.tab)[n])
		return
	match k:
		KEY_G: command("grenade")
		KEY_F: command("smoke")
		KEY_X: command("stop")
		KEY_R: turn() if mode == "place" else command("attack")
		KEY_Z: fall_back()
		KEY_C: quick_order()
		KEY_T: want_arty()
		KEY_Y: want_screen()
		KEY_U: want_skill()
		KEY_B: hud.show_tab({"call": "tanks", "tanks": "build", "build": "call"}[hud.tab])
		KEY_TAB: select_all()
		KEY_H: rig.want_at = b.home(me)


func toggle_box() -> void:
	box_mode = not box_mode


func turn() -> void:
	place_yaw = wrapf(place_yaw + PI / 4, -PI, PI)


func unit_at(p: Vector2, slack := 26.0) -> Sim.Unit:
	var best: Sim.Unit = null
	var bd := slack
	for u in b.units:
		if not u.alive or not view.shown(u):
			continue
		if u is Sim.Squad:
			for m in u.men:
				var w := view.gpos(m.pos, .9)
				if not rig.is_position_behind(w):
					var d := rig.unproject_position(w).distance_to(p)
					if d < bd:
						bd = d
						best = u
			var pl := view.gpos(u.pos, 2.5)
			if not rig.is_position_behind(pl):
				var d := rig.unproject_position(pl).distance_to(p + Vector2(0, 8))
				if d < bd:
					bd = d
					best = u
		else:
			var w := view.gpos(u.pos, 1.2)
			if rig.is_position_behind(w):
				continue
			var c := rig.unproject_position(w)
			var r := rig.unproject_position(w + rig.global_basis.x * u.radius()).distance_to(c)
			var d := maxf(0, c.distance_to(p) - r) + (6.0 if u is Sim.Building else 1.0)
			if d < bd:
				bd = d
				best = u
	return best


func click(u: Sim.Unit, add: bool, dbl: bool) -> void:
	if u == null:
		if not add:
			pick([])
		return
	if me >= 0 and u.side != me:
		pick([u])
		return
	if dbl and not u is Sim.Building:
		var all := []
		for x in b.units:
			if x.alive and x.side == u.side and x.def == u.def and rig.is_position_in_frustum(view.gpos(x.pos, 1)):
				all.append(x)
		pick(all)
		return
	if add:
		var n := sel.duplicate()
		if n.has(u):
			n.erase(u)
		else:
			n.append(u)
		pick(n)
	else:
		pick([u])


func pick(list: Array) -> void:
	sel = list
	set_mode("")
	if not list.is_empty():
		Sfx.click()
	hud.refresh()


func _box_pick(add: bool) -> void:
	var r := Rect2(box_a, box_b - box_a).abs()
	var got := []
	for u in b.units:
		if u.alive and u.side == me and not u is Sim.Building:
			var w := view.gpos(u.pos, 1)
			if not rig.is_position_behind(w) and r.has_point(rig.unproject_position(w)):
				got.append(u)
	if add:
		for u in sel:
			if not got.has(u):
				got.append(u)
	pick(got)


func select_all() -> void:
	pick(b.units.filter(func(u): return u.alive and u.side == me and not u is Sim.Building and not (u is Sim.Squad and u.def.engineer)))


# ---------------------------------------------------------------- orders

func mine() -> Array:
	return sel.filter(func(u): return u.side == me and u.alive)


func ping(p: Vector2, c: Color) -> void:
	pings.append([p, c, 1.0])


func order_ground(p: Vector2, run: bool, attack := false) -> void:
	if p == Vector2.INF or me < 0:
		return
	var l := mine()
	if l.is_empty():
		return
	Sfx.click("ui_order")
	if l.size() == 1 and l[0] is Sim.Building:
		l[0].rally = p
		ping(p, Look.GOOD)
		return
	l = l.filter(func(u): return not u is Sim.Building)
	if l.is_empty():
		return
	ping(p, Look.AMBER if run else Look.GOOD)
	# keep a loose formation: squads in front, vehicles between them
	var c := Vector2.ZERO
	for u in l:
		c += u.pos
	c /= l.size()
	var dir := (p - c).normalized() if p.distance_to(c) > 3 else Battle.fwd(b.side_yaw(me))
	var side := dir.orthogonal()
	l.sort_custom(func(a, z): return (a.pos - c).dot(side) < (z.pos - c).dot(side))
	for i in l.size():
		var o := (i - (l.size() - 1) * .5) * 7.0
		var row := 0.0
		if l.size() > 5:
			o = (i / 2 - (l.size() / 2 - 1) * .5) * 8.0
			row = -7.0 * (i % 2)
		# vehicles drive where they are told and shoot on the way; only "Attack" makes them halt for a duel
		var how := "advance"
		if run or l[i] is Sim.Tank:
			how = "move"
		if attack:
			how = "advance"
		b.order_move(l[i], p + side * o + dir * row, how)
	_run = false


func order_target(u: Sim.Unit) -> void:
	if me < 0:
		return
	for x in mine():
		b.order_attack(x, u)
	if not mine().is_empty():
		ping(u.pos, Look.RED)
		Sfx.click("ui_order")


func _help_build(u: Sim.Building) -> void:
	for x in mine():
		if x is Sim.Squad and x.def.engineer:
			b.order_site(x, u)
			ping(u.pos, Look.AMBER)


func command(k: String) -> void:
	var l := mine()
	match k:
		"stop":
			for u in l: b.order_stop(u)
		"retreat":
			for u in l:
				b.order_move(u, b.home(me) + Vector2(randf_range(-5, 5), randf_range(-8, 8)), "retreat")
		"run":
			_run = not _run
			hud.warn("m_run" if _run else "cancel")
		_:
			if k == "grenade" and not l.any(func(u): return u is Sim.Squad and u.def.grenade > 0):
				return
			if k == "smoke" and not l.any(func(u): return u is Sim.Squad and u.def.smoke):
				return
			set_mode("" if mode == k else k)
			if mode != "":
				hud.warn("m_" + k)


func set_mode(m: String) -> void:
	mode = m
	set_meta("ghost", Vector2.INF)
	if m == "" and hud:
		cursor = Vector2.INF


func start_place(bd: BuildingDef) -> void:
	if _sappers().is_empty():
		hud.warn("n_sapper")
		return
	if mode == "place" and place_def == bd:
		set_mode("")
		return
	if not b.afford(me, b.price(me, bd)):
		hud.warn("n_res")
		return
	set_mode("place")
	place_def = bd
	hud.warn("m_place_ph" if Cfg.phone else "m_place")
	Art.warm(bd.model)
	place_yaw = b.side_yaw(me)
	if Cfg.phone:
		cursor = rig.at


func _sappers() -> Array:
	var s := mine().filter(func(u): return u is Sim.Squad and u.def.engineer)
	if s.is_empty():
		for u in b.units:
			if u.alive and u.side == me and u is Sim.Squad and u.def.engineer:
				return [u]
	return s


func act(p: Vector2, u: Sim.Unit, keep: bool) -> void:
	if p == Vector2.INF:
		return
	match mode:
		"attack":
			if u and u.side != me:
				order_target(u)
			else:
				order_ground(p, false, true)
			set_mode("")
		"grenade", "smoke":
			var best: Sim.Squad = null
			var why := "n_none"
			for x in mine():
				if x is Sim.Squad and (x.def.grenade > 0 if mode == "grenade" else x.def.smoke):
					if (x.gren_cd if mode == "grenade" else x.smoke_cd) > 0:
						why = "n_wait"
					elif best == null or x.pos.distance_to(p) < best.pos.distance_to(p):
						best = x
			if best:
				why = b.order_throw(best, mode, p)
				ping(p, Look.AMBER)
			if why != "":
				hud.warn(why)
			set_mode("")
		"arty":
			var r := b.can_arty(me)
			if r != "":
				hud.warn("n_" + r)
			else:
				b.order_arty(me, p)
			set_mode("")
		"screen":
			var r := b.can_screen(me)
			if r != "":
				hud.warn("n_" + r)
			else:
				b.order_screen(me, p)
				ping(p, Look.AMBER)
			set_mode("")
		"skill":
			if b.can_skill(me) != "":
				hud.warn("n_wait")
			else:
				b.order_skill(me, p)
				ping(p, Look.AMBER)
			set_mode("")
		"place":
			var s := _sappers()
			if s.is_empty():
				hud.warn("n_sapper")
				set_mode("")
				return
			var r := b.order_build(me, s, place_def, p, place_yaw)
			if r != "":
				hud.warn("n_" + r)
				return
			Sfx.click("ui_order")
			if not keep:
				set_mode("")


func recruit(d: UnitDef) -> void:
	var r := b.train(me, d)
	if r != "":
		hud.warn("n_" + r)
	hud.refresh()


## Units of one page: "call" men, "tanks" vehicles. Rescued crews cannot be called.
func menu_list(page: String) -> Array:
	return Defs.by_side[b.names[me]].filter(func(d): return d.kind == ("tank" if page == "tanks" else "inf") and d.role != "crew" and (b.sides[me].allow.is_empty() or b.sides[me].allow.has(d.id)))


func use_ability() -> void:
	if b.order_ability(me):
		hud.say(Loc.t("ab_" + b.names[me]), Look.AMBER)
		Sfx.click("capture")
	else:
		hud.warn("n_wait")


func want_arty() -> void:
	var r := b.can_arty(me)
	if r != "":
		hud.warn("n_" + r)
	else:
		set_mode("" if mode == "arty" else "arty")
		if mode == "arty":
			hud.warn("m_arty")


## The three support orders ask for a place; a second press takes the order back.
func want_screen() -> void:
	var r := b.can_screen(me)
	if r != "":
		hud.warn("n_" + r)
	else:
		set_mode("" if mode == "screen" else "screen")
		if mode == "screen":
			hud.warn("m_screen")


func want_skill() -> void:
	if b.can_skill(me) != "":
		hud.warn("n_wait")
	elif b.aimed(me):
		set_mode("" if mode == "skill" else "skill")
		if mode == "skill":
			hud.warn("m_skill")
	else:
		b.order_skill(me)


## Everybody goes home, or only the chosen units when some are chosen.
func fall_back() -> void:
	var l := mine().filter(func(u): return not u is Sim.Building)
	if l.is_empty():
		l = b.units.filter(func(u): return u.alive and u.side == me and not u is Sim.Building and not (u is Sim.Squad and u.def.engineer))
	if l.is_empty():
		hud.warn("n_army")
		return
	for u in l:
		b.order_move(u, b.home(me) + Vector2(randf_range(-5, 5), randf_range(-10, 10)), "retreat")
	Sfx.click("ui_order")
	hud.say(Loc.t("e_back") + str(l.size()), Look.AMBER)


## One press: the unit the army needs most among those that can be paid for now.
func quick_order() -> void:
	var have := {}
	var tanks := 0
	var armour := 0
	for u in b.units:
		if not u.alive or u is Sim.Building:
			for d: UnitDef in (u.queue if u is Sim.Building and u.alive and u.side == me else []):
				have[d.role if d.kind == "inf" else "tank"] = have.get(d.role if d.kind == "inf" else "tank", 0) + 1
			continue
		if u.side != me:
			armour += 1 if u.is_tank and u.seen else 0
			continue
		var k: String = "tank" if u.is_tank else u.def.role
		have[k] = have.get(k, 0) + 1
	tanks = have.get("tank", 0)
	var best: UnitDef = null
	var bs := -1e9
	var why := ""
	for d: UnitDef in Defs.by_side[b.names[me]]:
		if d.role == "crew":
			continue
		var no := b.can_train(me, d)
		if no != "":
			if why == "" or no == "res":
				why = no
			continue
		var n: int = have.get("tank" if d.kind == "tank" else d.role, 0)
		var sc := 0.0
		if d.kind == "tank":
			sc = 60.0 - tanks * 12 + b.price(me, d).x * .03
		else:
			sc = {"rifle": 42.0, "mg": 40.0, "assault": 38.0, "sapper": 95.0 if n == 0 else -50.0, "at": 30.0 + armour * 14, "mortar": 30.0, "sniper": 22.0, "medic": 24.0, "officer": 24.0}[d.role] - n * (11.0 if d.role in ["rifle", "mg", "assault"] else 34.0)
		if sc > bs:
			bs = sc
			best = d
	if best == null:
		hud.warn("n_" + why)
		return
	b.train(me, best)
	Sfx.click("ui_order")
	hud.say(Loc.t("e_order") + best.title(), Look.GOOD)
	hud.refresh()


## The battle stands still, orders can still be given.
func freeze() -> void:
	if pause or ended:
		return
	running = not running
	hud.note.text = "" if running else Loc.t("m_freeze")
	hud.hold_note(not running)


func faster() -> void:
	speed = 1.0 if speed > 1.5 else 2.0


func want_recon() -> void:
	var r := b.can_recon(me)
	if r != "":
		hud.warn("n_" + r)
	else:
		b.order_recon(me)


# ---------------------------------------------------------------- messages, pause, end

func _event(n: String, d: Dictionary) -> void:
	match n:
		"capture":
			var nm: String = d.p.info.ru if Loc.ru else d.p.info.en
			if d.to >= 0:
				hud.say("%s%s (%s)" % [Loc.t("e_cap"), nm, Loc.t(b.names[d.to])], Look.side_col(d.to))
				Sfx.click("capture" if d.to == me or me < 0 else "lost")
			elif d.from == me:
				hud.say(Loc.t("e_lost") + nm, Look.AMBER)
				Sfx.click("lost")
		"built":
			if d.u.side == me:
				hud.say(Loc.t("e_built") + d.u.bdef.title())
		"spawn":
			if d.u.side == me and b.time > 1:
				hud.say(Loc.t("e_ready" if d.u.def.role != "crew" or d.u is Sim.Tank else "e_crew") + (d.u.def.title() if d.u.def.role != "crew" or d.u is Sim.Tank else ""))
		"died":
			if d.u.side == me:
				hud.say(Loc.t("e_dead") + (d.u.def.title() if d.u.def else d.u.bdef.title()), Look.RED)
		"panic":
			if d.u.side == me:
				hud.say(Loc.t("e_panic"), Look.AMBER)
		"hq_lost":
			hud.say(Loc.t("e_hq" if d.side == me else "e_ehq"), Look.RED if d.side == me else Look.GOOD)
			Sfx.click("lost")
		"hq_saved":
			if d.side == me:
				hud.say(Loc.t("e_saved"), Look.GOOD)
		"arty":
			if d.side != me and me >= 0:
				hud.say(Loc.t("e_arty"), Look.RED)
		"recon":
			if me >= 0:
				hud.say(Loc.t(("e_recon_shot" if d.shot else "e_recon") if d.side == me else ("e_erecon_shot" if d.shot else "e_erecon")), Look.AMBER)
		"saved":
			if d.u.side == me:
				hud.say(Loc.t("e_crew_ok"), Look.GOOD)
		"skill":
			if me >= 0:
				var g: Dictionary = d.general
				var who: String = Loc.pick(g.name) + ": " + Loc.pick(g.skill)
				hud.say(who if d.side == me else Loc.t("e_ability") + who, Look.GOOD if d.side == me else Look.RED)
				Sfx.click("capture" if d.side == me else "lost")
		"screen":
			if d.side == me:
				hud.say(Loc.t("e_screen"), Look.AMBER)
		"ability":
			if d.side != me and me >= 0:
				hud.say(Loc.t("e_ability") + Loc.t("ab_" + b.names[d.side]), Look.AMBER)
		"win":
			_end(d)


func toggle_pause() -> void:
	if ended:
		return
	if pause:
		pause.queue_free()
		pause = null
		running = true
		return
	running = false
	pause = _panel(Loc.t("pause"), Look.PAPER)
	var v: VBoxContainer = pause.get_meta("v")
	v.add_child(Look.button(Loc.t("resume"), toggle_pause, 26, 300))
	SettingsUi.fps(v)
	SettingsUi.sliders(v)
	v.add_child(Look.button(Loc.t("restart"), func(): finished.emit("again"), 26, 300))
	v.add_child(Look.button(Loc.t("menu"), func(): finished.emit("menu"), 26, 300))


func _panel(t: String, col: Color) -> Control:
	var c := ColorRect.new()
	c.color = Color(.02, .02, .015, .55)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.theme = Look.theme()
	ui.add_child(c)
	var m := CenterContainer.new()
	m.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.add_child(m)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.LINE, 1, 28))
	m.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	p.add_child(v)
	var l := Look.label(t, 52, col, Look.head())
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	c.set_meta("v", v)
	return c


func _end(d: Dictionary) -> void:
	ended = true
	set_mode("")
	var t := Loc.t("win") if d.side == me else Loc.t("lose")
	if me < 0:
		t = "%s %s" % [Loc.t("won"), Loc.t(b.names[d.side])]
	Sfx.click("capture" if d.side == me or me < 0 else "lost")
	var pay := Profile.reward(b, me, d.side == me, lvl, mission) if me >= 0 and Profile.v else {}
	await get_tree().create_timer(2.5).timeout
	var c := _panel(t, Look.GOOD if d.side == me else Look.side_col(d.side))
	var v: VBoxContainer = c.get_meta("v")
	var w := Look.label(Loc.t("why_" + d.why), 24, Look.DIM)
	w.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(w)
	var gr := GridContainer.new()
	gr.columns = 3
	gr.add_theme_constant_override("h_separation", 34)
	v.add_child(gr)
	var row := func(a: String, x: Variant, y: Variant, h := false):
		for i in 3:
			var q := Look.label(str([a, x, y][i]), 24, Look.side_col(i - 1) if h and i else (Look.DIM if i == 0 else Look.PAPER), Look.bold() if i else null)
			q.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER if i else HORIZONTAL_ALIGNMENT_LEFT
			gr.add_child(q)
	row.call("%s %s" % [Loc.t("time"), hud.time_l.text], Loc.t(b.names[0]), Loc.t(b.names[1]), true)
	row.call(Loc.t("tickets"), ceili(b.sides[0].tickets), ceili(b.sides[1].tickets))
	row.call(Loc.t("lost_men"), b.sides[0].lost_men, b.sides[1].lost_men)
	row.call(Loc.t("lost_tanks"), b.sides[0].lost_tanks, b.sides[1].lost_tanks)
	row.call(Loc.t("built"), b.sides[0].built, b.sides[1].built)
	if pay:
		_paid(v, pay)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 8)
	v.add_child(h)
	if mission and d.side == me and mission.id != Profile.missions[-1].id:
		h.add_child(Look.button(Loc.t("next"), func(): finished.emit("next"), 24))
	h.add_child(Look.button(Loc.t("again"), func(): finished.emit("again"), 24))
	if me >= 0:
		h.add_child(Look.button(Loc.t("shop"), func(): finished.emit("shop"), 24))
	h.add_child(Look.button(Loc.t("campaign") if mission else Loc.t("menu"), func(): finished.emit("campaign" if mission else "menu"), 24))


## Experience, money, stars and a new rank under the table of results.
func _paid(v: Container, p: Dictionary) -> void:
	if p.stars > 0:
		var st := Control.new()
		st.custom_minimum_size = Vector2(150, 44)
		st.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		st.draw.connect(func():
			for i in 3:
				Icons.draw(st, "star", Vector2(27 + i * 48, 22), 42, Look.AMBER if i < p.stars else Color(.30, .29, .25)))
		v.add_child(st)
	var h := HBoxContainer.new()
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	h.add_theme_constant_override("separation", 14)
	v.add_child(h)
	h.add_child(Look.label(Loc.t("earned"), 22, Look.DIM))
	h.add_child(Look.label("+%d XP" % p.xp, 26, Look.AMBER, Look.head()))
	for g in [[p.silver, Look.SILVER], [p.gold, Look.GOLD]]:
		if g[0] > 0:
			h.add_child(hud._sign("coin", 26, g[1]))
			h.add_child(Look.label("+%d" % g[0], 26, g[1], Look.head()))
	if p.to > p.from:
		var r := HBoxContainer.new()
		r.alignment = BoxContainer.ALIGNMENT_CENTER
		r.add_theme_constant_override("separation", 12)
		v.add_child(r)
		var b := Control.new()
		b.custom_minimum_size = Vector2(34, 44)
		b.draw.connect(func(): Look.badge(b, Rect2(Vector2.ZERO, b.size), p.to))
		r.add_child(b)
		r.add_child(Look.label(Loc.t("new_rank") + Profile.rank_name(p.to), 26, Look.GOOD, Look.bold()))
		r.add_child(Look.label("%s+%d" % [Loc.t("gift"), p.gift[0]], 21, Look.SILVER))
		r.add_child(Look.label("+%d" % p.gift[1], 21, Look.GOLD))
