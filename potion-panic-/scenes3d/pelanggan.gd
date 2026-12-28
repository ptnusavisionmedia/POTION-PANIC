extends RefCounted
## Pelanggan dari Blender (blender/tiga_d/pelanggan3d.py), dipasang bahan stylized dan rangka animasi.
const Aktor = preload("res://scenes3d/aktor.gd")
const Bentuk = preload("res://scenes3d/bentuk.gd")
const SPEC := {"farmer": {}, "knight": {}, "witch": {}, "goblin": {}, "granny": {}, "dragon": {}, "pirate": {},
	"robot": {}, "ghost": {"ghost": true}, "princess": {}}


static func create(who: String) -> Node3D:
	if not SPEC.has(who):
		who = "farmer"
	var model: Node = load("res://assets/pelanggan/%s.glb" % who).instantiate()
	var actor := Node3D.new()
	actor.name = who
	actor.set_script(Aktor)
	actor.set_meta("floating", SPEC[who].has("ghost"))
	var body: Node3D = model.find_child("body", true, false)
	var parts: Array = [body]
	parts.append_array(body.find_children("*", "Node3D", true, false))
	for node: Node3D in parts:
		node.owner = null
	body.get_parent().remove_child(body)
	actor.add_child(body)
	model.free()
	for side in ["L", "R"]:
		body.get_node("arm%s/elbow%s" % [side, side]).name = "elbow"
	for node: Node3D in parts:
		if node is MeshInstance3D:
			node.material_override = Bentuk.material
		if String(node.name).begins_with("brow"):
			node.set_meta("y", node.position.y)
		if String(node.name) in ["mouth_happy", "mouth_angry"]:
			node.visible = false
	return actor
