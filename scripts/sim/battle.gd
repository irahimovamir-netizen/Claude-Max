class_name Battle
extends RefCounted
## Rules of the battle at a fixed step. Emits events for picture and sound, never touches nodes.

signal ev(name: String, data: Dictionary)

const STEP := 0.05
const POP := 80
const SHELL_V := 210.0
const ARTY := Vector3(0, 90, 0)
const HQ_GRACE := 60.0
const RECON := Vector3(0, 40, 0)
const SCREEN := Vector3(0, 25, 0)            # smoke shells of the mortar battery
const FLY := 7.0                            # seconds a bomber needs to cross the field
const BASES := ["ussr", "germany"]             # keys of the two bases on the map: west, east
const PRE := {"ussr": "ussr", "usa": "usa", "germany": "ger"}
const START := {
	"ussr": ["ussr_inf_01", "ussr_inf_05", "ussr_inf_03", "ussr_tank_04"],
	"usa": ["usa_inf_01", "usa_inf_05", "usa_inf_03", "usa_tank_04"],
	"germany": ["ger_inf_01", "ger_inf_05", "ger_inf_03", "ger_tank_03", "ger_inf_01", "ger_inf_03"],   # two squads more, because its tank is weaker
}
const ABILITY := {"ussr": 20.0, "usa": 6.0, "germany": 25.0}

var map: MapData
var names := ["ussr", "germany"]           # army of side 0 (west) and side 1 (east)
var units: Array[Sim.Unit] = []
var points: Array[Sim.Point] = []
var sides: Array[Sim.SideState] = []
var smokes: Array = []          # {p, r, t}
var shells: Array = []          # {t, ...}
var time := 0.0
var winner := -1
var reason := ""
var rng := RandomNumberGenerator.new()
var _uid := 0
var _slow := 0
var _tk := 0.0
var tick := 0
var stats := {"shots": 0, "pens": 0, "bounces": 0, "errors": 0}
var goal := {}                  # what a mission wants: {kind, side, t, id, n}
var goal_t := 0.0               # progress in seconds


## extra: {mods: [side 0, side 1], generals: [..], start: [[ids], [ids]], allow: [..], res: [..], tickets: [..], owner: {point: side}, goal: {}, free_arty: [..],
## guards: {point: [ids]} with guard_side: who already stands on the points}
func _init(m: MapData, seed := 0, armies := ["ussr", "germany"], extra := {}) -> void:
	names = armies.duplicate()
	Defs.boot()
	goal = extra.get("goal", {})
	map = m
	if seed:
		rng.seed = seed
	else:
		rng.randomize()
	for p in map.info.points:
		var q := Sim.Point.new()
		q.id = p.id; q.pos = Vector2(p.x, p.z); q.r = p.r; q.info = p
		points.append(q)
	for i in 2:
		var s := Sim.SideState.new()
		s.name = names[i]
		sides.append(s)
		s.mods = extra.get("mods", [{}, {}])[i].duplicate()
		s.general = extra.get("generals", [{}, {}])[i]
		s.allow = extra.get("allow", [{}, {}])[i]
		s.free_arty = extra.get("free_arty", [0, 0])[i]
		s.tickets = extra.get("tickets", [400.0, 400.0])[i]
		s.res += Vector3(extra.get("res", [Vector3.ZERO, Vector3.ZERO])[i])
		for k in s.general.get("mods", {}):
			s.mods[k] = s.mods.get(k, 1.0) * s.general.mods[k]
		_mix(s)
		var b: Dictionary = map.info.bases[BASES[i]]
		var hq := place(i, Defs.building(names[i], "hq"), Vector2(b.hq[0], b.hq[1]), deg_to_rad(b.hq[2]), true)
		hq.rally = Vector2(b.spawn[0], b.spawn[1])
		var ids: Array = extra.start[i] if extra.has("start") and extra.start[i] else START[names[i]]
		if names[i] == "usa":              # the first supply drop has to be waited for
			sides[i].ability_cd = 110.0
		for k in ids.size():
			var q: Array = b.start[k % b.start.size()]
			spawn(i, Defs.units[ids[k]], Vector2(q[0], q[1] + 9.0 * (k / b.start.size())))
	for p in points:
		if extra.get("owner", {}).has(p.id):
			p.owner = int(extra.owner[p.id])
			p.prog = -1.0 if p.owner == 0 else 1.0
		_guards(p, int(extra.get("guard_side", 1)), extra.get("guards", {}).get(p.id, []))


## Defenders of a mission dug in at a point, on the side of their own base.
func _guards(p: Sim.Point, side: int, ids: Array) -> void:
	var back := signf(home(side).x)
	for i in ids.size():
		var at := p.pos + Vector2(back * 5.0, (i - (ids.size() - 1) * .5) * 9.0)
		if ids[i] != "bunker":
			spawn(side, Defs.units[ids[i]], at)
			continue
		var bd := Defs.building(names[side], "bunker")
		for k in 300:
			var q := p.pos + Vector2(back * rng.randf_range(2, 13 + k * .03), rng.randf_range(-13, 13))
			if can_place(side, bd, q, side_yaw(side)):
				place(side, bd, q, side_yaw(side), true)
				break


## Factor of one quality of an army: 1 when nothing changes it.
func mul(side: int, k: String) -> float:
	return sides[side].cur.get(k, 1.0)


func _mix(s: Sim.SideState) -> void:
	s.cur = s.mods.duplicate()
	for f in s.buffs:
		for k in f.mods:
			s.cur[k] = s.cur.get(k, 1.0) * f.mods[k]


func buff(side: int, t: float, mods: Dictionary) -> void:
	sides[side].buffs.append({"t": t, "mods": mods})
	_mix(sides[side])


## Price after the discounts of the general.
func price(side: int, def: Resource) -> Vector3i:
	var k := mul(side, "cost_bld") if def is BuildingDef else mul(side, "cost_tank" if def.kind == "tank" else "cost_inf")
	return def.cost if k == 1.0 else Vector3i((Vector3(def.cost) * k).round())


func has(side: int, kind: String) -> bool:
	for u in units:
		if u.alive and u.side == side and u is Sim.Building and u.ready and u.bdef.kind == kind:
			return true
	return false


## Special order of this army is working now.
func able(side: int, army: String) -> bool:
	return names[side] == army and sides[side].ability_t > 0


func side_yaw(side: int) -> float:
	return PI / 2 if side == 0 else -PI / 2


static func fwd(yaw: float) -> Vector2:
	return Vector2(-sin(yaw), -cos(yaw))


static func yaw_of(v: Vector2) -> float:
	return atan2(-v.x, -v.y)


# ------------------------------------------------------------------ creation

func spawn(side: int, def: UnitDef, at: Vector2) -> Sim.Unit:
	_uid += 1
	var u: Sim.Unit
	if def.kind == "tank":
		var t := Sim.Tank.new()
		var c := map.free_cell(map.tank, at, 14)
		t.pos = Vector2(c) + Vector2(.5, .5) if c != Vector2i.MAX else at
		for o in units:
			if o is Sim.Tank and o.alive and o.pos.distance_to(t.pos) < 5:
				t.pos += Vector2(0, 5.5 if t.pos.y <= 0 else -5.5)
		t.yaw = side_yaw(side); t.prev_yaw = t.yaw
		t.max_hp = def.hp * mul(side, "tank_hp")
		t.is_tank = true
		u = t
	else:
		var q := Sim.Squad.new()
		q.pos = at
		q.max_hp = def.men * 100.0
		for i in def.men:
			q.men.append(_man(def, i, at + Vector2(rng.randf_range(-2, 2), rng.randf_range(-2, 2)), side))
		u = q
	u.uid = _uid; u.side = side; u.def = def
	u.hp = u.max_hp; u.prev = u.pos; u.goal = u.pos
	units.append(u)
	ev.emit("spawn", {"u": u})
	return u


func _man(def: UnitDef, i: int, at: Vector2, side: int) -> Sim.Man:
	var m := Sim.Man.new()
	var c := map.free_cell(map.inf, at)
	m.pos = Vector2(c) + Vector2(rng.randf_range(.3, .7), rng.randf_range(.3, .7)) if c != Vector2i.MAX else at
	m.prev = m.pos; m.slot = m.pos
	m.yaw = side_yaw(side)
	m.weapon = def.weapons[i % def.weapons.size()]
	m.w = Defs.weapons[m.weapon]
	m.cool = rng.randf_range(.2, 1.5)
	m.look = rng.randi() % 1000
	return m


func can_place(side: int, bd: BuildingDef, at: Vector2, yaw: float) -> bool:
	var ok := false
	for u in units:
		if u.alive and u.side == side and u is Sim.Building and u.bdef.kind == "hq" and u.ready and u.pos.distance_to(at) < 42:
			ok = true
	for p in points:
		if p.owner == side and p.pos.distance_to(at) < 34:
			ok = true
	if bd.kind == "hq":
		var b: Dictionary = map.info.bases[BASES[side]]
		ok = ok or Vector2(b.hq[0], b.hq[1]).distance_to(at) < 40
	if not ok:
		return false
	for p in points:
		if p.pos.distance_to(at) < 8:
			return false
	var hf := bd.half + Vector2(1.2, 1.2)
	var c := cos(yaw)
	var s := sin(yaw)
	var lo := 1e9
	var hi := -1e9
	for iz in range(-4, 5):
		for ix in range(-4, 5):
			var l := Vector2(ix * hf.x / 4, iz * hf.y / 4)
			var q := at + Vector2(l.x * c + l.y * s, -l.x * s + l.y * c)
			if not map.play.has_point(q) or map.solid[map.idx(q.x, q.y)] > 0 or (map.deep and map.deep[map.idx(q.x, q.y)] > 0):
				return false
			var y := map.height(q.x, q.y)
			lo = minf(lo, y)
			hi = maxf(hi, y)
	if hi - lo > 2.2:
		return false
	for u in units:
		if u.alive and u is Sim.Building and u.pos.distance_to(at) < u.radius() + hf.length() - 1:
			return false
	return true


