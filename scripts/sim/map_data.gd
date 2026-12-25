class_name MapData
extends RefCounted
## Battlefield: heights, obstacles, cover, two path grids. No nodes, so tests run it headless.

const DIRS := [Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(-1, -1), Vector2i(0, -1), Vector2i(1, -1)]

var info: Dictionary
var x0: int
var z0: int
var w: int
var d: int
var play: Rect2
var h: PackedFloat32Array
## 0 free, 1 low (cover), 2 tall (blocks sight)
var solid: PackedByteArray
## who owns a cell: index into props or -1000-uid for buildings
var tank_block: PackedByteArray
var cover: PackedByteArray      # bit per direction, any obstacle
var cover_tall: PackedByteArray
var deep: PackedByteArray       # 1 = deep water: nobody can go there, but everyone sees over it
var inf := AStarGrid2D.new()
var tank := AStarGrid2D.new()
var props: Array = []           # {k,pos,yaw,s,rects,crush,dead,tall}
static var _foot := {}


func _init(id: String) -> void:
	info = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/%s.json" % id))
	x0 = int(info.rect[0]); z0 = int(info.rect[1]); w = int(info.rect[2]); d = int(info.rect[3])
	play = Rect2(info.play[0], info.play[1], info.play[2] - info.play[0], info.play[3] - info.play[1])
	h = FileAccess.get_file_as_bytes("res://data/maps/%s_h.bin" % id).to_float32_array()
	solid.resize(w * d); tank_block.resize(w * d); cover.resize(w * d); cover_tall.resize(w * d)
	for g: AStarGrid2D in [inf, tank]:
		g.region = Rect2i(x0, z0, w, d)
		g.offset = Vector2(.5, .5)
		g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		g.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		g.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
		g.update()
	if info.has("water") and not info.has("ice"):
		deep.resize(w * d)
		var lv: float = info.water - .35
		for z in d:
			for x in w:
				var i := z * (w + 1) + x
				deep[z * w + x] = 1 if (h[i] + h[i + 1] + h[i + w + 1] + h[i + w + 2]) * .25 < lv else 0
	for it in info.items:
		var rects: Array = _rects(it.k)
		var top := 0.0
		for r in rects:
			top = maxf(top, r[4])
		props.append({"k": it.k, "x": float(it.x), "z": float(it.z), "yaw": deg_to_rad(it.yaw), "s": float(it.s), "rects": rects, "crush": info.crush.has(it.k), "dead": false, "top": top})
	_raster(Rect2i(x0, z0, w, d))


static func _rects(kind: String) -> Array:
	if not _foot.has(kind):
		var p := "res://assets/models/env/%s.json" % kind
		_foot[kind] = JSON.parse_string(FileAccess.get_file_as_string(p)) if FileAccess.file_exists(p) else [[-1.0, -1.0, 1.0, 1.0, 1.0]]
	return _foot[kind]


## Adds an obstacle that is not part of the map file (a building). Returns its record.
func add_prop(kind: String, x: float, z: float, yaw: float, rects: Array) -> Dictionary:
	var p := {"k": kind, "x": x, "z": z, "yaw": yaw, "s": 1.0, "rects": rects, "crush": false, "dead": false, "top": 3.0}
	props.append(p)
	_raster(_area(p))
	return p


func remove_prop(p: Dictionary) -> void:
	p.dead = true
	_raster(_area(p))


func _area(p: Dictionary) -> Rect2i:
	var r := 1.0
	for f in p.rects:
		r = maxf(r, maxf(maxf(absf(f[0]), absf(f[2])), maxf(absf(f[1]), absf(f[3]))) * p.s)
	r = r * 1.42 + 2.0
	return Rect2i(floori(p.x - r), floori(p.z - r), ceili(r * 2) + 1, ceili(r * 2) + 1).intersection(Rect2i(x0, z0, w, d))


