"""Ikon tombol, ikon UI, botol ramuan, dan logo judul bergaya lencana fantasi. Jalankan:
blender --background --factory-startup --python ikon3d.py -- <folder_keluaran> [nama ...]
Muka menghadap -y; ikon sekitar 1 x 1 dengan pusat di z = 0,5.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bahan3d as B
from bahan3d import add, V, grad, radial, orb, sparkle, shard, blade
from pelanggan3d import (PAINT, WOOD, METAL, GLASS, STONE, CLOTH, rgb, mix, make, ell, lathe, tube, torus, prism, RX, RY, RZ)

TAU = math.tau
GOLD = "FFC532"
DARK = "25103F"


# ---------------------------------------------------------------- bentuk datar
def arc(cx, cz, rx, rz, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * k / n)))
            for k in range(n + 1)]


def circle(r, x=0.0, z=0.5, n=40):
    return [(x + r * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for k in range(n)]


def rrect(w, h, r, x=0.0, z=0.5):
    out = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        out += arc(x + cx, z + cz, r, r, a, a + 90, 5)
    return out


def stars(r, inner, x=0.0, z=0.5, points=5):
    return [(x + math.cos(math.pi / 2 + i * math.pi / points) * (r if i % 2 == 0 else inner),
             z + math.sin(math.pi / 2 + i * math.pi / points) * (r if i % 2 == 0 else inner)) for i in range(points * 2)]


def area(p):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) / 2


def offset(poly, d):
    """Lebarkan poligon sejauh d (sudut runcing dibatasi)."""
    p = [Vector(v) for v in poly]
    p = [v for i, v in enumerate(p) if (v - p[i - 1]).length > 1e-4]
    sign = 1.0 if area([tuple(v) for v in p]) > 0 else -1.0
    out = []
    for i, v in enumerate(p):
        e0 = (v - p[i - 1]).normalized()
        e1 = (p[(i + 1) % len(p)] - v).normalized()
        n0 = Vector((e0.y, -e0.x)) * sign
        n1 = Vector((e1.y, -e1.x)) * sign
        m = n0 + n1
        m = n0 if m.length < 1e-5 else m.normalized()
        out.append(tuple(v + m * (d / max(0.45, m.dot(n0)))))
    return out


def solid(loops, y, thick, color, kind=PAINT, gloss=0.3, bevel=0.02, glow=0.0, shade=0.12):
    """Lempeng timbul dari satu atau beberapa lingkar (lingkar berikutnya = lubang)."""
    bm = bmesh.new()
    edges = []
    for loop in loops:
        vs = [bm.verts.new((x, y + thick / 2, z)) for x, z in loop]
        edges += [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:] + vs[:1])]
    faces = [f for f in bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True, use_dissolve=False)["geom"] if isinstance(f, bmesh.types.BMFace)]
    r = bmesh.ops.extrude_face_region(bm, geom=faces)
    bmesh.ops.translate(bm, vec=(0, -thick, 0), verts=[v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.dissolve_limit(bm, angle_limit=0.02, verts=bm.verts, edges=bm.edges)
    o = make(bm, smooth=False)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments, m.limit_method, m.use_clamp_overlap = bevel, 3, "ANGLE", True
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=m.name)
    return add(o, color, kind, gloss, glow, shade)


def emblem(loops, lo, hi, rim=GOLD, kind=PAINT, z0=None, z1=None, glow=0.0, border=0.042, back=0.082, y=0.0):
    """Lencana tiga lapis: alas gelap, bingkai emas, muka bergradasi."""
    zs = [p[1] for p in loops[0]]
    z0, z1 = min(zs) if z0 is None else z0, max(zs) if z1 is None else z1
    grow = lambda d: [offset(l, d if i == 0 else -d) for i, l in enumerate(loops)]
    solid(grow(back), y + 0.045, 0.11, DARK, PAINT, 0.1, 0.03, 0.0, 0.0)
    solid(grow(border), y - 0.01, 0.12, rim, METAL, 0.9, 0.025)
    solid(loops, y - 0.075, 0.09, grad(lo, hi, z0, z1), kind, 0.6, 0.032, glow, 0.0)


def gleam(x, z, y=-0.135, rx=0.05, rz=0.022, tilt=-0.6):
    add(ell(V(x, y, z), (rx, 0.012, rz), 3, RY(tilt)), "FFFFFF", GLASS, 0.9, 0.55, 0.0)


def gem(x, z, r, color, y=-0.14, ring=True):
    add(ell(V(x, y, z), (r, r * 0.6, r), 2), color, GLASS, 0.95, 0.35, 0.0)
    if ring:
        add(torus(V(x, y + 0.012, z), r * 1.12, r * 0.22, RX(math.pi / 2), 1.0, 32), GOLD, METAL, 0.95)
    orb(V(x - r * 0.3, y - r * 0.6, z + r * 0.35), r * 0.22, "FFFFFF", 0.9)


def cream(loops, **kw):
    emblem(loops, "FFD9A0", "FFFBEA", **kw)


# ---------------------------------------------------------------- tombol
def ico_pause():
    for x in (-0.23, 0.23):
        cream([rrect(0.27, 0.86, 0.12, x)])
        gleam(x - 0.05, 0.82, rx=0.03, rz=0.06, tilt=0.0)


def ico_play():
    cream([[(-0.30, 0.04), (0.50, 0.50), (-0.30, 0.96)]])
    gleam(-0.17, 0.72, rx=0.035, rz=0.09, tilt=0.0)


def ico_back():
    cream([[(-0.54, 0.5), (-0.04, 0.96), (-0.04, 0.68), (0.34, 0.68), (0.50, 0.60), (0.50, 0.40), (0.34, 0.32), (-0.04, 0.32), (-0.04, 0.04)]])
    gleam(-0.28, 0.66, rx=0.09, rz=0.025, tilt=-0.75)


def ico_plus():
    cream([[(-0.14, 0.06), (0.14, 0.06), (0.14, 0.36), (0.44, 0.36), (0.44, 0.64), (0.14, 0.64), (0.14, 0.94), (-0.14, 0.94),
            (-0.14, 0.64), (-0.44, 0.64), (-0.44, 0.36), (-0.14, 0.36)]])
    gleam(-0.05, 0.84, rx=0.03, rz=0.06, tilt=0.0)


def ico_minus():
    cream([rrect(0.90, 0.28, 0.11)])
    gleam(-0.28, 0.56, rx=0.09, rz=0.025, tilt=0.0)


def ico_check():
    emblem([[(-0.50, 0.48), (-0.29, 0.68), (-0.10, 0.48), (0.32, 0.95), (0.53, 0.76), (-0.09, 0.08)]], "2FB24A", "B6FF7A")
    gleam(0.30, 0.82, rx=0.10, rz=0.028, tilt=-0.85)


def ico_cross():
    pts = []
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        for p in ((0.14, 0.14), (0.14, 0.54), (-0.14, 0.54)):
            q = Matrix.Rotation(a, 2) @ Vector(p)
            pts.append((q.x, 0.5 + q.y))
    emblem([pts], "D11F4A", "FF7A6E")
    gleam(-0.24, 0.76, rx=0.09, rz=0.028, tilt=0.75)


def ico_skip():
    for x in (-0.46, 0.04):
        cream([[(x, 0.10), (x + 0.44, 0.50), (x, 0.90)]])
        gleam(x + 0.09, 0.70, rx=0.025, rz=0.06, tilt=0.0)


def pot(liquid=True):
    add(lathe([[0, 0.12], [0.32, 0.16], [0.47, 0.34], [0.49, 0.52], [0.40, 0.70], [0.36, 0.74], [0, 0.70]], 48), grad("2E1F78", "8A70F0", 0.12, 0.72), METAL, 0.7)
    add(torus(V(0, 0, 0.76), 0.385, 0.070, None, 1.0, 48), GOLD, METAL, 0.95)
    add(torus(V(0, 0, 0.42), 0.485, 0.022, None, 1.0, 48), GOLD, METAL, 0.9)
    if liquid:
        add(ell(V(0, 0, 0.77), (0.33, 0.33, 0.05), 4), "3FF0D0", GLASS, 0.9, 0.55, 0.0)
        for p, r in (((-0.14, -0.14, 0.84), 0.075), ((0.06, -0.20, 0.82), 0.05), ((-0.02, -0.05, 0.93), 0.045)):
            orb(V(*p), r, "B8FFF0", 0.5)
    for k in range(3):
        a = TAU * k / 3 + 1.57
        add(ell(V(0.31 * math.cos(a), 0.31 * math.sin(a), 0.12), (0.11, 0.11, 0.10), 3), GOLD, METAL, 0.85)
    gem(0.0, 0.44, 0.085, "FF4A7A", y=-0.485)


def ico_stir():
    pot()
    add(tube([V(-0.04, -0.14, 0.74), V(0.18, -0.16, 1.03), V(0.40, -0.16, 1.30)], [0.045, 0.062, 0.07], 14, 1.0, 8), grad("8A4A1E", "D89048", 0.7, 1.3), WOOD, 0.3)
    add(ell(V(0.43, -0.16, 1.34), 0.095, 3), GOLD, METAL, 0.95)
    sparkle(V(-0.26, -0.40, 1.00), 0.10, "D8FFF6")


def drop(c, r, h, color, glow=0.25):
    c = Vector(c)
    add(lathe([[0, 0], [r * 0.7, h * 0.08], [r, h * 0.28], [r * 0.7, h * 0.55], [r * 0.25, h * 0.85], [0, h]], 20, at=(c.x, c.y, 0)), color, GLASS, 0.95, glow, 0.0)
    for v in B.parts[-1].data.vertices:
        v.co.z += c.z
    orb(c + V(-r * 0.4, -r * 0.85, h * 0.32), r * 0.22, "FFFFFF")


def ico_empty():
    start = len(B.parts)
    pot(False)
    tilt = Matrix.Translation((0.16, 0, 0.72)) @ RY(math.radians(-68)).to_4x4() @ Matrix.Translation((0, 0, -0.45))
    for o in B.parts[start:]:
        o.data.transform(tilt)
    drop((-0.38, -0.20, 0.22), 0.15, 0.40, "4AF0E0")
    drop((-0.14, -0.25, 0.00), 0.10, 0.28, "4AF0E0")
    drop((-0.54, -0.20, 0.02), 0.07, 0.20, "4AF0E0")


def flame(x, z, s, y=0.0):
    def tongue(sc, color_lo, color_hi, dy, glow):
        o = lathe([[0, 0], [0.22, 0.05], [0.33, 0.24], [0.27, 0.46], [0.15, 0.68], [0.06, 0.86], [0, 1.0]], 40, depth=0.55)
        for v in o.data.vertices:
            u = v.co.z
            v.co = V(v.co.x * sc * s + math.sin(u * 4.6) * 0.075 * u * s, v.co.y * sc * s + dy, v.co.z * sc * s)
            v.co += V(x, y, z)
        add(o, grad(color_lo, color_hi, z, z + sc * s), PAINT, 0.3, glow, 0.0)
    tongue(1.0, "D81E2A", "FF7A1E", 0.0, 0.45)
    tongue(0.72, "FF6A12", "FFC21E", -0.14 * s, 0.6)
    tongue(0.45, "FFD83C", "FFFBD0", -0.24 * s, 0.9)


def ico_fire():
    flame(0.0, 0.0, 1.0)
    sparkle(V(0.34, -0.2, 0.80), 0.09, "FFE07A")


def ico_fire_big():
    flame(-0.30, 0.04, 0.70, 0.05)
    flame(0.30, 0.04, 0.70, 0.05)
    flame(0.0, 0.0, 1.10)
    for p, r in (((-0.44, -0.2, 0.86), 0.08), ((0.46, -0.2, 0.92), 0.065), ((-0.2, -0.2, 1.08), 0.05)):
        sparkle(V(*p), r, "FFE07A")


def ico_globe():
    add(ell(V(0, 0, 0.5), 0.43, 5), grad("1450C8", "62D0FF", 0.07, 0.93), GLASS, 0.9)

    def land(lon, lat, w, h):
        d = V(math.sin(lon) * math.cos(lat), -math.cos(lon) * math.cos(lat), math.sin(lat))
        rot = d.to_track_quat("-Y", "Z").to_matrix()
        add(ell(V(0, 0, 0.5) + d * 0.405, (w, 0.045, h), 3, rot), "58D860", PAINT, 0.3)
    land(-0.55, 0.45, 0.17, 0.12)
    land(-0.35, 0.22, 0.09, 0.10)
    land(0.35, -0.10, 0.13, 0.19)
    land(0.60, 0.55, 0.12, 0.08)
    land(-0.65, -0.45, 0.09, 0.07)
    add(torus(V(0, 0, 0.5), 0.50, 0.034, RY(0.38) @ RX(0.30), 1.0, 64), GOLD, METAL, 0.95)
    gem(-0.45, 0.70, 0.065, "FF4A7A", y=-0.12)
    gleam(-0.20, 0.72, y=-0.40, rx=0.09, rz=0.035)


def ico_hammer():
    d = V(0.60, 0, 0.72).normalized()
    a, b = V(-0.42, 0, 0.02), V(0.10, 0, 0.66)
    add(tube([a, a.lerp(b, 0.5), b], [0.085, 0.075, 0.085], 16, 1.0, 6), grad("7A3E18", "E09A50", 0.0, 0.7), WOOD, 0.3)
    add(ell(a, 0.11, 3), GOLD, METAL, 0.95)
    rot = d.to_track_quat("Z", "Y").to_matrix()
    for f in (0.20, 0.34):
        add(torus(a.lerp(b, f), 0.088, 0.020, rot, 1.0, 28), "8A2A50", CLOTH, 0.1)
    head = V(0.17, 0, 0.74)
    turn = Matrix.Translation(head) @ RY(math.radians(50)).to_4x4()
    for o_loops, color, kind, th, yy in (([rrect(0.80, 0.38, 0.07, 0, 0)], grad("6A6AA0", "E4E8FF", -0.19, 0.19), METAL, 0.30, 0.0),):
        solid(o_loops, yy, th, color, kind, 0.85, 0.055)
        B.parts[-1].data.transform(turn)
    for sx in (-0.26, 0.26):
        solid([rrect(0.085, 0.43, 0.02, sx, 0)], 0.0, 0.35, GOLD, METAL, 0.95, 0.02)
        B.parts[-1].data.transform(turn)
    gem(head.x, head.z, 0.085, "3FE0D0", y=-0.17)
    sparkle(V(-0.34, -0.2, 0.90), 0.11)


def ico_replay():
    outer = arc(0, 0.48, 0.47, 0.47, 62, -236, 40)
    inner = arc(0, 0.48, 0.24, 0.24, -236, 62, 40)
    cream([outer + inner])
    cream([[(0.02, 0.62), (0.02, 1.12), (0.47, 0.83)]], y=-0.03)
    gleam(-0.30, 0.66, rx=0.08, rz=0.025, tilt=-1.0)


def ico_map():
    xs = (-0.52, -0.175, 0.175, 0.52)
    top = (0.82, 0.98, 0.82, 0.98)
    solid([offset([(xs[0], 0.04), (xs[1], 0.20), (xs[2], 0.04), (xs[3], 0.20), (xs[3], top[3]), (xs[2], top[2]), (xs[1], top[1]), (xs[0], top[0])], 0.07)],
          0.05, 0.10, DARK, PAINT, 0.1, 0.02)
    for i in range(3):
        lo = (0.04, 0.20, 0.04, 0.20)
        solid([[(xs[i], lo[i]), (xs[i + 1], lo[i + 1]), (xs[i + 1], top[i + 1]), (xs[i], top[i])]], -0.03, 0.10,
              "FFF0C8" if i != 1 else "E8C888", PAINT, 0.2, 0.018)
    path = [V(-0.38, -0.10, 0.26), V(-0.24, -0.10, 0.44), V(-0.05, -0.10, 0.40), V(0.06, -0.10, 0.58), V(0.22, -0.10, 0.54)]
    add(tube(path, 0.022, 8, 1.0, 5), "D8402A")
    solid([[(-0.45, 0.58), (-0.34, 0.76), (-0.23, 0.58)]], -0.09, 0.03, "4FBF6A", PAINT, 0.2, 0.008)
    pin = (0.30, 0.66)
    add(lathe([[0, 0], [0.07, 0.10], [0.15, 0.24], [0.17, 0.34], [0.12, 0.45], [0, 0.49]], 28, at=(pin[0], -0.17, 0), depth=0.7), grad("C01840", "FF6A6A", 0.0, 0.49), PAINT, 0.7)
    for v in B.parts[-1].data.vertices:
        v.co.z += pin[1] - 0.06
    orb(V(pin[0], -0.30, pin[1] + 0.26), 0.065, "FFFFFF", 0.5)


def ico_gear():
    teeth = []
    for k in range(8):
        for da, r in ((-15, 0.37), (-10, 0.52), (10, 0.52), (15, 0.37)):
            a = math.radians(k * 45 + da + 22.5)
            teeth.append((math.cos(a) * r, 0.5 + math.sin(a) * r))
    emblem([teeth], "E08A10", "FFE46A", rim="FFE08A", border=0.028, back=0.07)
    solid([circle(0.21)], -0.12, 0.05, DARK, PAINT, 0.2, 0.012)
    gem(0.0, 0.5, 0.125, "3FD0F0", y=-0.15)


def ico_lock():
    shackle = [V(-0.23, 0, 0.45), V(-0.23, 0, 0.78), V(-0.14, 0, 0.93), V(0, 0, 0.98), V(0.14, 0, 0.93), V(0.23, 0, 0.78), V(0.23, 0, 0.45)]
    add(tube(shackle, 0.085, 16, 1.0, 8), grad("7A78B0", "F0F2FF", 0.45, 1.0), METAL, 0.9)
    emblem([rrect(0.78, 0.62, 0.15, 0, 0.29)], "E08A10", "FFE46A", rim="FFF0A8", border=0.025, back=0.065)
    solid([circle(0.095, 0, 0.35, 24)], -0.135, 0.04, DARK, PAINT, 0.2, 0.012)
    solid([[(-0.038, 0.12), (0.038, 0.12), (0.062, 0.34), (-0.062, 0.34)]], -0.132, 0.035, DARK, PAINT, 0.2, 0.008)
    for x in (-0.30, 0.30):
        for z in (0.07, 0.51):
            orb(V(x, -0.135, z), 0.032, "FFF6C8", 0.2)


def ico_star():
    emblem([stars(0.56, 0.29)], "FF9A10", "FFE83C", rim="FFF2A0", kind=PAINT, glow=0.2, border=0.035, back=0.08)
    solid([stars(0.30, 0.155)], -0.135, 0.05, grad("FFD83C", "FFFCD8", 0.2, 0.8), PAINT, 0.6, 0.02, 0.45)
    gleam(-0.13, 0.72, y=-0.17, rx=0.07, rz=0.028, tilt=-1.0)


def ico_star_empty():
    emblem([stars(0.56, 0.29)], "5A46A8", "8C74D8", rim="C8B8FF", border=0.035, back=0.08)
    solid([stars(0.32, 0.165)], -0.11, 0.04, "3A2670", PAINT, 0.2, 0.012)


def ico_angry():
    emblem([circle(0.48)], "C8142E", "FF6A4A", rim=GOLD, border=0.03, back=0.07)
    for s in (-1, 1):
        add(tube([V(s * 0.33, -0.19, 0.80), V(s * 0.19, -0.21, 0.73), V(s * 0.06, -0.19, 0.62)], [0.028, 0.055, 0.035], 10), "3A0A1E")
        add(ell(V(s * 0.17, -0.14, 0.56), (0.085, 0.045, 0.082), 3), "FFFFFF", GLASS, 0.8)
        add(ell(V(s * 0.15, -0.18, 0.545), (0.044, 0.022, 0.050), 3), "2A0A18", GLASS, 0.9)
    add(tube([V(-0.22, -0.14, 0.22), V(-0.10, -0.17, 0.33), V(0.10, -0.17, 0.33), V(0.22, -0.14, 0.22)], [0.025, 0.045, 0.045, 0.025], 10, 1.0, 6), "3A0A1E")
    for x, z, a in ((0.36, 0.92, 0), (0.45, 0.83, 1), (0.30, 0.84, 2)):
        add(tube([V(x - 0.05, -0.20, z - 0.04 * (a - 1)), V(x, -0.21, z + 0.035), V(x + 0.05, -0.20, z + 0.04 * (a - 1))], 0.018, 6), "FFE05A", PAINT, 0.4, 0.5)


def ico_hourglass():
    add(lathe([[0, 0.12], [0.27, 0.14], [0.27, 0.27], [0.07, 0.47], [0.07, 0.53], [0.27, 0.73], [0.27, 0.86], [0, 0.88]], 40), grad("58B8FF", "E8FAFF", 0.12, 0.88), GLASS, 0.95)
    add(lathe([[0, 0.13], [0.245, 0.15], [0.20, 0.24], [0.06, 0.35], [0, 0.37]], 32, at=(0, -0.055, 0)), grad("E89A10", "FFE46A", 0.13, 0.37), PAINT, 0.4, 0.3)
    add(lathe([[0, 0.55], [0.05, 0.56], [0.19, 0.71], [0, 0.73]], 32, at=(0, -0.085, 0)), "FFD24A", PAINT, 0.4, 0.3)
    add(tube([V(0, -0.11, 0.54), V(0, -0.11, 0.36)], 0.018, 8), "FFD24A", PAINT, 0.4, 0.4)
    for z in (0.0, 0.88):
        add(lathe([[0, 0], [0.36, 0.0], [0.38, 0.06], [0.36, 0.12], [0, 0.12]], 40), grad("6A2E14", "B86A2E", z, z + 0.12), WOOD, 0.4)
        for r, zz in ((0.375, z + 0.06),):
            add(torus(V(0, 0, zz), r, 0.022, None, 1.0, 48), GOLD, METAL, 0.95)
    for x, y in ((-0.30, -0.10), (0.30, -0.10), (0.0, 0.30)):
        add(tube([V(x, y, 0.10), V(x, y, 0.90)], 0.035, 12), GOLD, METAL, 0.95)
    gem(0.0, 0.94, 0.06, "FF4A7A", y=-0.37)
    gleam(-0.14, 0.76, y=-0.26, rx=0.025, rz=0.07, tilt=0.5)


def bin():
    """Tong kayu bersimpai emas dengan panah buang."""
    add(lathe([[0, 0.0], [0.38, 0.01], [0.49, 0.24], [0.52, 0.50], [0.47, 0.78], [0.41, 0.92], [0.36, 0.90], [0, 0.84]], 56, fold=0.012, folds=18),
        grad("6A2E10", "C87A34", 0.0, 0.9), WOOD, 0.35)
    for k in range(18):
        a = TAU * (k + 0.5) / 18
        add(tube([V(math.cos(a) * r, math.sin(a) * r, z) for r, z in ((0.385, 0.02), (0.495, 0.25), (0.525, 0.50), (0.475, 0.78), (0.415, 0.91))],
                 0.008, 5, 1.0, 5), "4A1C08", WOOD, 0.1)
    for r, z in ((0.455, 0.14), (0.515, 0.34), (0.505, 0.68), (0.425, 0.89)):
        add(torus(V(0, 0, z), r, 0.036, None, 1.0, 56), GOLD, METAL, 0.95)
    arrow = [(-0.09, 0.70), (0.09, 0.70), (0.09, 0.48), (0.21, 0.48), (0.0, 0.24), (-0.21, 0.48), (-0.09, 0.48)]
    emblem([arrow], "FFD9A0", "FFFBEA", border=0.03, back=0.062, y=-0.55)


# ---------------------------------------------------------------- benda UI
def coin():
    face = RX(math.pi / 2)
    add(lathe([[0, -0.075], [0.44, -0.07], [0.49, 0.0], [0.44, 0.07], [0, 0.075]], 48), "E89A10", METAL, 0.85)
    B.parts[-1].data.transform(Matrix.Translation((0, 0, 0.5)) @ face.to_4x4())
    add(torus(V(0, -0.072, 0.5), 0.42, 0.045, face, 1.0, 48), "FFE05A", METAL, 0.95)
    for k in range(20):
        a = TAU * k / 20
        orb(V(0.335 * math.cos(a), -0.09, 0.5 + 0.335 * math.sin(a)), 0.021, "FFF0A0", 0.15)
    solid([stars(0.27, 0.085, 0, 0.5, 4)], -0.11, 0.07, grad("FFD030", "FFF8C0", 0.23, 0.77), METAL, 0.9, 0.022, 0.25)
    orb(V(0, -0.16, 0.5), 0.045, "FFFFFF", 0.5)
    gleam(-0.21, 0.72, y=-0.125, rx=0.08, rz=0.022, tilt=-0.8)


def heart_loop(k=0.031):
    return [(k * 16 * math.sin(t) ** 3, 0.53 + k * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)))
            for t in (TAU * i / 44 for i in range(44))]


def heart():
    emblem([heart_loop()], "C8104A", "FF7A8E", border=0.035, back=0.075)
    solid([heart_loop(0.019)], -0.135, 0.05, grad("FF3A62", "FF9AAE", 0.25, 0.8), GLASS, 0.9, 0.025, 0.2)
    gleam(-0.23, 0.70, y=-0.17, rx=0.085, rz=0.04, tilt=-0.7)


def star():
    emblem([stars(0.50, 0.25)], "FF9A10", "FFE83C", rim="FFF2A0", glow=0.3, border=0.03, back=0.065)
    solid([stars(0.24, 0.12)], -0.13, 0.04, "FFFAC8", PAINT, 0.6, 0.015, 0.6)


def book_body():
    cover = grad("4A1E90", "9A5AE8", 0.02, 1.22)
    solid([rrect(1.0, 1.20, 0.07, 0, 0.62)], 0.13, 0.08, cover, CLOTH, 0.25, 0.025)
    solid([rrect(0.90, 1.08, 0.03, 0.04, 0.62)], 0.0, 0.20, "FFF0D0", PAINT, 0.1, 0.012)
    for k in range(5):
        add(tube([V(0.493, -0.07 + k * 0.035, 0.14), V(0.493, -0.07 + k * 0.035, 1.10)], 0.006, 5), "D8B888")
    solid([rrect(1.0, 1.20, 0.07, 0, 0.62)], -0.13, 0.08, cover, CLOTH, 0.25, 0.025)
    solid([rrect(0.17, 1.22, 0.05, -0.43, 0.62)], -0.01, 0.38, "34146A", CLOTH, 0.2, 0.04)
    for z in (0.28, 0.62, 0.96):
        add(tube([V(-0.52, -0.205, z), V(-0.34, -0.205, z)], 0.022, 8), GOLD, METAL, 0.95)
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        x, z = 0.04 + sx * 0.42, 0.62 + sz * 0.52
        solid([[(x, z), (x - sx * 0.19, z), (x, z - sz * 0.19)]], -0.19, 0.045, GOLD, METAL, 0.95, 0.012)
    add(torus(V(0.06, -0.18, 0.62), 0.24, 0.035, RX(math.pi / 2), 1.0, 48), GOLD, METAL, 0.95)
    solid([stars(0.20, 0.075, 0.06, 0.62, 6)], -0.185, 0.05, "FFD860", METAL, 0.9, 0.012)
    gem(0.06, 0.62, 0.085, "3FE0D0", y=-0.215)
    solid([[(0.16, 0.08), (0.30, 0.08), (0.30, -0.14), (0.23, -0.07), (0.16, -0.14)]], 0.0, 0.035, "E8305A", CLOTH, 0.2, 0.008)


def book():
    book_body()
    sparkle(V(-0.34, -0.3, 1.24), 0.11)
    sparkle(V(0.52, -0.3, 1.02), 0.08)


# ---------------------------------------------------------------- peningkatan
def badge(kind, x=0.42, z=0.24):
    """Lencana kecil hijau bertanda tambah atau perisai, di sudut ikon."""
    if kind == "plus":
        loop = [(x + a, z + b) for a, b in ((-0.07, -0.22), (0.07, -0.22), (0.07, -0.07), (0.22, -0.07), (0.22, 0.07), (0.07, 0.07),
                                              (0.07, 0.22), (-0.07, 0.22), (-0.07, 0.07), (-0.22, 0.07), (-0.22, -0.07), (-0.07, -0.07))]
        emblem([loop], "1E9A40", "A8FF70", rim="FFFFFF", border=0.028, back=0.058, y=-0.55)
    else:
        loop = [(x - 0.24, z + 0.22), (x, z + 0.30), (x + 0.24, z + 0.22), (x + 0.20, z - 0.08), (x, z - 0.28), (x - 0.20, z - 0.08)]
        emblem([loop], "2A50C8", "8AC8FF", rim=GOLD, border=0.032, back=0.064, y=-0.55)
        solid([stars(0.11, 0.05, x, z + 0.02)], -0.69, 0.04, "FFF6C0", PAINT, 0.6, 0.008, 0.3)


def up_knife():
    tip = [(-0.10, 0.44), (0.15, 0.42), (0.23, 0.72), (0.20, 1.02), (0.10, 1.30), (-0.03, 1.10), (-0.10, 0.80)]
    emblem([tip], "9AA8D0", "FFFFFF", rim="E8ECFF", kind=METAL, border=0.022, back=0.055)
    add(tube([V(0.03, -0.13, 0.50), V(0.08, -0.13, 0.90), V(0.10, -0.12, 1.15)], [0.016, 0.014, 0.003], 6), "7A88B8", METAL, 0.8)
    solid([rrect(0.52, 0.13, 0.05, 0.02, 0.39)], -0.02, 0.22, GOLD, METAL, 0.95, 0.03)
    for x in (-0.24, 0.28):
        add(ell(V(x, -0.02, 0.39), 0.085, 3), GOLD, METAL, 0.95)
    add(tube([V(0.01, 0, 0.33), V(-0.03, 0, 0.0)], [0.095, 0.085], 16, 1.0, 6), grad("5A2410", "A8622A", 0, 0.33), WOOD, 0.3)
    for z in (0.08, 0.17, 0.26):
        add(torus(V(-0.012, 0, z), 0.096, 0.018, RY(-0.12), 1.0, 28), "8A2A50", CLOTH, 0.1)
    gem(-0.035, -0.04, 0.10, "FF4A7A", y=-0.04)
    gem(0.02, 0.39, 0.06, "3FE0D0", y=-0.14)
    sparkle(V(-0.32, -0.2, 1.06), 0.13)
    sparkle(V(0.40, -0.2, 0.80), 0.08)


def up_broom():
    add(tube([V(0.52, 0, 1.30), V(0.22, 0, 0.90), V(-0.04, 0, 0.56)], [0.055, 0.062, 0.058], 16, 1.0, 8), grad("7A3E18", "D89048", 0.55, 1.3), WOOD, 0.3)
    add(ell(V(0.54, 0, 1.33), 0.085, 3), GOLD, METAL, 0.95)
    for i in range(34):
        x = -0.58 + i * 0.030
        y = (i % 3 - 1) * 0.085
        add(tube([V(-0.05 + (x + 0.08) * 0.14, y * 0.5, 0.52), V(x * 0.72 - 0.05, y, 0.30), V(x, y * 1.2, 0.02 + 0.05 * (i % 2))],
                 [0.030, 0.030, 0.008], 6, 1.0, 5), "FFD060" if i % 2 else "D89A30", PAINT, 0.25)
    for off, r in ((0.0, 0.13), (0.075, 0.105)):
        add(torus(V(-0.07 + off * 0.6, 0, 0.49 + off), r, 0.038, RY(math.radians(38)), 1.0, 40), "9A4AD8" if off == 0 else GOLD, METAL, 0.8)
    sparkle(V(-0.48, -0.2, 0.62), 0.13)
    sparkle(V(-0.20, -0.2, 0.98), 0.09)
    sparkle(V(0.34, -0.2, 0.34), 0.07)


def ico_hand():
    """Tangan penunjuk tutorial: punggung tangan kanan, telunjuk ke atas lalu dimiringkan ke kiri."""
    pieces = [tube([V(0.05, 0, 0.10), V(0.04, 0, 0.30)], [0.135, 0.150], 24, 0.78, 6),
              ell(V(0.03, 0.0, 0.37), (0.190, 0.105, 0.165), 4),
              # telunjuk: tiga ruas, ada tonjolan di tiap buku
              tube([V(-0.095, 0, 0.40), V(-0.112, -0.005, 0.66), V(-0.122, -0.008, 0.84), V(-0.126, -0.008, 0.99)],
                   [0.080, 0.064, 0.060, 0.055], 20, 0.95, 8),
              ell(V(-0.126, -0.008, 0.99), 0.055, 3), ell(V(-0.108, -0.004, 0.66), 0.069, 3), ell(V(-0.121, -0.008, 0.84), 0.063, 3),
              # ibu jari terlipat di depan
              tube([V(-0.07, -0.01, 0.20), V(-0.225, -0.04, 0.32), V(-0.235, -0.09, 0.45), V(-0.19, -0.11, 0.54)],
                   [0.092, 0.072, 0.058, 0.052], 20, 0.95, 8),
              ell(V(-0.19, -0.11, 0.54), 0.052, 3)]
    for x, top, r in ((0.022, 0.575, 0.056), (0.127, 0.545, 0.053), (0.222, 0.500, 0.047)):  # tiga jari menekuk
        path = [V(x * 0.8, 0, 0.34), V(x, -0.035, top), V(x, 0.075, top - 0.035), V(x * 0.95, 0.10, top - 0.16)]
        pieces.append(tube(path, [r * 1.15, r, r * 0.92, r * 0.8], 18, 0.95, 8))
        pieces.append(ell(V(x, -0.03, top - 0.005), r, 3))
    bpy.ops.object.select_all(action="DESELECT")
    for o in pieces:
        o.select_set(True)
    bpy.context.view_layer.objects.active = pieces[0]
    bpy.ops.object.join()
    hand = bpy.context.view_layer.objects.active
    for kind, key, value in (("REMESH", "voxel_size", 0.011), ("SMOOTH", "iterations", 4)):
        m = hand.modifiers.new("m", kind)
        if kind == "REMESH":
            m.mode, m.use_smooth_shade = "VOXEL", True
        else:
            m.factor = 0.6
        setattr(m, key, value)
        bpy.ops.object.modifier_apply(modifier=m.name)
    add(hand, grad("F2AE80", "FFD9B8", 0.15, 0.80), PAINT, 0.28)
    made = [hand]
    made.append(add(ell(V(-0.126, -0.062, 0.975), (0.036, 0.012, 0.052), 3), "FFEDE6", PAINT, 0.8))  # kuku telunjuk
    made.append(add(ell(V(-0.188, -0.158, 0.545), (0.030, 0.012, 0.038), 3), "FFEDE6", PAINT, 0.8))
    # manset kemeja, gelang emas, lengan jubah ungu
    made.append(add(tube([V(0.05, 0, 0.02), V(0.05, 0, 0.17)], [0.185, 0.165], 32, 0.80, 6), "FFF6E6", CLOTH, 0.2))
    made.append(add(torus(V(0.05, 0, 0.165), 0.168, 0.026, None, 0.80, 48), GOLD, METAL, 0.95))
    made.append(add(tube([V(0.055, 0, -0.22), V(0.05, 0, 0.05)], [0.235, 0.198], 32, 0.80, 6), grad("3A1C86", "7E55D6", -0.22, 0.05), CLOTH, 0.25))
    made.append(add(torus(V(0.05, 0, 0.035), 0.200, 0.030, None, 0.80, 48), GOLD, METAL, 0.95))
    made.append(add(ell(V(0.06, -0.175, -0.06), (0.040, 0.022, 0.040), 3), GOLD, METAL, 0.95))
    tilt = Matrix.Translation(V(0, 0, 0.5)) @ Matrix.Rotation(math.radians(-32), 4, "Y") @ Matrix.Translation(V(0, 0, -0.5))
    for o in made:
        o.data.transform(tilt)


ARROW = [(-0.19, 0.98), (0.19, 0.98), (0.19, 0.56), (0.45, 0.56), (0.0, 0.02), (-0.45, 0.56), (-0.19, 0.56)]


def ico_arrow_down():
    """Panah penunjuk tutorial: hijau terang berbingkai putih, terbaca di latar gelap."""
    emblem([ARROW], "17B83E", "7CFF6A", rim="FFFFFF", glow=0.35, border=0.06, back=0.11)


def ico_arrow_up():
    emblem([[(x, 1.0 - z) for x, z in ARROW][::-1]], "17B83E", "7CFF6A", rim="FFFFFF", glow=0.35, border=0.06, back=0.11)


def ico_ring():
    """Cincin ketuk yang berdenyut mengelilingi sasaran."""
    emblem([circle(0.47, n=64), circle(0.39, n=64)], "2BD94E", "8CFF74", rim="FFFFFF", glow=0.5, border=0.022, back=0.042)


def up_chair():
    wood = grad("5A2410", "B06A30", 0.0, 1.3)
    for s in (-1, 1):
        for t in (-1, 1):
            add(tube([V(s * 0.36, t * 0.26, 0.0), V(s * 0.33, t * 0.26, 0.22), V(s * 0.34, t * 0.26, 0.44)], [0.045, 0.070, 0.055], 14, 1.0, 6), wood, WOOD, 0.4)
        add(tube([V(s * 0.36, 0.28, 0.45), V(s * 0.38, 0.32, 1.22)], 0.068, 14), wood, WOOD, 0.4)
        add(ell(V(s * 0.385, 0.32, 1.30), 0.095, 3), GOLD, METAL, 0.95)
        add(tube([V(s * 0.45, -0.24, 0.72), V(s * 0.46, 0.0, 0.76), V(s * 0.40, 0.26, 0.74)], [0.065, 0.055, 0.055], 12, 1.0, 6), wood, WOOD, 0.4)
        add(tube([V(s * 0.44, -0.20, 0.48), V(s * 0.45, -0.23, 0.72)], 0.038, 10), GOLD, METAL, 0.9)
    solid([rrect(0.86, 0.17, 0.06, 0, 0.45)], 0.0, 0.66, wood, WOOD, 0.4, 0.04)
    add(ell(V(0, -0.02, 0.56), (0.37, 0.31, 0.11), 5), "D8204A", CLOTH, 0.3)
    solid([[(-0.36, 0.64)] + arc(0, 1.04, 0.36, 0.26, 180, 0, 16) + [(0.36, 0.64)]], 0.30, 0.10, wood, WOOD, 0.4, 0.035)
    add(ell(V(0, 0.22, 0.93), (0.29, 0.085, 0.29), 4), "D8204A", CLOTH, 0.3)
    for x, z in ((0, 0.93), (-0.15, 1.05), (0.15, 1.05), (-0.15, 0.81), (0.15, 0.81)):
        orb(V(x, 0.125, z), 0.030, "FFD860", 0.15)
    gem(0.0, 1.30, 0.085, "3FE0D0", y=0.24)
    sparkle(V(0.56, -0.3, 1.02), 0.10)


def up_register():
    body = grad("A8123E", "F05A70", 0.02, 0.8)
    solid([rrect(1.16, 0.46, 0.11, 0, 0.25)], 0.0, 0.76, body, METAL, 0.7, 0.07)
    solid([rrect(0.98, 0.42, 0.11, 0, 0.64)], 0.14, 0.48, body, METAL, 0.7, 0.07)
    add(torus(V(0, -0.0, 0.48), 0.56, 0.020, None, 0.68, 48), GOLD, METAL, 0.95)
    solid([rrect(0.66, 0.24, 0.05, 0, 0.66)], -0.11, 0.05, GOLD, METAL, 0.95, 0.015)
    solid([rrect(0.56, 0.16, 0.025, 0, 0.66)], -0.14, 0.03, "143048", GLASS, 0.9, 0.008)
    for k, x in enumerate((-0.17, 0.0, 0.17)):
        solid([stars(0.055, 0.025, x, 0.66)], -0.165, 0.02, "7AFFD0", PAINT, 0.4, 0.004, 0.9)
    for i in range(4):
        for j in range(2):
            x, z = -0.33 + i * 0.22, 0.17 + j * 0.17
            add(ell(V(x, -0.39, z), (0.068, 0.045, 0.058), 3), "FFF2D0", PAINT, 0.6)
            add(torus(V(x, -0.385, z), 0.070, 0.012, RX(math.pi / 2), 1.0, 24), GOLD, METAL, 0.9)
    add(tube([V(0.58, 0, 0.45), V(0.72, 0, 0.55), V(0.72, 0, 0.78)], 0.032, 10), GOLD, METAL, 0.95)
    add(ell(V(0.72, 0, 0.82), 0.075, 3), "3FE0D0", GLASS, 0.9, 0.3)
    for p, a in (((-0.30, 0.98), 0.2), ((0.05, 1.06), -0.25)):
        start = len(B.parts)
        coin()
        for o in B.parts[start:]:
            o.data.transform(Matrix.Translation((p[0], 0.0, p[1])) @ RY(a).to_4x4() @ Matrix.Scale(0.36, 4) @ Matrix.Translation((0, 0, -0.5)))
    sparkle(V(0.40, -0.4, 1.04), 0.11)


def up_cauldron():
    pot()
    badge("plus")


def up_pot_guard():
    pot()
    badge("shield")


def up_fire():
    for s in (-1, 1):
        a, b = V(-0.56, s * 0.20, 0.10 + 0.05 * s), V(0.56, -s * 0.20, 0.10 + 0.05 * s)
        add(tube([a, b], 0.115, 18), grad("4A2010", "9A5A28", 0.0, 0.26), WOOD, 0.2)
        d = (b - a).normalized()
        for p, o in ((a, -d), (b, d)):
            rot = o.to_track_quat("Z", "Y").to_matrix()
            add(ell(p, (0.112, 0.112, 0.02), 3, rot), "E8B878", WOOD, 0.1)
            add(torus(p + o * 0.018, 0.065, 0.011, rot, 1.0, 24), "A8702E", WOOD, 0.1)
    flame(-0.28, 0.12, 0.66, -0.05)
    flame(0.28, 0.12, 0.70, -0.05)
    flame(0.0, 0.14, 1.12, -0.12)
    for k in range(7):
        orb(V(-0.42 + k * 0.14, -0.30, 0.08 + 0.02 * (k % 2)), 0.055, "FF7A1E" if k % 2 else "FFC23C", 0.8)
    sparkle(V(-0.42, -0.3, 0.92), 0.09, "FFE07A")
    sparkle(V(0.44, -0.3, 1.04), 0.07, "FFE07A")


def up_book():
    book_body()
    badge("plus", 0.50, 0.24)


# ---------------------------------------------------------------- botol ramuan
POTIONS = ["r01", "r02", "r03", "r04", "r05", "r06", "r07", "r08", "r09", "r10", "r11", "r12", "failed"]
COLORS = ["8ED16A", "E4586E", "6E8CE4", "D9D2C0", "5AD1C8", "FFD866", "FF9AC1", "C08A54", "A77BF3", "FFE45C", "BFE8EC", "FF7A45", "77716A"]
SHAPES = [
    [[0, 0], [0.30, 0.02], [0.42, 0.20], [0.38, 0.46], [0.15, 0.62], [0.12, 0.80], [0, 0.80]],
    [[0, 0], [0.28, 0.02], [0.30, 0.55], [0.24, 0.66], [0.11, 0.72], [0.11, 0.88], [0, 0.88]],
    [[0, 0], [0.18, 0.02], [0.44, 0.14], [0.34, 0.36], [0.14, 0.52], [0.11, 0.76], [0, 0.76]],
    [[0, 0], [0.22, 0.02], [0.20, 0.20], [0.36, 0.42], [0.34, 0.60], [0.12, 0.72], [0.11, 0.86], [0, 0.86]],
    [[0, 0], [0.40, 0.02], [0.32, 0.30], [0.14, 0.64], [0.10, 0.84], [0, 0.84]],
    [[0, 0], [0.14, 0.02], [0.20, 0.10], [0.19, 0.74], [0.10, 0.84], [0.10, 0.94], [0, 0.94]],
]


def symbol(kind, z, y):
    if kind == 4:  # panah ke atas berpegas
        add(tube([V(-0.085, y, z - 0.12), V(0.085, y, z - 0.08), V(-0.085, y, z - 0.04), V(0.085, y, z)], 0.016, 8), DARK)
        solid([[(0, z + 0.14), (0.11, z + 0.01), (-0.11, z + 0.01)]], y, 0.035, "E8305A", PAINT, 0.4, 0.008)
    elif kind == 0:
        solid([[(0, z + 0.14), (0.11, z), (0, z - 0.14), (-0.11, z)]], y, 0.04, "FFB010", METAL, 0.9, 0.012)
    elif kind == 1:
        solid([[(x * 0.25, z + (h - 0.53) * 0.25) for x, h in heart_loop()]], y, 0.04, "E8204A", GLASS, 0.8, 0.012)
    elif kind == 2:
        solid([stars(0.155, 0.055, 0, z, 4)], y, 0.04, "FFB010", METAL, 0.9, 0.01)
    else:
        blade((-0.09, y, z - 0.09), (0.10, y, z + 0.11), 0.075, "3FBF50", 0.0, 0.10, 0.0, "D8FFB0")


def potion(key):
    i = POTIONS.index(key)
    base = rgb(COLORS[i])
    shape = SHAPES[i % len(SHAPES)]
    top = shape[-1][1]
    lo, hi = mix(base, rgb("2A0A50"), 0.45), mix(base, rgb("FFFFFF"), 0.35)
    body = lambda co: mix(lo, hi, co.z / (top * 0.8))
    add(lathe(shape, 56), body, GLASS, 0.95, 0.12, 0.0)
    add(torus(V(0, 0, top), 0.125, 0.036, None, 1.0, 40), GOLD, METAL, 0.95)
    add(lathe([[0, top], [0.085, top], [0.115, top + 0.14], [0.10, top + 0.165], [0, top + 0.17]], 24), grad("8A5028", "D8A060", top, top + 0.17), WOOD, 0.2)
    add(ell(V(0, 0, top + 0.18), (0.085, 0.085, 0.045), 3), GOLD, METAL, 0.95)
    add(torus(V(0, 0, top - 0.06), 0.118, 0.016, None, 1.0, 32), "8A2A50", CLOTH, 0.1)
    width = max([r for r, z in shape if 0.1 < z < 0.5] or [0.34])
    y = -width - 0.005
    add(torus(V(0, 0, 0.05), shape[1][0] * 1.02, 0.028, None, 1.0, 40), GOLD, METAL, 0.95)
    add(ell(V(0, y + 0.05, 0.30), (0.19, 0.05, 0.19), 4), "FFF2D0", PAINT, 0.25)
    add(torus(V(0, y + 0.02, 0.30), 0.19, 0.028, RX(math.pi / 2), 1.0, 40), GOLD, METAL, 0.95)
    if key == "failed":
        add(tube([V(-0.09, y - 0.02, 0.40), V(0.09, y - 0.02, 0.20)], 0.026, 8), "5A1430")
        add(tube([V(0.09, y - 0.02, 0.40), V(-0.09, y - 0.02, 0.20)], 0.026, 8), "5A1430")
        for p, r in (((-0.20, 0.0, top + 0.28), 0.085), ((0.05, 0.0, top + 0.38), 0.11), ((0.22, 0.0, top + 0.26), 0.065)):
            add(ell(V(*p), r, 3), "9A94AA", STONE, 0.05)
    else:
        symbol(4 if key == "r05" else i % 4, 0.30, y - 0.015)
    for p, r in (((-0.5, 0.50), 0.030), ((-0.30, 0.56), 0.018), ((0.55, 0.14), 0.022)):
        orb(V(p[0] * width, -width * 0.86, p[1] * top), r, "FFFFFF", 0.7)
    add(ell(V(-width * 0.66, -width * 0.66, top * 0.42), (0.030, 0.026, top * 0.16), 3), "FFFFFF", GLASS, 0.9, 0.7)


# ---------------------------------------------------------------- logo judul
def letter(ch):  # [lebar, lingkar luar, lubang...]
    if ch == "P":
        return [0.94, [(0.0, 0.0), (0.36, -0.02), (0.36, 0.46)] + arc(0.48, 0.93, 0.46, 0.47, -90, 90, 18) + [(-0.03, 1.40)],
                [(0.33, 0.79)] + arc(0.47, 0.95, 0.15, 0.16, -90, 90, 10) + [(0.33, 1.11)]]
    if ch == "T":
        return [1.04, [(0.33, 0.0), (0.71, 0.0), (0.69, 1.02), (1.06, 0.99), (1.03, 1.41), (0.01, 1.39), (-0.02, 0.99), (0.35, 1.02)]]
    if ch == "I":
        return [0.40, [(0.01, 0.0), (0.39, -0.02), (0.42, 1.40), (-0.02, 1.39)]]
    if ch == "O":
        return [1.10, arc(0.55, 0.70, 0.56, 0.72, 0, 351, 40), arc(0.55, 0.70, 0.18, 0.32, 0, 340, 24)]
    if ch == "N":
        return [1.06, [(0.0, 0.0), (0.33, 0.0), (0.34, 0.80), (0.70, -0.02), (1.06, 0.0), (1.08, 1.40), (0.74, 1.41), (0.72, 0.60), (0.37, 1.41), (-0.02, 1.39)]]
    if ch == "A":
        return [1.20, [(-0.02, 0.0), (0.36, -0.01), (0.43, 0.27), (0.77, 0.27), (0.84, -0.01), (1.22, 0.0), (0.81, 1.41), (0.39, 1.39)],
                [(0.51, 0.58), (0.69, 0.58), (0.60, 0.92)]]
    return [0.98, arc(0.56, 0.70, 0.58, 0.72, 42, 318, 36) + arc(0.58, 0.70, 0.21, 0.31, 310, 50, 24)]


def flask(x, z):
    at = (x, 0.0, 0.0)
    start = len(B.parts)
    add(lathe([[0, 0.02], [0.34, 0.05], [0.56, 0.28], [0.60, 0.56], [0.50, 0.85], [0.25, 1.01], [0.19, 1.09], [0.19, 1.30], [0, 1.30]], 56, at=at),
        grad("0E7A5A", "9CFFB0", 0.0, 1.0), GLASS, 0.95, 0.3, 0.0)
    add(torus(V(x, 0, 1.28), 0.22, 0.065, None, 1.0, 40), GOLD, METAL, 0.95)
    add(lathe([[0, 1.32], [0.15, 1.32], [0.20, 1.58], [0.17, 1.63], [0, 1.64]], 28, at=at), grad("8A5028", "E0A868", 1.32, 1.64), WOOD, 0.2)
    add(torus(V(x, 0, 0.10), 0.44, 0.045, None, 1.0, 48), GOLD, METAL, 0.95)
    add(ell(V(x, -0.55, 0.50), (0.31, 0.08, 0.31), 4), "FFF2D0", PAINT, 0.2)
    add(torus(V(x, -0.59, 0.50), 0.31, 0.045, RX(math.pi / 2), 1.0, 48), GOLD, METAL, 0.95)
    solid([stars(0.22, 0.095, x, 0.50)], -0.66, 0.08, "FFB81E", METAL, 0.9, 0.022, 0.2)
    for p, r in (((-0.33, 0.88), 0.075), ((-0.44, 0.66), 0.040), ((0.36, 0.30), 0.050), ((0.42, 0.72), 0.030)):
        orb(V(x + p[0], -0.50, p[1]), r, "E8FFF0", 0.7)
    for p, r in (((-0.12, 1.86), 0.10), ((0.12, 2.04), 0.065), ((-0.02, 2.20), 0.045)):
        orb(V(x + p[0], -0.1, p[1]), r, "8AFFB8", 0.7)
    for o in B.parts[start:]:
        o.data.transform(Matrix.Translation((0, 0, z)))


def logo():
    words = ["POTION", "PANIC"]
    x, spots = 0.0, []
    for wi, word in enumerate(words):
        for i, ch in enumerate(word):
            spots.append((wi, i, ch, x))
            x += letter(ch)[0] + 0.15
        x += 1.34
    total = x - 1.34 - 0.15
    for n, (wi, i, ch, sx) in enumerate(spots):
        data = letter(ch)
        cx = data[0] / 2
        px = sx - total / 2
        z = 0.16 + 0.09 * math.sin(n * 1.9)
        tilt = Matrix.Rotation(0.075 * math.sin(n * 2.7 + 0.6), 2)

        def place(loop, grow=1.0, dz=0.0):
            out = []
            for p in loop:
                q = tilt @ (Vector((p[0] - cx, p[1] - 0.70)) * grow)
                out.append((px + cx + q.x, z + 0.70 + q.y + dz))
            return out
        if wi == 1 and i == 0:
            flask(px - 0.745, 0.12)
        loops = [place(l) for l in data[1:]]
        grow = lambda d, dz=0.0: [[(a, b + dz) for a, b in offset(l, d if k == 0 else -d)] for k, l in enumerate(loops)]
        solid(grow(0.105, -0.045), 0.10, 0.20, DARK, PAINT, 0.1, 0.03, 0.0, 0.0)
        solid(grow(0.050), 0.0, 0.22, grad("E8860C", "FFE45A", z, z + 1.4), METAL, 0.9, 0.035)
        if wi == 0:
            solid(loops, -0.12, 0.13, grad("FFA010", "FFF6B0", z, z + 1.35), PAINT, 0.6, 0.05, 0.12)
        else:
            solid(loops, -0.12, 0.13, grad("B80E54", "FF7A8A", z, z + 1.35), PAINT, 0.6, 0.05, 0.08)
        hi = {"P": (0.10, 1.26), "O": (0.22, 1.18), "T": (0.14, 1.28), "I": (0.10, 1.26), "N": (0.10, 1.26), "A": (0.53, 1.24), "C": (0.24, 1.18)}[ch]
        g = place([hi, (hi[0] + 0.05, hi[1] - 0.14)])
        add(tube([V(g[0][0], -0.195, g[0][1]), V(g[1][0], -0.195, g[1][1])], [0.040, 0.022], 10), "FFFFFF", GLASS, 0.9, 0.6)
    for sx, sz, r in ((-total / 2 - 0.34, 1.52, 0.24), (total / 2 + 0.30, 0.34, 0.19), (total / 2 + 0.44, 1.46, 0.13), (0.20, 1.80, 0.11), (-total / 2 - 0.20, 0.20, 0.11)):
        solid([stars(r, r * 0.30, sx, sz, 4)], -0.05, 0.08, "FFF8C0", PAINT, 0.6, 0.015, 0.7)


ICONS = ["ico_" + n for n in ("pause", "play", "back", "plus", "minus", "check", "cross", "skip", "stir", "empty", "fire", "fire_big",
                             "globe", "hammer", "replay", "map", "gear", "lock", "star", "star_empty", "angry", "hourglass")]
UPS = ["up_" + n for n in ("knife", "broom", "chair", "register", "cauldron", "pot_guard", "fire", "book")]
ALL = ICONS + UPS + ["coin", "heart", "star", "book", "bin"] + ["potion_" + k for k in POTIONS] + ["logo"]
LIMIT = {"coin": 3000, "heart": 2500, "star": 2000, "logo": 30000}  # koin, hati, bintang dipakai sebagai partikel


def build(name, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    B.parts.clear()
    if name.startswith("potion_"):
        potion(name[7:])
    else:
        globals()[name]()
    mat = bpy.data.materials.new("p")
    bpy.ops.object.select_all(action="DESELECT")
    for o in B.parts:
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.select_set(True)
    bpy.context.view_layer.objects.active = B.parts[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = "Body"
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    limit = LIMIT.get(name, 7000)
    if tris > limit:
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = limit / tris
        bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.export_scene.gltf(filepath=f"{out}/{name}.glb", export_format="GLB", export_yup=True, export_apply=False,
                              export_animations=False, export_vertex_color="ACTIVE", export_materials="EXPORT")
    print(f"JADI {name}: {tris} -> {sum(len(p.vertices) - 2 for p in o.data.polygons)}")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    for name in (args[1:] or ALL):
        build(name, args[0])
