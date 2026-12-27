extends RefCounted
## Semua benda, UI, ikon, logo, dan efek dibangun di sini.
## Koordinat ditulis (x, y, z) dengan z ke atas dan -y menghadap kamera; V() mengubahnya ke sumbu Godot.
const Bentuk = preload("res://scenes3d/bentuk.gd")
const Gaya = preload("res://scenes3d/gaya.gd")

const POTIONS := {"r01": "8ED16A", "r02": "E4586E", "r03": "6E8CE4", "r04": "D9D2C0", "r05": "5AD1C8", "r06": "FFD866", "r07": "FF9AC1",
	"r08": "C08A54", "r09": "A77BF3", "r10": "FFE45C", "r11": "BFE8EC", "r12": "FF7A45", "failed": "77716A"}
const SHAPES := [
	[[0, 0], [0.30, 0.02], [0.42, 0.20], [0.38, 0.46], [0.15, 0.62], [0.12, 0.80], [0, 0.80]],
	[[0, 0], [0.28, 0.02], [0.30, 0.55], [0.24, 0.66], [0.11, 0.72], [0.11, 0.88], [0, 0.88]],
	[[0, 0], [0.18, 0.02], [0.44, 0.14], [0.34, 0.36], [0.14, 0.52], [0.11, 0.76], [0, 0.76]],
	[[0, 0], [0.22, 0.02], [0.20, 0.20], [0.36, 0.42], [0.34, 0.60], [0.12, 0.72], [0.11, 0.86], [0, 0.86]],
	[[0, 0], [0.40, 0.02], [0.32, 0.30], [0.14, 0.64], [0.10, 0.84], [0, 0.84]],
	[[0, 0], [0.14, 0.02], [0.20, 0.10], [0.19, 0.74], [0.10, 0.84], [0.10, 0.94], [0, 0.94]],
]
const INK := "c2B1452"  # garis luar UI
const GLOW := ["shine", "lamp", "moon", "c5AF0E0"]

var m: Bentuk = Bentuk.new()
var remap := {}
var dim := 1.0
var force_surface := -1.0  # >= 0 memaksa jenis bahan (untuk muka tombol)


static func V(x: float, y: float, z: float) -> Vector3:
	return Vector3(x, z, -y)


## Putaran euler ala sumbu z-atas.
static func turn(rx: float, ry: float, rz: float) -> Basis:
	return Basis(Vector3.UP, rz) * Basis(Vector3(0, 0, -1), ry) * Basis(Vector3.RIGHT, rx)


## Basis yang mengarahkan sumbu atas ke arah tertentu (koordinat z-atas).
static func aim(x: float, y: float, z: float) -> Basis:
	return Basis(Quaternion(Vector3.UP, V(x, y, z).normalized()))


# ---------------------------------------------------------------- warna
func col(name: String) -> Color:
	var id: String = remap.get(name, name)
	var c := Color.MAGENTA
	if Gaya.COLORS.has(id):
		c = Color(Gaya.COLORS[id][0])
	elif id.length() == 7 and id.begins_with("c"):
		c = Color(id.substr(1))
	m.glow = 0.8 if id in GLOW else 0.0
	m.surface = _surface(id) if force_surface < 0.0 else force_surface
	return Color(c.r * dim, c.g * dim, c.b * dim)


## Jenis bahan untuk shader: 2 kayu, 3 logam, 4 kaca, 5 batu, 6 kain.
func _surface(id: String) -> float:
	if id.begins_with("floor"):
		return 8.0
	if id.begins_with("wood") or id in ["counter_top", "cork", "wicker"]:
		return 2.0
	if id.begins_with("iron") or id in ["gold", "c8C87A8", "cCFD6E6"]:
		return 3.0
	if id.begins_with("glass") or id.trim_prefix("c") in POTIONS.values() or id in ["c8FD8FF", "c6FB0F0", "cBFEFFF", "cBFF6FF", "cCDEBFF", "c8ED16A", "eye_white"]:
		return 4.0
	if id in ["wall", "brick", "brick_light", "moon_dark"]:
		return 5.0
	if id in ["straw", "straw_dark", "scarf", "leather"]:
		return 6.0
	return 0.0


func gloss(name: String) -> float:
	if name in ["gold", "shine"]:
		return 0.85
	if name.begins_with("glass"):
		return 0.9
	if name.begins_with("iron") or name in ["c8C87A8", "cCFD6E6"]:
		return 0.55
	if name in ["red", "cork", "cream", "green", "leaf"]:
		return 0.2
	return 0.1


# ---------------------------------------------------------------- bentuk dasar
func E(x: float, y: float, z: float, r, name: String, shine := -1.0) -> void:
	var radii := Vector3.ONE * float(r) if r is float or r is int else V(r[0], r[1], r[2]).abs()
	var c := col(name)
	m.ellipsoid(V(x, y, z), radii, c, gloss(name) if shine < 0.0 else shine, 12 if radii.length() < 0.12 else 20)


## Profil putar [[jari-jari, tinggi]]; sudut tajam tetap tajam, lengkungnya dihaluskan.
func lathe(profile: Array, name: String, sides := 40, at := Vector3.ZERO, shine := -1.0, basis := Basis.IDENTITY) -> void:
	var color := col(name)
	var s := gloss(name) if shine < 0.0 else shine
	var pieces: Array = []
	var current: Array = [Vector2(profile[0][0], profile[0][1])]
	for i in range(1, profile.size()):
		var p := Vector2(profile[i][0], profile[i][1])
		current.append(p)
		if i < profile.size() - 1:
			var next := Vector2(profile[i + 1][0], profile[i + 1][1])
			if absf((p - current[current.size() - 2]).angle_to(next - p)) > 0.75:
				pieces.append(current)
				current = [p]
	pieces.append(current)
	for piece: Array in pieces:
		var first: int = m.verts.size()
		m.lathe(piece, color, s, Vector3.ZERO, 1.0, 2.0, sides, 1 if piece.size() < 3 else 4)
		for k in range(first, m.verts.size()):
			m.verts[k] = at + basis * m.verts[k]
			m.normals[k] = basis * m.normals[k]


func tube(points: Array, radius: float, name, taper := [], sides := 12) -> void:
	var pts: Array = []
	for p in points:
		pts.append(V(p[0], p[1], p[2]))
	var radii: Array = []
	for i in pts.size():
		radii.append(radius * (taper[i] if not taper.is_empty() else 1.0))
	var c := col(name)
	m.tube(pts, radii, c, gloss(name), sides, 1.0, 5)


func torus(x: float, y: float, z: float, major: float, minor: float, name: String, basis := Basis.IDENTITY, seg := 40) -> void:
	var c := col(name)
	m.ring(V(x, y, z), major, minor, c, gloss(name), basis, 1.0, seg)


## Kotak bersudut tumpul; size dan at dalam koordinat z-atas.
func box(size: Array, at: Array, name: String, bevel := 0.04, rz := 0.0) -> void:
	var half := Vector3(size[0], size[2], size[1]) / 2.0
	var b := maxf(0.003, minf(bevel, minf(half.x, minf(half.y, half.z)) * 0.9))
	var inner := half - Vector3.ONE * b
	var centre := V(at[0], at[1], at[2])
	var basis := Basis(Vector3.UP, rz)
	var angles: Array = []
	for q in 4:
		for k in 4:
			angles.append([q * PI / 2.0 + k * PI / 6.0, q])
	var lats: Array = [[-PI / 2.0, -1.0, 0.0]]
	for k in 4:
		lats.append([-PI / 2.0 + k * PI / 6.0, -1.0, 1.0])
	for k in 4:
		lats.append([k * PI / 6.0, 1.0, 1.0])
	lats.append([PI / 2.0, 1.0, 0.0])
	var color := col(name)
	m.grid(lats.size(), angles.size(), func(i: int, j: int):
		var lat: float = lats[i][0]
		var sy: float = lats[i][1]
		var full: float = lats[i][2]  # 0 = titik tengah tutup atas/bawah
		var t: float = angles[j][0]
		var q: int = angles[j][1]
		var sx := 1.0 if q < 2 else -1.0
		var sz := 1.0 if q == 0 or q == 3 else -1.0
		var dir := Vector3(sin(t) * cos(lat), sin(lat), cos(t) * cos(lat))
		var p := Vector3(sx * inner.x, sy * inner.y, sz * inner.z) + dir * b
		if full == 0.0:
			p = Vector3(0, sy * half.y, 0)
		return [centre + basis * p, color], gloss(name))