func place(side: int, bd: BuildingDef, at: Vector2, yaw: float, done := false) -> Sim.Building:
	_uid += 1
	var b := Sim.Building.new()
	b.uid = _uid; b.side = side; b.bdef = bd; b.is_building = true
	b.pos = at; b.prev = at; b.yaw = yaw
	b.max_hp = bd.hp * mul(side, "bld_hp")
	b.hp = b.max_hp if done else b.max_hp * .1
	b.progress = 1.0 if done else 0.0
	b.ready = done
	b.rally = at + fwd(yaw) * (bd.half.y + 5)
	var js := bd.model.trim_suffix(".glb") + ".json"
	var rects: Array = [[-bd.half.x, -bd.half.y, bd.half.x, bd.half.y, 2.2]]
	if FileAccess.file_exists(js):
		rects = JSON.parse_string(FileAccess.get_file_as_string(js)).foot
	b.prop = map.add_prop("bld", at.x, at.y, yaw, rects)
	b.goal = at
	units.append(b)
	# push everybody out of the footprint
	for u in units:
		if u is Sim.Squad:
			for m in u.men:
				if map.inf.is_point_solid(Vector2i(floori(m.pos.x), floori(m.pos.y))):
					var c := map.free_cell(map.inf, m.pos, 14)
					if c != Vector2i.MAX:
						m.pos = Vector2(c) + Vector2(.5, .5)
						m.slot = m.pos
	ev.emit("building", {"u": b})
	return b


# ------------------------------------------------------------------ orders (player and bot use the same)

func pay(side: int, c: Vector3i) -> bool:
	var r := sides[side].res
	if r.x < c.x or r.y < c.y or r.z < c.z:
		return false
	sides[side].res = r - Vector3(c)
	return true


func afford(side: int, c: Vector3i) -> bool:
	var r := sides[side].res
	return r.x >= c.x and r.y >= c.y and r.z >= c.z


static func pop_of(def: UnitDef) -> int:
	return def.limit if def.kind == "tank" else (0 if def.role == "crew" else def.men)


func pop(side: int) -> int:
	var n := 0
	for u in units:
		if u.alive and u.side == side:
			if u is Sim.Building:
				for d: UnitDef in u.queue:
					n += pop_of(d)
			else:
				n += pop_of(u.def)
	return n


func producer(side: int, def: UnitDef) -> Sim.Building:
	var kinds := ["shop"] if def.kind == "tank" else ["hq", "barracks"]
	var best: Sim.Building = null
	for u in units:
		if u.alive and u.side == side and u is Sim.Building and u.ready and u.bdef.kind in kinds:
			if best == null or u.queue.size() < best.queue.size():
				best = u
	return best


## Which building is missing for this unit; "" when nothing is.
func missing(side: int, def: UnitDef) -> String:
	if sides[side].allow and not sides[side].allow.has(def.id):
		return "year"
	if producer(side, def) == null:
		return "shop" if def.kind == "tank" else "hq"
	return "" if def.needs == "" or has(side, def.needs) else def.needs


## Returns "" or the reason why not: "need_<building>", "pop", "res", "queue"
func can_train(side: int, def: UnitDef) -> String:
	var no := missing(side, def)
	if no != "":
		return "need_" + no
	if producer(side, def).queue.size() >= 5:
		return "queue"
	if pop(side) + pop_of(def) > POP:
		return "pop"
	return "" if afford(side, price(side, def)) else "res"


func train(side: int, def: UnitDef) -> String:
	var no := can_train(side, def)
	if no == "":
		pay(side, price(side, def))
		producer(side, def).queue.append(def)
	return no


func order_build(side: int, sappers: Array, bd: BuildingDef, at: Vector2, yaw: float) -> String:
	if sides[side].allow and not sides[side].allow.has(bd.kind):
		return "need_year"
	if not can_place(side, bd, at, yaw):
		return "place"
	if not pay(side, price(side, bd)):
		return "res"
	var b := place(side, bd, at, yaw)
	for s in sappers:
		if s is Sim.Squad and s.alive and s.def.engineer:
			order_site(s, b)
	return ""


func order_site(s: Sim.Squad, b: Sim.Building) -> void:
	if s.order == "build" and s.site and s.site.alive and not s.site.ready and s.site != b:
		s.queue.append(b)
		return
	s.order = "build"
	s.site = b
	s.goal = b.pos
	_send_squad(s, b.pos + (s.pos - b.pos).normalized() * (b.radius() + 1.5), b.radius() + 5)


func order_move(u: Sim.Unit, to: Vector2, mode := "advance", face := NAN) -> void:
	if not u.alive or u is Sim.Building:
		return
	to = to.clamp(map.play.position + Vector2.ONE, map.play.end - Vector2.ONE)
	u.order = mode
	u.goal = to
	u.target = null
	if u is Sim.Squad:
		if u.panic > 0:
			return
		u.site = null
		u.queue.clear()
		u.throw = ""
		_send_squad(u, to)
	else:
		u.face = face
		_send_tank(u, to)
		if not u.path.is_empty():
			u.goal = u.path[u.path.size() - 1]        # a point inside a house becomes the nearest street


func order_attack(u: Sim.Unit, t: Sim.Unit) -> void:
	if not u.alive or u is Sim.Building or t == null or not t.alive:
		return
	u.order = "attack"
	u.target = t
	u.retarget = 0


func order_stop(u: Sim.Unit) -> void:
	if u is Sim.Building:
		return
	u.order = "stop"
	u.goal = u.pos
	u.target = null
	if u is Sim.Squad:
		u.site = null
		u.queue.clear()
		_send_squad(u, u.pos)
	else:
		u.path = PackedVector2Array()


## Throw as soon as somebody stands close enough; the squad walks there by itself.
func order_throw(s: Sim.Squad, what: String, at: Vector2) -> String:
	if not s.alive or (s.def.grenade <= 0 if what == "grenade" else not s.def.smoke):
		return "n_none"
	if s.panic > 0:
		return "n_panic"
	if (s.gren_cd if what == "grenade" else s.smoke_cd) > 0:
		return "n_wait"
	if what == "grenade" and sides[s.side].res.y < 10:
		return "n_res"
	if s.pos.distance_to(at) > (25.0 if what == "grenade" else 31.0):
		order_move(s, at + (s.pos - at).normalized() * 18.0, "move")
		s.throw = what
		s.throw_at = at
		return ""
	s.throw = ""
	return "" if (order_grenade(s, at) if what == "grenade" else order_smoke(s, at)) else "n_wait"


func order_grenade(s: Sim.Squad, at: Vector2) -> bool:
	if not s.alive or s.def.grenade <= 0 or s.gren_cd > 0 or s.panic > 0 or s.pos.distance_to(at) > 26 or sides[s.side].res.y < 10:
		return false
	var m := _closest_man(s, at)
	if m == null:
		return false
	sides[s.side].res.y -= 10
	s.gren_cd = 14.0
	m.busy = 1.1
	m.yaw = yaw_of(at - m.pos)
	ev.emit("throw", {"m": m, "u": s})
	var d := m.pos.distance_to(at)
	shells.append({"t": .62 + d / 17.0, "kind": "grenade", "from": m.pos, "at": at + Vector2(rng.randfn(0, .7), rng.randfn(0, .7)), "side": s.side, "dmg": s.def.grenade * mul(s.side, "gren"), "r": 4.2, "pen": 62.0, "by": s, "delay": .62, "fl": d / 17.0, "shown": false})
	return true


func order_smoke(s: Sim.Squad, at: Vector2) -> bool:
	if not s.alive or not s.def.smoke or s.smoke_cd > 0 or s.panic > 0 or s.pos.distance_to(at) > 32:
		return false
	var m := _closest_man(s, at)
	if m == null:
		return false
	s.smoke_cd = 35.0
	m.busy = 1.1
	m.yaw = yaw_of(at - m.pos)
	ev.emit("throw", {"m": m, "u": s})
	var d := m.pos.distance_to(at)
	shells.append({"t": .62 + d / 17.0, "kind": "smoke", "from": m.pos, "at": at, "side": s.side, "delay": .62, "fl": d / 17.0, "shown": false})
	return true


func arty_cost(side: int) -> Vector3i:
	return Vector3i((ARTY * mul(side, "arty_cost")).round())


## Returns "" or the reason: "need_comms", "wait", "res"
func can_arty(side: int) -> String:
	if sides[side].arty_cd > 0:
		return "wait"
	if sides[side].free_arty > 0:
		return ""
	if not has(side, "comms"):
		return "need_comms"
	return "" if afford(side, arty_cost(side)) else "res"


func order_arty(side: int, at: Vector2) -> bool:
	if can_arty(side) != "":
		return false
	if sides[side].free_arty > 0:
		sides[side].free_arty -= 1
	else:
		pay(side, arty_cost(side))
	sides[side].arty_cd = 75.0 * mul(side, "arty_cd")
	ev.emit("arty", {"at": at, "side": side})
	for i in roundi(9 * mul(side, "arty_n")):
		var q := at + Vector2(rng.randfn(0, 5.5), rng.randfn(0, 5.5))
		shells.append({"t": 4.0 + i * .55 + rng.randf() * .4, "kind": "arty", "from": q, "at": q, "side": side, "dmg": 210.0, "r": 6.5, "pen": 55.0, "by": null})
	return true


func can_screen(side: int) -> String:
	if sides[side].screen_cd > 0:
		return "wait"
	return "" if afford(side, Vector3i(SCREEN)) else "res"


