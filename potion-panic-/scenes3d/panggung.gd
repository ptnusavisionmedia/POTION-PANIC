extends Node3D
## Seluruh tampilan 3D. Control di main.gd hanya jadi area sentuh tak terlihat;
## tiap Control punya "kembaran" 3D di sini yang mengikuti posisi, teks, dan warnanya.
const Benda = preload("res://scenes3d/benda.gd")
const Bentuk = preload("res://scenes3d/bentuk.gd")
const Pelanggan = preload("res://scenes3d/pelanggan.gd")
const Hidup = preload("res://scenes3d/hidup.gd")
const BATANG = preload("res://scenes3d/batang.gdshader")
var actors := {}  # cetakan pelanggan, dibangun sekali lalu digandakan

const FOV := 31.0  # sudut pandang; makin kecil ruangan terlihat makin dekat
const COUNTER_HEIGHT := 0.76  # bidang untuk pajangan, sisakan bahu pelanggan di atas meja
const HALF_TAN := 0.277325  # tan(FOV/2)
class View:  # dipakai juga oleh kelas-kelas di dalam berkas ini
	static var K := 2.0 * 0.277325 / 720.0  # satuan dunia per piksel kanvas pada jarak 1
var view_zoom := 1.0  # layar main diperbesar; kamera ikut mendekat
const UI_DEPTH := 4.0
const OVER_DEPTH := 2.6
const INK := Color("24162B")
const HD := 2  # tulisan dicetak dua kali lebih besar lalu dikecilkan, supaya tajam di layar penuh
const LOCKED := Color("54466E")
const FONT = preload("res://assets/font/Ramuan.ttf")
const GLOW = preload("res://scenes3d/cahaya.gdshader")
const SHADOW = preload("res://scenes3d/bayang.gdshader")
const CURTAIN = preload("res://scenes3d/tirai.gdshader")
const SPOT = preload("res://scenes3d/sorot.gdshader")
## Tinggi titik (satuan 1/100) yang dipaskan ke tengah kotak, supaya potongan tebal tidak tampak bergeser.
const FACE := {"button": 7.0, "round": 6.0, "ribbon": 8.0, "paper": 6.0, "panel": 4.0, "bubble": 4.0, "pill": 3.0, "dot": 3.0, "pad": 1.0}

const CHAPTER_LOOK := [
	{},
	{"wall": "c2B6A78", "brick": "c3A8490", "brick_light": "c569EA4"},
	{"wall": "c37317A", "brick": "c4A4688", "brick_light": "c645C9C", "wood": "c94506A"},
]

var main: Control
var cam := Camera3D.new()
var room: Node3D
var room_look := -1
var shade: MeshInstance3D
var lanterns: Array = []
var bunting: Array = []
var scenes := {}
var clock := 0.0
var pop := true  # layar baru: bagian-bagiannya muncul membesar bergantian
var shake := 0.0
var glints: Array = []  # cahaya di ruangan yang berdenyut


class Twin extends Node3D:
	var ctl: Control
	var sync := Callable()
	var mode := "ui"  # "ui" di depan kamera, "y" di atas bidang datar, "z" di bidang tegak
	var plane := 0.0
	var depth := 4.0
	var anchor := Vector2(0.5, 0.5)
	var unit := 1.0
	var stage: Node3D
	var age := -1.0  # negatif = tanpa animasi muncul

	func _process(delta: float) -> void:
		if age >= 0.0:
			age += delta
		place()

	## Geser anak setinggi z supaya di layar tetap tepat di tengah kotak (perspektif mendorongnya ke luar).
	func centred(z: float) -> Vector3:
		return Vector3(-position.x * z / depth, -position.y * z / depth, z)

	func grown() -> float:
		if age < 0.0:
			return 1.0
		var u := (age - float(ctl.get_meta("delay", 0.0)) - clampf(ctl.global_position.y / 720.0, 0.0, 1.0) * 0.14) / 0.30
		if u >= 1.0:
			age = -1.0
			return 1.0
		u = clampf(u, 0.0, 1.0) - 1.0
		return maxf(0.001, 1.0 + 2.4 * u * u * u + 1.4 * u * u)

	func place() -> void:
		if not is_instance_valid(ctl):
			return
		visible = ctl.is_visible_in_tree()
		if not visible:
			return
		var xf := ctl.get_global_transform()
		var p: Vector2 = xf * (ctl.size * anchor)
		var zoom: float = xf.get_scale().x
		var d := depth
		if mode == "ui":
			position = stage.ui_local(p, depth)
		else:
			var hit: Array = stage.hit(p, mode, plane)
			position = hit[0]
			d = hit[1]
		scale = Vector3.ONE * maxf(0.0001, View.K * d * ctl.size.y * zoom / unit * grown())
		if sync.is_valid():
			sync.call()


class Burst extends Node3D:
	var bits: Array = []
	var age := 0.0
	var gravity := -3.0
	var life := 1.0

	func _process(delta: float) -> void:
		age += delta
		if age >= life:
			queue_free()
			return
		for b in bits:
			b.vel.y += gravity * delta
			b.node.position += b.vel * delta
			b.node.rotation += b.spin * delta
			b.node.scale = Vector3.ONE * b.size * clampf((life - age) / (life * 0.35), 0.001, 1.0) * minf(1.0, age * 9.0)


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("2B2140")
	add_child(env)
	if OS.has_feature("mobile") or "hemat" in OS.get_cmdline_user_args():
		_lighten()
	set_sharp(main.save.settings.sharp)
	# Semua Control hanya area sentuh tak terlihat, jadi lapisan 2D tidak perlu digambar sama sekali.
	RenderingServer.viewport_set_disable_2d(get_viewport().get_viewport_rid(), true)
	cam.position = Vector3(0, 7.2, 13.0)
	add_child(cam)
	cam.look_at(Vector3(0, 1.14, 0))
	cam.current = true
	get_viewport().size_changed.connect(_fit)
	_fit()
	shade = _soft(CURTAIN, Color.WHITE)
	shade.material_override.render_priority = -1
	cam.add_child(shade)
	shade.position = Vector3(0, 0, -5.0)
	shade.scale = Vector3(16, 9, 1)
	_dust()
	var bench := spawn("bench")
	bench.scale.x = 1.4  # meja layan dan lantai sampai ke tepi layar lebar
	bench.scale.y = COUNTER_HEIGHT
	add_child(bench)
	warm_up()


