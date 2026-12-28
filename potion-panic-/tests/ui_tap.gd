extends SceneTree
## Uji ketukan pada layar 20:9 (seperti HP): tiap tombol harus benar-benar kena di tengahnya,
## tidak tertutup lapisan lain dan tidak keluar layar. Jalankan: godot --path . -s tests/ui_tap.gd

var main: Node
var failed := 0


func _init() -> void:
	run.call_deferred()


func wait(seconds: float) -> void:
	await create_timer(seconds).timeout


func buttons(node: Node, out: Array) -> Array:
	if node is BaseButton and node.is_visible_in_tree() and not node.disabled:
		out.append(node)
	for child in node.get_children():
		if not child.is_queued_for_deletion():
			buttons(child, out)
	return out


func check_screen(label: String) -> void:
	await wait(1.0)
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		root.get_texture().get_image().save_png(args[0] + "/" + label.replace(" ", "_") + ".png")
	var from: Node = main.overlay if main.overlay != null else main.screen
	var list := buttons(from, [])
	var bad := 0
	var area: Rect2 = root.get_visible_rect()
	for b: BaseButton in list:
		var at: Vector2 = b.get_global_transform() * (b.size / 2.0)
		var motion := InputEventMouseMotion.new()
		motion.position = at
		motion.global_position = at
		root.push_input(motion, true)
		await process_frame
		var hit: Control = root.gui_get_hovered_control()
		if hit != b or not area.has_point(at) or main.button_at(at) != b:
			bad += 1
			print("  tidak kena: %s di %s, yang kena %s" % [b.name, at, hit])
	failed += bad
	print("%s %s: %d tombol" % ["ok   " if bad == 0 else "GAGAL", label, list.size()])


func run() -> void:
	await process_frame
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(1600, 720)
	main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_uji_tap.json"
	DirAccess.remove_absolute(main.save_path)
	root.add_child(main)
	main.auto_pause = false
	main.lessons_on = false
	await check_screen("judul")
	main.show_map()
	await check_screen("peta")
	main.show_brief(1)
	await check_screen("persiapan")
	main.show_shop()
	await check_screen("bengkel")
	main.show_settings()
	await check_screen("pengaturan")
	main.lessons_on = true
	main.start_level(1)
	main.lessons_on = false
	Engine.time_scale = 4.0
	while main.overlay == null:
		await process_frame
	Engine.time_scale = 1.0
	await check_screen("kartu tutorial")
	main._skip_tutorial()
	await check_screen("main level 1")
	main.save.upgrades = {"cauldron": 2}
	main.start_level(12)
	Engine.time_scale = 4.0
	await wait(45.0)
	Engine.time_scale = 1.0
	await check_screen("main level 12")
	main.show_book()
	await check_screen("buku resep")
	main.close_overlay()
	main.pause()
	await check_screen("jeda")

	# jari kedua: Godot hanya meneruskan jari pertama sebagai klik
	main.close_overlay()
	await wait(0.5)
	var book: Control = main.ui.book
	var at: Vector2 = book.get_global_transform() * (book.size / 2.0)
	for pressed in [true, false]:
		var touch := InputEventScreenTouch.new()
		touch.index = 1
		touch.position = at
		touch.pressed = pressed
		root.push_input(touch, true)
	await process_frame
	var opened: bool = main.overlay != null
	failed += 0 if opened else 1
	print("%s jari kedua bisa mengetuk tombol" % ["ok   " if opened else "GAGAL"])
	DirAccess.remove_absolute(main.save_path)
	print("GAGAL: %d" % failed)
	quit(1 if failed > 0 else 0)