## Rebuilds solids, cover and both path grids inside an area.
func _raster(area: Rect2i) -> void:
	var hard := {}      # cells blocked for tanks (not crushable)
	var pad := area.grow(3).intersection(Rect2i(x0, z0, w, d))
	for z in range(pad.position.y, pad.end.y):
		for x in range(pad.position.x, pad.end.x):
			solid[(z - z0) * w + x - x0] = 0
			if deep and deep[(z - z0) * w + x - x0]:
				hard[(z - z0) * w + x - x0] = true
	for p in props:
		if p.dead:
			continue
		var pr := 2.0
		for f in p.rects:
			pr = maxf(pr, Vector2(maxf(absf(f[0]), absf(f[2])), maxf(absf(f[1]), absf(f[3]))).length() * p.s)
		if not Rect2(pad).grow(pr).has_point(Vector2(p.x, p.z)):
			continue
		var c := cos(p.yaw)
		var s := sin(p.yaw)
		for f in p.rects:
			var rr: float = Vector2(maxf(absf(f[0]), absf(f[2])), maxf(absf(f[1]), absf(f[3]))).length() * p.s + 1.0
			var cx: float = p.x + (f[0] + f[2]) * .5 * p.s * c + (f[1] + f[3]) * .5 * p.s * s
			var cz: float = p.z - (f[0] + f[2]) * .5 * p.s * s + (f[1] + f[3]) * .5 * p.s * c
			rr = Vector2(f[2] - f[0], f[3] - f[1]).length() * .5 * p.s + 1.0
			var v := 2 if f[4] > 1.6 else 1
			for z in range(maxi(pad.position.y, floori(cz - rr)), mini(pad.end.y, ceili(cz + rr))):
				for x in range(maxi(pad.position.x, floori(cx - rr)), mini(pad.end.x, ceili(cx + rr))):
					var dx: float = x + .5 - p.x
					var dz: float = z + .5 - p.z
					var lx: float = (dx * c - dz * s) / p.s
					var lz: float = (dx * s + dz * c) / p.s
					var m: float = .32 / p.s
					if lx > f[0] - m and lx < f[2] + m and lz > f[1] - m and lz < f[3] + m:
						var i := (z - z0) * w + x - x0
						solid[i] = maxi(solid[i], v)
						if not p.crush:
							hard[i] = true
	for z in range(area.position.y, area.end.y):
		for x in range(area.position.x, area.end.x):
			var i := (z - z0) * w + x - x0
			var out := not play.has_point(Vector2(x + .5, z + .5))
			inf.set_point_solid(Vector2i(x, z), solid[i] > 0 or out or (not deep.is_empty() and deep[i] > 0))
			var a := 0
			var b := 0
			for k in 8:
				var q: Vector2i = DIRS[k]
				var nx := x + q.x
				var nz := z + q.y
				if nx >= x0 and nz >= z0 and nx < x0 + w and nz < z0 + d:
					var sv := solid[(nz - z0) * w + nx - x0]
					if sv > 0:
						a |= 1 << k
					if sv > 1:
						b |= 1 << k
			cover[i] = a
			cover_tall[i] = b
			var tb := out
			for oz in range(-2, 3):
				if tb:
					break
				for ox in range(-2, 3):
					if ox * ox + oz * oz <= 5 and x + ox >= x0 and z + oz >= z0 and x + ox < x0 + w and z + oz < z0 + d and hard.has((z + oz - z0) * w + x + ox - x0):
						tb = true
						break
			tank_block[i] = 1 if tb else 0
			tank.set_point_solid(Vector2i(x, z), tb)


func idx(x: float, z: float) -> int:
	return clampi(floori(z) - z0, 0, d - 1) * w + clampi(floori(x) - x0, 0, w - 1)