## HP: warna toon dihitung per titik model (bukan per piksel) dan tanpa pola serat. Di Galaxy A53
## level paling ramai naik dari 35 ke 75 FPS. Model kecil di layar juga memakai versi yang lebih ringan.
func _lighten() -> void:
	var shader: Shader = preload("res://scenes3d/karakter.gdshader")
	shader.code = shader.code.replace("shader_type spatial;", "shader_type spatial;\n#define HEMAT")
	get_viewport().mesh_lod_threshold = 4.0


## Jernih = tepi dihaluskan (berat untuk GPU); Mulus = tanpa penghalus, FPS lebih tinggi.
func set_sharp(on: bool) -> void:
	var best := Viewport.MSAA_2X if OS.has_feature("mobile") else Viewport.MSAA_4X
	get_viewport().msaa_3d = best if on else Viewport.MSAA_DISABLED


func _fit() -> void:
	# Layar lebih sempit dari 16:9: kunci lebar, supaya tidak ada yang terpotong.
	var v := get_viewport().get_visible_rect().size
	if v.x / v.y < 16.0 / 9.0 - 0.001:
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.fov = rad_to_deg(atan(HALF_TAN * 16.0 / 9.0)) * 2.0
	else:
		cam.keep_aspect = Camera3D.KEEP_HEIGHT
		cam.fov = rad_to_deg(atan(HALF_TAN / view_zoom)) * 2.0
	View.K = 2.0 * HALF_TAN / view_zoom / 720.0


func set_view_zoom(value: float) -> void:
	view_zoom = value
	_fit()


# ---------------------------------------------------------------- posisi

func ui_local(p: Vector2, depth: float) -> Vector3:
	var v := get_viewport().get_visible_rect().size
	return Vector3((p.x - v.x / 2.0) * View.K * depth, (v.y / 2.0 - p.y) * View.K * depth, -depth)


## [titik dunia, jarak sepanjang sumbu pandang]
func hit(p: Vector2, axis: String, value: float) -> Array:
	var ray := cam.transform.basis * ui_local(p, 1.0)
	var t: float = (value - cam.position.y) / ray.y if axis == "y" else (value - cam.position.z) / ray.z
	return [cam.position + ray * t, t]


# ---------------------------------------------------------------- latar

func set_room(background: String, dim_ui: bool) -> void:
	var chapter := 0
	if background.begins_with("bg_shop_ch"):
		chapter = int(background.right(1)) - 1
	shade.material_override.set_shader_parameter("dim", 0.40 if dim_ui else 0.0)
	shake = 0.0
	get_tree().call_group("burst", "queue_free")
	if chapter == room_look:
		return
	room_look = chapter
	if room:
		room.queue_free()
	lanterns.clear()
	bunting.clear()
	glints.clear()
	room = spawn("shop", 0.96, CHAPTER_LOOK[chapter])
	room.position = Vector3(0, 0, -2.6)
	room.scale = Vector3(1.4, 1.0, 1.0)
	add_child(room)
	var walls := room.find_child("Room*", true, false) as Node3D
	if walls:  # sambungan kiri dan kanan supaya layar HP yang lebar tidak bercelah
		for side in [-15.85, 15.85]:
			var more: Node3D = walls.duplicate()
			more.position.x += side
			walls.get_parent().add_child(more)
	var counter := room.find_child("Counter*", true, false)
	if counter:
		counter.visible = false
	var lamp: Node3D = room.find_child("Lantern*", true, false)
	if lamp:
		lamp.visible = false
		for x in [-2.35, 2.35] if chapter < 2 else [-5.4, -2.35, 2.35, 5.4]:
			var copy: Node3D = lamp.duplicate()
			copy.visible = true
			copy.position = Vector3(x / 1.4, 5.7, 3.6)
			copy.scale = Vector3(1.0 / 1.4, 1.0, 1.0)
			room.add_child(copy)
			lanterns.append(copy)
			var halo := _soft(GLOW, Color(1.0, 0.72, 0.28, 0.55))
			halo.position = Vector3(0, -1.3, 0.1)
			halo.scale = Vector3.ONE * 3.4
			copy.add_child(halo)
			glints.append(halo)
	for spot in [[Vector3(0.45, 3.9, -2.7), 5.5, Color(0.62, 0.72, 1.0, 0.42)], [Vector3(-4.1, 3.2, -2.3), 5.0, Color(1.0, 0.45, 0.85, 0.16)],
			[Vector3(4.1, 3.2, -2.3), 5.0, Color(0.35, 0.8, 1.0, 0.16)]]:
		var light := _soft(GLOW, spot[2])
		light.position = spot[0]
		light.scale = Vector3.ONE * spot[1]
		room.add_child(light)
	if chapter == 2:  # bendera festival
		var colors := ["E4586E", "F2B84B", "5AD1C8", "A77BF3"]
		for i in 26:
			var flag := _fx("flag", Color(colors[i % 4]))
			var u := i / 25.0
			flag.position = Vector3(-7.5 + 15.0 * u, 4.95 - sin(u * PI * 4.0) * sin(u * PI * 4.0) * 0.35, 3.9)
			room.add_child(flag)
			bunting.append(flag)


func _process(delta: float) -> void:
	clock += delta
	for i in lanterns.size():
		lanterns[i].rotation.z = sin(clock * 1.3 + i * 2.0) * 0.07
	for i in bunting.size():
		bunting[i].rotation.x = sin(clock * 2.0 + i * 0.7) * 0.25
	for i in glints.size():
		glints[i].scale = Vector3.ONE * (3.3 + 0.16 * sin(clock * 5.0 + i * 1.9) + 0.10 * sin(clock * 11.0 + i))
	shake = maxf(0.0, shake - delta * 2.2)
	cam.h_offset = sin(clock * 71.0) * shake * shake * 0.035
	cam.v_offset = sin(clock * 57.0) * shake * shake * 0.03


# ---------------------------------------------------------------- pabrik model

