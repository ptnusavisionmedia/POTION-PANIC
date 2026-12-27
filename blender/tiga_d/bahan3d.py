"""Bahan ramuan bergaya fantasi. Jalankan:
blender --background --factory-startup --python bahan3d.py -- <folder_keluaran> [nama ...]
Alas di z = 0, tinggi sekitar 1,1, muka menghadap -y. Warna dan jenis bahan mengikuti pelanggan3d.py.
"""
import bpy, bmesh, math, os, random, sys
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pelanggan3d import (PAINT, SKIN, WOOD, METAL, GLASS, STONE, CLOTH, rgb, mix, make, paint, ell, grid,
                         lathe, tube, torus, star, RX, RY, RZ)

TAU = math.tau
parts = []


def add(o, color, kind=PAINT, gloss=0.15, glow=0.0, shade=0.12):
    parts.append(paint(o, rgb(color) if isinstance(color, str) else color, kind, gloss, glow, shade))
    return o


def V(x, y, z):
    return Vector((x, y, z))


def grad(a, b, lo, hi, axis=2):
    a, b = rgb(a), rgb(b)
    return lambda co: mix(a, b, (co[axis] - lo) / (hi - lo))


def radial(a, b, center, r0, r1):
    a, b, c = rgb(a), rgb(b), Vector(center)
    return lambda co: mix(a, b, ((co - c).length - r0) / (r1 - r0))


def orb(p, r, color, glow=0.8):
    add(ell(p, r, 2), color, GLASS, 0.9, glow, 0.0)


def sparkle(p, r, color="FFF6C8"):
    add(star(p, r, 0.016, 4, 0.28), color, PAINT, 0.6, 0.9, 0.0)


def blade(base, tip, width, color, serrate=0.0, cup=0.10, bend=0.0, vein="", teeth=9):
    """Helai daun atau kelopak: melengkung, bisa bergerigi, dengan tulang daun."""
    b, t = Vector(base), Vector(tip)
    d = t - b
    side = d.cross(V(0, 1, 0)).normalized()
    front = side.cross(d).normalized()
    if front.y > 0:
        front = -front

    def at(u, s):
        w = width * math.sin(math.pi * min(1.0, u * 0.94 + 0.03)) ** 0.8 * (1.0 - 0.25 * u)
        w *= 1.0 + serrate * abs((u * teeth) % 1.0 - 0.5) * 2.0 * (1 if abs(s) > 0.8 else 0)
        return b + d * u + side * (s * w) + front * (cup * s * s * w * 2.0 + bend * math.sin(math.pi * u))

    add(grid(20, 11, lambda u, v: at(u, v * 2.0 - 1.0), thick=0.022), color, PAINT, 0.2, 0.0, 0.05)
    if vein:
        mid = [at(k / 6.0, 0) + front * 0.018 for k in range(7)]
        add(tube(mid, [0.017, 0.015, 0.012, 0.010, 0.008, 0.005, 0.002], 6, 1.0, 4), vein)
        for k in (0.22, 0.42, 0.62):
            for s in (-1, 1):
                add(tube([at(k, 0) + front * 0.018, at(k + 0.10, 0.45 * s) + front * 0.016, at(k + 0.20, 0.82 * s) + front * 0.012],
                         [0.008, 0.005, 0.001], 5, 1.0, 4), vein)


def shard(base, direction, radius, height, color_lo, color_hi, sides=6, glow=0.15):
    """Kristal bersegi: batang enam sisi berujung runcing, sisi datar."""
    b, d = Vector(base), Vector(direction).normalized()
    u = d.orthogonal().normalized()
    w = d.cross(u)
    bm = bmesh.new()
    rings = []
    for f, r in ((0.0, 0.78), (0.55, 1.0), (0.74, 0.92)):
        rings.append([bm.verts.new(b + d * height * f + (u * math.cos(TAU * k / sides) + w * math.sin(TAU * k / sides)) * radius * r)
                      for k in range(sides)])
    tip = bm.verts.new(b + d * height + u * radius * 0.15)
    for a, c in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((a[k], a[j], c[j], c[k]))
    for k in range(sides):
        bm.faces.new((rings[-1][k], rings[-1][(k + 1) % sides], tip))
        bm.faces.new((rings[0][(k + 1) % sides], rings[0][k], rings[0][0])) if 1 < k < sides - 1 else None
    lo, hi = rgb(color_lo), rgb(color_hi)
    add(make(bm, smooth=False), lambda co: mix(lo, hi, (co - b).dot(d) / height), GLASS, 0.95, glow, 0.0)