## Bidang (x, tinggi) ditebalkan dari kedalaman back ke front, tepi depan dimiringkan (bevel).
func prism(loops: Array, back: float, front: float, name: String, bevel := 0.02) -> void:
	var color := col(name)
	color.a = gloss(name)
	var shape: Array = loops[0].duplicate()
	for h in range(1, loops.size()):  # lubang disambung ke garis luar
		var hole: Array = loops[h]
		var best := [0, 0, INF]
		for i in shape.size():
			for j in hole.size():
				var d: float = Vector2(shape[i][0], shape[i][1]).distance_to(Vector2(hole[j][0], hole[j][1]))
				if d < best[2]:
					best = [i, j, d]
		var joined: Array = shape.slice(0, best[0] + 1)
		for k in hole.size() + 1:
			var p: Array = hole[(best[1] + k) % hole.size()]
			joined.append([p[0] + (0.0004 if k == hole.size() else 0.0), p[1]])
		joined.append([shape[best[0]][0] + 0.0004, shape[best[0]][1] + 0.0004])
		joined.append_array(shape.slice(best[0] + 1))
		shape = joined
	var lip := minf(bevel, absf(front - back) * 0.45)
	var face := PackedVector2Array()
	for p in (_inset(shape, lip) if loops.size() == 1 else shape):
		face.append(Vector2(p[0], p[1]))
	var tris := Geometry2D.triangulate_polygon(face)
	if tris.is_empty():
		face.clear()
		for p in shape:
			face.append(Vector2(p[0], p[1]))
		tris = Geometry2D.triangulate_polygon(face)
	var start: int = m.verts.size()
	for p in face:
		_vertex(Vector3(p.x, p.y, front), Vector3(0, 0, 1), color)
	for k in tris:
		m.indices.append(start + k)
	for loop: Array in loops:
		var outer := _wind(loop)
		if loop != loops[0]:
			outer.reverse()
		var inner := _inset(outer, lip)
		for i in outer.size():
			var j := (i + 1) % outer.size()
			var a := Vector2(outer[i][0], outer[i][1])
			var b := Vector2(outer[j][0], outer[j][1])
			var side := (b - a).orthogonal().normalized()
			var n := Vector3(side.x, side.y, 0)
			_quad([Vector3(a.x, a.y, back), Vector3(b.x, b.y, back), Vector3(b.x, b.y, front - lip), Vector3(a.x, a.y, front - lip)], n, color)
			_quad([Vector3(a.x, a.y, front - lip), Vector3(b.x, b.y, front - lip), Vector3(inner[j][0], inner[j][1], front), Vector3(inner[i][0], inner[i][1], front)],
				(n + Vector3(0, 0, 1)).normalized(), color)


func _vertex(at: Vector3, normal: Vector3, color: Color) -> void:
	m.verts.append(at)
	m.normals.append(normal)
	m.colors.append(color)
	m.uvs.append(Vector2(m.surface, m.glow))


func _quad(points: Array, normal: Vector3, color: Color) -> void:
	var start: int = m.verts.size()
	for p: Vector3 in points:
		_vertex(p, normal, color)
	m.indices.append_array([start, start + 2, start + 1, start, start + 3, start + 2])


## Urutan berlawanan jarum jam (luar di kanan arah jalan).
static func _wind(loop: Array) -> Array:
	var area := 0.0
	for i in loop.size():
		var a: Array = loop[i]
		var b: Array = loop[(i + 1) % loop.size()]
		area += a[0] * b[1] - b[0] * a[1]
	var out := loop.duplicate()
	if area < 0.0:
		out.reverse()
	return out


static func _inset(loop: Array, by: float) -> Array:
	var ring := _wind(loop)
	var out: Array = []
	var n := ring.size()
	for i in n:
		var p := Vector2(ring[i][0], ring[i][1])
		var a := (p - Vector2(ring[(i - 1 + n) % n][0], ring[(i - 1 + n) % n][1])).normalized()
		var b := (Vector2(ring[(i + 1) % n][0], ring[(i + 1) % n][1]) - p).normalized()
		var na := Vector2(-a.y, a.x)
		var nb := Vector2(-b.y, b.x)
		var mid := (na + nb).normalized()
		if mid == Vector2.ZERO:
			mid = na
		var q := p + mid * (by / maxf(0.45, mid.dot(na)))
		out.append([q.x, q.y])
	return out


## Bidang tipis menghadap depan: titik [x, tinggi], tebal depth, pada kedalaman y.
func flat(points: Array, name: String, depth := 0.08, y := 0.0, bevel := 0.02) -> void:
	prism([points], -y - depth / 2.0, -y + depth / 2.0, name, bevel)


func gem(at: Array, r: float, h: float, name: String, lean := [0.0, 0.0, 1.0]) -> void:
	var color := col(name)
	color.a = 0.95
	var basis := aim(lean[0], lean[1], lean[2])
	var origin := V(at[0], at[1], at[2])
	var rings := [[0.0, 0.0], [r * 0.75, 0.04], [r, h * 0.62], [0.0, h]]
	for i in 3:
		for k in 6:
			var a0 := TAU * k / 6.0
			var a1 := TAU * (k + 1) / 6.0
			var p := [Vector3(sin(a0) * rings[i][0], rings[i][1], cos(a0) * rings[i][0]), Vector3(sin(a1) * rings[i][0], rings[i][1], cos(a1) * rings[i][0]),
				Vector3(sin(a1) * rings[i + 1][0], rings[i + 1][1], cos(a1) * rings[i + 1][0]), Vector3(sin(a0) * rings[i + 1][0], rings[i + 1][1], cos(a0) * rings[i + 1][0])]
			var n: Vector3 = (p[2] - p[0]).cross(p[1] - p[3]).normalized()
			if n.dot((p[0] + p[2]) / 2.0 - Vector3(0, h / 2.0, 0)) < 0.0:
				n = -n
			var tone := color.lightened(0.18) if k % 2 == 0 else color.darkened(0.06)
			tone.a = 0.95
			_quad([origin + basis * p[0], origin + basis * p[1], origin + basis * p[2], origin + basis * p[3]], basis * n, tone)


func leaf(base: Array, tip: Array, width: float, name: String) -> void:
	var b := Vector2(base[0], base[2])
	var t := Vector2(tip[0], tip[2])
	var d := t - b
	var side := Vector2(d.y, -d.x).normalized()
	var pts: Array = []
	var shape := [[0.0, 0.05], [0.10, 0.45], [0.25, 0.85], [0.42, 1.0], [0.60, 0.88], [0.80, 0.55], [1.0, 0.0]]
	for s in shape:
		var p: Vector2 = b + d * s[0] + side * width * s[1]
		pts.append([p.x, p.y])
	for k in range(shape.size() - 2, -1, -1):
		var p: Vector2 = b + d * shape[k][0] - side * width * shape[k][1]
		pts.append([p.x, p.y])
	var depth: float = -(base[1] + tip[1]) / 2.0
	prism([pts], depth - 0.03, depth + 0.03, name, 0.02)
	var y := -depth - 0.04
	var mid := b + d * 0.5
	var near := b + d * 0.9
	tube([[b.x, y, b.y], [mid.x, y - 0.02, mid.y], [near.x, y, near.y]], 0.020, "leaf", [1.0, 0.7, 0.15], 6)
	for k in [0.3, 0.55]:  # urat daun
		var from: Vector2 = b + d * float(k)
		for s in [-1.0, 1.0]:
			var to: Vector2 = from + d * 0.16 + side * width * 0.6 * float(s)
			tube([[from.x, y, from.y], [to.x, y, to.y]], 0.009, "leaf", [1.0, 0.2], 5)


static func circle(r: float, cx := 0.0, cz := 0.0, n := 28, rz := 0.0) -> Array:
	var out: Array = []
	for i in n:
		out.append([cx + cos(TAU * i / n) * r, cz + sin(TAU * i / n) * (rz if rz > 0.0 else r)])
	return out


static func arc(cx: float, cz: float, rx: float, rz: float, a0: float, a1: float, n := 12) -> Array:
	var out: Array = []
	for i in n + 1:
		var a := deg_to_rad(a0 + (a1 - a0) * i / n)
		out.append([cx + cos(a) * rx, cz + sin(a) * rz])
	return out


static func rrect(w: float, h: float, r: float, cx := 0.0, cz := 0.0, n := 5) -> Array:
	r = minf(r, minf(w / 2.0 - 0.001, h / 2.0 - 0.001))
	var out: Array = []
	var corners := [[1, 1], [-1, 1], [-1, -1], [1, -1]]
	for k in 4:
		var ox: float = cx + corners[k][0] * (w / 2.0 - r)
		var oz: float = cz + corners[k][1] * (h / 2.0 - r)
		for i in n + 1:
			var a := (k + float(i) / n) * PI / 2.0
			out.append([ox + cos(a) * r, oz + sin(a) * r])
	return out


static func star_points(r: float, inner: float, cz: float, n := 5, cx := 0.0) -> Array:
	var out: Array = []
	for i in n * 2:
		var a := PI / 2.0 + i * PI / n
		var k := r if i % 2 == 0 else inner
		out.append([cx + cos(a) * k, cz + sin(a) * k])
	return out


func done(parent: Node3D, node_name: String) -> MeshInstance3D:
	var node := m.commit(parent, node_name)
	m = Bentuk.new()
	return node


# ---------------------------------------------------------------- bahan
func ing_mushroom() -> void:
	lathe([[0, 0.02], [0.14, 0.0], [0.12, 0.45], [0, 0.5]], "cream", 28)
	lathe([[0, 0.98], [0.24, 0.93], [0.46, 0.72], [0.50, 0.55], [0.42, 0.48], [0.16, 0.52], [0, 0.54]], "red", 48)
	for s in [[0.0, -0.22, 0.93, 0.10], [-0.32, -0.30, 0.74, 0.08], [0.33, -0.31, 0.72, 0.085], [0.08, -0.46, 0.62, 0.06]]:
		var c := col("cream")
		m.ellipsoid(V(s[0], s[1], s[2]), Vector3(s[3], s[3] * 0.35, s[3]), c, 0.2, 12, aim(s[0], s[1], 0.4))
	for k in 22:  # bilah di bawah tudung
		var a := TAU * k / 22.0
		tube([[cos(a) * 0.13, sin(a) * 0.13, 0.50], [cos(a) * 0.42, sin(a) * 0.42, 0.49]], 0.010, "gill", [1.0, 0.6], 5)
	lathe([[0, 0], [0.07, 0], [0.06, 0.2], [0, 0.22]], "cream", 16, V(0.34, -0.14, 0))
	lathe([[0, 0.42], [0.14, 0.36], [0.19, 0.24], [0.15, 0.19], [0, 0.22]], "red", 24, V(0.34, -0.14, 0))