## Siapkan model di awal, supaya tidak tersendat saat pertama kali muncul.
func warm_up() -> void:
	var start := Time.get_ticks_msec()
	var ids := ["cauldron", "ladle", "crate", "board", "bin", "book", "coin", "heart", "star", "logo", "shop", "ico_pause", "ico_star",
		"ico_star_empty", "ico_lock", "ico_angry", "ico_hourglass", "ing_mushroom", "ing_mint", "ing_phoenix", "ing_crystal", "ing_bone",
		"ing_bone_chopped", "ing_slime", "ing_flower", "ing_root", "ing_dew", "ing_scale"]
	for key in Benda.POTIONS:
		ids.append("potion_" + key)
	for id in ids:
		_template(id, 1.0, {})
	for who in Pelanggan.SPEC:
		actors[who] = Pelanggan.create(who)
	print("model siap dalam %d ms" % (Time.get_ticks_msec() - start))


func actor(who: String) -> Node3D:
	if not actors.has(who):
		actors[who] = Pelanggan.create(who)
	return actors[who].duplicate()


func _exit_tree() -> void:
	for node in actors.values() + scenes.values():
		node.free()
	actors.clear()
	scenes.clear()


func _template(id: String, dim: float, remap: Dictionary) -> Node3D:
	var key := "%s|%.2f|%d" % [id, dim, remap.hash()]
	if not scenes.has(key):
		scenes[key] = Benda.make(id, remap, dim)
	return scenes[key]


func spawn(id: String, dim := 1.0, remap := {}) -> Node3D:
	return _template(id, dim, remap).duplicate()


## Bidang lembut (cahaya, bayangan, tirai) dengan shader sendiri.
func _soft(shader: Shader, tint: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = QuadMesh.new()
	var m := ShaderMaterial.new()
	m.shader = shader
	if not shader in [CURTAIN, SPOT]:
		m.set_shader_parameter("tint", tint)
	node.material_override = m
	return node


## Bidang lembut yang rebah di lantai.
func _floor_soft(shader: Shader, tint: Color, wide: Vector2) -> MeshInstance3D:
	var node := _soft(shader, tint)
	node.rotation.x = -PI / 2.0
	node.position.y = 0.02
	node.scale = Vector3(wide.x, wide.y, 1.0)
	return node


## Debu berkilau yang melayang pelan di ruangan.
func _dust() -> void:
	var p := CPUParticles3D.new()
	var mesh := QuadMesh.new()
	mesh.size = Vector2(0.17, 0.17)
	var m := ShaderMaterial.new()
	m.shader = GLOW
	mesh.material = m
	p.mesh = mesh
	p.amount = 34
	p.lifetime = 9.0
	p.preprocess = 9.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(7.5, 2.4, 0.8)
	p.position = Vector3(0, 2.6, -0.4)
	p.direction = Vector3(0.4, 1, 0)
	p.spread = 60.0
	p.gravity = Vector3.ZERO
	p.initial_velocity_min = 0.05
	p.initial_velocity_max = 0.22
	p.scale_amount_min = 0.4
	p.scale_amount_max = 1.2
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.3, 0.7, 1.0])
	fade.colors = PackedColorArray([Color(1, 0.85, 0.5, 0), Color(1, 0.85, 0.5, 0.9), Color(1, 0.6, 0.95, 0.8), Color(1, 0.6, 0.95, 0)])
	p.color_ramp = fade
	add_child(p)


func _quad(color: Color) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := QuadMesh.new()
	mesh.size = Vector2.ONE
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = color
	m.render_priority = 4
	mesh.material = m
	node.mesh = mesh
	return node


var flats := {}


## Warna polos tembus pandang untuk asap pengganggu.
func _flat(color: Color) -> StandardMaterial3D:
	var key := color.to_html()
	if not flats.has(key):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = color
		flats[key] = m
	return flats[key]


## Model efek dengan warna "tint" tertentu.
func _fx(id: String, color: Color) -> Node3D:
	return spawn("fx_" + id, 1.0, {"tint": "c" + color.to_html(false)})

## Ukuran dasar potongan UI di benda.gd (1 satuan = 100 px).
const PIECES := {"button": Vector2(2.0, 1.0), "panel": Vector2(2.4, 1.3), "paper": Vector2(4.0, 3.0),
	"ribbon": Vector2(4.0, 0.9), "bubble": Vector2(2.4, 0.62), "dot": Vector2(0.3, 0.3), "round": Vector2(1.0, 1.0), "pad": Vector2(1.0, 1.0)}
var sources := {}


## Mesh potongan UI seukuran "px", direnggangkan seperti 9-slice. Mengembalikan [mesh, skala simpul].
func _piece(kind: String, px: Vector2, color: Color) -> Array:
	var base: Vector2 = PIECES[kind]
	var target := px / 100.0
	var s := minf(target.x / base.x, target.y / base.y)
	if not kind in ["dot", "round"]:  # yang bulat diperbesar utuh, yang lain direnggangkan
		s = minf(1.0, s)
	var size := target / s
	var key := "%s|%.2f|%.2f|%s" % [kind, size.x, size.y, color.to_html(false)]
	if not sources.has(key):
		var source := _template("ui_" + kind, 1.0, {"tint": "c" + color.to_html(false)}).get_child(0) as MeshInstance3D
		var arrays := source.mesh.surface_get_arrays(0)
		var grow := (size - base) / 2.0
		var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in verts.size():
			var v := verts[i]
			if absf(v.x) > 0.001:
				v.x += signf(v.x) * grow.x
			if absf(v.y) > 0.001:
				v.y += signf(v.y) * grow.y
			verts[i] = v
		arrays[Mesh.ARRAY_VERTEX] = verts
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		sources[key] = mesh
	return [sources[key], 100.0 * s]


func _part() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.material_override = Bentuk.material
	return node

# ---------------------------------------------------------------- kembaran Control

func _twin(ctl: Control, mode: String, bump: float) -> Twin:
	bump += float(ctl.get_meta("front", 0.0))  # lapisan tutorial berada di depan tombol lain
	var twin := Twin.new()
	twin.ctl = ctl
	twin.stage = self
	twin.mode = mode
	var level := 0
	var over := false
	var up := ctl.get_parent()
	while up is Control and up != main:
		bump += float(up.get_meta("front", 0.0))
		level += 1
		if up == main.overlay:
			over = true
		up = up.get_parent()
	if ctl == main.overlay:
		over = true
	twin.depth = (OVER_DEPTH if over else UI_DEPTH) - 0.012 * level - bump
	if mode == "ui" and pop and ctl != main.overlay:
		twin.age = 0.0
	if mode == "ui":
		cam.add_child(twin)
	else:
		add_child(twin)
	ctl.tree_exiting.connect(func():
		if is_instance_valid(twin):
			twin.queue_free())
	return twin


