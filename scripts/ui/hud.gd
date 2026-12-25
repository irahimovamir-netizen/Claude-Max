class_name Hud
extends Control
## Battle interface. Same layout for mouse and fingers, bigger on the phone.

var g: Node
var res_l := {}
var time_l: Label
var tick_l := []
var tick_bar := []
var pts := []
var mini: Minimap
var cards: HBoxContainer
var info_t: Label
var info_s: Label
var cmd: HBoxContainer
var cmds := {}
var shop: GridContainer
var shop_items := {}
var tabs := []
var tab := "call"
var feed: VBoxContainer
var note: Label
var powers := {}
var sel_panel: PanelContainer
var _sig := ""
var hq_l: Label
var goal_l: Label
var hint: PanelContainer
var tip: Label
var _warn_t: Tween
const MAP := Vector2(168, 144)
const CARD := Vector2(106, 94)
const BUILD := ["ammo", "fuel", "barracks", "shop", "hospital", "comms", "bunker", "gun", "aa", "hq"]


func setup(game: Node) -> void:
	g = game
	theme = Look.theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_top()
	_left()
	_sel()
	_right()
	feed = VBoxContainer.new()
	feed.position = Vector2(16, MAP.y + 32)
	feed.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(feed)
	note = Look.label("", 26, Look.AMBER, Look.bold())
	note.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	note.position.y = 122
	note.grow_horizontal = Control.GROW_DIRECTION_BOTH
	note.add_theme_constant_override("outline_size", 6)
	note.add_theme_color_override("font_outline_color", Color(0, 0, 0, .7))
	add_child(note)
	hq_l = Look.label("", 40, Look.RED, Look.head())
	hq_l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	hq_l.position.y = 156
	hq_l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	hq_l.add_theme_constant_override("outline_size", 8)
	hq_l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .8))
	add_child(hq_l)


func _sign(k: String, s := 24.0, col := Look.PAPER) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(s, s)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	c.draw.connect(func(): Icons.draw(c, k, c.size / 2, s * .92, col))
	return c


