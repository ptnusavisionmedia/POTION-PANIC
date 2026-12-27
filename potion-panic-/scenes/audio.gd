extends Node
## Pemutar suara. Semua berkas di assets/audio berlisensi CC0 (lihat assets/audio/LISENSI.md).

const IDS := ["tap", "back", "popup", "deny", "add", "place", "chop", "stir", "heat", "pour", "ready", "warning", "burned", "wipe", "fan",
	"bin", "bottle", "served", "wrong", "arrive", "angry", "sneeze", "frog", "smoke", "swap", "star", "buy", "win", "lose", "page",
	"door", "tick", "loop_bubble", "loop_fire"]
const VARIED := ["tap", "add", "chop", "wipe", "fan", "served", "stir", "place"]  # tinggi nada diacak sedikit supaya tidak monoton

var sfx_volume := 0.8
var music_volume := 0.6
var sounds := {}
var players: Array = []
var next_player := 0
var music := AudioStreamPlayer.new()
var duck := 1.0  # musik mengecil sebentar saat jingle hasil
var loops := {}  # nama -> pemutar suara berulang (gelembung, api)


func _ready() -> void:
	for id in IDS:
		sounds[id] = load("res://assets/audio/%s.ogg" % id)
	for i in 10:
		var p := AudioStreamPlayer.new()
		add_child(p)
		players.append(p)
	add_child(music)
	# Ulang lewat sinyal: mode loop AudioStreamWAV pernah membuat aplikasi mati di HP (SIGSEGV).
	music.finished.connect(music.play)
	for id in ["loop_bubble", "loop_fire"]:
		var p := AudioStreamPlayer.new()
		p.stream = sounds[id]
		add_child(p)
		loops[id] = {"player": p, "want": 0.0, "level": 0.0}
		p.finished.connect(p.play)


func play(id: String, pitch := 1.0) -> void:
	if not sounds.has(id) or sfx_volume <= 0.0:
		return
	var p: AudioStreamPlayer = players[next_player]
	next_player = (next_player + 1) % players.size()
	p.stream = sounds[id]
	p.volume_db = linear_to_db(sfx_volume)
	p.pitch_scale = pitch * (randf_range(0.94, 1.06) if id in VARIED else 1.0)
	p.play()
	if id in ["win", "lose"]:
		duck = 0.25
		create_tween().tween_property(self, "duck", 1.0, 1.2).set_delay(1.3)


## Keras suara berulang (0 = berhenti); perubahannya dihaluskan di _process.
func ambience(id: String, level: float) -> void:
	loops[id].want = level


func _process(delta: float) -> void:
	for id in loops:
		var l: Dictionary = loops[id]
		l.level = move_toward(l.level, l.want * sfx_volume, delta * 2.5)
		if l.level > 0.001:
			l.player.volume_db = linear_to_db(l.level)
			if not l.player.playing:
				l.player.play()
		elif l.player.playing:
			l.player.stop()
	music.volume_db = linear_to_db(maxf(music_volume * 0.45 * duck, 0.0001))


## track: "menu", "shop", atau "festival".
func play_music(track: String) -> void:
	var stream: AudioStream = load("res://assets/audio/mus_%s.ogg" % track)
	if music.stream != stream:
		music.stream = stream
		music.play()


func set_volumes(sfx: float, mus: float) -> void:
	sfx_volume = sfx
	music_volume = mus


func _exit_tree() -> void:
	music.stop()
	for p in players:
		p.stop()
	for id in loops:
		loops[id].player.stop()
