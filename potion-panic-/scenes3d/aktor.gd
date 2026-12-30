extends Node3D
## Gerak pelanggan: napas, kedip, lirikan, senang, marah. Dipanggil lewat mood("idle"/"happy"/"angry").

# Sudut dalam radian per sisi (L, R). Urutan tiap vektor adalah angkat bahu
# ke depan, buka bahu ke samping, tekuk siku, arahkan lengan bawah ke luar.
# Model memiliki panjang lengan dan sudut pergelangan awal yang berbeda.
const GREETINGS := {
	&"farmer": [Vector4(0.53, 0.05, 1.04, -0.15), Vector4(1.01, 0.22, 1.35, 0.30)],
	&"knight": [Vector4(0.37, 0.00, 1.15, -0.21), Vector4(0.58, -0.05, 1.50, -0.52)],
	&"witch": [Vector4(0.28, 0.08, 0.87, 0.00), Vector4(0.99, 0.29, 1.33, 0.28)],
	&"goblin": [Vector4(1.00, 0.31, 1.26, 0.10), Vector4(0.78, 0.13, 1.10, 0.22)],
	&"granny": [Vector4(0.67, 0.05, 1.16, -0.27), Vector4(0.70, 0.04, 1.14, -0.30)],
	&"dragon": [Vector4(0.60, 0.45, 0.64, 0.45), Vector4(0.60, 0.45, 0.64, 0.45)],
	# Bahu kiri tetap rendah karena ada burung beo yang bertengger.
	&"pirate": [Vector4(0.12, 0.06, 1.09, 0.10), Vector4(1.04, 0.18, 1.39, 0.29)],
	&"robot": [Vector4(0.69, 0.22, 1.24, 0.32), Vector4(0.91, 0.22, 1.24, 0.42)],
	&"ghost": [Vector4(0.26, 0.24, 0.02, 0.41), Vector4(0.26, 0.24, 0.02, 0.41)],
	&"princess": [Vector4(0.74, -0.06, 1.25, -0.31), Vector4(0.38, 0.02, 0.95, 0.18)],
}

const PROTESTS := {
	&"farmer": [Vector4(0.68, 0.26, 0.84, -0.20), Vector4(0.32, 0.24, 0.37, -0.19)],
	&"knight": [Vector4(0.49, 0.25, 0.80, -0.25), Vector4(0.49, 0.25, 0.80, -0.25)],
	&"witch": [Vector4(0.73, 0.20, 0.83, 0.18), Vector4(0.22, 0.18, 0.63, -0.05)],
	&"goblin": [Vector4(0.61, 0.18, 0.91, -0.25), Vector4(0.62, 0.26, 0.89, 0.09)],
	&"granny": [Vector4(0.38, 0.19, 0.68, -0.22), Vector4(0.59, 0.21, 0.86, -0.08)],
	&"dragon": [Vector4(0.41, 0.30, 0.60, 0.15), Vector4(0.41, 0.30, 0.60, 0.15)],
	&"pirate": [Vector4(0.10, 0.05, 0.46, -0.24), Vector4(0.75, 0.12, 1.04, -0.43)],
	&"robot": [Vector4(0.42, 0.14, 0.82, -0.13), Vector4(0.42, 0.14, 0.82, -0.13)],
	# Kedua tangan Hantu sudah menengadah saat diam, cukup dekatkan ke bola cahaya.
	&"ghost": [Vector4(0.20, 0.05, 0.0, 0.08), Vector4(0.20, 0.05, 0.0, 0.08)],
	&"princess": [Vector4(0.51, 0.17, 1.03, -0.45), Vector4(0.32, 0.18, 0.75, -0.24)],
}

var greeting: Array
var protest: Array
var target := "idle"
var happy := 0.0
var angry := 0.0
var time := 0.0
var since := 0.0
var blink_at := 1.5
var body: Node3D
var head: Node3D
var arms: Array = []
var elbows: Array = []
var lids: Array = []
var shuts := [0.0, 0.0]
var brows: Array = []
var mouths := {}
var floating := false


