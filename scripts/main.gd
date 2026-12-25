extends Node
## Menu over a live battle, then the player's battle.
## Screenshots for checks: godot --path . -- shot=out.png t=60 cam=0,0,40,90 [play=0] [q=2] [ui=0] [frames=12]

var game: Game
var layer: CanvasLayer
var menu: MenuUi
var last := {}                  # the battle that is played: {side, armies, level, map, mission}
var busy := false


func _ready() -> void:
	Cfg.boot()
	Defs.boot()
	get_tree().root.content_scale_factor = 1.0
	if Cfg.phone:
		get_tree().root.content_scale_factor = 1.22
	_quality()
	layer = CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	var a := {}
	for s in OS.get_cmdline_user_args():
		var p := s.split("=", true, 1)
		a[p[0]] = p[1] if p.size() > 1 else "1"
	if a.has("menu"):
		if a.has("lang"):
			Loc.ru = a.lang == "ru"
		if a.has("phone"):
			Cfg.phone = true
			get_tree().root.content_scale_factor = 1.22
		Cfg.v.quality = int(a.get("q", "1"))
		_quality()
		Profile.boot("user://shot.cfg")
		Profile.v = Profile.fresh()
		if a.has("rich"):                   # an account in the middle of the game
			Profile.v.merge({"xp": 7100, "silver": 4280, "gold": 63, "own": ["optics", "rack", "vest", "kits", "forest", "winter", "film", "ussr_gen_02", "ussr_gen_03"], "stock": {"ap": 3, "tracer": 2, "stock": 1}, "gear": ["optics", "rack", "vest"], "shells": ["ap", "tracer"], "camo": a.get("camo", "forest"), "missions": {"m01": 3, "m02": 2, "m03": 3, "m04": 1}}, true)
		await _back_battle()
		for k in a.menu.split(","):            # menu=home,shop:camo,generals
			var w: PackedStringArray = k.split(":")
			if w.size() > 1:
				menu.cat = w[1]
				menu.staff = w[1]
			menu.show_page(w[0])
			for i in 5:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png(a.shot.replace(".png", "_%s.png" % k.replace(":", "_")))
		get_tree().quit()
		return
	if a.has("shot"):
		_auto(a)
		return
	Profile.boot()
	_back_battle()


func _quality() -> void:
	var q: int = Cfg.v.quality
	var vp := get_viewport()
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_4X][q]
	vp.scaling_3d_scale = [.78, 1.0, 1.0, 1.0][q]
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	vp.mesh_lod_threshold = [3.5, 2.0, 1.0, .7][q]
	RenderingServer.directional_shadow_atlas_set_size(mini([2048, 4096, 4096, 8192][q], 4096 if Cfg.phone else 8192), q == 0)
	RenderingServer.directional_soft_shadow_filter_set_quality([1, 2, 3, 4][q])
	Pace.apply()


func _load(txt: String) -> Control:
	var c := ColorRect.new()
	c.color = Color(.05, .047, .04)
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.theme = Look.theme()
	var l := Look.label(txt, 30, Look.DIM)
	l.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	c.add_child(l)
	layer.add_child(c)
	return c


func _start(o: Dictionary, with_hud: bool) -> void:
	busy = true
	var c := _load(Loc.t("loading"))
	await get_tree().process_frame
	await get_tree().process_frame
	if game:
		game.queue_free()
		await get_tree().process_frame
	game = Game.new()
	add_child(game)
	var opt := {"map": o.map, "mission": o.mission}
	if o.side >= 0:
		opt.rules = Profile.rules(o.side, o.armies, o.level, o.mission)
		opt.camo = Profile.item(Profile.v.camo)
	game.setup(o.side, o.level, Cfg.v.quality, with_hud, o.armies, opt)
	game.finished.connect(_over)
	for i in 3:
		await get_tree().process_frame
	var tw := c.create_tween()
	tw.tween_property(c, "modulate:a", 0.0, .5)
	tw.tween_callback(c.queue_free)
	busy = false


func _over(what: String) -> void:
	if busy:
		return
	if what == "again":
		_start(last, true)
	elif what == "next":
		_start(_next(), true)
	else:
		_back_battle("home" if what == "menu" else what)


## The mission after the one that was won.
func _next() -> Dictionary:
	var i := mini(Profile.missions.find(last.mission) + 1, Profile.missions.size() - 1)
	var m: Dictionary = Profile.missions[i]
	last = {"side": int(m.side), "armies": m.armies, "level": int(m.level), "map": m.map, "mission": m}
	return last


func _back_battle(page := "home") -> void:
	await _start({"side": -1, "armies": ["ussr", "germany"], "level": 1, "map": "map_04", "mission": {}}, false)
	game.rig.jump(Vector2(6, 2), 30, PI * .72)
	game.rig.orbit = true
	# the menu opens in the middle of a fight
	for i in int(28 / Battle.STEP):
		for q in game.bots:
			q.step(Battle.STEP)
		game.b.step()
	Sfx.queue.clear()          # sounds of the skipped seconds
	Sfx.mood(true)
	_menu(page)


func _menu(page := "home") -> void:
	if menu:
		menu.queue_free()
	menu = MenuUi.new()
	menu.page = page
	menu.play.connect(_go)
	menu.settings_changed.connect(func():
		_quality()
		if game:
			game.view.land.grade(Cfg.v.grade))
	layer.add_child(menu)


func _go(o: Dictionary) -> void:
	if busy:
		return
	menu.queue_free()
	menu = null
	Sfx.mood(false)
	last = o
	_start(o, true)


