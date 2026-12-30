extends SceneTree
## Uji logika. Jalankan:
## godot --headless --path . -s tests/run_tests.gd

const Data = preload("res://data/game_data.gd")
const Guide = preload("res://logic/guide.gd")
const Level = preload("res://logic/level_model.gd")
const Cauldron = preload("res://logic/cauldron_model.gd")
const Economy = preload("res://logic/economy.gd")
const Recipes = preload("res://logic/recipe_matcher.gd")
const Schedule = preload("res://logic/level_schedule.gd")
const Bot = preload("res://tests/bot.gd")
const Save = preload("res://logic/save_data.gd")

var failed := 0
var passed := 0


func check(cond: bool, what: String) -> void:
	if cond:
		passed += 1
	else:
		failed += 1
		printerr("GAGAL: " + what)


func _init() -> void:
	test_recipes()
	test_cauldron()
	test_money()
	test_schedule()
	test_level_rules()
	test_save()
	test_all_levels_winnable()
	test_balance()
	test_rush()
	test_pots()
	test_guides()
	test_meet()
	test_replay_saved()
	test_chaos()
	test_quirks()
	test_shop()
	print("lulus %d, gagal %d" % [passed, failed])
	quit(1 if failed > 0 else 0)


func test_recipes() -> void:
	for id in Data.RECIPES:
		var r: Dictionary = Data.RECIPES[id]
		var items: Array = r.items.duplicate()
		items.reverse()
		check(Recipes.find(items, r.heat, 15) == id, "resep %s cocok walau urutan dibalik" % id)
	check(Recipes.find(["mushroom"], "low", 15) == "", "kombinasi asing gagal")
	check(Recipes.find(["mushroom", "mint"], "high", 4) == "", "api salah gagal mulai L4")
	check(Recipes.find(["mushroom", "mint"], "high", 3) == "r01", "api diabaikan di L1-3")
	check(Recipes.find(["mushroom", "phoenix"], "high", 1) == "", "resep terkunci tidak cocok")


func test_cauldron() -> void:
	var c := Cauldron.new()
	check(not c.stir(1, {}), "aduk kuali kosong ditolak")
	for i in 3:
		check(c.add("mint"), "bahan %d masuk" % (i + 1))
	check(not c.add("mint"), "bahan ke-4 ditolak")
	c.empty()
	c.add("mushroom")
	c.add("mint")
	check(c.stir(2, {}), "aduk berhasil")
	check(not c.add("mint"), "tidak bisa menambah saat merebus")
	c.tick(5.9, 2)
	check(c.state == Cauldron.BREWING, "belum matang di 5,9 dtk")
	c.tick(0.2, 2)
	check(c.state == Cauldron.READY and c.result == "r01", "matang jadi R01")
	check(c.tick(Data.READY_WINDOW + 0.1, 2) == "burned" and c.state == Cauldron.DIRTY, "gosong setelah jendela matang habis")
	check(not c.add("mint"), "kuali kotor menolak bahan")
	c.wipe(3)
	c.wipe(3)
	check(c.state == Cauldron.DIRTY, "dua lap belum cukup")
	c.wipe(3)
	check(c.state == Cauldron.EMPTY, "tiga lap bersih")
	var first := Cauldron.new()
	first.add("mushroom")
	first.add("mint")
	first.stir(1, {})
	first.tick(6.1, 1)
	first.tick(60.0, 1)
	check(first.state == Cauldron.READY, "L1 tidak pernah gosong")


