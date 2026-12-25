class_name MenuUi
extends Control
## Main menu: rank and money on top, sections on the left, the chosen page on the right.
## Emits `play` with everything a battle needs: {side, armies, level, map, mission}

signal play(o: Dictionary)
signal settings_changed

const NAV := [["campaign", "flag"], ["missions", "attack"], ["maps", "map"], ["shop", "coin"], ["gear", "shield"], ["generals", "officer"], ["settings", "gear"]]
const ORDER := ["ussr", "usa", "germany"]
const SHOP := [["gear", "gear"], ["shells", "shells"], ["camo", "camos"], ["grade", "grades"]]
const TRY := {"ussr": "ussr_tank_04", "usa": "usa_tank_04", "germany": "ger_tank_04"}
const PLACES := ["map_01", "map_02", "map_03", "map_04", "map_05", "map_06", "map_07", "map_08", "map_09", "map_10"]
const NAVW := 226.0
var top: HBoxContainer
var body: MarginContainer
var page := ""
var navs := {}
var note: Label
var pick_m := 0
var pick_map := 3
var cat := "gear"
var army := "ussr"
var foe := "germany"
var level := 1
var staff := "ussr"
var _tw: Tween
static var _info := {}


func _init() -> void:
	theme = Look.theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _ready() -> void:
	army = Cfg.v.army if Cfg.v.army in ORDER else "ussr"
	foe = Cfg.v.foe if Cfg.v.foe in ORDER and Cfg.v.foe != army else ORDER[(ORDER.find(army) + 2) % 3]
	level = Cfg.v.level
	staff = army
	pick_map = maxi(0, PLACES.find(Cfg.v.map))
	pick_m = Profile.next_mission()
	var sh := TextureRect.new()
	var g := Gradient.new()
	g.colors = PackedColorArray([Color(.02, .02, .015, .92), Color(.02, .02, .015, .60), Color(.02, .02, .015, .10)])
	g.offsets = PackedFloat32Array([0, .30, .75])
	var gt := GradientTexture2D.new()
	gt.gradient = g
	sh.texture = gt
	sh.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	sh.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	sh.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(sh)
	var bar := PanelContainer.new()
	bar.add_theme_stylebox_override("panel", Look.box(Color(.05, .053, .045, .93), Look.LINE, 0, 8))
	bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	bar.custom_minimum_size.y = 58
	add_child(bar)
	top = HBoxContainer.new()
	top.add_theme_constant_override("separation", 16)
	bar.add_child(top)
	var nav := VBoxContainer.new()
	nav.add_theme_constant_override("separation", 7)
	nav.position = Vector2(24, 78)
	nav.custom_minimum_size.x = NAVW
	add_child(nav)
	for n in NAV:
		navs[n[0]] = _nav(nav, n[0], n[1], func(): show_page(n[0]))
	_nav(nav, "gallery", "army", func(): get_tree().change_scene_to_file("res://scenes/tools/gallery.tscn"))
	if not Cfg.phone:
		_nav(nav, "quit", "stop", func(): get_tree().quit())
	body = MarginContainer.new()
	body.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	body.offset_left = NAVW + 44
	body.offset_top = 74
	body.offset_right = -22
	body.offset_bottom = -16
	body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(body)
	note = Look.label("", 22, Look.AMBER, Look.bold())
	note.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	note.grow_horizontal = Control.GROW_DIRECTION_BOTH
	note.grow_vertical = Control.GROW_DIRECTION_BEGIN
	note.position.y -= 26
	note.add_theme_constant_override("outline_size", 8)
	note.add_theme_color_override("font_outline_color", Color(0, 0, 0, .85))
	add_child(note)
	_top()
	show_page(page if page else "home")


func say(t: String, col := Look.AMBER) -> void:
	if _tw:
		_tw.kill()
	note.text = t
	note.add_theme_color_override("font_color", col)
	note.modulate.a = 1
	_tw = note.create_tween()
	_tw.tween_interval(2.2)
	_tw.tween_property(note, "modulate:a", 0.0, .5)


## Wide button with a sign on the left.
func _nav(to: Node, k: String, ic: String, cb: Callable) -> Button:
	var b := Look.button("", cb, 22)
	b.custom_minimum_size = Vector2(NAVW, 53 if Cfg.phone else 56)
	b.set_meta("key", k)
	b.draw.connect(func():
		var on: bool = page == k
		var col := Look.AMBER if on else Look.PAPER
		if on:
			b.draw_rect(Rect2(0, 0, 4, b.size.y), Look.AMBER)
		Icons.draw(b, ic, Vector2(30, b.size.y / 2), 24, col)
		b.draw_string(Look.bold(), Vector2(58, b.size.y / 2 + 8), Loc.t(k), HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 62, 23, col))
	to.add_child(b)
	return b