func _top() -> void:
	var l := PanelContainer.new()
	l.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.LINE, 1, 8))
	l.position = Vector2(MAP.x + 30, 12)
	add_child(l)
	var h := GridContainer.new()             # two by two beside the map
	h.columns = 4
	h.add_theme_constant_override("h_separation", 8)
	h.add_theme_constant_override("v_separation", 6)
	l.add_child(h)
	for k in ["men", "ammo", "fuel", "army"]:
		var s := _sign(k, 26, Look.AMBER if k != "army" else Look.PAPER)
		h.add_child(s)
		var v := VBoxContainer.new()
		v.add_theme_constant_override("separation", -7)
		var a := Look.label("0", 25, Look.PAPER, Look.head())
		a.custom_minimum_size.x = 62
		var c := Look.label("", 15, Look.DIM)
		v.add_child(a)
		v.add_child(c)
		v.tooltip_text = Loc.t(k)
		h.add_child(v)
		res_l[k] = [a, c]
	# centre: reserves and points
	var m := PanelContainer.new()
	m.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.LINE, 1, 8))
	m.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	m.grow_horizontal = Control.GROW_DIRECTION_BOTH
	m.position.y = 12
	add_child(m)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	m.add_child(row)
	var side := func(i: int):
		var box := HBoxContainer.new()
		box.add_theme_constant_override("separation", 8)
		var mark := _sign(Look.SIGN[g.b.names[i]], 28, Look.RED)
		var lab := Look.label("400", 28, Look.PAPER, Look.head())
		lab.custom_minimum_size.x = 52
		lab.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var bar := ProgressBar.new()
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(120 if get_viewport_rect().size.x > 1500 else 54, 8)   # room for the map on 16:9 phones
		bar.max_value = 400
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		bar.fill_mode = ProgressBar.FILL_END_TO_BEGIN if i == 0 else ProgressBar.FILL_BEGIN_TO_END
		bar.add_theme_stylebox_override("background", Look.box(Color(.13, .135, .11), Look.LINE, 0, 0))
		bar.add_theme_stylebox_override("fill", Look.box(Look.side_col(i), Look.LINE, 0, 0))
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var it := [mark, lab, bar]
		if i == 1:
			it.reverse()
		for x in it:
			box.add_child(x)
		tick_l.append(lab)
		tick_bar.append(bar)
		return box
	row.add_child(side.call(0))
	var mid := VBoxContainer.new()
	mid.add_theme_constant_override("separation", -2)
	var pr := HBoxContainer.new()
	pr.alignment = BoxContainer.ALIGNMENT_CENTER
	pr.add_theme_constant_override("separation", 8)
	for p in g.b.points:
		var c := Control.new()
		c.custom_minimum_size = Vector2(36, 36)
		c.tooltip_text = p.info.ru if Loc.ru else p.info.en
		c.draw.connect(func():
			var o := c.size / 2
			var col := Color(.55, .53, .46) if p.owner < 0 else Look.side_col(p.owner)
			c.draw_circle(o, 15, Color(col, .28))
			c.draw_arc(o, 15, 0, TAU, 30, Color(col, .7), 1.5, true)
			if absf(p.prog) > .01:
				c.draw_arc(o, 15, -PI / 2, -PI / 2 + TAU * absf(p.prog), 30, Look.side_col(0 if p.prog < 0 else 1), 3.5, true)
			var f := Look.head()
			var w := f.get_string_size(p.id, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x
			c.draw_string(f, o + Vector2(-w / 2, 7), p.id, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Look.PAPER))
		c.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: g.rig.want_at = p.pos)
		pr.add_child(c)
		pts.append(c)
	mid.add_child(pr)
	time_l = Look.label("0:00", 17, Look.DIM)
	time_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mid.add_child(time_l)
	if g.mission or g.b.goal:
		goal_l = Look.label("", 17, Look.AMBER, Look.bold())
		goal_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	row.add_child(mid)
	row.add_child(side.call(1))
	if goal_l:                              # the task of the mission right under the score
		var gp := PanelContainer.new()
		gp.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.AMBER.darkened(.45), 1, 5))
		gp.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
		gp.grow_horizontal = Control.GROW_DIRECTION_BOTH
		gp.position.y = 86
		gp.add_child(goal_l)
		add_child(gp)
	# right: what is needed all the time in one row, support in the other
	var gr := GridContainer.new()
	gr.columns = 5
	gr.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	gr.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	gr.position += Vector2(-12, 12)
	gr.add_theme_constant_override("h_separation", 6)
	gr.add_theme_constant_override("v_separation", 6)
	add_child(gr)
	var key := func(k: String) -> String: return "" if Cfg.phone else "  [%s]" % k
	if g.me >= 0:
		powers["all"] = _sq(gr, "all", Loc.t("all") + key.call("Tab"), func(): g.select_all(), 52, Loc.t("c_all"))
		powers["back"] = _sq(gr, "retreat", Loc.t("retreat") + key.call("Z") + "\n" + Loc.t("back_h"), func(): g.fall_back(), 52, Loc.t("c_back"))
		powers["order"] = _sq(gr, "quick", Loc.t("order_h") + key.call("C"), func(): g.quick_order(), 52, Loc.t("c_order"))
	else:
		powers["speed"] = _sq(gr, "run", Loc.t("c_speed"), func(): g.faster(), 52, Loc.t("c_speed"))
	powers["pause"] = _sq(gr, "pause", Loc.t("pause") + key.call("␣") + "\n" + Loc.t("freeze_h"), func(): g.freeze(), 52, Loc.t("c_pause"))
	_sq(gr, "menu", Loc.t("menu") + key.call("Esc"), func(): g.toggle_pause(), 52, Loc.t("c_menu"))
	if g.me >= 0:
		var a: String = g.b.names[g.me]
		powers["ability"] = _sq(gr, "crate" if a == "usa" else Look.SIGN[a], Loc.t("ab_" + a) + "\n" + Loc.t("ab_%s_h" % a), func(): g.use_ability(), 52, Loc.t("c_army"))
		var gen: Dictionary = g.b.sides[g.me].general
		if gen:
			powers["skill"] = _sq(gr, Look.BRANCH[gen.branch], Loc.pick(gen.skill) + key.call("U") + "\n" + Loc.pick(gen.text), func(): g.want_skill(), 52, Loc.t("c_gen"))
		powers["arty"] = _sq(gr, "arty", Loc.t("arty") + key.call("T") + "\n" + Loc.t("arty_h"), func(): g.want_arty(), 52, Loc.t("c_arty"))
		powers["screen"] = _sq(gr, "smoke", Loc.t("screen") + key.call("Y") + "\n" + Loc.t("screen_h"), func(): g.want_screen(), 52, Loc.t("c_smoke"))
		powers["recon"] = _sq(gr, "plane", Loc.t("recon") + "\n" + Loc.t("recon_h"), func(): g.want_recon(), 52, Loc.t("c_recon"))