# ---------------------------------------------------------------- bahan
def cap(cx, cy, z, r, h, tilt, spots):
    rot = RY(tilt)
    c = V(cx, cy, z)

    def f(u, v):  # u: 0 = puncak, 1 = tepi bawah
        a = v * TAU
        k = math.sin(u * math.pi * 0.56)
        wave = 1.0 + 0.05 * math.sin(a * 7) * u ** 4
        p = V(math.cos(a) * r * k * wave, math.sin(a) * r * k * wave, h * math.cos(u * math.pi * 0.56) + 0.035 * math.sin(a * 7) * u ** 5)
        return c + rot @ p
    add(grid(22, 56, f, wrap=True, thick=0.025), grad("B81E4A", "FF4A5E", z, z + h), PAINT, 0.55)
    edge = [c + rot @ V(math.cos(TAU * k / 56) * r * 0.985, math.sin(TAU * k / 56) * r * 0.985, h * math.cos(math.pi * 0.56) - 0.012) for k in range(57)]
    add(tube(edge, 0.022 * r / 0.5, 8, 1.0, 2), "FFD9A0", PAINT, 0.3)
    for k in range(34):  # bilah di bawah tudung
        a = TAU * k / 34
        p0 = c + rot @ V(math.cos(a) * 0.08, math.sin(a) * 0.08, h * 0.10)
        p1 = c + rot @ V(math.cos(a) * r * 0.93, math.sin(a) * r * 0.93, h * math.cos(math.pi * 0.54) - 0.01)
        add(tube([p0, (p0 + p1) / 2 + rot @ V(0, 0, -0.035), p1], [0.012, 0.016, 0.006], 5, 2.2, 4), "F3CBB0")
    for u, a, s in spots:  # totol bercahaya
        a = math.radians(a)
        k = math.sin(u * math.pi * 0.56)
        p = V(math.cos(a) * r * k, math.sin(a) * r * k, h * math.cos(u * math.pi * 0.56))
        n = V(p.x / (r * r), p.y / (r * r), p.z / (h * h)).normalized()
        q = c + rot @ (p + n * 0.012)
        tn = (rot @ n).to_track_quat("Z", "Y").to_matrix()
        add(ell(q, (s, s, s * 0.34), 3, tn), "FFF3D6", PAINT, 0.4, 0.45)


def toadstool(x, y, s, cap_tilt):
    add(tube([V(x, y, 0.02), V(x - 0.02 * s, y, 0.18 * s), V(x, y, 0.34 * s)], [0.075 * s, 0.055 * s, 0.05 * s], 14, 1.0, 6), "FFF0D8")
    cap(x, y, 0.27 * s, 0.19 * s, 0.17 * s, cap_tilt, [(0.35, -100, 0.032 * s), (0.62, -40, 0.026 * s), (0.6, -150, 0.028 * s)])


def ing_mushroom():
    add(lathe([[0, 0.0], [0.19, 0.01], [0.20, 0.10], [0.13, 0.24], [0.11, 0.45], [0.14, 0.62], [0, 0.66]], 40, fold=0.07, folds=9),
        grad("D9B98E", "FFF3DC", 0.0, 0.5), PAINT, 0.25)
    add(lathe([[0.12, 0.50], [0.19, 0.44], [0.245, 0.37], [0.22, 0.385], [0.11, 0.47]], 40, fold=0.12, folds=10), "FFE2C2", CLOTH, 0.2)
    cap(0.0, 0.0, 0.56, 0.55, 0.50, -0.10, [(0.12, -70, 0.085), (0.42, -100, 0.105), (0.55, -35, 0.075), (0.68, -140, 0.085),
                                             (0.75, -75, 0.06), (0.40, 170, 0.07), (0.62, 15, 0.065), (0.30, 40, 0.06), (0.82, -112, 0.038), (0.5, -168, 0.045)])
    toadstool(0.40, -0.14, 1.0, 0.28)
    toadstool(-0.38, -0.10, 0.72, -0.30)
    for x, y, r in [(-0.2, -0.16, 0.11), (0.16, -0.2, 0.10), (0.0, -0.22, 0.08), (0.30, 0.02, 0.09), (-0.28, 0.04, 0.10)]:
        add(ell(V(x, y, 0.025), (r, r * 0.8, r * 0.42), 3), "4FBF5A", CLOTH, 0.05)
    for k in range(9):
        x = -0.46 + k * 0.115
        add(tube([V(x, -0.2, 0.0), V(x + 0.02 * (-1) ** k, -0.22, 0.09 + 0.03 * (k % 3))], [0.016, 0.002], 6, 0.5, 3), "8EE46A")
    for p, r in [((-0.52, -0.2, 0.78), 0.028), ((0.55, -0.2, 0.62), 0.022), ((-0.40, -0.2, 0.50), 0.016), ((0.46, -0.2, 1.02), 0.018)]:
        orb(V(*p), r, "FFE9A0")