## Tombol, papan, dan panel; teksnya huruf 3D, ikonnya model (meta "icon"). Meta "bump" < 0 = di belakang.
func slab(ctl: Control) -> void:
	var lift: float = ctl.get_meta("bump", 0.06 if ctl.get_parent() is Panel else 0.0)
	var twin := _twin(ctl, "ui", lift)
	twin.unit = maxf(1.0, ctl.size.y)
	var body := _part()
	var kind: String = ctl.get_meta("ui", "button" if ctl is Button else "panel")
	var text := _label3d(twin.depth < 3.0) if ctl is Button else null
	twin.add_child(body)
	if text:
		twin.add_child(text)
	var state := {"size": Vector2.ZERO, "press": 0.0, "color": Color(0, 0, 0, 0), "base": 1.0, "icon": "", "iconnode": null, "medal": null}
	if ctl is Button:
		ctl.pressed.connect(func(): state.press = 1.0)
	twin.sync = func():
		var color: Color = ctl.get_meta("color", Color("3B3157"))
		if ctl is Button and ctl.disabled:
			color = LOCKED
		var tall := ctl.size.y
		var caption: bool = kind == "round" and ctl is Button and ctl.text != ""
		var wide := minf(ctl.size.x, tall - (20.0 if caption else 0.0))  # garis tengah medali
		var raise := (tall - wide) / 2.0 if kind == "round" else 0.0
		if ctl.size != state.size or color != state.color:
			state.size = ctl.size
			state.color = color
			twin.unit = tall
			if kind == "pill":
				_gauge(body, ctl.size + Vector2(4, 4), color)
				state.base = 1.0
			else:
				var made := _piece(kind, Vector2(wide, wide) if kind == "round" else ctl.size, color)
				body.mesh = made[0]
				state.base = made[1]
		state.press = maxf(0.0, state.press - get_process_delta_time() * 6.0)
		var sink: float = state.press * 9.0
		var face: float = FACE.get(kind, 0.0) * state.base / 100.0
		body.position = twin.centred(face) + Vector3(0, raise, -face - sink)
		body.scale = Vector3(1.0 - state.press * 0.03, 1.0 - state.press * 0.05, 1.0) * state.base
		if ctl.modulate != Color.WHITE:
			twin.scale *= 1.0 + 0.04 * sin(clock * 9.0)
		elif ctl.has_meta("pulse"):
			twin.scale *= 1.0 + 0.022 * sin(clock * 3.4)
		var icon: String = ctl.get_meta("icon", "")
		if icon != state.icon:
			state.icon = icon
			if state.iconnode:
				state.iconnode.queue_free()
			state.iconnode = _build(icon)
			_fit_box(state.iconnode, Vector2.ONE)
			twin.add_child(state.iconnode)
		var push := 0.0  # ikon di kiri menggeser teks ke kanan
		if state.iconnode:
			var side := wide * 0.54
			var at := Vector3(0, raise, 0)
			if kind != "round" and ctl is Button and ctl.text != "":
				var big := tall * 0.86
				side = big * 0.50
				at.x = big * 0.42 - ctl.size.x / 2.0
				push = big * 0.80
				if ctl.size.x < 220.0:  # papan kecil: ikon saja, tanpa medali
					side = tall * 0.40
					at.x = 24.0 + side / 2.0 - ctl.size.x / 2.0
					push = side + 4.0
				elif state.medal == null:
					state.medal = _part()
					twin.add_child(state.medal)
				if state.medal:
					var made := _piece("round", Vector2(big, big), Color("5A2C1E"))
					state.medal.mesh = made[0]
					state.medal.scale = Vector3.ONE * float(made[1])
					state.medal.position = twin.centred(14.0) + at - Vector3(0, 0, sink)
			state.iconnode.scale = Vector3.ONE * side
			state.iconnode.position = twin.centred(30.0) + at - Vector3(0, 0, sink)
		if text:
			text.text = ctl.text
			var room := Vector2(ctl.size.x - 40.0 - push, tall - 22.0)
			var light: bool = color.get_luminance() > 0.5 and not ctl.disabled and not caption
			if caption:
				room = Vector2(ctl.size.x, 30.0)
				text.position = twin.centred(40.0) + Vector3(0, 12.0 - tall / 2.0, 0)
			else:
				text.position = twin.centred(24.0) + Vector3(push / 2.0, 1.0, -sink)
			text.width = room.x * HD
			text.font_size = HD * _fit_font(ctl.text, room, roundi(ctl.get_theme_font_size("font_size") * BIG_TEXT))
			text.modulate = Color("5A2408") if light else Color("FFF1D0")
			text.outline_size = 0 if light else 9 * HD
			if ctl.has_meta("ink"):  # keterangan di atas perkamen
				text.modulate = Color("4A2140")
				text.outline_size = 0
			text.outline_modulate = Color("2B1452") if caption else color.darkened(0.7)
	twin.place()

var sizes := {}


## Ukuran huruf terbesar (maksimal "size") yang membuat teks muat di dalam kotak.
func _fit_font(text: String, box: Vector2, size: int) -> int:
	var key := "%s|%d|%d|%d" % [text, int(box.x), int(box.y), size]
	if not sizes.has(key):
		var s := size
		while s > 11:
			var widest := 0.0
			for word in text.split(" "):
				for part in word.split("\n"):
					widest = maxf(widest, FONT.get_string_size(part, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x)
			var area := FONT.get_multiline_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, box.x, s)
			if widest <= box.x and area.y <= box.y:
				break
			s -= 1
		sizes[key] = s
	return sizes[key]


func _label3d(over: bool) -> Label3D:
	var l := Label3D.new()
	l.pixel_size = 1.0 / HD
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	l.font = FONT
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.outline_size = 8 * HD
	l.outline_modulate = INK
	l.render_priority = 7 if over else 2
	l.outline_render_priority = 6 if over else 1
	return l


## Huruf dibesarkan untuk layar HP; _fit_font mengecilkannya lagi kalau tidak muat.
const BIG_TEXT := 1.15


