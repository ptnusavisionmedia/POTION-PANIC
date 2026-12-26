"""Kuali, jamur, dan latar toko 3D.
blender --background --factory-startup --python toko3d.py -- <folder_model>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dasar import *

OUT = sys.argv[sys.argv.index("--") + 1]
V = Vector


def clear():
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o)


# ---------------------------------------------------------------- kuali (tinggi ±1.9, pijakan di 0)
def cauldron():
    parts = [lathe([(0, 0.34), (0.42, 0.37), (0.74, 0.52), (0.93, 0.80), (0.95, 1.08), (0.84, 1.36), (0.70, 1.52), (0.72, 1.62),
                    (0.66, 1.64), (0.60, 1.56), (0.66, 1.34), (0, 1.30)], "iron", 72)]
    parts.append(torus((0, 0, 1.62), 0.74, 0.11, "gold", seg=72))
    parts.append(torus((0, 0, 0.98), 0.952, 0.05, "iron_dark", seg=72))
    for i in range(14):
        a = 6.2832 * i / 14 + 0.22
        parts.append(ellipsoid((0.99 * math.cos(a), 0.99 * math.sin(a), 0.98), (0.055,) * 3, "gold", 2))
    for k in range(3):  # kaki melengkung
        a = 6.2832 * k / 3 + math.radians(90)
        d = V((math.cos(a), math.sin(a), 0))
        parts.append(fuse(chain([d * 0.56 + V((0, 0, 0.56)), d * 0.80 + V((0, 0, 0.32)), d * 0.78 + V((0, 0, 0.08))],
                                [0.19, 0.11, 0.13]), "leg", "iron_dark", 0.025, 4, 700))
    for s in (-1, 1):
        parts.append(ellipsoid((s * 0.90, 0, 1.30), (0.10, 0.17, 0.12), "iron_dark"))
        parts.append(torus((s * 1.01, 0, 1.15), 0.17, 0.038, "gold", rot=(0, math.radians(90 + s * 16), 0), seg=32))
    # lambang bulan sabit
    pts = [(0.20 * math.cos(a), 0.20 * math.sin(a)) for a in (math.radians(x) for x in range(70, 291, 20))]
    pts += [(0.075 + 0.145 * math.cos(a), 0.145 * math.sin(a)) for a in (math.radians(x) for x in range(255, 104, -30))]
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, -0.985 - 0.0, 0.76 + z)) for x, z in pts])
    moon = obj("moon", bm, "gold", False)
    apply(moon, "SOLIDIFY", thickness=0.07, offset=0)
    parts.append(moon)
    body = join(parts, "Pot")
    logs = []
    for k in range(3):
        a = math.radians(20 + 60 * k)
        d = V((math.cos(a), math.sin(a), 0))
        z = 0.11 + 0.05 * k
        logs.append(tube([-d * 0.95 + V((0, 0, z)), d * 0.95 + V((0, 0, z))], 0.115, "wood_dark" if k % 2 else "wood"))
        for s in (-1, 1):
            cap = ellipsoid((0, 0, 0), (0.02, 0.095, 0.095), "cork")
            cap.data.transform(Matrix.Translation(d * s * 0.955 + V((0, 0, z))) @ Matrix.Rotation(a, 4, "Z"))
            logs.append(cap)
    join(logs, "Logs")


def ladle():
    parts = [tube([(0, 0, 0), (0.06, 0, 0.6), (0.22, 0, 1.15), (0.36, 0, 1.22)], 0.055, "wood"),
             ellipsoid((0, 0, -0.02), (0.17, 0.17, 0.10), "wood_dark"),
             ellipsoid((0.37, 0, 1.225), (0.08, 0.08, 0.08), "gold")]
    join(parts, "Ladle")


def mushroom():
    parts = [fuse(chain([(0, 0, 0.06), (0.02, 0, 0.30), (0, 0, 0.55)], [0.22, 0.15, 0.13]), "stem", "cream", 0.02, 4, 900),
             lathe([(0, 0.98), (0.20, 0.95), (0.40, 0.82), (0.52, 0.64), (0.54, 0.52), (0.46, 0.47), (0.20, 0.53), (0, 0.55)], "red", 48),
             lathe([(0.45, 0.475), (0.20, 0.50), (0.10, 0.54)], "gill", 48)]
    for x, y, z, r in ((0.0, -0.20, 0.945, 0.11), (-0.34, -0.28, 0.81, 0.085), (0.36, -0.30, 0.76, 0.095), (0.10, -0.50, 0.66, 0.07),
                       (-0.22, 0.34, 0.84, 0.09), (0.40, 0.20, 0.80, 0.07)):
        n = V((x, y, (z - 0.45) * 0.9)).normalized()
        o = ellipsoid((0, 0, 0), (r, r, r * 0.35), "cream")
        o.data.transform(Matrix.Translation((x, y, z)) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4())
        parts.append(o)
    for i in range(9):
        a = 6.2832 * i / 9
        base = V((0.22 * math.cos(a), 0.22 * math.sin(a), 0))
        parts.append(tube([base, base * 1.35 + V((0, 0, 0.14)), base * 1.8 + V((0, 0, 0.19))], 0.035, "green" if i % 2 else "leaf",
                          [1.0, 0.7, 0.05], 2))
    join(parts, "Mushroom")


# ---------------------------------------------------------------- toko
def bottle(at, kind, liquid, s=1.0):
    profile = [[(0, 0), (0.20, 0.01), (0.25, 0.14), (0.22, 0.30), (0.09, 0.40), (0.08, 0.52), (0, 0.52)],
               [(0, 0), (0.17, 0.01), (0.18, 0.40), (0.14, 0.48), (0.07, 0.52), (0.07, 0.62), (0, 0.62)],
               [(0, 0), (0.12, 0.01), (0.27, 0.10), (0.20, 0.24), (0.08, 0.34), (0.07, 0.48), (0, 0.48)]][kind]
    top = profile[-1][1]
    o = [lathe([(r * s, z * s) for r, z in profile], liquid, 24, at),
         lathe([(0, 0), (0.09 * s, 0), (0.10 * s, 0.10 * s), (0, 0.11 * s)], "cork", 20, (at[0], at[1], at[2] + top * s))]
    return o


def shop():
    wall, shelves = [], []
    wall.append(slab((16, 0.3, 9), (0, 3.45, 3.0), "wall", 0))
    for row in range(16):  # batu bata timbul, acak
        x = -8.0 + (row % 2) * 0.45
        while x < 8.0:
            w = random.uniform(0.8, 1.05)
            if random.random() < 0.55 and not (-1.9 < x < 1.9 and 1.6 < row * 0.42 - 0.2 < 5.0):
                wall.append(slab((w - 0.09, 0.14, 0.33), (x + w / 2, 3.28, -0.2 + row * 0.42),
                                 random.choice(["brick", "brick", "brick_light"]), 0.05))
            x += w
    # jendela lengkung dengan langit malam dan bulan
    def arch(r, y, material, depth):
        pts = [(-r, 1.7), (r, 1.7)] + [(r * math.cos(math.radians(a)), 3.5 + r * math.sin(math.radians(a))) for a in range(0, 181, 12)]
        bm = bmesh.new()
        bm.faces.new([bm.verts.new((x, y, z)) for x, z in pts])
        o = obj("arch", bm, material, False)
        apply(o, "SOLIDIFY", thickness=depth, offset=0)
        return o
    wall.append(arch(1.60, 3.20, "wood_dark", 0.20))
    wall.append(arch(1.38, 3.06, "night", 0.06))
    wall.append(ellipsoid((0.62, 2.99, 3.85), (0.40, 0.05, 0.40), "moon"))
    for x, z, r in ((0.50, 3.95, 0.09), (0.74, 3.74, 0.06)):
        wall.append(ellipsoid((x, 2.95, z), (r, 0.02, r), "moon_dark"))
    for x, z in ((-0.9, 4.2), (-0.4, 3.6), (-1.1, 3.0), (0.1, 4.5), (1.0, 2.8), (-0.2, 2.5)):
        wall.append(ellipsoid((x, 2.98, z), (0.035, 0.02, 0.035), "moon"))
    wall.append(slab((0.12, 0.12, 3.3), (0, 2.96, 3.3), "wood", 0.03))
    wall.append(slab((2.8, 0.12, 0.12), (0, 2.95, 3.25), "wood", 0.03))
    wall.append(slab((3.5, 0.55, 0.20), (0, 3.02, 1.64), "wood", 0.06))
    # rak dan botol
    colors = ["glass_green", "glass_red", "glass_blue", "glass_purple", "glass_gold"]
    for side in (-1, 1):
        for z in (2.35, 3.75):
            shelves.append(slab((3.0, 0.62, 0.14), (side * 4.1, 2.98, z), "wood", 0.04))
            for bx in (-1.25, 1.25):
                shelves.append(tube([(side * 4.1 + bx, 3.25, z - 0.55), (side * 4.1 + bx, 2.82, z - 0.08)], 0.07, "wood_dark"))
            x = -1.15
            while x < 1.2:
                shelves += bottle((side * 4.1 + x, 2.92, z + 0.07), random.randrange(3), random.choice(colors), random.uniform(0.9, 1.25))
                x += random.uniform(0.50, 0.66)
    # ikat tanaman kering tergantung
    for x in (-5.6, -2.5, 2.5, 5.6):
        wall.append(tube([(x, 3.0, 6.0), (x, 3.0, 5.0)], 0.02, "leather"))
        for i in range(9):
            a = random.uniform(-0.5, 0.5)
            wall.append(tube([(x, 3.0, 5.0), (x + a * 0.6, 2.96, 4.5), (x + a, 2.95, 4.2 - random.uniform(0, 0.2))], 0.05,
                             "leaf" if i % 2 else "green", [0.4, 1.0, 0.05], 2))
        wall.append(torus((x, 3.0, 5.0), 0.07, 0.035, "scarf", seg=20))
    # lantai
    for i in range(14):
        wall.append(slab((1.12, 8, 0.2), (-7.3 + i * 1.13, 0.2, -1.25), "floor" if i % 2 else "floor_light", 0.03))
    join(wall + shelves, "Room")
    counter = [slab((15, 1.25, 0.22), (0, -0.0, 0.62), "counter_top", 0.07), slab((15, 0.9, 1.6), (0, 0.05, -0.30), "wood_dark", 0.04)]
    for i in range(9):
        x = -6.8 + i * 1.7
        counter.append(slab((1.45, 0.10, 1.05), (x, -0.43, -0.20), "wood", 0.07))
        counter.append(slab((1.05, 0.08, 0.68), (x, -0.49, -0.20), "wood_light", 0.05))
        counter.append(ellipsoid((x, -0.55, -0.20), (0.11, 0.05, 0.11), "gold"))
    counter.append(slab((15, 0.10, 0.09), (0, -0.62, 0.55), "gold", 0.03))
    join(counter, "Counter")
    lantern = [tube([(0, 0, 0), (0, 0, -1.0)], 0.018, "iron_dark"),
               lathe([(0, -0.96), (0.14, -1.0), (0.30, -1.14), (0.24, -1.17), (0, -1.14)], "iron", 32),
               lathe([(0, -1.14), (0.19, -1.16), (0.23, -1.35), (0.19, -1.54), (0, -1.56)], "lamp", 32),
               lathe([(0, -1.54), (0.21, -1.53), (0.16, -1.66), (0, -1.70)], "iron", 32)]
    for i in range(4):
        a = 6.2832 * i / 4 + 0.78
        c, s_ = math.cos(a), math.sin(a)
        lantern.append(tube([(0.19 * c, 0.19 * s_, -1.14), (0.245 * c, 0.245 * s_, -1.35), (0.19 * c, 0.19 * s_, -1.55)], 0.018, "iron"))
    join(lantern, "Lantern")


for name, build in (("cauldron", cauldron), ("ladle", ladle), ("mushroom", mushroom), ("shop", shop)):
    clear()
    build()
    export(os.path.join(OUT, name + ".glb"))
    print("SELESAI", name, sum(len(o.data.polygons) for o in sc.collection.objects if o.type == "MESH"))
