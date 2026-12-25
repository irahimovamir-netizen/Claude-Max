extends Node
## Maps, missions, goals, shop, ranks and generals.
## godot --headless --path . res://tests/test_meta.tscn
var n := 0
var bad := 0


func ok(c: bool, t: String) -> void:
	n += 1
	if not c:
		bad += 1
		print("FAIL  ", t)


func run(b: Battle, sec: float) -> void:
	for i in int(sec / Battle.STEP):
		b.step()


func _ready() -> void:
	get_tree().create_timer(100, true, false, true).timeout.connect(func(): print("FAIL  not finished"); get_tree().quit(1))
	await get_tree().process_frame
	Defs.boot()
	Cfg.boot()
	DirAccess.remove_absolute(ProjectSettings.globalize_path("user://test_meta.cfg"))
	Profile.boot("user://test_meta.cfg")
	for f in ["_maps", "_missions", "_shop", "_generals", "_goals", "_smoke"]:
		var was := bad
		call(f)
		print(f, "  ", "ok" if bad == was else "BAD")
	print("meta checks: %d, failed: %d" % [n, bad])
	get_tree().quit(1 if bad else 0)


func _maps() -> void:
	var seen := {}
	for i in range(1, 11):
		var id := "map_%02d" % i
		var m := MapData.new(id)
		ok(m.info.points.size() == 3, id + " has three points")
		seen[m.info.ru] = 1
		ok(ResourceLoader.exists("res://assets/ui/%s.jpg" % id), id + " has a picture for the menu")
		for k in 2:
			var s: Array = m.info.bases[Battle.BASES[k]].spawn
			for p in m.info.points:
				for g in [m.inf, m.tank]:
					var to := Vector2(m.free_cell(g, Vector2(p.x, p.z), 9)) + Vector2(.5, .5)
					ok(not m.path(g, Vector2(s[0], s[1]), to).is_empty(), "%s: side %d gets to %s" % [id, k, p.id])
	ok(seen.size() == 10, "ten different maps")


func _missions() -> void:
	ok(Profile.missions.size() == 10, "ten missions")
	var maps := {}
	for i in Profile.missions.size():
		var m: Dictionary = Profile.missions[i]
		maps[m.map] = 1
		var r := Profile.rules(int(m.side), m.armies, int(m.level), m)
		var b := Battle.new(MapData.new(m.map), 3, m.armies, r)
		for s in 2:
			ok(b.units.any(func(u): return u.side == s and u is Sim.Building), "%s: side %d has a base" % [m.id, s])
			ok(b.units.any(func(u): return u.side == s and u is Sim.Squad), "%s: side %d has men" % [m.id, s])
		if m.has("guards"):
			for p in b.points:
				ok(p.owner == 1 and b.units.any(func(u): return u.side == 1 and u.pos.distance_to(p.pos) < 16), "%s: %s is defended" % [m.id, p.id])
			ok(b.units.filter(func(u): return u.side == 1 and u is Sim.Building and u.bdef.kind == "bunker").size() == str(m.guards).count("bunker"), m.id + ": pillboxes stand")
		for u in b.units:
			if not u is Sim.Building:
				ok(m.allow[u.side].has(u.def.id), "%s: %s is of its time" % [m.id, u.def.id])
		run(b, 5)
		ok(b.winner < 0, m.id + " goes on after five seconds")
		ok(MenuUi.goal_of(m).length() > 4, m.id + " says its goal")
		ok(Profile.open(i) == (i == 0), "%s is %s at the start" % [m.id, "open" if i == 0 else "closed"])
	ok(maps.size() == 10, "every mission has its own map")


