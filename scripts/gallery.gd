extends Node3D
## Model gallery: every finished model on a turning stand. From the menu or with F6.
## "-- icons=1" renders the pictures for the interface into assets/ui.

var items: Array = []           # [id, title, kind, path, def]
var idx := 0
var stand: Node3D
var cam: Camera3D
var yaw := PI + .62           # models look along -Z
var pitch := .22
var dist := 6.0
var aim_y := 1.0
var spin := true
var model: Node3D
var mats: Array = []
var ap: AnimationPlayer
var clip := 0
var title: Label
var info: Label
var clip_b: Button
var _f := {}
var _pin := 0.0
var scroll := 0.0
const CLIPS := ["idle", "aim", "fire", "walk", "run", "run_low", "kneel_aim", "prone_aim", "crawl", "throw", "reload", "dig", "cower"]


func _ready() -> void:
	Cfg.boot()
	Defs.boot()
	for s in ["ussr", "usa", "germany"]:
		for d: UnitDef in Defs.by_side[s]:
			items.append([d.id, d.title(), d.kind, d.model, d])
		for k in ["hq", "barracks", "shop", "ammo", "fuel", "hospital", "comms", "bunker", "aa", "gun"]:
			var b := Defs.building(s, k)
			items.append([b.id, b.title(), "bld", b.model, b])
	for f in DirAccess.get_files_at("res://assets/models/env"):
		var g := f.trim_suffix(".import")
		if g.ends_with(".glb") and not items.any(func(i): return i[0] == g.get_basename()):
			items.append([g.get_basename(), g.get_basename(), "env", "res://assets/models/env/" + g, null])
	_stage()
	var args := OS.get_cmdline_user_args()
	if args.has("icons=1"):
		_icons()
		return
	if args.has("gens=1"):
		_generals()
		return
	_ui()
	show_item(0)
	for a in args:
		if a.begins_with("gshot="):
			_shots(a.trim_prefix("gshot="))


func _stage() -> void:
	stand = Node3D.new()
	add_child(stand)
	cam = Camera3D.new()
	cam.fov = 32
	add_child(cam)
	var k := DirectionalLight3D.new()
	k.rotation_degrees = Vector3(-38, 175, 0)     # from the front, where the camera starts
	k.light_color = Color(1, .88, .74)
	k.light_energy = 2.6
	k.shadow_enabled = true
	k.directional_shadow_max_distance = 60
	add_child(k)
	var r := DirectionalLight3D.new()
	r.rotation_degrees = Vector3(-24, 20, 0)
	r.light_color = Color(.62, .74, 1)
	r.light_energy = 1.1
	add_child(r)
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(.30, .29, .26)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	e.ambient_light_color = Color(.62, .66, .70)
	e.ambient_light_energy = 1.25
	e.tonemap_mode = Environment.TONE_MAPPER_AGX
	e.tonemap_exposure = 1.25
	e.ssao_enabled = true
	e.adjustment_enabled = true
	e.adjustment_contrast = 1.12
	e.adjustment_saturation = 1.1
	var w := WorldEnvironment.new()
	w.environment = e
	add_child(w)


func _floor(on: bool) -> void:
	var f := MeshInstance3D.new()
	var c := CylinderMesh.new()
	c.top_radius = 9
	c.bottom_radius = 9.2
	c.height = .3
	c.radial_segments = 96
	f.mesh = c
	f.position.y = -.15
	var fm := Art.box_mat(Color(.22, .21, .18), 1.0)
	fm.metallic_specular = 0.0
	f.material_override = fm
	f.visible = on
	f.name = "Floor"
	add_child(f)