func ing_mint() -> void:
	tube([[0, 0, 0], [0.02, 0, 0.22], [0, 0, 0.36]], 0.045, "leaf")
	leaf([0, -0.02, 0.28], [0, -0.05, 1.08], 0.27, "green")
	leaf([-0.02, 0.02, 0.25], [-0.55, 0.02, 0.72], 0.22, "green")
	leaf([0.02, 0.02, 0.25], [0.55, 0.02, 0.72], 0.22, "green")
	for p in [[-0.42, -0.05, 0.95], [0.40, -0.05, 1.0]]:
		gem(p, 0.06, 0.18, "cBFF6FF")


func ing_phoenix() -> void:
	tube([[-0.25, -0.03, 0.02], [-0.10, -0.03, 0.35], [0.12, -0.03, 0.72], [0.36, -0.03, 1.08]], 0.028, "cream", [1.2, 1.0, 0.7, 0.2], 8)
	var rows := [[0.30, 0.30, "red"], [0.46, 0.34, "red"], [0.62, 0.33, "cFF7A3A"], [0.77, 0.28, "cFF7A3A"], [0.91, 0.19, "cFFD04A"]]
	for i in rows.size():
		var z: float = rows[i][0]
		var w: float = rows[i][1]
		var x := -0.10 + (z - 0.30) * 0.62
		for s in [-1.0, 1.0]:
			flat([[x, z - 0.02], [x + s * w * 0.9, z + 0.02], [x + s * w, z + 0.20], [x + s * w * 0.45, z + 0.14], [x + 0.04, z + 0.16]],
				rows[i][2], 0.05, 0.01 * s + i * 0.004, 0.015)
			tube([[x, -0.04, z + 0.05], [x + s * w * 0.85, -0.04, z + 0.14]], 0.008, "cFFD04A", [1.0, 0.2], 5)
	E(0.36, 0, 1.10, [0.07, 0.04, 0.11], "cFFD04A")
	for p in [[-0.45, 0.62], [0.52, 0.48]]:
		E(p[0], -0.03, p[1], 0.045, "cFF7A3A")


func ing_crystal() -> void:
	gem([0, 0, 0.12], 0.24, 0.95, "c8FD8FF")
	gem([-0.22, -0.04, 0.10], 0.15, 0.62, "c6FB0F0", [-0.45, 0, 1])
	gem([0.23, -0.02, 0.10], 0.13, 0.55, "cBFEFFF", [0.5, 0, 1])
	for p in [[-0.2, 0.0], [0.18, -0.05], [0.02, 0.12]]:
		E(p[0], p[1], 0.08, [0.24, 0.20, 0.13], "c8C87A8")


func ing_bone() -> void:
	for s in [-1.0, 1.0]:
		for dz in [-0.12, 0.12]:
			E(s * 0.46, 0, 0.45 + s * 0.20 + dz, 0.145, "cream", 0.3)
	tube([[-0.44, 0, 0.26], [-0.22, 0, 0.36], [0, 0, 0.46], [0.22, 0, 0.56], [0.44, 0, 0.66]], 0.105, "cream", [1.15, 0.9, 0.82, 0.9, 1.15], 20)


func ing_bone_chopped() -> void:
	for p in [[-0.34, 0.16, 0.5], [0.02, 0.42, -0.25], [0.36, 0.18, 0.9]]:
		var dx: float = 0.15 * cos(p[2])
		var dz: float = 0.15 * sin(p[2])
		tube([[p[0] - dx, 0, p[1] - dz], [p[0] + dx, 0, p[1] + dz]], 0.11, "cream", [], 18)
		E(p[0] + dx * 1.55, -0.03, p[1] + dz * 1.55, 0.05, "cE6CFA0")


func ing_slime() -> void:
	lathe([[0, 0.0], [0.46, 0.02], [0.55, 0.16], [0.48, 0.42], [0.30, 0.70], [0.12, 0.88], [0.05, 0.98], [0, 0.99]], "c8ED16A", 48, Vector3.ZERO, 0.9)
	for s in [-1.0, 1.0]:
		E(s * 0.17, -0.46, 0.42, [0.085, 0.05, 0.11], "pupil", 0.9)
		E(s * 0.17 - 0.03, -0.505, 0.47, 0.028, "shine")
	tube([[-0.10, -0.52, 0.25], [0, -0.55, 0.19], [0.10, -0.52, 0.25]], 0.025, "pupil", [0.5, 1.0, 0.5], 8)
	E(-0.24, -0.30, 0.66, [0.07, 0.04, 0.09], "cC6F29A")
	for p in [[0.28, -0.36, 0.22, 0.045], [0.34, -0.26, 0.50, 0.028], [-0.36, -0.36, 0.22, 0.03]]:
		E(p[0], p[1], p[2], p[3], "cC6F29A", 0.9)


func ing_flower() -> void:
	tube([[0.08, 0, 0], [-0.06, 0, 0.26], [0.04, 0, 0.52]], 0.04, "leaf")
	leaf([-0.02, 0, 0.2], [-0.45, 0, 0.42], 0.14, "green")
	for i in 6:
		var a := TAU * i / 6.0
		var x := cos(a)
		var y := sin(a)
		tube([[x * 0.06, y * 0.06, 0.55], [x * 0.28, y * 0.28, 0.72], [x * 0.30, y * 0.30, 1.02]], 0.13,
			"cA77BF3" if i % 2 else "cC39BFF", [0.6, 1.05, 0.12], 14)
	E(0, 0, 0.80, 0.12, "gold")
	for p in [[-0.14, 1.04], [0.02, 1.10], [0.15, 1.02]]:
		tube([[p[0] * 0.3, -0.06, 0.82], [p[0], -0.12, p[1]]], 0.012, "cream", [], 5)
		E(p[0], -0.12, p[1], 0.035, "cFFE066")


func ing_root() -> void:
	tube([[0.04, 0, 1.0], [-0.14, 0, 0.74], [0.14, 0, 0.56], [-0.10, 0, 0.34], [0.06, 0, 0.02]], 0.14, "cF2D05A", [1.0, 0.95, 0.8, 0.55, 0.1], 18)
	tube([[-0.10, 0, 0.72], [-0.40, 0, 0.62], [-0.46, 0, 0.36]], 0.07, "cF2D05A", [1.0, 0.6, 0.05])
	tube([[0.10, 0, 0.55], [0.40, 0, 0.66], [0.50, 0, 0.92]], 0.07, "cF2D05A", [1.0, 0.6, 0.05])
	for p in [[-0.06, 0.82], [0.06, 0.50], [-0.02, 0.30]]:  # kerutan akar
		tube([[p[0] - 0.09, -0.11, p[1]], [p[0], -0.14, p[1] - 0.02], [p[0] + 0.09, -0.11, p[1]]], 0.011, "cCFA24E", [0.3, 1.0, 0.3], 5)
	leaf([0.02, 0, 0.98], [-0.25, 0, 1.22], 0.10, "green")
	leaf([0.04, 0, 0.98], [0.30, 0, 1.18], 0.10, "green")


func ing_dew() -> void:
	leaf([-0.62, -0.02, 0.14], [0.62, -0.05, 0.30], 0.30, "green")
	lathe([[0, 0.16], [0.24, 0.22], [0.30, 0.42], [0.22, 0.62], [0.08, 0.82], [0, 0.98]], "cCDEBFF", 40, V(0, -0.10, 0), 0.95)
	E(-0.10, -0.36, 0.52, [0.07, 0.04, 0.11], "shine")
	for p in [[-0.38, 0.36, 0.11], [0.38, 0.42, 0.085]]:
		E(p[0], -0.12, p[1], p[2], "cCDEBFF", 0.95)


func ing_scale() -> void:
	var outline := [[-0.46, 0.80], [-0.24, 1.00], [0, 1.06], [0.24, 1.00], [0.46, 0.80], [0.40, 0.42], [0.20, 0.16], [0, 0.04], [-0.20, 0.16], [-0.40, 0.42]]
	flat(outline, "gold", 0.14, 0.04, 0.035)
	var inner: Array = []
	for p in outline:
		inner.append([p[0] * 0.80, 0.08 + p[1] * 0.84])
	flat(inner, "c3FAF8F", 0.14, -0.04, 0.035)
	for k in [-0.18, 0.0, 0.18]:
		tube([[k * 0.3, -0.13, 0.18], [k, -0.14, 0.55], [k * 1.25, -0.13, 0.86]], 0.022, "c7FE0C0", [0.2, 1.0, 0.4], 6)


