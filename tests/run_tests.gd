extends SceneTree
## godot --headless --path . -s tests/run_tests.gd [-- matches=4 seed=1]
## Rule checks, then whole bot against bot matches.

var fails := 0
var n := 0


func ok(c: bool, what: String) -> void:
	n += 1
	if not c:
		fails += 1
		printerr("FAIL  ", what)


func arg(k: String, d: int) -> int:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(k + "="):
			return int(a.split("=")[1])
	return d


func word(k: String, d: String) -> String:
	for a in OS.get_cmdline_user_args():
		if a.begins_with(k + "="):
			return a.split("=")[1]
	return d


func _initialize() -> void:
	await process_frame
	Defs.boot()
	seed(arg("seed", 1))
	if arg("rules", 1):
		_data()
		_rules()
	_matches(arg("matches", 2), arg("seed", 1))
	print("checks: %d, failed: %d" % [n, fails])
	quit(1 if fails else 0)


func _data() -> void:
	ok(Defs.units.size() == 60, "60 unit types")
	ok(Defs.buildings.size() == 30, "30 building types")
	for u in Defs.units.values():
		ok(ResourceLoader.exists(u.model), "model exists " + u.id)
		if u.kind == "inf":
			for w in u.weapons:
				ok(Defs.weapons.has(w), "weapon " + w)
	for b in Defs.buildings.values():
		ok(ResourceLoader.exists(b.model), "model exists " + b.id)
	var a = JSON.parse_string(FileAccess.get_file_as_string("res://data/art/assets.json"))
	ok(a != null and a.objects.size() == 110, "assets.json has 110 objects")


func fresh() -> Battle:
	return Battle.new(MapData.new("map_04"), 7)


func run(b: Battle, sec: float) -> void:
	for i in int(sec / Battle.STEP):
		b.step()


func _clear(b: Battle) -> void:
	b.units = b.units.filter(func(u): return u is Sim.Building)


func _rules() -> void:
	var m := MapData.new("map_04")
	for i in 2:
		var base: Dictionary = m.info.bases[Battle.BASES[i]]
		for p in m.info.points:
			var a := Vector2(base.spawn[0], base.spawn[1])
			var z := Vector2(p.x + (5 if i == 0 else -5), p.z + 9)
			ok(not m.path(m.inf, a, z).is_empty(), "infantry path to " + p.id)
			ok(not m.path(m.tank, a, z).is_empty(), "tank path to " + p.id)
	ok(m.los(Vector2(60, 0), Vector2(30, 0)), "street is open")
	ok(not m.los(Vector2(-37, 2), Vector2(-37, 34)), "house blocks sight")

	# armour: the same gun fails on the front and passes the rear
	var b := fresh()
	_clear(b)
	var tig: Sim.Tank = b.spawn(1, Defs.units.ger_tank_06, Vector2(20, 0))
	var t34: Sim.Tank = b.spawn(0, Defs.units.ussr_tank_04, Vector2(60, 0))
	tig.yaw = Battle.yaw_of(t34.pos - tig.pos)
	var h0 := tig.hp
	for i in 20:
		b._impact({"target": tig, "by": t34, "hit": true, "from": t34.pos, "at": tig.pos, "dist": 40.0, "dmg": 150.0, "pen": 85.0})
	ok(h0 - tig.hp < 260, "Tiger front holds 76 mm (lost %d)" % (h0 - tig.hp))
	tig.yaw += PI
	tig.hp = h0
	for i in 6:
		b._impact({"target": tig, "by": t34, "hit": true, "from": t34.pos, "at": tig.pos, "dist": 40.0, "dmg": 150.0, "pen": 85.0})
	ok(h0 - tig.hp > 350, "Tiger rear is weaker (lost %d)" % (h0 - tig.hp))

	# smoke closes the view, and it opens again
	b = fresh()
	ok(b.sees(Vector2(60, 0), Vector2(30, 0)), "view before smoke")
	b.smokes.append({"p": Vector2(45, 0), "r": 6.0, "t": 1.0})
	ok(not b.sees(Vector2(60, 0), Vector2(30, 0)), "smoke blocks view")
	run(b, 1.6)
	ok(b.sees(Vector2(60, 0), Vector2(30, 0)), "view after smoke")

	# units reach their goals
	b = fresh()
	for u in b.units:
		if u.side == 0 and not u is Sim.Building:
			b.order_move(u, Vector2(40, 0 if u is Sim.Tank else 4), "move")
	run(b, 24)
	for u in b.units:
		if u.side == 0 and not u is Sim.Building:
			ok(u.pos.distance_to(Vector2(40, 2)) < 13, "%s arrived (%.0f m off)" % [u.def.id, u.pos.distance_to(Vector2(40, 2))])

	# capture
	b = fresh()
	_clear(b)
	var s: Sim.Squad = b.spawn(0, Defs.units.ussr_inf_01, Vector2(6, 6))
	run(b, 14)
	ok(b.points[1].owner == 0, "point is captured")
	var with := b.income(0)
	b.points[1].owner = -1
	var none := b.income(0)
	b.points[1].owner = 0
	ok(with.x > none.x and with.y > none.y and with.z > none.z, "point gives income")

	# building: paid, needs sappers, grows, works
	b = fresh()
	var sap := b.units.filter(func(u): return u.side == 0 and u is Sim.Squad and u.def.engineer)
	b.sides[0].res = Vector3(1000, 200, 200)
	var bd := Defs.building("ussr", "shop")
	ok(b.train(0, Defs.units.ussr_tank_04) == "need_shop", "no tank without a workshop")
	ok(b.order_build(0, sap, bd, Vector2(-40, 0), 0) == "place", "cannot build on enemy ground")
	ok(b.order_build(0, sap, bd, Vector2(76, 24), PI / 2) == "", "workshop is placed")
	ok(b.sides[0].res.x == 740 and b.sides[0].res.z == 160, "price is taken")
	run(b, 75)
	var w := b.units.filter(func(u): return u is Sim.Building and u.side == 0 and u.bdef.kind == "shop")
	ok(w.size() == 1 and w[0].ready, "workshop is finished")
	ok(b.train(0, Defs.units.ussr_tank_04) == "", "tank is ordered")
	var before := b.units.filter(func(u): return u is Sim.Tank and u.side == 0).size()
	run(b, 26)
	ok(b.units.filter(func(u): return u is Sim.Tank and u.side == 0).size() == before + 1, "tank left the workshop")

	# HQ loss: 60 seconds
	b = fresh()
	for u in b.units:
		if u.side == 1 and u is Sim.Building:
			b._hurt(u, 99999, null)
	run(b, 30)
	ok(b.winner < 0, "30 s after HQ loss the battle goes on")
	run(b, 35)
	ok(b.winner == 0 and b.reason == "hq", "60 s after HQ loss it is over")

	# suppression, panic and the Soviet ability
	b = fresh()
	_clear(b)
	s = b.spawn(0, Defs.units.ussr_inf_01, Vector2(40, 0))
	b.spawn(1, Defs.units.ger_inf_03, Vector2(-5, 0))
	b.spawn(1, Defs.units.ger_inf_03, Vector2(-5, 4))
	var mx := 0.0
	for i in 200:
		b.step()
		mx = maxf(mx, s.sup)
	ok(mx > 40, "machine guns suppress (%.0f)" % mx)
	b.order_ability(0)
	ok(b.sides[0].ability_t == 20.0 and s.panic == 0, "ability lasts 20 s")


	_roles()