## Square button with a drawn sign. meta "cd" 0..1 darkens it like a clock.
func _sq(to: Node, k: String, tip: String, cb: Callable, s := 54.0, cap := "") -> Button:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(maxf(s, 62.0 if cap else s), s + (16 if cap else 0))
	b.tooltip_text = tip
	b.pressed.connect(func(): Sfx.click(); cb.call())
	b.draw.connect(func():
		var o := Vector2(b.size.x / 2, (b.size.y - (16 if cap else 0)) / 2)
		var col := Look.PAPER if not b.get_meta("dim", false) else Color(.62, .61, .55)
		if b.get_meta("on", false):
			b.draw_rect(Rect2(Vector2.ZERO, b.size), Look.AMBER, false, 2.5)
			col = Look.AMBER
		Icons.draw(b, k, o, s * .50, col)
		if cap:
			var f := Look.body()
			var w := minf(b.size.x - 4, f.get_string_size(cap, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x)
			b.draw_string(f, Vector2(b.size.x / 2 - w / 2, b.size.y - 6), cap, HORIZONTAL_ALIGNMENT_LEFT, b.size.x - 4, 15, col)
		if b.get_meta("n", 0) > 0:
			b.draw_circle(Vector2(b.size.x - 11, 11), 9, Look.AMBER.darkened(.25))
			b.draw_string(Look.head(), Vector2(b.size.x - 15, 17), str(b.get_meta("n")), HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color.BLACK)
		var cd: float = b.get_meta("cd", 0.0)
		if cd > 0:
			b.draw_rect(Rect2(0, b.size.y * (1 - cd), b.size.x, b.size.y * cd), Color(0, 0, 0, .55)))
	to.add_child(b)
	return b


func _left() -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.LINE, 1, 5))
	p.position = Vector2(12, 12)
	add_child(p)
	mini = Minimap.new()
	mini.custom_minimum_size = MAP
	mini.clip_contents = true
	mini.setup(g)
	p.add_child(mini)


func _sel() -> void:
	sel_panel = PanelContainer.new()
	sel_panel.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.LINE, 1, 9))
	sel_panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	sel_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	sel_panel.position += Vector2(222, -12)
	add_child(sel_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 7)
	sel_panel.add_child(v)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 12)
	v.add_child(top)
	cards = HBoxContainer.new()
	cards.add_theme_constant_override("separation", 5)
	top.add_child(cards)
	var t := VBoxContainer.new()
	t.add_theme_constant_override("separation", -3)
	t.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	info_t = Look.label("", 23, Look.PAPER, Look.head())
	info_s = Look.label("", 18, Look.DIM)
	info_s.custom_minimum_size.x = 250
	t.add_child(info_t)
	t.add_child(info_s)
	top.add_child(t)
	cmd = HBoxContainer.new()
	cmd.add_theme_constant_override("separation", 5)
	v.add_child(cmd)
	for c in [["attack", "R", "attack"], ["run", "", "run"], ["stop", "X", "stop"], ["grenade", "G", "grenade"], ["smoke", "F", "smoke"], ["retreat", "Z", "retreat"]]:
		var k: String = c[0]
		var tip: String = Loc.t(k) + ("" if c[1] == "" or Cfg.phone else "  [%s]" % c[1])
		cmds[k] = _sq(cmd, c[2], tip, func(): g.command(k), 50, Loc.t(k))
	sel_panel.visible = false
	# group buttons, always there: fingers need them
	var gr := VBoxContainer.new()
	gr.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	gr.grow_vertical = Control.GROW_DIRECTION_BEGIN
	gr.position += Vector2(12, -12)
	add_child(gr)
	if g.me >= 0:
		var h := HBoxContainer.new()
		gr.add_child(h)
		cmds["box"] = _sq(h, "box", Loc.t("box"), func(): g.toggle_box(), 46)
		cmds["turn"] = _sq(h, "turn", Loc.t("turn"), func(): g.turn(), 46)
		cmds["cancel"] = _sq(h, "stop", Loc.t("cancel"), func(): g.set_mode(""), 46)