# ---------------------------------------------------------------- botol
func potion(key: String) -> void:
	var index: int = POTIONS.keys().find(key)
	var color := "c" + str(POTIONS[key])
	var shape: Array = SHAPES[index % SHAPES.size()]
	var top: float = shape[-1][1]
	lathe(shape, color, 44, Vector3.ZERO, 0.95)
	torus(0, 0, top, 0.125, 0.035, "gold")
	lathe([[0, top], [0.09, top], [0.115, top + 0.15], [0, top + 0.16]], "cork", 24)
	var width := 0.0
	for p in shape:
		if p[1] > 0.1 and p[1] < 0.5:
			width = maxf(width, p[0])
	if width == 0.0:
		width = 0.34
	var y := -width - 0.01
	E(0, y + 0.04, 0.30, [0.17, 0.05, 0.17], "cream")
	match 4 if key == "r05" else index % 4:
		4:  # pegas dengan panah ke atas
			tube([[-0.08, y - 0.02, 0.19], [0.08, y - 0.02, 0.22], [-0.08, y - 0.02, 0.26], [0.08, y - 0.02, 0.30]], 0.013, "night", [], 6)
			flat([[0, 0.44], [0.09, 0.34], [-0.09, 0.34]], "red", 0.03, y - 0.015, 0.006)
		0:
			flat([[0, 0.42], [0.10, 0.30], [0, 0.18], [-0.10, 0.30]], "gold", 0.03, y - 0.015, 0.008)
		1:
			for p in [[-0.05, 0.34], [0.05, 0.34], [0.0, 0.26]]:
				E(p[0], y - 0.012, p[1], 0.05, "red")
		2:
			flat(star_points(0.13, 0.045, 0.30, 4), "gold", 0.03, y - 0.015, 0.005)
		_:
			leaf([-0.08, y - 0.01, 0.22], [0.08, y - 0.01, 0.40], 0.06, "green")
	E(-width * 0.62, -width * 0.62, top * 0.52, [0.035, 0.03, 0.13], "shine")


# ---------------------------------------------------------------- perabot dan ikon upgrade
func crate() -> void:
	box([1.30, 1.10, 0.12], [0, 0, 0.06], "wood_dark", 0.03)
	for s in [-1.0, 1.0]:
		box([1.34, 0.12, 0.30], [0, s * 0.55, 0.19], "wood", 0.04)
		box([0.12, 1.02, 0.30], [s * 0.61, 0, 0.19], "wood", 0.04)
		box([1.10, 0.015, 0.012], [0, s * 0.615, 0.19], "wood_dark", 0.004)
		for t in [-1.0, 1.0]:
			box([0.16, 0.16, 0.40], [s * 0.61, t * 0.55, 0.22], "wood_light", 0.04)
			E(s * 0.61, t * 0.63, 0.32, 0.028, "iron")


func board() -> void:
	box([1.5, 1.2, 0.16], [0, 0, 0.08], "wood_light", 0.07)
	torus(0.92, 0, 0.08, 0.17, 0.06, "wood_light")
	for p in [[-0.2, 0.15, 0.3, 0.5], [0.15, -0.2, -0.2, 0.4], [0.1, 0.3, 0.1, 0.25]]:
		box([p[3], 0.025, 0.012], [p[0], p[1], 0.162], "wood", 0.003, p[2])
	for k in 5:
		box([1.36, 0.008, 0.006], [0, -0.44 + k * 0.22, 0.161], "wood", 0.002)


func bin() -> void:
	lathe([[0, 0], [0.42, 0.01], [0.50, 0.90], [0.44, 0.92], [0.38, 0.86], [0, 0.30]], "wood", 32)
	for k in 16:
		var a := TAU * k / 16.0
		tube([[cos(a) * 0.425, sin(a) * 0.425, 0.03], [cos(a) * 0.50, sin(a) * 0.50, 0.88]], 0.010, "wood_dark", [], 5)
	for p in [[0.18, 0.445], [0.66, 0.485]]:
		torus(0, 0, p[0], p[1], 0.04, "c8C87A8")
	torus(0, 0, 0.91, 0.485, 0.045, "iron_dark")
	flat([[-0.07, 0.58], [0.07, 0.58], [0.07, 0.44], [0.16, 0.44], [0, 0.28], [-0.16, 0.44], [-0.07, 0.44]], "cream", 0.05, -0.52, 0.008)


func book() -> void:
	box([1.0, 0.30, 1.20], [0, 0, 0.62], "c8A5CD0", 0.06)
	box([0.90, 0.24, 1.08], [0.07, 0, 0.62], "cream", 0.02)
	box([1.0, 0.07, 1.20], [0, -0.17, 0.62], "c8A5CD0", 0.03)
	box([0.14, 0.09, 1.22], [-0.45, -0.17, 0.62], "c6C44AE", 0.03)
	var pts := arc(0.05, 0.66, 0.22, 0.22, 70, 290) + arc(0.125, 0.66, 0.16, 0.16, 255, 105, 8)
	flat(pts, "gold", 0.05, -0.22, 0.01)
	for x in [-0.33, 0.43]:
		for z in [0.12, 1.12]:
			E(x, -0.21, z, 0.055, "gold")


func up_knife() -> void:
	flat([[-0.08, 0.42], [0.14, 0.40], [0.20, 0.90], [0.12, 1.20], [-0.08, 0.95]], "cCFD6E6", 0.07)
	box([0.42, 0.18, 0.11], [0.02, 0, 0.38], "gold", 0.035)
	tube([[0.01, 0, 0.34], [-0.02, 0, 0.02]], 0.09, "wood_dark")
	for z in [0.12, 0.24]:
		torus(-0.005, 0, z, 0.092, 0.012, "gold")
	E(-0.02, 0, 0.02, 0.10, "gold")


func up_broom() -> void:
	tube([[0.45, 0, 1.20], [-0.02, 0, 0.55]], 0.055, "wood")
	for i in 24:
		var x := -0.52 + i * 0.030
		var y := (i % 3 - 1) * 0.07
		tube([[-0.05, y * 0.6, 0.54], [x * 0.9, y, 0.04 + 0.03 * (i % 2)]], 0.028, "straw" if i % 2 else "straw_dark", [1.0, 0.35], 6)
	torus(-0.07, 0, 0.50, 0.11, 0.05, "c8A5CD0", turn(0, deg_to_rad(36), 0))


func up_chair() -> void:
	box([0.82, 0.70, 0.16], [0, 0, 0.45], "wood", 0.05)
	E(0, -0.02, 0.56, [0.36, 0.30, 0.11], "red")
	for s in [-1.0, 1.0]:
		for t in [-1.0, 1.0]:
			tube([[s * 0.34, t * 0.27, 0], [s * 0.34, t * 0.27, 0.44]], 0.06, "wood_dark")
		tube([[s * 0.34, 0.30, 0.5], [s * 0.34, 0.32, 1.22]], 0.065, "wood_dark")
		E(s * 0.34, 0.32, 1.26, 0.09, "gold")
	E(0, 0.29, 0.92, [0.31, 0.10, 0.26], "red")
	E(0, 0.18, 0.92, [0.07, 0.04, 0.07], "gold")


func up_register() -> void:
	box([1.10, 0.75, 0.45], [0, 0, 0.24], "cE4586E", 0.10)
	box([0.95, 0.45, 0.34], [0, 0.14, 0.62], "cE4586E", 0.09)
	box([0.60, 0.05, 0.20], [0, -0.10, 0.66], "c2B2857", 0.02)
	for i in 4:
		for j in 2:
			E(-0.30 + i * 0.20, -0.39, 0.16 + j * 0.16, [0.065, 0.05, 0.055], "cream")
	for p in [[0.34, 0.86], [0.46, 0.96]]:
		lathe([[0, -0.04], [0.17, -0.035], [0.17, 0.035], [0, 0.04]], "gold", 28, V(p[0], 0, p[1]), -1.0, aim(0.2, -1, 0.1))


func _plus(x: float, z: float) -> void:
	box([0.34, 0.14, 0.12], [x, -0.62, z], "c8ED16A", 0.035)
	box([0.12, 0.14, 0.34], [x, -0.62, z], "c8ED16A", 0.035)


func _pot_small() -> void:
	lathe([[0, 0.12], [0.36, 0.20], [0.48, 0.45], [0.44, 0.68], [0.36, 0.76], [0, 0.72]], "iron", 40)
	torus(0, 0, 0.77, 0.38, 0.065, "gold")
	E(0, 0, 0.77, [0.33, 0.33, 0.06], "c5AD1C8")
	for k in 3:
		var a := TAU * k / 3.0 + 1.57
		E(0.30 * cos(a), 0.30 * sin(a), 0.12, 0.11, "iron_dark")


func up_cauldron() -> void:
	_pot_small()
	_plus(0.45, 0.30)


func up_pot_guard() -> void:
	_pot_small()
	flat([[0.18, 0.62], [0.68, 0.62], [0.64, 0.28], [0.43, 0.06], [0.22, 0.28]], "gold", 0.09, -0.54)
	flat([[0.25, 0.56], [0.61, 0.56], [0.58, 0.31], [0.43, 0.15], [0.28, 0.31]], "c6E8CE4", 0.09, -0.59)


func up_fire() -> void:
	for s in [-1.0, 1.0]:
		tube([[-0.55, s * 0.18, 0.10 + 0.05 * s], [0.55, -s * 0.18, 0.10 + 0.05 * s]], 0.11, "wood")
	for f in [[0.0, 1.10, 0.30, "cFF7A2E", 0.0], [-0.28, 0.75, 0.20, "cFF9A3C", 0.0], [0.28, 0.80, 0.20, "cFF9A3C", 0.0], [0.0, 0.66, 0.20, "cFFD84A", -0.22]]:
		lathe([[0, 0.14], [f[2] * 0.8, 0.22], [f[2], 0.40], [f[2] * 0.6, 0.66], [0, f[1]]], f[3], 24, V(f[0], f[4], 0))


func up_book() -> void:
	book()
	_plus(0.45, 0.25)