func _shop() -> void:
	var v := Profile.v
	ok(Profile.buy(Profile.item("rack")) == "silver", "dear thing is refused")
	ok(Profile.buy(Profile.item("optics")) == "" and v.silver == 0, "optics is bought for silver")
	ok(v.gear == ["optics"], "and put on")
	ok(Profile.buy(Profile.item("optics")) == "own", "not twice")
	ok(Profile.swap() and v.silver == Profile.SWAP and v.gold == 14, "gold turns into silver")
	v.silver = 99999
	v.gold = 999
	ok(Profile.buy(Profile.item("parade")) in ["rank", ""], "rank is asked")
	v.xp = 999999
	for i in Profile.shop:
		if not Profile.has(i.id):
			ok(Profile.buy(i) == "", "%s can be bought by a marshal" % i.id)
	ok(v.gear.size() == Profile.GEAR and v.shells.size() == Profile.SHELLS, "slots are full, not overfull")
	var left: Dictionary = Profile.shop.filter(func(i): return i.cat == "gear" and not v.gear.has(i.id))[0]
	ok(Profile.wear(left) == "slots", "a fourth thing does not fit")
	# every thing changes the rules
	for i in Profile.shop:
		if i.cat in ["gear", "shells"]:
			v.gear = []
			v.shells = []
			v[i.cat] = [i.id]
			var r := Profile.rules(0, ["ussr", "germany"], 0, {}, false)
			ok(not r.mods[0].is_empty() or r.res[0] != Vector3.ZERO or r.free_arty[0] > 0, i.id + " does something")
			ok(r.mods[1].is_empty(), i.id + " does not help the enemy")
			var b := Battle.new(MapData.new("map_04"), 3, ["ussr", "germany"], r)
			for k in r.mods[0]:
				ok(absf(b.mul(0, k) / Battle.new(MapData.new("map_04"), 3, ["ussr", "germany"], {"generals": r.generals}).mul(0, k) - r.mods[0][k]) < .001, "%s: factor %s reaches the battle" % [i.id, k])
	# ammunition is spent, once per battle
	v.shells = ["ap"]
	v.stock = {"ap": 2}
	Profile.rules(0, ["ussr", "germany"], 0)
	ok(v.stock.ap == 1, "one box is used in one battle")
	Profile.rules(0, ["ussr", "germany"], 0)
	Profile.rules(0, ["ussr", "germany"], 0)
	ok(not v.stock.has("ap"), "the stock ends at zero")
	# strong shells really go through more
	var hurt := []
	for mods in [{}, Profile.item("ap").mods]:
		var b := Battle.new(MapData.new("map_04"), 3, ["ussr", "germany"], {"mods": [mods, {}]})
		var t: Sim.Tank = b.spawn(1, Defs.units.ger_tank_04, Vector2(20, 0))
		var a: Sim.Tank = b.spawn(0, Defs.units.ussr_tank_04, Vector2(60, 0))
		t.yaw = Battle.yaw_of(a.pos - t.pos)
		t.gun_cd = 999
		t.max_hp = 1e6
		t.hp = 1e6
		run(b, 60)
		hurt.append(1e6 - t.hp)
	ok(hurt[1] > hurt[0], "strong shells hurt more (%d > %d)" % [hurt[1], hurt[0]])
	# saved and read again
	var keep := str(v.own)
	Profile.save()
	Profile.v = {}
	Profile.boot("user://test_meta.cfg")
	ok(str(Profile.v.own) == keep and Profile.v.xp == 999999, "progress is saved")
	# ranks and pay
	Profile.v = Profile.fresh()
	ok(Profile.RANKS.size() == 18 and Profile.RANKS[0][1][0] == "Рядовой" and Profile.RANKS[-1][1][0] == "Маршал", "from a private to a marshal")
	for i in range(1, Profile.RANKS.size()):
		ok(Profile.RANKS[i][0] > Profile.RANKS[i - 1][0], "ranks grow")
	var m: Dictionary = Profile.missions[0]
	var b := Battle.new(MapData.new(m.map), 3, m.armies, Profile.rules(0, m.armies, 1, m))
	run(b, 3)
	var s0: int = Profile.v.silver
	var p := Profile.reward(b, 0, true, 1, m)
	ok(p.xp >= m.xp and p.silver >= m.silver and p.gold >= m.gold, "first victory pays the prize")
	ok(Profile.v.silver == s0 + p.silver + (p.gift[0] if p.to > p.from else 0), "silver arrives")
	ok(p.to > p.from, "the first victory gives a new rank")
	ok(Profile.open(1) and not Profile.open(2), "the next mission opens")
	var q := Profile.reward(b, 0, true, 1, m)
	ok(q.xp < p.xp and q.gold <= p.gold, "the prize is paid once")
	var l := Profile.reward(b, 0, false, 1, {})
	ok(l.xp < q.xp and l.xp >= 0 and l.gold == 0, "a defeat pays little")