def ing_mint():
    stem = [V(0.02, 0, 0.0), V(-0.03, -0.01, 0.25), V(0.03, -0.02, 0.50), V(0.0, -0.02, 0.74)]
    add(tube(stem, [0.050, 0.040, 0.030, 0.018], 12, 1.0, 10), grad("2E7A4A", "6FE04A", 0, 0.7))
    blade((0.0, -0.05, 0.66), (0.02, -0.14, 1.20), 0.22, grad("2FA85A", "A4F07A", 0.66, 1.2), 0.20, 0.16, 0.03, "D8FFB0")
    blade((-0.02, 0.0, 0.50), (-0.58, -0.04, 0.82), 0.22, radial("2C9A55", "8FE86A", (0, 0, 0.5), 0, 0.65), 0.20, 0.14, 0.04, "D8FFB0")
    blade((0.02, 0.0, 0.48), (0.58, -0.04, 0.78), 0.22, radial("2C9A55", "8FE86A", (0, 0, 0.5), 0, 0.65), 0.20, 0.14, 0.04, "D8FFB0")
    blade((-0.02, -0.04, 0.22), (-0.44, -0.20, 0.26), 0.16, "249050", 0.22, 0.12, 0.03, "A8F090")
    blade((0.02, -0.04, 0.20), (0.45, -0.18, 0.30), 0.16, "249050", 0.22, 0.12, 0.03, "A8F090")
    curl = [V(0.02 + math.cos(k / 3.0) * (0.20 - k * 0.0085), -0.10, 0.86 + math.sin(k / 3.0) * (0.20 - k * 0.0085)) for k in range(0, 20)]
    add(tube([V(0.0, -0.03, 0.66)] + curl, [0.016] * 6 + [0.011] * 9 + [0.004] * 6, 6, 1.0, 3), "B6F58A")
    for z in (0.32, 0.37):  # tali emas
        add(torus(V(0.0, -0.01, z), 0.05, 0.016, None, 1.0, 24), "FFC93C", METAL, 0.9)
    add(tube([V(0.0, -0.07, 0.35), V(-0.10, -0.12, 0.24), V(-0.12, -0.12, 0.12)], [0.012, 0.012, 0.022], 6), "FFC93C", METAL, 0.9)
    for p, r in [((-0.24, -0.14, 0.70), 0.045), ((0.34, -0.16, 0.72), 0.032), ((0.05, -0.20, 0.94), 0.026)]:
        orb(V(*p), r, "D6FBFF", 0.35)
    for p, r in [((-0.48, -0.1, 1.04), 0.08), ((0.46, -0.1, 1.06), 0.055), ((0.56, -0.1, 0.46), 0.045)]:
        sparkle(V(*p), r, "C8FFF0")


def ing_phoenix():
    def spine(u):
        return V(-0.30 + 0.66 * u + 0.10 * math.sin(u * 3.0), -0.02 - 0.05 * math.sin(u * math.pi), 0.04 + 1.14 * u - 0.10 * u * u)
    pts = [spine(k / 10.0) for k in range(11)]
    add(tube(pts, [0.038 - 0.0032 * k for k in range(11)], 10, 1.0, 6), grad("FFF2C0", "FFB030", 0, 1.0), METAL, 0.8)
    ramp = [rgb("A3123F"), rgb("E8262F"), rgb("FF6A1E"), rgb("FFB21E"), rgb("FFF08A")]

    def heat(t):
        t = max(0.0, min(0.999, t)) * (len(ramp) - 1)
        return mix(ramp[int(t)], ramp[int(t) + 1], t - int(t))

    random.seed(7)
    for k in range(19):
        u = 0.16 + 0.80 * k / 18.0
        root = spine(u)
        along = (spine(min(1.0, u + 0.02)) - spine(u - 0.02)).normalized()
        normal = V(-along.z, 0, along.x)
        length = 0.42 * math.sin(math.pi * (0.10 + 0.82 * k / 18.0)) + 0.07
        for s in (-1, 1):
            L = length * random.uniform(0.86, 1.10) * (1.0 if s > 0 else 0.92)
            d = (normal * s * 0.85 + along * 0.62).normalized()
            mid = root + d * L * 0.55 + along * 0.02
            end = root + d * L + along * L * 0.42
            y = 0.012 * s + (k % 3) * 0.008
            path = [root + V(0, y, 0), mid + V(0, y, 0), end + V(0, y, 0)]
            add(tube(path, [0.018, 0.050, 0.004], 8, 0.32, 8),
                lambda co, r=root, L=L, u=u: heat((co - r).length / (L * 1.35) * 0.75 + u * 0.28), PAINT, 0.35, 0.30, 0.0)
    eye = spine(0.84) + V(0, -0.07, 0)  # mata bulu
    for r, col, dy, glow in [(0.135, "FFD23C", 0.0, 0.4), (0.095, "D81B4A", -0.018, 0.25), (0.060, "3FE0D0", -0.034, 0.6), (0.028, "1E1760", -0.05, 0.0)]:
        add(ell(eye + V(0, dy, 0), (r * 0.82, 0.03, r), 3, RY(0.5)), col, GLASS, 0.85, glow)
    tip = spine(1.0)
    add(tube([tip + V(-0.03, 0, -0.05), tip + V(0.07, 0, 0.06), tip + V(0.03, 0, 0.16)], [0.04, 0.035, 0.002], 10, 0.45), "FFE46A", PAINT, 0.4, 0.8)
    for k in range(6):  # pangkal halus
        a = -1.2 + k * 0.48
        add(tube([spine(0.13), spine(0.13) + V(math.sin(a) * 0.14, -0.02, -0.06 + 0.02 * k), spine(0.13) + V(math.sin(a) * 0.20, -0.02, -0.14 + 0.05 * k)],
                 [0.012, 0.018, 0.002], 6, 0.5), "FFD9A8", CLOTH)
    for p, r in [((-0.45, -0.1, 0.62), 0.032), ((-0.34, -0.1, 0.90), 0.020), ((0.50, -0.1, 0.55), 0.034), ((0.42, -0.1, 0.30), 0.018), ((-0.05, -0.1, 1.15), 0.022)]:
        orb(V(*p), r, "FFA21E", 0.95)