func _right() -> void:
	if g.me < 0:
		return
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.LINE, 1, 8))
	p.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	p.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	p.position += Vector2(-12, -12)
	add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 7)
	p.add_child(v)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 5)
	v.add_child(h)
	for k in ["call", "tanks", "build"]:
		var b := Look.button(Loc.t(k), func(): show_tab(k), 19)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(b)
		tabs.append([k, b])
	shop = GridContainer.new()
	shop.columns = 4
	shop.add_theme_constant_override("h_separation", 5)
	shop.add_theme_constant_override("v_separation", 5)
	v.add_child(shop)
	# what the pressed or pointed card does: fingers have no tooltips
	tip = Look.label("", 17, Look.DIM)
	tip.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	tip.custom_minimum_size = Vector2(4 * CARD.x + 15, 44)
	tip.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	v.add_child(tip)
	show_tab("call")


func show_tab(k: String) -> void:
	tab = k
	for t in tabs:
		t[1].add_theme_stylebox_override("normal", Look.box(Color(.30, .21, .08, .95) if t[0] == k else Look.INK2, Look.AMBER if t[0] == k else Look.LINE, 1, 6))
	for c in shop.get_children():
		c.queue_free()
	shop_items.clear()
	tip.text = Loc.t("tip_" + k)
	var side: String = g.b.names[g.me]
	var i := 0
	if k != "build":
		for d: UnitDef in g.menu_list(k):
			i += 1
			var lines := "%s  [%d]\n%s\n%s" % [d.title(), i % 10, d.hint(), _cost_txt(g.b.price(g.me, d))]
			if d.kind == "tank":
				lines += "\n%d HP  %s %d  %s %d/%d/%d" % [d.hp, Loc.t("pen"), d.pen, Loc.t("front"), d.armor.x, d.armor.y, d.armor.z]
			_item(d.id, d.title(), g.b.price(g.me, d), lines, func(): g.recruit(d))
	else:
		for kd in BUILD:
			var bd := Defs.building(side, kd)
			_item(bd.id, bd.title(), g.b.price(g.me, bd), "%s\n%s\n%s" % [bd.title(), bd.hint(), _cost_txt(g.b.price(g.me, bd))], func(): g.start_place(bd))
	if note:
		refresh()


func _cost_txt(c: Vector3i) -> String:
	var o := []
	for i in 3:
		if c[i] > 0:
			o.append("%s %d" % [Loc.t(["men", "ammo", "fuel"][i]), c[i]])
	return ", ".join(o)


