class_name Pace
extends RefCounted
## The frame rate the player chose: 30 or 60. It never touches the graphics quality.


static func apply() -> void:
	Engine.max_fps = 30 if Cfg.v.fps == 30 else 60