func text(ctl: Label) -> void:
	var twin := _twin(ctl, "ui", 0.09)
	twin.unit = maxf(1.0, ctl.size.y)
	var label := _label3d(twin.depth < 3.0)
	twin.add_child(label)
	var left := ctl.horizontal_alignment == HORIZONTAL_ALIGNMENT_LEFT
	if left:
		twin.anchor = Vector2(0.0, 0.5)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	twin.sync = func():
		label.text = ctl.text
		label.width = ctl.size.x * HD
		var want := roundi(ctl.get_theme_font_size("font_size") * BIG_TEXT)
		label.font_size = HD * _fit_font(ctl.text, Vector2(ctl.size.x, maxf(ctl.size.y + 4.0, want * 1.2)), want)
		label.modulate = ctl.get_theme_color("font_color")
		label.outline_size = 8 * HD if ctl.get_theme_constant("outline_size") > 0 else 0
	twin.place()


## Quad berukuran "px" yang digambar batang.gdshader.
func _gauge(node: MeshInstance3D, px: Vector2, color: Color) -> ShaderMaterial:
	var mesh := node.mesh as QuadMesh
	if mesh == null:
		mesh = QuadMesh.new()
		node.mesh = mesh
		var m := ShaderMaterial.new()
		m.shader = BATANG
		node.material_override = m
	mesh.size = px
	var material := node.material_override as ShaderMaterial
	material.set_shader_parameter("ukuran", px)
	material.set_shader_parameter("warna", color)
	return material


## Meta "color" = warna cairan, "takik" = garis batas, "icon" = lambang di ujung kiri.
func bar(ctl: ProgressBar) -> void:
	var twin := _twin(ctl, "ui", 0.05)
	twin.unit = maxf(1.0, ctl.size.y)
	var body := MeshInstance3D.new()
	twin.add_child(body)
	var px := ctl.size + Vector2(14, 8)
	var material := _gauge(body, px, Color("5FE070"))
	material.set_shader_parameter("takik", 1.0 if ctl.has_meta("takik") else 0.0)
	var icon: Node3D = null
	if ctl.has_meta("icon"):
		icon = _build(ctl.get_meta("icon"))
		_fit_box(icon, Vector2.ONE)
		twin.add_child(icon)
	twin.sync = func():
		var color: Color = ctl.get_meta("color", Color("5FE070"))
		material.set_shader_parameter("warna", color)
		material.set_shader_parameter("isi", clampf(ctl.value, 0.0, 1.0))
		if icon:
			var low: bool = ctl.value < 0.3 and ctl.value > 0.0
			icon.scale = Vector3.ONE * px.y * 1.5 * (1.0 + (0.14 * absf(sin(clock * 7.0)) if low else 0.03 * sin(clock * 2.5)))
			icon.position = twin.centred(20.0) + Vector3(-px.x / 2.0 + 5.0, 1.0, 0)
	twin.place()

func dim(ctl: ColorRect) -> void:
	var twin := _twin(ctl, "ui", -0.2)
	twin.unit = maxf(1.0, ctl.size.y)
	var quad := _quad(ctl.get_meta("tint", Color(0.1, 0.06, 0.15, 0.92)))
	quad.scale = Vector3(ctl.size.x, ctl.size.y, 1)
	twin.add_child(quad)
	twin.place()


## Lapisan gelap berlubang untuk tutorial. Bahannya dikembalikan supaya lubangnya bisa diatur.
func spotlight(ctl: Control) -> ShaderMaterial:
	var twin := _twin(ctl, "ui", -0.2)
	twin.age = -1.0
	twin.unit = maxf(1.0, ctl.size.y)
	var quad := _soft(SPOT, Color.WHITE)
	quad.scale = Vector3(ctl.size.x, ctl.size.y, 1)
	quad.material_override.render_priority = 4
	quad.material_override.set_shader_parameter("ukuran", ctl.size)
	twin.add_child(quad)
	twin.place()
	return quad.material_override


## Control kosong yang menampilkan model bernama meta "model".
func model(ctl: Control, mode: String, plane: float, anchor: Vector2, unit: float) -> void:
	var twin := _twin(ctl, mode, 0.05)
	twin.plane = plane
	if mode == "ui":
		twin.depth -= 0.26
	twin.anchor = anchor
	twin.unit = unit
	var state := {"name": "", "kind": "", "node": null, "phase": randf() * TAU}
	if mode == "y" and plane == 0.0:
		var size := Vector2(3.3, 2.5) if unit > 2.0 else Vector2(1.9, 1.5)
		twin.add_child(_floor_soft(SHADOW, Color(0.10, 0.03, 0.20, 0.75), size))
	twin.sync = func():
		var id: String = ctl.get_meta("model", "")
		var parts := id.split("_")
		var kind := id
		if id.begins_with("customer_"):
			kind = parts[0] + "_" + parts[1]
		elif id.begins_with("cauldron_"):
			kind = "cauldron"
		if kind != state.kind:
			if state.node:
				state.node.queue_free()
			state.kind = kind
			state.name = ""
			state.node = _build(kind) if kind != "" else null
			if state.node:
				twin.add_child(state.node)
				if mode == "ui" and not kind.begins_with("customer_") and kind != "cauldron" and kind != "smokecloud":
					twin.anchor = Vector2(0.5, 0.5)
					_fit_box(state.node, Vector2(ctl.size.x / maxf(1.0, ctl.size.y), 1.0) * unit)
		if state.node == null:
			return
		var item := (state.node as Node).get_node_or_null("Item")
		if item:
			if ctl.has_meta("vfx"):
				item.enchant()
			if ctl.has_meta("pop"):
				ctl.remove_meta("pop")
				item.pop()
		if kind.begins_with("customer_") and id != state.name:
			state.node.mood(parts[2])
		state.name = id
		if kind == "smokecloud":
			_update_smoke(state.node)
		if kind == "cauldron":
			_update_cauldron(state.node, id.trim_prefix("cauldron_"), ctl.get_meta("liquid", Color("5AD1C8")), ctl.get_meta("selected", false))
		elif not id.begins_with("customer_"):
			var sway: float = ctl.get_meta("sway", 0.0)
			state.node.rotation.y = sin(clock * 1.4 + state.phase) * sway
			if ctl.has_meta("spin"):  # berputar sekali saat muncul
				state.node.rotation.y = (1.0 - minf(1.0, (clock - ctl.get_meta("spin")) / 0.5)) * TAU
			var parent := ctl.get_parent()
			var lit: bool = parent is Control and parent.modulate != Color.WHITE
			state.node.position.y = absf(sin(clock * 6.0)) * 0.28 if lit else 0.0
			state.node.scale = Vector3.ONE * (1.0 + 0.04 * sin(clock * 9.0) if lit else 1.0)
	twin.place()


