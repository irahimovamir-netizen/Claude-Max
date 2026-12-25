extends Node
## Menu over a live battle, then the player's battle.
## Screenshots for checks: godot --path . -- shot=out.png t=60 cam=0,0,40,90 [play=0] [q=2] [ui=0] [frames=12]

var game: Game
var layer: CanvasLayer
var menu: Control
var side := 0
var army := "ussr"
var foe := "germany"
const ORDER := ["ussr", "usa", "germany"]         # west base first
var level := 1
var busy := false


func _ready() -> void:
	Cfg.boot()
	Defs.boot()
	get_tree().root.content_scale_factor = 1.0
	if Cfg.phone:
		get_tree().root.content_scale_factor = 1.22
	army = Cfg.v.army if Cfg.v.army in ORDER else "ussr"
	foe = Cfg.v.foe if Cfg.v.foe in ORDER and Cfg.v.foe != army else ORDER[(ORDER.find(army) + 2) % 3]
	level = Cfg.v.level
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
		await _back_battle()
		if a.menu == "2":
			_page_settings()
		for i in 6:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(a.shot)
		get_tree().quit()
		return
	if a.has("shot"):
		_auto(a)
		return
	add_child(Pace.new())
	_back_battle()


func _quality() -> void:
	var q: int = Cfg.v.quality
	var vp := get_viewport()
	vp.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X, Viewport.MSAA_4X][q]
	Pace.base = [.78, 1.0, 1.0, 1.0][q]
	vp.scaling_3d_scale = Pace.base
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR
	vp.mesh_lod_threshold = [3.5, 2.0, 1.0, .7][q]
	RenderingServer.directional_shadow_atlas_set_size([2048, 4096, 4096, 8192][q], q == 0)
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


func _start(s: int, with_hud: bool) -> void:
	busy = true
	var c := _load(Loc.t("loading"))
	await get_tree().process_frame
	await get_tree().process_frame
	if game:
		game.queue_free()
		await get_tree().process_frame
	game = Game.new()
	add_child(game)
	game.setup(s, level, Cfg.v.quality, with_hud, pair())
	game.finished.connect(func(to_menu):
		if to_menu:
			_back_battle()
		else:
			_start(s, true))
	for i in 3:
		await get_tree().process_frame
	var tw := c.create_tween()
	tw.tween_property(c, "modulate:a", 0.0, .5)
	tw.tween_callback(c.queue_free)
	busy = false


## The two armies in the order of their bases: the USSR always starts in the west, Germany in the east.
func pair() -> Array:
	var p := [army, foe]
	p.sort_custom(func(a, z): return ORDER.find(a) < ORDER.find(z))
	return p


func _back_battle() -> void:
	await _start(-1, false)
	game.rig.jump(Vector2(6, 2), 30, PI * .72)
	game.rig.orbit = true
	# the menu opens in the middle of a fight
	for i in int(28 / Battle.STEP):
		for q in game.bots:
			q.step(Battle.STEP)
		game.b.step()
	Sfx.queue.clear()          # sounds of the skipped seconds
	Sfx.mood(true)
	_menu()


func _menu() -> void:
	if menu:
		menu.queue_free()
	menu = Control.new()
	menu.theme = Look.theme()
	menu.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(menu)
	var sh := TextureRect.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(.02, .02, .015, .93), Color(.02, .02, .015, .70), Color(.02, .02, .015, 0)])
	g.offsets = PackedFloat32Array([0, .30, .62])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	sh.texture = gt
	sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	menu.add_child(sh)
	_page_main()


func _page() -> VBoxContainer:
	var old := menu.get_node_or_null("page")
	if old:
		old.free()
	var m := MarginContainer.new()
	m.name = "page"
	m.set_anchors_and_offsets_preset(Control.PRESET_LEFT_WIDE)
	m.add_theme_constant_override("margin_left", 84)
	menu.add_child(m)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 12)
	v.custom_minimum_size.x = 440
	m.add_child(v)
	return v


