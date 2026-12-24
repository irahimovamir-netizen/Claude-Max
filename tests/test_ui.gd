extends Node
## Drives the real battle screen with mouse, keys and fingers. No window needed.
## godot --headless --path . res://tests/test_ui.tscn
var n := 0
var bad := 0
var g: Game


func ok(c: bool, t: String) -> void:
	n += 1
	if not c:
		bad += 1
		printerr("FAIL  ", t)


func _ready() -> void:
	# a script error stops _go() silently: do not wait forever
	get_tree().create_timer(100, true, false, true).timeout.connect(func(): printerr("FAIL  test did not finish"); get_tree().quit(1))
	_go()


func frames(k: int) -> void:
	for i in k:
		await get_tree().process_frame


func at(p: Vector2) -> Vector2:
	return g.rig.unproject_position(g.view.gpos(p, .3))


func mouse(p: Vector2, b: int, down: bool, shift := false) -> void:
	var e := InputEventMouseButton.new()
	e.position = p
	e.button_index = b
	e.pressed = down
	e.shift_pressed = shift
	g._unhandled_input(e)


func tap(p: Vector2) -> void:
	for d in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = p
		e.index = 0
		e.pressed = d
		g._unhandled_input(e)


func key(k: int) -> void:
	var e := InputEventKey.new()
	e.physical_keycode = k
	e.pressed = true
	g._unhandled_input(e)


func start(side: int, q: int, phone: bool) -> void:
	if g:
		g.queue_free()
		await frames(2)
	Cfg.phone = phone
	g = Game.new()
	add_child(g)
	g.setup(side, 0, q)
	g.bots.clear()
	await frames(6)


