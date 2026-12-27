const Data = preload("res://data/game_data.gd")
const Recipes = preload("res://logic/recipe_matcher.gd")

enum { EMPTY, FILLED, BREWING, READY, DIRTY }

const FAIL := "fail"

var state := EMPTY
var items: Array = []
var heat := "low"
var result := ""
var time_left := 0.0
var brew_time := 0.0
var wipes := 0
var on_fire := 0.0  # sisa detik terbakar (bersin naga)
var fire_taps := 0


func accepts_items() -> bool:
	return on_fire <= 0.0 and (state == EMPTY or state == FILLED) and items.size() < Data.MAX_ITEMS


func add(item: String) -> bool:
	if not accepts_items():
		return false
	items.append(item)
	state = FILLED
	return true


## Buang isi kuali, juga yang sudah diaduk atau matang. Kuali gosong tetap harus dilap.
func empty() -> bool:
	if on_fire > 0.0 or state == EMPTY or state == DIRTY:
		return false
	_reset()
	return true


func toggle_heat() -> bool:
	if on_fire > 0.0 or (state != EMPTY and state != FILLED):
		return false
	heat = "high" if heat == "low" else "low"
	return true


func stir(level: int, upgrades: Dictionary) -> bool:
	if on_fire > 0.0 or state != FILLED:
		return false
	var id := Recipes.find(items, heat, level)
	var base: float = 6.0 if id == "" else Data.RECIPES[id].brew
	result = FAIL if id == "" else id
	brew_time = base * (100 - Data.upgrade(upgrades, "fire", 0)) / 100.0
	time_left = brew_time
	state = BREWING
	return true


## Majukan waktu. Kembalikan "ready", "burned", atau "".
func tick(delta: float, level: int, upgrades: Dictionary = {}) -> String:
	if state == BREWING:
		time_left -= delta
		if time_left <= 0.0:
			state = READY
			time_left = Data.READY_WINDOW + Data.upgrade(upgrades, "pot_guard", 0)
			return "ready"
	elif state == READY and level >= 2:
		time_left -= delta
		if time_left <= 0.0:
			state = DIRTY
			items = []
			result = ""
			wipes = 0
			return "burned"
	return ""


## Ambil ramuan dari kuali matang.
func bottle() -> String:
	if state != READY:
		return ""
	var id := result
	_reset()
	return id


func wipe(needed: int) -> bool:
	if state != DIRTY:
		return false
	wipes += 1
	if wipes >= needed:
		_reset()
	return true


func _reset() -> void:
	state = EMPTY
	items = []
	result = ""
	heat = "low"
	time_left = 0.0
	wipes = 0