def ing_crystal():
    random.seed(3)
    for x, y, r, s in [(-0.30, -0.02, 0.19, 1), (0.28, 0.0, 0.20, 2), (0.0, -0.18, 0.18, 3), (0.0, 0.14, 0.24, 4), (-0.12, -0.20, 0.10, 5), (0.20, -0.20, 0.11, 6)]:
        o = ell(V(x, y, 0.07), (r, r * 0.85, r * 0.55), 2)
        for v in o.data.vertices:
            v.co += V(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)) * r * 0.12
        for p in o.data.polygons:
            p.use_smooth = False
        add(o, "6A5A9C" if s % 2 else "7C6CB0", STONE, 0.15)
    shard((0.0, 0.02, 0.06), (0.04, -0.05, 1), 0.185, 1.10, "3A5CF0", "D8F6FF")
    shard((-0.17, -0.04, 0.06), (-0.50, -0.10, 1), 0.125, 0.76, "5A3CE0", "C9B8FF")
    shard((0.18, -0.03, 0.06), (0.52, -0.08, 1), 0.120, 0.70, "1E8AE8", "BFFBFF")
    shard((-0.06, -0.14, 0.06), (-0.18, -0.55, 1), 0.085, 0.46, "2AA8F0", "E8FDFF", 6, 0.3)
    shard((0.12, -0.13, 0.06), (0.30, -0.50, 1), 0.070, 0.36, "7A4CF0", "E6D8FF", 6, 0.3)
    shard((-0.28, -0.04, 0.05), (-0.95, -0.25, 1), 0.060, 0.34, "2A70F0", "BEE8FF")
    shard((0.28, -0.03, 0.05), (1.0, -0.2, 0.9), 0.055, 0.30, "4A52E8", "C6E0FF")
    for p, d, r, h in [((-0.46, -0.1, 0.78), (0.2, 0, 1), 0.035, 0.14), ((0.44, -0.1, 0.86), (-0.3, 0, 1), 0.04, 0.17), ((0.50, -0.1, 0.52), (0.4, 0, 1), 0.022, 0.09)]:
        shard(p, d, r, h, "5AB8FF", "F0FFFF", 5, 0.7)
    for p, r in [((-0.20, -0.24, 0.92), 0.09), ((0.24, -0.24, 1.02), 0.06), ((-0.52, -0.2, 0.38), 0.045)]:
        sparkle(V(*p), r, "FFFFFF")


def knob(c, r, color):
    add(ell(c, (r, r * 0.86, r), 4), color, PAINT, 0.35)


def crack(points):
    add(tube([V(*p) for p in points], [0.004, 0.010, 0.008, 0.002][:len(points)], 5, 1.0, 3), "9C7E66")


def ing_bone():
    a, b = V(-0.42, 0, 0.28), V(0.42, 0, 0.84)
    d = (b - a).normalized()
    n = V(-d.z, 0, d.x)
    ivory = radial("E8D3A8", "FFF8E4", (0, 0, 0.56), 0.0, 0.55)
    add(tube([a, a.lerp(b, 0.25), a.lerp(b, 0.5), a.lerp(b, 0.75), b], [0.125, 0.090, 0.082, 0.090, 0.125], 24, 0.9, 12), ivory, PAINT, 0.35)
    for end, out in ((a, -d), (b, d)):
        for s in (-1, 1):
            knob(end + n * 0.115 * s + out * 0.055, 0.145, ivory)
        add(ell(end + out * 0.02 + V(0, -0.085, 0), 0.055, 3), "E2C99A", PAINT, 0.2)
    for f in (0.34, 0.66):  # gelang emas berukir
        p = a.lerp(b, f)
        rot = d.to_track_quat("Z", "Y").to_matrix()
        add(torus(p, 0.092, 0.024, rot, 1.0, 40), "FFC93C", METAL, 0.95)
    mid = a.lerp(b, 0.5)
    add(ell(mid + V(0, -0.095, 0), (0.058, 0.035, 0.075), 2, RY(math.atan2(d.x, d.z))), "3FE0D0", GLASS, 0.95, 0.55)
    add(torus(mid + V(0, -0.088, 0), 0.068, 0.013, RX(math.pi / 2), 1.2, 32), "FFC93C", METAL, 0.95)
    for f in (0.40, 0.45, 0.55, 0.60):  # rune bercahaya
        p = a.lerp(b, f) + V(0, -0.084, 0)
        add(tube([p + n * 0.035, p + d * 0.02, p - n * 0.035], [0.006, 0.008, 0.006], 5, 1.0, 3), "5AF0E0", PAINT, 0.5, 0.95)
    crack([(-0.30, -0.10, 0.34), (-0.24, -0.095, 0.40), (-0.26, -0.092, 0.45)])
    crack([(0.33, -0.10, 0.82), (0.26, -0.095, 0.73), (0.29, -0.092, 0.68)])
    for p, r in [((-0.42, -0.2, 0.80), 0.07), ((0.45, -0.2, 0.36), 0.055)]:
        sparkle(V(*p), r, "E8FFF8")


