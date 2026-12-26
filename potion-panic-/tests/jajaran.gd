extends SceneTree
## Gambar sepuluh pelanggan berjajar tiap animasi: godot --path . -s tests/jajaran.gd -- <folder>
const Gaya = preload("res://scenes3d/gaya.gd")
const IDS := ["farmer", "knight", "witch", "goblin", "granny", "dragon", "pirate", "robot", "ghost", "princess"]


func _init() -> void:
	run()


func run() -> void:
	await process_frame
	var out := OS.get_cmdline_user_args()[0]
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("6E6390")
	root.add_child(env)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.size = 10.2
	cam.position = Vector3(0, 3.9, 20)
	root.add_child(cam)
	var anims: Array = []
	for i in IDS.size():
		var actor: Node3D = load("res://assets/models/customer_%s.glb" % IDS[i]).instantiate()
		Gaya.apply(actor, 0.022)
		actor.position = Vector3((i % 5 - 2) * 3.6, 4.4 if i < 5 else -0.6, 0)
		root.add_child(actor)
		anims.append(actor.find_child("AnimationPlayer", true, false))
	for name in ["idle", "walk", "happy", "angry"]:
		for a in anims:
			a.play(name)
			a.seek({"idle": 0.0, "walk": 0.2, "happy": 0.45, "angry": 0.5}[name], true)
			a.speed_scale = 0.0
		for i in 3:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/jajar_%s.png" % [out, name])
	quit()
