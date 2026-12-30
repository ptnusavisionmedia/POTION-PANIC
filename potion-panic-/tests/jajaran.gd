extends SceneTree
const Pelanggan = preload("res://scenes3d/pelanggan.gd")
func _init() -> void:
	seed(34)
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(1600, 900)
	root.msaa_3d = Viewport.MSAA_4X
	var bg := WorldEnvironment.new()
	bg.environment = Environment.new()
	bg.environment.background_mode = Environment.BG_COLOR
	bg.environment.background_color = Color("4A3A66")
	root.add_child(bg)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	root.add_child(cam)
	var args := OS.get_cmdline_user_args()
	var ids: Array = Pelanggan.SPEC.keys()
	var close := args.size() > 1
	if close:
		ids = args[1].split(",")
	var start := Time.get_ticks_msec()
	var actors: Array = []
	var verts := 0
	for i in ids.size():
		var a := Pelanggan.create(ids[i])
		var holder := Node3D.new()
		root.add_child(holder)
		holder.add_child(a)
		holder.position = Vector3((i % 5) * 3.10 - (mini(ids.size(), 5) - 1) * 1.55, 1.94 - (i / 5) * 4.35, 0)
		actors.append(a)
		for m: MeshInstance3D in a.find_children("*", "MeshInstance3D", true, false):
			if m.mesh:
				verts += m.mesh.surface_get_array_len(0)
	print("bangun %d ms, rata-rata %d titik" % [Time.get_ticks_msec() - start, verts / ids.size()])
	cam.size = 3.3 if close else 9.1
	cam.position = Vector3(0, 4.34 if close else 1.76, 20)
	await process_frame
	for mood in ["idle", "happy", "angry", "blink"]:
		for a in actors:
			# Samakan waktu agar sampel tiap ekspresi dapat dibandingkan antarversi.
			a.set_process(false)
			a.mood("idle" if mood == "blink" else mood)
			a.time = 0.0
			a.blink_at = 0.52 if mood == "blink" else 2.0
			for step in 18:
				a._process(1.0 / 30.0)
			for m in a.mouths:
				if a.mouths[m].visible != (m == a.target):
					printerr("GAGAL: ", a.name, " mulut ", m, " pada ", mood)
					quit(1)
					return
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/%s_%s.png" % [args[0], "dekat" if close else "barisan", mood])
	quit()
