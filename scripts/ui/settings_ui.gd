class_name SettingsUi
extends RefCounted


static func sliders(v: Container) -> void:
	var g := GridContainer.new()
	g.columns = 2
	g.add_theme_constant_override("h_separation", 18)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	for k in ["battle", "voices", "music", "ambience"]:
		g.add_child(Look.label(Loc.t(k), 21, Look.DIM))
		var s := HSlider.new()
		s.custom_minimum_size = Vector2(230, 30)
		s.max_value = 1
		s.step = .02
		s.value = Cfg.v[k]
		s.focus_mode = Control.FOCUS_NONE
		s.value_changed.connect(func(x): Cfg.put(k, x); Sfx.apply())
		g.add_child(s)


## Row of buttons with one chosen. cb(index)
static func choice(names: Array, now: int, cb: Callable, size := 21) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 5)
	var all := []
	for i in names.size():
		var b := Look.button(names[i], func():
			cb.call(i)
			for j in all.size():
				_mark(all[j], j == i), size)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(b)
		all.append(b)
		_mark(b, i == now)
	return h


static func _mark(b: Button, on: bool) -> void:
	b.add_theme_stylebox_override("normal", Look.box(Color(.30, .21, .08, .95) if on else Look.INK2, Look.AMBER if on else Look.LINE, 1, 9))
