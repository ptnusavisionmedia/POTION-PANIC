## Pasang warna toon + garis luar pada model GLB menurut nama material Blender.
const TOON = preload("res://scenes3d/toon.gdshader")
const OUTLINE = preload("res://scenes3d/outline.gdshader")
const TOON_VC = preload("res://scenes3d/toon_vc.gdshader")

# nama: [dasar, bayangan, sorot]
const COLORS := {
	"skin": ["F2B48C", "CB7D6E", "FFD6B5"], "blush": ["F08C7E", "C96A70", "FFAA9C"], "freckle": ["B9745C", "94564C", "CC8A6E"], "hair": ["7A4A33", "4F2D3D", "A86C45"],
	"hair_dark": ["5C3526", "3E2231", "7A4A33"], "shirt": ["7DBB62", "4C7F5B", "A9DD85"], "shirt_dark": ["5E9A55", "3A6650", "7DBB62"],
	"pants": ["8A5A3B", "603A50", "B77F52"], "leather": ["6E4535", "4A2C42", "94634A"], "scarf": ["E4586E", "A52F58", "FF8E9C"],
	"eye_white": ["FFFFFF", "DCD3E8", "FFFFFF"], "iris": ["7A4A2C", "4F2E36", "A86C45"], "pupil": ["2E1C30", "1F1222", "4A3050"],
	"shine": ["FFFFFF", "FFFFFF", "FFFFFF"], "mouth": ["7E2A3E", "5E1C33", "9C3A50"], "tongue": ["E86A78", "B84A62", "FF95A0"],
	"straw": ["E9C46A", "B98A4C", "FFE6A0"], "straw_dark": ["CFA24E", "9D6E40", "EBC676"], "wicker": ["9A633F", "603A50", "C38A58"],
	"gold": ["E8B84C", "B87230", "FFE59A"], "cork": ["DB9448", "87563F", "E2B27A"], "cream": ["F3E8D0", "CDB096", "FFFFFF"],
	"red": ["FF4568", "A52F58", "FF8E9C"], "gill": ["E8C9B0", "AD8280", "FFE8D4"], "green": ["6FE04A", "539565", "C6F29A"],
	"leaf": ["3FC45A", "37765B", "8ED16A"], "iron": ["5D4EA6", "383060", "847DB6"], "iron_dark": ["4A34A0", "2A2447", "625A96"],
	"wood": ["A4623E", "603A50", "C38A58"], "wood_dark": ["8A3A40", "472A42", "8D5C48"], "wood_light": ["C48A56", "835240", "D9A470"],
	"wall": ["4C3F80", "453A68", "72629A"], "brick": ["5F4F97", "4E4174", "8070A8"], "brick_light": ["7462AC", "5C4D82", "9583B4"],
	"night": ["24207A", "221F47", "37346C"], "moon": ["FFF3B8", "E6CFA0", "FFFBE6"], "moon_dark": ["FFDD8A", "CFB488", "F4E0B4"],
	"glass_green": ["3FE08A", "4A8A76", "C4F0C8"], "glass_red": ["FF4F7E", "953C60", "FFA0AC"], "glass_blue": ["3FA8FF", "47609F", "AECBFF"],
	"glass_purple": ["C060FF", "704C9E", "D8B6F6"], "glass_gold": ["FFB42E", "A06C38", "FFD98A"], "floor": ["56406C", "4C3244", "83606A"],
	"floor_light": ["5F4976", "5A3C4E", "967078"], "counter_top": ["C68B50", "8E5A44", "E8B27A"], "lamp": ["FFDC55", "F0A94E", "FFF1BC"],
}
const NO_OUTLINE := ["shine", "freckle", "blush", "tongue", "moon", "moon_dark", "night", "pupil"]

static var cache := {}
static var merged := {}
static var palette_index := {}
static var palette_image := Image.create_empty(256, 3, false, Image.FORMAT_RGBA8)
static var palette_texture := ImageTexture.create_from_image(palette_image)


static func material(id: String, width: float, dim: float) -> ShaderMaterial:
	var key := "%s|%.3f|%.2f" % [id, width, dim]
	if cache.has(key):
		return cache[key]
	var c: Array = COLORS.get(id, [])
	if c.is_empty() and id.length() == 7 and id.begins_with("c") and id.substr(1).is_valid_hex_number():
		var base := Color(id.substr(1))
		c = [base.to_html(false), base.lerp(Color("3A1F5C"), 0.38).to_html(false), base.lerp(Color.WHITE, 0.32).to_html(false)]
	if c.is_empty():
		c = ["FF00FF", "AA00AA", "FF88FF"]
	var m := ShaderMaterial.new()
	m.shader = TOON
	m.set_shader_parameter("base_color", Color(c[0]))
	m.set_shader_parameter("shade_color", Color(c[1]))
	m.set_shader_parameter("light_color", Color(c[2]))
	m.set_shader_parameter("rim_color", Color(c[2]).lightened(0.35))
	m.set_shader_parameter("dim", dim)
	m.set_shader_parameter("emit", 1.0 if id in ["shine", "lamp", "moon", "c5AF0E0"] else 0.0)
	if width > 0.0 and not id in NO_OUTLINE:
		var line := ShaderMaterial.new()
		line.shader = OUTLINE
		line.set_shader_parameter("width", width)
		m.next_pass = line
	cache[key] = m
	return m


