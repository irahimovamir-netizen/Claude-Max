class_name BuildingDef
extends Resource

@export var id := ""
@export_enum("ussr", "usa", "germany") var side := "ussr"
@export_enum("hq", "shop", "ammo", "fuel", "bunker", "barracks", "hospital", "comms", "aa", "gun") var kind := "hq"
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
@export_group("Gun")
@export var damage := 0.0
@export var pen := 0.0
@export var reload := 5.0
@export var gun_range := 78.0
@export var accuracy := 1.0
## degrees each way
@export var arc := 60.0
## shells in a clip of an automatic gun
@export var clip := 0


func armed() -> bool:
	return kind == "bunker" or damage > 0


func title() -> String:
	return name_ru if Loc.ru else name_en


func hint() -> String:
	return hint_ru if Loc.ru else hint_en