## Mortars behind the lines put a wall of smoke across the way of the enemy.
func order_screen(side: int, at: Vector2) -> bool:
	if can_screen(side) != "":
		return false
	pay(side, Vector3i(SCREEN))
	sides[side].screen_cd = 50.0 * mul(side, "screen_cd")
	var across := (at - _home(side)).normalized().orthogonal()
	for i in 5:
		var q := at + across * (i - 2) * 7.0 + Vector2(rng.randfn(0, .8), rng.randfn(0, .8))
		shells.append({"t": 1.6 + rng.randf() * .9, "kind": "smoke", "from": q, "at": q, "side": side, "r": 6.6, "last": 26.0})
	ev.emit("screen", {"at": at, "side": side})
	return true


# ------------------------------------------------------------------ the general

## The skill has to be aimed at a place.
func aimed(side: int) -> bool:
	return sides[side].general.get("do", []).any(func(e): return e.kind in ["shells", "bombs"])


func can_skill(side: int) -> String:
	if sides[side].general.is_empty():
		return "none"
	return "wait" if sides[side].skill_cd > 0 else ""


func order_skill(side: int, at := Vector2.ZERO) -> bool:
	if can_skill(side) != "":
		return false
	var s := sides[side]
	s.skill_cd = s.general.cd
	ev.emit("skill", {"side": side, "at": at, "general": s.general})
	for e: Dictionary in s.general.do:
		match e.kind:
			"shells":
				_salvo(side, at, e, e.get("delay", 3.5))
			"bombs":
				# the plane comes from its own side; flak brings part of the bombs down
				var flak := has(1 - side, "aa")
				var k := absf((150.0 if side == 0 else -150.0) - at.x) / 300.0
				var f := e.duplicate()
				if flak:
					f.n = ceili(f.n * .5)
				ev.emit("strike", {"side": side, "at": at, "planes": e.get("planes", 1), "shot": false, "fly": FLY})
				_salvo(side, at, f, FLY * k + .5)
			"buff":
				s.skill_t = maxf(s.skill_t, e.t)
				buff(side, e.t, e.mods)
				if e.get("calm", 0):
					for u in units:
						if u is Sim.Squad and u.alive and u.side == side:
							u.panic = 0
							u.sup = 0
			"weaken":
				s.skill_t = maxf(s.skill_t, e.t)
				buff(1 - side, e.t, e.mods)
			"give":
				s.res = (s.res + Vector3(e.res[0], e.res[1], e.res[2])).min(Vector3(1500, 500, 500))
			"repair":
				for u in units:
					if u.alive and u.side == side and (u.is_tank and e.get("tanks", 0) or u is Sim.Building and u.ready and e.get("blds", 0)):
						u.hp = minf(u.max_hp, u.hp + u.max_hp * e.k)
					elif u is Sim.Squad and u.alive and u.side == side and e.get("men", 0):
						_heal(u, 100)
						if u.men.size() < u.def.men and u.def.role != "crew":
							_reinforce(u, u.pos, 0)
			"see":
				s.recon_t = maxf(s.recon_t, e.t)
				s.skill_t = maxf(s.skill_t, e.t)
			"squads":
				for i in e.ids.size():
					var u := spawn(side, Defs.units[e.ids[i]], _home(side) + Vector2(0, (i - (e.ids.size() - 1) * .5) * 7))
					ev.emit("trained", {"u": u})
	return true


func _salvo(side: int, at: Vector2, e: Dictionary, delay: float) -> void:
	var dir := fwd(side_yaw(side))
	var n := int(e.n)
	for i in n:
		var q := at + Vector2(rng.randfn(0, e.spread), rng.randfn(0, e.spread))
		if e.get("line", 0.0) > 0:
			q += dir * (i - (n - 1) * .5) / maxf(1, n - 1) * e.line
		shells.append({"t": delay + i * e.gap + rng.randf() * .2, "kind": "arty", "from": q, "at": q, "side": side, "dmg": e.dmg, "r": e.r, "pen": e.get("pen", 55.0), "by": null})


func recon_cost(side: int) -> Vector3i:
	return Vector3i((RECON * mul(side, "recon_cost")).round())


func can_recon(side: int) -> String:
	if not has(side, "comms"):
		return "need_comms"
	if sides[side].recon_cd > 0:
		return "wait"
	return "" if afford(side, recon_cost(side)) else "res"


## A plane looks over the whole field. Enemy flak drives it away early.
func order_recon(side: int) -> bool:
	if can_recon(side) != "":
		return false
	pay(side, recon_cost(side))
	sides[side].recon_cd = 90.0 * mul(side, "recon_cd")
	var shot := has(1 - side, "aa")
	sides[side].recon_t = (5.0 if shot else 16.0) * mul(side, "recon_t")
	ev.emit("recon", {"side": side, "shot": shot})
	return true


func order_ability(side: int) -> bool:
	var s := sides[side]
	if s.ability_cd > 0:
		return false
	s.ability_cd = 110.0
	s.ability_t = ABILITY[names[side]]
	if names[side] == "ussr":
		for u in units:
			if u is Sim.Squad and u.alive and u.side == side:
				u.panic = 0
				u.sup *= .3
	elif names[side] == "usa":
		s.res = (s.res + Vector3(60, 25, 15)).min(Vector3(1500, 500, 500))
	ev.emit("ability", {"side": side})
	return true


# ------------------------------------------------------------------ movement helpers

func _closest_man(s: Sim.Squad, at: Vector2) -> Sim.Man:
	var best: Sim.Man = null
	for m in s.men:
		if best == null or m.pos.distance_squared_to(at) < best.pos.distance_squared_to(at):
			best = m
	return best


func threat_dir(side: int, at: Vector2) -> Vector2:
	var best := 1e9
	var v := fwd(side_yaw(side))
	for u in units:
		if u.alive and u.side != side and u.seen:
			var dd := u.pos.distance_to(at)
			if dd < 75 and dd < best:
				best = dd
				v = (u.pos - at).normalized()
	return v


## Everybody gets an own cell near the goal, behind cover that faces the threat.
func _send_squad(s: Sim.Squad, to: Vector2, spread := 6.5) -> void:
	var th := threat_dir(s.side, to)
	var k := map.dir_bit(th)
	var taken := {}
	for u in units:
		if u is Sim.Squad and u != s and u.alive and u.side == s.side and u.pos.distance_to(to) < 24:
			for m in u.men:
				taken[Vector2i(floori(m.slot.x), floori(m.slot.y))] = true
	var cand := []
	var r := ceili(spread)
	for z in range(floori(to.y) - r, floori(to.y) + r + 1):
		for x in range(floori(to.x) - r, floori(to.x) + r + 1):
			var c := Vector2i(x, z)
			if not map.inf.is_in_boundsv(c) or map.inf.is_point_solid(c) or taken.has(c):
				continue
			var p := Vector2(x + .5, z + .5)
			var dd := p.distance_to(to)
			if dd > spread:
				continue
			var i := map.idx(p.x, p.y)
			var sc := dd
			if map.cover[i] & (1 << k):
				sc -= 7.0
			elif map.cover[i] & ((1 << ((k + 1) % 8)) | (1 << ((k + 7) % 8))):
				sc -= 4.0
			cand.append([sc + rng.randf() * .8, p])
	cand.sort_custom(func(a, b): return a[0] < b[0])
	var got: Array[Vector2] = []
	for gap: float in [2.5, 1.7, 1.1]:
		for c in cand:
			if got.size() >= s.men.size():
				break
			var ok := true
			for g in got:
				if g.distance_to(c[1]) < gap:
					ok = false
					break
			if ok:
				got.append(c[1])
	# nearest man takes nearest slot
	for m in s.men:
		if got.is_empty():
			m.slot = m.pos
			continue
		var bi := 0
		for i in got.size():
			if got[i].distance_squared_to(m.pos) < got[bi].distance_squared_to(m.pos):
				bi = i
		m.slot = got[bi] + Vector2(rng.randf_range(-.2, .2), rng.randf_range(-.2, .2))
		got.remove_at(bi)
		if m.pos.distance_to(m.slot) > .6:
			m.path = map.path(map.inf, m.pos, m.slot)
			m.pi = 0
			m.moving = not m.path.is_empty()


func _send_tank(t: Sim.Tank, to: Vector2) -> void:
	# standing vehicles are expensive to cross, so the path goes round them
	var marks := []
	for u in units:
		if u is Sim.Tank and u != t and u.pos.distance_to(t.pos) < 70 and absf(u.vel) < 1 and u.wreck_t < 80:
			var a := Rect2i(floori(u.pos.x) - 3, floori(u.pos.y) - 3, 7, 7).intersection(map.tank.region)
			map.tank.fill_weight_scale_region(a, 14.0)
			marks.append(a)
	t.path = map.path(map.tank, t.pos, to)
	t.careful = 0.0
	for a in marks:
		map.tank.fill_weight_scale_region(a, 1.0)
	t.pi = 0
	t.stuck = 0


## Leaves a tight spot cell by cell: neighbouring free cells are always passable, so this cannot jam.
func _creep(t: Sim.Tank, to: Vector2) -> void:
	var a := map.free_cell(map.tank, t.pos)
	var z := map.free_cell(map.tank, to)
	if a == Vector2i.MAX or z == Vector2i.MAX:
		return
	var raw := map.tank.get_point_path(a, z, true)
	if raw.is_empty():
		return
	t.path = raw
	t.pi = 0
	t.careful = 5.0
	t.stuck = 0


# ------------------------------------------------------------------ main step

