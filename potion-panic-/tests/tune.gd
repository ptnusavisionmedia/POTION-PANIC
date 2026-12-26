extends SceneTree
## Simulasi penyetelan: rasio penjualan terhadap nilai dasar untuk tiga kecepatan pemain.
## godot --headless --path . -s tests/tune.gd
const Data = preload("res://data/game_data.gd")
const Level = preload("res://logic/level_model.gd")
const Bot = preload("res://tests/bot.gd")


func _init() -> void:
	for patience in [55.0, 40.0, 34.0, 30.0, 26.0]:
		print("sabar dasar %d" % patience)
		for gap in [0.7, 1.5, 2.5]:
			var line := "  jeda ketuk %.1f:" % gap
			for n in range(6, 16):
				var m := Level.new()
				m.setup(n, {})
				m.base_patience = patience
				Bot.play(m, gap)
				line += "  L%d %3d%% m%d" % [n, m.score * 100 / m.base_total, m.angry]
			print(line)
	quit()
