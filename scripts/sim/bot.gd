class_name Bot
extends RefCounted
## Opponent. Uses exactly the same orders as the player.
## level: 0 easy, 1 normal, 2 hard

var b: Battle
var side: int
var level: int
var t := 0.0
var plan := ["ammo", "shop", "bunker", "barracks", "fuel", "comms", "gun", "bunker", "hospital", "bunker", "aa"]
var spots: Array = []
var guards: Array = []
var wait := 0.0
var next: UnitDef                # vehicle the bot is saving for
var like := {}                  # tank uid -> favourite point, by chance
var job := {}                   # uid -> point index


func _init(battle: Battle, s: int, lvl := 1) -> void:
	b = battle
	side = s
	level = lvl
	var base: Dictionary = b.map.info.bases[Battle.BASES[s]]
	for q in base.build:
		spots.append(Vector2(q[0], q[1]))
	guards = base.guard.duplicate()
	b.sides[s].bonus = [.75, 1.0, 1.25][lvl]


func step(dt: float) -> void:
	t -= dt
	if t > 0:
		return
	t = [3.2, 1.6, .9][level] * b.rng.randf_range(.8, 1.2)
	var inf := []
	var tanks := []
	var sap := []
	var count := {}
	for u in b.units:
		if not u.alive or u.side != side:
			continue
		if u is Sim.Tank:
			tanks.append(u)
		elif u is Sim.Squad and u.def.role == "crew":
			if u.order != "retreat":
				b.order_move(u, b.home(side), "retreat")
		elif u is Sim.Squad:
			(sap if u.def.engineer else inf).append(u)
		else:
			count[u.bdef.kind] = count.get(u.bdef.kind, 0) + 1
	_build(sap, count)
	_train(inf, tanks, sap, count)
	_infantry(inf)
	_tanks(tanks, sap)
	_powers()


func _build(sap: Array, count: Dictionary) -> void:
	var hq: int = count.get("hq", 0)
	var want := []                 # what is missing, in the order of the plan
	if hq == 0:
		want.append("hq")
	else:
		var need := {}
		for k: String in plan:
			need[k] = need.get(k, 0) + 1
			if count.get(k, 0) < need[k] and not want.has(k) and (b.sides[side].allow.is_empty() or b.sides[side].allow.has(k)):
				want.append(k)
	# unfinished work first
	for s: Sim.Squad in sap:
		if s.order == "build":
			continue
		for u in b.units:
			if u is Sim.Building and u.alive and u.side == side and not u.ready:
				b.order_site(s, u)
				break
	if want.is_empty() or sap.is_empty():
		return
	var free := sap.filter(func(s): return s.order != "build" and s.panic <= 0)
	if free.is_empty():
		return
	for k in want:
		if not b.afford(side, b.price(side, Defs.building(b.names[side], k))) or _site(k, free):
			return                      # saves for it or builds it; with no room for it, the next one


## Finds a place and sends the sappers there. False: there is no room now.
func _site(want: String, free: Array) -> bool:
	var bd := Defs.building(b.names[side], want)
	if want in ["bunker", "gun"]:
		for g in guards:
			var at := Vector2(g[0], g[1])
			if b.can_place(side, bd, at, deg_to_rad(g[2])):
				b.order_build(side, free, bd, at, deg_to_rad(g[2]))
				return true
		# otherwise cover the point that is ours
		for p in b.points:
			if p.owner == side:
				for i in 10:
					var at: Vector2 = p.pos + Vector2(signf(b.home(side).x) * b.rng.randf_range(4, 18), b.rng.randf_range(-15, 15))
					var yaw := b.side_yaw(side)
					if b.can_place(side, bd, at, yaw):
						b.order_build(side, free, bd, at, yaw)
						return true
		return false
	var list := spots.duplicate()
	if want == "hq":
		var h: Array = b.map.info.bases[Battle.BASES[side]].hq
		list.push_front(Vector2(h[0], h[1]))
	for i in 12:
		var c := b.home(side)
		list.append(c + Vector2(b.rng.randf_range(-22, 22), b.rng.randf_range(-40, 40)))
	for at in list:
		if b.can_place(side, bd, at, b.side_yaw(side)):
			b.order_build(side, free, bd, at, b.side_yaw(side))
			return true
	return false