func _item(id: String, title: String, cost: Vector3i, tip: String, cb: Callable) -> void:
	var b := Button.new()
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = CARD
	b.tooltip_text = tip
	var say_it := func(): self.tip.text = tip.split("\n")[0].split("  [")[0] + ". " + tip.split("\n")[1]
	b.mouse_entered.connect(say_it)
	b.pressed.connect(func(): Sfx.click(); say_it.call(); b.set_meta("push", Time.get_ticks_msec()); cb.call())
	var pic := Icons.portrait(id)
	b.draw.connect(func():
		var ok: bool = not b.get_meta("dim", false)
		var m := Color.WHITE if ok else Color(.68, .68, .66)
		if pic:
			b.draw_texture_rect(pic, Rect2(4, 3, b.size.x - 8, b.size.y - 42), false, m)
		var f := Look.bold()
		var fs := 16
		while f.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > b.size.x - 8 and fs > 11:
			fs -= 1
		b.draw_string(f, Vector2(6, b.size.y - 24), title, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Look.PAPER * m)
		var x := 6.0
		for i in 3:
			if cost[i] > 0:
				var lack: bool = g.b.sides[g.me].res[i] < cost[i]
				var col := Look.RED.lightened(.15) if lack else Look.AMBER
				Icons.draw(b, ["men", "ammo", "fuel"][i], Vector2(x + 6, b.size.y - 11), 13, col)
				var t := str(cost[i])
				b.draw_string(Look.bold(), Vector2(x + 14, b.size.y - 5), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, col)
				x += 20 + Look.bold().get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		var since: int = Time.get_ticks_msec() - b.get_meta("push", -9999)
		if since < 260:
			b.draw_rect(Rect2(Vector2.ZERO, b.size), Color(Look.AMBER, .45 * (1 - since / 260.0)))
		if b.get_meta("on", false):
			b.draw_rect(Rect2(Vector2.ZERO, b.size), Look.AMBER, false, 2.5)
		if b.get_meta("lock", false):
			Icons.draw(b, "lock", Vector2(b.size.x - 14, 14), 15, Look.AMBER)
		var n: int = b.get_meta("n", 0)
		if n > 0:
			var pr: float = b.get_meta("p", 0.0)
			b.draw_rect(Rect2(3, 3, (b.size.x - 6) * pr, 4), Look.AMBER)
			b.draw_circle(Vector2(b.size.x - 15, 17), 11, Color(.05, .05, .04, .9))
			var f2 := Look.head()
			b.draw_string(f2, Vector2(b.size.x - 15 - f2.get_string_size(str(n), HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x / 2, 23), str(n), HORIZONTAL_ALIGNMENT_LEFT, -1, 17, Look.PAPER))
	shop.add_child(b)
	shop_items[id] = b


func say(t: String, col := Look.PAPER) -> void:
	var l := Look.label(t, 20, col, Look.bold())
	l.add_theme_constant_override("outline_size", 5)
	l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .7))
	feed.add_child(l)
	while feed.get_child_count() > 6:
		feed.get_child(0).free()
	var tw := l.create_tween()
	tw.tween_interval(5.5)
	tw.tween_property(l, "modulate:a", 0.0, 1.0)
	tw.tween_callback(l.queue_free)


## Short message in the middle; a new one replaces the old one at once.
func warn(k: String) -> void:
	if _warn_t:
		_warn_t.kill()
	note.text = Loc.t(k)
	note.modulate.a = 1
	_warn_t = note.create_tween()
	_warn_t.tween_interval(2.0)
	_warn_t.tween_property(note, "modulate:a", 0.0, .6)


## A message that stays while the battle stands still.
func hold_note(on: bool) -> void:
	if _warn_t:
		_warn_t.kill()
	note.modulate.a = 1.0 if on else 0.0


func goal_text() -> String:
	var q: Dictionary = g.b.goal
	if q.is_empty():
		return ""
	var t := Loc.t("g_" + q.kind)
	var left := maxi(0, ceili(float(q.get("t", 0)) - g.b.goal_t))
	if q.kind == "point":
		for p in g.b.points:
			if p.id == q.id:
				t += " %s (%s)" % [p.id, p.info.ru if Loc.ru else p.info.en]
	if q.has("t"):
		t += "  %d:%02d" % [left / 60, left % 60]
	return t


func show_hint() -> void:
	hint = PanelContainer.new()
	hint.add_theme_stylebox_override("panel", Look.box(Look.INK, Look.AMBER.darkened(.2), 1, 14))
	hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	hint.position.y = 184
	var v := VBoxContainer.new()
	hint.add_child(v)
	var a := Look.label(Loc.t("goal") if g.mission.is_empty() else Loc.pick(g.mission.text), 23, Look.PAPER, Look.bold())
	var c := Look.label(Loc.t("help_ph" if Cfg.phone else "help_pc"), 19, Look.DIM)
	for l in [a, c]:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.custom_minimum_size.x = 700
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(l)
	add_child(hint)
	var tw := hint.create_tween()
	tw.tween_interval(14)
	tw.tween_property(hint, "modulate:a", 0.0, 1.0)
	tw.tween_callback(hint.queue_free)


