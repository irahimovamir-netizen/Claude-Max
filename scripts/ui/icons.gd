class_name Icons
extends RefCounted
## Small drawn symbols, so the interface needs no picture files.


static func draw(c: CanvasItem, k: String, p: Vector2, s: float, col: Color) -> void:
	var u := s / 20.0
	var P := func(a: Array) -> PackedVector2Array:
		var o := PackedVector2Array()
		for i in range(0, a.size(), 2):
			o.append(p + Vector2(a[i], a[i + 1]) * u)
		return o
	match k:
		"men":
			c.draw_circle(p + Vector2(0, -5) * u, 3.4 * u, col)
			c.draw_colored_polygon(P.call([-6, 8, -5, 1, -2, -1, 2, -1, 5, 1, 6, 8]), col)
			c.draw_colored_polygon(P.call([-5, -5.6, -3.6, -9, 3.6, -9, 5, -5.6]), col)
		"ammo":
			for x in [-5.0, 0.0, 5.0]:
				c.draw_colored_polygon(P.call([x - 1.8, 8, x - 1.8, -3, x, -9, x + 1.8, -3, x + 1.8, 8]), col)
		"fuel":
			c.draw_colored_polygon(P.call([-6, 8, -6, -6, -3, -9, 6, -9, 6, 8]), col)
			c.draw_line(p + Vector2(-3, -4) * u, p + Vector2(3, 5) * u, Color(0, 0, 0, .55), 1.6 * u)
			c.draw_line(p + Vector2(3, -4) * u, p + Vector2(-3, 5) * u, Color(0, 0, 0, .55), 1.6 * u)
		"army":
			c.draw_colored_polygon(P.call([-9, 5, -8, 0, 8, 0, 9, 5, 6, 8, -6, 8]), col)
			c.draw_colored_polygon(P.call([-4, 0, -3, -5, 3, -5, 4, 0]), col)
			c.draw_line(p + Vector2(2, -3) * u, p + Vector2(10, -4) * u, col, 1.8 * u)
		"star":
			var o := PackedVector2Array()
			for i in 10:
				o.append(p + Vector2.from_angle(-PI / 2 + i * PI / 5) * (9.0 if i % 2 == 0 else 3.7) * u)
			c.draw_colored_polygon(o, col)
		"wstar":
			c.draw_arc(p, 9.2 * u, 0, TAU, 32, Color(.93, .93, .90), 1.6 * u, true)
			var o := PackedVector2Array()
			for i in 10:
				o.append(p + Vector2.from_angle(-PI / 2 + i * PI / 5) * (7.4 if i % 2 == 0 else 2.9) * u)
			c.draw_colored_polygon(o, Color(.93, .93, .90))
		"scope":
			c.draw_arc(p, 7.5 * u, 0, TAU, 28, col, 1.6 * u, true)
			c.draw_line(p + Vector2(-9, 0) * u, p + Vector2(9, 0) * u, col, 1.3 * u)
			c.draw_line(p + Vector2(0, -9) * u, p + Vector2(0, 9) * u, col, 1.3 * u)
		"mortar":
			c.draw_line(p + Vector2(-2, 7) * u, p + Vector2(5, -8) * u, col, 4.2 * u)
			c.draw_line(p + Vector2(3, -3) * u, p + Vector2(8, 8) * u, col, 1.8 * u)
			c.draw_line(p + Vector2(-8, 8) * u, p + Vector2(3, 8) * u, col, 2.4 * u)
		"at":
			c.draw_line(p + Vector2(-9, 5) * u, p + Vector2(5, -3) * u, col, 3.4 * u)
			c.draw_colored_polygon(P.call([4, -7, 10, -6, 7, 1]), col)
		"medic":
			for a in [Vector2(8, 2.8), Vector2(2.8, 8)]:
				c.draw_rect(Rect2(p - a * u, a * 2 * u), Color(.86, .16, .12) if col.v > .6 else col)
		"officer":
			for y in [-4.0, 2.0, 8.0]:
				c.draw_polyline(P.call([-7, y, 0, y - 5, 7, y]), col, 2.2 * u, true)
		"crew":
			c.draw_circle(p + Vector2(0, -1) * u, 7 * u, col)
			c.draw_rect(Rect2(p + Vector2(-8, 1) * u, Vector2(16, 7) * u), Color(.05, .055, .045))
			c.draw_circle(p + Vector2(0, 2) * u, 4 * u, col)
		"plane":
			c.draw_colored_polygon(P.call([-1.6, -9, 1.6, -9, 2, 8, -2, 8]), col)
			c.draw_colored_polygon(P.call([-10, -1, 0, -5, 10, -1, 10, 2, 0, 0, -10, 2]), col)
			c.draw_colored_polygon(P.call([-4, 6, 4, 6, 4, 8.4, -4, 8.4]), col)
		"crate":
			c.draw_rect(Rect2(p + Vector2(-7, -5) * u, Vector2(14, 12) * u), col, false, 2 * u)
			c.draw_line(p + Vector2(-7, -5) * u, p + Vector2(7, 7) * u, col, 1.8 * u)
			c.draw_line(p + Vector2(0, -10) * u, p + Vector2(0, -5) * u, col, 1.8 * u)
		"cross":
			for a in [Vector2(9, 3), Vector2(3, 9)]:
				c.draw_rect(Rect2(p - a * u, a * 2 * u), Color(.93, .93, .90))
			for a in [Vector2(8, 1.7), Vector2(1.7, 8)]:
				c.draw_rect(Rect2(p - a * u, a * 2 * u), Color(.06, .06, .06))
		"stop":
			c.draw_rect(Rect2(p - Vector2(6, 6) * u, Vector2(12, 12) * u), col)
		"run":
			for x in [-5.0, 1.0]:
				c.draw_polyline(P.call([x - 1, -7, x + 5, 0, x - 1, 7]), col, 2.6 * u, true)
		"attack":
			c.draw_arc(p, 6 * u, 0, TAU, 28, col, 1.8 * u, true)
			for a in 4:
				var v := Vector2.from_angle(a * PI / 2)
				c.draw_line(p + v * 3 * u, p + v * 10 * u, col, 1.8 * u)
		"grenade":
			c.draw_line(p + Vector2(-7, 8) * u, p + Vector2(2, -1) * u, col, 2.6 * u)
			c.draw_line(p + Vector2(1, 0) * u, p + Vector2(6, -6) * u, col, 7 * u)
		"smoke":
			for q in [Vector3(-4, 3, 4.6), Vector3(3, 3.4, 4.8), Vector3(0, -2.5, 5.4), Vector3(5, -2, 3.4)]:
				c.draw_circle(p + Vector2(q.x, q.y) * u, q.z * u, col)
		"retreat":
			c.draw_polyline(P.call([7, 7, 7, -2, -5, -2]), col, 2.6 * u, true)
			c.draw_colored_polygon(P.call([-9, -2, -3, -7, -3, 3]), col)
		"build":
			c.draw_line(p + Vector2(-6, 8) * u, p + Vector2(3, -3) * u, col, 2.8 * u)
			c.draw_colored_polygon(P.call([-3, -6, 2, -9, 8, -3, 5, 2]), col)
		"arty":
			c.draw_arc(p + Vector2(0, 3) * u, 5 * u, 0, TAU, 24, col, 1.6 * u, true)
			c.draw_line(p + Vector2(0, -9) * u, p + Vector2(0, 2) * u, col, 2.4 * u)
			c.draw_colored_polygon(P.call([-3.4, -1, 3.4, -1, 0, 4.5]), col)
		"all":
			for x in [-5.0, 5.0]:
				for y in [-5.0, 5.0]:
					c.draw_circle(p + Vector2(x, y) * u, 2.6 * u, col)
		"box":
			for i in 4:
				var v := [Vector2(-7, -7), Vector2(7, -7), Vector2(7, 7), Vector2(-7, 7)]
				var a: Vector2 = v[i]
				var b: Vector2 = v[(i + 1) % 4]
				c.draw_line(p + a * u, p + a.lerp(b, .32) * u, col, 2 * u)
				c.draw_line(p + a.lerp(b, .68) * u, p + b * u, col, 2 * u)
		"turn":
			c.draw_arc(p, 6 * u, -2.4, 2.0, 24, col, 2.2 * u, true)
			c.draw_colored_polygon(P.call([-8, 1, -6, 8, 0, 4]), col)
		"menu":
			for y in [-5.0, 0.0, 5.0]:
				c.draw_line(p + Vector2(-7, y) * u, p + Vector2(7, y) * u, col, 2.2 * u)
		"pause":
			for x in [-4.4, 4.4]:
				c.draw_rect(Rect2(p + Vector2(x - 2.3, -7.5) * u, Vector2(4.6, 15) * u), col)
		"quick":
			c.draw_colored_polygon(P.call([2, -10, -7, 2, -1, 2, -3, 10, 7, -3, 1, -3]), col)
		"shield":
			c.draw_colored_polygon(P.call([0, -9.5, 8, -6.5, 7, 3, 0, 10, -7, 3, -8, -6.5]), col)
		"boots":
			c.draw_colored_polygon(P.call([-5, -9, 1, -9, 1, 2, 8, 5, 8, 9, -5, 9]), col)
		"net":
			for i in range(-2, 3):
				c.draw_line(p + Vector2(i * 4 - 3, -9) * u, p + Vector2(i * 4 + 3, 9) * u, col, 1.4 * u)
				c.draw_line(p + Vector2(-9, i * 4 + 3) * u, p + Vector2(9, i * 4 - 3) * u, col, 1.4 * u)
		"radio":
			c.draw_rect(Rect2(p + Vector2(-7, -2) * u, Vector2(14, 11) * u), col, false, 2 * u)
			c.draw_circle(p + Vector2(-2.6, 3.6) * u, 2.4 * u, col)
			c.draw_line(p + Vector2(5, -2) * u, p + Vector2(8, -10) * u, col, 1.7 * u)
		"kitchen":
			c.draw_colored_polygon(P.call([-8, -1, 8, -1, 6, 8, -6, 8]), col)
			for x in [-4.0, 0.0, 4.0]:
				c.draw_polyline(P.call([x, -3, x + 1.4, -5.4, x - .6, -7, x + .6, -9.6]), col, 1.4 * u, true)
		"bullet", "bullet2":
			for x in ([-5.0, 0.0, 5.0] if k == "bullet" else [-3.6, 3.6]):
				c.draw_rect(Rect2(p + Vector2(x - 1.7, 0) * u, Vector2(3.4, 9) * u), col)
				c.draw_colored_polygon(P.call([x - 1.5, -1, x - 1.2, -5, x, -9, x + 1.2, -5, x + 1.5, -1]), Color(.86, .42, .20) if k == "bullet" else Color(.72, .78, .84))
		"shell_ap", "shell_apcr", "shell_he":
			c.draw_rect(Rect2(p + Vector2(-3.4, -1) * u, Vector2(6.8, 10.5) * u), col)
			var tip := {"shell_ap": Color(.30, .31, .33), "shell_apcr": Color(.62, .68, .74), "shell_he": Color(.42, .47, .24)}[k] as Color
			c.draw_colored_polygon(P.call([-3, -2, -2.8, -5, 0, -10, 2.8, -5, 3, -2]) if k != "shell_apcr" else P.call([-3, -2, -1.2, -5, 0, -11, 1.2, -5, 3, -2]), tip)
			c.draw_line(p + Vector2(-3.6, 8.6) * u, p + Vector2(3.6, 8.6) * u, col.darkened(.4), 1.4 * u)
		"coin":
			c.draw_circle(p, 9 * u, col.darkened(.35))
			c.draw_circle(p, 7.6 * u, col)
			var o := PackedVector2Array()
			for i in 10:
				o.append(p + Vector2.from_angle(-PI / 2 + i * PI / 5) * (5.2 if i % 2 == 0 else 2.1) * u)
			c.draw_colored_polygon(o, col.darkened(.45))
		"check":
			c.draw_polyline(P.call([-7, 0, -2, 6, 8, -7]), col, 3 * u, true)
		"gear":
			c.draw_arc(p, 5.4 * u, 0, TAU, 24, col, 3 * u, true)
			for i in 8:
				var v := Vector2.from_angle(i * PI / 4)
				c.draw_line(p + v * 6 * u, p + v * 9.6 * u, col, 3 * u)
		"map":
			c.draw_colored_polygon(P.call([-9, -6, -3, -8.5, -3, 6, -9, 8.5]), col)
			c.draw_colored_polygon(P.call([-2, -8.5, 3, -6, 3, 8.5, -2, 6]), col.darkened(.25))
			c.draw_colored_polygon(P.call([4, -6, 9, -8.5, 9, 6, 4, 8.5]), col)
		"flag":
			c.draw_line(p + Vector2(-6, -10) * u, p + Vector2(-6, 10) * u, col, 2 * u)
			c.draw_colored_polygon(P.call([-5, -9, 8, -6, 4, -2.5, 8, 1, -5, 2]), col)
		"palette":
			for q in [[0.0, Color(.80, .30, .22)], [2.1, Color(.82, .66, .26)], [4.2, Color(.32, .52, .70)]]:
				c.draw_circle(p + Vector2.from_angle(q[0] - PI / 2) * 4 * u, 5 * u, Color(q[1], .85))
		"lock":
			c.draw_rect(Rect2(p + Vector2(-6, -1) * u, Vector2(12, 9) * u), col)
			c.draw_arc(p + Vector2(0, -1) * u, 4 * u, PI, TAU, 16, col, 2 * u, true)


## Unit or building picture: rendered from the real model by scenes/tools/icons.tscn
static func portrait(id: String) -> Texture2D:
	var p := "res://assets/ui/%s.png" % id
	return load(p) if ResourceLoader.exists(p) else null