def ing_bone_chopped():
    ivory = "F6E7C4"
    for i, (x, z, ang, ln) in enumerate([(-0.34, 0.24, 0.55, 0.24), (0.04, 0.58, -0.30, 0.28), (0.36, 0.22, 0.95, 0.22)]):
        d = V(math.cos(ang), -0.12, math.sin(ang)).normalized()
        c = V(x, 0, z)
        p0, p1 = c - d * ln / 2, c + d * ln / 2
        add(tube([p0, c, p1], [0.125, 0.108, 0.125], 24, 1.0, 8), ivory, PAINT, 0.35)
        rot = d.to_track_quat("Z", "Y").to_matrix()
        for end, s in ((p0, -1), (p1, 1)):
            face = end + d * s * 0.092
            add(ell(face, (0.112, 0.112, 0.022), 3, rot), "E7C692", PAINT, 0.15)
            add(torus(face + d * s * 0.014, 0.074, 0.016, rot, 1.0, 32), "FFF6DE", PAINT, 0.3)
            add(ell(face + d * s * 0.018, (0.052, 0.052, 0.016), 3, rot), "D9606E", PAINT, 0.45)
        if i == 1:
            add(torus(c, 0.114, 0.022, rot, 1.0, 40), "FFC93C", METAL, 0.95)
    random.seed(11)
    for k in range(9):
        p = V(random.uniform(-0.45, 0.5), random.uniform(-0.2, 0.0), random.uniform(0.02, 0.10))
        o = ell(p, random.uniform(0.022, 0.042), 1)
        for q in o.data.polygons:
            q.use_smooth = False
        add(o, ivory, PAINT, 0.3)
    for p, r in [((-0.10, -0.2, 0.30), 0.05), ((0.42, -0.2, 0.66), 0.065), ((-0.48, -0.2, 0.62), 0.045)]:
        sparkle(V(*p), r, "FFF1C0")


def ing_slime():
    random.seed(5)

    def f(u, v):  # u: 0 = dasar, 1 = puncak
        a = v * TAU
        prof = [(0.0, 0.0), (0.06, 0.52), (0.18, 0.56), (0.45, 0.47), (0.70, 0.31), (0.86, 0.15), (0.95, 0.06), (1.0, 0.0)]
        for (u0, r0), (u1, r1) in zip(prof, prof[1:]):
            if u <= u1:
                r = r0 + (r1 - r0) * (u - u0) / (u1 - u0)
                break
        drip = 1.0 + 0.11 * max(0.0, math.sin(a * 6 + 1.0)) ** 3 * max(0.0, 1.0 - u * 4.5)
        lean = 0.14 * max(0.0, u - 0.7) / 0.3
        return V(math.cos(a) * r * drip + lean * lean * 2.0, math.sin(a) * r * drip * 0.90, u * 0.96)
    add(grid(36, 64, f, wrap=True), grad("12A88A", "A6FF8A", 0.0, 0.95), GLASS, 0.95, 0.12, 0.0)
    for s in (-1, 1):
        add(ell(V(s * 0.17, -0.425, 0.42), (0.098, 0.055, 0.125), 4), "FFFFFF", GLASS, 0.9)
        add(ell(V(s * 0.16, -0.472, 0.41), (0.066, 0.030, 0.088), 3), "1A2150", GLASS, 0.95)
        orb(V(s * 0.16 - 0.022, -0.502, 0.45), 0.026, "FFFFFF")
        orb(V(s * 0.16 + 0.022, -0.500, 0.385), 0.012, "FFFFFF")
        add(ell(V(s * 0.31, -0.415, 0.30), (0.065, 0.022, 0.040), 3, RZ(s * 0.55)), "FF8FA8", PAINT, 0.1, 0.25)
    add(tube([V(-0.075, -0.50, 0.29), V(0, -0.525, 0.235), V(0.075, -0.50, 0.29)], [0.008, 0.022, 0.008], 8), "12384A")
    for p, r in [((-0.27, -0.30, 0.62), 0.055), ((0.30, -0.33, 0.18), 0.045), ((0.27, -0.30, 0.56), 0.030), ((-0.36, -0.34, 0.20), 0.028), ((0.10, -0.30, 0.74), 0.022)]:
        orb(V(*p), r, "E8FFD8", 0.55)
    add(ell(V(-0.20, -0.33, 0.66), (0.035, 0.02, 0.10), 3, RY(0.6)), "FFFFFF", GLASS, 0.9, 0.9)
    top = V(0.05, 0, 0.93)
    add(tube([top, top + V(-0.02, 0, 0.10), top + V(0.01, 0, 0.18)], [0.022, 0.016, 0.012], 8), "2E8A4A")
    blade(top + V(0, 0, 0.16), top + V(-0.24, -0.02, 0.26), 0.085, "5CD86A", 0.0, 0.14, 0.02, "C8FFB0")
    blade(top + V(0.01, 0, 0.16), top + V(0.22, -0.02, 0.30), 0.075, "7CEB6A", 0.0, 0.14, 0.02, "C8FFB0")
    for x, r in [(-0.62, 0.075), (0.60, 0.095)]:
        add(ell(V(x, -0.05, r * 0.6), (r, r, r * 0.65), 3), "3FD89A", GLASS, 0.95, 0.15)
        orb(V(x - r * 0.3, -0.05 - r, r * 0.8), r * 0.2, "FFFFFF")


