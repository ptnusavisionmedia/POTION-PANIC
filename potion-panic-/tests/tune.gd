extends SceneTree
## Simulasi keseimbangan tanpa upgrade untuk tiga kecepatan pemain (detik per ketukan).
## Tiap level: bintang / pelanggan marah / persen pelanggan terlayani.
## godot --headless --path . -s tests/tune.gd
const Level = preload("res://logic/level_model.gd")
const Bot = preload("res://tests/bot.gd")


func _init() -> void:
	for gap in [1.0, 1.8, 2.6]:
		var line := "jeda %.1f:" % gap
		for n in range(1, 16):
			var m := Level.new()
			m.setup(n, {"cauldron": 1} if n >= 3 else {})  # kuali kedua wajib dibeli sebelum Level 3
			m.tutorial = false
			var total: int = m.queue.size()
			var served := [0]
			var wait := 0.0
			var guard := 0
			while not m.finished and guard < 20000:
				guard += 1
				m.tick(0.1)
				wait -= 0.1
				if wait <= 0.0:
					var before: int = m.score
					if Bot._act(m):
						wait = gap
					if m.score > before:
						served[0] += 1
			line += "  L%d *%d m%d %d%%" % [n, m.star_count(), m.angry, served[0] * 100 / total]
		print(line)
	quit()