## New trades and buildings, checked for every army.
func _roles() -> void:
	for army in ["ussr", "usa", "germany"]:
		var pre: String = Battle.PRE[army]
		var foe: String = "germany" if army != "germany" else "usa"
		var mk := func() -> Battle:
			var x := Battle.new(MapData.new("map_04"), 5, [army, foe])
			_clear(x)
			return x
		ok(Defs.by_side[army].size() == 20, army + " has 20 units")
		for k in ["hq", "barracks", "shop", "ammo", "fuel", "hospital", "comms", "bunker", "aa", "gun"]:
			ok(Defs.building(army, k) != null, "%s has %s" % [army, k])
		# mortar over the houses
		var b: Battle = mk.call()
		b.spawn(0, Defs.units[pre + "_inf_06"], Vector2(60, 0))
		var v: Sim.Squad = b.spawn(1, Defs.units[Battle.PRE[foe] + "_inf_01"], Vector2(0, 2))
		var h := v.hp
		var fired := [0]
		b.ev.connect(func(n, _d): if n == "mortar": fired[0] += 1)
		for i in 500:
			v.seen_t = 2.5
			v.seen = true
			b.step()
		ok(fired[0] >= 2, "%s mortar fires (%d)" % [army, fired[0]])
		ok(v.hp < h or not v.alive, army + " mortar hurts")
		# tank hunters
		b = mk.call()
		b.spawn(0, Defs.units[pre + "_inf_07"], Vector2(40, 0))
		var t: Sim.Tank = b.spawn(1, Defs.units[Battle.PRE[foe] + "_tank_01"], Vector2(12, 0))
		t.gun_cd = 99
		run(b, 20)
		ok(t.hp < t.max_hp or not t.alive, army + " tank hunters hurt a tank")
		# medics
		b = mk.call()
		var w: Sim.Squad = b.spawn(0, Defs.units[pre + "_inf_01"], Vector2(60, 0))
		b.spawn(0, Defs.units[pre + "_inf_08"], Vector2(62, 2))
		for m in w.men:
			m.hp = 40
		w.men.pop_back()
		run(b, 16)
		ok(w.men.size() == w.def.men and w.men[0].hp > 90, army + " medics heal and return a man")
		# officer
		b.spawn(0, Defs.units[pre + "_inf_09"], Vector2(60, 3))
		run(b, 1.5)
		ok(w.led, army + " officer leads")
		# a crew escapes and gets home
		var got := false
		for i in 12:
			var c: Sim.Tank = b.spawn(0, Defs.units[pre + "_tank_04"], Vector2(40, 0))
			b._hurt(c, 9999, null)
		for u in b.units:
			got = got or u.alive and u is Sim.Squad and u.def.role == "crew"
		ok(got, army + " crew gets out")
		var r := b.sides[0].res.x
		run(b, 16)
		ok(b.units.all(func(u): return not u.alive or not u is Sim.Squad or u.def.role != "crew"), army + " crews are home")
		# locks
		b.sides[0].res = Vector3(1500, 500, 500)
		ok(b.can_train(0, Defs.units[pre + "_inf_02"]) == "need_barracks", army + " assault needs barracks")
		ok(b.can_arty(0) == "need_comms", army + " barrage needs signals")
		b.place(0, Defs.building(army, "barracks"), Vector2(76, 24), PI / 2, true)
		b.place(0, Defs.building(army, "shop"), Vector2(76, -24), PI / 2, true)
		ok(b.train(0, Defs.units[pre + "_inf_02"]) == "", army + " assault after barracks")
		var hv: UnitDef = Defs.by_side[army].filter(func(d): return d.heavy)[0]
		ok(b.can_train(0, hv) == "need_comms", army + " heavy tank needs signals")
		b.place(0, Defs.building(army, "comms"), Vector2(86, 14), PI / 2, true)
		ok(b.train(0, hv) == "", army + " heavy tank after signals")
		ok(b.order_recon(0), army + " recon flies")
		# gun and flak
		for k in ["gun", "aa"]:
			b = mk.call()
			b.place(0, Defs.building(army, k), Vector2(50, 0), PI / 2, true)
			t = b.spawn(1, Defs.units[Battle.PRE[foe] + "_tank_01"], Vector2(8, 0))
			t.gun_cd = 99
			run(b, 14)
			ok(t.hp < t.max_hp or not t.alive, "%s %s hits" % [army, k])
	# guns without a turret turn the hull
	for id in ["ussr_tank_09", "ussr_tank_10", "usa_tank_03", "ger_tank_08", "ger_tank_09", "ger_tank_10"]:
		var d: UnitDef = Defs.units[id]
		var b := Battle.new(MapData.new("map_04"), 5, ["ussr", "germany"])
		_clear(b)
		var t: Sim.Tank = b.spawn(0, d, Vector2(40, 0))
		t.yaw = 0
		var f: Sim.Tank = b.spawn(1, Defs.units.ger_tank_01, Vector2(5, 0))
		f.gun_cd = 99
		var shots := [0]
		b.ev.connect(func(n, x): if n == "cannon" and x.u == t: shots[0] += 1)
		run(b, 16)
		ok(shots[0] > 0, id + " aims with the hull")


