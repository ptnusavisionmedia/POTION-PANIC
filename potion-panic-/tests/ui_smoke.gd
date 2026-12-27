extends SceneTree
## Mainkan lewat tombol layar asli, lalu simpan tangkapan layar.
## godot --path . -s tests/ui_smoke.gd -- <folder_gambar> [a|b]
## a = menu dan level 1, b = level 6 dan 12 (boleh dijalankan bersamaan); tanpa huruf = semuanya.

const Cauldron = preload("res://logic/cauldron_model.gd")

var main
var bot
var out := ""
var part := ""
var failed := 0


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	out = args[0]
	part = args[1] if args.size() > 1 else ""
	run()


func check(cond: bool, what: String) -> void:
	print(("ok    " if cond else "GAGAL ") + what)
	if not cond:
		failed += 1


func wait(seconds: float) -> void:
	await create_timer(seconds).timeout


## Tunggu kejadian, bukan lama tetap: tick dibatasi 0,1 dtk per bingkai, jadi lamanya tergantung FPS.
func until(done: Callable) -> void:
	for i in 200:
		if done.call():
			return
		await wait(0.2)


func shot(file: String) -> void:
	if main.model == null or main.overlay != null:  # tunggu animasi muncul selesai
		Engine.time_scale = 4.0
		await wait(2.4)
		Engine.time_scale = 1.0
	await wait(0.3)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out.path_join(file))


func press(b: BaseButton) -> void:
	check(b != null and not b.disabled, "tombol bisa ditekan")
	b.pressed.emit()


## Biarkan pemain otomatis menamatkan level yang sedang berjalan.
func finish_level() -> void:
	Engine.time_scale = 6.0
	var guard := 0
	while main.model != null and guard < 1500:
		guard += 1
		main.tutorial_on = false
		bot._act(main.model)
		await wait(0.7)
	Engine.time_scale = 1.0


func run() -> void:
	await process_frame
	root.mode = Window.MODE_WINDOWED  # game terbuka penuh; uji cukup 1280x720 supaya dua bagian bisa bersamaan
	root.size = Vector2i(1280, 720)
	bot = load("res://tests/bot.gd")
	main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_uji%s.json" % part
	for f in ["", ".bak"]:
		DirAccess.remove_absolute(main.save_path + f)
	root.add_child(main)
	main.lessons_on = false
	if part != "b":
		await part_a()
	if part != "a":
		await part_b()
		await lessons()
	for f in ["", ".bak"]:
		DirAccess.remove_absolute(main.save_path + f)
	print("GAGAL: %d" % failed)
	quit(1 if failed > 0 else 0)


## Tiap level yang membawa hal baru menampilkan pelajarannya sendiri.
func lessons() -> void:
	main.auto_pause = false
	main.lessons_on = true
	main.save.stars = {}
	Engine.time_scale = 4.0
	for n in [2, 4, 6, 11]:
		main.start_level(n)
		await coach("12_pelajaran_%02d_%%d.png" % n, main.LESSONS[n].size(), "level %d" % n)
	main.start_level(5)
	await until(func(): return main.model.waiting().size() > 0)
	await wait(0.5)
	check(main.overlay == null, "level tanpa hal baru tidak ada kartu")
	main.save.stars = {2: 1}
	main.start_level(2)
	await until(func(): return main.model.waiting().size() > 0)
	await wait(0.5)
	check(main.overlay == null, "level yang sudah dimenangkan tidak mengulang pelajaran")
	Engine.time_scale = 1.0
	main.lessons_on = false


## Baca semua kartu tutorial satu per satu; waktu harus berhenti selama itu.
func coach(file: String, pages: int, label: String) -> void:
	await until(func(): return main.overlay != null and main.overlay.has_meta("coach"))
	check(main.coach_pages.size() == pages, "kartu tutorial " + label)
	var before: float = main.model.elapsed
	for i in main.coach_pages.size():
		await wait(1.2)
		await shot(file % i)
		press(main.ui.coach_next)
	check(main.overlay == null and main.model.elapsed - before < 1.0, "waktu berhenti selama tutorial " + label)