func coin() -> void:
	lathe([[0, -0.07], [0.44, -0.06], [0.48, 0], [0.44, 0.06], [0, 0.07]], "gold", 40, V(0, 0, 0.5), -1.0, aim(0, -1, 0))
	torus(0, -0.066, 0.5, 0.39, 0.022, "gold", turn(PI / 2.0, 0, 0))
	flat([[0, 0.74], [0.07, 0.57], [0.24, 0.5], [0.07, 0.43], [0, 0.26], [-0.07, 0.43], [-0.24, 0.5], [-0.07, 0.57]], "cFFE59A", 0.06, -0.08, 0.008)


func heart() -> void:
	var outline: Array = []
	for i in 40:
		var t := TAU * i / 40.0
		outline.append([0.031 * 16.0 * pow(sin(t), 3), 0.52 + 0.031 * (13.0 * cos(t) - 5.0 * cos(2 * t) - 2.0 * cos(3 * t) - cos(4 * t))])
	prism([outline], -0.10, 0.12, "red", 0.07)
	E(-0.22, -0.13, 0.66, [0.07, 0.03, 0.09], "shine")


func star() -> void:
	flat(star_points(0.5, 0.21, 0.5), "gold", 0.18, 0, 0.05)


# ---------------------------------------------------------------- kuali
func cauldron(root: Node3D) -> void:
	lathe([[0, 0.34], [0.42, 0.37], [0.74, 0.52], [0.93, 0.80], [0.95, 1.08], [0.84, 1.36], [0.70, 1.52], [0.72, 1.62],
		[0.66, 1.64], [0.60, 1.56], [0.66, 1.34], [0, 1.30]], "iron", 72, Vector3.ZERO, 0.6)
	torus(0, 0, 1.62, 0.74, 0.11, "gold", Basis.IDENTITY, 72)
	torus(0, 0, 0.98, 0.952, 0.05, "iron_dark", Basis.IDENTITY, 72)
	for i in 14:
		var a := TAU * i / 14.0 + 0.22
		E(0.99 * cos(a), 0.99 * sin(a), 0.98, 0.055, "gold")
	for k in 3:
		var a := TAU * k / 3.0 + PI / 2.0
		var x := cos(a)
		var y := sin(a)
		tube([[x * 0.56, y * 0.56, 0.56], [x * 0.80, y * 0.80, 0.32], [x * 0.78, y * 0.78, 0.08]], 0.19, "iron_dark", [1.0, 0.58, 0.68], 16)
	for s in [-1.0, 1.0]:
		E(s * 0.90, 0, 1.30, [0.10, 0.17, 0.12], "iron_dark")
		torus(s * 1.01, 0, 1.15, 0.17, 0.038, "gold", turn(0, deg_to_rad(90 + s * 16), 0))
	flat(arc(0, 0.76, 0.20, 0.20, 70, 290) + arc(0.075, 0.76, 0.145, 0.145, 255, 105, 8), "gold", 0.07, -0.985, 0.012)
	done(root, "Pot")
	for k in 3:
		var a := deg_to_rad(20 + 60 * k)
		var x := cos(a) * 0.95
		var y := sin(a) * 0.95
		var z := 0.11 + 0.05 * k
		tube([[-x, -y, z], [x, y, z]], 0.115, "wood_dark" if k % 2 else "wood", [], 16)
		for s in [-1.0, 1.0]:
			var c := col("cork")
			m.ellipsoid(V(x * s * 1.085, y * s * 1.085, z), Vector3(0.022, 0.095, 0.095), c, 0.1, 14, Basis(Vector3.UP, a))
			torus(x * s * 1.10, y * s * 1.10, z, 0.048, 0.008, "wood_light", Basis(Vector3.UP, a) * Basis(Vector3(0, 0, 1), PI / 2.0))
	done(root, "Logs")


func ladle() -> void:
	tube([[0, 0, 0], [0.06, 0, 0.6], [0.22, 0, 1.15], [0.36, 0, 1.22]], 0.055, "wood")
	E(0, 0, -0.02, [0.17, 0.17, 0.10], "wood_dark")
	E(0.37, 0, 1.225, 0.08, "gold")


func mushroom() -> void:
	ing_mushroom()


# ---------------------------------------------------------------- toko dan meja
func _bottle(x: float, y: float, z: float, kind: int, liquid: String, s: float) -> void:
	var profile: Array = [[[0, 0], [0.20, 0.01], [0.25, 0.14], [0.22, 0.30], [0.09, 0.40], [0.08, 0.52], [0, 0.52]],
		[[0, 0], [0.17, 0.01], [0.18, 0.40], [0.14, 0.48], [0.07, 0.52], [0.07, 0.62], [0, 0.62]],
		[[0, 0], [0.12, 0.01], [0.27, 0.10], [0.20, 0.24], [0.08, 0.34], [0.07, 0.48], [0, 0.48]]][kind]
	var top: float = profile[-1][1]
	var scaled: Array = []
	for p in profile:
		scaled.append([p[0] * s, p[1] * s])
	lathe(scaled, liquid, 20, V(x, y, z), 0.9)
	lathe([[0, 0], [0.09 * s, 0], [0.10 * s, 0.10 * s], [0, 0.11 * s]], "cork", 14, V(x, y, z + top * s))
	torus(x, y, z + (top - 0.03) * s, 0.085 * s, 0.016 * s, "gold", Basis.IDENTITY, 16)


func shop(root: Node3D) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	box([16, 0.3, 9], [0, 3.45, 3.0], "wall", 0.02)
	for row in 16:
		var x := -8.0 + (row % 2) * 0.45
		while x < 8.0:
			var w := rng.randf_range(0.8, 1.05)
			if rng.randf() < 0.55 and not (x > -1.9 and x < 1.9 and row * 0.42 - 0.2 > 1.6 and row * 0.42 - 0.2 < 5.0):
				box([w - 0.09, 0.14, 0.33], [x + w / 2.0, 3.28, -0.2 + row * 0.42], ["brick", "brick", "brick_light"][rng.randi() % 3], 0.05)
			x += w
	for a in [[1.60, -3.20, "wood_dark", 0.20], [1.38, -3.06, "night", 0.06]]:
		var r: float = a[0]
		var pts: Array = [[-r, 1.7], [r, 1.7]] + arc(0, 3.5, r, r, 0, 180, 24)
		prism([pts], a[1] - a[3] / 2.0, a[1] + a[3] / 2.0, a[2], 0.03)
	E(0.62, 2.99, 3.85, [0.40, 0.05, 0.40], "moon")
	for p in [[0.50, 3.95, 0.09], [0.74, 3.74, 0.06], [0.60, 3.66, 0.04]]:
		E(p[0], 2.95, p[1], [p[2], 0.02, p[2]], "moon_dark")
	for p in [[-0.9, 4.2], [-0.4, 3.6], [-1.1, 3.0], [0.1, 4.5], [1.0, 2.8], [-0.2, 2.5], [-0.7, 4.6], [0.9, 4.45]]:
		E(p[0], 2.98, p[1], [0.028, 0.02, 0.028], "moon")
	box([0.12, 0.12, 3.3], [0, 2.96, 3.3], "wood", 0.03)
	box([2.8, 0.12, 0.12], [0, 2.95, 3.25], "wood", 0.03)
	box([3.5, 0.55, 0.20], [0, 3.02, 1.64], "wood", 0.06)
	var liquids := ["glass_green", "glass_red", "glass_blue", "glass_purple", "glass_gold"]
	for side in [-1.0, 1.0]:
		for z in [2.35, 3.75]:
			box([3.0, 0.62, 0.14], [side * 4.1, 2.98, z], "wood", 0.04)
			box([3.0, 0.02, 0.035], [side * 4.1, 2.66, z - 0.02], "wood_light", 0.008)
			for bx in [-1.25, 1.25]:
				tube([[side * 4.1 + bx, 3.25, z - 0.55], [side * 4.1 + bx, 2.82, z - 0.08]], 0.07, "wood_dark", [], 8)
			var x := -1.15
			while x < 1.2:
				_bottle(side * 4.1 + x, 2.92, z + 0.07, rng.randi() % 3, liquids[rng.randi() % 5], rng.randf_range(0.9, 1.25))
				x += rng.randf_range(0.50, 0.66)
	for x in [-5.6, -2.5, 2.5, 5.6]:
		tube([[x, 3.0, 6.0], [x, 3.0, 5.0]], 0.02, "leather", [], 6)
		for i in 11:
			var a := rng.randf_range(-0.5, 0.5)
			tube([[x, 3.0, 5.0], [x + a * 0.6, 2.96, 4.5], [x + a, 2.95, 4.2 - rng.randf_range(0.0, 0.2)]], 0.045,
				"leaf" if i % 2 else "green", [0.4, 1.0, 0.05], 6)
		torus(x, 3.0, 5.0, 0.07, 0.035, "scarf", Basis.IDENTITY, 20)
	for i in 14:
		box([1.12, 8, 0.2], [-7.3 + i * 1.13, 0.2, -1.25], "floor" if i % 2 else "floor_light", 0.03)
	done(root, "Room")
	box([15, 1.25, 0.22], [0, 0, 0.62], "counter_top", 0.07)
	box([15, 0.9, 1.6], [0, 0.05, -0.30], "wood_dark", 0.04)
	for i in 9:
		var x := -6.8 + i * 1.7
		box([1.45, 0.10, 1.05], [x, -0.43, -0.20], "wood", 0.07)
		box([1.05, 0.08, 0.68], [x, -0.49, -0.20], "wood_light", 0.05)
		E(x, -0.55, -0.20, [0.11, 0.05, 0.11], "gold")
	box([15, 0.10, 0.09], [0, -0.62, 0.55], "gold", 0.03)
	done(root, "Counter")
	tube([[0, 0, 0], [0, 0, -1.0]], 0.018, "iron_dark", [], 6)
	lathe([[0, -0.96], [0.14, -1.0], [0.30, -1.14], [0.24, -1.17], [0, -1.14]], "iron", 32)
	lathe([[0, -1.14], [0.19, -1.16], [0.23, -1.35], [0.19, -1.54], [0, -1.56]], "lamp", 32)
	lathe([[0, -1.54], [0.21, -1.53], [0.16, -1.66], [0, -1.70]], "iron", 32)
	for i in 4:
		var a := TAU * i / 4.0 + 0.78
		tube([[0.19 * cos(a), 0.19 * sin(a), -1.14], [0.245 * cos(a), 0.245 * sin(a), -1.35], [0.19 * cos(a), 0.19 * sin(a), -1.55]], 0.018, "iron", [], 6)
	done(root, "Lantern")


