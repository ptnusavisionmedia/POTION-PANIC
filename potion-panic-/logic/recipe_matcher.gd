const Data = preload("res://data/game_data.gd")


## Kembalikan id resep yang cocok, atau "" kalau gagal.
static func find(items: Array, heat: String, level: int) -> String:
	var have := items.duplicate()
	have.sort()
	for id in Data.RECIPES:
		var r: Dictionary = Data.RECIPES[id]
		if r.unlock > level or (level >= 4 and r.heat != heat):
			continue
		var want: Array = r.items.duplicate()
		want.sort()
		if want == have:
			return id
	return ""