func _status(u: Sim.Unit) -> String:
	if u is Sim.Squad:
		if u.panic > 0:
			return Loc.t("s_panic")
		if u.sup > 62:
			return Loc.t("s_pin")
		if u.fix:
			return Loc.t("s_fix")
		if u.def.role == "medic" and u.order == "stop":
			return Loc.t("s_heal")
		if u.led and not (u.foe and u.foe.alive):
			return Loc.t("s_" + u.order) + ", " + Loc.t("s_led")
	if u.foe and u.foe.alive:
		return Loc.t("s_fight")
	return Loc.t("s_" + u.order)


func refresh() -> void:
	var b: Battle = g.b
	var who: int = maxi(g.me, 0)
	var s := b.sides[who]
	var inc := b.income(who)
	for i in 3:
		var k: String = ["men", "ammo", "fuel"][i]
		res_l[k][0].text = str(int(s.res[i]))
		res_l[k][1].text = "+%d" % inc[i]
	var pop := b.pop(who)
	res_l["army"][0].text = str(pop)
	res_l["army"][1].text = "/ %d" % Battle.POP
	for i in 2:
		tick_l[i].text = str(ceili(b.sides[i].tickets))
		tick_bar[i].value = b.sides[i].tickets
	time_l.text = "%d:%02d" % [int(b.time) / 60, int(b.time) % 60]
	for c in pts:
		c.queue_redraw()
	hq_l.text = ""
	for i in 2:
		if b.sides[i].hq_t >= 0:
			hq_l.text = "%s: %s %d" % [Loc.t(b.names[i]), Loc.t("why_hq"), ceili(b.sides[i].hq_t)]
	# shop
	for id in shop_items:
		var it: Button = shop_items[id]
		var n := 0
		var p := 0.0
		if Defs.units.has(id):
			var d: UnitDef = Defs.units[id]
			for u in b.units:
				if u is Sim.Building and u.alive and u.side == g.me and u.ready:
					for x in u.queue:
						if x == d:
							n += 1
					if not u.queue.is_empty() and u.queue[0] == d:
						p = u.train_t / d.train_time
			var no := b.can_train(g.me, d)
			it.set_meta("lock", no.begins_with("need"))
			it.set_meta("dim", no != "")
		else:
			var bd: BuildingDef = Defs.buildings[id]
			it.set_meta("dim", not b.afford(g.me, b.price(g.me, bd)))
			it.set_meta("on", g.mode == "place" and g.place_def == bd)
		it.set_meta("n", n)
		it.set_meta("p", p)
		it.queue_redraw()
	if goal_l:
		goal_l.text = goal_text()
	powers.pause.set_meta("on", not g.running)
	if powers.has("speed"):
		powers.speed.set_meta("on", g.speed > 1.5)
	for k in powers:
		powers[k].queue_redraw()
	if g.me >= 0:
		powers.ability.set_meta("cd", s.ability_cd / 110.0)
		powers.ability.set_meta("on", s.ability_t > 0)
		powers.ability.set_meta("dim", s.ability_cd > 0)
		powers.arty.set_meta("cd", minf(1, s.arty_cd / 75.0))
		powers.arty.set_meta("on", g.mode == "arty")
		powers.arty.set_meta("dim", b.can_arty(g.me) != "")
		powers.arty.set_meta("n", s.free_arty)
		powers.recon.set_meta("cd", minf(1, s.recon_cd / 90.0))
		powers.recon.set_meta("on", s.recon_t > 0)
		powers.recon.set_meta("dim", b.can_recon(g.me) != "")
		powers.screen.set_meta("cd", minf(1, s.screen_cd / 50.0))
		powers.screen.set_meta("on", g.mode == "screen")
		powers.screen.set_meta("dim", b.can_screen(g.me) != "")
		if powers.has("skill"):
			powers.skill.set_meta("cd", minf(1, s.skill_cd / float(s.general.cd)))
			powers.skill.set_meta("on", g.mode == "skill" or s.skill_t > 0)
			powers.skill.set_meta("dim", s.skill_cd > 0)
		cmds.box.set_meta("on", g.box_mode)
		cmds.box.queue_redraw()
		cmds.turn.visible = g.mode == "place"
		cmds.cancel.visible = g.mode != ""
	_selection()