func _sign(k: String, s: float, col := Look.PAPER) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(s, s)
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func(): Icons.draw(c, k, c.size / 2, s * .9, col))
	return c


func _money(to: Node, gold: bool, n: int, size := 24) -> void:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 6)
	h.tooltip_text = Loc.t("gold" if gold else "silver")
	h.add_child(_sign("coin", size + 2, Look.GOLD if gold else Look.SILVER))
	h.add_child(Look.label(_num(n), size, Look.GOLD if gold else Look.SILVER, Look.head()))
	to.add_child(h)


static func _num(n: int) -> String:
	var s := str(n)
	return s if n < 10000 else s.insert(s.length() - 3, " ")


func _top() -> void:
	for c in top.get_children():
		c.queue_free()
	var sp0 := Control.new()
	sp0.custom_minimum_size.x = 8
	top.add_child(sp0)
	var t := Look.button(Loc.t("title"), func(): show_page("home"), 27)
	t.add_theme_font_override("font", Look.head())
	for k in ["normal", "hover", "pressed"]:
		t.add_theme_stylebox_override(k, StyleBoxEmpty.new())
	top.add_child(t)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(sp)
	var bdg := Control.new()
	bdg.custom_minimum_size = Vector2(30, 38)
	bdg.draw.connect(func(): Look.badge(bdg, Rect2(Vector2.ZERO, bdg.size), Profile.rank()))
	top.add_child(bdg)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 1)
	v.add_child(Look.label(Profile.rank_name(), 20, Look.PAPER, Look.bold()))
	var pb := ProgressBar.new()
	pb.show_percentage = false
	pb.custom_minimum_size = Vector2(190, 6)
	pb.max_value = 1
	pb.value = Profile.rank_part()
	pb.add_theme_stylebox_override("background", Look.box(Color(.16, .165, .135), Look.LINE, 0, 0))
	pb.add_theme_stylebox_override("fill", Look.box(Look.AMBER, Look.LINE, 0, 0))
	v.add_child(pb)
	v.tooltip_text = "%s: %d" % [Loc.t("xp"), Profile.v.xp]
	top.add_child(v)
	var r := Profile.rank()
	top.add_child(Look.label("%s / %s XP" % [_num(Profile.v.xp), _num(Profile.RANKS[mini(r + 1, Profile.RANKS.size() - 1)][0])], 18, Look.DIM))
	_money(top, false, Profile.v.silver)
	_money(top, true, Profile.v.gold)
	var sp2 := Control.new()
	sp2.custom_minimum_size.x = 8
	top.add_child(sp2)


func show_page(k: String) -> void:
	page = k
	for c in body.get_children():
		body.remove_child(c)
		c.queue_free()
	for n in navs:
		navs[n].queue_redraw()
	match k:
		"campaign": _campaign()
		"missions": _missions()
		"maps": _maps()
		"shop": _shop()
		"gear": _gear()
		"generals": _generals()
		"settings": _settings()
		_: _home()


## Draws the page again after a purchase or a choice.
func again() -> void:
	_top()
	show_page.call_deferred(page)


func _sheet(title: String, hint := "") -> VBoxContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.box(Color(.05, .054, .045, .90), Look.LINE, 1, 14))
	body.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	p.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 18)
	h.name = "head"
	v.add_child(h)
	h.add_child(Look.label(title, 34, Look.PAPER, Look.head()))
	if hint:
		var l := Look.label(hint, 18, Look.DIM)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(l)
	return v


func _wrap(t: String, size: int, col := Look.PAPER, font: Font = null) -> Label:
	var l := Look.label(t, size, col, font)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


func _go(txt: String, cb: Callable, size := 30) -> Button:
	var p := Look.button(txt, cb, size)
	p.add_theme_stylebox_override("normal", Look.box(Color(.62, .37, .08, .97), Look.AMBER, 1, 11))
	p.add_theme_stylebox_override("hover", Look.box(Color(.76, .46, .10, 1), Look.AMBER, 1, 11))
	p.add_theme_font_override("font", Look.head())
	return p


static func info(id: String) -> Dictionary:
	if not _info.has(id):
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/%s.json" % id))
		_info[id] = {"name": [d.ru, d.en], "note": d.get("note", ["Разрушенный завод и дома у Волги.", "A ruined plant and houses at the Volga."]), "year": int(d.get("year", 1942))}
	return _info[id]


static func picture(id: String) -> Texture2D:
	var p := "res://assets/ui/%s.jpg" % id
	return load(p) if ResourceLoader.exists(p) else null


