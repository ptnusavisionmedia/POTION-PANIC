extends SceneTree
## Ukur FPS level yang ramai: godot --path . -s tests/fps3d.gd


func _init() -> void:
	run()


func run() -> void:
	await process_frame
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var main: Node = load("res://scenes/main.tscn").instantiate()
	main.save_path = "user://save_fps.json"
	root.add_child(main)
	main.save.upgrades = {"cauldron": 2}
	main.start_level(12)
	Engine.time_scale = 6.0
	await create_timer(60.0).timeout
	Engine.time_scale = 1.0
	for c in main.model.cauldrons:
		c.add("mint")
	main.model.stir()
	for aa in [Viewport.MSAA_2X, Viewport.MSAA_DISABLED]:
		root.msaa_3d = aa
		await create_timer(1.0).timeout
		var start := Engine.get_frames_drawn()
		var clock := Time.get_ticks_msec()
		await create_timer(4.0).timeout
		print("MSAA %s: %.0f FPS, pelanggan %d, draw call %d" % ["2x" if aa == Viewport.MSAA_2X else "mati",
			(Engine.get_frames_drawn() - start) * 1000.0 / (Time.get_ticks_msec() - clock),
			main.model.slots.filter(func(s): return s != null).size(),
			Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])
	quit()