class_name Rig
extends Camera3D
## Commander camera: pan, zoom to eye level, rotate. Mouse, keyboard and fingers call the same functions.

var map: MapData
var at := Vector2(60, 0)
var dist := 42.0
var yaw := -PI / 2              # look to the west (Soviet side)
var want_at := Vector2(60, 0)
var want_dist := 42.0
var want_yaw := -PI / 2
var free := true
var _sh := 0.0
var _t := 0.0
var orbit := false
var max_dist := 78.0


func _init() -> void:
	near = .3
	far = 620
	fov = 42


func jump(p: Vector2, d := -1.0, y := NAN) -> void:
	want_at = p
	at = p
	if d > 0:
		want_dist = d
		dist = d
	if not is_nan(y):
		want_yaw = y
		yaw = y


func pan(v: Vector2) -> void:
	# v: metres in screen axes, x right, y down
	want_at += v.rotated(-want_yaw)
	want_at = want_at.clamp(map.play.position + Vector2(4, 4), map.play.end - Vector2(2, 4))


func zoom(k: float, focus := Vector2.INF) -> void:
	var old := want_dist
	want_dist = clampf(want_dist * k, 9, max_dist)
	if focus != Vector2.INF and k < 1:
		want_at = want_at.lerp(focus, 1 - want_dist / old)


func shake(k: float) -> void:
	_sh = minf(1, maxf(_sh, k))


func pitch(d: float) -> float:
	return lerpf(deg_to_rad(20), deg_to_rad(57), pow(clampf((d - 9) / 55, 0, 1), .55))


func update(dt: float) -> void:
	_t += dt
	if orbit:
		want_yaw += dt * .035
	var k := 1 - exp(-dt * 10)
	at = at.lerp(want_at, k)
	dist = lerpf(dist, want_dist, k)
	yaw = lerp_angle(yaw, want_yaw, k)
	var p := pitch(dist)
	var c := Vector3(at.x, map.height(at.x, at.y) + 1.0, at.y)
	var back := Vector3(sin(yaw) * cos(p), sin(p), cos(yaw) * cos(p))
	var pos := c + back * dist
	pos.y = maxf(pos.y, map.height(pos.x, pos.z) + 1.6)
	_sh = maxf(0, _sh - dt * 1.7)
	var s := _sh * _sh * .5 * clampf(dist / 30, .5, 1.6)
	pos += Vector3(sin(_t * 61), sin(_t * 73 + 1), sin(_t * 67 + 2)) * s
	look_at_from_position(pos, c + Vector3(0, .4, 0))


func ground(screen: Vector2) -> Vector2:
	var o := project_ray_origin(screen)
	var d := project_ray_normal(screen)
	var t := 0.0
	for i in 160:
		var p := o + d * t
		var h := p.y - map.height(p.x, p.z)
		if h < .05:
			return Vector2(p.x, p.z)
		t += maxf(.08, h * .55)
		if t > 500:
			break
	if d.y < -.01:
		var q := o + d * (-o.y / d.y)
		return Vector2(q.x, q.z)
	return Vector2.INF
