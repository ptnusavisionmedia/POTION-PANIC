extends Node
## Semua suara disintesis di sini (buatan sendiri, bebas hak cipta).
## Kalau ada assets/audio/<nama>.ogg, file itu yang dipakai.

const RATE := 22050

var sfx_volume := 0.8
var music_volume := 0.6
var sounds := {}
var players: Array = []
var music := AudioStreamPlayer.new()
var next_player := 0


func _ready() -> void:
	for i in 6:
		var p := AudioStreamPlayer.new()
		add_child(p)
		players.append(p)
	add_child(music)
	# Ulang lewat sinyal: mode loop AudioStreamWAV membuat aplikasi mati di HP (SIGSEGV).
	music.finished.connect(music.play)
	# nama: [daftar nada [frekuensi awal, akhir, lama, keras, bentuk]]
	var recipes := {
		"tap": [[520, 760, 0.07, 0.5, "sine"]],
		"deny": [[220, 220, 0.09, 0.4, "square"], [165, 165, 0.14, 0.4, "square"]],
		"add": [[600, 180, 0.16, 0.7, "sine"]],
		"chop": [[0, 0, 0.06, 0.8, "noise"], [160, 90, 0.07, 0.7, "sine"]],
		"stir": [[260, 420, 0.18, 0.5, "sine"], [420, 250, 0.18, 0.5, "sine"], [260, 460, 0.2, 0.4, "sine"]],
		"ready": [[784, 784, 0.1, 0.5, "sine"], [988, 988, 0.1, 0.5, "sine"], [1319, 1319, 0.28, 0.5, "sine"]],
		"warning": [[880, 880, 0.08, 0.45, "square"], [0, 0, 0.08, 0.0, "noise"], [880, 880, 0.08, 0.45, "square"]],
		"burned": [[0, 0, 0.5, 0.9, "noise"], [120, 40, 0.4, 0.9, "sine"]],
		"wipe": [[0, 0, 0.14, 0.35, "noise"]],
		"bin": [[180, 80, 0.14, 0.7, "square"]],
		"bottle": [[300, 900, 0.22, 0.5, "sine"], [1200, 1200, 0.06, 0.4, "sine"]],
		"served": [[988, 988, 0.07, 0.5, "square"], [1319, 1319, 0.2, 0.45, "square"]],
		"wrong": [[330, 250, 0.18, 0.5, "square"], [250, 180, 0.25, 0.5, "square"]],
		"arrive": [[1046, 1046, 0.12, 0.35, "sine"], [1318, 1318, 0.25, 0.3, "sine"]],
		"angry": [[180, 110, 0.35, 0.6, "square"]],
		"sneeze": [[500, 900, 0.18, 0.4, "sine"], [0, 0, 0.35, 0.8, "noise"]],
		"frog": [[140, 190, 0.12, 0.7, "square"], [0, 0, 0.05, 0.0, "noise"], [130, 200, 0.16, 0.7, "square"]],
		"smoke": [[0, 0, 0.4, 0.4, "noise"]],
		"swap": [[500, 1000, 0.1, 0.4, "sine"], [1000, 600, 0.1, 0.4, "sine"], [600, 1400, 0.16, 0.4, "sine"]],
		"win": [[523, 523, 0.14, 0.5, "square"], [659, 659, 0.14, 0.5, "square"], [784, 784, 0.14, 0.5, "square"], [1046, 1046, 0.45, 0.5, "square"]],
		"lose": [[392, 392, 0.22, 0.5, "sine"], [330, 330, 0.22, 0.5, "sine"], [262, 196, 0.5, 0.5, "sine"]],
		"buy": [[1175, 1175, 0.08, 0.45, "square"], [1568, 1568, 0.22, 0.45, "square"]],
	}
	for id in recipes:
		var path := "res://assets/audio/%s.ogg" % id
		sounds[id] = load(path) if ResourceLoader.exists(path) else _make(recipes[id])


func _make(notes: Array) -> AudioStreamWAV:
	var data := PackedByteArray()
	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	for n in notes:
		var count := int(n[2] * RATE)
		var start := data.size()
		data.resize(start + count * 2)
		var phase := 0.0
		for i in count:
			var u := float(i) / count
			phase += lerpf(n[0], n[1], u) / RATE
			var v := 0.0
			match n[4]:
				"sine": v = sin(phase * TAU)
				"square": v = 0.45 * signf(sin(phase * TAU))
				"noise": v = rng.randf_range(-1.0, 1.0) * 0.6
			# pudar halus di awal dan akhir supaya tidak "klik"
			var env := minf(1.0, i / 120.0) * (1.0 - u)
			data.encode_s16(start + i * 2, int(v * env * n[3] * 14000))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = RATE
	s.data = data
	return s


func play(id: String) -> void:
	if not sounds.has(id) or sfx_volume <= 0.0:
		return
	var p: AudioStreamPlayer = players[next_player]
	next_player = (next_player + 1) % players.size()
	p.stream = sounds[id]
	p.volume_db = linear_to_db(sfx_volume)
	p.pitch_scale = randf_range(0.95, 1.05) if id == "tap" else 1.0
	p.play()


## track: "menu", "shop", atau "festival". Melodi pendek berulang.
func play_music(track: String) -> void:
	if not sounds.has("mus_" + track):
		var path := "res://assets/audio/mus_%s.ogg" % track
		if ResourceLoader.exists(path):
			sounds["mus_" + track] = load(path)
		else:
			var tunes := {"menu": [0.32, [0, 4, 7, 12, 7, 4, 5, 9, 12, 9, 7, 4]],
				"shop": [0.22, [0, 7, 4, 7, 2, 9, 5, 9, 4, 11, 7, 11, 5, 12, 9, 7]],
				"festival": [0.19, [0, 4, 7, 11, 12, 11, 7, 4, 2, 5, 9, 12, 14, 12, 9, 5]]}
			var notes: Array = []
			for step in tunes[track][1]:
				var f := 261.6 * pow(2.0, step / 12.0)
				notes.append([f, f, tunes[track][0], 0.35, "sine"])
			sounds["mus_" + track] = _make(notes)
	var stream = sounds["mus_" + track]
	if music.stream != stream:
		music.stream = stream
		music.play()
	set_volumes(sfx_volume, music_volume)


func set_volumes(sfx: float, mus: float) -> void:
	sfx_volume = sfx
	music_volume = mus
	music.volume_db = linear_to_db(maxf(mus * 0.35, 0.0001))


func _exit_tree() -> void:
	music.stop()
	for p in players:
		p.stop()
