## Tutorial terpandu yang wajib diikuti: daftar tahap, dan ketukan apa yang berikutnya.
## Selama tutorial waktu dan kesabaran berhenti; hanya ketukan yang ditunjuk yang diterima.
extends RefCounted

const Data = preload("res://data/game_data.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")
const Level = preload("res://logic/level_model.gd")

var stages: Array = []  # "intro", "lesson", "wrong", "burn", "smoke", "cook", "done"
var at := 0
var step := 0  # kemajuan di dalam tahap
var recipe := ""  # ramuan baru di level ini
var mark := 0  # skor saat tahap memasak dimulai


## Daftar tahap untuk level n; null kalau level itu tidak membawa hal baru.
static func for_level(n: int):
	var new_recipe := ""
	for id in Data.RECIPES:
		if Data.RECIPES[id].unlock == n:
			new_recipe = id
	if new_recipe == "":
		return null
	var g = load("res://logic/guide.gd").new()
	g.recipe = new_recipe
	match n:
		1: g.stages = ["intro", "wrong", "cook", "done"]
		2: g.stages = ["lesson", "burn", "cook", "done"]
		6: g.stages = ["lesson", "smoke", "cook", "done"]
		_: g.stages = ["lesson", "cook", "done"]
	return g


## Pelanggan pertama memesan ramuan baru, supaya itu yang dipraktikkan.
func prepare(m) -> void:
	m.tutorial = true
	for i in m.queue.size():
		if m.queue[i].recipe == recipe:
			var order: Dictionary = m.queue[i]
			m.queue.remove_at(i)
			m.queue.push_front(order)
			return


func stage() -> String:
	return "" if at >= stages.size() else stages[at]


func finished() -> bool:
	return at >= stages.size()


## Dipanggil tiap bingkai, sebelum waktu permainan maju.
func keep(m) -> void:
	m.tutorial = not finished()
	m.can_burn = stage() == "burn"
	m.selected = 0
	if stage() == "smoke" and m.smoke > 0.0:
		m.smoke = Level.SMOKE_TIME  # asap tidak hilang sendiri selama dipelajari


## Kartu penjelasan tahap ini sudah dibaca.
func cards_done(m) -> void:
	_advance(m)


func _advance(m) -> void:
	at += 1
	step = 0
	mark = m.score
	m.can_burn = stage() == "burn"
	if finished():
		m.tutorial = false


## Ketukan berikutnya: "customer", "cauldron", "stir", "empty", "bin", "heat", "board",
## "smoke", id bahan, "wait" (tunggu), atau "cards" (baca penjelasan dulu).
func target(m) -> String:
	var pot = m.cauldrons[0]
	match stage():
		"intro", "lesson", "done":
			return "cards"
		"wrong":
			if step == 0:
				if not "mint" in pot.items:
					return "mint"
				step = 1
			if not pot.items.is_empty():
				return "empty"
		"burn":
			if step == 0:
				if pot.state != Cauldron.BREWING and pot.state != Cauldron.READY:
					return _cook(m)
				step = 1
			if step == 1:
				if pot.state != Cauldron.DIRTY:
					return "wait"
				step = 2
			if pot.state == Cauldron.DIRTY:
				return "cauldron"
		"smoke":
			if step == 0:
				step = 1
				m.smoke = Level.SMOKE_TIME
				m.smoke_taps = 0
			if m.smoke > 0.0:
				return "smoke"
		"cook":
			if m.score <= mark:
				return _cook(m)
		_:
			return ""
	_advance(m)
	return target(m)


func _cook(m) -> String:
	var waiting: Array = m.waiting()
	if waiting.is_empty():
		return "wait"
	var customer: Dictionary = m.slots[waiting[0]]
	if not customer.revealed:
		return "customer"
	var want: String = customer.recipe
	var pot = m.cauldrons[0]
	if m.held != "":
		return "customer" if m.held == want else "bin"
	if pot.on_fire > 0.0 or pot.state == Cauldron.DIRTY:
		return "cauldron"
	if pot.state == Cauldron.BREWING:
		return "wait"
	if pot.state == Cauldron.READY:
		return "customer" if pot.result == want else "cauldron"
	if m.focus_slot < 0 and pot.items.is_empty() and m.board == "":
		return "customer"  # lihat dulu pesanannya
	var need: Array = Data.RECIPES[want].items.duplicate()
	for item in pot.items:
		if not item in need:
			return "empty"
		need.erase(item)
	if need.is_empty():
		return "heat" if m.number >= 4 and pot.heat != Data.RECIPES[want].heat else "stir"
	if need[0] == "bone_chopped":
		return "bone" if m.board == "" else "board"
	return "board" if m.board != "" else need[0]
