extends SceneTree
## Ambil gambar contoh 3D pada beberapa saat animasi.
## godot --path . -s tests/shot3d.gd -- <folder_gambar>


func _init() -> void:
	run(OS.get_cmdline_user_args()[0])


func run(out: String) -> void:
	await process_frame
	var scene: Node = load("res://scenes3d/contoh.tscn").instantiate()
	root.add_child(scene)
	print("animasi: ", scene.anim.get_animation_list())
	await create_timer(1.2).timeout
	for shot in [["idle", 0.4], ["walk", 0.6], ["happy", 0.45], ["angry", 0.7]]:
		scene.play(shot[0])
		await create_timer(shot[1]).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out.path_join("3d_%s.png" % shot[0]))
	var cam: Camera3D = root.get_camera_3d()
	cam.position = Vector3(-1.45, 3.1, 6.6)
	cam.look_at(Vector3(-1.45, 2.4, -1.15))
	for mood in ["idle", "happy", "angry"]:
		scene.play(mood)
		await create_timer(0.55).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(out.path_join("dekat_%s.png" % mood))
	print("FPS: ", Engine.get_frames_per_second())
	quit()