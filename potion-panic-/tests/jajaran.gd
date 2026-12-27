extends SceneTree
const Pelanggan = preload("res://scenes3d/pelanggan.gd")
func _init() -> void:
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
		holder.position = Vector3((i % 5) * 3.3 - (mini(ids.size(), 5) - 1) * 1.65, 1.6 - (i / 5) * 3.7, 0)
		actors.append(a)
		for m: MeshInstance3D in a.find_children("*", "MeshInstance3D", true, false):
			if m.mesh:
				verts += m.mesh.surface_get_array_len(0)
	print("bangun %d ms, rata-rata %d titik" % [Time.get_ticks_msec() - start, verts / ids.size()])
	cam.size = 3.4 if close else 9.0
	cam.position = Vector3(0, 3.8 if close else 1.8, 20)
	for mood in ["idle", "happy", "angry"]:
		for a in actors:
			a.mood(mood)
		for i in 40:
			await process_frame
		await create_timer(0.55).timeout
		root.get_texture().get_image().save_png("%s/%s_%s.png" % [args[0], "dekat" if close else "barisan", mood])
	quit()