func _matches(k: int, seed: int) -> void:
	for i in k:
		var t0 := Time.get_ticks_msec()
		var pairs := [["ussr", "germany"], ["usa", "germany"], ["ussr", "usa"], ["germany", "germany"], ["germany", "ussr"], ["germany", "usa"], ["usa", "ussr"]]
		var place := word("map", "map_04")
		var pair: Array = pairs[arg("pair", 0)]
		var extra := {}
		var lv := [1, 1]
		if arg("mission", 0):               # the bot plays the player's side of a mission
			Profile.boot("user://test.cfg")
			var q: Dictionary = Profile.missions[arg("mission", 0) - 1]
			place = q.map
			pair = q.armies
			lv[1 - int(q.side)] = int(q.level)
			extra = Profile.rules(int(q.side), pair, int(q.level), q, false)
		elif arg("gens", 0):
			Profile.boot("user://test.cfg")
			extra = {"generals": [Profile.staff(pair[0])[(seed + i) % 8], Profile.staff(pair[1])[(seed + i * 3) % 8]]}
		var b := Battle.new(MapData.new(place), seed + i, pair, extra)
		var bots := [Bot.new(b, 0, lv[0]), Bot.new(b, 1, lv[1])]
		while b.winner < 0 and b.time < 2700:
			for q in bots:
				q.step(Battle.STEP)
			b.step()
		var bad := 0
		for u in b.units:
			if not u.pos.is_finite() or not b.map.play.grow(3).has_point(u.pos):
				bad += 1
		ok(b.winner >= 0, "match %d has a winner" % i)
		ok(bad == 0, "match %d: nobody left the map" % i)
		print(place, " match %d: %s by %s, %d min, tickets %d:%d, men lost %d:%d, tanks lost %d:%d, built %d:%d, shells through/off %d/%d, %.1f s real" % [seed + i, b.names[b.winner] if b.winner >= 0 else "-", b.reason, b.time / 60, b.sides[0].tickets, b.sides[1].tickets, b.sides[0].lost_men, b.sides[1].lost_men, b.sides[0].lost_tanks, b.sides[1].lost_tanks, b.sides[0].built, b.sides[1].built, b.stats.pens, b.stats.bounces, (Time.get_ticks_msec() - t0) / 1000.0])