## Picture button with a caption. o: {tex, title, sub, stars (-1 none), lock, on}
func _card(o: Dictionary, size: Vector2, cb: Callable) -> Button:
	var b := Look.button("", cb)
	b.custom_minimum_size = size
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.set_meta("title", o.title)
	b.clip_contents = true
	b.draw.connect(func():
		var r := Rect2(Vector2(2, 2), b.size - Vector2(4, 4))
		if o.tex:
			var a: Vector2 = o.tex.get_size()
			var k := maxf(r.size.x / a.x, r.size.y / a.y)
			var q := r.size / k
			b.draw_texture_rect_region(o.tex, r, Rect2((a - q) / 2, q), Color(.38, .38, .38) if o.get("lock", false) else Color.WHITE)
		var h := 48.0 if o.get("sub", "") else 28.0
		b.draw_rect(Rect2(r.position.x, r.end.y - h, r.size.x, h), Color(.03, .032, .026, .84))
		var f := Look.bold()
		var fs := 19
		while f.get_string_size(o.title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > r.size.x - 14 and fs > 12:
			fs -= 1
		b.draw_string(f, Vector2(9, r.end.y - h + 20), o.title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Look.PAPER)
		if o.get("sub", ""):
			b.draw_string(Look.body(), Vector2(9, r.end.y - 8), o.sub, HORIZONTAL_ALIGNMENT_LEFT, r.size.x - 14, 16, Look.DIM)
		if o.get("stars", -1) >= 0:
			b.draw_rect(Rect2(r.end.x - 64, r.position.y, 64, 24), Color(.03, .032, .026, .75))
			for i in 3:
				Icons.draw(b, "star", Vector2(r.end.x - 53 + i * 20, r.position.y + 12), 17, Look.AMBER if i < o.stars else Color(.35, .34, .29))
		if o.get("lock", false):
			Icons.draw(b, "lock", r.get_center() - Vector2(0, h / 2), 34, Look.AMBER)
		if o.get("on", false):
			b.draw_rect(Rect2(Vector2(1.5, 1.5), b.size - Vector2(3, 3)), Look.AMBER, false, 3))
	return b


# ---------------------------------------------------------------- pages

func _home() -> void:
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 10)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	body.add_child(v)
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_left", 46)
	m.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(m)
	var w := VBoxContainer.new()
	w.mouse_filter = Control.MOUSE_FILTER_IGNORE
	w.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	w.add_theme_constant_override("separation", 10)
	m.add_child(w)
	var t := Look.label(Loc.t("title"), 96, Look.PAPER, Look.head())
	t.add_theme_constant_override("outline_size", 10)
	t.add_theme_color_override("font_outline_color", Color(0, 0, 0, .35))
	w.add_child(t)
	w.add_child(Look.label(Loc.t("subtitle"), 28, Look.AMBER))
	var i := Profile.next_mission()
	var q: Dictionary = Profile.missions[i]
	var c := _card({"tex": picture(q.map), "title": "%d. %s" % [i + 1, Loc.pick(q.name)], "sub": "%s, %s" % [Loc.pick(info(q.map).name), Loc.t(q.armies[int(q.side)])], "stars": Profile.stars(q.id)}, Vector2(470, 236), func(): pick_m = i; show_page("campaign"))
	w.add_child(c)
	w.add_child(_go(Loc.t("continue"), func(): _start_mission(i), 32))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	w.add_child(h)
	for k in [["maps", "map_h"], ["watch", ""]]:
		var b := Look.button(Loc.t("play") + ": " + Loc.pick(info(PLACES[pick_map]).name) if k[0] == "maps" else Loc.t("watch"), (func(): _start_map(false)) if k[0] == "maps" else (func(): _start_map(true)), 20)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(b)


func _start_mission(i: int) -> void:
	if not Profile.open(i):
		say(Loc.t("locked"))
		return
	var m: Dictionary = Profile.missions[i]
	play.emit({"side": int(m.side), "armies": m.armies, "level": int(m.level), "map": m.map, "mission": m})


func _start_map(watch: bool) -> void:
	var p := [army, foe]
	p.sort_custom(func(a, z): return ORDER.find(a) < ORDER.find(z))
	play.emit({"side": -1 if watch else p.find(army), "armies": p, "level": level, "map": PLACES[pick_map], "mission": {}})


static func goal_of(m: Dictionary) -> String:
	var t := Loc.t("g_" + m.goal.kind)
	if m.goal.has("id"):
		var d = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/%s.json" % m.map))
		for p in d.points:
			if p.id == m.goal.id:
				t += " «%s»" % (p.ru if Loc.ru else p.en)
	if m.goal.has("t"):
		t += ", %d:%02d" % [int(m.goal.t) / 60, int(m.goal.t) % 60]
	return t


