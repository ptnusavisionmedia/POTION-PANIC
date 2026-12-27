"""UI, logo, ikon, dan efek. Bidang UI = XZ, menghadap -Y (di Godot: menghadap +Z). 1 satuan = 100 piksel.
Bahan "tint"/"tint_light"/"tint_dark" diganti warnanya di Godot.
blender --background --factory-startup --python ui3d.py -- <folder_model>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dasar import *
from mathutils.geometry import tessellate_polygon

OUT = sys.argv[sys.argv.index("--") + 1]
V = Vector
TAU = math.pi * 2


def clear():
    for o in list(sc.collection.objects):
        bpy.data.objects.remove(o)


# ---------------------------------------------------------------- bentuk dasar
def prism(loops, back, front, m, bevel=0.03):
    """Bidang (boleh berlubang) ditebalkan dari kedalaman back ke front, tepinya ditumpulkan."""
    pts = [p for loop in loops for p in loop]
    tris = tessellate_polygon([[V((x, z, 0)) for x, z in loop] for loop in loops])
    bm = bmesh.new()
    f = [bm.verts.new((x, -front, z)) for x, z in pts]
    b = [bm.verts.new((x, -back, z)) for x, z in pts]
    for t in tris:
        bm.faces.new([f[i] for i in t])
        bm.faces.new([b[i] for i in reversed(t)])
    start = 0
    for loop in loops:
        n = len(loop)
        for i in range(n):
            a, c = start + i, start + (i + 1) % n
            bm.faces.new((f[a], f[c], b[c], b[a]))
        start += n
    o = obj("p", bm, m, True)
    if bevel:
        apply(o, "BEVEL", width=bevel, segments=2, limit_method="ANGLE", angle_limit=0.7, use_clamp_overlap=True)
    apply(o, "WEIGHTED_NORMAL", keep_sharp=True)
    return o


def rrect(w, h, r, cx=0.0, cz=0.0, n=5):
    r = min(r, w / 2 - 0.001, h / 2 - 0.001)
    pts = []
    for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        ox, oz = cx + sx * (w / 2 - r), cz + sz * (h / 2 - r)
        for i in range(n + 1):
            a = (k + i / n) * math.pi / 2
            pts.append((ox + math.cos(a) * r, oz + math.sin(a) * r))
    return pts


def stud(x, z, r, depth, m="gold"):
    """Paku kepala bulat."""
    o = ellipsoid((x, -depth, z), (r, r * 0.6, r), m, 2)
    return o


def circle(r, cx=0.0, cz=0.0, n=28, rz=None):
    return [(cx + math.cos(TAU * i / n) * r, cz + math.sin(TAU * i / n) * (rz or r)) for i in range(n)]


def star_points(r, inner, cz, n=5):
    return [(math.cos(math.pi / 2 + i * math.pi / n) * (r if i % 2 == 0 else inner),
             cz + math.sin(math.pi / 2 + i * math.pi / n) * (r if i % 2 == 0 else inner)) for i in range(n * 2)]


# ---------------------------------------------------------------- tombol, papan, bar
def ui_button():
    # bingkai kayu, alas bayangan, muka enamel, kilau, empat paku kuningan (dasar 200 x 100 px)
    prism([rrect(2.00, 1.00, 0.24, 0, -0.06)], -0.16, -0.02, "wood_dark", 0.04)
    prism([rrect(2.00, 0.98, 0.24, 0, 0.01)], -0.06, 0.08, "wood", 0.05)
    prism([rrect(1.82, 0.80, 0.18, 0, 0.02)], 0.04, 0.14, "tint", 0.05)
    prism([rrect(1.62, 0.09, 0.045, 0, 0.32)], 0.12, 0.155, "tint_light", 0.012)
    prism([rrect(1.62, 0.07, 0.035, 0, -0.29)], 0.12, 0.148, "tint_dark", 0.012)
    for x in (-0.905, 0.905):
        for z in (-0.40, 0.42):
            stud(x, z, 0.055, 0.09)


def ui_sign():
    # tiga bilah papan bergantung tali (dasar 240 x 64 px)
    for i, (z, m, dx) in enumerate(((0.21, "wood_light", 0.012), (0.0, "wood", -0.015), (-0.21, "wood_light", 0.008))):
        x0, x1 = -1.20 + dx, 1.20 + dx
        plank = [(x0 + 0.05, z - 0.10), (x1 - 0.04, z - 0.10), (x1, z - 0.02), (x1 - 0.06, z + 0.02), (x1 - 0.01, z + 0.10),
                 (x0 + 0.03, z + 0.10), (x0, z + 0.03), (x0 + 0.06, z - 0.02)]
        prism([plank], -0.10, 0.06 + 0.008 * (i % 2), m, 0.028)
    for x in (-1.04, 1.04):
        prism([rrect(0.14, 0.74, 0.05, x, 0)], 0.02, 0.11, "iron_dark", 0.025)
        for z in (-0.24, 0.24):
            stud(x, z, 0.045, 0.11)


def ui_panel():
    # panel berbingkai kayu dengan siku kuningan (dasar 240 x 130 px)
    prism([rrect(2.40, 1.30, 0.20, 0, -0.05)], -0.18, -0.04, "wood_dark", 0.04)
    prism([rrect(2.40, 1.28, 0.20)], -0.08, 0.07, "wood", 0.045)
    prism([rrect(2.22, 1.10, 0.13)], 0.03, 0.085, "tint", 0.02)
    for sx in (-1, 1):
        for sz in (-1, 1):
            corner = [(sx * 1.20, sz * 0.64), (sx * 0.90, sz * 0.64), (sx * 0.90, sz * 0.53), (sx * 1.09, sz * 0.53),
                      (sx * 1.09, sz * 0.34), (sx * 1.20, sz * 0.34)]
            prism([corner if sx * sz > 0 else corner[::-1]], 0.05, 0.12, "gold", 0.018)
            stud(sx * 1.145, sz * 0.585, 0.032, 0.125, "cream")


def ui_bar_back():
    prism([rrect(2.00, 0.24, 0.12)], -0.08, 0.02, "wood_dark", 0.03)
    prism([rrect(1.84, 0.14, 0.07)], 0.0, 0.03, "night", 0.008)
    for x in (-0.935, 0.935):
        prism([rrect(0.085, 0.27, 0.035, x + 0.033 * (1 if x > 0 else -1), 0)], -0.02, 0.09, "gold", 0.02)


def ui_bar_fill():
    prism([rrect(1.80, 0.14, 0.07)], 0.02, 0.07, "tint", 0.02)
    prism([rrect(1.68, 0.032, 0.016, 0, 0.032)], 0.065, 0.078, "tint_light", 0.005)


# ---------------------------------------------------------------- ikon (alas di z=0, tinggi 1)
def ico_pause():
    for x in (-0.21, 0.21):
        prism([rrect(0.26, 0.92, 0.11, x, 0.5)], 0.0, 0.16, "cream", 0.05)


def ico_play():
    prism([[(-0.34, 0.06), (0.46, 0.5), (-0.34, 0.94)]], 0.0, 0.18, "cream", 0.07)


def ico_star():
    prism([star_points(0.56, 0.28, 0.48)], -0.02, 0.12, "gold", 0.05)
    prism([star_points(0.34, 0.17, 0.48)], 0.10, 0.19, "lamp", 0.035)


def ico_star_empty():
    prism([star_points(0.56, 0.28, 0.48)], -0.02, 0.10, "iron_dark", 0.045)
    prism([star_points(0.36, 0.18, 0.48)], 0.08, 0.12, "night", 0.015)


def ico_lock():
    tube([(-0.22, -0.04, 0.55), (-0.22, -0.04, 0.82), (0, -0.04, 0.96), (0.22, -0.04, 0.82), (0.22, -0.04, 0.55)], 0.075, "iron")
    prism([rrect(0.72, 0.58, 0.12, 0, 0.29)], -0.04, 0.16, "gold", 0.05)
    prism([circle(0.085, 0, 0.34)], 0.14, 0.175, "wood_dark", 0.01)
    prism([[(-0.035, 0.14), (0.035, 0.14), (0.055, 0.32), (-0.055, 0.32)]], 0.14, 0.175, "wood_dark", 0.008)


def ico_back():
    prism([[(-0.52, 0.5), (-0.06, 0.94), (-0.06, 0.66), (0.48, 0.66), (0.48, 0.34), (-0.06, 0.34), (-0.06, 0.06)]], 0.0, 0.16, "cream", 0.055)


def ico_gear():
    teeth = []
    for i in range(32):
        a = TAU * (i + 0.5) / 32
        r = 0.50 if i % 4 < 2 else 0.38
        teeth.append((math.cos(a) * r, 0.5 + math.sin(a) * r))
    prism([teeth, circle(0.15, 0, 0.5, 16)[::-1]], 0.0, 0.16, "gold", 0.035)


def ico_angry():
    prism([circle(0.48, 0, 0.5)], 0.0, 0.14, "red", 0.06)
    for s in (-1, 1):
        tube([(s * 0.30, -0.17, 0.76), (s * 0.08, -0.17, 0.62)], 0.045, "pupil")
        ellipsoid((s * 0.17, -0.15, 0.54), (0.06, 0.04, 0.07), "pupil", 2)
    tube([(-0.20, -0.16, 0.24), (0, -0.17, 0.35), (0.20, -0.16, 0.24)], 0.04, "pupil")


def ico_hourglass():
    lathe([(0, 0.10), (0.26, 0.12), (0.24, 0.24), (0.06, 0.48), (0.06, 0.52), (0.24, 0.76), (0.26, 0.88), (0, 0.90)], "glass_blue", 24)
    lathe([(0, 0.13), (0.20, 0.15), (0.15, 0.24), (0, 0.34)], "gold", 20, (0, -0.09, 0))
    for z in (0.0, 0.89):
        lathe([(0, 0), (0.34, 0), (0.34, 0.11), (0, 0.11)], "wood", 24, (0, 0, z))


# ---------------------------------------------------------------- logo
def _arc(cx, cz, rx, rz, a0, a1, n=10):
    return [(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * rx, cz + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * rz) for i in range(n + 1)]


LETTERS = {  # (lebar, [lingkar luar, lubang...])
    "P": (0.94, [[(0.0, 0.0), (0.36, -0.02), (0.36, 0.46)] + _arc(0.48, 0.93, 0.46, 0.47, -90, 90, 14) + [(-0.03, 1.40)],
                 [(0.33, 0.79)] + _arc(0.47, 0.95, 0.15, 0.16, -90, 90, 8) + [(0.33, 1.11)]]),
    "T": (1.04, [[(0.33, 0.0), (0.71, 0.0), (0.69, 1.02), (1.06, 0.99), (1.03, 1.41), (0.01, 1.39), (-0.02, 0.99), (0.35, 1.02)]]),
    "I": (0.40, [[(0.01, 0.0), (0.39, -0.02), (0.42, 1.40), (-0.02, 1.39)]]),
    "O": (1.10, [_arc(0.55, 0.70, 0.56, 0.72, 0, 360 - 15, 28), _arc(0.55, 0.70, 0.18, 0.32, 360 - 20, 0, 18)]),
    "N": (1.06, [[(0.0, 0.0), (0.33, 0.0), (0.34, 0.80), (0.70, -0.02), (1.06, 0.0), (1.08, 1.40), (0.74, 1.41), (0.72, 0.60), (0.37, 1.41), (-0.02, 1.39)]]),
    "A": (1.20, [[(-0.02, 0.0), (0.36, -0.01), (0.43, 0.27), (0.77, 0.27), (0.84, -0.01), (1.22, 0.0), (0.81, 1.41), (0.39, 1.39)],
                 [(0.51, 0.58), (0.60, 0.92), (0.69, 0.58)]]),
    "C": (0.98, [_arc(0.56, 0.70, 0.58, 0.72, 42, 318, 24) + _arc(0.58, 0.70, 0.21, 0.31, 310, 50, 16)]),
}


def _letter(ch, x, z, tilt, face, side):
    w, loops = LETTERS[ch]
    cx, cz = w / 2, 0.70

    def place(loop, dx=0.0, dz=0.0, grow=1.0):
        c, s = math.cos(tilt), math.sin(tilt)
        out = []
        for px, pz in loop:
            u, v = (px - cx) * grow, (pz - cz) * grow
            out.append((x + cx + u * c - v * s + dx, z + cz + u * s + v * c + dz))
        return out

    prism([place(l, 0.055, -0.085) for l in loops], -0.20, 0.02, "wood_dark", 0.035)
    prism([place(l) for l in loops], -0.04, 0.20, side, 0.045)
    prism([place(l, 0.0, 0.012, 0.93) for l in loops], 0.18, 0.245, face, 0.03)


def _flask(x, z):
    """Huruf O pertama diganti labu ramuan."""
    lathe([(0, 0.02), (0.34, 0.06), (0.55, 0.30), (0.58, 0.56), (0.48, 0.84), (0.24, 1.00), (0.19, 1.08), (0.19, 1.30), (0, 1.30)], "glass_green", 36, (x, 0.0, z))
    lathe([(0, 1.24), (0.26, 1.24), (0.28, 1.36), (0.21, 1.40), (0, 1.40)], "gold", 24, (x, 0, z))
    lathe([(0, 1.38), (0.16, 1.38), (0.19, 1.62), (0, 1.63)], "cork", 16, (x, 0, z))
    prism([circle(0.30, x, z + 0.50, 24, 0.27)], 0.50, 0.60, "cream", 0.03)
    prism([[(px + x, pz) for px, pz in star_points(0.17, 0.075, z + 0.50)]], 0.58, 0.64, "gold", 0.012)
    for dx, dz, r in ((-0.30, 0.86, 0.085), (-0.40, 0.66, 0.045)):
        ellipsoid((x + dx, -0.50, z + dz), (r, 0.05, r * 1.4), "shine", 2)


def logo():
    words = (("P", "O", "T", "I", "O", "N"), ("P", "A", "N", "I", "C"))
    gap, space = 0.09, 0.55
    x = 0.0
    spots = []
    for wi, word in enumerate(words):
        for i, ch in enumerate(word):
            w = 1.16 if (wi == 0 and i == 1) else LETTERS[ch][0]
            spots.append((wi, i, ch, x))
            x += w + gap
        x += space
    total = x - space - gap
    for n, (wi, i, ch, px) in enumerate(spots):
        px -= total / 2
        bounce = 0.09 * math.sin(n * 1.9)
        tilt = 0.075 * math.sin(n * 2.7 + 0.6)
        if wi == 0 and i == 1:
            _flask(px + 0.58, 0.14 + bounce)
        else:
            face, side = ("lamp", "gold") if wi == 0 else ("glass_red", "red")
            _letter(ch, px, 0.16 + bounce, tilt, face, side)
    for sx, sz, r in ((-total / 2 - 0.34, 1.52, 0.22), (total / 2 + 0.30, 0.36, 0.17), (total / 2 + 0.44, 1.44, 0.12), (0.20, 1.76, 0.11)):
        prism([[(px + sx, pz) for px, pz in star_points(r, r * 0.34, sz, 4)]], 0.0, 0.10, "lamp", 0.02)


# ---------------------------------------------------------------- efek
def _teardrop(h, r, m, bend, at=(0, 0, 0), steps=14):
    o = lathe([(0, 0), (r * 0.72, h * 0.06), (r, h * 0.22), (r * 0.82, h * 0.42), (r * 0.46, h * 0.66), (r * 0.18, h * 0.86), (0, h)], m, steps, at)
    for v in o.data.vertices:
        u = max(0.0, (v.co.z - at[2]) / h)
        v.co.x += bend * u * u + math.sin(u * 5.0) * r * 0.14 * u
    return o


def fx_flame():
    _teardrop(1.0, 0.30, "c" + "FF7A2E", 0.14)
    _teardrop(0.66, 0.21, "cFFC23C", 0.07, (0, -0.14, 0.02))
    _teardrop(0.36, 0.12, "cFFF1BC", 0.02, (0, -0.25, 0.03))


def fx_bubble():
    ellipsoid((0, 0, 0), (0.5, 0.5, 0.5), "tint", 3)
    ellipsoid((-0.19, -0.42, 0.19), (0.13, 0.07, 0.15), "shine", 2)
    ellipsoid((0.18, -0.44, -0.20), (0.055, 0.04, 0.055), "shine", 2)


def fx_smoke():
    parts = [ellipsoid(c, (r, r, r), "tint", 2) for c, r in (((0, 0, 0), 0.34), ((0.30, 0, -0.06), 0.24), ((-0.31, 0, -0.05), 0.23),
                                                            ((0.10, 0, 0.26), 0.25), ((-0.15, 0, 0.21), 0.21), ((0.04, -0.14, -0.14), 0.24))]
    fuse(parts, "smoke", "tint", voxel=0.04, smooth=4, faces=700)


def fx_drop():
    _teardrop(1.0, 0.36, "tint", 0.0, (0, 0, -0.4), 12)
    ellipsoid((-0.13, -0.30, -0.14), (0.07, 0.05, 0.11), "shine", 2)


def fx_confetti():
    # pita keriting
    n = 14
    bm = bmesh.new()
    rows = []
    for i in range(n + 1):
        u = i / n
        a = u * TAU * 1.15
        x, y, z = (u - 0.5) * 1.3, math.sin(a) * 0.20, math.cos(a) * 0.14
        rows.append((bm.verts.new((x, y - 0.16, z - 0.14)), bm.verts.new((x, y + 0.16, z + 0.14))))
    for a, b in zip(rows, rows[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    o = obj("ribbon", bm, "tint", True)
    apply(o, "SOLIDIFY", thickness=0.05, offset=0)


def fx_liquid():
    # permukaan ramuan berpusar (jari-jari 0,64 seperti mulut kuali)
    o = lathe([(0, 0.0), (0.12, 0.012), (0.26, 0.022), (0.42, 0.012), (0.55, 0.03), (0.63, 0.055), (0.645, 0.02), (0.645, -0.04), (0, -0.04)], "tint", 48)
    for v in o.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if v.co.z > -0.03:
            a = math.atan2(v.co.y, v.co.x)
            v.co.z += 0.022 * math.sin(a * 3 + r * 11) * min(1.0, r * 2.2) * min(1.0, (0.64 - r) * 8 if r < 0.64 else 0)
    spiral = [((0.06 + 0.40 * i / 24) * math.cos(i * 0.42), (0.06 + 0.40 * i / 24) * math.sin(i * 0.42), 0.035) for i in range(25)]
    tube(spiral, 0.028, "tint_light", taper=[math.sin(math.pi * (i + 1) / 27) for i in range(25)], res=2)
    for x, y, r in ((0.30, -0.22, 0.075), (-0.36, 0.10, 0.055), (-0.12, -0.40, 0.042)):
        ellipsoid((x, y, 0.02), (r, r, r * 0.7), "tint_light", 2)


def fx_flag():
    tri = [(-0.21, 0.0), (0.21, 0.0), (0.02, -0.56)]
    prism([tri[::-1]], -0.02, 0.025, "tint", 0.012)
    prism([rrect(0.46, 0.08, 0.035, 0, 0.0)], -0.035, 0.045, "tint_dark", 0.012)
    prism([[(px, pz) for px, pz in star_points(0.085, 0.038, -0.19)]], 0.02, 0.045, "tint_light", 0.006)


PIECES = [ui_button, ui_sign, ui_panel, ui_bar_back, ui_bar_fill, ico_pause, ico_play, ico_star, ico_star_empty, ico_lock, ico_back,
          ico_gear, ico_angry, ico_hourglass, logo, fx_flame, fx_bubble, fx_smoke, fx_drop, fx_confetti, fx_liquid, fx_flag]

for make in PIECES:
    clear()
    make()
    join(list(sc.collection.objects), make.__name__)
    export(os.path.join(OUT, make.__name__ + ".glb"))
print("SELESAI", len(PIECES))
