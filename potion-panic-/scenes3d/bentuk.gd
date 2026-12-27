extends RefCounted
## Pembuat mesh: kumpulkan permukaan halus berwarna, lalu jadikan satu MeshInstance3D.
const SHADER = preload("res://scenes3d/karakter.gdshader")
static var material: ShaderMaterial = _new_material()


static func _new_material() -> ShaderMaterial:
	var out := ShaderMaterial.new()
	out.shader = SHADER
	return out


var verts := PackedVector3Array()
var normals := PackedVector3Array()
var colors := PackedColorArray()
var uvs := PackedVector2Array()
var indices := PackedInt32Array()
var skin := 0.0  # 1 = permukaan berikutnya adalah kulit
var glow := 0.0
var surface := 0.0  # jenis bahan (lihat shader); 0 = ditebak dari kilap


func kind_for(gloss: float) -> float:
	if skin > 0.0:
		return 1.0
	if surface > 0.0:
		return surface
	if gloss >= 0.75:
		return 3.0
	return 6.0 if gloss <= 0.08 else 0.0


## Kisi (baris x kolom). fn(i, j) -> [posisi, warna]. wrap = kolom terakhir menyambung ke kolom pertama.
func grid(rows: int, cols: int, fn: Callable, gloss := 0.08, wrap := true) -> void:
	var start := verts.size()
	for i in rows:
		for j in cols:
			var made: Array = fn.call(i, j)
			var c: Color = made[1]
			c.a = gloss
			verts.append(made[0])
			colors.append(c)
			uvs.append(Vector2(kind_for(gloss), glow))
			normals.append(Vector3.ZERO)
	var first := indices.size()
	var last := cols if wrap else cols - 1
	for i in rows - 1:
		for j in last:
			var a := start + i * cols + j
			var b := start + i * cols + (j + 1) % cols
			var c := a + cols
			var d := b + cols
			indices.append_array([a, c, b, b, c, d])
	for k in range(first, indices.size(), 3):
		var p := verts[indices[k]]
		var face := (verts[indices[k + 2]] - p).cross(verts[indices[k + 1]] - p)
		for m in 3:
			normals[indices[k + m]] += face
	for k in range(start, verts.size()):
		normals[k] = normals[k].normalized()
	# arah normal harus keluar dari pusat bentuk
	var centre := Vector3.ZERO
	for k in range(start, verts.size()):
		centre += verts[k]
	centre /= maxf(1.0, verts.size() - start)
	var score := 0.0
	for k in range(start, verts.size()):
		score += normals[k].dot(verts[k] - centre)
	if score < 0.0:
		for k in range(start, verts.size()):
			normals[k] = -normals[k]


func ellipsoid(centre: Vector3, radii: Vector3, color: Color, gloss := 0.08, res := 16, basis := Basis.IDENTITY) -> void:
	grid(res, res + 4, func(i: int, j: int):
		var lat := -PI / 2.0 + PI * i / (res - 1)
		var t := TAU * j / (res + 4)
		return [centre + basis * Vector3(sin(t) * cos(lat) * radii.x, sin(lat) * radii.y, cos(t) * cos(lat) * radii.z), color], gloss)


## Profil putar: points = [Vector2(jari-jari, tinggi)], dihaluskan. depth memipihkan sumbu Z; box > 2 membuat penampang lebih kotak.
func lathe(points: Array, color, gloss := 0.08, centre := Vector3.ZERO, depth := 1.0, box := 2.0, sides := 40, smooth := 5) -> void:
	var path: Array = []
	for i in points.size() - 1:
		var p0: Vector2 = points[maxi(0, i - 1)]
		var p1: Vector2 = points[i]
		var p2: Vector2 = points[i + 1]
		var p3: Vector2 = points[mini(points.size() - 1, i + 2)]
		for s in smooth:
			path.append(p1.cubic_interpolate(p2, p0, p3, float(s) / smooth))
	path.append(points[-1])
	grid(path.size(), sides, func(i: int, j: int):
		var p: Vector2 = path[i]
		var t := TAU * j / sides
		var x := sin(t)
		var z := cos(t)
		x = signf(x) * pow(absf(x), 2.0 / box)
		z = signf(z) * pow(absf(z), 2.0 / box)
		var at := centre + Vector3(x * maxf(0.0, p.x), p.y, z * maxf(0.0, p.x) * depth)
		var c: Color = color.call(at, t) if color is Callable else color
		return [at, c], gloss)