## Skalakan dan pusatkan model supaya pas di dalam kotak "box" (satuan twin).
func _fit_box(wrap: Node3D, box: Vector2) -> void:
	var node: Node3D = wrap.get_child(0)
	var total := AABB()
	var first := true
	for mesh: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		var xf := mesh.transform
		var up := mesh.get_parent()
		while up != node and up is Node3D:
			xf = up.transform * xf
			up = up.get_parent()
		var part := xf * mesh.get_aabb()
		total = part if first else total.merge(part)
		first = false
	if first:
		return
	var s := minf(box.x / maxf(0.001, total.size.x), box.y / maxf(0.001, total.size.y)) * 0.94
	node.scale = Vector3.ONE * s
	node.position = -total.get_center() * s


func _build(kind: String) -> Node3D:
	if kind == "cauldron":
		return _cauldron()
	if kind.begins_with("customer_"):
		return actor(kind.trim_prefix("customer_"))
	if kind == "smokecloud":
		var cloud := Node3D.new()
		for i in 14:
			var color := Color("8C87A8") if i % 3 else Color("B7B3CE")
			var puff := _fx("smoke", color)
			var m := _flat(Color(color, 0.66)).duplicate() as StandardMaterial3D
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			for mesh: MeshInstance3D in puff.find_children("*", "MeshInstance3D", true, false):
				mesh.material_override = m
			var holder := Node3D.new()
			puff.scale = Vector3.ONE * (0.42 + 0.12 * (i % 3))
			holder.add_child(puff)
			cloud.add_child(holder)
		return cloud
	if kind.begins_with("crate_"):
		var holder := Node3D.new()
		var box := spawn("crate")
		holder.add_child(box)
		var what := kind.trim_prefix("crate_")
		if what != "locked":
			var item := Hidup.make(what.trim_prefix("ing_"), spawn(what), true)
			item.name = "Item"
			item.position.y = 0.16
			item.rotation.x = -0.20
			holder.add_child(item)
		return holder
	if kind.begins_with("ing_"):
		var living := Node3D.new()
		var item := Hidup.make(kind.trim_prefix("ing_"), spawn(kind), false)
		item.name = "Item"
		living.add_child(item)
		return living
	var id := kind.replace("prop_recipebook", "book").replace("prop_", "").replace("icon_up_", "up_")
	var node := spawn(id)
	var wrap := Node3D.new()
	wrap.add_child(node)
	return wrap


func _update_smoke(cloud: Node3D) -> void:
	var i := 0
	for puff: Node3D in cloud.get_children():
		var u := fmod(clock * 0.30 + i * 0.137, 1.0)
		puff.position = Vector3(sin(i * 2.4 + clock * 0.8) * 0.75, 0.15 + u * 1.3, cos(i * 1.9) * 0.25)
		puff.scale = Vector3.ONE * maxf(0.001, sin(u * PI) * (0.7 + u * 0.8))
		i += 1


# ---------------------------------------------------------------- kuali

func _cauldron() -> Node3D:
	var root := Node3D.new()
	var pot := spawn("cauldron")
	root.add_child(pot)
	var liquid := Node3D.new()
	liquid.position.y = 1.56
	root.add_child(liquid)
	var fire := _flames(9, 0.42, 0.34)
	root.add_child(fire)
	var blaze := _flames(11, 0.62, 1.0)
	blaze.position.y = 1.5
	root.add_child(blaze)
	var bubbles: Array = []
	for i in 8:
		var b := Node3D.new()
		root.add_child(b)
		bubbles.append(b)
	var steam: Array = []
	for i in 6:
		var s := Node3D.new()
		root.add_child(s)
		steam.append(s)
	var ladle := spawn("ladle")
	ladle.position.y = 1.45
	root.add_child(ladle)
	var warm := _floor_soft(GLOW, Color(1.0, 0.45, 0.12, 0.75), Vector2(4.6, 3.4))
	warm.position.y = 0.03
	root.add_child(warm)
	var ring := _floor_soft(GLOW, Color(1.0, 0.62, 0.05, 0.9), Vector2(3.5, 3.0))
	ring.position.y = 0.04
	ring.material_override.set_shader_parameter("ring", 1.0)
	root.add_child(ring)
	var aura := _soft(GLOW, Color.WHITE)
	aura.position = Vector3(0, 2.0, 0.2)
	aura.scale = Vector3(3.2, 2.6, 1.0)
	root.add_child(aura)
	root.set_meta("parts", {"warm": warm, "ring": ring, "aura": aura, "pot": pot, "liquid": liquid, "fire": fire, "blaze": blaze, "bubbles": bubbles, "steam": steam,
		"ladle": ladle, "dirty": false, "color": Color.BLACK})
	return root


func _flames(count: int, radius: float, tall: float) -> Node3D:
	var group := Node3D.new()
	for i in count:
		var flame := spawn("fx_flame")
		var a := i * TAU / count
		flame.position = Vector3(cos(a) * radius, 0.03, sin(a) * radius)
		flame.set_meta("tall", tall * (1.0 + 0.6 * (i % 3) / 2.0))
		group.add_child(flame)
	return group


## Api menjilat-jilat: tinggi, lebar, dan arahnya bergoyang.
func _flicker(group: Node3D) -> void:
	var i := 0
	for flame: Node3D in group.get_children():
		var tall: float = flame.get_meta("tall")
		var wave := sin(clock * 11.0 + i * 2.3) * 0.5 + sin(clock * 17.0 + i * 4.1) * 0.5
		flame.scale = Vector3(0.62 + tall * 0.25 - wave * 0.05, tall * (1.0 + wave * 0.22), 0.62 + tall * 0.25)
		flame.rotation = Vector3(0, sin(clock * 3.0 + i) * 0.5, sin(clock * 7.0 + i * 1.7) * 0.10)
		i += 1