func test_money() -> void:
	check(Economy.sale(10, 0.61, 0, 0) == 15, "tip 150% di atas 60%")
	check(Economy.sale(10, 0.60, 0, 0) == 12, "tepat 60% memberi 120%")
	check(Economy.sale(10, 0.30, 0, 0) == 12, "tepat 30% memberi 120%")
	check(Economy.sale(10, 0.29, 0, 0) == 10, "di bawah 30% tanpa tip")
	check(Economy.sale(10, 0.5, 20, 5) == 19, "bonus kasir dan pelanggan")
	for chapter in 3:
		for star in [1, 2, 3]:
			var need: int = Economy.target(200, star, chapter)
			check(need == 200 * Data.TARGET_PCT[chapter][star - 1] / 100 and Economy.stars(need, 200, chapter) == star
				and Economy.stars(need - 1, 200, chapter) == star - 1, "Bab %d bintang %d pada %d" % [chapter + 1, star, need])


func test_schedule() -> void:
	for n in range(1, 16):
		var orders: Array = Schedule.build(n)
		var want := 0
		for id in Data.level(n).orders:
			want += Data.level(n).orders[id]
		check(orders.size() == want, "L%d jumlah pesanan" % n)
		check(str(orders) == str(Schedule.build(n)), "L%d jadwal tetap" % n)
		for o in orders:
			check(Data.RECIPES[o.recipe].unlock <= n, "L%d resep sudah terbuka" % n)
		var newest := ""
		for o in orders:
			if Data.RECIPES[o.recipe].unlock == n:
				newest = o.recipe
		if newest != "" and n > 1:
			check(orders[0].recipe != newest, "L%d resep baru tidak di urutan pertama" % n)
		for must in Data.level(n).must:
			check(orders.any(func(o): return o.customer == must), "L%d %s wajib muncul" % [n, must])


func serve_first(m) -> void:
	m.add_ingredient("mushroom")
	m.add_ingredient("mint")
	m.stir()
	for i in 70:
		m.tick(0.1)
	m.tap_cauldron(0)


func test_level_rules() -> void:
	var m := Level.new()
	m.setup(1, {})
	for i in 30:
		m.tick(0.1)
	check(m.waiting().size() == 1, "pelanggan pertama datang")
	serve_first(m)
	check(m.held == "r01", "botol di tangan")
	var slot: int = m.waiting()[0]
	check(m.tap_customer(slot) == "served", "pelanggan dilayani")
	check(m.score == 15 and m.held == "", "dibayar dan tangan kosong")
	check(m.tap_customer(slot) == "none", "ketuk ulang tidak dibayar dua kali")

	var quick := Level.new()
	quick.setup(1, {})
	for i in 40:
		quick.tick(0.1)
	var who: int = quick.waiting()[0]
	quick.add_ingredient("mushroom")
	quick.add_ingredient("mint")
	quick.stir()
	check(quick.tap_customer(who) == "selected", "belum matang: pelanggan hanya dipilih")
	for i in 80:
		quick.tick(0.1)
	check(quick.tap_customer(who) == "served" and quick.held == "" and quick.cauldrons[0].items.is_empty(), "ramuan matang diserahkan langsung dari kuali")

	var oops := Level.new()
	oops.setup(5, {})
	oops.add_ingredient("mushroom")
	oops.add_ingredient("mushroom")
	oops.stir()
	check(oops.empty_cauldron() and oops.cauldrons[0].items.is_empty() and oops.cauldrons[0].result == "", "salah bahan sesudah diaduk bisa dibuang")
	oops.add_ingredient("mushroom")
	oops.stir()
	for i in 100:
		oops.tick(0.1)
	check(oops.empty_cauldron() and oops.cauldrons[0].accepts_items(), "ramuan salah yang sudah matang bisa dibuang")
	check(not oops.empty_cauldron(), "kuali kosong: tidak ada yang dibuang")

	var two := Level.new()
	two.setup(5, {"cauldron": 2})
	check(two.cauldrons.size() == 3, "upgrade: tiga kuali")
	for pot in 3:
		two.add_ingredient("mushroom")
		two.add_ingredient("mint")
		check(two.stir() and two.selected == pot, "kuali %d terisi dan diaduk tanpa memilih manual" % pot)
	check(not two.add_ingredient("mint"), "semua kuali sibuk: bahan ditolak")
	for i in 70:
		two.tick(0.1)
	two.tap_cauldron(1)
	check(two.held == "r01" and two.add_ingredient("mint") and two.selected == 1, "kuali yang kosong lagi dipakai sendiri")
	two.tap_cauldron(1)
	two.selected = 0
	check(two.stir() and two.selected == 1, "aduk mengenai kuali yang berisi")

	var angry := Level.new()
	angry.setup(5, {})
	for i in 3000:
		angry.tick(0.1)
	check(angry.finished and angry.angry == 3 and not angry.won(), "3 pelanggan marah = gagal")

	var bone := Level.new()
	bone.setup(4, {})
	check(bone.add_ingredient("bone") and bone.board == "bone", "tulang ke talenan")
	for i in 3:
		bone.tap_board()
	check(bone.board == "" and bone.cauldrons[0].items == ["bone_chopped"], "potongan masuk kuali")
	check(not Level.new().board_has_bone(), "talenan baru kosong")

	var early := Level.new()
	early.setup(2, {})
	check(not early.add_ingredient("bone"), "bahan terkunci ditolak")

	var up := Level.new()
	up.setup(3, {"cauldron": 2, "chair": 1, "fire": 1})
	check(up.cauldrons.size() == 3, "upgrade kuali")
	check(is_equal_approx(up.patience_for("farmer"), Data.BASE_PATIENCE[0] * 1.2 * 1.1), "upgrade kursi")