func _gap(v: Container, h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size.y = h
	v.add_child(c)


func _page_main() -> void:
	var v := _page()
	var t := Look.label(Loc.t("title"), 92, Look.PAPER, Look.head())
	v.add_child(t)
	v.add_child(Look.label(Loc.t("subtitle"), 28, Look.AMBER))
	_gap(v, 22)
	v.add_child(Look.label(Loc.t("side"), 20, Look.DIM))
	var names := [Loc.t("ussr"), Loc.t("usa"), Loc.t("germany")]
	v.add_child(SettingsUi.choice(names, ORDER.find(army), func(i): _army(ORDER[i], foe), 25))
	v.add_child(Look.label(Loc.t("foe"), 20, Look.DIM))
	v.add_child(SettingsUi.choice(names, ORDER.find(foe), func(i): _army(army, ORDER[i]), 21))
	v.add_child(Look.label(Loc.t("level"), 20, Look.DIM))
	v.add_child(SettingsUi.choice([Loc.t("l0"), Loc.t("l1"), Loc.t("l2")], level, func(i): level = i; Cfg.put("level", i), 21))
	_gap(v, 6)
	var p := Look.button(Loc.t("play"), func(): _go(pair().find(army)), 34)
	p.add_theme_stylebox_override("normal", Look.box(Color(.62, .37, .08, .97), Look.AMBER, 1, 12))
	p.add_theme_stylebox_override("hover", Look.box(Color(.76, .46, .10, 1), Look.AMBER, 1, 12))
	p.add_theme_font_override("font", Look.head())
	v.add_child(p)
	v.add_child(Look.button(Loc.t("watch"), func(): _go(-1), 22))
	v.add_child(Look.button(Loc.t("gallery"), func(): get_tree().change_scene_to_file("res://scenes/tools/gallery.tscn"), 22))
	v.add_child(Look.button(Loc.t("settings"), _page_settings, 22))
	if not Cfg.phone:
		v.add_child(Look.button(Loc.t("quit"), func(): get_tree().quit(), 22))


func _army(a: String, f: String) -> void:
	if a == f:                     # the two cannot be the same: swap them
		if a == army:
			a = foe
		else:
			f = army
	army = a
	foe = f
	Cfg.put("army", a)
	Cfg.put("foe", f)
	_page_main.call_deferred()


func _go(s: int) -> void:
	if busy:
		return
	menu.queue_free()
	menu = null
	Sfx.mood(false)
	_start(s, true)


func _page_settings() -> void:
	var v := _page()
	v.add_child(Look.label(Loc.t("settings"), 58, Look.PAPER, Look.head()))
	_gap(v, 8)
	v.add_child(Look.label(Loc.t("language"), 20, Look.DIM))
	v.add_child(SettingsUi.choice(["Русский", "English"], 0 if Loc.ru else 1, func(i):
		Loc.ru = i == 0
		Cfg.put("lang", "ru" if i == 0 else "en")
		_page_settings.call_deferred()))
	v.add_child(Look.label(Loc.t("quality"), 20, Look.DIM))
	v.add_child(SettingsUi.choice([Loc.t("q0"), Loc.t("q1"), Loc.t("q2"), Loc.t("q3")], Cfg.v.quality, func(i): Cfg.put("quality", i); _quality(), 20))
	SettingsUi.fps(v)
	if not Cfg.phone:
		var e := CheckButton.new()
		e.text = Loc.t("edge")
		e.focus_mode = Control.FOCUS_NONE
		e.button_pressed = Cfg.v.edge
		e.toggled.connect(func(x): Cfg.put("edge", x))
		v.add_child(e)
	_gap(v, 4)
	SettingsUi.sliders(v)
	_gap(v, 8)
	v.add_child(Look.button(Loc.t("back"), _page_main, 24))


# ---------------------------------------------------------------- automatic pictures

func _auto(a: Dictionary) -> void:
	var q := int(a.get("q", "2"))
	Cfg.v.quality = q
	Cfg.phone = q == 0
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
	game.setup(s, 1, q, a.get("ui", "1") == "1", Array(a.get("armies", "ussr,germany").split(",")))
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
