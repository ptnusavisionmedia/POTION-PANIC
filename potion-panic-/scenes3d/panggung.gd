extends Node3D
## Seluruh tampilan 3D. Control di main.gd hanya jadi area sentuh tak terlihat;
## tiap Control punya "kembaran" 3D di sini yang mengikuti posisi, teks, dan warnanya.
const Gaya = preload("res://scenes3d/gaya.gd")
const FLAME = preload("res://scenes3d/flame.gdshader")
const LIQUID = preload("res://scenes3d/liquid.gdshader")

const HALF_TAN := 0.315299  # tan(35°/2)
const K := 2.0 * HALF_TAN / 720.0  # satuan dunia per piksel kanvas pada jarak 1
const UI_DEPTH := 4.0
const OVER_DEPTH := 2.6
const INK := Color("24162B")

const CHAPTER_LOOK := [
	{},
	{"wall": "c3F6A72", "brick": "c4A7F86", "brick_light": "c5A949A"},
	{"wall": "c2E2A5E", "brick": "c3A3474", "brick_light": "c4A4488", "wood": "c8A4A4E"},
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


class Twin extends Node3D:
	var ctl: Control
	var sync := Callable()
	var mode := "ui"  # "ui" di depan kamera, "y" di atas bidang datar, "z" di bidang tegak
	var plane := 0.0
	var depth := 4.0
	var anchor := Vector2(0.5, 0.5)
	var unit := 1.0
	var stage: Node3D

	func _process(_delta: float) -> void:
		place()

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
		scale = Vector3.ONE * maxf(0.0001, K * d * ctl.size.y * zoom / unit)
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
	get_viewport().msaa_3d = Viewport.MSAA_2X
	cam.position = Vector3(0, 7.2, 13.0)
	add_child(cam)
	cam.look_at(Vector3(0, 1.14, 0))
	cam.current = true
	get_viewport().size_changed.connect(_fit)
	_fit()
	shade = _quad(Color(0.08, 0.05, 0.14, 0.45))
	shade.mesh.material.render_priority = -1
	cam.add_child(shade)
	shade.position = Vector3(0, 0, -5.0)
	shade.scale = Vector3(12, 8, 1)
	var bench := spawn("bench")
	add_child(bench)
	warm_up()


func _fit() -> void:
	# Layar lebih sempit dari 16:9: kunci lebar, supaya tidak ada yang terpotong.
	var v := get_viewport().get_visible_rect().size
	if v.x / v.y < 16.0 / 9.0 - 0.001:
		cam.keep_aspect = Camera3D.KEEP_WIDTH
		cam.fov = rad_to_deg(atan(HALF_TAN * 16.0 / 9.0)) * 2.0
	else:
		cam.keep_aspect = Camera3D.KEEP_HEIGHT
		cam.fov = 35.0


# ---------------------------------------------------------------- posisi

func ui_local(p: Vector2, depth: float) -> Vector3:
	var v := get_viewport().get_visible_rect().size
	return Vector3((p.x - v.x / 2.0) * K * depth, (v.y / 2.0 - p.y) * K * depth, -depth)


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
	shade.visible = dim_ui
	get_tree().call_group("burst", "queue_free")
	if chapter == room_look:
		return
	room_look = chapter
	if room:
		room.queue_free()
	lanterns.clear()
	bunting.clear()
	room = spawn("shop", 0.012, 0.86, CHAPTER_LOOK[chapter])
	room.position = Vector3(0, 0, -2.6)
	room.scale = Vector3(1.4, 1.0, 1.0)
	add_child(room)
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
	if chapter == 2:  # bendera festival
		var colors := ["E4586E", "F2B84B", "5AD1C8", "A77BF3"]
		for i in 26:
			var flag := MeshInstance3D.new()
			var mesh := PrismMesh.new()
			mesh.size = Vector3(0.42, 0.55, 0.05)
			flag.mesh = mesh
			flag.material_override = Gaya.material("c" + colors[i % 4], 0.014, 1.0)
			var u := i / 25.0
			flag.position = Vector3(-7.5 + 15.0 * u, 4.95 - sin(u * PI * 4.0) * sin(u * PI * 4.0) * 0.35, 3.9)
			flag.rotation.z = PI
			room.add_child(flag)
			bunting.append(flag)


func _process(delta: float) -> void:
	clock += delta
	for i in lanterns.size():
		lanterns[i].rotation.z = sin(clock * 1.3 + i * 2.0) * 0.07
	for i in bunting.size():
		bunting[i].rotation.x = sin(clock * 2.0 + i * 0.7) * 0.25


# ---------------------------------------------------------------- pabrik model

## Siapkan semua model di awal, supaya tidak tersendat saat pertama kali muncul.
func warm_up() -> void:
	var start := Time.get_ticks_msec()
	for file in ResourceLoader.list_directory("res://assets/models"):
		if file.ends_with(".glb"):
			var id := file.get_basename()
			spawn(id, 0.022 if id.begins_with("customer_") or id == "cauldron" else 0.018).free()
	print("model siap dalam %d ms" % (Time.get_ticks_msec() - start))

func spawn(id: String, width := 0.018, dim := 1.0, remap := {}) -> Node3D:
	if not scenes.has(id):
		var path := "res://assets/models/%s.glb" % id
		scenes[id] = load(path) if ResourceLoader.exists(path) else null
	if scenes[id] == null:
		return Node3D.new()
	var node: Node3D = scenes[id].instantiate()
	Gaya.apply(node, width, dim, remap)
	return node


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


func _mesh(mesh: Mesh, color: String, width := 0.012) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = Gaya.material(color, width, 1.0)
	return node


var flats := {}


## Warna polos untuk papan tombol, supaya sama persis dengan palet.
func _flat(color: Color) -> StandardMaterial3D:
	var key := color.to_html()
	if not flats.has(key):
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = color
		flats[key] = m
	return flats[key]


func _sphere(radius: float, color: String, width := 0.012) -> MeshInstance3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 14
	mesh.rings = 7
	return _mesh(mesh, color, width)


## Papan tebal bersudut bulat, dalam satuan piksel.
func _rounded(size: Vector2, radius: float, thick: float) -> ArrayMesh:
	var r := minf(radius, minf(size.x, size.y) / 2.0)
	var pts: Array = []
	var corners := [Vector2(size.x / 2 - r, size.y / 2 - r), Vector2(-size.x / 2 + r, size.y / 2 - r),
		Vector2(-size.x / 2 + r, -size.y / 2 + r), Vector2(size.x / 2 - r, -size.y / 2 + r)]
	for c in 4:
		for i in 6:
			var a := (c + i / 5.0) * PI / 2.0
			pts.append(corners[c] + Vector2(cos(a), sin(a)) * r)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in pts.size():
		var a: Vector2 = pts[i]
		var b: Vector2 = pts[(i + 1) % pts.size()]
		var n := Vector3((a + b).x, (a + b).y, 0).normalized()
		var lip := Vector3(0, 0, thick / 2.0)
		var quad := [Vector3(a.x, a.y, 0) + lip, Vector3(b.x, b.y, 0) + lip, Vector3(b.x, b.y, 0) - lip, Vector3(a.x, a.y, 0) - lip]
		for k in [0, 1, 2, 0, 2, 3]:
			st.set_normal(n)
			st.add_vertex(quad[k])
		for v in [Vector3(0, 0, thick / 2.0), Vector3(b.x, b.y, thick / 2.0), Vector3(a.x, a.y, thick / 2.0)]:
			st.set_normal(Vector3(0, 0, 1))
			st.add_vertex(v)
	return st.commit()


# ---------------------------------------------------------------- kembaran Control

func _twin(ctl: Control, mode: String, bump: float) -> Twin:
	var twin := Twin.new()
	twin.ctl = ctl
	twin.stage = self
	twin.mode = mode
	var level := 0
	var over := false
	var up := ctl.get_parent()
	while up is Control and up != main:
		level += 1
		if up == main.overlay:
			over = true
		up = up.get_parent()
	if ctl == main.overlay:
		over = true
	twin.depth = (OVER_DEPTH if over else UI_DEPTH) - 0.012 * level - bump
	if mode == "ui":
		cam.add_child(twin)
	else:
		add_child(twin)
	ctl.tree_exiting.connect(func():
		if is_instance_valid(twin):
			twin.queue_free())
	return twin


## Tombol dan panel: papan 3D berwarna dengan garis tinta, teksnya huruf 3D.
func slab(ctl: Control) -> void:
	var twin := _twin(ctl, "ui", 0.0)
	twin.unit = maxf(1.0, ctl.size.y)
	var body := MeshInstance3D.new()
	var edge := MeshInstance3D.new()
	var text := _label3d(twin.depth < 3.0) if ctl is Button else null
	twin.add_child(edge)
	twin.add_child(body)
	if text:
		twin.add_child(text)
	var state := {"size": Vector2.ZERO, "press": 0.0}
	if ctl is Button:
		ctl.pressed.connect(func(): state.press = 1.0)
	twin.sync = func():
		if ctl.size != state.size:
			state.size = ctl.size
			twin.unit = ctl.size.y
			body.mesh = _rounded(ctl.size - Vector2(8, 8), 14.0, 16.0)
			edge.mesh = _rounded(ctl.size, 17.0, 6.0)
			edge.position = Vector3(0, -5.0, -8.0)
		var color: Color = ctl.get_meta("color", Color("3B3157"))
		if ctl is Button and ctl.disabled:
			color = color.darkened(0.55)
		body.material_override = _flat(color)
		edge.material_override = _flat(INK)
		state.press = maxf(0.0, state.press - get_process_delta_time() * 6.0)
		body.position.z = -state.press * 9.0
		body.scale = Vector3(1.0 - state.press * 0.03, 1.0 - state.press * 0.05, 1.0)
		if ctl.modulate != Color.WHITE:
			twin.scale *= 1.0 + 0.04 * sin(clock * 9.0)
		if text:
			text.text = ctl.text
			text.position.z = 11.0 - state.press * 9.0
			text.font_size = ctl.get_theme_font_size("font_size")
			text.width = ctl.size.x - 12.0
			var light: bool = color.get_luminance() > 0.5 and not ctl.disabled
			text.modulate = INK if light else Color("FFF4DC")
			text.outline_size = 0 if light else 8
	twin.place()


func _label3d(over: bool) -> Label3D:
	var l := Label3D.new()
	l.pixel_size = 1.0
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.outline_size = 8
	l.outline_modulate = INK
	l.render_priority = 7 if over else 2
	l.outline_render_priority = 6 if over else 1
	return l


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
		label.width = ctl.size.x
		label.font_size = ctl.get_theme_font_size("font_size")
		label.modulate = ctl.get_theme_color("font_color")
	twin.place()


func bar(ctl: ProgressBar) -> void:
	var twin := _twin(ctl, "ui", 0.05)
	twin.unit = maxf(1.0, ctl.size.y)
	var back := _mesh(_rounded(ctl.size + Vector2(6, 6), 11.0, 10.0), "iron", 0.0)
	back.material_override = _flat(INK)
	var fill := _mesh(_rounded(ctl.size, 8.0, 10.0), "c8ED16A", 0.0)
	twin.add_child(back)
	twin.add_child(fill)
	fill.position.z = 6.0
	twin.sync = func():
		var u := clampf(ctl.value, 0.02, 1.0)
		fill.scale.x = u
		fill.position.x = -ctl.size.x * (1.0 - u) / 2.0
		var color: Color = Color("8ED16A") * ctl.modulate
		fill.material_override = _flat(color)
	twin.place()


func dim(ctl: ColorRect) -> void:
	var twin := _twin(ctl, "ui", -0.2)
	twin.unit = maxf(1.0, ctl.size.y)
	var quad := _quad(Color(0.1, 0.06, 0.15, 0.92))
	quad.scale = Vector3(ctl.size.x, ctl.size.y, 1)
	twin.add_child(quad)
	twin.place()


## Control kosong yang menampilkan model bernama meta "model".
func model(ctl: Control, mode: String, plane: float, anchor: Vector2, unit: float) -> void:
	var twin := _twin(ctl, mode, 0.05)
	twin.plane = plane
	if mode == "ui":
		twin.depth -= 0.26
	twin.anchor = anchor
	twin.unit = unit
	var state := {"name": "", "kind": "", "node": null, "anim": null, "phase": randf() * TAU}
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
			state.anim = null
			if state.node:
				twin.add_child(state.node)
				state.anim = state.node.find_child("AnimationPlayer", true, false)
		if state.node == null:
			return
		if state.anim and id != state.name:
			state.anim.play(parts[2], 0.22 if state.name != "" else 0.0)
		state.name = id
		if kind == "smokecloud":
			_update_smoke(state.node)
		if kind == "cauldron":
			_update_cauldron(state.node, id.trim_prefix("cauldron_"), ctl.get_meta("liquid", Color("5AD1C8")))
		elif not id.begins_with("customer_"):
			var sway: float = ctl.get_meta("sway", 0.0)
			state.node.rotation.y = sin(clock * 1.4 + state.phase) * sway
			var parent := ctl.get_parent()
			var lit: bool = parent is Control and parent.modulate != Color.WHITE
			state.node.position.y = absf(sin(clock * 6.0)) * 0.28 if lit else 0.0
			state.node.scale = Vector3.ONE * (1.0 + 0.04 * sin(clock * 9.0) if lit else 1.0)
	twin.place()


func _build(kind: String) -> Node3D:
	if kind == "cauldron":
		return _cauldron()
	if kind.begins_with("customer_"):
		var actor := spawn(kind, 0.022)
		var anim: AnimationPlayer = actor.find_child("AnimationPlayer", true, false)
		if anim:
			for name in anim.get_animation_list():
				anim.get_animation(name).loop_mode = Animation.LOOP_NONE if name == "happy" else Animation.LOOP_LINEAR
		return actor
	if kind == "smokecloud":
		var cloud := Node3D.new()
		for i in 26:
			var puff := _sphere(0.11 + 0.035 * (i % 4), "cream", 0.0)
			var color := Color("8C87A8") if i % 3 else Color("B7B3CE")
			var m := _flat(Color(color, 0.62)).duplicate() as StandardMaterial3D
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			puff.material_override = m
			cloud.add_child(puff)
		return cloud
	if kind.begins_with("crate_"):
		var holder := Node3D.new()
		var box := spawn("crate", 0.016)
		holder.add_child(box)
		var what := kind.trim_prefix("crate_")
		if what != "locked":
			var item := spawn(what, 0.018)
			item.position.y = 0.16
			item.rotation.x = -0.20
			holder.add_child(item)
		return holder
	var id := kind.replace("prop_recipebook", "book").replace("prop_", "").replace("icon_up_", "up_")
	var node := spawn(id, 0.018)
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
	var pot := spawn("cauldron", 0.022)
	root.add_child(pot)
	var disc := CylinderMesh.new()
	disc.top_radius = 0.64
	disc.bottom_radius = 0.64
	disc.height = 0.05
	disc.radial_segments = 40
	disc.rings = 1
	var liquid := MeshInstance3D.new()
	liquid.mesh = disc
	var m := ShaderMaterial.new()
	m.shader = LIQUID
	liquid.material_override = m
	liquid.position.y = 1.56
	root.add_child(liquid)
	var fire := _flames(9, 0.42, 0.34)
	root.add_child(fire)
	var blaze := _flames(11, 0.62, 1.0)
	blaze.position.y = 1.5
	root.add_child(blaze)
	var bubbles: Array = []
	for i in 8:
		var b := _sphere(0.10, "c5AD1C8", 0.012)
		root.add_child(b)
		bubbles.append(b)
	var steam: Array = []
	for i in 6:
		var s := _sphere(0.17, "cream", 0.0)
		root.add_child(s)
		steam.append(s)
	var ladle := spawn("ladle", 0.016)
	ladle.position.y = 1.45
	root.add_child(ladle)
	root.set_meta("parts", {"pot": pot, "liquid": liquid, "fire": fire, "blaze": blaze, "bubbles": bubbles, "steam": steam,
		"ladle": ladle, "dirty": false, "color": Color.BLACK})
	return root


func _flames(count: int, radius: float, tall: float) -> Node3D:
	var group := Node3D.new()
	for i in count:
		var mesh := CylinderMesh.new()
		var h := tall * (1.0 + 0.6 * (i % 3) / 2.0)
		mesh.top_radius = 0.0
		mesh.bottom_radius = 0.13 + 0.03 * (i % 2)
		mesh.height = h
		mesh.radial_segments = 12
		mesh.rings = 7
		var flame := MeshInstance3D.new()
		flame.mesh = mesh
		var m := ShaderMaterial.new()
		m.shader = FLAME
		m.set_shader_parameter("seed", i * 1.7)
		flame.material_override = m
		var a := i * TAU / count
		flame.position = Vector3(cos(a) * radius, h / 2.0 + 0.05, sin(a) * radius)
		group.add_child(flame)
	return group


func _update_cauldron(root: Node3D, state: String, color: Color) -> void:
	var p: Dictionary = root.get_meta("parts")
	var dirty := state == "dirty"
	if dirty != p.dirty:
		p.dirty = dirty
		Gaya.apply(p.pot, 0.022, 0.42 if dirty else 1.0)
	var full := state in ["filled", "brewing", "ready", "warning"]
	var cooking := state in ["brewing", "ready", "warning"]
	if color != p.color:
		p.color = color
		var m: ShaderMaterial = p.liquid.material_override
		m.set_shader_parameter("base_color", color)
		m.set_shader_parameter("shade_color", color.darkened(0.35))
		m.set_shader_parameter("light_color", color.lightened(0.45))
		for b in p.bubbles:
			b.material_override = Gaya.material("c" + color.lightened(0.15).to_html(false), 0.012, 1.0)
	p.liquid.visible = full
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
		s.material_override = Gaya.material("c4A4260" if dirty else "cream", 0.0, 1.0)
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

func burst(kind: String, p: Vector2, side: float) -> void:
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
	var spread := side * K * depth
	for i in look[1]:
		var what: String = look[0][i % look[0].size()]
		var bit: Node3D
		if what in ["coin", "heart", "star"]:
			bit = spawn(what, 0.02)
		elif kind == "confetti":
			var box := BoxMesh.new()
			box.size = Vector3(1.0, 0.6, 0.12)
			bit = _mesh(box, what, 0.0)
		else:
			bit = _sphere(0.5, what, 0.05)
		node.add_child(bit)
		var a: float = i * 2.39996
		var v := Vector3(cos(a), sin(a) * 0.8 + 0.55, randf_range(-0.2, 0.2)) * spread * randf_range(0.6, 1.5)
		node.bits.append({"node": bit, "vel": v, "size": spread * look[3],
			"spin": Vector3(randf_range(-2, 2), randf_range(3, 7), randf_range(-3, 3))})
