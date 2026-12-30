## Seluruh aturan satu level, tanpa node. Layar hanya menampilkan dan meneruskan ketukan.
const Data = preload("res://data/game_data.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")
const Economy = preload("res://logic/economy.gd")
const Schedule = preload("res://logic/level_schedule.gd")

const ARRIVE_TIME := 0.6
const RUSH := [1.0, 0.8, 0.72]  # jeda datang menurut jumlah kuali tambahan: lebih banyak kuali, lebih ramai
const SECOND_AFTER := 5.0  # dengan kuali tambahan, pelanggan kedua segera menyusul
const LEAVE_TIME := 0.8
const REFILL_TIME := 1.0
const SMOKE_TIME := 5.0
const FROG_TIME := 6.0
const FROG_DELAY := 0.4
const SHUFFLE_TIME := 8.0
const FIRE_TIME := 8.0
const SHELF_LOCK := 0.3
const PEEK_TIME := 5.0  # pesanan hantu hanya terlihat sebentar
const PEEK_COST := 3.0  # mengintip lagi mengurangi kesabarannya

var number := 1
var upgrades := {}
var cauldrons: Array = []
var selected := 0
var held := ""
var board := ""
var chops := 0
var queue: Array = []
var slots: Array = []
var cooldown: Array = []
var elapsed := 0.0
var time_left := 0.0
var next_spawn := 2.0
var score := 0
var base_total := 0
var angry := 0
var finished := false
var tutorial := false
var hold := false  # pelanggan baru ditahan selama penjelasan di tengah permainan
var can_burn := false  # tutorial gosong: kuali boleh hangus walau waktu berhenti
var base_patience := 0.0
var focus_slot := -1
var events: Array = []
# rak dan kekacauan
var interval := 0.0  # jeda antar pelanggan di level ini
var arrived := 0
var shelf: Array = []  # id bahan sesuai posisi tampil
var home_shelf: Array = []
var smoke := 0.0
var smoke_taps := 0
var frog := 0.0
var frog_wait := 0.0
var shuffle := 0.0
var shelf_lock := 0.0
var fail_count := 0
var rng := RandomNumberGenerator.new()


func setup(n: int, owned: Dictionary) -> void:
	number = n
	upgrades = owned
	rng.seed = n * 977
	var info := Data.level(n)
	time_left = info.duration
	base_patience = Data.BASE_PATIENCE[info.chapter]
	queue = Schedule.build(n)
	for o in queue:
		base_total += Data.RECIPES[o.recipe].price
	var extra: int = Data.upgrade(upgrades, "cauldron", 0)
	for i in extra + 1:
		cauldrons.append(Cauldron.new())
	interval = info.interval * RUSH[extra]
	slots.resize(maxi(info.slots, 3) if extra > 0 else info.slots)
	cooldown.resize(slots.size())
	cooldown.fill(0.0)
	home_shelf = Data.INGREDIENTS.keys()
	shelf = home_shelf.duplicate()
	tutorial = n == 1


func tick(delta: float) -> void:
	if finished:
		return
	delta = minf(delta, 0.1)
	_tick_cauldrons(delta)
	_tick_customers(delta)
	_tick_chaos(delta)
	elapsed += delta
	if hold:
		next_spawn += delta
	if not tutorial:
		time_left = maxf(0.0, time_left - delta)
	_spawn()
	_check_end()


func _tick_cauldrons(delta: float) -> void:
	for c in cauldrons:
		c.on_fire = maxf(0.0, c.on_fire - delta)
		if c.on_fire > 0.0:
			continue  # masakan berhenti selama kualinya terbakar
		var warned: bool = c.state == Cauldron.READY and c.time_left <= 3.0
		var level: int = 1 if tutorial and not can_burn else number  # level 1: kuali tidak gosong
		var event: String = c.tick(delta, level, upgrades)
		if event != "":
			events.append(event)
			if event == "ready" and c.result == Cauldron.FAIL:
				_backfire()
		elif not warned and level >= 2 and c.state == Cauldron.READY and c.time_left <= 3.0:
			events.append("warning")


