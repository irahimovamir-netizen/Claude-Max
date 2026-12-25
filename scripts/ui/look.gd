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
const SILVER := Color(.80, .83, .86)
const GOLD := Color(.96, .77, .30)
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
const BRANCH := {"infantry": "men", "artillery": "arty", "tanks": "army", "air": "plane", "engineer": "build", "supply": "crate", "recon": "scope", "defence": "shield"}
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


## Shoulder board of a rank: bars, then one, two or three stripes with stars. Invented, the same for all armies.
static func badge(c: CanvasItem, r: Rect2, rank: int) -> void:
	c.draw_colored_polygon(PackedVector2Array([r.position + Vector2(0, r.size.y * .16), r.position + Vector2(r.size.x / 2, 0), r.position + Vector2(r.size.x, r.size.y * .16), r.end, r.position + Vector2(0, r.size.y)]), Color(.23, .25, .16))
	var m := r.get_center()
	var w := r.size.x
	if rank == 0:
		return
	if rank <= 5:
		for i in mini(rank, 3):
			c.draw_rect(Rect2(r.position.x, r.end.y - w * (.32 + i * .24), w, w * .13), AMBER)
		if rank > 3:
			c.draw_rect(Rect2(m.x - w * .07, r.position.y + w * .14, w * .14, r.size.y - w * .14), AMBER)
			if rank == 5:
				Icons.draw(c, "star", Vector2(m.x, r.position.y + w * .36), w * .42, PAPER)
		return
	var stripes := 1 if rank < 10 else 2 if rank < 13 else 0
	for i in stripes:
		var x := m.x + (0.0 if stripes == 1 else (i - .5) * w * .5)
		c.draw_rect(Rect2(x - w * .035, r.position.y + w * .12, w * .07, r.size.y - w * .12), RED)
	if rank == 17:
		Icons.draw(c, "star", m + Vector2(0, w * .04), w * .98, GOLD)
		return
	var n := rank - 5 if rank < 10 else rank - 9 if rank < 13 else rank - 12
	var s := w * (.34 if rank < 13 else .42)
	for i in n:
		var y := r.end.y - w * .24 - (i / 2 if n > 2 and rank < 13 else i) * s * .85
		var x := m.x + ((i % 2) - .5) * w * .46 if n > 2 and rank < 13 else m.x
		Icons.draw(c, "star", Vector2(x, y), s, GOLD)