func step() -> void:
	if winner >= 0:
		return
	var dt := STEP
	time += dt
	tick += 1
	_shells(dt)
	for u in units:
		u.prev = u.pos
		u.hurt_t += dt
		if u is Sim.Tank:
			_tank(u, dt)
		elif not u.alive:
			continue
		elif u is Sim.Squad:
			_squad(u, dt)
		else:
			_building(u, dt)
	for s in smokes:
		s.t -= dt
	if tick % 10 == 0:
		smokes = smokes.filter(func(s): return s.t > 0)
		_vision()
		_points(.5)
		_economy(.5)
	if tick % 100 == 0:
		var keep: Array[Sim.Unit] = []
		for u in units:
			if u.alive or (u is Sim.Tank and u.wreck_t < 90):
				keep.append(u)
			elif u is Sim.Tank:
				ev.emit("wreck_gone", {"u": u})
		units = keep


func _smoke_between(a: Vector2, b: Vector2) -> bool:
	for s in smokes:
		if Geometry2D.get_closest_point_to_segment(s.p, a, b).distance_to(s.p) < s.r:
			return true
	return false


func sees(a: Vector2, b: Vector2) -> bool:
	return map.los(a, b) and (smokes.is_empty() or not _smoke_between(a, b))


func _vision() -> void:
	for t in units:
		if not t.alive:
			t.seen = true
			continue
		var s := false
		for u in units:
			if u.alive and u.side != t.side:
				var rr := 58.0
				if u.def:
					rr = u.def.sight
				if t.is_tank or t.is_building:
					rr += 14
				rr *= mul(u.side, "sight")
				if u is Sim.Building and not u.ready:
					rr = 10
				if t is Sim.Squad and t.def.stealth and t.reveal <= 0:
					rr = 22.0                # a hidden sniper is found only at close range
				if u.pos.distance_squared_to(t.pos) >= rr * rr:
					continue
				# a building does not block its own view
				var eye := u.pos + (t.pos - u.pos).limit_length(u.radius() + 1.5) if u is Sim.Building else u.pos
				if sees(eye, t.pos):
					s = true
					break
		if not s and sides[1 - t.side].recon_t > 0 and not (t.def and t.def.stealth):
			s = true
		if s:
			t.seen_t = 2.5
			t.seen = true
		else:
			t.seen_t -= .5
			t.seen = t.seen_t > 0 or (t is Sim.Building and t.seen and not t.bdef.armed())


func _points(dt: float) -> void:
	for p in points:
		p.count = [0, 0]
	for u in units:
		if not u.alive:
			continue
		if u is Sim.Squad:
			for p in points:
				if u.pos.distance_to(p.pos) < p.r + 14:
					for m in u.men:
						if m.pos.distance_to(p.pos) < p.r:
							p.count[u.side] += 1
		elif u is Sim.Tank:
			for p in points:
				if u.pos.distance_to(p.pos) < p.r:
					p.count[u.side] += 1
	for p in points:
		var a: int = p.count[0]
		var b: int = p.count[1]
		if a == 0 and b == 0:
			if p.owner < 0:
				p.prog = move_toward(p.prog, 0, .02 * dt)
			else:
				p.prog = move_toward(p.prog, -1.0 if p.owner == 0 else 1.0, .06 * dt)
			continue
		if a > 0 and b > 0 and absi(a - b) < 3:
			continue
		p.prog = clampf(p.prog + clampf((b - a) * .022, -.13, .13) * dt, -1, 1)
		var now := p.owner
		if p.prog <= -1:
			now = 0
		elif p.prog >= 1:
			now = 1
		elif p.owner == 0 and p.prog > 0 or p.owner == 1 and p.prog < 0:
			now = -1
		if now != p.owner:
			ev.emit("capture", {"p": p, "from": p.owner, "to": now})
			if now >= 0:
				sides[now].taken += 1
			p.owner = now


func income(side: int) -> Vector3:
	var n := 0
	for p in points:
		if p.owner == side:
			n += 1
	# upkeep: a large army eats its own reinforcements, so the weaker side can come back
	var v := Vector3(maxf(90, 385 + 16 * n - 4.2 * pop(side)), 28 + 7 * n, 38 + 7 * n)
	for u in units:
		if u.alive and u.side == side and u is Sim.Building and u.ready:
			v += u.bdef.income
	return v * sides[side].bonus * Vector3(mul(side, "inc_men"), mul(side, "inc_ammo"), mul(side, "inc_fuel"))


func _economy(dt: float) -> void:
	var own := [0, 0]
	for p in points:
		if p.owner >= 0:
			own[p.owner] += 1
	for i in 2:
		var s := sides[i]
		s.res = (s.res + income(i) * dt / 60.0).min(Vector3(1500, 500, 500))
		s.ability_cd = maxf(0, s.ability_cd - dt)
		s.ability_t = maxf(0, s.ability_t - dt)
		s.arty_cd = maxf(0, s.arty_cd - dt)
		s.recon_cd = maxf(0, s.recon_cd - dt)
		s.recon_t = maxf(0, s.recon_t - dt)
		s.screen_cd = maxf(0, s.screen_cd - dt)
		s.skill_cd = maxf(0, s.skill_cd - dt)
		s.skill_t = maxf(0, s.skill_t - dt)
		if s.buffs:
			for f in s.buffs:
				f.t -= dt
			if s.buffs.any(func(f): return f.t <= 0):
				s.buffs = s.buffs.filter(func(f): return f.t > 0)
				_mix(s)
		var df: int = own[1 - i] - own[i]
		if df > 0:
			s.tickets -= df * .17 * dt
		var hq := false
		for u in units:
			if u.alive and u.side == i and u is Sim.Building and u.bdef.kind == "hq" and u.ready:
				hq = true
		if hq:
			if s.hq_t >= 0:
				ev.emit("hq_saved", {"side": i})
			s.hq_t = -1
		elif s.hq_t < 0:
			s.hq_t = HQ_GRACE
			ev.emit("hq_lost", {"side": i})
		else:
			s.hq_t -= dt
			if s.hq_t <= 0:
				_win(1 - i, "hq")
		if s.tickets <= 0:
			s.tickets = 0
			_win(1 - i, "tickets")
	if goal:
		_goal(dt, own)


## Missions can be won earlier: hold out, keep the points, destroy the headquarters.
func _goal(dt: float, own: Array) -> void:
	var me: int = goal.side
	match goal.kind:
		"hold":
			goal_t += dt
			if goal_t >= goal.t:
				_win(me, "held")
		"take":
			goal_t = goal_t + dt if own[me] >= goal.n else maxf(0, goal_t - dt)
			if goal_t >= goal.t:
				_win(me, "taken")
		"point":
			for p in points:
				if p.id == goal.id and p.owner == me:
					goal_t += dt
			if goal_t >= goal.t:
				_win(me, "taken")
		"hq":
			if sides[1 - me].hq_t >= 0:
				_win(me, "hq")


func _win(side: int, why: String) -> void:
	if winner < 0:
		winner = side
		reason = why
		ev.emit("win", {"side": side, "why": why})


# ------------------------------------------------------------------ infantry

func _squad(s: Sim.Squad, dt: float) -> void:
	s.gren_cd = maxf(0, s.gren_cd - dt)
	s.smoke_cd = maxf(0, s.smoke_cd - dt)
	s.reveal = maxf(0, s.reveal - dt)
	if s.hurt_t > 1.2:
		s.sup = maxf(0, s.sup - (20 if s.led else 11) * dt)
	var brave := able(s.side, "ussr")
	if tick % 20 == s.uid % 20:
		_roles(s)
		if s.hurt_t > 6 and mul(s.side, "medkit") > 1:
			_heal(s, (mul(s.side, "medkit") - 1) * 10)
		if not s.alive:
			return
	if s.panic > 0:
		s.panic -= dt
		if s.panic <= 0 or brave:
			s.panic = 0
			order_stop(s)
	s.retarget -= dt
	if s.retarget <= 0:
		s.retarget = .45 + rng.randf() * .2
		_squad_think(s)
	var pinned := s.sup > 62 and not brave
	var c := Vector2.ZERO
	for m in s.men:
		m.prev = m.pos
		_man_step(s, m, dt, pinned)
		c += m.pos
	if s.men.size():
		s.pos = c / s.men.size()


## Once a second: officer nearby, medics at work, a rescued crew.
func _roles(s: Sim.Squad) -> void:
	s.led = false
	for u in units:
		if u is Sim.Squad and u.alive and u.side == s.side and u.def.role == "officer" and u.pos.distance_to(s.pos) < 24:
			s.led = true
			break
	if s.def.role == "medic" and s.panic <= 0:
		for u in units:
			if u is Sim.Squad and u.alive and u.side == s.side and u != s and u.pos.distance_to(s.pos) < 13:
				_heal(u, 9.0)
				# the wounded return to the ranks when nobody shoots at them
				if u.men.size() < u.def.men and u.hurt_t > 4 and u.def.role != "crew":
					u.refill += .34
					if u.refill >= 4:
						_reinforce(u, s.pos, 14)
	elif s.def.role == "crew" and s.pos.distance_to(_home(s.side)) < 15:
		sides[s.side].res.x = minf(1500, sides[s.side].res.x + 28 * s.men.size())
		s.alive = false
		ev.emit("saved", {"u": s})


func _heal(u: Sim.Squad, k: float) -> void:
	for m in u.men:
		m.hp = minf(100, m.hp + k)
	u.hp = u.strength()


## One new man with the weapon the squad lacks.
func _reinforce(u: Sim.Squad, from: Vector2, price: float) -> bool:
	if sides[u.side].res.x < price:
		return false
	u.refill = 0
	sides[u.side].res.x -= price
	var have := {}
	for m in u.men:
		have[m.weapon] = have.get(m.weapon, 0) + 1
	var k := u.def.men - 1
	for i in u.def.men:
		var wn: String = u.def.weapons[i % u.def.weapons.size()]
		if have.get(wn, 0) <= 0:
			k = i
			break
		have[wn] -= 1
	var m := _man(u.def, k, from, u.side)
	u.men.append(m)
	u.hp = u.strength()
	ev.emit("refill", {"u": u, "m": m})
	m.path = map.path(map.inf, m.pos, u.pos)
	m.moving = not m.path.is_empty()
	return true