func _train(inf: Array, tanks: Array, sap: Array, count: Dictionary) -> void:
	var pre: String = Battle.PRE[b.names[side]] + "_inf_"
	var u := Defs.units
	var res := b.sides[side].res
	if sap.is_empty():
		b.train(side, u[pre + "05"])
		return
	var armour: bool = count.get("shop", 0) > 0 and tanks.size() == 0 and res.z >= 85
	if inf.size() < (2 if armour else 3):
		b.train(side, u[pre + "01"])
		return
	# keep money for the workshop
	if count.get("shop", 0) == 0 and count.get("ammo", 0) > 0 and res.x < 330:
		return
	var heavy_foes := 0
	var foe_tanks := 0
	for q in b.units:
		if q.alive and q.side != side and q is Sim.Tank:
			foe_tanks += 1
			if q.def.heavy:
				heavy_foes += 1
	if count.get("shop", 0) > 0:
		if next == null or b.missing(side, next) != "":
			next = _pick_tank(tanks.size(), heavy_foes)
		if next and res.z > next.cost.z * .75 and tanks.size() < 5:
			if b.train(side, next) == "":
				next = null
				return
			if inf.size() >= 4 or armour:
				return
	if inf.size() < 9:
		var have := {}
		for s in inf:
			have[s.def.role] = have.get(s.def.role, 0) + 1
		var w := {"01": 4.0, "03": 2.6, "02": 2.6, "06": 1.0 if not have.has("mortar") else 0.0, "07": 2.2 if foe_tanks > have.get("at", 0) * 1.5 else 0.0,
			"04": .7 if not have.has("sniper") else 0.0, "08": .8 if inf.size() > 4 and not have.has("medic") else 0.0, "09": .7 if inf.size() > 4 and not have.has("officer") else 0.0}
		var sum := 0.0
		for k in w:
			if b.missing(side, u[pre + k]) != "":
				w[k] = 0.0
			sum += w[k]
		var r := b.rng.randf() * sum
		for k in w:
			r -= w[k]
			if r <= 0 and w[k] > 0:
				b.train(side, u[pre + k])
				return


## Mostly medium vehicles; heavy ones when they are open and needed.
func _pick_tank(have: int, heavy_foes: int) -> UnitDef:
	var pool := []
	var sum := 0.0
	for d: UnitDef in Defs.by_side[b.names[side]]:
		if d.kind != "tank" or b.missing(side, d) != "":
			continue
		var w := 1.0
		if d.limit <= 7:
			w = .35 if b.time < 420 else .05
		elif d.heavy:
			w = (.5 + .5 * heavy_foes) if have > 0 else .1
		elif d.damage >= 90 and d.hp > 550:
			w = 1.6
		pool.append([d, w])
		sum += w
	var r := b.rng.randf() * sum
	for p in pool:
		r -= p[1]
		if r <= 0:
			return p[0]
	return null


func _score(s: Sim.Squad, i: int, load: Array) -> float:
	var p := b.points[i]
	var sc: float = -s.pos.distance_to(p.pos) * .35 - load[i] * 11.0
	if p.owner != side:
		sc += 32
	if p.owner == side and p.count[1 - side] > 0:
		sc += 30
	if p.owner != side:
		sc -= minf(30, p.count[1 - side] * 2.4)      # hit where the enemy is thin
	if job.get(s.uid, -1) == i:
		sc += 14
	return sc


func _infantry(inf: Array) -> void:
	var load := []
	for p in b.points:
		load.append(0)
	var live := {}
	for s in inf:
		if job.has(s.uid):
			load[job[s.uid]] += 1
			live[s.uid] = job[s.uid]
	job = live
	var hm := b.home(side)
	var fresh := []
	for s: Sim.Squad in inf:
		if s.panic > 0:
			continue
		var near := s.pos.distance_to(hm) < 24
		var weak: bool = s.men.size() <= s.def.men / 2
		if weak and s.order != "retreat" and not near:
			b.order_move(s, hm, "retreat")
			job.erase(s.uid)
			continue
		if s.order == "retreat" or near and s.men.size() < s.def.men - 1 and b.sides[side].res.x > 30:
			continue
		if not job.has(s.uid):
			fresh.append(s)
			continue
		var bi := 0
		for i in b.points.size():
			if _score(s, i, load) > _score(s, bi, load):
				bi = i
		var p := b.points[bi]
		if job[s.uid] != bi:
			load[job[s.uid]] -= 1
			job[s.uid] = bi
			load[bi] += 1
			b.order_move(s, p.pos + Vector2(b.rng.randf_range(-7, 7), b.rng.randf_range(-7, 7)))
		elif s.order == "stop" and s.pos.distance_to(p.pos) > p.r - 2:
			b.order_move(s, p.pos + Vector2(b.rng.randf_range(-6, 6), b.rng.randf_range(-6, 6)))
		if s.def.smoke and s.sup > 55 and s.foe and level > 0:
			b.order_smoke(s, s.pos + (s.foe.pos - s.pos).normalized() * 11)
	# new squads wait for each other and go together; the more we lose, the bigger the wave
	if fresh.is_empty():
		wait = 0
		return
	wait += [3.2, 1.6, .9][level]
	var need: int = 1 if b.time < 35 or level == 0 else [4, 2, 2, 1][_owned()]
	if fresh.size() < need and wait < 50:
		return
	wait = 0
	var bi := 0
	for i in b.points.size():
		if _score(fresh[0], i, load) > _score(fresh[0], bi, load):
			bi = i
	for s in fresh:
		if b.time < 35:
			bi = 0
			for i in b.points.size():
				if _score(s, i, load) > _score(s, bi, load):
					bi = i
		job[s.uid] = bi
		load[bi] += 1
		b.order_move(s, b.points[bi].pos + Vector2(b.rng.randf_range(-7, 7), b.rng.randf_range(-7, 7)))