func test_save() -> void:
	var s := Save.new()
	var r: Dictionary = s.apply_result(1, true, 40, 2)
	check(r.coins == 40 + 30 + 40 and s.stars[1] == 2, "koin lulus pertama")
	r = s.apply_result(1, true, 40, 2)
	check(r.coins == 20, "ulang level lulus = 50%")
	r = s.apply_result(2, false, 41, 0)
	check(r.coins == 10 and s.unlocked(2) and not s.unlocked(3), "gagal = 25%, level 3 terkunci")
	var again = Save.from_text(s.to_text())
	check(again.to_text() == s.to_text(), "simpan lalu muat sama")
	check(Save.from_text("rusak{{") == null, "file rusak terdeteksi")
	check(Save.from_text('{"version":1,"coins":-5}').coins == 0, "koin negatif dijepit")


func test_all_levels_winnable() -> void:
	for n in range(1, 16):
		var m := Level.new()
		m.setup(n, {})
		Bot.play(m)
		check(m.finished and m.won(), "L%d bisa bintang 1 tanpa upgrade (skor %d/%d, marah %d)" % [n, m.score, m.target(1), m.angry])
		print("  L%-2d skor %d  target %d/%d/%d  bintang %d  marah %d" % [n, m.score, m.target(1), m.target(2), m.target(3), m.star_count(), m.angry])


## Janji keseimbangan tanpa upgrade: pemain biasa (1,8 dtk per ketuk) minimal bintang 2,
## pemula (2,6 dtk) tetap bisa lulus, dan antrean tidak lebih cepat dari satu kuali.
func test_balance() -> void:
	for n in range(1, 16):
		var normal := Level.new()
		var owned: Dictionary = {"cauldron": 1} if n >= 3 else {}  # wajib dibeli sebelum Level 3
		normal.setup(n, owned)
		normal.tutorial = false
		Bot.play(normal, 1.8)
		check(normal.won() and normal.star_count() >= 2, "L%d pemain biasa minimal bintang 2 (%d, marah %d)" % [n, normal.star_count(), normal.angry])
		var new_player := Level.new()
		new_player.setup(n, owned)
		new_player.tutorial = false
		Bot.play(new_player, 2.6)
		check(new_player.won(), "L%d pemula bisa lulus (marah %d)" % [n, new_player.angry])
		var cook := 0.0
		var orders: Dictionary = Data.level(n).orders
		var count := 0
		for id in orders:
			cook += orders[id] * (Data.RECIPES[id].brew + (Data.RECIPES[id].items.size() + 2) * 1.5)
			count += orders[id]
		check(Data.level(n).interval >= cook / count, "L%d jeda datang %d dtk cukup untuk meracik %.1f dtk" % [n, Data.level(n).interval, cook / count])
	var slow := Level.new()
	slow.setup(5, {"cauldron": 1})
	Bot.play(slow, 2.6)
	check(slow.star_count() < 3, "L5 bintang 3 tetap perlu gesit")