## What a mission is about, on the right or under the cards.
func _brief(to: Container, i: int) -> void:
	var m: Dictionary = Profile.missions[i]
	to.add_child(Look.label("%d. %s" % [i + 1, Loc.pick(m.name)], 32, Look.PAPER, Look.head()))
	to.add_child(Look.label("%s   %s: %s   %s: %s" % [Loc.pick(info(m.map).name), Loc.t("side"), Loc.t(m.armies[int(m.side)]), Loc.t("foe"), Loc.t(m.armies[1 - int(m.side)])], 19, Look.AMBER))
	to.add_child(_wrap(Loc.pick(m.text), 21))
	var g := HBoxContainer.new()
	g.add_theme_constant_override("separation", 10)
	g.add_child(_sign("attack", 24, Look.GOOD))
	g.add_child(_wrap(goal_of(m), 21, Look.GOOD, Look.bold()))
	to.add_child(g)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	h.add_child(Look.label(Loc.t("reward") if Profile.stars(m.id) == 0 else Loc.t("done"), 19, Look.DIM))
	if Profile.stars(m.id) == 0:
		_money(h, false, int(m.silver), 20)
		_money(h, true, int(m.gold), 20)
		h.add_child(Look.label("+%d XP" % int(m.xp), 20, Look.AMBER, Look.head()))
	to.add_child(h)
	var ge := Profile.chosen(m.armies[int(m.side)])
	if ge:
		to.add_child(Look.label("%s%s, %s" % [Loc.t("you_gen"), Loc.pick(ge.name), Loc.t("b_" + ge.branch).to_lower()], 19, Look.DIM))


func _campaign() -> void:
	var v := _sheet(Loc.t("campaign"), Loc.t("camp_h"))
	var line := Control.new()
	line.custom_minimum_size.y = 96
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	v.add_child(line)
	var n := Profile.missions.size()
	line.draw.connect(func():
		for i in n - 1:
			var y := 34.0
			var x := func(k: int) -> float: return line.size.x * (k + .5) / n
			line.draw_line(Vector2(x.call(i) + 30, y), Vector2(x.call(i + 1) - 30, y), Look.AMBER if Profile.open(i + 1) else Look.LINE, 3)
		for i in n:
			var x := line.size.x * (i + .5) / n
			var t := str(int(Profile.missions[i].year))
			line.draw_string(Look.body(), Vector2(x - 16, 92), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Look.DIM))
	for i in n:
		var b := Look.button("", func(): pick_m = i; again())
		b.set_meta("title", str(i + 1))
		b.custom_minimum_size = Vector2(56, 56)
		line.add_child(b)
		var put := func(): b.position = Vector2(line.size.x * (i + .5) / n - 28, 6)
		line.resized.connect(put)
		put.call()
		b.draw.connect(func():
			var op := Profile.open(i)
			if i == pick_m:
				b.draw_rect(Rect2(Vector2(1.5, 1.5), b.size - Vector2(3, 3)), Look.AMBER, false, 3)
			if not op:
				Icons.draw(b, "lock", b.size / 2, 22, Color(.45, .44, .38))
				return
			var t := str(i + 1)
			var w := Look.head().get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 26).x
			b.draw_string(Look.head(), Vector2(28 - w / 2, 31), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Look.PAPER)
			for s in 3:
				Icons.draw(b, "star", Vector2(14 + s * 14, 44), 12, Look.AMBER if s < Profile.stars(Profile.missions[i].id) else Color(.35, .34, .29)))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var m: Dictionary = Profile.missions[pick_m]
	var pic := _card({"tex": picture(m.map), "title": Loc.pick(info(m.map).name), "sub": Loc.pick(info(m.map).note), "stars": Profile.stars(m.id), "lock": not Profile.open(pick_m)}, Vector2(420, 250), func(): pass)
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.size_flags_vertical = Control.SIZE_EXPAND_FILL
	h.add_child(pic)
	var w := VBoxContainer.new()
	w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	w.size_flags_stretch_ratio = 1.15
	w.add_theme_constant_override("separation", 9)
	h.add_child(w)
	_brief(w, pick_m)
	var sp := Control.new()
	sp.size_flags_vertical = Control.SIZE_EXPAND_FILL
	w.add_child(sp)
	w.add_child(_wrap(Loc.t("stars_h"), 17, Look.DIM))
	var s := _go(Loc.t("start") if Profile.open(pick_m) else Loc.t("locked"), func(): _start_mission(pick_m), 30 if Profile.open(pick_m) else 19)
	s.disabled = not Profile.open(pick_m)
	w.add_child(s)


