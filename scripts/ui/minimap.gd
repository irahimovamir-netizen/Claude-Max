class_name Minimap
extends Control
## Painted once from the map data, units on top. Click or drag moves the camera, right click orders.

var g: Node
var back: ImageTexture
var _down := false


func setup(game: Node) -> void:
	g = game
	var m: MapData = g.b.map
	var s1: Image = load("res://data/maps/%s_s1.png" % m.info.id).get_image()
	var th: Dictionary = m.info.get("theme", {})
	var pal := [Color(.27, .235, .185), Color(.40, .39, .37), Color(.36, .27, .22), Color(.24, .245, .15), Color(.14, .19, .22)]
	if th.has("mini"):
		pal[0] = TerrainView.v3(th.mini[0])
		pal[4] = TerrainView.v3(th.mini[1])
		pal[1] = pal[0].lerp(Color(.5, .49, .47), .45)
		pal[2] = pal[0].lerp(Color(.42, .33, .27), .5)
		pal[3] = pal[0].lerp(Color(.24, .27, .13) if not th.has("snow") else Color(.42, .47, .46), .55)
	var lv: float = m.info.get("water", -6.0)
	var im := Image.create(m.w, m.d, false, Image.FORMAT_RGB8)
	for z in m.d:
		for x in m.w:
			var c := s1.get_pixel(int((x + .5) / m.w * s1.get_width()), int((z + .5) / m.d * s1.get_height()))
			var col: Color = pal[0].lerp(pal[1], c.r).lerp(pal[2], c.g).lerp(pal[3], c.b)
			var wx := x + m.x0
			var wz := z + m.z0
			var hh := m.height(wx, wz)
			if hh < lv:
				col = pal[4]
			var sl := m.height(wx - 1, wz) - hh
			col = col.lightened(clampf(sl * .5, 0, .2)).darkened(clampf(-sl * .5, 0, .2))
			if m.solid[z * m.w + x] == 2:
				col = Color(.115, .10, .085)
			elif m.solid[z * m.w + x] == 1:
				col = col.darkened(.35)
			im.set_pixel(x, z, col)
	back = ImageTexture.create_from_image(im)


func _r() -> Rect2:
	var m: MapData = g.b.map
	return Rect2(m.play.position - Vector2(3, 3), m.play.size + Vector2(6, 6))


func _to(p: Vector2) -> Vector2:
	var r := _r()
	return (p - r.position) / r.size * size


func _from(p: Vector2) -> Vector2:
	var r := _r()
	return r.position + p / size * r.size


func _process(_d: float) -> void:
	if visible and Engine.get_process_frames() % 3 == 0:
		queue_redraw()


func _draw() -> void:
	if g == null or g.b == null:
		return
	var m: MapData = g.b.map
	var r := _r()
	draw_texture_rect_region(back, Rect2(Vector2.ZERO, size), Rect2(r.position - Vector2(m.x0, m.z0), r.size))
	for p in g.b.points:
		var c := Color(.9, .87, .77) if p.owner < 0 else Look.side_col(p.owner)
		draw_circle(_to(p.pos), size.x * .055, Color(c, .30))
		draw_arc(_to(p.pos), size.x * .055, 0, TAU, 20, c, 1.5, true)
		var f := Look.head()
		var w := f.get_string_size(p.id, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
		draw_string(f, _to(p.pos) + Vector2(-w / 2, 5), p.id, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(1, .98, .9))
	for u in g.b.units:
		if not u.alive or not g.view.shown(u):
			continue
		var c := Look.GOOD if u.side == g.me else (Look.side_col(u.side) if g.me < 0 else Color(.95, .30, .20))
		var q := _to(u.pos)
		if u is Sim.Building:
			draw_rect(Rect2(q - Vector2(3, 3), Vector2(6, 6)), c if u.ready else Color(c, .5))
			if u.bdef.kind == "hq":
				draw_rect(Rect2(q - Vector2(4.5, 4.5), Vector2(9, 9)), c, false, 1.5)
		elif u is Sim.Tank:
			draw_colored_polygon(PackedVector2Array([q + Battle.fwd(u.yaw) * 5.5, q + Battle.fwd(u.yaw + 2.4) * 4.5, q + Battle.fwd(u.yaw - 2.4) * 4.5]), c)
		else:
			draw_circle(q, 2.7, Color(0, 0, 0, .6))
			draw_circle(q, 2.0, c)
		if g.sel.has(u):
			draw_arc(q, 5.5, 0, TAU, 14, Color(1, 1, .9), 1.2, true)
	# what the camera looks at
	var pts := PackedVector2Array()
	var vs := g.get_viewport().get_visible_rect().size as Vector2
	for c in [Vector2(0, vs.y * .12), Vector2(vs.x, vs.y * .12), vs, Vector2(0, vs.y)]:
		var q: Vector2 = g.rig.ground(c)
		if q == Vector2.INF:
			return
		pts.append(_to(q).clamp(Vector2.ZERO, size))
	pts.append(pts[0])
	draw_polyline(pts, Color(1, .96, .8, .8), 1.3, true)


func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT:
			_down = e.pressed
			if _down:
				g.rig.want_at = _from(e.position)
			accept_event()
		elif e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
			g.order_ground(_from(e.position), false)
			accept_event()
	elif e is InputEventMouseMotion and _down:
		g.rig.want_at = _from(e.position.clamp(Vector2.ZERO, size))
		accept_event()