# ---------------------------------------------------------------- automatic pictures

func _auto(a: Dictionary) -> void:
	var q := int(a.get("q", "2"))
	Cfg.v.quality = q
	Cfg.phone = q == 0 or a.has("phone")
	if Cfg.phone:
		get_tree().root.content_scale_factor = 1.22
	_quality()
	if a.has("lang"):
		Loc.ru = a.lang == "ru"
	if a.has("seed"):
		seed(int(a.seed))
	var s := int(a.get("play", "-1"))
	game = Game.new()
	add_child(game)
	var opt := {"map": a.get("map", "map_04")}
	var arm := Array(a.get("armies", "ussr,germany").split(","))
	Cfg.v.grade = a.get("grade", "none")
	if a.has("general") or a.has("mission") or a.has("camo"):
		Profile.boot("user://shot.cfg")
		Profile.v = Profile.fresh()
		Profile.v.camo = a.get("camo", "")
		if a.has("general"):
			Profile.v.general[arm[maxi(s, 0)]] = a.general
		if a.has("mission"):
			opt.mission = Profile.missions[int(a.mission) - 1]
			opt.map = opt.mission.map
			arm = opt.mission.armies
		opt.camo = Profile.item(Profile.v.camo)
		opt.rules = Profile.rules(s, arm, 1, opt.get("mission", {}), false)
	game.setup(s, 1, q, a.get("ui", "1") == "1", arm, opt)
	if a.has("seed"):
		game.b.rng.seed = int(a.seed)
	if s >= 0:
		game.bots.append(Bot.new(game.b, s, 1))
	# spawn=side:id:x:z[:yaw],...  a staged scene; the bots then stay out of it
	if a.has("spawn"):
		game.bots.clear()
		for u in game.b.units.duplicate():
			if not u is Sim.Building:
				game.b.units.erase(u)
				for m in (u.men if u is Sim.Squad else []):
					game.view._remove(m)
				if game.view.tanks.has(u.uid):
					game.view.tanks[u.uid].queue_free()
					game.view.tanks.erase(u.uid)
		for w: String in a.spawn.split(","):
			var c := w.split(":")
			var at := Vector2(float(c[2]), float(c[3]))
			if Defs.units.has(c[1]):
				var u := game.b.spawn(int(c[0]), Defs.units[c[1]], at)
				if c.size() > 4 and u is Sim.Tank:
					u.yaw = deg_to_rad(float(c[4]))
			else:
				game.b.place(int(c[0]), Defs.buildings[c[1]], at, deg_to_rad(float(c[4])) if c.size() > 4 else game.b.side_yaw(int(c[0])), true)
	var t := float(a.get("t", "20"))
	while game.b.time < t - 2.5:
		for w in game.bots:
			w.step(Battle.STEP)
		game.b.step()
		if game.b.tick % 5 == 0:
			game.view.frame(Battle.STEP * 5, 1)
	if game.hud and game.hud.hint:
		game.hud.hint.hide()
	if a.has("skill"):                     # skill=x,z  the general's order just before the picture
		game.b.sides[maxi(s, 0)].skill_cd = 0
		game.b.order_skill(maxi(s, 0), Vector2(float(a.skill.split(",")[0]), float(a.skill.split(",")[1])))
	if a.has("screen"):
		game.b.sides[maxi(s, 0)].res.y = 99
		game.b.order_screen(maxi(s, 0), Vector2(float(a.screen.split(",")[0]), float(a.screen.split(",")[1])))
	# cam = x,z,distance,yaw or unit,distance,yaw; several views split by ";" -> shot_0.png, shot_1.png
	var cams: PackedStringArray = a.get("cam", "0,0,45,90").split(";")
	game.running = false
	var n := 0
	var t0 := Time.get_ticks_msec()
	for i in cams.size():
		var c := cams[i].split(",")
		var until := game.b.time + (2.6 if i == 0 else float(a.get("gap", ".9")))
		while game.b.time < until:
			for w in game.bots:
				w.step(Battle.STEP)
			game.b.step()
			game.view.frame(Battle.STEP, 1)
			if c[0].is_valid_float():
				game.rig.jump(Vector2(float(c[0]), float(c[1])), float(c[2]), deg_to_rad(float(c[3])))
			else:
				var u := _find(c[0])
				if u:
					game.rig.jump(u.pos, float(c[1]), deg_to_rad(float(c[2])))
			if n % int(a.get("every", "5")) == 0:
				game.rig._sh = 0
				game.rig.update(.05)
				await get_tree().process_frame
			n += 1
		if a.has("sel"):
			game.select_all()
		if a.has("tab"):
			game.hud.show_tab(a.tab if a.tab != "1" else "build")
		if game.hud:
			game.hud.refresh()
		if a.has("win"):
			game.b._win(maxi(s, 0), "tickets")
			await get_tree().create_timer(4.0).timeout
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var f: String = a.shot.replace(".png", "_%d.png" % i)
		get_viewport().get_texture().get_image().save_png(f)
		print("saved ", f, " at ", game.b.time, " real ", Time.get_ticks_msec() - t0, " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), " MB ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576)
	get_tree().quit()


func _find(k: String) -> Sim.Unit:
	var best: Sim.Unit = null
	for u in game.b.units:
		if u.alive and u.def and (u.def.id == k or u.def.id.contains(k) or k == "fight" and u is Sim.Tank and u.foe):
			if best == null or u.foe and not best.foe:
				best = u
	return best
