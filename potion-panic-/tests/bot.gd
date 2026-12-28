## Pemain otomatis sederhana: memakai semua kuali, jeda antar ketukan seperti manusia.
const Data = preload("res://data/game_data.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")

const STEP := 0.1
const TAP_GAP := 0.7  # detik antar ketukan


static func play(m, gap: float = TAP_GAP) -> void:
	var wait := 0.0
	var guard := 0
	while not m.finished and guard < 20000:
		guard += 1
		m.tick(STEP)
		wait -= STEP
		if wait <= 0.0 and _act(m):
			wait = gap


static func _act(m) -> bool:
	if m.held != "":
		for slot in m.waiting():
			if m.slots[slot].recipe == m.held:
				return m.tap_customer(slot) in ["served", "revealed"]
		m.discard()
		return true
	for i in m.cauldrons.size():
		var c = m.cauldrons[i]
		if c.on_fire > 0.0 or c.state == Cauldron.DIRTY:
			m.tap_cauldron(i)
			return true
		if c.state == Cauldron.READY:
			for slot in m.waiting():
				if m.slots[slot].recipe == c.result:
					return m.tap_customer(slot) in ["served", "revealed"]
			m.tap_cauldron(i)  # tidak ada yang memesan: bebaskan kualinya
			return true
	var waiting: Array = m.waiting()
	if waiting.is_empty():
		return false
	waiting.sort_custom(func(a, b): return m.slots[a].left < m.slots[b].left)
	# pesanan yang belum dikerjakan kuali lain
	var cooking: Array = m.cauldrons.filter(func(p): return p.state == Cauldron.BREWING).map(func(p): return p.result)
	var wanted := ""
	for slot in waiting:
		var id: String = m.slots[slot].recipe
		if id in cooking:
			cooking.erase(id)
		else:
			wanted = id
			break
	if wanted == "":
		return false
	var pot := -1
	for state in [Cauldron.FILLED, Cauldron.EMPTY]:
		for i in m.cauldrons.size():
			if pot < 0 and m.cauldrons[i].state == state:
				pot = i
	if pot < 0:
		return false
	m.selected = pot
	var c = m.cauldrons[pot]
	var r: Dictionary = Data.RECIPES[wanted]
	if m.board != "":
		m.tap_board()
		return true
	var need: Array = r.items.duplicate()
	for item in c.items:
		if not item in need:  # sisa pesanan yang sudah pergi
			m.empty_cauldron()
			return true
		need.erase(item)
	if need.is_empty():
		if c.heat != r.heat and m.number >= 4:
			m.toggle_heat()
		else:
			m.stir()
		return true
	var next: String = need[0]
	m.add_ingredient("bone" if next == "bone_chopped" else next)
	return true
