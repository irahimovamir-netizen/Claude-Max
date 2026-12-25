extends Node
## Sounds: voice pool, delay by distance (340 m/s), pitch +-5 %, deafness after a near blast.

## Variants of each sound and its level. One shot is one sound: bursts are made by the fire rate of the weapon.
const N := {"rifle": 5, "garand": 5, "sniper": 5, "carbine": 5, "pistol": 5, "smg": 5, "thompson": 5, "stg44": 5, "mg_ussr": 5, "mg_ger": 5, "m1919": 5, "tank_mg": 5,
	"ptrd": 4, "cannon_s": 4, "tank": 4, "tank_heavy": 4, "mortar": 4, "rocket": 4, "faust": 4, "explosion": 4, "grenade": 4, "explosion_far": 4, "ricochet": 4, "armor": 4, "dirt": 4,
	"step": 4, "step_stone": 4, "step_rubble": 4, "gear": 4, "hammer": 4, "dig": 4, "bolt": 4, "ping": 4, "collapse": 2, "reload": 1, "whistle": 1, "engine_start": 1}
const VOL := {"rifle": 1.0, "garand": 1.0, "sniper": 2.0, "carbine": -2.0, "pistol": -4.0, "smg": -3.0, "thompson": -2.0, "stg44": -1.0, "mg_ussr": 0.0, "mg_ger": -1.0, "m1919": 0.0, "tank_mg": -1.0,
	"ptrd": 4.0, "cannon_s": 3.0, "tank": 8.0, "tank_heavy": 10.0, "mortar": 2.0, "rocket": 4.0, "faust": 3.0, "explosion": 8.0, "grenade": 4.0, "explosion_far": 2.0, "ricochet": -8.0, "armor": 3.0, "dirt": -10.0,
	"step": -15.0, "step_stone": -14.0, "step_rubble": -14.0, "gear": -21.0, "hammer": -8.0, "dig": -10.0, "bolt": -14.0, "ping": -12.0, "collapse": 5.0, "reload": -8.0, "whistle": -4.0, "engine_start": -1.0}
var bank := {}
var pool: Array[AudioStreamPlayer3D] = []
var ui: AudioStreamPlayer
var music: AudioStreamPlayer
var amb: AudioStreamPlayer
var queue: Array = []
var ear := Vector3.ZERO
var time := 0.0
var deaf := 0.0
var _low: AudioEffectLowPassFilter
var on := true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	on = DisplayServer.get_name() != "headless"
	if not on:
		return
	Cfg.boot()
	for b in ["Battle", "Voices", "Music", "Ambience"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
		AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	_low = AudioEffectLowPassFilter.new()
	_low.cutoff_hz = 20000
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Battle"), _low)
	var c := AudioEffectCompressor.new()
	c.threshold = -12
	c.ratio = 3
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Battle"), c)
	for k in N:
		bank[k] = []
		for i in N[k]:
			bank[k].append(load("res://assets/audio/" + (k if N[k] == 1 else "%s_%d" % [k, i]) + ".wav"))
	for id in Defs.units:                        # every tank has its own gun
		if Defs.units[id].kind == "tank" and ResourceLoader.exists("res://assets/audio/gun_%s_0.wav" % id):
			bank["gun_" + id] = []
			for i in 3:
				bank["gun_" + id].append(load("res://assets/audio/gun_%s_%d.wav" % [id, i]))
	for i in 16 if Cfg.phone else 32:
		var p := AudioStreamPlayer3D.new()
		p.bus = "Battle"
		p.unit_size = 22
		p.max_distance = 420
		p.attenuation_filter_cutoff_hz = 7000
		p.attenuation_filter_db = -22
		p.max_db = 6
		add_child(p)
		pool.append(p)
	ui = AudioStreamPlayer.new()
	ui.bus = "Voices"
	ui.max_polyphony = 4
	add_child(ui)
	music = _loop("music.ogg", "Music", -6)
	amb = _loop("ambience.ogg", "Ambience", -10)
	apply()


func _loop(f: String, bus: String, db: float) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	var s: AudioStreamOggVorbis = load("res://assets/audio/" + f)
	s.loop = true
	p.stream = s
	p.bus = bus
	p.volume_db = db
	add_child(p)
	return p


func apply() -> void:
	if not on:
		return
	for b in ["battle", "voices", "music", "ambience"]:
		var i := AudioServer.get_bus_index(b.capitalize())
		AudioServer.set_bus_volume_db(i, linear_to_db(maxf(.0001, Cfg.v[b])))
		AudioServer.set_bus_mute(i, Cfg.v[b] < .01)


func mood(menu: bool) -> void:
	if not on:
		return
	if not amb.playing:
		amb.play()
	if menu and not music.playing:
		music.play()
	var t := create_tween()
	t.tween_property(music, "volume_db", -6.0 if menu else -16.0, 2.0)


## The gun of this very tank; a gun without its own record sounds like its calibre.
func cannon(df: Resource, at: Vector3) -> void:
	var own: String = "gun_" + df.id
	if bank.has(own):
		play(own, at, 6.0 if df.damage < 100 else 8.0 if df.damage < 175 else 10.0 if df.damage < 300 else 12.0)
	else:
		play("cannon_s" if df.damage < 100 else "tank_heavy" if df.damage >= 175 else "tank", at, 3.0 if df.damage > 300 else 0.0)


func play(k: String, at: Vector3, db := 0.0) -> void:
	if not on or not bank.has(k):
		return
	var d := ear.distance_to(at)
	if d > 380 or (VOL.get(k, 0.0) < -8 and d > 70):
		return
	if queue.size() < 60:
		queue.append([time + d / 340.0, k, at, db])


func click(k := "ui_click") -> void:
	if on:
		ui.stream = load("res://assets/audio/%s.wav" % k)
		ui.play()


func daze() -> void:
	deaf = 1.5


func _process(dt: float) -> void:
	time += dt
	if not on:
		return
	deaf = maxf(0, deaf - dt)
	_low.cutoff_hz = lerpf(20000, 420, clampf(deaf / 1.2, 0, 1))
	if queue.is_empty():
		return
	var rest := []
	for q in queue:
		if q[0] > time:
			rest.append(q)
			continue
		var best: AudioStreamPlayer3D = null
		var quiet := 1e9
		for p in pool:
			if not p.playing:
				best = p
				break
			var w: float = p.get_meta("w", 0.0) - p.get_playback_position() * 12
			if w < quiet:
				quiet = w
				best = p
		var loud: float = VOL.get(q[1], 0.0) + q[3] - ear.distance_to(q[2]) * .12
		if best.playing and loud < quiet:
			continue
		best.stream = bank[q[1]].pick_random()
		best.position = q[2]
		best.volume_db = VOL.get(q[1], 0.0) + q[3]
		best.pitch_scale = randf_range(.985, 1.015) if q[1].begins_with("gun_") else randf_range(.95, 1.05)
		best.set_meta("w", loud)
		best.play()
	queue = rest
