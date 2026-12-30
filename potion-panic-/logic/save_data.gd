## Progres pemain dan file simpan (catatan 05 dan 06).
const Data = preload("res://data/game_data.gd")
const SavePath = "user://save.json"

var coins := 0
var stars := {}  # nomor level -> bintang terbaik
var cleared: Array = []
var upgrades := {}
var met: Array = []  # pelanggan yang ulahnya sudah dijelaskan
var replay: Array = []  # level yang tutorialnya diminta diulang walau sudah dimenangkan
var settings := {"music": 0.6, "sfx": 0.8, "vibrate": true, "sharp": true, "lang": "id"}


func unlocked(n: int) -> bool:
	if n == 1:
		return true
	if not (n - 1) in cleared:
		return false
	return total_stars() >= (16 if n > 10 else (7 if n > 5 else 0))


func total_stars() -> int:
	var t := 0
	for k in stars:
		t += stars[k]
	return t


func reached() -> int:
	var top := 0
	for n in cleared:
		top = maxi(top, n)
	return top + 1


## Harga tingkat berikutnya, atau -1 kalau sudah maksimal.
func price_of(id: String) -> int:
	var tier: int = upgrades.get(id, 0)
	var prices: Array = Data.UPGRADE_INFO[id].prices
	return -1 if tier >= prices.size() else prices[tier]


func buy(id: String) -> bool:
	var price := price_of(id)
	if price < 0 or coins < price or reached() < Data.UPGRADE_INFO[id].unlock:
		return false
	coins -= price
	upgrades[id] = upgrades.get(id, 0) + 1
	return true


func reset() -> void:
	coins = 0
	stars = {}
	cleared = []
	upgrades = {}
	replay = []
	met = []


func apply_result(n: int, won: bool, score: int, got: int) -> Dictionary:
	var gain := 0
	var new_stars: int = maxi(0, got - stars.get(n, 0)) if won else 0
	if not won:
		gain = score * 25 / 100
	elif n in cleared:
		gain = score * 50 / 100 + new_stars * 20
	else:
		gain = score + 30 + new_stars * 20
		cleared.append(n)
		gain += {5: 100, 10: 200}.get(n, 0)
	if new_stars > 0:
		stars[n] = got
	coins += gain
	return {"coins": gain, "new_stars": new_stars}


func to_text() -> String:
	var s := {}
	for k in stars:
		s[str(k)] = stars[k]
	return JSON.stringify({"version": 1, "coins": coins, "stars": s, "cleared": cleared, "upgrades": upgrades, "replay": replay, "met": met, "settings": settings})


## null kalau teksnya rusak.
static func from_text(text: String):
	var json := JSON.new()
	if json.parse(text) != OK or not json.data is Dictionary or int(json.data.get("version", 0)) != 1:
		return null
	var d: Dictionary = json.data
	var out = new()
	out.coins = maxi(0, int(d.get("coins", 0)))
	var s = d.get("stars", {})
	if s is Dictionary:
		for k in s:
			out.stars[int(k)] = clampi(int(s[k]), 0, 3)
	var c = d.get("cleared", [])
	if c is Array:
		for n in c:
			out.cleared.append(int(n))
	var u = d.get("upgrades", {})
	if u is Dictionary:
		for k in u:
			if Data.UPGRADES.has(k):
				out.upgrades[k] = clampi(int(u[k]), 0, Data.UPGRADES[k].size())
	var again = d.get("replay", [])
	if again is Array:
		for n in again:
			out.replay.append(int(n))
	var known = d.get("met", [])
	if known is Array:
		for who in known:
			if Data.CUSTOMERS.has(who):
				out.met.append(who)
	var g = d.get("settings", {})
	if g is Dictionary:
		for k in ["music", "sfx"]:
			out.settings[k] = clampf(float(g.get(k, out.settings[k])), 0.0, 1.0)
		out.settings.vibrate = bool(g.get("vibrate", true))
		out.settings.sharp = bool(g.get("sharp", true))
		out.settings.lang = "en" if g.get("lang", "id") == "en" else "id"
	return out


static func load_file(path: String = SavePath):
	for p in [path, path + ".bak"]:
		if FileAccess.file_exists(p):
			var data = from_text(FileAccess.get_file_as_string(p))
			if data != null:
				return data
	if FileAccess.file_exists(path):
		DirAccess.rename_absolute(path, path + ".corrupt")
	return new()


func save_file(path: String = SavePath) -> bool:
	var tmp := path + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return false
	f.store_string(to_text())
	f.close()
	if FileAccess.file_exists(path):
		DirAccess.copy_absolute(path, path + ".bak")
		DirAccess.remove_absolute(path)
	return DirAccess.rename_absolute(tmp, path) == OK