def ing_flower():
    stem = [V(0.08, 0, 0.0), V(-0.07, 0, 0.22), V(0.05, 0.02, 0.44), V(0.0, 0.03, 0.62)]
    add(tube(stem, [0.048, 0.040, 0.038, 0.046], 12, 1.0, 10), grad("1F6E55", "58C870", 0, 0.6))
    blade((-0.04, -0.02, 0.18), (-0.54, -0.10, 0.34), 0.14, "2E9A6A", 0.10, 0.16, 0.05, "9CF0B0")
    blade((0.0, -0.02, 0.30), (0.46, -0.08, 0.50), 0.11, "2E9A6A", 0.10, 0.16, 0.05, "9CF0B0")
    c = V(0, -0.02, 0.76)

    def ring(n, offset, length, width, lift, forward, col_in, col_out):
        for i in range(n):
            a = TAU * i / n + offset
            d = V(math.cos(a), 0, math.sin(a))
            tip = c + d * length + V(0, -lift, 0.06)
            blade(c + d * 0.07 + V(0, forward, 0), tip, width, radial(col_in, col_out, c, 0.08, length), 0.0, 0.18, -0.05, "F6D8FF")
    ring(8, math.pi / 8, 0.53, 0.15, 0.10, 0.05, "4A1FB0", "C58CFF")
    ring(6, math.pi / 2, 0.37, 0.12, 0.26, -0.01, "9A3FE0", "FFB6F0")
    add(ell(c + V(0, -0.07, 0), (0.13, 0.09, 0.13), 4), "FFC93C", METAL, 0.8, 0.25)
    random.seed(2)
    for k in range(11):
        a = TAU * k / 11 + 0.2
        end = c + V(math.cos(a) * 0.19, -0.30 - random.uniform(0, 0.05), math.sin(a) * 0.19)
        add(tube([c + V(math.cos(a) * 0.05, -0.12, math.sin(a) * 0.05), c + V(math.cos(a) * 0.11, -0.27, math.sin(a) * 0.11), end], 0.009, 5), "FFF0A8")
        orb(end, 0.030, "FFE45C", 0.9)
    curl = [V(0.12 + 0.26 * (k / 14.0) + 0.07 * math.sin(k / 2.2), -0.08, 0.10 + 0.14 * math.sin(k / 3.4)) for k in range(15)]
    add(tube(curl, [0.014] * 9 + [0.006] * 6, 6, 1.0, 3), "7CE8A0")
    for p, r in [((-0.50, -0.2, 1.14), 0.065), ((0.52, -0.2, 1.10), 0.05), ((0.56, -0.2, 0.60), 0.035)]:
        sparkle(V(*p), r, "F0D0FF")