func put(m, who: String, recipe: String) -> int:
	m.queue = [{"customer": who, "recipe": recipe}, {"customer": "farmer", "recipe": "r01"}]
	m.next_spawn = 0.0
	for i in 8:
		m.tick(0.1)
	return m.waiting()[0]


## Dengan beberapa kuali, tombol harus memilih kuali yang masuk akal dan tidak pernah diam saja.
func test_pots() -> void:
	var m := Level.new()
	m.setup(6, {"cauldron": 1})
	m.add_ingredient("mushroom")
	m.cauldrons[1].add("mint")
	m.cauldrons[0].on_fire = 5.0
	check(m.stir() and m.cauldrons[1].state == Cauldron.BREWING, "ADUK memilih kuali lain saat kuali terpilih terbakar")
	check(m.cauldrons[0].state == Cauldron.FILLED, "kuali terbakar tidak ikut teraduk")

	var b := Level.new()
	b.setup(4, {})
	b.add_ingredient("bone")
	for i in 3:
		b.add_ingredient("mint")
	for i in 3:
		b.tap_board()
	check(b.board == "bone_chopped", "kuali penuh: potongan menunggu di talenan")
	b.events.clear()
	check(not b.tap_board() and "deny" in b.events, "kuali penuh: ketukan talenan memberi tanda ditolak")
	b.empty_cauldron()
	check(b.tap_board() and b.board == "" and b.cauldrons[0].items == ["bone_chopped"], "potongan masuk setelah kuali dikosongkan")


func test_rush() -> void:
	var one := Level.new()
	one.setup(3, {})
	var two := Level.new()
	two.setup(3, {"cauldron": 1})
	check(two.interval < one.interval and two.slots.size() == 3 and one.slots.size() == 2, "kuali tambahan: pelanggan lebih ramai")
	for i in 90:
		one.tick(0.1)
		two.tick(0.1)
	check(one.waiting().size() == 1 and two.waiting().size() == 2, "dua pelanggan sudah antre dalam 9 detik")


## Tiap tutorial bisa diikuti sampai tamat hanya dengan ketukan yang ditunjuk.
func test_guides() -> void:
	for n in range(1, 16):
		var g = Guide.for_level(n)
		var fresh := n in [1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14]
		check((g != null) == fresh, "L%d punya tutorial kalau ada hal baru" % n)
		if g == null:
			continue
		var m := Level.new()
		m.setup(n, {})
		g.prepare(m)
		var time: float = m.time_left
		var wait := 0.0
		var guard := 0
		while not g.finished() and guard < 4000:
			guard += 1
			g.keep(m)
			m.tick(0.1)
			wait -= 0.1
			if wait > 0.0:
				continue
			var key: String = g.target(m)
			wait = 0.7
			match key:
				"cards": g.cards_done(m)
				"wait": wait = 0.0
				"customer": m.tap_customer(m.waiting()[0])
				"cauldron": m.tap_cauldron(0)
				"stir": m.stir()
				"empty": m.empty_cauldron()
				"bin": m.discard()
				"heat": m.toggle_heat()
				"board": m.tap_board()
				"smoke": m.tap_smoke()
				"": pass
				_: check(m.add_ingredient(key), "L%d bahan %s diterima" % [n, key])
		check(g.finished() and m.score > 0 and m.angry == 0, "L%d tutorial tamat (tahap %s)" % [n, g.stage()])
		check(m.time_left == time, "L%d waktu berhenti selama tutorial" % n)


