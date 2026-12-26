"""Sprite benda: bahan, botol, kuali, perabot, ikon upgrade, ikon aplikasi.
blender --background --factory-startup --python benda.py -- [folder|-] [awalan nama ...]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umum import *

SILVER = toon("D3DCEC", "8D93B8", "FFFFFF", rim="FFFFFF")
STEEL = toon("A9B4CE", "6B6E96", "E4ECFA", rim="FFFFFF")
PURPLE = toon("A77BF3", "6C4BB8", "D0B5FF", rim="E2D0FF")
PURPLE_D = toon("7A55C4", "4E3590", "A77BF3")
BONE = toon("F6ECD6", "B9A48E", "FFFFFF")
YELLOW = toon("FFD447", "C98A2C", "FFF0A0", rim="FFF8C8")
ICE = toon("C4EEFF", "74B4DC", "FFFFFF", rim="FFFFFF")
MINT = toon("7FD9AE", "3C9283", "C4F7D8")
SCALE = toon("B8323F", "70203F", "E8605A", rim="FF9A80")
SLIME = toon("8FDB58", "4B9A52", "CFFF94", rim="E6FFBE")
DARKM = toon("2E1C30", "1F1222", "4A3050")
SOOT = toon("3A3046", "241C30", "52465E")
MUD = toon("6E6A4E", "45402F", "8E8A66")
WOOD_L = toon("C28A55", "8A5540", "E3B37C")
RUG = toon("5C4E8C", "3A305E", "7A6BB0")
IRON_R = toon("B4465E", "6E2448", "E0707E", rim="FF9A90")
IRON_RD = toon("8A2F4C", "541A3A", "B4465E")
BREW_R = toon("FF7A45", "C43E30", "FFC076")
FOAM_R = toon("FFC79A", "FF7A45", "FFF0DC")
SMOKE = toon("9C93B4", "6B6386", "C3BCD6")


def group_of(before):
    return [o for o in meshes() if o not in before]


def move(objs, mat):
    bpy.context.view_layer.update()
    for o in objs:
        o.matrix_world = mat @ o.matrix_world


def puffy(points, depth, mat, loc=(0, 0, 0), outline=0.03, voxel=0.03, smooth_it=14):
    """Poligon (x, z) digembungkan menjadi bentuk membulat."""
    return merged([prism(points, depth, loc, mat, outline=0, bevel=0)], mat, outline, voxel, smooth_it)


def flat(points, loc, mat, depth=0.05, outline=0.012, rot=(0, 0, 0), bevel=0.01):
    return prism(points, depth, loc, mat, rot=rot, outline=outline, bevel=bevel)


def circle_pts(r, cx=0, cz=0, n=48, a0=0, a1=360):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (a1 - a0 < 360))]


def mirror(half):
    """Profil setengah (x>=0, dari bawah ke atas) menjadi poligon simetris."""
    return half + [(-x, z) for x, z in reversed(half) if x > 1e-4]


def rbox(w, h, r, cx=0, cz=0):
    pts = []
    for sx, sz, a0 in ((1, -1, 270), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        pts += circle_pts(r, cx + sx * (w / 2 - r), cz + sz * (h / 2 - r), 6, a0, a0 + 90)
    return pts


def heart_pts(s, cx=0, cz=0):
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s / 16, cz + z * s / 16))
    return pts


def star_pts(n, ro, ri, cx=0, cz=0, rot=90):
    return [(cx + (ro if i % 2 == 0 else ri) * math.cos(math.radians(rot + i * 180 / n)),
             cz + (ro if i % 2 == 0 else ri) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)]


def leaf_pts(length, width, n=10):
    r = [(width * math.sin(math.pi * i / n) ** 0.8, length * i / n) for i in range(n + 1)]
    return r + [(-x, z) for x, z in reversed(r[1:-1])]


# ---------------------------------------------------------------- bahan
def grass(x, y, n=5, h=0.4, r=0.045):
    for k in range(n):
        lean = (k - (n - 1) / 2) * 0.11
        hh = h * random.uniform(0.7, 1.1)
        tube([(x, y, 0.05), (x + lean * 0.5, y, 0.05 + hh * 0.65), (x + lean * 1.4, y, 0.05 + hh)], r,
             GREEN if k % 2 else LEAF_D, 0.016, [1.0, 0.7, 0.1])


def cap(cx, cy, base, s):
    prof = [(0, 0.66), (0.30, 0.63), (0.58, 0.50), (0.78, 0.30), (0.88, 0.10),
            (0.86, -0.02), (0.76, -0.06), (0.66, 0.0)]
    lathe([(r * s, z * s + base) for r, z in prof], (cx, cy, 0), RED, 0.045 * max(s, 0.7))
    lathe([(0.66 * s, base), (0.4 * s, base + 0.08 * s), (0.2 * s, base + 0.05 * s)], (cx, cy, 0), GILL, 0.012)
    for ang, i, t, r in ((258, 1, 0.6, .19), (312, 2, 0.6, .16), (212, 2, 0.5, .16), (278, 3, 0.6, .11),
                         (180, 3, 0.3, .11), (345, 3, 0.2, .11), (100, 1, 0.3, .15)):
        a = math.radians(ang)
        (r0, z0), (r1, z1) = prof[i], prof[i + 1]
        rr, zz = r0 + (r1 - r0) * t, z0 + (z1 - z0) * t
        nr, nz = -(z1 - z0), (r1 - r0)
        on_surface((cx + rr * s * math.cos(a), cy + rr * s * math.sin(a), base + zz * s),
                   (nr * math.cos(a), nr * math.sin(a), nz), (r * s, r * s * 0.85, 0.04 * s), CREAM, 0.008)


def ing_mushroom():
    lathe([(0, 0.0), (0.34, 0.02), (0.40, 0.2), (0.28, 0.6), (0.27, 1.0), (0, 1.05)], (0, 0, 0), CREAM, 0.045)
    cap(0, 0, 0.92, 1.0)
    lathe([(0, 0.0), (0.14, 0.02), (0.11, 0.3), (0.10, 0.55), (0, 0.56)], (0.6, -0.42, 0), CREAM, 0.035)
    cap(0.6, -0.42, 0.5, 0.42)
    grass(-0.5, -0.45, 4, 0.45)


def ing_mint():
    base = Vector((0, 0, 0.25))
    for ang, ln, y in ((48, 1.35, 0.05), (-52, 1.3, 0.1), (-2, 1.6, -0.08)):
        before = meshes()
        flat(leaf_pts(ln, ln * 0.31), (0, 0, 0), MINT, depth=0.09, outline=0.045, bevel=0.03)
        tube([(0, -0.07, 0.05), (0, -0.07, ln * 0.82)], 0.035, FOAM, 0.012, [1.0, 0.25])
        for k in (0.3, 0.55):
            for s in (-1, 1):
                tube([(0, -0.07, ln * k), (s * ln * 0.18, -0.07, ln * (k + 0.16))], 0.022, FOAM, 0, [1, 0.3])
        move(group_of(before), Matrix.Translation(base + Vector((0, y, 0))) @ Matrix.Rotation(math.radians(ang), 4, "Y"))
    tube([(0.18, 0, -0.1), (0, 0, 0.28)], 0.08, LEAF_D, 0.035)
    for x, z, r in ((-0.55, 1.35, 0.14), (0.62, 0.62, 0.11), (0.3, 1.65, 0.09)):
        flat([(0, r * 1.5), (r, 0), (0, -r * 1.5), (-r, 0)], (x, -0.3, z), ICE, depth=0.12, outline=0.03)


def ing_phoenix():
    before = meshes()

    def vane(s, mat, y):
        half = [(0.02, 0.0), (0.28, 0.25), (0.5, 0.6), (0.34, 0.66), (0.56, 1.0), (0.42, 1.04),
                (0.5, 1.4), (0.3, 1.65), (0.04, 2.05)]
        pts = [(x * s, 0.35 + z * s + (1 - s) * 0.45) for x, z in mirror(half)]
        flat(pts, (0, y, 0), mat, depth=0.08, outline=0.04 if s == 1 else 0.012, bevel=0.02)

    vane(1.0, SCALE, 0)
    vane(0.76, FIRE_O, -0.08)
    vane(0.48, FIRE_Y, -0.16)
    tube([(0.05, -0.2, -0.05), (0, -0.23, 0.5), (0, -0.23, 1.4), (-0.03, -0.23, 1.95)], 0.05, CREAM, 0.016,
         [1.3, 1.0, 0.7, 0.2])
    move(group_of(before), Matrix.Rotation(math.radians(32), 4, "Y"))
    for x, z, r in ((-0.55, 1.55, 0.13), (0.5, 0.35, 0.1), (-0.75, 0.85, 0.07)):
        flat(star_pts(4, r * 1.4, r * 0.45), (x, -0.3, z), FIRE_Y, outline=0.02, bevel=0)


def ing_crystal():
    def gem(x, y, h, r, tilt):
        before = meshes()
        o = lathe([(0, 0), (r * 0.8, 0.02), (r, h * 0.7), (0, h)], (0, 0, 0), ICE, 0.04, 6)
        for p in o.data.polygons:
            p.use_smooth = False
        tube([(-r * 0.45, -r - 0.02, h * 0.18), (-r * 0.45, -r - 0.02, h * 0.62)], 0.035, CREAM, 0, [0.4, 1.0])
        move(group_of(before), Matrix.Translation((x, y, 0.22)) @ Matrix.Rotation(math.radians(tilt), 4, "Y"))

    gem(0, 0.05, 1.7, 0.40, 0)
    gem(-0.42, -0.1, 1.05, 0.24, -28)
    gem(0.45, -0.15, 0.95, 0.23, 32)
    merged([ball((0, -0.05, 0.18), (0.75, 0.45, 0.24), STONE, 0),
            ball((-0.55, -0.25, 0.12), (0.26, 0.22, 0.18), STONE, 0),
            ball((0.55, -0.2, 0.12), (0.3, 0.24, 0.2), STONE, 0)], STONE, 0.04)
    for x, z, r in ((0.6, 1.5, 0.17), (-0.6, 1.55, 0.11)):
        flat(star_pts(4, r, r * 0.28), (x, -0.4, z), YELLOW, outline=0.02, bevel=0)


def bone_piece(length, r, knob):
    """Satu tulang tegak lurus sumbu X, berpusat di origin."""
    parts = [tube([(-length / 2, 0, 0), (length / 2, 0, 0)], r, BONE, 0)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            parts.append(ball((sx * length / 2, 0, sz * knob * 0.75), (knob,) * 3, BONE, 0))
    return merged(parts, BONE, 0.045, 0.025, 3)


def crack(pts):
    tube(pts, 0.022, MUD, 0)


def ing_bone():
    before = meshes()
    bone_piece(1.5, 0.19, 0.24)
    crack([(-0.2, -0.2, 0.18), (-0.08, -0.2, 0.02), (-0.16, -0.2, -0.1)])
    crack([(0.22, -0.2, -0.18), (0.28, -0.2, -0.04)])
    move(group_of(before), Matrix.Translation((0, 0, 0.9)) @ Matrix.Rotation(math.radians(-38), 4, "Y"))


def ing_bone_chopped():
    for x, z, ang, end in ((-0.5, 0.9, -55, -1), (0.52, 0.95, 40, 1), (0.02, 0.18, 6, 0)):
        before = meshes()
        parts = [tube([(-0.28, 0, 0), (0.28, 0, 0)], 0.18, BONE, 0)]
        if end:
            for sz in (-1, 1):
                parts.append(ball((end * 0.32, 0, sz * 0.17), (0.21,) * 3, BONE, 0))
        merged(parts, BONE, 0.045, 0.025, 2)
        for sx in ((-1, 1) if not end else (-end,)):
            on_surface((sx * 0.45, -0.05, 0), (sx, -0.55, 0), (0.13, 0.13, 0.03), CORK, 0.015)
        move(group_of(before), Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(ang), 4, "Y"))
    for x, z, r in ((-0.55, 0.15, 0.07), (0.6, 0.28, 0.09), (0.0, 0.66, 0.06)):
        flat([(-r, -r * 0.6), (r, -r * 0.2), (0, r)], (x, -0.2, z), BONE, outline=0.025)


def eye(x, y, z, r):
    ball((x, y, z), (r, r * 0.6, r * 1.1), CREAM, 0.02)
    ball((x + r * 0.1, y - r * 0.55, z - r * 0.05), (r * 0.55, r * 0.3, r * 0.65), DARKM, 0)
    ball((x - r * 0.12, y - r * 0.85, z + r * 0.25), (r * 0.18, r * 0.1, r * 0.2), CREAM, 0)


def ing_slime():
    lathe([(0, 0.0), (0.85, 0.03), (1.02, 0.18), (0.88, 0.5), (0.68, 0.9), (0.42, 1.22), (0.18, 1.4),
           (0, 1.45)], (0, 0, 0), SLIME, 0.045)
    for s in (-1, 1):
        eye(s * 0.3, -0.72, 0.72, 0.19)
    tube([(-0.2, -0.93, 0.42), (0, -0.98, 0.31), (0.2, -0.93, 0.42)], 0.04, DARKM, 0, [0.5, 1, 0.5])
    for x, y, z, r in ((-0.55, -0.62, 0.35, 0.09), (0.55, -0.62, 0.5, 0.06), (-0.3, -0.5, 1.12, 0.07)):
        ball((x, y, z), (r,) * 3, FOAM, 0.012)
    ball((1.05, -0.2, 0.1), (0.17, 0.17, 0.13), SLIME, 0.035)


def ing_flower():
    tube([(0.1, 0, 0), (-0.14, 0, 0.35), (0.08, 0, 0.7), (0, 0, 0.95)], 0.075, LEAF_D, 0.03)
    for ang, z in ((-68, 0.3), (62, 0.52)):
        before = meshes()
        flat(leaf_pts(0.68, 0.2), (0, 0, 0), GREEN, depth=0.07, outline=0.035, bevel=0.02)
        tube([(0, -0.06, 0.05), (0, -0.06, 0.5)], 0.022, LEAF_D, 0, [1, 0.3])
        move(group_of(before), Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.radians(ang), 4, "Y"))
    for ang, ln, y, mat in ((-42, 0.95, 0.14, PURPLE_D), (42, 0.95, 0.14, PURPLE_D), (0, 1.15, 0.2, PURPLE_D),
                            (-22, 1.0, -0.08, PURPLE), (22, 1.0, -0.08, PURPLE), (0, 0.85, -0.22, PURPLE)):
        before = meshes()
        flat(leaf_pts(ln, ln * 0.27), (0, 0, 0), mat, depth=0.12, outline=0.035, bevel=0.045)
        move(group_of(before), Matrix.Translation((0, y, 0.9)) @ Matrix.Rotation(math.radians(ang), 4, "Y"))
    ball((0, -0.05, 0.93), (0.22, 0.2, 0.17), GREEN, 0.03)
    for x, z, r in ((-0.5, 1.9, 0.07), (0.45, 1.85, 0.05), (0.02, 2.2, 0.06)):
        ball((x, -0.2, z), (r,) * 3, YELLOW, 0.022)


def ing_root():
    tube([(0.05, 0, 0), (-0.28, 0, 0.55), (0.3, 0, 0.75), (-0.2, 0, 1.3), (0.15, 0, 1.55), (0.02, 0, 1.85)],
         0.2, YELLOW, 0.045, [0.12, 0.6, 0.85, 1.0, 1.15, 1.35])
    for p in ([(-0.2, 0, 0.55), (-0.55, 0, 0.62), (-0.72, 0, 0.95)], [(0.25, 0, 0.78), (0.62, 0, 0.68), (0.75, 0, 0.35)]):
        tube(p, 0.09, YELLOW, 0.035, [1.0, 0.6, 0.1])
    for x, z, ang in ((0.0, 1.9, -35), (0.05, 1.92, 30)):
        before = meshes()
        flat(leaf_pts(0.42, 0.14), (0, 0, 0), GREEN, depth=0.07, outline=0.035)
        move(group_of(before), Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(ang), 4, "Y"))
    for x, z, r in ((-0.6, 1.45, 0.24), (0.65, 1.25, 0.2)):
        flat(star_pts(4, r, r * 0.25, rot=60), (x, -0.25, z), ICE, outline=0.028, bevel=0)


def drop_profile(s):
    return [(0, 0), (0.45 * s, 0.07 * s), (0.66 * s, 0.35 * s), (0.62 * s, 0.68 * s), (0.4 * s, 1.0 * s),
            (0.17 * s, 1.33 * s), (0, 1.62 * s)]


def ing_dew():
    flat([(-1.0, 0.14), (-0.55, -0.08), (0.2, -0.12), (1.1, 0.26), (0.45, 0.3), (-0.4, 0.3)],
         (0, 0.15, 0), GREEN, depth=0.2, outline=0.045, bevel=0.06)
    tube([(-0.95, -0.02, 0.13), (0, -0.02, 0.07), (1.05, -0.02, 0.25)], 0.028, LEAF_D, 0)

    def tear(s):
        return [(0, 0), (0.28 * s, 0.05 * s), (0.5 * s, 0.25 * s), (0.54 * s, 0.5 * s), (0.42 * s, 0.82 * s), (0.22 * s, 1.15 * s),
                (0.09 * s, 1.5 * s), (0.03 * s, 1.88 * s), (0, 1.95 * s)]

    lathe(tear(1.05), (0, -0.2, 0.28), SILVER, 0.05)
    tube([(-0.3, -0.75, 0.45), (-0.36, -0.72, 0.75), (-0.2, -0.55, 1.15)], 0.06, CREAM, 0, [0.3, 1, 0.2])
    for x, z, sz in ((-0.72, 0.22, 0.34), (0.72, 0.36, 0.42)):
        lathe(tear(sz), (x, -0.3, z), SILVER, 0.035)
    for x, z, r in ((0.7, 1.55, 0.24), (-0.65, 1.25, 0.16)):
        flat(star_pts(4, r, r * 0.26), (x, -0.3, z), ICE, outline=0.03, bevel=0)


def ing_scale():
    shield = mirror([(0, 0), (0.5, 0.35), (0.8, 0.85), (0.82, 1.3), (0.55, 1.65), (0, 1.78)])
    puffy([(x * 1.14, z * 1.08 - 0.07) for x, z in shield], 0.22, GOLD, (0, 0.12, 0), 0.045, 0.03, 4)
    puffy(shield, 0.45, SCALE, (0, -0.08, 0), 0.025, 0.03, 8)
    for pts in ([(0, 1.45), (0, 0.9), (0, 0.3)], [(-0.45, 1.35), (-0.36, 0.9), (-0.12, 0.45)],
                [(0.45, 1.35), (0.36, 0.9), (0.12, 0.45)]):
        tube([(x, -0.34, z) for x, z in pts], 0.055, IRON_RD, 0, [0.3, 1, 0.3])
    tube([(-0.55, -0.34, 1.15), (-0.45, -0.34, 1.45), (-0.2, -0.34, 1.6)], 0.035, FIRE_O, 0, [0.3, 1, 0.3])


# ---------------------------------------------------------------- botol
def fill_liquid(o, zfill, liquid, glass, line):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for z in (zfill, zfill + 0.065):
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                               plane_no=(0, 0, 1))
    for f in bm.faces:
        z = f.calc_center_median().z
        f.material_index = 0 if z < zfill else (1 if z < zfill + 0.065 else 2)
        f.smooth = True
    idx = [f.material_index for f in bm.faces]
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.clear()
    for m in (liquid, line, glass, ink):
        o.data.materials.append(m)
    # urutan slot: cairan, garis permukaan, kaca, tinta
    o.data.polygons.foreach_set("material_index", idx)
    s = o.modifiers.new("outline", "SOLIDIFY")
    s.thickness, s.offset, s.use_flip_normals, s.material_offset = 0.055, 1, True, 3
    s.use_even_offset = False


def neck(x, z, small=False):
    """Leher, kerah emas, dan gabus mulai dari puncak badan."""
    k = 0.85 if small else 1.0
    lathe([(0.21 * k, -0.12), (0.21 * k, 0.3), (0, 0.31)], (x, 0, z), GLASS, 0.05)
    torus((x, 0, z + 0.27), 0.23 * k, 0.085, GOLD, 0.035)
    lathe([(0, 0.3), (0.17 * k, 0.31), (0.23 * k, 0.62), (0.18 * k, 0.68), (0, 0.7)], (x, 0, z), CORK, 0.045)


def crescent(r, cin, ri):
    c = (0, 0)
    outer = [p for p in circle_pts(r, *c, n=90) if math.dist(p, cin) >= ri]
    inner = [p for p in circle_pts(ri, *cin, n=90) if math.dist(p, c) <= r]
    ref = math.degrees(math.atan2(cin[1], cin[0]))
    outer.sort(key=lambda p: (math.degrees(math.atan2(p[1], p[0])) - ref) % 360)
    inner.sort(key=lambda p: -((math.degrees(math.atan2(p[1] - cin[1], p[0] - cin[0])) - ref) % 360))
    return outer + inner


def label(x, z, y, kind, r=0.34):
    flat(circle_pts(r, n=32), (x, y, z), CREAM, depth=0.08, outline=0.035, bevel=0.02)
    y -= 0.07

    def p(pts, mat):
        flat(pts, (x, y, z), mat, depth=0.04, outline=0, bevel=0)

    s = r / 0.34
    sc_ = lambda pts: [(a * s, b * s) for a, b in pts]
    if kind == "leaf":
        p(sc_([(a * 0.7 + b * 0.7, -a * 0.7 + b * 0.7) for a, b in
               [(a, b - 0.22) for a, b in leaf_pts(0.46, 0.14)]]), LEAF_D)
    elif kind == "heart":
        p(heart_pts(0.2 * s), RED)
    elif kind == "moon":
        p(crescent(0.22 * s, (0.13 * s, 0.07 * s), 0.18 * s), PURPLE_D)
    elif kind == "bone":
        flat(rbox(0.3 * s, 0.09 * s, 0.03), (x, y, z), MUD, depth=0.04, outline=0, rot=(0, -0.7, 0), bevel=0)
        for a, b in ((0.13, 0.08), (0.08, 0.13), (-0.13, -0.08), (-0.08, -0.13)):
            ball((x + a * s, y, z + b * s), (0.06 * s, 0.03, 0.06 * s), MUD, 0)
    elif kind == "drop":
        p(sc_([(a, b - 0.2) for a, b in mirror([(0, 0), (0.13, 0.05), (0.15, 0.15), (0, 0.42)])]), BREW)
    elif kind == "star":
        p(star_pts(5, 0.23 * s, 0.1 * s), FIRE_O)
    elif kind == "smile":
        for a in (-0.09, 0.09):
            ball((x + a * s, y, z + 0.07 * s), (0.045 * s, 0.03, 0.055 * s), DARKM, 0)
        tube([(x - 0.17 * s, y, z - 0.04 * s), (x, y, z - 0.16 * s), (x + 0.17 * s, y, z - 0.04 * s)],
             0.035 * s, DARKM, 0)
    elif kind == "up":
        p(sc_([(0, 0.23), (0.21, 0.0), (0.085, 0.0), (0.085, -0.2), (-0.085, -0.2), (-0.085, 0.0), (-0.21, 0.0)]), RED)
    elif kind == "zz":
        p(sc_([(-0.15, 0.19), (0.16, 0.19), (0.16, 0.12), (-0.04, -0.11), (0.16, -0.11), (0.16, -0.19),
               (-0.16, -0.19), (-0.16, -0.12), (0.04, 0.11), (-0.15, 0.11)]), PURPLE_D)
    elif kind == "bolt":
        p(sc_([(0.02, 0.24), (0.15, 0.24), (0.04, 0.05), (0.15, 0.05), (-0.11, -0.25), (-0.02, -0.03), (-0.13, -0.03)]), FIRE_O)
    elif kind == "eye":
        p(sc_(circle_pts(0.19, n=24)), STONE)
        flat(circle_pts(0.085 * s), (x, y - 0.04, z), DARKM, depth=0.02, outline=0, bevel=0)


def shine(x0, x1, z0, z1, y):
    tube([(x0, y, z0), ((x0 + x1) / 2 - 0.06, y, (z0 + z1) / 2), (x1, y, z1)], 0.05, CREAM, 0, [0.25, 1.0, 0.3])
    ball((x1 + 0.11, y, z1 + 0.13), (0.05, 0.03, 0.055), CREAM, 0)


POTIONS = {
    # nama: (warna dasar, bayangan, sorot)
    "potion_r01": ("8ED16A", "4E9160", "D4FFA8"), "potion_r02": ("E4586E", "9E2A55", "FF97A4"),
    "potion_r03": ("6F8FE8", "4556A8", "B0C6FF"), "potion_r04": ("FFF4DC", "CDB693", "FFFFFF"),
    "potion_r05": ("5AD1C8", "2F8F94", "B5F5E6"), "potion_r06": ("F2B84B", "B9772C", "FFE59A"),
    "potion_r07": ("F59AC0", "B5568A", "FFCBE0"), "potion_r08": ("C07A45", "7C4440", "E8AC74"),
    "potion_r09": ("A77BF3", "6C4BB8", "D0B5FF"), "potion_r10": ("FFE45C", "CC9C2C", "FFF8B0"),
    "potion_r11": ("C9D6E3", "8A93B4", "F2F8FF"), "potion_r12": ("D9432F", "8E2236", "FF8456"),
    "potion_failed": ("6B6B5A", "454238", "929278"),
}


def potion(name):
    base, shade, light = POTIONS[name]
    liq = bpy.data.materials.get("liq_" + name) or toon(base, shade, light, rim=light)
    liq.name = "liq_" + name
    line = bpy.data.materials.get("line_" + name) or toon(light, base, "FFFFFF")
    line.name = "line_" + name
    glass = GLASS
    ly, small = -0.45, False
    handles = False
    if name == "potion_r01":
        pts, top, zf, lab, sh = circle_pts(0.93, 0, 0.93), (0, 1.84), 1.36, (0, 0.68, "leaf"), (-0.66, -0.4, 0.65, 1.4)
    elif name == "potion_r02":
        pts = mirror([(0, 0), (0.55, 0.38), (0.85, 0.95), (0.92, 1.8), (0.45, 1.86), (0, 1.94)])
        top, zf, lab, sh = (0, 1.9), 1.45, (0, 0.98, "heart"), (-0.66, -0.68, 0.9, 1.6)
    elif name == "potion_r03":
        c, ri, cin = (0, 0.98), 0.66, (0.55, 1.2)
        outer = [p for p in circle_pts(1.02, *c, n=180) if math.dist(p, cin) >= ri]
        inner = [p for p in circle_pts(ri, *cin, n=120) if math.dist(p, c) <= 1.02]
        # mulai busur dari ujung atas, lalu kembali lewat lingkaran dalam
        outer.sort(key=lambda p: (math.degrees(math.atan2(p[1] - c[1], p[0] - c[0])) - 40) % 360)
        inner.sort(key=lambda p: -((math.degrees(math.atan2(p[1] - cin[1], p[0] - cin[0])) - 40) % 360))
        pts, top, zf, lab, sh = outer + inner, (-0.17, 1.92), 1.45, (-0.42, 0.62, "moon"), (-0.82, -0.62, 0.75, 1.45)
    elif name == "potion_r04":
        pts, top, zf, lab, sh = rbox(1.75, 1.7, 0.24, 0, 0.85), (0, 1.68), 1.25, (0, 0.72, "bone"), (-0.66, -0.66, 0.55, 1.45)
    elif name == "potion_r05":
        outer = circle_pts(0.88, 0, 0.88, 36, 130, 410)
        pts, top, zf, lab, sh = outer + [(0.14, 2.12), (-0.14, 2.12)], (0, 2.08), 1.4, (0, 0.72, "drop"), (-0.62, -0.3, 0.7, 1.5)
    elif name == "potion_r06":
        pts = star_pts(5, 1.2, 0.72, 0, 0.98)
        top, zf, lab, sh = (0, 2.1), 1.3, (0, 0.95, "star"), (-0.5, -0.34, 0.75, 1.3)
        small = True
    elif name == "potion_r07":
        pts = mirror([(0, 0), (0.6, 0.04), (0.98, 0.38), (1.02, 0.7), (0.82, 1.08), (0.38, 1.3), (0.55, 1.5),
                      (0.56, 1.8), (0.35, 1.98), (0, 2.02)])
        top, zf, lab, sh = (0, 1.98), 1.58, (0, 0.68, "smile"), (-0.72, -0.6, 0.45, 1.0)
    elif name == "potion_r08":
        pts = mirror([(0, 0), (0.66, 0.02), (0.92, 0.3), (1.05, 0.95), (0.92, 1.45), (0.55, 1.68), (0.45, 1.86), (0, 1.88)])
        top, zf, lab, sh = (0, 1.84), 1.42, (0, 0.82, "up"), (-0.74, -0.6, 0.7, 1.4)
        handles = True
    elif name == "potion_r09":
        circles = ((-0.55, 0.62, 0.52), (0.55, 0.62, 0.52), (0, 0.55, 0.6), (-0.42, 1.18, 0.5), (0.45, 1.15, 0.47), (0, 1.45, 0.47))
        pts = []
        for i, (cx, cz, r) in enumerate(circles):
            for p in circle_pts(r, cx, cz, 90):
                if all(math.dist(p, (a, b)) >= rr - 1e-4 for j, (a, b, rr) in enumerate(circles) if j != i):
                    pts.append(p)
        pts.sort(key=lambda p: math.atan2(p[1] - 0.95, p[0]))
        top, zf, lab, sh = (0, 1.88), 1.42, (0, 0.82, "zz"), (-0.86, -0.66, 0.6, 1.25)
    elif name == "potion_r10":
        pts = [(-0.4, 2.08), (0.72, 2.08), (0.34, 1.34), (0.96, 1.34), (-0.42, -0.1), (-0.12, 0.84), (-0.82, 0.84)]
        top, zf, lab, sh = (0.12, 2.04), 1.52, (-0.02, 1.08, "bolt"), (-0.55, -0.3, 1.05, 1.7)
        small = True
    elif name == "potion_r11":
        pts = mirror([(0, 0), (0.34, 0.03), (0.45, 0.18), (0.45, 1.6), (0.36, 1.86), (0.2, 2.0), (0, 2.02)])
        top, zf, lab, sh = (0, 1.98), 1.45, (0, 0.72, "eye"), (-0.27, -0.24, 0.45, 1.55)
        small = True
    elif name == "potion_r12":
        # kepala naga menghadap kanan: tengkuk, moncong, rahang
        pts = [(-0.55, 0), (0.45, 0), (0.42, 0.42), (0.95, 0.5), (1.12, 0.72), (0.62, 0.86), (1.18, 1.02),
               (1.2, 1.38), (0.66, 1.52), (0.42, 1.88), (-0.22, 1.98), (-0.66, 1.72), (-0.86, 1.2), (-0.82, 0.55)]
        top, zf, lab, sh = (-0.08, 1.94), 1.5, None, (-0.62, -0.5, 0.5, 1.2)
    else:
        pts = mirror([(0, 0), (0.62, 0.03), (0.92, 0.42), (0.92, 0.9), (0.62, 1.34), (0.3, 1.52), (0, 1.55)])
        top, zf, lab, sh = (0, 1.5), 1.05, None, (-0.66, -0.45, 0.45, 1.05)
    neck(top[0], top[1] - 0.04, small)
    o = puffy(pts, 0.62 if small else 0.75, glass, outline=0, smooth_it=8 if name in ("potion_r06", "potion_r10") else 14)
    o.data.materials.clear()
    fill_liquid(o, zf, liq, glass, line)
    bpy.context.view_layer.update()
    front = min(v.co.y for v in o.data.vertices)
    shine(sh[0], sh[1], sh[2], sh[3], front - 0.02)
    if lab:
        label(lab[0], lab[1], front - 0.02, lab[2], 0.3 if small else 0.38)
    for x, z, r in ((0.3, 0.3, 0.07), (0.42, 0.52, 0.045)):
        if name in ("potion_r01", "potion_r02", "potion_r04", "potion_r05", "potion_r07", "potion_r08"):
            ball((x + 0.1, front - 0.02, z), (r, 0.03, r), line, 0.015)
    if handles:
        for s in (-1, 1):
            torus((s * 0.82, 0.1, 1.55), 0.27, 0.085, liq, 0.045, rot=(math.radians(90), 0, 0))
    if name == "potion_r12":
        for pts_, m in (([(-0.6, 1.62), (-1.22, 2.05), (-0.36, 1.9)], CREAM), ([(-0.8, 1.2), (-1.3, 1.35), (-0.72, 1.55)], CREAM),
                        ([(0.0, 1.9), (-0.45, 2.45), (0.22, 1.93)], CREAM)):
            flat(pts_, (0, 0.1, 0), m, depth=0.16, outline=0.045, bevel=0.03)
        ball((0.3, front - 0.05, 1.36), (0.2, 0.07, 0.17), YELLOW, 0.035)
        ball((0.34, front - 0.12, 1.36), (0.055, 0.04, 0.14), DARKM, 0)
        ball((0.95, front - 0.02, 1.27), (0.07, 0.04, 0.055), DARKM, 0)
        for x in (0.68, 0.9):
            flat([(x - 0.09, 0.9), (x + 0.09, 0.93), (x + 0.02, 0.72)], (0, front + 0.12, 0), CREAM, outline=0.025)
    if name == "potion_failed":
        for c in ([(-0.55, 1.05), (-0.28, 0.82), (-0.42, 0.62), (-0.12, 0.38)], [(-0.28, 0.82), (-0.02, 0.86), (0.12, 0.7)],
                  [(0.62, 1.2), (0.42, 0.98), (0.55, 0.76), (0.4, 0.6)]):
            for a, b in zip(c, c[1:]):
                tube([(a[0], front - 0.04, a[1]), (b[0], front - 0.04, b[1])], 0.03, DARKM, 0)
        merged([ball((x, -0.1, z), (r, r * 0.8, r), SMOKE, 0) for x, z, r in
                ((0.32, 2.42, 0.2), (0.55, 2.6, 0.24), (0.82, 2.45, 0.17))], SMOKE, 0.04)
        ball((0.2, -0.1, 2.25), (0.09,) * 3, SMOKE, 0.03)


# ---------------------------------------------------------------- kuali
FLAME = [(0, 0), (0.12, 0.05), (0.15, 0.16), (0.10, 0.30), (0.04, 0.42), (0, 0.52)]


def flame(x, y, z, s, lean, outline=0.022):
    o = lathe([(r * s, h * s) for r, h in FLAME], (x, y, z), FIRE_O, outline, 24)
    o.rotation_euler = (0, math.radians(lean), 0)
    o2 = lathe([(r * s * 0.55, h * s * 0.6) for r, h in FLAME], (x, y - 0.14 * s, z), FIRE_Y, 0, 24)
    o2.rotation_euler = (0, math.radians(lean), 0)


def logs(lit):
    for p0, p1 in (((-1.05, -1.25, 0.10), (0.15, -0.55, 0.16)), ((1.05, -1.25, 0.10), (-0.15, -0.55, 0.16)),
                   ((-0.22, -1.38, 0.08), (0.05, -0.5, 0.26))):
        a, b = Vector(p0), Vector(p1)
        tube([a, b], 0.12, BARK)
        d = (a - b).normalized()
        for radius, mat, lift in ((0.092, WOOD, 0.004), (0.045, FIRE_O if lit else CORK, 0.012)):
            on_surface(a + d * lift, d, (radius, radius, 0.012), mat, 0)


def fire(frame, n, scale=1.0):
    for i, (x, y, s) in enumerate(((-0.45, -0.86, 0.95), (-0.12, -0.95, 0.72), (0.2, -0.9, 1.05), (0.52, -0.84, 0.66))):
        ph = 2 * math.pi * (frame / n + i * 0.29)
        flame(x, y, 0.05, s * scale * (1 + 0.2 * math.sin(ph)), 12 * math.cos(ph))


def pot(red=False):
    iron, iron_d = (IRON_R, IRON_RD) if red else (IRON, IRON_D)
    body = [(0, 0.34), (0.45, 0.36), (0.78, 0.50), (1.02, 0.78), (1.13, 1.12),
            (1.08, 1.45), (0.93, 1.70), (0.84, 1.82), (0.86, 1.92), (0.74, 1.92), (0.72, 1.80), (0, 1.76)]
    lathe(body, (0, 0, 0), iron, 0.038)
    torus((0, 0, 1.91), 0.85, 0.11, GOLD, 0.03)
    torus((0, 0, 1.74), 0.92, 0.035, iron_d, 0.014)
    torus((0, 0, 1.12), 1.135, 0.075, iron_d, 0.022)
    for i in range(12):
        a = 2 * math.pi * i / 12 + 0.1
        ball((1.205 * math.cos(a), 1.205 * math.sin(a), 1.12), (0.06,) * 3, GOLD, 0.014)
    moon = [(0.20 * math.cos(math.radians(a)), 0.20 * math.sin(math.radians(a))) for a in range(60, 301, 20)]
    moon += [(0.07 + 0.14 * math.cos(math.radians(a)), 0.155 * math.sin(math.radians(a))) for a in range(270, 89, -20)]
    prism(moon, 0.06, (-0.04, -1.07, 0.78), GOLD, rot=(math.radians(-24), 0, 0), bevel=0.01)
    star((0.14, -1.11, 0.84), 0.09, GOLD)
    for s in (-1, 1):
        ball((s * 1.04, -0.05, 1.55), (0.14, 0.14, 0.14), iron_d)
        torus((s * 1.18, -0.12, 1.36), 0.2, 0.052, GOLD, 0.022, rot=(math.radians(90), math.radians(-s * 18), 0))
    for s, y in ((-1, -0.55), (1, -0.55), (0, 0.8)):
        tube([(s * 0.58, y * 0.8, 0.58), (s * 0.82, y, 0.30), (s * 0.80, y - 0.04, 0.08)],
             0.14, iron_d, 0.022, [1.15, 0.85, 1.0])
        ball((s * 0.80, y - 0.07, 0.07), (0.17, 0.17, 0.09), GOLD, 0.022)


def surface(mat):
    lathe([(0, 1.99), (0.5, 1.965), (0.77, 1.90), (0, 1.88)], (0, 0, 0), mat, 0)


def drips(mat):
    for a, r in ((200, 0.09), (250, 0.06), (320, 0.08)):
        a = math.radians(a)
        x, y = 0.93 * math.cos(a), 0.93 * math.sin(a)
        tube([(x, y, 1.96), (x, y - 0.05, 1.82), (x, y - 0.07, 1.66)], r, mat, 0.018, [0.9, 0.55, 0.75])
        ball((x, y - 0.075, 1.62), (r * 0.95,) * 3, mat, 0.018)


def bubble(x, y, z, r, mat, hl):
    ball((x, y, z), (r, r, r * 0.9), mat, 0.02)
    ball((x - r * 0.35, y - r * 0.85, z + r * 0.35), (r * 0.22, r * 0.12, r * 0.22), hl, 0)


BUBBLES = ((-0.40, -0.2, 0.19, 0.0), (0.04, 0.12, 0.13, 0.55), (0.36, -0.22, 0.17, 0.3),
           (-0.1, -0.45, 0.11, 0.75), (0.52, 0.15, 0.10, 0.12), (-0.55, 0.15, 0.10, 0.42))


def boil(f, n, mat, hl):
    for x, y, r, ph in BUBBLES:
        t = (f / n + ph) % 1.0
        rr = r * (0.45 + 0.75 * math.sin(math.pi * min(t * 1.15, 1.0) * 0.6))
        if t > 0.86:  # pecah: cincin kecil
            torus((x, y, 2.0), r * 1.15, 0.022, hl, 0.008)
        else:
            bubble(x, y, 1.97 + 0.1 * t, rr, mat, hl)
    for x, ph, r in ((-0.3, 0.0, 0.09), (0.22, 0.33, 0.075), (-0.02, 0.66, 0.06)):
        t = (f / n + ph) % 1.0
        ball((x + 0.06 * math.sin(2 * math.pi * t), -0.2, 2.3 + 0.62 * t), (r * (1 - 0.45 * t),) * 3, hl, 0.016)


def sparkle(x, z, r, mat=None, y=-1.0):
    if r > 0.03:
        flat(star_pts(4, r, r * 0.28), (x, y, z), mat or YELLOW, depth=0.04, outline=0.024, bevel=0)


def cauldron_empty():
    pot()
    lathe([(0, 1.875), (0.74, 1.885), (0, 1.86)], (0, 0, 0), SOOT, 0)
    logs(False)


def cauldron_filled():
    pot()
    surface(BREW)
    before = meshes()
    cap(-0.32, -0.05, 2.0, 0.36)
    move(group_of(before), Matrix.Translation((-0.32, -0.05, 2.0)) @ Matrix.Rotation(-0.35, 4, "Y") @ Matrix.Translation((0.32, 0.05, -2.0)))
    before = meshes()
    bone_piece(0.62, 0.075, 0.1)
    move(group_of(before), Matrix.Translation((0.28, 0.1, 2.14)) @ Matrix.Rotation(-0.75, 4, "Y"))
    before = meshes()
    flat(leaf_pts(0.55, 0.17), (0, 0, 0), GREEN, depth=0.06, outline=0.03)
    move(group_of(before), Matrix.Translation((0.14, -0.3, 1.9)) @ Matrix.Rotation(0.75, 4, "Y"))
    logs(False)


def cauldron_brewing(f):
    pot()
    surface(BREW)
    drips(BREW)
    boil(f, 8, BREW, FOAM)
    logs(True)
    fire(f, 8)


def cauldron_ready(f):
    pot()
    surface(BREW)
    drips(BREW)
    for x, y, r in ((-0.38, -0.2, 0.14), (0.34, -0.25, 0.12), (0.05, 0.1, 0.09)):
        bubble(x, y, 2.02 + 0.03 * math.sin(math.pi * f / 2 + x * 5), r, BREW, FOAM)
    logs(True)
    fire(f, 4, 0.8)
    for i, (x, z, r) in enumerate(((0.0, 2.55, 0.34), (-0.85, 2.3, 0.24), (0.88, 2.4, 0.26), (-1.12, 0.62, 0.18),
                                   (1.15, 0.72, 0.2), (0.42, 2.9, 0.15), (-0.45, 2.85, 0.13))):
        sparkle(x, z, r * (0.35 + 0.65 * abs(math.sin(math.pi * (f / 4 + i * 0.27)))), YELLOW, -1.25)


def cauldron_warning(f):
    before = meshes()
    red = f % 2 == 1
    pot(red=True)
    surface(BREW_R)
    drips(BREW_R)
    boil(f, 4, BREW_R, FOAM_R)
    tilt = (-5, 0, 5, 0)[f]
    move(group_of(before), Matrix.Rotation(math.radians(tilt), 4, "Y"))
    logs(True)
    fire(f, 4, 1.25)
    s = 1.12 if red else 0.92
    # tanda seru
    flat([(-0.14 * s, 0.75 * s), (0.14 * s, 0.75 * s), (0.065 * s, 0.22 * s), (-0.065 * s, 0.22 * s)],
         (0.93, -1.2, 2.2), RED, depth=0.14, outline=0.045, bevel=0.04)
    ball((0.93, -1.2, 2.24), (0.095 * s,) * 3, RED, 0.045)
    for x, z, r, ph in ((-0.95, 2.35, 0.2, 0), (-0.65, 2.65, 0.14, 2)):
        u = ((f + ph) % 4) / 4
        merged([ball((x, -0.6, z + 0.35 * u), (r, r, r * 0.8), SMOKE, 0),
                ball((x + r, -0.6, z + 0.35 * u - 0.04), (r * 0.7,) * 3, SMOKE, 0)], SMOKE, 0.028)


def cauldron_dirty():
    pot()
    lathe([(0, 1.93), (0.4, 1.92), (0.76, 1.89), (0, 1.86)], (0, 0, 0), MUD, 0)
    for x, y, r in ((-0.3, -0.2, 0.16), (0.25, 0.0, 0.2), (0.45, -0.3, 0.09)):
        ball((x, y, 1.93), (r, r, r * 0.22), SOOT, 0.012)
    # noda jelaga: bercak menempel di permukaan badan
    def patch(ang, z, rr, sx, sz, mat):
        a = math.radians(ang)
        n = (math.cos(a), math.sin(a), 0.0)
        on_surface((rr * n[0], rr * n[1], z), n, (sx, sz, 0.035), mat, 0.012)
    for ang, z, rr, sx, sz in ((232, 1.45, 1.075, 0.26, 0.19), (245, 1.33, 1.11, 0.15, 0.13), (298, 0.82, 1.03, 0.24, 0.17),
                               (312, 0.95, 1.06, 0.13, 0.12), (215, 0.82, 1.03, 0.14, 0.1), (318, 1.52, 1.05, 0.16, 0.2),
                               (270, 1.5, 1.065, 0.18, 0.1)):
        patch(ang, z, rr, sx, sz, SOOT)
    for ang, z, rr in ((262, 1.38, 1.105), (288, 1.45, 1.09), (205, 1.35, 1.11)):
        patch(ang, z, rr, 0.07, 0.07, MUD)
    drips(MUD)
    for x, y, z, r in ((0.55, -0.66, 1.99, 0.09), (-0.6, -0.6, 1.99, 0.07)):
        ball((x, y, z), (r, r, r * 0.4), SOOT, 0.012)
    for x in (-0.55, 0.62):
        tube([(x, -0.5, 2.28), (x - 0.12, -0.5, 2.48), (x + 0.08, -0.5, 2.68), (x - 0.04, -0.5, 2.85)], 0.04, MUD, 0.018,
             [0.5, 1, 0.8, 0.2])
    logs(False)


def cauldron_onfire(f):
    pot()
    lathe([(0, 1.875), (0.74, 1.885), (0, 1.86)], (0, 0, 0), FIRE_O, 0)
    logs(True)
    fire(f, 6, 1.1)
    for i, (x, y, s) in enumerate(((-0.55, 0.05, 1.7), (-0.15, -0.3, 2.15), (0.3, 0.1, 2.35), (0.6, -0.25, 1.55),
                                   (0.05, -0.55, 1.25), (-0.72, -0.35, 1.0), (0.78, -0.35, 0.95))):
        ph = 2 * math.pi * (f / 6 + i * 0.37)
        flame(x, y - 0.1, 1.9, s * (1 + 0.16 * math.sin(ph)), 13 * math.cos(ph), 0.03)
    for i, (x, ph) in enumerate(((-0.95, 0.0), (0.98, 0.5), (-0.5, 0.75))):
        t = (f / 6 + ph) % 1
        sparkle(x, 2.2 + 0.85 * t, 0.16 * (1 - 0.5 * t), FIRE_Y, -0.9)


CAULDRONS = ([("cauldron_empty", cauldron_empty), ("cauldron_filled", cauldron_filled), ("cauldron_dirty", cauldron_dirty)]
             + [("cauldron_brewing_%02d" % (i + 1), lambda i=i: cauldron_brewing(i)) for i in range(8)]
             + [("cauldron_ready_%02d" % (i + 1), lambda i=i: cauldron_ready(i)) for i in range(4)]
             + [("cauldron_warning_%02d" % (i + 1), lambda i=i: cauldron_warning(i)) for i in range(4)]
             + [("cauldron_onfire_%02d" % (i + 1), lambda i=i: cauldron_onfire(i)) for i in range(6)])


# ---------------------------------------------------------------- perabot
def prop_board():
    before = meshes()
    body = rbox(2.3, 1.75, 0.35, 0, 0.9)
    flat(body, (0, 0, 0), WOOD_L, depth=0.3, outline=0.04, bevel=0.07)
    flat(rbox(0.6, 0.55, 0.2, 1.35, 0.9), (0, 0.03, 0), WOOD_L, depth=0.22, outline=0.04, bevel=0.06)
    torus((1.45, -0.14, 0.9), 0.11, 0.04, WOOD, 0.012, rot=(math.radians(90), 0, 0))
    flat(rbox(1.85, 1.32, 0.24, -0.05, 0.9), (0, -0.17, 0), CORK, depth=0.03, outline=0.012)
    flat(rbox(1.73, 1.2, 0.2, -0.05, 0.9), (0, -0.19, 0), WOOD_L, depth=0.03, outline=0)
    for z, x0, x1 in ((1.25, -0.75, 0.35), (0.95, -0.4, 0.72), (0.55, -0.82, 0.05), (0.4, 0.2, 0.6)):
        tube([(x0, -0.22, z), ((x0 + x1) / 2, -0.22, z + 0.025), (x1, -0.22, z - 0.01)], 0.015, CORK, 0, [0.2, 1, 0.2])
    for x0, z0, x1, z1 in ((0.15, 0.62, 0.55, 1.05), (0.32, 0.55, 0.66, 0.9), (-0.55, 0.75, -0.3, 1.1)):
        tube([(x0, -0.23, z0), (x1, -0.23, z1)], 0.018, WOOD, 0)
    move(group_of(before), Matrix.Rotation(math.radians(-32), 4, "X"))


def prop_bin():
    lathe([(0, 0), (0.72, 0.02), (0.78, 0.12), (0.93, 1.75), (0, 1.76)], (0, 0, 0), WOOD, 0.035)
    for i in range(14):
        a = 2 * math.pi * i / 14 + 0.11
        tube([(0.79 * math.cos(a), 0.79 * math.sin(a), 0.14), (0.93 * math.cos(a), 0.93 * math.sin(a), 1.7)], 0.014, BARK, 0)
    torus((0, 0, 0.35), 0.82, 0.07, IRON_D, 0.025)
    torus((0, 0, 1.4), 0.91, 0.07, IRON_D, 0.025)
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.3
        for z, r in ((0.35, 0.89), (1.4, 0.98)):
            ball((r * math.cos(a), r * math.sin(a), z), (0.05,) * 3, GOLD, 0.012)
    lathe([(1.0, 1.76), (1.04, 1.92), (0.85, 2.05), (0.4, 2.18), (0, 2.2)], (0, 0, 0), STEEL, 0.035)
    torus((0, 0, 1.82), 1.0, 0.07, IRON_D, 0.025)
    torus((0, 0, 2.27), 0.24, 0.07, GOLD, 0.025, rot=(math.radians(90), 0, 0))
    # lambang daur: tetes dibuang
    flat([(-0.12, 1.18), (0.12, 1.18), (0.12, 0.88), (0.3, 0.88), (0, 0.55), (-0.3, 0.88), (-0.12, 0.88)],
         (0, -0.94, 0), CREAM, depth=0.05, outline=0.025)


def book(open_marks=True):
    """Buku tertutup menghadap kamera."""
    before = meshes()
    flat(rbox(1.55, 1.95, 0.12, 0.08, 1.0), (0, 0.22, 0), PURPLE_D, depth=0.14, outline=0.04, bevel=0.03)
    flat(rbox(1.42, 1.84, 0.06, 0.12, 1.02), (0, 0.05, 0), CREAM, depth=0.24, outline=0.025, bevel=0.02)
    for dz in (0.22, 0.34):
        tube([(-0.5, -0.09, dz - 0.06), (0.8, -0.09, dz - 0.06)], 0.012, GILL, 0)
    flat(rbox(1.55, 1.85, 0.12, -0.04, 1.08), (0, -0.14, 0), PURPLE, depth=0.16, outline=0.04, bevel=0.04)
    flat(rbox(0.3, 1.85, 0.1, -0.67, 1.08), (0, -0.24, 0), PURPLE_D, depth=0.08, outline=0.025, bevel=0.02)
    for z in (0.5, 1.65):
        flat(rbox(0.36, 0.12, 0.04, -0.67, z), (0, -0.3, 0), GOLD, depth=0.06, outline=0.018)
    for x, z, a in ((0.66, 0.24, 0), (0.66, 1.93, 90)):
        flat([(x, z - 0.0), (x - 0.3, z), (x, z + (0.3 if a == 0 else -0.3))], (0, -0.25, 0), GOLD, depth=0.06, outline=0.018)
    torus((0.1, -0.26, 1.1), 0.42, 0.06, GOLD, 0.022, rot=(math.radians(90), 0, 0))
    moon = [(0.26 * math.cos(math.radians(a)), 0.26 * math.sin(math.radians(a))) for a in range(60, 301, 20)]
    moon += [(0.09 + 0.18 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a))) for a in range(270, 89, -20)]
    flat(moon, (0.08, -0.27, 1.1), YELLOW, depth=0.08, outline=0.018)
    flat(star_pts(4, 0.13, 0.04, 0.24, 1.14), (0, -0.3, 0), YELLOW, outline=0.012, bevel=0)
    flat([(0.28, 0.2), (0.5, 0.2), (0.52, -0.3), (0.39, -0.18), (0.26, -0.3)], (0, 0.05, 0), RED, depth=0.05, outline=0.022)
    return group_of(before)


def prop_recipebook():
    move(book(), Matrix.Rotation(math.radians(-7), 4, "Y"))


def prop_counter():
    """Meja kasir: lebar 16,8 satuan x tinggi 2,0 (100 px per satuan)."""
    def box(x0, x1, z0, z1, y, d, mat, ol=0.022, bv=0.05):
        return flat([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], (0, y, 0), mat, depth=d, outline=ol, bevel=bv)
    box(-8.8, 8.8, -0.2, 1.62, 0.3, 0.4, BARK, 0)
    x, i = -8.55, 0
    while x < 8.6:
        box(x, x + 0.56, 0.2, 1.5, 0.05, 0.14, WOOD if i % 3 else BARK, 0.016, 0.035)
        x += 0.57
        i += 1
    for cx in (-6.3, -2.1, 2.1, 6.3):
        box(cx - 1.55, cx + 1.55, 0.34, 1.48, -0.1, 0.16, WOOD_L, 0.025, 0.07)
        box(cx - 1.35, cx + 1.35, 0.5, 1.32, -0.2, 0.08, WOOD, 0.016, 0.04)
        flat(circle_pts(0.28, cx, 0.91, 32), (0, -0.28, 0), GOLD, depth=0.08, outline=0.018, bevel=0.02)
        flat(star_pts(4, 0.19, 0.065, cx, 0.91), (0, -0.36, 0), CREAM, depth=0.04, outline=0, bevel=0)
    for cx in (-8.4, -4.2, 0, 4.2, 8.4):
        box(cx - 0.2, cx + 0.2, 0.0, 1.55, -0.15, 0.3, BARK, 0.025, 0.08)
        for z in (0.3, 1.45):
            ball((cx, -0.33, z), (0.08,) * 3, GOLD, 0.015)
    box(-8.8, 8.8, 0.0, 0.2, -0.22, 0.34, BARK, 0.022, 0.05)
    box(-8.8, 8.8, 1.66, 1.9, -0.2, 0.6, WOOD_L, 0.028, 0.07)
    box(-8.8, 8.8, 1.62, 1.7, -0.55, 0.1, GOLD, 0.018, 0.025)
    for k in range(40):
        x = -8.2 + k * 0.42 + random.uniform(-0.1, 0.1)
        tube([(x, -0.56, 1.78 + random.uniform(-0.02, 0.05)), (x + random.uniform(0.12, 0.3), -0.56, 1.8)], 0.012, WOOD, 0)


# ---------------------------------------------------------------- ikon upgrade
def plus(x, z, r, y=-1.4):
    w = r * 0.36
    flat([(-w, r), (w, r), (w, w), (r, w), (r, -w), (w, -w), (w, -r), (-w, -r), (-w, -w), (-r, -w), (-r, w), (-w, w)],
         (x, y, z), GREEN, depth=0.14, outline=0.06, bevel=0.03)


def mini_pot(liquid=True):
    pot()
    if liquid:
        surface(BREW)
        bubble(-0.32, -0.2, 2.05, 0.22, BREW, FOAM)
        bubble(0.3, -0.2, 2.08, 0.18, BREW, FOAM)
    else:
        lathe([(0, 1.875), (0.74, 1.885), (0, 1.86)], (0, 0, 0), SOOT, 0)


def icon_up_fire():
    for x, y, s, lean in ((-0.55, 0.1, 2.4, -18), (0.55, 0.1, 2.6, 18), (0, -0.35, 3.8, 0)):
        flame(x, y, 0.25, s, lean, 0.07)
    for p0, p1 in (((-1.0, -0.8, 0.12), (0.8, -0.8, 0.34)), ((1.0, -0.9, 0.12), (-0.8, -0.9, 0.34))):
        tube([p0, p1], 0.16, BARK, 0.06)


def icon_up_pot_guard():
    mini_pot()
    sh = mirror([(0, 0), (0.45, 0.3), (0.65, 0.75), (0.66, 1.25), (0.3, 1.3), (0, 1.42)])
    puffy([(x + 0.72, z - 0.1) for x, z in sh], 0.3, GOLD, (0, -1.5, 0), 0.065, 0.03, 4)
    puffy([(x * 0.72 + 0.72, z * 0.72 + 0.1) for x, z in sh], 0.2, STEEL, (0, -1.72, 0), 0.02, 0.03, 4)
    flat(heart_pts(0.22, 0.72, 0.62), (0, -1.9, 0), RED, depth=0.08, outline=0.03)


def icon_up_knife():
    before = meshes()
    flat([(-0.3, 0.75), (0.34, 0.75), (0.38, 1.9), (0.2, 2.45), (-0.3, 2.85)], (0, 0, 0), STEEL, depth=0.14, outline=0.08, bevel=0.04)
    tube([(-0.16, -0.1, 0.95), (-0.18, -0.1, 2.35)], 0.05, CREAM, 0, [0.3, 1.0])
    flat(rbox(0.95, 0.22, 0.09, 0.02, 0.68), (0, -0.02, 0), GOLD, depth=0.3, outline=0.07)
    flat(rbox(0.5, 0.95, 0.2, 0.02, 0.12), (0, 0, 0), WOOD, depth=0.3, outline=0.07, bevel=0.08)
    for z in (-0.08, 0.3):
        ball((0.02, -0.19, z), (0.08,) * 3, GOLD, 0.02)
    move(group_of(before), Matrix.Rotation(math.radians(40), 4, "Y"))
    for x, z, r in ((-0.55, 2.0, 0.3), (0.85, 0.4, 0.24)):
        sparkle(x, z, r, YELLOW, -0.3)


def icon_up_chair():
    for x in (-0.75, 0.75):
        tube([(x, 0.45, 0), (x, 0.45, 2.45)], 0.12, WOOD, 0.06)
        tube([(x * 1.06, -0.4, 0), (x, -0.4, 1.0)], 0.12, WOOD, 0.06)
        ball((x, 0.45, 2.55), (0.17,) * 3, GOLD, 0.05)
    flat(rbox(1.3, 0.75, 0.3, 0, 1.9), (0, 0.45, 0), RED, depth=0.25, outline=0.06, bevel=0.09)
    lathe([(0, 0.95), (1.05, 0.96), (1.1, 1.08), (0.95, 1.2), (0, 1.24)], (0, 0, 0), WOOD_L, 0.06)
    ball((0, -0.05, 1.27), (0.82, 0.72, 0.2), RED, 0.05)
    flat(heart_pts(0.25, 0, 1.92), (0, 0.27, 0), YELLOW, depth=0.08, outline=0.03)


def icon_up_cauldron():
    mini_pot()
    plus(0.82, 0.55, 0.62, -1.7)


def icon_up_book():
    objs = book()
    plus(0.72, 0.42, 0.52, -0.9)
    move(objs, Matrix.Rotation(math.radians(-8), 4, "Y"))


def icon_up_register():
    def box(w, h, cx, cz, y, d, mat, r=0.14, ol=0.06):
        flat(rbox(w, h, r, cx, cz), (0, y, 0), mat, depth=d, outline=ol, bevel=0.07)
    box(2.3, 0.65, 0, 0.33, 0, 1.0, RED)
    box(1.95, 0.9, 0, 1.05, 0.1, 0.8, RED, 0.22)
    box(1.0, 0.55, -0.1, 1.78, 0.2, 0.4, GOLD)
    box(0.74, 0.3, -0.1, 1.8, -0.02, 0.06, MINT, 0.05, 0.02)
    box(1.55, 0.14, 0, 0.36, -0.52, 0.06, GOLD, 0.05, 0.025)
    for i in range(4):
        for j in range(2):
            ball((-0.6 + i * 0.4, -0.34, 0.84 + j * 0.34), (0.13, 0.08, 0.11), CREAM, 0.03)
    for x, z, r in ((0.95, 1.95, 0.4), (-1.0, 1.55, 0.28)):
        flat(circle_pts(r, x, z, 32), (0, -0.3, 0), GOLD, depth=0.12, outline=0.05, bevel=0.03)
        flat(star_pts(5, r * 0.62, r * 0.28, x, z), (0, -0.4, 0), YELLOW, depth=0.04, outline=0, bevel=0)


def icon_up_broom():
    before = meshes()
    tube([(0, 0, 1.0), (0, 0, 2.9)], 0.11, WOOD, 0.065)
    flat([(-0.28, 1.15), (0.28, 1.15), (0.72, 0.1), (0.42, 0.22), (0.22, -0.05), (0, 0.2), (-0.24, -0.05),
          (-0.45, 0.22), (-0.72, 0.1)], (0, 0, 0), YELLOW, depth=0.4, outline=0.065, bevel=0.08)
    for x in (-0.3, 0, 0.3):
        tube([(x * 0.45, -0.24, 0.95), (x, -0.24, 0.32)], 0.025, CORK, 0)
    flat(rbox(0.68, 0.24, 0.1, 0, 1.14), (0, -0.02, 0), PURPLE, depth=0.5, outline=0.05)
    move(group_of(before), Matrix.Rotation(math.radians(38), 4, "Y"))
    for x, z, r in ((-0.35, 1.9, 0.32), (0.75, 0.55, 0.22), (-0.9, 0.95, 0.18)):
        sparkle(x, z, r, YELLOW, -0.4)


# ---------------------------------------------------------------- ikon aplikasi
def app_art():
    pot()
    surface(BREW)
    drips(BREW)
    boil(1, 8, BREW, FOAM)
    logs(True)
    fire(1, 8)
    for x, z, r in ((-1.15, 2.55, 0.3), (1.12, 2.42, 0.22), (0.72, 2.98, 0.14)):
        sparkle(x, z, r, YELLOW, -0.5)


def app_icon():
    clear()
    random.seed(7)
    app_art()
    u0, u1, v0, v1 = bounds()

    def back(a):
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
        rad = 96.0
        dx = np.maximum(np.abs(xx - w / 2) - (w / 2 - rad), 0)
        dy = np.maximum(np.abs(yy - h / 2) - (h / 2 - rad), 0)
        mask = np.clip(rad - np.hypot(dx, dy) + 0.5, 0, 1)
        d = np.hypot(xx - w / 2, yy - h * 0.52) / w
        col = np.empty((h, w, 3), np.float32)
        col[:] = np.array((0x3B, 0x2A, 0x5C)) / 255
        col[d < 0.43] = np.array((0x52, 0x3A, 0x7E)) / 255
        col[d < 0.31] = np.array((0x6C, 0x4B, 0x9E)) / 255
        al = a[..., 3:]
        out = np.ones((h, w, 4), np.float32)
        out[..., :3] = a[..., :3] * al + col * (1 - al)
        out[..., 3] = mask
        return out

    shoot("app_icon", 512, 512, (u0, u1, v0, v1), margin=0.1, post=back)


# ---------------------------------------------------------------- jalankan
def one(name, fn, w, h, margin=0.05):
    if wanted(name):
        clear()
        random.seed(7)
        fn()
        shoot(name, w, h, margin=margin)


for n in ("mushroom", "mint", "phoenix", "crystal", "bone", "bone_chopped", "slime", "flower", "root", "dew", "scale"):
    one("ing_" + n, globals()["ing_" + n], 128, 128)
if any(wanted(n) for n in POTIONS):
    series([(n, lambda n=n: potion(n)) for n in POTIONS], 96, 128, margin=0.035)
if any(wanted(n) for n, _ in CAULDRONS):
    series(CAULDRONS, 256, 256, margin=0.025)
one("prop_board", prop_board, 192, 192)
one("prop_bin", prop_bin, 128, 160)
one("prop_recipebook", prop_recipebook, 128, 128)
for n in ("fire", "pot_guard", "knife", "chair", "cauldron", "book", "register", "broom"):
    one("icon_up_" + n, globals()["icon_up_" + n], 128, 128)
if wanted("prop_counter"):
    clear()
    random.seed(7)
    prop_counter()
    # bingkai tetap: 16,8 x 2,0 satuan; papan atas menyentuh tepi atas gambar
    shoot("prop_counter", 1680, 200, (-8.4, 8.4, -0.08, 1.92), margin=0.0)
if wanted("app_icon"):
    app_icon()
print("SELESAI")