def ing_root():
    tan = grad("B8741E", "FFD45A", 0.05, 0.95)
    body = [V(0, 0, 0.86), V(0.02, -0.01, 0.66), V(0, -0.01, 0.46), V(-0.02, 0, 0.32)]
    add(tube(body, [0.13, 0.235, 0.20, 0.11], 32, 0.88, 12), tan, PAINT, 0.2)
    for s in (-1, 1):
        leg = [V(s * 0.05, 0, 0.36), V(s * 0.19, -0.02, 0.22), V(s * 0.18, -0.04, 0.09), V(s * 0.33, -0.07, 0.015)]
        add(tube(leg, [0.10, 0.070, 0.048, 0.010], 16, 1.0, 10), tan)
        arm = [V(s * 0.17, -0.01, 0.62), V(s * 0.38, -0.03, 0.52), V(s * 0.46, -0.05, 0.66), V(s * 0.55, -0.05, 0.74)]
        add(tube(arm, [0.072, 0.048, 0.034, 0.008], 12, 1.0, 10), tan)
        for dx, dz in [(0.55, 0.62), (0.47, 0.80)]:
            add(tube([V(s * 0.46, -0.05, 0.66), V(s * dx, -0.06, dz)], [0.020, 0.004], 6), tan)
        # mata terpejam dan pipi
        add(tube([V(s * 0.045, -0.212, 0.70), V(s * 0.085, -0.222, 0.668), V(s * 0.128, -0.200, 0.70)], [0.008, 0.018, 0.008], 8), "4A2A10")
        add(tube([V(s * 0.04, -0.205, 0.755), V(s * 0.13, -0.198, 0.77)], [0.012, 0.008], 6), "8A5214")
        add(ell(V(s * 0.135, -0.188, 0.615), (0.045, 0.018, 0.028), 3), "FF8A5A", PAINT, 0.1, 0.2)
    add(ell(V(0, -0.222, 0.585), (0.038, 0.020, 0.048), 3), "5A1E22", PAINT, 0.3)
    for z, w, y in [(0.52, 0.13, -0.19), (0.42, 0.10, -0.178), (0.34, 0.07, -0.13), (0.82, 0.08, -0.14)]:  # kerutan
        add(tube([V(-w, y + 0.035, z + 0.01), V(0, y - 0.004, z - 0.014), V(w, y + 0.035, z + 0.012)], [0.003, 0.012, 0.003], 5, 1.0, 5), "A8661A")
    random.seed(9)
    for k in range(18):  # akar rambut
        s = -1 if k % 2 else 1
        z = random.uniform(0.08, 0.55)
        x = s * random.uniform(0.14, 0.24)
        add(tube([V(x, -0.03, z), V(x + s * 0.07, -0.06, z - 0.01), V(x + s * 0.11, -0.06, z - 0.07)], [0.008, 0.005, 0.001], 5, 1.0, 4), "E8B048")
    top = V(0, 0, 0.90)
    for tip, w in [((-0.40, -0.04, 1.10), 0.10), ((-0.20, -0.02, 1.24), 0.11), ((0.06, -0.08, 1.28), 0.12), ((0.30, -0.02, 1.18), 0.11), ((0.44, 0.02, 0.98), 0.08)]:
        blade(top, tip, w, radial("2E8A3A", "9CF05A", top, 0.0, 0.45), 0.14, 0.14, 0.05, "D8FF9A", 7)
    for p in [(-0.09, -0.12, 0.99), (0.01, -0.15, 1.03), (0.10, -0.12, 0.98)]:
        add(ell(V(*p), 0.055, 3), "FF3A6A", GLASS, 0.95, 0.25)
        orb(V(*p) + V(-0.018, -0.048, 0.018), 0.012, "FFFFFF")
    for p, r in [((-0.48, -0.2, 0.90), 0.055), ((0.46, -0.2, 0.34), 0.045)]:
        sparkle(V(*p), r, "FFF6B0")


def ing_dew():
    def leafcup(u, v):  # daun talas yang mencekung menampung embun
        x = -0.60 + 1.20 * u
        w = 0.40 * math.sin(math.pi * min(1.0, u * 0.95 + 0.025)) ** 0.75
        s = v * 2.0 - 1.0
        return V(x, s * w * 0.62 - 0.03, 0.14 + 0.08 * s * s + 0.30 * (u - 0.45) ** 2 + 0.24 * s)  # tepi belakang tinggi: isi daun terlihat
    add(grid(32, 21, leafcup, thick=0.025), radial("1F8A55", "8CE86A", (0, 0, 0.1), 0.0, 0.66), PAINT, 0.3)
    mid = [leafcup(k / 8.0, 0.5) + V(0, 0, 0.022) for k in range(9)]
    add(tube(mid, [0.016] * 6 + [0.009] * 3, 6, 1.0, 4), "D2FFB0")
    for k in (2, 3, 5, 6):
        for s in (0.16, 0.84):
            add(tube([mid[k], leafcup((k + 0.8) / 8.0, (s + 0.5) / 2) + V(0, 0, 0.02), leafcup((k + 1.3) / 8.0, s) + V(0, 0, 0.018)], [0.008, 0.005, 0.001], 5, 1.0, 4), "D2FFB0")
    add(tube([V(-0.60, -0.05, 0.19), V(-0.70, -0.05, 0.14), V(-0.72, -0.05, 0.04)], [0.026, 0.020, 0.014], 8), "2E8A4A")
    add(lathe([[0, 0.14], [0.19, 0.17], [0.30, 0.34], [0.28, 0.50], [0.17, 0.70], [0.07, 0.86], [0.012, 1.02], [0, 1.03]], 48, at=(0, -0.08, 0), depth=0.92),
        grad("4AA8FF", "F4FDFF", 0.14, 0.95), GLASS, 0.98, 0.22, 0.0)
    add(ell(V(-0.13, -0.335, 0.47), (0.045, 0.022, 0.12), 3, RY(-0.35)), "FFFFFF", GLASS, 0.95, 0.95)
    orb(V(-0.06, -0.34, 0.66), 0.025, "FFFFFF", 0.95)
    add(star(V(0.07, -0.37, 0.38), 0.11, 0.016, 4, 0.22), "FFFFFF", PAINT, 0.5, 0.95)
    add(torus(V(0, -0.08, 0.17), 0.21, 0.020, None, 0.92, 48), "DCE8F8", METAL, 0.95)
    for p, r in [((-0.38, -0.20, 0.24), 0.085), ((0.38, -0.18, 0.22), 0.070), ((0.50, -0.10, 0.20), 0.038), ((-0.22, -0.28, 0.18), 0.045)]:
        orb(V(*p), r, "BFE6FF", 0.30)
        orb(V(*p) + V(-r * 0.35, -r * 0.85, r * 0.35), r * 0.20, "FFFFFF", 0.95)
    for p, r in [((-0.42, -0.2, 0.90), 0.075), ((0.40, -0.2, 0.96), 0.055), ((0.48, -0.2, 0.56), 0.04)]:
        sparkle(V(*p), r, "FFFFFF")