func part_a() -> void:
	main.auto_pause = false
	await shot("01_judul.png")
	press(main.ui.play)
	check(not main.ui.level1.disabled and main.ui.level2.disabled, "awalnya hanya level 1 terbuka")
	await shot("02_peta.png")
	press(main.ui.level1)
	await shot("02b_persiapan.png")
	press(main.ui.start)
	Engine.time_scale = 4.0
	await until(func(): return main.model.waiting().size() > 0)
	check(main.model.waiting().size() > 0, "pelanggan datang")
	await coach("03a_tutorial_%d.png", 6, "pengenalan")
	await wait(1.5)
	await shot("03a_panduan.png")
	main.ui.ingredients.mint.pressed.emit()
	check(main.model.cauldrons[0].items.is_empty(), "tutorial menolak ketukan yang tidak ditunjuk")
	var slot: int = main.model.waiting()[0]
	press(main.ui.customers[slot].button)
	press(main.ui.ingredients.mushroom)
	press(main.ui.ingredients.mint)
	press(main.ui.stir)
	await until(func(): return main.model.cauldrons[0].state == Cauldron.READY)
	await shot("03_level1.png")
	press(main.ui.customers[slot].button)
	check(main.model.score > 0 and main.model.held == "" and main.model.cauldrons[0].items.is_empty() and main.pin_slot < 0, "ketuk pelanggan: ramuan matang diambil dan dibayar")
	await coach("03a_penutup_%d.png", 4, "penutup")
	check(not main.tutorial_on, "tutorial selesai")
	main.pause()
	var before: float = main.model.time_left
	await wait(2.0)
	check(main.model.time_left == before, "jeda menghentikan waktu")
	await shot("03b_jeda.png")
	main.go_back()
	check(main.overlay == null, "tombol kembali menutup jeda")
	await finish_level()
	check(main.ui.screen_name == "result", "layar hasil muncul")
	check(main.save.unlocked(2), "level 2 terbuka")
	await shot("04_hasil.png")

	main.save.coins = 500
	main.show_shop()
	await shot("05_bengkel.png")
	press(main.ui.buy_fire)
	await shot("05c_konfirmasi.png")
	press(main.ui.confirm)
	check(main.save.upgrades.get("fire", 0) == 1 and main.save.coins == 420, "beli upgrade")

	main.show_settings()
	await shot("05b_pengaturan.png")
	press(main.ui.lang)
	check(main.save.settings.lang == "en", "ganti bahasa")
	press(main.ui.sharp)
	check(not main.save.settings.sharp and root.msaa_3d == Viewport.MSAA_DISABLED, "gambar mulus")
	press(main.ui.sharp)
	check(main.save.settings.sharp and root.msaa_3d == Viewport.MSAA_4X, "gambar jernih")
	main.show_map()
	await shot("06_peta_en.png")
	main.show_settings()
	press(main.ui.lang)

	main.save.cleared = [1, 2, 3, 4, 5]
	main.save.stars = {1: 3, 2: 2, 3: 3, 4: 1, 5: 2}
	main.show_map()
	await shot("06b_peta_maju.png")
	main.show_brief(9)
	await shot("06c_persiapan9.png")


func part_b() -> void:
	main.auto_pause = false
	main.save.upgrades = {"cauldron": 2, "book": 1}
	main.start_level(6)
	Engine.time_scale = 4.0
	await wait(12.0)
	main.model.cauldrons[0].add("mint")
	main.model.stir()
	await until(func(): return main.model.smoke > 0.0)
	check(main.model.smoke > 0.0, "salah racik memunculkan asap")
	main.model.cauldrons[1].on_fire = 8.0
	await shot("07_level6_asap_api.png")
	await finish_level()
	check(main.ui.screen_name == "result", "level 6 selesai")

	main.start_level(12)
	Engine.time_scale = 6.0
	await wait(70.0)
	await shot("08_level12.png")
	main.model.cauldrons[0].heat = "high"
	await shot("08_level12.png")
	var slot: int = main.model.waiting()[0]
	main.model.held = ""
	main.model.slots[slot].revealed = true
	main.ui.customers[slot].button.pressed.emit()
	check(main.pin_slot == slot and main.ui.pin != null, "ketuk pelanggan menempelkan resep")
	var want: Array = preload("res://data/game_data.gd").RECIPES[main.model.slots[slot].recipe].items
	var pot = main.model.cauldrons[main.model.selected]
	pot.empty()
	pot.add(want[0])
	await wait(0.4)
	check(main.ui.pin.get_meta("marks")[0].check.visible and not main.ui.pin.get_meta("marks")[1].check.visible, "bahan yang sudah masuk dicentang")
	await shot("08c_resep_cepat.png")
	main.ui.customers[slot].button.pressed.emit()
	check(main.pin_slot == -1 and main.ui.pin == null, "ketuk lagi menutup resep")
	main.show_book()
	await shot("08b_buku.png")
	main.close_overlay()
	await finish_level()
	check(main.ui.screen_name == "result", "level 12 selesai")