func _tick_customers(delta: float) -> void:
	for i in slots.size():
		if slots[i] == null:
			cooldown[i] = maxf(0.0, cooldown[i] - delta)
			continue
		var c: Dictionary = slots[i]
		match c.state:
			"arriving":
				c.t -= delta
				if c.t <= 0.0:
					c.state = "waiting"
					if c.type == "witch":
						_scramble()  # Penyihir selalu mengacak rak saat datang
					elif c.type == "dragon":
						sneeze()
			"waiting":
				if tutorial:
					continue
				if c.type == "ghost" and c.revealed:
					c.peek -= delta
					if c.peek <= 0.0:
						c.revealed = false
						events.append("hide")
				if c.grace > 0.0:
					c.grace -= delta
					continue
				c.left -= delta
				if c.left <= 0.0:
					c.state = "angry"
					c.t = LEAVE_TIME
					angry += 1
					events.append("angry")
			_:
				c.t -= delta
				if c.t <= 0.0:
					slots[i] = null
					cooldown[i] = REFILL_TIME
					if focus_slot == i:
						focus_slot = -1


func _tick_chaos(delta: float) -> void:
	smoke = maxf(0.0, smoke - delta)
	frog = maxf(0.0, frog - delta)
	frog_wait = maxf(0.0, frog_wait - delta)
	shelf_lock = maxf(0.0, shelf_lock - delta)
	shuffle = maxf(0.0, shuffle - delta)
	if shuffle == 0.0 and shelf != home_shelf and not witch_here():
		shelf = home_shelf.duplicate()
		shelf_lock = SHELF_LOCK
		events.append("tidy")


## Ramuan gagal matang: A asap, B kodok, C rak teracak, bergiliran (mulai L6).
func _backfire() -> void:
	if number < 6:
		return
	match fail_count % 3:
		0:
			smoke = SMOKE_TIME
			smoke_taps = 0
			events.append("smoke")
		1:
			frog = FROG_TIME
			events.append("frog")
		2:
			_scramble()
			shuffle = SHUFFLE_TIME
	fail_count += 1


func _open_positions() -> Array:
	var out: Array = []
	for i in shelf.size():
		if ingredient_unlocked(shelf[i]):
			out.append(i)
	return out


