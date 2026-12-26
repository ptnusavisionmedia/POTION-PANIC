## Pemain otomatis sederhana: satu kuali, jeda antar ketukan seperti manusia.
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
	var c = m.cauldrons[0]
	if m.held != "":
		for slot in m.waiting():
			if m.slots[slot].recipe == m.held:
				return m.tap_customer(slot) in ["served", "revealed"]
		m.discard()
		return true
	if c.on_fire > 0.0 or c.state == Cauldron.DIRTY or c.state == Cauldron.READY:
		m.tap_cauldron(0)
		return true
	if c.state == Cauldron.BREWING:
		return false
	var waiting: Array = m.waiting()
	if waiting.is_empty():
		return false
	waiting.sort_custom(func(a, b): return m.slots[a].left < m.slots[b].left)
	var r: Dictionary = Data.RECIPES[m.slots[waiting[0]].recipe]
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
