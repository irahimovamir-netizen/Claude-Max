class_name Overlay
extends Control
## Everything drawn over the 3D picture: unit plates, selection rings, order marks, frame, building ghost.

var g: Node                     # Game
const ROLE := {"rifle": "men", "assault": "grenade", "mg": "ammo", "sniper": "scope", "sapper": "build", "mortar": "mortar", "at": "at", "medic": "medic", "officer": "officer", "crew": "crew"}


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(_d: float) -> void:
	queue_redraw()


func _sp(p: Vector3) -> Vector2:
	return g.rig.unproject_position(p)


func _vis(p: Vector3) -> bool:
	return not g.rig.is_position_behind(p)


func _ring(p: Vector2, r: float, col: Color, w := 1.6, n := 22) -> void:
	var pts := PackedVector2Array()
	for i in n + 1:
		var q: Vector2 = p + Vector2.from_angle(i * TAU / n) * r
		var v := Vector3(q.x, g.b.map.height(q.x, q.y) + .08, q.y)
		if not _vis(v):
			return
		pts.append(_sp(v))
	draw_polyline(pts, col, w, true)


func _draw() -> void:
	if g == null or g.b == null or not g.hud_on:
		return
	var b: Battle = g.b
	var s: float = g.ui_scale
	# points
	for p in b.points:
		var c := Color(.9, .87, .77, .8) if p.owner < 0 else Color(Look.side_col(p.owner), .85)
		_ring(p.pos, p.r, Color(c, .30), 1.5, 48)
		var v: Vector3 = g.view.gpos(p.pos, 9.5)
		if _vis(v):
			var q := _sp(v)
			draw_circle(q, 17 * s, Color(.05, .055, .045, .8))
			draw_arc(q, 17 * s, 0, TAU, 32, Color(c, .5), 1.5 * s, true)
			if absf(p.prog) > .01:
				draw_arc(q, 17 * s, -PI / 2, -PI / 2 + TAU * absf(p.prog), 32, Look.side_col(0 if p.prog < 0 else 1), 3.5 * s, true)
			_text(p.id, q + Vector2(0, 8 * s), int(22 * s), c, Look.head())
	# rings and orders
	for u in g.sel:
		var col := Color(Look.GOOD, .9)
		if u is Sim.Squad:
			for m in u.men:
				var n: UnitView.Soldier = g.view.men.get(m)
				if n:
					_ring(Vector2(n.position.x, n.position.z), .48, col, 1.4, 12)
		elif u is Sim.Building:
			_ring(u.pos, u.radius() + 1.2, col, 1.8, 40)
			var a: Vector3 = g.view.gpos(u.pos, .4)
			var z: Vector3 = g.view.gpos(u.rally, .2)
			if u.ready and u.bdef.kind in ["hq", "shop", "barracks"] and _vis(a) and _vis(z):
				draw_dashed_line(_sp(a), _sp(z), Color(Look.GOOD, .5), 1.5, 8)
				draw_circle(_sp(z), 4 * s, Look.GOOD)
		else:
			_ring(u.pos, 3.3, col, 1.8)
			if u.def.arc > 0:
				for sg in [-1.0, 1.0]:
					var e: Vector2 = u.pos + Battle.fwd(u.yaw + sg * deg_to_rad(u.def.arc)) * 26
					var c0: Vector3 = g.view.gpos(u.pos, .3)
					var c1: Vector3 = g.view.gpos(e, .3)
					if _vis(c0) and _vis(c1):
						draw_dashed_line(_sp(c0), _sp(c1), Color(Look.PAPER, .3), 1.2, 9)
		if not u is Sim.Building and u.order != "stop" and u.pos.distance_to(u.goal) > 3:
			var a: Vector3 = g.view.gpos(u.pos, .3)
			var to: Vector2 = u.target.pos if u.target else u.goal
			var z: Vector3 = g.view.gpos(to, .2)
			var oc := Color(Look.RED, .8) if u.target else Color(Look.GOOD, .55)
			if _vis(a) and _vis(z):
				draw_dashed_line(_sp(a), _sp(z), oc, 1.3, 9)
			_ring(to, .7, oc, 1.6, 14)
	for m in g.pings:
		var k: float = m[2]
		_ring(m[0], .5 + (1 - k) * 2.6, Color(m[1], k), 3.4 * s, 24)
		_ring(m[0], .45, Color(m[1], minf(1, k * 1.5)), 2.6 * s, 14)
	# plates
	for u in b.units:
		if not u.alive or not g.view.shown(u):
			continue
		_plate(u, s)
	_mode(s)
	if g.box_on:
		var r := Rect2(g.box_a, g.box_b - g.box_a).abs()
		draw_rect(r, Color(Look.GOOD, .10))
		draw_rect(r, Color(Look.GOOD, .9), false, 1.4)


func _text(t: String, at: Vector2, size: int, col: Color, f: Font) -> void:
	var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
	draw_string(f, at - Vector2(w * .5, 0), t, HORIZONTAL_ALIGNMENT_LEFT, -1, size, col)