## Tutorial pertemuan pertama, juga saat kuali dan talenan sedang dipakai.
func test_meet() -> void:
	for who in Guide.MEET:
		for busy in 4:
			var m := Level.new()
			m.setup(11, {"cauldron": 1})
			if busy > 0:
				m.add_ingredient("mushroom")
				m.add_ingredient("bone")
			if busy > 1:
				m.stir()
				m.add_ingredient("mint")
			if busy > 2:
				m.selected = 1
				m.stir()
			var slot := put(m, who, {"witch": "r03", "dragon": "r01", "ghost": "r09"}[who])
			var g = Guide.for_customer(who, slot, m)
			var time: float = m.time_left
			var guard := 0
			while not g.finished() and guard < 3000:
				guard += 1
				g.keep(m)
				m.tick(0.1)
				if guard % 7 == 0:
					follow(g, m, who)
			check(g.finished() and not m.tutorial and not m.hold, "tutorial %s tamat (kuali sibuk %d, tahap %s)" % [who, busy, g.stage()])
			check(m.time_left == time and m.angry == 0, "tutorial %s: waktu berhenti" % who)
			check(m.burning() < 0, "tutorial %s: tidak ada api tersisa" % who)
			if who == "witch":
				m.tick(0.1)
				check(m.shelf == m.home_shelf, "tutorial penyihir: rak pulih")
	var a = Save.new()
	a.met = ["witch"]
	check(Save.from_text(a.to_text()).met == ["witch"], "pertemuan tersimpan")


func follow(g, m, what: String) -> void:
	var key: String = g.target(m)
	match key:
		"cards": g.cards_done(m)
		"customer": m.tap_customer(g.customer(m))
		"cauldron": m.tap_cauldron(g.pot)
		"stir": m.stir()
		"empty": m.empty_cauldron()
		"bin": m.discard()
		"heat": m.toggle_heat()
		"board": m.tap_board()
		"smoke": m.tap_smoke()
		"", "wait": pass
		_: check(m.add_ingredient(key), "%s: bahan %s diterima" % [what, key])


func test_replay_saved() -> void:
	var a = Save.new()
	a.replay = [1, 2]
	var b = Save.from_text(a.to_text())
	check(b.replay == [1, 2], "permintaan ulang tutorial ikut tersimpan")
	b.reset()
	check(b.replay.is_empty(), "hapus progres juga membuang permintaan ulang")


func brew_fail(m) -> void:
	m.cauldrons[0].add("mint")
	m.stir()
	for i in 62:
		m.tick(0.1)


func test_chaos() -> void:
	var m := Level.new()
	m.setup(6, {})
	for o in m.queue:
		o.customer = "farmer"  # tanpa bersin Naga
	brew_fail(m)
	check(m.smoke > 0.0, "gagal pertama: asap")
	for i in 3:
		m.tap_smoke()
	check(m.smoke == 0.0, "asap hilang setelah 3 ketukan")
	m.tap_cauldron(0)
	m.discard()
	brew_fail(m)
	check(m.frog > 0.0, "gagal kedua: jadi kodok")
	m.tap_cauldron(0)
	m.discard()
	check(m.add_ingredient("mint") and not m.add_ingredient("mint"), "kodok: ketukan bahan berjeda")
	m.cauldrons[0].empty()
	var order := m.shelf.duplicate()
	brew_fail(m)
	check(m.shuffle > 0.0 and m.shelf != order, "gagal ketiga: rak teracak")
	for i in 90:
		m.tick(0.1)
	check(m.shelf == order, "rak kembali")
	var early := Level.new()
	early.setup(3, {})
	brew_fail(early)
	check(early.smoke == 0.0, "tidak ada kekacauan sebelum L6")