func _go() -> void:
	await get_tree().process_frame
	Cfg.boot()
	Defs.boot()
	get_tree().root.size = Vector2i(1600, 900)
	await start(0, 1, false)
	var b := g.b
	var sq: Sim.Squad = null
	var sap: Sim.Squad = null
	for u in b.units:
		if u is Sim.Squad and u.side == 0:
			if u.def.engineer:
				sap = u
			elif sq == null:
				sq = u
	ok(sq != null and sap != null, "player starts with riflemen and sappers")
	# click on a man selects the squad
	g.rig.jump(sq.pos, 30)
	g.rig.update(.01)
	mouse(at(sq.men[0].pos) - Vector2(0, 6), MOUSE_BUTTON_LEFT, true)
	mouse(at(sq.men[0].pos) - Vector2(0, 6), MOUSE_BUTTON_LEFT, false)
	ok(g.sel.size() == 1 and g.sel[0] is Sim.Squad, "click selects a squad")
	g.pick([sq])
	# right click moves
	var to := sq.pos + Vector2(-9, 3)
	mouse(at(to), MOUSE_BUTTON_RIGHT, true)
	ok(sq.goal.distance_to(to) < 2.5 and sq.order == "advance", "right click gives an advance order (%s, %.1f m)" % [sq.order, sq.goal.distance_to(to)])
	mouse(at(to), MOUSE_BUTTON_RIGHT, true)
	ok(sq.order == "move", "double right click runs")
	key(KEY_X)
	ok(sq.order == "stop", "X stops")
	# frame
	g.rig.jump(b.home(0) + Vector2(-12, 0), 70)
	g.rig.update(.01)
	mouse(Vector2(5, 5), MOUSE_BUTTON_LEFT, true)
	var mv := InputEventMouseMotion.new()
	mv.position = Vector2(1595, 895)
	g._unhandled_input(mv)
	mouse(Vector2(1595, 895), MOUSE_BUTTON_LEFT, false)
	ok(g.sel.size() >= 3, "frame selects the group (%d)" % g.sel.size())
	g.order_ground(Vector2(20, 0), false)
	var goals := {}
	for u in g.sel:
		goals[Vector2i(u.goal)] = 1
	ok(goals.size() == g.sel.size(), "group keeps a line, goals differ")
	# building
	b.sides[0].res = Vector3(2000, 500, 500)
	g.pick([sap])
	g.start_place(Defs.building("ussr", "shop"))
	ok(g.mode == "place", "build mode")
	var spot := Vector2.INF
	for r in 40:
		var p := sap.pos + Vector2(randf_range(-18, 18), randf_range(-18, 18))
		if b.can_place(0, g.place_def, p, g.place_yaw):
			spot = p
			break
	ok(spot != Vector2.INF, "there is a place for a workshop")
	var cnt := b.units.size()
	g.act(spot, null, false)
	ok(b.units.size() == cnt + 1 and g.mode == "", "workshop is founded")
	for i in 90 * 20:
		b.step()
	await frames(4)
	ok(b.producer(0, Defs.units.ussr_tank_04) != null, "sappers finish the workshop")
	g.recruit(Defs.units.ussr_tank_04)
	g.recruit(Defs.units.ussr_inf_02)
	for i in 60 * 20:
		b.step()
	await frames(4)
	var tank: Sim.Tank = null
	for u in b.units:
		if u is Sim.Tank and u.side == 0:
			tank = u
	ok(tank != null, "tank is delivered")
	ok(tank != null and g.view.tanks.has(tank.uid), "tank has a picture")
	# modes and keys
	g.pick(b.units.filter(func(u): return u.alive and u.side == 0 and not u is Sim.Building))
	g.command("grenade")
	ok(g.mode == "grenade", "grenade mode")
	key(KEY_ESCAPE)
	ok(g.mode == "" and g.pause == null, "Esc leaves the mode")
	key(KEY_ESCAPE)
	ok(g.pause != null and not g.running, "Esc pauses")
	key(KEY_ESCAPE)
	ok(g.pause == null and g.running, "Esc resumes")
	g.want_arty()
	ok(g.mode == "" and g.hud.note.text == Loc.t("n_need_comms"), "barrage without a signals post says why")
	b.place(0, Defs.building("ussr", "comms"), Vector2(84, -30), PI / 2, true)
	b.sides[0].res = Vector3(900, 300, 300)
	g.want_arty()
	ok(g.mode == "arty", "barrage mode")
	g.act(Vector2(0, 0), null, false)
	ok(b.sides[0].arty_cd > 0, "barrage is called")
	g.want_recon()
	ok(b.sides[0].recon_cd > 80, "recon flies")
	g.use_ability()
	ok(b.sides[0].ability_cd > 0, "ability works")
	await frames(10)
	# the end
	b.sides[1].tickets = .01
	b.points[0].owner = 0
	b.points[1].owner = 0
	b.points[2].owner = 0
	for i in 60:
		b.step()
	ok(g.ended, "victory is announced")

	# fingers
	await start(1, 0, true)
	b = g.b
	sq = null
	for u in b.units:
		if u is Sim.Squad and u.side == 1 and not u.def.engineer:
			sq = u
	g.rig.jump(sq.pos, 30)
	g.rig.update(.01)
	tap(at(sq.men[0].pos))
	ok(g.sel.size() == 1, "tap selects")
	g.pick([sq])
	to = sq.pos + Vector2(7, 2)
	if g.unit_at(at(to), 46) == null:
		tap(at(to))
		ok(sq.goal.distance_to(to) < 3, "tap orders")
	g.toggle_box()
	var e := InputEventScreenTouch.new()
	e.pressed = true
	e.position = Vector2(10, 10)
	g._unhandled_input(e)
	var d := InputEventScreenDrag.new()
	d.position = Vector2(1590, 890)
	d.relative = Vector2(1580, 880)
	g._unhandled_input(d)
	e = InputEventScreenTouch.new()
	e.pressed = false
	e.position = d.position
	g._unhandled_input(e)
	ok(not g.sel.is_empty(), "finger frame selects")
	var dist := g.rig.want_dist
	for i in 2:
		e = InputEventScreenTouch.new()
		e.index = i
		e.pressed = true
		e.position = Vector2(700 + i * 100, 400)
		g._unhandled_input(e)
	d = InputEventScreenDrag.new()
	d.index = 1
	d.position = Vector2(1000, 400)
	g._unhandled_input(d)
	ok(g.rig.want_dist < dist, "pinch zooms in")

	# cost of one frame in a full battle, scripts only
	await start(-1, 2, false)
	g.bots = [Bot.new(g.b, 0, 1), Bot.new(g.b, 1, 1)]
	var sim := 0
	var view := 0
	var worst := 0
	var k := 0
	for i in 150 * 20:
		var t := Time.get_ticks_usec()
		for q in g.bots:
			q.step(Battle.STEP)
		g.b.step()
		var t2 := Time.get_ticks_usec()
		if g.b.time > 100:
			sim += t2 - t
			worst = maxi(worst, t2 - t)
			g.view.frame(Battle.STEP, 1)
			view += Time.get_ticks_usec() - t2
			k += 1
		elif i % 10 == 0:
			g.view.frame(.1, 1)
	print("rules %.2f ms per step (20 a second), worst %.1f ms, picture %.2f ms per frame" % [sim / 1000.0 / k, worst / 1000.0, view / 1000.0 / k])
	print("ui checks: %d, failed: %d" % [n, bad])
	get_tree().quit(bad)
