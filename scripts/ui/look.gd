class_name Look
extends RefCounted
## One look for the whole interface: dark field-telephone green, worn paper text, amber accent.

const INK := Color(.058, .062, .052, .90)
const INK2 := Color(.10, .106, .088, .94)
const LINE := Color(.36, .35, .27, .75)
const PAPER := Color(.90, .87, .77)
const DIM := Color(.64, .62, .54)
const AMBER := Color(.93, .62, .19)
const RED := Color(.84, .25, .17)
const BLUE := Color(.52, .62, .70)
const GOOD := Color(.56, .72, .32)
static var _head: FontVariation
static var _body: FontVariation
static var _bold: FontVariation


static func _font(a: String, w: int) -> FontVariation:
	var f := FontVariation.new()
	f.base_font = load("res://assets/fonts/%s-cyrillic-%d-normal.woff2" % [a, w])
	f.fallbacks = [load("res://assets/fonts/%s-latin-%d-normal.woff2" % [a, w])]
	return f


static func head() -> Font:
	if _head == null:
		_head = _font("oswald", 600)
		_head.spacing_glyph = 1
	return _head


static func body() -> Font:
	if _body == null:
		_body = _font("pt-sans-narrow", 400)
	return _body


static func bold() -> Font:
	if _bold == null:
		_bold = _font("pt-sans-narrow", 700)
	return _bold


## Colours of the two armies in the current battle.
static var _cols := [RED, BLUE]
const ARMY := {"ussr": RED, "usa": Color(.36, .68, .62), "germany": BLUE}
const SIGN := {"ussr": "star", "usa": "wstar", "germany": "cross"}


static func armies(names: Array) -> void:
	_cols = [ARMY[names[0]], ARMY[names[1]]]


static func side_col(s: int) -> Color:
	return _cols[clampi(s, 0, 1)]


static func box(bg := INK, border := LINE, bw := 1, pad := 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(bw)
	s.set_corner_radius_all(3)
	s.set_content_margin_all(pad)
	return s


static func theme() -> Theme:
	var t := Theme.new()
	t.default_font = body()
	t.default_font_size = 20
	t.set_color("font_color", "Label", PAPER)
	t.set_stylebox("panel", "PanelContainer", box())
	t.set_font("font", "Button", bold())
	t.set_font_size("font_size", "Button", 20)
	t.set_stylebox("normal", "Button", box(INK2, LINE, 1, 9))
	t.set_stylebox("hover", "Button", box(Color(.17, .175, .14, .96), AMBER, 1, 9))
	t.set_stylebox("pressed", "Button", box(Color(.36, .24, .08, .97), AMBER, 1, 9))
	t.set_stylebox("disabled", "Button", box(Color(.07, .072, .06, .8), Color(.2, .2, .17, .6), 1, 9))
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_color("font_color", "Button", PAPER)
	t.set_color("font_hover_color", "Button", Color(1, .97, .88))
	t.set_color("font_pressed_color", "Button", Color(1, .9, .7))
	t.set_color("font_disabled_color", "Button", Color(.45, .44, .38))
	t.set_stylebox("slider", "HSlider", box(Color(.16, .165, .135), LINE, 1, 3))
	t.set_stylebox("grabber_area", "HSlider", box(AMBER.darkened(.3), AMBER.darkened(.3), 0, 3))
	t.set_stylebox("grabber_area_highlight", "HSlider", box(AMBER, AMBER, 0, 3))
	t.set_stylebox("panel", "TooltipPanel", box(Color(.05, .053, .044, .97), AMBER.darkened(.3), 1, 9))
	t.set_font("font", "TooltipLabel", body())
	t.set_font_size("font_size", "TooltipLabel", 18)
	t.set_color("font_color", "TooltipLabel", PAPER)
	return t


static func label(txt: String, size := 20, col := PAPER, font: Font = null) -> Label:
	var l := Label.new()
	l.text = txt
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", col)
	if font:
		l.add_theme_font_override("font", font)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func button(txt: String, cb: Callable, size := 22, w := 0) -> Button:
	var b := Button.new()
	b.text = txt
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", size)
	b.custom_minimum_size.x = w
	b.pressed.connect(func(): Sfx.click(); cb.call())
	return b
