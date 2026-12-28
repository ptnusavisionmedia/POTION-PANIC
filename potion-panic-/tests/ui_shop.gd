extends SceneTree
## Tutorial toko wajib, dijalani dengan ketukan layar sungguhan.
## godot --path . -s tests/ui_shop.gd -- <folder_gambar_yang_sudah_ada>
var failed := 0

var main: Node
var out: String

func _init() -> void:
	run()

func check(cond: bool, what: String) -> void:
	print(("ok    " if cond else "GAGAL ") + what)
	if not cond:
		failed += 1


func shot(file: String) -> void:
	await create_timer(1.5).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out + "/" + file + ".png")

## Ketuk sungguhan lewat koordinat layar.
func tap(b: Control) -> void:
	var at: Vector2 = root.get_final_transform() * (b.get_global_transform() * (b.size / 2.0))
	for down in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = down
		e.position = at
		e.global_position = at
		Input.parse_input_event(e)
		await create_timer(0.1).timeout
	await create_timer(0.6).timeout

func run() -> void:
	await process_frame
	out = OS.get_cmdline_user_args()[0]
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(1600, 720)
	main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_shop.json"
	DirAccess.remove_absolute(main.save_path)
	root.add_child(main)
	main.auto_pause = false
	main.save.cleared = [1, 2]
	main.save.stars = {1: 1, 2: 1}
	main.save.coins = 90
	main.show_map()
	await shot("1_map")
	await tap(main.ui.level1)
	await tap(main.ui.back)
	main.go_back()
	check(main.ui.screen_name == "map", "tetap di peta")
	main.show_brief(3)
	check(main.ui.screen_name == "map", "level 3 ditahan")
	await tap(main.ui.shop)
	check(main.ui.screen_name in ["shop", true], "di bengkel")
	await shot("2_shop")
	await tap(main.ui.back)
	await tap(main.ui.buy_fire)
	main.go_back()
	check(main.ui.screen_name == "shop" and main.overlay == null, "tetap di bengkel")
	await tap(main.ui.buy_cauldron)
	check(main.overlay != null, "jendela konfirmasi")
	await shot("3_confirm")
	main.go_back()
	check(main.overlay != null, "konfirmasi tidak bisa dibatalkan")
	await tap(main.ui.confirm)
	check(main.save.upgrades.get("cauldron", 0) == 1 in ["shop", true], "terbeli")
	await shot("4_done")
	await tap(main.ui.back)
	check(main.ui.screen_name == "map" and main.lesson.is_empty(), "kembali ke peta dan bebas")
	await tap(main.ui.level3)
	check(main.ui.screen_name == "brief", "persiapan level 3 terbuka")
	await tap(main.ui.start)
	await create_timer(12.0).timeout
	check(main.model.cauldrons.size() == 2, "level 3 punya dua kuali")
	await shot("5_level3")
	DirAccess.remove_absolute(main.save_path)
	print("GAGAL: %d" % failed)
	quit(1 if failed > 0 else 0)