func _missions() -> void:
	var v := _sheet(Loc.t("missions"), Loc.t("stars_h"))
	var g := GridContainer.new()
	g.columns = 5
	g.add_theme_constant_override("h_separation", 9)
	g.add_theme_constant_override("v_separation", 9)
	v.add_child(g)
	for i in Profile.missions.size():
		var m: Dictionary = Profile.missions[i]
		g.add_child(_card({"tex": picture(m.map), "title": "%d. %s" % [i + 1, Loc.pick(m.name)], "sub": Loc.pick(info(m.map).name), "stars": Profile.stars(m.id), "lock": not Profile.open(i), "on": i == pick_m}, Vector2(150, 132 if size.y < 800 else 170), func(): pick_m = i; again()))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 20)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var w := VBoxContainer.new()
	w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	w.add_theme_constant_override("separation", 6)
	h.add_child(w)
	_brief(w, pick_m)
	var s := _go(Loc.t("start") if Profile.open(pick_m) else Loc.t("locked"), func(): _start_mission(pick_m), 32 if Profile.open(pick_m) else 18)
	s.disabled = not Profile.open(pick_m)
	s.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	s.custom_minimum_size = Vector2(230, 76)
	s.size_flags_vertical = Control.SIZE_SHRINK_END
	h.add_child(s)


func _maps() -> void:
	var v := _sheet(Loc.t("maps"), Loc.t("map_h"))
	var g := GridContainer.new()
	g.columns = 5
	g.add_theme_constant_override("h_separation", 9)
	g.add_theme_constant_override("v_separation", 9)
	v.add_child(g)
	for i in PLACES.size():
		var d := info(PLACES[i])
		g.add_child(_card({"tex": picture(PLACES[i]), "title": Loc.pick(d.name), "on": i == pick_map}, Vector2(150, 118 if size.y < 800 else 160), func(): pick_map = i; Cfg.put("map", PLACES[i]); again()))
	v.add_child(_wrap("%s. %s" % [Loc.pick(info(PLACES[pick_map]).name), Loc.pick(info(PLACES[pick_map]).note)], 20, Look.PAPER, Look.bold()))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 22)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var w := VBoxContainer.new()
	w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	w.add_theme_constant_override("separation", 5)
	h.add_child(w)
	var names := [Loc.t("ussr"), Loc.t("usa"), Loc.t("germany")]
	w.add_child(Look.label(Loc.t("side"), 18, Look.DIM))
	w.add_child(SettingsUi.choice(names, ORDER.find(army), func(i): _army(ORDER[i], foe), 22))
	w.add_child(Look.label(Loc.t("foe"), 18, Look.DIM))
	w.add_child(SettingsUi.choice(names, ORDER.find(foe), func(i): _army(army, ORDER[i]), 20))
	w.add_child(Look.label(Loc.t("level"), 18, Look.DIM))
	w.add_child(SettingsUi.choice([Loc.t("l0"), Loc.t("l1"), Loc.t("l2")], level, func(i): level = i; Cfg.put("level", i), 20))
	var e := VBoxContainer.new()
	e.alignment = BoxContainer.ALIGNMENT_END
	e.add_theme_constant_override("separation", 8)
	e.custom_minimum_size.x = 270
	h.add_child(e)
	e.add_child(Look.button(Loc.t("watch"), func(): _start_map(true), 20))
	e.add_child(_go(Loc.t("play"), func(): _start_map(false), 36))


func _army(a: String, f: String) -> void:
	if a == f:                     # the two cannot be the same: swap them
		if a == army:
			a = foe
		else:
			f = army
	army = a
	foe = f
	staff = a
	Cfg.put("army", a)
	Cfg.put("foe", f)
	again()


# ---------------------------------------------------------------- shop

func _swatch(i: Dictionary, s: Vector2) -> Control:
	var c := ColorRect.new()
	c.custom_minimum_size = s
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/swatch.gdshader")
	m.set_shader_parameter("noise", Art.tex("noise.png"))
	m.set_shader_parameter("size", s)
	if i.cat == "camo":
		m.set_shader_parameter("a", Vector3(i.a[0], i.a[1], i.a[2]))
		m.set_shader_parameter("b", Vector3(i.b[0], i.b[1], i.b[2]))
		m.set_shader_parameter("scale", i.scale)
		m.set_shader_parameter("kind", int(i.kind))
	else:
		var g: Dictionary = TerrainView.GRADES[i.id]
		m.set_shader_parameter("kind", 9)
		m.set_shader_parameter("pic", picture("map_04"))
		m.set_shader_parameter("con", g.c)
		m.set_shader_parameter("sat", g.s)
		for k in 3:
			m.set_shader_parameter("l%d" % k, Vector3(g.lut[k][0], g.lut[k][1], g.lut[k][2]))
	c.material = m
	return c


