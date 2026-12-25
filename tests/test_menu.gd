extends Node
## Every page of the main menu at three screen sizes: everything fits, every button is pressed by a real click.
## godot --headless --path . res://tests/test_menu.tscn
var n := 0
var bad := 0
var m: MenuUi
var played := []


func ok(c: bool, t: String) -> void:
	n += 1
	if not c:
		bad += 1
		print("FAIL  ", t)


func frames(k: int) -> void:
	for i in k:
		await get_tree().process_frame


func press(b: Control) -> void:
	var p: Vector2 = get_viewport().get_screen_transform() * b.get_global_rect().get_center()
	for d in [true, false]:
		var e := InputEventMouseButton.new()
		e.position = p
		e.global_position = p
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = d
		Input.parse_input_event(e)
		await frames(1)


func all(c: Node, out := []) -> Array:
	for x in c.get_children():
		if x is Control and x.is_visible_in_tree():
			out.append(x)
			all(x, out)
	return out


func scrolled(c: Node) -> bool:
	while c and c != m:
		if c is ScrollContainer:
			return true
		c = c.get_parent()
	return false


func rich() -> void:
	Profile.v = Profile.fresh()
	Profile.v.xp = 999999
	Profile.v.silver = 90000
	Profile.v.gold = 900
	for q in Profile.missions:
		Profile.v.missions[q.id] = 2


func open() -> void:
	if m:
		m.queue_free()
	m = MenuUi.new()
	m.play.connect(func(o): played.append(o))
	add_child(m)
	await frames(3)


func _ready() -> void:
	get_tree().create_timer(170, true, false, true).timeout.connect(func(): print("FAIL  not finished"); get_tree().quit(1))
	Cfg.boot()
	Defs.boot()
	var keep := Cfg.v.duplicate()
	Profile.boot("user://test_menu.cfg")
	var root := get_tree().root
	for s: Array in [[Vector2i(1600, 900), 1.0], [Vector2i(1600, 900), 1.22], [Vector2i(2400, 1080), 1.22]]:
		root.size = s[0]
		root.content_scale_factor = s[1]
		for ru in [true, false]:
			Loc.ru = ru
			for full in [false, true]:
				if full:
					rich()
				else:
					Profile.v = Profile.fresh()
				await open()
				var scr := m.get_global_rect()
				for k in ["home", "campaign", "missions", "maps", "shop/gear", "shop/shells", "shop/camo", "shop/grade", "gear", "generals", "settings"]:
					if k.contains("/"):
						m.cat = k.get_slice("/", 1)
					m.show_page(k.get_slice("/", 0))
					await frames(3)
					var out := ""
					for c: Control in all(m):
						if not scrolled(c) and c != m.note and not scr.grow(1).encloses(c.get_global_rect()):
							out += " %s %s" % [c.get_class(), c.get_global_rect()]
					ok(out == "", "%s x%.2f %s %s: out of the screen:%s" % [s[0], s[1], "ru" if ru else "en", k, out.left(300)])
	print("layout checked")

	# real clicks, phone size
	root.size = Vector2i(1600, 900)
	root.content_scale_factor = 1.22
	Loc.ru = true
	rich()
	await open()
	for k in m.navs:
		if k in ["gallery", "quit"]:
			continue
		await press(m.navs[k])
		await frames(2)
		ok(m.page == k, "button %s opens its page (%s)" % [k, m.page])
	for k in ["home", "campaign", "missions", "maps", "shop", "gear", "generals", "settings"]:
		m.show_page(k)
		await frames(3)
		var count := all(m.body).filter(func(c): return c is Button).size()
		for i in count:
			m.show_page(k)
			await frames(2)
			var l := all(m.body).filter(func(c): return c is Button)
			if i >= l.size():
				break
			var b: Button = l[i]
			var par: Node = b
			while par and not par is ScrollContainer:
				par = par.get_parent()
			if par:
				par.ensure_control_visible(b)
				await frames(2)
			if b.disabled or b.mouse_filter == Control.MOUSE_FILTER_IGNORE:
				continue
			var got := [0]
			b.pressed.connect(func(): got[0] += 1)
			var name_ := "%s: %s" % [k, b.text if b.text else str(b.get_meta("title", b.get_meta("id", i)))]
			await press(b)
			await frames(1)
			ok(got[0] == 1, name_ + " is pressed")
			Loc.ru = true
	ok(played.size() >= 5, "battles were started (%d)" % played.size())
	for o in played:
		ok(o.side >= -1 and o.armies.size() == 2 and o.armies[0] != o.armies[1] and ResourceLoader.exists("res://data/maps/%s_s1.png" % o.map), "order for a battle is whole: %s" % o.map)
	# buying
	rich()
	m.show_page("shop")
	m.cat = "gear"
	m.again()
	await frames(4)
	var silver: int = Profile.v.silver
	for b in all(m.body).filter(func(c): return c is Button and c.get_meta("act", "") == "buy").slice(0, 1):
		await press(b)
	await frames(3)
	ok(Profile.v.silver < silver and Profile.v.own.size() == 1, "a click on the buy button buys")
	# a poor recruit gets a reason
	Profile.v = Profile.fresh()
	Profile.v.silver = 0
	m.again()
	await frames(4)
	for b in all(m.body).filter(func(c): return c is Button and c.get_meta("act", "") == "buy").slice(0, 1):
		await press(b)
	await frames(1)
	ok(Profile.v.own.is_empty() and m.note.text != "", "without money the shop says why: " + m.note.text)
	for k in keep:
		Cfg.put(k, keep[k])
	print("menu checks: %d, failed: %d" % [n, bad])
	get_tree().quit(1 if bad else 0)
