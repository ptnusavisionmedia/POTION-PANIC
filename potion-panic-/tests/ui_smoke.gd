extends SceneTree
## Mainkan lewat tombol layar asli, lalu simpan tangkapan layar.
## godot --path . -s tests/ui_smoke.gd -- <folder_gambar>

var main
var bot
var out := ""
var failed := 0


func _init() -> void:
	out = OS.get_cmdline_user_args()[0]
	run()


func check(cond: bool, what: String) -> void:
	print(("ok    " if cond else "GAGAL ") + what)
	if not cond:
		failed += 1


func wait(seconds: float) -> void:
	await create_timer(seconds).timeout


func shot(file: String) -> void:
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
	bot = load("res://tests/bot.gd")
	main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_uji.json"
	for f in ["", ".bak"]:
		DirAccess.remove_absolute(main.save_path + f)
	root.add_child(main)
	await shot("01_judul.png")
	press(main.ui.play)
	check(not main.ui.level1.disabled and main.ui.level2.disabled, "awalnya hanya level 1 terbuka")
	await shot("02_peta.png")
	press(main.ui.level1)
	await shot("02b_persiapan.png")
	press(main.ui.start)
	Engine.time_scale = 4.0
	await wait(4.0)
	check(main.model.waiting().size() > 0, "pelanggan datang")
	main.ui.ingredients.mint.pressed.emit()
	check(main.model.cauldrons[0].items.is_empty(), "tutorial menolak ketukan yang tidak ditunjuk")
	var slot: int = main.model.waiting()[0]
	press(main.ui.customers[slot].button)
	press(main.ui.ingredients.mushroom)
	press(main.ui.ingredients.mint)
	press(main.ui.stir)
	await wait(7.0)
	press(main.ui.cauldrons[0].button)
	check(main.model.held == "r01", "botol di tangan")
	await shot("03_level1.png")
	press(main.ui.customers[slot].button)
	check(main.model.score > 0 and main.model.held == "", "pelanggan dibayar")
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
	press(main.ui.confirm)
	check(main.save.upgrades.get("fire", 0) == 1 and main.save.coins == 420, "beli upgrade")

	main.show_settings()
	await shot("05b_pengaturan.png")
	press(main.ui.lang)
	check(main.save.settings.lang == "en", "ganti bahasa")
	main.show_map()
	await shot("06_peta_en.png")
	main.show_settings()
	press(main.ui.lang)

	main.save.upgrades = {"cauldron": 2, "book": 1}
	main.start_level(6)
	Engine.time_scale = 4.0
	await wait(12.0)
	main.model.cauldrons[0].add("mint")
	main.model.stir()
	await wait(7.0)
	check(main.model.smoke > 0.0, "salah racik memunculkan asap")
	main.model.cauldrons[1].on_fire = 8.0
	await shot("07_level6_asap_api.png")
	await finish_level()
	check(main.ui.screen_name == "result", "level 6 selesai")

	main.start_level(12)
	Engine.time_scale = 6.0
	await wait(70.0)
	await shot("08_level12.png")
	main.show_book()
	await shot("08b_buku.png")
	main.close_overlay()
	await finish_level()
	check(main.ui.screen_name == "result", "level 12 selesai")
	for f in ["", ".bak"]:
		DirAccess.remove_absolute(main.save_path + f)
	print("GAGAL: %d" % failed)
	quit(1 if failed > 0 else 0)