func _squad_think(s: Sim.Squad) -> void:
	# somebody to shoot at?
	if s.foe and (not s.foe.alive or not s.foe.seen or s.foe.pos.distance_to(s.pos) > 105):
		s.foe = null
	if s.target and not s.target.alive:
		s.target = null
		if s.order == "attack":
			s.order = "stop"
			_send_squad(s, s.pos)
	var reach := 0.0
	var lob := false                # mortars need no line of sight
	var at := false
	for m in s.men:
		reach = maxf(reach, m.w.range)
		lob = lob or m.w.has("mortar")
		at = at or m.w.has("at")
	var best: Sim.Unit = null
	var bs := -1e9
	for u in units:
		if not u.alive or u.side == s.side or not u.seen:
			continue
		var dd := u.pos.distance_to(s.pos)
		if dd > reach + 6:
			continue
		var sc := -dd
		if u.is_tank:
			sc += 60 if at else -60
		elif u.is_building:
			sc -= 45
		if lob and dd < 20:
			sc -= 40
		if u == s.target:
			sc += 90
		if u == s.foe:
			sc += 8
		if sc > bs and (lob or sees(s.pos, u.pos)):
			bs = sc
			best = u
	s.foe = best
	for m in s.men:
		m.aim = null
		if best == null:
			continue
		m.aim = best
		if best is Sim.Squad:
			# prefer the man this soldier can really see
			var bd := 1e9
			for q in best.men:
				var dd: float = q.pos.distance_to(m.pos) + rng.randf() * 7
				if dd < bd:
					bd = dd
					m.aim_man = q
	# grenades are thrown without being told
	if best and s.gren_cd <= 0 and s.def.grenade > 0 and s.panic <= 0:
		var lim := 20.0 if best.is_tank else 17.0
		if best.pos.distance_to(s.pos) < lim and sides[s.side].res.y > 25 and rng.randf() < .4:
			order_grenade(s, best.pos)
	if s.panic > 0:
		return
	if s.throw != "" and s.pos.distance_to(s.throw_at) < (24.0 if s.throw == "grenade" else 30.0):
		order_throw(s, s.throw, s.throw_at)
		order_stop(s)
		s.throw = ""
	match s.order:
		"attack":
			if s.target:
				var dd := s.target.pos.distance_to(s.pos)
				var want := reach * .72
				if (s.target.is_tank or s.target.is_building) and not at and not lob:
					want = 16.0
				if dd > want + 3 or not lob and not sees(s.pos, s.target.pos):
					if s.goal.distance_to(s.target.pos) > want + 6 or not _moving(s):
						var to := s.target.pos + (s.pos - s.target.pos).normalized() * want * .85
						s.goal = to
						_send_squad(s, to)
				elif _moving(s) and dd < want:
					_send_squad(s, s.pos)
					s.goal = s.pos
		"advance":
			# stop and fight when contact is made, go on when it is over
			if best and (not best.is_tank or at) and best.pos.distance_to(s.pos) < reach * .8 and s.pos.distance_to(s.goal) > 9:
				if _moving(s):
					_send_squad(s, s.pos + (s.goal - s.pos).normalized() * 2.5, 6)
			elif not _moving(s) and s.pos.distance_to(s.goal) > 7:
				_send_squad(s, s.goal)
				if not _moving(s):
					s.order = "stop"
			elif not _moving(s) and s.pos.distance_to(s.goal) <= 7:
				s.order = "stop"
		"build":
			var b := s.site
			if b == null or not b.alive or b.ready:
				s.site = null
				while not s.queue.is_empty() and (not s.queue[0].alive or s.queue[0].ready):
					s.queue.pop_front()
				if s.queue.is_empty():
					s.order = "stop"
				else:
					order_site(s, s.queue.pop_front())
			elif not _moving(s) and _near(s, b) == 0:
				order_site(s, b)
		"retreat":
			if not _moving(s):
				s.order = "stop"
	# sappers mend what stands near when idle
	if s.def.engineer and s.order == "stop" and best == null:
		s.fix = null
		for u in units:
			if u.alive and u.side == s.side and (u.is_tank or (u is Sim.Building and u.ready)) and u.hp < u.max_hp - 1 and u.pos.distance_to(s.pos) < u.radius() + 8:
				s.fix = u
				break
	else:
		s.fix = null


func _moving(s: Sim.Squad) -> bool:
	for m in s.men:
		if m.moving:
			return true
	return false


func _near(s: Sim.Squad, b: Sim.Unit) -> int:
	var n := 0
	for m in s.men:
		if m.pos.distance_to(b.pos) < b.radius() + 6.5:
			n += 1
	return n


func _man_step(s: Sim.Squad, m: Sim.Man, dt: float, pinned: bool) -> void:
	if m.busy > 0:
		m.busy -= dt
		m.anim = "throw"
		return
	if m.moving:
		var sp: float = s.def.speed * mul(s.side, "inf_speed")
		var a := "run"
		if s.panic > 0 or s.order == "retreat":
			sp *= 1.15
		elif pinned:
			sp = .75
			a = "crawl"
		elif s.sup > 18 or s.foe != null and s.order != "move":
			sp *= .82
			a = "run_low"
		if m.w.get("heavy", false):
			sp *= .93
		var left := sp * dt
		while left > 0 and m.pi < m.path.size():
			var to := m.path[m.pi] - m.pos
			var l := to.length()
			if l > .02:
				m.yaw = rotate_toward(m.yaw, yaw_of(to), 9 * dt)
			if l <= left:
				m.pos = m.path[m.pi]
				m.pi += 1
				left -= l
			else:
				m.pos += to / l * left
				left = 0
		if m.pi >= m.path.size():
			m.moving = false
			m.cool = maxf(m.cool, .35)
		m.anim = a
		m.burst = 0
		# firing on the move only with light automatic weapons
		if a != "crawl" and s.panic <= 0 and not m.w.get("long", false):
			_fire(s, m, dt, .45, pinned)
		else:
			m.cool = maxf(0, m.cool - dt * .5)
		return
	# standing still
	if s.panic > 0:
		m.anim = "cower"
		return
	if s.order == "build" and s.site and s.site.alive and m.pos.distance_to(s.site.pos) < s.site.radius() + 6.5 or s.fix and s.fix.alive and m.pos.distance_to(s.fix.pos) < s.fix.radius() + 6:
		var t: Sim.Unit = s.site if s.order == "build" else s.fix
		m.yaw = rotate_toward(m.yaw, yaw_of(t.pos - m.pos), 5 * dt)
		m.anim = "dig"
		if t is Sim.Building and not t.ready:
			t.workers += 1
		else:
			t.hp = minf(t.max_hp, t.hp + (3.2 if t.is_tank else 5.0) * dt)
		return
	var cov := map.cover[map.idx(m.pos.x, m.pos.y)] != 0
	if pinned:
		m.stance = 2
	elif s.foe or s.sup > 12:
		m.stance = 1 if cov else (2 if m.w.get("heavy", false) or s.sup > 35 else 1)
	elif s.hurt_t > 6:
		m.stance = 1 if cov and m.look % 3 != 0 else 0
		if m.w.get("heavy", false) and m.look % 2 == 0:
			m.stance = 2
	var firing := _fire(s, m, dt, 1.0, pinned)
	if pinned and s.sup > 85 and m.look % 3 == 0:
		m.anim = "cower"
	elif m.stance == 2:
		m.anim = "prone_aim"
	elif m.stance == 1:
		m.anim = "kneel_aim" if firing or cov else "kneel"
	else:
		m.anim = "aim" if firing else "idle"


func _fire(s: Sim.Squad, m: Sim.Man, dt: float, k: float, pinned: bool) -> bool:
	m.cool -= dt
	var t := m.aim
	if t == null or not t.alive:
		m.burst = 0
		return false
	var at := t.pos
	if t is Sim.Squad:
		if m.aim_man == null or m.aim_man.hp <= 0:
			if t.men.is_empty():
				return false
			m.aim_man = t.men[rng.randi() % t.men.size()]
		at = m.aim_man.pos
	var v := at - m.pos
	var dd := v.length()
	if dd > m.w.range or dd < m.w.get("min", 0.0):
		return false
	if not m.moving:
		m.yaw = rotate_toward(m.yaw, yaw_of(v), 6 * dt)
	if m.w.has("mortar") or m.w.has("at"):
		return _heavy_weapon(s, m, t, at, dd)
	if t.is_tank and not m.w.get("heavy", false) or t.is_building:
		if t.is_tank or m.w.get("snd", "") == "smg":
			return true
	if m.burst > 0:
		m.burst_t -= dt
		while m.burst > 0 and m.burst_t <= 0:
			m.burst_t += m.w.gap
			m.burst -= 1
			_round(s, m.pos, m.w, t, m.aim_man, at, dd, k * (1.0 - s.sup * .0055) * (1.12 if s.led else 1.0) * mul(s.side, "inf_acc"), m)
		return true
	if m.cool <= 0 and absf(angle_difference(m.yaw, yaw_of(v))) < .35 and not (pinned and rng.randf() < .97):
		if not sees(m.pos, at):
			m.cool = .5
			return false
		m.cool = m.w.cycle * rng.randf_range(.85, 1.25) + m.w.gap * m.w.burst
		m.burst = int(m.w.burst) - 1
		m.burst_t = m.w.gap
		_round(s, m.pos, m.w, t, m.aim_man, at, dd, k * (1.0 - s.sup * .0055) * (1.12 if s.led else 1.0) * mul(s.side, "inf_acc"), m)
	return true


