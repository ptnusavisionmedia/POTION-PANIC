extends SceneTree
## Gambar toko penuh pelanggan, termasuk pengujian topi tinggi.
## godot --path . -s tests/shot_pelanggan.gd -- <folder> [lebar] -> a.png, b.png dan c.png
func _init() -> void:
	run()
func run() -> void:
	await process_frame
	var out: String = OS.get_cmdline_user_args()[0]
	root.mode = Window.MODE_WINDOWED
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(int(args[1]) if args.size() > 1 else 1600, 720)
	var main = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_toko.json"
	main.lessons_on = false
	root.add_child(main)
	main.auto_pause = false
	for set in [["a", 15], ["b", 12], ["c", 15]]:
		main.start_level(set[1])
		await create_timer(0.5).timeout
		for i in 4:
			main._coach_next()
		var names: Array = {
			"a": ["goblin", "pirate", "granny", "princess"],
			"b": ["knight", "dragon", "robot", "ghost"],
			"c": ["farmer", "witch", "pirate", "knight"]
		}[set[0]]
		for i in names.size():
			if i < main.model.queue.size():
				main.model.queue[i].customer = names[i]
		for i in 4:
			main.model.next_spawn = 0.0
			main.model.tick(1.0)
		await create_timer(3.0).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s.png" % [out, set[0]])
	DirAccess.remove_absolute(main.save_path)
	main.queue_free()
	await process_frame
	quit()