func show_item(i: int, icon := false) -> void:
	idx = wrapi(i, 0, items.size())
	for c in stand.get_children():
		c.free()
	mats.clear()
	ap = null
	var it: Array = items[idx]
	var kind: String = it[2]
	stand.rotation.y = 0
	if kind == "inf":
		var n := 1
		var m := Sim.Man.new()
		m.look = 1 + idx
		m.weapon = it[4].weapons[0] if "weapons" in it[4] else "mosin"
		var s := UnitView.Soldier.new()
		stand.add_child(s)
		s.setup(m, it[4])
		ap = s.ap
		model = s
		dist = 4.3
		aim_y = .92
		_clip(clip)
	else:
		model = Art.scene(it[3])
		stand.add_child(model)
		var a := AABB()
		var first := true
		for m in Art.meshes(model):
			var mode := 0
			if kind == "tank":
				mode = 1 if m.name.begins_with("Track") else 2 if m.name.begins_with("Wheels") else 0
			var sm: Material = m.mesh.surface_get_material(0)
			if kind != "env":
				var s := Art.solid(sm, mode)
				if mode > 0:
					var j := Art.meta(it[3].trim_suffix(".glb") + ".json")
					UnitView.TankV.feed(s, j, m.name)
				m.material_override = s
				mats.append(s)
			var b: AABB = m.global_transform * m.get_aabb()
			a = b if first else a.merge(b)
			first = false
		aim_y = a.size.y * .42
		dist = maxf(a.size.x, maxf(a.size.y * 1.3, a.size.z)) * 1.75 + 1.2
	if title:
		title.text = it[1]
		var tr := 0
		for m in Art.meshes(stand):
			for q in m.mesh.get_surface_count():
				tr += m.mesh.surface_get_array_index_len(q) / 3
		info.text = "%s   %d / %d   %d tris" % [it[0], idx + 1, items.size(), tr]
		clip_b.visible = kind == "inf"
	_cam()


func _clip(i: int) -> void:
	clip = wrapi(i, 0, CLIPS.size())
	if ap and ap.has_animation(CLIPS[clip]):
		ap.speed_scale = 1
		ap.play(CLIPS[clip], .2)
		if clip_b:
			clip_b.text = CLIPS[clip]


func _cam() -> void:
	var d := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	cam.look_at_from_position(Vector3(0, aim_y, 0) + d * dist, Vector3(0, aim_y, 0))


func _process(dt: float) -> void:
	if spin:
		yaw += dt * .35
		scroll += dt * 1.6
		for m in mats:
			m.set_shader_parameter("scroll", scroll)
	if ap and not ap.is_playing():
		ap.play(CLIPS[clip])
	if model:
		_cam()


func _ui() -> void:
	_floor(true)
	var l := CanvasLayer.new()
	add_child(l)
	var c := Control.new()
	c.theme = Look.theme()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	l.add_child(c)
	var v := VBoxContainer.new()
	v.position = Vector2(32, 22)
	c.add_child(v)
	title = Look.label("", 46, Look.PAPER, Look.head())
	info = Look.label("", 20, Look.DIM)
	v.add_child(title)
	v.add_child(info)
	v.add_child(Look.label(Loc.t("gal_help"), 18, Look.DIM))
	var h := HBoxContainer.new()
	h.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	h.grow_horizontal = Control.GROW_DIRECTION_BOTH
	h.grow_vertical = Control.GROW_DIRECTION_BEGIN
	h.position.y -= 26
	h.add_theme_constant_override("separation", 10)
	c.add_child(h)
	h.add_child(Look.button("<", func(): show_item(idx - 1), 30, 80))
	clip_b = Look.button("idle", func(): _clip(clip + 1), 24, 160)
	h.add_child(clip_b)
	h.add_child(Look.button(Loc.t("back"), func(): get_tree().change_scene_to_file("res://scenes/main.tscn"), 24, 160))
	h.add_child(Look.button(">", func(): show_item(idx + 1), 30, 80))


