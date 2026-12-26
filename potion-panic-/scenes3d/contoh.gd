extends Node3D
## Contoh 3D untuk dinilai: Petani beranimasi, kuali, jamur, dan toko.
## Tombol 1-4 ganti animasi (diam, datang, senang, marah).

const Gaya = preload("res://scenes3d/gaya.gd")
const FLAME = preload("res://scenes3d/flame.gdshader")
const LIQUID = preload("res://scenes3d/liquid.gdshader")

var farmer: Node3D
var anim: AnimationPlayer
var ladle: Node3D
var lanterns: Array = []
var mushroom: Node3D
var bubbles: Array = []
var steam: Array = []
var fire_light := 0.0
var t := 0.0


func model(id: String, pos: Vector3, width := 0.018, dim := 1.0, side := 1.0) -> Node3D:
	var node: Node3D = load("res://assets/models/%s.glb" % id).instantiate()
	Gaya.apply(node, width, dim)
	node.position = pos
	node.scale = Vector3.ONE * side
	add_child(node)
	return node


func _ready() -> void:
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("2B2140")
	add_child(env)
	get_viewport().msaa_3d = Viewport.MSAA_2X

	var cam := Camera3D.new()
	cam.fov = 30.0
	cam.position = Vector3(0, 4.1, 11.2)
	add_child(cam)
	cam.look_at(Vector3(0, 1.75, 0))

	# Ruang dan meja: latar lebih redup dan garis lebih tipis daripada benda yang diketuk
	var room := model("shop", Vector3(0, 0, -0.4), 0.012, 0.82)
	var counter: Node = room.find_child("Counter*", true, false)
	if counter:
		Gaya.apply(counter, 0.02, 1.0)

	farmer = model("farmer", Vector3(-1.45, 0.45, -1.15), 0.022)
	anim = farmer.find_child("AnimationPlayer", true, false)
	for name in anim.get_animation_list():
		anim.get_animation(name).loop_mode = Animation.LOOP_NONE if name == "happy" else Animation.LOOP_LINEAR
	anim.animation_finished.connect(func(_n): play("idle"))
	play("idle")

	var pot := Vector3(1.55, 0.73, 0.05)
	model("cauldron", pot, 0.022, 1.0, 0.78)
	_liquid(pot + Vector3(0, 1.21, 0))
	_fire(pot)
	ladle = model("ladle", pot + Vector3(0, 1.20, 0), 0.016, 1.0, 0.85)
	mushroom = model("mushroom", Vector3(3.45, 0.74, 0.20), 0.018, 1.0, 1.0)
	_lanterns(room)
	_buttons()


func _buttons() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	var row := HBoxContainer.new()
	row.position = Vector2(300, 640)
	row.add_theme_constant_override("separation", 16)
	layer.add_child(row)
	for item in [["Diam", "idle"], ["Datang", "walk"], ["Senang", "happy"], ["Marah", "angry"]]:
		var b := Button.new()
		b.text = item[0]
		b.custom_minimum_size = Vector2(158, 64)
		b.add_theme_font_size_override("font_size", 26)
		b.pressed.connect(play.bind(item[1]))
		row.add_child(b)


func _lanterns(room: Node) -> void:
	var lamp: Node3D = room.find_child("Lantern*", true, false)
	if lamp == null:
		return
	for x in [-2.3, 2.3]:
		var copy: Node3D = lamp.duplicate()
		add_child(copy)
		copy.position = Vector3(x, 5.55, -2.2)
		lanterns.append(copy)
	lamp.visible = false


func _liquid(at: Vector3) -> void:
	var disc := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.50
	mesh.bottom_radius = 0.50
	mesh.height = 0.04
	mesh.radial_segments = 48
	mesh.rings = 1
	var m := ShaderMaterial.new()
	m.shader = LIQUID
	mesh.material = m
	disc.mesh = mesh
	disc.position = at
	add_child(disc)
	for i in 9:
		var b := _ball(Vector3.ZERO, 0.085, "glass_green", 0.012)
		bubbles.append({"node": b, "at": at, "phase": i / 9.0, "angle": i * 2.4, "r": 0.10 + (i % 4) * 0.09})
	for i in 7:
		steam.append({"node": _ball(Vector3.ZERO, 0.14, "cream", 0.0), "at": at, "phase": i / 7.0})


func _ball(at: Vector3, radius: float, color: String, width: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 16
	mesh.rings = 8
	node.mesh = mesh
	node.material_override = Gaya.material(color, width, 1.0)
	node.position = at
	add_child(node)
	return node


func _fire(pot: Vector3) -> void:
	for i in 9:
		var flame := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		var tall := 0.34 + 0.22 * float(i % 3)
		mesh.top_radius = 0.0
		mesh.bottom_radius = 0.11 + 0.02 * (i % 2)
		mesh.height = tall
		mesh.radial_segments = 14
		mesh.rings = 8
		var m := ShaderMaterial.new()
		m.shader = FLAME
		m.set_shader_parameter("seed", i * 1.7)
		mesh.material = m
		flame.mesh = mesh
		var a := i * TAU / 9.0
		flame.position = pot + Vector3(cos(a) * 0.34, 0.10 + tall / 2.0, sin(a) * 0.30 + 0.12)
		add_child(flame)


func play(name: String) -> void:
	anim.play(name, 0.22)


func _unhandled_key_input(event: InputEvent) -> void:
	if event.pressed and event.keycode >= KEY_1 and event.keycode <= KEY_4:
		play(["idle", "walk", "happy", "angry"][event.keycode - KEY_1])


func _process(delta: float) -> void:
	t += delta
	ladle.rotation = Vector3(sin(t * 2.2) * 0.10, sin(t * 2.2 + 1.6) * 0.35, -0.12 + cos(t * 2.2) * 0.10)
	for b in bubbles:
		var u := fmod(t * 0.55 + b.phase, 1.0)
		b.node.position = b.at + Vector3(cos(b.angle) * b.r, u * 0.16, sin(b.angle) * b.r)
		b.node.scale = Vector3.ONE * (sin(u * PI) if u < 0.92 else 0.001)
	for s in steam:
		var u := fmod(t * 0.28 + s.phase, 1.0)
		s.node.position = s.at + Vector3(sin(u * 7.0 + s.phase * 9.0) * 0.22, 0.25 + u * 1.5, -0.1)
		s.node.scale = Vector3.ONE * maxf(0.001, sin(u * PI) * (0.45 + u * 0.55))
	for i in lanterns.size():
		lanterns[i].rotation.z = sin(t * 1.3 + i * 2.0) * 0.06
	var breath := sin(t * 2.6)
	mushroom.scale = Vector3(1.0 - breath * 0.012, 1.0 + breath * 0.025, 1.0 - breath * 0.012)