func _swap_child(holder: Node3D, node: Node3D) -> void:
	for old in holder.get_children():
		old.queue_free()
	holder.add_child(node)

var dirty_material: ShaderMaterial


func _pot_material(dirty: bool) -> ShaderMaterial:
	if not dirty:
		return Bentuk.material
	if dirty_material == null:
		dirty_material = Bentuk.material.duplicate()
		dirty_material.set_shader_parameter("dim", 0.42)
	return dirty_material


func _update_cauldron(root: Node3D, state: String, color: Color, selected: bool) -> void:
	var p: Dictionary = root.get_meta("parts")
	p.warm.visible = state in ["brewing", "ready", "warning", "onfire"]
	p.warm.scale = Vector3(4.6, 3.4, 1.0) * (1.0 + 0.05 * sin(clock * 9.0) + 0.04 * sin(clock * 15.0))
	p.ring.visible = selected
	p.ring.scale = Vector3(3.5, 3.0, 1.0) * (1.0 + 0.04 * sin(clock * 4.0))
	p.aura.visible = state in ["ready", "warning"]
	var dirty := state == "dirty"
	if dirty != p.dirty:
		p.dirty = dirty
		for mesh: MeshInstance3D in p.pot.find_children("*", "MeshInstance3D", true, false):
			mesh.material_override = _pot_material(dirty)
	var full := state in ["filled", "brewing", "ready", "warning"]
	var cooking := state in ["brewing", "ready", "warning"]
	if color != p.color:
		p.color = color
		p.aura.material_override.set_shader_parameter("tint", Color(color, 0.7))
		_swap_child(p.liquid, _fx("liquid", color))
		for b in p.bubbles:
			var ball := _fx("bubble", color.lightened(0.15))
			ball.scale = Vector3.ONE * 0.2
			_swap_child(b, ball)
	p.liquid.visible = full
	p.liquid.rotation.y = clock * (2.6 if state == "brewing" else 0.35)
	if p.fire.visible:
		_flicker(p.fire)
	if state == "onfire":
		_flicker(p.blaze)
	p.fire.visible = cooking
	p.blaze.visible = state == "onfire"
	var speed := {"brewing": 0.9, "ready": 0.45, "warning": 1.8}.get(state, 0.0) as float
	for i in p.bubbles.size():
		var b: Node3D = p.bubbles[i]
		var u := fmod(clock * speed + i / 8.0, 1.0)
		var r: float = 0.10 + (i % 4) * 0.13
		b.visible = speed > 0.0 and u < 0.9
		b.position = Vector3(cos(i * 2.4) * r, 1.58 + u * 0.28, sin(i * 2.4) * r)
		b.scale = Vector3.ONE * maxf(0.001, sin(u * PI))
	for i in p.steam.size():
		var s: Node3D = p.steam[i]
		var u := fmod(clock * 0.35 + i / 6.0, 1.0)
		s.visible = state in ["ready", "warning", "dirty"]
		var tone := Color("4A4260" if dirty else "FFF4DC")
		if s.get_meta("tone", Color.BLACK) != tone:
			s.set_meta("tone", tone)
			var puff := _fx("smoke", tone)
			puff.scale = Vector3.ONE * 0.42
			_swap_child(s, puff)
		s.position = Vector3(sin(u * 7.0 + i * 9.0) * 0.25, 1.75 + u * 1.2, 0.0)
		s.scale = Vector3.ONE * maxf(0.001, sin(u * PI) * (0.45 + u * 0.5))
	var stir := 1.0 if state == "brewing" else 0.0
	p.ladle.visible = full
	p.ladle.rotation = Vector3(sin(clock * 5.0) * 0.12 * stir, sin(clock * 5.0 + 1.6) * 0.8 * stir + 0.3, -0.12 + cos(clock * 5.0) * 0.12 * stir)
	root.rotation.z = sin(clock * 34.0) * 0.06 if state == "warning" else 0.0
	root.rotation.x = 0.0
	var boil := 0.015 * sin(clock * 12.0) if cooking else 0.0
	root.scale = Vector3(1.0 + boil, 1.0 - boil, 1.0 + boil)


# ---------------------------------------------------------------- efek

const TABLE_Y := 0.45  # tinggi permukaan meja kerja


## Pelanggan hanya dimodelkan sampai pinggang. Meja judul mengikuti skala area aman.
func title_counter(ctl: Control) -> void:
	var twin := _twin(ctl, "ui", 0.65)
	twin.age = -1.0
	twin.anchor = Vector2(0.5, 0.0)
	twin.unit = ctl.size.y
	var top := spawn("worktable")
	top.scale = Vector3(ctl.size.x, 320.0, ctl.size.y)
	twin.add_child(top)
	for deco in [["potion_r02", -201, 10, 60], ["potion_r06", -10, -15, 66], ["potion_r04", 28, 25, 47], ["potion_r01", 184, -16, 56]]:
		var bottle := spawn(deco[0])
		bottle.position = Vector3(deco[1], 0, deco[2])
		bottle.scale = Vector3.ONE * float(deco[3])
		twin.add_child(bottle)
	twin.place()


## Meja 3D yang di layar menempati kotak "ctl"; hilang bersama kotaknya.
func table(ctl: Control) -> void:
	var xf := ctl.get_global_transform()
	var back: Vector3 = hit(xf * Vector2(ctl.size.x / 2.0, 0), "y", TABLE_Y)[0]
	var front: Vector3 = hit(xf * Vector2(ctl.size.x / 2.0, ctl.size.y), "y", TABLE_Y)[0]
	var left: Vector3 = hit(xf * Vector2(0, ctl.size.y / 2.0), "y", TABLE_Y)[0]
	var right: Vector3 = hit(xf * Vector2(ctl.size.x, ctl.size.y / 2.0), "y", TABLE_Y)[0]
	var top := spawn("worktable")
	var middle := (back + front) / 2.0
	top.position = Vector3((left.x + right.x) / 2.0, TABLE_Y, middle.z)
	top.scale = Vector3(right.x - left.x, 1.0, front.z - back.z)
	add_child(top)
	var shade_floor := _floor_soft(SHADOW, Color(0, 0, 0, 0.5), Vector2(top.scale.x * 1.2, top.scale.z * 1.35))
	shade_floor.position = Vector3(top.position.x, 0.02, top.position.z)
	add_child(shade_floor)
	ctl.tree_exiting.connect(func():
		top.queue_free()
		shade_floor.queue_free())