## One thing in the shop or in the store room.
func _good(i: Dictionary, wear_only := false) -> Control:
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var worn := Profile.worn(i)
	p.add_theme_stylebox_override("panel", Look.box(Color(.13, .115, .07, .96) if worn else Look.INK2, Look.AMBER if worn else Look.LINE, 1, 9))
	p.set_meta("id", i.id)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	p.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 9)
	v.add_child(h)
	if i.cat in ["camo", "grade"]:
		h.add_child(_swatch(i, Vector2(78, 46)))
	else:
		h.add_child(_sign(i.icon, 38, Look.AMBER if worn else Look.PAPER))
	var t := _wrap(Loc.pick(i.name), 19, Look.PAPER, Look.bold())
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	t.add_theme_constant_override("line_spacing", -4)
	h.add_child(t)
	var tx := _wrap(Loc.pick(i.text), 18, Look.DIM)
	tx.size_flags_vertical = Control.SIZE_EXPAND_FILL
	tx.add_theme_constant_override("line_spacing", -3)
	v.add_child(tx)
	var n: int = Profile.v.stock.get(i.id, 0)
	var b := HBoxContainer.new()
	b.add_theme_constant_override("separation", 6)
	v.add_child(b)
	var mine: bool = n > 0 if i.cat == "shells" else Profile.has(i.id)
	if i.cat == "shells" and n > 0:
		b.add_child(Look.label("×%d" % n, 20, Look.GOOD, Look.head()))
	if mine:
		var w := Look.button(Loc.t("off") if worn else Loc.t("take"), func(): _wear(i), 18)
		w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		w.set_meta("act", "wear")
		b.add_child(w)
	if not wear_only and (not mine or i.cat == "shells"):
		b.add_child(_buy_button(i, func(): _buy(i)))
	return p


