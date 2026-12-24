class_name BuildingDef
extends Resource

@export var id := ""
@export_enum("ussr", "germany") var side := "ussr"
@export_enum("hq", "shop", "ammo", "fuel", "bunker") var kind := "hq"
@export var name_ru := ""
@export var name_en := ""
@export var hint_ru := ""
@export var hint_en := ""
@export_file("*.glb") var model := ""
@export var hp := 1000.0
@export var cost := Vector3i.ZERO
@export var build_time := 30.0
## per minute: manpower, ammo, fuel
@export var income := Vector3.ZERO
@export var half := Vector2(5, 4)


func title() -> String:
	return name_ru if Loc.ru else name_en


func hint() -> String:
	return hint_ru if Loc.ru else hint_en