func height(x: float, z: float) -> float:
	var fx := clampf(x - x0, 0, w - .001)
	var fz := clampf(z - z0, 0, d - .001)
	var i := int(fz) * (w + 1) + int(fx)
	var u := fx - int(fx)
	var v := fz - int(fz)
	return lerpf(lerpf(h[i], h[i + 1], u), lerpf(h[i + w + 1], h[i + w + 2], u), v)


func normal(x: float, z: float, r := 1.5) -> Vector3:
	return Vector3(height(x - r, z) - height(x + r, z), 2 * r, height(x, z - r) - height(x, z + r)).normalized()


func on_ground(p: Vector2) -> Vector3:
	return Vector3(p.x, height(p.x, p.y), p.y)


## Clear sight between two ground points.
func los(a: Vector2, b: Vector2) -> bool:
	var dl := a.distance_to(b)
	var n := int(dl)
	if n < 2:
		return true
	var st := (b - a) / n
	var p := a
	for i in range(1, n):
		p += st
		if solid[idx(p.x, p.y)] == 2 and i > 1 and i < n - 1:
			return false
	return true


func dir_bit(v: Vector2) -> int:
	return posmod(roundi(v.angle() / (PI / 4)), 8)


## 1 = open ground, 0.62 = low cover, 0.55 = wall corner, 0.75 = cover from the side, against fire coming from `from`
func cover_mul(at: Vector2, from: Vector2) -> float:
	var i := idx(at.x, at.y)
	if cover[i] == 0:
		return 1.0
	var k := dir_bit(from - at)
	for o: int in [0, 1, 7]:
		var b := 1 << ((k + o) % 8)
		if cover[i] & b:
			return (.55 if cover_tall[i] & b else .62) if o == 0 else .75
	return 1.0


func free_cell(g: AStarGrid2D, p: Vector2, r := 9) -> Vector2i:
	var c := Vector2i(floori(clampf(p.x, play.position.x + 1, play.end.x - 1)), floori(clampf(p.y, play.position.y + 1, play.end.y - 1)))
	if not g.is_point_solid(c):
		return c
	for q in range(1, r):
		var best := Vector2i.MAX
		var bd := 1e9
		for z in range(-q, q + 1):
			for x in range(-q, q + 1):
				if maxi(absi(x), absi(z)) != q:
					continue
				var n := c + Vector2i(x, z)
				if g.is_in_boundsv(n) and not g.is_point_solid(n):
					var dd := (Vector2(n) + Vector2(.5, .5)).distance_squared_to(p)
					if dd < bd:
						bd = dd
						best = n
		if best != Vector2i.MAX:
			return best
	return Vector2i.MAX


func path(g: AStarGrid2D, a: Vector2, b: Vector2) -> PackedVector2Array:
	var ca := free_cell(g, a)
	var cb := free_cell(g, b)
	if ca == Vector2i.MAX or cb == Vector2i.MAX:
		return PackedVector2Array()
	var raw := g.get_point_path(ca, cb, true)
	if raw.is_empty():
		return raw
	# pull the string tight
	var out := PackedVector2Array()
	var cur := a
	var i := 0
	while i < raw.size() - 1:
		var j := mini(i + 24, raw.size() - 1)
		while j > i + 1 and not clear(g, cur, raw[j]):
			j -= 1 if j - i < 6 else 3
		j = maxi(j, i + 1)
		out.append(raw[j])
		cur = raw[j]
		i = j
	if out.is_empty():
		out.append(raw[raw.size() - 1])
	if not g.is_point_solid(Vector2i(floori(b.x), floori(b.y))):
		out[out.size() - 1] = b if raw[raw.size() - 1].distance_to(b) < 1.5 else out[out.size() - 1]
	return out


func clear(g: AStarGrid2D, a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) / .45) + 1
	var st := (b - a) / n
	var p := a
	var last := Vector2i.MAX
	for i in n:
		p += st
		var c := Vector2i(floori(p.x), floori(p.y))
		if c != last:
			last = c
			if g.is_point_solid(c) or g.get_point_weight_scale(c) > 1.5:
				return false
	return true
