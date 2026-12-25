class_name Sim
extends RefCounted
## Plain data of the simulation. Logic lives in Battle.


class Man:
	extends RefCounted
	var pos := Vector2.ZERO
	var prev := Vector2.ZERO
	var yaw := 0.0
	var hp := 100.0
	var weapon := "mosin"
	var w: Dictionary
	var cool := 0.0
	var path: PackedVector2Array
	var pi := 0
	var slot := Vector2.ZERO
	var moving := false
	var anim := "idle"
	var stance := 0             # 0 standing, 1 kneeling, 2 prone
	var burst := 0
	var burst_t := 0.0
	var aim: Unit = null
	var aim_man: Man = null
	var aim_t := 0.0
	var look := 0               # visual variety
	var busy := 0.0             # throwing, digging


class Unit:
	extends RefCounted
	var uid := 0
	var side := 0
	var def: UnitDef
	var pos := Vector2.ZERO
	var prev := Vector2.ZERO
	var alive := true
	var is_tank := false
	var is_building := false
	var hp := 1.0
	var max_hp := 1.0
	var seen := false           # visible to the other side
	var seen_t := 0.0
	var order := "stop"         # stop, move, advance, attack, build, retreat
	var goal := Vector2.ZERO
	var target: Unit = null
	var foe: Unit = null
	var hurt_t := 99.0
	var kills := 0
	var retarget := 0.0

	func radius() -> float:
		return 1.0


class Squad:
	extends Unit
	var men: Array[Man] = []
	var sup := 0.0              # suppression 0..100
	var panic := 0.0
	var gren_cd := 0.0
	var smoke_cd := 0.0
	var site: Building = null
	var queue: Array = []       # construction sites after this one
	var refill := 0.0
	var throw := ""             # grenade or smoke to be thrown on arrival
	var throw_at := Vector2.ZERO
	var fix: Unit = null
	var led := false            # an officer is near
	var reveal := 0.0           # seconds a hidden shooter stays visible

	func strength() -> float:
		var s := 0.0
		for m in men:
			s += m.hp
		return s


class Tank:
	extends Unit
	var yaw := 0.0
	var prev_yaw := 0.0
	var vel := 0.0
	var turret := 0.0           # relative to hull
	var prev_turret := 0.0
	var gun_cd := 1.0
	var mg_cd := 0.0
	var mg_burst := 0
	var mg_t := 0.0
	var mg_foe: Unit = null
	var path: PackedVector2Array
	var pi := 0
	var stuck := 0.0
	var careful := 0.0          # seconds of slow cell-by-cell driving
	var dist := 0.0
	var turning := 0.0
	var wreck_t := 0.0
	var face := NAN             # final heading asked by the player

	func radius() -> float:
		return 2.4


class Building:
	extends Unit
	var bdef: BuildingDef
	var yaw := 0.0
	var progress := 0.0
	var ready := false
	var prop: Dictionary
	var queue: Array = []       # UnitDefs in training
	var train_t := 0.0
	var rally := Vector2.INF
	var cool := 0.0
	var burst := 0
	var burst_t := 0.0
	var workers := 0
	var turret := 0.0           # gun in a pit, relative to the building
	var prev_turret := 0.0

	func radius() -> float:
		return maxf(bdef.half.x, bdef.half.y)


class Point:
	extends RefCounted
	var id := ""
	var pos := Vector2.ZERO
	var r := 13.0
	var owner := -1
	var prog := 0.0             # -1 side 0 ... +1 side 1
	var count := [0, 0]
	var info: Dictionary


class SideState:
	extends RefCounted
	var name := ""
	var res := Vector3(420, 60, 90)
	var tickets := 400.0
	var hq_t := -1.0            # countdown after HQ loss
	var ability_cd := 0.0
	var ability_t := 0.0
	var arty_cd := 30.0
	var recon_cd := 20.0
	var recon_t := 0.0
	var bonus := 1.0
	var lost_men := 0
	var lost_tanks := 0
	var built := 0
	var killed := 0
	var taken := 0              # points captured
	var mods := {}              # lasting changes: equipment, shells, the general. key -> factor
	var buffs: Array = []       # [{t, mods}] passing ones
	var cur := {}               # both multiplied together
	var general := {}           # record from data/generals.json or empty
	var skill_cd := 45.0
	var skill_t := 0.0
	var screen_cd := 0.0
	var free_arty := 0          # strikes that need neither a signal post nor shells
	var allow := {}             # ids and building kinds a mission allows; empty = all