func _tanks(tanks: Array, sap: Array) -> void:
	# idle sappers go to the most damaged vehicle at home
	for s: Sim.Squad in sap:
		if s.order == "stop" and s.fix == null:
			for k: Sim.Tank in tanks:
				if k.hp < k.max_hp * .8 and k.order == "stop" and k.pos.distance_to(b.home(side)) < 40:
					b.order_move(s, k.pos + (s.pos - k.pos).normalized() * 4)
					break
	for k: Sim.Tank in tanks:
		var h := k.hp / k.max_hp
		if h < (.5 if k.foe and k.foe.is_tank else .35) and k.order != "retreat" and k.pos.distance_to(b.home(side)) > 22 and level > 0:
			b.order_move(k, b.home(side) + Vector2(0, b.rng.randf_range(-12, 12)), "retreat")
			continue
		if h < .8 and k.pos.distance_to(b.home(side)) < 26:
			continue
		if k.order != "stop":
			continue
		if _owned() == 0 and wait > 0 and wait < 45 and k.pos.distance_to(b.home(side)) < 40:
			continue                    # goes in with the wave
		if not like.has(k.uid):
			like[k.uid] = b.rng.randi() % b.points.size()
		var bi: Sim.Point = null
		var bs := -1e9
		for p in b.points:
			var sc: float = _with(p) * 5.0 - k.pos.distance_to(p.pos) * .3 + (30 if p.owner != side else 0) + p.count[1 - side] * 3 + (12 if like[k.uid] == b.points.find(p) else 0)
			if sc > bs:
				bs = sc
				bi = p
		var ahead := _enemy_hq()
		if ahead and _owned() >= 2 and tanks.size() >= 3 and k.uid % 2 == 0:
			b.order_move(k, ahead.pos + (k.pos - ahead.pos).normalized() * 30)
		elif bi.pos.distance_to(k.pos) > bi.r + 2:
			b.order_move(k, bi.pos + Vector2(b.rng.randf_range(-9, 9), b.rng.randf_range(-7, 7)))


func _with(p: Sim.Point) -> int:
	var i := b.points.find(p)
	return job.values().count(i) if p.owner != side else 0


func _owned() -> int:
	var n := 0
	for p in b.points:
		if p.owner == side:
			n += 1
	return n


func _enemy_hq() -> Sim.Unit:
	for u in b.units:
		if u.alive and u.side != side and u is Sim.Building and u.bdef.kind == "hq":
			return u
	return null


func _powers() -> void:
	var s := b.sides[side]
	if s.res.y > 150 and level > 0 and b.time > 200 and b.can_recon(side) == "" and b.rng.randf() < .05:
		b.order_recon(side)
	if b.can_arty(side) == "" and (s.res.y > 95 or s.free_arty > 0) and level > 0:
		var best := _crowd(1)
		if best:
			b.order_arty(side, best.pos)
	if b.can_skill(side) == "" and level > 0 and b.time > 60:
		if b.aimed(side):
			var best := _crowd(2)
			if best:
				b.order_skill(side, best.pos)
		else:
			var hot := 0
			for u in b.units:
				if u.alive and u.side == side and not u.is_building and u.foe:
					hot += 1
			if hot >= 3:
				b.order_skill(side)
	if s.ability_cd <= 0 and b.names[side] == "usa":
		b.order_ability(side)
	elif s.ability_cd <= 0:
		var bad := 0
		for u in b.units:
			if u is Sim.Squad and u.alive and u.side == side and (u.sup > 45 or u.panic > 0):
				bad += 1
		if bad >= 2:
			b.order_ability(side)


## The enemy with most of his friends near and none of ours; null when there are not more than `least`.
func _crowd(least: int) -> Sim.Unit:
	var best: Sim.Unit = null
	var bn := least
	for u in b.units:
		if u.alive and u.side != side and u.seen and not u.is_tank:
			var n := 0
			for v in b.units:
				if v.alive and v.side != side and v.seen and v.pos.distance_to(u.pos) < 11:
					n += 1
				elif v.alive and v.side == side and v.pos.distance_to(u.pos) < 13:
					n -= 3
			if n > bn:
				bn = n
				best = u
	return best
