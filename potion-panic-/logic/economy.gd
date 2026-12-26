## Rumus uang (catatan 16 bagian 5). Semua bilangan bulat.
const Data = preload("res://data/game_data.gd")


static func sale(price: int, ratio: float, register_pct: int, bonus: int) -> int:
	var tip := 100
	if ratio > 0.6:
		tip = 150
	elif ratio >= 0.3:
		tip = 120
	var total := price * tip / 100 + bonus
	if ratio >= 0.3:
		total += price * register_pct / 100
	return total


static func target(base: int, star: int, chapter: int) -> int:
	return (base * Data.TARGET_PCT[chapter][star - 1] + 99) / 100


static func stars(score: int, base: int, chapter: int) -> int:
	var n := 0
	for s in [1, 2, 3]:
		if score >= target(base, s, chapter):
			n = s
	return n