func _plate(u: Sim.Unit, s: float) -> void:
	var p: Vector3
	var picked: bool = g.sel.has(u)
	if u is Sim.Tank:
		var v: UnitView.TankV = g.view.tanks.get(u.uid)
		if v == null:
			return
		p = v.position + Vector3(0, 3.5, 0)
	elif u is Sim.Squad:
		p = g.view.gpos(u.prev.lerp(u.pos, g.view.alpha), 2.5)
	else:
		if not u.bdef.armed() and u.ready and u.hp >= u.max_hp and not picked and g.hover != u:
			return
		p = g.view.gpos(u.pos, 5.2)
	if not _vis(p):
		return
	var d: float = g.rig.global_position.distance_to(p)
	var q := _sp(p)
	if not Rect2(-60, -60, size.x + 120, size.y + 120).has_point(q):
		return
	var k := s * clampf(48.0 / d, .62, 1.15)
	var mine: bool = u.side == g.me or g.me < 0 and u.side == 0
	var col := Look.GOOD if u.side == g.me else (Look.side_col(u.side) if g.me < 0 else Look.RED)
	var w := (44.0 if not u is Sim.Building else 62.0) * k
	var h := 4.5 * k
	var f := u.hp / u.max_hp
	draw_rect(Rect2(q.x - w / 2 - 1.5, q.y - 1.5, w + 3, h + 3), Color(.03, .035, .03, .78))
	draw_rect(Rect2(q.x - w / 2, q.y, w * f, h), col if f > .35 else Look.AMBER)
	if u is Sim.Squad:
		for i in range(1, u.def.men):
			var x: float = q.x - w / 2 + w * i / u.def.men
			draw_line(Vector2(x, q.y), Vector2(x, q.y + h), Color(.03, .035, .03, .9), 1)
		if u.sup > 25:
			draw_rect(Rect2(q.x - w / 2, q.y + h + 2, w * u.sup / 100, 2 * k), Color(1, .86, .35, .95))
	elif u is Sim.Building and not u.ready:
		draw_rect(Rect2(q.x - w / 2, q.y + h + 3, w, 3 * k), Color(.03, .035, .03, .7))
		draw_rect(Rect2(q.x - w / 2, q.y + h + 3, w * u.progress, 3 * k), Look.AMBER)
	elif u is Sim.Tank and mine and picked:
		draw_rect(Rect2(q.x - w / 2, q.y + h + 2, w * (1 - u.gun_cd / (u.def.reload * 1.08)), 2 * k), Color(.95, .9, .75, .9))
	# role sign
	if not u is Sim.Building:
		var o := q - Vector2(0, 13 * k)
		draw_circle(o, 10 * k, Color(.05, .055, .045, .82))
		draw_arc(o, 10 * k, 0, TAU, 24, Color(col, 1.0 if picked else .6), (2.2 if picked else 1.2) * k, true)
		var sign := "army"
		if u is Sim.Squad:
			sign = ROLE.get(u.def.role, "men")
			if u.panic > 0:
				sign = "retreat"
		Icons.draw(self, sign, o, 11 * k, Look.PAPER)


func _mode(s: float) -> void:
	if g.mode == "":
		return
	var c: Vector2 = g.cursor
	if c == Vector2.INF:
		return
	match g.mode:
		"grenade", "smoke":
			_ring(c, 4.2 if g.mode == "grenade" else 6.0, Color(Look.AMBER, .9), 2)
			for u in g.sel:
				if u is Sim.Squad and (u.def.grenade > 0 if g.mode == "grenade" else u.def.smoke):
					_ring(u.pos, 26.0 if g.mode == "grenade" else 32.0, Color(Look.PAPER, .35), 1.3, 48)
		"arty":
			_ring(c, 11, Color(Look.RED, .95), 2.2, 40)
			_ring(c, 5, Color(Look.RED, .5), 1.4)
		"attack":
			_ring(c, 1.2, Color(Look.RED, .95), 2)
		"place":
			var bd: BuildingDef = g.place_def
			var ok: bool = g.b.can_place(g.me, bd, c, g.place_yaw) and g.b.afford(g.me, bd.cost)
			var col := Color(Look.GOOD if ok else Look.RED, .95)
			var pts := PackedVector2Array()
			var cs := cos(g.place_yaw)
			var sn := sin(g.place_yaw)
			for v in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1)]:
				var l: Vector2 = v * bd.half
				var w: Vector3 = g.view.gpos(c + Vector2(l.x * cs + l.y * sn, -l.x * sn + l.y * cs), .15)
				if not _vis(w):
					return
				pts.append(_sp(w))
			draw_colored_polygon(pts.slice(0, 4), Color(col, .22))
			draw_polyline(pts, col, 2.2, true)
			var f: Vector2 = Battle.fwd(g.place_yaw)
			var a: Vector3 = g.view.gpos(c + f * bd.half.y, .15)
			var z: Vector3 = g.view.gpos(c + f * (bd.half.y + 3), .15)
			if _vis(a) and _vis(z):
				draw_line(_sp(a), _sp(z), col, 3, true)
				_ring(c + f * (bd.half.y + 3), .4, col, 2, 10)
			if bd.kind == "hospital":
				_ring(c, 25, Color(col, .5), 1.4, 48)
			elif bd.kind == "aa":
				_ring(c, bd.gun_range, Color(col, .5), 1.4, 64)
			elif bd.armed():
				for sg in [-1.05, 1.05]:
					var e: Vector3 = g.view.gpos(c + f.rotated(sg) * 30, .3)
					if _vis(e):
						draw_dashed_line(_sp(a), _sp(e), Color(col, .5), 1.3, 9)