## Mortars and anti-tank weapons: one slow shot, a real projectile.
func _heavy_weapon(s: Sim.Squad, m: Sim.Man, t: Sim.Unit, at: Vector2, dd: float) -> bool:
	var w := m.w
	if w.has("at") and t is Sim.Squad:
		return false
	if m.cool > 0 or absf(angle_difference(m.yaw, yaw_of(at - m.pos))) > .3 or s.sup > 62:
		return true
	if w.has("at") and not sees(m.pos, at):
		m.cool = .5
		return false
	m.cool = w.cycle * rng.randf_range(.9, 1.15)
	s.reveal = 5.0
	stats.shots += 1
	if w.has("mortar"):
		var fl := 1.7 + dd / 65.0
		var q := at + Vector2(rng.randfn(0, 1), rng.randfn(0, 1)) * (1.3 + dd * .028)
		shells.append({"t": fl, "kind": "mortar", "from": m.pos, "at": q, "side": s.side, "by": s, "dmg": w.dmg * mul(s.side, "mortar"), "r": w.mortar, "pen": 20.0})
		ev.emit("mortar", {"by": s, "m": m, "at": q, "t": fl, "w": w})
		return true
	var fl := dd / float(w.v)
	var hit: bool = rng.randf() < w.acc * (1.1 - .45 * dd / w.range) * (.75 if t is Sim.Tank and absf(t.vel) > 3 else 1.0) * (1.0 - s.sup * .005)
	if not hit:
		at += (at - m.pos).normalized() * rng.randf_range(1, 6) + Vector2(rng.randfn(0, 1.6), rng.randfn(0, 1.6))
	elif t.is_building:
		at -= (at - m.pos).normalized() * t.radius() * .8
	shells.append({"t": fl, "kind": "tank", "from": m.pos, "at": at, "side": s.side, "by": s, "target": t, "hit": hit, "dist": dd, "dmg": w.dmg, "pen": w.at * mul(s.side, "at_pen"), "solid": w.v > 200})
	ev.emit("rocket", {"by": s, "m": m, "at": at, "t": fl, "w": w, "target": t, "hit": hit})
	return true


## One bullet. Works for soldiers, tank machine guns and bunkers.
func _round(by: Sim.Unit, from: Vector2, w: Dictionary, t: Sim.Unit, man: Sim.Man, at: Vector2, dd: float, k: float, shooter: Variant) -> void:
	stats.shots += 1
	var hit := false
	if by is Sim.Squad:
		by.reveal = 3.0
	if t is Sim.Squad:
		var p: float = w.acc * clampf(1.18 - dd / w.range * .85, .25, 1.0) * k
		var c := map.cover_mul(man.pos, from)
		if able(t.side, "germany") and not man.moving:
			c *= .6
		p *= c * mul(t.side, "hidden")
		p *= .5 if t.panic > 0 or t.order == "retreat" else .62 if man.stance == 2 and not man.moving else (.85 if man.stance == 1 or man.moving else 1.0)
		hit = rng.randf() < p
		t.sup = minf(100, t.sup + w.sup * (1.0 if hit else .55) * (.6 if c < .7 else 1.0) * (.35 if able(t.side, "ussr") else 1.0) * mul(t.side, "inf_sup"))
		t.hurt_t = minf(t.hurt_t, .6)
		if hit:
			_hurt_man(t, man, w.dmg * rng.randf_range(.75, 1.25) * mul(by.side, "inf_dmg"), by, false)
	elif t.is_building:
		hit = true
		_hurt(t, w.dmg * .035, by)
	else:
		hit = rng.randf() < .5
	ev.emit("shot", {"by": by, "m": shooter, "from": from, "at": at, "hit": hit, "w": w, "t": t})


func _hurt_man(s: Sim.Squad, m: Sim.Man, dmg: float, by: Sim.Unit, blast: bool) -> void:
	if m.hp <= 0:
		return
	m.hp -= dmg * mul(s.side, "inf_hurt")
	s.hurt_t = 0
	if m.hp <= 0:
		var i := s.men.find(m)
		if i < 0:
			return
		s.men.remove_at(i)
		sides[s.side].lost_men += 1
		sides[s.side].tickets -= .7
		if by:
			by.kills += 1
			sides[by.side].killed += 1
		ev.emit("man_died", {"u": s, "m": m, "blast": blast, "from": by.pos if by else m.pos})
		s.sup = minf(100, s.sup + 14)
		if s.men.is_empty():
			s.alive = false
			ev.emit("died", {"u": s})
			return
		if s.sup > 88 and s.men.size() * 2 <= s.def.men and not able(s.side, "ussr") and not s.led and s.panic <= 0:
			s.panic = 7.0
			ev.emit("panic", {"u": s})
			var home := _home(s.side)
			_send_squad(s, s.pos + (home - s.pos).normalized() * 30)
	s.hp = s.strength()


func _home(side: int) -> Vector2:
	for u in units:
		if u.alive and u.side == side and u is Sim.Building and u.bdef.kind == "hq":
			return u.rally
	var b: Dictionary = map.info.bases[BASES[side]]
	return Vector2(b.spawn[0], b.spawn[1])


func home(side: int) -> Vector2:
	return _home(side)


# ------------------------------------------------------------------ damage

func _hurt(u: Sim.Unit, dmg: float, by: Sim.Unit) -> void:
	if not u.alive:
		return
	u.hp -= dmg * (mul(u.side, "bld_hurt") if u.is_building else 1.0)
	u.hurt_t = 0
	if u.hp > 0:
		return
	u.hp = 0
	u.alive = false
	if by:
		by.kills += 1
		sides[by.side].killed += 1
	if u is Sim.Tank:
		sides[u.side].lost_tanks += 1
		sides[u.side].tickets -= 9
		u.vel = 0
		u.path = PackedVector2Array()
		ev.emit("died", {"u": u})
		smokes.append({"p": u.pos, "r": 2.6, "t": 40.0})
		_bail_out(u)
	elif u is Sim.Building:
		map.remove_prop(u.prop)
		if u.ready:
			sides[u.side].tickets -= 12
		ev.emit("died", {"u": u})
		smokes.append({"p": u.pos, "r": u.radius() + 1.5, "t": 8.0})
		if u.ready and u.bdef.kind == "ammo":
			_blast(u.pos, 13, 320, 70, null, u.side, "big")
		elif u.ready and u.bdef.kind == "fuel":
			_blast(u.pos, 8, 130, 20, null, u.side, "big")


## Part of the crew gets out of a knocked-out vehicle and runs home.
func _bail_out(t: Sim.Tank) -> void:
	var d: UnitDef = Defs.units.get(PRE[names[t.side]] + "_inf_10")
	if d == null or rng.randf() > .7:
		return
	var s: Sim.Squad = spawn(t.side, d, t.pos - fwd(t.yaw) * 3.5)
	while s.men.size() > 1 and rng.randf() < .4:
		var m: Sim.Man = s.men.pop_back()
		ev.emit("man_gone", {"m": m})
	s.hp = s.strength()
	order_move(s, _home(t.side), "retreat")


func _blast(at: Vector2, r: float, dmg: float, pen: float, by: Sim.Unit, side: int, kind: String, skip: Sim.Unit = null) -> void:
	ev.emit("blast", {"at": at, "r": r, "kind": kind})
	for u in units:
		if not u.alive or u == skip:
			continue
		var dd := u.pos.distance_to(at)
		if dd > r + 12:
			continue
		if u is Sim.Squad:
			if dd < r + 6 and u.side != side:
				u.sup = minf(100, u.sup + 34 * clampf(1.4 - dd / (r + 6), 0, 1) * (.35 if able(u.side, "ussr") else 1.0) * mul(u.side, "inf_sup"))
				u.hurt_t = minf(u.hurt_t, .3)
			for m: Sim.Man in u.men.duplicate():
				var q := m.pos.distance_to(at)
				if q < r:
					var c := map.cover_mul(m.pos, at) if q > 1.5 else 1.0
					var f := .3 if u.side == side else 1.0
					_hurt_man(u, m, dmg * pow(1 - q / r, .8) * c * f * (.75 if m.stance == 2 else 1.0) * rng.randf_range(.6, 1.2), by, true)
		elif u.is_tank:
			if dd < r * .55 + 1.5 and u.side != side:
				var rear: float = u.def.armor.z
				_hurt(u, dmg * (.9 if pen > rear * .7 else .22) * clampf(1.25 - dd / (r * .55 + 1.5), .2, 1), by)
		elif u.side != side and dd < r + u.radius():
			_hurt(u, dmg * .8 * clampf(1.3 - dd / (r + u.radius()), .15, 1), by)
	# light props fly apart
	for p in map.props:
		if p.crush and not p.dead and Vector2(p.x, p.z).distance_to(at) < r * .32 and kind != "small":
			_crush(p, at)


func _crush(p: Dictionary, from: Vector2) -> void:
	map.remove_prop(p)
	ev.emit("crush", {"p": p, "from": from})


func _shells(dt: float) -> void:
	var done := false
	for s in shells:
		s.t -= dt
		if s.has("delay") and not s.shown:
			s.delay -= dt
			if s.delay <= 0:
				s.shown = true
				ev.emit("lob", s)
		if s.t <= 0:
			done = true
			match s.kind:
				"tank":
					_impact(s)
				"smoke":
					var last: float = s.get("last", 22.0)
					smokes.append({"p": s.at, "r": s.get("r", 6.0), "t": last})
					ev.emit("smoke", {"at": s.at, "t": last})
				"grenade":
					_blast(s.at, s.r, s.dmg, s.pen, s.by, s.side, "grenade")
				"arty":
					_blast(s.at, s.r, s.dmg, s.pen, null, s.side, "arty")
				"mortar":
					_blast(s.at, s.r, s.dmg, s.pen, s.by, s.side, "mortar")
	if done:
		shells = shells.filter(func(s): return s.t > 0)