func test_quirks() -> void:
	var m := Level.new()
	m.setup(6, {})
	var s := put(m, "dragon", "r01")
	check(m.cauldrons[0].on_fire > 0.0, "naga bersin membakar kuali begitu datang")
	check(not m.add_ingredient("mint") and not m.stir(), "kuali terbakar menolak aksi")
	for i in 3:
		m.tap_cauldron(0)
	check(m.cauldrons[0].on_fire == 0.0, "3 ketukan memadamkan")

	var busy := Level.new()
	busy.setup(6, {})
	busy.add_ingredient("mushroom")
	busy.add_ingredient("mint")
	busy.stir()
	put(busy, "dragon", "r01")
	var rest: float = busy.cauldrons[0].time_left
	busy.tick(0.1)
	check(busy.cauldrons[0].on_fire > 0.0 and busy.cauldrons[0].time_left == rest, "naga tetap membakar kuali yang memasak, masakannya berhenti")
	for i in 3:
		busy.tap_cauldron(0)
	busy.tick(0.1)
	check(busy.cauldrons[0].time_left < rest, "masakan lanjut setelah api padam")

	var g := Level.new()
	g.setup(11, {})
	var gs := put(g, "ghost", "r09")
	g.held = "r09"
	check(g.tap_customer(gs) == "revealed" and g.held == "r09", "hantu: ketukan pertama membuka pesanan")
	for i in 52:
		g.tick(0.1)
	check(not g.slots[gs].revealed, "hantu: pesanan hilang setelah 5 detik")
	g.held = ""
	var left: float = g.slots[gs].left
	check(g.tap_customer(gs) == "revealed" and is_equal_approx(g.slots[gs].left, left - 3.0), "hantu: mengintip lagi mengurangi sabar")
	for i in 52:
		g.tick(0.1)
	g.held = "r09"
	check(g.tap_customer(gs) == "served", "hantu: ramuan benar diterima walau pesanan tersembunyi")

	for n in [3, 7, 11, 15]:
		var w := Level.new()
		w.setup(n, {})
		var order := w.shelf.duplicate()
		var ws := put(w, "witch", "r03")
		var open: Array = range(order.size()).filter(func(k): return w.ingredient_unlocked(order[k]))
		check(open.all(func(k): return w.shelf[k] != order[k]), "L%d penyihir mengacak semua bahan" % n)
		for i in 150:
			w.tick(0.1)
		check(w.shelf != order, "L%d rak tetap teracak selama penyihir menunggu" % n)
		if n == 7:
			w.slots[ws].left = 0.01  # pergi sambil marah
		else:
			w.held = "r03"
			w.tap_customer(ws)
		w.tick(0.1)
		w.tick(0.1)
		check(w.shelf == order, "L%d rak pulih setelah penyihir selesai" % n)

	var p := Level.new()
	p.setup(12, {})
	var ps := put(p, "princess", "r09")
	p.held = "r09"
	p.tap_customer(ps)
	check(p.score == 28 * 150 / 100 + 10, "bonus putri")


func test_shop() -> void:
	var s := Save.new()
	s.coins = 100
	check(not s.buy("fire"), "bengkel terkunci sebelum level 2")
	s.cleared = [1]
	check(s.buy("fire") and s.coins == 20 and s.upgrades.fire == 1, "beli Api Turbo")
	check(not s.buy("fire") and s.coins == 20, "koin kurang ditolak")
	s.coins = 9999
	s.buy("fire")
	s.buy("fire")
	check(not s.buy("fire") and s.upgrades.fire == 3, "tingkat maksimal")
	s.settings.lang = "en"
	check(Save.from_text(s.to_text()).settings.lang == "en", "pengaturan tersimpan")
	s.reset()
	check(s.coins == 0 and s.upgrades.is_empty() and s.settings.lang == "en", "hapus progres, pengaturan tetap")
