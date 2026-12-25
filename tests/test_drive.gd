extends SceneTree
## Do tanks go where they are sent? Counts arrivals in four situations.

func _init() -> void:
	Defs.boot()
	var place := "map_04"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("map="):
			place = a.trim_prefix("map=")
	var bad := 0
	for mode in ["alone", "enemy tank in sight", "column of five", "street with wrecks"]:
		var good := 0
		var n := 0
		var why := {}
		for seed in 8:
			var b := Battle.new(MapData.new(place), seed + 1)
			for u in b.units.duplicate():
				if not u is Sim.Building:
					b.units.erase(u)
			var rng := RandomNumberGenerator.new()
			rng.seed = seed * 77 + 5
			var defs := [Defs.units["ussr_tank_04"], Defs.units["ussr_tank_06"]]
			var ts := []
			var spot := func() -> Vector2:
				for k in 200:
					var r := b.map.play.grow(-6)
					var p := Vector2(rng.randf_range(r.position.x, r.end.x), rng.randf_range(r.position.y, r.end.y))
					if not b.map.tank.is_point_solid(Vector2i(floori(p.x), floori(p.y))):
						return p
				return Vector2.ZERO
			var home: Vector2 = b.home(0)
			var k := 5 if mode == "column of five" else 1
			for i in k:
				var at: Vector2 = home + Vector2(i % 3 * 8 - 8, i / 3 * 9)
				var c := b.map.free_cell(b.map.tank, at, 14)
				var t: Sim.Tank = b.spawn(0, defs[i % 2], Vector2(c) + Vector2(.5, .5))
				ts.append(t)
			if mode == "enemy tank in sight":
				var e: Sim.Tank = b.spawn(1, Defs.units["ger_tank_03"], spot.call())
				e.hp = 1e9
				e.gun_cd = 1e9
			if mode == "street with wrecks":
				for i in 6:
					var w: Sim.Tank = b.spawn(1, Defs.units["ger_tank_03"], spot.call())
					w.alive = false
			for leg in 3:
				var g: Vector2 = spot.call()
				for i in ts.size():
					b.order_move(ts[i], g + Vector2(i % 3 * 8 - 8, i / 3 * 9) * (1.0 if k > 1 else 0.0), MODE)
				for s in 20 * 75:
					for t in ts:
						t.hp = t.def.hp
					b.step()
				for t in ts:
					n += 1
					var d: float = t.pos.distance_to(t.goal)
					if d < 7:
						good += 1
					else:
						var key := "%s path=%d foe=%s" % [t.order, t.path.size(), t.foe != null]
						why[key] = why.get(key, 0) + 1
		print("%s: %d of %d arrived  %s" % [mode, good, n, why])
		if good < n * .97:
			bad += 1
	print(place, " drive: failed %d" % bad)
	quit(bad)

## the order a plain tap gives
var MODE := "move"