func _impact(s: Dictionary) -> void:
	var t: Sim.Unit = s.target
	var by: Sim.Unit = s.by
	if s.hit and t is Sim.Tank and t.alive:
		var rel := absf(angle_difference(t.yaw, yaw_of(s.from - t.pos)))
		var ar: Vector3 = t.def.armor * mul(t.side, "tank_armor")
		var a := ar.x
		if rel > 2.36:
			a = ar.z
		elif rel > .87:
			a = ar.y
		else:
			a = ar.x / maxf(.8, cos(rel) * .25 + .75)
		var pen: float = s.pen * rng.randf_range(.88, 1.14) * (1.08 - .2 * s.dist / 80.0)
		if pen > a:
			stats.pens += 1
			ev.emit("pen", {"t": t, "from": s.from, "by": by})
			_hurt(t, s.dmg * rng.randf_range(.88, 1.12), by)
		else:
			stats.bounces += 1
			ev.emit("bounce", {"t": t, "from": s.from, "by": by})
			_hurt(t, s.dmg * .07, by)
	elif s.hit and t is Sim.Building and t.alive:
		_blast(s.at, 2.6, s.dmg * .3, 10, by, by.side, "shell", t)
		_hurt(t, s.dmg * 1.15, by)
	elif s.get("solid", false):
		ev.emit("blast", {"at": s.at, "r": .6, "kind": "small"})
	else:
		_blast(s.at, blast_r(s.dmg), s.dmg * .85, 25, by, by.side, "shell")


static func blast_r(dmg: float) -> float:
	return 1.7 if dmg < 60 else 2.9 if dmg < 110 else 3.9 if dmg < 200 else 4.6 if dmg < 300 else 6.2


## A shell from a tank or a gun position. Returns nothing: everything goes through events.
func _shell(by: Sim.Unit, foe: Sim.Unit, d: Resource, moving: bool) -> void:
	var dd := by.pos.distance_to(foe.pos)
	var p: float = (.96 - .34 * dd / d.gun_range) * d.accuracy * (minf(1, .55 * mul(by.side, "tank_move")) if moving else 1.0) * mul(foe.side, "hidden") * mul(by.side, "tank_acc")
	if foe is Sim.Tank and absf(foe.vel) > 3:
		p *= .8
	var hit: bool = rng.randf() < p
	var at := foe.pos
	if foe is Sim.Squad:
		hit = false
		if not foe.men.is_empty():
			at = foe.men[rng.randi() % foe.men.size()].pos
		at += Vector2(rng.randfn(0, 1), rng.randfn(0, 1)) * (1.0 + dd * .022)
	elif not hit:
		at += (at - by.pos).normalized() * rng.randf_range(1, 7) + Vector2(rng.randfn(0, 2), rng.randfn(0, 2))
	elif foe.is_building:
		at -= (at - by.pos).normalized() * foe.radius() * .8
	shells.append({"t": dd / SHELL_V, "kind": "tank", "from": by.pos, "at": at, "side": by.side, "by": by, "target": foe, "hit": hit, "dist": dd, "dmg": d.damage * mul(by.side, "tank_dmg"), "pen": d.pen * mul(by.side, "tank_pen")})
	ev.emit("cannon", {"u": by, "at": at, "t": dd / SHELL_V, "target": foe, "hit": hit})


# ------------------------------------------------------------------ tanks

func _tank(t: Sim.Tank, dt: float) -> void:
	t.prev_yaw = t.yaw
	t.prev_turret = t.turret
	if not t.alive:
		t.wreck_t += dt
		t.vel = 0
		return
	t.gun_cd = maxf(0, t.gun_cd - dt)
	t.retarget -= dt
	if t.retarget <= 0:
		t.retarget = .5
		_tank_think(t)
	_tank_drive(t, dt)
	_tank_gun(t, dt)


func _tank_think(t: Sim.Tank) -> void:
	if t.target and not t.target.alive:
		t.target = null
		if t.order == "attack":
			t.order = "stop"
			t.path = PackedVector2Array()
	var best: Sim.Unit = null
	var bs := -1e9
	var mg: Sim.Unit = null
	var ms := 52.0
	for u in units:
		if not u.alive or u.side == t.side or not u.seen:
			continue
		var dd := u.pos.distance_to(t.pos)
		if dd > t.def.gun_range + (u.radius() if u.is_building else 0.0):
			continue
		var ok := sees(t.pos, u.pos)
		if u is Sim.Squad and dd < ms and ok:
			ms = dd
			mg = u
		var sc := -dd * .6
		if u.is_tank:
			sc += 55
		elif u.is_building:
			sc += 25 if u.bdef.armed() else 0
		else:
			sc += 12
		if u == t.foe:
			sc += 10
		if u == t.target:
			sc += 200
		if ok and sc > bs:
			bs = sc
			best = u
	t.foe = best
	t.mg_foe = mg
	match t.order:
		"attack":
			if t.target:
				var dd := t.target.pos.distance_to(t.pos)
				if dd > t.def.gun_range * .8 or not sees(t.pos, t.target.pos):
					if t.path.is_empty() or t.goal.distance_to(t.target.pos) > 12:
						t.goal = t.target.pos
						_send_tank(t, t.goal)
				else:
					t.path = PackedVector2Array()
		"advance":
			if best and (best.is_tank or best.is_building and best.bdef.armed()) and t.pos.distance_to(t.goal) > 8:
				t.path = PackedVector2Array()        # halt and fight it out
			elif t.path.is_empty() and t.pos.distance_to(t.goal) > 6:
				_send_tank(t, t.goal)
				if t.path.is_empty():
					t.order = "stop"
			elif t.path.is_empty():
				t.order = "stop"
		"move", "retreat":
			if t.path.is_empty():
				t.order = "stop"


func _tank_drive(t: Sim.Tank, dt: float) -> void:
	var want := 0.0
	var turn := 0.0
	var tr := deg_to_rad(t.def.turn_speed)
	if t.pi < t.path.size():
		var to := t.path[t.pi] - t.pos
		var last := t.pi == t.path.size() - 1
		# a corner may only be cut when the short way is really free
		var near := 1.6 if last else (.35 if t.careful > 0 else 3.2)
		if not last and t.careful <= 0 and to.length() < near and to.length() > .45 and not map.clear(map.tank, t.pos, t.path[t.pi + 1]):
			near = .45
		if to.length() < near:
			t.pi += 1
			if t.pi >= t.path.size():
				t.path = PackedVector2Array()
				t.pi = 0
				if t.order == "advance" or t.order == "move":
					t.order = "stop"
		else:
			var df := angle_difference(t.yaw, yaw_of(to))
			var back := absf(df) > 2.2 and to.length() < 16 and t.path.size() - t.pi <= 2
			if back:
				df = angle_difference(t.yaw + PI, yaw_of(to))
			turn = clampf(df * 4, -tr, tr)
			var cut := clampf(1.25 - absf(df) * 1.5, 0, 1)
			want = t.def.speed * mul(t.side, "tank_speed") * cut * (-.45 if back else 1.0)
			if last:
				want *= clampf(to.length() / 7, .3, 1)
			elif t.careful > 0:
				want = clampf(want, -2.5, 2.5) if absf(df) < .12 else 0.0
			elif near < 1:
				want *= clampf(to.length() / 5, .3, 1)
	elif t.order == "stop" or t.path.is_empty():
		var f := t.face
		if t.foe and (t.foe.is_tank or t.def.arc > 0):
			f = yaw_of(t.foe.pos - t.pos)          # turn the front plate to the threat
		if not is_nan(f):
			var df := angle_difference(t.yaw, f)
			if absf(df) > .05:
				turn = clampf(df * 3, -tr, tr) * .7
			elif not is_nan(t.face):
				t.face = NAN
	t.careful = maxf(0, t.careful - dt)
	# do not ram friends
	var dir := fwd(t.yaw) * signf(want if want != 0 else 1.0)
	for o in units:
		if o is Sim.Tank and o != t:
			var v: Vector2 = o.pos - t.pos
			var l := v.length()
			if l < 9 and absf(want) > 0 and v.normalized().dot(dir) > .75 and o.alive:
				if t.stuck < 1.2:
					if absf(o.vel) > .5 or o.uid < t.uid:
						want *= clampf((l - 5.5) / 3, 0, 1)
				elif o.side == t.side and o.path.is_empty():
					_give_way(o, t)
			# side by side they slide past each other; a jammed one slips through
			var gap := 5.0 if t.stuck < 1.2 else 3.2
			if l < gap and l > .01 and o.wreck_t < 80:
				var push := v / l * (gap - l) * .5
				var np := t.pos - push * minf(1, dt * 5)
				if not map.tank.is_point_solid(Vector2i(floori(np.x), floori(np.y))):
					t.pos = np
	t.vel = move_toward(t.vel, want, (4.5 if absf(want) > absf(t.vel) else 9.0) * dt)
	t.turning = turn
	t.yaw = wrapf(t.yaw + turn * dt, -PI, PI)
	if absf(t.vel) > .02:
		var np := t.pos + fwd(t.yaw) * t.vel * dt
		if map.tank.is_point_solid(Vector2i(floori(np.x), floori(np.y))) and not map.tank.is_point_solid(Vector2i(floori(t.pos.x), floori(t.pos.y))):
			# scrape along the wall instead of stopping dead
			var sx := Vector2(np.x, t.pos.y)
			var sy := Vector2(t.pos.x, np.y)
			if absf(np.x - t.pos.x) < absf(np.y - t.pos.y):
				var q := sx
				sx = sy
				sy = q
			for q: Vector2 in [sx, sy]:
				if not map.tank.is_point_solid(Vector2i(floori(q.x), floori(q.y))):
					t.dist += t.pos.distance_to(q) * signf(t.vel)
					t.pos = q
					break
			t.vel *= .92
			t.stuck += dt * 1.5
		else:
			t.pos = np
			t.dist += t.vel * dt
	if not t.path.is_empty() and absf(t.vel) < .6 and absf(turn) < .25:
		t.stuck += dt
		if t.stuck > 2.0:
			_creep(t, t.goal if t.order != "attack" or t.target == null else t.target.pos)
	elif absf(t.vel) > 1:
		t.stuck = maxf(0, t.stuck - dt)
	# run over light things and enemy infantry
	if tick % 4 == t.uid % 4 and absf(t.vel) > .8:
		for p in map.props:
			if p.crush and not p.dead and absf(p.x - t.pos.x) < 3.2 and absf(p.z - t.pos.y) < 3.2:
				var along := Vector2(cos(p.yaw), -sin(p.yaw)) * (1.6 if p.k in ["sandbags", "wire"] else 0.0)
				for o: float in [0.0, -1.0, 1.0]:
					var l := (Vector2(p.x, p.z) + along * o - t.pos).rotated(t.yaw)
					if absf(l.x) < 1.9 and absf(l.y) < 3.1:
						_crush(p, t.pos)
						break
		for u in units:
			if u is Sim.Squad and u.alive and u.pos.distance_to(t.pos) < 12:
				for m: Sim.Man in u.men.duplicate():
					var l := (m.pos - t.pos).rotated(t.yaw)
					if absf(l.x) < 1.5 and absf(l.y) < 2.8:
						if u.side != t.side:
							_hurt_man(u, m, 70, t, false)
						else:
							var np := m.pos + fwd(t.yaw).orthogonal() * (1.2 if fwd(t.yaw).orthogonal().dot(m.pos - t.pos) > 0 else -1.2)
							if not map.inf.is_point_solid(Vector2i(floori(np.x), floori(np.y))):
								m.pos = np


