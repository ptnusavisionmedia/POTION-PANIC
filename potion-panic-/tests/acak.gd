extends SceneTree
## Pemain ngawur: menekan tombol acak di semua level (tutorial, jeda, keluar, ulang, bengkel), lalu
## memastikan aturan tidak pernah rusak dan level selalu bisa diselesaikan.
## godot --headless --path . --fixed-fps 20 -s tests/acak.gd -- [benih] [ronde]
## Cari juga "SCRIPT ERROR" di keluarannya.
const Cauldron = preload("res://logic/cauldron_model.gd")
const Bot = preload("res://tests/bot.gd")

var main: Node
var failed := 0
var rng := RandomNumberGenerator.new()
var trail: Array = []  # ketukan terakhir, untuk melacak penyebab
var best := 0


func _init() -> void:
	run()


func check(cond: bool, what: String) -> void:
	if cond:
		return
	failed += 1
	if failed < 12:
		print("GAGAL %s | layar %s level %d | %s" % [what, main.ui.get("screen_name"), main.level_no, trail.slice(-8)])


func buttons(node: Node, out: Array) -> Array:
	if node is BaseButton and node.is_visible_in_tree() and not node.disabled:
		out.append(node)
	for child in node.get_children():
		if not child.is_queued_for_deletion():
			buttons(child, out)
	return out


func name_of(b: BaseButton) -> String:
	for key in main.ui:
		if is_instance_valid(main.ui[key]) and main.ui[key] is BaseButton and main.ui[key] == b:
			return key
	for key in main.ui.get("ingredients", {}):
		if main.ui.ingredients[key] == b:
			return key
	return b.text if b.text.strip_edges() != "" else str(b.get_meta("icon", "?"))


func rules() -> void:
	check(main.save.coins >= 0, "koin negatif")
	if main.model == null:
		return
	var m = main.model
	check(m.selected >= 0 and m.selected < m.cauldrons.size(), "kuali terpilih di luar jangkauan")
	for c in m.cauldrons:
		check(c.items.size() <= 3, "isi kuali lebih dari 3")
		check((c.state == Cauldron.FILLED) == (not c.items.is_empty() and c.state == Cauldron.FILLED), "kuali berisi tanpa bahan")
		check(c.state != Cauldron.EMPTY or c.items.is_empty(), "kuali kosong masih berisi")
		check(c.time_left >= 0.0 or c.state in [Cauldron.EMPTY, Cauldron.FILLED, Cauldron.DIRTY], "waktu rebus negatif")
	check(m.held == "" or m.held == Cauldron.FAIL or m.Data.RECIPES.has(m.held), "botol tidak dikenal")
	check(m.board in ["", "bone", "bone_chopped"], "isi talenan aneh")
	check(m.shelf.size() == m.home_shelf.size() and m.home_shelf.all(func(id): return id in m.shelf), "bahan hilang dari rak")
	check(m.score >= best, "skor turun")
	best = m.score
	if main.guide != null and main.overlay == null:
		check(m.tutorial, "waktu berjalan saat tutorial")
	if main.pin_slot >= 0 and main.overlay == null:
		check(main.ui.pin != null and main.ui.pin.visible, "kartu resep ditempel tetapi tidak tampak")


func frames(n: int) -> void:
	for i in n:
		await process_frame


## Tekan satu tombol acak seperti jari pemain; sesekali tombol kembali HP atau jeda otomatis.
func poke() -> void:
	var dice := rng.randf()
	if dice < 0.02:
		trail.append("KEMBALI")
		if main.ui.get("screen_name") != "title":
			main.go_back()
	elif dice < 0.03:
		trail.append("LAYAR MATI")
		main.pause()
	else:
		var from: Node = main.overlay if main.overlay != null else main.screen
		var list := buttons(from, [])
		check(not list.is_empty(), "tidak ada tombol yang bisa ditekan")
		if list.is_empty():
			return
		var b: BaseButton = list[rng.randi_range(0, list.size() - 1)]
		if b.pressed.get_connections().any(func(c): return c.callable.get_method() in ["_reset", "_confirm_reset"]):
			return
		trail.append(name_of(b))
		b.pressed.emit()


## Ikuti tutorial, lalu biarkan pemain otomatis menamatkan level.
func finish() -> void:
	var guard := 0
	while main.model != null and guard < 6000:
		guard += 1
		if main.overlay != null:
			if main.overlay.has_meta("coach"):
				main.ui.coach_next.pressed.emit()
			else:
				main.close_overlay()
		elif main.guide != null:
			var key: String = main._tutorial_target()
			if not key in ["", "wait", "cards"]:
				var node: Control = main.ui.customers[main._first_waiting()].button if key == "customer" \
					else main.ui.cauldrons[0].button if key == "cauldron" \
					else main.ui.ingredients[key] if main.ui.ingredients.has(key) else main.ui[key]
				check(node.is_visible_in_tree() and not node.disabled, "sasaran tutorial tidak bisa ditekan: " + key)
				node.pressed.emit()
		else:
			Bot._act(main.model)
		await frames(6)
		rules()
	check(main.model == null and main.ui.screen_name == "result", "level tidak bisa diselesaikan")


func run() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	var seed_no := int(args[0]) if args.size() > 0 else 1
	var rounds := int(args[1]) if args.size() > 1 else 15
	rng.seed = seed_no
	main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_acak%d.json" % seed_no
	DirAccess.remove_absolute(main.save_path)
	root.add_child(main)
	main.auto_pause = false
	for k in rounds:
		var n: int = (k + seed_no) % 15 + 1
		main.save.cleared = range(1, n)
		main.save.stars = {}
		main.save.replay = [n] if rng.randf() < 0.3 else []
		main.save.coins = rng.randi_range(0, 900)
		main.save.upgrades = {"cauldron": rng.randi_range(1 if n > 2 else 0, 2 if n > 2 else 0), "book": rng.randi_range(0, 1), "broom": rng.randi_range(0, 2)}
		main.lessons_on = rng.randf() < 0.7
		main.start_level(n)
		best = 0
		trail.clear()
		for i in 260:
			poke()
			if main.model == null or main.level_no != n:
				best = 0
			await frames(rng.randi_range(1, 8))
			if main.model != null and main.model.score < best and main.model.elapsed < 1.0:
				best = 0  # level diulang
			rules()
		best = 0
		main.start_level(n)
		await finish()
		print("ronde %d: level %d selesai, kegagalan sejauh ini %d" % [k + 1, n, failed])
	DirAccess.remove_absolute(main.save_path)
	main.queue_free()
	await process_frame
	print("GAGAL: %d" % failed)
	quit(1 if failed > 0 else 0)