def dragon_scale(cx, cz, w, h, tilt, y, lo, hi):
    rot = RY(tilt)
    c = V(cx, y, cz)

    def outline(t, k):  # t 0..1 dari ujung bawah ke atas, k lebar -1..1
        half = w * math.sin(math.pi * min(1.0, t * 0.82 + 0.02)) ** 0.62 * (1.0 if t < 0.8 else 1.0 - ((t - 0.8) / 0.2) ** 2 * 0.55)
        top = 0.08 * h * (1.0 - k * k) if t > 0.999 else 0.0
        dome = -0.11 * (1.0 - k * k) * math.sin(math.pi * min(0.98, t * 0.8 + 0.1)) - 0.035 * max(0.0, 1.0 - abs(k) * 5.0)
        return c + rot @ V(k * half, dome, (t - 0.5) * h + top)

    def color(co, a=rgb(lo), b=rgb(hi)):
        q = rot.inverted() @ (co - c)
        t = q.z / h + 0.5
        band = 0.5 + 0.5 * math.sin(t * 17.0 - abs(q.x) * 16.0)
        return mix(mix(a, b, t), rgb("FFB45A"), 0.28 * band ** 6)
    add(grid(30, 25, lambda u, v: outline(u, v * 2 - 1), thick=0.05), color, METAL, 0.9, 0.08, 0.0)
    rim = [outline(k / 20.0, -1) for k in range(21)] + [outline(1.0, -1 + k / 6.0) for k in range(1, 12)] + [outline(1.0 - k / 20.0, 1) for k in range(21)]
    add(tube(rim, 0.026 * (w / 0.4) ** 0.5, 8, 1.0, 3), "FFC93C", METAL, 0.95)
    ridge = [outline(0.06 + k * 0.11, 0) + rot @ V(0, -0.03, 0) for k in range(8)]
    add(tube(ridge, [0.008, 0.020, 0.024, 0.024, 0.022, 0.018, 0.012, 0.005], 8, 1.0, 4), "FFD86A", METAL, 0.95)
    for t in (0.32, 0.52, 0.72):
        for s in (-1, 1):
            add(tube([outline(t, 0), outline(t + 0.09, 0.45 * s) + rot @ V(0, -0.022, 0), outline(t + 0.17, 0.80 * s) + rot @ V(0, -0.012, 0)],
                     [0.011, 0.007, 0.002], 6, 1.0, 5), "FF8A5A", METAL, 0.8, 0.2)


def ing_scale():
    dragon_scale(-0.36, 0.45, 0.25, 0.72, -0.72, 0.09, "5A0E3A", "C8244A")
    dragon_scale(0.36, 0.43, 0.24, 0.68, 0.74, 0.10, "5A0E3A", "B81E58")
    dragon_scale(0.0, 0.57, 0.36, 1.06, 0.03, -0.03, "8A1030", "FF5A2E")
    add(ell(V(-0.015, -0.175, 0.80), (0.060, 0.035, 0.085), 2), "3FE0D0", GLASS, 0.95, 0.6)
    add(torus(V(-0.015, -0.165, 0.80), 0.070, 0.014, RX(math.pi / 2), 1.3, 32), "FFC93C", METAL, 0.95)
    for p, r in [((-0.44, -0.2, 1.02), 0.065), ((0.45, -0.2, 0.96), 0.05), ((0.46, -0.2, 0.14), 0.038)]:
        sparkle(V(*p), r, "FFE8A0")


ALL = ["mushroom", "mint", "phoenix", "crystal", "bone", "bone_chopped", "slime", "flower", "root", "dew", "scale"]


def build(name, out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts.clear()
    globals()["ing_" + name]()
    mat = bpy.data.materials.new("p")
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.data.materials.clear()
        o.data.materials.append(mat)
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = "Body"
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tris > 10000:  # cukup ringan untuk HP: banyak bahan tampil sekaligus
        m = o.modifiers.new("d", "DECIMATE")
        m.ratio = 10000 / tris
        bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.export_scene.gltf(filepath=f"{out}/ing_{name}.glb", export_format="GLB", export_yup=True, export_apply=False,
                              export_animations=False, export_vertex_color="ACTIVE", export_materials="EXPORT")
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    print(f"JADI {name}: {len(o.data.vertices)} titik, {tris} segitiga")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    for name in (args[1:] or ALL):
        build(name, args[0])
