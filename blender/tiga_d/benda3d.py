"""Bahan, botol ramuan, perabot, ikon upgrade, meja. Semua berdiri di z=0, tinggi ±1.
blender --background --factory-startup --python benda3d.py -- <folder_model>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dasar import *

OUT = sys.argv[sys.argv.index("--") + 1]
V = Vector


def clear():
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o)


def E(c, r, m, sub=3):
    return ellipsoid(c, (r, r, r) if isinstance(r, float) else r, m, sub)


def turned(o, at, direction):
    """Arahkan sumbu Z benda ke arah tertentu."""
    o.data.transform(Matrix.Translation(at) @ V(direction).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4())
    return o


def flat(points, m, depth=0.08, y=0.0, bevel=0.02):
    bm = bmesh.new()
    bm.faces.new([bm.verts.new((x, y, z)) for x, z in points])
    o = obj("flat", bm, m, False)
    apply(o, "SOLIDIFY", thickness=depth, offset=0)
    if bevel:
        apply(o, "BEVEL", width=bevel, segments=2)
    return o


def gem(at, r, h, m, lean=(0, 0, 1)):
    o = lathe([(0, 0), (r * 0.75, 0.04), (r, h * 0.62), (0, h)], m, 6)
    for p in o.data.polygons:
        p.use_smooth = False
    return turned(o, at, lean)


def disc_of(points):
    return [(math.cos(math.radians(a)) * r + cx, math.sin(math.radians(a)) * r + cz) for a, r, cx, cz in points]


# ---------------------------------------------------------------- bahan
def ing_mushroom():
    lathe([(0, 0.02), (0.14, 0.0), (0.12, 0.45), (0, 0.5)], "cream", 24)
    lathe([(0, 0.98), (0.24, 0.93), (0.46, 0.72), (0.50, 0.55), (0.42, 0.48), (0.16, 0.52), (0, 0.54)], "red", 40)
    for x, y, z, r in ((0, -0.22, 0.93, 0.10), (-0.32, -0.30, 0.74, 0.08), (0.33, -0.31, 0.72, 0.085), (0.08, -0.46, 0.62, 0.06)):
        turned(E((0, 0, 0), (r, r, r * 0.35), "cream"), (x, y, z), (x, y, z - 0.4))
    lathe([(0, 0), (0.07, 0), (0.06, 0.2), (0, 0.22)], "cream", 16, (0.34, -0.14, 0))
    lathe([(0, 0.42), (0.14, 0.36), (0.19, 0.24), (0.15, 0.19), (0, 0.22)], "red", 24, (0.34, -0.14, 0))


def leaf_shape(base, tip, width, m):
    base, tip = V(base), V(tip)
    d = tip - base
    side = d.cross(V((0, 1, 0))).normalized()
    pts = []
    for u, w in ((0, 0.05), (0.18, 0.7), (0.42, 1.0), (0.68, 0.75), (1.0, 0.0)):
        pts.append(base + d * u + side * width * w)
    for u, w in ((0.68, 0.75), (0.42, 1.0), (0.18, 0.7)):
        pts.append(base + d * u - side * width * w)
    bm = bmesh.new()
    bm.faces.new([bm.verts.new(p) for p in pts])
    o = obj("leaf", bm, m, False)
    apply(o, "SOLIDIFY", thickness=0.06, offset=0)
    apply(o, "BEVEL", width=0.018, segments=2)
    tube([base, base + d * 0.5 + V((0, -0.06, 0)), base + d * 0.9 + V((0, -0.035, 0))], 0.022, "leaf", [1.0, 0.7, 0.1], 2)


def ing_mint():
    tube([(0, 0, 0), (0.02, 0, 0.22), (0, 0, 0.36)], 0.045, "leaf")
    leaf_shape((0, -0.02, 0.28), (0, -0.05, 1.08), 0.27, "green")
    leaf_shape((-0.02, 0.02, 0.25), (-0.55, 0, 0.72), 0.22, "green")
    leaf_shape((0.02, 0.02, 0.25), (0.55, 0, 0.72), 0.22, "green")
    for x, z in ((-0.42, 0.95), (0.40, 1.0)):
        gem((x, -0.05, z), 0.06, 0.18, "cBFF6FF")


def ing_phoenix():
    spine = [(-0.25, 0, 0.02), (-0.10, 0, 0.35), (0.12, 0, 0.72), (0.36, 0, 1.08)]
    tube(spine, 0.028, "cream", [1.2, 1.0, 0.7, 0.2], 2)
    for i, (z, w, m) in enumerate(((0.30, 0.30, "red"), (0.46, 0.34, "red"), (0.62, 0.33, "cFF7A3A"), (0.77, 0.28, "cFF7A3A"), (0.91, 0.19, "cFFD04A"))):
        x = -0.10 + (z - 0.30) * 0.62
        for s in (-1, 1):
            leaf = flat([(x, z - 0.02), (x + s * w * 0.9, z + 0.02), (x + s * w, z + 0.20), (x + s * w * 0.45, z + 0.14), (x + 0.04, z + 0.16)],
                        m, 0.06, 0.01 * s + i * 0.004)
    E((0.36, 0, 1.10), (0.07, 0.04, 0.11), "cFFD04A")
    for x, z in ((-0.45, 0.62), (0.52, 0.48)):
        E((x, -0.03, z), 0.045, "cFF7A3A", 2)


def ing_crystal():
    gem((0, 0, 0.12), 0.24, 0.95, "c8FD8FF")
    gem((-0.22, -0.04, 0.10), 0.15, 0.62, "c6FB0F0", (-0.45, 0, 1))
    gem((0.23, -0.02, 0.10), 0.13, 0.55, "cBFEFFF", (0.5, 0, 1))
    fuse([E((x, y, 0.08), (0.24, 0.20, 0.13), "x") for x, y in ((-0.2, 0), (0.18, -0.05), (0.02, 0.12))], "rock", "c8C87A8", 0.035, 2, 500)


def ing_bone():
    for s in (-1, 1):
        for dz in (-0.12, 0.12):
            E((s * 0.46, 0, 0.45 + s * 0.20 + dz), 0.145, "cream")
    tube([(-0.44, 0, 0.26), (0.44, 0, 0.66)], 0.105, "cream")


def ing_bone_chopped():
    for x, z, a in ((-0.34, 0.16, 0.5), (0.02, 0.42, -0.25), (0.36, 0.18, 0.9)):
        o = fuse(chain([(x - 0.15 * math.cos(a), 0, z - 0.15 * math.sin(a)), (x + 0.15 * math.cos(a), 0, z + 0.15 * math.sin(a))], [0.11, 0.11]),
                 "piece", "cream", 0.025, 3, 500)


def ing_slime():
    lathe([(0, 0.0), (0.46, 0.02), (0.55, 0.16), (0.48, 0.42), (0.30, 0.70), (0.12, 0.88), (0.05, 0.98), (0, 0.99)], "c8ED16A", 40)
    for s in (-1, 1):
        E((s * 0.17, -0.46, 0.42), (0.085, 0.05, 0.11), "pupil")
        E((s * 0.17 - 0.03, -0.505, 0.47), 0.028, "shine", 2)
    tube([(-0.10, -0.52, 0.25), (0, -0.55, 0.19), (0.10, -0.52, 0.25)], 0.025, "pupil", [0.5, 1.0, 0.5], 2)
    E((-0.24, -0.30, 0.66), (0.07, 0.04, 0.09), "cC6F29A")


def ing_flower():
    tube([(0.08, 0, 0), (-0.06, 0, 0.26), (0.04, 0, 0.52)], 0.04, "leaf")
    leaf_shape((-0.02, 0, 0.2), (-0.45, 0, 0.42), 0.14, "green")
    for i in range(6):
        a = 6.2832 * i / 6
        d = V((math.cos(a), math.sin(a), 0))
        o = fuse(chain([d * 0.06 + V((0, 0, 0.55)), d * 0.28 + V((0, 0, 0.72)), d * 0.30 + V((0, 0, 1.02))], [0.09, 0.15, 0.025]),
                 "petal", "cA77BF3" if i % 2 else "cC39BFF", 0.022, 3, 500)
    E((0, 0, 0.80), 0.12, "gold")
    for x, z in ((-0.14, 1.04), (0.02, 1.10), (0.15, 1.02)):
        E((x, -0.12, z), 0.035, "cFFE066", 2)


def ing_root():
    tube([(0.04, 0, 1.0), (-0.14, 0, 0.74), (0.14, 0, 0.56), (-0.10, 0, 0.34), (0.06, 0, 0.02)], 0.14, "cF2D05A", [1.0, 0.95, 0.8, 0.55, 0.1], 5)
    tube([(-0.10, 0, 0.72), (-0.40, 0, 0.62), (-0.46, 0, 0.36)], 0.07, "cF2D05A", [1.0, 0.6, 0.05], 3)
    tube([(0.10, 0, 0.55), (0.40, 0, 0.66), (0.50, 0, 0.92)], 0.07, "cF2D05A", [1.0, 0.6, 0.05], 3)
    leaf_shape((0.02, 0, 0.98), (-0.25, 0, 1.22), 0.10, "green")
    leaf_shape((0.04, 0, 0.98), (0.30, 0, 1.18), 0.10, "green")


def ing_dew():
    leaf_shape((-0.62, -0.02, 0.14), (0.62, -0.05, 0.30), 0.30, "green")
    lathe([(0, 0.16), (0.24, 0.22), (0.30, 0.42), (0.22, 0.62), (0.08, 0.82), (0, 0.98)], "cCDEBFF", 36, (0, -0.10, 0))
    E((-0.10, -0.36, 0.52), (0.07, 0.04, 0.11), "shine", 2)
    for x, z, r in ((-0.38, 0.36, 0.11), (0.38, 0.42, 0.085)):
        E((x, -0.12, z), r, "cCDEBFF")


def ing_scale():
    outline = [(-0.46, 0.80), (-0.24, 1.00), (0, 1.06), (0.24, 1.00), (0.46, 0.80), (0.40, 0.42), (0.20, 0.16), (0, 0.04), (-0.20, 0.16), (-0.40, 0.42)]
    flat(outline, "gold", 0.14, 0.04, 0.035)
    flat([(x * 0.80, 0.08 + z * 0.84) for x, z in outline], "c3FAF8F", 0.14, -0.04, 0.035)
    for k in (-0.18, 0.0, 0.18):
        tube([(k * 0.3, -0.13, 0.18), (k, -0.14, 0.55), (k * 1.25, -0.13, 0.86)], 0.022, "c7FE0C0", [0.2, 1.0, 0.4], 2)


# ---------------------------------------------------------------- botol
POTIONS = {"r01": "8ED16A", "r02": "E4586E", "r03": "6E8CE4", "r04": "D9D2C0", "r05": "5AD1C8", "r06": "FFD866", "r07": "FF9AC1",
           "r08": "C08A54", "r09": "A77BF3", "r10": "FFE45C", "r11": "BFE8EC", "r12": "FF7A45", "failed": "77716A"}
SHAPES = [
    [(0, 0), (0.30, 0.02), (0.42, 0.20), (0.38, 0.46), (0.15, 0.62), (0.12, 0.80), (0, 0.80)],
    [(0, 0), (0.28, 0.02), (0.30, 0.55), (0.24, 0.66), (0.11, 0.72), (0.11, 0.88), (0, 0.88)],
    [(0, 0), (0.18, 0.02), (0.44, 0.14), (0.34, 0.36), (0.14, 0.52), (0.11, 0.76), (0, 0.76)],
    [(0, 0), (0.22, 0.02), (0.20, 0.20), (0.36, 0.42), (0.34, 0.60), (0.12, 0.72), (0.11, 0.86), (0, 0.86)],
    [(0, 0), (0.40, 0.02), (0.32, 0.30), (0.14, 0.64), (0.10, 0.84), (0, 0.84)],
    [(0, 0), (0.14, 0.02), (0.20, 0.10), (0.19, 0.74), (0.10, 0.84), (0.10, 0.94), (0, 0.94)],
]


def symbol(kind, z):
    if kind % 4 == 0:
        flat([(0, z + 0.12), (0.10, z), (0, z - 0.12), (-0.10, z)], "gold", 0.04, -0.47, 0.01)
    elif kind % 4 == 1:
        for x, dz in ((-0.05, 0.04), (0.05, 0.04), (0, -0.04)):
            E((x, -0.47, z + dz), 0.05, "red", 2)
    elif kind % 4 == 2:
        flat([(0, z + 0.13), (0.035, z + 0.035), (0.13, z), (0.035, z - 0.035), (0, z - 0.13), (-0.035, z - 0.035), (-0.13, z), (-0.035, z + 0.035)],
             "gold", 0.04, -0.47, 0.006)
    else:
        leaf_shape((-0.08, -0.47, z - 0.08), (0.08, -0.47, z + 0.10), 0.06, "green")


def potion(name, index):
    color = "c" + POTIONS[name]
    shape = SHAPES[index % len(SHAPES)]
    top = shape[-1][1]
    lathe(shape, color, 36)
    torus((0, 0, top), 0.125, 0.035, "gold", seg=28)
    lathe([(0, top), (0.09, top), (0.115, top + 0.15), (0, top + 0.16)], "cork", 24)
    width = max(r for r, z in shape if 0.1 < z < 0.5) if any(0.1 < z < 0.5 for r, z in shape) else 0.34
    E((0, -width + 0.05, 0.30), (0.17, 0.07, 0.17), "cream")
    o = sc.collection.objects[-1]
    symbol(index, 0.30)
    for x in list(sc.collection.objects):
        if x.name.startswith(("flat", "e", "leaf", "t")) and x != o:
            ys = [v.co.y for v in x.data.vertices]
            if ys and max(ys) < -0.4:
                x.data.transform(Matrix.Translation((0, 0.47 - width - 0.045, 0)))
    E((-width * 0.62, -width * 0.62, top * 0.52), (0.035, 0.03, 0.13), "shine", 2)


# ---------------------------------------------------------------- perabot dan ikon
def crate():
    slab((1.30, 1.10, 0.12), (0, 0, 0.06), "wood_dark", 0.03)
    for s in (-1, 1):
        slab((1.34, 0.12, 0.30), (0, s * 0.55, 0.19), "wood", 0.04)
        slab((0.12, 1.02, 0.30), (s * 0.61, 0, 0.19), "wood", 0.04)
        for t in (-1, 1):
            slab((0.16, 0.16, 0.40), (s * 0.61, t * 0.55, 0.22), "wood_light", 0.04)


def board():
    slab((1.5, 1.2, 0.16), (0, 0, 0.08), "wood_light", 0.07)
    torus((0.92, 0, 0.08), 0.17, 0.06, "wood_light", seg=28)
    for x, y, a, ln in ((-0.2, 0.15, 0.3, 0.5), (0.15, -0.2, -0.2, 0.4)):
        slab((ln, 0.025, 0.01), (x, y, 0.163), "wood", 0, (0, 0, a))


def bin_():
    lathe([(0, 0), (0.42, 0.01), (0.50, 0.90), (0.44, 0.92), (0.38, 0.86), (0, 0.30)], "wood", 24)
    for z, r in ((0.18, 0.445), (0.66, 0.485)):
        torus((0, 0, z), r, 0.04, "c8C87A8", seg=40)
    torus((0, 0, 0.91), 0.485, 0.045, "iron_dark", seg=40)
    flat([(-0.07, 0.58), (0.07, 0.58), (0.07, 0.44), (0.16, 0.44), (0, 0.28), (-0.16, 0.44), (-0.07, 0.44)], "cream", 0.05, -0.50, 0.008)


def book():
    slab((1.0, 0.30, 1.20), (0, 0, 0.62), "c8A5CD0", 0.06)
    slab((0.90, 0.24, 1.08), (0.07, 0, 0.62), "cream", 0.02)
    slab((1.0, 0.07, 1.20), (0, -0.17, 0.62), "c8A5CD0", 0.03)
    slab((0.14, 0.09, 1.22), (-0.45, -0.17, 0.62), "c6C44AE", 0.03)
    pts = [(0.22 * math.cos(math.radians(a)) + 0.05, 0.22 * math.sin(math.radians(a)) + 0.66) for a in range(70, 291, 20)]
    pts += [(0.075 + 0.16 * math.cos(math.radians(a)) + 0.05, 0.16 * math.sin(math.radians(a)) + 0.66) for a in range(255, 104, -30)]
    flat(pts, "gold", 0.06, -0.22, 0.01)
    for x in (-0.33, 0.43):
        for z in (0.12, 1.12):
            E((x, -0.21, z), 0.055, "gold", 2)


def up_knife():
    flat([(-0.08, 0.42), (0.14, 0.40), (0.20, 0.90), (0.12, 1.20), (-0.08, 0.95)], "cCFD6E6", 0.07)
    slab((0.42, 0.18, 0.11), (0.02, 0, 0.38), "gold", 0.035)
    tube([(0.01, 0, 0.34), (-0.02, 0, 0.02)], 0.09, "wood_dark")
    E((-0.02, 0, 0.02), 0.10, "gold")


def up_broom():
    tube([(0.45, 0, 1.20), (-0.02, 0, 0.55)], 0.055, "wood")
    for i in range(13):
        x = -0.50 + i * 0.055
        tube([(-0.05, (i % 3 - 1) * 0.05, 0.54), (x * 0.9, (i % 3 - 1) * 0.08, 0.04 + 0.03 * (i % 2))], 0.04, "straw" if i % 2 else "straw_dark", [1.0, 0.5], 2)
    torus((-0.07, 0, 0.50), 0.11, 0.05, "c8A5CD0", rot=(0, math.radians(36), 0), seg=24)


def up_chair():
    slab((0.82, 0.70, 0.16), (0, 0, 0.45), "wood", 0.05)
    E((0, -0.02, 0.56), (0.36, 0.30, 0.11), "red")
    for s in (-1, 1):
        for t in (-1, 1):
            tube([(s * 0.34, t * 0.27, 0), (s * 0.34, t * 0.27, 0.44)], 0.06, "wood_dark")
        tube([(s * 0.34, 0.30, 0.5), (s * 0.34, 0.32, 1.22)], 0.065, "wood_dark")
        E((s * 0.34, 0.32, 1.26), 0.09, "gold")
    E((0, 0.29, 0.92), (0.31, 0.10, 0.26), "red")
    E((0, 0.18, 0.92), (0.07, 0.04, 0.07), "gold", 2)


def up_register():
    slab((1.10, 0.75, 0.45), (0, 0, 0.24), "cE4586E", 0.10)
    slab((0.95, 0.45, 0.34), (0, 0.14, 0.62), "cE4586E", 0.09)
    slab((0.60, 0.05, 0.20), (0, -0.10, 0.66), "c2B2857", 0.02)
    for i in range(4):
        for j in range(2):
            E((-0.30 + i * 0.20, -0.39, 0.16 + j * 0.16), (0.065, 0.05, 0.055), "cream", 2)
    for x, z in ((0.34, 0.86), (0.46, 0.96)):
        turned(lathe([(0, -0.04), (0.17, -0.035), (0.17, 0.035), (0, 0.04)], "gold", 24), (x, 0, z), (0.2, -1, 0.1))


def plus(x, z):
    for size in ((0.34, 0.14, 0.12), (0.12, 0.14, 0.34)):
        slab(size, (x, -0.62, z), "c8ED16A", 0.035)


def pot_small(liquid="c5AD1C8"):
    lathe([(0, 0.12), (0.36, 0.20), (0.48, 0.45), (0.44, 0.68), (0.36, 0.76), (0, 0.72)], "iron", 36)
    torus((0, 0, 0.77), 0.38, 0.065, "gold", seg=36)
    E((0, 0, 0.77), (0.33, 0.33, 0.06), liquid)
    for k in range(3):
        a = 6.2832 * k / 3 + 1.57
        E((0.30 * math.cos(a), 0.30 * math.sin(a), 0.12), 0.11, "iron_dark")


def up_cauldron():
    pot_small()
    plus(0.45, 0.30)


def up_pot_guard():
    pot_small()
    flat([(0.18, 0.62), (0.68, 0.62), (0.64, 0.28), (0.43, 0.06), (0.22, 0.28)], "gold", 0.09, -0.54)
    flat([(0.25, 0.56), (0.61, 0.56), (0.58, 0.31), (0.43, 0.15), (0.28, 0.31)], "c6E8CE4", 0.09, -0.59)


def up_fire():
    for s in (-1, 1):
        tube([(-0.55, s * 0.18, 0.10 + 0.05 * s), (0.55, -s * 0.18, 0.10 + 0.05 * s)], 0.11, "wood")
    for x, h, r, m in ((0, 1.10, 0.30, "cFF7A2E"), (-0.28, 0.75, 0.20, "cFF9A3C"), (0.28, 0.80, 0.20, "cFF9A3C"), (0, 0.66, 0.20, "cFFD84A")):
        lathe([(0, 0.14), (r * 0.8, 0.22), (r, 0.40), (r * 0.6, 0.66), (0, h)], m, 20, (x, -0.22 if m == "cFFD84A" else 0, 0))


def up_book():
    book()
    plus(0.45, 0.25)


def up_knife_():
    up_knife()


def coin():
    turned(lathe([(0, -0.07), (0.44, -0.06), (0.48, 0), (0.44, 0.06), (0, 0.07)], "gold", 32), (0, 0, 0.5), (0, -1, 0))
    flat([(0, 0.74), (0.07, 0.57), (0.24, 0.5), (0.07, 0.43), (0, 0.26), (-0.07, 0.43), (-0.24, 0.5), (-0.07, 0.57)], "cFFE59A", 0.06, -0.08, 0.008)


def heart():
    fuse(chain([(0, 0, 0.14), (-0.22, 0, 0.55)], [0.07, 0.27]) + chain([(0, 0, 0.14), (0.22, 0, 0.55)], [0.07, 0.27]), "heart", "red", 0.028, 4, 900)


def star():
    pts = [(math.cos(1.5708 + i * 0.6283) * (0.5 if i % 2 == 0 else 0.21), 0.5 + math.sin(1.5708 + i * 0.6283) * (0.5 if i % 2 == 0 else 0.21))
           for i in range(10)]
    flat(pts, "gold", 0.18, 0, 0.05)


def bench():
    """Meja kerja (permukaan z=0) dan meja layan di belakangnya (permukaan z=1.0, y=+1.6)."""
    parts = []
    for i in range(-1, 9):
        parts.append(slab((17, 0.78, 0.30), (0, 0.55 - i * 0.80, -0.15), "floor" if i % 2 else "floor_light", 0.05))
    parts.append(slab((17, 1.0, 0.20), (0, 1.60, 0.90), "counter_top", 0.07))
    parts.append(slab((17, 0.70, 0.90), (0, 1.70, 0.38), "wood_dark", 0.04))
    for i in range(11):
        x = -7.5 + i * 1.5
        parts.append(slab((1.30, 0.09, 0.62), (x, 1.32, 0.42), "wood", 0.06))
        parts.append(E((x, 1.25, 0.42), (0.09, 0.05, 0.09), "gold", 2))
    parts.append(slab((17, 0.09, 0.08), (0, 1.09, 0.84), "gold", 0.028))
    join(parts, "Bench")


BUILD = {f.__name__: f for f in (ing_mushroom, ing_mint, ing_phoenix, ing_crystal, ing_bone, ing_bone_chopped, ing_slime, ing_flower,
                                 ing_root, ing_dew, ing_scale, crate, board, book, coin, heart, star, bench, up_fire, up_pot_guard,
                                 up_knife, up_chair, up_cauldron, up_book, up_register, up_broom)}
BUILD["bin"] = bin_
for name, build in BUILD.items():
    clear()
    build()
    export(os.path.join(OUT, name + ".glb"))
for index, name in enumerate(POTIONS):
    clear()
    potion(name, index)
    export(os.path.join(OUT, "potion_%s.glb" % name))
print("SELESAI", len(BUILD) + len(POTIONS))
