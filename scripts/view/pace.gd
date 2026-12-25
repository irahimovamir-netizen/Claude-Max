class_name Pace
extends Node
## Keeps the chosen frame rate (30 or 60). When the video card is too slow, the 3D picture gets
## a little coarser instead of the movement getting jerky; when there is room again, it sharpens.
## The interface always stays sharp.

const LOW := .55                # never below this share of the full resolution
static var base := 1.0          # what the graphics setting asks for
var _t := 0.0
var _n := 0
var _gpu := 0.0
var _good := 0
var _last := 0


static func apply() -> void:
	Engine.max_fps = 30 if Cfg.v.fps == 30 else 60


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)


func _process(_d: float) -> void:
	var now := Time.get_ticks_usec()
	var dt := (now - _last) / 1e6
	_last = now
	if dt > .5:                      # loading or the app was asleep: not a measure of speed
		_t = 0; _n = 0; _gpu = 0
		return
	_t += dt
	_n += 1
	_gpu += RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
	if _t < 1.0:
		return
	var vp := get_viewport()
	var gpu := _gpu / _n
	var want := float(Engine.max_fps)
	var hz := DisplayServer.screen_get_refresh_rate()
	if hz > 20:                      # a 50 Hz screen shows 50, that is not slow
		want = minf(want, hz)
	var s := next(vp.scaling_3d_scale, base, _n / _t, want, gpu)
	_t = 0; _n = 0; _gpu = 0
	if s > vp.scaling_3d_scale:      # sharpen only after five good seconds in a row
		_good += 1
		if _good < 5:
			return
	_good = 0
	if absf(s - vp.scaling_3d_scale) > .001:
		vp.scaling_3d_scale = s


## New share of the resolution. gpu: milliseconds of the video card per frame, 0 when the device cannot tell.
static func next(s: float, top: float, fps: float, want: float, gpu: float) -> float:
	var room := 1000.0 / want
	if fps < want * .92:
		# a slow processor is not helped by a coarser picture
		return maxf(minf(LOW, top), s - .06) if gpu <= 0 or gpu > room * .6 else s
	if s < top and gpu > 0 and gpu < room * .55:
		return minf(top, s + .04)
	return s