func bench() -> void:
	for i in range(-1, 9):
		var y := 0.55 - i * 0.80
		box([17, 0.78, 0.30], [0, y, -0.15], "floor" if i % 2 else "floor_light", 0.05)
		for k in 5:  # sambungan papan
			box([0.02, 0.74, 0.008], [-6.4 + k * 3.2 + (i % 3) * 0.9, y, 0.002], "wood_dark", 0.003)
	box([17, 1.0, 0.20], [0, 1.60, 0.90], "counter_top", 0.07)
	box([17, 0.70, 0.90], [0, 1.70, 0.38], "wood_dark", 0.04)
	for i in 11:
		var x := -7.5 + i * 1.5
		box([1.30, 0.09, 0.62], [x, 1.32, 0.42], "wood", 0.06)
		box([1.00, 0.04, 0.38], [x, 1.27, 0.42], "wood_light", 0.03)
		E(x, 1.23, 0.42, [0.09, 0.05, 0.09], "gold")
	box([17, 0.09, 0.08], [0, 1.09, 0.84], "gold", 0.028)


# ---------------------------------------------------------------- potongan UI (1 satuan = 100 px)
func _tone(tint: String, light: float) -> String:
	var c := col(tint)
	return "c" + (c.lightened(light) if light > 0.0 else c.darkened(-light)).to_html(false)


## Muka tombol: emas polos untuk aksi utama, abu-abu untuk yang terkunci, sisanya kayu.
func _face(loop: Array, back: float, front: float, tint: String, bevel: float) -> void:
	force_surface = {"cffc02e": 0.0, "c54466e": 0.0}.get(tint, 2.0)
	prism([loop], back, front, tint, bevel)
	force_surface = -1.0


## Papan bersudut cekung.
static func _plaque(w: float, h: float, r: float) -> Array:
	var out: Array = []
	var corners := [[1, 1], [-1, 1], [-1, -1], [1, -1]]
	for k in 4:
		out += arc(corners[k][0] * w / 2.0, corners[k][1] * h / 2.0, r, r, 270 + 90 * k, 180 + 90 * k, 6)
	return out


## Papan berukir berbingkai emas dengan permata di sudut.
func ui_button(tint: String) -> void:
	for x in [-0.93, 0.93]:
		for z in [-0.43, 0.43]:
			E(x, 0.05, z, [0.125, 0.05, 0.125], INK)
			E(x, -0.03, z, [0.085, 0.07, 0.085], "gold")
	force_surface = 0.0
	prism([_plaque(2.02, 1.02, 0.17)], -0.16, -0.03, INK, 0.03)
	prism([_plaque(1.94, 0.94, 0.18)], -0.06, 0.07, "gold", 0.045)
	prism([_plaque(1.77, 0.77, 0.17)], 0.03, 0.074, INK, 0.006)
	_face(_plaque(1.71, 0.71, 0.17), 0.04, 0.10, tint, 0.022)


## Medali bundar: cincin emas, empat mutiara, muka kayu atau emas.
func ui_round(tint: String) -> void:
	force_surface = 0.0
	prism([circle(0.50, 0, -0.02, 40)], -0.16, -0.04, INK, 0.03)
	prism([circle(0.475, 0, 0, 40)], -0.07, 0.07, "gold", 0.045)
	prism([circle(0.385, 0, 0, 40)], 0.03, 0.074, INK, 0.005)
	_face(circle(0.362, 0, 0, 40), 0.04, 0.09, tint, 0.02)
	prism([arc(0, 0, 0.325, 0.325, 35, 145, 12) + arc(0, 0.03, 0.27, 0.235, 145, 35, 12)], 0.07, 0.094, _tone(tint, 0.22), 0.002)
	for a in [45, 135, 225, 315]:
		E(cos(deg_to_rad(a)) * 0.43, -0.075, sin(deg_to_rad(a)) * 0.43, [0.032, 0.025, 0.032], "cream")


## Tempat ikon: cekungan polos.
func ui_pad(tint: String) -> void:
	prism([rrect(1.00, 1.00, 0.24)], -0.04, 0.02, _tone(tint, -0.30), 0.01)
	prism([rrect(0.93, 0.93, 0.21, 0, -0.02)], 0.0, 0.03, tint, 0.008)


## Papan besar: bingkai kayu dengan lembar perkamen.
func ui_paper(_tint: String) -> void:
	prism([rrect(4.00, 3.00, 0.30, 0, -0.03)], -0.16, -0.05, INK, 0.03)
	prism([rrect(3.94, 2.94, 0.28)], -0.07, 0.07, "wood", 0.05)
	prism([rrect(3.70, 2.70, 0.18)], 0.03, 0.078, "wood_dark", 0.01)
	prism([rrect(3.63, 2.63, 0.15, 0, -0.01)], 0.05, 0.088, "cF2D9A4", 0.008)
	prism([rrect(3.50, 2.50, 0.11, 0, -0.01)], 0.06, 0.094, "cFFF1CF", 0.004)
	for x in [-1.86, 1.86]:
		for z in [-1.36, 1.36]:
			E(x, -0.09, z, [0.075, 0.045, 0.075], "gold")


## Pita judul dengan ekor terlipat.
func ui_ribbon(tint: String) -> void:
	for s in [-1.0, 1.0]:
		prism([[[s * 2.06, -0.47], [s * 1.30, -0.47], [s * 1.30, 0.29], [s * 2.06, 0.29], [s * 1.86, -0.09]]], -0.16, -0.10, INK, 0.01)
		prism([[[s * 1.98, -0.42], [s * 1.30, -0.42], [s * 1.30, 0.24], [s * 1.98, 0.24], [s * 1.80, -0.09]]], -0.12, -0.05, _tone(tint, -0.28), 0.015)
		prism([[[s * 1.62, -0.42], [s * 1.62, -0.28], [s * 1.36, -0.28]]], -0.06, -0.02, _tone(tint, -0.55), 0.005)
	prism([rrect(3.32, 0.80, 0.09, 0, 0.07)], -0.06, 0.02, INK, 0.02)
	prism([rrect(3.24, 0.72, 0.07, 0, 0.07)], 0.0, 0.09, tint, 0.03)
	for z in [-0.215, 0.355]:
		prism([rrect(3.16, 0.035, 0.017, 0, z)], 0.07, 0.105, "gold", 0.008)


func ui_pill(tint: String) -> void:
	prism([rrect(2.00, 0.56, 0.28, 0, -0.01)], -0.10, -0.03, INK, 0.02)
	prism([rrect(1.95, 0.51, 0.255)], -0.05, 0.05, "gold", 0.03)
	prism([rrect(1.86, 0.42, 0.21)], 0.02, 0.058, tint, 0.008)


## Balon pesanan pelanggan. Ekornya di tengah, jadi ukurannya tidak direnggangkan.
func ui_bubble(_tint: String) -> void:
	prism([[[-0.17, -0.24], [0.17, -0.24], [0.0, -0.49]]], -0.09, 0.0, INK, 0.01)
	prism([rrect(2.40, 0.62, 0.22)], -0.10, -0.02, INK, 0.02)
	prism([rrect(2.32, 0.54, 0.19)], -0.04, 0.05, "cFFF6DF", 0.03)
	prism([[[-0.11, -0.22], [0.11, -0.22], [0.0, -0.41]]], -0.04, 0.035, "cFFF6DF", 0.01)


func ui_dot(tint: String) -> void:
	prism([circle(0.15)], -0.05, 0.0, INK, 0.02)
	prism([circle(0.11)], -0.02, 0.05, tint, 0.03)





func ui_panel(tint: String) -> void:
	prism([rrect(2.40, 1.30, 0.24, 0, -0.02)], -0.12, -0.04, INK, 0.03)
	prism([rrect(2.34, 1.24, 0.22)], -0.06, 0.05, "gold", 0.03)
	prism([rrect(2.25, 1.15, 0.18)], 0.02, 0.056, _tone(tint, -0.25), 0.006)
	prism([rrect(2.19, 1.08, 0.15, 0, -0.01)], 0.03, 0.064, tint, 0.006)


func ui_bar_back(_tint: String) -> void:
	prism([rrect(2.00, 0.24, 0.12)], -0.08, 0.0, INK, 0.02)
	prism([rrect(1.90, 0.15, 0.075)], -0.01, 0.02, "c4A3A8C", 0.006)


func ui_bar_fill(tint: String) -> void:
	var base := col(tint)
	prism([rrect(1.80, 0.14, 0.07)], 0.02, 0.07, tint, 0.02)
	prism([rrect(1.68, 0.032, 0.016, 0, 0.032)], 0.065, 0.078, "c" + base.lightened(0.28).to_html(false), 0.005)