## Tabung mengikuti garis, jari-jari per titik (bisa mengecil sampai runcing).
func tube(points: Array, radii: Array, color, gloss := 0.08, sides := 8, flat := 1.0, smooth := 4) -> void:
	var path: Array = []
	var thick: Array = []
	for i in points.size() - 1:
		for s in smooth:
			var u := float(s) / smooth
			var p1: Vector3 = points[i]
			path.append(p1.cubic_interpolate(points[i + 1], points[maxi(0, i - 1)], points[mini(points.size() - 1, i + 2)], u))
			thick.append(lerpf(radii[i], radii[i + 1], u))
	path.append(points[-1])
	thick.append(radii[-1])
	# ujung membulat
	var head: Vector3 = (path[0] - path[1]).normalized()
	var tail: Vector3 = (path[-1] - path[-2]).normalized()
	path.push_front(path[0] + head * thick[0] * 0.7)
	thick.push_front(0.0)
	path.append(path[-1] + tail * thick[-1] * 0.7)
	thick.append(0.0)
	var frames: Array = []
	var side := Vector3.RIGHT
	for i in path.size():
		var dir: Vector3 = (path[mini(path.size() - 1, i + 1)] - path[maxi(0, i - 1)]).normalized()
		side = side - dir * side.dot(dir)
		if side.length() < 0.05:
			side = dir.cross(Vector3.FORWARD if absf(dir.z) < 0.9 else Vector3.UP)
		side = side.normalized()
		frames.append([side, dir.cross(side)])
	grid(path.size(), sides, func(i: int, j: int):
		var t := TAU * j / sides
		var at: Vector3 = path[i] + (frames[i][0] * cos(t) + frames[i][1] * sin(t) * flat) * thick[i]
		var c: Color = color.call(at, i) if color is Callable else color
		return [at, c], gloss)


## Cincin (mendatar bila basis identitas).
func ring(centre: Vector3, radius: float, thick: float, color: Color, gloss := 0.3, basis := Basis.IDENTITY, depth := 1.0, sides := 32) -> void:
	grid(9, sides, func(i: int, j: int):
		var a := TAU * i / 8.0
		var t := TAU * j / sides
		var out := Vector3(sin(t), 0, cos(t) * depth)
		return [centre + basis * (out * (radius + cos(a) * thick) + Vector3.UP * sin(a) * thick), color], gloss)


## Lembaran dari garis tepi (bidang XY), dengan tebal: sayap, perisai, kerah.
func slab(outline: Array, z: float, thick: float, color: Color, gloss := 0.1, bend := Callable()) -> void:
	var poly := PackedVector2Array(outline)
	var tris := Geometry2D.triangulate_polygon(poly)
	for face in [1.0, -1.0]:
		var start := verts.size()
		for p in poly:
			var at := Vector3(p.x, p.y, z + face * thick / 2.0)
			if bend.is_valid():
				at = bend.call(at)
			var c := color
			c.a = gloss
			verts.append(at)
			colors.append(c)
			uvs.append(Vector2(kind_for(gloss), glow))
			normals.append(Vector3(0, 0, face))
		for k in tris:
			indices.append(start + k)
	var closed: Array = []
	for p in outline + [outline[0]]:
		var at := Vector3(p.x, p.y, z)
		closed.append(bend.call(at) if bend.is_valid() else at)
	for i in closed.size() - 1:
		tube([closed[i], closed[i + 1]], [thick * 0.6, thick * 0.6], color, gloss, 6, 1.0, 1)


func commit(parent: Node3D, node_name: String) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.name = node_name
	if not verts.is_empty():
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = normals
		arrays[Mesh.ARRAY_COLOR] = colors
		arrays[Mesh.ARRAY_TEX_UV] = uvs
		arrays[Mesh.ARRAY_INDEX] = indices
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		node.mesh = mesh
		node.material_override = material
	parent.add_child(node)
	node.owner = null
	return node
