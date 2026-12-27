extends Node3D
## Bahan yang hidup: gerak khas tiap bahan dan partikel sihirnya.
## Anak pertama adalah modelnya (alas di y = 0, tinggi sekitar 1,1).

const KILAU = preload("res://scenes3d/kilau.gdshader")

# warna, jumlah, umur, ukuran, arah naik (gravitasi y), bintang, letak pancaran, lebar pancaran
const VFX := {
	"mushroom": ["FFD7A8", 7, 2.4, 0.11, 0.10, false, Vector3(0, 0.55, 0.2), 0.45],
	"mint": ["9CFFC8", 6, 1.8, 0.14, 0.14, true, Vector3(0, 0.65, 0.2), 0.50],
	"phoenix": ["FF8A1E", 12, 1.2, 0.13, 0.75, false, Vector3(0.05, 0.55, 0.15), 0.35],
	"crystal": ["BFE4FF", 7, 1.1, 0.20, 0.0, true, Vector3(0, 0.70, 0.25), 0.55],
	"bone": ["6AF5E0", 6, 1.9, 0.12, 0.12, false, Vector3(0, 0.55, 0.2), 0.40],
	"bone_chopped": ["FFE9B0", 5, 1.4, 0.13, 0.10, true, Vector3(0, 0.35, 0.2), 0.45],
	"slime": ["CFFF9A", 7, 1.7, 0.12, 0.45, false, Vector3(0, 0.45, 0.35), 0.40],
	"flower": ["E7A8FF", 8, 2.2, 0.13, -0.08, true, Vector3(0, 0.85, 0.2), 0.50],
	"root": ["FFE45C", 7, 1.5, 0.13, 0.20, true, Vector3(0, 0.70, 0.2), 0.50],
	"dew": ["CDEBFF", 6, 1.5, 0.15, -0.20, true, Vector3(0, 0.75, 0.25), 0.40],
	"scale": ["FFB23E", 9, 1.3, 0.13, 0.40, false, Vector3(0, 0.45, 0.25), 0.45],
}

static var materials := {}
static var quads := {}

var what := ""
var clock := randf() * 20.0
var jump := 0.0
var sparks: CPUParticles3D


static func make(id: String, model: Node3D, particles := false) -> Node3D:
	var node: Node3D = load("res://scenes3d/hidup.gd").new()
	node.what = id
	node.add_child(model)
	if particles:
		node.enchant()
	return node


func _ready() -> void:
	# salinan (duplicate) tidak membawa variabel, jadi nama diambil dari anaknya
	if what == "":
		what = str(get_child(0).name).trim_prefix("ing_")


func pop() -> void:
	jump = 1.0


func enchant() -> void:
	if sparks or not VFX.has(what):
		return
	var v: Array = VFX[what]
	sparks = particles(Color(v[0]), v[1], v[2], v[3], v[5])
	sparks.position = v[6]
	sparks.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	sparks.emission_box_extents = Vector3(v[7], v[7] * 0.6, 0.08)
	sparks.direction = Vector3.UP
	sparks.spread = 70.0
	sparks.gravity = Vector3(0, v[4], 0)
	sparks.initial_velocity_min = 0.03
	sparks.initial_velocity_max = 0.16
	sparks.preprocess = v[2]
	add_child(sparks)


static func particles(color: Color, amount: int, life: float, size: float, star: bool) -> CPUParticles3D:
	var key := "%s|%.3f|%d" % [color.to_html(), size, int(star)]
	if not quads.has(key):
		if not materials.has(star):
			var m := ShaderMaterial.new()
			m.shader = KILAU
			m.set_shader_parameter("bintang", 1.0 if star else 0.0)
			materials[star] = m
		var quad := QuadMesh.new()
		quad.size = Vector2.ONE * size * 1.4
		quad.material = materials[star]
		quads[key] = quad
	var p := CPUParticles3D.new()
	p.local_coords = true
	p.mesh = quads[key]
	p.amount = amount
	p.lifetime = life
	p.randomness = 0.6
	p.scale_amount_min = 0.55
	p.scale_amount_max = 1.25
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.2, 0.7, 1.0])
	fade.colors = PackedColorArray([Color(color, 0.0), color, Color(color, 0.85), Color(color, 0.0)])
	p.color_ramp = fade
	return p


func _process(delta: float) -> void:
	if what == "" or not is_visible_in_tree():
		return
	clock += delta
	var model := get_child(0) as Node3D
	var t := clock
	var turn := Vector3.ZERO
	var up := 0.0
	var size := Vector3.ONE
	match what:
		"mushroom":  # bernapas kenyal
			var b := sin(t * 2.6) * 0.035
			size = Vector3(1.0 + b, 1.0 - b, 1.0 + b)
		"mint":  # tertiup angin
			turn.z = sin(t * 1.9) * 0.085 + sin(t * 4.3) * 0.02
			turn.y = sin(t * 1.1) * 0.22
		"phoenix":  # melayang dan berkibar
			up = 0.05 + sin(t * 2.4) * 0.05
			turn.z = sin(t * 2.4 + 1.0) * 0.10
			turn.y = sin(t * 3.7) * 0.25
		"crystal":  # berputar pelan
			turn.y = sin(t * 0.9) * 0.45
			size = Vector3.ONE * (1.0 + maxf(0.0, sin(t * 2.2)) * 0.045)
		"bone":  # melayang berayun
			up = 0.04 + sin(t * 1.8) * 0.045
			turn.z = sin(t * 1.3) * 0.12
		"bone_chopped":  # berderak
			var k := fmod(t, 2.6)
			if k < 0.35:
				up = sin(k / 0.35 * PI) * 0.10
				turn.z = sin(k * 36.0) * 0.06
		"slime":  # melompat kenyal
			var k := fmod(t, 2.2)
			if k < 0.55:
				var h := sin(k / 0.55 * PI)
				up = h * 0.17
				size = Vector3(1.0 - h * 0.08, 1.0 + h * 0.14, 1.0 - h * 0.08)
			else:
				var squash := sin((k - 0.55) * 18.0) * exp(-(k - 0.55) * 5.0) * 0.14
				size = Vector3(1.0 + squash, 1.0 - squash, 1.0 + squash)
		"flower":  # mekar bergoyang
			turn.z = sin(t * 1.5) * 0.09
			turn.y = sin(t * 1.0) * 0.20
			size = Vector3.ONE * (1.0 + sin(t * 2.0) * 0.03)
		"root":  # mandrake: diam, lalu bergoyang jahil
			var k := fmod(t, 3.0)
			if k < 0.9:
				turn.z = sin(k * 21.0) * 0.16 * (1.0 - k / 0.9)
				up = absf(sin(k * 10.5)) * 0.08 * (1.0 - k / 0.9)
			size.y = 1.0 + sin(t * 3.0) * 0.02
		"dew":  # tetes bergetar
			var b := sin(t * 3.2) * 0.025 + sin(t * 7.1) * 0.010
			size = Vector3(1.0 - b, 1.0 + b, 1.0 - b)
		"scale":  # memantulkan cahaya
			turn.y = sin(t * 1.4) * 0.38
			up = 0.02 + sin(t * 2.0) * 0.025
	if jump > 0.0:
		jump = maxf(0.0, jump - delta * 3.2)
		var h := sin((1.0 - jump) * PI)
		up += h * 0.34
		size *= Vector3(1.0 - h * 0.12, 1.0 + h * 0.18, 1.0 - h * 0.12)
	model.position.y = up
	model.rotation = turn
	model.scale = size