# ---------------------------------------------------------------- ikon
func ico_pause() -> void:
	for x in [-0.21, 0.21]:
		prism([rrect(0.26, 0.92, 0.11, x, 0.5)], 0.0, 0.16, "cream", 0.05)


func ico_play() -> void:
	prism([[[-0.34, 0.06], [0.46, 0.5], [-0.34, 0.94]]], 0.0, 0.18, "cream", 0.06)


func ico_star() -> void:
	prism([star_points(0.56, 0.28, 0.48)], -0.02, 0.12, "gold", 0.05)
	prism([star_points(0.34, 0.17, 0.48)], 0.10, 0.19, "lamp", 0.035)


func ico_star_empty() -> void:
	prism([star_points(0.56, 0.28, 0.48)], -0.02, 0.10, "cC4B4F4", 0.045)
	prism([star_points(0.36, 0.18, 0.48)], 0.08, 0.12, "c6B57C4", 0.015)


func ico_lock() -> void:
	tube([[-0.22, -0.04, 0.55], [-0.22, -0.04, 0.82], [0, -0.04, 0.96], [0.22, -0.04, 0.82], [0.22, -0.04, 0.55]], 0.075, "c8C87A8")
	prism([rrect(0.72, 0.58, 0.12, 0, 0.29)], -0.04, 0.16, "gold", 0.05)
	prism([circle(0.085, 0, 0.34)], 0.14, 0.175, "wood_dark", 0.01)
	prism([[[-0.035, 0.14], [0.035, 0.14], [0.055, 0.32], [-0.055, 0.32]]], 0.14, 0.175, "wood_dark", 0.008)


func ico_back() -> void:
	prism([[[-0.52, 0.5], [-0.06, 0.94], [-0.06, 0.66], [0.48, 0.66], [0.48, 0.34], [-0.06, 0.34], [-0.06, 0.06]]], 0.0, 0.16, "cream", 0.05)


func ico_plus() -> void:
	prism([[[-0.12, 0.06], [0.12, 0.06], [0.12, 0.38], [0.44, 0.38], [0.44, 0.62], [0.12, 0.62], [0.12, 0.94], [-0.12, 0.94],
		[-0.12, 0.62], [-0.44, 0.62], [-0.44, 0.38], [-0.12, 0.38]]], 0.0, 0.16, "cream", 0.04)


func ico_minus() -> void:
	prism([rrect(0.88, 0.24, 0.05, 0, 0.5)], 0.0, 0.16, "cream", 0.04)


func ico_check() -> void:
	prism([[[-0.46, 0.46], [-0.28, 0.64], [-0.10, 0.44], [0.32, 0.92], [0.50, 0.75], [-0.09, 0.10]]], 0.0, 0.16, "cFFF6DC", 0.04)


func ico_cross() -> void:
	var pts: Array = []
	for k in 4:  # tanda tambah diputar 45 derajat
		var a := k * PI / 2.0
		for p in [[0.12, 0.12], [0.12, 0.52], [-0.12, 0.52]]:
			var q := Vector2(p[0], p[1]).rotated(a + PI / 4.0)
			pts.append([q.x, 0.5 + q.y])
	prism([pts], 0.0, 0.16, "cream", 0.04)


func ico_skip() -> void:
	for x in [-0.46, 0.02]:
		prism([[[x, 0.10], [x + 0.46, 0.5], [x, 0.90]]], 0.0, 0.16, "cream", 0.05)


## Kuali kecil dengan sendok pengaduk.
func ico_stir() -> void:
	_pot_small()
	tube([[-0.02, -0.12, 0.74], [0.16, -0.12, 1.02], [0.36, -0.12, 1.30]], 0.06, "wood_light")
	E(0.38, -0.12, 1.33, 0.085, "gold")


## Kuali miring yang menumpahkan isinya.
func ico_empty() -> void:
	_pot_small()
	var tilt := Basis(Vector3(0, 0, 1), deg_to_rad(68))
	for k in m.verts.size():
		m.verts[k] = tilt * (m.verts[k] - Vector3(0, 0.45, 0)) + Vector3(0.18, 0.80, 0)
		m.normals[k] = tilt * m.normals[k]
	_teardrop(0.40, 0.13, "c5AF0E0", 0.0, V(-0.36, -0.1, 0.22), 16)
	_teardrop(0.26, 0.09, "c5AF0E0", 0.0, V(-0.18, -0.1, 0.02), 14)


## Api besar: tiga lidah.
func ico_fire_big() -> void:
	fx_flame()
	for s in [-1.0, 1.0]:
		var first: int = m.verts.size()
		_teardrop(0.68, 0.20, "cFF9A2E", 0.10 * s, V(0.30 * s, -0.05, 0.0), 18)
		for k in range(first, m.uvs.size()):
			m.uvs[k] = Vector2(0, 0.85)


func ico_globe() -> void:
	E(0, 0, 0.5, 0.42, "c3FA8FF", 0.7)
	for p in [[-0.18, 0.64, 0.17, 0.12], [0.16, 0.42, 0.14, 0.19], [-0.16, 0.30, 0.11, 0.08]]:
		E(p[0], -0.30, p[1], [p[2], 0.10, p[3]], "green")
	torus(0, 0, 0.5, 0.47, 0.035, "gold", turn(PI / 2.0, 0, 0.5))


func ico_hammer() -> void:
	tube([[-0.34, 0.0, 0.04], [0.14, 0.0, 0.62]], 0.085, "wood_light")
	var head := turn(0, deg_to_rad(40), 0)
	var first: int = m.verts.size()
	box([0.74, 0.26, 0.30], [0, 0, 0], "c8C87A8", 0.06)
	for k in range(first, m.verts.size()):
		m.verts[k] = head * m.verts[k] + Vector3(0.18, 0.70, 0.0)
		m.normals[k] = head * m.normals[k]


func ico_replay() -> void:
	var ring: Array = []
	for i in 19:
		var a := deg_to_rad(60.0 - 290.0 * i / 18.0)
		ring.append([cos(a) * 0.36, -0.06, 0.48 + sin(a) * 0.36])
	tube(ring, 0.085, "cream")
	prism([[[0.02, 0.60], [0.02, 1.02], [0.44, 0.76]]], -0.02, 0.15, "cream", 0.03)


func ico_map() -> void:
	tube([[-0.28, 0, 0.0], [-0.28, 0, 1.0]], 0.06, "cream")
	prism([[[-0.24, 0.94], [0.46, 0.72], [-0.24, 0.46]]], -0.03, 0.09, "red", 0.03)
	E(-0.28, 0, 1.02, 0.09, "gold")


func ico_fire() -> void:
	fx_flame()


func ico_gear() -> void:
	var teeth: Array = []
	for i in 32:
		var a := TAU * (i + 0.5) / 32.0
		var r := 0.50 if i % 4 < 2 else 0.38
		teeth.append([cos(a) * r, 0.5 + sin(a) * r])
	prism([teeth, circle(0.15, 0, 0.5, 16)], 0.0, 0.16, "gold", 0.03)


func ico_angry() -> void:
	prism([circle(0.48, 0, 0.5)], 0.0, 0.14, "red", 0.06)
	for s in [-1.0, 1.0]:
		tube([[s * 0.30, -0.17, 0.76], [s * 0.08, -0.17, 0.62]], 0.045, "pupil", [], 8)
		E(s * 0.17, -0.15, 0.54, [0.06, 0.04, 0.07], "pupil")
	tube([[-0.20, -0.16, 0.24], [0, -0.17, 0.35], [0.20, -0.16, 0.24]], 0.04, "pupil", [], 8)


func ico_hourglass() -> void:
	lathe([[0, 0.10], [0.26, 0.12], [0.24, 0.24], [0.06, 0.48], [0.06, 0.52], [0.24, 0.76], [0.26, 0.88], [0, 0.90]], "glass_blue", 28)
	lathe([[0, 0.13], [0.20, 0.15], [0.15, 0.24], [0, 0.34]], "gold", 20, V(0, -0.09, 0))
	for z in [0.0, 0.89]:
		lathe([[0, 0], [0.34, 0], [0.34, 0.11], [0, 0.11]], "wood", 28, V(0, 0, z))


# ---------------------------------------------------------------- logo
static func _letter_loops(ch: String) -> Array:  # [lebar, lingkar luar, lubang...]
	match ch:
		"P":
			return [0.94, [[0.0, 0.0], [0.36, -0.02], [0.36, 0.46]] + arc(0.48, 0.93, 0.46, 0.47, -90, 90, 14) + [[-0.03, 1.40]],
				[[0.33, 0.79]] + arc(0.47, 0.95, 0.15, 0.16, -90, 90, 8) + [[0.33, 1.11]]]
		"T":
			return [1.04, [[0.33, 0.0], [0.71, 0.0], [0.69, 1.02], [1.06, 0.99], [1.03, 1.41], [0.01, 1.39], [-0.02, 0.99], [0.35, 1.02]]]
		"I":
			return [0.40, [[0.01, 0.0], [0.39, -0.02], [0.42, 1.40], [-0.02, 1.39]]]
		"O":
			return [1.10, arc(0.55, 0.70, 0.56, 0.72, 0, 352.5, 28), arc(0.55, 0.70, 0.18, 0.32, 0, 337.5, 18)]
		"N":
			return [1.06, [[0.0, 0.0], [0.33, 0.0], [0.34, 0.80], [0.70, -0.02], [1.06, 0.0], [1.08, 1.40], [0.74, 1.41], [0.72, 0.60], [0.37, 1.41], [-0.02, 1.39]]]
		"A":
			return [1.20, [[-0.02, 0.0], [0.36, -0.01], [0.43, 0.27], [0.77, 0.27], [0.84, -0.01], [1.22, 0.0], [0.81, 1.41], [0.39, 1.39]],
				[[0.51, 0.58], [0.60, 0.92], [0.69, 0.58]]]
		_:
			return [0.98, arc(0.56, 0.70, 0.58, 0.72, 42, 318, 24) + arc(0.58, 0.70, 0.21, 0.31, 310, 50, 16)]


