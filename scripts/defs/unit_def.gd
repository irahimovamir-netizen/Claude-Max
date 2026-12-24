class_name UnitDef
extends Resource
## One unit type. Art connects through `model` only: swap the file, combat code stays the same.

@export var id := ""
@export_enum("ussr", "usa", "germany") var side := "ussr"
@export_enum("tank", "inf") var kind := "inf"
@export var name_ru := ""
@export var name_en := ""
@export var hint_ru := ""
@export var hint_en := ""
@export_file("*.glb") var model := ""
## manpower, ammo, fuel
@export var cost := Vector3i(100, 0, 0)
@export var limit := 5
@export var train_time := 10.0
@export var speed := 4.0
@export var sight := 58.0
## kind of building needed besides the producer
@export var needs := ""
@export_group("Tank")
@export var hp := 100.0
@export var damage := 0.0
@export var reload := 5.0
@export var pen := 0.0
## front, side, rear, mm
@export var armor := Vector3.ZERO
@export var gun_range := 78.0
@export var accuracy := 1.0
@export var turret_speed := 32.0
@export var turn_speed := 38.0
@export var heavy := false
## degrees each way for a gun without a turret, 0 = turret
@export var arc := 0.0
## the main gun sits in the hull although there is a turret
@export var hull_gun := false
@export_group("Infantry")
@export var men := 5
## weapon per man, keys of data/weapons.json
@export var weapons: PackedStringArray = []
@export var grenade := 0.0
@export var smoke := false
@export var engineer := false
@export_enum("rifle", "assault", "mg", "sniper", "sapper", "mortar", "at", "medic", "officer", "crew") var role := "rifle"
@export var stealth := false


func title() -> String:
	return name_ru if Loc.ru else name_en


func hint() -> String:
	return hint_ru if Loc.ru else hint_en