## "Buy" with the price, or what is missing.
func _buy_button(i: Dictionary, cb: Callable) -> Button:
	var lock := Profile.rank() < int(i.rank)
	var b := Look.button("", cb, 18)
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size = Vector2(96, 38)
	b.set_meta("act", "buy")
	b.set_meta("id", i.id)
	if not lock:
		b.add_theme_stylebox_override("normal", Look.box(Color(.24, .27, .13, .97), Look.GOOD.darkened(.2), 1, 8))
	b.draw.connect(func():
		var f := Look.bold()
		if lock:
			Icons.draw(b, "lock", Vector2(17, b.size.y / 2), 16, Look.DIM)
			b.draw_string(f, Vector2(31, b.size.y / 2 + 6), Profile.rank_name(int(i.rank)), HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 35, 16, Look.DIM)
			return
		var gold: bool = i.gold > 0
		var pr := _num(int(i.gold if gold else i.silver))
		var poor: bool = Profile.v.gold < i.gold or Profile.v.silver < i.silver
		var a := f.get_string_size(Loc.t("buy"), HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		var z := Look.head().get_string_size(pr, HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x
		var x := (b.size.x - a - z - 28) / 2
		if x < 4:                            # a narrow button shows the price only
			x = (b.size.x - z - 22) / 2 - a - 6
		else:
			b.draw_string(f, Vector2(x, b.size.y / 2 + 6), Loc.t("buy"), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Look.PAPER)
		Icons.draw(b, "coin", Vector2(x + a + 15, b.size.y / 2), 17, Look.GOLD if gold else Look.SILVER)
		b.draw_string(Look.head(), Vector2(x + a + 27, b.size.y / 2 + 6), pr, HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Look.RED.lightened(.2) if poor else (Look.GOLD if gold else Look.SILVER)))
	return b


func _why(no: String, i: Dictionary) -> void:
	match no:
		"rank": say(Loc.t("need_rank") + Profile.rank_name(int(i.rank)), Look.RED.lightened(.2))
		"silver", "gold": say(Loc.t("no_" + no), Look.RED.lightened(.2))
		"slots": say(Loc.t("no_slots"), Look.RED.lightened(.2))


func _buy(i: Dictionary) -> void:
	var no := Profile.buy(i)
	if no != "":
		_why(no, i)
		return
	Sfx.click("capture")
	if i.get("cat", "") in ["camo", "grade"]:
		Profile.wear(i)
	say(Loc.t("bought") + Loc.pick(i.name), Look.GOOD)
	again()


func _wear(i: Dictionary) -> void:
	var no := Profile.wear(i)
	if no != "":
		_why(no, i)
		return
	settings_changed.emit()
	again()


func _scroll(v: Container) -> VBoxContainer:
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	v.add_child(s)
	var w := VBoxContainer.new()
	w.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	w.add_theme_constant_override("separation", 8)
	s.add_child(w)
	return w


func _grid(to: Container, cols: int) -> GridContainer:
	var g := GridContainer.new()
	g.columns = cols
	g.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	to.add_child(g)
	return g


func _shop() -> void:
	var v := _sheet(Loc.t("shop"), Loc.t({"gear": "gear_h", "shells": "shells_h", "camo": "camos_h", "grade": "grades_h"}[cat]))
	var sw := Look.button(Loc.t("swap"), func():
		if Profile.swap():
			Sfx.click("capture")
			again()
		else:
			say(Loc.t("no_gold"), Look.RED.lightened(.2)), 18)
	sw.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sw.set_meta("act", "swap")
	v.get_node("head").add_child(sw)
	v.add_child(SettingsUi.choice(SHOP.map(func(c): return Loc.t(c[1])), SHOP.map(func(c): return c[0]).find(cat), func(i): cat = SHOP[i][0]; again(), 21))
	var w := _scroll(v)
	if cat == "camo":
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 12)
		h.size_flags_vertical = Control.SIZE_EXPAND_FILL
		w.add_child(h)
		var g := _grid(h, 2)
		for i in Profile.shop.filter(func(x): return x.cat == cat):
			g.add_child(_good(i))
		h.add_child(_preview())
		return
	var g := _grid(w, 4 if size.x < 1500 else 5)
	for i in Profile.shop.filter(func(x): return x.cat == cat):
		var c := _good(i)
		c.custom_minimum_size = Vector2(0, 148)
		g.add_child(c)


## The tank of the army turning on a stand, in the chosen paint.
func _preview() -> Control:
	var c := SubViewportContainer.new()
	c.stretch = true
	c.custom_minimum_size = Vector2(minf(430, size.x * .27), 300)
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var s := SubViewport.new()
	s.own_world_3d = true
	s.transparent_bg = true
	s.msaa_3d = Viewport.MSAA_2X
	c.add_child(s)
	var t := UnitView.TankV.new()
	var u := Sim.Tank.new()
	u.def = Defs.units[TRY[army]]
	s.add_child(t)
	t.setup(u)
	t.set_process(false)
	Art.camo(t.mats, Profile.item(Profile.v.camo))
	var cam := Camera3D.new()
	cam.fov = 30
	s.add_child(cam)
	cam.look_at_from_position(Vector3(0, 5.0, 17.5), Vector3(0, 1.1, 0))
	for l in [[Vector3(-40, 35, 0), Color(1, .93, .82), 1.5], [Vector3(-20, -140, 0), Color(.6, .72, 1), .55]]:
		var d := DirectionalLight3D.new()
		d.rotation_degrees = l[0]
		d.light_color = l[1]
		d.light_energy = l[2]
		s.add_child(d)
	var e := WorldEnvironment.new()
	e.environment = Environment.new()
	e.environment.background_mode = Environment.BG_CLEAR_COLOR
	e.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.environment.ambient_light_color = Color(.62, .66, .70)
	e.environment.ambient_light_energy = .55
	e.environment.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.environment.tonemap_exposure = 1.05
	s.add_child(e)
	var tw := t.create_tween().set_loops()
	t.rotation.y = 2.3
	tw.tween_property(t, "rotation:y", 2.3 + TAU, 16.0).from(2.3)
	return c


func _gear() -> void:
	var v := _sheet(Loc.t("gear"), "")
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var w := _scroll(h)
	w.get_parent().size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for c in SHOP:
		var row := HBoxContainer.new()
		w.add_child(row)
		var t := Loc.t(c[1])
		if c[0] in ["gear", "shells"]:
			t += "  %d / %d" % [Profile.v[c[0]].size(), Profile.GEAR if c[0] == "gear" else Profile.SHELLS]
		var l := Look.label(t, 22, Look.AMBER, Look.bold())
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(l)
		row.add_child(Look.button(Loc.t("shop"), func(): cat = c[0]; show_page("shop"), 17))
		var own := Profile.shop.filter(func(i): return i.cat == c[0] and (Profile.v.stock.get(i.id, 0) > 0 if c[0] == "shells" else Profile.has(i.id)))
		if own.is_empty():
			w.add_child(_wrap(Loc.t({"gear": "gear_h", "shells": "shells_h", "camo": "camos_h", "grade": "grades_h"}[c[0]]), 17, Look.DIM))
			continue
		var g := _grid(w, 3)
		for i in own:
			g.add_child(_good(i, true))
		for k in 3 - mini(3, own.size()):
			var e := Control.new()
			e.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			g.add_child(e)
	h.add_child(_preview())


# ---------------------------------------------------------------- generals

func _generals() -> void:
	var v := _sheet(Loc.t("generals"), Loc.t("gen_h"))
	v.add_child(SettingsUi.choice([Loc.t("ussr"), Loc.t("usa"), Loc.t("germany")], ORDER.find(staff), func(i): staff = ORDER[i]; again(), 21))
	var w := _scroll(v)
	var g := _grid(w, 4)
	for q in Profile.staff(staff):
		g.add_child(_officer(q))


func _officer(q: Dictionary) -> Control:
	var on: bool = Profile.chosen(q.army).get("id", "") == q.id
	var p := PanelContainer.new()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	p.add_theme_stylebox_override("panel", Look.box(Color(.13, .115, .07, .96) if on else Look.INK2, Look.AMBER if on else Look.LINE, 1, 9))
	p.set_meta("id", q.id)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	p.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 9)
	v.add_child(h)
	var face := Control.new()
	face.custom_minimum_size = Vector2(78, 88)
	face.clip_contents = true
	face.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tex := Icons.portrait(q.id)
	if tex == null:
		tex = Icons.portrait({"ussr": "ussr", "usa": "usa", "germany": "ger"}[q.army] + "_inf_09")
	face.draw.connect(func():
		var c := Look.ARMY[q.army] as Color
		face.draw_rect(Rect2(Vector2.ZERO, face.size), c.darkened(.72))
		face.draw_rect(Rect2(0, 0, face.size.x, face.size.y * .5), Color(c.darkened(.45), .5))
		if tex:
			var a := tex.get_size()
			var k := maxf(face.size.x / a.x, face.size.y / a.y)
			face.draw_texture_rect(tex, Rect2((face.size - a * k) / 2, a * k), false)
		face.draw_rect(Rect2(Vector2.ZERO, face.size), Look.LINE, false, 1))
	h.add_child(face)
	var t := VBoxContainer.new()
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.alignment = BoxContainer.ALIGNMENT_CENTER
	t.add_theme_constant_override("separation", 1)
	h.add_child(t)
	var br := HBoxContainer.new()
	br.add_child(_sign(Look.BRANCH[q.branch], 24, Look.AMBER))
	t.add_child(br)
	t.add_child(_wrap(Loc.pick(q.name), 19, Look.PAPER, Look.bold()))
	t.add_child(_wrap(Loc.t("b_" + q.branch), 16, Look.AMBER))
	var l1 := _wrap(Loc.pick(q.passive), 18, Look.PAPER)
	l1.add_theme_constant_override("line_spacing", -3)
	v.add_child(l1)
	var l2 := _wrap("%s: %s" % [Loc.pick(q.skill), Loc.pick(q.text)], 17, Look.DIM)
	l2.add_theme_constant_override("line_spacing", -3)
	l2.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(l2)
	if Profile.serves(q):
		var b := Look.button(Loc.t("appointed" if on else "appoint"), func(): Profile.choose(q); again(), 18)
		b.disabled = on
		b.set_meta("act", "wear")
		v.add_child(b)
	else:
		v.add_child(_buy_button(q, func():
			_buy(q)
			if Profile.has(q.id):
				Profile.choose(q)))
	return p