## Semua warna satu model digabung jadi satu permukaan: jauh lebih ringan digambar.
static func apply(root: Node, width := 0.018, dim := 1.0, remap := {}, ui := false) -> void:
	for node in root.find_children("*", "MeshInstance3D", true, false):
		if not node.has_meta("asli"):
			node.set_meta("asli", node.mesh)
		var source: Mesh = node.get_meta("asli")
		var key := "%d|%.3f|%.2f|%d" % [source.get_instance_id(), width, dim, remap.hash()]
		if not merged.has(key):
			merged[key] = _merge(source, dim, remap)
		node.mesh = merged[key]
		node.material_override = _shared(width, ui)


static var nines := {}


## Potongan UI yang direnggangkan seperti 9-slice: sudut dan paku tetap utuh, tengahnya memanjang.
## size dan base dalam satuan model (1 = 100 px).
static func nine(source: Mesh, size: Vector2, base: Vector2, color: Color) -> ArrayMesh:
	var key := "%d|%.2f|%.2f|%s" % [source.get_instance_id(), size.x, size.y, color.to_html(false)]
	if nines.has(key):
		return nines[key]
	var remap := {"tint": "c" + color.to_html(false), "tint_light": "c" + color.lightened(0.28).to_html(false),
		"tint_dark": "c" + color.darkened(0.24).to_html(false)}
	var arrays := _merge(source, 1.0, remap).surface_get_arrays(0)
	var grow := (size - base) / 2.0
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	for i in verts.size():
		var v := verts[i]
		if absf(v.x) > 0.001:
			v.x += signf(v.x) * grow.x
		if absf(v.y) > 0.001:
			v.y += signf(v.y) * grow.y
		verts[i] = v
	arrays[Mesh.ARRAY_VERTEX] = verts
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	nines[key] = mesh
	return mesh


static func _colors(id: String) -> Array:
	var m := material(id, 0.0, 1.0)
	return [m.get_shader_parameter("base_color"), m.get_shader_parameter("shade_color"), m.get_shader_parameter("light_color"),
		m.get_shader_parameter("emit")]


## Nomor warna di tabel; baris 0 dasar (alfa = menyala), 1 bayangan, 2 sorot.
static func _slot(c: Array, dim: float) -> int:
	var base: Color = c[0] * dim
	base.a = c[3]
	var shade: Color = c[1] * dim
	var light: Color = c[2] * dim
	shade.a = 1.0
	light.a = 1.0
	var key := base.to_html() + shade.to_html() + light.to_html()
	if not palette_index.has(key):
		var n := mini(palette_index.size(), 255)
		palette_index[key] = n
		palette_image.set_pixel(n, 0, base)
		palette_image.set_pixel(n, 1, shade)
		palette_image.set_pixel(n, 2, light)
		palette_texture.update(palette_image)
	return palette_index[key]


static func _merge(source: Mesh, dim: float, remap: Dictionary) -> ArrayMesh:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var bones := PackedInt32Array()
	var weights := PackedFloat32Array()
	var indices := PackedInt32Array()
	for s in source.get_surface_count():
		var arrays := source.surface_get_arrays(s)
		var mat := source.surface_get_material(s)
		var id: String = mat.resource_name if mat else ""
		var flat: bool = id in ["tint_light", "tint_dark"]  # garis hias, tanpa garis tinta
		id = remap.get(id, id)
		# merah = nomor warna, alfa = tebal garis (0 = tanpa garis)
		var tag := Color(_slot(_colors(id), dim) / 255.0, 0.0, 0.0, 0.0 if flat or id in NO_OUTLINE else 1.0)
		var offset := verts.size()
		var count: int = arrays[Mesh.ARRAY_VERTEX].size()
		verts.append_array(arrays[Mesh.ARRAY_VERTEX])
		normals.append_array(arrays[Mesh.ARRAY_NORMAL])
		if arrays[Mesh.ARRAY_BONES] != null:
			bones.append_array(arrays[Mesh.ARRAY_BONES])
			weights.append_array(arrays[Mesh.ARRAY_WEIGHTS])
		var tags := PackedColorArray()
		tags.resize(count)
		tags.fill(tag)
		colors.append_array(tags)
		var index = arrays[Mesh.ARRAY_INDEX]
		if index == null or index.is_empty():
			for i in count:
				indices.append(offset + i)
		else:
			for i in index:
				indices.append(offset + i)
	var out := []
	out.resize(Mesh.ARRAY_MAX)
	out[Mesh.ARRAY_VERTEX] = verts
	out[Mesh.ARRAY_NORMAL] = normals
	out[Mesh.ARRAY_COLOR] = colors
	if not bones.is_empty():
		out[Mesh.ARRAY_BONES] = bones
		out[Mesh.ARRAY_WEIGHTS] = weights
	out[Mesh.ARRAY_INDEX] = indices
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, out)
	return mesh

static func _shared(width: float, ui := false) -> ShaderMaterial:
	var key := "vc|%.3f|%s" % [width, ui]
	if not cache.has(key):
		var m := ShaderMaterial.new()
		m.shader = TOON_VC
		m.set_shader_parameter("palette", palette_texture)
		m.set_shader_parameter("view_space", ui)
		if width > 0.0:
			var line := ShaderMaterial.new()
			line.shader = OUTLINE
			line.set_shader_parameter("width", width)
			line.set_shader_parameter("per_vertex", true)
			m.next_pass = line
		cache[key] = m
	return cache[key]