## An idle friend in the way moves aside.
func _give_way(o: Sim.Tank, t: Sim.Tank) -> void:
	var d := fwd(t.yaw)
	var side := d.orthogonal() * (1.0 if d.orthogonal().dot(o.pos - t.pos) > 0 else -1.0)
	for q: Vector2 in [side, -side, d * 1.6]:
		var to := o.pos + q * 7
		if not map.tank.is_point_solid(Vector2i(floori(to.x), floori(to.y))) and map.clear(map.tank, o.pos, to):
			o.order = "move"
			o.goal = to
			_send_tank(o, to)
			return


func _tank_gun(t: Sim.Tank, dt: float) -> void:
	var f := t.foe
	var want := 0.0
	if f == null and t.mg_foe:
		f = t.mg_foe
	if f and f.alive:
		want = angle_difference(t.yaw, yaw_of(f.pos - t.pos))
	var ts := deg_to_rad(t.def.turret_speed) * (1.0 if f else .5)
	var arc := deg_to_rad(t.def.arc)
	# assault guns lay the barrel only within a narrow sector, the rest is done by the hull
	t.turret = wrapf(rotate_toward(t.turret, clampf(want, -arc, arc) if arc > 0 and not t.def.hull_gun else want, ts * dt), -PI, PI)
	if f == null or not f.alive:
		return
	var off := absf(angle_difference(t.turret, want)) if not t.def.hull_gun else maxf(0, absf(want) - arc)
	if t.foe and t.foe.alive and t.gun_cd <= 0 and off < .03 and sees(t.pos, t.foe.pos):
		if t.pos.distance_to(t.foe.pos) <= t.def.gun_range + (t.foe.radius() if t.foe.is_building else 0.0):
			t.gun_cd = t.def.reload * mul(t.side, "tank_reload") * rng.randf_range(.95, 1.08)
			_shell(t, t.foe, t.def, absf(t.vel) > 1.5)
	# coaxial machine gun
	var g := t.mg_foe
	t.mg_cd -= dt
	if g is Sim.Squad and g.alive and not g.men.is_empty() and absf(angle_difference(t.yaw + t.turret, yaw_of(g.pos - t.pos))) < (.22 if arc == 0 else .55):
		var w: Dictionary = Defs.weapons.tank_mg
		if t.mg_burst > 0:
			t.mg_t -= dt
			while t.mg_burst > 0 and t.mg_t <= 0 and not g.men.is_empty():
				t.mg_t += w.gap
				t.mg_burst -= 1
				var m: Sim.Man = g.men[rng.randi() % g.men.size()]
				_round(t, t.pos, w, g, m, m.pos, m.pos.distance_to(t.pos), .8 if absf(t.vel) > 1.5 else 1.0, null)
		elif t.mg_cd <= 0 and sees(t.pos, g.pos):
			t.mg_cd = w.cycle * rng.randf_range(.8, 1.3)
			t.mg_burst = int(w.burst)
			t.mg_t = 0


# ------------------------------------------------------------------ buildings

func _building(b: Sim.Building, dt: float) -> void:
	if not b.ready:
		if b.workers > 0:
			var k := (.55 + .15 * b.workers) * dt / b.bdef.build_time * mul(b.side, "build")
			b.progress = minf(1, b.progress + k)
			b.hp = minf(b.max_hp, b.hp + b.max_hp * .9 * k)
			if b.progress >= 1:
				b.ready = true
				sides[b.side].built += 1
				ev.emit("built", {"u": b})
		b.workers = 0
		return
	if not b.queue.is_empty():
		var d: UnitDef = b.queue[0]
		b.train_t += dt * mul(b.side, "train")
		if b.train_t >= d.train_time:
			b.train_t = 0
			b.queue.pop_front()
			var exit := b.pos + fwd(b.yaw) * (b.bdef.half.y + 3.5)
			var u := spawn(b.side, d, exit)
			order_move(u, b.rally + Vector2(rng.randf_range(-3, 3), rng.randf_range(-5, 5)), "move")
			ev.emit("trained", {"u": u})
	if tick % 20 == b.uid % 20:
		if b.bdef.kind in ["hq", "barracks"]:
			for u in units:
				if u is Sim.Squad and u.alive and u.side == b.side and u.pos.distance_to(b.pos) < 20 and u.hurt_t > 3 and u.def.role != "crew":
					_heal(u, 12)
					if u.men.size() < u.def.men:
						u.refill += 1
						if u.refill >= 4:
							_reinforce(u, b.pos + fwd(b.yaw) * (b.bdef.half.y + 2), 22)
		elif b.bdef.kind == "hospital":
			for u in units:
				if u is Sim.Squad and u.alive and u.side == b.side and u.pos.distance_to(b.pos) < 25:
					_heal(u, 14)
		elif b.bdef.kind == "shop":
			for u in units:
				if u.is_tank and u.alive and u.side == b.side and u.pos.distance_to(b.pos) < 17 and u.hp < u.max_hp:
					u.hp = minf(u.max_hp, u.hp + 14)
	if b.bdef.kind == "bunker":
		_bunker(b, dt)
	elif b.bdef.damage > 0:
		_gun_site(b, dt)


## Guns in pits: 120 degrees for the field gun, a full circle for flak.
func _gun_site(b: Sim.Building, dt: float) -> void:
	var d := b.bdef
	b.prev_turret = b.turret
	b.cool = maxf(0, b.cool - dt)
	b.retarget -= dt
	if b.retarget <= 0:
		b.retarget = .5
		b.foe = null
		var bs := -1e9
		for u in units:
			if not u.alive or u.side == b.side or not u.seen:
				continue
			var v: Vector2 = u.pos - b.pos
			var dd := v.length()
			if dd > d.gun_range or absf(angle_difference(b.yaw, yaw_of(v))) > deg_to_rad(d.arc) or not sees(b.pos + v.limit_length(b.radius() + 1.5), u.pos):
				continue
			var sc := -dd * .6
			if u is Sim.Tank:
				sc += 60 if d.pen >= u.def.armor.y else 10
			elif u.is_building:
				sc -= 30
			if sc > bs:
				bs = sc
				b.foe = u
	var want := 0.0
	if b.foe and b.foe.alive:
		want = angle_difference(b.yaw, yaw_of(b.foe.pos - b.pos))
	b.turret = wrapf(rotate_toward(b.turret, want, deg_to_rad(38) * dt), -PI, PI)
	if b.foe and b.foe.alive and b.cool <= 0 and absf(angle_difference(b.turret, want)) < .04:
		b.burst += 1
		b.cool = d.reload * mul(b.side, "bld_reload") * rng.randf_range(.95, 1.08)
		if d.clip > 0 and b.burst % d.clip == 0:
			b.cool = 2.6
		_shell(b, b.foe, d, false)


func _bunker(b: Sim.Building, dt: float) -> void:
	b.retarget -= dt
	var w: Dictionary = Defs.weapons["bunker_" + PRE[names[b.side]]]
	if b.retarget <= 0:
		b.retarget = .5
		b.foe = null
		var bd: float = w.range
		for u in units:
			if u is Sim.Squad and u.alive and u.side != b.side and u.seen:
				var v: Vector2 = u.pos - b.pos
				if v.length() < bd and absf(angle_difference(b.yaw, yaw_of(v))) < 1.05 and sees(b.pos + fwd(b.yaw) * 4, u.pos):
					bd = v.length()
					b.foe = u
	b.cool -= dt
	var g := b.foe
	if g is Sim.Squad and g.alive and not g.men.is_empty():
		if b.burst > 0:
			b.burst_t -= dt
			while b.burst > 0 and b.burst_t <= 0 and not g.men.is_empty():
				b.burst_t += w.gap
				b.burst -= 1
				var m: Sim.Man = g.men[rng.randi() % g.men.size()]
				_round(b, b.pos + fwd(b.yaw) * 3, w, g, m, m.pos, m.pos.distance_to(b.pos), 1, null)
		elif b.cool <= 0:
			b.cool = w.cycle
			b.burst = int(w.burst)
			b.burst_t = 0
