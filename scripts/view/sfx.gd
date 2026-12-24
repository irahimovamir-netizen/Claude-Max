extends Node
## Sounds: voice pool, delay by distance (340 m/s), pitch +-5 %, deafness after a near blast.

const N := {"rifle": 5, "mg_ussr": 5, "mg_ger": 5, "smg": 5, "tank_mg": 5, "tank": 4, "tank_heavy": 4, "explosion": 4, "explosion_far": 4, "ricochet": 4, "armor": 4, "dirt": 4, "step": 4, "hammer": 4, "bolt": 4, "collapse": 2}
const VOL := {"rifle": 0.0, "mg_ussr": -1.0, "mg_ger": -2.0, "smg": -4.0, "tank_mg": -2.0, "tank": 7.0, "tank_heavy": 9.0, "explosion": 7.0, "explosion_far": 2.0, "ricochet": -7.0, "armor": 2.0, "dirt": -11.0, "step": -19.0, "hammer": -9.0, "bolt": -17.0, "collapse": 5.0, "reload": -10.0}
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
			bank[k].append(load("res://assets/audio/%s_%d.wav" % [k, i]))
	bank["reload"] = [load("res://assets/audio/reload.wav")]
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
	amb = _loop("ambience.ogg", "Ambience", -4)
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
		best.pitch_scale = randf_range(.95, 1.05)
		best.set_meta("w", loud)
		best.play()
	queue = rest