# ---------------------------------------------------------------- settings

func _settings() -> void:
	var v := _sheet(Loc.t("settings"))
	var w := _scroll(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 40)
	w.add_child(h)
	var a := VBoxContainer.new()
	var z := VBoxContainer.new()
	for c in [a, z]:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.add_theme_constant_override("separation", 10)
		h.add_child(c)
	a.add_child(Look.label(Loc.t("graphics"), 26, Look.AMBER, Look.head()))
	a.add_child(SettingsUi.choice([Loc.t("q0"), Loc.t("q1"), Loc.t("q2"), Loc.t("q3")], Cfg.v.quality, func(i): Cfg.put("quality", i); settings_changed.emit(), 20))
	SettingsUi.fps(a)
	a.add_child(_wrap(Loc.t("fps_h"), 17, Look.DIM))
	a.add_child(Look.label(Loc.t("grades"), 20, Look.DIM))
	var g := _grid(a, 3)
	var all := [{"id": "none", "name": ["Обычная", "Natural"]}] + Profile.shop.filter(func(i): return i.cat == "grade")
	for i in all:
		var free: bool = i.id == "none" or Profile.has(i.id)
		var b := Look.button(Loc.pick(i.name), func():
			if free:
				Cfg.put("grade", i.id)
				settings_changed.emit()
				again()
			else:
				cat = "grade"
				show_page("shop"), 18)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.set_meta("act", "grade")
		if not free:
			b.add_theme_color_override("font_color", Look.DIM.darkened(.2))
		SettingsUi._mark(b, Cfg.v.grade == i.id)
		g.add_child(b)
	if not Cfg.phone:
		var e := CheckButton.new()
		e.text = Loc.t("edge")
		e.focus_mode = Control.FOCUS_NONE
		e.button_pressed = Cfg.v.edge
		e.toggled.connect(func(x): Cfg.put("edge", x))
		a.add_child(e)
	z.add_child(Look.label(Loc.t("sound"), 26, Look.AMBER, Look.head()))
	SettingsUi.sliders(z)
	z.add_child(Look.label(Loc.t("language"), 26, Look.AMBER, Look.head()))
	z.add_child(SettingsUi.choice(["Русский", "English"], 0 if Loc.ru else 1, func(i):
		Loc.ru = i == 0
		Cfg.put("lang", "ru" if i == 0 else "en")
		for n in navs:
			navs[n].queue_redraw()
		get_tree().call_group("menu_text", "queue_redraw")
		again()))
