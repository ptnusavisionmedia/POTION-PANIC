extends SceneTree
## Ukur FPS level yang ramai: godot --path . -s tests/fps3d.gd -- [gambar.png]


func _init() -> void:
	run()


func run() -> void:
	await process_frame
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var main: Node = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_fps.json"
	root.add_child(main)
	main.lessons_on = false
	main.save.upgrades = {"cauldron": 2}
	main.start_level(12)
	Engine.time_scale = 6.0
	await create_timer(60.0).timeout
	Engine.time_scale = 1.0
	for c in main.model.cauldrons:
		c.add("mint")
	main.model.stir()
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(args[0])
	for aa in [Viewport.MSAA_4X, Viewport.MSAA_DISABLED]:
		root.msaa_3d = aa
		await create_timer(1.0).timeout
		var start := Engine.get_frames_drawn()
		var clock := Time.get_ticks_msec()
		await create_timer(4.0).timeout
		print("MSAA %s: %.0f FPS, pelanggan %d, draw call %d" % ["mati" if aa == Viewport.MSAA_DISABLED else "4x",
			(Engine.get_frames_drawn() - start) * 1000.0 / (Time.get_ticks_msec() - clock),
			main.model.slots.filter(func(s): return s != null).size(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	quit()