extends Node3D
## Gerak pelanggan: napas, kedip, lirikan, senang, marah. Dipanggil lewat mood("idle"/"happy"/"angry").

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
var brows: Array = []
var mouths := {}
var floating := false


func _ready() -> void:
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
		var wave := sin(since * 12.0) * 0.22 * happy
		var arm: Node3D = arms[k]
		var elbow: Node3D = elbows[k]
		arm.rotation = Vector3(
			sin(time * 2.1 + s) * 0.02 - 0.45 * angry,
			0.0,
			s * (0.02 * breath + 1.75 * happy + 0.28 * angry))
		elbow.rotation = Vector3(-0.85 * angry + 0.55 * happy + shake * 0.05, 0.0, s * (1.0 * happy + wave - 0.2 * angry))
		if lids[k] and lids[k].get_blend_shape_count() > 0:
			# Sudut mata tetap di tempat saat kelopak dan iris menutup.
			var squint := 0.23 * happy + 0.17 * angry
			lids[k].set_blend_shape_value(0, lerpf(squint, 1.0, blink))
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
