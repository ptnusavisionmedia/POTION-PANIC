## Tutorial terpandu yang wajib diikuti: daftar tahap, dan ketukan apa yang berikutnya.
## Selama tutorial waktu dan kesabaran berhenti; hanya ketukan yang ditunjuk yang diterima.
extends RefCounted

const Data = preload("res://data/game_data.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")
const Level = preload("res://logic/level_model.gd")

## Pelanggan yang ulahnya dijelaskan saat pertama kali bertemu, dan tahap latihannya.
const MEET := {"witch": ["meet_witch", "cook", "done"], "dragon": ["meet_dragon", "fire", "done"], "ghost": ["meet_ghost", "peek"]}

var stages: Array = []  # "intro", "lesson", "wrong", "burn", "smoke", "meet_...", "fire", "peek", "cook", "done"
var who := ""  # pelanggan yang sedang diperkenalkan
var mid := false  # dimulai di tengah permainan, bukan di awal level
var slot := -1  # pelanggan yang dilayani tutorial; -1 = yang pertama menunggu
var pot := 0  # kuali yang dipakai tutorial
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


## Tutorial di tengah permainan untuk pelanggan yang baru pertama kali datang.
static func for_customer(type: String, at_slot: int, m):
	var g = load("res://logic/guide.gd").new()
	g.who = type
	g.mid = true
	g.slot = at_slot
	g.stages = MEET[type].duplicate()
	g.mark = m.score
	for want in [Cauldron.EMPTY, Cauldron.FILLED, Cauldron.READY, Cauldron.BREWING, Cauldron.DIRTY]:
		var fit := range(m.cauldrons.size()).filter(func(i): return m.cauldrons[i].state == want and m.cauldrons[i].on_fire <= 0.0)
		if not fit.is_empty():
			g.pot = fit[0]
			break
	g.keep(m)
	return g


## Pelanggan baru itu yang pertama dilayani di level ini: sisipkan perkenalannya sebelum memasak.
func introduce(type: String, at_slot: int) -> void:
	who = type
	slot = at_slot
	stages.insert(at + 1, "meet_" + type)
	if type == "dragon":
		stages.insert(at + 2, "fire")


func customer(m) -> int:
	var waiting: Array = m.waiting()
	if slot in waiting:
		return slot
	return -1 if waiting.is_empty() else waiting[0]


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
	m.hold = mid and not finished()
	m.can_burn = stage() == "burn"
	if stage() in ["meet_dragon", "fire"]:
		if stage() == "meet_dragon" and m.burning() < 0:
			m.sneeze()
		if m.burning() >= 0:
			pot = m.burning()
			m.cauldrons[pot].on_fire = Level.FIRE_TIME  # api tidak padam sendiri selama dipelajari
	elif who == "dragon" and not mid:
		pot = 0
	m.selected = pot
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
		m.hold = false


## Ketukan berikutnya: "customer", "cauldron", "stir", "empty", "bin", "heat", "board",
## "smoke", id bahan, "wait" (tunggu), atau "cards" (baca penjelasan dulu).
func target(m) -> String:
	var pan = m.cauldrons[pot]
	match stage():
		"intro", "lesson", "done", "meet_witch", "meet_dragon", "meet_ghost":
			return "cards"
		"fire":
			if m.burning() >= 0:
				return "cauldron"
		"peek":
			if customer(m) >= 0 and not m.slots[customer(m)].revealed:
				return "customer"
		"wrong":
			if step == 0:
				if not "mint" in pan.items:
					return "mint"
				step = 1
			if not pan.items.is_empty():
				return "empty"
		"burn":
			if step == 0:
				if pan.state != Cauldron.BREWING and pan.state != Cauldron.READY:
					return _cook(m)
				step = 1
			if step == 1:
				if pan.state != Cauldron.DIRTY:
					return "wait"
				step = 2
			if pan.state == Cauldron.DIRTY:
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
	if m.waiting().is_empty():
		return "wait"
	var guest: Dictionary = m.slots[customer(m)]
	if not guest.revealed:
		return "customer"
	var want: String = guest.recipe
	var pan = m.cauldrons[pot]
	if m.held != "":
		return "customer" if m.held == want else "bin"
	if pan.on_fire > 0.0 or pan.state == Cauldron.DIRTY:
		return "cauldron"
	if pan.state == Cauldron.BREWING:
		return "wait"
	if pan.state == Cauldron.READY:
		return "customer" if pan.result == want else "cauldron"
	if m.focus_slot < 0 and pan.items.is_empty() and m.board == "":
		return "customer"  # lihat dulu pesanannya
	var need: Array = Data.RECIPES[want].items.duplicate()
	for item in pan.items:
		if not item in need:
			return "empty"
		need.erase(item)
	if need.is_empty():
		return "heat" if m.number >= 4 and pan.heat != Data.RECIPES[want].heat else "stir"
	if need[0] == "bone_chopped":
		return "bone" if m.board == "" else "board"
	return need[0]
