extends Node
## Real clicks: every event goes through the window like from a mouse or a finger, buttons included.
var g: Game
var bad := 0
var n := 0


func ok(c: bool, t: String) -> void:
	n += 1
	if not c:
		bad += 1
	print("ok    " if c else "FAIL  ", t)


func frames(k: int) -> void:
	for i in k:
		await get_tree().process_frame


func press(p: Vector2, b := MOUSE_BUTTON_LEFT) -> void:
	var m := InputEventMouseMotion.new()
	m.position = p
	m.global_position = p
	Input.parse_input_event(m)
	await frames(1)
	for d in [true, false]:
		var e := InputEventMouseButton.new()
		e.position = p
		e.global_position = p
		e.button_index = b
		e.pressed = d
		e.button_mask = 1 if d else 0
		Input.parse_input_event(e)
		await frames(2)


func finger(p: Vector2) -> void:
	for d in [true, false]:
		var e := InputEventScreenTouch.new()
		e.position = p
		e.index = 0
		e.pressed = d
		Input.parse_input_event(e)
		await frames(2)


func buttons(c: Node, out := []) -> Array:
	if c is Button and c.is_visible_in_tree():
		out.append(c)
	for x in c.get_children():
		buttons(x, out)
	return out


func hit(b: Button) -> Vector2:
	return get_viewport().get_screen_transform() * b.get_global_rect().get_center()


func _ready() -> void:
	get_tree().create_timer(100, true, false, true).timeout.connect(func(): print("FAIL  not finished"); get_tree().quit(1))
	Cfg.boot()
	Defs.boot()
	get_tree().root.size = Vector2i(1600, 900)
	for touch in [false, true]:
		Cfg.phone = touch
		if g:
			g.queue_free()
			await frames(2)
		g = Game.new()
		add_child(g)
		g.setup(0, 0, 0 if touch else 1)
		g.bots.clear()
		await frames(8)
		g.b.sides[0].res = Vector3(3000, 900, 900)
		await frames(20)
		var who := "finger" if touch else "mouse"
		var sq: Sim.Squad
		for u in g.b.units:
			if u is Sim.Squad and u.side == 0 and not u.def.engineer:
				sq = u
		g.pick([sq])
		await frames(12)
		for v in buttons(g.hud):
			if not is_instance_valid(v):
				continue
			var b: Button = v
			if not b.is_visible_in_tree():
				continue
			var got := [0]
			b.pressed.connect(func(): got[0] += 1)
			var sel := g.sel.size()
			var goal := sq.goal
			var name_ := b.text if b.text else b.tooltip_text.split("\n")[0]
			var dis := b.disabled
			if touch: await finger(hit(b))
			else: await press(hit(b))
			ok(dis or got[0] == 1, "%s: %s pressed %d%s" % [who, name_, got[0], " (disabled)" if dis else ""])
			ok(sq.goal == goal or name_.begins_with("Stop") or name_ in ["Fall back", "Отход"] or name_.begins_with("Отход") or name_.begins_with("Fall"), "%s: %s does not order the squad underneath" % [who, name_])
			if g.pause:
				g.toggle_pause()
			g.set_mode("")
			g.box_mode = false
			g.pick([sq])
			await frames(3)
		# a locked card says why, then the workshop opens it
		g.hud.show_tab("tanks")
		await frames(4)
		var lock: Button = g.hud.shop_items.values()[0]
		if touch: await finger(hit(lock))
		else: await press(hit(lock))
		ok(g.hud.note.text == Loc.t("n_need_shop"), who + ": a locked tank says that a workshop is needed")
		for k in ["shop", "comms", "barracks"]:
			g.b.place(0, Defs.building("ussr", k), Vector2(84, {"shop": -34, "comms": 30, "barracks": -56}[k]), PI / 2, true)
		for tab in ["build", "call", "tanks"]:
			g.hud.show_tab(tab)
			await frames(16)
			for id in g.hud.shop_items:
				var b: Button = g.hud.shop_items[id]
				if b.get_meta("dim", false):
					continue
				var was: float = g.b.sides[0].res.x
				if touch: await finger(hit(b))
				else: await press(hit(b))
				if g.b.sides[0].res.x == was and tab != "build":
					print("  reason: ", g.b.can_train(0, Defs.units[id]), " meta ", b.get_meta("dim", false), " note ", g.hud.note.text)
				ok(g.mode == "place" if tab == "build" else g.b.sides[0].res.x < was, "%s: %s %s works (mode %s)" % [who, tab, id, g.mode])
				g.set_mode("")
	print("clicks: %d, failed: %d" % [n, bad])
	get_tree().quit(bad)
