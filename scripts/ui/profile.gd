class_name Profile
extends RefCounted
## What the player owns and has earned. Saved in user://profile.cfg. Silver and gold are earned in battles only.

const PATH := "user://profile.cfg"
const GEAR := 3                 # pieces of equipment at a time
const SHELLS := 2               # kinds of special ammunition at a time
const SWAP := 40                # silver for one gold
## Experience needed for each rank and the names, [russian, english]
const RANKS := [
	[0, ["Рядовой", "Private"]], [150, ["Ефрейтор", "Private first class"]], [400, ["Младший сержант", "Corporal"]], [750, ["Сержант", "Sergeant"]],
	[1200, ["Старший сержант", "Staff sergeant"]], [1800, ["Старшина", "Master sergeant"]], [2600, ["Младший лейтенант", "Junior lieutenant"]],
	[3600, ["Лейтенант", "Lieutenant"]], [4800, ["Старший лейтенант", "Senior lieutenant"]], [6300, ["Капитан", "Captain"]], [8200, ["Майор", "Major"]],
	[10500, ["Подполковник", "Lieutenant colonel"]], [13200, ["Полковник", "Colonel"]], [16500, ["Генерал-майор", "Major general"]],
	[20500, ["Генерал-лейтенант", "Lieutenant general"]], [25500, ["Генерал-полковник", "Colonel general"]], [32000, ["Генерал армии", "General of the army"]], [40000, ["Маршал", "Marshal"]],
]
static var v := {}
static var shop: Array = []
static var generals: Array = []
static var missions: Array = []
static var _path := PATH


static func fresh() -> Dictionary:
	return {"silver": 600, "gold": 15, "xp": 0, "own": [], "stock": {}, "gear": [], "shells": [], "camo": "", "general": {"ussr": "ussr_gen_01", "usa": "usa_gen_01", "germany": "ger_gen_01"}, "missions": {}, "battles": 0, "wins": 0}


static func boot(path := PATH) -> void:
	if v and path == _path:
		return
	_path = path
	for k in ["shop", "generals", "missions"]:
		var a = JSON.parse_string(FileAccess.get_file_as_string("res://data/%s.json" % k))
		if a is Array:
			match k:
				"shop": shop = a
				"generals": generals = a
				"missions": missions = a
	v = fresh()
	var c := ConfigFile.new()
	if c.load(path) == OK:
		for k in v:
			var x = c.get_value("p", k, v[k])
			if typeof(x) == typeof(v[k]):
				v[k] = x


static func save() -> void:
	var c := ConfigFile.new()
	for k in v:
		c.set_value("p", k, v[k])
	# first a new file, then the old one is replaced: a dead battery cannot spoil the progress
	if c.save(_path + ".new") == OK:
		DirAccess.rename_absolute(ProjectSettings.globalize_path(_path + ".new"), ProjectSettings.globalize_path(_path))


# ---------------------------------------------------------------- ranks

static func rank(xp := -1) -> int:
	var x: int = v.xp if xp < 0 else xp
	var r := 0
	for i in RANKS.size():
		if x >= RANKS[i][0]:
			r = i
	return r


static func rank_name(r := -1) -> String:
	return Loc.pick(RANKS[rank() if r < 0 else r][1])


## 0..1 on the way to the next rank.
static func rank_part() -> float:
	var r := rank()
	return 1.0 if r + 1 >= RANKS.size() else float(v.xp - RANKS[r][0]) / (RANKS[r + 1][0] - RANKS[r][0])


# ---------------------------------------------------------------- shop

static func item(id: String) -> Dictionary:
	for i in shop:
		if i.id == id:
			return i
	return {}


static func has(id: String) -> bool:
	return v.own.has(id)


## "" or the reason: "rank", "silver", "gold", "own"
static func can_buy(i: Dictionary) -> String:
	if i.get("cat", "") != "shells" and has(i.id):
		return "own"
	if rank() < i.rank:
		return "rank"
	if v.silver < i.silver:
		return "silver"
	return "gold" if v.gold < i.gold else ""


static func buy(i: Dictionary) -> String:
	var no := can_buy(i)
	if no != "":
		return no
	v.silver -= int(i.silver)
	v.gold -= int(i.gold)
	if i.get("cat", "") == "shells":
		v.stock[i.id] = v.stock.get(i.id, 0) + 1
		if not v.shells.has(i.id) and v.shells.size() < SHELLS:
			v.shells.append(i.id)
	else:
		v.own.append(i.id)
		if i.get("cat", "") == "gear" and v.gear.size() < GEAR:
			v.gear.append(i.id)
	save()
	return ""


static func swap() -> bool:
	if v.gold < 1:
		return false
	v.gold -= 1
	v.silver += SWAP
	save()
	return true


static func worn(i: Dictionary) -> bool:
	match i.get("cat", ""):
		"gear": return v.gear.has(i.id)
		"shells": return v.shells.has(i.id)
		"camo": return v.camo == i.id
		"grade": return Cfg.v.grade == i.id
	return false