## Cahaya bulat di belakang sebuah kotak layar.
func glow(ctl: Control, color: Color) -> void:
	var twin := _twin(ctl, "ui", -0.25)
	twin.unit = maxf(1.0, ctl.size.y)
	var light := _soft(GLOW, color)
	light.scale = Vector3(ctl.size.x, ctl.size.y, 1.0)
	twin.add_child(light)
	twin.place()


## Teks yang naik lalu hilang, misalnya "+12".
func float_text(words: String, p: Vector2, color: Color) -> void:
	var l := _label3d(true)
	l.text = words
	l.font_size = 46 * HD
	l.outline_size = 14 * HD
	l.modulate = color
	cam.add_child(l)
	l.add_to_group("burst")
	var depth := 2.5
	l.position = ui_local(p, depth)
	l.scale = Vector3.ONE * View.K * depth * 0.3
	var t := l.create_tween()
	t.tween_property(l, "scale", Vector3.ONE * View.K * depth, 0.22).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(l, "position:y", l.position.y + 70.0 * View.K * depth, 1.0).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(l, "modulate:a", 0.0, 0.35).set_delay(0.7)
	t.parallel().tween_property(l, "outline_modulate:a", 0.0, 0.35).set_delay(0.7)
	t.tween_callback(l.queue_free)


## Bahan terbang melengkung dari "from" ke "to" sambil meninggalkan jejak sihir, lalu memercik.
func fly(id: String, from: Vector2, to: Vector2, side: float) -> void:
	var color := Color(Hidup.VFX[id][0])
	var depth := 2.2
	var a := ui_local(from, depth)
	var b := ui_local(to, depth)
	var size := side * View.K * depth
	var lift := Vector3(0, 80.0 * View.K * depth, 0)
	var node := Node3D.new()
	var model := spawn("ing_" + id)
	model.position.y = -0.55
	node.add_child(model)
	node.scale = Vector3.ONE * size
	node.position = a
	cam.add_child(node)
	var trail := Hidup.particles(color, 22, 0.45, size * 0.34, true)
	trail.local_coords = false
	trail.gravity = Vector3.ZERO
	trail.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	trail.emission_sphere_radius = size * 0.22
	cam.add_child(trail)
	trail.position = a
	var tween := node.create_tween()
	tween.tween_method(func(u: float):
		var at := a.lerp(b, u) + lift * sin(u * PI)
		node.position = at
		trail.position = at
		node.rotation = Vector3(0, u * TAU, sin(u * PI) * 0.5)
		node.scale = Vector3.ONE * size * (1.0 + 0.35 * sin(u * PI) - 0.45 * u * u), 0.0, 1.0, 0.42)
	tween.tween_callback(func():
		trail.emitting = false
		splash(to, color, side)
		node.queue_free())
	get_tree().create_timer(1.2).timeout.connect(func():
		if is_instance_valid(trail):
			trail.queue_free())


## Letupan sihir sekali pakai: bintang dan butiran berwarna menyebar lalu jatuh.
func splash(p: Vector2, color: Color, side: float) -> void:
	var depth := 2.2
	var size := side * View.K * depth
	for star in [true, false]:
		var burst_node := Hidup.particles(Color(color, 0.85) if star else color.lightened(0.15), 8, 0.6 if star else 0.45, size * (0.42 if star else 0.24), star)
		burst_node.one_shot = true
		burst_node.explosiveness = 0.95
		burst_node.direction = Vector3.UP
		burst_node.spread = 85.0
		burst_node.initial_velocity_min = size * 2.0
		burst_node.initial_velocity_max = size * 4.2
		burst_node.gravity = Vector3(0, -size * 6.0, 0)
		cam.add_child(burst_node)
		burst_node.position = ui_local(p, depth)
		get_tree().create_timer(1.1).timeout.connect(func():
			if is_instance_valid(burst_node):
				burst_node.queue_free())


func burst(kind: String, p: Vector2, side: float) -> void:
	if kind == "explosion":
		shake = 1.0
	var looks := {
		"coin": [["coin"], 8, 1.0, 0.20], "heart": [["heart"], 5, 1.0, 0.22], "sparkle": [["star"], 10, 0.9, 0.16],
		"confetti": [["cE4586E", "cF2B84B", "c5AD1C8", "cA77BF3", "c8ED16A"], 46, 1.6, 0.09],
		"splash": [["c5AD1C8", "cB5F5E6"], 12, 0.6, 0.08], "explosion": [["cFF7A2E", "cFFD84A", "c4A4260"], 22, 0.8, 0.17],
		"sneeze": [["c8ED16A", "cFF9A3C"], 16, 0.7, 0.12], "transform": [["star", "cA77BF3"], 18, 0.9, 0.14],
	}
	if not looks.has(kind) or get_tree().get_nodes_in_group("burst").size() >= 6:
		return
	var look: Array = looks[kind]
	var node := Burst.new()
	node.add_to_group("burst")
	node.life = look[2]
	node.gravity = -0.9 if kind != "heart" else 0.2
	cam.add_child(node)
	var depth := 2.4
	node.position = ui_local(p, depth)
	var spread := side * View.K * depth
	for i in look[1]:
		var what: String = look[0][i % look[0].size()]
		var bit: Node3D
		if what in ["coin", "heart", "star"]:
			bit = spawn(what)
		elif kind == "confetti":
			bit = _fx("confetti", Color(what.substr(1)))
		else:
			var shape: String = {"splash": "drop", "explosion": "smoke", "sneeze": "drop"}.get(kind, "bubble")
			bit = _fx(shape, Color(what.substr(1)))
		node.add_child(bit)
		var a: float = i * 2.39996
		var v := Vector3(cos(a), sin(a) * 0.8 + 0.55, randf_range(-0.2, 0.2)) * spread * randf_range(0.6, 1.5)
		node.bits.append({"node": bit, "vel": v, "size": spread * look[3],
			"spin": Vector3(randf_range(-2, 2), randf_range(3, 7), randf_range(-3, 3))})