## Acak semua bahan terbuka sampai tidak ada yang tetap di tempatnya atau kembali ke tempat asal.
func _scramble() -> void:
	var open := _open_positions()
	var before := shelf.duplicate()
	var mix: Array = open.map(func(at): return before[at])
	for attempt in 200:
		for i in range(mix.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var tmp = mix[i]
			mix[i] = mix[j]
			mix[j] = tmp
		if range(open.size()).all(func(i): return mix[i] != before[open[i]] and mix[i] != home_shelf[open[i]]):
			break
	for i in open.size():
		shelf[open[i]] = mix[i]
	shelf_lock = SHELF_LOCK
	events.append("swap")


## Rak yang diacak Penyihir baru pulih setelah dia dilayani atau pergi.
func witch_here() -> bool:
	return slots.any(func(s): return s != null and s.type == "witch" and s.state == "waiting")


## Naga selalu membakar satu kuali saat datang: yang menganggur dulu, baru yang sedang memasak.
func sneeze() -> void:
	for want in [Cauldron.EMPTY, Cauldron.FILLED, Cauldron.BREWING, Cauldron.READY, Cauldron.DIRTY]:
		for c in cauldrons:
			if c.state == want and c.on_fire <= 0.0:
				_ignite(c)
				return
	_ignite(cauldrons[0])


func _ignite(c) -> void:
	c.on_fire = FIRE_TIME
	c.fire_taps = 0
	events.append("sneeze")


func burning() -> int:
	for i in cauldrons.size():
		if cauldrons[i].on_fire > 0.0:
			return i
	return -1


func _spawn() -> void:
	if queue.is_empty():
		return
	if slots.all(func(s): return s == null) and next_spawn - elapsed > 3.0:
		next_spawn = elapsed + 3.0
	if elapsed < next_spawn:
		return
	for i in slots.size():
		if slots[i] == null and cooldown[i] <= 0.0:
			var order: Dictionary = queue.pop_front()
			var patience := patience_for(order.customer)
			slots[i] = {
				"type": order.customer, "recipe": order.recipe, "state": "arriving", "t": ARRIVE_TIME,
				"left": patience, "max": patience, "grace": Data.CUSTOMERS[order.customer].get("grace", 0.0),
				"revealed": order.customer != "ghost", "seen": order.customer != "ghost", "peek": 0.0,
			}
			arrived += 1
			next_spawn = elapsed + (SECOND_AFTER if arrived == 1 and cauldrons.size() > 1 else interval)
			events.append("arrive")
			return


func _check_end() -> void:
	var cleared := queue.is_empty() and slots.all(func(s): return s == null)
	if angry >= Data.MAX_ANGRY or cleared or time_left <= 0.0:
		finished = true
		events.append("finished")


func patience_for(who: String) -> float:
	return base_patience * Data.CUSTOMERS[who].patience \
		* (100 + Data.upgrade(upgrades, "chair", 0)) / 100.0


func waiting() -> Array:
	var out: Array = []
	for i in slots.size():
		if slots[i] != null and slots[i].state == "waiting":
			out.append(i)
	return out


# ---------------------------------------------------------------- ketukan

func _deny() -> bool:
	events.append("deny")
	return false


func ingredient_unlocked(id: String) -> bool:
	return Data.INGREDIENTS.has(id) and Data.INGREDIENTS[id].unlock <= number


func add_ingredient(id: String) -> bool:
	if finished or not ingredient_unlocked(id) or shelf_lock > 0.0:
		return _deny()
	if frog > 0.0:
		if frog_wait > 0.0:
			return _deny()
		frog_wait = FROG_DELAY
	if Data.INGREDIENTS[id].get("chop", false):
		if board != "":
			return _deny()
		board = id
		chops = 0
		events.append("place")
		return true
	_pick_free()
	if not cauldrons[selected].add(id):
		return _deny()
	events.append("add")
	return true


func board_has_bone() -> bool:
	return board != ""


func chops_needed() -> int:
	return Data.upgrade(upgrades, "knife", Data.CHOP_TAPS)


func wipes_needed() -> int:
	return Data.upgrade(upgrades, "broom", Data.WIPE_TAPS)


func tap_board() -> bool:
	if finished or board == "":
		return _deny()
	var fresh := board == "bone"
	if fresh:
		chops += 1
		events.append("chop")
		if chops < chops_needed():
			return true
		board = "bone_chopped"
	_pick_free()
	if cauldrons[selected].add(board):
		board = ""
		events.append("add")
		return true
	return fresh or _deny()  # kuali penuh atau sibuk: potongan menunggu di talenan


## Tong: buang botol; kalau tangan kosong, buang isi talenan.
func discard() -> bool:
	if held != "":
		held = ""
	elif board != "":
		board = ""
	else:
		return _deny()
	events.append("bin")
	return true


func tap_smoke() -> void:
	if smoke <= 0.0:
		return
	smoke_taps += 1
	events.append("fan")
	if smoke_taps >= wipes_needed():
		smoke = 0.0


func tap_cauldron(i: int) -> bool:
	if finished or i < 0 or i >= cauldrons.size():
		return false
	var c = cauldrons[i]
	if c.on_fire > 0.0:
		c.fire_taps += 1
		if c.fire_taps >= wipes_needed():
			c.on_fire = 0.0
		events.append("wipe")
		return true
	match c.state:
		Cauldron.DIRTY:
			events.append("wipe")
			return c.wipe(wipes_needed())
		Cauldron.READY:
			if held != "":
				return _deny()
			held = c.bottle()
			events.append("bottle")
			return true
		Cauldron.BREWING:
			selected = i  # supaya Kosongkan mengenai kuali ini
			return true
	selected = i
	return true


## Kuali tambahan: kalau kuali terpilih sedang sibuk (merebus, matang, gosong, terbakar),
## pindah sendiri ke kuali yang bisa diisi, supaya bahan tidak ditolak.
func _pick_free() -> void:
	var now = cauldrons[selected]
	if now.on_fire <= 0.0 and (now.state == Cauldron.EMPTY or now.state == Cauldron.FILLED):
		return
	for want in [Cauldron.FILLED, Cauldron.EMPTY]:
		for i in cauldrons.size():
			if cauldrons[i].state == want and cauldrons[i].accepts_items():
				selected = i
				return


func stir() -> bool:
	if finished:
		return _deny()
	if cauldrons[selected].state != Cauldron.FILLED or cauldrons[selected].on_fire > 0.0:
		for i in cauldrons.size():  # aduk kuali lain yang sudah berisi
			if cauldrons[i].state == Cauldron.FILLED and cauldrons[i].on_fire <= 0.0:
				selected = i
				break
	if not cauldrons[selected].stir(number, upgrades):
		return _deny()
	events.append("stir")
	return true


func toggle_heat() -> bool:
	if finished or number < 4:
		return _deny()
	_pick_free()
	if not cauldrons[selected].toggle_heat():
		return _deny()
	events.append("heat")
	return true


func empty_cauldron() -> bool:
	if finished:
		return _deny()
	if not cauldrons[selected].empty():
		# kuali terpilih tidak berisi apa-apa: buang racikan salah di kuali lain
		var wrong := cauldrons.filter(func(pot): return pot.result == Cauldron.FAIL and pot.on_fire <= 0.0)
		if wrong.is_empty() or not wrong[0].empty():
			return _deny()
	events.append("pour")
	return true


## Tangan kosong: ambil sendiri ramuan matang yang cocok, jadi cukup ketuk pelanggannya.
func _take_ready(recipe: String) -> bool:
	for pot in cauldrons:
		if pot.state == Cauldron.READY and pot.result == recipe and pot.on_fire <= 0.0:
			held = pot.bottle()
			events.append("bottle")
			return true
	return false


## Hasil: "served", "wrong", "rejected", "selected", "revealed", atau "none".
func tap_customer(slot: int) -> String:
	if finished or slot < 0 or slot >= slots.size() or slots[slot] == null or slots[slot].state != "waiting":
		return "none"
	var c: Dictionary = slots[slot]
	# hantu: setelah diintip sekali, ramuan yang sudah siap bisa diserahkan tanpa mengintip lagi
	if not c.revealed and (not c.seen or (held == "" and not _take_ready(c.recipe))):
		if c.seen:
			c.left = maxf(0.05, c.left - PEEK_COST)
		c.revealed = true
		c.seen = true
		c.peek = PEEK_TIME
		focus_slot = slot
		return "revealed"
	if held == "" and not _take_ready(c.recipe):
		focus_slot = slot
		return "selected"
	if held == Cauldron.FAIL:
		events.append("deny")
		return "rejected"
	if held != c.recipe:
		c.left = maxf(0.05, c.left - 5.0)
		events.append("wrong")
		return "wrong"
	var info: Dictionary = Data.CUSTOMERS[c.type]
	var ratio: float = c.left / c.max
	var bonus: int = info.bonus if info.has("bonus") and (info.bonus_min == 0.0 or ratio > info.bonus_min) else 0
	score += Economy.sale(Data.RECIPES[held].price, ratio, Data.upgrade(upgrades, "register", 0), bonus)
	held = ""
	c.state = "happy"
	c.t = LEAVE_TIME
	tutorial = false
	events.append("served")
	return "served"


func target(star: int) -> int:
	return Economy.target(base_total, star, Data.level(number).chapter)


func star_count() -> int:
	return Economy.stars(score, base_total, Data.level(number).chapter) if won() else 0


func won() -> bool:
	return angry < Data.MAX_ANGRY and score >= target(1)