## Takes a thing or puts it back. "" or "slots"
static func wear(i: Dictionary) -> String:
	match i.cat:
		"gear", "shells":
			var l: Array = v[i.cat]
			if l.has(i.id):
				l.erase(i.id)
			elif l.size() >= (GEAR if i.cat == "gear" else SHELLS):
				return "slots"
			else:
				l.append(i.id)
		"camo":
			v.camo = "" if v.camo == i.id else i.id
		"grade":
			Cfg.put("grade", "none" if Cfg.v.grade == i.id else i.id)
	save()
	return ""


# ---------------------------------------------------------------- generals

static func general(id: String) -> Dictionary:
	for g in generals:
		if g.id == id:
			return g
	return {}


static func staff(army: String) -> Array:
	return generals.filter(func(g): return g.army == army)


static func chosen(army: String) -> Dictionary:
	return general(v.general.get(army, ""))


## A general is open when he is bought; the first one of each army serves from the start.
static func serves(g: Dictionary) -> bool:
	return has(g.id) or g.silver == 0 and g.gold == 0


static func choose(g: Dictionary) -> void:
	if serves(g):
		v.general[g.army] = g.id
		save()


# ---------------------------------------------------------------- battle

## What the rules get for the player and the enemy. The special ammunition is used up here.
static func rules(side: int, armies: Array, level: int, mission := {}, spend := true) -> Dictionary:
	var r := {"mods": [{}, {}], "generals": [{}, {}], "free_arty": [0, 0], "res": [Vector3.ZERO, Vector3.ZERO]}
	if side < 0:
		return r
	var used := []
	for id in v.gear:
		_mix(r.mods[side], item(id).get("mods", {}))
	for id in v.shells:
		if v.stock.get(id, 0) <= 0:
			continue
		used.append(id)
		var i := item(id)
		_mix(r.mods[side], i.get("mods", {}))
		if i.has("res"):
			r.res[side] += Vector3(i.res[0], i.res[1], i.res[2])
		r.free_arty[side] += int(i.get("free_arty", 0))
	if spend and used:
		for id in used:
			v.stock[id] -= 1
			if v.stock[id] <= 0:
				v.stock.erase(id)
		save()
	r.generals[side] = chosen(armies[side])
	if level > 0:                      # a recruit fights without a general
		var l := staff(armies[1 - side])
		r.generals[1 - side] = l[randi() % l.size()]
	if mission:
		for i in 2:
			if mission.has("res"):
				r.res[i] += Vector3(mission.res[i][0], mission.res[i][1], mission.res[i][2])
		_mix(r.mods[1 - side], mission.get("foe_mods", {}))
		r.start = [mission.start, mission.foe] if side == 0 else [mission.foe, mission.start]
		r.goal = mission.goal
		r.owner = mission.get("owner", {})
		if mission.has("guards"):
			r.guards = mission.guards
			r.guard_side = 1 - side
		if mission.has("tickets"):
			r.tickets = mission.tickets
		r.allow = [{}, {}]
		for i in 2:
			for id in mission.allow[i]:
				r.allow[i][id] = true
	return r


static func _mix(to: Dictionary, m: Dictionary) -> void:
	for k in m:
		to[k] = to.get(k, 1.0) * m[k]


static func open(i: int) -> bool:
	return i == 0 or stars(missions[i - 1].id) > 0


static func stars(id: String) -> int:
	return v.missions.get(id, 0)


## First mission that is open and not won yet; the last one when all are won.
static func next_mission() -> int:
	for i in missions.size():
		if stars(missions[i].id) == 0:
			return i
	return missions.size() - 1


## Stars of a won mission: one for the victory, one for reserves, one for vehicles.
static func rate(b: Battle, side: int) -> int:
	return 1 + (1 if b.sides[side].tickets >= 200 else 0) + (1 if b.sides[side].lost_tanks <= 3 else 0)


## Pays for a battle. Returns what the results table shows.
static func reward(b: Battle, side: int, won: bool, level: int, mission := {}) -> Dictionary:
	var s := b.sides[side]
	var k: float = [.8, 1.0, 1.35][level]
	var long := clampf(b.time / 240.0, .15, 1.0)        # giving up at once brings little
	var xp := ((160.0 if won else 55.0) * long + s.killed * 2.0 + b.sides[1 - side].lost_tanks * 12.0 + s.taken * 8.0 * long + s.built * 4.0) * k
	var silver := ((180.0 if won else 60.0) * long + s.killed * 1.5 + b.sides[1 - side].lost_tanks * 10.0) * k
	var gold := (1 + level) if won else 0
	var out := {"stars": 0, "first": false, "from": rank()}
	if mission and won:
		out.stars = rate(b, side)
		out.first = stars(mission.id) == 0
		if out.first:
			xp += mission.xp
			silver += mission.silver
			gold += int(mission.gold)
		v.missions[mission.id] = maxi(stars(mission.id), out.stars)
	out.xp = roundi(xp)
	out.silver = roundi(silver)
	out.gold = gold
	v.xp += out.xp
	out.to = rank()
	if out.to > out.from:                # a new rank brings a gift
		out.gift = [0, 0]
		for r in range(out.from + 1, out.to + 1):
			out.gift[0] += 100 + 30 * r
			out.gift[1] += 3 + r / 3
		v.silver += out.gift[0]
		v.gold += out.gift[1]
	v.silver += out.silver
	v.gold += out.gold
	v.battles += 1
	v.wins += 1 if won else 0
	save()
	return out