func _selection() -> void:
	var sel: Array = g.sel
	sel_panel.visible = not sel.is_empty()
	if sel.is_empty():
		_sig = ""
		return
	var sig := ""
	for u in sel:
		sig += str(u.uid) + ","
	if sig != _sig:
		_sig = sig
		for c in cards.get_children():
			c.free()
		# as many cards as fit between the group buttons and the shop
		info_s.custom_minimum_size.x = 250 if sel.size() == 1 else 130
		for u in sel.slice(0, clampi(int((size.x - 862) / 71), 3, 9)):
			var c := Control.new()
			c.custom_minimum_size = Vector2(66, 66) if sel.size() > 1 else Vector2(96, 78)
			var pic := Icons.portrait(u.def.id if u.def else u.bdef.id)
			c.set_meta("u", u)
			c.draw.connect(func():
				c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(.12, .125, .10))
				if pic:
					var a := pic.get_size()
					var k := minf(c.size.x / a.x, (c.size.y - 6) / a.y)
					c.draw_texture_rect(pic, Rect2((c.size.x - a.x * k) / 2, 0, a.x * k, a.y * k), false)
				var f: float = u.hp / u.max_hp
				c.draw_rect(Rect2(0, c.size.y - 5, c.size.x, 5), Color(.05, .05, .04))
				c.draw_rect(Rect2(0, c.size.y - 5, c.size.x * f, 5), Look.GOOD if f > .35 else Look.AMBER)
				c.draw_rect(Rect2(Vector2.ZERO, c.size), Look.LINE, false, 1))
			c.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed: g.pick([u]))
			cards.add_child(c)
	for c in cards.get_children():
		c.queue_redraw()
	var u: Sim.Unit = sel[0]
	var squad := false
	var gren := false
	var smoke := false
	var mob := false
	var gcd := 1.0
	var scd := 1.0
	for x in sel:
		if not x is Sim.Building:
			mob = true
		if x is Sim.Squad:
			squad = true
			if x.def.grenade > 0:
				gren = true
				gcd = minf(gcd, x.gren_cd / 14.0)
			if x.def.smoke:
				smoke = true
				scd = minf(scd, x.smoke_cd / 35.0)
	if sel.size() == 1:
		info_t.text = u.def.title() if u.def else u.bdef.title()
		if u is Sim.Tank:
			var a: Vector3 = u.def.armor
			info_s.text = "%s\n%d / %d HP   %s %d   %s: %d\n%s %d  %s %d  %s %d" % [_status(u), u.hp, u.max_hp, Loc.t("pen"), u.def.pen, Loc.t("kills"), u.kills, Loc.t("front"), a.x, Loc.t("sides"), a.y, Loc.t("rear"), a.z]
		elif u is Sim.Squad:
			var cov := 0
			for m in u.men:
				if g.b.map.cover[g.b.map.idx(m.pos.x, m.pos.y)]:
					cov += 1
			info_s.text = "%s%s\n%d / %d   %s: %d" % [_status(u), ", " + Loc.t("s_cover") if cov * 2 >= u.men.size() and not u.men.is_empty() else "", u.men.size(), u.def.men, Loc.t("kills"), u.kills]
		else:
			info_s.text = "%d / %d HP\n%s" % [u.hp, u.max_hp, u.bdef.hint()]
			if not u.ready:
				info_s.text = "%s %d%%" % [Loc.t("s_build"), u.progress * 100]
	else:
		info_t.text = "%s: %d" % [Loc.t("army"), sel.size()]
		info_s.text = _status(u)
	cmd.visible = mob and g.me >= 0
	cmds.grenade.visible = gren
	cmds.smoke.visible = smoke
	cmds.grenade.set_meta("cd", gcd if gren else 0.0)
	cmds.smoke.set_meta("cd", scd if smoke else 0.0)
	cmds.run.set_meta("on", g._run)
	cmds.run.queue_redraw()
	for k in ["grenade", "smoke", "attack"]:
		cmds[k].set_meta("on", g.mode == k)
		cmds[k].queue_redraw()