func _generals() -> void:
	for army in ["ussr", "usa", "germany"]:
		var st := Profile.staff(army)
		ok(st.size() == 8, army + " has eight generals")
		var kinds := {}
		for g in st:
			kinds[g.branch] = 1
			ok(ResourceLoader.exists("res://assets/ui/%s.png" % g.id), g.id + " has a portrait")
			var foe := "germany" if army != "germany" else "ussr"
			var b := Battle.new(MapData.new("map_04"), 3, [army, foe], {"generals": [g, {}]})
			for k in g.mods:
				ok(absf(b.mul(0, k) - g.mods[k]) < .001 and b.mul(1, k) == 1.0, "%s: %s works for his side only" % [g.id, k])
			b.sides[0].res = Vector3(500, 100, 100)
			for i in 3:                    # something to repair, to help and to hit
				b.spawn(0, Defs.units[Battle.PRE[army] + "_tank_04"], Vector2(50, i * 8)).hp = 100
				b.spawn(1, Defs.units[Battle.PRE[foe] + "_inf_01"], Vector2(10, i * 5))
			ok(b.can_skill(0) != "", g.id + " is not ready at once")
			b.sides[0].skill_cd = 0
			var log := []
			b.ev.connect(func(k, d): if k in ["skill", "strike"]: log.append(k))
			ok(b.order_skill(0, Vector2(10, 5)), "%s: skill works" % g.id)
			ok(b.sides[0].skill_cd > 30, g.id + " needs a pause after it")
			var hp := 0.0
			for u in b.units:
				if u.side == 1:
					hp += u.hp
			run(b, 14)
			ok(not log.is_empty(), g.id + " is shown on the screen")
			for u in b.units:
				if u.side == 1 and u.alive:
					hp -= u.hp
			if g.do.any(func(x): return x.kind in ["shells", "bombs"]):
				ok(hp > 0, g.id + " hits the enemy")
		ok(kinds.size() == 8, army + ": eight different branches")


func _goals() -> void:
	var mk := func(goal: Dictionary, owner := {}) -> Battle:
		return Battle.new(MapData.new("map_04"), 3, ["ussr", "germany"], {"goal": goal, "owner": owner})
	var b: Battle = mk.call({"kind": "hold", "side": 0, "t": 20.0})
	run(b, 10)
	ok(b.winner < 0, "holding: not yet")
	run(b, 11)
	ok(b.winner == 0 and b.reason == "held", "holding wins by the clock")
	b = mk.call({"kind": "hold", "side": 0, "t": 600.0})
	b.sides[0].tickets = 0
	run(b, 1)
	ok(b.winner == 1, "without reserves the defence falls")
	b = mk.call({"kind": "take", "side": 0, "n": 3.0, "t": 60.0})
	for p in b.points:
		p.owner = 0
	run(b, 61)
	ok(b.winner == 0 and b.reason == "taken", "three points are taken (%s)" % b.reason)
	b = mk.call({"kind": "point", "side": 0, "id": b.points[1].id, "t": 10.0})
	b.points[1].owner = 0
	run(b, 11)
	ok(b.winner == 0, "one point is held")
	b = mk.call({"kind": "hq", "side": 0})
	for u in b.units:
		if u.side == 1 and u is Sim.Building:
			b._hurt(u, 99999, null)
	run(b, 65)
	ok(b.winner == 0 and b.reason == "hq", "headquarters is destroyed")


func _smoke() -> void:
	var b := Battle.new(MapData.new("map_04"), 3, ["ussr", "germany"])
	b.sides[0].res = Vector3(100, 10, 0)
	ok(b.can_screen(0) != "", "a screen costs ammunition")
	b.sides[0].res = Vector3(100, 100, 0)
	ok(b.sees(Vector2(60, 0), Vector2(30, 0)), "open street")
	ok(b.order_screen(0, Vector2(45, 0)), "screen is ordered")
	run(b, 6)
	ok(not b.sees(Vector2(60, 0), Vector2(30, 0)), "smoke screen closes the street")
	ok(b.can_screen(0) != "", "the next one must wait")
	run(b, 60)
	ok(b.sees(Vector2(60, 0), Vector2(30, 0)) and b.can_screen(0) == "", "later it is gone and ready again")