func _ready() -> void:
	greeting = GREETINGS.get(name, GREETINGS[&"farmer"])
	protest = PROTESTS.get(name, PROTESTS[&"farmer"])
	body = get_node("body")
	head = body.get_node("head")
	for s in ["L", "R"]:
		arms.append(body.get_node("arm" + s))
		elbows.append(body.get_node("arm%s/elbow" % s))
		lids.append(head.get_node_or_null("lid" + s))
		brows.append(head.get_node_or_null("brow" + s))
	for m in ["idle", "happy", "angry"]:
		mouths[m] = head.get_node_or_null("mouth_" + m)
	floating = get_meta("floating", false)
	time = randf() * 10.0
	_apply(0.0)


func mood(name: String) -> void:
	if name != target:
		target = name
		since = 0.0


func _process(delta: float) -> void:
	time += delta
	since += delta
	happy = move_toward(happy, 1.0 if target == "happy" else 0.0, delta * 5.0)
	angry = move_toward(angry, 1.0 if target == "angry" else 0.0, delta * 4.0)
	if time > blink_at + 0.16:
		blink_at = time + randf_range(1.8, 4.5)
	_apply(clampf(1.0 - absf(time - blink_at - 0.08) / 0.08, 0.0, 1.0))


func _apply(blink: float) -> void:
	var breath := sin(time * 2.1)
	var hop := absf(sin(since * 7.5)) * exp(-since * 1.3) * happy
	var shake := sin(time * 31.0) * angry
	position.y = hop * 0.30 + (0.14 + 0.09 * sin(time * 1.6) if floating else 0.0)
	body.scale = Vector3(1.0 + breath * 0.004, 1.0 + breath * 0.009 - hop * 0.03, 1.0 + breath * 0.012)
	body.rotation = Vector3(0.07 * angry, 0.0, sin(time * 0.8) * 0.012 + shake * 0.008)
	var look := sin(time * 0.55) * 0.14 + sin(time * 1.31) * 0.05
	head.rotation = Vector3(
		sin(time * 1.2) * 0.025 - 0.10 * happy + 0.11 * angry,
		look * (1.0 - angry * 0.7) + shake * 0.05,
		sin(time * 0.9) * 0.025 + sin(since * 9.0) * 0.07 * happy)
	for k in 2:
		var s := -1.0 if k == 0 else 1.0
		var lift: Vector4 = greeting[k]
		var demand: Vector4 = protest[k]
		var pose := lift * smoothstep(0.0, 1.0, happy) + demand * smoothstep(0.0, 1.0, angry)
		# Gerakkan lengan bawah di depan dada agar tangan tidak memasuki antrean sebelah.
		var wave := sin(since * 10.0 + s) * 0.13 * happy * smoothstep(0.72, 1.0, lift.x)
		var arm: Node3D = arms[k]
		var elbow: Node3D = elbows[k]
		arm.rotation = Vector3(
			sin(time * 2.1 + s) * 0.02 - pose.x,
			0.0,
			s * (0.02 * breath + pose.y))
		elbow.rotation = Vector3(-pose.z + shake * 0.04, s * (pose.w + wave), 0.0)
		if lids[k] and lids[k].get_blend_shape_count() > 0:
			# Sudut mata tetap di tempat saat kelopak dan iris menutup.
			var squint := 0.23 * happy + 0.17 * angry
			var shut := snappedf(lerpf(squint, 1.0, blink), 0.01)
			# Mengisi nilai yang sama pun membuat Godot menghitung ulang bentuk kelopak (mahal).
			if shut != shuts[k]:
				shuts[k] = shut
				lids[k].set_blend_shape_value(0, shut)
		elif lids[k]:
			# Naga dan robot memakai poros kelopak mekanis.
			var open := -0.66 + 0.22 * happy + 0.18 * angry
			lids[k].rotation.x = lerpf(open, 0.80, blink)
		if brows[k]:
			var brow: Node3D = brows[k]
			brow.rotation.z = s * (0.40 * angry - 0.06 * happy) + sin(time * 0.7) * 0.02 * s
			brow.position.y = brow.get_meta("y") + 0.022 * happy - 0.020 * angry
	var face := "happy" if happy > 0.5 else ("angry" if angry > 0.5 else "idle")
	for m in mouths:
		if mouths[m]:
			mouths[m].visible = m == face