func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion and e.button_mask & MOUSE_BUTTON_MASK_LEFT:
		spin = false
		yaw -= e.relative.x * .008
		pitch = clampf(pitch + e.relative.y * .006, -.1, 1.35)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			dist = maxf(1.0, dist * .9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			dist = minf(60, dist * 1.1)
	elif e is InputEventScreenTouch:
		if e.pressed:
			_f[e.index] = e.position
		else:
			_f.erase(e.index)
			_pin = 0
	elif e is InputEventScreenDrag:
		_f[e.index] = e.position
		if _f.size() == 2:
			var k := _f.values()
			var d: float = k[0].distance_to(k[1])
			if _pin > 0:
				dist = clampf(dist * _pin / maxf(d, 1), 1, 60)
			_pin = d
	elif e is InputEventKey and e.pressed:
		match e.physical_keycode:
			KEY_LEFT: show_item(idx - 1)
			KEY_RIGHT: show_item(idx + 1)
			KEY_SPACE: spin = not spin
			KEY_ESCAPE: get_tree().change_scene_to_file("res://scenes/main.tscn")


func _shots(f: String) -> void:
	spin = false
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="):
			only = a.trim_prefix("only=")
	for i in items.size():
		if items[i][2] == "env" or not ResourceLoader.exists(items[i][3]) or only != "" and not Array(only.split(",")).any(func(o): return items[i][0].contains(o)):
			continue
		show_item(i)
		yaw = PI + .62
		for k in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s_%s.png" % [f, items[i][0]])
	get_tree().quit()


## Portraits of the generals: our own soldier models without a gun, from the chest up.
func _generals() -> void:
	const BODY := {"infantry": "09", "artillery": "09", "tanks": "10", "air": "10", "engineer": "05", "supply": "01", "recon": "04", "defence": "03"}
	spin = false
	var vp := SubViewport.new()
	vp.size = Vector2i(468, 528)
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	for c in get_children():
		if c is Light3D or c is WorldEnvironment or c == cam or c == stand:
			c.reparent(vp)
	cam.current = true
	cam.fov = 22
	Profile.boot("user://shot.cfg")
	for g in Profile.generals:
		for c in stand.get_children():
			c.free()
		var n := int(g.id.right(2))
		var pre: String = {"ussr": "ussr", "usa": "usa", "germany": "ger"}[g.army]
		var def: UnitDef = Defs.units["%s_inf_%s" % [pre, BODY[g.branch]]].duplicate()
		def.engineer = false
		var m := Sim.Man.new()
		m.look = (n * 5 + pre.length()) % 6
		m.weapon = ""
		var s := UnitView.Soldier.new()
		stand.add_child(s)
		s.setup(m, def)
		s.ap.play("idle")
		s.ap.seek(.3 * n, true)
		s.ap.pause()
		var a := PI + (.42 if n % 2 else -.42)
		cam.look_at_from_position(Vector3(sin(a) * 1.95, 1.62, cos(a) * 1.95), Vector3(0, 1.52, 0))
		for k in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.resize(156, 176, Image.INTERPOLATE_LANCZOS)
		im.save_png("res://assets/ui/%s.png" % g.id)
	print("generals done")
	get_tree().quit()


func _icons() -> void:
	var only := ""
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="):
			only = a.trim_prefix("only=")
	spin = false
	var vp := SubViewport.new()
	vp.size = Vector2i(480, 320)
	vp.transparent_bg = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	for c in [stand, cam]:
		c.reparent(vp)
	for c in get_children():
		if c is Light3D or c is WorldEnvironment:
			c.reparent(vp)
	cam.current = true
	for i in items.size():
		var it: Array = items[i]
		if it[2] == "env" or not ResourceLoader.exists(it[3]) or only != "" and not Array(only.split(",")).any(func(o): return it[0].contains(o)) or OS.get_cmdline_user_args().has("new=1") and FileAccess.file_exists("res://assets/ui/%s.png" % it[0]):
			continue
		clip = 1
		show_item(i)
		yaw = PI + .62
		if it[2] == "inf":
			dist = 2.9
			aim_y = 1.12
			yaw = PI + .45
			pitch = .06
		elif it[2] == "tank":
			pitch = .16
			dist *= .80
			aim_y *= 1.05
		else:
			pitch = .42
			dist *= .92
		_cam()
		for k in 3:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var im := vp.get_texture().get_image()
		im.resize(240, 160, Image.INTERPOLATE_LANCZOS)
		im.save_png("res://assets/ui/%s.png" % it[0])
		if it[0] == "ussr_tank_04":
			vp.size = Vector2i(1024, 1024)
			vp.transparent_bg = false
			dist *= 1.18
			for k in 3:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			im = vp.get_texture().get_image()
			im.resize(512, 512, Image.INTERPOLATE_LANCZOS)
			im.save_png("res://assets/ui/icon.png")
			vp.size = Vector2i(480, 320)
			vp.transparent_bg = true
	print("icons done")
	get_tree().quit()
