extends SceneTree
## Tutorial pertemuan pertama dengan Penyihir, Naga, dan Hantu lewat layar sungguhan, beserta potretnya.
## godot --path . --audio-driver Dummy -s tests/ui_temu.gd -- <folder_gambar> [lebar] [en]
const Bot = preload("res://tests/bot.gd")
var main
var out := ""
var failed := 0


func _init() -> void:
	run()


func check(cond: bool, what: String) -> void:
	print(("ok    " if cond else "GAGAL ") + what)
	failed += int(not cond)


func shot(name: String) -> void:
	Engine.time_scale = 1.0
	await create_timer(0.7).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/%s.png" % [out, name])
	Engine.time_scale = 5.0


## Mainkan level sampai perkenalan "who" selesai; potret tiap langkahnya.
func meet(n: int, who: String, shots: bool) -> void:
	main.start_level(n)
	var seen := {}
	var time := -1.0
	for guard in 1500:
		if main.model == null or who in main.save.met:
			break
		if main.guide != null and main.guide.who == who and main.guide.mid:
			if time < 0.0:
				time = main.model.time_left
			check(main.model.time_left == time, "%s: waktu berhenti" % who) if main.model.time_left != time else null
		if main.overlay != null:
			var info: Dictionary = main.coach_pages[main.coach_at]
			if shots and main.guide.who == who and not seen.has(info.title + info.text):
				seen[info.title + info.text] = true
				await shot("%s_%02d_L%d_kartu" % [who, seen.size(), n])
			main.ui.coach_next.pressed.emit()
		elif main.guide != null:
			var key: String = main._tutorial_target()
			if main.guide != null and not key in ["", "wait", "cards"]:
				if shots and main.guide.who == who and not seen.has(key):
					seen[key] = true
					await shot("%s_%02d_L%d_%s" % [who, seen.size(), n, key])
				var b: Control = main._guide_button(key)
				check(b.is_visible_in_tree() and not b.disabled, "%s: tombol %s bisa ditekan" % [who, key]) if not b.is_visible_in_tree() or b.disabled else null
				b.pressed.emit()
		else:
			Bot._act(main.model)
		await create_timer(0.4).timeout
	check(who in main.save.met and main.guide == null and not main.model.tutorial, "L%d: perkenalan %s tamat" % [n, who])
	if shots:
		await shot("%s_99_L%d_sesudah" % [who, n])


func run() -> void:
	await process_frame
	var args := OS.get_cmdline_user_args()
	out = args[0]
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(int(args[1]) if args.size() > 1 else 1600, 720)
	main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_temu%s.json" % ("_en" if "en" in args else "")
	DirAccess.remove_absolute(main.save_path)
	root.add_child(main)
	main.auto_pause = false
	main.save.upgrades = {"cauldron": 1}
	main.T.lang = "en" if "en" in args else "id"
	Engine.time_scale = 5.0
	await meet(3, "witch", true)
	await meet(6, "dragon", true)
	await meet(11, "ghost", true)
	# pemain lama: levelnya sudah dimenangkan, tetapi belum pernah diajari
	main.save.met = []
	for n in range(1, 16):
		main.save.stars[n] = 1
	await meet(11, "witch", false)
	await meet(12, "dragon", false)
	# setelah kenal, tidak diulang
	main.save.met = ["witch", "dragon", "ghost"]
	main.start_level(11)
	for i in 40:
		Bot._act(main.model)
		await create_timer(0.4).timeout
		if main.guide != null or main.overlay != null:
			break
	check(main.guide == null and main.overlay == null, "yang sudah dikenal tidak dijelaskan lagi")
	Engine.time_scale = 1.0
	DirAccess.remove_absolute(main.save_path)
	main.queue_free()
	await process_frame
	print("GAGAL: %d" % failed)
	quit(1 if failed > 0 else 0)