func _letter(ch: String, x: float, z: float, tilt: float, face: String, side: String) -> void:
	var data := _letter_loops(ch)
	var cx: float = data[0] / 2.0
	var place := func(loop: Array, dx: float, dz: float, grow: float) -> Array:
		var out: Array = []
		for p in loop:
			var u: float = (p[0] - cx) * grow
			var v: float = (p[1] - 0.70) * grow
			out.append([x + cx + u * cos(tilt) - v * sin(tilt) + dx, z + 0.70 + u * sin(tilt) + v * cos(tilt) + dz])
		return out
	var loops: Array = data.slice(1)
	for k in 8:  # garis tepi gelap rata di sekeliling huruf
		var a := TAU * k / 8.0
		prism(loops.map(func(l): return place.call(l, cos(a) * 0.085 + 0.02, sin(a) * 0.085 - 0.03, 1.0)), -0.24, -0.06, "c1C0C30", 0.02)
	prism(loops.map(func(l): return place.call(l, 0.0, 0.0, 1.0)), -0.04, 0.20, side, 0.045)
	prism(loops.map(func(l): return place.call(l, 0.0, 0.012, 0.93)), 0.18, 0.245, face, 0.03)


func _flask(x: float, z: float) -> void:
	lathe([[0, 0.02], [0.34, 0.06], [0.55, 0.30], [0.58, 0.56], [0.48, 0.84], [0.24, 1.00], [0.19, 1.08], [0.19, 1.30], [0, 1.30]], "glass_green", 44, V(x, 0, z))
	lathe([[0, 1.24], [0.26, 1.24], [0.28, 1.36], [0.21, 1.40], [0, 1.40]], "gold", 28, V(x, 0, z))
	lathe([[0, 1.38], [0.16, 1.38], [0.19, 1.62], [0, 1.63]], "cork", 20, V(x, 0, z))
	prism([circle(0.30, x, z + 0.50, 28, 0.27)], 0.50, 0.60, "cream", 0.03)
	prism([star_points(0.17, 0.075, z + 0.50, 5, x)], 0.58, 0.64, "gold", 0.012)
	for p in [[-0.30, 0.86, 0.085], [-0.40, 0.66, 0.045]]:
		E(x + p[0], -0.50, z + p[1], [p[2], 0.05, p[2] * 1.4], "shine")


func logo() -> void:
	var words := [["P", "O", "T", "I", "O", "N"], ["P", "A", "N", "I", "C"]]  # huruf utuh; botol jadi pemisah kata
	var x := 0.0
	var spots: Array = []
	for wi in 2:
		for i in words[wi].size():
			var ch: String = words[wi][i]
			spots.append([wi, i, ch, x])
			x += _letter_loops(ch)[0] + 0.14
		x += 1.34
	var total := x - 1.34 - 0.14
	for n in spots.size():
		var s: Array = spots[n]
		var px: float = s[3] - total / 2.0
		var bounce := 0.09 * sin(n * 1.9)
		if s[0] == 1 and s[1] == 0:
			_flask(px - 0.74, 0.12)
		_letter(s[2], px, 0.16 + bounce, 0.075 * sin(n * 2.7 + 0.6), "lamp" if s[0] == 0 else "glass_red", "gold" if s[0] == 0 else "red")
	for sp in [[-total / 2.0 - 0.34, 1.52, 0.22], [total / 2.0 + 0.30, 0.36, 0.17], [total / 2.0 + 0.44, 1.44, 0.12], [0.20, 1.76, 0.11]]:
		prism([star_points(sp[2], sp[2] * 0.34, sp[1], 4, sp[0])], 0.0, 0.10, "lamp", 0.02)


# ---------------------------------------------------------------- efek (warna "tint" diberikan lewat remap)
func _teardrop(h: float, r: float, name: String, bend: float, at: Vector3, sides := 24) -> void:
	var first: int = m.verts.size()
	lathe([[0, 0], [r * 0.72, h * 0.06], [r, h * 0.22], [r * 0.82, h * 0.42], [r * 0.46, h * 0.66], [r * 0.18, h * 0.86], [0, h]], name, sides, at, 0.3)
	for k in range(first, m.verts.size()):
		var u := maxf(0.0, (m.verts[k].y - at.y) / h)
		m.verts[k].x += bend * u * u + sin(u * 5.0) * r * 0.14 * u


func fx_flame() -> void:
	var glow := func(name: String, h: float, r: float, bend: float, at: Vector3):
		var first: int = m.verts.size()
		_teardrop(h, r, name, bend, at)
		for k in range(first, m.uvs.size()):
			m.uvs[k] = Vector2(0, 0.85)
	glow.call("cFF7A2E", 1.0, 0.30, 0.14, Vector3.ZERO)
	glow.call("cFFC23C", 0.66, 0.21, 0.07, V(0, -0.14, 0.02))
	glow.call("cFFF1BC", 0.36, 0.12, 0.02, V(0, -0.25, 0.03))


func fx_bubble() -> void:
	E(0, 0, 0, 0.5, "tint", 0.9)
	E(-0.19, -0.42, 0.19, [0.13, 0.07, 0.15], "shine")
	E(0.18, -0.44, -0.20, [0.055, 0.04, 0.055], "shine")


func fx_smoke() -> void:
	for p in [[0.0, 0.0, 0.0, 0.34], [0.30, 0.0, -0.06, 0.24], [-0.31, 0.0, -0.05, 0.23], [0.10, 0.0, 0.26, 0.25], [-0.15, 0.0, 0.21, 0.21], [0.04, -0.14, -0.14, 0.24]]:
		E(p[0], p[1], p[2], p[3], "tint", 0.05)


func fx_drop() -> void:
	_teardrop(1.0, 0.36, "tint", 0.0, V(0, 0, -0.4), 20)
	E(-0.13, -0.30, -0.14, [0.07, 0.05, 0.11], "shine")


func fx_confetti() -> void:
	var color := col("tint")
	m.grid(15, 2, func(i: int, j: int):
		var u := i / 14.0
		var a := u * TAU * 1.15
		var s := -1.0 if j == 0 else 1.0
		return [V((u - 0.5) * 1.3, sin(a) * 0.20 + s * 0.16, cos(a) * 0.14 + s * 0.14), color], 0.4, false)


func fx_liquid() -> void:
	var first: int = m.verts.size()
	lathe([[0, 0.0], [0.12, 0.012], [0.26, 0.022], [0.42, 0.012], [0.55, 0.03], [0.63, 0.055], [0.645, 0.02], [0.645, -0.04], [0, -0.04]], "tint", 56, Vector3.ZERO, 0.8)
	for k in range(first, m.verts.size()):
		var p := m.verts[k]
		var r := Vector2(p.x, p.z).length()
		if p.y > -0.03 and r < 0.64:
			m.verts[k].y += 0.022 * sin(atan2(-p.z, p.x) * 3.0 + r * 11.0) * minf(1.0, r * 2.2) * minf(1.0, (0.64 - r) * 8.0)
	var light := "c" + col("tint").lightened(0.35).to_html(false)
	var spiral: Array = []
	var taper: Array = []
	for i in 25:
		var r := 0.06 + 0.40 * i / 24.0
		spiral.append([r * cos(i * 0.42), r * sin(i * 0.42), 0.035])
		taper.append(sin(PI * (i + 1) / 27.0))
	tube(spiral, 0.028, light, taper, 6)
	for b in [[0.30, -0.22, 0.075], [-0.36, 0.10, 0.055], [-0.12, -0.40, 0.042]]:
		E(b[0], b[1], 0.02, [b[2], b[2], b[2] * 0.7], light, 0.9)


func fx_flag() -> void:
	prism([[[-0.21, 0.0], [0.21, 0.0], [0.02, -0.56]]], -0.02, 0.025, "tint", 0.012)
	var dark := "c" + col("tint").darkened(0.3).to_html(false)
	prism([rrect(0.46, 0.08, 0.035, 0, 0.0)], -0.035, 0.045, dark, 0.012)
	var light := "c" + col("tint").lightened(0.35).to_html(false)
	prism([star_points(0.085, 0.038, -0.19)], 0.02, 0.045, light, 0.006)


# ---------------------------------------------------------------- pintu masuk
static func make(id: String, colors := {}, shade := 1.0) -> Node3D:
	var maker = load("res://scenes3d/benda.gd").new()
	maker.remap = colors
	maker.dim = shade
	var root := Node3D.new()
	root.name = id
	if id in ["cauldron", "shop"]:
		maker.call(id, root)
		return root
	if id.begins_with("potion_"):
		maker.potion(id.trim_prefix("potion_"))
	elif id.begins_with("ui_"):
		maker.call(id, str(colors.get("tint", "c3B3157")))
	else:
		maker.call(id)
	maker.done(root, "Body")
	return root
