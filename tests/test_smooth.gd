extends Node
## Even movement: at 30 and at 60 frames a second a driving tank and walking men move the same distance every frame.
var bad := 0


func ok(c: bool, t: String) -> void:
	bad += int(not c)
	print("ok    " if c else "FAIL  ", t)


## Small map in the top left corner, nothing on top of anything, the frame rate can be chosen in the pause window.
func layout() -> void:
	var root := get_tree().root
	for s: Array in [[Vector2i(1600, 900), 1.0], [Vector2i(1600, 900), 1.22], [Vector2i(2400, 1080), 1.22]]:
		root.size = s[0]
		root.content_scale_factor = s[1]
		var g := Game.new()
		add_child(g)
		g.setup(0, 0, 0)
		g.bots.clear()
		for i in 8:
			g.b.spawn(0, g.menu_list("call")[0], g.b.home(0) + Vector2(-8, i * 3 - 12))
		g.select_all()
		for i in 12:
			await get_tree().process_frame
		var h := g.hud
		var full := h.get_global_rect()
		var m: Rect2 = h.mini.get_parent().get_global_rect()
		ok(m.position.x <= 12 and m.position.y <= 12 and m.size.x < full.size.x * .16, "%s x%.2f: small map in the top left corner %s" % [s[0], s[1], m])
		var all := []
		for c in h.get_children():
			if (c is PanelContainer or c is BoxContainer) and c.visible and c != h.feed and c != h.hint:
				all.append(c)
		var clash := ""
		for i in all.size():
			if not full.encloses(all[i].get_global_rect()):
				clash += " out:%s" % all[i].get_global_rect()
			for k in i:
				if all[i].get_global_rect().intersects(all[k].get_global_rect()):
					clash += " %s/%s" % [all[i].get_global_rect(), all[k].get_global_rect()]
		ok(clash == "", "%s x%.2f: %d panels, none overlap%s" % [s[0], s[1], all.size(), clash])
		g.toggle_pause()
		for i in 3:
			await get_tree().process_frame
		var p: Control = g.pause.get_meta("v")
		ok(full.encloses(p.get_parent().get_global_rect()), "%s x%.2f: pause window fits" % [s[0], s[1]])
		var hits := 0
		for want: int in [30, 60]:
			for b in p.find_children("*", "Button", true, false):
				if b.text == Loc.t("fps%d" % want):
					var at: Vector2 = root.get_screen_transform() * b.get_global_rect().get_center()
					for d in [true, false]:
						var e := InputEventMouseButton.new()
						e.position = at
						e.global_position = at
						e.button_index = MOUSE_BUTTON_LEFT
						e.pressed = d
						Input.parse_input_event(e)
						await get_tree().process_frame
						await get_tree().process_frame
			hits += int(Engine.max_fps == want and Cfg.v.fps == want)
		ok(hits == 2, "%s x%.2f: 30 and 60 are chosen by a click" % [s[0], s[1]])
		g.queue_free()
		await get_tree().process_frame
	root.content_scale_factor = 1.0


func _ready() -> void:
	get_tree().create_timer(80, true, false, true).timeout.connect(func(): print("FAIL  not finished"); get_tree().quit(1))
	Cfg.boot()
	Defs.boot()
	for fps: int in [30, 60]:
		var g := Game.new()
		add_child(g)
		g.setup(0, 0, 0)
		g.bots.clear()
		g.set_process(false)
		var tank: Sim.Tank
		var sq: Sim.Squad
		for u in g.b.units:
			if u.side == 0 and u is Sim.Tank: tank = u
			if u.side == 0 and u is Sim.Squad: sq = u
		g.b.order_move(tank, Vector2(20, 0))
		g.b.order_move(sq, Vector2(20, 5))
		var last := {}
		var step := {"tank": [], "man": []}
		var man: Sim.Man = sq.men[0]
		for i in fps * 5:
			g._process(1.0 / fps)
			if i < fps * 3:                  # up to speed first
				continue
			for k: String in step:
				var n: Node3D = g.view.tanks[tank.uid] if k == "tank" else g.view.men[man]
				var p := Vector2(n.position.x, n.position.z)
				if last.has(k):
					step[k].append(p.distance_to(last[k]))
				last[k] = p
		for k: String in step:
			var a: Array = step[k]
			var mean: float = a.reduce(func(x, y): return x + y) / a.size()
			var worst := 0.0
			for x in a:
				worst = maxf(worst, absf(x - mean) / mean)
			print("  %d fps, %s: %.3f m a frame, worst difference %d%%" % [fps, k, mean, worst * 100])
			ok(mean * fps > .8 and worst < .35, "%d fps: the %s moves evenly" % [fps, k])
		g.queue_free()
		await get_tree().process_frame
	await layout()
	# regulator
	ok(Pace.next(.78, .78, 45, 60, 20) < .78, "slow video card: coarser picture")
	ok(Pace.next(.78, .78, 45, 60, 5) == .78, "slow processor: the picture stays")
	ok(Pace.next(.55, .78, 45, 60, 20) == .55, "never below the limit")
	ok(Pace.next(.60, .78, 60, 60, 5) > .60 and Pace.next(.78, .78, 60, 60, 2) == .78, "room again: sharper, up to the setting")
	Cfg.v.fps = 30
	Pace.apply()
	ok(Engine.max_fps == 30, "setting 30")
	Cfg.v.fps = 60
	Pace.apply()
	ok(Engine.max_fps == 60, "setting 60")
	print("smooth: failed ", bad)
	get_tree().quit(bad)
